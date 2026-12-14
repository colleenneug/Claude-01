// Erebus Cradle's player and Mission 1 on this engine, with no window and no GPU:
//   - the PlayerMotor alone on flat ground: walk, sprint and crouch speeds,
//     acceleration and friction, air control, the jump (7.2 m/s against
//     18 m/s² of gravity: 1.44 m up, 0.8 s in the air), the slide and the
//     wall run, against the numbers in ../cpp/src/Player.cpp;
//   - the same motor driving a Jolt character through the HOME site
//     (MissionWorld): walls stop you, knee-high boxes are stepped onto, and
//     walking the length of the house fires every trigger in order, picks up
//     both weapons, wakes every Cyber, and the mission ends when they are down;
//   - the radio: lines after their delays, one at a time, paused by cutscenes.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/MissionWorld.h"

#include <algorithm>
#include <cmath>
#include <numbers>
#include <string>
#include <vector>

#include <glm/geometric.hpp>

using namespace playground;
using namespace playground::game::erebus;
using namespace playground::game::erebus::movement;

namespace {

constexpr f32 kDt = 1.0f / 120.0f;  // the engine's fixed step
constexpr f32 kPi = std::numbers::pi_v<f32>;

const ContentLibrary& library() {
  static const ContentLibrary loaded = [] {
    auto result = ContentLibrary::load(EREBUS_CONTENT_DIR);
    REQUIRE(result.has_value());
    return std::move(*result);
  }();
  return loaded;
}

const MissionDef& mission1() { return *library().mission("tutorial_earth"); }

// A body on endless flat ground at y = 0, moved by the motor alone (no
// physics): what Player::update does when nothing is in the way.
struct FlatBody {
  PlayerMotor motor;
  glm::vec3 feet{0.0f};
  std::vector<Collider> walls;

  void step(const MotorInput& input, f32 yaw = 0.0f) {
    const glm::vec3 v = motor.update(kDt, input, yaw, feet, walls);
    feet += v * kDt;
    const bool ground = feet.y <= 0.0f;
    if (ground) feet.y = 0.0f;
    motor.land(ground, v);
  }
  void run(f32 seconds, const MotorInput& input, f32 yaw = 0.0f) {
    for (int i = 0, n = static_cast<int>(std::lround(seconds / kDt)); i < n; ++i) step(input, yaw);
  }
};

const MotorInput kForward{.move = {0.0f, 1.0f}, .forwardHeld = true};
PlayerCommand cmd(MotorInput move = {}, f32 yaw = 0.0f) { return {.move = move, .yaw = yaw}; }
MotorInput with(MotorInput in, bool jump, bool crouch, bool sprint) {
  in.jump = jump;
  in.crouch = crouch;
  in.sprint = sprint;
  return in;
}

std::unique_ptr<MissionWorld> makeMission() {
  auto world = MissionWorld::create(mission1(), library());
  REQUIRE_MESSAGE(world.has_value(), (world ? "" : world.error().message));
  return std::move(*world);
}

// Walks toward `target` (x, z) until within 0.3 m or `seconds` run out.
// Returns the events seen on the way.
std::vector<MissionEvent> walkTo(MissionWorld& w, glm::vec2 target, f32 seconds, f32* maxY = nullptr) {
  std::vector<MissionEvent> seen;
  for (int i = 0; i < static_cast<int>(seconds / kDt); ++i) {
    const glm::vec3 p = w.playerFeet();
    const glm::vec2 to = target - glm::vec2(p.x, p.z);
    if (glm::length(to) < 0.3f) break;
    if (w.cutscenePlaying()) w.skipCutscene();  // as a player holding Space would
    w.step(kDt, cmd(kForward, std::atan2(to.y, to.x)));
    if (maxY != nullptr) *maxY = std::max(*maxY, w.playerFeet().y);
    for (MissionEvent& e : w.takeEvents()) seen.push_back(std::move(e));
  }
  return seen;
}

}  // namespace

// ---------------------------------------------------------------- the motor, alone

TEST_CASE("walking: 52 m/s² up to 4.6 m/s, the way the camera faces; friction stops you when you let go") {
  FlatBody body;
  body.run(0.05f, kForward);
  CHECK(body.motor.planarSpeed() == doctest::Approx(kGroundAccel * 0.05f).epsilon(0.02));
  body.run(0.5f, kForward);
  CHECK(body.motor.planarSpeed() == doctest::Approx(kWalkSpeed));
  CHECK(body.motor.velocity().x == doctest::Approx(kWalkSpeed));  // yaw 0 looks down +x
  CHECK(std::abs(body.motor.velocity().z) < 1e-5f);
  // Yaw 90 degrees looks down +z; "right" of that is -x.
  FlatBody turned;
  turned.run(0.5f, kForward, kPi / 2.0f);
  CHECK(turned.motor.velocity().z == doctest::Approx(kWalkSpeed));
  turned.run(0.5f, {.move = {1.0f, 0.0f}}, kPi / 2.0f);
  CHECK(turned.motor.velocity().x == doctest::Approx(-kWalkSpeed));
  // Friction: 14 per second while nothing is held.
  body.run(0.3f, {});
  CHECK(body.motor.planarSpeed() < 0.06f);
  CHECK(body.motor.grounded());
}

TEST_CASE("sprint (9.4) needs forward held and no crouch; crouching walks at 2.3") {
  FlatBody sprint;
  sprint.run(1.0f, with(kForward, false, false, true));
  CHECK(sprint.motor.planarSpeed() == doctest::Approx(kSprintSpeed));
  FlatBody strafe;  // sprint held, but going sideways: a walk
  strafe.run(1.0f, with({.move = {1.0f, 0.0f}}, false, false, true));
  CHECK(strafe.motor.planarSpeed() == doctest::Approx(kWalkSpeed));
  FlatBody crouch;  // crouch from a standstill: no slide, just slow
  crouch.run(1.0f, with(kForward, false, true, true));
  CHECK(crouch.motor.planarSpeed() == doctest::Approx(kCrouchSpeed));
  CHECK_FALSE(crouch.motor.sliding());
  CHECK(crouch.motor.crouching());
  CHECK(crouch.motor.eyeHeight() == doctest::Approx(kEyeCrouch).epsilon(0.01));
  crouch.run(1.0f, kForward);
  CHECK(crouch.motor.eyeHeight() == doctest::Approx(kEyeStand).epsilon(0.01));
}

TEST_CASE("the jump: 7.2 m/s against 18 m/s² is 1.44 m up and 0.8 s in the air") {
  FlatBody body;
  body.step(with({}, true, false, false));
  f32 top = 0.0f, airborne = kDt;
  while (body.feet.y > 0.0f && airborne < 3.0f) {
    body.step({});
    top = std::max(top, body.feet.y);
    airborne += kDt;
  }
  CHECK(top == doctest::Approx(kJumpSpeed * kJumpSpeed / (2.0f * kGravity)).epsilon(0.02));
  CHECK(airborne == doctest::Approx(2.0f * kJumpSpeed / kGravity).epsilon(0.03));
  CHECK(body.motor.grounded());
  CHECK(body.motor.velocity().y == 0.0f);
  // Holding jump jumps again on landing, as in the original.
  body.run(2.0f, with({}, true, false, false));
  CHECK(body.feet.y > 0.0f);
}

TEST_CASE("air control is a nudge (3.5 m/s²), not a steering wheel") {
  FlatBody body;
  body.run(0.5f, kForward);
  body.step(with(kForward, true, false, false));
  const f32 before = body.motor.planarSpeed();
  body.run(0.2f, {});  // let go in mid-air: no friction up there, only the 3.5
  CHECK_FALSE(body.motor.grounded());
  CHECK(body.motor.planarSpeed() == doctest::Approx(before - kAirAccel * 0.2f).epsilon(0.02));
}

TEST_CASE("the slide: crouch pressed at speed kicks you to 1.7x (10..17), bleeds off, ends near 4.6") {
  FlatBody body;
  body.run(1.0f, with(kForward, false, false, true));  // sprinting: 9.4
  body.step(with(kForward, false, true, false));
  CHECK(body.motor.sliding());
  CHECK(body.motor.planarSpeed() == doctest::Approx(kSprintSpeed * kSlideKick).epsilon(0.02));
  // Hands off: 15.98 x e^(-1.5 t) falls to the exit speed, 4.6, at t = 0.83 s.
  f32 slideTime = kDt;
  while (body.motor.sliding() && slideTime < 3.0f) {
    body.step(with({}, false, true, false));
    slideTime += kDt;
  }
  CHECK(slideTime == doctest::Approx(std::log(kSprintSpeed * kSlideKick / kSlideExit) / kSlideDrag).epsilon(0.03));
  CHECK(body.motor.planarSpeed() < kSlideExit);
  // Steering forward holds it up (3.4 m/s² against the drag), so it runs to
  // its 1.15 s limit instead.
  FlatBody steered;
  steered.run(1.0f, with(kForward, false, false, true));
  steered.step(with(kForward, false, true, false));
  f32 steeredTime = kDt;
  while (steered.motor.sliding() && steeredTime < 3.0f) {
    steered.step(with(kForward, false, true, false));
    steeredTime += kDt;
  }
  CHECK(steeredTime == doctest::Approx(kSlideTime).epsilon(0.02));
  // Still holding crouch: no new slide (it starts on the press), just a crouch.
  body.run(0.5f, with(kForward, false, true, false));
  CHECK_FALSE(body.motor.sliding());
  // A slide from a walk floors at 10 m/s.
  FlatBody walker;
  walker.run(1.0f, kForward);
  walker.step(with(kForward, false, true, false));
  CHECK(walker.motor.planarSpeed() == doctest::Approx(kSlideFloor).epsilon(0.02));
}

TEST_CASE("jumping out of a slide keeps its speed") {
  FlatBody body;
  body.run(1.0f, with(kForward, false, false, true));
  body.step(with(kForward, false, true, false));
  body.run(0.1f, with(kForward, false, true, false));
  const f32 sliding = body.motor.planarSpeed();
  body.step(with(kForward, true, true, false));
  CHECK_FALSE(body.motor.sliding());
  body.run(0.3f, kForward);
  CHECK(body.motor.planarSpeed() > sliding - 1.5f);  // only air drag toward 4.6 at 3.5 m/s²
  CHECK(body.motor.planarSpeed() > kSprintSpeed);
}

TEST_CASE("the wall run: drift onto a wall in mid-air at speed, gravity drops to 4.5; jump kicks off it") {
  // A long wall on the right of a runner heading down +z (right is -x). The
  // runner takes off clear of it (beside a wall already, the held jump would
  // kick straight off it, as in the original), then steers onto it.
  const f32 yaw = kPi / 2.0f;
  const std::vector<Collider> wall{{{-3.0f, 0.0f, -100.0f}, {-1.0f, 20.0f, 100.0f}}};
  const MotorInput runRight = with({.move = glm::normalize(glm::vec2(1.0f, 1.0f)), .forwardHeld = true}, false,
                                   false, true);
  auto takeOff = [&](FlatBody& body) {
    body.feet.x = 0.4f;  // the probe reaches 1.15 m, to x = -0.75: not quite the wall
    body.walls = wall;
    body.run(1.0f, with(kForward, false, false, true), yaw);
    body.step(with(kForward, true, false, true), yaw);
    REQUIRE_FALSE(body.motor.wallRunning());
    f32 t = kDt;
    while (!body.motor.wallRunning() && t < 0.7f) {
      body.step(runRight, yaw);
      t += kDt;
    }
    return t;
  };

  FlatBody body;
  f32 airborne = takeOff(body);
  REQUIRE(body.motor.wallRunning());
  bool stillRunning = false;
  while (body.feet.y > 0.0f && airborne < 5.0f) {
    body.step(with(kForward, false, false, true), yaw);
    airborne += kDt;
    if (airborne > 1.0f && body.motor.wallRunning()) stillRunning = true;
  }
  // Caught at the top of the jump, it is a slow slide down the wall ("a wall
  // run is always a descent"): on it until touchdown, well after a plain
  // jump (0.8 s) would have landed.
  CHECK(stillRunning);
  CHECK(airborne > 1.1f);
  CHECK(body.motor.grounded());

  // Kicking off: up at 7.4 and out at 6.6 (the wall's face points +x).
  FlatBody kick;
  takeOff(kick);
  REQUIRE(kick.motor.wallRunning());
  kick.run(0.1f, with(kForward, false, false, true), yaw);
  const f32 outBefore = kick.motor.velocity().x;
  kick.step(with(kForward, true, false, true), yaw);
  CHECK_FALSE(kick.motor.wallRunning());
  CHECK(kick.motor.velocity().y == doctest::Approx(kWallJumpUp - kGravity * kDt).epsilon(0.01));
  CHECK(kick.motor.velocity().x - outBefore == doctest::Approx(kWallJumpOut).epsilon(0.05));
}

// ---------------------------------------------------------------- the house, with physics

TEST_CASE("Mission 1 loads: the site's solid boxes as static bodies, the player at the spawn, the wake scene first") {
  auto world = makeMission();
  usize solid = 0;
  for (const Part& p : world->site().parts) solid += p.solid ? 1 : 0;
  CHECK(world->staticBodyCount() == solid + 1);  // + the ground plane
  CHECK(glm::length(world->playerFeet() - world->site().playerSpawn) < 1e-4f);
  CHECK(world->spawnYawRadians() == doctest::Approx(kPi / 2.0f));
  CHECK(world->heldWeapon().empty());  // start_unarmed
  REQUIRE(world->objective() != nullptr);
  CHECK(world->objective()->text == "GET UP");
  world->start();
  const std::vector<MissionEvent> events = world->takeEvents();
  REQUIRE(events.size() == 1);
  CHECK(events[0].kind == MissionEvent::Kind::PlayCutscene);
  CHECK(events[0].text == "wake");
  CHECK(world->commsQueued() == 6);  // the deploy lines, waiting for their delays
}

TEST_CASE("a mission refuses a mode or a layout that is not ported, with a reason") {
  MissionDef open = mission1();
  open.mode = "world";  // the open worlds are not ported
  auto world = MissionWorld::create(open, library());
  REQUIRE_FALSE(world.has_value());
  CHECK(world.error().code == Errc::Unsupported);

  MissionDef nowhere = mission1();
  nowhere.layout = "nowhere";
  world = MissionWorld::create(nowhere, library());
  REQUIRE_FALSE(world.has_value());
  CHECK(world.error().code == Errc::Unsupported);
}

TEST_CASE("standing still stays put on the floor (no sinking, no drifting)") {
  auto world = makeMission();
  for (int i = 0; i < 240; ++i) world->step(kDt, cmd());
  CHECK(glm::length(world->playerFeet() - world->site().playerSpawn) < 1e-3f);
  CHECK(world->motor().grounded());
}

TEST_CASE("a wall stops you at your radius from it; you do not climb it") {
  auto world = makeMission();
  // West from the spawn, into the bedroom's left wall (its face at x = -7).
  for (int i = 0; i < 360; ++i) world->step(kDt, cmd(kForward, kPi));
  CHECK(world->playerFeet().x == doctest::Approx(-7.0f + kRadius).epsilon(0.01));
  CHECK(std::abs(world->playerFeet().y) < 0.01f);
  CHECK(std::abs(world->playerFeet().z - world->site().playerSpawn.z) < 0.05f);
}

TEST_CASE("the jump, through Jolt: the same 1.44 m, and you land on the floor") {
  auto world = makeMission();
  world->teleport({0.0f, 0.0f, 20.0f});  // the garage: four metres of headroom
  for (int i = 0; i < 10; ++i) world->step(kDt, cmd());
  world->step(kDt, cmd(with({}, true, false, false)));
  f32 top = 0.0f;
  for (int i = 0; i < 240; ++i) {
    world->step(kDt, cmd());
    top = std::max(top, world->playerFeet().y);
  }
  CHECK(top == doctest::Approx(kJumpSpeed * kJumpSpeed / (2.0f * kGravity)).epsilon(0.03));
  CHECK(std::abs(world->playerFeet().y) < 0.01f);
  CHECK(world->motor().grounded());
}

TEST_CASE("walking the length of the house: every trigger in order, both weapons, the mission complete") {
  auto world = makeMission();
  world->start();
  (void)world->takeEvents();
  f32 maxY = 0.0f;
  std::vector<MissionEvent> events = walkTo(*world, {0.0f, -24.0f}, 5.0f, &maxY);
  for (MissionEvent& e : walkTo(*world, {0.0f, 33.0f}, 20.0f, &maxY)) events.push_back(std::move(e));
  CHECK(world->playerFeet().z > 32.0f);  // nothing in the way stopped us

  std::vector<std::string> triggers, pickups, cutscenes;
  usize chimes = 0;
  bool completed = false;
  for (const MissionEvent& e : events) {
    if (e.kind == MissionEvent::Kind::TriggerFired) triggers.push_back(e.text);
    if (e.kind == MissionEvent::Kind::WeaponPickedUp) pickups.push_back(e.weaponId);
    if (e.kind == MissionEvent::Kind::PlayCutscene) cutscenes.push_back(e.text);
    if (e.kind == MissionEvent::Kind::ObjectiveDone) ++chimes;
    if (e.kind == MissionEvent::Kind::MissionComplete) completed = true;
  }
  CHECK(triggers == std::vector<std::string>{"locker", "corridor", "armoury", "muster", "outside"});
  CHECK(pickups == std::vector<std::string>{"sidearm", "maul_12"});
  CHECK(cutscenes == std::vector<std::string>{"outside"});
  // Five objectives met; the first ("GET UP") within a second of waking, which
  // in the original gets no chime ("met the moment you land"). The last waits
  // for the street to be clear: every Cyber is awake now, none is down.
  CHECK(chimes == 4);
  CHECK_FALSE(completed);
  REQUIRE(world->objective() != nullptr);
  CHECK(world->objective()->text == "CLEAR THE STREET");
  CHECK(world->heldWeapon() == "maul_12");
  for (const Hostile& h : world->hostiles()) CHECK_FALSE(h.asleep());

  // Every one of them down: 1.4 s to finish dying, then the street is clear.
  for (usize i = 0; i < world->hostiles().size(); ++i) world->hurtHostile(i, 1e6f);
  for (int i = 0; i < static_cast<int>(1.6f / kDt) && !world->complete(); ++i) {
    world->step(kDt, cmd());
    for (MissionEvent& e : world->takeEvents()) {
      if (e.kind == MissionEvent::Kind::ObjectiveDone) ++chimes;
      if (e.kind == MissionEvent::Kind::PlayCutscene) cutscenes.push_back(e.text);
      if (e.kind == MissionEvent::Kind::MissionComplete) completed = true;
    }
  }
  CHECK(chimes == 5);
  CHECK(completed);
  CHECK(world->complete());
  CHECK(world->objective() == nullptr);
  CHECK(cutscenes.back() == "complete");
  // The lockbox and the supply pod are knee-high (0.42 m) and in the way:
  // stepped onto, not walked round and not jumped.
  CHECK(maxY > 0.38f);
  CHECK(maxY < 0.5f);
  CHECK(world->commsQueued() > 0);  // the complete lines, on their way
}

TEST_CASE("nothing is picked up during a cutscene, and the player does not move") {
  auto world = makeMission();
  world->start();  // the wake scene
  REQUIRE(world->cutscenePlaying());
  world->teleport({-0.4f, 0.42f, -22.0f});  // on the lockbox, over the sidearm
  for (int i = 0; i < 60; ++i) world->step(kDt, cmd(kForward));
  CHECK_FALSE(world->pickups()[0].takenBy(0));
  CHECK(std::abs(world->playerFeet().x - -0.4f) < 0.01f);
  world->skipCutscene();
  world->step(kDt, cmd());
  CHECK(world->pickups()[0].takenBy(0));
  CHECK(world->heldWeapon() == "sidearm");
  CHECK(world->pickupNote() == "PISTOL RECOVERED");
}

TEST_CASE("the wake scene ends by itself when its shots have run (9.6 s and a beat)") {
  auto world = makeMission();
  world->start();
  int steps = 0;
  while (world->cutscenePlaying() && steps < 2000) {
    world->step(kDt, cmd());
    ++steps;
  }
  CHECK(static_cast<f32>(steps) * kDt == doctest::Approx(3.4f + 3.2f + 3.0f + 0.5f).epsilon(0.01));
}

TEST_CASE("the radio: lines after their delays, one at a time, held long enough to read; cutscenes pause it") {
  auto world = makeMission();
  world->start();
  (void)world->takeEvents();
  // The wake scene playing: the radio clock waits.
  for (int i = 0; i < static_cast<int>(5.0f / kDt); ++i) world->step(kDt, cmd());
  CHECK(world->commsLine().empty());
  world->skipCutscene();
  // Then the first line, one second in.
  f32 t = 0.0f;
  while (world->commsLine().empty() && t < 3.0f) {
    world->step(kDt, cmd());
    t += kDt;
  }
  CHECK(t == doctest::Approx(1.0f).epsilon(0.02));
  CHECK(world->commsSpeaker() == "DIVISION");
  CHECK(world->commsLine() == "This is the Division. If you can hear this, you are not alone.");
  // On screen for max(2.4, 0.055 x 62 characters) = 3.41 s, then 0.6 s of silence.
  f32 shown = 0.0f;
  while (!world->commsLine().empty() && shown < 10.0f) {
    world->step(kDt, cmd());
    shown += kDt;
  }
  CHECK(shown == doctest::Approx(0.055f * 62.0f + 0.6f).epsilon(0.02));
  // The second at 8 s on the radio clock.
  while (world->commsLine().empty() && t + shown < 20.0f) {
    world->step(kDt, cmd());
    shown += kDt;
  }
  CHECK(t + shown == doctest::Approx(8.0f).epsilon(0.02));
  usize lines = 0;
  for (const MissionEvent& e : world->takeEvents()) lines += e.kind == MissionEvent::Kind::CommsLine ? 1 : 0;
  CHECK(lines == 2);
}
