#pragma once
// =============================================================================
//  ErebusAudio.h — Erebus Cradle's sounds (game/erebus/Sounds.h) on the
//  engine's mixer: every effect a clip, made once per audio engine; fired
//  flat or from a place in the world; and the loops (the ship's engine, the
//  station's hum, the heartbeat) started once and steered by volume.
//  Everything is a no-op without an audio engine.
// =============================================================================

#include "playground/audio/AudioEngine.h"
#include "playground/game/erebus/Sounds.h"

#include <array>

#include <glm/vec3.hpp>

namespace playground::app {

class ErebusAudio {
 public:
  // The one for `engine` (null: none, and every call does nothing).
  [[nodiscard]] static ErebusAudio* get(audio::AudioEngine* engine);

  void play(game::erebus::Sfx s, f32 volume = 1.0f, f32 pitch = 1.0f);
  void playAt(game::erebus::Sfx s, glm::vec3 at, f32 volume = 1.0f, f32 pitch = 1.0f);
  // A loop at volume 0 is silent; it starts the first time it is asked for.
  void setLoop(game::erebus::Loop l, f32 volume);
  void stopLoops();
  void setListener(glm::vec3 position, glm::vec3 forward);
  [[nodiscard]] u32 plays() const noexcept { return plays_; }
  [[nodiscard]] u32 plays(game::erebus::Sfx s) const noexcept { return perSound_[static_cast<usize>(s)]; }

 private:
  explicit ErebusAudio(audio::AudioEngine& engine);
  audio::AudioEngine& engine_;
  std::array<audio::ClipId, static_cast<usize>(game::erebus::Sfx::Count)> clips_{};
  std::array<audio::ClipId, static_cast<usize>(game::erebus::Loop::Count)> loopClips_{};
  std::array<audio::VoiceId, static_cast<usize>(game::erebus::Loop::Count)> loops_{};
  std::array<f32, static_cast<usize>(game::erebus::Loop::Count)> loopVolume_{};
  std::array<u32, static_cast<usize>(game::erebus::Sfx::Count)> perSound_{};
  u32 plays_ = 0;
};

}  // namespace playground::app
