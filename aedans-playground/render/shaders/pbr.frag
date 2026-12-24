#version 460
#extension GL_EXT_buffer_reference : require
#extension GL_EXT_buffer_reference_uvec2 : require
#extension GL_EXT_nonuniform_qualifier : require
#extension GL_GOOGLE_include_directive : require
// =============================================================================
//  pbr.frag — glTF's metallic-roughness material, lit by the sun.
//
//  TEXTURES come from one big ("bindless") array, set 1, binding 0: each
//  draw names its textures by index, so changing material needs no
//  descriptor set switch. The index is the same for the whole draw.
//
//  SHADING (physically based, the model glTF assets are authored for):
//    normal      the vertex normal, bent by the normal map: the map's RGB is
//                a direction in TANGENT space (x along the texture's u, y
//                along v, z straight out), turned into world space with the
//                tangent, bitangent and normal (the "TBN" basis).
//    diffuse     base colour / pi, for non-metals only (metals have none).
//    specular    Cook-Torrance: GGX distribution (how many micro-facets face
//                the halfway vector; rougher = wider, dimmer highlight),
//                Smith-Schlick geometry (facets shadowing each other) and
//                Schlick's Fresnel (everything gets more reflective at
//                glancing angles). Non-metals reflect 4% head-on; metals
//                reflect their base colour.
//    environment image-based lighting (render/Environment.h):
//                diffuse   the irradiance map at the normal, x base colour,
//                          for the part not reflected (non-metals);
//                specular  the prefiltered map at the reflection direction,
//                          at the mip for this roughness, x (F0 x scale +
//                          bias) from the BRDF table (the split sum).
//    ambient     an optional flat fill: base colour for non-metals, the
//                reflected colour for metals.
//    emissive    light the surface gives off itself (lamps, screens), added
//                last; bright enough, it blooms.
//
//  SHADOWS (frame.shadow.x = 1) dim the SUN's light only: the environment
//  still lights shadowed surfaces, as the sky does. Looked up in the sun's
//  shadow map, one layer per cascade (frame.shadow.y of them):
//    - which cascade: by the pixel's view depth; near a boundary the two
//      cascades are blended over frame.cascadeSplits.w metres (Erebus
//      Cradle's cross-fade), and past the last one the sun is unshadowed;
//    - moved out along the surface normal first (normal offset, in that
//      cascade's texels, against acne on surfaces at a slant to the light);
//    - 3x3 taps of a sampler2DArrayShadow: each tap compares the depth in
//      hardware and filters the 2x2 results, so the nine together give a
//      soft edge (percentage-closer filtering, PCF);
//    - faded out near the edges of a map and outside its depth range, so
//      what a map does not cover is lit, never black.
//
//  POINT LIGHTS (FrameData::pointLights, a storage buffer: frame.glsl) add
//  their light with the same BRDF as the sun, falling with the square of
//  the distance and windowed to 0 at their range. No shadows.
//
//  PROCEDURAL SURFACES (draw.surface.x, render::MaterialType other than
//  Textured): Erebus Cradle's armour, terrain, emissive, rock and planet,
//  computed from world position (procedural.glsl) instead of read from
//  textures; they then go through the same lighting. Emissive is unlit.
//
//  FOG (render/Fog.h, fog.glsl) is applied last, to everything drawn here.
//
//  Output is linear HDR; the composite pass tone maps it (tonemap.frag).
//  Alpha is the pixel's view depth, for depth of field (frame.glsl).
// =============================================================================

#include "mesh_common.glsl"
#include "procedural.glsl"
#include "fog.glsl"

layout(set = 1, binding = 0) uniform sampler2D textures[];

layout(location = 0) in vec3 inWorldPosition;
layout(location = 1) in vec3 inNormal;
layout(location = 2) in vec4 inTangent;
layout(location = 3) in vec2 inUv;
layout(location = 4) flat in uint inDrawIndex;

layout(location = 0) out vec4 outColour;

const float kPi = 3.14159265359;

// One cascade's answer: 1 lit, 0 in full shadow.
float cascadeVisibility(int cascade, vec3 worldPosition, vec3 surfaceNormal) {
  vec3 offsetPosition = worldPosition + surfaceNormal * frame.cascadeOffset[cascade];
  vec4 clip = frame.shadowViewProjection[cascade] * vec4(offsetPosition, 1.0);
  vec3 ndc = clip.xyz / clip.w;
  vec2 uv = ndc.xy * 0.5 + 0.5;  // the shadow pass's viewport is not flipped: uv follows ndc
  float edge = max(abs(ndc.x), abs(ndc.y));
  float inside = (1.0 - smoothstep(0.9, 1.0, edge)) * step(0.0, ndc.z) * step(ndc.z, 1.0);
  if (inside <= 0.0) return 1.0;
  float texel = frame.shadow.w;
  float lit = 0.0;
  for (int y = -1; y <= 1; ++y) {
    for (int x = -1; x <= 1; ++x) {
      // 1 where ndc.z >= stored (reverse-Z: not behind what the sun hits first)
      lit += texture(shadowMap, vec4(uv + vec2(x, y) * texel, float(cascade), ndc.z));
    }
  }
  return mix(1.0, lit / 9.0, inside);
}

// How much of the sun reaches this point: 1 lit, 0 in full shadow.
float sunVisibility(vec3 worldPosition, vec3 surfaceNormal) {
  if (frame.shadow.x < 0.5) return 1.0;
  int cascades = int(frame.shadow.y + 0.5);
  float visibility;
  if (cascades <= 1) {
    visibility = cascadeVisibility(0, worldPosition, surfaceNormal);
  } else {
    // Weights that add up to 1 inside the covered depths, cross-fading
    // over `fade` metres at each boundary and to 0 (lit) past the last.
    float depth = viewDepth(worldPosition);
    float fade = frame.cascadeSplits.w;
    float shadowed = 0.0;
    float covered = 0.0;
    float start = -1e30;
    for (int i = 0; i < cascades; ++i) {
      float end = frame.cascadeSplits[i];
      float weight = (i == 0 ? 1.0 : smoothstep(start - fade, start + fade, depth)) *
                     (1.0 - smoothstep(end - fade, end + fade, depth));
      if (weight > 0.001) {
        shadowed += weight * cascadeVisibility(i, worldPosition, surfaceNormal);
        covered += weight;
      }
      start = end;
    }
    visibility = shadowed + (1.0 - min(covered, 1.0));
  }
  return mix(1.0, visibility, frame.shadow.z);
}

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

// normalize() of a zero vector is NaN on GPUs (0 x inversesqrt(0)): use the
// fallback direction instead.
vec3 safeNormalize(vec3 x, vec3 fallback) {
  float lengthSquared = dot(x, x);
  return lengthSquared > 1e-12 ? x * inversesqrt(lengthSquared) : fallback;
}

float distributionGgx(float nDotH, float roughness) {
  float a = roughness * roughness;  // "perceptual" roughness squared, as glTF specifies
  float a2 = a * a;
  float d = nDotH * nDotH * (a2 - 1.0) + 1.0;
  return a2 / (kPi * d * d);
}

float geometrySmith(float nDotV, float nDotL, float roughness) {
  float k = (roughness + 1.0) * (roughness + 1.0) / 8.0;
  return (nDotV / (nDotV * (1.0 - k) + k)) * (nDotL / (nDotL * (1.0 - k) + k));
}

vec3 fresnelSchlick(float cosTheta, vec3 f0) {
  return f0 + (1.0 - f0) * pow(clamp(1.0 - cosTheta, 0.0, 1.0), 5.0);  // clamped: a negative base is NaN on GPUs
}

// Light arriving from direction l with this radiance, reflected toward v:
// Cook-Torrance specular + Lambert diffuse, times n.l. The sun and every
// point light use it.
vec3 reflectedLight(vec3 n, vec3 v, float nDotV, vec3 l, vec3 radiance, vec3 baseColour, float metallic,
                    float roughness, vec3 f0) {
  float nDotL = max(dot(n, l), 0.0);
  if (nDotL <= 0.0) return vec3(0.0);
  vec3 h = safeNormalize(v + l, n);
  float nDotH = max(dot(n, h), 0.0);
  float vDotH = max(dot(v, h), 0.0);
  vec3 fresnel = fresnelSchlick(vDotH, f0);
  vec3 specular = distributionGgx(nDotH, roughness) * geometrySmith(nDotV, nDotL, roughness) * fresnel /
                  (4.0 * nDotV * max(nDotL, 1e-4));
  vec3 diffuse = (1.0 - fresnel) * (1.0 - metallic) * baseColour / kPi;
  return (diffuse + specular) * radiance * nDotL;
}

// A point light's radiance at distance d: inverse square, windowed to reach
// exactly 0 at its range (render/Resources.h PointLight).
float pointLightFalloff(float distanceSquared, float range) {
  float ratio = distanceSquared / (range * range);
  float window = clamp(1.0 - ratio * ratio, 0.0, 1.0);  // 1 - (d / range)^4
  return window * window / max(distanceSquared, 0.01);
}

void main() {
  MeshDraw draw = push.drawList.draws[inDrawIndex];
  int surface = int(draw.surface.x + 0.5);
  vec3 geometricNormal = normalize(gl_FrontFacing ? inNormal : -inNormal);  // a double-sided back face faces the other way

  // Emissive: unlit light, straight into the HDR image (it blooms), fogged
  // like everything else.
  if (surface == kSurfaceEmissive) {
    outColour = vec4(safeHdr(applyFog(draw.emissive.rgb, frame.cameraPosition.xyz, inWorldPosition)), viewDepth(inWorldPosition));
    return;
  }

  vec3 baseColour;
  float metallic;
  float roughness;
  vec3 n;
  vec3 emitted;
  if (surface == kSurfaceTextured) {
    vec4 sampled = texture(textures[draw.textures.x], inUv) * draw.baseColourFactor;
    baseColour = sampled.rgb;
    vec2 metallicRoughness = texture(textures[draw.textures.z], inUv).bg;  // glTF: metallic in B, roughness in G
    metallic = clamp(metallicRoughness.x * draw.factors.x, 0.0, 1.0);
    roughness = clamp(metallicRoughness.y * draw.factors.y, 0.04, 1.0);  // 0 makes a pinpoint highlight
    // The surface normal, bent by the normal map.
    vec3 t = safeNormalize(inTangent.xyz - geometricNormal * dot(geometricNormal, inTangent.xyz), vec3(1.0, 0.0, 0.0));  // re-orthogonalise after interpolation
    vec3 b = cross(geometricNormal, t) * inTangent.w;
    vec3 mapped = texture(textures[draw.textures.y], inUv).xyz * 2.0 - 1.0;
    mapped.xy *= draw.factors.z;
    n = safeNormalize(mat3(t, b, geometricNormal) * mapped, geometricNormal);
    emitted = texture(textures[draw.textures.w], inUv).rgb * draw.emissive.rgb;
  } else {
    vec3 tint = draw.baseColourFactor.rgb;
    SurfaceSample s;
    if (surface == kSurfaceArmour) {
      s = shadeArmour(inWorldPosition, geometricNormal, tint, draw.factors.x, draw.factors.y, draw.surface.y);
    } else if (frame.environment.w > 0.5 && surface != kSurfacePlanet) {
      s = shadeSimple(inWorldPosition, geometricNormal, tint, surface == kSurfaceTerrain ? 0.9 : draw.factors.y);
    } else if (surface == kSurfaceTerrain) {
      s = shadeTerrain(inWorldPosition, geometricNormal, tint, clamp(inUv.x, 0.0, 1.0));  // uv.x: the layer weight
    } else if (surface == kSurfacePlanet) {
      s = shadePlanet(geometricNormal, tint, draw.secondaryColour.rgb, draw.surface.z);
    } else {  // Rock (and any unknown type: a plain stone is a safe fallback)
      s = shadeRock(inWorldPosition, geometricNormal, tint, draw.factors.y);
    }
    baseColour = s.albedo;
    metallic = s.metallic;
    n = s.normal;
    roughness = max(antiAliasedRoughness(n, s.roughness), 0.04);
    emitted = draw.emissive.rgb;  // procedural surfaces may still glow a little (no texture)
  }
  // Procedural surfaces keep n.v well above zero, as Erebus Cradle does: at
  // grazing angles their bumped normals otherwise make the specular term a
  // noisy near-0/near-0 ratio that shimmers.
  float minNDotV = surface == kSurfaceTextured ? 1e-4 : 0.02;

  vec3 v = safeNormalize(frame.cameraPosition.xyz - inWorldPosition, geometricNormal);
  float nDotV = max(dot(n, v), minNDotV);
  vec3 f0 = mix(vec3(0.04), baseColour, metallic);

  // The sun, dimmed by its shadow.
  vec3 l = normalize(-frame.sunDirection.xyz);
  vec3 direct = reflectedLight(n, v, nDotV, l, frame.sunColour.rgb, baseColour, metallic, roughness, f0);
  if (dot(direct, direct) > 0.0) direct *= sunVisibility(inWorldPosition, geometricNormal);

  // Point lights: only those in range of this pixel do any work.
  int lightCount = int(frame.environment.z + 0.5);
  for (int i = 0; i < lightCount; ++i) {
    PointLight light = pointLights[i];
    vec3 toLight = light.positionRange.xyz - inWorldPosition;
    float distanceSquared = dot(toLight, toLight);
    float range = light.positionRange.w;
    if (distanceSquared >= range * range) continue;
    vec3 radiance = light.radiance.rgb * pointLightFalloff(distanceSquared, range);
    direct += reflectedLight(n, v, nDotV, toLight * inversesqrt(max(distanceSquared, 1e-8)), radiance, baseColour,
                             metallic, roughness, f0);
  }
  vec3 ambient = frame.ambient.rgb * mix(baseColour, f0, metallic);

  // Image-based lighting. Fresnel for the environment uses n.v with a
  // roughness-aware ceiling: rough surfaces do not turn into mirrors at
  // glancing angles. Anisotropic surfaces bend the reflection toward world up.
  vec3 environment = vec3(0.0);
  if (frame.environment.x > 0.0) {
    vec3 fresnelRough = f0 + (max(vec3(1.0 - roughness), f0) - f0) * pow(clamp(1.0 - nDotV, 0.0, 1.0), 5.0);
    vec3 diffuseIbl = texture(irradianceMap, n).rgb * baseColour * (1.0 - fresnelRough) * (1.0 - metallic);
    vec3 r = draw.surface.w > 0.001 ? anisotropicReflection(n, v, vec3(0.0, 1.0, 0.0), draw.surface.w) : reflect(-v, n);
    vec3 prefiltered = textureLod(specularMap, r, roughness * frame.environment.y).rgb;
    vec2 scaleBias = texture(brdfLut, vec2(nDotV, roughness)).rg;
    vec3 specularIbl = prefiltered * (f0 * scaleBias.x + scaleBias.y);
    environment = (diffuseIbl + specularIbl) * frame.environment.x;
  }

  vec3 lit = direct + ambient + environment + emitted;
  outColour = vec4(safeHdr(applyFog(lit, frame.cameraPosition.xyz, inWorldPosition)), viewDepth(inWorldPosition));  // linear HDR
}
