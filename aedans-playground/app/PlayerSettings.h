#pragma once
// =============================================================================
//  PlayerSettings.h — the player's settings (game/erebus/Settings.h) for the
//  whole app, as Quality.h holds the graphics tier: ErebusGame loads them
//  from settings.cfg and saves them when the SETTINGS tab changes one; the
//  scenes read them (the keys, the mouse) and ask again when told to
//  (MissionScene::applySettings, SpaceScene::applySettings).
// =============================================================================

#include "playground/game/erebus/Settings.h"

namespace playground::app {

[[nodiscard]] inline game::erebus::Settings& playerSettings() noexcept {
  static game::erebus::Settings s;
  return s;
}

}  // namespace playground::app
