// =============================================================================
//  mesh_common.glsl — what pbr.vert, pbr.frag and shadow.vert share.
//
//  Must match MeshDrawGpu in render/src/GpuLayout.h byte for byte (static_asserts
//  there check the C++ side). The frame's uniforms are in frame.glsl.
// =============================================================================

#include "frame.glsl"

// One per mesh drawn this frame, in a storage buffer found by its address.
struct MeshDraw {
  mat4 model;             // model -> world
  mat4 normalMatrix;      // inverse-transpose of the model's 3x3: keeps normals perpendicular under scaling
  vec4 baseColourFactor;  // linear RGBA
  vec4 factors;           // x metallic, y roughness, z normal scale
  uvec4 textures;         // indices into the bindless array: x base colour, y normal, z metallic-roughness, w emissive
  vec4 emissive;          // rgb: light given off (x the emissive texture)
  vec4 surface;           // x render::MaterialType (procedural.glsl), y wear, z cap extent, w anisotropy
  vec4 secondaryColour;   // rgb: Planet's continents
  uvec4 skin;             // skinned meshes: xy its SkinVertex[] address, zw its joint palette's; else 0
};                        // 240 bytes

layout(buffer_reference, std430, buffer_reference_align = 16) readonly buffer DrawList {
  MeshDraw draws[];
};

// Skinning: each vertex of a skinned mesh names up to four joints and how
// much each pulls (render::SkinVertex: four 16-bit joint indices, then four
// 16-bit weights that add up to 65535). The palette holds one matrix per
// joint: bind pose -> posed, in the mesh's own space. Read by address, so
// skinned and plain meshes share the vertex layout and the pipelines.
layout(buffer_reference, std430, buffer_reference_align = 16) readonly buffer SkinVertices {
  uvec4 vertices[];  // x: joints 0, 1; y: joints 2, 3; z: weights 0, 1; w: weights 2, 3
};
layout(buffer_reference, std430, buffer_reference_align = 16) readonly buffer JointPalette {
  mat4 joints[];
};

bool isSkinned(MeshDraw draw) { return (draw.skin.z | draw.skin.w) != 0u; }

// The blend of this vertex's joint matrices (identity for a plain mesh).
mat4 skinMatrix(MeshDraw draw, uint vertex) {
  if (!isSkinned(draw)) return mat4(1.0);
  const uvec4 packed = SkinVertices(draw.skin.xy).vertices[vertex];
  JointPalette palette = JointPalette(draw.skin.zw);
  const vec2 w01 = unpackUnorm2x16(packed.z);
  const vec2 w23 = unpackUnorm2x16(packed.w);
  return palette.joints[packed.x & 0xFFFFu] * w01.x + palette.joints[packed.x >> 16] * w01.y +
         palette.joints[packed.y & 0xFFFFu] * w23.x + palette.joints[packed.y >> 16] * w23.y;
}

// vkCmdDrawIndexed(..., firstInstance = draw index): gl_InstanceIndex picks
// this mesh's entry, and is passed to the fragment shader as a flat value.
layout(push_constant) uniform Push {
  DrawList drawList;
  uint cascade;  // shadow.vert: which shadow cascade is being drawn
} push;
