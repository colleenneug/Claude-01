# ============================================================================
#  ALIEN FORGE  (id: alien_forge)   machine furnace, 6 m tall
#  A ribbed urn of dark metal cracked open over a molten core, a lip that pours
#  into a mould, two working arms and a knot of cables hanging from above.
#  Bones: root, core (beats), arm_l, fore_l, arm_r, fore_r
# ============================================================================
# needs: cyber
ID = "alien_forge"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
FIRE = (1.0, .26, .020)
#        height, radius: foot, waist, belly, shoulder, throat, crown
FORM = [(0.0, 1.62), (.30, 1.40), (.75, 1.10), (1.30, 1.16), (2.10, 1.46), (2.90, 1.52), (3.60, 1.32), (4.25, .92), (4.80, .74), (5.30, .80), (5.85, .60)]


class Urn:
    """t = height (real metres), u = degrees round, 0 at the front."""

    def __init__(self, k=1.0, lobes=.045):
        self.k, self.q = k, lobes

    def C(self, t, u=0):
        return g3(0, 0, t)

    def R(self, t):
        return float(hermite([a for a, _ in FORM], [[b] for _, b in FORM], min(max(t, 0), 5.85))[0]) * self.k

    def P(self, t, u):
        a = rad(u)
        r = self.R(t) * (1 + self.q * math.cos(a * 12))
        return g3(r * math.sin(a), r * math.cos(a), t)

    def N(self, t, u):
        return _normal(self, t, u, .02, 1.0)


URN = Urn()
MOUTH = (1.02, 3.30, 34)                                                      # the opening at the front: bottom, top, half width in degrees


def mouth_edge(t):
    """Half width of the opening at this height: a pointed arch."""
    b, h, w = MOUTH
    q = (t - b) / (h - b)
    return 0 if q <= 0 or q >= 1 else w * (math.sin(math.pi * min(1, q * 1.02) ** .72)) ** .60


def furnace(M, S):
    inner = Urn(.80, 0)
    # wall behind the plates, open at the mouth
    rows, us = np.linspace(.0, 5.8, 44), np.linspace(0, 360, 49)
    V, F, uv, idx = [], [], [], {}
    for k, s in ((0, Urn(.955, .02)), (1, Urn(.80, 0))):
        for i, t in enumerate(rows):
            m = mouth_edge(t)
            for j, u in enumerate(us):
                q = u if u <= 180 else u - 360
                q = math.copysign(m + (180 - m) * abs(q) / 180, 1 if j == 0 else -1 if j == 48 else q) if m else q
                idx[(k, i, j)] = len(V)
                V.append(s.P(t, q))
    for i in range(len(rows) - 1):
        for j in range(48):
            for k in (0, 1):
                q = [idx[(k, i, j)], idx[(k, i, j + 1)], idx[(k, i + 1, j + 1)], idx[(k, i + 1, j)]]
                F.append(q if k == 0 else q[::-1])
        if mouth_edge(rows[i]) or mouth_edge(rows[i + 1]):                    # sides of the opening
            F.append([idx[(0, i, 0)], idx[(0, i + 1, 0)], idx[(1, i + 1, 0)], idx[(1, i, 0)]])
            F.append([idx[(0, i, 48)], idx[(1, i, 48)], idx[(1, i + 1, 48)], idx[(0, i + 1, 48)]])
    uv = [[(V[k][0] + V[k][1], V[k][2]) for k in f] for f in F]
    M.add(V, F, uv, "deep", RT)
    # twelve ribs, each a buttress of overlapping scales from foot to crown
    for i in range(12):
        u = 30 * i + 15
        front = min(u, 360 - u) < 40
        zs = [.0, .18, .5, .95, 1.5, 2.2, 2.95, 3.65, 4.3, 4.85, 5.3, 5.75]
        wid = [.26, .23, .19, .155, .16, .175, .17, .15, .12, .10, .085, .05]
        pts = []
        for z, w in zip(zs, wid):
            m = mouth_edge(z)
            v = math.copysign(max(min(u, 360 - u), m + 7 if m else 0), 180 - u) if front else u
            a, r = rad(v), Urn(1, 0).R(z) * 1.02 + (.42 if z == 0 else .20 if z < .3 else 0)
            pts.append((r * math.sin(a), r * math.cos(a), z, w))
        d = (math.sin(rad(u)), math.cos(rad(u)), 0)
        s = Strand(pts, front=d, flat=(.80, 1.15, .7), n=26)
        core_of(M, s, seg=14, n=30)
        armour(M, s, .42, seed=20 + i, span=84, th=.030, lift=.060, ridge=.10, thorns=3 if i % 2 == 0 else 0, songs=.5, lit=.8, step=.16)
    # ring beams that hold the ribs together
    for z, r in ((.78, .085), (3.55, .100), (4.72, .080)):
        for a in range(12):
            if z < 3.6 and z > 1.0 and a in (0, 11):
                continue
            us = np.linspace(30 * a + 1, 30 * a + 29, 7)
            P = [Urn(1.0, 0).P(z + .05 * math.sin(math.pi * k / 6), v) for k, v in enumerate(us)]
            tube(M, P, lambda f: r * K * (.80 + .45 * abs(2 * f - 1) ** 2), "xsteel", RT, 10, 12)
    # panels between the ribs, gills glowing with the heat behind them
    for i in range(12):
        u = 30 * i
        for j, (a, b) in enumerate(((.22, .74), (.84, 1.62), (1.66, 2.56), (2.60, 3.44), (3.68, 4.24), (4.28, 4.68))):
            if i == 0 and 0 < j < 4:
                continue
            w = 8.5 if i not in (1, 11) or not 0 < j < 4 else 6.0
            c = u if i not in (1, 11) or not 0 < j < 4 else (u + 4 if i == 1 else u - 4)
            hot = j in (2, 3) or (j == 4 and i % 2)
            plate(M, URN, (a, b), (c - w, c + w), -.02 * K, .030 * K, "deep" if (i + j) % 2 else "shell", RT, bev=.006, step=.22 * K, lip=.010, seed=i * 7 + j,
                  art=art_shell(.0090, .0036, .018, slots=[(0, 0, .11 * w / 8.5, min(.12, (b - a) * K * .5), 5, 0)] if hot else (), lit=[[(-.55, -.6), (-.55, .6)], [(.55, -.6), (.55, .6)]] if hot else [[(-.3, 0), (.3, .1)]] if (i * 3 + j) % 4 == 0 else (),
                                more=(lambda d: [d.paint("glow", d.box(0, (k - 2) * min(.12, d.t * .5) / 5, .09 * d.w / .15, .0022), 1.0, .0015) for k in range(5)]) if hot else None))
    # lip round the mouth: teeth of bright metal
    b, h, w = MOUTH
    for s in (-1, 1):
        pts = []
        for z in np.linspace(b + .02, h - .02, 11):
            a = rad(s * (mouth_edge(z) + 1.0))
            r = Urn(1, 0).R(z) * 1.01
            pts.append((r * math.sin(a), r * math.cos(a), z, .085))
        L = Strand(pts, front=(0, 1, 0), flat=(.9, 1.3, .8), n=20)
        armour(M, L, .26, seed=70 + s, mats=("xsteel", "bronze"), span=100, th=.026, lift=.03, ridge=.03, songs=0, lit=0, light=None)
        core_of(M, L, seg=12)
        for z in np.linspace(b + .30, h - .35, 7):
            a = rad(s * (mouth_edge(z) - .5))
            r = Urn(1, 0).R(z) * 1.03
            p = g3(r * math.sin(a), r * math.cos(a), z)
            q = X_ * -s
            horn(M, [(0, tuple(p), .030 * K, .075 * K, .075 * K), (.5, tuple(p + (q * .13 + MUZZLE * .05) * K), .024 * K, .05 * K, .05 * K), (1, tuple(p + (q * .27 + MUZZLE * .02 - Z_ * .05) * K), .003 * K, .005 * K, .005 * K)], "xsteel", RT, 8, 7)


def melt(M, S):
    """The core: a pool below, a slow pillar of fire above it, and the pour."""
    V = lambda r, a, z: g3(r * math.sin(a), r * math.cos(a), z)
    g = np.random.default_rng(3)
    R = []
    for i in range(20):                                                       # pillar
        t = i / 19
        z = .92 + 2.75 * t
        r = .90 * (1 - .34 * math.sin(math.pi * min(1, t * 1.15)) ** .8) * (1 if t < .9 else 1 - (t - .9) * 5)
        R.append([V(r * (1 + .10 * math.sin(3 * a + t * 9) + .06 * math.sin(5 * a - t * 13)), a, z) for a in np.linspace(0, 2 * math.pi, 27)[:-1]])
    grid_tube(M, R, "plasma", "core")
    R = [[V(r * (1 + .02 * math.sin(a * 5 + r * 8)), a, z) for a in np.linspace(0, 2 * math.pi, 33)[:-1]] for r, z in ((.05, 1.10), (.40, 1.09), (.75, 1.07), (.98, 1.05), (1.0, .85))]
    grid_tube(M, R[::-1], "plasma", RT, (False, True))
    for i in range(16):                                                       # crust floating on it
        a, r = g.uniform(-1.4, 1.4) if i < 9 else g.uniform(0, 6.28), g.uniform(.55, .93)
        brokenpiece(M, (r * math.sin(a), r * math.cos(a), 1.10), (g.uniform(.10, .26), g.uniform(.10, .22), .07), "deep", g, g.uniform(0, 360), g.uniform(-8, 8), g.uniform(-8, 8), n=10)
    W = Urn(.785, 0)                                                          # the wall behind it glows through its ribs
    for j, z in enumerate(np.arange(1.22, 3.9, .24)):
        for a0, a1 in ((40, 172), (188, 320)):
            pts = [W.P(z + .05 * math.sin(a * .11 + j * 2), a) for a in np.linspace(a0, a1, 15)]
            tube(M, pts, lambda f, j=j: (.050 + .022 * math.sin(f * 11 + j * 1.7)) * K, "plasma", RT, 7, 22)
    for a in range(44, 320, 23):
        if 165 < a < 195:
            continue
        tube(M, [W.P(z, a + 3 * math.sin(z * 2)) - W.N(z, a) * .02 * K for z in np.linspace(1.1, 4.0, 9)], .055 * K, "deep", RT, 8, 14)
    # channel and mould in front
    P = [(0, .92, 1.10), (0, 1.22, 1.07), (0, 1.52, .98), (0, 1.80, .80), (0, 1.98, .56)]
    prof = lambda w: [(-w, .13), (-w * .82, .15), (-w * .62, .02), (0, -.04), (w * .62, .02), (w * .82, .15), (w, .13), (w * .85, -.08), (0, -.17), (-w * .85, -.08)]
    grid_tube(M, rings_along([g3(*p) for p in P], lambda i: [(a * K, -b * K) for a, b in prof(.30 - .03 * i)]), "xsteel", RT)
    grid_tube(M, rings_along([g3(*p) for p in P] + [g3(0, 2.03, .30)], lambda i: [(-a * K, -b * K) for a, b in ((-.15 + .012 * i, .02), (0, .055), (.15 - .012 * i, .02), (0, -.03))]), "plasma", RT)
    for i in range(6):
        a = rad(60 * i)
        c = np.array((0, 2.10, 0))
        d = np.array((math.sin(a), math.cos(a), 0))
        p = lambda k, z: tuple(g3(*(c + d * k + (0, 0, z))))
        horn(M, [(0, p(.62, -.02), .06 * K, .17 * K, .17 * K), (.45, p(.72, .24), .05 * K, .14 * K, .14 * K), (1, p(.50, .58), .006 * K, .012 * K, .012 * K)], "shell", RT, 10, 9)
    turn_ = lambda pr, m: turnpart(M, pr, (0, 2.10, 0), Z_, m, 36, caps=(False, False))
    turn_([(.70, 0), (.72, .10), (.62, .26), (.58, .30), (.48, .30), (.45, .22), (0, .20)], "deep")
    turn_([(0, .245), (.30, .242), (.462, .235)], "plasma")


def arms(M, S):
    """Two jointed arms: one holds a hammer of crystal, the other a claw."""
    for s, A, B, T in ((-1, "arm_l", "fore_l", 0), (1, "arm_r", "fore_r", 1)):
        a, b, c = np.array((s * 1.30, .55, 4.05)), np.array((s * 2.05, 1.55, 3.55)), np.array((s * .80, 2.25, 2.35 - .25 * T))
        out = (s * .4, .35, 1)
        u = Strand([(*a, .20), (*(a * .6 + b * .4 + (0, 0, .22)), .23), (*(a * .25 + b * .75 + (0, 0, .12)), .17), (*b, .15)], front=out, flat=(1, 1, .9))
        core_of(M, u, seg=16, bone=A)
        armour(M, u, .28, A, seed=30 + s, span=100, th=.026, lift=.05, ridge=.07, thorns=2, songs=.8)
        f = Strand([(*b, .15), (*(b * .65 + c * .35 + (s * .10, .10, .06)), .155), (*(b * .3 + c * .7), .11), (*c, .085)], front=out, flat=(1, 1, .9))
        core_of(M, f, seg=16, bone=B)
        armour(M, f, .25, B, seed=35 + s, span=100, th=.024, lift=.045, ridge=.06, thorns=3, songs=.8)
        for p, r, n in ((a, .27, A), (b, .22, B)):                              # joints
            ax = unit(at(.5 * s, -.8, .1))
            turnpart(M, [(0, -.24), (r * .7, -.24), (r * .85, -.18), (r, -.12), (r, .12), (r * .85, .18), (r * .7, .24), (0, .24)], tuple(p), ax, "xsteel", 24, n, caps=(False, False))
            turnpart(M, [(r * .42, .235), (r * .42, .262), (0, .27)], tuple(p), ax, "vein", 18, n, caps=(False, False))
            turnpart(M, [(r * .42, .235), (r * .42, .262), (0, .27)], tuple(p), -ax, "vein", 18, n, caps=(False, False))
        d = unit(vec(*(c - b)) * np.array((1, -1, 1)))
        dd = np.array((d[0], -d[1], d[2]))
        if T:
            e = c + dd * .10
            brokenpiece(M, tuple(e + dd * .16), (.46, .34, .40), "crystal", np.random.default_rng(8), 25, 20, -30, B, 14)
            for k in range(4):
                a_ = rad(90 * k + 20)
                x = unit(np.cross(d, Z_)) * math.cos(a_) + unit(np.cross(np.cross(d, Z_), d)) * math.sin(a_)
                p = g3(*c)
                horn(M, [(0, tuple(p + x * .05 * K), .030 * K, .06 * K, .06 * K), (.5, tuple(p + (x * .27 + d * .18) * K), .024 * K, .05 * K, .05 * K), (1, tuple(p + (x * .16 + d * .46) * K), .004 * K, .008 * K, .008 * K)], "xsteel", B, 8, 9)
        else:
            for k in range(3):
                a_ = rad(120 * k + 90)
                x = unit(np.cross(d, Z_)) * math.cos(a_) + unit(np.cross(np.cross(d, Z_), d)) * math.sin(a_)
                p = g3(*c)
                horn(M, [(0, tuple(p + x * .04 * K), .034 * K, .07 * K, .07 * K), (.4, tuple(p + (x * .24 + d * .16) * K), .028 * K, .055 * K, .055 * K), (.75, tuple(p + (x * .22 + d * .44) * K), .018 * K, .035 * K, .035 * K), (1, tuple(p + (x * .04 + d * .62) * K), .003 * K, .006 * K, .006 * K)], "xsteel", B, 8, 12)
        hoses(M, [tuple(a + (0, -.2, .15)), tuple(a * .5 + b * .5 + (0, -.10, .42)), tuple(b + (0, -.12, .20))], 3, .030, 40 + s, .06, bone=A)
        hoses(M, [tuple(b + (0, .10, .20)), tuple(b * .5 + c * .5 + (0, .05, .28)), tuple(c + (0, 0, .10))], 2, .024, 44 + s, .045, bone=B, light=.5)


def overhead(M, S):
    """Crown and the cables that vanish into the dark above."""
    for i in range(6):
        a = rad(60 * i)
        d = np.array((math.sin(a), math.cos(a), 0))
        p = lambda k, z: tuple(g3(*(d * k + (0, 0, z))))
        horn(M, [(0, p(.70, 5.20), .05 * K, .13 * K, .13 * K), (.5, p(.98, 5.62), .04 * K, .10 * K, .10 * K), (1, p(.86, 6.12), .005 * K, .010 * K, .010 * K)], "xsteel", RT, 8, 9)
    turnpart(M, [(.60, 5.70), (.52, 5.86), (.30, 5.92), (.28, 5.80), (0, 5.78)], (0, 0, 0), Z_, "deep", 28, caps=(False, False))
    turnpart(M, [(.27, 5.86), (0, 5.88)], (0, 0, 0), Z_, "vein", 20, caps=(False, False))
    g = np.random.default_rng(4)
    for i in range(7):
        a = rad(51.4 * i + 14)
        x, f = math.sin(a), math.cos(a)
        low = g.uniform(3.5, 4.6)
        r0 = Urn(1, 0).R(low)
        hoses(M, [(x * (1.0 + .3 * g.uniform()), f * (1.0 + .3 * g.uniform()), 6.6), (x * 1.45, f * 1.45, 6.0), (x * 1.75, f * 1.75, 5.2), (x * 1.55, f * 1.55, low + .15), (x * r0 * .98, f * r0 * .98, low - .05)], 3, .034 if i % 2 else .046, 50 + i, .07, light=.5 if i % 2 else 0)
        c = (x * r0 * 1.02, f * r0 * 1.02, low - .06)
        turnpart(M, [(.12, -.05), (.17, 0), (.15, .07), (.09, .12)], c, unit(vec(x, -f, .4)), "xsteel", 14)
    # feet: roots creeping over the floor, crystals, slag
    for i in range(9):
        a = rad(40 * i + 22)
        if abs(math.sin(a)) < .5 and math.cos(a) > 0:
            continue
        r = lambda k, w: ((1.35 + k) * math.sin(a + w), (1.35 + k) * math.cos(a + w))
        L = g.uniform(.8, 1.35)
        s = Strand([(*r(0, 0), .28, .15), (*r(L * .35, .05), .13, .12), (*r(L * .7, -.05), .07, .085), (*r(L, .06), .01, .04)], front=(0, 0, 1), flat=(1, 1, .7))
        core_of(M, s, seg=12)
        armour(M, s, .26, seed=80 + i, span=80, th=.02, songs=0, thorns=0)
    for i, (x, f, n) in enumerate(((1.75, .95, .55), (-1.85, .60, .60), (-1.45, -1.35, .50), (1.60, -1.20, .55))):
        cluster(M, (x, f, 0), (x * .3, f * .3, 1), 5, n, 90 + i)
    scatter(M, 40, lambda g: (lambda a, r: (r * math.sin(a), r * math.cos(a), .02))(g.uniform(0, 6.28), g.uniform(1.7, 2.7)), (.05, .24), ("deep", "crystal"), 7)


def build_alien_forge():
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("core", RT, (0, 0, 1.0), (0, 0, 3.6)), ("arm_l", RT, (-1.30, .55, 4.05), (-2.05, 1.55, 3.55)), ("fore_l", "arm_l", (-2.05, 1.55, 3.55), (-.80, 2.25, 2.35)),
             ("arm_r", RT, (1.30, .55, 4.05), (2.05, 1.55, 3.55)), ("fore_r", "arm_r", (2.05, 1.55, 3.55), (.80, 2.25, 2.10))]
    R = build_place("Alien Forge", 3.1, {"forge_body": furnace, "forge_parts": lambda M, S: (melt(M, S), arms(M, S), overhead(M, S))}, bones, res=1250,
                    alien=dict(glow=FIRE, core=(1.0, .62, .20), fire=((.10, .010, .001), (1.0, .23, .015), (1.0, .72, .28)), gem=((.022, .010, .008), (.090, .036, .020), (.420, .200, .100), .18), shell=((.026, .026, .032), (.080, .080, .092)), deep=((.0095, .0090, .0100), (.032, .030, .032)), bronze=((.170, .080, .026), (.360, .190, .070)), oil=(.080, .030, .050), burnt=(.050, .018, .006), scale=.9))
    R["power"] = {"forge_body": 2.2, "forge_parts": 2.2}                       # bright, but the swirl of the melt stays visible
    return R


if __name__ == "__main__":
    finish(build_alien_forge(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
