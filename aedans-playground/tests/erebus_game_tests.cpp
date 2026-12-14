// Erebus Cradle's game layer on this engine, with no window and no GPU:
//   - records (save slots): the original's file format both ways, a slot
//     saved, loaded and deleted on disk, a damaged file read as far as it
//     goes;
//   - the campaign rules: what HOME pays, where a record stands after it,
//     experience held short of the campaign-gated rank, promotions paid;
//   - the flow (erebus/Campaign.h): where a record goes from the slot screen
//     and after a mission, the hub's route and gear, the counters that refuse;
//   - end to end without a window: a new record plays Mission 1 to the end,
//     is saved and loaded, arrives at the Kourou hideout, walks to THE PAD,
//     and the route offers what comes next.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/Campaign.h"
#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/game/erebus/Profile.h"

#include <algorithm>
#include <cmath>

#include <glm/geometric.hpp>

#include <cstdlib>
#include <filesystem>
#include <string>

using namespace playground;
using namespace playground::game::erebus;
namespace fs = std::filesystem;

namespace {

const ContentLibrary& library() {
  static const ContentLibrary loaded = [] {
    auto result = ContentLibrary::load(EREBUS_CONTENT_DIR);
    REQUIRE_MESSAGE(result.has_value(), "content not found at " EREBUS_CONTENT_DIR);
    return std::move(*result);
  }();
  return loaded;
}

// A fresh folder for one test's saves, removed afterwards.
struct TempFolder {
  fs::path path;
  explicit TempFolder(const char* name) : path(fs::temp_directory_path() / name) {
    fs::remove_all(path);
  }
  ~TempFolder() { fs::remove_all(path); }
};

}  // namespace

TEST_CASE("a new record owns the sidearm and nothing in the primary holster") {
  Profile p;
  p.ensureStarterGear();
  CHECK(p.ownsWeapon("sidearm"));
  CHECK(p.equippedSidearm == "sidearm");
  CHECK(p.equippedWeapon.empty());
  CHECK(p.equippedArmor == "patrol_vest");
  CHECK(p.chits == 100);
  CHECK(p.classId.empty());
  // Run twice: nothing doubles.
  p.ensureStarterGear();
  CHECK(p.ownedWeapons.size() == 1);

  // Picking up the doctrine's weapon is how it is owned, and it goes in hand.
  p.takeWeapon("maul_12");
  CHECK(p.ownsWeapon("maul_12"));
  CHECK(p.equippedWeapon == "maul_12");
  p.takeWeapon("sidearm");  // already owned: nothing changes
  CHECK(p.equippedWeapon == "maul_12");
}

TEST_CASE("a record's text is the original's, both ways") {
  Profile p;
  p.name = "NIGHTJAR";
  p.chits = 340;
  p.xp = 1250;
  p.rankPaid = 2;
  p.classId = "wraith";
  p.ensureStarterGear();
  p.takeWeapon("maul_12");
  p.completedMissions = {"tutorial_earth", "earth_range"};
  p.bounties = {{.id = "hale_window", .progress = 3}};
  p.bountiesDone = {"shaw_big_game"};
  p.upgrades = {"reload_1"};
  const std::string text = ProfileStore::format(p);
  CHECK(text.starts_with("name = NIGHTJAR\nchits = 340\nxp = 1250\nrank_paid = 2\nclass = wraith\n"));
  CHECK(text.find("owned_weapon maul_12\n") != std::string::npos);
  CHECK(text.find("completed earth_range\n") != std::string::npos);
  CHECK(text.find("bounty hale_window 3\n") != std::string::npos);

  const Profile back = ProfileStore::parse(text, "test");
  CHECK(back.name == p.name);
  CHECK(back.chits == p.chits);
  CHECK(back.xp == p.xp);
  CHECK(back.rankPaid == p.rankPaid);
  CHECK(back.classId == p.classId);
  CHECK(back.ownedWeapons == p.ownedWeapons);
  CHECK(back.equippedWeapon == "maul_12");
  CHECK(back.completedMissions == p.completedMissions);
  REQUIRE(back.bounties.size() == 1);
  CHECK(back.bounties[0].progress == 3);
  CHECK(back.bountiesDone == p.bountiesDone);
  CHECK(back.upgrades == p.upgrades);
  CHECK(ProfileStore::format(back) == text);
}

TEST_CASE("a damaged record loads as far as it can") {
  const Profile p = ProfileStore::parse(
      "# a comment\n"
      "name = SALVAGE  # trailing comment\n"
      "chits = lots\n"        // bad: the default stays
      "xp = 40\n"
      "owned_weapon\n"        // no id: skipped
      "completed tutorial_earth\n"
      "completed tutorial_earth\n"  // twice: once
      "bounty hale_window -4\n"     // negative progress: 0
      "net_id = 00ff\n"             // the original's old identity line: ignored
      "nonsense line\n",
      "damaged");
  CHECK(p.name == "SALVAGE");
  CHECK(p.chits == 100);
  CHECK(p.xp == 40);
  CHECK(p.completedMissions == std::vector<std::string>{"tutorial_earth"});
  REQUIRE(p.bounties.size() == 1);
  CHECK(p.bounties[0].progress == 0);
  CHECK(p.ownsWeapon("sidearm"));  // starter gear added after the file
}

TEST_CASE("three slots on disk: saved, loaded, deleted") {
  TempFolder folder("playground_erebus_saves");
  const ProfileStore store(folder.path / "saves");
  CHECK(store.slotPath(0).filename() == "save1.dat");
  CHECK(store.slotPath(2).filename() == "save3.dat");
  CHECK_FALSE(store.exists(0));
  // An empty slot is a fresh record, not an error.
  auto fresh = store.load(0);
  REQUIRE(fresh);
  CHECK(fresh->classId.empty());

  Profile p = *fresh;
  p.classId = "bulwark";
  p.recordMissionComplete("tutorial_earth", 40);
  REQUIRE(store.save(1, p));
  CHECK(store.exists(1));
  CHECK_FALSE(fs::exists(store.slotPath(1).string() + ".tmp"));  // renamed into place
  auto loaded = store.load(1);
  REQUIRE(loaded);
  CHECK(loaded->classId == "bulwark");
  CHECK(loaded->hasCompleted("tutorial_earth"));
  CHECK(loaded->chits == 140);

  REQUIRE(store.erase(1));
  CHECK_FALSE(store.exists(1));
  CHECK_FALSE(store.load(3).has_value());  // there is no fourth slot
  CHECK_FALSE(store.save(3, p).has_value());
}

TEST_CASE("the campaign: HOME first, then the rest of the Earth programme") {
  const ContentLibrary& content = library();
  Profile p;
  p.ensureStarterGear();
  CHECK(nextCampaignMission(p, content) == "tutorial_earth");
  CHECK_FALSE(earthProgrammeDone(p, content));

  const MissionDef* home = content.mission("tutorial_earth");
  REQUIRE(home != nullptr);
  CHECK(p.recordMissionComplete("tutorial_earth", home->rewardChits) == home->rewardChits);
  CHECK(p.recordMissionComplete("tutorial_earth", home->rewardChits) == 0);  // paid once
  CHECK(nextCampaignMission(p, content) == "earth_range");
  CHECK_FALSE(earthProgrammeDone(p, content));  // still on the ground: Kourou

  for (const std::string& id : content.campaignIds("earth")) p.recordMissionComplete(id, 0);
  CHECK(earthProgrammeDone(p, content));
  CHECK_FALSE(campaignComplete(p, content));
  // Anything done on the ark counts Earth as done (an older record).
  Profile old;
  old.completedMissions = {content.campaignIds("cradle").front()};
  CHECK(earthProgrammeDone(old, content));
}

TEST_CASE("experience stops short of the campaign's rank, and promotions pay once") {
  const ContentLibrary& content = library();
  Profile p;
  // STRIDER SECOND CLASS (4500 xp) is gated on the campaign: 4499 at most.
  CHECK(creditXp(p, content, 10'000) == 4499);
  CHECK(p.xp == 4499);
  CHECK(creditXp(p, content, 10) == 0);

  std::string promoted;
  const i32 chitsBefore = p.chits;
  const i32 rank = settleRank(p, content, &promoted);
  CHECK(content.ranks()[static_cast<usize>(rank)].xp <= 4499);
  CHECK_FALSE(promoted.empty());
  // Paid every rung from probationer up: 80 + 120 + 180 + 260.
  CHECK(p.chits == chitsBefore + 80 + 120 + 180 + 260);
  CHECK(p.ownsWeapon("ves_finch"));
  CHECK(p.ownsWeapon("ves_gnat"));
  // Settling again pays nothing more.
  CHECK(settleRank(p, content, &promoted) == rank);
  CHECK(promoted.empty());
  CHECK(p.chits == chitsBefore + 640);
}

// ---------------------------------------------------------------- the flow

TEST_CASE("the flow: a new record plays HOME; washed out, HOME again; done, the hideout") {
  Profile p;
  p.classId = "bulwark";
  p.ensureStarterGear();
  using Place = Destination::Place;
  CHECK(afterSlot(p, library()) == Destination{Place::Mission, "tutorial_earth"});
  CHECK(afterMission(p, library()) == Destination{Place::Mission, "tutorial_earth"});
  const MissionDef& home = *library().mission("tutorial_earth");
  const MissionResult r = settleMission(p, library(), home, true, 200, 12, std::vector<std::string>{"sidearm", "maul_12"});
  CHECK(r.completed);
  CHECK(r.chits == home.rewardChits);
  CHECK(r.xp == 200 + home.rewardXp);
  CHECK(r.weapons == std::vector<std::string>{"maul_12"});  // the sidearm was owned already
  CHECK(p.equippedWeapon == "maul_12");
  CHECK(afterSlot(p, library()) == Destination{Place::Station, "kourou"});
  CHECK(afterMission(p, library()) == Destination{Place::Station, "kourou"});
  // Played again: the experience again, the reward not.
  const MissionResult again = settleMission(p, library(), home, true, 0, 0, {});
  CHECK(again.chits == 0);
  CHECK(again.xp > 0);
}

TEST_CASE("the route at Kourou: the Earth programme in order, HOME done, the next one next, the rest locked") {
  Profile p;
  p.classId = "wraith";
  p.ensureStarterGear();
  p.recordMissionComplete("tutorial_earth", 40);
  const std::vector<RouteEntry> route = routeFor(p, library(), "kourou");
  const std::vector<std::string> earth = library().campaignIds("earth");
  REQUIRE(route.size() > earth.size());
  for (usize i = 0; i < earth.size(); ++i) CHECK(route[i].mission->id == earth[i]);
  // Then the side content, shut until the campaign is done.
  for (usize i = earth.size(); i < route.size(); ++i) {
    CHECK(route[i].side);
    CHECK(route[i].status == RouteEntry::Status::Locked);
    CHECK_FALSE(route[i].mission->id.starts_with("debug_"));
  }
  // A crew member's stock narrows it: Teal's contracts.
  const std::vector<std::string> teal{"kourou_salt_pan", "kourou_fence_rats"};
  const std::vector<RouteEntry> tealRoute = routeFor(p, library(), "kourou", teal);
  REQUIRE(tealRoute.size() == 2);
  CHECK(tealRoute[0].mission->id == "kourou_fence_rats");
  CHECK(route[0].mission->id == "tutorial_earth");
  CHECK(route[0].status == RouteEntry::Status::Done);
  CHECK(route[0].playable);
  CHECK(canLaunch(route[0]));  // HOME can be played again
  REQUIRE(route.size() > 2);
  CHECK(route[1].status == RouteEntry::Status::Next);
  CHECK(route[2].status == RouteEntry::Status::Locked);
  // Every campaign mission is built here now: the next one can be launched,
  // the locked ones cannot.
  CHECK(route[1].playable);
  CHECK(canLaunch(route[1]));
  CHECK_FALSE(canLaunch(route[2]));
}

TEST_CASE("the counters: Hale will not fly an unrated operative; Teal's board waits for the campaign") {
  Profile p;
  p.ensureStarterGear();
  const Refusal hale = counterRefusal(*library().crew("hale"), "kourou", p, library());
  CHECK(hale.refused());
  CHECK(hale.heading == "RATED OPERATIVES ONLY");
  CHECK(counterRefusal(*library().crew("teal"), "kourou", p, library()).heading == "AFTER THE CAMPAIGN");
  CHECK_FALSE(counterRefusal(*library().crew("ondo"), "kourou", p, library()).refused());
}

TEST_CASE("the quartermaster: owned first, then the stock; buying costs chits and owns it; equipping holsters it") {
  Profile p;
  p.ensureStarterGear();
  const CrewDef& ondo = *library().crew("ondo");
  std::vector<GearEntry> gear = gearFor(p, library(), ondo.stock);
  REQUIRE_FALSE(gear.empty());
  CHECK(gear.front().owned);  // the sidearm
  const auto forSale = std::find_if(gear.begin(), gear.end(), [](const GearEntry& e) { return !e.owned; });
  REQUIRE(forSale != gear.end());
  const WeaponDef& w = *forSale->weapon;
  p.chits = w.cost - 1;
  CHECK_FALSE(buyWeapon(p, library(), w.id).has_value());
  CHECK_FALSE(p.ownsWeapon(w.id));
  p.chits = w.cost + 5;
  REQUIRE(buyWeapon(p, library(), w.id).has_value());
  CHECK(p.chits == 5);
  CHECK(p.ownsWeapon(w.id));
  CHECK_FALSE(buyWeapon(p, library(), w.id).has_value());  // owned already
  REQUIRE(equipWeapon(p, library(), w.id).has_value());
  CHECK((p.equippedWeapon == w.id || p.equippedSidearm == w.id));
  CHECK_FALSE(equipWeapon(p, library(), "maul_12").has_value());  // not owned
}

TEST_CASE("end to end: a new record, Mission 1 to the end, saved, the hideout, THE PAD, the route") {
  TempFolder folder("playground_erebus_flow");
  ProfileStore store(folder.path);
  Profile p = *store.load(0);
  p.classId = "bulwark";
  p.ensureStarterGear();
  REQUIRE(store.save(0, p).has_value());
  REQUIRE(afterSlot(p, library()).where == "tutorial_earth");

  // Mission 1: through the house, every room's trigger, then the street
  // cleared (the shooting itself is erebus_combat_tests' bot).
  const MissionDef& home = *library().mission("tutorial_earth");
  const Loadout loadout = loadoutFor(p, library());
  auto world = MissionWorld::create(home, library(), nullptr, std::span(&loadout, 1));
  REQUIRE(world.has_value());
  MissionWorld& w = **world;
  w.start();
  constexpr f32 kDt = 1.0f / 120.0f;
  auto walkTo = [&](glm::vec2 target) {
    for (int i = 0; i < 2400; ++i) {
      if (w.cutscenePlaying()) w.skipCutscene();
      const glm::vec3 f = w.playerFeet();
      const glm::vec2 to = target - glm::vec2(f.x, f.z);
      if (glm::length(to) < 0.4f) return;
      w.step(kDt, PlayerCommand{.move = {.move = {0.0f, 1.0f}, .forwardHeld = true}, .yaw = std::atan2(to.y, to.x)});
    }
  };
  walkTo({0.0f, -24.0f});
  walkTo({0.0f, 33.0f});
  for (usize i = 0; i < w.hostiles().size(); ++i) w.hurtHostile(i, 1e6f);
  for (int i = 0; i < 240 && !w.complete(); ++i) w.step(kDt, PlayerCommand{});
  REQUIRE(w.complete());
  std::vector<std::string> found;
  for (const MissionWorld::Pickup& pk : w.pickups()) {
    if (pk.takenBy(0)) found.push_back(pk.weaponId);
  }
  const MissionResult r = settleMission(p, library(), home, true, w.operative(0).xp, w.operative(0).kills, found);
  CHECK(r.kills == 12);
  CHECK(r.chits == 40);
  REQUIRE(store.save(0, p).has_value());

  // Loaded again, the record is at the hideout.
  Profile loaded = *store.load(0);
  CHECK(loaded.hasCompleted("tutorial_earth"));
  CHECK(loaded.ownsWeapon("maul_12"));
  const Destination next = afterSlot(loaded, library());
  REQUIRE(next == Destination{Destination::Place::Station, "kourou"});

  // The hideout: the crew at their counters; walk to THE PAD by the door.
  auto station = MissionWorld::create(stationVisit(next.where), library());
  REQUIRE(station.has_value());
  MissionWorld& s = **station;
  CHECK(s.site().station);
  CHECK(s.site().terminals.size() == 1 + library().crewAt("kourou").size());
  CHECK(s.terminalInReach() == nullptr);  // the spawn is by the door, not at the kiosk
  for (int i = 0; i < 600 && s.terminalInReach() == nullptr; ++i) {
    const glm::vec3 f = s.playerFeet();
    const glm::vec2 to = glm::vec2(-9.5f, -27.0f) - glm::vec2(f.x, f.z);
    s.step(kDt, PlayerCommand{.move = {.move = {0.0f, 1.0f}, .forwardHeld = true}, .yaw = std::atan2(to.y, to.x)});
  }
  REQUIRE(s.terminalInReach() != nullptr);
  CHECK(s.terminalInReach()->id == "pad");
  CHECK_FALSE(s.complete());  // a station is never "complete"
  const std::vector<RouteEntry> route = routeFor(loaded, library(), "kourou");
  CHECK(route[0].status == RouteEntry::Status::Done);
  CHECK(route[1].status == RouteEntry::Status::Next);
}
