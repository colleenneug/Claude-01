#pragma once
// =============================================================================
//  playground/game/erebus/Profile.h — an Erebus Cradle record (a save
//  slot): who you are, what you own, what you have finished. Ported from
//  ../cpp/src/Profile.{h,cpp}, same rules and the same file format, so a
//  save1.dat written by either build loads in the other.
//
//  THE FILE: text, one fact a line, `#` comments.
//    name = Operative        chits = 100        xp = 0        rank_paid = 0
//    class = bulwark         equipped_weapon = maul_12   (and _sidearm,
//                            _armor, _cosmetic, _ship)
//    owned_weapon sidearm    owned_armor ...    owned_cosmetic ...
//    owned_ship ...          completed tutorial_earth
//    bounty <id> <progress>  bounty_done <id>   upgrade <id>
//  A value that cannot be read is skipped with a warning; the rest of the
//  record still loads. Older keys the original still reads (net_id,
//  gamer_tag, friend: the online identity, now in its account file) are
//  accepted and ignored.
//
//  Saving writes a new file next to the old one and renames it over it,
//  so a crash mid-save leaves the old record, never half of one.
// =============================================================================

#include "playground/core/Result.h"
#include "playground/core/Types.h"

#include <filesystem>
#include <string>
#include <string_view>
#include <vector>

namespace playground::game::erebus {

class ContentLibrary;

struct Profile {
  std::string name = "Operative";
  i32 chits = 100;
  i32 xp = 0;
  i32 rankPaid = 0;     // the highest rung already paid its stipend
  std::string classId;  // the doctrine; empty: the record is not created yet
  std::vector<std::string> ownedWeapons, ownedArmor, ownedCosmetics, ownedShips;
  std::string equippedWeapon;  // the primary ("" until Block D's armoury bench)
  std::string equippedSidearm;
  std::string equippedArmor;
  std::string equippedCosmetic;
  std::string equippedShip;
  std::string paint;  // the armour's colour (the CHARACTER tab); empty: one from the name, as the original
  std::vector<std::string> completedMissions;

  struct ActiveBounty {
    std::string id;
    i32 progress = 0;
  };
  std::vector<ActiveBounty> bounties;
  std::vector<std::string> bountiesDone;
  std::vector<std::string> upgrades;

  [[nodiscard]] static bool contains(const std::vector<std::string>& list, std::string_view id) noexcept;
  [[nodiscard]] bool ownsWeapon(std::string_view id) const noexcept { return contains(ownedWeapons, id); }
  [[nodiscard]] bool hasCompleted(std::string_view missionId) const noexcept {
    return contains(completedMissions, missionId);
  }
  [[nodiscard]] bool hasShip() const noexcept { return !ownedShips.empty(); }

  // What every record owns: the sidearm in its holster, the patrol vest,
  // the default look. Never takes anything away.
  void ensureStarterGear();
  // Marks a mission done and pays `reward` chits, the first time only.
  // Returns what was paid.
  i32 recordMissionComplete(std::string_view missionId, i32 reward);
  // A weapon picked up in a mission (Game::equipWeaponById): found is owned.
  // The first time, it is added and becomes the equipped primary.
  void takeWeapon(std::string_view weaponId);
};

// The campaign rules (Profile.cpp in the original).
// Every mission on `track` done, or something on a later track done (a
// record from before the track existed is not sent back to it).
[[nodiscard]] bool trackCleared(const Profile& p, const ContentLibrary& content, std::string_view track);
// Every track cleared.
[[nodiscard]] bool campaignComplete(const Profile& p, const ContentLibrary& content);
// Experience, held one point short of a campaign-gated rank until the
// campaign is done. Returns what was credited.
i32 creditXp(Profile& p, const ContentLibrary& content, i32 amount);
// Pays every rung between rankPaid and the rank `xp` reaches (stipend and
// granted weapon). Returns the rank index now held (-1 with no ladder);
// `promotedTo` gets the new rank's name if there was a promotion.
i32 settleRank(Profile& p, const ContentLibrary& content, std::string* promotedTo = nullptr);
// Whether the Earth programme is behind the record (it has left Kourou).
[[nodiscard]] bool earthProgrammeDone(const Profile& p, const ContentLibrary& content);
// The whole campaign done: the rank it opens, and the first ship issued
// (once). Returns whether a ship was issued now (its name in shipName).
bool settleCampaign(Profile& p, const ContentLibrary& content, std::string* shipName = nullptr);
// The first campaign mission not yet done, in route order ("" when all are).
[[nodiscard]] std::string nextCampaignMission(const Profile& p, const ContentLibrary& content);

// Profiles on disk. The three slots are save1.dat .. save3.dat in a folder.
class ProfileStore {
 public:
  static constexpr u32 kSlots = 3;
  explicit ProfileStore(std::filesystem::path folder) : folder_(std::move(folder)) {}

  [[nodiscard]] std::filesystem::path slotPath(u32 slot) const;  // slot 0..2
  [[nodiscard]] bool exists(u32 slot) const;
  // A missing slot is a fresh record (starter gear, no doctrine yet), not
  // an error; a file that cannot be read is.
  [[nodiscard]] Result<Profile> load(u32 slot) const;
  [[nodiscard]] Status save(u32 slot, const Profile& profile) const;
  [[nodiscard]] Status erase(u32 slot) const;

  // The text form, for tests and for the parity check with the original.
  [[nodiscard]] static Profile parse(std::string_view text, std::string_view fileForWarnings);
  [[nodiscard]] static std::string format(const Profile& profile);

 private:
  std::filesystem::path folder_;
};

}  // namespace playground::game::erebus
