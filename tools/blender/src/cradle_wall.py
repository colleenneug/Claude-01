# ============================================================================
#  CRADLE WALL  (id: cradle_wall)   station wall block, 4 m wide, 4 m tall
#  Layers of grey-white plate patched over forty years, a warm light strip sunk
#  into the wall, pipes, cable tray, vent, deck number. Flat back. Bone: root
# ============================================================================
ID = "cradle_wall"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def cull(M, n, f):
    """Drop faces from number n on that lie in the plane f metres in front of the back: nobody can see them."""
    y = g3(0, f, 0)[1]
    keep = [i for i in range(len(M.f)) if i < n or max(abs(M.v[k][1] - y) for k in M.f[i]) > .0005 * K]
    for l in (M.f, M.uv, M.m, M.d):
        l[:] = [l[i] for i in keep]


def body(M, S):
    n = len(M.f)
    cube(M, 0, .09, 2.0, 4.0, .06, 4.0, "dark", .008)                            # dark hollow behind the plates
    for x, w, m in ((-1.505, .99, "enamel"), (-.50, 1.0, "blue"), (.505, .99, "enamel"), (1.505, .99, "red_")):      # flat back: four boards from different wrecks, bolted, with a seam between them
        cube(M, x, .032, 2.0, w, .056, 3.99, m, .006)
        for z in (.10, 1.30, 2.70, 3.90):
            bolts_on(M, [(x + q, .0050, z) for q in (-.40, 0, .40)], (0, 1, 0), .013, .005)
    cull(M, n, .060)
    for s in (1, -1):                                                         # half ribs at both ends: two blocks make a whole one
        prism(M, [(0, 0), (.30, 0), (.30, .055), (.22, .125), (0, .125)] if s < 0 else [(0, 0), (0, -.125), (.22, -.125), (.30, -.055), (.30, 0)], MUZZLE, X_, 4.0, (s * 2.0, .10, 0), "enamel", .010, 2)
        for z in (.42, 1.30, 2.18, 3.06, 3.72):
            cube(M, s * 1.925, .405, z, .15, .020, .20, "steel", .005)
            bolts_on(M, [(s * 1.925, .415, z + q) for q in (-.065, .065)], MUZZLE, .018, .014)
    # kick plate, skirting tube
    pan(M, S, 0, .16, .235, 3.72, .45, "blue", skin(.8, words=[("04-C", .84, -.1, .10, 0, "decal")], extra=lambda d: (hazard(d, np.maximum(np.abs(d.y - .165 * K) - .032 * K, np.abs(d.x) - 1.80 * K), .13), d.scuffs(7, (.10 * K, .4 * K)))), .13, bev=.018, step=.6, cut=(0, 0, .05, .05))
    run(M, [(-2.0, .355, .50), (2.0, .355, .50)], .022, "steel", 10)
    # main field: big plates of different ages, each its own thickness
    A = lambda *w, **k: skin(.62, words=w, **{**dict(wear=1.2), **k})
    pan(M, S, -1.13, .16, 1.42, 1.44, 1.68, "enamel", A(("DECK", -.02, .74, .15, 0, "decal"), ("04", .0, .28, .52, 0, "decal"), extra=lambda d: patch(d, .36, -.48, .46, .34, 4, .15)), .095, bev=.014, step=.55, cut=(.10, .10, .0, .10))
    pan(M, S, .26, .16, 1.63, 1.24, 1.26, "enamel", A(extra=lambda d: (patch(d, -.22, .20, .52, .40, -3, .95, bare=True), patch(d, .30, -.36, .30, .24, 7, .05))), .070, bev=.012, step=.6, cut=(0, .12, 0, 0))
    pan(M, S, .26, .16, .785, 1.24, .35, "enamel", A(rivets=1), .110, bev=.012, step=.6, cut=(.06, 0, 0, .06))
    pan(M, S, 1.375, .16, 1.42, .90, 1.68, "blue", A(hatch=0, vent=0, notes=0, extra=lambda d: d.vents(0, -.52 * K, .52 * K, .34 * K, 7)), .060, bev=.012, step=.6)
    # light strip: a trough with a glowing bar in it
    cube(M, 0, .20, 2.445, 3.72, .16, .035, "steel", .006)
    cube(M, 0, .20, 2.705, 3.72, .16, .035, "steel", .006)
    cube(M, 0, .165, 2.575, 3.70, .02, .23, "dark", .003)
    for i in range(3):
        x = -1.24 + 1.24 * i
        cube(M, x, .20, 2.575, 1.10, .055, .105, "strip", .020, 2)
        for s in (-1, 1):
            cube(M, x + s * .575, .205, 2.575, .06, .085, .15, "steel", .010)
    for i in range(16):
        cube(M, -1.80 + i * .24, .262, 2.575, .012, .018, .225, "steel", .003)
    # upper field
    pan(M, S, -.62, .16, 3.20, 2.44, .86, "enamel", A(("CRADLE STATION", -.32, -.66, .085, 0, "decal"), extra=lambda d: patch(d, .70, .10, .60, .46, 2, .35)), .060, bev=.012, step=.7, cut=(0, 0, .12, .0))
    pan(M, S, 1.25, .16, 3.20, 1.14, .86, "blue", A(), .080, bev=.012, step=.7, cut=(0, 0, 0, .12))
    pan(M, S, 0, .16, 3.83, 3.72, .30, "enamel", skin(.9, rivets=1), .13, bev=.014, step=.8)


def pipes(M, S):
    # cable tray and pipes under the ceiling
    for x in (-1.5, -.5, .5, 1.5):
        beam(M, (x, .20, 3.52), (x, .62, 3.52), .045, .045, "steel", "C", .006)
        beam(M, (x, .24, 3.28), (x, .56, 3.50), .028, .028, "steel", "box")
    tray(M, (-2.0, .50, 3.565), (2.0, .50, 3.565), .20, 5, 3)
    for z, f, r, m in ((3.38, .335, .048, "yellow_"), (3.25, .325, .034, "steel")):
        run(M, [(-2.0, f, z), (2.0, f, z)] if m == "yellow_" else [(-2.0, f, z), (.95, f, z), (.95, f, 2.92), (1.62, f, 2.92), (1.62, f, .62), (2.0, f, .62)], r, m, 12, .09)
        for x in (-1.12, .36):
            flange(M, (x, f, z), X_, r, "steel", .038, 6, seg=14)
    for x in (-1.75, -.18, 1.3):
        run(M, [(x, .20, 3.38 + .056), (x, .355, 3.38 + .056), (x, .392, 3.38), (x, .355, 3.38 - .056), (x, .20, 3.38 - .056)], .007, "steel", 6, .03)
    for z in (2.25, 1.55, .95):
        cube(M, 1.62, .262, z, .13, .09, .035, "steel", .006)
        bolts_on(M, [(1.575, .307, z), (1.665, .307, z)], MUZZLE, .009, .008)
    # valve on the riser
    turnpart(M, [(.034, -.10), (.055, -.075), (.060, 0), (.055, .075), (.034, .10)], (1.62, .325, 1.95), Z_, "red_", 14)
    run(M, [(1.62, .33, 1.95), (1.62, .44, 1.95)], .010, "steel", 8)
    run(M, [(1.62 + .062 * math.cos(a), .44, 1.95 + .062 * math.sin(a)) for a in np.linspace(0, 6.2832, 19)], .008, "red_", 7, ends=(False, False))
    run(M, [(1.56, .44, 1.95), (1.68, .44, 1.95)], .005, "red_", 6)
    run(M, [(1.62, .44, 1.89), (1.62, .44, 2.01)], .005, "red_", 6)
    # air vent, junction box with conduits, handles
    grille(M, .26, .232, 1.18, .84, .30, 6, "steel")
    cube(M, .62, .275, 1.98, .28, .10, .36, "enamel", .014, 2)
    pan(M, S, .62, .322, 1.98, .235, .315, "blue", lambda d: (warn(d, 0, .06, .062), d.text("240 V", 0, -.075 * K, .034 * K), d.bolts(.020 * K, .008 * K)), .010, bev=.003)
    drum(M, (.70, .330, 2.09), MUZZLE, .012, .010, "green", 10, .002)
    for x in (.55, .62, .69):
        run(M, [(x, .27, 2.15), (x, .27, 2.42)], .011, "hose", 7)
    run(M, [(.62, .27, 1.80), (.62, .262, 1.66), (.98, .262, 1.62), (1.20, .262, 1.62)], .014, "hose", 8, .07)
    for x, z in ((-1.72, 1.42), (-.54, 1.42)):                                # grab handles for low gravity
        run(M, [(x, .25, z - .15), (x, .325, z - .15), (x, .325, z + .15), (x, .25, z + .15)], .012, "yellow_", 8, .03)
        for q in (-.15, .15):
            drum(M, (x, .252, z + q), MUZZLE, .024, .010, "steel", 10, .002)
    # small lamp, taped notice, bundled spare cable
    turnpart(M, [(.040, 0), (.040, .020), (.030, .024), (.030, .040), (.018, .052), (0, .054)], (-1.72, .252, 2.02), MUZZLE, "strip", 14)
    pan(M, S, -.62, .258, 1.99, .20, .27, "paper", note, .002, bev=.0008, tilt=2, step=.1)
    for i in range(4):
        R = .115 - .006 * i
        run(M, [(1.24 + R * .8 * math.cos(a), .245 + .016 * i, 1.70 + R * 1.2 * math.sin(a)) for a in np.linspace(0, 6.2832, 21)], .009, "hose", 6, ends=(False, False))
    run(M, [(1.24, .22, 1.835), (1.24, .33, 1.845), (1.24, .33, 1.80)], .008, "steel", 6, .02)


def note(d):
    sign(d, [("SHIFT C", 0, .095, .026)], "decal")
    for i in range(7):
        d.paint("decal", d.box((-.01 - .008 * (i % 3)) * K, (.055 - .022 * i) * K, (.13 - .02 * (i % 3)) * K, .005 * K), .7)
    for x in (-.085, .085):
        d.paint("accent", d.box(x * K, .118 * K, .040 * K, .016 * K, 30 if x > 0 else -30))


def build_cradle_wall():
    return build_place("Cradle Wall", 2.05, {"wall_body": body, "wall_pipes": pipes}, res=1150, use=("paper",), paints=CRADLE_PAINT, lamps_={"strip": (1.0, .60, .22)}, **CRADLE)


if __name__ == "__main__":
    finish(build_cradle_wall(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
