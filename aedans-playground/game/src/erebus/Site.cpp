// =============================================================================
//  erebus/Site.cpp — Erebus Cradle's sites (erebus/Site.h).
//
//  The builder and HOME below are ../cpp/src/Sites.cpp, box for box: the
//  same numbers in the same order, with only the C casts made C++ ones.
//  Change the layout there and here together, or the two builds stop
//  being the same house.
// =============================================================================

#include "playground/game/erebus/Site.h"
#include "playground/game/erebus/Stations.h"

#include "playground/game/erebus/Content.h"

#include <algorithm>
#include <cctype>
#include <cmath>

#include <glm/common.hpp>
#include <glm/geometric.hpp>
#include <glm/trigonometric.hpp>
#include <glm/vec2.hpp>
#include <glm/vec3.hpp>

namespace playground::game::erebus {
namespace {


// Materials, as tints — every surface in this project shades procedurally
// from world position and normal, so a "material" here is a colour and two
// numbers rather than a texture set.
const glm::vec3 WALL(0.27f, 0.29f, 0.33f);
const glm::vec3 FLOOR_IN(0.19f, 0.20f, 0.23f);
const glm::vec3 CEILING(0.13f, 0.14f, 0.17f);
const glm::vec3 BUNK(0.33f, 0.30f, 0.27f);
const glm::vec3 LOCKER(0.24f, 0.27f, 0.31f);
const glm::vec3 TABLE(0.30f, 0.26f, 0.22f);
const glm::vec3 RACK(0.22f, 0.24f, 0.28f);
const glm::vec3 CONCRETE(0.34f, 0.33f, 0.30f);
const glm::vec3 STRIP(0.88f, 0.93f, 1.00f);
const glm::vec3 ALARM(1.00f, 0.42f, 0.30f);
const glm::vec3 EXIT_SIGN(0.45f, 1.00f, 0.60f);
// Painted panel, not bare metal. A hull at metallic 0.7 with no strong probe
// on it goes black the moment it turns away from the sun, and every shot of
// this ship looks at its shaded side: the sun is off the nose and the ramp
// is at the tail.
const glm::vec3 HULL(0.44f, 0.46f, 0.50f);
const glm::vec3 HULL_DARK(0.25f, 0.26f, 0.29f);
const glm::vec3 ENGINE_GLOW(0.42f, 0.74f, 1.00f);
const glm::vec3 STROBE(1.00f, 0.32f, 0.26f);
const glm::vec3 HOLD_LIGHT(1.00f, 0.86f, 0.62f);
// Home: painted plaster and wood, a power cut, and the street on fire.
const glm::vec3 PLASTER(0.42f, 0.39f, 0.35f);
const glm::vec3 WOOD(0.36f, 0.26f, 0.18f);
const glm::vec3 FABRIC(0.30f, 0.32f, 0.40f);
const glm::vec3 ASPHALT(0.17f, 0.17f, 0.18f);
const glm::vec3 BRICK(0.42f, 0.27f, 0.22f);
const glm::vec3 FIRE(1.00f, 0.48f, 0.18f);
const glm::vec3 POD(0.30f, 0.34f, 0.40f);

struct Builder {
  std::vector<Part> parts;

  void box(f32 x0, f32 x1, f32 y0, f32 y1, f32 z0, f32 z1,
           glm::vec3 tint, bool solid = true, f32 metallic = 0.25f, f32 rough = 0.7f) {
    Part p;
    p.min = {std::min(x0, x1), std::min(y0, y1), std::min(z0, z1)};
    p.max = {std::max(x0, x1), std::max(y0, y1), std::max(z0, z1)};
    p.tint = tint;
    p.metallic = metallic;
    p.roughness = rough;
    p.wear = 0.8f;
    p.solid = solid;
    parts.push_back(p);
  }

  void lit(f32 x0, f32 x1, f32 y0, f32 y1, f32 z0, f32 z1,
           glm::vec3 tint, f32 intensity) {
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

  // A room: floor, ceiling, and four walls with a gap left in whichever ends
  // the route runs through. Doorways are cut rather than modelled, for the
  // same reason the station's deck plates are cut around their wells — a wall
  // with a hole in it is two walls, and pretending otherwise means walking
  // into something you can see through.
  void room(f32 x0, f32 x1, f32 z0, f32 z1, f32 ceiling,
            bool openNorth, bool openSouth, f32 doorHalf = 1.6f) {
    const f32 T = 0.4f;
    box(x0, x1, -0.4f, 0.0f, z0, z1, FLOOR_IN, true, 0.2f, 0.8f);
    box(x0, x1, ceiling, ceiling + T, z0, z1, CEILING, false, 0.2f, 0.85f);
    box(x0 - T, x0, -0.4f, ceiling, z0 - T, z1 + T, WALL);
    box(x1, x1 + T, -0.4f, ceiling, z0 - T, z1 + T, WALL);

    auto endWall = [&](f32 z, bool open) {
      if (!open) {
        box(x0 - T, x1 + T, -0.4f, ceiling, z, z + T, WALL);
        return;
      }
      box(x0 - T, -doorHalf, -0.4f, ceiling, z, z + T, WALL);
      box(doorHalf, x1 + T, -0.4f, ceiling, z, z + T, WALL);
      // The lintel over the doorway, so a door reads as a door and not as a
      // slot the wall happens to stop at. High, deliberately: a player
      // standing on something knee-high next to a door is 2.25 metres tall,
      // and a realistic 2.1-metre lintel makes them too tall to walk through
      // their own armoury.
      box(-doorHalf, doorHalf, 2.6f, ceiling, z, z + T, WALL);
    };
    endWall(z0 - T, openNorth);
    endWall(z1, openSouth);
  }

  // A ceiling strip down the middle of a run.
  void strips(f32 z0, f32 z1, f32 ceiling, f32 spacing, glm::vec3 tint, f32 intensity) {
    for (f32 z = z0 + spacing * 0.5f; z < z1; z += spacing) {
      lit(-0.9f, 0.9f, ceiling - 0.14f, ceiling - 0.02f, z - 0.7f, z + 0.7f, tint, intensity);
    }
  }
};

void buildHome(Site& s) {
  Builder b;
  const f32 CEIL = 3.0f;   // a house, not a barracks

  // ---------------- bedroom ----------------
  b.room(-7, 7, -34, -20, CEIL, false, true);
  // The bed you wake up beside, against the left wall: frame, mattress,
  // pillow and headboard, so it reads as a bed and not as a crate. (The bed
  // model in their place: its foot, +z as modelled, out into the room.)
  const usize bedFirst = b.parts.size();
  b.box(-6.6f, -3.4f, 0.0f, 0.45f, -31.0f, -27.6f, WOOD, true, 0.1f, 0.8f);
  b.box(-6.5f, -3.5f, 0.45f, 0.65f, -30.9f, -27.7f, FABRIC, true, 0.0f, 0.95f);
  b.box(-6.3f, -5.3f, 0.65f, 0.8f, -30.6f, -29.6f, glm::vec3(0.62f, 0.62f, 0.60f), false, 0.0f, 0.95f);
  b.box(-7.0f, -6.6f, 0.0f, 1.3f, -31.0f, -27.6f, WOOD, true, 0.1f, 0.8f);
  dressAsProp(s, b.parts, bedFirst,
              {.id = "bed", .position = {-5.2f, 0.0f, -29.3f}, .yawDegrees = 90.0f, .size = 3.2f, .castsShadow = false});
  // Wardrobe and desk on the right.
  b.box(5.2f, 7.0f, 0.0f, 2.3f, -33.6f, -30.6f, WOOD, true, 0.1f, 0.75f);
  fitPropFacing(s, b.parts, b.parts.size() - 1, 1, "wardrobe", 270.0f, true);
  b.box(4.8f, 7.0f, 0.0f, 0.8f, -26.0f, -23.6f, WOOD, true, 0.1f, 0.75f);
  fitPropFacing(s, b.parts, b.parts.size() - 1, 1, "desk", 270.0f, false);
  // The window, and the street on fire behind it.
  b.lit(-7.05f, -6.95f, 1.0f, 2.3f, -25.6f, -22.4f, FIRE, 1.5f);
  // The lockbox, standing open, across the room from where you wake up -
  // far enough that getting to it is the first thing you do. Knee height on
  // purpose: anything over Level::kStepHeight is a wall, and a wall across
  // the only lane out of the room is not a lockbox.
  const usize lockFirst = b.parts.size();
  b.box(-1.2f, 0.4f, 0.0f, 0.42f, -22.6f, -21.4f, LOCKER, true, 0.55f, 0.45f);
  b.lit(-1.2f, 0.4f, 0.42f, 0.46f, -22.62f, -22.5f, EXIT_SIGN, 0.7f);
  b.lit(-1.2f, 0.4f, 0.42f, 0.46f, -21.5f, -21.38f, EXIT_SIGN, 0.7f);
  dressAsProp(s, b.parts, lockFirst,
              {.id = "gun_lockbox", .position = {-0.4f, 0.0f, -22.0f}, .yawDegrees = 0.0f, .size = 1.1f, .castsShadow = false});
  // The power is out. What light there is comes from the fires outside.
  b.strips(-34, -20, CEIL, 4.5f, FIRE, 0.45f);

  // ---------------- hallway: bathroom on the left, spare room on the right
  b.room(-2.6f, 2.6f, -20, -6, CEIL, true, true);
  for (int side = -1; side <= 1; side += 2) {
    f32 x0 = side < 0 ? -9.0f : 2.6f, x1 = side < 0 ? -2.6f : 9.0f;
    b.box(x0, x1, -0.4f, 0.0f, -18.0f, -12.0f, FLOOR_IN, true, 0.2f, 0.8f);
    b.box(x0, x1, CEIL, CEIL + 0.4f, -18.0f, -12.0f, CEILING, false, 0.2f, 0.85f);
    f32 far = side < 0 ? x0 : x1;
    b.box(far - (side < 0 ? 0.4f : 0.0f), far + (side < 0 ? 0.0f : 0.4f), -0.4f, CEIL, -18.4f, -11.6f, PLASTER);
    b.box(x0, x1, -0.4f, CEIL, -18.4f, -18.0f, PLASTER);
    b.box(x0, x1, -0.4f, CEIL, -12.0f, -11.6f, PLASTER);
    if (side < 0) {
      // the bathroom: a basin, and a bath along the far wall
      b.box(far, far + 0.9f, 0.85f, 1.05f, -17.0f, -15.9f, LOCKER, true, 0.6f, 0.35f);
      // (The basin's model stands on the floor under its top, facing the room.)
      b.parts.back().prop = static_cast<i32>(s.props.size());
      s.props.push_back({.id = "bathroom_basin", .position = {far + 0.45f, 0.0f, -16.45f}, .yawDegrees = 90.0f,
                         .castsShadow = false, .fit = {1.1f, 1.05f, 0.9f}});
      b.box(far, far + 1.6f, 0.0f, 0.6f, -15.2f, -12.4f, glm::vec3(0.70f, 0.70f, 0.68f), true, 0.3f, 0.4f);
      fitPropFacing(s, b.parts, b.parts.size() - 1, 1, "bath", 90.0f, false);
    } else {
      // the spare room: a single bed and boxes nobody unpacked
      b.box(far - 2.0f, far, 0.0f, 0.55f, -17.6f, -14.6f, FABRIC, true, 0.0f, 0.9f);
      fitPropTo(s, b.parts, b.parts.size() - 1, {"bed", {1.6f, 1.0f, 2.14f}}, false);
      b.box(far - 1.2f, far, 0.0f, 0.7f, -13.4f, -12.4f, WOOD, true, 0.1f, 0.85f);
      fitPropTo(s, b.parts, b.parts.size() - 1, {"convoy_cargo", {1.34f, 0.65f, 0.97f}}, false);
    }
  }
  b.strips(-20, -6, CEIL, 3.5f, FIRE, 0.5f);
  // Hall lights down its ceiling (the power is out: they only catch the fires).
  for (const f32 z : {-17.0f, -9.0f}) {
    s.props.push_back({.id = "hall_light", .position = {0.0f, CEIL - 1.06f, z}, .yawDegrees = 90.0f, .size = 3.0f,
                       .castsShadow = false});
  }

  // ---------------- living room and kitchen ----------------
  b.room(-8, 8, -6, 10, CEIL, true, true, 1.8f);
  // The sofa and the bookshelf on the left... (the sofa model in its place,
  // facing into the room, its coffee table in front)
  const usize sofaFirst = b.parts.size();
  b.box(-7.6f, -4.6f, 0.0f, 0.45f, -2.0f, 3.0f, FABRIC, true, 0.0f, 0.9f);
  b.box(-7.6f, -7.0f, 0.45f, 1.0f, -2.0f, 3.0f, FABRIC, true, 0.0f, 0.9f);
  dressAsProp(s, b.parts, sofaFirst,
              {.id = "sofa", .position = {-6.1f, 0.0f, 0.5f}, .yawDegrees = 90.0f, .size = 3.0f, .castsShadow = false});
  b.box(-7.6f, -7.0f, 0.0f, 2.2f, 5.0f, 9.0f, WOOD, true, 0.1f, 0.8f);
  fitPropFacing(s, b.parts, b.parts.size() - 1, 1, "bookshelf", 90.0f, true);
  // ...the kitchen down the right: counter, and the fridge.
  // (Counter depth: the kitchen counter model, laid along the wall facing the room.)
  b.box(7.2f, 8.0f, 0.0f, 0.95f, -5.0f, 3.6f, PLASTER * 0.9f, true, 0.3f, 0.5f);
  {
    const usize counter = b.parts.size() - 1;
    b.parts[counter].prop = static_cast<i32>(s.props.size());
    for (i32 k = 0; k < 3; ++k) {
      const f32 each = 8.6f / 3.0f;
      s.props.push_back({.id = "kitchen_counter", .position = {7.6f, 0.0f, -5.0f + each * (static_cast<f32>(k) + 0.5f)},
                         .yawDegrees = 270.0f, .castsShadow = false, .fit = {each, 0.95f, 0.8f}});
    }
  }
  b.box(7.04f, 8.0f, 0.0f, 2.0f, 4.88f, 5.92f, glm::vec3(0.72f, 0.72f, 0.70f), true, 0.5f, 0.35f);  // a fridge's size
  fitPropFacing(s, b.parts, b.parts.size() - 1, 1, "fridge", 270.0f, true);
  // The dining table, the kitchen island, and between them the Division
  // supply pod that came down through the roof. Its middle is knee height,
  // so the weapon on it is something you step over, not walk around.
  b.box(-5.0f, -2.0f, 0.0f, 0.75f, 7.6f, 9.0f, WOOD, true, 0.2f, 0.7f);
  fitPropFacing(s, b.parts, b.parts.size() - 1, 1, "dining_table", 0.0f, false);
  b.box(2.0f, 5.0f, 0.0f, 0.95f, 7.6f, 9.0f, PLASTER * 0.9f, true, 0.3f, 0.5f);
  fitPropFacing(s, b.parts, b.parts.size() - 1, 1, "kitchen_island", 180.0f, false);
  b.box(-2.0f, 2.0f, 0.0f, 0.42f, 7.6f, 9.0f, POD, true, 0.6f, 0.4f);
  b.lit(-1.6f, 1.6f, 0.42f, 0.46f, 7.7f, 8.9f, EXIT_SIGN, 1.5f);
  // The hole it came through: the sky, a little, and the glow of the fires.
  b.lit(-2.4f, 2.4f, CEIL - 0.05f, CEIL + 0.3f, 6.8f, 9.8f, FIRE, 0.6f);
  b.strips(-6, 10, CEIL, 4.0f, FIRE, 0.6f);

  // ---------------- garage ----------------
  b.room(-12, 12, 10, 30, 4.0f, true, true, 2.2f);
  // The garage's workbench wall (its model, against the back wall).
  s.props.push_back({.id = "house_garage", .position = {0.0f, 0.0f, 28.0f}, .yawDegrees = 180.0f, .size = 6.4f,
                     .castsShadow = false});
  // The family car, a workbench, and shelves. The aisle down the middle is
  // the way out.
  const usize familyCar = b.parts.size();
  b.box(-9.0f, -3.6f, 0.0f, 1.1f, 13.0f, 22.0f, glm::vec3(0.30f, 0.34f, 0.44f), true, 0.6f, 0.35f);
  b.box(-8.4f, -4.2f, 1.1f, 1.8f, 15.0f, 20.0f, glm::vec3(0.12f, 0.14f, 0.17f), true, 0.7f, 0.2f);
  fitPropTo(s, b.parts, familyCar, {"wrecked_car", {3.53f, 1.59f, 4.88f}}, true, 2);
  b.box(5.0f, 9.0f, 0.0f, 0.95f, 14.0f, 15.6f, WOOD, true, 0.2f, 0.7f);
  fitPropFacing(s, b.parts, b.parts.size() - 1, 1, "workbench", 0.0f, false);
  b.box(10.6f, 11.6f, 0.0f, 2.4f, 18.0f, 28.0f, RACK, true, 0.5f, 0.5f);
  // Four garage shelving units along the wall, facing the car.
  b.parts.back().prop = static_cast<i32>(s.props.size());
  for (i32 k = 0; k < 4; ++k) {
    s.props.push_back({.id = "garage_shelves", .position = {11.1f, 0.0f, 18.0f + 2.5f * (static_cast<f32>(k) + 0.5f)},
                       .yawDegrees = 270.0f, .castsShadow = true, .fit = {2.5f, 2.4f, 1.0f}});
  }
  for (int i = 0; i < 4; i++) {
    const f32 z = 18.6f + static_cast<f32>(i) * 2.4f;
    b.box(7.0f, 8.4f, 0.0f, 0.8f, z, z + 1.2f, glm::vec3(0.44f, 0.36f, 0.26f), true, 0.0f, 0.9f);
    fitPropTo(s, b.parts, b.parts.size() - 1, {"convoy_cargo", {1.34f, 0.65f, 0.97f}}, false);
  }
  // The garage door is already open; the light over it still works.
  b.lit(-2.0f, 2.0f, 3.5f, 3.8f, 29.8f, 30.0f, EXIT_SIGN, 2.0f);
  b.strips(10, 30, 4.0f, 5.0f, STRIP, 1.2f);

  // ---------------- the street ----------------
  // Outside. The first sky in the game, and it is full of smoke.
  b.box(-46, 46, -0.4f, 0.0f, 30, 82, ASPHALT, true, 0.1f, 0.85f);
  // The houses across the street and either side: a row of fronts.
  b.box(-46, 46, -0.4f, 6.0f, 82, 82.6f, BRICK);
  b.box(-46.6f, -46, -0.4f, 6.0f, 30, 82.6f, BRICK);
  b.box(46, 46.6f, -0.4f, 6.0f, 30, 82.6f, BRICK);
  for (int i = 0; i < 6; i++) {
    const f32 x = -40.0f + static_cast<f32>(i) * 16.0f;
    b.lit(x, x + 3.0f, 2.0f, 3.6f, 81.95f, 82.05f, (i % 2) ? FIRE : glm::vec3(0.30f, 0.32f, 0.36f), (i % 2) ? 1.6f : 0.4f);
  }
  // Your own house, either side of the garage door.
  b.box(-46, -2.2f, -0.4f, 7.0f, 29.6f, 30.0f, PLASTER);
  b.box(2.2f, 46, -0.4f, 7.0f, 29.6f, 30.0f, PLASTER);
  b.box(-2.2f, 2.2f, 4.0f, 7.0f, 29.6f, 30.0f, PLASTER);
  // Wrecked cars in the road: cover, and the street as it was left.
  for (int i = 0; i < 6; i++) {
    f32 x = -30.0f + static_cast<f32>(i) * 12.0f;
    f32 z = 44.0f + static_cast<f32>((i * 7) % 5) * 5.0f;
    // (A car's size, so the wrecked car model fits it.)
    const usize carFirst = b.parts.size();
    b.box(x - 2.4f, x + 2.4f, 0.0f, 1.0f, z, z + 1.9f, glm::vec3(0.28f, 0.22f, 0.20f), true, 0.5f, 0.6f);
    b.box(x - 1.4f, x + 1.4f, 1.0f, 1.55f, z + 0.25f, z + 1.65f, glm::vec3(0.12f, 0.12f, 0.13f), true, 0.6f, 0.4f);
    fitPropTo(s, b.parts, carFirst, {"wrecked_car", {3.53f, 1.59f, 4.88f}}, true, 2);
    if (i % 3 == 1) b.lit(x - 1.0f, x + 1.0f, 1.55f, 2.4f, z + 0.6f, z + 1.3f, FIRE, 2.0f);
  }
  // Street lamps, dead, and the stumps of what were trees.
  for (int i = 0; i < 4; i++) {
    f32 x = -32.0f + static_cast<f32>(i) * 16.0f;
    b.box(x - 0.6f, x + 0.6f, 0.0f, 5.0f, 70.4f, 71.6f, glm::vec3(0.22f, 0.22f, 0.24f), true, 0.6f, 0.4f);
    // The street lamp model at its own size, its arm out over the road (-z).
    b.parts.back().prop = static_cast<i32>(s.props.size());
    s.props.push_back({.id = "street_lamp", .position = {x, 0.0f, 71.0f}, .yawDegrees = 180.0f, .castsShadow = true,
                       .fit = {0.45f, 5.55f, 1.84f}});
  }

  // The town beyond: a ground plane out to four hundred metres and the
  // neighbourhood on it, some of it burning, so nothing above head height
  // sees the edge of the world.
  b.box(-420, 420, -0.9f, -0.4f, -420, 440, glm::vec3(0.24f, 0.23f, 0.22f), false, 0.05f, 0.92f);
  b.parts.back().castShadow = false;
  {
    const f32 far_[][5] = {
      // x, z, half-width, half-depth, height
      {-150.0f, 210.0f, 14.0f, 10.0f, 9.0f},
      { -78.0f, 300.0f, 12.0f, 12.0f, 8.0f},
      {  96.0f, 180.0f, 16.0f, 12.0f, 10.0f},
      { 190.0f, 260.0f, 30.0f, 20.0f, 34.0f},
      {-230.0f, 120.0f, 12.0f, 14.0f, 8.0f},
      { 150.0f,  20.0f, 10.0f, 10.0f, 9.0f},
      {-140.0f, -60.0f, 14.0f, 10.0f, 9.0f},
      {  60.0f, -90.0f, 22.0f, 18.0f, 26.0f},
    };
    int k = 0;
    for (const auto& g : far_) {
      b.box(g[0] - g[2], g[0] + g[2], -0.9f, g[4], g[1] - g[3], g[1] + g[3],
            BRICK * 0.9f, false, 0.1f, 0.85f);
      // As a block of city buildings, about one model's footprint each.
      {
        const usize block = b.parts.size() - 1;
        const i32 nx = std::max(1, static_cast<i32>(std::lround(g[2] * 2.0f / 8.3f)));
        const i32 nz = std::max(1, static_cast<i32>(std::lround(g[3] * 2.0f / 5.75f)));
        const f32 cw = g[2] * 2.0f / static_cast<f32>(nx), cd = g[3] * 2.0f / static_cast<f32>(nz);
        b.parts[block].prop = static_cast<i32>(s.props.size());
        for (i32 ix = 0; ix < nx; ++ix) {
          for (i32 iz = 0; iz < nz; ++iz) {
            // Only the outside ring shows.
            if (ix > 0 && ix < nx - 1 && iz > 0 && iz < nz - 1) continue;
            const glm::vec3 at(g[0] - g[2] + cw * (static_cast<f32>(ix) + 0.5f), -0.9f,
                               g[1] - g[3] + cd * (static_cast<f32>(iz) + 0.5f));
            s.props.push_back({.id = "city_building", .position = at, .yawDegrees = (ix + iz) % 2 == 0 ? 0.0f : 180.0f,
                               .castsShadow = false, .fit = {cw, g[4] + 0.9f, cd}, .many = true});
          }
        }
      }
      // Every other building is on fire.
      if (k++ % 2 == 0) {
        b.lit(g[0] - g[2] * 0.6f, g[0] + g[2] * 0.6f, g[4], g[4] + 2.5f, g[1] - g[3] * 0.6f, g[1] + g[3] * 0.6f,
              FIRE, 3.0f);
      }
    }
  }

  // The Division ship, down at the end of the street with its ramp lowered
  // and its hold lit, from the moment you walk out of the garage. It is
  // here for survivors, and it is visible across the whole fight so that
  // the pickup at the end is something you have been walking toward rather
  // than a surprise.
  //
  // Parked nose-out (+Z) off to the right of the pan, clear of the pylons,
  // so the walk out of the blast door puts it in frame without it standing
  // between you and anything you have to shoot.
  {
    const f32 CX = 30.0f;
    // Legs first: the hull floats 1.7m off the concrete and something has
    // to be holding it there.
    for (int sx = -1; sx <= 1; sx += 2) {
      for (int sz = -1; sz <= 1; sz += 2) {
        f32 x = CX + static_cast<f32>(sx) * 2.6f;
        f32 z = 70.0f + static_cast<f32>(sz) * 5.4f;
        b.box(x - 0.34f, x + 0.34f, 0.0f, 1.9f, z - 0.34f, z + 0.34f, HULL_DARK, true, 0.34f, 0.55f);
        b.box(x - 0.85f, x + 0.85f, 0.0f, 0.2f, z - 0.85f, z + 0.85f, HULL_DARK, true, 0.30f, 0.62f);
      }
    }
    // Fuselage, nose, dorsal spine, tail fin.
    b.box(CX - 3.0f, CX + 3.0f, 1.7f, 4.0f, 62.0f, 78.0f, HULL, true, 0.30f, 0.52f);
    b.box(CX - 2.2f, CX + 2.2f, 2.0f, 3.7f, 78.0f, 81.4f, HULL, true, 0.30f, 0.50f);
    b.box(CX - 2.4f, CX + 2.4f, 4.0f, 4.7f, 65.0f, 75.0f, HULL_DARK, true, 0.34f, 0.55f);
    b.box(CX - 0.4f, CX + 0.4f, 4.7f, 7.0f, 62.4f, 66.0f, HULL, true, 0.30f, 0.52f);
    // Nacelles on their pylons, and the bells facing back down the pad.
    for (int sx = -1; sx <= 1; sx += 2) {
      f32 in = CX + static_cast<f32>(sx) * 3.0f;
      f32 out = CX + static_cast<f32>(sx) * 7.8f;
      b.box(std::min(in, out), std::max(in, out), 2.5f, 3.2f, 68.0f, 74.0f, HULL_DARK, true, 0.34f, 0.55f);
      f32 n0 = CX + static_cast<f32>(sx) * 5.0f, n1 = out;
      f32 a = std::min(n0, n1), c = std::max(n0, n1);
      b.box(a, c, 2.1f, 3.9f, 65.2f, 77.0f, HULL, true, 0.32f, 0.48f);
      // The bell: a dark housing with the glow set back inside it. An
      // emissive panel across the nacelle's whole end face does not read as
      // an engine, it reads as a lit screen bolted to the back of the wing,
      // which is exactly what the first pass looked like.
      b.box(a, c, 2.1f, 3.9f, 64.6f, 65.2f, HULL_DARK, true, 0.30f, 0.60f);
      b.lit(a + 0.75f, c - 0.75f, 2.65f, 3.35f, 64.74f, 64.86f, ENGINE_GLOW, 1.15f);
      // Wingtip strobe, and formation lights down the nacelle's outboard
      // side so the shaded half of the ship is not one black slab.
      b.lit(a + 0.4f, a + 0.9f, 3.9f, 4.1f, 70.0f, 70.9f, STROBE, 2.4f);
      f32 outer = (sx < 0) ? a : c;
      for (int k = 0; k < 3; k++) {
        f32 z = 67.5f + static_cast<f32>(k) * 4.0f;
        b.lit(outer - 0.05f, outer + 0.05f, 2.9f, 3.1f, z, z + 1.2f,
              glm::vec3(0.70f, 0.84f, 1.00f), 0.8f);
      }
    }
    // Cabin windows down both flanks.
    for (int sx = -1; sx <= 1; sx += 2) {
      f32 x = CX + static_cast<f32>(sx) * 3.0f;
      b.lit(x - 0.06f, x + 0.06f, 3.05f, 3.45f, 73.5f, 79.5f, glm::vec3(0.62f, 0.80f, 1.00f), 1.1f);
    }
    // The ramp, down on the concrete, and the hold lit behind it. This is
    // the shot at the end of the mission: you walk up that.
    b.box(CX - 2.2f, CX + 2.2f, 0.0f, 0.3f, 58.4f, 62.2f, HULL_DARK, true, 0.30f, 0.58f);
    // The hold behind it, and one strip lighting it. An emissive panel the
    // size of the whole opening does not read as light spilling out of a
    // hold — it reads as a white billboard nailed to the back of the ship,
    // which is exactly what it looked like the first time.
    // The opening itself glows faintly — a hold with the lights on, seen
    // from outside — with the strip that is doing the lighting bright above
    // it. A flat black rectangle here is a hole in the ship, not a door.
    b.lit(CX - 2.0f, CX + 2.0f, 0.3f, 2.5f, 61.9f, 62.1f, glm::vec3(0.52f, 0.43f, 0.33f), 0.32f);
    b.lit(CX - 1.7f, CX + 1.7f, 2.18f, 2.34f, 61.95f, 62.08f, HOLD_LIGHT, 1.8f);
    // Ramp lights either side of it, and a tail beacon. The sun is off the
    // nose, so every shot that looks at the ramp is looking at the ship's
    // shadow side: without these the beat where somebody reaches down for
    // you happens inside a black rectangle.
    for (int sx = -1; sx <= 1; sx += 2) {
      f32 x = CX + static_cast<f32>(sx) * 1.9f;
      b.lit(x - 0.12f, x + 0.12f, 0.30f, 0.40f, 58.6f, 62.0f, HOLD_LIGHT, 1.4f);
    }
    b.lit(CX - 0.35f, CX + 0.35f, 6.6f, 6.9f, 62.5f, 63.0f, STROBE, 2.2f);
  }

  s.parts = std::move(b.parts);
  s.floorY = 0.0f;

  // You wake up beside your bed, facing the door - which is the way out.
  s.playerSpawn = glm::vec3(-1.2f, 0.0f, -26.0f);
  s.playerYawDegrees = 90.0f;    // +Z, through the house

  s.triggers = {
    {"locker",   {-2.4f, -0.4f, -23.4f}, {1.8f, 2.2f, -20.4f}},
    {"corridor", {-2.6f, -0.4f, -19.5f}, {2.6f, 2.6f, -16.5f}},
    {"armoury",  {-8.0f, -0.4f, -5.5f},  {8.0f, 2.6f, -2.5f}},
    {"muster",   {-12.0f, -0.4f, 10.5f}, {12.0f, 3.6f, 13.5f}},
    {"outside",  {-8.0f, -0.4f, 30.5f},  {8.0f, 4.0f, 34.0f}},
  };

  // A sidearm in the footlocker, and your issued weapon in the lit rack.
  s.drops = {
    {"sidearm", {-0.4f, 0.60f, -22.0f}, "PISTOL RECOVERED"},
    {"@issued", {0.0f, 0.60f, 8.3f}, "DIVISION SUPPLY POD - WEAPON RECOVERED"},
  };

  // Cybers. Nothing is awake in the bedroom - you get a weapon before
  // anything gets a shot at you - and each room's own wakes when you enter
  // it, so the house does not empty itself into the hallway behind you.
  // Scarabs inside, where the swarm got in; Marauders out in the street.
  s.hostiles = {
    {"scarab", {-1.6f, 0.0f, -14.0f}, "locker", ""},
    {"scarab", {1.8f, 0.0f, -9.0f}, "locker", ""},
    {"scarab", {-5.5f, 0.0f, 1.0f}, "corridor", ""},
    {"drone", {5.0f, 0.0f, 4.5f}, "corridor", ""},
    {"scarab", {-8.0f, 0.0f, 19.0f}, "armoury", ""},
    {"thrall", {7.5f, 0.0f, 22.0f}, "armoury", ""},
    {"scarab", {0.0f, 0.0f, 26.0f}, "armoury", ""},
    {"scarab", {-14.0f, 0.0f, 48.0f}, "muster", ""},
    {"drone", {16.0f, 0.0f, 52.0f}, "muster", ""},
    {"thrall", {-4.0f, 0.0f, 58.0f}, "muster", ""},
    {"marauder", {9.0f, 0.0f, 62.0f}, "muster", ""},
    {"marauder", {0.0f, 0.0f, 70.0f}, "outside", ""},
  };

  auto obj = [](const char* text, const char* hint, const char* trigger, bool clear) {
    SiteObjective o;
    o.text = text;
    o.hint = hint;
    o.trigger = trigger;
    o.needsClear = clear;
    return o;
  };
  s.objectives = {
    obj("GET UP", "W A S D OR THE ARROW KEYS TO MOVE", "locker", false),
    obj("GET OUT OF THE BEDROOM", "SHIFT SPRINTS. CTRL OR C CROUCHES - AT SPEED THAT IS A SLIDE.", "corridor", false),
    obj("REACH THE LIVING ROOM", "LEFT MOUSE FIRES. R RELOADS.", "armoury", false),
    obj("GET THROUGH THE GARAGE", "Q OR E IS YOUR FIELD ABILITY.", "muster", false),
    obj("GET OUT TO THE STREET", "RIGHT MOUSE AIMS.", "outside", false),
    obj("CLEAR THE STREET", "THE DIVISION SHIP IS COMING DOWN", "", true),
  };
}


// ---------------------------------------------------------------- Kourou

// The Strider programme's ground station (Station.cpp buildKourou): one
// long shed, its near end open onto the pad in full (smoky) sun, a
// mezzanine over each side bay, benches on the muster floor, and THE PAD's
// kiosk by the door. Everything else you talk to is a person (addCrewPosts).
void buildKourou(Site& site) {
  Builder b;
  constexpr f32 FLOOR = 0.0f, MEZZ = 5.2f, ROOF = 11.0f, HALFW = 26.0f, T = 0.5f, RISE = 0.29f;
  const glm::vec3 SLAB(0.215f, 0.215f, 0.205f);
  const glm::vec3 PANEL(0.43f, 0.44f, 0.46f);
  const glm::vec3 TRUSS(0.30f, 0.31f, 0.34f);
  const glm::vec3 BENCH(0.36f, 0.30f, 0.24f);
  const glm::vec3 SUNLIT(1.00f, 0.97f, 0.90f);
  const glm::vec3 YARD(0.40f, 0.39f, 0.36f);
  // The station's surfaces: a little more metal than a house, a little less wear.
  auto box = [&](f32 x0, f32 x1, f32 y0, f32 y1, f32 z0, f32 z1, glm::vec3 tint, bool solid = true,
                 f32 metallic = 0.5f, f32 rough = 0.5f) {
    b.box(x0, x1, y0, y1, z0, z1, tint, solid, metallic, rough);
    b.parts.back().wear = 0.7f;
  };
  auto plate = [&](f32 x0, f32 x1, f32 z0, f32 z1, f32 y, glm::vec3 tint) {
    box(x0, x1, y - 0.4f, y, z0, z1, tint, true, 0.35f, 0.62f);
  };

  // The floor, the apron out through the door, and the ground beyond.
  plate(-HALFW, HALFW, -32, 28, FLOOR, SLAB);
  box(-14, 14, FLOOR - 0.4f, FLOOR, -88, -32, YARD, true, 0.08f, 0.88f);
  box(-400, 400, FLOOR - 0.9f, FLOOR - 0.4f, -400, 400, glm::vec3(0.35f, 0.33f, 0.28f), false, 0.05f, 0.92f);
  b.parts.back().castShadow = false;

  // Walls; the pad end is an eight-metre doorway with a lintel.
  box(-HALFW - T, -HALFW, FLOOR - 0.4f, ROOF, -32 - T, 28 + T, PANEL, true, 0.35f, 0.62f);
  box(HALFW, HALFW + T, FLOOR - 0.4f, ROOF, -32 - T, 28 + T, PANEL, true, 0.35f, 0.62f);
  box(-HALFW - T, HALFW + T, FLOOR - 0.4f, ROOF, 28, 28 + T, PANEL, true, 0.35f, 0.62f);
  box(-HALFW - T, -8, FLOOR - 0.4f, ROOF, -32 - T, -32, PANEL, true, 0.35f, 0.62f);
  box(8, HALFW + T, FLOOR - 0.4f, ROOF, -32 - T, -32, PANEL, true, 0.35f, 0.62f);
  box(-8, 8, 6.5f, ROOF, -32 - T, -32, PANEL, true, 0.35f, 0.62f);
  box(-HALFW - T, HALFW + T, ROOF, ROOF + T, -32 - T, 28 + T, TRUSS, false, 0.4f, 0.6f);
  for (int i = 0; i < 11; ++i) {  // roof trusses: what gives the volume a scale
    const f32 z = -30.0f + static_cast<f32>(i) * 5.6f;
    box(-HALFW, HALFW, ROOF - 0.9f, ROOF - 0.55f, z - 0.22f, z + 0.22f, TRUSS, false, 0.5f, 0.5f);
  }

  // The mezzanine over each side bay, its rail, and the stairs up to it.
  plate(-HALFW, -13, -8, 20, MEZZ, SLAB);
  plate(13, HALFW, -8, 20, MEZZ, SLAB);
  for (const f32 x : {-13.0f, 13.0f}) {
    const usize railFirst = b.parts.size();
    for (int i = 0; i < 15; ++i) {
      const f32 z = -8.0f + static_cast<f32>(i) * 2.0f;
      box(x - 0.06f, x + 0.06f, MEZZ, MEZZ + 1.05f, z - 0.06f, z + 0.06f, TRUSS, false, 0.6f, 0.4f);
    }
    box(x - 0.08f, x + 0.08f, MEZZ + 1.0f, MEZZ + 1.1f, -8, 20, TRUSS, false, 0.6f, 0.4f);
    // The gallery's railing model along its edge, in place of the posts and the bar.
    for (usize k = railFirst; k < b.parts.size(); ++k) b.parts[k].prop = static_cast<i32>(site.props.size());
    for (int k = 0; k < 7; ++k) {
      site.props.push_back({.id = "railing", .position = {x, MEZZ, -8.0f + 4.0f * (static_cast<f32>(k) + 0.5f)},
                            .yawDegrees = x < 0.0f ? 90.0f : 270.0f, .castsShadow = false,
                            .fit = {4.0f, 1.05f, 0.16f}, .many = true});
    }
  }
  for (int side = -1; side <= 1; side += 2) {
    const f32 x = static_cast<f32>(side) * 20.0f;
    const usize flight = b.parts.size();
    for (int i = 0; i < 18; ++i) {
      const f32 y = FLOOR + static_cast<f32>(i) * RISE;
      const f32 z = 21.5f - static_cast<f32>(i) * 0.62f;
      box(x - 2.2f, x + 2.2f, y - 0.4f, y, z - 0.31f, z + 0.31f, TRUSS, true, 0.45f, 0.55f);
    }
    // The stairs model over the steps: it climbs toward its back (-z), as these do.
    fitPropFacing(site, b.parts, flight, 18, "stairs_station", 0.0f, true);
  }

  // The muster floor: benches in rows.
  for (int r = 0; r < 4; ++r) {
    const f32 z = -20.0f + static_cast<f32>(r) * 4.5f;
    for (int c = -1; c <= 1; c += 2) {
      const f32 x = static_cast<f32>(c) * 6.5f;
      const usize first = b.parts.size();
      box(x - 4.0f, x + 4.0f, FLOOR + 0.30f, FLOOR + 0.42f, z - 0.35f, z + 0.35f, BENCH, true, 0.1f, 0.8f);
      box(x - 4.0f, x + 4.0f, FLOOR, FLOOR + 0.30f, z - 0.10f, z + 0.10f, TRUSS, true, 0.5f, 0.5f);
      // Two crew benches along it, facing the range window (+z).
      for (int k = 0; k < 2; ++k) {
        const SiteProp bench{.id = "crew_bench", .position = {x - 2.0f + 4.0f * static_cast<f32>(k), FLOOR, z},
                             .yawDegrees = 0.0f, .size = 1.95f, .castsShadow = false};
        if (k == 0) dressAsProp(site, b.parts, first, bench);
        else site.props.push_back(bench);
      }
    }
  }

  // Cable lights hung over the benches, and the Division's dropship out on
  // the flight line past the pad door (a block where it stands).
  for (int r = 0; r < 4; ++r) {
    for (int c = -1; c <= 1; c += 2) {
      site.props.push_back({.id = "cable_light",
                            .position = {static_cast<f32>(c) * 6.5f, ROOF - 2.1f, -20.0f + static_cast<f32>(r) * 4.5f},
                            .yawDegrees = 0.0f, .size = 1.74f, .castsShadow = false});
    }
  }
  {
    const usize first = b.parts.size();
    box(-4.2f, 4.2f, FLOOR, FLOOR + 4.5f, -67.0f, -53.0f, TRUSS, true, 0.5f, 0.5f);
    dressAsProp(site, b.parts, first, {.id = "dropship", .position = {0.0f, FLOOR, -60.0f}, .yawDegrees = 0.0f, .size = 14.2f});
  }

  // The range window in the far wall.
  box(-10, 10, 1.6f, 4.2f, 27.9f, 28.1f, glm::vec3(0.06f, 0.08f, 0.12f), false, 0.9f, 0.08f);
  for (const f32 x : {-6.0f, -2.0f, 2.0f, 6.0f}) box(x - 0.1f, x + 0.1f, 1.6f, 4.2f, 27.8f, 28.2f, TRUSS, false, 0.2f, 0.85f);

  // Light: strips down the hall, the patch of sun inside the door, the
  // hazard stripe across it and the exit marker.
  for (int i = 0; i < 9; ++i) {
    const f32 z = -28.0f + static_cast<f32>(i) * 6.5f;
    b.lit(-1.6f, 1.6f, ROOF - 1.35f, ROOF - 1.15f, z - 2.4f, z + 2.4f, SUNLIT, 2.2f);
    b.lit(-18.0f, -15.0f, ROOF - 1.35f, ROOF - 1.15f, z - 2.4f, z + 2.4f, SUNLIT, 1.5f);
    b.lit(15.0f, 18.0f, ROOF - 1.35f, ROOF - 1.15f, z - 2.4f, z + 2.4f, SUNLIT, 1.5f);
  }
  b.lit(-7.6f, 7.6f, FLOOR + 0.01f, FLOOR + 0.03f, -32.0f, -25.0f, glm::vec3(1.00f, 0.94f, 0.80f), 0.22f);
  for (int i = 0; i < 8; ++i) {
    const f32 x = -7.5f + static_cast<f32>(i) * 2.0f;
    b.lit(x, x + 1.0f, FLOOR + 0.02f, FLOOR + 0.04f, -25.4f, -24.6f, glm::vec3(1.0f, 0.72f, 0.20f), 1.1f);
  }
  b.lit(-1.6f, 1.6f, 6.6f, 6.9f, -32.05f, -31.95f, EXIT_SIGN, 2.0f);

  // THE PAD: the one unattended kiosk.
  const SiteTerminal pad{.id = "pad", .name = "THE PAD", .line = "Out to the flight line.",
                         .position = {-9.5f, FLOOR, -27.0f}, .colour = {0.49f, 1.0f, 0.61f}};
  box(pad.position.x - 1.1f, pad.position.x + 1.1f, pad.position.y, pad.position.y + 1.0f, pad.position.z - 0.7f,
      pad.position.z + 0.7f, TRUSS, true, 0.4f, 0.55f);
  b.lit(pad.position.x - 0.95f, pad.position.x + 0.95f, pad.position.y + 1.0f, pad.position.y + 1.12f,
        pad.position.z - 0.06f, pad.position.z + 0.06f, pad.colour, 2.0f);

  site.parts = std::move(b.parts);
  site.terminals = {pad};
  site.station = true;
  site.title = "DIVISION HIDEOUT";
  site.subtitle = "SOMEWHERE ON EARTH - STRIDER PROGRAMME";
  site.playerSpawn = {0.0f, 0.0f, -29.5f};
  site.playerYawDegrees = 90.0f;
  site.floorY = FLOOR;
  site.sunDirection = glm::normalize(glm::vec3(-0.35f, -0.62f, 0.70f));
}

}  // namespace

void dressAsProp(Site& site, std::vector<Part>& parts, usize first, SiteProp prop) {
  const auto index = static_cast<i32>(site.props.size());
  site.props.push_back(std::move(prop));
  for (usize i = first; i < parts.size(); ++i) parts[i].prop = index;
}

void addCrewPosts(Site& site, std::span<const CrewDef* const> crew) {
  Builder b;
  for (const CrewDef* def : crew) {
    if (def == nullptr) continue;
    site.terminals.push_back({.id = def->id, .name = def->name, .line = def->title, .position = def->position,
                              .colour = def->colour, .crew = true, .facingDegrees = def->facingDegrees});
    if (!def->desk) continue;
    // Facings are quarter turns: the counter is laid along whichever axis
    // it faces, so its box is the box you see.
    const f32 yaw = def->facingDegrees;
    const bool alongZ = std::abs(std::fmod(std::abs(yaw), 180.0f)) < 45.0f;
    const f32 fx = -std::sin(glm::radians(yaw)), fz = -std::cos(glm::radians(yaw));
    const glm::vec3 forward{fx, 0.0f, fz};
    const glm::vec3 front = def->position + forward * 1.3f;
    const glm::vec3 half = alongZ ? glm::vec3(1.3f, 0.0f, 0.45f) : glm::vec3(0.45f, 0.0f, 1.3f);
    const f32 y = def->position.y;
    const usize deskFirst = b.parts.size();
    b.box(front.x - half.x, front.x + half.x, y, y + 1.05f, front.z - half.z, front.z + half.z,
          glm::vec3(0.19f, 0.21f, 0.25f), true, 0.75f, 0.45f);
    b.parts.back().wear = 0.7f;
    // A lit front edge, not a lit top (a glowing slab silhouettes the person).
    const glm::vec3 edge = front + forward * 0.40f;
    const glm::vec3 eh = alongZ ? glm::vec3(half.x * 0.92f, 0.0f, 0.05f) : glm::vec3(0.05f, 0.0f, half.z * 0.92f);
    b.lit(edge.x - eh.x, edge.x + eh.x, y + 1.02f, y + 1.08f, edge.z - eh.z, edge.z + eh.z, def->colour, 1.4f);
    // The crew counter model, its front to whoever comes to it.
    dressAsProp(site, b.parts, deskFirst,
                {.id = "crew_counter", .position = {front.x, y, front.z}, .yawDegrees = yaw + 180.0f, .size = 2.6f,
                 .castsShadow = false});
    if (!def->board) continue;
    const usize boardFirst = b.parts.size();
    const glm::vec3 back = def->position - forward * 1.5f;
    const glm::vec3 bh = alongZ ? glm::vec3(2.3f, 0.0f, 0.125f) : glm::vec3(0.125f, 0.0f, 2.3f);
    b.box(back.x - bh.x, back.x + bh.x, y + 0.3f, y + 3.3f, back.z - bh.z, back.z + bh.z,
          glm::vec3(0.11f, 0.13f, 0.16f), true, 0.6f, 0.6f);
    for (int r = 0; r < 2; ++r) {
      for (int c = 0; c < 3; ++c) {
        const f32 off = (static_cast<f32>(c) - 1.0f) * 1.42f;
        const f32 sy = y + 2.45f - static_cast<f32>(r) * 1.3f;
        const glm::vec3 at = back + forward * 0.18f + (alongZ ? glm::vec3(off, 0.0f, 0.0f) : glm::vec3(0.0f, 0.0f, off));
        const glm::vec3 sh = alongZ ? glm::vec3(0.62f, 0.0f, 0.04f) : glm::vec3(0.04f, 0.0f, 0.62f);
        b.lit(at.x - sh.x, at.x + sh.x, sy - 0.57f, sy + 0.57f, at.z - sh.z, at.z + sh.z, def->colour * 0.55f, 0.55f);
      }
    }
    // The notice board model behind them, facing the same way they do.
    dressAsProp(site, b.parts, boardFirst,
                {.id = "notice_board", .position = {back.x, y + 0.3f, back.z}, .yawDegrees = yaw + 180.0f, .size = 4.2f,
                 .castsShadow = false});
  }
  site.parts.insert(site.parts.end(), b.parts.begin(), b.parts.end());
}


std::optional<Site> buildSite(std::string_view layout) {
  // "kourou_block_d" is the old name for the same opening, kept so a mission
  // file that still says it gets the house rather than nothing.
  if (layout == "home" || layout == "kourou_block_d") {
    Site site;
    buildHome(site);
    dressLayoutWalls(site, {"house_wall", {4.0f, 2.7f, 0.51f}}, {});
    return site;
  }
  if (layout == "kourou") {
    Site site;
    buildKourou(site);
    dressLayoutWalls(site, {"hideout_wall", {4.0f, 5.01f, 0.67f}}, {"cradle_pillar", {1.13f, 4.0f, 1.12f}},
                     {"railing", {4.0f, 1.06f, 0.16f}});
    return site;
  }
  return std::nullopt;
}

// ============================================================
// EXPEDITIONS (Sites.cpp buildExpedition): every campaign mission, the long
// way. Five or six areas in a row, joined by walled corridors that zig-zag
// north, each holding one encounter that wakes when you walk in. Everything
// comes from the mission file:
//   waves   each wave is an area's encounter, scaled up, with a light
//           skirmish first and a last stand of everything at the end
//   arena   sets the size of the areas
//   cover   how much is in them to hide behind
//   zone    what the areas are called (and the track, for Earth)
//   stage   what each leg is for (clear, hold, uplink, collect, destroy,
//           champion, sequence, boss)
//   boss    a final arena, and the boss waits for you in it
// The route ends at the origin, where a mission's closing shot looks.
// ============================================================

namespace {

// The original's generator: the same numbers from the same seed.
struct Rng {
  u32 s;
  f32 next() {
    s = s * 1664525u + 1013904223u;
    return static_cast<f32>(s >> 8) / 16777216.0f;
  }
  f32 range(f32 a, f32 b) { return a + (b - a) * next(); }
};

std::vector<std::string> areaNames(const MissionDef& m) {
  const std::string& z = m.zone;
  if (m.campaign == "earth")
    return {"THE SERVICE ROAD", "THE CRAWLER WAY", "THE WATER TOWER", "THE LOADING YARD",
            "THE SHEDS", "THE BLAST WALL", "THE FUEL DEPOT"};
  if (z == "outpost") return {"THE GATEHOUSE", "THE ANTENNA YARD", "THE GENERATOR SHED", "THE TAPE ROOM", "THE CLIFF ROAD", "THE RADIO MAST"};
  if (z == "suburbs") return {"ELM ROW", "THE CUL-DE-SAC", "THE SCHOOL FIELD", "THE SHOPPING PARADE", "THE PLAYGROUND", "THE CHURCH CAR PARK"};
  if (z == "highway") return {"THE ON-RAMP", "THE TOLL PLAZA", "THE OVERPASS", "THE SERVICE STATION", "THE JAMMED LANES", "THE BRIDGE"};
  if (z == "harbour") return {"THE FISH MARKET", "CONTAINER ROW", "THE CRANES", "THE DRY DOCK", "THE PIER", "THE LANDING SHIP"};
  if (z == "hospital") return {"THE CAR PARK", "THE LOBBY", "THE WARDS", "THE PHARMACY", "THE AMBULANCE BAY", "THE ROOF"};
  if (z == "signal") return {"THE ACCESS ROAD", "THE FENCE LINE", "THE TRANSMITTER HALL", "THE CABLE RUN", "THE RELAY STATION", "THE TOWER FOOT"};
  if (z == "forge") return {"THE TRUCK YARD", "THE ORE STORE", "THE FURNACE HALL", "THE ROLLING MILL", "THE CASTING FLOOR", "THE SLAG HEAP"};
  if (z == "dam") return {"THE ACCESS ROAD", "THE SPILLWAY", "THE TURBINE DECK", "THE CONTROL ROOM", "THE CREST", "THE INTAKE TOWER"};
  if (z == "station") return {"THE DISH ARRAY", "THE CONTROL BLOCK", "THE DATA VAULT", "THE COOLING PLANT", "THE ANTENNA FIELD", "THE OBSERVATORY"};
  if (z == "gate") return {"THE VALLEY FLOOR", "THE SCREE SLOPE", "THE OUTER RING", "THE CAVE MOUTH", "THE SEALED DOOR", "THE WAY DOWN"};
  if (z == "cave") return {"THE DESCENT", "THE DRIP HALL", "THE CAVE BRIDGE", "THE LAST LINE", "THE CHAMBER OF TAPS", "THE DEEP"};
  if (z == "dock") return {"THE COLLAR", "LOCK TWO", "THE MANIFEST BAY", "THE TRANSFER DECK", "CUSTOMS", "THE GANTRY"};
  if (z == "spine1" || z == "spine2")
    return {"THE FORWARD SPINE", "THE MAINTENANCE RUN", "BULKHEAD NINE", "THE CABLE TRUNK", "THE KEEL", "THE STRUT GALLERY"};
  if (z == "junction") return {"THE NORTH DOOR", "THE CROSSING", "THE SWITCHBACK", "THE INTERCHANGE", "THE SIGNAL ROOM", "THE WEST DOOR"};
  if (z == "promenade") return {"THE BOULEVARD", "THE BANDSTAND", "THE ARCADE", "FOUNTAIN COURT", "THE OBSERVATION RAIL", "CAFE ROW"};
  if (z == "greenhouse") return {"THE SEED VAULT", "IRRIGATION", "THE CANOPY WALK", "THE ROOT CELLAR", "THE GROW HALL", "THE PUMP HOUSE"};
  if (z == "medbay") return {"TRIAGE", "RECOVERY", "THE PHARMACY", "SURGERY", "ISOLATION", "THE MORGUE"};
  if (z == "reactor") return {"THE INTAKE", "THE COOLANT GALLERY", "THE TURBINE HALL", "THE CONTROL ROOM", "THE CORE WALK", "THE VENT STACK"};
  if (z == "choir") return {"THE LISTENING POST", "THE NAVE", "THE CHANNEL ROOM", "THE ECHO CHAMBER", "THE ANTENNA FIELD", "THE LOFT"};
  if (z == "deckzero") return {"THE LOWER RING", "THE SUMP", "THE DARK DECK", "BALLAST", "THE PRESSURE DOOR", "THE DAIS"};
  return {"SECTOR A", "SECTOR B", "SECTOR C", "SECTOR D", "SECTOR E", "SECTOR F"};
}

std::string upperName(std::string s) {
  for (char& ch : s) ch = static_cast<char>(std::toupper(static_cast<unsigned char>(ch)));
  return s;
}

}  // namespace

bool isExpedition(const MissionDef& m) noexcept {
  return m.mode.empty() && m.layout.empty() && m.expedition && (m.campaignIndex > 0 || m.expeditionSet);
}

Site buildExpedition(const MissionDef& m) {
  Site s;
  s.consumesWaves = true;
  Builder b;
  u32 seed = 2166136261u;
  for (char ch : m.id) seed = (seed ^ static_cast<u8>(ch)) * 16777619u;
  Rng rng{seed};

  // ---- the encounters, from the mission's waves
  struct Foe {
    std::string id;
    i32 n;
    bool marsh = false;  // waits under the marsh (WaveSpawn::marsh)
  };
  auto ceilCount = [](i32 count, f32 k) { return static_cast<i32>(std::ceil(static_cast<f32>(count) * k)); };
  std::vector<std::vector<Foe>> enc;
  const auto& W = m.waves;
  if (W.empty()) {
    // A mission that is only its boss gets a road to it.
    enc.push_back({{"thrall", 5}});
    enc.push_back({{"drone", 5}, {"thrall", 3}});
    enc.push_back({{"warden", 2}, {"thrall", 5}});
  } else {
    enc.push_back({{W[0].enemyId, std::max(2, (W[0].count + 1) / 2), W[0].marsh}});
    for (usize i = 0; i < W.size(); ++i) {
      std::vector<Foe> e{{W[i].enemyId, ceilCount(W[i].count, 1.3f), W[i].marsh}};
      if (i > 0) e.push_back({W[i - 1].enemyId, std::max(1, ceilCount(W[i - 1].count, 0.4f)), W[i - 1].marsh});
      enc.push_back(e);
    }
    std::vector<Foe> last;
    for (const WaveSpawn& w : W) last.push_back({w.enemyId, std::max(1, ceilCount(w.count, 0.6f)), w.marsh});
    enc.push_back(last);
  }
  // ---- the legs: the mission's own stages, or a clear per encounter, and
  // the boss (if any) last.
  const bool boss = !m.bossId.empty();
  std::vector<MissionStage> plan;
  for (const MissionStage& st : m.stages) {
    if (st.kind == "boss" && !boss) continue;  // no boss to fight
    plan.push_back(st);
  }
  if (plan.empty()) {
    while (enc.size() > 6) enc.erase(enc.begin() + 1);
    for (usize i = 0; i < enc.size(); ++i) plan.push_back(MissionStage{});
  }
  const bool planHasBoss = std::any_of(plan.begin(), plan.end(), [](const MissionStage& st) { return st.kind == "boss"; });
  if (boss && !planHasBoss) plan.push_back(MissionStage{.kind = "boss"});
  std::stable_partition(plan.begin(), plan.end(), [](const MissionStage& st) { return st.kind != "boss"; });
  const auto areaCount = static_cast<i32>(plan.size());
  const auto fights = static_cast<i32>(
      std::count_if(plan.begin(), plan.end(), [](const MissionStage& st) { return st.kind != "boss"; }));
  std::vector<std::vector<Foe>> legEnc;
  for (i32 k = 0; k < fights; ++k) {
    const i32 src = fights <= 1 ? static_cast<i32>(enc.size()) - 1
                                : static_cast<i32>(std::lround(static_cast<f32>(k) * static_cast<f32>(enc.size() - 1) /
                                                               static_cast<f32>(fights - 1)));
    legEnc.push_back(enc[static_cast<usize>(std::clamp(src, 0, static_cast<i32>(enc.size()) - 1))]);
  }
  const std::string structureId = m.campaign == "earth" ? "relay_mast" : "resonance_tap";

  // ---- where the areas go: a zig-zag north, ending at the origin
  const f32 baseL = std::clamp(m.arenaSize * 0.42f, 38.0f, 64.0f);
  const auto count = static_cast<usize>(areaCount);
  std::vector<f32> L(count), C(count);
  std::vector<glm::vec3> dir(count), centre(count, glm::vec3(0.0f));  // centre[0]: the origin
  for (usize i = 0; i < count; ++i) {
    L[i] = baseL * rng.range(0.88f, 1.12f);
    if (plan[i].kind == "boss") L[i] = baseL * 1.25f;
    C[i] = rng.range(22.0f, 34.0f);
    dir[i] = (i % 2 == 0) ? glm::vec3(0, 0, 1) : (i % 4 == 1 ? glm::vec3(1, 0, 0) : glm::vec3(-1, 0, 0));
  }
  for (usize i = 0; i + 1 < count; ++i) centre[i + 1] = centre[i] + dir[i] * (L[i] * 0.5f + C[i] + L[i + 1] * 0.5f);
  const glm::vec3 shift = centre[count - 1];
  for (glm::vec3& c : centre) c -= shift;

  const glm::vec3 floorTint = m.floorColour;
  const glm::vec3 wallTint = glm::mix(m.floorColour, glm::vec3(0.36f, 0.38f, 0.42f), 0.55f);
  const glm::vec3 trimTint = glm::mix(m.floorColour, glm::vec3(0.18f, 0.19f, 0.22f), 0.6f);
  const glm::vec3 lampTint = m.campaign == "earth" ? glm::vec3(1.0f, 0.82f, 0.55f)
                                                   : glm::mix(glm::vec3(0.55f, 0.85f, 1.0f), m.sunColour, 0.35f);
  constexpr f32 H = 7.0f, T = 0.6f, DOOR = 3.2f;  // wall height, thickness, half a doorway

  // One side of an area's wall, with a doorway in it if `door`.
  auto side = [&](glm::vec3 c, f32 half, glm::vec3 n, bool door) {
    const glm::vec3 t(-n.z, 0.0f, n.x);  // along the side
    const glm::vec3 mid = c + n * (half + T * 0.5f);
    auto seg = [&](f32 a0, f32 a1) {
      const glm::vec3 p0 = mid + t * a0 - n * (T * 0.5f), p1 = mid + t * a1 + n * (T * 0.5f);
      b.box(p0.x, p1.x, -0.4f, H, p0.z, p1.z, wallTint, true, 0.3f, 0.7f);
    };
    if (!door) {
      seg(-half - T, half + T);
      return;
    }
    seg(-half - T, -DOOR);
    seg(DOOR, half + T);
    // a lit frame round the doorway, so the way on reads from across a room
    for (f32 a : {-DOOR, DOOR}) {
      const glm::vec3 p = mid + t * a;
      b.lit(p.x - 0.18f, p.x + 0.18f, 0.0f, 4.2f, p.z - 0.18f, p.z + 0.18f, lampTint, 2.6f);
    }
  };

  const std::vector<std::string> names = areaNames(m);
  for (usize i = 0; i < count; ++i) {
    const glm::vec3 c = centre[i];
    const f32 half = L[i] * 0.5f;
    const bool hasEntry = i > 0, hasExit = i + 1 < count;
    const glm::vec3 inDir = hasEntry ? dir[i - 1] : glm::vec3(0, 0, 1);
    const glm::vec3 outDir = dir[i];

    b.box(c.x - half - T, c.x + half + T, -0.4f, 0.0f, c.z - half - T, c.z + half + T, floorTint, true, 0.2f, 0.85f);
    for (glm::vec3 n : {glm::vec3(0, 0, 1), glm::vec3(0, 0, -1), glm::vec3(1, 0, 0), glm::vec3(-1, 0, 0)}) {
      const bool door = (hasExit && n == outDir) || (hasEntry && n == -inDir);
      side(c, half, n, door);
    }
    // lamps on the corners and halfway along the walls
    for (f32 sx : {-1.0f, 0.0f, 1.0f}) {
      for (f32 sz : {-1.0f, 0.0f, 1.0f}) {
        if (sx == 0.0f && sz == 0.0f) continue;
        const glm::vec3 p = c + glm::vec3(sx * (half - 0.4f), 0.0f, sz * (half - 0.4f));
        b.lit(p.x - 0.25f, p.x + 0.25f, H - 1.2f, H - 0.4f, p.z - 0.25f, p.z + 0.25f, lampTint, 2.2f);
      }
    }

    const glm::vec3 entry = hasEntry ? c - inDir * half : c - glm::vec3(0, 0, 1) * (half - 4.0f);
    const glm::vec3 exit = hasExit ? c + outDir * half : c;
    SiteArea area{.name = i == count - 1 ? upperName(m.name) : names[i % names.size()],
                  .min = c - glm::vec3(half, 0.0f, half),
                  .max = c + glm::vec3(half, H, half),
                  .entry = entry,
                  .exit = exit,
                  .hasEntry = hasEntry,
                  .hasExit = hasExit};
    s.areas.push_back(area);

    // ---- cover, kept off the lane between the doors and off the middle
    auto laneDist = [&](glm::vec3 p) {
      auto segDist = [](glm::vec3 q, glm::vec3 a, glm::vec3 e) {
        const glm::vec3 ab = e - a;
        const f32 t = std::clamp(glm::dot(q - a, ab) / std::max(1e-4f, glm::dot(ab, ab)), 0.0f, 1.0f);
        glm::vec3 d = q - (a + ab * t);
        d.y = 0.0f;
        return glm::length(d);
      };
      return std::min(segDist(p, entry, c), segDist(p, c, exit));
    };
    const auto cover = static_cast<i32>(std::round(L[i] * L[i] / 170.0f * std::max(0.3f, m.coverDensity)));
    for (i32 k = 0, tries = 0; k < cover && tries < cover * 8; ++tries) {
      const glm::vec3 p = c + glm::vec3(rng.range(-half + 4, half - 4), 0.0f, rng.range(-half + 4, half - 4));
      if (laneDist(p) < 3.8f) continue;
      if (glm::length(glm::vec2(p.x - c.x, p.z - c.z)) < 6.0f) continue;
      const f32 r = rng.next();
      f32 w = rng.range(1.2f, 3.2f), d = rng.range(1.2f, 3.2f), h = rng.range(1.1f, 2.3f);
      if (r < 0.12f) {  // a pillar
        w = d = rng.range(1.4f, 2.0f);
        h = rng.range(4.0f, 6.5f);
      } else if (r < 0.3f) {  // a low wall
        w = rng.range(4.0f, 7.0f);
        d = 0.8f;
        h = 1.3f;
      }
      if (rng.next() < 0.5f) std::swap(w, d);
      const glm::vec3 coverTint = rng.next() < 0.5f ? trimTint : wallTint * 0.85f;
      b.box(p.x - w * 0.5f, p.x + w * 0.5f, 0.0f, h, p.z - d * 0.5f, p.z + d * 0.5f, coverTint, true, 0.35f, 0.65f);
      ++k;
    }

    // ---- the corridor on to the next area
    if (hasExit) {
      const glm::vec3 p0 = exit, p1 = centre[i + 1] - outDir * (L[i + 1] * 0.5f);
      const glm::vec3 t(-outDir.z, 0.0f, outDir.x);
      const glm::vec3 a = p0 - t * (DOOR + T), q = p1 + t * (DOOR + T);
      b.box(std::min(a.x, q.x), std::max(a.x, q.x), -0.4f, 0.0f, std::min(a.z, q.z), std::max(a.z, q.z), trimTint,
            true, 0.25f, 0.8f);
      for (f32 sgn : {-1.0f, 1.0f}) {
        const glm::vec3 w0 = p0 + t * sgn * DOOR, w1 = p1 + t * sgn * (DOOR + T);
        b.box(std::min(w0.x, w1.x), std::max(w0.x, w1.x), -0.4f, H, std::min(w0.z, w1.z), std::max(w0.z, w1.z),
              wallTint, true, 0.3f, 0.7f);
        const glm::vec3 l0 = p0 + t * sgn * (DOOR - 0.1f), l1 = p1 + t * sgn * (DOOR - 0.3f);
        b.lit(std::min(l0.x, l1.x), std::max(l0.x, l1.x), H - 0.5f, H - 0.3f, std::min(l0.z, l1.z),
              std::max(l0.z, l1.z), lampTint, 1.8f);
      }
    }

    // ---- resupply in the doorway, where everyone walks
    {
      const glm::vec3 fwd = hasEntry ? inDir : glm::vec3(0, 0, 1);
      const glm::vec3 base = entry + fwd * 3.0f;
      s.ammoCaches.push_back(base);
      s.ammoCaches.push_back(base + fwd * 2.2f);
      s.medkits.push_back(base + fwd * 4.4f);
    }

    // ---- who is here, and what wakes them
    const std::string gid = "area" + std::to_string(i);
    SiteTrigger trig{.id = gid};
    if (hasEntry) {
      const glm::vec3 p = entry + inDir * 2.5f;
      const glm::vec3 t(-inDir.z, 0.0f, inDir.x);
      const glm::vec3 a = p - t * (DOOR + 1.0f) - inDir * 2.5f, q = p + t * (DOOR + 1.0f) + inDir * 2.5f;
      trig.min = glm::vec3(std::min(a.x, q.x), -1.0f, std::min(a.z, q.z));
      trig.max = glm::vec3(std::max(a.x, q.x), 5.0f, std::max(a.z, q.z));
    } else {
      // the first area wakes a few steps in from where you start
      const glm::vec3 p = entry + glm::vec3(0, 0, 1) * 8.0f;
      trig.min = glm::vec3(c.x - half, -1.0f, p.z - 1.0f);
      trig.max = glm::vec3(c.x + half, 5.0f, p.z + 1.0f);
    }
    s.triggers.push_back(trig);

    const MissionStage& stage = plan[i];
    const bool bossArea = stage.kind == "boss";
    i32 legIndex = 0;
    for (usize k = 0; k < i; ++k) {
      if (plan[k].kind != "boss") ++legIndex;
    }
    const std::vector<Foe> foes =
        bossArea ? std::vector<Foe>{} : legEnc[static_cast<usize>(std::min(legIndex, std::max(0, fights - 1)))];
    // Thinner guards where the leg is not a straight fight: reinforcements
    // make up the rest.
    const f32 guardScale = stage.kind == "clear" ? 1.0f : 0.6f;
    const glm::vec3 farDir = hasEntry ? inDir : glm::vec3(0, 0, 1);
    auto farPoint = [&](f32 minFrac) {
      for (i32 tries = 0; tries < 16; ++tries) {
        const glm::vec3 p = c + glm::vec3(rng.range(-half + 3, half - 3), 0.0f, rng.range(-half + 3, half - 3));
        if (glm::dot(p - entry, farDir) < L[i] * minFrac) continue;
        return p;
      }
      return c + farDir * (half * 0.5f);
    };
    i32 guards = 0;
    for (const Foe& f : foes) {
      const i32 n = std::max(1, static_cast<i32>(std::round(static_cast<f32>(f.n) * guardScale)));
      glm::vec3 three(0.0f);
      for (i32 k = 0; k < n; ++k) {
        glm::vec3 at = farPoint(0.33f);
        if (f.marsh) {
          // Under the marsh they wait in threes, a few metres apart.
          if (k % 3 == 0) three = at;
          at = three + glm::vec3(std::cos(static_cast<f32>(k) * 2.1f) * 2.5f, 0.0f, std::sin(static_cast<f32>(k) * 2.1f) * 2.5f);
        }
        s.hostiles.push_back({.enemyId = f.id, .position = at, .wakeOn = gid, .group = gid, .marsh = f.marsh});
        ++guards;
      }
    }

    // ---- what you are doing here
    if (hasEntry) {
      s.objectives.push_back({.text = "PUSH ON TO " + area.name, .hint = "FOLLOW THE ARROW", .trigger = gid});
    }
    const usize objIndex = s.objectives.size();
    SiteObjective work;
    auto said = [&](const std::string& fallback) { return stage.text.empty() ? fallback : upperName(stage.text); };
    std::vector<std::string> reinforceTypes;
    for (const Foe& f : foes) reinforceTypes.push_back(f.id);
    auto ring = [&](glm::vec3 at, f32 radius, glm::vec3 colour) {
      for (i32 k = 0; k < 16; ++k) {
        const f32 a = static_cast<f32>(k) / 16.0f * 6.2831853f;
        const glm::vec3 p = at + glm::vec3(std::cos(a), 0.0f, std::sin(a)) * radius;
        s.markers.push_back({.min = p - glm::vec3(0.35f, 0.0f, 0.35f), .max = p + glm::vec3(0.35f, 0.08f, 0.35f),
                             .colour = colour, .objective = objIndex});
      }
    };
    if (bossArea) {
      work.text = said("DEFEAT THE " + upperName(m.bossId));
      work.hint = "IT IS WHAT THE WHOLE ROUTE WAS FOR";
      work.needsBoss = true;
      s.hasBossSpawn = true;
      s.bossSpawn = c + outDir * (half * 0.35f);
      s.bossWaitsOn = gid;
    } else if (stage.kind == "destroy") {
      for (i32 k = 0; k < std::max(1, stage.n); ++k) {
        s.hostiles.push_back({.enemyId = stage.target.empty() ? structureId : stage.target,
                              .position = farPoint(0.25f), .group = gid + "_targets"});
      }
      work.text = said("DESTROY THE TARGETS IN " + area.name);
      work.needsClear = true;
      work.clearGroup = gid + "_targets";
    } else if (stage.kind == "champion") {
      // One heavy, in a room of its own, standing where the far door is.
      s.hostiles.push_back({.enemyId = stage.target.empty() ? "executor_1" : stage.target,
                            .position = c + farDir * (half * 0.45f), .wakeOn = gid, .group = gid + "_champion"});
      work.text = said("DEFEAT THE GUARDIAN");
      work.needsClear = true;
      work.champion = true;
      work.clearGroup = gid + "_champion";
    } else if (stage.kind == "sequence") {
      // The taps stand in a ring, and reinforcements keep coming while you
      // work out the order.
      const i32 n = std::max(2, stage.n > 0 ? stage.n : 6);
      for (i32 k = 0; k < n; ++k) {
        const f32 a = static_cast<f32>(k) / static_cast<f32>(n) * 6.2831853f + 0.4f;
        s.hostiles.push_back({.enemyId = stage.target.empty() ? structureId : stage.target,
                              .position = c + glm::vec3(std::cos(a), 0.0f, std::sin(a)) * (half * 0.55f),
                              .group = gid + "_seq"});
      }
      work.text = said("BREAK THE TAPS IN THE ORDER THEY SING");
      work.sequence = true;
      work.clearGroup = gid + "_seq";
      work.reinforce = reinforceTypes;
      work.areaMin = area.min;
      work.areaMax = area.max;
      work.reinforceGroup = gid + "_waves";
    } else if (stage.kind == "collect") {
      for (i32 k = 0; k < std::max(1, stage.n); ++k) s.cores.push_back({.position = farPoint(0.15f), .group = gid});
      work.text = said("RECOVER THE CORES IN " + area.name);
      work.collectGroup = gid;
    } else if (stage.kind == "hold" || stage.kind == "uplink") {
      const bool uplink = stage.kind == "uplink";
      work.timed = uplink ? SiteObjective::Timed::Uplink : SiteObjective::Timed::Hold;
      work.seconds = static_cast<f32>(std::max(10, stage.n > 0 ? stage.n : 30));
      work.zone = c;
      work.zoneRadius = uplink ? 4.0f : 10.0f;
      work.reinforce = reinforceTypes;
      work.areaMin = area.min;
      work.areaMax = area.max;
      work.reinforceGroup = gid + "_waves";
      const glm::vec3 col = uplink ? glm::vec3(0.45f, 0.9f, 1.0f) : glm::vec3(1.0f, 0.75f, 0.3f);
      ring(c, work.zoneRadius, col);
      // Resupply inside the ring: a hold is a fight you may not walk away from.
      const f32 r = work.zoneRadius * 0.55f;
      s.ammoCaches.push_back(c + glm::vec3(r, 0.0f, 0.0f));
      s.ammoCaches.push_back(c + glm::vec3(-r, 0.0f, 0.0f));
      s.ammoCaches.push_back(c + glm::vec3(0.0f, 0.0f, r));
      s.medkits.push_back(c + glm::vec3(0.0f, 0.0f, -r));
      if (uplink) {  // the uplink itself: a lit mast in the middle of the room
        s.markers.push_back({.min = c + glm::vec3(-0.3f, 0.0f, -0.3f), .max = c + glm::vec3(0.3f, 4.5f, 0.3f),
                             .colour = col, .objective = objIndex});
      }
      work.text = said(uplink ? "RUN THE UPLINK IN " + area.name : "HOLD " + area.name);
    } else {
      work.text = said("CLEAR " + area.name);
      work.hint = std::to_string(guards) + (guards == 1 ? " HOSTILE" : " HOSTILES");
      work.needsClear = true;
      work.clearGroup = gid;
    }
    s.objectives.push_back(std::move(work));
  }

  s.parts = std::move(b.parts);
  s.floorY = 0.0f;
  s.playerSpawn = s.areas.front().entry;
  s.playerYawDegrees = 90.0f;  // facing +Z, the way the route starts
  s.title = upperName(m.name);
  return s;
}

// ============================================================
// ARENAS (Level::build): a walled field with cover, for a side contract.
// The original scattered the cover with the C library's rand() seeded 7;
// that sequence differs between C libraries, so this uses the generator
// above, seeded 7: the same rules, the same counts, a portable layout.
// ============================================================

// The mission's props (its `prop` lines, in the site's own coordinates):
// models where the game has them, each standing in a solid block if the
// line gives one.
void addMissionProps(Site& s, const MissionDef& m) {
  for (const MissionProp& p : m.props) {
    const usize first = s.parts.size();
    if (p.block.y > 0.0f) {
      Part box{.tint = {0.50f, 0.52f, 0.56f}, .metallic = 0.22f, .roughness = 0.46f, .wear = 0.7f};
      box.min = glm::vec3(p.x - p.block.x, s.floorY, p.z - p.block.z);
      box.max = glm::vec3(p.x + p.block.x, s.floorY + p.block.y, p.z + p.block.z);
      s.parts.push_back(box);
    }
    dressAsProp(s, s.parts, first,
                {.id = p.id, .position = {p.x, s.floorY, p.z}, .yawDegrees = p.yawDegrees, .size = p.size});
  }
}

// ---- scenery: the plain boxes of an arena or an expedition as 3D models
// (app/PropModels.h), each stretched to its box so collision stays as it
// was: long tall boxes become lengths of wall, low long ones sandbags,
// blocks crates (or cars, or rubble), tall thin ones pillars. Which models,
// by the mission's ground; a box with no model for its kind stays a box.

struct Scenery {
  SceneryModel wall, block, wideBlock, barricade, pillar;
};

constexpr SceneryModel kKourouWall{"kourou_wall", {8.0f, 5.96f, 1.54f}};
constexpr SceneryModel kCaveWall{"cave_wall", {14.08f, 11.51f, 6.77f}};
constexpr SceneryModel kGlacierWall{"glacier_wall", {14.5f, 10.49f, 8.52f}};
constexpr SceneryModel kPitWall{"pit_wall", {8.15f, 6.89f, 7.7f}};
constexpr SceneryModel kHangarWall{"hangar_wall", {8.01f, 10.9f, 4.51f}};
constexpr SceneryModel kCrates{"crate_stack", {1.4f, 1.51f, 1.15f}};
constexpr SceneryModel kRubble{"rubble_pile", {4.99f, 1.48f, 3.1f}};
constexpr SceneryModel kCar{"wrecked_car", {3.53f, 1.59f, 4.88f}};
constexpr SceneryModel kPod{"supply_pod", {3.32f, 1.56f, 3.68f}};
constexpr SceneryModel kSandbags{"sandbags", {3.8f, 1.33f, 1.86f}};
constexpr SceneryModel kPillar{"cradle_pillar", {1.13f, 4.0f, 1.12f}};
constexpr SceneryModel kNone{};

Scenery sceneryFor(const MissionDef& m) {
  const std::string_view g = m.ground;
  if (m.id == "the_pit" || m.id == "the_sump") return {kPitWall, kCrates, kCrates, kSandbags, kPillar};
  if (g == "cave") return {kCaveWall, kRubble, kRubble, kRubble, kCaveWall};
  if (g == "snow") return {kGlacierWall, kCrates, kPod, kSandbags, kGlacierWall};
  if (g == "clay" || g == "sand") return {kPitWall, kCrates, kRubble, kSandbags, kCaveWall};
  if (g == "city" || g == "cobbles") return {kKourouWall, kCrates, kCar, kSandbags, kPillar};
  if (m.campaign == "earth" || g == "pad") return {kKourouWall, kCrates, kPod, kSandbags, kPillar};
  return {kHangarWall, kCrates, kCrates, kSandbags, kPillar};
}

// A steady number from a place, so the same box always gets the same look.
u32 placeHash(glm::vec3 p) noexcept {
  u32 h = 2166136261u;
  for (f32 v : {p.x, p.z}) h = (h ^ static_cast<u32>(static_cast<i32>(std::floor(v * 4.0f)))) * 16777619u;
  return h ^ (h >> 15);
}

// Lays `model` along the box [lo, hi] (its long side), in pieces about the
// model's own length, each stretched to fill its share. `facing`: the side
// its front should face (a wall's inside); the first piece takes the box.
void layPropAlong(Site& s, usize part, const SceneryModel& model, glm::vec3 facing, bool castsShadow) {
  const Part box = s.parts[part];
  const glm::vec3 size = box.max - box.min;
  const bool alongX = size.x >= size.z;
  const f32 length = alongX ? size.x : size.z, depth = alongX ? size.z : size.x;
  // A wall much taller than the model is built up in rows; each row's height
  // (the model scaled to it) sets how long a piece is.
  const i32 rows = std::max(1, static_cast<i32>(std::lround(size.y / (model.size.y * 1.25f))));
  const f32 rowHeight = size.y / static_cast<f32>(rows);
  const f32 pieceLength = model.size.x * std::clamp(rowHeight / model.size.y, 0.6f, 1.6f);
  const i32 pieces = std::max(1, static_cast<i32>(std::lround(length / std::max(0.5f, pieceLength))));
  const f32 each = length / static_cast<f32>(pieces);
  const glm::vec3 mid = (box.min + box.max) * 0.5f;
  // Front (+z as modelled) toward `facing`: yaw 0 faces +z, 180 -z, 90 +x, 270 -x.
  f32 yaw;
  if (alongX) {
    yaw = facing.z >= mid.z ? 0.0f : 180.0f;
  } else {
    yaw = facing.x >= mid.x ? 90.0f : 270.0f;
  }
  for (i32 r = 0; r < rows; ++r) {
    const f32 y = box.min.y + rowHeight * static_cast<f32>(r);
    for (i32 k = 0; k < pieces; ++k) {
      const f32 a = -length * 0.5f + each * (static_cast<f32>(k) + 0.5f);
      const glm::vec3 at = alongX ? glm::vec3(mid.x + a, y, mid.z) : glm::vec3(mid.x, y, mid.z + a);
      // The first piece stands in for the box; the rest are only drawn with it.
      if (r == 0 && k == 0) s.parts[part].prop = static_cast<i32>(s.props.size());
      s.props.push_back({.id = std::string(model.id), .position = at, .yawDegrees = yaw, .castsShadow = castsShadow,
                         .fit = {each, rowHeight, depth}, .many = true});
    }
  }
}

// One box, the model fitted to it whole, turned a quarter if that stretches it less.
void fitPropTo(Site& s, usize part, const SceneryModel& model, bool castsShadow, usize count) {
  fitPropTo(s, s.parts, part, model, castsShadow, count);
}

void fitPropTo(Site& s, std::vector<Part>& parts, usize part, const SceneryModel& model, bool castsShadow, usize count) {
  // The boxes from `part`, `count` of them, as one: a boulder and its cap.
  glm::vec3 lo = parts[part].min, hi = parts[part].max;
  for (usize i = part + 1; i < part + count && i < parts.size(); ++i) {
    lo = glm::min(lo, parts[i].min);
    hi = glm::max(hi, parts[i].max);
  }
  const glm::vec3 size = hi - lo;
  const f32 straight = std::abs(std::log((size.x / size.z) / (model.size.x / model.size.z)));
  const f32 turned = std::abs(std::log((size.z / size.x) / (model.size.x / model.size.z)));
  const bool quarter = turned < straight;
  const u32 h = placeHash(lo);
  const f32 yaw = (quarter ? 90.0f : 0.0f) + ((h & 1u) != 0u ? 180.0f : 0.0f);
  const glm::vec3 fit = quarter ? glm::vec3(size.z, size.y, size.x) : size;
  const glm::vec3 mid = (lo + hi) * 0.5f;
  const auto index = static_cast<i32>(s.props.size());
  for (usize i = part; i < part + count && i < parts.size(); ++i) parts[i].prop = index;
  s.props.push_back({.id = std::string(model.id), .position = {mid.x, lo.y, mid.z}, .yawDegrees = yaw,
                     .castsShadow = castsShadow, .fit = fit, .many = true});
}

void fitPropFacing(Site& s, std::vector<Part>& parts, usize first, usize count, std::string_view id, f32 yawDegrees,
                   bool castsShadow) {
  if (first >= parts.size() || count == 0) return;
  glm::vec3 lo = parts[first].min, hi = parts[first].max;
  for (usize i = first + 1; i < first + count && i < parts.size(); ++i) {
    lo = glm::min(lo, parts[i].min);
    hi = glm::max(hi, parts[i].max);
  }
  const glm::vec3 size = hi - lo;
  // A quarter turn swaps which way is across and which is along.
  const bool quarter = std::fmod(std::abs(yawDegrees) + 45.0f, 180.0f) > 90.0f;
  const glm::vec3 fit = quarter ? glm::vec3(size.z, size.y, size.x) : size;
  const glm::vec3 mid = (lo + hi) * 0.5f;
  const auto index = static_cast<i32>(s.props.size());
  for (usize i = first; i < first + count && i < parts.size(); ++i) parts[i].prop = index;
  s.props.push_back({.id = std::string(id), .position = {mid.x, lo.y, mid.z}, .yawDegrees = yawDegrees,
                     .castsShadow = castsShadow, .fit = fit});
}

void dressLayoutWalls(Site& s, const SceneryModel& wall, const SceneryModel& pillar, const SceneryModel& railing) {
  // A built place's walls as `wall` pieces (fronts toward where you start),
  // its posts as `pillar`s; anything else, and anything already a prop,
  // stays as it is.
  const usize end = s.parts.size();
  for (usize i = 0; i < end; ++i) {
    const Part& p = s.parts[i];
    if (p.prop >= 0 || p.terrain || p.emissive || !p.solid) continue;
    const glm::vec3 size = p.max - p.min;
    const f32 longSide = std::max(size.x, size.z), shortSide = std::min(size.x, size.z);
    if (size.y >= 0.8f && size.y <= 1.3f && shortSide <= 0.35f && longSide >= 2.0f) {
      if (!railing.id.empty()) layPropAlong(s, i, railing, s.playerSpawn, false);  // a deck's edge
    } else if (size.y >= 2.2f && shortSide <= 1.7f && longSide >= 1.2f) {
      if (!wall.id.empty()) layPropAlong(s, i, wall, s.playerSpawn, true);
    } else if (size.y >= 2.2f && longSide <= 1.4f && shortSide >= 0.3f) {
      if (!pillar.id.empty()) fitPropTo(s, i, pillar, true);
    }
  }
}

void dressScenery(Site& s, const MissionDef& m, usize firstPart) {
  const Scenery look = sceneryFor(m);
  // Which way a wall faces: into the area it bounds (an arena's middle).
  auto inside = [&](glm::vec3 at) {
    glm::vec3 best(0.0f);
    f32 bestDist = 1e30f;
    for (const SiteArea& a : s.areas) {
      const glm::vec3 c = (a.min + a.max) * 0.5f;
      const f32 d = glm::length(glm::vec2(c.x - at.x, c.z - at.z));
      if (d < bestDist) {
        bestDist = d;
        best = c;
      }
    }
    return best;
  };
  const usize end = s.parts.size();
  for (usize i = firstPart; i < end; ++i) {
    const Part& p = s.parts[i];
    if (p.prop >= 0 || p.terrain || p.emissive || !p.solid) continue;
    const glm::vec3 size = p.max - p.min;
    if (p.max.y < 0.3f) continue;  // a floor
    const f32 longSide = std::max(size.x, size.z), shortSide = std::min(size.x, size.z);
    const glm::vec3 mid = (p.min + p.max) * 0.5f;
    if (size.y >= 4.5f && longSide >= 5.0f && shortSide <= 3.4f) {
      if (!look.wall.id.empty()) layPropAlong(s, i, look.wall, inside(mid), true);
    } else if (size.y >= 3.4f && longSide <= 2.6f) {
      if (!look.pillar.id.empty()) fitPropTo(s, i, look.pillar, true);
    } else if (size.y <= 2.0f && longSide >= 3.6f && longSide >= shortSide * 2.2f) {
      if (!look.barricade.id.empty()) layPropAlong(s, i, look.barricade, mid + glm::vec3(1.0f), false);
    } else if (size.y <= 3.5f && longSide <= 6.0f) {
      // Low and wide: a car or a pod or rubble, now and then; else crates.
      const bool wide = size.y <= 1.8f && longSide >= 2.4f && (placeHash(mid) % 3u) != 0u;
      const SceneryModel& model = wide ? look.wideBlock : look.block;
      if (model.id.empty()) continue;
      // Much longer than it is: a row of them, not one stretched.
      const f32 modelAspect = std::max(model.size.x, model.size.z) / std::min(model.size.x, model.size.z);
      if (longSide / shortSide > modelAspect * 1.6f) {
        layPropAlong(s, i, model, mid + glm::vec3(placeHash(mid) & 1u ? 1.0f : -1.0f), size.y > 1.4f);
      } else {
        fitPropTo(s, i, model, size.y > 1.4f);
      }
    }
  }
}

Site buildArena(const MissionDef& m) {
  Site s;
  s.arena = true;
  const f32 size = std::max(20.0f, m.arenaSize);
  const f32 half = size * 0.5f;
  s.arenaHalf = half;
  constexpr f32 kWallHeight = 6.0f, kWallHalf = 1.5f;

  // The floor: the Terrain surface, in the mission's colour.
  s.parts.push_back({.min = {-half - kWallHalf, -0.4f, -half - kWallHalf},
                     .max = {half + kWallHalf, 0.0f, half + kWallHalf},
                     .tint = m.floorColour,
                     .metallic = 0.0f,
                     .roughness = 0.92f,
                     .wear = 0.0f,
                     .terrain = true});
  // Plate and concrete, not polished metal (Level::collect's wallBase).
  const Part wallBase{.tint = {0.46f, 0.49f, 0.54f}, .metallic = 0.22f, .roughness = 0.46f, .wear = 0.7f,
                      .anisotropy = 0.35f};
  auto addBox = [&](const Part& look, glm::vec3 centre, glm::vec3 halfExt) {
    Part p = look;
    p.min = centre - halfExt;
    p.max = centre + halfExt;
    s.parts.push_back(p);
  };
  const glm::vec3 h(0.0f, kWallHeight * 0.5f, 0.0f);
  addBox(wallBase, glm::vec3(0, 0, -half) + h, {half + kWallHalf, kWallHeight * 0.5f, kWallHalf});
  addBox(wallBase, glm::vec3(0, 0, half) + h, {half + kWallHalf, kWallHeight * 0.5f, kWallHalf});
  addBox(wallBase, glm::vec3(-half, 0, 0) + h, {kWallHalf, kWallHeight * 0.5f, half + kWallHalf});
  addBox(wallBase, glm::vec3(half, 0, 0) + h, {kWallHalf, kWallHeight * 0.5f, half + kWallHalf});

  // The mission's props first, so random cover keeps clear of them.
  const usize firstCover = s.parts.size();
  addMissionProps(s, m);

  // Cover: about half blocks (chest high), a third long low barricades, the
  // rest pillars, tinted apart so you can tell at sixty metres which is which.
  Rng rng{7u};
  const f32 clearRadius = std::max(7.0f, size * 0.075f);
  const i32 attempts = std::clamp(static_cast<i32>(size * size / 190.0f * std::max(0.0f, m.coverDensity)), 0, 260);
  for (i32 i = 0; i < attempts; ++i) {
    const f32 x = rng.range(-half + 5.0f, half - 5.0f);
    const f32 z = rng.range(-half + 5.0f, half - 5.0f);
    if (std::hypot(x, z) < clearRadius) continue;
    const f32 roll = rng.next();
    glm::vec3 ext;
    Part look = wallBase;
    if (roll < 0.48f) {  // a block
      ext = {rng.range(0.7f, 1.5f), rng.range(0.85f, 1.7f), rng.range(0.7f, 1.5f)};
      look.tint = {0.60f, 0.63f, 0.68f};
      look.wear = 1.1f;
    } else if (roll < 0.80f) {  // a barricade, a quarter turn or none
      ext = {rng.range(2.2f, 4.6f), rng.range(0.6f, 0.95f), rng.range(0.4f, 0.7f)};
      if (rng.next() < 0.5f) std::swap(ext.x, ext.z);
      look.tint = {0.52f, 0.47f, 0.40f};
      look.wear = 1.4f;
      look.roughness = 0.58f;
    } else {  // a pillar
      ext = {rng.range(0.6f, 1.1f), rng.range(1.8f, 3.4f), rng.range(0.6f, 1.1f)};
      look.tint = {0.38f, 0.41f, 0.47f};
      look.wear = 0.6f;
      look.roughness = 0.40f;
    }
    const glm::vec3 centre(x, ext.y, z);
    // No cover on cover: overlapping boxes make collision fight itself.
    bool clash = false;
    for (usize k = firstCover; k < s.parts.size(); ++k) {
      const Part& c = s.parts[k];
      if (centre.x + ext.x < c.min.x - 0.6f || centre.x - ext.x > c.max.x + 0.6f) continue;
      if (centre.z + ext.z < c.min.z - 0.6f || centre.z - ext.z > c.max.z + 0.6f) continue;
      clash = true;
      break;
    }
    if (!clash) addBox(look, centre, ext);
  }
  s.playerSpawn = {0.0f, 0.0f, 0.0f};
  s.playerYawDegrees = 90.0f;
  s.title = upperName(m.name);
  // The walls and the cover as models (the arena's own field is its middle).
  dressScenery(s, m, 1);
  return s;
}

glm::vec3 arenaSpawnPoint(const Site& site, i32 index, i32 total, f32 radius) noexcept {
  const f32 a = total > 0 ? static_cast<f32>(index) / static_cast<f32>(total) * 6.28318f : 0.0f;
  // a little per-index jitter so a wave does not read as a perfect ring
  const f32 jitter = static_cast<f32>((index * 37) % 100) / 100.0f * 0.35f;
  const f32 r = std::min(radius, site.arenaHalf - 3.0f);
  return {std::cos(a + jitter) * r, site.floorY, std::sin(a + jitter) * r};
}

bool siteAvailable(const MissionDef& m) noexcept {
  if (m.mode == "world" || m.mode == "pvp" || m.mode == "tuning") return true;
  if (!m.mode.empty()) return false;
  if (isExpedition(m) || m.layout.empty()) return true;
  return m.layout == "home" || m.layout == "kourou_block_d" || m.layout == "kourou" || m.layout == "cradle";
}

std::optional<Site> buildMissionSite(const MissionDef& m) {
  if (std::optional<Site> extra = buildExtraSite(m)) return extra;  // Stations.h
  if (m.mode == "pvp" || m.mode == "tuning") {
    // The Pit, the Sump and the Tuning are arenas; the Tuning's has the tap
    // in the middle, lit, where notes are banked.
    Site s = buildArena(m);
    if (m.mode == "tuning") {
      s.parts.push_back({.min = {-1.2f, 0.0f, -1.2f}, .max = {1.2f, 0.25f, 1.2f}, .tint = {0.30f, 0.32f, 0.36f}});
      s.parts.push_back({.min = {-0.35f, 0.25f, -0.35f}, .max = {0.35f, 2.6f, 0.35f}, .tint = {0.45f, 0.9f, 1.0f},
                         .emissive = true, .emissiveIntensity = 2.6f, .solid = false, .castShadow = false});
      s.parts.push_back({.min = {-3.2f, 0.0f, -3.2f}, .max = {3.2f, 0.04f, -3.1f}, .tint = {0.45f, 0.9f, 1.0f},
                         .emissive = true, .emissiveIntensity = 1.8f, .solid = false, .castShadow = false});
      s.parts.push_back({.min = {-3.2f, 0.0f, 3.1f}, .max = {3.2f, 0.04f, 3.2f}, .tint = {0.45f, 0.9f, 1.0f},
                         .emissive = true, .emissiveIntensity = 1.8f, .solid = false, .castShadow = false});
    }
    return s;
  }
  if (!m.mode.empty()) return std::nullopt;
  if (isExpedition(m)) {
    Site s = buildExpedition(m);
    addMissionProps(s, m);
    dressScenery(s, m, 0);
    return s;
  }
  if (!m.layout.empty()) return buildSite(m.layout);
  return buildArena(m);
}

std::vector<Collider> siteColliders(const Site& site) {
  std::vector<Collider> out;
  for (const Part& p : site.parts) {
    if (p.solid) out.push_back({p.min, p.max});
  }
  return out;
}

bool wallAt(std::span<const Collider> colliders, glm::vec3 point, glm::vec3& normalOut) noexcept {
  for (const Collider& c : colliders) {
    if (point.x < c.min.x || point.x > c.max.x) continue;
    if (point.y < c.min.y || point.y > c.max.y) continue;
    if (point.z < c.min.z || point.z > c.max.z) continue;
    // Inside this box: the nearest face (on x or z) wins.
    const f32 dxMin = point.x - c.min.x, dxMax = c.max.x - point.x;
    const f32 dzMin = point.z - c.min.z, dzMax = c.max.z - point.z;
    f32 best = dxMin;
    normalOut = glm::vec3(-1, 0, 0);
    if (dxMax < best) { best = dxMax; normalOut = glm::vec3(1, 0, 0); }
    if (dzMin < best) { best = dzMin; normalOut = glm::vec3(0, 0, -1); }
    if (dzMax < best) normalOut = glm::vec3(0, 0, 1);
    return true;
  }
  return false;
}

}  // namespace playground::game::erebus
