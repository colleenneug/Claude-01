#include "playground/render/Shadow.h"

#include "playground/render/FrameData.h"  // reverseZ()

#include <algorithm>
#include <cmath>
#include <limits>

#include <glm/ext/matrix_clip_space.hpp>
#include <glm/ext/matrix_transform.hpp>
#include <glm/geometric.hpp>
#include <glm/vec4.hpp>

namespace playground::render {

void Aabb::add(glm::vec3 point) noexcept {
  min = glm::min(min, point);
  max = glm::max(max, point);
}

void Aabb::add(const Aabb& other) noexcept {
  if (other.empty()) return;
  add(other.min);
  add(other.max);
}

Aabb Aabb::transformed(const glm::mat4& transform) const noexcept {
  Aabb out;
  if (empty()) return out;
  for (int corner = 0; corner < 8; ++corner) {
    const glm::vec3 p{(corner & 1) ? max.x : min.x, (corner & 2) ? max.y : min.y, (corner & 4) ? max.z : min.z};
    out.add(glm::vec3(transform * glm::vec4(p, 1.0f)));
  }
  return out;
}

namespace {

// The light's rotation (about the world origin, looking along the light);
// any "up" not parallel to it will do.
glm::mat4 lightView(glm::vec3 direction) noexcept {
  const glm::vec3 up = std::fabs(direction.y) > 0.99f ? glm::vec3(0.0f, 0.0f, 1.0f) : glm::vec3(0.0f, 1.0f, 0.0f);
  return glm::lookAtRH(glm::vec3(0.0f), direction, up);
}

glm::vec3 normalisedLight(glm::vec3 lightDirection) noexcept {
  const f32 length = glm::length(lightDirection);
  return length > 1e-6f ? lightDirection / length : glm::vec3(0.0f, -1.0f, 0.0f);
}

// An orthographic map round the sphere (centre, radius), its centre snapped
// to whole texels across the map. Depth covers the sphere, and is stretched
// toward the light to take in `casters` (when not empty).
ShadowProjection fitSphere(const glm::mat4& view, glm::vec3 centre, f32 radius, u32 mapSize,
                           const Aabb& casters) noexcept {
  const u32 size = std::max(mapSize, 1u);
  const f32 texel = 2.0f * radius / static_cast<f32>(size);
  const glm::vec3 c = glm::vec3(view * glm::vec4(centre, 1.0f));
  // Snapped across the map; depth is not snapped: it does not cause shimmering.
  const f32 x = std::floor(c.x / texel) * texel;
  const f32 y = std::floor(c.y / texel) * texel;
  // Right-handed: the light looks down -z, so distances ahead are -z.
  f32 nearDistance = -c.z - radius;
  const f32 farDistance = -c.z + radius;
  if (!casters.empty()) {
    const Aabb inLight = casters.transformed(view);
    nearDistance = std::min(nearDistance, -inLight.max.z);  // the caster corner nearest the light
  }
  const glm::mat4 projection =
      reverseZ() * glm::orthoRH_ZO(x - radius, x + radius, y - radius, y + radius, nearDistance, farDistance);
  return {.viewProjection = projection * view, .texelWorldSize = texel};
}

}  // namespace

ShadowProjection directionalShadowMatrix(glm::vec3 lightDirection, const Aabb& bounds, u32 mapSize) noexcept {
  const glm::vec3 centre = bounds.empty() ? glm::vec3(0.0f) : bounds.centre();
  const f32 radius = std::max(bounds.empty() ? 1.0f : 0.5f * glm::length(bounds.size()), 0.01f) * 1.02f;  // + a margin
  return fitSphere(lightView(normalisedLight(lightDirection)), centre, radius, mapSize, Aabb{});
}

std::array<glm::vec3, 8> ViewFrustum::slice(f32 from, f32 to) const noexcept {
  std::array<glm::vec3, 8> corners{};
  for (usize i = 0; i < 4; ++i) {
    const f32 startDepth = glm::dot(nearCorners[i] - eye, forward);
    const f32 along = std::max(glm::dot(cornerDirections[i], forward), 1e-6f);  // depth gained per unit along the ray
    corners[i] = nearCorners[i] + cornerDirections[i] * ((from - startDepth) / along);
    corners[i + 4] = nearCorners[i] + cornerDirections[i] * ((to - startDepth) / along);
  }
  return corners;
}

ViewFrustum viewFrustum(const glm::mat4& inverseViewProjection, glm::vec3 eye) noexcept {
  const auto unproject = [&](f32 x, f32 y, f32 z) {
    const glm::vec4 p = inverseViewProjection * glm::vec4(x, y, z, 1.0f);
    return glm::vec3(p) / p.w;
  };
  ViewFrustum view;
  view.eye = eye;
  // Reverse-Z: ndc depth 1 is the near plane; 0.5 is some way ahead of it
  // even with an infinite far plane (where depth 0 is unreachable).
  const glm::vec3 nearCentre = unproject(0.0f, 0.0f, 1.0f);
  view.forward = glm::normalize(unproject(0.0f, 0.0f, 0.5f) - nearCentre);
  view.right = glm::normalize(unproject(1.0f, 0.0f, 1.0f) - unproject(-1.0f, 0.0f, 1.0f));
  view.up = glm::normalize(unproject(0.0f, 1.0f, 1.0f) - unproject(0.0f, -1.0f, 1.0f));
  view.nearDepth = glm::dot(nearCentre - eye, view.forward);
  const glm::vec4 far = inverseViewProjection * glm::vec4(0.0f, 0.0f, 0.0f, 1.0f);
  view.farDepth = std::fabs(far.w) < 1e-9f ? std::numeric_limits<f32>::infinity()
                                            : glm::dot(glm::vec3(far) / far.w - eye, view.forward);
  constexpr std::array<glm::vec2, 4> kCorners{{{-1.0f, -1.0f}, {1.0f, -1.0f}, {-1.0f, 1.0f}, {1.0f, 1.0f}}};
  for (usize i = 0; i < 4; ++i) {
    view.nearCorners[i] = unproject(kCorners[i].x, kCorners[i].y, 1.0f);
    view.cornerDirections[i] = glm::normalize(unproject(kCorners[i].x, kCorners[i].y, 0.5f) - view.nearCorners[i]);
  }
  return view;
}

std::array<f32, kMaxShadowCascades + 1> cascadeSplits(f32 nearDepth, f32 farDepth, u32 count, f32 lambda) noexcept {
  count = std::clamp(count, 1u, kMaxShadowCascades);
  lambda = std::clamp(lambda, 0.0f, 1.0f);
  std::array<f32, kMaxShadowCascades + 1> splits{};
  splits.fill(farDepth);
  splits[0] = nearDepth;
  const f32 logNear = std::max(nearDepth, 0.01f);  // the logarithmic part needs a positive start
  const f32 logFar = std::max(farDepth, logNear);
  for (u32 i = 1; i < count; ++i) {
    const f32 p = static_cast<f32>(i) / static_cast<f32>(count);
    const f32 logarithmic = logNear * std::pow(logFar / logNear, p);
    const f32 uniform = nearDepth + (farDepth - nearDepth) * p;
    splits[i] = lambda * logarithmic + (1.0f - lambda) * uniform;
  }
  return splits;
}

CascadedShadows cascadedShadowMatrices(glm::vec3 lightDirection, const ViewFrustum& view, u32 count, f32 maxDistance,
                                       f32 lambda, const Aabb& casters, u32 mapSize) noexcept {
  CascadedShadows result;
  result.count = std::clamp(count, 1u, kMaxShadowCascades);
  const f32 nearDepth = view.nearDepth;
  const f32 farDepth = std::max(std::min(maxDistance, view.farDepth), nearDepth + 0.01f);
  result.splits = cascadeSplits(nearDepth, farDepth, result.count, lambda);
  const glm::mat4 light = lightView(normalisedLight(lightDirection));
  for (u32 i = 0; i < result.count; ++i) {
    const std::array<glm::vec3, 8> corners = view.slice(result.splits[i], result.splits[i + 1]);
    glm::vec3 centre(0.0f);
    for (const glm::vec3& corner : corners) centre += corner;
    centre /= 8.0f;
    f32 radius = 0.01f;
    for (const glm::vec3& corner : corners) radius = std::max(radius, glm::length(corner - centre));
    // Quantised (Erebus Cradle: to 1/8 m), so it does not "breathe" by a
    // hair as the camera turns, which would resize the texels and shimmer.
    radius = std::ceil(radius * 8.0f) / 8.0f;
    result.cascades[i] = fitSphere(light, centre, radius, mapSize, casters);
  }
  return result;
}

}  // namespace playground::render
