// =============================================================================
//  erebus/Campaign.cpp — the record's way through the game (erebus/Campaign.h).
// =============================================================================

#include "playground/game/erebus/Campaign.h"

#include "playground/core/Log.h"
#include "playground/game/erebus/Site.h"

#include <algorithm>

namespace playground::game::erebus {

using log::Category;

Destination afterSlot(const Profile& profile, const ContentLibrary& content) {
  // "Has finished nothing at all", not "has not finished HOME": a record
  // from before the tutorial existed is not sent back to school.
  if (profile.completedMissions.empty() && content.mission(kTutorialMission) != nullptr) {
    return {Destination::Place::Mission, std::string(kTutorialMission)};
  }
  return afterMission(profile, content);
}

Destination afterMission(const Profile& profile, const ContentLibrary& content) {
  // On the ground until the Earth programme is done; then the Cradle until
  // a ship is issued; then space.
  if (!earthProgrammeDone(profile, content)) {
    // Washed out of HOME before ever finishing it: HOME again.
    if (!profile.hasCompleted(kTutorialMission) && content.mission(kTutorialMission) != nullptr) {
      return {Destination::Place::Mission, std::string(kTutorialMission)};
    }
    return {Destination::Place::Station, "kourou"};
  }
  if (!profile.hasShip()) return {Destination::Place::Station, "cradle"};
  return {Destination::Place::Space, {}};
}

MissionResult settleMission(Profile& profile, const ContentLibrary& content, const MissionDef& mission,
                            bool completed, i32 xpEarned, i32 kills, std::span<const std::string> weaponsFound) {
  MissionResult result{.missionId = mission.id, .completed = completed, .kills = kills};
  for (const std::string& id : weaponsFound) {
    if (profile.ownsWeapon(id)) continue;
    profile.takeWeapon(id);
    result.weapons.push_back(id);
  }
  i32 xp = std::max(0, xpEarned);
  if (completed) {
    // The reward is paid once; the experience every time.
    result.chits = profile.recordMissionComplete(mission.id, mission.rewardChits);
    xp += mission.rewardXp;
  }
  result.xp = creditXp(profile, content, xp);
  settleRank(profile, content, &result.promotedTo);
  if (settleCampaign(profile, content, &result.shipIssued)) {
    settleRank(profile, content, result.promotedTo.empty() ? &result.promotedTo : nullptr);
    log::info(Category::Game, "the campaign is done: {} issued", result.shipIssued);
  }
  log::info(Category::Game, "mission \"{}\" {}: +{} chits, +{} xp, {} kill(s){}{}", mission.id,
            completed ? "complete" : "not complete", result.chits, result.xp, kills,
            result.promotedTo.empty() ? "" : ", promoted to ", result.promotedTo);
  return result;
}

Refusal counterRefusal(const CrewDef& crew, std::string_view station, const Profile& profile,
                       const ContentLibrary& content) {
  if (crew.shop == CrewShop::Route && station == "kourou" && !earthProgrammeDone(profile, content)) {
    return {"RATED OPERATIVES ONLY",
            "Finish the Strider programme here at the hideout and the lift opens. Until then it does not take "
            "candidates. Deploy from THE PAD by the doorway."};
  }
  if (crew.shop == CrewShop::Contracts && !campaignComplete(profile, content)) {
    return {"AFTER THE CAMPAIGN",
            station == "kourou"
                ? "The board is for rated operatives with time on their hands. Finish the programme and the "
                  "first attack first - deploy from THE PAD by the doorway."
                : "Off-world work is for after the first attack."};
  }
  // What this port has no screen for yet: said, rather than an empty menu.
  if (crew.shop == CrewShop::Upgrades || crew.shop == CrewShop::Appraisal || crew.shop == CrewShop::Shipyard) {
    return {"NOT PORTED YET", "This counter's screen is not in this port yet. THE PAD and the quartermaster are."};
  }
  return {};
}

std::vector<RouteEntry> routeFor(const Profile& profile, const ContentLibrary& content, std::string_view station,
                                 std::span<const std::string> stock) {
  auto stocked = [&](std::string_view id) { return std::find(stock.begin(), stock.end(), id) != stock.end(); };
  std::vector<RouteEntry> route;
  const std::string next = nextCampaignMission(profile, content);
  bool pastNext = false;
  for (const std::string& track : content.campaignTracks()) {
    if (stock.empty() && station == "kourou" && track != "earth") continue;
    if (!stock.empty() && !stocked("track:" + track)) {
      // Only the stocked missions of a track that is not stocked whole.
      bool any = false;
      for (const std::string& id : content.campaignIds(track)) any = any || stocked(id);
      if (!any) continue;
    }
    for (const std::string& id : content.campaignIds(track)) {
      const MissionDef* m = content.mission(id);
      if (m == nullptr) continue;
      if (!stock.empty() && !stocked("track:" + track) && !stocked(id)) continue;
      RouteEntry e{.mission = m, .playable = siteAvailable(*m)};
      if (profile.hasCompleted(id)) {
        e.status = RouteEntry::Status::Done;
      } else if (!pastNext && id == next) {
        e.status = RouteEntry::Status::Next;
        pastNext = true;
      } else {
        e.status = RouteEntry::Status::Locked;
      }
      route.push_back(e);
    }
  }
  // The side content: everything off the campaign, by id (no debug rooms),
  // shut until the campaign is done; done ones can be played again.
  const bool open = campaignComplete(profile, content);
  std::vector<const MissionDef*> side;
  for (const MissionDef& m : content.missions()) {
    if (m.campaignIndex > 0 || m.id.starts_with("debug_")) continue;
    if (!stock.empty() && !stocked(m.id)) continue;
    side.push_back(&m);
  }
  std::sort(side.begin(), side.end(), [](const MissionDef* a, const MissionDef* b) { return a->id < b->id; });
  for (const MissionDef* m : side) {
    RouteEntry e{.mission = m, .playable = siteAvailable(*m), .side = true};
    e.status = !open ? RouteEntry::Status::Locked : profile.hasCompleted(m->id) ? RouteEntry::Status::Done
                                                                                 : RouteEntry::Status::Next;
    route.push_back(e);
  }
  return route;
}

bool canLaunch(const RouteEntry& entry) noexcept {
  return entry.playable && entry.status != RouteEntry::Status::Locked;
}

std::vector<GearEntry> gearFor(const Profile& profile, const ContentLibrary& content,
                               std::span<const std::string> stock) {
  std::vector<GearEntry> gear;
  auto add = [&](const WeaponDef& w) {
    gear.push_back({.weapon = &w,
                    .owned = profile.ownsWeapon(w.id),
                    .equipped = profile.equippedWeapon == w.id || profile.equippedSidearm == w.id,
                    .affordable = profile.chits >= w.cost});
  };
  // What you own first, then what is for sale.
  for (const std::string& id : profile.ownedWeapons) {
    if (const WeaponDef* w = content.weapon(id)) add(*w);
  }
  if (stock.empty()) {
    for (const WeaponDef& w : content.weapons()) {
      if (!profile.ownsWeapon(w.id) && w.source == "shop" && w.classRequired.empty()) add(w);
    }
  } else {
    for (const std::string& id : stock) {
      const WeaponDef* w = content.weapon(id);
      if (w != nullptr && !profile.ownsWeapon(w->id)) add(*w);
    }
  }
  return gear;
}

Status buyWeapon(Profile& profile, const ContentLibrary& content, std::string_view weaponId) {
  const WeaponDef* w = content.weapon(weaponId);
  if (w == nullptr) return fail(Errc::InvalidArgument, "no weapon \"{}\"", weaponId);
  if (profile.ownsWeapon(weaponId)) return fail(Errc::InvalidState, "\"{}\" is owned already", weaponId);
  if (profile.chits < w->cost) {
    return fail(Errc::InvalidState, "\"{}\" costs {} chits; the record has {}", weaponId, w->cost, profile.chits);
  }
  profile.chits -= w->cost;
  profile.ownedWeapons.emplace_back(weaponId);
  return {};
}

Status equipWeapon(Profile& profile, const ContentLibrary& content, std::string_view weaponId) {
  const WeaponDef* w = content.weapon(weaponId);
  if (w == nullptr) return fail(Errc::InvalidArgument, "no weapon \"{}\"", weaponId);
  if (!profile.ownsWeapon(weaponId)) return fail(Errc::InvalidState, "\"{}\" is not owned", weaponId);
  if (w->shape == "pistol") profile.equippedSidearm = std::string(weaponId);
  else profile.equippedWeapon = std::string(weaponId);
  return {};
}

}  // namespace playground::game::erebus
