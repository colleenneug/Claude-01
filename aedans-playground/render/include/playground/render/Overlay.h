#pragma once
// =============================================================================
//  playground/render/Overlay.h — the in-game HUD as plain rectangles:
//  bitmap-font text, crosshairs, bars, letterbox, subtitles. No ImGui.
//
//  Everything is a list of solid screen rectangles (FrameData::overlay).
//  The renderer draws the whole list with ONE instanced draw, after the
//  composite and the sprites and before the developer UI: crisp, not tone
//  mapped, not fogged, not blurred by depth of field.
//
//  COORDINATES are framebuffer pixels, (0, 0) at the TOP-LEFT, y down (as
//  in Erebus Cradle's Hud.cpp). COLOURS are sRGB with straight alpha, the
//  numbers a designer types (Erebus Cradle's HUD values carry over as they
//  are); the shader converts for the swapchain.
//
//  TEXT uses the 5x7 font (render/Font.h). `scale` is pixels per font
//  pixel: a glyph is 5 x 7 * scale pixels, and glyphs are 6 * scale apart.
//  Each run of lit pixels in a glyph row becomes one rectangle, so an "E"
//  is 5 rectangles, not 17. Whole-number scales at whole-pixel positions
//  give perfectly sharp text.
// =============================================================================

#include "playground/core/Types.h"

#include <string>
#include <string_view>
#include <vector>

#include <glm/vec2.hpp>
#include <glm/vec4.hpp>

namespace playground::render {

struct OverlayRect {
  glm::vec2 position{0.0f};  // top-left corner, pixels
  glm::vec2 size{0.0f};      // width, height, pixels
  glm::vec4 colour{1.0f};    // sRGB, straight alpha
};

using OverlayList = std::vector<OverlayRect>;

namespace overlay {

// Width in pixels of one line of text: 6 * scale per character, minus the
// last gap (Erebus Cradle's Hud::textWidth).
[[nodiscard]] f32 textWidth(std::string_view text, f32 scale) noexcept;
// Height of one line of glyphs: 7 * scale.
[[nodiscard]] constexpr f32 textHeight(f32 scale) noexcept { return 7.0f * scale; }

void rect(OverlayList& out, glm::vec2 topLeft, glm::vec2 size, glm::vec4 colour);

// One line, its top-left corner at `topLeft`. Returns its width.
f32 text(OverlayList& out, std::string_view text, glm::vec2 topLeft, f32 scale, glm::vec4 colour);
// One line, centred on `centreX`, its top at `top`.
void textCentred(OverlayList& out, std::string_view text, f32 centreX, f32 top, f32 scale, glm::vec4 colour);
// The same with a 1-font-pixel drop shadow down and to the right, so it
// reads over any background.
void textShadowed(OverlayList& out, std::string_view text, glm::vec2 topLeft, f32 scale, glm::vec4 colour);

// Splits `text` into lines no wider than `maxWidth` at this scale, at
// spaces (a single word wider than that gets a line of its own).
[[nodiscard]] std::vector<std::string> wrap(std::string_view text, f32 scale, f32 maxWidth);

// Erebus Cradle's weapon crosshair: four ticks around a centre dot, each
// over a dark outline (readable on bright ground). `hit`: the brighter,
// longer hit-marker version.
void crosshair(OverlayList& out, glm::vec2 centre, glm::vec4 colour, bool hit = false);

// Black bars top and bottom: `amount` 0 (none) .. 1 (12% of the height each).
void letterbox(OverlayList& out, glm::vec2 screen, f32 amount);

// A line of dialogue near the bottom, centred and wrapped, on a dark band:
// "SPEAKER: text" with the speaker in the accent colour. `opacity` fades it.
void subtitle(OverlayList& out, glm::vec2 screen, std::string_view speaker, std::string_view text,
              f32 opacity = 1.0f);

// "HOLD <keys> TO SKIP" in the bottom-right corner, over a bar filling with
// `progress` (0..1).
void skipPrompt(OverlayList& out, glm::vec2 screen, std::string_view keys, f32 progress, std::string_view note = {});

}  // namespace overlay
}  // namespace playground::render
