#pragma once
// =============================================================================
//  playground/game/erebus/Sounds.h — every sound Erebus Cradle makes
//  (../cpp/src/Audio.h), synthesised the original's way: noise, sines,
//  saws, an envelope and a one-pole filter, a handful of each per effect.
//  No files and no device here: mono 48 kHz buffers the app hands to the
//  engine's mixer (app/ErebusAudio.h).
// =============================================================================

#include "playground/core/Types.h"

#include <string_view>
#include <vector>

namespace playground::game::erebus {

inline constexpr u32 kSoundRate = 48000;

enum class Sfx : u8 {
  // weapons, one report per silhouette
  FirePistol, FireRifle, FireCarbine, FireSmg, FireShotgun, FireMarksman, FireInduction,
  FireSniper, FireLmg, FireRocket, FireGrenade, Explosion,
  DryFire, ReloadOut, ReloadIn, WeaponSwap,
  // your rounds landing
  Hit, Headshot, Kill, HitMetal,
  // hostiles
  DroneShot, ThrallShriek, WardenShot, MarauderShot, ScarabSkitter, ColossusSlam,
  ConductorChord, HostileWake, DeathOrganic, DeathMech, StructureDown, BossDeath,
  // you
  Footstep, Jump, Land, Slide, Hurt, Downed, Revive, Heal, ShieldBreak,
  AbilityBarrier, AbilityBreach, AbilityPhase, AbilityReady,
  // things on the floor
  PickupAmmo, PickupHealth, PickupWeapon, PickupCore, LootDrop,
  // the mission
  ObjectiveDone, HoldTick, TapNote, WrongNote, MissionComplete, MissionFailed, BossSpawn, Promotion,
  Comms, Cutscene,
  // menus and people
  UiMove, UiSelect, UiBack, UiDeny, Buy, Sell, Talk, BountyDone,
  // ships and stations
  Boost, Dock, Undock, Door, Warp,
  Count
};

// Continuous sounds: started, steered and stopped rather than fired. Each
// joins end to start without a click.
enum class Loop : u8 { Engine, Uplink, Heartbeat, MissionAmbience, StationHum, Count };

// The effect's samples (mono, kSoundRate), made once on first use.
[[nodiscard]] const std::vector<f32>& sound(Sfx s);
[[nodiscard]] const std::vector<f32>& loopSound(Loop l);
[[nodiscard]] const char* sfxName(Sfx s) noexcept;

// A gun's report, from its silhouette (WeaponDef::shape).
[[nodiscard]] Sfx fireSound(std::string_view shape) noexcept;

}  // namespace playground::game::erebus
