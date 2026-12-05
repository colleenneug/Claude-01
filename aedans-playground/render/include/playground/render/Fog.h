#pragma once
// =============================================================================
//  playground/render/Fog.h — atmospheric fog: air between the eye and a
//  surface, thickening with distance and pooling low down.
//
//  Applied in the HDR scene pass (render/shaders/fog.glsl, from pbr.frag) to
//  every mesh, before bloom and tone mapping. It is Erebus Cradle's fog
//  (../cpp/shaders/composite.frag), with clear air near the camera and an
//  optional far limit added:
//
//  HEIGHT FOG (exponential). The air's density at height y is
//      density * exp(-heightFalloff * (y - baseHeight)),
//  so haze is thick in low ground and thins as you climb. How much light is
//  lost along the ray from the eye is that density added up (integrated)
//  along the part of the ray past `startDistance`, worked out exactly (no
//  steps): see fogAmount below. Transmittance (what gets through) is
//  exp(-that sum).
//
//  DISTANCE LIMIT (linear). With endDistance > startDistance, a second,
//  plain ramp from clear at startDistance to solid at endDistance, so
//  everything at endDistance or beyond is fully fog coloured (the classic
//  "far plane hidden in haze"). endDistance = 0 turns it off; density = 0
//  leaves only it (classic linear fog).
//
//  The two multiply, as two layers of air in a row would:
//      fog = 1 - transmittance(height) * transmittance(linear)
//      colour = mix(surface, fogColour, fog)
//  where fogColour also glows sun-coloured looking toward the sun
//  (`sunInscatter`: light scattered toward the eye by the haze).
//
//  The sky (FrameData::drawSky) is not fogged, as in Erebus Cradle: it is
//  at infinite distance and carries its own horizon. Sprites are not either.
// =============================================================================

#include "playground/core/Types.h"

#include <algorithm>
#include <cmath>

#include <glm/geometric.hpp>
#include <glm/vec3.hpp>

namespace playground::render {

struct FogSettings {
  bool enabled = false;
  glm::vec3 colour{0.42f, 0.30f, 0.34f};  // linear RGB: Erebus Cradle's default dusk haze
  f32 density = 0.018f;                   // light lost per metre at baseHeight (0 = no height fog)
  f32 heightFalloff = 0.05f;              // per metre climbed, density shrinks by e^-this (0 = the same at any height)
  f32 baseHeight = -1.0f;                 // where the density is `density`, world y
  f32 startDistance = 0.0f;               // clear air nearer than this, metres
  f32 endDistance = 0.0f;                 // fully fogged from here on, metres (0 = no limit)
  f32 sunInscatter = 0.9f;                // sun-coloured glow toward the sun, x the sun's colour (0 = none)
};

// How much fog lies between `eye` and `point`, 0 (clear) .. 1 (only fog):
// the exact CPU twin of fogAmount() in render/shaders/fog.glsl.
//
// The height part: along the ray past the clear air, from height y0 (where
// the fog starts) to y1 (the point), climbing d.y per metre over L metres,
// the density added up is exactly
//   integral of density * exp(-k (y - base)) ds
//     = density * (exp(-k (y0 - base)) - exp(-k (y1 - base))) / (k d.y)
// (k = heightFalloff): the density at each end, over how fast it changes.
// When k d.y L is tiny (a level ray, or no falloff) that is a near-0/near-0
// ratio, so it becomes density * L * exp(-k (mid-height - base)) instead,
// correct to a few parts in a hundred million there. Exponents are capped,
// so a ray from thin air down through very thick air comes out solid fog,
// never infinity minus infinity (NaN).
[[nodiscard]] inline f32 fogAmount(const FogSettings& fog, glm::vec3 eye, glm::vec3 point) noexcept {
  if (!fog.enabled) return 0.0f;
  const glm::vec3 ray = point - eye;
  const f32 distance = glm::length(ray);
  const f32 start = std::max(fog.startDistance, 0.0f);
  const f32 past = distance - start;  // how much of the ray is past the clear air
  if (past <= 0.0f) return 0.0f;
  const glm::vec3 direction = ray / distance;

  f32 transmittance = 1.0f;
  if (fog.density > 0.0f) {
    const f32 k = std::max(fog.heightFalloff, 0.0f);
    const f32 y0 = eye.y + direction.y * start - fog.baseHeight;  // heights above the base
    const f32 y1 = point.y - fog.baseHeight;
    const f32 t = k * direction.y;
    f32 optical = 0.0f;
    if (std::fabs(t * past) < 1e-3f) {
      optical = fog.density * past * std::exp(std::min(-k * 0.5f * (y0 + y1), 80.0f));
    } else {
      optical = fog.density * (std::exp(std::min(-k * y0, 80.0f)) - std::exp(std::min(-k * y1, 80.0f))) / t;
    }
    transmittance *= std::exp(-std::max(optical, 0.0f));
  }
  if (fog.endDistance > start) {
    transmittance *= 1.0f - std::clamp(past / (fog.endDistance - start), 0.0f, 1.0f);
  }
  return std::clamp(1.0f - transmittance, 0.0f, 1.0f);
}

}  // namespace playground::render
