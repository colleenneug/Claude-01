// =============================================================================
//  Posts.cpp — bounties, upgrades, appraisal, the shipyard (Posts.h), every
//  rule and every line of text as ../cpp/src/Bounty.cpp has it.
// =============================================================================

#include "playground/game/erebus/Posts.h"

#include <algorithm>
#include <cctype>
#include <cmath>
#include <format>

namespace playground::game::erebus {
namespace {

std::string upper(std::string_view in) {
  std::string s(in);
  for (char& ch : s) ch = static_cast<char>(std::toupper(static_cast<unsigned char>(ch)));
  return s;
}

std::string shapeLabel(const std::string& shape) {
  if (shape == "pistol") return "SIDEARM";
  if (shape == "smg") return "SMG";
  return upper(shape);
}

void addUnique(std::vector<std::string>& v, std::string_view id) {
  if (!Profile::contains(v, id)) v.emplace_back(id);
}

i32 percent(f32 f) { return static_cast<i32>(std::lround(f * 100.0f)); }

const Profile::ActiveBounty* activeBounty(const Profile& p, std::string_view id) {
  for (const Profile::ActiveBounty& a : p.bounties) {
    if (a.id == id) return &a;
  }
  return nullptr;
}

std::string rankLock(const ContentLibrary& c, const std::string& rankId) {
  const RankDef* r = c.rank(rankId);
  return "NOT AT YOUR RANK - " + (r != nullptr ? r->name : std::string("LOCKED"));
}

void say(std::string* note, std::string text) {
  if (note != nullptr) *note = std::move(text);
}

}  // namespace

// ---------------------------------------------------------------- bounties

BountyStatus bountyStatus(const Profile& p, const ContentLibrary& c, std::string_view id) {
  const BountyDef* b = c.bounty(id);
  if (b == nullptr) return BountyStatus::Done;
  if (const Profile::ActiveBounty* a = activeBounty(p, id)) {
    return a->progress >= b->count ? BountyStatus::Ready : BountyStatus::Active;
  }
  if (!b->repeatable && Profile::contains(p.bountiesDone, id)) return BountyStatus::Done;
  if (!c.rankReached(b->rankRequired, p.xp)) return BountyStatus::RankLocked;
  return BountyStatus::Available;
}

i32 bountyProgress(const Profile& p, std::string_view id) {
  const Profile::ActiveBounty* a = activeBounty(p, id);
  return a != nullptr ? a->progress : 0;
}

i32 tallyCounts(const BountyDef& b, const MissionTally& t) {
  auto lookup = [](const std::map<std::string, i32>& m, const std::string& k) {
    const auto it = m.find(k);
    return it == m.end() ? 0 : it->second;
  };
  const bool thisMission = b.target.empty() || b.target == t.missionId;
  switch (b.goal) {
    case BountyGoal::Kills: return t.kills;
    case BountyGoal::KillsOf: return lookup(t.killsOf, b.target);
    case BountyGoal::Headshots: return t.headshots;
    case BountyGoal::WeaponKills: return lookup(t.killsWith, b.target);
    case BountyGoal::Ability: return t.abilityUses;
    case BountyGoal::Clear: return (t.cleared && thisMission) ? 1 : 0;
    case BountyGoal::Flawless: return (t.cleared && thisMission && t.downs == 0) ? 1 : 0;
  }
  return 0;
}

std::vector<std::string> applyTally(Profile& p, const ContentLibrary& c, const MissionTally& t) {
  std::vector<std::string> ready;
  for (Profile::ActiveBounty& a : p.bounties) {
    const BountyDef* b = c.bounty(a.id);
    if (b == nullptr || a.progress >= b->count) continue;  // already waiting to be paid
    const i32 add = tallyCounts(*b, t);
    if (add <= 0) continue;
    a.progress = std::min(b->count, a.progress + add);
    if (a.progress >= b->count) ready.push_back(a.id);
  }
  return ready;
}

std::string bountyGoalLabel(const BountyDef& b, const ContentLibrary& c) {
  auto missionName = [&](const std::string& id) {
    const MissionDef* m = c.mission(id);
    return m != nullptr ? upper(m->name) : upper(id);
  };
  switch (b.goal) {
    case BountyGoal::Kills: return "KILLS, ANY HOSTILE";
    case BountyGoal::KillsOf: {
      const EnemyType* e = c.enemy(b.target);
      return (e != nullptr ? upper(e->name) : upper(b.target)) + " KILLS";
    }
    case BountyGoal::Headshots: return "HEADSHOT KILLS";
    case BountyGoal::WeaponKills: return "KILLS WITH A " + shapeLabel(b.target);
    case BountyGoal::Ability: return "FIELD ABILITY USES";
    case BountyGoal::Clear: return b.target.empty() ? "MISSIONS CLEARED" : "CLEAR " + missionName(b.target);
    case BountyGoal::Flawless:
      return b.target.empty() ? "CLEARS WITHOUT GOING DOWN" : "CLEAR " + missionName(b.target) + " WITHOUT GOING DOWN";
  }
  return {};
}

bool takeBounty(Profile& p, const ContentLibrary& c, std::string_view id, std::string* note) {
  const BountyDef* b = c.bounty(id);
  if (b == nullptr) return false;
  switch (bountyStatus(p, c, id)) {
    case BountyStatus::Available: break;
    case BountyStatus::Active:
    case BountyStatus::Ready: say(note, "ALREADY ON YOUR RECORD"); return false;
    case BountyStatus::RankLocked: say(note, rankLock(c, b->rankRequired)); return false;
    case BountyStatus::Done: say(note, "ALREADY PAID"); return false;
  }
  p.bounties.push_back({std::string(id), 0});
  say(note, upper(b->name) + " - TAKEN");
  return true;
}

bool turnInBounty(Profile& p, const ContentLibrary& c, std::string_view id, std::string* note) {
  const BountyDef* b = c.bounty(id);
  if (b == nullptr || bountyStatus(p, c, id) != BountyStatus::Ready) {
    say(note, "NOT DONE YET");
    return false;
  }
  std::erase_if(p.bounties, [&](const Profile::ActiveBounty& a) { return a.id == id; });
  addUnique(p.bountiesDone, id);
  p.chits += b->rewardChits;
  creditXp(p, c, b->rewardXp);
  std::string paid = std::format("+{} CHITS  +{} XP", b->rewardChits, b->rewardXp);
  // Gear paid as a reward is owned outright, rank gate or not.
  const std::string& item = b->rewardItem;
  if (const usize colon = item.find(':'); colon != std::string::npos) {
    const std::string kind = item.substr(0, colon), what = item.substr(colon + 1);
    if (kind == "weapon" && c.weapon(what) != nullptr) {
      addUnique(p.ownedWeapons, what);
      paid += "  +" + upper(c.weapon(what)->name);
    } else if (kind == "armor" && c.armor(what) != nullptr) {
      addUnique(p.ownedArmor, what);
      paid += "  +" + upper(c.armor(what)->name);
    } else if (kind == "cosmetic" && c.cosmetic(what) != nullptr) {
      addUnique(p.ownedCosmetics, what);
      paid += "  +" + upper(c.cosmetic(what)->name);
    }
  }
  say(note, "PAID: " + paid);
  return true;
}

bool giverHasReady(const Profile& p, const ContentLibrary& c, std::string_view giver) {
  for (const std::string& id : c.bountyIds(giver)) {
    if (bountyStatus(p, c, id) == BountyStatus::Ready) return true;
  }
  return false;
}

bool giverHasNew(const Profile& p, const ContentLibrary& c, std::string_view giver) {
  for (const std::string& id : c.bountyIds(giver)) {
    if (bountyStatus(p, c, id) == BountyStatus::Available && !Profile::contains(p.bountiesDone, id)) return true;
  }
  return false;
}

// ---------------------------------------------------------------- upgrades

UpgradeTotals upgradeTotals(const Profile& p, const ContentLibrary& c) {
  UpgradeTotals t;
  for (const std::string& id : p.upgrades) {
    const UpgradeDef* u = c.upgrade(id);
    if (u == nullptr) continue;  // an upgrade removed from content stops applying
    switch (u->stat) {
      // Reductions stack multiplicatively, so no number of drills reaches zero.
      case UpgradeStat::Reload: t.reloadMul *= std::max(0.1f, 1.0f - u->amount); break;
      case UpgradeStat::Spread: t.spreadMul *= std::max(0.1f, 1.0f - u->amount); break;
      case UpgradeStat::AbilityCooldown: t.abilityMul *= std::max(0.1f, 1.0f - u->amount); break;
      case UpgradeStat::Reserve: t.reserveMul += u->amount; break;
      case UpgradeStat::Xp: t.xpMul += u->amount; break;
      case UpgradeStat::Hp: t.hpAdd += u->amount; break;
      case UpgradeStat::Harness: t.harnessAdd += static_cast<i32>(std::lround(u->amount)); break;
    }
  }
  return t;
}

UpgradeStatus upgradeStatus(const Profile& p, const ContentLibrary& c, std::string_view id) {
  const UpgradeDef* u = c.upgrade(id);
  if (u == nullptr || Profile::contains(p.upgrades, id)) return UpgradeStatus::Owned;
  if (!u->prerequisite.empty() && !Profile::contains(p.upgrades, u->prerequisite)) return UpgradeStatus::NeedsPrior;
  if (!c.rankReached(u->rankRequired, p.xp)) return UpgradeStatus::RankLocked;
  if (p.chits < u->cost) return UpgradeStatus::TooPoor;
  return UpgradeStatus::Affordable;
}

bool buyUpgrade(Profile& p, const ContentLibrary& c, std::string_view id, std::string* note) {
  const UpgradeDef* u = c.upgrade(id);
  if (u == nullptr) return false;
  switch (upgradeStatus(p, c, id)) {
    case UpgradeStatus::Owned: say(note, "ALREADY ON YOUR RECORD"); return false;
    case UpgradeStatus::NeedsPrior: {
      const UpgradeDef* prior = c.upgrade(u->prerequisite);
      say(note, "FINISH " + (prior != nullptr ? upper(prior->name) : upper(u->prerequisite)) + " FIRST");
      return false;
    }
    case UpgradeStatus::RankLocked: say(note, rankLock(c, u->rankRequired)); return false;
    case UpgradeStatus::TooPoor: say(note, "NOT ENOUGH CHITS"); return false;
    case UpgradeStatus::Affordable: break;
  }
  p.chits -= u->cost;
  p.upgrades.emplace_back(id);
  say(note, upper(u->name) + " - " + upgradeEffectLabel(*u));
  return true;
}

std::string upgradeEffectLabel(const UpgradeDef& u) {
  const std::string pc = std::format("{}%", percent(u.amount));
  const i32 flat = static_cast<i32>(std::lround(u.amount));
  switch (u.stat) {
    case UpgradeStat::Reload: return pc + " FASTER RELOADS";
    case UpgradeStat::Reserve: return "+" + pc + " RESERVE AMMO";
    case UpgradeStat::Spread: return pc + " TIGHTER CONE";
    case UpgradeStat::Hp: return std::format("+{} MAX HEALTH", flat);
    case UpgradeStat::Harness: return std::format("+{}{}", flat, flat == 1 ? " HARNESS CHARGE" : " HARNESS CHARGES");
    case UpgradeStat::Xp: return "+" + pc + " EXPERIENCE";
    case UpgradeStat::AbilityCooldown: return pc + " SHORTER ABILITY COOLDOWN";
  }
  return {};
}

// ---------------------------------------------------------------- the Rook

std::vector<Appraisal> appraisable(const Profile& p, const ContentLibrary& c) {
  std::vector<Appraisal> out;
  auto worth = [](i32 cost) { return cost / 2; };
  std::vector<std::string> ids = p.ownedWeapons;
  std::sort(ids.begin(), ids.end());
  for (const std::string& id : ids) {
    const WeaponDef* d = c.weapon(id);
    if (d == nullptr || d->cost <= 0 || id == p.equippedWeapon || id == p.equippedSidearm) continue;
    out.push_back({Appraisal::Kind::Weapon, id, d->name, worth(d->cost)});
  }
  ids = p.ownedArmor;
  std::sort(ids.begin(), ids.end());
  for (const std::string& id : ids) {
    const ArmorDef* d = c.armor(id);
    if (d == nullptr || d->cost <= 0 || id == p.equippedArmor) continue;
    out.push_back({Appraisal::Kind::Armour, id, d->name, worth(d->cost)});
  }
  ids = p.ownedCosmetics;
  std::sort(ids.begin(), ids.end());
  for (const std::string& id : ids) {
    const CosmeticDef* d = c.cosmetic(id);
    if (d == nullptr || d->cost <= 0 || id == p.equippedCosmetic) continue;
    out.push_back({Appraisal::Kind::Shader, id, d->name, worth(d->cost)});
  }
  return out;
}

bool sellToAppraiser(Profile& p, const ContentLibrary& c, const Appraisal& a, std::string* note) {
  // Re-derived, not the caller's copy: selling the rifle you just equipped
  // would be a bug with a price on it.
  for (const Appraisal& now : appraisable(p, c)) {
    if (now.kind != a.kind || now.id != a.id) continue;
    std::vector<std::string>& owned = a.kind == Appraisal::Kind::Weapon   ? p.ownedWeapons
                                      : a.kind == Appraisal::Kind::Armour ? p.ownedArmor
                                                                          : p.ownedCosmetics;
    std::erase(owned, a.id);
    p.chits += now.value;
    say(note, std::format("{} - SOLD FOR {} CHITS", upper(now.name), now.value));
    return true;
  }
  say(note, "NOT SOMETHING I WILL TAKE");
  return false;
}

std::vector<std::string> blackMarket(const ContentLibrary& c) {
  std::vector<const WeaponDef*> all;
  for (const WeaponDef& w : c.weapons()) {
    if (w.source == "rook") all.push_back(&w);
  }
  std::sort(all.begin(), all.end(), [](const WeaponDef* a, const WeaponDef* b) {
    return a->cost != b->cost ? a->cost < b->cost : a->id < b->id;
  });
  std::vector<std::string> out;
  for (const WeaponDef* w : all) out.push_back(w->id);
  return out;
}

bool buyWeaponOutright(Profile& p, const ContentLibrary& c, std::string_view id, std::string* note) {
  const WeaponDef* w = c.weapon(id);
  if (w == nullptr) return false;
  if (p.ownsWeapon(id)) {
    say(note, "ALREADY IN YOUR KIT");
    return false;
  }
  if (!w->classRequired.empty() && w->classRequired != p.classId) {
    say(note, "ISSUED TO ANOTHER DOCTRINE");
    return false;
  }
  if (!c.rankReached(w->rankRequired, p.xp)) {
    say(note, rankLock(c, w->rankRequired));
    return false;
  }
  if (p.chits < w->cost) {
    say(note, "NOT ENOUGH CHITS");
    return false;
  }
  p.chits -= w->cost;
  p.ownedWeapons.emplace_back(id);
  say(note, upper(w->name) + " - BOUGHT");
  return true;
}

// ---------------------------------------------------------------- the yard

ShipStatus shipStatus(const Profile& p, const ContentLibrary& c, std::string_view id) {
  const ShipDef* d = c.ship(id);
  if (d == nullptr) return ShipStatus::NotRated;
  const bool owns = Profile::contains(p.ownedShips, id);
  if (p.equippedShip == id && owns) return ShipStatus::Flying;
  if (owns) return ShipStatus::Owned;
  if (!campaignComplete(p, c)) return ShipStatus::NotRated;
  if (!c.rankReached(d->rankRequired, p.xp)) return ShipStatus::RankLocked;
  if (p.chits < d->cost) return ShipStatus::TooPoor;
  return ShipStatus::Affordable;
}

bool buyOrFlyShip(Profile& p, const ContentLibrary& c, std::string_view id, std::string* note) {
  const ShipDef* d = c.ship(id);
  if (d == nullptr) return false;
  switch (shipStatus(p, c, id)) {
    case ShipStatus::Flying: say(note, "ALREADY YOUR SHIP"); return false;
    case ShipStatus::Owned:
      p.equippedShip = std::string(id);
      say(note, upper(d->name) + " - FUELLED AND ON THE PAD");
      return true;
    case ShipStatus::NotRated: say(note, "FINISH THE CAMPAIGN - THE FIRST HULL IS ISSUED, NOT SOLD"); return false;
    case ShipStatus::RankLocked: say(note, rankLock(c, d->rankRequired)); return false;
    case ShipStatus::TooPoor: say(note, "NOT ENOUGH CHITS"); return false;
    case ShipStatus::Affordable: break;
  }
  p.chits -= d->cost;
  p.ownedShips.emplace_back(id);
  p.equippedShip = std::string(id);
  say(note, upper(d->name) + " - BOUGHT, AND YOURS TO FLY");
  return true;
}

std::string weaponSourceLabel(const WeaponDef& w, const ContentLibrary& c) {
  if (w.source == "shop") {
    const CrewDef* who = w.soldBy.empty() ? nullptr : c.crew(w.soldBy);
    return who != nullptr ? "SOLD BY " + who->name : "ON SALE";
  }
  if (w.source == "drop") return "DROPPED IN THE FIELD";
  if (w.source == "rook") return "THE ROOK - BLACK MARKET";
  if (w.source == "issue") return "ISSUED";
  if (w.source == "mission") {
    for (const MissionDef& m : c.missions()) {
      if (m.rewardWeapon == w.id) return "FIRST CLEAR OF " + upper(m.name);
    }
    return "A MISSION REWARD";
  }
  if (w.source == "rank") {
    for (const RankDef& r : c.ranks()) {
      if (r.grantWeapon == w.id) return "PROMOTION TO " + r.name;
    }
    return "A PROMOTION";
  }
  if (w.source == "bounty") {
    for (const BountyDef& b : c.bounties()) {
      if (b.rewardItem == "weapon:" + w.id) {
        const CrewDef* who = c.crew(b.giver);
        return "BOUNTY: " + upper(b.name) + (who != nullptr ? " (" + who->name + ")" : "");
      }
    }
    return "A BOUNTY REWARD";
  }
  return {};
}

}  // namespace playground::game::erebus
