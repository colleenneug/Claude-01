#include "playground/game/erebus/SpaceFlight.h"

#include <algorithm>
#include <cmath>

namespace playground::game::erebus {

SpaceFlight::SpaceFlight(const ContentLibrary& content) {
  for (const PlanetDef& d : content.planets()) {
    bodies_.push_back(Body{.id = d.id,
                           .name = d.name,
                           .pos = d.position,
                           .radius = d.radius,
                           .tint = d.colour,
                           .tint2 = d.colour2,
                           .capExtent = d.capExtent,
                           .missionId = d.missionId,
                           .isStation = d.station,
                           .hub = d.hub});
  }
  placeNear("");
}

void SpaceFlight::setShip(const ShipDef* ship) noexcept {
  ship_ = ship;
  maxSpeed_ = ship ? ship->speed : 900.0f;
  boost_ = ship ? ship->boost : 2.6f;
  handling_ = ship ? ship->handling : 1.6f;
  reach_ = ship ? ship->reach : 1e9f;
}

void SpaceFlight::placeNear(std::string_view bodyId) {
  const Body* target = nullptr;
  for (const Body& b : bodies_) {
    if (!bodyId.empty() && b.id == bodyId) {
      target = &b;
      break;
    }
    if (bodyId.empty() && b.isStation) {
      target = &b;
      break;
    }
  }
  if (!target && !bodies_.empty()) target = &bodies_.front();
  if (!target) return;
  // Up and out from it, far enough to be clear of its standoff, near enough
  // to engage straight away (Space::placeNear).
  position_ = target->pos + glm::vec3(0.0f, target->radius * 0.5f, target->radius * 1.4f);
  velocity_ = glm::vec3(0.0f);
  updateNearest();
}

f32 SpaceFlight::speed() const noexcept { return glm::length(velocity_); }

void SpaceFlight::step(f32 dt, const FlightInput& in) {
  if (bodies_.empty()) return;
  const glm::vec3 fwd = glm::length(in.forward) > 1e-6f ? glm::normalize(in.forward) : glm::vec3(0, 0, -1);
  glm::vec3 right = glm::cross(fwd, glm::vec3(0, 1, 0));
  right = glm::length(right) > 1e-6f ? glm::normalize(right) : glm::vec3(1, 0, 0);
  const glm::vec3 up = glm::normalize(glm::cross(right, fwd));

  glm::vec3 wish(0.0f);
  if (in.thrust) wish += fwd;
  if (in.brake) wish -= fwd;
  if (in.right) wish += right;
  if (in.left) wish -= right;
  if (in.rise) wish += up;
  if (in.sink) wish -= up;

  const f32 topSpeed = maxSpeed_ * (in.boost ? boost_ : 1.0f);
  if (glm::length(wish) > 1e-4f) {
    const glm::vec3 target = glm::normalize(wish) * topSpeed;
    velocity_ += (target - velocity_) * std::min(1.0f, dt * handling_);
  } else {
    velocity_ -= velocity_ * std::min(1.0f, dt * 0.8f);
  }
  position_ += velocity_ * dt;

  // Nothing is flown into: pushed back to the standoff, the part of the
  // velocity into the body taken away.
  for (const Body& b : bodies_) {
    const glm::vec3 d = position_ - b.pos;
    const f32 dist = glm::length(d);
    const f32 minDist = b.radius * standoffFactor(b);
    if (dist < minDist && dist > 1e-3f) {
      const glm::vec3 n = d / dist;
      position_ = b.pos + n * minDist;
      const f32 into = glm::dot(velocity_, n);
      if (into < 0.0f) velocity_ -= n * into;
    }
  }
  updateNearest();
}

void SpaceFlight::updateNearest() noexcept {
  nearest_ = -1;
  nearestDist_ = 0.0f;
  f32 best = 1e9f;
  for (usize i = 0; i < bodies_.size(); ++i) {
    const f32 surface = glm::length(position_ - bodies_[i].pos) - bodies_[i].radius;
    if (surface < best) {
      best = surface;
      nearest_ = static_cast<i32>(i);
      nearestDist_ = std::max(0.0f, surface);
    }
  }
}

const SpaceFlight::Body* SpaceFlight::engageTarget() const noexcept {
  if (nearest_ < 0) return nullptr;
  const Body& b = bodies_[static_cast<usize>(nearest_)];
  return nearestDist_ <= engageRangeFor(b) ? &b : nullptr;
}

bool SpaceFlight::withinReach(const Body& b) const noexcept {
  if (b.isStation) return true;
  glm::vec3 home(0.0f);
  for (const Body& o : bodies_) {
    if (o.isStation) {
      home = o.pos;
      break;
    }
  }
  return glm::length(b.pos - home) <= reach_;
}

void SpaceFlight::teleport(glm::vec3 at) noexcept {
  position_ = at;
  velocity_ = glm::vec3(0.0f);
  updateNearest();
}

}  // namespace playground::game::erebus
