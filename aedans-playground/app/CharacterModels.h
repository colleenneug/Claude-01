#pragma once
// =============================================================================
//  CharacterModels.h — Erebus Cradle's people and Cybers as real 3D models
//  (skinned glTF, made with Meshy), in place of the box figures (Figures.h)
//  wherever a model exists.
//
//  WHERE THE FILES GO: one folder per character,
//      assets/models/characters/<id>/body.glb   the rigged model (required)
//      assets/models/characters/<id>/body_light.glb  a lighter copy (optional):
//                                               MODEL DETAIL LIGHT draws it
//      assets/models/characters/<id>/<clip>.glb  one animation each:
//                                               idle, walk, run, down, ...
//  A clip file holds the same skeleton (node names) as the body; its mesh,
//  if it has one, is not used (tools/strip_gltf_animation.py makes clip
//  files with no mesh, so they load fast and take no GPU memory). Adding a
//  character is adding its folder: no code. A character with no folder, or
//  one still loading or broken, is drawn with its boxes as before.
//
//  IDS: "strider" (every player), the crew by their content id
//  ("marcheva", "ondo", ...; "crew" for anyone without one of their own),
//  and the Cybers by kind ("marauder", "thrall", "warden", ...).
//
//  LOW graphics (on a built-in GPU) loads every texture at no more than
//  1024 pixels a side; higher qualities keep them as made.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/engine/Animation.h"
#include "playground/engine/Assets.h"
#include "playground/engine/Gltf.h"
#include "playground/render/FrameData.h"
#include "playground/render/Renderer.h"

#include <filesystem>
#include <map>
#include <span>
#include <memory>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include <glm/vec3.hpp>

namespace playground {
class JobSystem;
}

namespace playground::app {

// A character ready to draw: its body and the clips that loaded.
struct Character {
  std::string id;
  const engine::Model* body = nullptr;
  std::vector<std::pair<std::string, const engine::AnimationClip*>> clips;  // by file name: "idle", "walk", ...
  f32 height = 1.8f;  // the body's own size (metres): its height standing, or its length for a body longer
                      // than it is tall (the Scarab), so the game's size for it is its longest way
  f32 ground = 0.0f;  // the body's lowest point: lifted by this so its feet touch the ground
};

class CharacterModels {
 public:
  // `root`: the folder holding one folder per character. `maxTextureSize`:
  // 0 keeps textures as made.
  // `light`: body_light.glb where a character has one (the setting's LIGHT).
  CharacterModels(render::Renderer& renderer, JobSystem& jobs, std::filesystem::path root, u32 maxTextureSize,
                  bool light = false);
  ~CharacterModels();  // unloads every model (before the renderer goes)
  CharacterModels(const CharacterModels&) = delete;
  CharacterModels& operator=(const CharacterModels&) = delete;

  // Once per frame: finishes loading (a few files at a time).
  void update();

  // The character, once its body and clips have loaded. Starts loading it
  // the first time it is asked for; null while it loads, and always null
  // for a character with no folder or a broken body (draw the boxes).
  [[nodiscard]] const Character* get(std::string_view id);

  // Whether a character has a body file at all (it may still be loading).
  [[nodiscard]] bool exists(std::string_view id) const;

 private:
  struct Entry {
    engine::AssetHandle<engine::Model> body;
    std::vector<std::pair<std::string, engine::AssetHandle<engine::Model>>> clips;
    Character character;
    enum class State : u8 { Loading, Ready, Missing } state = State::Loading;
  };
  void finish(Entry& entry);

  std::filesystem::path root_;
  bool light_ = false;  // body_light.glb where there is one
  engine::AssetManager assets_;
  std::map<std::string, Entry, std::less<>> entries_;
};

// What a figure is doing, for its clip.
enum class Motion : u8 { Idle, Walk, Run, Down, Attack };

// One figure's animation: which clip plays, crossfades between them, and
// where the posed body is drawn.
class CharacterRig {
 public:
  // Plays this character from now on (rebinds when it changes).
  void attach(const Character& character);
  [[nodiscard]] const Character* character() const noexcept { return character_; }

  // Picks the clip for `motion` and keeps the stride in step with `speed`
  // (metres a second along the ground), then advances by dt.
  void update(f32 dt, Motion motion, f32 speed);

  // Adds the posed body, feet at `feet`, turned `turn` radians about +y
  // from facing +z (the turn*For helpers below convert the game's yaws),
  // scaled to `height` metres. Downed with no "down" clip: laid down.
  void extract(render::FrameData& frame, glm::vec3 feet, f32 turn, f32 height) const;

 private:
  const Character* character_ = nullptr;
  engine::Animator animator_;
  Motion motion_ = Motion::Idle;
  bool hasDownClip_ = false;
};

// The game keeps three conventions for which way a figure faces; a body
// made in glTF faces +z, and is turned by these.
[[nodiscard]] inline f32 turnForOperative(f32 yaw) noexcept { return 1.5707963f - yaw; }  // faces (cos, 0, sin)
[[nodiscard]] inline f32 turnForHostile(f32 yaw) noexcept { return yaw; }                 // atan2(x, z)
[[nodiscard]] inline f32 turnForCrew(f32 yaw) noexcept { return yaw + 3.1415927f; }       // a -z-facing rig's turn

// Clip names by motion, in the order they are tried (the first one the
// character has plays): "run" falls back to "walk", and so on.
[[nodiscard]] std::span<const std::string_view> clipNamesFor(Motion motion) noexcept;

// Walk below this speed reads as standing; run above the second.
inline constexpr f32 kWalkFrom = 0.25f;
inline constexpr f32 kRunFrom = 3.2f;

[[nodiscard]] inline Motion motionFor(f32 speed, bool downed) noexcept {
  if (downed) return Motion::Down;
  if (speed < kWalkFrom) return Motion::Idle;
  return speed < kRunFrom ? Motion::Walk : Motion::Run;
}

}  // namespace playground::app
