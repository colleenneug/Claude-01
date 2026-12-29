#pragma once
// =============================================================================
//  Grounds.h — the Blender session's ground textures (assets/grounds:
//  <id>_color.jpg, <id>_normal.jpg, <id>_mr.jpg and, glowing ones,
//  <id>_glow.jpg) laid over a site's floors, repeating every few metres,
//  wherever a mission names one (`ground =` in its file; the Cradle has
//  its deck plates, the Kourou hideout its pad), and under its ceilings.
//
//  The floors stay as they are underneath (they are what you stand on); a
//  flat surface with texture coordinates in metres goes over the top of
//  each, so the picture repeats at its real size however big the floor is.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/game/erebus/Site.h"
#include "playground/render/FrameData.h"
#include "playground/render/Renderer.h"

#include <filesystem>
#include <string_view>
#include <vector>

namespace playground::app {

class Grounds {
 public:
  explicit Grounds(render::Renderer& renderer) : renderer_(renderer) {}
  ~Grounds();
  Grounds(const Grounds&) = delete;
  Grounds& operator=(const Grounds&) = delete;

  // Loads ground `id` from `root` and lays it over every floor of `site`.
  // `maxTextureSize` (0: as made) halves big textures first. False (and
  // nothing laid) if there is no such ground or it cannot be read.
  bool lay(std::string_view id, const std::filesystem::path& root, const game::erebus::Site& site, u32 maxTextureSize);

  // The surfaces, once laid: add them to the frame.
  void extract(render::FrameData& frame) const;
  // Whether site part `i` is a floor this ground covers (an arena's
  // terrain is replaced outright: it is not drawn as well).
  [[nodiscard]] bool replaces(usize part) const noexcept {
    return part < replaced_.size() && replaced_[part];
  }

  // How many metres one copy of the picture covers (the textures were made
  // at these sizes).
  [[nodiscard]] static f32 tileMetres(std::string_view id) noexcept;
  // Whether a site part is a floor: low, wide, solid, not a lamp.
  [[nodiscard]] static bool isFloor(const game::erebus::Part& part) noexcept;
  // Whether a site part is a ceiling (or a deck above you): thin, wide, high
  // up. Its underside gets the ground too.
  [[nodiscard]] static bool isCeiling(const game::erebus::Part& part) noexcept;

 private:
  render::Renderer& renderer_;
  std::vector<render::TextureHandle> textures_;
  std::vector<render::MeshHandle> meshes_;
  std::vector<render::MeshInstance> surfaces_;
  std::vector<bool> replaced_;
};

}  // namespace playground::app
