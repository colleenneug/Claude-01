// Erebus Cradle's game layer on this engine, with no window and no GPU:
//   - records (save slots): the original's file format both ways, a slot
//     saved, loaded and deleted on disk, a damaged file read as far as it
//     goes;
//   - the campaign rules: what HOME pays, where a record stands after it,
//     experience held short of the campaign-gated rank, promotions paid.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/Profile.h"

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
