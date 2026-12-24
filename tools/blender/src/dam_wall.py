# ============================================================================
#  DAM WALL  (id: dam_wall)   8 m wide, 10 m tall to the top of the railing
#  Curved in plan and leaning back toward the crest, cast in lifts; spillway
#  with a bent steel grate, water marks, walkway and red warning lights.
#  Sections stand side by side. Bone: root
# ============================================================================
ID = "dam_wall"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
R0, CREST = 34.0, 8.50                                                        # radius in plan, underside of the walkway
OX, O0, O1 = 1.30, 2.45, 4.95                                                 # spillway opening: half width, bottom, top


def lean(z):
    """How far the face stands out at this height."""
    return 2.35 * max(0.0, 1 - z / CREST) ** 1.55


class DamFace:
    """t = height, u = distance along the wall, both on the bench scale; off pushes it out in real metres."""

    def __init__(self, off=0.0):
        self.o = off

    def P(self, t, u):
        z, a = t / K, u / K / R0
        r = R0 + lean(z)
        s = math.atan2(lean(z - .05) - lean(z + .05), .1)
        return g3((r + self.o * math.cos(s)) * math.sin(a), (r + self.o * math.cos(s)) * math.cos(a) - R0, z + self.o * math.sin(s))

    def C(self, t, u):
        return self.P(t, u) + BACK - Z_ * .3

    def N(self, t, u):
        return _normal(self, t, u, .012, .012)


FACE = DamFace()


def on(x, z, off=0.0):
    p = DamFace(off).P(z * K, x * K)
    return p[0] / K, -p[1] / K, p[2] / K


def nose(x, z):
    n = FACE.N(z * K, x * K)
    return n


def lift(x0, x1, z0, z1, words=(), seed=0, under=False):
    """One pour of concrete. Marks are placed in real metres of the whole wall so that streaks run on from lift to lift."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2

    def art(d):
        g = np.random.default_rng(97)                                         # the same water marks for every lift
        shutter(d, [("y", v) for v in np.arange(-.45, .5, .30)], (1.30, .65), 2, 2)
        d.m["tone"] = np.full_like(d.x, d.rng.uniform(.25, .85))
        spots = [(g.uniform(-4, 4), CREST - .05 - g.uniform(0, .3), g.uniform(1.2, 6.5), g.uniform(.03, .20), k) for k in ["stain"] * 26 + ["glow"] * 12 + ["decal"] * 12]
        spots += [(g.uniform(-1.25, 1.25), O0, g.uniform(1.4, 2.5), g.uniform(.05, .22), k) for k in ["stain"] * 9 + ["glow"] * 9 + ["scuff"] * 7]
        spots += [(s * (OX + .04), O1 + .1, 4.4, .10, "stain") for s in (-1, 1)] + [(x, z, 1.7, .05, "run") for x, z in ((-2.9, 5.9), (2.72, 5.9), (-2.9, 3.1), (2.72, 3.1), (.9, O0), (-.6, O0), (.2, O0))]
        for x, z, L, w, k in spots:
            if x0 - .3 < x < x1 + .3 and z > z0 and z - L * 1.05 < z1:
                weep(d, k, [(x - cx, z - cz)], (L, L * 1.02), (w, w * 1.05), {"stain": .85, "glow": 1.0, "decal": .55, "scuff": .9, "run": 1.0}[k])
        n = noise2(d, 1.1)
        low = (d.y / K + cz) - (.55 + .50 * n)
        d.paint("glow", low * K, 1.0, .35 * K)
        d.paint("scuff", (low + .15) * K, .8, .30 * K)
        for t, x, z, h in words:
            if abs(z - cz) < (z1 - z0) / 2 + h and x0 < x < x1:
                d.text(t, (x - cx) * K, (z - cz) * K, h * K, 0, "accent", .20)
        if under:
            d.scorch(0, 0, .5 * K, .4, 0)
    return art


def wall(M, S):
    zs = [0, 1.22, O0, 3.70, O1, 6.15, 7.35, CREST]
    xs = [-3.995, -OX, OX, 3.995]
    words = [("14", -2.65, 5.55, .78), ("BLOCK", -2.65, 6.36, .20)]
    for i in range(3):
        for j in range(7):
            if i == 1 and j in (2, 3):
                continue
            x0, x1, z0, z1 = xs[i] + .004, xs[i + 1] - .004, zs[j] + .004, zs[j + 1] - .004
            plate(M, FACE, (z0 * K, z1 * K), (x0 * K, x1 * K), 0, .08 * K, "concrete", RT, bev=.016 * K, step=.30 * K, lip=.03 * K, art=lift(x0, x1, z0, z1, words, i * 7 + j), seed=i * 7 + j)
    plate(M, DamFace(-.09), (0, CREST * K), (-3.98 * K, -(OX + .02) * K), 0, .02 * K, "concrete", RT, step=.8 * K)              # behind the joints
    plate(M, DamFace(-.09), (0, CREST * K), ((OX + .02) * K, 3.98 * K), 0, .02 * K, "concrete", RT, step=.8 * K)
    for a, b in ((0, O0 - .03), (O1 + .03, CREST)):
        plate(M, DamFace(-.09), (a * K, b * K), (-OX * K, OX * K), 0, .02 * K, "concrete", RT, step=.8 * K)
    for s in (-1, 1):                                                         # ends and back, so that a single section is solid
        pts = [(f, z) for z in np.linspace(0, CREST, 14) for f in (lean(z) - .10,)] + [(-1.6, CREST), (-1.6, 0)]
        x = s * 3.97
        prism(M, pts if s > 0 else pts[::-1], MUZZLE, Z_, .05 * s, (x, 0, 0), "concrete", .01)
        def joint(d):                                                         # the face the next section was cast against: lifts, a water stop, two keys
            shutter(d, [("y", (v - CREST / 2)) for v in (1.22, O0, 3.70, O1, 6.15, 7.35)], (1.1, .8), 4, 6)
            for y in (-1.9, 1.5):
                q = d.box(-.72 * s * K, y * K, .50 * K, 1.5 * K)
                d.sink(q, .012, .020)
                d.paint("glow", q + .02 * K - .10 * K * noise2(d, .3), .5, .05 * K)
            d.groove(np.abs(d.x - .30 * s * K), .012 * K, .006, .8)
            weep(d, "stain", [(d.rng.uniform(-2.0, 1.5), CREST / 2) for _ in range(9)], (.6, 3.4), (.03, .14), .7)
            weep(d, "run", [(d.rng.uniform(-1.4, 1.2), d.rng.uniform(-1, 3)) for _ in range(4)], (.5, 1.6), (.012, .03), .7)
            d.paint("glow", d.y + CREST / 2 * K - .7 * K * noise2(d, 1.1), 1, .4 * K)
        e = lambda k: (lean(k * CREST) - .115) * K
        side = Flat((g3(s * 4.016, 0, CREST / 2), BACK if s > 0 else MUZZLE, Z_, X_ * s))
        plate(M, side, (-CREST / 2 * K, CREST / 2 * K), (-2.2 * K, 1.59 * K) if s > 0 else (-1.59 * K, 2.2 * K), 0, .012 * K, "concrete", RT, bev=.006 * K, step=.45 * K,
              U0=(lambda k: -e(k)) if s > 0 else None, U1=None if s > 0 else e, art=joint, seed=60 + s)
    pan(M, S, 0, -1.6, CREST / 2, 7.95, CREST, "concrete", lambda d: (shutter(d, [("y", v) for v in (-3, -1.8, -.6, .6, 1.8, 3)], (1.3, .8), 6, 5), d.paint("glow", d.y + 2.9 * K - .8 * K * noise2(d, 1.2), 1, .4 * K), weep(d, "stain", [(d.rng.uniform(-3.9, 3.9), 4.2) for _ in range(24)], (1, 6), (.03, .2), .8)), .06, "back", bev=.01, step=1.2)


def spillway(M, S):
    """Tunnel mouth: concrete reveal, dark throat, steel bars with something forced through them."""
    D = 1.45
    f0 = lean(O0)
    for s in (-1, 1):
        rows = [[g3(*on(s * OX, z, -.02)), g3(s * (OX - .10), lean(z) - D, z)] for z in np.linspace(O0, O1, 6)]
        V, F = [p for r in rows for p in r], []
        for i in range(5):
            q = [2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2]
            F.append(q[::-1] if s < 0 else q)
        M.add(V, F, [[(0, 0), (.4, 0), (.4, .15), (0, .15)]] * 5, "concrete", RT)
    for z, up in ((O0, 1), (O1, -1)):
        V = [g3(*on(-OX, z, -.02)), g3(*on(OX, z, -.02)), g3(OX - .1, lean(z) - D, z + (.22 if up > 0 else 0)), g3(-OX + .1, lean(z) - D, z + (.22 if up > 0 else 0))]
        M.add(V, [[0, 1, 2, 3] if up > 0 else [3, 2, 1, 0]], [[(0, 0), (.6, 0), (.6, .4), (0, .4)]], "concrete", RT)
    cube(M, 0, lean(3.7) - D - .15, 3.75, 2.8, .25, 2.9, "dark", .01)
    # frame let into the concrete
    for s in (-1, 1):
        P = [on(s * (OX - .045), z, -.10) for z in np.linspace(O0 + .02, O1 - .02, 6)]
        for a, b in zip(P, P[1:]):
            beam(M, a, b, .12, .09, "rusty", "box")
    for z in (O0 + .05, O1 - .05, 3.28, 4.12):
        P = [on(x, z, -.10 - (.03 if 3 < z < 4.5 else 0)) for x in np.linspace(-OX + .02, OX - .02, 6)]
        for a, b in zip(P, P[1:]):
            beam(M, a, b, .075 if 3 < z < 4.5 else .10, .05, "rusty", "box")
    g = np.random.default_rng(3)
    for i in range(17):
        x = -OX + .15 + (2 * OX - .30) * i / 16
        b = max(0.0, 1 - abs(x - .42) / .42) * 1.0
        zz = np.linspace(O0 + .04, O1 - .04, 9)
        P = [on(x + math.copysign(.17, x - .43) * b * math.exp(-((z - 3.55) / .42) ** 2), z, -.06 + .26 * b * math.exp(-((z - 3.55) / .50) ** 2)) for z in zz]
        if i in (11,):
            P = P[:4]
        run(M, P, .021, "rusty", 8)
    for i in range(26):                                                       # weed and rubbish caught on the bars
        x, z = g.uniform(-1.15, 1.15), g.uniform(2.55, 3.6)
        kelp(M, on(x, z, -.03), g.uniform(.2, .7), g.uniform(.02, .05), i, nose(x, z) * np.array((1, -1, 1)))
    for a, b, r in (((-1.0, 2.62), (.35, 2.95), .035), ((-.4, 2.60), (.95, 2.66), .045), ((.1, 2.7), (1.1, 3.2), .022)):
        p, q = on(*a, .02), on(*b, .04)
        run(M, [p, tuple((np.array(p) + np.array(q)) / 2 + np.array((0, .06, .05))), q], lambda k, r=r: r * (1 - .45 * k), "wood_f", 8, .3)
    # sill and guide walls that throw the water clear
    P = [on(x, O0 - .10, .16) for x in np.linspace(-OX - .15, OX + .15, 7)]
    for a, b in zip(P, P[1:]):
        beam(M, a, b, .42, .20, "concrete", "box", bev=.02)
    for s in (-1, 1):
        zz = np.linspace(.05, O0 - .2, 7)
        P = [on(s * (OX + .06), z, .10) for z in zz]
        for a, b in zip(P, P[1:]):
            beam(M, a, b, .22, .34, "concrete", "box", up=tuple(nose(0, 1.2)), bev=.02)


def fittings(M, S):
    # gauge board: metres painted on enamel plates that follow the face
    for k in range(6):
        z0 = 1.30 + 1.15 * k

        def scale_(d, k=k):
            for i in range(12):
                y = -d.t / 2 + d.t * (i + .5) / 12
                d.paint("decal", d.box((-.055 if i % 2 else -.035) * K, y, (.05 if i % 2 else .09) * K, d.t / 24))
            d.text(str(k + 2), .055 * K, 0, .13 * K, 0, "accent", .22)
            d.bolts(.020 * K, .008 * K)
            flake(d, .24, .3, streaks=4)
            d.paint("run", d.y + d.t * .3, .3, .2 * K)
        plate(M, DamFace(.012), (z0 * K, (z0 + 1.11) * K), (3.32 * K, 3.60 * K), 0, .012 * K, "white_", RT, bev=.003 * K, step=.3 * K, lip=.01 * K, art=scale_, seed=70 + k)
    # climbing irons with a safety rail, drains, cable run with its boxes
    for i in range(24):
        z = .45 + .335 * i
        a = [on(-3.55 + e, z, o) for e, o in ((-.19, -.02), (-.19, .15), (.19, .15), (.19, -.02))]
        run(M, a, .0125, "rusty" if i < 11 else "yellow_", 7, .04)
    run(M, [on(-3.55, z, .20) for z in np.linspace(.4, 8.3, 14)], .012, "steel", 6)
    for x, z in ((-2.9, 6.0), (2.72, 6.0), (-2.9, 3.2), (2.72, 3.2)):
        n = nose(x, z)
        p = on(x, z, -.05)
        turnpart(M, [(.060, 0), (.060, .26), (.048, .26), (.048, .08), (0, .08)], p, unit(n - Z_ * .15), "rusty", 16, caps=(False, False))
        flange(M, on(x, z, .012), n, .062, "rusty", .02, 6, seg=16)
    run(M, [on(1.72, z, .045) for z in np.linspace(8.4, 5.2, 9)], .026, "enamel", 9)
    run(M, [on(1.72, 5.2, .045), on(1.72, 5.12, .045), on(1.60, 5.05, .045), on(.98, 5.05, .045)], .026, "enamel", 9, .08)
    for z in (8.0, 7.2, 6.4, 5.6):
        n = nose(1.72, z)
        c = on(1.72, z, .035)
        box(M, (g3(*c), X_, unit(np.cross(X_, n)), n), (.14 * K, .035 * K, .060 * K), "steel", RT, .004 * K, 1)
    c = on(.78, 5.10, .09)
    pan(M, S, c[0], c[1] - .06, c[2] + .03, .40, .30, "blue", lambda d: (skin(.4)(d), flake(d, .2, .2), d.text("SLUICE 2", 0, .06 * K, .045 * K, 0, "decal"), d.vents(0, -.06 * K, .2 * K, .06 * K, 4)), .13, bev=.012, step=.4)
    # flood lamp and siren over the opening
    for x in (-.95, .15):
        p = on(x, 5.35, .28)
        q = on(x, 5.60, .0)
        run(M, [q, tuple(np.array(on(x, 5.60, .16))), p], .018, "steel", 7, .05)
        flood(M, S, p, unit(vec(0, -.45, -1)), .10, "gun", "warm", seg=16)
    p = on(-.42, 5.55, .10)
    turnpart(M, [(.05, 0), (.06, .05), (.055, .12), (.09, .20), (.15, .30), (.155, .31), (.14, .30), (.05, .16), (0, .15)], p, unit(nose(0, 5.5) - Z_ * .2), "yellow_", 20, caps=(False, False))
    # warning signs
    for x, z, w, h, t in ((2.45, 1.85, .95, .62, ("SUDDEN", "WATER", "KEEP OUT")), (-2.15, 1.75, .70, .50, ("DEEP", "WATER"))):
        n = nose(x, z)
        r = unit(np.cross(Z_, n))
        face(M, S, g3(*on(x, z, .03)), r, np.cross(n, r), w * K, h * K, "yellow_", lambda d, t=t: (d.groove(np.abs(d.rim - .022 * K), .005 * K, .0008), d.paint("decal", np.abs(d.rim - .022 * K) - .005 * K), warn(d, -d.w * .30 / K, 0, .13, "decal"), [d.text(q, d.w * .14, ((len(t) - 1) / 2 - i) * .145 * K, .088 * K, 0, "decal", .2) for i, q in enumerate(t)], d.bolts(.04 * K, .012 * K), flake(d, .28, .25, streaks=5)), .010 * K, 0, .03 * K, RT, .003 * K, .3 * K, .01 * K, False)
    # moss and ferns in the joints, stones at the foot
    g = np.random.default_rng(8)
    P, N = [], []
    for i in range(46):
        x = g.uniform(-3.8, 3.8)
        z = float(g.choice([1.22, O0, 3.70, O1, 6.15]))
        if abs(x) < OX + .1 and O0 < z < O1:
            continue
        for _ in range(int(g.integers(4, 11))):
            P.append(on(x + g.normal(0, .07), z + g.normal(0, .035), .03 + abs(g.normal(0, .03))))
            n = nose(x, z)
            N.append((n[0] + g.normal(0, .5), n[1], n[2] + g.uniform(0, .8)))
    leaves(M, P, N, (.05, .12), 8)
    foot = lambda x: lean(0) - x * x / 2 / R0
    scatter(M, 70, lambda g: (lambda x: (x, foot(x) + abs(g.normal(0, .28)) + .05, .02))(g.uniform(-3.9, 3.9)), (.08, .55), ("rock", "rock", "concrete"), 4)


def crest(M, S):
    def deck(d):
        shutter(d, [("x", v) for v in (-2.67, 0, 2.67)], None, 2, 4)
        d.paint("scuff", blotch(d, -1.4 * K, 0, .6 * K, .8), .95, .08 * K)
        d.paint("scuff", blotch(d, 2.2 * K, .3 * K, .4 * K, .8), .95, .08 * K)
        weep(d, "stain", [(d.rng.uniform(-3.9, 3.9), 1.0) for _ in range(10)], (.5, 1.5), (.03, .1), .6)
    pts = [(-1.75, 0), (.42, 0), (.46, .05), (.46, .30), (.30, .30), (.30, .34), (-1.60, .34), (-1.60, .30), (-1.75, .30)]
    for i in range(4):                                                        # walkway in four pieces that follow the curve
        x = -3 + 2 * i
        a = x / R0
        q = place((R0 * math.sin(a), R0 * math.cos(a) - R0, CREST), math.degrees(-a))
        o = q(.997, 0, 0)
        prism(M, pts, q.F, Z_, 1.994, o, "concrete", .020, 2)
        pan(M, S, *q(0, -.65, .34), 1.98, 1.86, "concrete", lambda d: (shutter(d, [], None, 1, 2), d.paint("scuff", blotch(d, d.rng.uniform(-.6, .6) * K, 0, .4 * K, .8), .9, .08 * K)), .012, "up", bev=.004, step=.8, yaw=math.degrees(-a))
        for e in (-.5, .5):                                                   # corbels underneath
            prism(M, [(-.24, .16), (-.24, -.30), (.20, .10), (.24, .16)][::-1], q.F, Z_, -.24, q(e + .12, .02, -.16), "concrete", .014)
    arc = lambda x, f: ((R0 + f) * math.sin(x / R0), (R0 + f) * math.cos(x / R0) - R0, CREST + .32)
    for f in (.34, -1.66):
        handrail(M, [arc(x, f) for x in np.linspace(-3.93, 3.93, 7)], 1.16, "rusty" if f < 0 else "yellow_", 1.32, .024, (.36, .68), None)
        P = [arc(x, f) for x in np.linspace(-3.93, 3.93, 7)]
        for a, b in zip(P, P[1:]):
            a, b = np.array(a) + np.array((0, 0, .09)), np.array(b) + np.array((0, 0, .09))
            beam(M, tuple(a), tuple(b), .010, .13, "steel", "box")
    for x in (-3.93, 0, 3.93):                                                # red lights on posts
        p = np.array(arc(x * .985, .34)) + np.array((0, 0, 1.16))
        turnpart(M, [(.055, 0), (.060, .02), (.060, .05), (.048, .06)], tuple(p), Z_, "gun", 18)
        turnpart(M, [(.046, .055), (.050, .10), (.046, .16), (.028, .195), (0, .205)], tuple(p), Z_, "red", 18, caps=(False, False))
        for a in range(4):
            c, s = math.cos(a * 1.571 + .78) * .058, math.sin(a * 1.571 + .78) * .058
            run(M, [tuple(p + np.array((c, s, .05))), tuple(p + np.array((c, s, .17))), tuple(p + np.array((c * .3, s * .3, .225)))], .005, "steel", 5, .03)
    # cabinet with the gate motor
    x = 2.55
    q = place(arc(x, -1.10), math.degrees(-x / R0))
    box(M, (g3(*q(0, 0, .52)), q.X, q.F, q.Z), (.86 * K, .52 * K, 1.02 * K), "enamel", RT, .02 * K, 2)
    pan(M, S, *q(0, .262, .54), .74, .86, "enamel", lambda d: (skin(.5)(d), d.text("GATE 2", 0, .30 * K, .075 * K, 0, "decal"), d.vents(0, -.25 * K, .44 * K, .16 * K, 6), warn(d, 0, .08, .09, "accent"), flake(d, .22, .25)), .012, bev=.004, step=.4, yaw=math.degrees(-x / R0))
    cube(M, *q(0, 0, 1.05), .94, .60, .04, "rusty", .01, 1, math.degrees(-x / R0), 3)
    turnpart(M, [(.17, -.012), (.185, 0), (.17, .012)], q(-.62, 0, .85), unit(-q.X), "red_", 24, caps=(False, False))
    for a in range(3):
        d = q.F * math.cos(a * 2.094) + Z_ * math.sin(a * 2.094)
        c = g3(*q(-.62, 0, .85)) / K
        e = c + d * .175
        run(M, [(c[0], -c[1], c[2]), (e[0], -e[1], e[2])], .012, "red_", 7)
    run(M, [q(-.42, 0, .85), q(-.66, 0, .85)], .022, "steel", 10)
    run(M, [q(.2, .2, .03), q(.2, .45, .03), q(-.6, 1.30, .03), q(-.82, 1.42, .0), q(-.82, 1.50, -.2)], .022, "hose", 8, .1)


def build_dam_wall():
    paints = {**CRADLE_PAINT, "white_": ((.60, .59, .54), (.48, .47, .42)), "spare_": ((.3, .3, .3), (.2, .2, .2))}
    return build_place("Dam Wall", 5.0, {"dam_face": wall, "dam_fittings": lambda M, S: (spillway(M, S), fittings(M, S), crest(M, S))}, res=1500, use=("concrete", "rusty", "rock", "leaf", "wood_f"), paints=paints,
                       paint=((.36, .39, .38), (.28, .31, .30)), second=((.070, .110, .125), (.048, .078, .090)), mark=(.52, .52, .48), accent=((.055, .060, .062), (.045, .050, .052)),
                       algae=((.034, .056, .018), (.078, .100, .030)), concrete=((.205, .203, .190), (.300, .296, .278), (.095, .092, .082)), rock=((.075, .073, .070), (.150, .145, .138), (.035, .034, .032)), dirt=(.045, .042, .034), leaf=((.035, .070, .016), (.085, .135, .035)), wear=.010)


if __name__ == "__main__":
    finish(build_dam_wall(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
