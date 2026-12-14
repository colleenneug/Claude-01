#pragma once
// =============================================================================
//  app/Server.h — the headless modes: a dedicated server, and a bot client.
//
//    --server [--port N]              the authoritative game (game/GameServer.h)
//                                     with no window and no GPU (nothing of GLFW
//                                     or Vulkan is even started), at 120 Hz.
//                                     Ctrl+C or SIGTERM: clients are told
//                                     goodbye, then it exits 0.
//    --connect HOST[:PORT] --headless a scripted bot (game/GameClient.h): joins,
//                                     walks in a circle for --frames N ticks,
//                                     stands still half a second so the server
//                                     catches up, then logs a summary,
//                                     including how far its prediction ended
//                                     from the server's answer. For the
//                                     end-to-end test (tests/e2e/server.sh).
//  (--connect without --headless is the windowed client: app/NetScene.h.)
//
//  --cutscene-after SECONDS (server) starts the co-op cutscene for every
//  player that long after the first joins; --skip-cutscenes (bot) votes to
//  skip it.
//
//  --net-latency MS and --net-loss PERCENT make either end's outgoing
//  traffic slower and lossier (net::NetworkConditions), for testing.
//
//  EREBUS CRADLE CO-OP (--scene erebus, game/erebus/Coop.h):
//    --server --scene erebus [--mission ID]   the co-op server: everyone at
//                                     the Kourou hideout (or in mission ID
//                                     from the start); a launch from THE
//                                     PAD takes everyone into a mission,
//                                     its end brings them back. Two players.
//    --connect HOST --scene erebus --headless a bot (erebus/Bot.h) on its
//                                     replica: walks to THE PAD, launches
//                                     Mission 1, plays it, and once it is
//                                     back at the hideout logs a summary and
//                                     leaves (exit 0 if the mission was
//                                     completed). --frames N caps the ticks.
//  (--connect HOST --scene erebus with a window is the game: ErebusGame.h.)
// =============================================================================

#include "playground/core/Result.h"
#include "playground/core/Types.h"
#include "playground/game/Protocol.h"
#include "playground/net/Host.h"

#include <filesystem>
#include <optional>
#include <string>
#include <vector>
#include <string_view>

namespace playground::app {

struct ServerOptions {
  u16 port = game::protocol::kDefaultPort;
  u32 maxClients = 16;
  u32 balls = 64;
  u64 maxTicks = 0;  // 0: until Ctrl+C
  net::NetworkConditions network;
  // --cutscene-after SECONDS: start the co-op cutscene (cutsceneFile, sent
  // to clients as sequence 1) this long after the first player joins.
  std::optional<f64> cutsceneAfterSeconds;
  std::filesystem::path cutsceneFile;
};

struct ClientOptions {
  std::string host = "127.0.0.1";
  u16 port = game::protocol::kDefaultPort;
  u64 ticks = 240;  // how long the bot walks, in 1/120 s ticks (0: until Ctrl+C)
  net::NetworkConditions network;
  bool skipCutscenes = false;  // --skip-cutscenes: the bot holds skip whenever a cutscene plays
};

// "HOST" or "HOST:PORT" into `options` (the port stays as it is without one).
[[nodiscard]] Status parseAddress(std::string_view text, ClientOptions& options);

// Exit codes: 0 clean stop, 1 could not start (or, for the client, never
// welcomed, rejected, or dropped by the server).
[[nodiscard]] int runServer(const ServerOptions& options);
[[nodiscard]] int runClient(const ClientOptions& options);

struct ErebusServerOptions {
  u16 port = game::protocol::kDefaultPort;
  u32 maxPlayers = 16;
  std::string startMission;  // "": the hideout
  std::vector<std::string> peers;  // other servers to send players to when full ("host:port")
  bool findPeers = false;          // look for other servers on the LAN at start
  u64 maxTicks = 0;          // 0: until Ctrl+C
  net::NetworkConditions network;
  std::filesystem::path contentRoot;  // Erebus Cradle's content folder
};
// Exit codes: 0 clean stop; 1 could not start. The bot: 0 if it played a
// mission to completion and came back to the hideout; 1 otherwise.
[[nodiscard]] int runErebusServer(const ErebusServerOptions& options);
[[nodiscard]] int runErebusBot(const ClientOptions& options, const std::filesystem::path& contentRoot);

}  // namespace playground::app
