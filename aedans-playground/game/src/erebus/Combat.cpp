// =============================================================================
//  erebus/Combat.cpp — guns, Cybers and bodies that do not walk through
//  walls (erebus/Combat.h). Ported line for line from ../cpp/src.
// =============================================================================

#include "playground/game/erebus/Combat.h"

#include <algorithm>
#include <cmath>
#include <utility>

#include <glm/geometric.hpp>
#include <glm/vec2.hpp>

namespace playground::game::erebus {

// ------------------------------------------------------------- geometry

f32 rayBox(glm::vec3 origin, glm::vec3 dir, const Collider& box) noexcept {
  // The slab test: the ray is inside the box where it is inside all three
  // pairs of planes at once.
  f32 tmin = 0.0f, tmax = kNoHit;
  for (int axis = 0; axis < 3; ++axis) {
    const f32 o = origin[axis], d = dir[axis];
    const f32 lo = box.min[axis], hi = box.max[axis];
    if (std::abs(d) < 1e-8f) {
      if (o < lo || o > hi) return kNoHit;  // parallel to this slab and outside it
      continue;
    }
    const f32 inv = 1.0f / d;
    f32 t0 = (lo - o) * inv, t1 = (hi - o) * inv;
    if (t0 > t1) std::swap(t0, t1);
    tmin = std::max(tmin, t0);
    tmax = std::min(tmax, t1);
    if (tmin > tmax) return kNoHit;
  }
  return tmin;
}

f32 rayBoxes(glm::vec3 origin, glm::vec3 dir, std::span<const Collider> boxes) noexcept {
  f32 nearest = kNoHit;
  for (const Collider& c : boxes) nearest = std::min(nearest, rayBox(origin, dir, c));
  return nearest;
}

f32 raySphere(glm::vec3 origin, glm::vec3 dir, glm::vec3 centre, f32 radius) noexcept {
  const glm::vec3 oc = centre - origin;
  const f32 t = glm::dot(oc, dir);
  if (t < 0.0f) return -1.0f;
  const f32 d2 = glm::dot(oc, oc) - t * t;
  const f32 r2 = radius * radius;
  if (d2 > r2) return -1.0f;
  return t - std::sqrt(r2 - d2);
}

bool clearLine(glm::vec3 from, glm::vec3 to, std::span<const Collider> boxes) noexcept {
  const glm::vec3 d = to - from;
  const f32 length = glm::length(d);
  if (length < 1e-4f) return true;
  return rayBoxes(from, d / length, boxes) >= length;
}

bool resolveBody(std::span<const Collider> boxes, f32 floorY, glm::vec3& feet, f32 radius, f32 height) noexcept {
  // Whether the cylinder's footprint overlaps a box at all, ignoring height.
  auto overlapsXZ = [&](const Collider& c) {
    return feet.x > c.min.x - radius && feet.x < c.max.x + radius && feet.z > c.min.z - radius &&
           feet.z < c.max.z + radius;
  };
  // 1. What holds it up: the ground plane always; a box if its top is under
  // the footprint and no more than a step above the feet.
  auto findSupport = [&] {
    f32 best = floorY;
    for (const Collider& c : boxes) {
      if (c.max.y <= best || c.max.y > feet.y + kStepHeight || !overlapsXZ(c)) continue;
      best = c.max.y;
    }
    return best;
  };

  // 2. Out of anything that blocks, along the shortest way. Two passes: the
  // first can shove it into the side of a second box.
  for (int pass = 0; pass < 2; ++pass) {
    for (const Collider& c : boxes) {
      if (c.max.y <= feet.y + kStepHeight) continue;  // low enough to be floor
      if (c.min.y >= feet.y + height) continue;       // entirely overhead
      if (!overlapsXZ(c)) continue;
      const f32 pushLeft = feet.x - (c.min.x - radius), pushRight = (c.max.x + radius) - feet.x;
      const f32 pushBack = feet.z - (c.min.z - radius), pushFwd = (c.max.z + radius) - feet.z;
      const f32 minX = std::min(pushLeft, pushRight);
      const f32 minZ = std::min(pushBack, pushFwd);
      if (minX < minZ) feet.x += pushLeft < pushRight ? -minX : minX;
      else feet.z += pushBack < pushFwd ? -minZ : minZ;
    }
  }

  // 3. Settle onto whatever is under it now.
  const f32 support = findSupport();
  const bool grounded = feet.y <= support + 1e-3f;
  if (feet.y < support) feet.y = support;
  return grounded;
}

// --------------------------------------------------------------- Cybers

void Hostile::spawn(const EnemyType& enemy, glm::vec3 at, bool boss, f32 hpMult) {
  type = &enemy;
  pos = at;
  vel = glm::vec3(0.0f);
  yaw = 0.0f;
  maxHp = enemy.hp * hpMult;
  hp = maxHp;
  state = HostileState::Idle;
  // Not zero: a squad that wakes inside its own range would otherwise all
  // land a hit on the first step, together. Staggered by the spawn point.
  cooldown = enemy.attackRate * (0.75f + std::fmod(std::abs(at.x * 3.71f + at.z * 9.17f), 1.0f) * 0.9f);
  deathT = 0.0f;
  bob = 0.0f;
  hitFlash = 0.0f;
  isBoss = boss;
  bossScale = boss ? 1.35f : 1.0f;
  stuckT = 0.0f;
  stunT = 0.0f;
  swingT = diveT = slamT = wakeT = arriveT = riseT = -1.0f;
  lungeT = -1.0f;
  slamCooldown = 0.0f;
  slammed = false;
  sinceSlam = sinceAttack = 99.0f;
  buried = false;
  lift = 0.0f;
  trackPoint = at + glm::vec3(0.0f, 1.2f, 0.0f);
  avoidSide = std::fmod(std::abs(at.x * 12.9898f + at.z * 78.233f), 1.0f) < 0.5f ? 1.0f : -1.0f;
}

glm::vec3 Hostile::headCentre() const noexcept {
  return pos + glm::vec3(0.0f, type->height * 0.93f - duckDrop() + lift, 0.0f);
}
glm::vec3 Hostile::bodyCentre() const noexcept {
  return pos + glm::vec3(0.0f, type->height * 0.55f - duckDrop() + lift, 0.0f);
}
// Crouched behind cover, or down on its knees asleep: the hit spheres drop.
f32 Hostile::duckDrop() const noexcept { return std::max(crouch, slump()) * type->height * kCyber.duck; }

namespace {
f32 approach(f32 value, f32 goal, f32 step) noexcept {
  return value < goal ? std::min(goal, value + step) : std::max(goal, value - step);
}
glm::vec3 flat(glm::vec3 v) noexcept { return {v.x, 0.0f, v.z}; }
glm::vec3 flatDir(glm::vec3 v, glm::vec3 fallback) noexcept {
  v.y = 0.0f;
  const f32 l = glm::length(v);
  return l > 1e-4f ? v / l : fallback;
}
// Where a player's head is, for whether cover hides a Cyber from them.
glm::vec3 playerHead(glm::vec3 feet) noexcept { return feet + glm::vec3(0.0f, 1.55f, 0.0f); }
}  // namespace

void Hostile::walk(f32 dt, glm::vec3 heading, f32 speed, std::span<const Collider> boxes, f32 floorY) {
  if (climbing) {
    // Up the face, pressed against it: the push out of the box keeps it on
    // the face until its feet are within a step of the top, and then the
    // top is floor and the next step forward puts it up there.
    vel = heading * 0.6f + glm::vec3(0.0f, kCyber.climbSpeed, 0.0f);
    pos += vel * dt;
    resolveBody(boxes, floorY, pos, type->radius, type->height);
    if (pos.y >= climbTop - kStepHeight + 0.02f) {
      climbing = false;
      fallV = 0.0f;
    }
    stuckT = 0.0f;
    return;
  }
  glm::vec3 steer = heading;
  if (stuckT > 0.25f) steer = glm::normalize(heading + glm::vec3(-heading.z, 0.0f, heading.x) * (avoidSide * 1.3f));
  vel.x = steer.x * speed;
  vel.z = steer.z * speed;
  vel.y = 0.0f;
  const glm::vec3 before = pos;
  pos += glm::vec3(vel.x, 0.0f, vel.z) * dt;
  bool grounded = resolveBody(boxes, floorY, pos, type->radius, type->height);
  const f32 moved = glm::length(glm::vec2(pos.x - before.x, pos.z - before.z));
  stuckT = moved < speed * dt * 0.35f ? stuckT + dt : std::max(0.0f, stuckT - dt * 2.0f);
  if (!type->climbs) return;

  // Blocked by something it can get up: a box just ahead, taller than a
  // step and no taller than climbMaxTop. Up it goes, rather than round.
  if (grounded && moved < speed * dt * 0.6f) {
    const glm::vec3 probe = pos + heading * (type->radius + 0.2f);
    for (const Collider& c : boxes) {
      const f32 rise = c.max.y - pos.y;
      if (rise <= kStepHeight || rise > kCyber.climbMaxTop || c.min.y > pos.y + 0.3f) continue;
      if (probe.x < c.min.x || probe.x > c.max.x || probe.z < c.min.z || probe.z > c.max.z) continue;
      climbing = true;
      climbTop = c.max.y;
      stuckT = 0.0f;
      return;
    }
  }
  // Off an edge: it falls (only climbers ever end up above the floor).
  if (!grounded) {
    fallV -= kCyber.gravity * dt;
    pos.y += fallV * dt;
    if (resolveBody(boxes, floorY, pos, type->radius, type->height)) fallV = 0.0f;
  } else {
    fallV = 0.0f;
  }
}

bool Hostile::findCover(glm::vec3 target, std::span<const Collider> boxes, f32 floorY) {
  const f32 r = type->radius, hgt = type->height;
  const glm::vec3 eye = playerHead(target);
  const f32 standHead = hgt * 0.93f, crouchHead = hgt * (0.93f - kCyber.duck);
  // A spot it can stand on: nothing pushes it out, and it is level with it.
  auto free = [&](glm::vec3 spot) {
    glm::vec3 p = spot;
    resolveBody(boxes, floorY, p, r, hgt);
    return glm::length(p - spot) < 0.05f;
  };
  auto inRange = [&](glm::vec3 spot) { return glm::length(flat(spot - target)) <= type->attackRange * 0.92f; };
  auto sees = [&](glm::vec3 spot, f32 head) {
    return clearLine(eye, spot + glm::vec3(0.0f, head, 0.0f), boxes);
  };

  f32 best = 1e9f;
  bool found = false;
  for (const Collider& c : boxes) {
    const f32 top = c.max.y - pos.y;
    if (top < kCyber.coverMinTop || top > kCyber.coverMaxTop || c.min.y > pos.y + 0.3f) continue;
    const glm::vec3 half = (c.max - c.min) * 0.5f;
    if (half.x < 0.3f || half.z < 0.3f || half.x > 5.0f || half.z > 5.0f) continue;
    const glm::vec3 centre(c.min.x + half.x, pos.y, c.min.z + half.z);
    if (glm::length(flat(centre - pos)) > kCyber.coverSearch + std::max(half.x, half.z)) continue;
    const glm::vec3 away = flatDir(centre - target, glm::vec3(0.0f, 0.0f, 1.0f));
    const glm::vec3 across(-away.z, 0.0f, away.x);
    const f32 alongAway = std::abs(away.x) * half.x + std::abs(away.z) * half.z;
    const f32 alongAcross = std::abs(across.x) * half.x + std::abs(across.z) * half.z;
    const glm::vec3 behind = centre + away * (alongAway + r + 0.3f);

    if (top < kCyber.coverLowTop) {
      // Low: crouched, the box hides it; standing, it can shoot over.
      if (!inRange(behind) || !free(behind) || sees(behind, crouchHead) || !sees(behind, standHead)) continue;
      const f32 d = glm::length(flat(behind - pos));
      if (d < best) {
        best = d;
        found = true;
        lowCover = true;
        hideSpot = peekSpot = behind;
      }
      continue;
    }
    // Tall: hidden near one edge, it steps out past that edge to shoot.
    if (alongAcross < r + 0.2f) continue;
    for (f32 side : {1.0f, -1.0f}) {
      const glm::vec3 hide = behind + across * (side * (alongAcross - r - 0.15f));
      const glm::vec3 peek = behind + across * (side * (alongAcross + r + 0.45f));
      if (!inRange(peek) || !free(hide) || !free(peek) || sees(hide, standHead) || !sees(peek, standHead)) continue;
      const f32 d = glm::length(flat(hide - pos));
      if (d < best) {
        best = d;
        found = true;
        lowCover = false;
        hideSpot = hide;
        peekSpot = peek;
      }
    }
  }
  return found;
}

void Hostile::stepCover(f32 dt, glm::vec3 target, std::span<const Collider> boxes, f32 floorY) {
  coverRetry -= dt;
  coverClock += dt;
  auto goTo = [&](glm::vec3 spot, f32 speed) {
    const glm::vec3 to = flat(spot - pos);
    const f32 d = glm::length(to);
    if (d < 0.08f) {
      vel = glm::vec3(0.0f);
      return true;
    }
    walk(dt, to / d, std::min(speed, d / std::max(dt, 1e-4f)), boxes, floorY);
    return false;
  };
  switch (cover) {
    case CoverPhase::None:
      vel = glm::vec3(0.0f);
      if (coverRetry <= 0.0f) {
        coverRetry = kCyber.coverRetry;
        if (findCover(target, boxes, floorY)) {
          cover = CoverPhase::Moving;
          returning = false;
          coverClock = 0.0f;
        }
      }
      break;
    case CoverPhase::Moving:
      if (goTo(hideSpot, type->speed)) {
        cover = returning ? CoverPhase::None : CoverPhase::Hidden;
        returning = false;
        coverClock = 0.0f;
      } else if (coverClock > kCyber.coverMoveTimeout || stuckT > 0.6f) {
        cover = CoverPhase::None;  // could not get there: fights in the open for a while
        returning = false;
      }
      break;
    case CoverPhase::Hidden:
      goTo(hideSpot, type->speed * 0.8f);
      // Flanked (the box no longer hides it): off to find better.
      if (coverClock > 0.5f) {
        coverClock = 0.0f;
        const f32 head = type->height * (lowCover ? 0.93f - kCyber.duck : 0.93f);
        if (clearLine(playerHead(target), hideSpot + glm::vec3(0.0f, head, 0.0f), boxes)) {
          cover = CoverPhase::None;
          coverRetry = 0.0f;
          break;
        }
      }
      // Up in time to hold its aim before the shot (the Warden's beam holds longer).
      if (cooldown <= std::max(kCyber.peekLead, holdSeconds() + 0.3f)) {
        cover = CoverPhase::Peeking;
        peekFired = false;
        coverClock = 0.0f;
      }
      break;
    case CoverPhase::Peeking:
      goTo(peekSpot, 2.4f);
      if (peekFired && sinceAttack > kCyber.peekStay) {
        cover = CoverPhase::Hidden;
        coverClock = 0.0f;
      }
      break;
  }
}

// ------------------------------------------------- waking up and arriving

f32 Hostile::wakeLength() const noexcept {
  return kCyber.wakeSeconds * ((type != nullptr && (type->elite || isBoss)) ? 1.3f : 1.0f);
}

f32 Hostile::holdSeconds() const noexcept {
  if (type == nullptr) return 0.0f;
  switch (type->attack) {
    case AttackStyle::Aim: return kCyber.aimHold;
    case AttackStyle::Track: return kCyber.trackHold;
    case AttackStyle::Cannon: return kCyber.cannonHold;
    default: return 0.0f;
  }
}

bool Hostile::waking() const noexcept {
  if (buried) return true;
  if (wakeT >= 0.0f && wakeT < wakeLength()) return true;
  if (riseT >= 0.0f && riseT < kCyber.marshRiseSeconds) return true;
  return arriveT >= 0.0f && arriveT < kCyber.shipInSeconds + kCyber.dropSeconds + kCyber.landSeconds;
}

bool Hostile::shootable() const noexcept {
  if (!blocksShots() || buried) return false;
  if (arriveT >= 0.0f && arriveT < kCyber.shipInSeconds) return false;  // still in the landing ship's bay
  return riseT < 0.0f || riseT > kCyber.marshRiseSeconds * 0.35f;
}

f32 Hostile::slump() const noexcept {
  auto smooth = [](f32 x) {
    x = std::clamp(x, 0.0f, 1.0f);
    return x * x * (3.0f - 2.0f * x);
  };
  if (buried || type == nullptr || type->structure) return 0.0f;
  if (asleep()) return 1.0f;
  if (wakeT >= 0.0f) {
    // On its knees till halfway, then up by 85%.
    const f32 u = wakeT / wakeLength();
    return 1.0f - smooth((u - 0.5f) / 0.35f);
  }
  if (arriveT >= 0.0f) {
    // Down in a crouch the moment it lands, then up.
    const f32 landAt = kCyber.shipInSeconds + kCyber.dropSeconds;
    if (arriveT < landAt) return 0.25f;  // knees drawn up in the fall
    return 1.0f - smooth((arriveT - landAt - 0.15f) / (kCyber.landSeconds - 0.15f));
  }
  return 0.0f;
}

void Hostile::wake() {
  if (!asleep()) return;
  stunT = 0.0f;
  wakeT = 0.0f;
}

void Hostile::arrive() {
  arriveT = 0.0f;
  lift = kCyber.shipHeight - 1.0f;
  state = HostileState::Chase;
}

void Hostile::bury() {
  buried = true;
  stunT = kAsleep;
  lift = -type->height * 1.05f;
}

void Hostile::comeUp() {
  if (!buried) return;
  buried = false;
  stunT = 0.0f;
  riseT = 0.0f;
  state = HostileState::Chase;
}

bool Hostile::update(f32 dt, glm::vec3 target, std::span<const Collider> boxes, f32 floorY) {
  hitFlash = std::max(0.0f, hitFlash - dt * 4.0f);
  singT = std::max(0.0f, singT - dt);
  sinceAttack += dt;
  sinceSlam += dt;
  slamCooldown -= dt;
  slammed = false;
  if (state == HostileState::Gone) return false;

  // The clocks of getting up and arriving run whatever else it is doing,
  // and set where it is drawn (lift); a dive sets it below.
  auto smooth = [](f32 x) {
    x = std::clamp(x, 0.0f, 1.0f);
    return x * x * (3.0f - 2.0f * x);
  };
  bool lifted = false;
  // Under the marsh with a count to come up on (its encounter woke): up it comes.
  if (buried && stunT < 1e8f && (stunT -= dt) <= 0.0f) comeUp();
  if (wakeT >= 0.0f && (wakeT += dt) >= wakeLength()) wakeT = -1.0f;
  if (arriveT >= 0.0f) {
    arriveT += dt;
    const f32 landAt = kCyber.shipInSeconds + kCyber.dropSeconds;
    const f32 top = kCyber.shipHeight - 1.0f;
    if (arriveT < kCyber.shipInSeconds) {
      lift = top;  // still in the bay
    } else if (arriveT < landAt) {
      const f32 u = (arriveT - kCyber.shipInSeconds) / kCyber.dropSeconds;
      lift = top * (1.0f - u * u);  // falls, faster and faster
    } else {
      lift = 0.0f;
    }
    lifted = true;
    if (arriveT > std::max(landAt + kCyber.landSeconds, landAt + kCyber.shipOutSeconds)) arriveT = -1.0f;
  }
  if (buried) {
    lift = -type->height * 1.05f;
    lifted = true;
  } else if (riseT >= 0.0f) {
    riseT += dt;
    lift = -type->height * 1.05f * (1.0f - smooth(riseT / kCyber.marshRiseSeconds));
    lifted = true;
    if (riseT >= kCyber.marshRiseSeconds) {
      riseT = -1.0f;
      lift = 0.0f;
    }
  }

  // A structure stands where it was built and never attacks.
  if (type->structure) {
    bob += dt;
    vel = glm::vec3(0.0f);
    stunT = std::min(stunT, 0.0f);
    if (state == HostileState::Dying && (deathT += dt) > kDyingSeconds) state = HostileState::Gone;
    return false;
  }
  // Whatever it was doing stops: off a wall it was climbing, out of a lunge,
  // a swing, a dive or a slam.
  auto interrupt = [&] {
    lungeT = -1.0f;
    swingT = -1.0f;
    diveT = -1.0f;
    slamT = -1.0f;
    climbing = false;
    cover = CoverPhase::None;
    returning = false;
    aimHeld = 0.0f;
    if (pos.y > floorY + 1e-3f && type->climbs) {
      fallV -= kCyber.gravity * dt;
      pos.y += fallV * dt;
      if (resolveBody(boxes, floorY, pos, type->radius, type->height)) fallV = 0.0f;
    }
    if (!lifted) lift = approach(lift, 0.0f, dt * 6.0f);
  };
  if (state == HostileState::Dying) {
    interrupt();
    crouch = approach(crouch, 0.0f, dt * 2.0f);
    if (lift > 0.0f) lift = std::max(0.0f, lift - dt * 12.0f);  // shot falling off a ship: down it comes
    if ((deathT += dt) > kDyingSeconds) state = HostileState::Gone;
    return false;
  }
  // Stunned (or asleep): stands still, and its attack timer is held back so
  // the first thing it does on waking is not an instant hit. Getting up,
  // dropping in or coming up out of the marsh, the same.
  if (stunT > 0.0f || waking()) {
    if (stunT > 0.0f) stunT -= dt;
    cooldown = std::max(cooldown, 0.35f);
    vel = glm::vec3(0.0f);
    bob += dt * 0.6f;
    interrupt();
    aimRaise = approach(aimRaise, 0.0f, dt * 2.0f);
    return false;
  }

  glm::vec3 toTarget = target - pos;
  toTarget.y = 0.0f;
  const f32 dist = glm::length(toTarget);
  const glm::vec3 dir = dist > 1e-4f ? toTarget / dist : glm::vec3(0.0f, 0.0f, 1.0f);
  const AttackStyle style = type->attack;
  const bool aims = style == AttackStyle::Aim || style == AttackStyle::Track || style == AttackStyle::Cannon;
  const bool lunges = style == AttackStyle::Lunge;
  const bool swings = style == AttackStyle::Swing;
  const bool dives = style == AttackStyle::Dive;
  const bool tracks = style == AttackStyle::Track;
  const f32 engageRange = dives ? std::max(type->attackRange, kCyber.diveStart) : type->attackRange;
  aimPoint = target + glm::vec3(0.0f, 1.2f, 0.0f);
  // A ranged Cyber has to see you to shoot you. (The original let it shoot
  // through walls; that is a change here on purpose, or a Marauder parked
  // behind a house kills a player who took cover and can never be found.)
  // In cover (or on the way to it), it is where it would peek from that
  // counts: it does not give up because the crate it is walking behind
  // hides you for a moment.
  const bool inCover = cover != CoverPhase::None;
  const glm::vec3 shootFrom = (inCover ? peekSpot : pos) + glm::vec3(0.0f, type->height * 0.93f, 0.0f);
  const bool inSight = !type->ranged || clearLine(shootFrom, target + glm::vec3(0.0f, 1.2f, 0.0f), boxes);
  const bool attackReady = cooldown <= 0.0f;
  bool landed = false;
  bool diveLift = false;
  // Moves it along `step` (world metres) and out of whatever it ran into.
  auto shove = [&](glm::vec3 step) {
    const glm::vec3 p0 = pos;
    pos += step;
    resolveBody(boxes, floorY, pos, type->radius, type->height);
    vel = (pos - p0) / std::max(dt, 1e-4f);
  };

  switch (state) {
    case HostileState::Idle:
      if (dist < kAlertRadius) state = HostileState::Chase;
      break;
    case HostileState::Chase:
      if (dist <= engageRange && inSight && !climbing) {
        state = HostileState::Attack;
        coverRetry = 0.0f;  // looks for cover as soon as it is in range
        anchor = pos;
        if (tracks) {
          // The beam comes on off to one side and low, and sweeps onto you.
          trackPoint = aimPoint + glm::vec3(-dir.z, 0.0f, dir.x) * (2.5f * avoidSide) + glm::vec3(0.0f, -1.0f, 0.0f);
        }
        break;
      }
      walk(dt, dir, type->speed, boxes, floorY);
      yaw = std::atan2(dir.x, dir.z);
      break;
    case HostileState::Attack: {
      if (lunges && lunging()) {
        // Coil, dart, bite, spring back: nothing else until it is done.
        const f32 before = lungeT;
        lungeT += dt;
        const f32 dartAt = kCyber.coilSeconds, biteAt = dartAt + kCyber.dartSeconds;
        const f32 springEnd = biteAt + kCyber.springSeconds;
        yaw = std::atan2(lungeDir.x, lungeDir.z);
        if (lungeT > dartAt && before < biteAt) {
          const f32 t = std::min(lungeT, biteAt) - std::max(before, dartAt);
          shove(lungeDir * (lungeReach / kCyber.dartSeconds * t));
        } else if (lungeT > biteAt && lungeT <= springEnd) {
          shove(-lungeDir * (kCyber.springBack / kCyber.springSeconds * dt));
        } else {
          vel = glm::vec3(0.0f);
        }
        if (before < biteAt && lungeT >= biteAt) {
          // The jaws close where it is now: a target that stepped away is missed.
          bit = glm::length(flat(target - pos)) <= type->attackRange * kCyber.biteReach;
          landed = bit;
          sinceAttack = 0.0f;
          cooldown = type->attackRate;
        }
        if (lungeT > springEnd) lungeT = -1.0f;
        break;
      }
      if (swings && swinging()) {
        // Wind-up (still turning to follow you, edging in), the blow (a
        // step in, committed to its line), the follow-through (stands).
        const f32 before = swingT;
        swingT += dt;
        const f32 strikeAt = kCyber.windupSeconds, hitAt = strikeAt + kCyber.strikeSeconds;
        cooldown -= dt;
        if (swingT < strikeAt) {
          yaw = std::atan2(dir.x, dir.z);
          lungeDir = dir;
          if (dist > type->radius + 0.9f) walk(dt, dir, type->speed * 0.3f, boxes, floorY);
          else vel = glm::vec3(0.0f);
        } else if (before < hitAt) {
          const f32 t = std::min(swingT, hitAt) - std::max(before, strikeAt);
          const f32 room = std::max(0.0f, glm::dot(flat(target - pos), lungeDir) - (type->radius + 0.45f));
          shove(lungeDir * std::min(room, kCyber.swingStep / kCyber.strikeSeconds * t));
        } else {
          vel = glm::vec3(0.0f);
        }
        if (before < hitAt && swingT >= hitAt) {
          // The blow lands where you are now: a target that backed off is missed.
          swingHit = glm::length(flat(target - pos)) <= type->attackRange * kCyber.swingReach;
          landed = swingHit;
          sinceAttack = 0.0f;
          cooldown = type->attackRate;
        }
        if (swingT > hitAt + kCyber.followSeconds) swingT = -1.0f;
        break;
      }
      if (dives && diving()) {
        // Climb (backing off, nose up), swoop at where you were when it
        // committed, then carry on through and pull back up.
        const f32 before = diveT;
        diveT += dt;
        const f32 swoopAt = kCyber.riseSeconds, bottomAt = swoopAt + kCyber.swoopSeconds;
        const f32 pullEnd = bottomAt + kCyber.pullSeconds;
        diveLift = true;
        if (diveT < swoopAt) {
          yaw = std::atan2(dir.x, dir.z);
          shove(-dir * (kCyber.diveBackOff / kCyber.riseSeconds * dt));
          lift = kCyber.diveHeight * smooth(diveT / swoopAt);
        } else if (diveT < bottomAt) {
          if (before < swoopAt) {
            // Committed: the point it swoops at is where you are now.
            diveFrom = pos;
            diveAt = flat(target) + glm::vec3(0.0f, pos.y, 0.0f);
            lungeDir = flatDir(diveAt - pos, dir);
            diveAt -= lungeDir * (type->radius + 0.35f);
          }
          const f32 u = (diveT - swoopAt) / kCyber.swoopSeconds;
          const glm::vec3 goal = glm::mix(diveFrom, diveAt, u * u);
          yaw = std::atan2(lungeDir.x, lungeDir.z);
          shove(flat(goal - pos));
          lift = glm::mix(kCyber.diveHeight, -kCyber.diveLow, u * u);
        } else {
          const f32 u = std::min(1.0f, (diveT - bottomAt) / kCyber.pullSeconds);
          shove(lungeDir * (kCyber.diveOvershoot / kCyber.pullSeconds * (1.0f - u) * 2.0f * dt));
          lift = glm::mix(-kCyber.diveLow, 1.0f, smooth(u));
        }
        if (before < bottomAt && diveT >= bottomAt) {
          // At the bottom of the swoop: a target that stepped aside is missed.
          bit = glm::length(flat(target - pos)) <= type->attackRange * kCyber.diveReach;
          landed = bit;
          sinceAttack = 0.0f;
          cooldown = type->attackRate;
        }
        if (diveT > pullEnd) diveT = -1.0f;
        break;
      }
      if (slamming()) {
        // Arms up (still turning to face you), down onto the ground, fists
        // in the dirt, up again. It does not move.
        const f32 before = slamT;
        slamT += dt;
        vel = glm::vec3(0.0f);
        const f32 hitAt = kCyber.slamRaise + kCyber.slamDrop;
        if (slamT < kCyber.slamRaise) yaw = std::atan2(dir.x, dir.z);
        if (before < hitAt && slamT >= hitAt) {
          // The caller hurts everyone within slamRadius (`slammed`).
          slammed = true;
          landed = true;
          sinceSlam = 0.0f;
          slamCooldown = kCyber.slamEvery;
          cooldown = std::max(cooldown, 0.8f);
        }
        if (slamT > hitAt + kCyber.slamRecover) slamT = -1.0f;
        aimHeld = 0.0f;
        break;
      }
      yaw = std::atan2(dir.x, dir.z);
      // Up close, the Colossus would rather smash the ground than shoot.
      if (type->slams && slamCooldown <= 0.0f && dist <= kCyber.slamRange) {
        slamT = 0.0f;
        aimHeld = 0.0f;
        vel = glm::vec3(0.0f);
        break;
      }
      // In cover and you moved where it cannot see you from there: back to
      // where it last could, rather than straight at you into the crate.
      if (inCover && !returning && !inSight && dist <= type->attackRange * 1.15f) {
        cover = CoverPhase::Moving;
        returning = true;
        hideSpot = peekSpot = anchor;
        lowCover = true;
        coverClock = 0.0f;
        coverRetry = kCyber.coverRetry;
        stepCover(dt, target, boxes, floorY);
        break;
      }
      if (dist > engageRange * 1.15f || (!inSight && !(returning && cover == CoverPhase::Moving))) {
        state = HostileState::Chase;
        returning = false;
        cover = CoverPhase::None;
        aimHeld = 0.0f;
        break;
      }
      if (lunges) {
        // Edges in until it is close enough to spring.
        if (dist > type->attackRange * 0.75f) walk(dt, dir, type->speed * 0.5f, boxes, floorY);
        else vel = glm::vec3(0.0f);
      } else if (dives) {
        // Circles you between dives, keeping 3.5 to 6 m off.
        const glm::vec3 round(-dir.z * avoidSide, 0.0f, dir.x * avoidSide);
        const f32 radial = dist > kCyber.diveStart - 1.0f ? 1.0f : dist < 3.5f ? -1.0f : 0.0f;
        walk(dt, glm::normalize(round + dir * radial), type->speed * kCyber.circleSpeed, boxes, floorY);
      } else if (type->ranged && type->takesCover) {
        stepCover(dt, target, boxes, floorY);
      } else if (!type->ranged && dist > type->radius + 0.6f) {
        // A melee type keeps closing so the swing lands; a ranged one stands.
        walk(dt, dir, type->speed * 0.6f, boxes, floorY);
      } else {
        vel = glm::vec3(0.0f);
      }
      break;
    }
    default:
      break;
  }
  if (!lifted && !diveLift) lift = approach(lift, 0.0f, dt * 2.5f);

  // Up over low cover or out past tall cover's edge (the hit spheres follow).
  const bool up = cover == CoverPhase::Peeking || cover == CoverPhase::None || cover == CoverPhase::Moving ||
                  state != HostileState::Attack;
  crouch = approach(crouch, (lowCover && !up) ? 1.0f : 0.0f, dt / kCyber.crouchSeconds);
  const f32 leanGoal = (!lowCover && cover == CoverPhase::Peeking)
                           ? (glm::dot(peekSpot - hideSpot, glm::vec3(std::cos(yaw), 0.0f, -std::sin(yaw))) > 0.0f ? 1.0f : -1.0f)
                           : 0.0f;
  lean = approach(lean, leanGoal, dt / 0.3f);
  if (aims) {
    f32 raiseGoal = 0.0f;
    if (state == HostileState::Attack && !slamming()) {
      raiseGoal = cover == CoverPhase::Hidden ? 0.45f : cover == CoverPhase::Moving ? 0.3f : 1.0f;
    }
    const f32 raiseSeconds = style == AttackStyle::Track    ? kCyber.trackDeploySeconds
                             : style == AttackStyle::Cannon ? kCyber.cannonSwingSeconds
                                                            : kCyber.aimRaiseSeconds;
    aimRaise = approach(aimRaise, raiseGoal, dt / raiseSeconds);
  }
  // The beam follows you, but only so fast: keep moving and it trails you.
  if (tracks && state == HostileState::Attack && aimRaise >= 1.0f) {
    const glm::vec3 to = aimPoint - trackPoint;
    const f32 d = glm::length(to);
    const f32 step = kCyber.trackSpeed * dt;
    trackPoint = d <= step ? aimPoint : trackPoint + to / d * step;
  }

  bob += dt * (1.4f + glm::length(glm::vec2(vel.x, vel.z)) * 1.6f + (climbing ? kCyber.climbSpeed * 1.6f : 0.0f));
  const bool timedShot = !lunges && !swings && !dives;
  if (state == HostileState::Attack && timedShot && !slamming()) {
    cooldown -= dt;
    if (aims) {
      // Levelled and out in the open (or up out of cover), it holds while the
      // muzzle charges; anything else and the charge starts again.
      const bool exposed = cover == CoverPhase::None ||
                           (cover == CoverPhase::Peeking && (lowCover ? crouch < 0.1f : glm::length(flat(peekSpot - pos)) < 0.12f));
      aimHeld = (aimRaise >= 1.0f && exposed) ? aimHeld + dt : 0.0f;
      const f32 hold = holdSeconds();
      if (aimHeld < hold) cooldown = std::max(cooldown, hold - aimHeld);
    }
    if (attackReady && cooldown <= 0.0f) {
      cooldown = type->attackRate;
      sinceAttack = 0.0f;
      if (cover == CoverPhase::Peeking) peekFired = true;
      if (tracks) {
        // It fires down the beam: on you, or where you were.
        trackHit = glm::length(trackPoint - aimPoint) <= kCyber.trackHit;
        return trackHit;
      }
      return true;
    }
  } else if (state == HostileState::Attack && lunges && !lunging()) {
    cooldown -= dt;
    if (attackReady && cooldown <= 0.0f && !climbing && fallV == 0.0f) {
      lungeT = 0.0f;
      lungeDir = dir;
      // Darts to just short of the target: its front at their body.
      lungeReach = std::max(0.0f, dist - (type->radius + 0.45f));
    }
  } else if (state == HostileState::Attack && swings && !swinging()) {
    cooldown -= dt;
    // Starts the wind-up so the blow lands as the timer runs out.
    if (cooldown <= kCyber.windupSeconds + kCyber.strikeSeconds && dist <= type->attackRange * 1.05f) {
      swingT = 0.0f;
      swingHit = false;
      lungeDir = dir;
    }
  } else if (state == HostileState::Attack && dives && !diving()) {
    cooldown -= dt;
    if (cooldown <= kCyber.riseSeconds + kCyber.swoopSeconds && dist <= kCyber.diveStart) {
      diveT = 0.0f;
      diveFrom = pos;
    }
  }
  return landed;
}

bool Hostile::takeDamage(f32 amount) {
  if (!blocksShots() || buried) return false;
  // Shot in its sleep, it wakes: a sleeper killed asleep would otherwise
  // never finish dying and its room could never be cleared.
  if (asleep()) {
    stunT = 0.0f;
    wakeT = kCyber.wakeShot;  // jolted awake: no slow flicker
  }
  hp -= amount;
  hitFlash = 1.0f;
  if (hp <= 0.0f) {
    hp = 0.0f;
    state = HostileState::Dying;
    deathT = 0.0f;
    return true;
  }
  if (state == HostileState::Idle) state = HostileState::Chase;  // getting shot is alerting
  return false;
}

// ----------------------------------------------------------------- guns

namespace {
// The original's integer hash, to 0..1: the pellet pattern.
f32 hash01(u32 n) noexcept {
  n = (n ^ 61u) ^ (n >> 16);
  n *= 9u;
  n = n ^ (n >> 4);
  n *= 0x27d4eb2du;
  n = n ^ (n >> 15);
  return static_cast<f32>(n & 0xffffffu) / static_cast<f32>(0x1000000u);
}
}  // namespace

Weapon Weapon::from(const WeaponDef& def) {
  return Weapon{.def = &def,
                .magSize = std::max(1, def.magSize),
                .ammoInMag = std::max(1, def.magSize),
                .reserveAmmo = std::max(0, def.reserveAmmo),
                .damage = def.damage,
                .headshotMultiplier = def.headshotMultiplier,
                .fireInterval = def.fireInterval,
                .reloadTime = def.reloadTime,
                .pellets = std::max(1, def.pellets),
                .spread = def.spread,
                .pierce = def.pierce,
                .range = def.range,
                .projectileSpeed = def.projectileSpeed,
                .gravity = def.gravity,
                .splash = def.splash};
}

void Weapon::update(f32 dt) {
  cooldown = std::max(0.0f, cooldown - dt);
  if (!reloading) return;
  reloadT -= dt;
  if (reloadT > 0.0f) return;
  reloading = false;
  const i32 take = std::min(magSize - ammoInMag, reserveAmmo);
  ammoInMag += take;
  reserveAmmo -= take;
}

void Weapon::startReload() {
  if (reloading || ammoInMag == magSize || reserveAmmo <= 0) return;
  reloading = true;
  reloadT = reloadTime;
}

bool Weapon::launch() {
  if (!canFire()) return false;
  cooldown = fireInterval;
  --ammoInMag;
  ++shotSeed;
  return true;
}

Projectile Weapon::launchRound(glm::vec3 eye, glm::vec3 dir, u8 owner) const noexcept {
  // Out of the tube a little in front of the eye, so it does not start
  // inside the wall you are standing against.
  return Projectile{.pos = eye + dir * 0.7f - glm::vec3(0.0f, 0.08f, 0.0f),
                    .vel = dir * projectileSpeed,
                    .gravity = gravity,
                    .splash = splash,
                    .damage = damage,
                    .owner = owner,
                    .primed = primed};
}

void Weapon::fire(glm::vec3 origin, glm::vec3 dir, std::span<const Collider> boxes, std::span<const Hostile> hostiles,
                  std::vector<ShotResult>& out) {
  out.clear();
  if (!canFire()) return;
  cooldown = fireInterval;
  --ammoInMag;
  const bool wasPrimed = std::exchange(primed, false);
  const u32 seed = shotSeed++;

  const f32 wallDist = rayBoxes(origin, dir, boxes);
  const f32 reach = std::min(wallDist, range);

  // Two directions across the aim, for the spread.
  glm::vec3 up = std::abs(dir.y) > 0.99f ? glm::vec3(1.0f, 0.0f, 0.0f) : glm::vec3(0.0f, 1.0f, 0.0f);
  const glm::vec3 side = glm::normalize(glm::cross(dir, up));
  up = glm::cross(side, dir);

  struct Contact {
    i32 index;
    f32 dist;
    bool head;
  };
  std::vector<Contact> contacts;
  for (i32 p = 0; p < pellets; ++p) {
    glm::vec3 ray = dir;
    if (spread > 0.0f) {
      // Uniform over the disc: the square root keeps pellets from bunching
      // in the middle.
      const auto pu = static_cast<u32>(p);
      const f32 angle = hash01(seed * 131u + pu * 7u) * 6.2831853f;
      const f32 radius = std::sqrt(hash01(seed * 977u + pu * 31u + 17u)) * spread;
      ray = glm::normalize(dir + side * (std::cos(angle) * radius) + up * (std::sin(angle) * radius));
    }

    contacts.clear();
    for (usize i = 0; i < hostiles.size(); ++i) {
      const Hostile& h = hostiles[i];
      if (!h.shootable() || h.type == nullptr) continue;
      const f32 hd = raySphere(origin, ray, h.headCentre(), h.type->radius * 0.6f * h.bossScale);
      const f32 bd = raySphere(origin, ray, h.bodyCentre(), h.type->radius * 1.05f * h.bossScale);
      const bool head = hd >= 0.0f && (bd < 0.0f || hd <= bd);
      const f32 d = head ? hd : bd;
      if (d < 0.0f || d >= reach) continue;
      contacts.push_back({static_cast<i32>(i), d, head});
    }
    std::sort(contacts.begin(), contacts.end(), [](const Contact& a, const Contact& b) { return a.dist < b.dist; });

    const usize take = pierce ? contacts.size() : std::min<usize>(1, contacts.size());
    for (usize c = 0; c < take; ++c) {
      const Contact& hit = contacts[c];
      const bool head = hit.head || wasPrimed;
      const f32 dmg = damage * (head ? headshotMultiplier : 1.0f);
      auto existing =
          std::find_if(out.begin(), out.end(), [&](const ShotResult& r) { return r.hostileIndex == hit.index; });
      if (existing == out.end()) {
        out.push_back({.hitHostile = true,
                       .headshot = head,
                       .hostileIndex = hit.index,
                       .damage = dmg,
                       .point = origin + ray * hit.dist});
      } else {
        existing->damage += dmg;
        existing->headshot = existing->headshot || head;
      }
    }
  }

  // Nothing hit: a spark where it struck the wall, pulled back off it.
  if (out.empty() && wallDist < kNoHit * 0.1f && wallDist <= range) {
    out.push_back({.point = origin + dir * std::max(0.0f, wallDist - 0.04f)});
  }
}

bool stepProjectile(Projectile& p, f32 dt, std::span<const Collider> boxes, f32 floorY,
                    std::span<const Hostile> hostiles, glm::vec3& at, i32& direct) {
  if (p.life <= 0.0f) return false;
  // Sub-steps of at most 0.4 m, so a fast round does not pass a thin wall
  // or a small Cyber between two steps.
  const int steps = std::max(1, static_cast<int>(std::ceil(glm::length(p.vel) * dt / 0.4f)));
  const f32 h = dt / static_cast<f32>(steps);
  // A lobbed round has a proximity fuse; a straight one has to touch.
  const f32 fuse = p.gravity > 0.0f ? 0.7f : 0.12f;
  for (int s = 0; s < steps; ++s) {
    p.vel.y -= p.gravity * h;
    p.pos += p.vel * h;
    p.life -= h;
    direct = -1;
    for (usize i = 0; i < hostiles.size(); ++i) {
      const Hostile& t = hostiles[i];
      if (!t.shootable() || t.type == nullptr) continue;
      if (glm::length(t.bodyCentre() - p.pos) < t.type->radius * 1.15f * t.bossScale + fuse) {
        direct = static_cast<i32>(i);
        break;
      }
    }
    bool wall = p.pos.y <= floorY + 0.05f;
    for (const Collider& c : boxes) {
      if (wall) break;
      wall = p.pos.x > c.min.x && p.pos.x < c.max.x && p.pos.y > c.min.y && p.pos.y < c.max.y &&
             p.pos.z > c.min.z && p.pos.z < c.max.z;
    }
    if (direct >= 0 || wall || p.life <= 0.0f) {
      // Burst a little back along its path, outside what it hit.
      const f32 speed = glm::length(p.vel);
      at = p.pos - (speed > 1e-4f ? p.vel / speed : glm::vec3(0.0f)) * 0.15f;
      p.life = 0.0f;
      return true;
    }
  }
  return false;
}

std::vector<BlastHit> blast(glm::vec3 at, f32 radius, f32 damage, i32 direct, std::span<const Hostile> hostiles) {
  std::vector<BlastHit> hits;
  const f32 r = std::max(0.5f, radius);
  for (usize i = 0; i < hostiles.size(); ++i) {
    const Hostile& h = hostiles[i];
    if (!h.shootable() || h.type == nullptr) continue;
    const bool struck = static_cast<i32>(i) == direct;
    const f32 d = glm::length(h.bodyCentre() - at) - h.type->radius * h.bossScale;
    if (!struck && d > r) continue;
    const f32 k = struck ? 1.0f : 1.0f - 0.6f * std::clamp(d / r, 0.0f, 1.0f);
    hits.push_back({static_cast<i32>(i), damage * k});
  }
  return hits;
}

}  // namespace playground::game::erebus
