#include "CharacterModels.h"

#include "playground/core/Log.h"

#include <algorithm>
#include <array>
#include <system_error>

#include <glm/ext/matrix_transform.hpp>
#include <glm/trigonometric.hpp>

namespace playground::app {

using log::Category;

namespace {

// The clip files a character folder may hold, all optional.
constexpr std::array<std::string_view, 6> kClipFiles{"idle", "walk", "run", "down", "talk", "attack"};

// How fast each clip moves the body as made (metres a second): playback
// scales so the feet keep pace with the game's movement.
constexpr f32 kWalkClipSpeed = 1.4f;
constexpr f32 kRunClipSpeed = 4.2f;

}  // namespace

std::span<const std::string_view> clipNamesFor(Motion motion) noexcept {
  static constexpr std::array<std::string_view, 1> idle{"idle"};
  static constexpr std::array<std::string_view, 2> walk{"walk", "run"};
  static constexpr std::array<std::string_view, 2> run{"run", "walk"};
  static constexpr std::array<std::string_view, 2> down{"down", "idle"};
  static constexpr std::array<std::string_view, 2> attack{"attack", "idle"};
  switch (motion) {
    case Motion::Walk: return walk;
    case Motion::Run: return run;
    case Motion::Down: return down;
    case Motion::Attack: return attack;
    case Motion::Idle:
    default: return idle;
  }
}

// --- CharacterModels ----------------------------------------------------------

CharacterModels::CharacterModels(render::Renderer& renderer, JobSystem& jobs, std::filesystem::path root,
                                 u32 maxTextureSize, bool light)
    : root_(std::move(root)), light_(light), assets_(jobs, root_) {
  assets_.registerType<engine::Model>(engine::gltfLoader(renderer, {.maxTextureSize = maxTextureSize}));
}

CharacterModels::~CharacterModels() { assets_.clear(); }

void CharacterModels::update() {
  (void)assets_.update();
  for (auto& [id, entry] : entries_) {
    if (entry.state == Entry::State::Loading) finish(entry);
  }
}

bool CharacterModels::exists(std::string_view id) const {
  std::error_code ec;
  return std::filesystem::is_regular_file(root_ / id / "body.glb", ec);
}

const Character* CharacterModels::get(std::string_view id) {
  auto it = entries_.find(id);
  if (it == entries_.end()) {
    Entry entry;
    entry.character.id = std::string(id);
    if (!exists(id)) {
      entry.state = Entry::State::Missing;  // no model made yet: the boxes, quietly
    } else {
      std::error_code lightEc;
      const bool useLight = light_ && std::filesystem::is_regular_file(root_ / id / "body_light.glb", lightEc);
      entry.body = assets_.load<engine::Model>(std::string(id) + (useLight ? "/body_light.glb" : "/body.glb"));
      for (const std::string_view clip : kClipFiles) {
        std::error_code ec;
        const std::filesystem::path file = root_ / id / (std::string(clip) + ".glb");
        if (std::filesystem::is_regular_file(file, ec)) {
          entry.clips.emplace_back(std::string(clip),
                                   assets_.load<engine::Model>(std::string(id) + "/" + std::string(clip) + ".glb"));
        }
      }
      log::info(Category::Game, "character \"{}\": loading its model and {} clip(s)", id, entry.clips.size());
    }
    it = entries_.emplace(std::string(id), std::move(entry)).first;
  }
  return it->second.state == Entry::State::Ready ? &it->second.character : nullptr;
}

void CharacterModels::finish(Entry& entry) {
  const auto loading = [&](engine::AssetHandle<engine::Model> handle) {
    return assets_.state(handle) == engine::AssetState::Loading;
  };
  if (loading(entry.body)) return;
  for (const auto& [name, handle] : entry.clips) {
    if (loading(handle)) return;
  }
  const engine::Model* body = assets_.get(entry.body);
  if (body == nullptr) {
    const Error* error = assets_.error(entry.body);
    log::warn(Category::Game, "character \"{}\" keeps its boxes: {}", entry.character.id,
              error != nullptr ? error->message : "its model did not load");
    entry.state = Entry::State::Missing;
    return;
  }
  Character& c = entry.character;
  c.body = body;
  const engine::Bounds& bounds = body->bounds();
  c.height = std::max({bounds.size().y, bounds.size().z, 0.1f});
  c.ground = bounds.min.y;
  for (const auto& [name, handle] : entry.clips) {
    const engine::Model* file = assets_.get(handle);
    if (file == nullptr || file->animations().empty()) {
      log::warn(Category::Game, "character \"{}\": clip \"{}\" has no animation; skipped", c.id, name);
      continue;
    }
    c.clips.emplace_back(name, &file->animations()[0]);  // one animation per clip file
  }
  // The body's own animations too, under their names, after the files.
  for (const engine::AnimationClip& clip : body->animations()) c.clips.emplace_back(clip.name, &clip);
  entry.state = Entry::State::Ready;
  log::info(Category::Game, "character \"{}\" ready: {:.2f} m tall, {} clip(s)", c.id, c.height, c.clips.size());
}

// --- CharacterRig --------------------------------------------------------------

void CharacterRig::attach(const Character& character) {
  if (character_ == &character) return;
  character_ = &character;
  animator_ = engine::Animator(character.body->skeleton());
  hasDownClip_ = false;
  for (const auto& [name, clip] : character.clips) {
    const bool loops = name != "down";
    animator_.addClip(name, *clip, loops, true);
    hasDownClip_ = hasDownClip_ || name == "down";
  }
  motion_ = Motion::Idle;
  for (const std::string_view name : clipNamesFor(Motion::Idle)) {
    if (animator_.play(name, 0.0f)) break;
  }
}

void CharacterRig::update(f32 dt, Motion motion, f32 speed) {
  if (character_ == nullptr) return;
  f32 playback = 1.0f;
  if (motion == Motion::Walk) playback = std::clamp(speed / kWalkClipSpeed, 0.5f, 1.8f);
  if (motion == Motion::Run) playback = std::clamp(speed / kRunClipSpeed, 0.6f, 1.6f);
  if (motion != motion_ || animator_.current() < 0) {
    motion_ = motion;
    for (const std::string_view name : clipNamesFor(motion)) {
      if (animator_.play(name, 0.25f, playback)) break;
    }
  }
  animator_.setSpeed(playback);
  animator_.update(dt);
}

void CharacterRig::extract(render::FrameData& frame, glm::vec3 feet, f32 turn, f32 height) const {
  if (character_ == nullptr) return;
  const f32 scale = height / character_->height;
  glm::mat4 t = glm::translate(glm::mat4(1.0f), feet);
  t = glm::rotate(t, turn, glm::vec3(0.0f, 1.0f, 0.0f));
  if (motion_ == Motion::Down && !hasDownClip_) {
    t = glm::translate(t, glm::vec3(0.0f, 0.25f, 0.0f));
    t = glm::rotate(t, glm::radians(-82.0f), glm::vec3(1.0f, 0.0f, 0.0f));
  }
  t = glm::scale(t, glm::vec3(scale));
  t = glm::translate(t, glm::vec3(0.0f, -character_->ground, 0.0f));
  character_->body->extract(t, frame, &animator_.pose());
}

}  // namespace playground::app
