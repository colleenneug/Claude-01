// Erebus Cradle's open space on this engine, with no window and no GPU
// (game/erebus/SpaceFlight.h against ../cpp/src/Space.cpp):
//   - the bodies from content/planets, the Cradle among them;
//   - starting just off the Cradle (or a named body), in engage range;
//   - thrust, boost and drift at the ship's numbers;
//   - nothing can be flown into (the standoff), and the velocity into a
//     body is taken away;
//   - engaging, and a ship's reach.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/SpaceFlight.h"

#include <cmath>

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

const SpaceFlight::Body& body(const SpaceFlight& f, std::string_view id) {
  for (const SpaceFlight::Body& b : f.bodies()) {
    if (b.id == id) return b;
  }
  FAIL("no body " << id);
  return f.bodies().front();
}

void fly(SpaceFlight& f, f32 seconds, const FlightInput& in) {
  for (f32 t = 0.0f; t < seconds; t += 1.0f / 120.0f) f.step(1.0f / 120.0f, in);
}

}  // namespace

TEST_CASE("the bodies come from content/planets, and the Cradle is one of them") {
  const SpaceFlight f(library());
  REQUIRE(f.bodies().size() == library().planets().size());
  CHECK(f.bodies().size() >= 5);
  usize stations = 0;
  for (const SpaceFlight::Body& b : f.bodies()) stations += b.isStation ? 1 : 0;
  CHECK(stations == 1);
  CHECK(body(f, "cradle").isStation);
  CHECK(body(f, "earth").hub == "kourou");
  CHECK_FALSE(body(f, "glacius").missionId.empty());
}

TEST_CASE("a ship starts just off the Cradle, close enough to dock") {
  const SpaceFlight f(library());
  const SpaceFlight::Body& cradle = body(f, "cradle");
  CHECK(glm::length(f.position() - (cradle.pos + glm::vec3(0.0f, cradle.radius * 0.5f, cradle.radius * 1.4f))) < 1e-3f);
  REQUIRE(f.engageTarget() != nullptr);
  CHECK(f.engageTarget()->id == "cradle");
  CHECK(f.speed() == 0.0f);
}

TEST_CASE("placeNear puts the ship off the body named") {
  SpaceFlight f(library());
  f.placeNear("glacius");
  REQUIRE(f.nearestBody() >= 0);
  CHECK(f.bodies()[static_cast<usize>(f.nearestBody())].id == "glacius");
  REQUIRE(f.engageTarget() != nullptr);
  CHECK(f.engageTarget()->id == "glacius");
}

TEST_CASE("thrust eases up to the ship's top speed, boost past it, and it drifts to a stop") {
  SpaceFlight f(library());
  const ShipDef* ship = library().ships().empty() ? nullptr : &library().ships().front();
  f.setShip(ship);
  f.teleport({0.0f, 20000.0f, 0.0f});  // far from everything
  fly(f, 8.0f, {.forward = {1, 0, 0}, .thrust = true});
  CHECK(f.speed() == doctest::Approx(f.maxSpeed()).epsilon(0.01));
  const f32 boost = ship ? ship->boost : 2.6f;
  fly(f, 8.0f, {.forward = {1, 0, 0}, .thrust = true, .boost = true});
  CHECK(f.speed() == doctest::Approx(f.maxSpeed() * boost).epsilon(0.01));
  CHECK(f.velocity().x > 0.0f);
  fly(f, 10.0f, {.forward = {1, 0, 0}});
  CHECK(f.speed() < f.maxSpeed() * boost * 0.01f);
}

TEST_CASE("strafe, rise and sink move across and up the view") {
  SpaceFlight f(library());
  f.teleport({0.0f, 20000.0f, 0.0f});
  const glm::vec3 start = f.position();
  fly(f, 2.0f, {.forward = {0, 0, -1}, .right = true});
  CHECK(f.position().x > start.x + 100.0f);
  f.teleport(start);
  fly(f, 2.0f, {.forward = {0, 0, -1}, .rise = true});
  CHECK(f.position().y > start.y + 100.0f);
  f.teleport(start);
  fly(f, 2.0f, {.forward = {0, 0, -1}, .sink = true});
  CHECK(f.position().y < start.y - 100.0f);
}

TEST_CASE("nothing can be flown into: the standoff holds and the velocity into it is gone") {
  SpaceFlight f(library());
  const SpaceFlight::Body& g = body(f, "glacius");
  f.teleport(g.pos + glm::vec3(0.0f, 0.0f, g.radius * 3.0f));
  fly(f, 20.0f, {.forward = {0, 0, -1}, .thrust = true, .boost = true});  // straight at it
  const f32 dist = glm::length(f.position() - g.pos);
  CHECK(dist >= g.radius * SpaceFlight::standoffFactor(g) - 1e-2f);
  CHECK(dist <= g.radius * SpaceFlight::standoffFactor(g) + 1.0f);
  const glm::vec3 n = glm::normalize(f.position() - g.pos);
  CHECK(glm::dot(f.velocity(), n) > -1.0f);  // nothing left pointing in
  REQUIRE(f.engageTarget() != nullptr);
  CHECK(f.engageTarget()->id == "glacius");
}

TEST_CASE("the station keeps you further out than a planet, and engage range covers the standoff") {
  const SpaceFlight f(library());
  const SpaceFlight::Body& cradle = body(f, "cradle");
  const SpaceFlight::Body& g = body(f, "glacius");
  CHECK(SpaceFlight::standoffFactor(cradle) == doctest::Approx(1.8f));
  CHECK(SpaceFlight::standoffFactor(g) == doctest::Approx(1.35f));
  for (const SpaceFlight::Body* b : {&cradle, &g}) {
    const f32 surfaceAtStandoff = b->radius * (SpaceFlight::standoffFactor(*b) - 1.0f);
    CHECK(SpaceFlight::engageRangeFor(*b) > surfaceAtStandoff);
  }
}

TEST_CASE("a ship's reach decides which planets it can land on; the Cradle is always in reach") {
  SpaceFlight f(library());
  ShipDef shortHop{.id = "test", .name = "TEST", .reach = 10.0f};
  f.setShip(&shortHop);
  CHECK(f.withinReach(body(f, "cradle")));
  CHECK_FALSE(f.withinReach(body(f, "glacius")));
  f.setShip(nullptr);  // the defaults reach everywhere
  for (const SpaceFlight::Body& b : f.bodies()) CHECK(f.withinReach(b));
}

TEST_CASE("far from everything nothing is in engage range") {
  SpaceFlight f(library());
  f.teleport({0.0f, 30000.0f, 0.0f});
  CHECK(f.engageTarget() == nullptr);
  CHECK(f.nearestBody() >= 0);
  CHECK(f.nearestDistance() > 10000.0f);
}

// ------------------------------------------------------------- the Cradle

#include "playground/game/erebus/MissionWorld.h"
#include "playground/game/erebus/OpenWorld.h"
#include "playground/game/erebus/Stations.h"

TEST_CASE("the Cradle: a station of three decks you walk, the airlock in reach from its kiosk") {
  const MissionDef visit = stationVisit("cradle");
  CHECK(visit.layout == "cradle");
  CHECK(visit.name == "THE CRADLE");
  auto world = MissionWorld::create(visit, library());
  REQUIRE(world.has_value());
  MissionWorld& w = **world;
  CHECK(w.site().station);
  CHECK(w.site().title == "THE CRADLE");
  CHECK(w.site().parts.size() > 150);
  w.start();
  for (int i = 0; i < 240; ++i) w.step(1.0f / 120.0f, PlayerCommand{});
  // Standing on deck A at the arrivals end, not falling through it.
  CHECK(w.operative(0).feet.y == doctest::Approx(kCradleDeckA).epsilon(0.02));
  CHECK(w.operative(0).feet.z == doctest::Approx(-48.0f).epsilon(0.02));
  CHECK_FALSE(w.complete());
  CHECK_FALSE(w.failed());
  // The airlock, and the crew content puts here.
  w.teleport({0.0f, kCradleDeckA, 42.5f});
  const SiteTerminal* t = w.terminalInReach(0);
  REQUIRE(t != nullptr);
  CHECK(t->id == "airlock");
  usize crew = 0;
  for (const SiteTerminal& term : w.site().terminals) crew += term.crew ? 1 : 0;
  CHECK(crew == library().crewAt("cradle").size());
}

// ------------------------------------------------------------ open worlds

TEST_CASE("a planet's open world: the same world from the same mission, regions, landing zones, cliffs") {
  const MissionDef* m = library().mission("glacius_world");
  REQUIRE(m != nullptr);
  REQUIRE(m->mode == "world");
  const Site a = buildOpenWorldSite(*m);
  const Site b = buildOpenWorldSite(*m);
  CHECK(a.openWorld);
  REQUIRE(a.parts.size() == b.parts.size());
  for (usize i = 0; i < a.parts.size(); ++i) {
    CHECK(a.parts[i].min == b.parts[i].min);
    CHECK(a.parts[i].max == b.parts[i].max);
  }
  CHECK(a.regions.size() == 1 + m->regions.size());
  CHECK(a.regions[1].name == "THE NEEDLES");
  CHECK(a.landingZones.size() == 5);
  CHECK(a.arenaHalf == doctest::Approx(std::max(120.0f, m->worldHalf)));
  // Nothing solid on a landing zone but its pad (you have to be able to land).
  for (const glm::vec3& lz : a.landingZones) {
    for (const Part& p : a.parts) {
      if (!p.solid || p.max.y <= 0.13f) continue;
      const bool over = lz.x > p.min.x && lz.x < p.max.x && lz.z > p.min.z && lz.z < p.max.z;
      CHECK_FALSE(over);
    }
  }
  // Another mission, another world.
  const MissionDef* k = library().mission("karrash_world");
  REQUIRE(k != nullptr);
  CHECK(buildOpenWorldSite(*k).parts.size() != a.parts.size());
}

TEST_CASE("an open world runs: Cybers about from the start, more as you go, the region named, no end") {
  const MissionDef* m = library().mission("glacius_world");
  REQUIRE(m != nullptr);
  auto world = MissionWorld::create(*m, library());
  REQUIRE(world.has_value());
  MissionWorld& w = **world;
  w.start();
  usize alive = 0;
  for (const Hostile& h : w.hostiles()) alive += h.blocksShots() ? 1 : 0;
  CHECK(alive >= w.site().regions.size() - 1);  // a group in every region
  CHECK(w.objectiveText() == w.site().regions.front().name);

  // Into a region: its name is the objective line, and a note.
  const SiteRegion& needles = w.site().regions[1];
  w.teleport(needles.centre + glm::vec3(0.0f, 30.0f, 0.0f));
  for (int i = 0; i < 60; ++i) w.step(1.0f / 120.0f, PlayerCommand{});
  CHECK(w.objectiveText() == needles.name);
  CHECK(w.operative(0).note == needles.name);

  // Down, then back up at a landing zone with everything; never a failure.
  w.teleport(w.site().landingZones[1] + glm::vec3(6.0f, 0.0f, 6.0f));
  for (int i = 0; i < 10; ++i) w.step(1.0f / 120.0f, PlayerCommand{});
  w.hurtOperative(0, 1e6f);
  for (int i = 0; i < 120 * 4; ++i) w.step(1.0f / 120.0f, PlayerCommand{});
  CHECK(w.operative(0).hp == doctest::Approx(w.operative(0).maxHp));
  CHECK_FALSE(w.operative(0).out);
  CHECK(glm::length(glm::vec2(w.operative(0).feet.x - w.site().landingZones[1].x,
                              w.operative(0).feet.z - w.site().landingZones[1].z)) < 2.0f);
  CHECK_FALSE(w.failed());
  CHECK_FALSE(w.complete());

  // A minute on: still about, never more than the world allows.
  for (int i = 0; i < 120 * 60; ++i) w.step(1.0f / 120.0f, PlayerCommand{});
  alive = 0;
  for (const Hostile& h : w.hostiles()) alive += h.blocksShots() ? 1 : 0;
  CHECK(alive > 0);
  CHECK(alive <= static_cast<usize>(std::min(m->worldAlive, 40)) + 8);
  CHECK_FALSE(w.complete());
}

TEST_CASE("every mission builds, and every planet leads somewhere this port has") {
  for (const MissionDef& m : library().missions()) {
    CAPTURE(m.id);
    CHECK(siteAvailable(m));
    auto w = MissionWorld::create(m, library());
    CHECK(w.has_value());
  }
  for (const PlanetDef& p : library().planets()) {
    CAPTURE(p.id);
    if (!p.missionId.empty()) {
      const MissionDef* m = library().mission(p.missionId);
      REQUIRE(m != nullptr);
      CHECK(siteAvailable(*m));
    }
    if (!p.hub.empty()) CHECK((p.hub == "kourou" || p.hub == "cradle"));
  }
  CHECK(MissionWorld::create(stationVisit("kourou"), library()).has_value());
  CHECK(MissionWorld::create(stationVisit("cradle"), library()).has_value());
}

// ------------------------------------------------------- the whole journey

#include "playground/game/erebus/Campaign.h"
#include "playground/game/erebus/Profile.h"

TEST_CASE("a record's whole journey: HOME, the hideout, the Cradle, its ship, space, a planet") {
  const ContentLibrary& c = library();
  Profile p;
  p.classId = "wraith";
  p.ensureStarterGear();
  // A new record starts with HOME.
  Destination d = afterSlot(p, c);
  REQUIRE(d.place == Destination::Place::Mission);
  CHECK(d.where == "tutorial_earth");
  REQUIRE(MissionWorld::create(*c.mission(d.where), c).has_value());
  (void)settleMission(p, c, *c.mission("tutorial_earth"), true, 50, 3, {});

  // Then the Kourou hideout, THE PAD, and the Earth programme in order.
  d = afterMission(p, c);
  REQUIRE(d.place == Destination::Place::Station);
  CHECK(d.where == "kourou");
  {
    auto k = MissionWorld::create(stationVisit("kourou"), c);
    REQUIRE(k.has_value());
    CHECK(std::any_of((*k)->site().terminals.begin(), (*k)->site().terminals.end(),
                      [](const SiteTerminal& t) { return t.id == "pad"; }));
  }
  for (const std::string& id : c.campaignIds("earth")) {
    if (p.hasCompleted(id)) continue;
    const std::vector<RouteEntry> route = routeFor(p, c, "kourou");
    const auto it = std::find_if(route.begin(), route.end(), [&](const RouteEntry& e) { return e.mission->id == id; });
    REQUIRE(it != route.end());
    CAPTURE(id);
    CHECK(canLaunch(*it));
    CHECK(it->status == RouteEntry::Status::Next);
    (void)settleMission(p, c, *c.mission(id), true, 100, 10, {});
  }
  // The programme done: up to the Cradle, with no ship yet (the airlock is shut).
  d = afterMission(p, c);
  REQUIRE(d.place == Destination::Place::Station);
  CHECK(d.where == "cradle");
  CHECK_FALSE(p.hasShip());
  {
    auto cradle = MissionWorld::create(stationVisit("cradle"), c);
    REQUIRE(cradle.has_value());
    CHECK(std::any_of((*cradle)->site().terminals.begin(), (*cradle)->site().terminals.end(),
                      [](const SiteTerminal& t) { return t.id == "airlock"; }));
  }
  // The ark, every track after Earth, in order.
  MissionResult last;
  for (const std::string& track : c.campaignTracks()) {
    if (track == "earth") continue;
    for (const std::string& id : c.campaignIds(track)) {
      const std::vector<RouteEntry> route = routeFor(p, c, "cradle");
      const auto it = std::find_if(route.begin(), route.end(), [&](const RouteEntry& e) { return e.mission->id == id; });
      REQUIRE(it != route.end());
      CAPTURE(id);
      CHECK(canLaunch(*it));
      last = settleMission(p, c, *c.mission(id), true, 100, 10, {});
    }
  }
  // The campaign done: a ship is issued, and the record is in space.
  REQUIRE(campaignComplete(p, c));
  CHECK_FALSE(last.shipIssued.empty());
  REQUIRE(p.hasShip());
  CHECK(c.ship(p.equippedShip) != nullptr);
  d = afterMission(p, c);
  CHECK(d.place == Destination::Place::Space);

  // In space, off the Cradle: fly to Glacius and engage it.
  SpaceFlight flight(c);
  flight.setShip(c.ship(p.equippedShip));
  flight.placeNear("");
  const SpaceFlight::Body& glacius = body(flight, "glacius");
  REQUIRE_FALSE(glacius.missionId.empty());
  const SpaceFlight::Body* reached = nullptr;
  for (int i = 0; i < 60 * 120 && reached == nullptr; ++i) {
    flight.step(1.0f / 60.0f, FlightInput{.forward = glm::normalize(glacius.pos - flight.position()), .thrust = true,
                                          .boost = true});
    const SpaceFlight::Body* t = flight.engageTarget();
    if (t != nullptr && t->id == "glacius") reached = t;
  }
  REQUIRE(reached != nullptr);
  CHECK(flight.withinReach(*reached));
  auto world = MissionWorld::create(*c.mission(reached->missionId), c);
  REQUIRE(world.has_value());
  CHECK_FALSE((*world)->failed());

  // And the side content is open now.
  const std::vector<RouteEntry> route = routeFor(p, c, "cradle");
  const auto side = std::find_if(route.begin(), route.end(), [](const RouteEntry& e) { return e.side; });
  REQUIRE(side != route.end());
  CHECK(canLaunch(*side));
}
