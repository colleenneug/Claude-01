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
//  then Gone. How each type attacks is its AttackStyle (Content.h), with
//  the timings in CyberMoves below. A sleeper woken gets up before it can
//  move or attack; a reinforcement drops off a landing ship first; a marsh
//  wave waits under the floor, out of reach, until it comes up.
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

// The Marauder's cover (EnemyType::takesCover), while it is in range.
//   None    out in the open (or looking for some every coverRetry seconds)
//   Moving  walking to the spot behind it
//   Hidden  crouched behind low cover, or standing behind tall cover
//   Peeking up over low cover, or stepped out past tall cover's edge, to fire
enum class CoverPhase : u8 { None, Moving, Hidden, Peeking };

// How the attacks move: the timings the AI and the drawing share.
struct CyberMoves {
  // aim (the Marauder)
  f32 aimRaiseSeconds = 0.35f;  // from the hip to levelled
  f32 aimHold = 0.55f;          // levelled (and out of cover) this long before a shot: the charge
  f32 recoilSeconds = 0.35f;
  // cover and peek
  f32 coverSearch = 7.0f;       // metres it will walk to a crate
  f32 coverMinTop = 1.15f;      // a box top this far above its feet hides it crouched...
  f32 coverLowTop = 1.75f;      // ...up to here; taller, it hides standing and steps out
  f32 coverMaxTop = 4.5f;
  f32 coverRetry = 2.5f;        // seconds between looks for cover
  f32 coverMoveTimeout = 3.5f;
  f32 peekLead = 0.8f;          // comes up this long before the shot
  f32 peekStay = 0.45f;         // stays up this long after it
  f32 crouchSeconds = 0.25f;
  f32 duck = 0.40f;             // of its height: how far the hit spheres drop at a full crouch
  // lunge and bite (the Scarab)
  f32 coilSeconds = 0.28f;
  f32 dartSeconds = 0.14f;
  f32 springSeconds = 0.34f;
  f32 springBack = 1.8f;        // metres it springs back after the bite
  f32 biteReach = 1.25f;        // x attackRange: further than this at the bite, it misses
  // swarm (climbs)
  f32 climbSpeed = 3.4f;        // metres a second up a face
  f32 climbMaxTop = 2.8f;       // nothing taller is climbed (arena walls are 6 m)
  f32 gravity = 18.0f;
  f32 swarmSpacing = 1.0f;      // climbers keep this far apart
  f32 swarmCall = 14.0f;        // one climber that gives chase brings the idle ones this near
  // the swing (the Thrall): wind-up, the blow, the follow-through
  f32 windupSeconds = 0.55f;    // the arm hauled back over the shoulder: the tell
  f32 strikeSeconds = 0.16f;    // down and across; the blow lands at the end of it
  f32 followSeconds = 0.50f;    // the arm carries through low, the body over its front foot
  f32 swingStep = 0.55f;        // metres it steps in with the blow
  f32 swingReach = 1.25f;       // x attackRange: further than this when the blow lands, it misses
  // the dive (the Drone)
  f32 diveStart = 7.0f;         // metres: it starts a dive from this close
  f32 riseSeconds = 0.45f;      // climbs and backs off, nose up
  f32 swoopSeconds = 0.30f;     // down at where you were when it committed
  f32 pullSeconds = 0.55f;      // through and back up
  f32 diveHeight = 1.5f;        // metres it climbs before the swoop
  f32 diveLow = 0.35f;          // metres below its hover at the bottom of the swoop
  f32 diveBackOff = 0.8f;       // metres it backs away while climbing
  f32 diveOvershoot = 2.2f;     // metres it carries on past after the swoop
  f32 diveReach = 1.2f;         // x attackRange: further than this at the bottom, it misses
  f32 circleSpeed = 0.55f;      // x speed: circling you between dives
  // the targeting beam (the Warden)
  f32 trackHold = 1.0f;         // the beam on you, out of cover, this long before it fires
  f32 trackSpeed = 2.6f;        // metres a second the beam's point can follow you
  f32 trackHit = 0.9f;          // the beam this near your chest when it fires: a hit
  f32 trackDeploySeconds = 0.5f;
  // the shoulder cannon (the Colossus)
  f32 cannonSwingSeconds = 0.8f;  // the cannon swings round off its back onto you
  f32 cannonHold = 0.7f;          // braced and levelled this long before the shell
  f32 cannonRecoilSeconds = 0.7f;
  // the ground slam (the Colossus)
  f32 slamRange = 6.0f;         // metres: it slams instead of shooting when you are this close
  f32 slamRaise = 0.75f;        // both arms up over its head, rearing back
  f32 slamDrop = 0.14f;         // down onto the ground: the slam lands at the end of it
  f32 slamRecover = 0.8f;       // fists in the dirt, then up again
  f32 slamRadius = 7.0f;        // the shockwave's reach; full damage at the fists, half at the edge
  f32 slamWave = 0.55f;         // seconds the shockwave takes to roll out to slamRadius
  f32 slamEvery = 5.0f;         // seconds between slams
  // waking up (every Cyber asleep until its room's trigger)
  f32 wakeSeconds = 1.6f;       // optics flicker on, head comes up, up off its knee, a shake
  f32 wakeShot = 0.55f;         // shot awake, it skips the flicker: starts this far in
  // arriving (reinforcements): a landing ship comes in, hovers, drops it on a line
  f32 shipInSeconds = 1.0f;     // the ship comes in to hover over the spot
  f32 dropSeconds = 0.6f;       // the Cyber falls from the bay
  f32 landSeconds = 0.75f;      // down in a crouch, then up: free to act after this
  f32 shipOutSeconds = 1.1f;    // the ship climbs away (from the moment it lands)
  f32 shipHeight = 9.0f;        // metres the ship hovers over the spot
  // out of the marsh (wave ... marsh): up through the floor, in threes
  f32 marshNotice = 18.0f;      // metres: somebody this near and it comes up
  f32 marshCall = 12.0f;        // the two nearest under the marsh within this come up with it
  f32 marshRiseSeconds = 1.5f;  // from under the surface to standing
  f32 marshStagger = 1.4f;      // its encounter woken, each three comes up this long after the last
};
inline constexpr CyberMoves kCyber{};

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
  // The attacks (CyberMoves). aim: how far up the weapon is and how long it
  // has been held there; cover: where it hides and where it peeks from;
  // lunge: the clock from the coil (-1 when not lunging); climbs: going up
  // a face, and falling off the far side.
  f32 aimRaise = 0.0f;           // 0 at the hip .. 1 levelled
  f32 aimHeld = 0.0f;            // seconds levelled and out of cover
  f32 sinceAttack = 99.0f;       // seconds since its last attack landed (or a bite missed)
  glm::vec3 aimPoint{0.0f};      // the target's chest
  CoverPhase cover = CoverPhase::None;
  bool lowCover = true;          // crouches (else stands behind and steps out)
  bool peekFired = false;        // has fired this peek
  bool returning = false;        // Moving back to `anchor`: cover lost its line on the target
  glm::vec3 anchor{0.0f};        // where it stood when it came into range (it could see you there)
  glm::vec3 hideSpot{0.0f}, peekSpot{0.0f};
  f32 coverClock = 0.0f, coverRetry = 0.0f;
  f32 crouch = 0.0f;             // 0 standing .. 1 down behind low cover
  f32 lean = 0.0f;               // -1 .. 1: leaning out past tall cover's edge
  f32 lungeT = -1.0f;
  glm::vec3 lungeDir{0.0f, 0.0f, 1.0f};
  f32 lungeReach = 0.0f;
  bool bit = false;              // the last bite landed
  bool climbing = false;
  f32 climbTop = 0.0f, fallV = 0.0f;
  // swing: the clock from the wind-up (-1 when not swinging), and whether
  // the blow landed. dive: the clock from the climb, where it started and
  // the point it swoops at. lift: metres above (+) or below its usual
  // height, drawn and in the hit spheres (a diving Drone, one falling from a
  // landing ship, one coming up out of the marsh).
  f32 swingT = -1.0f;
  bool swingHit = false;
  f32 diveT = -1.0f;
  glm::vec3 diveFrom{0.0f}, diveAt{0.0f};
  f32 lift = 0.0f;
  // track: where the Warden's beam is (it follows aimPoint, lagging).
  glm::vec3 trackPoint{0.0f};
  bool trackHit = false;         // the last shot was on target
  // slam: the clock from the arms going up (-1 when not slamming), the
  // seconds to the next one allowed, and the impact (true on the step it
  // lands, for the caller: everyone within slamRadius is hurt, not only the target).
  f32 slamT = -1.0f;
  f32 slamCooldown = 0.0f;
  bool slammed = false;
  f32 sinceSlam = 99.0f;         // seconds since the fists hit the ground (the shockwave)
  // Waking up: the clock from the moment it woke (-1 once it is up, or
  // asleep). arriving: the clock from the landing ship coming in (-1 none);
  // it keeps running till the ship has gone. marsh: under the floor until
  // somebody comes near (asleep the while), then up out of it.
  f32 wakeT = -1.0f;
  f32 arriveT = -1.0f;
  bool buried = false;
  f32 riseT = -1.0f;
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
  // Asleep until now (its room's trigger): it wakes up (CyberMoves::wakeSeconds).
  void wake();
  // Off a landing ship at its spot: the ship comes in, it drops (arriveT).
  void arrive();
  // Under the marsh: asleep, out of sight under the floor, till comeUp().
  void bury();
  void comeUp();

  [[nodiscard]] bool alive() const noexcept { return state != HostileState::Gone; }
  [[nodiscard]] bool blocksShots() const noexcept { return alive() && state != HostileState::Dying; }
  [[nodiscard]] bool asleep() const noexcept { return stunT > 1e8f; }
  [[nodiscard]] glm::vec3 headCentre() const noexcept;
  [[nodiscard]] glm::vec3 bodyCentre() const noexcept;
  // How far the hit spheres drop crouched (CyberMoves::duck).
  [[nodiscard]] f32 duckDrop() const noexcept;
  [[nodiscard]] bool lunging() const noexcept { return lungeT >= 0.0f; }
  [[nodiscard]] bool swinging() const noexcept { return swingT >= 0.0f; }
  [[nodiscard]] bool diving() const noexcept { return diveT >= 0.0f; }
  [[nodiscard]] bool slamming() const noexcept { return slamT >= 0.0f; }
  // Getting up, dropping in or coming up out of the marsh: it cannot move or attack yet.
  [[nodiscard]] bool waking() const noexcept;
  // Can a round strike it (not while it is under the marsh, or still mostly under it).
  [[nodiscard]] bool shootable() const noexcept;
  // 0 standing .. 1 slumped on its knees (asleep; waking; landed off a ship).
  [[nodiscard]] f32 slump() const noexcept;
  // How long a shot is held levelled before it goes (aim, track, cannon).
  [[nodiscard]] f32 holdSeconds() const noexcept;
  // Seconds from the start of the waking to standing (longer for a heavy).
  [[nodiscard]] f32 wakeLength() const noexcept;

 private:
  // The Marauder's cover: one step of it, and the look for a crate.
  void stepCover(f32 dt, glm::vec3 target, std::span<const Collider> boxes, f32 floorY);
  bool findCover(glm::vec3 target, std::span<const Collider> boxes, f32 floorY);
  // Walks along `heading` at `speed`: sidesteps once stuck, or (climbs)
  // goes up the face in its way; climbers fall off edges.
  void walk(f32 dt, glm::vec3 heading, f32 speed, std::span<const Collider> boxes, f32 floorY);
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
