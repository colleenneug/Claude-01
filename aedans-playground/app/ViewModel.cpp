// =============================================================================
//  ViewModel.cpp — the gun in your hands (ViewModel.h), part for part as
//  ../cpp/src/Game.cpp collectViewmodel builds it.
// =============================================================================

#include "ViewModel.h"

#include "playground/render/Primitives.h"

#include <algorithm>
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

void appendViewModel(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes,
                     const game::erebus::WeaponDef& weapon, const ViewModelPose& pose) {
  // Which silhouette to build. The weapon's own `shape` decides; left unset,
  // it is derived from the ballistics, so a content drop that adds a fourth
  // shotgun puts a shotgun in your hands without touching this file.
  enum class Shape { Pistol, Shotgun, Induction, Smg, Marksman, Carbine, Rifle,
                     Sniper, Lmg, Launcher, Grenade };
  Shape shape = Shape::Rifle;
  {
    const std::string& sh = weapon.shape;
    if (sh == "pistol") shape = Shape::Pistol;
    else if (sh == "sniper") shape = Shape::Sniper;
    else if (sh == "lmg") shape = Shape::Lmg;
    else if (sh == "launcher") shape = Shape::Launcher;
    else if (sh == "grenade") shape = Shape::Grenade;
    else if (weapon.projectileSpeed > 0.0f) shape = weapon.gravity > 0.0f ? Shape::Grenade : Shape::Launcher;
    else if (sh == "shotgun") shape = Shape::Shotgun;
    else if (sh == "induction") shape = Shape::Induction;
    else if (sh == "smg") shape = Shape::Smg;
    else if (sh == "marksman") shape = Shape::Marksman;
    else if (sh == "carbine") shape = Shape::Carbine;
    else if (sh == "rifle") shape = Shape::Rifle;
    else if (weapon.pellets > 1) shape = Shape::Shotgun;
    else if (weapon.pierce) shape = Shape::Induction;
    else if (weapon.magSize <= 14) shape = Shape::Pistol;
    else if (weapon.fireInterval < 0.085f) shape = Shape::Smg;
    else if (weapon.range > 80.0f) shape = Shape::Marksman;
  }
  const bool isPistol = shape == Shape::Pistol;

  // Where it sits, in the camera's own frame: right of centre, below the
  // crosshair, far enough forward to clear the near plane. Aiming pulls it
  // to the middle and closer to the eye, which is what "down the sights"
  // means when the sights are geometry rather than an overlay. A sidearm
  // rides higher and closer in, the way a pistol is actually held.
  const float aim = pose.aim;
  float right = glm::mix(isPistol ? 0.115f : 0.135f, 0.0f, aim);
  float down = glm::mix(isPistol ? -0.145f : -0.112f, isPistol ? -0.085f : -0.066f, aim);
  float fwd = glm::mix(isPistol ? 0.50f : 0.62f, isPistol ? 0.60f : 0.74f, aim);

  // Walk bob, halved while aiming; sway; and the recoil kick, which pushes
  // the gun back towards the eye and tips its muzzle up.
  float bobAmp = (1.0f - aim * 0.6f) * std::min(1.0f, pose.bobAmount);
  right += std::sin(pose.bob) * 0.012f * bobAmp + pose.sway.x;
  down += std::fabs(std::cos(pose.bob)) * 0.010f * bobAmp + pose.sway.y;
  fwd -= pose.recoil * 0.055f;

  // The reload: the gun drops out of frame and tips over while it happens,
  // and comes back as it finishes. One curve, so it leaves and returns.
  if (pose.reload >= 0.0f) {
    float t = std::clamp(pose.reload, 0.0f, 1.0f);
    float drop = std::sin(t * 3.14159265f);
    down -= drop * 0.16f;
    right += drop * 0.05f;
  }

  const glm::vec3 origin = pose.eye + pose.right * right + pose.up * down + pose.forward * fwd;

  // A basis with the recoil tip already in it, so every part of the gun
  // inherits it rather than each one having to apply it.
  // Yawed a few degrees inward when hipfired, so what you see is the gun's
  // inboard side rather than its right flank; aiming straightens it.
  float yaw = glm::mix(0.085f, 0.0f, aim);
  glm::vec3 f = glm::normalize(pose.forward + pose.up * (pose.recoil * 0.10f) - pose.right * yaw);
  glm::vec3 r = glm::normalize(glm::cross(f, pose.up));
  glm::vec3 u = glm::cross(r, f);

  // Column-major: x = right, y = up, z = *backwards*, because a part placed
  // at +z in this frame should sit nearer the eye, matching how the rest of
  // the project treats -z as forward.
  glm::mat4 rig(1.0f);
  rig[0] = glm::vec4(r, 0.0f);
  rig[1] = glm::vec4(u, 0.0f);
  rig[2] = glm::vec4(-f, 0.0f);
  rig[3] = glm::vec4(origin, 1.0f);

  // ---- its look. Every weapon has a colour scheme and a set of fittings of
  // its own: the maker decides the family (Kourou Arms is drab, Halcyon is
  // white and gold, salvage is rust and cyan), and the weapon's id picks the
  // shade, the trim, the accent light, the muzzle, the optic, the magazine
  // and the stock inside it. Two guns of the same kind from the same maker
  // still never look the same.
  const game::erebus::WeaponLook& look = weapon.look;

  render::Material base{.type = render::MaterialType::Armour,
                        .baseColourFactor = glm::vec4(look.body, 1.0f),
                        .metallicFactor = look.metallic,
                        .roughnessFactor = look.roughness,
                        .wear = 0.8f,
                        .anisotropy = 0.3f};
  // Nothing in your hands should cast a shadow across the world: it is two
  // hand-spans from the eye, so its shadow would be a black wall over half
  // the frame.
  render::Material trim = base;
  trim.baseColourFactor = glm::vec4(look.trim, 1.0f);
  trim.metallicFactor = 0.35f;
  trim.roughnessFactor = 0.7f;

  render::Material lit = base;
  lit.type = render::MaterialType::Emissive;
  lit.baseColourFactor = glm::vec4(look.accent, 1.0f);
  lit.emissiveFactor = look.accent * (pose.primed ? 3.4f : 1.5f);

  // One scale for the whole gun, so its size is a single number to tune
  // rather than thirty. A sidearm is a smaller object, not a smaller rifle.
  const float S = isPistol ? 0.92f : 1.18f;
  auto piece = [&](const render::Material& src, render::MeshHandle mesh, glm::vec3 at,
                   glm::vec3 size, glm::vec3 eulerDeg = glm::vec3(0.0f)) {
    glm::mat4 m = glm::translate(rig, at * S);
    if (eulerDeg.y != 0.0f) m = glm::rotate(m, glm::radians(eulerDeg.y), glm::vec3(0.0f, 1.0f, 0.0f));
    if (eulerDeg.x != 0.0f) m = glm::rotate(m, glm::radians(eulerDeg.x), glm::vec3(1.0f, 0.0f, 0.0f));
    if (eulerDeg.z != 0.0f) m = glm::rotate(m, glm::radians(eulerDeg.z), glm::vec3(0.0f, 0.0f, 1.0f));
    out.push_back({.mesh = mesh, .material = src, .transform = glm::scale(m, size * S), .castsShadow = false});
  };

  // Where the muzzle is: the flash comes out of it and a muzzle device goes
  // on it. Set by each silhouette below.
  float muzzleZ = -0.380f;
  bool fitMuzzle = true, fitOptic = true, fitUnder = true;

  if (isPistol) {
    // A sidearm is a slide, a grip and almost nothing else: short, blunt,
    // no stock and no rail. Held higher and closer than a rifle, which is
    // most of why it reads as a pistol before you have looked at its shape.
    piece(base, meshes.box, {0.0f, 0.0f, -0.030f}, {0.050f, 0.062f, 0.185f});      // slide
    piece(trim, meshes.box, {0.0f, -0.030f, -0.030f}, {0.044f, 0.030f, 0.160f});   // frame
    piece(trim, meshes.box, {0.0f, -0.082f, 0.052f}, {0.042f, 0.110f, 0.055f}, {18.0f, 0.0f, 0.0f});  // grip
    // the magazine, extended on some
    piece(base, meshes.box, {0.0f, look.mag == 2 ? -0.100f : -0.075f, 0.052f},
          {0.032f, look.mag == 2 ? 0.150f : 0.096f, 0.040f}, {18.0f, 0.0f, 0.0f});
    piece(trim, meshes.box, {0.0f, -0.024f, 0.010f}, {0.030f, 0.022f, 0.048f});    // trigger guard
    piece(base, meshes.cylinder, {0.0f, -0.004f, -0.128f}, {0.024f, 0.060f, 0.024f}, {90.0f, 0.0f, 0.0f});  // muzzle
    if (look.slideCuts) {
      for (int i = 0; i < 3; i++) {
        piece(lit, meshes.box, {0.026f, 0.010f, -0.090f + static_cast<float>(i) * 0.024f}, {0.003f, 0.020f, 0.008f});
      }
    }
    piece(lit, meshes.box, {0.0f, 0.034f, 0.058f}, {0.016f, 0.006f, 0.012f});      // rear sight
    piece(base, meshes.box, {0.0f, 0.034f, -0.100f}, {0.008f, 0.020f, 0.008f});    // front sight
    muzzleZ = -0.155f;
    fitOptic = look.optic == 1;   // only a red dot fits a slide
    fitUnder = false;
  } else if (shape == Shape::Launcher) {
    // A tube on your shoulder: the fat launch tube, a grip and a trigger
    // under it, a sight box on the side, and the blast cone at the back.
    piece(base, meshes.cylinder, {0.0f, 0.020f, -0.120f}, {0.140f, 0.640f, 0.140f}, {90.0f, 0.0f, 0.0f});
    piece(trim, meshes.cylinder, {0.0f, 0.020f, -0.440f}, {0.158f, 0.040f, 0.158f}, {90.0f, 0.0f, 0.0f});   // muzzle ring
    piece(trim, meshes.taper, {0.0f, 0.020f, 0.240f}, {0.150f, 0.120f, 0.150f}, {-90.0f, 0.0f, 0.0f});   // blast cone
    piece(trim, meshes.box, {0.0f, -0.090f, 0.040f}, {0.040f, 0.100f, 0.050f}, {14.0f, 0.0f, 0.0f});   // grip
    piece(trim, meshes.box, {0.0f, -0.080f, -0.180f}, {0.036f, 0.090f, 0.044f}, {6.0f, 0.0f, 0.0f});   // fore grip
    piece(base, meshes.box, {0.085f, 0.060f, -0.060f}, {0.050f, 0.060f, 0.120f});              // sight box
    piece(lit, meshes.box, {0.085f, 0.060f, 0.002f}, {0.034f, 0.030f, 0.004f});
    for (int i = 0; i < 3; i++) {
      piece(lit, meshes.cylinder, {0.0f, 0.020f, -0.300f + static_cast<float>(i) * 0.16f}, {0.146f, 0.010f, 0.146f}, {90.0f, 0.0f, 0.0f});
    }
    muzzleZ = -0.460f;
    fitMuzzle = fitOptic = fitUnder = false;
  } else {
    // Shared across the long guns: a receiver, a pistol grip, a magazine and
    // a stock. What changes is the barrel and what hangs off it, and each
    // gun's own fittings.
    const bool heavy = shape == Shape::Lmg || shape == Shape::Sniper;
    piece(base, meshes.box, {0.0f, 0.0f, 0.0f}, {heavy ? 0.074f : 0.062f, heavy ? 0.080f : 0.070f, 0.230f});  // receiver
    piece(trim, meshes.box, {0.0f, -0.058f, 0.072f}, {0.044f, 0.088f, 0.050f}, {14.0f, 0.0f, 0.0f});// grip
    // the magazine: straight, curved, or a drum
    if (shape == Shape::Lmg) {
      piece(trim, meshes.box, {-0.010f, -0.080f, -0.020f}, {0.090f, 0.100f, 0.110f});         // box mag
      piece(base, meshes.box, {0.040f, 0.010f, -0.020f}, {0.030f, 0.020f, 0.060f});           // feed tray
    } else if (shape == Shape::Grenade) {
      piece(trim, meshes.cylinder, {0.0f, -0.010f, -0.040f}, {0.150f, 0.110f, 0.150f}, {90.0f, 0.0f, 0.0f}); // revolving drum
      for (int i = 0; i < 6; i++) {
        const float a = static_cast<float>(i) / 6.0f * 6.2831853f;
        piece(base, meshes.cylinder, {std::cos(a) * 0.050f, -0.010f + std::sin(a) * 0.050f, -0.040f},
              {0.030f, 0.114f, 0.030f}, {90.0f, 0.0f, 0.0f});
      }
    } else if (look.mag == 2 && shape != Shape::Sniper && shape != Shape::Shotgun) {
      piece(trim, meshes.cylinder, {0.0f, -0.080f, -0.012f}, {0.110f, 0.050f, 0.110f}, {0.0f, 0.0f, 90.0f});  // drum
    } else if (look.mag == 1) {
      piece(trim, meshes.box, {0.0f, -0.050f, -0.004f}, {0.040f, 0.070f, 0.060f}, {-14.0f, 0.0f, 0.0f});
      piece(trim, meshes.box, {0.0f, -0.098f, 0.010f}, {0.040f, 0.050f, 0.058f}, {-30.0f, 0.0f, 0.0f});  // curved
    } else {
      piece(trim, meshes.box, {0.0f, -0.052f, -0.012f}, {0.040f, 0.090f, 0.062f}, {-8.0f, 0.0f, 0.0f});
    }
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
    piece(base, meshes.box, {0.0f, 0.046f, -0.020f}, {0.026f, 0.016f, 0.150f});            // top rail
    // a painted band round the receiver, on the ones that carry one
    if (look.band) piece(trim, meshes.box, {0.0f, 0.0f, -0.060f}, {0.066f, 0.074f, 0.022f});

    switch (shape) {
      case Shape::Shotgun:
        // A fat bore, a second tube under it, and a pump you can see.
        piece(base, meshes.cylinder, {0.0f, 0.004f, -0.230f}, {0.052f, 0.240f, 0.052f}, {90.0f, 0.0f, 0.0f});
        piece(base, meshes.cylinder, {0.0f, -0.040f, -0.200f}, {0.036f, 0.180f, 0.036f}, {90.0f, 0.0f, 0.0f});
        piece(trim, meshes.box, {0.0f, -0.040f, -0.150f}, {0.056f, 0.052f, 0.070f});
        piece(lit, meshes.cylinder, {0.0f, 0.004f, -0.352f}, {0.034f, 0.008f, 0.034f}, {90.0f, 0.0f, 0.0f});
        muzzleZ = -0.360f;
        fitUnder = false;
        break;

      case Shape::Induction:
        // A long thin barrel through a stack of induction rings, lit between
        // them.
        piece(base, meshes.taper, {0.0f, 0.008f, -0.300f}, {0.030f, 0.380f, 0.030f}, {90.0f, 0.0f, 0.0f});
        for (int i = 0; i < 3; i++) {
          float z = -0.190f - static_cast<float>(i) * 0.085f;
          piece(trim, meshes.cylinder, {0.0f, 0.008f, z}, {0.070f, 0.018f, 0.070f}, {90.0f, 0.0f, 0.0f});
          piece(lit, meshes.cylinder, {0.0f, 0.008f, z - 0.030f}, {0.050f, 0.010f, 0.050f}, {90.0f, 0.0f, 0.0f});
        }
        piece(lit, meshes.box, {0.0f, 0.046f, 0.040f}, {0.020f, 0.008f, 0.090f});
        muzzleZ = -0.500f;
        fitMuzzle = false;
        break;

      case Shape::Smg:
        // Short and stubby, with the magazine through the grip and a folding
        // stock that is barely there. Nothing in front of the hand.
        piece(base, meshes.cylinder, {0.0f, 0.004f, -0.150f}, {0.034f, 0.150f, 0.034f}, {90.0f, 0.0f, 0.0f});
        piece(trim, meshes.box, {0.0f, -0.070f, 0.066f}, {0.038f, 0.130f, 0.046f}, {12.0f, 0.0f, 0.0f});
        piece(base, meshes.box, {0.0f, -0.028f, -0.120f}, {0.044f, 0.038f, 0.090f});   // fore grip
        piece(lit, meshes.box, {0.0f, 0.046f, 0.030f}, {0.016f, 0.008f, 0.050f});
        muzzleZ = -0.230f;
        fitUnder = false;
        break;

      case Shape::Marksman:
        // Long barrel, a bipod folded under it, and a scope you can see the
        // tube of — the one gun whose silhouette says "range" on its own.
        piece(base, meshes.taper, {0.0f, 0.006f, -0.330f}, {0.026f, 0.420f, 0.026f}, {90.0f, 0.0f, 0.0f});
        piece(trim, meshes.box, {0.0f, -0.034f, -0.250f}, {0.028f, 0.020f, 0.150f});
        piece(base, meshes.cylinder, {0.0f, 0.086f, -0.040f}, {0.058f, 0.230f, 0.058f}, {90.0f, 0.0f, 0.0f});  // scope
        piece(base, meshes.cylinder, {0.0f, 0.086f, -0.160f}, {0.070f, 0.040f, 0.070f}, {90.0f, 0.0f, 0.0f});  // objective
        piece(lit, meshes.cylinder, {0.0f, 0.086f, 0.078f}, {0.040f, 0.008f, 0.040f}, {90.0f, 0.0f, 0.0f});    // eyepiece
        muzzleZ = -0.545f;
        fitOptic = fitUnder = false;
        break;

      case Shape::Sniper:
        // The longest thing in the armoury: a heavy fluted barrel, a brake on
        // the end, a bolt you can see, a big scope and a bipod down.
        piece(base, meshes.cylinder, {0.0f, 0.006f, -0.380f}, {0.034f, 0.520f, 0.034f}, {90.0f, 0.0f, 0.0f});
        for (int i = 0; i < 4; i++) {
          piece(trim, meshes.box, {0.0f, 0.006f, -0.220f - static_cast<float>(i) * 0.090f}, {0.040f, 0.008f, 0.040f});
        }
        piece(trim, meshes.box, {0.0f, 0.006f, -0.650f}, {0.060f, 0.034f, 0.050f});           // brake
        piece(base, meshes.cylinder, {0.0f, 0.100f, -0.030f}, {0.070f, 0.300f, 0.070f}, {90.0f, 0.0f, 0.0f}); // scope
        piece(base, meshes.cylinder, {0.0f, 0.100f, -0.190f}, {0.090f, 0.050f, 0.090f}, {90.0f, 0.0f, 0.0f}); // objective
        piece(lit, meshes.cylinder, {0.0f, 0.100f, 0.122f}, {0.050f, 0.008f, 0.050f}, {90.0f, 0.0f, 0.0f});   // eyepiece
        piece(trim, meshes.box, {0.0f, 0.072f, -0.030f}, {0.030f, 0.030f, 0.060f});           // turret
        piece(base, meshes.cylinder, {0.050f, 0.020f, 0.040f}, {0.016f, 0.050f, 0.016f}, {0.0f, 0.0f, 90.0f}); // bolt
        piece(base, meshes.sphere, {0.078f, 0.020f, 0.040f}, glm::vec3(0.022f));
        piece(trim, meshes.box, {-0.016f, -0.070f, -0.420f}, {0.010f, 0.110f, 0.010f}, {0.0f, 0.0f, -14.0f});  // bipod
        piece(trim, meshes.box, {0.016f, -0.070f, -0.420f}, {0.010f, 0.110f, 0.010f}, {0.0f, 0.0f, 14.0f});
        muzzleZ = -0.680f;
        fitMuzzle = fitOptic = fitUnder = false;
        break;

      case Shape::Lmg:
        // A heavy barrel in a slotted shroud, a carry handle, a box of belt
        // on the side and a bipod folded under the front.
        piece(base, meshes.cylinder, {0.0f, 0.006f, -0.260f}, {0.036f, 0.300f, 0.036f}, {90.0f, 0.0f, 0.0f});
        piece(trim, meshes.box, {0.0f, 0.006f, -0.230f}, {0.060f, 0.060f, 0.200f});           // shroud
        for (int i = 0; i < 4; i++) {
          piece(lit, meshes.box, {0.031f, 0.006f, -0.300f + static_cast<float>(i) * 0.045f}, {0.003f, 0.030f, 0.018f});
        }
        piece(base, meshes.box, {0.0f, 0.080f, -0.020f}, {0.020f, 0.016f, 0.120f});           // carry handle
        piece(base, meshes.box, {0.0f, 0.062f, -0.070f}, {0.016f, 0.036f, 0.012f});
        piece(base, meshes.box, {0.0f, 0.062f, 0.030f}, {0.016f, 0.036f, 0.012f});
        piece(trim, meshes.box, {0.0f, -0.040f, -0.360f}, {0.040f, 0.016f, 0.090f});          // bipod, folded
        muzzleZ = -0.440f;
        fitUnder = false;
        break;

      case Shape::Grenade:
        // A short fat barrel off a revolving drum, a ladder sight on top.
        piece(base, meshes.cylinder, {0.0f, 0.004f, -0.230f}, {0.070f, 0.200f, 0.070f}, {90.0f, 0.0f, 0.0f});
        piece(trim, meshes.cylinder, {0.0f, 0.004f, -0.330f}, {0.082f, 0.020f, 0.082f}, {90.0f, 0.0f, 0.0f});
        piece(base, meshes.box, {0.0f, 0.070f, -0.160f}, {0.040f, 0.050f, 0.012f});           // ladder sight
        piece(lit, meshes.box, {0.0f, 0.092f, -0.160f}, {0.030f, 0.006f, 0.008f});
        piece(trim, meshes.box, {0.0f, -0.050f, -0.200f}, {0.036f, 0.080f, 0.040f}, {8.0f, 0.0f, 0.0f}); // fore grip
        muzzleZ = -0.345f;
        fitMuzzle = fitOptic = fitUnder = false;
        break;

      case Shape::Carbine:
      case Shape::Rifle:
      default:
        // A slim barrel inside a suppressor can for the quiet one; a plain
        // barrel and a gas block for the service rifle.
        piece(base, meshes.cylinder, {0.0f, 0.006f, -0.190f}, {0.026f, 0.190f, 0.026f}, {90.0f, 0.0f, 0.0f});
        if (shape == Shape::Carbine) {
          piece(trim, meshes.cylinder, {0.0f, 0.006f, -0.300f}, {0.048f, 0.150f, 0.048f}, {90.0f, 0.0f, 0.0f});
          fitMuzzle = false;
        } else {
          piece(base, meshes.cylinder, {0.0f, 0.006f, -0.300f}, {0.030f, 0.160f, 0.030f}, {90.0f, 0.0f, 0.0f});
          piece(base, meshes.box, {0.0f, 0.030f, -0.210f}, {0.030f, 0.034f, 0.055f});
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
      piece(base, meshes.taper, {0.0f, 0.006f, muzzleZ - 0.025f}, {0.040f, 0.050f, 0.040f}, {-90.0f, 0.0f, 0.0f});
      muzzleZ -= 0.050f;
    }
  }
  if (fitOptic && look.optic != 0) {
    const float y = isPistol ? 0.050f : 0.074f;
    const float z = isPistol ? -0.010f : 0.000f;
    if (look.optic == 1) {           // a red dot: a small box and its lens
      piece(base, meshes.box, {0.0f, y, z}, {0.030f, 0.030f, 0.040f});
      piece(lit, meshes.box, {0.0f, y + 0.004f, z + 0.021f}, {0.016f, 0.014f, 0.002f});
    } else if (look.optic == 2) {    // a holographic sight: an open window
      piece(base, meshes.box, {0.0f, y - 0.010f, z}, {0.040f, 0.012f, 0.060f});
      piece(base, meshes.box, {-0.019f, y + 0.012f, z - 0.020f}, {0.004f, 0.036f, 0.020f});
      piece(base, meshes.box, {0.019f, y + 0.012f, z - 0.020f}, {0.004f, 0.036f, 0.020f});
      piece(base, meshes.box, {0.0f, y + 0.030f, z - 0.020f}, {0.040f, 0.004f, 0.020f});
      piece(lit, meshes.box, {0.0f, y + 0.012f, z - 0.022f}, {0.006f, 0.006f, 0.002f});
    } else {                         // a short scope
      piece(base, meshes.cylinder, {0.0f, y + 0.010f, z - 0.010f}, {0.044f, 0.150f, 0.044f}, {90.0f, 0.0f, 0.0f});
      piece(lit, meshes.cylinder, {0.0f, y + 0.010f, z + 0.066f}, {0.030f, 0.006f, 0.030f}, {90.0f, 0.0f, 0.0f});
    }
  } else if (!isPistol && shape != Shape::Marksman && shape != Shape::Sniper && shape != Shape::Launcher) {
    // Iron sights, so aiming has something to line up.
    piece(base, meshes.box, {0.0f, 0.070f, -0.120f}, {0.010f, 0.030f, 0.010f});
    piece(lit, meshes.box, {0.0f, 0.072f, 0.058f}, {0.026f, 0.008f, 0.010f});
  }
  if (fitUnder) {
    if (look.under == 1) {           // a vertical fore grip
      piece(trim, meshes.box, {0.0f, -0.075f, -0.200f}, {0.030f, 0.080f, 0.032f}, {6.0f, 0.0f, 0.0f});
    } else if (look.under == 2) {    // a laser on the side, lit at the front
      piece(base, meshes.box, {0.040f, -0.004f, -0.180f}, {0.020f, 0.024f, 0.060f});
      piece(lit, meshes.box, {0.040f, -0.004f, -0.212f}, {0.012f, 0.012f, 0.004f});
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
    flash.emissiveFactor = glm::vec3(1.0f, 0.86f, 0.62f) * (14.0f * k);
    piece(flash, meshes.sphere, {0.0f, 0.006f, muzzleZ}, glm::vec3(0.075f, 0.075f, 0.075f) * k);
    flash.emissiveFactor = glm::vec3(1.0f, 0.86f, 0.62f) * (7.0f * k);
    piece(flash, meshes.box, {0.0f, 0.006f, muzzleZ - 0.02f},
          glm::vec3(0.19f * k, 0.028f * k, 0.028f * k), {0.0f, 0.0f, 45.0f * k});
    flash.emissiveFactor = glm::vec3(1.0f, 0.86f, 0.62f) * (5.0f * k);
    piece(flash, meshes.box, {0.0f, 0.006f, muzzleZ - 0.09f},
          glm::vec3(0.030f * k, 0.030f * k, 0.22f * k));
    if (shape == Shape::Launcher) {
      flash.emissiveFactor = glm::vec3(1.0f, 0.62f, 0.30f) * (6.0f * k);
      piece(flash, meshes.sphere, {0.0f, 0.020f, 0.330f}, glm::vec3(0.16f) * k);
    }
  }
}

}  // namespace playground::app
