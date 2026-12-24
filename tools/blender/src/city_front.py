# ============================================================================
#  RUINED BUILDING FRONT  (id: city_front)   8 m wide, 12 m tall
#  Three storeys of brick and concrete over a corner shop. One corner has come
#  down and left the bedrooms open to the weather. Bone: root
# ============================================================================
ID = "city_front"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
F1, F2, F3, TOPZ, TH, DEEP = 4.0, 7.3, 10.6, 12.0, .32, 3.7                     # floor levels, top, wall thickness, depth of the rooms
WIN = [(x, z, 1.30, 1.95) for z in (4.95, 8.25) for x in (-2.60, 0.0, 2.60)]      # upper windows: middle, bottom, width, height
SHOP, DOOR = (-3.25, .55, .60, 3.02), (1.05, 2.10, 0.0, 2.62)                    # x0, x1, z0, z1
BREAK = [(0, 4.3), (4.7, 4.3), (4.95, 3.75), (5.6, 3.05), (6.6, 2.30), (7.25, 2.45), (7.6, 1.95), (8.5, 1.52), (9.6, 1.18), (10.6, .95), (11.2, .30), (12.0, -.30)]


def edge(z, back=0.0):
    """Where the wall stops at this height."""
    return float(np.interp(z, [q[0] for q in BREAK], [q[1] for q in BREAK])) + back


def standing(x, z, back=0.0, wild=.16):
    n = float(_hash(np.floor(np.float64(z / .15)), 3.0, back, 5))                # every course of bricks lets go at its own place
    return x < edge(z, back) + wild * n


def facade(M, S):
    hole = lambda x, z: any(abs(x - a) < w / 2 and b < z < b + h for a, b, w, h in WIN)
    xs = [q for a, b, w, h in WIN for q in (a - w / 2, a + w / 2)] + list(np.arange(-.30, 4.0, .225))
    zs = [q for a, b, w, h in WIN for q in (b, b + h)] + list(np.arange(4.9, 12.0, .15))

    def bricks(d):
        brickwork(d)
        o = lambda x, z: (x * K, (z - (F1 + TOPZ) / 2) * K)
        g = d.rng.uniform
        for x, z, w, h in WIN:                                                # soldier course over every window
            q = d.box(*o(x, z + h + .11), (w + .30) * K, .20 * K)
            d.paint("thread", q, .0)
            d.groove(np.where(q < 0, np.abs(((d.x / K / .078) % 1) - .5) * .078 * K, 9), .010 * K, .0022)
            d.groove(np.abs(q), .008 * K, .0020)
        for x, z, r in ((-2.6, 10.55, .75), (-2.4, 11.2, .55), (-2.7, 10.25, .55), (0, 7.2, .45), (0.2, 10.5, .5)):
            d.scorch(*o(x, z), r * K, .95, 0)
        for x, z, r in ((-1.25, 6.2, .10), (-1.10, 6.45, .07), (-.95, 6.10, .08), (-1.4, 8.9, .09), (-1.2, 9.2, .07), (1.05, 5.9, .10), (1.3, 6.3, .08)):              # shots
            d.scorch(*o(x, z), r * 1.7 * K, .6, 0)
            d.sink(d.disc(*o(x, z), r * .55 * K), .008, .006)
        d.runs([(g(-.5, .5) * d.w, g(-.1, .48) * d.t) for _ in range(26)], (.3 * K, 1.8 * K), .05 * K, .7)
        d.runs([(o(x + s * g(.2, .7), z - .04)) for x, z, w, h in WIN for s in (-1, 1)], (.4 * K, 1.4 * K), .06 * K, .9)
    wallcut(M, -4, 4, F1, TOPZ, 0, TH, "brick", bricks, xs, zs, lambda x, z: not hole(x, z) and standing(x, z), "wall_a", seed=5, ragged=.018, rear=lambda d: papered(d, 1))
    # ground floor: rendered concrete with a shop window and a door
    a, b = SHOP, DOOR

    def render(d):
        shutter(d, ties=(9, 9), cracks=5, chips=6)
        o = lambda x, z: (x * K, (z - F1 / 2) * K)
        for z in (.55, 1.1, 1.65, 2.2, 2.75):
            d.groove(np.abs(d.y - (z - F1 / 2) * K), .014 * K, .0040, .7)
        d.paint("accent", d.y - (.42 - F1 / 2) * K, .85, .003)
        d.text("DONT LISTEN", *o(2.98, 1.86), .16 * K, 0, "decal", .15)
        d.text("TO IT", *o(3.02, 1.60), .16 * K, 0, "decal", .15)
        d.scorch(*o(-1.4, 3.3), .9 * K, .7, 0)
        g = d.rng.uniform
        for _ in range(16):
            x, z = g(-3.9, 3.9), g(.2, 3.6)
            d.sink(blotch(d, *o(x, z), g(.02, .07) * K), .006, .004)
        for _ in range(5):                                                    # render fallen off, brick below
            q = blotch(d, *o(g(-3.9, 3.9), g(.5, 3.7)), g(.10, .30) * K)
            d.sink(q, .010, .003)
            d.paint("cut", q, .35)
        d.runs([(g(-.5, .5) * d.w, d.t * .49) for _ in range(14)], (.4 * K, 1.8 * K), .05 * K, .8)
    wallcut(M, -4, 4, 0, F1, .03, TH + .03, "concrete", render, [a[0], a[1], b[0], b[1], 0, -2, 3], [a[2], a[3], b[3]], lambda x, z: not (a[0] < x < a[1] and a[2] < z < a[3] or b[0] < x < b[1] and z < b[3]), "wall_c", seed=6)
    # bands, cornice, sills, lintels
    for z, h, out in ((F1, .34, .13), (F2, .26, .09), (F3, .26, .09)):
        x1 = min(4.0, edge(z + .1) - .05)
        n = 4
        for i in range(n):
            c0, c1 = -4 + (x1 + 4) * i / n, -4 + (x1 + 4) * (i + 1) / n
            pan(M, S, (c0 + c1) / 2, out - .02, z, c1 - c0 - .012, h, "concrete", lambda d: (shutter(d, ties=(9, 9), cracks=1, chips=3), d.drips(4)), .10 + out, "front", bev=.016, step=.5, lip=.01)
    x1 = edge(11.7) - .1
    pan(M, S, (-4 + x1) / 2, .10, 11.93, x1 + 4, .16, "concrete", lambda d: shutter(d, ties=(9, 9), cracks=3, chips=5), .42, "front", bev=.02, step=.5)
    for i, (x, z, w, h) in enumerate(WIN):
        if i in (2, 5):
            continue
        window(M, S, x, z, w, h, -.11, 2, 2, "white_", .07, (.8, 1, 0, .9, .7)[i % 5], 20 + i, "concrete", gone=.25)


def rooms(M, S):
    """What the fallen corner shows: floors, wallpaper, somebody's things."""
    g = np.random.default_rng(8)
    for z, back, t in ((F1, 9, .30), (F2, .75, .28), (F3, .45, .26)):          # slabs, broken off with their steel hanging out
        e = lambda f: min(4.0, edge(z, back + .28 * f / DEEP * 2) + .22 * float(_hash(np.float64(round(f * 3)), z, 1.0, 2)))
        fs = np.linspace(-TH + .02, -DEEP, 12)
        P = [(-3.98, TH - .02)] + [(e(-f), -f) for f in fs] + [(-3.98, DEEP)]
        prism(M, P, X_, BACK, t, (0, 0, z - t / 2 + .02), "concrete", .020, 1)
        if z > F1:
            for f in fs[1:-1]:
                x, L = e(-f) - .05, g.uniform(.25, .9)
                q = (x + L, f + g.uniform(-.2, .2), z - g.uniform(0, .6) * L)
                run(M, [(x, f, z), (x + L * .5, f, z + .01), q], .010, "rusty", 5, .15)
            prism(M, [(a - .04 if i else a, b) for i, (a, b) in enumerate(P)], X_, BACK, .030, (0, 0, z + t / 2 + .02), "wood", .004, 1)
    for z0, z1, mat, kind, back in ((F1 + .17, F2 - .12, "wall_a", 1, 1.5), (F2 + .16, F3 - .11, "wall_b", 2, 1.2)):
        keep = lambda x, z: standing(x, z, back, .3)
        art = lambda d, kind=kind: (papered(d, kind), [d.paint("thread", blotch(d, d.rng.uniform(-.5, .5) * d.w, d.rng.uniform(0, .5) * d.t, d.rng.uniform(.1, .35) * K), .9) for _ in range(5)])
        wallcut(M, -4, 4, z0, z1, -DEEP + .12, .12, mat, art, list(np.arange(1.0, 4, .25)), list(np.arange(z0, z1, .22)), keep, "brick", seed=int(z0 * 7), ragged=.03, rear=lambda d: (brickwork(d), weep(d, "stain", [(d.rng.uniform(-3.8, 3.8), d.t / K / 2) for _ in range(8)], (.4, 1.6), (.04, .14), .6)))
        cube(M, 0, -DEEP + .14, z0 + .07, 7.9, .02, .13, "white_", .004)       # skirting
        # wall between the rooms, seen end on, and the side wall
        s = Flat((g3(-1.32, -(TH + DEEP) / 2, (z0 + z1) / 2), MUZZLE, Z_, X_))
        plate(M, s, ((z0 - z1) / 2 * K, (z1 - z0) / 2 * K), (-(DEEP - TH) / 2 * K, (DEEP - TH) / 2 * K), 0, .10 * K, mat, RT, bev=.01 * K, step=.6 * K, art=art, seed=int(z0 * 11))
        s = Flat((g3(-3.9, -(TH + DEEP) / 2, (z0 + z1) / 2), MUZZLE, Z_, X_))
        plate(M, s, ((z0 - z1) / 2 * K, (z1 - z0) / 2 * K), (-(DEEP - TH) / 2 * K, (DEEP - TH) / 2 * K), 0, .06 * K, "wall_c", RT, bev=.01 * K, step=.8 * K, art=lambda d: papered(d, 0), seed=int(z0 * 13))
        pan(M, S, -4.003, -(TH + DEEP) / 2, (z0 + z1) / 2, DEEP - TH, z1 - z0, "brick", lambda d: brickwork(d), .10, "left", bev=.008, step=.8, seed=int(z0 * 17))
    # first floor: door still in its frame, a picture, a radiator, an armchair at the brink
    f = -DEEP + .13
    for x in (.34, 1.26):
        cube(M, x, f + .03, F1 + 1.20, .09, .06, 2.10, "white_", .008)
    cube(M, .80, f + .03, F1 + 2.28, 1.01, .06, .09, "white_", .008)
    pan(M, S, .80, f, F1 + 1.20, .84, 2.04, "wood_z", lambda d: ([d.groove(np.abs(d.box(sx * .19 * K, y * K, .28 * K, h * K)), .014 * K, .0040) for sx in (-1, 1) for y, h in ((.48, .84), (-.52, .74))], d.scuffs(6, (.05 * K, .2 * K))), .04, bev=.004)
    drum(M, (1.12, f + .04, F1 + 1.15), MUZZLE, .028, .05, "steel", 12, .006)
    pan(M, S, 2.05, f, F1 + 1.75, .62, .46, "white_", lambda d: portrait(d), .02, bev=.004, step=.2, spin=-13)
    radiator(M, -.55, f + .06, F1 + .20, 1.0)
    armchair(M, S, 2.55, -1.75, F1 + .20, 118)
    cube(M, -2.6, -3.1, F1 + .65, 1.3, .5, 1.0, "wood_z", .012)
    # second floor: an iron bed half over the edge, lamp on its wire, wardrobe
    bed(M, 1.45, -2.35, F2 + .21)
    wardrobe = (-.72, -DEEP + .48)
    cube(M, *wardrobe, F2 + 1.20, 1.0, .58, 2.0, "wood_z", .010, 1)
    for s in (-1, 1):
        pan(M, S, wardrobe[0] + s * .25, wardrobe[1] + .29, F2 + 1.20, .47, 1.86, "wood_z", lambda d: d.groove(np.abs(d.rim - .07 * K), .012 * K, .0035), .02, bev=.003, yaw=-38 if s > 0 else 0)
    for x, y, L in ((.35, -1.7, .85), (-2.5, -1.9, .7)):
        run(M, [(x, y, F3 - .1), (x + .04, y, F3 - .5), (x + .02, y, F3 - .1 - L)], .006, "hose", 5)
        turnpart(M, [(.03, 0), (.035, -.05), (.10, -.10), (.17, -.22), (.165, -.22), (.09, -.10), (0, -.06)], (x + .02, y, F3 - .1 - L), Z_, "sign_", 20, caps=(False, False))
        turnpart(M, [(0, -.24), (.03, -.225), (.042, -.19), (.028, -.14), (0, -.13)], (x + .02, y, F3 - .1 - L), Z_, "white_", 12, caps=(False, False))
    pan(M, S, .45, -DEEP + .13, F2 + 1.9, .40, .52, "white_", lambda d: portrait(d), .02, bev=.004, step=.2, spin=6)


def portrait(d):
    """Framed picture: a hill and a sun, or somebody's face; nobody left to say."""
    d.groove(np.abs(d.rim - .035 * K), .006 * K, .0040)
    q = d.rim - .040 * K
    d.paint("decal", np.maximum(-q, d.y + .02 * K + .03 * K * np.sin(d.x / K * 13)), .8, .002)
    d.paint("accent", np.maximum(-q, d.disc(.10 * K, .08 * K, .045 * K)), .9)


def radiator(M, x, f, z, w):
    for i in range(int(w / .062)):
        cube(M, x - w / 2 + .062 * i, f + .03, z + .32, .046, .09, .56, "white_", .016, 2)
    for k in (.08, .56):
        run(M, [(x - w / 2 - .06, f + .03, z + k), (x + w / 2, f + .03, z + k)], .016, "white_", 8)
    run(M, [(x + w / 2, f + .03, z + .08), (x + w / 2 + .10, f + .03, z + .08), (x + w / 2 + .10, f + .03, z - .05)], .011, "steel", 7, .03)


def armchair(M, S, x, f, z, yaw):
    q = place((x, f, z), yaw)
    B = lambda a, b, c, w, l, h, puff=.02, pitch=0: box(M, (g3(*q(a, b, c)), q.X, q.F * math.cos(rad(pitch)) + q.Z * math.sin(rad(pitch)), q.Z * math.cos(rad(pitch)) - q.F * math.sin(rad(pitch))), (w * K, l * K, h * K), "sofa", RT, .06 * K, 3, puff=puff * K, cuts=2)
    B(0, 0, .22, .84, .80, .24)
    B(0, .06, .42, .56, .62, .18, .035)
    B(0, -.34, .62, .80, .20, .72, .03, 12)
    for s in (-1, 1):
        B(s * .36, .02, .44, .18, .78, .30, .02)
        for t in (-1, 1):
            cube(M, *q(s * .34, t * .30, .05), .05, .05, .10, "wood_z", .006)


def bed(M, x, f, z):
    """Iron bed, one leg already over the edge."""
    q = place((x, f, z), 8, 0, 9)
    P = lambda *v: tuple(q(*v))
    for s in (-1, 1):
        for t in (-1, 1):
            run(M, [P(s * .98, t * .44, 0), P(s * .98, t * .44, 1.02 if s < 0 else .72)], .022, "steel", 8)
        top = 1.02 if s < 0 else .72
        run(M, [P(s * .98, -.44, top), P(s * .98, -.30, top + .10), P(s * .98, .30, top + .10), P(s * .98, .44, top)], .020, "steel", 8, .08)
        for t in (-.28, -.14, 0, .14, .28):
            run(M, [P(s * .98, t, .30), P(s * .98, t, top + .09)], .009, "steel", 6)
        run(M, [P(s * .98, -.44, .30), P(s * .98, .44, .30)], .014, "steel", 6)
    for t in (-1, 1):
        run(M, [P(-.98, t * .42, .30), P(.98, t * .42, .30)], .022, "steel", 6)
    B = lambda a, b, c, w, l, h, m, puff: box(M, (g3(*q(a, b, c)), q.X, q.F, q.Z), (w * K, l * K, h * K), m, RT, .05 * K, 3, puff=puff * K, cuts=3)
    B(.02, 0, .42, 1.90, .84, .17, "linen", .02)
    B(-.74, 0, .56, .34, .62, .13, "linen", .05)
    # blanket slipping off the far side
    pts, F = sheet_grid(1.5, 1.7, 24, 26)
    P0 = [q(.25 + u, .30 + v, .54 + .015 * math.sin(u * 9) * math.cos(v * 7) - max(0, v - .14) * .2) for u, v in pts]
    out = drop_cloth([tuple(p) for p in P0], F, [([tuple(q(*v)) for v in solid_box(.02, 0, .42, 1.94, .88, .19)[0]], solid_box(0, 0, 0, 1, 1, 1)[1])], frames=40, stiff=6, weight=.4, gap=.012, floor=z)
    cloth_part(M, out, F, pts, "wool", .012)


def shop(M, S):
    """The shop itself: tiles, bare shelves, a counter; its sign torn in half."""
    pan(M, S, 0, -DEEP + .1, F1 / 2, 7.9, F1 - .1, "wall_c", lambda d: (papered(d, 0), d.scorch(-1.2 * K, .8 * K, 1.4 * K, .8, 0)), .06, bev=.01, step=1.2, rear=("brick", lambda d: brickwork(d)))
    s = Flat((g3(-3.9, -(TH + DEEP) / 2, F1 / 2), MUZZLE, Z_, X_))                 # side wall that still stands
    plate(M, s, (-(F1 / 2 - .02) * K, (F1 / 2 - .15) * K), (-(DEEP - TH) / 2 * K, (DEEP - TH) / 2 * K), 0, .06 * K, "wall_c", RT, bev=.01 * K, step=.8 * K, art=lambda d: papered(d, 0), seed=41)
    pan(M, S, -4.003, -(TH + DEEP) / 2, F1 / 2 - .06, DEEP - TH, F1 - .12, "brick", lambda d: (brickwork(d), weep(d, "stain", [(d.rng.uniform(-1.5, 1.5), 1.9) for _ in range(5)], (.4, 1.6), (.04, .14), .6)), .10, "left", bev=.008, step=.8, seed=43)
    top = lambda x: float(np.interp(x, [.3, 1.0, 1.5, 2.1, 2.6, 3.0, 3.3], [.10, .35, .62, 1.15, 1.9, 2.8, 3.9]))      # and the one that came down
    stub = lambda x, z: z < .32 or z < top(x) + .16 * (float(_hash(np.floor(np.float64(z / .15)), 5.0, 1.0, 5)) - .5) * 2
    wallcut(M, TH + .02, DEEP - .02, .02, F1 - .14, 0, .20, "brick", brickwork, list(np.arange(.5, 3.6, .225)), list(np.arange(.17, 3.8, .15)), stub, "wall_c", seed=45, ragged=.018, rear=lambda d: papered(d, 0), turn=(3.96, 0, -90))
    pan(M, S, 0, -(TH + DEEP) / 2, 0, 7.9, DEEP - TH, "tile", lambda d: tilework(d, .30, .30, .006, .10, .04), .035, "up", bev=.004, step=1.0)
    for x0 in (-3.0, -1.4):
        for s in (-.72, .72):
            cube(M, x0 + s, -3.30, 1.25, .04, .45, 2.45, "steel", .004)
        for k in range(5):
            cube(M, x0, -3.30, .35 + .48 * k, 1.42, .44, .03, "white_", .004, roll=-9 if (k, x0) == (3, -1.4) else 0)
    g = np.random.default_rng(4)
    for i in range(16):
        x, k = float(g.choice([-3.0, -1.4])) + g.uniform(-.6, .6), int(g.integers(0, 3))
        m = ("sign_", "red_", "white_", "steel")[int(g.integers(0, 4))]
        if g.uniform() < .5:
            drum(M, (x, -3.25 + g.uniform(-.1, .12), .367 + .48 * k), Z_, .045, .13, m, 12, .004)
        else:
            cube(M, x, -3.25 + g.uniform(-.1, .12), .367 + .48 * k + .10, .13, .06, .20, m, .004, yaw=g.uniform(-30, 30))
    cube(M, -.6, -1.55, .55, 2.3, .60, 1.05, "wood", .010)
    cube(M, -.6, -1.55, 1.10, 2.45, .72, .05, "steel", .008)
    cube(M, -1.2, -1.55, 1.27, .42, .36, .28, "dark", .03, 2, yaw=14)              # till
    # shop window: steel frame, one tall bay still glazed
    x0, x1, z0, z1 = SHOP
    n = 3
    for i in range(n + 1):
        cube(M, x0 + .03 + (x1 - x0 - .06) * i / n, -.08, (z0 + z1) / 2, .06, .10, z1 - z0, "sign_", .006)
    for z in (z0 + .03, z1 - .03, z1 - .55):
        cube(M, (x0 + x1) / 2, -.08, z, x1 - x0, .09, .055, "sign_", .006)
    for i in range(n):
        a = x0 + .06 + (x1 - x0 - .06) * i / n, x0 + (x1 - x0 - .06) * (i + 1) / n
        shards(S, *a, z0 + .06, z1 - .58, -.08, 31 + i, 1.0, .75)
        (pane(S, [(a[0], -.08, z1 - .52), (a[1], -.08, z1 - .52), (a[1], -.08, z1 - .06), (a[0], -.08, z1 - .06)]) if i == 0 else shards(S, *a, z1 - .52, z1 - .06, -.08, 41 + i, .8, .7))
    cube(M, (x0 + x1) / 2, .06, z0 - .04, x1 - x0 + .2, .30, .08, "concrete", .014, 1)
    # door: kicked in, hanging
    x0, x1, z0, z1 = DOOR
    for x in (x0 + .03, x1 - .03):
        cube(M, x, -.08, z1 / 2, .06, .12, z1, "sign_", .006)
    cube(M, (x0 + x1) / 2, -.08, z1 - .03, x1 - x0, .12, .06, "sign_", .006)
    q = place((x0 + .06, -.10, .06), 62, 0, 5)
    for a, b, w, h in ((.05, 1.24, .10, 2.44), (.88, 1.24, .10, 2.44), (.465, 2.40, .93, .12), (.465, .20, .93, .40), (.465, 1.10, .93, .09)):
        box(M, (g3(*q(a, 0, b)), q.X, q.F, q.Z), (w * K, .05 * K, h * K), S.mat("sign_"), RT, .006 * K, 1)
    shards(S, 0, .73, 0, 1.18, 0, 77, .9, .7, ax=(q(.10, 0, 1.15), *[np.subtract(q(*e), q(0, 0, 0)) for e in ((1, 0, 0), (0, 0, 1))]))
    run(M, [tuple(q(.82, .03, .95)), tuple(q(.82, .08, .95)), tuple(q(.82, .08, 1.25)), tuple(q(.82, .03, 1.25))], .012, "steel", 8, .02)
    # sign: left half holds, right half hangs on one bolt
    word = lambda t: lambda d: (d.groove(np.abs(d.rim - .05 * K), .010 * K, .0035), d.text(t, 0, 0, .36 * K, 0, "decal", .16), flake(d, .42, .25, streaks=8), d.scrapes(8, (.1 * K, .5 * K)), d.runs([(d.rng.uniform(-.5, .5) * d.w, d.t * .4) for _ in range(8)], (.1 * K, .5 * K), .03 * K))
    pan(M, S, -2.02, .17, 3.52, 2.62, .62, "sign_", word("CORNER"), .07, bev=.010, step=.3)
    hanging(M, S, word("BREAD"))
    for x in (-3.1, -1.0, -.45):
        run(M, [(x, .02, 3.86), (x, .20, 3.86), (x, .20, 3.78)], .014, "rusty", 6, .03)
    for i, (x, z, r, t) in enumerate(((.75, 1.62, -4, "MISSING"), (.76, 2.02, 3, "CURFEW"), (2.42, 1.70, 2, "SHELTER"))):
        pan(M, S, x, .034, z, .24, .33, "paper", lambda d, t=t: (d.text(t, 0, .115 * K, min(.036, .20 / len(t)) * K, 0, "decal"), d.paint("decal", d.box(0, .012 * K, .12 * K, .13 * K), .55) if t == "MISSING" else [d.paint("decal", d.box(0, (.06 - .028 * k) * K, (.17 - .03 * (k % 2)) * K, .008 * K), .6) for k in range(6)], d.paint("decal", d.box(0, -.10 * K, .15 * K, .012 * K), .6)), .003, bev=.0008, spin=r)


def hanging(M, S, art):
    q = place((-.55, .20, 3.72), 0, 0, -31)
    s = Flat((g3(*q(1.10, .035, -.24)), q.X, q.Z, q.F))
    plate(M, s, (-.31 * K, .31 * K), (-1.09 * K, 1.09 * K), 0, .035 * K, "sign_", RT, bev=.008 * K, step=.3 * K, lip=.01 * K, art=art, seed=71)
    box(M, (g3(*q(1.10, .012, -.24)), q.X, q.F, q.Z), (2.16 * K, .045 * K, .60 * K), S.mat("steel"), RT, .006 * K, 1)
    for k in (.3, .9, 1.7):                                                   # torn wires
        run(M, [tuple(q(k, 0, .06)), tuple(q(k - .05, .02, .22)), tuple(q(k - .16, .03, .16))], .007, "hose", 5, .04)


def street(M, S):
    pan(M, S, 0, .95, -.02, 8.0, 1.90, "concrete", lambda d: (shutter(d, joints=(), ties=(9, 9), cracks=7, chips=6), [d.groove(np.abs(np.abs(((c / K / .95) % 1) - .5) - .5) * .95 * K, .012 * K, .0030, .8) for c in (d.x, d.y)], [d.stain(d.rng.uniform(-.5, .5) * d.w, d.rng.uniform(-.5, .5) * d.t, d.rng.uniform(.2, .6) * K) for _ in range(6)]), .06, "up", bev=.012, step=.7)
    cube(M, 0, .95, -.12, 7.98, 1.86, .18, "concrete", .02)
    for i in range(8):
        cube(M, -3.5 + i, 1.97, -.08, .985, .15, .26, "concrete", .022, 2)
    # rubble under the lost corner, bricks further out
    def pile(g):
        r, a = 1.5 * g.uniform() ** .6, g.uniform(0, 6.283)
        x, f = 2.9 + r * .95 * math.cos(a), .75 + r * .72 * math.sin(a)
        x, f = min(x, 3.85), max(f, .12)
        return x, f, max(.02, .62 * (1 - math.hypot((x - 3.0) / 1.55, (f - .55) / 1.25)))
    field(M, 1.3, 3.98, .04, 1.86, lambda x, f: max(.012, .60 * (1 - math.hypot((x - 3.05) / 1.55, (f - .45) / 1.35))) + .05 * float(vnoise(np.array([[x * 5, f * 5, 0]]))[0]), "soil", 14, 10)
    scatter(M, 46, pile, (.06, .34), ("concrete", "concrete", "brick"), 3)
    bricks_loose(M, 60, pile, 5)
    bricks_loose(M, 26, lambda g: (g.uniform(-3.6, 3.6), g.uniform(.2, 1.8), .045), 9)
    scatter(M, 24, lambda g: (g.uniform(-3.8, 3.8), g.uniform(.1, 1.9), .02), (.03, .10), ("concrete", "brick"), 11)
    bigslab(M, (2.55, .85, .72), 1.3, .95, .16, 3, 25, 24, -14, 8, rebar=5)
    bigslab(M, (3.35, .55, .95), .95, .70, .15, 8, -40, -30, 20, 7, rebar=4)
    bigslab(M, (1.75, 1.25, .22), .80, .60, .13, 12, 60, 10, 12, 7, rebar=3)
    for a, b in (((3.2, 1.35, .15), (2.2, .35, 1.55)), ((3.75, .9, .1), (3.45, .2, 1.95))):
        beam(M, a, b, .10, .16, "wood_f", "box", bev=.008)
    # drainpipe, box, dish, cables
    x = -3.72
    run(M, [(x, .12, 11.7), (x, .12, 2.4)], .055, "steel", 10)
    run(M, [(x + .02, .13, 2.32), (x + .16, .30, .75), (x + .18, .34, .10)], .055, "steel", 10, .1)
    for z in (11.0, 9.0, 6.4, 4.7, 2.7):
        turnpart(M, [(.062, -.03), (.074, -.02), (.074, .02), (.062, .03)], (x, .12, z), Z_, "rusty", 14, caps=(False, False))
        cube(M, x, .05, z, .04, .12, .04, "rusty", .004)
    cube(M, 1.30, .24, 6.10, .86, .36, .58, "white_", .02, 2)
    grille(M, 1.30, .43, 6.10, .74, .46, 9, "steel", "front", .03, .03)
    for s in (-1, 1):
        beam(M, (1.30 + s * .32, 0, 5.78), (1.30 + s * .32, .42, 5.78), .035, .035, "rusty", "L", .005)
    run(M, [(1.0, .2, 5.82), (.96, .1, 5.5), (.92, .03, 5.2)], .012, "hose", 6)
    c = (-1.30, .34, 8.05)
    turnpart(M, [(0, 0), (.16, .02), (.30, .09), (.31, .10), (.17, .035), (0, .015)], c, unit(at(.5, .75, .35)), "white_", 24, caps=(False, False))
    run(M, [(-1.30, .0, 7.8), (-1.30, .22, 7.8), c], .016, "steel", 6, .04)
    g = np.random.default_rng(6)
    for a, b, drop, r in (((-3.9, .20, 7.0), (.9, .14, 7.05), .55, .016), ((-3.9, .20, 6.95), (1.6, .12, 6.5), .85, .011), ((-.6, .18, 10.5), (1.0, .05, 9.4), .5, .010)):
        run(M, sag(a, b, drop, 14), r, "hose", 6)
    for i in range(9):                                                        # wires hanging out of the broken floors
        z = (F2, F3)[i % 2] - .1
        x, f = edge(z) + g.uniform(-.1, .5), -g.uniform(.1, 2.6)
        L = g.uniform(.5, 2.1)
        run(M, [(x, f, z), (x + .12, f, z - L * .3), (x + .05 + g.uniform(-.1, .2), f + .03, z - L * .7), (x + g.uniform(-.1, .3), f, z - L)], g.uniform(.006, .012), ("hose", "hose", "red_")[i % 3], 5, .2)
    # awning frame with what is left of the cloth
    for x in (-3.2, -1.35, .5):
        run(M, [(x, .06, 3.18), (x, 1.05, 2.72), (x, .06, 2.72)], .014, "rusty", 6, .04)
    run(M, [(-3.25, 1.05, 2.72), (-1.3, 1.05, 2.70), (.52, 1.02, 2.60)], .016, "rusty", 7)


def cloth_and_ivy(M, S):
    g = np.random.default_rng(12)
    n = g.uniform(0, 1, 60)
    keep = lambda u, v: v > -.05 - .42 * n[int((u + 1.9) * 8) % 60] - (.5 if u < .3 else 0) and not (abs(u + .5) < .12 + .1 * v)
    pts, F = sheet_grid(3.7, 1.1, 64, 20, keep)
    P0 = [(-1.36 + u, .06 + (.55 - v) * .90, 3.20 - (.55 - v) * .42 + .01 * math.sin(u * 8)) for u, v in pts]
    pins = [i for i, (u, v) in enumerate(pts) if v > .53 or (v < -.5 and abs((u * 2.7) % 1 - .5) < .12)]
    bars = [solid_box(x, .55, 2.955, .03, 1.1, .03, 0, 25) for x in (-3.2, -1.35, .5)]
    out = drop_cloth(P0, F, bars, frames=45, pins=pins, stiff=5, weight=.35, gap=.008)
    cloth_part(M, out, F, pts, "awning", .005)
    # curtain blown out of a first-floor window
    pts, F = sheet_grid(.62, 1.75, 16, 34, lambda u, v: v > -.875 + .35 * n[int((u + .4) * 30) % 60])
    P0 = [(-2.95 + u * .75, .02 - .13 * (v < .7) + (.875 - v) * .30, 6.75 - (.875 - v) * .92 + .05 * math.sin(u * 22)) for u, v in pts]
    out = drop_cloth(P0, F, [solid_box(-2.6, .04, 4.93, 1.6, .34, .12), solid_box(-2.6, -.30, 4.4, 2.2, .60, 1.0)], frames=45, pins=[i for i, (u, v) in enumerate(pts) if v > .82], stiff=3, weight=.2, gap=.010)
    cloth_part(M, out, F, pts, "linen", .004)

    def hold(x, z):
        if not (-3.98 < x < min(3.9, edge(z) - .1)) or z > 11.8 or z < 0:
            return None
        for a, b, w, h in WIN:
            if abs(x - a) < w / 2 + .06 and b - .1 < z < b + h + .05:
                return None
        if SHOP[0] - .05 < x < SHOP[1] and SHOP[2] < z < 3.95 or DOOR[0] - .05 < x < DOOR[1] + .05 and z < DOOR[3]:
            return None
        return .12 if any(abs(z - q) < .18 for q in (F1, F2, F3)) else (.03 if z < F1 else 0.0)
    ivy(M, [(-3.55, .05), (-3.85, .05), (-3.40, .05), (-3.65, 4.3), (-3.8, 4.3), (-3.75, 7.6)], hold, 6.5, 7, .17, dense=8, size=(.06, .13))
    ivy(M, [(3.75, .4), (3.5, 2.9), (2.5, 2.9)], hold, 2.6, 9, .16, dense=6, size=(.05, .11))


def build_city_front():
    paints = {"white_": ((.52, .50, .44), (.40, .38, .33)), "sign_": ((.045, .105, .070), (.030, .070, .048)), "red_": ((.42, .045, .028), (.30, .030, .020)), "_a": ((.3, .3, .3), (.2, .2, .2))}
    return build_place("Ruined Building Front", 6.0, {"front_wall": facade, "front_rooms": lambda M, S: (rooms(M, S), shop(M, S)), "front_street": lambda M, S: (street(M, S), cloth_and_ivy(M, S))},
                       res=900, use=("brick", "concrete", "plaster", "tile", "wood", "wood_z", "wood_f", "rusty", "soil", "paper", "leaf", "stem"), paints=paints, glass=((.50, .56, .55), .30),
                       walls=dict(wall_a=((.42, .40, .30), (.34, .32, .24), (.20, .25, .17)), wall_b=((.48, .36, .33), (.40, .29, .27), (.36, .12, .12)), wall_c=((.46, .45, .40), (.37, .36, .32), (.2, .2, .2))),
                       cloths=dict(sofa=((.150, .070, .040), (.220, .115, .070)), linen=((.42, .40, .35), (.54, .52, .46)), wool=((.060, .085, .130), (.095, .130, .185)), awning=((.300, .050, .035), (.420, .085, .060))),
                       accent=((.10, .13, .13), (.07, .09, .09)), mark=(.045, .045, .050), dirt=(.080, .068, .052), dusty=.42, dustcol=(.36, .33, .28))


if __name__ == "__main__":
    finish(build_city_front(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
