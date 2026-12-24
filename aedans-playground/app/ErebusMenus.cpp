// =============================================================================
//  ErebusMenus.cpp — the menus this build adds to Erebus Cradle (ErebusGame.h):
//
//    THE FIRST SCREEN'S TABS   RECORDS (the slots), CHARACTER (the highlighted
//                              record's armour, paint and visor colour, with
//                              the Strider turning beside them), SETTINGS.
//                              Tab moves between them.
//    SETTINGS                  graphics, model detail, the mouse, the sound,
//                              every key (two each; Enter, then press the
//                              new one), switching character, quitting.
//                              Kept in settings.cfg (game/erebus/Settings.h).
//    THE PAUSE MENU            Escape in play: resume, the settings, leave
//                              the mission, switch character, quit. Alone the
//                              world waits; online it goes on.
// =============================================================================

#include "ErebusGame.h"
#include "Figures.h"
#include "PlayerSettings.h"
#include "Quality.h"

#include "playground/core/Log.h"
#include "playground/engine/Camera.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/game/erebus/Settings.h"
#include "playground/render/Environment.h"
#include "playground/render/Overlay.h"

#include <algorithm>
#include <cctype>
#include <cmath>
#include <format>
#include <functional>
#include <type_traits>

#include <glm/ext/matrix_transform.hpp>
#include <glm/geometric.hpp>

namespace playground::app {
namespace {

using log::Category;
using platform::Key;
namespace erebus = game::erebus;
namespace hud = render::overlay;

const glm::vec4 kBright{0.90f, 0.95f, 1.0f, 0.98f};
const glm::vec4 kDim{0.58f, 0.64f, 0.72f, 0.9f};
const glm::vec4 kGold{0.95f, 0.85f, 0.35f, 0.98f};
const glm::vec4 kLive{0.45f, 0.95f, 0.6f, 0.98f};
const glm::vec4 kWarn{0.98f, 0.45f, 0.4f, 0.98f};
const glm::vec4 kSelected{0.16f, 0.22f, 0.30f, 0.9f};
const glm::vec4 kRow{0.10f, 0.12f, 0.15f, 0.6f};

bool pressedAny(const platform::InputState& input, std::initializer_list<Key> keys) {
  return std::any_of(keys.begin(), keys.end(), [&](Key k) { return input.pressed(k); });
}

std::string upper(std::string text) {
  std::transform(text.begin(), text.end(), text.begin(), [](unsigned char c) { return static_cast<char>(std::toupper(c)); });
  return text;
}

bool selectable(const auto& row) { return row.kind != std::remove_cvref_t<decltype(row)>::Kind::Header; }

// Steps through a list to the next (or previous) entry after `current`.
template <class T>
usize stepIn(const std::vector<T>& list, usize current, int step) {
  if (list.empty()) return 0;
  const auto n = static_cast<i64>(list.size());
  return static_cast<usize>(((static_cast<i64>(current) + step) % n + n) % n);
}

}  // namespace

// ------------------------------------------------------------------ settings

std::vector<ErebusGame::SettingsRow> ErebusGame::settingsRows() const {
  using K = SettingsRow::Kind;
  std::vector<SettingsRow> rows;
  rows.push_back({.kind = K::Header, .heading = "DISPLAY AND SOUND"});
  for (K k : {K::Graphics, K::Models, K::Mouse, K::Invert, K::Volume}) rows.push_back({.kind = k});
  rows.push_back({.kind = K::Header, .heading = "CONTROLS"});
  for (usize i = 0; i < erebus::bindableActions().size(); ++i) rows.push_back({.kind = K::Key, .action = i});
  rows.push_back({.kind = K::ResetKeys});
  rows.push_back({.kind = K::Header, .heading = "GAME"});
  rows.push_back({.kind = K::SwitchRecord});
  rows.push_back({.kind = K::Quit});
  return rows;
}

void ErebusGame::saveSettings() {
  if (Status s = playerSettings().save(saveFolder_ / "settings.cfg"); !s) {
    log::warn(Category::Game, "settings not saved: {}", s.error().message);
  }
}

void ErebusGame::applySettings() {
  if (place_) place_->applySettings();
  if (space_) space_->applySettings();
  if (sound_ != nullptr) sound_->setMasterVolume(playerSettings().volume);
}

void ErebusGame::changeSetting(const SettingsRow& row, int step) {
  using K = SettingsRow::Kind;
  erebus::Settings& s = playerSettings();
  switch (row.kind) {
    case K::Graphics: {
      const auto q = static_cast<u8>((static_cast<int>(quality()) + step + 3) % 3);
      quality() = static_cast<Quality>(q);
      s.graphics = q;
      lastQuality_ = q;
      break;
    }
    case K::Models: {
      const erebus::ModelDetail now = s.models.value_or(integratedGpu_ ? erebus::ModelDetail::Light : erebus::ModelDetail::Full);
      s.models = now == erebus::ModelDetail::Full ? erebus::ModelDetail::Light : erebus::ModelDetail::Full;
      break;
    }
    case K::Mouse: s.mouseSpeed = std::clamp(s.mouseSpeed + 0.25f * static_cast<f32>(step), 0.25f, 3.0f); break;
    case K::Invert: s.invertLook = !s.invertLook; break;
    case K::Volume:
      s.volume = std::clamp(std::round((s.volume + 0.1f * static_cast<f32>(step)) * 10.0f) / 10.0f, 0.0f, 1.0f);
      break;
    default: return;
  }
  saveSettings();
  applySettings();
  ui(erebus::Sfx::UiMove);
}

bool ErebusGame::updateSettingsPage(const platform::InputState& input) {
  using K = SettingsRow::Kind;
  const std::vector<SettingsRow> rows = settingsRows();
  auto skipHeaders = [&](int dir) {
    for (usize guard = 0; guard < rows.size() && !selectable(rows[settingsCursor_]); ++guard) {
      settingsCursor_ = static_cast<u32>(stepIn(rows, settingsCursor_, dir));
    }
  };
  settingsCursor_ = std::min<u32>(settingsCursor_, static_cast<u32>(rows.size() - 1));
  skipHeaders(1);
  const SettingsRow& row = rows[settingsCursor_];

  // Waiting for the new key: the next key or button pressed is it (Escape
  // leaves the old one; an F key, or a mouse button for movement, is not taken).
  if (settingsCapture_) {
    if (input.pressed(Key::Escape)) {
      settingsCapture_ = false;
      ui(erebus::Sfx::UiBack);
      return true;
    }
    const erebus::BindableAction& action = erebus::bindableActions()[row.action];
    if (std::optional<engine::InputSource> source = erebus::pressedSource(input)) {
      if (erebus::bindable(*source, action.keysOnly)) {
        playerSettings().bind(action.id, settingsColumn_, *source);
        settingsCapture_ = false;
        saveSettings();
        applySettings();
        ui(erebus::Sfx::UiSelect);
      } else {
        ui(erebus::Sfx::UiDeny);
      }
    }
    return true;
  }

  if (input.pressed(Key::Escape)) {
    confirmRow_ = -1;
    ui(erebus::Sfx::UiBack);
    return false;
  }
  if (input.pressed(Key::Up) || input.pressed(Key::Down)) {
    const int dir = input.pressed(Key::Up) ? -1 : 1;
    settingsCursor_ = static_cast<u32>(stepIn(rows, settingsCursor_, dir));
    skipHeaders(dir);
    confirmRow_ = -1;
    ui(erebus::Sfx::UiMove);
    return true;
  }
  const bool enter = pressedAny(input, {Key::Enter, Key::Space});
  const int step = input.pressed(Key::Left) ? -1 : input.pressed(Key::Right) ? 1 : 0;
  switch (row.kind) {
    case K::Key:
      if (step != 0) {
        settingsColumn_ = step < 0 ? 0u : 1u;
        ui(erebus::Sfx::UiMove);
      } else if (enter) {
        settingsCapture_ = true;
        ui(erebus::Sfx::UiSelect);
      } else if (input.pressed(Key::Backspace)) {
        playerSettings().unbind(erebus::bindableActions()[row.action].id, settingsColumn_);
        saveSettings();
        applySettings();
        ui(erebus::Sfx::UiBack);
      }
      break;
    case K::ResetKeys:
      if (enter) {
        playerSettings().resetKeys();
        saveSettings();
        applySettings();
        ui(erebus::Sfx::UiSelect);
      }
      break;
    case K::SwitchRecord:
    case K::Quit:
      if (!enter) break;
      if (!place_ && !space_) {  // the first screen: nothing to lose
        if (row.kind == K::Quit) quitGame();
        else frontTab_ = FrontTab::Records;
        break;
      }
      // In a mission, a second press: what it has done so far is not kept.
      if (inMission_ && confirmRow_ != static_cast<i32>(settingsCursor_)) {
        confirmRow_ = static_cast<i32>(settingsCursor_);
        ui(erebus::Sfx::UiDeny);
        break;
      }
      if (row.kind == K::Quit) quitGame();
      else switchRecord();
      break;
    default:
      if (step != 0) changeSetting(row, step);
      else if (enter) changeSetting(row, 1);
      break;
  }
  return true;
}

void ErebusGame::drawSettingsPage(render::OverlayList& overlay, glm::vec2 screen, f32 top) const {
  using K = SettingsRow::Kind;
  const std::vector<SettingsRow> rows = settingsRows();
  const erebus::Settings& s = playerSettings();
  const f32 cx = screen.x * 0.5f;
  const f32 width = std::min(820.0f, screen.x - 80.0f);
  const f32 left = cx - width * 0.5f;
  constexpr f32 kRowH = 34.0f;
  const auto visible = static_cast<usize>(std::max(4.0f, (screen.y - top - 110.0f) / kRowH));
  const usize cursor = std::min<usize>(settingsCursor_, rows.size() - 1);
  const usize first = rows.size() <= visible ? 0 : std::min(cursor > visible / 2 ? cursor - visible / 2 : 0, rows.size() - visible);
  const usize last = std::min(rows.size(), first + visible);
  const f32 valueX = left + width * 0.50f;
  const f32 keyW = width * 0.22f;

  auto label = [&](const SettingsRow& row) -> std::string {
    switch (row.kind) {
      case K::Graphics: return "GRAPHICS QUALITY";
      case K::Models: return "MODEL DETAIL";
      case K::Mouse: return "MOUSE SPEED";
      case K::Invert: return "INVERT LOOK";
      case K::Volume: return "VOLUME";
      case K::Key: return std::string(erebus::bindableActions()[row.action].label);
      case K::ResetKeys: return "RESET CONTROLS";
      case K::SwitchRecord: return "SWITCH CHARACTER (SAVE SLOTS)";
      case K::Quit: return "QUIT GAME";
      default: return row.heading;
    }
  };
  auto value = [&](const SettingsRow& row) -> std::string {
    switch (row.kind) {
      case K::Graphics: return qualityName(quality());
      case K::Models: {
        const erebus::ModelDetail m = s.models.value_or(integratedGpu_ ? erebus::ModelDetail::Light : erebus::ModelDetail::Full);
        return std::string(m == erebus::ModelDetail::Full ? "FULL" : "LIGHT") + (s.models ? "" : " (AUTO)");
      }
      case K::Mouse: return std::format("{:.2f}", s.mouseSpeed);
      case K::Invert: return s.invertLook ? "ON" : "OFF";
      case K::Volume: return std::format("{}%", static_cast<int>(std::lround(s.volume * 100.0f)));
      case K::ResetKeys: return "ENTER";
      case K::SwitchRecord: return "ENTER";
      case K::Quit: return "ENTER";
      default: return "";
    }
  };

  if (first > 0) hud::textCentred(overlay, "- MORE ABOVE -", cx, top - 22.0f, 1.6f, kDim);
  f32 y = top;
  for (usize i = first; i < last; ++i) {
    const SettingsRow& row = rows[i];
    const bool sel = i == cursor;
    if (row.kind == K::Header) {
      hud::text(overlay, row.heading, {left, y + 10.0f}, 2.0f, kGold);
      hud::rect(overlay, {left, y + kRowH - 6.0f}, {width, 2.0f}, glm::vec4(0.95f, 0.85f, 0.35f, 0.35f));
      y += kRowH;
      continue;
    }
    hud::rect(overlay, {left, y}, {width, kRowH - 6.0f}, sel ? kSelected : kRow);
    if (sel) hud::rect(overlay, {left, y}, {4.0f, kRowH - 6.0f}, kBright);
    const glm::vec4 name = row.kind == K::Quit && sel ? kWarn : sel ? kBright : kDim;
    hud::text(overlay, label(row), {left + 16.0f, y + 7.0f}, 2.0f, name);
    if (row.kind == K::Key) {
      const auto& keys = s.keys[row.action];
      for (u32 c = 0; c < 2; ++c) {
        const f32 bx = valueX + static_cast<f32>(c) * (keyW + 12.0f);
        const bool on = sel && settingsColumn_ == c;
        hud::rect(overlay, {bx, y + 2.0f}, {keyW, kRowH - 10.0f},
                  on ? glm::vec4(0.30f, 0.40f, 0.52f, 0.95f) : glm::vec4(0.06f, 0.07f, 0.09f, 0.8f));
        const bool waiting = on && settingsCapture_;
        const std::string text = waiting ? std::string("PRESS A KEY") : erebus::sourceName(keys[c]);
        hud::textCentred(overlay, text, bx + keyW * 0.5f, y + 7.0f, 1.8f, waiting ? kGold : on ? kBright : kDim);
      }
    } else {
      const std::string v = value(row);
      hud::text(overlay, sel && row.kind != K::ResetKeys && row.kind != K::SwitchRecord && row.kind != K::Quit
                             ? "<  " + v + "  >"
                             : v,
                {valueX, y + 7.0f}, 2.0f, sel ? kBright : kDim);
      if (row.kind == K::Models) {
        hud::text(overlay, "CHANGES AT THE NEXT START", {left + width - hud::textWidth("CHANGES AT THE NEXT START", 1.5f) - 12.0f, y + 9.0f},
                  1.5f, kDim);
      }
    }
    y += kRowH;
  }
  if (last < rows.size()) hud::textCentred(overlay, "- MORE BELOW -", cx, y + 2.0f, 1.6f, kDim);

  // What the keys do here, and the question when there is one.
  const SettingsRow& row = rows[cursor];
  std::string hint;
  if (settingsCapture_) {
    hint = "PRESS THE NEW KEY OR MOUSE BUTTON FOR " + label(row) + "   ESCAPE CANCELS";
  } else if (row.kind == K::Key) {
    hint = "LEFT / RIGHT KEY 1 OR 2   ENTER CHANGE   BACKSPACE CLEAR   ESCAPE BACK";
  } else if (row.kind == K::ResetKeys || row.kind == K::SwitchRecord || row.kind == K::Quit) {
    hint = "UP / DOWN CHOOSE   ENTER DO IT   ESCAPE BACK";
  } else {
    hint = "UP / DOWN CHOOSE   LEFT / RIGHT CHANGE   ESCAPE BACK";
  }
  hud::textCentred(overlay, hint, cx, screen.y - 76.0f, 1.8f, settingsCapture_ ? kGold : kDim);
  if (confirmRow_ == static_cast<i32>(cursor)) {
    hud::textCentred(overlay, "PRESS ENTER AGAIN - THIS MISSION'S PROGRESS WILL NOT BE KEPT", cx, screen.y - 50.0f, 1.8f, kWarn);
  } else {
    hud::textCentred(overlay, "SPACE FLIGHT USES THE SAME KEYS: FORWARD THRUST, JUMP RISE, CROUCH SINK, SPRINT BOOST, USE DOCK", cx,
                     screen.y - 50.0f, 1.5f, kDim);
  }
}

// ------------------------------------------------------------------ the first screen's tabs

void ErebusGame::drawFrontTabs(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 cx = screen.x * 0.5f;
  const bool preview = showingPreview();
  const f32 titleX = preview ? screen.x * 0.26f : cx;
  hud::textCentred(overlay, "EREBUS CRADLE", titleX, 52.0f, preview ? 4.6f : 6.0f, kBright);
  constexpr const char* kNames[] = {"RECORDS", "CHARACTER", "SETTINGS"};
  constexpr f32 kTabW = 200.0f, kGap = 14.0f;
  const f32 total = 3.0f * kTabW + 2.0f * kGap;
  f32 x = (preview ? titleX : cx) - total * 0.5f;
  x = std::max(x, 16.0f);
  for (u8 i = 0; i < 3; ++i) {
    const bool on = static_cast<u8>(frontTab_) == i;
    hud::rect(overlay, {x, 116.0f}, {kTabW, 38.0f}, on ? kSelected : glm::vec4(0.08f, 0.09f, 0.12f, 0.75f));
    hud::rect(overlay, {x, 151.0f}, {kTabW, 3.0f}, on ? kBright : glm::vec4(0.3f, 0.35f, 0.4f, 0.6f));
    hud::textCentred(overlay, kNames[i], x + kTabW * 0.5f, 126.0f, 2.2f, on ? kBright : kDim);
    x += kTabW + kGap;
  }
}

// ------------------------------------------------------------------ CHARACTER

bool ErebusGame::showingPreview() const {
  return screen_ == Screen::SlotSelect && frontTab_ == FrontTab::Character && !place_ && !space_ && previewReady_ &&
         cursor_ < slots_.size() && slots_[cursor_] && !slots_[cursor_]->classId.empty();
}

void ErebusGame::changeLook(u32 row, int step) {
  if (cursor_ >= slots_.size() || !slots_[cursor_]) return;
  erebus::Profile& p = *slots_[cursor_];
  if (row == 0) {  // ARMOUR: what the record owns
    std::vector<std::string> owned;
    for (const std::string& id : p.ownedArmor) {
      if (content_->armor(id) != nullptr) owned.push_back(id);
    }
    if (owned.empty()) return;
    const auto at = std::find(owned.begin(), owned.end(), p.equippedArmor);
    p.equippedArmor = owned[stepIn(owned, at == owned.end() ? 0 : static_cast<usize>(at - owned.begin()), step)];
  } else if (row == 1) {  // PAINT: none (the name's colour) and the palette
    std::vector<std::string> list{""};
    for (const Paint& paint : paints()) list.emplace_back(paint.id);
    const auto at = std::find(list.begin(), list.end(), p.paint);
    p.paint = list[stepIn(list, at == list.end() ? 0 : static_cast<usize>(at - list.begin()), step)];
  } else {  // VISOR AND HUD COLOUR: the cosmetics the record owns
    std::vector<std::string> owned;
    for (const std::string& id : p.ownedCosmetics) {
      if (content_->cosmetic(id) != nullptr) owned.push_back(id);
    }
    if (owned.empty()) return;
    const auto at = std::find(owned.begin(), owned.end(), p.equippedCosmetic);
    p.equippedCosmetic = owned[stepIn(owned, at == owned.end() ? 0 : static_cast<usize>(at - owned.begin()), step)];
  }
  if (Status s = store_->save(cursor_, p); !s) log::error(Category::Game, "slot {} not saved: {}", cursor_ + 1, s.error().message);
  ui(erebus::Sfx::UiMove);
}

void ErebusGame::updateCharacterTab(const platform::InputState& input) {
  if (input.pressed(Key::Escape)) {
    frontTab_ = FrontTab::Records;
    ui(erebus::Sfx::UiBack);
    return;
  }
  const Key digits[] = {Key::Num1, Key::Num2, Key::Num3};
  for (u32 i = 0; i < erebus::ProfileStore::kSlots; ++i) {
    if (input.pressed(digits[i]) && cursor_ != i) {
      cursor_ = i;
      ui(erebus::Sfx::UiMove);
    }
  }
  if (cursor_ >= slots_.size() || !slots_[cursor_] || slots_[cursor_]->classId.empty()) {
    if (pressedAny(input, {Key::Enter, Key::Space})) {  // an empty slot: make its record
      frontTab_ = FrontTab::Records;
      pickSlot(cursor_);
    }
    return;
  }
  if (input.pressed(Key::Up)) lookCursor_ = (lookCursor_ + 2) % 3;
  if (input.pressed(Key::Down)) lookCursor_ = (lookCursor_ + 1) % 3;
  if (input.pressed(Key::Left)) changeLook(lookCursor_, -1);
  if (input.pressed(Key::Right)) changeLook(lookCursor_, 1);
  if (pressedAny(input, {Key::Enter, Key::Space})) {
    frontTab_ = FrontTab::Records;
    pickSlot(cursor_);
  }
}

void ErebusGame::drawCharacterTab(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 left = 56.0f;
  const f32 width = std::min(screen.x * 0.52f - 90.0f, 560.0f);
  if (cursor_ >= slots_.size() || !slots_[cursor_] || slots_[cursor_]->classId.empty()) {
    hud::textCentred(overlay, std::format("SLOT {} IS EMPTY", cursor_ + 1), screen.x * 0.5f, 240.0f, 3.0f, kBright);
    hud::textCentred(overlay, "ENTER MAKES A NEW RECORD HERE   1 2 3 ANOTHER SLOT", screen.x * 0.5f, 290.0f, 2.0f, kDim);
    return;
  }
  const erebus::Profile& p = *slots_[cursor_];
  const erebus::ClassDef* doctrine = content_->playerClass(p.classId);
  const glm::vec4 accent(doctrine != nullptr ? doctrine->accent : glm::vec3(0.85f, 0.95f, 1.0f), 0.98f);
  hud::text(overlay, std::format("SLOT {}", cursor_ + 1), {left, 182.0f}, 1.8f, kDim);
  hud::text(overlay, upper(p.name), {left, 204.0f}, 3.2f, kBright);
  hud::text(overlay, doctrine != nullptr ? upper(doctrine->name) + " STRIDER" : upper(p.classId), {left, 240.0f}, 2.2f, accent);

  struct Line {
    const char* label;
    std::string value, detail;
    glm::vec3 swatch{-1.0f};
  };
  Line lines[3];
  const erebus::ArmorDef* armour = content_->armor(p.equippedArmor);
  lines[0] = {"ARMOUR", armour != nullptr ? upper(armour->name) : upper(p.equippedArmor),
              armour != nullptr ? std::format("+{} HEALTH{}", static_cast<int>(armour->hpBonus),
                                              armour->damageReduction > 0.0f
                                                  ? std::format(", {}% LESS DAMAGE", static_cast<int>(armour->damageReduction * 100.0f))
                                                  : std::string())
                                : std::string()};
  const glm::vec3 paint = paintColour(p.paint);
  std::string paintName = "FROM YOUR NAME";
  for (const Paint& each : paints()) {
    if (each.id == p.paint) paintName = std::string(each.name);
  }
  const glm::vec3 shown = glm::length(paint) > 0.0f ? paint : operativeColour(std::hash<std::string>{}(p.name));
  lines[1] = {"PAINT", paintName, "THE COLOUR OF YOUR PLATES", shown};
  const erebus::CosmeticDef* cosmetic = content_->cosmetic(p.equippedCosmetic);
  lines[2] = {"VISOR AND HUD COLOUR", cosmetic != nullptr ? upper(cosmetic->name) : upper(p.equippedCosmetic),
              "YOUR VISOR'S LIGHT, AND THE HUD IN PLAY",
              cosmetic != nullptr ? cosmetic->accent : glm::vec3(0.85f, 0.95f, 1.0f)};

  f32 y = 300.0f;
  for (u32 i = 0; i < 3; ++i) {
    const bool sel = i == lookCursor_;
    hud::rect(overlay, {left, y}, {width, 74.0f}, sel ? kSelected : kRow);
    if (sel) hud::rect(overlay, {left, y}, {4.0f, 74.0f}, kBright);
    hud::text(overlay, lines[i].label, {left + 16.0f, y + 8.0f}, 1.8f, sel ? kBright : kDim);
    const std::string v = sel ? "<  " + lines[i].value + "  >" : lines[i].value;
    hud::text(overlay, v, {left + 16.0f, y + 30.0f}, 2.4f, sel ? kBright : kDim);
    if (!lines[i].detail.empty()) hud::text(overlay, lines[i].detail, {left + 16.0f, y + 56.0f}, 1.4f, kDim);
    if (lines[i].swatch.x >= 0.0f) {
      hud::rect(overlay, {left + width - 54.0f, y + 18.0f}, {38.0f, 38.0f}, glm::vec4(0.9f, 0.95f, 1.0f, 0.5f));
      hud::rect(overlay, {left + width - 52.0f, y + 20.0f}, {34.0f, 34.0f}, glm::vec4(lines[i].swatch, 1.0f));
    }
    y += 86.0f;
  }
  const auto ownedArmour = std::count_if(p.ownedArmor.begin(), p.ownedArmor.end(), [&](const std::string& id) { return content_->armor(id) != nullptr; });
  hud::text(overlay, std::format("{} OF {} ARMOURS OWNED - MORE AT ONDO'S COUNTER", ownedArmour, content_->armor().size()),
            {left, y + 4.0f}, 1.5f, kDim);
  hud::text(overlay, "1 2 3 SLOT   UP / DOWN CHOOSE   LEFT / RIGHT CHANGE", {left, screen.y - 84.0f}, 1.8f, kDim);
  hud::text(overlay, "ENTER PLAY   TAB SETTINGS   ESCAPE BACK", {left, screen.y - 58.0f}, 1.8f, kDim);
}

void ErebusGame::extractCharacterPreview(render::FrameData& frame) {
  const erebus::Profile& p = *slots_[cursor_];
  const glm::vec3 sun = glm::normalize(glm::vec3(-0.55f, -0.9f, -0.7f));
  if (!previewEnvironment_) {
    if (Status s = renderer_.setEnvironment(render::ProceduralSky{.zenith = {0.05f, 0.06f, 0.08f},
                                                                  .horizon = {0.16f, 0.18f, 0.22f},
                                                                  .ground = {0.06f, 0.06f, 0.07f},
                                                                  .sunDirection = sun,
                                                                  .glowColour = {0.7f, 0.8f, 1.0f},
                                                                  .glowStrength = 0.2f},
                                           {});
        !s) {
      log::warn(Category::Game, "character preview sky: {}", s.error().message);
    }
    previewEnvironment_ = true;
  }
  // The figure stands at the origin; the camera looks a little to its left,
  // so it stands in the right half of the screen, clear of the menu.
  const engine::Camera camera{.projection = engine::Projection::Perspective,
                              .position = {-1.25f, 1.45f, 5.6f},
                              .target = {-1.25f, 0.95f, 0.0f},
                              .up = {0.0f, 1.0f, 0.0f},
                              .fovY = glm::radians(34.0f),
                              .nearPlane = 0.05f,
                              .farPlane = 60.0f};
  frame.viewProjection = camera.viewProjection(frame.viewportSize);
  frame.cameraPosition = camera.position;
  frame.sun = {.direction = sun, .colour = {1.0f, 0.95f, 0.88f}, .intensity = 4.2f};
  frame.ambient = glm::vec3(0.08f);
  frame.environmentIntensity = 1.0f;
  frame.drawSky = true;
  frame.fog = {};
  frame.toneMap = render::ToneMap::Aces;
  frame.exposure = 1.35f;
  const Quality q = quality();
  frame.bloom = {.enabled = q != Quality::Low, .threshold = 1.2f, .knee = 0.6f, .strength = 0.18f};
  frame.shadows = {.enabled = q != Quality::Low, .cascades = 2u, .maxDistance = 8.0f};
  frame.renderScale = q == Quality::Low ? kLowRenderScale : 1.0f;
  frame.depthOfField = {};

  const erebus::CosmeticDef* cosmetic = content_->cosmetic(p.equippedCosmetic);
  const glm::vec3 visor = cosmetic != nullptr ? cosmetic->accent : glm::vec3(0.85f, 0.95f, 1.0f);
  // A rim light behind, in the visor's colour, and the pedestal it stands on.
  frame.pointLights.push_back({.position = {0.8f, 2.2f, -2.0f}, .colour = visor, .intensity = 2.2f, .range = 5.0f});
  frame.pointLights.push_back({.position = {-1.8f, 1.8f, 2.6f}, .colour = {1.0f, 0.97f, 0.92f}, .intensity = 7.0f, .range = 9.0f});
  render::Material stone{.type = render::MaterialType::Textured, .baseColourFactor = {0.07f, 0.08f, 0.09f, 1.0f},
                         .metallicFactor = 0.6f, .roughnessFactor = 0.45f};
  frame.meshes.push_back({.mesh = pedestal_, .material = stone,
                          .transform = glm::scale(glm::translate(glm::mat4(1.0f), {0.0f, -0.06f, 0.0f}), {1.5f, 0.12f, 1.5f})});
  render::Material ring{.type = render::MaterialType::Emissive, .baseColourFactor = glm::vec4(visor, 1.0f)};
  ring.emissiveFactor = visor * 1.5f;  // only its edge shows, round the pedestal
  frame.meshes.push_back({.mesh = pedestal_, .material = ring,
                          .transform = glm::scale(glm::translate(glm::mat4(1.0f), {0.0f, -0.035f, 0.0f}), {1.56f, 0.02f, 1.56f}),
                          .castsShadow = false});

  const glm::vec3 paint = paintColour(p.paint);
  const std::string& gunId = p.equippedWeapon.empty() ? p.equippedSidearm : p.equippedWeapon;
  appendOperative(frame.meshes, previewMeshes_,
                  {.feet = {0.0f, 0.0f, 0.0f},
                   .yaw = previewSpin_,
                   .pitch = 0.0f,
                   .tint = glm::length(paint) > 0.0f ? paint : operativeColour(std::hash<std::string>{}(p.name)),
                   .light = visor,
                   .weapon = content_->weapon(gunId),
                   .armour = armourStyle(p.equippedArmor)});
}

// ------------------------------------------------------------------ the pause menu

void ErebusGame::applyOwnLook() {
  const erebus::CosmeticDef* c = content_->cosmetic(profile_.equippedCosmetic);
  place_->setOwnLook(c != nullptr ? c->accent : glm::vec3(0.85f, 0.95f, 1.0f), paintColour(profile_.paint),
                     armourStyle(profile_.equippedArmor));
}

bool ErebusGame::canPause() const {
  if (space_) return true;
  return place_ && !place_->cutsceneActive();
}

std::vector<ErebusGame::PauseItem> ErebusGame::pauseItems() const {
  std::vector<PauseItem> items{PauseItem::Resume, PauseItem::Settings};
  if (place_ && inMission_ && place_->canLeave()) items.push_back(PauseItem::Leave);
  items.push_back(PauseItem::SwitchRecord);
  items.push_back(PauseItem::Quit);
  return items;
}

void ErebusGame::openPause() {
  screen_ = Screen::Paused;
  pauseCursor_ = 0;
  pauseSettings_ = false;
  settingsCapture_ = false;
  confirmRow_ = -1;
  window_.setCursorCaptured(false);
  ui(erebus::Sfx::UiMove);
}

void ErebusGame::resume() {
  screen_ = Screen::Playing;
  pauseSettings_ = false;
  confirmRow_ = -1;
  window_.setCursorCaptured(true);
  applySettings();  // also forgets where the mouse was, so the view does not jump
  ui(erebus::Sfx::UiSelect);
}

void ErebusGame::updatePause(const platform::InputState& input) {
  if (pauseSettings_) {
    if (!updateSettingsPage(input)) pauseSettings_ = false;
    return;
  }
  const std::vector<PauseItem> items = pauseItems();
  pauseCursor_ = std::min<u32>(pauseCursor_, static_cast<u32>(items.size() - 1));
  if (input.pressed(Key::Escape)) {
    resume();
    return;
  }
  if (input.pressed(Key::Up) || input.pressed(Key::Down)) {
    pauseCursor_ = static_cast<u32>(stepIn(items, pauseCursor_, input.pressed(Key::Up) ? -1 : 1));
    confirmRow_ = -1;
    ui(erebus::Sfx::UiMove);
  }
  if (!pressedAny(input, {Key::Enter, Key::Space})) return;
  const PauseItem item = items[pauseCursor_];
  switch (item) {
    case PauseItem::Resume: resume(); break;
    case PauseItem::Settings:
      pauseSettings_ = true;
      settingsCursor_ = 0;
      settingsCapture_ = false;
      confirmRow_ = -1;
      ui(erebus::Sfx::UiSelect);
      break;
    case PauseItem::Leave:
      place_->leave();
      resume();
      break;
    case PauseItem::SwitchRecord:
    case PauseItem::Quit:
      // In a mission, a second press: what it has done so far is not kept.
      if (inMission_ && confirmRow_ != static_cast<i32>(100 + pauseCursor_)) {
        confirmRow_ = static_cast<i32>(100 + pauseCursor_);
        ui(erebus::Sfx::UiDeny);
        break;
      }
      if (item == PauseItem::Quit) quitGame();
      else switchRecord();
      break;
  }
}

void ErebusGame::drawPause(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 cx = screen.x * 0.5f;
  if (pauseSettings_) {
    hud::rect(overlay, {0.0f, 0.0f}, screen, {0.02f, 0.025f, 0.04f, 0.75f});
    hud::textCentred(overlay, "SETTINGS", cx, 40.0f, 4.0f, kBright);
    drawSettingsPage(overlay, screen, 112.0f);
    return;
  }
  const std::vector<PauseItem> items = pauseItems();
  const f32 width = 460.0f, rowH = 52.0f;
  const f32 height = 150.0f + rowH * static_cast<f32>(items.size());
  const f32 left = cx - width * 0.5f, top = std::max(40.0f, screen.y * 0.5f - height * 0.5f);
  hud::rect(overlay, {left, top}, {width, height}, {0.02f, 0.03f, 0.05f, 0.96f});
  hud::rect(overlay, {left, top}, {width, 3.0f}, kBright);
  hud::textCentred(overlay, coop_ ? "MENU" : "PAUSED", cx, top + 24.0f, 4.0f, kBright);
  hud::textCentred(overlay, coop_ ? "ONLINE - THE GAME GOES ON WITHOUT YOU" : upper(profile_.name), cx, top + 70.0f, 1.6f, kDim);
  f32 y = top + 104.0f;
  for (usize i = 0; i < items.size(); ++i) {
    const bool sel = i == pauseCursor_;
    const char* name = items[i] == PauseItem::Resume         ? "RESUME"
                       : items[i] == PauseItem::Settings     ? "SETTINGS"
                       : items[i] == PauseItem::Leave        ? "LEAVE MISSION"
                       : items[i] == PauseItem::SwitchRecord ? "SWITCH CHARACTER"
                                                             : "QUIT GAME";
    hud::rect(overlay, {left + 24.0f, y}, {width - 48.0f, rowH - 10.0f}, sel ? kSelected : kRow);
    if (sel) hud::rect(overlay, {left + 24.0f, y}, {4.0f, rowH - 10.0f}, kBright);
    hud::textCentred(overlay, name, cx, y + 11.0f, 2.4f,
                     sel && items[i] == PauseItem::Quit ? kWarn : sel ? kBright : kDim);
    y += rowH;
  }
  if (confirmRow_ == static_cast<i32>(100 + pauseCursor_)) {
    hud::textCentred(overlay, "PRESS ENTER AGAIN - THIS MISSION'S PROGRESS WILL NOT BE KEPT", cx, y + 12.0f, 1.6f, kWarn);
  } else {
    hud::textCentred(overlay, "UP / DOWN CHOOSE   ENTER SELECT   ESCAPE RESUME", cx, y + 12.0f, 1.6f, kDim);
  }
}

void ErebusGame::switchRecord() {
  if (place_ || space_ || coop_) save();  // the record as it stands (an unfinished mission banks nothing)
  space_.reset();
  place_.reset();  // before the co-op client whose world it draws
  if (coop_) coop_->disconnect(300);
  coop_.reset();
  if (hosted_) hosted_->shutdown(300);
  hosted_.reset();
  inMission_ = false;
  pauseSettings_ = false;
  confirmRow_ = -1;
  screen_ = Screen::SlotSelect;
  frontTab_ = FrontTab::Records;
  cursor_ = slot_;
  window_.setCursorCaptured(false);
  ui(erebus::Sfx::UiBack);
  log::info(Category::Game, "back to the records (slot {} saved)", slot_ + 1);
}

void ErebusGame::quitGame() {
  if (place_ || space_ || coop_) save();
  quit_ = true;
  log::info(Category::Game, "quit from the menu");
}

}  // namespace playground::app
