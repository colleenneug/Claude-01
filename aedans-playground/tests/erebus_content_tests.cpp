// Erebus Cradle's content on this engine, with no window and no GPU:
//   - the .cfg parser, on every mission and weapon file the game ships
//     (EREBUS_CONTENT_DIR: ../cpp/content), and on broken text;
//   - Mission 1 (tutorial_earth.cfg) read value for value;
//   - the HOME site: its boxes, triggers and pickups, its boxes as mesh
//     instances in the procedural materials, its lamps;
//   - a mission's scene lines as an engine cutscene (cuts included), and
//     that cutscene through the JSON cutscene format and back.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/Cutscenes.h"
#include "playground/game/erebus/Site.h"
#include "playground/game/erebus/SiteRender.h"

#include <algorithm>
#include <cmath>
#include <set>
#include <string>

#include <glm/geometric.hpp>

using namespace playground;
using namespace playground::game::erebus;

namespace {

const ContentLibrary& library() {
  static const ContentLibrary loaded = [] {
    auto result = ContentLibrary::load(EREBUS_CONTENT_DIR);
    REQUIRE_MESSAGE(result.has_value(), "content not found at " EREBUS_CONTENT_DIR);
    return std::move(*result);
  }();
  return loaded;
}

bool closeTo(glm::vec3 a, glm::vec3 b, f32 tolerance = 1e-5f) { return glm::length(a - b) <= tolerance; }

const MissionDef& mission1() {
  const MissionDef* m = library().mission("tutorial_earth");
  REQUIRE(m != nullptr);
  return *m;
}

}  // namespace

// ---------------------------------------------------------------- content

TEST_CASE("the rest of the content: enemies, doctrines, crew, ranks, armour, ships, planets") {
  const ContentLibrary& lib = library();
  // Checked line-for-line against the original's own parser (a dump of
  // every field from both: identical); these are spot checks of that.
  CHECK(lib.enemies().size() == 11);
  CHECK(lib.classes().size() == 3);
  CHECK(lib.crew().size() == 11);
  CHECK(lib.ranks().size() == 11);
  CHECK(lib.armor().size() == 5);
  CHECK(lib.ships().size() == 4);
  CHECK(lib.planets().size() == 6);

  const EnemyType* thrall = lib.enemy("thrall");
  REQUIRE(thrall != nullptr);
  CHECK(thrall->name == "Cyber Thrall");
  CHECK(thrall->hp == doctest::Approx(85.0f));
  CHECK(thrall->attackRate == doctest::Approx(1.4f));
  CHECK_FALSE(thrall->ranged);
  CHECK(closeTo(thrall->glow, {1.0f, 0.48f, 0.69f}));

  const ClassDef* bulwark = lib.playerClass("bulwark");
  REQUIRE(bulwark != nullptr);
  CHECK(bulwark->weaponId == "maul_12");
  CHECK(bulwark->ability == AbilityKind::Barrier);
  CHECK(bulwark->hp == doctest::Approx(124.0f));
  CHECK(bulwark->damageReduction == doctest::Approx(0.22f));
  // The specials recharge 10x slower than they first did (16, 14 and 10 s).
  CHECK(bulwark->abilityCooldown == doctest::Approx(160.0f));
  REQUIRE(lib.playerClass("oracle") != nullptr);
  CHECK(lib.playerClass("oracle")->abilityCooldown == doctest::Approx(140.0f));
  REQUIRE(lib.playerClass("wraith") != nullptr);
  CHECK(lib.playerClass("wraith")->abilityCooldown == doctest::Approx(100.0f));

  const CrewDef* hale = lib.crew("hale");
  REQUIRE(hale != nullptr);
  CHECK(hale->station == "kourou");
  CHECK(hale->shop == CrewShop::Route);
  CHECK(hale->stock == std::vector<std::string>{"track:earth"});
  CHECK(hale->say.size() == 3);
  CHECK(lib.crewAt("kourou").size() == 5);

  // The ladder climbs, and experience finds the right rung.
  for (usize i = 1; i < lib.ranks().size(); ++i) CHECK(lib.ranks()[i - 1].xp <= lib.ranks()[i].xp);
  CHECK(lib.rankIndexForXp(0) == 0);
  CHECK(lib.rankIndexForXp(1'000'000) == static_cast<i32>(lib.ranks().size()) - 1);
  CHECK(lib.rankReached("", 0));
  CHECK(lib.rankReached("no_such_rank", 0));

  // The campaign: Earth first, HOME first on it.
  CHECK(lib.campaignTracks() == std::vector<std::string>{"earth", "cradle"});
  const std::vector<std::string> earth = lib.campaignIds("earth");
  REQUIRE(earth.size() == 8);
  CHECK(earth.front() == "tutorial_earth");
  CHECK(earth[1] == "earth_range");
  CHECK(lib.campaignIds().front() == "tutorial_earth");
}


TEST_CASE("every mission and weapon file Erebus Cradle ships parses, with no warnings") {
  const ContentLibrary& lib = library();
  CHECK(lib.missions().size() == 36);
  CHECK(lib.weapons().size() == 125);
  for (const ContentWarning& w : lib.warnings()) MESSAGE(w.file << ":" << w.line << ": " << w.message);
  CHECK(lib.warnings().empty());
  // Ids are the file names, sorted and unique, and every one can be found.
  std::set<std::string> ids;
  for (const MissionDef& m : lib.missions()) {
    CHECK(ids.insert("m:" + m.id).second);
    CHECK(lib.mission(m.id) == &m);
    CHECK_FALSE(m.name.empty());
  }
  for (const WeaponDef& w : lib.weapons()) {
    CHECK(ids.insert("w:" + w.id).second);
    CHECK(lib.weapon(w.id) == &w);
    CHECK(w.pellets >= 1);
    CHECK(w.tier >= 1);
    CHECK(w.damage > 0.0f);
  }
  CHECK(lib.mission("no_such_mission") == nullptr);
  CHECK(lib.weapon("") == nullptr);
}

TEST_CASE("every mission's references resolve: reward weapons, comms lines, scenes") {
  const ContentLibrary& lib = library();
  usize scenes = 0, comms = 0;
  for (const MissionDef& m : lib.missions()) {
    if (!m.rewardWeapon.empty()) CHECK_MESSAGE(lib.weapon(m.rewardWeapon) != nullptr, m.id << " -> " << m.rewardWeapon);
    for (const CommsBeat& beat : m.comms) {
      CHECK_FALSE(beat.line.empty());
      CHECK(beat.delay >= 0.0f);
    }
    for (const CutsceneShot& shot : m.scenes) CHECK(shot.seconds > 0.0f);
    scenes += m.scenes.size();
    comms += m.comms.size();
  }
  CHECK(scenes > 0);
  CHECK(comms > 0);
}

TEST_CASE("Mission 1, HOME (tutorial_earth.cfg), reads value for value") {
  const MissionDef& m = mission1();
  CHECK(m.name == "HOME");
  CHECK(m.objective == "Get out of the house and reach the Division ship.");
  CHECK(m.campaign == "earth");
  CHECK(m.campaignIndex == 1);
  CHECK(m.tutorial);
  CHECK(m.layout == "home");
  CHECK(m.startUnarmed);
  CHECK(m.rewardChits == 40);
  CHECK(m.rewardXp == 160);
  CHECK(closeTo(m.floorColour, {0.21f, 0.21f, 0.23f}));
  CHECK(closeTo(m.skyZenith, {0.10f, 0.08f, 0.09f}));
  CHECK(closeTo(m.skyHorizon, {0.56f, 0.32f, 0.20f}));
  CHECK(closeTo(m.fogColour, {0.32f, 0.24f, 0.21f}));
  CHECK(m.fogDensity == doctest::Approx(0.010f));
  CHECK(m.ambientSet);
  CHECK(closeTo(m.ambient, {0.145f, 0.145f, 0.168f}));
  CHECK(closeTo(m.sunColour, {1.00f, 0.70f, 0.48f}));
  CHECK(m.sunIntensity == doctest::Approx(3.0f));
  // Untouched settings keep Erebus Cradle's defaults.
  CHECK(m.arenaSize == 80.0f);
  CHECK(m.coverDensity == 1.0f);
  CHECK(m.bossId.empty());

  CHECK(m.scene("wake").size() == 3);
  CHECK(m.scene("outside").size() == 4);
  CHECK(m.scene("complete").size() == 3);
  CHECK(m.scenes.size() == 10);
  const CutsceneShot& first = m.scenes.front();
  CHECK(first.scene == "wake");
  CHECK(first.seconds == doctest::Approx(3.4f));
  CHECK(closeTo(first.from, {-1.2f, 0.45f, -26.2f}));
  CHECK(closeTo(first.lookAt, {-1.2f, 1.9f, -25.0f}));
  CHECK(first.caption == "Three days ago the Earth was fine.");

  REQUIRE(m.comms.size() == 10);
  const auto count = [&](CommsTrigger t) {
    return std::count_if(m.comms.begin(), m.comms.end(), [&](const CommsBeat& b) { return b.trigger == t; });
  };
  CHECK(count(CommsTrigger::Deploy) == 6);
  CHECK(count(CommsTrigger::Complete) == 3);
  CHECK(count(CommsTrigger::Failed) == 1);
  CHECK(m.comms[0].speaker == "DIVISION");
  CHECK(m.comms[0].delay == doctest::Approx(1.0f));
  CHECK(m.comms[0].line == "This is the Division. If you can hear this, you are not alone.");
  CHECK(m.comms[8].speaker == "MARCHEVA");
}

TEST_CASE("weapons read value for value: the sidearm and a shotgun's pellets") {
  const WeaponDef* sidearm = library().weapon("sidearm");
  REQUIRE(sidearm != nullptr);
  CHECK(sidearm->name == "Service Sidearm");
  CHECK(sidearm->magSize == 12);
  const WeaponDef* maul = library().weapon("maul_12");
  REQUIRE(maul != nullptr);
  CHECK(maul->pellets > 1);
  CHECK(maul->spread > 0.0f);
}

TEST_CASE("the parser: comments, both vector spellings, directives and defaults") {
  std::vector<ContentWarning> warnings;
  const MissionDef m = parseMission("probe", R"(# a whole-line comment
name = PROBE   # and one after a value
sky_zenith = 0.1, 0.2, 0.3
sky_horizon = 0.4 0.5 0.6
fog_density = 0.02
stage champion warden 2 | THE WARDEN
stage hold 30 | HOLD
comms half 2.5 FIRST WATCH | Halfway there.
scene intro 2 | 1,2,3 | 4 5 6 | A caption | with a bar
region ice  THE LONG SHELF
wave scarab 6 14
boss conductor 2.5
expedition = false
)",
                                    "probe.cfg", warnings);
  CHECK(warnings.empty());
  CHECK(m.id == "probe");
  CHECK(m.name == "PROBE");
  CHECK(closeTo(m.skyZenith, {0.1f, 0.2f, 0.3f}));
  CHECK(closeTo(m.skyHorizon, {0.4f, 0.5f, 0.6f}));
  CHECK(m.fogDensity == doctest::Approx(0.02f));
  REQUIRE(m.stages.size() == 2);
  CHECK(m.stages[0].kind == "champion");
  CHECK(m.stages[0].target == "warden");
  CHECK(m.stages[0].n == 2);
  CHECK(m.stages[0].text == "THE WARDEN");
  CHECK(m.stages[1].n == 30);
  REQUIRE(m.comms.size() == 1);
  CHECK(m.comms[0].trigger == CommsTrigger::HalfCleared);
  CHECK(m.comms[0].speaker == "FIRST WATCH");
  CHECK(m.comms[0].delay == doctest::Approx(2.5f));
  REQUIRE(m.scenes.size() == 1);
  CHECK(closeTo(m.scenes[0].from, {1, 2, 3}));
  CHECK(closeTo(m.scenes[0].lookAt, {4, 5, 6}));
  CHECK(m.scenes[0].caption == "A caption ");  // the caption is the third field: up to the next bar
  REQUIRE(m.regions.size() == 1);
  CHECK(m.regions[0].first == "ice");
  CHECK(m.regions[0].second == "THE LONG SHELF");
  REQUIRE(m.waves.size() == 1);
  CHECK(m.waves[0].count == 6);
  CHECK(m.waves[0].radius == doctest::Approx(14.0f));
  CHECK(m.bossId == "conductor");
  CHECK(m.bossHpMultiplier == doctest::Approx(2.5f));
  CHECK_FALSE(m.expedition);
  CHECK(m.expeditionSet);
  // Defaults where the file says nothing.
  CHECK(m.rewardChits == 40);
  CHECK(m.sunIntensity == doctest::Approx(3.4f));
  CHECK(m.campaign == "cradle");
}

TEST_CASE("the parser: a broken line is skipped or ignored where the original skips it, and reported by line") {
  std::vector<ContentWarning> warnings;
  const MissionDef m = parseMission("broken", R"(name = BROKEN
fog_density = thick
sky_zenith = 0.1, 0.2
colour_of_money = green
just some words
comms sometimes 1.0 DIVISION | never sent
comms deploy 1.0 DIVISION
stage dance | treated as a clear
scene short | 1,2,3
reward = 12 chits
)",
                                    "broken.cfg", warnings);
  REQUIRE(warnings.size() == 9);
  const u32 lines[] = {2, 3, 4, 5, 6, 7, 8, 9, 10};
  for (usize i = 0; i < warnings.size(); ++i) {
    CHECK(warnings[i].file == "broken.cfg");
    CHECK(warnings[i].line == lines[i]);
    CHECK_FALSE(warnings[i].message.empty());
  }
  CHECK(m.name == "BROKEN");
  CHECK(m.fogDensity == doctest::Approx(0.011f));       // ignored: the default stays
  CHECK(closeTo(m.skyZenith, {0.055f, 0.070f, 0.115f}));   // ignored
  CHECK(m.comms.empty());                               // both comms lines skipped
  REQUIRE(m.stages.size() == 1);
  CHECK(m.stages[0].kind == "clear");                   // unknown kind -> clear, as in the original
  CHECK(m.scenes.empty());
  CHECK(m.rewardChits == 12);                           // the leading number, as std::stoi reads it

  warnings.clear();
  const WeaponDef w = parseWeapon("bent", "damage = lots\npellets = 0\ntier = -3\nzoom = -2\nno equals sign\n",
                                  "bent.cfg", warnings);
  CHECK(warnings.size() == 2);  // "lots" and the line with no '='
  CHECK(w.damage == doctest::Approx(22.0f));
  CHECK(w.pellets == 1);  // clamped to at least one, as in the original
  CHECK(w.tier == 1);
  CHECK(w.zoom == 0.0f);
}

TEST_CASE("a content directory that is not there is an error, not an empty library") {
  auto missing = ContentLibrary::load(std::filesystem::path(EREBUS_CONTENT_DIR) / "no_such_folder");
  REQUIRE_FALSE(missing.has_value());
  CHECK(missing.error().code == Errc::IoFailure);
}

// ---------------------------------------------------------------- the HOME site

TEST_CASE("HOME is Erebus Cradle's house, box for box") {
  REQUIRE(buildSite(mission1().layout).has_value());
  CHECK(buildSite("kourou_block_d").has_value());  // its old name
  CHECK_FALSE(buildSite("the_moon").has_value());
  const Site site = *buildSite("home");
  CHECK(site.parts.size() == 176);
  CHECK(closeTo(site.playerSpawn, {-1.2f, 0.0f, -26.0f}));
  CHECK(site.playerYawDegrees == 90.0f);
  CHECK(site.floorY == 0.0f);
  // The bedroom's floor comes first: x -7..7, y -0.4..0, z -34..-20.
  CHECK(closeTo(site.parts.front().min, {-7.0f, -0.4f, -34.0f}));
  CHECK(closeTo(site.parts.front().max, {7.0f, 0.0f, -20.0f}));
  CHECK(site.parts.front().solid);

  REQUIRE(site.triggers.size() == 5);
  const char* order[] = {"locker", "corridor", "armoury", "muster", "outside"};
  for (usize i = 0; i < 5; ++i) CHECK(site.triggers[i].id == order[i]);
  REQUIRE(site.objectives.size() == 6);
  CHECK(site.objectives[0].text == "GET UP");
  CHECK(site.objectives[0].trigger == "locker");
  CHECK(site.objectives[5].needsClear);
  REQUIRE(site.drops.size() == 2);
  CHECK(site.drops[0].weaponId == "sidearm");
  CHECK(site.drops[1].weaponId == "@issued");
  CHECK(site.hostiles.size() == 12);

  usize solid = 0, lit = 0;
  for (const Part& p : site.parts) {
    CHECK(p.min.x <= p.max.x);
    CHECK(p.min.y <= p.max.y);
    CHECK(p.min.z <= p.max.z);
    solid += p.solid ? 1 : 0;
    lit += p.emissive ? 1 : 0;
    if (p.emissive) CHECK_FALSE(p.solid);  // a light is never in the way
  }
  CHECK(siteColliders(site).size() == solid);
  CHECK(lit > 20);
}

TEST_CASE("wallAt: inside a solid box, the nearest face's normal on x or z") {
  const std::vector<Collider> boxes{{{0, 0, 0}, {4, 3, 1}}};
  glm::vec3 n;
  CHECK(wallAt(boxes, {0.2f, 1.0f, 0.5f}, n));
  CHECK(n == glm::vec3(-1, 0, 0));
  CHECK(wallAt(boxes, {3.9f, 1.0f, 0.5f}, n));
  CHECK(n == glm::vec3(1, 0, 0));
  CHECK(wallAt(boxes, {2.0f, 1.0f, 0.05f}, n));
  CHECK(n == glm::vec3(0, 0, -1));
  CHECK(wallAt(boxes, {2.0f, 1.0f, 0.95f}, n));
  CHECK(n == glm::vec3(0, 0, 1));
  CHECK_FALSE(wallAt(boxes, {2.0f, 3.5f, 0.5f}, n));  // above it
  CHECK_FALSE(wallAt(boxes, {-0.1f, 1.0f, 0.5f}, n));
}

TEST_CASE("HOME's boxes become mesh instances in Erebus Cradle's procedural materials") {
  const Site site = *buildSite("home");
  std::vector<render::MeshInstance> meshes;
  const render::MeshHandle box{7};
  appendSiteMeshes(site, box, meshes);
  REQUIRE(meshes.size() == site.parts.size());
  for (usize i = 0; i < meshes.size(); ++i) {
    const Part& p = site.parts[i];
    const render::MeshInstance& m = meshes[i];
    CHECK(m.mesh == box);
    // A unit box centred on the origin lands exactly on the part.
    const glm::vec3 lo = glm::vec3(m.transform * glm::vec4(-0.5f, -0.5f, -0.5f, 1.0f));
    const glm::vec3 hi = glm::vec3(m.transform * glm::vec4(0.5f, 0.5f, 0.5f, 1.0f));
    CHECK(closeTo(lo, p.min, 1e-4f));
    CHECK(closeTo(hi, p.max, 1e-4f));
    if (p.emissive) {
      CHECK(m.material.type == render::MaterialType::Emissive);
      CHECK(closeTo(m.material.emissiveFactor, p.tint * p.emissiveIntensity));
      CHECK_FALSE(m.castsShadow);
    } else {
      CHECK(m.material.type == render::MaterialType::Armour);
      CHECK(closeTo(glm::vec3(m.material.baseColourFactor), p.tint));
      CHECK(m.material.metallicFactor == p.metallic);
      CHECK(m.material.roughnessFactor == p.roughness);
      CHECK(m.material.wear == p.wear);
      CHECK(m.castsShadow == p.castShadow);
    }
  }
}

TEST_CASE("HOME's lamps: one per lit panel big enough to light a room, brightest first, capped") {
  const Site site = *buildSite("home");
  const std::vector<render::PointLight> lamps = sitePointLights(site, 256);
  CHECK(lamps.size() > 15);
  CHECK(lamps.size() < 64);
  const std::vector<Collider> colliders = siteColliders(site);
  for (usize i = 0; i < lamps.size(); ++i) {
    glm::vec3 n;
    CHECK_FALSE(wallAt(colliders, lamps[i].position, n));  // never inside a wall
    CHECK(lamps[i].range >= 3.0f);
    if (i > 0) CHECK(lamps[i].intensity <= lamps[i - 1].intensity + 1e-4f);
  }
  // The window full of fire in the bedroom wall lights the bedroom: its lamp
  // stands inside the room (x > -7), not in the wall or outside the house.
  const auto window = std::find_if(lamps.begin(), lamps.end(), [](const render::PointLight& l) {
    return l.position.z > -25.6f && l.position.z < -22.4f && l.position.x < -6.0f && l.position.y > 1.0f;
  });
  REQUIRE(window != lamps.end());
  CHECK(window->position.x > -7.0f);
  CHECK(sitePointLights(site, 4).size() == 4);
}

// ---------------------------------------------------------------- cutscenes

TEST_CASE("a mission's scene becomes an engine cutscene: held shots that drift, then cut") {
  const MissionDef& m = mission1();
  auto wake = missionCutscene(m, "wake");
  REQUIRE(wake.has_value());
  const std::vector<CutsceneShot> shots = m.scene("wake");
  CHECK(wake->duration == doctest::Approx(3.4 + 3.2 + 3.0));
  CHECK(wake->camera.size() == 6);
  REQUIRE(wake->subtitles.size() == 3);
  CHECK(wake->subtitles[1].text == shots[1].caption);
  CHECK(wake->subtitles[1].start == doctest::Approx(3.4));
  CHECK(wake->subtitles[1].end == doctest::Approx(6.6));

  const auto at = [&](f64 t) { return wake->cameraAt(t); };
  // Starts on the first shot, looking where it looks, at Erebus Cradle's 68 degrees.
  CHECK(closeTo(at(0.0).position, shots[0].from));
  CHECK(glm::dot(at(0.0).forward(), glm::normalize(shots[0].lookAt - shots[0].from)) > 0.9999f);
  CHECK(at(0.0).fovDegrees == doctest::Approx(68.0f));
  // Drifts half of the way toward the second shot, along a straight line,
  // eased: a quarter of the way through the time is under a quarter of the way.
  const f64 cutAt = static_cast<f64>(shots[0].seconds);  // 3.4 as the file's float
  const glm::vec3 halfway = glm::mix(shots[0].from, shots[1].from, 0.5f);
  CHECK(closeTo(at(cutAt - 1e-6).position, halfway, 1e-3f));
  const glm::vec3 quarter = at(cutAt * 0.25).position;
  const f32 along = glm::length(quarter - shots[0].from) / glm::length(halfway - shots[0].from);
  CHECK(along == doctest::Approx(0.15625f).epsilon(0.01));  // smoothstep(0.25)
  const glm::vec3 line = glm::normalize(halfway - shots[0].from);
  CHECK(glm::length(glm::cross(quarter - shots[0].from, line)) < 1e-4f);
  // ...then CUTS to the second shot.
  CHECK(closeTo(at(cutAt).position, shots[1].from));
  CHECK(closeTo(at(cutAt + 1e-6).position, shots[1].from, 1e-4f));
  // The last shot holds still.
  CHECK(closeTo(at(9.0).position, shots[2].from));
  CHECK(closeTo(at(9.6).position, shots[2].from));

  CHECK_FALSE(missionCutscene(m, "no_such_scene").has_value());
  CHECK(missionCutscene(m, "outside")->camera.size() == 8);
  CHECK(missionCutscene(m, "complete")->duration == doctest::Approx(10.0));
}

TEST_CASE("the converted cutscene goes through the JSON cutscene format and back unchanged") {
  for (const char* scene : {"wake", "outside", "complete"}) {
    auto sequence = missionCutscene(mission1(), scene);
    REQUIRE(sequence.has_value());
    const std::string json = toJson(*sequence);
    auto back = engine::CutsceneSequence::fromJson(json);
    REQUIRE_MESSAGE(back.has_value(), json);
    CHECK(back->id == sequence->id);
    CHECK(back->duration == doctest::Approx(sequence->duration));
    REQUIRE(back->camera.size() == sequence->camera.size());
    REQUIRE(back->subtitles.size() == sequence->subtitles.size());
    for (f64 t = 0.0; t <= sequence->duration; t += 0.05) {
      CHECK(closeTo(back->cameraAt(t).position, sequence->cameraAt(t).position, 1e-4f));
      CHECK(std::abs(glm::dot(back->cameraAt(t).rotation, sequence->cameraAt(t).rotation)) > 0.99999f);
    }
    for (usize i = 0; i < back->subtitles.size(); ++i) CHECK(back->subtitles[i].text == sequence->subtitles[i].text);
  }
}
