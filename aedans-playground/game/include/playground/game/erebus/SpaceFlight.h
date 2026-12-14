#pragma once
// =============================================================================
//  playground/game/erebus/SpaceFlight.h — Erebus Cradle's open space: the
//  planets and the Cradle from content/planets, and the ship you fly between
//  them (../cpp/src/Space.cpp's rules, every number). No window and no GPU,
//  so the tests can fly it; app/SpaceScene draws it.
//
//  FLYING: W/S thrust along where you look, A/D strafe, Space/Ctrl rise and
//  sink, Shift boosts. Velocity eases toward the wish at the ship's handling;
//  with nothing held it bleeds off. You cannot fly into anything: every body
//  keeps you at its standoff (1.35 radii, 1.8 for the station) and the part
//  of your velocity into it is removed.
//
//  ENGAGING: near enough to the nearest body's surface (engageRange) you can
//  press E: dock at the Cradle, land in a planet's world, or walk into a
//  hub. A body further from the Cradle than your ship's reach is shown but
//  out of range.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/game/erebus/Content.h"

#include <glm/glm.hpp>

#include <string>
#include <string_view>
#include <vector>

namespace playground::game::erebus {

// What the ship is asked to do this step.
struct FlightInput {
  glm::vec3 forward{0.0f, 0.0f, -1.0f};  // where you look (unit)
  bool thrust = false, brake = false;     // W, S
  bool left = false, right = false;       // A, D
  bool rise = false, sink = false;        // Space, Ctrl
  bool boost = false;                     // Shift
};

class SpaceFlight {
 public:
  struct Body {
    std::string id, name;
    glm::vec3 pos{0.0f};
    f32 radius = 200.0f;
    glm::vec3 tint{0.5f, 0.5f, 0.55f};
    glm::vec3 tint2{0.35f, 0.33f, 0.30f};
    f32 capExtent = 0.0f;
    std::string missionId;  // land: this mission (a planet's world)
    bool isStation = false; // the Cradle: dock
    std::string hub;        // walk into this station layout (Earth: "kourou")
  };

  // From content/planets. Empty if there are none (nowhere to fly).
  explicit SpaceFlight(const ContentLibrary& content);

  [[nodiscard]] bool empty() const noexcept { return bodies_.empty(); }
  [[nodiscard]] const std::vector<Body>& bodies() const noexcept { return bodies_; }

  // The ship's numbers (speed, boost, handling, reach); null: the defaults.
  void setShip(const ShipDef* ship) noexcept;
  [[nodiscard]] const ShipDef* ship() const noexcept { return ship_; }

  // Just off a body: the one named, else the station, else the first.
  void placeNear(std::string_view bodyId);

  void step(f32 dt, const FlightInput& input);

  [[nodiscard]] glm::vec3 position() const noexcept { return position_; }
  [[nodiscard]] glm::vec3 velocity() const noexcept { return velocity_; }
  [[nodiscard]] f32 speed() const noexcept;
  [[nodiscard]] f32 maxSpeed() const noexcept { return maxSpeed_; }

  // The body whose surface is nearest, and how far (never negative).
  [[nodiscard]] i32 nearestBody() const noexcept { return nearest_; }
  [[nodiscard]] f32 nearestDistance() const noexcept { return nearestDist_; }

  [[nodiscard]] static f32 standoffFactor(const Body& b) noexcept { return b.isStation ? 1.8f : 1.35f; }
  [[nodiscard]] static f32 engageRangeFor(const Body& b) noexcept {
    return (standoffFactor(b) - 1.0f) * b.radius + b.radius * 0.35f;
  }
  [[nodiscard]] const Body* engageTarget() const noexcept;
  // Whether the ship can go there: the station always; anything else within
  // the ship's reach of the station.
  [[nodiscard]] bool withinReach(const Body& b) const noexcept;

  // Testing: put the ship somewhere, still.
  void teleport(glm::vec3 at) noexcept;

 private:
  void updateNearest() noexcept;

  std::vector<Body> bodies_;
  glm::vec3 position_{0.0f, 0.0f, 2600.0f};
  glm::vec3 velocity_{0.0f};
  f32 maxSpeed_ = 900.0f, boost_ = 2.6f, handling_ = 1.6f, reach_ = 1e9f;
  const ShipDef* ship_ = nullptr;
  i32 nearest_ = -1;
  f32 nearestDist_ = 0.0f;
};

}  // namespace playground::game::erebus
