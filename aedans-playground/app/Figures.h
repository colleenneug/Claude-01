#pragma once
// =============================================================================
//  Figures.h — the bodies in the world, part for part as Erebus Cradle builds
//  them from unit boxes, spheres, cylinders and tapers:
//    - the Cybers (../cpp/src/Hostile.cpp collect): the walker rig with its
//      plates, ribs, visor and swinging limbs, the hovering flyer with its
//      turning ring, and the pylon (a structure) with its pulsing core;
//    - a station's people (../cpp/src/Crew.cpp): the crew at their posts,
//      the crew walking their loops and the ones standing about, each with
//      their own height, build, face, hair and posture;
//    - the other players (../cpp/src/NetView.cpp collectRemotes).
//  Each appends render::MeshInstances; the meshes are the view model's
//  (ViewModel.h), the same four unit shapes.
// =============================================================================

#include "ViewModel.h"

#include "playground/game/erebus/Combat.h"
#include "playground/game/erebus/Content.h"

#include <span>
#include <string>
#include <string_view>
#include <vector>

#include <glm/vec3.hpp>

namespace playground::app {

// One Cyber, posed for this moment (its bob, speed, hit flash, death).
void appendHostile(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes,
                   const game::erebus::Hostile& hostile);

// A station's people (Crew.cpp): the crew with posts there (content/crew),
// the ones walking its loops and the ones standing about. Only "cradle" and
// "kourou" have walkers and idlers; anywhere else, just the posts.
class StationCrew {
 public:
  enum class Posture : u8 { Neutral, ArmsCrossed, HandsBehindBack, HandOnHip };

  struct Person {
    std::string id;  // a crew member's content id; empty for the walkers and idlers
    glm::vec3 pos{0.0f};
    f32 yaw = 0.0f;
    glm::vec3 tint{0.3f, 0.33f, 0.38f};
    glm::vec3 accent{0.6f, 0.7f, 0.85f};
    f32 height = 1.78f;
    f32 build = 1.0f;
    glm::vec3 skin{0.62f, 0.46f, 0.36f};
    glm::vec3 hair{0.16f, 0.12f, 0.10f};
    glm::vec3 trousers{0.22f, 0.23f, 0.26f};
    i32 hairStyle = 0;  // 0 short, 1 cropped, 2 tied back, 3 under a cap
    Posture posture = Posture::Neutral;
    std::vector<glm::vec3> route;  // a walker's loop (empty: stands)
    usize leg = 0;
    f32 speed = 1.6f;
    f32 phase = 0.0f;
  };

  void init(std::string_view station, std::span<const game::erebus::CrewDef* const> crew);
  void update(f32 dt);
  // `skip` (optional, one per person): true for someone drawn another way
  // (as a 3D model, CharacterModels.h).
  void append(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes,
              const std::vector<bool>* skip = nullptr) const;

  [[nodiscard]] const std::vector<Person>& people() const noexcept { return people_; }

 private:
  std::vector<Person> people_;
  f32 time_ = 0.0f;
};

// Another player, as Erebus Cradle draws a remote player.
struct OperativeLook {
  glm::vec3 feet{0.0f};
  f32 yaw = 0.0f;    // radians; they face (cos yaw, 0, sin yaw)
  f32 pitch = 0.0f;  // radians, up positive
  glm::vec3 tint{0.42f};            // their plates: a colour of their own
  glm::vec3 light{0.35f, 0.95f, 1.0f};  // squad cyan, or amber for everyone else
  const game::erebus::WeaponDef* weapon = nullptr;  // in their hands (null: a plain rifle)
  bool downed = false;
  f32 walk = 0.0f;   // stride phase
  f32 fired = 0.0f;  // > 0: their muzzle flash
  // PHASE STEP: a glowing dagger in each hand instead of the gun; `slash`
  // 0..1 sweeps both across the body (-1: held low between slashes).
  bool daggers = false;
  f32 slash = -1.0f;
  glm::vec3 bladeGlow{0.72f, 0.42f, 1.0f};
  // When set, the daggers' boxes are not drawn: where each guard is (its
  // blade along -z) goes here instead, for the dagger model (PropModels.h).
  std::vector<glm::mat4>* daggerGuards = nullptr;
  // > 0: drawn as a glowing after-image in bladeGlow, this bright (0..1),
  // where a teleport left from.
  f32 ghost = 0.0f;
  // > 0: AEGIS BARRIER's see-through armour over the whole body, taking its
  // shape (a lit shell round each part), climbed this far up it (0 the feet
  // .. 1 the head; the climbing edge burns brightest). `aegisGlow` is how
  // bright the rest is (a shield held up idles faint, a hit flares it);
  // `aegisTime` sets its shimmer going.
  f32 aegis = 0.0f;
  f32 aegisGlow = 1.0f;
  f32 aegisTime = 0.0f;
  glm::vec3 aegisTint{0.5f, 0.9f, 1.0f};
  // What they wear over the plates (armourStyle(), the CHARACTER tab): 0 the
  // patrol vest (the figure as the original draws it), 1 the scout rig's
  // pouches, 2 the ranger weave's hood and scarf, 3 heavy plate, 4 the
  // sealed field plate with its air pack.
  u8 armour = 0;
};

// The paints a record can choose for its armour (the CHARACTER tab).
struct Paint {
  std::string_view id, name;
  glm::vec3 colour;
};
[[nodiscard]] std::span<const Paint> paints();
// The colour for a paint id; zero for none (the colour from the name).
[[nodiscard]] glm::vec3 paintColour(std::string_view id) noexcept;

// The look for an armour id ("heavy_plate" -> 3); 0 for anything else.
[[nodiscard]] u8 armourStyle(std::string_view armourId) noexcept;

// A colour of their own for a player, from any number that tells them apart.
[[nodiscard]] glm::vec3 operativeColour(u64 id) noexcept;

void appendOperative(std::vector<render::MeshInstance>& out, const ViewModelMeshes& meshes, const OperativeLook& op);

}  // namespace playground::app
