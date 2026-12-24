#pragma once
// =============================================================================
//  GpuLayout.h — the per-draw and per-frame data the 3D shaders read, as C++
//  structs laid out byte for byte like their GLSL twins, and the small pure
//  functions that fill the material and fog parts.
//
//  Private to render/ (and its white-box tests, which check the packing
//  without a GPU). The static_asserts turn any drift between C++ and GLSL
//  into a build error rather than garbled pictures.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/render/Fog.h"
#include "playground/render/FrameData.h"
#include "playground/render/Overlay.h"
#include "playground/render/Resources.h"
#include "playground/render/Shadow.h"

#include <algorithm>
#include <array>
#include <cstddef>

#include <glm/mat4x4.hpp>
#include <glm/vec4.hpp>

namespace playground::render {

// Must match `struct MeshDraw` in shaders/mesh_common.glsl (std430).
struct MeshDrawGpu {
  glm::mat4 model;
  glm::mat4 normalMatrix;  // a mat3 in a mat4: std430 would pad a mat3's columns anyway
  glm::vec4 baseColourFactor;
  glm::vec4 factors;    // metallic, roughness, normal scale, unused
  glm::uvec4 textures;  // bindless slots: base colour, normal, metallic-roughness, emissive
  glm::vec4 emissive;   // rgb: emissive factor
  glm::vec4 surface;    // x MaterialType (as a float), y wear, z cap extent, w anisotropy
  glm::vec4 secondaryColour;  // rgb: Planet's continents
  // A skinned mesh: x, y the address of its SkinVertex[] (low, high 32
  // bits), z, w the address of its joint palette (mat4[]). All 0: not skinned.
  glm::uvec4 skin;
};
static_assert(offsetof(MeshDrawGpu, normalMatrix) == 64);
static_assert(offsetof(MeshDrawGpu, baseColourFactor) == 128);
static_assert(offsetof(MeshDrawGpu, factors) == 144);
static_assert(offsetof(MeshDrawGpu, textures) == 160);
static_assert(offsetof(MeshDrawGpu, emissive) == 176);
static_assert(offsetof(MeshDrawGpu, surface) == 192);
static_assert(offsetof(MeshDrawGpu, secondaryColour) == 208);
static_assert(offsetof(MeshDrawGpu, skin) == 224);
static_assert(sizeof(MeshDrawGpu) == 240);

// Must match the uniform block (set 0, binding 0) in shaders/frame.glsl (std140).
// sprite.vert declares only the first member, which is allowed.
struct FrameUniforms {
  glm::mat4 viewProjection;         // world -> clip, reverse-Z
  glm::mat4 inverseViewProjection;  // clip -> world (the sky)
  std::array<glm::mat4, kMaxShadowCascades> shadowViewProjection;  // world -> each cascade's shadow map
  glm::vec4 cameraPosition;
  glm::vec4 cameraForward;          // the view's axes (render/Shadow.h ViewFrustum): depth, billboards
  glm::vec4 cameraRight;
  glm::vec4 cameraUp;
  glm::vec4 sunDirection;           // normalised
  glm::vec4 sunColour;              // colour x intensity
  glm::vec4 ambient;
  glm::vec4 environment;            // intensity, last specular mip, point light count, unused
  glm::vec4 shadow;                 // on (0/1), cascade count, strength, one texel (uv)
  glm::vec4 cascadeSplits;          // xyz: depth where cascades 0, 1, 2 end; w: blend width (metres)
  glm::vec4 cascadeOffset;          // xyz: normal offset per cascade (world units)
  glm::vec4 fogColour;              // rgb colour, w on (0/1)
  glm::vec4 fogShape;               // x density, y height falloff, z base height, w start distance
  glm::vec4 fogInscatter;           // rgb sun colour x inscatter, w end distance (0 = none)
};
static_assert(offsetof(FrameUniforms, shadowViewProjection) == 128);
static_assert(offsetof(FrameUniforms, cameraPosition) == 320);
static_assert(offsetof(FrameUniforms, environment) == 432);
static_assert(offsetof(FrameUniforms, fogColour) == 496);
static_assert(sizeof(FrameUniforms) == 544);

// How many point lights one frame may have (FrameData::pointLights): each
// frame in flight owns a storage buffer this size (set 0, binding 1).
inline constexpr u32 kMaxPointLights = 256;

// The HDR image's alpha is each pixel's view depth (depth of field reads
// it); the sky, and wherever nothing is drawn, are this far. Must match
// kSkyDepth in shaders/frame.glsl.
inline constexpr f32 kSkyDepth = 65000.0f;

// Must match `struct PointLight` in shaders/frame.glsl (std430).
struct PointLightGpu {
  glm::vec4 positionRange;  // xyz position, w range
  glm::vec4 radiance;       // rgb colour x intensity
};
static_assert(sizeof(PointLightGpu) == 32);

// Negative colours or intensities would subtract light; a range of 0 would
// divide by zero: clamped here, once per light, not per pixel.
[[nodiscard]] inline PointLightGpu packPointLight(const PointLight& light) noexcept {
  return {.positionRange = glm::vec4(light.position, std::max(light.range, 0.01f)),
          .radiance = glm::vec4(glm::max(light.colour, glm::vec3(0.0f)) * std::max(light.intensity, 0.0f), 0.0f)};
}

// Must match `struct Particle` in shaders/particle.vert (std430).
struct ParticleGpu {
  glm::vec4 positionSize;  // xyz position, w size (diameter)
  glm::vec4 colour;        // rgb linear light, a opacity (0 added light .. 1 covers)
  glm::vec4 stretch;       // xyz streak vector, w unused
};
static_assert(sizeof(ParticleGpu) == 48);

[[nodiscard]] inline ParticleGpu packParticle(const ParticleInstance& particle) noexcept {
  return {.positionSize = glm::vec4(particle.position, std::max(particle.size, 0.0f)),
          .colour = glm::vec4(glm::max(glm::vec3(particle.colour), glm::vec3(0.0f)),
                              std::clamp(particle.colour.a, 0.0f, 1.0f)),
          .stretch = glm::vec4(particle.stretch, 0.0f)};
}

// Must match `struct Rect` in shaders/overlay.vert (std430).
struct OverlayRectGpu {
  glm::vec4 rect;    // x, y (top-left, pixels), width, height
  glm::vec4 colour;  // sRGB, straight alpha, 0..1
};
static_assert(sizeof(OverlayRectGpu) == 32);

[[nodiscard]] inline OverlayRectGpu packOverlayRect(const OverlayRect& rect) noexcept {
  return {.rect = {rect.position, glm::max(rect.size, glm::vec2(0.0f))},
          .colour = glm::clamp(rect.colour, glm::vec4(0.0f), glm::vec4(1.0f))};
}

// The shadow part of FrameUniforms: the cascades' matrices, which cascade
// covers which depths, and each one's normal offset (in its own texels).
struct ShadowGpu {
  std::array<glm::mat4, kMaxShadowCascades> viewProjection{glm::mat4(1.0f), glm::mat4(1.0f), glm::mat4(1.0f)};
  glm::vec4 shadow{0.0f};
  glm::vec4 splits{0.0f};
  glm::vec4 offset{0.0f};
};

// `cascades.count` 1: a single map (whatever framed it), used at every
// depth. Unused cascades repeat the last one's matrix (never sampled).
[[nodiscard]] inline ShadowGpu packShadows(const ShadowSettings& settings, const CascadedShadows& cascades,
                                           u32 mapSize) noexcept {
  ShadowGpu out;
  const u32 count = std::clamp(cascades.count, 1u, kMaxShadowCascades);
  out.shadow = {1.0f, static_cast<f32>(count), std::clamp(settings.strength, 0.0f, 1.0f),
                1.0f / static_cast<f32>(std::max(mapSize, 1u))};
  for (u32 i = 0; i < kMaxShadowCascades; ++i) {
    const ShadowProjection& cascade = cascades.cascades[std::min(i, count - 1)];
    out.viewProjection[i] = cascade.viewProjection;
    out.offset[static_cast<int>(i)] = std::max(settings.normalOffset, 0.0f) * cascade.texelWorldSize;
    out.splits[static_cast<int>(i)] = cascades.splits[std::min(i + 1, count)];
  }
  out.splits.w = std::max(settings.cascadeFade, 0.01f);  // > 0: the shader's smoothsteps need a width
  return out;
}

// The procedural-surface part of a MeshDrawGpu. Parameters are clamped to
// the ranges Erebus Cradle uses them in, so an editor slider pushed too far
// cannot make the shader produce negative colours or NaNs.
struct SurfaceGpu {
  glm::vec4 surface;
  glm::vec4 secondaryColour;
};

[[nodiscard]] inline SurfaceGpu packSurface(const Material& material) noexcept {
  return {
      .surface = {static_cast<f32>(material.type), std::clamp(material.wear, 0.0f, 1.6f),
                  std::clamp(material.capExtent, 0.0f, 1.0f), std::clamp(material.anisotropy, 0.0f, 1.0f)},
      .secondaryColour = glm::vec4(glm::max(material.secondaryColour, glm::vec3(0.0f)), 0.0f),
  };
}

// The fog part of FrameUniforms (render/Fog.h). Off: all zero, and the
// shader skips it. The sun's glow uses the sun's colour, not its intensity
// (as Erebus Cradle does): a brighter sun does not make the haze glow more.
struct FogGpu {
  glm::vec4 colour;
  glm::vec4 shape;
  glm::vec4 inscatter;
};

[[nodiscard]] inline FogGpu packFog(const FogSettings& fog, const DirectionalLight& sun) noexcept {
  if (!fog.enabled) return {};
  const f32 start = std::max(fog.startDistance, 0.0f);
  return {
      .colour = glm::vec4(glm::max(fog.colour, glm::vec3(0.0f)), 1.0f),
      .shape = {std::max(fog.density, 0.0f), std::max(fog.heightFalloff, 0.0f), fog.baseHeight, start},
      .inscatter = glm::vec4(glm::max(sun.colour, glm::vec3(0.0f)) * std::max(fog.sunInscatter, 0.0f),
                             fog.endDistance > start ? fog.endDistance : 0.0f),
  };
}

}  // namespace playground::render
