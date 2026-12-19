// =============================================================================
//  frame.glsl — per-frame data every 3D shader reads (pbr.*, shadow.vert, sky.*).
//
//  Must match FrameUniforms in render/src/GpuLayout.h byte for byte (std140;
//  static_asserts there check the C++ side). sprite.vert declares only the
//  first member, which is allowed.
// =============================================================================

// Set 0, binding 0: the camera and the lights, once per frame.
layout(set = 0, binding = 0) uniform Frame {
  mat4 viewProjection;           // world -> clip, reverse-Z
  mat4 inverseViewProjection;    // clip -> world: the sky finds its view directions with it
  mat4 shadowViewProjection[3];  // world -> each shadow cascade's map (render/Shadow.h)
  vec4 cameraPosition;           // xyz: world
  vec4 cameraForward;            // xyz: the view's axes; depth = dot(p - cameraPosition, cameraForward)
  vec4 cameraRight;
  vec4 cameraUp;
  vec4 sunDirection;             // xyz: the way the light travels (normalised)
  vec4 sunColour;                // rgb: colour x intensity
  vec4 ambient;                  // rgb: a flat fill light
  vec4 environment;              // x intensity on meshes, y last specular mip, z point light count,
                                 // w simple procedural surfaces (1: slow GPUs)
  vec4 shadow;                   // x on (1) / off (0), y cascade count, z strength, w one texel (uv)
  vec4 cascadeSplits;            // xyz depth where cascades 0, 1, 2 end, w blend width (metres)
  vec4 cascadeOffset;            // xyz normal offset per cascade (world units)
  vec4 fogColour;                // rgb colour, w on (1) / off (0)   (render/Fog.h, fog.glsl)
  vec4 fogShape;                 // x density, y height falloff, z base height, w start distance
  vec4 fogInscatter;             // rgb the sun's colour x inscatter, w end distance (0 = none)
} frame;

// Set 0, binding 1: this frame's point lights (FrameData::pointLights), the
// first frame.environment.z of them. Must match PointLightGpu (GpuLayout.h).
struct PointLight {
  vec4 positionRange;  // xyz position, w range
  vec4 radiance;       // rgb colour x intensity
};
layout(set = 0, binding = 1, std430) readonly buffer PointLights {
  PointLight pointLights[];
};

// Depth of a world position: distance along the view direction (what depth
// of field and the shadow cascades measure).
float viewDepth(vec3 worldPosition) {
  return dot(worldPosition - frame.cameraPosition.xyz, frame.cameraForward.xyz);
}

// The HDR image's ALPHA holds each pixel's view depth (pbr.frag, sky.frag),
// for depth of field in the composite, so post-processing never samples the
// depth buffer. The sky: the largest 16-bit float, as far as it gets.
const float kSkyDepth = 65000.0;

// Set 1: every texture. Binding 0 is the bindless material array (pbr.frag);
// the rest are the environment (render/Environment.h) and the shadow map.
layout(set = 1, binding = 1) uniform samplerCube irradianceMap;  // matte light per normal
layout(set = 1, binding = 2) uniform samplerCube specularMap;    // reflections, mip = roughness
layout(set = 1, binding = 3) uniform sampler2D brdfLut;          // split-sum (scale, bias) by (n.v, roughness)
layout(set = 1, binding = 4) uniform samplerCube environmentMap; // the sky itself
layout(set = 1, binding = 5) uniform sampler2DArrayShadow shadowMap;  // the sun's cascades, one layer each; compares in hardware

// Output is LINEAR HDR: the scene renders into a 16-bit float image, and
// the composite pass (tonemap.frag) applies exposure and tone mapping.
