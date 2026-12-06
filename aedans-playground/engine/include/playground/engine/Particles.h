#pragma once
// =============================================================================
//  playground/engine/Particles.h — a small particle system: dust motes,
//  sparks, weapon impacts.
//
//  Simulated on the CPU in the fixed step (deterministic for a given seed:
//  its own random generator, no wall clock), drawn by the renderer as
//  instanced glowing discs or streaks (render::ParticleInstance, one draw
//  for every particle on screen).
//
//  An EMITTER is a recipe (ParticleEmitterDesc) and a place. It makes
//  particles continuously (`rate` per second) and/or in bursts (burst()).
//  Each particle is born somewhere in the emitter's box, with a velocity
//  (the base velocity plus a random spread), lives `lifetime` seconds
//  (+/- jitter), falls with `acceleration` (gravity), slows with `drag`,
//  and blends its size and colour from start to end over its life.
//
//  DUST MOTES (wrapExtent > 0): particles that never die. They drift (a
//  slow sway, Erebus Cradle's motes.vert) and are wrapped into a box of
//  that size around the emitter, so with the emitter kept on the camera
//  (setPosition each step) the air is always full of dust that parallaxes
//  as you move, and a mote you walk past reappears ahead.
//
//  The presets below are Erebus Cradle's look: its dust, its sparks
//  (Game.cpp: short-lived, gravity, streaked), and an impact puff.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/render/FrameData.h"

#include <vector>

#include <glm/vec3.hpp>
#include <glm/vec4.hpp>

namespace playground::engine {

struct ParticleEmitterDesc {
  glm::vec3 position{0.0f};
  glm::vec3 spawnExtent{0.0f};      // half-size of the box particles are born in (0: a point)
  f32 rate = 0.0f;                  // particles per second; 0: bursts only
  u32 maxParticles = 1024;          // alive at once; more are not born

  f32 lifetime = 1.0f;              // seconds
  f32 lifetimeJitter = 0.0f;        // 0..1: each lives lifetime * (1 +/- jitter)
  glm::vec3 velocity{0.0f};         // metres per second, at birth
  f32 spreadSpeed = 0.0f;           // plus a random direction at up to this speed
  glm::vec3 acceleration{0.0f};     // gravity is {0, -9.81, 0}
  f32 drag = 0.0f;                  // per second: velocity *= 1 / (1 + drag * dt)

  f32 startSize = 0.1f;             // diameter, metres
  f32 endSize = 0.1f;
  glm::vec4 startColour{1.0f, 1.0f, 1.0f, 0.0f};  // rgb linear light (above 1 blooms), a opacity
  glm::vec4 endColour{1.0f, 1.0f, 1.0f, 0.0f};
  f32 fadeIn = 0.0f;                // fraction of life spent fading in from black (0..1)
  f32 fadeOut = 0.0f;               // fraction of life spent fading out to black
  f32 stretch = 0.0f;               // streak length per metre-per-second of speed (sparks)

  // Motes: > 0 makes particles immortal, swaying, and wrapped into a cube
  // this wide round the emitter.
  f32 wrapExtent = 0.0f;
  f32 sway = 0.0f;                  // metres the motes drift back and forth
};

struct EmitterId {
  u32 index = ~0u;
  u32 generation = 0;
  friend bool operator==(EmitterId, EmitterId) = default;
};

class ParticleSystem {
 public:
  explicit ParticleSystem(u64 seed = 0x5eed) noexcept;

  EmitterId addEmitter(const ParticleEmitterDesc& desc);
  // Its particles go with it. A stale id is ignored.
  void removeEmitter(EmitterId id) noexcept;
  [[nodiscard]] bool contains(EmitterId id) const noexcept;
  void setPosition(EmitterId id, glm::vec3 position) noexcept;
  void setRate(EmitterId id, f32 particlesPerSecond) noexcept;
  // `count` particles at once (as many as fit under maxParticles), at the
  // emitter's position, or at `at` when given (an impact point).
  void burst(EmitterId id, u32 count);
  void burst(EmitterId id, u32 count, glm::vec3 at);

  // Ages, moves and births everything by `deltaSeconds` (the fixed step).
  void update(f32 deltaSeconds);
  // Appends every live particle, as drawn.
  void extract(std::vector<render::ParticleInstance>& out) const;

  [[nodiscard]] usize liveCount() const noexcept;
  [[nodiscard]] usize liveCount(EmitterId id) const noexcept;
  [[nodiscard]] f64 time() const noexcept { return time_; }

 private:
  struct Particle {
    glm::vec3 position;
    glm::vec3 velocity;
    f32 age;
    f32 lifetime;  // < 0: immortal (motes)
    f32 phase;     // 0..1, per particle: sway timing
  };
  struct Emitter {
    ParticleEmitterDesc desc;
    std::vector<Particle> particles;
    f32 spawnDebt = 0.0f;  // fractional particles owed by `rate`
    u32 generation = 0;
    bool alive = false;
  };

  [[nodiscard]] Emitter* find(EmitterId id) noexcept;
  [[nodiscard]] const Emitter* find(EmitterId id) const noexcept;
  void spawn(Emitter& emitter, glm::vec3 origin);
  [[nodiscard]] f32 random() noexcept;          // [0, 1)
  [[nodiscard]] f32 signedRandom() noexcept;    // [-1, 1)
  [[nodiscard]] glm::vec3 randomDirection() noexcept;

  std::vector<Emitter> emitters_;
  u64 state_;
  f64 time_ = 0.0;
};

namespace particles {

// Erebus Cradle's dust: a few hundred faint motes in a 14 m box round the
// camera, drifting, glowing warm in the light.
[[nodiscard]] ParticleEmitterDesc dustMotes(u32 count = 400, f32 boxSize = 14.0f);
// A spray of sparks: hot, fast, streaked, falling, gone in a fraction of a
// second. Use with burst().
[[nodiscard]] ParticleEmitterDesc sparks();
// A weapon impact: a soft puff of dust (covers what is behind) plus a
// brief flash; pair with sparks() for metal.
[[nodiscard]] ParticleEmitterDesc impactPuff();

}  // namespace particles
}  // namespace playground::engine
