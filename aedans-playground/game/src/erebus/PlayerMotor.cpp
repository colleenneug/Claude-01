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

f32 PlayerMotor::planarSpeed() const noexcept { return glm::length(glm::vec2(velocity_.x, velocity_.z)); }

void PlayerMotor::reset() noexcept { *this = PlayerMotor{}; }

glm::vec3 PlayerMotor::update(f32 dt, const MotorInput& input, f32 yawRadians, glm::vec3 feet,
                              std::span<const Collider> colliders) {
  if (!(dt > 0.0f)) return velocity_;
  const glm::vec3 fwd(std::cos(yawRadians), 0.0f, std::sin(yawRadians));
  const glm::vec3 right(-fwd.z, 0.0f, fwd.x);

  glm::vec3 wish = fwd * input.move.y + right * input.move.x;
  const bool moving = glm::length(wish) > 1e-4f;
  if (moving) wish = glm::normalize(wish);

  // "Sprint needs to be going forwards, and crouch outranks it."
  const bool sprinting = input.sprint && !input.crouch && !sliding_ && moving && input.forwardHeld;

  // ---- starting a slide: crouch PRESSED, at speed, on the ground, cooldown clear.
  slideCooldown_ = std::max(0.0f, slideCooldown_ - dt);
  const f32 speedNow = planarSpeed();
  if (!sliding_ && input.crouch && !crouchWasHeld_ && grounded_ && slideCooldown_ <= 0.0f &&
      speedNow > kWalkSpeed * kSlideEntryFraction) {
    sliding_ = true;
    slideTime_ = kSlideTime;
    const f32 boosted = std::clamp(speedNow * kSlideKick, kSlideFloor, kSlideCeiling);
    const f32 scale = speedNow > 0.01f ? boosted / speedNow : 0.0f;
    velocity_.x *= scale;
    velocity_.z *= scale;
  }
  crouchWasHeld_ = input.crouch;

  if (sliding_) {
    // "Bleed off, steer a little, and end when it is over."
    slideTime_ -= dt;
    const f32 drag = std::max(0.0f, 1.0f - kSlideDrag * dt);
    velocity_.x *= drag;
    velocity_.z *= drag;
    if (moving) {
      velocity_.x += wish.x * kSlideSteer * dt;
      velocity_.z += wish.z * kSlideSteer * dt;
    }
    if (slideTime_ <= 0.0f || planarSpeed() < kSlideExit || !grounded_ || !input.crouch) {
      sliding_ = false;
      slideCooldown_ = kSlideCooldown;
    }
  } else {
    // "Crouch only slows you on the ground - ducking in mid-air should not brake you."
    const f32 targetSpeed = (input.crouch && grounded_) ? kCrouchSpeed : sprinting ? kSprintSpeed : kWalkSpeed;
    const glm::vec3 targetVelocity = wish * targetSpeed;
    const f32 accel = grounded_ ? kGroundAccel : kAirAccel;
    const glm::vec3 delta = targetVelocity - glm::vec3(velocity_.x, 0.0f, velocity_.z);
    const f32 deltaLength = glm::length(delta);
    if (deltaLength > 1e-5f) {
      const glm::vec3 add = delta * std::min(1.0f, accel * dt / deltaLength);
      velocity_.x += add.x;
      velocity_.z += add.z;
    }
    if (grounded_ && !moving) {
      const f32 friction = std::max(0.0f, 1.0f - kGroundFriction * dt);
      velocity_.x *= friction;
      velocity_.z *= friction;
    }
  }

  crouching_ = input.crouch || sliding_;

  if (grounded_ && input.jump) {
    // "Jumping out of a slide keeps the speed you built - that is the trick."
    if (sliding_) {
      sliding_ = false;
      slideCooldown_ = kSlideCooldown;
    }
    velocity_.y = kJumpSpeed;
    grounded_ = false;
  }

  // ---- the wall run: off the ground, moving, with something solid beside you.
  wallCooldown_ = std::max(0.0f, wallCooldown_ - dt);
  if (grounded_) {
    wallLast_ = glm::vec3(0.0f);
    wallRunning_ = false;
    wallSide_ = 0.0f;
  }
  const f32 flatSpeed = planarSpeed();
  const f32 reach = kRadius + kWallReach;
  const glm::vec3 shoulder(0.0f, kHeight * 0.6f, 0.0f);
  if (!grounded_ && wallCooldown_ <= 0.0f && flatSpeed > kWallMinSpeed) {
    // "Once attached, only re-probe the side already held."
    const f32 sides[2] = {wallRunning_ ? wallSide_ : 1.0f, -1.0f};
    const int sideCount = wallRunning_ ? 1 : 2;
    for (int i = 0; i < sideCount; ++i) {
      const f32 side = sides[i];
      glm::vec3 normal;
      if (!wallAt(colliders, feet + right * reach * side + shoulder, normal)) continue;
      if (!wallRunning_ && normal == wallLast_ && side == wallSide_) continue;
      if (!wallRunning_) {
        wallRunning_ = true;
        wallTime_ = kWallTime;
        wallSide_ = side;
        wallLast_ = normal;
        velocity_.y = std::max(velocity_.y, 0.0f);  // "catch the fall on contact"
      }
      wallNormal_ = normal;
      break;
    }
    if (wallRunning_) {
      glm::vec3 normal;
      if (!wallAt(colliders, feet + right * reach * wallSide_ + shoulder, normal)) {
        wallRunning_ = false;
        wallCooldown_ = kWallCooldown;
      }
    }
  } else if (wallRunning_) {
    wallRunning_ = false;
    wallCooldown_ = kWallCooldown;
  }
  if (wallRunning_) {
    wallTime_ -= dt;
    if (wallTime_ <= 0.0f) {
      wallRunning_ = false;
      wallCooldown_ = kWallCooldown;
    }
  }
  if (wallRunning_) {
    // "Kill the component going into the wall, keep the one along it, and
    // lean on it so you track the surface instead of drifting off."
    const glm::vec3& n = wallNormal_;
    const f32 into = velocity_.x * n.x + velocity_.z * n.z;
    if (into < 0.0f) {
      velocity_.x -= n.x * into;
      velocity_.z -= n.z * into;
    }
    velocity_.x -= n.x * kWallStick * dt;
    velocity_.z -= n.z * kWallStick * dt;
    const f32 along = planarSpeed();
    if (along > 0.01f) {
      const f32 want = along * (1.0f + (kWallAlong - 1.0f) * dt);
      velocity_.x *= want / along;
      velocity_.z *= want / along;
    }
    if (input.jump) {  // "Kicking off: away from the wall as well as up."
      velocity_.x += n.x * kWallJumpOut;
      velocity_.z += n.z * kWallJumpOut;
      velocity_.y = kWallJumpUp;
      wallRunning_ = false;
      wallCooldown_ = kWallCooldown;
    }
  }

  velocity_.y -= (wallRunning_ ? kWallGravity : kGravity) * dt;

  // "Ease the camera between standing and crouched rather than snapping it."
  const f32 targetEye = crouching_ ? kEyeCrouch : kEyeStand;
  eyeHeight_ += (targetEye - eyeHeight_) * std::min(1.0f, kEyeEaseRate * dt);
  return velocity_;
}

void PlayerMotor::land(bool onGround, glm::vec3 velocityAfterMove) noexcept {
  // Still rising from a jump is not standing, even with the floor a hair
  // below (the physics counts ground a few centimetres off as touching).
  grounded_ = onGround && velocity_.y <= 0.0f;
  if (grounded_ && velocity_.y < 0.0f) velocity_.y = 0.0f;
  // A head hit on the way up (a lintel, the bottom of a ship) ends the climb.
  // The original has nothing solid overhead to hit; the house's lintels are.
  if (!grounded_ && velocity_.y > 0.0f && velocityAfterMove.y < velocity_.y - 1e-3f) {
    velocity_.y = std::max(velocityAfterMove.y, 0.0f);
  }
}

}  // namespace playground::game::erebus
