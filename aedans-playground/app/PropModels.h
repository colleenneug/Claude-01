#pragma once
// =============================================================================
//  PropModels.h — things that are not people or guns, as the Blender
//  session's 3D models: the ammo crate and health pack, the data core, the
//  ships, the Cradle from outside, the furniture of the stations, ...
//  wherever a model exists; anything without one keeps its boxes.
//
//  WHERE THE FILES GO: one folder per prop,
//      assets/models/props/<id>/body.glb        (required)
//      assets/models/props/<id>/body_light.glb  (MODEL DETAIL LIGHT)
//  Ids are the folder names (ammo_crate, health_pack, data_core, ship_kite,
//  cradle_station, ...: see assets/models/props/README.md). Each is modelled
//  in metres, front to +z, standing on y = 0; draw() fits it to the size
//  the game wants, so the boxes' sizes keep ruling the game.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/engine/Assets.h"
#include "playground/engine/Gltf.h"
#include "playground/render/FrameData.h"
#include "playground/render/Renderer.h"

#include <filesystem>
#include <map>
#include <string>
#include <string_view>

#include <glm/mat4x4.hpp>

namespace playground {
class JobSystem;
}

namespace playground::app {

class PropModels {
 public:
  PropModels(render::Renderer& renderer, JobSystem& jobs, std::filesystem::path root, u32 maxTextureSize,
             bool light = false);
  ~PropModels();
  PropModels(const PropModels&) = delete;
  PropModels& operator=(const PropModels&) = delete;

  void update();  // once a frame: finishes loading

  // The model, once loaded (asking starts it); null before, and always for
  // a prop with no folder or a broken file.
  [[nodiscard]] const engine::Model* get(std::string_view id);

  // Draws prop `id` at `place` (its position and turn in the world), sized
  // so its longest side is `size` metres (0: as modelled), standing on
  // `place`'s origin (or, `centred`, with its middle there: a ship in
  // space). False while it is not ready: draw the boxes instead.
  bool draw(render::FrameData& frame, std::string_view id, const glm::mat4& place, f32 size = 0.0f,
            bool castsShadow = false, bool centred = false);

 private:
  struct Slot {
    engine::AssetHandle<engine::Model> handle;
    enum class State : u8 { Loading, Ready, Missing } state = State::Loading;
  };

  std::filesystem::path root_;
  bool light_ = false;
  engine::AssetManager assets_;
  std::map<std::string, Slot, std::less<>> slots_;
};

}  // namespace playground::app
