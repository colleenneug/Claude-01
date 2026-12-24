// =============================================================================
//  erebus/MissionWorld.cpp — a mission on a site, running (erebus/MissionWorld.h).
// =============================================================================

#include "playground/game/erebus/MissionWorld.h"

#include "playground/core/Log.h"
#include "playground/engine/Components.h"
#include "playground/game/erebus/Posts.h"
#include "playground/game/erebus/Profile.h"
#include "playground/game/erebus/Stations.h"

#include <algorithm>
#include <cmath>
#include <format>
#include <numbers>

#include <glm/geometric.hpp>
#include <glm/vec2.hpp>

namespace playground::game::erebus {
namespace {

using log::Category;

constexpr f32 kPickupReach = 1.8f;       // metres from the middle of the body
constexpr f32 kPickupNoteSeconds = 1.6f;
constexpr f32 kPickupBobRate = 2.2f;     // radians a second
constexpr f32 kCommsMinHold = 2.4f;      // seconds a line stays up, at least...
constexpr f32 kCommsHoldPerChar = 0.055f;  // ...or about reading speed
constexpr f32 kCommsGap = 0.6f;          // then a beat of silence
constexpr f64 kChimeAfter = 1.0;         // no chime for the objective met on landing
constexpr f32 kGroundHalfExtent = 2000.0f;

constexpr f32 kWorldRespawnSeconds = 3.0f;  // an open world: down, then back up at a landing zone
constexpr f32 kWorldForgetDistance = 190.0f;  // an idle Cyber nobody is near goes
constexpr i32 kWorldMaxAlive = 40;
constexpr f32 kReviveHealth = 0.6f;     // of the maximum
constexpr f32 kReviveClear = 4.5f;      // metres: Cybers standing over you are pushed this far off
constexpr f32 kCutsceneSlack = 0.5f;    // the world waits this long past a scene's last shot
constexpr f32 kAmmoMags = 8.0f;         // an ammo drop tops the reserve up to this many magazines
constexpr f32 kHealthDrop = 25.0f;
constexpr f32 kSupplyHeight = 0.55f;    // a resupply sits this high off the floor
constexpr f32 kCoreHeight = 0.8f;
constexpr f32 kAbilityNoteSeconds = 1.4f;
constexpr f32 kPrimedBlast = 1.5f;      // a primed launcher round
constexpr usize kMaxReinforcementsAwake = 6;
constexpr f32 kReinforceClear = 14.0f;  // metres: reinforcements never arrive closer than this

// The original's generator for rolls (loot, reinforcements, a sequence's order).
u32 lcg(u32& s) noexcept {
  s = s * 1664525u + 1013904223u;
  return s;
}

}  // namespace

engine::ActionMap erebusControls() {
  using platform::Key;
  engine::ActionMap map;
  map.bindAxis2D(controls::kMove, {.left = Key::A, .right = Key::D, .down = Key::S, .up = Key::W});
  map.bindAxis2D(controls::kMove, {.left = Key::Left, .right = Key::Right, .down = Key::Down, .up = Key::Up});
  map.bindButton(controls::kForward, Key::W);
  map.bindButton(controls::kForward, Key::Up);
  map.bindButton(controls::kJump, Key::Space);
  map.bindButton(controls::kCrouch, Key::LeftControl);
  map.bindButton(controls::kCrouch, Key::RightControl);
  map.bindButton(controls::kCrouch, Key::C);
  map.bindButton(controls::kSprint, Key::LeftShift);
  map.bindButton(controls::kSprint, Key::RightShift);
  map.bindButton(engine::actions::kFire, platform::MouseButton::Left);
  map.bindButton(controls::kReload, Key::R);
  map.bindButton(controls::kSidearm, Key::Num1);
  map.bindButton(controls::kPrimary, Key::Num2);
  map.bindButton(controls::kAbility, Key::Q);
  map.bindButton(controls::kAbility, Key::E);
  return map;
}

MotorInput readControls(const engine::ActionMap& actions, const platform::InputState& input) {
  return {.move = actions.axis2D(input, controls::kMove),
          .forwardHeld = actions.down(input, controls::kForward),
          .jump = actions.down(input, controls::kJump),
          .crouch = actions.down(input, controls::kCrouch),
          .sprint = actions.down(input, controls::kSprint)};
}

Loadout loadoutFor(const Profile& profile, const ContentLibrary& content) {
  Loadout out;
  out.name = profile.name;
  const ClassDef* doctrine = content.playerClass(profile.classId);
  const ArmorDef* armour = content.armor(profile.equippedArmor);
  if (doctrine != nullptr && !doctrine->weaponId.empty()) out.issuedWeapon = doctrine->weaponId;
  out.maxHp = (doctrine != nullptr ? doctrine->hp : 100.0f) + (armour != nullptr ? armour->hpBonus : 0.0f);
  // Two reductions stack multiplicatively: each shaves a share of what got
  // through the other, so no pair of them reaches immunity.
  const f32 classDr = doctrine != nullptr ? doctrine->damageReduction : 0.0f;
  const f32 armourDr = armour != nullptr ? armour->damageReduction : 0.0f;
  out.damageReduction = 1.0f - (1.0f - classDr) * (1.0f - armourDr);
  out.primary = profile.equippedWeapon;
  if (!profile.equippedSidearm.empty()) out.sidearm = profile.equippedSidearm;
  if (doctrine != nullptr) {
    out.ability = doctrine->ability;
    out.abilityName = doctrine->abilityName;
    out.abilityCooldown = doctrine->abilityCooldown;
  }
  out.lootTierCap = 1 + std::max(0, content.rankIndexForXp(profile.xp)) / 2;
  out.ownedWeapons = profile.ownedWeapons;
  // What the record has bought at the posts: drills, conditioning, harness.
  const UpgradeTotals up = upgradeTotals(profile, content);
  out.maxHp += up.hpAdd;
  out.harness += up.harnessAdd;
  out.abilityCooldown *= up.abilityMul;
  out.reloadMul = up.reloadMul;
  out.reserveMul = up.reserveMul;
  out.spreadMul = up.spreadMul;
  out.xpMul = up.xpMul;
  return out;
}

glm::vec3 Operative::aim() const noexcept {
  const f32 c = std::cos(pitch);
  return {std::cos(yaw) * c, std::sin(pitch), std::sin(yaw) * c};
}

// ------------------------------------------------------------------ building

Result<std::unique_ptr<MissionWorld>> MissionWorld::create(const MissionDef& mission, const ContentLibrary& content,
                                                           JobSystem* jobs, std::span<const Loadout> players) {
  std::optional<Site> site = buildMissionSite(mission);
  if (!site) {
    if (!mission.mode.empty()) {
      return fail(Errc::Unsupported, "mission \"{}\": the \"{}\" mode is not ported yet", mission.id, mission.mode);
    }
    return fail(Errc::Unsupported, "mission \"{}\": no site called \"{}\" (only \"home\" and the station \"kourou\" are hand-built)",
                mission.id, mission.layout);
  }
  std::unique_ptr<MissionWorld> world(new MissionWorld(mission, content, std::move(*site)));
  if (Status s = world->build(jobs, players); !s) return tl::unexpected(std::move(s.error()));
  return world;
}

MissionWorld::~MissionWorld() = default;

Status MissionWorld::build(JobSystem* jobs, std::span<const Loadout> players) {
  auto physics = physics::PhysicsWorld::create({}, jobs);
  if (!physics) return tl::unexpected(std::move(physics.error()));
  physics_ = std::move(*physics);
  physicsSystem_ = std::make_unique<engine::PhysicsSystem>(*physics_);

  // Every solid part, a static box; and the ground plane that holds you up
  // anywhere (Level::resolve's floorTop_), its top at the site's floor.
  // A station's crew are content: their counters are laid out now.
  if (site_.station) {
    const std::vector<const CrewDef*> crew = content_.crewAt(mission_.layout);
    addCrewPosts(site_, crew);
  }
  colliders_ = siteColliders(site_);
  auto addStatic = [&](glm::vec3 centre, glm::vec3 half) {
    const ecs::Entity e = world_.create();
    world_.add<engine::Transform3D>(e, engine::Transform3D{.position = centre});
    world_.add<engine::RigidBody>(e, engine::RigidBody{.motion = physics::MotionType::Static});
    world_.add<engine::Collider>(e, engine::Collider{.shape = physics::ShapeDesc::box(half)});
  };
  for (const Collider& c : colliders_) addStatic((c.min + c.max) * 0.5f, (c.max - c.min) * 0.5f);
  addStatic({0.0f, site_.floorY - 0.5f, 0.0f}, {kGroundHalfExtent, 0.5f, kGroundHalfExtent});

  const Loadout fallback;
  if (players.empty()) players = std::span<const Loadout>(&fallback, 1);
  for (const Loadout& loadout : players) addPlayer(loadout);
  physicsSystem_->step(world_, 1e-6f);  // makes the bodies and characters now, not on the first real step
  if (physicsSystem_->characterCount() != players_.size()) {
    return fail(Errc::InvalidState, "the players' characters could not be made");
  }
  readPlayers();

  triggerFired_.assign(site_.triggers.size(), false);
  const std::string& issued = players.front().issuedWeapon;
  for (const WeaponDrop& drop : site_.drops) {
    Pickup p{.drop = drop, .weaponId = drop.weaponId == "@issued" ? issued : drop.weaponId};
    if (content_.weapon(p.weaponId) == nullptr) {
      log::warn(Category::Game, "mission \"{}\": the weapon \"{}\" at ({}, {}, {}) is not in the content", mission_.id,
                p.weaponId, drop.position.x, drop.position.y, drop.position.z);
    }
    pickups_.push_back(std::move(p));
  }

  // The Cybers, each asleep until its room's trigger fires (Game::init).
  for (const SiteHostile& sh : site_.hostiles) {
    const EnemyType* type = content_.enemy(sh.enemyId);
    if (type == nullptr) {
      log::warn(Category::Game, "mission \"{}\": no enemy \"{}\" in the content; not spawned", mission_.id,
                sh.enemyId);
      continue;
    }
    const usize index = addHostile(*type, sh.position, sh.group, sh.wakeOn);
    if (sh.marsh) hostiles_[index].bury();
  }
  spawnWaves();
  waveTotal_ = hostiles_.size();
  bossPending_ = !mission_.bossId.empty() && content_.enemy(mission_.bossId) != nullptr;
  if (!mission_.bossId.empty() && !bossPending_) {
    log::warn(Category::Game, "mission \"{}\": no boss \"{}\" in the content; the mission has no boss", mission_.id,
              mission_.bossId);
  }
  // Resupply set down along the route, and the cores to recover.
  for (const glm::vec3& at : site_.ammoCaches) supplies_.push_back({.pos = {at.x, site_.floorY + kSupplyHeight, at.z}});
  for (const glm::vec3& at : site_.medkits) {
    supplies_.push_back({.pos = {at.x, site_.floorY + kSupplyHeight, at.z}, .health = true});
  }
  for (const SiteCore& c : site_.cores) {
    cores_.push_back({.pos = {c.position.x, site_.floorY + kCoreHeight, c.position.z}, .group = c.group});
  }
  if (!site_.objectives.empty()) objectiveHint_ = site_.objectives.front().hint;
  lootRng_ ^= static_cast<u32>(std::hash<std::string>{}(mission_.id));

  const char* kind = site_.station ? "station" : site_.arena ? "arena" : site_.consumesWaves ? "expedition" : "site";
  log::info(Category::Game,
            "mission \"{}\" ({}): {} \"{}\", {} parts, {} static bodies, {} areas, {} triggers, {} objectives, "
            "{} pickups, {} supplies, {} cores, {} hostiles, boss {}, {} comms lines, {} cutscene shots, {} player(s)",
            mission_.id, mission_.name, kind, mission_.layout.empty() ? mission_.id : mission_.layout,
            site_.parts.size(), staticBodyCount(), site_.areas.size(), site_.triggers.size(), site_.objectives.size(),
            pickups_.size(), supplies_.size(), cores_.size(), hostiles_.size(),
            bossPending_ ? mission_.bossId : std::string("none"), mission_.comms.size(), mission_.scenes.size(),
            players_.size());
  return {};
}

usize MissionWorld::addHostile(const EnemyType& type, glm::vec3 at, std::string group, std::string wakeOn, bool boss,
                               f32 hpMult) {
  Hostile h;
  h.spawn(type, at, boss, hpMult);
  h.pos.y = site_.floorY;
  // Pushed clear of any cover it would start inside, or it walks into that
  // crate every step and never gets anywhere (Game::init).
  resolveBody(colliders_, site_.floorY, h.pos, type.radius, type.height);
  h.group = std::move(group);
  h.wakeOn = std::move(wakeOn);
  if (!h.wakeOn.empty()) h.stunT = Hostile::kAsleep;
  hostiles_.push_back(std::move(h));
  return hostiles_.size() - 1;
}

// Every wave at once, on rings round the middle (Game::init); an expedition
// has already placed its own, area by area. The boss waits.
void MissionWorld::spawnWaves() {
  if (site_.openWorld) {
    // A world is never empty when you arrive: a group already about in
    // each region, waiting (Game::init). More turn up as you go.
    objectiveHint_ = mission_.objective;
    for (usize r = 1; r < site_.regions.size(); ++r) {
      spawnWorldGroup(site_.regions[r].centre, 0.0f, site_.regions[r].radius * 0.6f);
    }
    return;
  }
  if (site_.consumesWaves || site_.station || pvp()) return;
  for (const WaveSpawn& w : mission_.waves) {
    const EnemyType* type = content_.enemy(w.enemyId);
    if (type == nullptr) {
      log::warn(Category::Game, "mission \"{}\": no enemy \"{}\" in the content; wave skipped", mission_.id, w.enemyId);
      continue;
    }
    glm::vec3 group(0.0f);
    for (i32 i = 0; i < w.count; ++i) {
      glm::vec3 at = site_.arena ? arenaSpawnPoint(site_, static_cast<i32>(hostiles_.size()), w.count, w.radius)
                                 : site_.playerSpawn + glm::vec3(std::cos(static_cast<f32>(i)) * w.radius, 0.0f,
                                                                 std::sin(static_cast<f32>(i)) * w.radius);
      if (w.marsh) {
        // Under the marsh they wait in threes, a few metres apart.
        if (i % 3 == 0) group = at;
        at = group + glm::vec3(std::cos(static_cast<f32>(i) * 2.1f) * 2.5f, 0.0f, std::sin(static_cast<f32>(i) * 2.1f) * 2.5f);
      }
      const usize index = addHostile(*type, at, "");
      if (w.marsh) hostiles_[index].bury();  // under the marsh till somebody comes near
    }
  }
}

f32 MissionWorld::nextRandom() noexcept { return static_cast<f32>(lcg(lootRng_) >> 8) / 16777216.0f; }

const Hostile* MissionWorld::boss() const noexcept {
  return bossIndex_ >= 0 ? &hostiles_[static_cast<usize>(bossIndex_)] : nullptr;
}

f32 MissionWorld::waveProgress() const noexcept {
  if (waveTotal_ == 0) return 1.0f;
  usize gone = 0;
  for (usize i = 0; i < waveTotal_ && i < hostiles_.size(); ++i) {
    if (!hostiles_[i].alive()) ++gone;
  }
  return static_cast<f32>(gone) / static_cast<f32>(waveTotal_);
}

usize MissionWorld::addPlayer(const Loadout& loadout) {
  Operative op;
  op.name = loadout.name;
  op.maxHp = std::max(1.0f, loadout.maxHp);
  op.hp = op.maxHp;
  op.damageReduction = std::clamp(loadout.damageReduction, 0.0f, 0.95f);
  // Three charges, none in a boss fight (Game::init).
  op.harnessMax = mission_.bossId.empty() ? loadout.harness : 0;
  op.harnessLeft = op.harnessMax;
  op.ability = loadout.ability;
  op.abilityName = loadout.abilityName;
  op.abilityCooldown = std::max(0.5f, loadout.abilityCooldown);
  op.lootTierCap = loadout.lootTierCap;
  op.ownedWeapons = loadout.ownedWeapons;
  op.reloadMul = loadout.reloadMul;
  op.reserveMul = loadout.reserveMul;
  op.spreadMul = loadout.spreadMul;
  op.xpMul = loadout.xpMul;
  op.yaw = spawnYawRadians();
  // Side by side, a metre apart, so two bodies do not start in one place.
  const glm::vec3 spawn = site_.playerSpawn + glm::vec3(static_cast<f32>(players_.size()) * 1.0f, 0.0f, 0.0f);
  op.body = world_.create();
  world_.add<engine::Name>(op.body, engine::Name{players_.empty() ? "player" : "player " + std::to_string(players_.size())});
  world_.add<engine::Transform3D>(op.body, engine::Transform3D{.position = spawn});
  // Erebus Cradle's body: 0.4 m round, 1.8 m tall; anything up to the step
  // height is walked up; walking off an edge is a fall (no snapping down).
  world_.add<engine::CharacterController>(op.body, engine::CharacterController{.radius = movement::kRadius,
                                                                               .height = movement::kHeight,
                                                                               .stepHeight = kStepHeight,
                                                                               .stickDownDistance = 0.0f});
  op.feet = op.previousFeet = spawn;
  players_.push_back(std::move(op));
  Operative& added = players_.back();
  // Armed from the start, unless the mission says otherwise: the sidearm,
  // then the primary (in hand).
  if (!mission_.startUnarmed) {
    equip(added, loadout.sidearm);
    equip(added, loadout.primary.empty() ? loadout.issuedWeapon : loadout.primary);
  }
  if (physicsSystem_ && players_.size() > 1 && physicsSystem_->characterCount() > 0) {
    physicsSystem_->step(world_, 1e-6f);  // a late joiner's body, now
  }
  return players_.size() - 1;
}

// Game::equipWeaponById: a pistol goes in the sidearm slot, anything else in
// the primary; either way it is now in hand, full.
void MissionWorld::equip(Operative& op, std::string_view weaponId) {
  const WeaponDef* def = content_.weapon(weaponId);
  if (def == nullptr) {
    if (!weaponId.empty()) log::warn(Category::Game, "no weapon \"{}\" in the content; not equipped", weaponId);
    return;
  }
  const usize slot = def->shape == "pistol" ? 0 : 1;
  Weapon gun = Weapon::from(*def);
  gun.reloadTime *= op.reloadMul;
  gun.reserveAmmo = static_cast<i32>(std::lround(static_cast<f32>(gun.reserveAmmo) * op.reserveMul));
  gun.spread *= op.spreadMul;
  op.guns[slot] = gun;
  op.filled[slot] = true;
  op.active = static_cast<i32>(slot);
}

usize MissionWorld::staticBodyCount() const noexcept { return physicsSystem_ ? physicsSystem_->bodyCount() : 0; }

f32 MissionWorld::spawnYawRadians() const noexcept {
  return site_.playerYawDegrees * std::numbers::pi_v<f32> / 180.0f;
}

void MissionWorld::readPlayers() {
  for (Operative& op : players_) {
    const engine::Transform3D& t = world_.get<engine::Transform3D>(op.body);
    op.feet = t.position;
    op.previousFeet = t.hasPrevious ? t.previousPosition : t.position;
  }
}

std::string MissionWorld::heldWeapon() const {
  const Weapon* w = players_.front().weapon();
  return w != nullptr && w->def != nullptr ? w->def->id : std::string();
}

const SiteObjective* MissionWorld::objective() const noexcept {
  return objectiveIndex_ < site_.objectives.size() ? &site_.objectives[objectiveIndex_] : nullptr;
}

std::string MissionWorld::objectiveText() const {
  if (site_.openWorld) return regionAt(local_ < players_.size() ? players_[local_].feet : site_.playerSpawn);
  if (const SiteObjective* o = objective()) return o->text;
  if (site_.arena && !complete_) {  // an arena's objective is the mission's own
    std::string text = mission_.objective;
    for (char& ch : text) ch = static_cast<char>(std::toupper(static_cast<unsigned char>(ch)));
    return text;
  }
  return {};
}

// Game::waypoint: a place to go if the objective is one (the way out of
// the room first, when it is through a door), otherwise the fight.
std::optional<Waypoint> MissionWorld::waypoint(usize player) const {
  if (complete_ || failed_ || site_.station || player >= players_.size()) return std::nullopt;
  const glm::vec3 me = players_[player].feet;
  auto flat = [](glm::vec3 v) { return glm::vec2(v.x, v.z); };
  std::string group;
  if (const SiteObjective* o = objective()) {
    if (o->sequence && seqInit_ && seqLastSung_ >= 0 && static_cast<usize>(seqLastSung_) < seqTaps_.size()) {
      // The arrow follows the phrase; it does not give the answer away.
      return Waypoint{.at = hostiles_[seqTaps_[static_cast<usize>(seqLastSung_)]].bodyCentre(), .label = "IT SANG"};
    }
    std::optional<Waypoint> place;
    if (o->timed != SiteObjective::Timed::None) {
      // Standing in the ring: nothing to say.
      if (glm::length(flat(me - o->zone)) < o->zoneRadius * 0.6f) return std::nullopt;
      place = Waypoint{.at = {o->zone.x, site_.floorY, o->zone.z},
                       .label = o->timed == SiteObjective::Timed::Uplink ? "UPLINK" : "HOLD",
                       .place = true};
    } else if (!o->collectGroup.empty()) {
      f32 best = 1e9f;
      for (const Core& c : cores_) {
        if (c.taken || c.group != o->collectGroup) continue;
        if (const f32 d = glm::length(c.pos - me); d < best) {
          best = d;
          place = Waypoint{.at = {c.pos.x, site_.floorY, c.pos.z}, .label = "CORE", .place = true};
        }
      }
    } else if (!o->trigger.empty() && !o->needsClear) {
      for (const SiteTrigger& t : site_.triggers) {
        if (t.id != o->trigger) continue;
        place = Waypoint{.at = {(t.min.x + t.max.x) * 0.5f, site_.floorY, (t.min.z + t.max.z) * 0.5f},
                         .label = "OBJECTIVE",
                         .place = true};
        break;
      }
    }
    if (place) {
      // Inside a room with the target elsewhere: the way out of the room.
      auto inside = [](const SiteArea& a, glm::vec3 p) {
        return p.x > a.min.x && p.x < a.max.x && p.z > a.min.z && p.z < a.max.z;
      };
      for (const SiteArea& a : site_.areas) {
        if (!inside(a, me) || !a.hasExit) continue;
        if (inside(a, place->at) || glm::length(flat(a.exit - me)) < 3.0f) break;
        place->at = a.exit;
        place->label = "THE WAY ON";
        break;
      }
      return place;
    }
    group = o->clearGroup;
  }
  // The fight: the boss if it is up, else the nearest of the encounter.
  const Hostile* best = nullptr;
  f32 bestD = 1e9f;
  for (const Hostile& h : hostiles_) {
    if (!h.blocksShots()) continue;
    if (h.isBoss) {
      best = &h;
      break;
    }
    if (!group.empty() && h.group != group) continue;
    if (const f32 d = glm::length(h.pos - me); d < bestD) {
      bestD = d;
      best = &h;
    }
  }
  if (best == nullptr) return std::nullopt;
  return Waypoint{.at = best->bodyCentre(), .label = best->isBoss ? best->type->name : std::string("HOSTILE")};
}

bool MissionWorld::triggerFired(std::string_view id) const noexcept {
  for (usize i = 0; i < site_.triggers.size(); ++i) {
    if (site_.triggers[i].id == id && triggerFired_[i]) return true;
  }
  return false;
}

const SiteTerminal* MissionWorld::terminalInReach(usize player) const noexcept {
  if (!site_.station || player >= players_.size()) return nullptr;
  constexpr f32 kReach = 3.2f;
  const glm::vec3 feet = players_[player].feet;
  const SiteTerminal* best = nullptr;
  f32 bestDistance = kReach;
  for (const SiteTerminal& t : site_.terminals) {
    if (std::abs(t.position.y - feet.y) > 2.0f) continue;
    const f32 d = glm::length(glm::vec2(t.position.x - feet.x, t.position.z - feet.z));
    if (d < bestDistance) {
      bestDistance = d;
      best = &t;
    }
  }
  return best;
}

MissionDef stationVisit(std::string_view layout) {
  if (layout == "cradle") return cradleVisit();
  MissionDef def;
  def.id = "station_" + std::string(layout.empty() ? "kourou" : layout);
  def.layout = "kourou";
  def.name = "DIVISION HIDEOUT";
  def.objective = "SOMEWHERE ON EARTH - STRIDER PROGRAMME";
  def.campaign.clear();
  def.expedition = false;
  // Daylight through a pad door, through smoke: the world outside is burning.
  def.sunColour = {1.00f, 0.78f, 0.58f};
  def.sunIntensity = 3.2f;
  def.fogDensity = 0.0040f;
  def.fogColour = {0.42f, 0.36f, 0.32f};
  def.skyZenith = {0.16f, 0.15f, 0.17f};
  def.skyHorizon = {0.62f, 0.46f, 0.34f};
  def.floorColour = {0.35f, 0.33f, 0.28f};
  def.ambient = {0.150f, 0.152f, 0.158f};
  def.ambientSet = true;
  return def;
}

usize MissionWorld::hostilesLeft() const noexcept {
  return static_cast<usize>(std::count_if(hostiles_.begin(), hostiles_.end(), [](const Hostile& h) { return h.alive(); }));
}

void MissionWorld::emit(MissionEvent event) { events_.push_back(std::move(event)); }

std::vector<MissionEvent> MissionWorld::takeEvents() { return std::exchange(events_, {}); }

void MissionWorld::teleport(glm::vec3 feet, usize player) {
  Operative& op = players_.at(player);
  engine::Transform3D& t = world_.get<engine::Transform3D>(op.body);
  t.position = feet;
  t.hasPrevious = false;
  op.motor.reset();
  op.feet = op.previousFeet = feet;
}

void MissionWorld::hurtHostile(usize index, f32 damage, usize byPlayer) {
  if (index < hostiles_.size()) damageHostile(index, damage, false, hostiles_[index].bodyCentre(), byPlayer);
}

// ------------------------------------------------------------------ cutscenes

void MissionWorld::startCutscene(const std::string& id) {
  f32 seconds = 0.0f;
  for (const CutsceneShot& shot : mission_.scenes) {
    if (shot.scene == id) seconds += shot.seconds;
  }
  if (seconds <= 0.0f) return;
  cutscene_ = id;
  cutsceneLeft_ = seconds + kCutsceneSlack;
  emit({.kind = MissionEvent::Kind::PlayCutscene, .text = id});
}

void MissionWorld::skipCutscene() {
  cutscene_.clear();
  cutsceneLeft_ = 0.0f;
}

void MissionWorld::start() {
  // "wake" plays on arrival: the one scene with no box to walk into.
  startCutscene("wake");
  fireComms(CommsTrigger::Deploy);
}

// ------------------------------------------------------------------ the step

void MissionWorld::step(f32 dt, std::span<const PlayerCommand> commands) {
  if (!(dt > 0.0f)) return;
  missionTime_ += dt;
  if (cutsceneLeft_ > 0.0f && (cutsceneLeft_ -= dt) <= 0.0f) skipCutscene();

  movePlayers(dt, commands);
  if (!complete_ && !failed_) {
    updateWeapons(dt, commands);
    updateProjectiles(dt);
  }
  updateHostiles(dt);
  if (historyLimit_ > 0) {
    std::vector<glm::vec3> at(hostiles_.size());
    // Where it was drawn: a diving Drone's height (lift) counts.
    for (usize h = 0; h < hostiles_.size(); ++h) at[h] = hostiles_[h].pos + glm::vec3(0.0f, hostiles_[h].lift, 0.0f);
    history_.push_back(std::move(at));
    while (history_.size() > historyLimit_) history_.pop_front();
  }
  if (site_.openWorld) updateOpenWorld(dt);
  if (tuning() && !complete_) updateTuning(dt);
  updateHealth(dt);
  updateTriggers();
  updateObjectives(dt);
  spawnBossIfReady();
  updatePickups(dt);
  if (!site_.station && waveProgress() >= 0.5f) fireComms(CommsTrigger::HalfCleared);
  checkComplete();
  updateComms(dt);
}

// The motor decides each body's velocity, the physics moves them. Nobody
// moves in a cutscene, on the ground or out of the fight.
void MissionWorld::movePlayers(f32 dt, std::span<const PlayerCommand> commands) {
  for (usize i = 0; i < players_.size(); ++i) {
    Operative& op = players_[i];
    const PlayerCommand none;
    const PlayerCommand& cmd = i < commands.size() ? commands[i] : none;
    engine::CharacterController& cc = world_.get<engine::CharacterController>(op.body);
    if (cmd.idle) {  // no command this tick: wait exactly as it is
      cc.moveVelocity = glm::vec3(0.0f);
      cc.verticalVelocity = 0.0f;
      continue;
    }
    op.yaw = cmd.yaw;
    op.pitch = std::clamp(cmd.pitch, -1.5f, 1.5f);
    if (op.phase.stage == PhaseStage::Dash) {
      // PHASE STEP: between teleports (updatePhase) the Wraith stands,
      // facing the next corner.
      cc.moveVelocity = glm::vec3(0.0f);
      cc.verticalVelocity = -2.0f;  // settles on what it landed on
      op.yaw = op.phase.facing();
      continue;
    }
    // Drawing the zigzag (PHASE STEP), the Wraith stands where it is.
    // (SYSTEMS BREACH keeps the legs going unless kBreach says otherwise.)
    const bool still = cutscenePlaying() || !op.up() || complete_ || failed_ || op.phase.active() ||
                       (!kBreach.walkWhileKeying && op.breach.handsBusy()) ||
                       (!kAegis.walkWhileHands && op.aegis.stage == AegisStage::Hand) ||
                       op.aegis.stage == AegisStage::Cover;  // AEGIS BARRIER: stands while it covers you
    const glm::vec3 v = op.motor.update(dt, still ? MotorInput{} : cmd.move, cmd.yaw, op.feet, colliders_);
    cc.moveVelocity = {v.x, 0.0f, v.z};
    cc.verticalVelocity = v.y;
  }
  physicsSystem_->step(world_, dt);
  readPlayers();
  for (usize i = 0; i < players_.size(); ++i) {
    if (i < commands.size() && commands[i].idle) continue;
    Operative& op = players_[i];
    if (op.phase.stage == PhaseStage::Dash) continue;  // the motor sits the teleports out (reset at the end)
    const engine::CharacterController& cc = world_.get<engine::CharacterController>(op.body);
    op.motor.land(cc.ground == physics::GroundState::OnGround, cc.velocity);
  }
  if (!replica_) {
    updatePhase(dt);
    updateBreach(dt);
    updateAegis(dt);
  }
}

void MissionWorld::predictLocal(f32 dt, usize local, const PlayerCommand& command) {
  if (!(dt > 0.0f) || local >= players_.size()) return;
  Operative& op = players_[local];
  op.yaw = command.yaw;
  op.pitch = std::clamp(command.pitch, -1.5f, 1.5f);
  // PHASE STEP runs on the server: the body stands still here, and each
  // snapshot puts it where the dash has got to.
  const bool still = cutscenePlaying() || !op.up() || complete_ || failed_ || op.phase.active() ||
                     (!kBreach.walkWhileKeying && op.breach.handsBusy()) ||
                     (!kAegis.walkWhileHands && op.aegis.stage == AegisStage::Hand) ||
                     op.aegis.stage == AegisStage::Cover;
  engine::CharacterController& cc = world_.get<engine::CharacterController>(op.body);
  const glm::vec3 v = op.motor.update(dt, still ? MotorInput{} : command.move, command.yaw, op.feet, colliders_);
  cc.moveVelocity = {v.x, 0.0f, v.z};
  cc.verticalVelocity = v.y;
  physicsSystem_->step(world_, dt);  // a replica has only this one body
  const engine::Transform3D& t = world_.get<engine::Transform3D>(op.body);
  op.previousFeet = op.feet;
  op.feet = t.position;
  op.motor.land(cc.ground == physics::GroundState::OnGround, cc.velocity);
}

void MissionWorld::makeReplica(usize local) {
  replica_ = true;
  local_ = local;
  // Only the local player is a body; the others are positions from the
  // server, so the predicted body never bumps into a ghost of theirs.
  for (usize i = 0; i < players_.size(); ++i) {
    if (i == local) continue;
    Operative& op = players_[i];
    world_.destroy(op.body);
    op.body = world_.create();
    world_.add<engine::Transform3D>(op.body, engine::Transform3D{.position = op.feet});
  }
  world_.flush();
  physicsSystem_->step(world_, 1e-6f);
}

void MissionWorld::setLocalBody(usize local, glm::vec3 feet, const PlayerMotor::State& motor) {
  Operative& op = players_.at(local);
  engine::Transform3D& t = world_.get<engine::Transform3D>(op.body);
  t.position = feet;
  op.feet = feet;
  op.motor.setState(motor);
}

void MissionWorld::setAbsent(usize player) {
  if (player >= players_.size()) return;
  Operative& op = players_[player];
  op.out = true;
  op.hp = 0.0f;
  op.downT = 0.0f;
  op.phase = {};
  op.breach = {};
  op.aegis = {};
  if (!replica_) {  // a body nobody steers stops where it is
    engine::CharacterController& cc = world_.get<engine::CharacterController>(op.body);
    cc.moveVelocity = glm::vec3(0.0f);
    cc.verticalVelocity = 0.0f;
  }
}

void MissionWorld::rejoin(usize player, const Loadout& loadout) {
  if (player >= players_.size()) return;
  Operative& op = players_[player];
  op.name = loadout.name;
  op.out = false;
  op.maxHp = std::max(1.0f, loadout.maxHp);
  op.hp = op.maxHp;
  op.damageReduction = std::clamp(loadout.damageReduction, 0.0f, 0.95f);
  op.harnessMax = mission_.bossId.empty() ? loadout.harness : 0;
  op.harnessLeft = op.harnessMax;
  op.overshield = op.overshieldMax = 0.0f;
  op.ability = loadout.ability;
  op.abilityName = loadout.abilityName;
  op.abilityCooldown = std::max(0.5f, loadout.abilityCooldown);
  op.abilityCool = 0.0f;
  op.lootTierCap = loadout.lootTierCap;
  op.ownedWeapons = loadout.ownedWeapons;
  op.reloadMul = loadout.reloadMul;
  op.reserveMul = loadout.reserveMul;
  op.spreadMul = loadout.spreadMul;
  op.xpMul = loadout.xpMul;
  op.downT = 0.0f;
  op.guns = {};
  op.filled = {};
  op.active = -1;
  if (!mission_.startUnarmed) {
    equip(op, loadout.sidearm);
    equip(op, loadout.primary.empty() ? loadout.issuedWeapon : loadout.primary);
  }
}

void MissionWorld::stepReplica(f32 dt) {
  if (!(dt > 0.0f)) return;
  // A third of the way there each 1/120 s: a 25 Hz gap closes in ~3 ticks.
  const f32 glide = 1.0f - std::pow(0.67f, dt * 120.0f);
  auto ease = [glide](glm::vec3& at, glm::vec3 target) {
    at = glm::length(target - at) > 3.0f ? target : glm::mix(at, target, glide);  // far off: a teleport, not a glide
  };
  for (usize i = 0; i < players_.size(); ++i) {
    Operative& op = players_[i];
    op.hurtFlash = std::max(0.0f, op.hurtFlash - dt * 1.6f);
    op.hitMarker = std::max(0.0f, op.hitMarker - dt * 7.0f);
    if (op.phase.active()) op.phase.t += dt;  // PHASE STEP's clock runs on; the next snapshot sets it right
    if (op.aegis.active()) op.aegis.t += dt;  // and AEGIS BARRIER's
    if (op.breach.active()) {  // and SYSTEMS BREACH's, the disc flying on as it was thrown
      op.breach.t += dt;
      if (op.breach.stage == BreachStage::Flight) {
        op.breach.discVel.y -= kBreach.gravity * dt;
        op.breach.disc += op.breach.discVel * dt;
      }
    }
    if (i == local_ || i >= opTargets_.size()) continue;
    op.previousFeet = op.feet;
    ease(op.feet, opTargets_[i]);
  }
  for (usize i = 0; i < hostiles_.size(); ++i) {
    Hostile& h = hostiles_[i];
    h.hitFlash = std::max(0.0f, h.hitFlash - dt * 4.0f);
    if (i < foeTargets_.size()) ease(h.pos, foeTargets_[i]);
  }
  for (Pickup& p : pickups_) p.bob += dt * kPickupBobRate;
  for (Supply& s : supplies_) s.bob += dt * kPickupBobRate;
  commsShown_ += dt;  // the next snapshot sets it right; between them, the box fades on time
}

// Game::update's firing: the gun in hand, the reload, the swap.
void MissionWorld::updateWeapons(f32 dt, std::span<const PlayerCommand> commands) {
  for (usize i = 0; i < players_.size(); ++i) {
    Operative& op = players_[i];
    const PlayerCommand none;
    const PlayerCommand& cmd = i < commands.size() ? commands[i] : none;
    // The gun in hand runs its clock and its reload; the holstered one only
    // its clock (a swap abandons a reload).
    for (usize g = 0; g < op.guns.size(); ++g) {
      if (static_cast<i32>(g) == op.active) op.guns[g].update(dt);
      else op.guns[g].cooldown = std::max(0.0f, op.guns[g].cooldown - dt);
    }
    op.abilityCool = std::max(0.0f, op.abilityCool - dt);
    if (cmd.idle) continue;  // nothing pressed, nothing let go
    // No guns while PHASE STEP runs (both hands are busy drawing, then
    // running), while SYSTEMS BREACH is in the hands (keying, the throw), or
    // while AEGIS BARRIER runs (the menu, then the view out in front of you).
    const bool canAct = op.up() && !cutscenePlaying() && !op.phase.active() && !op.breach.handsBusy() &&
                        !op.aegis.handsBusy();
    const bool reloadPressed = cmd.reload && !op.reloadWas;
    op.reloadWas = cmd.reload;
    const bool firePressed = cmd.fire && !op.fireWas;
    op.fireWas = cmd.fire;
    const bool abilityPressed = cmd.ability && !op.abilityWas;
    op.abilityWas = cmd.ability;
    if (!canAct) continue;
    if (abilityPressed) useAbility(i);

    if (cmd.select >= 0 && cmd.select <= 1 && op.filled[static_cast<usize>(cmd.select)] && op.active != cmd.select) {
      if (Weapon* w = op.weapon()) w->reloading = false;  // a swap abandons a reload
      op.active = cmd.select;
    }
    Weapon* w = op.weapon();
    if (w == nullptr) continue;
    if (reloadPressed && !w->reloading && w->ammoInMag < w->magSize && w->reserveAmmo > 0) {
      w->startReload();
      emit({.kind = MissionEvent::Kind::Reloading, .player = static_cast<u8>(i)});
    }
    // An empty magazine reloads itself on the trigger; an empty gun clicks.
    if (cmd.fire && w->ammoInMag <= 0 && !w->reloading) {
      if (w->reserveAmmo > 0) {
        w->startReload();
        emit({.kind = MissionEvent::Kind::Reloading, .player = static_cast<u8>(i)});
      } else if (firePressed) {
        emit({.kind = MissionEvent::Kind::DryFire, .player = static_cast<u8>(i)});
      }
    }
    if (!cmd.fire || !w->canFire()) continue;

    const glm::vec3 eye = op.eye();
    const glm::vec3 dir = op.aim();
    ++op.shots;
    emit({.kind = MissionEvent::Kind::Shot, .weaponId = w->def ? w->def->id : std::string(),
          .player = static_cast<u8>(i), .at = eye + dir * 0.6f});
    if (w->launcher()) {
      if (w->launch()) {
        projectiles_.push_back(w->launchRound(eye, dir, static_cast<u8>(i)));
        w->primed = false;  // spent on this round
      }
      continue;
    }
    if (pvp()) {
      pvpShot(i, eye, dir, *w);
      w->ammoInMag = std::max(0, w->ammoInMag - 1);
      w->cooldown = w->fireInterval;
      continue;
    }
    // Lag compensation: the round meets the Cybers where this player saw them.
    const u32 back = i < rewind_.size() ? rewind_[i] : 0;
    const std::vector<glm::vec3> now = back > 0 ? rewindHostiles(back) : std::vector<glm::vec3>{};
    w->fire(eye, dir, colliders_, hostiles_, shotBuffer_);
    if (back > 0) restoreHostiles(now);
    for (const ShotResult& shot : shotBuffer_) {
      emit({.kind = MissionEvent::Kind::Impact, .at = shot.point, .amount = shot.hitHostile ? 1.0f : 0.0f});
      if (shot.hitHostile) {
        damageHostile(static_cast<usize>(shot.hostileIndex), shot.damage, shot.headshot, shot.point, i);
      }
    }
  }
}

void MissionWorld::updateProjectiles(f32 dt) {
  for (Projectile& p : projectiles_) {
    glm::vec3 at{0.0f};
    i32 direct = -1;
    if (!stepProjectile(p, dt, colliders_, site_.floorY, hostiles_, at, direct)) continue;
    emit({.kind = MissionEvent::Kind::Impact, .at = at, .amount = 1.0f});
    for (const BlastHit& hit : blast(at, p.splash, p.damage, direct, hostiles_)) {
      damageHostile(static_cast<usize>(hit.hostileIndex), hit.damage * (p.primed ? kPrimedBlast : 1.0f), p.primed,
                    at, p.owner);
    }
  }
  std::erase_if(projectiles_, [](const Projectile& p) { return p.life <= 0.0f; });
}

// Game::damageHostile: the hit, the kill, the xp and the resupply it drops.
void MissionWorld::damageHostile(usize index, f32 damage, bool headshot, glm::vec3 at, usize byPlayer) {
  Hostile& h = hostiles_.at(index);
  if (!h.blocksShots()) return;
  const bool killed = h.takeDamage(damage);
  Operative* by = byPlayer < players_.size() ? &players_[byPlayer] : nullptr;
  if (by != nullptr) by->hitMarker = 1.0f;
  emit({.kind = MissionEvent::Kind::HostileHurt, .text = headshot ? "head" : "", .player = static_cast<u8>(byPlayer),
        .at = at, .amount = damage});
  if (!killed) return;
  if (by != nullptr) {
    ++by->kills;
    by->xp += static_cast<i32>(std::lround(h.type->xp * by->xpMul));
    ++by->killsOf[h.type->id];
    if (tuning()) {  // Game::creditNotes: a Cyber's song, by how big it is
      const i32 n = h.maxHp >= 200.0f ? 3 : h.maxHp >= 100.0f ? 2 : 1;
      by->notes = std::min(20, by->notes + n);
    }
    if (headshot) ++by->headshots;
    if (const Weapon* gun = by->weapon(); gun != nullptr && gun->def != nullptr) ++by->killsWith[gun->def->shape];
  }
  emit({.kind = MissionEvent::Kind::HostileKilled, .text = h.type->id, .player = static_cast<u8>(byPlayer),
        .at = h.pos});
  // A fixed rotation, not a roll: every third kill drops health, the rest
  // ammo, so a mission's resupply is a known quantity (Game::dropPickup).
  supplies_.push_back({.pos = {h.pos.x, site_.floorY + kSupplyHeight, h.pos.z}, .health = killCount_ % 3 == 2});
  ++killCount_;
  maybeDropWeapon(h, byPlayer);
}

// Game::maybeDropWeapon: a boss always drops something, a heavy frame often,
// the rank and file rarely. What can drop: the killer's field weapons up to
// their rank's tier (one higher off a boss), none they own or already lying
// in this mission.
void MissionWorld::maybeDropWeapon(const Hostile& h, usize byPlayer) {
  if (byPlayer >= players_.size() || h.type->structure) return;
  const Operative& by = players_[byPlayer];
  const std::string& kind = h.type->id;
  const f32 chance = h.isBoss                                 ? 1.0f
                     : (kind == "warden" || kind == "colossus") ? 0.22f
                     : kind == "marauder"                       ? 0.08f
                                                                : 0.045f;
  if (nextRandom() >= chance && !lootAlways_) return;
  const i32 tierCap = by.lootTierCap + (h.isBoss ? 1 : 0);
  std::vector<const WeaponDef*> pool;  // content weapons are sorted by id
  for (const WeaponDef& w : content_.weapons()) {
    if (w.source != "drop" || w.tier > tierCap) continue;
    if (std::find(by.ownedWeapons.begin(), by.ownedWeapons.end(), w.id) != by.ownedWeapons.end()) continue;
    if (std::find(dropped_.begin(), dropped_.end(), w.id) != dropped_.end()) continue;
    pool.push_back(&w);
  }
  if (pool.empty()) return;
  const WeaponDef* w = pool[static_cast<usize>(nextRandom() * static_cast<f32>(pool.size())) % pool.size()];
  const glm::vec3 at{h.pos.x + 0.6f, site_.floorY + kSupplyHeight, h.pos.z + 0.4f};
  loot_.push_back({.weaponId = w->id, .pos = at});
  dropped_.push_back(w->id);
  emit({.kind = MissionEvent::Kind::LootDropped, .weaponId = w->id, .at = at});
}

// Hits take the barrier first, then health, less armour (Player::takeDamage).
void MissionWorld::hurtPlayer(usize player, f32 damage, glm::vec3 from) {
  Operative& op = players_[player];
  if (kPhaseStep.untouchable && op.phase.active()) return;  // PHASE STEP: out of reach while it runs
  f32 dmg = damage * (1.0f - op.damageReduction);
  const bool hadShield = op.overshield > 0.0f;
  const f32 soaked = std::min(op.overshield, dmg);
  op.overshield -= soaked;
  const f32 taken = dmg - soaked;
  op.hp = std::max(0.0f, op.hp - taken);
  if (taken > 0.0f) op.hurtFlash = 1.0f;  // a hit the barrier soaked whole flashes it, not you (the scene's)
  emit({.kind = MissionEvent::Kind::PlayerHurt, .player = static_cast<u8>(player), .at = from, .amount = dmg});
  if (hadShield && op.overshield <= 0.0f) {
    emit({.kind = MissionEvent::Kind::ShieldBroken, .player = static_cast<u8>(player)});
  }
}

// Game::useAbility: the doctrine's, on its cooldown.
void MissionWorld::useAbility(usize player) {
  Operative& op = players_[player];
  if (site_.station || complete_ || failed_ || op.abilityCool > 0.0f) return;
  op.abilityCool = op.abilityCooldown;
  ++op.abilityUses;
  std::string said;
  switch (op.ability) {
    case AbilityKind::Barrier:
      // The hands first (the gauntlet, the menu, the tap); the shield goes
      // up at the tap (updateAegis).
      op.aegis = {.stage = AegisStage::Hand};
      said = "AEGIS BARRIER";
      break;
    case AbilityKind::Breach:
      // The hands first (keying the code, the disc, the throw); the flight
      // and the burst follow on their own (updateBreach), and the burst says
      // what it stunned.
      op.breach = {.stage = BreachStage::Hand};
      said = "SYSTEMS BREACH";
      break;
    case AbilityKind::Phase:
      // The draw first (the player stands still); the dash follows on its
      // own (updatePhase), and its end says what it put down.
      startPhase(op);
      said = "PHASE STEP";
      break;
  }
  op.note = said;
  op.noteTime = kAbilityNoteSeconds;
  emit({.kind = MissionEvent::Kind::AbilityUsed, .text = said, .player = static_cast<u8>(player), .at = op.feet});
}

// ------------------------------------------------------------- PHASE STEP

// The zigzag is laid out on the ground from where the Wraith stands and the
// way it looks (flattened): three strokes, each legForward on and legSide
// across, right, then left, then right, as the finger draws them.
void MissionWorld::startPhase(Operative& op) {
  PhaseRun run;
  run.stage = PhaseStage::Draw;
  run.yaw = op.yaw;
  const glm::vec3 forward(std::cos(op.yaw), 0.0f, std::sin(op.yaw));
  const glm::vec3 right = glm::normalize(glm::cross(forward, glm::vec3(0.0f, 1.0f, 0.0f)));
  constexpr std::array<f32, 3> kSide{1.0f, -1.0f, 1.0f};
  run.path[0] = op.feet;
  for (usize k = 0; k < kSide.size(); ++k) {
    run.path[k + 1] = run.path[k] + forward * kPhaseStep.legForward + right * (kSide[k] * kPhaseStep.legSide);
  }
  op.phase = std::move(run);
}

// After the physics step: the draw's clock, then the dash: what it passed
// goes down, and a stroke ends on its corner (or against a wall).
void MissionWorld::updatePhase(f32 dt) {
  for (usize i = 0; i < players_.size(); ++i) {
    Operative& op = players_[i];
    PhaseRun& run = op.phase;
    if (!run.active()) continue;
    if (!op.up() || cutscenePlaying() || complete_ || failed_) {
      endPhase(i);
      continue;
    }
    run.t += dt;
    if (run.stage == PhaseStage::Draw) {
      if (run.t < kPhaseStep.drawSeconds()) continue;
      run.stage = PhaseStage::Dash;
      run.t = 0.0f;
      const glm::vec3 drift = op.feet - run.path[0];  // nothing should have moved it, but if it did
      for (glm::vec3& corner : run.path) corner += drift;
      phaseStrike(i, op.feet, op.feet);  // what stands where it starts
      continue;
    }
    // The teleports, blinkSeconds apart, one to each corner; then the
    // finishing slash, and it is over.
    while (run.active() && run.leg < 3u && run.t >= kPhaseStep.blinkSeconds * static_cast<f32>(run.leg + 1u)) {
      phaseBlink(i);
    }
    if (run.t >= kPhaseStep.dashSeconds()) endPhase(i);
  }
}

// One teleport, to the next corner: in pieces, so a wall stops it at the
// wall rather than inside it. Everything on the way is struck.
void MissionWorld::phaseBlink(usize player) {
  Operative& op = players_[player];
  PhaseRun& run = op.phase;
  const glm::vec3 from = op.feet;
  const glm::vec3 to(run.path[run.leg + 1u].x, from.y, run.path[run.leg + 1u].z);
  constexpr i32 kPieces = 12;
  const glm::vec3 piece = (to - from) / static_cast<f32>(kPieces);
  glm::vec3 at = from;
  for (i32 k = 0; k < kPieces; ++k) {
    glm::vec3 next = at + piece;
    resolveBody(colliders_, site_.floorY, next, movement::kRadius, movement::kHeight);
    if (glm::length(glm::vec2(next.x - at.x, next.z - at.z)) < 0.02f) break;  // against a wall
    at = next;
  }
  phaseStrike(player, from, at);
  ++run.leg;
  const glm::vec3 shift = at - run.path[run.leg];
  for (usize k = run.leg; k < run.path.size(); ++k) run.path[k] += shift;
  if (!replica_) {
    engine::Transform3D& t = world_.get<engine::Transform3D>(op.body);
    t.position = at;
    t.hasPrevious = false;
  }
  op.feet = op.previousFeet = at;
  op.yaw = run.facing();
}

// Everything within killRadius of the stretch from `from` to `to` goes down
// (a boss takes bossDamage instead, once a use). Structures (the taps a
// sequence breaks in order, the things a stage destroys) are left alone, so
// it never solves a puzzle out of order.
void MissionWorld::phaseStrike(usize player, glm::vec3 from, glm::vec3 to) {
  Operative& op = players_[player];
  PhaseRun& run = op.phase;
  if (run.struck.size() < hostiles_.size()) run.struck.resize(hostiles_.size(), 0);
  const glm::vec2 a(from.x, from.z), b(to.x, to.z);
  const glm::vec2 ab = b - a;
  const f32 len2 = glm::dot(ab, ab);
  for (usize h = 0; h < hostiles_.size(); ++h) {
    Hostile& foe = hostiles_[h];
    if (run.struck[h] != 0 || !foe.blocksShots() || foe.type == nullptr || foe.type->structure) continue;
    if (std::abs(foe.pos.y - from.y) > 3.0f) continue;  // a floor above or below
    const glm::vec2 p(foe.pos.x, foe.pos.z);
    const f32 along = len2 > 1e-8f ? std::clamp(glm::dot(p - a, ab) / len2, 0.0f, 1.0f) : 0.0f;
    if (glm::length(p - (a + ab * along)) > kPhaseStep.killRadius) continue;
    run.struck[h] = 1;
    damageHostile(h, foe.isBoss ? kPhaseStep.bossDamage : foe.hp + 1.0f, false, foe.bodyCentre(), player);
    if (!hostiles_[h].blocksShots()) ++run.downed;
  }
}

// The teleports are over: back in first person, standing, the next round
// primed (as PHASE STEP always left it). Cut short by going down, a
// cutscene or the end, it just stops.
void MissionWorld::endPhase(usize player) {
  Operative& op = players_[player];
  const bool finished = op.phase.stage == PhaseStage::Dash && op.up() && !cutscenePlaying() && !complete_ && !failed_;
  const i32 downed = op.phase.downed;
  op.phase = {};
  op.motor.reset();
  if (!replica_) {
    engine::CharacterController& cc = world_.get<engine::CharacterController>(op.body);
    cc.moveVelocity = glm::vec3(0.0f);
    cc.verticalVelocity = 0.0f;
  }
  if (!finished) return;
  if (Weapon* w = op.weapon()) w->primed = true;
  op.note = downed > 0 ? std::format("PHASE STEP - {} DOWN - NEXT SHOT PRIMED", downed)
                       : std::string("PHASE STEP - NEXT SHOT PRIMED");
  op.noteTime = kAbilityNoteSeconds;
}

// ---------------------------------------------------------- SYSTEMS BREACH

// After the physics step: the hands' clock, then the disc's flight, then
// the burst's (the scene's flash), and it is over.
void MissionWorld::updateBreach(f32 dt) {
  for (usize i = 0; i < players_.size(); ++i) {
    Operative& op = players_[i];
    BreachRun& run = op.breach;
    if (!run.active()) continue;
    if (cutscenePlaying() || complete_ || failed_ || (run.stage == BreachStage::Hand && !op.up())) {
      run = {};  // a disc already thrown flies on if its thrower goes down; the rest just stops
      continue;
    }
    run.t += dt;
    switch (run.stage) {
      case BreachStage::Hand: {
        if (run.t < kBreach.handSeconds()) break;
        // The flick: out of the left hand, a little right of the middle of
        // the view, along the look.
        const glm::vec3 aim = op.aim();
        const glm::vec3 up(0.0f, 1.0f, 0.0f);
        const glm::vec3 across = glm::cross(aim, up);
        const glm::vec3 right = glm::length(across) > 1e-4f ? glm::normalize(across) : glm::vec3(1.0f, 0.0f, 0.0f);
        run.disc = op.eye() + aim * 0.55f + right * 0.1f - up * 0.08f;
        run.discVel = aim * kBreach.throwSpeed + up * kBreach.throwLift;
        run.stage = BreachStage::Flight;
        run.t = 0.0f;
        break;
      }
      case BreachStage::Flight: {
        Projectile disc{.pos = run.disc, .vel = run.discVel, .gravity = kBreach.gravity,
                        .life = std::max(1e-3f, kBreach.maxFlightSeconds - run.t + dt), .owner = static_cast<u8>(i)};
        glm::vec3 at{0.0f};
        i32 direct = -1;
        if (stepProjectile(disc, dt, colliders_, site_.floorY, hostiles_, at, direct)) {
          run.disc = at;
          breachBurst(i);
        } else {
          run.disc = disc.pos;
          run.discVel = disc.vel;
        }
        break;
      }
      case BreachStage::Burst:
        if (run.t >= kBreach.burstSeconds) run = {};
        break;
      case BreachStage::None: break;
    }
  }
}

// ------------------------------------------------------------ AEGIS BARRIER

// After the physics step: the hands' clock (the gauntlet, the menu, the
// tap); at the tap the shield goes up, then the cover (the scene's view of
// it climbing over the body), and it is over.
void MissionWorld::updateAegis(f32 dt) {
  for (Operative& op : players_) {
    AegisRun& run = op.aegis;
    if (!run.active()) continue;
    if (cutscenePlaying() || complete_ || failed_ || !op.up()) {
      run = {};  // cut short: a shield already up stays up
      continue;
    }
    run.t += dt;
    if (run.stage == AegisStage::Hand && run.t >= kAegis.handSeconds()) {
      // The tap. Replaces whatever is left of the last one: holding the
      // button through a fight does not stack into immunity.
      op.overshieldMax = op.overshield = kAegis.shield;
      run = {.stage = AegisStage::Cover};
    } else if (run.stage == AegisStage::Cover && run.t >= kAegis.coverSeconds) {
      run = {};
    }
  }
}

// Where the disc goes off: everything within stunRadius stands where it is
// (a boss for less). No damage, and a sleeper stays asleep.
void MissionWorld::breachBurst(usize player) {
  Operative& op = players_[player];
  BreachRun& run = op.breach;
  run.stage = BreachStage::Burst;
  run.t = 0.0f;
  run.discVel = glm::vec3(0.0f);
  i32 caught = 0;
  for (Hostile& h : hostiles_) {
    if (!h.blocksShots() || h.asleep()) continue;
    if (glm::length(h.bodyCentre() - run.disc) > kBreach.stunRadius) continue;
    h.stunT = std::max(h.stunT, h.isBoss ? kBreach.stunBossSeconds : kBreach.stunSeconds);
    ++caught;
  }
  run.caught = caught;
  op.note = std::format("SYSTEMS BREACH - {} STUNNED", caught);
  op.noteTime = kAbilityNoteSeconds;
}

// Each Cyber goes for the nearest player who is up; what it lands is that
// player's to take, less their armour. Nothing lands in a cutscene.
void MissionWorld::updateHostiles(f32 dt) {
  // Out of the marsh: one that somebody comes near comes up, and the two
  // nearest still under it come up with it (THE CAUSEWAY: "in threes").
  for (usize i = 0; i < hostiles_.size(); ++i) {
    if (!hostiles_[i].buried || !hostiles_[i].alive()) continue;
    const bool near = std::any_of(players_.begin(), players_.end(), [&](const Operative& op) {
      return op.up() && glm::length(glm::vec2(op.feet.x - hostiles_[i].pos.x, op.feet.z - hostiles_[i].pos.z)) <
                            kCyber.marshNotice;
    });
    if (!near) continue;
    const glm::vec3 at = hostiles_[i].pos;
    hostiles_[i].comeUp();
    for (int k = 0; k < 2; ++k) {
      Hostile* next = nullptr;
      for (Hostile& o : hostiles_) {
        if (!o.buried || !o.alive() || glm::length(o.pos - at) > kCyber.marshCall) continue;
        if (next == nullptr || glm::length(o.pos - at) < glm::length(next->pos - at)) next = &o;
      }
      if (next != nullptr) next->comeUp();
    }
  }
  for (Hostile& h : hostiles_) {
    if (!h.alive()) continue;
    usize target = players_.size();
    f32 best = 1e9f;
    for (usize i = 0; i < players_.size(); ++i) {
      if (!players_[i].up()) continue;
      const f32 d = glm::length(players_[i].feet - h.pos);
      if (d < best) {
        best = d;
        target = i;
      }
    }
    const glm::vec3 aimAt = target < players_.size() ? players_[target].feet : players_.front().feet;
    const HostileState was = h.state;
    const bool attacked = h.update(dt, aimAt, colliders_, site_.floorY);
    // A swarm moves together: one climber giving chase brings the idle ones
    // round it (not the sleepers: their room's trigger wakes them).
    if (h.type->climbs && was == HostileState::Idle && h.state == HostileState::Chase) {
      for (Hostile& o : hostiles_) {
        if (&o == &h || !o.alive() || o.type != h.type || o.state != HostileState::Idle || o.asleep()) continue;
        if (glm::length(o.pos - h.pos) < kCyber.swarmCall) o.state = HostileState::Chase;
      }
    }
    // A swing, a dive or a Warden's shot that missed is still heard.
    const bool struck = attacked || (h.sinceAttack == 0.0f && h.state == HostileState::Attack);
    if (!struck || target >= players_.size()) continue;
    emit({.kind = MissionEvent::Kind::HostileAttack,
          .text = h.slammed ? "slam" : h.type->ranged ? "ranged" : "melee",
          .at = h.bodyCentre()});
    if (!attacked || cutscenePlaying() || complete_ || failed_) continue;
    if (h.slammed) {
      // The shockwave: everyone within slamRadius, full at its fists, half at the edge.
      for (usize i = 0; i < players_.size(); ++i) {
        if (!players_[i].up()) continue;
        const f32 d = glm::length(glm::vec2(players_[i].feet.x - h.pos.x, players_[i].feet.z - h.pos.z));
        if (d > kCyber.slamRadius) continue;
        hurtPlayer(i, h.type->damage * (1.0f - 0.5f * d / kCyber.slamRadius), h.pos);
      }
      continue;
    }
    hurtPlayer(target, h.type->damage, h.pos);
  }
  // ...and spreads out as it pours in, rather than stacking up in one spot.
  for (usize a = 0; a < hostiles_.size(); ++a) {
    Hostile& ha = hostiles_[a];
    if (!ha.blocksShots() || ha.type == nullptr || !ha.type->climbs || ha.climbing || ha.lunging()) continue;
    for (usize b = a + 1; b < hostiles_.size(); ++b) {
      Hostile& hb = hostiles_[b];
      if (!hb.blocksShots() || hb.type != ha.type || hb.climbing || hb.lunging()) continue;
      glm::vec3 d = ha.pos - hb.pos;
      d.y = 0.0f;
      const f32 l = glm::length(d);
      if (l >= kCyber.swarmSpacing || l < 1e-4f) continue;
      const glm::vec3 push = d / l * ((kCyber.swarmSpacing - l) * 0.5f * std::min(1.0f, dt * 8.0f));
      ha.pos += push;
      hb.pos -= push;
      resolveBody(colliders_, site_.floorY, ha.pos, ha.type->radius, ha.type->height);
      resolveBody(colliders_, site_.floorY, hb.pos, hb.type->radius, hb.type->height);
    }
  }
}

// Down, not out, while the harness has a charge (Game::update).
void MissionWorld::updateHealth(f32 dt) {
  for (usize i = 0; i < players_.size(); ++i) {
    Operative& op = players_[i];
    op.hurtFlash = std::max(0.0f, op.hurtFlash - dt * 1.6f);
    op.hitMarker = std::max(0.0f, op.hitMarker - dt * 7.0f);
    if (op.out || complete_) continue;
    if (op.downed()) {
      if ((op.downT -= dt) <= 0.0f) {
        op.downT = 0.0f;
        if (pvp() || tuning()) {
          pvpRespawn(i);
          emit({.kind = MissionEvent::Kind::PlayerRevived, .player = static_cast<u8>(i)});
          continue;
        }
        revive(op);
        if (site_.openWorld) {
          op.hp = op.maxHp;
          op.overshield = 0.0f;
          op.note = "BACK ON YOUR FEET";
          op.noteTime = 2.5f;
        }
        emit({.kind = MissionEvent::Kind::PlayerRevived, .player = static_cast<u8>(i)});
      }
      continue;
    }
    if (op.hp > 0.0f) continue;
    if (pvp() || tuning()) {
      // Not a failure: three seconds down, then up again away from everyone.
      // In the Pit whoever landed it scores; in the Tuning the notes go.
      op.downT = 3.0f;
      op.fellAt = op.feet;
      ++op.downs;
      if (op.notes > 0) {
        op.note = std::format("{} NOTES LOST", op.notes);
        op.noteTime = 2.5f;
        op.notes = 0;
      }
      if (pvp() && op.lastAttacker >= 0 && static_cast<usize>(op.lastAttacker) < players_.size() &&
          static_cast<usize>(op.lastAttacker) != i) {
        Operative& killer = players_[static_cast<usize>(op.lastAttacker)];
        ++killer.kills;
        killer.xp += 25;
        emit({.kind = MissionEvent::Kind::HostileKilled, .text = "strider", .player = static_cast<u8>(op.lastAttacker),
              .at = op.feet});
        if (killer.kills >= mission_.scoreLimit && winner_.empty()) endMatch(killer.name);
      }
      emit({.kind = MissionEvent::Kind::PlayerDowned, .player = static_cast<u8>(i)});
      continue;
    }
    if (site_.openWorld) {
      // No harness and no failing on a planet: down, then back up at the
      // landing zone nearest where you fell (Game::worldRespawn).
      op.downT = kWorldRespawnSeconds;
      op.fellAt = nearestLandingZone(op.feet);
      ++op.downs;
      emit({.kind = MissionEvent::Kind::PlayerDowned, .player = static_cast<u8>(i)});
      continue;
    }
    if (op.harnessLeft > 0) {
      --op.harnessLeft;
      ++op.downs;
      op.downT = kDownSeconds;
      op.fellAt = op.feet;
      emit({.kind = MissionEvent::Kind::PlayerDowned, .player = static_cast<u8>(i)});
    } else {
      op.out = true;
      ++op.downs;
      emit({.kind = MissionEvent::Kind::PlayerOut, .player = static_cast<u8>(i)});
    }
  }
  // (A station has nothing to fail: everyone there may have left.)
  if (!site_.station && !failed_ && !complete_ && std::all_of(players_.begin(), players_.end(), [](const Operative& op) { return op.out; })) {
    failed_ = true;
    log::info(Category::Game, "mission \"{}\" failed after {:.1f} s", mission_.id, missionTime_);
    emit({.kind = MissionEvent::Kind::MissionFailed});
    fireComms(CommsTrigger::Failed);
  }
}

// Game::reviveAtFallPoint: back up where you fell with 60%, whatever was
// standing over you pushed off, and a magazine in the gun.
void MissionWorld::revive(Operative& op) {
  op.hp = op.maxHp * kReviveHealth;
  op.motor.reset();
  engine::Transform3D& t = world_.get<engine::Transform3D>(op.body);
  t.position = op.fellAt;
  op.feet = op.fellAt;
  for (Hostile& h : hostiles_) {
    if (!h.blocksShots()) continue;
    glm::vec3 d = h.pos - op.feet;
    d.y = 0.0f;
    const f32 dist = glm::length(d);
    if (dist > kReviveClear) continue;
    const glm::vec3 away = dist > 1e-3f ? d / dist : glm::vec3(1.0f, 0.0f, 0.0f);
    h.pos = op.feet + away * kReviveClear;
    resolveBody(colliders_, site_.floorY, h.pos, h.type->radius, h.type->height);
    h.cooldown = std::max(h.cooldown, h.type->attackRate * 0.8f);
  }
  if (Weapon* w = op.weapon(); w != nullptr && w->ammoInMag == 0) {
    const i32 take = std::min(w->magSize, w->reserveAmmo);
    w->ammoInMag += take;
    w->reserveAmmo -= take;
    w->reloading = false;
    w->reloadT = 0.0f;
  }
}

// Game::updateSite: each trigger fires once, when a player is inside its
// box; it wakes the Cybers waiting on it and rolls its scene, if any.
void MissionWorld::updateTriggers() {
  for (usize i = 0; i < site_.triggers.size(); ++i) {
    if (triggerFired_[i]) continue;
    const SiteTrigger& t = site_.triggers[i];
    const bool inside = std::any_of(players_.begin(), players_.end(), [&](const Operative& op) {
      const glm::vec3 p = op.feet;
      return !op.out && p.x >= t.min.x && p.x <= t.max.x && p.z >= t.min.z && p.z <= t.max.z &&
             p.y + movement::kHeight >= t.min.y && p.y <= t.max.y;
    });
    if (!inside) continue;
    triggerFired_[i] = true;
    emit({.kind = MissionEvent::Kind::TriggerFired, .text = t.id});
    i32 underMarsh = 0;
    for (Hostile& h : hostiles_) {
      if (h.wakeOn != t.id) continue;
      h.wakeOn.clear();
      if (h.buried) {
        // Up out of the marsh in threes, a beat between each three.
        h.stunT = kCyber.marshStagger * static_cast<f32>(underMarsh++ / 3);
        continue;
      }
      h.wake();  // gets up (CyberMoves::wakeSeconds), then hunts
    }
    startCutscene(t.id);
  }
}

bool MissionWorld::groupClear(std::string_view group) const noexcept {
  return std::none_of(hostiles_.begin(), hostiles_.end(), [&](const Hostile& h) {
    return h.alive() && (group.empty() || h.group == group);
  });
}

bool MissionWorld::anyoneInZone(const SiteObjective& o) const noexcept {
  return std::any_of(players_.begin(), players_.end(), [&](const Operative& op) {
    return op.up() && glm::length(glm::vec2(op.feet.x - o.zone.x, op.feet.z - o.zone.z)) <= o.zoneRadius;
  });
}

// Game::spawnReinforcements: from the walls of the area, never on top of
// anyone; one at a time early in the route, two once it gets serious.
void MissionWorld::spawnReinforcements(const SiteObjective& o) {
  if (o.reinforce.empty()) return;
  const i32 count = mission_.campaignIndex >= 9 ? 2 : 1;
  for (i32 k = 0; k < count; ++k) {
    const EnemyType* t = content_.enemy(o.reinforce[(lcg(lootRng_) >> 7) % o.reinforce.size()]);
    if (t == nullptr || t->structure) continue;
    glm::vec3 at(0.0f);
    for (i32 tries = 0; tries < 10; ++tries) {
      const f32 u = nextRandom();
      const u32 side = lcg(lootRng_) & 3u;
      const glm::vec3 lo = o.areaMin + glm::vec3(2.0f, 0.0f, 2.0f), hi = o.areaMax - glm::vec3(2.0f, 0.0f, 2.0f);
      at = side == 0   ? glm::vec3(lo.x + (hi.x - lo.x) * u, 0.0f, lo.z)
           : side == 1 ? glm::vec3(lo.x + (hi.x - lo.x) * u, 0.0f, hi.z)
           : side == 2 ? glm::vec3(lo.x, 0.0f, lo.z + (hi.z - lo.z) * u)
                       : glm::vec3(hi.x, 0.0f, lo.z + (hi.z - lo.z) * u);
      const bool clear = std::none_of(players_.begin(), players_.end(), [&](const Operative& op) {
        return !op.out && glm::length(glm::vec2(at.x - op.feet.x, at.z - op.feet.z)) <= kReinforceClear;
      });
      if (clear) break;
    }
    const usize index = addHostile(*t, at, o.reinforceGroup);
    hostiles_[index].arrive();  // off a landing ship, then straight for you
  }
}

// The phrase: the taps sing one after another in the order they must fall;
// break the one whose turn it is and the phrase moves on, break any other
// and every tap already broken comes back (Game::updateSite).
void MissionWorld::updateSequence(const SiteObjective& o, f32 dt) {
  if (!seqInit_) {
    seqTaps_.clear();
    seqPos_.clear();
    for (usize i = 0; i < hostiles_.size(); ++i) {
      if (hostiles_[i].group != o.clearGroup) continue;
      seqTaps_.push_back(i);
      seqPos_.push_back(hostiles_[i].pos);
    }
    seqOrder_.resize(seqTaps_.size());
    for (usize k = 0; k < seqOrder_.size(); ++k) seqOrder_[k] = static_cast<i32>(k);
    for (usize k = seqOrder_.size(); k > 1; --k) std::swap(seqOrder_[k - 1], seqOrder_[(lcg(lootRng_) >> 8) % k]);
    seqDown_.assign(seqTaps_.size(), false);
    seqStep_ = 0;
    seqSingIdx_ = 0;
    seqSingT_ = 1.5f;
    seqWrongT_ = 0.0f;
    seqLastSung_ = -1;
    seqInit_ = true;
  }
  for (usize k = 0; k < seqTaps_.size(); ++k) {
    if (seqDown_[k] || hostiles_[seqTaps_[k]].blocksShots()) continue;
    seqDown_[k] = true;
    if (seqStep_ < seqOrder_.size() && seqOrder_[seqStep_] == static_cast<i32>(k)) {
      ++seqStep_;
      seqSingIdx_ = 0;
      seqSingT_ = 1.2f;
    } else {
      // A wrong note: the shield comes back, and so does every tap.
      for (usize j = 0; j < seqTaps_.size(); ++j) {
        if (!seqDown_[j]) continue;
        Hostile& t = hostiles_[seqTaps_[j]];
        const std::string group = t.group;
        t.spawn(*t.type, seqPos_[j]);
        t.group = group;
        seqDown_[j] = false;
      }
      seqStep_ = 0;
      seqSingIdx_ = 0;
      seqSingT_ = 1.6f;
      seqWrongT_ = 3.0f;
      emit({.kind = MissionEvent::Kind::WrongNote});
      break;
    }
  }
  seqWrongT_ = std::max(0.0f, seqWrongT_ - dt);
  seqSingT_ -= dt;
  if (seqSingT_ <= 0.0f && seqStep_ < seqOrder_.size()) {
    const usize remaining = seqOrder_.size() - seqStep_;
    if (seqSingIdx_ < remaining) {
      const i32 k = seqOrder_[seqStep_ + seqSingIdx_];
      Hostile& t = hostiles_[seqTaps_[static_cast<usize>(k)]];
      t.singT = 0.7f;
      seqLastSung_ = k;
      emit({.kind = MissionEvent::Kind::TapSang, .at = t.bodyCentre(), .amount = static_cast<f32>(k)});
      ++seqSingIdx_;
      seqSingT_ = 0.9f;
    } else {
      seqSingIdx_ = 0;  // the phrase again, after a breath
      seqSingT_ = 2.2f;
    }
  }
  objectiveHint_ = seqWrongT_ > 0.0f ? std::string("WRONG NOTE - THE SHIELD IS BACK")
                                     : std::format("TAPS IN ORDER {} OF {} - WATCH WHICH ONE SINGS", seqStep_,
                                                   seqOrder_.size());
}

// Whether objective `o` is met this step (and its live line).
bool MissionWorld::objectiveMet(const SiteObjective& o, f32 dt) {
  auto awakeIn = [&](const std::string& group) {
    return static_cast<usize>(std::count_if(hostiles_.begin(), hostiles_.end(), [&](const Hostile& h) {
      return h.group == group && h.blocksShots();
    }));
  };
  bool done = false;
  if (o.needsBoss) {
    const Hostile* b = boss();
    done = !bossPending_ && b != nullptr && !b->alive();
  } else if (o.sequence) {
    updateSequence(o, dt);
    reinforceT_ -= dt;
    if (reinforceT_ <= 0.0f && awakeIn(o.reinforceGroup) < kMaxReinforcementsAwake) {
      spawnReinforcements(o);
      reinforceT_ = 7.5f;
    }
    done = seqStep_ >= seqOrder_.size();
  } else if (o.timed != SiteObjective::Timed::None) {
    // The clock runs only while someone is in the zone; reinforcements keep
    // coming either way.
    const bool uplink = o.timed == SiteObjective::Timed::Uplink;
    const bool inside = anyoneInZone(o);
    if (inside) {
      const f32 before = o.seconds - objectiveClock_;
      objectiveClock_ += dt;
      const f32 after = o.seconds - objectiveClock_;
      if (before <= 5.5f && after > 0.0f && std::ceil(before) != std::ceil(after)) {
        emit({.kind = MissionEvent::Kind::HoldTick});
      }
    }
    reinforceT_ -= dt;
    if (reinforceT_ <= 0.0f && awakeIn(o.reinforceGroup) < kMaxReinforcementsAwake) {
      spawnReinforcements(o);
      reinforceT_ = uplink ? 8.5f : 7.0f;
    }
    objectiveHint_ =
        uplink ? std::format("{} - UPLINK {}%", inside ? "STAY ON THE UPLINK" : "GET BACK ON THE UPLINK",
                             static_cast<i32>(std::lround(100.0f * std::min(1.0f, objectiveClock_ / o.seconds))))
               : std::format("{} - {} SECONDS", inside ? "HOLD THE RING" : "GET BACK IN THE RING",
                             static_cast<i32>(std::ceil(std::max(0.0f, o.seconds - objectiveClock_))));
    done = objectiveClock_ >= o.seconds;
  } else if (!o.collectGroup.empty()) {
    usize total = 0, taken = 0;
    for (const Core& c : cores_) {
      if (c.group != o.collectGroup) continue;
      ++total;
      if (c.taken) ++taken;
    }
    objectiveHint_ = std::format("CORES {} OF {}", taken, total);
    done = taken >= total;
  } else if (o.needsClear) {
    done = groupClear(o.clearGroup);
  } else if (!o.trigger.empty()) {
    done = triggerFired(o.trigger);
  }
  if (o.needsClear && o.clearGroup.ends_with("_targets")) {
    usize total = 0, down = 0;
    for (const Hostile& h : hostiles_) {
      if (h.group != o.clearGroup) continue;
      ++total;
      if (!h.blocksShots()) ++down;
    }
    objectiveHint_ = std::format("TARGETS DOWN {} OF {}", down, total);
  }
  if (o.champion) {
    for (const Hostile& h : hostiles_) {
      if (h.group != o.clearGroup || !h.blocksShots()) continue;
      objectiveHint_ = std::format("{} - {}%", h.type->name,
                                   static_cast<i32>(std::ceil(100.0f * h.hp / std::max(1.0f, h.maxHp))));
      break;
    }
  }
  return done;
}

// Each objective in turn; several can end in one step (Game::updateSite).
void MissionWorld::updateObjectives(f32 dt) {
  if (complete_ || failed_ || site_.station) return;
  while (const SiteObjective* o = objective()) {
    if (!objectiveMet(*o, dt)) break;
    if (missionTime_ > kChimeAfter) emit({.kind = MissionEvent::Kind::ObjectiveDone, .text = o->text});
    ++objectiveIndex_;
    objectiveClock_ = 0.0f;
    seqInit_ = false;
    seqLastSung_ = -1;
    reinforceT_ = 3.0f;
    objectiveHint_ = objective() != nullptr ? objective()->hint : std::string();
    dt = 0.0f;  // the next one starts now, not a step ago
  }
  if (site_.arena) {  // an arena's line: what is left
    const usize left = std::count_if(hostiles_.begin(), hostiles_.end(), [](const Hostile& h) { return h.blocksShots(); });
    const Hostile* b = boss();
    objectiveHint_ = b != nullptr && b->blocksShots() ? std::format("{} - {}%", b->type->name,
                                                                    static_cast<i32>(std::ceil(100.0f * b->hp / std::max(1.0f, b->maxHp))))
                     : std::format("{} HOSTILE{} LEFT", left, left == 1 ? "" : "S");
  }
}

// Game::spawnBossIfReady: when the waves are clear, or, on an expedition,
// the moment you walk into its arena.
void MissionWorld::spawnBossIfReady() {
  if (!bossPending_ || replica_ || complete_ || failed_) return;
  if (!site_.bossWaitsOn.empty()) {
    if (!triggerFired(site_.bossWaitsOn)) return;
  } else {
    for (usize i = 0; i < waveTotal_ && i < hostiles_.size(); ++i) {
      if (hostiles_[i].alive()) return;
    }
  }
  const EnemyType* t = content_.enemy(mission_.bossId);
  const glm::vec3 at = site_.hasBossSpawn ? site_.bossSpawn : glm::vec3(0.0f, 0.0f, -site_.arenaHalf * 0.5f);
  bossIndex_ = static_cast<i32>(addHostile(*t, at, "", "", true, mission_.bossHpMultiplier));
  bossPending_ = false;
  log::info(Category::Game, "mission \"{}\": the boss \"{}\" has come ({} hp)", mission_.id, t->name,
            hostiles_.back().maxHp);
  emit({.kind = MissionEvent::Kind::BossSpawned, .text = t->name, .at = hostiles_.back().pos});
  fireComms(CommsTrigger::BossSpawn);
}

// Game::update's end: a site is done when its objectives are (a tutorial's
// last one included), an arena when its waves are; either way the boss
// must have come and fallen.
void MissionWorld::checkComplete() {
  if (complete_ || failed_ || site_.station || site_.openWorld || pvp() || tuning() || replica_) return;
  const bool wavesClear = std::none_of(hostiles_.begin(), hostiles_.begin() + static_cast<std::ptrdiff_t>(waveTotal_),
                                       [](const Hostile& h) { return h.alive(); });
  if (wavesClear) fireComms(CommsTrigger::WavesCleared);
  const Hostile* b = boss();
  const bool bossClear = b == nullptr || !b->alive();
  const bool routeDone = site_.arena ? wavesClear : objectiveIndex_ >= site_.objectives.size();
  if (routeDone && !bossPending_ && bossClear) finish();
}

void MissionWorld::finish() {
  complete_ = true;
  objectiveHint_.clear();
  // Whatever dropped and is still on the floor comes home with everyone.
  for (Loot& l : loot_) {
    for (usize i = 0; i < players_.size(); ++i) {
      Operative& op = players_[i];
      if (op.out && op.hp <= 0.0f && op.downT <= 0.0f && op.name.empty()) continue;
      if (((l.takenMask >> i) & 1u) == 0) op.found.push_back(l.weaponId);
      l.takenMask |= 1u << i;
    }
  }
  log::info(Category::Game, "mission \"{}\" complete after {:.1f} s", mission_.id, missionTime_);
  emit({.kind = MissionEvent::Kind::MissionComplete});
  fireComms(CommsTrigger::Complete);
  startCutscene("complete");
}

// Game::updatePickups: within 1.8 m of the middle of the body. Each player
// takes their own of a weapon lying there; the first to a resupply has it.
// Nothing is collected in a cutscene.
void MissionWorld::updatePickups(f32 dt) {
  auto note = [&](Operative& op, std::string text) {
    op.note = std::move(text);
    op.noteTime = kPickupNoteSeconds;
  };
  for (Operative& op : players_) {
    op.noteTime = std::max(0.0f, op.noteTime - dt);
    if (op.noteTime <= 0.0f) op.note.clear();
  }
  for (Pickup& p : pickups_) p.bob += dt * kPickupBobRate;
  for (Supply& s : supplies_) s.bob += dt * kPickupBobRate;
  for (Loot& l : loot_) l.bob += dt * kPickupBobRate;
  if (cutscenePlaying()) return;

  for (usize i = 0; i < players_.size(); ++i) {
    Operative& op = players_[i];
    if (!op.up()) continue;
    const glm::vec3 middle = op.feet + glm::vec3(0.0f, movement::kHeight * 0.5f, 0.0f);
    for (Pickup& p : pickups_) {
      if (p.takenBy(i) || glm::length(p.drop.position - middle) > kPickupReach) continue;
      p.takenMask |= 1u << i;
      equip(op, p.weaponId);
      note(op, p.drop.note.empty() ? std::string("WEAPON RECOVERED") : p.drop.note);
      log::info(Category::Game, "{} picked up {} ({})", op.name, p.weaponId, op.note);
      emit({.kind = MissionEvent::Kind::WeaponPickedUp, .text = op.note, .weaponId = p.weaponId,
            .player = static_cast<u8>(i)});
    }
    for (Core& c : cores_) {
      if (c.taken || glm::length(c.pos - middle) > kPickupReach) continue;
      c.taken = true;
      const auto total = std::count_if(cores_.begin(), cores_.end(), [&](const Core& k) { return k.group == c.group; });
      const auto got = std::count_if(cores_.begin(), cores_.end(), [&](const Core& k) { return k.group == c.group && k.taken; });
      note(op, std::format("CORE RECOVERED - {} OF {}", got, total));
      emit({.kind = MissionEvent::Kind::CoreTaken, .text = op.note, .player = static_cast<u8>(i), .at = c.pos});
    }
    for (Loot& l : loot_) {
      if (((l.takenMask >> i) & 1u) != 0 || glm::length(l.pos - middle) > kPickupReach) continue;
      l.takenMask |= 1u << i;
      op.found.push_back(l.weaponId);
      const WeaponDef* def = content_.weapon(l.weaponId);
      note(op, std::format("NEW WEAPON - {} - IN YOUR KIT", def != nullptr ? def->name : l.weaponId));
      emit({.kind = MissionEvent::Kind::WeaponPickedUp, .text = op.note, .weaponId = l.weaponId,
            .player = static_cast<u8>(i)});
    }
    for (Supply& s : supplies_) {
      if (s.taken || glm::length(s.pos - middle) > kPickupReach) continue;
      std::string text;
      if (s.health) {
        const f32 gain = std::min(op.maxHp, op.hp + kHealthDrop) - op.hp;
        if (gain <= 0.5f) continue;  // full: leave it for someone who is not
        op.hp += gain;
        text = std::format("+{} INTEGRITY", static_cast<i32>(std::lround(gain)));
      } else {
        Weapon* w = op.weapon();
        if (w == nullptr) continue;
        const i32 cap = static_cast<i32>(static_cast<f32>(w->magSize) * kAmmoMags);
        const i32 gain = std::min(w->reserveAmmo + w->magSize, cap) - w->reserveAmmo;
        if (gain <= 0) continue;
        w->reserveAmmo += gain;
        text = std::format("+{} AMMO", gain);
      }
      s.taken = true;
      note(op, text);
      emit({.kind = MissionEvent::Kind::SupplyTaken, .text = text, .player = static_cast<u8>(i), .at = s.pos});
    }
  }
  std::erase_if(supplies_, [](const Supply& s) { return s.taken; });
}

f32 MissionWorld::pickupNoteAlpha(usize player) const noexcept {
  if (player >= players_.size()) return 0.0f;
  const Operative& op = players_[player];
  return op.note.empty() ? 0.0f : std::clamp(op.noteTime * 1.4f, 0.0f, 1.0f);
}

f32 MissionWorld::commsAlpha() const noexcept {
  constexpr f32 kFadeIn = 0.35f;
  if (commsLine_.empty()) return 0.0f;
  if (commsShown_ < kFadeIn) return commsShown_ / kFadeIn;
  if (commsShown_ < commsHold_) return 1.0f;
  return std::max(0.0f, 1.0f - (commsShown_ - commsHold_) / kCommsGap);
}

void MissionWorld::fireComms(CommsTrigger trigger) {
  const auto index = static_cast<usize>(trigger);
  if (commsFired_[index]) return;
  commsFired_[index] = true;
  for (usize i = 0; i < mission_.comms.size(); ++i) {
    const CommsBeat& beat = mission_.comms[i];
    if (beat.trigger == trigger) commsQueue_.push_back({.beat = static_cast<i32>(i), .at = commsClock_ + beat.delay});
  }
}

// Game::updateComms: one voice on the channel at a time, the clock frozen
// while a cutscene plays.
void MissionWorld::updateComms(f32 dt) {
  if (cutscenePlaying()) return;
  commsClock_ += dt;
  commsShown_ += dt;
  if (!commsLine_.empty() && commsShown_ > commsHold_ + kCommsGap) {
    commsLine_.clear();
    commsSpeaker_.clear();
    commsBeat_ = -1;
  }
  if (!commsLine_.empty()) return;
  for (usize i = 0; i < commsQueue_.size(); ++i) {
    if (commsQueue_[i].at > commsClock_) continue;
    commsBeat_ = commsQueue_[i].beat;
    const CommsBeat& beat = mission_.comms[static_cast<usize>(commsBeat_)];
    commsSpeaker_ = beat.speaker;
    commsLine_ = beat.line;
    commsShown_ = 0.0f;
    commsHold_ = std::max(kCommsMinHold, kCommsHoldPerChar * static_cast<f32>(beat.line.size()));
    commsQueue_.erase(commsQueue_.begin() + static_cast<std::ptrdiff_t>(i));
    emit({.kind = MissionEvent::Kind::CommsLine, .text = commsLine_});
    return;
  }
}

// ------------------------------------------------------------------ co-op

WorldSnapshot MissionWorld::snapshot(u32 tick, std::span<const u32> lastCommands) const {
  WorldSnapshot snap{.tick = tick,
                     .missionTime = missionTime_,
                     .objectiveIndex = static_cast<u32>(objectiveIndex_),
                     .complete = complete_,
                     .failed = failed_,
                     .cutscene = cutscene_,
                     .commsBeat = commsBeat_,
                     .commsShown = commsShown_,
                     .objectiveHint = objectiveHint_,
                     .objectiveClock = objectiveClock_,
                     .sungTap = seqLastSung_,
                     .teamScore = teamScore_,
                     .winner = winner_};
  for (usize i = 0; i < triggerFired_.size() && i < 32; ++i) {
    if (triggerFired_[i]) snap.triggersFired |= 1u << i;
  }
  for (usize i = 0; i < cores_.size() && i < 32; ++i) {
    if (cores_[i].taken) snap.coresTaken |= 1u << i;
  }
  for (const Loot& l : loot_) snap.loot.push_back({.weaponId = l.weaponId, .pos = l.pos, .takenMask = l.takenMask});
  for (usize i = 0; i < players_.size(); ++i) {
    const Operative& op = players_[i];
    WorldSnapshot::Op o{.slot = static_cast<u8>(i),
                        .name = op.name,
                        .feet = op.feet,
                        .yaw = op.yaw,
                        .pitch = op.pitch,
                        .motor = op.motor.state(),
                        .hp = op.hp,
                        .maxHp = op.maxHp,
                        .downT = op.downT,
                        .overshield = op.overshield,
                        .overshieldMax = op.overshieldMax,
                        .abilityCool = op.abilityCool,
                        .primed = op.weapon() != nullptr && op.weapon()->primed,
                        .phaseStage = op.phase.stage,
                        .phaseT = op.phase.t,
                        .phaseYaw = op.phase.yaw,
                        .phaseLeg = op.phase.leg,
                        .phasePath = op.phase.path,
                        .breachStage = op.breach.stage,
                        .breachT = op.breach.t,
                        .breachDisc = op.breach.disc,
                        .breachDiscVel = op.breach.discVel,
                        .breachCaught = op.breach.caught,
                        .aegisStage = op.aegis.stage,
                        .aegisT = op.aegis.t,
                        .harnessLeft = op.harnessLeft,
                        .out = op.out,
                        .active = op.active,
                        .shots = op.shots,
                        .found = op.found,
                        .kills = op.kills,
                        .xp = op.xp,
                        .note = op.note,
                        .noteTime = op.noteTime,
                        .lastCommand = i < lastCommands.size() ? lastCommands[i] : 0,
                        .notes = op.notes,
                        .team = op.team};
    for (usize g = 0; g < 2; ++g) {
      if (!op.filled[g] || op.guns[g].def == nullptr) continue;
      const Weapon& w = op.guns[g];
      o.guns[g] = {.weaponId = w.def->id, .mag = w.ammoInMag, .reserve = w.reserveAmmo, .reloading = w.reloading,
                   .reloadT = w.reloadT, .cooldown = w.cooldown};
    }
    for (usize p = 0; p < pickups_.size() && p < 32; ++p) {
      if (pickups_[p].takenBy(i)) o.pickupMask |= 1u << p;
    }
    snap.operatives.push_back(std::move(o));
  }
  for (const Hostile& h : hostiles_) {
    snap.hostiles.push_back({.enemyId = h.type != nullptr ? h.type->id : std::string(),
                             .pos = h.pos,
                             .yaw = h.yaw,
                             .hp = h.hp,
                             .maxHp = h.maxHp,
                             .deathT = h.deathT,
                             .bob = h.bob,
                             .singT = h.singT,
                             .cooldown = h.cooldown,
                             .aimRaise = h.aimRaise,
                             .sinceAttack = h.sinceAttack,
                             .crouch = h.crouch,
                             .lean = h.lean,
                             .lungeT = h.lungeT,
                             .aimPoint = h.aimPoint,
                             .lungeDir = h.lungeDir,
                             .climbing = h.climbing,
                             .swingT = h.swingT,
                             .diveT = h.diveT,
                             .lift = h.lift,
                             .slamT = h.slamT,
                             .sinceSlam = h.sinceSlam,
                             .wakeT = h.wakeT,
                             .arriveT = h.arriveT,
                             .riseT = h.riseT,
                             .trackPoint = h.trackPoint,
                             .buried = h.buried,
                             .state = h.state,
                             .asleep = h.asleep(),
                             .boss = h.isBoss});
  }
  for (const Supply& s : supplies_) snap.supplies.push_back({.pos = s.pos, .health = s.health});
  for (const Projectile& p : projectiles_) snap.projectiles.push_back(p.pos);
  return snap;
}

void MissionWorld::applySnapshot(const WorldSnapshot& snap, usize local) {
  missionTime_ = snap.missionTime;
  // Players: make room for anyone who joined, then take everything but the
  // local body (which is predicted) from the server.
  while (players_.size() < snap.operatives.size()) {
    // A remote player in a replica is not a body: just a position to draw.
    Operative op;
    op.body = world_.create();
    world_.add<engine::Transform3D>(op.body, engine::Transform3D{.position = site_.playerSpawn});
    players_.push_back(std::move(op));
  }
  for (const WorldSnapshot::Op& o : snap.operatives) {
    if (o.slot >= players_.size()) continue;
    Operative& op = players_[o.slot];
    const usize i = o.slot;
    const auto who = static_cast<u8>(i);
    if (o.shots > op.shots) {
      const glm::vec3 eye = i == local ? op.eye() : o.feet + glm::vec3(0.0f, o.motor.eyeHeight, 0.0f);
      emit({.kind = MissionEvent::Kind::Shot, .weaponId = o.guns[static_cast<usize>(std::max(0, o.active)) % 2].weaponId,
            .player = who, .at = eye});
    }
    if (o.hp < op.hp - 0.01f && i == local) {
      op.hurtFlash = 1.0f;
      emit({.kind = MissionEvent::Kind::PlayerHurt, .player = who, .amount = op.hp - o.hp});
    }
    if (o.downT > 0.0f && !op.downed()) emit({.kind = MissionEvent::Kind::PlayerDowned, .player = who});
    if (o.downT <= 0.0f && op.downed() && !o.out) emit({.kind = MissionEvent::Kind::PlayerRevived, .player = who});
    if (o.out && !op.out) emit({.kind = MissionEvent::Kind::PlayerOut, .player = who});
    if (!o.note.empty() && o.note != op.note) {
      emit({.kind = MissionEvent::Kind::SupplyTaken, .text = o.note, .player = who});
    }
    if (o.abilityCool > op.abilityCool + 0.5f) {
      emit({.kind = MissionEvent::Kind::AbilityUsed, .text = o.note, .player = who, .at = o.feet});
    }
    if (op.overshield > 0.0f && o.overshield <= 0.0f) emit({.kind = MissionEvent::Kind::ShieldBroken, .player = who});
    if (o.kills > op.kills && i == local) op.hitMarker = 1.0f;
    op.name = o.name;
    op.hp = o.hp;
    op.maxHp = o.maxHp;
    op.downT = o.downT;
    op.overshield = o.overshield;
    op.overshieldMax = o.overshieldMax;
    op.abilityCool = o.abilityCool;
    op.phase.stage = o.phaseStage;
    op.phase.t = o.phaseT;
    op.phase.yaw = o.phaseYaw;
    op.phase.leg = o.phaseLeg;
    op.phase.path = o.phasePath;
    op.breach.stage = o.breachStage;
    op.breach.t = o.breachT;
    op.breach.disc = o.breachDisc;
    op.breach.discVel = o.breachDiscVel;
    op.breach.caught = o.breachCaught;
    op.aegis.stage = o.aegisStage;
    op.aegis.t = o.aegisT;
    op.found = o.found;
    op.harnessLeft = o.harnessLeft;
    op.out = o.out;
    op.shots = o.shots;
    op.kills = o.kills;
    op.xp = o.xp;
    op.note = o.note;
    op.noteTime = o.noteTime;
    op.active = o.active;
    op.notes = o.notes;
    op.team = o.team;
    for (usize g = 0; g < 2; ++g) {
      const WorldSnapshot::Gun& gun = o.guns[g];
      const WeaponDef* def = gun.weaponId.empty() ? nullptr : content_.weapon(gun.weaponId);
      op.filled[g] = def != nullptr;
      if (def == nullptr) continue;
      if (op.guns[g].def != def) op.guns[g] = Weapon::from(*def);
      op.guns[g].ammoInMag = gun.mag;
      op.guns[g].reserveAmmo = gun.reserve;
      op.guns[g].reloading = gun.reloading;
      op.guns[g].reloadT = gun.reloadT;
      op.guns[g].cooldown = gun.cooldown;
      op.guns[g].primed = o.primed && static_cast<i32>(g) == o.active;
    }
    for (usize p = 0; p < pickups_.size() && p < 32; ++p) {
      const bool taken = (o.pickupMask >> p) & 1u;
      if (taken && !pickups_[p].takenBy(i) && i == local) {
        emit({.kind = MissionEvent::Kind::WeaponPickedUp, .text = o.note, .weaponId = pickups_[p].weaponId,
              .player = who});
      }
      if (taken) pickups_[p].takenMask |= 1u << i;
    }
    if (i != local) {
      if (opTargets_.size() <= i) opTargets_.resize(i + 1, o.feet);
      opTargets_[i] = o.feet;  // stepReplica glides it there
      op.yaw = o.yaw;
      op.pitch = o.pitch;
      op.motor.setState(o.motor);
    }
  }

  // The site: triggers, objectives, the end.
  for (usize i = 0; i < triggerFired_.size() && i < 32; ++i) {
    const bool fired = (snap.triggersFired >> i) & 1u;
    if (fired && !triggerFired_[i]) emit({.kind = MissionEvent::Kind::TriggerFired, .text = site_.triggers[i].id});
    triggerFired_[i] = triggerFired_[i] || fired;
  }
  while (objectiveIndex_ < snap.objectiveIndex) {
    if (const SiteObjective* o = objective(); o != nullptr && snap.missionTime > kChimeAfter) {
      emit({.kind = MissionEvent::Kind::ObjectiveDone, .text = o->text});
    }
    ++objectiveIndex_;
  }
  objectiveHint_ = snap.objectiveHint;
  objectiveClock_ = snap.objectiveClock;
  seqLastSung_ = snap.sungTap;
  teamScore_ = snap.teamScore;
  if (!snap.winner.empty() && winner_.empty()) {
    winner_ = snap.winner;
    complete_ = true;
    emit({.kind = MissionEvent::Kind::MissionComplete, .text = winner_});
  }
  for (usize i = 0; i < cores_.size() && i < 32; ++i) {
    const bool taken = (snap.coresTaken >> i) & 1u;
    if (taken && !cores_[i].taken) emit({.kind = MissionEvent::Kind::CoreTaken, .at = cores_[i].pos});
    cores_[i].taken = taken;
  }
  while (loot_.size() < snap.loot.size()) {
    const WorldSnapshot::Loot& l = snap.loot[loot_.size()];
    emit({.kind = MissionEvent::Kind::LootDropped, .weaponId = l.weaponId, .at = l.pos});
    loot_.push_back({.weaponId = l.weaponId, .pos = l.pos});
  }
  for (usize i = 0; i < snap.loot.size(); ++i) loot_[i].takenMask = snap.loot[i].takenMask;
  if (snap.complete && !complete_) emit({.kind = MissionEvent::Kind::MissionComplete});
  if (snap.failed && !failed_) emit({.kind = MissionEvent::Kind::MissionFailed});
  complete_ = snap.complete;
  failed_ = snap.failed;
  if (snap.cutscene != cutscene_) {
    if (!snap.cutscene.empty()) emit({.kind = MissionEvent::Kind::PlayCutscene, .text = snap.cutscene});
    cutscene_ = snap.cutscene;
    cutsceneLeft_ = 0.0f;  // the server says when it ends
  }

  // The Cybers, as the server has them.
  hostiles_.resize(std::max(hostiles_.size(), snap.hostiles.size()));
  for (usize i = 0; i < snap.hostiles.size(); ++i) {
    const WorldSnapshot::Foe& f = snap.hostiles[i];
    Hostile& h = hostiles_[i];
    if (h.type == nullptr || h.type->id != f.enemyId) {
      // Arrived mid-mission (a reinforcement, the boss): as the server made it.
      const EnemyType* type = content_.enemy(f.enemyId);
      if (type == nullptr) continue;
      h.spawn(*type, f.pos, f.boss);
      if (f.boss) {
        bossIndex_ = static_cast<i32>(i);
        bossPending_ = false;
        emit({.kind = MissionEvent::Kind::BossSpawned, .text = type->name, .at = f.pos});
      }
    }
    h.maxHp = f.maxHp;
    if (f.singT > h.singT + 0.3f) emit({.kind = MissionEvent::Kind::TapSang, .at = f.pos});
    h.singT = f.singT;
    if (f.hp < h.hp - 0.01f && f.state != HostileState::Gone) {
      h.hitFlash = 1.0f;
      // Whose round it was is not in the snapshot: every hit is heard.
      emit({.kind = MissionEvent::Kind::HostileHurt, .player = static_cast<u8>(local), .at = h.bodyCentre(),
            .amount = h.hp - f.hp});
    }
    if (h.state == HostileState::Gone && f.state != HostileState::Gone) {
      h.pos = f.pos;  // a slot used again (an open world): appears there, no glide
    }
    if (f.state == HostileState::Dying && h.state != HostileState::Dying && h.state != HostileState::Gone) {
      emit({.kind = MissionEvent::Kind::HostileKilled, .text = h.type->id, .at = f.pos});
    }
    if (foeTargets_.size() <= i) foeTargets_.resize(i + 1, f.pos);
    foeTargets_[i] = f.pos;  // stepReplica glides it there
    h.yaw = f.yaw;
    h.hp = f.hp;
    h.deathT = f.deathT;
    h.bob = f.bob;
    h.state = f.state;
    h.stunT = f.asleep ? Hostile::kAsleep : 0.0f;
    h.cooldown = f.cooldown;
    h.aimRaise = f.aimRaise;
    h.sinceAttack = f.sinceAttack;
    h.crouch = f.crouch;
    h.lean = f.lean;
    h.lungeT = f.lungeT;
    h.aimPoint = f.aimPoint;
    h.lungeDir = f.lungeDir;
    h.climbing = f.climbing;
    h.swingT = f.swingT;
    h.diveT = f.diveT;
    h.lift = f.lift;
    h.slamT = f.slamT;
    h.sinceSlam = f.sinceSlam;
    h.wakeT = f.wakeT;
    h.arriveT = f.arriveT;
    h.riseT = f.riseT;
    h.trackPoint = f.trackPoint;
    h.buried = f.buried;
  }
  supplies_.clear();
  for (const WorldSnapshot::Supply& s : snap.supplies) supplies_.push_back({.pos = s.pos, .health = s.health});
  projectiles_.clear();
  for (const glm::vec3& p : snap.projectiles) projectiles_.push_back({.pos = p});

  // The radio.
  if (snap.commsBeat != commsBeat_) {
    commsBeat_ = snap.commsBeat;
    if (commsBeat_ >= 0 && static_cast<usize>(commsBeat_) < mission_.comms.size()) {
      const CommsBeat& beat = mission_.comms[static_cast<usize>(commsBeat_)];
      commsSpeaker_ = beat.speaker;
      commsLine_ = beat.line;
      commsHold_ = std::max(kCommsMinHold, kCommsHoldPerChar * static_cast<f32>(beat.line.size()));
      emit({.kind = MissionEvent::Kind::CommsLine, .text = commsLine_});
    } else {
      commsSpeaker_.clear();
      commsLine_.clear();
    }
  }
  commsShown_ = snap.commsShown;
}

}  // namespace playground::game::erebus

namespace playground::game::erebus {

// ------------------------------------------------------------ open worlds

std::string MissionWorld::regionAt(glm::vec3 feet) const {
  std::string here;
  f32 best = 1e9f;
  for (const SiteRegion& g : site_.regions) {
    const f32 d = glm::length(glm::vec2(feet.x - g.centre.x, feet.z - g.centre.z));
    if (d < g.radius * 1.05f && d < best) {
      best = d;
      here = g.name;
    }
  }
  return here.empty() ? mission_.name : here;
}

glm::vec3 MissionWorld::nearestLandingZone(glm::vec3 feet) const {
  glm::vec3 best = site_.landingZones.empty() ? site_.playerSpawn : site_.landingZones.front();
  for (const glm::vec3& lz : site_.landingZones) {
    if (glm::length(lz - feet) < glm::length(best - feet)) best = lz;
  }
  best.y = site_.floorY;
  return best;
}

// A group of the planet's Cybers somewhere between minDist and maxDist from
// `near`, standing together, asleep until somebody comes close
// (Game::spawnWorldGroup). A slot of one long gone is used again, so the
// list (and the co-op snapshot) stays the size of what is about.
void MissionWorld::spawnWorldGroup(glm::vec3 near, f32 minDist, f32 maxDist) {
  if (mission_.waves.empty()) return;
  const WaveSpawn& w = mission_.waves[(lcg(lootRng_) >> 8) % mission_.waves.size()];
  const EnemyType* t = content_.enemy(w.enemyId);
  if (t == nullptr) return;
  glm::vec3 at = near;
  for (i32 tries = 0; tries < 8; ++tries) {
    const f32 a = nextRandom() * 6.2832f;
    const f32 d = minDist + (maxDist - minDist) * nextRandom();
    at = near + glm::vec3(std::cos(a) * d, 0.0f, std::sin(a) * d);
    const f32 lim = site_.arenaHalf - 8.0f;
    at.x = std::clamp(at.x, -lim, lim);
    at.z = std::clamp(at.z, -lim, lim);
    bool tooClose = false;
    for (const Operative& op : players_) tooClose |= glm::length(at - op.feet) < 28.0f;
    if (!tooClose || minDist <= 0.0f) break;
  }
  const i32 count = 1 + static_cast<i32>((lcg(lootRng_) >> 8) % static_cast<u32>(std::max(1, w.count)));
  for (i32 i = 0; i < count; ++i) {
    const glm::vec3 p = at + glm::vec3(std::cos(static_cast<f32>(i) * 2.1f) * 2.5f, 0.0f,
                                       std::sin(static_cast<f32>(i) * 2.1f) * 2.5f);
    usize slot = hostiles_.size();
    for (usize k = 0; k < hostiles_.size(); ++k) {
      if (!hostiles_[k].alive() && static_cast<i32>(k) != bossIndex_) {
        slot = k;
        break;
      }
    }
    if (slot == hostiles_.size()) {
      addHostile(*t, p, "");
    } else {
      Hostile h;
      h.spawn(*t, p);
      h.pos.y = site_.floorY;
      resolveBody(colliders_, site_.floorY, h.pos, t->radius, t->height);
      hostiles_[slot] = std::move(h);
    }
  }
}

// Game::updateWorld: the region you are in is named as you walk into it;
// Cybers nobody is near any more go, and new ones turn up near somebody,
// out of arm's reach, every five to ten seconds.
void MissionWorld::updateOpenWorld(f32 dt) {
  for (Operative& op : players_) {
    const std::string here = regionAt(op.feet);
    if (here == op.region) continue;
    op.region = here;  // (on landing too: where you came down)
    op.note = here;
    op.noteTime = 3.0f;
  }
  if (replica_) return;  // the host decides what is about
  for (Hostile& h : hostiles_) {
    if (!h.blocksShots() || h.state != HostileState::Idle) continue;
    f32 nearest = 1e9f;
    for (const Operative& op : players_) nearest = std::min(nearest, glm::length(h.pos - op.feet));
    if (nearest > kWorldForgetDistance) h.state = HostileState::Gone;
  }
  worldSpawnT_ -= dt;
  if (worldSpawnT_ > 0.0f) return;
  worldSpawnT_ = 5.0f + static_cast<f32>((lcg(lootRng_) >> 8) % 6u);
  i32 up = 0;
  for (const Hostile& h : hostiles_) up += h.blocksShots() ? 1 : 0;
  if (up >= std::min(mission_.worldAlive, kWorldMaxAlive) || players_.empty()) return;
  const usize who = (lcg(lootRng_) >> 8) % players_.size();
  if (players_[who].out) return;
  spawnWorldGroup(players_[who].feet, 40.0f, 75.0f);
}

}  // namespace playground::game::erebus

namespace playground::game::erebus {

// ------------------------------------------------------------ the Pit

// Game::fireAtNet: the one ray against every other Strider (an upright
// body 0.45 m round, 1.8 m tall; above 1.45 m is the head), stopped by the
// first wall. A shotgun's pellets are one ray whose damage falls off.
void MissionWorld::pvpShot(usize shooter, glm::vec3 eye, glm::vec3 dir, const Weapon& w) {
  f32 wall = w.range;
  for (const Collider& c : colliders_) {
    f32 t0 = 0.0f, t1 = wall;
    bool miss = false;
    for (glm::length_t a = 0; a < 3 && !miss; ++a) {
      if (std::abs(dir[a]) < 1e-6f) {
        miss = eye[a] < c.min[a] || eye[a] > c.max[a];
        continue;
      }
      f32 n = (c.min[a] - eye[a]) / dir[a], f = (c.max[a] - eye[a]) / dir[a];
      if (n > f) std::swap(n, f);
      t0 = std::max(t0, n);
      t1 = std::min(t1, f);
      miss = t0 > t1;
    }
    if (!miss && t0 > 0.0f) wall = std::min(wall, t0);
  }
  i32 best = -1;
  f32 bestT = wall;
  bool bestHead = false;
  for (usize j = 0; j < players_.size(); ++j) {
    const Operative& o = players_[j];
    if (j == shooter || !o.up() || o.name.empty()) continue;
    const glm::vec2 d{dir.x, dir.z}, p{o.feet.x - eye.x, o.feet.z - eye.z};
    const f32 dd = glm::dot(d, d);
    if (dd < 1e-8f) continue;
    const f32 t = glm::dot(p, d) / dd;
    if (t <= 0.0f || t >= bestT) continue;
    const glm::vec3 at = eye + dir * t;
    if (glm::length(glm::vec2(at.x - o.feet.x, at.z - o.feet.z)) > 0.45f) continue;
    if (at.y < o.feet.y || at.y > o.feet.y + 1.8f) continue;
    best = static_cast<i32>(j);
    bestT = t;
    bestHead = at.y > o.feet.y + 1.45f;
  }
  emit({.kind = MissionEvent::Kind::Impact, .at = eye + dir * bestT, .amount = best >= 0 ? 1.0f : 0.0f});
  if (best < 0) return;
  f32 dmg = w.damage;
  if (w.pellets > 1) dmg *= static_cast<f32>(w.pellets) * std::clamp(9.0f / std::max(bestT, 1.0f), 0.15f, 1.0f);
  if (bestHead || w.primed) dmg *= w.headshotMultiplier;
  Operative& target = players_[static_cast<usize>(best)];
  target.lastAttacker = static_cast<i32>(shooter);
  players_[shooter].hitMarker = 1.0f;
  if (bestHead) ++players_[shooter].headshots;
  emit({.kind = MissionEvent::Kind::HostileHurt, .text = bestHead ? "head" : "", .player = static_cast<u8>(shooter),
        .at = eye + dir * bestT, .amount = dmg});
  hurtPlayer(static_cast<usize>(best), dmg, eye);
}

// Up again, as far from everyone else as eight tries can find
// (Game::pvpRespawn), full, with a full magazine.
void MissionWorld::pvpRespawn(usize player) {
  Operative& op = players_[player];
  const f32 ring = std::max(8.0f, mission_.arenaSize * 0.32f);
  glm::vec3 best = op.feet;
  f32 bestScore = -1.0f;
  for (int k = 0; k < 8; ++k) {
    const f32 a = nextRandom() * 6.2831853f;
    const f32 r = ring * (0.45f + 0.55f * nextRandom());
    glm::vec3 p{std::cos(a) * r, site_.floorY, std::sin(a) * r};
    resolveBody(colliders_, site_.floorY, p, movement::kRadius, movement::kHeight);
    f32 nearest = 1e9f;
    for (usize j = 0; j < players_.size(); ++j) {
      if (j != player && !players_[j].name.empty()) nearest = std::min(nearest, glm::length(players_[j].feet - p));
    }
    if (nearest > bestScore) {
      bestScore = nearest;
      best = p;
    }
  }
  op.hp = op.maxHp;
  op.overshield = 0.0f;
  op.lastAttacker = -1;
  op.downT = 0.0f;
  teleport(best, player);
  if (Weapon* w = op.weapon()) {
    w->ammoInMag = w->magSize;
    w->reloading = false;
  }
}

void MissionWorld::endMatch(std::string winner) {
  if (complete_) return;
  winner_ = std::move(winner);
  complete_ = true;
  objectiveHint_.clear();
  log::info(Category::Game, "{} \"{}\" won by {}", pvp() ? "match" : "tuning", mission_.id, winner_);
  emit({.kind = MissionEvent::Kind::MissionComplete, .text = winner_});
  fireComms(CommsTrigger::Complete);
}

// ------------------------------------------------------------ the Tuning

glm::vec3 MissionWorld::ringSpawn(f32 fraction) {
  const f32 a = nextRandom() * 6.2831853f;
  const f32 r = site_.arenaHalf * 2.0f * fraction * (0.8f + 0.4f * nextRandom());
  return {std::cos(a) * r, site_.floorY, std::sin(a) * r};
}

void MissionWorld::sendScreamers(i32 count) {
  const EnemyType* t = content_.enemy("warden");
  if (t == nullptr) t = content_.enemy("marauder");
  if (t == nullptr || replica_) return;
  for (i32 k = 0; k < count && k < 8; ++k) {
    const usize i = addHostile(*t, ringSpawn(0.42f), "", "", false, 1.2f);
    hostiles_[i].singT = 30.0f;  // they sing: the glow says these were sent
  }
  for (Operative& op : players_) {
    op.note = std::format("{} SCREAMER{} INCOMING", count, count > 1 ? "S" : "");
    op.noteTime = 3.5f;
  }
}

void MissionWorld::updateTuning(f32 dt) {
  if (replica_) return;  // the server banks
  // The tap: walk into the middle with notes and they are banked.
  for (Operative& op : players_) {
    if (op.notes <= 0 || !op.up()) continue;
    if (op.feet.x * op.feet.x + op.feet.z * op.feet.z > 3.2f * 3.2f) continue;
    emit({.kind = MissionEvent::Kind::TapSang, .at = {0.0f, site_.floorY + 1.5f, 0.0f},
          .amount = static_cast<f32>(op.notes % 6)});
    op.note = std::format("BANKED {} NOTE{}", op.notes, op.notes > 1 ? "S" : "");
    op.noteTime = 2.5f;
    bankedPending_ += op.notes;
    teamScore_[op.team & 1u] += op.notes;  // a server overwrites this with both sides' sum
    op.notes = 0;
  }
  // Alone (no server adding sides up), the limit ends it here.
  if (teamScore_[0] >= mission_.scoreLimit && winner_.empty()) endMatch("YOUR SIDE");
  // The arena stays stocked: the waves' worth of Cybers, one at a time.
  if (mission_.waves.empty() || (refillT_ -= dt) > 0.0f) return;
  refillT_ = 2.5f;
  i32 up = 0;
  for (const Hostile& h : hostiles_) up += h.blocksShots() ? 1 : 0;
  if (up >= static_cast<i32>(waveTotal_)) return;
  const WaveSpawn& w = mission_.waves[(lcg(lootRng_) >> 8) % mission_.waves.size()];
  if (const EnemyType* t = content_.enemy(w.enemyId)) addHostile(*t, ringSpawn(0.38f), "");
}

}  // namespace playground::game::erebus

namespace playground::game::erebus {

// ------------------------------------------------------- lag compensation

void MissionWorld::setRewind(usize player, u32 ticksBack) {
  if (rewind_.size() < players_.size()) rewind_.resize(players_.size(), 0);
  if (player < rewind_.size()) rewind_[player] = std::min(ticksBack, historyLimit_);
}

std::vector<glm::vec3> MissionWorld::rewindHostiles(u32 ticksBack) {
  std::vector<glm::vec3> now(hostiles_.size());
  for (usize h = 0; h < hostiles_.size(); ++h) now[h] = hostiles_[h].pos;
  rewoundLift_.resize(hostiles_.size());
  for (usize h = 0; h < hostiles_.size(); ++h) rewoundLift_[h] = hostiles_[h].lift;
  if (history_.empty()) return now;
  const usize back = std::min<usize>(ticksBack, history_.size());
  const std::vector<glm::vec3>& then = history_[history_.size() - back];
  for (usize h = 0; h < hostiles_.size() && h < then.size(); ++h) {
    // A Cyber that was not there yet, or has died since, is not moved.
    if (!hostiles_[h].blocksShots()) continue;
    hostiles_[h].pos = then[h];  // its height then is in `then`
    hostiles_[h].lift = 0.0f;
  }
  return now;
}

void MissionWorld::restoreHostiles(const std::vector<glm::vec3>& now) {
  for (usize h = 0; h < hostiles_.size() && h < now.size(); ++h) {
    hostiles_[h].pos = now[h];
    if (h < rewoundLift_.size()) hostiles_[h].lift = rewoundLift_[h];
  }
}

}  // namespace playground::game::erebus
