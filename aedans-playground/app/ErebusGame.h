#pragma once
// =============================================================================
//  ErebusGame.h — Erebus Cradle, the whole game (--scene erebus): its
//  screens in the 5x7 font, its records on disk, and the places between.
//
//    SLOT SELECT   three records (save1.dat .. save3.dat). 1 2 3 or Up/Down
//                  and Enter; D deletes (Y to confirm). An empty slot makes
//                  a new record. Tab moves to the first screen's other tabs:
//                  CHARACTER (the record's armour, paint and visor colour,
//                  the Strider turning beside them) and SETTINGS (graphics,
//                  the mouse, the sound, every key). ErebusMenus.cpp.
//    PAUSE         Escape in play: resume, the settings, leave the mission,
//                  switch character, quit. Alone the world waits for you.
//    NEW RECORD    pick a doctrine (1 2 3 or Left/Right, Enter; Escape back).
//    MISSION       a MissionScene. When it ends, what it earned is banked
//                  into the record and saved, and the DEBRIEF says what.
//    STATION       the Kourou hideout, walked like a mission (MissionScene
//                  on erebus::stationVisit). E at THE PAD or a crew counter
//                  opens the HUB, or says why that counter will not serve.
//    HUB           THE PAD / the flight line: the route (Enter launches);
//                  the quartermaster: gear (Enter buys or equips). Escape
//                  or Q back to the station; the record is saved.
//    THE CRADLE    the ark's station, walked like Kourou; its airlock (once
//                  the record has a ship) is the way out into space.
//    SPACE         a SpaceScene: fly the record's ship between the planets
//                  and the Cradle; E docks at the Cradle, sets you down at a
//                  world's station (Earth: Kourou) or drops you into its
//                  mission (an open world, or a planet's own). A mission
//                  dropped into from orbit ends back in the ship, over the
//                  world you left; one launched from a flight deck ends on
//                  that deck.
//
//  CO-OP (--connect HOST --scene erebus): pick a record as above; then,
//  instead of going where the record says, the game joins the server
//  (erebus/Coop.h) as that record's operative and goes where the server
//  says: the Kourou hideout with the squad, and the mission anyone launches
//  from THE PAD (the hub's route asks the server). When a mission ends, what
//  YOU did in it (your kills, the weapons you picked up, whether the squad
//  completed it) is banked into your record, saved and debriefed, as alone.
//  The quartermaster is your own record's, as alone. If the server goes,
//  the game says why and goes back to the slot screen.
//
//  The rules (where a record goes, what a mission pays, what a counter
//  offers) are game::erebus::Campaign, which the tests walk without a window.
// =============================================================================

#include "CharacterModels.h"
#include "GunModels.h"
#include "PropModels.h"
#include "MissionScene.h"
#include "SpaceScene.h"
#include "ViewModel.h"
#include "Scene.h"
#include "Server.h"

#include "playground/audio/AudioEngine.h"
#include "playground/core/Result.h"
#include "playground/game/erebus/Account.h"
#include "playground/game/erebus/Campaign.h"
#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/Coop.h"
#include "playground/game/erebus/Posts.h"
#include "playground/game/erebus/Profile.h"
#include "playground/platform/Window.h"
#include "playground/render/Renderer.h"

#include <filesystem>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include <glm/vec4.hpp>

namespace playground {
class JobSystem;
}

namespace playground::app {

struct ErebusGameDesc {
  std::filesystem::path contentRoot;  // Erebus Cradle's content folder
  std::filesystem::path saveFolder;   // where save1.dat .. save3.dat live
  std::optional<u32> slot;            // 1..3: skip the slot screen and play that record
  std::optional<ClientOptions> coop;  // play on this co-op server (--connect HOST --scene erebus)
  bool online = false;                // --online: find a game on the LAN, or host one (O on the slot screen)
  bool qualityGiven = false;          // --quality: it wins over the saved setting
  bool integratedGpu = false;         // built-in graphics: LIGHT models until the player picks
};

class ErebusGame final : public Scene {
 public:
  [[nodiscard]] static Result<std::unique_ptr<ErebusGame>> create(render::Renderer& renderer, platform::Window& window,
                                                                  JobSystem& jobs, audio::AudioEngine* sound,
                                                                  const ErebusGameDesc& desc);
  ~ErebusGame() override;
  ErebusGame(const ErebusGame&) = delete;
  ErebusGame& operator=(const ErebusGame&) = delete;

  void fixedUpdate(const FixedStep& step, const platform::InputState& input) override;
  void update(const FrameTime& time, const platform::InputState& input) override;
  void extract(render::FrameData& frame, f64 alpha) override;
  void drawHud(render::OverlayList& overlay, glm::vec2 screen) override;
  void logSummary() override;
  [[nodiscard]] bool consumesEscape() const override;
  [[nodiscard]] bool wantsQuit() const override { return quit_; }

 private:
  enum class Screen : u8 { SlotSelect, ConfirmDelete, NewRecord, Connecting, Playing, Debrief, Hub, Notice, Talk, Social, Paused };
  // The first screen's tabs (Tab moves between them): the records, the
  // highlighted record's look, and the settings.
  enum class FrontTab : u8 { Records, Character, Settings };
  enum class HubTab : u8 { Route, Gear, Contracts, Upgrades, Appraisal, Shipyard };
  // One line of a post's list (ErebusPosts.cpp).
  // One row of a post's list, as Hud::drawPost lays it out: the name and a
  // smaller line under it on the left, a tag on the right (and a pay line
  // under that on a bounty), a progress bar for a bounty under way, and the
  // blurb shown along the bottom while the row is selected.
  struct HubLine {
    std::string left, sub, right, detail, pay;
    glm::vec4 colour{1.0f};
    glm::vec4 subColour{1.0f};
    glm::vec4 rightColour{1.0f};
    i32 have = -1, need = 0;  // a bounty's progress (have < 0: no bar)
  };

  ErebusGame(render::Renderer& renderer, platform::Window& window, JobSystem& jobs, audio::AudioEngine* sound)
      : renderer_(renderer), window_(window), jobs_(jobs), sound_(sound) {}

  // Screens.
  void updateSlotSelect(const platform::InputState& input);
  void updateNewRecord(const platform::InputState& input);
  void updateHub(const platform::InputState& input);
  void drawSlotSelect(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawNewRecord(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawDebrief(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawHub(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawNotice(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawConnecting(render::OverlayList& overlay, glm::vec2 screen) const;
  // The crew's posts and conversations (ErebusPosts.cpp).
  void updateTalk(const platform::InputState& input);
  void drawTalk(render::OverlayList& overlay, glm::vec2 screen) const;
  [[nodiscard]] bool hasPost(const game::erebus::CrewDef& crew) const;
  void openPost(const game::erebus::CrewDef& crew);
  [[nodiscard]] std::vector<HubLine> hubLines() const;
  void activateHubLine(usize index);
  // Banks what the mission did into the record's bounties (the tally).
  void bankBounties(const game::erebus::MissionWorld& world, usize player);
  void ui(game::erebus::Sfx s);  // a menu's click (nothing without sound)
  // Online (ErebusOnline.cpp): the account, finding or hosting a game, the
  // social screen (F2), the server's notices, space with the others.
  void ensureAccount();
  [[nodiscard]] bool findOrHost();
  void updateSocial(const platform::InputState& input);
  void drawSocial(render::OverlayList& overlay, glm::vec2 screen) const;
  void drawToasts(render::OverlayList& overlay, glm::vec2 screen) const;
  void stepOnlineSpace(const FixedStep& step, const platform::InputState& input);
  void departOnline(const Departure& d);
  void toast(std::string text);
  // The settings page, the CHARACTER tab and the pause menu (ErebusMenus.cpp).
  struct SettingsRow {
    enum class Kind : u8 { Header, Graphics, Models, Mouse, Invert, Volume, Key, ResetKeys, SwitchRecord, Quit };
    Kind kind;
    usize action = 0;     // Key: which of erebus::bindableActions()
    const char* heading = "";  // Header: its words
  };
  [[nodiscard]] std::vector<SettingsRow> settingsRows() const;
  bool updateSettingsPage(const platform::InputState& input);  // false once Escape closes it
  void drawSettingsPage(render::OverlayList& overlay, glm::vec2 screen, f32 top) const;
  void changeSetting(const SettingsRow& row, int step);
  void saveSettings();
  void applySettings();  // the scenes read the keys again, the volume is set
  void updateCharacterTab(const platform::InputState& input);
  void drawCharacterTab(render::OverlayList& overlay, glm::vec2 screen) const;
  void extractCharacterPreview(render::FrameData& frame);
  [[nodiscard]] bool showingPreview() const;
  void changeLook(u32 row, int step);
  void applyOwnLook();  // the HUD's colour and our own body, from the record
  void drawFrontTabs(render::OverlayList& overlay, glm::vec2 screen) const;
  [[nodiscard]] bool canPause() const;
  void openPause();
  void resume();
  void updatePause(const platform::InputState& input);
  void drawPause(render::OverlayList& overlay, glm::vec2 screen) const;
  enum class PauseItem : u8 { Resume, Settings, Leave, SwitchRecord, Quit };
  [[nodiscard]] std::vector<PauseItem> pauseItems() const;
  void switchRecord();  // back to the first screen, the record saved
  void quitGame();

  // Places.
  void pickSlot(u32 slot);
  void go(const game::erebus::Destination& to);
  bool startMission(const std::string& missionId);
  bool startStation(const std::string& layout);
  void refreshStationGuide();
  bool devPostOpened_ = false;
  std::string promotedTo_;  // the rank the banner shows (Hud::drawPromotion)
  f32 promotionT_ = 0.0f;   // seconds it has left
  void drawPromotion(render::OverlayList& overlay, glm::vec2 screen) const;
  game::erebus::Refusal hubRefusal_;  // the open post will not serve you yet: why
  [[nodiscard]] HubTab refusedTab() const;
  bool startSpace(const std::string& nearBody);
  void depart(const Departure& d);
  [[nodiscard]] bool canUndockHere() const;
  void finishMission();
  void openTerminal(const std::string& id);
  void notice(std::string heading, std::string body);
  void save();
  // The record goes where it should: alone, where the campaign says; in
  // co-op, onto the server.
  void enterGame();
  // Co-op.
  void joinServer();
  void followServer();         // a new place from the server: settle what was left, play the next
  void leaveServer(std::string why);

  render::Renderer& renderer_;
  platform::Window& window_;
  JobSystem& jobs_;
  audio::AudioEngine* sound_;
  std::shared_ptr<const game::erebus::ContentLibrary> content_;
  // People and Cybers as 3D models, loaded once for every place (declared
  // before place_, so it goes after the scenes that draw them).
  std::unique_ptr<CharacterModels> characters_;
  std::unique_ptr<GunModels> guns_;
  std::unique_ptr<PropModels> props_;
  std::filesystem::path skies_;  // assets/skies (Skies.h)
  std::unique_ptr<game::erebus::ProfileStore> store_;

  Screen screen_ = Screen::SlotSelect;
  u32 cursor_ = 0;        // the slot, the doctrine, the hub line
  u32 slot_ = 0;          // the record being played (0..2)
  game::erebus::Profile profile_;
  std::vector<std::optional<game::erebus::Profile>> slots_;  // what each slot holds (for the screen)

  std::unique_ptr<MissionScene> place_;  // the mission or the station
  bool inMission_ = false;
  std::string station_ = "kourou";
  std::unique_ptr<SpaceScene> space_;   // in the ship (place_ is empty then)
  std::string lastBody_;                // the world the last drop was from
  bool launchedFromStation_ = true;     // off a flight deck (else dropped from orbit)
  game::erebus::MissionResult result_;

  HubTab hubTab_ = HubTab::Route;
  std::string hubHost_, hubTitle_;
  std::vector<std::string> hubStock_;
  std::string hubNote_;
  std::string noticeHeading_, noticeBody_;
  std::string hubCrew_;                  // whose post is open ("" THE PAD)
  std::vector<HubTab> hubTabs_;          // what Tab cycles through at this post
  std::string talkCrew_;                 // who is talking
  usize talkIndex_ = 0;
  std::vector<std::string> heardOut_;    // everyone listened to all the way through
  std::vector<std::string> bountiesReady_;  // came good on the last mission
  bool leftEarly_ = false;                  // the last mission was left by choice

  std::optional<ClientOptions> coopAddress_;
  std::unique_ptr<game::erebus::CoopClient> coop_;  // place_ draws its world: ~ErebusGame drops place_ first
  std::unique_ptr<game::erebus::CoopServer> hosted_;  // a game this one hosts (online, nobody found)
  game::erebus::Account account_;
  std::filesystem::path saveFolder_;
  bool onlineMode_ = false;
  u32 socialCursor_ = 0;
  struct Toast {
    std::string text;
    f32 life = 0.0f;
  };
  std::vector<Toast> toasts_;

  u32 missionsPlayed_ = 0, missionsCompleted_ = 0, saves_ = 0;

  FrontTab frontTab_ = FrontTab::Records;
  u32 settingsCursor_ = 0;   // a row of settingsRows()
  u32 settingsColumn_ = 0;   // on a key row: KEY 1 or KEY 2
  bool settingsCapture_ = false;  // waiting for the key to bind
  i32 confirmRow_ = -1;      // SWITCH or QUIT pressed once mid-mission: again to be sure
  u32 lookCursor_ = 0;       // the CHARACTER tab's row
  f32 previewSpin_ = 0.0f;   // the figure turning on the CHARACTER tab
  ViewModelMeshes previewMeshes_;
  render::MeshHandle pedestal_;      // wound the usual way (the figure's meshes are Erebus Cradle's inside-out ones)
  bool previewReady_ = false;        // its meshes made
  bool previewEnvironment_ = false;  // the sky set for it (a place sets its own)
  u32 pauseCursor_ = 0;
  bool pauseSettings_ = false;  // the settings page open behind the pause menu
  bool quit_ = false;
  bool integratedGpu_ = false;
  u8 lastQuality_ = 0;  // F9 changes the graphics anywhere: saved when it does
};

}  // namespace playground::app
