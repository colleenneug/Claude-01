#pragma once
// =============================================================================
//  playground/game/erebus/Cutscenes.h — a mission's `scene` lines as one of
//  this engine's cutscenes (engine/Cutscene.h).
//
//  Erebus Cradle plays a scene (../cpp/src/Cutscene.cpp) as a run of held
//  shots: each starts at its own camera position and, if another shot
//  follows, drifts half of the way toward that one's position and look-at
//  point (smoothstep), then CUTS to it. Its caption is under it throughout.
//  The last shot holds still.
//
//  As an engine::CutsceneSequence that is, per shot, a camera key at its
//  start and one at its end (the drift, eased in and out), and the next
//  shot's first key at the same time as this one's last: two keys at the
//  same time are a cut. Each caption is a subtitle for its shot. The result
//  plays on CutscenePlayer like any other cutscene (skippable by holding
//  Space or Escape, blended back to the player's eyes when it ends), and
//  toJson() writes it in the cutscene file format (assets/cutscenes).
// =============================================================================

#include "playground/core/Result.h"
#include "playground/engine/Cutscene.h"
#include "playground/game/erebus/Content.h"

#include <string>
#include <string_view>

namespace playground::game::erebus {

// Erebus Cradle's camera: 68 degrees vertically, unaimed (Camera::fovHip).
inline constexpr f32 kCutsceneFovDegrees = 68.0f;

// The scene `sceneId` of `mission`. Fails if the mission has no such scene.
[[nodiscard]] Result<engine::CutsceneSequence> missionCutscene(const MissionDef& mission, std::string_view sceneId,
                                                               f32 fovDegrees = kCutsceneFovDegrees);

// A sequence in the cutscene file format (engine::CutsceneSequence::fromJson
// reads it back).
[[nodiscard]] std::string toJson(const engine::CutsceneSequence& sequence);

}  // namespace playground::game::erebus
