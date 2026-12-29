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
//  Hand-built: "home" (Mission 1, tutorial_earth.cfg), your house on the
//  night the Cybers reach your street; and the station "kourou", the
//  Division hideout where a record spends the Earth programme. Their
//  numbers are the original's, box for box.
//
//  Built from the mission file (buildMissionSite picks, as Game::init):
//    - an EXPEDITION (every campaign mission without a layout): five or six
//      walled areas in a zig-zag, joined by corridors, each one leg of the
//      mission (a MissionStage: clear, hold, uplink, collect, destroy,
//      champion, sequence or boss) with its encounter asleep until you walk
//      in, resupply at its door, and the route ending at the origin;
//    - an ARENA (a side contract): one walled field with scattered cover,
//      the mission's waves on rings round the middle.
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
  bool terrain = false;        // an arena's floor: the Terrain surface, not Armour
  f32 anisotropy = 0.0f;       // brushed plate (DrawItem::anisoStrength)
  // Part of a prop (Site::props[prop]): drawn as that prop's 3D model where
  // the game has one, and as this box where it has not. It collides either way.
  i32 prop = -1;
};

// A piece of furniture or kit with a 3D model (app/PropModels.h): a crew
// counter, a notice board, a crate stack. The boxes it stands in for name it
// (Part::prop); a prop no box names is only drawn when its model is there.
struct SiteProp {
  std::string id;                // the model's folder: "crew_counter", "crate_stack", ...
  glm::vec3 position{0.0f};      // where it stands (the middle of its footprint, on the floor)
  f32 yawDegrees = 0.0f;         // turns its front (+z as modelled) about up, as glm::rotate does
  f32 size = 0.0f;               // its longest side, metres (0: as modelled)
  bool castsShadow = true;       // small furniture does not: shadows cost a second draw
  glm::vec3 fit{0.0f};           // > 0: stretched to fill this box (x, up, z in its own turn), not sized by `size`
  bool many = false;             // scenery repeated many times over: drawn from its lightest copy
};

// Hands the parts from `first` on (in `parts`, a builder's or the site's) to
// a new prop: drawn as its model where there is one.
struct Site;
void dressAsProp(Site& site, std::vector<Part>& parts, usize first, SiteProp prop);

// A model to dress plain boxes with, and its size as modelled (x along, up,
// z through, its front to +z).
struct SceneryModel {
  std::string_view id;
  glm::vec3 size{0.0f};
};
// Box `part` of the site as `model` laid along its long side in pieces about
// the model's length, each stretched to fill its share, fronts toward
// `facing` (a wall's inside). The box still collides; the models draw it.
void layPropAlong(Site& s, usize part, const SceneryModel& model, glm::vec3 facing, bool castsShadow);
// Box `part` (with the `count` - 1 after it, as one) as `model` stretched to
// fill it whole, turned a quarter if that stretches it less.
void fitPropTo(Site& s, usize part, const SceneryModel& model, bool castsShadow, usize count = 1);
// The same for boxes still in a builder's `parts` (moved into the site later).
void fitPropTo(Site& s, std::vector<Part>& parts, usize part, const SceneryModel& model, bool castsShadow,
               usize count = 1);
// A built place's walls (tall thin boxes) as `wall` pieces, its posts as
// `pillar`s (either may have no id: those stay boxes).
void dressLayoutWalls(Site& s, const SceneryModel& wall, const SceneryModel& pillar, const SceneryModel& railing = {});
// Boxes `first` .. `first + count` of `parts`, as one, as `model` stretched
// to fill them, its front (+z as modelled) turned to `yawDegrees` (0, 90,
// 180 or 270): furniture against a wall, a flight of stairs.
void fitPropFacing(Site& s, std::vector<Part>& parts, usize first, usize count, std::string_view id, f32 yawDegrees,
                   bool castsShadow = true);
// A steady number from a place: the same box always gets the same look.
[[nodiscard]] u32 placeHash(glm::vec3 p) noexcept;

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
  bool marsh = false;  // under the marsh till its encounter wakes or somebody comes near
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
  bool needsClear = false;  // ends when every hostile (of clearGroup, if set) is gone
  std::string clearGroup;   // with needsClear or sequence: which group
  bool needsBoss = false;   // ends when the mission's boss has come and fallen
  // A clock that runs only while a player stands in the zone: HOLD is a wide
  // ring kept against reinforcements, UPLINK a point you stand on.
  enum class Timed : u8 { None, Hold, Uplink };
  Timed timed = Timed::None;
  f32 seconds = 0.0f;
  glm::vec3 zone{0.0f};
  f32 zoneRadius = 0.0f;
  std::string collectGroup;  // every core of this group picked up
  // While a timed or sequence objective runs, more of these keep coming,
  // from the edges of the area, into reinforceGroup.
  std::vector<std::string> reinforce;
  glm::vec3 areaMin{0.0f}, areaMax{0.0f};
  std::string reinforceGroup;
  bool champion = false;  // one named heavy: its health on the objective line
  bool sequence = false;  // the taps break in the order they sing, or all come back
};

// A data core to pick up, for a collect objective.
struct SiteCore {
  glm::vec3 position{0.0f};
  std::string group;
};

// One area of an expedition, in route order, with its doorways: the
// waypoint walks you through the doors instead of through a wall.
struct SiteArea {
  std::string name;
  glm::vec3 min{0.0f}, max{0.0f};
  glm::vec3 entry{0.0f}, exit{0.0f};
  bool hasEntry = false, hasExit = false;
};

// A lit fixture of a timed objective (the ring you hold, the uplink's
// mast): drawn, not solid, lit while that objective is the one running.
struct SiteMarker {
  glm::vec3 min{0.0f}, max{0.0f};
  glm::vec3 colour{1.0f};
  usize objective = 0;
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

// A named part of a planet's open world (World.h WorldRegion): shown when
// you walk into it.
struct SiteRegion {
  std::string name, style;
  glm::vec3 centre{0.0f};
  f32 radius = 40.0f;
};

struct Site {
  std::vector<Part> parts;
  std::vector<SiteProp> props;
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

  // ---- an expedition's or an arena's
  std::vector<SiteArea> areas;
  std::vector<glm::vec3> ammoCaches, medkits;  // resupply set down along the route
  std::vector<SiteCore> cores;
  std::vector<SiteMarker> markers;
  // The mission's waves are already placed, area by area (an expedition);
  // otherwise they spawn on rings round the middle (an arena).
  bool consumesWaves = false;
  bool arena = false;
  f32 arenaHalf = 0.0f;  // an arena's: half its side
  // Where the boss appears, and the trigger it waits on (its arena).
  bool hasBossSpawn = false;
  glm::vec3 bossSpawn{0.0f};
  std::string bossWaitsOn;

  // ---- a planet's open world (mode = world; OpenWorld.h): no end, no
  // objectives, Cybers turning up near whoever is about. arenaHalf is where
  // the cliffs stand.
  bool openWorld = false;
  std::vector<SiteRegion> regions;       // [0] the landing ground in the middle
  std::vector<glm::vec3> landingZones;   // where you come down, and get back up
};

struct CrewDef;  // Content.h
// Lays out the station's crew posts (Station.cpp buildPosts): a counter
// with a lit front edge in front of each person who keeps a desk, a board
// of slates behind a contracts post; and a terminal for each person.
void addCrewPosts(Site& site, std::span<const CrewDef* const> crew);

// The site a mission's `layout` names ("home", or its old name
// "kourou_block_d"); empty for a layout this port does not have yet.
[[nodiscard]] std::optional<Site> buildSite(std::string_view layout);

struct MissionDef;  // Content.h
// A campaign mission's expedition (Sites.cpp buildExpedition), from its
// waves, stages, size, cover, zone and boss. The same mission always gives
// the same route (the layout is seeded from its id).
[[nodiscard]] Site buildExpedition(const MissionDef& mission);
// A side contract's arena (Level::build): a walled field `arenaSize` across
// with cover scattered by `coverDensity`, kept clear of the middle.
[[nodiscard]] Site buildArena(const MissionDef& mission);
// Whichever the mission is (Game::init): its layout, an expedition, or an
// arena; or one of Stations.h's (the Cradle, a planet's open world). Empty
// for a layout this port lacks.
[[nodiscard]] std::optional<Site> buildMissionSite(const MissionDef& mission);
// Whether buildMissionSite would build this mission (cheaply: without building it).
[[nodiscard]] bool siteAvailable(const MissionDef& mission) noexcept;
// Whether buildMissionSite makes an expedition of this mission.
[[nodiscard]] bool isExpedition(const MissionDef& mission) noexcept;
// Where wave `index` of `total` stands on a ring of `radius` (Level::spawnPoint).
[[nodiscard]] glm::vec3 arenaSpawnPoint(const Site& site, i32 index, i32 total, f32 radius) noexcept;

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
