// =============================================================================
//  Stations.cpp — THE CRADLE, and the hook for sites beyond the missions'
//  own (Stations.h). Every number is ../cpp/src/Station.cpp's.
// =============================================================================

#include "playground/game/erebus/Stations.h"

#include "playground/game/erebus/OpenWorld.h"

#include <algorithm>
#include <cmath>
#include <vector>

#include <glm/geometric.hpp>

namespace playground::game::erebus {
namespace {

constexpr f32 DECK_A = kCradleDeckA, DECK_B = kCradleDeckB, DECK_C = kCradleDeckC;
constexpr f32 CEIL = 22.0f;
constexpr f32 RISE = 0.29f;  // one stair step, under kStepHeight

const glm::vec3 HULL(0.30f, 0.33f, 0.38f);
const glm::vec3 DECKM(0.24f, 0.26f, 0.30f);
const glm::vec3 GRATE(0.19f, 0.21f, 0.25f);
const glm::vec3 DARK(0.09f, 0.10f, 0.13f);
const glm::vec3 PIPE(0.38f, 0.40f, 0.45f);
const glm::vec3 PANE(0.05f, 0.07f, 0.11f);
const glm::vec3 PAINT(0.42f, 0.36f, 0.26f);
const glm::vec3 WARM(0.87f, 0.94f, 1.0f);
const glm::vec3 CYAN(0.37f, 0.92f, 1.0f);

struct Hole {
  f32 x0, x1, z0, z1;
};

// Station.cpp's Builder: rooms as the extents they fill.
struct Builder {
  std::vector<Part> parts;

  void box(f32 x0, f32 x1, f32 y0, f32 y1, f32 z0, f32 z1, glm::vec3 tint, bool solid = true, f32 metallic = 0.5f,
           f32 rough = 0.5f) {
    Part p;
    p.min = {std::min(x0, x1), std::min(y0, y1), std::min(z0, z1)};
    p.max = {std::max(x0, x1), std::max(y0, y1), std::max(z0, z1)};
    p.tint = tint;
    p.metallic = metallic;
    p.roughness = rough;
    p.wear = 0.7f;
    p.solid = solid;
    parts.push_back(p);
  }

  void lit(f32 x0, f32 x1, f32 y0, f32 y1, f32 z0, f32 z1, glm::vec3 tint, f32 intensity) {
    Part p;
    p.min = {std::min(x0, x1), std::min(y0, y1), std::min(z0, z1)};
    p.max = {std::max(x0, x1), std::max(y0, y1), std::max(z0, z1)};
    p.tint = tint;
    p.emissive = true;
    p.emissiveIntensity = intensity;
    p.solid = false;
    p.castShadow = false;
    parts.push_back(p);
  }

  void plate(f32 x0, f32 x1, f32 z0, f32 z1, f32 y, glm::vec3 tint) {
    box(x0, x1, y - 0.4f, y, z0, z1, tint, true, 0.35f, 0.62f);
  }

  // A deck plate with holes cut in it (the atrium, and a well over each
  // flight): cut on every hole edge and lay the cells no hole covers.
  void plateWith(f32 x0, f32 x1, f32 z0, f32 z1, f32 y, const std::vector<Hole>& holes, glm::vec3 tint) {
    std::vector<f32> xs{x0, x1}, zs{z0, z1};
    for (const Hole& h : holes) {
      for (f32 v : {h.x0, h.x1}) {
        if (v > x0 && v < x1) xs.push_back(v);
      }
      for (f32 v : {h.z0, h.z1}) {
        if (v > z0 && v < z1) zs.push_back(v);
      }
    }
    std::sort(xs.begin(), xs.end());
    std::sort(zs.begin(), zs.end());
    for (usize i = 0; i + 1 < xs.size(); ++i) {
      for (usize j = 0; j + 1 < zs.size(); ++j) {
        const f32 ax = xs[i], bx = xs[i + 1], az = zs[j], bz = zs[j + 1];
        if (bx - ax < 0.01f || bz - az < 0.01f) continue;
        const f32 cx = (ax + bx) * 0.5f, cz = (az + bz) * 0.5f;
        const bool covered = std::any_of(holes.begin(), holes.end(), [&](const Hole& h) {
          return cx > h.x0 && cx < h.x1 && cz > h.z0 && cz < h.z1;
        });
        if (!covered) plate(ax, bx, az, bz, y, tint);
      }
    }
  }

  void rail(f32 x0, f32 x1, f32 z0, f32 z1, f32 y) { box(x0, x1, y, y + 1.05f, z0, z1, PIPE, true, 0.8f, 0.3f); }

  // Each flight, for the stairs model (buildCradle): its first step, how
  // many, and which way it climbs.
  struct Flight {
    usize first = 0, count = 0;
    bool climbsToPlusZ = true;
  };
  std::vector<Flight> flights;

  void stairs(f32 x0, f32 x1, f32 zFrom, f32 zTo, f32 yFrom, f32 yTo) {
    const int n = static_cast<int>(std::lround((yTo - yFrom) / RISE));
    if (n <= 0) return;
    flights.push_back({parts.size(), static_cast<usize>(n), zTo > zFrom});
    const f32 dz = (zTo - zFrom) / static_cast<f32>(n);
    for (int i = 0; i < n; ++i) {
      const f32 y = yFrom + RISE * static_cast<f32>(i + 1);
      const f32 za = zFrom + dz * static_cast<f32>(i), zb = zFrom + dz * static_cast<f32>(i + 1);
      box(x0, x1, y - RISE - 0.25f, y, std::min(za, zb), std::max(za, zb), DECKM, true, 0.35f, 0.62f);
    }
  }
};

}  // namespace

void buildCradle(Site& site) {
  Builder b;
  // ---------- deck A: concourse floor, arrivals, airlock, quartermaster bay
  b.plate(-20, 20, -26, 26, DECK_A, DECKM);
  b.plate(-11, 11, -54, -26, DECK_A, GRATE);  // UNITY, arrivals
  b.plate(-9, 9, 26, 46, DECK_A, GRATE);      // QUEST, the airlock
  b.plate(20, 42, -10, 14, DECK_A, GRATE);    // ZVEZDA side bay

  // ---------- deck B: a gallery ring round the open middle
  const std::vector<Hole> wellB = {{-13, 13, -19, 19}, {-23, -15, -16, 8}, {15, 23, -8, 16}};
  b.plateWith(-28, 28, -34, 34, DECK_B, wellB, DECKM);
  b.plate(-46, -28, -8, 12, DECK_B, GRATE);  // COLUMBUS arm
  b.plate(28, 46, -8, 12, DECK_B, GRATE);    // KIBO arm

  // ---------- deck C: a smaller ring, and the cupola off the port side
  const std::vector<Hole> wellC = {{-13, 13, -19, 19}, {-22, -15, 4, 28}, {15, 22, -28, -4}};
  b.plateWith(-24, 24, -30, 30, DECK_C, wellC, DECKM);
  b.plate(-30, -24, -20, -14, DECK_C, GRATE);  // the neck you walk in along
  // ...and the floor becomes the window: the cupola looks down.
  b.box(-43.4f, -30, DECK_C - 0.3f, DECK_C, -25.4f, -12.6f, PANE, true, 0.9f, 0.08f);
  for (const f32 x : {-39.9f, -36.7f, -33.5f})
    b.box(x - 0.12f, x + 0.12f, DECK_C - 0.32f, DECK_C + 0.06f, -25.4f, -12.6f, DARK, false, 0.15f, 0.9f);
  for (const f32 z : {-22.2f, -19.0f, -15.8f})
    b.box(-43.4f, -30, DECK_C - 0.32f, DECK_C + 0.06f, z - 0.12f, z + 0.12f, DARK, false, 0.15f, 0.9f);

  // ---------- the hull, with doorways where the bays and arms meet it
  constexpr f32 WALL = 1.2f;
  for (const f32 side : {-1.0f, 1.0f}) {
    const f32 x0 = side > 0 ? 30.0f : -30.0f - WALL;
    const f32 x1 = side > 0 ? 30.0f + WALL : -30.0f;
    auto slab = [&](f32 y0, f32 y1, f32 z0, f32 z1) { b.box(x0, x1, y0, y1, z0, z1, HULL, true, 0.55f, 0.45f); };
    if (side > 0) {  // deck A: only the starboard side has a bay (ZVEZDA)
      slab(DECK_A - 1, DECK_B, -36, -8);
      slab(DECK_A - 1, DECK_B, 12, 36);
      slab(DECK_A + 6.0f, DECK_B, -8, 12);
    } else {
      slab(DECK_A - 1, DECK_B, -36, 36);
    }
    slab(DECK_B, DECK_C, -36, -6);  // deck B: an arm each side
    slab(DECK_B, DECK_C, 10, 36);
    slab(DECK_B + 5.5f, DECK_C, -6, 10);
    slab(DECK_C, CEIL, -36, 36);  // deck C and up: solid
  }
  b.box(-30, -10, DECK_A - 1, CEIL, 36, 36 + WALL, HULL, true, 0.55f, 0.45f);
  b.box(10, 30, DECK_A - 1, CEIL, 36, 36 + WALL, HULL, true, 0.55f, 0.45f);
  b.box(-10, 10, 7.0f, CEIL, 36, 36 + WALL, HULL, true, 0.55f, 0.45f);
  // The bow wall in two pieces, the arrivals tube's mouth between them.
  b.box(-30, -12, DECK_A - 1, CEIL, -36 - WALL, -36, HULL, true, 0.55f, 0.45f);
  b.box(12, 30, DECK_A - 1, CEIL, -36 - WALL, -36, HULL, true, 0.55f, 0.45f);
  b.box(-12, 12, 7.6f, CEIL, -36 - WALL, -36, HULL, true, 0.55f, 0.45f);
  b.box(-30, 30, CEIL, CEIL + 0.6f, -36, 36, DARK, false, 0.3f, 0.7f);  // roof, not a collider

  // arrivals tube
  b.box(-12, -11, DECK_A - 1, 7, -54, -26, HULL, true, 0.55f, 0.45f);
  b.box(11, 12, DECK_A - 1, 7, -54, -26, HULL, true, 0.55f, 0.45f);
  b.box(-12, 12, DECK_A - 1, 7, -55, -54, HULL, true, 0.55f, 0.45f);
  b.box(-12, 12, 7, 7.6f, -54, -26, DARK, false, 0.3f, 0.7f);
  // airlock tube
  b.box(-10, -9, DECK_A - 1, 6.5f, 26, 46, HULL, true, 0.55f, 0.45f);
  b.box(9, 10, DECK_A - 1, 6.5f, 26, 46, HULL, true, 0.55f, 0.45f);
  b.box(-10, 10, DECK_A - 1, 6.5f, 46, 47, HULL, true, 0.55f, 0.45f);
  b.box(-10, 10, 6.5f, 7, 26, 46, DARK, false, 0.3f, 0.7f);

  // Side bays and lab arms are walled too: you cannot walk off into space.
  struct Bay {
    f32 x0, x1, z0, z1, y, h;
  };
  for (const Bay& bay : {Bay{20, 42, -10, 14, DECK_A, 6.5f}, Bay{-46, -28, -8, 12, DECK_B, 6.0f},
                         Bay{28, 46, -8, 12, DECK_B, 6.0f}}) {
    b.box(bay.x0, bay.x1, bay.y - 1, bay.y + bay.h, bay.z0 - 1, bay.z0, HULL, true, 0.55f, 0.45f);
    b.box(bay.x0, bay.x1, bay.y - 1, bay.y + bay.h, bay.z1, bay.z1 + 1, HULL, true, 0.55f, 0.45f);
    const f32 far = bay.x0 > 0 ? bay.x1 : bay.x0;
    b.box(far - (bay.x0 > 0 ? 0.0f : 1.0f), far + (bay.x0 > 0 ? 1.0f : 0.0f), bay.y - 1, bay.y + bay.h, bay.z0, bay.z1,
          HULL, true, 0.55f, 0.45f);
    b.box(bay.x0, bay.x1, bay.y + bay.h, bay.y + bay.h + 0.5f, bay.z0, bay.z1, DARK, false, 0.3f, 0.7f);
  }

  // the cupola: a walled neck out from the ring, then the bay
  b.box(-30, -24, DECK_C - 1, DECK_C + 4.5f, -21, -20, HULL, true, 0.55f, 0.45f);
  b.box(-30, -24, DECK_C - 1, DECK_C + 4.5f, -14, -13, HULL, true, 0.55f, 0.45f);
  b.box(-45, -43.4f, DECK_C - 1, DECK_C + 5, -26.4f, -11.6f, HULL, true, 0.55f, 0.45f);
  b.box(-45, -29, DECK_C - 1, DECK_C + 5, -26.4f, -25.4f, HULL, true, 0.55f, 0.45f);
  b.box(-45, -29, DECK_C - 1, DECK_C + 5, -12.6f, -11.6f, HULL, true, 0.55f, 0.45f);
  b.box(-30, -29, DECK_C - 1, DECK_C + 5, -26.4f, -21, HULL, true, 0.55f, 0.45f);
  b.box(-30, -29, DECK_C - 1, DECK_C + 5, -13, -11.6f, HULL, true, 0.55f, 0.45f);
  b.box(-30.2f, -29.8f, DECK_C, DECK_C + 1.0f, -25.4f, -12.6f, DARK, true, 0.15f, 0.9f);

  // ---------- railings round every drop
  for (const f32 y : {DECK_B, DECK_C}) {
    b.rail(-13, 13, -19.2f, -19, y);
    b.rail(-13, 13, 19, 19.2f, y);
    b.rail(-13.2f, -13, -19, 19, y);
    b.rail(13, 13.2f, -19, 19, y);
  }
  b.rail(-23.2f, -23, -16, 8, DECK_B);
  b.rail(-15, -14.8f, -16, 8, DECK_B);
  b.rail(14.8f, 15, -8, 16, DECK_B);
  b.rail(23, 23.2f, -8, 16, DECK_B);
  b.rail(-22.2f, -22, 4, 28, DECK_C);
  b.rail(-15, -14.8f, 4, 28, DECK_C);
  b.rail(14.8f, 15, -28, -4, DECK_C);
  b.rail(22, 22.2f, -28, -4, DECK_C);
  b.rail(-24, 24, 29.8f, 30, DECK_C);
  b.rail(-24, 24, -30, -29.8f, DECK_C);
  b.rail(-24, -23.8f, -30, 30, DECK_C);
  b.rail(23.8f, 24, -30, 30, DECK_C);

  // ---------- stairs, with landings
  b.stairs(-22, -16, -14, 8, DECK_A, DECK_B);
  b.stairs(16, 22, 14, -8, DECK_A, DECK_B);
  b.stairs(-21, -16, 26, 4, DECK_B, DECK_C);
  b.stairs(16, 21, -26, -4, DECK_B, DECK_C);
  b.plate(-22, -16, 8, 12, DECK_B, DECKM);
  b.plate(16, 22, -12, -8, DECK_B, DECKM);
  b.plate(-21, -16, 0, 4, DECK_C, DECKM);
  b.plate(16, 21, -4, 0, DECK_C, DECKM);

  // ---------- windows in the concourse walls
  for (const f32 z : {-24.0f, -8.0f, 8.0f, 24.0f}) {
    for (int side = -1; side <= 1; side += 2) {
      const f32 x = static_cast<f32>(side) * 30.0f;
      b.box(x - 0.1f, x + 0.1f, DECK_B + 0.3f, DECK_B + 4.5f, z - 3.5f, z + 3.5f, PANE, false, 0.9f, 0.08f);
    }
  }

  // ---------- the airlock kiosk: back to the ship
  const SiteTerminal airlock{.id = "airlock", .name = "AIRLOCK", .line = "Back to the ship.",
                             .position = {0.0f, DECK_A, 44.0f}, .colour = {0.49f, 1.0f, 0.61f}};
  site.terminals.push_back(airlock);
  {
    const glm::vec3 p = airlock.position;
    b.box(p.x - 1.1f, p.x + 1.1f, p.y, p.y + 1.0f, p.z - 0.7f, p.z + 0.7f, DARK, true, 0.4f, 0.55f);
    b.box(p.x - 0.09f, p.x + 0.09f, p.y + 1.0f, p.y + 1.7f, p.z - 0.09f, p.z + 0.09f, PIPE, false, 0.8f, 0.3f);
    b.lit(p.x - 0.95f, p.x + 0.95f, p.y + 1.4f, p.y + 2.0f, p.z - 0.06f, p.z + 0.06f, airlock.colour, 2.0f);
  }

  // ---------- dressing: crates (deterministic heights: the same every visit)
  const f32 spots[][3] = {{-6, DECK_A, -34}, {5, DECK_A, -38}, {-8, DECK_A, 30},  {26, DECK_A, 4},
                          {30, DECK_A, -4},  {-34, DECK_B, 8}, {-40, DECK_B, -2}, {34, DECK_B, 8},
                          {16, DECK_A, 18},  {-17, DECK_A, -20}, {20, DECK_C, 20}, {-19, DECK_C, -22}};
  int n = 0;
  for (const auto& s : spots) {
    const f32 h = 0.7f + static_cast<f32>((n * 37) % 8) * 0.1f;
    const usize first = b.parts.size();
    b.box(s[0] - 0.7f, s[0] + 0.7f, s[1], s[1] + h, s[2] - 0.7f, s[2] + 0.7f, PAINT, true, 0.3f, 0.7f);
    // The crate stack model, each one turned its own way (the same every visit).
    dressAsProp(site, b.parts, first,
                {.id = "crate_stack", .position = {s[0], s[1], s[2]}, .yawDegrees = static_cast<f32>((n * 3) % 4) * 90.0f,
                 .size = 1.5f, .castsShadow = false});
    ++n;
  }

  // ---------- a ship cradle in the ZVEZDA side bay, and vending machines
  // along the port concourse wall (their boxes collide; their models show)
  {
    const usize first = b.parts.size();
    b.box(27.6f, 34.4f, DECK_A, DECK_A + 1.2f, -4.0f, 8.0f, PAINT, true, 0.5f, 0.5f);
    dressAsProp(site, b.parts, first,
                {.id = "ship_cradle", .position = {31.0f, DECK_A, 2.0f}, .yawDegrees = 0.0f, .size = 12.0f});
  }
  for (const f32 z : {-15.0f, -13.6f, 14.0f}) {
    const usize first = b.parts.size();
    b.box(-29.9f, -28.9f, DECK_A, DECK_A + 1.95f, z - 0.55f, z + 0.55f, PAINT, true, 0.4f, 0.5f);
    dressAsProp(site, b.parts, first,
                {.id = "vending_machine", .position = {-29.4f, DECK_A, z}, .yawDegrees = 90.0f, .size = 1.95f,
                 .castsShadow = false});
  }

  // ---------- strip light: the station lights itself with emissive strips
  for (int side = -1; side <= 1; side += 2) {
    const f32 x = static_cast<f32>(side) * 29.0f;
    b.lit(x - 0.6f, x + 0.6f, CEIL - 1.34f, CEIL - 1.2f, -34, 34, WARM, 3.0f);
    b.lit(x - 0.5f, x + 0.5f, DECK_B + 5.26f, DECK_B + 5.4f, -32, 32, WARM, 1.9f);
    b.lit(x - 0.5f, x + 0.5f, DECK_A + 5.46f, DECK_A + 5.6f, -24, 24, WARM, 1.9f);
  }
  for (const f32 y : {DECK_B, DECK_C}) {  // deck-edge nosing
    b.lit(-13, 13, y + 0.02f, y + 0.09f, -19.3f, -18.9f, CYAN, 2.2f);
    b.lit(-13, 13, y + 0.02f, y + 0.09f, 18.9f, 19.3f, CYAN, 2.2f);
    b.lit(-13.3f, -12.9f, y + 0.02f, y + 0.09f, -19, 19, CYAN, 2.2f);
    b.lit(12.9f, 13.3f, y + 0.02f, y + 0.09f, -19, 19, CYAN, 2.2f);
  }
  b.lit(-0.6f, 0.6f, 6.63f, 6.77f, -53, -27, WARM, 2.6f);
  b.lit(-0.6f, 0.6f, 6.13f, 6.27f, 27, 45, WARM, 2.6f);
  b.lit(-45, -29, DECK_B + 5.26f, DECK_B + 5.4f, -0.5f, 0.5f, WARM, 2.4f);
  b.lit(29, 45, DECK_B + 5.26f, DECK_B + 5.4f, -0.5f, 0.5f, WARM, 2.4f);
  b.lit(21, 41, DECK_A + 5.76f, DECK_A + 5.9f, -0.5f, 0.5f, WARM, 2.4f);

  // The stairs model over each flight: it climbs toward its back (-z as
  // modelled), so a flight climbing to +z is turned round.
  for (const Builder::Flight& f : b.flights) {
    fitPropFacing(site, b.parts, f.first, f.count, "stairs_station", f.climbsToPlusZ ? 180.0f : 0.0f, true);
  }
  site.parts.insert(site.parts.end(), b.parts.begin(), b.parts.end());
  site.station = true;
  site.title = "THE CRADLE";
  site.subtitle = "";
  site.playerSpawn = {0.0f, DECK_A, -48.0f};
  site.playerYawDegrees = 90.0f;
  site.floorY = DECK_A;
  site.sunDirection = glm::normalize(glm::vec3(-0.42f, -0.36f, -0.83f));
}

MissionDef cradleVisit() {
  MissionDef def;
  def.id = "station_cradle";
  def.layout = "cradle";
  def.name = "THE CRADLE";
  def.objective = "";
  def.campaign.clear();
  def.expedition = false;
  // Station.h's defaults: cold strip light in a sealed can, no sky, no fog.
  def.sunColour = {0.86f, 0.93f, 1.0f};
  def.sunIntensity = 2.1f;
  def.fogDensity = 0.0f;
  def.fogColour = {0.30f, 0.31f, 0.36f};
  def.skyZenith = {0.004f, 0.006f, 0.012f};
  def.skyHorizon = {0.004f, 0.006f, 0.012f};
  def.floorColour = {0.24f, 0.26f, 0.30f};
  def.ambient = {0.150f, 0.168f, 0.205f};
  def.ambientSet = true;
  return def;
}

std::optional<Site> buildExtraSite(const MissionDef& mission) {
  if (mission.layout == "cradle") {
    Site site;
    buildCradle(site);
    dressLayoutWalls(site, {"cradle_wall", {4.0f, 4.0f, 0.62f}}, {"cradle_pillar", {1.13f, 4.0f, 1.12f}},
                     {"railing", {4.0f, 1.06f, 0.16f}});
    return site;
  }
  if (mission.mode == "world") return buildOpenWorldSite(mission);
  return std::nullopt;
}

}  // namespace playground::game::erebus
