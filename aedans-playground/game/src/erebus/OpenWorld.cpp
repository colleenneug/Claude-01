// =============================================================================
//  OpenWorld.cpp — a planet's open world (OpenWorld.h). Every number is
//  ../cpp/src/World.cpp's, so the same mission builds the same world there
//  and here.
// =============================================================================

#include "playground/game/erebus/OpenWorld.h"

#include "playground/game/erebus/Content.h"

#include <algorithm>
#include <cmath>

#include <glm/common.hpp>
#include <glm/geometric.hpp>
#include <glm/vec2.hpp>

namespace playground::game::erebus {
namespace {

// Deterministic: the same mission id builds the same world on every machine.
struct Rng {
  u32 s;
  explicit Rng(u32 seed) : s(seed != 0 ? seed : 1u) {}
  u32 next() {
    s ^= s << 13;
    s ^= s >> 17;
    s ^= s << 5;
    return s;
  }
  f32 f() { return static_cast<f32>(next() >> 8) / 16777216.0f; }
  f32 range(f32 a, f32 b) { return a + (b - a) * f(); }
  i32 pick(i32 n) { return n > 0 ? static_cast<i32>(next() % static_cast<u32>(n)) : 0; }
};

u32 hashString(const std::string& s) {
  u32 h = 2166136261u;
  for (const char c : s) h = (h ^ static_cast<u8>(c)) * 16777619u;
  return h;
}

// What a biome is made of.
struct Palette {
  glm::vec3 ground{0.0f}, ground2{0.0f}, rock{0.0f}, rock2{0.0f}, glow{0.0f};
  bool glowFloor = false;  // fissures of light in the ground (lava, ice)
  f32 metallic = 0.15f, rough = 0.85f;
};

Palette paletteFor(const std::string& biome, glm::vec3 floor) {
  Palette p;
  p.ground = floor;
  if (biome == "ice") {
    p.ground2 = {0.70f, 0.80f, 0.88f};
    p.rock = {0.55f, 0.66f, 0.78f};
    p.rock2 = {0.82f, 0.90f, 0.96f};
    p.glow = {0.45f, 0.85f, 1.0f};
    p.glowFloor = true;
    p.metallic = 0.25f;
    p.rough = 0.35f;
  } else if (biome == "ash") {
    p.ground2 = {0.16f, 0.13f, 0.12f};
    p.rock = {0.20f, 0.17f, 0.16f};
    p.rock2 = {0.34f, 0.24f, 0.18f};
    p.glow = {1.0f, 0.42f, 0.12f};
    p.glowFloor = true;
  } else if (biome == "earth") {
    p.ground2 = {0.24f, 0.25f, 0.27f};  // old road
    p.rock = {0.46f, 0.45f, 0.43f};     // concrete
    p.rock2 = {0.40f, 0.26f, 0.20f};    // brick and rust
    p.glow = {1.0f, 0.78f, 0.45f};
  } else {  // dust, and anything unnamed
    p.ground2 = glm::mix(floor, glm::vec3(0.55f, 0.44f, 0.32f), 0.5f);
    p.rock = {0.46f, 0.36f, 0.28f};
    p.rock2 = {0.58f, 0.48f, 0.38f};
    p.glow = {1.0f, 0.70f, 0.35f};
  }
  return p;
}

struct Builder {
  Site& w;
  Palette pal;
  Rng rng;
  f32 half = 260.0f;

  void box(glm::vec3 lo, glm::vec3 hi, glm::vec3 tint, bool solid = true) {
    Part p;
    p.min = glm::min(lo, hi);
    p.max = glm::max(lo, hi);
    p.tint = tint;
    p.metallic = pal.metallic;
    p.roughness = pal.rough;
    p.wear = 0.9f;
    p.solid = solid;
    w.parts.push_back(p);
  }

  void glow(glm::vec3 lo, glm::vec3 hi, f32 intensity = 2.2f) {
    Part p;
    p.min = glm::min(lo, hi);
    p.max = glm::max(lo, hi);
    p.tint = pal.glow;
    p.emissive = true;
    p.emissiveIntensity = intensity;
    p.solid = false;
    p.castShadow = false;
    w.parts.push_back(p);
  }

  glm::vec3 tintVary(glm::vec3 t) { return t * rng.range(0.85f, 1.12f); }

  // A hill you can walk up: terraces 0.4 high (one step each), shrinking.
  void mound(f32 cx, f32 cz, f32 rx, f32 rz, f32 h) {
    const i32 layers = std::max(1, static_cast<i32>(std::round(h / 0.4f)));
    const glm::vec3 t = tintVary(glm::mix(pal.ground, pal.rock, 0.35f));
    for (i32 i = 0; i < layers; ++i) {
      const f32 k = 1.0f - 0.82f * static_cast<f32>(i) / static_cast<f32>(layers);
      const f32 top = 0.4f * static_cast<f32>(i + 1);
      box({cx - rx * k, 0.0f, cz - rz * k}, {cx + rx * k, top, cz + rz * k},
          glm::mix(t, pal.rock, 0.25f * static_cast<f32>(i) / static_cast<f32>(layers)));
    }
  }

  // A stair up the side of something, from the ground to `h`, heading in
  // direction (dx, dz) away from (x, z).
  void ramp(f32 x, f32 z, f32 dx, f32 dz, f32 h, f32 width) {
    const i32 steps = std::max(1, static_cast<i32>(std::ceil(h / 0.4f)));
    const f32 run = 1.1f;
    const glm::vec3 t = tintVary(pal.rock2);
    for (i32 i = 0; i < steps; ++i) {
      const f32 top = std::min(h, 0.4f * static_cast<f32>(steps - i));
      const f32 d0 = run * static_cast<f32>(i), d1 = run * static_cast<f32>(i + 1);
      const f32 sx = -dz, sz = dx;  // across the stair
      const glm::vec3 a(x + dx * d0 - sx * width * 0.5f, 0.0f, z + dz * d0 - sz * width * 0.5f);
      const glm::vec3 b(x + dx * d1 + sx * width * 0.5f, top, z + dz * d1 + sz * width * 0.5f);
      box(a, b, t);
    }
  }

  void boulder(f32 x, f32 z, f32 s) {
    const f32 h = s * rng.range(0.5f, 1.4f);
    const glm::vec3 t = tintVary(rng.f() < 0.5f ? pal.rock : pal.rock2);
    // (Two draws in one expression: the original's order, left to right.)
    const f32 za = rng.range(0.6f, 1.0f);
    const f32 zb = rng.range(0.6f, 1.0f);
    box({x - s, 0.0f, z - s * za}, {x + s, h, z + s * zb}, t);
    if (rng.f() < 0.35f) {
      const f32 s2 = s * 0.55f;
      box({x - s2, h, z - s2}, {x + s2, h + s2 * 1.2f, z + s2}, t * 0.92f);
    }
  }

  [[nodiscard]] bool clear(f32 x, f32 z, f32 r) const {
    for (const glm::vec3& lz : w.landingZones) {
      if (glm::length(glm::vec2(x - lz.x, z - lz.z)) < r + 9.0f) return false;
    }
    return std::fabs(x) < half - r - 4.0f && std::fabs(z) < half - r - 4.0f;
  }

  glm::vec2 around(const SiteRegion& g, f32 a, f32 d) const {
    return {g.centre.x + std::cos(a) * d, g.centre.z + std::sin(a) * d};
  }

  // ---- region styles -----------------------------------------------------

  void mesas(const SiteRegion& g) {
    const i32 n = 3 + rng.pick(3);
    for (i32 i = 0; i < n; ++i) {
      const f32 a = rng.range(0.0f, 6.2832f);
      const f32 d = rng.range(0.15f, 0.75f) * g.radius;
      const glm::vec2 c = around(g, a, d);
      const f32 x = c.x, z = c.y;
      const f32 sx = rng.range(7.0f, 14.0f);
      const f32 sz = rng.range(7.0f, 14.0f);
      const f32 h = rng.range(5.0f, 10.0f);
      if (!clear(x, z, std::max(sx, sz) + 12.0f)) continue;
      box({x - sx, 0.0f, z - sz}, {x + sx, h, z + sz}, tintVary(pal.rock));
      box({x - sx * 0.8f, h, z - sz * 0.8f}, {x + sx * 0.8f, h + 0.5f, z + sz * 0.8f}, tintVary(pal.rock2));
      // The way up: a stair on the side facing the middle of the world.
      const glm::vec2 out = glm::normalize(glm::vec2(-x, -z) + glm::vec2(0.001f));
      const f32 ex = std::fabs(out.x) > std::fabs(out.y) ? (out.x > 0 ? sx : -sx) : 0.0f;
      const f32 ez = std::fabs(out.x) > std::fabs(out.y) ? 0.0f : (out.y > 0 ? sz : -sz);
      const f32 dx = ex != 0.0f ? (ex > 0 ? 1.0f : -1.0f) : 0.0f;
      const f32 dz = ez != 0.0f ? (ez > 0 ? 1.0f : -1.0f) : 0.0f;
      ramp(x + ex, z + ez, dx, dz, h, 3.6f);
    }
    for (i32 i = 0; i < 10; ++i) {
      const f32 a = rng.range(0.0f, 6.2832f);
      const f32 d = rng.range(0.0f, 1.0f) * g.radius;
      const glm::vec2 c = around(g, a, d);
      if (clear(c.x, c.y, 3.0f)) boulder(c.x, c.y, rng.range(0.8f, 2.2f));
    }
  }

  void canyon(const SiteRegion& g) {
    const f32 a = rng.range(0.0f, 3.1416f);
    const glm::vec2 along(std::cos(a), std::sin(a)), across(-along.y, along.x);
    const f32 gap = rng.range(12.0f, 18.0f), len = g.radius * 1.7f;
    const glm::vec2 centre(g.centre.x, g.centre.z);
    for (i32 side = -1; side <= 1; side += 2) {
      constexpr i32 kSegs = 6;
      for (i32 k = 0; k < kSegs; ++k) {
        const f32 t0 = -len * 0.5f + len * static_cast<f32>(k) / kSegs, t1 = t0 + len / kSegs + 1.0f;
        const f32 off = gap * 0.5f + rng.range(0.0f, 4.0f);
        const f32 thick = rng.range(5.0f, 9.0f);
        const f32 h = rng.range(8.0f, 16.0f);
        const glm::vec2 c0 = centre + along * t0 + across * (off * static_cast<f32>(side));
        const glm::vec2 c1 = centre + along * t1 + across * ((off + thick) * static_cast<f32>(side));
        if (!clear((c0.x + c1.x) * 0.5f, (c0.y + c1.y) * 0.5f, 6.0f)) continue;
        box({c0.x, 0.0f, c0.y}, {c1.x, h, c1.y}, tintVary(pal.rock));
        // A ledge part way up, reached by a mound against the wall.
        if (rng.f() < 0.4f) {
          const glm::vec2 m = (c0 + c1) * 0.5f - across * (thick * 0.5f + 4.0f) * static_cast<f32>(side);
          mound(m.x, m.y, 4.0f, 4.0f, 2.4f);
        }
      }
    }
    for (i32 i = 0; i < 8; ++i) {
      const f32 t = rng.range(-0.45f, 0.45f) * len;
      const glm::vec2 p = centre + along * t + across * rng.range(-gap * 0.3f, gap * 0.3f);
      if (clear(p.x, p.y, 2.0f)) boulder(p.x, p.y, rng.range(0.7f, 1.6f));
    }
  }

  void boulders(const SiteRegion& g) {
    for (i32 i = 0; i < 34; ++i) {
      const f32 a = rng.range(0.0f, 6.2832f);
      const f32 d = std::sqrt(rng.f()) * g.radius;
      const glm::vec2 c = around(g, a, d);
      if (clear(c.x, c.y, 4.0f)) boulder(c.x, c.y, rng.range(0.8f, 3.4f));
    }
    for (i32 i = 0; i < 3; ++i) {
      const f32 a = rng.range(0.0f, 6.2832f);
      const f32 d = rng.range(0.2f, 0.8f) * g.radius;
      const glm::vec2 c = around(g, a, d);
      if (clear(c.x, c.y, 10.0f)) {
        const f32 rx = rng.range(6.0f, 10.0f);
        const f32 rz = rng.range(6.0f, 10.0f);
        const f32 h = rng.range(1.6f, 3.2f);
        mound(c.x, c.y, rx, rz, h);
      }
    }
  }

  void ruins(const SiteRegion& g) {
    const glm::vec3 wall = pal.rock, brick = pal.rock2;
    const i32 n = 5 + rng.pick(3);
    for (i32 i = 0; i < n; ++i) {
      const f32 a = rng.range(0.0f, 6.2832f);
      const f32 d = rng.range(0.1f, 0.8f) * g.radius;
      const glm::vec2 c = around(g, a, d);
      const f32 x = c.x, z = c.y;
      const f32 hx = rng.range(5.0f, 9.0f);
      const f32 hz = rng.range(5.0f, 9.0f);
      constexpr f32 T = 0.6f;
      if (!clear(x, z, std::max(hx, hz) + 2.0f)) continue;
      const glm::vec3 t = tintVary(rng.f() < 0.5f ? wall : brick);
      // Four broken walls, each in three pieces of different heights with a
      // doorway's gap somewhere.
      for (i32 sideI = 0; sideI < 4; ++sideI) {
        const i32 door = rng.pick(3);
        for (i32 k = 0; k < 3; ++k) {
          if (k == door) continue;
          const f32 h = rng.range(2.0f, 7.0f);
          const f32 u0 = -1.0f + 2.0f * static_cast<f32>(k) / 3.0f, u1 = u0 + 2.0f / 3.0f;
          if (sideI < 2) {
            const f32 zz = sideI == 0 ? z - hz : z + hz;
            box({x + hx * u0, 0.0f, zz - T * 0.5f}, {x + hx * u1, h, zz + T * 0.5f}, t);
          } else {
            const f32 xx = sideI == 2 ? x - hx : x + hx;
            box({xx - T * 0.5f, 0.0f, z + hz * u0}, {xx + T * 0.5f, h, z + hz * u1}, t);
          }
        }
      }
      // Rubble inside, low enough to climb.
      box({x - hx * 0.4f, 0.0f, z - hz * 0.3f}, {x + hx * 0.1f, 0.4f, z + hz * 0.2f}, t * 0.8f);
      box({x - hx * 0.3f, 0.0f, z - hz * 0.2f}, {x - hx * 0.05f, 0.8f, z + hz * 0.05f}, t * 0.75f);
    }
    // Wrecks and dead lamps along an old road.
    const f32 ra = rng.range(0.0f, 3.1416f);
    const glm::vec2 along(std::cos(ra), std::sin(ra));
    for (i32 i = 0; i < 6; ++i) {
      const f32 t = rng.range(-0.8f, 0.8f) * g.radius;
      const glm::vec2 p = glm::vec2(g.centre.x, g.centre.z) + along * t + glm::vec2(-along.y, along.x) * rng.range(-5.0f, 5.0f);
      if (!clear(p.x, p.y, 3.0f)) continue;
      if (rng.f() < 0.6f) {
        box({p.x - 2.1f, 0.0f, p.y - 1.0f}, {p.x + 2.1f, 1.3f, p.y + 1.0f}, tintVary(glm::vec3(0.30f, 0.20f, 0.16f)));
      } else {
        box({p.x - 0.15f, 0.0f, p.y - 0.15f}, {p.x + 0.15f, 5.5f, p.y + 0.15f}, glm::vec3(0.22f));
        glow({p.x - 0.35f, 5.3f, p.y - 0.35f}, {p.x + 0.35f, 5.6f, p.y + 0.35f}, 1.6f);
      }
    }
  }

  void crater(const SiteRegion& g) {
    const f32 r = g.radius * 0.6f;
    constexpr i32 kN = 14;
    for (i32 i = 0; i < kN; ++i) {
      const f32 a = 6.2832f * static_cast<f32>(i) / kN + rng.range(-0.1f, 0.1f);
      const glm::vec2 c = around(g, a, r);
      if (clear(c.x, c.y, 6.0f)) {
        const f32 rx = rng.range(5.0f, 8.0f);
        const f32 rz = rng.range(5.0f, 8.0f);
        const f32 h = rng.range(2.0f, 4.4f);
        mound(c.x, c.y, rx, rz, h);
      }
    }
    // What came down: a glowing core and its broken shell.
    glow({g.centre.x - 3.0f, 0.0f, g.centre.z - 3.0f}, {g.centre.x + 3.0f, 0.15f, g.centre.z + 3.0f}, 3.0f);
    for (i32 i = 0; i < 6; ++i) {
      const f32 a = rng.range(0.0f, 6.2832f);
      const f32 d = rng.range(4.0f, 9.0f);
      boulder(g.centre.x + std::cos(a) * d, g.centre.z + std::sin(a) * d, rng.range(0.8f, 2.0f));
    }
  }

  void spires(const SiteRegion& g) {
    for (i32 i = 0; i < 16; ++i) {
      const f32 a = rng.range(0.0f, 6.2832f);
      const f32 d = std::sqrt(rng.f()) * g.radius;
      const glm::vec2 c = around(g, a, d);
      const f32 x = c.x, z = c.y;
      const f32 s = rng.range(1.0f, 2.6f);
      const f32 h = rng.range(8.0f, 24.0f);
      if (!clear(x, z, s + 2.0f)) continue;
      box({x - s, 0.0f, z - s}, {x + s, h, z + s}, tintVary(rng.f() < 0.5f ? pal.rock : pal.rock2));
      box({x - s * 0.6f, h, z - s * 0.6f}, {x + s * 0.6f, h + s * 1.5f, z + s * 0.6f}, tintVary(pal.rock2));
      // Crystals, or embers, at the foot.
      if (rng.f() < 0.6f) glow({x + s, 0.0f, z - 0.3f}, {x + s + 0.6f, rng.range(0.6f, 1.6f), z + 0.3f}, 2.6f);
    }
  }

  void dunes(const SiteRegion& g) {
    for (i32 i = 0; i < 7; ++i) {
      const f32 a = rng.range(0.0f, 6.2832f);
      const f32 d = rng.range(0.0f, 0.85f) * g.radius;
      const glm::vec2 c = around(g, a, d);
      const bool longX = rng.f() < 0.5f;
      const f32 rl = rng.range(12.0f, 22.0f);
      const f32 rs = rng.range(4.0f, 7.0f);
      if (clear(c.x, c.y, rl)) mound(c.x, c.y, longX ? rl : rs, longX ? rs : rl, rng.range(1.2f, 3.2f));
    }
  }

  // Lines of light in the ground: lava on an ash world, meltwater under ice.
  void fissures(const SiteRegion& g) {
    for (i32 k = 0; k < 4; ++k) {
      const f32 px = rng.range(-0.5f, 0.5f);
      const f32 pz = rng.range(-0.5f, 0.5f);
      glm::vec2 p(g.centre.x + px * g.radius, g.centre.z + pz * g.radius);
      f32 a = rng.range(0.0f, 6.2832f);
      for (i32 i = 0; i < 7; ++i) {
        const glm::vec2 q = p + glm::vec2(std::cos(a), std::sin(a)) * rng.range(5.0f, 9.0f);
        const glm::vec2 lo = glm::min(p, q) - glm::vec2(0.5f), hi = glm::max(p, q) + glm::vec2(0.5f);
        if (clear((lo.x + hi.x) * 0.5f, (lo.y + hi.y) * 0.5f, 1.0f)) glow({lo.x, 0.0f, lo.y}, {hi.x, 0.06f, hi.y}, 2.4f);
        p = q;
        a += rng.range(-0.8f, 0.8f);
      }
    }
    boulders(SiteRegion{g.name, g.style, g.centre, g.radius * 0.7f});
  }

  void region(const SiteRegion& g) {
    // The ground of the region, a shade apart from the plain around it.
    box({g.centre.x - g.radius, -0.02f, g.centre.z - g.radius}, {g.centre.x + g.radius, 0.0f, g.centre.z + g.radius},
        tintVary(pal.ground2), false);
    if (g.style == "mesas") mesas(g);
    else if (g.style == "canyon") canyon(g);
    else if (g.style == "boulders") boulders(g);
    else if (g.style == "ruins") ruins(g);
    else if (g.style == "crater") crater(g);
    else if (g.style == "spires") spires(g);
    else if (g.style == "dunes") dunes(g);
    else if (g.style == "fissures") fissures(g);
    else boulders(g);
  }
};

}  // namespace

std::vector<std::pair<std::string, std::string>> defaultWorldRegions(const std::string& biome) {
  if (biome == "ice")
    return {{"spires", "THE NEEDLES"}, {"crater", "STARFALL BASIN"}, {"canyon", "THE BLUE CUT"},
            {"fissures", "MELTWATER FLATS"}, {"mesas", "THE SHELVES"}};
  if (biome == "ash")
    return {{"fissures", "THE BURNING FLATS"}, {"mesas", "CINDER STAIR"}, {"canyon", "THE FURNACE ROAD"},
            {"spires", "SMOKESTACKS"}, {"crater", "THE BLAST SCAR"}};
  if (biome == "earth")
    return {{"ruins", "OLD TOWN"}, {"ruins", "THE CAR PARK"}, {"boulders", "THE CUTTING"},
            {"mesas", "THE OVERPASS"}, {"crater", "WHERE THE FIRST ONE LANDED"}};
  return {{"dunes", "THE DRIFTS"}, {"mesas", "THE TABLES"}, {"canyon", "DRY RIVER"}, {"boulders", "THE SCREE"},
          {"crater", "THE BOWL"}};
}

Site buildOpenWorldSite(const MissionDef& m) {
  Site out;
  out.openWorld = true;
  const f32 H = std::max(120.0f, m.worldHalf);
  out.arenaHalf = H;
  Builder b{out, paletteFor(m.biome, m.floorColour), Rng(hashString(m.id) ^ 0x51ed270bu), H};

  // The ground, under everything.
  b.box({-H - 20.0f, -0.4f, -H - 20.0f}, {H + 20.0f, 0.0f, H + 20.0f}, m.floorColour);

  // The landing ground in the middle, and the zones you come down in.
  SiteRegion hub;
  hub.name = m.landingName.empty() ? std::string("THE LANDING") : m.landingName;
  hub.style = "landing";
  hub.radius = H * 0.2f;
  out.regions.push_back(hub);
  out.landingZones.push_back({0.0f, 0.0f, 0.0f});
  for (i32 k = 0; k < 4; ++k) {
    const f32 a = 0.785f + 1.5708f * static_cast<f32>(k);
    out.landingZones.push_back({std::cos(a) * H * 0.62f, 0.0f, std::sin(a) * H * 0.62f});
  }
  for (const glm::vec3& lz : out.landingZones) {
    b.box({lz.x - 4.0f, 0.0f, lz.z - 4.0f}, {lz.x + 4.0f, 0.12f, lz.z + 4.0f}, glm::vec3(0.20f, 0.22f, 0.26f));
    b.glow({lz.x - 4.2f, 0.0f, lz.z - 4.2f}, {lz.x + 4.2f, 0.14f, lz.z - 3.9f}, 2.0f);
    b.glow({lz.x - 4.2f, 0.0f, lz.z + 3.9f}, {lz.x + 4.2f, 0.14f, lz.z + 4.2f}, 2.0f);
  }

  // The named regions, in a ring round the middle.
  std::vector<std::pair<std::string, std::string>> list = m.regions;
  if (list.empty()) list = defaultWorldRegions(m.biome);
  const i32 n = static_cast<i32>(list.size());
  for (i32 i = 0; i < n; ++i) {
    SiteRegion g;
    g.style = list[static_cast<usize>(i)].first;
    g.name = list[static_cast<usize>(i)].second;
    const f32 a = 6.2832f * static_cast<f32>(i) / static_cast<f32>(n) + b.rng.range(-0.15f, 0.15f);
    const f32 d = H * b.rng.range(0.50f, 0.66f);
    g.centre = {std::cos(a) * d, 0.0f, std::sin(a) * d};
    g.radius = H * (n > 5 ? 0.24f : 0.28f);
    out.regions.push_back(g);
    b.region(g);
  }
  // Between the regions, the odd rock, so the plain is never quite empty.
  for (i32 i = 0; i < 40; ++i) {
    const f32 x = b.rng.range(-H, H);
    const f32 z = b.rng.range(-H, H);
    bool inRegion = false;
    for (usize r = 1; r < out.regions.size(); ++r) {
      inRegion |= glm::length(glm::vec2(x - out.regions[r].centre.x, z - out.regions[r].centre.z)) < out.regions[r].radius;
    }
    if (!inRegion && b.clear(x, z, 3.0f)) b.boulder(x, z, b.rng.range(0.6f, 2.0f));
  }

  // Cliffs all the way round: the edge of the world is a wall you can see.
  constexpr i32 kSegs = 18;
  for (i32 side = 0; side < 4; ++side) {
    for (i32 k = 0; k < kSegs; ++k) {
      const f32 u0 = -H - 10.0f + (2.0f * H + 20.0f) * static_cast<f32>(k) / kSegs;
      const f32 u1 = u0 + (2.0f * H + 20.0f) / kSegs + 0.5f;
      const f32 h = b.rng.range(18.0f, 34.0f);
      const f32 t = b.rng.range(8.0f, 14.0f);
      const glm::vec3 tint = b.tintVary(b.pal.rock);
      if (side == 0) b.box({u0, 0.0f, -H - t}, {u1, h, -H}, tint);
      else if (side == 1) b.box({u0, 0.0f, H}, {u1, h, H + t}, tint);
      else if (side == 2) b.box({-H - t, 0.0f, u0}, {-H, h, u1}, tint);
      else b.box({H, 0.0f, u0}, {H + t, h, u1}, tint);
    }
  }

  out.title = m.name;
  out.subtitle = hub.name;
  out.playerSpawn = out.landingZones.front();
  out.playerYawDegrees = 90.0f;
  out.floorY = 0.0f;
  return out;
}

}  // namespace playground::game::erebus
