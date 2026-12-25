# ============================================================================
#  VOLCANIC GROUND OF KARRASH  (id: lava_ground)   8 x 8 m
#  Black crust broken into plates that ride on glowing lava, lips curled up by
#  the heat; basalt columns shouldering through, a small spitting vent, blasted
#  boulders and drifts of grey ash. Bones: root, melt (swells)
# ============================================================================
# needs: stone
ID = "lava_ground"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
VENT = (2.35, -1.75)
RIVER = [(-4.2, 1.9), (-2.4, 1.1), (-.7, .55), (.6, -.5), (1.6, -1.3), (2.35, -1.75), (3.1, -2.6), (3.9, -4.2)]
CLIFF = (-2.5, -2.6)


def to_river(p):
    d, _ = _seg_dist(np.array([p[0]]), np.array([p[1]]), RIVER)
    return float(d[0])


def crust_(M, S):
    g = np.random.default_rng(14)
    P = []
    while len(P) < 86:                                                        # small plates by the river, large ones away from it
        p = g.uniform(-4, 4, 2)
        r = .36 + .20 * min(2.6, to_river(p))
        if all(np.hypot(*(p - q)) > r for q in P):
            P.append(p)
        elif g.uniform() < .012:
            P.append(p)
    for i, (p, poly) in enumerate(zip(P, cells(P, (-4, 4, -4, 4)))):
        c = poly.mean(0)
        d = to_river(c)
        if d < .30 or np.hypot(*(c - np.array(VENT))) < .55:                  # open lava here
            continue
        far = min(1, d / 2.6)
        crust(M, poly, .34 + .16 * far + g.normal(0, .035), .34, "rock", .020 + .055 * (1 - far) ** 1.5, 100 + i, step=.13 if d < 1.2 else .17, curl=.055 * (1 - .4 * far) * g.uniform(.4, 1.4), tilt=(g.normal(0, .05 * (1.3 - far)), g.normal(0, .05 * (1.3 - far))), rough=.045)
    k = 0
    for i in range(26):                                                       # rafts floating in the stream
        t = g.uniform(0, len(RIVER) - 1.001)
        a, b = np.array(RIVER[int(t)]), np.array(RIVER[int(t) + 1])
        c = a + (b - a) * (t % 1) + g.normal(0, .12, 2)
        if max(abs(c)) > 3.8 or np.hypot(*(c - np.array(VENT))) < .5:
            continue
        r = g.uniform(.09, .26)
        poly = np.array([c + r * g.uniform(.7, 1.2) * np.array((math.cos(w), math.sin(w))) for w in np.linspace(0, 6.283, 7)[:-1]])
        crust(M, poly, .235 + .02 * g.uniform(), .10, "rock", .0, 300 + i, step=.08, curl=.022, tilt=(g.normal(0, .08), g.normal(0, .08)), rough=.02, jag=.02)


def melt(M, S):
    def hi(x, f):
        n = fbm(np.array([[x * 1.3, f * 1.3, 2]], float), 4, 3)[0]
        return .185 + .035 * n + .03 * math.exp(-(to_river((x, f)) / .4) ** 2)
    field(M, -3.95, 3.95, -3.95, 3.95, hi, "lava", 56, 56, bone="melt")
    # stiff sides of the block, so that the piece can sit in a floor
    for s, a, b in ((X_, 0, 1), (-X_, 0, -1), (MUZZLE, 1, 0), (BACK, -1, 0)):
        pass
    zs = [-.02, .14, .27]
    for yaw in (0, 90, 180, 270):
        c_, s_ = math.cos(rad(yaw)), math.sin(rad(yaw))
        strata(M, lambda a, o, z: ((a - 3.96) * c_ + (3.72 + o) * s_, (3.72 + o) * c_ - (a - 3.96) * s_, z), 7.92, zs, "rock", lambda a, z: .16, .5, (.4, 1.3), .05, .03, .15, seed=70 + yaw, cell=.3, ends=False)
    g = np.random.default_rng(3)
    for i in range(9):                                                        # skin blown up into bubbles
        t = g.uniform(0, len(RIVER) - 1.001)
        a, b = np.array(RIVER[int(t)]), np.array(RIVER[int(t) + 1])
        c = a + (b - a) * (t % 1) + g.normal(0, .10, 2)
        if max(abs(c)) > 3.7:
            continue
        r = g.uniform(.05, .13)
        turnpart(M, [(r * math.cos(w), r * .75 * math.sin(w)) for w in np.linspace(-.3, 1.5, 6)], (c[0], c[1], .23), Z_, "lava", 14, "melt", caps=(False, False))


def vent(M, S):
    x, f = VENT
    R = []
    g = np.random.default_rng(7)
    for i, (r, z) in enumerate(((1.05, .30), (.92, .44), (.74, .62), (.56, .84), (.44, 1.06), (.37, 1.20), (.30, 1.22), (.25, 1.12), (.24, .85), (.26, .55))):
        ring = []
        for j in range(36):
            a = 2 * math.pi * j / 36
            n = fbm(np.array([[math.cos(a) * 1.8, math.sin(a) * 1.8, z * 2.2]]), 4, 5)[0]
            gap = 1 - .55 * math.exp(-((a - 3.6) / .38) ** 2) * (z > .8)          # broken lip where it overflows
            rr = r * (1 + .24 * n)
            ring.append(g3(x + rr * math.cos(a), f + rr * math.sin(a), .30 + (z - .30) * gap + .06 * n))
        R.append(ring)
    grid_tube(M, R, "rock", RT, (False, False))
    turnpart(M, [(.30, .86), (.20, .90), (0, .92)], (x, f, 0), Z_, "lava", 20, "melt", caps=(False, False))
    a = 3.6
    P = [(x + r * math.cos(a) - .05 * i % 2, f + r * math.sin(a), z) for i, (r, z) in enumerate(((.18, .92), (.34, .90), (.50, .74), (.72, .54), (.95, .36), (1.2, .22)))]
    grid_tube(M, rings_along([g3(*p) for p in P], lambda i: [(u * (.09 + .015 * i) * K, v * K) for u, v in ((-1, 0), (-.5, .045), (.5, .045), (1, 0), (0, -.05))]), "lava", RT)
    for i in range(34):                                                       # spatter that landed round it
        a, r = g.uniform(0, 6.28), .5 + abs(g.normal(0, .5))
        s = g.uniform(.05, .17)
        brokenpiece(M, (x + r * math.cos(a), f + r * math.sin(a), .42 + max(0, .75 - r) * .9), (s, s * .8, s * .6), "rock", g, g.uniform(0, 360), n=10)


def rocks_(M, S):
    g = np.random.default_rng(9)
    k = 0
    r = .235
    for i in range(-5, 6):                                                    # basalt columns
        for j in range(-5, 6):
            x, f = CLIFF[0] + r * 1.74 * (i + .5 * (j % 2)), CLIFF[1] + r * 1.51 * j
            d = math.hypot(x - CLIFF[0], (f - CLIFF[1]) * 1.15)
            if d > 1.30 or max(abs(x), abs(f)) > 3.75:
                continue
            h = .55 + 1.75 * max(0, 1 - d / 1.35) ** .8 + g.uniform(-.22, .22)
            basalt(M, x, f, .15, h, r * .985, "rock", 500 + k)
            k += 1
    for i, (x, f, s) in enumerate(((1.0, 2.6, 1.05), (1.9, 3.0, .6), (-3.2, -.6, .75), (3.2, .9, .85), (-.9, -2.9, .7), (-1.2, 3.1, .5), (.3, 1.9, .42))):
        boulder(M, (x, f, .50 + s * .26), s, 20 + i)
    talus(M, 90, lambda g: (g.uniform(-3.7, 3.7), g.uniform(-3.7, 3.7), .54), (.03, .20), seed=4)
    for i in range(12):                                                       # columns that toppled
        a = g.uniform(0, 6.28)
        x, f = CLIFF[0] + 1.75 * math.cos(a), CLIFF[1] + 1.75 * math.sin(a)
        if max(abs(x), abs(f)) > 3.6:
            continue
        q = place((x, f, .66), g.uniform(0, 360), 90 + g.uniform(-10, 10), 0)
        L = g.uniform(.45, 1.0)
        splinter(M, [[q(.22 * math.cos(rad(60 * j)), .22 * math.sin(rad(60 * j)), z) for j in range(6)] for z in (-L / 2, L / 2)], "rock", .018, 800 + i, jit=.012)
    # ash, lying in the lee of everything that stands up, the stones it sinks between draw its edge
    for i, (x, f, w, l, h) in enumerate(((-2.2, -1.15, 1.75, .60, .15), (1.3, 3.25, 1.25, .60, .16), (-3.1, 3.1, .95, .95, .13), (3.3, 1.60, .70, .65, .15), (-.7, 2.75, .85, .62, .10), (-.5, -3.2, 1.1, .62, .13), (3.2, 3.2, .85, .80, .14), (-3.45, .1, .55, .75, .13))):
        a0 = g.uniform(0, 6.28)

        def rim(a, a0=a0):
            return 1.12 + .13 * math.sin(2 * a + a0) + .07 * math.sin(5 * a + 2 * a0)

        def ed(u, v, x=x, f=f, w=w, l=l, rim=rim):
            p, q = 2 * u - 1, 2 * v - 1
            p, q = p * math.sqrt(1 - q * q / 2), q * math.sqrt(1 - p * p / 2)
            k = rim(math.atan2(q, p)) * math.hypot(p, q) / max(1e-6, math.hypot(p, q))
            return max(-3.84, min(3.84, x + w * p * k)), max(-3.84, min(3.84, f + l * q * k))

        def hgt(a, b, x=x, f=f, w=w, l=l, h=h, rim=rim):
            p, q = (a - x) / w, (b - f) / l
            d = math.hypot(p, q) / rim(math.atan2(q, p))
            n = fbm(np.array([[a * 2.2, b * 2.2, 0]], float), 4, 2)[0]
            m = fbm(np.array([[a * 9.0, b * 9.0, 4]], float), 3, 5)[0]
            return .415 + (h * 1.15 + .075) * max(0, 1 - d * d) ** .8 * (1 + .55 * n) + .045 * n + .014 * m - .16 * smooth(3.45, 3.84, max(abs(a), abs(b)))
        field(M, 0, 1, 0, 1, hgt, "sand", 34, 26, edge=ed)


def build_lava_ground():
    bones = [(RT, None, (0, 0, 0), (0, 0, .5)), ("melt", RT, (0, 0, 0), (0, 0, .3))]
    R = build_place("Lava Ground", 4.2, {"lava_crust": lambda M, S: (crust_(M, S), vent(M, S)), "lava_rocks": lambda M, S: (rocks_(M, S), melt(M, S))}, bones, res=850, use=("rock", "lava", "sand"),
                       rock=((.0070, .0064, .0068), (.019, .0168, .0165), (.0030, .0027, .0030)), strata=0.0, sandc=((.0150, .0138, .0135), (.0300, .0275, .0265), (.0075, .0068, .0066)))
    R["power"] = {"lava_crust": 1.6, "lava_rocks": 1.6}
    return R


if __name__ == "__main__":
    finish(build_lava_ground(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
