# 3D model roadmap

Every model is built by its own Blender script in this folder (Blender 4.2 or newer, Scripting tab).

## Files
- Full model (HIGH graphics): `assets/models/characters/<id>/body.glb`, props in `assets/models/props/<id>/`
- Light model (LOW graphics, about 15,000 triangles, same skeleton and textures): `body_low.glb` in the same folder
- `src/` holds the shared parts; `build.py` puts them together into the scripts that are run in Blender
- `make_light.py full.glb light.glb [triangles]` makes the light version of a finished model

## Built
- Striders: Standard, Bulwark, Oracle, Wraith; each also with helmet or mask off
- Cyber enemies: Marauder, Thrall, Warden, Husk Drone, Scarab
- Bosses (4K textures): Cyber Colossus, Executor-1, The Conductor
- Props: Training Drone, Relay Mast, Resonance Tap
- Armour sets: Patrol Vest, Scout Rig, Ranger Weave, Field Plate, Heavy Plate
- Crew: Teal, Ondo, Marcheva, Kaur, Odil, Voss, Bright, Hale, Mercer, Shaw, The Rook, and a ship's crew member
- People kit: 8 faces, 15 hairstyles, 3 rugged outfits. Every face shares one head shape, so any hairstyle fits any face

## Final pass (running)
All models are baked again with a better bake step (parts no longer smudge their neighbours in the texture, no black slits), checked in poses, and given a light version.
Finished: Shaw, Mercer, Crew, Oracle mask off, Wraith mask off.

## Credit
The human bodies and heads start from the MakeHuman / MPFB base mesh and targets, which are CC0 (free for any use). Everything worn on them, the skin, the hair and the skeleton is made by the scripts here.
