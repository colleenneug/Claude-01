// =============================================================================
//  fog.glsl — atmospheric fog over a lit surface (render/Fog.h explains it).
//  Included after frame.glsl, by pbr.frag, in the HDR scene pass: so fogged
//  colour still blooms and is tone mapped with the rest.
//
//  fogAmount() must stay the exact twin of render::fogAmount() in Fog.h:
//  the tests render fogged pixels and compare them with the C++ numbers.
// =============================================================================

// 0 (clear) .. 1 (only fog) between the eye and `point`.
float fogAmount(vec3 eye, vec3 point) {
  if (frame.fogColour.w < 0.5) return 0.0;
  float density = frame.fogShape.x;
  float k = frame.fogShape.y;
  float base = frame.fogShape.z;
  float start = frame.fogShape.w;
  float end = frame.fogInscatter.w;

  vec3 ray = point - eye;
  float distance_ = length(ray);
  float past = distance_ - start;  // the part of the ray beyond the clear air
  if (past <= 0.0) return 0.0;
  vec3 direction = ray / distance_;

  float transmittance = 1.0;
  if (density > 0.0) {
    // Density added up exactly along the ray: the density at each end over
    // how fast it changes (see Fog.h); the mid-height form when that would
    // be near 0/0. Exponents capped: "very thick" never becomes NaN.
    float y0 = eye.y + direction.y * start - base;
    float y1 = point.y - base;
    float t = k * direction.y;
    float optical = abs(t * past) < 1e-3
        ? density * past * exp(min(-k * 0.5 * (y0 + y1), 80.0))
        : density * (exp(min(-k * y0, 80.0)) - exp(min(-k * y1, 80.0))) / t;
    transmittance *= exp(-max(optical, 0.0));
  }
  if (end > start) transmittance *= 1.0 - clamp(past / (end - start), 0.0, 1.0);
  return clamp(1.0 - transmittance, 0.0, 1.0);
}

// The surface's colour seen through the fog. Looking toward the sun, the
// haze glows with its colour (light scattered toward the eye).
vec3 applyFog(vec3 colour, vec3 eye, vec3 point) {
  float amount = fogAmount(eye, point);
  if (amount <= 0.0) return colour;
  vec3 direction = normalize(point - eye);
  float towardSun = max(dot(direction, -frame.sunDirection.xyz), 0.0);
  vec3 haze = frame.fogColour.rgb + frame.fogInscatter.rgb * pow(towardSun, 8.0);
  return mix(colour, haze, amount);
}
