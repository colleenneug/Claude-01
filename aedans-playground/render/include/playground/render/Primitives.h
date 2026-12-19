#pragma once
// =============================================================================
//  playground/render/Primitives.h — simple meshes made in code.
//
//  Erebus Cradle builds its whole world from these (../cpp/src/Mesh.cpp:
//  box, sphere, terrainPlane) and shades them with procedural surfaces
//  (render::MaterialType), so they are the bridge for porting its levels.
//  Same parameters and vertex placement as there, but in this engine's
//  conventions: counter-clockwise triangles seen from outside (Erebus
//  Cradle's box and sphere wind the other way), plus texture coordinates
//  and tangents, so they also work with textured materials.
//
//  Plain data (MeshData), no GPU: pass the result to Renderer::createMesh.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/render/Resources.h"

namespace playground::render {

// A box centred on the origin, `width` (x) by `height` (y) by `depth` (z).
// Flat-shaded: each face has its own four vertices and normal. Each face's
// texture runs 0..1 across it.
[[nodiscard]] MeshData box(f32 width, f32 height, f32 depth);

// A sphere of `radius` round the origin: `rings` bands from the north pole
// (+y) to the south one, `segments` slices round the middle. Smooth
// normals (straight out from the centre); texture u runs round the
// equator, v from pole to pole.
[[nodiscard]] MeshData sphere(f32 radius, u32 rings, u32 segments);

// A cylinder (or a cone's frustum) along y, centred on the origin:
// `radiusTop` at +height/2, `radiusBottom` at -height/2, `segments` round,
// with flat caps. Erebus Cradle's Mesh::cylinder (its unit cylinder is
// (0.5, 0.5, 1), its taper (0.36, 0.5, 1)).
[[nodiscard]] MeshData cylinder(f32 radiusTop, f32 radiusBottom, f32 height, u32 segments);

// The same mesh with every triangle wound the other way, normals unchanged.
// Erebus Cradle's box, sphere and cylinder are wound this way, so with
// back faces culled it shows each shape's FAR faces, lit by their outward
// normals: the darker, softer look its blocks, Cybers and guns have (a
// station's hull dark with its lamps showing through). Its ground plane is
// wound the usual way and is not passed through this.
[[nodiscard]] MeshData erebusWinding(MeshData mesh);

// A flat square of ground, `size` metres a side, centred on the origin at
// y = 0, facing up, split into segments x segments squares. For the
// Terrain surface: each vertex's uv.x is its layer weight (terrainBlend),
// a noise mask pushed toward 0 or 1 so it reads as patches of the second
// stone rather than a smear. uv.y is 0. (Erebus Cradle's level floor is
// terrainPlane(arena size, size / 2 segments, 0.06).)
[[nodiscard]] MeshData terrainPlane(f32 size, u32 segments, f32 noiseScale);

// The layer weight terrainPlane paints at world (x, z): Erebus Cradle's
// value noise, three octaves, then clamp((n - 0.42) * 2.6 + 0.5, 0, 1).
[[nodiscard]] f32 terrainBlend(f32 x, f32 z, f32 noiseScale) noexcept;

}  // namespace playground::render
