// =============================================================================
//  MissionSceneAegis.cpp — AEGIS BARRIER, as the Bulwark sees it
//  (MissionScene.h). The world runs it (erebus::AegisRun, its numbers
//  erebus::kAegis); this draws it.
//
//  THE GAUNTLET: the view turns down and to the left as the left hand comes
//  up, palm up. The hand turns, back of it to you, and a screen lights on
//  the gauntlet, two chevrons on it pointing up. The right forefinger lands
//  on it and swipes up, and the screen lifts off the glove with the finger.
//  THE MENU: it opens out in front of you, a frame of light with pages in
//  it, and the view comes back to the middle. The right hand swipes it once
//  left, twice more left, then once right, back to the shield's page, and
//  taps the shield.
//  THE COVER: the menu folds away and the view swings out in front of you
//  to watch the armour climb your body from the feet up: a lit shell round
//  every part of you, see-through, in your own shape (Figures.cpp,
//  appendOperative's `aegis`), with motes of light over it. Then the view
//  is back behind your eyes, and the edges of the screen keep a faint blue
//  while the shield holds.
//
//  Built like SYSTEMS BREACH's hands (MissionHands.h).
// =============================================================================

#include "MissionScene.h"
#include "ErebusAudio.h"
#include "MissionHands.h"

#include <algorithm>
#include <array>
#include <cmath>

#include <glm/geometric.hpp>

namespace playground::app {
namespace {

namespace erebus = game::erebus;

using hands::ArmPose;
using hands::blendDir;
using hands::ease;
using hands::glass;
using hands::jitter;
using hands::kTwoPi;
using hands::orthoTo;
using hands::plate;
using hands::Shapes;
using hands::ViewFrame;

render::Material glowing(f32 strength, glm::vec3 tint = kAegisGlow) { return hands::lit(strength, tint); }

// The Bulwark's plate: heavier and duller than the Oracle's, a dark
// gunmetal that has taken hits.
const render::Material& bulwarkPlate() {
  static const render::Material m = [] {
    render::Material p{.type = render::MaterialType::Armour,
                       .baseColourFactor = glm::vec4(0.1f, 0.105f, 0.115f, 1.0f),
                       .metallicFactor = 0.45f,
                       .roughnessFactor = 0.62f};
    p.wear = 0.7f;
    return p;
  }();
  return m;
}

// What was just drawn becomes light you can see through (MeshInstance::glow).
void asGlow(const Shapes& s, usize from) {
  for (usize i = from; i < s.frame.meshes.size(); ++i) s.frame.meshes[i].glow = true;
}

// A lit bar you can see through.
void holoBar(const Shapes& s, glm::vec3 a, glm::vec3 b, glm::vec3 facing, f32 wide, f32 deep, f32 strength,
             glm::vec3 tint = kAegisGlow) {
  const usize from = s.frame.meshes.size();
  s.bar(a, b, facing, wide, deep, glowing(strength, tint));
  asGlow(s, from);
}

// The arm, in the Bulwark's plate, with its extra armour: a guard over the
// knuckles, a ridge down the back of the vambrace with a lit stud at each
// end, a heavier cop over the elbow.
void drawArm(const Shapes& s, const ArmPose& p, bool right, glm::vec3 shoulderDir) {
  hands::drawArm(s, p, right, shoulderDir, kAegisGlow, &bulwarkPlate());
  const glm::vec3 across = p.toLittle(right);
  const glm::vec3 k = p.knuckles();
  s.bar(k - across * 0.044f + p.back * 0.024f, k + across * 0.044f + p.back * 0.024f, p.back, 0.022f, 0.012f,
        bulwarkPlate());
  const glm::vec3 fore = p.elbow - p.wrist;
  const glm::vec3 armBack = orthoTo(p.back, glm::normalize(fore));
  const glm::vec3 r0 = p.wrist + fore * 0.2f + armBack * 0.052f, r1 = p.wrist + fore * 0.78f + armBack * 0.05f;
  s.bar(r0, r1, armBack, 0.026f, 0.014f, bulwarkPlate());
  s.ball(r0 + armBack * 0.009f, 0.006f, glowing(1.6f));
  s.ball(r1 + armBack * 0.009f, 0.006f, glowing(1.6f));
  s.ball(p.elbow - fore * 0.02f + armBack * 0.02f, 0.112f, bulwarkPlate());
}

constexpr f32 kAegisViewRate = 10.0f;  // how fast the view swings out in front of you and back (per second)
constexpr f32 kAegisCamAhead = 2.7f;   // metres in front of you, looking back at you
constexpr f32 kAegisCamSide = 0.7f;    // and off to your right a little, so it is not dead on
constexpr f32 kAegisCamUp = 1.45f;     // metres above your feet
constexpr f32 kAegisSweepStart = 0.22f;  // seconds into the cover, the view out, before the armour climbs
constexpr f32 kAegisBodyHeight = 1.85f;

// The panel: its centre, its right and up (in its plane), the way it faces
// (toward the eye), and its size.
struct Panel {
  glm::vec3 c{0.0f}, x{1.0f, 0.0f, 0.0f}, y{0.0f, 1.0f, 0.0f}, n{0.0f, 0.0f, 1.0f};
  f32 w = 0.1f, h = 0.06f;
  [[nodiscard]] glm::vec3 at(f32 px, f32 py, f32 lift = 0.0f) const noexcept { return c + x * px + y * py + n * lift; }
};

// A lit line on the panel, from (ax, ay) to (bx, by), `wide` thick; with
// `clip`, only the part of it inside the panel's sides (a page sliding out
// goes behind the frame's edge, not past it).
void line(const Shapes& s, const Panel& p, glm::vec2 a, glm::vec2 b, f32 wide, f32 strength,
          glm::vec3 tint = kAegisGlow, bool clip = false) {
  if (wide <= 1e-5f) return;
  if (clip) {
    const f32 hw = p.w * 0.5f - 0.004f;
    if ((a.x < -hw && b.x < -hw) || (a.x > hw && b.x > hw)) return;
    auto cut = [&](glm::vec2& q, const glm::vec2& o) {
      for (const f32 edge : {-hw, hw}) {
        if ((edge < 0.0f ? q.x < edge : q.x > edge) && std::abs(o.x - q.x) > 1e-6f) {
          q = glm::mix(q, o, (edge - q.x) / (o.x - q.x));
        }
      }
    };
    cut(a, b);
    cut(b, a);
  }
  holoBar(s, p.at(a.x, a.y, 0.001f), p.at(b.x, b.y, 0.001f), p.n, wide, 0.0008f, strength, tint);
}

// A loop of `sides` straight pieces round (cx, cy), `r` out, starting at `turn`.
void loop(const Shapes& s, const Panel& p, glm::vec2 c, f32 r, int sides, f32 turn, f32 wide, f32 strength,
          glm::vec3 tint = kAegisGlow) {
  for (int k = 0; k < sides; ++k) {
    const f32 a0 = turn + kTwoPi * static_cast<f32>(k) / static_cast<f32>(sides);
    const f32 a1 = turn + kTwoPi * static_cast<f32>(k + 1) / static_cast<f32>(sides);
    line(s, p, c + glm::vec2(std::cos(a0), std::sin(a0)) * r, c + glm::vec2(std::cos(a1), std::sin(a1)) * r, wide,
         strength, tint);
  }
}

// The same, clipped to the panel's sides.
void loopClipped(const Shapes& s, const Panel& p, glm::vec2 c, f32 r, int sides, f32 turn, f32 wide, f32 strength) {
  for (int k = 0; k < sides; ++k) {
    const f32 a0 = turn + kTwoPi * static_cast<f32>(k) / static_cast<f32>(sides);
    const f32 a1 = turn + kTwoPi * static_cast<f32>(k + 1) / static_cast<f32>(sides);
    line(s, p, c + glm::vec2(std::cos(a0), std::sin(a0)) * r, c + glm::vec2(std::cos(a1), std::sin(a1)) * r, wide,
         strength, kAegisGlow, true);
  }
}

// One page of the menu, drawn `dx` across from the middle (a page sliding
// in or out thins as it goes), `fade` 0..1. The pages: the suit's readings,
// a sweep of what is near, the shield (the one tapped), the loadout.
void drawPage(const Shapes& s, const Panel& p, i32 page, f32 dx, f32 fade, f32 clock, f32 tapped) {
  if (fade <= 0.02f) return;
  const f32 u = p.w, v = p.h;  // the page's own units: its share of the panel
  const f32 t = 0.0045f * fade;  // a line's thickness
  auto L = [&](f32 ax, f32 ay, f32 bx, f32 by, f32 strength = 2.2f, f32 wide = 1.0f) {
    line(s, p, {dx + ax * u, ay * v}, {dx + bx * u, by * v}, t * wide, strength, kAegisGlow, true);
  };
  // Its heading: a lit strip, and a rule under it.
  L(-0.36f, 0.33f, -0.36f + 0.1f + 0.05f * static_cast<f32>(page), 0.33f, 3.5f, 1.6f);
  L(-0.36f, 0.25f, 0.36f, 0.25f, 1.0f, 0.5f);
  switch (page) {
    case 0:  // the suit's readings: bars of different lengths
      for (int k = 0; k < 4; ++k) {
        const f32 y = 0.12f - 0.13f * static_cast<f32>(k);
        L(-0.34f, y, 0.34f, y, 0.8f, 0.6f);
        L(-0.34f, y, -0.34f + 0.68f * (0.85f - 0.17f * static_cast<f32>(k)), y, 3.0f, 2.0f);
      }
      break;
    case 1: {  // a sweep of what is near: rings, a cross, the turning arm
      const glm::vec2 c(dx, -0.07f * v);
      loopClipped(s, p, c, 0.2f * v, 24, 0.0f, t, 1.6f);
      loopClipped(s, p, c, 0.11f * v, 18, 0.0f, t * 0.7f, 1.2f);
      L(-0.14f, -0.07f, 0.14f, -0.07f, 0.9f, 0.6f);
      line(s, p, c + glm::vec2(0.0f, -0.24f * v), c + glm::vec2(0.0f, 0.12f * v), t * 0.6f, 0.9f, kAegisGlow, true);
      const f32 a = clock * 3.0f;
      line(s, p, c, c + glm::vec2(std::cos(a), std::sin(a)) * 0.2f * v, t * 1.4f, 4.0f, kAegisGlow, true);
      line(s, p, c + glm::vec2(0.07f * v, 0.05f * v), c + glm::vec2(0.08f * v, 0.06f * v), t * 2.5f, 5.0f,
           glm::vec3(1.0f, 0.55f, 0.3f), true);
      break;
    }
    case 2: {  // the shield: a hexagon in a hexagon, a spine down it
      const glm::vec2 c(dx, -0.06f * v);
      const f32 burn = 1.0f + 3.0f * tapped;
      const f32 r = (0.25f + 0.04f * tapped) * v;
      loopClipped(s, p, c, r, 6, kTwoPi / 4.0f, t * (1.6f + tapped), 3.0f * burn);
      loopClipped(s, p, c, r * 0.68f, 6, kTwoPi / 4.0f, t, 2.0f * burn);
      line(s, p, c + glm::vec2(0.0f, -r * 0.68f), c + glm::vec2(0.0f, r * 0.68f), t * 1.2f, 2.5f * burn,
           kAegisGlow, true);
      // A soft pulse round it, waiting for the tap.
      const f32 pulse = std::fmod(clock * 1.4f, 1.0f);
      if (tapped <= 0.0f) loopClipped(s, p, c, r * (1.0f + 0.25f * pulse), 6, kTwoPi / 4.0f, t * (1.0f - pulse), 1.5f);
      break;
    }
    default:  // the loadout: a grid of slots
      for (int row = 0; row < 2; ++row) {
        for (int col = 0; col < 3; ++col) {
          const f32 x = -0.24f + 0.24f * static_cast<f32>(col), y = 0.04f - 0.22f * static_cast<f32>(row);
          L(x - 0.09f, y - 0.08f, x + 0.09f, y - 0.08f, 1.4f, 0.7f);
          L(x - 0.09f, y + 0.08f, x + 0.09f, y + 0.08f, 1.4f, 0.7f);
          L(x - 0.09f, y - 0.08f, x - 0.09f, y + 0.08f, 1.4f, 0.7f);
          L(x + 0.09f, y - 0.08f, x + 0.09f, y + 0.08f, 1.4f, 0.7f);
          if ((row + col) % 2 == 0) L(x - 0.05f, y, x + 0.05f, y, 3.0f, 1.6f);
        }
      }
      break;
  }
}

// The panel itself: dark glass on the gauntlet, a frame of light when it is
// out in the air; faint lines across it so it reads as projected; the
// page dots; and the pages, sliding.
void drawPanel(const Shapes& s, const Panel& p, f32 pageShown, f32 clock, f32 tapped, f32 out, bool onGlove) {
  const f32 hw = p.w * 0.5f, hh = p.h * 0.5f;
  if (onGlove) {
    // A plated bezel with a screw at each corner, dark glass in it.
    s.bar(p.at(-hw - 0.005f, 0.0f, -0.003f), p.at(hw + 0.005f, 0.0f, -0.003f), p.n, p.h + 0.01f, 0.006f,
          bulwarkPlate());
    s.bar(p.at(-hw, 0.0f, -0.0005f), p.at(hw, 0.0f, -0.0005f), p.n, p.h, 0.003f, glass());
    for (int sx = -1; sx <= 1; sx += 2) {
      for (int sy = -1; sy <= 1; sy += 2) {
        s.ball(p.at((hw + 0.0015f) * static_cast<f32>(sx), (hh + 0.0015f) * static_cast<f32>(sy), 0.0005f), 0.0045f,
               plate());
      }
    }
  } else if (out > 0.2f) {
    // Out in the air: a faint sheet of light you can see through, a little
    // brighter along the top where the heading is.
    holoBar(s, p.at(-hw, 0.0f), p.at(hw, 0.0f), p.n, p.h, 0.0004f, 0.035f * out);
    holoBar(s, p.at(-hw, hh * 0.78f), p.at(hw, hh * 0.78f), p.n, p.h * 0.18f, 0.0004f, 0.05f * out);
  }
  const f32 edge = 0.0018f + 0.0022f * out;
  const f32 bright = 2.0f + 1.5f * out + 4.0f * tapped;
  line(s, p, {-hw, hh}, {hw, hh}, edge, bright);
  line(s, p, {-hw, -hh}, {hw, -hh}, edge, bright);
  line(s, p, {-hw, -hh}, {-hw, hh}, edge, bright);
  line(s, p, {hw, -hh}, {hw, hh}, edge, bright);
  // The corners, heavier.
  const f32 cl = std::min(p.w, p.h) * 0.18f;
  for (int sx = -1; sx <= 1; sx += 2) {
    for (int sy = -1; sy <= 1; sy += 2) {
      const glm::vec2 c(hw * static_cast<f32>(sx), hh * static_cast<f32>(sy));
      line(s, p, c, c - glm::vec2(cl * static_cast<f32>(sx), 0.0f), edge * 2.2f, bright * 1.4f);
      line(s, p, c, c - glm::vec2(0.0f, cl * static_cast<f32>(sy)), edge * 2.2f, bright * 1.4f);
    }
  }
  if (out > 0.3f) {
    // Faint lines across it, drifting up: it is light, not glass.
    const f32 drift = std::fmod(clock * 0.03f, 0.022f);
    for (f32 y = -hh + drift; y < hh; y += 0.022f) line(s, p, {-hw, y}, {hw, y}, 0.0007f * out, 0.9f);
  }
  if (out < 0.5f) {
    // On the glove: the shield's mark and a few lines of readout down the
    // left; two chevrons pointing up, breathing: swipe it up.
    loop(s, p, {-hw * 0.62f, hh * 0.38f}, hh * 0.28f, 6, kTwoPi / 4.0f, 0.0011f, 2.6f);
    for (int k = 0; k < 3; ++k) {
      const f32 y = -hh * 0.1f - hh * 0.25f * static_cast<f32>(k);
      line(s, p, {-hw * 0.82f, y}, {-hw * (0.55f - 0.08f * static_cast<f32>(k % 2)), y}, 0.0011f, 1.6f);
    }
    line(s, p, {hw * 0.55f, -hh * 0.6f}, {hw * 0.55f, hh * 0.6f}, 0.0009f, 1.0f);
    line(s, p, {hw * 0.55f, -hh * 0.6f}, {hw * 0.55f, -hh * 0.6f + hh * 1.2f * 0.75f}, 0.0022f, 3.0f);
    const f32 breathe = 0.6f + 0.4f * std::sin(clock * 8.0f);
    for (int k = 0; k < 2; ++k) {
      const f32 y = -0.012f + 0.014f * static_cast<f32>(k);
      line(s, p, {-0.014f, y - 0.007f}, {0.0f, y}, 0.002f * breathe, 3.0f);
      line(s, p, {0.014f, y - 0.007f}, {0.0f, y}, 0.002f * breathe, 3.0f);
    }
    return;
  }
  // The pages, the one showing and whichever is sliding in.
  for (i32 page = 0; page < erebus::kAegisPages; ++page) {
    const f32 off = static_cast<f32>(page) - pageShown;
    if (std::abs(off) >= 0.95f) continue;
    drawPage(s, p, page, off * p.w * 0.75f, (1.0f - std::abs(off) / 0.95f) * std::clamp((out - 0.5f) * 2.0f, 0.0f, 1.0f),
             clock, page == erebus::kAegisShieldPage ? tapped : 0.0f);
  }
  // Which page: a dot each, the one showing lit.
  for (i32 page = 0; page < erebus::kAegisPages; ++page) {
    const f32 x = (static_cast<f32>(page) - 1.5f) * 0.018f;
    const f32 on = std::clamp(1.0f - std::abs(static_cast<f32>(page) - pageShown), 0.0f, 1.0f);
    line(s, p, {x - 0.003f, -hh + 0.012f}, {x + 0.003f, -hh + 0.012f}, 0.0025f + 0.002f * on, 1.0f + 4.0f * on);
  }
}

// The right forefinger out, its tip on `tip`, the hand coming from the
// lower right, the back of it up and a little toward you; `toward` the way
// the finger points.
ArmPose pointing(const ViewFrame& v, glm::vec3 tip, glm::vec3 toward) {
  ArmPose p{.curl = {0.0f, 0.85f, 0.9f, 0.95f}, .thumbCurl = 0.75f};
  p.along = glm::normalize(toward);
  p.back = orthoTo(v.dir({0.3f, 0.9f, -0.35f}), p.along);
  p.wrist = v.eye;  // placed from where the tip falls
  p.wrist = tip - (p.indexTip(true) - p.wrist);
  p.elbow = p.wrist - p.along * 0.18f + v.dir({0.6f, -0.72f, -0.3f}) * 0.2f;
  return p;
}

}  // namespace

// ---------------------------------------------------------------- the view

// How far the view is turned to the left hand while the gauntlet is in it:
// (right, down) degrees, so left is negative. In as the hand comes up, held
// through the turn and the swipe up, back to the middle as the menu opens.
glm::vec2 MissionScene::aegisViewDegrees() const {
  const erebus::AegisRun& run = world_->operative(local_).aegis;
  if (run.stage != erebus::AegisStage::Hand) return glm::vec2(0.0f);
  const erebus::AegisTuning& k = erebus::kAegis;
  f32 w = 0.0f;
  if (run.t < k.raiseSeconds) w = ease(run.t / std::max(1e-3f, k.raiseSeconds));
  else if (run.t < k.swipeUpEnd()) w = 1.0f;
  else w = 1.0f - ease((run.t - k.swipeUpEnd()) / std::max(1e-3f, k.projectSeconds));
  return glm::vec2(-k.viewLeftDegrees, k.viewDownDegrees) * w;
}

// AEGIS BARRIER's cover: from in front of you and a little to the right,
// looking back at your chest; `eye` and `look` are where the view is when
// it is not out.
engine::CameraPose MissionScene::aegisPose(f32 alpha, glm::vec3 eye, glm::vec3 look, f32 fov) const {
  const erebus::Operative& me = world_->operative(local_);
  const glm::vec3 feet = glm::mix(me.previousFeet, me.feet, alpha);
  const f32 yaw = glm::radians(yawDegrees_);
  const glm::vec3 forward(std::cos(yaw), 0.0f, std::sin(yaw));
  const glm::vec3 right = glm::normalize(glm::cross(forward, glm::vec3(0.0f, 1.0f, 0.0f)));
  // It swings round you rather than through you: out past your right
  // shoulder and round to the front, turning onto your chest early.
  const f32 b = aegisView_ * aegisView_ * (3.0f - 2.0f * aegisView_);
  const f32 reach = std::sqrt(kAegisCamAhead * kAegisCamAhead + kAegisCamSide * kAegisCamSide);
  const f32 round = std::atan2(kAegisCamAhead, kAegisCamSide) * b;  // 0: off your right side .. the front
  const glm::vec3 offset = (right * std::cos(round) + forward * std::sin(round)) * (reach * b);
  const glm::vec3 position = glm::mix(eye, feet + glm::vec3(0.0f, kAegisCamUp, 0.0f), b) + offset;
  const glm::vec3 at = feet + glm::vec3(0.0f, 1.05f, 0.0f);
  const glm::vec3 target = glm::mix(look, at, ease(b * 2.2f));
  return {.position = position, .rotation = engine::lookRotation(position, target), .fovDegrees = fov};
}

// How far up a player's body the armour has climbed (0 none .. 1 all of
// it), and how bright it burns: climbing in the cover; held faint while the
// shield holds (anyone's, seen from outside); flaring where a hit lands.
glm::vec2 MissionScene::aegisShell(usize player) const {
  const erebus::Operative& op = world_->operative(player);
  const f32 hit = player < aegisHit_.size() ? aegisHit_[player] : 0.0f;
  if (op.aegis.stage == erebus::AegisStage::Cover) {
    const f32 climb = ease((op.aegis.t - kAegisSweepStart) / std::max(1e-3f, erebus::kAegis.sweepSeconds));
    return {std::max(climb, 0.001f), 1.4f + hit};
  }
  if (op.overshield > 0.0f) return {1.0f, 0.45f + 0.25f * (op.overshield / std::max(1.0f, op.overshieldMax)) + hit};
  return {0.0f, 0.0f};
}

void MissionScene::makeAegisEmitters() {
  // Motes of light over the armour: they hang where they come and fade.
  aegisMotes_ = particles_.addEmitter({.spawnExtent = {0.05f, 0.05f, 0.05f}, .maxParticles = 1400, .lifetime = 0.4f,
                                       .lifetimeJitter = 0.4f, .velocity = {0.0f, 0.25f, 0.0f}, .spreadSpeed = 0.15f,
                                       .drag = 3.0f, .startSize = 0.04f, .endSize = 0.012f,
                                       .startColour = {0.9f, 2.0f, 2.6f, 0.0f},
                                       .endColour = {0.15f, 0.45f, 0.8f, 0.0f}, .fadeOut = 0.6f});
  // When it breaks: shards of it, flung off and falling.
  aegisShards_ = particles_.addEmitter({.spawnExtent = {0.25f, 0.8f, 0.25f}, .maxParticles = 600, .lifetime = 0.7f,
                                        .lifetimeJitter = 0.4f, .velocity = {0.0f, 1.2f, 0.0f}, .spreadSpeed = 3.5f,
                                        .acceleration = {0.0f, -7.0f, 0.0f}, .drag = 1.2f, .startSize = 0.035f,
                                        .endSize = 0.01f, .startColour = {1.4f, 3.0f, 4.0f, 0.0f},
                                        .endColour = {0.2f, 0.5f, 1.0f, 0.0f}, .fadeOut = 0.5f, .stretch = 0.02f});
}

// ------------------------------------------------------------ each step

// The swipes' and the tap's sounds, the shield going up, the view out in
// front of you and back, the motes over the armour, the blue at the
// screen's edges, and a hit's flare fading.
void MissionScene::updateAegis(f32 dt) {
  const erebus::AegisTuning& k = erebus::kAegis;
  const usize players = world_->operatives().size();
  aegisWas_.resize(players, erebus::AegisStage::None);
  aegisHit_.resize(players, 0.0f);
  for (usize i = 0; i < players; ++i) {
    const erebus::Operative& op = world_->operative(i);
    const erebus::AegisRun& run = op.aegis;
    const erebus::AegisStage was = aegisWas_[i];
    aegisWas_[i] = run.stage;
    aegisHit_[i] = std::max(0.0f, aegisHit_[i] - dt * 3.0f);
    if (i == local_ && run.stage == erebus::AegisStage::Hand) {
      if (was != erebus::AegisStage::Hand) {
        aegisSwipesHeard_ = 0;
        aegisLiftHeard_ = false;
      }
      // The swipe up off the glove.
      if (!aegisLiftHeard_ && run.t >= k.turnEnd() + k.swipeUpSeconds * 0.35f) {
        aegisLiftHeard_ = true;
        sfx(erebus::Sfx::UiMove, 0.6f, 0.8f);
      }
      // A tick for each page as the finger drags it across.
      for (; aegisSwipesHeard_ < k.swipes &&
             run.t >= k.projectEnd() + (static_cast<f32>(aegisSwipesHeard_) + 0.5f) * k.swipeSeconds;
           ++aegisSwipesHeard_) {
        sfx(erebus::Sfx::UiMove, 0.5f, aegisSwipesHeard_ == k.swipes - 1 ? 1.05f : 1.25f);
      }
    }
    if (run.stage == erebus::AegisStage::Cover && was != erebus::AegisStage::Cover) {
      // The tap: it takes, and the shield goes up.
      if (i == local_) {
        sfx(erebus::Sfx::UiSelect, 0.7f, 1.2f);
        sfx(erebus::Sfx::AbilityBarrier);
      } else {
        sfxAt(erebus::Sfx::AbilityBarrier, op.feet, 0.7f);
      }
    }
    // Motes over the armour: thick where it is climbing, a few while it holds.
    const glm::vec2 shell = aegisShell(i);
    if (shell.x > 0.0f && op.up() && !op.out && (i != local_ || aegisView_ > 0.6f)) {
      const bool climbing = run.stage == erebus::AegisStage::Cover;
      const int motes = climbing ? 7 : (jitter(aegisSeed_, 0u) > 0.6f ? 1 : 0);
      for (int m = 0; m < motes; ++m) {
        ++aegisSeed_;
        const f32 top = shell.x * kAegisBodyHeight;
        const f32 h = climbing && m < 3 ? top - 0.08f * std::abs(jitter(aegisSeed_, 1u)) : top * (0.5f + 0.5f * jitter(aegisSeed_, 2u));
        const f32 a = kTwoPi * jitter(aegisSeed_, 3u);
        const f32 r = h > 1.5f ? 0.2f : 0.3f;
        particles_.burst(aegisMotes_, 1, op.feet + glm::vec3(std::cos(a) * r, std::max(0.05f, h), std::sin(a) * r));
      }
    }
  }
  // Our own view: out in front of us once the shield takes, back in before
  // the cover is over.
  const erebus::Operative& me = world_->operative(local_);
  const bool out = me.aegis.stage == erebus::AegisStage::Cover && me.aegis.t < k.coverSeconds - 0.3f;
  const f32 want = out ? 1.0f : 0.0f;
  aegisView_ += (want - aegisView_) * std::min(1.0f, dt * kAegisViewRate);
  if (!out && aegisView_ < 0.01f) aegisView_ = 0.0f;
  // The faint blue at the edges while the shield holds.
  const f32 tint = me.overshield > 0.0f ? 0.35f + 0.65f * (me.overshield / std::max(1.0f, me.overshieldMax)) : 0.0f;
  aegisTint_ += (tint - aegisTint_) * std::min(1.0f, dt * 5.0f);
  if (aegisTint_ < 0.005f) aegisTint_ = 0.0f;
}

// A hit on a shield: its armour flares; and it breaking flings shards.
void MissionScene::aegisHit(usize player, bool broke) {
  if (player >= world_->operatives().size()) return;
  aegisHit_.resize(world_->operatives().size(), 0.0f);
  aegisHit_[player] = 1.0f;
  if (broke) particles_.burst(aegisShards_, 140, world_->operative(player).feet + glm::vec3(0.0f, 0.95f, 0.0f));
}

// ------------------------------------------------------------- the frame

void MissionScene::extractAegis(render::FrameData& frame, const engine::CameraPose& pose) const {
  const erebus::AegisTuning& k = erebus::kAegis;
  const erebus::Operative& me = world_->operative(local_);
  const erebus::AegisRun& run = me.aegis;
  if (run.stage != erebus::AegisStage::Hand || cutscene_.active() || !me.up()) return;
  const Shapes s{.frame = frame, .unit = viewModel_, .box = unitBox_};
  const f32 clock = static_cast<f32>(world_->missionSeconds());
  const glm::vec3 up(0.0f, 1.0f, 0.0f);
  const f32 t = run.t;

  ViewFrame v;
  v.eye = pose.position;
  v.f = pose.forward();
  v.r = glm::normalize(glm::cross(v.f, up));
  v.u = glm::cross(v.r, v.f);

  // The left arm: from below the view, up palm up; then turned, the back of
  // the hand to you (the screen showing); then down out of the way while
  // the menu opens.
  ArmPose rest{.wrist = v.at({-0.27f, -0.52f, 0.36f}), .elbow = v.at({-0.46f, -0.72f, 0.3f}),
               .along = v.dir({0.6f, 0.6f, 0.3f}), .back = v.dir({-0.2f, 0.1f, -1.0f}),
               .curl = {0.5f, 0.55f, 0.6f, 0.65f}, .thumbCurl = 0.5f};
  ArmPose palmUp{.wrist = v.at({-0.03f, -0.15f, 0.44f}), .elbow = v.at({-0.3f, -0.34f, 0.32f}),
                 .along = v.dir({0.35f, 0.12f, 0.62f}), .back = v.dir({0.0f, -1.0f, 0.55f}),
                 .curl = {0.14f, 0.14f, 0.2f, 0.26f}, .thumbCurl = 0.12f};
  ArmPose showing{.wrist = v.at({0.05f, -0.11f, 0.42f}), .elbow = v.at({-0.3f, -0.22f, 0.36f}),
                  .along = v.dir({0.9f, 0.3f, 0.1f}), .back = v.dir({-0.05f, 0.22f, -1.0f}),
                  .curl = {0.28f, 0.32f, 0.38f, 0.45f}, .thumbCurl = 0.3f};
  rest.back = orthoTo(rest.back, rest.along);
  palmUp.back = orthoTo(palmUp.back, palmUp.along);
  showing.back = orthoTo(showing.back, showing.along);
  ArmPose left;
  if (t < k.raiseSeconds) left = rest.lerp(palmUp, ease(t / std::max(1e-3f, k.raiseSeconds)));
  else if (t < k.turnEnd()) left = palmUp.lerp(showing, ease((t - k.raiseSeconds) / std::max(1e-3f, k.turnSeconds)));
  else left = showing;
  const f32 lower = ease((t - k.swipeUpEnd()) / std::max(1e-3f, k.projectSeconds * 0.9f));
  ArmPose leftDrawn = left;
  if (lower > 0.0f) {
    leftDrawn = showing.lerp(rest, lower);
    leftDrawn.wrist += v.u * (-0.35f * lower);
    leftDrawn.elbow += v.u * (-0.35f * lower);
  }

  // The screen on the back of the left gauntlet: on the forearm just behind
  // the cuff, facing out of its back; its right toward the view's right.
  const glm::vec3 fore = glm::normalize(left.elbow - left.wrist);
  Panel glove;
  glove.n = orthoTo(left.back, fore);
  glove.x = glm::dot(fore, v.r) >= 0.0f ? fore : -fore;
  glove.y = glm::normalize(glm::cross(glove.n, glove.x));
  if (glm::dot(glove.y, v.u) < 0.0f) glove.y = -glove.y;
  glove.c = left.wrist + fore * 0.085f + glove.n * 0.047f;
  glove.w = 0.085f;
  glove.h = 0.058f;
  const f32 screenOn = std::clamp((t - k.raiseSeconds - k.turnSeconds * 0.5f) / 0.1f, 0.0f, 1.0f);

  // Where the menu is: on the glove; lifting off it with the fingertip;
  // then out in the air in front of you, square to the eye.
  Panel air;
  air.c = v.at({0.0f, -0.015f, 0.6f});
  air.x = v.r;
  air.y = v.u;
  air.n = -v.f;
  air.w = 0.34f;
  air.h = 0.21f;
  const f32 lift = ease((t - k.turnEnd() - k.swipeUpSeconds * 0.35f) / std::max(1e-3f, k.swipeUpSeconds * 0.65f));
  Panel lifted = glove;
  lifted.c = glove.c + glove.n * 0.03f + glove.y * 0.09f;  // up off the glove, where the swipe ends
  const f32 opening = ease((t - k.swipeUpEnd()) / std::max(1e-3f, k.projectSeconds));
  Panel menu = glove;
  if (t >= k.turnEnd()) {
    menu.c = glm::mix(glove.c + glove.n * 0.004f, lifted.c, lift);
    if (opening > 0.0f) {
      menu.c = glm::mix(lifted.c, air.c, opening);
      menu.x = blendDir(glove.x, air.x, opening);
      menu.n = orthoTo(blendDir(glove.n, air.n, opening), menu.x);
      menu.y = glm::normalize(glm::cross(menu.n, menu.x));
      if (glm::dot(menu.y, v.u) < 0.0f) menu.y = -menu.y;
      menu.w = std::lerp(glove.w, air.w, opening);
      menu.h = std::lerp(glove.h, air.h, opening);
    }
  }

  // The page showing: each swipe drags the next one across.
  f32 pageShown = 0.0f;
  i32 swipe = -1;   // the swipe under way
  f32 inSwipe = 0.0f;  // 0..1 through it
  if (t >= k.projectEnd()) {
    const f32 into = (t - k.projectEnd()) / std::max(1e-3f, k.swipeSeconds);
    swipe = std::min(k.swipes, static_cast<i32>(into));
    inSwipe = into - static_cast<f32>(swipe);
    if (swipe >= k.swipes) {
      pageShown = static_cast<f32>(erebus::aegisPageAfter(k.swipes));
    } else {
      const f32 drag = ease((inSwipe - 0.15f) / 0.6f);
      pageShown = std::lerp(static_cast<f32>(erebus::aegisPageAfter(swipe)),
                            static_cast<f32>(erebus::aegisPageAfter(swipe + 1)), drag);
    }
  }
  const f32 tapAt = k.swipesEnd() + k.tapSeconds * 0.45f;  // the finger lands on the shield
  const f32 tapped = t >= tapAt ? std::clamp(1.0f - (t - tapAt) / (k.tapSeconds * 0.9f), 0.35f, 1.0f) : 0.0f;

  // The right hand: in from the lower right to swipe the screen up off the
  // glove; then to the menu, dragging each page across with the forefinger;
  // then the tap on the shield.
  ArmPose rightRest{.wrist = v.at({0.3f, -0.55f, 0.34f}), .elbow = v.at({0.45f, -0.82f, 0.22f}),
                    .along = v.dir({-0.45f, 0.7f, 0.4f}), .back = v.dir({0.4f, 0.1f, -0.9f}),
                    .curl = {0.0f, 0.85f, 0.9f, 0.95f}, .thumbCurl = 0.8f};
  rightRest.back = orthoTo(rightRest.back, rightRest.along);
  ArmPose right = rightRest;
  bool drawRight = false;
  if (t >= k.raiseSeconds + k.turnSeconds * 0.4f && t < k.turnEnd() + k.swipeUpSeconds) {
    // Onto the glove's screen low down, then up it and off it.
    const glm::vec3 toward = glm::normalize(-glove.n * 0.6f + v.dir({-0.55f, 0.35f, 0.5f}));
    const glm::vec3 low = glove.at(0.0f, -0.02f, 0.002f), high = lifted.c;
    glm::vec3 tip;
    if (t < k.turnEnd()) {
      const f32 in = ease((t - k.raiseSeconds - k.turnSeconds * 0.4f) / std::max(1e-3f, k.turnSeconds * 0.6f));
      tip = glm::mix(low + glove.n * 0.05f + v.dir({0.12f, -0.1f, 0.0f}), low + glove.n * 0.01f, in);
    } else {
      const f32 s1 = (t - k.turnEnd()) / std::max(1e-3f, k.swipeUpSeconds);
      tip = s1 < 0.3f ? glm::mix(low + glove.n * 0.01f, low, s1 / 0.3f) : glm::mix(low, high, ease((s1 - 0.3f) / 0.7f));
    }
    right = pointing(v, tip, toward);
    if (t < k.turnEnd()) {
      right = rightRest.lerp(right, ease((t - k.raiseSeconds - k.turnSeconds * 0.4f) / std::max(1e-3f, k.turnSeconds * 0.6f)));
    }
    drawRight = true;
  } else if (t >= k.turnEnd() + k.swipeUpSeconds) {
    const glm::vec3 toward = glm::normalize(v.f * 0.85f + v.r * -0.3f + v.u * 0.15f);
    glm::vec3 tip;
    const f32 hover = 0.035f;
    if (t < k.projectEnd()) {
      // Away from the glove to the right edge of the opening menu.
      tip = glm::mix(lifted.c, menu.at(menu.w * 0.36f, 0.0f, hover), opening);
    } else if (swipe < k.swipes) {
      // A swipe: press at one side, drag to the other, lift. Left drags the
      // finger right to left (the next page comes in from the right).
      const bool leftward = erebus::aegisPageAfter(swipe + 1) > erebus::aegisPageAfter(swipe);
      const f32 from = (leftward ? 1.0f : -1.0f) * menu.w * 0.36f;
      const f32 drag = ease((inSwipe - 0.15f) / 0.6f);
      const f32 touch = std::clamp(std::min((inSwipe - 0.05f) / 0.12f, (0.9f - inSwipe) / 0.12f), 0.0f, 1.0f);
      tip = menu.at(std::lerp(from, -from, drag), -0.01f, hover * (1.0f - touch) + 0.002f);
      if (inSwipe > 0.75f) {
        // Back across to where the next swipe starts, lifted.
        const bool nextLeft = swipe + 1 < k.swipes &&
                              erebus::aegisPageAfter(swipe + 2) > erebus::aegisPageAfter(swipe + 1);
        const f32 next = swipe + 1 < k.swipes ? (nextLeft ? 1.0f : -1.0f) * menu.w * 0.36f : 0.0f;
        tip = glm::mix(tip, menu.at(next, -0.01f, hover), ease((inSwipe - 0.75f) / 0.25f));
      }
    } else {
      // The tap: onto the shield in the middle of the page, and back off.
      const f32 s1 = (t - k.swipesEnd()) / std::max(1e-3f, k.tapSeconds);
      const f32 press = s1 < 0.45f ? ease(s1 / 0.45f) : 1.0f - ease((s1 - 0.45f) / 0.55f) * 0.8f;
      tip = menu.at(0.0f, -0.06f * menu.h, hover * (1.0f - press) + 0.002f);
    }
    right = pointing(v, tip, toward);
    drawRight = true;
  }

  // Draw: the left arm, the menu, the right arm.
  if (lower < 0.98f) drawArm(s, leftDrawn, false, v.dir({-0.25f, -0.85f, -0.45f}));
  if (t >= k.raiseSeconds + k.turnSeconds * 0.5f) {
    // While the menu is still on the glove, it rides the arm as it settles.
    if (t < k.turnEnd() && screenOn > 0.0f) {
      Panel p = glove;
      drawPanel(s, p, 0.0f, clock, 0.0f, 0.0f, true);
    } else if (t >= k.turnEnd()) {
      if (lift < 0.05f && opening <= 0.0f) drawPanel(s, glove, 0.0f, clock, 0.0f, 0.0f, true);
      if (lift > 0.0f || opening > 0.0f) {
        // The glove's screen goes dark behind it; the light lifts away.
        if (opening <= 0.0f && lift >= 0.05f) {
          s.bar(glove.at(-glove.w * 0.5f, 0.0f, -0.0005f), glove.at(glove.w * 0.5f, 0.0f, -0.0005f), glove.n, glove.h,
                0.003f, glass());
        }
        // Opening, it flickers as it catches.
        const f32 flicker = opening > 0.0f && opening < 1.0f
                                ? (jitter(static_cast<u32>(clock * 45.0f), 11u) > -0.4f ? 1.0f : 0.55f)
                                : 1.0f;
        const f32 out = std::max(0.25f * lift, opening) * flicker;
        drawPanel(s, menu, pageShown, clock, tapped, out, false);
      }
    }
    // The menu lights the hands in front of it.
    frame.pointLights.push_back({.position = menu.at(0.0f, 0.0f, 0.06f), .colour = kAegisGlow,
                                 .intensity = (0.06f + 0.16f * opening + 0.7f * tapped) * screenOn, .range = 0.7f});
  }
  if (drawRight) drawArm(s, right, true, v.dir({0.25f, -0.85f, -0.45f}));
  // The light the gauntlet throws up to the menu as it lifts off and opens
  // out: a line from each corner of the screen to the same corner of it.
  if (t >= k.turnEnd() && lift > 0.0f && opening < 1.0f) {
    const f32 beam = lift * (1.0f - opening);
    for (int sx = -1; sx <= 1; sx += 2) {
      for (int sy = -1; sy <= 1; sy += 2) {
        const f32 fx = static_cast<f32>(sx) * 0.5f, fy = static_cast<f32>(sy) * 0.5f;
        holoBar(s, glove.at(fx * glove.w, fy * glove.h, 0.002f), menu.at(fx * menu.w, fy * menu.h), v.f,
                0.0018f * beam, 0.0018f * beam, 2.2f);
      }
    }
  }
  // The finger on the menu: its tip lit while it touches, a ring where it
  // lands, and a streak of light behind it as it drags the page.
  if (swipe >= 0 && swipe < k.swipes) {
    const bool leftward = erebus::aegisPageAfter(swipe + 1) > erebus::aegisPageAfter(swipe);
    const f32 from = (leftward ? 1.0f : -1.0f) * menu.w * 0.36f;
    const f32 drag = ease((inSwipe - 0.15f) / 0.6f);
    const f32 touch = std::clamp(std::min((inSwipe - 0.05f) / 0.12f, (0.9f - inSwipe) / 0.12f), 0.0f, 1.0f);
    if (touch > 0.0f) {
      line(s, menu, {from, -0.01f}, {std::lerp(from, -from, drag), -0.01f}, 0.004f * touch, 2.6f);
      const usize at = frame.meshes.size();
      s.ball(right.indexTip(true), 0.014f * touch, glowing(5.0f));
      asGlow(s, at);
    }
    const f32 age = (inSwipe - 0.1f) / 0.4f;
    if (age > 0.0f && age < 1.0f) {
      const usize at = frame.meshes.size();
      s.ring(menu.at(from, -0.01f, 0.002f), menu.n, 0.006f + 0.045f * age, 0.0025f * (1.0f - age), glowing(4.0f), 28);
      asGlow(s, at);
    }
  }
  // The tap: the fingertip lit, and two rings out from under it.
  if (tapped > 0.0f) {
    const f32 grow = 1.0f - tapped;
    const usize at = frame.meshes.size();
    s.ring(menu.at(0.0f, -0.06f * menu.h, 0.003f), menu.n, 0.02f + 0.09f * grow, 0.003f * tapped, glowing(5.0f), 36);
    s.ring(menu.at(0.0f, -0.06f * menu.h, 0.003f), menu.n, 0.01f + 0.16f * grow * grow, 0.002f * tapped,
           glowing(3.0f), 36);
    s.ball(right.indexTip(true), 0.016f * tapped, glowing(6.0f));
    asGlow(s, at);
  }
}

}  // namespace playground::app
