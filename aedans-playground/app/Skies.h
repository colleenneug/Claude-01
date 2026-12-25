#pragma once
// =============================================================================
//  Skies.h — the Blender session's 360-degree skies (assets/skies/<id>.jpg,
//  equirectangular) as a scene's sky and the light it casts, in place of
//  the two-colour procedural sky wherever a mission names one (`sky =` in
//  its file; space has the Cradle's).
// =============================================================================

#include "playground/core/Types.h"
#include "playground/render/Renderer.h"

#include <filesystem>
#include <string_view>

namespace playground::app {

// Installs skies/<id>.jpg as the environment (Renderer::setEnvironment).
// `low`: halved first (LOW graphics: a quarter of the memory and the bake).
// `gain` scales its light. False (and nothing changed) if there is no such
// sky or it cannot be read: keep the procedural one.
bool setSkyPanorama(render::Renderer& renderer, const std::filesystem::path& skiesRoot, std::string_view id, bool low,
                    f32 gain = 1.0f);

}  // namespace playground::app
