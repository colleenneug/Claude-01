#version 460
// =============================================================================
//  overlay.frag — a HUD rectangle's colour, exactly as given.
//
//  Overlay colours are sRGB (the numbers a designer types). A _UNORM
//  swapchain stores what it is given, so they pass through (kEncodeSrgb,
//  set for _UNORM swapchains, as in sprite.frag); an _SRGB swapchain
//  encodes on write, so they are decoded to linear first and come out the
//  same. Alpha blends in the pipeline.
// =============================================================================

layout(constant_id = 0) const bool kEncodeSrgb = false;

layout(location = 0) in vec4 inColour;
layout(location = 0) out vec4 outColour;

vec3 decodeSrgb(vec3 encoded) {
  vec3 low = encoded / 12.92;
  vec3 high = pow((encoded + 0.055) / 1.055, vec3(2.4));
  return mix(high, low, lessThanEqual(encoded, vec3(0.04045)));
}

void main() {
  outColour = vec4(kEncodeSrgb ? inColour.rgb : decodeSrgb(inColour.rgb), inColour.a);
}
