#pragma once
// =============================================================================
//  playground/engine/Animation.h — skeletons, animation clips and the
//  animator that plays them, for skinned glTF models (engine/Gltf.h).
//
//  A SKELETON is a model's node tree: each node (a joint, for a character)
//  has a parent and a rest transform (translation, rotation, scale). A POSE
//  is one local transform per node. A CLIP moves some nodes over time: each
//  channel animates one node's translation, rotation or scale through
//  keyframes (step, linear or cubic-spline, as glTF stores them).
//
//  Clips are matched to a skeleton BY NODE NAME (bindClip), so a clip can
//  come from another file made for the same rig: a character's model in one
//  .glb, its walk and its run in others (Meshy's rigging hands them out
//  that way). Channels for names the skeleton does not have are ignored.
//
//  Each frame:
//    animator.update(dt);                     // advance, crossfade
//    model->extract(transform, frame, &animator.pose());
//  and Model::extract turns the pose into joint matrices for the GPU
//  (render::FrameData::joints), where the vertex shader bends the mesh.
// =============================================================================

#include "playground/core/Types.h"

#include <string>
#include <string_view>
#include <vector>

#include <glm/gtc/quaternion.hpp>
#include <glm/mat4x4.hpp>
#include <glm/vec3.hpp>
#include <glm/vec4.hpp>

namespace playground::engine {

// A node's local transform: scale, then rotate, then move (T * R * S).
struct NodeTransform {
  glm::vec3 translation{0.0f};
  glm::quat rotation{1.0f, 0.0f, 0.0f, 0.0f};  // w, x, y, z
  glm::vec3 scale{1.0f};

  [[nodiscard]] glm::mat4 matrix() const noexcept;
};

// Between a (t = 0) and b (t = 1): positions and scales in a line, the
// rotation along the shorter arc.
[[nodiscard]] NodeTransform mix(const NodeTransform& a, const NodeTransform& b, f32 t) noexcept;

// A model's node tree.
struct Skeleton {
  std::vector<std::string> names;   // the file's names ("node<i>" where it gives none)
  std::vector<i32> parents;         // -1: a root
  std::vector<NodeTransform> rest;  // as the file places them
  std::vector<u32> order;           // every node, each after its parent

  [[nodiscard]] usize size() const noexcept { return names.size(); }
  [[nodiscard]] i32 find(std::string_view name) const noexcept;  // -1 if none
};

// One local transform per skeleton node.
using Pose = std::vector<NodeTransform>;

[[nodiscard]] inline Pose restPose(const Skeleton& skeleton) { return skeleton.rest; }

// Each node's transform in the model's space (parent * ... * local).
void modelTransforms(const Skeleton& skeleton, const Pose& pose, std::vector<glm::mat4>& out);

enum class AnimPath : u8 { Translation, Rotation, Scale };
enum class AnimInterpolation : u8 { Step, Linear, CubicSpline };

// One node's translation, rotation or scale over time.
struct AnimChannel {
  std::string node;  // the node's name in its own file: how bindClip finds it
  AnimPath path = AnimPath::Translation;
  AnimInterpolation interpolation = AnimInterpolation::Linear;
  std::vector<f32> times;  // seconds, rising
  // One value per key (xyz used for translation and scale; a rotation as
  // x, y, z, w). Cubic spline: three per key, in-tangent, value, out-tangent.
  std::vector<glm::vec4> values;
};

struct AnimationClip {
  std::string name;
  f32 duration = 0.0f;  // seconds: the last key of any channel
  std::vector<AnimChannel> channels;
};

// A clip matched to one skeleton.
struct BoundClip {
  const AnimationClip* clip = nullptr;
  std::vector<i32> targets;  // per channel: the skeleton node it moves, or -1 (no such node)
  // In place: the root's walk forward is taken out (its translation keeps the
  // rest pose's x and z, and only bobs up and down), for clips that carry
  // the body across the ground while the game moves it itself.
  i32 rootTranslation = -1;  // the channel to hold in place, or -1
};

// Matches `clip` to `skeleton` by node name. With `inPlace`, the
// translation channel of the shallowest animated node (the hips) is held in
// place on x and z. The clip must outlive the result.
[[nodiscard]] BoundClip bindClip(const AnimationClip& clip, const Skeleton& skeleton, bool inPlace);

// Writes the clip's value at `time` (seconds, clamped to the clip) into the
// nodes it moves; the others keep what `pose` holds.
void sampleClip(const BoundClip& bound, const Skeleton& skeleton, f32 time, Pose& pose);

// a = mix(a, b, weight), node by node (the same skeleton).
void blendPoses(Pose& a, const Pose& b, f32 weight) noexcept;

// Plays a character's clips: one at a time, crossfading from the last.
class Animator {
 public:
  Animator() = default;
  explicit Animator(const Skeleton& skeleton);

  // Adds a clip; returns its index. The clip must outlive the animator.
  usize addClip(std::string name, const AnimationClip& clip, bool loop = true, bool inPlace = true);
  [[nodiscard]] i32 find(std::string_view name) const noexcept;  // -1 if none
  [[nodiscard]] usize clipCount() const noexcept { return clips_.size(); }

  // Switches to clip `index`, fading over `fade` seconds; playing it already
  // changes nothing but the speed. `speed` scales time (1 = as made).
  void play(usize index, f32 fade = 0.2f, f32 speed = 1.0f);
  bool play(std::string_view name, f32 fade = 0.2f, f32 speed = 1.0f);  // false if there is no such clip
  void setSpeed(f32 speed) noexcept { speed_ = speed; }

  void update(f32 dt);

  [[nodiscard]] const Pose& pose() const noexcept { return pose_; }
  [[nodiscard]] i32 current() const noexcept { return current_; }
  [[nodiscard]] f32 time() const noexcept { return time_; }

 private:
  struct Entry {
    std::string name;
    BoundClip bound;
    bool loop = true;
  };
  [[nodiscard]] f32 wrap(const Entry& entry, f32 time) const noexcept;

  const Skeleton* skeleton_ = nullptr;
  std::vector<Entry> clips_;
  i32 current_ = -1;
  i32 previous_ = -1;  // fading out
  f32 time_ = 0.0f;
  f32 previousTime_ = 0.0f;
  f32 fade_ = 0.0f;      // seconds the crossfade takes
  f32 fadeLeft_ = 0.0f;  // seconds still to go
  f32 speed_ = 1.0f;
  Pose pose_;
  Pose scratch_;
};

}  // namespace playground::engine
