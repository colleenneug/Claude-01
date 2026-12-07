// =============================================================================
//  erebus/Coop.cpp — Erebus Cradle's co-op server and client (Coop.h).
// =============================================================================

#include "playground/game/erebus/Coop.h"

#include "playground/core/Log.h"
#include "playground/game/erebus/Site.h"

#include <algorithm>
#include <chrono>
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
  if (desc.maxPlayers < 1 || desc.maxPlayers > coop::kMaxPlayers) {
    return fail(Errc::InvalidArgument, "co-op takes 1..{} players, not {}", coop::kMaxPlayers, desc.maxPlayers);
  }
  auto host = net::Host::listen(desc.port, desc.maxPlayers + 2);  // room to say "full" to a few more
  if (!host) return tl::unexpected(std::move(host.error()));
  host->simulate(desc.network);
  std::unique_ptr<CoopServer> server(new CoopServer(content, jobs, std::move(*host), desc));
  const bool station = desc.startMission.empty();
  if (Status s = server->enterPlace(station, station ? kHub : desc.startMission); !s) return tl::unexpected(s.error());
  log::info(Category::Net, "co-op server: protocol {}, UDP port {}, up to {} players, starting at {} \"{}\"",
            coop::kVersion, server->port(), desc.maxPlayers, station ? "the station" : "the mission",
            server->place_.id);
  return server;
}

CoopServer::~CoopServer() = default;

usize CoopServer::playerCount() const noexcept {
  return static_cast<usize>(std::count_if(clients_.begin(), clients_.end(), [](const Client& c) { return c.welcomed; }));
}

CoopServer::Client* CoopServer::find(net::Peer peer) {
  const auto it = std::find_if(clients_.begin(), clients_.end(), [&](const Client& c) { return c.peer == peer; });
  return it == clients_.end() ? nullptr : &*it;
}

// A fresh world for everyone: one body per slot up to the highest held
// (a slot nobody holds stands absent).
Status CoopServer::enterPlace(bool station, const std::string& id) {
  const std::optional<MissionDef> def = placeDef(content_, station, id);
  if (!def) return fail(Errc::InvalidArgument, "no mission \"{}\"", id);
  usize players = 1;
  for (usize s = 0; s < slots_.size(); ++s) {
    if (slots_[s]) players = s + 1;
  }
  std::vector<Loadout> loadouts(players);
  for (usize s = 0; s < players; ++s) loadouts[s] = slots_[s].value_or(Loadout{.name = ""});
  auto world = MissionWorld::create(*def, content_, jobs_, loadouts);
  if (!world) return tl::unexpected(std::move(world.error()));
  world_ = std::move(*world);
  // A slot nobody holds is absent; but with nobody here at all, slot 0
  // stands waiting for the first to join (a world with every player out
  // has failed).
  const bool anyone = std::any_of(slots_.begin(), slots_.end(), [](const auto& s) { return s.has_value(); });
  for (usize s = 0; s < players; ++s) {
    if (!slots_[s] && anyone) world_->setAbsent(s);
    playedHere_[s] = slots_[s].has_value();
  }
  world_->start();
  place_ = {.serial = place_.serial + 1, .station = station, .id = id};
  endedFor_ = 0.0f;
  ++stats_.placeChanges;
  for (const Client& c : clients_) {
    if (c.welcomed) sendPlace(c.peer);
  }
  log::info(Category::Game, "co-op: everyone to {} \"{}\" (place {}), {} player(s)",
            station ? "the station" : "the mission", id, place_.serial, playerCount());
  return {};
}

Status CoopServer::launch(const std::string& missionId) {
  if (!place_.station) return fail(Errc::InvalidState, "launch \"{}\": already in mission \"{}\"", missionId, place_.id);
  const MissionDef* m = content_.mission(missionId);
  if (m == nullptr) return fail(Errc::InvalidArgument, "launch: no mission \"{}\"", missionId);
  if (!buildSite(m->layout)) return fail(Errc::Unsupported, "launch: mission \"{}\"'s site is not ported", missionId);
  return enterPlace(false, missionId);
}

void CoopServer::sendPlace(net::Peer peer) {
  if (Status s = host_.send(peer, reliable(coop::encode(place_))); !s) {
    log::warn(Category::Net, "co-op: place not sent to peer {}: {}", peer.id, s.error().message);
  }
}

void CoopServer::pumpNetwork(u32 timeoutMs) {
  for (const net::Event& e : host_.service(timeoutMs)) {
    switch (e.type) {
      case net::EventType::Connected:
        clients_.push_back(Client{.peer = e.peer});
        log::info(Category::Net, "co-op: peer {} connected, waiting for Hello", e.peer.id);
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
    log::info(Category::Net, "co-op: {} (slot {}) left", slots_[c->slot] ? slots_[c->slot]->name : "?", c->slot + 1);
    slots_[c->slot].reset();
    world_->setAbsent(c->slot);
  }
  std::erase_if(clients_, [&](const Client& x) { return x.peer == peer; });
  // Nobody left: back to the start, fresh, for whoever comes next.
  if (playerCount() == 0) {
    const bool station = desc_.startMission.empty();
    if (Status s = enterPlace(station, station ? kHub : desc_.startMission); !s) {
      log::error(Category::Game, "co-op: could not go back to the start: {}", s.error().message);
    }
  }
}

void CoopServer::onReceived(net::Peer peer, const net::Packet& packet) {
  Client* c = find(peer);
  if (c == nullptr) return;
  const std::optional<coop::Kind> kind = coop::peekKind(packet.bytes());
  if (!kind) {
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
      if (!m || !c->welcomed) {
        ++stats_.malformed;
        return;
      }
      c->commands.receive(m->newestSeq, m->commands);
      if (m->newestSeq >= c->newestSkipSeq) {  // an older packet's vote is out of date
        c->newestSkipSeq = m->newestSeq;
        c->skip = m->skip;
      }
      return;
    }
    case coop::Kind::Launch: {
      auto m = coop::decodeLaunch(packet.bytes());
      if (!m || !c->welcomed) {
        ++stats_.malformed;
        return;
      }
      log::info(Category::Game, "co-op: slot {} asks to launch \"{}\"", c->slot + 1, m->missionId);
      if (Status s = launch(m->missionId); !s) log::info(Category::Game, "co-op: launch refused: {}", s.error().message);
      return;
    }
    case coop::Kind::Welcome:
    case coop::Kind::Reject:
    case coop::Kind::Place:
    case coop::Kind::Snapshot: ++stats_.malformed; return;  // the server's own words, not a client's
  }
}

void CoopServer::onHello(Client& client, const coop::Hello& hello) {
  if (hello.version != coop::kVersion) {
    ++stats_.rejected;
    log::warn(Category::Net, "co-op: peer {} speaks protocol {}, not {}: rejected", client.peer.id, hello.version,
              coop::kVersion);
    (void)host_.send(client.peer, reliable(protocol::encode(protocol::Reject{
                                      .reason = protocol::RejectReason::VersionMismatch, .serverVersion = coop::kVersion})));
    host_.disconnectAfterSending(client.peer);
    return;
  }
  // The lowest slot nobody holds.
  usize slot = slots_.size();
  for (usize s = 0; s < desc_.maxPlayers; ++s) {
    if (!slots_[s]) {
      slot = s;
      break;
    }
  }
  if (slot >= desc_.maxPlayers) {
    ++stats_.rejected;
    log::warn(Category::Net, "co-op: \"{}\" turned away: {} players already", hello.loadout.name, desc_.maxPlayers);
    (void)host_.send(client.peer, reliable(protocol::encode(protocol::Reject{
                                      .reason = protocol::RejectReason::ServerFull, .serverVersion = coop::kVersion})));
    host_.disconnectAfterSending(client.peer);
    return;
  }
  Loadout loadout = hello.loadout;
  if (loadout.name.empty()) loadout.name = std::format("OPERATIVE {}", slot + 1);
  slots_[slot] = loadout;
  client.slot = static_cast<u8>(slot);
  client.welcomed = true;
  ++stats_.joined;
  // A body for them: a new one at the spawn, or the one they left. In the
  // middle of a mission a body left behind stays out until the hideout.
  if (slot >= world_->operatives().size()) {
    (void)world_->addPlayer(loadout);
  } else if (place_.station || !playedHere_[slot]) {
    world_->rejoin(slot, loadout);
  }
  playedHere_[slot] = true;
  log::info(Category::Net, "co-op: \"{}\" joined as slot {} ({} player(s))", loadout.name, slot + 1, playerCount());
  (void)host_.send(client.peer, reliable(coop::encode(coop::Welcome{.slot = client.slot, .serverTick = tick_})));
  sendPlace(client.peer);
}

void CoopServer::step() {
  ++tick_;
  // Each player's next command, or an idle tick.
  std::vector<PlayerCommand> commands(world_->operatives().size(), PlayerCommand{.idle = true});
  std::vector<u32> applied(world_->operatives().size(), 0);
  bool everyoneSkips = playerCount() > 0;
  for (Client& c : clients_) {
    if (!c.welcomed || c.slot >= commands.size()) continue;
    c.commands.tick([&](u32, const PlayerCommand& command) { commands[c.slot] = command; });
    applied[c.slot] = c.commands.lastApplied();
    everyoneSkips = everyoneSkips && c.skip;
  }
  if (world_->cutscenePlaying() && everyoneSkips) {
    log::info(Category::Game, "co-op: every player skipped \"{}\"", world_->cutscene());
    world_->skipCutscene();
  }
  world_->step(kCoopStepSeconds, commands);
  logEvents();

  if (tick_ % coop::kSnapshotEveryTicks == 0 && playerCount() > 0) {
    const std::vector<std::byte> bytes =
        coop::encode(coop::Snapshot{.placeSerial = place_.serial, .world = world_->snapshot(tick_, applied)});
    for (const Client& c : clients_) {
      if (!c.welcomed) continue;
      if (Status s = host_.send(c.peer, unreliable(bytes)); s) {
        ++stats_.snapshotsSent;
        stats_.snapshotBytes += bytes.size();
      }
    }
  }

  // The mission's end: everyone back to the hideout.
  if (!place_.station && playerCount() > 0 && (world_->failed() || (world_->complete() && !world_->cutscenePlaying()))) {
    endedFor_ += kCoopStepSeconds;
    if (endedFor_ >= (world_->failed() ? kAfterFailed : kAfterComplete)) {
      if (world_->failed()) ++stats_.missionsFailed;
      else ++stats_.missionsCompleted;
      if (Status s = enterPlace(true, kHub); !s) log::error(Category::Game, "co-op: {}", s.error().message);
    }
  }
  host_.flush();
}

void CoopServer::logEvents() {
  for (const MissionEvent& e : world_->takeEvents()) {
    switch (e.kind) {
      case MissionEvent::Kind::ObjectiveDone: log::info(Category::Game, "co-op: objective done: {}", e.text); break;
      case MissionEvent::Kind::MissionComplete: log::info(Category::Game, "co-op: mission \"{}\" complete", place_.id); break;
      case MissionEvent::Kind::MissionFailed: log::info(Category::Game, "co-op: mission \"{}\" failed", place_.id); break;
      case MissionEvent::Kind::PlayerOut: log::info(Category::Game, "co-op: slot {} is out", e.player + 1); break;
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
  auto host = net::Host::client();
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
        if (Status s = host_.send(server_, reliable(coop::encode(coop::Hello{.loadout = desc_.loadout}))); !s) {
          log::error(Category::Net, "co-op: Hello not sent: {}", s.error().message);
        }
        break;
      case net::EventType::Disconnected:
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
    case coop::Kind::Hello:
    case coop::Kind::Commands:
    case coop::Kind::Launch: ++stats_.malformed; return;  // a client's words, not the server's
  }
}

// The replica of a place: the same site and physics, our body only.
void CoopClient::buildPlace(const coop::Place& place) {
  const std::optional<MissionDef> def = placeDef(content_, place.station, place.id);
  if (!def) {
    state_ = CoopState::Disconnected;
    failure_ = std::format("the server went to mission \"{}\", which this game does not have", place.id);
    log::error(Category::Net, "co-op: {}", failure_);
    host_.disconnect(server_);
    return;
  }
  std::vector<Loadout> loadouts(slot_ + 1u, Loadout{.name = ""});
  loadouts[slot_] = desc_.loadout;
  auto world = MissionWorld::create(*def, content_, jobs_, loadouts);
  if (!world) {
    state_ = CoopState::Disconnected;
    failure_ = std::format("could not build \"{}\": {}", place.id, world.error().message);
    log::error(Category::Net, "co-op: {}", failure_);
    host_.disconnect(server_);
    return;
  }
  (*world)->makeReplica(slot_);
  pending_ = std::move(*world);
  pendingPlace_ = place;
  log::info(Category::Game, "co-op: the server moved everyone to {} \"{}\" (place {})",
            place.station ? "the station" : "the mission", place.id, place.serial);
  if (world_ == nullptr) adoptPlace();  // the first place: nothing to hand over
}

void CoopClient::adoptPlace() {
  if (pending_ == nullptr) return;
  world_ = std::move(pending_);
  place_ = pendingPlace_;
  if (newest_ && newest_->placeSerial != place_.serial) newest_.reset();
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
  coop::Commands message{.newestSeq = seq_, .commands = prediction_.inputsSince(first), .skip = skip};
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
