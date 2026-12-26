# Character tools

How the 3D characters in `app/assets/models/characters/` were made ready.
They need Python 3 with numpy (`python3 -m venv venv && venv/bin/pip install numpy`),
ImageMagick (`convert`) and gltfpack (`npm install gltfpack@0.21.0`).

1. **Out of the viewer page.** The Blender session hands each model over as an
   HTML viewer with the model inside:

       python3 extract_from_viewer.py Marauder.html ../../app/assets/models/characters/marauder/body.glb

2. **The light copy** (MODEL DETAIL LIGHT): about 15,000 triangles, the same
   skeleton, textures at 1024:

       gltfpack -i body.glb -o body_light.glb -si 0.13 -noq -kn -km
       python3 shrink_textures.py body_light.glb body_light.glb 1024

   (`-si` is 15000 / the body's triangles; `-noq` keeps it readable by the
   engine's loader; `-kn` keeps the bone names the clips find them by.)

3. **The animations**: idle, walk, run, attack and down, written straight into
   clip files (each the body's node tree and the motion, no mesh):

       venv/bin/python anim.py marauder body.glb ../../app/assets/models/characters/marauder

   The first argument is the rig: `strider`, `marauder`, `thrall`, `warden`,
   `person` (crew and the unmasked Striders: it adds a `talk` clip), or a
   boss, `conductor`, `executor` or `colossus` (one humanoid rig, each
   standing and moving its own way), `drone` or `scarab`, or a machine whose
   parts turn: `target` (the training drone), `tap` (the resonance tap),
   `mast` (the relay mast). Bones turn about the character's own axes from the rest pose
   (`rig.py`), so a new Blender humanoid with the same Rigify bone names
   works as it is.

4. **To look at one in the engine**, bake a clip into the body and open it:

       python3 bake.py body.glb walk.glb /tmp/marauder_walk.glb
       playground_app --model /tmp/marauder_walk.glb
