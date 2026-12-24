#pragma once
// =============================================================================
//  playground/game/erebus/MissionWorld.h — one Erebus Cradle mission on a
//  hand-built site, running: the player walking it, its triggers, its
//  objectives, the weapons lying in it and the radio. No window and no GPU,
//  so the tests can play it (app/MissionScene draws and plays sound for it).
//
//  Built from a MissionDef (Site.h buildMissionSite: its layout, an
//  expedition or an arena):
//    - every solid part is a static box (an ECS entity: Transform3D,
//      RigidBody Static, Collider) in a Jolt physics world, plus the ground
//      plane under everything (Erebus Cradle's floor that always holds you);
//    - the player is an entity with a CharacterController (a Jolt capsule,
//      0.4 m by 1.8 m, steps up to kStepHeight), moved each step by the
//      PlayerMotor with Erebus Cradle's own gravity;
//    - the rules are Game::updateSite / updatePickups / updateComms from
//      ../cpp/src/Game.cpp: a trigger box fires once when you walk into it
//      (and rolls the cutscene of the same name, if the mission has one);
//      the current objective ends when its trigger has fired; a weapon is
//      picked up within 1.8 m; comms lines go out one at a time after their
//      delays, held on screen max(2.4, 0.055 x length) seconds, and the
//      radio clock stops while a cutscene plays.
//
//  COMBAT (Combat.h): every site Cyber is spawned asleep until its room's
//  trigger fires, then hunts the nearest player who is up. Left mouse fires
//  what is in your hands (hitscan, or a launcher's round), R reloads, 1 and
//  2 pick the sidearm or the primary. A kill drops a resupply (every third
//  one health, the rest ammo). An objective that needs the place clear ends
//  when every Cyber is gone.
//
//  HEALTH: your doctrine's and armour's, hits reduced by both (stacked
//  multiplicatively). At zero you go down for 2.6 s and get up where you
//  fell with 60%, if the harness has a charge left (three a mission, none
//  against a boss); with none left you are out. The mission fails when
//  every player is out.
//
//  STAGES (Game::updateSite): an objective ends when its trigger fires;
//  when its group (or everything) is gone; when the boss has come and
//  fallen; when a player has stood in its zone for its seconds (HOLD, a
//  wide ring; UPLINK, a point), reinforcements coming from the area's walls
//  meanwhile; when every core of its group is picked up; or (SEQUENCE)
//  when the taps have been broken in the order they sing, a wrong one
//  bringing back every one already broken.
//
//  THE END: a site is done when its last objective is (and its boss, if
//  any, is down); an arena when every wave and the boss are. A boss spawns
//  when the waves are clear, or, on an expedition, when you walk into its
//  arena.
//
//  THE FIELD ABILITY (Q or E; Game::useAbility), the doctrine's, on its
//  cooldown: AEGIS BARRIER (the menu on the left gauntlet, then 300 points
//  of shield that soak hits first),
//  SYSTEMS BREACH (the Oracle's: the view turns to the right hand, the
//  left forefinger keys a code on the gauntlet's screen, the hand turns palm
//  up and a disc rises out of the glove; the left hand takes it and flicks
//  it out where you look, and where it goes off every Cyber near stands
//  stunned. Its numbers are kBreach, below) or
//  PHASE STEP (the Wraith's: the view tips up and the right finger draws a
//  zigzag, up-right, up-left, up-right; the view levels, goes to third
//  person and the Wraith teleports to each corner of the zigzag on the
//  ground in turn, daggers out, putting down everything on the way and a
//  little around it; the next round then lands as a headshot. Its numbers
//  are kPhaseStep, below).
//
//  LOOT (Game::maybeDropWeapon): a kill may drop a field weapon the killer
//  does not own, up to their rank's tier (a boss always drops one, a tier
//  higher). Walking over it puts it in your kit; anything left lying when
//  the mission is won comes home with everyone.
//
//  PLAYERS: one or more (co-op). Player 0 is the one the single-player
//  accessors (playerFeet(), heldWeapon(), ...) talk about. Each step takes
//  one PlayerCommand per player.
//
//  CO-OP (erebus/Coop.h): the server runs the whole world and sends a
//  WorldSnapshot ~30 times a second; a client runs a REPLICA (the same site
//  and physics, its own player only) that predicts its own movement
//  (predictLocal, the same motor and the same Jolt body as the server) and
//  takes everything else from the snapshots (applySnapshot), turning what
//  changed into the same MissionEvents a single-player world emits, so the
//  scene that draws it does not know the difference.
// =============================================================================

#include "playground/core/Result.h"
#include "playground/core/Types.h"
#include "playground/ecs/World.h"
#include "playground/engine/Actions.h"
#include "playground/engine/Physics.h"
#include "playground/game/erebus/Combat.h"
#include "playground/game/erebus/Content.h"
#include "playground/game/erebus/PlayerMotor.h"
#include "playground/game/erebus/Site.h"
#include "playground/physics/PhysicsWorld.h"
#include "playground/platform/Input.h"

#include <array>
#include <cmath>
#include <deque>
#include <map>
#include <memory>
#include <optional>
#include <span>
#include <string>
#include <utility>
#include <vector>

namespace playground {
class JobSystem;
}

namespace playground::game::erebus {

// Erebus Cradle's keys as actions: Move (WASD and the arrows), Forward (W,
// Up: what sprint needs), Jump (Space), Crouch (Ctrl or C), Sprint (Shift).
namespace controls {
inline constexpr std::string_view kMove = "Move";
inline constexpr std::string_view kForward = "Forward";
inline constexpr std::string_view kJump = "Jump";
inline constexpr std::string_view kCrouch = "Crouch";
inline constexpr std::string_view kSprint = "Sprint";
inline constexpr std::string_view kReload = "Reload";
inline constexpr std::string_view kSidearm = "Sidearm";
inline constexpr std::string_view kPrimary = "Primary";
inline constexpr std::string_view kAbility = "Ability";
}  // namespace controls
[[nodiscard]] engine::ActionMap erebusControls();
[[nodiscard]] MotorInput readControls(const engine::ActionMap& actions, const platform::InputState& input);

struct Profile;  // Profile.h

// One player's commands for one step.
struct PlayerCommand {
  MotorInput move;
  f32 yaw = 0.0f;    // radians: 0 looks down +x, pi/2 down +z
  f32 pitch = 0.0f;  // radians up from level
  bool fire = false;    // the trigger, held
  bool reload = false;  // pressed
  i8 select = -1;       // pick a gun: 0 the sidearm, 1 the primary, -1 neither
  bool ability = false;  // the field ability, held (it fires on the press)
  // Co-op: no command of this player's arrived for this tick. The body waits
  // where it is, as it was (motor untouched), and nothing is pressed, so a
  // late packet costs a pause, not a step the client never predicted.
  bool idle = false;
};

// PHASE STEP's numbers, all in one place to tune. The world runs the draw
// (the player stands still) and then the dash; the scene (app/MissionScene)
// tips the view up, draws the finger's strokes and follows the dash from
// behind, all from these same numbers.
struct PhaseStepTuning {
  // The draw: the view tips up, the finger draws three strokes, the view
  // comes back to level.
  f32 lookUpSeconds = 0.25f;
  f32 strokeSeconds = 0.22f;  // each of the three strokes
  f32 levelSeconds = 0.20f;
  f32 lookUpDegrees = 55.0f;  // how far the view tips up
  // The teleports: the same zigzag on the ground, seen in third person, a
  // blink from corner to corner with a dagger slash at each.
  f32 legForward = 6.0f;      // metres forward per stroke
  f32 legSide = 3.0f;         // metres to the side per stroke: right, then left, then right
  f32 blinkSeconds = 0.22f;   // the wind-up and slash before each teleport
  f32 finishSeconds = 0.45f;  // after the last teleport: the finishing slash
  f32 killRadius = 2.5f;      // metres either side of the path: everything inside goes down
  f32 bossDamage = 2000.0f;   // a boss is not killed outright: it takes this much, once per use (5x the first 400)
  bool untouchable = true;    // no damage lands on the Wraith while it runs
  [[nodiscard]] constexpr f32 drawSeconds() const noexcept {
    return lookUpSeconds + 3.0f * strokeSeconds + levelSeconds;
  }
  [[nodiscard]] constexpr f32 dashSeconds() const noexcept { return 3.0f * blinkSeconds + finishSeconds; }
};
inline constexpr PhaseStepTuning kPhaseStep{};

// Where a player's PHASE STEP is (Operative::phase).
enum class PhaseStage : u8 { None, Draw, Dash };
struct PhaseRun {
  PhaseStage stage = PhaseStage::None;
  f32 t = 0.0f;    // seconds into the stage
  f32 yaw = 0.0f;  // the look when it was cast (radians)
  // The zigzag's corners on the ground: where it started, then the end of
  // each stroke. A teleport cut short by a wall moves the rest along with
  // it, so the next stroke keeps its own direction and length.
  std::array<glm::vec3, 4> path{};
  u8 leg = 0;           // corners teleported to so far (0..3); path[leg] is where it stands
  i32 downed = 0;       // what this use has put down
  std::vector<u8> struck;  // per Cyber: already hit by this use
  [[nodiscard]] bool active() const noexcept { return stage != PhaseStage::None; }
  // Which way the Wraith faces: the next corner, or, after the last, the
  // last stroke's way (radians, 0 down +x).
  [[nodiscard]] f32 facing() const noexcept {
    const usize from = leg < 3u ? leg : 2u;
    const glm::vec3 d = path[from + 1] - path[from];
    return std::atan2(d.z, d.x);
  }
};

// SYSTEMS BREACH's numbers, all in one place to tune. The world runs the
// hand (keying the code, the disc coming out, the throw), the disc's flight
// and the burst that stuns; the scene (app/MissionScene) turns the view to
// the right hand and draws both arms, the gauntlet's screen and the disc,
// all from these same numbers.
struct BreachTuning {
  // The hand: the right forearm comes up, back of the hand to you, and the
  // view turns to it; the left forefinger keys the code on the gauntlet's
  // screen; the hand turns palm up and the disc rises out of the glove; the
  // left hand takes it and flicks it out where you look.
  f32 raiseSeconds = 0.28f;
  f32 keySeconds = 0.16f;     // each key pressed
  i32 keys = 4;               // how many digits the code has
  f32 turnSeconds = 0.26f;    // the hand turning palm up
  f32 popSeconds = 0.22f;     // the disc rising out of the palm
  f32 grabSeconds = 0.18f;    // the left hand closing on it
  f32 flickSeconds = 0.14f;   // the flick; the disc leaves at its end
  f32 lowerSeconds = 0.22f;   // the arms going down after (the scene's; the guns come back at the throw)
  f32 viewRightDegrees = 13.0f;  // how far the view turns toward the right hand
  f32 viewDownDegrees = 16.0f;   // and down to it
  // The disc in flight: thrown along the look, with a little lift, falling
  // as a thrown thing does; it goes off on what it touches, near a Cyber,
  // or when it has flown this long.
  f32 throwSpeed = 24.0f;     // metres a second
  f32 throwLift = 2.5f;       // metres a second up, added
  f32 gravity = 9.0f;         // metres a second squared
  f32 maxFlightSeconds = 1.6f;
  // The burst: every Cyber within stunRadius of where it went off stands
  // still, unable to attack, for stunSeconds (a boss stunBossSeconds).
  f32 stunRadius = 7.0f;      // metres
  f32 stunSeconds = 17.5f;      // 5x the first 3.5 s
  f32 stunBossSeconds = 6.0f;   // 5x the first 1.2 s
  f32 burstSeconds = 0.7f;    // the scene's flash and ring
  bool walkWhileKeying = true;  // the legs keep going; only the hands are busy
  [[nodiscard]] constexpr f32 typeEnd() const noexcept { return raiseSeconds + keySeconds * static_cast<f32>(keys); }
  [[nodiscard]] constexpr f32 turnEnd() const noexcept { return typeEnd() + turnSeconds; }
  [[nodiscard]] constexpr f32 popEnd() const noexcept { return turnEnd() + popSeconds; }
  [[nodiscard]] constexpr f32 grabEnd() const noexcept { return popEnd() + grabSeconds; }
  [[nodiscard]] constexpr f32 handSeconds() const noexcept { return grabEnd() + flickSeconds; }
};
inline constexpr BreachTuning kBreach{};

// Where a player's SYSTEMS BREACH is (Operative::breach).
enum class BreachStage : u8 { None, Hand, Flight, Burst };
struct BreachRun {
  BreachStage stage = BreachStage::None;
  f32 t = 0.0f;              // seconds into the stage
  glm::vec3 disc{0.0f};      // Flight: where the disc is; Burst: where it went off
  glm::vec3 discVel{0.0f};   // Flight
  i32 caught = 0;            // Burst: what it stunned
  [[nodiscard]] bool active() const noexcept { return stage != BreachStage::None; }
  [[nodiscard]] bool handsBusy() const noexcept { return stage == BreachStage::Hand; }
};

// AEGIS BARRIER, the Bulwark's field ability, as the world runs it (the
// scene, app/MissionSceneAegis.cpp, draws it from these same numbers):
//
//   THE HAND: the view turns down and left to the left hand, which comes up
//   palm up, then turns, back of the hand to you, and a screen lights on the
//   gauntlet. The right hand swipes it up off the glove and it projects in
//   front of you as a menu, the view coming back to the middle. The right
//   hand swipes the menu once left, twice more left, then once right (back
//   to the page the last left swipe left), and taps it.
//   THE COVER: the shield goes up at the tap. The view swings out in front
//   of you to watch it climb over your body, feet to head, see-through
//   armour that takes your shape, then swings back in.
struct AegisTuning {
  f32 raiseSeconds = 0.26f;    // the left hand up, palm up; the view turning to it
  f32 turnSeconds = 0.24f;     // the hand turned, back of it to you; the screen lights
  f32 swipeUpSeconds = 0.28f;  // the right hand swipes the screen up off the gauntlet
  f32 projectSeconds = 0.26f;  // it opens out in front of you; the view back to the middle
  f32 swipeSeconds = 0.2f;     // each swipe across the menu
  i32 swipes = 4;              // left, left, left, right (aegisPageAfter)
  f32 tapSeconds = 0.22f;      // the tap; the shield goes up at its end
  f32 coverSeconds = 1.3f;     // the view out in front of you and back
  f32 sweepSeconds = 0.6f;     // the armour climbing feet to head (the start of the cover)
  f32 shield = 300.0f;         // points of shield: they soak hits before health (5x the first 60)
  f32 viewLeftDegrees = 14.0f;  // how far the view turns toward the left hand
  f32 viewDownDegrees = 18.0f;  // and down to it
  bool walkWhileHands = true;   // the legs keep going while the hands work the menu
  [[nodiscard]] constexpr f32 turnEnd() const noexcept { return raiseSeconds + turnSeconds; }
  [[nodiscard]] constexpr f32 swipeUpEnd() const noexcept { return turnEnd() + swipeUpSeconds; }
  [[nodiscard]] constexpr f32 projectEnd() const noexcept { return swipeUpEnd() + projectSeconds; }
  [[nodiscard]] constexpr f32 swipesEnd() const noexcept {
    return projectEnd() + swipeSeconds * static_cast<f32>(swipes);
  }
  [[nodiscard]] constexpr f32 handSeconds() const noexcept { return swipesEnd() + tapSeconds; }
};
inline constexpr AegisTuning kAegis{};

// The menu's page after `swipes` swipes (0 the first page): left, left,
// left, then right, back to the page the last left swipe left.
[[nodiscard]] constexpr i32 aegisPageAfter(i32 swipes) noexcept {
  constexpr i32 kPages[] = {0, 1, 2, 3, 2};
  return kPages[swipes < 0 ? 0 : swipes > 4 ? 4 : swipes];
}
inline constexpr i32 kAegisPages = 4;       // pages on the menu
inline constexpr i32 kAegisShieldPage = 2;  // the one tapped

// Where a player's AEGIS BARRIER is (Operative::aegis).
enum class AegisStage : u8 { None, Hand, Cover };
struct AegisRun {
  AegisStage stage = AegisStage::None;
  f32 t = 0.0f;  // seconds into the stage
  [[nodiscard]] bool active() const noexcept { return stage != AegisStage::None; }
  // No guns while it runs: the hands work the menu, then the view is out in
  // front of you.
  [[nodiscard]] bool handsBusy() const noexcept { return active(); }
};

// Seconds on the ground before the trauma harness stands you up.
inline constexpr f32 kDownSeconds = 2.6f;

// What a player brings into a mission (Game::init's numbers).
struct Loadout {
  std::string name = "Operative";
  std::string issuedWeapon = "maul_12";  // the doctrine's ("@issued" on a site)
  std::string primary;                   // "" none (or a mission that starts unarmed)
  std::string sidearm = "sidearm";
  f32 maxHp = 100.0f;
  f32 damageReduction = 0.0f;  // 0..1
  i32 harness = 3;             // charges: get up where you fell
  AbilityKind ability = AbilityKind::Phase;
  std::string abilityName = "PHASE STEP";
  f32 abilityCooldown = 10.0f;  // seconds
  // What a kill can drop for this player: field weapons up to this tier,
  // none of these (already owned).
  i32 lootTierCap = 1;
  std::vector<std::string> ownedWeapons;
  // The record's upgrades (Posts.h upgradeTotals), on every gun it picks up.
  f32 reloadMul = 1.0f, reserveMul = 1.0f, spreadMul = 1.0f, xpMul = 1.0f;
};
// From a record: its doctrine's health and weapon, its armour, what it has
// equipped. A record with no doctrine gets the defaults above.
[[nodiscard]] Loadout loadoutFor(const Profile& profile, const ContentLibrary& content);

// What happened during a step, for whoever draws and plays sound.
struct MissionEvent {
  enum class Kind : u8 {
    TriggerFired,     // text: the trigger's id
    PlayCutscene,     // text: the scene to roll ("wake", a trigger's id, "complete")
    ObjectiveDone,    // the chime (not for the first, met on landing)
    WeaponPickedUp,   // player; text: the note; weaponId: what it was
    SupplyTaken,      // player; text: "+12 AMMO" / "+25 INTEGRITY"
    CommsLine,        // a radio line went out (commsSpeaker() / commsLine())
    Shot,             // player fired; weaponId; at: the muzzle
    Impact,           // a round struck: at; amount > 0: it struck a Cyber
    HostileHurt,      // at; amount: the damage; text "head" for a headshot
    HostileKilled,    // at; text: the enemy id; player: who
    HostileAttack,    // at: the Cyber; text "ranged" or "melee"
    PlayerHurt,       // player; amount: the damage after armour
    PlayerDowned,     // player
    PlayerRevived,    // player
    PlayerOut,        // player: no harness charge left
    AbilityUsed,      // player; text: what it said ("SYSTEMS BREACH - 3 STUNNED")
    ShieldBroken,     // player: the barrier is gone
    BossSpawned,      // at; text: its name
    LootDropped,      // at; weaponId
    CoreTaken,        // player; at
    TapSang,          // at; amount: which note (0, 1, ...)
    WrongNote,        // a sequence broken out of order: every tap is back
    HoldTick,         // the last five seconds of a hold, one a second
    Reloading,        // player
    DryFire,          // player: the trigger on an empty gun
    MissionComplete,
    MissionFailed,
  };
  Kind kind;
  std::string text;
  std::string weaponId;
  u8 player = 0;
  glm::vec3 at{0.0f};
  f32 amount = 0.0f;
};

// A player in the mission.
struct Operative {
  std::string name;
  ecs::Entity body;
  PlayerMotor motor;
  glm::vec3 feet{0.0f}, previousFeet{0.0f};
  f32 yaw = 0.0f, pitch = 0.0f;
  f32 hp = 100.0f, maxHp = 100.0f, damageReduction = 0.0f;
  i32 harnessLeft = 3, harnessMax = 3;
  f32 overshield = 0.0f, overshieldMax = 0.0f;  // the barrier: soaks hits before health
  AbilityKind ability = AbilityKind::Phase;
  std::string abilityName;
  f32 abilityCool = 0.0f, abilityCooldown = 10.0f;  // seconds left, and the full wait
  bool abilityWas = false;            // the ability is a press, not a hold
  PhaseRun phase;                     // PHASE STEP, while it runs
  BreachRun breach;                   // SYSTEMS BREACH, while it runs
  AegisRun aegis;                     // AEGIS BARRIER, while it runs
  i32 lootTierCap = 1;
  std::vector<std::string> ownedWeapons;  // owned before the mission (no loot of these)
  std::vector<std::string> found;         // loot picked up (or swept up at the end)
  f32 downT = 0.0f;  // seconds left on the ground
  glm::vec3 fellAt{0.0f};
  bool out = false;  // down with no charge left: watching
  std::array<Weapon, 2> guns{};       // 0: the sidearm slot, 1: the primary
  std::array<bool, 2> filled{};
  i32 active = -1;                    // the gun in hand (-1: unarmed)
  u32 shots = 0;                      // trigger pulls, ever (a remote player's muzzle flash)
  i32 kills = 0, xp = 0;
  std::string note;                   // the pickup note while it shows
  f32 noteTime = 0.0f;
  f32 hurtFlash = 0.0f;               // 1 when hit, fading
  f32 hitMarker = 0.0f;               // 1 when your round lands, fading
  bool reloadWas = false;             // reload is a press, not a hold
  bool fireWas = false;
  std::string region;                 // an open world's: the region last named for them
  f32 reloadMul = 1.0f, reserveMul = 1.0f, spreadMul = 1.0f, xpMul = 1.0f;  // Loadout's
  // What the bounties count (Posts.h MissionTally), on the world that ran it.
  i32 headshots = 0, abilityUses = 0, downs = 0;
  std::map<std::string, i32> killsOf, killsWith;  // by enemy id; by weapon shape
  // Online modes: the Pit's last player to hit you, and the Tuning's notes
  // carried (dropped when you go down) and side.
  i32 lastAttacker = -1;
  i32 notes = 0;
  u8 team = 0;

  [[nodiscard]] bool downed() const noexcept { return downT > 0.0f; }
  [[nodiscard]] bool up() const noexcept { return !out && !downed() && hp > 0.0f; }
  [[nodiscard]] bool armed() const noexcept { return active >= 0 && filled[static_cast<usize>(active)]; }
  [[nodiscard]] const Weapon* weapon() const noexcept { return armed() ? &guns[static_cast<usize>(active)] : nullptr; }
  [[nodiscard]] Weapon* weapon() noexcept { return armed() ? &guns[static_cast<usize>(active)] : nullptr; }
  [[nodiscard]] glm::vec3 eye() const noexcept { return feet + glm::vec3(0.0f, motor.eyeHeight(), 0.0f); }
  [[nodiscard]] glm::vec3 aim() const noexcept;  // unit, from yaw and pitch
};

// Everything a co-op client needs to see the world as the server has it.
struct WorldSnapshot {
  struct Gun {
    std::string weaponId;  // "" empty slot
    i32 mag = 0, reserve = 0;
    bool reloading = false;
    f32 reloadT = 0.0f, cooldown = 0.0f;
  };
  struct Op {
    u8 slot = 0;
    std::string name;
    glm::vec3 feet{0.0f};
    f32 yaw = 0.0f, pitch = 0.0f;
    PlayerMotor::State motor;
    f32 hp = 0.0f, maxHp = 100.0f, downT = 0.0f;
    f32 overshield = 0.0f, overshieldMax = 0.0f, abilityCool = 0.0f;
    bool primed = false;  // the gun in hand's next round
    // PHASE STEP, while it runs (the rest only when the stage is not None).
    PhaseStage phaseStage = PhaseStage::None;
    f32 phaseT = 0.0f, phaseYaw = 0.0f;
    u8 phaseLeg = 0;
    std::array<glm::vec3, 4> phasePath{};
    // SYSTEMS BREACH, while it runs (the rest only when the stage is not None).
    BreachStage breachStage = BreachStage::None;
    f32 breachT = 0.0f;
    glm::vec3 breachDisc{0.0f}, breachDiscVel{0.0f};
    i32 breachCaught = 0;
    // AEGIS BARRIER, while it runs (its clock only when the stage is not None).
    AegisStage aegisStage = AegisStage::None;
    f32 aegisT = 0.0f;
    i32 harnessLeft = 0;
    bool out = false;
    i32 active = -1;
    std::array<Gun, 2> guns{};
    u32 shots = 0;
    u32 pickupMask = 0;  // bit i: weapon drop i taken by this player
    std::vector<std::string> found;
    i32 kills = 0, xp = 0;
    std::string note;
    f32 noteTime = 0.0f;
    u32 lastCommand = 0;  // the newest of its commands the server has applied
    i32 notes = 0;        // the Tuning: carried
    u8 team = 0;
  };
  struct Foe {
    std::string enemyId;  // reinforcements and the boss arrive mid-mission
    glm::vec3 pos{0.0f};
    f32 yaw = 0.0f, hp = 0.0f, maxHp = 0.0f, deathT = 0.0f, bob = 0.0f, singT = 0.0f;
    // The attack, posed (Hostile's fields of the same names).
    f32 cooldown = 0.0f, aimRaise = 0.0f, sinceAttack = 99.0f, crouch = 0.0f, lean = 0.0f, lungeT = -1.0f;
    glm::vec3 aimPoint{0.0f}, lungeDir{0.0f, 0.0f, 1.0f};
    bool climbing = false;
    // The other Cybers' attacks, waking up and arriving (Hostile's fields of the same names).
    f32 swingT = -1.0f, diveT = -1.0f, lift = 0.0f, slamT = -1.0f, sinceSlam = 99.0f;
    f32 wakeT = -1.0f, arriveT = -1.0f, riseT = -1.0f;
    glm::vec3 trackPoint{0.0f};
    bool buried = false;
    HostileState state = HostileState::Idle;
    bool asleep = false;
    bool boss = false;
  };
  struct Loot {
    std::string weaponId;
    glm::vec3 pos{0.0f};
    u32 takenMask = 0;
  };
  struct Supply {
    glm::vec3 pos{0.0f};
    bool health = false;
  };
  u32 tick = 0;
  f64 missionTime = 0.0;
  u32 objectiveIndex = 0;
  u32 triggersFired = 0;  // bit i: site trigger i
  bool complete = false, failed = false;
  std::string cutscene;   // the scene playing ("" none)
  i32 commsBeat = -1;     // into mission().comms: the line on the radio
  f32 commsShown = 0.0f;
  std::string objectiveHint;  // the live line under the objective
  f32 objectiveClock = 0.0f;
  u32 coresTaken = 0;     // bit i: core i picked up
  i32 sungTap = -1;       // the tap the waypoint follows (-1 none)
  std::array<i32, 2> teamScore{};  // the Tuning: banked per side
  std::string winner;              // the Pit or the Tuning, once it is won
  std::vector<Loot> loot;
  std::vector<Op> operatives;
  std::vector<Foe> hostiles;
  std::vector<Supply> supplies;
  std::vector<glm::vec3> projectiles;
};

// Where the arrow on the HUD points (Game::waypoint).
struct Waypoint {
  glm::vec3 at{0.0f};
  std::string label;  // "OBJECTIVE", "THE WAY ON", "HOLD", "CORE", "HOSTILE", the boss's name
  bool place = false;  // a place to go (else a target to shoot)
};

// A visit to a station as a "mission" with nothing to finish: its layout,
// its light (Station::init's numbers) and no comms or scenes. Only
// "kourou" is ported; anything else is the same hideout.
[[nodiscard]] MissionDef stationVisit(std::string_view layout);

class MissionWorld {
 public:
  // Builds the mission's site, physics and the players (one per loadout;
  // none means one with the default loadout). Fails for a mode this port
  // lacks (open world, the pit, the tuning), a layout it lacks, or if
  // physics cannot start.
  // `jobs` (optional) spreads the physics over worker threads; it must
  // outlive the MissionWorld. `content` must outlive it too.
  [[nodiscard]] static Result<std::unique_ptr<MissionWorld>> create(const MissionDef& mission,
                                                                    const ContentLibrary& content,
                                                                    JobSystem* jobs = nullptr,
                                                                    std::span<const Loadout> players = {});
  ~MissionWorld();
  MissionWorld(const MissionWorld&) = delete;
  MissionWorld& operator=(const MissionWorld&) = delete;

  // Arrival: the "wake" scene and the deploy comms (Game::loadMission's end).
  // Call once, before the first step.
  void start();

  // One fixed step: commands[i] drives player i (missing ones stand still).
  // While a cutscene plays the world goes on, but nobody takes input,
  // nothing lands on a player, nothing is picked up and the radio waits.
  void step(f32 dt, std::span<const PlayerCommand> commands);
  // Lag compensation (a server's): keep where every Cyber was for the last
  // `ticks` steps, and resolve `player`'s shots this step against where they
  // stood `ticksBack` steps ago, as that player saw them.
  void keepHistory(u32 ticks) { historyLimit_ = ticks; }
  void setRewind(usize player, u32 ticksBack);
  void step(f32 dt, const PlayerCommand& command) { step(dt, std::span<const PlayerCommand>(&command, 1)); }

  // The cutscene the world is holding still for ("" none). It ends when its
  // shots have run (plus a little), or when skipped.
  [[nodiscard]] const std::string& cutscene() const noexcept { return cutscene_; }
  [[nodiscard]] bool cutscenePlaying() const noexcept { return !cutscene_.empty(); }
  void skipCutscene();

  // What happened since the last call, in order.
  [[nodiscard]] std::vector<MissionEvent> takeEvents();

  [[nodiscard]] const MissionDef& mission() const noexcept { return mission_; }
  [[nodiscard]] const ContentLibrary& content() const noexcept { return content_; }
  [[nodiscard]] const Site& site() const noexcept { return site_; }
  [[nodiscard]] std::span<const Collider> colliders() const noexcept { return colliders_; }
  [[nodiscard]] f32 spawnYawRadians() const noexcept;

  [[nodiscard]] std::span<const Operative> operatives() const noexcept { return players_; }
  [[nodiscard]] const Operative& operative(usize i) const { return players_.at(i); }
  // Player 0, for the single-player game and the tests.
  [[nodiscard]] const PlayerMotor& motor() const noexcept { return players_.front().motor; }
  [[nodiscard]] glm::vec3 playerFeet() const noexcept { return players_.front().feet; }
  [[nodiscard]] glm::vec3 playerEye() const noexcept { return players_.front().eye(); }
  [[nodiscard]] glm::vec3 previousPlayerFeet() const noexcept { return players_.front().previousFeet; }
  // What is in player 0's hands ("" while unarmed).
  [[nodiscard]] std::string heldWeapon() const;
  [[nodiscard]] const std::string& pickupNote() const noexcept { return players_.front().note; }
  // 0..1: how visible the pickup note is (it fades over its last 0.7 s).
  [[nodiscard]] f32 pickupNoteAlpha(usize player = 0) const noexcept;

  // The objective being worked on, or nothing once they are all done (or
  // on an arena, which has none).
  [[nodiscard]] const SiteObjective* objective() const noexcept;
  // What the HUD says: the objective (an arena's is the mission's own) and
  // the live line under it ("HOLD THE RING - 12 SECONDS", "CORES 1 OF 3").
  [[nodiscard]] std::string objectiveText() const;
  // ---- the online modes (../cpp/src/Game.cpp pvp / tuning)
  // The Pit and the Sump (mode = pvp): Striders against each other, no
  // Cybers; a down is three seconds and back up away from everyone; first
  // to the mission's score limit in downs wins.
  [[nodiscard]] bool pvp() const noexcept { return mission_.mode == "pvp"; }
  // The Tuning (mode = tuning): put Cybers down for their notes, bank them
  // at the tap in the middle; first side to the limit wins. Each side runs
  // its own copy of the arena: the server adds the two up (setTeamScores)
  // and sends screamers across (sendScreamers).
  [[nodiscard]] bool tuning() const noexcept { return mission_.mode == "tuning"; }
  [[nodiscard]] std::array<i32, 2> teamScores() const noexcept { return teamScore_; }
  void setTeamScores(std::array<i32, 2> scores) noexcept { teamScore_ = scores; }
  // Notes banked since the last call (the server's to add to the side's score).
  [[nodiscard]] i32 takeBanked() noexcept { return std::exchange(bankedPending_, 0); }
  void sendScreamers(i32 count);
  // Ends a match: the winner's name (a player, or a side).
  void endMatch(std::string winner);
  [[nodiscard]] const std::string& winner() const noexcept { return winner_; }
  void setTeam(usize player, u8 team) { players_.at(player).team = team; }
  // An open world's: the region `feet` stand in (the mission's name between them).
  [[nodiscard]] std::string regionAt(glm::vec3 feet) const;
  [[nodiscard]] const std::string& objectiveHint() const noexcept { return objectiveHint_; }
  [[nodiscard]] f32 objectiveClock() const noexcept { return objectiveClock_; }
  // Whether the marker belongs to the objective running now (it is lit).
  [[nodiscard]] bool markerLive(const SiteMarker& marker) const noexcept { return marker.objective == objectiveIndex_; }
  // The arrow for player `player`, or nothing to point at.
  [[nodiscard]] std::optional<Waypoint> waypoint(usize player = 0) const;
  // 0..1: how much of the waves is down (the radio's half-way line).
  [[nodiscard]] f32 waveProgress() const noexcept;
  // The boss, once it has come (null before, and on a mission without one).
  [[nodiscard]] const Hostile* boss() const noexcept;
  [[nodiscard]] bool bossPending() const noexcept { return bossPending_; }
  [[nodiscard]] usize objectiveIndex() const noexcept { return objectiveIndex_; }
  [[nodiscard]] bool complete() const noexcept { return complete_; }
  [[nodiscard]] bool failed() const noexcept { return failed_; }
  [[nodiscard]] bool triggerFired(std::string_view id) const noexcept;
  // At a station: the terminal or crew counter player `player` is close
  // enough to use (3.2 m, Station::kReach), or null.
  [[nodiscard]] const SiteTerminal* terminalInReach(usize player = 0) const noexcept;

  struct Pickup {
    WeaponDrop drop;
    std::string weaponId;  // "@issued" resolved
    u32 takenMask = 0;     // bit i: player i has it (each player takes their own)
    f32 bob = 0.0f;        // turns and bobs while it waits (radians)
    [[nodiscard]] bool takenBy(usize player) const noexcept { return (takenMask >> player) & 1u; }
  };
  [[nodiscard]] const std::vector<Pickup>& pickups() const noexcept { return pickups_; }
  struct Supply {
    glm::vec3 pos{0.0f};
    bool health = false;  // else ammo
    bool taken = false;
    f32 bob = 0.0f;
  };
  [[nodiscard]] const std::vector<Supply>& supplies() const noexcept { return supplies_; }
  struct Core {
    glm::vec3 pos{0.0f};
    std::string group;
    bool taken = false;
  };
  [[nodiscard]] const std::vector<Core>& cores() const noexcept { return cores_; }
  // A field weapon a kill dropped: each player takes their own.
  struct Loot {
    std::string weaponId;
    glm::vec3 pos{0.0f};
    u32 takenMask = 0;
    f32 bob = 0.0f;
  };
  [[nodiscard]] const std::vector<Loot>& loot() const noexcept { return loot_; }

  [[nodiscard]] std::span<const Hostile> hostiles() const noexcept { return hostiles_; }
  [[nodiscard]] usize hostilesLeft() const noexcept;  // not Gone
  [[nodiscard]] std::span<const Projectile> projectiles() const noexcept { return projectiles_; }

  [[nodiscard]] const std::string& commsSpeaker() const noexcept { return commsSpeaker_; }
  [[nodiscard]] const std::string& commsLine() const noexcept { return commsLine_; }
  [[nodiscard]] usize commsQueued() const noexcept { return commsQueue_.size(); }
  // 0..1: how visible the radio line is (0.35 s in, held, then 0.6 s out).
  [[nodiscard]] f32 commsAlpha() const noexcept;

  [[nodiscard]] f64 missionSeconds() const noexcept { return missionTime_; }
  [[nodiscard]] usize staticBodyCount() const noexcept;

  // ---- co-op
  // The server's view, for the clients. `lastCommands[i]`: the newest
  // command of player i applied.
  [[nodiscard]] WorldSnapshot snapshot(u32 tick, std::span<const u32> lastCommands) const;
  // A client's replica: everything from the snapshot except player
  // `local`'s body, which predictLocal moves (set it with setLocalBody when
  // reconciling). Emits the events a world running the rules would have.
  void applySnapshot(const WorldSnapshot& snap, usize local);
  // Turns this world into a client's replica of the server's: every player
  // but `local` stops being a body (create it with local + 1 players).
  void makeReplica(usize local);
  [[nodiscard]] bool replica() const noexcept { return replica_; }
  // Moves player `local` only: motor and physics, none of the rules.
  void predictLocal(f32 dt, usize local, const PlayerCommand& command);
  // Puts player `local`'s body somewhere, with that motor state.
  void setLocalBody(usize local, glm::vec3 feet, const PlayerMotor::State& motor);
  // Adds a player at the spawn (a client that joins late); returns its index.
  usize addPlayer(const Loadout& loadout);
  // A player whose client left: out of the fight (not drawn, not hunted, not
  // waited for), until rejoin().
  void setAbsent(usize player);
  // A client in an absent player's place: standing, with this loadout's
  // health, harness and guns (where the body is, it stays).
  void rejoin(usize player, const Loadout& loadout);
  // A replica's frame between snapshots: what fades fades (hit flashes, the
  // radio box), what turns turns, and the other players and the Cybers
  // glide to where the last snapshot put them instead of jumping there.
  void stepReplica(f32 dt);

  // Testing: puts player 0 somewhere at once (standing, still).
  void teleport(glm::vec3 feet, usize player = 0);
  // Testing: damage to a player as if a Cyber had landed it.
  void hurtOperative(usize player, f32 damage) { hurtPlayer(player, damage, players_.at(player).feet); }
  // Testing: a Cyber's health (0 kills it).
  void hurtHostile(usize index, f32 damage, usize byPlayer = 0);
  // Testing: every kill drops loot (the odds are 1).
  void setLootAlways(bool always) noexcept { lootAlways_ = always; }

 private:
  MissionWorld(const MissionDef& mission, const ContentLibrary& content, Site site)
      : mission_(mission), content_(content), site_(std::move(site)) {}
  [[nodiscard]] Status build(JobSystem* jobs, std::span<const Loadout> players);
  void equip(Operative& op, std::string_view weaponId);
  void fireComms(CommsTrigger trigger);
  void startCutscene(const std::string& id);
  void movePlayers(f32 dt, std::span<const PlayerCommand> commands);
  void updateWeapons(f32 dt, std::span<const PlayerCommand> commands);
  void updateProjectiles(f32 dt);
  void updateHostiles(f32 dt);
  void updateHealth(f32 dt);
  void damageHostile(usize index, f32 damage, bool headshot, glm::vec3 at, usize byPlayer);
  void hurtPlayer(usize player, f32 damage, glm::vec3 from);
  void revive(Operative& op);
  void useAbility(usize player);
  // PHASE STEP: the run starts (the draw), each step moves it on (the
  // dash, and what it puts down), and it ends.
  void startPhase(Operative& op);
  void updatePhase(f32 dt);
  void phaseBlink(usize player);
  void phaseStrike(usize player, glm::vec3 from, glm::vec3 to);
  void endPhase(usize player);
  void updateBreach(f32 dt);
  void breachBurst(usize player);
  void updateAegis(f32 dt);
  void maybeDropWeapon(const Hostile& h, usize byPlayer);
  usize addHostile(const EnemyType& type, glm::vec3 at, std::string group, std::string wakeOn = {},
                   bool boss = false, f32 hpMult = 1.0f);
  void spawnWaves();
  void pvpShot(usize shooter, glm::vec3 eye, glm::vec3 dir, const Weapon& w);
  // Moves every Cyber to where it was `ticksBack` steps ago (lag
  // compensation); returns where they are now, to put them back.
  [[nodiscard]] std::vector<glm::vec3> rewindHostiles(u32 ticksBack);
  void restoreHostiles(const std::vector<glm::vec3>& now);
  void pvpRespawn(usize player);
  void updateTuning(f32 dt);
  [[nodiscard]] glm::vec3 ringSpawn(f32 fraction);
  // An open world's (OpenWorld.h).
  void spawnWorldGroup(glm::vec3 near, f32 minDist, f32 maxDist);
  void updateOpenWorld(f32 dt);
  [[nodiscard]] glm::vec3 nearestLandingZone(glm::vec3 feet) const;
  void spawnBossIfReady();
  void spawnReinforcements(const SiteObjective& o);
  [[nodiscard]] bool groupClear(std::string_view group) const noexcept;
  [[nodiscard]] bool objectiveMet(const SiteObjective& o, f32 dt);
  void updateSequence(const SiteObjective& o, f32 dt);
  [[nodiscard]] bool anyoneInZone(const SiteObjective& o) const noexcept;
  void updateTriggers();
  void updateObjectives(f32 dt);
  void checkComplete();
  void finish();
  [[nodiscard]] f32 nextRandom() noexcept;  // the loot and reinforcement roll, 0..1
  void updatePickups(f32 dt);
  void updateComms(f32 dt);
  void readPlayers();  // feet and previousFeet from the bodies
  void emit(MissionEvent event);

  MissionDef mission_;
  const ContentLibrary& content_;
  Site site_;
  std::vector<Collider> colliders_;
  std::unique_ptr<physics::PhysicsWorld> physics_;
  std::unique_ptr<engine::PhysicsSystem> physicsSystem_;
  ecs::World world_;
  std::vector<Operative> players_;
  std::vector<ShotResult> shotBuffer_;

  std::vector<bool> triggerFired_;
  usize objectiveIndex_ = 0;
  bool complete_ = false, failed_ = false;
  bool replica_ = false;
  usize local_ = 0;                        // a replica's own player
  std::vector<glm::vec3> opTargets_, foeTargets_;  // a replica's: where the last snapshot put them
  f64 missionTime_ = 0.0;
  std::string cutscene_;
  f32 cutsceneLeft_ = 0.0f;

  std::vector<Pickup> pickups_;
  std::vector<Supply> supplies_;
  std::vector<Core> cores_;
  std::vector<Loot> loot_;
  u32 killCount_ = 0;  // every third kill drops health
  std::vector<Hostile> hostiles_;
  std::vector<Projectile> projectiles_;
  usize waveTotal_ = 0;      // the hostiles there from the start (the waves)
  bool bossPending_ = false;  // the mission has a boss that has not come yet
  i32 bossIndex_ = -1;
  u32 lootRng_ = 0x2545F491u;
  f32 worldSpawnT_ = 0.0f;
  u32 historyLimit_ = 0;
  std::deque<std::vector<glm::vec3>> history_;  // newest last: each step's Cyber positions
  std::vector<u32> rewind_;                     // per player, this step
  std::vector<f32> rewoundLift_;                // each Cyber's lift while a shot is rewound
  std::array<i32, 2> teamScore_{};
  i32 bankedPending_ = 0;
  f32 refillT_ = 0.0f;
  std::string winner_;
  bool lootAlways_ = false;
  std::vector<std::string> dropped_;  // loot already lying in this mission (one of each)

  // The objective running now.
  std::string objectiveHint_;
  f32 objectiveClock_ = 0.0f;
  f32 reinforceT_ = 4.0f;
  // A sequence stage: the taps, the order they must fall in, how far along.
  bool seqInit_ = false;
  std::vector<usize> seqTaps_;
  std::vector<glm::vec3> seqPos_;
  std::vector<i32> seqOrder_;
  std::vector<bool> seqDown_;
  usize seqStep_ = 0, seqSingIdx_ = 0;
  f32 seqSingT_ = 0.0f, seqWrongT_ = 0.0f;
  i32 seqLastSung_ = -1;

  struct QueuedBeat {
    i32 beat;  // into mission_.comms
    f32 at;
  };
  std::vector<QueuedBeat> commsQueue_;
  bool commsFired_[6] = {};
  f32 commsClock_ = 0.0f;
  f32 commsShown_ = 0.0f;
  f32 commsHold_ = 0.0f;
  i32 commsBeat_ = -1;
  std::string commsSpeaker_, commsLine_;

  std::vector<MissionEvent> events_;
};

}  // namespace playground::game::erebus
