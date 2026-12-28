// Tests for skeletal animation: skins and clips read from glTF (a real
// rigged file, tests/assets/RiggedSimple.glb), clip sampling (step, linear,
// cubic spline, rotations), clips bound to a skeleton by node name, in-place
// root motion, the animator's crossfade, and Model::extract's joint
// palettes. No GPU: a recording fake stands in for the renderer.

#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "playground/engine/Animation.h"
#include "playground/engine/Gltf.h"
#include "playground/render/FrameData.h"

#include <cmath>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <span>
#include <string>
#include <vector>

#include <glm/ext/matrix_transform.hpp>
#include <glm/gtc/quaternion.hpp>

using namespace playground;
using namespace playground::engine;

namespace {

std::vector<std::byte> readFile(const std::filesystem::path& path) {
  std::ifstream in(path, std::ios::binary);
  REQUIRE_MESSAGE(in.good(), "cannot open " << path.string());
  const std::vector<char> chars{std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()};
  std::vector<std::byte> bytes(chars.size());
  for (usize i = 0; i < chars.size(); ++i) bytes[i] = static_cast<std::byte>(chars[i]);
  return bytes;
}

ModelData riggedSimple() {
  const std::filesystem::path path = std::filesystem::path(PLAYGROUND_TEST_ASSETS) / "RiggedSimple.glb";
  auto model = decodeGltf(readFile(path), path);
  REQUIRE_MESSAGE(model.has_value(), (model ? "" : model.error().message));
  return std::move(*model);
}

bool near(f32 a, f32 b, f32 tolerance = 1e-4f) { return std::abs(a - b) <= tolerance; }
bool near(glm::vec3 a, glm::vec3 b, f32 tolerance = 1e-4f) { return glm::length(a - b) <= tolerance; }
bool near(const glm::mat4& a, const glm::mat4& b, f32 tolerance = 1e-3f) {
  for (int c = 0; c < 4; ++c) {
    for (int r = 0; r < 4; ++r) {
      if (std::abs(a[c][r] - b[c][r]) > tolerance) return false;
    }
  }
  return true;
}

// A two-node skeleton: "hips" (a root, 1 m up) with "spine" under it.
Skeleton twoNodes() {
  Skeleton s;
  s.names = {"hips", "spine"};
  s.parents = {-1, 0};
  s.rest = {NodeTransform{.translation = {0.0f, 1.0f, 0.0f}}, NodeTransform{.translation = {0.0f, 0.5f, 0.0f}}};
  s.order = {0, 1};
  return s;
}

AnimChannel channel(std::string node, AnimPath path, AnimInterpolation interpolation, std::vector<f32> times,
                    std::vector<glm::vec4> values) {
  return {.node = std::move(node), .path = path, .interpolation = interpolation, .times = std::move(times),
          .values = std::move(values)};
}

class RecordingRenderer final : public render::Renderer {
 public:
  [[nodiscard]] std::string_view name() const noexcept override { return "recording"; }
  [[nodiscard]] Status onFramebufferResized(platform::Extent2D) override { return {}; }
  [[nodiscard]] Status renderFrame(const FrameTime&, const render::FrameData&) override { return {}; }
  Result<render::MeshHandle> createMesh(const render::MeshData& mesh, std::string_view) override {
    skinned += mesh.skin.empty() ? 0 : 1;
    return render::MeshHandle{.index = next++, .generation = 0};
  }
  Result<render::TextureHandle> createTexture(const render::ImageData&, render::TextureUsage,
                                              std::string_view) override {
    return render::TextureHandle{.index = next++, .generation = 0};
  }
  Status setEnvironment(const render::HdrImage&, const render::EnvironmentQuality&) override { return {}; }
  void destroyMesh(render::MeshHandle) noexcept override {}
  void destroyTexture(render::TextureHandle) noexcept override {}

  u32 next = 0;
  int skinned = 0;
};

}  // namespace

TEST_CASE("a rigged glTF: its node tree, skin, per-vertex weights and animation are read") {
  const ModelData model = riggedSimple();

  REQUIRE(model.skeleton.size() == 5);
  CHECK(model.skeleton.find("Bone") == 3);
  CHECK(model.skeleton.find("Bone.001") == 4);
  CHECK(model.skeleton.parents[4] == 3);
  CHECK(model.skeleton.parents[0] == -1);
  // Parents come before children in the order.
  std::vector<int> position(model.skeleton.size());
  for (usize i = 0; i < model.skeleton.order.size(); ++i) position[model.skeleton.order[i]] = static_cast<int>(i);
  for (usize n = 0; n < model.skeleton.size(); ++n) {
    if (model.skeleton.parents[n] >= 0) CHECK(position[static_cast<usize>(model.skeleton.parents[n])] < position[n]);
  }

  REQUIRE(model.skins.size() == 1);
  CHECK(model.skins[0].joints == std::vector<u32>{3, 4});
  CHECK(model.skins[0].inverseBind.size() == 2);

  REQUIRE(model.draws.size() == 1);
  CHECK(model.draws[0].skin == 0);
  CHECK(model.draws[0].node == 2);
  CHECK(near(model.draws[0].transform, glm::mat4(1.0f)));  // placed by its joints, not its node

  const render::MeshData& mesh = model.primitives[0].mesh;
  REQUIRE(mesh.skin.size() == mesh.vertices.size());
  for (const render::SkinVertex& v : mesh.skin) {
    CHECK(u32{v.weights[0]} + v.weights[1] + v.weights[2] + v.weights[3] == 65535u);
    for (int k = 0; k < 4; ++k) CHECK(v.joints[k] < 2);
  }

  // Measured as the skeleton places it (Z_UP turns the file's z-up cylinder
  // upright), not as the raw vertices lie.
  CHECK(model.bounds.size().y > model.bounds.size().x * 2.0f);
  CHECK(model.bounds.size().y > model.bounds.size().z * 2.0f);

  REQUIRE(model.animations.size() == 1);
  const AnimationClip& clip = model.animations[0];
  CHECK(clip.channels.size() == 3);
  CHECK(clip.channels[0].node == "Bone.001");
  CHECK(near(clip.duration, 2.0833f, 1e-3f));
}

TEST_CASE("joint palettes: every joint gives the same placement in the bind pose; posed, the bent joint differs") {
  ModelData data = riggedSimple();
  RecordingRenderer renderer;
  auto model = uploadModel(renderer, std::move(data), "RiggedSimple");
  REQUIRE(model.has_value());
  CHECK(renderer.skinned == 1);
  CHECK(model->skinned());

  render::FrameData rest;
  model->extract(glm::mat4(1.0f), rest);
  REQUIRE(rest.joints.size() == 2);
  REQUIRE(rest.meshes.size() == 1);
  CHECK(rest.meshes[0].firstJoint == 0);
  CHECK(near(rest.joints[0], rest.joints[1]));  // the file's rest pose is its bind pose

  Animator animator(model->skeleton());
  animator.addClip("bend", model->animations()[0], true, false);
  animator.play("bend");
  animator.update(1.0f);
  render::FrameData posed;
  posed.joints.resize(3);  // palettes are appended after what is there
  model->extract(glm::mat4(1.0f), posed, &animator.pose());
  REQUIRE(posed.joints.size() == 5);
  CHECK(posed.meshes[0].firstJoint == 3);
  CHECK(near(posed.joints[3], rest.joints[0]));    // "Bone" is not animated
  CHECK(!near(posed.joints[4], rest.joints[1]));  // "Bone.001" has turned
}

TEST_CASE("sampling: step holds, linear interpolates, before and after the keys clamp") {
  const Skeleton skeleton = twoNodes();
  AnimationClip clip{.name = "test", .duration = 2.0f};
  clip.channels.push_back(channel("spine", AnimPath::Translation, AnimInterpolation::Linear, {0.0f, 2.0f},
                                  {{0.0f, 0.0f, 0.0f, 0.0f}, {2.0f, 4.0f, 0.0f, 0.0f}}));
  clip.channels.push_back(channel("hips", AnimPath::Scale, AnimInterpolation::Step, {0.0f, 1.0f},
                                  {{1.0f, 1.0f, 1.0f, 0.0f}, {3.0f, 3.0f, 3.0f, 0.0f}}));
  const BoundClip bound = bindClip(clip, skeleton, false);

  Pose pose = restPose(skeleton);
  sampleClip(bound, skeleton, 0.5f, pose);
  CHECK(near(pose[1].translation, {0.5f, 1.0f, 0.0f}));
  CHECK(near(pose[0].scale, {1.0f, 1.0f, 1.0f}));  // step: the first key until the second
  sampleClip(bound, skeleton, 1.5f, pose);
  CHECK(near(pose[0].scale, {3.0f, 3.0f, 3.0f}));
  sampleClip(bound, skeleton, -1.0f, pose);
  CHECK(near(pose[1].translation, {0.0f, 0.0f, 0.0f}));
  sampleClip(bound, skeleton, 9.0f, pose);
  CHECK(near(pose[1].translation, {2.0f, 4.0f, 0.0f}));
}

TEST_CASE("rotations take the shorter arc; cubic splines pass through their keys and follow their tangents") {
  const Skeleton skeleton = twoNodes();
  const glm::quat quarter = glm::angleAxis(glm::radians(90.0f), glm::vec3(0.0f, 1.0f, 0.0f));
  AnimationClip clip{.name = "turn", .duration = 1.0f};
  clip.channels.push_back(channel("hips", AnimPath::Rotation, AnimInterpolation::Linear, {0.0f, 1.0f},
                                  {{0.0f, 0.0f, 0.0f, 1.0f}, {quarter.x, quarter.y, quarter.z, quarter.w}}));
  // Cubic: (in-tangent, value, out-tangent) per key. 0 -> 1 with zero
  // tangents is smoothstep: 0.5 at the middle, eased at the ends.
  clip.channels.push_back(channel("spine", AnimPath::Translation, AnimInterpolation::CubicSpline, {0.0f, 1.0f},
                                  {{0, 0, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}, {1, 0, 0, 0}, {0, 0, 0, 0}}));
  const BoundClip bound = bindClip(clip, skeleton, false);
  Pose pose = restPose(skeleton);
  sampleClip(bound, skeleton, 0.5f, pose);
  const glm::vec3 forward = pose[0].rotation * glm::vec3(1.0f, 0.0f, 0.0f);
  CHECK(near(forward, glm::normalize(glm::vec3(1.0f, 0.0f, -1.0f)), 1e-3f));  // 45 degrees of the 90
  CHECK(near(pose[1].translation.x, 0.5f));
  sampleClip(bound, skeleton, 0.25f, pose);
  CHECK(near(pose[1].translation.x, 0.15625f));  // 3t^2 - 2t^3 at t = 1/4
  sampleClip(bound, skeleton, 1.0f, pose);
  CHECK(near(pose[1].translation.x, 1.0f));
}

TEST_CASE("clips bind by node name: from another file's numbering, unknown names ignored, in place holds x and z") {
  const Skeleton skeleton = twoNodes();
  AnimationClip clip{.name = "walk", .duration = 1.0f};
  clip.channels.push_back(channel("tail", AnimPath::Translation, AnimInterpolation::Linear, {0.0f, 1.0f},
                                  {{9, 9, 9, 0}, {9, 9, 9, 0}}));
  clip.channels.push_back(channel("hips", AnimPath::Translation, AnimInterpolation::Linear, {0.0f, 1.0f},
                                  {{0.0f, 1.0f, 0.0f, 0.0f}, {0.0f, 1.2f, 3.0f, 0.0f}}));
  clip.channels.push_back(channel("spine", AnimPath::Translation, AnimInterpolation::Linear, {0.0f, 1.0f},
                                  {{0.0f, 0.5f, 0.0f, 0.0f}, {1.0f, 0.5f, 0.0f, 0.0f}}));

  const BoundClip moving = bindClip(clip, skeleton, false);
  CHECK(moving.targets == std::vector<i32>{-1, 0, 1});
  CHECK(moving.rootTranslation == -1);
  Pose pose = restPose(skeleton);
  sampleClip(moving, skeleton, 1.0f, pose);
  CHECK(near(pose[0].translation, {0.0f, 1.2f, 3.0f}));

  const BoundClip inPlace = bindClip(clip, skeleton, true);
  CHECK(inPlace.rootTranslation == 1);  // the hips: the shallowest translated node
  pose = restPose(skeleton);
  sampleClip(inPlace, skeleton, 1.0f, pose);
  CHECK(near(pose[0].translation, {0.0f, 1.2f, 0.0f}));  // bobs up, does not walk off
  CHECK(near(pose[1].translation, {1.0f, 0.5f, 0.0f}));  // the rest moves as made
}

TEST_CASE("the animator loops, crossfades from the last clip to the new one, and keeps its speed") {
  const Skeleton skeleton = twoNodes();
  AnimationClip left{.name = "left", .duration = 1.0f};
  left.channels.push_back(channel("spine", AnimPath::Translation, AnimInterpolation::Step, {0.0f},
                                  {{-1.0f, 0.5f, 0.0f, 0.0f}}));
  AnimationClip right{.name = "right", .duration = 1.0f};
  right.channels.push_back(channel("spine", AnimPath::Translation, AnimInterpolation::Step, {0.0f},
                                   {{1.0f, 0.5f, 0.0f, 0.0f}}));
  AnimationClip ramp{.name = "ramp", .duration = 2.0f};
  ramp.channels.push_back(channel("hips", AnimPath::Translation, AnimInterpolation::Linear, {0.0f, 2.0f},
                                  {{0.0f, 0.0f, 0.0f, 0.0f}, {0.0f, 2.0f, 0.0f, 0.0f}}));

  Animator animator(skeleton);
  CHECK(animator.addClip("left", left, true, false) == 0);
  CHECK(animator.addClip("right", right, true, false) == 1);
  CHECK(animator.addClip("ramp", ramp, true, false) == 2);
  CHECK(animator.find("right") == 1);
  CHECK(animator.find("jump") == -1);
  CHECK(!animator.play("jump"));

  animator.update(0.1f);  // nothing playing: the rest pose
  CHECK(near(animator.pose()[1].translation, {0.0f, 0.5f, 0.0f}));

  animator.play("left");  // the first clip starts at once
  animator.update(0.1f);
  CHECK(near(animator.pose()[1].translation.x, -1.0f));

  animator.play("right", 0.4f);
  animator.update(0.2f);  // half way through the fade
  CHECK(near(animator.pose()[1].translation.x, 0.0f));
  animator.update(0.2f);  // done
  CHECK(near(animator.pose()[1].translation.x, 1.0f));

  animator.play("ramp", 0.0f, 2.0f);  // twice as fast: 2 s of clip in 1 s
  animator.update(0.5f);
  CHECK(near(animator.pose()[0].translation.y, 1.0f));
  animator.update(0.75f);  // 2.5 s of a 2 s loop: back to 0.5
  CHECK(near(animator.pose()[0].translation.y, 0.5f));
  CHECK(animator.current() == 2);
}

TEST_CASE("textures can be capped as they load: halved with a box filter until they fit") {
  render::ImageData image{.width = 4, .height = 2};
  // Left 2x2 block: 0, 100, 200, 100 (average 100); right block all 40.
  const u8 left[4] = {0, 100, 200, 100};
  for (u32 y = 0; y < 2; ++y) {
    for (u32 x = 0; x < 4; ++x) {
      const u8 v = x < 2 ? left[y * 2 + x] : 40;
      for (int c = 0; c < 4; ++c) image.rgba.push_back(std::byte{v});
    }
  }
  const render::ImageData half = halveImage(image);
  REQUIRE(half.width == 2);
  REQUIRE(half.height == 1);
  CHECK(std::to_integer<int>(half.rgba[0]) == 100);
  CHECK(std::to_integer<int>(half.rgba[4]) == 40);
  const render::ImageData one = halveImage(halveImage(half));
  CHECK(one.width == 1);
  CHECK(one.height == 1);
}

TEST_CASE("a clip file with no mesh (tools/strip_gltf_animation.py) loads and drives the full model's skeleton") {
  const std::filesystem::path path = std::filesystem::path(PLAYGROUND_TEST_ASSETS) / "RiggedSimple_clip.glb";
  auto clipFile = decodeGltf(readFile(path), path);
  REQUIRE_MESSAGE(clipFile.has_value(), (clipFile ? "" : clipFile.error().message));
  CHECK(clipFile->draws.empty());
  CHECK(clipFile->primitives.empty());
  REQUIRE(clipFile->animations.size() == 1);
  CHECK(clipFile->animations[0].name == "bend");

  const ModelData full = riggedSimple();
  // Same motion from either file.
  const BoundClip fromClip = bindClip(clipFile->animations[0], full.skeleton, false);
  const BoundClip fromFull = bindClip(full.animations[0], full.skeleton, false);
  CHECK(fromClip.targets == fromFull.targets);
  Pose a = restPose(full.skeleton);
  Pose b = restPose(full.skeleton);
  sampleClip(fromClip, full.skeleton, 0.7f, a);
  sampleClip(fromFull, full.skeleton, 0.7f, b);
  for (usize n = 0; n < a.size(); ++n) {
    CHECK(near(a[n].translation, b[n].translation));
    CHECK(near(glm::abs(glm::dot(a[n].rotation, b[n].rotation)), 1.0f));
  }
}

TEST_CASE("a frame starts with no joint palettes: last frame's do not pile up") {
  // Each frame's skinned characters append their palettes; FrameData::clear
  // runs between frames. Left over, they grew by a character's worth every
  // frame until the renderer's limit stopped the game (~15 s into a mission).
  render::FrameData frame;
  frame.joints.assign(300, glm::mat4(1.0f));
  frame.meshes.push_back({});
  frame.clear();
  CHECK(frame.joints.empty());
  CHECK(frame.meshes.empty());
}

TEST_CASE("every character the game ships loads: its light body, and each clip moves that body's bones") {
  // The models from the Blender sessions (app/assets/models/characters): a
  // file the loader cannot read, or a clip whose bones have other names,
  // would leave that character as boxes, or crash a player's game.
  namespace fs = std::filesystem;
  const fs::path root = PLAYGROUND_CHARACTERS;
  REQUIRE(fs::is_directory(root));
  int characters = 0;
  for (const fs::directory_entry& folder : fs::directory_iterator(root)) {
    if (!folder.is_directory()) continue;
    const std::string id = folder.path().filename().string();
    CAPTURE(id);
    REQUIRE(fs::is_regular_file(folder.path() / "body.glb"));
    // The light body is the one slow PCs load; its textures are already 1024.
    const fs::path lightPath = folder.path() / "body_light.glb";
    REQUIRE(fs::is_regular_file(lightPath));
    std::ifstream in(lightPath, std::ios::binary);
    std::vector<char> raw((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    auto body = engine::decodeGltf(std::as_bytes(std::span(raw)), lightPath);
    REQUIRE_MESSAGE(body.has_value(), (body ? std::string() : body.error().message));
    CHECK_FALSE(body->draws.empty());
    CHECK(body->skins.size() <= 1);  // one skeleton, or none (a mast that does not move)
    for (const char* clipName : {"idle", "walk", "run", "attack", "down", "talk"}) {
      const fs::path clipPath = folder.path() / (std::string(clipName) + ".glb");
      if (!fs::is_regular_file(clipPath)) continue;
      CAPTURE(clipName);
      std::ifstream clipIn(clipPath, std::ios::binary);
      std::vector<char> clipRaw((std::istreambuf_iterator<char>(clipIn)), std::istreambuf_iterator<char>());
      auto clip = engine::decodeGltf(std::as_bytes(std::span(clipRaw)), clipPath);
      REQUIRE_MESSAGE(clip.has_value(), (clip ? std::string() : clip.error().message));
      REQUIRE(clip->animations.size() == 1);
      const engine::BoundClip bound = engine::bindClip(clip->animations[0], body->skeleton, true);
      for (usize c = 0; c < bound.targets.size(); ++c) {
        CAPTURE(clip->animations[0].channels[c].node);
        CHECK(bound.targets[c] >= 0);  // every bone the clip moves is in the body
      }
    }
    ++characters;
  }
  CHECK(characters >= 36);
}

TEST_CASE("every gun model loads, with the places and bones the view model poses it by") {
  // assets/models/guns/<shape>: the trigger (where the right hand's grip is
  // found) and a muzzle; the long guns a hand_front for the left hand. The
  // arms: both forearms and hands, and each hand's fingers.
  namespace fs = std::filesystem;
  const fs::path root = PLAYGROUND_GUNS;
  const auto load = [](const fs::path& path) {
    std::ifstream in(path, std::ios::binary);
    std::vector<char> raw((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    return engine::decodeGltf(std::as_bytes(std::span(raw)), path);
  };
  for (const char* shape : {"pistol", "smg", "carbine", "rifle", "marksman", "sniper", "shotgun", "lmg", "launcher",
                            "grenade", "induction"}) {
    CAPTURE(shape);
    for (const char* version : {"body", "brandt", "choir", "cradle", "halcyon", "kourou", "salvage", "vesper"}) {
     for (const char* end : {".glb", "_light.glb"}) {
      const std::string file = std::string(version) + end;
      if (std::string_view(version) != "body" && !fs::is_regular_file(root / shape / file)) continue;  // a maker's: optional
      CAPTURE(file);
      auto gun = load(root / shape / file);
      REQUIRE_MESSAGE(gun.has_value(), (gun ? std::string() : gun.error().message));
      CHECK_FALSE(gun->draws.empty());
      CHECK(gun->skeleton.find("trigger") >= 0);
      CHECK((gun->skeleton.find("muzzle") >= 0 || gun->skeleton.find("muzzle_1") >= 0));
      if (std::string_view(shape) != "pistol") CHECK(gun->skeleton.find("hand_front") >= 0);
     }
    }
  }
  for (const char* file : {"body.glb", "body_light.glb"}) {
    CAPTURE(file);
    auto arms = load(root / "arms" / file);
    REQUIRE_MESSAGE(arms.has_value(), (arms ? std::string() : arms.error().message));
    for (const char* bone : {"DEF-root", "DEF-forearm.R", "DEF-forearm.L", "DEF-hand.R", "DEF-hand.L", "DEF-f_index.01.R",
                             "DEF-f_index.03.L", "DEF-thumb.02.R"}) {
      CAPTURE(bone);
      CHECK(arms->skeleton.find(bone) >= 0);
    }
  }
}

TEST_CASE("every prop model loads: its light copy, with something to draw") {
  // assets/models/props/<id>: crates, cores, ships, the stations' furniture.
  namespace fs = std::filesystem;
  int props = 0, many = 0;
  for (const fs::directory_entry& folder : fs::directory_iterator(fs::path(PLAYGROUND_PROPS))) {
    if (!folder.is_directory()) continue;
    const std::string id = folder.path().filename().string();
    CAPTURE(id);
    REQUIRE(fs::is_regular_file(folder.path() / "body.glb"));
    REQUIRE(fs::is_regular_file(folder.path() / "body_light.glb"));
    // The light copy, and the lighter one for scenery used many times over where there is one.
    for (const char* file : {"body_light.glb", "body_many.glb"}) {
      const fs::path path = folder.path() / file;
      if (!fs::is_regular_file(path)) continue;
      CAPTURE(file);
      std::ifstream in(path, std::ios::binary);
      std::vector<char> raw((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
      auto model = engine::decodeGltf(std::as_bytes(std::span(raw)), path);
      REQUIRE_MESSAGE(model.has_value(), (model ? std::string() : model.error().message));
      CHECK_FALSE(model->draws.empty());
      if (std::string_view(file) == "body_many.glb") ++many;
    }
    ++props;
  }
  CHECK(props >= 67);
  CHECK(many >= 25);
}
