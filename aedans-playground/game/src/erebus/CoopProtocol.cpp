// =============================================================================
//  erebus/CoopProtocol.cpp — co-op messages on the wire (CoopProtocol.h).
// =============================================================================

#include "playground/game/erebus/CoopProtocol.h"

#include "playground/net/BitStream.h"

#include <algorithm>
#include <cmath>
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

void writeStrings(net::BitWriter& out, const std::vector<std::string>& list) {
  writeCount(out, list.size());
  for (usize i = 0; i < std::min<usize>(list.size(), kMaxListed); ++i) out.writeString(list[i], kMaxText);
}
// The list, or nothing if its count is past the limit.
std::optional<std::vector<std::string>> readStrings(net::BitReader& in) {
  const auto count = readCount(in);
  if (!count) return std::nullopt;
  std::vector<std::string> list;
  for (u32 i = 0; i < *count && in.ok(); ++i) list.push_back(in.readString(kMaxText));
  return list;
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
  out.writeBool(c.ability);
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
  c.ability = in.readBool();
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
  out.writeF32(o.overshield);
  out.writeF32(o.overshieldMax);
  out.writeF32(o.abilityCool);
  out.writeBool(o.primed);
  // PHASE STEP: only while it runs does the rest of it go out (SYSTEMS
  // BREACH the same, after it).
  out.writeU8(static_cast<u8>(o.phaseStage));
  if (o.phaseStage != PhaseStage::None) {
    out.writeF32(o.phaseT);
    out.writeF32(o.phaseYaw);
    out.writeU8(o.phaseLeg);
    for (const glm::vec3& corner : o.phasePath) writeVec3(out, corner);
  }
  out.writeU8(static_cast<u8>(o.breachStage));
  if (o.breachStage != BreachStage::None) {
    out.writeF32(o.breachT);
    writeVec3(out, o.breachDisc);
    writeVec3(out, o.breachDiscVel);
    out.writeI32(o.breachCaught);
  }
  out.writeU8(static_cast<u8>(o.aegisStage));
  if (o.aegisStage != AegisStage::None) out.writeF32(o.aegisT);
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
  writeStrings(out, o.found);
  out.writeI32(o.kills);
  out.writeI32(o.xp);
  out.writeString(o.note, kMaxText);
  out.writeF32(o.noteTime);
  out.writeU32(o.lastCommand);
  out.writeI32(o.notes);
  out.writeU8(o.team);
}
std::optional<WorldSnapshot::Op> readOp(net::BitReader& in) {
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
  o.overshield = in.readF32();
  o.overshieldMax = in.readF32();
  o.abilityCool = in.readF32();
  o.primed = in.readBool();
  const u8 stage = in.readU8();
  o.phaseStage = stage <= static_cast<u8>(PhaseStage::Dash) ? static_cast<PhaseStage>(stage) : PhaseStage::None;
  if (stage != static_cast<u8>(PhaseStage::None)) {
    o.phaseT = in.readF32();
    o.phaseYaw = in.readF32();
    o.phaseLeg = std::min<u8>(in.readU8(), 3);  // corners reached: never past the last
    for (glm::vec3& corner : o.phasePath) corner = readVec3(in);
  }
  // SYSTEMS BREACH: likewise, only while it runs.
  const u8 breach = in.readU8();
  o.breachStage = breach <= static_cast<u8>(BreachStage::Burst) ? static_cast<BreachStage>(breach) : BreachStage::None;
  if (breach != static_cast<u8>(BreachStage::None)) {
    o.breachT = in.readF32();
    o.breachDisc = readVec3(in);
    o.breachDiscVel = readVec3(in);
    o.breachCaught = in.readI32();
  }
  const u8 aegis = in.readU8();
  o.aegisStage = aegis <= static_cast<u8>(AegisStage::Cover) ? static_cast<AegisStage>(aegis) : AegisStage::None;
  if (aegis != static_cast<u8>(AegisStage::None)) o.aegisT = in.readF32();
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
  auto found = readStrings(in);
  if (!found) return std::nullopt;
  o.found = std::move(*found);
  o.kills = in.readI32();
  o.xp = in.readI32();
  o.note = in.readString(kMaxText);
  o.noteTime = in.readF32();
  o.lastCommand = in.readU32();
  o.notes = in.readI32();
  o.team = in.readU8();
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
    case Kind::Launch:
    case Kind::Go:
    case Kind::Online: return static_cast<Kind>(kind);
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
  out.writeBits(static_cast<u32>(l.ability), 2);
  out.writeString(l.abilityName, kMaxText);
  out.writeF32(l.abilityCooldown);
  out.writeI32(l.lootTierCap);
  writeStrings(out, l.ownedWeapons);
  out.writeString(message.tag, kMaxText);
  out.writeU8(static_cast<u8>(message.start.where));
  out.writeString(message.start.id, kMaxText);
  out.writeString(message.start.fromBody, kMaxText);
  out.writeF32(l.reloadMul);
  out.writeF32(l.reserveMul);
  out.writeF32(l.spreadMul);
  out.writeF32(l.xpMul);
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
  out.writeBool(message.space);
  out.writeU8(message.slot);
  out.writeU32(message.instance);
  out.writeU8(message.team);
  return out.take();
}

std::vector<std::byte> encode(const Commands& message) {
  net::BitWriter out = begin(Kind::Commands);
  out.writeU32(message.newestSeq);
  out.writeBool(message.skip);
  out.writeU32(message.viewTick);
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
  out.writeString(w.objectiveHint, kMaxText);
  out.writeF32(w.objectiveClock);
  out.writeU32(w.coresTaken);
  out.writeI32(w.sungTap);
  out.writeI32(w.teamScore[0]);
  out.writeI32(w.teamScore[1]);
  out.writeString(w.winner, kMaxText);
  writeCount(out, w.loot.size());
  for (usize i = 0; i < std::min<usize>(w.loot.size(), kMaxListed); ++i) {
    out.writeString(w.loot[i].weaponId, kMaxText);
    writeVec3(out, w.loot[i].pos);
    out.writeU32(w.loot[i].takenMask);
  }
  const usize ops = std::min<usize>(w.operatives.size(), kMaxPlayers);
  out.writeVarU32(static_cast<u32>(ops));
  for (usize i = 0; i < ops; ++i) writeOp(out, w.operatives[i]);
  writeCount(out, w.hostiles.size());
  for (usize i = 0; i < std::min<usize>(w.hostiles.size(), kMaxListed); ++i) {
    const WorldSnapshot::Foe& f = w.hostiles[i];
    // A Cyber that is gone is just its kind: the replica needs the slot, not the body.
    out.writeString(f.enemyId, kMaxText);
    out.writeBits(static_cast<u32>(f.state), kHostileStateBits);
    if (f.state == HostileState::Gone) continue;
    writeVec3(out, f.pos);
    out.writeF32(f.yaw);
    out.writeF32(f.hp);
    out.writeF32(f.maxHp);
    out.writeF32(f.deathT);
    out.writeF32(f.bob);
    out.writeF32(f.singT);
    out.writeBool(f.asleep);
    out.writeBool(f.boss);
    // The attack's pose, only while there is one (a sleeping or walking
    // Cyber is most of them): one bit otherwise.
    const bool posed = f.aimRaise > 0.0f || f.crouch > 0.0f || f.lean != 0.0f || f.lungeT >= 0.0f || f.climbing ||
                       f.sinceAttack < 1.0f || f.swingT >= 0.0f || f.diveT >= 0.0f;
    out.writeBool(posed);
    if (posed) {
      out.writeF32(f.cooldown);
      out.writeF32(f.aimRaise);
      out.writeF32(std::min(f.sinceAttack, 99.0f));
      out.writeF32(f.crouch);
      out.writeF32(f.lean);
      out.writeF32(f.lungeT);
      writeVec3(out, f.aimPoint);
      writeVec3(out, f.lungeDir);
      out.writeBool(f.climbing);
    }
    // The rest of the moves (a swing, a dive, the beam, a slam) and getting
    // up or arriving: one bit for a Cyber doing none of it.
    const bool moving = f.swingT >= 0.0f || f.diveT >= 0.0f || f.lift != 0.0f || f.slamT >= 0.0f ||
                        f.sinceSlam < 1.0f || f.wakeT >= 0.0f || f.arriveT >= 0.0f || f.riseT >= 0.0f || f.buried ||
                        f.aimRaise > 0.0f;  // (aiming: where the beam is)
    out.writeBool(moving);
    if (moving) {
      out.writeF32(f.swingT);
      out.writeF32(f.diveT);
      out.writeF32(f.lift);
      out.writeF32(f.slamT);
      out.writeF32(std::min(f.sinceSlam, 99.0f));
      out.writeF32(f.wakeT);
      out.writeF32(f.arriveT);
      out.writeF32(f.riseT);
      writeVec3(out, f.trackPoint);
      out.writeBool(f.buried);
    }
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
  const auto ability = static_cast<u32>(in->readBits(2));
  if (ability > static_cast<u32>(AbilityKind::Phase)) return std::nullopt;
  m.loadout.ability = static_cast<AbilityKind>(ability);
  m.loadout.abilityName = in->readString(kMaxText);
  m.loadout.abilityCooldown = in->readF32();
  m.loadout.lootTierCap = in->readI32();
  auto owned = readStrings(*in);
  if (!owned) return std::nullopt;
  m.loadout.ownedWeapons = std::move(*owned);
  m.tag = in->readString(kMaxText);
  const u8 where = in->readU8();
  if (where > static_cast<u8>(Go::Where::Space)) return std::nullopt;
  m.start.where = static_cast<Go::Where>(where);
  m.start.id = in->readString(kMaxText);
  m.start.fromBody = in->readString(kMaxText);
  // A record's upgrades, held to what the content could ever give.
  auto mul = [&](f32 lo, f32 hi) {
    const f32 v = in->readF32();
    return std::isfinite(v) ? std::clamp(v, lo, hi) : 1.0f;
  };
  m.loadout.reloadMul = mul(0.1f, 1.0f);
  m.loadout.reserveMul = mul(1.0f, 4.0f);
  m.loadout.spreadMul = mul(0.1f, 1.0f);
  m.loadout.xpMul = mul(1.0f, 4.0f);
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
  m.space = in->readBool();
  m.slot = in->readU8();
  m.instance = in->readU32();
  m.team = in->readU8();
  if (!in->ok() || m.id.empty() || m.slot >= kMaxPlayers || m.team > 1) return std::nullopt;
  return m;
}

std::optional<Commands> decodeCommands(std::span<const std::byte> packet) {
  auto in = open(packet, Kind::Commands);
  if (!in) return std::nullopt;
  Commands m;
  m.newestSeq = in->readU32();
  m.skip = in->readBool();
  m.viewTick = in->readU32();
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
  w.objectiveHint = in->readString(kMaxText);
  w.objectiveClock = in->readF32();
  w.coresTaken = in->readU32();
  w.sungTap = in->readI32();
  w.teamScore[0] = in->readI32();
  w.teamScore[1] = in->readI32();
  w.winner = in->readString(kMaxText);
  const auto loot = readCount(*in);
  if (!loot) return std::nullopt;
  for (u32 i = 0; i < *loot && in->ok(); ++i) {
    WorldSnapshot::Loot l;
    l.weaponId = in->readString(kMaxText);
    l.pos = readVec3(*in);
    l.takenMask = in->readU32();
    w.loot.push_back(std::move(l));
  }
  const auto ops = readCount(*in, kMaxPlayers);
  if (!ops) return std::nullopt;
  for (u32 i = 0; i < *ops && in->ok(); ++i) {
    auto op = readOp(*in);
    if (!op) return std::nullopt;
    w.operatives.push_back(std::move(*op));
    if (w.operatives.back().slot >= kMaxPlayers) return std::nullopt;
  }
  const auto foes = readCount(*in);
  if (!foes) return std::nullopt;
  for (u32 i = 0; i < *foes && in->ok(); ++i) {
    WorldSnapshot::Foe f;
    f.enemyId = in->readString(kMaxText);
    const auto state = static_cast<u32>(in->readBits(kHostileStateBits));
    if (state > static_cast<u32>(HostileState::Gone)) return std::nullopt;
    f.state = static_cast<HostileState>(state);
    if (f.state != HostileState::Gone) {
      f.pos = readVec3(*in);
      f.yaw = in->readF32();
      f.hp = in->readF32();
      f.maxHp = in->readF32();
      f.deathT = in->readF32();
      f.bob = in->readF32();
      f.singT = in->readF32();
      f.asleep = in->readBool();
      f.boss = in->readBool();
      if (in->readBool()) {
        f.cooldown = in->readF32();
        f.aimRaise = in->readF32();
        f.sinceAttack = in->readF32();
        f.crouch = in->readF32();
        f.lean = in->readF32();
        f.lungeT = in->readF32();
        f.aimPoint = readVec3(*in);
        f.lungeDir = readVec3(*in);
        f.climbing = in->readBool();
      }
      if (in->readBool()) {
        f.swingT = in->readF32();
        f.diveT = in->readF32();
        f.lift = in->readF32();
        f.slamT = in->readF32();
        f.sinceSlam = in->readF32();
        f.wakeT = in->readF32();
        f.arriveT = in->readF32();
        f.riseT = in->readF32();
        f.trackPoint = readVec3(*in);
        f.buried = in->readBool();
      }
    }
    w.hostiles.push_back(std::move(f));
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

// ------------------------------------------------------------------ online

namespace {

net::BitWriter beginOnline(OnlineKind kind) {
  net::BitWriter out = begin(Kind::Online);
  out.writeU8(static_cast<u8>(kind));
  return out;
}

std::optional<net::BitReader> openOnline(std::span<const std::byte> packet, OnlineKind kind) {
  auto in = open(packet, Kind::Online);
  if (!in) return std::nullopt;
  if (in->readU8() != static_cast<u8>(kind) || !in->ok()) return std::nullopt;
  return in;
}

}  // namespace

std::optional<OnlineKind> peekOnline(std::span<const std::byte> packet) {
  auto in = open(packet, Kind::Online);
  if (!in) return std::nullopt;
  const u8 k = in->readU8();
  if (!in->ok() || k < 1 || k > static_cast<u8>(OnlineKind::Redirect)) return std::nullopt;
  return static_cast<OnlineKind>(k);
}

std::vector<std::byte> encode(const Go& message) {
  net::BitWriter out = begin(Kind::Go);
  out.writeU8(static_cast<u8>(message.where));
  out.writeString(message.id, kMaxText);
  out.writeString(message.fromBody, kMaxText);
  return out.take();
}

std::optional<Go> decodeGo(std::span<const std::byte> packet) {
  auto in = open(packet, Kind::Go);
  if (!in) return std::nullopt;
  Go m;
  const u8 where = in->readU8();
  if (where > static_cast<u8>(Go::Where::Space)) return std::nullopt;
  m.where = static_cast<Go::Where>(where);
  m.id = in->readString(kMaxText);
  m.fromBody = in->readString(kMaxText);
  if (!in->ok() || (m.where != Go::Where::Space && m.id.empty())) return std::nullopt;
  return m;
}

std::vector<std::byte> encode(const Friends& message) {
  net::BitWriter out = beginOnline(OnlineKind::Friends);
  writeStrings(out, message.tags);
  return out.take();
}

std::optional<Friends> decodeFriends(std::span<const std::byte> packet) {
  auto in = openOnline(packet, OnlineKind::Friends);
  if (!in) return std::nullopt;
  auto tags = readStrings(*in);
  if (!tags || !in->ok()) return std::nullopt;
  return Friends{.tags = std::move(*tags)};
}

std::vector<std::byte> encode(const SquadAction& message) {
  net::BitWriter out = beginOnline(OnlineKind::Squad);
  out.writeU8(static_cast<u8>(message.act));
  out.writeString(message.tag, kMaxText);
  return out.take();
}

std::optional<SquadAction> decodeSquadAction(std::span<const std::byte> packet) {
  auto in = openOnline(packet, OnlineKind::Squad);
  if (!in) return std::nullopt;
  const u8 act = in->readU8();
  if (act > static_cast<u8>(SquadAction::Act::JoinFriend)) return std::nullopt;
  SquadAction m{.act = static_cast<SquadAction::Act>(act), .tag = in->readString(kMaxText)};
  if (!in->ok()) return std::nullopt;
  return m;
}

std::vector<std::byte> encode(const Ship& message) {
  net::BitWriter out = beginOnline(OnlineKind::Ship);
  writeVec3(out, message.pos);
  out.writeF32(message.yaw);
  out.writeString(message.shipId, kMaxText);
  return out.take();
}

std::optional<Ship> decodeShip(std::span<const std::byte> packet) {
  auto in = openOnline(packet, OnlineKind::Ship);
  if (!in) return std::nullopt;
  Ship m;
  m.pos = readVec3(*in);
  m.yaw = in->readF32();
  m.shipId = in->readString(kMaxText);
  if (!in->ok() || !std::isfinite(m.pos.x) || !std::isfinite(m.pos.y) || !std::isfinite(m.pos.z)) return std::nullopt;
  return m;
}

std::vector<std::byte> encode(const Roster& message) {
  net::BitWriter out = beginOnline(OnlineKind::Roster);
  out.writeString(message.you, kMaxText);
  out.writeU32(message.squad);
  writeCount(out, message.players.size());
  for (usize i = 0; i < std::min<usize>(message.players.size(), kMaxListed); ++i) {
    const RosterEntry& e = message.players[i];
    out.writeString(e.tag, kMaxText);
    out.writeString(e.where, kMaxText);
    out.writeU32(e.squad);
    out.writeBool(e.inSpace);
  }
  writeStrings(out, message.invites);
  return out.take();
}

std::optional<Roster> decodeRoster(std::span<const std::byte> packet) {
  auto in = openOnline(packet, OnlineKind::Roster);
  if (!in) return std::nullopt;
  Roster m;
  m.you = in->readString(kMaxText);
  m.squad = in->readU32();
  const auto count = readCount(*in);
  if (!count) return std::nullopt;
  for (u32 i = 0; i < *count; ++i) {
    RosterEntry e;
    e.tag = in->readString(kMaxText);
    e.where = in->readString(kMaxText);
    e.squad = in->readU32();
    e.inSpace = in->readBool();
    m.players.push_back(std::move(e));
  }
  auto invites = readStrings(*in);
  if (!invites || !in->ok()) return std::nullopt;
  m.invites = std::move(*invites);
  return m;
}

std::vector<std::byte> encode(const Ships& message) {
  net::BitWriter out = beginOnline(OnlineKind::Ships);
  writeCount(out, message.ships.size());
  for (usize i = 0; i < std::min<usize>(message.ships.size(), kMaxListed); ++i) {
    const ShipSeen& s = message.ships[i];
    out.writeString(s.tag, kMaxText);
    out.writeString(s.shipId, kMaxText);
    writeVec3(out, s.pos);
    out.writeF32(s.yaw);
  }
  return out.take();
}

std::optional<Ships> decodeShips(std::span<const std::byte> packet) {
  auto in = openOnline(packet, OnlineKind::Ships);
  if (!in) return std::nullopt;
  const auto count = readCount(*in);
  if (!count) return std::nullopt;
  Ships m;
  for (u32 i = 0; i < *count; ++i) {
    ShipSeen s;
    s.tag = in->readString(kMaxText);
    s.shipId = in->readString(kMaxText);
    s.pos = readVec3(*in);
    s.yaw = in->readF32();
    m.ships.push_back(std::move(s));
  }
  if (!in->ok()) return std::nullopt;
  return m;
}

std::vector<std::byte> encode(const Beam& message) {
  net::BitWriter out = beginOnline(OnlineKind::Beam);
  out.writeString(message.tag, kMaxText);
  out.writeString(message.body, kMaxText);
  return out.take();
}

std::optional<Beam> decodeBeam(std::span<const std::byte> packet) {
  auto in = openOnline(packet, OnlineKind::Beam);
  if (!in) return std::nullopt;
  Beam m{.tag = in->readString(kMaxText), .body = in->readString(kMaxText)};
  if (!in->ok()) return std::nullopt;
  return m;
}

std::vector<std::byte> encode(const Notice& message) {
  net::BitWriter out = beginOnline(OnlineKind::Notice);
  out.writeString(message.text, kMaxText * 2);
  return out.take();
}

std::optional<Notice> decodeNotice(std::span<const std::byte> packet) {
  auto in = openOnline(packet, OnlineKind::Notice);
  if (!in) return std::nullopt;
  Notice m{.text = in->readString(kMaxText * 2)};
  if (!in->ok()) return std::nullopt;
  return m;
}

std::vector<std::byte> encode(const Redirect& message) {
  net::BitWriter out = beginOnline(OnlineKind::Redirect);
  out.writeString(message.host, kMaxText);
  out.writeU16(message.port);
  return out.take();
}

std::optional<Redirect> decodeRedirect(std::span<const std::byte> packet) {
  auto in = openOnline(packet, OnlineKind::Redirect);
  if (!in) return std::nullopt;
  Redirect m{.host = in->readString(kMaxText), .port = in->readU16()};
  if (!in->ok() || m.host.empty() || m.port == 0) return std::nullopt;
  return m;
}

}  // namespace playground::game::erebus::coop
