# needs: home
# ============================================================================
#  SCHOOL FIELD  (id: school_field)   10 m wide, 6 m deep
#  Worn grass with painted lines, a goal whose net is torn and hanging, a
#  chain-link fence somebody cut through, a bench and a bin on its side.
#  Bones: root, bin
# ============================================================================
ID = "school_field"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
GX, GW, GH, GF, GB = -.70, 4.90, 2.0, 2.05, .75                                 # goal: middle, width, height, mouth, back
BARE = [(-.7, 2.45, 1.7, .75), (-.7, 3.9, .55, .35), (3.6, 1.7, 1.0, .45), (3.4, 4.6, .7, .5), (-4.1, 4.4, .6, .7)]   # where feet wore the grass off


def hump(x, f):
    P = np.array([[x * .55, f * .55, .2]])
    z = .050 * (float(fbm(P, 4, 7)[0]) - .5) + .020 * math.sin(x * 1.3 + f)
    for a, b, rx, rf in BARE:
        z -= .028 * math.exp(-((x - a) / rx) ** 2 - ((f - b) / rf) ** 2)
    return z * float(smooth(-.1, .5, f)) if f < .5 else z


def bare(x, f):
    return max(math.exp(-(((x - a) / rx) ** 2 + ((f - b) / rf) ** 2) ** 1.5) for a, b, rx, rf in BARE)


class Lawn:
    """The field as a surface: t runs from front to back, u to the right."""

    def P(self, t, u):
        return g3(u, t, hump(u, t))

    def C(self, t, u):
        return self.P(t, u) - Z_

    def N(self, t, u):
        return _normal(self, t, u, .05, .05)


def turf(d):
    X, F_ = d.x / K, (d.y / K)                                                # x to the right; y grows toward the fence
    f = 3.0 - F_
    d.m["tone"] = noise2(d, .9)
    b = np.zeros_like(X)
    for a, c, rx, rf in BARE:
        b = np.maximum(b, np.exp(-((((X - a) / rx) ** 2 + ((f - c) / rf) ** 2) ** 1.3)))
    b = np.clip((b + noise2(d, .35) * .55 - .42) / .26, 0, 1)
    d.m["thread"] = b.astype(np.float32)
    worn = np.clip(.66 + noise2(d, .30) * 1.0 + noise2(d, .045) * .9, .10, 1) * (1 - .80 * b)      # chalk lines, half washed out and walked away
    def line(sd):
        m = np.clip(.5 - sd / (.016 * K), 0, 1) * worn
        d.m["trim"] = np.maximum(d.m.get("trim", 0), m).astype(np.float32)
    w = .056 * K
    line(np.abs(d.y - (3.0 - GF) * K) - w)                                    # goal line
    for s in (-1, 1):
        x = (GX + s * (GW / 2 + 1.35)) * K
        line(np.maximum(np.abs(d.x - x) - w, np.abs(d.y - (3.0 - (GF + 1.0)) * K) - 1.0 * K))
    line(np.maximum(np.abs(d.y - (3.0 - (GF + 2.0)) * K) - w, np.abs(d.x - GX * K) - (GW / 2 + 1.35 + .045) * K))
    line(np.hypot(d.x - GX * K, d.y - (3.0 - 5.3) * K) - .10 * K)
    line(np.maximum(np.abs(d.x - 4.55 * K) - w, d.y - (3.0 - .9) * K))          # touch line
    q = np.abs(np.abs(d.x - (3.1 * K + .25 * d.y + .05 * K * np.sin(d.y / K * 2))) - .72 * K) - .085 * K          # a car crossed the pitch
    d.paint("run", q, .8 * noise2(d, .2), .03 * K)
    d.sink(q, .010 * K, .04 * K)


def ground(M, S):
    plate(M, Lawn(), (6.0, 0.0), (-5, 5), -.004 * K, .004 * K, "turf", RT, bev=.002 * K, step=.34 * K, lip=.01 * K, art=turf, seed=3)
    keep, M.density = M.density, M.density * .3                                # only its edge shows under the lawn
    field(M, -5, 5, 0, 6, lambda x, f: hump(x, f) - .012, "soil", 12, 8, base=-.18)
    M.density = keep
    g = np.random.default_rng(5)
    V, F, uv = [], [], []
    n = 0
    while n < 1350:                                                            # tufts: thick along the fence and round the posts, none on the mud
        k = g.uniform()
        x, f = (g.uniform(-4.95, 4.95), g.uniform(.05, .42)) if k < .36 else (g.uniform(-4.95, 4.95), g.uniform(.1, 5.95)) if k < .93 else ((GX + g.choice([-1, 1]) * GW / 2 + g.normal(0, .09)), GF + g.normal(0, .09))
        if g.uniform() < 1.5 * bare(x, f):
            continue
        tall = .16 if f < .42 else .055
        n += 1
        for _ in range(int(g.integers(3, 6))):
            a, h, w = g.uniform(0, 6.283), tall * g.uniform(.5, 1.5), g.uniform(.004, .008)
            lean = g.uniform(.2, .9) * h
            px, pf = x + g.normal(0, .025), f + g.normal(0, .025)
            z0 = hump(px, pf) - .006
            c, s = math.cos(a), math.sin(a)
            i = len(V)
            for t, ww in ((0, 1), (.55, .8), (1, .10)):
                o = (px + c * lean * t * t, pf + s * lean * t * t, z0 + h * t)
                V += [g3(o[0] - s * w * ww, o[1] + c * w * ww, o[2]), g3(o[0] + s * w * ww, o[1] - c * w * ww, o[2])]
            u0 = g.uniform(0, 9)
            for j in range(2):
                F.append([i + 2 * j + 2, i + 2 * j + 3, i + 2 * j + 1, i + 2 * j])   # faces the sky, so its shade is that of a leaf and not of its underside
                uv.append([(u0, (j + 1) * h / 2 * K), (u0 + 8 * w * K, (j + 1) * h / 2 * K), (u0 + 8 * w * K, j * h / 2 * K), (u0, j * h / 2 * K)])   # four times wider on the picture than it is: a blade needs a few pixels
    M.add(V, F, uv, "blade", RT)
    # dandelions gone to seed, leaves blown in
    for i in range(16):
        x, f = g.uniform(-4.7, 4.7), g.uniform(.15, 5.8)
        z = hump(x, f)
        h = g.uniform(.06, .17)
        p = (x + g.normal(0, .02), f + g.normal(0, .02), z + h)
        run(M, [(x, f, z), ((x + p[0]) / 2 + .006, (f + p[1]) / 2, z + h * .6), p], .0016, "blade", 4)
        turnpart(M, [(0, -.010), (.011, -.005), (.013, .001), (.009, .008), (0, .011)], p, Z_, "fluff" if i % 3 else "flower", 8)
    leaves(M, [(x, f, hump(x, f) + .006) for x, f in [(g.uniform(-4.8, 4.8), abs(g.normal(0, .5)) + .1) for _ in range(60)] + [(g.uniform(-4.8, 4.8), g.uniform(.3, 5.8)) for _ in range(60)]], [unit(vec(g.normal(0, .3), g.normal(0, .3), 1)) for _ in range(120)], (.045, .085), 8, "deadleaf")


def goal(M, S):
    r = .038
    L, R = GX - GW / 2, GX + GW / 2
    zl, zr = hump(L, GF), hump(R, GF)
    # posts, bar (dented in the middle), back frame
    run(M, [(L, GF, zl - .05), (L, GF, GH), (GX - .3, GF, GH - .012), (GX + .10, GF, GH - .055), (GX + .6, GF, GH - .015), (R, GF, GH), (R, GF, zr - .05)], .055, "white_", 14, .07)
    for x in (L, R):
        run(M, [(x, GF - .02, GH - .02), (x, GF - .62, GH - .06), (x, GB, .06)], .024, "white_", 10, .10)
        run(M, [(x, GF, hump(x, GF) + .035), (x, GB, hump(x, GB) + .035)], .024, "white_", 10)
        for f in (GF - .5, GB + .15):                                         # ground anchors
            run(M, [(x - .06, f, .10), (x - .06, f, .07), (x + .06, f, .07), (x + .06, f, .0)], .008, "steel", 6, .02)
    run(M, [(L, GB, .06), (R, GB, .06)], .024, "white_", 10)
    for x in (L, R):
        cube(M, x, GF, .55, .125, .125, .05, "black_", .008, 2)
    pan(M, S, L + .0, GF + .0565, 1.30, .080, .17, "yellow_", lambda d: (warn(d, 0, .045, .026), [d.paint("decal", d.box(0, (-.018 - .013 * i) * K, .055 * K, .0045 * K)) for i in range(4)]), .001, bev=.0003, step=.1)
    sandweight(M, (R - .45, GB + .05), 6), sandweight(M, (L + .60, GB + .02), -10)
    # the net: knotted cord laid out as a sheet, hung on the frame and let go
    s = .125
    nx, nb, nt = int(GW / s), 15, 5
    prof = [(GF - .02 - .60 * i / nt, GH - .03 - .04 * i / nt) for i in range(nt + 1)] + [(GF - .62 + (GB - GF + .62) * j / nb, GH - .06 - (GH - .12) * j / nb) for j in range(1, nb + 1)]
    m = len(prof)
    gone = lambda x, k: ((x - GX - .95) / .62) ** 2 + ((k - 11) / 4.6) ** 2 < 1 or (x > GX + 1.25 and x < GX + 1.38 and k > 11) or ((x - GX + 1.7) / .22) ** 2 + ((k - 14) / 2.0) ** 2 < 1
    ids, V = {}, []
    for k in range(m):
        for i in range(nx + 1):
            x = L + GW * i / nx
            if not gone(x, k):
                ids[(i, k)] = len(V)
                V.append((x, prof[k][0], prof[k][1]))
    Fa = [(ids[(i, k)], ids[(i + 1, k)], ids[(i + 1, k + 1)], ids[(i, k + 1)]) for k in range(m - 1) for i in range(nx) if all(q in ids for q in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)))]
    loose = lambda i: 20 <= i <= 27                                           # here the hooks let go of the bar
    pins = [ids[(i, 0)] for i in range(0, nx + 1, 2) if (i, 0) in ids and not loose(i)] + [ids[(i, k)] for i in (0, nx) for k in range(0, m, 2) if (i, k) in ids] + [ids[(i, m - 1)] for i in range(0, nx + 1, 3) if (i, m - 1) in ids and not 22 < i < 34]
    sides = []
    for e, x in ((0, L), (nx, R)):                                            # end pieces
        for k in range(m):
            f0 = prof[k][0]
            zz = prof[k][1]
            row = [ids.get((e, k))]
            j = 1
            while GF - .03 > f0 + j * s:
                row.append(len(V)), V.append((x, f0 + j * s, zz)), pins.append(len(V) - 1) if GF - .03 <= f0 + (j + 1) * s and k % 2 == 0 else None
                j += 1
            sides.append((e, k, row))
    P = np.array(V)
    f2 = list(Fa)
    for (e, k, a), (e2, k2, b) in zip(sides, sides[1:]):
        if e == e2:
            for j in range(min(len(a), len(b)) - 1):
                q = (a[j], a[j + 1], b[j + 1], b[j])
                if None not in q:
                    f2.append(q)
    used = {v for q in f2 for v in q}
    keep = sorted(used)
    mp = {v: i for i, v in enumerate(keep)}
    P = drop_cloth([V[v] for v in keep], [tuple(mp[v] for v in q) for q in f2], [], 42, pins=[mp[v] for v in pins if v in mp], stiff=.6, weight=.5, gap=.01, floor=.012, seed=2, grip=40.0)
    at = lambda v: tuple(P[mp[v]])
    links = set()
    for q in f2:
        for a, b in zip(q, q[1:] + q[:1]):
            links.add((min(a, b), max(a, b)))
    cords(M, links, at, .0032, "cord_")
    g = np.random.default_rng(3)                                              # frayed ends round the holes
    for v in used:
        x, f, z = V[v]
        k = min(range(m), key=lambda k: abs(prof[k][0] - f) + abs(prof[k][1] - z))
        if any(gone(x + a, k + b) for a, b in ((s, 0), (-s, 0), (0, 1), (0, -1))) and g.uniform() < .75:
            p = np.array(at(v))
            l = g.uniform(.05, .22)
            run(M, [tuple(p), tuple(p + (g.normal(0, .02), g.normal(0, .02), -l * .5)), tuple(p + (g.normal(0, .035), g.normal(0, .035), -l))], .0026, "cord_", 3)
    for i in range(0, nx + 1, 2):                                             # hooks along the bar, some empty
        x = L + GW * i / nx
        turnpart(M, [(.057, -.010), (.062, -.006), (.062, .006), (.057, .010)], (x, GF, GH - .003 - (.05 * math.exp(-((x - GX - .10) / .32) ** 2))), X_, "black_", 12, caps=(False, False))


def cords(M, links, at, r, mat):
    """Net cord: one three-sided tube per mesh side, thickened at the knots."""
    V, F, uv = [], [], []
    for a, b in links:
        p, q = g3(*at(a)), g3(*at(b))
        d = unit(q - p)
        u = unit(np.cross(d, vec(.31, .77, .55)))
        w = np.cross(d, u)
        i = len(V)
        for c in (p, q):
            V += [c + (u * math.cos(k) + w * math.sin(k)) * r * K for k in (0, 2.094, 4.189)]
        L = float(np.linalg.norm(q - p))
        for k in range(3):
            e = (k + 1) % 3
            F.append([i + k, i + e, i + 3 + e, i + 3 + k])
            uv.append([(k * .01, 0), (k * .01 + .01, 0), (k * .01 + .01, L * .4), (k * .01, L * .4)])
    M.add(V, F, uv, mat, RT)


def sandweight(M, p, yaw):
    q = place((*p, hump(*p) + .062), yaw)
    cushion(M, q, .44, .24, .115, "sack", .1, None, int(abs(yaw)) + 3, ((.03, 0, .10, .014),), .0055, 18, slump=.4)


def fence(M, S):
    top = 2.05
    lean = lambda x: .22 * math.exp(-((x - 3.0) / .9) ** 2)
    at = lambda x, z: (x, .10 + lean(x) * (z / top) ** 1.5 + .03 * math.sin(x * 3 + z * 2) * math.sin(math.pi * z / top) + (.34 * math.exp(-((x - 2.95) / .42) ** 2) * max(0, 1 - z / 1.15)), z)
    # cut open from the ground up, one flap folded back
    hole = lambda x, z: z < 1.05 * max(0.0, 1 - ((x - 2.75) / .40) ** 2) or (abs(x - 2.75) < .035 and z < 1.45)
    chainlink(M, -5, 5, .04, top - .03, at, .118, .0042, "steel", hole, fine=.35)
    for x in np.linspace(-5, 5, 5):
        xx = max(-4.96, min(4.96, x))
        run(M, [(xx, .06, -.05), (xx, .06, .9), at(xx, top + .02)[:1] + (at(xx, top)[1] - .04, top + .03)], .030, "galv", 12)
        turnpart(M, [(.034, 0), (.036, .006), (.030, .030), (0, .038)], (xx, at(xx, top)[1] - .04, top + .03), Z_, "galv", 12)
        turnpart(M, [(.13, -.01), (.12, .03), (.05, .055), (.03, .06)], (xx, .06, 0), Z_, "concrete", 14)
    for z in (top - .04, .10):
        P = [at(x, z) for x in np.linspace(-5, 5, 31) if z > 1 or not hole(x, z)]
        run(M, P if z > 1 else P[:22], .019 if z > 1 else .0035, "galv", 8 if z > 1 else 5)
    run(M, [at(x, 1.05) for x in np.linspace(-5, 2.55, 20)], .0032, "galv", 5)
    pan(M, S, -3.05, .135, 1.42, .80, .52, "white_", lambda d: (d.paint("accent", (.10 * K - d.y), 1.0), d.text("LINDEN LANE SCHOOL", 0, .178 * K, .052 * K, 0, "trim", .18), d.text("NO DOGS", 0, .02 * K, .105 * K, 0, "decal", .18), d.text("NO GOLF   NO DRONES", 0, -.085 * K, .046 * K, 0, "decal", .18), d.text("SPORTS DAY  14 JUNE", 0, -.175 * K, .046 * K, 0, "decal", .18), d.bolts(.03 * K, .009 * K), flake(d, .22, .10, "run", streaks=3), d.scuffs(5, (.05 * K, .2 * K))), .005, bev=.0015, step=.3, spin=-2, rear=("steel", None))
    # what blew into it: a paper chain of missing notices, a plastic bag, a child's scarf tied to the wire
    g = np.random.default_rng(2)
    for i, (x, z) in enumerate(((-1.55, 1.36), (-1.24, 1.22), (-1.52, 1.02), (.62, 1.30), (4.2, 1.5))):
        pan(M, S, x, at(x, z)[1] + .012, z, .21, .295, "paper", lambda d, i=i: (d.text(("MISSING", "MISSING", "HAVE YOU SEEN", "SAFE POINT", "MISSING")[i], 0, .115 * K, (.030 if i in (0, 1, 4) else .019) * K, 0, "decal", .19), d.paint("rubber", d.box(0, .025 * K, .115 * K, .115 * K), .55), d.paint("stain", d.disc(0, .040 * K, .026 * K), .9), d.paint("stain", np.maximum(np.hypot(d.x / 1.5, d.y + .045 * K) - .034 * K, -(d.y + .034 * K)), .9), [d.paint("decal", d.box(-.01 * K, (-.062 - .012 * j) * K, .14 * K, .0035 * K), .7) for j in range(5)]), .0008, bev=.0002, step=.07, lip=.002, tilt=g.uniform(-6, 2), spin=g.uniform(-7, 7), seed=40 + i, rear=True)
    strapz(M, [(-1.98, .125, 1.58), (-1.98, .150, 1.40), (-1.95, .160, 1.16), (-1.90, .150, .98)], .10, "scarf")


def strapz(M, P, w, mat):
    C = np.array([hermite([i / (len(P) - 1) for i in range(len(P))], [list(p) for p in P], t) for t in np.linspace(0, 1, 13)])
    R = []
    for i, c in enumerate(C):
        ww = w * (.45 + .55 * min(1, i / 4))
        R.append([g3(c[0] + a * ww / 2, c[1] + .010 * math.sin(a * 4 + i * .6) + h * .004, c[2]) for a, h in ((-1, -1), (-.33, -1), (.33, -1), (1, -1), (1, 1), (.33, 1), (-.33, 1), (-1, 1))])
    grid_tube(M, R, mat, RT)
    for j in range(9):
        x = C[-1][0] + (j - 4) * w / 9
        run(M, [(x, C[-1][1], C[-1][2]), (x + .003, C[-1][1] + .004, C[-1][2] - .045)], .0022, mat, 4)


def bench(M, S):
    q = place((3.45, 1.12, hump(3.45, 1.12)), -7, 0, 1.2)
    F = lambda *v: g3(*q(*v))
    for s in (-.62, .62):                                                     # cast ends
        P = [(-.24, 0), (-.18, 0), (-.13, .36), (.17, .37), (.21, 0), (.27, 0), (.23, .43), (-.12, .43), (-.28, .86), (-.34, .85), (-.19, .40)]
        prism(M, P, q.F, q.Z, .040, q(s + (.0), 0, 0), "black_", .005, 1)
        for a in (-.21, .24):
            cube(M, *q(s + .02, a, .008), .12, .10, .016, "black_", .003, yaw=-7)
            bolts_on(M, [q(s - .018, a, .016)], Z_, .009, .010)
    g = np.random.default_rng(7)
    for i in range(5):
        a = -.115 + .083 * i
        if i == 3:                                                            # one slat kicked in half
            for x0, x1, dz in ((-.88, -.10, 0), (.16, .88, 0)):
                box(M, (F((x0 + x1) / 2, a, .447), q.X, q.F, q.Z), ((x1 - x0) * K, .070 * K, .030 * K), "wood", RT, .005 * K, 1)
            box(M, (F(-.02, a + .10, .010), q.X * .9 + q.F * .4, q.F * .9 - q.X * .4, q.Z), (.30 * K, .070 * K, .030 * K), "wood", RT, .005 * K, 1)
        else:
            box(M, (F(0, a, .447 + g.uniform(-.002, .002)), q.X, q.F, q.Z), (1.76 * K, .070 * K, .030 * K), "wood", RT, .005 * K, 1)
    for i in range(4):
        h = .52 + .092 * i
        box(M, (F(0, -.150 - (h - .43) * .37 + .020, h), q.X, unit(q.F + q.Z * .37), unit(q.Z - q.F * .37)), (1.76 * K, .028 * K, .072 * K), "wood", RT, .005 * K, 1)
    pan(M, S, *q(0, -.150 - (.704 - .43) * .37 + .0365, .704), .30, .045, "brass", lambda d: (d.text("FOR MR ABARA", 0, .008 * K, .014 * K, 0, "decal", .17), d.text("WHO NEVER MISSED A MATCH", 0, -.010 * K, .0085 * K, 0, "decal", .17)), .002, bev=.0006, step=.1, yaw=7, tilt=20)
    # school bag left on it, a football underneath, gone soft
    b = place(q(-.42, .02, .462), 12, 0, 0)
    cushion(M, basis(b(0, -.02, .19), (math.cos(rad(-12)), math.sin(rad(-12)), 0), (0, -.25, 1)), .30, .40, .17, "bagc", .75, ("bagt", .0035), 6, ((.02, .05, .10, .02),), .005, 20)
    cushion(M, basis(b(0, .085, .125), (math.cos(rad(-12)), math.sin(rad(-12)), 0), (0, -.18, 1)), .23, .19, .07, "bagc", .75, ("bagt", .0030), 7, (), .004, 12)
    run(M, [b(-.04, -.06, .39), b(-.03, -.05, .44), b(.03, -.05, .44), b(.04, -.06, .39)], .008, "bagt", 6, .02)
    for s in (-1, 1):
        run(M, [b(s * .07, -.11, .36), b(s * .10, -.20, .30), b(s * .13, -.22, .12), b(s * .11, -.12, .03)], .010, "bagt", 6, .05)
    ball(M, BALL, .108)


BALL = (-1.95, 3.25)


def ball(M, p, r):
    x, f = p
    z = hump(x, f) + r * .84
    R = []
    A = turn(40, 25, 15)
    for a in np.linspace(.03, math.pi - .03, 17):
        row = []
        for k in np.linspace(0, 2 * math.pi, 29)[:-1]:
            v = np.array((math.sin(a) * math.cos(k), math.sin(a) * math.sin(k), math.cos(a)))
            w = v[0] * np.array(A[0]) + v[1] * np.array(A[1]) + v[2] * np.array(A[2])
            c = g3(x, f, z) + w * r * K
            lo = g3(x, f, z - r * .80)[2]
            if c[2] < lo:
                c = c * np.array((1, 1, 0)) + np.array((0, 0, lo)) + (w * np.array((1, 1, 0))) * (lo - c[2]) * .5
            t = float(np.clip((np.dot(w, unit(vec(.3, .2, 1))) - .72) / .28, 0, 1))
            row.append(c - w * r * K * .26 * t)                               # the dent of a flat ball
        R.append(row)
    grid_tube(M, R, "ballm", RT)


def bin_(M, S):
    b = "bin"
    x, f, r, h = 1.95 + .55, 3.05, .265, .82
    q = basis((x, f, hump(x, f) + r + .012), (.30, 1, 0), (0, 0, 1))          # lies on its side; q.X x q.F is its long axis
    ax = unit(np.cross(q.X, q.F))
    c = np.array((x, f, hump(x, f) + r + .010))
    a3 = np.array((ax[0], -ax[1], ax[2]))
    t = lambda k: tuple(c + a3 * (k - h / 2))
    turnpart(M, [(0, .004), (r * .80, 0), (r * .82, .012), (r * .78, .020), (0, .022)], t(0), ax, "bing", 28, b)
    U = unit(np.cross(ax, Z_))
    V = np.cross(ax, U)
    for i in range(30):                                                       # steel slats, a few stove in
        a = 2 * math.pi * i / 30
        P = []
        for k in np.linspace(0, 1, 6):
            rr = r * (.80 + .20 * k ** .8)
            d = 1 - (.22 * math.exp(-((a - 1.2) / .5) ** 2) * math.sin(math.pi * k))
            o = g3(*t(.01 + k * (h - .03))) + (U * math.cos(a) + V * math.sin(a)) * rr * d * K
            P.append((o[0] / K, -o[1] / K, o[2] / K))
        strip_(M, P, .030, .004, "bing", U * math.cos(a) + V * math.sin(a), b)
    for k, rr in ((h - .02, r * 1.005), (h * .52, r * .94), (.05, r * .83)):
        turnpart(M, [(rr, -.014), (rr + .008, -.012), (rr + .008, .012), (rr, .014), (rr - .003, 0)], t(k), ax, "bing", 32, b)
    turnpart(M, [(r * .70, .03), (r * .90, h - .05), (r * .93, h - .035), (r * .88, h - .05), (r * .68, .05), (0, .05)], t(0), ax, "steel", 26, b, caps=(False, False))
    # what fell out
    g = np.random.default_rng(12)
    m = c + a3 * (h / 2)
    for i in range(8):
        d = a3 * g.uniform(.05, .75) + np.array((a3[1], -a3[0], 0)) * g.normal(0, .22)
        p = m + d
        p[2] = hump(p[0], p[1])
        if i % 4 == 0:
            can_(M, (p[0], p[1], p[2] + .032), g.uniform(0, 360), ("blue", "red_")[i % 8 // 4])
        elif i % 4 == 1:
            qq = place((p[0], p[1], p[2] + .034), g.uniform(0, 360))
            turnpart(M, [(.004, -.09), (.031, -.088), (.033, -.07), (.033, .03), (.020, .07), (.013, .085), (.013, .10), (.004, .10)], qq(0, 0, 0), qq.X, "clearish", 16)
        elif i % 4 == 2:
            wad(M, (p[0], p[1], p[2] + .035), .045, i)
        else:
            qq = place((p[0], p[1], p[2] + .008), g.uniform(0, 360), 0, 4)
            box(M, (g3(*qq(0, 0, 0)), qq.X, qq.F, qq.Z), (.17 * K, .12 * K, .012 * K), "card", RT, .003 * K, 1)


def strip_(M, pts, w, d, mat, out, bone):
    P = np.array([g3(*p) for p in pts])
    T = np.gradient(P, axis=0)
    R = []
    for p, t in zip(P, T):
        t = unit(t)
        n = unit(out - t * float(out @ t))
        b = np.cross(t, n)
        R.append([p + b * x * w / 2 * K + n * y * d / 2 * K for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    grid_tube(M, R, mat, bone)


def can_(M, p, yaw, mat):
    q = place(p, yaw)
    turnpart(M, [(.020, -.060), (.026, -.058), (.033, -.050), (.033, .048), (.026, .058), (.024, .060), (.022, .056), (0, .056)], q(0, 0, 0), q.X, mat, 18)


def wad(M, p, r, seed):
    g = np.random.default_rng(seed)
    R = [[g3(p[0] + r * s_ * math.sin(a) * math.cos(k), p[1] + r * s_ * math.sin(a) * math.sin(k), p[2] + r * .85 * s_ * math.cos(a)) for k in np.linspace(0, 2 * math.pi, 11)[:-1] for s_ in (g.uniform(.72, 1.1),)] for a in np.linspace(.1, math.pi - .1, 7)]
    grid_tube(M, R, "paper", RT)


def build_school_field():
    def turfm(G):
        def fn(N):
            c = _Ch(N)
            n1, n2, n3 = N.noise(6, 6, .65), N.noise(55, 6, .7), N.noise(260, 4, .6)
            st = N.noise(1, 4, .6, N.coords((230, 60, 60), (0, 0, 35)), 1.2)
            col = N.mix(N.step(.32, .68, n1), (.034, .062, .011), (.082, .108, .024))
            col = N.mix(N.mul(N.step(.12, .42, c.tone), .70), col, (.185, .160, .058))             # dry patches
            col = N.mix(N.mul(N.step(.46, .62, n3), .72), col, (.012, .022, .005))
            col = N.mix(N.mul(N.step(.52, .68, st), .55), col, (.165, .180, .055))
            mud = N.mix(N.step(.35, .65, n2), (.120, .082, .048), (.215, .155, .098))
            m = N.mx(c.thread, N.mul(c.run, .7))
            col = N.mix(m, col, mud)
            col = N.mix(N.mul(c.trim, N.step(.24, .46, n3)), col, (.62, .63, .58))
            return dict(color=col, rough=.95, metal=0.0, height=N.add(N.mul(c.H, .001), N.add(N.mul(N.mul(n3, N.sub(1.0, N.mul(m, .7))), .0085), N.add(N.mul(st, .0030), N.mul(n2, .0030)))), round=0)
        return fn
    NATURE["turf"] = turfm
    NATURE["blade"] = lambda G: lambda N: dict(color=N.mix(N.step(.62, .72, N.noise(3.5, 3)), N.mix(N.step(.3, .7, N.noise(9, 3)), (.100, .165, .034), (.200, .255, .075)), (.360, .310, .130)), rough=.7, metal=0.0, height=0.0, round=0)
    NATURE["deadleaf"] = lambda G: lambda N: dict(color=N.mix(N.step(.3, .7, N.noise(11, 4)), (.160, .075, .024), (.290, .165, .050)), rough=.75, metal=0.0, height=N.mul(N.noise(80, 3), .0008), round=0)
    NATURE["fluff"] = lambda G: lambda N: dict(color=(.62, .62, .58), rough=.95, metal=0.0, height=N.mul(N.noise(260, 3), .003), round=0)
    NATURE["flower"] = lambda G: lambda N: dict(color=(.75, .48, .02), rough=.8, metal=0.0, height=N.mul(N.noise(260, 3), .003), round=0)
    def ballm(G):
        def fn(N):
            # classic ball: 12 five-sided and 20 six-sided patches, the nearest face plane wins
            g_ = (1 + 5 ** .5) / 2
            five = [vec(*p) / math.hypot(1, g_) for a in (-1, 1) for b in (-g_, g_) for p in ((0, a, b), (a, b, 0), (b, 0, a))]
            six = [unit(five[i] + five[j] + five[k]) for i in range(12) for j in range(i) for k in range(j) if min(five[i] @ five[j], five[j] @ five[k], five[i] @ five[k]) > .4]
            c0 = g3(BALL[0], BALL[1], hump(*BALL) + .108 * .84)
            q = N.xyz()
            q = [N.sub(q[i], float(c0[i])) for i in range(3)]
            dot = lambda v, h: N.add(N.add(N.mul(q[0], float(v[0] / h)), N.mul(q[1], float(v[1] / h))), N.mul(q[2], float(v[2] / h)))
            A = np.array(turn(40, 25, 15))
            def two(L, h):
                m1, m2 = dot(L[0] @ A, h), -9.0
                for v in L[1:]:
                    k = dot(v @ A, h)
                    m2, m1 = N.mx(m2, N.mn(m1, k)), N.mx(m1, k)
                return m1, m2
            (p1, _), (h1, h2) = two(five, 2.3274), two(six, 2.2673)
            gap = N.math("DIVIDE", N.mn(N.math("ABSOLUTE", N.sub(p1, h1)), N.mx(N.sub(h1, h2), N.mul(N.sub(p1, h1), 9.0))), .108 * K)
            seam_ = N.step(.018, .004, gap)
            col = N.mix(N.step(-.0001, .0001, N.sub(p1, h1)), (.50, .49, .45), (.030, .032, .036))
            col = N.mix(N.mul(seam_, .7), col, (.040, .036, .030))
            col = N.mix(N.mul(N.noise(30, 5), .5), col, (.19, .14, .085))
            return dict(color=col, rough=.6, metal=0.0, height=N.add(N.mul(seam_, -.0012), N.mul(N.noise(300, 2), .0002)), round=0)
        return fn
    NATURE["ballm"] = ballm
    paints = {"white_": ((.56, .56, .53), (.45, .45, .42)), "yellow_": ((.62, .40, .035), (.50, .31, .028)), "black_": ((.032, .034, .034), (.022, .024, .024)), "red_": ((.44, .035, .026), (.34, .026, .020)), "galv": ((.36, .37, .37), (.28, .29, .29)), "bing": ((.045, .115, .062), (.033, .088, .046)), "cord_": ((.54, .54, .48), (.44, .44, .39)), "clearish": ((.44, .50, .50), (.38, .44, .44)), "card": ((.42, .29, .16), (.34, .23, .125)), "bagt": ((.030, .032, .038), (.022, .024, .028))}
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("bin", RT, (2.50, 3.05, .27), (2.50, 3.05, .7))]
    return build_place("School Field", 5.2, {"field_ground": ground, "field_goal": goal, "field_things": lambda M, S: (fence(M, S), bench(M, S), bin_(M, S))}, bones, res=720, use=("turf", "soil", "blade", "deadleaf", "fluff", "flower", "ballm", "wood", "concrete", "paper"), paints=paints,
                       cloths=dict(sack=((.200, .165, .105), (.275, .232, .155)), bagc=((.050, .085, .200), (.080, .125, .270)), scarf=((.360, .060, .045), (.460, .095, .070))),
                       woodc=((.180, .115, .060), (.270, .185, .110), (.090, .055, .030)), accent=((.045, .130, .085), (.034, .100, .065)), mark=(.040, .042, .045), wear=.010, dusty=.25)


if __name__ == "__main__":
    finish(build_school_field(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
