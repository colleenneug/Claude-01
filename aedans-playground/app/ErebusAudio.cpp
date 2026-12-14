// =============================================================================
//  ErebusAudio.cpp — see ErebusAudio.h.
// =============================================================================

#include "ErebusAudio.h"

#include "playground/core/Log.h"

#include <cmath>
#include <memory>

namespace playground::app {

namespace erebus = game::erebus;

ErebusAudio* ErebusAudio::get(audio::AudioEngine* engine) {
  if (engine == nullptr) return nullptr;
  // One per engine (the app has one, for its whole life).
  static audio::AudioEngine* owner = nullptr;
  static std::unique_ptr<ErebusAudio> made;
  if (owner != engine) {
    made.reset(new ErebusAudio(*engine));
    owner = engine;
  }
  return made.get();
}

ErebusAudio::ErebusAudio(audio::AudioEngine& engine) : engine_(engine) {
  usize made = 0;
  for (usize i = 0; i < clips_.size(); ++i) {
    const auto s = static_cast<erebus::Sfx>(i);
    auto id = engine_.addClip(erebus::sound(s), 1, erebus::kSoundRate, erebus::sfxName(s));
    if (id) {
      clips_[i] = *id;
      ++made;
    } else {
      log::warn(log::Category::Game, "no \"{}\" sound: {}", erebus::sfxName(s), id.error().message);
    }
  }
  for (usize i = 0; i < loopClips_.size(); ++i) {
    auto id = engine_.addClip(erebus::loopSound(static_cast<erebus::Loop>(i)), 1, erebus::kSoundRate, "erebus loop");
    if (id) loopClips_[i] = *id;
  }
  log::info(log::Category::Game, "erebus sounds: {} effects and {} loops synthesised", made, loopClips_.size());
}

void ErebusAudio::play(erebus::Sfx s, f32 volume, f32 pitch) {
  const auto i = static_cast<usize>(s);
  if (i >= clips_.size()) return;
  ++plays_;
  ++perSound_[i];
  if (!clips_[i].valid()) return;
  (void)engine_.play(clips_[i], {.volume = volume, .pitch = pitch, .spatial = false});
}

void ErebusAudio::playAt(erebus::Sfx s, glm::vec3 at, f32 volume, f32 pitch) {
  const auto i = static_cast<usize>(s);
  if (i >= clips_.size()) return;
  ++plays_;
  ++perSound_[i];
  if (!clips_[i].valid()) return;
  (void)engine_.play(clips_[i], {.volume = volume, .pitch = pitch, .spatial = true, .position = at,
                                 .minDistance = 2.0f, .maxDistance = 80.0f});
}

void ErebusAudio::setLoop(erebus::Loop l, f32 volume) {
  const auto i = static_cast<usize>(l);
  if (i >= loops_.size() || !loopClips_[i].valid()) return;
  if (!loops_[i].valid() || !engine_.playing(loops_[i])) {
    if (volume <= 0.0f) return;
    auto voice = engine_.play(loopClips_[i], {.volume = volume, .loop = true, .spatial = false});
    if (voice) loops_[i] = *voice;
    loopVolume_[i] = volume;
    return;
  }
  if (std::abs(loopVolume_[i] - volume) > 1e-3f) {
    engine_.setVoiceVolume(loops_[i], volume);
    loopVolume_[i] = volume;
  }
}

void ErebusAudio::stopLoops() {
  for (usize i = 0; i < loops_.size(); ++i) {
    if (loops_[i].valid()) engine_.stop(loops_[i]);
    loops_[i] = {};
    loopVolume_[i] = 0.0f;
  }
}

void ErebusAudio::setListener(glm::vec3 position, glm::vec3 forward) {
  engine_.setListener({.position = position, .forward = forward});
}

}  // namespace playground::app
