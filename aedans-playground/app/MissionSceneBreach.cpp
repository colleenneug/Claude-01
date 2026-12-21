// =============================================================================
//  MissionSceneBreach.cpp — SYSTEMS BREACH, as the Oracle sees it
//  (MissionScene.h). The world runs it (erebus::BreachRun, its numbers
//  erebus::kBreach); this draws it.
//
//  THE HAND: the view turns down and to the right as the right forearm comes
//  up across it, back of the hand to you. On the back of the gauntlet a
//  screen lights; the left forefinger keys a four-digit code on its keypad,
//  each digit appearing on the display above. The forearm turns, palm up,
//  and a disc rises out of the glove, spinning, its rim lit. The left hand
//  takes it and flicks it out where you look; the arms drop and the view is
//  back on where it went.
//
//  THE DISC flies, lit, trailing sparks. WHERE IT GOES OFF: a flash, a ring
//  out along the ground and two more round it the size of what it reaches,
//  lightning to every Cyber inside, and those Cybers crackling while they
//  stand stunned.
//
//  Everything is built from the unit box, cylinder, taper and sphere, lit by
//  real point lights, like PHASE STEP's arm (MissionScene.cpp).
// =============================================================================

#include "MissionScene.h"
#include "ErebusAudio.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <initializer_list>

#include <glm/ext/matrix_transform.hpp>
#include <glm/geometric.hpp>

namespace playground::app {
namespace {

namespace erebus = game::erebus;

const glm::vec3 kBreachGlow{0.36f, 0.82f, 1.0f};  // the Oracle's: an electric blue
constexpr f32 kCrackleEvery = 0.09f;             // seconds between a stunned Cyber's sparks
constexpr f32 kTwoPi = 6.2831853f;

f32 ease(f32 x) noexcept {
  x = std::clamp(x, 0.0f, 1.0f);
  return x * x * (3.0f - 2.0f * x);
}

// A small, repeatable noise in -1..1 (lightning that flickers, not crawls).
f32 jitter(u32 a, u32 b) noexcept {
  u32 h = a * 0x9E3779B1u ^ (b + 0x7F4A7C15u) * 0x85EBCA77u;
  h ^= h >> 15;
  h *= 0x2C1B3C6Du;
  h ^= h >> 12;
  return static_cast<f32>(h & 0xFFFFu) / 32767.5f - 1.0f;
}

glm::vec3 orthoTo(glm::vec3 v, glm::vec3 axis) {
  const glm::vec3 o = v - axis * glm::dot(v, axis);
  return glm::length(o) > 1e-5f ? glm::normalize(o) : glm::vec3(0.0f, 1.0f, 0.0f);
}

glm::vec3 blendDir(glm::vec3 a, glm::vec3 b, f32 t) {
  const glm::vec3 m = glm::mix(a, b, t);
  return glm::length(m) > 1e-5f ? glm::normalize(m) : b;
}

// The shapes everything here is made of (the same as PHASE STEP's arm).
struct Shapes {
  render::FrameData& frame;
  const ViewModelMeshes& unit;
  render::MeshHandle box;

  // A box from a to b: `wide` across, `deep` along `facing`.
  void bar(glm::vec3 a, glm::vec3 b, glm::vec3 facing, f32 wide, f32 deep, const render::Material& m) const {
    const glm::vec3 d = b - a;
    const f32 len = glm::length(d);
    if (len < 1e-5f) return;
    const glm::vec3 x = d / len;
    const glm::vec3 z = orthoTo(facing, x);
    const glm::vec3 y = glm::cross(z, x);
    glm::mat4 t(1.0f);
    t[0] = glm::vec4(x * len, 0.0f);
    t[1] = glm::vec4(y * wide, 0.0f);
    t[2] = glm::vec4(z * deep, 0.0f);
    t[3] = glm::vec4((a + b) * 0.5f, 1.0f);
    frame.meshes.push_back({.mesh = box, .material = m, .transform = t, .castsShadow = false});
  }
  // A round limb from a to b, `thick` across (tapered: narrowing toward b).
  void limb(glm::vec3 a, glm::vec3 b, f32 thick, const render::Material& m, bool tapered = false) const {
    const glm::vec3 d = b - a;
    const f32 len = glm::length(d);
    if (len < 1e-5f) return;
    const glm::vec3 y = d / len;
    const glm::vec3 any = std::abs(y.y) < 0.9f ? glm::vec3(0.0f, 1.0f, 0.0f) : glm::vec3(1.0f, 0.0f, 0.0f);
    const glm::vec3 x = glm::normalize(glm::cross(any, y));
    const glm::vec3 z = glm::cross(x, y);
    glm::mat4 t(1.0f);
    t[0] = glm::vec4(x * thick, 0.0f);
    t[1] = glm::vec4(y * len, 0.0f);
    t[2] = glm::vec4(z * thick, 0.0f);
    t[3] = glm::vec4((a + b) * 0.5f, 1.0f);
    frame.meshes.push_back({.mesh = tapered ? unit.taper : unit.cylinder, .material = m, .transform = t,
                            .castsShadow = false});
  }
  void ball(glm::vec3 at, f32 diameter, const render::Material& m) const {
    frame.meshes.push_back({.mesh = unit.sphere, .material = m,
                            .transform = glm::scale(glm::translate(glm::mat4(1.0f), at), glm::vec3(diameter)),
                            .castsShadow = false});
  }
  // A ring of bars round `centre` in the plane across `normal`.
  void ring(glm::vec3 centre, glm::vec3 normal, f32 radius, f32 wide, const render::Material& m,
            int segments = 40) const {
    const glm::vec3 a = orthoTo(std::abs(normal.y) < 0.9f ? glm::vec3(0.0f, 1.0f, 0.0f) : glm::vec3(1.0f, 0.0f, 0.0f),
                                normal);
    const glm::vec3 b = glm::cross(normal, a);
    for (int k = 0; k < segments; ++k) {
      const f32 a0 = kTwoPi * static_cast<f32>(k) / static_cast<f32>(segments);
      const f32 a1 = kTwoPi * static_cast<f32>(k + 1) / static_cast<f32>(segments);
      bar(centre + (a * std::cos(a0) + b * std::sin(a0)) * radius,
          centre + (a * std::cos(a1) + b * std::sin(a1)) * radius, normal, wide, wide * 0.4f, m);
    }
  }
};

render::Material glowing(f32 strength, glm::vec3 tint = kBreachGlow) {
  render::Material m{.type = render::MaterialType::Emissive, .baseColourFactor = glm::vec4(tint, 1.0f)};
  m.emissiveFactor = tint * strength;
  return m;
}

const render::Material& leather() {
  static const render::Material m{.type = render::MaterialType::Textured,
                                  .baseColourFactor = glm::vec4(0.035f, 0.033f, 0.04f, 1.0f),
                                  .metallicFactor = 0.0f,
                                  .roughnessFactor = 0.62f};
  return m;
}
const render::Material& plate() {
  static const render::Material m = [] {
    render::Material p{.type = render::MaterialType::Armour,
                       .baseColourFactor = glm::vec4(0.17f, 0.18f, 0.2f, 1.0f),
                       .metallicFactor = 0.85f,
                       .roughnessFactor = 0.32f};
    p.wear = 0.45f;
    return p;
  }();
  return m;
}
const render::Material& cloth() {
  static const render::Material m{.type = render::MaterialType::Textured,
                                  .baseColourFactor = glm::vec4(0.05f, 0.05f, 0.06f, 1.0f),
                                  .metallicFactor = 0.0f,
                                  .roughnessFactor = 0.9f};
  return m;
}
const render::Material& glass() {
  static const render::Material m{.type = render::MaterialType::Textured,
                                  .baseColourFactor = glm::vec4(0.012f, 0.018f, 0.024f, 1.0f),
                                  .metallicFactor = 0.3f,
                                  .roughnessFactor = 0.08f};
  return m;
}

// The camera's frame: a point given as metres right, up and forward of the eye.
struct ViewFrame {
  glm::vec3 eye, r, u, f;
  [[nodiscard]] glm::vec3 at(glm::vec3 p) const noexcept { return eye + r * p.x + u * p.y + f * p.z; }
  [[nodiscard]] glm::vec3 dir(glm::vec3 d) const noexcept { return glm::normalize(r * d.x + u * d.y + f * d.z); }
};

// One arm, posed: where the wrist and elbow are, the way the fingers point
// from the wrist, the way the back of the hand faces, and how far each
// finger (index .. little) and the thumb is curled (0 straight .. 1 a fist).
struct ArmPose {
  glm::vec3 wrist{0.0f}, elbow{0.0f};
  glm::vec3 along{1.0f, 0.0f, 0.0f}, back{0.0f, 1.0f, 0.0f};
  std::array<f32, 4> curl{};
  f32 thumbCurl = 0.0f;
  [[nodiscard]] ArmPose lerp(const ArmPose& to, f32 t) const {
    ArmPose p;
    p.wrist = glm::mix(wrist, to.wrist, t);
    p.elbow = glm::mix(elbow, to.elbow, t);
    p.along = blendDir(along, to.along, t);
    p.back = orthoTo(blendDir(back, to.back, t), p.along);
    for (usize k = 0; k < 4; ++k) p.curl[k] = std::lerp(curl[k], to.curl[k], t);
    p.thumbCurl = std::lerp(thumbCurl, to.thumbCurl, t);
    return p;
  }
  // Toward the little finger: across the hand.
  [[nodiscard]] glm::vec3 toLittle(bool right) const {
    return glm::normalize(glm::cross(along, back)) * (right ? 1.0f : -1.0f);
  }
  [[nodiscard]] glm::vec3 knuckles() const { return wrist + along * 0.085f; }
  // Where the forefinger's tip is.
  [[nodiscard]] glm::vec3 indexTip(bool right) const;
  // The middle of the palm, just off it.
  [[nodiscard]] glm::vec3 palm() const { return wrist + along * 0.05f - back * 0.024f; }
};

constexpr std::array<f32, 4> kFingerAcross{-0.032f, -0.011f, 0.011f, 0.03f};  // from the knuckles' middle
constexpr std::array<f32, 4> kFingerBack{0.004f, 0.009f, 0.005f, -0.004f};    // how far along each starts
constexpr std::array<std::array<f32, 3>, 4> kPhalanx{{{0.044f, 0.027f, 0.021f},
                                                      {0.049f, 0.031f, 0.023f},
                                                      {0.046f, 0.029f, 0.021f},
                                                      {0.036f, 0.022f, 0.018f}}};
constexpr std::array<f32, 3> kBend{1.3f, 1.6f, 1.0f};  // radians each joint folds at a full curl

glm::vec3 fingerJoint(const ArmPose& p, bool right, usize finger, usize joints) {
  glm::vec3 at = p.knuckles() + p.toLittle(right) * kFingerAcross[finger] + p.along * kFingerBack[finger];
  f32 angle = 0.0f;
  for (usize j = 0; j < joints; ++j) {
    angle += kBend[j] * p.curl[finger];
    at += (p.along * std::cos(angle) - p.back * std::sin(angle)) * kPhalanx[finger][j];
  }
  return at;
}

glm::vec3 ArmPose::indexTip(bool right) const { return fingerJoint(*this, right, 0, 3); }

// The hand and the arm behind it.
void drawArm(const Shapes& s, const ArmPose& p, bool right, glm::vec3 shoulderDir) {
  const glm::vec3 across = p.toLittle(right);
  const glm::vec3 k = p.knuckles();
  // The palm and the back of the hand, a plate over the back and one over
  // the knuckles.
  s.bar(p.wrist, k, p.back, 0.082f, 0.034f, leather());
  s.bar(p.wrist + p.along * 0.012f + p.back * 0.018f, k - p.along * 0.008f + p.back * 0.018f, p.back, 0.07f, 0.008f,
        plate());
  s.bar(k - p.along * 0.006f + p.back * 0.014f, k + p.along * 0.012f + p.back * 0.012f, p.back, 0.078f, 0.01f,
        plate());
  // The fingers, three joints each.
  for (usize f = 0; f < 4; ++f) {
    glm::vec3 a = fingerJoint(p, right, f, 0);
    s.ball(a, 0.024f, leather());
    for (usize j = 0; j < 3; ++j) {
      const glm::vec3 b = fingerJoint(p, right, f, j + 1);
      const f32 thick = (f == 3 ? 0.018f : 0.021f) - 0.0015f * static_cast<f32>(j);
      s.limb(a, b, thick, leather(), j == 2);
      if (j < 2) s.ball(b, thick + 0.002f, leather());
      a = b;
    }
  }
  // The thumb, from the heel of the hand toward the forefinger.
  const glm::vec3 thumbBase = p.wrist + p.along * 0.022f - across * 0.036f - p.back * 0.008f;
  const glm::vec3 open = glm::normalize(p.along * 0.65f - across * 0.6f - p.back * 0.25f);
  const glm::vec3 shut = glm::normalize(p.along * 0.55f + across * 0.45f - p.back * 0.7f);
  const glm::vec3 td = blendDir(open, shut, p.thumbCurl);
  const glm::vec3 thumbMid = thumbBase + td * 0.042f;
  const glm::vec3 thumbTip = thumbMid + blendDir(td, shut, 0.4f + 0.6f * p.thumbCurl) * 0.033f;
  s.limb(thumbBase, thumbMid, 0.025f, leather());
  s.limb(thumbMid, thumbTip, 0.021f, leather(), true);
  s.ball(thumbMid, 0.025f, leather());
  // The forearm: a cuff, the plated vambrace over cloth with a lit seam
  // down its back, the elbow, and the upper arm off the edge of the view.
  const glm::vec3 fore = p.elbow - p.wrist;
  const glm::vec3 armBack = orthoTo(p.back, glm::normalize(fore));
  s.limb(p.wrist - fore * 0.02f, p.wrist + fore * 0.12f, 0.08f, plate());
  s.limb(p.wrist, p.elbow, 0.074f, cloth());
  s.limb(p.wrist + fore * 0.14f, p.wrist + fore * 0.86f, 0.088f, plate(), true);
  s.bar(p.wrist + fore * 0.55f + armBack * 0.044f, p.wrist + fore * 0.84f + armBack * 0.04f, armBack, 0.006f, 0.004f,
        glowing(2.2f));
  s.ball(p.elbow, 0.095f, plate());
  const glm::vec3 shoulder = p.elbow + shoulderDir * 0.5f;
  s.limb(p.elbow, shoulder, 0.1f, cloth());
  s.limb(p.elbow + (shoulder - p.elbow) * 0.1f, p.elbow + (shoulder - p.elbow) * 0.7f, 0.108f, plate());
}

// A seven-segment digit, `h` tall, centred on `c`, in the plane of `x`
// (right) and `y` (up), lifted along `n`.
void drawDigit(const Shapes& s, int digit, glm::vec3 c, glm::vec3 x, glm::vec3 y, glm::vec3 n, f32 h,
               const render::Material& lit) {
  //  a: top, b: top right, c: bottom right, d: bottom, e: bottom left, f: top left, g: middle
  static constexpr std::array<u8, 10> kSegments{0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};
  const f32 w = h * 0.55f, t = h * 0.11f;
  const u8 on = kSegments[static_cast<usize>(std::clamp(digit, 0, 9))];
  auto seg = [&](glm::vec2 a, glm::vec2 b) {
    s.bar(c + x * a.x + y * a.y, c + x * b.x + y * b.y, n, t, 0.0008f, lit);
  };
  const f32 hw = w * 0.5f, hh = h * 0.5f, g = t * 0.6f;
  if (on & 0x01) seg({-hw + g, hh}, {hw - g, hh});
  if (on & 0x02) seg({hw, hh - g}, {hw, g});
  if (on & 0x04) seg({hw, -g}, {hw, -hh + g});
  if (on & 0x08) seg({-hw + g, -hh}, {hw - g, -hh});
  if (on & 0x10) seg({-hw, -g}, {-hw, -hh + g});
  if (on & 0x20) seg({-hw, hh - g}, {-hw, g});
  if (on & 0x40) seg({-hw + g, 0.0f}, {hw - g, 0.0f});
}

// The disc: a dark metal puck, its rim lit, a hot core, three notches that
// turn with it.
void drawDisc(const Shapes& s, glm::vec3 centre, glm::vec3 normal, f32 spin, f32 scale, f32 heat) {
  const f32 dia = 0.075f * scale, thick = 0.016f * scale;
  s.limb(centre - normal * (thick * 0.5f), centre + normal * (thick * 0.5f), dia, plate());
  s.limb(centre + normal * (thick * 0.5f), centre + normal * (thick * 0.62f), dia * 0.62f, glass());
  s.ring(centre, normal, dia * 0.5f, 0.004f * scale, glowing(3.0f * heat), 24);
  s.ball(centre + normal * (thick * 0.55f), dia * 0.16f, glowing(5.0f * heat));
  const glm::vec3 a = orthoTo(std::abs(normal.y) < 0.9f ? glm::vec3(0.0f, 1.0f, 0.0f) : glm::vec3(1.0f, 0.0f, 0.0f),
                              normal);
  const glm::vec3 b = glm::cross(normal, a);
  for (int k = 0; k < 3; ++k) {
    const f32 ang = spin + kTwoPi * static_cast<f32>(k) / 3.0f;
    const glm::vec3 out = a * std::cos(ang) + b * std::sin(ang);
    s.bar(centre + normal * (thick * 0.6f) + out * dia * 0.17f, centre + normal * (thick * 0.6f) + out * dia * 0.4f,
          normal, 0.004f * scale, 0.002f, glowing(2.5f * heat));
  }
}

// A jagged bolt from a to b: `pieces` bends, each pushed off the straight
// line by up to `wander`, re-rolled `seed` by `seed` (a flicker).
void drawBolt(const Shapes& s, glm::vec3 a, glm::vec3 b, u32 seed, f32 wander, f32 strength, glm::vec3 facing,
              int pieces = 7) {
  const glm::vec3 d = b - a;
  const glm::vec3 side1 = orthoTo(glm::vec3(0.0f, 1.0f, 0.0f), glm::normalize(d));
  const glm::vec3 side2 = glm::cross(glm::normalize(d), side1);
  glm::vec3 prev = a;
  for (int k = 1; k <= pieces; ++k) {
    const f32 t = static_cast<f32>(k) / static_cast<f32>(pieces);
    glm::vec3 next = a + d * t;
    if (k < pieces) {
      const f32 env = std::sin(t * 3.14159265f);
      next += (side1 * jitter(seed, static_cast<u32>(k) * 2u) + side2 * jitter(seed, static_cast<u32>(k) * 2u + 1u)) *
              (wander * env);
    }
    // Fading thins it rather than dims it (a dim emissive surface is a dark one).
    s.bar(prev, next, facing, 0.03f * strength, 0.004f, glowing(0.8f));   // the glow round it
    s.bar(prev, next, facing, 0.008f * strength, 0.008f, glowing(6.0f));  // the white-hot line
    prev = next;
  }
}

}  // namespace

// ---------------------------------------------------------------- the view

// How far the view is turned to the right hand while SYSTEMS BREACH is in
// it: (right, down) degrees. In as the arm comes up, held through the code
// and the disc, back out through the grab and the flick, so at the throw
// you are looking where it goes.
glm::vec2 MissionScene::breachViewDegrees() const {
  const erebus::BreachRun& run = world_->operative(local_).breach;
  if (run.stage != erebus::BreachStage::Hand) return glm::vec2(0.0f);
  const erebus::BreachTuning& k = erebus::kBreach;
  f32 w = 0.0f;
  if (run.t < k.raiseSeconds) w = ease(run.t / std::max(1e-3f, k.raiseSeconds));
  else if (run.t < k.popEnd()) w = 1.0f;
  else w = 1.0f - ease((run.t - k.popEnd()) / std::max(1e-3f, k.grabSeconds + k.flickSeconds));
  return glm::vec2(k.viewRightDegrees, k.viewDownDegrees) * w;
}

void MissionScene::makeBreachEmitters() {
  // Blue-white sparks, fast and short: the burst, a stunned Cyber's crackle.
  breachSparks_ = particles_.addEmitter({.maxParticles = 900, .lifetime = 0.35f, .lifetimeJitter = 0.6f,
                                         .velocity = {0.0f, 0.6f, 0.0f}, .spreadSpeed = 9.0f,
                                         .acceleration = {0.0f, -5.0f, 0.0f}, .drag = 2.2f,
                                         .startSize = 0.018f, .endSize = 0.004f,
                                         .startColour = {3.0f, 7.0f, 10.0f, 0.0f},
                                         .endColour = {0.5f, 1.6f, 3.0f, 0.0f}, .fadeOut = 0.5f, .stretch = 0.035f});
  // The disc's trail: small motes that hang a moment where it passed.
  breachTrail_ = particles_.addEmitter({.spawnExtent = {0.03f, 0.03f, 0.03f}, .maxParticles = 600, .lifetime = 0.45f,
                                        .lifetimeJitter = 0.3f, .spreadSpeed = 0.4f, .drag = 3.0f,
                                        .startSize = 0.03f, .endSize = 0.006f,
                                        .startColour = {1.4f, 3.4f, 5.0f, 0.0f},
                                        .endColour = {0.2f, 0.6f, 1.2f, 0.0f}, .fadeOut = 0.7f});
}

// ------------------------------------------------------------ each step

// What SYSTEMS BREACH sounds like and throws off, from the world's runs:
// the keys and the disc for our own, the disc's trail and the burst for
// anyone's, and the crackle on what it stunned.
void MissionScene::updateBreach(f32 dt) {
  const erebus::BreachTuning& k = erebus::kBreach;
  const usize players = world_->operatives().size();
  breachWas_.resize(players, erebus::BreachStage::None);
  for (usize i = 0; i < players; ++i) {
    const erebus::Operative& op = world_->operative(i);
    const erebus::BreachRun& run = op.breach;
    const erebus::BreachStage was = breachWas_[i];
    breachWas_[i] = run.stage;
    if (i == local_) {
      if (run.stage == erebus::BreachStage::Hand) {
        // A beep for each key as the finger lands on it, higher for higher digits.
        i32 landed = 0;
        for (i32 key = 0; key < k.keys; ++key) {
          if (run.t >= k.raiseSeconds + (static_cast<f32>(key) + 0.55f) * k.keySeconds) landed = key + 1;
        }
        if (was != erebus::BreachStage::Hand) breachKeysHeard_ = 0;
        for (; breachKeysHeard_ < landed; ++breachKeysHeard_) {
          const i32 digit = breachDigit(breachKeysHeard_);
          sfx(erebus::Sfx::UiMove, 0.55f, 1.15f + 0.05f * static_cast<f32>(digit));
        }
        // The code accepted, and the disc comes out.
        if (!breachPopHeard_ && run.t >= k.turnEnd()) {
          breachPopHeard_ = true;
          sfx(erebus::Sfx::UiSelect, 0.7f, 1.3f);
        }
      } else {
        breachPopHeard_ = false;
      }
      if (run.stage == erebus::BreachStage::Flight && was == erebus::BreachStage::Hand) {
        breachLower_ = 1.0f;  // the flick: the arms go down
        sfx(erebus::Sfx::WeaponSwap, 0.7f, 1.5f);
      }
    }
    if (run.stage == erebus::BreachStage::Flight) {
      particles_.burst(breachTrail_, 3, run.disc);
      if (i != local_ && was == erebus::BreachStage::Hand) sfxAt(erebus::Sfx::WeaponSwap, run.disc, 0.5f, 1.5f);
    }
    if (run.stage == erebus::BreachStage::Burst && was != erebus::BreachStage::Burst) {
      sfxAt(erebus::Sfx::AbilityBreach, run.disc, 1.0f, 0.9f);
      particles_.burst(breachSparks_, 160, run.disc);
      breachZaps_.push_back({.at = run.disc, .life = k.stunSeconds});
    }
  }
  breachLower_ = std::max(0.0f, breachLower_ - dt / std::max(1e-3f, k.lowerSeconds));
  // What stands stunned crackles: sparks off it, a few at a time.
  for (BreachZap& z : breachZaps_) z.life -= dt;
  std::erase_if(breachZaps_, [](const BreachZap& z) { return z.life <= 0.0f; });
  breachCrackleT_ -= dt;
  if (breachCrackleT_ <= 0.0f && !breachZaps_.empty()) {
    breachCrackleT_ = kCrackleEvery;
    for (const erebus::Hostile& h : world_->hostiles()) {
      if (!h.blocksShots()) continue;
      for (const BreachZap& z : breachZaps_) {
        if (glm::length(h.bodyCentre() - z.at) > k.stunRadius) continue;
        particles_.burst(breachSparks_, 4, h.bodyCentre() + glm::vec3(0.0f, 0.2f, 0.0f));
        break;
      }
    }
  }
}

// The code the left finger keys: the same four digits every time, so it
// reads as a code and not as noise.
i32 MissionScene::breachDigit(i32 key) {
  static constexpr std::array<i32, 8> kCode{7, 3, 1, 9, 4, 0, 8, 2};
  return kCode[static_cast<usize>(key) % kCode.size()];
}

// ------------------------------------------------------------- the frame

void MissionScene::extractBreach(render::FrameData& frame, const engine::CameraPose& pose) const {
  const erebus::BreachTuning& k = erebus::kBreach;
  const Shapes s{.frame = frame, .unit = viewModel_, .box = unitBox_};
  const f32 clock = static_cast<f32>(world_->missionSeconds());
  const glm::vec3 up(0.0f, 1.0f, 0.0f);

  // Anyone's disc in flight, and anyone's burst.
  for (usize i = 0; i < world_->operatives().size(); ++i) {
    const erebus::BreachRun& run = world_->operative(i).breach;
    if (run.stage == erebus::BreachStage::Flight) {
      // It flies flat, spinning fast, tipped a little the way it goes.
      const glm::vec3 v = glm::length(run.discVel) > 1e-3f ? glm::normalize(run.discVel) : up;
      const glm::vec3 n = glm::normalize(up * 0.9f - v * 0.25f);
      drawDisc(s, run.disc, n, clock * 30.0f, 1.0f, 1.3f);
      frame.pointLights.push_back({.position = run.disc, .colour = kBreachGlow, .intensity = 1.4f, .range = 4.5f});
    } else if (run.stage == erebus::BreachStage::Burst) {
      const f32 a = std::clamp(run.t / std::max(1e-3f, k.burstSeconds), 0.0f, 1.0f);  // 0 .. 1
      const f32 left = 1.0f - a;
      const glm::vec3 c = run.disc;
      // The flash itself.
      if (a < 0.35f) s.ball(c, 0.5f * (1.0f - a / 0.35f) + 0.05f, glowing(10.0f * (1.0f - a / 0.35f)));
      // The wave: a ring out along the ground, two round it, out to the edge
      // of what it stuns.
      // (An emissive surface that has faded is a dark one, so the rings thin
      // to nothing rather than dim to black.)
      const f32 radius = k.stunRadius * std::sqrt(a);
      const f32 thin = std::clamp((left - 0.15f) / 0.5f, 0.0f, 1.0f);
      const glm::vec3 across = glm::normalize(frame.cameraPosition - c);
      if (thin > 0.0f) {
        s.ring(c, up, radius, 0.05f * thin, glowing(3.0f), 56);
        s.ring(c, up, radius * 0.92f, 0.02f * thin, glowing(6.0f), 56);
        // Round it: one ring facing the eye, one turned 60 degrees from it.
        const glm::vec3 facing = orthoTo(across, up);
        s.ring(c, facing, radius * 0.8f, 0.022f * thin, glowing(2.0f), 48);
        s.ring(c, glm::normalize(facing * 0.5f + glm::cross(facing, up) * 0.866f), radius * 0.8f, 0.022f * thin,
               glowing(2.0f), 48);
      }
      // Lightning to every Cyber it reached, flickering.
      if (a < 0.8f) {
        const u32 flicker = static_cast<u32>(clock * 28.0f);
        for (usize h = 0; h < world_->hostiles().size(); ++h) {
          const erebus::Hostile& foe = world_->hostiles()[h];
          if (!foe.blocksShots()) continue;
          const glm::vec3 to = foe.bodyCentre();
          if (glm::length(to - c) > k.stunRadius) continue;
          drawBolt(s, c, to, flicker * 131u + static_cast<u32>(h), 0.35f, std::sqrt(1.0f - a / 0.8f), across);
        }
      }
      frame.pointLights.push_back({.position = c + up * 0.4f, .colour = kBreachGlow,
                                   .intensity = 14.0f * left * left, .range = k.stunRadius * 2.2f});
    }
  }
  // What stands stunned: small arcs round its body, there and gone.
  if (!breachZaps_.empty()) {
    const u32 flicker = static_cast<u32>(clock * 17.0f);
    for (usize h = 0; h < world_->hostiles().size(); ++h) {
      const erebus::Hostile& foe = world_->hostiles()[h];
      if (!foe.blocksShots()) continue;
      const BreachZap* zap = nullptr;
      for (const BreachZap& z : breachZaps_) {
        if (glm::length(foe.bodyCentre() - z.at) <= k.stunRadius) zap = &z;
      }
      if (zap == nullptr || jitter(flicker, static_cast<u32>(h) * 7u) < -0.2f) continue;
      const glm::vec3 c = foe.bodyCentre();
      const f32 r = foe.type != nullptr ? foe.type->radius * foe.bossScale : 0.5f;
      const f32 strength = std::min(1.0f, zap->life);
      for (u32 n = 0; n < 2; ++n) {
        const u32 seed = flicker * 977u + static_cast<u32>(h) * 31u + n;
        const glm::vec3 a = c + glm::vec3(jitter(seed, 1), jitter(seed, 2) * 1.2f, jitter(seed, 3)) * r;
        const glm::vec3 b = c + glm::vec3(jitter(seed, 4), jitter(seed, 5) * 1.2f, jitter(seed, 6)) * r;
        drawBolt(s, a, b, seed, r * 0.25f, 0.7f * strength, glm::normalize(frame.cameraPosition - c), 4);
      }
      frame.pointLights.push_back({.position = c, .colour = kBreachGlow, .intensity = 0.6f * strength, .range = 2.5f});
    }
  }

  // Our own hands: only in first person, while the breach is in them or
  // they are going down after the flick.
  const erebus::Operative& me = world_->operative(local_);
  const erebus::BreachRun& run = me.breach;
  const bool inHand = run.stage == erebus::BreachStage::Hand;
  if ((!inHand && breachLower_ <= 0.0f) || cutscene_.active() || !me.up()) return;

  ViewFrame v;
  v.eye = pose.position;
  v.f = pose.forward();
  v.r = glm::normalize(glm::cross(v.f, up));
  v.u = glm::cross(v.r, v.f);
  const f32 t = inHand ? run.t : k.handSeconds();

  // The right arm: from below the view, up across it with the back of the
  // hand to you (the screen showing); then turned palm up.
  ArmPose rest{.wrist = v.at({0.25f, -0.5f, 0.36f}), .elbow = v.at({0.46f, -0.7f, 0.3f}),
               .along = v.dir({-0.6f, 0.6f, 0.3f}), .back = v.dir({0.2f, 0.1f, -1.0f}),
               .curl = {0.5f, 0.55f, 0.6f, 0.65f}, .thumbCurl = 0.5f};
  ArmPose showing{.wrist = v.at({-0.04f, -0.1f, 0.42f}), .elbow = v.at({0.3f, -0.21f, 0.36f}),
                  .along = v.dir({-0.9f, 0.3f, 0.1f}), .back = v.dir({0.05f, 0.22f, -1.0f}),
                  .curl = {0.28f, 0.32f, 0.38f, 0.45f}, .thumbCurl = 0.3f};
  ArmPose palmUp{.wrist = v.at({0.04f, -0.14f, 0.44f}), .elbow = v.at({0.3f, -0.34f, 0.32f}),
                 .along = v.dir({-0.35f, 0.12f, 0.62f}), .back = v.dir({0.0f, -1.0f, 0.55f}),
                 .curl = {0.16f, 0.16f, 0.22f, 0.28f}, .thumbCurl = 0.12f};
  rest.back = orthoTo(rest.back, rest.along);
  showing.back = orthoTo(showing.back, showing.along);
  palmUp.back = orthoTo(palmUp.back, palmUp.along);
  ArmPose right;
  if (t < k.raiseSeconds) right = rest.lerp(showing, ease(t / std::max(1e-3f, k.raiseSeconds)));
  else if (t < k.typeEnd()) right = showing;
  else right = showing.lerp(palmUp, ease((t - k.typeEnd()) / std::max(1e-3f, k.turnSeconds)));
  // After the flick, both arms drop out of the view.
  const glm::vec3 drop = inHand ? glm::vec3(0.0f) : v.u * (-0.5f * ease(1.0f - breachLower_));

  // The screen on the back of the gauntlet: on the forearm, just behind the
  // cuff, facing out of its back. Its right runs up the arm to the elbow.
  const glm::vec3 fore = glm::normalize(right.elbow - right.wrist);
  const glm::vec3 sn = orthoTo(right.back, fore);
  glm::vec3 sy = glm::normalize(glm::cross(sn, fore));
  if (glm::dot(sy, v.u) < 0.0f) sy = -sy;
  const glm::vec3 sx = fore;
  const glm::vec3 sc = right.wrist + fore * 0.085f + sn * 0.047f + drop;
  auto onScreen = [&](f32 x, f32 y, f32 lift = 0.0f) { return sc + sx * x + sy * y + sn * lift; };
  // Where key `digit` is on the keypad (1 2 3 / 4 5 6 / 7 8 9 / . 0 .).
  auto keyAt = [&](i32 digit, f32 lift) {
    const i32 row = digit == 0 ? 3 : (digit - 1) / 3;
    const i32 col = digit == 0 ? 1 : (digit - 1) % 3;
    return onScreen(-0.004f + 0.0125f * static_cast<f32>(col - 1), 0.004f - 0.0092f * static_cast<f32>(row), lift);
  };

  const bool screenLit = t >= k.raiseSeconds * 0.6f && t < k.popEnd();
  const f32 screenOn = inHand ? std::clamp((t - k.raiseSeconds * 0.6f) / 0.12f, 0.0f, 1.0f) : 0.0f;
  i32 typed = 0;
  for (i32 key = 0; key < k.keys; ++key) {
    if (t >= k.raiseSeconds + (static_cast<f32>(key) + 0.55f) * k.keySeconds) typed = key + 1;
  }
  const bool accepted = t >= k.typeEnd();

  // The left arm: up from the lower left with the forefinger out, keying the
  // code; down out of the way while the hand turns; then over to take the
  // disc from the palm and flick it out.
  ArmPose leftRest{.wrist = v.at({-0.3f, -0.55f, 0.34f}), .elbow = v.at({-0.45f, -0.82f, 0.22f}),
                   .along = v.dir({0.45f, 0.7f, 0.4f}), .back = v.dir({-0.4f, 0.1f, -0.9f}),
                   .curl = {0.0f, 0.85f, 0.9f, 0.95f}, .thumbCurl = 0.8f};
  leftRest.back = orthoTo(leftRest.back, leftRest.along);
  // The pointing hand, its fingertip on `tip`.
  auto pointingAt = [&](glm::vec3 tip) {
    ArmPose p = leftRest;
    p.along = glm::normalize(sn * -0.55f + v.dir({0.62f, 0.32f, 0.55f}));
    p.back = orthoTo(v.dir({-0.25f, 0.9f, -0.3f}), p.along);
    p.wrist = v.eye;  // placed below, from where the tip falls
    p.wrist = tip - (p.indexTip(false) - p.wrist);
    p.elbow = p.wrist - p.along * 0.2f + v.dir({-0.55f, -0.75f, -0.25f}) * 0.2f;
    return p;
  };
  // The fingertip's path over the keys: a hover above each, a press on it.
  glm::vec3 tip = keyAt(breachDigit(0), 0.03f);
  if (t >= k.raiseSeconds && t < k.typeEnd()) {
    const f32 into = (t - k.raiseSeconds) / std::max(1e-3f, k.keySeconds);
    const i32 key = std::min(k.keys - 1, static_cast<i32>(into));
    const f32 sIn = into - static_cast<f32>(key);
    const glm::vec3 from = key == 0 ? keyAt(breachDigit(0), 0.0f) : keyAt(breachDigit(key - 1), 0.0f);
    const glm::vec3 to = keyAt(breachDigit(key), 0.0f);
    const f32 press = std::max(0.0f, 1.0f - std::abs(sIn - 0.55f) / 0.2f);
    tip = glm::mix(from, to, ease(sIn / 0.45f)) + sn * (0.018f * (1.0f - press) + 0.004f);
  }
  ArmPose left = leftRest;
  bool drawLeft = true;
  glm::vec3 discAt{0.0f};
  glm::vec3 discN = -right.back;
  f32 discScale = 0.0f;
  if (t < k.raiseSeconds) {
    left = leftRest.lerp(pointingAt(keyAt(breachDigit(0), 0.03f)), ease((t - k.raiseSeconds * 0.4f) /
                                                                          std::max(1e-3f, k.raiseSeconds * 0.6f)));
  } else if (t < k.typeEnd()) {
    left = pointingAt(tip);
  } else if (t < k.popEnd()) {
    // Back down while the right hand turns and the disc comes out.
    const f32 away = ease((t - k.typeEnd()) / std::max(1e-3f, k.turnSeconds * 0.8f));
    left = pointingAt(keyAt(breachDigit(k.keys - 1), 0.02f)).lerp(leftRest, away);
    drawLeft = away < 0.98f;
  }
  // The disc: up out of the palm as the hand comes round, hovering and
  // spinning over it until the left hand takes it.
  const glm::vec3 palmN = -right.back;
  const glm::vec3 hover = right.palm() + palmN * 0.05f;
  if (t >= k.turnEnd() - k.turnSeconds * 0.3f) {
    const f32 pop = ease((t - (k.turnEnd() - k.turnSeconds * 0.3f)) / std::max(1e-3f, k.popSeconds));
    discAt = right.palm() + palmN * (0.008f + 0.042f * pop);
    discN = palmN;
    discScale = 0.35f + 0.65f * pop;
  }
  if (t >= k.popEnd()) {
    // The left hand comes over the disc, fingers closing on its rim...
    ArmPose grip = leftRest;
    grip.along = v.dir({0.55f, 0.05f, 0.8f});
    grip.back = orthoTo(v.dir({-0.15f, 1.0f, -0.2f}), grip.along);
    grip.curl = {0.55f, 0.6f, 0.62f, 0.66f};
    grip.thumbCurl = 0.7f;
    grip.wrist = hover - grip.along * 0.075f + grip.back * 0.012f + grip.toLittle(false) * 0.01f;
    grip.elbow = grip.wrist + v.dir({-0.7f, -0.65f, -0.2f}) * 0.28f;  // side on, not end on to the eye
    ArmPose reach = grip;
    reach.curl = {0.1f, 0.12f, 0.15f, 0.2f};
    reach.thumbCurl = 0.1f;
    reach.wrist = grip.wrist + v.dir({-0.25f, -0.35f, -0.1f}) * 0.18f;
    reach.elbow = grip.elbow + v.dir({-0.25f, -0.35f, -0.1f}) * 0.15f;
    // ...then snaps forward, out toward the middle of the view, and lets go.
    ArmPose flick = grip;
    flick.along = v.dir({0.15f, 0.25f, 1.0f});
    flick.back = orthoTo(v.dir({-0.1f, 1.0f, -0.25f}), flick.along);
    flick.curl = {0.05f, 0.08f, 0.1f, 0.15f};
    flick.thumbCurl = 0.05f;
    const glm::vec3 release = v.at({0.1f, -0.08f, 0.55f});
    flick.wrist = release - flick.along * 0.075f + flick.back * 0.012f;
    flick.elbow = flick.wrist + v.dir({-0.6f, -0.75f, -0.25f}) * 0.28f;
    if (t < k.grabEnd()) {
      left = reach.lerp(grip, ease((t - k.popEnd()) / std::max(1e-3f, k.grabSeconds)));
      discAt = hover;
    } else {
      const f32 snap = std::clamp((t - k.grabEnd()) / std::max(1e-3f, k.flickSeconds), 0.0f, 1.0f);
      left = grip.lerp(flick, snap * snap);  // accelerating: a flick, not a push
      discAt = glm::mix(hover, release, snap * snap);
      discN = blendDir(palmN, v.dir({0.0f, 1.0f, -0.15f}), snap);
    }
    discScale = 1.0f;
    if (!inHand) discScale = 0.0f;  // thrown: the world's disc is the one now
  }

  // Draw: the right arm (lowered after the flick), the screen, the left arm,
  // the disc in the hands.
  ArmPose rightDrawn = right;
  rightDrawn.wrist += drop;
  rightDrawn.elbow += drop;
  drawArm(s, rightDrawn, true, v.dir({0.25f, -0.85f, -0.45f}));
  if (screenLit || (inHand && t < k.popEnd())) {
    // Dark glass in a plated bezel, a lit frame, the display and the keypad.
    s.bar(onScreen(-0.047f, 0.0f, -0.002f), onScreen(0.047f, 0.0f, -0.002f), sn, 0.07f, 0.006f, plate());
    s.bar(onScreen(-0.043f, 0.0f), onScreen(0.043f, 0.0f), sn, 0.062f, 0.003f, glass());
    const f32 frameGlow = (accepted ? 3.2f : 1.6f) * screenOn;
    const glm::vec3 lit = accepted ? glm::vec3(0.45f, 1.0f, 0.65f) : kBreachGlow;  // green once the code takes
    const render::Material edge = glowing(frameGlow, lit);
    s.bar(onScreen(-0.042f, 0.03f, 0.002f), onScreen(0.042f, 0.03f, 0.002f), sn, 0.0016f, 0.001f, edge);
    s.bar(onScreen(-0.042f, -0.03f, 0.002f), onScreen(0.042f, -0.03f, 0.002f), sn, 0.0016f, 0.001f, edge);
    s.bar(onScreen(-0.042f, -0.03f, 0.002f), onScreen(-0.042f, 0.03f, 0.002f), sn, 0.0016f, 0.001f, edge);
    s.bar(onScreen(0.042f, -0.03f, 0.002f), onScreen(0.042f, 0.03f, 0.002f), sn, 0.0016f, 0.001f, edge);
    // The display: the digits keyed so far, dashes for the rest.
    const render::Material digitLit = glowing(4.0f * screenOn, lit);
    const render::Material dim = glowing(0.5f * screenOn, kBreachGlow);
    for (i32 d = 0; d < k.keys; ++d) {
      const glm::vec3 at = onScreen(-0.004f + 0.0125f * (static_cast<f32>(d) - 1.5f), 0.019f, 0.0022f);
      if (d < typed) drawDigit(s, breachDigit(d), at, sx, sy, sn, 0.012f, digitLit);
      else s.bar(at - sx * 0.003f, at + sx * 0.003f, sn, 0.0014f, 0.0008f, dim);
    }
    // A status bar down the right of the screen, filling as the code goes in.
    const f32 fill = accepted ? 1.0f : static_cast<f32>(typed) / static_cast<f32>(std::max(1, k.keys));
    s.bar(onScreen(0.034f, -0.024f, 0.0022f), onScreen(0.034f, -0.024f + 0.048f * fill + 1e-4f, 0.0022f), sn, 0.004f,
          0.0008f, glowing(2.5f * screenOn, lit));
    // The keypad: twelve keys, the one under the finger flashing.
    for (i32 digit = 0; digit < 10; ++digit) {
      bool pressed = false;
      for (i32 key = 0; key < k.keys; ++key) {
        const f32 at = k.raiseSeconds + (static_cast<f32>(key) + 0.55f) * k.keySeconds;
        if (breachDigit(key) == digit && t >= at - 0.03f && t < at + 0.07f) pressed = true;
      }
      const glm::vec3 c = keyAt(digit, 0.0016f);
      s.bar(c - sx * 0.0038f, c + sx * 0.0038f, sn, 0.0068f, 0.0008f,
            glowing((pressed ? 6.0f : 0.9f) * screenOn, pressed ? glm::vec3(0.85f, 0.95f, 1.0f) : kBreachGlow));
    }
    for (i32 col : {0, 2}) {  // the two keys either side of 0
      const glm::vec3 c = onScreen(-0.004f + 0.0125f * static_cast<f32>(col - 1), 0.004f - 0.0092f * 3.0f, 0.0016f);
      s.bar(c - sx * 0.0038f, c + sx * 0.0038f, sn, 0.0068f, 0.0008f, glowing(0.35f * screenOn, kBreachGlow));
    }
    // The screen lights the glove and the fingertip over it.
    frame.pointLights.push_back({.position = onScreen(0.0f, 0.0f, 0.05f), .colour = lit,
                                 .intensity = 0.25f * screenOn, .range = 0.6f});
  }
  if (drawLeft && inHand) drawArm(s, left, false, v.dir({-0.3f, -0.85f, -0.4f}));
  if (!inHand && breachLower_ > 0.0f) {
    ArmPose down = left;
    down.along = v.dir({0.15f, 0.25f, 1.0f});
    down.back = orthoTo(v.dir({-0.1f, 1.0f, -0.25f}), down.along);
    down.curl = {0.05f, 0.08f, 0.1f, 0.15f};
    down.thumbCurl = 0.05f;
    down.wrist = v.at({0.1f, -0.08f, 0.55f}) - down.along * 0.075f + drop * 1.2f;
    down.elbow = down.wrist + v.dir({-0.6f, -0.75f, -0.25f}) * 0.28f;
    drawArm(s, down, false, v.dir({-0.3f, -0.85f, -0.4f}));
  }
  if (discScale > 0.0f) {
    drawDisc(s, discAt, discN, clock * 9.0f, discScale, 0.6f + 0.6f * discScale);
    frame.pointLights.push_back({.position = discAt + discN * 0.03f, .colour = kBreachGlow,
                                 .intensity = 0.3f * discScale, .range = 0.8f});
  }
}

}  // namespace playground::app
