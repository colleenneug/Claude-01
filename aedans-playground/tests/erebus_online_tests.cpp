// Erebus Cradle online on this engine: the account and its gamer tag, LAN
// discovery, copies of places (12 to a copy), space with everyone's ships
// and drop beams, join friend, a full server sending players on to another,
// and the Pit and the Tuning's rules.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/game/erebus/Account.h"
#include "playground/game/erebus/Coop.h"
#include "playground/game/erebus/MissionWorld.h"
#include "playground/net/Discovery.h"

#include <chrono>
#include <filesystem>
#include <format>
#include <set>
#include <thread>

#include <glm/geometric.hpp>

using namespace playground;
using namespace playground::game::erebus;

namespace {

const ContentLibrary& library() {
  static const ContentLibrary loaded = [] {
    auto result = ContentLibrary::load(EREBUS_CONTENT_DIR);
    REQUIRE(result.has_value());
    return std::move(*result);
  }();
  return loaded;
}

std::unique_ptr<CoopServer> startServer(u32 maxPlayers = 16, std::vector<std::string> peers = {}) {
  auto server = CoopServer::start(library(), nullptr,
                                  {.port = 0, .maxPlayers = maxPlayers, .lanBeacon = false, .peers = std::move(peers)});
  REQUIRE(server.has_value());
  return std::move(*server);
}

std::unique_ptr<CoopClient> join(u16 port, std::string name, coop::Go start = {}) {
  auto client = CoopClient::connect(library(), nullptr,
                                    {.port = port, .loadout = Loadout{.name = name}, .tag = name + "#0001",
                                     .start = std::move(start)});
  REQUIRE(client.has_value());
  return std::move(*client);
}

void tick(std::span<CoopServer* const> servers, std::span<CoopClient* const> clients) {
  for (CoopServer* s : servers) {
    s->pumpNetwork(0);
    s->step();
  }
  for (CoopClient* c : clients) {
    if (c->placePending()) c->adoptPlace();
    c->step(PlayerCommand{}, false);
  }
}

template <class Done>
bool tickUntil(std::span<CoopServer* const> servers, std::span<CoopClient* const> clients, Done done, int limit = 3000) {
  for (int i = 0; i < limit; ++i) {
    if (done()) return true;
    tick(servers, clients);
    std::this_thread::sleep_for(std::chrono::microseconds(300));
  }
  return done();
}

}  // namespace

TEST_CASE("the account: a gamer tag from the record's name, friends, kept in account.dat") {
  CHECK(makeGamerTag("Ada Vance", 42) == "ADAVANCE#0042");
  CHECK(makeGamerTag("", 7) == "STRIDER#0007");
  CHECK(makeGamerTag("a very long name indeed", 12345) == "AVERYLONGNAM#2345");
  const auto folder = std::filesystem::temp_directory_path() / "erebus_online_account_test";
  std::filesystem::remove_all(folder);
  auto empty = loadAccount(folder);
  REQUIRE(empty.has_value());
  CHECK(empty->tag.empty());
  Account a{.tag = "ADA#0042"};
  CHECK(a.toggleFriend("BRAM#1234"));
  CHECK_FALSE(a.toggleFriend("ADA#0042"));  // not yourself
  CHECK(a.isFriend("BRAM#1234"));
  REQUIRE(saveAccount(folder, a).has_value());
  auto back = loadAccount(folder);
  REQUIRE(back.has_value());
  CHECK(back->tag == "ADA#0042");
  CHECK(back->friends == std::vector<std::string>{"BRAM#1234"});
  CHECK_FALSE(back->toggleFriend("BRAM#1234"));
  CHECK(back->friends.empty());
  std::filesystem::remove_all(folder);
}

TEST_CASE("LAN discovery: a server's beacon answers, and says how full it is") {
  constexpr u16 kPort = 37811;
  auto beacon = net::LanBeacon::open(kPort);
  REQUIRE(beacon.has_value());
  std::vector<net::LanServer> found;
  std::thread asker([&] {
    if (auto r = net::findLanServers(kPort, 500)) found = std::move(*r);
  });
  for (int i = 0; i < 100; ++i) {
    (*beacon)->poll({.name = "TEST GAME", .gamePort = 27999, .players = 3, .capacity = 16});
    std::this_thread::sleep_for(std::chrono::milliseconds(5));
  }
  asker.join();
  REQUIRE_FALSE(found.empty());
  CHECK(found.front().info.name == "TEST GAME");
  CHECK(found.front().info.gamePort == 27999);
  CHECK(found.front().info.players == 3);
  CHECK(found.front().info.capacity == 16);
}

TEST_CASE("copies of a place: twelve to a copy, the thirteenth opens another") {
  auto server = startServer(16);
  std::vector<std::unique_ptr<CoopClient>> owned;
  std::vector<CoopClient*> clients;
  for (int i = 0; i < 13; ++i) {
    owned.push_back(join(server->port(), std::format("P{}", i)));
    clients.push_back(owned.back().get());
  }
  CoopServer* servers[] = {server.get()};
  REQUIRE(tickUntil(servers, clients, [&] {
    return std::all_of(clients.begin(), clients.end(), [](CoopClient* c) { return c->world() != nullptr; });
  }));
  std::set<u32> copies;
  for (CoopClient* c : clients) {
    CHECK(c->place().id == "kourou");
    copies.insert(c->place().instance);
  }
  CHECK(copies.size() == 2);
  usize inFirst = 0;
  for (CoopClient* c : clients) inFirst += c->place().instance == clients.front()->place().instance ? 1 : 0;
  CHECK(inFirst == coop::kMaxPlayers);
}

TEST_CASE("space: everyone sees everyone's ship; a drop to a planet is a beam; join friend") {
  auto server = startServer();
  auto a = join(server->port(), "ADA", {.where = coop::Go::Where::Space});
  auto b = join(server->port(), "BRAM", {.where = coop::Go::Where::Space});
  CoopServer* servers[] = {server.get()};
  CoopClient* clients[] = {a.get(), b.get()};
  REQUIRE(tickUntil(servers, clients, [&] { return a->inSpace() && b->inSpace(); }));
  REQUIRE(tickUntil(servers, clients, [&] {
    a->sendShip({.pos = {100.0f, 0.0f, 0.0f}, .yaw = 0.5f, .shipId = "kite"});
    b->sendShip({.pos = {0.0f, 50.0f, 0.0f}, .yaw = 1.0f, .shipId = "heron"});
    return !a->ships().empty() && !b->ships().empty() && a->ships().front().shipId == "heron" &&
           b->ships().front().shipId == "kite";
  }));
  CHECK(a->ships().front().tag == "BRAM#0001");
  CHECK(a->ships().front().shipId == "heron");
  CHECK(glm::length(a->ships().front().pos - glm::vec3(0.0f, 50.0f, 0.0f)) < 1e-3f);

  // B drops to Glacius's open world: A, still in space, sees the beam.
  b->requestGo({.where = coop::Go::Where::Mission, .id = "glacius_world", .fromBody = "glacius"});
  std::vector<coop::Beam> beams;
  REQUIRE(tickUntil(servers, clients, [&] {
    for (coop::Beam& x : a->takeBeams()) beams.push_back(x);
    return !beams.empty() && b->world() != nullptr && !b->inSpace();
  }));
  CHECK(beams.front().tag == "BRAM#0001");
  CHECK(beams.front().body == "glacius");
  CHECK(b->place().id == "glacius_world");
  CHECK(b->world()->site().openWorld);

  // A joins their friend: down into the same copy of the world.
  REQUIRE(tickUntil(servers, clients, [&] { return a->roster().players.size() == 2; }));
  a->squad(coop::SquadAction::Act::JoinFriend, "BRAM#0001");
  REQUIRE(tickUntil(servers, clients, [&] { return a->world() != nullptr && a->place().id == "glacius_world"; }));
  CHECK(a->place().instance == b->place().instance);
  // ...and the roster says where everyone is.
  REQUIRE(tickUntil(servers, clients, [&] {
    return std::all_of(a->roster().players.begin(), a->roster().players.end(),
                       [](const coop::RosterEntry& e) { return !e.inSpace; });
  }));
}

TEST_CASE("a full server sends the next player on to another (multiple servers)") {
  auto second = startServer(4);
  auto first = startServer(1, {std::format("127.0.0.1:{}", second->port())});
  auto a = join(first->port(), "ADA");
  auto b = join(first->port(), "BRAM");
  CoopServer* servers[] = {first.get(), second.get()};
  CoopClient* clients[] = {a.get(), b.get()};
  REQUIRE(tickUntil(servers, clients, [&] { return a->world() != nullptr && b->world() != nullptr; }));
  CHECK(first->playerCount() == 1);
  CHECK(second->playerCount() == 1);
  CHECK(b->serverPort() == second->port());
  CHECK(b->state() == CoopState::Playing);
}

TEST_CASE("the Pit: Striders down each other, three seconds down, first to the limit wins") {
  const MissionDef* pit = library().mission("the_pit");
  REQUIRE(pit != nullptr);
  REQUIRE(pit->mode == "pvp");
  MissionDef quick = *pit;
  quick.scoreLimit = 2;
  auto made = MissionWorld::create(quick, library(), nullptr,
                                   std::vector<Loadout>{Loadout{.name = "ADA"}, Loadout{.name = "BRAM"}});
  REQUIRE(made.has_value());
  MissionWorld& w = **made;
  w.start();
  w.skipCutscene();
  CHECK(w.pvp());
  CHECK(w.hostiles().empty());
  i32 downs = 0;
  for (int round = 0; round < 400 && !w.complete(); ++round) {
    // ADA stands at one end and BRAM at the other; ADA aims at BRAM's chest.
    if (w.operative(1).up()) {
      w.teleport({0.0f, 0.0f, -6.0f}, 0);
      w.teleport({0.0f, 0.0f, 6.0f}, 1);
    }
    const glm::vec3 to = w.operative(1).feet + glm::vec3(0.0f, 1.2f, 0.0f) - w.operative(0).eye();
    const f32 yaw = std::atan2(to.z, to.x), pitch = std::asin(glm::normalize(to).y);
    PlayerCommand shoot{.yaw = yaw, .pitch = pitch, .fire = (round % 2) == 0};
    const PlayerCommand none{};
    const PlayerCommand both[] = {shoot, none};
    const bool wasUp = w.operative(1).up();
    for (int t = 0; t < 12; ++t) w.step(1.0f / 120.0f, both);
    if (wasUp && !w.operative(1).up()) ++downs;
  }
  CHECK(downs >= 2);
  CHECK(w.operative(0).kills >= 2);
  CHECK(w.complete());
  CHECK(w.winner() == "ADA");
  CHECK_FALSE(w.failed());
}

TEST_CASE("the Tuning: a Cyber's notes, banked at the tap; alone, the limit ends it") {
  const MissionDef* def = library().mission("the_tuning");
  REQUIRE(def != nullptr);
  MissionDef quick = *def;
  quick.scoreLimit = 3;
  auto made = MissionWorld::create(quick, library());
  REQUIRE(made.has_value());
  MissionWorld& w = **made;
  w.start();
  w.skipCutscene();
  REQUIRE(w.tuning());
  REQUIRE_FALSE(w.hostiles().empty());
  for (usize i = 0; i < w.hostiles().size() && w.operative(0).notes < 3; ++i) w.hurtHostile(i, 1e6f);
  CHECK(w.operative(0).notes >= 3);
  w.teleport({0.0f, 0.0f, 0.0f});
  for (int t = 0; t < 30; ++t) w.step(1.0f / 120.0f, PlayerCommand{});
  CHECK(w.operative(0).notes == 0);
  CHECK(w.teamScores()[0] >= 3);
  CHECK(w.takeBanked() >= 3);
  CHECK(w.complete());
  // Screamers: sent across by the other side's big deposit.
  auto other = MissionWorld::create(*def, library());
  REQUIRE(other.has_value());
  const usize before = (*other)->hostiles().size();
  (*other)->sendScreamers(4);
  CHECK((*other)->hostiles().size() == before + 4);
}

TEST_CASE("lag compensation: a shot meets the Cyber where the player saw it, not where it has gone") {
  const MissionDef* m = library().mission("kourou_salt_pan");
  REQUIRE(m != nullptr);
  auto makeWorld = [&] {
    auto w = MissionWorld::create(*m, library());
    REQUIRE(w.has_value());
    (*w)->keepHistory(coop::kMaxRewindTicks);
    (*w)->start();
    (*w)->skipCutscene();
    return std::move(*w);
  };
  auto lagged = makeWorld();
  auto plain = makeWorld();
  // Stand near the first Cyber so they all come on.
  for (MissionWorld* w : {lagged.get(), plain.get()}) {
    const glm::vec3 nearest = w->hostiles()[0].pos;
    w->teleport({nearest.x * 0.6f, 0.0f, nearest.z * 0.6f});
  }
  // Both run the same: the Cybers come on.
  usize target = 0;
  glm::vec3 then{0.0f};
  bool moved = false;
  for (int round = 0; round < 40 && !moved; ++round) {
    for (int t = 0; t < 30; ++t) {
      lagged->step(1.0f / 120.0f, PlayerCommand{});
      plain->step(1.0f / 120.0f, PlayerCommand{});
    }
    std::vector<glm::vec3> before;
    for (const Hostile& h : lagged->hostiles()) before.push_back(h.pos + glm::vec3(0.0f, h.lift, 0.0f));  // where it was drawn
    for (int t = 0; t < 36; ++t) {
      lagged->step(1.0f / 120.0f, PlayerCommand{});
      plain->step(1.0f / 120.0f, PlayerCommand{});
    }
    // The one that has walked furthest since.
    f32 best = 0.0f;
    for (usize h = 0; h < lagged->hostiles().size() && h < before.size(); ++h) {
      if (!lagged->hostiles()[h].blocksShots()) continue;
      const f32 d = glm::length(lagged->hostiles()[h].pos - before[h]);
      if (d > best) {
        best = d;
        target = h;
        then = before[h];
      }
    }
    moved = best > 1.0f;
  }
  REQUIRE(moved);  // it has walked well clear of where it stood 36 ticks ago
  REQUIRE(lagged->operative(0).weapon() != nullptr);
  const f32 hp = lagged->hostiles()[target].hp;
  const f32 height = lagged->hostiles()[target].type->height;
  auto aimAt = [&](const MissionWorld& w) {
    const glm::vec3 to = then + glm::vec3(0.0f, height * 0.5f, 0.0f) - w.operative(0).eye();
    return PlayerCommand{.yaw = std::atan2(to.z, to.x), .pitch = std::asin(glm::normalize(to).y), .fire = true};
  };
  // Shot at where it was, 36 ticks ago: with the rewind, a hit...
  lagged->setRewind(0, 36);
  const PlayerCommand a = aimAt(*lagged);
  lagged->step(1.0f / 120.0f, a);
  CHECK(lagged->hostiles()[target].hp < hp);
  // ...without it, a miss on empty ground.
  const f32 plainHp = plain->hostiles()[target].hp;
  const PlayerCommand b = aimAt(*plain);
  plain->step(1.0f / 120.0f, b);
  CHECK(plain->hostiles()[target].hp == doctest::Approx(plainHp));
}

TEST_CASE("online, a mission can be left early: back to where you came from") {
  auto server = startServer();
  auto a = join(server->port(), "ADA", {.where = coop::Go::Where::Station, .id = "cradle"});
  CoopServer* servers[] = {server.get()};
  CoopClient* clients[] = {a.get()};
  REQUIRE(tickUntil(servers, clients, [&] { return a->world() != nullptr && a->place().id == "cradle"; }));
  a->requestLaunch("kourou_salt_pan");
  REQUIRE(tickUntil(servers, clients, [&] { return a->world() != nullptr && a->place().id == "kourou_salt_pan"; }));
  a->requestGo({.where = coop::Go::Where::Station, .id = std::string(coop::kBack)});
  REQUIRE(tickUntil(servers, clients, [&] { return a->world() != nullptr && a->place().id == "cradle"; }));
  CHECK(a->place().station);
}
