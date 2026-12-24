# ============================================================================
#  RUBBLE PILE  (id: rubble_pile)   broken building, about 4 m wide
#  Concrete slabs with their steel twisted out, bricks, a window frame, and a
#  street lamp lying across the top. Bone: root
# ============================================================================
ID = "rubble_pile"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def heap(x, f):
    """Height of the mound here."""
    r = math.hypot(x / 2.05, f / 1.45)
    a = .92 * max(0, 1 - r) ** .85 + .30 * max(0, 1 - math.hypot((x - .9) / .8, (f + .2) / .7)) + .22 * max(0, 1 - math.hypot((x + 1.0) / .7, (f - .3) / .6))
    return a + .06 * float(vnoise(np.array([[x * 3.1, f * 3.1, 2.0]]))[0]) * min(1, a * 6)


def g_(i, j):
    return (i * 7 + j * 13 + i * j * 5) % 5 > 0


def mound(M, S):
    field(M, -2, 2, -1.4, 1.4, lambda x, f: heap(x, f) * 1.02 + (.040 * float(vnoise(np.array([[x * 9, f * 9, 5.0]]))[0]) + .022 * float(vnoise(np.array([[x * 23, f * 23, 9.0]]))[0])) * min(1, heap(x, f) * 9 + .25) - .035, "soil", 46, 34, edge=lambda u, v: (1.98 * (2 * u - 1) * math.sqrt(1 - (2 * v - 1) ** 2 * .5) * (1 + .03 * math.sin(v * 21)), 1.40 * (2 * v - 1) * math.sqrt(1 - (2 * u - 1) ** 2 * .5) * (1 + .03 * math.sin(u * 17))))

    def on(g, spread=.80, lift=.02):
        a, r = g.uniform(0, 6.283), g.uniform() ** .55 * spread
        x, f = 2.0 * r * math.cos(a), 1.4 * r * math.sin(a)
        return x, f, heap(x, f) + lift
    # the big slabs, leaning on each other
    for i, (x, f, w, l, t, yaw, pitch, roll, n, bars) in enumerate(((-.55, .15, 1.85, 1.30, .19, 18, 24, -16, 9, 7), (.75, -.25, 1.55, 1.25, .18, -34, -18, 27, 8, 6), (.05, -.75, 1.35, 1.0, .19, 64, -30, -8, 8, 5), (1.25, .55, .95, .75, .16, 12, 30, 12, 7, 4), (-1.35, -.35, .95, .80, .17, -52, -12, -28, 7, 4), (-.05, .85, .80, .60, .15, 40, 38, 6, 7, 3))):
        slabpiece(M, (x, f, heap(x, f) + .16), w, l, t, "concrete", 21 + i, yaw, pitch, roll, n, rebar=bars)
    # floor tiles still stuck to the largest slab
    q = place((-.55, .15, heap(-.55, .15) + .16), 18, 24, -16)
    for i in range(6):
        for j in range(4):
            a, b = -.62 + .205 * i, -.36 + .205 * j
            if g_(i, j) and abs(a) < .62 and abs(b) < .42:
                box(M, (g3(*q(a, b, .101)), q.X, q.F, q.Z), (.198 * K, .198 * K, .014 * K), "tile_" if (i + j) % 2 else "white_", RT, .003 * K, 1)
    # a piece of column with its cage showing
    q = place((-.95, -.62, .72), 38, 0, 32)
    cube(M, *q(0, 0, 0), .95, .30, .30, "concrete", .02, 2, 38, 0, 32)
    for a, b in ((-.09, -.09), (.09, -.09), (.09, .09), (-.09, .09)):
        P = [q(.46, a, b), q(.75, a * 1.2, b * 1.1), q(1.05 + .2 * a, a * 2.6 + .1, b * 2.4 - .06)]
        run(M, [tuple(p) for p in P], .011, "rusty", 6, .15)
    for k in (.55, .70):
        run(M, [tuple(q(k, a, b)) for a, b in ((-.10, -.10), (.10, -.10), (.10, .10), (-.10, .10), (-.10, -.10))], .006, "rusty", 5)
    # a lump of brick wall still holding together
    q = place((1.05, .30, heap(1.05, .3) + .20), 24, -22, 14)
    g = np.random.default_rng(2)
    for r in range(5):
        for c in range(5):
            if (r, c) in ((4, 0), (4, 1), (4, 4), (3, 0), (0, 4), (3, 4)):
                continue
            p = q((c - 2) * .225 + (.1125 if r % 2 else 0), g.uniform(-.004, .004), (r - 2) * .075)
            box(M, (g3(*p), q.X, q.F, q.Z), (.213 * K, .102 * K, .065 * K), "brick", RT, .005 * K, 1)
    box(M, (g3(*q(.02, -.002, -.03)), q.X, q.F, q.Z), (.80 * K, .088 * K, .27 * K), "concrete", RT, .01 * K, 1)
    scatter(M, 78, on, (.07, .34), ("concrete", "concrete", "brick"), 5)
    bricks_loose(M, 130, on, 7)
    scatter(M, 95, lambda g: on(g, 1.0, .010), (.03, .10), ("concrete", "brick", "concrete"), 9, cuts=1)
    g = np.random.default_rng(77)
    for i in range(70):                                                       # splinters of plaster, tile and slate lying flat
        x, f, z = on(g, .98, .012)
        slabpiece(M, (x, f, z), g.uniform(.06, .24), g.uniform(.05, .16), g.uniform(.008, .022), ("concrete", "white_", "tile_", "wall_p")[int(g.integers(0, 4))], int(g.integers(1e6)), g.uniform(0, 360), g.uniform(-28, 28), g.uniform(-28, 28), int(g.integers(4, 7)))
    for i, (a, b, w, h) in enumerate((((-1.5, .75, .10), (.2, .45, 1.12), .10, .06), ((.5, 1.15, .12), (1.45, -.25, 1.02), .09, .05), ((-1.75, -.2, .16), (-.35, -.95, .75), .12, .05), ((.2, -1.3, .1), (.95, -.35, 1.18), .06, .06))):
        beam(M, a, b, w, h, "wood_f" if abs(b[1] - a[1]) > abs(b[0] - a[0]) else "wood", "box", bev=.006)
    g = np.random.default_rng(31)
    for i in range(12):                                                       # loose steel, bent every way
        x, f, z = on(g, .7, .02)
        a, L = g.uniform(0, 6.28), g.uniform(.4, 1.1)
        d = np.array((math.cos(a), math.sin(a), g.uniform(.1, .9)))
        P = [np.array((x, f, z)) + d * L * k + np.array((g.uniform(-.1, .1), g.uniform(-.1, .1), -.25 * k * k)) * (k > 0) for k in (0, .35, .7, 1)]
        run(M, [tuple(p) for p in P], .008, "rusty", 5, .05)


def lamp_post(M, S):
    """Street lamp: snapped at the foot, head smashed, wires trailing."""
    a, b = np.array((-2.05, -.30, .30)), np.array((1.70, .62, 1.10))
    run(M, [tuple(a), tuple(a + (b - a) * .55 + np.array((0, 0, .06))), tuple(b)], lambda k: .068 - .024 * k, "blue", 16, .8)
    d = (b - a) / np.linalg.norm(b - a)
    ax = at(*d)
    turnpart(M, [(.066, -.04), (.088, -.05), (.10, .02), (.10, .48), (.090, .52), (.068, .54)], tuple(a + d * .10), ax, "blue", 18, caps=(False, False))
    pan(M, S, -1.72, -.115, .375, .11, .30, "enamel", lambda d: (d.groove(np.abs(d.rim - .008 * K), .002 * K, .0008), d.text("L 118", 0, .06 * K, .020 * K, 0, "decal")), .012, bev=.002, spin=-76, yaw=14)
    turnpart(M, [(.135, -.02), (.15, -.01), (.15, .012), (.10, .02), (.07, .03)], tuple(a - d * .02), ax, "rusty", 18)
    g = np.random.default_rng(4)
    for i in range(6):                                                        # torn foot, bolts, cable
        t = i * 1.047
        s = unit(np.cross(ax, Z_)) * math.cos(t) + unit(np.cross(np.cross(ax, Z_), ax)) * math.sin(t)
        p = np.array((s[0], -s[1], s[2]))
        run(M, [tuple(a + p * .115), tuple(a + p * .115 - d * .08), tuple(a + p * (.13 + .05 * g.uniform()) - d * .17)], .011, "rusty", 6, .02)
    run(M, [tuple(a), tuple(a + np.array((-.18, .10, -.06))), tuple(a + np.array((-.30, .32, -.24))), tuple(a + np.array((-.10, .55, -.27)))], .014, "hose", 7, .1)
    # arm and head
    e = b + d * .02
    P = [tuple(b), tuple(b + np.array((.16, .06, .10))), tuple(b + np.array((.34, .22, .04)))]
    run(M, P, .030, "blue", 12, .1)
    h = b + np.array((.40, .30, -.02))
    q = place(tuple(h), -48, -12, 9)
    L = Limb([(0, g3(*q(0, -.30, .02)), .045 * K, .040 * K, .040 * K, 2.4), (.25, g3(*q(0, -.12, .01)), .105 * K, .052 * K, .045 * K, 2.6), (.70, g3(*q(0, .20, 0)), .125 * K, .050 * K, .030 * K, 2.8), (1.0, g3(*q(0, .42, -.02)), .070 * K, .030 * K, .020 * K, 2.4)], front=tuple(q.Z))
    solid(M, L, 0, 1, 12, "enamel", RT, 24)
    box(M, (g3(*q(0, .13, -.035)), q.X, q.F, q.Z), (.17 * K, .36 * K, .030 * K), "steel", RT, .008 * K, 2)
    box(M, (g3(*q(0, .13, -.050)), q.X, q.F, q.Z), (.14 * K, .32 * K, .012 * K), "lampglass", RT, .004 * K, 1)
    for k in (-.08, .02, .12, .22, .32):
        box(M, (g3(*q(0, k, -.058)), q.X, q.F, q.Z), (.12 * K, .030 * K, .010 * K), "steel", RT, .002 * K, 1)
    for i in range(3):
        run(M, [tuple(q(.02 * i, .40, -.02)), tuple(q(.05 * i - .03, .52, -.06)), tuple(q(.08 * i - .05, .56 + .05 * i, -.17))], .005, ("red_", "hose", "yellow_")[i], 5, .03)
    # window frame thrown on the heap
    q = place((-.25, 1.02, .52), -18, -52, 8)
    for x, z, w, l in ((-.38, 0, .05, .92), (.38, 0, .05, .92), (0, .435, .81, .05), (0, -.435, .81, .05), (0, 0, .03, .86)):
        box(M, (g3(*q(x, 0, z)), q.X, q.F, q.Z), (w * K, .05 * K, l * K), "white_", RT, .005 * K, 1)
    for s in (-1, 1):
        shards(S, 0, .35, 0, .82, 0, 5 + s, .9, .7, ax=(q(-.355 if s < 0 else .02, 0, -.41), *[np.subtract(q(*e), q(0, 0, 0)) for e in ((1, 0, 0), (0, 0, 1))]))


def build_rubble_pile():
    paints = {**CRADLE_PAINT, "white_": ((.50, .48, .42), (.38, .36, .31)), "lampglass": ((.42, .44, .42), (.30, .32, .31))}
    return build_place("Rubble Pile", 2.1, {"rubble_heap": mound, "rubble_lamp": lamp_post}, res=1100, use=("concrete", "brick", "rusty", "soil", "wood", "wood_f"), paints=paints, glass=((.50, .56, .55), .30),
                       paint=((.42, .43, .42), (.33, .34, .33)), second=((.095, .115, .120), (.065, .080, .085)), mark=(.05, .05, .055), dusty=.30, dustcol=(.30, .27, .22), wear=.008, concrete=((.185, .178, .162), (.270, .260, .240), (.085, .078, .068)), dirt=(.052, .044, .035), walls=dict(tile_=((.120, .150, .155), (.085, .110, .115), (.05, .05, .05)), wall_p=((.40, .37, .28), (.33, .30, .23), (.2, .18, .15))), soil=((.105, .090, .072), (.190, .168, .138), (.055, .047, .038)))


if __name__ == "__main__":
    finish(build_rubble_pile(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
