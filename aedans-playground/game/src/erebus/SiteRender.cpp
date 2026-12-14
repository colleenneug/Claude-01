// =============================================================================
//  erebus/SiteRender.cpp — a site's boxes as mesh instances and lamps
//  (erebus/SiteRender.h).
// =============================================================================

#include "playground/game/erebus/SiteRender.h"

#include <algorithm>
#include <cmath>

#include <glm/ext/matrix_transform.hpp>

namespace playground::game::erebus {
namespace {

// A lamp's brightness per unit of glow and square metre of lit face, and how
// far its light reaches. Chosen so a ceiling strip lights the floor under it
// about as much as the room's fill does: there, not a floodlight.
constexpr f32 kLampPerGlowArea = 1.6f;
constexpr f32 kLampMinRange = 3.5f;
constexpr f32 kLampMaxRange = 18.0f;
constexpr f32 kLampStandOff = 0.3f;  // metres off the lit face, on its open side

bool insideSolid(std::span<const Collider> colliders, glm::vec3 p) noexcept {
  glm::vec3 normal;
  return wallAt(colliders, p, normal);
}

}  // namespace

render::Material partMaterial(const Part& part) {
  const render::MaterialType type = part.emissive  ? render::MaterialType::Emissive
                                    : part.terrain ? render::MaterialType::Terrain
                                                   : render::MaterialType::Armour;
  render::Material m{.type = type,
                     .baseColourFactor = glm::vec4(part.tint, 1.0f),
                     .metallicFactor = part.metallic,
                     .roughnessFactor = part.roughness};
  m.wear = part.wear;
  m.anisotropy = part.anisotropy;
  if (part.emissive) m.emissiveFactor = part.tint * part.emissiveIntensity;  // DrawItem: emissive * intensity
  return m;
}

glm::mat4 partTransform(const Part& part) {
  const glm::vec3 centre = (part.min + part.max) * 0.5f;
  return glm::scale(glm::translate(glm::mat4(1.0f), centre), part.max - part.min);
}

void appendSiteMeshes(const Site& site, render::MeshHandle unitBox, std::vector<render::MeshInstance>& out,
                      render::MeshHandle terrain) {
  out.reserve(out.size() + site.parts.size());
  for (const Part& part : site.parts) {
    if (part.terrain && terrain.valid()) {
      const glm::vec3 top{(part.min.x + part.max.x) * 0.5f, part.max.y, (part.min.z + part.max.z) * 0.5f};
      out.push_back({.mesh = terrain, .material = partMaterial(part), .transform = glm::translate(glm::mat4(1.0f), top),
                     .castsShadow = false});
      continue;
    }
    out.push_back({.mesh = unitBox, .material = partMaterial(part), .transform = partTransform(part),
                   .castsShadow = part.castShadow && !part.emissive});
  }
}

std::vector<render::PointLight> sitePointLights(const Site& site, usize maxLights) {
  const std::vector<Collider> colliders = siteColliders(site);
  struct Lamp {
    render::PointLight light;
    f32 power = 0.0f;
  };
  std::vector<Lamp> lamps;
  for (const Part& part : site.parts) {
    if (!part.emissive) continue;
    const glm::vec3 size = part.max - part.min;
    // The thinnest axis is the way the panel faces; its area is the other two.
    int thin = 0;
    for (int axis = 1; axis < 3; ++axis) {
      if (size[axis] < size[thin]) thin = axis;
    }
    const f32 area = size[(thin + 1) % 3] * size[(thin + 2) % 3];
    if (area < kMinLampArea) continue;
    // Stand the lamp off the face on whichever side is open, so a window set
    // into a wall lights the room and not the inside of the wall.
    const glm::vec3 centre = (part.min + part.max) * 0.5f;
    glm::vec3 offset(0.0f);
    offset[thin] = kLampStandOff + size[thin] * 0.5f;
    glm::vec3 position = centre;
    if (!insideSolid(colliders, centre - offset)) position = centre - offset;  // below a ceiling strip, first
    else if (!insideSolid(colliders, centre + offset)) position = centre + offset;
    const f32 power = part.emissiveIntensity * area;
    lamps.push_back({.light = {.position = position,
                               .colour = part.tint,
                               .intensity = power * kLampPerGlowArea,
                               .range = std::clamp(kLampMinRange + 2.5f * std::sqrt(power), kLampMinRange, kLampMaxRange)},
                     .power = power});
  }
  std::stable_sort(lamps.begin(), lamps.end(), [](const Lamp& a, const Lamp& b) { return a.power > b.power; });
  std::vector<render::PointLight> out;
  for (usize i = 0; i < lamps.size() && i < maxLights; ++i) out.push_back(lamps[i].light);
  return out;
}

}  // namespace playground::game::erebus
