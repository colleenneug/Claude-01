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
//    - its HUD: objective and hint, crosshair, radio box, pickup note,
//      health and harness charges, the gun and its rounds;
//    - the fight: left mouse fires, R reloads, 1 and 2 pick the sidearm or
//      the primary; the Cybers drawn as their colour with a glowing head;
//    - its sounds, synthesised: the radio blip, the pickup, the chime, shots,
//      hits and being hit.
//
//  CO-OP: given a CoopClient (erebus/Coop.h), the scene plays the client's
//  replica instead of a world of its own: each tick its command goes to the
//  client (predicted at once, sent to the server), the other players are
//  drawn where the server has them, and when your cutscene is over (or
//  skipped) your vote to skip goes to the server, which ends it once every
//  player has voted.
// =============================================================================

#include "CharacterModels.h"
#include "GunModels.h"
#include "PropModels.h"
#include "Grounds.h"
#include "Scene.h"
#include "Quality.h"
#include "Figures.h"
#include "ViewModel.h"

#include "playground/game/erebus/Sounds.h"

#include "playground/audio/AudioEngine.h"
#include "playground/core/Result.h"
#include "playground/engine/Actions.h"
#include "playground/engine/Cutscene.h"
#include "playground/engine/Particles.h"
#include "playground/game/erebus/Coop.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/platform/Window.h"
#include "playground/render/Renderer.h"

#include <array>
#include <filesystem>
#include <memory>
#include <map>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace playground {
class JobSystem;
}

namespace playground::app {

// AEGIS BARRIER's light: the menu, the armour, the edges of the screen
// (the shield bar's blue).
inline const glm::vec3 kAegisGlow{0.5f, 0.9f, 1.0f};

struct MissionSceneDesc {
  std::filesystem::path contentRoot;     // Erebus Cradle's content folder (missions/, weapons/)
  // Already loaded (the game flow loads it once); null: load from contentRoot.
  std::shared_ptr<const game::erebus::ContentLibrary> content;
  game::erebus::Loadout loadout;         // who you are (a record's, or the defaults)
  // Instead of missionId: a mission made up here (a station visit, erebus::stationVisit).
  std::optional<game::erebus::MissionDef> missionDef;
  std::string missionId = "tutorial_earth";
  bool captureMouse = true;              // grab the mouse at start, as the original does
  // Co-op: play this client's current place (it must outlive the scene, and
  // `content` must be the one it was given). Mission and loadout are the server's.
  game::erebus::CoopClient* coop = nullptr;
  // The 3D models for players, crew and Cybers (null: everyone in boxes).
  // Must outlive the scene.
  CharacterModels* characters = nullptr;
  GunModels* guns = nullptr;
  PropModels* props = nullptr;  // crates, cores, furniture as models (PropModels.h); null: the boxes
  std::filesystem::path skies;  // assets/skies (Skies.h); empty: the procedural sky always  // the guns and arms as models (GunModels.h); null: the boxes
};

// Which Strider model another player is drawn as: their doctrine's, known by
// its ability (PHASE STEP the Wraith, SYSTEMS BREACH the Oracle, AEGIS
// BARRIER the Bulwark, who wears the standard plate).
[[nodiscard]] std::string_view striderFor(game::erebus::AbilityKind ability) noexcept;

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

  // At a station: what the game flow knows and the scene does not (the
  // record's campaign and bounties), for its HUD (Hud::drawStation).
  struct StationGuide {
    std::string next;                       // "NEXT: THE DAM - TALK TO KAUR"; empty: none
    std::optional<glm::vec3> waypoint;      // where that is
    std::string waypointLabel;
    std::map<std::string, std::pair<std::string, bool>> flags;  // crew id -> ("NEW WORK" / "BOUNTY READY", ready)
    bool canUndock = true;                  // a ship through the airlock
  };
  void setStationGuide(StationGuide guide) { stationGuide_ = std::move(guide); }
  void setTalking(bool talking) noexcept { talking_ = talking; }
  [[nodiscard]] bool consumesEscape() const override;

  // The player's settings changed (PlayerSettings.h): the keys are read again.
  void applySettings();
  // The record's look: the HUD's colour (its equipped cosmetic), and our own
  // body when a third-person view shows it (its paint and armour).
  void setOwnLook(glm::vec3 hudAccent, glm::vec3 paint, u8 armourStyle);
  // The pause menu (ErebusGame): Escape opens it unless a cutscene is on
  // (where Escape skips). LEAVE MISSION is offered while canLeave().
  [[nodiscard]] bool cutsceneActive() const noexcept;
  [[nodiscard]] bool canLeave() const noexcept;
  void leave();

  // Over: complete and its closing scene done, or failed and the news read.
  [[nodiscard]] bool finished() const noexcept;
  // Left by choice (Escape, then Y): not cleared, but what was done is kept.
  [[nodiscard]] bool leftEarly() const noexcept { return left_; }
  [[nodiscard]] const game::erebus::MissionWorld& world() const noexcept { return *world_; }
  // Which of the world's players is you (0, or a co-op client's slot).
  [[nodiscard]] usize localPlayer() const noexcept { return local_; }
  // At a station: the terminal E was pressed at since the last call, if any.
  [[nodiscard]] std::optional<std::string> takeInteraction();
  // The weapons you picked up (for the record).
  [[nodiscard]] std::vector<std::string> weaponsFound() const;

 private:
  MissionScene(render::Renderer& renderer, platform::Window& window, audio::AudioEngine* sound) noexcept
      : renderer_(renderer), window_(window), sound_(sound) {}
  [[nodiscard]] Status build(JobSystem& jobs, const MissionSceneDesc& desc);
  void makeSounds();
  void handleEvents(u64 tick);
  void sfx(game::erebus::Sfx s, f32 volume = 1.0f, f32 pitch = 1.0f);
  void sfxAt(game::erebus::Sfx s, glm::vec3 at, f32 volume = 1.0f, f32 pitch = 1.0f);
  [[nodiscard]] game::erebus::Sfx attackSound(glm::vec3 at) const;
  // Footsteps, jumps, landings and the loops, from how the local player moves.
  void updateSounds(f32 dt);
  void drawComms(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawCombatHud(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawSquad(render::OverlayList& overlay, glm::vec2 screen) const;
  void extractCombat(render::FrameData& frame, f32 alpha) const;
  [[nodiscard]] game::erebus::PlayerCommand readCommand(const platform::InputState& input);
  [[nodiscard]] glm::vec3 lookDirection() const noexcept;
  [[nodiscard]] engine::CameraPose playerPose(f32 alpha) const;
  // PHASE STEP, as the Wraith sees it (the world runs it: Operative::phase).
  [[nodiscard]] f32 phasePitchDegrees() const;      // the view tipping up while the finger draws
  [[nodiscard]] glm::vec3 phaseBody(f32 alpha) const;    // where our own body is drawn in third person
  [[nodiscard]] glm::vec3 phaseCamera(f32 alpha) const;  // the point the third-person view follows (smoothed)
  void extractPhase(render::FrameData& frame) const;
  // SYSTEMS BREACH, as the Oracle sees it (the world runs it: Operative::breach;
  // drawn in MissionSceneBreach.cpp).
  [[nodiscard]] glm::vec2 breachViewDegrees() const;  // the view turned to the right hand: (right, down)
  void makeBreachEmitters();
  void updateBreach(f32 dt);  // each step: the keys' beeps, the disc's trail, the burst, the crackle
  void extractBreach(render::FrameData& frame, const engine::CameraPose& pose) const;
  [[nodiscard]] static i32 breachDigit(i32 key);  // the code the left finger keys
  // AEGIS BARRIER, as the Bulwark sees it (the world runs it: Operative::aegis;
  // drawn in MissionSceneAegis.cpp).
  [[nodiscard]] glm::vec2 aegisViewDegrees() const;  // the view turned to the left hand: (right, down)
  [[nodiscard]] engine::CameraPose aegisPose(f32 alpha, glm::vec3 eye, glm::vec3 look, f32 fov) const;  // out in front
  [[nodiscard]] glm::vec2 aegisShell(usize player) const;  // the armour: (how far up the body, how bright)
  void makeAegisEmitters();
  void updateAegis(f32 dt);  // each step: the swipes' sounds, the view out and back, the motes, the edge tint
  void aegisHit(usize player, bool broke);  // a hit on a shield flares it; breaking flings shards
  void extractAegis(render::FrameData& frame, const engine::CameraPose& pose) const;
  // The gun basics, as you see them (drawn in MissionSceneGun.cpp; the
  // numbers are game/erebus/GunMotion.h): each kind's kick, reload, swap,
  // sprint and dry click, the spent cases, and the arms that do it.
  void gunShot(const game::erebus::WeaponDef& weapon);  // our own shot: the kick, the case on its way
  void updateGun(f32 dt);
  void extractGun(render::FrameData& frame, const engine::CameraPose& pose);

  render::Renderer& renderer_;
  platform::Window& window_;
  audio::AudioEngine* sound_;  // may be null: no sound card and no null device

  std::shared_ptr<const game::erebus::ContentLibrary> content_;  // the world points into it
  std::unique_ptr<game::erebus::MissionWorld> ownWorld_;  // single player: the scene's own
  game::erebus::MissionWorld* world_ = nullptr;           // that, or the co-op client's replica
  game::erebus::CoopClient* coop_ = nullptr;
  usize local_ = 0;
  engine::ActionMap controls_;
  render::MeshHandle unitBox_;
  render::MeshHandle terrain_;  // an arena's floor (none indoors)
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
  std::optional<std::string> interaction_;  // E at a station terminal, not yet taken

  engine::CutscenePlayer cutscene_;
  u64 tick_ = 0;
  bool cutsceneWasActive_ = false;

  engine::ParticleSystem particles_;
  engine::EmitterId motes_;
  engine::EmitterId phaseSparks_, phaseMotes_, phaseSmoke_;  // PHASE STEP's
  engine::EmitterId breachSparks_, breachTrail_;              // SYSTEMS BREACH's
  engine::EmitterId aegisMotes_, aegisShards_;                // AEGIS BARRIER's
  engine::EmitterId cyberDust_;                               // the Colossus's slam

  class ErebusAudio* audio_ = nullptr;
  f32 stepClock_ = 0.0f;
  bool wasGrounded_ = true, wasSliding_ = false;

  // Where rounds struck, for a moment (Game::addImpact).
  struct Spark {
    glm::vec3 at{0.0f};
    glm::vec3 tint{1.0f};
    f32 life = 0.0f;
    f32 seed = 0.0f;  // which way its three shards fly
  };
  std::vector<Spark> sparks_;
  void addSpark(glm::vec3 at, glm::vec3 tint);
  // A launcher round's burst (Game::Blast): a fireball that swells and fades.
  struct Blast {
    glm::vec3 pos{0.0f};
    f32 radius = 1.0f;
    f32 life = 0.0f;
  };
  std::vector<Blast> blasts_;
  std::vector<game::erebus::Projectile> lastProjectiles_;  // last step's: a round that is gone burst
  f32 muzzle_ = 0.0f;       // the flash at your gun, fading
  ViewModelMeshes viewModel_;  // also the unit shapes the figures are built from (Figures.h)
  StationCrew crew_;           // a station's people: at posts, walking, standing about
  // Who is drawn as a 3D model (CharacterModels.h) and their animation;
  // anyone whose model does not exist (yet) keeps their boxes.
  CharacterModels* characters_ = nullptr;
  GunModels* guns_ = nullptr;
  PropModels* props_ = nullptr;
  std::unique_ptr<Grounds> grounds_;  // the ground texture over the floors, where the mission names one
  std::vector<CharacterRig> operativeRigs_, crewRigs_, hostileRigs_;
  std::vector<f32> operativeSpeed_;
  std::vector<bool> crewAsModel_;
  std::vector<glm::vec3> crewLast_;
  void updateCharacters(f32 dt);
  void extractSite(render::FrameData& frame) const;
  bool drawGunItem(render::FrameData& frame, const std::string& weaponId, glm::vec3 at, f32 bob) const;
  void extractCharacters(render::FrameData& frame, f32 alpha) const;
  StationGuide stationGuide_;
  bool talking_ = false;
  // The other players' strides and muzzle flashes (Figures.h OperativeLook).
  std::vector<f32> walk_, fired_;
  std::vector<u32> lastShots_;
  f32 aim_ = 0.0f;          // 0 hip .. 1 down the sights (the right mouse button)
  f32 bobT_ = 0.0f;
  // The gun basics (MissionSceneGun.cpp).
  game::erebus::GunOffset kick_, kickVel_;  // the kick, on its spring
  f32 kickStiffness_ = 300.0f, kickDamping_ = 24.0f;
  f32 gunShake_ = 0.0f;                     // the view's own jolt from a heavy shot
  f32 sinceShot_ = 10.0f, shotInterval_ = 0.1f;
  const game::erebus::WeaponDef* heldDef_ = nullptr;  // the gun in hand last step
  const game::erebus::WeaponDef* swapFrom_ = nullptr; // the one going down in a swap
  f32 swapT_ = 10.0f, dryT_ = 10.0f;        // seconds into the swap, and into an empty gun's click
  f32 sprint_ = 0.0f;                       // 0 .. 1 into the sprint's carry
  f32 gunClock_ = 0.0f;
  bool reloadSeen_ = false, reloadEmpty_ = false, reloadSeatHeard_ = false;
  i32 reloadRounds_ = 1, reloadRoundsHeard_ = 0;
  struct Casing {
    glm::vec3 pos{0.0f}, vel{0.0f}, axis{0.0f, 0.0f, 1.0f};
    f32 spin = 0.0f, angle = 0.0f, life = 0.0f, size = 1.0f;
    bool shell = false;  // a shotgun's hull
  };
  std::vector<Casing> casings_;
  f32 casingDue_ = -1.0f;  // seconds until the next case leaves the port
  bool casingShell_ = false;
  ViewModelOut lastGun_;   // where the port was last frame
  bool gunDrawn_ = false;
  glm::vec2 sway_{0.0f};
  f32 lastYaw_ = 0.0f, lastPitch_ = 0.0f;
  // PHASE STEP: 0 first person .. 1 behind the Wraith for the dash (eased
  // both ways), our body smoothed between co-op snapshots, the stage last
  // step, and the zigzag glowing on the ground through the dash and a
  // moment after.
  f32 phaseView_ = 0.0f;
  glm::vec3 phaseFollow_{0.0f}, phaseFollowPrev_{0.0f};
  game::erebus::PhaseStage phaseWas_ = game::erebus::PhaseStage::None;
  std::array<glm::vec3, 4> phaseTrail_{};
  f32 phaseTrailT_ = 0.0f;
  // Each teleport (anyone's): a streak from where they left to where they
  // landed, light at both ends, an after-image and a slash; the last one
  // also a ring the size of what it put down. Per player, the corners
  // already seen, so each teleport is shown once.
  struct PhaseFlash {
    glm::vec3 from{0.0f}, to{0.0f};
    f32 life = 0.0f;
    bool finish = false;
  };
  std::vector<PhaseFlash> phaseFlashes_;
  std::vector<u8> phaseLegSeen_;
  f32 slamShake_ = 0.0f;  // the Colossus's slam nearby: the ground shakes, fading
  f32 phaseShake_ = 0.0f, phaseKick_ = 0.0f;  // our own teleports: the view shakes and widens, fading
  f32 phaseTint_ = 0.0f;                      // the violet at the screen's edges while it runs
  // SYSTEMS BREACH: each player's stage last step; our own keys already
  // beeped and the disc's chime; the arms going down after the flick (1 ..
  // 0); and where a disc went off, while what it stunned is stunned.
  std::vector<game::erebus::BreachStage> breachWas_;
  i32 breachKeysHeard_ = 0;
  bool breachPopHeard_ = false;
  f32 breachLower_ = 0.0f;
  struct BreachZap {
    glm::vec3 at{0.0f};
    f32 life = 0.0f;
  };
  std::vector<BreachZap> breachZaps_;
  f32 breachCrackleT_ = 0.0f;
  // AEGIS BARRIER: each player's stage last step and their armour's flare
  // from a hit (1 .. 0); our own swipes already ticked and the lift heard;
  // our view out in front of us (0 .. 1); the blue at the screen's edges.
  std::vector<game::erebus::AegisStage> aegisWas_;
  std::vector<f32> aegisHit_;
  i32 aegisSwipesHeard_ = 0;
  bool aegisLiftHeard_ = false;
  f32 aegisView_ = 0.0f;
  f32 aegisTint_ = 0.0f;
  u32 aegisSeed_ = 1;
  [[nodiscard]] f32 fieldOfView() const noexcept;  // narrower down the sights, far narrower through a scope
  [[nodiscard]] bool scoped() const noexcept;
  // Escape in a mission: "LEAVE THE MISSION?" (main.cpp's leave confirm).
  bool leaveConfirm_ = false, left_ = false;
  glm::vec3 ownPaint_{0.0f};  // 0: the colour from the name, as for everyone
  u8 ownArmour_ = 0;          // Figures.h OperativeLook::armour
  f32 qualityNoteT_ = 0.0f;
  void drawRadar(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawLeaveConfirm(render::OverlayList& overlay, glm::vec2 screen) const;
  f32 endedFor_ = 0.0f;     // seconds since the mission failed

  // For the summary line.
  u64 frames_ = 0;
  u32 cutscenesPlayed_ = 0, cutscenesSkipped_ = 0;
  u32 commsLines_ = 0, chimes_ = 0, pickupsTaken_ = 0, triggersFired_ = 0;
  u32 shotsFired_ = 0, kills_ = 0, hurts_ = 0, downs_ = 0;
  u32 abilitiesUsed_ = 0, lootDropped_ = 0, coresTaken_ = 0, bosses_ = 0;

  void drawObjective(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawCrosshair(render::OverlayList& overlay, glm::vec2 centre) const;
  void drawStation(render::OverlayList& overlay, glm::vec2 screen) const;
  static void triangle(render::OverlayList& overlay, glm::vec2 a, glm::vec2 b, glm::vec2 c, glm::vec4 colour);
  void drawWaypoint(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawBossBar(render::OverlayList& overlay, glm::vec2 screen) const;
  [[nodiscard]] glm::mat4 viewProjection(glm::vec2 screen) const;
};

}  // namespace playground::app
