#pragma once
// =============================================================================
//  playground/game/erebus/Content.h — Erebus Cradle's mission and weapon
//  files (../cpp/content/{missions,weapons}/<id>.cfg), read the way the
//  original game reads them (../cpp/src/Content.cpp), so the same files
//  drive both builds.
//
//  THE FORMAT, one item per file, the id is the file name without ".cfg":
//    key = value            a setting (unknown keys are reported, then ignored)
//    # ...                  a comment, to the end of the line
//    1.0, 0.5, 0.2          a colour or position: commas or spaces between
//  Mission files also have a few directive lines:
//    stage <kind> [target] [n] | <text>      one leg of an expedition
//    comms <trigger> <delay> <SPEAKER> | <line>
//    scene <id> <seconds> | x,y,z | x,y,z | <caption>   a cutscene shot
//    region <style> <NAME>   wave <enemy> <count> [radius]   boss <id> [hp]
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
};

struct MissionDef {
  std::string id, name;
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
  f32 projectileSpeed = 0.0f;  // 0: hitscan
  f32 gravity = 0.0f;
  f32 splash = 0.0f;
  f32 zoom = 0.0f;
  bool hasColour = false, hasAccent = false;
  glm::vec3 colour{0.0f}, accent{0.0f};
};

// One file's text -> a definition. `file` only names it in warnings.
[[nodiscard]] MissionDef parseMission(std::string_view id, std::string_view text, std::string_view file,
                                      std::vector<ContentWarning>& warnings);
[[nodiscard]] WeaponDef parseWeapon(std::string_view id, std::string_view text, std::string_view file,
                                    std::vector<ContentWarning>& warnings);

// Every mission and weapon under a content directory (its missions/ and
// weapons/ folders), sorted by id.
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

 private:
  std::vector<MissionDef> missions_;
  std::vector<WeaponDef> weapons_;
  std::vector<ContentWarning> warnings_;
};

}  // namespace playground::game::erebus
