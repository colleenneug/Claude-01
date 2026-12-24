#version 460
#extension GL_GOOGLE_include_directive : require
// =============================================================================
//  particle.frag — a soft disc of light (Erebus Cradle's motes.frag edge),
//  fogged like the meshes.
//
//  Blended PREMULTIPLIED: result = this.rgb + behind * (1 - this.a). With
//  opacity 0 that is pure added light (sparks, dust: order does not
//  matter); with opacity 1 it covers what is behind. Only colour is written:
//  the HDR image's alpha keeps the depth behind (frame.glsl kSkyDepth).
//
//  kDepthOnly (the second draw, only with depth of field on): alpha only,
//  blended with MIN, so where a particle is solid the HDR image's depth
//  becomes the particle's, if nearer. Depth of field then blurs a mote in
//  front of the sky by the mote's distance, not the sky's.
// =============================================================================
#include "frame.glsl"
#include "fog.glsl"

layout(location = 0) in vec2 inCorner;
layout(location = 1) in vec4 inColour;
layout(location = 2) in vec3 inWorldPosition;

layout(constant_id = 0) const bool kDepthOnly = false;

layout(location = 0) out vec4 outColour;

// A real GPU can turn a rare edge case (a highlight brighter than a 16-bit
// float holds, a 0/0) into inf or NaN. One such pixel is harmless alone, but
// the bloom blur smears it into big coloured blobs, so HDR values are made
// finite, non-negative and in range before they are stored or blurred.
//
// The test reads the number's bits, not isnan()/isinf(): some drivers (older
// Intel ones) compile on the promise that NaN never happens and fold isnan()
// to false, which let the blobs through. Integer bit tests cannot be folded:
// all exponent bits set means inf or NaN.
bool notFinite(vec3 c) {
  uvec3 exponent = floatBitsToUint(c) & uvec3(0x7f800000u);
  return any(equal(exponent, uvec3(0x7f800000u)));
}
vec3 safeHdr(vec3 c) {
  if (notFinite(c)) return vec3(0.0);
  return clamp(c, vec3(0.0), vec3(60000.0));
}

void main() {
  // 1 in the middle, fading to 0 at the rim. (smoothstep with its edges the
  // wrong way round is undefined in GLSL: some GPUs then draw squares.)
  float mask = clamp(1.0 - smoothstep(0.15, 1.0, length(inCorner)), 0.0, 1.0);
  if (kDepthOnly) {
    if (mask < 0.5) discard;  // only the solid middle: the faint rim keeps what is behind
    outColour = vec4(0.0, 0.0, 0.0, viewDepth(inWorldPosition));
    return;
  }
  if (mask <= 0.001) discard;
  float fog = fogAmount(frame.cameraPosition.xyz, inWorldPosition);
  float opacity = inColour.a;
  // Added light fades into the haze; covering particles turn fog coloured.
  vec3 colour = inColour.rgb * (1.0 - fog) + frame.fogColour.rgb * fog * opacity;
  outColour = vec4(safeHdr(colour * mask), clamp(opacity * mask, 0.0, 1.0));
}
