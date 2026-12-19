// Tests for Visual Parity steps 3 and 4 that need no GPU:
//   - the 5x7 font (render/Font.h) and the HUD's rectangles (render/Overlay.h):
//     glyph bits, case, text width, one rectangle per run of lit pixels,
//     wrapping, the crosshair, letterbox, subtitles, the skip prompt;
//   - cascaded shadow maps (render/Shadow.h): split depths, the camera
//     recovered from its matrix, every slice inside its cascade's map,
//     casters behind a cascade still in its depth range;
//   - what the renderer copies to the GPU (render/src/GpuLayout.h): point
//     lights, particles, HUD rectangles, the shadow block, and their sizes;
//   - the particle system (engine/Particles.h): rate, bursts, lifetime,
//     gravity, the cap, motes wrapping, the same particles for the same seed.
// The GPU side (pixels) is in effects_render_tests.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "GpuLayout.h"  // render/src: private
#include "playground/engine/Camera.h"
#include "playground/engine/Particles.h"
#include "playground/render/Font.h"
#include "playground/render/Overlay.h"
#include "playground/render/Shadow.h"

#include <algorithm>
#include <bit>
#include <cmath>
#include <cstddef>
#include <set>
#include <string>

#include <glm/geometric.hpp>
#include <glm/matrix.hpp>

using namespace playground;
namespace overlay = render::overlay;

namespace {

// Every pixel the rectangles cover, as (x, y), for a scale-1 drawing.
std::set<std::pair<int, int>> pixels(const render::OverlayList& list) {
  std::set<std::pair<int, int>> covered;
  for (const render::OverlayRect& r : list) {
    for (int y = 0; y < static_cast<int>(r.size.y); ++y) {
      for (int x = 0; x < static_cast<int>(r.size.x); ++x) {
        covered.insert({static_cast<int>(r.position.x) + x, static_cast<int>(r.position.y) + y});
      }
    }
  }
  return covered;
}

int litBits(const render::Glyph& glyph) {
  int count = 0;
  for (const u8 row : glyph.rows) count += std::popcount(static_cast<unsigned>(row));
  return count;
}

}  // namespace

// --- Font -----------------------------------------------------------------------------------

TEST_CASE("the font: every glyph fits 5 columns, each character once, letters and digits all there") {
  std::set<char> seen;
  for (const render::Glyph& glyph : render::kFont) {
    CHECK_MESSAGE(seen.insert(glyph.ch).second, "duplicate glyph '" << glyph.ch << "'");
    for (const u8 row : glyph.rows) CHECK(row < (1u << render::kGlyphColumns));
    if (glyph.ch != ' ') CHECK_MESSAGE(litBits(glyph) > 0, "glyph '" << glyph.ch << "' is blank");
  }
  for (char c = 'A'; c <= 'Z'; ++c) CHECK(render::findGlyph(c) != nullptr);
  for (char c = '0'; c <= '9'; ++c) CHECK(render::findGlyph(c) != nullptr);
  for (const char c : std::string(" :.,'%/-![]<>+()?*=\"#_&@$|;")) CHECK(render::findGlyph(c) != nullptr);
}

TEST_CASE("findGlyph: lower case finds upper case; a missing character is nullptr") {
  CHECK(render::findGlyph('a') == render::findGlyph('A'));
  CHECK(render::findGlyph('z') == render::findGlyph('Z'));
  CHECK(render::findGlyph('~') == nullptr);
  CHECK(render::findGlyph('\t') == nullptr);
  // Erebus Cradle's own bits, spot checked: the top of an A, the bar of an H.
  CHECK(render::findGlyph('A')->rows[0] == 0b01110);
  CHECK(render::findGlyph('H')->rows[3] == 0b11111);
  static_assert(render::findGlyph('0')->rows[0] == 0b01110, "usable at compile time");
}

// --- Text -----------------------------------------------------------------------------------

TEST_CASE("textWidth: 6 pixels a character less the last gap, times the scale") {
  CHECK(overlay::textWidth("", 3.0f) == 0.0f);
  CHECK(overlay::textWidth("A", 1.0f) == 5.0f);
  CHECK(overlay::textWidth("AB", 1.0f) == 11.0f);
  CHECK(overlay::textWidth("HELLO", 2.0f) == 58.0f);
  CHECK(overlay::textHeight(3.0f) == 21.0f);
}

TEST_CASE("text: lights exactly the glyph's pixels, one rectangle per run, at the right place") {
  render::OverlayList list;
  const f32 width = overlay::text(list, "E", {10.0f, 20.0f}, 1.0f, {1, 1, 1, 1});
  CHECK(width == 5.0f);
  CHECK(list.size() == 7);  // each of E's 7 rows is a single run
  std::set<std::pair<int, int>> expected;
  const render::Glyph& e = *render::findGlyph('E');
  for (int row = 0; row < 7; ++row) {
    for (int col = 0; col < 5; ++col) {
      if ((e.rows[static_cast<usize>(row)] >> (4 - col)) & 1u) expected.insert({10 + col, 20 + row});
    }
  }
  CHECK(pixels(list) == expected);

  // "M" row 1 is 11011: two runs.
  list.clear();
  overlay::text(list, "M", {0.0f, 0.0f}, 1.0f, {1, 1, 1, 1});
  CHECK(static_cast<int>(pixels(list).size()) == litBits(*render::findGlyph('M')));
}

TEST_CASE("text: scale multiplies every rectangle; spaces and unknown characters advance but draw nothing") {
  render::OverlayList one;
  render::OverlayList three;
  overlay::text(one, "A", {0.0f, 0.0f}, 1.0f, {1, 1, 1, 1});
  overlay::text(three, "A", {0.0f, 0.0f}, 3.0f, {1, 1, 1, 1});
  REQUIRE(one.size() == three.size());
  for (usize i = 0; i < one.size(); ++i) {
    CHECK(three[i].position == one[i].position * 3.0f);
    CHECK(three[i].size == one[i].size * 3.0f);
  }
  render::OverlayList spaced;
  overlay::text(spaced, "A ~A", {0.0f, 0.0f}, 1.0f, {1, 1, 1, 1});
  CHECK(spaced.size() == one.size() * 2);
  CHECK(spaced.back().position.x - one.back().position.x == 18.0f);  // three advances later
  render::OverlayList invisible;
  overlay::text(invisible, "A", {0.0f, 0.0f}, 1.0f, {1, 1, 1, 0});
  CHECK(invisible.empty());
}

TEST_CASE("textCentred lands on whole pixels, centred") {
  render::OverlayList list;
  overlay::textCentred(list, "AB", 100.0f, 0.0f, 1.0f, {1, 1, 1, 1});  // 11 wide: starts at 94.5 -> 95 (rounded)
  f32 left = 1e9f;
  for (const auto& r : list) left = std::min(left, r.position.x);
  CHECK(left == std::round(100.0f - 5.5f));
  for (const auto& r : list) CHECK(r.position.x == std::floor(r.position.x));
}

TEST_CASE("wrap: breaks at spaces within the width; a long word gets its own line") {
  const auto lines = overlay::wrap("THE QUICK BROWN FOX", 1.0f, overlay::textWidth("THE QUICK", 1.0f));
  REQUIRE(lines.size() == 2);
  CHECK(lines[0] == "THE QUICK");
  CHECK(lines[1] == "BROWN FOX");
  const auto narrow = overlay::wrap("A SUPERCALIFRAGILISTIC B", 1.0f, 20.0f);
  REQUIRE(narrow.size() == 3);
  CHECK(narrow[1] == "SUPERCALIFRAGILISTIC");
  CHECK(overlay::wrap("", 1.0f, 100.0f).empty());
  for (const std::string& line : overlay::wrap("ONE TWO THREE FOUR FIVE SIX", 2.0f, 80.0f)) {
    CHECK(overlay::textWidth(line, 2.0f) <= 80.0f);
  }
}

// --- HUD pieces -------------------------------------------------------------------------------

TEST_CASE("crosshair: four ticks 9 pixels out, a centre dot, outlines; longer on a hit") {
  render::OverlayList list;
  overlay::crosshair(list, {100.0f, 50.0f}, {1, 1, 1, 1});
  CHECK(list.size() == 10);  // 4 ticks + dot, each with its outline
  std::set<std::pair<int, int>> bright;
  for (const auto& r : list) {
    if (r.colour.r == 1.0f) {
      for (int y = 0; y < static_cast<int>(r.size.y); ++y) {
        for (int x = 0; x < static_cast<int>(r.size.x); ++x) {
          bright.insert({static_cast<int>(r.position.x) + x, static_cast<int>(r.position.y) + y});
        }
      }
    }
  }
  CHECK(bright.contains({109, 50}));   // right tick starts 9 out
  CHECK(bright.contains({114, 50}));   // and is 6 long
  CHECK(!bright.contains({115, 50}));
  CHECK(!bright.contains({105, 50}));  // the gap
  CHECK(bright.contains({99, 49}));    // the 2 x 2 dot round the centre
  CHECK(bright.contains({100, 50}));
  render::OverlayList hit;
  overlay::crosshair(hit, {100.0f, 50.0f}, {1, 1, 1, 1}, true);
  CHECK(hit[1].size.x == 8.0f);
}

TEST_CASE("letterbox: 12% bars at full amount, none at zero") {
  render::OverlayList list;
  overlay::letterbox(list, {1280.0f, 720.0f}, 1.0f);
  REQUIRE(list.size() == 2);
  CHECK(list[0].position == glm::vec2(0.0f));
  CHECK(list[0].size == glm::vec2(1280.0f, std::round(720.0f * 0.12f)));
  CHECK(list[1].position.y + list[1].size.y == 720.0f);
  list.clear();
  overlay::letterbox(list, {1280.0f, 720.0f}, 0.0f);
  CHECK(list.empty());
}

TEST_CASE("subtitle: inside the screen, under 80% wide, fades with opacity; nothing for an empty line") {
  const glm::vec2 screen{1280.0f, 720.0f};
  render::OverlayList list;
  overlay::subtitle(list, screen, "COMMANDER",
                    "Hold the line until the convoy clears the pass, then fall back to the ridge and regroup.");
  REQUIRE(!list.empty());
  const render::OverlayRect& band = list.front();  // the dark band behind the text
  CHECK(band.colour.a == doctest::Approx(0.55f));
  CHECK(band.position.x >= 0.0f);
  CHECK(band.position.x + band.size.x <= screen.x);
  CHECK(band.position.y + band.size.y <= screen.y);
  for (const auto& r : list) {
    CHECK(r.position.x >= band.position.x);
    CHECK(r.position.x + r.size.x <= band.position.x + band.size.x);
  }
  render::OverlayList faded;
  overlay::subtitle(faded, screen, "", "Hello", 0.5f);
  for (const auto& r : faded) CHECK(r.colour.a <= 0.5f);
  render::OverlayList none;
  overlay::subtitle(none, screen, "A", "", 1.0f);
  CHECK(none.empty());
}

TEST_CASE("skipPrompt: bottom right, its bar fills with progress") {
  const glm::vec2 screen{640.0f, 360.0f};
  render::OverlayList empty;
  render::OverlayList half;
  overlay::skipPrompt(empty, screen, "SPACE", 0.0f);
  overlay::skipPrompt(half, screen, "SPACE", 0.5f);
  CHECK(half.size() == empty.size() + 1);  // the filled part of the bar
  const render::OverlayRect& track = half[half.size() - 2];
  const render::OverlayRect& fill = half.back();
  CHECK(fill.size.x == std::round(track.size.x * 0.5f));
  for (const auto& r : half) {
    CHECK(r.position.x + r.size.x <= screen.x);
    CHECK(r.position.y + r.size.y <= screen.y);
    CHECK(r.position.x > screen.x * 0.3f);
  }
}

// --- Cascaded shadows -------------------------------------------------------------------------

TEST_CASE("cascadeSplits: Erebus Cradle's practical split scheme") {
  const auto splits = render::cascadeSplits(0.1f, 130.0f, 3, 0.7f);
  CHECK(splits[0] == doctest::Approx(0.1f));
  CHECK(splits[3] == doctest::Approx(130.0f));
  for (u32 i = 1; i < 3; ++i) {
    const f32 p = static_cast<f32>(i) / 3.0f;
    const f32 expected = 0.7f * 0.1f * std::pow(1300.0f, p) + 0.3f * (0.1f + 129.9f * p);
    CHECK(splits[i] == doctest::Approx(expected));
    CHECK(splits[i] > splits[i - 1]);
  }
  const auto uniform = render::cascadeSplits(0.0f, 90.0f, 3, 0.0f);
  CHECK(uniform[1] == doctest::Approx(30.0f));
  CHECK(uniform[2] == doctest::Approx(60.0f));
  const auto one = render::cascadeSplits(1.0f, 50.0f, 1, 0.7f);
  CHECK(one[1] == doctest::Approx(50.0f));
}

namespace {

engine::Camera perspective() {
  return {.projection = engine::Projection::Perspective, .position = {3.0f, 2.0f, 10.0f},
          .target = {-4.0f, 0.5f, -30.0f}, .fovY = glm::radians(60.0f), .nearPlane = 0.1f, .farPlane = 500.0f};
}

constexpr glm::vec2 kViewport{1280.0f, 720.0f};

}  // namespace

TEST_CASE("viewFrustum recovers the camera from its matrix") {
  const engine::Camera camera = perspective();
  const glm::mat4 inverse = glm::inverse(camera.viewProjection(kViewport));
  const render::ViewFrustum view = render::viewFrustum(inverse, camera.position);
  CHECK(glm::length(view.forward - glm::normalize(camera.target - camera.position)) < 1e-3f);
  CHECK(std::abs(glm::dot(view.right, view.forward)) < 1e-3f);
  CHECK(std::abs(glm::dot(view.up, view.forward)) < 1e-3f);
  CHECK(view.up.y > 0.0f);
  CHECK(view.nearDepth == doctest::Approx(0.1f).epsilon(0.01));
  CHECK(view.farDepth == doctest::Approx(500.0f).epsilon(0.02));
  // A slice's corners sit at the depths asked for.
  const auto corners = view.slice(5.0f, 20.0f);
  for (usize i = 0; i < 4; ++i) {
    CHECK(glm::dot(corners[i] - view.eye, view.forward) == doctest::Approx(5.0f).epsilon(0.001));
    CHECK(glm::dot(corners[i + 4] - view.eye, view.forward) == doctest::Approx(20.0f).epsilon(0.001));
  }
}

TEST_CASE("cascadedShadowMatrices: every slice of the view is inside its own cascade's map") {
  const engine::Camera camera = perspective();
  const render::ViewFrustum view = render::viewFrustum(glm::inverse(camera.viewProjection(kViewport)), camera.position);
  const glm::vec3 sun = glm::normalize(glm::vec3(-0.4f, -1.0f, -0.3f));
  const render::CascadedShadows cascades = render::cascadedShadowMatrices(sun, view, 3, 130.0f, 0.7f, {}, 2048);
  REQUIRE(cascades.count == 3);
  CHECK(cascades.splits[3] == doctest::Approx(130.0f));
  for (u32 i = 0; i < 3; ++i) {
    for (const glm::vec3& corner : view.slice(cascades.splits[i], cascades.splits[i + 1])) {
      const glm::vec4 clip = cascades.cascades[i].viewProjection * glm::vec4(corner, 1.0f);
      const glm::vec3 ndc = glm::vec3(clip) / clip.w;
      CHECK(std::abs(ndc.x) <= 1.0001f);
      CHECK(std::abs(ndc.y) <= 1.0001f);
      CHECK(ndc.z >= -0.0001f);
      CHECK(ndc.z <= 1.0001f);
    }
    if (i > 0) CHECK(cascades.cascades[i].texelWorldSize > cascades.cascades[i - 1].texelWorldSize);
  }
  // Clamped: 0 means 1, 9 means 3.
  CHECK(render::cascadedShadowMatrices(sun, view, 0, 130.0f, 0.7f, {}, 2048).count == 1);
  CHECK(render::cascadedShadowMatrices(sun, view, 9, 130.0f, 0.7f, {}, 2048).count == 3);
}

TEST_CASE("a caster far toward the sun, outside the slice, still lands inside the cascade's depth range") {
  const engine::Camera camera = perspective();
  const render::ViewFrustum view = render::viewFrustum(glm::inverse(camera.viewProjection(kViewport)), camera.position);
  const glm::vec3 sun{0.0f, -1.0f, 0.0f};
  render::Aabb casters;
  casters.add({-2.0f, 0.0f, -5.0f});
  casters.add({2.0f, 80.0f, 5.0f});  // a tall tower: its top is 80 m up
  const render::CascadedShadows plain = render::cascadedShadowMatrices(sun, view, 3, 130.0f, 0.7f, {}, 2048);
  const render::CascadedShadows fitted = render::cascadedShadowMatrices(sun, view, 3, 130.0f, 0.7f, casters, 2048);
  const glm::vec4 top{0.0f, 80.0f, 0.0f, 1.0f};
  const glm::vec4 inPlain = plain.cascades[0].viewProjection * top;
  const glm::vec4 inFitted = fitted.cascades[0].viewProjection * top;
  CHECK(inPlain.z / inPlain.w > 1.0f);  // without the casters: clipped off the near side
  CHECK(inFitted.z / inFitted.w <= 1.0001f);
  CHECK(inFitted.z / inFitted.w >= 0.0f);
}

// --- GPU layouts ------------------------------------------------------------------------------

TEST_CASE("packPointLight: radiance is colour x intensity; nothing negative; range never zero") {
  const auto lamp = render::packPointLight({.position = {1, 2, 3}, .colour = {1.0f, 0.5f, 0.25f}, .intensity = 4.0f,
                                            .range = 6.0f});
  CHECK(lamp.positionRange == glm::vec4(1, 2, 3, 6));
  CHECK(lamp.radiance == glm::vec4(4.0f, 2.0f, 1.0f, 0.0f));
  const auto bad = render::packPointLight({.colour = {-1.0f, 1.0f, 1.0f}, .intensity = -2.0f, .range = 0.0f});
  CHECK(bad.positionRange.w > 0.0f);
  CHECK(bad.radiance == glm::vec4(0.0f));
}

TEST_CASE("packParticle and packOverlayRect clamp what the shaders cannot use") {
  const auto p = render::packParticle({.position = {1, 2, 3}, .size = -1.0f, .colour = {5.0f, -1.0f, 0.5f, 2.0f},
                                       .stretch = {0, 1, 0}});
  CHECK(p.positionSize == glm::vec4(1, 2, 3, 0));
  CHECK(p.colour == glm::vec4(5.0f, 0.0f, 0.5f, 1.0f));  // HDR allowed, negative and alpha > 1 not
  CHECK(p.stretch == glm::vec4(0, 1, 0, 0));
  const auto r = render::packOverlayRect({.position = {5, 6}, .size = {-3, 4}, .colour = {2.0f, 0.5f, -1.0f, 0.5f}});
  CHECK(r.rect == glm::vec4(5, 6, 0, 4));
  CHECK(r.colour == glm::vec4(1.0f, 0.5f, 0.0f, 0.5f));
}

TEST_CASE("packShadows: one map is used at every depth; three carry their splits and offsets") {
  render::ShadowSettings settings{.enabled = true, .strength = 0.8f, .cascadeFade = 3.0f, .normalOffset = 2.0f};
  render::CascadedShadows one{.count = 1};
  one.cascades[0] = {.viewProjection = glm::mat4(2.0f), .texelWorldSize = 0.1f};
  const auto single = render::packShadows(settings, one, 1024);
  CHECK(single.shadow == glm::vec4(1.0f, 1.0f, 0.8f, 1.0f / 1024.0f));
  for (const glm::mat4& m : single.viewProjection) CHECK(m == glm::mat4(2.0f));
  CHECK(single.offset.x == doctest::Approx(0.2f));

  render::CascadedShadows three{.count = 3, .splits = {0.1f, 10.0f, 40.0f, 130.0f}};
  for (u32 i = 0; i < 3; ++i) three.cascades[i] = {.viewProjection = glm::mat4(f32(i + 1)), .texelWorldSize = f32(i + 1)};
  const auto packed = render::packShadows(settings, three, 2048);
  CHECK(packed.shadow.y == 3.0f);
  CHECK(packed.splits == glm::vec4(10.0f, 40.0f, 130.0f, 3.0f));
  CHECK(packed.offset == glm::vec4(2.0f, 4.0f, 6.0f, 0.0f));
  CHECK(packed.viewProjection[2] == glm::mat4(3.0f));
}

TEST_CASE("the new GPU structs have the sizes the shaders expect") {
  CHECK(sizeof(render::PointLightGpu) == 32);
  CHECK(sizeof(render::ParticleGpu) == 48);
  CHECK(sizeof(render::OverlayRectGpu) == 32);
  CHECK(sizeof(render::FrameUniforms) == 544);
  CHECK(offsetof(render::FrameUniforms, shadowViewProjection) == 128);
  CHECK(render::kMaxPointLights == 256);
}

// --- Particles ----------------------------------------------------------------------------------

namespace {

constexpr f32 kStep = 1.0f / 60.0f;

void run(engine::ParticleSystem& system, f32 seconds) {
  for (int i = 0; i < static_cast<int>(std::lround(seconds / kStep)); ++i) system.update(kStep);
}

}  // namespace

TEST_CASE("an emitter makes `rate` particles a second, and each dies after its lifetime") {
  engine::ParticleSystem system;
  const engine::EmitterId id = system.addEmitter({.rate = 30.0f, .maxParticles = 1000, .lifetime = 2.0f});
  run(system, 1.0f);
  CHECK(system.liveCount(id) == 30);
  run(system, 3.0f);
  // Steady state: rate x lifetime (give or take one, from float ages).
  CHECK(system.liveCount(id) >= 59);
  CHECK(system.liveCount(id) <= 61);
  system.setRate(id, 0.0f);
  run(system, 2.1f);
  CHECK(system.liveCount(id) == 0);
}

TEST_CASE("bursts are capped by maxParticles; a removed emitter's id is stale") {
  engine::ParticleSystem system;
  const engine::EmitterId id = system.addEmitter(engine::particles::sparks());
  system.burst(id, 100);
  CHECK(system.liveCount(id) == 100);
  system.burst(id, 10000);
  CHECK(system.liveCount(id) == engine::particles::sparks().maxParticles);
  system.removeEmitter(id);
  CHECK(!system.contains(id));
  CHECK(system.liveCount() == 0);
  system.burst(id, 10);  // ignored
  const engine::EmitterId reused = system.addEmitter(engine::particles::impactPuff());
  CHECK(reused.index == id.index);
  CHECK(!(reused == id));
  CHECK(system.liveCount() == 0);
}

TEST_CASE("gravity: a particle falls as it should; drag slows it") {
  engine::ParticleSystem system;
  const engine::EmitterId id = system.addEmitter({.lifetime = 10.0f, .acceleration = {0.0f, -10.0f, 0.0f}});
  system.burst(id, 1, {0.0f, 100.0f, 0.0f});
  run(system, 1.0f);
  std::vector<render::ParticleInstance> out;
  system.extract(out);
  REQUIRE(out.size() == 1);
  CHECK(out[0].position.y == doctest::Approx(100.0f - 5.0f).epsilon(0.02));  // 1/2 g t^2, give or take the step

  engine::ParticleSystem dragged;
  const engine::EmitterId d = dragged.addEmitter({.lifetime = 10.0f, .velocity = {10.0f, 0.0f, 0.0f}, .drag = 2.0f});
  dragged.burst(d, 1);
  run(dragged, 1.0f);
  out.clear();
  dragged.extract(out);
  REQUIRE(out.size() == 1);
  CHECK(out[0].position.x < 10.0f * 0.6f);
  CHECK(out[0].position.x > 0.0f);
}

TEST_CASE("size and colour blend from start to end; fade out goes to black") {
  engine::ParticleSystem system;
  const engine::EmitterId id = system.addEmitter({.lifetime = 1.0f, .startSize = 1.0f, .endSize = 3.0f,
                                                  .startColour = {1, 0, 0, 0}, .endColour = {0, 0, 1, 0},
                                                  .fadeOut = 0.5f});
  system.burst(id, 1);
  run(system, 0.25f);
  std::vector<render::ParticleInstance> out;
  system.extract(out);
  REQUIRE(out.size() == 1);
  CHECK(out[0].size == doctest::Approx(1.5f).epsilon(0.03));
  CHECK(out[0].colour.r == doctest::Approx(0.75f).epsilon(0.03));
  CHECK(out[0].colour.b == doctest::Approx(0.25f).epsilon(0.05));
  run(system, 0.5f);  // t = 0.75: halfway through the fade
  out.clear();
  system.extract(out);
  REQUIRE(out.size() == 1);
  CHECK(out[0].colour.b == doctest::Approx(0.75f * 0.5f).epsilon(0.05));
}

TEST_CASE("the same seed gives the same particles; another seed does not") {
  const auto simulate = [](u64 seed) {
    engine::ParticleSystem system(seed);
    const engine::EmitterId id = system.addEmitter(engine::particles::sparks());
    system.burst(id, 50);
    run(system, 0.2f);
    std::vector<render::ParticleInstance> out;
    system.extract(out);
    return out;
  };
  const auto a = simulate(7);
  const auto b = simulate(7);
  const auto c = simulate(8);
  REQUIRE(a.size() == b.size());
  bool sameAsC = a.size() == c.size();
  for (usize i = 0; i < a.size(); ++i) {
    CHECK(a[i].position == b[i].position);
    CHECK(a[i].colour == b[i].colour);
    if (i < c.size() && a[i].position != c[i].position) sameAsC = false;
  }
  CHECK(!sameAsC);
}

TEST_CASE("dust motes: the air starts full, never empties, and stays in the box round the emitter") {
  engine::ParticleSystem system;
  const engine::EmitterId id = system.addEmitter(engine::particles::dustMotes(300, 10.0f));
  CHECK(system.liveCount(id) == 300);
  system.setPosition(id, {50.0f, 0.0f, 0.0f});  // the camera moved: the motes follow
  run(system, 5.0f);
  CHECK(system.liveCount(id) == 300);
  std::vector<render::ParticleInstance> out;
  system.extract(out);
  CHECK(!out.empty());
  CHECK(out.size() <= 300);  // some are faded out at the box's edges
  for (const auto& mote : out) {
    CHECK(std::abs(mote.position.x - 50.0f) <= 5.0f + 1e-3f);
    CHECK(std::abs(mote.position.y) <= 5.0f + 1e-3f);
    CHECK(std::abs(mote.position.z) <= 5.0f + 1e-3f);
    CHECK(mote.colour.a == 0.0f);  // added light only
  }
}

TEST_CASE("sparks streak along their velocity") {
  engine::ParticleSystem system;
  const engine::EmitterId id = system.addEmitter(engine::particles::sparks());
  system.burst(id, 20);
  run(system, 0.05f);
  std::vector<render::ParticleInstance> out;
  system.extract(out);
  REQUIRE(!out.empty());
  for (const auto& spark : out) CHECK(glm::length(spark.stretch) > 0.0f);
}
