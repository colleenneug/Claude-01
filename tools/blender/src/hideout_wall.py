# needs: home
# ============================================================================
#  HIDEOUT WALL  (id: hideout_wall)   bunker wall block, 4 m wide, 5 m tall
#  Pale square tiles, one spot where they came off the concrete, steel skirting
#  rail, conduits along the top, fire alarm and a warning sign. Flat back, both
#  ends line up with the next block. Bone: root
# ============================================================================
ID = "hideout_wall"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
H, TH, TILE = 5.0, .16, .20
HX0, HX1, HZ0, HZ1 = -1.40, -.40, 1.40, 2.60                                    # where real tiles stand in for the painted ones


def tiles_(M, S):
    def art(z0, words=()):
        def f(d):
            tilework(d, TILE, TILE, .007, .085, .004)
            z = lambda v: (v - z0) * K
            d.paint("accent", np.maximum(np.abs(d.y - z(1.30)) - .10 * K, 0), 1.0, .001)            # one row of coloured tiles
            for t, x, y, h, *k in words:
                d.text(t, x * K, z(y), h * K, 0, k[0] if k else "decal", .17)
            weep(d, "stain", [(d.rng.uniform(-1.9, 1.9), H - z0 if words else d.rng.uniform(1.6, 2.35) - z0) for _ in range(9 if words else 6)], (.8, 2.6) if words else (.6, 1.3), (.03, .13) if words else (.02, .06), .85)
            weep(d, "run", [(-1.0, z(3.86) / K), (-1.24, z(3.86) / K), (1.28, z(4.30) / K)], (.6, 1.3), (.012, .035), .8)
            d.stain(-.9 * K, z(1.2), .4 * K, .7), d.stain(1.4 * K, z(.3), .5 * K, .8), d.stain(-1.7 * K, z(.3), .5 * K, .8), d.stain(.2 * K, z(4.9), .5 * K, .8)
            for _ in range(16):
                d.sink(blotch(d, d.rng.uniform(-1.9, 1.9) * K, d.rng.uniform(-.5, .5) * d.t, d.rng.uniform(.008, .025) * K), .0025, .001)
            if words:                                                         # arrow after the lettering
                y = z(3.02)
                d.paint("decal", d.box(.86 * K, y, .46 * K, .060 * K))
                d.paint("decal", np.maximum(np.abs(d.y - y) - (1.36 * K - d.x) * .55, 1.08 * K - d.x))
        return f
    hole = lambda x, z: HX0 < x < HX1 and HZ0 < z < HZ1
    raw_ = lambda d: (shutter(d, [("y", 0), ("x", -.70), ("x", .70)], (1.20, .75), 4, 4), weep(d, "stain", [(d.rng.uniform(-1.9, 1.9), d.t / K / 2) for _ in range(7)], (.4, 1.7), (.02, .09), .6), d.scuffs(8, (.10 * K, .5 * K)))      # the raw side, never meant to be seen
    wallcut(M, -2, 2, 0, 2.6, 0, TH, "tile", art(1.3), [HX0, HX1, .8], [HZ0, HZ1, .7], lambda x, z: not hole(x, z), "concrete", seed=4, rear=raw_)
    wallcut(M, -2, 2, 2.6, H, 0, TH, "tile", art(3.8, (("HALL B", -.35, 3.02, .30),)), [0], [3.8], None, "concrete", seed=9, rear=raw_)
    # the bad spot: concrete behind, tiles hanging on, cracked, tilted or gone
    pan(M, S, (HX0 + HX1) / 2, -.055, (HZ0 + HZ1) / 2, HX1 - HX0, HZ1 - HZ0, "concrete", lambda d: (shutter(d, (), None, 6, 7), [d.groove(np.abs(((d.y + .013 * K * np.sin(d.x * 9)) / (.012 * K)) % 1 - .5) * .012 * K, .003 * K, .0012, .25)], d.stain(.1 * K, .1 * K, .4 * K, .9), weep(d, "run", [(.15, .30)], (.3, .6), (.01, .03), .8)), .02, bev=.002, step=.12, off=-.02, rear=("concrete", lambda d: shutter(d, (), None, 1, 2)))
    g = np.random.default_rng(12)
    gone = {(1, 2), (2, 2), (1, 3), (2, 3), (3, 3), (2, 4), (1, 1), (3, 2)}
    half = {(0, 2): 1, (3, 4): 3, (2, 1): 0, (0, 3): 2, (3, 1): 1, (1, 4): 2}
    for i in range(5):
        for j in range(6):
            x, z = HX0 + (i + .5) * TILE, HZ0 + (j + .5) * TILE
            if (i, j) in gone:
                continue
            near = any((i + a, j + b) in gone for a in (-1, 0, 1) for b in (-1, 0, 1))
            tl, sp, out = (g.normal(0, 1.8), g.normal(0, 1.5), g.uniform(0, .007)) if near else (g.normal(0, .3), 0, 0)
            m = "tile_b" if g.uniform() < .3 else "tile_a"
            if (i, j) in half:                                                # broken off along a jagged line
                k, h = half[(i, j)], TILE / 2 - .0035
                cut = [(-h + (2 * h) * u, g.uniform(-.035, .035)) for u in np.linspace(0, 1, 7)]
                P = [(-h, -h), (h, -h)] + [(a, b) for a, b in cut[::-1]]
                P = [(a * math.cos(k * 1.5708) - b * math.sin(k * 1.5708), a * math.sin(k * 1.5708) + b * math.cos(k * 1.5708)) for a, b in P]
                prism(M, P, X_, Z_, .014, (x, .0005, z), m, .0018, 1)
            else:
                cube(M, x, -.0075 + out, z, TILE - .007, .015, TILE - .007, m, .0022, 2, 0, tl, sp)
    for x, dz in ((-1.02, 0), (-.72, .08)):                                   # reinforcing steel shows where the concrete spalled
        run(M, [(x, -.052, 1.62), (x + .01, -.046, 1.95 + dz), (x - .004, -.050, 2.32)], .0075, "rusty", 8)
    for i in range(20):                                                       # what fell off lies on the skirting and the floor
        x, f, w = g.uniform(-1.55, -.25), g.uniform(.07, .52), g.uniform(.05, .13)
        P = [(a, b) for a, b in shape2d(g, int(g.integers(4, 7)), w, w * g.uniform(.6, 1.0), .22)]
        q = place((x, f, .009), g.uniform(0, 360), g.normal(0, 7), g.normal(0, 7))
        prism(M, P, q.X, q.F, .012, q(0, 0, .010), "tile_b" if i % 3 else "tile_a", .0015, 1)
    scatter(M, 26, lambda g_: (g_.uniform(-1.6, -.2), g_.uniform(.06, .50), .006), (.012, .035), ("concrete",), 4)


def steel_(M, S):
    # skirting rail: a folded plate and a round bumper on brackets
    for x0, x1 in ((-2, 0), (0, 2)):
        pan(M, S, (x0 + x1) / 2, .012, .115, x1 - x0 - .004, .21, "steel", lambda d: (d.scuffs(20, (.05 * K, .3 * K)), d.scrapes(20, (.04 * K, .3 * K), (.001 * K, .003 * K)), d.dents(5, (.02 * K, .05 * K), .003 * K)), .010, bev=.002, step=.5)
        bolts_on(M, [(x, .022, z) for x in np.linspace(x0 + .10, x1 - .10, 4) for z in (.040, .190)], MUZZLE, .011, .008)
    run(M, [(-2, .105, .32), (2, .105, .32)], .024, "yellow_", 14)
    for x in (-1.5, -.5, .5, 1.5):
        run(M, [(x, .0, .32), (x, .100, .32)], .013, "steel", 10)
        turnpart(M, [(.042, 0), (.042, .006), (.020, .012)], (x, 0, .32), MUZZLE, "steel", 18)
    # tray and conduits along the top
    for x in (-1.5, -.1, 1.3):
        for z, L in ((4.22, .34),):
            beam(M, (x, 0, z), (x, L, z), .040, .040, "steel", "C", .005)
        cube(M, x, .008, 4.60, .035, .016, .62, "steel", .003)
        for z in (4.42, 4.56, 4.70, 4.83):
            run(M, [(x - .030, .010, z), (x - .030, .030, z)], .004, "steel", 6), run(M, [(x + .030, .010, z), (x + .030, .030, z)], .004, "steel", 6)
    tray(M, (-2.0, .22, 4.262), (2.0, .22, 4.262), .20, 6, 3)
    for z, r, m in ((4.42, .020, "steel"), (4.56, .032, "red_"), (4.70, .020, "steel"), (4.83, .026, "steel")):
        f = .018 + r
        if z == 4.42:
            run(M, [(-2, f, z), (.72, f, z)], r, m, 12)
            run(M, [(.98, f, z), (2, f, z)], r, m, 12)
        else:
            run(M, [(-2, f, z), (2, f, z)], r, m, 12)
        for x in (-1.5, -.1, 1.3):
            run(M, [(x + a, .014 + (f - .014 + r + .003) * b, z + c) for a, b, c in ((0, 0, r + .012), (0, .75, r + .006), (0, 1, 0), (0, .75, -r - .006), (0, 0, -r - .012))], .0045, "steel", 6, .012)
        for x in (-.85, .35):
            turnpart(M, [(r, -.030), (r * 1.18, -.028), (r * 1.18, .028), (r, .030)], (x, f, z), X_, m, 14, caps=(False, False))
    # junction box, two drops: to the bell and to the call point
    cube(M, .85, .055, 4.42, .26, .11, .20, "gun", .010, 2)
    pan(M, S, .85, .110, 4.42, .225, .165, "yellow_", lambda d: (warn(d, -.062, -.005, .046, None), d.text("230 V", .042 * K, 0, .026 * K, 0, "decal"), d.bolts(.014 * K, .006 * K)), .006, bev=.0015)
    run(M, [(.85, .035, 4.32), (.85, .035, 3.55), (1.25, .035, 3.45), (1.25, .035, 2.80)], .011, "steel", 9, .06)
    run(M, [(1.25, .035, 2.52), (1.25, .035, 1.78)], .011, "steel", 9)
    for x, z in ((.85, 4.05), (.85, 3.75), (1.25, 3.25), (1.25, 2.30), (1.25, 1.95)):
        cube(M, x, .012, z, .055, .010, .018, "steel", .002)
    # bell, call point, strobe
    turnpart(M, [(.035, 0), (.035, .035), (.105, .040), (.112, .052), (.104, .078), (.060, .100), (.014, .106), (.014, .114), (0, .116)], (1.25, .018, 2.66), MUZZLE, "red_", 36)
    cube(M, 1.25, .030, 2.54, .060, .050, .060, "black_", .006, 2)
    cube(M, 1.25, .035, 1.66, .135, .070, .175, "red_", .010, 3)
    pan(M, S, 1.25, .070, 1.655, .110, .135, "white_", lambda d: (d.text("FIRE", 0, .048 * K, .022 * K, 0, "decal", .18), d.paint("decal", np.abs(d.box(0, -.018 * K, .064 * K, .064 * K)) - .0016 * K, .9), d.paint("rubber", d.disc(0, -.018 * K, .012 * K), .9), [d.paint("rubber", np.maximum(np.abs(d.x) - .0035 * K, np.abs(np.abs(d.y + .018 * K) - .022 * K) - .007 * K), .9)]), .004, bev=.001, step=.1)
    pane(S, [(1.216, .0762, 1.604), (1.284, .0762, 1.604), (1.284, .0762, 1.672), (1.216, .0762, 1.672)])
    drum(M, (1.294, .070, 1.732), MUZZLE, .006, .006, "red", 12, .001)
    cube(M, 1.62, .022, 2.66, .12, .044, .12, "black_", .008, 2)
    turnpart(M, [(.044, 0), (.046, .010), (.044, .045), (.030, .070), (0, .078)], (1.62, .044, 2.66), MUZZLE, "red", 24, wear=False)
    for a in (0, 90):
        run(M, [(1.62 + .056 * math.cos(rad(a + b)) * s_, .046 + d_, 2.66 + .056 * math.sin(rad(a + b)) * s_) for b, s_, d_ in ((0, 1, 0), (0, 1, .050), (0, .5, .086), (180, .5, .086), (180, 1, .050), (180, 1, 0))], .0030, "steel", 6, .02)
    run(M, [(1.36, .012, 2.66), (1.56, .012, 2.66)], .008, "black_", 7)
    # signs
    pan(M, S, .42, .004, 1.96, .42, .36, "yellow_", lambda d: (warn(d, 0, .040, .115, None), d.text("HIGH VOLTAGE", 0, -.128 * K, .033 * K, 0, "rubber", .19), d.bolts(.020 * K, .007 * K), flake(d, .20, .1, "trim", streaks=0)), .005, bev=.0015, step=.3)
    pan(M, S, 1.25, .004, 1.36, .20, .16, "white_", lambda d: (d.text("FIRE POINT", 0, .046 * K, .021 * K, 0, "decal"), d.paint("decal", d.box(0, -.022 * K, .13 * K, .008 * K)), d.paint("decal", np.maximum(np.abs(d.x) - (d.y + .068 * K), d.y + .034 * K))), .004, bev=.001)
    extinguisher(M, S, (1.25, .108, .56))
    pan(M, S, -.02, .003, 1.72, .30, .21, "paper", rules, .0012, bev=.0003, step=.1, tilt=1, spin=-2)
    # vent high on the left, its duct flange
    cube(M, -1.12, .020, 3.98, .78, .040, .30, "steel", .006, 2)
    grille(M, -1.12, .036, 3.98, .66, .21, 6, "gun")
    bolts_on(M, [(-1.12 + a * .355, .040, 3.98 + b * .115) for a in (-1, 0, 1) for b in (-1, 1)], MUZZLE, .010, .008)
    # corner guards, half on this block and half on the next
    for s in (-1, 1):
        cube(M, s * 1.985, .010, .90, .030, .020, 1.36, "steel", .003)


def rules(d):
    sign(d, [("HALL RULES", 0, .078, .022)], "decal")
    for i in range(6):
        d.paint("decal", d.box((-.010 - .012 * (i % 3)) * K, (.046 - .021 * i) * K, (.24 - .024 * (i % 3)) * K, .005 * K), .75)
    for x in (-.13, .13):
        d.paint("accent", d.box(x * K, .098 * K, .050 * K, .018 * K, 24 if x > 0 else -24))
    d.stain(.05 * K, -.03 * K, .03 * K, .7)


def build_hideout_wall():
    NATURE["tile_a"] = lambda G: _tile(G)
    NATURE["tile_b"] = lambda G: _tile({**G, "tilec": tuple(tuple(q * .84 for q in c) for c in G["tilec"])})
    paints = {**CRADLE_PAINT, "red_": ((.44, .035, .026), (.34, .026, .020)), "yellow_": ((.62, .40, .035), (.50, .31, .028)), "white_": ((.62, .60, .55), (.50, .49, .45)), "black_": ((.030, .030, .032), (.020, .020, .022)), "badge": ((.5, .5, .5), (.4, .4, .4))}
    return build_place("Hideout Wall", 2.30, {"hideout_tiles": tiles_, "hideout_fittings": steel_}, res=1150, use=("tile", "tile_a", "tile_b", "concrete", "rusty", "paper"), paints=paints, glass=((.72, .78, .78), .14),
                       tilec=((.385, .390, .375), (.490, .495, .475)), grout=(.175, .165, .145), accent=((.060, .170, .165), (.045, .130, .128)), mark=(.050, .055, .060), concrete=((.215, .208, .195), (.300, .292, .275), (.110, .102, .092)), wear=.012, dusty=.12)


if __name__ == "__main__":
    finish(build_hideout_wall(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
