// Erebus Cradle's other missions on this engine, with no window and no GPU:
//   - every campaign mission and side contract that is not an open world,
//     the pit or the tuning builds (an expedition, an arena or a hand-built
//     site), the same way twice, with the player standing clear of every wall;
//   - each one can be finished: a scripted squad-mate that walks where the
//     waypoint says, shoots what it points at and breaks the singing taps as
//     they sing, completes every stage kind (clear, reach, hold, uplink,
//     collect, destroy, champion, sequence) and every boss;
//   - an arena ends when its waves are down and its boss has come and fallen;
//   - the three field abilities: the barrier soaks hits before health, the
//     breach is keyed, thrown and stuns what is near where it lands, the phase step moves you and primes a headshot;
//   - loot: a kill drops a field weapon you do not own, you pick it up, and
//     whatever is left on the floor at the end is swept up for you.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/MissionWorld.h"
#include "playground/game/erebus/Site.h"

#include <algorithm>
#include <cmath>
#include <string>
#include <vector>

#include <glm/geometric.hpp>

using namespace playground;
using namespace playground::game::erebus;

namespace {

constexpr f32 kDt = 1.0f / 120.0f;  // the engine's fixed step

const ContentLibrary& library() {
  static const ContentLibrary loaded = [] {
    auto result = ContentLibrary::load(EREBUS_CONTENT_DIR);
    REQUIRE(result.has_value());
    return std::move(*result);
  }();
  return loaded;
}

// Every mission this port can play: no open world, no pit, no tuning, none
// of the debug rooms.
std::vector<const MissionDef*> playable() {
  std::vector<const MissionDef*> out;
  for (const MissionDef& m : library().missions()) {
    if (m.mode.empty() && !m.id.starts_with("debug_")) out.push_back(&m);
  }
  return out;
}

// A player who cannot die: the test is whether the mission can be finished,
// not whether this squad-mate can aim.
Loadout sturdy() {
  Loadout l;
  l.maxHp = 1.0e7f;
  return l;
}

std::unique_ptr<MissionWorld> make(const MissionDef& m, Loadout loadout = sturdy()) {
  auto world = MissionWorld::create(m, library(), nullptr, std::span(&loadout, 1));
  REQUIRE_MESSAGE(world.has_value(), (world ? "" : m.id + ": " + world.error().message));
  return std::move(*world);
}

// The nearest hostile still standing to `at`, or -1.
i32 nearestHostile(const MissionWorld& world, glm::vec3 at) {
  i32 best = -1;
  f32 bestD = 1e9f;
  for (usize i = 0; i < world.hostiles().size(); ++i) {
    const Hostile& h = world.hostiles()[i];
    if (!h.blocksShots()) continue;
    if (const f32 d = glm::length(h.bodyCentre() - at); d < bestD) {
      bestD = d;
      best = static_cast<i32>(i);
    }
  }
  return best;
}

// Plays `world` to the end the way the HUD tells you to: go where the
// waypoint says, put down what it points at, and break each tap the moment
// it sings (after a correct break, the phrase starts again from the next).
// Returns the seconds it took, or a negative number if it never ended.
f32 playThrough(MissionWorld& world, f32 limitSeconds) {
  world.start();
  const PlayerCommand idle{};
  for (f32 t = 0.0f; t < limitSeconds; t += kDt) {
    if (world.cutscenePlaying()) world.skipCutscene();
    world.step(kDt, idle);
    for (const MissionEvent& e : world.takeEvents()) {
      if (e.kind != MissionEvent::Kind::TapSang) continue;
      if (const i32 tap = nearestHostile(world, e.at); tap >= 0) world.hurtHostile(static_cast<usize>(tap), 1.0e6f);
    }
    if (world.complete()) return t;
    if (world.failed()) return -1.0f;
    const std::optional<Waypoint> wp = world.waypoint(0);
    if (!wp) continue;  // standing in the ring: the clock runs
    // A phrase: wait for the next note; shooting a tap before it sings is a wrong one.
    if (const SiteObjective* o = world.objective(); wp->label == "IT SANG" || (o != nullptr && o->sequence)) continue;
    if (wp->place) {
      world.teleport(wp->at);
    } else if (const i32 target = nearestHostile(world, wp->at); target >= 0) {
      world.hurtHostile(static_cast<usize>(target), 1.0e6f);
    }
  }
  return -1.0f;
}

}  // namespace

TEST_CASE("every playable mission builds its level, the same way twice") {
  const std::vector<const MissionDef*> missions = playable();
  CHECK(missions.size() >= 25);  // Earth 1-8, the Cradle 1-11, the side contracts
  usize expeditions = 0, arenas = 0;
  for (const MissionDef* m : missions) {
    CAPTURE(m->id);
    const std::optional<Site> a = buildMissionSite(*m);
    const std::optional<Site> b = buildMissionSite(*m);
    REQUIRE(a.has_value());
    REQUIRE(b.has_value());
    CHECK(a->parts.size() == b->parts.size());
    REQUIRE(a->hostiles.size() == b->hostiles.size());
    for (usize i = 0; i < a->hostiles.size(); ++i) CHECK(a->hostiles[i].position == b->hostiles[i].position);
    if (a->arena) ++arenas;
    if (a->consumesWaves) ++expeditions;
    // The player starts in the open, not inside a crate.
    glm::vec3 normal;
    CHECK_FALSE(wallAt(siteColliders(*a), a->playerSpawn + glm::vec3(0.0f, 0.9f, 0.0f), normal));
  }
  CHECK(expeditions >= 15);
  CHECK(arenas >= 5);
}

TEST_CASE("the special modes build: open worlds, the Pit, the Sump and the Tuning") {
  for (const MissionDef& m : library().missions()) {
    if (m.mode.empty()) continue;
    CAPTURE(m.id);
    CHECK(siteAvailable(m));
    auto world = MissionWorld::create(m, library());
    REQUIRE(world.has_value());
    CHECK_FALSE((*world)->complete());
  }
}

TEST_CASE("every level is dressed in 3D models, its boxes still where they were") {
  // Walls, cover, rocks and landmarks stand in for plain boxes (Site.h:
  // layPropAlong, fitPropTo); each fitted prop fills a real box, and every
  // part names a prop that is there.
  usize dressed = 0, levels = 0;
  for (const MissionDef& m : library().missions()) {
    if (!siteAvailable(m)) continue;
    CAPTURE(m.id);
    const std::optional<Site> s = buildMissionSite(m);
    if (!s.has_value()) continue;
    ++levels;
    usize fitted = 0;
    for (const SiteProp& p : s->props) {
      if (p.fit.x <= 0.0f) continue;
      ++fitted;
      CHECK(p.fit.x > 0.0f);
      CHECK(p.fit.y > 0.0f);
      CHECK(p.fit.z > 0.0f);
      CHECK_FALSE(p.id.empty());
    }
    for (const Part& part : s->parts) CHECK(part.prop < static_cast<i32>(s->props.size()));
    if (fitted > 0) ++dressed;
  }
  CHECK(levels >= 30);
  CHECK(dressed + 2 >= levels);  // all but a bare debug room or two
}

TEST_CASE("an open world has a landmark by its landing ground") {
  for (const MissionDef& m : library().missions()) {
    if (m.mode != "world") continue;
    CAPTURE(m.id);
    const std::optional<Site> s = buildMissionSite(m);
    REQUIRE(s.has_value());
    bool landmark = false;
    for (const SiteProp& p : s->props) {
      landmark |= p.id == "dropship" || p.id == "ice_outpost" || p.id == "mining_drill" || p.id == "radio_dish";
    }
    CHECK(landmark);
    // Still nothing in the way where you come down.
    glm::vec3 normal;
    CHECK_FALSE(wallAt(siteColliders(*s), s->playerSpawn + glm::vec3(0.0f, 0.9f, 0.0f), normal));
  }
}

TEST_CASE("every playable mission can be finished, every stage and boss") {
  for (const MissionDef* m : playable()) {
    CAPTURE(m->id);
    auto world = make(*m);
    const f32 took = playThrough(*world, 600.0f);
    if (took < 0.0f) {  // where it stuck
      const auto wp = world->waypoint(0);
      MESSAGE("stuck at objective " << world->objectiveIndex() << " \"" << world->objectiveText() << "\" / \""
                                    << world->objectiveHint() << "\", waypoint " << (wp ? wp->label : "none")
                                    << ", boss pending " << world->bossPending() << ", " << world->hostilesLeft()
                                    << " hostiles left");
    }
    CHECK(took > 0.0f);
    CHECK(world->complete());
    if (!m->bossId.empty()) {
      REQUIRE(world->boss() != nullptr);
      CHECK(world->boss()->isBoss);
      CHECK_FALSE(world->boss()->alive());
    }
    MESSAGE(m->id << ": finished in " << took << " s");
  }
}

TEST_CASE("an arena: its waves, then its boss, then the end") {
  const MissionDef* dig = library().mission("colossus_dig_site");
  REQUIRE(dig != nullptr);
  auto world = make(*dig);
  CHECK(world->site().arena);
  CHECK(world->bossPending());
  CHECK(world->boss() == nullptr);
  const usize waves = world->hostiles().size();
  REQUIRE(waves > 0);
  CHECK(world->objectiveText().starts_with("BREAK THE EXCAVATION FRAME"));
  world->start();
  // The waves down: the boss comes, the mission is not over.
  for (usize i = 0; i < waves; ++i) world->hurtHostile(i, 1.0e6f);
  for (int i = 0; i < 240; ++i) world->step(kDt, PlayerCommand{});
  REQUIRE(world->boss() != nullptr);
  CHECK_FALSE(world->bossPending());
  CHECK(world->boss()->maxHp > library().enemy("colossus")->hp * 2.0f);  // 2.2x
  CHECK_FALSE(world->complete());
  const auto events = world->takeEvents();
  CHECK(std::any_of(events.begin(), events.end(),
                    [](const MissionEvent& e) { return e.kind == MissionEvent::Kind::BossSpawned; }));
  // The boss down: done.
  world->hurtHostile(static_cast<usize>(world->boss() - world->hostiles().data()), 1.0e7f);
  for (int i = 0; i < 240 && !world->complete(); ++i) world->step(kDt, PlayerCommand{});
  CHECK(world->complete());
}

TEST_CASE("an uplink only counts while someone is on it") {
  // Find a mission with an uplink stage and play up to it.
  const MissionDef* found = nullptr;
  for (const MissionDef* m : playable()) {
    const std::optional<Site> s = buildMissionSite(*m);
    if (s && std::any_of(s->objectives.begin(), s->objectives.end(),
                         [](const SiteObjective& o) { return o.timed == SiteObjective::Timed::Uplink; })) {
      found = m;
      break;
    }
  }
  REQUIRE(found != nullptr);
  CAPTURE(found->id);
  auto world = make(*found);
  world->start();
  // Get to the uplink stage by playing as playThrough does, a step at a time.
  for (f32 t = 0.0f; t < 600.0f; t += kDt) {
    const SiteObjective* o = world->objective();
    REQUIRE(o != nullptr);
    if (o->timed == SiteObjective::Timed::Uplink) break;
    if (world->cutscenePlaying()) world->skipCutscene();
    world->step(kDt, PlayerCommand{});
    (void)world->takeEvents();
    if (const auto wp = world->waypoint(0)) {
      if (wp->place) world->teleport(wp->at);
      else if (const i32 h = nearestHostile(*world, wp->at); h >= 0) world->hurtHostile(static_cast<usize>(h), 1e6f);
    }
  }
  const SiteObjective uplink = *world->objective();
  REQUIRE(uplink.timed == SiteObjective::Timed::Uplink);
  // Away from it: the clock stands still, and the hint says to get back.
  world->teleport(uplink.zone + glm::vec3(uplink.zoneRadius + 6.0f, 0.0f, 0.0f));
  for (int i = 0; i < 240; ++i) world->step(kDt, PlayerCommand{});
  CHECK(world->objectiveClock() == doctest::Approx(0.0f));
  CHECK(world->objectiveHint().starts_with("GET BACK ON THE UPLINK"));
  // On it: it runs.
  world->teleport(uplink.zone);
  for (int i = 0; i < 240; ++i) world->step(kDt, PlayerCommand{});
  CHECK(world->objectiveClock() == doctest::Approx(2.0f).epsilon(0.05));
  CHECK(world->objectiveHint().starts_with("STAY ON THE UPLINK"));
}

TEST_CASE("the field abilities: barrier, breach and phase step") {
  const MissionDef* range = library().mission("earth_range");
  REQUIRE(range != nullptr);
  const PlayerCommand press{.ability = true};

  SUBCASE("AEGIS BARRIER: the menu on the gauntlet, then kAegis.shield points of shield at the tap") {
    Loadout l = sturdy();
    l.maxHp = 100.0f;
    l.ability = AbilityKind::Barrier;
    l.abilityName = "AEGIS BARRIER";
    l.abilityCooldown = 12.0f;
    auto world = make(*range, l);
    world->start();
    world->step(kDt, press);
    const Operative& me = world->operative(0);
    CHECK(me.note == "AEGIS BARRIER");
    CHECK(me.aegis.stage == AegisStage::Hand);
    CHECK(me.abilityCool == doctest::Approx(12.0f).epsilon(0.01));
    // The swipes: left, left, left, then right, back to the page tapped.
    CHECK(aegisPageAfter(1) == 1);
    CHECK(aegisPageAfter(3) == 3);
    CHECK(aegisPageAfter(kAegis.swipes) == kAegisShieldPage);
    // While the hands work the menu: no shield yet, and no guns.
    REQUIRE(me.weapon() != nullptr);
    const i32 mag = me.weapon()->ammoInMag;
    const int handSteps = static_cast<int>(kAegis.handSeconds() / kDt) - 3;
    for (int i = 0; i < handSteps; ++i) world->step(kDt, PlayerCommand{.fire = (i % 2) == 0, .ability = (i % 2) == 0});
    CHECK(me.aegis.stage == AegisStage::Hand);
    CHECK(me.overshield == 0.0f);
    CHECK(me.weapon()->ammoInMag == mag);
    // The tap: the shield goes up and the cover begins.
    for (int i = 0; i < 20 && me.aegis.stage == AegisStage::Hand; ++i) world->step(kDt, PlayerCommand{});
    CHECK(me.aegis.stage == AegisStage::Cover);
    CHECK(me.overshield == doctest::Approx(kAegis.shield));
    CHECK(me.overshieldMax == doctest::Approx(kAegis.shield));
    // The cover ends and the guns are back; the shield stays.
    for (int i = 0; i < 400 && me.aegis.active(); ++i) world->step(kDt, PlayerCommand{});
    CHECK_FALSE(me.aegis.active());
    CHECK(me.overshield == doctest::Approx(kAegis.shield));
    // Held through the cooldown: no second barrier.
    world->step(kDt, press);
    CHECK_FALSE(me.aegis.active());
  }
  SUBCASE("SYSTEMS BREACH: keyed on the gauntlet, thrown, and what is near where it lands stops") {
    Loadout l = sturdy();
    l.ability = AbilityKind::Breach;
    l.abilityName = "SYSTEMS BREACH";
    auto world = make(*range, l);
    world->start();
    // Stand 6 m short of the nearest Cyber, looking straight at it (+x).
    const i32 nearest = nearestHostile(*world, world->playerFeet());
    REQUIRE(nearest >= 0);
    const Hostile& h = world->hostiles()[static_cast<usize>(nearest)];
    world->teleport(glm::vec3(h.pos.x - 6.0f, world->playerFeet().y, h.pos.z));
    world->step(kDt, PlayerCommand{});
    const Operative& me = world->operative(0);
    world->step(kDt, press);
    CHECK(me.note == "SYSTEMS BREACH");
    CHECK(me.breach.stage == BreachStage::Hand);
    // While the hands are busy keying the code: no guns.
    REQUIRE(me.weapon() != nullptr);
    const i32 mag = me.weapon()->ammoInMag;
    const int handSteps = static_cast<int>(kBreach.handSeconds() / kDt) - 3;
    for (int i = 0; i < handSteps; ++i) world->step(kDt, PlayerCommand{.fire = (i % 2) == 0});
    CHECK(me.breach.stage == BreachStage::Hand);
    CHECK(me.weapon()->ammoInMag == mag);
    // Then it is thrown, flies, and goes off.
    for (int i = 0; i < 20 && me.breach.stage == BreachStage::Hand; ++i) world->step(kDt, PlayerCommand{});
    CHECK(me.breach.stage == BreachStage::Flight);
    for (int i = 0; i < 400 && me.breach.stage == BreachStage::Flight; ++i) world->step(kDt, PlayerCommand{});
    CHECK(me.breach.stage == BreachStage::Burst);
    CHECK(glm::length(me.breach.disc - world->playerFeet()) > 2.0f);  // it went out, not off in the hand
    CHECK(me.note.starts_with("SYSTEMS BREACH - "));
    CHECK((h.asleep() || h.stunT > kBreach.stunSeconds - 0.5f));
    // The burst fades and it is over; the guns are back.
    for (int i = 0; i < 200 && me.breach.active(); ++i) world->step(kDt, PlayerCommand{});
    CHECK_FALSE(me.breach.active());
  }
  SUBCASE("SYSTEMS BREACH: a Cyber far from where it lands is not stunned") {
    Loadout l = sturdy();
    l.ability = AbilityKind::Breach;
    l.abilityName = "SYSTEMS BREACH";
    auto world = make(*range, l);
    world->start();
    const i32 nearest = nearestHostile(*world, world->playerFeet());
    REQUIRE(nearest >= 0);
    const Hostile& h = world->hostiles()[static_cast<usize>(nearest)];
    // Stand next to it and throw the other way, as far as the disc will go.
    world->teleport(glm::vec3(h.pos.x + 2.0f, world->playerFeet().y, h.pos.z));
    world->step(kDt, PlayerCommand{});
    const Operative& me = world->operative(0);
    world->step(kDt, PlayerCommand{.yaw = 0.0f, .pitch = 0.3f, .ability = true});
    for (int i = 0; i < 900 && me.breach.stage != BreachStage::Burst; ++i) {
      world->step(kDt, PlayerCommand{.yaw = 0.0f, .pitch = 0.3f});
    }
    REQUIRE(me.breach.stage == BreachStage::Burst);
    if (!h.asleep() && glm::length(h.bodyCentre() - me.breach.disc) > kBreach.stunRadius) CHECK(h.stunT < 0.5f);
  }
  SUBCASE("PHASE STEP: the zigzag is drawn standing still, untouchable, then run") {
    auto world = make(*range);  // the default loadout's ability
    world->start();
    const glm::vec3 before = world->playerFeet();
    const Operative& me = world->operative(0);
    PlayerCommand cast = press;
    cast.yaw = me.yaw;
    world->step(kDt, cast);
    CHECK(me.note == "PHASE STEP");
    CHECK(me.phase.stage == PhaseStage::Draw);
    // While it is drawn: pushing forward does nothing, and nothing lands.
    const f32 hp = me.hp;
    world->hurtOperative(0, 50.0f);
    CHECK(me.hp == doctest::Approx(hp));
    PlayerCommand push{.yaw = cast.yaw};
    push.move.move = {0.0f, 1.0f};
    push.move.forwardHeld = true;
    const int drawSteps = static_cast<int>(kPhaseStep.drawSeconds() / kDt) - 2;
    for (int i = 0; i < drawSteps; ++i) world->step(kDt, push);
    CHECK(me.phase.stage == PhaseStage::Draw);
    CHECK(glm::length(world->playerFeet() - before) < 0.05f);
    // Then the dash runs, ends, and leaves the next round primed.
    for (int i = 0; i < 600 && me.phase.active(); ++i) world->step(kDt, PlayerCommand{.yaw = cast.yaw});
    CHECK_FALSE(me.phase.active());
    CHECK(glm::length(world->playerFeet() - before) > 2.0f);
    CHECK(me.note.ends_with("NEXT SHOT PRIMED"));
    REQUIRE(me.weapon() != nullptr);
    CHECK(me.weapon()->primed);
  }
  SUBCASE("PHASE STEP: what stands on the zigzag goes down") {
    auto world = make(*range);
    world->start();
    // The nearest Cyber that is not a structure, put on the first stroke:
    // looking down +x, the first stroke runs from the feet to (+6, +3).
    i32 target = -1;
    f32 bestD = 1e9f;
    for (usize i = 0; i < world->hostiles().size(); ++i) {
      const Hostile& h = world->hostiles()[i];
      if (!h.blocksShots() || h.type->structure) continue;
      if (const f32 d = glm::length(h.pos - world->playerFeet()); d < bestD) {
        bestD = d;
        target = static_cast<i32>(i);
      }
    }
    REQUIRE(target >= 0);
    const Hostile& h = world->hostiles()[static_cast<usize>(target)];
    world->teleport(h.pos - glm::vec3(kPhaseStep.legForward * 0.5f, 0.0f, kPhaseStep.legSide * 0.5f));
    world->step(kDt, PlayerCommand{});
    PlayerCommand cast = press;
    cast.yaw = 0.0f;
    world->step(kDt, cast);
    const Operative& me = world->operative(0);
    for (int i = 0; i < 900 && me.phase.active(); ++i) world->step(kDt, PlayerCommand{.yaw = 0.0f});
    CHECK_FALSE(h.blocksShots());
    CHECK(me.kills >= 1);
    CHECK(me.note.starts_with("PHASE STEP - "));
  }
}

TEST_CASE("loot: a kill drops a weapon you lack; you pick it up, or it is swept up at the end") {
  const MissionDef* range = library().mission("earth_range");
  REQUIRE(range != nullptr);
  Loadout l = sturdy();
  l.lootTierCap = 3;
  auto world = make(*range, l);
  world->setLootAlways(true);
  world->start();
  const i32 first = nearestHostile(*world, world->playerFeet());
  REQUIRE(first >= 0);
  world->hurtHostile(static_cast<usize>(first), 1.0e6f);
  REQUIRE(world->loot().size() == 1);
  const MissionWorld::Loot drop = world->loot().front();
  const WeaponDef* def = library().weapon(drop.weaponId);
  REQUIRE(def != nullptr);
  CHECK(def->source == "drop");
  CHECK(def->tier <= 3);
  // Walk onto it.
  world->teleport(drop.pos - glm::vec3(0.0f, 0.55f, 0.0f));
  for (int i = 0; i < 30; ++i) world->step(kDt, PlayerCommand{});
  const Operative& me = world->operative(0);
  REQUIRE(me.found.size() == 1);
  CHECK(me.found.front() == drop.weaponId);
  // A second kill drops a different one; nobody picks it up; the mission ends.
  const i32 second = nearestHostile(*world, world->playerFeet());
  REQUIRE(second >= 0);
  world->hurtHostile(static_cast<usize>(second), 1.0e6f);
  REQUIRE(world->loot().size() == 2);
  CHECK(world->loot()[1].weaponId != drop.weaponId);
  CHECK(playThrough(*world, 600.0f) > 0.0f);
  CHECK(std::find(me.found.begin(), me.found.end(), world->loot()[1].weaponId) != me.found.end());
}
