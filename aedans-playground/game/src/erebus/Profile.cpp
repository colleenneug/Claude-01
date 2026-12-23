// =============================================================================
//  Profile.cpp — an Erebus Cradle record and its save file (Profile.h).
// =============================================================================

#include "playground/game/erebus/Profile.h"

#include "playground/core/Log.h"
#include "playground/game/erebus/Content.h"

#include <algorithm>
#include <charconv>
#include <format>
#include <fstream>
#include <sstream>
#include <system_error>

namespace playground::game::erebus {
namespace {

namespace fs = std::filesystem;
using log::Category;

std::string_view trim(std::string_view s) noexcept {
  const usize a = s.find_first_not_of(" \t\r\n");
  if (a == std::string_view::npos) return {};
  const usize b = s.find_last_not_of(" \t\r\n");
  return s.substr(a, b - a + 1);
}

void addUnique(std::vector<std::string>& list, std::string_view id) {
  if (!Profile::contains(list, id)) list.emplace_back(id);
}

// A whole number, all of it (the original's stoi also took "12abc" as 12;
// a save is written by the game, so anything else is damage worth a warning).
template <class T>
bool readNumber(std::string_view text, T& out, int base = 10) noexcept {
  T value{};
  const auto [end, ec] = std::from_chars(text.data(), text.data() + text.size(), value, base);
  if (ec != std::errc{} || end != text.data() + text.size()) return false;
  out = value;
  return true;
}

// The first rung that only the whole campaign opens, or -1.
i32 campaignGateIndex(const ContentLibrary& content) noexcept {
  const std::vector<RankDef>& ladder = content.ranks();
  for (usize i = 0; i < ladder.size(); ++i) {
    if (ladder[i].gate == "campaign") return static_cast<i32>(i);
  }
  return -1;
}

}  // namespace

// Profile.cpp settleCampaign: the whole campaign done lifts the record to the
// rank it opens and issues the first hull (the content's starter ship).
bool settleCampaign(Profile& p, const ContentLibrary& content, std::string* shipName) {
  if (shipName != nullptr) shipName->clear();
  if (!campaignComplete(p, content)) return false;
  const i32 gate = campaignGateIndex(content);
  if (gate >= 0) p.xp = std::max(p.xp, content.ranks()[static_cast<usize>(gate)].xp);
  if (p.hasShip()) {
    if (p.equippedShip.empty() || !Profile::contains(p.ownedShips, p.equippedShip)) p.equippedShip = p.ownedShips.front();
    return false;
  }
  for (const std::string& id : content.shipIds()) {
    const ShipDef* d = content.ship(id);
    if (d == nullptr || !d->starter) continue;
    p.ownedShips.push_back(id);
    p.equippedShip = id;
    if (shipName != nullptr) *shipName = d->name;
    return true;
  }
  return false;
}

bool Profile::contains(const std::vector<std::string>& list, std::string_view id) noexcept {
  return std::find(list.begin(), list.end(), id) != list.end();
}

void Profile::ensureStarterGear() {
  // A sidearm and nothing in the primary holster: the doctrine's weapon is
  // on the armoury bench in Block D, and picking it up is how it is owned.
  addUnique(ownedWeapons, "sidearm");
  addUnique(ownedArmor, "patrol_vest");
  addUnique(ownedCosmetics, "default");
  if (equippedSidearm.empty()) equippedSidearm = "sidearm";
  if (equippedWeapon == "sidearm") equippedWeapon.clear();
  if (equippedArmor.empty()) equippedArmor = "patrol_vest";
  if (equippedCosmetic.empty()) equippedCosmetic = "default";
}

i32 Profile::recordMissionComplete(std::string_view missionId, i32 reward) {
  if (hasCompleted(missionId)) return 0;
  completedMissions.emplace_back(missionId);
  chits += reward;
  return reward;
}

void Profile::takeWeapon(std::string_view weaponId) {
  if (ownsWeapon(weaponId)) return;
  ownedWeapons.emplace_back(weaponId);
  equippedWeapon = std::string(weaponId);
}

bool trackCleared(const Profile& p, const ContentLibrary& content, std::string_view track) {
  const std::vector<std::string> ids = content.campaignIds(track);
  if (ids.empty()) return true;  // no such track in this content
  if (std::all_of(ids.begin(), ids.end(), [&](const std::string& id) { return p.hasCompleted(id); })) return true;
  // Anything done on a later track: the record is from before this one.
  const std::vector<std::string> tracks = content.campaignTracks();
  auto here = std::find(tracks.begin(), tracks.end(), track);
  if (here == tracks.end()) return false;
  for (auto t = here + 1; t != tracks.end(); ++t) {
    for (const std::string& id : content.campaignIds(*t)) {
      if (p.hasCompleted(id)) return true;
    }
  }
  return false;
}

bool campaignComplete(const Profile& p, const ContentLibrary& content) {
  const std::vector<std::string> tracks = content.campaignTracks();
  if (tracks.empty()) return false;
  return std::all_of(tracks.begin(), tracks.end(),
                     [&](const std::string& t) { return trackCleared(p, content, t); });
}

i32 creditXp(Profile& p, const ContentLibrary& content, i32 amount) {
  if (amount <= 0) return 0;
  const i32 gate = campaignGateIndex(content);
  if (gate > 0 && !campaignComplete(p, content)) {
    const i32 cap = content.ranks()[static_cast<usize>(gate)].xp - 1;
    if (p.xp >= cap) return 0;
    amount = std::min(amount, cap - p.xp);
  }
  p.xp += amount;
  return amount;
}

i32 settleRank(Profile& p, const ContentLibrary& content, std::string* promotedTo) {
  if (promotedTo != nullptr) promotedTo->clear();
  const std::vector<RankDef>& ladder = content.ranks();
  const i32 now = content.rankIndexForXp(p.xp);
  if (now < 0) return -1;
  // A save from a longer ladder must not index past this one.
  p.rankPaid = std::clamp(p.rankPaid, 0, static_cast<i32>(ladder.size()) - 1);
  for (i32 i = p.rankPaid + 1; i <= now; ++i) {
    const RankDef& rung = ladder[static_cast<usize>(i)];
    p.chits += rung.stipend;
    if (!rung.grantWeapon.empty() && content.weapon(rung.grantWeapon) != nullptr) addUnique(p.ownedWeapons, rung.grantWeapon);
  }
  if (now > p.rankPaid) {
    if (promotedTo != nullptr) *promotedTo = ladder[static_cast<usize>(now)].name;
    p.rankPaid = now;
  }
  return now;
}

bool earthProgrammeDone(const Profile& p, const ContentLibrary& content) { return trackCleared(p, content, "earth"); }

std::string nextCampaignMission(const Profile& p, const ContentLibrary& content) {
  for (const std::string& track : content.campaignTracks()) {
    if (trackCleared(p, content, track)) continue;
    for (const std::string& id : content.campaignIds(track)) {
      if (!p.hasCompleted(id)) return id;
    }
  }
  return {};
}

// ---------------------------------------------------------------- the file

Profile ProfileStore::parse(std::string_view text, std::string_view file) {
  Profile p;  // starter lists come from ensureStarterGear, after the file's own
  u32 lineNumber = 0;
  auto warn = [&](std::string_view what, std::string_view line) {
    log::warn(Category::Game, "{}:{}: {} '{}', ignored", file, lineNumber, what, line);
  };
  std::istringstream lines{std::string(text)};
  for (std::string raw; std::getline(lines, raw);) {
    ++lineNumber;
    std::string_view line = raw;
    if (const usize hash = line.find('#'); hash != std::string_view::npos) line = line.substr(0, hash);
    line = trim(line);
    if (line.empty()) continue;

    // "first rest": the list lines.
    const usize space = line.find_first_of(" \t");
    const std::string_view first = line.substr(0, space);
    const std::string_view rest = space == std::string_view::npos ? std::string_view{} : trim(line.substr(space));
    const std::string_view word = rest.substr(0, rest.find_first_of(" \t"));
    if (first == "bounty") {
      Profile::ActiveBounty b{.id = std::string(word)};
      const std::string_view progress = trim(rest.substr(word.size()));
      if (b.id.empty() || !readNumber(progress, b.progress)) {
        warn("bad bounty line", line);
        continue;
      }
      b.progress = std::max(b.progress, 0);
      const bool seen = std::any_of(p.bounties.begin(), p.bounties.end(), [&](const auto& x) { return x.id == b.id; });
      if (!seen) p.bounties.push_back(std::move(b));
      continue;
    }
    if (first == "bounty_done" || first == "upgrade" || first == "owned_weapon" || first == "owned_armor" ||
        first == "owned_cosmetic" || first == "owned_ship" || first == "completed") {
      if (word.empty()) {
        warn("no id on", line);
        continue;
      }
      std::vector<std::string>& list = first == "bounty_done"      ? p.bountiesDone
                                       : first == "upgrade"        ? p.upgrades
                                       : first == "owned_weapon"   ? p.ownedWeapons
                                       : first == "owned_armor"    ? p.ownedArmor
                                       : first == "owned_cosmetic" ? p.ownedCosmetics
                                       : first == "owned_ship"     ? p.ownedShips
                                                                   : p.completedMissions;
      addUnique(list, word);
      continue;
    }
    if (first == "friend") continue;  // the online identity: the original's account file now

    const usize eq = line.find('=');
    if (eq == std::string_view::npos) {
      warn("not a setting", line);
      continue;
    }
    const std::string_view k = trim(line.substr(0, eq));
    const std::string_view v = trim(line.substr(eq + 1));
    bool ok = true;
    if (k == "name") p.name = std::string(v);
    else if (k == "chits") ok = readNumber(v, p.chits);
    else if (k == "xp") ok = readNumber(v, p.xp);
    else if (k == "rank_paid") ok = readNumber(v, p.rankPaid);
    else if (k == "class") p.classId = std::string(v);
    else if (k == "equipped_weapon") p.equippedWeapon = std::string(v);
    else if (k == "equipped_sidearm") p.equippedSidearm = std::string(v);
    else if (k == "equipped_armor") p.equippedArmor = std::string(v);
    else if (k == "equipped_cosmetic") p.equippedCosmetic = std::string(v);
    else if (k == "equipped_ship") p.equippedShip = std::string(v);
    else if (k == "paint") p.paint = std::string(v);
    else if (k == "net_id" || k == "gamer_tag" || k == "tag_number") {
      // the original's online identity, now in its account file
    } else {
      warn("unknown setting", line);
    }
    if (!ok) warn("bad value in", line);
  }
  p.ensureStarterGear();
  return p;
}

std::string ProfileStore::format(const Profile& p) {
  // The original's order, line for line.
  std::string out;
  auto line = [&](std::string_view key, std::string_view value) { out += std::format("{} = {}\n", key, value); };
  auto list = [&](std::string_view key, const std::vector<std::string>& ids) {
    for (const std::string& id : ids) out += std::format("{} {}\n", key, id);
  };
  line("name", p.name);
  line("chits", std::to_string(p.chits));
  line("xp", std::to_string(p.xp));
  line("rank_paid", std::to_string(p.rankPaid));
  line("class", p.classId);
  line("equipped_weapon", p.equippedWeapon);
  line("equipped_sidearm", p.equippedSidearm);
  line("equipped_armor", p.equippedArmor);
  line("equipped_cosmetic", p.equippedCosmetic);
  list("owned_weapon", p.ownedWeapons);
  list("owned_armor", p.ownedArmor);
  list("owned_cosmetic", p.ownedCosmetics);
  list("completed", p.completedMissions);
  line("equipped_ship", p.equippedShip);
  list("owned_ship", p.ownedShips);
  for (const Profile::ActiveBounty& b : p.bounties) out += std::format("bounty {} {}\n", b.id, b.progress);
  list("bounty_done", p.bountiesDone);
  list("upgrade", p.upgrades);
  // This build's own: the paint chosen on the CHARACTER tab (written only
  // once chosen, so a record that never chose reads as the original's).
  if (!p.paint.empty()) line("paint", p.paint);
  return out;
}

fs::path ProfileStore::slotPath(u32 slot) const { return folder_ / std::format("save{}.dat", slot + 1); }

bool ProfileStore::exists(u32 slot) const {
  std::error_code ec;
  return slot < kSlots && fs::exists(slotPath(slot), ec) && !ec;
}

Result<Profile> ProfileStore::load(u32 slot) const {
  if (slot >= kSlots) return fail(Errc::InvalidArgument, "save slot {} does not exist (0..{})", slot, kSlots - 1);
  const fs::path path = slotPath(slot);
  if (!exists(slot)) {
    Profile fresh;
    fresh.ensureStarterGear();
    return fresh;
  }
  std::ifstream in(path, std::ios::binary);
  if (!in) return fail(Errc::IoFailure, "cannot open save {}", path.string());
  std::ostringstream text;
  text << in.rdbuf();
  if (in.bad()) return fail(Errc::IoFailure, "cannot read save {}", path.string());
  return parse(text.str(), path.string());
}

Status ProfileStore::save(u32 slot, const Profile& profile) const {
  if (slot >= kSlots) return fail(Errc::InvalidArgument, "save slot {} does not exist (0..{})", slot, kSlots - 1);
  std::error_code ec;
  fs::create_directories(folder_, ec);
  if (ec) return fail(Errc::IoFailure, "cannot make save folder {}: {}", folder_.string(), ec.message());
  const fs::path path = slotPath(slot);
  fs::path temporary = path;
  temporary += ".tmp";
  {
    std::ofstream out(temporary, std::ios::binary | std::ios::trunc);
    if (!out) return fail(Errc::IoFailure, "cannot write save {}", temporary.string());
    out << format(profile);
    out.flush();
    if (!out) return fail(Errc::IoFailure, "cannot write save {}", temporary.string());
  }
  fs::rename(temporary, path, ec);
  if (ec) return fail(Errc::IoFailure, "cannot replace save {}: {}", path.string(), ec.message());
  log::info(Category::Game, "saved slot {} ({}): {} chits, {} mission(s) done", slot + 1, path.string(),
            profile.chits, profile.completedMissions.size());
  return {};
}

Status ProfileStore::erase(u32 slot) const {
  if (slot >= kSlots) return fail(Errc::InvalidArgument, "save slot {} does not exist (0..{})", slot, kSlots - 1);
  std::error_code ec;
  fs::remove(slotPath(slot), ec);
  if (ec) return fail(Errc::IoFailure, "cannot delete save {}: {}", slotPath(slot).string(), ec.message());
  return {};
}

}  // namespace playground::game::erebus
