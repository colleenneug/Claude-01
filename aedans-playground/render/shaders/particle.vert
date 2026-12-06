#version 460
#extension GL_EXT_buffer_reference : require
#extension GL_GOOGLE_include_directive : require
// =============================================================================
//  particle.vert — every particle in one instanced draw (FrameData::particles).
//
//  vkCmdDraw(6, particleCount): gl_VertexIndex picks a corner of a quad,
//  gl_InstanceIndex the particle, read from this frame's particle buffer by
//  its GPU address (push constant), as sprites do.
//
//  A round particle is a square facing the camera (the view's right and up
//  axes, frame.glsl). A streak (stretch != 0) is a quad along the stretch
//  vector, as wide as the particle, turned about that axis to face the eye.
// =============================================================================
#include "frame.glsl"

// Must match ParticleGpu in render/src/GpuLayout.h (std430).
struct Particle {
  vec4 positionSize;  // xyz position, w diameter
  vec4 colour;        // rgb linear light, a opacity
  vec4 stretch;       // xyz streak vector
};

layout(buffer_reference, std430, buffer_reference_align = 16) readonly buffer ParticleList {
  Particle particles[];
};

layout(push_constant) uniform Push {
  ParticleList particleList;
} push;

layout(location = 0) out vec2 outCorner;  // -1..1 across the quad
layout(location = 1) out vec4 outColour;
layout(location = 2) out vec3 outWorldPosition;

const vec2 kCorners[6] = vec2[](
    vec2(-1.0, -1.0), vec2( 1.0, -1.0), vec2( 1.0,  1.0),
    vec2(-1.0, -1.0), vec2( 1.0,  1.0), vec2(-1.0,  1.0));

void main() {
  Particle particle = push.particleList.particles[gl_InstanceIndex];
  vec2 corner = kCorners[gl_VertexIndex];
  vec3 centre = particle.positionSize.xyz;
  float radius = particle.positionSize.w * 0.5;
  vec3 axisX = frame.cameraRight.xyz * radius;
  vec3 axisY = frame.cameraUp.xyz * radius;
  float streak = length(particle.stretch.xyz);
  if (streak > 1e-5) {
    vec3 along = particle.stretch.xyz / streak;
    vec3 side = cross(along, normalize(frame.cameraPosition.xyz - centre));
    // Seen end-on the streak has no side: draw it round.
    if (dot(side, side) > 1e-6) {
      axisX = along * (streak * 0.5 + radius);
      axisY = normalize(side) * radius;
    }
  }
  vec3 world = centre + axisX * corner.x + axisY * corner.y;
  outCorner = corner;
  outColour = particle.colour;
  outWorldPosition = world;
  gl_Position = frame.viewProjection * vec4(world, 1.0);
}
