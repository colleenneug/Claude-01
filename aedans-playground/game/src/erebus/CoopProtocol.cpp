// =============================================================================
//  erebus/CoopProtocol.cpp — co-op messages on the wire (CoopProtocol.h).
// =============================================================================

#include "playground/game/erebus/CoopProtocol.h"

#include "playground/net/BitStream.h"

#include <algorithm>
#include <bit>

namespace playground::game::erebus::coop {
namespace {

constexpr u32 kKindBits = 4;
constexpr u32 kHostileStateBits = 3;

net::BitWriter begin(Kind kind) {
  net::BitWriter out;
  out.writeBits(static_cast<u32>(kind), kKindBits);
  return out;
}

// A reader past the kind, or nothing if the packet is another kind.
std::optional<net::BitReader> open(std::span<const std::byte> packet, Kind kind) {
  net::BitReader in(packet);
  const auto read = static_cast<u32>(in.readBits(kKindBits));
  if (!in.ok() || read != static_cast<u32>(kind)) return std::nullopt;
  return in;
}

void writeVec3(net::BitWriter& out, glm::vec3 v) {
  out.writeF32(v.x);
  out.writeF32(v.y);
  out.writeF32(v.z);
}
glm::vec3 readVec3(net::BitReader& in) {
  const f32 x = in.readF32();
  const f32 y = in.readF32();
  const f32 z = in.readF32();
  return {x, y, z};
}

void writeCount(net::BitWriter& out, usize count) { out.writeVarU32(static_cast<u32>(std::min<usize>(count, kMaxListed))); }
// A count, or nothing if it is past `limit` (a hostile packet sizing our memory).
std::optional<u32> readCount(net::BitReader& in, u32 limit = kMaxListed) {
  const u32 count = in.readVarU32();
  if (!in.ok() || count > limit) return std::nullopt;
  return count;
}

void writeCommand(net::BitWriter& out, const PlayerCommand& c) {
  out.writeF32(c.move.move.x);
  out.writeF32(c.move.move.y);
  out.writeBool(c.move.forwardHeld);
  out.writeBool(c.move.jump);
  out.writeBool(c.move.crouch);
  out.writeBool(c.move.sprint);
  out.writeF32(c.yaw);
  out.writeF32(c.pitch);
  out.writeBool(c.fire);
  out.writeBool(c.reload);
  out.writeBits(static_cast<u32>(c.select + 1), 2);  // -1..1 as 0..2
}
PlayerCommand readCommand(net::BitReader& in) {
  PlayerCommand c;
  c.move.move.x = in.readF32();
  c.move.move.y = in.readF32();
  c.move.forwardHeld = in.readBool();
  c.move.jump = in.readBool();
  c.move.crouch = in.readBool();
  c.move.sprint = in.readBool();
  c.yaw = in.readF32();
  c.pitch = in.readF32();
  c.fire = in.readBool();
  c.reload = in.readBool();
  c.select = static_cast<i8>(std::min<u64>(in.readBits(2), 2) - 1);
  return c;
}

void writeMotor(net::BitWriter& out, const PlayerMotor::State& m) {
  writeVec3(out, m.velocity);
  out.writeF32(m.eyeHeight);
  out.writeBool(m.grounded);
  out.writeBool(m.crouching);
  out.writeBool(m.sliding);
  out.writeBool(m.wallRunning);
  out.writeBool(m.crouchWasHeld);
  out.writeF32(m.wallSide);
  writeVec3(out, m.wallNormal);
  out.writeF32(m.slideTime);
  out.writeF32(m.slideCooldown);
  out.writeF32(m.wallTime);
  out.writeF32(m.wallCooldown);
  writeVec3(out, m.wallLast);
}
PlayerMotor::State readMotor(net::BitReader& in) {
  PlayerMotor::State m;
  m.velocity = readVec3(in);
  m.eyeHeight = in.readF32();
  m.grounded = in.readBool();
  m.crouching = in.readBool();
  m.sliding = in.readBool();
  m.wallRunning = in.readBool();
  m.crouchWasHeld = in.readBool();
  m.wallSide = in.readF32();
  m.wallNormal = readVec3(in);
  m.slideTime = in.readF32();
  m.slideCooldown = in.readF32();
  m.wallTime = in.readF32();
  m.wallCooldown = in.readF32();
  m.wallLast = readVec3(in);
  return m;
}

void writeOp(net::BitWriter& out, const WorldSnapshot::Op& o) {
  out.writeU8(o.slot);
  out.writeString(o.name, kMaxText);
  writeVec3(out, o.feet);
  out.writeF32(o.yaw);
  out.writeF32(o.pitch);
  writeMotor(out, o.motor);
  out.writeF32(o.hp);
  out.writeF32(o.maxHp);
  out.writeF32(o.downT);
  out.writeI32(o.harnessLeft);
  out.writeBool(o.out);
  out.writeI32(o.active);
  for (const WorldSnapshot::Gun& g : o.guns) {
    out.writeString(g.weaponId, kMaxText);
    if (g.weaponId.empty()) continue;
    out.writeI32(g.mag);
    out.writeI32(g.reserve);
    out.writeBool(g.reloading);
    out.writeF32(g.reloadT);
    out.writeF32(g.cooldown);
  }
  out.writeU32(o.shots);
  out.writeU32(o.pickupMask);
  out.writeI32(o.kills);
  out.writeI32(o.xp);
  out.writeString(o.note, kMaxText);
  out.writeF32(o.noteTime);
  out.writeU32(o.lastCommand);
}
WorldSnapshot::Op readOp(net::BitReader& in) {
  WorldSnapshot::Op o;
  o.slot = in.readU8();
  o.name = in.readString(kMaxText);
  o.feet = readVec3(in);
  o.yaw = in.readF32();
  o.pitch = in.readF32();
  o.motor = readMotor(in);
  o.hp = in.readF32();
  o.maxHp = in.readF32();
  o.downT = in.readF32();
  o.harnessLeft = in.readI32();
  o.out = in.readBool();
  o.active = in.readI32();
  for (WorldSnapshot::Gun& g : o.guns) {
    g.weaponId = in.readString(kMaxText);
    if (g.weaponId.empty()) continue;
    g.mag = in.readI32();
    g.reserve = in.readI32();
    g.reloading = in.readBool();
    g.reloadT = in.readF32();
    g.cooldown = in.readF32();
  }
  o.shots = in.readU32();
  o.pickupMask = in.readU32();
  o.kills = in.readI32();
  o.xp = in.readI32();
  o.note = in.readString(kMaxText);
  o.noteTime = in.readF32();
  o.lastCommand = in.readU32();
  return o;
}

}  // namespace

std::optional<Kind> peekKind(std::span<const std::byte> packet) {
  net::BitReader in(packet);
  const auto kind = static_cast<u32>(in.readBits(kKindBits));
  if (!in.ok()) return std::nullopt;
  switch (static_cast<Kind>(kind)) {
    case Kind::Hello:
    case Kind::Welcome:
    case Kind::Reject:
    case Kind::Place:
    case Kind::Commands:
    case Kind::Snapshot:
    case Kind::Launch: return static_cast<Kind>(kind);
  }
  return std::nullopt;
}

// ------------------------------------------------------------------ encode

std::vector<std::byte> encode(const Hello& message) {
  net::BitWriter out = begin(Kind::Hello);
  // The 2D playfield's Hello so far (version, name), so its server can read
  // the version and refuse us politely.
  out.writeU16(message.version);
  out.writeString(message.loadout.name, protocol::kMaxNameLength);
  const Loadout& l = message.loadout;
  out.writeString(l.issuedWeapon, kMaxText);
  out.writeString(l.primary, kMaxText);
  out.writeString(l.sidearm, kMaxText);
  out.writeF32(l.maxHp);
  out.writeF32(l.damageReduction);
  out.writeI32(l.harness);
  return out.take();
}

std::vector<std::byte> encode(const Welcome& message) {
  net::BitWriter out = begin(Kind::Welcome);
  out.writeU16(message.version);
  out.writeU8(message.slot);
  out.writeU32(message.serverTick);
  return out.take();
}

std::vector<std::byte> encode(const Place& message) {
  net::BitWriter out = begin(Kind::Place);
  out.writeU32(message.serial);
  out.writeBool(message.station);
  out.writeString(message.id, kMaxText);
  return out.take();
}

std::vector<std::byte> encode(const Commands& message) {
  net::BitWriter out = begin(Kind::Commands);
  out.writeU32(message.newestSeq);
  out.writeBool(message.skip);
  // The newest few: the packet's job is to carry what is not acknowledged yet.
  const usize count = std::min<usize>(message.commands.size(), kMaxCommandsPerPacket);
  out.writeVarU32(static_cast<u32>(count));
  for (usize i = message.commands.size() - count; i < message.commands.size(); ++i) writeCommand(out, message.commands[i]);
  return out.take();
}

std::vector<std::byte> encode(const Snapshot& message) {
  const WorldSnapshot& w = message.world;
  net::BitWriter out = begin(Kind::Snapshot);
  out.writeU32(message.placeSerial);
  out.writeU32(w.tick);
  out.writeU64(std::bit_cast<u64>(w.missionTime));
  out.writeU32(w.objectiveIndex);
  out.writeU32(w.triggersFired);
  out.writeBool(w.complete);
  out.writeBool(w.failed);
  out.writeString(w.cutscene, kMaxText);
  out.writeI32(w.commsBeat);
  out.writeF32(w.commsShown);
  const usize ops = std::min<usize>(w.operatives.size(), kMaxPlayers);
  out.writeVarU32(static_cast<u32>(ops));
  for (usize i = 0; i < ops; ++i) writeOp(out, w.operatives[i]);
  writeCount(out, w.hostiles.size());
  for (usize i = 0; i < std::min<usize>(w.hostiles.size(), kMaxListed); ++i) {
    const WorldSnapshot::Foe& f = w.hostiles[i];
    writeVec3(out, f.pos);
    out.writeF32(f.yaw);
    out.writeF32(f.hp);
    out.writeF32(f.deathT);
    out.writeF32(f.bob);
    out.writeBits(static_cast<u32>(f.state), kHostileStateBits);
    out.writeBool(f.asleep);
  }
  writeCount(out, w.supplies.size());
  for (usize i = 0; i < std::min<usize>(w.supplies.size(), kMaxListed); ++i) {
    writeVec3(out, w.supplies[i].pos);
    out.writeBool(w.supplies[i].health);
  }
  writeCount(out, w.projectiles.size());
  for (usize i = 0; i < std::min<usize>(w.projectiles.size(), kMaxListed); ++i) writeVec3(out, w.projectiles[i]);
  return out.take();
}

std::vector<std::byte> encode(const Launch& message) {
  net::BitWriter out = begin(Kind::Launch);
  out.writeString(message.missionId, kMaxText);
  return out.take();
}

// ------------------------------------------------------------------ decode

std::optional<Hello> decodeHello(std::span<const std::byte> packet) {
  auto in = open(packet, Kind::Hello);
  if (!in) return std::nullopt;
  Hello m;
  m.version = in->readU16();
  m.loadout.name = in->readString(protocol::kMaxNameLength);
  if (m.version != kVersion) {  // another game's Hello: the version is all we can trust
    if (!in->ok()) return std::nullopt;
    return m;
  }
  m.loadout.issuedWeapon = in->readString(kMaxText);
  m.loadout.primary = in->readString(kMaxText);
  m.loadout.sidearm = in->readString(kMaxText);
  m.loadout.maxHp = in->readF32();
  m.loadout.damageReduction = in->readF32();
  m.loadout.harness = in->readI32();
  if (!in->ok()) return std::nullopt;
  return m;
}

std::optional<Welcome> decodeWelcome(std::span<const std::byte> packet) {
  auto in = open(packet, Kind::Welcome);
  if (!in) return std::nullopt;
  Welcome m;
  m.version = in->readU16();
  m.slot = in->readU8();
  m.serverTick = in->readU32();
  if (!in->ok() || m.slot >= kMaxPlayers) return std::nullopt;
  return m;
}

std::optional<Place> decodePlace(std::span<const std::byte> packet) {
  auto in = open(packet, Kind::Place);
  if (!in) return std::nullopt;
  Place m;
  m.serial = in->readU32();
  m.station = in->readBool();
  m.id = in->readString(kMaxText);
  if (!in->ok() || m.id.empty()) return std::nullopt;
  return m;
}

std::optional<Commands> decodeCommands(std::span<const std::byte> packet) {
  auto in = open(packet, Kind::Commands);
  if (!in) return std::nullopt;
  Commands m;
  m.newestSeq = in->readU32();
  m.skip = in->readBool();
  const auto count = readCount(*in, kMaxCommandsPerPacket);
  if (!count || *count == 0) return std::nullopt;
  m.commands.reserve(*count);
  for (u32 i = 0; i < *count; ++i) m.commands.push_back(readCommand(*in));
  if (!in->ok()) return std::nullopt;
  return m;
}

std::optional<Snapshot> decodeSnapshot(std::span<const std::byte> packet) {
  auto in = open(packet, Kind::Snapshot);
  if (!in) return std::nullopt;
  Snapshot m;
  WorldSnapshot& w = m.world;
  m.placeSerial = in->readU32();
  w.tick = in->readU32();
  w.missionTime = std::bit_cast<f64>(in->readU64());
  w.objectiveIndex = in->readU32();
  w.triggersFired = in->readU32();
  w.complete = in->readBool();
  w.failed = in->readBool();
  w.cutscene = in->readString(kMaxText);
  w.commsBeat = in->readI32();
  w.commsShown = in->readF32();
  const auto ops = readCount(*in, kMaxPlayers);
  if (!ops) return std::nullopt;
  for (u32 i = 0; i < *ops && in->ok(); ++i) {
    w.operatives.push_back(readOp(*in));
    if (w.operatives.back().slot >= kMaxPlayers) return std::nullopt;
  }
  const auto foes = readCount(*in);
  if (!foes) return std::nullopt;
  for (u32 i = 0; i < *foes && in->ok(); ++i) {
    WorldSnapshot::Foe f;
    f.pos = readVec3(*in);
    f.yaw = in->readF32();
    f.hp = in->readF32();
    f.deathT = in->readF32();
    f.bob = in->readF32();
    const auto state = static_cast<u32>(in->readBits(kHostileStateBits));
    if (state > static_cast<u32>(HostileState::Gone)) return std::nullopt;
    f.state = static_cast<HostileState>(state);
    f.asleep = in->readBool();
    w.hostiles.push_back(f);
  }
  const auto supplies = readCount(*in);
  if (!supplies) return std::nullopt;
  for (u32 i = 0; i < *supplies && in->ok(); ++i) {
    WorldSnapshot::Supply s;
    s.pos = readVec3(*in);
    s.health = in->readBool();
    w.supplies.push_back(s);
  }
  const auto rounds = readCount(*in);
  if (!rounds) return std::nullopt;
  for (u32 i = 0; i < *rounds && in->ok(); ++i) w.projectiles.push_back(readVec3(*in));
  if (!in->ok()) return std::nullopt;
  return m;
}

std::optional<Launch> decodeLaunch(std::span<const std::byte> packet) {
  auto in = open(packet, Kind::Launch);
  if (!in) return std::nullopt;
  Launch m;
  m.missionId = in->readString(kMaxText);
  if (!in->ok() || m.missionId.empty()) return std::nullopt;
  return m;
}

}  // namespace playground::game::erebus::coop
