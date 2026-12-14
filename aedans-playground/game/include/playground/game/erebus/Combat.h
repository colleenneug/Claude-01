#pragma once
// =============================================================================
//  playground/game/erebus/Combat.h — Erebus Cradle's guns and Cybers
//  (../cpp/src/Weapon.{h,cpp}, Hostile.{h,cpp}, Level::resolve), with no
//  window and no GPU so the tests can shoot them.
//
//  THE GUN (Weapon): a magazine, a reserve, a fire interval and a reload.
//    - A hitscan round is a ray from the eye. The nearest wall (a ray-box
//      test against every solid box) is as far as it goes, and no further
//      than the gun's range.
//    - A Cyber is two spheres: a head (radius x 0.6 at 93% of its height,
//      damage x the headshot multiplier) and a body (radius x 1.05 at 55%).
//    - A shotgun fires `pellets` rays, each nudged inside a disc of radius
//      `spread` by a fixed hash of the shot number, so the same trigger
//      pull scatters the same way twice. A piercing round strikes every
//      Cyber on its line, the rest only the first.
//    - A launcher (projectileSpeed > 0) fires a Projectile instead, which
//      flies, falls under its gravity and bursts on the first Cyber, wall or
//      floor it meets, hurting everything within `splash` (less towards the
//      edge).
//
//  THE CYBER (Hostile): Idle until a player is within 40 m (or, on a site,
//  asleep until its room's trigger fires), then Chase, then Attack once in
//  range: an attack lands every `attackRate` seconds. A melee type keeps
//  closing as it swings; a ranged one stands and shoots, but only at what
//  it can see (a change from the original, where it shot through walls). If walking straight
//  at you stops making progress (a crate in the way), it sidesteps, always
//  to the same side, until it is moving again. Shot dead: Dying for 1.4 s,
//  then Gone.
//
//  Bodies move with resolveBody (Level::resolve): pushed out of the solid
//  boxes along the shortest way, stepping up anything up to kStepHeight.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/Site.h"

#include <span>
#include <string>
#include <vector>

#include <glm/vec3.hpp>

namespace playground::game::erebus {

// ------------------------------------------------------------- geometry

inline constexpr f32 kNoHit = 1e6f;

// Where the ray first enters the box (0 if it starts inside), or kNoHit.
[[nodiscard]] f32 rayBox(glm::vec3 origin, glm::vec3 dir, const Collider& box) noexcept;
// The nearest of every box, or kNoHit.
[[nodiscard]] f32 rayBoxes(glm::vec3 origin, glm::vec3 dir, std::span<const Collider> boxes) noexcept;
// Where the ray (unit `dir`) enters the sphere, or -1 for a miss or a
// sphere behind the origin.
[[nodiscard]] f32 raySphere(glm::vec3 origin, glm::vec3 dir, glm::vec3 centre, f32 radius) noexcept;
// Whether nothing solid is between two points.
[[nodiscard]] bool clearLine(glm::vec3 from, glm::vec3 to, std::span<const Collider> boxes) noexcept;

// Level::resolve: moves an upright cylinder (feet at `feet`) out of every
// solid box it overlaps and onto whatever holds it up (the ground plane at
// `floorY`, or a box top no more than kStepHeight above its feet).
// Returns whether it is standing on something.
bool resolveBody(std::span<const Collider> boxes, f32 floorY, glm::vec3& feet, f32 radius, f32 height) noexcept;

// --------------------------------------------------------------- Cybers

enum class HostileState : u8 { Idle, Chase, Attack, Dying, Gone };

struct Hostile {
  const EnemyType* type = nullptr;  // into the ContentLibrary, which outlives it
  glm::vec3 pos{0.0f}, vel{0.0f};   // feet
  f32 yaw = 0.0f;                   // atan2(dir.x, dir.z): 0 faces +z
  f32 hp = 1.0f, maxHp = 1.0f;
  HostileState state = HostileState::Idle;
  f32 cooldown = 0.0f;  // seconds to the next attack
  f32 deathT = 0.0f;
  f32 bob = 0.0f;       // animation phase
  f32 hitFlash = 0.0f;  // 1 when hit, fading
  f32 singT = 0.0f;     // a resonance tap singing its note (sequence stages), fading
  bool isBoss = false;
  f32 bossScale = 1.0f;
  // Seconds it stands still and cannot attack. Asleep is a stun with no end
  // (kAsleep): it lasts until its trigger fires or it is shot.
  f32 stunT = 0.0f;
  f32 stuckT = 0.0f;      // how long walking at you has not been getting anywhere
  f32 avoidSide = 1.0f;   // which way it sidesteps when stuck, fixed per spawn point
  std::string wakeOn;     // the trigger that wakes it ("": awake from the start)
  std::string group;      // its encounter (Site::Spawn::group), for objectives that clear one

  static constexpr f32 kAsleep = 1e9f;
  static constexpr f32 kAlertRadius = 40.0f;
  static constexpr f32 kDyingSeconds = 1.4f;

  // Hostile::spawn: full health, a first attack staggered by where it stands.
  void spawn(const EnemyType& enemy, glm::vec3 at, bool boss = false, f32 hpMult = 1.0f);
  // One step of the AI against the nearest target's feet. Returns true on
  // the step an attack lands (the caller hurts the target: type->damage).
  bool update(f32 dt, glm::vec3 target, std::span<const Collider> boxes, f32 floorY);
  // Returns true if this killed it. Wakes a sleeper; getting shot alerts.
  bool takeDamage(f32 amount);

  [[nodiscard]] bool alive() const noexcept { return state != HostileState::Gone; }
  [[nodiscard]] bool blocksShots() const noexcept { return alive() && state != HostileState::Dying; }
  [[nodiscard]] bool asleep() const noexcept { return stunT > 1e8f; }
  [[nodiscard]] glm::vec3 headCentre() const noexcept;
  [[nodiscard]] glm::vec3 bodyCentre() const noexcept;
};

// ----------------------------------------------------------------- guns

// One trigger pull's effect on one Cyber (pellets on the same one add up),
// or, with hitHostile false, where the round struck a wall.
struct ShotResult {
  bool hitHostile = false;
  bool headshot = false;
  i32 hostileIndex = -1;
  f32 damage = 0.0f;
  glm::vec3 point{0.0f};
};

// A round in flight (a launcher's).
struct Projectile {
  glm::vec3 pos{0.0f}, vel{0.0f};
  f32 gravity = 0.0f, splash = 0.0f, damage = 0.0f;
  f32 life = 6.0f;  // seconds; it bursts where it is when they run out
  u8 owner = 0;     // the player who fired it
  bool primed = false;  // a phase step's: the burst counts as a headshot, x1.5
};

// What a burst did: every Cyber it hurt, with how much.
struct BlastHit {
  i32 hostileIndex = -1;
  f32 damage = 0.0f;
};

struct Weapon {
  const WeaponDef* def = nullptr;  // into the ContentLibrary
  i32 magSize = 1, ammoInMag = 0, reserveAmmo = 0;
  f32 damage = 0.0f, headshotMultiplier = 1.0f;
  f32 fireInterval = 0.1f, reloadTime = 1.0f;
  i32 pellets = 1;
  f32 spread = 0.0f;
  bool pierce = false;
  f32 range = 200.0f;
  f32 projectileSpeed = 0.0f, gravity = 0.0f, splash = 0.0f;
  f32 cooldown = 0.0f;
  f32 reloadT = 0.0f;
  bool reloading = false;
  u32 shotSeed = 0;  // counts trigger pulls: the pellet pattern's seed
  // The Wraith's phase step leaves the next round primed: every pellet of
  // it lands as a headshot (a launcher's round bursts for 1.5x).
  bool primed = false;

  // A full magazine and reserve of `def`.
  [[nodiscard]] static Weapon from(const WeaponDef& def);

  // The fire-interval clock and the reload (which fills from the reserve).
  void update(f32 dt);
  // Starts a reload, unless one is running, the magazine is full or the
  // reserve is empty.
  void startReload();
  [[nodiscard]] bool canFire() const noexcept { return !reloading && cooldown <= 0.0f && ammoInMag > 0; }
  [[nodiscard]] bool launcher() const noexcept { return projectileSpeed > 0.0f; }

  // A hitscan trigger pull from `origin` along unit `dir`. `out` is cleared,
  // then gets one entry per Cyber hit (or one for the wall if none was).
  // Does nothing (out empty) if the gun cannot fire.
  void fire(glm::vec3 origin, glm::vec3 dir, std::span<const Collider> boxes, std::span<const Hostile> hostiles,
            std::vector<ShotResult>& out);
  // A launcher's trigger pull: spends the round and returns true, or false
  // if it cannot fire. The caller makes the Projectile (launchRound).
  bool launch();
  [[nodiscard]] Projectile launchRound(glm::vec3 eye, glm::vec3 dir, u8 owner) const noexcept;
};

// Moves a round one step (in sub-steps of at most 0.4 m). Returns true if
// it burst this step; then `at` is where, and `direct` the Cyber it struck
// (-1 for a wall, the floor or the end of its life).
bool stepProjectile(Projectile& p, f32 dt, std::span<const Collider> boxes, f32 floorY,
                    std::span<const Hostile> hostiles, glm::vec3& at, i32& direct);
// Game::explode: everything within the radius takes the round, less towards
// the edge (down to 40%); the Cyber struck takes all of it.
[[nodiscard]] std::vector<BlastHit> blast(glm::vec3 at, f32 radius, f32 damage, i32 direct,
                                          std::span<const Hostile> hostiles);

}  // namespace playground::game::erebus
