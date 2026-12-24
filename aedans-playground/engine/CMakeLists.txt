# engine: the Application (window + main loop + renderer slot). Depends on
# render for the Renderer interface (and, through it, on platform).
add_library(playground_engine STATIC
  src/Actions.cpp
  src/Application.cpp
  src/Assets.cpp
  src/Audio.cpp
  src/Camera.cpp
  src/Cutscene.cpp
  src/CameraController.cpp
  src/DebugUi.cpp
  src/Editor.cpp
  src/EnvironmentAsset.cpp
  src/Physics.cpp
  src/SceneSerializer.cpp
  src/Animation.cpp
  src/Gltf.cpp
  src/GltfImplementation.cpp
  src/Particles.cpp
  src/Systems.cpp)
add_library(playground::engine ALIAS playground_engine)

target_include_directories(playground_engine PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
target_link_libraries(playground_engine
  PUBLIC  playground::render playground::ecs playground::physics playground::audio
  PRIVATE playground_gltf            # tinygltf + stb_image: only Gltf.cpp sees them
          nlohmann_json::nlohmann_json   # scene and cutscene files (SceneSerializer.cpp, Cutscene.cpp)
          playground_imgui)              # the developer UI (DebugUi.cpp, Editor.cpp)

# Logged at start-up. $<CONFIG> is right for single- and multi-config generators.
target_compile_definitions(playground_engine PRIVATE PLAYGROUND_BUILD_CONFIG="$<CONFIG>")

playground_configure_target(playground_engine)

# Third-party code: built without our warning flags.
if(MSVC)
  set_source_files_properties(src/GltfImplementation.cpp PROPERTIES COMPILE_OPTIONS "/w")
else()
  set_source_files_properties(src/GltfImplementation.cpp PROPERTIES COMPILE_OPTIONS "-w")
endif()
