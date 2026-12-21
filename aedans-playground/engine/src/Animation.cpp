#include "playground/engine/Animation.h"

#include <algorithm>
#include <cmath>

#include <glm/ext/matrix_transform.hpp>
#include <glm/gtc/quaternion.hpp>

namespace playground::engine {

glm::mat4 NodeTransform::matrix() const noexcept {
  glm::mat4 m = glm::mat4_cast(rotation);
  m[0] *= scale.x;
  m[1] *= scale.y;
  m[2] *= scale.z;
  m[3] = glm::vec4(translation, 1.0f);
  return m;  // T * R * S
}

NodeTransform mix(const NodeTransform& a, const NodeTransform& b, f32 t) noexcept {
  return {.translation = glm::mix(a.translation, b.translation, t),
          .rotation = glm::slerp(a.rotation, b.rotation, t),  // glm takes the shorter arc
          .scale = glm::mix(a.scale, b.scale, t)};
}

i32 Skeleton::find(std::string_view name) const noexcept {
  for (usize i = 0; i < names.size(); ++i) {
    if (names[i] == name) return static_cast<i32>(i);
  }
  return -1;
}

void modelTransforms(const Skeleton& skeleton, const Pose& pose, std::vector<glm::mat4>& out) {
  out.resize(skeleton.size());
  for (const u32 node : skeleton.order) {
    const glm::mat4 local = node < pose.size() ? pose[node].matrix() : skeleton.rest[node].matrix();
    const i32 parent = skeleton.parents[node];
    out[node] = parent >= 0 ? out[static_cast<usize>(parent)] * local : local;
  }
}

// --- Clips ------------------------------------------------------------------------

BoundClip bindClip(const AnimationClip& clip, const Skeleton& skeleton, bool inPlace) {
  BoundClip bound{.clip = &clip};
  bound.targets.reserve(clip.channels.size());
  for (const AnimChannel& channel : clip.channels) bound.targets.push_back(skeleton.find(channel.node));
  if (inPlace) {
    // The translation channel whose node has the fewest ancestors.
    usize bestDepth = ~usize{0};
    for (usize c = 0; c < clip.channels.size(); ++c) {
      const i32 node = bound.targets[c];
      if (node < 0 || clip.channels[c].path != AnimPath::Translation) continue;
      usize depth = 0;
      for (i32 n = skeleton.parents[static_cast<usize>(node)]; n >= 0 && depth <= skeleton.size();
           n = skeleton.parents[static_cast<usize>(n)]) {
        ++depth;
      }
      if (depth < bestDepth) {
        bestDepth = depth;
        bound.rootTranslation = static_cast<i32>(c);
      }
    }
  }
  return bound;
}

namespace {

glm::vec4 hermite(const glm::vec4& p0, const glm::vec4& m0, const glm::vec4& p1, const glm::vec4& m1, f32 t) {
  const f32 t2 = t * t;
  const f32 t3 = t2 * t;
  return (2.0f * t3 - 3.0f * t2 + 1.0f) * p0 + (t3 - 2.0f * t2 + t) * m0 + (-2.0f * t3 + 3.0f * t2) * p1 +
         (t3 - t2) * m1;
}

glm::quat toQuat(const glm::vec4& v) {  // glTF's x, y, z, w
  const glm::quat q(v.w, v.x, v.y, v.z);
  const f32 length = glm::length(q);
  return length > 1e-8f ? q / length : glm::quat(1.0f, 0.0f, 0.0f, 0.0f);
}

// The channel's value at `time`, as stored (x, y, z, w).
glm::vec4 sampleChannel(const AnimChannel& channel, f32 time) {
  const std::vector<f32>& times = channel.times;
  const bool cubic = channel.interpolation == AnimInterpolation::CubicSpline;
  const auto value = [&](usize key) { return channel.values[cubic ? key * 3 + 1 : key]; };
  if (times.size() == 1 || time <= times.front()) return value(0);
  if (time >= times.back()) return value(times.size() - 1);
  // The key at or before `time`.
  const usize next = static_cast<usize>(std::upper_bound(times.begin(), times.end(), time) - times.begin());
  const usize key = next - 1;
  const f32 span = times[next] - times[key];
  const f32 t = span > 0.0f ? (time - times[key]) / span : 0.0f;
  switch (channel.interpolation) {
    case AnimInterpolation::Step:
      return value(key);
    case AnimInterpolation::CubicSpline:
      return hermite(channel.values[key * 3 + 1], channel.values[key * 3 + 2] * span, channel.values[next * 3 + 1],
                     channel.values[next * 3] * span, t);
    case AnimInterpolation::Linear:
    default:
      if (channel.path == AnimPath::Rotation) {
        const glm::quat q = glm::slerp(toQuat(value(key)), toQuat(value(next)), t);
        return {q.x, q.y, q.z, q.w};
      }
      return glm::mix(value(key), value(next), t);
  }
}

}  // namespace

void sampleClip(const BoundClip& bound, const Skeleton& skeleton, f32 time, Pose& pose) {
  if (bound.clip == nullptr) return;
  if (pose.size() < skeleton.size()) pose.resize(skeleton.size());
  const auto& channels = bound.clip->channels;
  for (usize c = 0; c < channels.size(); ++c) {
    const i32 node = bound.targets[c];
    const AnimChannel& channel = channels[c];
    if (node < 0 || channel.times.empty()) continue;
    const usize expected = channel.times.size() * (channel.interpolation == AnimInterpolation::CubicSpline ? 3 : 1);
    if (channel.values.size() < expected) continue;  // a malformed channel: leave the node alone
    const glm::vec4 v = sampleChannel(channel, time);
    NodeTransform& target = pose[static_cast<usize>(node)];
    switch (channel.path) {
      case AnimPath::Translation:
        target.translation = glm::vec3(v);
        if (static_cast<i32>(c) == bound.rootTranslation) {
          const glm::vec3 rest = skeleton.rest[static_cast<usize>(node)].translation;
          target.translation.x = rest.x;
          target.translation.z = rest.z;
        }
        break;
      case AnimPath::Rotation: target.rotation = toQuat(v); break;
      case AnimPath::Scale: target.scale = glm::vec3(v); break;
    }
  }
}

void blendPoses(Pose& a, const Pose& b, f32 weight) noexcept {
  const usize n = std::min(a.size(), b.size());
  for (usize i = 0; i < n; ++i) a[i] = mix(a[i], b[i], weight);
}

// --- Animator ------------------------------------------------------------------

Animator::Animator(const Skeleton& skeleton) : skeleton_(&skeleton), pose_(skeleton.rest), scratch_(skeleton.rest) {}

usize Animator::addClip(std::string name, const AnimationClip& clip, bool loop, bool inPlace) {
  clips_.push_back({.name = std::move(name), .bound = bindClip(clip, *skeleton_, inPlace), .loop = loop});
  return clips_.size() - 1;
}

i32 Animator::find(std::string_view name) const noexcept {
  for (usize i = 0; i < clips_.size(); ++i) {
    if (clips_[i].name == name) return static_cast<i32>(i);
  }
  return -1;
}

void Animator::play(usize index, f32 fade, f32 speed) {
  speed_ = speed;
  if (index >= clips_.size() || static_cast<i32>(index) == current_) return;
  previous_ = current_;
  previousTime_ = time_;
  current_ = static_cast<i32>(index);
  time_ = 0.0f;
  fade_ = previous_ >= 0 ? std::max(fade, 0.0f) : 0.0f;
  fadeLeft_ = fade_;
}

bool Animator::play(std::string_view name, f32 fade, f32 speed) {
  const i32 index = find(name);
  if (index < 0) return false;
  play(static_cast<usize>(index), fade, speed);
  return true;
}

f32 Animator::wrap(const Entry& entry, f32 time) const noexcept {
  const f32 duration = entry.bound.clip->duration;
  if (duration <= 0.0f) return 0.0f;
  if (!entry.loop) return std::clamp(time, 0.0f, duration);
  const f32 wrapped = std::fmod(time, duration);
  return wrapped < 0.0f ? wrapped + duration : wrapped;
}

void Animator::update(f32 dt) {
  if (skeleton_ == nullptr) return;
  pose_ = skeleton_->rest;
  if (current_ < 0) return;
  const Entry& playing = clips_[static_cast<usize>(current_)];
  time_ = wrap(playing, time_ + dt * speed_);
  sampleClip(playing.bound, *skeleton_, time_, pose_);
  if (previous_ >= 0 && fadeLeft_ > 0.0f) {
    fadeLeft_ = std::max(fadeLeft_ - dt, 0.0f);
    const Entry& fading = clips_[static_cast<usize>(previous_)];
    previousTime_ = wrap(fading, previousTime_ + dt * speed_);
    scratch_ = skeleton_->rest;
    sampleClip(fading.bound, *skeleton_, previousTime_, scratch_);
    // scratch_ (the old clip) fades into pose_ (the new one).
    const f32 weight = fade_ > 0.0f ? 1.0f - fadeLeft_ / fade_ : 1.0f;
    blendPoses(scratch_, pose_, weight);
    pose_.swap(scratch_);
  } else {
    previous_ = -1;
  }
}

}  // namespace playground::engine
