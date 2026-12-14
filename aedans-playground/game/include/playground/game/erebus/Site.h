#pragma once
// =============================================================================
//  playground/game/erebus/Site.h — Erebus Cradle's hand-built places
//  (../cpp/src/Site.h, Sites.cpp, Level.h).
//
//  A site is a list of axis-aligned boxes (Parts), each a tint and a few
//  surface numbers, plus where the player starts and the named trigger
//  boxes, pickups, hostiles and objectives that make it a mission. A
//  mission file picks one with `layout = <name>`.
//
//  Ported so far: "home" (Mission 1, tutorial_earth.cfg), your house on the
//  night the Cybers reach your street; and the station "kourou", the
//  Division hideout where a record spends the Earth programme. Their
//  numbers are the original's, box for box.
//
//  Collision is the original's too: every solid part is a box you cannot
//  walk through, anything no higher than kStepHeight above your feet is a
//  step you walk up, and the ground plane at floorY holds you up anywhere
//  (siteColliders() lists the boxes; wallAt() is the wall-run probe).
// =============================================================================

#include "playground/core/Types.h"

#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <vector>

#include <glm/vec3.hpp>

namespace playground::game::erebus {

// What a character can step up onto without jumping (Level::kStepHeight).
inline constexpr f32 kStepHeight = 0.45f;

// One box of a site (Level::Part).
struct Part {
  glm::vec3 min{0.0f}, max{0.0f};
  glm::vec3 tint{0.5f};
  f32 metallic = 0.3f, roughness = 0.6f, wear = 0.8f;
  bool emissive = false;  // a light: unlit, glows tint * emissiveIntensity
  f32 emissiveIntensity = 2.0f;
  bool solid = true;  // collides
  bool castShadow = true;
};

// A box that fires once when the player walks into it.
struct SiteTrigger {
  std::string id;
  glm::vec3 min{0.0f}, max{0.0f};
};

// Somebody waiting: asleep until the trigger `wakeOn` fires.
struct SiteHostile {
  std::string enemyId;
  glm::vec3 position{0.0f};
  std::string wakeOn;
  std::string group;
};

// A weapon lying there to pick up. "@issued" means the doctrine's own weapon.
struct WeaponDrop {
  std::string weaponId;
  glm::vec3 position{0.0f};
  std::string note;  // shown for a moment on pickup
};

struct SiteObjective {
  std::string text;  // "GET UP"
  std::string hint;  // "W A S D OR THE ARROW KEYS TO MOVE"
  std::string trigger;  // the trigger box that ends it, or empty
  bool needsClear = false;  // ends when every awake hostile is down
};

// Somewhere to walk up to and press E (Station::Terminal, or a crew
// member's counter): it opens the hub on what that place offers.
struct SiteTerminal {
  std::string id;       // "pad", or the crew member's id
  std::string name;     // "THE PAD", "HALE"
  std::string line;     // "Out to the flight line.", or their title
  glm::vec3 position{0.0f};
  glm::vec3 colour{0.6f, 0.9f, 1.0f};
  bool crew = false;    // a person behind a counter
  f32 facingDegrees = 0.0f;
};

struct Site {
  std::vector<Part> parts;
  glm::vec3 playerSpawn{0.0f};  // feet
  f32 playerYawDegrees = 0.0f;  // 0 looks down +X, 90 down +Z
  f32 floorY = 0.0f;            // the ground plane under everything
  std::vector<SiteTrigger> triggers;
  std::vector<SiteHostile> hostiles;
  std::vector<WeaponDrop> drops;
  std::vector<SiteObjective> objectives;
  // A station: no objectives and nothing to finish, just places to go to.
  bool station = false;
  std::string title, subtitle;  // "DIVISION HIDEOUT"
  std::vector<SiteTerminal> terminals;
  glm::vec3 sunDirection{0.0f};  // zero: the mission scene's own
};

struct CrewDef;  // Content.h
// Lays out the station's crew posts (Station.cpp buildPosts): a counter
// with a lit front edge in front of each person who keeps a desk, a board
// of slates behind a contracts post; and a terminal for each person.
void addCrewPosts(Site& site, std::span<const CrewDef* const> crew);

// The site a mission's `layout` names ("home", or its old name
// "kourou_block_d"); empty for a layout this port does not have yet.
[[nodiscard]] std::optional<Site> buildSite(std::string_view layout);

// An axis-aligned solid box (Level::Collider).
struct Collider {
  glm::vec3 min{0.0f}, max{0.0f};
};

// The solid parts, as boxes.
[[nodiscard]] std::vector<Collider> siteColliders(const Site& site);

// Whether `point` is inside a solid box, and if so the outward normal of the
// box face nearest it, on x or z (Level::wallAt: what a wall run sticks to).
[[nodiscard]] bool wallAt(std::span<const Collider> colliders, glm::vec3 point, glm::vec3& normalOut) noexcept;

}  // namespace playground::game::erebus
