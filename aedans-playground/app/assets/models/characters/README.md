# Character models

Erebus Cradle's people and Cybers as 3D models (see `app/CharacterModels.h`).
One folder per character; anyone without a folder is drawn with boxes as before.

    <id>/body.glb     the rigged, textured model (required)
    <id>/body_light.glb  its light copy (optional; MODEL DETAIL LIGHT)
    <id>/idle.glb     animations, all optional, one per file:
    <id>/walk.glb       idle, walk, run, down, talk, attack
    <id>/run.glb

Ids: `strider` (every player), crew by their content id (`marcheva`, `ondo`, ...)
or `crew` for anyone without their own, and Cybers by kind (`marauder`,
`thrall`, `warden`, `colossus`, ...: the file names in `cpp/content/enemies`).

Clip files only need the skeleton and the motion. Meshy gives each animation
as a whole model; strip it first so it loads fast and uses no GPU memory:

    python3 tools/strip_gltf_animation.py walking.glb strider/walk.glb --name walk

Preview any model, playing its first animation:

    playground_app --model assets/models/characters/strider/body.glb

Made so far (Blender, animated by `tools/characters`): `strider`, `marauder`,
`thrall`, `warden`, `drone`, `scarab`. See `tools/characters/README.md` for
how a new one is made ready.
