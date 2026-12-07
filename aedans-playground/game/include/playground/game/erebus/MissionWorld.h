#pragma once
// =============================================================================
//  playground/game/erebus/MissionWorld.h — one Erebus Cradle mission on a
//  hand-built site, running: the player walking it, its triggers, its
//  objectives, the weapons lying in it and the radio. No window and no GPU,
//  so the tests can play it (app/MissionScene draws and plays sound for it).
//
//  Built from a MissionDef with a `layout` (Site.h):
//    - every solid part is a static box (an ECS entity: Transform3D,
//      RigidBody Static, Collider) in a Jolt physics world, plus the ground
//      plane under everything (Erebus Cradle's floor that always holds you);
//    - the player is an entity with a CharacterController (a Jolt capsule,
//      0.4 m by 1.8 m, steps up to kStepHeight), moved each step by the
//      PlayerMotor with Erebus Cradle's own gravity;
//    - the rules are Game::updateSite / updatePickups / updateComms from
//      ../cpp/src/Game.cpp: a trigger box fires once when you walk into it
//      (and rolls the cutscene of the same name, if the mission has one);
//      the current objective ends when its trigger has fired; a weapon is
//      picked up within 1.8 m; comms lines go out one at a time after their
//      delays, held on screen max(2.4, 0.055 x length) seconds, and the
//      radio clock stops while a cutscene plays.
//
//  NOT YET PORTED (Part 2): hostiles, shooting and dying. The hostiles are
//  in site().hostiles but never spawn, so an objective that waits for the
//  street to be clear is met at once.
// =============================================================================

#include "playground/core/Result.h"
#include "playground/core/Types.h"
#include "playground/ecs/World.h"
#include "playground/engine/Actions.h"
#include "playground/engine/Physics.h"
#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/PlayerMotor.h"
#include "playground/game/erebus/Site.h"
#include "playground/physics/PhysicsWorld.h"
#include "playground/platform/Input.h"

#include <memory>
#include <optional>
#include <string>
#include <vector>

namespace playground {
class JobSystem;
}

namespace playground::game::erebus {

// Erebus Cradle's keys as actions: Move (WASD and the arrows), Forward (W,
// Up: what sprint needs), Jump (Space), Crouch (Ctrl or C), Sprint (Shift).
namespace controls {
inline constexpr std::string_view kMove = "Move";
inline constexpr std::string_view kForward = "Forward";
inline constexpr std::string_view kJump = "Jump";
inline constexpr std::string_view kCrouch = "Crouch";
inline constexpr std::string_view kSprint = "Sprint";
}  // namespace controls
[[nodiscard]] engine::ActionMap erebusControls();
[[nodiscard]] MotorInput readControls(const engine::ActionMap& actions, const platform::InputState& input);

// What happened during a step, for whoever draws and plays sound.
struct MissionEvent {
  enum class Kind : u8 {
    TriggerFired,     // text: the trigger's id
    PlayCutscene,     // text: the scene to roll ("wake", a trigger's id, "complete")
    ObjectiveDone,    // the chime (not for the first, met on landing)
    WeaponPickedUp,   // text: the note; weaponId: what it was
    CommsLine,        // a radio line went out (commsSpeaker() / commsLine())
    MissionComplete,
  };
  Kind kind;
  std::string text;
  std::string weaponId;
};

class MissionWorld {
 public:
  // Builds the mission's site, physics and player. Fails if the mission has
  // no layout this port has (only "home" so far) or physics cannot start.
  // `jobs` (optional) spreads the physics over worker threads; it must
  // outlive the MissionWorld.
  [[nodiscard]] static Result<std::unique_ptr<MissionWorld>> create(const MissionDef& mission,
                                                                    const ContentLibrary& content,
                                                                    JobSystem* jobs = nullptr);
  ~MissionWorld();
  MissionWorld(const MissionWorld&) = delete;
  MissionWorld& operator=(const MissionWorld&) = delete;

  // Arrival: the "wake" scene and the deploy comms (Game::loadMission's end).
  // Call once, before the first step.
  void start();

  // One fixed step. While a cutscene plays the world goes on, but the player
  // takes no input, nothing is picked up and the radio clock waits.
  void step(f32 dt, const MotorInput& input, f32 yawRadians, bool cutscenePlaying);

  // What happened since the last call, in order.
  [[nodiscard]] std::vector<MissionEvent> takeEvents();

  [[nodiscard]] const MissionDef& mission() const noexcept { return mission_; }
  [[nodiscard]] const Site& site() const noexcept { return site_; }
  [[nodiscard]] std::span<const Collider> colliders() const noexcept { return colliders_; }
  [[nodiscard]] const PlayerMotor& motor() const noexcept { return motor_; }
  [[nodiscard]] glm::vec3 playerFeet() const noexcept { return feet_; }
  [[nodiscard]] glm::vec3 playerEye() const { return playerFeet() + glm::vec3(0.0f, motor_.eyeHeight(), 0.0f); }
  // The feet as of the step before the last, for drawing between steps.
  [[nodiscard]] glm::vec3 previousPlayerFeet() const noexcept { return previousFeet_; }
  [[nodiscard]] f32 spawnYawRadians() const noexcept;

  // The objective being worked on, or nothing once they are all done.
  [[nodiscard]] const SiteObjective* objective() const noexcept;
  [[nodiscard]] usize objectiveIndex() const noexcept { return objectiveIndex_; }
  [[nodiscard]] bool complete() const noexcept { return complete_; }
  [[nodiscard]] bool triggerFired(std::string_view id) const noexcept;

  struct Pickup {
    WeaponDrop drop;
    std::string weaponId;  // "@issued" resolved
    bool taken = false;
    f32 bob = 0.0f;  // turns and bobs while it waits (radians)
  };
  [[nodiscard]] const std::vector<Pickup>& pickups() const noexcept { return pickups_; }
  // What is in your hands ("" while unarmed).
  [[nodiscard]] const std::string& heldWeapon() const noexcept { return heldWeapon_; }
  // The pickup note while it shows ("" otherwise).
  [[nodiscard]] const std::string& pickupNote() const noexcept { return pickupNote_; }
  // 0..1: how visible the pickup note is (Game::pickupNoteAlpha: it fades
  // over its last 0.7 s).
  [[nodiscard]] f32 pickupNoteAlpha() const noexcept;

  [[nodiscard]] const std::string& commsSpeaker() const noexcept { return commsSpeaker_; }
  [[nodiscard]] const std::string& commsLine() const noexcept { return commsLine_; }
  [[nodiscard]] usize commsQueued() const noexcept { return commsQueue_.size(); }
  // 0..1: how visible the radio line is (Game::commsAlpha: 0.35 s in, held,
  // then 0.6 s out).
  [[nodiscard]] f32 commsAlpha() const noexcept;

  [[nodiscard]] f64 missionSeconds() const noexcept { return missionTime_; }
  [[nodiscard]] usize staticBodyCount() const noexcept;

  // Testing: puts the player somewhere at once (standing, still).
  void teleport(glm::vec3 feet);

 private:
  MissionWorld(const MissionDef& mission, Site site) : mission_(mission), site_(std::move(site)) {}
  [[nodiscard]] Status build(const ContentLibrary& content, JobSystem* jobs);
  void fireComms(CommsTrigger trigger);
  void updateTriggers();
  void updateObjectives();
  void updatePickups(f32 dt, bool cutscenePlaying);
  void updateComms(f32 dt, bool cutscenePlaying);
  void readPlayer();  // feet_ and previousFeet_ from the player's Transform3D
  void emit(MissionEvent::Kind kind, std::string text = {}, std::string weaponId = {});

  MissionDef mission_;
  Site site_;
  std::vector<Collider> colliders_;
  std::unique_ptr<physics::PhysicsWorld> physics_;
  std::unique_ptr<engine::PhysicsSystem> physicsSystem_;
  ecs::World world_;
  ecs::Entity player_;
  PlayerMotor motor_;
  glm::vec3 feet_{0.0f}, previousFeet_{0.0f};

  std::vector<bool> triggerFired_;
  usize objectiveIndex_ = 0;
  bool complete_ = false;
  f64 missionTime_ = 0.0;

  std::vector<Pickup> pickups_;
  std::string heldWeapon_;
  std::string pickupNote_;
  f32 pickupNoteTime_ = 0.0f;

  struct QueuedBeat {
    const CommsBeat* beat;
    f32 at;
  };
  std::vector<QueuedBeat> commsQueue_;
  bool commsFired_[6] = {};
  f32 commsClock_ = 0.0f;
  f32 commsShown_ = 0.0f;
  f32 commsHold_ = 0.0f;
  std::string commsSpeaker_, commsLine_;

  std::vector<MissionEvent> events_;
};

}  // namespace playground::game::erebus
