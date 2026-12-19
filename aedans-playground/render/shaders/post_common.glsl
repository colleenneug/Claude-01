// =============================================================================
//  post_common.glsl — shared by bloom.frag, dof.frag and tonemap.frag.
//  Must match PostPush in render/src/PostProcess.cpp.
// =============================================================================

layout(set = 0, binding = 0) uniform sampler2D source;  // what this pass reads
layout(set = 0, binding = 1) uniform sampler2D bloom;   // tonemap.frag only: the finished bloom
layout(set = 0, binding = 2) uniform sampler2D blurred; // tonemap.frag only: the depth-of-field blur (dof.frag)

layout(push_constant) uniform Push {
  vec4 a;  // per pass: see each shader
  vec4 b;
  vec4 c;  // tonemap.frag: x the scene's share of the HDR image (1 = all of it)
} push;

float luminance(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
