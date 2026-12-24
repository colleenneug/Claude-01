# ============================================================================
#  BOSS ARENA FLOOR  (id: arena_floor)   20 m across, at the bottom of the cave
#  A round platform of split rock with alien metal grown through it: a dais of
#  glyph rings, eight channels of light, and a crown of eight hooked pylons, one
#  of them snapped off. The expedition's wrecked gear lies where it was thrown.
#  Bones: root, dais_ring (turns)
# ============================================================================
# needs: cyber
# needs: stone
# needs: cars
ID = "arena_floor"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
FLOOR = 1.0
N8 = 8
LOST = 5                                                                      # the pylon that broke


def on_disc(r, a, z=FLOOR):
    return r * math.sin(rad(a)), r * math.cos(rad(a)), z


class Disc:
    """t = distance from the middle, u = degrees round (0 = front); tilt: how one slab has settled."""

    def __init__(self, z=FLOOR, c=(0, 0), dz=0.0, tx=0.0, tf=0.0):
        self.v = (z, c, dz, tx, tf)

    def P(self, t, u):
        z, c, dz, tx, tf = self.v
        x, f = t * math.sin(rad(u)), t * math.cos(rad(u))
        return g3(x, f, z + dz + tx * (x - c[0]) + tf * (f - c[1]))

    def C(self, t, u):
        return self.P(t, u) - Z_ * K

    def N(self, t, u):
        return Z_


def split_rock(cracks, seed, glow=.35):
    """Face of a slab: bedding, spalls, cracks running in from its edges, some with light at the bottom."""
    def art(d):
        g = d.rng.uniform
        n = noise2(d, .9)
        d.m["height"] = d.m.get("height", 0)
        for _ in range(cracks):
            x, y, a = g(-.45, .45) * d.w, g(-.45, .45) * d.t, g(0, 6.28)
            pts = [(x, y)]
            for _ in range(int(g(6, 14))):
                a += d.rng.normal(0, .42)
                x, y = x + .16 * K * math.cos(a), y + .16 * K * math.sin(a)
                pts.append((x, y))
            q = d.path(pts)
            w = g(.010, .024) * K
            d.sink(q - w, .010, w * .8)
            d.paint("cut", q - w * .8, .95, w * .5)
            if g(0, 1) < glow:
                d.paint("glow", q - w * .45, 1.0, w * .4)
        for _ in range(3):                                                    # shallow flakes broken off
            q = blotch(d, g(-.5, .5) * d.w, g(-.5, .5) * d.t, g(.14, .42) * K, 1.0)
            d.sink(q, .006, .02 * K)
        d.scorch(g(-.3, .3) * d.w, g(-.3, .3) * d.t, g(.3, .8) * K, .55, 0)
        d.dents(24, r=(.01 * K, .05 * K), depth=.003)
    return art


def floor_(M, S):
    g = np.random.default_rng(12)
    rings = [(3.30, 5.05, 11), (5.05, 7.05, 15), (7.05, 9.95, 19)]
    wob = lambda r, a: r + (.16 * math.sin(rad(a * 5) + r) + .11 * math.sin(rad(a * 11) + 2 * r)) * (0 if r < 3.4 else 1) + (.30 * math.sin(rad(a * 7)) * math.sin(rad(a * 3 + 40)) if r > 9 else 0)
    for k, (r0, r1, n) in enumerate(rings):
        cut = np.cumsum(g.uniform(.72, 1.28, n))
        cut = cut / cut[-1] * 360 + 13 * k
        sk = g.uniform(-3.2, 3.2, n)
        for i in range(n):
            a0, a1, s0, s1 = cut[i - 1] - (360 if i == 0 else 0), cut[i], sk[i - 1], sk[i]
            am = (a0 + a1) / 2
            if k == 2 and i in (4, 11):                                       # slabs that fell away
                continue
            gap = .035
            cr, cf, _ = on_disc((r0 + r1) / 2, am)
            lost = k == 2 and i in (3, 12)
            s = Disc(FLOOR, (cr, cf), g.normal(0, .028) - (.16 if lost else 0), g.normal(0, .006) + (.05 if lost else 0), g.normal(0, .006))
            ga = lambda r: math.degrees(gap / r)
            q = np.linspace(0, 1, 9)
            plate(M, s, (r0, r1), (a0, a1), -.42 * K, .42 * K, "rock", RT, bev=.030 * K, step=.52 * K, lip=.05 * K, seed=100 * k + i, eb=q[1:-1],
                  T0=[(b, wob(r0, a0 + (a1 - a0) * b) + gap) for b in q], T1=[(b, wob(r1, a0 + (a1 - a0) * b) - gap) for b in q],
                  U0=[(b, a0 + s0 * b + ga(r0 + (r1 - r0) * b) + (0, 1.1, -.9, .5, 0)[j]) for j, b in enumerate((0, .3, .55, .8, 1))], U1=[(b, a1 + s1 * b - ga(r0 + (r1 - r0) * b) + (0, 1.1, -.9, .5, 0)[j]) for j, b in enumerate((0, .3, .55, .8, 1))],
                  h=lambda a, b, i=i, k=k: .022 * K * math.sin(a * 9 + i) * math.cos(b * 11 + k), art=split_rock(3 + (k == 2), 0, .45 if k < 2 else .2))
    # what shows between the slabs
    turnpart(M, [(9.6, FLOOR - .34), (3.0, FLOOR - .20), (0, FLOOR - .20)], (0, 0, 0), Z_, "deep", 64, caps=(False, False))
    # the rock it stands on
    L = 2 * math.pi * 9.7
    strata(M, lambda a, o, z: ((9.62 + o) * math.sin(a / 9.7), (9.62 + o) * math.cos(a / 9.7), z), L, [0, .24, .47, .72], "rock", lambda a, z: (.62 - .7 * z) + .35 * math.sin(a * .31) * math.sin(a * .77), 1.6, (.6, 2.0), .14, .06, .2, lambda a: 0, .10, 21, cell=.55, ends=False)
    talus(M, 70, lambda g: (lambda a, r: on_disc(r, a, .10))(g.uniform(0, 360), g.uniform(9.9, 10.7)), (.08, .60), seed=9)
    talus(M, 55, lambda g: (lambda a, r: on_disc(r, a, FLOOR + .05))(g.uniform(0, 360), g.uniform(4.2, 9.4)), (.03, .20), seed=10)
    for i, (a, r, s) in enumerate(((62, 9.0, 1.0), (201, 8.9, 1.25), (208, 8.0, .6), (338, 9.2, .8), (118, 9.3, .7), (285, 7.6, .55))):
        boulder(M, on_disc(r, a, FLOOR + s * .22), s, 60 + i)


def metal(M, S):
    """The dais and the channels that feed the pylons."""
    r = lambda pr, m, seg=72, b=RT: turnpart(M, pr, (0, 0, 0), Z_, m, seg, b, caps=(False, False))
    F = FLOOR
    r([(3.30, F - .30), (3.30, F + .02), (3.24, F + .07), (3.06, F + .07), (3.02, F + .03)], "xsteel")
    for i in range(16):                                                       # first tier
        a = 22.5 * i
        plate(M, Disc(F + .02), (2.12, 3.02), (a + .5, a + 22.0), 0, .10 * K, "shell" if i % 2 else "deep", RT, bev=.02 * K, step=.30 * K, lip=.03 * K, seed=i, h=lambda q, b: .05 * K * (1 - q) ** 2,
              art=art_shell(.030, .010, .05, songs=[dict(pts=[(-.6, -.2), (0, .25), (.6, -.2)], lines=5, gap=.022, notes=7, lit=2, fan=.6)] if i % 2 else (), lit=[] if i % 2 else [[(0, -.65), (0, .65)], [(-.35, -.3), (0, .1), (.35, -.3)]]))
    r([(2.12, F), (2.12, F + .19), (2.07, F + .23), (1.96, F + .23), (1.92, F + .18), (1.92, F)], "bronze")
    r([(1.90, F + .09), (1.70, F + .09)], "plasma")
    for i in range(12):                                                       # ring of glyph blocks that turns
        a = 30 * i
        plate(M, Disc(F + .10), (1.10, 1.72), (a + 1.2, a + 28.8), 0, .17 * K, "xsteel" if i % 3 == 0 else "shell", "dais_ring", bev=.018 * K, step=.22 * K, lip=.03 * K, seed=40 + i, U0=[(0, a + 1.8), (1, a + 1.0)], U1=[(0, a + 28.2), (1, a + 29.0)],
              art=art_shell(.022, .008, lit=[[(-.45, -.4), (-.1, .3), (.45, .1)], [(-.2, -.5), (.35, -.35)]] if i % 3 else [[(-.5, 0), (.5, 0)]]))
    r([(1.08, F), (1.08, F + .34), (1.02, F + .40), (.80, F + .40), (.72, F + .32), (.70, F + .12)], "bronze", 48)
    r([(.70, F + .16), (.40, F + .10), (0, F + .07)], "plasma", 40)
    for i in range(8):                                                        # teeth round the well
        a = 45 * i + 22.5
        p = lambda k, z: tuple(g3(*on_disc(k, a, F + z)))
        horn(M, [(0, p(.95, .30), .05 * K, .13 * K, .13 * K), (.5, p(.90, .72), .04 * K, .10 * K, .10 * K), (1, p(.52, .98), .004 * K, .010 * K, .010 * K)], "xsteel", RT, 10, 10, front=tuple(-unit(vec(math.sin(rad(a)), -math.cos(rad(a)), 0))))
    for i in range(N8):                                                       # channels
        a = 45 * i
        q = place(on_disc(0, 0, F), -a)
        segs = np.linspace(3.32, 7.75, 5)
        for k, (b0, b1) in enumerate(zip(segs, segs[1:])):
            for s in (-1, 1):
                fr = Flat((g3(*q(s * .245, (b0 + b1) / 2, .02)), q.X * s, q.F * s, Z_))
                plate(M, fr, (-(b1 - b0) / 2 * K + .012 * K, (b1 - b0) / 2 * K - .012 * K), (-.115 * K, .125 * K), -.10 * K, .17 * K, "xsteel" if k % 2 else "shell", RT, bev=.014 * K, step=.8 * K, lip=.02 * K, seed=300 + i * 12 + k * 2 + s, h=lambda y, x: .035 * K * (1 - x), art=art_shell(.016, .006, slots=[(0, 0, .10, .16, 3, 0)] if k % 2 else (), lit=()))
        broken = i == LOST
        grid_tube(M, rings_along([g3(*q(0, b, .015)) for b in np.linspace(3.2, 6.2 if broken else 8.0, 12)], lambda j: [(x * K, z * K) for x, z in ((-.125, 0), (0, .035), (.125, 0), (0, -.05))]), "plasma", RT)
    for i in range(7):                                                        # metal that crept over the rock from the dais
        a = 45 * i + 22.5 + 6 * math.sin(i * 2.3)
        s = Strand([(*on_disc(2.9, a, F + .06), .20), (*on_disc(3.9, a + 4, F + .12), .17), (*on_disc(5.0, a - 2, F + .10), .12), (*on_disc(6.1, a + 3, F + .03), .05)], front=(0, 0, 1), flat=(1, 1, .7), n=14)
        core_of(M, s, seg=12)
        armour(M, s, .44, seed=20 + i, span=84, th=.03, lift=.04, ridge=.06, songs=.5, lit=.4)
        grip(M, s, (.25, .50, .75), 2.6, lambda x, f, z: (x, f, F + .01), seed=i)


def pylon(M, a, seed, broken=False):
    """Hooked tusk of armour, split down its inner side with light in the split, crystal at the tip."""
    out = np.array((math.sin(rad(a)), math.cos(rad(a)), 0))
    c = out * 8.65 + (0, 0, FLOOR)
    P = [(0, -.25, .60), (.12, .55, .56), (.30, 1.6, .47), (.36, 2.8, .39), (.18, 4.0, .30), (-.34, 5.1, .20), (-.95, 5.75, .085)]
    full = [(*(c + out * o + (0, 0, z)), r) for o, z, r in P]
    pts = full if not broken else full[:3] + [(*(c + out * .37 + (0, 0, 2.15)), .43)]
    s = Strand(pts, front=tuple(out), flat=(.72, 1.0, .75), n=26 if not broken else 14)
    core_of(M, s, seg=18, n=30 if not broken else 14)
    armour(M, s, .70, seed=seed, span=118, th=.050, lift=.075, ridge=.13, thorns=2, songs=.7, lit=.7, step=.36, t=(0, .97 if not broken else .86))
    n = 7 if not broken else 3                                                # ribs that close over the light on the inner side
    solid(M, s, .04, .90 if not broken else .80, 24, "plasma", RT, 8, u=(158, 202), off=.012 * K, ends=(False, False))
    for i in range(n):
        for side in (-1, 1):
            t = .08 + (.80 if not broken else .62) * i / (n - 1)
            r = s.r(t) * K
            p0, p1, p2 = s.P(t, side * 112), s.P(t + .035, side * 148), s.P(t + .055, side * 176)
            m0, m1 = unit(p0 - s.C(t, 0)), unit(p1 - s.C(t + .035, 0))
            horn(M, [(0, tuple(p0), .10 * r, .17 * r, .17 * r), (.5, tuple(p1 + m1 * .10 * r), .08 * r, .13 * r, .13 * r), (1, tuple(p2 + unit(p2 - s.C(t + .055, 0)) * .07 * r), .010 * r, .020 * r, .020 * r)], "xsteel", RT, 8, 9)
    if not broken:
        tip, d = np.array(full[-1][:3]), unit(vec(*(np.array(full[-1][:3]) - np.array(full[-2][:3]))) * np.array((1, -1, 1)))
        for i in range(4):
            dd = d + unit(vec(math.sin(i * 1.7), math.cos(i * 1.7), .4)) * (.30 if i else 0)
            shard(M, g3(*tip), dd, (.75 if i == 0 else .38) * K, (.10 if i == 0 else .055) * K, seed * 7 + i)
    grip(M, s, (.03, .07), 2.3, lambda x, f, z: (x, f, FLOOR + .01), seed=seed, u=70, high=.35)
    return full


def pylons(M, S):
    for i in range(N8):
        pylon(M, 45 * i, 500 + i, i == LOST)
    # the broken one: its upper half fell across the rim
    a = 45 * LOST + 9
    out, side = np.array((math.sin(rad(a)), math.cos(rad(a)), 0)), np.array((math.cos(rad(a)), -math.sin(rad(a)), 0))
    b = out * 7.6 + side * 1.4 + (0, 0, FLOOR)
    P = [(*(b + (0, 0, .36)), .40), (*(b - out * .8 + side * .5 + (0, 0, .34)), .37), (*(b - out * 1.7 + side * 1.2 + (0, 0, .28)), .28), (*(b - out * 2.3 + side * 2.0 + (0, 0, .24)), .19), (*(b - out * 2.5 + side * 2.7 + (0, 0, .32)), .08)]
    s = Strand(P, front=(.2, .1, 1), flat=(.8, 1, .75), n=18)
    core_of(M, s, seg=16)
    armour(M, s, .60, seed=77, span=118, th=.05, lift=.07, ridge=.12, thorns=2, songs=.6, lit=0, step=.20, light=None)
    g = np.random.default_rng(6)
    for i in range(14):
        p = b + side * g.normal(-.6, .5) + out * g.normal(.2, .5)
        brokenpiece(M, (p[0], p[1], FLOOR + .10), (g.uniform(.12, .42), g.uniform(.10, .3), g.uniform(.05, .2)), "shell" if i % 3 else "crystal", g, g.uniform(0, 360), g.uniform(-20, 20), g.uniform(-20, 20))
    for i, (a, r, n) in enumerate(((24, 9.1, .8), (70, 9.3, .6), (157, 9.2, .9), (248, 9.2, .7), (293, 9.0, .75), (336, 8.6, .5))):
        cluster(M, on_disc(r, a, FLOOR - .02), (math.sin(rad(a)) * .3, math.cos(rad(a)) * .3, 1), 6, n, 600 + i, spread=.5)


def wreckage(M, S):
    """What was left of the camp."""
    F = FLOOR
    # floodlight mast, torn down across the slabs
    a, b = np.array((-6.6, 3.3, F + .28)), np.array((-3.3, 5.6, F + .16))
    d = (b - a) / np.linalg.norm(b - a)
    e = np.array((-d[1], d[0], 0))
    w = .15
    C = [e * w + (0, 0, w), -e * w + (0, 0, w), -e * w - (0, 0, w), e * w - (0, 0, w)]
    for c in C:
        run(M, [tuple(a + c), tuple(a + (b - a) * .55 + c + (0, 0, .05)), tuple(b + c)], .022, "yellow_", 7, .1)
    for i in range(12):
        p, q = a + (b - a) * i / 12, a + (b - a) * (i + 1) / 12
        for k in range(4):
            run(M, [tuple(p + C[k]), tuple(q + C[(k + 1) % 4])], .010, "yellow_", 5)
    pl = place(tuple(a + (0, 0, -.1)), math.degrees(math.atan2(d[1], d[0])))
    box(M, (g3(*pl(-.28, 0, .10)), pl.X, pl.F, pl.Z), (.05 * K, .90 * K, .70 * K), "steel", RT, .008 * K, 1)
    for i, (o, on) in enumerate(((-.36, 0), (-.12, 1), (.16, 0), (.42, 1))):
        p = b + d * .20 + e * o + (0, 0, .10 + .05 * (i % 2))
        flood(M, S, tuple(p), (d[0] + e[0] * .3 * (i - 1.5), -(d[1] + e[1] * .3 * (i - 1.5)), .10 - .1 * i), .16, "gun", "white" if on else "dark")
    run(M, [tuple(b + e * .6), tuple(b - e * .7)], .022, "steel", 7)
    run(M, [tuple(a), (-6.9, 2.2, F + .05), (-6.2, 1.2, F + .06), (-7.0, .2, F + .05), (-6.4, -.8, F + .10)], .020, "hose", 7, .4)
    # generator, side panel gone
    g_ = place((-6.3, -1.35, F + .06), 64, 0, 4)
    bx = lambda c, s, m, bv=.012: box(M, (g3(*g_(*c)), g_.X, g_.F, g_.Z), tuple(v * K for v in s), m, RT, bv * K, 1)
    bx((0, 0, .06), (1.60, .80, .10), "gun")
    for x in (-.74, .74):
        for f in (-.34, .34):
            bx((x, f, .50), (.06, .06, .80), "yellow_")
    bx((0, 0, .92), (1.58, .78, .06), "yellow_")
    bx((0, -.37, .50), (1.44, .03, .78), "yellow_")
    bx((-.30, 0, .38), (.62, .48, .46), "gun")
    for i in range(7):
        bx((-.54 + .08 * i, 0, .64), (.022, .44, .10), "steel", .003)
    turnpart(M, [(0, -.26), (.22, -.26), (.24, -.22), (.24, .22), (.22, .26), (0, .26)], g_(.36, 0, .40), g_.X, "blue", 20)
    for i in range(5):
        run(M, [g_(-.45 + .16 * i, .26, .30), g_(-.42 + .16 * i, .42 + .06 * (i % 3), .22), g_(-.36 + .2 * i, .55 + .08 * i, -.02)], .013, ("red_", "hose", "yellow_")[i % 3], 6, .05)
    run(M, [g_(-.5, -.1, .95), g_(-.5, -.1, 1.20), g_(-.62, -.1, 1.30)], .035, "rusty", 10, .05)
    q = place((-5.35, -2.3, F + .14), 20, 12, 7)
    box(M, (g3(*q(0, 0, 0)), q.X, q.F, q.Z), (1.40 * K, .74 * K, .03 * K), "yellow_", RT, .008 * K, 1)
    # trailer on its side
    t = place((6.35, 2.05, F + .80), -38, 0, 78)
    tx = lambda c, s, m, bv=.012: box(M, (g3(*t(*c)), t.X, t.F, t.Z), tuple(v * K for v in s), m, RT, bv * K, 1)
    tx((0, 0, 0), (1.40, 2.20, .06), "enamel")
    for s in (-1, 1):
        tx((s * .70, 0, .17), (.04, 2.20, .32), "enamel")
        tx((0, s * 1.10, .17), (1.40, .04, .32), "enamel")
    tx((0, 0, -.09), (.10, 2.2, .10), "gun")
    run(M, [t(-.86, -.1, -.16), t(.86, -.1, -.16)], .035, "steel", 10)
    run(M, [t(-.4, 1.1, -.06), t(0, 1.9, -.06), t(.4, 1.1, -.06)], .03, "steel", 8, .05)
    run(M, [t(0, 1.85, -.06), t(0, 2.35, -.04)], .035, "steel", 8)
    for s in (-1, 1):
        for r, wd, m in ((.33, .20, "hose"), (.19, .21, "steel")):
            turnpart(M, [(r * .55, -wd / 2), (r * .92, -wd / 2), (r, -wd * .32), (r, wd * .32), (r * .92, wd / 2), (r * .55, wd / 2)] if m == "hose" else [(0, -wd * .3), (r * .5, -wd * .3), (r * .95, -wd / 2), (r, -wd * .45), (r, wd * .45), (r * .95, wd / 2), (r * .5, wd * .3), (0, wd * .3)], t(s * .92, -.1, -.16), t.X, m, 28, caps=(m != "hose",) * 2)
    # crates and drums thrown about
    crate(M, S, (4.75, 3.55, F + .05), .95, .60, .52, 28, "enamel", [("DRILL BITS", 0, .06, .075)], "yellow_")
    crate(M, S, (3.9, 4.4, F + .04), .70, .50, .42, -40, "wood", [("EREBUS DIG", 0, 0, .070)])
    crate(M, S, (-1.4, 7.1, F + .04), .80, .50, .42, 74, "wood", [("SAMPLES", 0, 0, .070)])
    crate(M, S, (1.9, -6.2, F + .05), .95, .60, .52, 160, "enamel", [("MEDICAL", 0, .06, .075)], "white_")
    for i, (x, f, y) in enumerate(((5.2, 4.65, 20), (2.55, 6.6, 100), (-3.2, -6.1, 55))):
        ax = vec(math.cos(rad(y)), math.sin(rad(y)), 0)
        turnpart(M, [(0, 0), (.27, 0), (.285, .02), (.285, .28), (.297, .295), (.285, .31), (.285, .58), (.297, .595), (.285, .61), (.285, .86), (.27, .88), (.24, .87), (0, .87)], (x, f, F + .30), ax, ("red_", "enamel", "blue")[i], 24)
    tripod_lamp(M, S, (6.2, -2.9, F + .04), (-1, .55, .15), 1.7, heads=2)
    for i, (x, f, y, tip) in enumerate(((3.1, 3.7, 20, 10), (-4.4, 3.4, 130, 160), (-2.0, -5.0, 260, 5), (5.4, -.7, 80, 12))):
        hardhat(M, (x, f, F + (.05 if tip < 90 else .20)), y, "yellow_" if i % 2 else "white_", tip)
    coil(M, (-4.9, -3.4, F + .06), .30, .022, 5, "yellow_")
    for i in range(10):                                                       # planks
        g = np.random.default_rng(80 + i)
        a0, r0 = g.uniform(0, 360), g.uniform(4.6, 8.6)
        x, f, _ = on_disc(r0, a0)
        cube(M, x, f, F + .07, g.uniform(.6, 1.7), .19, .038, "wood", .006, yaw=g.uniform(0, 180), pitch=g.uniform(-3, 3), roll=g.uniform(-3, 3))


def build_arena_floor():
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("dais_ring", RT, (0, 0, FLOOR), (0, 0, FLOOR + 1))]
    R = build_place("Boss Arena Floor", 10.6, {"arena_rock": floor_, "arena_metal": metal, "arena_pylons": pylons, "arena_wreck": wreckage}, bones, res=560, use=("rock", "wood", "rusty"),
                    paints={"yellow_": ((.52, .33, .045), (.40, .24, .03)), "white_": ((.62, .61, .57), (.50, .49, .45)), "red_": ((.40, .060, .035), (.30, .040, .025)), "sp_": ((.3, .3, .3), (.2, .2, .2))},
                    alien=dict(glow=MAGENTA_, core=(1.0, .62, .86), fire=((.060, .001, .030), MAGENTA_, (1.0, .50, .78)), gem=((.018, .006, .032), (.090, .026, .130), (.400, .170, .500), .18), gemscale=.8, shell=((.019, .017, .032), (.060, .054, .090)), deep=((.0085, .0078, .0128), (.027, .024, .038)), bronze=((.135, .055, .105), (.300, .145, .240)), oil=(.080, .020, .110), scale=.5),
                    glow=MAGENTA_, rock=((.050, .046, .052), (.112, .103, .108), (.023, .021, .026)), strata=.5, dusty=.30, dustcol=(.150, .135, .122), paint=((.075, .150, .105), (.055, .110, .078)))
    R["power"] = {"arena_metal": 2.8, "arena_pylons": 2.8}                       # bright, but the runes and veins stay readable
    return R


if __name__ == "__main__":
    finish(build_arena_floor(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
