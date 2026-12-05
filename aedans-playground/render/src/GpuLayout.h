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
#include "playground/render/Resources.h"

#include <algorithm>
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
};
static_assert(offsetof(MeshDrawGpu, normalMatrix) == 64);
static_assert(offsetof(MeshDrawGpu, baseColourFactor) == 128);
static_assert(offsetof(MeshDrawGpu, factors) == 144);
static_assert(offsetof(MeshDrawGpu, textures) == 160);
static_assert(offsetof(MeshDrawGpu, emissive) == 176);
static_assert(offsetof(MeshDrawGpu, surface) == 192);
static_assert(offsetof(MeshDrawGpu, secondaryColour) == 208);
static_assert(sizeof(MeshDrawGpu) == 224);

// Must match the uniform block (set 0, binding 0) in shaders/frame.glsl (std140).
// sprite.vert declares only the first member, which is allowed.
struct FrameUniforms {
  glm::mat4 viewProjection;         // world -> clip, reverse-Z
  glm::mat4 inverseViewProjection;  // clip -> world (the sky)
  glm::mat4 lightViewProjection;    // world -> the sun's shadow map
  glm::vec4 cameraPosition;
  glm::vec4 sunDirection;           // normalised
  glm::vec4 sunColour;              // colour x intensity
  glm::vec4 ambient;
  glm::vec4 environment;            // intensity, last specular mip, unused, unused
  glm::vec4 shadow;                 // on (0/1), normal offset (world units), strength, one texel (uv)
  glm::vec4 fogColour;              // rgb colour, w on (0/1)
  glm::vec4 fogShape;               // x density, y height falloff, z base height, w start distance
  glm::vec4 fogInscatter;           // rgb sun colour x inscatter, w end distance (0 = none)
};
static_assert(offsetof(FrameUniforms, cameraPosition) == 192);
static_assert(offsetof(FrameUniforms, fogColour) == 288);
static_assert(sizeof(FrameUniforms) == 336);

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
