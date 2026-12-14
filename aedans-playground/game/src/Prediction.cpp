#include "playground/game/Prediction.h"

#include <glm/geometric.hpp>

namespace playground::game {

Prediction::Prediction()
    : BasicPrediction(stepPlayer, [](const PlayerState& a, const PlayerState& b) {
        return glm::length(a.position - b.position);
      }) {}

}  // namespace playground::game
