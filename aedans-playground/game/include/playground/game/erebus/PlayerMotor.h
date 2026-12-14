#pragma once
// =============================================================================
//  playground/game/erebus/PlayerMotor.h — how Erebus Cradle's player moves
//  (../cpp/src/Player.cpp), number for number: walk, sprint, crouch, the
//  slide, the jump and the wall run.
//
//  The motor decides the VELOCITY; something else moves the body and
//  reports back (the physics character, MissionWorld.h):
//
//    glm::vec3 v = motor.update(dt, input, yawRadians, feet, colliders);
//    ... move the character with v (its vertical speed exactly: Erebus
//        Cradle's gravity is 18 m/s², 4.5 on a wall, not the world's) ...
//    motor.land(onGround, velocityAfterTheMove);
//
//  It keeps the original's feel because it is the original's arithmetic:
//  acceleration toward a target speed (52 m/s² on the ground, 3.5 in the
//  air), friction only when standing still, a slide that starts on the
//  crouch PRESS at speed and comes out faster than it went in, jumping on
//  the ground while jump is held, and a wall run probed at shoulder height
//  either side against the site's boxes (wallAt).
// =============================================================================

#include "playground/core/Types.h"
#include "playground/game/erebus/Site.h"

#include <span>

#include <glm/vec2.hpp>
#include <glm/vec3.hpp>

namespace playground::game::erebus {

// The original's numbers (Player.cpp, and the browser build's player.js).
namespace movement {
inline constexpr f32 kGravity = 18.0f;
inline constexpr f32 kJumpSpeed = 7.2f;
inline constexpr f32 kWalkSpeed = 4.6f;
inline constexpr f32 kSprintSpeed = 9.4f;
inline constexpr f32 kCrouchSpeed = 2.3f;
inline constexpr f32 kGroundAccel = 52.0f;
inline constexpr f32 kAirAccel = 3.5f;
inline constexpr f32 kGroundFriction = 14.0f;
inline constexpr f32 kEyeStand = 1.68f;
inline constexpr f32 kEyeCrouch = 0.95f;
inline constexpr f32 kEyeEaseRate = 12.0f;
inline constexpr f32 kSlideKick = 1.7f;
inline constexpr f32 kSlideFloor = 10.0f;
inline constexpr f32 kSlideCeiling = 17.0f;
inline constexpr f32 kSlideDrag = 1.5f;
inline constexpr f32 kSlideSteer = 3.4f;
inline constexpr f32 kSlideTime = 1.15f;
inline constexpr f32 kSlideExit = 4.6f;
inline constexpr f32 kSlideCooldown = 0.45f;
inline constexpr f32 kSlideEntryFraction = 0.85f;  // of the walk speed
inline constexpr f32 kWallReach = 0.75f;
inline constexpr f32 kWallMinSpeed = 5.2f;
inline constexpr f32 kWallGravity = 4.5f;
inline constexpr f32 kWallStick = 7.0f;
inline constexpr f32 kWallAlong = 1.04f;
inline constexpr f32 kWallTime = 1.8f;
inline constexpr f32 kWallJumpUp = 7.4f;
inline constexpr f32 kWallJumpOut = 6.6f;
inline constexpr f32 kWallCooldown = 0.25f;
inline constexpr f32 kRadius = 0.4f;
inline constexpr f32 kHeight = 1.8f;
}  // namespace movement

// What the player is asking for this step (from engine::ActionMap: see
// MissionWorld's bindings).
struct MotorInput {
  glm::vec2 move{0.0f};      // x: right, y: forward; length at most 1
  bool forwardHeld = false;  // W or Up on its own (sprint needs it)
  bool jump = false;         // held (holding it jumps again on landing, as in the original)
  bool crouch = false;       // held
  bool sprint = false;       // held
};

class PlayerMotor {
 public:
  // The velocity to move with this step. `yawRadians`: the way the camera
  // faces (0 looks down +x, pi/2 down +z); `feet`: where the body is now;
  // `colliders`: the site's solid boxes, for the wall-run probe.
  glm::vec3 update(f32 dt, const MotorInput& input, f32 yawRadians, glm::vec3 feet,
                   std::span<const Collider> colliders);

  // After the move: whether the body is standing on something, and its
  // velocity as the physics left it (a ceiling stops a jump).
  void land(bool onGround, glm::vec3 velocityAfterMove) noexcept;

  // Back to standing still on the ground (a respawn, a cutscene's end).
  void reset() noexcept;

  [[nodiscard]] glm::vec3 velocity() const noexcept { return s_.velocity; }
  [[nodiscard]] f32 planarSpeed() const noexcept;
  [[nodiscard]] f32 eyeHeight() const noexcept { return s_.eyeHeight; }
  [[nodiscard]] bool grounded() const noexcept { return s_.grounded; }
  [[nodiscard]] bool crouching() const noexcept { return s_.crouching; }
  [[nodiscard]] bool sliding() const noexcept { return s_.sliding; }
  [[nodiscard]] bool wallRunning() const noexcept { return s_.wallRunning; }

 // Everything the motor remembers between steps. Plain data, so a step can
  // be saved, sent and replayed (co-op prediction, erebus/Coop.h).
  struct State {
    glm::vec3 velocity{0.0f};
    f32 eyeHeight = movement::kEyeStand;
    bool grounded = true;
    bool crouching = false;
    bool sliding = false;
    bool wallRunning = false;
    bool crouchWasHeld = false;
    f32 wallSide = 0.0f;  // -1 left, +1 right
    glm::vec3 wallNormal{0.0f};
    f32 slideTime = 0.0f;
    f32 slideCooldown = 0.0f;
    f32 wallTime = 0.0f;
    f32 wallCooldown = 0.0f;
    glm::vec3 wallLast{0.0f};  // the face last run on: no climbing the same wall twice
  };
  [[nodiscard]] const State& state() const noexcept { return s_; }
  void setState(const State& state) noexcept { s_ = state; }

 private:
  State s_;
};

}  // namespace playground::game::erebus
