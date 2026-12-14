// =============================================================================
//  ErebusOnline.cpp — Erebus Cradle online in ErebusGame (../cpp/src's
//  main.cpp online flow): the account and its gamer tag, finding a game on
//  the LAN or hosting one, the social screen (F2: who is on and where,
//  friends, squads, join friend), the server's notices, and space with
//  everyone else's ships.
// =============================================================================

#include "ErebusAudio.h"
#include "ErebusGame.h"

#include "playground/core/Log.h"
#include "playground/net/Discovery.h"
#include "playground/render/Overlay.h"

#include <algorithm>
#include <chrono>
#include <format>
#include <random>

namespace playground::app {
namespace {

namespace erebus = game::erebus;
namespace hud = render::overlay;
using log::Category;

const glm::vec4 kAccent{0.85f, 0.95f, 1.0f, 0.95f};
const glm::vec4 kDim{0.58f, 0.64f, 0.72f, 0.85f};
const glm::vec4 kGood{0.49f, 1.0f, 0.61f, 0.95f};
const glm::vec4 kWarn{1.0f, 0.72f, 0.35f, 0.95f};

}  // namespace

void ErebusGame::toast(std::string text) {
  toasts_.push_back({.text = std::move(text), .life = 4.5f});
  if (toasts_.size() > 4) toasts_.erase(toasts_.begin());
}

// account.dat: made the first time a record goes online, from its name.
void ErebusGame::ensureAccount() {
  if (!account_.tag.empty()) return;
  std::random_device rd;
  account_.tag = erebus::makeGamerTag(profile_.name, rd() % 10000u);
  if (Status s = erebus::saveAccount(saveFolder_, account_); !s) log::warn(Category::Game, "account: {}", s.error().message);
  log::info(Category::Game, "online: your gamer tag is {}", account_.tag);
}

// A game on the LAN with room, or one of our own for others to find.
bool ErebusGame::findOrHost() {
  if (auto found = net::findLanServers(erebus::coop::kDiscoveryPort, 600); found) {
    for (const net::LanServer& s : *found) {
      if (s.info.players >= s.info.capacity) continue;
      coopAddress_ = ClientOptions{.host = s.host, .port = s.info.gamePort};
      toast(std::format("JOINING \"{}\" ON YOUR NETWORK ({} PLAYING)", s.info.name, s.info.players));
      log::info(Category::Net, "online: found \"{}\" at {}:{}", s.info.name, s.host, s.info.gamePort);
      return true;
    }
  }
  auto server = erebus::CoopServer::start(*content_, &jobs_,
                                          {.port = erebus::coop::kDefaultPort, .maxPlayers = 16,
                                           .name = account_.tag + "'S GAME"});
  if (!server) server = erebus::CoopServer::start(*content_, &jobs_, {.port = 0, .maxPlayers = 16, .name = account_.tag + "'S GAME"});
  if (!server) {
    notice("ONLINE - COULD NOT HOST", server.error().message);
    return false;
  }
  hosted_ = std::move(*server);
  coopAddress_ = ClientOptions{.host = "127.0.0.1", .port = hosted_->port()};
  toast(std::format("NOBODY FOUND - HOSTING ON PORT {}. OTHERS ON YOUR NETWORK WILL FIND YOU", hosted_->port()));
  log::info(Category::Net, "online: hosting on UDP port {}", hosted_->port());
  return true;
}

// In the ship, online: fly, tell the server where, see the others.
void ErebusGame::stepOnlineSpace(const FixedStep& step, const platform::InputState& input) {
  space_->fixedUpdate(step, input);
  coop_->sendShip({.pos = space_->flight().position(), .yaw = space_->yawRadians(), .shipId = profile_.equippedShip});
  coop_->step({}, false);
  std::vector<SpaceScene::OtherShip> others;
  for (const erebus::coop::ShipSeen& s : coop_->ships()) {
    others.push_back({.tag = s.tag, .shipId = s.shipId, .pos = s.pos, .yaw = s.yaw});
  }
  space_->setOtherShips(std::move(others));
  for (const erebus::coop::Beam& b : coop_->takeBeams()) space_->addBeam(b.body, b.tag);
  if (std::optional<Departure> d = space_->takeDeparture()) departOnline(*d);
}

// E in space, online: the server moves us (and says where in a Place).
void ErebusGame::departOnline(const Departure& d) {
  using Where = erebus::coop::Go::Where;
  switch (d.kind) {
    case Departure::Kind::Dock:
      coop_->requestGo({.where = Where::Station, .id = d.where.empty() ? "cradle" : d.where});
      break;
    case Departure::Kind::Hub:
      lastBody_ = d.bodyId;
      coop_->requestGo({.where = Where::Station, .id = d.where});
      break;
    case Departure::Kind::Land:
      lastBody_ = d.bodyId;
      launchedFromStation_ = false;
      coop_->requestGo({.where = Where::Mission, .id = d.where, .fromBody = d.bodyId});
      break;
  }
}

// ------------------------------------------------------------- social (F2)

void ErebusGame::updateSocial(const platform::InputState& input) {
  using platform::Key;
  if (!coop_ || input.pressed(Key::Escape)) {
    screen_ = Screen::Playing;
    window_.setCursorCaptured(true);
    return;
  }
  const erebus::coop::Roster& r = coop_->roster();
  std::vector<const erebus::coop::RosterEntry*> others;
  for (const erebus::coop::RosterEntry& e : r.players) {
    if (e.tag != r.you) others.push_back(&e);
  }
  // Friends who are not on this server are listed too (to see who is not).
  const auto count = static_cast<u32>(others.size());
  if (count == 0) return;
  if (input.pressed(Key::Up)) {
    socialCursor_ = (socialCursor_ + count - 1) % count;
    ui(erebus::Sfx::UiMove);
  }
  if (input.pressed(Key::Down)) {
    socialCursor_ = (socialCursor_ + 1) % count;
    ui(erebus::Sfx::UiMove);
  }
  socialCursor_ = std::min(socialCursor_, count - 1);
  const erebus::coop::RosterEntry& e = *others[socialCursor_];
  using Act = erebus::coop::SquadAction::Act;
  if (input.pressed(Key::F)) {
    const bool now = account_.toggleFriend(e.tag);
    (void)erebus::saveAccount(saveFolder_, account_);
    coop_->setFriends(account_.friends);
    toast(now ? e.tag + " ADDED TO YOUR FRIENDS" : e.tag + " REMOVED FROM YOUR FRIENDS");
    ui(erebus::Sfx::UiSelect);
  } else if (input.pressed(Key::I)) {
    coop_->squad(Act::Invite, e.tag);
    ui(erebus::Sfx::UiSelect);
  } else if (input.pressed(Key::A)) {
    if (std::find(r.invites.begin(), r.invites.end(), e.tag) != r.invites.end()) {
      coop_->squad(Act::Accept, e.tag);
      ui(erebus::Sfx::BountyDone);
    } else {
      toast(e.tag + " HAS NOT ASKED YOU");
      ui(erebus::Sfx::UiDeny);
    }
  } else if (input.pressed(Key::J)) {
    coop_->squad(Act::JoinFriend, e.tag);
    toast("JOINING " + e.tag);
    ui(erebus::Sfx::UiSelect);
    screen_ = Screen::Playing;
    window_.setCursorCaptured(true);
  } else if (input.pressed(Key::L)) {
    coop_->squad(Act::Leave, "");
    toast("YOU LEFT THE SQUAD");
    ui(erebus::Sfx::UiBack);
  }
}

void ErebusGame::drawSocial(render::OverlayList& overlay, glm::vec2 screen) const {
  const f32 width = std::min(900.0f, screen.x - 48.0f), left = screen.x * 0.5f - width * 0.5f, top = 60.0f;
  hud::rect(overlay, {left, top}, {width, screen.y - top * 2.0f}, {0.02f, 0.03f, 0.05f, 0.94f});
  hud::rect(overlay, {left, top}, {3.0f, screen.y - top * 2.0f}, kAccent);
  hud::text(overlay, "SOCIAL", {left + 24.0f, top + 18.0f}, 4.0f, kAccent);
  if (!coop_) return;
  const erebus::coop::Roster& r = coop_->roster();
  const std::string me = std::format("YOU ARE {}{}", r.you.empty() ? account_.tag : r.you,
                                     r.squad != 0 ? std::format("  -  SQUAD {}", r.squad) : std::string());
  hud::text(overlay, me, {left + 24.0f, top + 64.0f}, 2.0f, kGood);
  const std::string server = std::format("{}:{}{}", coop_->serverHost(), coop_->serverPort(), hosted_ ? "  (YOU ARE HOSTING)" : "");
  hud::text(overlay, server, {left + width - 24.0f - hud::textWidth(server, 2.0f), top + 24.0f}, 2.0f, kDim);
  f32 y = top + 110.0f;
  u32 i = 0;
  for (const erebus::coop::RosterEntry& e : r.players) {
    if (e.tag == r.you) continue;
    const bool mate = r.squad != 0 && e.squad == r.squad;
    const bool asked = std::find(r.invites.begin(), r.invites.end(), e.tag) != r.invites.end();
    const bool isFriend = account_.isFriend(e.tag);
    if (i == socialCursor_) hud::rect(overlay, {left + 12.0f, y - 6.0f}, {width - 24.0f, 30.0f}, {0.85f, 0.95f, 1.0f, 0.1f});
    hud::text(overlay, e.tag, {left + 24.0f, y}, 2.0f, mate ? kGood : isFriend ? kWarn : kAccent);
    std::string flags = std::string(isFriend ? "FRIEND  " : "") + (mate ? "SQUAD  " : "") + (asked ? "ASKED YOU  " : "");
    hud::text(overlay, flags, {left + width * 0.36f, y}, 2.0f, asked ? kGood : kDim);
    hud::text(overlay, e.where, {left + width - 24.0f - hud::textWidth(e.where, 2.0f), y}, 2.0f, kDim);
    y += 32.0f;
    ++i;
  }
  if (i == 0) hud::text(overlay, "NOBODY ELSE IS ON THIS SERVER YET", {left + 24.0f, y}, 2.0f, kDim);
  // Friends who are not here.
  y += 16.0f;
  for (const std::string& f : account_.friends) {
    const bool here = std::any_of(r.players.begin(), r.players.end(), [&](const auto& e) { return e.tag == f; });
    if (here) continue;
    hud::text(overlay, f + "  -  NOT ON THIS SERVER", {left + 24.0f, y}, 2.0f, kDim);
    y += 26.0f;
  }
  hud::text(overlay, "UP DOWN  -  F FRIEND  -  I INVITE TO SQUAD  -  A ACCEPT AN INVITE", {left + 24.0f, screen.y - top - 64.0f},
            1.7f, kDim);
  hud::text(overlay, "J JOIN THEM WHERE THEY ARE  -  L LEAVE SQUAD  -  F2 OR ESC CLOSES", {left + 24.0f, screen.y - top - 38.0f},
            1.7f, kDim);
}

void ErebusGame::drawToasts(render::OverlayList& overlay, glm::vec2 screen) const {
  f32 y = screen.y * 0.14f;
  for (const Toast& t : toasts_) {
    const f32 a = std::min(1.0f, t.life);
    const f32 w = hud::textWidth(t.text, 2.0f) + 32.0f;
    hud::rect(overlay, {screen.x * 0.5f - w * 0.5f, y - 8.0f}, {w, 32.0f}, {0.02f, 0.03f, 0.05f, 0.75f * a});
    hud::textCentred(overlay, t.text, screen.x * 0.5f, y, 2.0f, {kWarn.r, kWarn.g, kWarn.b, a});
    y += 38.0f;
  }
}

}  // namespace playground::app
