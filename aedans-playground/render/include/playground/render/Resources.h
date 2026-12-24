#pragma once
// =============================================================================
//  playground/render/Resources.h — meshes, textures and materials, as plain data.
//
//  No Vulkan here (see render/Renderer.h). The engine describes geometry and
//  pixels with these types, hands them to Renderer::createMesh /
//  createTexture once, and gets back a HANDLE: a small number that names the
//  GPU copy. Each frame it then says "draw mesh M with material X at
//  transform T" (MeshInstance, in FrameData) without touching GPU memory.
//
//  HANDLES are an index plus a generation, like ecs::Entity and
//  engine::AssetHandle: after destroyMesh/destroyTexture the old handle is
//  stale, and the renderer ignores it (a stale mesh is not drawn; a stale
//  texture reads as the default) instead of reading freed memory.
//
//  COORDINATES: as FrameData: world units, right-handed, +y up. glTF uses
//  the same convention, so its data needs no conversion. Triangles are
//  counter-clockwise when seen from their front (glTF's rule); back faces
//  are culled.
// =============================================================================

#include "playground/core/Types.h"

#include <cstddef>
#include <limits>
#include <vector>

#include <glm/mat4x4.hpp>
#include <glm/vec2.hpp>
#include <glm/vec3.hpp>
#include <glm/vec4.hpp>
#include <glm/gtc/type_precision.hpp>

namespace playground::render {

// One vertex: what a glTF mesh provides (the loader fills in normals and
// tangents when a file leaves them out).
struct Vertex {
  glm::vec3 position{0.0f};
  glm::vec3 normal{0.0f, 0.0f, 1.0f};
  // xyz: the direction the texture's u (x) axis runs across the surface;
  // w: +1 or -1, which way the v axis runs (bitangent = cross(n, t) * w).
  // Together with the normal they turn a normal map's texel into a world
  // direction.
  glm::vec4 tangent{1.0f, 0.0f, 0.0f, 1.0f};
  glm::vec2 uv{0.0f};  // texture coordinates; (0, 0) is the image's top-left
};
static_assert(sizeof(Vertex) == 48, "the mesh pipeline's vertex layout expects 48 bytes");

// How one vertex of a skinned mesh follows the skeleton: up to four joints
// (indices into the skin's joint palette) and how much each pulls, as
// 0..65535 fractions that add up to 65535. 16 bytes; the GPU reads them by
// address (mesh_common.glsl), so the vertex layout above stays as it is.
struct SkinVertex {
  glm::u16vec4 joints{0};
  glm::u16vec4 weights{65535, 0, 0, 0};
};
static_assert(sizeof(SkinVertex) == 16, "mesh_common.glsl reads skin vertices as 16 bytes");

// A triangle list: every three indices make a triangle.
struct MeshData {
  std::vector<Vertex> vertices;
  std::vector<u32> indices;
  std::vector<SkinVertex> skin;  // empty, or one per vertex: a skinned mesh (MeshInstance::firstJoint)
};

// RGBA, 8 bits per channel, top row first: width * height * 4 bytes.
struct ImageData {
  u32 width = 0;
  u32 height = 0;
  std::vector<std::byte> rgba;
};

// How a texture's numbers are read. Getting this wrong is the classic
// washed-out (or too dark) look:
//   Colour  stored as sRGB (what image editors save); the GPU converts to
//           linear light when sampling. For base colour.
//   Data    stored as plain numbers. For normal maps and metallic-roughness.
enum class TextureUsage : u8 { Colour, Data };

template <class Tag>
struct ResourceHandle {
  static constexpr u32 kInvalidIndex = std::numeric_limits<u32>::max();
  u32 index = kInvalidIndex;
  u32 generation = 0;

  [[nodiscard]] constexpr bool valid() const noexcept { return index != kInvalidIndex; }
  friend constexpr bool operator==(const ResourceHandle&, const ResourceHandle&) = default;
};
using MeshHandle = ResourceHandle<struct MeshTag>;
using TextureHandle = ResourceHandle<struct TextureTag>;

// How a surface gets its colour, roughness and bumps (render/shaders/pbr.frag).
//
//   Textured  glTF's metallic-roughness model: the textures below, times
//             the factors. Everything loaded from a model file.
//   The other five are Erebus Cradle's PROCEDURAL surfaces (ported from
//   ../cpp/shaders/pbr.frag, same order as its MaterialType). They use no
//   textures and no texture coordinates: the pattern is computed from the
//   point's WORLD position and normal (triplanar noise), so any mesh can
//   wear one and the pattern stays put as the mesh moves through it.
//   baseColourFactor.rgb is the tint; metallicFactor and roughnessFactor
//   are the starting values each surface varies.
//     Armour    painted metal plates: a panel grid with grimy seams, a
//               colour drift per plate, chipped paint showing bare metal
//               (how much: `wear`).
//     Terrain   two layers of stone, mixed by the weight in each vertex's
//               uv.x (0 = the base layer, 1 = the second, warmer one;
//               render/Primitives.h terrainPlane paints it), with fine
//               bumps. Never metal.
//     Emissive  unlit: emissiveFactor goes straight into the HDR image (it
//               blooms when bright). No sun, no shadows, no reflections.
//     Rock      bare stone with a strong bump. Never metal.
//     Planet    a whole world, from the surface DIRECTION (the normal): low
//               ground or sea (the tint) and continents (`secondaryColour`),
//               banded by latitude, with ice caps reaching `capExtent` from
//               the poles.
//               For spheres; the pattern is the same at any size.
//   Every surface but Emissive can also stretch its reflections along the
//   world's vertical axis (`anisotropy`: brushed metal), and the procedural
//   ones widen their roughness where the bumps change faster than a pixel
//   (specular anti-aliasing), as Erebus Cradle does.
enum class MaterialType : u8 { Textured, Armour, Terrain, Emissive, Rock, Planet };

[[nodiscard]] constexpr bool isProcedural(MaterialType type) noexcept { return type != MaterialType::Textured; }

// glTF's metallic-roughness material (the PBR model most tools export),
// or one of Erebus Cradle's procedural surfaces (MaterialType above).
// A texture left empty reads as its default: white for base colour and
// metallic-roughness (so the factors apply unchanged), "straight out of the
// surface" for the normal map.
struct Material {
  MaterialType type = MaterialType::Textured;
  glm::vec4 baseColourFactor{1.0f};  // linear RGBA, multiplies the base colour texture; procedural: the tint
  f32 metallicFactor = 1.0f;         // 0 = plastic, wood, stone...; 1 = metal
  f32 roughnessFactor = 1.0f;        // 0 = mirror-smooth; 1 = fully matte
  f32 normalScale = 1.0f;            // how strongly the normal map bends the surface
  bool doubleSided = false;          // draw back faces too (leaves, cloth, thin walls); lit from both sides
  glm::vec3 emissiveFactor{0.0f};    // light the surface gives off itself, linear RGB; may exceed 1 (lamps, screens)
  TextureHandle baseColour;
  TextureHandle normal;
  TextureHandle metallicRoughness;  // glTF packing: roughness in green, metallic in blue
  TextureHandle emissive;           // multiplies emissiveFactor (sRGB colour)
  // Procedural surfaces only (the defaults are Erebus Cradle's DrawItem's).
  glm::vec3 secondaryColour{0.35f, 0.33f, 0.30f};  // Planet: the continents' colour (the tint is low ground)
  f32 wear = 1.0f;                                 // Armour: how chipped the paint is, 0 (new) .. 1.6
  f32 capExtent = 0.0f;                            // Planet: how far the ice caps reach, 0 (none) .. 1 (iced over)
  f32 anisotropy = 0.0f;                           // 0 round highlights .. 1 stretched along world up
};

inline constexpr u32 kNotSkinned = ~0u;

// One mesh to draw this frame.
struct MeshInstance {
  MeshHandle mesh;
  Material material;
  glm::mat4 transform{1.0f};  // model -> world
  bool castsShadow = true;    // drawn into the sun's shadow map (it receives shadows either way)
  // A see-through glow: drawn after everything solid (and the sky), both
  // sides, writing no depth and casting no shadow, its light added to
  // whatever is behind it. Give it an Emissive material: what it adds is
  // its emissive colour (AEGIS BARRIER's armour).
  bool glow = false;
  // A skinned mesh (MeshData::skin): its joint palette starts at
  // FrameData::joints[firstJoint]. Each matrix takes a vertex from the mesh's
  // bind pose to where that joint has moved it, in the mesh's own space;
  // `transform` then places the result. kNotSkinned: drawn as stored.
  u32 firstJoint = kNotSkinned;
};

// Sunlight: parallel rays from far away.
struct DirectionalLight {
  glm::vec3 direction{-0.4f, -1.0f, -0.6f};  // the way the light TRAVELS (towards the ground)
  glm::vec3 colour{1.0f, 0.96f, 0.9f};       // linear RGB
  f32 intensity = 3.0f;
};

// A lamp: light from a point, in every direction (FrameData::pointLights).
// Brightness falls with the square of the distance, as real light does,
// and is windowed to reach exactly 0 at `range`, so a light beyond its
// range costs a pixel nothing but the distance test:
//     radiance = colour * intensity / max(d^2, 0.01) * (1 - (d / range)^4)^2
// `intensity` is the brightness at 1 m. Point lights cast no shadows.
struct PointLight {
  glm::vec3 position{0.0f};
  glm::vec3 colour{1.0f};  // linear RGB
  f32 intensity = 1.0f;
  f32 range = 10.0f;       // metres; nothing is lit beyond it
};

}  // namespace playground::render
