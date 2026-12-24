# needs: cars
# needs: home
# ============================================================================
#  ABANDONED AMBULANCE  (id: ambulance)   6.2 m long, 2.8 m tall
#  Box-bodied ambulance left where it stopped: windscreen starred, dust on
#  everything, one tyre down, back doors open and the stretcher half out.
#  Bones: root, door_l, door_r (back doors), stretcher, beacon
# ============================================================================
ID = "ambulance"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
FA, RA_, WR = 2.02, -1.62, .355                                                 # axles, wheel radius
BX0, BX1, BW, BZ0, BZ1 = -3.02, 1.02, 1.09, .62, 2.70                           # the box: back, front, half width, floor line, roof line
NOSE = Shell([(.30, .90, 2.90, .60, 7.0), (.42, .955, 3.03, .55, 6.4), (.62, .985, 3.075, .55, 6.0), (.86, .990, 3.050, .55, 5.6), (1.04, .982, 2.985, .55, 5.4), (1.20, .970, 2.86, .55, 5.2), (1.34, .950, 2.62, .55, 5.2)], [(-.75, 2.95, .62, .35, .05)])
CAB = Shell([(1.30, .952, 2.46, .55, 6.6), (1.50, .930, 2.235, .55, 6.2), (1.72, .895, 1.985, .55, 6.0), (1.94, .850, 1.715, .55, 5.8), (2.10, .800, 1.475, .55, 5.6)])
LID = Deck([(2.40, 1.375, .900, .040), (2.62, 1.330, .885, .050), (2.80, 1.262, .860, .060), (2.93, 1.165, .830, .080), (3.00, 1.060, .800, .090)], lambda x, f: -.010 * math.exp(-((x + .3) ** 2 + (f - 2.7) ** 2) / .06))
TOP = Deck([(.98, 2.150, .800, .050), (1.20, 2.150, .795, .050), (1.38, 2.125, .785, .050), (1.52, 2.075, .770, .055)])
g3v = lambda x, f, z=0: vec(x, -f, z)


def livery(words=(), extra=None, blocks=None, dusty_=.6):
    """White paint, a band of bright squares, scrapes and dirt. words: (text, x, y, h[, paint]); blocks: (y, height, pitch) of the band."""
    def art(d):
        g = d.rng.uniform
        if blocks:
            y, h, p = blocks
            a, b = np.floor(d.x / (p * K)), d.y > y * K
            band = np.abs(d.y - y * K) - h * K
            odd = np.where((a + b) % 2 == 0, -1.0, 1.0)
            d.paint("accent", np.maximum(band, odd), 1.0, .001)
            d.paint("decal", np.maximum(band, -odd), 1.0, .001)
            for e in (-1, 1):
                d.groove(np.abs(d.y - (y + e * h) * K), .0016 * K, .0004, .3)
        for w in words:
            d.text(w[0], w[1] * K, w[2] * K, w[3] * K, 0, w[4] if len(w) > 4 else "decal", .19)
        if extra:
            extra(d)
        n = d.w * d.t / K / K
        d.scrapes(int(3 + 4 * n), (.05 * K, .30 * K), (.0008 * K, .003 * K))
        d.scuffs(int(2 + 3 * n), (.05 * K, .25 * K))
        d.runs([(g(-.5, .5) * d.w, d.t * g(.2, .49)) for _ in range(int(3 + 5 * d.w / K))], (.10 * K, .5 * K), .016 * K, .7)
        for _ in range(int(2 + 2 * n)):
            q = blotch(d, g(-.5, .5) * d.w, g(-.5, .3) * d.t, g(.006, .022) * K)
            d.paint("trim", q, .9), d.sink(q, .0006, .0004)
        d.m["stain"] = np.maximum(d.m.get("stain", 0), dusty_ * np.clip(1 - (d.y / d.t + .5) / .32, 0, 1) * (.45 + .55 * noise2(d, .30)))         # road dirt thrown up
    return art


def cabpart(M, S):
    A_ = arch(FA, .455, WR + .03)
    for s in (1, -1):
        cutout(M, NOSE, lambda f: A_(f, .34), 1.335, 1.60, 2.56, s, "enamel", livery(), ef=[.05, .10, .2, .3, .45, .6, .8, .9, .95], seed=10 + s)
        # corner piece from the wing to the headlamp, and the strip over the lamp
        zz = lambda a: .338 + (1.272 - .338) * a
        plate(M, NOSE, (.338, 1.272), (0, 1), 0, .022 * K, "enamel", RT, U0=lambda a, s=s: NOSE.u(zz(a), 2.572, s), U1=lambda a, s=s: s * 47.6, bev=.010 * K, step=.10 * K, lip=.012 * K, art=livery(), seed=60 + s)
        cutout2(M, NOSE, 1.086, 1.205, *((27, 47) if s > 0 else (-47, -27)), "enamel", livery(), off=-.004, th=.020, seed=64 + s)
        # cab door, its lower corner cut by the wheel arch
        def doorart(d, s=s):
            d.groove(np.abs(d.box(0, 0, d.w - .02 * K, d.t - .02 * K, 0, .06 * K)), .006 * K, .0020, .8)
            d.raise_(np.abs(d.y - .10 * K) - .010 * K, .0025, .006 * K)
            d.sink(d.box(-s * .28 * K, .30 * K, .20 * K, .075 * K, 0, .03 * K), .008, .004)
        cutout(M, NOSE, lambda f: A_(f, .36), 1.325, .985, 1.595, s, "enamel", livery(extra=doorart, blocks=(-.02, .105, .21)), ef=[.4, .5, .6, .7, .8, .9], seed=12 + s)
        cutout(M, NOSE, .30, .358, .985, 1.60, s, "black_", None, seed=15 + s)
        h = NOSE.raw(1.205, NOSE.u(1.205, 1.18, s))
        run(M, [(h[0] - s * .01, 1.10, 1.21), (h[0] + s * .035, 1.13, 1.21), (h[0] + s * .035, 1.26, 1.21), (h[0] - s * .01, 1.29, 1.21)], .012, "black_", 8, .02)
        # wheel arch: lip and dark liner
        run(M, [(s * (.985 + .012), FA + .455 * math.cos(a), WR + .03 + .455 * math.sin(a)) for a in np.linspace(-.02, math.pi + .02, 17)], .020, "black_", 8)
        liner(M, s, FA, .455, .99, .60)
        # window frame of the cab door, pillars, gutter
        F_ = lambda f, z, o=0.0: tuple(CAB.raw(z, CAB.u(z, f, s)) + np.array((s * o, 0, 0)))
        front = lambda z: 2.30 - (z - 1.32) * 1.06
        path = [F_(1.02, 1.32), F_(1.02, 1.62), F_(1.02, 1.98)] + [F_(f, 2.02) for f in (1.12, 1.30, 1.46)] + [F_(front(z), z) for z in (1.92, 1.72, 1.52, 1.34)]
        strip(M, path, .052, .030, "black_", (s, 0, .2))
        strip(M, [tuple(CAB.raw(z, s * 40)) for z in np.linspace(1.31, 2.10, 8)], .085, .050, "enamel", (s * .55, .75, .35))
        strip(M, [F_(f, 2.085, -.012) for f in np.linspace(1.50, .96, 6)], .070, .055, "enamel", (s * .8, 0, .6))
        strip(M, [F_(.985, z, .004) for z in np.linspace(1.30, 2.10, 7)], .060, .050, "enamel", (s, 0, 0))
        strip(M, [F_(f, 1.318, .004) for f in np.linspace(1.0, 2.28, 9)], .030, .030, "black_", (s, 0, .2))
        g = [[g3(*F_(1.05 + (front(z) - .04 - 1.05) * u, z, -.010)) for u in np.linspace(0, 1, 7)] for z in np.linspace(1.335, 2.0, 5)]
        S.panes.append((g if s > 0 else [r[::-1] for r in g], RT))
        # mirror on two arms
        m = np.array(F_(1.98, 1.40))
        run(M, [tuple(m), tuple(m + (s * .10, .05, .02)), tuple(m + (s * .17, .04, .10))], .013, "black_", 8, .03)
        run(M, [tuple(m + (0, -.05, .30)), tuple(m + (s * .10, .02, .33)), tuple(m + (s * .17, .04, .28))], .013, "black_", 8, .03)
        q = place(tuple(m + (s * .185, .03, .17)), -s * 14)
        box(M, (g3(*q(0, 0, 0)), q.X, q.F, q.Z), (.19 * K, .10 * K, .34 * K), "black_", RT, .035 * K, 3, taper=(.9, .92))
        face(M, S, g3(*q(0, -.0515, .035)), -q.X, q.Z, .150 * K, .190 * K, "mirror_", lambda d: d.scuffs(4), .0015 * K, 0, .02 * K, RT, .001 * K, .1 * K, .01 * K)
    # bonnet, scuttle, wipers
    def lid(d):
        for x in (-1, 1):
            d.raise_(np.abs(d.x - x * (.42 - .10 * d.y / d.t) * K) - .020 * K, .0030, .012 * K)
        d.y *= -1                                                             # written backwards, to be read in a mirror by the car ahead
        d.text("AMBULANCE", 0, .06 * K, .150 * K, 0, "decal", .20)
        d.y *= -1
        d.dents(3, (.05 * K, .12 * K), .006 * K)
    plate(M, LID, (2.42, 2.985), (-1, 1), 0, .016 * K, "enamel", RT, bev=.010 * K, step=.10 * K, lip=.012 * K, art=livery(extra=lid), seed=40)
    plate(M, CAB, (1.30, 1.36), (-41, 41), .0, .016 * K, "black_", RT, bev=.006 * K, step=.10 * K, lip=.006 * K, seed=41)
    for x0, x1 in ((.62, -.10), (-.12, -.76)):
        a, b = CAB.raw(1.345, CAB_u(x0, 1.345)), CAB.raw(1.56 if x0 > 0 else 1.44, CAB_u(x1, 1.5))
        up = np.array((0, .020, .012))
        run(M, [tuple(a + up * .2), tuple(a + up * 1.6), tuple(a * .5 + b * .5 + up * 2.0), tuple(b + up * 1.1)], .0075, "black_", 6, .02)
        c = [tuple(b + (a - b) * t + up * .55 + (0, 0, .05 * (1 - t) - .03)) for t in (-.42, 0, .42)]
        run(M, c, .0085, "black_", 6)
    # windscreen: one curved sheet, starred twice
    U = np.linspace(-37.5, 37.5, 15)
    g = [[CAB.P(z, u) - CAB.N(z, u) * .012 * K for u in U] for z in np.linspace(1.365, 2.055, 9)]
    S.panes.append((g, RT))
    strip(M, [tuple(CAB.raw(2.075, u)) for u in np.linspace(-39, 39, 11)], .055, .035, "black_", (0, .7, .7))
    star(M, 1.80, -17, .30, 3), star(M, 1.60, 14, .42, 8)
    plate(M, TOP, (.99, 1.50), (-1, 1), 0, .02 * K, "enamel", RT, bev=.012 * K, step=.12 * K, lip=.012 * K, art=livery(), seed=42)
    # face: bumper, grille, lamps, plate
    def bump(d):
        d.groove(np.abs(d.y - .045 * K), .005 * K, .0020)
        d.sink(d.box(0, -.055 * K, .72 * K, .085 * K, 0, .03 * K), .010, .004)
        for i in range(4):
            d.groove(np.abs(d.box(0, (-.088 + .022 * i) * K, .70 * K, .003 * K)), .003 * K, .0016)
        for s in (-1, 1):
            d.sink(d.disc(s * .62 * K, -.045 * K, .045 * K), .012, .004)
        d.scrapes(22, (.05 * K, .4 * K), (.001 * K, .005 * K))
    cutout2(M, NOSE, .335, .600, -47, 47, "black_", bump, off=.018, th=.03, seed=44)
    cutout2(M, NOSE, .62, .770, -47, 47, "enamel", livery(), seed=45)
    def grille(d):
        d.sink(d.box(0, 0, d.w - .05 * K, d.t - .045 * K, 0, .03 * K), .010, .004)
        for i in range(6):
            y = (-.085 + .034 * i) * K
            d.raise_(np.abs(d.y - y) - .007 * K, .010, .003 * K)
        d.raise_(d.box(0, 0, .15 * K, .055 * K, 0, .02 * K), .006, .003 * K)
        d.paint("trim", np.abs(d.box(0, 0, d.w - .05 * K, d.t - .045 * K, 0, .03 * K)) - .004 * K, .9)
    cutout2(M, NOSE, .785, 1.060, -25, 25, "black_", grille, seed=46)
    for s in (-1, 1):
        lo, hi = (26.5, 47) if s > 0 else (-47, -26.5)
        cutout2(M, NOSE, .785, 1.075, lo, hi, "mirror_", lambda d: (d.groove(np.abs(d.box(0, 0, d.w - .02 * K, d.t - .02 * K, 0, .03 * K)), .004 * K, .0012), d.sink(d.box(0, 0, d.w - .05 * K, d.t - .05 * K, 0, .03 * K), .008, .004)), off=-.030, th=.012, seed=47 + s)
        for u, r, z in ((31.5, .070, .925), (40, .058, .935)):
            c, n = NOSE.raw(z, s * u), NOSE.N(z, s * u)
            turnpart(M, [(r, .014), (r * .96, .004), (r * .78, -.022), (r * .3, -.034), (0, -.035)], (c[0] - n[0] * .018, c[1] + n[1] * .018, z), n, "steel", 22, caps=(False, False))
            turnpart(M, [(0, .006), (r * .28, .002), (r * .30, -.022)], (c[0] - n[0] * .018, c[1] + n[1] * .018, z), n, "white_", 12, caps=(True, False))
        S.panes.append(([[NOSE.P(z, u) + NOSE.N(z, u) * .010 * K for u in np.linspace(lo, hi, 7)] for z in np.linspace(.79, 1.07, 5)], RT))
        c, n = NOSE.raw(.475, s * 32), NOSE.N(.475, s * 32)
        turnpart(M, [(.044, .012), (.042, .004), (.030, -.012), (0, -.016)], (c[0] + n[0] * .045, c[1] - n[1] * .045, .475), n, "steel", 18, caps=(False, False))
        # blue strobes in the grille
        c, n = NOSE.raw(.700, s * 17), NOSE.N(.700, s * 17)
        q = basis((c[0] + n[0] * .032, c[1] - n[1] * .032, .700), (1, 0, 0), (0, 1, 0))
        box(M, (g3(*q(0, 0, 0)), q.X, q.F, q.Z), (.150 * K, .040 * K, .045 * K), "bluel", "beacon" if s > 0 else RT, .012 * K, 3)
    pan(M, S, 0, 3.075 + .058, .545, .52, .112, "white_", lambda d: (d.groove(np.abs(d.rim - .006 * K), .003 * K, .0008), d.text("EB 112 AM", 0, 0, .055 * K, 0, "rubber"), d.dents(4, (.02 * K, .05 * K), .006 * K)), .006, bev=.002, spin=-1.5)


def CAB_u(x, z):
    """Angle on the windscreen that lies at this x."""
    a, f0, f1, n = CAB.row(z)
    q = max(-1, min(1, x / a))
    return math.degrees(math.asin(math.copysign(abs(q) ** (n / 2), q)))


def star(M, z, u, size, seed):
    """Where something struck the glass: a crushed middle, rays and rings between them."""
    g = np.random.default_rng(seed)
    on = lambda a, r: CAB.P(max(1.37, min(2.05, z + r * math.sin(a) * .8)), max(-37, min(37, u + r * math.cos(a) * 34))) - CAB.N(z, u) * .0095 * K
    line = lambda P, w: ribbon(M, P, w * K, CAB.N(z, u))
    n = 13
    A = [2 * math.pi * i / n + g.uniform(-.18, .18) for i in range(n)]
    L = [size * g.uniform(.55, 1.7) for _ in range(n)]
    for a, l in zip(A, L):
        line([on(a + g.normal(0, .05) * k, l * k) for k in np.linspace(.03, 1, 7)], .0026)
    for r in (.10, .19, .32):
        for i in range(n):
            if g.uniform() < .82 - r:
                a, b = A[i], A[(i + 1) % n] + (2 * math.pi if i == n - 1 else 0)
                line([on(a, r * size * g.uniform(.92, 1.08)), on((a + b) / 2, r * size * .96), on(b, r * size * g.uniform(.92, 1.08))], .0020)
    for i in range(9):
        a = 6.283 * i / 9
        line([on(a, .01), on(a + .6, .035 * size / .3)], .006)


def ribbon(M, P, w, n):
    P = np.array(P)
    T = np.gradient(P, axis=0)
    V = []
    for p, t in zip(P, T):
        b = unit(np.cross(n, t))
        V += [p - b * w / 2, p + b * w / 2]
    m = len(P)
    M.add(V, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(m - 1)], [[(0, 0), (w, 0), (w, .02), (0, .02)]] * (m - 1), "frost", RT)


def liner(M, s, fc, r, xo, xi):
    R = [[(s * x, fc + r * math.cos(a), WR + .03 + r * math.sin(a)) for a in np.linspace(-.12, math.pi + .12, 15)] for x in (xo, xi)]
    V = [g3(*p) for q in R for p in q]
    M.add(V, [([i, i + 1, 15 + i + 1, 15 + i] if s > 0 else [15 + i, 15 + i + 1, i + 1, i]) for i in range(14)], [[(0, 0), (.02, 0), (.02, .05), (0, .05)]] * 14, "black_", RT)
    pan(M, S_[0], s * xi, fc, WR + .20, 2 * r, .70, "black_", None, .01, "right" if s > 0 else "left", bev=.003)


S_ = [None]


def boxbody(M, S):
    L, H, fm, zm = BX1 - BX0, BZ1 - BZ0, (BX0 + BX1) / 2, (BZ0 + BZ1) / 2
    r = .07
    A_ = arch(RA_, .47, WR + .05)
    # outer skins. side to side: right has the entry door, left the lockers
    def side(s):
        def extra(d):
            k = s                                                             # canvas x runs toward the back on the right-hand side
            at = lambda f: -(f - fm) * k * K
            y = lambda z: (z - zm) * K
            d.text("AMBULANCE", at(-1.10 if s > 0 else -.55), y(2.02), .235 * K, 0, "decal", .19)
            d.text("EMERGENCY  112", at(-1.10 if s > 0 else -.55), y(1.74), .090 * K, 0, "decal", .17)
            d.paint("decal", d.path([(at(v), y(1.835 + h)) for v, h in ((-2.75, 0), (-2.55, 0), (-2.50, .05), (-2.44, -.06), (-2.38, .11), (-2.32, -.03), (-2.28, 0), (-2.10, 0))]) - .007 * K, 1.0) if s > 0 else None
            if s > 0:                                                         # entry door with its window
                q = d.box(at(.52), y(1.62), .70 * K, 1.86 * K, 0, .06 * K)
                d.groove(np.abs(q), .008 * K, .0040, .9)
                d.groove(np.abs(d.box(at(.52), y(2.12), .46 * K, .56 * K, 0, .06 * K)), .010 * K, .0030, .8)
            else:
                for f, w, z, h in ((.55, .74, 1.12, .84), (-.42, 1.02, .98, .56), (-2.52, .74, 1.12, .84)):
                    q = d.box(at(f), y(z), w * K, h * K, 0, .05 * K)
                    d.groove(np.abs(q), .007 * K, .0035, .9)
                    d.sink(d.box(at(f - .24 * w), y(z + h * .36), .13 * K, .055 * K, 0, .015 * K), .010, .003)
                    d.raise_(d.box(at(f - .24 * w), y(z + h * .36), .10 * K, .018 * K, 0, .006 * K), .008, .002)
            for f in (-2.95, .95):
                for z in np.linspace(BZ0 + .1, BZ1 - .12, 9):
                    d.raise_(d.disc(at(f), y(z), .008 * K), .0018, .002)
        return extra
    for s, look in ((1, "right"), (-1, "left")):
        # above the wheel in one sheet; below it in two
        pan(M, S, s * (BW - .02), fm, (WR + .52 + BZ1 - r) / 2 + .0, L - 2 * r + .10, BZ1 - r - (WR + .52), "enamel", shifted(livery(extra=side(s), blocks=(1.255 - zm, .125, .25)), 0, (WR + .52 + BZ1 - r) / 2 - zm), .02, look, bev=.004, step=.30, seed=60 + s)
        for a, b in ((BX0 + .02, RA_ - .47), (RA_ + .47, BX1 - .02)):
            pan(M, S, s * (BW - .02), (a + b) / 2, (BZ0 - .16 + WR + .52) / 2, b - a, WR + .52 - BZ0 + .16, "enamel", livery(), .02, look, bev=.004, step=.25, seed=64 + s)
        # sheet round the arch, in two rows of quads
        V, m = [], 15
        for i in range(m):
            a = math.pi * i / (m - 1)
            f, z = RA_ + .462 * math.cos(a), WR + .05 + .462 * math.sin(a)
            V += [g3(s * (BW - .001), f, z), g3(s * (BW - .001), RA_ + .472 * math.copysign(min(1, abs(math.cos(a)) * 1.45), math.cos(a)), WR + .525)]
        M.add(V, [([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] if s > 0 else [2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i]) for i in range(m - 1)], [[(0, 0), (0, .02), (.02, .02), (.02, 0)]] * (m - 1), "enamel", RT)
        run(M, [(s * (BW + .004), RA_ + .462 * math.cos(a), WR + .05 + .462 * math.sin(a)) for a in np.linspace(-.02, math.pi + .02, 17)], .022, "black_", 8)
        liner(M, s, RA_, .465, BW - .015, .62)
        # rounded aluminium edges
        for z in (BZ1 - r,):
            run(M, [(s * (BW - r), BX0 + .01, z), (s * (BW - r), BX1 - .01, z)], r, "alu", 16)
        run(M, [(s * (BW - r), BX1 - r, BZ0 - .10), (s * (BW - r), BX1 - r, BZ1 - r)], r, "alu", 16)
        run(M, [(s * (BW - .045), BX0 + .045, BZ0 - .10), (s * (BW - .045), BX0 + .045, BZ1 - .05)], .050, "alu", 12)
        beam(M, (s * (BW - .005), BX0 + .06, 1.505), (s * (BW - .005), BX1 - .10, 1.505), .018, .045, "black_", "box", bev=.004)                 # rubbing strake
        # scene lamps, markers, corner beacons
        for f in (.10, -2.10):
            cube(M, s * (BW + .020), f, 2.42, .055, .20, .12, "black_", .012, 2)
            pan(M, S, s * (BW + .048), f, 2.42, .165, .090, "white_", lambda d: [d.sink(d.disc(x * K, y * K, .014 * K), .003, .002) for x in (-.055, -.018, .018, .055) for y in (-.020, .020)], .003, look, bev=.001)
        for f in (.8, -.55, -2.85):
            box(M, (g3(s * (BW + .008), f, .70), X_, Y_, Z_), (.018 * K, .10 * K, .032 * K), "amber", RT, .006 * K, 2)
        for f, b in ((BX0 + .22, "beacon" if s > 0 else RT), (BX1 - .20, RT if s > 0 else "beacon")):
            box(M, (g3(s * (BW + .004), f, BZ1 - .13), X_, Y_, Z_), (.040 * K, .24 * K, .085 * K), "bluel" if (s > 0) == (f < 0) else "bluelit", b, .014 * K, 3)
    # entry door furniture, window
    wf, wz = .52, 2.12
    pane(S, [(BW + .003, wf + .21, wz - .26), (BW + .003, wf - .21, wz - .26), (BW + .003, wf - .21, wz + .26), (BW + .003, wf + .21, wz + .26)])
    pan(M, S, BW + .0005, wf, wz, .43, .53, "black_", None, .001, "right", bev=.0003)
    run(M, [(BW, .26, 1.55), (BW + .055, .26, 1.57), (BW + .055, .26, 1.90), (BW, .26, 1.92)], .014, "alu", 9, .03)
    cube(M, BW + .06, .52, .43, .22, .74, .035, "steel", .008, 2)                # folding step
    for f in (.22, .82):
        run(M, [(BW - .06, f, .55), (BW + .02, f, .43)], .014, "steel", 8)
    # roof, front of the box, fairing over the cab
    def roofart(d):
        for i in range(7):
            d.raise_(np.abs(d.y - (i - 3) * .55 * K) - .012 * K, .0022, .003)
        d.m["stain"] = np.maximum(d.m.get("stain", 0), .75 * noise2(d, .5))
        d.text("112", 0, -1.36 * K, .56 * K, 0, "decal", .20)
    pan(M, S, 0, fm, BZ1 - .02, 2 * (BW - r) + .04, L - .02, "enamel", roofart, .02, "up", bev=.004, step=.35, seed=70)
    cube(M, 0, BX1 - .03, (2.0 + BZ1) / 2, 2 * (BW - r), .04, BZ1 - 2.0, "enamel", .008)
    for s in (-1, 1):
        cube(M, s * .955, BX1 - .035, 1.45, .13, .035, 1.55, "enamel", .008)
    def brow(d):                                                              # backwards here too
        d.y *= -1
        d.text("AMBULANCE", 0, .02 * K, .105 * K, 0, "decal", .19)
        d.y *= -1
    fair = Deck([(BX1 - .02, 2.64, .92, .10), (1.16, 2.60, .90, .11), (1.30, 2.48, .86, .13), (1.42, 2.32, .81, .14), (1.50, 2.17, .76, .10)])
    plate(M, fair, (BX1 - .02, 1.50), (-1, 1), 0, .02 * K, "enamel", RT, bev=.012 * K, step=.10 * K, lip=.012 * K, art=livery(extra=brow), seed=71)
    for s in (-1, 1):
        P = [fair.P(t, s) for t in np.linspace(BX1 - .02, 1.50, 9)]
        Q = [g3(s * .76, t, 2.13) for t in np.linspace(BX1 - .02, 1.50, 9)]
        M.add(P + Q, [([i, i + 1, 9 + i + 1, 9 + i] if s > 0 else [9 + i, 9 + i + 1, i + 1, i]) for i in range(8)], [[(0, 0), (.02, 0), (.02, .05), (0, .05)]] * 8, "enamel", RT)
    # light bar
    b, fz, zz = "beacon", 1.10, 2.735
    cube(M, 0, fz, zz - .012, 1.62, .25, .030, "black_", .010, 2)
    for i, (x, w, m) in enumerate(((-.62, .36, "bluel"), (-.22, .36, "bluelit"), (.0, .06, "black_"), (.22, .36, "bluel"), (.62, .36, "bluelit"))):
        box(M, (g3(x, fz, zz + .050), X_, Y_, Z_), (w * K, .235 * K, .100 * K), m, b if m == "bluelit" else RT, .030 * K, 4, taper=(.96, .80))
    for s in (-1, 1):
        cube(M, s * .62, fz - .02, BZ1 + .01, .06, .20, .05, "steel", .006)
    # roof things: vent, aerial, aircon
    cube(M, .0, -.55, BZ1 + .075, .78, .90, .15, "white_", .035, 3, taper=(.93, .93))
    pan(M, S, 0, -.55, BZ1 + .150, .60, .70, "black_", lambda d: [d.groove(np.abs(d.y - (i - 7) * .042 * K), .010 * K, .004) for i in range(15)], .006, "up", bev=.002)
    turnpart(M, [(.16, 0), (.17, .012), (.17, .05), (.13, .085), (0, .095)], (.45, -2.0, BZ1), Z_, "white_", 26)
    run(M, [(-.6, -1.7, BZ1), (-.6, -1.72, BZ1 + .35), (-.58, -1.80, BZ1 + .72)], .004, "black_", 6)
    turnpart(M, [(.022, 0), (.020, .03), (.008, .06)], (-.6, -1.7, BZ1), Z_, "black_", 12)
    # chassis: rails, tank, exhaust, axles, bumper step, plates and tail lamps
    for s in (-1, 1):
        beam(M, (s * .42, -3.0, .50), (s * .42, 2.75, .50), .07, .15, "rusty", "box", bev=.008)
        cube(M, s * .80, -3.055, .62, .42, .06, .15, "black_", .012, 2)
        for i, m in enumerate(("lamp_", "amber", "white_")):
            box(M, (g3(s * (.93 - .115 * i), -3.093, .62), X_, Y_, Z_), (.100 * K, .022 * K, .095 * K), m, RT, .010 * K, 2)
        box(M, (g3(s * .985, -3.022, 1.62), X_, Y_, Z_), (.060 * K, .030 * K, .52 * K), "lamp_", RT, .012 * K, 2)
        box(M, (g3(s * .985, -3.022, 2.50), X_, Y_, Z_), (.075 * K, .035 * K, .18 * K), "bluelit" if s > 0 else "bluel", "beacon" if s > 0 else RT, .012 * K, 3)
        prism(M, [(-.13, 0), (.13, 0), (.13, .34), (-.13, .34)], X_, Z_, .010, (s * .92, RA_ - .54, .16), "hose", .003)
    cube(M, 0, -3.20, .40, 1.30, .28, .045, "steel", .008, 2)
    pan(M, S, 0, -3.20, .4235, 1.26, .25, "steel", lambda d: treads(d), .002, "up", bev=.0006, step=.2)
    pan(M, S, 0, -3.342, .40, 1.28, .042, "enamel", lambda d: hazard(d, d.rim, .14 * K, 45), .002, "back", bev=.0006)
    for s in (-1, 1):
        beam(M, (s * .42, -3.0, .42), (s * .42, -3.32, .39), .05, .07, "rusty", "box", bev=.006)
    cube(M, 0, -3.06, .55, .56, .03, .14, "black_", .006)
    pan(M, S, 0, -3.077, .555, .50, .108, "yellow_", lambda d: (d.groove(np.abs(d.rim - .006 * K), .003 * K, .0008), d.text("EB 112 AM", 0, 0, .062 * K, 0, "decal")), .003, "back", bev=.001)
    cube(M, -.62, -.10, .46, .42, .90, .30, "black_", .05, 3)                    # tank
    run(M, [(.25, 1.4, .36), (.25, .2, .34), (.60, -.3, .34), (.62, -1.0, .36), (.62, -1.35, .50)], .030, "rusty", 10, .10)
    turnpart(M, [(.075, -.30), (.085, -.27), (.085, .27), (.075, .30)], (.60, -.35, .34), g3v(0, 1) , "rusty", 18)
    for f in (FA, RA_):
        run(M, [(-.80, f, WR), (.80, f, WR)], .045 if f < 0 else .030, "rusty", 12)
        if f < 0:
            turnpart(M, [(.05, -.17), (.13, -.09), (.15, 0), (.13, .09), (.05, .17)], (0, f, WR), X_, "rusty", 20)
        for s in (-1, 1):
            if f < 0:
                for i in range(4):
                    run(M, [(s * .50, f - .50 + .07 * i, .50 - .02 * i), (s * .50, f, WR + .075 - .016 * i), (s * .50, f + .50 - .07 * i, .50 - .02 * i)], .011, "rusty", 6, .10)
            else:
                run(M, [(s * .50, f, WR), (s * .46, f, .78)], .042, "rusty", 10)
    cube(M, 0, FA + .1, .52, .75, .85, .40, "rusty", .06, 2)                     # what hangs below the engine
    for s in (-1, 1):                                                         # wheels
        tyre(M, (s * .88, FA, WR - (.055 if s < 0 else 0)), WR, .215, s, 1.0 if s < 0 else .12, ("hose", "steel"), 8, steer=11)
        tyre(M, (s * .87, RA_, WR), WR, .215, s, .15, ("hose", "steel"), 8)


def shifted(art, dx, dz):
    """Draw as if the sheet's middle were somewhere else."""
    def f(d):
        d.y = d.y + dz * K
        d.x = d.x + dx * K
        t = d.t
        art(d)
        d.y = d.y - dz * K
        d.x = d.x - dx * K
    return f


def treads(d):
    for i in range(-20, 21):
        for j in (-1, 0, 1):
            a = 45 if (i + j) % 2 else -45
            d.raise_(d.box((i * .031) * K, j * .075 * K, .034 * K, .008 * K, a), .0022, .001 * K)
    d.scrapes(20, (.04 * K, .2 * K), (.001 * K, .003 * K))


def inside(M, S):
    """What you see through the back doors."""
    w, z0, z1, f0, f1 = 1.03, .70, 2.60, BX0 + .04, BX1 - .08
    L, fm = f1 - f0, (f0 + f1) / 2
    def floor_(d):
        d.scuffs(26, (.05 * K, .4 * K)), d.stain(.2 * K, -1.0 * K, .30 * K, .8), d.stain(-.3 * K, .6 * K, .2 * K, .6)
        for s in (-1, 1):
            d.groove(np.abs(d.x - s * .27 * K), .004 * K, .001, .6)
    pan(M, S, 0, fm, z0 - .02, 2 * w, L, "vinyl2", floor_, .02, "up", bev=.004, step=.4, seed=80)
    pan(M, S, 0, fm, z1 + .02, 2 * w, L, "cream", None, .02, "down", bev=.004, step=.4)
    for s, look in ((1, "left"), (-1, "right")):
        pan(M, S, s * (w + .02), fm, (z0 + z1) / 2, L, z1 - z0, "cream", lambda d: (d.scuffs(12, (.05 * K, .3 * K)), d.groove(np.abs(d.y - .1 * K), .004 * K, .001)), .02, look, bev=.004, step=.4)
        run(M, [(s * .42, f0 + .15, z1 - .03), (s * .42, f1 - .3, z1 - .03)], .014, "steel", 9)
        for f in np.linspace(f0 + .2, f1 - .35, 4):
            run(M, [(s * .42, f, z1 + .01), (s * .42, f, z1 - .03)], .010, "steel", 6)
    pan(M, S, 0, f1, (z0 + z1) / 2, 2 * w, z1 - z0, "cream", lambda d: (d.groove(np.abs(d.box(.35 * K, -.05 * K, .62 * K, 1.6 * K, 0, .05 * K)), .006 * K, .002), d.text("NO SMOKING", -.45 * K, .55 * K, .05 * K, 0, "decal")), .02, "back", bev=.004, step=.4, rear=("black_", None))
    for x in (-.16, .16):
        cube(M, x, fm - .1, z1 - .004, .14, L * .72, .012, "tube" if x < 0 else "white_", .004, 2)
    # lockers down the left wall, worktop, monitor, drawers
    x = -w + .19
    cube(M, x, .05, z0 + .42, .38, 1.60, .84, "cream", .010, 2)
    cube(M, x + .01, .05, z0 + .855, .42, 1.64, .030, "steel", .006, 2)
    for i in range(3):
        for j in range(2):
            pan(M, S, x + .1905, .05 + (i - 1) * .52, z0 + .22 + .40 * j, .49, .37, "white_", lambda d: (d.sink(d.box(0, .11 * K, .13 * K, .026 * K, 0, .010 * K), .008, .003)), .012, "right", bev=.003, seed=90 + i + 3 * j)
    for i in range(5):                                                        # wall cupboards with sliding fronts
        f = f0 + .42 + i * .66
        cube(M, -w + .15, f, 2.22, .30, .64, .46, "cream", .008, 1)
        pan(M, S, -w + .301, f, 2.22, .60, .42, "white_", lambda d, i=i: (d.groove(np.abs(d.x), .005 * K, .002), d.sink(d.box(-.05 * K, 0, .03 * K, .12 * K, 0, .01 * K), .006, .002), d.text(("AIRWAY", "BURNS", "TRAUMA", "DRIPS", "PAEDS")[i], 0, .13 * K, .034 * K, 0, "decal", .17)), .010, "right", bev=.002)
    q = place((-w + .24, -.35, z0 + .875), 118)
    box(M, (g3(*q(0, 0, .15)), q.X, q.F, q.Z), (.36 * K, .20 * K, .28 * K), "yellow_", RT, .030 * K, 3)
    face(M, S, g3(*q(-.05, .1005, .165)), q.X, q.Z, .20 * K, .15 * K, "screen", lambda d: (d.paint("glow", -np.ones_like(d.x), .06), d.paint("glow", d.path([(-.095 * K, 0), (.095 * K, 0)]) - .0012 * K, 1.0), d.text("NO SIGNAL", 0, .045 * K, .016 * K, 0, "glow", .18)), .001 * K, bone=RT, bev=.0004 * K, step=.1 * K)
    for i in range(4):
        turnpart(M, [(.014, 0), (.014, .010), (.010, .014), (0, .015)], q(.115, .100, .07 + .055 * i), unit(q.F), "black_", 12)
    run(M, [q(-.15, .06, .28), q(-.13, .03, .34), q(.13, .03, .34), q(.15, .06, .28)], .012, "black_", 8, .03)
    # two seats on the right wall, belts hanging; oxygen bottles by the door
    for f in (-.30, -1.05):
        cushion(M, place((w - .27, f, z0 + .46), 90), .48, .46, .11, "seatc", 1.0, ("seatc", .0040), 5, (), .0025, 14)
        cushion(M, basis((w - .07, f, z0 + .84), (0, 1, 0), (0, 0, 1)), .48, .62, .10, "seatc", 1.0, ("seatc", .0040), 6, (), .0025, 14)
        cube(M, w - .26, f, z0 + .21, .30, .30, .40, "steel", .02, 2)
        run(M, [(w - .10, f + .2, z0 + 1.15), (w - .14, f + .16, z0 + .75), (w - .22, f + .10, z0 + .53), (w - .40, f + .02, z0 + .52), (w - .50, f + .04, z0 + .30)], .010, "black_", 6, .06)
    for i in range(2):
        c = (w - .14, f0 + .22 + .23 * i, z0)
        turnpart(M, [(.085, .02), (.095, .05), (.095, .78), (.075, .86), (.030, .90), (.030, .95)], c, Z_, "o2", 22)
        turnpart(M, [(.034, .94), (.040, .95), (.040, .99), (.020, 1.0)], c, Z_, "steel", 14)
        for z in (.25, .62):
            turnpart(M, [(.099, -.02), (.102, -.015), (.102, .015), (.099, .02)], (c[0], c[1], z0 + z), Z_, "black_", 22, caps=(False, False))
    # a bag of saline still swinging from the rail, a kit bag thrown open, wrappers
    kitbag(M, S, (-.35, -2.55, z0), 24)
    # rails the stretcher runs in
    for s in (-1, 1):
        beam(M, (s * .24, f0 + .02, z0 + .012), (s * .24, -.8, z0 + .012), .07, .024, "steel", "C" if "C" in OUTLINES else "box", bev=.002)
    # cab: seats, dashboard, wheel, seen through the glass
    pan(M, S, 0, 1.75, .58, 1.80, 1.50, "black_", None, .03, "up", bev=.01)
    for x_ in (-.45, .45):
        cushion(M, place((x_, 1.30, .92), 180), .52, .50, .14, "seatc", 1.0, ("seatc", .0040), 7, (), .0025, 14)
        cushion(M, basis((x_, 1.08, 1.32), (1, 0, 0), (0, -.17, 1)), .50, .74, .13, "seatc", 1.0, ("seatc", .0040), 8, (), .0025, 14)
        cushion(M, basis((x_, 1.02, 1.80), (1, 0, 0), (0, -.17, 1)), .27, .18, .10, "seatc", .6, ("seatc", .0030), 9, (), .0025, 10)
        cube(M, x_, 1.28, .72, .40, .42, .28, "black_", .03, 2)
    prism(M, [(2.52, .75), (2.05, .80), (1.94, .95), (1.96, 1.18), (2.06, 1.30), (2.42, 1.32), (2.52, 1.20)], g3v(0, 1), Z_, 1.76, (.88, 0, 0), "black_", .03, 2)
    steering(M, (-.45, 1.86, 1.22), r=.20, tilt=52, mat="black_", bent=0)
    pan(M, S, .02, 1.945, 1.10, .28, .19, "screen", lambda d: (d.paint("glow", -np.ones_like(d.x), .05), d.text("CALL 4471", 0, .03 * K, .026 * K, 0, "glow", .18), d.text("ST ANNES", 0, -.02 * K, .022 * K, 0, "glow", .18)), .004, "back", bev=.001)


def kitbag(M, S, p, yaw):
    q = place(p, yaw)
    cushion(M, place(q(0, 0, .11), yaw), .46, .30, .22, "red_c", 1.0, ("trim_c", .0050), 11, ((.05, .02, .10, .05),), .0045, 18)
    run(M, [q(-.12, .05, .21), q(-.10, .03, .27), q(.10, -.03, .27), q(.12, -.05, .21)], .011, "trim_c", 7, .03)
    for i in range(3):
        turnpart(M, [(.004, -.045), (.030, -.045), (.030, .045), (.004, .045)], q(.30 + .05 * i, .16 - .10 * i, .030), g3v(math.cos(i), math.sin(i)), "white_", 16)


def reardoor(M, S, s, deg, bone):
    """One leaf: hinge at the corner post, chevrons outside, trim inside."""
    a = rad(deg)
    D, N_ = g3v(-s * math.cos(a), -math.sin(a)), g3v(s * math.sin(a), -math.cos(a))
    w, z0, z1, t = .905, .66, 2.56, .055
    o = g3(s * .925, BX0 - .012, 0)
    at = lambda u, z, n=0.0: o + D * (u * K) + Z_ * (z * K) + N_ * (n * K)
    R = lambda v: (v[0] / K, -v[1] / K, v[2] / K)
    zm, h = (z0 + z1) / 2, z1 - z0
    wz, wh, ww = 2.08, .62, .56
    # skin round a window opening: four strips outside, four inside
    um = w / 2 + .01
    def chev(cx, cz):
        def art(d):
            d.x = d.x + cx * K * (1 if float(np.cross(Z_, N_) @ D) > 0 else -1)
            d.y = d.y + cz * K
            up = d.y / K + zm
            k = d.x * -s * (1 if float(np.cross(Z_, N_) @ D) > 0 else -1) * (-s)
            v = np.mod((d.y + k * 1.0) / (.30 * K), 1.0)
            low = (1.62 - up) * K
            d.paint("accent", np.maximum(-low, np.abs(v - .25) * .30 * K - .075 * K), 1.0, .001)
            d.paint("decal", np.maximum(-low, np.abs(v - .75) * .30 * K - .075 * K), 1.0, .001)
            livery()(d)
        return art
    frame = [(um, (z0 + wz - wh / 2) / 2, w, wz - wh / 2 - z0), (um, (wz + wh / 2 + z1) / 2, w, z1 - wz - wh / 2), ((um - w / 2 + um - ww / 2) / 2, wz, (w - ww) / 2, wh), ((um + w / 2 + um + ww / 2) / 2, wz, (w - ww) / 2, wh)]
    for i, (u, z, fw, fh) in enumerate(frame):
        face(M, S, at(u, z, 0), np.cross(Z_, N_), Z_, fw * K, fh * K, "enamel", chev(u - um, z - zm), .010 * K, bone=bone, bev=.0015 * K, step=.25 * K, seed=120 + i)
        face(M, S, at(u, z, -t), np.cross(Z_, -N_), Z_, fw * K, fh * K, "cream", (lambda d: (d.groove(np.abs(d.box(0, 0, d.w - .10 * K, d.t - .10 * K, 0, .05 * K)), .006 * K, .002), hazard(d, np.abs(d.y - .40 * d.t) - .045 * K, .12 * K, 45), d.scuffs(12, (.05 * K, .3 * K)))) if i == 0 else None, .008 * K, bone=bone, bev=.0015 * K, step=.25 * K)
    for u, z, bw, bh in ((um - w / 2 + .012, zm, .024, h), (um + w / 2 - .012, zm, .024, h), (um, z0 + .012, w, .024), (um, z1 - .012, w, .024), (um - ww / 2, wz, .02, wh), (um + ww / 2, wz, .02, wh), (um, wz - wh / 2, ww, .02), (um, wz + wh / 2, ww, .02)):
        box(M, (at(u, z, -t / 2 + .001), D, N_, Z_), (bw * K, (t + .010) * K, bh * K), "black_", bone, .003 * K, 1)
    pane(S, [R(at(um - ww / 2, wz - wh / 2, -t / 2)), R(at(um + ww / 2, wz - wh / 2, -t / 2)), R(at(um + ww / 2, wz + wh / 2, -t / 2)), R(at(um - ww / 2, wz + wh / 2, -t / 2))], bone)
    for z in (z0 + .22, zm, z1 - .22):                                        # hinges
        turnpart(M, [(.016, -.06), (.018, -.055), (.018, .055), (.016, .06)], R(at(-.004, z, .012)), Z_, "steel", 12, bone)
        box(M, (at(.055, z, .014), D, N_, Z_), (.11 * K, .008 * K, .07 * K), "steel", bone, .002 * K, 1)
    # grab rail, latch bar with its two hooks
    run(M, [R(at(.80, .98, -t)), R(at(.80, 1.0, -t - .055)), R(at(.80, 1.62, -t - .055)), R(at(.80, 1.64, -t))], .014, "yellow_", 9, .03, bone)
    run(M, [R(at(.865, z0 + .06, .022)), R(at(.865, z1 - .06, .022))], .011, "steel", 9, 0, bone)
    for z in (z0 + .10, 1.15, z1 - .10):
        box(M, (at(.865, z, .016), D, N_, Z_), (.05 * K, .030 * K, .06 * K), "steel", bone, .004 * K, 1)
    box(M, (at(.80, 1.36, .026), D, N_, Z_), (.16 * K, .026 * K, .040 * K), "black_", bone, .008 * K, 2)


def backframe(M, S):
    """Rubber-edged opening the doors close on."""
    for s in (-1, 1):
        cube(M, s * .985, BX0 + .02, 1.62, .11, .05, 2.02, "enamel", .006)
        cube(M, s * .935, BX0 - .002, 1.61, .022, .022, 1.92, "hose", .006, 2)
    cube(M, 0, BX0 + .02, 2.635, 2.06, .05, .11, "enamel", .006)
    cube(M, 0, BX0 - .002, 2.572, 1.86, .022, .022, "hose", .006, 2)
    cube(M, 0, BX0 + .0, .655, 1.92, .07, .05, "steel", .006)
    pan(M, S, 0, BX0 - .006, 2.640, 1.20, .085, "enamel", lambda d: d.text("AMBULANCE", 0, 0, .062 * K, 0, "decal", .19), .002, "back", bev=.0005)


def stretcher(M, S):
    b, x, yaw = "stretcher", .04, 3.0
    q = place((x, -3.12, 0), yaw)                                             # its middle; b runs toward the cab
    zt = 1.03
    W, L = .56, 1.92
    # deck and side rails
    ring = [(-W / 2, -L / 2 + .06), (-W / 2 + .07, -L / 2), (W / 2 - .07, -L / 2), (W / 2, -L / 2 + .06), (W / 2, L / 2 - .06), (W / 2 - .07, L / 2), (-W / 2 + .07, L / 2), (-W / 2, L / 2 - .06), (-W / 2, -L / 2 + .06)]
    run(M, [q(a, c, zt) for a, c in ring], .017, "yellow_", 10, .05, b)
    run(M, [q(a * .92, c * .985, zt - .16) for a, c in ring], .015, "steel", 10, .05, b)
    for s in (-1, 1):
        for c in (-.75, -.25, .25, .75):
            run(M, [q(s * W / 2, c, zt), q(s * W / 2 * .92, c, zt - .16)], .011, "steel", 8, 0, b)
    for i in range(7):
        c = -L / 2 + .16 + i * .265
        box(M, (g3(*q(0, c, zt + .004)), q.X, q.F, q.Z), (W * K, .05 * K, .010 * K), "steel", b, .002 * K, 1)
    # legs: the outer pair stands on the road, the inner pair is still folded
    for s in (-1, 1):
        run(M, [q(s * .24, -.72, .16), q(s * .24, -.10, zt - .16)], .015, "yellow_", 10, 0, b)
        run(M, [q(s * .22, -.05, .30), q(s * .22, -.80, zt - .16)], .013, "yellow_", 10, 0, b)
        run(M, [q(s * .22, .20, zt - .20), q(s * .22, .86, zt - .205)], .013, "yellow_", 10, 0, b)
        caster(M, q(s * .24, -.74, 0), yaw + (20 if s > 0 else -35), b, .075)
        caster(M, q(s * .22, .84, zt - .33), yaw + 4, b, .055, short=True)
    run(M, [q(-.24, -.72, .19), q(.24, -.72, .19)], .012, "steel", 8, 0, b)
    run(M, [q(-.24, -.40, .50), q(.24, -.40, .50)], .012, "steel", 8, 0, b)
    # mattress: flat part and a raised head part (head goes in first)
    P1 = q(0, -.30, zt + .062)
    b1 = cushion(M, place(P1, yaw + 90), 1.28, .54, .085, "seatc", 1.0, ("seatc", .0040), 3, ((-.2, .05, .14, .012),), .0028, 26, b)
    tilt = 34
    c, k = math.cos(rad(tilt)), math.sin(rad(tilt))
    Fd = (q(0, 1, 0)[0] - q(0, 0, 0)[0], q(0, 1, 0)[1] - q(0, 0, 0)[1])
    q2 = basis(q(0, .36 + .30 * c, zt + .05 + .30 * k), (Fd[1], -Fd[0], 0), (Fd[0] * c, Fd[1] * c, k))
    cushion(M, q2, .54, .62, .085, "seatc", 1.0, ("seatc", .0040), 4, (), .0028, 22, b)
    q3 = basis(q(0, .36 + .44 * c - .10 * k, zt + .05 + .44 * k + .085), (Fd[1], -Fd[0], 0), (Fd[0] * c, Fd[1] * c, k))
    cushion(M, q3, .46, .30, .10, "linen", 0.0, ("linen", .0024), 6, ((.02, .0, .10, .03),), .0050, 24, b)
    run(M, [q(-.20, .62, zt + .02), q(-.20, .74, zt + .24)], .010, "steel", 7, 0, b)
    run(M, [q(.20, .62, zt + .02), q(.20, .74, zt + .24)], .010, "steel", 7, 0, b)
    # straps: one done up, one hanging
    for cc, done in ((-.62, True), (-.12, False)):
        if done:
            strapline(M, [q(-W / 2 - .01, cc, zt - .02), q(-W / 2 - .012, cc, zt + .07), q(-.16, cc, zt + .122), q(.16, cc, zt + .122), q(W / 2 + .012, cc, zt + .07), q(W / 2 + .01, cc, zt - .02)], .05, "black_", q.F, b)
            box(M, (g3(*q(.05, cc, zt + .130)), q.X, q.F, q.Z), (.075 * K, .060 * K, .018 * K), "lamp_", b, .005 * K, 2)
        else:
            strapline(M, [q(W / 2 + .01, cc, zt + .02), q(W / 2 + .035, cc, zt - .10), q(W / 2 + .03, cc + .02, zt - .30), q(W / 2 + .05, cc + .03, zt - .52)], .05, "black_", q.F, b)
            box(M, (g3(*q(W / 2 + .052, cc + .032, zt - .55)), q.X, q.F, q.Z), (.018 * K, .060 * K, .075 * K), "steel", b, .005 * K, 2)
    # foil blanket and grey blanket slid off toward the road
    Pt, F, flat = crumpled(1.30, 1.10, 46, 40, q(-.16, -.52, 0)[:2], (.62, .74), zt + .40, 9, .06, 84)
    Pt = drop_cloth(Pt, F, [b1, solid_box(*q(0, -.1, zt - .06), .60, 1.80, .17)], 75, stiff=1.8, weight=.45, gap=.007, floor=.004, seed=3)
    cloth_part(M, Pt, F, flat, "blanket", .0050, b)


def strapline(M, P, w, mat, wide, b):
    """Webbing along points; wide: the direction its width lies in."""
    P = np.array([g3(*p) for p in P])
    n = 4 * (len(P) - 1) + 1
    k = np.linspace(0, 1, len(P))
    C = np.array([hermite(list(k), [list(p) for p in P], t) for t in np.linspace(0, 1, n)])
    T = np.gradient(C, axis=0)
    W_ = unit(np.array(wide, float))
    R = []
    for c, t in zip(C, T):
        u = unit(np.cross(W_, t))
        R.append([c + W_ * a * w / 2 * K + u * h * .0016 * K for a, h in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    grid_tube(M, R, mat, b)


def caster(M, p, yaw, b, r, short=False):
    q = place(p, yaw)
    h = 2 * r + .035
    if not short:
        turnpart(M, [(.018, h), (.018, h + .03)], q(0, 0, 0), Z_, "steel", 12, b)
    for s in (-1, 1):
        prism(M, [(-.022, h), (.022, h), (.030, r), (.012, r - .014), (-.006, r)], q.F, q.Z, .004, q(s * .021 + .002, 0, 0), "steel", .001, 1, b)
    box(M, (g3(*q(0, 0, h)), q.X, q.F, q.Z), (.050 * K, .050 * K, .008 * K), "steel", b, .002 * K, 1)
    turnpart(M, [(r * .55, -.013), (r * .92, -.016), (r, -.009), (r, .009), (r * .92, .016), (r * .55, .013), (.010, .012), (.010, -.012)], q(0, .010, r), q.X, "hose", 24, b, caps=(False, False))


def build_ambulance():
    def whole(M, S):
        S_[0] = S
        cabpart(M, S), boxbody(M, S), backframe(M, S)
    bones = [(RT, None, (0, 0, .3), (0, 0, 1.2)), ("door_l", RT, (-.925, BX0 - .012, .66), (-.925, BX0 - .012, 1.6)), ("door_r", RT, (.925, BX0 - .012, .66), (.925, BX0 - .012, 1.6)), ("stretcher", RT, (.04, -3.12, 1.0), (.04, -2.6, 1.0)), ("beacon", RT, (0, 1.10, 2.73), (0, 1.10, 3.0))]
    paints = {"red_": ((.44, .035, .026), (.34, .026, .020)), "yellow_": ((.62, .40, .035), (.50, .31, .028)), "white_": ((.60, .60, .585), (.50, .50, .485)), "black_": ((.030, .030, .032), (.020, .020, .022)), "alu": ((.56, .57, .58), (.46, .47, .48)), "cream": ((.520, .515, .480), (.430, .425, .392)),
              "amber": ((.72, .26, .02), (.60, .20, .015)), "lamp_": ((.46, .020, .016), (.34, .014, .012)), "bluel": ((.018, .090, .420), (.014, .070, .330)), "o2": ((.055, .058, .060), (.042, .044, .046)), "mirror_": ((.62, .64, .66), (.54, .56, .58)), "vinyl2": ((.110, .150, .170), (.085, .118, .135)), "frost": ((.72, .75, .76), (.62, .66, .67))}
    return build_place("Abandoned Ambulance", 2.65, {"ambulance_body": whole, "ambulance_inside": inside, "ambulance_loose": lambda M, S: (reardoor(M, S, -1, 104, "door_l"), reardoor(M, S, 1, 158, "door_r"), stretcher(M, S))}, bones, glass=((.05, .09, .10), .26), res=1050, use=("rusty", "rustbare", "screen"), paints=paints,
                       lamps_={"tube": (.85, .93, 1.0), "bluelit": (.06, .28, 1.0)}, screen=((.25, .85, .60), (1.0, .30, .08)),
                       cloths=dict(seatc=((.230, .075, .022), (.330, .115, .036)), linen=((.480, .500, .500), (.570, .590, .590)), blanket=((.150, .165, .185), (.215, .232, .255)), red_c=((.360, .034, .028), (.460, .052, .042)), trim_c=((.42, .44, .42), (.54, .56, .53))),
                       paint=((.600, .605, .590), (.500, .505, .490)), accent=((.560, .640, .030), (.460, .530, .024)), mark=(.400, .030, .022), wear=.010, dusty=.55, dustcol=(.42, .37, .29))


if __name__ == "__main__":
    finish(build_ambulance(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
