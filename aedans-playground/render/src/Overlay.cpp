// =============================================================================
//  Overlay.cpp — HUD rectangles and bitmap-font text (render/Overlay.h).
// =============================================================================

#include "playground/render/Overlay.h"

#include "playground/render/Font.h"

#include <algorithm>
#include <cmath>
#include <format>

#include <glm/common.hpp>

namespace playground::render::overlay {
namespace {

// Text pixels per font pixel for subtitles and prompts: 2 at 720p, 3 at
// 1080p, whole numbers so the text stays sharp.
f32 hudScale(glm::vec2 screen) noexcept { return std::max(1.0f, std::round(screen.y / 360.0f)); }

}  // namespace

f32 textWidth(std::string_view text, f32 scale) noexcept {
  if (text.empty()) return 0.0f;
  return static_cast<f32>(text.size()) * static_cast<f32>(kGlyphAdvance) * scale - scale;
}

void rect(OverlayList& out, glm::vec2 topLeft, glm::vec2 size, glm::vec4 colour) {
  if (size.x <= 0.0f || size.y <= 0.0f || colour.a <= 0.0f) return;
  out.push_back({.position = topLeft, .size = size, .colour = colour});
}

f32 text(OverlayList& out, std::string_view line, glm::vec2 topLeft, f32 scale, glm::vec4 colour) {
  if (scale <= 0.0f || colour.a <= 0.0f) return textWidth(line, scale);
  f32 x = topLeft.x;
  for (const char c : line) {
    if (const Glyph* glyph = findGlyph(c)) {
      for (u32 row = 0; row < kGlyphRows; ++row) {
        const u32 bits = glyph->rows[row];
        // Runs of lit columns: one rectangle each.
        u32 column = 0;
        while (column < kGlyphColumns) {
          const auto lit = [&](u32 col) { return (bits & (1u << (kGlyphColumns - 1 - col))) != 0; };
          if (!lit(column)) {
            ++column;
            continue;
          }
          const u32 start = column;
          while (column < kGlyphColumns && lit(column)) ++column;
          out.push_back({.position = {x + static_cast<f32>(start) * scale, topLeft.y + static_cast<f32>(row) * scale},
                         .size = {static_cast<f32>(column - start) * scale, scale},
                         .colour = colour});
        }
      }
    }
    x += static_cast<f32>(kGlyphAdvance) * scale;
  }
  return textWidth(line, scale);
}

void textCentred(OverlayList& out, std::string_view line, f32 centreX, f32 top, f32 scale, glm::vec4 colour) {
  // Whole pixels: a half-pixel start would smear every glyph across two columns.
  text(out, line, {std::round(centreX - textWidth(line, scale) * 0.5f), top}, scale, colour);
}

void textShadowed(OverlayList& out, std::string_view line, glm::vec2 topLeft, f32 scale, glm::vec4 colour) {
  text(out, line, topLeft + glm::vec2(scale), scale, {0.0f, 0.0f, 0.0f, colour.a * 0.8f});
  text(out, line, topLeft, scale, colour);
}

std::vector<std::string> wrap(std::string_view input, f32 scale, f32 maxWidth) {
  std::vector<std::string> lines;
  std::string line;
  usize i = 0;
  while (i <= input.size()) {
    const usize space = input.find(' ', i);
    const std::string_view word = input.substr(i, space == std::string_view::npos ? std::string_view::npos : space - i);
    std::string candidate = line.empty() ? std::string(word) : std::format("{} {}", line, word);
    if (!line.empty() && textWidth(candidate, scale) > maxWidth) {
      lines.push_back(std::move(line));
      line = std::string(word);
    } else {
      line = std::move(candidate);
    }
    if (space == std::string_view::npos) break;
    i = space + 1;
  }
  if (!line.empty()) lines.push_back(std::move(line));
  return lines;
}

void crosshair(OverlayList& out, glm::vec2 centre, glm::vec4 colour, bool hit) {
  // Erebus Cradle's numbers (Hud.cpp): a 9-pixel gap, 6-pixel ticks (8 on a
  // hit), 2 pixels thick, each over an outline one pixel larger all round.
  const glm::vec4 outline{0.0f, 0.0f, 0.0f, 0.55f * colour.a};
  const f32 gap = 9.0f;
  const f32 length = hit ? 8.0f : 6.0f;
  const f32 thick = 2.0f;
  const glm::vec2 c = glm::round(centre);
  const auto tick = [&](glm::vec2 at, glm::vec2 size) {
    rect(out, at - glm::vec2(1.0f), size + glm::vec2(2.0f), outline);
    rect(out, at, size, colour);
  };
  tick({c.x - gap - length, c.y - thick * 0.5f}, {length, thick});
  tick({c.x + gap, c.y - thick * 0.5f}, {length, thick});
  tick({c.x - thick * 0.5f, c.y - gap - length}, {thick, length});
  tick({c.x - thick * 0.5f, c.y + gap}, {thick, length});
  // The centre dot, as thick as the ticks (so it is centred on the same
  // pixel corner): the four ticks alone leave a hole where the shot goes.
  tick(c - glm::vec2(thick * 0.5f), glm::vec2(thick));
}

void letterbox(OverlayList& out, glm::vec2 screen, f32 amount) {
  amount = std::clamp(amount, 0.0f, 1.0f);
  if (amount <= 0.0f) return;
  const f32 bar = std::round(screen.y * 0.12f * amount);
  const glm::vec4 black{0.0f, 0.0f, 0.0f, 1.0f};
  rect(out, {0.0f, 0.0f}, {screen.x, bar}, black);
  rect(out, {0.0f, screen.y - bar}, {screen.x, bar}, black);
}

void subtitle(OverlayList& out, glm::vec2 screen, std::string_view speaker, std::string_view line, f32 opacity) {
  opacity = std::clamp(opacity, 0.0f, 1.0f);
  if (line.empty() || opacity <= 0.0f) return;
  const f32 scale = hudScale(screen);
  const f32 lineHeight = 12.0f * scale;
  const std::string label = speaker.empty() ? std::string() : std::format("{}: ", speaker);
  const f32 labelWidth = label.empty() ? 0.0f : textWidth(label, scale) + scale;  // + the trailing space's gap
  std::vector<std::string> lines = wrap(line, scale, screen.x * 0.8f - labelWidth);
  if (lines.empty()) return;

  f32 widest = 0.0f;
  for (usize i = 0; i < lines.size(); ++i) {
    widest = std::max(widest, textWidth(lines[i], scale) + (i == 0 ? labelWidth : 0.0f));
  }
  const f32 padding = 4.0f * scale;
  const f32 blockHeight = lineHeight * static_cast<f32>(lines.size()) - (lineHeight - textHeight(scale));
  const f32 top = std::round(screen.y * 0.81f - blockHeight);
  const f32 left = std::round((screen.x - widest) * 0.5f);
  rect(out, {left - padding * 2.0f, top - padding}, {widest + padding * 4.0f, blockHeight + padding * 2.0f},
       {0.0f, 0.0f, 0.0f, 0.55f * opacity});

  const glm::vec4 accent{1.0f, 0.85f, 0.45f, opacity};
  const glm::vec4 body{0.96f, 0.95f, 0.9f, opacity};
  for (usize i = 0; i < lines.size(); ++i) {
    const f32 lineWidth = textWidth(lines[i], scale) + (i == 0 ? labelWidth : 0.0f);
    glm::vec2 at{std::round((screen.x - lineWidth) * 0.5f), top + lineHeight * static_cast<f32>(i)};
    if (i == 0 && !label.empty()) {
      textShadowed(out, label, at, scale, accent);
      at.x += labelWidth;
    }
    textShadowed(out, lines[i], at, scale, body);
  }
}

void skipPrompt(OverlayList& out, glm::vec2 screen, std::string_view keys, f32 progress, std::string_view note) {
  const f32 scale = hudScale(screen);
  const std::string label = note.empty() ? std::format("HOLD {} TO SKIP", keys) : std::format("HOLD {} TO SKIP  {}", keys, note);
  const f32 width = textWidth(label, scale);
  const glm::vec2 at{std::round(screen.x - width - 14.0f * scale), std::round(screen.y - 20.0f * scale)};
  textShadowed(out, label, at, scale, {1.0f, 1.0f, 1.0f, 0.85f});
  const glm::vec2 bar{at.x, at.y + textHeight(scale) + 3.0f * scale};
  rect(out, bar, {width, 2.0f * scale}, {1.0f, 1.0f, 1.0f, 0.2f});
  rect(out, bar, {std::round(width * std::clamp(progress, 0.0f, 1.0f)), 2.0f * scale}, {1.0f, 0.85f, 0.35f, 0.95f});
}

}  // namespace playground::render::overlay
