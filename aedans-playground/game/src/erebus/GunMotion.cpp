// =============================================================================
//  GunMotion.cpp — the kicks, reloads, swap, sprint and dry fire of
//  GunMotion.h. Each reload is a short script of keys: where the gun is,
//  where each hand is and what the moving parts are doing at moments
//  through it, eased between. The numbers are the gun's own frame
//  (GunMotion.h): x right, y up, z back.
// =============================================================================

#include "playground/game/erebus/GunMotion.h"

#include <algorithm>
#include <cmath>
#include <span>
#include <vector>

#include <glm/common.hpp>
#include <glm/geometric.hpp>

namespace playground::game::erebus {
namespace {

constexpr f32 kPi = 3.14159265f;

f32 ease(f32 x) noexcept {
  x = std::clamp(x, 0.0f, 1.0f);
  return x * x * (3.0f - 2.0f * x);
}
f32 easeOutBack(f32 x) noexcept {
  x = std::clamp(x, 0.0f, 1.0f);
  constexpr f32 c = 1.9f;
  const f32 y = x - 1.0f;
  return 1.0f + (c + 1.0f) * y * y * y + c * y * y;
}
f32 window(f32 t, f32 a, f32 b) noexcept { return b > a ? std::clamp((t - a) / (b - a), 0.0f, 1.0f) : (t >= b ? 1.0f : 0.0f); }

glm::vec3 unit(glm::vec3 v) noexcept { return glm::normalize(v); }

Hold hold(glm::vec3 palm, glm::vec3 along, glm::vec3 back, f32 curl, f32 trigger = -1.0f) noexcept {
  Hold h;
  h.palm = palm;
  h.along = unit(along);
  h.back = unit(back);
  h.curl = curl;
  h.trigger = trigger < 0.0f ? curl : trigger;
  return h;
}

// The hands' shapes on things.
// Palm up under something (a fore end, a magazine's base), fingers round its right.
Hold under(glm::vec3 palm, f32 curl = 0.62f) noexcept { return hold(palm, {0.55f, 0.12f, -0.8f}, {0.0f, -1.0f, 0.0f}, curl); }
// Gripping something that hangs down (a vertical fore grip, a magazine) from the left.
Hold clasp(glm::vec3 palm, f32 curl = 0.8f) noexcept { return hold(palm, {0.15f, 0.1f, -1.0f}, {-1.0f, 0.15f, 0.1f}, curl); }
// Over the top of something (a pistol's slide, a feed cover), fingers down its right.
Hold over(glm::vec3 palm, f32 curl = 0.7f) noexcept { return hold(palm, {0.7f, 0.0f, -0.6f}, {0.0f, 1.0f, 0.0f}, curl); }
// A pinch: thumb and fingers round something small (a shell, a handle's knob).
Hold pinch(glm::vec3 palm, f32 curl = 0.72f) noexcept { return hold(palm, {0.2f, 0.85f, -0.5f}, {-1.0f, 0.1f, 0.2f}, curl); }
// Against the left side of something (a hand guard, a pump), fingers up and
// over its top, the back of the hand toward you.
Hold side(glm::vec3 palm, f32 curl = 0.66f) noexcept { return hold(palm, {0.12f, 0.7f, -0.7f}, {-1.0f, 0.05f, 0.05f}, curl); }
// The flat of the hand, palm up, fingers open: a slap, a push.
Hold flat(glm::vec3 palm) noexcept { return hold(palm, {0.3f, 0.05f, -0.95f}, {0.0f, -1.0f, 0.0f}, 0.18f); }
// The right hand round a bolt's knob, from the right, as it was on the grip.
Hold knob(glm::vec3 palm) noexcept { return hold(palm, {-0.2f, 0.15f, -1.0f}, {1.0f, 0.35f, 0.0f}, 0.85f); }
// The right hand on a pistol grip, forefinger on the trigger.
Hold onGrip(glm::vec3 palm) noexcept { return hold(palm, {-0.05f, 0.22f, -1.0f}, {1.0f, 0.7f, 0.05f}, 0.82f, 0.38f); }

// A key: at `t` the gun, the hands and the moving parts reach these, eased
// in from the key before. A hand left unset keeps where the key before had it.
struct Key {
  f32 t = 0.0f;
  GunOffset gun;
  Hold left, right;
  f32 bolt = 0.0f, cover = 0.0f, lift = 0.0f, magTilt = 0.0f;
};

struct Script {
  std::vector<Key> keys;
  // The magazine: the hand takes hold of it (it leaves its seat with the
  // hand), or lets it drop (pistol, SMG, a spent cell), and seats the new one.
  enum class Mag : u8 { None, Pull, Drop } mag = Mag::None;
  f32 take = -1.0f;     // Pull: the hand has it in the seat; Drop: it is let go
  f32 fetch = -1.0f;    // the hand is at the pouch (the new one comes up in it)
  f32 seat = -1.0f;     // the new one is home
  // One at a time: the rounds go in between these two.
  f32 roundsFrom = -1.0f, roundsTo = -1.0f;
  glm::vec3 port{0.0f};     // where each round is pushed in (the left palm's spot)
  glm::vec3 portIn{0.0f};   // and which way it goes in
  f32 chargeFrom = -1.0f, chargeTo = -1.0f;  // an induction cell's rings coming up
};

Key key(f32 t, GunOffset gun, Hold left, Hold right, f32 bolt = 0.0f, f32 cover = 0.0f, f32 lift = 0.0f,
        f32 magTilt = 0.0f) {
  return {.t = t, .gun = gun, .left = left, .right = right, .bolt = bolt, .cover = cover, .lift = lift, .magTilt = magTilt};
}

GunOffset off(glm::vec3 move, glm::vec3 tilt) noexcept { return {.move = move, .tilt = tilt}; }

Key sample(const std::vector<Key>& keys, f32 t) {
  if (keys.empty()) return {};
  if (t <= keys.front().t) return keys.front();
  for (usize i = 1; i < keys.size(); ++i) {
    if (t <= keys[i].t) {
      const Key& a = keys[i - 1];
      const Key& b = keys[i];
      const f32 u = ease(window(t, a.t, b.t));
      Key k;
      k.t = t;
      k.gun.move = glm::mix(a.gun.move, b.gun.move, u);
      k.gun.tilt = glm::mix(a.gun.tilt, b.gun.tilt, u);
      k.left = blend(a.left, b.left, u);
      k.right = blend(a.right, b.right, u);
      k.bolt = std::lerp(a.bolt, b.bolt, u);
      k.cover = std::lerp(a.cover, b.cover, u);
      k.lift = std::lerp(a.lift, b.lift, u);
      k.magTilt = std::lerp(a.magTilt, b.magTilt, u);
      return k;
    }
  }
  return keys.back();
}

// The fixed spots on each gun (the gun's frame, as the view model builds it).
glm::vec3 foreSpot(GunShape s) noexcept {
  switch (s) {
    case GunShape::Pistol: return {-0.03f, -0.088f, 0.058f};
    case GunShape::Smg: return {-0.03f, -0.03f, -0.12f};
    case GunShape::Marksman: return {-0.022f, -0.036f, -0.24f};
    case GunShape::Sniper: return {-0.03f, -0.02f, -0.15f};
    case GunShape::Shotgun: return {-0.036f, -0.044f, -0.15f};
    case GunShape::Lmg: return {-0.038f, -0.004f, -0.25f};
    case GunShape::Launcher: return {-0.024f, -0.086f, -0.18f};
    case GunShape::Grenade: return {-0.024f, -0.062f, -0.2f};
    case GunShape::Induction: return {-0.034f, -0.014f, -0.13f};
    default: return {-0.024f, -0.034f, -0.18f};  // rifle, carbine: on the hand guard
  }
}

// What every script starts and ends on.
Key rest(GunShape s, f32 t) { return key(t, {}, leftRest(s), rightRest(s)); }

// A magazine change on a long gun: the left hand leaves the fore end, takes
// the magazine and pulls it, goes down to the pouch, brings the new one up,
// rocks it in and (`slap`) slaps it home; `rack`: then works the charging
// handle at the back of the receiver (an empty gun).
Script magChange(GunShape s, GunOffset tipped, f32 slap, bool rack, glm::vec3 handle, bool quiet) {
  Script sc;
  sc.mag = Script::Mag::Pull;
  const glm::vec3 seat = magSeat(s);
  const Hold cup = under(seat + glm::vec3(0.0f, -0.012f, 0.0f), 0.55f);
  const Hold low = under(pouch(s), 0.6f);
  const Hold coming = under(seat + glm::vec3(-0.01f, -0.09f, -0.02f), 0.55f);
  const Hold r = rightRest(s);
  // Long guns' reloads take this long before the rack, compressed when there is one.
  const f32 k = rack ? 0.8f : 1.0f;
  sc.keys.push_back(rest(s, 0.0f));
  sc.keys.push_back(key(0.1f * k, tipped, under(seat + glm::vec3(0.0f, -0.03f, -0.01f), 0.4f), r));
  sc.keys.push_back(key(0.18f * k, tipped, cup, r));
  sc.take = 0.18f * k;
  sc.keys.push_back(key(0.3f * k, tipped, under(seat + glm::vec3(-0.02f, -0.12f, 0.02f), 0.55f), r, 0.0f, 0.0f, 0.0f, -0.25f));
  sc.keys.push_back(key(0.42f * k, tipped, low, r, 0.0f, 0.0f, 0.0f, -0.4f));
  sc.fetch = 0.44f * k;
  sc.keys.push_back(key(0.58f * k, tipped, coming, r, 0.0f, 0.0f, 0.0f, -0.35f));
  sc.keys.push_back(key(0.7f * k, tipped, under(seat + glm::vec3(0.0f, -0.025f, -0.004f), 0.55f), r, 0.0f, 0.0f, 0.0f, -0.16f));
  sc.keys.push_back(key(0.78f * k, tipped, cup, r));
  sc.seat = 0.78f * k;
  if (slap > 0.0f) {
    sc.keys.push_back(key(0.81f * k, tipped, flat(seat + glm::vec3(0.0f, -0.045f, 0.0f)), r));
    GunOffset jolt = tipped;
    jolt.move.y += 0.012f * slap;
    jolt.tilt.x += 0.05f * slap;
    sc.keys.push_back(key(0.84f * k, jolt, flat(seat + glm::vec3(0.0f, -0.006f, 0.0f)), r));
    sc.keys.push_back(key(0.88f * k, tipped, flat(seat + glm::vec3(0.0f, -0.03f, 0.0f)), r));
  } else if (quiet) {
    // The quiet one: a firm push, no slap, then the palm smooths along it.
    sc.keys.push_back(key(0.84f * k, tipped, flat(seat + glm::vec3(0.0f, -0.012f, 0.0f)), r));
  }
  if (rack) {
    // Reach over the top to the charging handle, draw it back, let it fly
    // (or ride it home, quietly).
    const Hold reach = pinch(handle + glm::vec3(-0.01f, 0.01f, -0.01f), 0.5f);
    const Hold pulled = pinch(handle + glm::vec3(-0.01f, 0.01f, 0.06f), 0.78f);
    GunOffset turned = tipped;
    turned.tilt.z += 0.18f;  // canted back the other way to bring the handle round
    sc.keys.push_back(key(0.84f, turned, reach, r));
    sc.keys.push_back(key(0.88f, turned, pinch(handle + glm::vec3(-0.01f, 0.01f, 0.0f), 0.78f), r));
    sc.keys.push_back(key(0.92f, turned, pulled, r, 1.0f));
    sc.keys.push_back(key(quiet ? 0.96f : 0.93f, turned, quiet ? pinch(handle + glm::vec3(-0.01f, 0.01f, 0.0f), 0.78f)
                                                               : hold(handle + glm::vec3(-0.03f, 0.04f, 0.08f),
                                                                      {0.2f, 0.85f, -0.5f}, {-1.0f, 0.1f, 0.2f}, 0.2f),
                          r, 0.0f));
  }
  sc.keys.push_back(rest(s, 1.0f));
  return sc;
}

// A magazine that drops free from the grip (pistol, SMG): thumb the release,
// it falls; the left hand fetches the new one from the pouch, seats it with
// the heel of the hand; `rack`: then racks the slide over the top (pistol)
// or slaps the cocking handle down (SMG).
Script dropChange(GunShape s, GunOffset tipped, bool rack) {
  Script sc;
  sc.mag = Script::Mag::Drop;
  const glm::vec3 seat = magSeat(s);
  const Hold r = rightRest(s);
  const Hold cup = under(seat + glm::vec3(0.0f, -0.012f, 0.0f), 0.55f);
  const f32 k = rack ? 0.78f : 1.0f;
  sc.keys.push_back(rest(s, 0.0f));
  GunOffset flick = tipped;
  flick.tilt.z -= 0.12f;  // a flick of the wrist throws the empty clear
  sc.keys.push_back(key(0.12f * k, flick, under(seat + glm::vec3(-0.05f, -0.1f, 0.01f), 0.4f), r));
  sc.take = 0.13f * k;
  sc.keys.push_back(key(0.34f * k, tipped, under(pouch(s), 0.6f), r));
  sc.fetch = 0.36f * k;
  sc.keys.push_back(key(0.58f * k, tipped, under(seat + glm::vec3(-0.005f, -0.085f, 0.01f), 0.55f), r, 0.0f, 0.0f, 0.0f, -0.25f));
  sc.keys.push_back(key(0.72f * k, tipped, cup, r, 0.0f, 0.0f, 0.0f, -0.05f));
  sc.seat = 0.74f * k;
  sc.keys.push_back(key(0.77f * k, tipped, flat(seat + glm::vec3(0.0f, -0.035f, 0.0f)), r));
  GunOffset jolt = tipped;
  jolt.move.y += 0.012f;
  jolt.tilt.x += 0.06f;
  sc.keys.push_back(key(0.81f * k, jolt, flat(seat + glm::vec3(0.0f, -0.004f, 0.0f)), r));
  if (rack && s == GunShape::Pistol) {
    // Slingshot: finger and thumb pinch the back of the slide from the
    // left, draw it back and let it fly home.
    const glm::vec3 slide{-0.03f, 0.012f, 0.05f};
    const glm::vec3 along{0.25f, 0.35f, -0.9f}, back{-1.0f, 0.25f, 0.1f};
    GunOffset turned = tipped;
    turned.tilt.z += 0.2f;
    sc.keys.push_back(key(0.84f, turned, hold(slide + glm::vec3(-0.01f, 0.0f, 0.0f), along, back, 0.35f), r, 1.0f));
    sc.keys.push_back(key(0.88f, turned, hold(slide, along, back, 0.85f), r, 1.0f));
    sc.keys.push_back(key(0.92f, turned, hold(slide + glm::vec3(0.0f, 0.0f, 0.045f), along, back, 0.85f), r, 1.0f));
    sc.keys.push_back(key(0.94f, turned, hold(slide + glm::vec3(-0.02f, 0.0f, 0.06f), along, back, 0.3f), r, 0.0f));
  } else if (rack) {
    // The SMG's cocking tube on the left: pull it back and slap it down.
    const glm::vec3 handle{-0.036f, 0.02f, -0.07f};
    sc.keys.push_back(key(0.84f, tipped, pinch(handle + glm::vec3(-0.01f, 0.0f, -0.01f), 0.5f), r));
    sc.keys.push_back(key(0.88f, tipped, pinch(handle + glm::vec3(-0.01f, 0.0f, 0.0f), 0.8f), r, 0.0f));
    sc.keys.push_back(key(0.91f, tipped, pinch(handle + glm::vec3(-0.01f, 0.0f, 0.05f), 0.8f), r, 1.0f));
    GunOffset jolt2 = tipped;
    jolt2.move.y -= 0.01f;
    sc.keys.push_back(key(0.94f, jolt2, flat(handle + glm::vec3(-0.01f, 0.02f, 0.05f)), r, 0.0f));
  } else {
    // A pistol still loaded only needs its support hand back.
  }
  sc.keys.push_back(rest(s, 1.0f));
  return sc;
}

Script scriptFor(GunShape s, i32 rounds, bool empty) {
  const Hold r = rightRest(s);
  switch (s) {
    case GunShape::Pistol: {
      Script sc = dropChange(s, off({-0.035f, 0.035f, 0.03f}, {0.28f, 0.12f, -0.3f}), empty);
      // An empty pistol's slide stays locked back until the rack sends it home.
      if (empty) {
        for (Key& k : sc.keys) {
          if (k.t > 0.0f && k.t < 0.93f) k.bolt = 1.0f;
        }
      }
      return sc;
    }
    case GunShape::Smg:
      return dropChange(s, off({-0.03f, 0.03f, 0.02f}, {0.22f, 0.1f, -0.35f}), empty);
    case GunShape::Carbine:
      // WHISPER: a quiet change, no slap, and a charging handle ridden home.
      return magChange(s, off({-0.02f, 0.025f, 0.02f}, {0.14f, 0.08f, -0.28f}), 0.0f, empty, {0.0f, 0.048f, 0.11f}, true);
    case GunShape::Rifle:
      return magChange(s, off({-0.03f, 0.03f, 0.02f}, {0.2f, 0.1f, -0.38f}), 1.0f, empty, {0.0f, 0.048f, 0.11f}, false);
    case GunShape::Marksman:
      return magChange(s, off({-0.035f, 0.04f, 0.03f}, {0.28f, 0.12f, -0.42f}), 0.8f, empty, {0.0f, 0.048f, 0.11f}, false);
    case GunShape::Sniper: {
      // The bolt up and back, the box magazine changed, the bolt home and down.
      Script sc = magChange(s, off({-0.03f, 0.04f, 0.03f}, {0.24f, 0.08f, -0.3f}), 0.6f, false, {}, false);
      // Squeeze the magazine change into the middle and put the bolt round it.
      for (Key& k : sc.keys) k.t = 0.18f + k.t * 0.62f;
      sc.take = 0.18f + sc.take * 0.62f;
      sc.fetch = 0.18f + sc.fetch * 0.62f;
      sc.seat = 0.18f + sc.seat * 0.62f;
      const glm::vec3 knobAt{0.078f, 0.02f, 0.04f};
      const Hold bolt = knob(knobAt + glm::vec3(0.016f, -0.004f, 0.0f));
      const Hold boltUp = knob(knobAt + glm::vec3(0.008f, 0.03f, 0.0f));
      const Hold boltBack = knob(knobAt + glm::vec3(0.008f, 0.03f, 0.08f));
      const GunOffset tipped = off({-0.03f, 0.04f, 0.03f}, {0.24f, 0.08f, -0.3f});
      std::vector<Key> keys;
      keys.push_back(rest(s, 0.0f));
      keys.push_back(key(0.06f, tipped, leftRest(s), bolt));
      keys.push_back(key(0.1f, tipped, leftRest(s), boltUp, 0.0f, 0.0f, 1.0f));
      keys.push_back(key(0.16f, tipped, leftRest(s), boltBack, 1.0f, 0.0f, 1.0f));
      for (Key k : sc.keys) {
        if (k.t <= 0.18f || k.t >= 0.79f) continue;
        k.right = boltBack;
        k.bolt = 1.0f;
        k.lift = 1.0f;
        keys.push_back(k);
      }
      keys.push_back(key(0.82f, tipped, leftRest(s), boltBack, 1.0f, 0.0f, 1.0f));
      keys.push_back(key(0.87f, tipped, leftRest(s), boltUp, 0.0f, 0.0f, 1.0f));
      keys.push_back(key(0.91f, tipped, leftRest(s), bolt, 0.0f, 0.0f, 0.0f));
      keys.push_back(rest(s, 1.0f));
      sc.keys = std::move(keys);
      return sc;
    }
    case GunShape::Lmg: {
      // Feed cover up, the old box off, the new box on, the belt laid on the
      // tray, the cover slammed shut.
      Script sc;
      sc.mag = Script::Mag::Pull;
      const glm::vec3 seat = magSeat(s);
      const GunOffset tipped = off({-0.02f, 0.03f, 0.03f}, {0.18f, 0.18f, -0.22f});
      const glm::vec3 coverFront{0.0f, 0.06f, -0.08f};
      sc.keys.push_back(rest(s, 0.0f));
      sc.keys.push_back(key(0.07f, tipped, over(coverFront + glm::vec3(0.0f, 0.01f, 0.0f), 0.4f), r));
      sc.keys.push_back(key(0.13f, tipped, over(coverFront + glm::vec3(0.0f, 0.075f, 0.04f), 0.6f), r, 0.0f, 1.0f));
      sc.keys.push_back(key(0.2f, tipped, clasp(seat + glm::vec3(-0.05f, 0.0f, 0.0f), 0.5f), r, 0.0f, 1.0f));
      sc.keys.push_back(key(0.24f, tipped, clasp(seat + glm::vec3(-0.048f, 0.0f, 0.0f), 0.8f), r, 0.0f, 1.0f));
      sc.take = 0.24f;
      sc.keys.push_back(key(0.36f, tipped, clasp(seat + glm::vec3(-0.08f, -0.14f, 0.02f), 0.8f), r, 0.0f, 1.0f, 0.0f, 0.3f));
      sc.keys.push_back(key(0.46f, tipped, clasp(pouch(s), 0.8f), r, 0.0f, 1.0f, 0.0f, 0.3f));
      sc.fetch = 0.48f;
      sc.keys.push_back(key(0.62f, tipped, clasp(seat + glm::vec3(-0.08f, -0.1f, 0.0f), 0.8f), r, 0.0f, 1.0f, 0.0f, 0.2f));
      sc.keys.push_back(key(0.68f, tipped, clasp(seat + glm::vec3(-0.048f, 0.0f, 0.0f), 0.8f), r, 0.0f, 1.0f));
      sc.seat = 0.68f;
      // Lay the belt: fingers from the box up over the tray.
      sc.keys.push_back(key(0.76f, tipped, pinch(glm::vec3(0.02f, 0.02f, -0.02f), 0.75f), r, 0.0f, 1.0f));
      sc.keys.push_back(key(0.8f, tipped, pinch(glm::vec3(0.045f, 0.03f, -0.02f), 0.75f), r, 0.0f, 1.0f));
      sc.keys.push_back(key(0.86f, tipped, over(coverFront + glm::vec3(0.0f, 0.075f, 0.04f), 0.2f), r, 0.0f, 1.0f));
      GunOffset slam = tipped;
      slam.move.y -= 0.014f;
      slam.tilt.x -= 0.05f;
      sc.keys.push_back(key(0.9f, slam, flat(coverFront + glm::vec3(0.0f, 0.03f, 0.02f)), r, 0.0f, 0.0f));
      sc.keys.push_back(rest(s, 1.0f));
      return sc;
    }
    case GunShape::Induction: {
      // ARC LANCE: the spent cell is kicked out of the well, smoking; a fresh
      // one goes in; the rings come up one by one with arcs crackling.
      Script sc = dropChange(s, off({-0.03f, 0.035f, 0.02f}, {0.22f, 0.12f, -0.34f}), false);
      for (Key& k : sc.keys) k.t *= 0.72f;
      sc.take *= 0.72f;
      sc.fetch *= 0.72f;
      sc.seat *= 0.72f;
      sc.keys.pop_back();  // its rest at the end comes after the charge
      // Hold the gun up to watch it charge.
      const GunOffset watch = off({-0.02f, 0.03f, 0.03f}, {0.16f, 0.1f, -0.2f});
      sc.keys.push_back(key(0.78f, watch, leftRest(s), r));
      sc.keys.push_back(key(0.94f, watch, leftRest(s), r));
      sc.keys.push_back(rest(s, 1.0f));
      sc.chargeFrom = 0.6f;
      sc.chargeTo = 0.94f;
      return sc;
    }
    case GunShape::Shotgun: {
      // MAUL-12: rolled over to show the loading port, shells thumbed in one
      // at a time, and (`empty`) the pump racked at the end.
      Script sc;
      const GunOffset rolled = off({-0.03f, 0.05f, 0.03f}, {0.3f, 0.12f, -0.6f});
      const f32 end = empty ? 0.82f : 0.9f;
      sc.port = magSeat(s);
      sc.portIn = {0.0f, 0.3f, -1.0f};
      sc.roundsFrom = 0.12f;
      sc.roundsTo = end - 0.04f;
      sc.keys.push_back(rest(s, 0.0f));
      sc.keys.push_back(key(0.1f, rolled, under(pouch(s)), r));
      sc.keys.push_back(key(sc.roundsTo, rolled, under(pouch(s)), r));
      sc.keys.push_back(key(end, rolled, leftRest(s), r));
      if (empty) {
        const Hold pump = leftRest(s);
        Hold back = pump;
        back.palm.z += 0.06f;
        sc.keys.push_back(key(0.88f, rolled, back, r, 1.0f));
        sc.keys.push_back(key(0.93f, rolled, pump, r, 0.0f));
      }
      sc.keys.push_back(rest(s, 1.0f));
      (void)rounds;
      return sc;
    }
    case GunShape::Grenade: {
      // The drum swings out to the left, spent cases tip out, grenades go in
      // one at a time, the drum swings home and is given a spin.
      Script sc;
      const GunOffset tipped = off({-0.02f, 0.04f, 0.03f}, {0.3f, 0.14f, 0.3f});
      sc.port = magSeat(s);
      sc.portIn = {0.0f, 0.0f, -1.0f};
      sc.roundsFrom = 0.22f;
      sc.roundsTo = 0.8f;
      sc.keys.push_back(rest(s, 0.0f));
      sc.keys.push_back(key(0.08f, tipped, clasp(magSeat(s) + glm::vec3(-0.02f, -0.02f, -0.03f), 0.5f), r));
      sc.keys.push_back(key(0.16f, tipped, clasp(magSeat(s) + glm::vec3(-0.03f, -0.02f, -0.03f), 0.6f), r, 0.0f, 1.0f));
      GunOffset tip = tipped;
      tip.tilt.x += 0.35f;  // muzzle up: the old cases fall out of the back
      sc.keys.push_back(key(0.21f, tip, under(pouch(s)), r, 0.0f, 1.0f));
      sc.keys.push_back(key(0.8f, tipped, under(pouch(s)), r, 0.0f, 1.0f));
      sc.keys.push_back(key(0.86f, tipped, flat(magSeat(s) + glm::vec3(-0.05f, 0.0f, -0.03f)), r, 0.0f, 1.0f));
      sc.keys.push_back(key(0.9f, tipped, flat(magSeat(s) + glm::vec3(0.02f, 0.0f, -0.03f)), r, 0.0f, 0.0f));
      sc.keys.push_back(rest(s, 1.0f));
      (void)rounds;
      return sc;
    }
    case GunShape::Launcher: {
      // Muzzle up, a fresh rocket fed into the back of the tube and pushed home.
      Script sc;
      const GunOffset up = off({-0.03f, 0.05f, 0.03f}, {0.5f, 0.15f, -0.2f});
      sc.port = magSeat(s);
      sc.portIn = {0.0f, 0.0f, -1.0f};
      sc.roundsFrom = 0.24f;
      sc.roundsTo = 0.8f;
      sc.keys.push_back(rest(s, 0.0f));
      sc.keys.push_back(key(0.16f, up, under(pouch(s)), r));
      sc.keys.push_back(key(0.8f, up, under(pouch(s)), r));
      sc.keys.push_back(rest(s, 1.0f));
      return sc;
    }
  }
  return {};
}

}  // namespace

GunShape gunShape(const WeaponDef& w) noexcept {
  const std::string& sh = w.shape;
  if (sh == "pistol") return GunShape::Pistol;
  if (sh == "sniper") return GunShape::Sniper;
  if (sh == "lmg") return GunShape::Lmg;
  if (sh == "launcher") return GunShape::Launcher;
  if (sh == "grenade") return GunShape::Grenade;
  if (w.projectileSpeed > 0.0f) return w.gravity > 0.0f ? GunShape::Grenade : GunShape::Launcher;
  if (sh == "shotgun") return GunShape::Shotgun;
  if (sh == "induction") return GunShape::Induction;
  if (sh == "smg") return GunShape::Smg;
  if (sh == "marksman") return GunShape::Marksman;
  if (sh == "carbine") return GunShape::Carbine;
  if (sh == "rifle") return GunShape::Rifle;
  if (w.pellets > 1) return GunShape::Shotgun;
  if (w.pierce) return GunShape::Induction;
  if (w.magSize <= 14) return GunShape::Pistol;
  if (w.fireInterval < 0.085f) return GunShape::Smg;
  if (w.range > 80.0f) return GunShape::Marksman;
  return GunShape::Rifle;
}

std::string_view gunShapeName(GunShape s) noexcept {
  switch (s) {
    case GunShape::Pistol: return "pistol";
    case GunShape::Smg: return "smg";
    case GunShape::Carbine: return "carbine";
    case GunShape::Rifle: return "rifle";
    case GunShape::Marksman: return "marksman";
    case GunShape::Sniper: return "sniper";
    case GunShape::Shotgun: return "shotgun";
    case GunShape::Lmg: return "lmg";
    case GunShape::Launcher: return "launcher";
    case GunShape::Grenade: return "grenade";
    case GunShape::Induction: return "induction";
  }
  return "rifle";
}

bool loadsSingly(GunShape s) noexcept {
  return s == GunShape::Shotgun || s == GunShape::Grenade || s == GunShape::Launcher;
}

bool ejectsCasings(GunShape s) noexcept {
  return s != GunShape::Launcher && s != GunShape::Grenade && s != GunShape::Induction;
}

Hold blend(const Hold& a, const Hold& b, f32 t) noexcept {
  Hold h;
  h.palm = glm::mix(a.palm, b.palm, t);
  const glm::vec3 al = glm::mix(a.along, b.along, t);
  h.along = glm::length(al) > 1e-5f ? glm::normalize(al) : b.along;
  glm::vec3 bk = glm::mix(a.back, b.back, t);
  bk -= h.along * glm::dot(bk, h.along);
  h.back = glm::length(bk) > 1e-5f ? glm::normalize(bk) : b.back;
  h.curl = std::lerp(a.curl, b.curl, t);
  h.trigger = std::lerp(a.trigger, b.trigger, t);
  return h;
}

Hold rightRest(GunShape s) noexcept {
  switch (s) {
    case GunShape::Pistol: return onGrip({0.026f, -0.068f, 0.066f});
    case GunShape::Launcher: return onGrip({0.026f, -0.082f, 0.05f});
    case GunShape::Smg: return onGrip({0.026f, -0.05f, 0.078f});
    default: return onGrip({0.046f, -0.034f, 0.086f});
  }
}

Hold leftRest(GunShape s) noexcept {
  const glm::vec3 p = foreSpot(s);
  switch (s) {
    case GunShape::Pistol:
      // The support hand wrapped round the front of the firing hand.
      return hold(p, {0.35f, 0.3f, -0.85f}, {-1.0f, 0.1f, 0.25f}, 0.78f);
    case GunShape::Launcher:
    case GunShape::Grenade:
      return clasp(p);
    default:
      return side(p);
  }
}

glm::vec3 magSeat(GunShape s) noexcept {
  switch (s) {
    case GunShape::Pistol: return {0.0f, -0.124f, 0.068f};
    case GunShape::Smg: return {0.0f, -0.136f, 0.082f};
    case GunShape::Lmg: return {-0.01f, -0.08f, -0.02f};   // the box's middle (held from its side)
    case GunShape::Shotgun: return {0.0f, -0.05f, -0.03f};  // the loading port, under the receiver
    case GunShape::Grenade: return {-0.075f, -0.01f, 0.03f};  // a chamber's mouth, drum swung out
    case GunShape::Launcher: return {0.0f, 0.02f, 0.27f};   // the breech, at the back of the tube
    default: return {0.0f, -0.098f, -0.004f};               // a magazine's base (or a cell's)
  }
}

glm::vec3 pouch(GunShape s) noexcept {
  return s == GunShape::Pistol ? glm::vec3(-0.12f, -0.42f, 0.16f) : glm::vec3(-0.14f, -0.44f, 0.12f);
}

ReloadBeats reloadBeats(GunShape s, i32 rounds) noexcept {
  const Script sc = scriptFor(s, rounds, false);
  if (sc.roundsFrom >= 0.0f) return {.out = sc.roundsFrom, .in = sc.roundsTo};
  return {.out = sc.take, .in = sc.seat};
}

ReloadPose reloadPose(GunShape s, f32 t, i32 rounds, bool empty) noexcept {
  t = std::clamp(t, 0.0f, 1.0f);
  const Script sc = scriptFor(s, rounds, empty);
  const Key k = sample(sc.keys, t);
  ReloadPose p;
  p.gun = k.gun;
  // The gun is carried low on the hip: as it is turned over for the work it
  // is also brought up into view, and some of its cant comes out.
  const f32 present = std::clamp(glm::length(k.gun.tilt) / 0.3f, 0.0f, 1.0f);
  p.gun.move.y += 0.075f * present;
  p.gun.move.z += 0.02f * present;
  p.gun.tilt.z += 0.12f * present;
  p.left = k.left;
  p.right = k.right;
  p.bolt = k.bolt;
  p.cover = k.cover;
  p.lift = k.lift;
  p.magTilt = 0.0f;
  const glm::vec3 seat = magSeat(s);
  // Where the magazine is when this hand holds it: its base in the cup of
  // the palm (or, an LMG's box, its side against it).
  auto inHand = [&](const Hold& h) {
    return h.palm - h.back * 0.012f - seat + (s == GunShape::Lmg ? glm::vec3(0.048f, 0.0f, 0.0f) : glm::vec3(0.0f));
  };
  switch (sc.mag) {
    case Script::Mag::Pull:
      if (t > sc.take && t < sc.seat) {
        p.magMove = inHand(p.left);
        p.magTilt = k.magTilt;
      }
      break;
    case Script::Mag::Drop:
      if (t >= sc.take) {
        const f32 fall = (t - sc.take) * 2.2f;  // reload-seconds don't matter: it is out of view in a moment
        p.dropShown = fall < 1.0f;
        p.dropMove = glm::vec3(-0.04f * fall, -0.06f * fall - 0.9f * fall * fall, 0.02f * fall);
      }
      if (t >= sc.take && t < sc.fetch) p.magShown = false;
      if (t >= sc.fetch && t < sc.seat) {
        p.magMove = inHand(p.left);
        p.magTilt = k.magTilt;
      }
      break;
    case Script::Mag::None:
      break;
  }
  // One at a time: each round from the pouch to the port and pushed in.
  if (sc.roundsFrom >= 0.0f) {
    const i32 n = std::max(1, rounds);
    p.magShown = false;
    if (t >= sc.roundsFrom && t < sc.roundsTo) {
      const f32 u = (t - sc.roundsFrom) / (sc.roundsTo - sc.roundsFrom) * static_cast<f32>(n);
      const i32 i = std::min(n - 1, static_cast<i32>(u));
      const f32 v = u - static_cast<f32>(i);
      const glm::vec3 in = glm::normalize(sc.portIn);
      const glm::vec3 lead = sc.port - in * (s == GunShape::Launcher ? 0.16f : 0.04f);
      const Hold from = under(pouch(s));
      const Hold at = pinch(lead, 0.7f);
      const Hold pushed = pinch(sc.port + in * (s == GunShape::Launcher ? 0.06f : 0.01f), 0.75f);
      if (v < 0.5f) p.left = blend(from, at, ease(v / 0.5f));
      else if (v < 0.75f) p.left = blend(at, pushed, ease((v - 0.5f) / 0.25f));
      else p.left = blend(pushed, from, ease((v - 0.75f) / 0.25f));
      p.roundInHand = v < 0.72f;
      p.roundsIn = i + (v >= 0.72f ? 1 : 0);
    } else if (t >= sc.roundsTo) {
      p.roundsIn = n;
    }
  }
  if (sc.chargeFrom >= 0.0f) {
    p.charge = t < sc.take ? 1.0f - window(t, 0.0f, sc.take) * 0.9f
             : t < sc.chargeFrom ? 0.0f
                                 : window(t, sc.chargeFrom, sc.chargeTo);
    p.arcs = t >= sc.chargeFrom && t < sc.chargeTo + 0.04f ? 1.0f - window(t, sc.chargeTo - 0.1f, sc.chargeTo + 0.04f) : 0.0f;
  }
  return p;
}

Kick kickOf(GunShape s) noexcept {
  switch (s) {
    case GunShape::Pistol: return {.back = 0.03f, .climb = 0.17f, .wander = 0.02f, .roll = 0.05f, .stiffness = 260.0f, .damping = 20.0f};
    case GunShape::Smg: return {.back = 0.012f, .climb = 0.035f, .wander = 0.022f, .roll = 0.025f, .stiffness = 430.0f, .damping = 27.0f};
    case GunShape::Carbine: return {.back = 0.016f, .climb = 0.045f, .wander = 0.012f, .roll = 0.015f, .stiffness = 370.0f, .damping = 27.0f};
    case GunShape::Rifle: return {.back = 0.024f, .climb = 0.07f, .wander = 0.016f, .roll = 0.02f, .stiffness = 300.0f, .damping = 24.0f};
    case GunShape::Marksman: return {.back = 0.04f, .climb = 0.15f, .wander = 0.012f, .roll = 0.03f, .stiffness = 200.0f, .damping = 18.0f, .shake = 0.15f};
    case GunShape::Sniper: return {.back = 0.07f, .climb = 0.28f, .wander = 0.02f, .roll = 0.06f, .stiffness = 120.0f, .damping = 13.0f, .shake = 0.45f};
    case GunShape::Shotgun: return {.back = 0.08f, .climb = 0.32f, .wander = 0.03f, .roll = 0.08f, .stiffness = 140.0f, .damping = 14.0f, .shake = 0.55f};
    case GunShape::Lmg: return {.back = 0.016f, .climb = 0.035f, .wander = 0.03f, .roll = 0.03f, .stiffness = 380.0f, .damping = 24.0f, .shake = 0.16f};
    case GunShape::Launcher: return {.back = 0.09f, .climb = 0.2f, .wander = 0.02f, .roll = 0.05f, .stiffness = 90.0f, .damping = 11.0f, .shake = 0.85f};
    case GunShape::Grenade: return {.back = 0.05f, .climb = 0.2f, .wander = 0.02f, .roll = 0.05f, .stiffness = 150.0f, .damping = 15.0f, .shake = 0.3f};
    case GunShape::Induction: return {.back = 0.03f, .climb = 0.08f, .wander = 0.01f, .roll = 0.02f, .stiffness = 240.0f, .damping = 22.0f, .shake = 0.1f};
  }
  return {};
}

f32 casingDelay(GunShape s, f32 interval) noexcept {
  switch (s) {
    case GunShape::Shotgun: return 0.1f + std::min(0.42f, interval * 0.6f) * 0.45f;  // when the pump comes back
    case GunShape::Sniper: return 0.25f + std::min(0.75f, interval * 0.65f) * 0.5f;  // when the bolt comes back
    case GunShape::Pistol: return 0.02f;
    default: return 0.012f;
  }
}

CyclePose cyclePose(GunShape s, f32 since, f32 interval) noexcept {
  CyclePose c;
  c.left = leftRest(s);
  c.right = rightRest(s);
  if (since < 0.0f) return c;
  switch (s) {
    case GunShape::Pistol:
      // The slide slams back and returns.
      c.bolt = since < 0.018f ? since / 0.018f : 1.0f - window(since, 0.018f, 0.075f);
      break;
    case GunShape::Smg:
    case GunShape::Carbine:
    case GunShape::Rifle:
    case GunShape::Marksman:
    case GunShape::Lmg:
      // The bolt carrier, seen through the port: in and out in a blink.
      c.bolt = since < 0.01f ? since / 0.01f * 0.6f : 0.6f * (1.0f - window(since, 0.01f, std::min(0.05f, interval * 0.6f)));
      break;
    case GunShape::Shotgun: {
      // Pump: the left hand rides it back and drives it forward.
      const f32 d = std::min(0.42f, interval * 0.6f);
      const f32 u = window(since, 0.1f, 0.1f + d);
      c.bolt = u < 0.45f ? ease(u / 0.45f) : 1.0f - ease((u - 0.45f) / 0.55f);
      c.left.palm.z += 0.06f * c.bolt;
      c.gun.tilt.z = -0.08f * std::sin(u * kPi);
      c.gun.move.y = -0.006f * std::sin(u * kPi);
      break;
    }
    case GunShape::Sniper: {
      // The right hand off the grip, the bolt up, back (the case flies), home, down.
      const f32 d = std::min(0.75f, interval * 0.65f);
      const f32 u = window(since, 0.25f, 0.25f + d);
      if (u <= 0.0f || u >= 1.0f) break;
      const glm::vec3 knobAt{0.078f, 0.02f, 0.04f};
      const Hold grip = rightRest(s);
      const Hold at = knob(knobAt + glm::vec3(0.016f, -0.004f, 0.0f));
      const Hold up = knob(knobAt + glm::vec3(0.008f, 0.03f, 0.0f));
      const Hold back = knob(knobAt + glm::vec3(0.008f, 0.03f, 0.08f));
      if (u < 0.15f) c.right = blend(grip, at, ease(u / 0.15f));
      else if (u < 0.3f) { c.right = blend(at, up, ease((u - 0.15f) / 0.15f)); c.lift = ease((u - 0.15f) / 0.15f); }
      else if (u < 0.5f) { c.right = blend(up, back, ease((u - 0.3f) / 0.2f)); c.lift = 1.0f; c.bolt = ease((u - 0.3f) / 0.2f); }
      else if (u < 0.7f) { c.right = blend(back, up, ease((u - 0.5f) / 0.2f)); c.lift = 1.0f; c.bolt = 1.0f - ease((u - 0.5f) / 0.2f); }
      else if (u < 0.8f) { c.right = blend(up, at, ease((u - 0.7f) / 0.1f)); c.lift = 1.0f - ease((u - 0.7f) / 0.1f); }
      else c.right = blend(at, grip, ease((u - 0.8f) / 0.2f));
      c.gun.tilt.z = 0.12f * std::sin(u * kPi);
      c.gun.move.x = -0.01f * std::sin(u * kPi);
      break;
    }
    case GunShape::Grenade:
      // The drum turns the next chamber up.
      c.drum = ease(window(since, 0.08f, 0.26f));
      break;
    case GunShape::Induction:
      c.charge = std::min(1.0f, 0.15f + window(since, 0.02f, std::max(0.05f, interval)) * 0.85f);
      break;
    case GunShape::Launcher:
      break;
  }
  return c;
}

GunOffset sprintPose(GunShape s, f32 amount, f32 stride) noexcept {
  const f32 a = ease(amount);
  if (a <= 0.0f) return {};
  GunOffset o;
  const f32 sw = std::sin(stride), bob = std::fabs(std::cos(stride));
  switch (s) {
    case GunShape::Pistol:
      // Down at the side, muzzle to the floor ahead.
      o = off({0.02f, -0.07f, 0.06f}, {-0.95f, 0.25f, 0.25f});
      o.move.y += bob * 0.018f;
      o.tilt.x += sw * 0.1f;
      break;
    case GunShape::Launcher:
      // On the shoulder, tipped up and in.
      o = off({0.03f, 0.03f, 0.06f}, {0.32f, 0.3f, 0.22f});
      o.move.y += bob * 0.02f;
      o.tilt.y += sw * 0.05f;
      break;
    case GunShape::Lmg:
      o = off({-0.03f, -0.06f, 0.05f}, {-0.42f, 0.62f, 0.38f});
      o.move.y += bob * 0.03f;
      o.tilt.y += sw * 0.1f;
      o.tilt.z += sw * 0.06f;
      break;
    default:
      // Across the chest, muzzle down and to the left, swinging with the stride.
      o = off({-0.03f, -0.05f, 0.05f}, {-0.5f, 0.72f, 0.42f});
      o.move.y += bob * 0.024f;
      o.move.x += sw * 0.014f;
      o.tilt.y += sw * 0.09f;
      o.tilt.z += sw * 0.07f;
      break;
  }
  o.move *= a;
  o.tilt *= a;
  return o;
}

f32 holsterSeconds(GunShape s) noexcept {
  switch (s) {
    case GunShape::Pistol: return 0.14f;
    case GunShape::Lmg:
    case GunShape::Launcher: return 0.24f;
    default: return 0.18f;
  }
}

f32 drawSeconds(GunShape s) noexcept {
  switch (s) {
    case GunShape::Pistol: return 0.26f;
    case GunShape::Smg: return 0.3f;
    case GunShape::Sniper: return 0.45f;
    case GunShape::Lmg: return 0.5f;
    case GunShape::Launcher: return 0.55f;
    default: return 0.38f;
  }
}

GunOffset holsterPose(GunShape s, f32 t) noexcept {
  const f32 e = ease(t) * ease(t);  // slow out of the hands, then quick
  const f32 roll = s == GunShape::Pistol ? -0.5f : 0.45f;
  return off({0.06f * e, -0.34f * e, 0.05f * e}, {-0.95f * e, 0.2f * e, roll * e});
}

GunOffset drawPose(GunShape s, f32 t) noexcept {
  const f32 e = easeOutBack(t);  // comes up past its place and settles back
  const f32 left = 1.0f - e;
  const f32 roll = s == GunShape::Pistol ? -0.4f : 0.5f;
  GunOffset o = off({0.05f * left, -0.32f * left, 0.04f * left}, {-0.85f * left, -0.15f * left, roll * left});
  // A little settle of the wrist as it arrives.
  o.tilt.z += std::sin(window(t, 0.55f, 1.0f) * kPi) * 0.04f;
  return o;
}

DryPose dryPose(GunShape s, f32 t) noexcept {
  DryPose d;
  t = std::clamp(t, 0.0f, 1.0f);
  // The squeeze, and the dead little jerk of a trigger with nothing behind it.
  d.trigger = t < 0.12f ? std::lerp(0.38f, 1.0f, ease(t / 0.12f)) : std::lerp(1.0f, 0.38f, ease(window(t, 0.14f, 0.3f)));
  const f32 twitch = std::sin(window(t, 0.1f, 0.22f) * kPi);
  d.gun.tilt.x -= 0.03f * twitch;
  d.gun.move.z += 0.006f * twitch;
  // Then turned to look at it: canted over, lifted a touch, back again.
  const f32 look = std::sin(window(t, 0.22f, 1.0f) * kPi);
  const f32 cant = s == GunShape::Pistol ? 0.55f : 0.42f;
  d.gun.tilt.z += cant * look;
  d.gun.tilt.x += 0.1f * look;
  d.gun.move += glm::vec3(-0.015f, 0.018f, 0.02f) * look;
  return d;
}

}  // namespace playground::game::erebus
