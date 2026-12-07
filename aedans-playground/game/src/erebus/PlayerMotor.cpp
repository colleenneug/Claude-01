// =============================================================================
//  erebus/PlayerMotor.cpp — Erebus Cradle's movement (erebus/PlayerMotor.h).
//
//  Player::update from ../cpp/src/Player.cpp, in the same order, with the
//  collision part (its four substeps of Level::resolve) moved out to the
//  physics character. Comments in quotes are the original's reasons.
// =============================================================================

#include "playground/game/erebus/PlayerMotor.h"

#include <algorithm>
#include <cmath>

#include <glm/geometric.hpp>

namespace playground::game::erebus {

using namespace movement;

f32 PlayerMotor::planarSpeed() const noexcept { return glm::length(glm::vec2(s_.velocity.x, s_.velocity.z)); }

void PlayerMotor::reset() noexcept { *this = PlayerMotor{}; }

glm::vec3 PlayerMotor::update(f32 dt, const MotorInput& input, f32 yawRadians, glm::vec3 feet,
                              std::span<const Collider> colliders) {
  if (!(dt > 0.0f)) return s_.velocity;
  const glm::vec3 fwd(std::cos(yawRadians), 0.0f, std::sin(yawRadians));
  const glm::vec3 right(-fwd.z, 0.0f, fwd.x);

  glm::vec3 wish = fwd * input.move.y + right * input.move.x;
  const bool moving = glm::length(wish) > 1e-4f;
  if (moving) wish = glm::normalize(wish);

  // "Sprint needs to be going forwards, and crouch outranks it."
  const bool sprinting = input.sprint && !input.crouch && !s_.sliding && moving && input.forwardHeld;

  // ---- starting a slide: crouch PRESSED, at speed, on the ground, cooldown clear.
  s_.slideCooldown = std::max(0.0f, s_.slideCooldown - dt);
  const f32 speedNow = planarSpeed();
  if (!s_.sliding && input.crouch && !s_.crouchWasHeld && s_.grounded && s_.slideCooldown <= 0.0f &&
      speedNow > kWalkSpeed * kSlideEntryFraction) {
    s_.sliding = true;
    s_.slideTime = kSlideTime;
    const f32 boosted = std::clamp(speedNow * kSlideKick, kSlideFloor, kSlideCeiling);
    const f32 scale = speedNow > 0.01f ? boosted / speedNow : 0.0f;
    s_.velocity.x *= scale;
    s_.velocity.z *= scale;
  }
  s_.crouchWasHeld = input.crouch;

  if (s_.sliding) {
    // "Bleed off, steer a little, and end when it is over."
    s_.slideTime -= dt;
    const f32 drag = std::max(0.0f, 1.0f - kSlideDrag * dt);
    s_.velocity.x *= drag;
    s_.velocity.z *= drag;
    if (moving) {
      s_.velocity.x += wish.x * kSlideSteer * dt;
      s_.velocity.z += wish.z * kSlideSteer * dt;
    }
    if (s_.slideTime <= 0.0f || planarSpeed() < kSlideExit || !s_.grounded || !input.crouch) {
      s_.sliding = false;
      s_.slideCooldown = kSlideCooldown;
    }
  } else {
    // "Crouch only slows you on the ground - ducking in mid-air should not brake you."
    const f32 targetSpeed = (input.crouch && s_.grounded) ? kCrouchSpeed : sprinting ? kSprintSpeed : kWalkSpeed;
    const glm::vec3 targetVelocity = wish * targetSpeed;
    const f32 accel = s_.grounded ? kGroundAccel : kAirAccel;
    const glm::vec3 delta = targetVelocity - glm::vec3(s_.velocity.x, 0.0f, s_.velocity.z);
    const f32 deltaLength = glm::length(delta);
    if (deltaLength > 1e-5f) {
      const glm::vec3 add = delta * std::min(1.0f, accel * dt / deltaLength);
      s_.velocity.x += add.x;
      s_.velocity.z += add.z;
    }
    if (s_.grounded && !moving) {
      const f32 friction = std::max(0.0f, 1.0f - kGroundFriction * dt);
      s_.velocity.x *= friction;
      s_.velocity.z *= friction;
    }
  }

  s_.crouching = input.crouch || s_.sliding;

  if (s_.grounded && input.jump) {
    // "Jumping out of a slide keeps the speed you built - that is the trick."
    if (s_.sliding) {
      s_.sliding = false;
      s_.slideCooldown = kSlideCooldown;
    }
    s_.velocity.y = kJumpSpeed;
    s_.grounded = false;
  }

  // ---- the wall run: off the ground, moving, with something solid beside you.
  s_.wallCooldown = std::max(0.0f, s_.wallCooldown - dt);
  if (s_.grounded) {
    s_.wallLast = glm::vec3(0.0f);
    s_.wallRunning = false;
    s_.wallSide = 0.0f;
  }
  const f32 flatSpeed = planarSpeed();
  const f32 reach = kRadius + kWallReach;
  const glm::vec3 shoulder(0.0f, kHeight * 0.6f, 0.0f);
  if (!s_.grounded && s_.wallCooldown <= 0.0f && flatSpeed > kWallMinSpeed) {
    // "Once attached, only re-probe the side already held."
    const f32 sides[2] = {s_.wallRunning ? s_.wallSide : 1.0f, -1.0f};
    const int sideCount = s_.wallRunning ? 1 : 2;
    for (int i = 0; i < sideCount; ++i) {
      const f32 side = sides[i];
      glm::vec3 normal;
      if (!wallAt(colliders, feet + right * reach * side + shoulder, normal)) continue;
      if (!s_.wallRunning && normal == s_.wallLast && side == s_.wallSide) continue;
      if (!s_.wallRunning) {
        s_.wallRunning = true;
        s_.wallTime = kWallTime;
        s_.wallSide = side;
        s_.wallLast = normal;
        s_.velocity.y = std::max(s_.velocity.y, 0.0f);  // "catch the fall on contact"
      }
      s_.wallNormal = normal;
      break;
    }
    if (s_.wallRunning) {
      glm::vec3 normal;
      if (!wallAt(colliders, feet + right * reach * s_.wallSide + shoulder, normal)) {
        s_.wallRunning = false;
        s_.wallCooldown = kWallCooldown;
      }
    }
  } else if (s_.wallRunning) {
    s_.wallRunning = false;
    s_.wallCooldown = kWallCooldown;
  }
  if (s_.wallRunning) {
    s_.wallTime -= dt;
    if (s_.wallTime <= 0.0f) {
      s_.wallRunning = false;
      s_.wallCooldown = kWallCooldown;
    }
  }
  if (s_.wallRunning) {
    // "Kill the component going into the wall, keep the one along it, and
    // lean on it so you track the surface instead of drifting off."
    const glm::vec3& n = s_.wallNormal;
    const f32 into = s_.velocity.x * n.x + s_.velocity.z * n.z;
    if (into < 0.0f) {
      s_.velocity.x -= n.x * into;
      s_.velocity.z -= n.z * into;
    }
    s_.velocity.x -= n.x * kWallStick * dt;
    s_.velocity.z -= n.z * kWallStick * dt;
    const f32 along = planarSpeed();
    if (along > 0.01f) {
      const f32 want = along * (1.0f + (kWallAlong - 1.0f) * dt);
      s_.velocity.x *= want / along;
      s_.velocity.z *= want / along;
    }
    if (input.jump) {  // "Kicking off: away from the wall as well as up."
      s_.velocity.x += n.x * kWallJumpOut;
      s_.velocity.z += n.z * kWallJumpOut;
      s_.velocity.y = kWallJumpUp;
      s_.wallRunning = false;
      s_.wallCooldown = kWallCooldown;
    }
  }

  s_.velocity.y -= (s_.wallRunning ? kWallGravity : kGravity) * dt;

  // "Ease the camera between standing and crouched rather than snapping it."
  const f32 targetEye = s_.crouching ? kEyeCrouch : kEyeStand;
  s_.eyeHeight += (targetEye - s_.eyeHeight) * std::min(1.0f, kEyeEaseRate * dt);
  return s_.velocity;
}

void PlayerMotor::land(bool onGround, glm::vec3 velocityAfterMove) noexcept {
  // Still rising from a jump is not standing, even with the floor a hair
  // below (the physics counts ground a few centimetres off as touching).
  s_.grounded = onGround && s_.velocity.y <= 0.0f;
  if (s_.grounded && s_.velocity.y < 0.0f) s_.velocity.y = 0.0f;
  // A head hit on the way up (a lintel, the bottom of a ship) ends the climb.
  // The original has nothing solid overhead to hit; the house's lintels are.
  if (!s_.grounded && s_.velocity.y > 0.0f && velocityAfterMove.y < s_.velocity.y - 1e-3f) {
    s_.velocity.y = std::max(velocityAfterMove.y, 0.0f);
  }
}

}  // namespace playground::game::erebus
