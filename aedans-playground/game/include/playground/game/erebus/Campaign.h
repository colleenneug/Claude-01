#pragma once
// =============================================================================
//  playground/game/erebus/Campaign.h — where a record goes, and what the
//  hub offers it (../cpp/src/main.cpp's enterAfterSlot, the mission exit,
//  counterRefusal; Hub.cpp's route and gear lists). No window, so the
//  tests can walk a record through the game.
//
//  THE FLOW: slot select -> (a new record: pick a doctrine) -> ...
//    - a record that has finished nothing plays Mission 1, HOME;
//    - one part-way through the Earth programme is at the Kourou hideout;
//    - one off Earth with no ship is at the Cradle;
//    - one with a ship is in space.
//  After a mission the same rule decides, with what the mission earned
//  banked first: the reward (the first time only), the experience, any
//  promotion, the weapons picked up.
//
//  THE HUB is what a station's terminals open: THE PAD and the flight line
//  (the route: the campaign's missions in order), the quartermaster (gear:
//  what you own, what you can buy).
// =============================================================================

#include "playground/core/Result.h"
#include "playground/core/Types.h"
#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/Profile.h"

#include <span>
#include <string>
#include <string_view>
#include <vector>

namespace playground::game::erebus {

inline constexpr std::string_view kTutorialMission = "tutorial_earth";

struct Destination {
  enum class Place : u8 { Mission, Station, Space };
  Place place = Place::Station;
  std::string where;  // the mission id, or the station's layout ("kourou", "cradle")
  friend bool operator==(const Destination&, const Destination&) = default;
};

// enterAfterSlot: where a record picked on the slot screen starts.
[[nodiscard]] Destination afterSlot(const Profile& profile, const ContentLibrary& content);
// The mission exit: where a record goes when a mission ends, either way.
[[nodiscard]] Destination afterMission(const Profile& profile, const ContentLibrary& content);

// What a mission paid, for the debrief.
struct MissionResult {
  std::string missionId;
  bool completed = false;
  i32 chits = 0;     // the reward: the first completion only
  i32 xp = 0;        // credited (held short of a campaign-gated rank)
  i32 kills = 0;
  std::string promotedTo;            // the new rank's name, if there was a promotion
  std::string shipIssued;            // the campaign's end: the first hull, by name
  std::vector<std::string> weapons;  // picked up for the first time
};
// Banks a mission into the record: kills' experience and, if completed,
// the mission's reward and its own experience; weapons found are owned (and
// the first becomes the primary); then the rank ladder is settled.
MissionResult settleMission(Profile& profile, const ContentLibrary& content, const MissionDef& mission,
                            bool completed, i32 xpEarned, i32 kills, std::span<const std::string> weaponsFound);

// Why a counter will not serve this record yet (counterRefusal), or empty.
struct Refusal {
  std::string heading, why;
  [[nodiscard]] bool refused() const noexcept { return !heading.empty(); }
};
[[nodiscard]] Refusal counterRefusal(const CrewDef& crew, std::string_view station, const Profile& profile,
                                     const ContentLibrary& content);

// The route: the campaign's missions in order.
struct RouteEntry {
  enum class Status : u8 { Done, Next, Locked };
  const MissionDef* mission = nullptr;
  Status status = Status::Locked;
  bool playable = false;  // its site is ported (a mission you can launch here)
  bool side = false;      // not on the campaign: a contract, an open world, the Pit, the Tuning
};
// At Kourou: the Earth programme; elsewhere: every track. Then the side
// content (Hub.cpp: everything off the campaign, by id), shut until the
// campaign is done. `stock` (a crew member's): only what is on it
// ("track:earth" stands for a whole track).
[[nodiscard]] std::vector<RouteEntry> routeFor(const Profile& profile, const ContentLibrary& content,
                                               std::string_view station, std::span<const std::string> stock = {});
// Whether this entry can be launched: done or next, and ported.
[[nodiscard]] bool canLaunch(const RouteEntry& entry) noexcept;

// The quartermaster's bench.
struct GearEntry {
  const WeaponDef* weapon = nullptr;
  bool owned = false, equipped = false;
  bool affordable = false;
};
// `stock` empty: every weapon sold in a shop (source = shop or issue).
[[nodiscard]] std::vector<GearEntry> gearFor(const Profile& profile, const ContentLibrary& content,
                                             std::span<const std::string> stock);
// Pays for a weapon and owns it. Fails if it is unknown, owned already, or
// the record cannot afford it.
[[nodiscard]] Status buyWeapon(Profile& profile, const ContentLibrary& content, std::string_view weaponId);
// Puts an owned weapon in its holster (a pistol is the sidearm).
[[nodiscard]] Status equipWeapon(Profile& profile, const ContentLibrary& content, std::string_view weaponId);

}  // namespace playground::game::erebus
