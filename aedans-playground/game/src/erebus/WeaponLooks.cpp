// =============================================================================
//  WeaponLooks.cpp — every weapon's own look (Content.h WeaponLook), rolled
//  from its maker and id exactly as ../cpp/src/Content.cpp rolls it; a look
//  already taken is rolled again.
// =============================================================================

#include "playground/game/erebus/Content.h"

#include <format>
#include <set>

namespace playground::game::erebus {
namespace {

struct Palette {
  std::vector<glm::vec3> body, trim, accent;
  f32 metallic, roughness;
};

const Palette& paletteFor(const std::string& maker) {
  static const Palette ka{{{0.30f, 0.32f, 0.22f}, {0.42f, 0.36f, 0.26f}, {0.24f, 0.26f, 0.24f}, {0.36f, 0.34f, 0.30f}},
                          {{0.12f, 0.12f, 0.11f}, {0.20f, 0.17f, 0.12f}, {0.30f, 0.27f, 0.20f}},
                          {{1.0f, 0.72f, 0.25f}, {0.55f, 1.0f, 0.45f}, {1.0f, 0.45f, 0.25f}}, 0.45f, 0.65f};
  static const Palette cw{{{0.22f, 0.26f, 0.32f}, {0.18f, 0.20f, 0.24f}, {0.30f, 0.32f, 0.36f}, {0.20f, 0.24f, 0.30f}},
                          {{0.70f, 0.36f, 0.12f}, {0.10f, 0.11f, 0.13f}, {0.44f, 0.46f, 0.50f}},
                          {{1.0f, 0.55f, 0.15f}, {0.40f, 0.85f, 1.0f}, {1.0f, 0.85f, 0.40f}}, 0.85f, 0.40f};
  static const Palette hal{{{0.82f, 0.80f, 0.74f}, {0.70f, 0.72f, 0.74f}, {0.88f, 0.86f, 0.82f}, {0.60f, 0.64f, 0.70f}},
                           {{0.70f, 0.56f, 0.24f}, {0.16f, 0.16f, 0.18f}, {0.50f, 0.52f, 0.56f}},
                           {{1.0f, 0.85f, 0.40f}, {0.50f, 0.80f, 1.0f}, {1.0f, 1.0f, 1.0f}}, 0.55f, 0.30f};
  static const Palette br{{{0.07f, 0.07f, 0.08f}, {0.12f, 0.10f, 0.10f}, {0.16f, 0.16f, 0.15f}, {0.10f, 0.11f, 0.12f}},
                          {{0.50f, 0.08f, 0.06f}, {0.28f, 0.28f, 0.28f}, {0.36f, 0.24f, 0.12f}},
                          {{1.0f, 0.20f, 0.12f}, {1.0f, 0.55f, 0.15f}, {0.95f, 0.95f, 0.90f}}, 0.80f, 0.55f};
  static const Palette ves{{{0.10f, 0.40f, 0.42f}, {0.34f, 0.16f, 0.46f}, {0.12f, 0.20f, 0.42f}, {0.46f, 0.12f, 0.24f}},
                           {{0.85f, 0.85f, 0.88f}, {0.10f, 0.10f, 0.12f}, {0.90f, 0.70f, 0.10f}},
                           {{0.30f, 1.0f, 0.90f}, {1.0f, 0.35f, 0.85f}, {0.60f, 0.50f, 1.0f}}, 0.60f, 0.35f};
  static const Palette salv{{{0.34f, 0.18f, 0.10f}, {0.26f, 0.22f, 0.18f}, {0.20f, 0.14f, 0.12f}, {0.30f, 0.26f, 0.20f}},
                            {{0.12f, 0.20f, 0.22f}, {0.40f, 0.30f, 0.18f}, {0.14f, 0.14f, 0.14f}},
                            {{0.25f, 0.95f, 1.0f}, {0.40f, 1.0f, 0.55f}, {0.95f, 0.30f, 1.0f}}, 0.65f, 0.75f};
  static const Palette ch{{{0.78f, 0.74f, 0.68f}, {0.66f, 0.62f, 0.72f}, {0.86f, 0.84f, 0.88f}, {0.56f, 0.50f, 0.62f}},
                          {{0.30f, 0.20f, 0.40f}, {0.60f, 0.56f, 0.50f}, {0.12f, 0.10f, 0.16f}},
                          {{0.75f, 0.45f, 1.0f}, {1.0f, 1.0f, 1.0f}, {0.45f, 0.60f, 1.0f}}, 0.40f, 0.30f};
  static const Palette issue{{{0.14f, 0.155f, 0.185f}, {0.20f, 0.22f, 0.20f}, {0.24f, 0.22f, 0.20f}, {0.12f, 0.12f, 0.14f}},
                             {{0.10f, 0.11f, 0.13f}, {0.30f, 0.26f, 0.20f}, {0.40f, 0.42f, 0.44f}},
                             {{0.45f, 0.90f, 1.0f}, {1.0f, 0.70f, 0.30f}, {0.60f, 1.0f, 0.60f}}, 0.85f, 0.45f};
  if (maker == "KOUROU ARMS") return ka;
  if (maker == "CRADLE WORKS") return cw;
  if (maker == "HALCYON") return hal;
  if (maker == "BRANDT") return br;
  if (maker == "VESPER") return ves;
  if (maker == "CYBER SALVAGE") return salv;
  if (maker == "CHOIR") return ch;
  return issue;
}

WeaponLook rollLook(const WeaponDef& w, u32 salt) {
  u32 h = 2166136261u ^ (salt * 0x9e3779b9u);
  for (const char c : w.id) h = (h ^ static_cast<u8>(c)) * 16777619u;
  auto pick = [&](i32 n) {
    h ^= h >> 15;
    h *= 0x2c1b3c6du;
    h ^= h >> 12;
    return static_cast<i32>(h % static_cast<u32>(n));
  };
  const Palette& p = paletteFor(w.maker);
  WeaponLook L;
  const f32 shade = 0.80f + 0.08f * static_cast<f32>(pick(6));
  L.body = p.body[static_cast<usize>(pick(static_cast<i32>(p.body.size())))] * shade;
  L.trim = p.trim[static_cast<usize>(pick(static_cast<i32>(p.trim.size())))];
  L.accent = p.accent[static_cast<usize>(pick(static_cast<i32>(p.accent.size())))];
  L.metallic = p.metallic;
  L.roughness = p.roughness;
  L.muzzle = pick(4);
  L.optic = pick(4);
  L.under = pick(3);
  L.mag = pick(3);
  L.stock = pick(3);
  L.band = pick(2) == 1;
  L.slideCuts = pick(2) == 1;
  // Better guns come better fitted.
  if (w.tier >= 4 && L.optic == 0) L.optic = 1 + pick(3);
  if (w.hasColour) L.body = w.colour;
  if (w.hasAccent) L.accent = w.accent;
  return L;
}

std::string lookKey(const WeaponDef& w, const WeaponLook& L) {
  return std::format("{}|{:.2f},{:.2f},{:.2f}|{:.2f},{:.2f},{:.2f}|{:.2f},{:.2f},{:.2f}|{}{}{}{}{}{}{}", w.shape,
                     L.body.x, L.body.y, L.body.z, L.trim.x, L.trim.y, L.trim.z, L.accent.x, L.accent.y, L.accent.z,
                     L.muzzle, L.optic, L.under, L.mag, L.stock, static_cast<int>(L.band),
                     static_cast<int>(L.slideCuts));
}

}  // namespace

void assignWeaponLooks(std::vector<WeaponDef>& weapons) {
  // In id order (the library keeps them sorted), so the rolls are the same
  // on every machine.
  std::set<std::string> taken;
  for (WeaponDef& w : weapons) {
    for (u32 salt = 0; salt < 64; ++salt) {
      w.look = rollLook(w, salt);
      if (taken.insert(lookKey(w, w.look)).second) break;
    }
  }
}

std::string weaponLookKey(const WeaponDef& w) { return lookKey(w, w.look); }

}  // namespace playground::game::erebus
