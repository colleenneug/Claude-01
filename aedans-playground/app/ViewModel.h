#pragma once
// =============================================================================
//  ViewModel.h — the gun in your hands (../cpp/src/Game.cpp
//  collectViewmodel): built from boxes, cylinders, tapers and spheres in the
//  camera's own frame, one silhouette per kind of weapon (pistol, rifle,
//  carbine, SMG, shotgun, marksman, sniper, LMG, induction, launcher,
//  grenade launcher) and each weapon's own look (finish, muzzle device,
//  optic, under-barrel, magazine, stock). Aiming pulls it to the middle;
//  walking bobs it, turning sways it, firing kicks it, reloading drops it.
// =============================================================================

#include "playground/game/erebus/Content.h"
#include "playground/render/Renderer.h"

#include <vector>

#include <glm/vec3.hpp>

namespace playground::app {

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
  f32 recoil = 0.0f;       // 0..1
  f32 reload = -1.0f;      // 0..1 through a reload, or < 0
  f32 muzzleFlash = 0.0f;  // 0..1
  bool primed = false;     // the Wraith's primed round: the accent burns brighter
};

void appendViewModel(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes,
                     const game::erebus::WeaponDef& weapon, const ViewModelPose& pose);

}  // namespace playground::app
