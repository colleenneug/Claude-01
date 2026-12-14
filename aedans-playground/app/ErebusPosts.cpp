// =============================================================================
//  ErebusPosts.cpp — the crew in ErebusGame: talking to them, and their
//  posts (../cpp/src/Hub.cpp, Crew.cpp): THE PAD's route and the
//  quartermasters' gear, the contract boards, the drills and conditioning
//  (upgrades), the Rook (appraisal and the black market), the shipyard.
//  The rules are game::erebus::Campaign and Posts.
// =============================================================================

#include "ErebusGame.h"
#include "ErebusAudio.h"

#include "playground/core/Log.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/game/erebus/Posts.h"
#include "playground/render/Overlay.h"

#include <algorithm>
#include <cctype>
#include <format>
#include <initializer_list>

namespace playground::app {
namespace {

namespace erebus = game::erebus;
namespace hud = render::overlay;

const glm::vec4 kAccent{0.85f, 0.95f, 1.0f, 0.95f};
const glm::vec4 kDim{0.58f, 0.64f, 0.72f, 0.85f};
const glm::vec4 kGood{0.49f, 1.0f, 0.61f, 0.95f};
const glm::vec4 kWarn{1.0f, 0.72f, 0.35f, 0.95f};

std::string upper(std::string text) {
  std::transform(text.begin(), text.end(), text.begin(), [](unsigned char c) { return static_cast<char>(std::toupper(c)); });
  return text;
}

void panel(render::OverlayList& overlay, glm::vec2 at, glm::vec2 size, glm::vec4 edge = kAccent) {
  hud::rect(overlay, at, size, {0.02f, 0.03f, 0.05f, 0.82f});
  hud::rect(overlay, at, {3.0f, size.y}, edge);
}

bool pressedAny(const platform::InputState& input, std::initializer_list<platform::Key> keys) {
  return std::any_of(keys.begin(), keys.end(), [&](platform::Key k) { return input.pressed(k); });
}

std::string rankName(const erebus::ContentLibrary& c, const std::string& id) {
  const erebus::RankDef* r = c.rank(id);
  return r != nullptr ? upper(r->name) : upper(id);
}

}  // namespace

// ------------------------------------------------------------------ talking

void ErebusGame::ui(erebus::Sfx s) {
  if (ErebusAudio* a = ErebusAudio::get(sound_)) a->play(s, 0.8f);
}

bool ErebusGame::hasPost(const erebus::CrewDef& crew) const {
  return crew.shop != erebus::CrewShop::None || !content_->bountyIds(crew.id).empty();
}

void ErebusGame::updateTalk(const platform::InputState& input) {
  using platform::Key;
  const erebus::CrewDef* crew = content_->crew(talkCrew_);
  if (crew == nullptr || input.pressed(Key::Escape)) {
    screen_ = Screen::Playing;
    window_.setCursorCaptured(true);
    return;
  }
  if (!pressedAny(input, {Key::Enter, Key::Space, Key::E})) return;
  ui(erebus::Sfx::Talk);
  if (++talkIndex_ < crew->say.size()) return;
  // Heard out: next time E goes straight to the post.
  if (!erebus::Profile::contains(heardOut_, crew->id)) heardOut_.push_back(crew->id);
  if (hasPost(*crew)) {
    openPost(*crew);
  } else {
    screen_ = Screen::Playing;
    window_.setCursorCaptured(true);
  }
}

void ErebusGame::drawTalk(render::OverlayList& overlay, glm::vec2 screen) const {
  const erebus::CrewDef* crew = content_->crew(talkCrew_);
  if (crew == nullptr || talkIndex_ >= crew->say.size()) return;
  const glm::vec4 colour{crew->colour, 1.0f};
  const f32 width = std::min(820.0f, screen.x - 48.0f), left = screen.x * 0.5f - width * 0.5f;
  const std::vector<std::string> lines = hud::wrap(upper(crew->say[talkIndex_]), 2.0f, width - 48.0f);
  const f32 height = 116.0f + 24.0f * static_cast<f32>(lines.size());
  const f32 top = screen.y - height - 60.0f;
  panel(overlay, {left, top}, {width, height}, colour);
  hud::text(overlay, crew->name, {left + 24.0f, top + 18.0f}, 3.0f, colour);
  hud::text(overlay, upper(crew->title), {left + 24.0f + hud::textWidth(crew->name, 3.0f) + 18.0f, top + 24.0f}, 2.0f, kDim);
  f32 y = top + 62.0f;
  for (const std::string& l : lines) {
    hud::text(overlay, l, {left + 24.0f, y}, 2.0f, kAccent);
    y += 24.0f;
  }
  const std::string more = talkIndex_ + 1 < crew->say.size()
                               ? std::format("ENTER  ({}/{})", talkIndex_ + 1, crew->say.size())
                               : (hasPost(*crew) ? "ENTER  -  TO THE COUNTER" : "ENTER");
  hud::text(overlay, more, {left + 24.0f, top + height - 30.0f}, 2.0f, kDim);
}

// ------------------------------------------------------------------ posts

void ErebusGame::openPost(const erebus::CrewDef& crew) {
  if (const erebus::Refusal r = erebus::counterRefusal(crew, station_, profile_, *content_); r.refused()) {
    notice(std::format("{} - {}", crew.name, r.heading), r.why);
    return;
  }
  using Shop = erebus::CrewShop;
  switch (crew.shop) {
    case Shop::Route: hubTab_ = HubTab::Route; break;
    case Shop::Gear: hubTab_ = HubTab::Gear; break;
    case Shop::Upgrades: hubTab_ = HubTab::Upgrades; break;
    case Shop::Appraisal: hubTab_ = HubTab::Appraisal; break;
    case Shop::Shipyard: hubTab_ = HubTab::Shipyard; break;
    case Shop::Contracts:
    case Shop::None: hubTab_ = HubTab::Contracts; break;
  }
  // Their service, and their board if they keep one as well.
  hubTabs_ = {hubTab_};
  // A contracts post that stocks missions runs them too (Teal's).
  if (hubTab_ == HubTab::Contracts && !erebus::routeFor(profile_, *content_, station_, crew.stock).empty() && !crew.stock.empty()) {
    hubTabs_.push_back(HubTab::Route);
  }
  if (hubTab_ != HubTab::Contracts && !content_->bountyIds(crew.id).empty()) hubTabs_.push_back(HubTab::Contracts);
  hubCrew_ = crew.id;
  hubHost_ = crew.name;
  hubTitle_ = upper(crew.serviceName.empty() ? crew.title : crew.serviceName);
  hubStock_ = crew.stock;
  hubNote_.clear();
  cursor_ = 0;
  window_.setCursorCaptured(false);
  screen_ = Screen::Hub;
  ui(erebus::Sfx::UiSelect);
}

std::vector<ErebusGame::HubLine> ErebusGame::hubLines() const {
  std::vector<HubLine> out;
  const erebus::ContentLibrary& c = *content_;
  switch (hubTab_) {
    case HubTab::Route: {
      using S = erebus::RouteEntry::Status;
      for (const erebus::RouteEntry& e : erebus::routeFor(profile_, c, station_, hubStock_)) {
        const char* status = e.side ? (e.status == S::Done ? "DONE - AGAIN" : e.status == S::Next ? "OPEN" : "AFTER THE CAMPAIGN")
                             : e.status == S::Done ? "DONE"
                             : e.status == S::Next ? "NEXT"
                                                   : "LOCKED";
        const std::string label = e.side ? (e.mission->mode == "pvp" ? "PVP" : e.mission->mode == "tuning" ? "TEAM"
                                            : e.mission->mode == "world" ? "WORLD" : "SIDE")
                                         : std::format("{:>2}", e.mission->campaignIndex);
        out.push_back({.left = std::format("{:<5} {}", label, e.mission->name),
                       .right = e.playable ? std::string(status) : std::format("{} - NOT PORTED", status),
                       .detail = upper(e.mission->brief),
                       .colour = !erebus::canLaunch(e) ? kDim : e.status == S::Next ? kGood : kAccent});
      }
      break;
    }
    case HubTab::Gear:
      for (const erebus::GearEntry& e : erebus::gearFor(profile_, c, hubStock_)) {
        out.push_back({.left = upper(e.weapon->name),
                       .right = e.equipped ? "EQUIPPED" : e.owned ? "OWNED" : std::format("{} CHITS", e.weapon->cost),
                       .detail = upper(e.weapon->blurb),
                       .colour = e.equipped ? kGood : e.owned ? kAccent : e.affordable ? kWarn : kDim});
      }
      break;
    case HubTab::Contracts:
      for (const std::string& id : c.bountyIds(hubCrew_)) {
        const erebus::BountyDef& b = *c.bounty(id);
        using S = erebus::BountyStatus;
        const S status = erebus::bountyStatus(profile_, c, id);
        std::string right;
        glm::vec4 colour = kAccent;
        switch (status) {
          case S::Ready: right = "READY - TURN IN"; colour = kGood; break;
          case S::Active: right = std::format("{} / {}", erebus::bountyProgress(profile_, id), b.count); break;
          case S::Available: right = "TAKE"; colour = kWarn; break;
          case S::RankLocked: right = rankName(c, b.rankRequired); colour = kDim; break;
          case S::Done: right = "PAID"; colour = kDim; break;
        }
        std::string reward = std::format("{} X {}  -  {} CHITS, {} XP", b.count, erebus::bountyGoalLabel(b, c),
                                         b.rewardChits, b.rewardXp);
        out.push_back({.left = upper(b.name), .right = right, .detail = upper(b.blurb) + "  -  " + reward, .colour = colour});
      }
      break;
    case HubTab::Upgrades:
      for (const std::string& id : c.upgradeIds(hubCrew_)) {
        const erebus::UpgradeDef& u = *c.upgrade(id);
        using S = erebus::UpgradeStatus;
        const S status = erebus::upgradeStatus(profile_, c, id);
        std::string right;
        glm::vec4 colour = kWarn;
        switch (status) {
          case S::Owned: right = "OWNED"; colour = kGood; break;
          case S::Affordable: right = std::format("{} CHITS", u.cost); break;
          case S::TooPoor: right = std::format("{} CHITS", u.cost); colour = kDim; break;
          case S::RankLocked: right = rankName(c, u.rankRequired); colour = kDim; break;
          case S::NeedsPrior: right = "AFTER THE ONE BEFORE"; colour = kDim; break;
        }
        out.push_back({.left = upper(u.name), .right = right,
                       .detail = erebus::upgradeEffectLabel(u) + "  -  " + upper(u.blurb), .colour = colour});
      }
      break;
    case HubTab::Appraisal:
      for (const erebus::Appraisal& a : erebus::appraisable(profile_, c)) {
        out.push_back({.left = "SELL  " + upper(a.name), .right = std::format("+{} CHITS", a.value),
                       .detail = "HALF WHAT YOU PAID. NOT WHAT YOU WEAR OR CARRY.", .colour = kAccent});
      }
      for (const std::string& id : erebus::blackMarket(c)) {
        const erebus::WeaponDef& w = *c.weapon(id);
        const bool owned = profile_.ownsWeapon(id);
        out.push_back({.left = "BUY   " + upper(w.name), .right = owned ? "OWNED" : std::format("{} CHITS", w.cost),
                       .detail = upper(w.blurb),
                       .colour = owned ? kDim : profile_.chits >= w.cost ? kWarn : kDim});
      }
      break;
    case HubTab::Shipyard:
      for (const std::string& id : c.shipIds()) {
        const erebus::ShipDef& d = *c.ship(id);
        using S = erebus::ShipStatus;
        const S status = erebus::shipStatus(profile_, c, id);
        std::string right;
        glm::vec4 colour = kWarn;
        switch (status) {
          case S::Flying: right = "FLYING"; colour = kGood; break;
          case S::Owned: right = "OWNED - FLY IT"; colour = kAccent; break;
          case S::Affordable: right = std::format("{} CHITS", d.cost); break;
          case S::TooPoor: right = std::format("{} CHITS", d.cost); colour = kDim; break;
          case S::RankLocked: right = rankName(c, d.rankRequired); colour = kDim; break;
          case S::NotRated: right = "AFTER THE CAMPAIGN"; colour = kDim; break;
        }
        out.push_back({.left = upper(d.name), .right = right,
                       .detail = std::format("{}  -  SPEED {:.0f}, REACH {:.0f}", upper(d.blurb), d.speed, d.reach),
                       .colour = colour});
      }
      break;
  }
  return out;
}

void ErebusGame::activateHubLine(usize index) {
  const erebus::ContentLibrary& c = *content_;
  std::string note;
  switch (hubTab_) {
    case HubTab::Route: {
      const erebus::RouteEntry entry = erebus::routeFor(profile_, c, station_, hubStock_)[index];
      if (!erebus::canLaunch(entry)) {
        hubNote_ = entry.status == erebus::RouteEntry::Status::Locked ? "LOCKED - FINISH THE ONE BEFORE IT FIRST"
                                                                      : "THIS MISSION'S SITE IS NOT PORTED YET";
        ui(erebus::Sfx::UiDeny);
        return;
      }
      save();
      if (coop_) {  // the server takes the whole squad, us included
        coop_->requestLaunch(entry.mission->id);
        hubNote_ = "LAUNCH REQUESTED - THE SQUAD GOES TOGETHER";
        return;
      }
      launchedFromStation_ = true;  // off the flight deck: the mission ends back on it
      if (!startMission(entry.mission->id)) hubNote_ = "THE MISSION COULD NOT START - SEE THE LOG";
      return;
    }
    case HubTab::Gear: {
      const erebus::GearEntry entry = erebus::gearFor(profile_, c, hubStock_)[index];
      const std::string& id = entry.weapon->id;
      if (!entry.owned) {
        if (Status s = erebus::buyWeapon(profile_, c, id); !s) {
          hubNote_ = entry.affordable ? upper(s.error().message) : "NOT ENOUGH CHITS";
          ui(erebus::Sfx::UiDeny);
          return;
        }
        ui(erebus::Sfx::Buy);
        hubNote_ = std::format("BOUGHT - {}", upper(entry.weapon->name));
      }
      if (Status s = erebus::equipWeapon(profile_, c, id); s) {
        hubNote_ = std::format("{} - EQUIPPED", upper(entry.weapon->name));
        if (entry.owned) ui(erebus::Sfx::WeaponSwap);
      }
      break;
    }
    case HubTab::Contracts: {
      const std::string id = c.bountyIds(hubCrew_)[index];
      if (erebus::bountyStatus(profile_, c, id) == erebus::BountyStatus::Ready) {
        ui(erebus::turnInBounty(profile_, c, id, &note) ? erebus::Sfx::BountyDone : erebus::Sfx::UiDeny);
      } else {
        ui(erebus::takeBounty(profile_, c, id, &note) ? erebus::Sfx::UiSelect : erebus::Sfx::UiDeny);
      }
      std::string promoted;
      erebus::settleRank(profile_, c, &promoted);
      if (!promoted.empty()) {
        note += "  -  PROMOTED: " + upper(promoted);
        ui(erebus::Sfx::Promotion);
      }
      hubNote_ = note;
      break;
    }
    case HubTab::Upgrades:
      ui(erebus::buyUpgrade(profile_, c, c.upgradeIds(hubCrew_)[index], &note) ? erebus::Sfx::Buy : erebus::Sfx::UiDeny);
      hubNote_ = note;
      break;
    case HubTab::Appraisal: {
      const std::vector<erebus::Appraisal> selling = erebus::appraisable(profile_, c);
      if (index < selling.size()) {
        ui(erebus::sellToAppraiser(profile_, c, selling[index], &note) ? erebus::Sfx::Sell : erebus::Sfx::UiDeny);
      } else {
        const bool bought = erebus::buyWeaponOutright(profile_, c, erebus::blackMarket(c)[index - selling.size()], &note);
        ui(bought ? erebus::Sfx::Buy : erebus::Sfx::UiDeny);
      }
      hubNote_ = note;
      break;
    }
    case HubTab::Shipyard:
      ui(erebus::buyOrFlyShip(profile_, c, c.shipIds()[index], &note) ? erebus::Sfx::Buy : erebus::Sfx::UiDeny);
      hubNote_ = note;
      break;
  }
  save();
}

void ErebusGame::updateHub(const platform::InputState& input) {
  using platform::Key;
  if (pressedAny(input, {Key::Escape, Key::Q})) {
    save();
    ui(erebus::Sfx::UiBack);
    screen_ = Screen::Playing;
    window_.setCursorCaptured(true);
    return;
  }
  if (hubTabs_.size() > 1 && (input.pressed(Key::Tab) || input.pressed(Key::Left) || input.pressed(Key::Right))) {
    const auto at = std::find(hubTabs_.begin(), hubTabs_.end(), hubTab_);
    const usize i = at == hubTabs_.end() ? 0 : static_cast<usize>(at - hubTabs_.begin());
    const usize step = input.pressed(Key::Left) ? hubTabs_.size() - 1 : 1;
    hubTab_ = hubTabs_[(i + step) % hubTabs_.size()];
    ui(erebus::Sfx::UiMove);
    cursor_ = 0;
    hubNote_.clear();
  }
  const usize lines = hubLines().size();
  if (lines == 0) return;
  const auto count = static_cast<u32>(lines);
  if (input.pressed(Key::Up)) cursor_ = (cursor_ + count - 1) % count;
  if (input.pressed(Key::Down)) cursor_ = (cursor_ + 1) % count;
  if (input.pressed(Key::Up) || input.pressed(Key::Down)) ui(erebus::Sfx::UiMove);
  cursor_ = std::min(cursor_, count - 1);
  if (pressedAny(input, {Key::Enter, Key::Space})) activateHubLine(cursor_);
}

void ErebusGame::drawHub(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 width = std::min(820.0f, screen.x - 48.0f), left = screen.x * 0.5f - width * 0.5f, top = 60.0f;
  panel(overlay, {left, top}, {width, screen.y - top * 2.0f});
  hud::text(overlay, hubHost_, {left + 24.0f, top + 18.0f}, 4.0f, kAccent);
  hud::text(overlay, hubTitle_, {left + 24.0f, top + 60.0f}, 2.0f, kDim);
  const std::string chits = std::format("{} CHITS", profile_.chits);
  hud::text(overlay, chits, {left + width - 24.0f - hud::textWidth(chits, 2.0f), top + 24.0f}, 2.0f, kWarn);
  const bool padTabs = hubTabs_.size() > 1;
  if (padTabs) {
    auto name = [](HubTab t) -> std::string {
      switch (t) {
        case HubTab::Route: return "ROUTE";
        case HubTab::Gear: return "GEAR";
        case HubTab::Contracts: return "CONTRACTS";
        case HubTab::Upgrades: return "TRAINING";
        case HubTab::Appraisal: return "APPRAISAL";
        case HubTab::Shipyard: return "SHIPYARD";
      }
      return {};
    };
    std::string tabs;
    for (const HubTab t : hubTabs_) tabs += t == hubTab_ ? "[ " + name(t) + " ]   " : "  " + name(t) + "     ";
    hud::text(overlay, tabs, {left + 24.0f, top + 96.0f}, 2.0f, kAccent);
  }

  const std::vector<HubLine> lines = hubLines();
  // A window of the list round the cursor, so a long one scrolls.
  const f32 listTop = top + 136.0f, listBottom = screen.y - top - 170.0f;
  const auto visible = static_cast<usize>(std::max(1.0f, (listBottom - listTop) / 32.0f));
  usize first = 0;
  if (cursor_ >= visible) first = cursor_ + 1 - visible;
  f32 y = listTop;
  if (lines.empty()) hud::text(overlay, "NOTHING HERE FOR YOU YET", {left + 24.0f, y}, 2.0f, kDim);
  for (usize i = first; i < lines.size() && i < first + visible; ++i) {
    const HubLine& l = lines[i];
    if (i == cursor_) hud::rect(overlay, {left + 12.0f, y - 6.0f}, {width - 24.0f, 30.0f}, {0.85f, 0.95f, 1.0f, 0.1f});
    hud::text(overlay, l.left, {left + 24.0f, y}, 2.0f, l.colour);
    hud::text(overlay, l.right, {left + width - 24.0f - hud::textWidth(l.right, 2.0f), y}, 2.0f, l.colour);
    y += 32.0f;
  }
  if (cursor_ < lines.size()) {
    f32 dy = listBottom + 10.0f;
    for (const std::string& l : hud::wrap(lines[cursor_].detail, 2.0f, width - 48.0f)) {
      if (dy > screen.y - top - 90.0f) break;
      hud::text(overlay, l, {left + 24.0f, dy}, 2.0f, kDim);
      dy += 22.0f;
    }
  }
  if (!hubNote_.empty()) hud::text(overlay, hubNote_, {left + 24.0f, screen.y - top - 76.0f}, 2.0f, kWarn);
  const char* keys = padTabs ? "UP DOWN  -  ENTER  -  TAB SWITCHES  -  Q OR ESCAPE LEAVES" : "UP DOWN  -  ENTER  -  Q OR ESCAPE LEAVES";
  hud::text(overlay, keys, {left + 24.0f, screen.y - top - 40.0f}, 2.0f, kDim);
}

// ------------------------------------------------------------------ bounties

void ErebusGame::bankBounties(const erebus::MissionWorld& world, usize player) {
  const erebus::Operative& me = world.operative(player);
  erebus::MissionTally t;
  t.missionId = world.mission().id;
  t.cleared = world.complete();
  t.downs = me.downs;
  t.kills = me.kills;
  t.headshots = me.headshots;
  t.abilityUses = me.abilityUses;
  t.killsOf = me.killsOf;
  t.killsWith = me.killsWith;
  bountiesReady_ = erebus::applyTally(profile_, *content_, t);
  for (const std::string& id : bountiesReady_) {
    log::info(log::Category::Game, "bounty \"{}\" is ready to turn in", id);
  }
}

}  // namespace playground::app
