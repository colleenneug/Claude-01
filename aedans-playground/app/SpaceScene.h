#pragma once
// =============================================================================
//  SpaceScene.h — Erebus Cradle's open space: fly the ship between the
//  planets and the Cradle (../cpp/src/Space.cpp, drawn the way it draws it).
//  The rules are game::erebus::SpaceFlight (no window, tested on its own);
//  this scene is what you see of it:
//    - the planets in their Planet surface (seas, continents, ice caps), the
//      Cradle as a long core with six turning arms and their lamps, a
//      starfield fixed to the sky, the sun and nothing else (no fog, no
//      sky gradient, no shadows: there is nothing out here to cast on);
//    - mouse look (click to capture, Escape to let go), W/S thrust, A/D
//      strafe, Space/Ctrl up and down, Shift boost;
//    - the HUD: the nearest body and its distance, speed against the ship's
//      top, and when in range "PRESS E TO DOCK / LAND", or why not.
//  E in range hands a Departure to whoever runs the game (ErebusGame).
// =============================================================================

#include "PropModels.h"
#include "Scene.h"

#include "playground/audio/AudioEngine.h"
#include "playground/core/Result.h"
#include "playground/engine/Actions.h"
#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/SpaceFlight.h"
#include "playground/platform/Window.h"
#include "playground/render/Renderer.h"

#include <memory>
#include <optional>
#include <string>
#include <vector>

namespace playground::app {

// Where E took you: a body's landing (its mission: a planet's world), its
// hub on foot (Earth: the hideout), or docking at the Cradle.
struct Departure {
  enum class Kind : u8 { Land, Hub, Dock };
  Kind kind = Kind::Dock;
  std::string bodyId;
  std::string where;  // the mission id or the station layout
};

struct SpaceSceneDesc {
  std::shared_ptr<const game::erebus::ContentLibrary> content;
  std::string shipId;     // the record's ship ("" the defaults)
  std::string nearBody;   // start just off this body ("" the Cradle)
  bool captureMouse = true;
  audio::AudioEngine* sound = nullptr;  // may be null
  bool undocked = false;                // just out of an airlock: the hiss
  // Headless aids (the tests): fly at this body and press E when in range.
  std::string autopilot;
  bool autoEngage = false;
  PropModels* props = nullptr;  // the ships and the Cradle as models (PropModels.h); null: the boxes
  std::filesystem::path skies;  // assets/skies: space's sky is sky_cradle (Skies.h); empty: near-black
};

class SpaceScene final : public Scene {
 public:
  [[nodiscard]] static Result<std::unique_ptr<SpaceScene>> create(render::Renderer& renderer,
                                                                  platform::Window& window,
                                                                  const SpaceSceneDesc& desc);
  ~SpaceScene() override;
  SpaceScene(const SpaceScene&) = delete;
  SpaceScene& operator=(const SpaceScene&) = delete;

  void fixedUpdate(const FixedStep& step, const platform::InputState& input) override;
  void update(const FrameTime& time, const platform::InputState& input) override;
  void extract(render::FrameData& frame, f64 alpha) override;
  void drawHud(render::OverlayList& overlay, glm::vec2 screen) override;
  void logSummary() override;
  [[nodiscard]] bool consumesEscape() const override;
  // The player's settings changed (PlayerSettings.h): the keys are read again.
  void applySettings();

  // E in range of somewhere the ship can go, since the last call.
  [[nodiscard]] std::optional<Departure> takeDeparture();
  [[nodiscard]] const game::erebus::SpaceFlight& flight() const noexcept { return flight_; }
  // Online: the other players' ships (drawn with their tags), and a drop
  // to a planet (a beam from it, for a few seconds).
  struct OtherShip {
    std::string tag, shipId;
    glm::vec3 pos{0.0f};
    f32 yaw = 0.0f;
  };
  void setOtherShips(std::vector<OtherShip> ships) { others_ = std::move(ships); }
  void addBeam(const std::string& bodyId, const std::string& tag);
  // Where the ship is and which way it faces (to send to the server).
  [[nodiscard]] f32 yawRadians() const noexcept;

 private:
  engine::ActionMap controls_;  // the player's keys (PlayerSettings.h)
  SpaceScene(render::Renderer& renderer, platform::Window& window,
             std::shared_ptr<const game::erebus::ContentLibrary> content)
      : renderer_(renderer), window_(window), content_(std::move(content)), flight_(*content_) {}
  [[nodiscard]] Status build(const SpaceSceneDesc& desc);
  [[nodiscard]] glm::vec3 lookDirection() const noexcept;
  [[nodiscard]] std::optional<Departure> departureFor(const game::erebus::SpaceFlight::Body& body) const;

  render::Renderer& renderer_;
  platform::Window& window_;
  std::shared_ptr<const game::erebus::ContentLibrary> content_;
  PropModels* props_ = nullptr;
  game::erebus::SpaceFlight flight_;
  render::MeshHandle sphere_, box_;
  std::vector<glm::vec3> stars_;   // directions, with a size and a brightness each
  std::vector<glm::vec2> starLook_;

  f32 yawDegrees_ = -90.0f, pitchDegrees_ = -8.0f;
  glm::vec2 lastMouse_{0.0f};
  bool haveLastMouse_ = false;
  glm::vec3 previousPosition_{0.0f};
  f64 time_ = 0.0;
  bool engagePressed_ = false;
  std::optional<Departure> departure_;
  std::string refusal_;  // why E did nothing, shown for a moment
  f32 refusalT_ = 0.0f;

  std::string autopilot_;
  bool autoEngage_ = false;
  class ErebusAudio* audio_ = nullptr;
  bool boostWas_ = false;
  std::vector<OtherShip> others_;
  struct BeamShown {
    glm::vec3 from{0.0f}, dir{0.0f, 1.0f, 0.0f};
    f32 length = 0.0f, life = 0.0f;
    std::string tag;
  };
  std::vector<BeamShown> beams_;
  glm::mat4 lastViewProjection_{1.0f};
  u64 frames_ = 0;
  f32 topSpeedSeen_ = 0.0f;
};

}  // namespace playground::app
