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

// Hud::drawStation's conversation: along the bottom, where a subtitle goes,
// in the speaker's colour.
void ErebusGame::drawTalk(render::OverlayList& overlay, glm::vec2 screen) const {
  const erebus::CrewDef* crew = content_->crew(talkCrew_);
  if (crew == nullptr || talkIndex_ >= crew->say.size()) return;
  const glm::vec4 dim{0.58f, 0.64f, 0.72f, 0.85f};
  const glm::vec4 col{crew->colour, 0.98f};
  const f32 boxTop = screen.y - 214.0f;
  hud::rect(overlay, {48.0f, boxTop}, {screen.x - 96.0f, 132.0f}, {0.04f, 0.05f, 0.07f, 0.86f});
  hud::rect(overlay, {48.0f, boxTop}, {4.0f, 132.0f}, col);
  const std::string name = upper(crew->name);
  hud::text(overlay, name, {72.0f, boxTop + 18.0f}, 2.6f, col);
  if (!crew->title.empty()) {
    hud::text(overlay, upper(crew->title), {72.0f + hud::textWidth(name, 2.6f) + 18.0f, boxTop + 24.0f}, 1.6f, dim);
  }
  f32 y = boxTop + 58.0f;
  for (const std::string& l : hud::wrap(upper(crew->say[talkIndex_]), 2.0f, screen.x - 192.0f)) {
    hud::text(overlay, l, {72.0f, y}, 2.0f, {0.90f, 0.94f, 1.0f, 0.97f});
    y += 24.0f;
  }
  const std::string count = std::format("{} / {}", talkIndex_ + 1, crew->say.size());
  hud::text(overlay, count, {screen.x - 72.0f - hud::textWidth(count, 1.6f), boxTop + 20.0f}, 1.6f, dim);
  const std::string more = talkIndex_ + 1 < crew->say.size() ? "E CONTINUE   ESC LEAVE"
                           : hasPost(*crew)                  ? "E TO THE DESK   ESC LEAVE"
                                                             : "E LEAVE";
  hud::text(overlay, more, {screen.x - 72.0f - hud::textWidth(more, 1.7f), boxTop + 104.0f}, 1.7f, col);
  hud::textCentred(overlay, "E CONTINUE   ESC LEAVE", screen.x * 0.5f, screen.y - 40.0f, 1.9f, dim);
}

// ------------------------------------------------------------------ posts

void ErebusGame::openPost(const erebus::CrewDef& crew) {
  // A counter that will not serve you yet still opens, saying why where its
  // stock would be (Hud::drawPost); the board beside it still works.
  hubRefusal_ = erebus::counterRefusal(crew, station_, profile_, *content_);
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

// Hud::drawPost's colours.
namespace {
const glm::vec4 kPostDim{0.58f, 0.64f, 0.72f, 0.9f};
const glm::vec4 kPostBright{0.90f, 0.95f, 1.0f, 0.98f};
const glm::vec4 kPostGold{0.95f, 0.85f, 0.35f, 0.98f};
const glm::vec4 kPostGreen{0.45f, 0.95f, 0.60f, 0.98f};
const glm::vec4 kPostBlue{0.45f, 0.70f, 1.00f, 0.95f};
const glm::vec4 kPostGrey{0.55f, 0.58f, 0.62f, 0.85f};
const glm::vec4 kPostViolet{0.72f, 0.60f, 0.95f, 0.95f};
const glm::vec4 kPostRed{0.85f, 0.35f, 0.32f, 0.9f};
glm::vec4 faded(glm::vec4 c) { return {c.r, c.g, c.b, c.a * 0.75f}; }
}  // namespace

// The tab a refusal stands on: the post's service (a contracts post that
// also runs missions refuses the missions, not its board).
ErebusGame::HubTab ErebusGame::refusedTab() const {
  if (hubTabs_.empty()) return HubTab::Contracts;
  return hubTabs_.front() == HubTab::Contracts && hubTabs_.size() > 1 ? hubTabs_[1] : hubTabs_.front();
}

std::vector<ErebusGame::HubLine> ErebusGame::hubLines() const {
  std::vector<HubLine> out;
  const erebus::ContentLibrary& c = *content_;
  if (hubRefusal_.refused() && hubTab_ == refusedTab()) return out;
  switch (hubTab_) {
    case HubTab::Route: {
      using S = erebus::RouteEntry::Status;
      for (const erebus::RouteEntry& e : erebus::routeFor(profile_, c, station_, hubStock_)) {
        std::string tag = e.side ? (e.status == S::Done ? "DONE - AGAIN" : e.status == S::Next ? "OPEN" : "AFTER THE CAMPAIGN")
                          : e.status == S::Done ? "DONE"
                          : e.status == S::Next ? "OPEN"
                                                : "LOCKED";
        if (!e.playable) tag += " - NOT PORTED";
        const std::string label = e.side ? (e.mission->mode == "pvp" ? "PVP" : e.mission->mode == "tuning" ? "TEAM"
                                            : e.mission->mode == "world" ? "WORLD" : "SIDE")
                                         : std::format("{:02}", e.mission->campaignIndex);
        const glm::vec4 col = !erebus::canLaunch(e) ? kPostGrey : e.status == S::Next ? kPostBright : kPostGreen;
        out.push_back({.left = std::format("{} {}", label, upper(e.mission->name)),
                       .sub = upper(e.mission->objective),
                       .right = tag,
                       .detail = e.mission->brief,
                       .colour = col,
                       .subColour = faded(col),
                       .rightColour = e.status == S::Next && erebus::canLaunch(e) ? kPostGold : faded(col)});
      }
      break;
    }
    case HubTab::Gear:
      for (const erebus::GearEntry& e : erebus::gearFor(profile_, c, hubStock_)) {
        const erebus::WeaponDef& w = *e.weapon;
        const bool rankOk = c.rankReached(w.rankRequired, profile_.xp);
        const glm::vec4 col = e.equipped || e.owned ? kPostGreen : !rankOk ? kPostGrey : e.affordable ? kPostBright : kPostRed;
        std::string tag = e.equipped ? "EQUIPPED" : e.owned ? "IN YOUR KIT" : std::format("{} CHITS", w.cost);
        glm::vec4 tagCol = e.equipped || e.owned ? kPostGreen : e.affordable ? kPostGold : kPostRed;
        if (!e.owned && !rankOk) {
          tag = rankName(c, w.rankRequired);
          tagCol = kPostViolet;
        }
        out.push_back({.left = upper(w.name),
                       .sub = std::format("{} - TIER {}", w.maker.empty() ? std::string("UNMARKED") : upper(w.maker), w.tier),
                       .right = tag,
                       .detail = w.blurb,
                       .colour = col,
                       .subColour = faded(col),
                       .rightColour = tagCol});
      }
      break;
    case HubTab::Contracts:
      for (const std::string& id : c.bountyIds(hubCrew_)) {
        const erebus::BountyDef& b = *c.bounty(id);
        using S = erebus::BountyStatus;
        const S status = erebus::bountyStatus(profile_, c, id);
        const glm::vec4 col = status == S::Ready ? kPostGold : status == S::Active ? kPostBlue
                              : status == S::Available ? kPostBright : kPostGrey;
        std::string tag;
        glm::vec4 tagCol = kPostGold;
        switch (status) {
          case S::Ready: tag = "TURN IN"; break;
          case S::Active: tag = "TAKEN"; tagCol = kPostBlue; break;
          case S::Available: tag = "TAKE"; tagCol = kPostBright; break;
          case S::RankLocked: tag = rankName(c, b.rankRequired); tagCol = kPostViolet; break;
          case S::Done: tag = "PAID"; tagCol = kPostGreen; break;
        }
        std::string pay = std::format("{} CHITS  {} XP", b.rewardChits, b.rewardXp);
        if (!b.rewardItem.empty()) pay += "  + GEAR";
        const bool going = status == S::Active || status == S::Ready;
        out.push_back({.left = upper(b.name),
                       .sub = std::format("{} {}", b.count, erebus::bountyGoalLabel(b, c)),
                       .right = tag,
                       .detail = b.blurb,
                       .pay = pay,
                       .colour = col,
                       .subColour = faded(col),
                       .rightColour = tagCol,
                       .have = going ? erebus::bountyProgress(profile_, id) : -1,
                       .need = b.count});
      }
      break;
    case HubTab::Upgrades:
      for (const std::string& id : c.upgradeIds(hubCrew_)) {
        const erebus::UpgradeDef& u = *c.upgrade(id);
        using S = erebus::UpgradeStatus;
        const S status = erebus::upgradeStatus(profile_, c, id);
        const glm::vec4 col = status == S::Owned ? kPostGreen : status == S::Affordable ? kPostBright
                              : status == S::TooPoor ? kPostRed : kPostGrey;
        std::string tag;
        glm::vec4 tagCol = kPostGold;
        switch (status) {
          case S::Owned: tag = "ON YOUR RECORD"; tagCol = kPostGreen; break;
          case S::NeedsPrior: {
            const erebus::UpgradeDef* prior = c.upgrade(u.prerequisite);
            tag = "AFTER " + upper(prior != nullptr ? prior->name : u.prerequisite);
            tagCol = kPostGrey;
            break;
          }
          case S::RankLocked: tag = rankName(c, u.rankRequired); tagCol = kPostViolet; break;
          case S::TooPoor: tag = std::format("{} CHITS", u.cost); tagCol = kPostRed; break;
          case S::Affordable: tag = std::format("{} CHITS", u.cost); break;
        }
        out.push_back({.left = upper(u.name), .sub = erebus::upgradeEffectLabel(u), .right = tag, .detail = u.blurb,
                       .colour = col, .subColour = faded(col), .rightColour = tagCol});
      }
      break;
    case HubTab::Appraisal: {
      // The black market first (the Rook selling to you), then what you can
      // sell to the Rook.
      for (const std::string& id : erebus::blackMarket(c)) {
        const erebus::WeaponDef& w = *c.weapon(id);
        const bool owned = profile_.ownsWeapon(id);
        const bool rankOk = c.rankReached(w.rankRequired, profile_.xp);
        const bool docOk = w.classRequired.empty() || w.classRequired == profile_.classId;
        const bool rich = profile_.chits >= w.cost;
        const glm::vec4 col = owned ? kPostGreen : (!rankOk || !docOk) ? kPostGrey : rich ? kPostBright : kPostRed;
        std::string tag;
        glm::vec4 tagCol = kPostGold;
        if (owned) { tag = "IN YOUR KIT"; tagCol = kPostGreen; }
        else if (!docOk) { tag = "NOT YOUR DOCTRINE"; tagCol = kPostGrey; }
        else if (!rankOk) { tag = rankName(c, w.rankRequired); tagCol = kPostViolet; }
        else { tag = std::format("BUY {} CHITS", w.cost); tagCol = rich ? kPostGold : kPostRed; }
        out.push_back({.left = upper(w.name),
                       .sub = std::format("BLACK MARKET - {} - TIER {}", w.maker.empty() ? std::string("UNMARKED") : upper(w.maker), w.tier),
                       .right = tag,
                       .detail = w.blurb.empty() ? std::string("Nobody asks where it came from. That is the price.") : w.blurb,
                       .colour = col,
                       .subColour = {0.82f, 0.62f, 1.0f, 0.8f},
                       .rightColour = tagCol});
      }
      for (const erebus::Appraisal& a : erebus::appraisable(profile_, c)) {
        const char* kind = a.kind == erebus::Appraisal::Kind::Weapon ? "SELL - WEAPON"
                           : a.kind == erebus::Appraisal::Kind::Armour ? "SELL - ARMOUR" : "SELL - SHADER";
        out.push_back({.left = upper(a.name), .sub = kind, .right = std::format("SELL FOR {} CHITS", a.value),
                       .detail = "Half what you paid. You can buy it back, at full price, from whoever sold it to you.",
                       .colour = kPostBright, .subColour = kPostDim, .rightColour = kPostGold});
      }
      break;
    }
    case HubTab::Shipyard:
      for (const std::string& id : c.shipIds()) {
        const erebus::ShipDef& d = *c.ship(id);
        using S = erebus::ShipStatus;
        const S status = erebus::shipStatus(profile_, c, id);
        const glm::vec4 col = status == S::Flying ? kPostGreen : status == S::Owned ? kPostBlue
                              : status == S::Affordable ? kPostBright : status == S::TooPoor ? kPostRed : kPostGrey;
        std::string tag;
        glm::vec4 tagCol = kPostGold;
        switch (status) {
          case S::Flying: tag = "YOUR SHIP"; tagCol = kPostGreen; break;
          case S::Owned: tag = "IN THE HANGAR"; tagCol = kPostBlue; break;
          case S::NotRated: tag = d.starter ? "ISSUED AFTER THE CAMPAIGN" : "AFTER THE CAMPAIGN"; tagCol = kPostGrey; break;
          case S::RankLocked: tag = rankName(c, d.rankRequired); tagCol = kPostViolet; break;
          case S::TooPoor: tag = std::format("{} CHITS", d.cost); tagCol = kPostRed; break;
          case S::Affordable: tag = std::format("{} CHITS", d.cost); break;
        }
        out.push_back({.left = upper(d.name),
                       .sub = std::format("{} U/S   BOOST X{:.1f}   HANDLING {:.1f}   REACH {}", static_cast<int>(std::lround(d.speed)),
                                          d.boost, d.handling, static_cast<int>(std::lround(d.reach))),
                       .right = tag, .detail = d.blurb, .colour = col, .subColour = faded(col), .rightColour = tagCol});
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
      const std::vector<std::string> market = erebus::blackMarket(c);
      if (index < market.size()) {
        ui(erebus::buyWeaponOutright(profile_, c, market[index], &note) ? erebus::Sfx::Buy : erebus::Sfx::UiDeny);
      } else {
        const std::vector<erebus::Appraisal> selling = erebus::appraisable(profile_, c);
        ui(erebus::sellToAppraiser(profile_, c, selling[index - market.size()], &note) ? erebus::Sfx::Sell : erebus::Sfx::UiDeny);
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

// Hud::drawPost: the whole screen dimmed, the host's name and title on a
// bar of their colour, chits and rank top-right, the tabs as boxes, the
// list in two-line rows with a caret and tags on the right, the selected
// row's blurb along the bottom, and the keys under it.
void ErebusGame::drawHub(render::OverlayList& overlay, glm::vec2 screen) const {
  const erebus::CrewDef* host = content_->crew(hubCrew_);
  const glm::vec4 accent(host != nullptr ? host->colour : glm::vec3(0.85f, 0.95f, 1.0f), 0.98f);
  const f32 cx = screen.x * 0.5f, left = 48.0f, right = screen.x - 48.0f;
  hud::rect(overlay, {0.0f, 0.0f}, screen, {0.02f, 0.03f, 0.05f, 0.84f});

  hud::rect(overlay, {left, 40.0f}, {6.0f, 52.0f}, accent);
  hud::text(overlay, upper(hubHost_), {left + 18.0f, 40.0f}, 4.0f, accent);
  if (host != nullptr) hud::text(overlay, upper(host->title), {left + 18.0f, 76.0f}, 1.8f, kPostDim);
  const std::string chits = std::format("{} CHITS", profile_.chits);
  hud::text(overlay, chits, {right - hud::textWidth(chits, 2.6f), 42.0f}, 2.6f, kPostGold);
  if (const i32 rank = content_->rankIndexForXp(profile_.xp); rank >= 0) {
    const std::string name = upper(content_->ranks()[static_cast<usize>(rank)].name);
    hud::text(overlay, name, {right - hud::textWidth(name, 1.9f), 72.0f}, 1.9f, {0.62f, 0.88f, 1.0f, 0.98f});
  }
  hud::rect(overlay, {left, 104.0f}, {right - left, 2.0f}, {0.35f, 0.45f, 0.55f, 0.5f});

  // The tabs: their service by its name, and the board with how many are ready.
  i32 ready = 0;
  for (const std::string& id : content_->bountyIds(hubCrew_)) {
    if (erebus::bountyStatus(profile_, *content_, id) == erebus::BountyStatus::Ready) ++ready;
  }
  {
    f32 x = left;
    for (const HubTab t : hubTabs_) {
      std::string label;
      glm::vec4 lit = accent;
      if (t == HubTab::Contracts) {
        label = ready > 0 ? std::format("BOUNTIES - {} READY", ready) : std::string("BOUNTIES");
        lit = ready > 0 ? kPostGold : kPostBright;
      } else if (t == HubTab::Route && hubTab_ != HubTab::Route && hubTabs_.front() != HubTab::Route) {
        label = "ROUTE";
      } else {
        label = hubTitle_;
      }
      const bool active = t == hubTab_;
      const f32 w = hud::textWidth(label, 2.0f) + 28.0f;
      hud::rect(overlay, {x, 116.0f}, {w, 32.0f}, active ? glm::vec4(0.12f, 0.17f, 0.24f, 0.95f) : glm::vec4(0.06f, 0.08f, 0.11f, 0.7f));
      if (active) hud::rect(overlay, {x, 146.0f}, {w, 2.0f}, lit);
      hud::text(overlay, label, {x + 14.0f, 125.0f}, 2.0f, active ? lit : glm::vec4(lit.r, lit.g, lit.b, 0.5f));
      x += w + 10.0f;
    }
  }

  const std::vector<HubLine> lines = hubLines();
  constexpr f32 kTop = 172.0f, kRowH = 46.0f;
  const auto fit = static_cast<usize>(std::max(3.0f, (screen.y - 170.0f - kTop) / kRowH));
  usize first = 0;
  if (lines.size() > fit) first = std::min(cursor_ > fit / 2 ? cursor_ - fit / 2 : 0, lines.size() - fit);
  if (lines.empty() && hubRefusal_.refused() && hubTab_ == refusedTab()) {
    hud::text(overlay, upper(hubRefusal_.heading), {left, kTop}, 2.6f, kPostRed);
    f32 ry = kTop + 34.0f;
    for (const std::string& l : hud::wrap(upper(hubRefusal_.why), 1.7f, right - left)) {
      hud::text(overlay, l, {left, ry}, 1.7f, kPostDim);
      ry += 22.0f;
    }
  } else if (lines.empty()) {
    const bool board = hubTab_ == HubTab::Contracts;
    hud::text(overlay, board ? "NOTHING ON THE BOARD" : "NOTHING HERE FOR YOU YET", {left, kTop}, 2.4f, kPostGrey);
    if (board) hud::text(overlay, "EVERYTHING THEY HAD FOR YOU HAS BEEN PAID", {left, kTop + 34.0f}, 1.7f, kPostDim);
  }
  f32 y = kTop;
  for (usize i = first; i < lines.size() && i < first + fit; ++i) {
    const HubLine& l = lines[i];
    if (i == cursor_) {
      hud::rect(overlay, {left - 6.0f, y - 8.0f}, {right - left + 12.0f, kRowH - 6.0f}, {0.16f, 0.23f, 0.32f, 0.9f});
      hud::text(overlay, ">", {left - 2.0f, y}, 2.0f, kPostBright);
    }
    hud::text(overlay, l.left, {left + 18.0f, y}, 2.0f, l.colour);
    if (!l.sub.empty()) hud::text(overlay, upper(l.sub), {left + 18.0f, y + 20.0f}, 1.5f, l.subColour);
    if (l.have >= 0 && l.need > 0) {
      const f32 bw = 160.0f, bx = cx + 40.0f;
      hud::rect(overlay, {bx, y + 6.0f}, {bw, 8.0f}, {0.12f, 0.15f, 0.20f, 0.9f});
      hud::rect(overlay, {bx, y + 6.0f}, {bw * std::clamp(static_cast<f32>(l.have) / static_cast<f32>(l.need), 0.0f, 1.0f), 8.0f}, l.colour);
      hud::text(overlay, std::format("{}/{}", l.have, l.need), {bx + bw + 10.0f, y + 4.0f}, 1.5f, l.colour);
    }
    if (l.pay.empty()) {
      hud::text(overlay, l.right, {right - hud::textWidth(l.right, 1.7f), y + 4.0f}, 1.7f, l.rightColour);
    } else {
      hud::text(overlay, l.right, {right - hud::textWidth(l.right, 1.7f), y}, 1.7f, l.rightColour);
      hud::text(overlay, l.pay, {right - hud::textWidth(l.pay, 1.4f), y + 22.0f}, 1.4f, {0.85f, 0.80f, 0.55f, 0.8f});
    }
    y += kRowH;
  }

  if (cursor_ < lines.size() && !lines[cursor_].detail.empty()) {
    hud::rect(overlay, {left, screen.y - 150.0f}, {right - left, 2.0f}, {0.35f, 0.45f, 0.55f, 0.4f});
    f32 dy = screen.y - 136.0f;
    for (const std::string& l : hud::wrap(upper(lines[cursor_].detail), 1.6f, right - left)) {
      if (dy > screen.y - 96.0f) break;
      hud::text(overlay, l, {left, dy}, 1.6f, {0.72f, 0.80f, 0.90f, 0.92f});
      dy += 20.0f;
    }
  }
  if (!hubNote_.empty()) hud::textCentred(overlay, hubNote_, cx, screen.y - 84.0f, 2.0f, {0.95f, 0.88f, 0.55f, 0.95f});
  hud::textCentred(overlay,
                   hubTabs_.size() > 1 ? "TAB OR LEFT RIGHT  SWITCH    UP DOWN  SELECT    ENTER  TAKE / TURN IN / BUY    ESC  LEAVE"
                                       : "UP DOWN  SELECT    ENTER  TAKE / TURN IN / BUY    ESC  LEAVE",
                   cx, screen.y - 44.0f, 1.7f, kPostDim);
  hud::textCentred(overlay, "BOUNTIES COUNT ACROSS EVERY MISSION YOU FLY - COME BACK HERE TO BE PAID", cx, screen.y - 22.0f,
                   1.4f, {0.62f, 0.80f, 0.95f, 0.8f});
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
