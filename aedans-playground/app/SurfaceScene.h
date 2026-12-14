#pragma once
// =============================================================================
//  SurfaceScene.h — Erebus Cradle's look on this engine (--scene surfaces).
//
//  A small mission arena built the way Erebus Cradle builds its levels: no
//  model files and no textures, only generated meshes (render/Primitives.h)
//  wearing its five procedural surfaces (render::MaterialType), under its
//  dusk fog (render/Fog.h):
//    - a 40 m terrain floor with patches of the second stone layer;
//    - armoured walls and crates (new paint to badly chipped), one brushed
//      (anisotropic);
//    - rock pillars; glowing emissive strips (they bloom);
//    - a slowly turning planet globe with ice caps on a pedestal;
//  lit and finished the way Erebus Cradle's missions are:
//    - warm lamps by the light strips and a cold one by the pillars
//      (point lights), 3-cascade sun shadows, depth of field;
//    - dust motes drifting round the camera, and a weapon impact on the
//      wall every couple of seconds (sparks and a dust puff; G fires one);
//    - the HUD in the 5x7 bitmap font: crosshair, title, status, key hints.
//  Orbit camera (drag, wheel; Tab for fly). F toggles the fog, V the depth
//  of field.
// =============================================================================

#include "Scene.h"

#include "playground/core/Result.h"
#include "playground/engine/Camera.h"
#include "playground/engine/CameraController.h"
#include "playground/engine/Particles.h"
#include "playground/render/Renderer.h"

#include <memory>
#include <vector>

namespace playground::app {

class SurfaceScene final : public Scene {
 public:
  [[nodiscard]] static Result<std::unique_ptr<SurfaceScene>> create(render::Renderer& renderer);
  ~SurfaceScene() override;
  SurfaceScene(const SurfaceScene&) = delete;
  SurfaceScene& operator=(const SurfaceScene&) = delete;

  void fixedUpdate(const FixedStep& step, const platform::InputState& input) override;
  void update(const FrameTime& time, const platform::InputState& input) override;
  void extract(render::FrameData& frame, f64 alpha) override;
  void drawHud(render::OverlayList& overlay, glm::vec2 screen) override;
  void logSummary() override;

 private:
  explicit SurfaceScene(render::Renderer& renderer) noexcept : renderer_(renderer) {}
  [[nodiscard]] Status build();
  void impact();  // sparks and a dust puff at the next spot on the wall

  struct Object {
    render::MeshHandle mesh;
    render::Material material;
    glm::mat4 transform{1.0f};
    bool spins = false;  // the planet: turned about +y each step
  };

  render::Renderer& renderer_;
  std::vector<render::MeshHandle> meshes_;  // destroyed with the scene
  std::vector<Object> objects_;
  engine::Camera camera_{.projection = engine::Projection::Perspective, .nearPlane = 0.05f, .farPlane = 400.0f};
  engine::CameraController controller_;
  bool fog_ = true;
  bool depthOfField_ = true;
  engine::ParticleSystem particles_;
  engine::EmitterId motes_;
  engine::EmitterId sparks_;
  engine::EmitterId puffs_;
  f64 nextImpact_ = 1.0;  // seconds of simulation time
  u32 impacts_ = 0;
  u32 lastParticleCount_ = 0;
  f32 spin_ = 0.0f;          // the planet's turn, radians
  f32 previousSpin_ = 0.0f;  // at the step before, for blending
  u64 framesWithFog_ = 0;
  u64 frames_ = 0;
};

}  // namespace playground::app
