// =============================================================================
//  erebus/MissionWorld.cpp — a mission on a site, running (erebus/MissionWorld.h).
// =============================================================================

#include "playground/game/erebus/MissionWorld.h"

#include "playground/core/Log.h"
#include "playground/engine/Components.h"
#include "playground/game/erebus/Profile.h"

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
constexpr f32 kDownSeconds = 2.6f;      // on the ground before the harness stands you up
constexpr f32 kReviveHealth = 0.6f;     // of the maximum
constexpr f32 kReviveClear = 4.5f;      // metres: Cybers standing over you are pushed this far off
constexpr f32 kCutsceneSlack = 0.5f;    // the world waits this long past a scene's last shot
constexpr f32 kAmmoMags = 8.0f;         // an ammo drop tops the reserve up to this many magazines
constexpr f32 kHealthDrop = 25.0f;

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
  return out;
}

glm::vec3 Operative::aim() const noexcept {
  const f32 c = std::cos(pitch);
  return {std::cos(yaw) * c, std::sin(pitch), std::sin(yaw) * c};
}

// ------------------------------------------------------------------ building

Result<std::unique_ptr<MissionWorld>> MissionWorld::create(const MissionDef& mission, const ContentLibrary& content,
                                                           JobSystem* jobs, std::span<const Loadout> players) {
  std::optional<Site> site = buildSite(mission.layout);
  if (!site) {
    return fail(Errc::Unsupported, "mission \"{}\": no site called \"{}\" (only \"home\" and the station \"kourou\" are ported so far)",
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
    Hostile h;
    h.spawn(*type, sh.position);
    h.pos.y = site_.floorY;
    resolveBody(colliders_, site_.floorY, h.pos, type->radius, type->height);
    h.wakeOn = sh.wakeOn;
    if (!h.wakeOn.empty()) h.stunT = Hostile::kAsleep;
    hostiles_.push_back(std::move(h));
  }

  log::info(Category::Game,
            "mission \"{}\" ({}): site \"{}\", {} parts, {} static bodies, {} triggers, {} objectives, {} pickups, "
            "{} hostiles, {} comms lines, {} cutscene shots, {} player(s)",
            mission_.id, mission_.name, mission_.layout, site_.parts.size(), staticBodyCount(), site_.triggers.size(),
            site_.objectives.size(), pickups_.size(), hostiles_.size(), mission_.comms.size(),
            mission_.scenes.size(), players_.size());
  return {};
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
  op.guns[slot] = Weapon::from(*def);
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
  updateHealth(dt);
  updateTriggers();
  updateObjectives();
  updatePickups(dt);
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
    const bool still = cutscenePlaying() || !op.up() || complete_ || failed_;
    const glm::vec3 v = op.motor.update(dt, still ? MotorInput{} : cmd.move, cmd.yaw, op.feet, colliders_);
    cc.moveVelocity = {v.x, 0.0f, v.z};
    cc.verticalVelocity = v.y;
  }
  physicsSystem_->step(world_, dt);
  readPlayers();
  for (usize i = 0; i < players_.size(); ++i) {
    if (i < commands.size() && commands[i].idle) continue;
    Operative& op = players_[i];
    const engine::CharacterController& cc = world_.get<engine::CharacterController>(op.body);
    op.motor.land(cc.ground == physics::GroundState::OnGround, cc.velocity);
  }
}

void MissionWorld::predictLocal(f32 dt, usize local, const PlayerCommand& command) {
  if (!(dt > 0.0f) || local >= players_.size()) return;
  Operative& op = players_[local];
  op.yaw = command.yaw;
  op.pitch = std::clamp(command.pitch, -1.5f, 1.5f);
  const bool still = cutscenePlaying() || !op.up() || complete_ || failed_;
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
    if (cmd.idle) continue;  // nothing pressed, nothing let go
    const bool canAct = op.up() && !cutscenePlaying();
    const bool reloadPressed = cmd.reload && !op.reloadWas;
    op.reloadWas = cmd.reload;
    const bool firePressed = cmd.fire && !op.fireWas;
    op.fireWas = cmd.fire;
    if (!canAct) continue;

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
      if (w->launch()) projectiles_.push_back(w->launchRound(eye, dir, static_cast<u8>(i)));
      continue;
    }
    w->fire(eye, dir, colliders_, hostiles_, shotBuffer_);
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
      damageHostile(static_cast<usize>(hit.hostileIndex), hit.damage, false, at, p.owner);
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
    by->xp += static_cast<i32>(std::lround(h.type->xp));
  }
  emit({.kind = MissionEvent::Kind::HostileKilled, .text = h.type->id, .player = static_cast<u8>(byPlayer),
        .at = h.pos});
  // A fixed rotation, not a roll: every third kill drops health, the rest
  // ammo, so a mission's resupply is a known quantity (Game::dropPickup).
  supplies_.push_back({.pos = {h.pos.x, site_.floorY + 0.55f, h.pos.z}, .health = killCount_ % 3 == 2});
  ++killCount_;
}

// Each Cyber goes for the nearest player who is up; what it lands is that
// player's to take, less their armour. Nothing lands in a cutscene.
void MissionWorld::updateHostiles(f32 dt) {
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
    const bool attacked = h.update(dt, aimAt, colliders_, site_.floorY);
    if (!attacked || target >= players_.size()) continue;
    emit({.kind = MissionEvent::Kind::HostileAttack, .text = h.type->ranged ? "ranged" : "melee", .at = h.bodyCentre()});
    if (cutscenePlaying() || complete_ || failed_) continue;
    Operative& op = players_[target];
    const f32 dmg = h.type->damage * (1.0f - op.damageReduction);
    op.hp = std::max(0.0f, op.hp - dmg);
    op.hurtFlash = 1.0f;
    emit({.kind = MissionEvent::Kind::PlayerHurt, .player = static_cast<u8>(target), .at = h.pos, .amount = dmg});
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
        revive(op);
        emit({.kind = MissionEvent::Kind::PlayerRevived, .player = static_cast<u8>(i)});
      }
      continue;
    }
    if (op.hp > 0.0f) continue;
    if (op.harnessLeft > 0) {
      --op.harnessLeft;
      op.downT = kDownSeconds;
      op.fellAt = op.feet;
      emit({.kind = MissionEvent::Kind::PlayerDowned, .player = static_cast<u8>(i)});
    } else {
      op.out = true;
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
    for (Hostile& h : hostiles_) {
      if (h.wakeOn != t.id) continue;
      h.wakeOn.clear();
      h.stunT = 0.0f;
    }
    startCutscene(t.id);
  }
}

// The current objective ends when its trigger has fired, or, for one that
// needs the place clear, when every Cyber is gone.
void MissionWorld::updateObjectives() {
  if (complete_ || failed_ || site_.station) return;
  while (const SiteObjective* o = objective()) {
    const bool done = o->needsClear ? hostilesLeft() == 0 : (!o->trigger.empty() && triggerFired(o->trigger));
    if (!done) break;
    if (missionTime_ > kChimeAfter) emit({.kind = MissionEvent::Kind::ObjectiveDone, .text = o->text});
    ++objectiveIndex_;
  }
  // A tutorial on a site is over when its last objective is.
  if (objectiveIndex_ >= site_.objectives.size()) {
    complete_ = true;
    log::info(Category::Game, "mission \"{}\" complete after {:.1f} s", mission_.id, missionTime_);
    emit({.kind = MissionEvent::Kind::MissionComplete});
    fireComms(CommsTrigger::Complete);
    startCutscene("complete");
  }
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
                     .commsShown = commsShown_};
  for (usize i = 0; i < triggerFired_.size() && i < 32; ++i) {
    if (triggerFired_[i]) snap.triggersFired |= 1u << i;
  }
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
                        .harnessLeft = op.harnessLeft,
                        .out = op.out,
                        .active = op.active,
                        .shots = op.shots,
                        .kills = op.kills,
                        .xp = op.xp,
                        .note = op.note,
                        .noteTime = op.noteTime,
                        .lastCommand = i < lastCommands.size() ? lastCommands[i] : 0};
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
    snap.hostiles.push_back({.pos = h.pos, .yaw = h.yaw, .hp = h.hp, .deathT = h.deathT, .bob = h.bob,
                             .state = h.state, .asleep = h.asleep()});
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
    if (o.kills > op.kills && i == local) op.hitMarker = 1.0f;
    op.name = o.name;
    op.hp = o.hp;
    op.maxHp = o.maxHp;
    op.downT = o.downT;
    op.harnessLeft = o.harnessLeft;
    op.out = o.out;
    op.shots = o.shots;
    op.kills = o.kills;
    op.xp = o.xp;
    op.note = o.note;
    op.noteTime = o.noteTime;
    op.active = o.active;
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
    if (h.type == nullptr && i < site_.hostiles.size()) h.type = content_.enemy(site_.hostiles[i].enemyId);
    if (h.type == nullptr) continue;
    if (f.hp < h.hp - 0.01f) {
      h.hitFlash = 1.0f;
      // Whose round it was is not in the snapshot: every hit is heard.
      emit({.kind = MissionEvent::Kind::HostileHurt, .player = static_cast<u8>(local), .at = h.bodyCentre(),
            .amount = h.hp - f.hp});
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
