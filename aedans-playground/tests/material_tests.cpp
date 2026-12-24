// Tests for Erebus Cradle's procedural surfaces and the atmospheric fog,
// without a GPU (material_render_tests draws them):
//   - MaterialType keeps Erebus Cradle's order, with Textured in front;
//   - Material's procedural defaults are Erebus Cradle's DrawItem's;
//   - what reaches the shaders (packSurface, packFog), clamped;
//   - the mesh generators (box, sphere, terrainPlane): sizes, outward
//     normals, anticlockwise winding, and terrain weights identical to
//     Erebus Cradle's own;
//   - the fog maths: the exact height integral against brute-force
//     numerical integration, clear air, the far limit, and no NaNs.
// White-box: render/src/GpuLayout.h.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "GpuLayout.h"  // render/src: private
#include "playground/render/Fog.h"
#include "playground/render/Primitives.h"

#include <algorithm>
#include <cmath>

#include <glm/geometric.hpp>

using namespace playground;
using render::FogSettings;
using render::Material;
using render::MaterialType;

namespace {

// Erebus Cradle's terrain weight, copied verbatim from ../cpp/src/Mesh.cpp
// (the reference our port must match exactly).
namespace erebus {
float hash(float x, float y) {
  float n = std::sin(x * 127.1f + y * 311.7f) * 43758.5453f;
  return n - std::floor(n);
}
float smooth(float t) { return t * t * (3.0f - 2.0f * t); }
float valueNoise(float x, float y) {
  float xi = std::floor(x), yi = std::floor(y);
  float xf = smooth(x - xi), yf = smooth(y - yi);
  float a = hash(xi, yi), b = hash(xi + 1, yi);
  float c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1);
  return (a * (1 - xf) + b * xf) * (1 - yf) + (c * (1 - xf) + d * xf) * yf;
}
float fbm(float x, float y) {
  return valueNoise(x, y) * 0.6f + valueNoise(x * 2.7f, y * 2.7f) * 0.27f + valueNoise(x * 6.1f, y * 6.1f) * 0.13f;
}
float blend(float wx, float wz, float noiseScale) {
  float n = fbm(wx * noiseScale, wz * noiseScale);
  return std::clamp((n - 0.42f) * 2.6f + 0.5f, 0.0f, 1.0f);
}
}  // namespace erebus

// Every triangle anticlockwise seen from the side its vertex normals face.
void checkWindingFollowsNormals(const render::MeshData& mesh) {
  REQUIRE(mesh.indices.size() % 3 == 0);
  usize checked = 0;
  for (usize i = 0; i < mesh.indices.size(); i += 3) {
    const render::Vertex& a = mesh.vertices[mesh.indices[i]];
    const render::Vertex& b = mesh.vertices[mesh.indices[i + 1]];
    const render::Vertex& c = mesh.vertices[mesh.indices[i + 2]];
    const glm::vec3 face = glm::cross(b.position - a.position, c.position - a.position);
    if (glm::length(face) < 1e-7f) continue;  // a sliver at a sphere's pole
    const glm::vec3 normal = a.normal + b.normal + c.normal;
    CHECK(glm::dot(face, normal) > 0.0f);
    ++checked;
  }
  CHECK(checked > 0);
}

// The fog's height integral by brute force: the density at many points
// along the ray, added up (midpoint rule).
f32 numericFog(const FogSettings& fog, glm::vec3 eye, glm::vec3 point) {
  const f32 distance = glm::length(point - eye);
  const glm::vec3 direction = (point - eye) / distance;
  constexpr int kSteps = 200'000;
  const f64 start = std::max(fog.startDistance, 0.0f);
  if (distance <= start) return 0.0f;
  const f64 ds = (distance - start) / kSteps;
  f64 optical = 0.0;
  for (int i = 0; i < kSteps; ++i) {
    const f64 s = start + (i + 0.5) * ds;
    const f64 y = eye.y + direction.y * s;
    optical += fog.density * std::exp(-fog.heightFalloff * (y - fog.baseHeight)) * ds;
  }
  return static_cast<f32>(1.0 - std::exp(-optical));
}

}  // namespace

// --- Material types and their GPU packing ---------------------------------------------

TEST_CASE("MaterialType keeps Erebus Cradle's order after Textured; only Textured uses textures") {
  // Erebus Cradle: Armour 0, Terrain 1, Emissive 2, Rock 3, Planet 4.
  // The shader constants in procedural.glsl are these numbers.
  CHECK(static_cast<int>(MaterialType::Textured) == 0);
  CHECK(static_cast<int>(MaterialType::Armour) == 1);
  CHECK(static_cast<int>(MaterialType::Terrain) == 2);
  CHECK(static_cast<int>(MaterialType::Emissive) == 3);
  CHECK(static_cast<int>(MaterialType::Rock) == 4);
  CHECK(static_cast<int>(MaterialType::Planet) == 5);
  CHECK_FALSE(render::isProcedural(MaterialType::Textured));
  for (const MaterialType type : {MaterialType::Armour, MaterialType::Terrain, MaterialType::Emissive,
                                  MaterialType::Rock, MaterialType::Planet}) {
    CHECK(render::isProcedural(type));
  }
}

TEST_CASE("a Material is glTF's by default, with Erebus Cradle's procedural defaults ready") {
  const Material material;
  CHECK(material.type == MaterialType::Textured);
  // ../cpp/src/Draw.h DrawItem: wear 1, tint2 (0.35, 0.33, 0.30), capExtent 0, anisoStrength 0.
  CHECK(material.wear == doctest::Approx(1.0f));
  CHECK(material.secondaryColour.x == doctest::Approx(0.35f));
  CHECK(material.secondaryColour.y == doctest::Approx(0.33f));
  CHECK(material.secondaryColour.z == doctest::Approx(0.30f));
  CHECK(material.capExtent == 0.0f);
  CHECK(material.anisotropy == 0.0f);
}

TEST_CASE("packSurface carries the type and parameters to the shader, clamped to sensible ranges") {
  Material material{.type = MaterialType::Planet};
  material.wear = 0.7f;
  material.capExtent = 0.4f;
  material.anisotropy = 0.25f;
  material.secondaryColour = {0.1f, 0.5f, 0.2f};
  render::SurfaceGpu packed = render::packSurface(material);
  CHECK(packed.surface.x == 5.0f);  // exactly: the shader rounds it to an int
  CHECK(packed.surface.y == doctest::Approx(0.7f));
  CHECK(packed.surface.z == doctest::Approx(0.4f));
  CHECK(packed.surface.w == doctest::Approx(0.25f));
  CHECK(packed.secondaryColour.y == doctest::Approx(0.5f));

  SUBCASE("every type's number survives") {
    for (int t = 0; t <= 5; ++t) {
      material.type = static_cast<MaterialType>(t);
      CHECK(render::packSurface(material).surface.x == static_cast<f32>(t));
    }
  }
  SUBCASE("out-of-range values are clamped, never passed through") {
    material.wear = 9.0f;
    material.capExtent = -3.0f;
    material.anisotropy = 4.0f;
    material.secondaryColour = {-1.0f, 2.0f, -0.5f};
    packed = render::packSurface(material);
    CHECK(packed.surface.y == doctest::Approx(1.6f));
    CHECK(packed.surface.z == 0.0f);
    CHECK(packed.surface.w == doctest::Approx(1.0f));
    CHECK(packed.secondaryColour.x == 0.0f);
    CHECK(packed.secondaryColour.y == doctest::Approx(2.0f));  // bright is allowed; negative is not
    CHECK(packed.secondaryColour.z == 0.0f);
    material.wear = -1.0f;
    CHECK(render::packSurface(material).surface.y == 0.0f);
  }
}

TEST_CASE("the GPU structs have the sizes the shaders expect") {
  // Also static_asserts in GpuLayout.h; here so a report lists them.
  CHECK(sizeof(render::MeshDrawGpu) == 240);  // 224 + the skin addresses (skinned meshes)
  CHECK(offsetof(render::MeshDrawGpu, skin) == 224);
  CHECK(sizeof(render::FrameUniforms) == 544);
  CHECK(offsetof(render::FrameUniforms, fogColour) == 496);
}

// --- Fog uniforms ---------------------------------------------------------------------

TEST_CASE("packFog: off is all zero; on carries every setting, with the sun's colour (not intensity) for the glow") {
  const render::DirectionalLight sun{.direction = {0, -1, 0}, .colour = {1.0f, 0.5f, 0.25f}, .intensity = 6.0f};
  FogSettings fog;
  render::FogGpu packed = render::packFog(fog, sun);
  CHECK(packed.colour.w == 0.0f);  // the shader's on/off switch
  CHECK(packed.shape == glm::vec4(0.0f));
  CHECK(packed.inscatter == glm::vec4(0.0f));

  fog = {.enabled = true, .colour = {0.2f, 0.3f, 0.4f}, .density = 0.03f, .heightFalloff = 0.2f,
         .baseHeight = 1.5f, .startDistance = 4.0f, .endDistance = 90.0f, .sunInscatter = 0.5f};
  packed = render::packFog(fog, sun);
  CHECK(packed.colour == glm::vec4(0.2f, 0.3f, 0.4f, 1.0f));
  CHECK(packed.shape == glm::vec4(0.03f, 0.2f, 1.5f, 4.0f));
  CHECK(packed.inscatter.x == doctest::Approx(0.5f));  // colour 1 x 0.5: the intensity of 6 is not in it
  CHECK(packed.inscatter.y == doctest::Approx(0.25f));
  CHECK(packed.inscatter.z == doctest::Approx(0.125f));
  CHECK(packed.inscatter.w == 90.0f);

  SUBCASE("an end distance not past the start means no far limit") {
    fog.endDistance = 3.0f;
    CHECK(render::packFog(fog, sun).inscatter.w == 0.0f);
  }
  SUBCASE("negative settings are clamped") {
    fog.density = -1.0f;
    fog.heightFalloff = -1.0f;
    fog.startDistance = -5.0f;
    fog.sunInscatter = -2.0f;
    packed = render::packFog(fog, sun);
    CHECK(packed.shape.x == 0.0f);
    CHECK(packed.shape.y == 0.0f);
    CHECK(packed.shape.w == 0.0f);
    CHECK(glm::vec3(packed.inscatter) == glm::vec3(0.0f));
  }
}

// --- Fog maths -------------------------------------------------------------------------

TEST_CASE("fog is the exact height integral: it matches brute-force integration along any ray") {
  const FogSettings fog{.enabled = true, .density = 0.05f, .heightFalloff = 0.12f, .baseHeight = -1.0f,
                        .startDistance = 3.0f, .endDistance = 0.0f};
  const glm::vec3 eye{0.0f, 6.0f, 0.0f};
  for (const glm::vec3 point : {glm::vec3(40, 6, 0),     // level
                                glm::vec3(30, 0, 20),    // down
                                glm::vec3(-25, -8, 10),  // well below the base height
                                glm::vec3(10, 30, -35),  // climbing
                                glm::vec3(0, -60, 1)}) { // nearly straight down
    INFO("to (" << point.x << ", " << point.y << ", " << point.z << ")");
    CHECK(render::fogAmount(fog, eye, point) == doctest::Approx(numericFog(fog, eye, point)).epsilon(2e-3));
  }
}

TEST_CASE("fog: clear when off or within the start distance, thicker with distance, thinner higher up") {
  FogSettings fog{.enabled = false, .density = 0.05f, .heightFalloff = 0.1f, .baseHeight = 0.0f,
                  .startDistance = 5.0f};
  const glm::vec3 eye{0.0f, 2.0f, 0.0f};
  CHECK(render::fogAmount(fog, eye, {100, 2, 0}) == 0.0f);
  fog.enabled = true;
  CHECK(render::fogAmount(fog, eye, {4.9f, 2, 0}) == 0.0f);  // inside the clear air
  CHECK(render::fogAmount(fog, eye, {5.5f, 2, 0}) > 0.0f);

  f32 previous = 0.0f;
  for (f32 d = 6.0f; d < 400.0f; d *= 1.5f) {
    const f32 amount = render::fogAmount(fog, eye, {d, 2, 0});
    CHECK(amount > previous);
    CHECK(amount < 1.0f);
    previous = amount;
  }
  // A level ray in fog of one density: exactly 1 - exp(-density * e^(-k (y - base)) * (d - start)).
  const f32 expected = 1.0f - std::exp(-0.05f * std::exp(-0.1f * 2.0f) * (50.0f - 5.0f));
  CHECK(render::fogAmount(fog, eye, {50, 2, 0}) == doctest::Approx(expected).epsilon(1e-4));
  // The same 50 m, level, from 20 m higher up: thinner air, less fog.
  CHECK(render::fogAmount(fog, {0, 22, 0}, {50, 22, 0}) < render::fogAmount(fog, eye, {50, 2, 0}));
  // With no height falloff, height does not matter.
  fog.heightFalloff = 0.0f;
  CHECK(render::fogAmount(fog, {0, 22, 0}, {50, 22, 0}) ==
        doctest::Approx(render::fogAmount(fog, eye, {50, 2, 0})));
}

TEST_CASE("fog's end distance: a linear ramp from the start to solid fog, combined with the height fog") {
  FogSettings fog{.enabled = true, .density = 0.0f, .heightFalloff = 0.0f, .startDistance = 10.0f,
                  .endDistance = 30.0f};
  const glm::vec3 eye{0.0f};
  CHECK(render::fogAmount(fog, eye, {10, 0, 0}) == 0.0f);
  CHECK(render::fogAmount(fog, eye, {20, 0, 0}) == doctest::Approx(0.5f));  // classic linear fog
  CHECK(render::fogAmount(fog, eye, {30, 0, 0}) == doctest::Approx(1.0f));
  CHECK(render::fogAmount(fog, eye, {500, 0, 0}) == 1.0f);
  // With height fog too, the two let through the product of what each lets through.
  fog.density = 0.02f;
  const f32 heightOnly = 1.0f - std::exp(-0.02f * 10.0f);
  CHECK(render::fogAmount(fog, eye, {20, 0, 0}) == doctest::Approx(1.0f - (1.0f - heightOnly) * 0.5f).epsilon(1e-4));
}

TEST_CASE("fog never produces NaN: diving far below the base, or far above it, gives 1 or a number") {
  const FogSettings fog{.enabled = true, .density = 2.0f, .heightFalloff = 3.0f, .baseHeight = 0.0f};
  const f32 deep = render::fogAmount(fog, {0, 0, 0}, {1, -5000, 0});
  CHECK_FALSE(std::isnan(deep));
  CHECK(deep == doctest::Approx(1.0f));
  const f32 high = render::fogAmount(fog, {0, 5000, 0}, {1000, 5000, 0});  // air that thin is clear
  CHECK_FALSE(std::isnan(high));
  CHECK(high == doctest::Approx(0.0f));
  const f32 looking = render::fogAmount(fog, {0, 5000, 0}, {0, -5000, 0});  // from thin air down through thick
  CHECK_FALSE(std::isnan(looking));
  CHECK(looking == doctest::Approx(1.0f));
}

// --- Mesh generators -------------------------------------------------------------------

TEST_CASE("box: 24 vertices, 12 triangles, the right size, outward faces") {
  const render::MeshData mesh = render::box(2.0f, 1.0f, 4.0f);
  CHECK(mesh.vertices.size() == 24);
  CHECK(mesh.indices.size() == 36);
  glm::vec3 lo(1e9f), hi(-1e9f);
  for (const render::Vertex& v : mesh.vertices) {
    lo = glm::min(lo, v.position);
    hi = glm::max(hi, v.position);
    CHECK(glm::length(v.normal) == doctest::Approx(1.0f));
    CHECK(glm::dot(v.normal, v.position) > 0.0f);  // each face's normal points away from the centre
    CHECK(glm::dot(glm::vec3(v.tangent), v.normal) == doctest::Approx(0.0f));
  }
  CHECK(lo == glm::vec3(-1.0f, -0.5f, -2.0f));
  CHECK(hi == glm::vec3(1.0f, 0.5f, 2.0f));
  checkWindingFollowsNormals(mesh);
}

TEST_CASE("sphere: on its radius, normals straight out, winding outward, uv over 0..1") {
  const render::MeshData mesh = render::sphere(3.0f, 12, 24);
  CHECK(mesh.vertices.size() == 13 * 25);
  CHECK(mesh.indices.size() == 12 * 24 * 6);
  for (const render::Vertex& v : mesh.vertices) {
    CHECK(glm::length(v.position) == doctest::Approx(3.0f));
    CHECK(glm::dot(v.normal, glm::normalize(v.position)) == doctest::Approx(1.0f));
    CHECK(v.uv.x >= 0.0f);
    CHECK(v.uv.x <= 1.0f);
    CHECK(v.uv.y >= 0.0f);
    CHECK(v.uv.y <= 1.0f);
  }
  CHECK(mesh.vertices.front().position.y == doctest::Approx(3.0f));  // ring 0 is the north pole
  checkWindingFollowsNormals(mesh);
}

TEST_CASE("terrainPlane: flat, facing up, with Erebus Cradle's exact layer weights in uv.x") {
  constexpr f32 kSize = 40.0f;
  constexpr u32 kSegments = 20;
  constexpr f32 kScale = 0.06f;  // Erebus Cradle's level floor
  const render::MeshData mesh = render::terrainPlane(kSize, kSegments, kScale);
  CHECK(mesh.vertices.size() == 21 * 21);
  CHECK(mesh.indices.size() == 20 * 20 * 6);
  int low = 0;
  int high = 0;
  for (const render::Vertex& v : mesh.vertices) {
    CHECK(v.position.y == 0.0f);
    CHECK(std::fabs(v.position.x) <= kSize / 2);
    CHECK(v.normal == glm::vec3(0, 1, 0));
    CHECK(v.uv.x == erebus::blend(v.position.x, v.position.z, kScale));
    CHECK(v.uv.x == render::terrainBlend(v.position.x, v.position.z, kScale));
    low += v.uv.x < 0.25f ? 1 : 0;
    high += v.uv.x > 0.75f ? 1 : 0;
  }
  // Patches of both layers, not a smear in the middle.
  CHECK(low > 20);
  CHECK(high > 20);
  checkWindingFollowsNormals(mesh);
}
