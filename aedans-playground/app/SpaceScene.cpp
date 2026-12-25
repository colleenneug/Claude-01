// =============================================================================
//  SpaceScene.cpp — open space (SpaceScene.h).
// =============================================================================

#include "SpaceScene.h"
#include "Skies.h"
#include "PlayerSettings.h"

#include "playground/game/erebus/MissionWorld.h"
#include "ErebusAudio.h"
#include "Quality.h"

#include "playground/core/Log.h"
#include "playground/engine/Camera.h"
#include "playground/render/Overlay.h"
#include "playground/render/Primitives.h"

#include <algorithm>
#include <cmath>
#include <format>
#include <numbers>

#include <glm/ext/matrix_transform.hpp>
#include <glm/trigonometric.hpp>

namespace playground::app {
namespace {

using log::Category;
using render::MaterialType;
namespace erebus = game::erebus;
namespace hud = render::overlay;

// Space::sunDirection_ and its light (../cpp/src/Space.h).
const glm::vec3 kSunDirection = glm::normalize(glm::vec3(-0.45f, -0.25f, -0.86f));
constexpr glm::vec3 kSunColour{1.0f, 0.95f, 0.88f};
constexpr f32 kSunIntensity = 3.4f;
constexpr glm::vec3 kAmbient{0.012f, 0.014f, 0.022f};
constexpr f32 kLookDegreesPerPixel = 0.09f;
constexpr f32 kPitchLimit = 89.0f;
constexpr f32 kFovDegrees = 70.0f;
// The stars: Space::starCount_ of them, on a sphere far beyond anything that
// can be flown to, each a constant few pixels whatever the distance.
constexpr u32 kStarCount = 3000;
constexpr f32 kStarDistance = 60000.0f;
constexpr f32 kStarAngularSize = 0.00055f;  // radians across: about a pixel at 70 degrees

render::Material planetSurface(const erebus::SpaceFlight::Body& b) {
  render::Material m{.type = MaterialType::Planet, .baseColourFactor = glm::vec4(b.tint, 1.0f),
                     .metallicFactor = 0.0f, .roughnessFactor = 0.95f};
  m.secondaryColour = b.tint2;
  m.capExtent = b.capExtent;
  return m;
}

}  // namespace

Result<std::unique_ptr<SpaceScene>> SpaceScene::create(render::Renderer& renderer, platform::Window& window,
                                                       const SpaceSceneDesc& desc) {
  if (!desc.content) return fail(Errc::InvalidArgument, "space: no content");
  std::unique_ptr<SpaceScene> scene(new SpaceScene(renderer, window, desc.content));
  scene->props_ = desc.props;
  if (Status s = scene->build(desc); !s) return tl::unexpected(std::move(s.error()));
  return scene;
}

SpaceScene::~SpaceScene() {
  if (sphere_.valid()) renderer_.destroyMesh(sphere_);
  if (box_.valid()) renderer_.destroyMesh(box_);
  if (audio_ != nullptr) audio_->stopLoops();
}

Status SpaceScene::build(const SpaceSceneDesc& desc) {
  audio_ = ErebusAudio::get(desc.sound);
  if (audio_ != nullptr && desc.undocked) audio_->play(erebus::Sfx::Undock);
  if (flight_.empty()) return fail(Errc::InvalidArgument, "space: no planets in content/planets - nowhere to fly");
  // Out here the environment is all but black: the only light is the sun.
  // The sky: the Cradle's nebula and stars where the picture is there.
  const bool panorama = !desc.skies.empty() && setSkyPanorama(renderer_, desc.skies, "sky_cradle", quality() == Quality::Low);
  if (Status s = panorama ? Status{} : renderer_.setEnvironment(render::ProceduralSky{.zenith = {0.0016f, 0.0018f, 0.0035f},
                                                                .horizon = {0.0016f, 0.0018f, 0.0035f},
                                                                .ground = {0.0016f, 0.0018f, 0.0035f},
                                                                .sunDirection = kSunDirection,
                                                                .glowColour = kSunColour,
                                                                .glowStrength = 0.4f},
                                          {});
      !s) {
    return s;
  }
  auto sphere = renderer_.createMesh(render::erebusWinding(render::sphere(1.0f, 32, 48)), "space planet");
  if (!sphere) return tl::unexpected(sphere.error());
  sphere_ = *sphere;
  auto box = renderer_.createMesh(render::erebusWinding(render::box(1.0f, 1.0f, 1.0f)), "space station part");
  if (!box) return tl::unexpected(box.error());
  box_ = *box;

  flight_.setShip(desc.shipId.empty() ? nullptr : content_->ship(desc.shipId));
  flight_.placeNear(desc.nearBody);
  previousPosition_ = flight_.position();

  // Stars scattered over the whole sky (Space::buildStars' seed, so it is the
  // same sky every time), each with its own size and brightness.
  u32 seed = 1771u;
  auto next = [&seed]() {
    seed = seed * 1664525u + 1013904223u;
    return static_cast<f32>(seed >> 8) / 16777216.0f;
  };
  stars_.reserve(kStarCount);
  starLook_.reserve(kStarCount);
  while (stars_.size() < kStarCount) {
    const glm::vec3 d{next() * 2.0f - 1.0f, next() * 2.0f - 1.0f, next() * 2.0f - 1.0f};
    const f32 len = glm::length(d);
    if (len < 0.05f || len > 1.0f) continue;
    stars_.push_back(d / len);
    starLook_.push_back({0.6f + std::pow(next(), 3.0f) * 2.6f, next()});
  }

  autopilot_ = desc.autopilot;
  autoEngage_ = desc.autoEngage;
  controls_ = playerSettings().controls();
  if (desc.captureMouse) window_.setCursorCaptured(true);
  log::info(Category::Game, "space: {} destination(s), ship {}", flight_.bodies().size(),
            flight_.ship() ? flight_.ship()->name : std::string("(defaults)"));
  return {};
}

glm::vec3 SpaceScene::lookDirection() const noexcept {
  const f32 yaw = glm::radians(yawDegrees_), pitch = glm::radians(pitchDegrees_);
  return glm::normalize(glm::vec3(std::cos(yaw) * std::cos(pitch), std::sin(pitch), std::sin(yaw) * std::cos(pitch)));
}

std::optional<Departure> SpaceScene::departureFor(const erebus::SpaceFlight::Body& body) const {
  if (body.isStation) return Departure{.kind = Departure::Kind::Dock, .bodyId = body.id, .where = "cradle"};
  if (!body.hub.empty()) return Departure{.kind = Departure::Kind::Hub, .bodyId = body.id, .where = body.hub};
  if (!body.missionId.empty()) return Departure{.kind = Departure::Kind::Land, .bodyId = body.id, .where = body.missionId};
  return std::nullopt;
}

void SpaceScene::fixedUpdate(const FixedStep& step, const platform::InputState& input) {
  const auto dt = static_cast<f32>(step.deltaSeconds);
  time_ += step.deltaSeconds;
  previousPosition_ = flight_.position();
  erebus::FlightInput in{.forward = lookDirection(),
                         .thrust = controls_.down(input, erebus::controls::kForward),
                         .brake = controls_.down(input, erebus::controls::kBack),
                         .left = controls_.down(input, erebus::controls::kLeft),
                         .right = controls_.down(input, erebus::controls::kRight),
                         .rise = controls_.down(input, erebus::controls::kJump),
                         .sink = controls_.down(input, erebus::controls::kCrouch),
                         .boost = controls_.down(input, erebus::controls::kSprint)};
  // Headless: steer at the named body, full ahead (EREBUS_SPACE_AUTOPILOT).
  if (!autopilot_.empty()) {
    for (const erebus::SpaceFlight::Body& b : flight_.bodies()) {
      if (b.id != autopilot_) continue;
      const glm::vec3 to = glm::normalize(b.pos - flight_.position());
      yawDegrees_ = glm::degrees(std::atan2(to.z, to.x));
      pitchDegrees_ = glm::degrees(std::asin(std::clamp(to.y, -1.0f, 1.0f)));
      in.forward = to;
      in.thrust = true;
    }
  }
  flight_.step(dt, in);
  topSpeedSeen_ = std::max(topSpeedSeen_, flight_.speed());
  if (audio_ != nullptr) {
    // The engine's drone rises with the speed; the boost roars when it lights.
    const f32 load = flight_.maxSpeed() > 0.0f ? std::clamp(flight_.speed() / flight_.maxSpeed(), 0.0f, 1.0f) : 0.0f;
    audio_->setLoop(erebus::Loop::Engine, 0.15f + 0.45f * load);
    if (in.boost && !boostWas_ && (in.thrust || flight_.speed() > 1.0f)) audio_->play(erebus::Sfx::Boost, 0.7f);
  }
  boostWas_ = in.boost;
  refusalT_ = std::max(0.0f, refusalT_ - dt);
  for (BeamShown& b : beams_) b.life -= dt;
  std::erase_if(beams_, [](const BeamShown& b) { return b.life <= 0.0f; });

  const bool engage = engagePressed_ || controls_.pressed(input, erebus::controls::kUse) ||
                      (autoEngage_ && flight_.engageTarget() != nullptr);
  engagePressed_ = false;
  if (!engage || departure_) return;
  const erebus::SpaceFlight::Body* target = flight_.engageTarget();
  if (target == nullptr) return;
  if (!flight_.withinReach(*target)) {
    refusal_ = std::format("{} IS BEYOND THIS SHIP'S REACH", target->name);
    refusalT_ = 3.0f;
    return;
  }
  departure_ = departureFor(*target);
  if (departure_ && audio_ != nullptr) {
    audio_->play(departure_->kind == Departure::Kind::Land ? erebus::Sfx::Warp : erebus::Sfx::Dock);
  }
  if (!departure_) {
    refusal_ = "NOWHERE TO PUT DOWN THERE";
    refusalT_ = 3.0f;
  }
}

void SpaceScene::update(const FrameTime& /*time*/, const platform::InputState& input) {
  if (!window_.cursorCaptured() && input.pressed(platform::MouseButton::Left)) {
    window_.setCursorCaptured(true);
    haveLastMouse_ = false;
  } else if (window_.cursorCaptured() && input.pressed(platform::Key::Escape)) {
    window_.setCursorCaptured(false);
  }
  if (controls_.pressed(input, erebus::controls::kUse)) engagePressed_ = true;
  const glm::vec2 mouse{static_cast<f32>(input.mouseX()), static_cast<f32>(input.mouseY())};
  if (window_.cursorCaptured() && haveLastMouse_) {
    const glm::vec2 moved = mouse - lastMouse_;
    const f32 look = kLookDegreesPerPixel * playerSettings().mouseSpeed;
    const f32 up = playerSettings().invertLook ? -1.0f : 1.0f;
    yawDegrees_ += moved.x * look;
    pitchDegrees_ = std::clamp(pitchDegrees_ - moved.y * look * up, -kPitchLimit, kPitchLimit);
  }
  lastMouse_ = mouse;
  haveLastMouse_ = window_.cursorCaptured();
}

void SpaceScene::applySettings() {
  controls_ = playerSettings().controls();
  haveLastMouse_ = false;  // back from a menu: the mouse moved while it was free
}

bool SpaceScene::consumesEscape() const { return window_.cursorCaptured(); }

std::optional<Departure> SpaceScene::takeDeparture() {
  std::optional<Departure> out;
  out.swap(departure_);
  return out;
}

void SpaceScene::extract(render::FrameData& frame, f64 alpha) {
  ++frames_;
  const glm::vec3 eye = glm::mix(previousPosition_, flight_.position(), static_cast<f32>(alpha));
  const engine::Camera camera{.projection = engine::Projection::Perspective,
                              .position = eye,
                              .target = eye + lookDirection(),
                              .up = {0.0f, 1.0f, 0.0f},
                              .fovY = glm::radians(kFovDegrees),
                              .nearPlane = 0.5f,
                              .farPlane = kStarDistance * 1.5f};
  frame.viewProjection = camera.viewProjection(frame.viewportSize);
  lastViewProjection_ = frame.viewProjection.value_or(glm::mat4(1.0f));
  frame.cameraPosition = eye;
  frame.sun = {.direction = kSunDirection, .colour = kSunColour, .intensity = kSunIntensity};
  frame.ambient = kAmbient;
  frame.environmentIntensity = 0.0f;  // the probe is a lit room; out here only the sun lights things
  frame.drawSky = true;               // near-black, with the sun's disk
  frame.fog.enabled = false;
  frame.shadows.enabled = false;
  frame.toneMap = render::ToneMap::Aces;
  frame.exposure = 1.2f;
  frame.bloom = {.enabled = quality() != Quality::Low, .threshold = 1.2f, .knee = 0.6f, .strength = 0.15f};
  frame.simpleSurfaces = quality() == Quality::Low;
  frame.renderScale = quality() == Quality::Low ? kLowRenderScale : 1.0f;

  const f32 t = static_cast<f32>(time_);
  for (const erebus::SpaceFlight::Body& b : flight_.bodies()) {
    if (!b.isStation) {
      const glm::mat4 m = glm::scale(glm::translate(glm::mat4(1.0f), b.pos), glm::vec3(b.radius));
      frame.meshes.push_back({.mesh = sphere_, .material = planetSurface(b), .transform = m, .castsShadow = false});
      continue;
    }
    // The Cradle, as its model (PropModels.h): its long spine along x, as
    // the blocks lay. Until it loads, a lit ring of blocks round a long core
    // (Space::collect).
    if (props_ != nullptr &&
        props_->draw(frame, "cradle_station",
                     glm::rotate(glm::translate(glm::mat4(1.0f), b.pos), std::numbers::pi_v<f32> * 0.5f, glm::vec3(0, 1, 0)),
                     b.radius * 2.6f, false, true)) {
      continue;
    }
    render::Material hull{.type = MaterialType::Armour, .baseColourFactor = glm::vec4(b.tint, 1.0f),
                          .metallicFactor = 0.9f, .roughnessFactor = 0.34f};
    hull.wear = 0.5f;
    frame.meshes.push_back({.mesh = box_, .material = hull,
                            .transform = glm::scale(glm::translate(glm::mat4(1.0f), b.pos),
                                                    glm::vec3(b.radius * 1.5f, b.radius * 0.45f, b.radius * 0.45f)),
                            .castsShadow = false});
    render::Material arm = hull;
    arm.baseColourFactor = glm::vec4(b.tint * 0.85f, 1.0f);
    render::Material lamp{.type = MaterialType::Emissive, .baseColourFactor = glm::vec4(0.55f, 0.85f, 1.0f, 1.0f)};
    lamp.emissiveFactor = glm::vec3(0.55f, 0.85f, 1.0f) * 4.0f;
    for (int i = 0; i < 6; ++i) {
      const f32 a = static_cast<f32>(i) / 6.0f * 2.0f * std::numbers::pi_v<f32> + t * 0.05f;
      const glm::vec3 spoke = b.pos + glm::vec3(std::cos(a), 0.0f, std::sin(a)) * b.radius * 1.1f;
      glm::mat4 m = glm::rotate(glm::translate(glm::mat4(1.0f), spoke), a, glm::vec3(0, 1, 0));
      frame.meshes.push_back({.mesh = box_, .material = arm,
                              .transform = glm::scale(m, glm::vec3(b.radius * 0.5f, b.radius * 0.22f, b.radius * 0.22f)),
                              .castsShadow = false});
      frame.meshes.push_back({.mesh = box_, .material = lamp,
                              .transform = glm::scale(glm::translate(glm::mat4(1.0f), spoke), glm::vec3(b.radius * 0.1f)),
                              .castsShadow = false});
    }
  }
  // The others' ships: a hull in their ship's colour, lit at the back.
  for (const OtherShip& o : others_) {
    const erebus::ShipDef* def = content_->ship(o.shipId);
    const glm::vec3 colour = def != nullptr ? def->colour : glm::vec3(0.6f, 0.65f, 0.7f);
    const glm::mat4 at = glm::rotate(glm::translate(glm::mat4(1.0f), o.pos), -o.yaw, glm::vec3(0, 1, 0));
    // Their ship's model where it is made (ship_<id>): its nose (+z as
    // modelled) turned to the boxes' front (+x), as big as it was built.
    if (props_ != nullptr &&
        props_->draw(frame, "ship_" + o.shipId, glm::rotate(at, std::numbers::pi_v<f32> * 0.5f, glm::vec3(0, 1, 0)), 0.0f,
                     false, true)) {
      continue;
    }
    render::Material hull{.type = MaterialType::Armour, .baseColourFactor = glm::vec4(colour, 1.0f),
                          .metallicFactor = 0.8f, .roughnessFactor = 0.35f};
    frame.meshes.push_back({.mesh = box_, .material = hull, .transform = glm::scale(at, glm::vec3(9.0f, 2.4f, 4.0f)),
                            .castsShadow = false});
    frame.meshes.push_back({.mesh = box_, .material = hull,
                            .transform = glm::scale(glm::translate(at, {-1.0f, 0.0f, 0.0f}), glm::vec3(3.0f, 0.6f, 12.0f)),
                            .castsShadow = false});
    render::Material engine{.type = MaterialType::Emissive, .baseColourFactor = glm::vec4(0.5f, 0.8f, 1.0f, 1.0f)};
    engine.emissiveFactor = glm::vec3(0.5f, 0.8f, 1.0f) * 6.0f;
    frame.meshes.push_back({.mesh = box_, .material = engine,
                            .transform = glm::scale(glm::translate(at, {-4.8f, 0.0f, 0.0f}), glm::vec3(0.6f, 1.6f, 3.0f)),
                            .castsShadow = false});
  }
  // A drop to a planet: a column of light out of it, fading.
  for (const BeamShown& b : beams_) {
    const f32 k = std::clamp(b.life / 6.0f, 0.0f, 1.0f);
    render::Material light{.type = MaterialType::Emissive, .baseColourFactor = glm::vec4(1.0f, 0.85f, 0.45f, 1.0f)};
    light.emissiveFactor = glm::vec3(1.0f, 0.85f, 0.45f) * (8.0f * k);
    const glm::vec3 mid = b.from + b.dir * (b.length * 0.5f);
    const glm::vec3 up = std::abs(b.dir.y) < 0.95f ? glm::vec3(0, 1, 0) : glm::vec3(1, 0, 0);
    const glm::vec3 x = glm::normalize(glm::cross(up, b.dir)), z = glm::cross(x, b.dir);
    glm::mat4 m(1.0f);
    m[0] = glm::vec4(x * 6.0f * k, 0.0f);
    m[1] = glm::vec4(b.dir * b.length, 0.0f);
    m[2] = glm::vec4(z * 6.0f * k, 0.0f);
    m[3] = glm::vec4(mid, 1.0f);
    frame.meshes.push_back({.mesh = box_, .material = light, .transform = m, .castsShadow = false});
  }
  // The stars stay on the sky as you fly: always the same distance out.
  for (usize i = 0; i < stars_.size(); ++i) {
    const f32 size = kStarDistance * kStarAngularSize * starLook_[i].x;
    const f32 glow = 0.55f + 0.9f * starLook_[i].y;
    frame.particles.push_back({.position = eye + stars_[i] * kStarDistance, .size = size,
                               .colour = {0.86f * glow, 0.90f * glow, 1.0f * glow, 0.0f}});
  }
}

void SpaceScene::addBeam(const std::string& bodyId, const std::string& tag) {
  for (const erebus::SpaceFlight::Body& b : flight_.bodies()) {
    if (b.id != bodyId) continue;
    const glm::vec3 out = glm::normalize(flight_.position() - b.pos + glm::vec3(0.0f, 1e-3f, 0.0f));
    beams_.push_back({.from = b.pos + out * b.radius * 0.98f, .dir = out, .length = b.radius * 1.6f, .life = 6.0f, .tag = tag});
    if (audio_ != nullptr) audio_->play(erebus::Sfx::Warp, 0.6f);
  }
}

f32 SpaceScene::yawRadians() const noexcept { return glm::radians(yawDegrees_); }

void SpaceScene::drawHud(render::OverlayList& overlay, glm::vec2 screen) {
  const f32 scale = std::max(1.0f, std::round(screen.y / 360.0f));
  // The others' tags over their ships.
  for (const OtherShip& o : others_) {
    const glm::vec4 clip = lastViewProjection_ * glm::vec4(o.pos + glm::vec3(0.0f, 5.0f, 0.0f), 1.0f);
    if (clip.w <= 0.0f) continue;
    const glm::vec2 ndc{clip.x / clip.w, clip.y / clip.w};
    if (std::abs(ndc.x) > 1.0f || std::abs(ndc.y) > 1.0f) continue;
    const glm::vec2 at{(ndc.x * 0.5f + 0.5f) * screen.x, (1.0f - (ndc.y * 0.5f + 0.5f)) * screen.y};
    const f32 d = glm::length(o.pos - flight_.position());
    hud::textCentred(overlay, std::format("{}  {:.0f}", o.tag, d), at.x, at.y, scale, {0.55f, 0.95f, 0.65f, 0.95f});
  }
  for (const BeamShown& b : beams_) {
    if (b.life > 4.0f) {
      hud::textCentred(overlay, std::format("{} DROPPED", b.tag), screen.x * 0.5f, screen.y * 0.22f, scale * 1.2f,
                       {1.0f, 0.85f, 0.45f, 0.95f});
    }
  }
  // Hud::drawSpace: a ring of ticks for a reticle, the nearest destination
  // over the top, the engage prompt in a dark box, the throttle bottom-left
  // and the controls along the bottom.
  const glm::vec3 accentColour{0.85f, 0.95f, 1.0f};
  const glm::vec4 dim{0.58f, 0.66f, 0.76f, 0.9f};
  const glm::vec4 accent(accentColour, 0.95f);
  const glm::vec4 live{0.45f, 0.95f, 0.6f, 0.98f};
  const f32 cx = screen.x * 0.5f, cy = screen.y * 0.5f;
  for (int i = 0; i < 4; ++i) {
    const f32 a = static_cast<f32>(i) * 1.5708f;
    hud::rect(overlay, {cx + std::cos(a) * 22.0f - 1.5f, cy + std::sin(a) * 22.0f - 1.5f}, {3.0f, 3.0f},
              glm::vec4(accentColour, 0.5f));
  }
  hud::rect(overlay, {cx - 1.0f, cy - 1.0f}, {2.0f, 2.0f}, accent);

  const f32 bx = 40.0f, by = screen.y - 76.0f, bw = 220.0f, bh = 12.0f;
  hud::text(overlay, "THRUST", {bx, by - 18.0f}, 1.8f, dim);
  hud::rect(overlay, {bx, by}, {bw, bh}, {0.10f, 0.12f, 0.15f, 0.8f});
  const f32 frac = std::clamp(flight_.speed() / std::max(1.0f, flight_.maxSpeed()), 0.0f, 1.0f);
  hud::rect(overlay, {bx, by}, {bw * frac, bh}, accent);
  hud::text(overlay, std::format("{} U/S", static_cast<int>(std::lround(flight_.speed()))), {bx + bw + 12.0f, by - 2.0f},
            2.0f, accent);

  if (flight_.nearestBody() >= 0) {
    const erebus::SpaceFlight::Body& b = flight_.bodies()[static_cast<usize>(flight_.nearestBody())];
    std::string name = b.name;
    std::transform(name.begin(), name.end(), name.begin(), [](unsigned char c) { return static_cast<char>(std::toupper(c)); });
    hud::textCentred(overlay, name, cx, 40.0f, 2.6f, accent);
    hud::textCentred(overlay, std::format("{} UNITS", static_cast<int>(std::lround(flight_.nearestDistance()))), cx, 74.0f,
                     2.0f, dim);
    if (const erebus::SpaceFlight::Body* target = flight_.engageTarget()) {
      if (!flight_.withinReach(*target)) {
        // Said, rather than the prompt simply not appearing.
        const std::string verb = "OUT OF REACH FOR THIS SHIP";
        const f32 w = hud::textWidth(verb, 2.6f);
        hud::rect(overlay, {cx - w * 0.5f - 18.0f, cy + 92.0f}, {w + 36.0f, 70.0f}, {0.0f, 0.0f, 0.0f, 0.55f});
        hud::textCentred(overlay, verb, cx, cy + 104.0f, 2.6f, {0.98f, 0.55f, 0.40f, 0.98f});
        hud::textCentred(overlay, "A SHIP WITH MORE REACH GETS THERE", cx, cy + 136.0f, 1.7f, dim);
      } else {
        const std::string verb = target->isStation ? "PRESS E TO DOCK AT THE CRADLE" : "PRESS E TO LAND";
        const f32 w = hud::textWidth(verb, 2.6f);
        hud::rect(overlay, {cx - w * 0.5f - 18.0f, cy + 92.0f}, {w + 36.0f, 44.0f}, {0.0f, 0.0f, 0.0f, 0.5f});
        hud::textCentred(overlay, verb, cx, cy + 104.0f, 2.6f, live);
      }
    }
  }
  if (refusalT_ > 0.0f) hud::textCentred(overlay, refusal_, cx, cy + 170.0f, 1.8f, {1.0f, 0.7f, 0.3f, 0.95f});
  hud::textCentred(overlay, "W S THRUST   A D STRAFE   SPACE / CTRL UP DOWN   SHIFT BOOST   MOUSE STEER", cx,
                   screen.y - 42.0f, 1.8f, dim);
}

void SpaceScene::logSummary() {
  const erebus::SpaceFlight::Body* near =
      flight_.nearestBody() >= 0 ? &flight_.bodies()[static_cast<usize>(flight_.nearestBody())] : nullptr;
  log::info(Category::Game, "space: {} frames, top speed {:.0f}, nearest {} at {:.0f}, in range {}", frames_,
            topSpeedSeen_, near ? near->name : std::string("-"), flight_.nearestDistance(),
            flight_.engageTarget() ? "yes" : "no");
}

}  // namespace playground::app
