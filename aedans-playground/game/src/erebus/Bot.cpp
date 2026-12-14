// =============================================================================
//  erebus/Bot.cpp — a player made of rules (Bot.h).
// =============================================================================

#include "playground/game/erebus/Bot.h"

#include <cmath>

#include <glm/geometric.hpp>

namespace playground::game::erebus {
namespace {

PlayerCommand walkTowards(glm::vec3 from, glm::vec2 to) {
  const glm::vec2 d = to - glm::vec2(from.x, from.z);
  return {.move = {.move = {0.0f, 1.0f}, .forwardHeld = true}, .yaw = std::atan2(d.y, d.x)};
}

}  // namespace

bool MissionBot::atPad(const MissionWorld& world) const {
  const SiteTerminal* t = world.terminalInReach(player);
  return t != nullptr && t->id == "pad";
}

PlayerCommand MissionBot::think(const MissionWorld& world) {
  if (player >= world.operatives().size()) return {};
  const Operative& me = world.operative(player);
  PlayerCommand c{.yaw = me.yaw};

  if (world.site().station) {
    for (const SiteTerminal& t : world.site().terminals) {
      if (t.id != "pad") continue;
      if (atPad(world)) return c;
      return walkTowards(me.feet, {t.position.x, t.position.z});
    }
    return c;
  }

  // Something to shoot.
  const glm::vec3 eye = me.eye();
  const Hostile* target = nullptr;
  f32 best = 35.0f;
  for (const Hostile& h : world.hostiles()) {
    if (!h.blocksShots() || h.asleep()) continue;
    const f32 d = glm::length(h.bodyCentre() - eye);
    if (d < best && clearLine(eye, h.bodyCentre(), world.colliders())) {
      best = d;
      target = &h;
    }
  }
  if (target != nullptr && me.armed()) {
    const glm::vec3 to = target->bodyCentre() - eye;
    c.yaw = std::atan2(to.z, to.x);
    c.pitch = std::atan2(to.y, glm::length(glm::vec2(to.x, to.z)));
    c.fire = true;
    // Too close: back off while shooting, rather than stand in the swing.
    if (best < 4.0f) c.move = {.move = {0.0f, -1.0f}};
    if (me.active == 0 && me.filled[1]) c.select = 1;  // the bigger gun, if it has one
    return c;
  }
  // Hurt, and nothing in sight: the nearest health drop first.
  if (me.hp < me.maxHp * 0.6f) {
    for (const MissionWorld::Supply& s : world.supplies()) {
      if (s.health && glm::length(glm::vec2(s.pos.x - me.feet.x, s.pos.z - me.feet.z)) < 25.0f) {
        return walkTowards(me.feet, {s.pos.x, s.pos.z});
      }
    }
  }
  // The route, reloading on the way when the magazine is under half.
  while (leg < route.size()) {
    if (glm::length(route[leg] - glm::vec2(me.feet.x, me.feet.z)) > 0.5f) {
      PlayerCommand walk = walkTowards(me.feet, route[leg]);
      walk.reload = me.weapon() != nullptr && me.weapon()->ammoInMag < me.weapon()->magSize / 2;
      return walk;
    }
    ++leg;
  }
  // The route walked: go after whatever is still standing.
  const Hostile* nearest = nullptr;
  for (const Hostile& h : world.hostiles()) {
    if (h.blocksShots() && (nearest == nullptr || glm::length(h.pos - me.feet) < glm::length(nearest->pos - me.feet))) {
      nearest = &h;
    }
  }
  if (nearest != nullptr) return walkTowards(me.feet, {nearest->pos.x, nearest->pos.z});
  return c;
}

}  // namespace playground::game::erebus
