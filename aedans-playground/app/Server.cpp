// =============================================================================
//  Server.cpp — the dedicated server and the headless bot client (Server.h).
//
//  THE SERVER LOOP, with no window and no GPU:
//
//    while not stopped (Ctrl+C / SIGTERM, or --frames N ticks):
//      1. the network, waiting at most until the next tick is due: the
//         wait for packets IS the sleep, so the loop neither spins a core
//         nor oversleeps a tick;
//      2. FrameClock + FixedStepAccumulator (core/FixedStep.h, the same
//         rules as the windowed game): 0..n 120 Hz GameServer steps (inputs,
//         balls, a snapshot to each client every 6th tick);
//      3. every 5 s, a status line.
//    then: goodbye to every client, waiting up to half a second for each to
//    answer, so they see a clean disconnect, not a timeout.
//
//  The bot client runs the same loop shape around a GameClient.
//
//  Erebus Cradle's co-op server and bot (runErebusServer, runErebusBot) are
//  the same loops around erebus::CoopServer and erebus::CoopClient.
// =============================================================================

#include "Server.h"

#include "playground/core/FixedStep.h"
#include "playground/core/FrameClock.h"
#include "playground/core/Interrupt.h"
#include "playground/core/Log.h"
#include "playground/engine/Cutscene.h"
#include "playground/game/GameClient.h"
#include "playground/game/GameServer.h"
#include "playground/game/erebus/Bot.h"
#include "playground/game/erebus/Campaign.h"
#include "playground/game/erebus/Coop.h"

#include <algorithm>
#include <charconv>
#include <chrono>
#include <cmath>
#include <numbers>
#include <thread>

#include <glm/geometric.hpp>

namespace playground::app {
namespace {

using log::Category;
using Clock = std::chrono::steady_clock;

// How long to wait for packets before the next fixed step is due.
u32 msUntilNextStep(const FixedStepAccumulator& steps) {
  const f64 untilNextTick = std::max(0.0, steps.stepSeconds() - steps.accumulatedSeconds());
  return static_cast<u32>(std::clamp(untilNextTick * 1000.0, 0.0, 8.0));
}

}  // namespace

Status parseAddress(std::string_view text, ClientOptions& options) {
  const usize colon = text.rfind(':');
  options.host = std::string(text.substr(0, colon));
  if (colon == std::string_view::npos) return {};
  const std::string_view portText = text.substr(colon + 1);
  const auto [end, ec] = std::from_chars(portText.data(), portText.data() + portText.size(), options.port);
  if (ec != std::errc{} || end != portText.data() + portText.size() || options.host.empty()) {
    return fail(Errc::InvalidArgument, "--connect expects HOST[:PORT], got \"{}\"", text);
  }
  return {};
}

int runServer(const ServerOptions& options) {
  InterruptGuard interrupts;  // Ctrl+C / SIGTERM: stop in order, not mid-tick
  auto server = game::GameServer::start({.port = options.port, .maxClients = options.maxClients,
                                         .balls = options.balls, .network = options.network});
  if (!server) {
    log::critical(Category::Net, "dedicated server could not start: {}", server.error().message);
    return 1;
  }
  game::GameServer& game = **server;

  FrameClock clock;
  FixedStepAccumulator steps(1.0 / game::protocol::kTickRate);
  log::info(Category::Game, "dedicated server: protocol {}, {} Hz, UDP port {}, {} balls, up to {} players; "
            "Ctrl+C stops it", game::protocol::kVersion, game::protocol::kTickRate, game.port(), options.balls,
            options.maxClients);
  log::info(Category::Engine, "entering server loop");

  // The co-op cutscene: its length comes from the same file the clients play.
  std::optional<u32> cutsceneTicks;
  if (options.cutsceneAfterSeconds) {
    if (auto sequence = engine::CutsceneSequence::loadFromFile(options.cutsceneFile.string())) {
      cutsceneTicks = static_cast<u32>(sequence->durationTicks());
      log::info(Category::Game, "co-op cutscene \"{}\" ({:.1f} s) will start {:.1f} s after the first player joins",
                sequence->id, sequence->duration, *options.cutsceneAfterSeconds);
    } else {
      log::warn(Category::Game, "no co-op cutscene: {}", sequence.error().message);
    }
  }
  std::optional<Clock::time_point> firstJoin;
  bool cutsceneStarted = false;

  auto lastStatus = Clock::now();
  u32 ticksAtLastStatus = 0;
  while (!InterruptGuard::interruptRequested() && (options.maxTicks == 0 || game.tick() < options.maxTicks)) {
    game.pumpNetwork(msUntilNextStep(steps));
    if (!firstJoin && game.playerCount() > 0) firstJoin = Clock::now();
    if (cutsceneTicks && !cutsceneStarted && firstJoin &&
        std::chrono::duration<f64>(Clock::now() - *firstJoin).count() >= *options.cutsceneAfterSeconds) {
      cutsceneStarted = true;
      if (Status s = game.startCutscene(1, *cutsceneTicks); !s) log::warn(Category::Game, "{}", s.error().message);
    }
    const FixedStepPlan plan = steps.advance(clock.tick().rawDeltaSeconds);
    for (u32 i = 0; i < plan.steps; ++i) game.step();

    if (Clock::now() - lastStatus >= std::chrono::seconds(5)) {
      const f64 seconds = std::chrono::duration<f64>(Clock::now() - lastStatus).count();
      const game::ServerStats& stats = game.stats();
      log::info(Category::Game, "server: tick {}, {:.1f} ticks/s, {} player(s), {} snapshots sent ({} as deltas, "
                "{:.0f} bytes each on average)", game.tick(), (game.tick() - ticksAtLastStatus) / seconds,
                game.playerCount(), stats.snapshotsSent, stats.deltaSnapshotsSent,
                stats.snapshotsSent > 0 ? static_cast<f64>(stats.snapshotBytesSent) / static_cast<f64>(stats.snapshotsSent) : 0.0);
      for (const game::ServerClientStats& c : game.clientStats()) {
        log::info(Category::Game, "  client {}: entity {} at ({:.0f}, {:.0f}), input {} applied ({} applied, {} over "
                  "the rate limit, {} lost)", c.peer, c.playerId, c.position.x, c.position.y, c.lastAckedInputSeq,
                  c.inputsApplied, c.inputsDropped, c.inputsSkipped);
      }
      lastStatus = Clock::now();
      ticksAtLastStatus = game.tick();
    }
  }

  log::info(Category::Engine, "server stopping: {}",
            InterruptGuard::interruptRequested() ? "interrupted (Ctrl+C or SIGTERM)" : "tick limit reached");
  game.shutdown(500);
  const game::ServerStats& stats = game.stats();
  log::info(Category::Game, "dedicated server stopped after {} ticks: {} snapshots sent ({} as deltas, {} bytes), "
            "{} joined, {} rejected, {} handshake timeouts, {} malformed packets", game.tick(), stats.snapshotsSent,
            stats.deltaSnapshotsSent, stats.snapshotBytesSent, stats.joined, stats.rejected, stats.handshakeTimeouts,
            stats.malformedPackets);
  return 0;
}

int runClient(const ClientOptions& options) {
  InterruptGuard interrupts;
  auto connected = game::GameClient::connect({.host = options.host, .port = options.port, .name = "headless bot",
                                              .network = options.network});
  if (!connected) {
    log::critical(Category::Net, "client could not start: {}", connected.error().message);
    return 1;
  }
  game::GameClient& client = **connected;

  // Walk a circle for `ticks` ticks, then stand still long enough for every
  // input to come back acknowledged (well over a round trip).
  constexpr u64 kSettleTicks = 60;
  FrameClock clock;
  FixedStepAccumulator steps(1.0 / game::protocol::kTickRate);
  u64 played = 0;
  while (!InterruptGuard::interruptRequested()) {
    client.pumpNetwork(msUntilNextStep(steps));
    const game::ClientState state = client.state();
    if (state == game::ClientState::Rejected || state == game::ClientState::Disconnected) break;
    if (options.ticks > 0 && played >= options.ticks + kSettleTicks) break;
    const FixedStepPlan plan = steps.advance(clock.tick().rawDeltaSeconds);
    for (u32 i = 0; i < plan.steps; ++i) {
      game::PlayerInput input;
      if (options.skipCutscenes && client.cutsceneLocked()) input.buttons |= game::protocol::kButtonSkip;
      if (state == game::ClientState::Playing && (options.ticks == 0 || played < options.ticks)) {
        const f32 angle = static_cast<f32>(played) * 2.0f * std::numbers::pi_v<f32> / 240.0f;
        input.move = {std::cos(angle), std::sin(angle)};
      }
      client.step(input);
      if (state == game::ClientState::Playing) ++played;
    }
  }

  const game::ClientStats stats = client.stats();
  const bool welcomed = played > 0;
  log::info(Category::Game, "client summary: welcome {}, player entity {}, {} snapshots ({} as deltas, {} out of "
            "order, {} missing baselines), last server tick {}, {} entities known, {} malformed packets, {} inputs "
            "sent, {} acknowledged, {} corrections, prediction error {:.3f} units",
            welcomed ? "received" : "MISSING", client.playerId(), stats.snapshots, stats.deltaSnapshots,
            stats.outOfOrder, stats.missingBaseline,
            client.lastServerTick(), client.knownEntityCount(), stats.malformed, client.inputSeq(),
            client.lastAckedInputSeq(), stats.prediction.corrections,
            glm::length(client.predictedPosition() - client.serverPosition()));
  if (const auto cue = client.cutscene()) {
    log::info(Category::Game, "client cutscene: sequence {}, server ticks {} to {}, {}", cue->sequenceId,
              cue->startTick, cue->endTick, cue->endedEarly ? "skipped by everyone" : "played through");
  }
  const bool lost = client.state() == game::ClientState::Disconnected || client.state() == game::ClientState::Rejected;
  if (lost) {
    log::error(Category::Net, "client: {}", client.failure());
  } else {
    client.disconnect(500);
  }
  return welcomed && !lost ? 0 : 1;
}

// =================================================================== Erebus co-op

namespace {

[[nodiscard]] Result<game::erebus::ContentLibrary> loadErebusContent(const std::filesystem::path& root) {
  auto content = game::erebus::ContentLibrary::load(root);
  if (!content) return content;
  for (const game::erebus::ContentWarning& w : content->warnings()) {
    log::warn(Category::Game, "{}:{}: {}", w.file, w.line, w.message);
  }
  return content;
}

}  // namespace

int runErebusServer(const ErebusServerOptions& options) {
  InterruptGuard interrupts;
  auto content = loadErebusContent(options.contentRoot);
  if (!content) {
    log::critical(Category::Game, "co-op server: Erebus Cradle's content could not be read: {}", content.error().message);
    return 1;
  }
  auto started = game::erebus::CoopServer::start(*content, nullptr,
                                                 {.port = options.port, .maxPlayers = options.maxPlayers,
                                                  .startMission = options.startMission, .network = options.network,
                                                  .peers = options.peers, .findPeers = options.findPeers});
  if (!started) {
    log::critical(Category::Net, "co-op server could not start: {}", started.error().message);
    return 1;
  }
  game::erebus::CoopServer& server = **started;
  log::info(Category::Engine, "entering co-op server loop; Ctrl+C stops it");

  FrameClock clock;
  FixedStepAccumulator steps(1.0 / game::erebus::coop::kTickRate);
  auto lastStatus = Clock::now();
  while (!InterruptGuard::interruptRequested() && (options.maxTicks == 0 || server.tick() < options.maxTicks)) {
    server.pumpNetwork(msUntilNextStep(steps));
    const FixedStepPlan plan = steps.advance(clock.tick().rawDeltaSeconds);
    for (u32 i = 0; i < plan.steps; ++i) server.step();
    if (Clock::now() - lastStatus >= std::chrono::seconds(5)) {
      lastStatus = Clock::now();
      log::info(Category::Game, "online server: tick {}, {} player(s) in {} cop{} of places", server.tick(),
                server.playerCount(), server.instanceCount(), server.instanceCount() == 1 ? "y" : "ies");
      for (const auto& in : server.instances()) {
        log::info(Category::Game, "  {} \"{}\" copy {}: {} player(s), {} Cyber(s) standing", in.place.station ? "station" : "mission",
                  in.place.id, in.place.instance, in.players, in.world->hostilesLeft());
        for (const game::erebus::Operative& op : in.world->operatives()) {
          if (op.out || op.name.empty()) continue;
          log::info(Category::Game, "    {} at ({:.1f}, {:.1f}, {:.1f}), {:.0f} hp, {} kill(s)", op.name, op.feet.x,
                    op.feet.y, op.feet.z, op.hp, op.kills);
        }
      }
    }
  }
  log::info(Category::Engine, "co-op server stopping: {}",
            InterruptGuard::interruptRequested() ? "interrupted (Ctrl+C or SIGTERM)" : "tick limit reached");
  server.shutdown(500);
  const game::erebus::CoopServerStats& stats = server.stats();
  log::info(Category::Game, "co-op server stopped after {} ticks: {} joined, {} left, {} rejected, {} malformed "
            "packets, {} snapshots ({} bytes), {} place changes, {} mission(s) completed, {} failed",
            server.tick(), stats.joined, stats.left, stats.rejected, stats.malformed, stats.snapshotsSent,
            stats.snapshotBytes, stats.placeChanges, stats.missionsCompleted, stats.missionsFailed);
  return 0;
}

int runErebusBot(const ClientOptions& options, const std::filesystem::path& contentRoot) {
  namespace erebus = game::erebus;
  InterruptGuard interrupts;
  auto content = loadErebusContent(contentRoot);
  if (!content) {
    log::critical(Category::Game, "co-op bot: Erebus Cradle's content could not be read: {}", content.error().message);
    return 1;
  }
  auto connected = erebus::CoopClient::connect(*content, nullptr,
                                               {.host = options.host, .port = options.port,
                                                .loadout = erebus::Loadout{.name = "BOT"}, .network = options.network});
  if (!connected) {
    log::critical(Category::Net, "co-op bot could not start: {}", connected.error().message);
    return 1;
  }
  erebus::CoopClient& client = **connected;

  // Walk to THE PAD, launch Mission 1, play it, and once back at the
  // hideout stand a second (every command acknowledged) and leave.
  constexpr u64 kStandTicks = 120;
  erebus::MissionBot bot;
  bool launched = false, missionOver = false, completed = false;
  i32 kills = 0;
  u64 ticks = 0, backFor = 0;
  FrameClock clock;
  FixedStepAccumulator steps(1.0 / erebus::coop::kTickRate);
  bool done = false;
  while (!done && !InterruptGuard::interruptRequested()) {
    std::this_thread::sleep_for(std::chrono::milliseconds(msUntilNextStep(steps)));
    const FixedStepPlan plan = steps.advance(clock.tick().rawDeltaSeconds);
    for (u32 i = 0; i < plan.steps && !done; ++i) {
      if (client.state() == erebus::CoopState::Rejected || client.state() == erebus::CoopState::Disconnected) {
        done = true;
        break;
      }
      if (client.placePending()) {
        if (const erebus::MissionWorld* left = client.world(); left != nullptr && !client.place().station) {
          missionOver = true;
          completed = left->complete();
          kills = left->operative(client.slot()).kills;
          log::info(Category::Game, "co-op bot: mission \"{}\" {}, {} kill(s) of mine, {} for the team",
                    client.place().id, completed ? "complete" : "not complete", kills,
                    left->site().hostiles.size() - left->hostilesLeft());
        }
        client.adoptPlace();
        bot = erebus::MissionBot{.player = client.slot()};
        log::info(Category::Game, "co-op bot: now at {} \"{}\" as slot {}",
                  client.place().station ? "the station" : "the mission", client.place().id, client.slot() + 1);
      }
      const erebus::MissionWorld* world = client.world();
      const bool atStation = world != nullptr && client.place().station;
      // Back at the hideout after the mission: stand still.
      const erebus::PlayerCommand command =
          world == nullptr || (atStation && missionOver) ? erebus::PlayerCommand{} : bot.think(*world);
      client.step(command, world != nullptr && world->cutscenePlaying());
      if (atStation && !missionOver && !launched && bot.atPad(*world)) {
        client.requestLaunch(std::string(erebus::kTutorialMission));
        launched = true;
      }
      if (atStation && missionOver && ++backFor >= kStandTicks) done = true;
      if (options.ticks > 0 && ++ticks >= options.ticks) done = true;
    }
  }

  const erebus::CoopClientStats stats = client.stats();
  log::info(Category::Game, "co-op bot summary: slot {}, last server tick {}, {} snapshots ({} out of order, {} for "
            "another place), {} malformed, prediction {} confirmed / {} corrected, now {:.4f} m from the server; "
            "mission {}, {} kill(s)",
            client.slot() + 1, client.lastServerTick(), stats.snapshots, stats.outOfOrder, stats.otherPlace,
            stats.malformed, stats.prediction.confirmed, stats.prediction.corrections, client.predictionError(),
            missionOver ? (completed ? "COMPLETE" : "NOT COMPLETE") : "NOT PLAYED", kills);
  const bool lost = client.state() == erebus::CoopState::Disconnected || client.state() == erebus::CoopState::Rejected;
  if (lost) {
    log::error(Category::Net, "co-op bot: {}", client.failure());
  } else {
    client.disconnect(500);
  }
  return !lost && missionOver && completed ? 0 : 1;
}

}  // namespace playground::app
