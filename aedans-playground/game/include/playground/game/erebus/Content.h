#pragma once
// =============================================================================
//  playground/game/erebus/Content.h — Erebus Cradle's content files
//  (../cpp/content/<kind>/<id>.cfg: missions, weapons, enemies, classes,
//  crew, ranks, armor, ships, planets), read the way the original game
//  reads them (../cpp/src/Content.cpp), so the same files drive both builds.
//  (Bounties, upgrades and cosmetics are not read yet: nothing uses them.)
//
//  THE FORMAT, one item per file, the id is the file name without ".cfg":
//    key = value            a setting (unknown keys are reported, then ignored)
//    # ...                  a comment, to the end of the line
//    1.0, 0.5, 0.2          a colour or position: commas or spaces between
//  Mission files also have a few directive lines:
//    stage <kind> [target] [n] | <text>      one leg of an expedition
//    comms <trigger> <delay> <SPEAKER> | <line>
//    scene <id> <seconds> | x,y,z | x,y,z | <caption>   a cutscene shot
//    region <style> <NAME>   wave <enemy> <count> [radius] [marsh]   boss <id> [hp]
//
//  LENIENT, LIKE THE ORIGINAL: a bad line never stops a load. It is skipped
//  (or its value ignored, keeping the default) exactly where Erebus Cradle
//  would skip it, and a ContentWarning says which file, which line and why,
//  so a typo in a content file is found by a test instead of by playing.
//  The values that come out are the original's, field for field (the
//  defaults below are its defaults).
// =============================================================================

#include "playground/core/Result.h"
#include "playground/core/Types.h"

#include <filesystem>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include <glm/vec3.hpp>

namespace playground::game::erebus {

// Something wrong in a content file. The load carries on regardless.
struct ContentWarning {
  std::string file;  // as given to the parser (a path, or a test's name for its text)
  u32 line = 0;      // 1-based; 0: the file as a whole
  std::string message;
};

// One leg of an expedition: `stage <kind> [target] [n] | <text>`.
struct MissionStage {
  std::string kind = "clear";  // clear, hold, uplink, collect, destroy, boss, champion, sequence
  i32 n = 0;
  std::string target;  // champion: which enemy
  std::string text;
};

// When a comms line goes out.
enum class CommsTrigger : u8 { Deploy, HalfCleared, WavesCleared, BossSpawn, Complete, Failed };

struct CommsBeat {
  CommsTrigger trigger = CommsTrigger::Deploy;
  std::string speaker;
  std::string line;
  f32 delay = 0.0f;  // seconds after the trigger
};

// One held camera shot: `scene <id> <seconds> | from | lookAt | caption`.
// A scene is the run of shots sharing an id, in file order.
struct CutsceneShot {
  std::string scene;
  f32 seconds = 3.0f;
  glm::vec3 from{0.0f};
  glm::vec3 lookAt{0.0f};
  std::string caption;
};

struct WaveSpawn {
  std::string enemyId;
  i32 count = 1;
  f32 radius = 20.0f;
  // `marsh`: they wait under the floor (the salt marsh) and come up out of
  // it in threes when somebody comes near (THE CAUSEWAY).
  bool marsh = false;
};

// `prop <id> <x> <z> <yaw> <size> [<half width> <half depth> <height>]`: a
// 3D model standing in an arena (app/PropModels.h; Site::props), turned
// `yaw` degrees, its longest side `size` metres; with the last three, a solid
// block that long and high where it stands (axis-aligned), so it is cover.
struct MissionProp {
  std::string id;
  f32 x = 0.0f, z = 0.0f, yawDegrees = 0.0f, size = 0.0f;
  glm::vec3 block{0.0f};  // half width, height, half depth; zero: nothing solid
};

struct MissionDef {
  std::string id, name;
  std::vector<MissionProp> props;
  // `core_model = <prop id>`: what its collect objective's items look like
  // (app/PropModels.h: flight_recorder, guidance_core, ...); "" the data core.
  std::string coreModel;
  // `sky = <id>`: a 360-degree sky (app/Skies.h: sky_kourou, sky_fog, ...)
  // in place of the zenith and horizon colours; "" those.
  std::string sky;
  // `ground = <id>`: a ground texture over its floors (app/Grounds.h: pad,
  // city, cobbles, snow, sand, clay, cave, deck); "" the floors as they are.
  std::string ground;
  std::string objective, brief, zone;
  f32 arenaSize = 80.0f;
  std::vector<WaveSpawn> waves;
  std::vector<MissionStage> stages;
  std::string bossId;  // empty: no boss
  f32 bossHpMultiplier = 1.0f;
  i32 rewardChits = 40;
  i32 rewardXp = 120;
  std::string rewardWeapon;
  std::vector<CommsBeat> comms;
  i32 campaignIndex = 0;            // `campaign = N`: the place in the route, 0 = none
  std::string campaign = "cradle";  // `track = earth|cradle`: which route
  std::string mode;                 // "", "pvp" or "world"
  i32 scoreLimit = 10;
  std::string biome;
  f32 worldHalf = 260.0f;
  i32 worldAlive = 24;
  std::string landingName;
  std::vector<std::pair<std::string, std::string>> regions;  // style, NAME
  bool shared = true;
  bool tutorial = false;
  std::string layout;  // a hand-built site (Site.h), or empty for the arena
  bool expedition = true;
  bool expeditionSet = false;
  bool startUnarmed = false;
  std::vector<CutsceneShot> scenes;
  // The look of the place.
  glm::vec3 skyZenith{0.055f, 0.070f, 0.115f};
  glm::vec3 skyHorizon{0.28f, 0.20f, 0.20f};
  glm::vec3 fogColour{0.42f, 0.30f, 0.34f};
  glm::vec3 sunColour{1.0f, 0.94f, 0.82f};
  glm::vec3 floorColour{0.31f, 0.26f, 0.21f};
  glm::vec3 ambient{0.0f};  // flat fill for a place with a roof on it
  bool ambientSet = false;
  f32 coverDensity = 1.0f;
  f32 fogDensity = 0.011f;
  f32 sunIntensity = 3.4f;

  // The shots of one scene, in order (empty if the mission has none).
  [[nodiscard]] std::vector<CutsceneShot> scene(std::string_view sceneId) const;
};

// How a weapon looks in your hands (Content.h WeaponLook): the maker picks
// the family of finishes, the id the shade and the fittings; no two weapons
// in the armoury look the same (assigned at load).
struct WeaponLook {
  glm::vec3 body{0.14f, 0.155f, 0.185f};  // the main finish
  glm::vec3 trim{0.10f, 0.11f, 0.13f};    // grip, stock, magazine
  glm::vec3 accent{0.45f, 0.90f, 1.00f};  // the lit sights and strips
  f32 metallic = 0.9f, roughness = 0.42f;
  i32 muzzle = 0;  // 0 plain, 1 brake, 2 suppressor, 3 flash hider
  i32 optic = 0;   // 0 iron sights, 1 red dot, 2 holographic, 3 short scope
  i32 under = 0;   // 0 nothing, 1 fore grip, 2 laser
  i32 mag = 0;     // 0 straight, 1 curved, 2 drum (or extended, on a pistol)
  i32 stock = 0;   // 0 solid, 1 skeleton, 2 stub
  bool band = false;
  bool slideCuts = false;
};

struct WeaponDef {
  std::string id, name;
  f32 damage = 22.0f, headshotMultiplier = 2.0f;
  f32 fireInterval = 0.11f, reloadTime = 1.6f;
  i32 magSize = 24;
  i32 reserveAmmo = 96;
  i32 cost = 0;
  i32 pellets = 1;
  f32 spread = 0.0f;
  bool pierce = false;
  f32 range = 200.0f;
  std::string shape;
  std::string rankRequired, classRequired;
  std::string source = "shop";  // shop, drop, mission, rank, bounty, rook, issue
  std::string soldBy;
  i32 tier = 1;
  std::string maker, blurb;
  WeaponLook look;  // assigned by ContentLibrary::load
  f32 projectileSpeed = 0.0f;  // 0: hitscan
  f32 gravity = 0.0f;
  f32 splash = 0.0f;
  f32 zoom = 0.0f;
  bool hasColour = false, hasAccent = false;
  glm::vec3 colour{0.0f}, accent{0.0f};
};

// content/enemies/<id>.cfg — a hostile's numbers and its look.
// How a Cyber attacks (`attack = ...` in content/enemies/<id>.cfg).
//   plain   the original: a ranged one stands and shoots, a melee one closes and swings
//   aim     raises its weapon, holds it levelled while the muzzle charges, fires (the Marauder)
//   lunge   coils, darts in, bites, springs back (the Scarab)
//   swing   hauls its arm back, steps in and brings it down; a target that
//           backed off in the wind-up is missed (the Thrall)
//   dive    climbs, swoops down at you and pulls back up; a target that
//           stepped aside is missed (the Drone)
//   track   a targeting beam follows you, lagging behind; it fires where the
//           beam is, so a target that keeps moving is missed (the Warden)
//   cannon  braces, swings the shoulder cannon round and fires a heavy shell
//           (the Colossus; `slams` adds the ground slam up close)
enum class AttackStyle : u8 { Plain, Aim, Lunge, Swing, Dive, Track, Cannon };

struct EnemyType {
  std::string id, name;
  f32 hp = 60.0f, speed = 3.0f, damage = 10.0f;
  f32 attackRange = 2.0f, attackRate = 1.2f;  // seconds between attacks
  f32 radius = 0.45f, height = 1.8f;
  glm::vec3 colour{0.55f, 0.58f, 0.5f};
  glm::vec3 glow{0.6f, 0.85f, 1.0f};
  bool ranged = false;
  bool flying = false;     // hovers; a different body
  bool elite = false;      // the heavier build
  bool structure = false;  // a thing to shoot (a tap, a mast): never moves or attacks
  AttackStyle attack = AttackStyle::Plain;
  bool takesCover = false;  // in range, it hides behind a crate and peeks out to shoot
  bool climbs = false;      // goes up and over cover and low walls rather than round them
  bool slams = false;       // up close, raises both arms and smashes the ground: a shockwave
  f32 xp = 20.0f;
};

// content/classes/<id>.cfg — a doctrine: chosen when a record is made.
enum class AbilityKind : u8 { Barrier, Breach, Phase };
struct ClassDef {
  std::string id, name, role, tagline;
  glm::vec3 accent{0.85f, 0.95f, 1.0f};
  std::string weaponId;  // the doctrine's weapon (on the armoury bench in HOME)
  AbilityKind ability = AbilityKind::Phase;
  std::string abilityName = "PHASE STEP";
  std::string abilityDesc;
  f32 abilityCooldown = 10.0f;
  std::string perkName, perk;
  f32 hp = 100.0f;
  f32 damageReduction = 0.0f;
};

// content/crew/<id>.cfg — a person in a hub, and what their counter offers.
enum class CrewShop : u8 { None, Gear, Route, Contracts, Upgrades, Appraisal, Shipyard };
struct CrewDef {
  std::string id, name, title, line;
  glm::vec3 colour{0.8f, 0.9f, 1.0f};
  glm::vec3 position{0.0f};
  f32 facingDegrees = 0.0f;
  std::string station = "cradle";  // "cradle" or "kourou"
  CrewShop shop = CrewShop::None;
  bool desk = true;    // a lit counter in front of them
  bool board = false;  // ...and a wall of slates behind (a contracts post)
  std::vector<std::string> say;    // `say | <line>`
  std::vector<std::string> stock;  // what their counter carries (empty: everything)
  std::string serviceName;
};

// content/ranks/<id>.cfg — one rung of the career ladder.
struct RankDef {
  std::string id, name;
  i32 xp = 0;       // career experience this rank starts at
  i32 stipend = 0;  // paid once, on promotion
  std::string blurb, unlock;
  std::string gate;         // "campaign": experience alone cannot reach it
  std::string grantWeapon;  // handed over on reaching it
};

// content/armor/<id>.cfg
struct ArmorDef {
  std::string id, name;
  f32 hpBonus = 0.0f;
  f32 damageReduction = 0.0f;
  i32 cost = 0;
  std::string rankRequired;
};

// content/ships/<id>.cfg
struct ShipDef {
  std::string id, name, blurb;
  i32 cost = 0;
  std::string rankRequired;
  bool starter = false;
  f32 speed = 900.0f, boost = 2.6f, handling = 1.6f, reach = 4500.0f;
  glm::vec3 colour{0.6f, 0.85f, 1.0f};
};

// content/planets/<id>.cfg — somewhere to fly in open space.
struct PlanetDef {
  std::string id, name;
  glm::vec3 position{0.0f};
  f32 radius = 200.0f;
  glm::vec3 colour{0.55f, 0.5f, 0.45f};
  glm::vec3 colour2{0.35f, 0.33f, 0.30f};
  f32 capExtent = 0.0f;
  std::string missionId;
  bool station = false;
  std::string hub;
};

// One file's text -> a definition. `file` only names it in warnings.
[[nodiscard]] MissionDef parseMission(std::string_view id, std::string_view text, std::string_view file,
                                      std::vector<ContentWarning>& warnings);
[[nodiscard]] WeaponDef parseWeapon(std::string_view id, std::string_view text, std::string_view file,
                                    std::vector<ContentWarning>& warnings);

[[nodiscard]] EnemyType parseEnemy(std::string_view id, std::string_view text, std::string_view file,
                                   std::vector<ContentWarning>& warnings);
[[nodiscard]] ClassDef parseClass(std::string_view id, std::string_view text, std::string_view file,
                                  std::vector<ContentWarning>& warnings);
[[nodiscard]] CrewDef parseCrew(std::string_view id, std::string_view text, std::string_view file,
                                std::vector<ContentWarning>& warnings);
[[nodiscard]] RankDef parseRank(std::string_view id, std::string_view text, std::string_view file,
                                std::vector<ContentWarning>& warnings);
[[nodiscard]] ArmorDef parseArmor(std::string_view id, std::string_view text, std::string_view file,
                                  std::vector<ContentWarning>& warnings);
[[nodiscard]] ShipDef parseShip(std::string_view id, std::string_view text, std::string_view file,
                                std::vector<ContentWarning>& warnings);
[[nodiscard]] PlanetDef parsePlanet(std::string_view id, std::string_view text, std::string_view file,
                                    std::vector<ContentWarning>& warnings);

// content/bounties/<id>.cfg — a job one particular person gives you,
// carried across missions and turned in to them (../cpp/src/Content.h).
//   kills any hostile; kills_of one archetype (target); headshots;
//   weapon_kills with one silhouette (target); ability uses; clear and
//   flawless a mission (target) or any.
enum class BountyGoal : u8 { Kills, KillsOf, Headshots, WeaponKills, Ability, Clear, Flawless };
struct BountyDef {
  std::string id, name, giver, blurb;
  BountyGoal goal = BountyGoal::Kills;
  std::string target;
  i32 count = 10;
  i32 rewardChits = 100;
  i32 rewardXp = 200;
  std::string rewardItem;  // "weapon:<id>", "armor:<id>" or "cosmetic:<id>"
  std::string rankRequired;
  bool repeatable = false;
};

// content/upgrades/<id>.cfg — a permanent improvement sold by one person;
// `amount` is a fraction for the multiplying stats, flat for hp and harness.
enum class UpgradeStat : u8 { Reload, Reserve, Spread, Hp, Harness, Xp, AbilityCooldown };
struct UpgradeDef {
  std::string id, name, giver, blurb;
  UpgradeStat stat = UpgradeStat::Reload;
  f32 amount = 0.1f;
  i32 cost = 200;
  std::string rankRequired;
  std::string prerequisite;  // `requires =`
};

// content/cosmetics/<id>.cfg — a shader: the HUD's accent colour.
struct CosmeticDef {
  std::string id, name;
  glm::vec3 accent{0.85f, 0.95f, 1.0f};
  i32 cost = 0;
  std::string rankRequired;
};

// Gives every weapon its look, each one different (Content.cpp assignLooks).
void assignWeaponLooks(std::vector<WeaponDef>& weapons);
// The look as a key: two weapons with the same key look the same.
[[nodiscard]] std::string weaponLookKey(const WeaponDef& w);

[[nodiscard]] BountyDef parseBounty(std::string_view id, std::string_view text, std::string_view file,
                                    std::vector<ContentWarning>& warnings);
[[nodiscard]] UpgradeDef parseUpgrade(std::string_view id, std::string_view text, std::string_view file,
                                      std::vector<ContentWarning>& warnings);
[[nodiscard]] CosmeticDef parseCosmetic(std::string_view id, std::string_view text, std::string_view file,
                                        std::vector<ContentWarning>& warnings);

// Everything under a content directory, each kind sorted by id (ranks by
// experience: the ladder). Missions and weapons must be there; the other
// folders may be missing (an older content tree), and are then empty.
class ContentLibrary {
 public:
  // Fails only if `root` is not a directory or a file cannot be read;
  // problems inside files are warnings().
  [[nodiscard]] static Result<ContentLibrary> load(const std::filesystem::path& root);

  [[nodiscard]] const std::vector<MissionDef>& missions() const noexcept { return missions_; }
  [[nodiscard]] const std::vector<WeaponDef>& weapons() const noexcept { return weapons_; }
  [[nodiscard]] const std::vector<ContentWarning>& warnings() const noexcept { return warnings_; }
  [[nodiscard]] const MissionDef* mission(std::string_view id) const noexcept;
  [[nodiscard]] const WeaponDef* weapon(std::string_view id) const noexcept;
  [[nodiscard]] const EnemyType* enemy(std::string_view id) const noexcept;
  [[nodiscard]] const ClassDef* playerClass(std::string_view id) const noexcept;
  [[nodiscard]] const CrewDef* crew(std::string_view id) const noexcept;
  [[nodiscard]] const RankDef* rank(std::string_view id) const noexcept;
  [[nodiscard]] const ArmorDef* armor(std::string_view id) const noexcept;
  [[nodiscard]] const ShipDef* ship(std::string_view id) const noexcept;
  [[nodiscard]] const PlanetDef* planet(std::string_view id) const noexcept;
  [[nodiscard]] const BountyDef* bounty(std::string_view id) const noexcept;
  [[nodiscard]] const UpgradeDef* upgrade(std::string_view id) const noexcept;
  [[nodiscard]] const CosmeticDef* cosmetic(std::string_view id) const noexcept;
  [[nodiscard]] const std::vector<BountyDef>& bounties() const noexcept { return bounties_; }
  [[nodiscard]] const std::vector<UpgradeDef>& upgrades() const noexcept { return upgrades_; }
  [[nodiscard]] const std::vector<CosmeticDef>& cosmetics() const noexcept { return cosmetics_; }
  // One person's bounties or upgrades, by id ("" everyone's).
  [[nodiscard]] std::vector<std::string> bountyIds(std::string_view giver = {}) const;
  [[nodiscard]] std::vector<std::string> upgradeIds(std::string_view giver = {}) const;
  // Every ship, cheapest first (the shipyard's ladder).
  [[nodiscard]] std::vector<std::string> shipIds() const;

  [[nodiscard]] const std::vector<EnemyType>& enemies() const noexcept { return enemies_; }
  [[nodiscard]] const std::vector<ClassDef>& classes() const noexcept { return classes_; }
  [[nodiscard]] const std::vector<CrewDef>& crew() const noexcept { return crew_; }
  [[nodiscard]] const std::vector<ArmorDef>& armor() const noexcept { return armor_; }
  [[nodiscard]] const std::vector<ShipDef>& ships() const noexcept { return ships_; }
  [[nodiscard]] const std::vector<PlanetDef>& planets() const noexcept { return planets_; }
  // The ladder, lowest first.
  [[nodiscard]] const std::vector<RankDef>& ranks() const noexcept { return ranks_; }
  // The rung `xp` puts you on (an index into ranks()), or -1 with no ladder.
  [[nodiscard]] i32 rankIndexForXp(i32 xp) const noexcept;
  // Whether `rankId` is reached at `xp`. Unknown or empty: no requirement.
  [[nodiscard]] bool rankReached(std::string_view rankId, i32 xp) const noexcept;
  // The people standing in one hub ("kourou", "cradle"), by id.
  [[nodiscard]] std::vector<const CrewDef*> crewAt(std::string_view station) const;
  // The tracks in the order a record meets them: earth, then the ark
  // ("cradle"), then any other; only tracks some mission is on.
  [[nodiscard]] std::vector<std::string> campaignTracks() const;
  // The campaign missions on `track` (all tracks if empty) in story order.
  [[nodiscard]] std::vector<std::string> campaignIds(std::string_view track = {}) const;

 private:
  std::vector<MissionDef> missions_;
  std::vector<WeaponDef> weapons_;
  std::vector<EnemyType> enemies_;
  std::vector<ClassDef> classes_;
  std::vector<CrewDef> crew_;
  std::vector<RankDef> ranks_;
  std::vector<ArmorDef> armor_;
  std::vector<ShipDef> ships_;
  std::vector<PlanetDef> planets_;
  std::vector<BountyDef> bounties_;
  std::vector<UpgradeDef> upgrades_;
  std::vector<CosmeticDef> cosmetics_;
  std::vector<ContentWarning> warnings_;
};

}  // namespace playground::game::erebus
