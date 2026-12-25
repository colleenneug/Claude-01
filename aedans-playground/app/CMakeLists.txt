add_executable(playground_app main.cpp ErebusGame.cpp MissionScene.cpp MissionSceneBreach.cpp MissionSceneAegis.cpp MissionSceneGun.cpp ModelScene.cpp NetScene.cpp Server.cpp SpriteScene.cpp SurfaceScene.cpp)
target_link_libraries(playground_app PRIVATE playground::engine playground::game playground::physics playground::audio)
playground_configure_target(playground_app)

# Game files: text and glTF models (app/assets/models, made by
# tools/make_demo_assets.py). Copied next to the executable after each build,
# so the game finds them from any working directory and they ship with it.
add_custom_command(TARGET playground_app POST_BUILD
  COMMAND ${CMAKE_COMMAND} -E copy_directory ${CMAKE_CURRENT_SOURCE_DIR}/assets $<TARGET_FILE_DIR:playground_app>/assets
  COMMENT "Copying game assets next to playground_app")

# Erebus Cradle's content files (missions and weapons, ../cpp/content), read
# as they are by --scene mission: copied to assets/erebus next to the executable.
get_filename_component(EREBUS_CONTENT_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../../cpp/content" ABSOLUTE)
add_custom_command(TARGET playground_app POST_BUILD
  COMMAND ${CMAKE_COMMAND} -E copy_directory ${EREBUS_CONTENT_DIR} $<TARGET_FILE_DIR:playground_app>/assets/erebus
  COMMENT "Copying Erebus Cradle's content next to playground_app")

# Erebus Cradle outside its missions: open space, the planets' open worlds,
# the station crew and counters, the online screens. Their own list, so they
# merge cleanly alongside the mission work.
target_sources(playground_app PRIVATE SpaceScene.cpp ErebusPosts.cpp ErebusAudio.cpp ViewModel.cpp ErebusOnline.cpp
                                    Figures.cpp ErebusMenus.cpp CharacterModels.cpp GunModels.cpp PropModels.cpp Skies.cpp Grounds.cpp)
