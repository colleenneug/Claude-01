// =============================================================================
//  erebus/Content.cpp — Erebus Cradle's .cfg files (erebus/Content.h).
//
//  A line-for-line port of ../cpp/src/Content.cpp's parseMission and
//  parseWeapon: the same directives, the same keys, the same defaults and
//  the same "skip it and carry on" rules. What is new is that every skip is
//  reported (file, line, reason) instead of printed or silently dropped.
// =============================================================================

#include "playground/game/erebus/Content.h"

#include "playground/core/Log.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <charconv>
#include <format>
#include <fstream>
#include <optional>
#include <sstream>

namespace playground::game::erebus {
namespace {

namespace fs = std::filesystem;

constexpr std::string_view kSpace = " \t\r\n";

std::string_view trim(std::string_view s) noexcept {
  const usize a = s.find_first_not_of(kSpace);
  if (a == std::string_view::npos) return {};
  const usize b = s.find_last_not_of(kSpace);
  return s.substr(a, b - a + 1);
}

// Cuts a trailing "# comment" (no value in these files contains a '#').
std::string_view stripComment(std::string_view line) noexcept {
  return trim(line.substr(0, line.find('#')));
}

std::vector<std::string_view> splitWs(std::string_view s) {
  std::vector<std::string_view> out;
  usize i = 0;
  while (i < s.size()) {
    while (i < s.size() && std::isspace(static_cast<unsigned char>(s[i]))) ++i;
    const usize start = i;
    while (i < s.size() && !std::isspace(static_cast<unsigned char>(s[i]))) ++i;
    if (i > start) out.push_back(s.substr(start, i - start));
  }
  return out;
}

// A number the way std::stof / std::stoi read one: the leading number,
// whatever follows it. `exact` says whether anything followed.
template <class T>
std::optional<T> leadingNumber(std::string_view s, bool& exact) noexcept {
  s = trim(s);
  if (!s.empty() && s.front() == '+') s.remove_prefix(1);
  T value{};
  const auto [end, ec] = std::from_chars(s.data(), s.data() + s.size(), value);
  if (ec != std::errc{}) return std::nullopt;
  exact = end == s.data() + s.size();
  return value;
}

// Reports problems in one file, with the line they are on.
struct Reporter {
  std::string_view file;
  std::vector<ContentWarning>& warnings;
  u32 line = 0;

  template <class... Args>
  void warn(std::format_string<Args...> format, Args&&... args) {
    warnings.push_back({.file = std::string(file), .line = line,
                        .message = std::format(format, std::forward<Args>(args)...)});
  }

  // A number for `key`: on failure the value is ignored (the default stays).
  template <class T>
  std::optional<T> number(std::string_view key, std::string_view value) {
    bool exact = true;
    const std::optional<T> parsed = leadingNumber<T>(value, exact);
    if (!parsed) {
      warn("bad value for '{}' = '{}', ignored", key, value);
    } else if (!exact) {
      warn("'{}' = '{}': read as {}, the rest ignored", key, value, *parsed);
    }
    return parsed;
  }
  void set(f32& out, std::string_view key, std::string_view value) {
    if (auto v = number<f32>(key, value)) out = *v;
  }
  void set(i32& out, std::string_view key, std::string_view value) {
    if (auto v = number<i32>(key, value)) out = *v;
  }

  // "true" or "1" is true, as in the original; anything else is false, and
  // anything that is not obviously a yes or a no is reported.
  bool flag(std::string_view key, std::string_view value) {
    if (value != "true" && value != "1" && value != "false" && value != "0" && value != "yes" && value != "no") {
      warn("'{}' = '{}' is not true or false; read as false", key, value);
    }
    return value == "true" || value == "1";
  }

  // "r, g, b" or "r g b" (or "r,g,b"); a bad one keeps `fallback`.
  glm::vec3 vec3(std::string_view key, std::string_view value, glm::vec3 fallback) {
    std::string spaced(value);
    std::replace(spaced.begin(), spaced.end(), ',', ' ');
    const std::vector<std::string_view> parts = splitWs(spaced);
    if (parts.size() != 3) {
      warn("'{}' = '{}' needs three numbers, ignored", key, value);
      return fallback;
    }
    glm::vec3 out;
    for (int i = 0; i < 3; ++i) {
      bool exact = true;
      const std::optional<f32> v = leadingNumber<f32>(parts[static_cast<usize>(i)], exact);
      if (!v) {
        warn("'{}' = '{}' needs three numbers, ignored", key, value);
        return fallback;
      }
      out[i] = *v;
    }
    return out;
  }
};

// Calls `onLine(text)` for each line with something on it (comments and
// blank lines skipped), keeping the reporter's line number current.
template <class F>
void forEachLine(std::string_view text, Reporter& report, F&& onLine) {
  usize start = 0;
  report.line = 0;
  while (start <= text.size()) {
    const usize end = std::min(text.find('\n', start), text.size());
    ++report.line;
    const std::string_view line = stripComment(text.substr(start, end - start));
    if (!line.empty()) onLine(line);
    start = end + 1;
  }
}

// "key = value"; false if there is no '=' or no key.
bool keyValue(std::string_view line, std::string_view& key, std::string_view& value) noexcept {
  const usize eq = line.find('=');
  if (eq == std::string_view::npos) return false;
  key = trim(line.substr(0, eq));
  value = trim(line.substr(eq + 1));
  return !key.empty();
}

std::optional<CommsTrigger> commsTrigger(std::string_view name) noexcept {
  if (name == "deploy") return CommsTrigger::Deploy;
  if (name == "half") return CommsTrigger::HalfCleared;
  if (name == "cleared") return CommsTrigger::WavesCleared;
  if (name == "boss") return CommsTrigger::BossSpawn;
  if (name == "complete") return CommsTrigger::Complete;
  if (name == "failed") return CommsTrigger::Failed;
  return std::nullopt;
}

// `stage <kind> [target] [n] | <text>`
void parseStage(std::string_view line, const std::vector<std::string_view>& tokens, Reporter& report,
                MissionDef& m) {
  MissionStage stage;
  if (tokens.size() >= 2) stage.kind = std::string(tokens[1]);
  // After the kind: an optional word (a champion's enemy id) and an optional
  // whole number, in either order, up to the bar.
  for (usize t = 2; t < tokens.size() && tokens[t].front() != '|'; ++t) {
    bool exact = false;
    if (const std::optional<i32> n = leadingNumber<i32>(tokens[t], exact); n && exact) {
      stage.n = *n;
      continue;
    }
    if (stage.target.empty()) stage.target = std::string(tokens[t]);
  }
  if (const usize bar = line.find('|'); bar != std::string_view::npos) stage.text = std::string(trim(line.substr(bar + 1)));
  static constexpr std::array<std::string_view, 8> kKnown{"clear", "hold",  "uplink",   "collect",
                                                          "destroy", "boss", "champion", "sequence"};
  if (std::find(kKnown.begin(), kKnown.end(), stage.kind) == kKnown.end()) {
    report.warn("unknown stage '{}', treated as clear", stage.kind);
    stage.kind = "clear";
  }
  m.stages.push_back(std::move(stage));
}

// `comms <trigger> <delay> <SPEAKER...> | <line>`
void parseComms(std::string_view line, const std::vector<std::string_view>& tokens, Reporter& report,
                MissionDef& m) {
  const usize bar = line.find('|');
  if (bar == std::string_view::npos || tokens.size() < 4) {
    report.warn("malformed comms line '{}', skipped", line);
    return;
  }
  const std::optional<CommsTrigger> trigger = commsTrigger(tokens[1]);
  if (!trigger) {
    report.warn("unknown comms trigger '{}', skipped", tokens[1]);
    return;
  }
  CommsBeat beat{.trigger = *trigger};
  bool exact = true;
  if (const std::optional<f32> delay = leadingNumber<f32>(tokens[2], exact)) {
    beat.delay = *delay;
  } else {
    report.warn("comms delay '{}' is not a number, read as 0", tokens[2]);
  }
  // The speaker is everything between the third token and the bar. Found by
  // position, not by searching for the delay's text (which a name could hold).
  usize pos = 0;
  for (int skipped = 0; skipped < 3 && pos < line.size(); ++skipped) {
    while (pos < line.size() && std::isspace(static_cast<unsigned char>(line[pos]))) ++pos;
    while (pos < line.size() && !std::isspace(static_cast<unsigned char>(line[pos]))) ++pos;
  }
  beat.speaker = bar > pos ? std::string(trim(line.substr(pos, bar - pos))) : std::string();
  beat.line = std::string(trim(line.substr(bar + 1)));
  if (beat.line.empty()) {
    report.warn("comms line with no text, skipped");
    return;
  }
  m.comms.push_back(std::move(beat));
}

// `scene <id> <seconds> | <from x,y,z> | <lookAt x,y,z> | <caption>`
void parseScene(std::string_view line, const std::vector<std::string_view>& tokens, Reporter& report,
                MissionDef& m) {
  std::vector<std::string_view> fields;
  usize start = 0;
  while (true) {
    const usize bar = line.find('|', start);
    fields.push_back(line.substr(start, bar == std::string_view::npos ? std::string_view::npos : bar - start));
    if (bar == std::string_view::npos) break;
    start = bar + 1;
  }
  if (tokens.size() < 3 || fields.size() < 4) {
    report.warn("malformed scene line '{}', skipped", line);
    return;
  }
  CutsceneShot shot{.scene = std::string(tokens[1])};
  bool exact = true;
  if (const std::optional<f32> seconds = leadingNumber<f32>(tokens[2], exact)) {
    shot.seconds = *seconds;
  } else {
    report.warn("scene seconds '{}' is not a number, read as 3", tokens[2]);
  }
  shot.from = report.vec3("scene from", fields[1], shot.from);
  shot.lookAt = report.vec3("scene look-at", fields[2], shot.lookAt);
  const std::string_view caption = fields[3];
  if (const usize a = caption.find_first_not_of(" \t"); a != std::string_view::npos) {
    shot.caption = std::string(caption.substr(a));  // leading space only, as the original
  }
  m.scenes.push_back(std::move(shot));
}

void parseMissionKey(std::string_view k, std::string_view v, Reporter& report, MissionDef& m) {
  if (k == "name") m.name = std::string(v);
  else if (k == "objective") m.objective = std::string(v);
  else if (k == "brief") m.brief = std::string(v);
  else if (k == "zone") m.zone = std::string(v);
  else if (k == "track") m.campaign = std::string(v);
  else if (k == "tutorial") m.tutorial = report.flag(k, v);
  else if (k == "layout") m.layout = std::string(v);
  else if (k == "start_unarmed") m.startUnarmed = report.flag(k, v);
  else if (k == "campaign") report.set(m.campaignIndex, k, v);
  else if (k == "sky_zenith") m.skyZenith = report.vec3(k, v, m.skyZenith);
  else if (k == "sky_horizon") m.skyHorizon = report.vec3(k, v, m.skyHorizon);
  else if (k == "floor_colour" || k == "floor_color") m.floorColour = report.vec3(k, v, m.floorColour);
  else if (k == "fog_colour" || k == "fog_color") m.fogColour = report.vec3(k, v, m.fogColour);
  else if (k == "sun_colour" || k == "sun_color") m.sunColour = report.vec3(k, v, m.sunColour);
  else if (k == "ambient") {
    m.ambient = report.vec3(k, v, m.ambient);
    m.ambientSet = true;
  } else if (k == "fog_density") report.set(m.fogDensity, k, v);
  else if (k == "cover") report.set(m.coverDensity, k, v);
  else if (k == "core_model") m.coreModel = std::string(v);
  else if (k == "sky") m.sky = std::string(v);
  else if (k == "ground") m.ground = std::string(v);
  else if (k == "sun_intensity") report.set(m.sunIntensity, k, v);
  else if (k == "arena") report.set(m.arenaSize, k, v);
  else if (k == "reward") report.set(m.rewardChits, k, v);
  else if (k == "reward_xp") report.set(m.rewardXp, k, v);
  else if (k == "reward_weapon") m.rewardWeapon = std::string(v);
  else if (k == "mode") m.mode = std::string(v);
  else if (k == "biome") m.biome = std::string(v);
  else if (k == "landing") m.landingName = std::string(v);
  else if (k == "shared") m.shared = !(v == "false" || v == "no" || v == "0");
  else if (k == "world_size") report.set(m.worldHalf, k, v);
  else if (k == "world_alive") report.set(m.worldAlive, k, v);
  else if (k == "score_limit") report.set(m.scoreLimit, k, v);
  else if (k == "expedition") {
    m.expedition = report.flag(k, v);
    m.expeditionSet = true;
  } else {
    report.warn("unknown key '{}', ignored", k);
  }
}

void parseWeaponKey(std::string_view k, std::string_view v, Reporter& report, WeaponDef& w) {
  // The clamps are the original's: at least one pellet, tier 1 and up, and
  // no negative projectile speed, splash or zoom.
  if (k == "name") w.name = std::string(v);
  else if (k == "damage") report.set(w.damage, k, v);
  else if (k == "headshot_multiplier") report.set(w.headshotMultiplier, k, v);
  else if (k == "fire_interval") report.set(w.fireInterval, k, v);
  else if (k == "reload_time") report.set(w.reloadTime, k, v);
  else if (k == "mag_size") report.set(w.magSize, k, v);
  else if (k == "reserve") report.set(w.reserveAmmo, k, v);
  else if (k == "cost") report.set(w.cost, k, v);
  else if (k == "pellets") { if (auto n = report.number<i32>(k, v)) w.pellets = std::max(1, *n); }
  else if (k == "spread") report.set(w.spread, k, v);
  else if (k == "range") report.set(w.range, k, v);
  else if (k == "pierce") w.pierce = report.flag(k, v);
  else if (k == "shape") w.shape = std::string(v);
  else if (k == "rank_required") w.rankRequired = std::string(v);
  else if (k == "class_required") w.classRequired = std::string(v);
  else if (k == "source") w.source = std::string(v);
  else if (k == "sold_by") w.soldBy = std::string(v);
  else if (k == "tier") { if (auto n = report.number<i32>(k, v)) w.tier = std::max(1, *n); }
  else if (k == "maker") w.maker = std::string(v);
  else if (k == "blurb") w.blurb = std::string(v);
  else if (k == "projectile_speed") { if (auto n = report.number<f32>(k, v)) w.projectileSpeed = std::max(0.0f, *n); }
  else if (k == "gravity") report.set(w.gravity, k, v);
  else if (k == "splash") { if (auto n = report.number<f32>(k, v)) w.splash = std::max(0.0f, *n); }
  else if (k == "zoom") { if (auto n = report.number<f32>(k, v)) w.zoom = std::max(0.0f, *n); }
  else if (k == "colour" || k == "color") {
    w.colour = report.vec3(k, v, w.colour);
    w.hasColour = true;
  } else if (k == "accent") {
    w.accent = report.vec3(k, v, w.accent);
    w.hasAccent = true;
  } else {
    report.warn("unknown key '{}', ignored", k);
  }
}

// The original's list values ("track:earth, maul_12"): commas or spaces.
std::vector<std::string> splitList(std::string_view value) {
  std::string spaced(value);
  std::replace(spaced.begin(), spaced.end(), ',', ' ');
  std::vector<std::string> out;
  for (const std::string_view item : splitWs(spaced)) out.emplace_back(item);
  return out;
}

void parseEnemyKey(std::string_view k, std::string_view v, Reporter& report, EnemyType& e) {
  if (k == "name") e.name = std::string(v);
  else if (k == "hp") report.set(e.hp, k, v);
  else if (k == "speed") report.set(e.speed, k, v);
  else if (k == "damage") report.set(e.damage, k, v);
  else if (k == "attack_range") report.set(e.attackRange, k, v);
  else if (k == "attack_rate") report.set(e.attackRate, k, v);
  else if (k == "radius") report.set(e.radius, k, v);
  else if (k == "height") report.set(e.height, k, v);
  else if (k == "colour" || k == "color") e.colour = report.vec3(k, v, e.colour);
  else if (k == "glow") e.glow = report.vec3(k, v, e.glow);
  else if (k == "ranged") e.ranged = report.flag(k, v);
  else if (k == "flying") e.flying = report.flag(k, v);
  else if (k == "structure") e.structure = report.flag(k, v);
  else if (k == "elite") e.elite = report.flag(k, v);
  else if (k == "attack") {
    if (v == "aim") e.attack = AttackStyle::Aim;
    else if (v == "lunge") e.attack = AttackStyle::Lunge;
    else if (v == "swing") e.attack = AttackStyle::Swing;
    else if (v == "dive") e.attack = AttackStyle::Dive;
    else if (v == "track") e.attack = AttackStyle::Track;
    else if (v == "cannon") e.attack = AttackStyle::Cannon;
    else if (v == "plain") e.attack = AttackStyle::Plain;
    else report.warn("unknown attack '{}', treated as plain", v);
  }
  else if (k == "takes_cover") e.takesCover = report.flag(k, v);
  else if (k == "climbs") e.climbs = report.flag(k, v);
  else if (k == "slams") e.slams = report.flag(k, v);
  else if (k == "xp") report.set(e.xp, k, v);
  else report.warn("unknown key '{}', ignored", k);
}

void parseClassKey(std::string_view k, std::string_view v, Reporter& report, ClassDef& c) {
  if (k == "name") c.name = std::string(v);
  else if (k == "role") c.role = std::string(v);
  else if (k == "tagline") c.tagline = std::string(v);
  else if (k == "accent") c.accent = report.vec3(k, v, c.accent);
  else if (k == "weapon") c.weaponId = std::string(v);
  else if (k == "ability") {
    if (v == "barrier") c.ability = AbilityKind::Barrier;
    else if (v == "breach") c.ability = AbilityKind::Breach;
    else if (v == "phase") c.ability = AbilityKind::Phase;
    else report.warn("unknown ability '{}', read as phase", v);
  } else if (k == "ability_name") c.abilityName = std::string(v);
  else if (k == "ability_desc") c.abilityDesc = std::string(v);
  else if (k == "ability_cooldown") report.set(c.abilityCooldown, k, v);
  else if (k == "perk_name") c.perkName = std::string(v);
  else if (k == "perk") c.perk = std::string(v);
  else if (k == "hp") report.set(c.hp, k, v);
  else if (k == "damage_reduction") report.set(c.damageReduction, k, v);
  else report.warn("unknown key '{}', ignored", k);
}

void parseCrewKey(std::string_view k, std::string_view v, Reporter& report, CrewDef& c) {
  if (k == "name") c.name = std::string(v);
  else if (k == "title") c.title = std::string(v);
  else if (k == "line") c.line = std::string(v);
  else if (k == "colour" || k == "color") c.colour = report.vec3(k, v, c.colour);
  else if (k == "position") c.position = report.vec3(k, v, c.position);
  else if (k == "facing") report.set(c.facingDegrees, k, v);
  else if (k == "station") c.station = std::string(v);
  else if (k == "desk") c.desk = report.flag(k, v);
  else if (k == "board") c.board = report.flag(k, v);
  else if (k == "stock") c.stock = splitList(v);
  else if (k == "service") c.serviceName = std::string(v);
  else if (k == "shop") {
    if (v == "gear") c.shop = CrewShop::Gear;
    else if (v == "route") c.shop = CrewShop::Route;
    else if (v == "contracts") c.shop = CrewShop::Contracts;
    else if (v == "upgrades") c.shop = CrewShop::Upgrades;
    else if (v == "appraisal") c.shop = CrewShop::Appraisal;
    else if (v == "shipyard") c.shop = CrewShop::Shipyard;
    else if (v == "none") c.shop = CrewShop::None;
    else report.warn("unknown shop '{}', read as none", v);
  } else {
    report.warn("unknown key '{}', ignored", k);
  }
}

void parseRankKey(std::string_view k, std::string_view v, Reporter& report, RankDef& r) {
  if (k == "name") r.name = std::string(v);
  else if (k == "xp") report.set(r.xp, k, v);
  else if (k == "stipend") report.set(r.stipend, k, v);
  else if (k == "blurb") r.blurb = std::string(v);
  else if (k == "unlock") r.unlock = std::string(v);
  else if (k == "gate") r.gate = std::string(v);
  else if (k == "grant_weapon") r.grantWeapon = std::string(v);
  else report.warn("unknown key '{}', ignored", k);
}

void parseArmorKey(std::string_view k, std::string_view v, Reporter& report, ArmorDef& a) {
  if (k == "name") a.name = std::string(v);
  else if (k == "hp_bonus") report.set(a.hpBonus, k, v);
  else if (k == "damage_reduction") report.set(a.damageReduction, k, v);
  else if (k == "cost") report.set(a.cost, k, v);
  else if (k == "rank_required") a.rankRequired = std::string(v);
  else report.warn("unknown key '{}', ignored", k);
}

void parseShipKey(std::string_view k, std::string_view v, Reporter& report, ShipDef& d) {
  if (k == "name") d.name = std::string(v);
  else if (k == "blurb") d.blurb = std::string(v);
  else if (k == "cost") report.set(d.cost, k, v);
  else if (k == "rank_required") d.rankRequired = std::string(v);
  else if (k == "starter") d.starter = report.flag(k, v);
  else if (k == "speed") report.set(d.speed, k, v);
  else if (k == "boost") report.set(d.boost, k, v);
  else if (k == "handling") report.set(d.handling, k, v);
  else if (k == "reach") report.set(d.reach, k, v);
  else if (k == "colour" || k == "color") d.colour = report.vec3(k, v, d.colour);
  else report.warn("unknown key '{}', ignored", k);
}

void parsePlanetKey(std::string_view k, std::string_view v, Reporter& report, PlanetDef& p) {
  if (k == "name") p.name = std::string(v);
  else if (k == "position") p.position = report.vec3(k, v, p.position);
  else if (k == "radius") report.set(p.radius, k, v);
  else if (k == "colour" || k == "color") p.colour = report.vec3(k, v, p.colour);
  else if (k == "colour2" || k == "color2") p.colour2 = report.vec3(k, v, p.colour2);
  else if (k == "cap") report.set(p.capExtent, k, v);
  else if (k == "mission") p.missionId = std::string(v);
  else if (k == "station") p.station = report.flag(k, v);
  else if (k == "hub") p.hub = std::string(v);
  else report.warn("unknown key '{}', ignored", k);
}

void parseBountyKey(std::string_view k, std::string_view v, Reporter& report, BountyDef& b) {
  if (k == "name") b.name = std::string(v);
  else if (k == "giver") b.giver = std::string(v);
  else if (k == "blurb") b.blurb = std::string(v);
  else if (k == "target") b.target = std::string(v);
  else if (k == "count") {
    report.set(b.count, k, v);
    b.count = std::max(1, b.count);
  } else if (k == "reward_chits") report.set(b.rewardChits, k, v);
  else if (k == "reward_xp") report.set(b.rewardXp, k, v);
  else if (k == "reward_item") b.rewardItem = std::string(v);
  else if (k == "rank_required") b.rankRequired = std::string(v);
  else if (k == "repeatable") b.repeatable = report.flag(k, v);
  else if (k == "goal") {
    if (v == "kills") b.goal = BountyGoal::Kills;
    else if (v == "kills_of") b.goal = BountyGoal::KillsOf;
    else if (v == "headshots") b.goal = BountyGoal::Headshots;
    else if (v == "weapon_kills") b.goal = BountyGoal::WeaponKills;
    else if (v == "ability") b.goal = BountyGoal::Ability;
    else if (v == "clear") b.goal = BountyGoal::Clear;
    else if (v == "flawless") b.goal = BountyGoal::Flawless;
    else report.warn("unknown goal '{}', read as kills", v);
  } else {
    report.warn("unknown key '{}', ignored", k);
  }
}

void parseUpgradeKey(std::string_view k, std::string_view v, Reporter& report, UpgradeDef& u) {
  if (k == "name") u.name = std::string(v);
  else if (k == "giver") u.giver = std::string(v);
  else if (k == "blurb") u.blurb = std::string(v);
  else if (k == "amount") report.set(u.amount, k, v);
  else if (k == "cost") report.set(u.cost, k, v);
  else if (k == "rank_required") u.rankRequired = std::string(v);
  else if (k == "requires") u.prerequisite = std::string(v);
  else if (k == "stat") {
    if (v == "reload") u.stat = UpgradeStat::Reload;
    else if (v == "reserve") u.stat = UpgradeStat::Reserve;
    else if (v == "spread") u.stat = UpgradeStat::Spread;
    else if (v == "hp") u.stat = UpgradeStat::Hp;
    else if (v == "harness") u.stat = UpgradeStat::Harness;
    else if (v == "xp") u.stat = UpgradeStat::Xp;
    else if (v == "ability_cooldown") u.stat = UpgradeStat::AbilityCooldown;
    else report.warn("unknown stat '{}', read as reload", v);
  } else {
    report.warn("unknown key '{}', ignored", k);
  }
}

void parseCosmeticKey(std::string_view k, std::string_view v, Reporter& report, CosmeticDef& c) {
  if (k == "name") c.name = std::string(v);
  else if (k == "accent") c.accent = report.vec3(k, v, c.accent);
  else if (k == "cost") report.set(c.cost, k, v);
  else if (k == "rank_required") c.rankRequired = std::string(v);
  else report.warn("unknown key '{}', ignored", k);
}

// A file of `key = value` lines into a T (id and name preset to the id),
// each key handed to `onKey`. `onOther` sees any other line first and
// returns true if it used it (crew's `say |` lines).
template <class T, class OnKey, class OnOther>
T parseSettings(std::string_view id, std::string_view text, std::string_view file,
                std::vector<ContentWarning>& warnings, OnKey&& onKey, OnOther&& onOther) {
  T item;
  item.id = std::string(id);
  item.name = item.id;
  Reporter report{.file = file, .warnings = warnings};
  forEachLine(text, report, [&](std::string_view line) {
    if (onOther(line, report, item)) return;
    std::string_view key, value;
    if (!keyValue(line, key, value)) {
      report.warn("'{}' is not a setting (key = value), ignored", line);
      return;
    }
    onKey(key, value, report, item);
  });
  return item;
}

template <class T, class OnKey>
T parseSettings(std::string_view id, std::string_view text, std::string_view file,
                std::vector<ContentWarning>& warnings, OnKey&& onKey) {
  return parseSettings<T>(id, text, file, warnings, std::forward<OnKey>(onKey),
                          [](std::string_view, Reporter&, T&) { return false; });
}

// Lookup by id in a vector sorted by id.
template <class T>
const T* findById(const std::vector<T>& items, std::string_view id) noexcept {
  const auto it = std::lower_bound(items.begin(), items.end(), id,
                                   [](const T& item, std::string_view key) { return item.id < key; });
  return it != items.end() && it->id == id ? &*it : nullptr;
}

Result<std::string> readFile(const fs::path& path) {
  std::ifstream in(path, std::ios::binary);
  if (!in) return fail(Errc::IoFailure, "cannot open {}", path.string());
  std::ostringstream text;
  text << in.rdbuf();
  if (in.bad()) return fail(Errc::IoFailure, "cannot read {}", path.string());
  return std::move(text).str();
}

// Every <id>.cfg in `dir`, by id.
Result<std::vector<fs::path>> cfgFiles(const fs::path& dir) {
  std::vector<fs::path> files;
  std::error_code ec;
  for (fs::directory_iterator it(dir, ec), end; !ec && it != end; it.increment(ec)) {
    if (it->is_regular_file() && it->path().extension() == ".cfg") files.push_back(it->path());
  }
  if (ec) return fail(Errc::IoFailure, "cannot list {}: {}", dir.string(), ec.message());
  std::sort(files.begin(), files.end());
  return files;
}

}  // namespace

std::vector<CutsceneShot> MissionDef::scene(std::string_view sceneId) const {
  std::vector<CutsceneShot> shots;
  for (const CutsceneShot& shot : scenes) {
    if (shot.scene == sceneId) shots.push_back(shot);
  }
  return shots;
}

MissionDef parseMission(std::string_view id, std::string_view text, std::string_view file,
                        std::vector<ContentWarning>& warnings) {
  MissionDef m;
  m.id = std::string(id);
  m.name = m.id;
  Reporter report{.file = file, .warnings = warnings};
  forEachLine(text, report, [&](std::string_view line) {
    const std::vector<std::string_view> tokens = splitWs(line);
    const std::string_view first = tokens.front();
    if (first == "stage") return parseStage(line, tokens, report, m);
    if (first == "comms") return parseComms(line, tokens, report, m);
    if (first == "scene") return parseScene(line, tokens, report, m);
    if (first == "region" && tokens.size() >= 3) {
      // The name is everything after the style, spaces and all.
      const usize styleAt = line.find(tokens[1], first.size());
      m.regions.emplace_back(std::string(tokens[1]), std::string(trim(line.substr(styleAt + tokens[1].size()))));
      return;
    }
    if (first == "wave" && tokens.size() >= 3) {
      bool exact = true;
      const std::optional<i32> count = leadingNumber<i32>(tokens[2], exact);
      std::optional<f32> radius = 20.0f;
      if (tokens.size() >= 4) radius = leadingNumber<f32>(tokens[3], exact);
      if (!count || !radius) {
        report.warn("malformed wave line '{}', skipped", line);
        return;
      }
      bool marsh = false;
      if (tokens.size() >= 5) {
        if (tokens[4] == "marsh") marsh = true;
        else report.warn("unknown wave option '{}', ignored", tokens[4]);
      }
      m.waves.push_back({.enemyId = std::string(tokens[1]), .count = *count, .radius = *radius, .marsh = marsh});
      return;
    }
    if (first == "prop" && tokens.size() >= 6) {
      bool exact = true;
      MissionProp p{.id = std::string(tokens[1])};
      const std::optional<f32> x = leadingNumber<f32>(tokens[2], exact), z = leadingNumber<f32>(tokens[3], exact),
                               yaw = leadingNumber<f32>(tokens[4], exact), size = leadingNumber<f32>(tokens[5], exact);
      if (!x || !z || !yaw || !size) {
        report.warn("malformed prop line '{}', skipped", line);
        return;
      }
      p.x = *x;
      p.z = *z;
      p.yawDegrees = *yaw;
      p.size = *size;
      if (tokens.size() >= 9) {
        const std::optional<f32> w = leadingNumber<f32>(tokens[6], exact), d = leadingNumber<f32>(tokens[7], exact),
                                 h = leadingNumber<f32>(tokens[8], exact);
        if (w && d && h) p.block = {*w, *h, *d};
        else report.warn("prop '{}': its block is not three numbers, so it is not solid", tokens[1]);
      }
      m.props.push_back(std::move(p));
      return;
    }
    if (first == "boss" && tokens.size() >= 2) {
      m.bossId = std::string(tokens[1]);
      if (tokens.size() >= 3) {
        bool exact = true;
        if (auto hp = leadingNumber<f32>(tokens[2], exact)) m.bossHpMultiplier = *hp;
        else report.warn("boss health multiplier '{}' is not a number, ignored", tokens[2]);
      }
      return;
    }
    std::string_view key, value;
    if (!keyValue(line, key, value)) {
      report.warn("'{}' is neither a setting (key = value) nor a directive, ignored", line);
      return;
    }
    parseMissionKey(key, value, report, m);
  });
  return m;
}

WeaponDef parseWeapon(std::string_view id, std::string_view text, std::string_view file,
                      std::vector<ContentWarning>& warnings) {
  return parseSettings<WeaponDef>(id, text, file, warnings, parseWeaponKey);
}
EnemyType parseEnemy(std::string_view id, std::string_view text, std::string_view file,
                     std::vector<ContentWarning>& warnings) {
  return parseSettings<EnemyType>(id, text, file, warnings, parseEnemyKey);
}
ClassDef parseClass(std::string_view id, std::string_view text, std::string_view file,
                    std::vector<ContentWarning>& warnings) {
  return parseSettings<ClassDef>(id, text, file, warnings, parseClassKey);
}
CrewDef parseCrew(std::string_view id, std::string_view text, std::string_view file,
                  std::vector<ContentWarning>& warnings) {
  // `say | <one line>`: the pipe keeps the line free to hold anything else.
  const auto say = [](std::string_view line, Reporter& report, CrewDef& c) {
    if (!line.starts_with("say")) return false;
    const usize bar = line.find('|');
    if (bar == std::string_view::npos) {
      report.warn("malformed say line '{}', skipped", line);
      return true;
    }
    const std::string_view spoken = trim(line.substr(bar + 1));
    if (!spoken.empty()) c.say.emplace_back(spoken);
    return true;
  };
  return parseSettings<CrewDef>(id, text, file, warnings, parseCrewKey, say);
}
RankDef parseRank(std::string_view id, std::string_view text, std::string_view file,
                  std::vector<ContentWarning>& warnings) {
  return parseSettings<RankDef>(id, text, file, warnings, parseRankKey);
}
ArmorDef parseArmor(std::string_view id, std::string_view text, std::string_view file,
                    std::vector<ContentWarning>& warnings) {
  return parseSettings<ArmorDef>(id, text, file, warnings, parseArmorKey);
}
ShipDef parseShip(std::string_view id, std::string_view text, std::string_view file,
                  std::vector<ContentWarning>& warnings) {
  return parseSettings<ShipDef>(id, text, file, warnings, parseShipKey);
}
PlanetDef parsePlanet(std::string_view id, std::string_view text, std::string_view file,
                      std::vector<ContentWarning>& warnings) {
  return parseSettings<PlanetDef>(id, text, file, warnings, parsePlanetKey);
}
BountyDef parseBounty(std::string_view id, std::string_view text, std::string_view file,
                      std::vector<ContentWarning>& warnings) {
  return parseSettings<BountyDef>(id, text, file, warnings, parseBountyKey);
}
UpgradeDef parseUpgrade(std::string_view id, std::string_view text, std::string_view file,
                        std::vector<ContentWarning>& warnings) {
  return parseSettings<UpgradeDef>(id, text, file, warnings, parseUpgradeKey);
}
CosmeticDef parseCosmetic(std::string_view id, std::string_view text, std::string_view file,
                          std::vector<ContentWarning>& warnings) {
  return parseSettings<CosmeticDef>(id, text, file, warnings, parseCosmeticKey);
}

namespace {
// Every <id>.cfg in root/folder through `parse`, sorted by id. A missing
// folder is an error only if `required`.
template <class T, class Parse>
Status loadFolder(const fs::path& root, const char* folder, bool required, Parse&& parse, std::vector<T>& out,
                  std::vector<ContentWarning>& warnings) {
  std::error_code ec;
  if (!fs::is_directory(root / folder, ec)) {
    if (required) return fail(Errc::IoFailure, "content folder not found: {}", (root / folder).string());
    return {};
  }
  auto files = cfgFiles(root / folder);
  if (!files) return tl::unexpected(std::move(files.error()));
  for (const fs::path& path : *files) {
    auto text = readFile(path);
    if (!text) return tl::unexpected(std::move(text.error()));
    out.push_back(parse(path.stem().string(), *text, path.string(), warnings));
  }
  // By id (file-name order can differ: "a-b" < "a").
  std::sort(out.begin(), out.end(), [](const T& a, const T& b) { return a.id < b.id; });
  return {};
}
}  // namespace

Result<ContentLibrary> ContentLibrary::load(const fs::path& root) {
  std::error_code ec;
  if (!fs::is_directory(root, ec)) return fail(Errc::IoFailure, "content directory not found: {}", root.string());
  ContentLibrary c;
  std::vector<ContentWarning>& w = c.warnings_;
  for (Status s : {loadFolder(root, "missions", true, parseMission, c.missions_, w),
                   loadFolder(root, "weapons", true, parseWeapon, c.weapons_, w),
                   loadFolder(root, "enemies", false, parseEnemy, c.enemies_, w),
                   loadFolder(root, "classes", false, parseClass, c.classes_, w),
                   loadFolder(root, "crew", false, parseCrew, c.crew_, w),
                   loadFolder(root, "ranks", false, parseRank, c.ranks_, w),
                   loadFolder(root, "armor", false, parseArmor, c.armor_, w),
                   loadFolder(root, "ships", false, parseShip, c.ships_, w),
                   loadFolder(root, "planets", false, parsePlanet, c.planets_, w),
                   loadFolder(root, "bounties", false, parseBounty, c.bounties_, w),
                   loadFolder(root, "upgrades", false, parseUpgrade, c.upgrades_, w),
                   loadFolder(root, "cosmetics", false, parseCosmetic, c.cosmetics_, w)}) {
    if (!s) return tl::unexpected(std::move(s.error()));
  }
  assignWeaponLooks(c.weapons_);
  // The ladder is in experience order, lowest first (ties by id).
  std::stable_sort(c.ranks_.begin(), c.ranks_.end(), [](const RankDef& a, const RankDef& b) { return a.xp < b.xp; });
  for (const ContentWarning& warning : w) {
    log::warn(log::Category::Game, "content: {}:{}: {}", warning.file, warning.line, warning.message);
  }
  log::info(log::Category::Game,
            "content: {} missions, {} weapons, {} enemies, {} doctrines, {} crew, {} ranks, {} armour, {} ships, "
            "{} planets, {} bounties, {} upgrades, {} shaders from {} ({} warnings)",
            c.missions_.size(), c.weapons_.size(), c.enemies_.size(), c.classes_.size(), c.crew_.size(),
            c.ranks_.size(), c.armor_.size(), c.ships_.size(), c.planets_.size(), c.bounties_.size(),
            c.upgrades_.size(), c.cosmetics_.size(), root.string(), w.size());
  return c;
}

const MissionDef* ContentLibrary::mission(std::string_view id) const noexcept { return findById(missions_, id); }
const WeaponDef* ContentLibrary::weapon(std::string_view id) const noexcept { return findById(weapons_, id); }
const EnemyType* ContentLibrary::enemy(std::string_view id) const noexcept { return findById(enemies_, id); }
const ClassDef* ContentLibrary::playerClass(std::string_view id) const noexcept { return findById(classes_, id); }
const CrewDef* ContentLibrary::crew(std::string_view id) const noexcept { return findById(crew_, id); }
const ArmorDef* ContentLibrary::armor(std::string_view id) const noexcept { return findById(armor_, id); }
const ShipDef* ContentLibrary::ship(std::string_view id) const noexcept { return findById(ships_, id); }
const PlanetDef* ContentLibrary::planet(std::string_view id) const noexcept { return findById(planets_, id); }
const BountyDef* ContentLibrary::bounty(std::string_view id) const noexcept { return findById(bounties_, id); }
const UpgradeDef* ContentLibrary::upgrade(std::string_view id) const noexcept { return findById(upgrades_, id); }
const CosmeticDef* ContentLibrary::cosmetic(std::string_view id) const noexcept { return findById(cosmetics_, id); }

std::vector<std::string> ContentLibrary::bountyIds(std::string_view giver) const {
  std::vector<std::string> out;
  for (const BountyDef& b : bounties_) {
    if (giver.empty() || b.giver == giver) out.push_back(b.id);
  }
  return out;
}

std::vector<std::string> ContentLibrary::upgradeIds(std::string_view giver) const {
  std::vector<std::string> out;
  for (const UpgradeDef& u : upgrades_) {
    if (giver.empty() || u.giver == giver) out.push_back(u.id);
  }
  return out;
}

std::vector<std::string> ContentLibrary::shipIds() const {
  std::vector<const ShipDef*> sorted;
  for (const ShipDef& s : ships_) sorted.push_back(&s);
  std::stable_sort(sorted.begin(), sorted.end(), [](const ShipDef* a, const ShipDef* b) { return a->cost < b->cost; });
  std::vector<std::string> out;
  for (const ShipDef* s : sorted) out.push_back(s->id);
  return out;
}
const RankDef* ContentLibrary::rank(std::string_view id) const noexcept {
  for (const RankDef& r : ranks_) {
    if (r.id == id) return &r;
  }
  return nullptr;
}

i32 ContentLibrary::rankIndexForXp(i32 xp) const noexcept {
  if (ranks_.empty()) return -1;
  i32 best = 0;
  for (usize i = 0; i < ranks_.size(); ++i) {
    if (xp >= ranks_[i].xp) best = static_cast<i32>(i);
  }
  return best;
}

bool ContentLibrary::rankReached(std::string_view rankId, i32 xp) const noexcept {
  if (rankId.empty()) return true;
  const RankDef* r = rank(rankId);
  return r == nullptr || xp >= r->xp;  // a rank that no longer exists stays reachable
}

std::vector<const CrewDef*> ContentLibrary::crewAt(std::string_view station) const {
  std::vector<const CrewDef*> out;
  for (const CrewDef& c : crew_) {
    if (c.station == station) out.push_back(&c);
  }
  return out;
}

std::vector<std::string> ContentLibrary::campaignTracks() const {
  std::vector<std::string> order{"earth", "cradle"};
  for (const MissionDef& m : missions_) {
    if (m.campaignIndex > 0 && std::find(order.begin(), order.end(), m.campaign) == order.end()) {
      order.push_back(m.campaign);
    }
  }
  std::vector<std::string> live;
  for (const std::string& track : order) {
    const bool used = std::any_of(missions_.begin(), missions_.end(), [&](const MissionDef& m) {
      return m.campaignIndex > 0 && m.campaign == track;
    });
    if (used) live.push_back(track);
  }
  return live;
}

std::vector<std::string> ContentLibrary::campaignIds(std::string_view track) const {
  std::vector<const MissionDef*> route;
  for (const MissionDef& m : missions_) {
    if (m.campaignIndex > 0 && (track.empty() || m.campaign == track)) route.push_back(&m);
  }
  // Earth first, then by track name, then story order within a track.
  std::sort(route.begin(), route.end(), [](const MissionDef* a, const MissionDef* b) {
    const int ra = a->campaign == "earth" ? 0 : 1, rb = b->campaign == "earth" ? 0 : 1;
    if (ra != rb) return ra < rb;
    if (a->campaign != b->campaign) return a->campaign < b->campaign;
    return a->campaignIndex < b->campaignIndex;
  });
  std::vector<std::string> out;
  for (const MissionDef* m : route) out.push_back(m->id);
  return out;
}

}  // namespace playground::game::erebus
