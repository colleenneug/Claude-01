#pragma once
// =============================================================================
//  playground/game/erebus/CoopProtocol.h — what Erebus Cradle's co-op
//  server and clients say to each other (net::BitStream, over net::Host).
//
//  Every message starts with a 4-bit kind. Hello and Reject are laid out as
//  the 2D playfield's (game/Protocol.h) with another version number, so a
//  2D client that knocks on an Erebus server (or the other way round) is
//  told "wrong version" and goodbye, not fed garbage.
//
//    client -> server
//      Hello     reliable, once: kVersion and who you are (your record's
//                loadout: name, guns, health, armour, harness).
//      Commands  unreliable, every 120 Hz tick: the newest command's
//                sequence number and the last few commands (oldest first),
//                so a lost packet loses nothing; and whether you hold
//                "skip" on the cutscene playing.
//      Launch    reliable: at the station, "take us to this mission" (THE
//                PAD's route; every player goes).
//
//    server -> client
//      Welcome   reliable: your player slot (0..kMaxPlayers-1) and the tick.
//      Reject    reliable, then goodbye: wrong version, or the server is full.
//      Place     reliable: where everyone now is (a mission, or a station's
//                layout) and its serial number. A client builds that place
//                and takes snapshots for this serial only.
//      Snapshot  unreliable, 40 a second: the place's serial and the whole
//                world (MissionWorld::snapshot): every player (with the
//                newest of their commands applied, and their exact feet and
//                motor, for the owner's reconciliation), every Cyber, the
//                drops, the rounds in flight, the objective, the radio, the
//                cutscene. Floats travel exact (a few hundred bytes for
//                Mission 1: LAN co-op, not a hundred players).
//
//  Decoding never trusts the packet: a short, truncated or wrong-kind one,
//  or a count past its limit, gives std::nullopt, never garbage.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/game/Protocol.h"
#include "playground/game/erebus/MissionWorld.h"

#include <cstddef>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <vector>

namespace playground::game::erebus::coop {

inline constexpr u16 kVersion = 1010;  // 1010: the Thrall's, Drone's, Warden's and Colossus's attacks, waking up and arriving (1009: the Marauder's and Scarab's attacks in each Cyber's snapshot (1008: AEGIS BARRIER's run (1007: SYSTEMS BREACH's, 1006: PHASE STEP's) in each player's snapshot)
inline constexpr u32 kMaxRewindTicks = 36;  // lag compensation looks back at most 300 ms  // not the 2D playfield's (protocol::kVersion)
inline constexpr u16 kDefaultPort = protocol::kDefaultPort;
inline constexpr u16 kDiscoveryPort = protocol::kDefaultPort + 1;  // LAN discovery (net/Discovery.h), every server
inline constexpr u32 kTickRate = protocol::kTickRate;  // 120
inline constexpr u32 kSnapshotEveryTicks = 3;           // 40 snapshots a second
inline constexpr u32 kMaxCommandsPerPacket = 8;         // 67 ms of redundancy
inline constexpr u32 kMaxPlayers = 12;        // in one copy of a place (an instance)
inline constexpr u32 kMaxServerPlayers = 96;  // on one server, every place together
inline constexpr u32 kTeamCap = 6;            // the Tuning: a side
inline constexpr u32 kMaxListed = 256;  // Cybers, drops, rounds in flight: each at most this many
inline constexpr u32 kMaxText = 96;     // names, notes, ids

enum class Kind : u8 {
  Hello = 1, Welcome = 2, Reject = 3, Place = 10, Commands = 11, Snapshot = 12, Launch = 13,
  Go = 14,      // client: take me (and my squad, into a mission) somewhere
  Online = 15,  // everything social, behind a second byte (OnlineKind)
};

// Go{Station, kBack}: back where you came from (out of a mission early).
inline constexpr std::string_view kBack = "@back";

// Where a player asks to be.
struct Go {
  enum class Where : u8 { Station, Mission, Space };
  Where where = Where::Station;
  std::string id;        // the station's layout or the mission's id ("" in space)
  std::string fromBody;  // a drop from orbit: the planet it was from (the way back up, and the beam)
  friend bool operator==(const Go&, const Go&) = default;
};

struct Hello {
  u16 version = kVersion;
  Loadout loadout;   // loadout.name: the player's name
  std::string tag;   // the gamer tag, NAME#1234 (the account's)
  Go start;          // where the record says it is
};

struct Welcome {
  u16 version = kVersion;
  u8 slot = 0;
  u32 serverTick = 0;
};

struct Place {
  u32 serial = 0;
  bool station = true;
  std::string id;      // the mission's id, or the station's layout ("kourou"); "space" in space
  bool space = false;  // in the ship: no world, just the others' ships
  u8 slot = 0;         // your body in this place's world
  u32 instance = 0;    // which copy of the place (every copy holds up to kMaxPlayers)
  u8 team = 0;         // the Tuning: your side
  friend bool operator==(const Place&, const Place&) = default;
};

enum class OnlineKind : u8 { Friends = 1, Squad = 2, Ship = 3, Roster = 4, Ships = 5, Beam = 6, Notice = 7, Redirect = 8 };

// server: this one is full; play on that one instead (multiple servers).
struct Redirect {
  std::string host;
  u16 port = 0;
};

// client: the tags on your friends list (the account's).
struct Friends {
  std::vector<std::string> tags;
};
// client: a squad action on another player.
struct SquadAction {
  enum class Act : u8 { Invite, Accept, Leave, JoinFriend };
  Act act = Act::Invite;
  std::string tag;
};
// client, in space, 20 a second: where your ship is.
struct Ship {
  glm::vec3 pos{0.0f};
  f32 yaw = 0.0f;
  std::string shipId;
};
// server, once a second: who is on the server and where.
struct RosterEntry {
  std::string tag, where;
  u32 squad = 0;     // 0: none
  bool inSpace = false;
};
struct Roster {
  std::string you;
  u32 squad = 0;
  std::vector<RosterEntry> players;
  std::vector<std::string> invites;  // tags that asked you into their squad
};
// server, to everyone in space, 20 a second: the other ships.
struct ShipSeen {
  std::string tag, shipId;
  glm::vec3 pos{0.0f};
  f32 yaw = 0.0f;
};
struct Ships {
  std::vector<ShipSeen> ships;
};
// server, to everyone in space: somebody dropped to a planet.
struct Beam {
  std::string tag, body;
};
// server: something to say ("ALEX#4417 WANTS YOU IN THEIR SQUAD").
struct Notice {
  std::string text;
};

struct Commands {
  u32 newestSeq = 0;                     // commands.back() is this one
  std::vector<PlayerCommand> commands;  // oldest first; 1..kMaxCommandsPerPacket
  bool skip = false;                     // holding skip on the cutscene
  u32 viewTick = 0;                      // the server tick of the world the player is looking at (lag compensation)
};

struct Snapshot {
  u32 placeSerial = 0;
  WorldSnapshot world;
};

struct Launch {
  std::string missionId;
};

[[nodiscard]] std::optional<Kind> peekKind(std::span<const std::byte> packet);
[[nodiscard]] std::optional<OnlineKind> peekOnline(std::span<const std::byte> packet);

[[nodiscard]] std::vector<std::byte> encode(const Go& message);
[[nodiscard]] std::vector<std::byte> encode(const Friends& message);
[[nodiscard]] std::vector<std::byte> encode(const SquadAction& message);
[[nodiscard]] std::vector<std::byte> encode(const Ship& message);
[[nodiscard]] std::vector<std::byte> encode(const Roster& message);
[[nodiscard]] std::vector<std::byte> encode(const Ships& message);
[[nodiscard]] std::vector<std::byte> encode(const Beam& message);
[[nodiscard]] std::vector<std::byte> encode(const Notice& message);
[[nodiscard]] std::optional<Go> decodeGo(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Friends> decodeFriends(std::span<const std::byte> packet);
[[nodiscard]] std::optional<SquadAction> decodeSquadAction(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Ship> decodeShip(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Roster> decodeRoster(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Ships> decodeShips(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Beam> decodeBeam(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Notice> decodeNotice(std::span<const std::byte> packet);
[[nodiscard]] std::vector<std::byte> encode(const Redirect& message);
[[nodiscard]] std::optional<Redirect> decodeRedirect(std::span<const std::byte> packet);

[[nodiscard]] std::vector<std::byte> encode(const Hello& message);
[[nodiscard]] std::vector<std::byte> encode(const Welcome& message);
[[nodiscard]] std::vector<std::byte> encode(const Place& message);
[[nodiscard]] std::vector<std::byte> encode(const Commands& message);
[[nodiscard]] std::vector<std::byte> encode(const Snapshot& message);
[[nodiscard]] std::vector<std::byte> encode(const Launch& message);
// Reject: the 2D playfield's (protocol::encode / decodeReject), version kVersion.

[[nodiscard]] std::optional<Hello> decodeHello(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Welcome> decodeWelcome(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Place> decodePlace(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Commands> decodeCommands(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Snapshot> decodeSnapshot(std::span<const std::byte> packet);
[[nodiscard]] std::optional<Launch> decodeLaunch(std::span<const std::byte> packet);

}  // namespace playground::game::erebus::coop
