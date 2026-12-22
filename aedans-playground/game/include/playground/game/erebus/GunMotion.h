#pragma once
// =============================================================================
//  GunMotion.h — how the gun in your hands moves: the kick of each kind of
//  gun, its reload (one of its own for each of the eleven kinds), the swap
//  (the old gun lowered out of frame, the new one drawn up), the sprint and
//  the click of an empty gun. Pure numbers with no renderer, so the app's
//  view model (app/ViewModel.cpp) draws from them and the tests can hold
//  them to what they promise: every motion starts and ends with the gun in
//  its place, a magazine leaves the gun and a fresh one goes in, a shotgun
//  takes its shells one at a time.
//
//  The gun's own frame: x right, y up, z back (toward the eye), in the view
//  model's units (before its overall scale). A tilt is radians about those
//  axes: x is pitch (+ tips the muzzle up), y is yaw (+ swings the muzzle
//  left), z is roll (+ cants the top to the left).
// =============================================================================

#include "playground/core/Types.h"
#include "playground/game/erebus/Content.h"

#include <array>
#include <string_view>

#include <glm/vec3.hpp>

namespace playground::game::erebus {

enum class GunShape : u8 {
  Pistol, Smg, Carbine, Rifle, Marksman, Sniper, Shotgun, Lmg, Launcher, Grenade, Induction
};
inline constexpr usize kGunShapeCount = 11;
inline constexpr std::array<GunShape, kGunShapeCount> kGunShapes{
    GunShape::Pistol, GunShape::Smg,     GunShape::Carbine,  GunShape::Rifle,   GunShape::Marksman, GunShape::Sniper,
    GunShape::Shotgun, GunShape::Lmg,    GunShape::Launcher, GunShape::Grenade, GunShape::Induction};

// The weapon's own `shape` decides; left unset, it is worked out from the
// ballistics, so a content drop that adds a fourth shotgun puts a shotgun in
// your hands without touching the view model.
[[nodiscard]] GunShape gunShape(const WeaponDef& weapon) noexcept;
[[nodiscard]] std::string_view gunShapeName(GunShape shape) noexcept;
// Rounds go in one at a time (shells, grenades, a rocket), not a magazine.
[[nodiscard]] bool loadsSingly(GunShape shape) noexcept;
// Spent brass comes out of the side when it fires.
[[nodiscard]] bool ejectsCasings(GunShape shape) noexcept;

// Where the gun sits, away from its resting place.
struct GunOffset {
  glm::vec3 move{0.0f};  // view model units, gun frame
  glm::vec3 tilt{0.0f};  // radians: pitch, yaw, roll
  GunOffset& operator+=(const GunOffset& o) noexcept {
    move += o.move;
    tilt += o.tilt;
    return *this;
  }
};

// A hand on (or off) the gun: where the palm is, the way the fingers point
// from the wrist, the way the back of the hand faces, and how closed the
// fingers are (0 open .. 1 a fist). All in the gun's frame.
struct Hold {
  glm::vec3 palm{0.0f};
  glm::vec3 along{0.0f, 0.0f, -1.0f};
  glm::vec3 back{1.0f, 0.0f, 0.0f};
  f32 curl = 0.7f;
  f32 trigger = 0.4f;  // the forefinger's own curl (the right hand's is on the trigger)
};
[[nodiscard]] Hold blend(const Hold& a, const Hold& b, f32 t) noexcept;

// The two hands at rest on a gun of this shape: the right on the grip, the
// left wherever the shape is held from (under the fore end, cupping a
// pistol's grip, on a launcher's fore grip).
[[nodiscard]] Hold rightRest(GunShape shape) noexcept;
[[nodiscard]] Hold leftRest(GunShape shape) noexcept;
// Where a seated magazine (a shotgun's loading port, a launcher's breech, an
// induction cell) is: the point the left hand holds it by.
[[nodiscard]] glm::vec3 magSeat(GunShape shape) noexcept;
// Below the gun and out of the frame: where the spare magazines and shells are.
[[nodiscard]] glm::vec3 pouch(GunShape shape) noexcept;

// Everything a reload moves, at one moment of it.
struct ReloadPose {
  GunOffset gun;
  Hold left, right;
  // The magazine (or cell): where it is, as a move from its seat in the gun.
  glm::vec3 magMove{0.0f};
  f32 magTilt = 0.0f;     // radians, pitch, round its seat
  bool magShown = true;   // false while the hand is down at the pouch with it
  // The old magazine on its way down after it was let go (pistol, SMG), as
  // a move from its seat, or not shown.
  bool dropShown = false;
  glm::vec3 dropMove{0.0f};
  f32 bolt = 0.0f;    // 0 home .. 1 back: slide, charging handle, bolt, pump
  f32 cover = 0.0f;   // 0 shut .. 1 open: an LMG's feed cover, a grenade launcher's
                      // drum swung out, an induction gun's cell hatch
  f32 lift = 0.0f;    // a sniper's bolt handle raised (0 down .. 1 up)
  f32 charge = 1.0f;  // an induction gun's rings: 0 dark .. 1 lit
  f32 arcs = 0.0f;    // an induction gun's arcs crackling over the fresh cell, 0..1
  bool roundInHand = false;  // a shell, grenade or rocket between the left hand's fingers
  i32 roundsIn = 0;          // how many have gone in so far (one at a time)
};

// `t`: 0 .. 1 through the reload. `rounds`: how many rounds go in (a
// shotgun's shells; a magazine gun ignores it). `empty`: the gun ran dry, so
// the bolt or slide is racked at the end.
[[nodiscard]] ReloadPose reloadPose(GunShape shape, f32 t, i32 rounds, bool empty) noexcept;
// The moment (0..1) the magazine leaves the gun, and the one the new one is
// seated. One-at-a-time guns: the first round in, and the last.
struct ReloadBeats {
  f32 out = 0.0f, in = 1.0f;
};
[[nodiscard]] ReloadBeats reloadBeats(GunShape shape, i32 rounds) noexcept;

// The kick of one shot, as a push given to a spring that settles the gun
// back (the scene runs the spring, so fast fire stacks kicks the way it does
// in your hands).
struct Kick {
  f32 back = 0.04f;     // shoved toward the eye
  f32 climb = 0.10f;    // muzzle up, radians
  f32 wander = 0.02f;   // muzzle left or right at random, radians
  f32 roll = 0.03f;     // twisted, radians, at random
  f32 stiffness = 220.0f, damping = 22.0f;  // how hard and how fast it comes back
  f32 shake = 0.0f;     // the view's own shake per shot (an LMG's chatter, a launcher's thump)
};
[[nodiscard]] Kick kickOf(GunShape shape) noexcept;

// What a shot works after it: the slide or bolt driven back, a shotgun's
// pump and a sniper's bolt worked by hand, a grenade launcher's drum turned.
struct CyclePose {
  f32 bolt = 0.0f;   // 0 home .. 1 back
  f32 lift = 0.0f;   // a sniper's bolt handle
  f32 drum = 0.0f;   // chambers turned (fractions while it turns)
  f32 charge = 1.0f;  // an induction gun's rings, dimmed by the shot and refilling
  Hold left, right;  // the hands while they work it
  GunOffset gun;
  bool casing = false;  // this is the moment the spent case leaves the port
};
// `since`: seconds since the shot; `interval`: the gun's fire interval.
[[nodiscard]] CyclePose cyclePose(GunShape shape, f32 since, f32 interval) noexcept;
// When the case leaves the port (seconds after the shot).
[[nodiscard]] f32 casingDelay(GunShape shape, f32 interval) noexcept;

// The sprint: the gun tipped down and across the body, swinging with the
// stride. `amount`: 0 walking .. 1 at a full sprint; `stride`: the bob's phase.
[[nodiscard]] GunOffset sprintPose(GunShape shape, f32 amount, f32 stride) noexcept;

// The swap. The old gun goes down out of frame over holsterSeconds, the new
// one comes up over drawSeconds and settles. `t` 0..1 through each.
[[nodiscard]] f32 holsterSeconds(GunShape shape) noexcept;
[[nodiscard]] f32 drawSeconds(GunShape shape) noexcept;
[[nodiscard]] GunOffset holsterPose(GunShape shape, f32 t) noexcept;
[[nodiscard]] GunOffset drawPose(GunShape shape, f32 t) noexcept;

// The trigger pulled on an empty gun: the finger squeezes, the gun gives a
// dead twitch, then it is turned a little to look at, and back.
inline constexpr f32 kDryFireSeconds = 0.62f;
struct DryPose {
  GunOffset gun;
  f32 trigger = 0.4f;  // the forefinger's curl
};
[[nodiscard]] DryPose dryPose(GunShape shape, f32 t) noexcept;  // t: 0..1 through it

}  // namespace playground::game::erebus
