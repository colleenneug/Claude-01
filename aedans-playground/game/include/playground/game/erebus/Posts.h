#pragma once
// =============================================================================
//  playground/game/erebus/Posts.h — everything at a crew member's post that
//  is not a conversation (../cpp/src/Bounty.h): their bounties, their
//  upgrades, the Rook's appraisal and black market, the shipwright's yard.
//  Rules over a Profile and the content, no window: the mission exit needs
//  the same rules with no screen up, and the tests walk them.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/Profile.h"

#include <map>
#include <string>
#include <string_view>
#include <vector>

namespace playground::game::erebus {

// What one mission did, as far as a bounty cares; banked once, with the xp.
struct MissionTally {
  std::string missionId;
  bool cleared = false;
  i32 downs = 0;
  i32 kills = 0;
  i32 headshots = 0;
  i32 abilityUses = 0;
  std::map<std::string, i32> killsOf;    // by enemy id
  std::map<std::string, i32> killsWith;  // by weapon shape (pistol, shotgun...)
};

// ---------------------------------------------------------------- bounties
enum class BountyStatus : u8 { Ready, Active, Available, RankLocked, Done };
[[nodiscard]] BountyStatus bountyStatus(const Profile& p, const ContentLibrary& c, std::string_view id);
[[nodiscard]] i32 tallyCounts(const BountyDef& b, const MissionTally& t);
// Adds a mission's work to every bounty taken; returns those that came good
// on this mission (not ones already waiting to be paid).
std::vector<std::string> applyTally(Profile& p, const ContentLibrary& c, const MissionTally& t);
[[nodiscard]] std::string bountyGoalLabel(const BountyDef& b, const ContentLibrary& c);
bool takeBounty(Profile& p, const ContentLibrary& c, std::string_view id, std::string* note = nullptr);
bool turnInBounty(Profile& p, const ContentLibrary& c, std::string_view id, std::string* note = nullptr);
[[nodiscard]] bool giverHasReady(const Profile& p, const ContentLibrary& c, std::string_view giver);
[[nodiscard]] bool giverHasNew(const Profile& p, const ContentLibrary& c, std::string_view giver);
[[nodiscard]] i32 bountyProgress(const Profile& p, std::string_view id);

// ---------------------------------------------------------------- upgrades
struct UpgradeTotals {
  f32 reloadMul = 1.0f, reserveMul = 1.0f, spreadMul = 1.0f;
  f32 hpAdd = 0.0f;
  i32 harnessAdd = 0;
  f32 xpMul = 1.0f, abilityMul = 1.0f;
};
[[nodiscard]] UpgradeTotals upgradeTotals(const Profile& p, const ContentLibrary& c);
enum class UpgradeStatus : u8 { Owned, Affordable, TooPoor, RankLocked, NeedsPrior };
[[nodiscard]] UpgradeStatus upgradeStatus(const Profile& p, const ContentLibrary& c, std::string_view id);
bool buyUpgrade(Profile& p, const ContentLibrary& c, std::string_view id, std::string* note = nullptr);
[[nodiscard]] std::string upgradeEffectLabel(const UpgradeDef& u);

// ---------------------------------------------------------------- the Rook
// Anything owned, paid for, and not worn or held, is worth half its price.
struct Appraisal {
  enum class Kind : u8 { Weapon, Armour, Shader } kind = Kind::Weapon;
  std::string id, name;
  i32 value = 0;
};
[[nodiscard]] std::vector<Appraisal> appraisable(const Profile& p, const ContentLibrary& c);
bool sellToAppraiser(Profile& p, const ContentLibrary& c, const Appraisal& a, std::string* note = nullptr);
// The black market (source = rook), cheapest first.
[[nodiscard]] std::vector<std::string> blackMarket(const ContentLibrary& c);
// Buys a weapon outright: doctrine, rank, then chits.
bool buyWeaponOutright(Profile& p, const ContentLibrary& c, std::string_view id, std::string* note = nullptr);

// ---------------------------------------------------------------- the yard
// Nothing sold before the campaign is done: the first hull is issued.
enum class ShipStatus : u8 { Flying, Owned, Affordable, TooPoor, RankLocked, NotRated };
[[nodiscard]] ShipStatus shipStatus(const Profile& p, const ContentLibrary& c, std::string_view id);
bool buyOrFlyShip(Profile& p, const ContentLibrary& c, std::string_view id, std::string* note = nullptr);

// "SOLD BY ONDO", "DROPPED IN THE FIELD", "BOUNTY: ..." — how a weapon comes.
[[nodiscard]] std::string weaponSourceLabel(const WeaponDef& w, const ContentLibrary& c);

}  // namespace playground::game::erebus
