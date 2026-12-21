# Test assets

- `RiggedSimple.glb`: "Rigged Simple" from the Khronos glTF Sample Assets
  (https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/RiggedSimple),
  licensed CC-BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
  A cylinder skinned to two bones, with one animation; used by
  `animation_tests.cpp`.
- `RiggedSimple_clip.glb`: its animation alone, made by
  `tools/strip_gltf_animation.py RiggedSimple.glb RiggedSimple_clip.glb --name bend`
  (same licence): a clip file with no mesh, as the game's character clips are.
