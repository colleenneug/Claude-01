// =============================================================================
//  Settings.cpp — see Settings.h.
// =============================================================================

#include "playground/game/erebus/Settings.h"

#include "playground/game/erebus/MissionWorld.h"

#include <algorithm>
#include <charconv>
#include <format>
#include <fstream>
#include <sstream>

namespace playground::game::erebus {

namespace fs = std::filesystem;
using platform::Key;
using platform::MouseButton;

namespace {

// clang-format off
constexpr BindableAction kActions[] = {
    {"forward", "MOVE FORWARD", Key::W,            Key::Up,         true},
    {"back",    "MOVE BACK",    Key::S,            Key::Down,       true},
    {"left",    "MOVE LEFT",    Key::A,            Key::Left,       true},
    {"right",   "MOVE RIGHT",   Key::D,            Key::Right,      true},
    {"jump",    "JUMP",         Key::Space,        kUnbound,        false},
    {"crouch",  "CROUCH",       Key::LeftControl,  Key::C,          false},
    {"sprint",  "SPRINT",       Key::LeftShift,    Key::RightShift, false},
    {"fire",    "FIRE",         MouseButton::Left, kUnbound,        false},
    {"aim",     "AIM",          MouseButton::Right, kUnbound,       false},
    {"reload",  "RELOAD",       Key::R,            kUnbound,        false},
    {"sidearm", "SIDEARM",      Key::Num1,         kUnbound,        false},
    {"primary", "PRIMARY",      Key::Num2,         kUnbound,        false},
    {"ability", "ABILITY",      Key::Q,            Key::E,          false},
    {"use",     "USE / TALK",   Key::E,            kUnbound,        false},
};
// clang-format on

// Ability and use may share a key (the defaults do): a mission has nothing
// to use, a station no ability.
bool mayShare(std::string_view a, std::string_view b) {
  return (a == "ability" && b == "use") || (a == "use" && b == "ability");
}

struct KeyName {
  Key key;
  std::string_view name;
};
// clang-format off
constexpr KeyName kKeyNames[] = {
    {Key::Space, "SPACE"}, {Key::Enter, "ENTER"}, {Key::Escape, "ESCAPE"}, {Key::Tab, "TAB"},
    {Key::Backspace, "BACKSPACE"}, {Key::Left, "LEFT"}, {Key::Right, "RIGHT"}, {Key::Up, "UP"},
    {Key::Down, "DOWN"}, {Key::LeftShift, "LEFT SHIFT"}, {Key::RightShift, "RIGHT SHIFT"},
    {Key::LeftControl, "LEFT CTRL"}, {Key::RightControl, "RIGHT CTRL"}, {Key::LeftAlt, "LEFT ALT"},
    {Key::RightAlt, "RIGHT ALT"},
};
// clang-format on

std::string_view trim(std::string_view s) {
  while (!s.empty() && (s.front() == ' ' || s.front() == '\t' || s.front() == '\r')) s.remove_prefix(1);
  while (!s.empty() && (s.back() == ' ' || s.back() == '\t' || s.back() == '\r')) s.remove_suffix(1);
  return s;
}

std::optional<f32> number(std::string_view s) {
  f32 v = 0.0f;
  const auto [end, ec] = std::from_chars(s.data(), s.data() + s.size(), v);
  if (ec != std::errc{} || end != s.data() + s.size()) return std::nullopt;
  return v;
}

usize indexOf(std::string_view id) {
  for (usize i = 0; i < std::size(kActions); ++i) {
    if (kActions[i].id == id) return i;
  }
  return std::size(kActions);
}

bool isUnbound(const engine::InputSource& s) {
  const Key* k = std::get_if<Key>(&s);
  return k != nullptr && *k == Key::Unknown;
}

}  // namespace

std::span<const BindableAction> bindableActions() { return kActions; }

const BindableAction* bindableAction(std::string_view id) {
  const usize i = indexOf(id);
  return i < std::size(kActions) ? &kActions[i] : nullptr;
}

std::string sourceName(const engine::InputSource& source) {
  if (const MouseButton* b = std::get_if<MouseButton>(&source)) {
    return *b == MouseButton::Left ? "MOUSE 1" : *b == MouseButton::Right ? "MOUSE 2" : "MOUSE 3";
  }
  const Key k = std::get<Key>(source);
  if (k == Key::Unknown) return "-";
  if (k >= Key::A && k <= Key::Z) return std::string(1, static_cast<char>('A' + (static_cast<int>(k) - static_cast<int>(Key::A))));
  if (k >= Key::Num0 && k <= Key::Num9) {
    return std::string(1, static_cast<char>('0' + (static_cast<int>(k) - static_cast<int>(Key::Num0))));
  }
  if (k >= Key::F1 && k <= Key::F12) return std::format("F{}", static_cast<int>(k) - static_cast<int>(Key::F1) + 1);
  for (const KeyName& n : kKeyNames) {
    if (n.key == k) return std::string(n.name);
  }
  return "?";
}

std::optional<engine::InputSource> parseSource(std::string_view name) {
  name = trim(name);
  if (name == "-" || name.empty()) return kUnbound;
  if (name == "MOUSE 1") return MouseButton::Left;
  if (name == "MOUSE 2") return MouseButton::Right;
  if (name == "MOUSE 3") return MouseButton::Middle;
  for (int i = static_cast<int>(Key::Unknown) + 1; i < static_cast<int>(Key::Count); ++i) {
    const auto k = static_cast<Key>(i);
    if (sourceName(k) == name) return k;
  }
  return std::nullopt;
}

bool bindable(const engine::InputSource& source, bool keysOnly) {
  if (std::holds_alternative<MouseButton>(source)) return !keysOnly;
  const Key k = std::get<Key>(source);
  return k != Key::Unknown && k != Key::Escape && !(k >= Key::F1 && k <= Key::F12);
}

std::optional<engine::InputSource> pressedSource(const platform::InputState& input) {
  for (int i = static_cast<int>(Key::Unknown) + 1; i < static_cast<int>(Key::Count); ++i) {
    const auto k = static_cast<Key>(i);
    if (input.pressed(k)) return k;
  }
  for (MouseButton b : {MouseButton::Left, MouseButton::Right, MouseButton::Middle}) {
    if (input.pressed(b)) return b;
  }
  return std::nullopt;
}

std::vector<std::array<engine::InputSource, 2>> Settings::defaultKeys() {
  std::vector<std::array<engine::InputSource, 2>> out;
  for (const BindableAction& a : kActions) out.push_back({a.key1, a.key2});
  return out;
}

const std::array<engine::InputSource, 2>& Settings::keysFor(std::string_view actionId) const {
  static const std::array<engine::InputSource, 2> kNone{kUnbound, kUnbound};
  const usize i = indexOf(actionId);
  return i < keys.size() ? keys[i] : kNone;
}

void Settings::bind(std::string_view actionId, usize slot, const engine::InputSource& source) {
  const usize i = indexOf(actionId);
  if (i >= keys.size() || slot > 1 || !bindable(source, kActions[i].keysOnly)) return;
  for (usize a = 0; a < keys.size(); ++a) {
    if (a != i && mayShare(kActions[a].id, actionId)) continue;
    for (engine::InputSource& k : keys[a]) {
      if (k == source) k = kUnbound;
    }
  }
  keys[i][slot] = source;
}

void Settings::unbind(std::string_view actionId, usize slot) {
  const usize i = indexOf(actionId);
  if (i < keys.size() && slot <= 1) keys[i][slot] = kUnbound;
}

engine::ActionMap Settings::controls() const {
  engine::ActionMap map;
  auto key = [&](std::string_view id, usize slot) {
    const engine::InputSource& s = keysFor(id)[slot];
    const Key* k = std::get_if<Key>(&s);
    return k != nullptr ? *k : Key::Unknown;
  };
  for (usize slot = 0; slot < 2; ++slot) {
    map.bindAxis2D(controls::kMove,
                   {.left = key("left", slot), .right = key("right", slot), .down = key("back", slot), .up = key("forward", slot)});
  }
  auto button = [&](std::string_view action, std::string_view id) {
    bool any = false;
    for (const engine::InputSource& s : keysFor(id)) {
      if (isUnbound(s)) continue;
      map.bindButton(action, s);
      any = true;
    }
    // Every action exists even with no key, so asking for it is never a typo.
    if (!any) map.bindButton(action, kUnbound);
  };
  button(controls::kForward, "forward");
  button(controls::kBack, "back");
  button(controls::kLeft, "left");
  button(controls::kRight, "right");
  button(controls::kJump, "jump");
  button(controls::kCrouch, "crouch");
  button(controls::kSprint, "sprint");
  button(engine::actions::kFire, "fire");
  button(controls::kAim, "aim");
  button(controls::kReload, "reload");
  button(controls::kSidearm, "sidearm");
  button(controls::kPrimary, "primary");
  button(controls::kAbility, "ability");
  button(controls::kUse, "use");
  return map;
}

Settings Settings::parse(std::string_view text) {
  Settings s;
  while (!text.empty()) {
    const usize nl = text.find('\n');
    std::string_view line = trim(text.substr(0, nl));
    text = nl == std::string_view::npos ? std::string_view{} : text.substr(nl + 1);
    if (line.empty() || line.front() == '#') continue;
    const usize eq = line.find('=');
    if (eq == std::string_view::npos) continue;
    const std::string_view k = trim(line.substr(0, eq)), v = trim(line.substr(eq + 1));
    if (k == "graphics") {
      if (v == "low") s.graphics = 0;
      else if (v == "medium") s.graphics = 1;
      else if (v == "high") s.graphics = 2;
    } else if (k == "models") {
      if (v == "full") s.models = ModelDetail::Full;
      else if (v == "light") s.models = ModelDetail::Light;
    } else if (k == "mouse_speed") {
      if (auto n = number(v)) s.mouseSpeed = std::clamp(*n, 0.25f, 3.0f);
    } else if (k == "invert_look") {
      s.invertLook = v == "1" || v == "yes";
    } else if (k == "volume") {
      if (auto n = number(v)) s.volume = std::clamp(*n, 0.0f, 1.0f);
    } else if (k.starts_with("bind.")) {
      const usize i = indexOf(k.substr(5));
      if (i >= s.keys.size()) continue;
      const usize comma = v.find(',');
      const auto first = parseSource(v.substr(0, comma));
      const auto second = comma == std::string_view::npos ? std::optional(kUnbound) : parseSource(v.substr(comma + 1));
      const bool keysOnly = kActions[i].keysOnly;
      auto ok = [&](const std::optional<engine::InputSource>& src) {
        return src && (isUnbound(*src) || bindable(*src, keysOnly));
      };
      if (ok(first) && ok(second)) s.keys[i] = {*first, *second};
    }
  }
  return s;
}

std::string Settings::serialise() const {
  std::ostringstream out;
  out << "# Erebus Cradle's settings (the SETTINGS tab writes this file).\n";
  if (graphics) out << "graphics = " << (*graphics == 0 ? "low" : *graphics == 1 ? "medium" : "high") << "\n";
  if (models) out << "models = " << (*models == ModelDetail::Full ? "full" : "light") << "\n";
  out << std::format("mouse_speed = {:.2f}\n", mouseSpeed);
  out << "invert_look = " << (invertLook ? 1 : 0) << "\n";
  out << std::format("volume = {:.2f}\n", volume);
  for (usize i = 0; i < keys.size() && i < std::size(kActions); ++i) {
    out << "bind." << kActions[i].id << " = " << sourceName(keys[i][0]) << ", " << sourceName(keys[i][1]) << "\n";
  }
  return out.str();
}

Settings Settings::load(const fs::path& file) {
  std::ifstream in(file);
  if (!in) return {};
  std::ostringstream text;
  text << in.rdbuf();
  return parse(text.str());
}

Status Settings::save(const fs::path& file) const {
  std::error_code ec;
  if (file.has_parent_path()) fs::create_directories(file.parent_path(), ec);
  fs::path temp = file;
  temp += ".tmp";
  {
    std::ofstream out(temp, std::ios::trunc);
    if (!out) return fail(Errc::IoFailure, "could not write {}", temp.string());
    out << serialise();
    if (!out) return fail(Errc::IoFailure, "could not write {}", temp.string());
  }
  fs::rename(temp, file, ec);
  if (ec) return fail(Errc::IoFailure, "could not save {}: {}", file.string(), ec.message());
  return {};
}

}  // namespace playground::game::erebus
