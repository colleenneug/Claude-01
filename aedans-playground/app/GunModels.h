#pragma once
// =============================================================================
//  GunModels.h — the guns in your hands and the arms that hold them, as the
//  Blender session's 3D models, in place of the view model's boxes
//  (ViewModel.h) wherever a model exists.
//
//  WHERE THE FILES GO: one folder per kind of gun, named for its shape,
//      assets/models/guns/<shape>/body.glb        (pistol, smg, carbine, rifle,
//      assets/models/guns/<shape>/body_light.glb   marksman, sniper, shotgun, lmg,
//                                                  launcher, grenade, induction)
//      assets/models/guns/<shape>/<maker>.glb       a maker's own version (brandt,
//                                                  choir, cradle, halcyon, kourou,
//                                                  salvage, vesper), and its _light
//      assets/models/guns/arms/body.glb            the first-person arms
//  Each gun is modelled muzzle to +z, top to +y, in metres, with a bone for
//  each part that moves on its own (mag, bolt, slide, pump, trigger, cover,
//  rocket_1, ...) and empty bones marking places (muzzle, hand_front,
//  eject, sight). Every weapon of a shape uses its shape's model.
//
//  HOW THEY ARE POSED: nothing here is animated by clips. The view model
//  already works out every frame where the gun sits, how far its slide or
//  bolt is back, where its magazine is and where each hand goes (from
//  game/erebus/GunMotion.h); the gun's bones and the arms' bones are set
//  straight from those, so the model guns kick, cycle and reload exactly as
//  the boxes did.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/engine/Animation.h"
#include "playground/engine/Assets.h"
#include "playground/engine/Gltf.h"
#include "playground/game/erebus/GunMotion.h"
#include "playground/render/Renderer.h"

#include <array>
#include <filesystem>
#include <vector>

#include <glm/mat4x4.hpp>
#include <glm/vec3.hpp>

namespace playground {
class JobSystem;
}

namespace playground::app {

// A model's node tree at rest, for posing it by hand.
struct RestNodes {
  std::vector<glm::mat4> world;  // each node's rest matrix in the model's space
};

struct GunModel {
  const engine::Model* model = nullptr;
  RestNodes rest;
  // Places, in the model's space (metres; +z the muzzle, +y up).
  glm::vec3 muzzle{0.0f, 0.0f, 0.4f};
  glm::vec3 trigger{0.0f};
  glm::vec3 handFront{0.0f};
  bool hasHandFront = false;
  // The parts that move (skeleton nodes; -1 where this gun has none).
  i32 mag = -1, bolt = -1, slide = -1, pump = -1, triggerNode = -1, hammer = -1, cover = -1, cylinder = -1;
  std::array<i32, 2> rockets{-1, -1};
};

struct ArmsModel {
  const engine::Model* model = nullptr;
  RestNodes rest;
  i32 root = -1;
  std::array<i32, 2> forearm{-1, -1}, hand{-1, -1};  // [0] right, [1] left
  // Each hand's fingers, root joint first: index, middle, ring, pinky, thumb.
  std::array<std::array<std::array<i32, 3>, 5>, 2> fingers{};
  f32 forearmLength = 0.255f;  // the hand's distance down the forearm bone
};

class GunModels {
 public:
  // `root`: assets/models/guns. `light`: body_light.glb where there is one.
  GunModels(render::Renderer& renderer, JobSystem& jobs, std::filesystem::path root, u32 maxTextureSize,
            bool light = false);
  ~GunModels();
  GunModels(const GunModels&) = delete;
  GunModels& operator=(const GunModels&) = delete;

  void update();  // once a frame: finishes loading

  // Null until loaded (asking starts it), and for a shape with no model.
  // `maker`: the weapon's maker (WeaponDef::maker, "BRANDT", "CRADLE WORKS",
  // ...): their version of the shape where it is made (<shape>/<maker>.glb),
  // else the shape's own (body.glb).
  [[nodiscard]] const GunModel* gun(game::erebus::GunShape shape, std::string_view maker = {});
  [[nodiscard]] const ArmsModel* arms();

 private:
  struct Slot {
    engine::AssetHandle<engine::Model> handle;
    enum class State : u8 { Unasked, Loading, Ready, Missing } state = State::Unasked;
  };
  bool start(Slot& slot, const std::string& folder, const std::string& file);
  const engine::Model* ready(Slot& slot, const std::string& folder, const std::string& file = "body");

  std::filesystem::path root_;
  bool light_ = false;
  engine::AssetManager assets_;
  // Per shape: its own model, then the seven makers' (kMakers in GunModels.cpp).
  static constexpr usize kVariants = 8;
  std::array<std::array<Slot, kVariants>, game::erebus::kGunShapeCount> gunSlots_{};
  std::array<std::array<GunModel, kVariants>, game::erebus::kGunShapeCount> guns_{};
  Slot armsSlot_;
  ArmsModel arms_;
};

// The folder name of a gun shape ("rifle", "smg", ...).
[[nodiscard]] std::string_view gunFolder(game::erebus::GunShape shape) noexcept;

// --- Posing by hand ------------------------------------------------------------

[[nodiscard]] RestNodes restNodes(const engine::Skeleton& skeleton);
// Each node's matrix in the model's space for `pose`.
[[nodiscard]] std::vector<glm::mat4> poseWorld(const engine::Skeleton& skeleton, const engine::Pose& pose);
// Moves a node by `delta` in the model's space (from where `pose` has it).
void moveNode(engine::Pose& pose, const engine::Skeleton& skeleton, const RestNodes& rest, i32 node, glm::vec3 delta);
// Turns a node about `axis` (the model's space) through `radians`, in place.
void turnNode(engine::Pose& pose, const engine::Skeleton& skeleton, const RestNodes& rest, i32 node, glm::vec3 axis,
              f32 radians);
// Hides a node and whatever is skinned to it (shrinks it to nothing).
void hideNode(engine::Pose& pose, i32 node);
// Puts a node at `desired` (the model's space), given its parent's matrix
// there now. Scale is left as it was.
void placeNode(engine::Pose& pose, i32 node, const glm::mat4& parentWorld, const glm::mat4& desired);

}  // namespace playground::app
