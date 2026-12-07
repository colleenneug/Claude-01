// Erebus Cradle's guns, Cybers and health on this engine (erebus/Combat.h,
// erebus/MissionWorld.h), with no window and no GPU:
//   - the geometry: rays against boxes and spheres, bodies pushed out of walls;
//   - the gun: head and body spheres, walls stop rounds, pellets scatter the
//     same way twice, piercing rounds, reloads, a launcher's burst;
//   - the Cyber: asleep until its room's trigger, then hunting; hits reduced
//     by armour; the harness (down, up again with 60%, out) and failure;
//   - Mission 1 played start to finish by a bot that walks and shoots;
//   - co-op: a client's replica predicting its own movement exactly as the
//     server moves it, and turning the server's snapshots into events.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/Combat.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/game/erebus/Profile.h"

#include <algorithm>
#include <cmath>
#include <numbers>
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
  Hostile h = standingAt({0.0f, 0.0f, 30.0f});
  const glm::vec3 you{0.0f};
  h.update(kDt, you, {}, 0.0f);
  CHECK(h.state == HostileState::Chase);
  int attacks = 0;
  for (int i = 0; i < static_cast<int>(20.0f / kDt); ++i) attacks += h.update(kDt, you, {}, 0.0f) ? 1 : 0;
  CHECK(h.state == HostileState::Attack);
  CHECK(glm::length(h.pos) < scarab().attackRange);
  CHECK(attacks >= 5);
  CHECK(h.stuckT == doctest::Approx(0.0f));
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
// What a player would do: skip the cutscenes, shoot the nearest Cyber that is
// awake and in sight, otherwise walk the route (the length of the house, then
// out into the street). Returns whether the mission was completed.
struct Bot {
  MissionWorld& world;
  std::vector<glm::vec2> route{{0.0f, -24.0f}, {0.0f, 33.0f}, {0.0f, 45.0f}};
  usize leg = 0;
  u32 shots = 0, kills = 0, downs = 0;

  PlayerCommand think() {
    const Operative& me = world.operative(0);
    PlayerCommand c{.yaw = me.yaw};
    const glm::vec3 eye = me.eye();
    const Hostile* target = nullptr;
    f32 best = 35.0f;
    for (const Hostile& h : world.hostiles()) {
      if (!h.blocksShots() || h.asleep()) continue;
      const f32 d = glm::length(h.bodyCentre() - eye);
      if (d < best && clearLine(eye, h.bodyCentre(), world.colliders())) {
        best = d;
        target = &h;
      }
    }
    if (target != nullptr && me.armed()) {
      const glm::vec3 to = target->bodyCentre() - eye;
      c.yaw = std::atan2(to.z, to.x);
      c.pitch = std::atan2(to.y, glm::length(glm::vec2(to.x, to.z)));
      c.fire = true;
      // Too close: back off while shooting, rather than stand in the swing.
      if (best < 4.0f) c.move = {.move = {0.0f, -1.0f}};
      if (me.active == 0 && me.filled[1]) c.select = 1;  // the bigger gun, if it has one
      return c;
    }
    // Hurt, and nothing in sight: the nearest health drop first.
    if (me.hp < me.maxHp * 0.6f) {
      for (const MissionWorld::Supply& s : world.supplies()) {
        const glm::vec2 to = glm::vec2(s.pos.x, s.pos.z) - glm::vec2(me.feet.x, me.feet.z);
        if (s.health && glm::length(to) < 25.0f) {
          return {.move = {.move = {0.0f, 1.0f}, .forwardHeld = true}, .yaw = std::atan2(to.y, to.x)};
        }
      }
    }
    while (leg < route.size()) {
      const glm::vec2 to = route[leg] - glm::vec2(me.feet.x, me.feet.z);
      if (glm::length(to) > 0.5f) {
        const bool low = me.weapon() != nullptr && me.weapon()->ammoInMag < me.weapon()->magSize / 2;
        return {.move = {.move = {0.0f, 1.0f}, .forwardHeld = true}, .yaw = std::atan2(to.y, to.x), .reload = low};
      }
      ++leg;
    }
    // The route walked: go after whatever is still standing.
    const Hostile* nearest = nullptr;
    for (const Hostile& h : world.hostiles()) {
      if (h.blocksShots() && (nearest == nullptr || glm::length(h.pos - me.feet) < glm::length(nearest->pos - me.feet))) {
        nearest = &h;
      }
    }
    if (nearest != nullptr) {
      const glm::vec3 to = nearest->pos - me.feet;
      return {.move = {.move = {0.0f, 1.0f}, .forwardHeld = true}, .yaw = std::atan2(to.z, to.x)};
    }
    return c;
  }

  bool play(f32 seconds) {
    for (int i = 0; i < static_cast<int>(seconds / kDt); ++i) {
      if (world.cutscenePlaying() && !world.complete()) world.skipCutscene();
      world.step(kDt, think());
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
  // Player 0 stood still on the server; the replica draws it where the
  // server says, once it hears.
  client->applySnapshot(server->snapshot(1, {}), 1);
  CHECK(glm::length(client->operative(0).feet - server->operative(0).feet) < 1e-4f);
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
