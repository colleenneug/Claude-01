// =============================================================================
//  ViewModel.cpp — the gun in your hands (ViewModel.h), part for part as
//  ../cpp/src/Game.cpp collectViewmodel builds it.
// =============================================================================

#include "ViewModel.h"

#include "GunModels.h"

#include "playground/render/Primitives.h"

#include <algorithm>
#include <cstdint>
#include <cmath>

#include <glm/ext/matrix_transform.hpp>
#include <glm/geometric.hpp>
#include <glm/trigonometric.hpp>

namespace playground::app {

Status ViewModelMeshes::create(render::Renderer& renderer) {
  auto b = renderer.createMesh(render::erebusWinding(render::box(1.0f, 1.0f, 1.0f)), "viewmodel box");
  if (!b) return tl::unexpected(std::move(b.error()));
  box = *b;
  auto c = renderer.createMesh(render::erebusWinding(render::cylinder(0.5f, 0.5f, 1.0f, 10)), "viewmodel cylinder");
  if (!c) return tl::unexpected(std::move(c.error()));
  cylinder = *c;
  auto t = renderer.createMesh(render::erebusWinding(render::cylinder(0.36f, 0.5f, 1.0f, 10)), "viewmodel taper");
  if (!t) return tl::unexpected(std::move(t.error()));
  taper = *t;
  auto s = renderer.createMesh(render::erebusWinding(render::sphere(0.5f, 10, 8)), "viewmodel sphere");
  if (!s) return tl::unexpected(std::move(s.error()));
  sphere = *s;
  return {};
}

void ViewModelMeshes::destroy(render::Renderer& renderer) {
  for (render::MeshHandle* h : {&box, &cylinder, &taper, &sphere}) {
    if (h->valid()) renderer.destroyMesh(*h);
    *h = {};
  }
}

namespace {

// A long gun on the hip: right, down and forward of the eye, its turn in
// toward the middle, its tip up toward the crosshair and its cant.
constexpr float kHipRight = 0.15f, kHipDown = -0.18f, kHipForward = 0.6f, kHipYaw = 0.1f, kHipTip = 0.18f,
                kHipCant = -0.25f;

using game::erebus::GunOffset;
using game::erebus::GunShape;
using game::erebus::Hold;

constexpr f32 kPi = 3.14159265f;

// A small repeatable noise in -1..1 (arcs that flicker rather than crawl).
f32 jitter(u32 a, u32 b) noexcept {
  u32 h = a * 0x9E3779B1u ^ (b + 0x7F4A7C15u) * 0x85EBCA77u;
  h ^= h >> 15;
  h *= 0x2C1B3C6Du;
  h ^= h >> 12;
  return static_cast<f32>(h & 0xFFFFu) / 32767.5f - 1.0f;
}

// Moved by `o` (gun units, times `scale`), turned about `pivot`.
glm::mat4 offsetBy(const glm::mat4& m, const GunOffset& o, glm::vec3 pivot, f32 scale) {
  glm::mat4 r = glm::translate(m, (o.move + pivot) * scale);
  if (o.tilt.y != 0.0f) r = glm::rotate(r, o.tilt.y, glm::vec3(0.0f, 1.0f, 0.0f));
  if (o.tilt.x != 0.0f) r = glm::rotate(r, o.tilt.x, glm::vec3(1.0f, 0.0f, 0.0f));
  if (o.tilt.z != 0.0f) r = glm::rotate(r, o.tilt.z, glm::vec3(0.0f, 0.0f, 1.0f));
  return glm::translate(r, -pivot * scale);
}

glm::vec3 point(const glm::mat4& m, glm::vec3 p) { return glm::vec3(m * glm::vec4(p, 1.0f)); }
glm::vec3 direction(const glm::mat4& m, glm::vec3 d) { return glm::normalize(glm::vec3(m * glm::vec4(d, 0.0f))); }

}  // namespace

void appendViewModel(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes,
                     const game::erebus::WeaponDef& weapon, const ViewModelPose& pose, ViewModelOut* result) {
  const GunShape shape = game::erebus::gunShape(weapon);
  const bool isPistol = shape == GunShape::Pistol;

  // Where it sits, in the camera's own frame: right of centre, below the
  // crosshair, far enough forward to clear the near plane. Aiming pulls it
  // to the middle and closer to the eye, which is what "down the sights"
  // means when the sights are geometry rather than an overlay. A sidearm
  // rides higher and closer in, the way a pistol is actually held.
  // Low enough that you look down onto the gun and the hands on it, not
  // along it from behind the stock. A launcher rides high on the shoulder,
  // out to the side, so the tube does not fill the view.
  const bool isLauncher = shape == GunShape::Launcher;
  const float aim = pose.aim;
  float right = glm::mix(isPistol ? 0.12f : isLauncher ? 0.215f : kHipRight, isLauncher ? 0.1f : 0.0f, aim);
  float down = glm::mix(isPistol ? -0.14f : isLauncher ? -0.075f : kHipDown, isPistol ? -0.085f : isLauncher ? -0.03f : -0.066f, aim);
  float fwd = glm::mix(isPistol ? 0.48f : isLauncher ? 0.6f : kHipForward, isPistol ? 0.60f : 0.74f, aim);

  // Walk bob, halved while aiming, and sway.
  float bobAmp = (1.0f - aim * 0.6f) * std::min(1.0f, pose.bobAmount);
  right += std::sin(pose.bob) * 0.012f * bobAmp + pose.sway.x;
  down += std::fabs(std::cos(pose.bob)) * 0.010f * bobAmp + pose.sway.y;

  const glm::vec3 origin = pose.eye + pose.right * right + pose.up * down + pose.forward * fwd;

  // Yawed a few degrees inward when hipfired, so what you see is the gun's
  // inboard side rather than its right flank; aiming straightens it.
  float yaw = glm::mix(isLauncher ? 0.05f : kHipYaw, 0.0f, aim);
  // Tipped up toward the crosshair from low on the hip: the stock drops
  // away below the frame and you see down onto the top of the gun.
  const float tip = glm::mix(isLauncher ? 0.02f : kHipTip, 0.0f, aim);
  glm::vec3 f = glm::normalize(pose.forward - pose.right * yaw + pose.up * tip);
  glm::vec3 r = glm::normalize(glm::cross(f, pose.up));
  glm::vec3 u = glm::cross(r, f);
  {
    // Canted a little, top to the right, so the right side of the gun and
    // the hand on its grip turn toward you.
    const float cant = glm::mix(isLauncher ? 0.0f : kHipCant, 0.0f, aim);
    const glm::vec3 r0 = r, u0 = u;
    r = r0 * std::cos(cant) - u0 * std::sin(cant);
    u = u0 * std::cos(cant) + r0 * std::sin(cant);
  }

  // Column-major: x = right, y = up, z = *backwards*, because a part placed
  // at +z in this frame should sit nearer the eye, matching how the rest of
  // the project treats -z as forward.
  glm::mat4 base(1.0f);
  base[0] = glm::vec4(r, 0.0f);
  base[1] = glm::vec4(u, 0.0f);
  base[2] = glm::vec4(-f, 0.0f);
  base[3] = glm::vec4(origin, 1.0f);

  // One scale for the whole gun, so its size is a single number to tune
  // rather than thirty. A sidearm is a smaller object, not a smaller rifle.
  const float S = isPistol ? 0.92f : isLauncher ? 0.8f : 1.18f;

  // Everything that moves the whole gun (the kick, the sprint, the swap, the
  // dry fire, the reload's tilt and a pump's or bolt's jostle), turned about
  // the hand on the grip.
  GunOffset total = pose.motion;
  if (pose.reloading) total += pose.reload.gun;
  total += pose.cycle.gun;
  const glm::vec3 gripPivot = isPistol ? glm::vec3(0.0f, -0.06f, 0.06f) : glm::vec3(0.0f, -0.04f, 0.07f);
  const glm::mat4 rig = offsetBy(base, total, gripPivot, S);

  // ---- its look. Every weapon has a colour scheme and a set of fittings of
  // its own: the maker decides the family (Kourou Arms is drab, Halcyon is
  // white and gold, salvage is rust and cyan), and the weapon's id picks the
  // shade, the trim, the accent light, the muzzle, the optic, the magazine
  // and the stock inside it. Two guns of the same kind from the same maker
  // still never look the same.
  const game::erebus::WeaponLook& look = weapon.look;

  render::Material baseMat{.type = render::MaterialType::Armour,
                           .baseColourFactor = glm::vec4(look.body, 1.0f),
                           .metallicFactor = look.metallic,
                           .roughnessFactor = look.roughness,
                           .wear = 0.8f,
                           .anisotropy = 0.3f};
  // Nothing in your hands should cast a shadow across the world: it is two
  // hand-spans from the eye, so its shadow would be a black wall over half
  // the frame.
  render::Material trim = baseMat;
  trim.baseColourFactor = glm::vec4(look.trim, 1.0f);
  trim.metallicFactor = 0.35f;
  trim.roughnessFactor = 0.7f;

  render::Material lit = baseMat;
  lit.type = render::MaterialType::Emissive;
  lit.baseColourFactor = glm::vec4(look.accent, 1.0f);
  lit.emissiveFactor = look.accent * (pose.primed ? 3.4f : 1.5f);

  render::Material brass = trim;
  brass.type = render::MaterialType::Armour;
  brass.baseColourFactor = glm::vec4(0.78f, 0.58f, 0.26f, 1.0f);
  brass.metallicFactor = 1.0f;
  brass.roughnessFactor = 0.3f;

  // Which part of the gun is being built: the frame it hangs from.
  const glm::mat4* cur = &rig;
  // With a model gun the boxes of the gun itself are not drawn; what goes
  // round it (a round on its way in, the muzzle flash) still is.
  const bool boxesHidden = pose.model != nullptr;
  bool extras = false;
  auto piece = [&](const render::Material& src, render::MeshHandle mesh, glm::vec3 at,
                   glm::vec3 size, glm::vec3 eulerDeg = glm::vec3(0.0f)) {
    if (boxesHidden && !extras) return;
    glm::mat4 m = glm::translate(*cur, at * S);
    if (eulerDeg.y != 0.0f) m = glm::rotate(m, glm::radians(eulerDeg.y), glm::vec3(0.0f, 1.0f, 0.0f));
    if (eulerDeg.x != 0.0f) m = glm::rotate(m, glm::radians(eulerDeg.x), glm::vec3(1.0f, 0.0f, 0.0f));
    if (eulerDeg.z != 0.0f) m = glm::rotate(m, glm::radians(eulerDeg.z), glm::vec3(0.0f, 0.0f, 1.0f));
    out.push_back({.mesh = mesh, .material = src, .transform = glm::scale(m, size * S), .castsShadow = false});
  };
  // A cylinder (or taper) from a to b in the current frame, `wide` across.
  auto rod = [&](const render::Material& src, render::MeshHandle mesh, glm::vec3 a, glm::vec3 b, f32 wide) {
    if (boxesHidden && !extras) return;
    const glm::vec3 d = b - a;
    const f32 len = glm::length(d);
    if (len < 1e-5f) return;
    const glm::vec3 y = d / len;
    const glm::vec3 any = std::fabs(y.y) < 0.9f ? glm::vec3(0.0f, 1.0f, 0.0f) : glm::vec3(1.0f, 0.0f, 0.0f);
    const glm::vec3 x = glm::normalize(glm::cross(any, y));
    const glm::vec3 z = glm::cross(x, y);
    glm::mat4 t(1.0f);
    t[0] = glm::vec4(x * wide, 0.0f);
    t[1] = glm::vec4(y * len, 0.0f);
    t[2] = glm::vec4(z * wide, 0.0f);
    t[3] = glm::vec4((a + b) * 0.5f, 1.0f);
    out.push_back({.mesh = mesh, .material = src, .transform = *cur * glm::scale(glm::mat4(1.0f), glm::vec3(S)) * t,
                   .castsShadow = false});
  };

  // ---- what moves on its own.
  const game::erebus::ReloadPose& rl = pose.reload;
  const game::erebus::CyclePose& cy = pose.cycle;
  const bool dry = pose.ammo <= 0 && !pose.reloading;
  // The slide, the pump, a sniper's bolt, a charging handle: 0 home .. 1 back.
  f32 handle = pose.reloading ? rl.bolt : 0.0f;
  f32 slide = pose.reloading ? rl.bolt : (dry ? 1.0f : cy.bolt);
  // The bolt carrier behind the port: back with each shot, held open on an
  // empty gun until the reload's rack (or its bolt release) sends it home.
  f32 carrier = dry ? 1.0f : cy.bolt;
  if (pose.reloading) carrier = pose.ammo <= 0 && handle <= 0.0f ? 1.0f : handle;
  const f32 lift = pose.reloading ? rl.lift : cy.lift;
  const f32 cover = pose.reloading ? rl.cover : 0.0f;
  const f32 charge = pose.reloading ? rl.charge : cy.charge;
  const glm::mat4 slideRig = glm::translate(rig, glm::vec3(0.0f, 0.0f, (isPistol ? 0.045f : 0.06f) * slide * S));
  const glm::mat4 handleRig = glm::translate(rig, glm::vec3(0.0f, 0.0f, 0.06f * handle * S));
  const glm::mat4 carrierRig = glm::translate(rig, glm::vec3(0.0f, 0.0f, 0.032f * carrier * S));
  const glm::vec3 seat = game::erebus::magSeat(shape);
  const glm::mat4 magRig = offsetBy(rig, {.move = pose.reloading ? rl.magMove : glm::vec3(0.0f),
                                          .tilt = {pose.reloading ? rl.magTilt : 0.0f, 0.0f, 0.0f}},
                                    seat, S);
  const bool magShown = !pose.reloading || rl.magShown;
  const f32 tumble = rl.dropMove.y * -2.4f;
  const glm::mat4 dropRig = offsetBy(rig, {.move = rl.dropMove, .tilt = {tumble, 0.0f, tumble * 0.6f}}, seat, S);

  // Where the muzzle is: the flash comes out of it and a muzzle device goes
  // on it. Set by each silhouette below.
  float muzzleZ = -0.380f;
  glm::vec3 port{0.034f, 0.012f, 0.0f};
  bool fitMuzzle = true, fitOptic = true, fitUnder = true;

  // The magazine (or cell), drawn in its own frame so it can leave the gun.
  auto magazine = [&]() {
    if (isPistol) {
      piece(baseMat, meshes.box, {0.0f, look.mag == 2 ? -0.100f : -0.075f, 0.052f},
            {0.032f, look.mag == 2 ? 0.150f : 0.096f, 0.040f}, {18.0f, 0.0f, 0.0f});
      piece(trim, meshes.box, {0.0f, look.mag == 2 ? -0.172f : -0.121f, 0.068f}, {0.038f, 0.010f, 0.046f}, {18.0f, 0.0f, 0.0f});
    } else if (shape == GunShape::Smg) {
      piece(trim, meshes.box, {0.0f, -0.070f, 0.066f}, {0.038f, 0.130f, 0.046f}, {12.0f, 0.0f, 0.0f});
      piece(baseMat, meshes.box, {0.0f, -0.133f, 0.080f}, {0.042f, 0.010f, 0.050f}, {12.0f, 0.0f, 0.0f});
    } else if (shape == GunShape::Lmg) {
      piece(trim, meshes.box, {-0.010f, -0.080f, -0.020f}, {0.090f, 0.100f, 0.110f});
      piece(lit, meshes.box, {-0.056f, -0.080f, -0.020f}, {0.003f, 0.030f, 0.060f});
      piece(baseMat, meshes.box, {-0.010f, -0.132f, -0.020f}, {0.094f, 0.008f, 0.114f});
    } else if (shape == GunShape::Induction) {
      // A cell: a lit core between two caps, brighter as it charges.
      render::Material core = lit;
      core.emissiveFactor = look.accent * (0.4f + 2.6f * charge);
      piece(trim, meshes.cylinder, {0.0f, -0.050f, -0.004f}, {0.044f, 0.012f, 0.044f});
      piece(core, meshes.cylinder, {0.0f, -0.072f, -0.004f}, {0.034f, 0.034f, 0.034f});
      piece(trim, meshes.cylinder, {0.0f, -0.093f, -0.004f}, {0.046f, 0.012f, 0.046f});
    } else if (look.mag == 2 && shape != GunShape::Sniper) {
      piece(trim, meshes.cylinder, {0.0f, -0.080f, -0.012f}, {0.110f, 0.050f, 0.110f}, {0.0f, 0.0f, 90.0f});  // drum
      piece(baseMat, meshes.box, {0.0f, -0.040f, -0.008f}, {0.036f, 0.030f, 0.050f});
    } else if (look.mag == 1 && shape != GunShape::Sniper) {
      piece(trim, meshes.box, {0.0f, -0.050f, -0.004f}, {0.040f, 0.070f, 0.060f}, {-14.0f, 0.0f, 0.0f});
      piece(trim, meshes.box, {0.0f, -0.098f, 0.010f}, {0.040f, 0.050f, 0.058f}, {-30.0f, 0.0f, 0.0f});  // curved
    } else {
      piece(trim, meshes.box, {0.0f, -0.052f, -0.012f}, {0.040f, 0.090f, 0.062f}, {-8.0f, 0.0f, 0.0f});
      piece(baseMat, meshes.box, {0.0f, -0.097f, -0.006f}, {0.044f, 0.008f, 0.066f}, {-8.0f, 0.0f, 0.0f});
    }
  };
  auto magazines = [&]() {
    if (game::erebus::loadsSingly(shape)) return;
    if (magShown) {
      cur = &magRig;
      magazine();
    }
    if (pose.reloading && rl.dropShown) {
      cur = &dropRig;
      magazine();
    }
    cur = &rig;
  };

  if (isPistol) {
    // A sidearm is a slide, a grip and almost nothing else: short, blunt,
    // no stock and no rail. Held higher and closer than a rifle, which is
    // most of why it reads as a pistol before you have looked at its shape.
    cur = &slideRig;
    piece(baseMat, meshes.box, {0.0f, 0.0f, -0.030f}, {0.050f, 0.062f, 0.185f});      // slide
    if (look.slideCuts) {
      for (int i = 0; i < 3; i++) {
        piece(lit, meshes.box, {0.026f, 0.010f, -0.090f + static_cast<float>(i) * 0.024f}, {0.003f, 0.020f, 0.008f});
      }
    }
    for (int i = 0; i < 4; i++) {  // the grip serrations at the back of the slide
      piece(trim, meshes.box, {0.0255f, 0.008f, 0.038f + static_cast<float>(i) * 0.008f}, {0.002f, 0.034f, 0.004f});
    }
    piece(lit, meshes.box, {0.0f, 0.034f, 0.058f}, {0.016f, 0.006f, 0.012f});      // rear sight
    piece(baseMat, meshes.box, {0.0f, 0.034f, -0.100f}, {0.008f, 0.020f, 0.008f});    // front sight
    cur = &rig;
    piece(trim, meshes.box, {0.0f, -0.030f, -0.030f}, {0.044f, 0.030f, 0.160f});   // frame
    piece(trim, meshes.box, {0.0f, -0.082f, 0.052f}, {0.042f, 0.110f, 0.055f}, {18.0f, 0.0f, 0.0f});  // grip
    piece(trim, meshes.box, {0.0f, -0.024f, 0.010f}, {0.030f, 0.022f, 0.048f});    // trigger guard
    // The barrel, which shows bare when the slide is back.
    piece(baseMat, meshes.cylinder, {0.0f, -0.004f, -0.06f}, {0.022f, 0.17f, 0.022f}, {90.0f, 0.0f, 0.0f});
    piece(baseMat, meshes.cylinder, {0.0f, -0.004f, -0.128f}, {0.024f, 0.060f, 0.024f}, {90.0f, 0.0f, 0.0f});  // muzzle
    magazines();
    muzzleZ = -0.155f;
    port = {0.026f, 0.02f, -0.02f};
    fitOptic = look.optic == 1;   // only a red dot fits a slide
    fitUnder = false;
  } else if (shape == GunShape::Launcher) {
    // A tube on your shoulder: the fat launch tube, a grip and a trigger
    // under it, a sight box on the side, and the blast cone at the back.
    piece(baseMat, meshes.cylinder, {0.0f, 0.020f, -0.120f}, {0.140f, 0.640f, 0.140f}, {90.0f, 0.0f, 0.0f});
    piece(trim, meshes.cylinder, {0.0f, 0.020f, -0.440f}, {0.158f, 0.040f, 0.158f}, {90.0f, 0.0f, 0.0f});   // muzzle ring
    piece(trim, meshes.taper, {0.0f, 0.020f, 0.240f}, {0.150f, 0.120f, 0.150f}, {-90.0f, 0.0f, 0.0f});   // blast cone
    piece(trim, meshes.box, {0.0f, -0.090f, 0.040f}, {0.040f, 0.100f, 0.050f}, {14.0f, 0.0f, 0.0f});   // grip
    piece(trim, meshes.box, {0.0f, -0.080f, -0.180f}, {0.036f, 0.090f, 0.044f}, {6.0f, 0.0f, 0.0f});   // fore grip
    piece(baseMat, meshes.box, {0.085f, 0.060f, -0.060f}, {0.050f, 0.060f, 0.120f});              // sight box
    piece(lit, meshes.box, {0.085f, 0.060f, 0.002f}, {0.034f, 0.030f, 0.004f});
    for (int i = 0; i < 3; i++) {
      piece(lit, meshes.cylinder, {0.0f, 0.020f, -0.300f + static_cast<float>(i) * 0.16f}, {0.146f, 0.010f, 0.146f}, {90.0f, 0.0f, 0.0f});
    }
    // The rocket's nose in the mouth of the tube, when there is one in it.
    if (pose.ammo > 0 || (pose.reloading && rl.roundsIn > 0)) {
      piece(trim, meshes.taper, {0.0f, 0.020f, -0.425f}, {0.11f, 0.05f, 0.11f}, {-90.0f, 0.0f, 0.0f});
      piece(lit, meshes.sphere, {0.0f, 0.020f, -0.452f}, glm::vec3(0.03f));
    }
    muzzleZ = -0.460f;
    fitMuzzle = fitOptic = fitUnder = false;
  } else {
    // Shared across the long guns: a receiver, a pistol grip, a magazine and
    // a stock. What changes is the barrel and what hangs off it, and each
    // gun's own fittings.
    const bool heavy = shape == GunShape::Lmg || shape == GunShape::Sniper;
    piece(baseMat, meshes.box, {0.0f, 0.0f, 0.0f}, {heavy ? 0.074f : 0.062f, heavy ? 0.080f : 0.070f, 0.230f});  // receiver
    piece(trim, meshes.box, {0.0f, -0.058f, 0.072f}, {0.044f, 0.088f, 0.050f}, {14.0f, 0.0f, 0.0f});// grip
    // The ejection port, the bolt carrier behind it, which runs back with
    // each shot (and stays back on an empty gun).
    if (shape != GunShape::Sniper && shape != GunShape::Grenade && shape != GunShape::Induction) {
      piece(trim, meshes.box, {heavy ? 0.0375f : 0.0315f, 0.012f, -0.004f}, {0.002f, 0.022f, 0.05f});
      cur = &carrierRig;
      piece(baseMat, meshes.box, {heavy ? 0.037f : 0.031f, 0.012f, -0.004f},
            {0.003f, 0.016f, 0.042f});
      cur = &rig;
    }
    // The charging handle at the back of the receiver.
    if (shape != GunShape::Sniper && shape != GunShape::Grenade && shape != GunShape::Smg && shape != GunShape::Shotgun) {
      cur = &handleRig;
      piece(trim, meshes.box, {0.0f, 0.042f, 0.108f}, {0.016f, 0.010f, 0.03f});
      piece(trim, meshes.box, {0.0f, 0.042f, 0.124f}, {0.05f, 0.010f, 0.010f});
      cur = &rig;
    }
    magazines();
    // the stock: solid, a skeleton frame, or a stub
    if (look.stock == 1) {
      piece(trim, meshes.box, {0.0f, 0.016f, 0.150f}, {0.016f, 0.016f, 0.110f});
      piece(trim, meshes.box, {0.0f, -0.034f, 0.150f}, {0.016f, 0.016f, 0.110f}, {-10.0f, 0.0f, 0.0f});
      piece(trim, meshes.box, {0.0f, -0.010f, 0.204f}, {0.040f, 0.070f, 0.016f});
    } else if (look.stock == 2) {
      piece(trim, meshes.box, {0.0f, -0.004f, 0.120f}, {0.044f, 0.054f, 0.050f});
    } else {
      piece(trim, meshes.box, {0.0f, -0.004f, 0.138f}, {0.040f, 0.052f, 0.086f});
    }
    if (shape != GunShape::Lmg) piece(baseMat, meshes.box, {0.0f, 0.046f, -0.020f}, {0.026f, 0.016f, 0.150f});  // top rail
    // a painted band round the receiver, on the ones that carry one
    if (look.band) piece(trim, meshes.box, {0.0f, 0.0f, -0.060f}, {0.066f, 0.074f, 0.022f});

    switch (shape) {
      case GunShape::Shotgun: {
        // A fat bore, a second tube under it, and a pump you can see.
        piece(baseMat, meshes.cylinder, {0.0f, 0.004f, -0.230f}, {0.052f, 0.240f, 0.052f}, {90.0f, 0.0f, 0.0f});
        piece(baseMat, meshes.cylinder, {0.0f, -0.040f, -0.200f}, {0.036f, 0.180f, 0.036f}, {90.0f, 0.0f, 0.0f});
        cur = &slideRig;
        piece(trim, meshes.box, {0.0f, -0.040f, -0.150f}, {0.056f, 0.052f, 0.070f});
        for (int i = 0; i < 4; i++) {  // the pump's ribs
          piece(baseMat, meshes.box, {0.0f, -0.066f, -0.176f + static_cast<float>(i) * 0.017f}, {0.05f, 0.004f, 0.006f});
        }
        cur = &rig;
        // the loading port under the receiver
        piece(trim, meshes.box, {0.0f, -0.036f, -0.03f}, {0.03f, 0.004f, 0.06f});
        piece(lit, meshes.cylinder, {0.0f, 0.004f, -0.352f}, {0.034f, 0.008f, 0.034f}, {90.0f, 0.0f, 0.0f});
        muzzleZ = -0.360f;
        port = {0.032f, 0.008f, -0.01f};
        fitUnder = false;
        break;
      }

      case GunShape::Induction: {
        // A long thin barrel through a stack of induction rings, lit between
        // them, each coming up in turn as a fresh cell charges.
        piece(baseMat, meshes.taper, {0.0f, 0.008f, -0.300f}, {0.030f, 0.380f, 0.030f}, {90.0f, 0.0f, 0.0f});
        for (int i = 0; i < 3; i++) {
          float z = -0.190f - static_cast<float>(i) * 0.085f;
          const f32 ringLit = std::clamp(charge * 3.0f - static_cast<f32>(i), 0.0f, 1.0f);
          render::Material ring = lit;
          ring.emissiveFactor = look.accent * ((pose.primed ? 3.4f : 1.5f) * (0.08f + 0.92f * ringLit) + 3.0f * ringLit * (1.0f - ringLit));
          piece(trim, meshes.cylinder, {0.0f, 0.008f, z}, {0.070f, 0.018f, 0.070f}, {90.0f, 0.0f, 0.0f});
          piece(ring, meshes.cylinder, {0.0f, 0.008f, z - 0.030f}, {0.050f, 0.010f, 0.050f}, {90.0f, 0.0f, 0.0f});
        }
        piece(lit, meshes.box, {0.0f, 0.046f, 0.040f}, {0.020f, 0.008f, 0.090f});
        // The cell's well under the receiver.
        piece(trim, meshes.box, {0.0f, -0.036f, -0.004f}, {0.054f, 0.012f, 0.056f});
        // Arcs crackling between the rings and over the fresh cell.
        const f32 arcs = pose.reloading ? rl.arcs : 0.0f;
        if (arcs > 0.01f) {
          render::Material bolt = lit;
          bolt.baseColourFactor = glm::vec4(glm::mix(look.accent, glm::vec3(1.0f), 0.5f), 1.0f);
          bolt.emissiveFactor = glm::mix(look.accent, glm::vec3(1.0f), 0.5f) * (9.0f * arcs);
          const u32 tick = static_cast<u32>(pose.time * 24.0f);
          for (u32 a = 0; a < 4; ++a) {
            const f32 z0 = -0.16f - 0.085f * static_cast<f32>(a % 3u);
            glm::vec3 p0{jitter(tick, a) * 0.02f, 0.008f + 0.03f * jitter(tick, a + 9u), z0};
            for (u32 seg = 0; seg < 3; ++seg) {
              const glm::vec3 p1 = p0 + glm::vec3(jitter(tick, a * 7u + seg) * 0.02f, jitter(tick + 3u, a * 5u + seg) * 0.02f,
                                                  -0.03f);
              rod(bolt, meshes.box, p0, p1, 0.003f);
              p0 = p1;
            }
          }
          for (u32 a = 0; a < 3; ++a) {  // down to the cell
            const glm::vec3 p0{0.0f, -0.03f, -0.004f};
            const glm::vec3 p1 = p0 + glm::vec3(jitter(tick, a + 40u) * 0.04f, -0.03f - 0.02f * std::fabs(jitter(tick, a + 50u)),
                                                jitter(tick, a + 60u) * 0.03f);
            rod(bolt, meshes.box, p0, p1, 0.0025f);
          }
        }
        muzzleZ = -0.500f;
        fitMuzzle = false;
        break;
      }

      case GunShape::Smg:
        // Short and stubby, with the magazine through the grip and a folding
        // stock that is barely there. Nothing in front of the hand.
        piece(baseMat, meshes.cylinder, {0.0f, 0.004f, -0.150f}, {0.034f, 0.150f, 0.034f}, {90.0f, 0.0f, 0.0f});
        piece(baseMat, meshes.box, {0.0f, -0.028f, -0.120f}, {0.044f, 0.038f, 0.090f});   // fore grip
        piece(lit, meshes.box, {0.0f, 0.046f, 0.030f}, {0.016f, 0.008f, 0.050f});
        // The cocking tube on the left, its handle back in the reload.
        piece(trim, meshes.cylinder, {-0.034f, 0.02f, -0.08f}, {0.016f, 0.09f, 0.016f}, {90.0f, 0.0f, 0.0f});
        cur = &handleRig;
        piece(trim, meshes.box, {-0.046f, 0.02f, -0.07f}, {0.016f, 0.008f, 0.008f});
        cur = &rig;
        muzzleZ = -0.230f;
        fitUnder = false;
        break;

      case GunShape::Marksman:
        // Long barrel, a bipod folded under it, and a scope you can see the
        // tube of — the one gun whose silhouette says "range" on its own.
        piece(baseMat, meshes.taper, {0.0f, 0.006f, -0.330f}, {0.026f, 0.420f, 0.026f}, {90.0f, 0.0f, 0.0f});
        piece(trim, meshes.box, {0.0f, -0.034f, -0.250f}, {0.028f, 0.020f, 0.150f});
        piece(baseMat, meshes.cylinder, {0.0f, 0.086f, -0.040f}, {0.058f, 0.230f, 0.058f}, {90.0f, 0.0f, 0.0f});  // scope
        piece(baseMat, meshes.cylinder, {0.0f, 0.086f, -0.160f}, {0.070f, 0.040f, 0.070f}, {90.0f, 0.0f, 0.0f});  // objective
        piece(lit, meshes.cylinder, {0.0f, 0.086f, 0.078f}, {0.040f, 0.008f, 0.040f}, {90.0f, 0.0f, 0.0f});    // eyepiece
        muzzleZ = -0.545f;
        fitOptic = fitUnder = false;
        break;

      case GunShape::Sniper: {
        // The longest thing in the armoury: a heavy fluted barrel, a brake on
        // the end, a bolt you can see, a big scope and a bipod down.
        piece(baseMat, meshes.cylinder, {0.0f, 0.006f, -0.380f}, {0.034f, 0.520f, 0.034f}, {90.0f, 0.0f, 0.0f});
        for (int i = 0; i < 4; i++) {
          piece(trim, meshes.box, {0.0f, 0.006f, -0.220f - static_cast<float>(i) * 0.090f}, {0.040f, 0.008f, 0.040f});
        }
        piece(trim, meshes.box, {0.0f, 0.006f, -0.650f}, {0.060f, 0.034f, 0.050f});           // brake
        piece(baseMat, meshes.cylinder, {0.0f, 0.100f, -0.030f}, {0.070f, 0.300f, 0.070f}, {90.0f, 0.0f, 0.0f}); // scope
        piece(baseMat, meshes.cylinder, {0.0f, 0.100f, -0.190f}, {0.090f, 0.050f, 0.090f}, {90.0f, 0.0f, 0.0f}); // objective
        piece(lit, meshes.cylinder, {0.0f, 0.100f, 0.122f}, {0.050f, 0.008f, 0.050f}, {90.0f, 0.0f, 0.0f});   // eyepiece
        piece(trim, meshes.box, {0.0f, 0.072f, -0.030f}, {0.030f, 0.030f, 0.060f});           // turret
        // The bolt: it lifts and runs back with the right hand.
        glm::mat4 boltRig = glm::translate(rig, glm::vec3(0.0f, 0.0f, 0.08f * slide * S));
        boltRig = offsetBy(boltRig, {.tilt = {0.0f, 0.0f, 1.2f * lift}}, glm::vec3(0.0f, 0.02f, 0.04f), S);
        cur = &boltRig;
        piece(baseMat, meshes.cylinder, {0.010f, 0.020f, 0.040f}, {0.034f, 0.05f, 0.034f}, {90.0f, 0.0f, 0.0f}); // bolt body
        piece(baseMat, meshes.cylinder, {0.050f, 0.020f, 0.040f}, {0.016f, 0.050f, 0.016f}, {0.0f, 0.0f, 90.0f}); // handle
        piece(baseMat, meshes.sphere, {0.078f, 0.020f, 0.040f}, glm::vec3(0.022f));
        cur = &rig;
        piece(trim, meshes.box, {-0.016f, -0.070f, -0.420f}, {0.010f, 0.110f, 0.010f}, {0.0f, 0.0f, -14.0f});  // bipod
        piece(trim, meshes.box, {0.016f, -0.070f, -0.420f}, {0.010f, 0.110f, 0.010f}, {0.0f, 0.0f, 14.0f});
        muzzleZ = -0.680f;
        port = {0.04f, 0.024f, 0.0f};
        fitMuzzle = fitOptic = fitUnder = false;
        break;
      }

      case GunShape::Lmg: {
        // A heavy barrel in a slotted shroud, a carry handle, a box of belt
        // on the side, a feed cover that opens for the reload, and a bipod
        // folded under the front.
        piece(baseMat, meshes.cylinder, {0.0f, 0.006f, -0.260f}, {0.036f, 0.300f, 0.036f}, {90.0f, 0.0f, 0.0f});
        piece(trim, meshes.box, {0.0f, 0.006f, -0.230f}, {0.060f, 0.060f, 0.200f});           // shroud
        for (int i = 0; i < 4; i++) {
          piece(lit, meshes.box, {0.031f, 0.006f, -0.300f + static_cast<float>(i) * 0.045f}, {0.003f, 0.030f, 0.018f});
        }
        piece(baseMat, meshes.box, {0.040f, 0.010f, -0.020f}, {0.030f, 0.020f, 0.060f});           // feed tray
        const glm::mat4 coverRig = offsetBy(rig, {.tilt = {1.15f * cover, 0.0f, 0.0f}}, glm::vec3(0.0f, 0.05f, 0.06f), S);
        cur = &coverRig;
        piece(baseMat, meshes.box, {0.0f, 0.047f, -0.02f}, {0.07f, 0.014f, 0.15f});           // feed cover
        piece(lit, meshes.box, {0.0f, 0.055f, -0.02f}, {0.012f, 0.004f, 0.11f});
        piece(baseMat, meshes.box, {0.0f, 0.080f, -0.020f}, {0.020f, 0.016f, 0.120f});           // carry handle
        piece(baseMat, meshes.box, {0.0f, 0.062f, -0.070f}, {0.016f, 0.036f, 0.012f});
        piece(baseMat, meshes.box, {0.0f, 0.062f, 0.030f}, {0.016f, 0.036f, 0.012f});
        cur = &rig;
        // The belt from the box up onto the tray, when the box is on.
        if (!pose.reloading || (rl.magMove == glm::vec3(0.0f) && magShown && rl.cover < 0.5f)) {
          for (int i = 0; i < 5; ++i) {
            const f32 k = static_cast<f32>(i) / 4.0f;
            const glm::vec3 at = glm::mix(glm::vec3(0.03f, -0.034f, -0.02f), glm::vec3(0.05f, 0.012f, -0.02f), k);
            piece(brass, meshes.cylinder, at, {0.008f, 0.03f, 0.008f}, {0.0f, 0.0f, 90.0f});
          }
        }
        piece(trim, meshes.box, {0.0f, -0.040f, -0.360f}, {0.040f, 0.016f, 0.090f});          // bipod, folded
        muzzleZ = -0.440f;
        port = {0.04f, 0.004f, 0.0f};
        fitUnder = false;
        break;
      }

      case GunShape::Grenade: {
        // A short fat barrel off a revolving drum, a ladder sight on top. The
        // drum swings out for the reload and turns a chamber with each shot.
        piece(baseMat, meshes.cylinder, {0.0f, 0.004f, -0.230f}, {0.070f, 0.200f, 0.070f}, {90.0f, 0.0f, 0.0f});
        piece(trim, meshes.cylinder, {0.0f, 0.004f, -0.330f}, {0.082f, 0.020f, 0.082f}, {90.0f, 0.0f, 0.0f});
        piece(baseMat, meshes.box, {0.0f, 0.070f, -0.160f}, {0.040f, 0.050f, 0.012f});           // ladder sight
        piece(lit, meshes.box, {0.0f, 0.092f, -0.160f}, {0.030f, 0.006f, 0.008f});
        piece(trim, meshes.box, {0.0f, -0.050f, -0.200f}, {0.036f, 0.080f, 0.040f}, {8.0f, 0.0f, 0.0f}); // fore grip
        const glm::vec3 drumAt{0.0f, -0.010f, -0.040f};
        const f32 spin = cy.drum * (kPi / 3.0f);
        glm::mat4 drumRig = glm::translate(rig, glm::vec3(-0.075f * cover, 0.0f, 0.01f * cover) * S);
        drumRig = offsetBy(drumRig, {.tilt = {0.0f, 0.0f, spin}}, drumAt, S);
        cur = &drumRig;
        piece(trim, meshes.cylinder, drumAt, {0.150f, 0.110f, 0.150f}, {90.0f, 0.0f, 0.0f}); // revolving drum
        const i32 filled = std::clamp(pose.reloading ? pose.ammo + rl.roundsIn : pose.ammo, 0, 6);
        for (int i = 0; i < 6; i++) {
          const float a = static_cast<float>(i) / 6.0f * 6.2831853f + kPi * 0.5f;
          const glm::vec3 c{std::cos(a) * 0.050f, -0.010f + std::sin(a) * 0.050f, -0.040f};
          piece(baseMat, meshes.cylinder, c, {0.030f, 0.114f, 0.030f}, {90.0f, 0.0f, 0.0f});
          if (i < filled) piece(brass, meshes.cylinder, c + glm::vec3(0.0f, 0.0f, 0.058f), {0.026f, 0.006f, 0.026f}, {90.0f, 0.0f, 0.0f});
        }
        cur = &rig;
        muzzleZ = -0.345f;
        fitMuzzle = fitOptic = fitUnder = false;
        break;
      }

      case GunShape::Carbine:
      case GunShape::Rifle:
      default:
        // A slim barrel inside a suppressor can for the quiet one; a plain
        // barrel and a gas block for the service rifle.
        piece(baseMat, meshes.cylinder, {0.0f, 0.006f, -0.190f}, {0.026f, 0.190f, 0.026f}, {90.0f, 0.0f, 0.0f});
        if (shape == GunShape::Carbine) {
          piece(trim, meshes.cylinder, {0.0f, 0.006f, -0.300f}, {0.048f, 0.150f, 0.048f}, {90.0f, 0.0f, 0.0f});
          fitMuzzle = false;
        } else {
          piece(baseMat, meshes.cylinder, {0.0f, 0.006f, -0.300f}, {0.030f, 0.160f, 0.030f}, {90.0f, 0.0f, 0.0f});
          piece(baseMat, meshes.box, {0.0f, 0.030f, -0.210f}, {0.030f, 0.034f, 0.055f});
        }
        piece(trim, meshes.box, {0.0f, -0.030f, -0.170f}, {0.034f, 0.030f, 0.120f});
        piece(lit, meshes.box, {0.0f, 0.046f, 0.030f}, {0.016f, 0.008f, 0.060f});
        muzzleZ = -0.380f;
        break;
    }
  }

  // ---- the fittings. The muzzle device, the optic and whatever hangs under
  // the front: each gun's own, from its look.
  if (fitMuzzle && look.muzzle != 0) {
    if (look.muzzle == 1) {          // a brake: a block with ports
      piece(trim, meshes.box, {0.0f, 0.006f, muzzleZ - 0.020f}, {0.050f, 0.034f, 0.050f});
      piece(lit, meshes.box, {0.0f, 0.006f, muzzleZ - 0.020f}, {0.052f, 0.006f, 0.010f});
      muzzleZ -= 0.045f;
    } else if (look.muzzle == 2) {   // a suppressor can
      piece(trim, meshes.cylinder, {0.0f, 0.006f, muzzleZ - 0.070f}, {0.046f, 0.140f, 0.046f}, {90.0f, 0.0f, 0.0f});
      muzzleZ -= 0.140f;
    } else {                         // a flash hider: a short cone
      piece(baseMat, meshes.taper, {0.0f, 0.006f, muzzleZ - 0.025f}, {0.040f, 0.050f, 0.040f}, {-90.0f, 0.0f, 0.0f});
      muzzleZ -= 0.050f;
    }
  }
  if (fitOptic && look.optic != 0) {
    // A pistol's red dot rides the slide.
    if (isPistol) cur = &slideRig;
    const float y = isPistol ? 0.050f : 0.074f;
    const float z = isPistol ? -0.010f : 0.000f;
    if (look.optic == 1) {           // a red dot: a small box and its lens
      piece(baseMat, meshes.box, {0.0f, y, z}, {0.030f, 0.030f, 0.040f});
      piece(lit, meshes.box, {0.0f, y + 0.004f, z + 0.021f}, {0.016f, 0.014f, 0.002f});
    } else if (look.optic == 2) {    // a holographic sight: an open window
      piece(baseMat, meshes.box, {0.0f, y - 0.010f, z}, {0.040f, 0.012f, 0.060f});
      piece(baseMat, meshes.box, {-0.019f, y + 0.012f, z - 0.020f}, {0.004f, 0.036f, 0.020f});
      piece(baseMat, meshes.box, {0.019f, y + 0.012f, z - 0.020f}, {0.004f, 0.036f, 0.020f});
      piece(baseMat, meshes.box, {0.0f, y + 0.030f, z - 0.020f}, {0.040f, 0.004f, 0.020f});
      piece(lit, meshes.box, {0.0f, y + 0.012f, z - 0.022f}, {0.006f, 0.006f, 0.002f});
    } else {                         // a short scope
      piece(baseMat, meshes.cylinder, {0.0f, y + 0.010f, z - 0.010f}, {0.044f, 0.150f, 0.044f}, {90.0f, 0.0f, 0.0f});
      piece(lit, meshes.cylinder, {0.0f, y + 0.010f, z + 0.066f}, {0.030f, 0.006f, 0.030f}, {90.0f, 0.0f, 0.0f});
    }
    cur = &rig;
  } else if (!isPistol && shape != GunShape::Marksman && shape != GunShape::Sniper && shape != GunShape::Launcher) {
    // Iron sights, so aiming has something to line up.
    piece(baseMat, meshes.box, {0.0f, 0.070f, -0.120f}, {0.010f, 0.030f, 0.010f});
    piece(lit, meshes.box, {0.0f, 0.072f, 0.058f}, {0.026f, 0.008f, 0.010f});
  }
  if (fitUnder) {
    if (look.under == 1) {           // a vertical fore grip
      piece(trim, meshes.box, {0.0f, -0.075f, -0.200f}, {0.030f, 0.080f, 0.032f}, {6.0f, 0.0f, 0.0f});
    } else if (look.under == 2) {    // a laser on the side, lit at the front
      piece(baseMat, meshes.box, {0.040f, -0.004f, -0.180f}, {0.020f, 0.024f, 0.060f});
      piece(lit, meshes.box, {0.040f, -0.004f, -0.212f}, {0.012f, 0.012f, 0.004f});
    }
  }

  extras = true;

  // ---- the model gun, if there is one: placed so its grip is where the
  // right hand holds and its muzzle where the boxes' muzzle was, and its
  // parts moved as the boxes' parts would have been.
  glm::vec3 leftShift{0.0f};  // how far the left hand moves to the model's fore-end
  if (boxesHidden && result != nullptr) {
    const GunModel& gm = *pose.model;
    const engine::Skeleton& sk = gm.model->skeleton();
    // The palm on the grip: below and behind the trigger.
    const glm::vec3 gripModel = gm.trigger + glm::vec3(0.0f, -0.045f, -0.03f);
    const glm::vec3 gripRig = game::erebus::rightRest(shape).palm * S;
    const glm::vec3 muzzleRig = glm::vec3(0.0f, 0.006f, muzzleZ) * S;
    const f32 modelLength = gm.muzzle.z - gripModel.z;
    const f32 rigLength = gripRig.z - muzzleRig.z;
    const f32 k = modelLength > 0.05f && rigLength > 0.02f ? rigLength / modelLength : S;
    // The model's +z is its muzzle and +x its left; the rig's +z is back
    // toward the eye and +x right: half a turn about up.
    const glm::mat4 fit = glm::translate(glm::mat4(1.0f), gripRig) * glm::scale(glm::mat4(1.0f), glm::vec3(k)) *
                          glm::rotate(glm::mat4(1.0f), kPi, glm::vec3(0.0f, 1.0f, 0.0f)) *
                          glm::translate(glm::mat4(1.0f), -gripModel);
    result->modelUsed = true;
    result->modelTransform = rig * fit;
    result->modelScale = k;
    // A move in the rig (already times S) as a move in the model's metres.
    const auto toModel = [&](glm::vec3 rigMove) { return glm::vec3(-rigMove.x, rigMove.y, -rigMove.z) / k; };
    engine::Pose& gp = result->modelPose;
    gp = engine::restPose(sk);
    moveNode(gp, sk, gm.rest, gm.slide, toModel(glm::vec3(0.0f, 0.0f, (isPistol ? 0.045f : 0.06f) * slide * S)));
    moveNode(gp, sk, gm.rest, gm.pump, toModel(glm::vec3(0.0f, 0.0f, 0.06f * slide * S)));
    moveNode(gp, sk, gm.rest, gm.bolt, toModel(glm::vec3(0.0f, 0.0f, 0.032f * std::max(carrier, handle) * S)));
    if (gm.mag >= 0) {
      if (!magShown) {
        hideNode(gp, gm.mag);
      } else if (pose.reloading) {
        moveNode(gp, sk, gm.rest, gm.mag, toModel(rl.magMove * S));
        turnNode(gp, sk, gm.rest, gm.mag, glm::vec3(1.0f, 0.0f, 0.0f), -rl.magTilt);  // the rig's x is the model's -x
      }
    }
    turnNode(gp, sk, gm.rest, gm.triggerNode, glm::vec3(1.0f, 0.0f, 0.0f), (pose.trigger - 0.38f) * 0.6f);
    turnNode(gp, sk, gm.rest, gm.hammer, glm::vec3(1.0f, 0.0f, 0.0f), -0.6f * slide);
    turnNode(gp, sk, gm.rest, gm.cover, glm::vec3(1.0f, 0.0f, 0.0f), -1.15f * cover);
    if (gm.cylinder >= 0) turnNode(gp, sk, gm.rest, gm.cylinder, glm::vec3(0.0f, 0.0f, 1.0f), cy.drum * (kPi / 3.0f));
    // A launcher shows the rockets still in it.
    const i32 loaded = pose.reloading ? pose.ammo + rl.roundsIn : pose.ammo;
    for (usize i = 0; i < gm.rockets.size(); ++i) {
      if (static_cast<i32>(i) >= loaded) hideNode(gp, gm.rockets[i]);
    }
    // The left hand goes where this model's fore-end is (a pistol's stays
    // on the right hand): fully at rest, less as the reload takes it away.
    if (gm.hasHandFront && !isPistol) {
      const glm::vec3 front = glm::vec3(fit * glm::vec4(gm.handFront + glm::vec3(0.0f, -0.03f, 0.0f), 1.0f));
      leftShift = (front - game::erebus::leftRest(shape).palm * S) / S;
    }
  }

  // ---- a round in the left hand on its way in: a shell, a grenade, a rocket.
  if (pose.reloading && rl.roundInHand) {
    const glm::vec3 in = shape == GunShape::Shotgun ? glm::normalize(glm::vec3(0.0f, 0.3f, -1.0f)) : glm::vec3(0.0f, 0.0f, -1.0f);
    const glm::vec3 held = rl.left.palm - rl.left.back * 0.012f;
    if (shape == GunShape::Shotgun) {
      render::Material hull = trim;
      hull.type = render::MaterialType::Textured;
      hull.baseColourFactor = glm::vec4(0.62f, 0.08f, 0.06f, 1.0f);
      hull.metallicFactor = 0.0f;
      hull.roughnessFactor = 0.5f;
      rod(hull, meshes.cylinder, held + in * 0.006f, held + in * 0.05f, 0.02f);
      rod(brass, meshes.cylinder, held - in * 0.004f, held + in * 0.008f, 0.021f);
    } else if (shape == GunShape::Grenade) {
      rod(brass, meshes.cylinder, held - in * 0.004f, held + in * 0.012f, 0.028f);
      rod(trim, meshes.cylinder, held + in * 0.012f, held + in * 0.04f, 0.026f);
      piece(lit, meshes.sphere, held + in * 0.044f, glm::vec3(0.022f));
    } else if (shape == GunShape::Launcher) {
      rod(trim, meshes.cylinder, held - in * 0.03f, held + in * 0.22f, 0.1f);
      rod(lit, meshes.cylinder, held + in * 0.06f, held + in * 0.07f, 0.104f);
      rod(trim, meshes.taper, held + in * 0.22f, held + in * 0.3f, 0.1f);
    }
  }

  // ---- muzzle flash. Bright, brief, and in front of the barrel: a shot you
  // can see leaving the gun rather than a number changing in the corner.
  // Three pieces, because a single quad reads as a sticker — a hot core, a
  // wider petal, and a short streak along the bore. A launcher's is a puff
  // of back-blast instead.
  if (pose.muzzleFlash > 0.001f) {
    float k = std::clamp(pose.muzzleFlash, 0.0f, 1.0f);
    if (look.muzzle == 2 && fitMuzzle) k *= 0.35f;   // a suppressor eats most of it
    render::Material flash = lit;
    flash.baseColourFactor = glm::vec4(1.0f, 0.86f, 0.62f, 1.0f);
    glm::vec3 tint{1.0f, 0.86f, 0.62f};
    if (shape == GunShape::Induction) tint = glm::mix(look.accent, glm::vec3(1.0f), 0.4f);  // a lance throws light, not fire
    flash.emissiveFactor = tint * (14.0f * k);
    piece(flash, meshes.sphere, {0.0f, 0.006f, muzzleZ}, glm::vec3(0.075f, 0.075f, 0.075f) * k);
    flash.emissiveFactor = tint * (7.0f * k);
    piece(flash, meshes.box, {0.0f, 0.006f, muzzleZ - 0.02f},
          glm::vec3(0.19f * k, 0.028f * k, 0.028f * k), {0.0f, 0.0f, 45.0f * k});
    flash.emissiveFactor = tint * (5.0f * k);
    piece(flash, meshes.box, {0.0f, 0.006f, muzzleZ - 0.09f},
          glm::vec3(0.030f * k, 0.030f * k, 0.22f * k));
    if (shape == GunShape::Launcher) {
      flash.emissiveFactor = glm::vec3(1.0f, 0.62f, 0.30f) * (6.0f * k);
      piece(flash, meshes.sphere, {0.0f, 0.020f, 0.330f}, glm::vec3(0.16f) * k);
    }
  }

  if (result != nullptr) {
    // The hands: where the reload or the shot's cycle puts them, turned into
    // the world with the gun.
    Hold lh = pose.reloading ? rl.left : cy.left;
    Hold rh = pose.reloading ? rl.right : cy.right;
    if (leftShift != glm::vec3(0.0f)) {
      const f32 away = glm::length(lh.palm - game::erebus::leftRest(shape).palm);
      lh.palm += leftShift * std::clamp(1.0f - away / 0.08f, 0.0f, 1.0f);
    }
    const Hold grip = game::erebus::rightRest(shape);
    if (glm::length(rh.palm - grip.palm) < 0.004f) rh.trigger = pose.trigger;
    auto toWorld = [&](const Hold& h) {
      ViewModelHand w;
      w.palm = point(rig, h.palm * S);
      w.along = direction(rig, h.along);
      w.back = direction(rig, h.back);
      w.curl = h.curl;
      w.trigger = h.trigger;
      return w;
    };
    result->left = toWorld(lh);
    result->right = toWorld(rh);
    result->handScale = S * 0.62f;
    result->port = point(rig, port * S);
    result->gunRight = direction(rig, {1.0f, 0.0f, 0.0f});
    result->gunUp = direction(rig, {0.0f, 1.0f, 0.0f});
    result->gunBack = direction(rig, {0.0f, 0.0f, 1.0f});
    result->muzzle = point(rig, glm::vec3(0.0f, 0.006f, muzzleZ) * S);
    result->accent = look.accent;
    result->scale = S;
    result->shape = shape;
  }
}

}  // namespace playground::app
