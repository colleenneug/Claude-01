// =============================================================================
//  Particles.cpp — emitters, the fixed-step simulation and extraction
//  (engine/Particles.h).
// =============================================================================

#include "playground/engine/Particles.h"

#include <algorithm>
#include <cmath>
#include <numbers>

#include <glm/common.hpp>
#include <glm/geometric.hpp>

namespace playground::engine {
namespace {

constexpr f32 kTwoPi = 2.0f * std::numbers::pi_v<f32>;

f32 smoothstep(f32 edge0, f32 edge1, f32 x) noexcept {
  const f32 t = std::clamp((x - edge0) / (edge1 - edge0), 0.0f, 1.0f);
  return t * t * (3.0f - 2.0f * t);
}

// A position wrapped into the cube of side `extent` centred on `centre`.
glm::vec3 wrapInto(glm::vec3 position, glm::vec3 centre, f32 extent) noexcept {
  const glm::vec3 half(extent * 0.5f);
  const glm::vec3 shifted = position - centre + half;
  return centre + shifted - extent * glm::floor(shifted / extent) - half;
}

}  // namespace

ParticleSystem::ParticleSystem(u64 seed) noexcept : state_(seed) {}

// SplitMix64: tiny, fast, and the same numbers on every platform.
f32 ParticleSystem::random() noexcept {
  u64 z = (state_ += 0x9e3779b97f4a7c15ull);
  z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull;
  z = (z ^ (z >> 27)) * 0x94d049bb133111ebull;
  z ^= z >> 31;
  return static_cast<f32>(z >> 40) * (1.0f / 16777216.0f);  // 24 bits: exact in a float
}

f32 ParticleSystem::signedRandom() noexcept { return random() * 2.0f - 1.0f; }

glm::vec3 ParticleSystem::randomDirection() noexcept {
  // Uniform on the sphere: a uniform height and a uniform angle round it.
  const f32 y = signedRandom();
  const f32 angle = random() * kTwoPi;
  const f32 r = std::sqrt(std::max(0.0f, 1.0f - y * y));
  return {r * std::cos(angle), y, r * std::sin(angle)};
}

EmitterId ParticleSystem::addEmitter(const ParticleEmitterDesc& desc) {
  usize slot = 0;
  while (slot < emitters_.size() && emitters_[slot].alive) ++slot;
  if (slot == emitters_.size()) emitters_.emplace_back();
  Emitter& emitter = emitters_[slot];
  emitter.desc = desc;
  emitter.particles.clear();
  emitter.particles.reserve(std::min<u32>(desc.maxParticles, 4096));
  emitter.spawnDebt = 0.0f;
  emitter.alive = true;
  ++emitter.generation;
  // Motes start with the air already full: every one of them, anywhere in the box.
  if (desc.wrapExtent > 0.0f) {
    for (u32 i = 0; i < desc.maxParticles; ++i) {
      const glm::vec3 offset{signedRandom(), signedRandom(), signedRandom()};
      emitter.particles.push_back({.position = desc.position + offset * (desc.wrapExtent * 0.5f),
                                   .velocity = desc.velocity, .age = 0.0f, .lifetime = -1.0f, .phase = random()});
    }
  }
  return {.index = static_cast<u32>(slot), .generation = emitter.generation};
}

ParticleSystem::Emitter* ParticleSystem::find(EmitterId id) noexcept {
  if (id.index >= emitters_.size()) return nullptr;
  Emitter& emitter = emitters_[id.index];
  return emitter.alive && emitter.generation == id.generation ? &emitter : nullptr;
}

const ParticleSystem::Emitter* ParticleSystem::find(EmitterId id) const noexcept {
  return const_cast<ParticleSystem*>(this)->find(id);
}

void ParticleSystem::removeEmitter(EmitterId id) noexcept {
  if (Emitter* emitter = find(id)) {
    emitter->alive = false;
    emitter->particles.clear();
  }
}

bool ParticleSystem::contains(EmitterId id) const noexcept { return find(id) != nullptr; }

void ParticleSystem::setPosition(EmitterId id, glm::vec3 position) noexcept {
  if (Emitter* emitter = find(id)) emitter->desc.position = position;
}

void ParticleSystem::setRate(EmitterId id, f32 particlesPerSecond) noexcept {
  if (Emitter* emitter = find(id)) emitter->desc.rate = std::max(particlesPerSecond, 0.0f);
}

void ParticleSystem::burst(EmitterId id, u32 count) {
  if (Emitter* emitter = find(id)) {
    for (u32 i = 0; i < count; ++i) spawn(*emitter, emitter->desc.position);
  }
}

void ParticleSystem::burst(EmitterId id, u32 count, glm::vec3 at) {
  if (Emitter* emitter = find(id)) {
    for (u32 i = 0; i < count; ++i) spawn(*emitter, at);
  }
}

void ParticleSystem::spawn(Emitter& emitter, glm::vec3 origin) {
  const ParticleEmitterDesc& d = emitter.desc;
  if (emitter.particles.size() >= d.maxParticles) return;
  const glm::vec3 offset = glm::vec3(signedRandom(), signedRandom(), signedRandom()) * d.spawnExtent;
  const f32 jitter = std::clamp(d.lifetimeJitter, 0.0f, 1.0f);
  const f32 lifetime = std::max(d.lifetime * (1.0f + jitter * signedRandom()), 1e-3f);
  const glm::vec3 velocity = d.velocity + randomDirection() * (d.spreadSpeed * random());
  emitter.particles.push_back({.position = origin + offset, .velocity = velocity, .age = 0.0f,
                               .lifetime = d.wrapExtent > 0.0f ? -1.0f : lifetime, .phase = random()});
}

void ParticleSystem::update(f32 deltaSeconds) {
  if (deltaSeconds <= 0.0f) return;
  time_ += deltaSeconds;
  for (Emitter& emitter : emitters_) {
    if (!emitter.alive) continue;
    const ParticleEmitterDesc& d = emitter.desc;
    const f32 damping = 1.0f / (1.0f + std::max(d.drag, 0.0f) * deltaSeconds);
    std::vector<Particle>& list = emitter.particles;
    for (usize i = 0; i < list.size();) {
      Particle& p = list[i];
      p.age += deltaSeconds;
      if (p.lifetime >= 0.0f && p.age >= p.lifetime) {
        p = list.back();  // order does not matter: swap with the last and drop it
        list.pop_back();
        continue;
      }
      p.velocity = (p.velocity + d.acceleration * deltaSeconds) * damping;
      p.position += p.velocity * deltaSeconds;
      if (d.wrapExtent > 0.0f) p.position = wrapInto(p.position, d.position, d.wrapExtent);
      ++i;
    }
    if (d.rate > 0.0f) {
      emitter.spawnDebt += d.rate * deltaSeconds;
      const auto due = static_cast<u32>(emitter.spawnDebt);
      emitter.spawnDebt -= static_cast<f32>(due);
      for (u32 n = 0; n < due; ++n) spawn(emitter, d.position);
    }
  }
}

void ParticleSystem::extract(std::vector<render::ParticleInstance>& out) const {
  const auto time = static_cast<f32>(time_);
  for (const Emitter& emitter : emitters_) {
    if (!emitter.alive) continue;
    const ParticleEmitterDesc& d = emitter.desc;
    for (const Particle& p : emitter.particles) {
      const f32 t = p.lifetime > 0.0f ? std::clamp(p.age / p.lifetime, 0.0f, 1.0f) : 0.0f;
      glm::vec4 colour = glm::mix(d.startColour, d.endColour, t);
      f32 fade = 1.0f;
      if (d.fadeIn > 0.0f) fade = std::min(fade, t / d.fadeIn);
      if (d.fadeOut > 0.0f) fade = std::min(fade, (1.0f - t) / d.fadeOut);
      glm::vec3 position = p.position;
      if (d.wrapExtent > 0.0f) {
        // Erebus Cradle's sway (motes.vert), then fade out toward the box's
        // faces so a mote wrapping round is never seen to pop.
        const f32 s = p.phase * kTwoPi;
        position += glm::vec3(std::sin(time * 0.13f + s), std::sin(time * 0.09f + s * 0.5f) * 0.6f,
                              std::cos(time * 0.11f + s * 0.82f)) * d.sway;
        position = wrapInto(position, d.position, d.wrapExtent);
        const f32 edge = glm::length(position - d.position) / (d.wrapExtent * 0.5f);
        fade = std::min(fade, 1.0f - smoothstep(0.72f, 1.0f, edge));
      }
      fade = std::clamp(fade, 0.0f, 1.0f);
      if (fade <= 0.0f) continue;
      colour *= fade;
      out.push_back({.position = position,
                     .size = std::max(glm::mix(d.startSize, d.endSize, t), 0.0f),
                     .colour = colour,
                     .stretch = p.velocity * d.stretch});
    }
  }
}

usize ParticleSystem::liveCount() const noexcept {
  usize total = 0;
  for (const Emitter& emitter : emitters_) total += emitter.alive ? emitter.particles.size() : 0;
  return total;
}

usize ParticleSystem::liveCount(EmitterId id) const noexcept {
  const Emitter* emitter = find(id);
  return emitter != nullptr ? emitter->particles.size() : 0;
}

namespace particles {

ParticleEmitterDesc dustMotes(u32 count, f32 boxSize) {
  return {.maxParticles = count, .startSize = 0.025f, .endSize = 0.025f,
          .startColour = {0.9f, 0.8f, 0.65f, 0.0f}, .endColour = {0.9f, 0.8f, 0.65f, 0.0f},
          .wrapExtent = boxSize, .sway = 0.7f};
}

ParticleEmitterDesc sparks() {
  return {.maxParticles = 512, .lifetime = 0.45f, .lifetimeJitter = 0.5f, .velocity = {0.0f, 1.5f, 0.0f},
          .spreadSpeed = 6.0f, .acceleration = {0.0f, -9.81f, 0.0f}, .drag = 0.8f,
          .startSize = 0.03f, .endSize = 0.01f,
          .startColour = {8.0f, 4.5f, 1.6f, 0.0f}, .endColour = {3.0f, 0.6f, 0.1f, 0.0f},
          .fadeOut = 0.3f, .stretch = 0.035f};
}

ParticleEmitterDesc impactPuff() {
  return {.spawnExtent = glm::vec3(0.05f), .maxParticles = 256, .lifetime = 0.9f, .lifetimeJitter = 0.3f,
          .velocity = {0.0f, 0.6f, 0.0f}, .spreadSpeed = 1.2f, .acceleration = {0.0f, -0.4f, 0.0f}, .drag = 2.5f,
          .startSize = 0.12f, .endSize = 0.6f,
          .startColour = {0.5f, 0.45f, 0.4f, 0.5f}, .endColour = {0.35f, 0.32f, 0.3f, 0.0f},
          .fadeIn = 0.05f, .fadeOut = 0.6f};
}

}  // namespace particles
}  // namespace playground::engine
