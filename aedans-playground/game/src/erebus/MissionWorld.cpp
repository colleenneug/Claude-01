// =============================================================================
//  erebus/MissionWorld.cpp — a mission on a site, running (erebus/MissionWorld.h).
// =============================================================================

#include "playground/game/erebus/MissionWorld.h"

#include "playground/core/Log.h"
#include "playground/engine/Components.h"

#include <algorithm>
#include <cmath>
#include <numbers>

#include <glm/geometric.hpp>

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
// The doctrine's own weapon ("@issued"). There are no records yet in this
// port, so no doctrine has been chosen: the Bulwark's, first in the list.
constexpr std::string_view kIssuedWeapon = "maul_12";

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
  return map;
}

MotorInput readControls(const engine::ActionMap& actions, const platform::InputState& input) {
  return {.move = actions.axis2D(input, controls::kMove),
          .forwardHeld = actions.down(input, controls::kForward),
          .jump = actions.down(input, controls::kJump),
          .crouch = actions.down(input, controls::kCrouch),
          .sprint = actions.down(input, controls::kSprint)};
}

Result<std::unique_ptr<MissionWorld>> MissionWorld::create(const MissionDef& mission, const ContentLibrary& content,
                                                           JobSystem* jobs) {
  std::optional<Site> site = buildSite(mission.layout);
  if (!site) {
    return fail(Errc::Unsupported, "mission \"{}\": no site called \"{}\" (only \"home\" is ported so far)",
                mission.id, mission.layout);
  }
  std::unique_ptr<MissionWorld> world(new MissionWorld(mission, std::move(*site)));
  if (Status s = world->build(content, jobs); !s) return tl::unexpected(std::move(s.error()));
  return world;
}

MissionWorld::~MissionWorld() = default;

Status MissionWorld::build(const ContentLibrary& content, JobSystem* jobs) {
  auto physics = physics::PhysicsWorld::create({}, jobs);
  if (!physics) return tl::unexpected(std::move(physics.error()));
  physics_ = std::move(*physics);
  physicsSystem_ = std::make_unique<engine::PhysicsSystem>(*physics_);

  // Every solid part, a static box; and the ground plane that holds you up
  // anywhere (Level::resolve's floorTop_), its top at the site's floor.
  colliders_ = siteColliders(site_);
  auto addStatic = [&](glm::vec3 centre, glm::vec3 half) {
    const ecs::Entity e = world_.create();
    world_.add<engine::Transform3D>(e, engine::Transform3D{.position = centre});
    world_.add<engine::RigidBody>(e, engine::RigidBody{.motion = physics::MotionType::Static});
    world_.add<engine::Collider>(e, engine::Collider{.shape = physics::ShapeDesc::box(half)});
  };
  for (const Collider& c : colliders_) addStatic((c.min + c.max) * 0.5f, (c.max - c.min) * 0.5f);
  addStatic({0.0f, site_.floorY - 0.5f, 0.0f}, {kGroundHalfExtent, 0.5f, kGroundHalfExtent});

  player_ = world_.create();
  world_.add<engine::Name>(player_, engine::Name{"player"});
  world_.add<engine::Transform3D>(player_, engine::Transform3D{.position = site_.playerSpawn});
  // Erebus Cradle's body: 0.4 m round, 1.8 m tall; anything up to the step
  // height is walked up; walking off an edge is a fall (no snapping down).
  world_.add<engine::CharacterController>(player_, engine::CharacterController{.radius = movement::kRadius,
                                                                               .height = movement::kHeight,
                                                                               .stepHeight = kStepHeight,
                                                                               .stickDownDistance = 0.0f});
  physicsSystem_->step(world_, 1e-6f);  // makes the bodies and the character now, not on the first real step
  if (physicsSystem_->characterCount() != 1) return fail(Errc::InvalidState, "the player's character could not be made");
  readPlayer();

  triggerFired_.assign(site_.triggers.size(), false);
  for (const WeaponDrop& drop : site_.drops) {
    Pickup p{.drop = drop, .weaponId = drop.weaponId == "@issued" ? std::string(kIssuedWeapon) : drop.weaponId};
    if (content.weapon(p.weaponId) == nullptr) {
      log::warn(Category::Game, "mission \"{}\": the weapon \"{}\" at ({}, {}, {}) is not in the content", mission_.id,
                p.weaponId, drop.position.x, drop.position.y, drop.position.z);
    }
    pickups_.push_back(std::move(p));
  }
  if (!mission_.startUnarmed) heldWeapon_ = std::string(kIssuedWeapon);
  log::info(Category::Game,
            "mission \"{}\" ({}): site \"{}\", {} parts, {} static bodies, {} triggers, {} objectives, {} pickups, "
            "{} comms lines, {} cutscene shots; {} hostiles not spawned (not ported yet)",
            mission_.id, mission_.name, mission_.layout, site_.parts.size(), staticBodyCount(), site_.triggers.size(),
            site_.objectives.size(), pickups_.size(), mission_.comms.size(), mission_.scenes.size(),
            site_.hostiles.size());
  return {};
}

usize MissionWorld::staticBodyCount() const noexcept { return physicsSystem_ ? physicsSystem_->bodyCount() : 0; }

f32 MissionWorld::spawnYawRadians() const noexcept {
  return site_.playerYawDegrees * std::numbers::pi_v<f32> / 180.0f;
}

void MissionWorld::readPlayer() {
  const engine::Transform3D& t = world_.get<engine::Transform3D>(player_);
  feet_ = t.position;
  previousFeet_ = t.hasPrevious ? t.previousPosition : t.position;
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

void MissionWorld::emit(MissionEvent::Kind kind, std::string text, std::string weaponId) {
  events_.push_back({.kind = kind, .text = std::move(text), .weaponId = std::move(weaponId)});
}

std::vector<MissionEvent> MissionWorld::takeEvents() { return std::exchange(events_, {}); }

void MissionWorld::teleport(glm::vec3 feet) {
  engine::Transform3D& t = world_.get<engine::Transform3D>(player_);
  t.position = feet;
  t.hasPrevious = false;
  motor_.reset();
  readPlayer();
}

void MissionWorld::start() {
  // "wake" plays on arrival: the one scene with no box to walk into.
  if (!mission_.scene("wake").empty()) emit(MissionEvent::Kind::PlayCutscene, "wake");
  fireComms(CommsTrigger::Deploy);
}

void MissionWorld::step(f32 dt, const MotorInput& input, f32 yawRadians, bool cutscenePlaying) {
  if (!(dt > 0.0f)) return;
  missionTime_ += dt;

  // The player: the motor decides the velocity, the physics moves the body.
  engine::CharacterController& cc = world_.get<engine::CharacterController>(player_);
  const glm::vec3 velocity =
      motor_.update(dt, cutscenePlaying ? MotorInput{} : input, yawRadians, playerFeet(), colliders_);
  cc.moveVelocity = {velocity.x, 0.0f, velocity.z};
  cc.verticalVelocity = velocity.y;
  physicsSystem_->step(world_, dt);
  readPlayer();
  motor_.land(cc.ground == physics::GroundState::OnGround, cc.velocity);

  updateTriggers();
  updateObjectives();
  updatePickups(dt, cutscenePlaying);
  updateComms(dt, cutscenePlaying);
}

// Game::updateSite: each trigger fires once, when the body is inside its box.
void MissionWorld::updateTriggers() {
  const glm::vec3 p = playerFeet();
  for (usize i = 0; i < site_.triggers.size(); ++i) {
    if (triggerFired_[i]) continue;
    const SiteTrigger& t = site_.triggers[i];
    if (p.x < t.min.x || p.x > t.max.x || p.z < t.min.z || p.z > t.max.z) continue;
    if (p.y + movement::kHeight < t.min.y || p.y > t.max.y) continue;
    triggerFired_[i] = true;
    emit(MissionEvent::Kind::TriggerFired, t.id);
    // (Hostiles waiting on it would wake here: Part 2.) Its scene, if any.
    if (!mission_.scene(t.id).empty()) emit(MissionEvent::Kind::PlayCutscene, t.id);
  }
}

// The current objective ends when its trigger has fired, or, for one that
// needs the place clear, when nothing is awake (nothing is, yet).
void MissionWorld::updateObjectives() {
  if (complete_) return;
  while (const SiteObjective* o = objective()) {
    const bool done = o->needsClear ? true : (!o->trigger.empty() && triggerFired(o->trigger));
    if (!done) break;
    if (missionTime_ > kChimeAfter) emit(MissionEvent::Kind::ObjectiveDone, o->text);
    ++objectiveIndex_;
  }
  // A tutorial on a site is over when its last objective is.
  if (objectiveIndex_ >= site_.objectives.size()) {
    complete_ = true;
    log::info(Category::Game, "mission \"{}\" complete after {:.1f} s", mission_.id, missionTime_);
    emit(MissionEvent::Kind::MissionComplete);
    fireComms(CommsTrigger::Complete);
    if (!mission_.scene("complete").empty()) emit(MissionEvent::Kind::PlayCutscene, "complete");
  }
}

// Game::updatePickups, the weapon part: within reach of the middle of the
// body, taken whatever is in your hands. Nothing is collected in a cutscene.
void MissionWorld::updatePickups(f32 dt, bool cutscenePlaying) {
  pickupNoteTime_ = std::max(0.0f, pickupNoteTime_ - dt);
  if (pickupNoteTime_ <= 0.0f) pickupNote_.clear();
  const glm::vec3 middle = playerFeet() + glm::vec3(0.0f, movement::kHeight * 0.5f, 0.0f);
  for (Pickup& p : pickups_) {
    if (p.taken) continue;
    p.bob += dt * kPickupBobRate;
    if (cutscenePlaying || glm::length(p.drop.position - middle) > kPickupReach) continue;
    p.taken = true;
    heldWeapon_ = p.weaponId;
    pickupNote_ = p.drop.note.empty() ? std::string("WEAPON RECOVERED") : p.drop.note;
    pickupNoteTime_ = kPickupNoteSeconds;
    log::info(Category::Game, "picked up {} ({})", p.weaponId, pickupNote_);
    emit(MissionEvent::Kind::WeaponPickedUp, pickupNote_, p.weaponId);
  }
}

f32 MissionWorld::pickupNoteAlpha() const noexcept {
  return pickupNote_.empty() ? 0.0f : std::clamp(pickupNoteTime_ * 1.4f, 0.0f, 1.0f);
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
  for (const CommsBeat& beat : mission_.comms) {
    if (beat.trigger == trigger) commsQueue_.push_back({.beat = &beat, .at = commsClock_ + beat.delay});
  }
}

// Game::updateComms: one voice on the channel at a time, the clock frozen
// while a cutscene plays.
void MissionWorld::updateComms(f32 dt, bool cutscenePlaying) {
  if (cutscenePlaying) return;
  commsClock_ += dt;
  commsShown_ += dt;
  if (!commsLine_.empty() && commsShown_ > commsHold_ + kCommsGap) {
    commsLine_.clear();
    commsSpeaker_.clear();
  }
  if (!commsLine_.empty()) return;
  for (usize i = 0; i < commsQueue_.size(); ++i) {
    if (commsQueue_[i].at > commsClock_) continue;
    const CommsBeat& beat = *commsQueue_[i].beat;
    commsSpeaker_ = beat.speaker;
    commsLine_ = beat.line;
    commsShown_ = 0.0f;
    commsHold_ = std::max(kCommsMinHold, kCommsHoldPerChar * static_cast<f32>(beat.line.size()));
    commsQueue_.erase(commsQueue_.begin() + static_cast<std::ptrdiff_t>(i));
    emit(MissionEvent::Kind::CommsLine, commsLine_);
    return;
  }
}

}  // namespace playground::game::erebus
