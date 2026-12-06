#version 460
#extension GL_GOOGLE_include_directive : require
// =============================================================================
//  dof.frag — Erebus Cradle's depth-of-field blur (../cpp/shaders/dof.frag),
//  at half size.
//
//  The HDR image's alpha is each pixel's view depth (frame.glsl). The
//  circle of confusion grows from 0 at the focus distance to 1 at focus +
//  range (smoothstep); the blur radius is that times maxRadius half-size
//  pixels. 12 taps on two rings, 30 degrees apart, plus the centre. The
//  composite (tonemap.frag) blends this in by the same circle of confusion,
//  per full-size pixel, so edges of sharp things stay sharp.
//
//  push.a = (focus distance, focus range, max radius in pixels, 0)
//  push.b = (0, 0, this target's width, height)
// =============================================================================
#include "post_common.glsl"

layout(location = 0) out vec4 outColour;

void main() {
  vec2 target = push.b.zw;
  vec2 uv = gl_FragCoord.xy / target;
  vec4 centre = textureLod(source, uv, 0.0);
  float coc = smoothstep(push.a.x, push.a.x + push.a.y, centre.a);
  float radius = coc * push.a.z;
  vec3 sum = centre.rgb;
  for (int i = 0; i < 12; ++i) {
    float angle = float(i) * 0.5235988;    // 30 degrees apart
    float ring = i < 6 ? 0.55 : 1.0;       // two rings, not one
    vec2 offset = vec2(cos(angle), sin(angle)) * radius * ring / target;
    sum += textureLod(source, uv + offset, 0.0).rgb;
  }
  outColour = vec4(sum / 13.0, 1.0);
}
