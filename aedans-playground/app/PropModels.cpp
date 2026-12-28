#include "PropModels.h"

#include "playground/core/Log.h"

#include <algorithm>
#include <system_error>

#include <glm/ext/matrix_transform.hpp>

namespace playground::app {

using log::Category;

PropModels::PropModels(render::Renderer& renderer, JobSystem& jobs, std::filesystem::path root, u32 maxTextureSize,
                       bool light)
    : root_(std::move(root)), light_(light), assets_(jobs, root_) {
  assets_.registerType<engine::Model>(engine::gltfLoader(renderer, {.maxTextureSize = maxTextureSize}));
}

PropModels::~PropModels() { assets_.clear(); }

void PropModels::update() { (void)assets_.update(); }

const engine::Model* PropModels::get(std::string_view id, bool many) {
  const std::string key = many ? std::string(id) + "#many" : std::string(id);
  auto it = slots_.find(key);
  if (it == slots_.end()) {
    Slot slot;
    std::error_code ec;
    const std::string folder(id);
    if (!std::filesystem::is_regular_file(root_ / folder / "body.glb", ec)) {
      slot.state = Slot::State::Missing;  // no model made yet: the boxes, quietly
    } else if (many && std::filesystem::is_regular_file(root_ / folder / "body_many.glb", ec)) {
      slot.handle = assets_.load<engine::Model>(folder + "/body_many.glb");
    } else {
      const bool useLight = light_ && std::filesystem::is_regular_file(root_ / folder / "body_light.glb", ec);
      slot.handle = assets_.load<engine::Model>(folder + (useLight ? "/body_light.glb" : "/body.glb"));
    }
    it = slots_.emplace(key, slot).first;
  }
  Slot& slot = it->second;
  if (slot.state == Slot::State::Loading) {
    if (assets_.state(slot.handle) == engine::AssetState::Loading) return nullptr;
    if (assets_.get(slot.handle) == nullptr) {
      const Error* error = assets_.error(slot.handle);
      log::warn(Category::Game, "prop \"{}\" did not load ({}); its boxes stay", it->first,
                error != nullptr ? error->message : "no reason given");
      slot.state = Slot::State::Missing;
      return nullptr;
    }
    slot.state = Slot::State::Ready;
    log::info(Category::Game, "prop \"{}\" ready", it->first);
  }
  return slot.state == Slot::State::Ready ? assets_.get(slot.handle) : nullptr;
}

bool PropModels::draw(render::FrameData& frame, std::string_view id, const glm::mat4& place, f32 size,
                      bool castsShadow, bool centred) {
  const engine::Model* model = get(id);
  if (model == nullptr) return false;
  const engine::Bounds& b = model->bounds();
  const glm::vec3 extent = b.max - b.min;
  const f32 longest = std::max({extent.x, extent.y, extent.z, 1e-4f});
  const f32 scale = size > 0.0f ? size / longest : 1.0f;
  // Standing on the origin: its footprint's middle under it, its lowest point on it.
  const glm::vec3 base{(b.min.x + b.max.x) * 0.5f, centred ? (b.min.y + b.max.y) * 0.5f : b.min.y,
                       (b.min.z + b.max.z) * 0.5f};
  const glm::mat4 fit = glm::translate(glm::scale(glm::mat4(1.0f), glm::vec3(scale)), -base);
  const usize first = frame.meshes.size();
  model->extract(place * fit, frame);
  for (usize i = first; i < frame.meshes.size(); ++i) frame.meshes[i].castsShadow = castsShadow;
  return true;
}

bool PropModels::drawFitted(render::FrameData& frame, std::string_view id, const glm::mat4& place, glm::vec3 size,
                            bool castsShadow, bool many) {
  const engine::Model* model = get(id, many);
  if (model == nullptr) return false;
  const engine::Bounds& b = model->bounds();
  const glm::vec3 extent = glm::max(b.max - b.min, glm::vec3(1e-4f));
  const glm::vec3 base{(b.min.x + b.max.x) * 0.5f, b.min.y, (b.min.z + b.max.z) * 0.5f};
  const glm::mat4 fit = glm::translate(glm::scale(glm::mat4(1.0f), size / extent), -base);
  const usize first = frame.meshes.size();
  model->extract(place * fit, frame);
  for (usize i = first; i < frame.meshes.size(); ++i) frame.meshes[i].castsShadow = castsShadow;
  return true;
}

}  // namespace playground::app
