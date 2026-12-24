#pragma once
// =============================================================================
//  ViewModel.h — the gun in your hands (../cpp/src/Game.cpp
//  collectViewmodel): built from boxes, cylinders, tapers and spheres in the
//  camera's own frame, one silhouette per kind of weapon (pistol, rifle,
//  carbine, SMG, shotgun, marksman, sniper, LMG, induction, launcher,
//  grenade launcher) and each weapon's own look (finish, muzzle device,
//  optic, under-barrel, magazine, stock). Aiming pulls it to the middle;
//  walking bobs it, turning sways it. How it moves beyond that (the kick of
//  each kind, its reload, the swap, the sprint, the click of an empty gun)
//  is game/erebus/GunMotion.h: the scene sums those and hands them in, and
//  the parts that move on their own (magazine, slide, bolt, pump, feed
//  cover, drum, cell) move here. Where the two hands go comes back out, for
//  the scene to draw the arms (MissionSceneGun.cpp).
// =============================================================================

#include "playground/engine/Animation.h"
#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/GunMotion.h"
#include "playground/render/Renderer.h"

#include <vector>

#include <glm/mat4x4.hpp>
#include <glm/vec3.hpp>

namespace playground::app {

struct GunModel;

struct ViewModelMeshes {
  render::MeshHandle box, cylinder, taper, sphere;  // unit sized
  [[nodiscard]] Status create(render::Renderer& renderer);
  void destroy(render::Renderer& renderer);
};

struct ViewModelPose {
  glm::vec3 eye{0.0f}, forward{0.0f, 0.0f, -1.0f}, right{1.0f, 0.0f, 0.0f}, up{0.0f, 1.0f, 0.0f};
  f32 aim = 0.0f;          // 0 hip .. 1 down the sights
  f32 bob = 0.0f;          // the walk's phase
  f32 bobAmount = 0.0f;    // 0 standing .. 1 at a run
  glm::vec2 sway{0.0f};
  f32 muzzleFlash = 0.0f;  // 0..1
  bool primed = false;     // the Wraith's primed round: the accent burns brighter
  f32 time = 0.0f;         // seconds, for what flickers (an induction gun's arcs)
  // The kick, the sprint, the swap and the dry fire, summed by the scene.
  game::erebus::GunOffset motion;
  bool reloading = false;
  game::erebus::ReloadPose reload;  // while reloading
  game::erebus::CyclePose cycle;    // after a shot (always; its rest when long after)
  f32 trigger = 0.38f;     // the forefinger's curl (an empty gun's click squeezes it)
  i32 ammo = 1;            // rounds in the magazine: an empty pistol's slide locks back,
                           // a launcher shows its rocket, a drum its grenades
  // The gun's 3D model (GunModels.h), if its shape has one loaded: then the
  // boxes are not drawn and ViewModelOut says where the model goes and how
  // its parts stand. Null: the boxes.
  const GunModel* model = nullptr;
};

// A hand as the view model leaves it, in the world.
struct ViewModelHand {
  glm::vec3 palm{0.0f}, along{0.0f, 0.0f, -1.0f}, back{1.0f, 0.0f, 0.0f};
  f32 curl = 0.7f, trigger = 0.4f;
};

// What the scene draws round the gun.
struct ViewModelOut {
  ViewModelHand left, right;
  f32 handScale = 0.45f;     // the hands are drawn this size (the gun is small and close)
  glm::vec3 port{0.0f};      // the ejection port, where a spent case leaves
  glm::vec3 gunRight{1.0f, 0.0f, 0.0f}, gunUp{0.0f, 1.0f, 0.0f}, gunBack{0.0f, 0.0f, 1.0f};
  glm::vec3 muzzle{0.0f};
  glm::vec3 accent{1.0f};
  f32 scale = 1.0f;          // the gun's overall size
  game::erebus::GunShape shape = game::erebus::GunShape::Rifle;
  // With a model (ViewModelPose::model): where it goes (its space -> the
  // world), its bones as the shot and the reload leave them, and how big one
  // of its metres is drawn (the arms are drawn to match).
  bool modelUsed = false;
  glm::mat4 modelTransform{1.0f};
  engine::Pose modelPose;
  f32 modelScale = 1.0f;
};

void appendViewModel(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes,
                     const game::erebus::WeaponDef& weapon, const ViewModelPose& pose, ViewModelOut* result = nullptr);

}  // namespace playground::app
