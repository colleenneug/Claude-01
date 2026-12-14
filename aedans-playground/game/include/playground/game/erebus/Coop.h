#pragma once
// =============================================================================
//  playground/game/erebus/Coop.h — Erebus Cradle for two (up to four)
//  players over the network (net::Host; messages in CoopProtocol.h).
//
//  THE SERVER (CoopServer) runs the one real MissionWorld at 120 Hz with a
//  body per player, and decides everything: who is hit, what drops, when
//  the objective is met. It holds the PLACE everyone is in: the Kourou
//  hideout (the hub) or a mission. A Launch from any player at the hideout
//  takes everyone into that mission; when it ends (complete and its closing
//  scene done, or failed and four seconds read), everyone is back at the
//  hideout. A cutscene ends when it has run, or when every player holds skip.
//
//  Each player's commands wait in a queue (game/InputQueue.h, one a tick:
//  the players share one physics step). A tick with no command for a player
//  is an idle tick: that body waits exactly as it is (PlayerCommand::idle).
//  ~40 times a second every client gets the whole world (WorldSnapshot),
//  with the newest of each player's commands applied.
//
//  THE CLIENT (CoopClient) runs a REPLICA of the place: the same site and
//  physics, but its own body only. Its own movement is PREDICTED at once,
//  with the server's own motor and body rules (game/Prediction.h: a ring of
//  commands and the body after each); a snapshot that disagrees with what
//  was predicted for the command it acknowledges rewinds the body to the
//  server's and replays the newer commands. Everything else (the other
//  players, the Cybers, health, rounds, the objective) comes from the
//  snapshots, turned into the same MissionEvents a single-player world
//  emits, so MissionScene draws a co-op mission as it draws its own.
//
//  A NEW PLACE is built when the server says so, but the client keeps the
//  old one until adoptPlace(): the game reads what the mission earned (the
//  record's kills and weapons) from it first, and a scene drawing it is
//  never left holding a dangling world.
//
//  ONLINE: see the server section below.
//
//  Single-threaded: everything here is called from one thread.
// =============================================================================

#include "playground/core/Result.h"
#include "playground/core/Types.h"
#include "playground/game/InputQueue.h"
#include "playground/game/Prediction.h"
#include "playground/game/erebus/CoopProtocol.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/net/Discovery.h"
#include "playground/net/Host.h"

#include <array>
#include <memory>
#include <optional>
#include <string>
#include <vector>

namespace playground {
class JobSystem;
}

namespace playground::game::erebus {

inline constexpr f32 kCoopStepSeconds = 1.0f / static_cast<f32>(coop::kTickRate);

// --------------------------------------------------------------- server
//
//  ONLINE (../cpp/src/NetServer.cpp): every player is somewhere of their
//  own: a station, a mission, an open world, the Pit, or in space. Each
//  place runs as copies of up to kMaxPlayers (INSTANCES); a full one opens
//  another. A mission marked `shared = false` gets a copy per squad. A
//  SQUAD goes into missions together (invite by gamer tag, accept); FRIENDS
//  are a list each account keeps, and "join friend" puts you in their copy.
//  Everyone in space sees everyone else's ship; a drop from orbit shows as a
//  beam. When a mission ends its players go back where they came from (the
//  flight deck they launched off, or their ship over the planet).
//  The Tuning runs two linked copies, one per side; banked notes add up
//  across them and big deposits send screamers to the other side.

struct CoopServerDesc {
  u16 port = coop::kDefaultPort;  // 0: any free port (port() says which)
  u32 maxPlayers = 16;            // on the server: 1..coop::kMaxServerPlayers
  std::string startMission;       // where a player with no say starts ("" the Kourou hideout)
  net::NetworkConditions network;
  std::string name = "EREBUS SERVER";  // what LAN discovery shows
  bool lanBeacon = true;               // answer LAN discovery (on coop::kDiscoveryPort)
  // Other servers to send players to when this one is full ("host:port"),
  // and whether to look for more on the LAN at start (multiple servers).
  std::vector<std::string> peers;
  bool findPeers = false;
};

struct CoopServerStats {
  u64 joined = 0, left = 0, rejected = 0, malformed = 0;
  u64 snapshotsSent = 0, snapshotBytes = 0;
  u64 placeChanges = 0, missionsCompleted = 0, missionsFailed = 0;
  u64 instancesOpened = 0;
};

class CoopServer {
 public:
  // Listens on the port. `content` (and `jobs`, if given) must outlive it.
  [[nodiscard]] static Result<std::unique_ptr<CoopServer>> start(const ContentLibrary& content, JobSystem* jobs,
                                                                 const CoopServerDesc& desc);
  ~CoopServer();
  CoopServer(const CoopServer&) = delete;
  CoopServer& operator=(const CoopServer&) = delete;

  void pumpNetwork(u32 timeoutMs = 0);
  // One 120 Hz tick of every copy of every place.
  void step();
  void shutdown(u32 waitMs);

  // Everyone not in a mission into `missionId` (the tests' shortcut).
  [[nodiscard]] Status launch(const std::string& missionId);

  [[nodiscard]] u16 port() const noexcept { return host_.port(); }
  [[nodiscard]] u32 tick() const noexcept { return tick_; }
  [[nodiscard]] usize playerCount() const noexcept;
  [[nodiscard]] usize instanceCount() const noexcept { return instances_.size(); }
  // The busiest copy (the one most players are in): its place and world.
  [[nodiscard]] const coop::Place& place() const noexcept;
  [[nodiscard]] const MissionWorld& world() const noexcept;
  [[nodiscard]] const CoopServerStats& stats() const noexcept { return stats_; }
  // Every copy running, for the status line: (place, world, players).
  struct InstanceInfo {
    coop::Place place;
    const MissionWorld* world = nullptr;
    usize players = 0;
  };
  [[nodiscard]] std::vector<InstanceInfo> instances() const;

 private:
  using CommandQueue = BasicInputQueue<PlayerCommand, 1, 6>;  // one a tick; 50 ms queued at most
  struct Instance {
    u32 id = 0;
    coop::Place place;  // serial, station, id (slot, team filled per player)
    std::unique_ptr<MissionWorld> world;
    std::array<std::optional<Loadout>, coop::kMaxPlayers> slots{};
    std::array<bool, coop::kMaxPlayers> playedHere{};
    f32 endedFor = 0.0f;
    u32 owner = 0;    // a private copy: whose (a squad, or one player); 0 shared
    u8 team = 0;      // the Tuning: this copy's side
    u32 partner = 0;  // the Tuning: the other side's copy
    [[nodiscard]] usize players() const noexcept;
  };
  struct Client {
    net::Peer peer;
    u32 id = 0;
    bool welcomed = false;
    std::string tag;
    Loadout loadout;
    u32 instance = 0;  // 0: none (in space, or not placed yet)
    u8 slot = 0;
    bool inSpace = false;
    coop::Go at, returnTo;
    u32 squad = 0;
    std::vector<std::string> friends, invites;
    coop::Ship ship;
    CommandQueue commands;
    u32 newestSkipSeq = 0;
    bool skip = false;
    u32 viewTick = 0;  // the server tick of the world they last saw (lag compensation)
  };

  CoopServer(const ContentLibrary& content, JobSystem* jobs, net::Host host, const CoopServerDesc& desc)
      : content_(content), jobs_(jobs), host_(std::move(host)), desc_(desc) {}
  void onReceived(net::Peer peer, const net::Packet& packet);
  void onOnline(Client& client, const net::Packet& packet);
  void onHello(Client& client, const coop::Hello& hello);
  void dropClient(net::Peer peer);
  [[nodiscard]] Client* find(net::Peer peer);
  [[nodiscard]] Client* findTag(std::string_view tag);
  [[nodiscard]] Instance* instance(u32 id);
  [[nodiscard]] Result<Instance*> openInstance(const coop::Go& go, u32 owner, u8 team);
  [[nodiscard]] Result<Instance*> instanceFor(const coop::Go& go, const Client& client);
  // Takes `client` (and, into a mission, the squad mates in the same place) to `go`.
  Status moveTo(Client& client, const coop::Go& go, bool withSquad = true);
  void leaveInstance(Client& client);
  void sendPlace(const Client& client);
  void sendNotice(const Client& client, std::string text);
  void stepInstance(Instance& in);
  void stepTuning();
  void sendRosters();
  void sendShips();
  void closeEmptyInstances();
  void logEvents(Instance& in);

  const ContentLibrary& content_;
  JobSystem* jobs_;
  net::Host host_;
  CoopServerDesc desc_;
  std::vector<std::unique_ptr<Instance>> instances_;
  std::vector<Client> clients_;
  u32 tick_ = 0, nextInstance_ = 1, nextSerial_ = 1, nextClient_ = 1, nextSquad_ = 1;
  std::array<i32, 2> tuningScore_{};
  CoopServerStats stats_;
  std::unique_ptr<net::LanBeacon> beacon_;
  struct Peer {
    std::string host;
    u16 port = 0;
  };
  std::vector<Peer> peers_;
};

// --------------------------------------------------------------- client

enum class CoopState : u8 { Connecting, Waiting, Playing, Rejected, Disconnected };

struct CoopClientDesc {
  std::string host = "127.0.0.1";
  u16 port = coop::kDefaultPort;
  Loadout loadout;  // who you are (your record's)
  net::NetworkConditions network;
  std::string tag;                   // your gamer tag (the account's), NAME#1234
  coop::Go start;                    // where your record is ("" id: the server's start)
  std::vector<std::string> friends;  // the account's friends list
};

// The body a client predicts: where its feet are and its motor's state.
struct BodyState {
  glm::vec3 feet{0.0f};
  PlayerMotor::State motor;
};

struct CoopClientStats {
  u64 snapshots = 0, outOfOrder = 0, otherPlace = 0, malformed = 0;
  PredictionStats prediction;
};

class CoopClient {
 public:
  // Starts connecting; Hello goes as soon as the connection is up.
  // `content` (and `jobs`) must outlive the client.
  [[nodiscard]] static Result<std::unique_ptr<CoopClient>> connect(const ContentLibrary& content, JobSystem* jobs,
                                                                   const CoopClientDesc& desc);
  ~CoopClient();
  CoopClient(const CoopClient&) = delete;
  CoopClient& operator=(const CoopClient&) = delete;

  // One 120 Hz tick: the network, the newest snapshot, then `command`
  // predicted and sent. `skip`: holding skip on the cutscene playing.
  void step(const PlayerCommand& command, bool skip);
  // Asks the server to take you (and your squad) into `missionId`.
  void requestLaunch(const std::string& missionId);
  // Asks to go anywhere: a station, a mission (a drop from orbit names its
  // planet in fromBody), or space.
  void requestGo(const coop::Go& go);
  // In space: where your ship is (sent 20 times a second at most).
  void sendShip(const coop::Ship& ship);
  void setFriends(std::vector<std::string> tags);
  void squad(coop::SquadAction::Act act, const std::string& tag);
  // What the server last said: who is on it, the ships in space, drops seen,
  // notices (each taken once).
  [[nodiscard]] const coop::Roster& roster() const noexcept { return roster_; }
  [[nodiscard]] const std::vector<coop::ShipSeen>& ships() const noexcept { return ships_; }
  [[nodiscard]] std::vector<coop::Beam> takeBeams() { return std::exchange(beams_, {}); }
  [[nodiscard]] std::vector<std::string> takeNotices() { return std::exchange(notices_, {}); }
  [[nodiscard]] bool inSpace() const noexcept { return place_.space; }
  [[nodiscard]] const std::string& tag() const noexcept { return roster_.you.empty() ? desc_.tag : roster_.you; }
  // Where the client is connected (a full server can send it elsewhere).
  [[nodiscard]] const std::string& serverHost() const noexcept { return desc_.host; }
  [[nodiscard]] u16 serverPort() const noexcept { return desc_.port; }
  void disconnect(u32 waitMs);

  [[nodiscard]] CoopState state() const noexcept { return state_; }
  [[nodiscard]] const std::string& failure() const noexcept { return failure_; }
  [[nodiscard]] u8 slot() const noexcept { return slot_; }
  [[nodiscard]] u32 lastServerTick() const noexcept { return lastTick_; }

  // The place being played (null before the first one is adopted).
  [[nodiscard]] MissionWorld* world() noexcept { return world_.get(); }
  [[nodiscard]] const MissionWorld* world() const noexcept { return world_.get(); }
  [[nodiscard]] const coop::Place& place() const noexcept { return place_; }
  // The server has moved everyone on: the next place is built and waiting.
  [[nodiscard]] bool placePending() const noexcept { return pendingReady_; }
  [[nodiscard]] const coop::Place& pendingPlace() const noexcept { return pendingPlace_; }
  // Drops the old place (any pointer to it dies) and plays the new one.
  void adoptPlace();

  // How far the body the client shows is from where the server last had it:
  // the distance the newest commands have moved it, so 0 once the player
  // has stood still for a round trip (when client and server agree).
  [[nodiscard]] f32 predictionError() const noexcept;
  [[nodiscard]] CoopClientStats stats() const noexcept;

 private:
  CoopClient(const ContentLibrary& content, JobSystem* jobs, net::Host host, const CoopClientDesc& desc);
  void pumpNetwork();
  void onReceived(const net::Packet& packet);
  void buildPlace(const coop::Place& place);
  void applyNewestSnapshot();
  void sendCommands(bool skip);
  [[nodiscard]] BodyState stepBody(const BodyState& from, const PlayerCommand& command);

  const ContentLibrary& content_;
  JobSystem* jobs_;
  net::Host host_;
  net::Peer server_;
  CoopClientDesc desc_;
  CoopState state_ = CoopState::Connecting;
  std::string failure_;
  u8 slot_ = 0;
  u32 lastTick_ = 0;

  std::unique_ptr<MissionWorld> world_, pending_;
  bool pendingReady_ = false;
  bool redirected_ = false;
  coop::Roster roster_;
  std::vector<coop::ShipSeen> ships_;
  std::vector<coop::Beam> beams_;
  std::vector<std::string> notices_;
  u32 lastShipTick_ = 0, ticks_ = 0;
  void onOnline(const net::Packet& packet);
  coop::Place place_, pendingPlace_;
  std::optional<coop::Snapshot> newest_;  // not applied yet
  u32 appliedTick_ = 0;
  BodyState serverBody_;  // where the server last had us

  BasicPrediction<BodyState, PlayerCommand> prediction_;
  u32 seq_ = 0;
  CoopClientStats stats_;
};

}  // namespace playground::game::erebus
