# Gun models

The guns in your hands and the arms that hold them (see `app/GunModels.h`).
One folder per kind of gun, named for its shape. A weapon uses its maker's
version of its shape (its `maker =` line), else the shape's own. A shape
without a folder is drawn with boxes as before.

    <shape>/body.glb        the gun: muzzle to +z, top to +y, metres
    <shape>/body_light.glb  its light copy (MODEL DETAIL LIGHT)
    <shape>/<maker>.glb     a maker's version, and <maker>_light.glb: brandt
                            (BRANDT), choir (CHOIR), cradle (CRADLE WORKS),
                            halcyon (HALCYON), kourou (KOUROU ARMS), salvage
                            (CYBER SALVAGE), vesper (VESPER)
    arms/body.glb           the first-person arms (and arms/body_light.glb)

Shapes: `pistol`, `smg`, `carbine`, `rifle`, `marksman`, `sniper`, `shotgun`,
`lmg`, `launcher`, `grenade`, `induction`.

Each gun has a bone for each part that moves on its own (`mag`, `bolt`,
`slide`, `pump`, `trigger`, `hammer`, `cover`, `cylinder`, `rocket_1`, ...)
and empty bones marking places: `trigger` (the right hand's grip is found
from it), `muzzle`, `hand_front` (the left hand), `eject`, `sight`. Nothing is
animated by clips: the view model sets these bones every frame from the
shot's cycle and the reload (game/erebus/GunMotion.h), and puts the arms'
hands where it wants each hand.

Made from the Blender session's HIGH models: the textures cut to 2048 for
`body.glb` (a gun this close never shows more), and to 1024 with about 12,000
triangles for the light copy:

    python3 tools/characters/shrink_textures.py Assault_Rifle.glb rifle/body.glb 2048
    gltfpack -i rifle/body.glb -o rifle/body_light.glb -si 0.3 -noq -kn -km
    python3 tools/characters/shrink_textures.py rifle/body_light.glb rifle/body_light.glb 1024
