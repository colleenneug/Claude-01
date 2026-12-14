// =============================================================================
//  Discovery.cpp — LAN discovery over ENet's plain UDP sockets (Discovery.h).
//  A query is the eight bytes "ERBSQRY1"; an answer is "ERBSANS1" then the
//  game port, players, capacity and the name.
// =============================================================================

#include "playground/net/Discovery.h"

#include "playground/core/Log.h"
#include "playground/net/Host.h"

#include <algorithm>
#include <array>
#include <chrono>
#include <cstring>
#include <optional>
#include <thread>

#include <enet/enet.h>

namespace playground::net {
namespace {

constexpr std::array<char, 8> kQuery{'E', 'R', 'B', 'S', 'Q', 'R', 'Y', '1'};
constexpr std::array<char, 8> kAnswer{'E', 'R', 'B', 'S', 'A', 'N', 'S', '1'};

ENetSocket asSocket(std::uintptr_t s) { return static_cast<ENetSocket>(s); }

// ENetBuffer's fields are in a different order on Windows: set them by name.
ENetBuffer makeBuffer(void* data, usize length) {
  ENetBuffer b{};
  b.data = data;
  b.dataLength = length;
  return b;
}

// ENet's library start-up, through a Host (it counts users): a throwaway
// client host keeps it up while a socket is open.
struct LibraryHold {
  std::optional<Host> host;
  LibraryHold() {
    if (auto h = Host::client()) host.emplace(std::move(*h));
  }
};

}  // namespace

Result<std::unique_ptr<LanBeacon>> LanBeacon::open(u16 discoveryPort) {
  static LibraryHold hold;  // ENet stays initialised for the process
  const ENetSocket s = enet_socket_create(ENET_SOCKET_TYPE_DATAGRAM);
  if (s == ENET_SOCKET_NULL) return fail(Errc::PlatformFailure, "LAN beacon: no UDP socket");
  enet_socket_set_option(s, ENET_SOCKOPT_NONBLOCK, 1);
  enet_socket_set_option(s, ENET_SOCKOPT_REUSEADDR, 1);
  enet_socket_set_option(s, ENET_SOCKOPT_BROADCAST, 1);
  ENetAddress address{};
  address.host = ENET_HOST_ANY;
  address.port = discoveryPort;
  if (enet_socket_bind(s, &address) != 0) {
    enet_socket_destroy(s);
    return fail(Errc::PlatformFailure, "LAN beacon: UDP port {} is taken", discoveryPort);
  }
  std::unique_ptr<LanBeacon> beacon(new LanBeacon());
  beacon->socket_ = static_cast<std::uintptr_t>(s);
  log::info(log::Category::Net, "LAN discovery: answering on UDP port {}", discoveryPort);
  return beacon;
}

LanBeacon::~LanBeacon() {
  if (socket_ != 0) enet_socket_destroy(asSocket(socket_));
}

void LanBeacon::poll(const LanServerInfo& info) {
  for (int n = 0; n < 16; ++n) {
    std::array<char, 64> in{};
    ENetBuffer buffer = makeBuffer(in.data(), in.size());
    ENetAddress from{};
    const int got = enet_socket_receive(asSocket(socket_), &from, &buffer, 1);
    if (got <= 0) return;
    if (got < static_cast<int>(kQuery.size()) || std::memcmp(in.data(), kQuery.data(), kQuery.size()) != 0) continue;
    std::array<char, 128> out{};
    std::memcpy(out.data(), kAnswer.data(), kAnswer.size());
    usize at = kAnswer.size();
    auto put16 = [&](u16 v) {
      out[at++] = static_cast<char>(v & 0xFFu);
      out[at++] = static_cast<char>(v >> 8);
    };
    put16(info.gamePort);
    put16(static_cast<u16>(info.players));
    put16(static_cast<u16>(info.capacity));
    const usize nameLen = std::min<usize>(info.name.size(), out.size() - at - 1);
    out[at++] = static_cast<char>(nameLen);
    std::memcpy(out.data() + at, info.name.data(), nameLen);
    at += nameLen;
    ENetBuffer reply = makeBuffer(out.data(), at);
    if (enet_socket_send(asSocket(socket_), &from, &reply, 1) > 0) ++answered_;
  }
}

Result<std::vector<LanServer>> findLanServers(u16 discoveryPort, u32 waitMs) {
  static LibraryHold hold;
  const ENetSocket s = enet_socket_create(ENET_SOCKET_TYPE_DATAGRAM);
  if (s == ENET_SOCKET_NULL) return fail(Errc::PlatformFailure, "LAN discovery: no UDP socket");
  enet_socket_set_option(s, ENET_SOCKOPT_NONBLOCK, 1);
  enet_socket_set_option(s, ENET_SOCKOPT_BROADCAST, 1);
  ENetAddress any{};
  any.host = ENET_HOST_ANY;
  any.port = 0;
  (void)enet_socket_bind(s, &any);
  std::array<char, 8> query = kQuery;
  for (const enet_uint32 to : {static_cast<enet_uint32>(ENET_HOST_BROADCAST), static_cast<enet_uint32>(0x0100007Fu)}) {
    ENetAddress address{};
    address.host = to;  // 255.255.255.255, then 127.0.0.1 (network order)
    address.port = discoveryPort;
    ENetBuffer buffer = makeBuffer(query.data(), query.size());
    (void)enet_socket_send(s, &address, &buffer, 1);
  }
  std::vector<LanServer> found;
  const auto deadline = std::chrono::steady_clock::now() + std::chrono::milliseconds(waitMs);
  while (std::chrono::steady_clock::now() < deadline) {
    std::array<char, 128> in{};
    ENetBuffer buffer = makeBuffer(in.data(), in.size());
    ENetAddress from{};
    const int got = enet_socket_receive(s, &from, &buffer, 1);
    if (got <= 0) {
      std::this_thread::sleep_for(std::chrono::milliseconds(5));
      continue;
    }
    if (got < 15 || std::memcmp(in.data(), kAnswer.data(), kAnswer.size()) != 0) continue;
    auto get16 = [&](usize at) {
      return static_cast<u16>(static_cast<u8>(in[at]) | (static_cast<u8>(in[at + 1]) << 8));
    };
    LanServer server;
    std::array<char, 64> ip{};
    if (enet_address_get_host_ip(&from, ip.data(), ip.size()) != 0) continue;
    server.host = ip.data();
    server.info.gamePort = get16(8);
    server.info.players = get16(10);
    server.info.capacity = get16(12);
    const usize nameLen = std::min<usize>(static_cast<u8>(in[14]), static_cast<usize>(got) - 15);
    server.info.name.assign(in.data() + 15, nameLen);
    // The same server heard twice (broadcast and loopback): once.
    const bool seen = std::any_of(found.begin(), found.end(), [&](const LanServer& f) {
      return f.info.gamePort == server.info.gamePort && (f.host == server.host || f.info.name == server.info.name);
    });
    if (!seen) found.push_back(std::move(server));
  }
  enet_socket_destroy(s);
  return found;
}

}  // namespace playground::net
