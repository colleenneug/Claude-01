#include "Grounds.h"

#include "playground/core/Log.h"
#include "playground/engine/Assets.h"
#include "playground/engine/Gltf.h"

#include <algorithm>
#include <cstring>
#include <fstream>
#include <iterator>
#include <system_error>

namespace playground::app {

using log::Category;

namespace {

// An image file as RGBA8, halved until it fits `maxSize` (0: as made).
std::optional<render::ImageData> loadImage(const std::filesystem::path& file, u32 maxSize) {
  std::error_code ec;
  if (!std::filesystem::is_regular_file(file, ec)) return std::nullopt;
  auto bytes = engine::readWholeFile(file);
  if (!bytes) return std::nullopt;
  auto decoded = engine::decodeImageFile(*bytes, file);
  if (!decoded) {
    log::warn(Category::Game, "{}", decoded.error().message);
    return std::nullopt;
  }
  render::ImageData image = std::move(*decoded);
  if (maxSize > 0) {
    while (image.width > maxSize || image.height > maxSize) image = engine::halveImage(image);
  }
  return image;
}

// A flat surface over the top of a box, its texture coordinates in units of
// `tile` metres of the world (so neighbouring floors line up), facing up.
render::MeshData topOf(const game::erebus::Part& part, f32 tile) {
  const f32 y = part.max.y + 0.004f;  // just over the box's own top
  const glm::vec3 corners[4] = {{part.min.x, y, part.min.z}, {part.max.x, y, part.min.z}, {part.max.x, y, part.max.z},
                                {part.min.x, y, part.max.z}};
  render::MeshData mesh;
  for (const glm::vec3& c : corners) {
    mesh.vertices.push_back({.position = c, .normal = {0.0f, 1.0f, 0.0f}, .tangent = {1.0f, 0.0f, 0.0f, 1.0f},
                             .uv = {c.x / tile, c.z / tile}});
  }
  mesh.indices = {0, 2, 1, 0, 3, 2};  // counter-clockwise seen from above
  return mesh;
}

// The same under the bottom of a box, facing down: a ceiling, or the
// underside of a deck above you.
render::MeshData bottomOf(const game::erebus::Part& part, f32 tile) {
  const f32 y = part.min.y - 0.004f;
  const glm::vec3 corners[4] = {{part.min.x, y, part.min.z}, {part.max.x, y, part.min.z}, {part.max.x, y, part.max.z},
                                {part.min.x, y, part.max.z}};
  render::MeshData mesh;
  for (const glm::vec3& c : corners) {
    mesh.vertices.push_back({.position = c, .normal = {0.0f, -1.0f, 0.0f}, .tangent = {1.0f, 0.0f, 0.0f, 1.0f},
                             .uv = {c.x / tile, c.z / tile}});
  }
  mesh.indices = {0, 1, 2, 0, 2, 3};  // counter-clockwise seen from below
  return mesh;
}

}  // namespace

Grounds::~Grounds() {
  for (const render::MeshHandle m : meshes_) renderer_.destroyMesh(m);
  for (const render::TextureHandle t : textures_) renderer_.destroyTexture(t);
}

f32 Grounds::tileMetres(std::string_view id) noexcept {
  if (id == "cobbles") return 2.4f;
  if (id == "snow") return 6.0f;
  if (id == "clay" || id == "cave" || id == "deck") return 3.0f;
  return 4.0f;  // city, pad, sand
}

bool Grounds::isFloor(const game::erebus::Part& part) noexcept {
  if (part.terrain) return true;
  if (part.emissive || !part.solid) return false;
  const glm::vec3 size = part.max - part.min;
  return size.y <= 0.6f && size.x >= 2.0f && size.z >= 2.0f;
}

bool Grounds::isCeiling(const game::erebus::Part& part) noexcept {
  if (part.emissive || part.terrain) return false;
  const glm::vec3 size = part.max - part.min;
  return size.y <= 0.7f && size.x >= 2.0f && size.z >= 2.0f && part.min.y >= 2.4f;
}

bool Grounds::lay(std::string_view id, const std::filesystem::path& root, const game::erebus::Site& site,
                  u32 maxTextureSize) {
  if (id.empty()) return false;
  const std::string name(id);
  const auto colour = loadImage(root / (name + "_color.jpg"), maxTextureSize);
  if (!colour) {
    log::warn(Category::Game, "no ground \"{}\" in {}; the floors stay as they are", id, root.generic_string());
    return false;
  }
  render::Material look{.type = render::MaterialType::Textured, .metallicFactor = 1.0f, .roughnessFactor = 1.0f};
  auto texture = [&](const render::ImageData& image, render::TextureUsage usage, const char* what) {
    auto t = renderer_.createTexture(image, usage, std::format("ground {} {}", id, what));
    if (!t) return render::TextureHandle{};
    textures_.push_back(*t);
    return *t;
  };
  look.baseColour = texture(*colour, render::TextureUsage::Colour, "colour");
  if (!look.baseColour.valid()) return false;
  if (auto normal = loadImage(root / (name + "_normal.jpg"), maxTextureSize)) {
    look.normal = texture(*normal, render::TextureUsage::Data, "normal");
  }
  if (auto mr = loadImage(root / (name + "_mr.jpg"), maxTextureSize)) {
    look.metallicRoughness = texture(*mr, render::TextureUsage::Data, "metallic-roughness");
  } else {
    look.metallicFactor = 0.0f;
    look.roughnessFactor = 0.8f;
  }
  if (auto glow = loadImage(root / (name + "_glow.jpg"), maxTextureSize)) {
    look.emissive = texture(*glow, render::TextureUsage::Colour, "glow");
    look.emissiveFactor = glm::vec3(2.0f);  // the cave's crystals, lit
  }

  const f32 tile = tileMetres(id);
  replaced_.assign(site.parts.size(), false);
  for (usize i = 0; i < site.parts.size(); ++i) {
    const game::erebus::Part& part = site.parts[i];
    if (isCeiling(part)) {
      if (auto under = renderer_.createMesh(bottomOf(part, tile), std::format("ground {} ceiling {}", id, i))) {
        meshes_.push_back(*under);
        surfaces_.push_back({.mesh = *under, .material = look, .castsShadow = false});
      }
    }
    if (!isFloor(part)) continue;
    auto mesh = renderer_.createMesh(topOf(part, tile), std::format("ground {} floor {}", id, i));
    if (!mesh) continue;
    meshes_.push_back(*mesh);
    render::MeshInstance surface{.mesh = *mesh, .material = look, .castsShadow = false};
    surfaces_.push_back(surface);
    if (part.terrain) replaced_[i] = true;
  }
  log::info(Category::Game, "ground \"{}\" over {} floor(s)", id, surfaces_.size());
  return !surfaces_.empty();
}

void Grounds::extract(render::FrameData& frame) const {
  frame.meshes.insert(frame.meshes.end(), surfaces_.begin(), surfaces_.end());
}

}  // namespace playground::app
