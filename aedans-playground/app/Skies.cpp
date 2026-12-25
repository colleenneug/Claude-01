#include "Skies.h"

#include "playground/core/Log.h"
#include "playground/engine/Assets.h"
#include "playground/engine/EnvironmentAsset.h"

#include <system_error>

namespace playground::app {

using log::Category;

namespace {

// Half the size each way: each pixel the average of a 2x2 block.
render::HdrImage halve(const render::HdrImage& in) {
  render::HdrImage out;
  out.width = std::max(1u, in.width / 2);
  out.height = std::max(1u, in.height / 2);
  out.rgba.assign(static_cast<usize>(out.width) * out.height * 4, 0.0f);
  for (u32 y = 0; y < out.height; ++y) {
    for (u32 x = 0; x < out.width; ++x) {
      for (u32 c = 0; c < 4; ++c) {
        f32 sum = 0.0f;
        for (u32 dy = 0; dy < 2; ++dy) {
          for (u32 dx = 0; dx < 2; ++dx) {
            const u32 sx = std::min(in.width - 1, x * 2 + dx), sy = std::min(in.height - 1, y * 2 + dy);
            sum += in.rgba[(static_cast<usize>(sy) * in.width + sx) * 4 + c];
          }
        }
        out.rgba[(static_cast<usize>(y) * out.width + x) * 4 + c] = sum * 0.25f;
      }
    }
  }
  return out;
}

}  // namespace

bool setSkyPanorama(render::Renderer& renderer, const std::filesystem::path& skiesRoot, std::string_view id, bool low,
                    f32 gain) {
  if (id.empty()) return false;
  const std::filesystem::path file = skiesRoot / (std::string(id) + ".jpg");
  std::error_code ec;
  if (!std::filesystem::is_regular_file(file, ec)) {
    log::warn(Category::Game, "no sky \"{}\" in {}; the procedural sky stays", id, skiesRoot.generic_string());
    return false;
  }
  auto bytes = engine::readWholeFile(file);
  if (!bytes) return false;
  auto image = engine::decodeHdr(*bytes, file);
  if (!image) {
    log::warn(Category::Game, "sky \"{}\" could not be read: {}", id, image.error().message);
    return false;
  }
  render::HdrImage sky = std::move(*image);
  if (low) {
    while (sky.width > 2048) sky = halve(sky);
  }
  if (gain != 1.0f) {
    for (usize i = 0; i < sky.rgba.size(); ++i) {
      if (i % 4 != 3) sky.rgba[i] *= gain;
    }
  }
  if (Status s = renderer.setEnvironment(sky, {}); !s) {
    log::warn(Category::Game, "sky \"{}\" could not be installed: {}", id, s.error().message);
    return false;
  }
  log::info(Category::Game, "sky \"{}\" ({} x {})", id, sky.width, sky.height);
  return true;
}

}  // namespace playground::app
