#pragma once
// =============================================================================
//  playground/game/erebus/Bot.h — a player made of rules, for the tests and
//  the headless co-op client (--connect HOST --scene erebus --headless).
//
//  It sees only what a player sees in the world it is given (a server's, or
//  a co-op client's replica) and answers with a PlayerCommand a tick:
//    - in a mission: shoot the nearest Cyber that is awake and in sight
//      (backing off if it is within 4 m); hurt, with nothing in sight, fetch
//      the nearest health drop; otherwise walk the route (Mission 1's: the
//      length of the house, then out into the street), then go after
//      whatever is still standing;
//    - at a station: walk to THE PAD (atPad() then says so).
// =============================================================================

#include "playground/core/Types.h"
#include "playground/game/erebus/MissionWorld.h"

#include <vector>

#include <glm/vec2.hpp>

namespace playground::game::erebus {

struct MissionBot {
  usize player = 0;
  // Waypoints on the ground (x, z), in order. Mission 1's by default.
  std::vector<glm::vec2> route{{0.0f, -24.0f}, {0.0f, 33.0f}, {0.0f, 45.0f}};
  usize leg = 0;

  [[nodiscard]] PlayerCommand think(const MissionWorld& world);
  // At a station: whether THE PAD is in reach.
  [[nodiscard]] bool atPad(const MissionWorld& world) const;
};

}  // namespace playground::game::erebus
