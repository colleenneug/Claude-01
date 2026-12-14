// =============================================================================
//  erebus/Coop.cpp — Erebus Cradle's co-op server and client (Coop.h).
// =============================================================================

#include "playground/game/erebus/Coop.h"

#include "playground/core/Log.h"
#include "playground/game/erebus/Profile.h"
#include "playground/game/erebus/Site.h"

#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <format>

#include <glm/geometric.hpp>

namespace playground::game::erebus {

using log::Category;

namespace {

using Clock = std::chrono::steady_clock;

// How far apart two predicted bodies may be and still count as the same.
// The server's body can be nudged by another player's, which the replica
// does not have: a centimetre is a real disagreement, not float noise.
constexpr f32 kReconcileEpsilon = 0.01f;
// After a mission: how long the closing scene's last frame is held, or the
// failure read, before everyone goes back to the hideout.
constexpr f32 kAfterComplete = 1.0f;
constexpr f32 kAfterFailed = 4.0f;
// The station the server and the hub live in (only Kourou is ported).
constexpr const char* kHub = "kourou";

net::Packet reliable(std::vector<std::byte> bytes) { return {net::Channel::Reliable, std::move(bytes)}; }
net::Packet unreliable(std::vector<std::byte> bytes) { return {net::Channel::Unreliable, std::move(bytes)}; }

// What a place is made of: a mission's definition, or a station visit.
std::optional<MissionDef> placeDef(const ContentLibrary& content, bool station, const std::string& id) {
  if (station) return stationVisit(id);
  if (const MissionDef* m = content.mission(id)) return *m;
  return std::nullopt;
}

void waitForGoodbyes(net::Host& host, u32 waitMs) {
  const auto deadline = Clock::now() + std::chrono::milliseconds(waitMs);
  while (host.knownPeers() > 0 && Clock::now() < deadline) (void)host.service(10);
}

}  // namespace

// ================================================================== server

Result<std::unique_ptr<CoopServer>> CoopServer::start(const ContentLibrary& content, JobSystem* jobs,
                                                      const CoopServerDesc& desc) {
  if (desc.maxPlayers < 1 || desc.maxPlayers > coop::kMaxServerPlayers) {
    return fail(Errc::InvalidArgument, "a server takes 1..{} players, not {}", coop::kMaxServerPlayers, desc.maxPlayers);
  }
  auto host = net::Host::listen(desc.port, desc.maxPlayers + 2);  // room to say "full" to a few more
  if (!host) return tl::unexpected(std::move(host.error()));
  host->simulate(desc.network);
  std::unique_ptr<CoopServer> server(new CoopServer(content, jobs, std::move(*host), desc));
  // Somewhere to be from the first tick (the place() of an empty server).
  const coop::Go first = desc.startMission.empty() ? coop::Go{.where = coop::Go::Where::Station, .id = kHub}
                                                   : coop::Go{.where = coop::Go::Where::Mission, .id = desc.startMission};
  if (auto in = server->openInstance(first, 0, 0); !in) return tl::unexpected(in.error());
  if (desc.lanBeacon) {
    if (auto beacon = net::LanBeacon::open(coop::kDiscoveryPort)) server->beacon_ = std::move(*beacon);
    else log::warn(Category::Net, "online: not answering LAN discovery: {}", beacon.error().message);
  }
  for (const std::string& p : desc.peers) {
    const usize colon = p.rfind(':');
    const u16 port = colon == std::string::npos ? coop::kDefaultPort : static_cast<u16>(std::atoi(p.c_str() + colon + 1));
    server->peers_.push_back({.host = p.substr(0, colon), .port = port});
  }
  if (desc.findPeers) {
    if (auto found = net::findLanServers(coop::kDiscoveryPort, 400)) {
      for (const net::LanServer& s : *found) {
        if (s.info.gamePort == server->port() && (s.host == "127.0.0.1" || s.info.name == desc.name)) continue;
        server->peers_.push_back({.host = s.host, .port = s.info.gamePort});
        log::info(Category::Net, "online: another server on the LAN: \"{}\" at {}:{}", s.info.name, s.host,
                  s.info.gamePort);
      }
    }
  }
  log::info(Category::Net, "online server \"{}\": protocol {}, UDP port {}, up to {} players, {} to a copy of a place",
            desc.name, coop::kVersion, server->port(), desc.maxPlayers, coop::kMaxPlayers);
  return server;
}

CoopServer::~CoopServer() = default;

usize CoopServer::Instance::players() const noexcept {
  return static_cast<usize>(std::count_if(slots.begin(), slots.end(), [](const auto& s) { return s.has_value(); }));
}

usize CoopServer::playerCount() const noexcept {
  return static_cast<usize>(std::count_if(clients_.begin(), clients_.end(), [](const Client& c) { return c.welcomed; }));
}

CoopServer::Client* CoopServer::find(net::Peer peer) {
  const auto it = std::find_if(clients_.begin(), clients_.end(), [&](const Client& c) { return c.peer == peer; });
  return it == clients_.end() ? nullptr : &*it;
}

CoopServer::Client* CoopServer::findTag(std::string_view tag) {
  const auto it = std::find_if(clients_.begin(), clients_.end(),
                               [&](const Client& c) { return c.welcomed && c.tag == tag; });
  return it == clients_.end() ? nullptr : &*it;
}

CoopServer::Instance* CoopServer::instance(u32 id) {
  for (auto& in : instances_) {
    if (in->id == id) return in.get();
  }
  return nullptr;
}

const coop::Place& CoopServer::place() const noexcept {
  const Instance* best = instances_.front().get();
  for (const auto& in : instances_) {
    if (in->players() > best->players() || (in->players() == best->players() && in->id > best->id)) best = in.get();
  }
  return best->place;
}

const MissionWorld& CoopServer::world() const noexcept {
  const Instance* best = instances_.front().get();
  for (const auto& in : instances_) {
    if (in->players() > best->players() || (in->players() == best->players() && in->id > best->id)) best = in.get();
  }
  return *best->world;
}

std::vector<CoopServer::InstanceInfo> CoopServer::instances() const {
  std::vector<InstanceInfo> out;
  for (const auto& in : instances_) out.push_back({.place = in->place, .world = in->world.get(), .players = in->players()});
  return out;
}

// A fresh copy of a place, with nobody in it yet.
Result<CoopServer::Instance*> CoopServer::openInstance(const coop::Go& go, u32 owner, u8 team) {
  const bool station = go.where == coop::Go::Where::Station;
  const std::optional<MissionDef> def = placeDef(content_, station, go.id);
  if (!def) return fail(Errc::InvalidArgument, "no mission \"{}\"", go.id);
  if (!station && !siteAvailable(*def)) return fail(Errc::Unsupported, "mission \"{}\"'s site is not ported", go.id);
  auto world = MissionWorld::create(*def, content_, jobs_, std::vector<Loadout>(1, Loadout{.name = ""}));
  if (!world) return tl::unexpected(std::move(world.error()));
  auto in = std::make_unique<Instance>();
  in->id = nextInstance_++;
  in->world = std::move(*world);
  in->world->keepHistory(coop::kMaxRewindTicks);
  in->world->start();
  in->place = {.serial = nextSerial_++, .station = station, .id = go.id, .instance = in->id, .team = team};
  in->owner = owner;
  in->team = team;
  ++stats_.instancesOpened;
  log::info(Category::Game, "online: opened {} \"{}\" copy {}{}", station ? "station" : "mission", go.id, in->id,
            owner != 0 ? " (private)" : "");
  instances_.push_back(std::move(in));
  return instances_.back().get();
}

// The copy `client` should be put in: one with room (and the squad in it,
// and the right side, for the Tuning), or a new one.
Result<CoopServer::Instance*> CoopServer::instanceFor(const coop::Go& go, const Client& client) {
  const bool station = go.where == coop::Go::Where::Station;
  const MissionDef* m = station ? nullptr : content_.mission(go.id);
  if (!station && m == nullptr) return fail(Errc::InvalidArgument, "no mission \"{}\"", go.id);
  const bool tuning = m != nullptr && m->mode == "tuning";
  const u32 owner = (m != nullptr && !m->shared) ? (client.squad != 0 ? client.squad : 0x80000000u | client.id) : 0;
  // A squad mate already there: their copy, if it has room.
  auto open = [&](const Instance& in) {
    return in.place.station == station && in.place.id == go.id && in.owner == owner && !in.world->complete() &&
           !in.world->failed() && in.players() < (tuning ? coop::kTeamCap : coop::kMaxPlayers);
  };
  if (client.squad != 0) {
    for (const Client& c : clients_) {
      if (c.id == client.id || c.squad != client.squad || c.instance == 0) continue;
      for (auto& in : instances_) {
        if (in->id == c.instance && open(*in)) return in.get();
      }
    }
  }
  if (tuning) {
    // The side with fewer on it.
    std::array<usize, 2> count{};
    for (auto& in : instances_) {
      if (in->place.id == go.id && !in->world->complete()) count[in->team & 1u] += in->players();
    }
    const u8 team = count[1] < count[0] ? 1 : 0;
    for (auto& in : instances_) {
      if (open(*in) && in->team == team) return in.get();
    }
    // Two linked copies, one per side.
    auto a = openInstance(go, owner, 0);
    if (!a) return a;
    auto b = openInstance(go, owner, 1);
    if (!b) return b;
    (*a)->partner = (*b)->id;
    (*b)->partner = (*a)->id;
    tuningScore_ = {};
    return team == 0 ? *a : *b;
  }
  // The fullest copy with room, so people meet.
  Instance* best = nullptr;
  for (auto& in : instances_) {
    if (open(*in) && (best == nullptr || in->players() > best->players())) best = in.get();
  }
  if (best != nullptr) return best;
  return openInstance(go, owner, 0);
}

void CoopServer::leaveInstance(Client& client) {
  if (Instance* in = instance(client.instance)) {
    in->slots[client.slot].reset();
    if (client.slot < in->world->operatives().size()) in->world->setAbsent(client.slot);
  }
  client.instance = 0;
}

Status CoopServer::moveTo(Client& client, const coop::Go& go, bool withSquad) {
  // Into a mission, the squad mates standing in the same place come too.
  std::vector<Client*> going{&client};
  if (withSquad && client.squad != 0 && go.where == coop::Go::Where::Mission) {
    for (Client& c : clients_) {
      if (&c != &client && c.welcomed && c.squad == client.squad && c.instance == client.instance &&
          c.inSpace == client.inSpace && c.at.where != coop::Go::Where::Mission) {
        going.push_back(&c);
      }
    }
  }
  if (go.where == coop::Go::Where::Space) {
    for (Client* c : going) {
      leaveInstance(*c);
      c->inSpace = true;
      c->at = go;
      ++stats_.placeChanges;
      sendPlace(*c);
    }
    log::info(Category::Game, "online: {} is in space", client.tag);
    closeEmptyInstances();
    return {};
  }
  for (Client* c : going) {
    auto in = instanceFor(go, *c);
    if (!in) return tl::unexpected(in.error());
    Instance& dest = **in;
    usize slot = dest.slots.size();
    for (usize s = 0; s < dest.slots.size(); ++s) {
      if (!dest.slots[s]) {
        slot = s;
        break;
      }
    }
    if (slot >= dest.slots.size()) return fail(Errc::InvalidState, "\"{}\" is full", go.id);
    // Where a mission sends them back to: the deck they launched off, or
    // the ship over the planet they dropped to.
    if (go.where == coop::Go::Where::Mission && c->at.where != coop::Go::Where::Mission) {
      c->returnTo = c->inSpace || !go.fromBody.empty()
                        ? coop::Go{.where = coop::Go::Where::Space, .fromBody = go.fromBody}
                        : c->at;
      if (c->inSpace || !go.fromBody.empty()) {
        // Everyone in space sees the drop.
        for (const Client& o : clients_) {
          if (o.welcomed && o.inSpace && o.id != c->id) {
            (void)host_.send(o.peer, reliable(coop::encode(coop::Beam{.tag = c->tag, .body = go.fromBody})));
          }
        }
      }
    }
    leaveInstance(*c);
    c->inSpace = false;
    c->at = go;
    c->instance = dest.id;
    c->slot = static_cast<u8>(slot);
    c->commands = CommandQueue{};
    dest.slots[slot] = c->loadout;
    if (slot >= dest.world->operatives().size()) {
      while (dest.world->operatives().size() < slot) {
        (void)dest.world->addPlayer(Loadout{.name = ""});
        dest.world->setAbsent(dest.world->operatives().size() - 1);
      }
      (void)dest.world->addPlayer(c->loadout);
    } else {
      dest.world->rejoin(slot, c->loadout);
    }
    dest.playedHere[slot] = true;
    dest.world->setTeam(slot, dest.team);
    ++stats_.placeChanges;
    sendPlace(*c);
    log::info(Category::Game, "online: {} to {} \"{}\" copy {} as slot {}", c->tag, dest.place.station ? "station" : "mission",
              go.id, dest.id, slot + 1);
  }
  closeEmptyInstances();
  return {};
}

Status CoopServer::launch(const std::string& missionId) {
  const MissionDef* m = content_.mission(missionId);
  if (m == nullptr) return fail(Errc::InvalidArgument, "launch: no mission \"{}\"", missionId);
  if (!siteAvailable(*m)) return fail(Errc::Unsupported, "launch: mission \"{}\"'s site is not ported", missionId);
  for (Client& c : clients_) {
    if (!c.welcomed || c.at.where == coop::Go::Where::Mission) continue;
    if (Status s = moveTo(c, {.where = coop::Go::Where::Mission, .id = missionId}, false); !s) return s;
  }
  return {};
}

void CoopServer::closeEmptyInstances() {
  // Never the last one: place() and world() always have somewhere.
  std::erase_if(instances_, [&](const std::unique_ptr<Instance>& in) {
    if (in->players() > 0 || instances_.size() <= 1) return false;
    if (in->partner != 0) {
      if (const Instance* p = instance(in->partner); p != nullptr && p->players() > 0) return false;
    }
    log::info(Category::Game, "online: closed \"{}\" copy {}", in->place.id, in->id);
    return true;
  });
}

void CoopServer::sendPlace(const Client& client) {
  coop::Place p;
  if (client.inSpace) {
    p = {.serial = nextSerial_++, .station = false, .id = "space", .space = true};
  } else if (const Instance* in = instance(client.instance)) {
    p = in->place;
    p.slot = client.slot;
    p.team = in->team;
  } else {
    return;
  }
  if (Status s = host_.send(client.peer, reliable(coop::encode(p))); !s) {
    log::warn(Category::Net, "online: place not sent to {}: {}", client.tag, s.error().message);
  }
}

void CoopServer::sendNotice(const Client& client, std::string text) {
  (void)host_.send(client.peer, reliable(coop::encode(coop::Notice{.text = std::move(text)})));
}

void CoopServer::pumpNetwork(u32 timeoutMs) {
  if (beacon_) {
    beacon_->poll({.name = desc_.name, .gamePort = port(), .players = static_cast<u32>(playerCount()),
                   .capacity = desc_.maxPlayers});
  }
  for (const net::Event& e : host_.service(timeoutMs)) {
    switch (e.type) {
      case net::EventType::Connected:
        clients_.push_back(Client{.peer = e.peer, .id = nextClient_++});
        log::info(Category::Net, "online: peer {} connected, waiting for Hello", e.peer.id);
        break;
      case net::EventType::Disconnected: dropClient(e.peer); break;
      case net::EventType::Received: onReceived(e.peer, e.packet); break;
    }
  }
}

void CoopServer::dropClient(net::Peer peer) {
  Client* c = find(peer);
  if (c == nullptr) return;
  if (c->welcomed) {
    ++stats_.left;
    log::info(Category::Net, "online: {} left", c->tag);
    leaveInstance(*c);
  }
  std::erase_if(clients_, [&](const Client& x) { return x.peer == peer; });
  closeEmptyInstances();
}

void CoopServer::onReceived(net::Peer peer, const net::Packet& packet) {
  Client* c = find(peer);
  if (c == nullptr) return;
  const std::optional<coop::Kind> kind = coop::peekKind(packet.bytes());
  if (!kind) {
    ++stats_.malformed;
    return;
  }
  if (*kind != coop::Kind::Hello && !c->welcomed) {
    ++stats_.malformed;
    return;
  }
  switch (*kind) {
    case coop::Kind::Hello:
      if (auto hello = coop::decodeHello(packet.bytes()); hello && !c->welcomed) onHello(*c, *hello);
      else ++stats_.malformed;
      return;
    case coop::Kind::Commands: {
      auto m = coop::decodeCommands(packet.bytes());
      if (!m) {
        ++stats_.malformed;
        return;
      }
      c->commands.receive(m->newestSeq, m->commands);
      if (m->newestSeq >= c->newestSkipSeq) {  // an older packet's vote is out of date
        c->newestSkipSeq = m->newestSeq;
        c->skip = m->skip;
        c->viewTick = m->viewTick;
      }
      return;
    }
    case coop::Kind::Launch: {
      auto m = coop::decodeLaunch(packet.bytes());
      if (!m) {
        ++stats_.malformed;
        return;
      }
      log::info(Category::Game, "online: {} launches \"{}\"", c->tag, m->missionId);
      if (Status s = moveTo(*c, {.where = coop::Go::Where::Mission, .id = m->missionId}); !s) {
        sendNotice(*c, "COULD NOT LAUNCH: " + s.error().message);
      }
      return;
    }
    case coop::Kind::Go: {
      auto m = coop::decodeGo(packet.bytes());
      if (!m) {
        ++stats_.malformed;
        return;
      }
      if (m->id == coop::kBack) {  // out of a mission early: back where they came from
        if (c->at.where != coop::Go::Where::Mission) return;
        m = c->returnTo;
        if (m->where == coop::Go::Where::Mission || (m->where == coop::Go::Where::Station && m->id.empty())) {
          m = coop::Go{.where = coop::Go::Where::Station, .id = kHub};
        }
        log::info(Category::Game, "online: {} left \"{}\" early", c->tag, c->at.id);
      }
      if (Status s = moveTo(*c, *m); !s) sendNotice(*c, "COULD NOT GO THERE: " + s.error().message);
      return;
    }
    case coop::Kind::Online: onOnline(*c, packet); return;
    case coop::Kind::Welcome:
    case coop::Kind::Reject:
    case coop::Kind::Place:
    case coop::Kind::Snapshot: ++stats_.malformed; return;  // the server's own words, not a client's
  }
}

// Friends, squads, ships.
void CoopServer::onOnline(Client& client, const net::Packet& packet) {
  const std::optional<coop::OnlineKind> kind = coop::peekOnline(packet.bytes());
  if (!kind) {
    ++stats_.malformed;
    return;
  }
  switch (*kind) {
    case coop::OnlineKind::Friends:
      if (auto m = coop::decodeFriends(packet.bytes())) client.friends = std::move(m->tags);
      return;
    case coop::OnlineKind::Ship:
      if (auto m = coop::decodeShip(packet.bytes()); m && client.inSpace) client.ship = *m;
      return;
    case coop::OnlineKind::Squad: {
      auto m = coop::decodeSquadAction(packet.bytes());
      if (!m) {
        ++stats_.malformed;
        return;
      }
      Client* other = findTag(m->tag);
      switch (m->act) {
        case coop::SquadAction::Act::Invite:
          if (other == nullptr || other == &client) return;
          if (!Profile::contains(other->invites, client.tag)) other->invites.push_back(client.tag);
          sendNotice(*other, std::format("{} WANTS YOU IN THEIR SQUAD - OPEN THE SOCIAL SCREEN (F2) TO ACCEPT", client.tag));
          sendNotice(client, std::format("SQUAD INVITE SENT TO {}", other->tag));
          return;
        case coop::SquadAction::Act::Accept: {
          if (other == nullptr || !Profile::contains(client.invites, other->tag)) return;
          std::erase(client.invites, other->tag);
          if (other->squad == 0) other->squad = nextSquad_++;
          client.squad = other->squad;
          for (const Client& c : clients_) {
            if (c.welcomed && c.squad == client.squad) sendNotice(c, std::format("{} JOINED THE SQUAD", client.tag));
          }
          return;
        }
        case coop::SquadAction::Act::Leave:
          for (const Client& c : clients_) {
            if (c.welcomed && c.squad == client.squad && c.id != client.id && client.squad != 0) {
              sendNotice(c, std::format("{} LEFT THE SQUAD", client.tag));
            }
          }
          client.squad = 0;
          return;
        case coop::SquadAction::Act::JoinFriend: {
          if (other == nullptr || other == &client) {
            sendNotice(client, "THEY ARE NOT ON THIS SERVER");
            return;
          }
          coop::Go to = other->at;
          if (other->inSpace) to = {.where = coop::Go::Where::Space};
          // Into their copy: their squad's rule puts you there if you are in it.
          if (client.squad == 0 || client.squad != other->squad) {
            if (other->squad == 0) other->squad = nextSquad_++;
            client.squad = other->squad;
          }
          if (Status s = moveTo(client, to, false); !s) sendNotice(client, "COULD NOT JOIN: " + s.error().message);
          return;
        }
      }
      return;
    }
    case coop::OnlineKind::Roster:
    case coop::OnlineKind::Ships:
    case coop::OnlineKind::Beam:
    case coop::OnlineKind::Notice:
    case coop::OnlineKind::Redirect: ++stats_.malformed; return;
  }
}

void CoopServer::onHello(Client& client, const coop::Hello& hello) {
  if (hello.version != coop::kVersion) {
    ++stats_.rejected;
    log::warn(Category::Net, "online: peer {} speaks protocol {}, not {}: rejected", client.peer.id, hello.version,
              coop::kVersion);
    (void)host_.send(client.peer, reliable(protocol::encode(protocol::Reject{
                                      .reason = protocol::RejectReason::VersionMismatch, .serverVersion = coop::kVersion})));
    host_.disconnectAfterSending(client.peer);
    return;
  }
  if (playerCount() >= desc_.maxPlayers && !peers_.empty()) {
    // Full here: on to another server (the next one along, in turn).
    const Peer& to = peers_[stats_.rejected++ % peers_.size()];
    log::info(Category::Net, "online: full - sending \"{}\" to {}:{}", hello.loadout.name, to.host, to.port);
    (void)host_.send(client.peer, reliable(coop::encode(coop::Redirect{.host = to.host, .port = to.port})));
    host_.disconnectAfterSending(client.peer);
    return;
  }
  if (playerCount() >= desc_.maxPlayers) {
    ++stats_.rejected;
    log::warn(Category::Net, "online: \"{}\" turned away: {} players already", hello.loadout.name, desc_.maxPlayers);
    (void)host_.send(client.peer, reliable(protocol::encode(protocol::Reject{
                                      .reason = protocol::RejectReason::ServerFull, .serverVersion = coop::kVersion})));
    host_.disconnectAfterSending(client.peer);
    return;
  }
  client.loadout = hello.loadout;
  if (client.loadout.name.empty()) client.loadout.name = std::format("OPERATIVE {}", client.id);
  // A tag is unique on the server: a second of the same gets a number.
  client.tag = hello.tag.empty() ? std::format("{}#{:04}", client.loadout.name, client.id % 10000) : hello.tag;
  for (u32 n = 2; findTag(client.tag) != nullptr; ++n) client.tag = std::format("{}({})", hello.tag, n);
  client.welcomed = true;
  ++stats_.joined;
  log::info(Category::Net, "online: {} (\"{}\") joined ({} player(s))", client.tag, client.loadout.name, playerCount());
  (void)host_.send(client.peer, reliable(coop::encode(coop::Welcome{.slot = 0, .serverTick = tick_})));
  coop::Go start = hello.start;
  if (start.where != coop::Go::Where::Space && start.id.empty()) {
    start = desc_.startMission.empty() ? coop::Go{.where = coop::Go::Where::Station, .id = kHub}
                                       : coop::Go{.where = coop::Go::Where::Mission, .id = desc_.startMission};
  }
  if (Status s = moveTo(client, start, false); !s) {
    log::warn(Category::Game, "online: {} could not start at \"{}\": {}; the hideout instead", client.tag, start.id,
              s.error().message);
    (void)moveTo(client, {.where = coop::Go::Where::Station, .id = kHub}, false);
  }
}

void CoopServer::stepInstance(Instance& in) {
  // Each player's next command, or an idle tick.
  std::vector<PlayerCommand> commands(in.world->operatives().size(), PlayerCommand{.idle = true});
  std::vector<u32> applied(in.world->operatives().size(), 0);
  bool everyoneSkips = in.players() > 0;
  for (Client& c : clients_) {
    if (!c.welcomed || c.instance != in.id || c.slot >= commands.size()) continue;
    c.commands.tick([&](u32, const PlayerCommand& command) { commands[c.slot] = command; });
    applied[c.slot] = c.commands.lastApplied();
    // What they were looking at: the snapshot they had, and the replica's
    // easing towards it (a few ticks more).
    const u32 behind = c.viewTick > 0 && c.viewTick <= tick_ ? tick_ - c.viewTick + 3 : 0;
    in.world->setRewind(c.slot, std::min(behind, coop::kMaxRewindTicks));
    everyoneSkips = everyoneSkips && c.skip;
  }
  if (in.world->cutscenePlaying() && everyoneSkips) in.world->skipCutscene();
  in.world->step(kCoopStepSeconds, commands);
  logEvents(in);

  if (tick_ % coop::kSnapshotEveryTicks == 0 && in.players() > 0) {
    const std::vector<std::byte> bytes =
        coop::encode(coop::Snapshot{.placeSerial = in.place.serial, .world = in.world->snapshot(tick_, applied)});
    for (const Client& c : clients_) {
      if (!c.welcomed || c.instance != in.id) continue;
      if (Status s = host_.send(c.peer, unreliable(bytes)); s) {
        ++stats_.snapshotsSent;
        stats_.snapshotBytes += bytes.size();
      }
    }
  }
}

// The Tuning's two copies: banked notes add up for the side; five or more
// at once wakes screamers in the other side's copy (fifteen: four); the
// first side to the limit wins in both.
void CoopServer::stepTuning() {
  for (auto& in : instances_) {
    if (in->partner == 0 || !in->world->tuning() || in->world->complete()) continue;
    const i32 banked = in->world->takeBanked();
    if (banked <= 0) continue;
    Instance* other = instance(in->partner);
    tuningScore_[in->team & 1u] += banked;
    const i32 screamers = banked >= 15 ? 4 : banked >= 5 ? 1 : 0;
    if (screamers > 0 && other != nullptr) other->world->sendScreamers(screamers);
    const i32 limit = in->world->mission().scoreLimit;
    for (Instance* x : {in.get(), other}) {
      if (x == nullptr) continue;
      x->world->setTeamScores(tuningScore_);
      if (tuningScore_[in->team & 1u] >= limit) x->world->endMatch(in->team == 0 ? "THE BLUE SIDE" : "THE GOLD SIDE");
    }
  }
}

void CoopServer::step() {
  ++tick_;
  for (auto& in : instances_) stepInstance(*in);
  stepTuning();
  // A mission's end: its players back where they came from.
  for (auto& inPtr : instances_) {
    Instance& in = *inPtr;
    if (in.place.station || in.players() == 0) continue;
    const bool ended = in.world->failed() || (in.world->complete() && !in.world->cutscenePlaying());
    if (!ended) continue;
    in.endedFor += kCoopStepSeconds;
    if (in.endedFor < (in.world->failed() ? kAfterFailed : kAfterComplete) + (in.world->winner().empty() ? 0.0f : 4.0f)) {
      continue;
    }
    if (in.world->failed()) ++stats_.missionsFailed;
    else ++stats_.missionsCompleted;
    for (Client& c : clients_) {
      if (!c.welcomed || c.instance != in.id) continue;
      coop::Go back = c.returnTo;
      if (back.where == coop::Go::Where::Mission || (back.where == coop::Go::Where::Station && back.id.empty())) {
        back = {.where = coop::Go::Where::Station, .id = kHub};
      }
      if (Status s = moveTo(c, back, false); !s) log::error(Category::Game, "online: {}", s.error().message);
    }
  }
  closeEmptyInstances();
  if (tick_ % coop::kTickRate == 0) sendRosters();
  if (tick_ % 6 == 0) sendShips();
  host_.flush();
}

void CoopServer::sendRosters() {
  coop::Roster base;
  for (const Client& c : clients_) {
    if (!c.welcomed) continue;
    std::string where = c.inSpace ? std::string("IN SPACE") : c.at.id;
    if (!c.inSpace) {
      if (c.at.where == coop::Go::Where::Station) {
        where = c.at.id == "cradle" ? "THE CRADLE" : c.at.id == "kourou" ? "KOUROU" : c.at.id;
      } else if (const MissionDef* m = content_.mission(c.at.id)) {
        where = m->name;
      }
    }
    base.players.push_back({.tag = c.tag, .where = where, .squad = c.squad, .inSpace = c.inSpace});
  }
  for (const Client& c : clients_) {
    if (!c.welcomed) continue;
    coop::Roster r = base;
    r.you = c.tag;
    r.squad = c.squad;
    r.invites = c.invites;
    (void)host_.send(c.peer, reliable(coop::encode(r)));
  }
}

void CoopServer::sendShips() {
  coop::Ships all;
  for (const Client& c : clients_) {
    if (c.welcomed && c.inSpace) {
      all.ships.push_back({.tag = c.tag, .shipId = c.ship.shipId, .pos = c.ship.pos, .yaw = c.ship.yaw});
    }
  }
  if (all.ships.size() < 2) return;
  for (const Client& c : clients_) {
    if (!c.welcomed || !c.inSpace) continue;
    coop::Ships others;
    for (const coop::ShipSeen& s : all.ships) {
      if (s.tag != c.tag) others.ships.push_back(s);
    }
    (void)host_.send(c.peer, unreliable(coop::encode(others)));
  }
}

void CoopServer::logEvents(Instance& in) {
  for (const MissionEvent& e : in.world->takeEvents()) {
    switch (e.kind) {
      case MissionEvent::Kind::ObjectiveDone: log::info(Category::Game, "online: objective done: {}", e.text); break;
      case MissionEvent::Kind::MissionComplete:
        log::info(Category::Game, "online: \"{}\" copy {} complete{}", in.place.id, in.id,
                  e.text.empty() ? std::string() : " - won by " + e.text);
        break;
      case MissionEvent::Kind::MissionFailed: log::info(Category::Game, "online: \"{}\" copy {} failed", in.place.id, in.id); break;
      default: break;
    }
  }
}

void CoopServer::shutdown(u32 waitMs) {
  host_.disconnectAll();
  waitForGoodbyes(host_, waitMs);
}

// ================================================================== client

CoopClient::CoopClient(const ContentLibrary& content, JobSystem* jobs, net::Host host, const CoopClientDesc& desc)
    : content_(content),
      jobs_(jobs),
      host_(std::move(host)),
      desc_(desc),
      prediction_([this](const BodyState& from, const PlayerCommand& c) { return stepBody(from, c); },
                  [](const BodyState& a, const BodyState& b) { return glm::length(a.feet - b.feet); }) {}

CoopClient::~CoopClient() = default;

Result<std::unique_ptr<CoopClient>> CoopClient::connect(const ContentLibrary& content, JobSystem* jobs,
                                                        const CoopClientDesc& desc) {
  auto host = net::Host::client(2);  // two: a full server can send us on to another
  if (!host) return tl::unexpected(std::move(host.error()));
  host->simulate(desc.network);
  std::unique_ptr<CoopClient> client(new CoopClient(content, jobs, std::move(*host), desc));
  auto peer = client->host_.connect(desc.host, desc.port);
  if (!peer) return tl::unexpected(std::move(peer.error()));
  client->server_ = *peer;
  log::info(Category::Net, "co-op: connecting to {}:{} as \"{}\"", desc.host, desc.port, desc.loadout.name);
  return client;
}

// The prediction's rule: the body put where `from` says, then one command
// through the same motor and physics the server uses.
BodyState CoopClient::stepBody(const BodyState& from, const PlayerCommand& command) {
  world_->setLocalBody(slot_, from.feet, from.motor);  // nothing moves if it is there already
  world_->predictLocal(kCoopStepSeconds, slot_, command);
  const Operative& me = world_->operative(slot_);
  return {.feet = me.feet, .motor = me.motor.state()};
}

void CoopClient::pumpNetwork() {
  for (const net::Event& e : host_.service(0)) {
    switch (e.type) {
      case net::EventType::Connected:
        if (Status s = host_.send(server_, reliable(coop::encode(coop::Hello{
                                               .loadout = desc_.loadout, .tag = desc_.tag, .start = desc_.start})));
            !s) {
          log::error(Category::Net, "co-op: Hello not sent: {}", s.error().message);
        }
        if (!desc_.friends.empty()) setFriends(desc_.friends);
        break;
      case net::EventType::Disconnected:
        if (redirected_ && e.peer != server_) break;  // the full server's goodbye: the next one is coming
        if (state_ != CoopState::Rejected) {
          state_ = CoopState::Disconnected;
          if (failure_.empty()) failure_ = "the server went away (or could not be reached)";
          log::warn(Category::Net, "co-op: {}", failure_);
        }
        break;
      case net::EventType::Received: onReceived(e.packet); break;
    }
  }
}

void CoopClient::onReceived(const net::Packet& packet) {
  const std::optional<coop::Kind> kind = coop::peekKind(packet.bytes());
  if (!kind) {
    ++stats_.malformed;
    return;
  }
  switch (*kind) {
    case coop::Kind::Welcome:
      if (auto m = coop::decodeWelcome(packet.bytes()); m && state_ == CoopState::Connecting) {
        slot_ = m->slot;
        lastTick_ = m->serverTick;
        state_ = CoopState::Waiting;
        log::info(Category::Net, "co-op: welcomed as slot {} at server tick {}", slot_ + 1, lastTick_);
      } else {
        ++stats_.malformed;
      }
      return;
    case coop::Kind::Reject:
      if (auto m = protocol::decodeReject(packet.bytes())) {
        state_ = CoopState::Rejected;
        failure_ = std::format("rejected: {} (server protocol {}, ours {})", protocol::describe(m->reason),
                               m->serverVersion, coop::kVersion);
        log::error(Category::Net, "co-op: {}", failure_);
      } else {
        ++stats_.malformed;
      }
      return;
    case coop::Kind::Place:
      if (auto m = coop::decodePlace(packet.bytes()); m && state_ != CoopState::Connecting) buildPlace(*m);
      else ++stats_.malformed;
      return;
    case coop::Kind::Snapshot: {
      auto m = coop::decodeSnapshot(packet.bytes());
      if (!m) {
        ++stats_.malformed;
        return;
      }
      ++stats_.snapshots;
      const bool here = m->placeSerial == place_.serial && world_ != nullptr;
      const bool next = pending_ != nullptr && m->placeSerial == pendingPlace_.serial;
      if (!here && !next) {
        ++stats_.otherPlace;  // a place already left, or not built yet
        return;
      }
      if (m->world.tick <= appliedTick_ || (newest_ && newest_->placeSerial == m->placeSerial &&
                                            m->world.tick <= newest_->world.tick)) {
        ++stats_.outOfOrder;
        return;
      }
      lastTick_ = std::max(lastTick_, m->world.tick);
      newest_ = std::move(*m);
      return;
    }
    case coop::Kind::Online: onOnline(packet); return;
    case coop::Kind::Hello:
    case coop::Kind::Commands:
    case coop::Kind::Go:
    case coop::Kind::Launch: ++stats_.malformed; return;  // a client's words, not the server's
  }
}

void CoopClient::onOnline(const net::Packet& packet) {
  const std::optional<coop::OnlineKind> kind = coop::peekOnline(packet.bytes());
  if (!kind) {
    ++stats_.malformed;
    return;
  }
  switch (*kind) {
    case coop::OnlineKind::Roster:
      if (auto m = coop::decodeRoster(packet.bytes())) roster_ = std::move(*m);
      return;
    case coop::OnlineKind::Ships:
      if (auto m = coop::decodeShips(packet.bytes())) ships_ = std::move(m->ships);
      return;
    case coop::OnlineKind::Beam:
      if (auto m = coop::decodeBeam(packet.bytes())) beams_.push_back(std::move(*m));
      return;
    case coop::OnlineKind::Notice:
      if (auto m = coop::decodeNotice(packet.bytes())) {
        log::info(Category::Net, "online: {}", m->text);
        notices_.push_back(std::move(m->text));
      }
      return;
    case coop::OnlineKind::Redirect:
      if (auto m = coop::decodeRedirect(packet.bytes())) {
        // This server is full: on to the one it names, as the same player.
        log::info(Category::Net, "online: {}:{} is full, going to {}:{}", desc_.host, desc_.port, m->host, m->port);
        desc_.host = m->host;
        desc_.port = m->port;
        auto peer = host_.connect(m->host, m->port);
        if (!peer) {
          state_ = CoopState::Disconnected;
          failure_ = std::format("the server was full and {}:{} could not be reached", m->host, m->port);
          return;
        }
        server_ = *peer;
        state_ = CoopState::Connecting;
        redirected_ = true;
      }
      return;
    case coop::OnlineKind::Friends:
    case coop::OnlineKind::Squad:
    case coop::OnlineKind::Ship: ++stats_.malformed; return;
  }
}

void CoopClient::requestGo(const coop::Go& go) {
  if (state_ == CoopState::Connecting || state_ == CoopState::Rejected || state_ == CoopState::Disconnected) return;
  if (Status s = host_.send(server_, reliable(coop::encode(go))); !s) {
    log::warn(Category::Net, "online: go request not sent: {}", s.error().message);
  }
  host_.flush();
}

void CoopClient::sendShip(const coop::Ship& ship) {
  if (!place_.space || ticks_ - lastShipTick_ < 6) return;
  lastShipTick_ = ticks_;
  (void)host_.send(server_, unreliable(coop::encode(ship)));
}

void CoopClient::setFriends(std::vector<std::string> tags) {
  desc_.friends = std::move(tags);
  if (state_ == CoopState::Connecting && !server_.valid()) return;
  (void)host_.send(server_, reliable(coop::encode(coop::Friends{.tags = desc_.friends})));
}

void CoopClient::squad(coop::SquadAction::Act act, const std::string& tag) {
  (void)host_.send(server_, reliable(coop::encode(coop::SquadAction{.act = act, .tag = tag})));
  host_.flush();
}

// The replica of a place: the same site and physics, our body only.
void CoopClient::buildPlace(const coop::Place& place) {
  if (place.space) {  // in the ship: nothing to build
    pending_.reset();
    pendingPlace_ = place;
    pendingReady_ = true;
    log::info(Category::Game, "online: out in space");
    if (world_ == nullptr && state_ != CoopState::Playing) adoptPlace();
    return;
  }
  const u8 slot = place.slot;  // ours there (slot_ stays the current place's until adoptPlace)
  const std::optional<MissionDef> def = placeDef(content_, place.station, place.id);
  if (!def) {
    state_ = CoopState::Disconnected;
    failure_ = std::format("the server went to mission \"{}\", which this game does not have", place.id);
    log::error(Category::Net, "co-op: {}", failure_);
    host_.disconnect(server_);
    return;
  }
  std::vector<Loadout> loadouts(slot + 1u, Loadout{.name = ""});
  loadouts[slot] = desc_.loadout;
  auto world = MissionWorld::create(*def, content_, jobs_, loadouts);
  if (!world) {
    state_ = CoopState::Disconnected;
    failure_ = std::format("could not build \"{}\": {}", place.id, world.error().message);
    log::error(Category::Net, "co-op: {}", failure_);
    host_.disconnect(server_);
    return;
  }
  (*world)->makeReplica(slot);
  pending_ = std::move(*world);
  pendingPlace_ = place;
  pendingReady_ = true;
  log::info(Category::Game, "co-op: the server moved everyone to {} \"{}\" (place {})",
            place.station ? "the station" : "the mission", place.id, place.serial);
  if (world_ == nullptr && state_ != CoopState::Playing) adoptPlace();  // the first place: nothing to hand over
}

void CoopClient::adoptPlace() {
  if (!pendingReady_) return;
  pendingReady_ = false;
  world_ = std::move(pending_);
  place_ = pendingPlace_;
  if (newest_ && newest_->placeSerial != place_.serial) newest_.reset();
  if (world_ == nullptr) {  // space
    state_ = CoopState::Playing;
    return;
  }
  slot_ = place_.slot;
  const Operative& me = world_->operative(slot_);
  serverBody_ = {.feet = me.feet, .motor = me.motor.state()};
  prediction_.reset(serverBody_);
  state_ = CoopState::Playing;
}

void CoopClient::applyNewestSnapshot() {
  if (!newest_ || world_ == nullptr || newest_->placeSerial != place_.serial) return;
  const coop::Snapshot snap = std::move(*newest_);
  newest_.reset();
  appliedTick_ = snap.world.tick;
  world_->applySnapshot(snap.world, slot_);
  for (const WorldSnapshot::Op& o : snap.world.operatives) {
    if (o.slot != slot_) continue;
    serverBody_ = {.feet = o.feet, .motor = o.motor};
    // The server's word on our body, for the command it last applied.
    if (prediction_.reconcile(o.lastCommand, serverBody_, kReconcileEpsilon)) {
      const BodyState& now = prediction_.current();
      world_->setLocalBody(slot_, now.feet, now.motor);
    }
  }
}

void CoopClient::step(const PlayerCommand& command, bool skip) {
  ++ticks_;
  pumpNetwork();
  if (state_ != CoopState::Playing || world_ == nullptr) {
    host_.flush();
    return;
  }
  applyNewestSnapshot();
  prediction_.predict(++seq_, command);
  world_->stepReplica(kCoopStepSeconds);
  sendCommands(skip);
}

void CoopClient::sendCommands(bool skip) {
  // Everything not acknowledged yet, up to the packet's limit.
  const u32 first = std::max(prediction_.lastAcked() + 1, seq_ >= coop::kMaxCommandsPerPacket
                                                              ? seq_ - coop::kMaxCommandsPerPacket + 1
                                                              : 1u);
  coop::Commands message{.newestSeq = seq_, .commands = prediction_.inputsSince(first), .skip = skip, .viewTick = appliedTick_};
  if (message.commands.empty()) return;
  if (Status s = host_.send(server_, unreliable(coop::encode(message))); !s) {
    log::debug(Category::Net, "co-op: commands not sent: {}", s.error().message);
  }
  host_.flush();
}

void CoopClient::requestLaunch(const std::string& missionId) {
  if (state_ != CoopState::Playing) return;
  if (Status s = host_.send(server_, reliable(coop::encode(coop::Launch{.missionId = missionId}))); !s) {
    log::warn(Category::Net, "co-op: launch request not sent: {}", s.error().message);
    return;
  }
  log::info(Category::Game, "co-op: asked the server to launch \"{}\"", missionId);
}

void CoopClient::disconnect(u32 waitMs) {
  if (state_ == CoopState::Disconnected || state_ == CoopState::Rejected) return;
  host_.disconnect(server_);
  waitForGoodbyes(host_, waitMs);
  state_ = CoopState::Disconnected;
  failure_ = "left";
}

f32 CoopClient::predictionError() const noexcept {
  if (world_ == nullptr) return 0.0f;
  return glm::length(world_->operative(slot_).feet - serverBody_.feet);
}

CoopClientStats CoopClient::stats() const noexcept {
  CoopClientStats s = stats_;
  s.prediction = prediction_.stats();
  return s;
}

}  // namespace playground::game::erebus
