// Tests that draw Visual Parity steps 3 and 4 on the GPU and read the
// pixels back (the maths without a GPU: effects_tests):
//   - point lights: light falls off with distance and is exactly zero past
//     the range; 256 lights draw, 257 are refused before anything is drawn;
//   - cascaded shadows: shadows near, middle and far, each in its own
//     cascade; past maxDistance the sun is unshadowed;
//   - depth of field: far things blur, near things stay sharp, and the empty
//     background counts as far;
//   - particles: added light brightens, a mesh in front hides them, an
//     opaque one covers what is behind;
//   - the HUD overlay: a glyph's exact pixels, the crosshair, and neither is
//     tone mapped or exposed;
// and every test ends with 0 Vulkan validation errors or warnings.
//
// They need a display and a Vulkan driver; without either the executable
// exits 77 (CTest: skipped). White-box: the renderer's private header.

#define DOCTEST_CONFIG_IMPLEMENT
#include <doctest/doctest.h>

#include "GpuLayout.h"       // render/src: private
#include "VulkanRenderer.h"  // render/src: private
#include "playground/core/Log.h"
#include "playground/engine/Application.h"
#include "playground/engine/Camera.h"
#include "playground/gpu/Instance.h"
#include "playground/render/Font.h"
#include "playground/render/Overlay.h"
#include "playground/render/Primitives.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <functional>
#include <memory>
#include <string>

#include <glm/ext/matrix_transform.hpp>
#include <glm/geometric.hpp>

using namespace playground;

namespace {

constexpr int kSkipExitCode = 77;
constexpr u32 kWidth = 320;
constexpr u32 kHeight = 240;

std::unique_ptr<engine::Application> makeApp(u64 maxFrames) {
  auto app = engine::Application::create({
      .window = {.title = "effects_render_tests", .width = kWidth, .height = kHeight},
      .maxFrames = maxFrames,
  });
  REQUIRE_MESSAGE(app.has_value(), (app ? "" : app.error().message));
  return std::move(*app);
}

render::VulkanRenderer* attachRenderer(engine::Application& app) {
  auto renderer = render::VulkanRenderer::create(app.platform(), app.window(), {.enableValidation = true});
  REQUIRE_MESSAGE(renderer.has_value(), (renderer ? "" : renderer.error().message));
  render::VulkanRenderer* raw = renderer->get();
  app.setRenderer(std::move(*renderer));
  return raw;
}

render::MeshHandle createMesh(render::VulkanRenderer& renderer, const render::MeshData& data) {
  auto mesh = renderer.createMesh(data, "test mesh");
  REQUIRE_MESSAGE(mesh.has_value(), (mesh ? "" : mesh.error().message));
  return *mesh;
}

// Straight down from `height`, orthographic: 4 x 3 world units on 320 x 240
// pixels (80 a unit), so pixel (px, py) shows world
// (x, z) = ((px + 0.5 - 160) / 80, (py + 0.5 - 120) / 80).
engine::Camera lookingDown(f32 height = 10.0f) {
  return {.projection = engine::Projection::Orthographic, .position = {0.0f, height, 0.0f},
          .target = {0.0f, 0.0f, 0.0f}, .up = {0.0f, 0.0f, -1.0f}, .orthoHalfExtent = {2.0f, 1.5f},
          .nearPlane = 0.1f, .farPlane = height * 2.0f};
}

// Nothing lights the scene unless a test adds it.
void dark(render::FrameData& f, const engine::Camera& camera) {
  f.viewProjection = camera.viewProjection(f.viewportSize);
  f.cameraPosition = camera.position;
  f.sun = {.direction = {0.0f, -1.0f, 0.0f}, .colour = {1.0f, 1.0f, 1.0f}, .intensity = 0.0f};
  f.environmentIntensity = 0.0f;
  f.ambient = glm::vec3(0.0f);
}

render::CapturedFrame renderOnce(engine::Application& app, render::VulkanRenderer& renderer,
                                 std::function<void(render::FrameData&)> fill) {
  app.setExtract([fill = std::move(fill)](render::FrameData& frame, f64) { fill(frame); });
  renderer.requestCapture();
  const Status status = app.run();
  REQUIRE_MESSAGE(status.has_value(), (status ? "" : status.error().message));
  auto frame = renderer.takeCapture();
  REQUIRE_MESSAGE(frame.has_value(), (frame ? "" : frame.error().message));
  return std::move(*frame);
}

// What the renderer counted in the frame, copied out before the window
// (and the renderer with it) is destroyed.
struct Stats {
  u32 pointLights = 0;
  u32 particles = 0;
  u32 overlayRects = 0;
  render::CascadedShadows cascades;
};

// One frame in a fresh window: `setup` makes meshes, `fill` describes the
// frame; `stats`, when given, gets the renderer's counts for it.
render::CapturedFrame draw(const std::function<void(render::VulkanRenderer&)>& setup,
                           std::function<void(render::FrameData&)> fill, Stats* stats = nullptr) {
  auto app = makeApp(2);
  render::VulkanRenderer* renderer = attachRenderer(*app);
  setup(*renderer);
  render::CapturedFrame frame = renderOnce(*app, *renderer, std::move(fill));
  if (stats != nullptr) {
    *stats = {.pointLights = renderer->lastPointLightCount(), .particles = renderer->lastParticleCount(),
              .overlayRects = renderer->lastOverlayRectCount(), .cascades = renderer->lastCascades()};
  }
  return frame;
}

f32 encodeSrgb(f32 linear) {
  linear = std::clamp(linear, 0.0f, 1.0f);
  return linear <= 0.0031308f ? linear * 12.92f : 1.055f * std::pow(linear, 1.0f / 2.4f) - 0.055f;
}

int toByte(f32 linear) { return static_cast<int>(std::lround(encodeSrgb(linear) * 255.0f)); }

int brightness(const render::CapturedFrame& frame, u32 x, u32 y) {
  const auto p = frame.at(x, y);
  return int{p.r} + int{p.g} + int{p.b};
}

void checkBytes(const render::CapturedFrame& frame, u32 x, u32 y, int r, int g, int b, int tolerance = 1) {
  const auto p = frame.at(x, y);
  INFO("pixel (" << x << ", " << y << "): got " << int{p.r} << " " << int{p.g} << " " << int{p.b} << ", expected "
                 << r << " " << g << " " << b);
  CHECK(std::abs(int{p.r} - r) <= tolerance);
  CHECK(std::abs(int{p.g} - g) <= tolerance);
  CHECK(std::abs(int{p.b} - b) <= tolerance);
}

void checkSame(const render::CapturedFrame& a, const render::CapturedFrame& b, u32 x, u32 y, int tolerance = 1) {
  const auto p = b.at(x, y);
  checkBytes(a, x, y, p.r, p.g, p.b, tolerance);
}

// The pixel showing world point `p` through `viewProjection` (y down the screen).
glm::uvec2 toPixel(const glm::mat4& viewProjection, glm::vec3 p) {
  const glm::vec4 clip = viewProjection * glm::vec4(p, 1.0f);
  const glm::vec2 ndc = glm::vec2(clip) / clip.w;
  const glm::vec2 pixel{(ndc.x * 0.5f + 0.5f) * static_cast<f32>(kWidth), (0.5f - ndc.y * 0.5f) * static_cast<f32>(kHeight)};
  REQUIRE(pixel.x >= 0.0f);
  REQUIRE(pixel.y >= 0.0f);
  REQUIRE(pixel.x < static_cast<f32>(kWidth));
  REQUIRE(pixel.y < static_cast<f32>(kHeight));
  return glm::uvec2(pixel);
}

void checkNoValidationErrors() {
  const gpu::ValidationCounts counts = gpu::validationCounts();
  CHECK(counts.errors == 0);
  CHECK(counts.warnings == 0);
}

render::Material glowing(glm::vec3 colour) {
  return {.type = render::MaterialType::Emissive, .emissiveFactor = colour};
}

const render::Material kGrey{.baseColourFactor = {0.5f, 0.5f, 0.5f, 1.0f}, .metallicFactor = 0.0f,
                             .roughnessFactor = 0.8f};

render::MeshInstance at(render::MeshHandle mesh, const render::Material& material, glm::vec3 position,
                        bool castsShadow = false) {
  return {.mesh = mesh, .material = material, .transform = glm::translate(glm::mat4(1.0f), position),
          .castsShadow = castsShadow};
}

}  // namespace

// --- Point lights ---------------------------------------------------------------------------

TEST_CASE("a point light: brightest beneath it, fading with distance, exactly black past its range") {
  gpu::resetValidationCounts();
  render::MeshHandle floor{};
  const engine::Camera camera = lookingDown();
  Stats stats;
  const render::CapturedFrame frame = draw([&](render::VulkanRenderer& r) {
    floor = createMesh(r, render::terrainPlane(8.0f, 1, 0.0f));
  }, [&](render::FrameData& f) {
    dark(f, camera);
    f.meshes.push_back(at(floor, kGrey, {0.0f, 0.0f, 0.0f}));
    f.pointLights.push_back({.position = {0.0f, 0.4f, 0.0f}, .colour = {1.0f, 0.6f, 0.3f}, .intensity = 0.5f,
                             .range = 1.2f});
  }, &stats);
  CHECK(stats.pointLights == 1);
  // Along the row through the light: dimmer and dimmer, then nothing.
  int previous = brightness(frame, 160, 120);
  CHECK(previous > 200);
  const auto centre = frame.at(160, 120);
  CHECK(centre.r > centre.g);  // the light's warm colour
  CHECK(centre.g > centre.b);
  for (u32 x = 168; x < 240; x += 8) {
    const int b = brightness(frame, x, 120);
    CHECK(b <= previous);
    previous = b;
  }
  // 1.2 m out (96 pixels) and beyond: zero.
  checkBytes(frame, 160 + 100, 120, 0, 0, 0, 0);
  checkBytes(frame, 10, 10, 0, 0, 0, 0);
  checkNoValidationErrors();
}

TEST_CASE("256 point lights draw; 257 are refused before the frame starts, with no validation errors") {
  gpu::resetValidationCounts();
  render::MeshHandle floor{};
  const engine::Camera camera = lookingDown();
  Stats stats;
  const auto lights = [](render::FrameData& f, u32 count) {
    for (u32 i = 0; i < count; ++i) {  // a 16 x 16 grid across the view
      const glm::vec3 position{-1.875f + 0.25f * static_cast<f32>(i % 16), 0.1f,
                               -1.40625f + 0.1875f * static_cast<f32>(i / 16)};
      f.pointLights.push_back({.position = position, .colour = {1.0f, 1.0f, 1.0f}, .intensity = 0.05f, .range = 0.2f});
    }
  };
  const render::CapturedFrame frame = draw([&](render::VulkanRenderer& r) {
    floor = createMesh(r, render::terrainPlane(8.0f, 1, 0.0f));
  }, [&](render::FrameData& f) {
    dark(f, camera);
    f.meshes.push_back(at(floor, kGrey, {0.0f, 0.0f, 0.0f}));
    lights(f, render::kMaxPointLights);
  }, &stats);
  CHECK(stats.pointLights == render::kMaxPointLights);
  // Under the first and the last light: lit. Between the lights of a row: dark.
  CHECK(brightness(frame, toPixel(camera.viewProjection({kWidth, kHeight}), {-1.875f, 0.0f, -1.40625f}).x,
                   toPixel(camera.viewProjection({kWidth, kHeight}), {-1.875f, 0.0f, -1.40625f}).y) > 30);
  const glm::uvec2 last = toPixel(camera.viewProjection({kWidth, kHeight}), {1.875f, 0.0f, 1.40625f});
  CHECK(brightness(frame, last.x, last.y) > 30);

  auto app = makeApp(2);
  render::VulkanRenderer* renderer = attachRenderer(*app);
  app->setExtract([&](render::FrameData& f, f64) {
    dark(f, camera);
    lights(f, render::kMaxPointLights + 1);
  });
  const Status status = app->run();
  REQUIRE(!status.has_value());
  CHECK(status.error().code == Errc::InvalidArgument);
  (void)renderer;
  app.reset();
  checkNoValidationErrors();
}

// --- Cascaded shadows -----------------------------------------------------------------------

namespace {

// A long floor seen from 6 m up, looking ahead; sunlight from nearly
// straight above; three plates high above the camera (never between it and
// the floor), whose shadows land near (cascade 0), in the middle
// (cascade 1) and far away (cascade 2).
struct ShadowScene {
  engine::Camera camera{.projection = engine::Projection::Perspective, .position = {0.0f, 6.0f, 0.0f},
                        .target = {0.0f, 0.0f, -25.0f}, .fovY = glm::radians(60.0f), .nearPlane = 0.1f,
                        .farPlane = 1000.0f};
  glm::vec3 sun = glm::normalize(glm::vec3(0.05f, -1.0f, 0.03f));
  struct Plate {
    glm::vec3 centre;
    f32 size;
  };
  std::array<Plate, 3> plates{{{{0.0f, 25.0f, -8.0f}, 4.0f}, {{0.0f, 25.0f, -20.0f}, 6.0f}, {{0.0f, 25.0f, -60.0f}, 24.0f}}};

  // Where plate i's shadow centre falls on the floor.
  [[nodiscard]] glm::vec3 shadowOf(usize i) const { return plates[i].centre + sun * (plates[i].centre.y / -sun.y); }
};

render::CapturedFrame drawShadows(const ShadowScene& scene, bool withPlates, u32 cascades, f32 maxDistance,
                                  Stats* stats = nullptr) {
  render::MeshHandle floor{};
  std::array<render::MeshHandle, 3> plates{};
  return draw([&](render::VulkanRenderer& r) {
    floor = createMesh(r, render::terrainPlane(400.0f, 1, 0.0f));
    for (usize i = 0; i < 3; ++i) plates[i] = createMesh(r, render::box(scene.plates[i].size, 0.2f, scene.plates[i].size));
  }, [&](render::FrameData& f) {
    f.viewProjection = scene.camera.viewProjection(f.viewportSize);
    f.cameraPosition = scene.camera.position;
    f.sun = {.direction = scene.sun, .colour = {1.0f, 1.0f, 1.0f}, .intensity = 3.0f};
    f.environmentIntensity = 0.0f;
    f.ambient = glm::vec3(0.05f);
    f.shadows = {.enabled = true, .cascades = cascades, .maxDistance = maxDistance};
    f.meshes.push_back(at(floor, kGrey, {0.0f, 0.0f, 0.0f}));
    if (withPlates) {
      for (usize i = 0; i < 3; ++i) f.meshes.push_back(at(plates[i], kGrey, scene.plates[i].centre, true));
    }
  }, stats);
}

}  // namespace

TEST_CASE("three cascades: shadows near, in the middle and far away, each from its own map") {
  gpu::resetValidationCounts();
  const ShadowScene scene;
  Stats stats;
  const render::CapturedFrame bare = drawShadows(scene, false, 3, 100.0f);
  const render::CapturedFrame shaded = drawShadows(scene, true, 3, 100.0f, &stats);
  const render::CascadedShadows& cascades = stats.cascades;
  REQUIRE(cascades.count == 3);
  const glm::mat4 viewProjection = scene.camera.viewProjection({kWidth, kHeight});
  const glm::vec3 forward = glm::normalize(scene.camera.target - scene.camera.position);
  for (usize i = 0; i < 3; ++i) {
    const glm::vec3 point = scene.shadowOf(i);
    const f32 depth = glm::dot(point - scene.camera.position, forward);
    INFO("plate " << i << ": shadow at depth " << depth);
    CHECK(depth > cascades.splits[i]);  // the shadow really is in cascade i
    CHECK(depth < cascades.splits[i + 1]);
    const glm::uvec2 pixel = toPixel(viewProjection, point);
    CHECK(brightness(shaded, pixel.x, pixel.y) * 2 < brightness(bare, pixel.x, pixel.y));
  }
  // Sunlit floor away from every shadow: as without the plates.
  const glm::uvec2 open = toPixel(viewProjection, {-8.0f, 0.0f, -20.0f});
  checkSame(shaded, bare, open.x, open.y, 2);
  checkNoValidationErrors();
}

TEST_CASE("past the cascades' maxDistance the sun is unshadowed") {
  gpu::resetValidationCounts();
  const ShadowScene scene;
  const render::CapturedFrame bare = drawShadows(scene, false, 3, 40.0f);
  const render::CapturedFrame shaded = drawShadows(scene, true, 3, 40.0f);
  const glm::mat4 viewProjection = scene.camera.viewProjection({kWidth, kHeight});
  const glm::uvec2 nearShadow = toPixel(viewProjection, scene.shadowOf(0));
  const glm::uvec2 farShadow = toPixel(viewProjection, scene.shadowOf(2));  // ~59 m away
  CHECK(brightness(shaded, nearShadow.x, nearShadow.y) * 2 < brightness(bare, nearShadow.x, nearShadow.y));
  checkSame(shaded, bare, farShadow.x, farShadow.y, 2);
  checkNoValidationErrors();
}

// --- Depth of field ---------------------------------------------------------------------------

namespace {

// Looking down from 100 m: a white square 5 m away (left, sharp) and one
// 100 m away (right, beyond focus + range: fully blurred), on the empty
// background. Pixels: near square x 40..119, far square x 200..279, both y 80..159.
render::CapturedFrame drawFocus(bool depthOfField) {
  const engine::Camera camera = lookingDown(100.0f);
  render::MeshHandle square{};
  return draw([&](render::VulkanRenderer& r) { square = createMesh(r, render::terrainPlane(1.0f, 1, 0.0f)); },
              [&](render::FrameData& f) {
                dark(f, camera);
                f.depthOfField = {.enabled = depthOfField, .focusDistance = 16.0f, .focusRange = 60.0f};
                f.meshes.push_back(at(square, glowing({1.0f, 1.0f, 1.0f}), {-1.0f, 95.0f, 0.0f}));
                f.meshes.push_back(at(square, glowing({1.0f, 1.0f, 1.0f}), {1.0f, 0.0f, 0.0f}));
              });
}

}  // namespace

TEST_CASE("depth of field: far edges blur, near edges stay sharp, the background counts as far") {
  gpu::resetValidationCounts();
  const render::CapturedFrame sharp = drawFocus(false);
  const render::CapturedFrame focused = drawFocus(true);
  // Without it: exactly white squares on the clear colour.
  checkBytes(sharp, 200, 120, 255, 255, 255);
  const auto background = sharp.at(10, 10);
  checkBytes(sharp, 197, 120, background.r, background.g, background.b, 0);
  // The near square, edges included: untouched.
  for (const u32 x : {40u, 41u, 80u, 118u, 119u}) checkSame(focused, sharp, x, 120);
  // The far square's edge: softened (darker); a pixel outside it: lit by the blur.
  CHECK(brightness(focused, 200, 120) < brightness(sharp, 200, 120) - 60);
  CHECK(brightness(focused, 197, 120) > brightness(sharp, 197, 120) + 60);
  // Its middle, far from any edge: still white.
  checkSame(focused, sharp, 240, 120, 2);
  checkNoValidationErrors();
}

// --- Particles ----------------------------------------------------------------------------------

namespace {

constexpr glm::vec3 kFloorColour{0.1f, 0.1f, 0.1f};

render::CapturedFrame drawParticles(std::vector<render::ParticleInstance> particles, bool cover = false,
                                    Stats* stats = nullptr) {
  const engine::Camera camera = lookingDown();
  render::MeshHandle floor{};
  render::MeshHandle plate{};
  return draw([&](render::VulkanRenderer& r) {
    floor = createMesh(r, render::terrainPlane(8.0f, 1, 0.0f));
    plate = createMesh(r, render::terrainPlane(1.0f, 1, 0.0f));
  }, [&, particles = std::move(particles)](render::FrameData& f) {
    dark(f, camera);
    f.meshes.push_back(at(floor, glowing(kFloorColour), {0.0f, 0.0f, 0.0f}));
    if (cover) f.meshes.push_back(at(plate, glowing({0.0f, 0.3f, 0.0f}), {0.0f, 2.0f, 0.0f}));
    f.particles = particles;
  }, stats);
}

}  // namespace

TEST_CASE("particles: added light brightens, a mesh in front hides them, an opaque one covers") {
  gpu::resetValidationCounts();
  const int floor = toByte(kFloorColour.r);
  Stats stats;
  const render::CapturedFrame glow =
      drawParticles({{.position = {0.0f, 1.0f, 0.0f}, .size = 0.5f, .colour = {2.0f, 0.0f, 0.0f, 0.0f}}}, false,
                    &stats);
  CHECK(stats.particles == 1);
  checkBytes(glow, 160, 120, 255, floor, floor);  // red added to the grey floor
  checkBytes(glow, 160 + 40, 120, floor, floor, floor);  // outside its 0.25 m radius: untouched

  const render::CapturedFrame hidden =
      drawParticles({{.position = {0.0f, 1.0f, 0.0f}, .size = 0.5f, .colour = {2.0f, 0.0f, 0.0f, 0.0f}}}, true);
  checkBytes(hidden, 160, 120, 0, toByte(0.3f), 0);  // only the plate in front

  const render::CapturedFrame opaque =
      drawParticles({{.position = {0.0f, 1.0f, 0.0f}, .size = 0.5f, .colour = {0.0f, 0.0f, 1.0f, 1.0f}}});
  checkBytes(opaque, 160, 120, 0, 0, 255);  // the floor behind is gone
  checkNoValidationErrors();
}

TEST_CASE("with depth of field, a particle in front of the sky is blurred by its own distance, not the sky's") {
  gpu::resetValidationCounts();
  // A bright particle 5 m below the camera, over empty background (as far
  // as the sky). In focus (5 m < 16 m): it must stay as sharp with depth of
  // field on as with it off.
  const engine::Camera camera = lookingDown(100.0f);
  const auto shot = [&](bool depthOfField) {
    return draw([](render::VulkanRenderer&) {}, [&](render::FrameData& f) {
      dark(f, camera);
      f.drawSky = true;  // the HDR pass runs (black: no environment light)
      f.depthOfField = {.enabled = depthOfField, .focusDistance = 16.0f, .focusRange = 60.0f};
      f.particles.push_back({.position = {0.0f, 95.0f, 0.0f}, .size = 0.08f, .colour = {3.0f, 3.0f, 3.0f, 0.0f}});
    });
  };
  const render::CapturedFrame off = shot(false);
  const render::CapturedFrame on = shot(true);
  CHECK(brightness(off, 160, 120) > 600);
  checkSame(on, off, 160, 120, 2);  // its middle: still full brightness, not spread into a ring
  checkNoValidationErrors();
}

TEST_CASE("a streaked particle stretches along its stretch vector") {
  gpu::resetValidationCounts();
  const render::CapturedFrame streak = drawParticles(
      {{.position = {0.0f, 1.0f, 0.0f}, .size = 0.1f, .colour = {2.0f, 2.0f, 2.0f, 0.0f}, .stretch = {1.0f, 0.0f, 0.0f}}});
  const render::CapturedFrame dot =
      drawParticles({{.position = {0.0f, 1.0f, 0.0f}, .size = 0.1f, .colour = {2.0f, 2.0f, 2.0f, 0.0f}}});
  usize streakPixels = 0;
  usize dotPixels = 0;
  for (u32 x = 0; x < kWidth; ++x) {
    // Brighter than the floor (3 x ~89) by a clear margin.
    streakPixels += brightness(streak, x, 120) > 500;
    dotPixels += brightness(dot, x, 120) > 500;
  }
  CHECK(dotPixels > 0);
  CHECK(streakPixels > dotPixels * 4);
  checkNoValidationErrors();
}

// --- HUD overlay --------------------------------------------------------------------------------

TEST_CASE("HUD text: exactly the glyph's pixels, over a scene, not tone mapped") {
  gpu::resetValidationCounts();
  const engine::Camera camera = lookingDown();
  render::MeshHandle floor{};
  Stats stats;
  const auto scene = [&](bool hud) {
    return draw([&](render::VulkanRenderer& r) {
      floor = createMesh(r, render::terrainPlane(8.0f, 1, 0.0f));
    }, [&, hud](render::FrameData& f) {
      dark(f, camera);
      f.meshes.push_back(at(floor, glowing({0.2f, 0.1f, 0.05f}), {0.0f, 0.0f, 0.0f}));
      // A strong exposure cut and filmic curve: the scene darkens, the HUD must not.
      f.exposure = 0.25f;
      f.toneMap = render::ToneMap::Aces;
      if (hud) {
        render::overlay::text(f.overlay, "E", {20.0f, 30.0f}, 4.0f, {1.0f, 1.0f, 1.0f, 1.0f});
        render::overlay::rect(f.overlay, {200.0f, 30.0f}, {20.0f, 10.0f}, {0.5f, 0.5f, 0.5f, 1.0f});
        render::overlay::crosshair(f.overlay, {160.0f, 120.0f}, {1.0f, 1.0f, 1.0f, 1.0f});
      }
    }, &stats);
  };
  const render::CapturedFrame plain = scene(false);
  const render::CapturedFrame hud = scene(true);
  CHECK(stats.overlayRects > 0);
  const render::Glyph& e = *render::findGlyph('E');
  for (u32 row = 0; row < 7; ++row) {
    for (u32 col = 0; col < 5; ++col) {
      // The middle of each 4 x 4 font pixel, and its corners.
      for (const glm::uvec2 offset : {glm::uvec2(0, 0), glm::uvec2(1, 2), glm::uvec2(3, 3)}) {
        const u32 x = 20 + col * 4 + offset.x;
        const u32 y = 30 + row * 4 + offset.y;
        if ((e.rows[row] >> (4 - col)) & 1u) {
          checkBytes(hud, x, y, 255, 255, 255, 0);
        } else {
          checkSame(hud, plain, x, y, 0);
        }
      }
    }
  }
  checkSame(hud, plain, 19, 30, 0);  // just outside the glyph
  checkSame(hud, plain, 40, 30, 0);
  checkBytes(hud, 210, 35, 128, 128, 128);  // sRGB 0.5 grey stays 0.5 grey
  // The crosshair: its dot round the centre, its right tick 9 out, the gap between.
  checkBytes(hud, 160, 120, 255, 255, 255, 0);
  checkBytes(hud, 159, 119, 255, 255, 255, 0);
  checkBytes(hud, 170, 120, 255, 255, 255, 0);
  checkSame(hud, plain, 165, 120, 0);
  checkNoValidationErrors();
}

TEST_CASE("cutscene HUD pieces draw within the screen with no validation errors") {
  gpu::resetValidationCounts();
  const render::CapturedFrame frame = draw([](render::VulkanRenderer&) {}, [](render::FrameData& f) {
    const glm::vec2 screen = f.viewportSize;
    render::overlay::letterbox(f.overlay, screen, 1.0f);
    render::overlay::subtitle(f.overlay, screen, "PILOT", "Contact. Two bandits low, closing fast from the east.");
    render::overlay::skipPrompt(f.overlay, screen, "SPACE", 0.4f);
  });
  // The letterbox bars are black; the subtitle has lit text under the middle.
  const u32 bar = static_cast<u32>(std::round(static_cast<f32>(kHeight) * 0.12f));
  checkBytes(frame, 5, bar / 2, 0, 0, 0, 0);
  checkBytes(frame, kWidth - 5, kHeight - bar / 2, 0, 0, 0, 0);
  int brightest = 0;
  for (u32 y = kHeight / 2; y < kHeight - bar; ++y) {
    for (u32 x = 0; x < kWidth; ++x) brightest = std::max(brightest, brightness(frame, x, y));
  }
  CHECK(brightest > 600);
  checkNoValidationErrors();
}

int main(int argc, char** argv) {
  auto session = log::init({.filePath = {}, .level = log::Level::Warn});
  if (!session) {
    std::fprintf(stderr, "could not start logging: %s\n", session.error().message.c_str());
    return 1;
  }
  {
    auto probe = platform::Platform::create();
    if (!probe) {
      std::printf("skipping effects_render_tests: %s\n", probe.error().message.c_str());
      return kSkipExitCode;
    }
    if (!(*probe)->vulkanSupported()) {
      std::printf("skipping effects_render_tests: no Vulkan driver on this machine\n");
      return kSkipExitCode;
    }
  }
  doctest::Context context(argc, argv);
  return context.run();
}
