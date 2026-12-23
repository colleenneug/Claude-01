# game: the networked game itself. The protocol both sides speak, the rules
# both sides run (so the client can predict), and the authoritative server
# and the predicting, interpolating client. No window and no GPU: the
# dedicated server, the headless client and the tests all use it as is.
add_library(playground_game STATIC
  src/GameClient.cpp
  src/GameServer.cpp
  src/Interpolation.cpp
  src/Prediction.cpp
  src/Protocol.cpp
  src/Simulation.cpp
  src/erebus/Bot.cpp
  src/erebus/Combat.cpp
  src/erebus/Coop.cpp
  src/erebus/CoopProtocol.cpp
  src/erebus/Campaign.cpp
  src/erebus/Content.cpp
  src/erebus/Cutscenes.cpp
  src/erebus/MissionWorld.cpp src/erebus/Profile.cpp
  src/erebus/PlayerMotor.cpp
  src/erebus/Site.cpp
  src/erebus/SiteRender.cpp)
add_library(playground::game ALIAS playground_game)

target_include_directories(playground_game PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
target_link_libraries(playground_game PUBLIC playground::engine playground::net)

playground_configure_target(playground_game)

# The rest of Erebus Cradle outside its missions: open space, the open-world
# planets, the station crew and counters, and the online layer (gamer tags,
# copies of places, squads, friends, PvP, the Tuning). Kept in their own
# list so they merge cleanly alongside the mission work above.
target_sources(playground_game PRIVATE
  src/erebus/SpaceFlight.cpp
  src/erebus/Stations.cpp
  src/erebus/OpenWorld.cpp
  src/erebus/Posts.cpp
  src/erebus/Sounds.cpp
  src/erebus/WeaponLooks.cpp
  src/erebus/GunMotion.cpp
  src/erebus/Account.cpp
  src/erebus/Settings.cpp)
