#include "GunModels.h"

#include "playground/core/Log.h"

#include <cmath>
#include <format>
#include <system_error>

#include <glm/gtc/matrix_transform.hpp>
#include <glm/gtc/quaternion.hpp>
#include <glm/gtx/matrix_decompose.hpp>

namespace playground::app {

using game::erebus::GunShape;
using log::Category;

std::string_view gunFolder(GunShape shape) noexcept {
  switch (shape) {
    case GunShape::Pistol: return "pistol";
    case GunShape::Smg: return "smg";
    case GunShape::Carbine: return "carbine";
    case GunShape::Rifle: return "rifle";
    case GunShape::Marksman: return "marksman";
    case GunShape::Sniper: return "sniper";
    case GunShape::Shotgun: return "shotgun";
    case GunShape::Lmg: return "lmg";
    case GunShape::Launcher: return "launcher";
    case GunShape::Grenade: return "grenade";
    case GunShape::Induction: return "induction";
  }
  return "rifle";
}

// --- Posing by hand ------------------------------------------------------------

RestNodes restNodes(const engine::Skeleton& skeleton) {
  return RestNodes{.world = poseWorld(skeleton, skeleton.rest)};
}

std::vector<glm::mat4> poseWorld(const engine::Skeleton& skeleton, const engine::Pose& pose) {
  std::vector<glm::mat4> world(skeleton.size(), glm::mat4(1.0f));
  for (const u32 i : skeleton.order) {  // each after its parent
    const glm::mat4 local = pose[i].matrix();
    const i32 parent = skeleton.parents[i];
    world[i] = parent >= 0 ? world[static_cast<usize>(parent)] * local : local;
  }
  return world;
}

namespace {

glm::mat3 rotationOf(const glm::mat4& m) {
  glm::mat3 r(m);
  for (int c = 0; c < 3; ++c) {
    const f32 len = glm::length(r[c]);
    if (len > 1e-8f) r[c] /= len;
  }
  return r;
}

glm::mat4 parentOf(const engine::Skeleton& skeleton, const RestNodes& rest, i32 node) {
  const i32 parent = skeleton.parents[static_cast<usize>(node)];
  return parent >= 0 ? rest.world[static_cast<usize>(parent)] : glm::mat4(1.0f);
}

}  // namespace

void moveNode(engine::Pose& pose, const engine::Skeleton& skeleton, const RestNodes& rest, i32 node, glm::vec3 delta) {
  if (node < 0) return;
  // A move in the model's space, as a change of the node's own translation
  // (which is in its parent's frame).
  const glm::mat4 parent = parentOf(skeleton, rest, node);
  const glm::vec3 local = glm::inverse(glm::mat3(parent)) * delta;
  pose[static_cast<usize>(node)].translation += local;
}

void turnNode(engine::Pose& pose, const engine::Skeleton& skeleton, const RestNodes& rest, i32 node, glm::vec3 axis,
              f32 radians) {
  if (node < 0 || std::fabs(radians) < 1e-6f) return;
  // The model-space axis seen from the node's own frame at rest; turning
  // about it there turns the node in place.
  const glm::mat3 world = rotationOf(rest.world[static_cast<usize>(node)]);
  const glm::vec3 localAxis = glm::normalize(glm::transpose(world) * axis);
  engine::NodeTransform& t = pose[static_cast<usize>(node)];
  t.rotation = glm::normalize(t.rotation * glm::angleAxis(radians, localAxis));
  (void)skeleton;
}

void hideNode(engine::Pose& pose, i32 node) {
  if (node >= 0) pose[static_cast<usize>(node)].scale = glm::vec3(1e-4f);
}

void placeNode(engine::Pose& pose, i32 node, const glm::mat4& parentWorld, const glm::mat4& desired) {
  if (node < 0) return;
  const glm::mat4 local = glm::inverse(parentWorld) * desired;
  engine::NodeTransform& t = pose[static_cast<usize>(node)];
  t.translation = glm::vec3(local[3]);
  t.rotation = glm::normalize(glm::quat_cast(rotationOf(local)));
}

// --- GunModels -------------------------------------------------------------------

GunModels::GunModels(render::Renderer& renderer, JobSystem& jobs, std::filesystem::path root, u32 maxTextureSize,
                     bool light)
    : root_(std::move(root)), light_(light), assets_(jobs, root_) {
  assets_.registerType<engine::Model>(engine::gltfLoader(renderer, {.maxTextureSize = maxTextureSize}));
}

GunModels::~GunModels() { assets_.clear(); }

void GunModels::update() { (void)assets_.update(); }

namespace {

// The makers' file names, in GunModels::gunSlots_ order after the shape's own.
constexpr std::array<std::pair<std::string_view, std::string_view>, 7> kMakers{{{"BRANDT", "brandt"},
                                                                                 {"CHOIR", "choir"},
                                                                                 {"CRADLE WORKS", "cradle"},
                                                                                 {"HALCYON", "halcyon"},
                                                                                 {"KOUROU ARMS", "kourou"},
                                                                                 {"CYBER SALVAGE", "salvage"},
                                                                                 {"VESPER", "vesper"}}};

}  // namespace

bool GunModels::start(Slot& slot, const std::string& folder, const std::string& file) {
  std::error_code ec;
  if (!std::filesystem::is_regular_file(root_ / folder / (file + ".glb"), ec)) {
    slot.state = Slot::State::Missing;  // no model made yet: the boxes, quietly
    return false;
  }
  const bool useLight = light_ && std::filesystem::is_regular_file(root_ / folder / (file + "_light.glb"), ec);
  slot.handle = assets_.load<engine::Model>(folder + "/" + file + (useLight ? "_light.glb" : ".glb"));
  slot.state = Slot::State::Loading;
  return true;
}

const engine::Model* GunModels::ready(Slot& slot, const std::string& folder, const std::string& file) {
  if (slot.state == Slot::State::Unasked && !start(slot, folder, file)) return nullptr;
  if (slot.state == Slot::State::Missing) return nullptr;
  if (slot.state == Slot::State::Loading) {
    if (assets_.state(slot.handle) == engine::AssetState::Loading) return nullptr;
    if (assets_.get(slot.handle) == nullptr) {
      const Error* error = assets_.error(slot.handle);
      log::warn(Category::Game, "the {} model did not load ({}); the boxes stay", folder,
                error != nullptr ? error->message : "no reason given");
      slot.state = Slot::State::Missing;
      return nullptr;
    }
    slot.state = Slot::State::Ready;
    return nullptr;  // filled in by the caller on this same call
  }
  return assets_.get(slot.handle);
}

const GunModel* GunModels::gun(GunShape shape, std::string_view maker) {
  const usize i = static_cast<usize>(shape);
  usize v = 0;
  for (usize k = 0; k < kMakers.size(); ++k) {
    if (kMakers[k].first == maker) v = k + 1;
  }
  Slot& slot = gunSlots_[i][v];
  const Slot::State before = slot.state;
  const std::string folder(gunFolder(shape));
  const std::string file = v == 0 ? std::string("body") : std::string(kMakers[v - 1].second);
  const engine::Model* model = ready(slot, folder, file);
  // A maker's version not made (or not loading): the shape's own.
  if (v != 0 && slot.state == Slot::State::Missing) return gun(shape);
  if (slot.state != Slot::State::Ready) return nullptr;
  GunModel& g = guns_[i][v];
  if (before != Slot::State::Ready) {  // just finished: learn its places and parts
    model = assets_.get(slot.handle);
    const engine::Skeleton& sk = model->skeleton();
    g = GunModel{};
    g.model = model;
    g.rest = restNodes(sk);
    const auto at = [&](std::string_view name, glm::vec3 fallback) {
      const i32 n = sk.find(name);
      return n >= 0 ? glm::vec3(g.rest.world[static_cast<usize>(n)][3]) : fallback;
    };
    const engine::Bounds& b = model->bounds();
    g.muzzle = at("muzzle", glm::vec3(0.0f, (b.min.y + b.max.y) * 0.5f, b.max.z));
    g.trigger = at("trigger", glm::vec3(0.0f, (b.min.y + b.max.y) * 0.5f, b.min.z + (b.max.z - b.min.z) * 0.3f));
    g.hasHandFront = sk.find("hand_front") >= 0;
    g.handFront = at("hand_front", g.muzzle * 0.5f + g.trigger * 0.5f);
    g.mag = sk.find("mag");
    g.bolt = sk.find("bolt");
    g.slide = sk.find("slide");
    g.pump = sk.find("pump");
    g.triggerNode = sk.find("trigger");
    g.hammer = sk.find("hammer");
    g.cover = sk.find("cover");
    g.cylinder = sk.find("cylinder");
    g.rockets = {sk.find("rocket_1"), sk.find("rocket_2")};
    log::info(Category::Game, "gun model \"{}/{}\" ready: {:.2f} m long", folder, file, b.max.z - b.min.z);
  }
  return &g;
}

const ArmsModel* GunModels::arms() {
  const Slot::State before = armsSlot_.state;
  (void)ready(armsSlot_, "arms");
  if (armsSlot_.state != Slot::State::Ready) return nullptr;
  if (before != Slot::State::Ready) {
    const engine::Model* model = assets_.get(armsSlot_.handle);
    const engine::Skeleton& sk = model->skeleton();
    ArmsModel& a = arms_;
    a = ArmsModel{};
    a.model = model;
    a.rest = restNodes(sk);
    a.root = sk.find("DEF-root");
    static constexpr std::array<std::string_view, 5> kFingers{"f_index", "f_middle", "f_ring", "f_pinky", "thumb"};
    for (usize side = 0; side < 2; ++side) {
      const std::string s = side == 0 ? ".R" : ".L";
      a.forearm[side] = sk.find("DEF-forearm" + s);
      a.hand[side] = sk.find("DEF-hand" + s);
      for (usize f = 0; f < kFingers.size(); ++f) {
        for (usize j = 0; j < 3; ++j) {
          a.fingers[side][f][j] = sk.find(std::format("DEF-{}.0{}{}", kFingers[f], j + 1, s));
        }
      }
    }
    if (a.hand[0] >= 0) a.forearmLength = glm::length(sk.rest[static_cast<usize>(a.hand[0])].translation);
    if (a.root < 0 || a.forearm[0] < 0 || a.forearm[1] < 0 || a.hand[0] < 0 || a.hand[1] < 0) {
      log::warn(Category::Game, "the arms model has not got the bones it needs; the boxes stay");
      armsSlot_.state = Slot::State::Missing;
      return nullptr;
    }
    log::info(Category::Game, "first-person arms model ready");
  }
  return &arms_;
}

}  // namespace playground::app
