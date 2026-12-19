// =============================================================================
//  procedural.glsl — Erebus Cradle's procedural surfaces (render::MaterialType),
//  ported from ../cpp/shaders/pbr.frag. Included by pbr.frag.
//
//  Nothing here samples a texture: every pattern is noise computed from the
//  point's world position (or, for planets, its normal's direction), so a
//  surface needs no texture coordinates and the pattern is fixed in the
//  world. Three ideas carry it:
//    - VALUE NOISE and FBM (several octaves of it added up), from a hash;
//    - TRIPLANAR projection: the noise is taken three times, along x, y and
//      z, and mixed by how much the normal faces each axis, so walls,
//      floors and ceilings all get an undistorted pattern;
//    - FOOTPRINT FADING instead of mipmaps: noise has no smaller copies to
//      fall back on far away, so each octave (and each panel pattern) fades
//      to its average once a pixel covers more than one of its cells
//      (fwidth = how fast a value changes from this pixel to the next),
//      which is what stops distant surfaces shimmering.
//
//  The material type is the same for a whole draw, so the branches in
//  pbr.frag are taken alike by every pixel of a triangle: derivatives
//  (fwidth, dFdx) stay valid inside them.
// =============================================================================

// Material types: must match render::MaterialType (Resources.h).
const int kSurfaceTextured = 0;
const int kSurfaceArmour = 1;
const int kSurfaceTerrain = 2;
const int kSurfaceEmissive = 3;
const int kSurfaceRock = 4;
const int kSurfacePlanet = 5;

// ------------------------------------------------------------------ noise
float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

float valueNoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash21(i), b = hash21(i + vec2(1, 0));
  float c = hash21(i + vec2(0, 1)), d = hash21(i + vec2(1, 1));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// Three octaves, each faded toward its average (0.5) once one pixel spans
// more than about a cell of it.
float fbm(vec2 p) {
  const float amps[3] = float[3](0.55, 0.28, 0.17);
  const float freqs[3] = float[3](1.0, 2.3, 5.1);
  float sum = 0.0;
  for (int i = 0; i < 3; i++) {
    vec2 pf = p * freqs[i];
    float footprint = fwidth(pf.x) + fwidth(pf.y);
    float fade = clamp(1.5 - footprint, 0.0, 1.0);
    sum += mix(0.5, valueNoise(pf), fade) * amps[i];
  }
  return sum;
}

// 3D noise for planets, which are shaded by direction, not position: noise
// tuned for metre-sized detail would smear into a few vast patches on a
// globe hundreds of metres across.
float hash31(vec3 p) {
  p = fract(p * 0.3183099 + vec3(0.1, 0.2, 0.3));
  p *= 17.0;
  return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float valueNoise3(vec3 p) {
  vec3 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float n000 = hash31(i), n100 = hash31(i + vec3(1, 0, 0));
  float n010 = hash31(i + vec3(0, 1, 0)), n110 = hash31(i + vec3(1, 1, 0));
  float n001 = hash31(i + vec3(0, 0, 1)), n101 = hash31(i + vec3(1, 0, 1));
  float n011 = hash31(i + vec3(0, 1, 1)), n111 = hash31(i + vec3(1, 1, 1));
  return mix(mix(mix(n000, n100, f.x), mix(n010, n110, f.x), f.y),
             mix(mix(n001, n101, f.x), mix(n011, n111, f.x), f.y), f.z);
}

float fbm3(vec3 p) {
  float sum = 0.0, amp = 0.5, freq = 1.0;
  for (int i = 0; i < 5; i++) {
    sum += valueNoise3(p * freq) * amp;
    freq *= 2.07;
    amp *= 0.5;
  }
  return sum;
}

// --------------------------------------------------------------- triplanar
// How much each axis-aligned projection counts: sharpened (power 5) so the
// change-over between faces is a narrow band, not a smear across a cube.
vec3 triplanarWeights(vec3 n) {
  vec3 w = pow(abs(n), vec3(5.0));
  return w / max(w.x + w.y + w.z, 1e-5);
}

float triplanarHeight(vec3 p, vec3 w, float scale) {
  return fbm(p.yz * scale) * w.x + fbm(p.xz * scale) * w.y + fbm(p.xy * scale) * w.z;
}

// A bump from a noise height field: the field's slope across the surface,
// measured by small steps, tilts the normal (Blinn's bump mapping), faded
// out once a pixel covers more than one bump.
vec3 bumpedNormal(vec3 n, vec3 p, float scale, float strength) {
  vec3 w = triplanarWeights(n);
  // The step must be small next to the finest octave (5.1 x scale), or the
  // two samples land in unrelated noise and the "slope" is static.
  float eps = 0.12 / max(scale * 5.1, 1.0);
  float h0 = triplanarHeight(p, w, scale);
  float hx = triplanarHeight(p + vec3(eps, 0, 0), w, scale) - h0;
  float hy = triplanarHeight(p + vec3(0, eps, 0), w, scale) - h0;
  float hz = triplanarHeight(p + vec3(0, 0, eps), w, scale) - h0;
  vec3 gradient = vec3(hx, hy, hz) / eps;
  gradient -= n * dot(gradient, n);  // only the part across the surface
  float footprint = fwidth(p.x) + fwidth(p.y) + fwidth(p.z);
  float fade = clamp(1.0 - footprint * scale * 2.5, 0.0, 1.0);
  return normalize(n - gradient * strength * fade);
}

// ------------------------------------------------------------------ armour
// Painted plates 0.55 m across: dark seams, a colour drift per plate,
// and chips of bare metal where the paint has worn (more near seams).
struct SurfaceSample {
  vec3 albedo;
  float metallic;
  float roughness;
  vec3 normal;
};

// 1 on a seam, 0 on a plate. g is 0 in the MIDDLE of each `cell`-sized
// square of the world, so the seams run through those middles: plates sit
// on the world grid offset by half a cell (seams at x = 0.275 + k 0.55 m
// for 0.55 m plates). Erebus Cradle's own comment has this the other way
// round; the pattern is ported as it renders.
float panelSeam(vec2 uv, float cell) {
  vec2 g = abs(fract(uv / cell) - 0.5) * 2.0;
  return 1.0 - smoothstep(0.0, 0.12, min(g.x, g.y));
}

SurfaceSample shadeArmour(vec3 p, vec3 n, vec3 tint, float baseMetallic, float baseRoughness, float wear) {
  vec3 w = triplanarWeights(n);
  const float cell = 0.55;
  vec2 uvX = p.yz, uvY = p.xz, uvZ = p.xy;
  float seam = panelSeam(uvX, cell) * w.x + panelSeam(uvY, cell) * w.y + panelSeam(uvZ, cell) * w.z;

  // Keyed to each plate's own cell, so drift and chips belong to a plate.
  vec2 cellX = floor(uvX / cell), cellY = floor(uvY / cell), cellZ = floor(uvZ / cell);
  float drift = (hash21(cellX) - 0.5) * w.x + (hash21(cellY) - 0.5) * w.y + (hash21(cellZ) - 0.5) * w.z;
  float fine = triplanarHeight(p, w, 6.0);
  float chip = smoothstep(0.55, 0.9, fine + seam * 0.4) * clamp(wear, 0.0, 1.6);

  // The grid is a step pattern with no filtering: once a pixel spans a
  // plate, fade the plate detail out, as a far-off hull reads as uniform.
  float footprint = fwidth(uvX.x) * w.x + fwidth(uvY.x) * w.y + fwidth(uvZ.x) * w.z +
                    fwidth(uvX.y) * w.x + fwidth(uvY.y) * w.y + fwidth(uvZ.y) * w.z;
  float detail = clamp(1.0 - footprint / cell * 1.4, 0.0, 1.0);
  seam *= detail;
  drift *= detail;
  chip *= detail;

  vec3 bare = mix(tint, vec3(0.72, 0.74, 0.77), 0.7);
  vec3 albedo = mix(tint * (1.0 + drift * 0.12), bare, chip * 0.6);
  albedo *= 1.0 - seam * 0.35;  // grime in the seams

  SurfaceSample s;
  s.albedo = albedo;
  // Paint is not metal; the chips are.
  s.metallic = clamp(mix(baseMetallic * 0.55, baseMetallic, chip), 0.0, 1.0);
  s.roughness = clamp(baseRoughness + seam * 0.18 + fine * 0.06 * detail, 0.03, 1.0);
  // Flat normal, as in Erebus Cradle: a finite-difference bump on large
  // armoured walls still shimmered at grazing angles.
  s.normal = n;
  return s;
}

// ----------------------------------------------------------------- terrain
// Two stone layers (a coarse base and a finer, warmer one) mixed by the
// vertex's weight, with a fine bump layered on top of both ("whiteout"
// blend: both sets of bumps survive).
SurfaceSample shadeTerrain(vec3 p, vec3 n, vec3 tint, float blend) {
  vec3 w = triplanarWeights(n);
  float base = triplanarHeight(p, w, 0.35);
  float layer = triplanarHeight(p * 1.7, w, 0.9);
  vec3 tintB = tint * vec3(1.12, 1.04, 0.92) + vec3(0.03);

  SurfaceSample s;
  s.albedo = mix(tint * (0.82 + base * 0.36), tintB * (0.82 + layer * 0.36), blend);
  vec3 coarse = normalize(mix(bumpedNormal(n, p, 0.35, 0.9), bumpedNormal(n, p * 1.7, 0.9, 1.0), blend));
  vec3 detail = bumpedNormal(n, p, 1.6, 0.45);
  s.normal = normalize(coarse + detail - n);
  s.roughness = clamp(0.90 + (fbm(p.xz * 0.4) - 0.5) * 0.08, 0.75, 1.0);
  s.metallic = 0.0;
  return s;
}

// ------------------------------------------------------------------ simple
// The cheap stand-in for rock and terrain on slow GPUs (frame.environment.w):
// one noise lookup on the plane the surface mostly faces, a flat normal. The
// full versions below take hundreds of noise lookups per pixel for the bumps.
SurfaceSample shadeSimple(vec3 p, vec3 n, vec3 tint, float roughness) {
  vec3 a = abs(n);
  vec2 uv = a.x > a.y && a.x > a.z ? p.yz : (a.y > a.z ? p.xz : p.xy);
  SurfaceSample s;
  s.albedo = tint * (0.8 + fbm(uv * 0.6) * 0.5);
  s.normal = n;
  s.roughness = clamp(roughness, 0.6, 1.0);
  s.metallic = 0.0;
  return s;
}

// -------------------------------------------------------------------- rock
SurfaceSample shadeRock(vec3 p, vec3 n, vec3 tint, float baseRoughness) {
  vec3 w = triplanarWeights(n);
  SurfaceSample s;
  s.albedo = tint * (0.8 + triplanarHeight(p, w, 0.6) * 0.5);
  s.normal = bumpedNormal(n, p, 2.4, 1.1);
  s.roughness = clamp(baseRoughness + (fbm(p.xz) - 0.5) * 0.06, 0.6, 1.0);
  s.metallic = 0.0;
  return s;
}

// ------------------------------------------------------------------ planet
// Land from two scales of direction-space noise (the coarse one decides
// land or low ground, the fine one roughens the coast), weather bands by
// latitude, and ragged ice caps that are smoother than the rock.
SurfaceSample shadePlanet(vec3 n, vec3 lowTint, vec3 landTint, float capExtent) {
  vec3 dir = normalize(n);
  float coarse = fbm3(dir * 2.3);
  float fine = fbm3(dir * 7.5 + vec3(11.3));
  float land = clamp(coarse * 0.78 + fine * 0.22, 0.0, 1.0);
  float lat = dir.y;
  float bands = 0.5 + 0.5 * sin(lat * 9.0 + fbm3(dir * 3.1) * 3.0);

  SurfaceSample s;
  // From the tint (low ground, sea) toward secondaryColour (continents).
  s.albedo = mix(lowTint, landTint, smoothstep(0.38, 0.62, land)) * (0.88 + 0.24 * bands);
  s.roughness = 0.92;
  if (capExtent > 0.001) {
    float capEdge = 1.0 - capExtent;
    float cap = clamp(smoothstep(capEdge, capEdge + 0.22, abs(lat) - (fine - 0.5) * 0.18), 0.0, 1.0);
    s.albedo = mix(s.albedo, vec3(0.92, 0.95, 1.0), cap);
    s.roughness = mix(0.92, 0.55, cap);  // ice is smoother
  }
  s.metallic = 0.0;
  s.normal = dir;
  return s;
}

// -------------------------------------------------------------- anisotropy
// Brushed metal: the reflection is bent toward a grain axis (world up), so
// highlights stretch along it instead of being round (Kaplanyan's trick).
vec3 anisotropicReflection(vec3 n, vec3 v, vec3 grainAxis, float strength) {
  vec3 t = grainAxis - n * dot(grainAxis, n);
  float length_ = length(t);
  if (length_ < 0.08) return reflect(-v, n);  // the grain runs straight at us: nothing to stretch along
  t /= length_;
  vec3 b = normalize(cross(n, t));
  vec3 bent = normalize(mix(n, normalize(cross(b, cross(v, b))), strength));
  return reflect(-v, bent);
}

// ---------------------------------------------------- specular anti-aliasing
// Where the normal changes faster than a pixel (fine bumps far away), a
// sharp highlight would sparkle: widen the roughness by how much the normal
// varies across this pixel.
float antiAliasedRoughness(vec3 n, float roughness) {
  vec3 dx = dFdx(n), dy = dFdy(n);
  float variance = 0.5 * (dot(dx, dx) + dot(dy, dy));
  return sqrt(clamp(roughness * roughness + min(2.0 * variance, 0.18), 0.0, 1.0));
}
