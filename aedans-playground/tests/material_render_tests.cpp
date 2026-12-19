// Tests that draw Erebus Cradle's procedural surfaces and the fog on the GPU
// and read the pixels back (the maths without a GPU: material_tests):
//   - Emissive is unlit: exactly its colour whatever the sun does;
//   - fogged pixels equal render::fogAmount's numbers (height fog, clear
//     air, far limit, the sun's glow), to within 8-bit rounding;
//   - Armour has darker seams on its 0.55 m grid, and wear chips it;
//   - Terrain's second layer is warmer; Terrain and Rock ignore metallic;
//   - Planet: ice caps at the poles, and the same picture at any size;
//   - anisotropy changes reflections;
// and every test ends with 0 Vulkan validation errors.
//
// Most scenes look straight down (orthographic, 4 x 3 world units on
// 320 x 240 pixels: 80 pixels per unit, x right, z down the screen), so
// pixel (px, py) shows world (x, z) = ((px + 0.5 - 160) / 80, (py + 0.5 - 120) / 80).
// Tone mapping is off (exposure 1), so a pixel is its HDR colour, sRGB encoded.
//
// They need a display and a Vulkan driver; without either the executable
// exits 77 (CTest: skipped). White-box: the renderer's private header.

#define DOCTEST_CONFIG_IMPLEMENT
#include <doctest/doctest.h>

#include "VulkanRenderer.h"  // render/src: private
#include "playground/core/Log.h"
#include "playground/engine/Application.h"
#include "playground/engine/Camera.h"
#include "playground/gpu/Instance.h"
#include "playground/render/Fog.h"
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
      .window = {.title = "material_render_tests", .width = kWidth, .height = kHeight},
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

// A flat square facing up, `size` across, with every vertex's uv.x set to
// `weight` (the Terrain surface's layer weight).
render::MeshData floorMesh(f32 size, f32 weight = 0.0f) {
  render::MeshData mesh = render::terrainPlane(size, 1, 0.0f);
  for (render::Vertex& v : mesh.vertices) v.uv.x = weight;
  return mesh;
}

engine::Camera lookingDown(f32 height = 10.0f, f32 zoom = 1.0f) {
  return {.projection = engine::Projection::Orthographic, .position = {0.0f, height, 0.0f},
          .target = {0.0f, 0.0f, 0.0f}, .up = {0.0f, 0.0f, -1.0f}, .orthoHalfExtent = glm::vec2(2.0f, 1.5f) * zoom,
          .nearPlane = 0.1f, .farPlane = 100.0f * zoom};
}

void view(render::FrameData& f, const engine::Camera& camera) {
  f.viewProjection = camera.viewProjection(f.viewportSize);
  f.cameraPosition = camera.position;
}

// Sunlight from above and to the side, no environment, a little fill.
void sunLit(render::FrameData& f, const engine::Camera& camera) {
  view(f, camera);
  f.sun = {.direction = glm::normalize(glm::vec3(-0.3f, -1.0f, -0.4f)), .colour = {1.0f, 1.0f, 1.0f},
           .intensity = 3.0f};
  f.environmentIntensity = 0.0f;
  f.ambient = glm::vec3(0.05f);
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

// Draw one mesh with one material, looking down, sunlit: the usual test.
render::CapturedFrame drawSurface(const render::MeshData& mesh, const render::Material& material,
                                  const engine::Camera& camera = lookingDown(), f32 environment = 0.0f) {
  auto app = makeApp(2);
  render::VulkanRenderer* renderer = attachRenderer(*app);
  const render::MeshHandle handle = createMesh(*renderer, mesh);
  return renderOnce(*app, *renderer, [&](render::FrameData& f) {
    sunLit(f, camera);
    f.environmentIntensity = environment;
    f.meshes.push_back({.mesh = handle, .material = material, .transform = glm::mat4(1.0f), .castsShadow = false});
  });
}

f32 encodeSrgb(f32 linear) {
  linear = std::clamp(linear, 0.0f, 1.0f);
  return linear <= 0.0031308f ? linear * 12.92f : 1.055f * std::pow(linear, 1.0f / 2.4f) - 0.055f;
}

int toByte(f32 linear) { return static_cast<int>(std::lround(encodeSrgb(linear) * 255.0f)); }

glm::vec3 worldAt(u32 px, u32 py) {
  return {(static_cast<f32>(px) + 0.5f - 160.0f) / 80.0f, 0.0f, (static_cast<f32>(py) + 0.5f - 120.0f) / 80.0f};
}

// Checks a pixel is the linear colour `expected`, to within `tolerance` of 255 per channel.
void checkPixel(const render::CapturedFrame& frame, u32 px, u32 py, glm::vec3 expected, int tolerance = 2) {
  const auto p = frame.at(px, py);
  INFO("pixel (" << px << ", " << py << "): got " << int{p.r} << " " << int{p.g} << " " << int{p.b} << ", expected "
                 << toByte(expected.r) << " " << toByte(expected.g) << " " << toByte(expected.b));
  CHECK(std::abs(int{p.r} - toByte(expected.r)) <= tolerance);
  CHECK(std::abs(int{p.g} - toByte(expected.g)) <= tolerance);
  CHECK(std::abs(int{p.b} - toByte(expected.b)) <= tolerance);
}

int brightness(const render::CapturedFrame& frame, u32 x, u32 y) {
  const auto p = frame.at(x, y);
  return int{p.r} + int{p.g} + int{p.b};
}

// How many pixels differ by more than `threshold` (sum of channels).
usize countDifferent(const render::CapturedFrame& a, const render::CapturedFrame& b, int threshold = 6) {
  usize different = 0;
  for (u32 y = 0; y < a.height; ++y) {
    for (u32 x = 0; x < a.width; ++x) different += std::abs(brightness(a, x, y) - brightness(b, x, y)) > threshold;
  }
  return different;
}

int largestDifference(const render::CapturedFrame& a, const render::CapturedFrame& b) {
  int largest = 0;
  for (usize i = 0; i < a.rgba.size(); i += 4) {
    for (usize c = 0; c < 3; ++c) largest = std::max(largest, std::abs(int{a.rgba[i + c]} - int{b.rgba[i + c]}));
  }
  return largest;
}

glm::dvec3 meanColour(const render::CapturedFrame& frame) {
  glm::dvec3 sum(0.0);
  for (usize i = 0; i < frame.rgba.size(); i += 4) sum += glm::dvec3(frame.rgba[i], frame.rgba[i + 1], frame.rgba[i + 2]);
  return sum / static_cast<f64>(frame.rgba.size() / 4);
}

f64 brightnessSpread(const render::CapturedFrame& frame) {  // standard deviation of brightness
  f64 sum = 0.0;
  f64 squares = 0.0;
  const f64 n = static_cast<f64>(frame.width) * frame.height;
  for (u32 y = 0; y < frame.height; ++y) {
    for (u32 x = 0; x < frame.width; ++x) {
      const f64 b = brightness(frame, x, y);
      sum += b;
      squares += b * b;
    }
  }
  return std::sqrt(std::max(squares / n - (sum / n) * (sum / n), 0.0));
}

void checkNoValidationErrors() {
  const gpu::ValidationCounts counts = gpu::validationCounts();
  CHECK(counts.errors == 0);
  CHECK(counts.warnings == 0);
}

const render::Material kGrey{.baseColourFactor = {0.5f, 0.5f, 0.5f, 1.0f}, .metallicFactor = 0.0f,
                             .roughnessFactor = 0.8f};

render::Material surface(render::MaterialType type, glm::vec3 tint = {0.5f, 0.5f, 0.5f}) {
  render::Material material = kGrey;
  material.type = type;
  material.baseColourFactor = glm::vec4(tint, 1.0f);
  return material;
}

}  // namespace

// --- Emissive ----------------------------------------------------------------------------

TEST_CASE("Emissive is unlit: exactly its colour, sun or no sun") {
  gpu::resetValidationCounts();
  render::Material glow = surface(render::MaterialType::Emissive, {0.9f, 0.9f, 0.9f});  // the tint plays no part
  glow.emissiveFactor = {0.25f, 0.5f, 0.75f};
  const render::CapturedFrame lit = drawSurface(floorMesh(8.0f), glow);
  for (const auto& [x, y] : {std::pair{10u, 10u}, std::pair{160u, 120u}, std::pair{300u, 200u}}) {
    checkPixel(lit, x, y, glow.emissiveFactor, 1);
  }
  // A textured surface of the same colour is shaded (not equal to it).
  render::Material textured = kGrey;
  textured.baseColourFactor = glm::vec4(glow.emissiveFactor, 1.0f);
  const render::CapturedFrame shaded = drawSurface(floorMesh(8.0f), textured);
  CHECK(std::abs(brightness(shaded, 160, 120) - brightness(lit, 160, 120)) > 20);
  checkNoValidationErrors();
}

// --- Fog -----------------------------------------------------------------------------------

namespace {

// An emissive floor (known colour) under fog, looking down from 10 m: each
// pixel must be mix(floor, fog colour + glow, render::fogAmount(eye, point)).
struct FogCase {
  render::FogSettings fog;
  glm::vec3 sunDirection{0.0f, -1.0f, 0.0f};
};

void checkFoggedFloor(const FogCase& c) {
  constexpr glm::vec3 kFloor{0.6f, 0.2f, 0.1f};
  const render::DirectionalLight sun{.direction = c.sunDirection, .colour = {1.0f, 0.8f, 0.5f}, .intensity = 4.0f};
  auto app = makeApp(2);
  render::VulkanRenderer* renderer = attachRenderer(*app);
  const render::MeshHandle mesh = createMesh(*renderer, floorMesh(8.0f));
  render::Material material = surface(render::MaterialType::Emissive);
  material.emissiveFactor = kFloor;
  const engine::Camera camera = lookingDown(10.0f);
  const render::CapturedFrame frame = renderOnce(*app, *renderer, [&](render::FrameData& f) {
    view(f, camera);
    f.sun = sun;
    f.environmentIntensity = 0.0f;
    f.fog = c.fog;
    f.meshes.push_back({.mesh = mesh, .material = material, .transform = glm::mat4(1.0f), .castsShadow = false});
  });
  for (const auto& [px, py] : {std::pair{160u, 120u}, std::pair{0u, 0u}, std::pair{319u, 239u}, std::pair{40u, 200u},
                              std::pair{290u, 30u}}) {
    const glm::vec3 point = worldAt(px, py);
    const f32 amount = render::fogAmount(c.fog, camera.position, point);
    const glm::vec3 direction = glm::normalize(point - camera.position);
    const f32 towardSun = std::max(glm::dot(direction, -glm::normalize(sun.direction)), 0.0f);
    const glm::vec3 haze = c.fog.colour + sun.colour * c.fog.sunInscatter * std::pow(towardSun, 8.0f);
    checkPixel(frame, px, py, c.fog.enabled ? glm::mix(kFloor, haze, amount) : kFloor);
  }
}

}  // namespace

TEST_CASE("fog on the GPU matches render::fogAmount, pixel for pixel") {
  gpu::resetValidationCounts();
  const render::FogSettings base{.enabled = true, .colour = {0.1f, 0.3f, 0.5f}, .density = 0.06f,
                                 .heightFalloff = 0.1f, .baseHeight = -1.0f, .sunInscatter = 0.0f};
  SUBCASE("off by default: the floor's own colour") { checkFoggedFloor({.fog = {}}); }
  SUBCASE("height fog, thicker toward the corners (farther, and lower down the ray)") { checkFoggedFloor({.fog = base}); }
  SUBCASE("uniform fog (no height falloff)") {
    render::FogSettings fog = base;
    fog.heightFalloff = 0.0f;
    fog.density = 0.03f;
    checkFoggedFloor({.fog = fog});
  }
  SUBCASE("clear air: a start distance past the floor leaves it untouched") {
    render::FogSettings fog = base;
    fog.startDistance = 50.0f;
    checkFoggedFloor({.fog = fog});
  }
  SUBCASE("a start distance part way: only the far part of the ray fogs") {
    render::FogSettings fog = base;
    fog.startDistance = 6.0f;
    fog.density = 0.3f;
    checkFoggedFloor({.fog = fog});
  }
  SUBCASE("the far limit: solid fog at the end distance, a ramp before it") {
    render::FogSettings fog = base;
    fog.density = 0.0f;
    fog.startDistance = 5.0f;
    fog.endDistance = 11.0f;  // the floor is 10 to 10.3 m away: most of the way along the ramp
    checkFoggedFloor({.fog = fog});
  }
  SUBCASE("the sun's glow: looking toward the sun, the haze takes on its colour (not its intensity)") {
    render::FogSettings fog = base;
    fog.sunInscatter = 0.8f;
    checkFoggedFloor({.fog = fog, .sunDirection = {0.0f, 1.0f, 0.0f}});  // shining up: we look straight at it
  }
  checkNoValidationErrors();
}

TEST_CASE("fog changes nothing when off: a textured scene renders bit for bit as before") {
  gpu::resetValidationCounts();
  const render::CapturedFrame plain = drawSurface(render::box(1.5f, 1.0f, 1.0f), kGrey);
  render::FogSettings fog;  // disabled, but with every number set: still nothing
  fog.density = 1.0f;
  fog.endDistance = 2.0f;
  auto app = makeApp(2);
  render::VulkanRenderer* renderer = attachRenderer(*app);
  const render::MeshHandle mesh = createMesh(*renderer, render::box(1.5f, 1.0f, 1.0f));
  const render::CapturedFrame withSettings = renderOnce(*app, *renderer, [&](render::FrameData& f) {
    sunLit(f, lookingDown());
    f.fog = fog;
    f.meshes.push_back({.mesh = mesh, .material = kGrey, .transform = glm::mat4(1.0f), .castsShadow = false});
  });
  CHECK(largestDifference(plain, withSettings) == 0);
  checkNoValidationErrors();
}

// --- Armour --------------------------------------------------------------------------------

TEST_CASE("Armour: 0.55 m plates with darker seams; wear chips the paint") {
  gpu::resetValidationCounts();
  render::Material armour = surface(render::MaterialType::Armour, {0.45f, 0.5f, 0.55f});
  armour.wear = 0.0f;  // no chips: seams and plate drift only
  const render::CapturedFrame plates = drawSurface(floorMesh(8.0f), armour);
  // Seams run through the middle of each 0.55 m cell of the world: at
  // x = 0.825 (0.275 + 0.55); x = 0.55 and 1.1 are the middles of the
  // plates either side. The row at z = 0.55 is mid-plate in z.
  const u32 row = static_cast<u32>(120.0f + 80.0f * 0.55f);
  const int seam = brightness(plates, static_cast<u32>(160.0f + 80.0f * 0.825f), row);
  const int left = brightness(plates, static_cast<u32>(160.0f + 80.0f * 0.55f), row);
  const int right = brightness(plates, static_cast<u32>(160.0f + 80.0f * 1.1f), row);
  INFO("seam " << seam << ", plates " << left << " and " << right);
  CHECK(seam < left - 15);
  CHECK(seam < right - 15);
  // A plain textured floor of the same colour is uniform; armour is not.
  const render::CapturedFrame plain = drawSurface(floorMesh(8.0f), kGrey);
  CHECK(brightnessSpread(plates) > brightnessSpread(plain) + 3.0);

  armour.wear = 1.6f;
  const render::CapturedFrame worn = drawSurface(floorMesh(8.0f), armour);
  CHECK(countDifferent(plates, worn) > kWidth * kHeight / 100);  // chips: more than 1% of the floor changed
  checkNoValidationErrors();
}

// --- Terrain and Rock ------------------------------------------------------------------------

TEST_CASE("Terrain: the second layer (uv.x = 1) is warmer than the first; both are bumpy, neither metal") {
  gpu::resetValidationCounts();
  const render::Material terrain = surface(render::MaterialType::Terrain, {0.4f, 0.4f, 0.4f});
  const render::CapturedFrame first = drawSurface(floorMesh(8.0f, 0.0f), terrain);
  const render::CapturedFrame second = drawSurface(floorMesh(8.0f, 1.0f), terrain);
  const glm::dvec3 a = meanColour(first);
  const glm::dvec3 b = meanColour(second);
  INFO("first layer " << a.r << " " << a.g << " " << a.b << ", second " << b.r << " " << b.g << " " << b.b);
  CHECK(b.r / b.b > a.r / a.b + 0.05);  // x (1.12, 1.04, 0.92): redder, less blue
  CHECK(brightnessSpread(first) > 1.0);
  // Metallic plays no part: stone is never metal.
  render::Material metal = terrain;
  metal.metallicFactor = 1.0f;
  CHECK(largestDifference(first, drawSurface(floorMesh(8.0f, 0.0f), metal)) == 0);
  checkNoValidationErrors();
}

TEST_CASE("Rock: a strongly bumped stone; metallic plays no part") {
  gpu::resetValidationCounts();
  const render::Material rock = surface(render::MaterialType::Rock, {0.35f, 0.33f, 0.3f});
  const render::CapturedFrame stone = drawSurface(floorMesh(8.0f), rock);
  const render::CapturedFrame plain = drawSurface(floorMesh(8.0f), kGrey);
  CHECK(brightnessSpread(stone) > brightnessSpread(plain) + 3.0);
  render::Material metal = rock;
  metal.metallicFactor = 1.0f;
  CHECK(largestDifference(stone, drawSurface(floorMesh(8.0f), metal)) == 0);
  checkNoValidationErrors();
}

// --- Planet ----------------------------------------------------------------------------------

TEST_CASE("Planet: ice caps whiten the poles; the pattern is the same at any size") {
  gpu::resetValidationCounts();
  render::Material planet = surface(render::MaterialType::Planet, {0.05f, 0.12f, 0.35f});  // seas
  planet.secondaryColour = {0.2f, 0.35f, 0.1f};                                              // continents
  // Looking straight down at the north pole: the centre of the picture.
  const render::CapturedFrame bare = drawSurface(render::sphere(1.2f, 48, 96), planet);
  planet.capExtent = 0.6f;
  const render::CapturedFrame iced = drawSurface(render::sphere(1.2f, 48, 96), planet);
  const auto pole = iced.at(160, 120);
  INFO("pole with ice " << int{pole.r} << " " << int{pole.g} << " " << int{pole.b} << ", without "
                        << brightness(bare, 160, 120));
  CHECK(brightness(iced, 160, 120) > brightness(bare, 160, 120) + 60);
  CHECK(std::abs(int{pole.r} - int{pole.b}) < 40);  // white-ish: not the blue sea or green land
  // Twice the size, seen from twice as far with twice the view: the same picture.
  engine::Camera farView = lookingDown(20.0f, 2.0f);
  const render::CapturedFrame big = drawSurface(render::sphere(2.4f, 48, 96), planet, farView);
  CHECK(countDifferent(iced, big, 9) < kWidth * kHeight / 200);  // edge pixels may round differently
  checkNoValidationErrors();
}

// --- Anisotropy ---------------------------------------------------------------------------------

TEST_CASE("anisotropy bends reflections along world up: a shiny wall's picture changes") {
  gpu::resetValidationCounts();
  // A vertical wall facing the camera (+z), so world up runs across it.
  render::MeshData wall = floorMesh(6.0f);
  for (render::Vertex& v : wall.vertices) {
    v.position = {v.position.x, -v.position.z, 0.0f};  // y = -z: the plane stands up, still facing the viewer
    v.normal = {0.0f, 0.0f, 1.0f};
  }
  const engine::Camera front{.projection = engine::Projection::Perspective, .position = {0.0f, 0.0f, 4.0f},
                             .target = {0.0f, 0.0f, 0.0f}, .up = {0.0f, 1.0f, 0.0f}, .nearPlane = 0.1f,
                             .farPlane = 50.0f};
  render::Material metal = surface(render::MaterialType::Armour, {0.9f, 0.9f, 0.92f});
  metal.metallicFactor = 1.0f;
  metal.roughnessFactor = 0.15f;
  metal.wear = 0.0f;
  const render::CapturedFrame round = drawSurface(wall, metal, front, 1.0f);
  metal.anisotropy = 0.8f;
  const render::CapturedFrame brushed = drawSurface(wall, metal, front, 1.0f);
  CHECK(countDifferent(round, brushed) > kWidth * kHeight / 20);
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
      std::printf("skipping material_render_tests: %s\n", probe.error().message.c_str());
      return kSkipExitCode;
    }
    if (!(*probe)->vulkanSupported()) {
      std::printf("skipping material_render_tests: no Vulkan driver on this machine\n");
      return kSkipExitCode;
    }
  }
  doctest::Context context(argc, argv);
  return context.run();
}
