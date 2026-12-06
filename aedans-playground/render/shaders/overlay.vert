#version 460
#extension GL_EXT_buffer_reference : require
// =============================================================================
//  overlay.vert — the HUD's rectangles (render/Overlay.h), all in one
//  instanced draw: vkCmdDraw(6, rectCount). Positions are screen pixels,
//  (0, 0) top-left, as Erebus Cradle's hud_text.vert takes them.
// =============================================================================

// Must match OverlayRectGpu in render/src/GpuLayout.h (std430).
struct Rect {
  vec4 rect;    // x, y (top-left), width, height: pixels
  vec4 colour;  // sRGB, straight alpha
};

layout(buffer_reference, std430, buffer_reference_align = 16) readonly buffer RectList {
  Rect rects[];
};

layout(push_constant) uniform Push {
  RectList rectList;
  vec2 screen;  // the framebuffer's size in pixels
} push;

layout(location = 0) out vec4 outColour;

const vec2 kCorners[6] = vec2[](
    vec2(0.0, 0.0), vec2(1.0, 0.0), vec2(1.0, 1.0),
    vec2(0.0, 0.0), vec2(1.0, 1.0), vec2(0.0, 1.0));

void main() {
  Rect rect = push.rectList.rects[gl_InstanceIndex];
  vec2 pixel = rect.rect.xy + kCorners[gl_VertexIndex] * rect.rect.zw;
  // The swapchain pass's viewport is flipped (y up), so the top row is +1.
  gl_Position = vec4(pixel.x / push.screen.x * 2.0 - 1.0, 1.0 - pixel.y / push.screen.y * 2.0, 0.0, 1.0);
  outColour = rect.colour;
}
