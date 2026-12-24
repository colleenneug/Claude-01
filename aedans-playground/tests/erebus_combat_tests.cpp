// Erebus Cradle's guns, Cybers and health on this engine (erebus/Combat.h,
// erebus/MissionWorld.h), with no window and no GPU:
//   - the geometry: rays against boxes and spheres, bodies pushed out of walls;
//   - the gun: head and body spheres, walls stop rounds, pellets scatter the
//     same way twice, piercing rounds, reloads, a launcher's burst;
//   - the Cyber: asleep until its room's trigger, then hunting; hits reduced
//     by armour; the harness (down, up again with 60%, out) and failure;
//   - Mission 1 played start to finish by a bot that walks and shoots;
//   - the gun basics (GunMotion.h): each kind's reload starts and ends with
//     the gun and both hands where they rest, a magazine leaves and a new
//     one is seated, shells go in one at a time, kicks settle, and the
//     swap, sprint and dry click start and end in place;
//   - the Marauder's and Scarab's attacks: the Marauder raises its cannon
//     and holds it before it fires, hides behind a crate (crouched, its hit
//     spheres down) and comes up to shoot; the Scarab coils, darts in,
//     bites, springs back and misses a target that stepped away, climbs
//     over a crate in its way rather than round it, and calls its swarm;
//   - the Thrall's, Drone's, Warden's and Colossus's attacks: the Thrall
//     winds up before its blow and misses a target that backed off; the
//     Drone climbs, swoops at where you were and misses a target that
//     stepped aside; the Warden's beam lags a moving target and its shot
//     goes down the beam; the Colossus swings its cannon round and holds
//     before the shell, and up close smashes the ground;
//   - waking up (on its knees, then up before it can move) and arriving
//     (dropped off a landing ship), and THE CAUSEWAY's Marauders coming up
//     out of the marsh in threes;
//   - co-op: a client's replica predicting its own movement exactly as the
//     server moves it, and turning the server's snapshots into events.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/Bot.h"
#include "playground/game/erebus/Combat.h"
#include "playground/game/erebus/GunMotion.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/game/erebus/Profile.h"

#include <algorithm>
#include <cmath>
#include <numbers>
#include <set>
#include <string>
#include <vector>

#include <glm/geometric.hpp>

using namespace playground;
using namespace playground::game::erebus;

namespace {

constexpr f32 kDt = 1.0f / 120.0f;
constexpr f32 kPi = std::numbers::pi_v<f32>;

const ContentLibrary& library() {
  static const ContentLibrary loaded = [] {
    auto result = ContentLibrary::load(EREBUS_CONTENT_DIR);
    REQUIRE(result.has_value());
    return std::move(*result);
  }();
  return loaded;
}

const EnemyType& scarab() { return *library().enemy("scarab"); }
const EnemyType& marauder() { return *library().enemy("marauder"); }
const EnemyType& thrall() { return *library().enemy("thrall"); }
const EnemyType& drone() { return *library().enemy("drone"); }
const EnemyType& warden() { return *library().enemy("warden"); }
const EnemyType& colossus() { return *library().enemy("colossus"); }

// A gun with round numbers: no spread, 10 a round, x2 to the head.
WeaponDef testGun() {
  WeaponDef def;
  def.id = "test";
  def.damage = 10.0f;
  def.headshotMultiplier = 2.0f;
  def.fireInterval = 0.1f;
  def.reloadTime = 1.0f;
  def.magSize = 5;
  def.reserveAmmo = 7;
  def.range = 100.0f;
  return def;
}

Hostile standingAt(glm::vec3 feet) {
  Hostile h;
  h.spawn(scarab(), feet);
  return h;
}

std::unique_ptr<MissionWorld> makeMission(std::span<const Loadout> players = {}, bool armed = false) {
  MissionDef def = *library().mission("tutorial_earth");
  def.startUnarmed = !armed;
  auto world = MissionWorld::create(def, library(), nullptr, players);
  REQUIRE_MESSAGE(world.has_value(), (world ? "" : world.error().message));
  return std::move(*world);
}

}  // namespace

// ---------------------------------------------------------------- geometry

TEST_CASE("rays: into a box at its face, through a sphere at its surface, nothing behind") {
  const Collider box{.min = {4.0f, -1.0f, -1.0f}, .max = {6.0f, 1.0f, 1.0f}};
  CHECK(rayBox({0, 0, 0}, {1, 0, 0}, box) == doctest::Approx(4.0f));
  CHECK(rayBox({0, 0, 0}, {-1, 0, 0}, box) >= kNoHit);
  CHECK(rayBox({5, 0, 0}, {1, 0, 0}, box) == doctest::Approx(0.0f));  // from inside
  CHECK(raySphere({0, 0, 0}, {0, 0, 1}, {0, 0, 10}, 2.0f) == doctest::Approx(8.0f));
  CHECK(raySphere({0, 0, 0}, {0, 0, -1}, {0, 0, 10}, 2.0f) < 0.0f);
  CHECK(raySphere({0, 0, 0}, {0, 0, 1}, {3, 0, 10}, 2.0f) < 0.0f);
  const Collider wall{.min = {-1.0f, 0.0f, 4.0f}, .max = {1.0f, 3.0f, 5.0f}};
  CHECK_FALSE(clearLine({0, 1, 0}, {0, 1, 10}, std::span(&wall, 1)));
  CHECK(clearLine({0, 1, 0}, {0, 1, 3.9f}, std::span(&wall, 1)));
}

TEST_CASE("bodies: pushed out of a wall the short way; a knee-high box is a step") {
  const std::vector<Collider> boxes{{.min = {0.0f, 0.0f, -5.0f}, .max = {1.0f, 3.0f, 5.0f}},     // a wall
                                    {.min = {-6.0f, 0.0f, -1.0f}, .max = {-4.0f, 0.4f, 1.0f}}};  // a crate
  glm::vec3 feet{0.1f, 0.0f, 0.0f};
  CHECK(resolveBody(boxes, 0.0f, feet, 0.5f, 1.8f));
  CHECK(feet.x == doctest::Approx(-0.5f));
  CHECK(feet.z == doctest::Approx(0.0f));
  glm::vec3 onCrate{-5.0f, 0.0f, 0.0f};
  resolveBody(boxes, 0.0f, onCrate, 0.5f, 1.8f);
  CHECK(onCrate.y == doctest::Approx(0.4f));
}

// ---------------------------------------------------------------- the gun

TEST_CASE("a round: the head is worth the multiplier, the body is not, a wall stops it") {
  const WeaponDef def = testGun();
  Weapon gun = Weapon::from(def);
  std::vector<Hostile> foes{standingAt({0.0f, 0.0f, 10.0f})};
  std::vector<ShotResult> out;
  const glm::vec3 eye{0.0f, foes[0].headCentre().y, 0.0f};
  gun.fire(eye, {0, 0, 1}, {}, foes, out);
  REQUIRE(out.size() == 1);
  CHECK(out[0].hitHostile);
  CHECK(out[0].headshot);
  CHECK(out[0].damage == doctest::Approx(20.0f));
  CHECK(gun.ammoInMag == 4);

  gun.cooldown = 0.0f;
  gun.fire({0.0f, foes[0].bodyCentre().y, 0.0f}, {0, 0, 1}, {}, foes, out);
  REQUIRE(out.size() == 1);
  CHECK_FALSE(out[0].headshot);
  CHECK(out[0].damage == doctest::Approx(10.0f));

  const Collider wall{.min = {-2.0f, 0.0f, 5.0f}, .max = {2.0f, 3.0f, 5.5f}};
  gun.cooldown = 0.0f;
  gun.fire(eye, {0, 0, 1}, std::span(&wall, 1), foes, out);
  REQUIRE(out.size() == 1);
  CHECK_FALSE(out[0].hitHostile);
  CHECK(out[0].point.z == doctest::Approx(5.0f - 0.04f));
}

TEST_CASE("the fire interval, an empty magazine, and a reload from the reserve") {
  const WeaponDef def = testGun();
  Weapon gun = Weapon::from(def);
  std::vector<ShotResult> out;
  gun.fire({}, {0, 0, 1}, {}, {}, out);
  CHECK_FALSE(gun.canFire());  // 0.1 s between rounds
  gun.update(0.1f);
  CHECK(gun.canFire());
  for (int i = 0; i < 10; ++i) {
    gun.fire({}, {0, 0, 1}, {}, {}, out);
    gun.update(0.1f);
  }
  CHECK(gun.ammoInMag == 0);
  CHECK_FALSE(gun.canFire());
  gun.startReload();
  CHECK(gun.reloading);
  gun.update(0.5f);
  CHECK(gun.ammoInMag == 0);  // not yet
  gun.update(0.6f);
  CHECK_FALSE(gun.reloading);
  CHECK(gun.ammoInMag == 5);
  CHECK(gun.reserveAmmo == 2);
  gun.startReload();  // full: nothing to do
  CHECK_FALSE(gun.reloading);
}

TEST_CASE("pellets scatter the same way for the same trigger pull, and add up on one Cyber") {
  WeaponDef def = testGun();
  def.pellets = 8;
  def.spread = 0.04f;
  Weapon a = Weapon::from(def), b = Weapon::from(def);
  std::vector<Hostile> foes{standingAt({0.0f, 0.0f, 6.0f})};
  std::vector<ShotResult> outA, outB;
  const glm::vec3 eye{0.0f, foes[0].bodyCentre().y, 0.0f};
  a.fire(eye, {0, 0, 1}, {}, foes, outA);
  b.fire(eye, {0, 0, 1}, {}, foes, outB);
  REQUIRE(outA.size() == 1);  // one entry for the one Cyber
  REQUIRE(outB.size() == 1);
  CHECK(outA[0].damage == outB[0].damage);
  CHECK(outA[0].damage >= 8 * 10.0f);  // at 6 m every pellet lands
}

TEST_CASE("a piercing round strikes every Cyber on its line; an ordinary one the first") {
  WeaponDef def = testGun();
  std::vector<Hostile> line{standingAt({0.0f, 0.0f, 5.0f}), standingAt({0.0f, 0.0f, 9.0f})};
  std::vector<ShotResult> out;
  const glm::vec3 eye{0.0f, line[0].bodyCentre().y, 0.0f};
  Weapon plain = Weapon::from(def);
  plain.fire(eye, {0, 0, 1}, {}, line, out);
  REQUIRE(out.size() == 1);
  CHECK(out[0].hostileIndex == 0);
  def.pierce = true;
  Weapon lance = Weapon::from(def);
  lance.fire(eye, {0, 0, 1}, {}, line, out);
  CHECK(out.size() == 2);
}

TEST_CASE("a launcher's round flies, falls, and bursts: full on what it struck, less at the edge") {
  WeaponDef def = testGun();
  def.projectileSpeed = 30.0f;
  def.splash = 4.0f;
  def.damage = 50.0f;
  Weapon tube = Weapon::from(def);
  REQUIRE(tube.launcher());
  REQUIRE(tube.launch());
  std::vector<Hostile> foes{standingAt({0.0f, 0.0f, 10.0f}), standingAt({2.0f, 0.0f, 10.0f})};
  Projectile p = tube.launchRound({0.0f, foes[0].bodyCentre().y + 0.08f, 0.0f}, {0, 0, 1}, 0);
  glm::vec3 at{0.0f};
  i32 direct = -1;
  bool burst = false;
  for (int i = 0; i < 120 && !burst; ++i) burst = stepProjectile(p, kDt, {}, 0.0f, foes, at, direct);
  REQUIRE(burst);
  CHECK(direct == 0);
  const std::vector<BlastHit> hits = blast(at, def.splash, def.damage, direct, foes);
  REQUIRE(hits.size() == 2);
  CHECK(hits[0].damage == doctest::Approx(50.0f));
  CHECK(hits[1].damage < 50.0f);
  CHECK(hits[1].damage > 50.0f * 0.4f - 1e-3f);
}

// ---------------------------------------------------------------- the Cyber

TEST_CASE("a Cyber: chases from 40 m, attacks in range on its timer, sidesteps nothing in the open") {
  Hostile h;
  h.spawn(thrall(), {0.0f, 0.0f, 30.0f});  // a swing (the Scarab lunges: below)
  const glm::vec3 you{0.0f};
  h.update(kDt, you, {}, 0.0f);
  CHECK(h.state == HostileState::Chase);
  int attacks = 0;
  for (int i = 0; i < static_cast<int>(20.0f / kDt); ++i) attacks += h.update(kDt, you, {}, 0.0f) ? 1 : 0;
  CHECK(h.state == HostileState::Attack);
  CHECK(glm::length(h.pos) < thrall().attackRange);
  CHECK(attacks >= 5);
  CHECK(h.stuckT == doctest::Approx(0.0f));
}

// ------------------------------------------- the Marauder's and Scarab's attacks

TEST_CASE("the Marauder: raises its cannon and holds it levelled before the first shot, kicks on the shot") {
  REQUIRE(marauder().attack == AttackStyle::Aim);
  Hostile h;
  h.spawn(marauder(), {0.0f, 0.0f, 15.0f});
  h.cooldown = 0.0f;  // ready the moment it is in range
  const glm::vec3 you{0.0f};
  f32 firedAt = -1.0f, levelledAt = -1.0f;
  for (int i = 0; i < static_cast<int>(4.0f / kDt) && firedAt < 0.0f; ++i) {
    const f32 now = static_cast<f32>(i) * kDt;
    if (h.update(kDt, you, {}, 0.0f)) firedAt = now;
    if (levelledAt < 0.0f && h.aimRaise >= 1.0f) levelledAt = now;
  }
  REQUIRE(firedAt > 0.0f);
  REQUIRE(levelledAt >= 0.0f);
  CHECK(h.state == HostileState::Attack);
  // Up from the hip, then the charge: never a snap shot.
  CHECK(levelledAt >= kCyber.aimRaiseSeconds - 2.0f * kDt);
  CHECK(firedAt - levelledAt >= kCyber.aimHold - 2.0f * kDt);
  CHECK(h.sinceAttack == doctest::Approx(0.0f));
  CHECK(glm::length(h.aimPoint - glm::vec3(0.0f, 1.2f, 0.0f)) < 1e-3f);
  // Out of range, it lowers the cannon again.
  for (int i = 0; i < static_cast<int>(1.0f / kDt); ++i) h.update(kDt, {0.0f, 0.0f, 60.0f}, {}, 0.0f);
  CHECK(h.state == HostileState::Chase);
  CHECK(h.aimRaise == doctest::Approx(0.0f));
}

TEST_CASE("the Marauder: ducks behind a crate (hit spheres down, out of sight), comes up to fire, ducks again") {
  REQUIRE(marauder().takesCover);
  // A chest-high crate 2 m in front of where it stops, between it and you.
  const std::vector<Collider> crate{{.min = {-1.0f, 0.0f, 11.0f}, .max = {1.0f, 1.4f, 12.0f}}};
  Hostile h;
  h.spawn(marauder(), {0.0f, 0.0f, 16.0f});
  const glm::vec3 you{0.0f};
  bool hid = false, peeked = false, hidAgain = false;
  int shots = 0;
  f32 lowest = 1e9f;
  for (int i = 0; i < static_cast<int>(12.0f / kDt); ++i) {
    if (h.update(kDt, you, crate, 0.0f)) {
      ++shots;
      // It only ever fires up out of cover, where you can see it.
      CHECK(h.crouch < 0.1f);
      CHECK(clearLine({0.0f, 1.55f, 0.0f}, h.headCentre(), crate));
    }
    if (h.cover == CoverPhase::Hidden && h.crouch >= 1.0f) {
      if (shots == 0) hid = true;
      else hidAgain = true;
      lowest = std::min(lowest, h.headCentre().y);
      // Down behind it, you cannot see its head.
      CHECK_FALSE(clearLine({0.0f, 1.55f, 0.0f}, h.headCentre(), crate));
    }
    peeked = peeked || h.cover == CoverPhase::Peeking;
  }
  CHECK(hid);
  CHECK(peeked);
  CHECK(hidAgain);
  CHECK(shots >= 2);
  CHECK(h.lowCover);
  CHECK(h.pos.z > 12.0f);  // on the far side of the crate from you
  CHECK(lowest < marauder().height * 0.93f - marauder().height * kCyber.duck + 1e-3f);
}

TEST_CASE("the Marauder: behind a tall pillar it stands hidden and steps out past the edge to fire") {
  const std::vector<Collider> pillar{{.min = {-0.8f, 0.0f, 10.5f}, .max = {0.8f, 3.2f, 11.5f}}};
  Hostile h;
  h.spawn(marauder(), {0.0f, 0.0f, 15.0f});
  const glm::vec3 you{0.0f};
  int shots = 0;
  bool hidden = false;
  for (int i = 0; i < static_cast<int>(12.0f / kDt); ++i) {
    if (h.update(kDt, you, pillar, 0.0f)) {
      ++shots;
      CHECK(std::abs(h.pos.x) > 0.8f);  // out past the edge
    }
    if (h.cover == CoverPhase::Hidden && glm::length(h.pos - h.hideSpot) < 0.1f) {
      hidden = true;
      CHECK_FALSE(clearLine({0.0f, 1.55f, 0.0f}, h.headCentre(), pillar));
      CHECK(h.crouch == doctest::Approx(0.0f));
    }
  }
  CHECK_FALSE(h.lowCover);
  CHECK(hidden);
  CHECK(shots >= 2);
}

TEST_CASE("the Scarab: coils, darts in, bites, springs back; a target that steps away is missed") {
  REQUIRE(scarab().attack == AttackStyle::Lunge);
  // Alert, in range and ready: it starts to lunge within a few steps.
  auto ready = [](Hostile& c, glm::vec3 at) {
    c.cooldown = 0.0f;
    for (int i = 0; i < 4 && !c.lunging(); ++i) c.update(kDt, at, {}, 0.0f);
  };
  Hostile h = standingAt({0.0f, 0.0f, 1.8f});
  const glm::vec3 you{0.0f};
  ready(h, you);
  REQUIRE(h.lunging());
  const f32 start = h.pos.z;
  f32 nearest = start;
  bool landed = false;
  f32 landedAt = -1.0f;
  for (int i = 0; i < static_cast<int>(1.5f / kDt) && h.lunging(); ++i) {
    if (h.update(kDt, you, {}, 0.0f)) {
      landed = true;
      landedAt = h.lungeT;
    }
    nearest = std::min(nearest, h.pos.z);
  }
  CHECK(landed);
  CHECK(landedAt == doctest::Approx(kCyber.coilSeconds + kCyber.dartSeconds).epsilon(0.05));
  CHECK(nearest < start - 0.5f);                                // it darted in
  CHECK(nearest > scarab().radius + 0.3f);                      // to you, not through you
  CHECK(h.pos.z > nearest + kCyber.springBack - 0.1f);          // and sprang back out
  CHECK_FALSE(h.lunging());

  // Again, but you step back 3 m while it coils: the jaws close on air.
  Hostile miss = standingAt({0.0f, 0.0f, 1.8f});
  ready(miss, you);
  REQUIRE(miss.lunging());
  bool bitYou = false;
  for (int i = 0; i < static_cast<int>(0.6f / kDt); ++i) bitYou = miss.update(kDt, {0.0f, 0.0f, -3.0f}, {}, 0.0f) || bitYou;
  CHECK_FALSE(bitYou);
  CHECK_FALSE(miss.bit);
}

TEST_CASE("the Scarab: climbs up and over a crate in its way instead of going round it") {
  REQUIRE(scarab().climbs);
  // A long low wall across its path, too wide to walk round in the time.
  const std::vector<Collider> wall{{.min = {-12.0f, 0.0f, 9.0f}, .max = {12.0f, 1.6f, 10.0f}}};
  Hostile h = standingAt({0.0f, 0.0f, 16.0f});
  const glm::vec3 you{0.0f};
  bool climbed = false;
  f32 highest = 0.0f;
  for (int i = 0; i < static_cast<int>(6.0f / kDt) && h.pos.z > 4.0f; ++i) {
    h.update(kDt, you, wall, 0.0f);
    climbed = climbed || h.climbing;
    highest = std::max(highest, h.pos.y);
  }
  CHECK(climbed);
  CHECK(highest == doctest::Approx(1.6f).epsilon(0.02));  // up on top...
  CHECK(h.pos.z < 9.0f);                                   // ...and over
  CHECK(h.pos.y == doctest::Approx(0.0f));                 // down the far side
  CHECK(std::abs(h.pos.x) < 2.0f);                         // straight over, not round
  // Nothing taller than climbMaxTop: an arena's wall is not a way out.
  const std::vector<Collider> tall{{.min = {-12.0f, 0.0f, 9.0f}, .max = {12.0f, 6.0f, 10.0f}}};
  Hostile stuck = standingAt({0.0f, 0.0f, 16.0f});
  for (int i = 0; i < static_cast<int>(3.0f / kDt); ++i) {
    stuck.update(kDt, you, tall, 0.0f);
    CHECK_FALSE(stuck.climbing);
  }
  CHECK(stuck.pos.y == doctest::Approx(0.0f));
}

// --------------------------- the Thrall's, Drone's, Warden's and Colossus's attacks

TEST_CASE("the Thrall: winds up before the blow lands; back off in the wind-up and it misses") {
  REQUIRE(thrall().attack == AttackStyle::Swing);
  auto ready = [](Hostile& c, glm::vec3 at) {
    c.cooldown = 0.0f;
    for (int i = 0; i < 6 && !c.swinging(); ++i) c.update(kDt, at, {}, 0.0f);
  };
  const glm::vec3 you{0.0f};
  Hostile h;
  h.spawn(thrall(), {0.0f, 0.0f, 1.8f});
  ready(h, you);
  REQUIRE(h.swinging());
  const f32 start = h.pos.z;
  f32 landedAt = -1.0f;
  for (int i = 0; i < static_cast<int>(2.0f / kDt) && h.swinging(); ++i) {
    if (h.update(kDt, you, {}, 0.0f) && landedAt < 0.0f) landedAt = h.swingT;
  }
  // The tell first: the blow comes only after the whole wind-up.
  CHECK(landedAt == doctest::Approx(kCyber.windupSeconds + kCyber.strikeSeconds).epsilon(0.05));
  CHECK(h.swingHit);
  CHECK(h.pos.z < start);                       // it stepped in with the blow
  CHECK(h.pos.z > thrall().radius + 0.3f);      // to you, not through you
  CHECK(h.sinceAttack > kCyber.followSeconds - 2.0f * kDt);

  // You back off 3 m the moment it starts winding up: the blow cuts air.
  Hostile miss;
  miss.spawn(thrall(), {0.0f, 0.0f, 1.8f});
  ready(miss, you);
  REQUIRE(miss.swinging());
  bool hit = false;
  for (int i = 0; i < static_cast<int>(1.3f / kDt); ++i) hit = miss.update(kDt, {0.0f, 0.0f, -3.0f}, {}, 0.0f) || hit;
  CHECK_FALSE(hit);
  CHECK_FALSE(miss.swingHit);
}

TEST_CASE("the dive: climbs, swoops down at where you were and pulls up; step aside and it misses") {
  // The Drone strikes with its blades now (a swing, below); the dive stays
  // for any Cyber that names it, tried here on a Drone that dives.
  REQUIRE(drone().attack == AttackStyle::Swing);
  static const EnemyType diver = [] {
    EnemyType t = drone();
    t.attack = AttackStyle::Dive;
    return t;
  }();
  auto ready = [](Hostile& c, glm::vec3 at) {
    c.cooldown = 0.0f;
    for (int i = 0; i < 6 && !c.diving(); ++i) c.update(kDt, at, {}, 0.0f);
  };
  const glm::vec3 you{0.0f};
  Hostile h;
  h.spawn(diver, {0.0f, 0.0f, 5.0f});
  ready(h, you);  // from 5 m: a dive needs no closer than diveStart
  REQUIRE(h.diving());
  bool landed = false;
  f32 highest = 0.0f, lowest = 0.0f, landedAt = -1.0f, nearest = 99.0f;
  for (int i = 0; i < static_cast<int>(2.0f / kDt) && h.diving(); ++i) {
    if (h.update(kDt, you, {}, 0.0f)) {
      landed = true;
      landedAt = h.diveT;
    }
    highest = std::max(highest, h.lift);
    lowest = std::min(lowest, h.lift);
    nearest = std::min(nearest, glm::length(h.pos));
  }
  CHECK(landed);
  CHECK(landedAt == doctest::Approx(kCyber.riseSeconds + kCyber.swoopSeconds).epsilon(0.05));
  CHECK(highest > kCyber.diveHeight * 0.95f);   // up it went...
  CHECK(lowest < -kCyber.diveLow * 0.9f);       // ...and down at you
  CHECK(nearest < 1.5f);
  CHECK(h.lift > 0.5f);                          // pulling back up as the dive ends
  CHECK(h.bodyCentre().y > diver.height * 0.55f + 0.5f);  // the hit spheres go with it

  // You step 3.5 m aside the moment it commits: the swoop finds nobody.
  Hostile miss;
  miss.spawn(diver, {0.0f, 0.0f, 5.0f});
  ready(miss, you);
  REQUIRE(miss.diving());
  bool hit = false;
  for (int i = 0; i < static_cast<int>(1.4f / kDt) && miss.diving(); ++i) {
    const glm::vec3 at = miss.diveT > kCyber.riseSeconds + 0.02f ? glm::vec3(3.5f, 0.0f, 0.0f) : you;
    hit = miss.update(kDt, at, {}, 0.0f) || hit;
  }
  CHECK_FALSE(hit);
  CHECK_FALSE(miss.bit);
}

TEST_CASE("the Drone: hovers in front of you and strikes with its blades, never passing through") {
  const glm::vec3 you{0.0f};
  Hostile h;
  h.spawn(drone(), {0.0f, 0.0f, 1.8f});
  h.cooldown = 0.0f;
  bool hit = false;
  f32 nearest = 99.0f;
  for (int i = 0; i < static_cast<int>(2.5f / kDt); ++i) {
    hit = h.update(kDt, you, {}, 0.0f) || hit;
    nearest = std::min(nearest, glm::length(glm::vec2(h.pos.x, h.pos.z)));
    CHECK_FALSE(h.diving());
  }
  CHECK(hit);                                   // the blades land
  CHECK(nearest > drone().radius + 0.3f);       // and it stays in front of you
}

TEST_CASE("the Warden: its beam follows you but lags; it fires down the beam, so keep moving and it misses") {
  REQUIRE(warden().attack == AttackStyle::Track);
  REQUIRE(warden().takesCover);
  const glm::vec3 you{0.0f};
  Hostile h;
  h.spawn(warden(), {0.0f, 0.0f, 15.0f});
  h.cooldown = 0.0f;
  f32 levelledAt = -1.0f, firedAt = -1.0f;
  bool hit = false;
  for (int i = 0; i < static_cast<int>(6.0f / kDt) && firedAt < 0.0f; ++i) {
    const f32 now = static_cast<f32>(i) * kDt;
    const bool landed = h.update(kDt, you, {}, 0.0f);
    if (h.sinceAttack == 0.0f) {
      firedAt = now;
      hit = landed;
    }
    if (levelledAt < 0.0f && h.aimRaise >= 1.0f) levelledAt = now;
  }
  REQUIRE(firedAt > 0.0f);
  // Standing still, the beam settles on you and the shot lands, after the
  // whole hold: patient, never a snap shot.
  CHECK(hit);
  CHECK(h.trackHit);
  CHECK(firedAt - levelledAt >= kCyber.trackHold - 2.0f * kDt);
  CHECK(glm::length(h.trackPoint - h.aimPoint) < 0.05f);

  // Running across its front at 5 m/s, faster than the beam can follow:
  // it fires, and every shot goes where you were.
  Hostile m;
  m.spawn(warden(), {0.0f, 0.0f, 15.0f});
  m.cooldown = 0.0f;
  int shots = 0, hits = 0;
  for (int i = 0; i < static_cast<int>(4.0f / kDt); ++i) {
    const glm::vec3 running{-8.0f + 5.0f * static_cast<f32>(i) * kDt, 0.0f, 0.0f};
    hits += m.update(kDt, running, {}, 0.0f) ? 1 : 0;
    shots += m.sinceAttack == 0.0f ? 1 : 0;
  }
  CHECK(shots >= 1);
  CHECK(hits == 0);
  CHECK_FALSE(m.trackHit);
}

TEST_CASE("the Warden: behind a crate it comes up in time to hold its beam on you, and fires from there") {
  const std::vector<Collider> crate{{.min = {-1.2f, 0.0f, 12.6f}, .max = {1.2f, 1.45f, 13.6f}}};
  Hostile h;
  h.spawn(warden(), {0.5f, 0.0f, 17.0f});
  const glm::vec3 you{0.0f};
  bool hid = false;
  int shots = 0;
  for (int i = 0; i < static_cast<int>(10.0f / kDt); ++i) {
    h.update(kDt, you, crate, 0.0f);
    if (h.cover == CoverPhase::Hidden && h.crouch >= 1.0f) hid = true;
    if (h.sinceAttack == 0.0f) {
      ++shots;
      CHECK(h.crouch < 0.1f);  // up out of cover for the shot
    }
  }
  CHECK(hid);
  CHECK(shots >= 2);
}

TEST_CASE("the Colossus: swings its cannon round and braces before the shell; up close it smashes the ground") {
  REQUIRE(colossus().attack == AttackStyle::Cannon);
  REQUIRE(colossus().slams);
  const glm::vec3 you{0.0f};
  Hostile h;
  h.spawn(colossus(), {0.0f, 0.0f, 15.0f});
  h.cooldown = 0.0f;
  f32 levelledAt = -1.0f, firedAt = -1.0f;
  for (int i = 0; i < static_cast<int>(6.0f / kDt) && firedAt < 0.0f; ++i) {
    const f32 now = static_cast<f32>(i) * kDt;
    if (h.update(kDt, you, {}, 0.0f)) firedAt = now;
    if (levelledAt < 0.0f && h.aimRaise >= 1.0f) levelledAt = now;
  }
  REQUIRE(firedAt > 0.0f);
  CHECK(levelledAt >= kCyber.cannonSwingSeconds - 2.0f * kDt);   // the swing round off its back
  CHECK(firedAt - levelledAt >= kCyber.cannonHold - 2.0f * kDt);  // braced, then the shell
  CHECK_FALSE(h.slammed);
  CHECK_FALSE(h.slamming());  // 15 m off: it shoots

  // 4 m off: both arms up, then down onto the ground, the slam flagged for
  // the caller (who hurts everyone within slamRadius).
  Hostile s;
  s.spawn(colossus(), {0.0f, 0.0f, 4.0f});
  f32 slamAt = -1.0f;
  for (int i = 0; i < static_cast<int>(3.0f / kDt) && slamAt < 0.0f; ++i) {
    if (s.update(kDt, you, {}, 0.0f) && s.slammed) slamAt = s.slamT;
  }
  CHECK(slamAt == doctest::Approx(kCyber.slamRaise + kCyber.slamDrop).epsilon(0.05));
  CHECK(s.sinceSlam == doctest::Approx(0.0f));
  // ...and not again until slamEvery has gone by.
  int again = 0;
  for (int i = 0; i < static_cast<int>((kCyber.slamEvery - 0.5f) / kDt); ++i) {
    s.update(kDt, you, {}, 0.0f);
    again += s.slammed ? 1 : 0;
  }
  CHECK(again == 0);
}

// ------------------------------------------------- waking up and arriving

TEST_CASE("waking up: on its knees asleep; woken, it gets up before it can move or hit; shot awake, quicker") {
  const glm::vec3 you{0.0f};
  Hostile h;
  h.spawn(thrall(), {0.0f, 0.0f, 1.5f});
  h.stunT = Hostile::kAsleep;
  CHECK(h.slump() == doctest::Approx(1.0f));
  CHECK(h.headCentre().y < thrall().height * 0.93f - 0.5f);  // slumped: its head is down
  h.wake();
  CHECK_FALSE(h.asleep());
  REQUIRE(h.waking());
  f32 upAfter = 0.0f;
  while (h.waking() && upAfter < 5.0f) {
    CHECK_FALSE(h.update(kDt, you, {}, 0.0f));
    CHECK(h.pos.z == doctest::Approx(1.5f));
    upAfter += kDt;
  }
  CHECK(upAfter == doctest::Approx(h.wakeLength()).epsilon(0.02));
  CHECK(h.slump() == doctest::Approx(0.0f));
  // Up, it comes for you.
  bool hit = false;
  for (int i = 0; i < static_cast<int>(3.0f / kDt); ++i) hit = h.update(kDt, you, {}, 0.0f) || hit;
  CHECK(hit);

  // Shot in its sleep it is jolted awake, and up sooner.
  Hostile s;
  s.spawn(thrall(), {0.0f, 0.0f, 1.5f});
  s.stunT = Hostile::kAsleep;
  CHECK_FALSE(s.takeDamage(1.0f));
  REQUIRE(s.waking());
  f32 shotUp = 0.0f;
  while (s.waking() && shotUp < 5.0f) {
    s.update(kDt, you, {}, 0.0f);
    shotUp += kDt;
  }
  CHECK(shotUp == doctest::Approx(s.wakeLength() - kCyber.wakeShot).epsilon(0.03));
}

TEST_CASE("arriving: off a landing ship it drops from the bay, lands, gets up, then comes for you") {
  const glm::vec3 you{0.0f};
  Hostile h;
  h.spawn(thrall(), {0.0f, 0.0f, 10.0f});
  h.arrive();
  CHECK(h.lift > kCyber.shipHeight * 0.8f);  // in the ship's bay
  const f32 landAt = kCyber.shipInSeconds + kCyber.dropSeconds;
  f32 t = 0.0f, freeAt = -1.0f, liftAtHalfDrop = -1.0f;
  for (int i = 0; i < static_cast<int>(4.0f / kDt) && freeAt < 0.0f; ++i) {
    h.update(kDt, you, {}, 0.0f);
    t += kDt;
    if (liftAtHalfDrop < 0.0f && t >= kCyber.shipInSeconds + kCyber.dropSeconds * 0.5f) liftAtHalfDrop = h.lift;
    if (t < landAt + kCyber.landSeconds - kDt) CHECK(h.pos.z == doctest::Approx(10.0f));  // can't move yet
    if (!h.waking()) freeAt = t;
  }
  CHECK(liftAtHalfDrop > 0.5f);
  CHECK(liftAtHalfDrop < kCyber.shipHeight - 1.0f);
  CHECK(h.lift == doctest::Approx(0.0f));
  CHECK(freeAt == doctest::Approx(landAt + kCyber.landSeconds).epsilon(0.02));
  CHECK(h.state == HostileState::Chase);
  for (int i = 0; i < static_cast<int>(1.0f / kDt); ++i) h.update(kDt, you, {}, 0.0f);
  CHECK(h.pos.z < 9.0f);  // on its way
  // The ship's clock runs till it has climbed away.
  for (int i = 0; i < static_cast<int>(2.0f / kDt); ++i) h.update(kDt, you, {}, 0.0f);
  CHECK(h.arriveT < 0.0f);
}

TEST_CASE("THE CAUSEWAY: Marauders wait under the marsh out of reach, and come up in threes when you come near") {
  MissionDef def = *library().mission("earth_causeway");
  REQUIRE(std::any_of(def.waves.begin(), def.waves.end(), [](const WaveSpawn& w) { return w.marsh; }));
  auto made = MissionWorld::create(def, library(), nullptr, {});
  REQUIRE(made.has_value());
  MissionWorld& world = **made;
  std::vector<usize> marsh;
  for (usize i = 0; i < world.hostiles().size(); ++i) {
    if (world.hostiles()[i].buried) marsh.push_back(i);
  }
  REQUIRE_FALSE(marsh.empty());
  for (usize i : marsh) {
    const Hostile& h = world.hostiles()[i];
    CHECK(h.type->id == "marauder");
    CHECK(h.asleep());
    CHECK_FALSE(h.shootable());
    CHECK(h.headCentre().y < 0.0f);  // under the floor
  }
  for (usize i : marsh) {
    const f32 hp = world.hostiles()[i].hp;
    world.hurtHostile(i, 1.0e6f);
    CHECK(world.hostiles()[i].hp == doctest::Approx(hp));  // nothing reaches it down there
  }
  // Walk up to one: it comes up, and the ones waiting with it (its three).
  const usize first = marsh.front();
  const glm::vec3 at = world.hostiles()[first].pos;
  std::vector<usize> three;
  for (usize i : marsh) {
    if (glm::length(world.hostiles()[i].pos - at) <= kCyber.marshCall) three.push_back(i);
  }
  CHECK(three.size() <= 3);
  world.teleport(at + glm::vec3(kCyber.marshNotice * 0.6f, 0.0f, 0.0f));
  world.step(kDt, PlayerCommand{});
  for (usize i : three) {
    CHECK_FALSE(world.hostiles()[i].buried);
    CHECK(world.hostiles()[i].riseT >= 0.0f);
  }
  for (int i = 0; i < static_cast<int>((kCyber.marshRiseSeconds + 0.1f) / kDt); ++i) world.step(kDt, PlayerCommand{});
  for (usize i : three) {
    CHECK(world.hostiles()[i].shootable());
    CHECK(world.hostiles()[i].lift == doctest::Approx(0.0f));
  }
}

TEST_CASE("asleep is a stun with no end; being shot wakes it; killed, it is gone 1.4 s later") {
  Hostile h = standingAt({0.0f, 0.0f, 3.0f});
  h.stunT = Hostile::kAsleep;
  for (int i = 0; i < 240; ++i) CHECK_FALSE(h.update(kDt, {}, {}, 0.0f));
  CHECK(h.pos.z == doctest::Approx(3.0f));
  CHECK_FALSE(h.takeDamage(10.0f));
  CHECK_FALSE(h.asleep());
  CHECK(h.takeDamage(1000.0f));
  CHECK(h.state == HostileState::Dying);
  CHECK_FALSE(h.blocksShots());
  for (int i = 0; i < static_cast<int>(1.5f / kDt); ++i) h.update(kDt, {}, {}, 0.0f);
  CHECK(h.state == HostileState::Gone);
}

// ---------------------------------------------------------------- in the mission

TEST_CASE("Mission 1: every Cyber asleep until its room's trigger; the bedroom's wake on 'locker'") {
  auto world = makeMission();
  REQUIRE(world->hostiles().size() == 12);
  for (const Hostile& h : world->hostiles()) CHECK(h.asleep());
  world->teleport({1.2f, 0.0f, -21.0f});  // into the locker trigger, by the lockbox
  world->step(kDt, PlayerCommand{});
  CHECK(world->triggerFired("locker"));
  CHECK_FALSE(world->hostiles()[0].asleep());
  CHECK_FALSE(world->hostiles()[1].asleep());
  CHECK(world->hostiles()[2].asleep());  // the corridor's, still asleep
}

TEST_CASE("hits are reduced by doctrine and armour; down at zero, up again with 60%; out, and the mission fails") {
  Loadout tough;
  tough.maxHp = 100.0f;
  tough.damageReduction = 0.5f;
  tough.harness = 1;
  auto world = makeMission(std::span(&tough, 1));
  world->teleport({1.2f, 0.0f, -21.0f});  // wake the bedroom's two
  int hurts = 0;
  f32 firstHit = 0.0f;
  bool downed = false, revived = false, out = false, failed = false;
  for (int i = 0; i < static_cast<int>(240.0f / kDt) && !failed; ++i) {
    if (world->cutscenePlaying()) world->skipCutscene();
    world->step(kDt, PlayerCommand{});
    for (const MissionEvent& e : world->takeEvents()) {
      if (e.kind == MissionEvent::Kind::PlayerHurt && hurts++ == 0) firstHit = e.amount;
      downed = downed || e.kind == MissionEvent::Kind::PlayerDowned;
      if (e.kind == MissionEvent::Kind::PlayerRevived) {
        revived = true;
        CHECK(world->operative(0).hp == doctest::Approx(60.0f));
      }
      out = out || e.kind == MissionEvent::Kind::PlayerOut;
      failed = failed || e.kind == MissionEvent::Kind::MissionFailed;
    }
  }
  CHECK(firstHit == doctest::Approx(scarab().damage * 0.5f));
  CHECK(downed);
  CHECK(revived);
  CHECK(out);
  CHECK(failed);
  CHECK(world->failed());
}

TEST_CASE("loadoutFor: the doctrine's health and weapon; armour stacks multiplicatively") {
  Profile p;
  p.classId = "bulwark";
  p.equippedArmor = "";
  const ClassDef* bulwark = library().playerClass("bulwark");
  REQUIRE(bulwark != nullptr);
  Loadout l = loadoutFor(p, library());
  CHECK(l.issuedWeapon == bulwark->weaponId);
  CHECK(l.maxHp == doctest::Approx(bulwark->hp));
  CHECK(l.damageReduction == doctest::Approx(bulwark->damageReduction));
  const std::vector<ArmorDef>& armour = library().armor();
  REQUIRE_FALSE(armour.empty());
  p.equippedArmor = armour.back().id;
  l = loadoutFor(p, library());
  CHECK(l.damageReduction ==
        doctest::Approx(1.0f - (1.0f - bulwark->damageReduction) * (1.0f - armour.back().damageReduction)));
}

TEST_CASE("kills drop resupply: ammo, ammo, health, in that order") {
  auto world = makeMission({}, true);
  for (usize i = 0; i < 3; ++i) world->hurtHostile(i, 1e6f);
  REQUIRE(world->supplies().size() == 3);
  CHECK_FALSE(world->supplies()[0].health);
  CHECK_FALSE(world->supplies()[1].health);
  CHECK(world->supplies()[2].health);
  CHECK(world->operative(0).kills == 3);
  CHECK(world->operative(0).xp == static_cast<i32>(std::lround(scarab().xp * 3)));
}

// ---------------------------------------------------------------- Mission 1, played

namespace {
// MissionBot (erebus/Bot.h) playing alone: it skips the cutscenes; this
// counts what it did.
struct Bot {
  MissionWorld& world;
  MissionBot brain;
  u32 shots = 0, kills = 0, downs = 0;

  bool play(f32 seconds) {
    for (int i = 0; i < static_cast<int>(seconds / kDt); ++i) {
      if (world.cutscenePlaying() && !world.complete()) world.skipCutscene();
      world.step(kDt, brain.think(world));
      for (const MissionEvent& e : world.takeEvents()) {
        shots += e.kind == MissionEvent::Kind::Shot ? 1 : 0;
        kills += e.kind == MissionEvent::Kind::HostileKilled ? 1 : 0;
        downs += e.kind == MissionEvent::Kind::PlayerDowned ? 1 : 0;
      }
      if (world.complete() || world.failed()) break;
    }
    return world.complete();
  }
};
}  // namespace

TEST_CASE("end to end: Mission 1 played from waking up to the street clear, shooting every Cyber") {
  auto world = makeMission();
  world->start();
  Bot bot{.world = *world};
  const bool done = bot.play(300.0f);
  for (const Hostile& h : world->hostiles()) {
    if (h.alive()) {
      MESSAGE("left: ", h.type->id, " at ", h.pos.x, " ", h.pos.y, " ", h.pos.z, " state ", static_cast<int>(h.state),
              " in sight ", clearLine(world->playerEye(), h.bodyCentre(), world->colliders()));
    }
  }
  INFO("objective ", world->objectiveIndex(), ", hostiles left ", world->hostilesLeft(), ", shots ", bot.shots,
       ", downs ", bot.downs, ", at ", world->playerFeet().x, " ", world->playerFeet().z);
  CHECK(done);
  CHECK_FALSE(world->failed());
  CHECK(bot.kills == 12);
  CHECK(world->hostilesLeft() == 0);
  CHECK(world->operative(0).kills == 12);
  CHECK(world->operative(0).xp > 0);
  CHECK(world->heldWeapon() == "maul_12");
}

// ---------------------------------------------------------------- co-op replicas

TEST_CASE("co-op: a replica predicts its own body exactly as the server moves it") {
  const std::vector<Loadout> two{Loadout{.name = "ONE"}, Loadout{.name = "TWO"}};
  auto server = makeMission(two);
  auto client = makeMission(two);
  client->makeReplica(1);
  REQUIRE(server->operatives().size() == 2);
  // The same commands, applied on both: player 1 walks a loop, jumps.
  for (int i = 0; i < 360; ++i) {
    const f32 yaw = kPi * 0.5f + std::sin(static_cast<f32>(i) * 0.02f);
    const PlayerCommand walk{.move = {.move = {0.0f, 1.0f}, .forwardHeld = true, .jump = i == 100}, .yaw = yaw};
    const PlayerCommand none{};
    const PlayerCommand both[2] = {none, walk};
    server->step(kDt, both);
    client->predictLocal(kDt, 1, walk);
  }
  CHECK(glm::length(server->operative(1).feet - client->operative(1).feet) < 1e-3f);
  CHECK(glm::length(server->operative(1).feet - server->site().playerSpawn) > 3.0f);
  // Player 0 walked off on the server; the replica glides it to where the
  // server says once it hears (no jump: a few ticks).
  server->teleport(server->operative(0).feet + glm::vec3(1.5f, 0.0f, 0.0f), 0);
  client->applySnapshot(server->snapshot(1, {}), 1);
  client->stepReplica(kDt);
  const f32 firstTick = glm::length(client->operative(0).feet - server->operative(0).feet);
  CHECK(firstTick > 0.5f);
  for (int i = 0; i < 30; ++i) client->stepReplica(kDt);
  CHECK(glm::length(client->operative(0).feet - server->operative(0).feet) < 1e-3f);
}

TEST_CASE("co-op: the server's snapshot becomes the replica's events and state") {
  const std::vector<Loadout> two{Loadout{.name = "ONE"}, Loadout{.name = "TWO"}};
  auto server = makeMission(two);
  auto client = makeMission(two);
  client->makeReplica(1);
  server->teleport({1.2f, 0.0f, -21.0f}, 0);  // player 0 walks into 'locker'
  for (int i = 0; i < 200; ++i) server->step(kDt, std::span<const PlayerCommand>{});
  server->hurtHostile(0, 1e6f, 0);
  server->step(kDt, std::span<const PlayerCommand>{});
  (void)client->takeEvents();
  client->applySnapshot(server->snapshot(7, {}), 1);
  std::vector<MissionEvent::Kind> kinds;
  for (const MissionEvent& e : client->takeEvents()) kinds.push_back(e.kind);
  auto saw = [&](MissionEvent::Kind k) { return std::find(kinds.begin(), kinds.end(), k) != kinds.end(); };
  CHECK(saw(MissionEvent::Kind::TriggerFired));
  CHECK(saw(MissionEvent::Kind::ObjectiveDone));
  CHECK(saw(MissionEvent::Kind::HostileKilled));
  CHECK(client->triggerFired("locker"));
  CHECK(client->objectiveIndex() == server->objectiveIndex());
  CHECK(client->hostiles()[0].state == HostileState::Dying);
  CHECK_FALSE(client->hostiles()[1].asleep());
  CHECK(client->operative(0).kills == 1);
}

namespace {
bool nearly(glm::vec3 a, glm::vec3 b, f32 eps = 1e-4f) { return glm::length(a - b) <= eps; }
bool atRest(const GunOffset& o) { return nearly(o.move, glm::vec3(0.0f)) && nearly(o.tilt, glm::vec3(0.0f)); }
}  // namespace

TEST_CASE("gun basics: every kind's reload starts and ends with the gun and hands at rest") {
  for (const GunShape shape : kGunShapes) {
    CAPTURE(gunShapeName(shape));
    for (const bool empty : {false, true}) {
      for (const f32 t : {0.0f, 1.0f}) {
        const ReloadPose p = reloadPose(shape, t, 4, empty);
        CHECK(atRest(p.gun));
        CHECK(nearly(p.left.palm, leftRest(shape).palm));
        CHECK(nearly(p.right.palm, rightRest(shape).palm));
        CHECK(p.bolt == doctest::Approx(0.0f));
        CHECK(p.cover == doctest::Approx(0.0f));
        CHECK(p.lift == doctest::Approx(0.0f));
        CHECK(nearly(p.magMove, glm::vec3(0.0f)));
        CHECK_FALSE(p.roundInHand);
        CHECK_FALSE(p.dropShown);
      }
    }
    // Something moves in the middle: the gun is tipped over for it.
    const ReloadPose mid = reloadPose(shape, 0.5f, 4, false);
    CHECK_FALSE(atRest(mid.gun));
  }
}

TEST_CASE("gun basics: a magazine leaves the gun and a new one is seated; shells go in one at a time") {
  for (const GunShape shape : kGunShapes) {
    CAPTURE(gunShapeName(shape));
    const ReloadBeats beats = reloadBeats(shape, 5);
    REQUIRE(beats.out > 0.0f);
    REQUIRE(beats.in > beats.out);
    REQUIRE(beats.in < 1.0f);
    if (loadsSingly(shape)) {
      // A round in the left hand at some point, and the count climbing one
      // at a time to all of them.
      i32 last = 0, steps = 0;
      bool held = false;
      for (int i = 0; i <= 400; ++i) {
        const ReloadPose p = reloadPose(shape, static_cast<f32>(i) / 400.0f, 5, false);
        CHECK(p.roundsIn >= last);
        CHECK(p.roundsIn <= last + 1);
        if (p.roundsIn > last) ++steps;
        last = p.roundsIn;
        held = held || p.roundInHand;
      }
      CHECK(held);
      CHECK(last == 5);
      CHECK(steps == 5);
      CHECK(reloadPose(shape, 1.0f, 1, false).roundsIn == 1);
    } else {
      // Halfway between out and in, the magazine is out of the gun (in the
      // hand or gone); once seated it is home again.
      const ReloadPose away = reloadPose(shape, (beats.out + beats.in) * 0.5f, 5, false);
      CHECK((!away.magShown || glm::length(away.magMove) > 0.05f));
      const ReloadPose seated = reloadPose(shape, std::min(1.0f, beats.in + 0.01f), 5, false);
      CHECK(seated.magShown);
      CHECK(nearly(seated.magMove, glm::vec3(0.0f)));
    }
  }
  // A pistol and an SMG let theirs drop; the induction gun its spent cell.
  for (const GunShape shape : {GunShape::Pistol, GunShape::Smg, GunShape::Induction}) {
    const ReloadBeats beats = reloadBeats(shape, 5);
    CHECK(reloadPose(shape, beats.out + 0.05f, 5, false).dropShown);
  }
  // The LMG's feed cover is up while the box comes off; the grenade
  // launcher's drum is out while it loads.
  const ReloadBeats lmg = reloadBeats(GunShape::Lmg, 5);
  CHECK(reloadPose(GunShape::Lmg, lmg.out + 0.02f, 5, false).cover > 0.9f);
  const ReloadBeats drum = reloadBeats(GunShape::Grenade, 5);
  CHECK(reloadPose(GunShape::Grenade, (drum.out + drum.in) * 0.5f, 5, false).cover > 0.9f);
  // ARC LANCE: the rings go dark with the spent cell and come back up.
  const ReloadBeats arc = reloadBeats(GunShape::Induction, 5);
  CHECK(reloadPose(GunShape::Induction, arc.in, 5, false).charge < 0.2f);
  CHECK(reloadPose(GunShape::Induction, 0.99f, 5, false).charge == doctest::Approx(1.0f));
}

TEST_CASE("gun basics: an empty gun's reload works the action; a loaded one's does not") {
  // A pistol's slide is locked back through an empty reload until the rack.
  CHECK(reloadPose(GunShape::Pistol, 0.5f, 5, true).bolt == doctest::Approx(1.0f));
  CHECK(reloadPose(GunShape::Pistol, 0.5f, 5, false).bolt == doctest::Approx(0.0f));
  for (const GunShape shape : {GunShape::Rifle, GunShape::Carbine, GunShape::Marksman, GunShape::Smg, GunShape::Shotgun}) {
    CAPTURE(gunShapeName(shape));
    f32 most = 0.0f, mostLoaded = 0.0f;
    for (int i = 0; i <= 200; ++i) {
      const f32 t = static_cast<f32>(i) / 200.0f;
      most = std::max(most, reloadPose(shape, t, 3, true).bolt);
      mostLoaded = std::max(mostLoaded, reloadPose(shape, t, 3, false).bolt);
    }
    CHECK(most > 0.9f);
    CHECK(mostLoaded == doctest::Approx(0.0f));
  }
  // A sniper's bolt is worked on every reload, and after every shot.
  f32 lift = 0.0f;
  for (int i = 0; i <= 200; ++i) lift = std::max(lift, reloadPose(GunShape::Sniper, static_cast<f32>(i) / 200.0f, 3, false).lift);
  CHECK(lift == doctest::Approx(1.0f));
}

TEST_CASE("gun basics: each kind kicks its own way, and the shot's cycle comes home") {
  // Heavier guns kick harder.
  CHECK(kickOf(GunShape::Shotgun).climb > kickOf(GunShape::Rifle).climb);
  CHECK(kickOf(GunShape::Sniper).climb > kickOf(GunShape::Marksman).climb);
  CHECK(kickOf(GunShape::Marksman).climb > kickOf(GunShape::Smg).climb);
  CHECK(kickOf(GunShape::Launcher).back > kickOf(GunShape::Pistol).back);
  for (const GunShape shape : kGunShapes) {
    CAPTURE(gunShapeName(shape));
    const Kick k = kickOf(shape);
    CHECK(k.stiffness > 0.0f);
    CHECK(k.damping > 0.0f);
    // The spring settles: a kick run for a second is all but gone.
    glm::vec3 x{k.back, k.climb, k.roll}, v{0.0f};
    for (int i = 0; i < 120; ++i) {
      v += (-x * k.stiffness - v * k.damping) / 120.0f;
      x += v / 120.0f;
    }
    CHECK(glm::length(x) < 0.01f * glm::length(glm::vec3(k.back, k.climb, k.roll)) + 1e-4f);
    // Long after a shot, everything is home.
    const CyclePose c = cyclePose(shape, 5.0f, 1.0f);
    CHECK(c.bolt == doctest::Approx(0.0f));
    CHECK(c.lift == doctest::Approx(0.0f));
    CHECK(atRest(c.gun));
    CHECK(nearly(c.right.palm, rightRest(shape).palm));
    CHECK(nearly(c.left.palm, leftRest(shape).palm));
  }
  // The pump goes back and forward again before the next shot is due.
  const f32 interval = 0.76f;
  f32 back = 0.0f;
  for (int i = 0; i < 100; ++i) back = std::max(back, cyclePose(GunShape::Shotgun, interval * static_cast<f32>(i) / 100.0f, interval).bolt);
  CHECK(back > 0.95f);
  CHECK(cyclePose(GunShape::Shotgun, interval, interval).bolt == doctest::Approx(0.0f));
  CHECK(casingDelay(GunShape::Shotgun, interval) < interval);
  CHECK(ejectsCasings(GunShape::Rifle));
  CHECK_FALSE(ejectsCasings(GunShape::Induction));
}

TEST_CASE("gun basics: the swap, the sprint and the dry click start and end in place") {
  for (const GunShape shape : kGunShapes) {
    CAPTURE(gunShapeName(shape));
    CHECK(atRest(holsterPose(shape, 0.0f)));
    CHECK(holsterPose(shape, 1.0f).move.y < -0.2f);  // gone down out of frame
    CHECK(drawPose(shape, 0.0f).move.y < -0.2f);     // comes up from there
    CHECK(atRest(drawPose(shape, 1.0f)));
    CHECK(holsterSeconds(shape) > 0.0f);
    CHECK(drawSeconds(shape) > holsterSeconds(shape));
    CHECK(atRest(sprintPose(shape, 0.0f, 1.3f)));
    CHECK_FALSE(atRest(sprintPose(shape, 1.0f, 0.0f)));
    CHECK(atRest(dryPose(shape, 0.0f).gun));
    CHECK(atRest(dryPose(shape, 1.0f).gun));
    CHECK(dryPose(shape, 0.12f).trigger > 0.95f);  // squeezed
  }
  // A sidearm is drawn faster than a launcher.
  CHECK(drawSeconds(GunShape::Pistol) < drawSeconds(GunShape::Launcher));
}

TEST_CASE("gun basics: every weapon in the content has a shape and a reload") {
  const ContentLibrary& content = library();
  std::set<GunShape> seen;
  for (const WeaponDef& w : content.weapons()) seen.insert(gunShape(w));
  CHECK(seen.size() == kGunShapeCount);
  CHECK(gunShape(*content.weapon("maul_12")) == GunShape::Shotgun);
  CHECK(gunShape(*content.weapon("whisper")) == GunShape::Carbine);
  CHECK(gunShape(*content.weapon("arc_lance")) == GunShape::Induction);
}
