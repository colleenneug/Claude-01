#pragma once
// =============================================================================
//  playground/render/Shadow.h — where the sun's shadow map looks (no Vulkan).
//
//  A SHADOW MAP is a depth image rendered from the light: each texel holds
//  how far the light reaches along its ray before hitting something. A
//  pixel is in shadow when it is farther from the light than that.
//
//  The sun is far away, so its rays are parallel: the map is an
//  ORTHOGRAPHIC view along the light's direction. directionalShadowMatrix
//  frames it around the scene:
//    - a bounding SPHERE of the scene, not a tight box: its size does not
//      change as objects turn, so neither does the texel size;
//    - its centre is SNAPPED to whole texels across the map: as things
//      move, the map slides in whole-texel steps, and shadow edges do not
//      shimmer;
//    - depth runs across the sphere's diameter, REVERSE-Z like the main
//      camera: 1 nearest the light, 0 farthest.
//
//  CASCADES (cascadedShadowMatrices; Erebus Cradle's CascadedShadowMap):
//  one map over a whole large level spends centimetres per texel and gives
//  a low sun staircase edges. Instead the camera's view, out to a maximum
//  distance, is cut into 2 or 3 slices by depth, and each slice gets its
//  own map fitted round it (same sphere and snapping as above), so the
//  near map resolves a boot heel while the far one covers a hillside:
//    - split distances blend logarithmic (detail where you look closely)
//      and uniform (even far coverage) by `lambda`;
//    - each map's depth range is stretched toward the sun to take in every
//      caster (`casters`), so a tall tower outside the slice still shadows it.
// =============================================================================

#include "playground/core/Types.h"

#include <array>

#include <glm/mat4x4.hpp>
#include <glm/vec3.hpp>

namespace playground::render {

// An axis-aligned bounding box. Empty when min > max (nothing added yet).
struct Aabb {
  glm::vec3 min{1e30f};
  glm::vec3 max{-1e30f};

  [[nodiscard]] bool empty() const noexcept { return min.x > max.x; }
  [[nodiscard]] glm::vec3 centre() const noexcept { return 0.5f * (min + max); }
  [[nodiscard]] glm::vec3 size() const noexcept { return empty() ? glm::vec3(0.0f) : max - min; }
  void add(glm::vec3 point) noexcept;
  void add(const Aabb& other) noexcept;
  // The box around this box after `transform` (its eight corners).
  [[nodiscard]] Aabb transformed(const glm::mat4& transform) const noexcept;
};

struct ShadowProjection {
  glm::mat4 viewProjection{1.0f};  // world -> light clip space (x, y in [-1, 1], depth 1 near .. 0 far)
  f32 texelWorldSize = 0.0f;       // one shadow-map texel, in world units (for normal-offset bias)
};

// `lightDirection`: the way the light travels. `bounds`: what must be in
// the map (an empty box is treated as a unit sphere at the origin).
// `mapSize`: the map's width and height in texels.
[[nodiscard]] ShadowProjection directionalShadowMatrix(glm::vec3 lightDirection, const Aabb& bounds,
                                                       u32 mapSize) noexcept;

// The camera, recovered from its inverse view-projection (reverse-Z; any
// projection): its axes, and how far ahead its near and far planes are.
// "Depth" here and in the shaders is distance along `forward` from `eye`.
struct ViewFrustum {
  glm::vec3 eye{0.0f};
  glm::vec3 forward{0.0f, 0.0f, -1.0f};
  glm::vec3 right{1.0f, 0.0f, 0.0f};
  glm::vec3 up{0.0f, 1.0f, 0.0f};
  f32 nearDepth = 0.0f;
  f32 farDepth = 0.0f;  // +infinity for an infinite far plane
  // The four corners of the near plane (ndc depth 1) and a direction along
  // each corner's ray, away from the eye (both world space).
  std::array<glm::vec3, 4> nearCorners{};
  std::array<glm::vec3, 4> cornerDirections{};

  // The corners of the slice of the view between depths `from` and `to`.
  [[nodiscard]] std::array<glm::vec3, 8> slice(f32 from, f32 to) const noexcept;
};

[[nodiscard]] ViewFrustum viewFrustum(const glm::mat4& inverseViewProjection, glm::vec3 eye) noexcept;

inline constexpr u32 kMaxShadowCascades = 3;

struct CascadedShadows {
  u32 count = 0;
  std::array<ShadowProjection, kMaxShadowCascades> cascades{};
  // Cascade i covers depths splits[i] .. splits[i + 1]; splits[count] is
  // the maximum shadow distance.
  std::array<f32, kMaxShadowCascades + 1> splits{};
};

// Split depths: splits[0] = nearDepth, splits[count] = farDepth, between
// them lambda * logarithmic + (1 - lambda) * uniform (Erebus Cradle's
// "practical split scheme").
[[nodiscard]] std::array<f32, kMaxShadowCascades + 1> cascadeSplits(f32 nearDepth, f32 farDepth, u32 count,
                                                                    f32 lambda) noexcept;

// `count` is clamped to 1..kMaxShadowCascades; the view is covered out to
// min(maxDistance, the camera's far plane).
[[nodiscard]] CascadedShadows cascadedShadowMatrices(glm::vec3 lightDirection, const ViewFrustum& view, u32 count,
                                                     f32 maxDistance, f32 lambda, const Aabb& casters,
                                                     u32 mapSize) noexcept;

}  // namespace playground::render
