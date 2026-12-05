// =============================================================================
//  SurfaceScene.cpp — Erebus Cradle's procedural surfaces and fog (SurfaceScene.h).
// =============================================================================

#include "SurfaceScene.h"

#include "playground/core/Log.h"
#include "playground/render/Primitives.h"

#include <cmath>
#include <numbers>

#include <glm/ext/matrix_transform.hpp>
#include <glm/trigonometric.hpp>

namespace playground::app {
namespace {

using log::Category;
using render::MaterialType;

const glm::vec3 kSunDirection = glm::normalize(glm::vec3(-0.5f, -0.55f, -0.65f));  // low: a dusk sun
constexpr f32 kPlanetTurnPerSecond = 0.15f;  // radians

// Erebus Cradle's defaults: DrawItem's armour (../cpp/src/Draw.h), and a
// mission's fog (../cpp/src/Content.h, Scene.h).
render::Material armour(f32 wear, glm::vec3 tint = {0.6f, 0.63f, 0.68f}) {
  render::Material m{.type = MaterialType::Armour, .baseColourFactor = glm::vec4(tint, 1.0f), .metallicFactor = 0.85f,
                     .roughnessFactor = 0.25f};
  m.wear = wear;
  return m;
}

render::Material surface(MaterialType type, glm::vec3 tint, f32 roughness = 0.9f) {
  return {.type = type, .baseColourFactor = glm::vec4(tint, 1.0f), .metallicFactor = 0.0f,
          .roughnessFactor = roughness};
}

render::FogSettings missionFog() {
  return {.enabled = true, .colour = {0.42f, 0.30f, 0.34f}, .density = 0.011f, .heightFalloff = 0.05f,
          .baseHeight = -1.0f, .startDistance = 0.0f, .endDistance = 0.0f, .sunInscatter = 0.9f};
}

glm::mat4 at(glm::vec3 position, f32 yawRadians = 0.0f) {
  return glm::rotate(glm::translate(glm::mat4(1.0f), position), yawRadians, glm::vec3(0, 1, 0));
}

}  // namespace

Result<std::unique_ptr<SurfaceScene>> SurfaceScene::create(render::Renderer& renderer) {
  std::unique_ptr<SurfaceScene> scene(new SurfaceScene(renderer));
  if (Status s = scene->build(); !s) return tl::unexpected(std::move(s.error()));
  return scene;
}

SurfaceScene::~SurfaceScene() {
  for (const render::MeshHandle mesh : meshes_) renderer_.destroyMesh(mesh);
}

Status SurfaceScene::build() {
  if (Status s = renderer_.setEnvironment(render::ProceduralSky{.zenith = {0.10f, 0.12f, 0.24f},
                                                                .horizon = {0.55f, 0.40f, 0.42f},
                                                                .sunDirection = kSunDirection},
                                          {});
      !s) {
    return s;
  }
  auto add = [&](const render::MeshData& data, const char* name) -> Result<render::MeshHandle> {
    auto mesh = renderer_.createMesh(data, name);
    if (mesh) meshes_.push_back(*mesh);
    return mesh;
  };
  // Erebus Cradle's level floor: 40 m, a vertex every 2 m, noise scale 0.06.
  auto ground = add(render::terrainPlane(40.0f, 20, 0.06f), "terrain");
  auto wall = add(render::box(12.0f, 3.0f, 0.6f), "wall");
  auto crate = add(render::box(1.2f, 1.2f, 1.2f), "crate");
  auto pillar = add(render::box(0.9f, 4.0f, 0.9f), "pillar");
  auto strip = add(render::box(2.4f, 0.12f, 0.12f), "light strip");
  auto globe = add(render::sphere(1.1f, 48, 96), "planet");
  auto pedestal = add(render::box(1.4f, 0.8f, 1.4f), "pedestal");
  for (const auto* mesh : {&ground, &wall, &crate, &pillar, &strip, &globe, &pedestal}) {
    if (!*mesh) return tl::unexpected(mesh->error());
  }

  objects_.push_back({.mesh = *ground, .material = surface(MaterialType::Terrain, {0.30f, 0.27f, 0.25f})});
  objects_.push_back({.mesh = *wall, .material = armour(1.0f), .transform = at({0.0f, 1.5f, -6.0f})});
  objects_.push_back({.mesh = *wall, .material = armour(0.6f, {0.45f, 0.48f, 0.52f}),
                      .transform = at({-7.0f, 1.5f, 0.0f}, std::numbers::pi_v<f32> / 2.0f)});
  // Crates: from fresh paint to badly chipped, and one brushed-metal one.
  const f32 wears[] = {0.0f, 0.8f, 1.6f};
  for (int i = 0; i < 3; ++i) {
    objects_.push_back({.mesh = *crate, .material = armour(wears[i], {0.55f, 0.36f, 0.22f}),
                        .transform = at({-2.4f + 1.6f * static_cast<f32>(i), 0.6f, -3.6f}, 0.2f * static_cast<f32>(i))});
  }
  render::Material brushed = armour(0.0f, {0.8f, 0.8f, 0.82f});
  brushed.roughnessFactor = 0.2f;
  brushed.anisotropy = 0.8f;
  objects_.push_back({.mesh = *crate, .material = brushed, .transform = at({2.8f, 0.6f, -3.4f}, -0.3f)});
  for (const glm::vec3 p : {glm::vec3(4.5f, 2.0f, -1.0f), glm::vec3(5.5f, 2.0f, 2.5f), glm::vec3(-4.5f, 2.0f, 3.5f)}) {
    objects_.push_back({.mesh = *pillar, .material = surface(MaterialType::Rock, {0.36f, 0.33f, 0.30f}),
                        .transform = at(p, p.x)});
  }
  // Light strips along the main wall: emissive, bright enough to bloom.
  render::Material glow = surface(MaterialType::Emissive, glm::vec3(1.0f));
  glow.emissiveFactor = {4.0f, 1.6f, 0.5f};
  for (const f32 x : {-3.0f, 0.0f, 3.0f}) {
    objects_.push_back({.mesh = *strip, .material = glow, .transform = at({x, 2.4f, -5.65f})});
  }
  objects_.push_back({.mesh = *pedestal, .material = armour(0.3f, {0.3f, 0.32f, 0.35f}),
                      .transform = at({0.0f, 0.4f, 0.5f})});
  render::Material planet = surface(MaterialType::Planet, {0.05f, 0.14f, 0.32f});  // seas
  planet.secondaryColour = {0.30f, 0.36f, 0.16f};                                    // continents
  planet.capExtent = 0.3f;
  objects_.push_back({.mesh = *globe, .material = planet, .transform = at({0.0f, 1.95f, 0.5f}), .spins = true});

  controller_.orbit({0.0f, 1.2f, -1.0f}, 11.0f, glm::radians(-28.0f), glm::radians(-16.0f));
  log::info(Category::Game, "surfaces scene: {} objects in Erebus Cradle's procedural surfaces, fog on (F toggles)",
            objects_.size());
  return {};
}

void SurfaceScene::fixedUpdate(const FixedStep& step, const platform::InputState& /*input*/) {
  previousSpin_ = spin_;
  spin_ += kPlanetTurnPerSecond * static_cast<f32>(step.deltaSeconds);
}

void SurfaceScene::update(const FrameTime& time, const platform::InputState& input) {
  if (input.pressed(platform::Key::F)) {
    fog_ = !fog_;
    log::info(Category::Game, "fog {}", fog_ ? "on" : "off");
  }
  if (input.pressed(platform::Key::Tab)) {
    controller_.setMode(controller_.mode() == engine::CameraMode::Orbit ? engine::CameraMode::Fly
                                                                        : engine::CameraMode::Orbit);
  }
  controller_.update(input, static_cast<f32>(time.deltaSeconds), camera_);
}

void SurfaceScene::extract(render::FrameData& frame, f64 alpha) {
  ++frames_;
  framesWithFog_ += fog_ ? 1 : 0;
  frame.viewProjection = camera_.viewProjection(frame.viewportSize);
  frame.cameraPosition = camera_.position;
  frame.sun = {.direction = kSunDirection, .colour = {1.0f, 0.78f, 0.6f}, .intensity = 3.2f};
  frame.environmentIntensity = 0.8f;
  frame.drawSky = true;
  frame.fog = missionFog();
  frame.fog.enabled = fog_;
  frame.toneMap = render::ToneMap::Aces;
  frame.exposure = 1.2f;
  frame.bloom = {.enabled = true, .threshold = 1.2f, .knee = 0.6f, .strength = 0.15f};
  frame.shadows.enabled = true;
  render::Aabb arena;
  arena.add({-8.0f, 0.0f, -7.0f});
  arena.add({7.0f, 4.0f, 5.0f});
  frame.shadows.bounds = arena;
  const f32 spin = previousSpin_ + (spin_ - previousSpin_) * static_cast<f32>(alpha);
  for (const Object& object : objects_) {
    const glm::mat4 transform = object.spins ? glm::rotate(object.transform, spin, glm::vec3(0, 1, 0)) : object.transform;
    frame.meshes.push_back({.mesh = object.mesh, .material = object.material, .transform = transform,
                            .castsShadow = object.material.type != MaterialType::Emissive});
  }
}

// One line for the log at exit (surfaces_smoke keeps it in surfaces_smoke.log).
void SurfaceScene::logSummary() {
  log::info(Category::Game, "surfaces scene: {} objects drawn for {} frames ({} with fog)", objects_.size(), frames_,
            framesWithFog_);
}

}  // namespace playground::app
