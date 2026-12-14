#pragma once
// =============================================================================
//  playground/game/erebus/SiteRender.h — a site's boxes as things to draw.
//
//  Erebus Cradle draws every Part as a DrawItem (../cpp/src/Level.cpp,
//  Level::collect): a unit box scaled to the part, its tint and surface
//  numbers, and the Armour surface, or the Emissive one for a light. Here
//  the same thing becomes a render::MeshInstance with the same procedural
//  render::MaterialType, so the house shades exactly as it did (Armour's
//  chipped paint from world position, Emissive unlit and blooming).
//
//  Erebus Cradle lights a site with the sun, its sky and a flat fill; this
//  engine also has point lights, so the larger lit parts (ceiling strips,
//  windows full of fire, the ship's hold) each also become a lamp of the
//  same colour: sitePointLights().
// =============================================================================

#include "playground/game/erebus/Site.h"
#include "playground/render/Resources.h"

#include <vector>

#include <glm/mat4x4.hpp>

namespace playground::game::erebus {

// The procedural material a part is drawn with (DrawItem, field for field).
[[nodiscard]] render::Material partMaterial(const Part& part);

// Model -> world for a part drawn with a unit box (render::box(1, 1, 1),
// centred on the origin).
[[nodiscard]] glm::mat4 partTransform(const Part& part);

// Every part as a mesh instance of `unitBox`, appended to `out`. A terrain
// part (an arena's floor) is drawn as `terrain` instead, if given: a
// render::terrainPlane as wide as the part, laid on its top face (the
// Terrain surface reads its layer weight from that mesh's uv).
void appendSiteMeshes(const Site& site, render::MeshHandle unitBox, std::vector<render::MeshInstance>& out,
                      render::MeshHandle terrain = {});

// A lamp for each lit part big enough to light a room (a face of at least
// kMinLampArea square metres), brightest first, at most `maxLights`.
inline constexpr f32 kMinLampArea = 0.25f;
[[nodiscard]] std::vector<render::PointLight> sitePointLights(const Site& site, usize maxLights);

}  // namespace playground::game::erebus
