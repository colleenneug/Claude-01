#pragma once
// =============================================================================
//  Settings.h — the player's own choices, kept for every record alike in
//  settings.cfg beside the saves: graphics, model detail, the mouse, the
//  sound, and which keys do what.
//
//  THE KEYS: every action a player can rebind, with two keys each (KEY 1 and
//  KEY 2, as most games' control screens have). A key or a mouse button;
//  the four movement actions take keys only. Escape and the F keys are the
//  game's own and cannot be taken. Space flight reads the same actions:
//  forward and back are thrust and brake, jump and crouch rise and sink,
//  sprint boosts and use docks.
//
//    Settings s = Settings::load(folder / "settings.cfg");   // defaults if missing
//    engine::ActionMap controls = s.controls();             // what MissionScene reads
//    s.bind("jump", 0, platform::Key::F);  s.save(path);
//
//  The file is text, one `name = value` a line; anything it does not know
//  is skipped, so an older or newer game reads it without trouble.
// =============================================================================

#include "playground/core/Result.h"
#include "playground/core/Types.h"
#include "playground/engine/Actions.h"
#include "playground/platform/Input.h"

#include <array>
#include <filesystem>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <vector>

namespace playground::game::erebus {

// No key in that slot.
inline constexpr engine::InputSource kUnbound = platform::Key::Unknown;

// One action on the controls list.
struct BindableAction {
  std::string_view id;      // in settings.cfg: bind.<id>
  std::string_view label;   // on screen
  engine::InputSource key1, key2;  // the defaults
  bool keysOnly = false;    // movement: no mouse buttons
};

// Every action, in the order the controls list shows them.
[[nodiscard]] std::span<const BindableAction> bindableActions();
[[nodiscard]] const BindableAction* bindableAction(std::string_view id);

// "W", "SPACE", "LEFT SHIFT", "MOUSE 1" (left), "-" for none.
[[nodiscard]] std::string sourceName(const engine::InputSource& source);
[[nodiscard]] std::optional<engine::InputSource> parseSource(std::string_view name);
// Whether a player may put this on an action (not Escape, not an F key).
[[nodiscard]] bool bindable(const engine::InputSource& source, bool keysOnly);
// The key or mouse button pressed this frame that could be bound, if any.
[[nodiscard]] std::optional<engine::InputSource> pressedSource(const platform::InputState& input);

enum class ModelDetail : u8 { Full, Light };

struct Settings {
  // Graphics: 0 LOW, 1 MEDIUM, 2 HIGH. Empty until the player picks: the
  // game decides from the GPU (LOW on built-in graphics).
  std::optional<u8> graphics;
  // Character models: FULL detail, or the LIGHT copy for slower GPUs.
  // Empty until picked: LIGHT on built-in graphics, FULL otherwise.
  std::optional<ModelDetail> models;
  f32 mouseSpeed = 1.0f;   // 0.25 .. 3
  bool invertLook = false;  // mouse up looks down
  f32 volume = 1.0f;        // 0 .. 1

  // Each action's two keys, in bindableActions() order.
  std::vector<std::array<engine::InputSource, 2>> keys = defaultKeys();

  [[nodiscard]] static std::vector<std::array<engine::InputSource, 2>> defaultKeys();
  [[nodiscard]] static Settings load(const std::filesystem::path& file);  // defaults where missing
  [[nodiscard]] Status save(const std::filesystem::path& file) const;
  [[nodiscard]] static Settings parse(std::string_view text);
  [[nodiscard]] std::string serialise() const;

  // A key for an action's slot (0 or 1). The same key anywhere else is
  // taken off there first, so one press never does two things (KEY 2 of
  // ABILITY and KEY 1 of USE, both E, is the one pair the defaults share:
  // a mission has nothing to use and a station has no ability).
  void bind(std::string_view actionId, usize slot, const engine::InputSource& source);
  void unbind(std::string_view actionId, usize slot);
  void resetKeys() { keys = defaultKeys(); }
  [[nodiscard]] const std::array<engine::InputSource, 2>& keysFor(std::string_view actionId) const;

  // The map the game reads (MissionWorld.h controls::*, plus "Aim" and "Use").
  [[nodiscard]] engine::ActionMap controls() const;
};

namespace controls {
inline constexpr std::string_view kAim = "Aim";  // down the sights (the right mouse button)
inline constexpr std::string_view kUse = "Use";  // a crew counter, a terminal, docking
inline constexpr std::string_view kBack = "Back";      // movement: the four keys as buttons too
inline constexpr std::string_view kLeft = "Left";      //   (space flight reads them one by one)
inline constexpr std::string_view kRight = "Right";
}  // namespace controls

}  // namespace playground::game::erebus
