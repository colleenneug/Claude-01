#version 460
#extension GL_GOOGLE_include_directive : require
// =============================================================================
//  sky.frag — the environment, seen behind everything, and the sun's disk.
//
//  The environment cube at full detail (mip 0) in this pixel's direction.
//  The sun's disk is added here, from FrameData::sun, not baked into the
//  cube: it follows the light, and the bakes do not count it twice.
// =============================================================================
#include "frame.glsl"

layout(location = 0) in vec4 inNear;
layout(location = 1) in vec4 inFar;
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
  vec3 direction = normalize(inFar.xyz / inFar.w - inNear.xyz / inNear.w);
  vec3 colour = textureLod(environmentMap, direction, 0.0).rgb;
  // The sun: about two and a half times its real size (0.53 degrees), so
  // it reads on screen; a soft edge so it is not a hard-edged coin.
  float c = dot(direction, -frame.sunDirection.xyz);
  colour += frame.sunColour.rgb * 12.0 * smoothstep(0.99990, 0.99997, c);
  // Alpha carries depth for depth of field (pbr.frag): the sky is as far as it gets
  // (the largest 16-bit float).
  outColour = vec4(safeHdr(colour), kSkyDepth);  // linear HDR: tone mapped by the composite pass
}
