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
      m.waves.push_back({.enemyId = std::string(tokens[1]), .count = *count, .radius = *radius});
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
  WeaponDef w;
  w.id = std::string(id);
  w.name = w.id;
  Reporter report{.file = file, .warnings = warnings};
  forEachLine(text, report, [&](std::string_view line) {
    std::string_view key, value;
    if (!keyValue(line, key, value)) {
      report.warn("'{}' is not a setting (key = value), ignored", line);
      return;
    }
    parseWeaponKey(key, value, report, w);
  });
  return w;
}

Result<ContentLibrary> ContentLibrary::load(const fs::path& root) {
  std::error_code ec;
  if (!fs::is_directory(root, ec)) return fail(Errc::IoFailure, "content directory not found: {}", root.string());
  ContentLibrary library;
  for (const auto& [folder, isMission] : {std::pair{"missions", true}, std::pair{"weapons", false}}) {
    auto files = cfgFiles(root / folder);
    if (!files) return tl::unexpected(std::move(files.error()));
    for (const fs::path& path : *files) {
      auto text = readFile(path);
      if (!text) return tl::unexpected(std::move(text.error()));
      const std::string id = path.stem().string();
      const std::string name = path.string();
      if (isMission) library.missions_.push_back(parseMission(id, *text, name, library.warnings_));
      else library.weapons_.push_back(parseWeapon(id, *text, name, library.warnings_));
    }
  }
  // By id, for mission() and weapon() (file-name order can differ: "a-b" < "a").
  std::sort(library.missions_.begin(), library.missions_.end(), [](const auto& a, const auto& b) { return a.id < b.id; });
  std::sort(library.weapons_.begin(), library.weapons_.end(), [](const auto& a, const auto& b) { return a.id < b.id; });
  for (const ContentWarning& w : library.warnings_) {
    log::warn(log::Category::Game, "content: {}:{}: {}", w.file, w.line, w.message);
  }
  log::info(log::Category::Game, "content: {} missions and {} weapons from {} ({} warnings)",
            library.missions_.size(), library.weapons_.size(), root.string(), library.warnings_.size());
  return library;
}

const MissionDef* ContentLibrary::mission(std::string_view id) const noexcept {
  const auto it = std::lower_bound(missions_.begin(), missions_.end(), id,
                                   [](const MissionDef& m, std::string_view key) { return m.id < key; });
  return it != missions_.end() && it->id == id ? &*it : nullptr;
}

const WeaponDef* ContentLibrary::weapon(std::string_view id) const noexcept {
  const auto it = std::lower_bound(weapons_.begin(), weapons_.end(), id,
                                   [](const WeaponDef& w, std::string_view key) { return w.id < key; });
  return it != weapons_.end() && it->id == id ? &*it : nullptr;
}

}  // namespace playground::game::erebus
