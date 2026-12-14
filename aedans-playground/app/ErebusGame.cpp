// =============================================================================
//  ErebusGame.cpp — Erebus Cradle's screens and the way between them
//  (ErebusGame.h).
// =============================================================================

#include "ErebusGame.h"

#include "playground/core/Log.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/render/Overlay.h"

#include <algorithm>
#include <cctype>
#include <format>

namespace playground::app {
namespace {

using log::Category;
namespace erebus = game::erebus;
namespace hud = render::overlay;

const glm::vec4 kAccent{0.85f, 0.95f, 1.0f, 0.95f};
const glm::vec4 kDim{0.58f, 0.64f, 0.72f, 0.85f};
const glm::vec4 kGood{0.49f, 1.0f, 0.61f, 0.95f};
const glm::vec4 kWarn{1.0f, 0.72f, 0.35f, 0.95f};
const glm::vec4 kBad{1.0f, 0.4f, 0.35f, 0.95f};

std::string upper(std::string text) {
  std::transform(text.begin(), text.end(), text.begin(), [](unsigned char c) { return static_cast<char>(std::toupper(c)); });
  return text;
}

// A dark panel with a bright edge, the original's menu box.
void panel(render::OverlayList& overlay, glm::vec2 at, glm::vec2 size) {
  hud::rect(overlay, at, size, {0.02f, 0.03f, 0.05f, 0.82f});
  hud::rect(overlay, at, {3.0f, size.y}, kAccent);
}

bool pressedAny(const platform::InputState& input, std::initializer_list<platform::Key> keys) {
  return std::any_of(keys.begin(), keys.end(), [&](platform::Key k) { return input.pressed(k); });
}

}  // namespace

Result<std::unique_ptr<ErebusGame>> ErebusGame::create(render::Renderer& renderer, platform::Window& window,
                                                       JobSystem& jobs, audio::AudioEngine* sound,
                                                       const ErebusGameDesc& desc) {
  std::unique_ptr<ErebusGame> game(new ErebusGame(renderer, window, jobs, sound));
  auto content = erebus::ContentLibrary::load(desc.contentRoot);
  if (!content) return tl::unexpected(std::move(content.error()));
  for (const erebus::ContentWarning& w : content->warnings()) log::warn(Category::Game, "{}:{}: {}", w.file, w.line, w.message);
  game->content_ = std::make_shared<const erebus::ContentLibrary>(std::move(*content));

  std::error_code ec;
  std::filesystem::create_directories(desc.saveFolder, ec);
  if (ec) return fail(Errc::IoFailure, "cannot make the save folder {}: {}", desc.saveFolder.string(), ec.message());
  game->store_ = std::make_unique<erebus::ProfileStore>(desc.saveFolder);
  game->slots_.resize(erebus::ProfileStore::kSlots);
  for (u32 i = 0; i < erebus::ProfileStore::kSlots; ++i) {
    if (!game->store_->exists(i)) continue;
    auto p = game->store_->load(i);
    if (p) game->slots_[i] = std::move(*p);
    else log::warn(Category::Game, "slot {}: {}", i + 1, p.error().message);
  }
  log::info(Category::Game, "Erebus Cradle: {} missions, {} doctrines, saves in {}", game->content_->missions().size(),
            game->content_->classes().size(), desc.saveFolder.string());
  game->coopAddress_ = desc.coop;
  if (desc.slot) {
    if (*desc.slot < 1 || *desc.slot > erebus::ProfileStore::kSlots) {
      return fail(Errc::InvalidArgument, "--slot expects 1..{}, got {}", erebus::ProfileStore::kSlots, *desc.slot);
    }
    game->pickSlot(*desc.slot - 1);
  }
  return game;
}

ErebusGame::~ErebusGame() {
  space_.reset();
  place_.reset();  // it draws the co-op client's world: gone before the client is
  if (coop_) coop_->disconnect(300);
}

// ------------------------------------------------------------------ places

void ErebusGame::save() {
  if (Status s = store_->save(slot_, profile_); !s) {
    log::error(Category::Game, "the record in slot {} was not saved: {}", slot_ + 1, s.error().message);
    notice("NOT SAVED", s.error().message);
    return;
  }
  slots_[slot_] = profile_;
  ++saves_;
}

void ErebusGame::pickSlot(u32 slot) {
  slot_ = slot;
  if (slots_[slot] && !slots_[slot]->classId.empty()) {
    profile_ = *slots_[slot];
    profile_.ensureStarterGear();
    log::info(Category::Game, "slot {}: {} ({}), {} mission(s) done", slot + 1, profile_.name, profile_.classId,
              profile_.completedMissions.size());
    enterGame();
    return;
  }
  // Empty (or a record with no doctrine): make one.
  profile_ = slots_[slot] ? *slots_[slot] : erebus::Profile{};
  profile_.name = std::format("OPERATIVE {}", slot + 1);
  screen_ = Screen::NewRecord;
  cursor_ = 0;
}

void ErebusGame::enterGame() {
  if (coopAddress_) joinServer();
  else go(erebus::afterSlot(profile_, *content_));
}

// ------------------------------------------------------------------ co-op

void ErebusGame::joinServer() {
  auto client = erebus::CoopClient::connect(*content_, &jobs_,
                                            {.host = coopAddress_->host,
                                             .port = coopAddress_->port,
                                             .loadout = erebus::loadoutFor(profile_, *content_),
                                             .network = coopAddress_->network});
  if (!client) {
    notice("CO-OP - COULD NOT CONNECT", client.error().message);
    return;
  }
  coop_ = std::move(*client);
  screen_ = Screen::Connecting;
}

void ErebusGame::leaveServer(std::string why) {
  log::warn(Category::Net, "co-op: {}", why);
  place_.reset();
  coop_.reset();
  inMission_ = false;
  notice("CO-OP - DISCONNECTED", std::move(why));
}

// The server has everyone somewhere new (or, the first time, somewhere).
void ErebusGame::followServer() {
  bool debrief = false;
  if (place_ && inMission_) {
    // The mission is over for the squad: bank what we did in it.
    const erebus::MissionWorld& world = place_->world();
    const erebus::Operative& me = world.operative(place_->localPlayer());
    result_ = erebus::settleMission(profile_, *content_, world.mission(), world.complete(), me.xp, me.kills,
                                    place_->weaponsFound());
    if (world.complete()) ++missionsCompleted_;
    save();
    debrief = true;
  }
  place_.reset();  // before the world it draws goes
  coop_->adoptPlace();
  const erebus::coop::Place& at = coop_->place();
  auto scene = MissionScene::create(renderer_, window_, jobs_, sound_, {.content = content_, .coop = coop_.get()});
  if (!scene) {
    leaveServer(std::format("could not show \"{}\": {}", at.id, scene.error().message));
    return;
  }
  place_ = std::move(*scene);
  inMission_ = !at.station;
  if (at.station) station_ = at.id;
  if (inMission_) ++missionsPlayed_;
  window_.setCursorCaptured(!debrief);
  screen_ = debrief ? Screen::Debrief : Screen::Playing;
}

void ErebusGame::go(const erebus::Destination& to) {
  using Place = erebus::Destination::Place;
  if (to.place == Place::Mission && startMission(to.where)) return;
  if (to.place == Place::Station && startStation(to.where.empty() ? "kourou" : to.where)) return;
  if (to.place == Place::Space && startSpace("")) return;
  // Something would not build: say so, and stand somewhere that does.
  startStation("kourou");
  notice("COULD NOT GO THERE", std::format("\"{}\" would not load; you are at the Division hideout.", to.where));
}

bool ErebusGame::startSpace(const std::string& nearBody) {
  place_.reset();
  space_.reset();
  auto scene = SpaceScene::create(renderer_, window_,
                                  {.content = content_, .shipId = profile_.equippedShip, .nearBody = nearBody});
  if (!scene) {
    log::error(Category::Game, "space could not start: {}", scene.error().message);
    return false;
  }
  space_ = std::move(*scene);
  inMission_ = false;
  screen_ = Screen::Playing;
  window_.setCursorCaptured(true);
  return true;
}

// E in range of somewhere, in the ship (main.cpp's engage).
void ErebusGame::depart(const Departure& d) {
  save();
  switch (d.kind) {
    case Departure::Kind::Dock:  // inside the Cradle on foot
      if (!startStation(d.where.empty() ? "cradle" : d.where)) startSpace(d.bodyId);
      break;
    case Departure::Kind::Hub:  // a world you walk around: Earth puts you down at Kourou
      lastBody_ = d.bodyId;
      if (!startStation(d.where)) startSpace(d.bodyId);
      break;
    case Departure::Kind::Land:  // dropped from orbit into its mission
      lastBody_ = d.bodyId;
      launchedFromStation_ = false;
      if (!startMission(d.where)) {
        startSpace(d.bodyId);
        notice("COULD NOT LAND", std::format("The mission \"{}\" would not load.", d.where));
      }
      break;
  }
}

// The Cradle's airlock opens once there is a ship; Kourou has none of its
// own, so only a record with the campaign behind it leaves from there.
bool ErebusGame::canUndockHere() const {
  if (!profile_.hasShip()) return false;
  return station_ != "kourou" || erebus::campaignComplete(profile_, *content_);
}

bool ErebusGame::startMission(const std::string& missionId) {
  place_.reset();  // the old place's GPU meshes go before the new one's are made
  space_.reset();
  MissionSceneDesc desc{.content = content_, .loadout = erebus::loadoutFor(profile_, *content_), .missionId = missionId};
  auto scene = MissionScene::create(renderer_, window_, jobs_, sound_, desc);
  if (!scene) {
    log::error(Category::Game, "mission \"{}\" could not start: {}", missionId, scene.error().message);
    return false;
  }
  place_ = std::move(*scene);
  inMission_ = true;
  screen_ = Screen::Playing;
  ++missionsPlayed_;
  return true;
}

bool ErebusGame::startStation(const std::string& layout) {
  place_.reset();
  space_.reset();
  MissionSceneDesc desc{.content = content_,
                        .loadout = erebus::loadoutFor(profile_, *content_),
                        .missionDef = erebus::stationVisit(layout)};
  auto scene = MissionScene::create(renderer_, window_, jobs_, sound_, desc);
  if (!scene) {
    log::error(Category::Game, "station \"{}\" could not start: {}", layout, scene.error().message);
    return false;
  }
  place_ = std::move(*scene);
  inMission_ = false;
  station_ = layout;
  screen_ = Screen::Playing;
  return true;
}

// The one exit every mission leaves through: bank it, save, debrief.
void ErebusGame::finishMission() {
  const erebus::MissionWorld& world = place_->world();
  const erebus::Operative& me = world.operative(0);
  const std::vector<std::string> found = place_->weaponsFound();
  result_ = erebus::settleMission(profile_, *content_, world.mission(), world.complete(), me.xp, me.kills, found);
  if (world.complete()) ++missionsCompleted_;
  save();
  window_.setCursorCaptured(false);
  screen_ = Screen::Debrief;
}

void ErebusGame::openTerminal(const std::string& id) {
  if (id == "airlock") {
    if (canUndockHere()) {
      save();
      startSpace(station_ == "kourou" ? "earth" : "");
    } else {
      notice("AIRLOCK - SEALED", "No ship issued. Finish the campaign - THE CONDUCTOR - and one will be.");
    }
    return;
  }
  hubStock_.clear();
  hubNote_.clear();
  cursor_ = 0;
  if (id == "pad") {
    hubTab_ = HubTab::Route;
    hubHost_ = "THE PAD";
    hubTitle_ = "FLIGHT LINE - SELECT A DEPLOYMENT";
  } else {
    const erebus::CrewDef* crew = content_->crew(id);
    if (crew == nullptr) return;
    if (const erebus::Refusal r = erebus::counterRefusal(*crew, station_, profile_, *content_); r.refused()) {
      notice(std::format("{} - {}", crew->name, r.heading), r.why);
      return;
    }
    if (crew->shop != erebus::CrewShop::Route && crew->shop != erebus::CrewShop::Gear) {
      notice(crew->name, crew->say.empty() ? crew->line : crew->say.front());
      return;
    }
    hubTab_ = crew->shop == erebus::CrewShop::Gear ? HubTab::Gear : HubTab::Route;
    hubHost_ = crew->name;
    hubTitle_ = upper(crew->title);
    hubStock_ = crew->stock;
  }
  window_.setCursorCaptured(false);
  screen_ = Screen::Hub;
}

void ErebusGame::notice(std::string heading, std::string body) {
  noticeHeading_ = std::move(heading);
  noticeBody_ = std::move(body);
  window_.setCursorCaptured(false);
  screen_ = Screen::Notice;
}

// ------------------------------------------------------------------ frames

void ErebusGame::fixedUpdate(const FixedStep& step, const platform::InputState& input) {
  if (coop_) {
    // The server's world goes on whatever screen is up: the place steps
    // every tick (with no input behind a menu), and so does the client.
    static const platform::InputState kNoInput;
    if (place_) place_->fixedUpdate(step, screen_ == Screen::Playing ? input : kNoInput);
    else coop_->step({}, false);
    if (coop_->state() == erebus::CoopState::Rejected || coop_->state() == erebus::CoopState::Disconnected) {
      leaveServer(coop_->failure());
    } else if (coop_->placePending() || (!place_ && coop_->world() != nullptr)) {
      followServer();
    }
    return;
  }
  if (screen_ == Screen::Playing && space_) {
    space_->fixedUpdate(step, input);
    if (std::optional<Departure> d = space_->takeDeparture()) depart(*d);
    return;
  }
  if (screen_ != Screen::Playing || !place_) return;
  place_->fixedUpdate(step, input);
  if (inMission_ && place_->finished()) finishMission();
}

void ErebusGame::update(const FrameTime& time, const platform::InputState& input) {
  switch (screen_) {
    case Screen::SlotSelect:
    case Screen::ConfirmDelete: updateSlotSelect(input); break;
    case Screen::NewRecord: updateNewRecord(input); break;
    case Screen::Playing:
      if (space_) {
        space_->update(time, input);
        break;
      }
      if (!place_) break;
      place_->update(time, input);
      if (!inMission_) {
        if (std::optional<std::string> id = place_->takeInteraction()) openTerminal(*id);
      }
      break;
    case Screen::Connecting:
      if (input.pressed(platform::Key::Escape)) {
        coop_.reset();
        screen_ = Screen::SlotSelect;
      }
      break;
    case Screen::Debrief:
      if (pressedAny(input, {platform::Key::Enter, platform::Key::Space})) {
        if (coop_) {  // the server has us at the hideout already
          screen_ = Screen::Playing;
          window_.setCursorCaptured(true);
        } else {
          // Dropped from orbit: back in the ship, over the world you left
          // (main.cpp's mission exit). Off a flight deck: back on it.
          erebus::Destination next = erebus::afterMission(profile_, *content_);
          if (next.place == erebus::Destination::Place::Space && launchedFromStation_) {
            // Back to the deck you launched from: the Cradle for the ark,
            // Kourou for Teal's contracts once a ship has taken you down there.
            const bool kourou = station_ == "kourou" && erebus::campaignComplete(profile_, *content_);
            next = {erebus::Destination::Place::Station, kourou ? "kourou" : "cradle"};
          }
          if (next.place == erebus::Destination::Place::Space) {
            launchedFromStation_ = true;
            if (!startSpace(lastBody_)) go({erebus::Destination::Place::Station, "cradle"});
          } else {
            go(next);
          }
        }
      }
      break;
    case Screen::Hub: updateHub(input); break;
    case Screen::Notice:
      if (pressedAny(input, {platform::Key::Enter, platform::Key::Space, platform::Key::Escape})) {
        screen_ = place_ || space_ ? Screen::Playing : Screen::SlotSelect;
        if (screen_ == Screen::Playing) window_.setCursorCaptured(true);
      }
      break;
  }
}

void ErebusGame::updateSlotSelect(const platform::InputState& input) {
  using platform::Key;
  if (screen_ == Screen::ConfirmDelete) {
    if (input.pressed(Key::Y)) {
      if (Status s = store_->erase(cursor_); !s) log::error(Category::Game, "slot {} not deleted: {}", cursor_ + 1, s.error().message);
      else slots_[cursor_].reset();
      screen_ = Screen::SlotSelect;
    } else if (pressedAny(input, {Key::N, Key::Escape})) {
      screen_ = Screen::SlotSelect;
    }
    return;
  }
  const Key digits[] = {Key::Num1, Key::Num2, Key::Num3};
  for (u32 i = 0; i < erebus::ProfileStore::kSlots; ++i) {
    if (input.pressed(digits[i])) {
      pickSlot(i);
      return;
    }
  }
  if (input.pressed(Key::Up)) cursor_ = (cursor_ + erebus::ProfileStore::kSlots - 1) % erebus::ProfileStore::kSlots;
  if (input.pressed(Key::Down)) cursor_ = (cursor_ + 1) % erebus::ProfileStore::kSlots;
  if (input.pressed(Key::D) && slots_[cursor_]) screen_ = Screen::ConfirmDelete;
  if (pressedAny(input, {Key::Enter, Key::Space})) pickSlot(cursor_);
}

void ErebusGame::updateNewRecord(const platform::InputState& input) {
  using platform::Key;
  const auto count = static_cast<u32>(content_->classes().size());
  if (count == 0) return;
  if (input.pressed(Key::Escape)) {
    screen_ = Screen::SlotSelect;
    cursor_ = slot_;
    return;
  }
  const Key digits[] = {Key::Num1, Key::Num2, Key::Num3};
  for (u32 i = 0; i < std::min(count, 3u); ++i) {
    if (input.pressed(digits[i])) cursor_ = i;
  }
  if (input.pressed(Key::Left)) cursor_ = (cursor_ + count - 1) % count;
  if (input.pressed(Key::Right)) cursor_ = (cursor_ + 1) % count;
  if (pressedAny(input, {Key::Enter, Key::Space})) {
    profile_.classId = content_->classes()[cursor_].id;
    profile_.ensureStarterGear();
    log::info(Category::Game, "new record in slot {}: {}, {}", slot_ + 1, profile_.name, profile_.classId);
    save();
    enterGame();
  }
}

void ErebusGame::updateHub(const platform::InputState& input) {
  using platform::Key;
  if (pressedAny(input, {Key::Escape, Key::Q})) {
    save();
    screen_ = Screen::Playing;
    return;
  }
  if (input.pressed(Key::Tab) || input.pressed(Key::Left) || input.pressed(Key::Right)) {
    hubTab_ = hubTab_ == HubTab::Route ? HubTab::Gear : HubTab::Route;
    cursor_ = 0;
    hubNote_.clear();
  }
  const usize lines = hubTab_ == HubTab::Route ? erebus::routeFor(profile_, *content_, station_).size()
                                               : erebus::gearFor(profile_, *content_, hubStock_).size();
  if (lines == 0) return;
  const auto count = static_cast<u32>(lines);
  if (input.pressed(Key::Up)) cursor_ = (cursor_ + count - 1) % count;
  if (input.pressed(Key::Down)) cursor_ = (cursor_ + 1) % count;
  cursor_ = std::min(cursor_, count - 1);
  if (!pressedAny(input, {Key::Enter, Key::Space})) return;

  if (hubTab_ == HubTab::Route) {
    const erebus::RouteEntry entry = erebus::routeFor(profile_, *content_, station_)[cursor_];
    if (!erebus::canLaunch(entry)) {
      hubNote_ = entry.status == erebus::RouteEntry::Status::Locked ? "LOCKED - FINISH THE ONE BEFORE IT FIRST"
                                                                    : "THIS MISSION'S SITE IS NOT PORTED YET";
      return;
    }
    save();
    if (coop_) {  // the server takes the whole squad, us included
      coop_->requestLaunch(entry.mission->id);
      hubNote_ = "LAUNCH REQUESTED - THE SQUAD GOES TOGETHER";
      return;
    }
    launchedFromStation_ = true;  // off the flight deck: the mission ends back on it
    if (!startMission(entry.mission->id)) hubNote_ = "THE MISSION COULD NOT START - SEE THE LOG";
    return;
  }
  const erebus::GearEntry entry = erebus::gearFor(profile_, *content_, hubStock_)[cursor_];
  const std::string& id = entry.weapon->id;
  if (!entry.owned) {
    if (Status s = erebus::buyWeapon(profile_, *content_, id); !s) {
      hubNote_ = entry.affordable ? upper(s.error().message) : "NOT ENOUGH CHITS";
      return;
    }
    hubNote_ = std::format("BOUGHT - {}", upper(entry.weapon->name));
  }
  if (Status s = erebus::equipWeapon(profile_, *content_, id); s) {
    hubNote_ = std::format("{} - EQUIPPED", upper(entry.weapon->name));
  }
  save();
}

void ErebusGame::extract(render::FrameData& frame, f64 alpha) {
  if (space_) space_->extract(frame, alpha);
  else if (place_) place_->extract(frame, alpha);
}

bool ErebusGame::consumesEscape() const {
  switch (screen_) {
    case Screen::SlotSelect: return false;  // Escape on the first screen quits
    case Screen::Playing: return space_ ? space_->consumesEscape() : place_ && place_->consumesEscape();
    default: return true;
  }
}

// ------------------------------------------------------------------ drawing

void ErebusGame::drawHud(render::OverlayList& overlay, glm::vec2 screen) {
  if (space_) space_->drawHud(overlay, screen);
  else if (place_) place_->drawHud(overlay, screen);
  if (screen_ != Screen::Playing) {
    // Over a place, a veil; with nothing behind, the night sky's colour.
    hud::rect(overlay, {0.0f, 0.0f}, screen, place_ || space_ ? glm::vec4(0.0f, 0.0f, 0.0f, 0.55f) : glm::vec4(0.03f, 0.035f, 0.05f, 1.0f));
  }
  switch (screen_) {
    case Screen::SlotSelect:
    case Screen::ConfirmDelete: drawSlotSelect(overlay, screen); break;
    case Screen::NewRecord: drawNewRecord(overlay, screen); break;
    case Screen::Debrief: drawDebrief(overlay, screen); break;
    case Screen::Hub: drawHub(overlay, screen); break;
    case Screen::Notice: drawNotice(overlay, screen); break;
    case Screen::Connecting: drawConnecting(overlay, screen); break;
    case Screen::Playing:
      if (!inMission_ && !space_) {
        const std::string chits = std::format("{}  -  {} CHITS", profile_.name, profile_.chits);
        hud::text(overlay, chits, {24.0f, 14.0f}, 2.0f, kDim);
      }
      break;
  }
}

void ErebusGame::drawSlotSelect(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 cx = screen.x * 0.5f;
  hud::textCentred(overlay, "EREBUS CRADLE", cx, 70.0f, 5.0f, kAccent);
  hud::textCentred(overlay, "SELECT A RECORD", cx, 130.0f, 2.0f, kDim);
  const f32 width = std::min(640.0f, screen.x - 48.0f), left = cx - width * 0.5f;
  for (u32 i = 0; i < erebus::ProfileStore::kSlots; ++i) {
    const f32 top = 180.0f + static_cast<f32>(i) * 96.0f;
    panel(overlay, {left, top}, {width, 80.0f});
    if (i == cursor_) hud::rect(overlay, {left, top}, {width, 80.0f}, {0.85f, 0.95f, 1.0f, 0.08f});
    hud::text(overlay, std::format("{}", i + 1), {left + 18.0f, top + 22.0f}, 4.0f, i == cursor_ ? kAccent : kDim);
    const std::optional<erebus::Profile>& p = slots_[i];
    if (!p || p->classId.empty()) {
      hud::text(overlay, "EMPTY - A NEW RECORD", {left + 70.0f, top + 28.0f}, 2.0f, kDim);
      continue;
    }
    const erebus::ClassDef* doctrine = content_->playerClass(p->classId);
    const i32 rank = content_->rankIndexForXp(p->xp);
    const std::string rankName = rank >= 0 ? content_->ranks()[static_cast<usize>(rank)].name : std::string();
    hud::text(overlay, upper(p->name), {left + 70.0f, top + 14.0f}, 3.0f, kAccent);
    hud::text(overlay,
              std::format("{}  {}  -  {} XP  -  {} CHITS  -  {} DONE", doctrine ? doctrine->name : upper(p->classId),
                          upper(rankName), p->xp, p->chits, p->completedMissions.size()),
              {left + 70.0f, top + 48.0f}, 2.0f, kDim);
  }
  const f32 bottom = 180.0f + 3.0f * 96.0f + 20.0f;
  if (screen_ == Screen::ConfirmDelete) {
    hud::textCentred(overlay, std::format("DELETE RECORD {}?  Y / N", cursor_ + 1), cx, bottom, 3.0f, kBad);
  } else {
    hud::textCentred(overlay, "1 2 3 OR UP DOWN AND ENTER  -  D DELETES  -  ESCAPE QUITS", cx, bottom, 2.0f, kDim);
  }
}

void ErebusGame::drawNewRecord(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 cx = screen.x * 0.5f;
  hud::textCentred(overlay, "NEW RECORD", cx, 70.0f, 4.0f, kAccent);
  hud::textCentred(overlay, "CHOOSE A DOCTRINE. IT IS FOR GOOD.", cx, 120.0f, 2.0f, kDim);
  const std::vector<erebus::ClassDef>& classes = content_->classes();
  const f32 cardW = std::min(300.0f, (screen.x - 64.0f) / static_cast<f32>(std::max<usize>(1, classes.size())) - 16.0f);
  const f32 total = static_cast<f32>(classes.size()) * (cardW + 16.0f) - 16.0f;
  for (usize i = 0; i < classes.size(); ++i) {
    const erebus::ClassDef& c = classes[i];
    const f32 left = cx - total * 0.5f + static_cast<f32>(i) * (cardW + 16.0f), top = 170.0f;
    panel(overlay, {left, top}, {cardW, 300.0f});
    const bool on = i == cursor_;
    if (on) hud::rect(overlay, {left, top}, {cardW, 300.0f}, glm::vec4(c.accent, 0.12f));
    hud::text(overlay, std::format("{}  {}", i + 1, c.name), {left + 16.0f, top + 16.0f}, 3.0f,
              on ? glm::vec4(c.accent, 1.0f) : kDim);
    hud::text(overlay, upper(c.role), {left + 16.0f, top + 52.0f}, 2.0f, kDim);
    f32 y = top + 84.0f;
    for (const std::string& line : hud::wrap(upper(c.tagline), 2.0f, cardW - 32.0f)) {
      hud::text(overlay, line, {left + 16.0f, y}, 2.0f, kAccent);
      y += 20.0f;
    }
    y += 10.0f;
    const erebus::WeaponDef* w = content_->weapon(c.weaponId);
    hud::text(overlay, std::format("INTEGRITY {}", static_cast<i32>(c.hp)), {left + 16.0f, y}, 2.0f, kDim);
    hud::text(overlay, std::format("ARMOUR {}%", static_cast<i32>(c.damageReduction * 100.0f)), {left + 16.0f, y + 22.0f}, 2.0f, kDim);
    hud::text(overlay, w ? upper(w->name) : upper(c.weaponId), {left + 16.0f, y + 44.0f}, 2.0f, kDim);
    hud::text(overlay, upper(c.abilityName), {left + 16.0f, y + 66.0f}, 2.0f, kDim);
  }
  hud::textCentred(overlay, "1 2 3 OR LEFT RIGHT  -  ENTER CHOOSES  -  ESCAPE BACK", cx, 500.0f, 2.0f, kDim);
}

void ErebusGame::drawDebrief(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 cx = screen.x * 0.5f, width = std::min(560.0f, screen.x - 48.0f), left = cx - width * 0.5f;
  const erebus::MissionDef* m = content_->mission(result_.missionId);
  panel(overlay, {left, 120.0f}, {width, 320.0f});
  hud::textCentred(overlay, result_.completed ? "MISSION COMPLETE" : "MISSION FAILED", cx, 140.0f, 4.0f,
                   result_.completed ? kGood : kBad);
  if (m != nullptr) hud::textCentred(overlay, m->name, cx, 190.0f, 3.0f, kAccent);
  f32 y = 240.0f;
  auto line = [&](const std::string& text, glm::vec4 colour) {
    hud::textCentred(overlay, text, cx, y, 2.0f, colour);
    y += 28.0f;
  };
  line(std::format("CYBERS DOWN  {}", result_.kills), kAccent);
  line(std::format("+{} XP", result_.xp), kAccent);
  if (result_.chits > 0) line(std::format("+{} CHITS", result_.chits), kGood);
  for (const std::string& id : result_.weapons) {
    const erebus::WeaponDef* w = content_->weapon(id);
    line(std::format("NEW WEAPON - {}", w ? upper(w->name) : upper(id)), kWarn);
  }
  if (!result_.promotedTo.empty()) line(std::format("PROMOTED - {}", upper(result_.promotedTo)), kGood);
  hud::textCentred(overlay, "ENTER TO CONTINUE", cx, 410.0f, 2.0f, kDim);
}

void ErebusGame::drawHub(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 width = std::min(760.0f, screen.x - 48.0f), left = screen.x * 0.5f - width * 0.5f, top = 60.0f;
  panel(overlay, {left, top}, {width, screen.y - top * 2.0f});
  hud::text(overlay, hubHost_, {left + 24.0f, top + 18.0f}, 4.0f, kAccent);
  hud::text(overlay, hubTitle_, {left + 24.0f, top + 60.0f}, 2.0f, kDim);
  const std::string chits = std::format("{} CHITS", profile_.chits);
  hud::text(overlay, chits, {left + width - 24.0f - hud::textWidth(chits, 2.0f), top + 24.0f}, 2.0f, kWarn);
  const std::string tabs = hubTab_ == HubTab::Route ? "[ ROUTE ]   GEAR" : "  ROUTE   [ GEAR ]";
  hud::text(overlay, tabs, {left + 24.0f, top + 96.0f}, 2.0f, kAccent);

  f32 y = top + 136.0f;
  if (hubTab_ == HubTab::Route) {
    const std::vector<erebus::RouteEntry> route = erebus::routeFor(profile_, *content_, station_);
    for (usize i = 0; i < route.size(); ++i) {
      const erebus::RouteEntry& e = route[i];
      using S = erebus::RouteEntry::Status;
      const char* status = e.status == S::Done ? "DONE" : e.status == S::Next ? "NEXT" : "LOCKED";
      const glm::vec4 colour = !erebus::canLaunch(e) ? kDim : e.status == S::Next ? kGood : kAccent;
      if (i == cursor_) hud::rect(overlay, {left + 12.0f, y - 6.0f}, {width - 24.0f, 30.0f}, {0.85f, 0.95f, 1.0f, 0.1f});
      hud::text(overlay, std::format("{:>2}  {}", e.mission->campaignIndex, e.mission->name), {left + 24.0f, y}, 2.0f, colour);
      const std::string right = e.playable ? status : std::format("{} - NOT PORTED", status);
      hud::text(overlay, right, {left + width - 24.0f - hud::textWidth(right, 2.0f), y}, 2.0f, colour);
      y += 32.0f;
    }
    if (cursor_ < route.size()) {
      for (const std::string& l : hud::wrap(upper(route[cursor_].mission->brief), 2.0f, width - 48.0f)) {
        hud::text(overlay, l, {left + 24.0f, y + 10.0f}, 2.0f, kDim);
        y += 22.0f;
      }
    }
  } else {
    const std::vector<erebus::GearEntry> gear = erebus::gearFor(profile_, *content_, hubStock_);
    for (usize i = 0; i < gear.size() && y < screen.y - 160.0f; ++i) {
      const erebus::GearEntry& e = gear[i];
      if (i == cursor_) hud::rect(overlay, {left + 12.0f, y - 6.0f}, {width - 24.0f, 30.0f}, {0.85f, 0.95f, 1.0f, 0.1f});
      const glm::vec4 colour = e.equipped ? kGood : e.owned ? kAccent : e.affordable ? kWarn : kDim;
      hud::text(overlay, upper(e.weapon->name), {left + 24.0f, y}, 2.0f, colour);
      const std::string right = e.equipped ? "EQUIPPED" : e.owned ? "OWNED" : std::format("{} CHITS", e.weapon->cost);
      hud::text(overlay, right, {left + width - 24.0f - hud::textWidth(right, 2.0f), y}, 2.0f, colour);
      y += 32.0f;
    }
  }
  if (!hubNote_.empty()) hud::text(overlay, hubNote_, {left + 24.0f, screen.y - top - 76.0f}, 2.0f, kWarn);
  hud::text(overlay, "UP DOWN  -  ENTER  -  TAB SWITCHES  -  Q OR ESCAPE LEAVES", {left + 24.0f, screen.y - top - 40.0f},
            2.0f, kDim);
}

void ErebusGame::drawNotice(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 cx = screen.x * 0.5f, width = std::min(620.0f, screen.x - 48.0f), left = cx - width * 0.5f;
  const std::vector<std::string> lines = hud::wrap(upper(noticeBody_), 2.0f, width - 48.0f);
  const f32 height = 120.0f + 22.0f * static_cast<f32>(lines.size());
  const f32 top = screen.y * 0.5f - height * 0.5f;
  panel(overlay, {left, top}, {width, height});
  hud::text(overlay, noticeHeading_, {left + 24.0f, top + 20.0f}, 3.0f, kWarn);
  f32 y = top + 62.0f;
  for (const std::string& l : lines) {
    hud::text(overlay, l, {left + 24.0f, y}, 2.0f, kAccent);
    y += 22.0f;
  }
  hud::text(overlay, "ENTER", {left + 24.0f, top + height - 32.0f}, 2.0f, kDim);
}

void ErebusGame::drawConnecting(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 cx = screen.x * 0.5f, width = std::min(620.0f, screen.x - 48.0f), left = cx - width * 0.5f;
  const f32 top = screen.y * 0.5f - 70.0f;
  panel(overlay, {left, top}, {width, 140.0f});
  hud::text(overlay, "CO-OP", {left + 24.0f, top + 20.0f}, 3.0f, kAccent);
  const std::string to = std::format("CONNECTING TO {}:{} AS {}", upper(coopAddress_->host), coopAddress_->port,
                                     upper(profile_.name));
  hud::text(overlay, to, {left + 24.0f, top + 62.0f}, 2.0f, kAccent);
  hud::text(overlay, "ESCAPE  BACK", {left + 24.0f, top + 108.0f}, 2.0f, kDim);
}

void ErebusGame::logSummary() {
  if (space_) space_->logSummary();
  if (place_) place_->logSummary();
  if (coop_) {
    const erebus::CoopClientStats stats = coop_->stats();
    log::info(Category::Game, "erebus co-op: slot {}, at \"{}\", {} snapshots, prediction {} confirmed / {} corrected",
              coop_->slot() + 1, coop_->place().id, stats.snapshots, stats.prediction.confirmed,
              stats.prediction.corrections);
  }
  log::info(Category::Game, "erebus game: slot {}, {} ({}), {} mission(s) played, {} complete, {} save(s); {} done in "
            "the record, {} chits, {} xp",
            slot_ + 1, profile_.name, profile_.classId.empty() ? "no doctrine" : profile_.classId, missionsPlayed_,
            missionsCompleted_, saves_, profile_.completedMissions.size(), profile_.chits, profile_.xp);
}

}  // namespace playground::app
