// =============================================================================
//  MissionScene.cpp — an Erebus Cradle mission, played (MissionScene.h).
// =============================================================================

#include "MissionScene.h"
#include "ErebusAudio.h"

#include "playground/audio/Synth.h"
#include "playground/core/Log.h"
#include "playground/engine/Camera.h"
#include "playground/game/erebus/Cutscenes.h"
#include "playground/game/erebus/SiteRender.h"
#include "playground/render/Overlay.h"
#include "playground/render/Primitives.h"

#include <algorithm>
#include <cctype>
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
  viewModel_.destroy(renderer_);
  if (terrain_.valid()) renderer_.destroyMesh(terrain_);
  if (audio_ != nullptr) audio_->stopLoops();
}

Status MissionScene::build(JobSystem& jobs, const MissionSceneDesc& desc) {
  content_ = desc.content;
  if (!content_) {
    auto loaded = erebus::ContentLibrary::load(desc.contentRoot);
    if (!loaded) return tl::unexpected(std::move(loaded.error()));
    for (const erebus::ContentWarning& w : loaded->warnings()) {
      log::warn(Category::Game, "{}:{}: {}", w.file, w.line, w.message);
    }
    content_ = std::make_shared<const erebus::ContentLibrary>(std::move(*loaded));
  }
  if (desc.coop != nullptr) {
    // Co-op: the client's replica, already built from what the server said.
    if (desc.coop->world() == nullptr) return fail(Errc::InvalidState, "the co-op client has no place yet");
    coop_ = desc.coop;
    world_ = coop_->world();
    local_ = coop_->slot();
  } else {
    const erebus::MissionDef* def = desc.missionDef ? &*desc.missionDef : content_->mission(desc.missionId);
    if (def == nullptr) {
      return fail(Errc::InvalidArgument, "no mission \"{}\" in {}", desc.missionId, desc.contentRoot.string());
    }
    auto world = erebus::MissionWorld::create(*def, *content_, &jobs, std::span(&desc.loadout, 1));
    if (!world) return tl::unexpected(std::move(world.error()));
    ownWorld_ = std::move(*world);
    world_ = ownWorld_.get();
  }
  const erebus::MissionDef* mission = &world_->mission();
  controls_ = erebus::erebusControls();
  controls_.bindButton("Use", platform::Key::E);

  // The sky: the mission's two colours, its sun low in the west (or where
  // the site says: a station has its own).
  const erebus::Site& site = world_->site();
  sunDirection_ = glm::length(site.sunDirection) > 0.5f ? site.sunDirection : kSunDirection;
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
  if (Status s = viewModel_.create(renderer_); !s) return s;
  // An arena's floor is ground, not a slab: Erebus Cradle's terrain plane,
  // half a metre a square (Level::build).
  for (const erebus::Part& part : site.parts) {
    if (!part.terrain) continue;
    const f32 size = part.max.x - part.min.x;
    auto plane = renderer_.createMesh(render::terrainPlane(size, static_cast<u32>(std::max(8.0f, size * 0.5f)), 0.06f),
                                      "erebus terrain");
    if (!plane) return tl::unexpected(std::move(plane.error()));
    terrain_ = *plane;
    break;
  }
  erebus::appendSiteMeshes(site, unitBox_, siteMeshes_, terrain_);
  lamps_ = erebus::sitePointLights(world_->site(), kMaxLamps);

  motes_ = particles_.addEmitter(engine::particles::dustMotes(300, 12.0f));
  makeSounds();

  yawDegrees_ = glm::degrees(world_->operative(local_).yaw);
  if (coop_ == nullptr) world_->start();  // a replica's start is the server's
  if (desc.captureMouse) window_.setCursorCaptured(true);
  log::info(Category::Game, "mission \"{}\" ({}): site \"{}\", {} parts drawn, {} lamps, {} objectives",
            mission->id, mission->name, mission->layout, siteMeshes_.size(), lamps_.size(),
            world_->site().objectives.size());
  return {};
}

// Erebus Cradle's own sounds (game/erebus/Sounds.h), made once for the app.
void MissionScene::makeSounds() { audio_ = ErebusAudio::get(sound_); }

void MissionScene::sfx(erebus::Sfx s, f32 volume, f32 pitch) {
  if (audio_ != nullptr) audio_->play(s, volume, pitch);
}

void MissionScene::sfxAt(erebus::Sfx s, glm::vec3 at, f32 volume, f32 pitch) {
  if (audio_ != nullptr) audio_->playAt(s, at, volume, pitch);
}

// The body's own sounds (Game.cpp's footsteps: one a stride), the place's
// hum, and the heart when you are nearly gone.
void MissionScene::updateSounds(f32 dt) {
  if (audio_ == nullptr) return;
  const erebus::Operative& me = world_->operative(local_);
  const erebus::PlayerMotor::State& m = me.motor.state();
  const f32 speed = glm::length(glm::vec2(m.velocity.x, m.velocity.z));
  if (m.grounded && !m.sliding && speed > 1.5f && me.up()) {
    if ((stepClock_ -= dt * speed) <= 0.0f) {
      sfx(erebus::Sfx::Footstep, 0.7f, 0.9f + 0.2f * static_cast<f32>(tick_ % 3) / 2.0f);
      stepClock_ = 2.2f;  // metres a stride
    }
  }
  if (!m.grounded && wasGrounded_ && m.velocity.y > 2.0f) sfx(erebus::Sfx::Jump);
  if (m.grounded && !wasGrounded_) sfx(erebus::Sfx::Land, 0.8f);
  if (m.sliding && !wasSliding_) sfx(erebus::Sfx::Slide);
  wasGrounded_ = m.grounded;
  wasSliding_ = m.sliding;

  const bool station = world_->site().station;
  audio_->setLoop(erebus::Loop::StationHum, station ? 0.35f : 0.0f);
  audio_->setLoop(erebus::Loop::MissionAmbience, station ? 0.0f : 0.3f);
  const f32 low = me.maxHp > 0.0f ? me.hp / me.maxHp : 1.0f;
  audio_->setLoop(erebus::Loop::Heartbeat, me.up() && low < 0.3f ? (1.0f - low / 0.3f) * 0.7f + 0.2f : 0.0f);
  const glm::vec3 eye = me.feet + glm::vec3(0.0f, m.eyeHeight, 0.0f);
  audio_->setListener(eye, lookDirection());
}

// What a Cyber sounds like when it goes for you, and when it goes down.
erebus::Sfx MissionScene::attackSound(glm::vec3 at) const {
  const erebus::Hostile* nearest = nullptr;
  f32 best = 1e9f;
  for (const erebus::Hostile& h : world_->hostiles()) {
    if (const f32 d = glm::length(h.pos - at); d < best && h.type != nullptr) {
      best = d;
      nearest = &h;
    }
  }
  const std::string id = nearest != nullptr ? nearest->type->id : std::string();
  using erebus::Sfx;
  if (id == "drone") return Sfx::DroneShot;
  if (id == "warden") return Sfx::WardenShot;
  if (id == "marauder") return Sfx::MarauderShot;
  if (id == "scarab") return Sfx::ScarabSkitter;
  if (id == "colossus") return Sfx::ColossusSlam;
  if (id == "conductor") return Sfx::ConductorChord;
  return Sfx::ThrallShriek;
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
        sfx(erebus::Sfx::ObjectiveDone);
        break;
      case Kind::WeaponPickedUp:
        ++pickupsTaken_;
        if (event.player == local_) sfx(erebus::Sfx::PickupWeapon);
        break;
      case Kind::CommsLine:
        ++commsLines_;
        sfx(erebus::Sfx::Comms);
        break;
      case Kind::MissionComplete:
        log::info(Category::Game, "mission complete");
        sfx(erebus::Sfx::MissionComplete);
        break;
      case Kind::MissionFailed:
        log::info(Category::Game, "mission failed");
        sfx(erebus::Sfx::MissionFailed);
        break;
      case Kind::SupplyTaken:
        if (event.player == local_) {
          sfx(event.text.find("INTEGRITY") != std::string::npos ? erebus::Sfx::PickupHealth : erebus::Sfx::PickupAmmo);
        }
        break;
      case Kind::Shot:
        ++shotsFired_;
        if (event.player == local_) {
          muzzle_ = 1.0f;
          if (const erebus::WeaponDef* w = content_->weapon(event.weaponId)) {
            recoil_ = std::min(1.0f, recoil_ + 0.35f + w->damage * static_cast<f32>(w->pellets) * 0.0016f);
          }
        }
        if (const erebus::WeaponDef* w = content_->weapon(event.weaponId)) {
          if (event.player == local_) sfx(erebus::fireSound(w->shape), 0.8f);
          else sfxAt(erebus::fireSound(w->shape), event.at, 0.7f);
        }
        break;
      case Kind::Impact:
        if (sparks_.size() >= 48) sparks_.erase(sparks_.begin());
        sparks_.push_back({.at = event.at,
                           .tint = event.amount > 0.0f ? glm::vec3(1.0f, 0.36f, 0.30f) : glm::vec3(1.0f, 0.84f, 0.55f),
                           .life = 0.22f});
        break;
      case Kind::HostileHurt:
        if (event.player == local_) sfx(event.text == "head" ? erebus::Sfx::Headshot : erebus::Sfx::Hit);
        break;
      case Kind::HostileKilled:
        ++kills_;
        if (event.player == local_) sfx(erebus::Sfx::Kill);
        if (const erebus::EnemyType* t = content_->enemy(event.text)) {
          const bool mech = t->flying || t->elite || t->structure;
          sfxAt(t->structure ? erebus::Sfx::StructureDown : mech ? erebus::Sfx::DeathMech : erebus::Sfx::DeathOrganic,
                event.at);
        }
        break;
      case Kind::HostileAttack: sfxAt(attackSound(event.at), event.at, 0.8f); break;
      case Kind::PlayerHurt:
        if (event.player == local_) {
          ++hurts_;
          sfx(erebus::Sfx::Hurt, std::min(1.0f, 0.5f + event.amount * 0.03f));
        }
        break;
      case Kind::PlayerDowned:
        if (event.player == local_) {
          ++downs_;
          sfx(erebus::Sfx::Downed);
        }
        break;
      case Kind::AbilityUsed:
        if (event.player == local_) {
          ++abilitiesUsed_;
          switch (world_->operative(local_).ability) {
            case erebus::AbilityKind::Barrier: sfx(erebus::Sfx::AbilityBarrier); break;
            case erebus::AbilityKind::Breach: sfx(erebus::Sfx::AbilityBreach); break;
            case erebus::AbilityKind::Phase: sfx(erebus::Sfx::AbilityPhase); break;
          }
        }
        break;
      case Kind::ShieldBroken:
        if (event.player == local_) sfx(erebus::Sfx::ShieldBreak);
        break;
      case Kind::BossSpawned:
        ++bosses_;
        log::info(Category::Game, "the boss: {}", event.text);
        sfx(erebus::Sfx::BossSpawn);
        break;
      case Kind::LootDropped:
        ++lootDropped_;
        sfxAt(erebus::Sfx::LootDrop, event.at);
        break;
      case Kind::CoreTaken:
        ++coresTaken_;
        sfx(erebus::Sfx::PickupCore);
        break;
      case Kind::TapSang: {
        // A phrase: each tap its own step up a pentatonic scale.
        static constexpr f32 kSteps[] = {1.0f, 1.125f, 1.25f, 1.5f, 1.667f, 2.0f};
        sfxAt(erebus::Sfx::TapNote, event.at, 1.0f, kSteps[static_cast<usize>(std::max(0.0f, event.amount)) % 6]);
        break;
      }
      case Kind::WrongNote: sfx(erebus::Sfx::WrongNote); break;
      case Kind::HoldTick: sfx(erebus::Sfx::HoldTick); break;
      case Kind::PlayerRevived:
        if (event.player == local_) sfx(erebus::Sfx::Revive);
        break;
      case Kind::PlayerOut:
        if (event.player == local_) sfx(erebus::Sfx::Downed);
        break;
      case Kind::Reloading:
        if (event.player == local_) sfx(erebus::Sfx::ReloadOut);
        break;
      case Kind::DryFire:
        if (event.player == local_) sfx(erebus::Sfx::DryFire);
        break;
    }
  }
}

void MissionScene::fixedUpdate(const FixedStep& step, const platform::InputState& input) {
  const auto dt = static_cast<f32>(step.deltaSeconds);
  const u64 tick = tick_++;
  handleEvents(tick);
  updateSounds(dt);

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

  // The scene's player ended or skipped it: the world stops holding still
  // (in co-op: our vote goes to the server, which waits for everyone's).
  const bool doneWatching = !active && world_->cutscenePlaying();
  if (coop_ != nullptr) {
    coop_->step(readCommand(input), doneWatching);
  } else {
    if (doneWatching) world_->skipCutscene();
    world_->step(dt, readCommand(input));
  }
  muzzle_ = std::max(0.0f, muzzle_ - dt * 12.0f);
  {
    // Down the sights while the right button is held (main.cpp: eased at 10/s);
    // the gun lags a turn and settles (Game::update's sway), bobs a stride.
    const erebus::Operative& me = world_->operative(local_);
    const bool aiming = window_.cursorCaptured() && input.down(platform::MouseButton::Right) && !cutscene_.active() &&
                        me.up() && me.weapon() != nullptr;
    aim_ += ((aiming ? 1.0f : 0.0f) - aim_) * std::min(1.0f, dt * 10.0f);
    recoil_ = std::max(0.0f, recoil_ - dt * 4.5f);
    const glm::vec3 v = me.motor.velocity();
    const f32 planar = glm::length(glm::vec2(v.x, v.z));
    if (me.motor.grounded()) bobT_ += dt * planar * 1.5f;
    constexpr f32 kLag = 0.0016f;
    sway_.x += -(yawDegrees_ - lastYaw_) * kLag;
    sway_.y += -(pitchDegrees_ - lastPitch_) * kLag;
    sway_ -= sway_ * std::min(1.0f, dt * 9.0f);
    sway_ = glm::clamp(sway_, glm::vec2(-0.06f), glm::vec2(0.06f));
    lastYaw_ = yawDegrees_;
    lastPitch_ = pitchDegrees_;
  }
  for (Spark& s : sparks_) s.life -= dt;
  std::erase_if(sparks_, [](const Spark& s) { return s.life <= 0.0f; });
  if (world_->failed()) endedFor_ += dt;

  particles_.setPosition(motes_, world_->operative(local_).eye());
  particles_.update(dt);
}

erebus::PlayerCommand MissionScene::readCommand(const platform::InputState& input) {
  erebus::MotorInput move = erebus::readControls(controls_, input);
  if (!move.jump) jumpNeedsRelease_ = false;
  if (jumpNeedsRelease_) move.jump = false;
  // The trigger only with the mouse captured: the click that takes the
  // mouse is not a shot.
  const bool aiming = window_.cursorCaptured() && !cutscene_.active();
  const i8 select = controls_.down(input, erebus::controls::kSidearm)   ? i8{0}
                    : controls_.down(input, erebus::controls::kPrimary) ? i8{1}
                                                                        : i8{-1};
  return {.move = move,
          .yaw = glm::radians(yawDegrees_),
          .pitch = glm::radians(pitchDegrees_),
          .fire = aiming && controls_.down(input, engine::actions::kFire),
          .reload = controls_.down(input, erebus::controls::kReload),
          .select = select,
          .ability = aiming && controls_.down(input, erebus::controls::kAbility)};
}

std::optional<std::string> MissionScene::takeInteraction() { return std::exchange(interaction_, std::nullopt); }

std::vector<std::string> MissionScene::weaponsFound() const {
  std::vector<std::string> found;
  for (const erebus::MissionWorld::Pickup& p : world_->pickups()) {
    if (p.takenBy(local_)) found.push_back(p.weaponId);
  }
  // And what the Cybers dropped (picked up, or swept up at the end).
  for (const std::string& id : world_->operative(local_).found) {
    if (std::find(found.begin(), found.end(), id) == found.end()) found.push_back(id);
  }
  return found;
}

bool MissionScene::finished() const noexcept {
  return (world_->complete() && !world_->cutscenePlaying() && !cutscene_.active()) ||
         (world_->failed() && endedFor_ > 4.0f) || left_;
}

bool MissionScene::canLeave() const noexcept {
  return !world_->site().station && !world_->complete() && !world_->failed() && !cutscene_.active();
}

void MissionScene::update(const FrameTime& time, const platform::InputState& input) {
  qualityNoteT_ = std::max(0.0f, qualityNoteT_ - static_cast<f32>(time.deltaSeconds));
  if (input.pressed(platform::Key::F9)) {
    cycleQuality();
    qualityNoteT_ = 2.0f;
    log::info(Category::Game, "graphics quality: {}", qualityName(quality()));
  }
  // The question is up: Y leaves, N or Escape goes back in. The world does
  // not stop while it is asked.
  if (leaveConfirm_) {
    if (!canLeave()) {
      leaveConfirm_ = false;
    } else if (input.pressed(platform::Key::Y)) {
      leaveConfirm_ = false;
      sfx(erebus::Sfx::UiBack);
      if (coop_ != nullptr) {
        // Online: the server takes us back where we came from (the deck, or
        // the ship); the game banks what we did when the place changes.
        coop_->requestGo({.where = erebus::coop::Go::Where::Station, .id = std::string(erebus::coop::kBack)});
        window_.setCursorCaptured(true);
        return;
      }
      left_ = true;
      log::info(Category::Game, "left the mission \"{}\"", world_->mission().id);
    } else if (input.pressed(platform::Key::N) || input.pressed(platform::Key::Escape)) {
      leaveConfirm_ = false;
      window_.setCursorCaptured(true);
      haveLastMouse_ = false;
      sfx(erebus::Sfx::UiSelect);
    }
    return;
  }
  // Click to take the mouse; Escape asks to leave a mission (anywhere else
  // it gives the mouse back). A cutscene's Escape is a skip.
  if (!window_.cursorCaptured() && input.pressed(platform::MouseButton::Left)) {
    window_.setCursorCaptured(true);
    haveLastMouse_ = false;
  } else if (window_.cursorCaptured() && !cutscene_.active() && input.pressed(platform::Key::Escape)) {
    window_.setCursorCaptured(false);
    if (canLeave()) {
      leaveConfirm_ = true;
      sfx(erebus::Sfx::UiMove);
    }
  }
  if (world_->site().station && controls_.pressed(input, "Use")) {
    if (const erebus::SiteTerminal* t = world_->terminalInReach(local_)) interaction_ = t->id;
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

bool MissionScene::consumesEscape() const { return cutscene_.active() || window_.cursorCaptured() || leaveConfirm_; }

glm::vec3 MissionScene::lookDirection() const noexcept {
  const f32 yaw = glm::radians(yawDegrees_), pitch = glm::radians(pitchDegrees_);
  return glm::normalize(
      glm::vec3(std::cos(yaw) * std::cos(pitch), std::sin(pitch), std::sin(yaw) * std::cos(pitch)));
}

// The eye between the last two steps (no 120 Hz judder), where you look.
engine::CameraPose MissionScene::playerPose(f32 alpha) const {
  const erebus::Operative& me = world_->operative(local_);
  const glm::vec3 feet = glm::mix(me.previousFeet, me.feet, alpha);
  const glm::vec3 eye = feet + glm::vec3(0.0f, me.motor.eyeHeight(), 0.0f);
  return {.position = eye, .rotation = engine::lookRotation(eye, eye + lookDirection()), .fovDegrees = fieldOfView()};
}

// main.cpp: iron sights narrow the view to 42 degrees; a scope by its zoom.
f32 MissionScene::fieldOfView() const noexcept {
  const erebus::Weapon* w = world_->operative(local_).weapon();
  const f32 zoom = w != nullptr && w->def != nullptr ? w->def->zoom : 0.0f;
  const f32 ads = zoom > 1.0f ? kFovDegrees / zoom : 42.0f;
  return kFovDegrees + (ads - kFovDegrees) * aim_;
}

bool MissionScene::scoped() const noexcept {
  const erebus::Weapon* w = world_->operative(local_).weapon();
  return aim_ > 0.85f && w != nullptr && w->def != nullptr && w->def->zoom > 1.0f;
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
                              .farPlane = world_->site().openWorld ? 900.0f : 600.0f};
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
  const Quality q = quality();
  frame.bloom = {.enabled = q != Quality::Low, .threshold = 1.2f, .knee = 0.6f, .strength = 0.15f};
  frame.simpleSurfaces = q == Quality::Low;  // no per-pixel bumps: the slowest GPUs spend most of a frame on them
  frame.renderScale = q == Quality::Low ? kLowRenderScale : 1.0f;
  frame.shadows = {.enabled = q != Quality::Low, .cascades = q == Quality::High ? 3u : 2u,
                   .maxDistance = q == Quality::High ? 60.0f : 35.0f};
  // The cutscenes get a soft background; in play everything stays sharp.
  frame.depthOfField = {.enabled = cutscene_.active(), .focusDistance = 6.0f, .focusRange = 14.0f};
  const usize lampCap = q == Quality::Low ? 8 : q == Quality::Medium ? 24 : lamps_.size();
  frame.pointLights.insert(frame.pointLights.end(), lamps_.begin(),
                           lamps_.begin() + static_cast<std::ptrdiff_t>(std::min(lampCap, lamps_.size())));
  if (q != Quality::Low) particles_.extract(frame.particles);

  frame.meshes.insert(frame.meshes.end(), siteMeshes_.begin(), siteMeshes_.end());

  // The gun in your hands (not in a cutscene, not on the ground, not
  // through a scope, which is all you see then).
  if (const erebus::Operative& me = world_->operative(local_);
      !cutscene_.active() && me.up() && !scoped() && me.weapon() != nullptr && me.weapon()->def != nullptr) {
    const erebus::Weapon& gun = *me.weapon();
    ViewModelPose vm;
    vm.eye = pose.position;
    vm.forward = pose.forward();
    vm.right = glm::normalize(glm::cross(vm.forward, glm::vec3(0.0f, 1.0f, 0.0f)));
    vm.up = glm::cross(vm.right, vm.forward);
    vm.aim = aim_;
    vm.bob = bobT_;
    const glm::vec3 v = me.motor.velocity();
    vm.bobAmount = glm::length(glm::vec2(v.x, v.z)) / 6.0f;
    vm.sway = sway_;
    vm.recoil = recoil_;
    vm.reload = gun.reloading && gun.reloadTime > 0.0f ? 1.0f - std::clamp(gun.reloadT / gun.reloadTime, 0.0f, 1.0f) : -1.0f;
    vm.muzzleFlash = muzzle_;
    vm.primed = gun.primed;
    appendViewModel(frame.meshes, viewModel_, *gun.def, vm);
  }
  render::Material glow{.type = render::MaterialType::Emissive, .baseColourFactor = glm::vec4(kPickupTint, 1.0f)};
  glow.emissiveFactor = kPickupTint * kPickupGlow;
  for (const erebus::MissionWorld::Pickup& p : world_->pickups()) {
    if (p.takenBy(local_)) continue;
    const glm::vec3 at = p.drop.position + glm::vec3(0.0f, std::sin(p.bob) * 0.12f, 0.0f);
    glm::mat4 transform = glm::translate(glm::mat4(1.0f), at);
    transform = glm::rotate(transform, p.bob * 0.8f, glm::normalize(glm::vec3(0.2f, 1.0f, 0.1f)));
    transform = glm::scale(transform, kPickupSize);
    frame.meshes.push_back({.mesh = unitBox_, .material = glow, .transform = transform, .castsShadow = false});
  }
  extractCombat(frame, blend);
}

// The Cybers (a body in their colour, a head that glows in their glow),
// the other players, resupply, rounds in flight and where rounds struck.
void MissionScene::extractCombat(render::FrameData& frame, f32 /*alpha*/) const {
  auto box = [&](glm::vec3 centre, glm::vec3 size, f32 yaw, const render::Material& material, bool shadow) {
    glm::mat4 t = glm::translate(glm::mat4(1.0f), centre);
    t = glm::rotate(t, yaw, glm::vec3(0.0f, 1.0f, 0.0f));
    t = glm::scale(t, size);
    frame.meshes.push_back({.mesh = unitBox_, .material = material, .transform = t, .castsShadow = shadow});
  };
  auto emissive = [](glm::vec3 tint, f32 strength) {
    render::Material m{.type = render::MaterialType::Emissive, .baseColourFactor = glm::vec4(tint, 1.0f)};
    m.emissiveFactor = tint * strength;
    return m;
  };
  for (const erebus::Hostile& h : world_->hostiles()) {
    if (!h.alive() || h.type == nullptr) continue;
    const erebus::EnemyType& t = *h.type;
    // Dying: it sinks into the floor over its 1.4 s.
    const f32 sink = h.state == erebus::HostileState::Dying ? h.deathT / erebus::Hostile::kDyingSeconds : 0.0f;
    const f32 hover = t.flying ? 0.35f + std::sin(h.bob) * 0.08f : std::abs(std::sin(h.bob)) * 0.04f;
    const f32 height = t.height * h.bossScale * (1.0f - sink * 0.85f);
    const glm::vec3 base = h.pos + glm::vec3(0.0f, hover, 0.0f);
    render::Material body{.baseColourFactor = glm::vec4(glm::mix(t.colour, glm::vec3(1.0f), h.hitFlash * 0.6f), 1.0f)};
    body.metallicFactor = 0.5f;
    body.roughnessFactor = 0.55f;
    const f32 width = t.radius * 1.7f * h.bossScale;
    box(base + glm::vec3(0.0f, height * 0.42f, 0.0f), {width, height * 0.84f, width * 0.7f}, h.yaw, body, true);
    // A tap singing its note burns bright for the moment it sings.
    const f32 glow = h.singT > 0.0f ? 12.0f
                     : h.asleep()   ? 0.4f
                                    : (h.state == erebus::HostileState::Dying ? 0.6f : 3.0f);
    box(base + glm::vec3(0.0f, height * 0.92f, 0.0f), glm::vec3(width * 0.55f), h.yaw, emissive(t.glow, glow), false);
  }
  for (usize i = 0; i < world_->operatives().size(); ++i) {
    if (i == local_) continue;
    const erebus::Operative& op = world_->operative(i);
    if (op.out) continue;
    const f32 standing = op.downed() ? 0.35f : 1.0f;
    render::Material suit{.baseColourFactor = glm::vec4(0.30f, 0.36f, 0.44f, 1.0f)};
    box(op.feet + glm::vec3(0.0f, 0.85f * standing, 0.0f), {0.62f, 1.7f * standing, 0.42f}, -op.yaw, suit, true);
    box(op.feet + glm::vec3(0.0f, 1.62f * standing, 0.0f), {0.5f, 0.12f, 0.46f}, -op.yaw, emissive(kHudAccent, 2.0f),
        false);
  }
  // The station's crew: a figure behind each counter, their colour at the collar.
  for (const erebus::SiteTerminal& t : world_->site().terminals) {
    if (!t.crew) continue;
    render::Material suit{.baseColourFactor = glm::vec4(0.26f, 0.28f, 0.31f, 1.0f)};
    const f32 yaw = glm::radians(t.facingDegrees);
    box(t.position + glm::vec3(0.0f, 0.88f, 0.0f), {0.6f, 1.76f, 0.38f}, yaw, suit, true);
    box(t.position + glm::vec3(0.0f, 1.5f, 0.0f), {0.64f, 0.08f, 0.42f}, yaw, emissive(t.colour, 1.6f), false);
  }
  for (const erebus::MissionWorld::Core& c : world_->cores()) {
    if (c.taken) continue;
    const f32 spin = static_cast<f32>(world_->missionSeconds()) * 1.6f;
    box(c.pos + glm::vec3(0.0f, std::sin(spin) * 0.08f, 0.0f), glm::vec3(0.34f, 0.5f, 0.34f), spin,
        emissive({0.45f, 0.95f, 1.0f}, 3.0f), false);
  }
  for (const erebus::MissionWorld::Loot& l : world_->loot()) {
    if (((l.takenMask >> local_) & 1u) != 0) continue;
    box(l.pos + glm::vec3(0.0f, std::sin(l.bob) * 0.12f, 0.0f), kPickupSize, l.bob * 0.8f,
        emissive({1.0f, 0.78f, 0.32f}, kPickupGlow), false);
  }
  // The objective's ground marker (a ring to hold, a box to reach) while it is the one.
  for (const erebus::SiteMarker& m : world_->site().markers) {
    if (!world_->markerLive(m)) continue;
    const glm::vec3 centre = (m.min + m.max) * 0.5f;
    box(centre, m.max - m.min, 0.0f, emissive(m.colour, 1.4f), false);
  }
  for (const erebus::MissionWorld::Supply& s : world_->supplies()) {
    const glm::vec3 tint = s.health ? glm::vec3(0.35f, 1.0f, 0.55f) : glm::vec3(1.0f, 0.78f, 0.32f);
    box(s.pos + glm::vec3(0.0f, std::sin(s.bob) * 0.1f, 0.0f), glm::vec3(0.32f), s.bob, emissive(tint, 2.0f), false);
  }
  for (const erebus::Projectile& p : world_->projectiles()) {
    box(p.pos, glm::vec3(0.14f), 0.0f, emissive({1.0f, 0.6f, 0.25f}, 6.0f), false);
  }
  for (const Spark& s : sparks_) {
    box(s.at, glm::vec3(0.07f + s.life * 0.3f), s.life * 20.0f, emissive(s.tint, 8.0f), false);
    if (frame.pointLights.size() < 200) {
      frame.pointLights.push_back({.position = s.at, .colour = s.tint, .intensity = s.life * 30.0f, .range = 3.0f});
    }
  }
  if (muzzle_ > 0.0f) {
    const glm::vec3 at = world_->operative(local_).eye() + lookDirection() * 0.8f;
    frame.pointLights.push_back({.position = at, .colour = {1.0f, 0.8f, 0.5f}, .intensity = muzzle_ * 20.0f, .range = 5.0f});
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
  if (coop_ != nullptr && world_->cutscenePlaying()) {
    // Ours is over; the server holds everyone still until the squad is done too.
    hud::textCentred(overlay, "WAITING FOR THE SQUAD TO FINISH THE SCENE", screen.x * 0.5f, screen.y * 0.5f, 2.0f,
                     glm::vec4(kHudAccent, 0.9f));
  }
  const glm::vec2 centre = screen * 0.5f;
  if (scoped()) {
    // Through the scope: black round a round-ish window, fine cross-hairs
    // across it, a red dot in the middle.
    const f32 r = screen.y * 0.46f;
    const glm::vec4 black{0.0f, 0.0f, 0.0f, 1.0f};
    hud::rect(overlay, {0.0f, 0.0f}, {centre.x - r, screen.y}, black);
    hud::rect(overlay, {centre.x + r, 0.0f}, {screen.x - centre.x - r, screen.y}, black);
    constexpr int kSteps = 24;  // the window's corners, cut in steps
    for (int i = 0; i < kSteps; ++i) {
      const f32 y0 = static_cast<f32>(i) / kSteps * r;
      const f32 dy = r - y0;
      const f32 half = std::sqrt(std::max(0.0f, r * r - dy * dy));
      const f32 h = r / kSteps + 1.0f;
      hud::rect(overlay, {centre.x - r, centre.y - r + y0}, {r - half, h}, black);
      hud::rect(overlay, {centre.x + half, centre.y - r + y0}, {r - half, h}, black);
      hud::rect(overlay, {centre.x - r, centre.y + r - y0 - h}, {r - half, h}, black);
      hud::rect(overlay, {centre.x + half, centre.y + r - y0 - h}, {r - half, h}, black);
    }
    const glm::vec4 line{0.0f, 0.0f, 0.0f, 0.85f};
    hud::rect(overlay, {centre.x - r, centre.y - 1.0f}, {r * 2.0f, 2.0f}, line);
    hud::rect(overlay, {centre.x - 1.0f, centre.y - r}, {2.0f, r * 2.0f}, line);
    hud::rect(overlay, centre - glm::vec2(2.0f), glm::vec2(4.0f), {1.0f, 0.2f, 0.15f, 1.0f});
  }
  drawSquad(overlay, screen);
  drawRadar(overlay, screen);
  if (qualityNoteT_ > 0.0f) {
    hud::textCentred(overlay, std::format("GRAPHICS QUALITY  {}  (F9)", qualityName(quality())), centre.x,
                     screen.y * 0.3f, 2.0f, glm::vec4(kHudAccent, std::min(1.0f, qualityNoteT_)));
  }
  if (leaveConfirm_) drawLeaveConfirm(overlay, screen);
  if (!scoped()) {
    hud::crosshair(overlay, centre, glm::vec4(kHudAccent, 0.9f), world_->operative(local_).hitMarker > 0.0f);
  }
  const std::string& heading = world_->site().station ? world_->site().title : world_->mission().name;
  hud::textCentred(overlay, heading, centre.x, 14.0f, 2.0f, glm::vec4(kHudAccent, 0.9f));

  if (world_->site().station) {
    const erebus::Site& site = world_->site();
    hud::textCentred(overlay, site.subtitle, centre.x, 40.0f, 2.0f, {0.72f, 0.78f, 0.86f, 0.8f});
    if (const erebus::SiteTerminal* t = world_->terminalInReach(local_)) {
      const std::string prompt = std::format("E  {}", t->name);
      hud::textCentred(overlay, prompt, centre.x, centre.y + 50.0f, 3.0f, glm::vec4(t->colour, 0.95f));
      std::string line = t->line;
      std::transform(line.begin(), line.end(), line.begin(), [](unsigned char c) { return static_cast<char>(std::toupper(c)); });
      hud::textCentred(overlay, line, centre.x, centre.y + 84.0f, 2.0f, {0.72f, 0.78f, 0.86f, 0.85f});
    }
    if (!window_.cursorCaptured()) {
      hud::textCentred(overlay, "CLICK TO LOOK AROUND", centre.x, screen.y - 40.0f, 2.0f, {0.72f, 0.78f, 0.86f, 0.8f});
    }
    return;
  }
  drawObjective(overlay, screen);
  if (world_->complete()) {
    hud::textCentred(overlay, "MISSION COMPLETE", centre.x, centre.y - 80.0f, 3.0f, glm::vec4(kHudAccent, 0.95f));
  }
  drawWaypoint(overlay, screen);
  drawBossBar(overlay, screen);

  if (const f32 a = world_->pickupNoteAlpha(local_); a > 0.001f) {
    hud::textCentred(overlay, world_->operative(local_).note, centre.x, centre.y + 34.0f, 2.0f, {0.95f, 0.8f, 0.35f, a});
  }
  drawComms(overlay, screen);
  drawCombatHud(overlay, screen);
  if (!window_.cursorCaptured()) {
    const char* prompt = "CLICK TO LOOK AROUND";
    hud::textCentred(overlay, prompt, centre.x, screen.y - 40.0f, 2.0f, {0.72f, 0.78f, 0.86f, 0.8f});
  }
}

// Top-left: what to do, and its live line (a count, a clock, a percentage).
void MissionScene::drawObjective(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const std::string text = world_->objectiveText();
  if (text.empty()) return;
  hud::text(overlay, "OBJECTIVE", {28.0f, 106.0f}, 2.0f, {0.58f, 0.64f, 0.72f, 0.8f});
  hud::textShadowed(overlay, text, {28.0f, 126.0f}, 3.0f, glm::vec4(kHudAccent, 0.96f));
  f32 y = 160.0f;
  for (const std::string& line : hud::wrap(world_->objectiveHint(), 2.0f, screen.x * 0.42f)) {
    hud::textShadowed(overlay, line, {28.0f, y}, 2.0f, {0.72f, 0.78f, 0.86f, 0.85f});
    y += 22.0f;
  }
}

glm::mat4 MissionScene::viewProjection(glm::vec2 screen) const {
  const engine::CameraPose pose = playerPose(1.0f);
  const engine::Camera camera{.projection = engine::Projection::Perspective,
                              .position = pose.position,
                              .target = pose.position + pose.forward(),
                              .up = {0.0f, 1.0f, 0.0f},
                              .fovY = glm::radians(pose.fovDegrees),
                              .nearPlane = 0.05f,
                              .farPlane = world_->site().openWorld ? 900.0f : 600.0f};
  return camera.viewProjection(screen);
}

// The arrow (Hud::draw's waypoint): a marker over the place on screen, its
// label and distance; off screen or behind you, pinned to the edge on the
// side you should turn to.
void MissionScene::drawWaypoint(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const std::optional<erebus::Waypoint> wp = world_->waypoint(local_);
  if (!wp) return;
  const glm::vec3 eye = world_->operative(local_).eye();
  const glm::vec3 at = wp->place ? wp->at + glm::vec3(0.0f, 1.2f, 0.0f) : wp->at + glm::vec3(0.0f, 0.6f, 0.0f);
  const glm::vec4 clip = viewProjection(screen) * glm::vec4(at, 1.0f);
  glm::vec2 p;
  bool onScreen = false;
  if (clip.w > 0.05f) {
    const glm::vec2 ndc = glm::vec2(clip) / clip.w;
    p = {(ndc.x * 0.5f + 0.5f) * screen.x, (ndc.y * 0.5f + 0.5f) * screen.y};
    onScreen = std::abs(ndc.x) < 0.92f && std::abs(ndc.y) < 0.9f;
  }
  if (!onScreen) {
    // Which way to turn: the target's side of where you face.
    const glm::vec3 look = lookDirection();
    const glm::vec3 to = at - eye;
    const f32 side = look.x * to.z - look.z * to.x;  // > 0: to the right (yaw grows clockwise from above)
    p = {side > 0.0f ? screen.x - 40.0f : 40.0f, screen.y * 0.5f};
  }
  const glm::vec4 colour = wp->place ? glm::vec4(kHudAccent, 0.95f) : glm::vec4(1.0f, 0.55f, 0.4f, 0.95f);
  hud::rect(overlay, p - glm::vec2(6.0f), glm::vec2(12.0f), colour);
  const f32 metres = glm::length(wp->at - eye);
  hud::textCentred(overlay, std::format("{} {}M", wp->label, static_cast<i32>(std::lround(metres))), p.x, p.y + 12.0f,
                   2.0f, colour);
}

// The boss's name and health across the top (Hud::draw's boss bar).
void MissionScene::drawBossBar(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const erebus::Hostile* boss = world_->boss();
  if (boss == nullptr || !boss->blocksShots() || boss->type == nullptr) return;
  const f32 width = std::min(560.0f, screen.x * 0.6f), left = (screen.x - width) * 0.5f, top = 64.0f;
  const f32 frac = std::clamp(boss->hp / std::max(1.0f, boss->maxHp), 0.0f, 1.0f);
  hud::rect(overlay, {left, top}, {width, 12.0f}, {0.0f, 0.0f, 0.0f, 0.5f});
  hud::rect(overlay, {left + 2.0f, top + 2.0f}, {(width - 4.0f) * frac, 8.0f}, {1.0f, 0.35f, 0.28f, 0.95f});
  std::string name = boss->type->name;
  std::transform(name.begin(), name.end(), name.begin(), [](unsigned char c) { return static_cast<char>(std::toupper(c)); });
  hud::textCentred(overlay, name, screen.x * 0.5f, top - 22.0f, 2.0f, {1.0f, 0.55f, 0.45f, 0.95f});
}

// Health and harness bottom-left, the gun bottom-right, a red edge when hit,
// and what being down or out means (Hud::draw).
void MissionScene::drawCombatHud(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const erebus::Operative& me = world_->operative(local_);
  const glm::vec2 centre = screen * 0.5f;
  if (me.hurtFlash > 0.0f) {
    const glm::vec4 red{0.75f, 0.05f, 0.04f, 0.35f * me.hurtFlash};
    const f32 edge = 28.0f;
    hud::rect(overlay, {0.0f, 0.0f}, {screen.x, edge}, red);
    hud::rect(overlay, {0.0f, screen.y - edge}, {screen.x, edge}, red);
    hud::rect(overlay, {0.0f, edge}, {edge, screen.y - edge * 2.0f}, red);
    hud::rect(overlay, {screen.x - edge, edge}, {edge, screen.y - edge * 2.0f}, red);
  }
  // Health: a bar, the number, and a pip per harness charge left.
  const f32 left = 24.0f, bottom = screen.y - 64.0f, width = 260.0f;
  const f32 frac = me.maxHp > 0.0f ? std::clamp(me.hp / me.maxHp, 0.0f, 1.0f) : 0.0f;
  const glm::vec4 barColour = frac < 0.3f ? glm::vec4(1.0f, 0.35f, 0.3f, 0.95f) : glm::vec4(kHudAccent, 0.9f);
  hud::rect(overlay, {left, bottom}, {width, 14.0f}, {0.0f, 0.0f, 0.0f, 0.45f});
  hud::rect(overlay, {left + 2.0f, bottom + 2.0f}, {(width - 4.0f) * frac, 10.0f}, barColour);
  hud::text(overlay, std::format("INTEGRITY {}", static_cast<i32>(std::ceil(me.hp))), {left, bottom - 24.0f}, 2.0f,
            {0.72f, 0.78f, 0.86f, 0.9f});
  if (me.overshield > 0.0f && me.overshieldMax > 0.0f) {
    const f32 shield = std::clamp(me.overshield / me.overshieldMax, 0.0f, 1.0f);
    hud::rect(overlay, {left + 2.0f, bottom - 4.0f}, {(width - 4.0f) * shield, 4.0f}, {0.55f, 0.85f, 1.0f, 0.95f});
  }
  // The field ability: its name, and READY or the seconds until it is.
  if (!world_->site().station) {
    const std::string ability = me.abilityCool > 0.0f
                                    ? std::format("{}  {}", me.abilityName, static_cast<i32>(std::ceil(me.abilityCool)))
                                    : std::format("Q  {}  READY", me.abilityName);
    hud::text(overlay, ability, {left, bottom - 48.0f}, 2.0f,
              me.abilityCool > 0.0f ? glm::vec4(0.5f, 0.55f, 0.62f, 0.8f) : glm::vec4(kHudAccent, 0.95f));
  }
  for (i32 i = 0; i < me.harnessMax; ++i) {
    const bool full = i < me.harnessLeft;
    hud::rect(overlay, {left + static_cast<f32>(i) * 18.0f, bottom + 22.0f}, {12.0f, 12.0f},
              full ? glm::vec4(kHudAccent, 0.9f) : glm::vec4(0.3f, 0.32f, 0.36f, 0.6f));
  }
  // The gun.
  if (const erebus::Weapon* w = me.weapon(); w != nullptr && w->def != nullptr) {
    const std::string rounds = std::format("{} / {}", w->ammoInMag, w->reserveAmmo);
    const f32 right = screen.x - 24.0f;
    hud::text(overlay, rounds, {right - hud::textWidth(rounds, 3.0f), bottom - 16.0f}, 3.0f,
              w->ammoInMag == 0 ? glm::vec4(1.0f, 0.4f, 0.35f, 0.95f) : glm::vec4(kHudAccent, 0.95f));
    std::string name = w->def->name;
    std::transform(name.begin(), name.end(), name.begin(), [](unsigned char c) { return static_cast<char>(std::toupper(c)); });
    hud::text(overlay, name, {right - hud::textWidth(name, 2.0f), bottom + 18.0f}, 2.0f, {0.72f, 0.78f, 0.86f, 0.9f});
    if (w->reloading) hud::textCentred(overlay, "RELOADING", centre.x, centre.y + 60.0f, 2.0f, {0.95f, 0.8f, 0.35f, 0.9f});
    else if (w->ammoInMag == 0 && w->reserveAmmo == 0) {
      hud::textCentred(overlay, "OUT OF AMMO", centre.x, centre.y + 60.0f, 2.0f, {1.0f, 0.4f, 0.35f, 0.9f});
    }
  }
  if (world_->failed()) {
    hud::textCentred(overlay, "MISSION FAILED", centre.x, centre.y - 80.0f, 3.0f, {1.0f, 0.4f, 0.35f, 0.95f});
  } else if (me.out) {
    hud::textCentred(overlay, "OUT - YOUR SQUAD FIGHTS ON", centre.x, centre.y - 80.0f, 3.0f, {1.0f, 0.4f, 0.35f, 0.95f});
  } else if (me.downed()) {
    hud::textCentred(overlay, "DOWN - THE HARNESS IS GETTING YOU UP", centre.x, centre.y - 80.0f, 2.0f,
                     {1.0f, 0.6f, 0.4f, 0.95f});
  }
}

// Co-op: the rest of the squad, top right: name, and health or DOWN / OUT.
// Top right: what is about, within 50 m, the way you face up the screen.
// Cybers red (dim while asleep), the squad green, where to go gold.
void MissionScene::drawRadar(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  if (world_->site().station || cutscene_.active() || scoped()) return;
  constexpr f32 kRange = 50.0f;
  const f32 size = std::clamp(screen.y * 0.18f, 110.0f, 180.0f);
  const glm::vec2 corner{screen.x - size - 18.0f, 40.0f};
  const glm::vec2 mid = corner + glm::vec2(size * 0.5f);
  hud::rect(overlay, corner, glm::vec2(size), {0.02f, 0.04f, 0.06f, 0.55f});
  hud::rect(overlay, corner, {size, 2.0f}, glm::vec4(kHudAccent, 0.6f));
  hud::rect(overlay, {mid.x - 0.5f, corner.y}, {1.0f, size}, glm::vec4(kHudAccent, 0.12f));
  hud::rect(overlay, {corner.x, mid.y - 0.5f}, {size, 1.0f}, glm::vec4(kHudAccent, 0.12f));
  const erebus::Operative& me = world_->operative(local_);
  const f32 yaw = glm::radians(yawDegrees_);
  const glm::vec2 fwd{std::cos(yaw), std::sin(yaw)}, right{-std::sin(yaw), std::cos(yaw)};
  const f32 scale = size * 0.5f / kRange;
  auto place = [&](glm::vec3 at, bool clampToEdge, glm::vec2& out) {
    const glm::vec2 d{at.x - me.feet.x, at.z - me.feet.z};
    glm::vec2 p{glm::dot(d, right), -glm::dot(d, fwd)};
    const f32 len = glm::length(p);
    if (len > kRange) {
      if (!clampToEdge) return false;
      p *= kRange / len;
    }
    out = mid + p * scale;
    return true;
  };
  glm::vec2 p;
  for (const erebus::Hostile& h : world_->hostiles()) {
    if (!h.blocksShots() || h.type == nullptr || h.type->structure) continue;
    if (!place(h.pos, false, p)) continue;
    const f32 s = h.isBoss ? 7.0f : 4.0f;
    hud::rect(overlay, p - glm::vec2(s * 0.5f), glm::vec2(s), h.asleep() ? glm::vec4(0.7f, 0.3f, 0.3f, 0.5f)
                                                                         : glm::vec4(1.0f, 0.3f, 0.25f, 0.95f));
  }
  for (usize i = 0; i < world_->operatives().size(); ++i) {
    if (i == local_ || world_->operative(i).out) continue;
    if (place(world_->operative(i).feet, true, p)) hud::rect(overlay, p - glm::vec2(2.5f), glm::vec2(5.0f), {0.49f, 1.0f, 0.61f, 0.95f});
  }
  if (const std::optional<erebus::Waypoint> w = world_->waypoint(local_); w && w->place) {
    if (place(w->at, true, p)) hud::rect(overlay, p - glm::vec2(3.0f), glm::vec2(6.0f), {1.0f, 0.82f, 0.30f, 0.95f});
  }
  hud::rect(overlay, mid - glm::vec2(2.0f), glm::vec2(4.0f), glm::vec4(kHudAccent, 1.0f));
  hud::rect(overlay, {mid.x - 1.0f, mid.y - 9.0f}, {2.0f, 6.0f}, glm::vec4(kHudAccent, 1.0f));
}

void MissionScene::drawLeaveConfirm(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const glm::vec4 gold{1.0f, 0.82f, 0.30f, 0.98f}, dim{0.72f, 0.78f, 0.86f, 0.95f};
  const f32 cx = screen.x * 0.5f, cy = screen.y * 0.5f, w = std::min(760.0f, screen.x - 64.0f), h = 200.0f;
  hud::rect(overlay, {cx - w * 0.5f, cy - h * 0.5f}, {w, h}, {0.03f, 0.04f, 0.06f, 0.9f});
  hud::rect(overlay, {cx - w * 0.5f, cy - h * 0.5f}, {w, 3.0f}, gold);
  const bool restarts = world_->mission().id == "tutorial_earth";
  hud::textCentred(overlay, restarts ? "START HOME AGAIN?" : "LEAVE THE MISSION?", cx, cy - h * 0.5f + 24.0f, 3.0f, gold);
  const std::string why = restarts ? "THERE IS NOWHERE TO GO BACK TO YET - THIS IS THE FIRST MORNING. LEAVING STARTS "
                                     "YOUR ESCAPE FROM THE TOP."
                                   : "YOU KEEP THE EXPERIENCE, BOUNTY PROGRESS AND ANY WEAPONS YOU FOUND. IT IS NOT "
                                     "CLEARED, AND IT STAYS OPEN TO FLY AGAIN.";
  f32 y = cy - h * 0.5f + 72.0f;
  for (const std::string& l : hud::wrap(why, 1.7f, w - 60.0f)) {
    hud::textCentred(overlay, l, cx, y, 1.7f, dim);
    y += 22.0f;
  }
  hud::textCentred(overlay, "Y  LEAVE        N OR ESC  STAY", cx, cy + h * 0.5f - 36.0f, 2.0f, gold);
}

void MissionScene::drawSquad(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  if (coop_ == nullptr) return;
  f32 y = 14.0f;
  for (usize i = 0; i < world_->operatives().size(); ++i) {
    const erebus::Operative& op = world_->operative(i);
    // Out at a station means nobody is there (they left).
    if (i == local_ || op.name.empty() || (op.out && world_->site().station)) continue;
    const std::string state = op.out        ? std::string("OUT")
                              : op.downed() ? std::string("DOWN")
                                            : std::format("{}", static_cast<i32>(std::ceil(op.hp)));
    const std::string line = std::format("{}  {}", op.name, state);
    const glm::vec4 colour = op.up() ? glm::vec4(kHudAccent, 0.9f) : glm::vec4(1.0f, 0.5f, 0.4f, 0.9f);
    hud::text(overlay, line, {screen.x - 24.0f - hud::textWidth(line, 2.0f), y}, 2.0f, colour);
    y += 22.0f;
  }
}

// One line for the log at exit (mission_smoke keeps it in mission_smoke.log).
void MissionScene::logSummary() {
  const usize objectives = world_->site().objectives.size();
  log::info(Category::Game,
            "mission scene: {} ran {:.1f} s over {} frames; objective {}/{}{}, {} trigger(s), {} pickup(s), "
            "{} chime(s), {} radio line(s), {} cutscene(s) ({} skipped); {} shot(s), {} kill(s), {} hit(s) taken, "
            "{} down(s), {} abilit(ies), {} boss(es), {} core(s), {} drop(s){}",
            world_->mission().id, world_->missionSeconds(), frames_, std::min(world_->objectiveIndex(), objectives),
            objectives, world_->complete() ? " (complete)" : "", triggersFired_, pickupsTaken_, chimes_, commsLines_,
            cutscenesPlayed_, cutscenesSkipped_, shotsFired_, kills_, hurts_, downs_, abilitiesUsed_, bosses_,
            coresTaken_, lootDropped_, world_->failed() ? " (failed)" : "");
}

}  // namespace playground::app
