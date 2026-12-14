#pragma once
// =============================================================================
//  playground/game/erebus/OpenWorld.h — a planet's open world (a mission with
//  `mode = world`; ../cpp/src/World.h): one big place, not an arena or a
//  route. A flat landing ground in the middle, named regions round it
//  (mesas you climb by their stairs, canyons, boulder fields, ruined streets,
//  craters, spires, dunes, fissures of light) and cliffs all the way round.
//
//  Built from a seed taken from the mission id, never the clock: every
//  player's game builds exactly the same world, or the Cybers the host runs
//  would walk through walls that only exist for somebody else.
// =============================================================================

#include "playground/game/erebus/Site.h"

#include <string>
#include <utility>
#include <vector>

namespace playground::game::erebus {

struct MissionDef;

// The regions a biome gets when its mission names none (World.cpp).
[[nodiscard]] std::vector<std::pair<std::string, std::string>> defaultWorldRegions(const std::string& biome);

// The world as a Site: openWorld set, its parts, regions ([0] the landing
// ground), landing zones, arenaHalf = where the cliffs stand. The player
// starts on the middle landing zone.
[[nodiscard]] Site buildOpenWorldSite(const MissionDef& mission);

}  // namespace playground::game::erebus
