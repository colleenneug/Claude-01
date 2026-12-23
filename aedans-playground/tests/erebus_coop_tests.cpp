// Erebus Cradle co-op (erebus/Coop.h, erebus/CoopProtocol.h), with real
// UDP on this machine and no window:
//   - every message survives the wire, and a short or foreign packet is
//     refused, not misread;
//   - a 2D playfield client is told "wrong version"; a third player on a
//     two-player server is told "full";
//   - END TO END: two clients join the server at the Kourou hideout, one
//     walks to THE PAD and launches Mission 1, both are taken into it, two
//     bots play it on their replicas (their commands the only thing they
//     send) until the street is clear, and both are brought back to the
//     hideout; on the way, what each client shows (the other player, every
//     Cyber, the objective) is checked against the server's world, and each
//     client's predicted body against the server's.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/Bot.h"
#include "playground/game/erebus/Coop.h"
#include "playground/game/erebus/CoopProtocol.h"
#include "playground/net/Host.h"

#include <algorithm>
#include <chrono>
#include <memory>
#include <string>
#include <thread>
#include <vector>

#include <glm/geometric.hpp>

using namespace playground;
using namespace playground::game::erebus;

namespace {

const ContentLibrary& library() {
  static const ContentLibrary loaded = [] {
    auto result = ContentLibrary::load(EREBUS_CONTENT_DIR);
    REQUIRE(result.has_value());
    return std::move(*result);
  }();
  return loaded;
}

std::unique_ptr<CoopServer> startServer(u32 maxPlayers = 2, std::string startMission = {}) {
  auto server = CoopServer::start(library(), nullptr,
                                  {.port = 0, .maxPlayers = maxPlayers, .startMission = std::move(startMission)});
  REQUIRE(server.has_value());
  return std::move(*server);
}

std::unique_ptr<CoopClient> join(const CoopServer& server, std::string name) {
  auto client = CoopClient::connect(library(), nullptr,
                                    {.port = server.port(), .loadout = Loadout{.name = std::move(name)}});
  REQUIRE(client.has_value());
  return std::move(*client);
}

// One tick everywhere, as fast as the machine goes (lockstep: the server,
// then each client with its command).
void tick(CoopServer& server, std::span<CoopClient* const> clients, std::span<const PlayerCommand> commands = {},
          bool skip = false) {
  server.pumpNetwork(0);
  server.step();
  for (usize i = 0; i < clients.size(); ++i) {
    clients[i]->step(i < commands.size() ? commands[i] : PlayerCommand{}, skip);
  }
}

bool allPlaying(std::span<CoopClient* const> clients) {
  return std::all_of(clients.begin(), clients.end(), [](const CoopClient* c) { return c->state() == CoopState::Playing; });
}

// Ticks until every client plays (with a little wall-clock patience for UDP).
void waitUntilPlaying(CoopServer& server, std::span<CoopClient* const> clients) {
  for (int i = 0; i < 2000 && !allPlaying(clients); ++i) {
    tick(server, clients);
    std::this_thread::sleep_for(std::chrono::microseconds(500));
  }
  REQUIRE(allPlaying(clients));
}

WorldSnapshot sampleSnapshot() {
  auto world = MissionWorld::create(*library().mission("tutorial_earth"), library(), nullptr,
                                    std::vector<Loadout>{Loadout{.name = "ONE"}, Loadout{.name = "TWO"}});
  REQUIRE(world.has_value());
  (*world)->start();
  (*world)->hurtHostile(0, 1e6f, 1);
  for (int i = 0; i < 10; ++i) (*world)->step(kCoopStepSeconds, std::span<const PlayerCommand>{});
  const u32 acked[2] = {17, 23};
  return (*world)->snapshot(99, acked);
}

}  // namespace

// ---------------------------------------------------------------- the wire

TEST_CASE("co-op messages come back off the wire as they went on") {
  const coop::Hello hello{.loadout = {.name = "ADA", .primary = "kestrel", .maxHp = 120.0f, .damageReduction = 0.25f,
                                      .harness = 2}};
  const auto h = coop::decodeHello(coop::encode(hello));
  REQUIRE(h);
  CHECK(h->version == coop::kVersion);
  CHECK(h->loadout.name == "ADA");
  CHECK(h->loadout.primary == "kestrel");
  CHECK(h->loadout.sidearm == "sidearm");
  CHECK(h->loadout.maxHp == 120.0f);
  CHECK(h->loadout.damageReduction == 0.25f);
  CHECK(h->loadout.harness == 2);

  const auto w = coop::decodeWelcome(coop::encode(coop::Welcome{.slot = 1, .serverTick = 4242}));
  REQUIRE(w);
  CHECK(w->slot == 1);
  CHECK(w->serverTick == 4242);

  const coop::Place place{.serial = 7, .station = false, .id = "tutorial_earth"};
  CHECK(coop::decodePlace(coop::encode(place)) == place);
  CHECK(coop::decodeLaunch(coop::encode(coop::Launch{.missionId = "tutorial_earth"}))->missionId == "tutorial_earth");

  // Commands: only the newest kMaxCommandsPerPacket travel, oldest first.
  coop::Commands commands{.newestSeq = 20, .skip = true};
  for (int i = 0; i < 12; ++i) {
    commands.commands.push_back({.move = {.move = {0.5f, -1.0f}, .jump = i % 2 == 0}, .yaw = static_cast<f32>(i) * 0.1f,
                                 .pitch = -0.3f, .fire = i == 11, .select = static_cast<i8>(i % 3 - 1)});
  }
  const auto c = coop::decodeCommands(coop::encode(commands));
  REQUIRE(c);
  CHECK(c->newestSeq == 20);
  CHECK(c->skip);
  REQUIRE(c->commands.size() == coop::kMaxCommandsPerPacket);
  CHECK(c->commands.back().yaw == 1.1f);
  CHECK(c->commands.back().fire);
  CHECK(c->commands.back().select == commands.commands.back().select);
  CHECK(c->commands.front().yaw == commands.commands[4].yaw);
  CHECK(c->commands.front().move.move == glm::vec2(0.5f, -1.0f));

  // A whole snapshot of Mission 1, bit for bit where it matters.
  const WorldSnapshot snap = sampleSnapshot();
  const std::vector<std::byte> bytes = coop::encode(coop::Snapshot{.placeSerial = 3, .world = snap});
  MESSAGE("a Mission 1 snapshot for two players: ", bytes.size(), " bytes");
  CHECK(bytes.size() < 2000);
  const auto s = coop::decodeSnapshot(bytes);
  REQUIRE(s);
  CHECK(s->placeSerial == 3);
  CHECK(s->world.tick == 99);
  CHECK(s->world.missionTime == snap.missionTime);
  CHECK(s->world.cutscene == snap.cutscene);
  REQUIRE(s->world.operatives.size() == 2);
  CHECK(s->world.operatives[1].name == "TWO");
  CHECK(s->world.operatives[0].lastCommand == 17);
  CHECK(s->world.operatives[1].lastCommand == 23);
  CHECK(s->world.operatives[1].kills == 1);
  CHECK(s->world.operatives[0].feet == snap.operatives[0].feet);
  CHECK(s->world.operatives[0].motor.eyeHeight == snap.operatives[0].motor.eyeHeight);
  CHECK(s->world.operatives[0].guns[0].weaponId == snap.operatives[0].guns[0].weaponId);
  REQUIRE(s->world.hostiles.size() == snap.hostiles.size());
  CHECK(s->world.hostiles[0].state == HostileState::Dying);
  CHECK(s->world.hostiles[1].asleep);
  CHECK(s->world.hostiles[3].pos == snap.hostiles[3].pos);
  CHECK(s->world.supplies.size() == 1);
  CHECK(s->world.operatives[0].phaseStage == PhaseStage::None);

  // A Marauder up out of cover with its cannon levelled, a Scarab mid-lunge
  // and one climbing: the poses travel (and a Cyber with none costs a bit).
  WorldSnapshot attacking = snap;
  REQUIRE(attacking.hostiles.size() >= 4);
  WorldSnapshot::Foe& aiming = attacking.hostiles[1];
  aiming.aimRaise = 1.0f;
  aiming.cooldown = 0.3f;
  aiming.sinceAttack = 0.05f;
  aiming.crouch = 0.25f;
  aiming.lean = -0.5f;
  aiming.aimPoint = {1.0f, 1.2f, -3.0f};
  WorldSnapshot::Foe& biting = attacking.hostiles[2];
  biting.lungeT = 0.31f;
  biting.lungeDir = {0.0f, 0.0f, -1.0f};
  attacking.hostiles[3].climbing = true;
  const auto posed = coop::decodeSnapshot(coop::encode(coop::Snapshot{.placeSerial = 4, .world = attacking}));
  REQUIRE(posed);
  const WorldSnapshot::Foe& gotAim = posed->world.hostiles[1];
  CHECK(gotAim.aimRaise == 1.0f);
  CHECK(gotAim.cooldown == 0.3f);
  CHECK(gotAim.sinceAttack == 0.05f);
  CHECK(gotAim.crouch == 0.25f);
  CHECK(gotAim.lean == -0.5f);
  CHECK(gotAim.aimPoint == aiming.aimPoint);
  CHECK(posed->world.hostiles[2].lungeT == 0.31f);
  CHECK(posed->world.hostiles[2].lungeDir == biting.lungeDir);
  CHECK(posed->world.hostiles[3].climbing);
  CHECK(posed->world.hostiles[4].lungeT == -1.0f);

  // A Wraith mid PHASE STEP: the run travels with it.
  WorldSnapshot phasing = snap;
  WorldSnapshot::Op& wraith = phasing.operatives[1];
  wraith.phaseStage = PhaseStage::Dash;
  wraith.phaseT = 0.4f;
  wraith.phaseYaw = 1.25f;
  wraith.phaseLeg = 2;
  wraith.phasePath = {glm::vec3(1.0f, 0.0f, 2.0f), glm::vec3(7.0f, 0.0f, 5.0f), glm::vec3(13.0f, 0.0f, 2.0f),
                      glm::vec3(19.0f, 0.5f, 5.0f)};
  const auto p = coop::decodeSnapshot(coop::encode(coop::Snapshot{.placeSerial = 3, .world = phasing}));
  REQUIRE(p);
  const WorldSnapshot::Op& back = p->world.operatives[1];
  CHECK(back.phaseStage == PhaseStage::Dash);
  CHECK(back.phaseT == 0.4f);
  CHECK(back.phaseYaw == 1.25f);
  CHECK(back.phaseLeg == 2);
  CHECK(back.phasePath == wraith.phasePath);
  CHECK(back.name == "TWO");  // and what follows it still reads right

  // An Oracle's SYSTEMS BREACH disc in flight: the run travels with it too.
  WorldSnapshot breaching = snap;
  WorldSnapshot::Op& oracle = breaching.operatives[0];
  oracle.breachStage = BreachStage::Flight;
  oracle.breachT = 0.12f;
  oracle.breachDisc = glm::vec3(4.0f, 1.6f, -2.0f);
  oracle.breachDiscVel = glm::vec3(22.0f, 1.5f, 3.0f);
  oracle.breachCaught = 2;
  const auto b = coop::decodeSnapshot(coop::encode(coop::Snapshot{.placeSerial = 4, .world = breaching}));
  REQUIRE(b);
  const WorldSnapshot::Op& thrown = b->world.operatives[0];
  CHECK(thrown.breachStage == BreachStage::Flight);
  CHECK(thrown.breachT == 0.12f);
  CHECK(thrown.breachDisc == oracle.breachDisc);
  CHECK(thrown.breachDiscVel == oracle.breachDiscVel);
  CHECK(thrown.breachCaught == 2);
  CHECK(thrown.harnessLeft == oracle.harnessLeft);  // and what follows it still reads right
  CHECK(b->world.operatives[1].name == "TWO");
  CHECK(s->world.operatives[0].breachStage == BreachStage::None);

  // A Bulwark's AEGIS BARRIER covering them: the run travels too.
  WorldSnapshot shielding = snap;
  WorldSnapshot::Op& bulwark = shielding.operatives[1];
  bulwark.aegisStage = AegisStage::Cover;
  bulwark.aegisT = 0.3f;
  bulwark.overshield = bulwark.overshieldMax = 60.0f;
  const auto a = coop::decodeSnapshot(coop::encode(coop::Snapshot{.placeSerial = 5, .world = shielding}));
  REQUIRE(a);
  const WorldSnapshot::Op& covered = a->world.operatives[1];
  CHECK(covered.aegisStage == AegisStage::Cover);
  CHECK(covered.aegisT == 0.3f);
  CHECK(covered.overshield == 60.0f);
  CHECK(covered.name == "TWO");  // and what follows it still reads right
  CHECK(s->world.operatives[0].aegisStage == AegisStage::None);

  // Cut short anywhere, or read as another kind: refused.
  for (usize cut : {usize{1}, bytes.size() / 2, bytes.size() - 1}) {
    CHECK_FALSE(coop::decodeSnapshot(std::span(bytes).first(cut)));
  }
  CHECK_FALSE(coop::decodePlace(bytes));
  CHECK_FALSE(coop::peekKind({}));
}

TEST_CASE("co-op Hello keeps the 2D playfield's layout, so either server can refuse the other politely") {
  // Our Hello read by the 2D server: its version is ours.
  const auto asTwoD = game::protocol::decodeHello(coop::encode(coop::Hello{.loadout = {.name = "ADA"}}));
  REQUIRE(asTwoD);
  CHECK(asTwoD->version == coop::kVersion);
  CHECK(asTwoD->name == "ADA");
  // The 2D client's Hello read here: its version is its own.
  const auto ours = coop::decodeHello(game::protocol::encode(game::protocol::Hello{.name = "2d"}));
  REQUIRE(ours);
  CHECK(ours->version == game::protocol::kVersion);
}

// --------------------------------------------------------------- refusals

TEST_CASE("co-op: a third player on a two-player server is turned away; a 2D client is told the version") {
  auto server = startServer(2);
  auto a = join(*server, "A");
  auto b = join(*server, "B");
  auto c = join(*server, "C");
  CoopClient* clients[] = {a.get(), b.get(), c.get()};
  for (int i = 0; i < 2000 && c->state() != CoopState::Rejected; ++i) {
    tick(*server, clients);
    std::this_thread::sleep_for(std::chrono::microseconds(500));
  }
  CHECK(a->state() == CoopState::Playing);
  CHECK(b->state() == CoopState::Playing);
  CHECK(c->state() == CoopState::Rejected);
  CHECK(c->failure().find("full") != std::string::npos);
  CHECK(server->playerCount() == 2);
  CHECK(a->slot() != b->slot());

  // A 2D playfield client's Hello (protocol 4), by hand.
  auto raw = net::Host::client();
  REQUIRE(raw);
  auto peer = raw->connect("127.0.0.1", server->port());
  REQUIRE(peer);
  std::optional<game::protocol::Reject> reject;
  for (int i = 0; i < 2000 && !reject; ++i) {
    for (const net::Event& e : raw->service(0)) {
      if (e.type == net::EventType::Connected) {
        REQUIRE(raw->send(*peer, net::Packet(net::Channel::Reliable,
                                             game::protocol::encode(game::protocol::Hello{.name = "2d"}))));
      } else if (e.type == net::EventType::Received) {
        reject = game::protocol::decodeReject(e.packet.bytes());
      }
    }
    tick(*server, std::span<CoopClient* const>(clients, 2));
    std::this_thread::sleep_for(std::chrono::microseconds(500));
  }
  REQUIRE(reject);
  CHECK(reject->reason == game::protocol::RejectReason::VersionMismatch);
  CHECK(reject->serverVersion == coop::kVersion);
}

// ------------------------------------------------------------- end to end

TEST_CASE("end to end co-op: the hideout, THE PAD, Mission 1 played by two over UDP, and back") {
  auto server = startServer(2);
  auto a = join(*server, "ADA");
  auto b = join(*server, "BRAM");
  CoopClient* clients[] = {a.get(), b.get()};
  waitUntilPlaying(*server, clients);
  REQUIRE(a->place().station);
  CHECK(a->place().id == "kourou");
  CHECK(b->place().id == a->place().id);
  CHECK(b->place().instance == a->place().instance);  // the same copy of the hideout
  REQUIRE(server->world().operatives().size() == 2);
  CHECK(server->world().operative(a->slot()).name == "ADA");
  CHECK(server->world().operative(b->slot()).name == "BRAM");

  // At the hideout: both bots walk to THE PAD.
  MissionBot botA{.player = a->slot()}, botB{.player = b->slot()};
  for (int i = 0; i < 120 * 30 && !botA.atPad(*a->world()); ++i) {
    const PlayerCommand commands[] = {botA.think(*a->world()), botB.think(*b->world())};
    tick(*server, clients, commands);
  }
  REQUIRE(botA.atPad(*a->world()));
  // A stops there. Half a second on, the server has A where A's own client
  // put it, and B sees A there too.
  for (int i = 0; i < 60; ++i) tick(*server, clients);
  const glm::vec3 atPad = server->world().operative(a->slot()).feet;
  CHECK(glm::length(a->world()->operative(a->slot()).feet - atPad) < 1e-3f);
  CHECK(glm::length(b->world()->operative(a->slot()).feet - atPad) < 0.05f);
  CHECK(server->world().terminalInReach(a->slot())->id == "pad");

  // A asks B into a squad (by gamer tag, off the roster) and B accepts:
  // a squad goes into missions together.
  for (int i = 0; i < 400 && (a->roster().you.empty() || b->roster().you.empty()); ++i) tick(*server, clients);
  REQUIRE_FALSE(a->roster().you.empty());
  CHECK(a->roster().players.size() == 2);
  a->squad(coop::SquadAction::Act::Invite, b->tag());
  for (int i = 0; i < 400 && b->roster().invites.empty(); ++i) tick(*server, clients);
  REQUIRE(b->roster().invites.size() == 1);
  CHECK(b->roster().invites.front() == a->tag());
  b->squad(coop::SquadAction::Act::Accept, a->tag());
  for (int i = 0; i < 400 && (b->roster().squad == 0 || b->roster().squad != a->roster().squad); ++i) tick(*server, clients);
  CHECK(b->roster().squad != 0);
  CHECK(b->roster().squad == a->roster().squad);

  // A launches Mission 1 from THE PAD; the squad goes.
  a->requestLaunch("tutorial_earth");
  for (int i = 0; i < 200 && !(a->placePending() && b->placePending()); ++i) tick(*server, clients);
  REQUIRE(a->placePending());
  REQUIRE(b->placePending());
  CHECK(a->pendingPlace().id == "tutorial_earth");
  CHECK_FALSE(a->pendingPlace().station);
  a->adoptPlace();
  b->adoptPlace();
  REQUIRE(server->place().id == "tutorial_earth");

  // Mission 1, two bots, skipping the cutscenes; every couple of seconds
  // what the clients show is held against the server's world.
  botA = MissionBot{.player = a->slot()};
  botB = MissionBot{.player = b->slot()};
  u32 checks = 0;
  f32 worstOther = 0.0f, worstFoe = 0.0f;
  bool sawComplete = false;
  i32 killsA = 0, killsB = 0;
  for (int i = 0; i < 120 * 400 && !(a->placePending() && b->placePending()); ++i) {
    const PlayerCommand commands[] = {botA.think(*a->world()), botB.think(*b->world())};
    const bool skip = a->world()->cutscenePlaying();
    tick(*server, clients, commands, skip);
    if (a->placePending() || b->placePending()) continue;  // the mission is over: leaving
    sawComplete = sawComplete || a->world()->complete();
    killsA = a->world()->operative(a->slot()).kills;
    killsB = b->world()->operative(b->slot()).kills;
    if (i % 240 != 120) continue;
    ++checks;
    const MissionWorld& truth = server->world();
    // The other player, as A sees B (and B sees A).
    worstOther = std::max(worstOther, glm::length(a->world()->operative(b->slot()).feet - truth.operative(b->slot()).feet));
    worstOther = std::max(worstOther, glm::length(b->world()->operative(a->slot()).feet - truth.operative(a->slot()).feet));
    // Every Cyber: where it is, and whether it lives.
    REQUIRE(a->world()->hostiles().size() == truth.hostiles().size());
    for (usize h = 0; h < truth.hostiles().size(); ++h) {
      const Hostile& seen = a->world()->hostiles()[h];
      const Hostile& real = truth.hostiles()[h];
      CHECK((seen.alive() || !real.blocksShots()));  // nothing still fighting is shown dead
      if (real.alive()) worstFoe = std::max(worstFoe, glm::length(seen.pos - real.pos));
    }
    CHECK(a->world()->objectiveIndex() <= truth.objectiveIndex());
    CHECK(truth.objectiveIndex() - a->world()->objectiveIndex() <= 1);
  }
  MESSAGE("mission: ", checks, " checks; the other player at most ", worstOther, " m off, a Cyber ", worstFoe,
          " m; kills A ", killsA, ", B ", killsB, "; A's prediction: ", a->stats().prediction.confirmed, " confirmed, ",
          a->stats().prediction.corrections, " corrected");
  CHECK(sawComplete);
  CHECK(checks > 5);
  CHECK(worstOther < 1.0f);  // a snapshot or two behind, gliding
  CHECK(worstFoe < 1.5f);
  CHECK(killsA + killsB == 12);
  CHECK(server->stats().missionsCompleted == 1);
  CHECK(server->stats().missionsFailed == 0);
  // The prediction was right far more often than not.
  CHECK(a->stats().prediction.confirmed > 10 * a->stats().prediction.corrections);

  // Back at the hideout, together.
  REQUIRE(a->placePending());
  REQUIRE(b->placePending());
  CHECK(a->pendingPlace().station);
  CHECK(a->pendingPlace().id == "kourou");
  a->adoptPlace();
  b->adoptPlace();
  for (int i = 0; i < 120; ++i) tick(*server, clients);
  CHECK(a->world()->site().station);
  CHECK(b->world()->operatives().size() == 2);
  // Standing still for a second: the predicted body is where the server has it.
  CHECK(a->predictionError() < 1e-3f);
  CHECK(b->predictionError() < 1e-3f);
  CHECK(a->stats().malformed == 0);
  CHECK(server->stats().malformed == 0);

  // One leaves: the other stays, and the server notices.
  a->disconnect(200);
  for (int i = 0; i < 400 && server->playerCount() > 1; ++i) {
    tick(*server, std::span<CoopClient* const>(clients + 1, 1));
    std::this_thread::sleep_for(std::chrono::microseconds(500));
  }
  CHECK(server->playerCount() == 1);
  CHECK(server->world().operative(a->slot()).out);
  CHECK(b->state() == CoopState::Playing);
}

TEST_CASE("co-op prediction over a bad network: 40 ms each way, 10% of packets lost") {
  auto server = startServer(2, "tutorial_earth");
  auto a = join(*server, "ADA");
  CoopClient* clients[] = {a.get()};
  waitUntilPlaying(*server, clients);
  REQUIRE_FALSE(a->place().station);
  // The network turns bad once we are in.
  auto bad = CoopClient::connect(library(), nullptr, {.port = server->port(), .loadout = {.name = "LAG"},
                                                       .network = {.latencyMs = 40, .lossPercent = 10.0f, .seed = 7}});
  REQUIRE(bad);
  // Real time: the simulated latency is on the clock. A walks a curve for
  // 2 s, then stands for 1 s.
  CoopClient* both[] = {a.get(), bad->get()};
  const auto start = std::chrono::steady_clock::now();
  u64 ticks = 0;
  while (std::chrono::steady_clock::now() - start < std::chrono::seconds(4)) {
    const auto due = start + std::chrono::microseconds(8333 * ticks);
    std::this_thread::sleep_until(due);
    const bool walking = ticks > 120 && ticks < 360;
    const PlayerCommand walk{.move = {.move = {0.0f, 1.0f}, .forwardHeld = true}, .yaw = static_cast<f32>(ticks) * 0.01f};
    const PlayerCommand commands[] = {PlayerCommand{.yaw = 1.0f}, walking ? walk : PlayerCommand{.yaw = 1.0f}};
    tick(*server, both, commands, true);
    ++ticks;
  }
  const CoopClient& lag = **bad;
  REQUIRE(lag.state() == CoopState::Playing);
  const MissionWorld& truth = server->world();
  MESSAGE("over the bad network: ", lag.stats().snapshots, " snapshots, ", lag.stats().prediction.confirmed,
          " confirmed, ", lag.stats().prediction.corrections, " corrected, now ",
          glm::length(lag.world()->operative(lag.slot()).feet - truth.operative(lag.slot()).feet), " m from the server");
  // It walked (a few metres), and ended where the server has it.
  CHECK(glm::length(truth.operative(lag.slot()).feet - truth.site().playerSpawn) > 2.0f);
  CHECK(glm::length(lag.world()->operative(lag.slot()).feet - truth.operative(lag.slot()).feet) < 0.05f);
  CHECK(lag.stats().snapshots > 60);
}
