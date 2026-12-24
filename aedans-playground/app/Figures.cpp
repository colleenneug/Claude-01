// =============================================================================
//  Figures.cpp — the Cybers, a station's people and the other players
//  (Figures.h), part for part as ../cpp/src/Hostile.cpp, Crew.cpp and
//  NetView.cpp build them.
// =============================================================================

#include "Figures.h"

#include <algorithm>
#include <array>
#include <cmath>

#include <glm/ext/matrix_transform.hpp>
#include <glm/ext/scalar_constants.hpp>
#include <glm/geometric.hpp>
#include <glm/matrix.hpp>
#include <glm/trigonometric.hpp>

namespace playground::app {
namespace {

namespace erebus = game::erebus;
using render::MaterialType;

constexpr f32 kTwoPi = 6.2831853f;

// Erebus Cradle's DrawItem: what a part looks like.
struct Look {
  MaterialType type = MaterialType::Armour;
  glm::vec3 tint{0.6f, 0.63f, 0.68f};
  f32 metallic = 0.85f;
  f32 roughness = 0.25f;
  f32 wear = 1.0f;
  f32 aniso = 0.0f;
  glm::vec3 emissive{0.0f};
  f32 emissiveIntensity = 0.0f;
  bool castShadow = true;
};

render::Material materialOf(const Look& l) {
  render::Material m{.type = l.type,
                     .baseColourFactor = glm::vec4(l.tint, 1.0f),
                     .metallicFactor = l.metallic,
                     .roughnessFactor = l.roughness,
                     .emissiveFactor = l.emissive * l.emissiveIntensity,
                     .wear = l.wear,
                     .anisotropy = l.aniso};
  if (l.type == MaterialType::Emissive) m.baseColourFactor = glm::vec4(l.emissive, 1.0f);
  return m;
}

// Hostile.cpp's part(): a unit shape placed in `parent`, turned (degrees,
// y then x then z) and scaled to its full size.
void part(std::vector<render::MeshInstance>& out, const Look& look, render::MeshHandle mesh, const glm::mat4& parent,
          glm::vec3 localPos, glm::vec3 eulerDeg, glm::vec3 scale) {
  glm::mat4 m = glm::translate(parent, localPos);
  if (eulerDeg.y != 0.0f) m = glm::rotate(m, glm::radians(eulerDeg.y), glm::vec3(0, 1, 0));
  if (eulerDeg.x != 0.0f) m = glm::rotate(m, glm::radians(eulerDeg.x), glm::vec3(1, 0, 0));
  if (eulerDeg.z != 0.0f) m = glm::rotate(m, glm::radians(eulerDeg.z), glm::vec3(0, 0, 1));
  out.push_back({.mesh = mesh, .material = materialOf(look), .transform = glm::scale(m, scale),
                 .castsShadow = look.castShadow});
}

// Crew.cpp's part() takes the scale before the turn.
void personPart(std::vector<render::MeshInstance>& out, const Look& look, render::MeshHandle mesh,
                const glm::mat4& parent, glm::vec3 localPos, glm::vec3 scale, glm::vec3 eulerDeg = glm::vec3(0.0f)) {
  part(out, look, mesh, parent, localPos, eulerDeg, scale);
}

// A joint: a translation, then up to one rotation about each axis (y, x, z).
glm::mat4 joint(const glm::mat4& parent, glm::vec3 offset, f32 rx = 0.0f, f32 ry = 0.0f, f32 rz = 0.0f) {
  glm::mat4 m = glm::translate(parent, offset);
  if (ry != 0.0f) m = glm::rotate(m, ry, glm::vec3(0, 1, 0));
  if (rx != 0.0f) m = glm::rotate(m, rx, glm::vec3(1, 0, 0));
  if (rz != 0.0f) m = glm::rotate(m, rz, glm::vec3(0, 0, 1));
  return m;
}

// ================================================================ the Cybers

struct HostileParts {
  std::vector<render::MeshInstance>& out;
  const ViewModelMeshes& m;
  const erebus::Hostile& h;

  [[nodiscard]] bool stunned() const { return h.stunT > 0.0f; }

  // The attack, as the drawing needs it (CyberMoves for the timings).
  glm::vec3 muzzle{0.0f};   // world: where the Marauder's bolt leaves the cannon
  bool hasMuzzle = false;
  [[nodiscard]] bool aims() const { return h.type->attack == erebus::AttackStyle::Aim; }
  [[nodiscard]] f32 raise() const {
    const f32 a = std::clamp(h.aimRaise, 0.0f, 1.0f);
    return a * a * (3.0f - 2.0f * a);
  }
  // 1 the moment it fires, easing back to 0 over recoilSeconds.
  [[nodiscard]] f32 recoil() const {
    if (!aims() || h.sinceAttack >= erebus::kCyber.recoilSeconds) return 0.0f;
    const f32 k = 1.0f - h.sinceAttack / erebus::kCyber.recoilSeconds;
    return k * k;
  }
  // The muzzle charging while it holds (0..1), once it is levelled.
  [[nodiscard]] f32 charge() const {
    if (!aims() || h.state != erebus::HostileState::Attack || h.aimRaise < 0.98f || h.sinceAttack < 0.1f) return 0.0f;
    return std::clamp(1.0f - h.cooldown / erebus::kCyber.aimHold, 0.0f, 1.0f);
  }
  // Up (+) or down to its aim point from its shoulder, radians.
  [[nodiscard]] f32 aimPitch(f32 hgt) const {
    const glm::vec3 from = h.pos + glm::vec3(0.0f, hgt * 0.78f - h.duckDrop(), 0.0f);
    const glm::vec3 d = h.aimPoint - from;
    return std::clamp(std::atan2(d.y, std::max(0.5f, glm::length(glm::vec2(d.x, d.z)))), -0.6f, 0.6f);
  }

  [[nodiscard]] Look glowOf(const Look& base) const {
    Look glow = base;
    glow.type = MaterialType::Emissive;
    glow.emissive = h.hitFlash > 0.05f ? glm::vec3(1.0f, 0.2f, 0.15f) : h.type->glow;
    glow.emissiveIntensity = h.hitFlash > 0.05f ? h.hitFlash * 2.0f : 1.15f;
    // Stunned (or asleep), its optics gutter.
    if (stunned()) {
      glow.emissive = glm::vec3(0.35f, 0.55f, 1.0f);
      glow.emissiveIntensity = 0.25f + 0.2f * std::sin(h.bob * 9.0f);
    }
    glow.castShadow = false;
    return glow;
  }

  // The walker (buildWalker/poseWalker): head centre at 93% of height, the
  // torso at 55%, where the hit spheres are.
  void walker(const Look& base, const glm::mat4& root, f32 hgt, f32 r, f32 swing, f32 stride) {
    const render::MeshHandle box = m.box, sph = m.sphere, cyl = m.cylinder, tpr = m.taper;
    const bool heavy = h.isBoss || h.type->elite;
    const f32 w = heavy ? 1.25f : 1.0f;
    const Look glow = glowOf(base);

    const f32 hipLift = std::fabs(std::sin(h.bob)) * hgt * 0.02f * stride;
    // The attack's pose: crouched behind low cover, leaning out past tall
    // cover, the cannon raised and levelled (the other hand bracing it),
    // and the kick of a shot.
    const f32 crouch = std::clamp(h.crouch, 0.0f, 1.0f);
    const f32 up = raise(), kick = recoil();
    const f32 pitch = aims() ? aimPitch(hgt) : 0.0f;
    const f32 plant = up * (1.0f - crouch);  // feet apart, knees soft, while it aims standing
    glm::mat4 hips = joint(root, {0, hgt * (0.46f - 0.315f * crouch - 0.02f * plant) + hipLift, hgt * 0.035f * kick},
                           0.0f, swing * 0.10f, h.lean * 0.10f);
    part(out, base, box, hips, {0, 0, 0}, {0, 0, 0}, {r * 1.5f * w, hgt * 0.10f, r * 1.0f});

    const f32 lean = (stride < 0.05f ? 0.07f + std::sin(h.bob * 0.6f) * 0.012f : 0.07f + stride * 0.11f) +
                     -crouch * 0.70f + kick * 0.16f - plant * 0.04f;  // + leans back
    glm::mat4 spine = joint(hips, {0, hgt * 0.05f, 0}, lean, 0.0f, h.lean * 0.24f);
    part(out, base, box, spine, {0, hgt * 0.055f, 0}, {0, 0, 0}, {r * 1.30f * w, hgt * 0.13f, r * 0.92f});

    glm::mat4 chest = joint(spine, {0, hgt * 0.14f, 0}, 0.0f, -swing * 0.16f);
    part(out, base, box, chest, {0, 0, 0}, {0, 0, 0}, {r * 1.95f * w, hgt * 0.20f, r * 1.15f});
    part(out, base, box, chest, {0, hgt * 0.11f, heavy ? -r * 0.05f : 0.0f}, {0, 0, 0},
         {r * 1.70f * w, hgt * 0.05f, r * 1.05f});
    for (int i = 0; i < 3; i++) {
      part(out, base, box, chest, {0, -hgt * 0.055f + static_cast<f32>(i) * hgt * 0.045f, 0}, {0, 0, 0},
           {r * 1.86f * w, hgt * 0.022f, r * 1.18f});  // ribs
    }
    part(out, glow, cyl, chest, {0, hgt * 0.005f, -r * 0.60f}, {90, 0, 0}, {r * 0.26f, r * 0.05f, r * 0.26f});  // reactor seam

    // Back pack and its vents.
    part(out, base, box, chest, {0, hgt * 0.01f, r * 0.72f}, {0, 0, 0}, {r * 1.30f * w, hgt * 0.17f, r * 0.34f});
    for (int side = -1; side <= 1; side += 2) {
      const auto s = static_cast<f32>(side);
      part(out, base, tpr, chest, {s * r * 0.48f, hgt * 0.10f, r * 0.74f}, {0, 0, 0}, {r * 0.32f, hgt * 0.09f, r * 0.32f});
      part(out, glow, tpr, chest, {s * r * 0.48f, hgt * 0.155f, r * 0.74f}, {0, 0, 0},
           {r * 0.176f, hgt * 0.050f, r * 0.176f});
    }

    // Collar, and plates sloping up from each shoulder into it.
    part(out, base, tpr, chest, {0, hgt * 0.13f, 0}, {0, 0, 0}, {r * 1.44f, hgt * 0.06f, r * 1.44f});
    for (int side = -1; side <= 1; side += 2) {
      const auto s = static_cast<f32>(side);
      part(out, base, box, chest, {s * r * 0.52f, hgt * 0.115f, 0}, {0, 0, s * 24.0f}, {r * 0.60f, r * 0.30f, r * 0.66f});
    }
    part(out, base, tpr, chest, {0, hgt * 0.170f, 0}, {0, 0, 0}, {r * 0.84f, hgt * 0.085f, r * 0.84f});

    // Head: skull, brow, a lit visor slit, and a jaw sunk into the collar.
    glm::mat4 neck = joint(chest, {0, hgt * 0.155f, 0});
    // Crouched it looks up over the cover; aiming it sights down the cannon.
    glm::mat4 headJ = joint(neck, {0, hgt * 0.125f - hipLift, 0}, crouch * 0.60f + pitch * up * 0.6f + kick * 0.10f,
                            -swing * 0.17f + up * 0.12f, -h.lean * 0.12f - up * 0.10f);
    part(out, base, box, headJ, {0, 0, 0}, {0, 0, 0}, {r * 0.94f, r * 0.86f, r * 0.98f});
    part(out, base, box, headJ, {0, r * 0.30f, -r * 0.34f}, {0, 0, 0}, {r * 1.00f, r * 0.18f, r * 0.34f});
    part(out, glow, box, headJ, {0, r * 0.02f, -r * 0.45f}, {0, 0, 0}, {r * 0.58f, r * 0.11f, r * 0.06f});
    part(out, base, box, headJ, {0, -r * 0.30f, -r * 0.12f}, {0, 0, 0}, {r * 0.62f, r * 0.24f, r * 0.66f});

    // Arms and legs.
    glm::mat4 rightElbow(1.0f);
    for (int side = -1; side <= 1; side += 2) {
      const auto s = static_cast<f32>(side);
      const f32 leg = swing * s;

      // The gun arm (right, +x) comes up level with the aim point; the
      // other comes across under the cannon to brace it. A shot kicks both up.
      const bool gunArm = side > 0 && h.type->ranged && !heavy;
      f32 armX = -leg * 0.72f, armZ = s * (0.06f + stride * 0.05f), elbowX = -0.32f - std::max(0.0f, leg) * 0.55f;
      if (h.type->ranged && !heavy) {
        const f32 aimX = (gunArm ? 1.50f : 1.30f) + pitch - lean + (gunArm ? 0.55f : 0.40f) * kick;
        const f32 aimZ = gunArm ? -0.16f : 0.62f;
        const f32 aimElbow = gunArm ? 0.02f : 0.55f;
        // Crouched and hidden, it holds the cannon at its chest.
        armX = glm::mix(armX, aimX, up);
        armZ = glm::mix(armZ, aimZ, up);
        elbowX = glm::mix(elbowX, aimElbow, up);
      }
      glm::mat4 shoulder = joint(chest, {s * r * (heavy ? 0.94f : 0.84f), hgt * 0.055f, 0}, armX, 0.0f, armZ);
      part(out, base, sph, shoulder, {s * r * 0.10f, hgt * 0.012f, 0}, {0, 0, 0}, {r * 1.06f, r * 0.81f, r * 1.09f});  // pauldron
      part(out, base, tpr, shoulder, {0, -hgt * 0.095f, 0}, {0, 0, 0}, {r * 0.34f, hgt * 0.19f, r * 0.34f});

      glm::mat4 elbow = joint(shoulder, {0, -hgt * 0.19f, 0}, elbowX);
      part(out, base, sph, elbow, {0, 0, 0}, {0, 0, 0}, {r * 0.34f, r * 0.34f, r * 0.34f});
      part(out, base, tpr, elbow, {0, -hgt * 0.09f, 0}, {0, 0, 0}, {r * 0.30f, hgt * 0.18f, r * 0.30f});
      part(out, base, box, elbow, {0, -hgt * 0.195f, -r * 0.04f}, {0, 0, 0}, {r * 0.22f, r * 0.26f, r * 0.20f});  // hand
      if (side > 0) rightElbow = elbow;

      // A knee that bends backwards is the clearest tell of a fake walk.
      // Crouched: thighs forward, shins back, the body down on its heels;
      // one knee lower than the other, so it reads as braced and not seated.
      const f32 kneel = crouch * (side > 0 ? 1.0f : 0.85f);
      glm::mat4 hip = joint(hips, {s * r * 0.45f, -hgt * 0.02f, 0}, leg + kneel * 1.45f + plant * 0.14f - h.lean * s * 0.05f,
                            0.0f, s * (plant * 0.10f + crouch * 0.12f));
      part(out, base, sph, hip, {0, 0, 0}, {0, 0, 0}, {r * 0.52f, r * 0.52f, r * 0.52f});
      part(out, base, tpr, hip, {0, -hgt * 0.115f, 0}, {0, 0, 0}, {r * 0.48f, hgt * 0.23f, r * 0.48f});

      glm::mat4 knee = joint(hip, {0, -hgt * 0.23f, 0}, std::max(0.0f, -leg) * 1.7f + 0.06f - kneel * 2.50f - plant * 0.30f);
      part(out, base, sph, knee, {0, 0, 0}, {0, 0, 0}, {r * 0.42f, r * 0.42f, r * 0.42f});
      part(out, base, tpr, knee, {0, -hgt * 0.115f, 0}, {0, 0, 0}, {r * 0.40f, hgt * 0.23f, r * 0.40f});
      part(out, base, box, knee, {0, -hgt * 0.195f, -r * 0.14f}, {0, 0, 0}, {r * 0.34f, hgt * 0.045f, r * 0.72f});  // foot
    }

    // Ranged types carry the weapon: a shoulder mount for the heavies, a
    // forearm cannon for everyone else.
    if (h.type->ranged) {
      if (heavy) {
        glm::mat4 mount = joint(chest, {r * 1.05f, hgt * 0.10f, 0});
        part(out, base, box, mount, {0, r * 0.30f, -hgt * 0.02f}, {0, 0, 0}, {r * 0.46f, r * 0.42f, hgt * 0.30f});
        part(out, base, tpr, mount, {0, r * 0.30f, -hgt * 0.17f}, {90, 0, 0}, {r * 0.24f, hgt * 0.24f, r * 0.24f});
        part(out, glow, cyl, mount, {0, r * 0.30f, -hgt * 0.29f}, {90, 0, 0}, {r * 0.26f, r * 0.05f, r * 0.26f});
      } else {
        // The forearm cannon. At the hip it points ahead off the hanging
        // forearm; raised, it turns to lie along the forearm, out past the fist.
        glm::mat4 gun = joint(rightElbow, {0, -hgt * 0.13f, 0}, -glm::half_pi<f32>() * up);
        const f32 lift = r * 0.10f * up;  // sits on top of the arm, not through it
        part(out, base, box, gun, {0, hgt * 0.03f + lift, -r * 0.28f}, {0, 0, 0}, {r * 0.37f, r * 0.34f, hgt * 0.24f});
        part(out, base, tpr, gun, {0, lift, -r * 0.55f}, {90, 0, 0}, {r * 0.24f, hgt * 0.24f, r * 0.24f});
        // Cooling fins along the barrel that light as it charges.
        const f32 heat = charge();
        Look fin = glow;
        fin.emissiveIntensity = glow.emissiveIntensity * (0.25f + heat * 2.2f);
        for (int i = 0; i < 3; i++) {
          part(out, fin, box, gun, {0, lift + r * 0.13f, -r * (0.40f + 0.14f * static_cast<f32>(i))}, {0, 0, 0},
               {r * 0.30f, r * 0.03f, r * 0.05f});
        }
        Look mouth = glow;
        mouth.emissive = glm::mix(glow.emissive, glm::vec3(1.0f, 0.95f, 0.85f), heat * 0.7f);
        mouth.emissiveIntensity = glow.emissiveIntensity * (1.0f + heat * 4.0f + kick * 8.0f);
        part(out, mouth, cyl, gun, {0, lift, -r * 0.72f}, {90, 0, 0}, {r * 0.18f, r * 0.05f, r * 0.18f});
        if (heat > 0.05f) {
          // The bolt gathering in the muzzle.
          Look ball = mouth;
          ball.emissiveIntensity = 2.0f + heat * 6.0f;
          part(out, ball, sph, gun, {0, lift, -r * 0.80f}, {0, 0, 0}, glm::vec3(r * (0.06f + heat * 0.16f)));
        }
        muzzle = glm::vec3(gun * glm::vec4(0.0f, lift, -r * 0.82f, 1.0f));
        hasMuzzle = true;
      }
    }
  }

  // The flyer (buildFlyer/poseFlyer): a core in a split cowl, a turning
  // ring of segments, one big optic, three fins, a thruster underneath and
  // two manipulator arms.
  void flyer(const Look& base, const glm::mat4& root, f32 hgt, f32 r, f32 speedFrac) {
    const render::MeshHandle box = m.box, sph = m.sphere, cyl = m.cylinder, tpr = m.taper;
    const Look glow = glowOf(base);

    // The Scarab's lunge (CyberMoves): it coils (drops and rears back, jaws
    // wide), darts (nose down, stretched, arms out), snaps its jaws shut on
    // the bite and springs back in a hop. Climbing a face, it rears up the
    // wall with its arms clawing at it.
    const auto& mv = erebus::kCyber;
    const bool lunger = h.type->attack == erebus::AttackStyle::Lunge;
    const f32 biteAt = mv.coilSeconds + mv.dartSeconds;
    f32 drop = 0.0f, pitch = 0.0f, hop = 0.0f, stretch = 1.0f, jaw = 0.0f, reach = 0.0f, spin = 1.0f, burn = 1.0f;
    if (lunger) jaw = 0.18f + 0.06f * std::sin(h.bob * 5.0f);  // a twitch while it waits
    if (lunger && h.lungeT >= 0.0f) {
      const f32 t = h.lungeT;
      if (t < mv.coilSeconds) {
        const f32 c = t / mv.coilSeconds;
        const f32 e = c * c * (3.0f - 2.0f * c);
        drop = e * 0.20f;
        pitch = e * 0.35f;  // + is nose up
        jaw = 0.18f + e * 0.80f;
        reach = -e * 0.6f;
        spin = 1.0f + e * 3.0f;
        burn = 1.0f + e * 1.5f;
      } else if (t < biteAt) {
        const f32 d = (t - mv.coilSeconds) / mv.dartSeconds;
        drop = (1.0f - d) * 0.20f;
        pitch = 0.35f - d * 0.95f;
        stretch = 1.0f + std::sin(d * glm::pi<f32>()) * 0.22f;
        jaw = d < 0.6f ? 0.98f : 0.98f * (1.0f - (d - 0.6f) / 0.4f);
        reach = d * 1.1f;
        spin = 4.0f;
        burn = 3.5f;
      } else {
        const f32 u = std::min(1.0f, (t - biteAt) / mv.springSeconds);
        hop = std::sin(u * glm::pi<f32>()) * 0.35f;
        pitch = -0.60f * (1.0f - u) + 0.45f * std::sin(u * glm::pi<f32>());
        jaw = u < 0.25f ? 0.0f : (u - 0.25f) / 0.75f * 0.18f;
        reach = 1.1f * (1.0f - u);
        spin = 4.0f - u * 3.0f;
        burn = 2.5f - u * 1.5f;
      }
    }
    if (h.climbing) {
      pitch = 1.05f;
      spin = 3.0f;
      burn = 2.5f;
    }
    glm::mat4 core = joint(root, {0, hgt * (0.62f - drop) + hop, 0},
                           0.06f + std::min(0.3f, speedFrac * 0.24f) + pitch, 0.0f, std::sin(h.bob * 0.7f) * 0.10f);
    core = glm::scale(core, glm::vec3(1.0f, 1.0f / std::sqrt(stretch), stretch));

    part(out, base, sph, core, {0, 0, 0}, {0, 0, 0}, {r * 1.24f, r * 1.07f, r * 1.39f});
    part(out, base, tpr, core, {0, r * 0.34f, 0}, {0, 0, 0}, {r * 1.32f, r * 0.30f, r * 1.32f});
    part(out, base, tpr, core, {0, -r * 0.36f, 0}, {0, 0, 180}, {r * 1.20f, r * 0.34f, r * 1.20f});

    // The optic, recessed in a rim.
    part(out, base, tpr, core, {0, 0, -r * 0.62f}, {90, 0, 0}, {r * 0.56f, r * 0.16f, r * 0.56f});
    part(out, glow, cyl, core, {0, 0, -r * 0.70f}, {90, 0, 0}, {r * 0.38f, r * 0.05f, r * 0.38f});

    for (int i = 0; i < 3; i++) {
      const f32 a = static_cast<f32>(i) / 3.0f * kTwoPi;
      part(out, base, box, core, {std::sin(a) * r * 0.66f, -r * 0.05f, std::cos(a) * r * 0.66f},
           {0, glm::degrees(a), 12.6f}, {r * 0.09f, r * 0.44f, r * 0.62f});  // fins
    }

    // The jaws: a pair of mandibles either side of the optic, wide on the
    // coil and snapped shut on the bite.
    if (lunger) {
      for (int side = -1; side <= 1; side += 2) {
        const auto s = static_cast<f32>(side);
        glm::mat4 hinge = joint(core, {s * r * 0.42f, -r * 0.30f, -r * 0.62f}, 0.10f, -s * (jaw * 0.9f - 0.12f));
        part(out, base, box, hinge, {0, 0, -r * 0.16f}, {0, 0, 0}, {r * 0.16f, r * 0.14f, r * 0.34f});
        glm::mat4 tip = joint(hinge, {0, 0, -r * 0.32f}, 0.0f, s * 0.55f);
        part(out, base, tpr, tip, {0, 0, -r * 0.20f}, {-90, 0, 0}, {r * 0.13f, r * 0.42f, r * 0.11f});
        Look edge = glow;
        edge.emissiveIntensity = glow.emissiveIntensity * (0.6f + jaw * 1.6f);
        part(out, edge, box, tip, {-s * r * 0.05f, 0, -r * 0.18f}, {0, 0, 0}, {r * 0.03f, r * 0.05f, r * 0.30f});
      }
    }

    // The ring: alternating segments are lit (spinning up as it lunges).
    const f32 turn = h.bob * 2.2f * spin;
    for (int i = 0; i < 8; i++) {
      const f32 a = static_cast<f32>(i) / 8.0f * kTwoPi + turn;
      part(out, (i % 2) != 0 ? glow : base, box, core, {std::sin(a) * r * 1.02f, 0, std::cos(a) * r * 1.02f},
           {0, glm::degrees(a), 0}, {r * 0.30f, r * 0.11f, r * 0.16f});
    }

    part(out, base, tpr, core, {0, -r * 0.62f, 0}, {0, 0, 0}, {r * 0.56f, r * 0.26f, r * 0.56f});
    Look thrust = glow;
    thrust.emissiveIntensity = glow.emissiveIntensity * burn;
    part(out, thrust, tpr, core, {0, -r * 0.82f, 0}, {0, 0, 180}, {r * 0.34f, r * 0.14f * burn, r * 0.34f});

    for (int side = -1; side <= 1; side += 2) {
      const auto s = static_cast<f32>(side);
      // Out ahead on the dart; clawing in turn at the face when it climbs.
      const f32 claw = h.climbing ? std::sin(h.bob * 1.4f + s * 1.6f) * 0.7f + 0.9f : 0.0f;
      glm::mat4 shoulder = joint(core, {s * r * 0.34f, -r * 0.5f, -r * 0.1f},
                                 0.5f + std::sin(h.bob * 0.9f + s) * 0.10f + reach + claw);
      part(out, base, tpr, shoulder, {0, -r * 0.21f, 0}, {0, 0, 0}, {r * 0.12f, r * 0.42f, r * 0.12f});
      glm::mat4 elbow = joint(shoulder, {0, -r * 0.42f, 0}, -0.9f + std::sin(h.bob * 1.3f + s) * 0.12f);
      part(out, base, box, elbow, {0, -r * 0.10f, 0}, {0, 0, 0}, {r * 0.08f, r * 0.20f, r * 0.08f});
    }
  }
};

}  // namespace

void appendHostile(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes, const erebus::Hostile& h) {
  if (!h.alive() || h.type == nullptr) return;
  const erebus::EnemyType& type = *h.type;
  HostileParts parts{out, meshes, h};

  if (type.structure) {
    // A pylon: a dark plinth, a column, a lit core that pulses faster as it
    // is damaged, and three fins. Going down, it sinks into its plinth.
    const f32 singScale = 1.0f + std::min(1.0f, h.singT * 2.0f) * 0.6f;
    const f32 hgt = type.height, r = type.radius;
    const f32 sink = h.state == erebus::HostileState::Dying ? std::min(1.0f, h.deathT / 1.2f) * hgt * 0.9f : 0.0f;
    const f32 health = h.maxHp > 0.0f ? h.hp / h.maxHp : 1.0f;
    Look base{.type = MaterialType::Armour, .tint = type.colour, .metallic = 0.7f, .roughness = 0.35f};
    const glm::mat4 root = glm::translate(glm::mat4(1.0f), h.pos);
    part(out, base, meshes.box, root, {0, 0.2f, 0}, {0, 0, 0}, {r * 2.6f, 0.4f, r * 2.6f});
    const glm::mat4 col = glm::translate(root, glm::vec3(0, -sink, 0));
    part(out, base, meshes.cylinder, col, {0, hgt * 0.5f, 0}, {0, 0, 0}, {r * 1.2f, hgt, r * 1.2f});
    for (int f = 0; f < 3; f++) {
      part(out, base, meshes.box, col, {0, hgt * 0.45f, 0}, {0, h.bob * 20.0f + static_cast<f32>(f) * 120.0f, 0},
           {r * 2.4f, hgt * 0.7f, 0.08f});
    }
    Look core = base;
    core.type = MaterialType::Emissive;
    const f32 pulse = 0.5f + 0.5f * std::sin(h.bob * (3.0f + (1.0f - health) * 9.0f));
    core.tint = glm::mix(type.glow, glm::vec3(1.0f, 0.35f, 0.25f), 1.0f - health);
    core.emissive = core.tint;
    core.emissiveIntensity = h.state == erebus::HostileState::Dying ? 1.0f : 3.0f + pulse * 3.0f + h.hitFlash * 6.0f;
    if (h.singT > 0.0f && h.state != erebus::HostileState::Dying) {
      core.tint = core.emissive = glm::mix(core.tint, glm::vec3(1.0f, 0.95f, 0.75f), std::min(1.0f, h.singT * 2.0f));
      core.emissiveIntensity += h.singT * 22.0f;
    }
    core.castShadow = false;
    part(out, core, meshes.sphere, col, {0, hgt * 0.92f, 0}, {0, 0, 0}, glm::vec3(r * 1.5f * singScale));
    return;
  }

  const f32 hgt = type.height * h.bossScale, r = type.radius * h.bossScale;
  const f32 planar = glm::length(glm::vec2(h.vel.x, h.vel.z));
  const f32 stride = std::min(1.0f, planar / std::max(0.1f, type.speed));
  const f32 swing = std::sin(h.bob) * std::min(0.62f, 0.16f + stride * 0.20f);

  f32 deathTip = 0.0f, deathSink = 0.0f, deathFade = 0.0f;
  if (h.state == erebus::HostileState::Dying) {
    const f32 t = std::min(1.0f, h.deathT / 0.9f);
    deathTip = -t * 85.0f;
    deathSink = -t * 0.5f;
    deathFade = t;
  }

  // The death topple pivots around hip height, not the feet.
  glm::mat4 root = glm::translate(glm::mat4(1.0f), h.pos + glm::vec3(0, deathSink, 0));
  // The rig's front is -z and yaw points +z at the target, so it turns a
  // further half turn to face it (the browser build's ai.js adds pi too).
  root = glm::rotate(root, h.yaw + glm::pi<f32>(), glm::vec3(0, 1, 0));
  if (deathTip != 0.0f) {
    root = glm::translate(root, glm::vec3(0, hgt * 0.46f, 0));
    root = glm::rotate(root, glm::radians(deathTip), glm::vec3(1, 0, 0));
    root = glm::translate(root, glm::vec3(0, -hgt * 0.46f, 0));
  }

  Look base{.type = MaterialType::Armour,
            .tint = type.colour,
            .metallic = 0.85f,
            .roughness = 0.25f,
            .wear = h.isBoss ? 1.5f : 1.1f,
            .aniso = 0.4f,
            // A red pulse on a hit, through the armour's own glow.
            .emissive = glm::vec3(1.0f, 0.15f, 0.1f),
            .emissiveIntensity = h.hitFlash * 1.6f};
  if (deathFade > 0.0f) base.tint *= (1.0f - deathFade * 0.7f);

  if (type.flying) {
    parts.flyer(base, root, hgt, r, stride);
  } else {
    parts.walker(base, root, hgt, r, swing, stride);
  }

  // The Marauder's shot: a flash at the muzzle and a bolt you can see come
  // at you (the round itself lands the moment it fires, as before).
  if (parts.hasMuzzle && parts.aims() && h.sinceAttack < 0.2f && h.state != erebus::HostileState::Dying) {
    Look hot{.type = MaterialType::Emissive, .emissive = glm::mix(type.glow, glm::vec3(1.0f), 0.55f),
             .emissiveIntensity = 9.0f, .castShadow = false};
    const f32 t = h.sinceAttack;
    if (t < 0.08f) {
      const f32 k = 1.0f - t / 0.08f;
      const glm::mat4 at = glm::translate(glm::mat4(1.0f), parts.muzzle);
      part(out, hot, meshes.sphere, at, {0, 0, 0}, {0, 0, 0}, glm::vec3(r * (0.25f + 0.35f * k)));
      Look star = hot;
      star.emissiveIntensity = 6.0f * k;
      part(out, star, meshes.box, root, glm::vec3(glm::inverse(root) * glm::vec4(parts.muzzle, 1.0f)), {0, 0, 45},
           {r * 1.4f * k, r * 0.06f, r * 0.06f});
      part(out, star, meshes.box, root, glm::vec3(glm::inverse(root) * glm::vec4(parts.muzzle, 1.0f)), {0, 0, -45},
           {r * 1.4f * k, r * 0.06f, r * 0.06f});
    }
    const glm::vec3 path = h.aimPoint - parts.muzzle;
    const f32 length = glm::length(path);
    constexpr f32 kFlight = 0.12f;  // seconds from the muzzle to the target
    if (length > 0.5f && t < kFlight) {
      const glm::vec3 dir = path / length;
      const f32 headAt = std::min(1.0f, t / kFlight) * length + 1.2f;
      const f32 tailAt = std::max(0.0f, headAt - 4.0f);
      const f32 span = std::min(headAt, length) - tailAt;
      if (span > 0.05f) {
        const glm::vec3 mid = parts.muzzle + dir * (tailAt + span * 0.5f);
        // The unit cylinder stands along +y: turn y onto the bolt's line.
        const glm::vec3 side = glm::normalize(glm::cross(dir, std::abs(dir.y) > 0.95f ? glm::vec3(1, 0, 0) : glm::vec3(0, 1, 0)));
        const glm::vec3 third = glm::cross(side, dir);
        glm::mat4 m(1.0f);
        m[0] = glm::vec4(side, 0.0f);
        m[1] = glm::vec4(dir, 0.0f);
        m[2] = glm::vec4(third, 0.0f);
        m[3] = glm::vec4(mid, 1.0f);
        out.push_back({.mesh = meshes.cylinder, .material = materialOf(hot),
                       .transform = glm::scale(m, glm::vec3(0.07f, span, 0.07f)), .castsShadow = false});
        Look halo = hot;
        halo.emissive = type.glow;
        halo.emissiveIntensity = 2.2f;
        out.push_back({.mesh = meshes.cylinder, .material = materialOf(halo),
                       .transform = glm::scale(m, glm::vec3(0.18f, span * 0.92f, 0.18f)), .castsShadow = false});
      }
    }
  }
}

// ========================================================== a station's people

namespace {

// Crew routes and idlers, straight from Crew.cpp (the Cradle's three decks,
// Kourou's one hall with its galleries).
const std::vector<std::vector<glm::vec3>> kCradleRoutes = {
    {{-14, 0, -20}, {-14, 0, 16}, {6, 0, 16}, {6, 0, -20}},
    {{10, 0, 22}, {-10, 0, 22}, {-10, 0, -6}, {10, 0, -6}},
    {{0, 0, -40}, {0, 0, -30}, {8, 0, -22}, {-8, 0, -22}},
    {{-18, 7, 24}, {18, 7, 24}, {18, 7, -24}, {-18, 7, -24}},
    {{24, 7, 10}, {24, 7, -10}, {40, 7, -4}, {40, 7, 8}},
    {{-24, 7, -10}, {-24, 7, 10}, {-40, 7, 8}, {-40, 7, -4}},
    {{-18, 14, 22}, {18, 14, 22}, {18, 14, -22}, {-18, 14, -22}},
    {{6, 0, 38}, {6, 0, 28}, {-6, 0, 28}, {-6, 0, 38}},
};
const std::vector<std::vector<glm::vec3>> kKourouRoutes = {
    {{-9, 0, -22}, {-9, 0, 16}, {-3, 0, 16}, {-3, 0, -22}},
    {{9, 0, 18}, {9, 0, -20}, {4, 0, -20}, {4, 0, 18}},
    {{-20, 0, -26}, {20, 0, -26}, {20, 0, -18}, {-20, 0, -18}},
    {{-22, 5.2f, -6}, {-22, 5.2f, 18}, {-16, 5.2f, 18}, {-16, 5.2f, -6}},
    {{22, 5.2f, 18}, {22, 5.2f, -6}, {16, 5.2f, -6}, {16, 5.2f, 18}},
    {{-6, 0, 24}, {6, 0, 24}, {6, 0, 19}, {-6, 0, 19}},
};
struct Idler {
  f32 x, y, z, yaw;
};
constexpr std::array<Idler, 10> kCradleIdlers{{
    {-15.5f, 7, -8, 90}, {-15.5f, 7, -5, 80},  // two at the gallery rail
    {15.5f, 7, 12, -90},
    {-15.5f, 14, 6, 90}, {15.5f, 14, -6, -90},
    {26, 0, 2, -90}, {29, 0, 5, -126},  // a pair in the quartermaster's bay
    {-3, 0, 30, 172}, {3, 0, 31, 189},  // queueing at flight control
    {-33, 14, -18, 34},                 // one in the cupola, watching
}};
constexpr std::array<Idler, 9> kKourouIdlers{{
    {-11.5f, 0, -14, 0}, {-11.5f, 0, -11, 12},  // waiting by the benches
    {11.0f, 0, -16, 0},
    {-14.0f, 5.2f, 4, 90}, {-14.0f, 5.2f, 7, 76},  // two on the port gallery
    {14.0f, 5.2f, -2, -90},
    {-3.5f, 0, 25.5f, 180}, {3.0f, 0, 25.5f, 180},  // at the range window
    {-18.0f, 0, 12, 90},
}};

// Working clothes, not armour.
constexpr std::array<glm::vec3, 6> kCoats{{{0.34f, 0.38f, 0.46f}, {0.44f, 0.39f, 0.33f}, {0.28f, 0.40f, 0.42f},
                                           {0.47f, 0.42f, 0.47f}, {0.37f, 0.33f, 0.28f}, {0.31f, 0.36f, 0.40f}}};
constexpr std::array<glm::vec3, 5> kAccents{{{0.55f, 0.72f, 0.92f}, {0.92f, 0.70f, 0.42f}, {0.60f, 0.90f, 0.72f},
                                             {0.85f, 0.58f, 0.72f}, {0.72f, 0.78f, 0.88f}}};
constexpr std::array<glm::vec3, 5> kTrousers{{{0.19f, 0.20f, 0.23f}, {0.26f, 0.24f, 0.21f}, {0.17f, 0.19f, 0.22f},
                                              {0.30f, 0.28f, 0.26f}, {0.21f, 0.23f, 0.27f}}};
constexpr std::array<glm::vec3, 8> kSkin{{{0.76f, 0.60f, 0.49f}, {0.68f, 0.51f, 0.40f}, {0.55f, 0.39f, 0.29f},
                                          {0.42f, 0.29f, 0.21f}, {0.30f, 0.20f, 0.15f}, {0.71f, 0.56f, 0.47f},
                                          {0.48f, 0.34f, 0.26f}, {0.62f, 0.45f, 0.34f}}};
constexpr std::array<glm::vec3, 7> kHair{{{0.055f, 0.045f, 0.042f}, {0.11f, 0.075f, 0.055f}, {0.19f, 0.13f, 0.085f},
                                          {0.26f, 0.14f, 0.075f}, {0.42f, 0.35f, 0.24f}, {0.38f, 0.38f, 0.40f},
                                          {0.58f, 0.58f, 0.60f}}};

f32 hash01(u32 n) {
  n = (n ^ 61u) ^ (n >> 16);
  n *= 9u;
  n = n ^ (n >> 4);
  n *= 0x27d4eb2du;
  n = n ^ (n >> 15);
  return static_cast<f32>(n & 0xffffffu) / static_cast<f32>(0x1000000u);
}

// Everything that makes one person not another, rolled from their seed.
void rollAppearance(StationCrew::Person& p, u32 seed) {
  auto pick = [&](const auto& table, u32 salt) {
    const auto count = static_cast<u32>(table.size());
    return table[static_cast<u32>(hash01(seed * 7919u + salt) * static_cast<f32>(count)) % count];
  };
  // Two rolls averaged: most people are ordinary, the tall and short read so.
  const f32 h01 = (hash01(seed * 31u + 3u) + hash01(seed * 31u + 101u)) * 0.5f;
  p.height = 1.58f + h01 * 0.34f;
  p.build = 0.88f + hash01(seed * 17u + 7u) * 0.26f;
  p.skin = pick(kSkin, 11u);
  p.hair = pick(kHair, 23u);
  p.trousers = pick(kTrousers, 37u);
  p.tint = pick(kCoats, 53u);
  p.accent = pick(kAccents, 67u);
  const f32 hs = hash01(seed * 13u + 71u);
  p.hairStyle = hs < 0.40f ? 0 : hs < 0.60f ? 1 : hs < 0.85f ? 2 : 3;
  if (p.hair.r > 0.35f && p.hairStyle == 2) p.hairStyle = 0;
  const f32 ps = hash01(seed * 19u + 89u);
  p.posture = ps < 0.46f   ? StationCrew::Posture::Neutral
              : ps < 0.68f ? StationCrew::Posture::ArmsCrossed
              : ps < 0.86f ? StationCrew::Posture::HandsBehindBack
                           : StationCrew::Posture::HandOnHip;
}

}  // namespace

void StationCrew::init(std::string_view station, std::span<const erebus::CrewDef* const> crew) {
  people_.clear();
  time_ = 0.0f;
  // The ones with posts: seeded on their id, so a new crew file does not
  // reshuffle the faces of the ones already there.
  for (const erebus::CrewDef* def : crew) {
    if (def == nullptr) continue;
    Person p;
    p.id = def->id;
    p.pos = def->position;
    p.yaw = glm::radians(def->facingDegrees);
    u32 idSeed = 2166136261u;
    for (const char ch : def->id) idSeed = (idSeed ^ static_cast<unsigned char>(ch)) * 16777619u;
    rollAppearance(p, idSeed);
    p.accent = def->colour;  // their post's light
    if (def->desk) p.posture = Posture::Neutral;  // working a counter: standing at it
    p.phase = hash01(idSeed * 17u) * kTwoPi;
    people_.push_back(std::move(p));
  }

  const bool kourou = station == "kourou";
  if (!kourou && station != "cradle") return;
  const std::vector<std::vector<glm::vec3>>& routes = kourou ? kKourouRoutes : kCradleRoutes;
  u32 seed = 1000;
  for (const std::vector<glm::vec3>& route : routes) {
    Person p;
    p.route = route;
    p.pos = route[0];
    p.leg = 1;
    rollAppearance(p, seed);
    // A short person walks slower.
    p.speed = (1.5f + hash01(seed * 5u + 1u) * 0.8f) * (0.88f + (p.height - 1.58f));
    p.phase = hash01(seed * 5u + 2u) * kTwoPi;
    ++seed;
    people_.push_back(std::move(p));
  }
  auto idle = [&](const Idler& i) {
    Person p;
    p.pos = glm::vec3(i.x, i.y, i.z);
    p.yaw = glm::radians(i.yaw);
    rollAppearance(p, seed);
    p.phase = hash01(seed * 5u + 2u) * kTwoPi;
    ++seed;
    people_.push_back(std::move(p));
  };
  if (kourou) {
    for (const Idler& i : kKourouIdlers) idle(i);
  } else {
    for (const Idler& i : kCradleIdlers) idle(i);
  }
}

void StationCrew::update(f32 dt) {
  time_ += dt;
  for (Person& p : people_) {
    if (p.route.size() < 2) continue;
    const glm::vec3 target = p.route[p.leg % p.route.size()];
    glm::vec3 d = target - p.pos;
    d.y = 0.0f;
    const f32 dist = glm::length(d);
    if (dist < 0.25f) {
      p.leg = (p.leg + 1) % p.route.size();
      continue;
    }
    d /= dist;
    p.pos += d * p.speed * dt;
    // Turn toward where they are going rather than snapping. The rig's front
    // is -z, so facing d is a turn of atan2(-d.x, -d.z).
    const f32 want = std::atan2(-d.x, -d.z);
    const f32 diff = std::remainder(want - p.yaw, kTwoPi);
    p.yaw += diff * std::min(1.0f, 6.0f * dt);
  }
}

void StationCrew::append(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes,
                         const std::vector<bool>* skip) const {
  const render::MeshHandle box = meshes.box, sph = meshes.sphere, cyl = meshes.cylinder, tpr = meshes.taper;
  for (usize i = 0; i < people_.size(); i++) {
    const Person& p = people_[i];
    if (skip != nullptr && i < skip->size() && (*skip)[i]) continue;

    // Cloth and working plastic, not plate.
    Look base{.type = MaterialType::Armour, .tint = p.tint, .metallic = 0.08f, .roughness = 0.78f, .wear = 0.5f};
    Look legwear = base;
    legwear.tint = p.trousers;
    Look skin = base;
    skin.tint = p.skin;
    skin.roughness = 0.62f;
    skin.wear = 0.15f;
    Look shade = skin;
    shade.tint = p.skin * 0.80f;
    Look hairMat = base;
    hairMat.tint = p.hair;
    hairMat.roughness = 0.55f;
    hairMat.metallic = 0.02f;
    Look sclera = base;
    sclera.tint = glm::vec3(0.70f, 0.70f, 0.72f);
    sclera.roughness = 0.25f;
    sclera.metallic = 0.0f;
    Look pupil = base;
    pupil.tint = glm::vec3(0.045f, 0.040f, 0.050f);
    pupil.roughness = 0.18f;
    Look lit = base;
    lit.type = MaterialType::Emissive;
    lit.emissive = p.accent;
    lit.emissiveIntensity = 1.6f;

    // Walkers bob and swing; someone at a post breathes and shifts weight.
    const bool walking = p.route.size() >= 2;
    const f32 t = time_ * (walking ? p.speed * 2.6f : 1.1f) + p.phase;
    const f32 swing = walking ? std::sin(t) * 0.55f : std::sin(t) * 0.05f;
    const f32 bob = walking ? std::fabs(std::sin(t)) * 0.035f : std::sin(t * 0.6f) * 0.012f;
    const f32 weightShift = walking ? 0.0f : std::sin(t * 0.21f + p.phase) * 0.028f;

    glm::mat4 root = glm::translate(glm::mat4(1.0f), p.pos + glm::vec3(0.0f, bob, 0.0f));
    root = glm::rotate(root, p.yaw, glm::vec3(0, 1, 0));
    root = glm::rotate(root, weightShift * 0.5f, glm::vec3(0, 0, 1));

    const f32 H = p.height;
    const f32 B = p.build;
    const f32 headScale = 0.90f + (H - 1.58f) * 0.22f;  // a head barely grows

    // Hips, torso, coat.
    glm::mat4 hips = joint(root, {0.0f, H * 0.50f, 0.0f});
    personPart(out, legwear, box, hips, {0, 0, 0}, {0.30f * B, 0.14f, 0.20f * B});
    glm::mat4 chest = joint(hips, {0.0f, H * 0.14f, 0.0f}, 0.0f, 0.0f, -swing * 0.06f);
    personPart(out, base, tpr, chest, {0, -H * 0.02f, 0}, {0.37f * B, H * 0.19f, 0.235f * B});
    personPart(out, base, box, chest, {0, H * 0.035f, 0}, {0.355f * B, H * 0.085f, 0.225f * B});
    personPart(out, base, tpr, chest, {0, -H * 0.11f, 0}, {0.46f * B, H * 0.20f, 0.34f * B});  // coat skirt
    personPart(out, lit, box, chest, {0.09f * B, 0.03f, -0.118f * B}, {0.05f, 0.02f, 0.012f});  // badge

    // Shoulders and collar, and a neck long enough to reach the head.
    personPart(out, base, tpr, chest, {0, H * 0.10f, 0}, {0.27f * B, 0.055f, 0.245f * B});
    Look neckMat = skin;
    neckMat.tint = p.skin * 0.74f;
    personPart(out, neckMat, cyl, chest, {0, H * 0.145f, 0}, {0.094f, H * 0.085f, 0.094f});

    // The head: a slow drift plus an occasional glance.
    const f32 glanceT = std::fmod(t * 0.13f + p.phase, 1.0f);
    const f32 glanceWindow = glanceT < 0.16f ? glanceT / 0.16f : 0.0f;
    const f32 glance = glanceWindow * glanceWindow * (3.0f - 2.0f * glanceWindow);
    const f32 headYaw = std::sin(t * 0.29f) * 0.10f + glance * (hash01(static_cast<u32>(i) * 977u) * 1.1f - 0.55f);
    const f32 headPitch = std::sin(t * 0.19f + 1.3f) * 0.05f;
    glm::mat4 head = glm::translate(chest, glm::vec3(0.0f, H * 0.208f, 0.0f));
    head = glm::rotate(head, headYaw, glm::vec3(0, 1, 0));
    head = glm::rotate(head, headPitch, glm::vec3(1, 0, 0));
    head = glm::rotate(head, std::sin(t * 0.37f) * 0.05f, glm::vec3(0, 0, 1));

    const f32 hw = 0.166f * headScale, hh = 0.212f * headScale, hd = 0.196f * headScale;
    const f32 hx = hw * 0.5f, hy = hh * 0.5f, hz = hd * 0.5f;
    personPart(out, skin, sph, head, {0, 0, 0}, {hw, hh, hd});
    personPart(out, skin, tpr, head, {0, -hy * 0.50f, -hz * 0.10f}, {hw * 0.92f, hh * 0.30f, hd * 0.84f},
               {180.0f, 0, 0});  // the jaw
    personPart(out, shade, box, head, {0, hy * 0.30f, -hz * 0.78f}, {hw * 0.60f, hh * 0.05f, hd * 0.16f});  // brow
    for (int side = -1; side <= 1; side += 2) {
      const f32 sx = static_cast<f32>(side) * hx * 0.44f;
      personPart(out, shade, sph, head, {sx, hy * 0.10f, -hz * 0.76f}, {hw * 0.24f, hh * 0.10f, hd * 0.12f});  // socket
      personPart(out, sclera, sph, head, {sx, hy * 0.10f, -hz * 0.84f}, {hw * 0.17f, hh * 0.066f, hd * 0.09f});
      personPart(out, pupil, sph, head, {sx, hy * 0.10f, -hz * 0.90f}, {hw * 0.105f, hh * 0.060f, hd * 0.06f});
      personPart(out, skin, sph, head, {static_cast<f32>(side) * hx * 0.94f, -hy * 0.04f, hz * 0.14f},
                 {hw * 0.11f, hh * 0.20f, hd * 0.16f});  // ear
    }
    personPart(out, skin, tpr, head, {0, -hy * 0.10f, -hz * 0.82f}, {hw * 0.17f, hd * 0.20f, hh * 0.24f},
               {-90.0f, 0, 0});  // nose
    personPart(out, shade, box, head, {0, -hy * 0.52f, -hz * 0.80f}, {hw * 0.26f, hh * 0.030f, hd * 0.06f});  // mouth

    // Hair: four styles, so a room is not a room of clones.
    switch (p.hairStyle) {
      case 1:  // cropped
        personPart(out, hairMat, sph, head, {0, hy * 0.16f, hz * 0.10f}, {hw * 1.03f, hh * 0.86f, hd * 1.01f});
        break;
      case 2:  // tied back
        personPart(out, hairMat, sph, head, {0, hy * 0.26f, hz * 0.16f}, {hw * 1.10f, hh * 0.82f, hd * 1.04f});
        personPart(out, hairMat, tpr, head, {0, -hy * 0.30f, hz * 0.82f}, {hw * 0.34f, hh * 0.62f, hd * 0.30f},
                   {180.0f, 0, 0});
        break;
      case 3:  // under a cap
        personPart(out, base, sph, head, {0, hy * 0.30f, hz * 0.08f}, {hw * 1.08f, hh * 0.72f, hd * 1.05f});
        personPart(out, base, box, head, {0, hy * 0.36f, -hz * 0.74f}, {hw * 0.92f, hh * 0.05f, hd * 0.36f});
        break;
      default:  // short
        personPart(out, hairMat, sph, head, {0, hy * 0.24f, hz * 0.12f}, {hw * 1.05f, hh * 0.88f, hd * 1.03f});
        break;
    }

    // Limbs. A posture overrides the swing for someone standing still.
    for (int side = -1; side <= 1; side += 2) {
      const auto sd = static_cast<f32>(side);
      const f32 leg = swing * sd;
      f32 shoulderPitch = -leg * 0.55f;
      f32 shoulderRoll = sd * 0.07f;
      f32 elbowBend = 0.22f + std::max(0.0f, leg) * 0.4f;
      f32 forearmYaw = 0.0f;
      if (!walking) {
        switch (p.posture) {
          case Posture::ArmsCrossed:
            shoulderPitch = 0.10f;
            shoulderRoll = sd * 0.28f;
            elbowBend = 1.46f;
            forearmYaw = -sd * 0.95f;
            break;
          case Posture::HandsBehindBack:
            shoulderPitch = 0.42f;
            shoulderRoll = sd * 0.05f;
            elbowBend = 1.32f;
            forearmYaw = -sd * 0.78f;
            break;
          case Posture::HandOnHip:
            if (side < 0) {  // one hand only
              shoulderPitch = 0.06f;
              shoulderRoll = sd * 0.44f;
              elbowBend = 1.38f;
              forearmYaw = -sd * 0.72f;
            }
            break;
          case Posture::Neutral:
          default:
            shoulderRoll = sd * (0.09f + weightShift * 0.6f);
            break;
        }
      }
      glm::mat4 shoulder = joint(chest, {sd * 0.205f * B, H * 0.075f, 0.0f}, shoulderPitch, 0.0f, shoulderRoll);
      personPart(out, base, tpr, shoulder, {0, -H * 0.075f, 0}, {0.108f * B, H * 0.16f, 0.108f * B});
      glm::mat4 elbow = joint(shoulder, {0, -H * 0.155f, 0}, elbowBend);
      if (forearmYaw != 0.0f) elbow = glm::rotate(elbow, forearmYaw, glm::vec3(0, 0, 1));
      personPart(out, base, tpr, elbow, {0, -H * 0.07f, 0}, {0.092f * B, H * 0.15f, 0.092f * B});
      personPart(out, skin, sph, elbow, {0, -H * 0.152f, 0}, {0.082f, 0.098f, 0.075f});  // hand

      glm::mat4 hip = joint(hips, {sd * 0.095f * B, -H * 0.02f, 0.0f}, leg * 0.9f);
      personPart(out, legwear, tpr, hip, {0, -H * 0.11f, 0}, {0.138f * B, H * 0.22f, 0.138f * B});
      glm::mat4 knee = joint(hip, {0, -H * 0.22f, 0}, std::max(0.0f, -leg) * 1.5f + 0.04f);
      personPart(out, legwear, tpr, knee, {0, -H * 0.11f, 0}, {0.117f * B, H * 0.22f, 0.117f * B});
      Look boot = base;
      boot.tint = p.trousers * 0.55f;
      boot.roughness = 0.55f;
      personPart(out, boot, box, knee, {0, -H * 0.205f, -0.045f}, {0.115f, 0.062f, 0.26f});
    }
  }
}

// ============================================================ the other players

glm::vec3 operativeColour(u64 id) noexcept {
  const f32 hue = static_cast<f32>(id % 360) / 360.0f;
  auto ch = [hue](f32 o) {
    const f32 x = std::fabs(std::fmod(hue * 6.0f + o, 6.0f) - 3.0f) - 1.0f;
    return std::clamp(x, 0.0f, 1.0f);
  };
  return glm::mix(glm::vec3(0.42f), glm::vec3(ch(0.0f), ch(4.0f), ch(2.0f)), 0.55f);
}

// AEGIS BARRIER's armour round the parts out[from, to): a see-through
// copy of each part (a unit box or sphere, scaled and turned in place) a
// little bigger than it, its light added to what is behind it, so the whole
// reads as a suit of light in the body's own shape; a fine lit line along
// each box's edges, like plate seams; and, while it climbs, a ring of light
// round the body where it has got to, the parts it is passing burning.
static void appendAegisShell(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes, usize from,
                             usize to, const OperativeLook& op) {
  constexpr f32 kBodyHeight = 1.85f;  // feet to the top of the helmet
  constexpr f32 kInflate = 0.045f;    // metres the shell stands off each part
  const render::MeshHandle box = meshes.box;
  const bool climbing = op.aegis < 1.0f;
  const f32 edgeAt = op.aegis * kBodyHeight;
  auto glow = [&](f32 strength) {
    render::Material m{.type = MaterialType::Emissive, .baseColourFactor = glm::vec4(op.aegisTint, 1.0f)};
    m.emissiveFactor = op.aegisTint * strength;
    m.doubleSided = true;
    return m;
  };
  std::vector<render::MeshInstance> shell;
  auto add = [&](render::MeshHandle mesh, const glm::mat4& t, f32 strength) {
    shell.push_back({.mesh = mesh, .material = glow(strength), .transform = t, .castsShadow = false, .glow = true});
  };
  // A lit line from a to b, `wide` thick.
  auto bar = [&](glm::vec3 a, glm::vec3 b, f32 wide, f32 strength) {
    const glm::vec3 d = b - a;
    const f32 len = glm::length(d);
    if (len < 1e-4f || wide <= 1e-4f) return;
    const glm::vec3 x = d / len;
    const glm::vec3 any = std::abs(x.y) < 0.9f ? glm::vec3(0, 1, 0) : glm::vec3(1, 0, 0);
    const glm::vec3 z = glm::normalize(glm::cross(x, any));
    const glm::vec3 y = glm::cross(z, x);
    glm::mat4 t(1.0f);
    t[0] = glm::vec4(x * (len + wide), 0.0f);
    t[1] = glm::vec4(y * wide, 0.0f);
    t[2] = glm::vec4(z * wide, 0.0f);
    t[3] = glm::vec4((a + b) * 0.5f, 1.0f);
    add(box, t, strength);
  };
  const f32 flare = std::clamp(op.aegisGlow, 0.2f, 3.0f);
  for (usize i = from; i < to && i < out.size(); ++i) {
    const glm::mat4& m = out[i].transform;
    const glm::vec3 c(m[3]);
    const f32 h = c.y - op.feet.y;
    if (h > edgeAt + 0.04f) continue;  // not reached yet
    // What the climbing edge is passing burns; what it has passed settles.
    const f32 near = climbing ? std::clamp(1.0f - std::abs(h - edgeAt) / 0.25f, 0.0f, 1.0f) : 0.0f;
    const f32 shimmer = 0.8f + 0.2f * std::sin(op.aegisTime * 6.0f + static_cast<f32>(i) * 1.7f);
    glm::vec3 ax(m[0]), ay(m[1]), az(m[2]);
    auto grow = [](glm::vec3 v) {
      const f32 l = glm::length(v);
      return l > 1e-5f ? v * ((l + 2.0f * kInflate) / l) : v;
    };
    ax = grow(ax);
    ay = grow(ay);
    az = grow(az);
    glm::mat4 skin(1.0f);
    skin[0] = glm::vec4(ax, 0.0f);
    skin[1] = glm::vec4(ay, 0.0f);
    skin[2] = glm::vec4(az, 0.0f);
    skin[3] = glm::vec4(c, 1.0f);
    // The see-through skin (both its faces add, so this is half of it).
    add(out[i].mesh, skin, (0.07f + 0.35f * near) * flare * shimmer);
    if (out[i].mesh == meshes.sphere) continue;
    // The seams: a box's twelve edges, fine.
    auto corner = [&](f32 sx, f32 sy, f32 sz) { return c + (ax * sx + ay * sy + az * sz) * 0.5f; };
    const f32 wide = 0.0035f + 0.006f * near;
    const f32 strength = (0.9f + 3.0f * near) * flare;
    for (int a = -1; a <= 1; a += 2) {
      for (int b = -1; b <= 1; b += 2) {
        const f32 fa = static_cast<f32>(a), fb = static_cast<f32>(b);
        bar(corner(-1, fa, fb), corner(1, fa, fb), wide, strength);
        bar(corner(fa, -1, fb), corner(fa, 1, fb), wide, strength);
        bar(corner(fa, fb, -1), corner(fa, fb, 1), wide, strength);
      }
    }
  }
  // Held, a faint ring of light keeps passing up the body, so it reads as
  // alive; climbing, the ring is where the armour has got to, bright.
  const f32 ringAt = climbing ? edgeAt : std::fmod(op.aegisTime * 0.55f, 1.0f) * kBodyHeight;
  if (op.aegis > 0.0f) {
    const f32 ringWide = climbing ? 0.012f : 0.0045f * std::min(1.0f, flare + 0.3f);
    const f32 ringLit = climbing ? 5.0f : 2.0f * flare;
    const glm::vec3 centre = op.feet + glm::vec3(0.0f, ringAt, 0.0f);
    const glm::vec3 fwd(std::cos(op.yaw), 0.0f, std::sin(op.yaw));
    const glm::vec3 side(-fwd.z, 0.0f, fwd.x);
    const f32 across = ringAt > 1.55f ? 0.22f : 0.36f, deep = ringAt > 1.55f ? 0.2f : 0.26f;
    constexpr int kSegs = 28;
    for (int k = 0; k < kSegs; ++k) {
      const f32 t0 = 6.2831853f * static_cast<f32>(k) / kSegs, t1 = 6.2831853f * static_cast<f32>(k + 1) / kSegs;
      bar(centre + side * (std::cos(t0) * across) + fwd * (std::sin(t0) * deep),
          centre + side * (std::cos(t1) * across) + fwd * (std::sin(t1) * deep), ringWide, ringLit);
    }
  }
  out.insert(out.end(), shell.begin(), shell.end());
}

void appendOperative(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes, const OperativeLook& op) {
  const render::MeshHandle box = meshes.box, sph = meshes.sphere;
  glm::mat4 root = glm::translate(glm::mat4(1.0f), op.feet);
  // Erebus Cradle turns its rig by -(yaw + 90 degrees): front (-z) along the look.
  root = glm::rotate(root, -(op.yaw + glm::radians(90.0f)), glm::vec3(0, 1, 0));
  if (op.daggers && !op.downed) root = glm::rotate(root, glm::radians(-9.0f), glm::vec3(1, 0, 0));  // leaning in
  if (op.downed) {
    root = glm::translate(root, glm::vec3(0, 0.25f, 0));
    root = glm::rotate(root, glm::radians(-82.0f), glm::vec3(1, 0, 0));
  }

  Look plate{.type = MaterialType::Armour, .tint = op.tint, .metallic = 0.7f, .roughness = 0.35f, .wear = 0.6f};
  Look under = plate;
  under.tint = glm::vec3(0.10f, 0.11f, 0.13f);
  under.metallic = 0.2f;
  under.roughness = 0.7f;
  Look lit = plate;
  lit.type = MaterialType::Emissive;
  lit.emissive = op.light;
  lit.emissiveIntensity = 2.2f;
  lit.castShadow = false;
  if (op.ghost > 0.0f) {
    // PHASE STEP's after-image: every part one fading glow, casting nothing.
    const Look glow{.type = MaterialType::Emissive, .tint = op.bladeGlow, .emissive = op.bladeGlow,
                    .emissiveIntensity = 2.5f * op.ghost, .castShadow = false};
    plate = under = lit = glow;
  }

  const usize bodyFrom = out.size();  // AEGIS BARRIER's armour goes round what follows, up to the gun
  const f32 swing = std::sin(op.walk) * 28.0f;
  // Legs, hinged at the hip so they swing.
  for (int s = -1; s <= 1; s += 2) {
    glm::mat4 hip = glm::translate(root, glm::vec3(0.13f * static_cast<f32>(s), 0.92f, 0.0f));
    hip = glm::rotate(hip, glm::radians(swing * static_cast<f32>(s)), glm::vec3(1, 0, 0));
    part(out, under, box, hip, {0, -0.25f, 0}, {0, 0, 0}, {0.17f, 0.50f, 0.19f});
    part(out, plate, box, hip, {0, -0.66f, -0.02f}, {0, 0, 0}, {0.16f, 0.42f, 0.20f});
    part(out, plate, box, hip, {0, -0.20f, -0.10f}, {0, 0, 0}, {0.14f, 0.22f, 0.04f});  // thigh plate
    part(out, under, box, hip, {0, -0.89f, -0.05f}, {0, 0, 0}, {0.17f, 0.08f, 0.28f});  // boot
  }
  // Torso, chest plate, the light strip across it, and the pack.
  part(out, under, box, root, {0, 1.02f, 0}, {0, 0, 0}, {0.40f, 0.22f, 0.24f});
  part(out, plate, box, root, {0, 1.30f, 0}, {0, 0, 0}, {0.46f, 0.40f, 0.28f});
  part(out, lit, box, root, {0, 1.36f, -0.145f}, {0, 0, 0}, {0.30f, 0.035f, 0.01f});
  part(out, under, box, root, {0, 1.30f, 0.20f}, {0, 0, 0}, {0.32f, 0.36f, 0.14f});
  for (int s = -1; s <= 1; s += 2) {
    part(out, plate, sph, root, {0.29f * static_cast<f32>(s), 1.47f, 0}, {0, 0, 0}, {0.20f, 0.17f, 0.22f});  // shoulders
  }
  // Head and visor, tilted with where they look.
  const f32 pitchDeg = glm::degrees(op.pitch);
  glm::mat4 neck = glm::translate(root, glm::vec3(0, 1.62f, 0));
  neck = glm::rotate(neck, glm::radians(std::clamp(pitchDeg, -60.0f, 60.0f) * 0.5f), glm::vec3(1, 0, 0));
  part(out, plate, sph, neck, {0, 0.12f, 0}, {0, 0, 0}, {0.26f, 0.28f, 0.27f});
  Look visor = lit;
  visor.emissiveIntensity = 1.4f;
  part(out, visor, box, neck, {0, 0.13f, -0.12f}, {0, 0, 0}, {0.20f, 0.07f, 0.05f});
  // What they wear over the plates (OperativeLook::armour). An after-image
  // is a plain glow, so it keeps whatever it was made of.
  if (op.ghost <= 0.0f && op.armour > 0) {
    const Look cloth{.type = MaterialType::Textured, .tint = {0.24f, 0.25f, 0.22f}, .metallic = 0.0f, .roughness = 0.92f};
    const Look strap{.type = MaterialType::Textured, .tint = {0.33f, 0.21f, 0.12f}, .metallic = 0.0f, .roughness = 0.7f};
    switch (op.armour) {
      case 1:  // SCOUT RIG: straps across the chest, pouches on the belt and thighs
        part(out, strap, box, root, {0, 1.30f, -0.15f}, {0, 0, 38.0f}, {0.05f, 0.52f, 0.015f});
        part(out, strap, box, root, {0, 0.93f, 0}, {0, 0, 0}, {0.44f, 0.06f, 0.27f});  // the belt
        for (int s = -1; s <= 1; s += 2) {
          const f32 side = static_cast<f32>(s);
          part(out, strap, box, root, {0.13f * side, 0.93f, -0.15f}, {0, 0, 0}, {0.09f, 0.10f, 0.06f});
          part(out, strap, box, root, {0.23f * side, 0.74f, -0.03f}, {0, 0, 0}, {0.06f, 0.13f, 0.13f});
        }
        break;
      case 2:  // RANGER WEAVE: a hood over the helmet, a scarf, a cloth over the chest
        part(out, cloth, sph, neck, {0, 0.15f, 0.045f}, {0, 0, 0}, {0.30f, 0.31f, 0.27f});
        part(out, cloth, box, root, {0, 1.56f, 0.01f}, {0, 0, 0}, {0.36f, 0.08f, 0.31f});
        part(out, cloth, box, root, {0.09f, 1.36f, 0.18f}, {6.0f, 0, 0}, {0.11f, 0.36f, 0.03f});  // its tail, down the back
        part(out, cloth, box, root, {0, 1.20f, -0.135f}, {0, 0, 0}, {0.42f, 0.30f, 0.02f});
        break;
      case 3:  // HEAVY PLATE: great shoulders, a thicker chest, a collar, knee plates
        for (int s = -1; s <= 1; s += 2) {
          const f32 side = static_cast<f32>(s);
          part(out, plate, sph, root, {0.33f * side, 1.50f, 0}, {0, 0, 0}, {0.27f, 0.22f, 0.29f});
          part(out, plate, box, root, {0.13f * side, 0.50f, -0.12f}, {0, 0, 0}, {0.16f, 0.14f, 0.05f});
        }
        part(out, plate, box, root, {0, 1.31f, -0.03f}, {0, 0, 0}, {0.52f, 0.42f, 0.30f});
        part(out, plate, box, root, {0, 1.57f, 0}, {0, 0, 0}, {0.38f, 0.09f, 0.32f});
        part(out, lit, box, root, {0, 1.36f, -0.185f}, {0, 0, 0}, {0.30f, 0.035f, 0.01f});  // the strip, on the new plate
        break;
      case 4: {  // FIELD PLATE: a sealed air pack on the back, its hoses to the helmet, a chest lamp
        for (int s = -1; s <= 1; s += 2) {
          const f32 side = static_cast<f32>(s);
          part(out, plate, box, root, {0.09f * side, 1.30f, 0.30f}, {0, 0, 0}, {0.13f, 0.38f, 0.13f});
          part(out, plate, sph, root, {0.09f * side, 1.50f, 0.30f}, {0, 0, 0}, {0.13f, 0.08f, 0.13f});
          part(out, under, box, root, {0.13f * side, 1.62f, 0.17f}, {-40.0f, 0, 0}, {0.03f, 0.03f, 0.20f});  // a hose
        }
        Look lamp = lit;
        lamp.emissive = glm::vec3(1.0f, 0.95f, 0.85f);
        lamp.emissiveIntensity = 3.0f;
        part(out, lamp, sph, root, {0.13f, 1.42f, -0.16f}, {0, 0, 0}, {0.06f, 0.06f, 0.04f});
        break;
      }
      default: break;
    }
  }
  if (op.daggers) {
    // PHASE STEP: no gun, a dagger in each hand: a wrapped grip and pommel,
    // a steel guard, a steel blade narrowing to its point and a rune lit
    // along its spine. A slash sweeps both arms across the body, the left a
    // beat behind the right; between slashes they are held low and out,
    // blades forward. (A turn of + is to the figure's left, its front being
    // -z; its right is +x.)
    Look grip = under;
    Look steel = plate;
    Look rune = lit;
    rune.emissive = op.bladeGlow;
    rune.emissiveIntensity = op.ghost > 0.0f ? lit.emissiveIntensity : 2.4f;
    if (op.ghost <= 0.0f) {
      grip = {.type = MaterialType::Textured, .tint = {0.05f, 0.04f, 0.04f}, .metallic = 0.0f, .roughness = 0.8f};
      steel = {.type = MaterialType::Textured, .tint = {0.72f, 0.73f, 0.76f}, .metallic = 1.0f, .roughness = 0.18f};
    }
    Look guard = steel;
    if (op.ghost <= 0.0f) {
      guard.tint = {0.30f, 0.29f, 0.32f};
      guard.roughness = 0.35f;
    }
    for (int s = -1; s <= 1; s += 2) {
      const f32 side = static_cast<f32>(s);
      f32 turn = -25.0f * side, lift = -35.0f;
      if (op.slash >= 0.0f) {
        const f32 k = std::clamp((op.slash - (s < 0 ? 0.15f : 0.0f)) / 0.85f, 0.0f, 1.0f);
        const f32 e = k * k * (3.0f - 2.0f * k);
        turn = side * std::lerp(-75.0f, 55.0f, e);
        lift = std::lerp(-5.0f, -15.0f, e);
      }
      glm::mat4 shoulder = glm::translate(root, glm::vec3(0.27f * side, 1.40f, -0.02f));
      shoulder = glm::rotate(shoulder, glm::radians(turn), glm::vec3(0, 1, 0));
      shoulder = glm::rotate(shoulder, glm::radians(lift), glm::vec3(1, 0, 0));
      part(out, under, box, shoulder, {0, 0, -0.14f}, {0, 0, 0}, {0.10f, 0.10f, 0.28f});   // the upper arm
      part(out, plate, sph, shoulder, {0, 0, -0.29f}, {0, 0, 0}, {0.10f, 0.10f, 0.10f});   // the elbow
      part(out, plate, box, shoulder, {0, 0, -0.42f}, {0, 0, 0}, {0.085f, 0.085f, 0.24f}); // the forearm, plated
      part(out, under, sph, shoulder, {0, 0, -0.55f}, {0, 0, 0}, {0.075f, 0.07f, 0.08f});  // the fist
      part(out, grip, box, shoulder, {0, 0, -0.56f}, {0, 0, 0}, {0.032f, 0.032f, 0.11f});  // the grip
      part(out, guard, sph, shoulder, {0, 0, -0.495f}, {0, 0, 0}, {0.04f, 0.04f, 0.04f});  // the pommel
      part(out, guard, box, shoulder, {0, 0, -0.62f}, {0, 0, 0}, {0.13f, 0.022f, 0.028f}); // the guard
      part(out, steel, box, shoulder, {0, 0, -0.71f}, {0, 0, 0}, {0.011f, 0.055f, 0.16f}); // the blade, broad
      part(out, steel, box, shoulder, {0, 0, -0.86f}, {0, 0, 0}, {0.009f, 0.042f, 0.15f}); // narrower
      part(out, steel, box, shoulder, {0, 0, -0.98f}, {0, 0, 0}, {0.007f, 0.024f, 0.10f}); // to the point
      part(out, steel, box, shoulder, {0, 0, -1.045f}, {0, 0, 0}, {0.005f, 0.01f, 0.04f});
      part(out, rune, box, shoulder, {0, 0.006f, -0.82f}, {0, 0, 0}, {0.013f, 0.006f, 0.30f});  // the rune
    }
    return;
  }
  // Arms up at the gun, which points where they aim.
  glm::mat4 aim = glm::translate(root, glm::vec3(0, 1.36f, 0));
  aim = glm::rotate(aim, glm::radians(std::clamp(pitchDeg, -80.0f, 80.0f)), glm::vec3(1, 0, 0));
  for (int s = -1; s <= 1; s += 2) {
    part(out, under, box, aim, {0.20f * static_cast<f32>(s), -0.04f, -0.22f}, {0, 0, 0}, {0.09f, 0.09f, 0.40f});
  }
  if (op.aegis > 0.0f) appendAegisShell(out, meshes, bodyFrom, out.size(), op);
  // The gun: its silhouette from its shape, its colours from its look.
  const erebus::WeaponDef* wd = op.weapon;
  std::string shape = wd != nullptr ? wd->shape : std::string("rifle");
  if (wd != nullptr && shape.empty()) shape = wd->projectileSpeed > 0.0f ? "launcher" : wd->magSize <= 14 ? "pistol" : "rifle";
  const bool big = shape == "launcher" || shape == "lmg" || shape == "grenade";
  const f32 len = shape == "sniper" ? 1.05f : big ? 0.95f : shape == "pistol" ? 0.30f
                  : shape == "shotgun" ? 0.80f : shape == "smg" ? 0.55f : 0.72f;
  Look gun = under;
  gun.tint = wd != nullptr ? wd->look.body : glm::vec3(0.18f, 0.19f, 0.21f);
  gun.metallic = wd != nullptr ? wd->look.metallic : 0.85f;
  gun.roughness = wd != nullptr ? wd->look.roughness : 0.3f;
  const f32 thick = big ? 0.15f : 0.09f;
  part(out, gun, box, aim, {0.08f, -0.02f, -0.30f - len * 0.5f}, {0, 0, 0}, {thick, thick * 1.3f, len});
  if (wd != nullptr) {
    Look trim = gun;
    trim.tint = wd->look.trim;
    part(out, trim, box, aim, {0.08f, -0.02f - thick * 0.7f, -0.34f}, {0, 0, 0}, {thick * 0.8f, thick * 1.4f, 0.12f});
    Look accent = lit;
    accent.emissive = wd->look.accent;
    accent.emissiveIntensity = 1.6f;
    part(out, accent, box, aim, {0.08f, -0.02f + thick * 0.68f, -0.30f - len * 0.5f}, {0, 0, 0},
         {thick * 0.5f, 0.015f, len * 0.6f});
    if (wd->look.optic > 0) {
      part(out, trim, box, aim, {0.08f, -0.02f + thick * 0.95f, -0.40f}, {0, 0, 0}, {0.05f, 0.05f, 0.16f});
    }
  }
  if (op.fired > 0.0f) {
    Look flash = lit;
    flash.emissive = glm::vec3(1.0f, 0.75f, 0.35f);
    flash.emissiveIntensity = 7.0f;
    part(out, flash, sph, aim, {0.08f, -0.02f, -0.32f - len}, {0, 0, 0}, {0.16f, 0.16f, 0.22f});
  }
}

namespace {
// clang-format off
constexpr Paint kPaints[] = {
    {"bone",     "BONE",      {0.78f, 0.75f, 0.68f}},
    {"gunmetal", "GUNMETAL",  {0.30f, 0.32f, 0.36f}},
    {"cobalt",   "COBALT",    {0.16f, 0.30f, 0.62f}},
    {"crimson",  "CRIMSON",   {0.58f, 0.10f, 0.12f}},
    {"olive",    "OLIVE",     {0.34f, 0.38f, 0.20f}},
    {"sand",     "SAND",      {0.70f, 0.58f, 0.38f}},
    {"violet",   "VIOLET",    {0.38f, 0.20f, 0.55f}},
    {"ember",    "EMBER",     {0.80f, 0.40f, 0.12f}},
    {"teal",     "TEAL",      {0.12f, 0.48f, 0.48f}},
    {"onyx",     "ONYX",      {0.09f, 0.09f, 0.10f}},
};
// clang-format on
}  // namespace

std::span<const Paint> paints() { return kPaints; }

glm::vec3 paintColour(std::string_view id) noexcept {
  for (const Paint& p : kPaints) {
    if (p.id == id) return p.colour;
  }
  return glm::vec3(0.0f);
}

u8 armourStyle(std::string_view armourId) noexcept {
  if (armourId == "scout_rig") return 1;
  if (armourId == "ranger_weave") return 2;
  if (armourId == "heavy_plate") return 3;
  if (armourId == "field_plate") return 4;
  return 0;
}

}  // namespace playground::app
