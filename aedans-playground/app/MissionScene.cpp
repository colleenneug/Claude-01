// =============================================================================
//  MissionScene.cpp — an Erebus Cradle mission, played (MissionScene.h).
// =============================================================================

#include "MissionScene.h"

#include "playground/audio/Synth.h"
#include "playground/core/Log.h"
#include "playground/engine/Camera.h"
#include "playground/game/erebus/Cutscenes.h"
#include "playground/game/erebus/SiteRender.h"
#include "playground/render/Overlay.h"
#include "playground/render/Primitives.h"

#include <algorithm>
#include <cmath>
#include <format>
#include <initializer_list>

#include <glm/ext/matrix_transform.hpp>
#include <glm/trigonometric.hpp>

namespace playground::app {
namespace {

using log::Category;
namespace erebus = game::erebus;

// Erebus Cradle's numbers (../cpp/src: Camera.cpp, main.cpp, Renderer.cpp, Hud.cpp).
constexpr f32 kLookDegreesPerPixel = 0.09f;
constexpr f32 kPitchLimit = 89.0f;
constexpr f32 kFovDegrees = 68.0f;
constexpr f32 kEnvironmentIntensity = 0.35f;
constexpr usize kMaxLamps = 64;  // the brightest lit panels get a lamp each (the renderer takes 256)
const glm::vec3 kHudAccent{0.85f, 0.95f, 1.0f};
const glm::vec3 kSunDirection = glm::normalize(glm::vec3(-0.62f, -0.34f, -0.32f));

// A pickup lying in the site (Game::drawPickups, a weapon that is not loot):
// a long flat pale-blue slab, glowing, bobbing and turning.
const glm::vec3 kPickupTint{0.62f, 0.86f, 1.0f};
constexpr f32 kPickupGlow = 2.4f;
const glm::vec3 kPickupSize{0.16f, 0.13f, 0.72f};

// Notes one after another, each a short tone with a quieter octave over it
// (Audio.cpp's notes()): the chime and the pickup are made of these.
audio::Pcm notes(std::initializer_list<f32> hertz, f32 step, f32 each, u32 sampleRate, f32 volume) {
  audio::Pcm out{.samples = {}, .sampleRate = sampleRate};
  f32 at = 0.0f;
  for (const f32 f : hertz) {
    const audio::Pcm low = audio::synth::tone(f, each, sampleRate, volume);
    const audio::Pcm high = audio::synth::tone(f * 2.0f, each, sampleRate, volume * 0.25f);
    const auto start = static_cast<usize>(at * static_cast<f32>(sampleRate));
    out.samples.resize(std::max(out.samples.size(), start + low.samples.size()), 0.0f);
    for (usize i = 0; i < low.samples.size(); ++i) out.samples[start + i] += low.samples[i] + high.samples[i];
    at += step;
  }
  return out;
}

}  // namespace

Result<std::unique_ptr<MissionScene>> MissionScene::create(render::Renderer& renderer, platform::Window& window,
                                                           JobSystem& jobs, audio::AudioEngine* sound,
                                                           const MissionSceneDesc& desc) {
  std::unique_ptr<MissionScene> scene(new MissionScene(renderer, window, sound));
  if (Status s = scene->build(jobs, desc); !s) return tl::unexpected(std::move(s.error()));
  return scene;
}

MissionScene::~MissionScene() {
  window_.setCursorCaptured(false);
  if (unitBox_.valid()) renderer_.destroyMesh(unitBox_);
  if (sound_ != nullptr) {
    for (const audio::ClipId clip : {commsClip_, pickupClip_, chimeClip_}) {
      if (clip.valid()) sound_->removeClip(clip);
    }
  }
}

Status MissionScene::build(JobSystem& jobs, const MissionSceneDesc& desc) {
  auto content = erebus::ContentLibrary::load(desc.contentRoot);
  if (!content) return tl::unexpected(std::move(content.error()));
  for (const erebus::ContentWarning& w : content->warnings()) {
    log::warn(Category::Game, "{}:{}: {}", w.file, w.line, w.message);
  }
  const erebus::MissionDef* mission = content->mission(desc.missionId);
  if (mission == nullptr) {
    return fail(Errc::InvalidArgument, "no mission \"{}\" in {}", desc.missionId, desc.contentRoot.string());
  }
  auto world = erebus::MissionWorld::create(*mission, *content, &jobs);
  if (!world) return tl::unexpected(std::move(world.error()));
  world_ = std::move(*world);
  controls_ = erebus::erebusControls();

  // The sky: the mission's two colours, its sun low in the west.
  sunDirection_ = kSunDirection;
  if (Status s = renderer_.setEnvironment(render::ProceduralSky{.zenith = mission->skyZenith,
                                                                .horizon = mission->skyHorizon,
                                                                .ground = mission->floorColour,
                                                                .sunDirection = sunDirection_,
                                                                .glowColour = mission->sunColour},
                                          {});
      !s) {
    return s;
  }
  // A roofed place says its fill; outside it is a little of the sky's colour.
  ambient_ = mission->ambientSet ? mission->ambient : mission->skyHorizon * 0.070f + mission->skyZenith * 0.055f;

  auto box = renderer_.createMesh(render::box(1.0f, 1.0f, 1.0f), "erebus unit box");
  if (!box) return tl::unexpected(std::move(box.error()));
  unitBox_ = *box;
  erebus::appendSiteMeshes(world_->site(), unitBox_, siteMeshes_);
  lamps_ = erebus::sitePointLights(world_->site(), kMaxLamps);

  motes_ = particles_.addEmitter(engine::particles::dustMotes(300, 12.0f));
  makeSounds();

  yawDegrees_ = glm::degrees(world_->spawnYawRadians());
  world_->start();
  if (desc.captureMouse) window_.setCursorCaptured(true);
  log::info(Category::Game, "mission \"{}\" ({}): site \"{}\", {} parts drawn, {} lamps, {} objectives",
            mission->id, mission->name, mission->layout, siteMeshes_.size(), lamps_.size(),
            world_->site().objectives.size());
  return {};
}

// Audio.cpp's recipes, from the engine's tones: the radio's two-note blip,
// the pickup's two rising notes and the objective chime's three.
void MissionScene::makeSounds() {
  if (sound_ == nullptr) return;
  const u32 rate = sound_->sampleRate();
  auto clip = [&](const audio::Pcm& pcm, const char* name) {
    auto id = sound_->addClip(pcm.samples, 1, pcm.sampleRate, name);
    if (!id) log::warn(Category::Game, "no \"{}\" sound: {}", name, id.error().message);
    return id ? *id : audio::ClipId{};
  };
  commsClip_ = clip(notes({1760.0f, 2349.0f}, 0.06f, 0.06f, rate, 0.5f), "comms");
  pickupClip_ = clip(notes({660.0f, 990.0f}, 0.06f, 0.2f, rate, 0.5f), "pickup");
  chimeClip_ = clip(notes({523.0f, 659.0f, 784.0f}, 0.09f, 0.4f, rate, 0.8f), "objective");
}

void MissionScene::play(audio::ClipId clip, f32 volume) {
  if (sound_ == nullptr || !clip.valid()) return;
  if (auto voice = sound_->play(clip, {.volume = volume, .spatial = false}); !voice) {
    log::debug(Category::Game, "sound not played: {}", voice.error().message);
  }
}

// What the mission did last step: cutscenes to roll, sounds to play.
void MissionScene::handleEvents(u64 tick) {
  for (const erebus::MissionEvent& event : world_->takeEvents()) {
    using Kind = erebus::MissionEvent::Kind;
    switch (event.kind) {
      case Kind::PlayCutscene: {
        auto sequence = erebus::missionCutscene(world_->mission(), event.text);
        if (!sequence) {
          log::warn(Category::Game, "cutscene \"{}\" not played: {}", event.text, sequence.error().message);
        } else if (Status s = cutscene_.start(*sequence, tick); !s) {
          log::warn(Category::Game, "cutscene \"{}\" not played: {}", event.text, s.error().message);
        } else {
          ++cutscenesPlayed_;
          log::info(Category::Game, "cutscene \"{}\" ({:.1f} s)", event.text, sequence->duration);
        }
        break;
      }
      case Kind::TriggerFired: ++triggersFired_; break;
      case Kind::ObjectiveDone:
        ++chimes_;
        play(chimeClip_, 0.52f);
        break;
      case Kind::WeaponPickedUp:
        ++pickupsTaken_;
        play(pickupClip_, 0.5f);
        break;
      case Kind::CommsLine:
        ++commsLines_;
        play(commsClip_, 0.3f);
        break;
      case Kind::MissionComplete: log::info(Category::Game, "mission complete"); break;
    }
  }
}

void MissionScene::fixedUpdate(const FixedStep& step, const platform::InputState& input) {
  const auto dt = static_cast<f32>(step.deltaSeconds);
  const u64 tick = tick_++;
  handleEvents(tick);

  const auto onEvent = [](const engine::CutsceneEvent& event) {
    log::debug(Category::Game, "cutscene event {} {}", event.action, event.target);
  };
  cutscene_.tick(tick, onEvent);
  const bool skipHeld = input.down(platform::Key::Space) || input.down(platform::Key::Escape);
  if (cutscene_.active() && cutscene_.holdSkip(skipHeld)) {
    cutscene_.skip(onEvent);
    ++cutscenesSkipped_;
  }
  // The Space that skipped a cutscene (or was held through one) is not a jump.
  const bool active = cutscene_.active();
  if (cutsceneWasActive_ && !active) jumpNeedsRelease_ = true;
  cutsceneWasActive_ = active;

  erebus::MotorInput controls = erebus::readControls(controls_, input);
  if (!controls.jump) jumpNeedsRelease_ = false;
  if (jumpNeedsRelease_) controls.jump = false;
  world_->step(dt, controls, glm::radians(yawDegrees_), active);

  particles_.setPosition(motes_, world_->playerEye());
  particles_.update(dt);
}

void MissionScene::update(const FrameTime& /*time*/, const platform::InputState& input) {
  // Click to take the mouse, Escape to give it back (a cutscene's Escape is a skip).
  if (!window_.cursorCaptured() && input.pressed(platform::MouseButton::Left)) {
    window_.setCursorCaptured(true);
    haveLastMouse_ = false;
  } else if (window_.cursorCaptured() && !cutscene_.active() && input.pressed(platform::Key::Escape)) {
    window_.setCursorCaptured(false);
  }
  const glm::vec2 mouse{static_cast<f32>(input.mouseX()), static_cast<f32>(input.mouseY())};
  if (window_.cursorCaptured() && haveLastMouse_ && !cutscene_.active()) {
    const glm::vec2 moved = mouse - lastMouse_;
    yawDegrees_ += moved.x * kLookDegreesPerPixel;
    pitchDegrees_ = std::clamp(pitchDegrees_ - moved.y * kLookDegreesPerPixel, -kPitchLimit, kPitchLimit);
  }
  lastMouse_ = mouse;
  haveLastMouse_ = window_.cursorCaptured();
}

bool MissionScene::consumesEscape() const { return cutscene_.active() || window_.cursorCaptured(); }

glm::vec3 MissionScene::lookDirection() const noexcept {
  const f32 yaw = glm::radians(yawDegrees_), pitch = glm::radians(pitchDegrees_);
  return glm::normalize(
      glm::vec3(std::cos(yaw) * std::cos(pitch), std::sin(pitch), std::sin(yaw) * std::cos(pitch)));
}

// The eye between the last two steps (no 120 Hz judder), where you look.
engine::CameraPose MissionScene::playerPose(f32 alpha) const {
  const glm::vec3 feet = glm::mix(world_->previousPlayerFeet(), world_->playerFeet(), alpha);
  const glm::vec3 eye = feet + glm::vec3(0.0f, world_->motor().eyeHeight(), 0.0f);
  return {.position = eye, .rotation = engine::lookRotation(eye, eye + lookDirection()), .fovDegrees = kFovDegrees};
}

void MissionScene::extract(render::FrameData& frame, f64 alpha) {
  ++frames_;
  const auto blend = static_cast<f32>(alpha);
  const engine::CameraPose pose = cutscene_.camera(playerPose(blend), blend);
  const engine::Camera camera{.projection = engine::Projection::Perspective,
                              .position = pose.position,
                              .target = pose.position + pose.forward(),
                              .up = {0.0f, 1.0f, 0.0f},
                              .fovY = glm::radians(pose.fovDegrees),
                              .nearPlane = 0.05f,
                              .farPlane = 600.0f};
  frame.viewProjection = camera.viewProjection(frame.viewportSize);
  frame.cameraPosition = camera.position;

  const erebus::MissionDef& mission = world_->mission();
  frame.sun = {.direction = sunDirection_, .colour = mission.sunColour, .intensity = mission.sunIntensity};
  frame.ambient = ambient_;
  frame.environmentIntensity = kEnvironmentIntensity;
  frame.drawSky = true;
  frame.fog = {.enabled = true, .colour = mission.fogColour, .density = mission.fogDensity, .heightFalloff = 0.05f,
               .baseHeight = -1.0f, .startDistance = 0.0f, .endDistance = 0.0f, .sunInscatter = 0.9f};
  frame.toneMap = render::ToneMap::Aces;
  frame.exposure = 1.2f;
  frame.bloom = {.enabled = true, .threshold = 1.2f, .knee = 0.6f, .strength = 0.15f};
  frame.shadows = {.enabled = true, .cascades = 3, .maxDistance = 60.0f};
  // The cutscenes get a soft background; in play everything stays sharp.
  frame.depthOfField = {.enabled = cutscene_.active(), .focusDistance = 6.0f, .focusRange = 14.0f};
  frame.pointLights.insert(frame.pointLights.end(), lamps_.begin(), lamps_.end());
  particles_.extract(frame.particles);

  frame.meshes.insert(frame.meshes.end(), siteMeshes_.begin(), siteMeshes_.end());
  render::Material glow{.type = render::MaterialType::Emissive, .baseColourFactor = glm::vec4(kPickupTint, 1.0f)};
  glow.emissiveFactor = kPickupTint * kPickupGlow;
  for (const erebus::MissionWorld::Pickup& p : world_->pickups()) {
    if (p.taken) continue;
    const glm::vec3 at = p.drop.position + glm::vec3(0.0f, std::sin(p.bob) * 0.12f, 0.0f);
    glm::mat4 transform = glm::translate(glm::mat4(1.0f), at);
    transform = glm::rotate(transform, p.bob * 0.8f, glm::normalize(glm::vec3(0.2f, 1.0f, 0.1f)));
    transform = glm::scale(transform, kPickupSize);
    frame.meshes.push_back({.mesh = unitBox_, .material = glow, .transform = transform, .castsShadow = false});
  }
}

// The radio, bottom-left above where the health bar goes: the speaker in
// the accent colour, the line wrapped beside it (Hud::draw's comms box).
void MissionScene::drawComms(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const f32 a = world_->commsAlpha();
  if (a <= 0.001f || world_->commsLine().empty()) return;
  constexpr f32 kScale = 2.0f, kLineHeight = 24.0f, kLeft = 24.0f, kPad = 12.0f;
  const std::string speaker = world_->commsSpeaker().empty() ? std::string() : world_->commsSpeaker() + ":";
  const f32 speakerWidth = speaker.empty() ? 0.0f : hud::textWidth(speaker, kScale) + 10.0f;
  const f32 maxWidth = screen.x - kLeft - kPad * 2.0f - 24.0f - speakerWidth;
  const std::vector<std::string> lines = hud::wrap(world_->commsLine(), kScale, maxWidth);
  const f32 boxHeight = 12.0f + kLineHeight * static_cast<f32>(lines.size());
  const f32 top = screen.y - 118.0f - boxHeight;
  f32 widest = 0.0f;
  for (usize i = 0; i < lines.size(); ++i) {
    widest = std::max(widest, hud::textWidth(lines[i], kScale) + (i == 0 ? speakerWidth : 0.0f));
  }
  hud::rect(overlay, {kLeft, top - 8.0f}, {std::max(widest, 120.0f) + kPad * 2.0f, boxHeight}, {0, 0, 0, 0.42f * a});
  hud::rect(overlay, {kLeft, top - 8.0f}, {3.0f, boxHeight}, glm::vec4(kHudAccent, 0.9f * a));
  if (!speaker.empty()) hud::text(overlay, speaker, {kLeft + 12.0f, top}, kScale, glm::vec4(kHudAccent, a));
  for (usize i = 0; i < lines.size(); ++i) {
    hud::text(overlay, lines[i], {kLeft + 12.0f + (i == 0 ? speakerWidth : 0.0f), top + kLineHeight * static_cast<f32>(i)},
              kScale, {0.92f, 0.95f, 1.0f, a});
  }
}

// Erebus Cradle's HUD (Hud::draw), its places and colours. Its text sizes
// (1.5, 1.6, 2.2, 2.4) are rounded to whole numbers: the 5x7 font is drawn
// in whole pixels, and between sizes its letters come out uneven. A
// cutscene owns the frame: bars, caption and the skip prompt, nothing else.
void MissionScene::drawHud(render::OverlayList& overlay, glm::vec2 screen) {
  namespace hud = render::overlay;
  hud::letterbox(overlay, screen, cutscene_.letterbox(1.0f));
  if (cutscene_.active()) {
    if (const engine::Subtitle* line = cutscene_.subtitle()) hud::subtitle(overlay, screen, line->speaker, line->text);
    if (cutscene_.playing()) hud::skipPrompt(overlay, screen, "SPACE OR ESCAPE", cutscene_.skipProgress());
    return;
  }
  const glm::vec2 centre = screen * 0.5f;
  hud::crosshair(overlay, centre, glm::vec4(kHudAccent, 0.9f));
  hud::textCentred(overlay, world_->mission().name, centre.x, 14.0f, 2.0f, glm::vec4(kHudAccent, 0.9f));

  if (const erebus::SiteObjective* objective = world_->objective()) {
    hud::text(overlay, "OBJECTIVE", {28.0f, 106.0f}, 2.0f, {0.58f, 0.64f, 0.72f, 0.8f});
    hud::textShadowed(overlay, objective->text, {28.0f, 126.0f}, 3.0f, glm::vec4(kHudAccent, 0.96f));
    f32 y = 160.0f;
    for (const std::string& line : hud::wrap(objective->hint, 2.0f, screen.x * 0.42f)) {
      hud::textShadowed(overlay, line, {28.0f, y}, 2.0f, {0.72f, 0.78f, 0.86f, 0.85f});
      y += 22.0f;
    }
  } else if (world_->complete()) {
    hud::textCentred(overlay, "MISSION COMPLETE", centre.x, centre.y - 80.0f, 3.0f, glm::vec4(kHudAccent, 0.95f));
  }

  if (const f32 a = world_->pickupNoteAlpha(); a > 0.001f) {
    hud::textCentred(overlay, world_->pickupNote(), centre.x, centre.y + 34.0f, 2.0f, {0.95f, 0.8f, 0.35f, a});
  }
  drawComms(overlay, screen);
  if (!window_.cursorCaptured()) {
    const char* prompt = "CLICK TO LOOK AROUND";
    hud::textCentred(overlay, prompt, centre.x, screen.y - 40.0f, 2.0f, {0.72f, 0.78f, 0.86f, 0.8f});
  }
}

// One line for the log at exit (mission_smoke keeps it in mission_smoke.log).
void MissionScene::logSummary() {
  const usize objectives = world_->site().objectives.size();
  log::info(Category::Game,
            "mission scene: {} ran {:.1f} s over {} frames; objective {}/{}{}, {} trigger(s), {} pickup(s), "
            "{} chime(s), {} radio line(s), {} cutscene(s) ({} skipped)",
            world_->mission().id, world_->missionSeconds(), frames_, std::min(world_->objectiveIndex(), objectives),
            objectives, world_->complete() ? " (complete)" : "", triggersFired_, pickupsTaken_, chimes_, commsLines_,
            cutscenesPlayed_, cutscenesSkipped_);
}

}  // namespace playground::app
