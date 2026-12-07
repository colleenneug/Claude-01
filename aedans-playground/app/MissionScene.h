#pragma once
// =============================================================================
//  MissionScene.h — an Erebus Cradle mission, played (--scene mission).
//
//  The mission's .cfg (Mission 1, "HOME", by default; --mission ID picks
//  another with a ported site) is read from Erebus Cradle's own content
//  files, copied next to the executable as assets/erebus. The rules run in
//  game::erebus::MissionWorld (no window, so the tests play it too); this
//  scene is what you see and hear of it:
//    - the site's parts as unit boxes in their procedural surfaces, lamps
//      by the lit panels, the mission's sky, sun, fog and ambient fill,
//      3-cascade shadows, bloom, dust in the air;
//    - first person: Erebus Cradle's mouse look (0.09 degrees a pixel,
//      click to capture the mouse, Escape to let it go) and its movement;
//    - the mission's cutscenes (its `scene` lines, through the cutscene
//      player: letterbox, captions, hold Space or Escape to skip);
//    - its HUD: objective and hint, crosshair, radio box, pickup note;
//    - its sounds, synthesised: the radio blip, the pickup, the chime.
// =============================================================================

#include "Scene.h"

#include "playground/audio/AudioEngine.h"
#include "playground/core/Result.h"
#include "playground/engine/Actions.h"
#include "playground/engine/Cutscene.h"
#include "playground/engine/Particles.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/platform/Window.h"
#include "playground/render/Renderer.h"

#include <filesystem>
#include <memory>
#include <string>
#include <vector>

namespace playground {
class JobSystem;
}

namespace playground::app {

struct MissionSceneDesc {
  std::filesystem::path contentRoot;     // Erebus Cradle's content folder (missions/, weapons/)
  std::string missionId = "tutorial_earth";
  bool captureMouse = true;              // grab the mouse at start, as the original does
};

class MissionScene final : public Scene {
 public:
  // Fails if the content cannot be read, the mission does not exist or its
  // site is not ported yet, or the GPU or the sky cannot be set up.
  [[nodiscard]] static Result<std::unique_ptr<MissionScene>> create(render::Renderer& renderer,
                                                                    platform::Window& window, JobSystem& jobs,
                                                                    audio::AudioEngine* sound,
                                                                    const MissionSceneDesc& desc);
  ~MissionScene() override;
  MissionScene(const MissionScene&) = delete;
  MissionScene& operator=(const MissionScene&) = delete;

  void fixedUpdate(const FixedStep& step, const platform::InputState& input) override;
  void update(const FrameTime& time, const platform::InputState& input) override;
  void extract(render::FrameData& frame, f64 alpha) override;
  void drawHud(render::OverlayList& overlay, glm::vec2 screen) override;
  void logSummary() override;
  [[nodiscard]] bool consumesEscape() const override;

 private:
  MissionScene(render::Renderer& renderer, platform::Window& window, audio::AudioEngine* sound) noexcept
      : renderer_(renderer), window_(window), sound_(sound) {}
  [[nodiscard]] Status build(JobSystem& jobs, const MissionSceneDesc& desc);
  void makeSounds();
  void handleEvents(u64 tick);
  void play(audio::ClipId clip, f32 volume);
  void drawComms(render::OverlayList& overlay, glm::vec2 screen) const;
  [[nodiscard]] glm::vec3 lookDirection() const noexcept;
  [[nodiscard]] engine::CameraPose playerPose(f32 alpha) const;

  render::Renderer& renderer_;
  platform::Window& window_;
  audio::AudioEngine* sound_;  // may be null: no sound card and no null device

  std::unique_ptr<game::erebus::MissionWorld> world_;
  engine::ActionMap controls_;
  render::MeshHandle unitBox_;
  std::vector<render::MeshInstance> siteMeshes_;  // built once: the site never moves
  std::vector<render::PointLight> lamps_;
  glm::vec3 sunDirection_{0.0f};
  glm::vec3 ambient_{0.0f};

  // Where you look, in degrees, as Erebus Cradle keeps it: facing
  // (cos yaw, 0, sin yaw), pitch up from level.
  f32 yawDegrees_ = 0.0f;
  f32 pitchDegrees_ = 0.0f;
  glm::vec2 lastMouse_{0.0f};
  bool haveLastMouse_ = false;
  bool jumpNeedsRelease_ = false;  // Space skipped a cutscene: no jump until it is let go

  engine::CutscenePlayer cutscene_;
  u64 tick_ = 0;
  bool cutsceneWasActive_ = false;

  engine::ParticleSystem particles_;
  engine::EmitterId motes_;

  audio::ClipId commsClip_, pickupClip_, chimeClip_;

  // For the summary line.
  u64 frames_ = 0;
  u32 cutscenesPlayed_ = 0, cutscenesSkipped_ = 0;
  u32 commsLines_ = 0, chimes_ = 0, pickupsTaken_ = 0, triggersFired_ = 0;
};

}  // namespace playground::app
