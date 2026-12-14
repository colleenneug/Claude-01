#pragma once
// =============================================================================
//  playground/game/erebus/Stations.h — the places Erebus Cradle has beyond
//  its missions' own sites, built as Sites so a MissionWorld can walk them:
//
//    "cradle"   THE CRADLE, the ark's station in orbit (../cpp/src/Station.cpp
//               buildCradle): three decks round an open concourse, galleries
//               and stairs, the arrivals and airlock tubes, side bays and lab
//               arms, the cupola that looks down, lit by strips. Its crew
//               stand where content/crew puts them.
//
//  and the mission a planet's open world is (World.h), through
//  buildExtraSite. MissionWorld::create asks for these when a layout is not
//  one of the mission sites.
// =============================================================================

#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/Site.h"

#include <optional>
#include <string_view>

namespace playground::game::erebus {

// The Cradle's deck heights (Station.cpp): A the concourse floor, B the
// gallery ring, C the upper ring and the cupola.
inline constexpr f32 kCradleDeckA = 0.0f, kCradleDeckB = 7.0f, kCradleDeckC = 14.0f;

void buildCradle(Site& site);

// A visit to the Cradle as a mission with nothing to finish, lit the way
// Station.cpp lights it (strip light, no sky, no fog).
[[nodiscard]] MissionDef cradleVisit();

// The sites this file knows that buildSite does not: "cradle", and a
// mission with mode = world (a planet's open world). Nothing otherwise.
[[nodiscard]] std::optional<Site> buildExtraSite(const MissionDef& mission);

}  // namespace playground::game::erebus
