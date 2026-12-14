#pragma once
// =============================================================================
//  playground/net/Discovery.h — finding game servers on the local network
//  (Erebus Cradle's "automatic LAN discovery"): a server answers a UDP
//  broadcast on its discovery port with its game port, name and how full
//  it is; a client broadcasts and collects the answers.
// =============================================================================

#include "playground/core/Result.h"
#include "playground/core/Types.h"

#include <cstdint>
#include <memory>
#include <string>
#include <vector>

namespace playground::net {

// What a server says about itself.
struct LanServerInfo {
  std::string name;
  u16 gamePort = 0;
  u32 players = 0, capacity = 0;
};

// A server found: where, and what it said.
struct LanServer {
  std::string host;  // the address it answered from
  LanServerInfo info;
};

// The server's side: listens on `discoveryPort` and answers queries.
class LanBeacon {
 public:
  [[nodiscard]] static Result<std::unique_ptr<LanBeacon>> open(u16 discoveryPort);
  ~LanBeacon();
  LanBeacon(const LanBeacon&) = delete;
  LanBeacon& operator=(const LanBeacon&) = delete;
  // Answers every query waiting (never blocks).
  void poll(const LanServerInfo& info);
  [[nodiscard]] u64 answered() const noexcept { return answered_; }

 private:
  LanBeacon() = default;
  std::uintptr_t socket_ = 0;
  u64 answered_ = 0;
};

// The client's side: broadcasts a query on `discoveryPort` (and asks
// 127.0.0.1 too, so a server on this machine is found) and collects the
// answers for up to `waitMs`. Empty: nobody answered.
[[nodiscard]] Result<std::vector<LanServer>> findLanServers(u16 discoveryPort, u32 waitMs);

}  // namespace playground::net
