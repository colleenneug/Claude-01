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
#include <vector>

namespace playground::game::erebus::coop {

inline constexpr u16 kVersion = 1001;  // not the 2D playfield's (protocol::kVersion)
inline constexpr u16 kDefaultPort = protocol::kDefaultPort;
inline constexpr u32 kTickRate = protocol::kTickRate;  // 120
inline constexpr u32 kSnapshotEveryTicks = 3;           // 40 snapshots a second
inline constexpr u32 kMaxCommandsPerPacket = 8;         // 67 ms of redundancy
inline constexpr u32 kMaxPlayers = 4;
inline constexpr u32 kMaxListed = 128;  // Cybers, drops, rounds in flight: each at most this many
inline constexpr u32 kMaxText = 96;     // names, notes, ids

enum class Kind : u8 { Hello = 1, Welcome = 2, Reject = 3, Place = 10, Commands = 11, Snapshot = 12, Launch = 13 };

struct Hello {
  u16 version = kVersion;
  Loadout loadout;  // loadout.name: the player's name
};

struct Welcome {
  u16 version = kVersion;
  u8 slot = 0;
  u32 serverTick = 0;
};

struct Place {
  u32 serial = 0;
  bool station = true;
  std::string id;  // the mission's id, or the station's layout ("kourou")
  friend bool operator==(const Place&, const Place&) = default;
};

struct Commands {
  u32 newestSeq = 0;                     // commands.back() is this one
  std::vector<PlayerCommand> commands;  // oldest first; 1..kMaxCommandsPerPacket
  bool skip = false;                     // holding skip on the cutscene
};

struct Snapshot {
  u32 placeSerial = 0;
  WorldSnapshot world;
};

struct Launch {
  std::string missionId;
};

[[nodiscard]] std::optional<Kind> peekKind(std::span<const std::byte> packet);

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
