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
  characters_ = desc.characters;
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
    // "station_kourou", "station_cradle": a visit to that station (for
    // trying one straight from the command line: --mission station_cradle).
    std::optional<erebus::MissionDef> visit;
    if (!desc.missionDef && desc.missionId.starts_with("station_")) {
      visit = erebus::stationVisit(std::string_view(desc.missionId).substr(8));
    }
    const erebus::MissionDef* def = desc.missionDef ? &*desc.missionDef
                                    : visit         ? &*visit
                                                    : content_->mission(desc.missionId);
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

  auto box = renderer_.createMesh(render::erebusWinding(render::box(1.0f, 1.0f, 1.0f)), "erebus unit box");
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
  if (site.station) {
    const std::string& layout = world_->mission().layout;
    const std::vector<const erebus::CrewDef*> crew = world_->content().crewAt(layout);
    crew_.init(layout, crew);
  }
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
        addSpark(event.at, event.amount > 0.0f ? glm::vec3(1.0f, 0.36f, 0.30f) : glm::vec3(1.0f, 0.84f, 0.55f));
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
  for (Blast& b : blasts_) b.life -= dt;
  std::erase_if(blasts_, [](const Blast& b) { return b.life <= 0.0f; });
  // A launcher round that is no longer flying burst: a fireball and a ring
  // of sparks where it was (Game::explode), sized by its splash.
  for (const erebus::Projectile& was : lastProjectiles_) {
    const glm::vec3 next = was.pos + was.vel * dt;
    const bool flying = std::any_of(world_->projectiles().begin(), world_->projectiles().end(),
                                    [&](const erebus::Projectile& p) {
                                      return glm::length(p.pos - next) < glm::length(was.vel) * dt * 2.0f + 0.5f;
                                    });
    if (flying || was.splash <= 0.0f) continue;
    const f32 r = was.splash;
    for (int k = 0; k < 10; k++) {
      const f32 a = static_cast<f32>(k) * 0.628f;
      addSpark(was.pos + glm::vec3(std::cos(a), 0.3f + 0.1f * static_cast<f32>(k % 3), std::sin(a)) * (r * 0.35f),
               glm::vec3(1.0f, 0.55f + 0.04f * static_cast<f32>(k), 0.22f));
    }
    blasts_.push_back({.pos = was.pos, .radius = r, .life = 0.5f});
  }
  lastProjectiles_.assign(world_->projectiles().begin(), world_->projectiles().end());
  if (world_->failed()) endedFor_ += dt;

  particles_.setPosition(motes_, world_->operative(local_).eye());
  particles_.update(dt);
  crew_.update(dt);

  // The other players: a stride that keeps pace with how fast they move,
  // and a flash each time they pull the trigger.
  const usize players = world_->operatives().size();
  walk_.resize(players, 0.0f);
  fired_.resize(players, 0.0f);
  lastShots_.resize(players, 0u);
  for (usize i = 0; i < players; ++i) {
    const erebus::Operative& op = world_->operative(i);
    const glm::vec3 moved = op.feet - op.previousFeet;
    const f32 speed = glm::length(glm::vec2(moved.x, moved.z)) * 120.0f;  // a world step is 1/120 s
    walk_[i] += dt * std::min(speed, 8.0f) * 1.6f;
    fired_[i] = std::max(0.0f, fired_[i] - dt);
    if (op.shots != lastShots_[i]) fired_[i] = 0.06f;
    lastShots_[i] = op.shots;
  }
  updateCharacters(dt);
}

// --- People and Cybers as 3D models (CharacterModels.h) -------------------------

namespace {

constexpr f32 kOperativeHeight = 1.8f;

const Character* crewCharacter(CharacterModels& characters, const StationCrew::Person& p) {
  if (!p.id.empty()) {
    if (const Character* own = characters.get(p.id)) return own;
    if (characters.exists(p.id)) return nullptr;  // their own is loading: boxes until it is ready
  }
  return characters.get("crew");
}

}  // namespace

void MissionScene::updateCharacters(f32 dt) {
  if (characters_ == nullptr) return;
  // The other players: every one a Strider.
  const usize players = world_->operatives().size();
  operativeRigs_.resize(players);
  operativeSpeed_.resize(players, 0.0f);
  const Character* strider = characters_->get("strider");
  for (usize i = 0; i < players; ++i) {
    const erebus::Operative& op = world_->operative(i);
    const glm::vec3 moved = op.feet - op.previousFeet;
    const f32 speed = glm::length(glm::vec2(moved.x, moved.z)) * 120.0f;  // a world step is 1/120 s
    operativeSpeed_[i] += (speed - operativeSpeed_[i]) * std::min(1.0f, dt * 8.0f);  // steadier between steps
    if (strider == nullptr || i == local_) continue;
    operativeRigs_[i].attach(*strider);
    operativeRigs_[i].update(dt, motionFor(operativeSpeed_[i], op.downed()), operativeSpeed_[i]);
  }
  // A station's people.
  const auto& people = crew_.people();
  crewRigs_.resize(people.size());
  crewAsModel_.assign(people.size(), false);
  crewLast_.resize(people.size(), glm::vec3(0.0f));
  for (usize i = 0; i < people.size(); ++i) {
    const StationCrew::Person& p = people[i];
    const f32 speed = dt > 0.0f ? glm::length(glm::vec2(p.pos.x - crewLast_[i].x, p.pos.z - crewLast_[i].z)) / dt : 0.0f;
    crewLast_[i] = p.pos;
    const Character* character = crewCharacter(*characters_, p);
    if (character == nullptr) continue;
    crewAsModel_[i] = true;
    crewRigs_[i].attach(*character);
    crewRigs_[i].update(dt, p.route.size() >= 2 ? motionFor(std::min(speed, 3.0f), false) : Motion::Idle, speed);
  }
  // The Cybers, by kind.
  const auto hostiles = world_->hostiles();
  hostileRigs_.resize(hostiles.size());
  for (usize i = 0; i < hostiles.size(); ++i) {
    const erebus::Hostile& h = hostiles[i];
    if (!h.alive() || h.type == nullptr) continue;
    const Character* character = characters_->get(h.type->id);
    if (character == nullptr) continue;
    hostileRigs_[i].attach(*character);
    const f32 speed = glm::length(glm::vec2(h.vel.x, h.vel.z));
    const bool dying = h.state == erebus::HostileState::Dying;
    hostileRigs_[i].update(dt, motionFor(speed, dying), speed);
  }
}

void MissionScene::extractCharacters(render::FrameData& frame) const {
  // Anyone without a model ready keeps their boxes (Figures.h).
  const auto hostiles = world_->hostiles();
  for (usize i = 0; i < hostiles.size(); ++i) {
    const erebus::Hostile& h = hostiles[i];
    const bool asModel = characters_ != nullptr && h.alive() && h.type != nullptr && i < hostileRigs_.size() &&
                         hostileRigs_[i].character() != nullptr && hostileRigs_[i].character()->id == h.type->id;
    if (!asModel) {
      appendHostile(frame.meshes, viewModel_, h);
      continue;
    }
    hostileRigs_[i].extract(frame, h.pos, turnForHostile(h.yaw), h.type->height * (h.isBoss ? h.bossScale : 1.0f));
  }
  for (usize i = 0; i < world_->operatives().size(); ++i) {
    if (i == local_) continue;
    const erebus::Operative& op = world_->operative(i);
    if (op.out) continue;
    if (characters_ != nullptr && i < operativeRigs_.size() && operativeRigs_[i].character() != nullptr) {
      operativeRigs_[i].extract(frame, op.feet, turnForOperative(op.yaw), kOperativeHeight);
      continue;
    }
    // Squad mates wear the Division's cyan; in the Pit, anyone not on your
    // side is amber.
    const bool friendly = !world_->pvp() || (op.team != 0 && op.team == world_->operative(local_).team);
    const erebus::Weapon* gun = op.active >= 0 ? &op.guns[static_cast<usize>(op.active)] : nullptr;
    appendOperative(frame.meshes, viewModel_,
                    {.feet = op.feet,
                     .yaw = op.yaw,
                     .pitch = op.pitch,
                     .tint = operativeColour(std::hash<std::string>{}(op.name) + i * 97u),
                     .light = friendly ? glm::vec3(0.35f, 0.95f, 1.0f) : glm::vec3(1.0f, 0.70f, 0.30f),
                     .weapon = gun != nullptr ? gun->def : nullptr,
                     .downed = op.downed(),
                     .walk = i < walk_.size() ? walk_[i] : 0.0f,
                     .fired = i < fired_.size() ? fired_[i] : 0.0f});
  }
  const auto& people = crew_.people();
  for (usize i = 0; i < people.size() && i < crewAsModel_.size(); ++i) {
    if (crewAsModel_[i]) crewRigs_[i].extract(frame, people[i].pos, turnForCrew(people[i].yaw), people[i].height);
  }
  crew_.append(frame.meshes, viewModel_, crewAsModel_.empty() ? nullptr : &crewAsModel_);
}

// Game::addImpact: capped, as thirty sparks in one square metre read as one light.
void MissionScene::addSpark(glm::vec3 at, glm::vec3 tint) {
  if (sparks_.size() >= 48) sparks_.erase(sparks_.begin());
  const f32 seed = std::fmod(static_cast<f32>(sparks_.size()) * 37.31f + at.x * 13.7f + at.z * 7.1f, 6.2831853f);
  sparks_.push_back({.at = at, .tint = tint, .life = 0.22f, .seed = seed});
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
  // through a scope, which is all you see then, and not aboard a station,
  // where nobody walks round armed).
  if (const erebus::Operative& me = world_->operative(local_);
      !world_->site().station && !cutscene_.active() && me.up() && !scoped() && me.weapon() != nullptr &&
      me.weapon()->def != nullptr) {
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
  // The Cybers, the other players and a station's people, as Erebus Cradle
  // builds them (Figures.h).
  extractCharacters(frame);
  // Game::collect's items, as it draws them: each a lit box that bobs and
  // slowly spins about a tilted axis, so it reads as an item and not scenery.
  const f32 time = static_cast<f32>(world_->missionSeconds());
  auto item = [&](glm::vec3 at, f32 bob, glm::vec3 size, glm::vec3 tint, f32 strength) {
    glm::mat4 t = glm::translate(glm::mat4(1.0f), at + glm::vec3(0.0f, std::sin(bob) * 0.12f, 0.0f));
    t = glm::rotate(t, bob * 0.8f, glm::normalize(glm::vec3(0.2f, 1.0f, 0.1f)));
    frame.meshes.push_back({.mesh = unitBox_, .material = emissive(tint, strength), .transform = glm::scale(t, size),
                            .castsShadow = false});
  };
  // A beam of light straight up off something you must find.
  auto beam = [&](glm::vec3 at, f32 height, f32 width, glm::vec3 tint, f32 strength) {
    box(at + glm::vec3(0.0f, height * 0.5f, 0.0f), {width, height, width}, 0.0f, emissive(tint, strength), false);
  };
  // A data core: a cyan block with a tall beam, the reason you are in the room.
  for (usize i = 0; i < world_->cores().size(); ++i) {
    const erebus::MissionWorld::Core& c = world_->cores()[i];
    if (c.taken) continue;
    const f32 bob = time * 2.0f + static_cast<f32>(i) * 1.7f;
    item(c.pos, bob, {0.3f, 0.48f, 0.3f}, {0.35f, 0.95f, 1.0f}, 3.8f);
    beam(c.pos, 6.0f, 0.06f, {0.35f, 0.95f, 1.0f}, 1.8f);
  }
  // A weapon a kill dropped: a gold slab with a beam, so one that fell
  // behind cover in a fight can still be found.
  for (const erebus::MissionWorld::Loot& l : world_->loot()) {
    if (((l.takenMask >> local_) & 1u) != 0) continue;
    item(l.pos, l.bob, kPickupSize, {1.0f, 0.78f, 0.28f}, 3.4f);
    beam(l.pos, 4.4f, 0.07f, {1.0f, 0.78f, 0.28f}, 2.2f);
  }
  // Objective markers: lit and pulsing while they are the objective, a dim
  // outline before and after.
  for (const erebus::SiteMarker& m : world_->site().markers) {
    const bool live = world_->markerLive(m);
    const glm::vec3 centre = (m.min + m.max) * 0.5f;
    box(centre, m.max - m.min, 0.0f,
        emissive(m.colour * (live ? 1.0f : 0.25f), live ? 2.6f + 0.6f * std::sin(time * 4.0f) : 0.6f), false);
  }
  // Resupply: a small cube, amber for rounds, green for integrity.
  for (const erebus::MissionWorld::Supply& s : world_->supplies()) {
    item(s.pos, s.bob, glm::vec3(0.34f), s.health ? glm::vec3(0.4f, 0.95f, 0.55f) : glm::vec3(0.95f, 0.8f, 0.35f), 3.2f);
  }
  // Where you are meant to be going: a gold chevron on a stem, bobbing and
  // turning (Waypoint.h), occluded like the thing it stands over.
  if (const std::optional<erebus::Waypoint> w = world_->waypoint(local_); w && w->place) {
    const f32 bob = std::sin(time * 2.4f) * 0.18f;
    glm::mat4 base = glm::translate(glm::mat4(1.0f), w->at + glm::vec3(0.0f, bob, 0.0f));
    base = glm::rotate(base, time * 1.1f, glm::vec3(0.0f, 1.0f, 0.0f));
    const render::Material gold = emissive({1.0f, 0.82f, 0.30f}, 3.6f);
    auto bar = [&](const glm::mat4& t) {
      frame.meshes.push_back({.mesh = unitBox_, .material = gold, .transform = t, .castsShadow = false});
    };
    bar(glm::scale(glm::translate(base, glm::vec3(0.0f, 1.05f, 0.0f)), glm::vec3(0.16f, 0.9f, 0.16f)));  // the stem
    for (const f32 plane : {0.0f, 1.5708f}) {
      for (const f32 side : {-1.0f, 1.0f}) {
        glm::mat4 t = glm::rotate(base, plane, glm::vec3(0.0f, 1.0f, 0.0f));
        t = glm::translate(t, glm::vec3(side * 0.22f, 0.36f, 0.0f));
        t = glm::rotate(t, side * 0.75f, glm::vec3(0.0f, 0.0f, 1.0f));
        bar(glm::scale(t, glm::vec3(0.15f, 0.62f, 0.15f)));
      }
    }
  }
  // The Tuning's tap: an old resonance mast the Division capped and turned
  // into a bank, glowing brighter the more notes you carry.
  if (world_->tuning()) {
    const glm::vec3 at{0.0f, world_->site().floorY, 0.0f};
    const render::Material stone{.type = render::MaterialType::Armour,
                                 .baseColourFactor = glm::vec4(0.22f, 0.23f, 0.26f, 1.0f),
                                 .metallicFactor = 0.6f,
                                 .roughnessFactor = 0.4f};
    auto cylinder = [&](glm::vec3 centre, glm::vec3 size, const render::Material& material, bool shadow) {
      frame.meshes.push_back({.mesh = viewModel_.cylinder, .material = material,
                              .transform = glm::scale(glm::translate(glm::mat4(1.0f), centre), size), .castsShadow = shadow});
    };
    cylinder(at + glm::vec3(0, 0.15f, 0), {5.6f, 0.3f, 5.6f}, stone, true);
    cylinder(at + glm::vec3(0, 1.6f, 0), {0.7f, 3.2f, 0.7f}, stone, true);
    const f32 strength =
        1.5f + 0.25f * static_cast<f32>(world_->operative(local_).notes) + 0.6f * std::sin(time * 3.0f);
    for (int k = 0; k < 3; k++) {
      const f32 y = 0.9f + 0.9f * static_cast<f32>(k) + 0.15f * std::sin(time * 2.0f + static_cast<f32>(k));
      box(at + glm::vec3(0, y, 0), {0.9f, 0.08f, 0.9f}, 0.0f, emissive({1.0f, 0.78f, 0.35f}, strength), false);
    }
    cylinder(at + glm::vec3(0, 0.31f, 0), {6.4f, 0.02f, 6.4f}, emissive({1.0f, 0.78f, 0.35f}, strength * 0.5f), false);
  }
  // Launcher rounds: a lit body along its line of flight and a short trail;
  // a grenade is a green cube.
  for (const erebus::Projectile& p : world_->projectiles()) {
    const glm::vec3 dir = glm::normalize(p.vel + glm::vec3(1e-5f));
    const bool grenade = p.gravity > 0.0f;
    const glm::vec3 tint = grenade ? glm::vec3(0.6f, 1.0f, 0.4f) : glm::vec3(1.0f, 0.7f, 0.35f);
    glm::mat4 t = glm::translate(glm::mat4(1.0f), p.pos);
    t = glm::rotate(t, std::atan2(dir.x, dir.z), glm::vec3(0, 1, 0));
    t = glm::rotate(t, -std::asin(std::clamp(dir.y, -1.0f, 1.0f)), glm::vec3(1, 0, 0));
    frame.meshes.push_back({.mesh = unitBox_, .material = emissive(tint, 6.0f),
                            .transform = glm::scale(t, grenade ? glm::vec3(0.14f) : glm::vec3(0.10f, 0.10f, 0.42f)),
                            .castsShadow = false});
    frame.meshes.push_back({.mesh = unitBox_, .material = emissive({1.0f, 0.85f, 0.6f}, 2.5f),
                            .transform = glm::scale(glm::translate(t, glm::vec3(0, 0, -0.9f)), glm::vec3(0.05f, 0.05f, 1.4f)),
                            .castsShadow = false});
  }
  // Bursts: a fireball that swells and fades.
  for (const Blast& b : blasts_) {
    const f32 k = std::clamp(b.life / 0.5f, 0.0f, 1.0f);
    const glm::vec3 tint = glm::mix(glm::vec3(0.6f, 0.2f, 0.08f), glm::vec3(1.0f, 0.85f, 0.5f), k);
    frame.meshes.push_back({.mesh = viewModel_.sphere, .material = emissive(tint, 10.0f * k),
                            .transform = glm::scale(glm::translate(glm::mat4(1.0f), b.pos), glm::vec3(b.radius * (1.2f - 0.6f * k))),
                            .castsShadow = false});
  }
  // Where rounds struck: three shards on different axes, shrinking as they
  // fade (one cube reads as a pixel, three as something breaking).
  for (const Spark& s : sparks_) {
    const f32 k = std::clamp(s.life / 0.22f, 0.0f, 1.0f);
    for (int i = 0; i < 3; i++) {
      const f32 a = s.seed + static_cast<f32>(i) * 2.094f;
      const glm::vec3 dir(std::cos(a), std::sin(a * 1.7f) * 0.6f, std::sin(a));
      glm::mat4 t = glm::translate(glm::mat4(1.0f), s.at + dir * (1.0f - k) * 0.22f);
      t = glm::rotate(t, a, glm::normalize(glm::vec3(0.3f, 1.0f, 0.2f)));
      frame.meshes.push_back({.mesh = unitBox_, .material = emissive(s.tint, 9.0f * k),
                              .transform = glm::scale(t, glm::vec3(0.055f, 0.012f, 0.012f) * k), .castsShadow = false});
    }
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
    // Hud::draw's cutscene: the caption in the bottom bar, the skip key in
    // the top one, and nothing else.
    const f32 bar = std::round(screen.y * 0.12f * std::clamp(cutscene_.letterbox(1.0f), 0.0f, 1.0f));
    if (const engine::Subtitle* line = cutscene_.subtitle()) {
      std::string caption = line->speaker.empty() ? line->text : line->speaker + ": " + line->text;
      std::transform(caption.begin(), caption.end(), caption.begin(), [](unsigned char c) { return static_cast<char>(std::toupper(c)); });
      f32 y = screen.y - bar + 22.0f;
      for (const std::string& l : hud::wrap(caption, 2.1f, screen.x * 0.72f)) {
        hud::textCentred(overlay, l, screen.x * 0.5f, y, 2.1f, {0.92f, 0.95f, 1.0f, 0.95f});
        y += 26.0f;
      }
    }
    if (cutscene_.playing()) {
      const glm::vec4 dim{0.55f, 0.60f, 0.68f, 0.7f};
      hud::textCentred(overlay, "SPACE TO SKIP", screen.x * 0.5f, bar * 0.5f - 7.0f, 1.5f, dim);
      if (const f32 p = cutscene_.skipProgress(); p > 0.0f) {
        const f32 w = hud::textWidth("SPACE TO SKIP", 1.5f);
        hud::rect(overlay, {screen.x * 0.5f - w * 0.5f, bar * 0.5f + 7.0f}, {w * std::clamp(p, 0.0f, 1.0f), 2.0f},
                  {1.0f, 0.85f, 0.35f, 0.9f});
      }
    }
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
  if (!scoped() && !world_->site().station) drawCrosshair(overlay, centre);
  if (world_->site().station) {
    // Hud::drawStation draws the place's name.
  } else if (!world_->site().openWorld && !world_->pvp() && !world_->tuning()) {
    // The mission's name over how much of it is cleared (Hud::draw's wave bar).
    const f32 wx = centre.x - 160.0f, wy = 34.0f, ww = 320.0f, wh = 10.0f;
    usize gone = 0;
    for (const erebus::Hostile& h : world_->hostiles()) gone += h.alive() ? 0u : 1u;
    const f32 cleared = world_->hostiles().empty() ? 1.0f
                                                   : static_cast<f32>(gone) / static_cast<f32>(world_->hostiles().size());
    const glm::vec4 dim{0.62f, 0.68f, 0.74f, 0.85f};
    hud::textCentred(overlay, world_->mission().name, centre.x, wy - 20.0f, 2.0f, glm::vec4(kHudAccent, 0.9f));
    hud::rect(overlay, {wx - 2.0f, wy - 2.0f}, {ww + 4.0f, wh + 4.0f}, {0.0f, 0.0f, 0.0f, 0.4f});
    hud::rect(overlay, {wx, wy}, {ww, wh}, {0.1f, 0.12f, 0.14f, 0.85f});
    hud::rect(overlay, {wx, wy}, {ww * cleared, wh}, {0.35f, 0.7f, 0.9f, 0.9f});
    hud::text(overlay, std::format("{}%", static_cast<i32>(std::lround(cleared * 100.0f))), {wx + ww + 10.0f, wy}, 1.8f, dim);
    hud::text(overlay, "CLEARED", {wx - 10.0f - hud::textWidth("CLEARED", 1.8f), wy}, 1.8f, dim);
  } else {
    hud::textCentred(overlay, world_->mission().name, centre.x, 14.0f, 2.0f, glm::vec4(kHudAccent, 0.9f));
  }

  if (world_->site().station) {
    drawStation(overlay, screen);
    return;
  }
  drawObjective(overlay, screen);
  drawWaypoint(overlay, screen);
  drawBossBar(overlay, screen);

  if (const f32 a = world_->pickupNoteAlpha(local_); a > 0.001f) {
    const std::string& note = world_->operative(local_).note;
    const bool health = note.find("INTEGRITY") != std::string::npos;
    hud::textCentred(overlay, note, centre.x, centre.y + 34.0f, 2.2f,
                     health ? glm::vec4(0.45f, 0.95f, 0.55f, a) : glm::vec4(0.95f, 0.8f, 0.35f, a));
  }
  drawComms(overlay, screen);
  drawCombatHud(overlay, screen);
  if (!window_.cursorCaptured()) {
    const char* prompt = "CLICK TO LOOK AROUND";
    hud::textCentred(overlay, prompt, centre.x, screen.y - 40.0f, 2.0f, {0.72f, 0.78f, 0.86f, 0.8f});
  }
}

// Top-left: what to do, and its live line (a count, a clock, a percentage).
// Hud::drawStation: a dot instead of a crosshair, the place and the deck
// top-left with the campaign's next step under them, a nameplate over each
// crew member with a post (fading with distance), what is in front of you,
// the controls along the bottom and the way to go.
void MissionScene::drawStation(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const glm::vec4 dim{0.58f, 0.64f, 0.72f, 0.85f};
  const glm::vec4 bright{0.90f, 0.95f, 1.0f, 0.95f};
  const glm::vec2 c = screen * 0.5f;
  const erebus::Site& site = world_->site();
  auto upper = [](std::string t) {
    std::transform(t.begin(), t.end(), t.begin(), [](unsigned char ch) { return static_cast<char>(std::toupper(ch)); });
    return t;
  };
  hud::rect(overlay, c - glm::vec2(2.0f), glm::vec2(4.0f), {0.85f, 0.92f, 1.0f, 0.55f});

  const glm::vec3 eye = world_->operative(local_).eye();
  const f32 py = world_->operative(local_).feet.y;
  const bool kourou = world_->mission().layout == "kourou";
  const std::string deck = kourou    ? (py > 3.5f ? "GALLERY - BRIEFING AND STORES" : site.subtitle)
                           : py > 10.5f ? "DECK C - UPPER RING AND THE CUPOLA"
                           : py > 3.5f  ? "DECK B - GALLERY, COLUMBUS AND KIBO"
                                        : "DECK A - CONCOURSE, ARRIVALS AND THE AIRLOCK";
  hud::text(overlay, site.title.empty() ? std::string("THE CRADLE") : site.title, {28.0f, 34.0f}, 2.6f, bright);
  hud::text(overlay, deck, {28.0f, 66.0f}, 1.8f, dim);

  // Nameplates: the far ones say where somebody is, the near one who.
  const glm::mat4 viewProj = viewProjection(screen);
  for (const erebus::SiteTerminal& t : site.terminals) {
    if (!t.crew) continue;
    const glm::vec3 at = t.position + glm::vec3(0.0f, 2.24f, 0.0f);
    const glm::vec4 clip = viewProj * glm::vec4(at, 1.0f);
    if (clip.w <= 0.05f) continue;
    const glm::vec2 ndc = glm::vec2(clip) / clip.w;
    if (std::fabs(ndc.x) > 1.0f || std::fabs(ndc.y) > 1.0f) continue;
    const glm::vec2 p{(ndc.x * 0.5f + 0.5f) * screen.x, (0.5f - ndc.y * 0.5f) * screen.y};
    const f32 dist = glm::length(at - eye);
    const f32 a = 1.0f - std::clamp((dist - 14.0f) / 34.0f, 0.0f, 0.75f);
    const f32 scale = dist > 24.0f ? 1.5f : 1.9f;
    const std::string name = upper(t.name), title = upper(t.line);
    const f32 w = std::max(hud::textWidth(name, scale), hud::textWidth(title, scale * 0.78f));
    hud::rect(overlay, {p.x - w * 0.5f - 8.0f, p.y - 6.0f}, {w + 16.0f, scale > 1.6f ? 42.0f : 34.0f},
              {0.03f, 0.04f, 0.06f, 0.55f * a});
    hud::textCentred(overlay, name, p.x, p.y, scale, glm::vec4(t.colour, 0.95f * a));
    if (const auto f = stationGuide_.flags.find(t.id); f != stationGuide_.flags.end() && !f->second.first.empty()) {
      const f32 fa = std::max(a, 0.75f);
      const glm::vec4 fc = f->second.second ? glm::vec4(0.98f, 0.84f, 0.30f, 0.98f * fa) : glm::vec4(0.55f, 0.85f, 1.0f, 0.85f * fa);
      const f32 fw = hud::textWidth(f->second.first, scale * 0.8f);
      hud::rect(overlay, {p.x - fw * 0.5f - 6.0f, p.y - scale * 13.0f - 4.0f}, {fw + 12.0f, scale * 9.0f + 6.0f},
                {0.03f, 0.04f, 0.06f, 0.6f * fa});
      hud::textCentred(overlay, f->second.first, p.x, p.y - scale * 12.0f, scale * 0.8f, fc);
    }
    if (!title.empty()) hud::textCentred(overlay, title, p.x, p.y + scale * 11.0f, scale * 0.78f, {0.72f, 0.78f, 0.86f, 0.8f * a});
  }

  // What you are standing in front of.
  if (const erebus::SiteTerminal* t = talking_ ? nullptr : world_->terminalInReach(local_)) {
    const glm::vec4 col(t->colour, 0.98f);
    const std::string name = upper(t->name);
    const f32 w = hud::textWidth(name, 3.0f);
    hud::rect(overlay, {c.x - w * 0.5f - 16.0f, c.y + 44.0f}, {w + 32.0f, 40.0f}, {0.05f, 0.07f, 0.10f, 0.72f});
    hud::textCentred(overlay, name, c.x, c.y + 54.0f, 3.0f, col);
    std::string line = upper(t->line);
    std::string action = t->id == "airlock" ? "UNDOCK" : t->id == "pad" ? "DEPLOY" : t->crew ? "TALK" : "USE";
    if (t->id == "airlock" && !stationGuide_.canUndock) {
      line = "NO SHIP ISSUED. FINISH THE CAMPAIGN - THE CONDUCTOR - AND ONE WILL BE.";
      action = "NOTHING. IT IS SEALED";
    }
    if (!line.empty()) hud::textCentred(overlay, line, c.x, c.y + 92.0f, 1.7f, dim);
    hud::textCentred(overlay, "PRESS E TO " + action, c.x, c.y + 116.0f, 2.0f, col);
  }

  if (!talking_) hud::textCentred(overlay,
                   !window_.cursorCaptured()  ? "CLICK TO LOOK AROUND"
                   : stationGuide_.canUndock ? "WASD MOVE   SHIFT SPRINT   SPACE JUMP   E USE   Q AIRLOCK"
                                              : "WASD MOVE   SHIFT SPRINT   SPACE JUMP   E USE",
                   c.x, screen.y - 40.0f, 1.9f, dim);

  // Where the campaign wants you: the arrow, and the step in gold (not
  // while somebody is talking to you).
  if (stationGuide_.waypoint && !talking_) {
    const glm::vec3 at = *stationGuide_.waypoint;
    const f32 dist = glm::length(at - eye);
    const glm::vec4 clip = viewProj * glm::vec4(at, 1.0f);
    const glm::vec4 gold{1.0f, 0.82f, 0.30f, 0.96f};
    const glm::vec4 shade{0.03f, 0.03f, 0.02f, 0.62f};
    const std::string label = std::format("{}  {}M", stationGuide_.waypointLabel, static_cast<i32>(std::lround(dist)));
    if (clip.w > 0.05f && dist >= 9.0f) {
      const glm::vec2 ndc = glm::vec2(clip) / clip.w;
      if (std::fabs(ndc.x) < 0.92f && std::fabs(ndc.y) < 0.88f) {
        const glm::vec2 p{(ndc.x * 0.5f + 0.5f) * screen.x, (0.5f - ndc.y * 0.5f) * screen.y};
        const f32 y = p.y - 34.0f;
        triangle(overlay, {p.x - 9.0f, y}, {p.x + 9.0f, y}, {p.x, y + 13.0f}, gold);
        const f32 tw = hud::textWidth(label, 1.7f);
        hud::rect(overlay, {p.x - tw * 0.5f - 6.0f, y - 24.0f}, {tw + 12.0f, 20.0f}, shade);
        hud::textCentred(overlay, label, p.x, y - 20.0f, 1.7f, gold);
      }
    }
    if (!stationGuide_.next.empty()) hud::text(overlay, stationGuide_.next, {28.0f, 92.0f}, 1.7f, {1.0f, 0.82f, 0.30f, 0.95f});
  }
}

void MissionScene::drawObjective(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const std::string text = world_->objectiveText();
  if (text.empty()) return;
  hud::text(overlay, "OBJECTIVE", {28.0f, 108.0f}, 1.5f, {0.58f, 0.64f, 0.72f, 0.8f});
  hud::text(overlay, text, {28.0f, 128.0f}, 2.4f, glm::vec4(kHudAccent, 0.96f));
  f32 y = 160.0f;
  for (const std::string& line : hud::wrap(world_->objectiveHint(), 1.6f, screen.x * 0.42f)) {
    hud::text(overlay, line, {28.0f, y}, 1.6f, {0.72f, 0.78f, 0.86f, 0.85f});
    y += 20.0f;
  }
}

// Hud::draw's crosshair: four ticks with a gap and a centre dot, each over a
// dark outline so it shows against bright ground; gold and longer for a
// moment after a hit.
void MissionScene::drawCrosshair(render::OverlayList& overlay, glm::vec2 c) const {
  namespace hud = render::overlay;
  const f32 hitT = world_->operative(local_).hitMarker;
  const bool hit = hitT > 0.0f;
  const glm::vec4 colour = hit ? glm::vec4(1.0f, 0.85f, 0.3f, std::min(1.0f, hitT * 3.0f)) : glm::vec4(kHudAccent, 0.9f);
  const glm::vec4 outline{0.0f, 0.0f, 0.0f, 0.55f};
  const f32 gap = 9.0f, len = hit ? 8.0f : 6.0f, thick = 2.0f;
  auto tick = [&](f32 x, f32 y, f32 w, f32 h) {
    hud::rect(overlay, {x - 1.0f, y - 1.0f}, {w + 2.0f, h + 2.0f}, outline);
    hud::rect(overlay, {x, y}, {w, h}, colour);
  };
  tick(c.x - gap - len, c.y - thick * 0.5f, len, thick);
  tick(c.x + gap, c.y - thick * 0.5f, len, thick);
  tick(c.x - thick * 0.5f, c.y - gap - len, thick, len);
  tick(c.x - thick * 0.5f, c.y + gap, thick, len);
  hud::rect(overlay, {c.x - 1.5f, c.y - 1.5f}, {3.0f, 3.0f}, outline);
  hud::rect(overlay, {c.x - 0.5f, c.y - 0.5f}, {1.0f, 1.0f}, colour);
}

// Hud::triangle: filled in two-pixel rows, like the rest of the HUD.
void MissionScene::triangle(render::OverlayList& overlay, glm::vec2 a, glm::vec2 b, glm::vec2 c, glm::vec4 colour) {
  if (a.y > b.y) std::swap(a, b);
  if (b.y > c.y) std::swap(b, c);
  if (a.y > b.y) std::swap(a, b);
  constexpr f32 kStep = 2.0f;
  auto lerpX = [](glm::vec2 p, glm::vec2 q, f32 y) {
    if (std::fabs(q.y - p.y) < 1e-3f) return p.x;
    return p.x + (q.x - p.x) * (y - p.y) / (q.y - p.y);
  };
  for (f32 y = a.y; y <= c.y; y += kStep) {
    f32 x0 = lerpX(a, c, y);
    f32 x1 = y < b.y ? lerpX(a, b, y) : lerpX(b, c, y);
    if (x0 > x1) std::swap(x0, x1);
    render::overlay::rect(overlay, {x0, y}, {std::max(1.0f, x1 - x0), kStep}, colour);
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

// Hud::drawWaypoint: on screen, a gold arrow pointing down at it with its
// label and distance above; off screen, a long arrow on the edge pointing
// the way to turn. A Cyber is only marked once it is far enough off that you
// might have lost it.
void MissionScene::drawWaypoint(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const std::optional<erebus::Waypoint> wp = world_->waypoint(local_);
  if (!wp) return;
  const f32 W = screen.x, H = screen.y;
  const glm::vec4 gold{1.0f, 0.82f, 0.30f, 0.96f};
  const glm::vec4 shade{0.03f, 0.03f, 0.02f, 0.62f};
  const glm::vec3 eye = world_->operative(local_).eye();
  const f32 dist = glm::length(wp->at - eye);
  const std::string label = std::format("{}  {}M", wp->label, static_cast<i32>(std::lround(dist)));

  const glm::vec4 clip = viewProjection(screen) * glm::vec4(wp->at, 1.0f);
  const bool behind = clip.w <= 0.05f;
  const f32 iw = 1.0f / std::max(std::fabs(clip.w), 0.05f);
  // This overlay's y runs down the screen and clip y up it.
  const glm::vec2 ndc(clip.x * iw, clip.y * iw);
  const bool onScreen = !behind && std::fabs(ndc.x) < 0.92f && std::fabs(ndc.y) < 0.88f;
  if (onScreen) {
    if (!wp->place && dist < 22.0f) return;
    const glm::vec2 p((ndc.x * 0.5f + 0.5f) * W, (0.5f - ndc.y * 0.5f) * H);
    const f32 y = p.y - 34.0f;
    triangle(overlay, {p.x - 9.0f, y}, {p.x + 9.0f, y}, {p.x, y + 13.0f}, gold);
    const f32 tw = hud::textWidth(label, 1.7f);
    hud::rect(overlay, {p.x - tw * 0.5f - 6.0f, y - 24.0f}, {tw + 12.0f, 20.0f}, shade);
    hud::textCentred(overlay, label, p.x, y - 20.0f, 1.7f, gold);
    return;
  }
  glm::vec2 d(ndc.x, -ndc.y);
  const glm::vec2 c(W * 0.5f, H * 0.5f);
  const f32 mx = W * 0.5f - 70.0f, my = H * 0.5f - 90.0f;
  glm::vec2 p;
  if (behind) {
    // Straight behind has no side: pick one rather than point at your feet.
    const f32 side = d.x < -0.02f ? -1.0f : 1.0f;
    d = glm::vec2(side, 0.0f);
    p = glm::vec2(c.x + side * mx, H * 0.68f);
  } else {
    if (glm::length(d) < 1e-4f) d = glm::vec2(1.0f, 0.0f);
    d = glm::normalize(d);
    const f32 t = std::min(std::fabs(d.x) > 1e-4f ? mx / std::fabs(d.x) : 1e9f,
                           std::fabs(d.y) > 1e-4f ? my / std::fabs(d.y) : 1e9f);
    p = c + d * t;
  }
  const glm::vec2 n(-d.y, d.x);
  const glm::vec2 tip = p + d * 30.0f, b0 = p - d * 12.0f + n * 14.0f, b1 = p - d * 12.0f - n * 14.0f;
  const glm::vec2 o(2.0f, 2.0f);
  triangle(overlay, tip + o, b0 + o, b1 + o, shade);
  triangle(overlay, tip, b0, b1, gold);
  const f32 tw = hud::textWidth(label, 1.6f);
  const glm::vec2 lp = p - d * (26.0f + std::fabs(d.x) * tw * 0.5f + std::fabs(d.y) * 14.0f);
  const f32 lx = std::clamp(lp.x - tw * 0.5f, 10.0f, W - tw - 10.0f);
  const f32 ly = std::clamp(lp.y - 8.0f, 96.0f, H - 70.0f);
  hud::rect(overlay, {lx - 6.0f, ly - 4.0f}, {tw + 12.0f, 20.0f}, shade);
  hud::text(overlay, label, {lx, ly}, 1.6f, gold);
}

// The boss's name and health across the top (Hud::draw's boss bar).
void MissionScene::drawBossBar(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const erebus::Hostile* boss = world_->boss();
  if (boss == nullptr || !boss->alive() || boss->type == nullptr) return;
  const f32 cx = screen.x * 0.5f, bwx = cx - 220.0f, bwy = 82.0f, bww = 440.0f, bwh = 14.0f;
  const f32 frac = std::clamp(boss->hp / std::max(1.0f, boss->maxHp), 0.0f, 1.0f);
  hud::rect(overlay, {bwx - 2.0f, bwy - 2.0f}, {bww + 4.0f, bwh + 4.0f}, {0.0f, 0.0f, 0.0f, 0.45f});
  hud::rect(overlay, {bwx, bwy}, {bww, bwh}, {0.15f, 0.05f, 0.05f, 0.9f});
  hud::rect(overlay, {bwx, bwy}, {bww * frac, bwh}, {0.85f, 0.2f, 0.25f, 0.95f});
  std::string name = boss->type->name;
  std::transform(name.begin(), name.end(), name.begin(), [](unsigned char c) { return static_cast<char>(std::toupper(c)); });
  hud::textCentred(overlay, name, cx, bwy - 20.0f, 2.2f, {0.98f, 0.55f, 0.5f, 0.98f});
}

// Hud::draw's bottom corners and full-screen feedback: health, barrier,
// harness pips, the field ability and doctrine bottom-left; both holsters,
// the round count and a pip per round bottom-right; the red flash when hit,
// being down, and the mission's end.
void MissionScene::drawCombatHud(render::OverlayList& overlay, glm::vec2 screen) const {
  namespace hud = render::overlay;
  const erebus::Operative& me = world_->operative(local_);
  const glm::vec2 c = screen * 0.5f;
  const f32 W = screen.x, H = screen.y;
  const glm::vec4 dim{0.62f, 0.68f, 0.74f, 0.85f};
  const glm::vec3 accent = kHudAccent;

  // Down: the screen goes quiet and red, with the harness's count.
  if (me.downed()) {
    hud::rect(overlay, {0.0f, 0.0f}, screen, {0.35f, 0.02f, 0.02f, 0.35f});
    hud::textCentred(overlay, "DOWN", c.x, c.y - 50.0f, 6.0f, {1.0f, 0.86f, 0.82f, 0.95f});
    hud::textCentred(overlay, std::format("TRAUMA HARNESS - {} LEFT", me.harnessLeft), c.x, c.y + 16.0f, 2.2f,
                     {1.0f, 0.55f, 0.48f, 0.9f});
    const f32 w = 260.0f;
    hud::rect(overlay, {c.x - w * 0.5f, c.y + 56.0f}, {w, 6.0f}, {0.2f, 0.05f, 0.05f, 0.9f});
    hud::rect(overlay, {c.x - w * 0.5f, c.y + 56.0f}, {w * std::clamp(me.downT / erebus::kDownSeconds, 0.0f, 1.0f), 6.0f},
              {1.0f, 0.5f, 0.42f, 0.95f});
  } else if (me.out) {
    hud::textCentred(overlay, "OUT - YOUR SQUAD FIGHTS ON", c.x, c.y - 80.0f, 3.0f, {1.0f, 0.55f, 0.5f, 0.98f});
  }

  // Health, bottom-left: the colour drops to amber then red as it falls.
  const f32 hpFrac = me.maxHp > 0.0f ? std::clamp(me.hp / me.maxHp, 0.0f, 1.0f) : 0.0f;
  const f32 bx = 28.0f, by = H - 84.0f, bw = 260.0f, bh = 18.0f;
  hud::rect(overlay, {bx - 3.0f, by - 3.0f}, {bw + 6.0f, bh + 6.0f}, {0.0f, 0.0f, 0.0f, 0.45f});
  hud::rect(overlay, {bx, by}, {bw, bh}, {0.12f, 0.03f, 0.03f, 0.9f});
  const glm::vec3 hpCol = hpFrac > 0.5f ? accent : hpFrac > 0.25f ? glm::vec3(0.9f, 0.75f, 0.25f) : glm::vec3(0.9f, 0.25f, 0.2f);
  hud::rect(overlay, {bx, by}, {bw * hpFrac, bh}, glm::vec4(hpCol, 0.95f));
  // The barrier sits on top, scaled against the same width.
  if (me.overshield > 0.01f && me.overshieldMax > 0.01f && me.maxHp > 0.0f) {
    hud::rect(overlay, {bx, by - 7.0f}, {bw * std::clamp(me.overshield / me.maxHp, 0.0f, 1.0f), 5.0f},
              {0.55f, 0.85f, 1.0f, 0.95f});
  }
  hud::text(overlay, std::format("{} / {}", static_cast<i32>(std::lround(me.hp)), static_cast<i32>(std::lround(me.maxHp))),
            {bx, by - 16.0f}, 2.0f, glm::vec4(hpCol, 0.95f));
  hud::text(overlay, "INTEGRITY", {bx + bw - hud::textWidth("INTEGRITY", 1.6f), by - 15.0f}, 1.6f, dim);
  // Harness charges, beside the readout.
  for (i32 i = 0; i < me.harnessMax; ++i) {
    const bool left = i < me.harnessLeft;
    hud::rect(overlay, {bx + 130.0f + static_cast<f32>(i) * 13.0f, by - 12.0f}, {9.0f, 10.0f},
              left ? glm::vec4(0.95f, 0.55f, 0.45f, 0.9f) : glm::vec4(0.25f, 0.16f, 0.15f, 0.8f));
  }
  // The field ability's charge, and the doctrine under it.
  {
    const f32 aw = 120.0f, ah = 8.0f, ay = by + bh + 8.0f;
    const bool ready = me.abilityCool <= 0.0f;
    const f32 frac = me.abilityCooldown > 0.0f ? 1.0f - me.abilityCool / me.abilityCooldown : 1.0f;
    hud::rect(overlay, {bx - 3.0f, ay - 3.0f}, {aw + 6.0f, ah + 6.0f}, {0.0f, 0.0f, 0.0f, 0.45f});
    hud::rect(overlay, {bx, ay}, {aw, ah}, {0.08f, 0.10f, 0.13f, 0.9f});
    const glm::vec4 col = ready ? glm::vec4(0.45f, 0.95f, 0.65f, 0.95f) : glm::vec4(0.35f, 0.50f, 0.68f, 0.9f);
    hud::rect(overlay, {bx, ay}, {aw * std::clamp(frac, 0.0f, 1.0f), ah}, col);
    hud::text(overlay, ready ? "Q " + me.abilityName : me.abilityName, {bx + aw + 10.0f, ay - 1.0f}, 1.5f, ready ? col : dim);
    for (const erebus::ClassDef& cls : content_->classes()) {
      if (cls.abilityName != me.abilityName) continue;
      std::string line = cls.name + " - " + cls.role;
      std::transform(line.begin(), line.end(), line.begin(), [](unsigned char ch) { return static_cast<char>(std::toupper(ch)); });
      hud::text(overlay, line, {bx, ay + ah + 8.0f}, 1.5f, dim);
      break;
    }
  }

  // The gun, bottom-right; nothing but UNARMED while your hands are empty.
  const erebus::Weapon* w = me.weapon();
  if (w == nullptr || w->def == nullptr) {
    hud::textCentred(overlay, "UNARMED", W - 150.0f, H - 62.0f, 2.2f, {0.85f, 0.45f, 0.38f, 0.9f});
  } else {
    const i32 shown = std::min(w->magSize, 30);
    const f32 pipW = 6.0f, pipGap = 3.0f, totalW = static_cast<f32>(shown) * (pipW + pipGap) - pipGap;
    const f32 px0 = W - 28.0f - totalW, py0 = H - 54.0f;
    const i32 lit = w->magSize > 0 ? static_cast<i32>(std::round(static_cast<f32>(w->ammoInMag) / static_cast<f32>(w->magSize) *
                                                                 static_cast<f32>(shown)))
                                   : 0;
    for (i32 i = 0; i < shown; ++i) {
      hud::rect(overlay, {px0 + static_cast<f32>(i) * (pipW + pipGap), py0}, {pipW, 22.0f},
                i < lit ? glm::vec4(accent, 0.95f) : glm::vec4(0.2f, 0.2f, 0.22f, 0.6f));
    }
    const std::string mag = std::to_string(w->ammoInMag);
    const f32 magW = hud::textWidth(mag, 4.0f);
    const f32 reserveX = W - 28.0f;
    const std::string reserve = "/ " + std::to_string(w->reserveAmmo);
    const f32 resW = hud::textWidth(reserve, 2.0f);
    hud::text(overlay, reserve, {reserveX - resW, py0 - 20.0f}, 2.0f, dim);
    // Both holsters: the one in your hands lit and keyed, the stowed one dim.
    auto upper = [](std::string t) {
      std::transform(t.begin(), t.end(), t.begin(), [](unsigned char ch) { return static_cast<char>(std::toupper(ch)); });
      return t;
    };
    const bool sidearm = me.active == 0;
    const usize stowedSlot = sidearm ? 1u : 0u;
    const std::string live = std::format("{}  {}", sidearm ? "2" : "1", upper(w->def->name));
    hud::text(overlay, live, {reserveX - hud::textWidth(live, 1.8f), py0 - 52.0f}, 1.8f, glm::vec4(accent, 0.9f));
    if (me.filled[stowedSlot] && me.guns[stowedSlot].def != nullptr) {
      const std::string stowed = std::format("{}  {}", sidearm ? "1" : "2", upper(me.guns[stowedSlot].def->name));
      hud::text(overlay, stowed, {reserveX - hud::textWidth(stowed, 1.5f), py0 - 72.0f}, 1.5f, {0.55f, 0.60f, 0.68f, 0.7f});
    }
    hud::text(overlay, mag, {reserveX - resW - 8.0f - magW, py0 - 30.0f}, 4.0f,
              glm::vec4(w->ammoInMag == 0 ? glm::vec3(0.9f, 0.3f, 0.25f) : accent, 0.95f));
    if (w->reloading) {
      const f32 frac = w->reloadTime > 0.0f ? 1.0f - w->reloadT / w->reloadTime : 0.0f;
      hud::rect(overlay, {px0, py0 + 26.0f}, {totalW, 4.0f}, {0.1f, 0.1f, 0.1f, 0.6f});
      hud::rect(overlay, {px0, py0 + 26.0f}, {totalW * std::clamp(frac, 0.0f, 1.0f), 4.0f}, {1.0f, 0.8f, 0.4f, 0.9f});
      hud::text(overlay, "RELOADING", {px0, py0 + 34.0f}, 1.8f, {1.0f, 0.8f, 0.4f, 0.9f});
    }
  }

  // The red flash when hit; the end of the mission across the middle.
  if (me.hurtFlash > 0.0f) hud::rect(overlay, {0.0f, 0.0f}, screen, {0.5f, 0.02f, 0.02f, std::min(0.5f, me.hurtFlash * 0.4f)});
  if (world_->complete() || world_->failed()) {
    const bool won = world_->complete();
    hud::rect(overlay, {0.0f, 0.0f}, screen, won ? glm::vec4(0.15f, 0.5f, 0.3f, 0.18f) : glm::vec4(0.5f, 0.1f, 0.1f, 0.22f));
    const glm::vec4 banner = won ? glm::vec4(0.6f, 1.0f, 0.75f, 0.98f) : glm::vec4(1.0f, 0.55f, 0.5f, 0.98f);
    hud::rect(overlay, {0.0f, c.y - 46.0f}, {W, 92.0f}, {0.0f, 0.0f, 0.0f, 0.5f});
    hud::textCentred(overlay, won ? "MISSION COMPLETE" : "MISSION FAILED", c.x, c.y - 28.0f, 5.0f, banner);
    if (me.xp > 0) hud::textCentred(overlay, std::format("+{} XP", me.xp), c.x, c.y + 18.0f, 2.4f, {0.62f, 0.88f, 1.0f, 0.98f});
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
