// =============================================================================
//  MissionHands.h — the first-person arms and hands the field abilities are
//  drawn with (SYSTEMS BREACH, MissionSceneBreach.cpp; AEGIS BARRIER,
//  MissionSceneAegis.cpp): the shapes they are built from (the unit box,
//  cylinder, taper and sphere), their materials, and an arm posed by its
//  wrist, elbow, the way the fingers point and the way the back of the hand
//  faces.
// =============================================================================
#pragma once

#include "MissionScene.h"

#include <algorithm>
#include <array>
#include <cmath>

#include <glm/ext/matrix_transform.hpp>
#include <glm/geometric.hpp>

namespace playground::app::hands {

constexpr f32 kTwoPi = 6.2831853f;

inline f32 ease(f32 x) noexcept {
  x = std::clamp(x, 0.0f, 1.0f);
  return x * x * (3.0f - 2.0f * x);
}

// A small, repeatable noise in -1..1 (lightning that flickers, not crawls).
inline f32 jitter(u32 a, u32 b) noexcept {
  u32 h = a * 0x9E3779B1u ^ (b + 0x7F4A7C15u) * 0x85EBCA77u;
  h ^= h >> 15;
  h *= 0x2C1B3C6Du;
  h ^= h >> 12;
  return static_cast<f32>(h & 0xFFFFu) / 32767.5f - 1.0f;
}

inline glm::vec3 orthoTo(glm::vec3 v, glm::vec3 axis) {
  const glm::vec3 o = v - axis * glm::dot(v, axis);
  return glm::length(o) > 1e-5f ? glm::normalize(o) : glm::vec3(0.0f, 1.0f, 0.0f);
}

inline glm::vec3 blendDir(glm::vec3 a, glm::vec3 b, f32 t) {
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

inline render::Material lit(f32 strength, glm::vec3 tint) {
  render::Material m{.type = render::MaterialType::Emissive, .baseColourFactor = glm::vec4(tint, 1.0f)};
  m.emissiveFactor = tint * strength;
  return m;
}

inline const render::Material& leather() {
  static const render::Material m{.type = render::MaterialType::Textured,
                                  .baseColourFactor = glm::vec4(0.035f, 0.033f, 0.04f, 1.0f),
                                  .metallicFactor = 0.0f,
                                  .roughnessFactor = 0.62f};
  return m;
}
inline const render::Material& plate() {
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
inline const render::Material& cloth() {
  static const render::Material m{.type = render::MaterialType::Textured,
                                  .baseColourFactor = glm::vec4(0.05f, 0.05f, 0.06f, 1.0f),
                                  .metallicFactor = 0.0f,
                                  .roughnessFactor = 0.9f};
  return m;
}
inline const render::Material& glass() {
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

inline glm::vec3 fingerJoint(const ArmPose& p, bool right, usize finger, usize joints) {
  glm::vec3 at = p.knuckles() + p.toLittle(right) * kFingerAcross[finger] + p.along * kFingerBack[finger];
  f32 angle = 0.0f;
  for (usize j = 0; j < joints; ++j) {
    angle += kBend[j] * p.curl[finger];
    at += (p.along * std::cos(angle) - p.back * std::sin(angle)) * kPhalanx[finger][j];
  }
  return at;
}

inline glm::vec3 ArmPose::indexTip(bool right) const { return fingerJoint(*this, right, 0, 3); }

// The hand and the arm behind it.
// `armour`: the plates' material (the Oracle's plate() unless given).
// `glove`: the hand's material (the dark leather() unless given).
inline void drawArm(const Shapes& s, const ArmPose& p, bool right, glm::vec3 shoulderDir, glm::vec3 seam,
                    const render::Material* armour = nullptr, const render::Material* glove = nullptr) {
  const render::Material& plated = armour != nullptr ? *armour : plate();
  const render::Material& hide = glove != nullptr ? *glove : leather();
  const glm::vec3 across = p.toLittle(right);
  const glm::vec3 k = p.knuckles();
  // The palm and the back of the hand, a plate over the back and one over
  // the knuckles.
  s.bar(p.wrist, k, p.back, 0.082f, 0.034f, hide);
  s.bar(p.wrist + p.along * 0.012f + p.back * 0.018f, k - p.along * 0.008f + p.back * 0.018f, p.back, 0.07f, 0.008f,
        plated);
  s.bar(k - p.along * 0.006f + p.back * 0.014f, k + p.along * 0.012f + p.back * 0.012f, p.back, 0.078f, 0.01f,
        plated);
  // The fingers, three joints each.
  for (usize f = 0; f < 4; ++f) {
    glm::vec3 a = fingerJoint(p, right, f, 0);
    s.ball(a, 0.024f, hide);
    for (usize j = 0; j < 3; ++j) {
      const glm::vec3 b = fingerJoint(p, right, f, j + 1);
      const f32 thick = (f == 3 ? 0.018f : 0.021f) - 0.0015f * static_cast<f32>(j);
      s.limb(a, b, thick, hide, j == 2);
      if (j < 2) s.ball(b, thick + 0.002f, hide);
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
  s.limb(thumbBase, thumbMid, 0.025f, hide);
  s.limb(thumbMid, thumbTip, 0.021f, hide, true);
  s.ball(thumbMid, 0.025f, hide);
  // The forearm: a cuff, the plated vambrace over cloth with a lit seam
  // down its back, the elbow, and the upper arm off the edge of the view.
  const glm::vec3 fore = p.elbow - p.wrist;
  const glm::vec3 armBack = orthoTo(p.back, glm::normalize(fore));
  s.limb(p.wrist - fore * 0.02f, p.wrist + fore * 0.12f, 0.08f, plated);
  s.limb(p.wrist, p.elbow, 0.074f, cloth());
  s.limb(p.wrist + fore * 0.14f, p.wrist + fore * 0.86f, 0.088f, plated, true);
  s.bar(p.wrist + fore * 0.55f + armBack * 0.044f, p.wrist + fore * 0.84f + armBack * 0.04f, armBack, 0.006f, 0.004f,
        lit(2.2f, seam));
  s.ball(p.elbow, 0.095f, plated);
  const glm::vec3 shoulder = p.elbow + shoulderDir * 0.5f;
  s.limb(p.elbow, shoulder, 0.1f, cloth());
  s.limb(p.elbow + (shoulder - p.elbow) * 0.1f, p.elbow + (shoulder - p.elbow) * 0.7f, 0.108f, plated);
}


}  // namespace playground::app::hands
