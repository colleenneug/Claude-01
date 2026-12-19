#pragma once
// =============================================================================
//  Quality.h — Erebus Cradle's graphics quality (the original's quality
//  tiers): LOW (no shadows, no bloom, few lamps, no dust, plain stone, the
//  scene drawn at 2/3 size), MEDIUM (two
//  shadow cascades, nearer), HIGH (everything). F9 cycles it in any scene;
//  --quality low|medium|high picks it at start.
// =============================================================================

#include "playground/core/Types.h"

#include <string_view>

namespace playground::app {

enum class Quality : u8 { Low, Medium, High };

// LOW draws the 3D scene at this fraction of the window's size (under half
// the pixels) and stretches it to fit; the HUD stays sharp.
inline constexpr f32 kLowRenderScale = 0.67f;

// The one setting for the whole app.
[[nodiscard]] inline Quality& quality() noexcept {
  static Quality q = Quality::High;
  return q;
}

[[nodiscard]] inline const char* qualityName(Quality q) noexcept {
  return q == Quality::Low ? "LOW" : q == Quality::Medium ? "MEDIUM" : "HIGH";
}

[[nodiscard]] inline bool parseQuality(std::string_view text, Quality& out) noexcept {
  if (text == "low") out = Quality::Low;
  else if (text == "medium") out = Quality::Medium;
  else if (text == "high") out = Quality::High;
  else return false;
  return true;
}

inline void cycleQuality() noexcept {
  Quality& q = quality();
  q = q == Quality::High ? Quality::Low : q == Quality::Low ? Quality::Medium : Quality::High;
}

}  // namespace playground::app
