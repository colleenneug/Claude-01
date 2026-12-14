// The crew's posts on this engine (game/erebus/Posts.h against
// ../cpp/src/Bounty.cpp): bounties taken, counted across missions and paid;
// upgrades bought in order and applied to a loadout; the Rook's appraisal
// and black market; the shipyard.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/Campaign.h"
#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/game/erebus/Posts.h"
#include "playground/game/erebus/Profile.h"

using namespace playground;
using namespace playground::game::erebus;

namespace {

const ContentLibrary& library() {
  static const ContentLibrary loaded = [] {
    auto result = ContentLibrary::load(EREBUS_CONTENT_DIR);
    REQUIRE_MESSAGE(result.has_value(), "content not found at " EREBUS_CONTENT_DIR);
    return std::move(*result);
  }();
  return loaded;
}

Profile fresh() {
  Profile p;
  p.classId = "wraith";
  p.ensureStarterGear();
  return p;
}

}  // namespace

TEST_CASE("the content has the boards, the drills and the shaders, all cross-referenced") {
  const ContentLibrary& c = library();
  CHECK(c.bounties().size() >= 20);
  CHECK(c.upgrades().size() >= 5);
  CHECK(c.cosmetics().size() >= 3);
  CHECK(c.warnings().empty());
  for (const BountyDef& b : c.bounties()) {
    CAPTURE(b.id);
    CHECK(c.crew(b.giver) != nullptr);
    if (b.goal == BountyGoal::KillsOf) CHECK(c.enemy(b.target) != nullptr);
  }
  for (const UpgradeDef& u : c.upgrades()) {
    CAPTURE(u.id);
    CHECK(c.crew(u.giver) != nullptr);
    if (!u.prerequisite.empty()) CHECK(c.upgrade(u.prerequisite) != nullptr);
  }
  CHECK_FALSE(c.bountyIds("teal").empty());
  CHECK_FALSE(c.upgradeIds("bright").empty());
  const std::vector<std::string> ships = c.shipIds();
  REQUIRE(ships.size() >= 2);
  CHECK(c.ship(ships.front())->cost <= c.ship(ships.back())->cost);
}

TEST_CASE("a bounty: taken, counted from what missions did, ready once, paid once") {
  const ContentLibrary& c = library();
  Profile p = fresh();
  p.xp = 1'000'000;  // every rank
  const BountyDef* kills = nullptr;
  for (const BountyDef& b : c.bounties()) {
    if (b.goal == BountyGoal::Kills && !b.repeatable) kills = &b;
  }
  REQUIRE(kills != nullptr);
  CHECK(bountyStatus(p, c, kills->id) == BountyStatus::Available);
  std::string note;
  CHECK(takeBounty(p, c, kills->id, &note));
  CHECK(note.find("TAKEN") != std::string::npos);
  CHECK_FALSE(takeBounty(p, c, kills->id, &note));
  CHECK(note == "ALREADY ON YOUR RECORD");
  CHECK_FALSE(turnInBounty(p, c, kills->id, &note));
  CHECK(note == "NOT DONE YET");

  MissionTally t;
  t.missionId = "earth_range";
  t.kills = kills->count - 1;
  CHECK(applyTally(p, c, t).empty());
  CHECK(bountyStatus(p, c, kills->id) == BountyStatus::Active);
  t.kills = 5;
  const std::vector<std::string> ready = applyTally(p, c, t);
  REQUIRE(ready.size() == 1);
  CHECK(ready.front() == kills->id);
  CHECK(applyTally(p, c, t).empty());  // not announced twice
  CHECK(bountyStatus(p, c, kills->id) == BountyStatus::Ready);
  CHECK(giverHasReady(p, c, kills->giver));

  const i32 chits = p.chits;
  CHECK(turnInBounty(p, c, kills->id, &note));
  CHECK(note.starts_with("PAID: "));
  CHECK(p.chits == chits + kills->rewardChits);
  CHECK(bountyStatus(p, c, kills->id) == BountyStatus::Done);
  CHECK_FALSE(takeBounty(p, c, kills->id, &note));
}

TEST_CASE("what a tally counts: kinds of kill, weapons, headshots, clears and flawless clears") {
  MissionTally t;
  t.missionId = "earth_range";
  t.cleared = true;
  t.kills = 9;
  t.headshots = 4;
  t.abilityUses = 2;
  t.killsOf["thrall"] = 3;
  t.killsWith["shotgun"] = 5;
  BountyDef b;
  b.goal = BountyGoal::KillsOf;
  b.target = "thrall";
  CHECK(tallyCounts(b, t) == 3);
  b.goal = BountyGoal::WeaponKills;
  b.target = "shotgun";
  CHECK(tallyCounts(b, t) == 5);
  b.goal = BountyGoal::Headshots;
  CHECK(tallyCounts(b, t) == 4);
  b.goal = BountyGoal::Ability;
  CHECK(tallyCounts(b, t) == 2);
  b.goal = BountyGoal::Clear;
  b.target = "earth_range";
  CHECK(tallyCounts(b, t) == 1);
  b.target = "somewhere_else";
  CHECK(tallyCounts(b, t) == 0);
  b.goal = BountyGoal::Flawless;
  b.target.clear();
  CHECK(tallyCounts(b, t) == 1);
  t.downs = 1;
  CHECK(tallyCounts(b, t) == 0);
}

TEST_CASE("upgrades: in order, for chits, and a loadout carries them") {
  const ContentLibrary& c = library();
  Profile p = fresh();
  p.xp = 1'000'000;
  p.chits = 100'000;
  std::string note;
  CHECK(upgradeStatus(p, c, "bright_reload_2") == UpgradeStatus::NeedsPrior);
  CHECK_FALSE(buyUpgrade(p, c, "bright_reload_2", &note));
  CHECK(note.starts_with("FINISH "));
  CHECK(buyUpgrade(p, c, "bright_reload_1", &note));
  CHECK(buyUpgrade(p, c, "bright_reload_2", &note));
  CHECK(upgradeStatus(p, c, "bright_reload_1") == UpgradeStatus::Owned);
  CHECK(buyUpgrade(p, c, "marcheva_harness_1", &note));
  CHECK(note.find("HARNESS CHARGE") != std::string::npos);

  const UpgradeTotals t = upgradeTotals(p, c);
  CHECK(t.reloadMul < 1.0f);
  CHECK(t.harnessAdd == 1);
  const Loadout plain = loadoutFor(fresh(), c);
  const Loadout drilled = loadoutFor(p, c);
  CHECK(drilled.harness == plain.harness + 1);
  CHECK(drilled.reloadMul == doctest::Approx(t.reloadMul));

  // ...and a gun picked up in a mission reloads that much faster.
  auto world = MissionWorld::create(*c.mission("tutorial_earth"), c, nullptr, std::span<const Loadout>(&drilled, 1));
  REQUIRE(world.has_value());
  const WeaponDef* sidearm = c.weapon(drilled.sidearm);
  REQUIRE(sidearm != nullptr);
  bool checked = false;
  for (const Weapon& gun : (*world)->operative(0).guns) {
    if (gun.def != sidearm) continue;
    CHECK(gun.reloadTime == doctest::Approx(sidearm->reloadTime * t.reloadMul));
    checked = true;
  }
  if (!c.mission("tutorial_earth")->startUnarmed) CHECK(checked);

  Profile poor = fresh();
  poor.chits = 0;
  CHECK(upgradeStatus(poor, c, "bright_reload_1") == UpgradeStatus::TooPoor);
}

TEST_CASE("the Rook: half price for what you paid for and are not holding; the black market") {
  const ContentLibrary& c = library();
  Profile p = fresh();
  const WeaponDef* bought = nullptr;
  for (const WeaponDef& w : c.weapons()) {
    if (w.cost > 0 && w.source == "shop" && w.classRequired.empty() && w.rankRequired.empty()) bought = &w;
  }
  REQUIRE(bought != nullptr);
  p.ownedWeapons.push_back(bought->id);
  std::vector<Appraisal> list = appraisable(p, c);
  auto it = std::find_if(list.begin(), list.end(), [&](const Appraisal& a) { return a.id == bought->id; });
  REQUIRE(it != list.end());
  CHECK(it->value == bought->cost / 2);
  // Not what you hold.
  p.equippedWeapon = bought->id;
  list = appraisable(p, c);
  CHECK(std::none_of(list.begin(), list.end(), [&](const Appraisal& a) { return a.id == bought->id; }));
  std::string note;
  CHECK_FALSE(sellToAppraiser(p, c, *it, &note));
  CHECK(note == "NOT SOMETHING I WILL TAKE");
  p.equippedWeapon.clear();
  const i32 chits = p.chits;
  CHECK(sellToAppraiser(p, c, *it, &note));
  CHECK(p.chits == chits + bought->cost / 2);
  CHECK_FALSE(p.ownsWeapon(bought->id));

  const std::vector<std::string> market = blackMarket(c);
  for (usize i = 1; i < market.size(); ++i) CHECK(c.weapon(market[i - 1])->cost <= c.weapon(market[i])->cost);
}

TEST_CASE("the shipyard: nothing before the campaign, then rank and chits; owned ships are flown") {
  const ContentLibrary& c = library();
  Profile p = fresh();
  const std::vector<std::string> ships = c.shipIds();
  std::string note;
  CHECK(shipStatus(p, c, ships.back()) == ShipStatus::NotRated);
  CHECK_FALSE(buyOrFlyShip(p, c, ships.back(), &note));
  CHECK(note.starts_with("FINISH THE CAMPAIGN"));
  for (const std::string& id : c.campaignIds()) p.recordMissionComplete(id, 0);
  REQUIRE(campaignComplete(p, c));
  p.xp = 1'000'000;
  p.chits = 1'000'000;
  p.ownedShips = {ships.front()};
  p.equippedShip = ships.front();
  CHECK(shipStatus(p, c, ships.front()) == ShipStatus::Flying);
  CHECK(buyOrFlyShip(p, c, ships.back(), &note));
  CHECK(p.equippedShip == ships.back());
  CHECK(buyOrFlyShip(p, c, ships.front(), &note));  // fly the old one again, for nothing
  CHECK(note.find("FUELLED") != std::string::npos);
  CHECK(p.equippedShip == ships.front());
}

TEST_CASE("a mission counts kills by kind and weapon for the bounties") {
  const ContentLibrary& c = library();
  auto world = MissionWorld::create(*c.mission("tutorial_earth"), c);
  REQUIRE(world.has_value());
  MissionWorld& w = **world;
  REQUIRE_FALSE(w.hostiles().empty());
  const std::string kind = w.hostiles()[0].type->id;
  w.hurtHostile(0, 1e6f);
  CHECK(w.operative(0).kills == 1);
  CHECK(w.operative(0).killsOf.at(kind) == 1);
}

// ------------------------------------------------------------- the sounds

#include "playground/game/erebus/Sounds.h"

#include <cmath>

TEST_CASE("every sound is made, none clips, and every loop joins without a click") {
  for (usize i = 0; i < static_cast<usize>(Sfx::Count); ++i) {
    const auto s = static_cast<Sfx>(i);
    CAPTURE(sfxName(s));
    const std::vector<f32>& pcm = sound(s);
    REQUIRE(pcm.size() > 100);
    f32 peak = 0.0f;
    for (const f32 v : pcm) peak = std::max(peak, std::fabs(v));
    CHECK(peak > 0.05f);
    CHECK(peak <= 1.0f);
  }
  for (usize i = 0; i < static_cast<usize>(Loop::Count); ++i) {
    const std::vector<f32>& pcm = loopSound(static_cast<Loop>(i));
    REQUIRE(pcm.size() > 1000);
    CHECK(std::fabs(pcm.back() - pcm.front()) < 0.08f);
  }
  CHECK(fireSound("shotgun") == Sfx::FireShotgun);
  CHECK(fireSound("sniper") == Sfx::FireSniper);
  CHECK(fireSound("anything else") == Sfx::FireRifle);
  CHECK(std::string(sfxName(Sfx::Warp)) == "warp");
}
