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
  avoidSide = std::fmod(std::abs(at.x * 12.9898f + at.z * 78.233f), 1.0f) < 0.5f ? 1.0f : -1.0f;
}

glm::vec3 Hostile::headCentre() const noexcept { return pos + glm::vec3(0.0f, type->height * 0.93f, 0.0f); }
glm::vec3 Hostile::bodyCentre() const noexcept { return pos + glm::vec3(0.0f, type->height * 0.55f, 0.0f); }

bool Hostile::update(f32 dt, glm::vec3 target, std::span<const Collider> boxes, f32 floorY) {
  hitFlash = std::max(0.0f, hitFlash - dt * 4.0f);
  singT = std::max(0.0f, singT - dt);
  if (state == HostileState::Gone) return false;

  // A structure stands where it was built and never attacks.
  if (type->structure) {
    bob += dt;
    vel = glm::vec3(0.0f);
    stunT = std::min(stunT, 0.0f);
    if (state == HostileState::Dying && (deathT += dt) > kDyingSeconds) state = HostileState::Gone;
    return false;
  }
  if (state == HostileState::Dying) {
    if ((deathT += dt) > kDyingSeconds) state = HostileState::Gone;
    return false;
  }
  // Stunned (or asleep): stands still, and its attack timer is held back so
  // the first thing it does on waking is not an instant hit.
  if (stunT > 0.0f) {
    stunT -= dt;
    cooldown = std::max(cooldown, 0.35f);
    vel = glm::vec3(0.0f);
    bob += dt * 0.6f;
    return false;
  }

  glm::vec3 toTarget = target - pos;
  toTarget.y = 0.0f;
  const f32 dist = glm::length(toTarget);
  const glm::vec3 dir = dist > 1e-4f ? toTarget / dist : glm::vec3(0.0f, 0.0f, 1.0f);
  const bool attackReady = cooldown <= 0.0f;
  // A ranged Cyber has to see you to shoot you. (The original let it shoot
  // through walls; that is a change here on purpose, or a Marauder parked
  // behind a house kills a player who took cover and can never be found.)
  const bool inSight =
      !type->ranged || clearLine(headCentre(), target + glm::vec3(0.0f, 1.2f, 0.0f), boxes);

  // Walks along `dir` at `speed`, sidestepping once stuck; tracks progress.
  auto walk = [&](f32 speed) {
    glm::vec3 steer = dir;
    if (stuckT > 0.25f) steer = glm::normalize(dir + glm::vec3(-dir.z, 0.0f, dir.x) * (avoidSide * 1.3f));
    vel.x = steer.x * speed;
    vel.z = steer.z * speed;
    const glm::vec3 before = pos;
    pos += vel * dt;
    resolveBody(boxes, floorY, pos, type->radius, type->height);
    const f32 moved = glm::length(glm::vec2(pos.x - before.x, pos.z - before.z));
    stuckT = moved < speed * dt * 0.35f ? stuckT + dt : std::max(0.0f, stuckT - dt * 2.0f);
  };

  switch (state) {
    case HostileState::Idle:
      if (dist < kAlertRadius) state = HostileState::Chase;
      break;
    case HostileState::Chase:
      if (dist <= type->attackRange && inSight) {
        state = HostileState::Attack;
        break;
      }
      walk(type->speed);
      yaw = std::atan2(dir.x, dir.z);
      break;
    case HostileState::Attack:
      yaw = std::atan2(dir.x, dir.z);
      if (dist > type->attackRange * 1.15f || !inSight) {
        state = HostileState::Chase;
        break;
      }
      // A melee type keeps closing so the swing lands; a ranged one stands.
      if (!type->ranged && dist > type->radius + 0.6f) walk(type->speed * 0.6f);
      else vel = glm::vec3(0.0f);
      break;
    default:
      break;
  }

  bob += dt * (1.4f + glm::length(glm::vec2(vel.x, vel.z)) * 1.6f);
  if (state == HostileState::Attack) {
    cooldown -= dt;
    if (attackReady && cooldown <= 0.0f) {
      cooldown = type->attackRate;
      return true;
    }
  }
  return false;
}

bool Hostile::takeDamage(f32 amount) {
  if (!blocksShots()) return false;
  // Shot in its sleep, it wakes: a sleeper killed asleep would otherwise
  // never finish dying and its room could never be cleared.
  if (asleep()) stunT = 0.0f;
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
      if (!h.blocksShots() || h.type == nullptr) continue;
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
      if (!t.blocksShots() || t.type == nullptr) continue;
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
    if (!h.blocksShots() || h.type == nullptr) continue;
    const bool struck = static_cast<i32>(i) == direct;
    const f32 d = glm::length(h.bodyCentre() - at) - h.type->radius * h.bossScale;
    if (!struck && d > r) continue;
    const f32 k = struck ? 1.0f : 1.0f - 0.6f * std::clamp(d / r, 0.0f, 1.0f);
    hits.push_back({static_cast<i32>(i), damage * k});
  }
  return hits;
}

}  // namespace playground::game::erebus
