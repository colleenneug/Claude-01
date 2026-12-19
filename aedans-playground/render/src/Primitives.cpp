// =============================================================================
//  Primitives.cpp — box, sphere and terrain meshes (render/Primitives.h).
// =============================================================================

#include "playground/render/Primitives.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>

#include <glm/geometric.hpp>

namespace playground::render {
namespace {

// Erebus Cradle's hash-based value noise (../cpp/src/Mesh.cpp), kept exactly,
// sin hash and all, so a ported level paints the same terrain patches.
f32 hash(f32 x, f32 y) noexcept {
  const f32 n = std::sin(x * 127.1f + y * 311.7f) * 43758.5453f;
  return n - std::floor(n);
}

f32 smooth(f32 t) noexcept { return t * t * (3.0f - 2.0f * t); }

f32 valueNoise(f32 x, f32 y) noexcept {
  const f32 xi = std::floor(x);
  const f32 yi = std::floor(y);
  const f32 xf = smooth(x - xi);
  const f32 yf = smooth(y - yi);
  const f32 a = hash(xi, yi);
  const f32 b = hash(xi + 1, yi);
  const f32 c = hash(xi, yi + 1);
  const f32 d = hash(xi + 1, yi + 1);
  return (a * (1 - xf) + b * xf) * (1 - yf) + (c * (1 - xf) + d * xf) * yf;
}

f32 fbm(f32 x, f32 y) noexcept {
  return valueNoise(x, y) * 0.6f + valueNoise(x * 2.7f, y * 2.7f) * 0.27f + valueNoise(x * 6.1f, y * 6.1f) * 0.13f;
}

}  // namespace

f32 terrainBlend(f32 x, f32 z, f32 noiseScale) noexcept {
  const f32 n = fbm(x * noiseScale, z * noiseScale);
  return std::clamp((n - 0.42f) * 2.6f + 0.5f, 0.0f, 1.0f);
}

MeshData box(f32 width, f32 height, f32 depth) {
  const glm::vec3 half = 0.5f * glm::vec3(width, height, depth);
  MeshData mesh;
  mesh.vertices.reserve(24);
  mesh.indices.reserve(36);
  constexpr std::array<glm::vec3, 6> kNormals{{{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}}};
  for (const glm::vec3 n : kNormals) {
    // (u, v, n) right-handed, so corners in (u, v) order are anticlockwise seen from outside.
    const glm::vec3 u = std::fabs(n.y) > 0.5f ? glm::vec3(1, 0, 0) : glm::vec3(0, 1, 0);
    const glm::vec3 v = glm::cross(n, u);
    const u32 base = static_cast<u32>(mesh.vertices.size());
    for (const glm::vec2 c : {glm::vec2(-1, -1), glm::vec2(1, -1), glm::vec2(1, 1), glm::vec2(-1, 1)}) {
      mesh.vertices.push_back({.position = (n + c.x * u + c.y * v) * half, .normal = n,
                               .tangent = glm::vec4(u, 1.0f), .uv = (c + 1.0f) * 0.5f});
    }
    for (const u32 i : {0u, 1u, 2u, 0u, 2u, 3u}) mesh.indices.push_back(base + i);
  }
  return mesh;
}

MeshData sphere(f32 radius, u32 rings, u32 segments) {
  rings = std::max(rings, 2u);
  segments = std::max(segments, 3u);
  MeshData mesh;
  mesh.vertices.reserve(static_cast<usize>(rings + 1) * (segments + 1));
  for (u32 ring = 0; ring <= rings; ++ring) {
    const f32 v = static_cast<f32>(ring) / static_cast<f32>(rings);
    const f32 phi = v * std::numbers::pi_v<f32>;  // 0 at the north pole
    for (u32 seg = 0; seg <= segments; ++seg) {
      const f32 u = static_cast<f32>(seg) / static_cast<f32>(segments);
      const f32 theta = u * 2.0f * std::numbers::pi_v<f32>;
      const glm::vec3 n{std::sin(phi) * std::cos(theta), std::cos(phi), std::sin(phi) * std::sin(theta)};
      // The way u grows: round the equator (defined at the poles too).
      const glm::vec3 t{-std::sin(theta), 0.0f, std::cos(theta)};
      mesh.vertices.push_back({.position = n * radius, .normal = n, .tangent = glm::vec4(t, 1.0f), .uv = {u, v}});
    }
  }
  const u32 stride = segments + 1;
  mesh.indices.reserve(static_cast<usize>(rings) * segments * 6);
  for (u32 ring = 0; ring < rings; ++ring) {
    for (u32 seg = 0; seg < segments; ++seg) {
      const u32 a = ring * stride + seg;  // this ring
      const u32 b = a + stride;           // the next ring down
      mesh.indices.insert(mesh.indices.end(), {a, a + 1, b, b, a + 1, b + 1});
    }
  }
  return mesh;
}

MeshData cylinder(f32 radiusTop, f32 radiusBottom, f32 height, u32 segments) {
  segments = std::max(segments, 3u);
  MeshData mesh;
  const f32 half = height * 0.5f;
  const f32 slope = height > 0.0f ? (radiusBottom - radiusTop) / height : 0.0f;  // the side's lean
  const f32 tau = 2.0f * std::numbers::pi_v<f32>;
  for (u32 i = 0; i <= segments; ++i) {
    const f32 u = static_cast<f32>(i) / static_cast<f32>(segments);
    const f32 c = std::cos(u * tau), sn = std::sin(u * tau);
    const glm::vec3 n = glm::normalize(glm::vec3(c, slope, sn));
    const glm::vec4 t{-sn, 0.0f, c, 1.0f};
    mesh.vertices.push_back({.position = {c * radiusTop, half, sn * radiusTop}, .normal = n, .tangent = t, .uv = {u, 0.0f}});
    mesh.vertices.push_back({.position = {c * radiusBottom, -half, sn * radiusBottom}, .normal = n, .tangent = t, .uv = {u, 1.0f}});
  }
  for (u32 i = 0; i < segments; ++i) {
    const u32 a = i * 2, b = a + 1, c = a + 2, d = a + 3;
    mesh.indices.insert(mesh.indices.end(), {a, c, b, b, c, d});
  }
  // The caps: fans, flat.
  for (const f32 side : {1.0f, -1.0f}) {
    const f32 r = side > 0.0f ? radiusTop : radiusBottom;
    const glm::vec3 n{0.0f, side, 0.0f};
    const auto centre = static_cast<u32>(mesh.vertices.size());
    mesh.vertices.push_back({.position = {0.0f, half * side, 0.0f}, .normal = n, .tangent = {1.0f, 0.0f, 0.0f, 1.0f}, .uv = {0.5f, 0.5f}});
    const auto start = static_cast<u32>(mesh.vertices.size());
    for (u32 i = 0; i <= segments; ++i) {
      const f32 a = static_cast<f32>(i) / static_cast<f32>(segments) * tau;
      mesh.vertices.push_back({.position = {std::cos(a) * r, half * side, std::sin(a) * r}, .normal = n,
                               .tangent = {1.0f, 0.0f, 0.0f, 1.0f}, .uv = {0.5f + 0.5f * std::cos(a), 0.5f + 0.5f * std::sin(a)}});
    }
    for (u32 i = 0; i < segments; ++i) {
      if (side > 0.0f) mesh.indices.insert(mesh.indices.end(), {centre, start + i + 1, start + i});
      else mesh.indices.insert(mesh.indices.end(), {centre, start + i, start + i + 1});
    }
  }
  return mesh;
}

MeshData erebusWinding(MeshData mesh) {
  for (usize i = 0; i + 2 < mesh.indices.size(); i += 3) std::swap(mesh.indices[i + 1], mesh.indices[i + 2]);
  return mesh;
}

MeshData terrainPlane(f32 size, u32 segments, f32 noiseScale) {
  segments = std::max(segments, 1u);
  MeshData mesh;
  const f32 half = size * 0.5f;
  mesh.vertices.reserve(static_cast<usize>(segments + 1) * (segments + 1));
  for (u32 z = 0; z <= segments; ++z) {
    for (u32 x = 0; x <= segments; ++x) {
      const f32 wx = static_cast<f32>(x) / static_cast<f32>(segments) * size - half;
      const f32 wz = static_cast<f32>(z) / static_cast<f32>(segments) * size - half;
      mesh.vertices.push_back({.position = {wx, 0.0f, wz}, .normal = {0.0f, 1.0f, 0.0f},
                               .tangent = {1.0f, 0.0f, 0.0f, 1.0f}, .uv = {terrainBlend(wx, wz, noiseScale), 0.0f}});
    }
  }
  const u32 stride = segments + 1;
  mesh.indices.reserve(static_cast<usize>(segments) * segments * 6);
  for (u32 z = 0; z < segments; ++z) {
    for (u32 x = 0; x < segments; ++x) {
      const u32 a = z * stride + x;
      const u32 b = a + stride;
      mesh.indices.insert(mesh.indices.end(), {a, b, a + 1, b, b + 1, a + 1});  // anticlockwise seen from above
    }
  }
  return mesh;
}

}  // namespace playground::render
