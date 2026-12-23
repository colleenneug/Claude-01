// Erebus Cradle's settings (erebus/Settings.h), with no window: the file
// both ways, the defaults' keys, rebinding (a key moves, it never does two
// things), what cannot be bound, and the controls the game reads.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/MissionWorld.h"
#include "playground/game/erebus/Settings.h"

#include <filesystem>
#include <variant>

using namespace playground;
using namespace playground::game::erebus;
using platform::Key;
using platform::MouseButton;

TEST_CASE("every key and mouse button has a name that reads back") {
  for (int i = static_cast<int>(Key::Unknown) + 1; i < static_cast<int>(Key::Count); ++i) {
    const auto k = static_cast<Key>(i);
    const auto back = parseSource(sourceName(k));
    REQUIRE(back.has_value());
    CHECK(*back == engine::InputSource(k));
  }
  for (MouseButton b : {MouseButton::Left, MouseButton::Right, MouseButton::Middle}) {
    CHECK(*parseSource(sourceName(b)) == engine::InputSource(b));
  }
  CHECK(sourceName(Key::LeftShift) == "LEFT SHIFT");
  CHECK(sourceName(MouseButton::Left) == "MOUSE 1");
  CHECK(sourceName(kUnbound) == "-");
  CHECK_FALSE(parseSource("BANANA").has_value());
}

TEST_CASE("the defaults are the keys the game always had") {
  const Settings s;
  CHECK(s.keysFor("forward")[0] == engine::InputSource(Key::W));
  CHECK(s.keysFor("fire")[0] == engine::InputSource(MouseButton::Left));
  CHECK(s.keysFor("ability")[0] == engine::InputSource(Key::Q));
  CHECK(s.keysFor("ability")[1] == engine::InputSource(Key::E));
  CHECK(s.keysFor("use")[0] == engine::InputSource(Key::E));
  CHECK_FALSE(s.graphics.has_value());
  CHECK_FALSE(s.models.has_value());
}

TEST_CASE("a key bound somewhere new leaves where it was") {
  Settings s;
  s.bind("jump", 0, Key::F);
  CHECK(s.keysFor("jump")[0] == engine::InputSource(Key::F));
  s.bind("jump", 1, Key::R);  // R leaves reload
  CHECK(s.keysFor("reload")[0] == kUnbound);
  CHECK(s.keysFor("jump")[1] == engine::InputSource(Key::R));
  // Ability and use may share E, as the defaults do.
  Settings t;
  t.bind("use", 0, Key::E);
  CHECK(t.keysFor("ability")[1] == engine::InputSource(Key::E));
  // Anything else takes it away from both.
  t.bind("sprint", 0, Key::E);
  CHECK(t.keysFor("ability")[1] == kUnbound);
  CHECK(t.keysFor("use")[0] == kUnbound);
}

TEST_CASE("Escape, the F keys and mouse buttons on movement cannot be bound") {
  Settings s;
  s.bind("jump", 0, Key::Escape);
  s.bind("jump", 0, Key::F9);
  s.bind("forward", 0, MouseButton::Right);
  CHECK(s.keysFor("jump")[0] == engine::InputSource(Key::Space));
  CHECK(s.keysFor("forward")[0] == engine::InputSource(Key::W));
  s.bind("jump", 0, MouseButton::Middle);  // a button is fine off movement
  CHECK(s.keysFor("jump")[0] == engine::InputSource(MouseButton::Middle));
}

TEST_CASE("the file reads back what was written, and skips what it does not know") {
  Settings s;
  s.graphics = 1;
  s.models = ModelDetail::Light;
  s.mouseSpeed = 1.75f;
  s.invertLook = true;
  s.volume = 0.4f;
  s.bind("crouch", 0, Key::Z);
  s.unbind("crouch", 1);
  const Settings back = Settings::parse(s.serialise() + "future_thing = 7\nbind.nope = W\nbind.jump = ESCAPE, -\n");
  CHECK(back.graphics == std::optional<u8>(1));
  CHECK(back.models == std::optional(ModelDetail::Light));
  CHECK(back.mouseSpeed == doctest::Approx(1.75f));
  CHECK(back.invertLook);
  CHECK(back.volume == doctest::Approx(0.4f));
  CHECK(back.keysFor("crouch")[0] == engine::InputSource(Key::Z));
  CHECK(back.keysFor("crouch")[1] == kUnbound);
  CHECK(back.keysFor("jump")[0] == engine::InputSource(Key::Space));  // Escape refused: the default stays

  const auto path = std::filesystem::temp_directory_path() / "playground_settings_test.cfg";
  REQUIRE(s.save(path));
  CHECK(Settings::load(path).keysFor("crouch")[0] == engine::InputSource(Key::Z));
  std::filesystem::remove(path);
  CHECK(Settings::load(path).mouseSpeed == doctest::Approx(1.0f));  // missing: the defaults
}

TEST_CASE("the controls the game reads follow the bindings") {
  Settings s;
  s.bind("jump", 0, Key::F);
  const engine::ActionMap map = s.controls();
  for (std::string_view a : {controls::kJump, controls::kCrouch, controls::kSprint, controls::kReload, controls::kSidearm,
                             controls::kPrimary, controls::kAbility, controls::kAim, controls::kUse, controls::kForward,
                             controls::kBack, controls::kLeft, controls::kRight, engine::actions::kFire}) {
    CHECK(map.hasButton(a));
  }
  CHECK(map.hasAxis2D(controls::kMove));
  s.unbind("reload", 0);
  CHECK(s.controls().hasButton(controls::kReload));  // still asked for safely with no key
}
