// =============================================================================
//  erebus/Cutscenes.cpp — a mission's scene as an engine cutscene
//  (erebus/Cutscenes.h).
// =============================================================================

#include "playground/game/erebus/Cutscenes.h"

#include <format>

#include <glm/common.hpp>

namespace playground::game::erebus {
namespace {

// Text as a JSON string (quotes, backslashes and control characters escaped).
std::string jsonString(std::string_view text) {
  std::string out = "\"";
  for (const char ch : text) {
    switch (ch) {
      case '"': out += "\\\""; break;
      case '\\': out += "\\\\"; break;
      case '\n': out += "\\n"; break;
      case '\t': out += "\\t"; break;
      default:
        if (static_cast<unsigned char>(ch) < 0x20) out += std::format("\\u{:04x}", static_cast<unsigned>(ch));
        else out += ch;
    }
  }
  return out + "\"";
}

std::string_view easeName(engine::Ease ease) noexcept {
  switch (ease) {
    case engine::Ease::Linear: return "linear";
    case engine::Ease::In: return "in";
    case engine::Ease::Out: return "out";
    case engine::Ease::InOut: return "inOut";
  }
  return "inOut";
}

}  // namespace

Result<engine::CutsceneSequence> missionCutscene(const MissionDef& mission, std::string_view sceneId,
                                                 f32 fovDegrees) {
  const std::vector<CutsceneShot> shots = mission.scene(sceneId);
  if (shots.empty()) return fail(Errc::InvalidArgument, "mission \"{}\" has no scene \"{}\"", mission.id, sceneId);
  engine::CutsceneSequence sequence{.id = std::format("{}/{}", mission.id, sceneId)};
  f64 time = 0.0;
  for (usize i = 0; i < shots.size(); ++i) {
    const CutsceneShot& shot = shots[i];
    const f64 seconds = std::max(static_cast<f64>(shot.seconds), 1e-3);
    // The drift: half of the way toward the next shot, or nowhere for the last.
    glm::vec3 endFrom = shot.from;
    glm::vec3 endLook = shot.lookAt;
    if (i + 1 < shots.size()) {
      endFrom = glm::mix(shot.from, shots[i + 1].from, 0.5f);
      endLook = glm::mix(shot.lookAt, shots[i + 1].lookAt, 0.5f);
    }
    sequence.camera.push_back({.time = time, .position = shot.from,
                               .rotation = engine::lookRotation(shot.from, shot.lookAt), .fovDegrees = fovDegrees,
                               .ease = engine::Ease::InOut});
    sequence.camera.push_back({.time = time + seconds, .position = endFrom,
                               .rotation = engine::lookRotation(endFrom, endLook), .fovDegrees = fovDegrees,
                               .ease = engine::Ease::InOut});
    if (!shot.caption.empty()) {
      sequence.subtitles.push_back({.start = time, .end = time + seconds, .text = shot.caption});
    }
    time += seconds;
  }
  sequence.duration = time;
  if (Status s = sequence.validate(); !s) return tl::unexpected(std::move(s.error()));
  return sequence;
}

std::string toJson(const engine::CutsceneSequence& sequence) {
  std::string out = std::format("{{\n  \"id\": {},\n  \"duration\": {},\n  \"skippable\": {},\n  \"camera\": [",
                                jsonString(sequence.id), sequence.duration, sequence.skippable ? "true" : "false");
  for (usize i = 0; i < sequence.camera.size(); ++i) {
    const engine::CameraKey& k = sequence.camera[i];
    out += std::format("{}\n    {{\"time\": {}, \"position\": [{}, {}, {}], \"rotation\": [{}, {}, {}, {}], "
                       "\"fov\": {}, \"ease\": \"{}\"}}",
                       i == 0 ? "" : ",", k.time, k.position.x, k.position.y, k.position.z, k.rotation.w,
                       k.rotation.x, k.rotation.y, k.rotation.z, k.fovDegrees, easeName(k.ease));
  }
  out += "\n  ],\n  \"events\": [";
  for (usize i = 0; i < sequence.events.size(); ++i) {
    const engine::CutsceneEvent& e = sequence.events[i];
    out += std::format("{}\n    {{\"time\": {}, \"action\": {}, \"target\": {}, \"position\": [{}, {}, {}], "
                       "\"value\": {}, \"fireOnSkip\": {}}}",
                       i == 0 ? "" : ",", e.time, jsonString(e.action), jsonString(e.target), e.position.x, e.position.y,
                       e.position.z, e.value, e.fireOnSkip ? "true" : "false");
  }
  out += "\n  ],\n  \"subtitles\": [";
  for (usize i = 0; i < sequence.subtitles.size(); ++i) {
    const engine::Subtitle& s = sequence.subtitles[i];
    out += std::format("{}\n    {{\"start\": {}, \"end\": {}, \"speaker\": {}, \"text\": {}}}", i == 0 ? "" : ",",
                       s.start, s.end, jsonString(s.speaker), jsonString(s.text));
  }
  out += "\n  ]\n}\n";
  return out;
}

}  // namespace playground::game::erebus
