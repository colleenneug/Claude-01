# ============================================================================
#  ABANDONED RESEARCH OUTPOST  (id: ice_outpost)   Glacius, 15 m wide
#  Three small modules on stilts joined by bellows tunnels: a main dome, a lab
#  drum and a little store whose wall has been torn open. Frost over everything,
#  snow to the doorsteps, one dish still turning, orange lamps still blinking.
#  Bones: root, dish (turns), door (main hatch), cups (wind gauge)
# ============================================================================
# needs: stone
ID = "ice_outpost"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
DECK = 1.75
MAIN, LAB, STORE = (-2.3, -.3, 2.55), (3.35, -.55, 1.75), (.9, -4.3, 1.55)    # x, f, radius


class Pod:
    """Round hut: t = height above its deck, u = degrees round (0 = front). A short wall that turns into a dome."""

    def __init__(self, c, r, wall=1.15, top=2.75, off=0.0):
        self.x, self.f, self.r, self.w, self.top, self.off = c[0], c[1], r, wall, top, off

    def sec(self, t):
        if t <= self.w:
            return self.r * (.965 + .035 * min(1, t / .5)), t
        a = min(1.0, (t - self.w) / (self.top - self.w)) * math.pi / 2
        return self.r * math.cos(a), self.w + (self.top - self.w) * math.sin(a)

    def P(self, t, u):
        r, z = self.sec(t)
        a = rad(u)
        return g3(self.x + r * math.sin(a), self.f + r * math.cos(a), DECK + .12 + z)

    def C(self, t, u):
        return g3(self.x, self.f, DECK + .12 + min(t, self.w) * .8)

    def N(self, t, u):
        a, b = self.P(t + .01, u) - self.P(max(0, t - .01), u), self.P(t, u + 1) - self.P(t, u - 1)
        n = np.cross(b, a)
        k = np.linalg.norm(n)
        return Z_ if k < 1e-9 else n / k * (1 if n @ (self.P(t, u) - self.C(t, u)) > 0 else -1)

    def ring(self, t, k=0.0):
        r, z = self.sec(t)
        return r + k, DECK + .12 + z


def pod(M, S, c, n, top, mat, gone=(), windows=(), door=None, band="orange_", name="", seed=1):
    """Shell of panels on a steel ring, with stilts, skirt and deck."""
    o = Pod(c, c[2], 1.15, top)
    x0, f0, r = c
    w = 360 / n
    tiers = [(.02, 1.12), (1.18, 1.18 + (top - 1.15) * .30), (1.18 + (top - 1.15) * .30 + .05, 1.15 + (top - 1.15) * .66)]
    inner = Pod(c, r - .16, 1.15, top - .16)
    us = np.linspace(0, 360, 49)
    ts = [0, .5, 1.15, *np.linspace(1.35, top * .985, 8)]
    for i in range(48):                                                       # lining, left out where the wall is torn
        um = (us[i] + us[i + 1]) / 2
        for a, b in zip(ts, ts[1:]):
            if any(g0 - 4 < (um - 0) % 360 < g1 + 4 and a < 1.9 for g0, g1 in gone) or (door is not None and abs((um - door + 180) % 360 - 180) < math.degrees(.55 / r) and b < 1.95):
                continue
            q = [inner.P(a, us[i]), inner.P(a, us[i + 1]), inner.P(b, us[i + 1]), inner.P(b, us[i])]
            M.add(q, [(0, 1, 2, 3)], [[(us[i] * .01, a * .1), (us[i + 1] * .01, a * .1), (us[i + 1] * .01, b * .1), (us[i] * .01, b * .1)]], S.mat("dark"), RT)
    for k, (t0, t1) in enumerate(tiers):
        for i in range(n):
            u0, u1 = w * i + .5 + (w / 2) * 0, w * (i + 1) - .5
            um = (u0 + u1) / 2
            if any(g0 < um % 360 < g1 for g0, g1 in gone) and k < 2:
                continue
            if door is not None and abs((um - door + 180) % 360 - 180) < w * .55 and k == 0:
                continue
            win = k == 0 and i in windows
            col = band if k == 0 and (i % 3 == 0) and not win else mat

            def art(d, win=win, k=k, i=i):
                skin(.55 if k else .75, vent=.10, rivets=.7, notes=.10)(d)
                if k == 0:
                    d.runs([(d.rng.uniform(-.5, .5) * d.w, d.t * .48) for _ in range(3)], (.2 * K, .8 * K), .03 * K, .7)
                    if name and i == n - 1:
                        d.clear("accent", d.box(0, .10 * K, .9 * K, .4 * K))
                        d.text(name, 0, .10 * K, .30 * K, 0, "decal")
            plate(M, o, (t0, t1), (u0, u1), 0, .055 * K, S.mat(col), RT, bev=.012 * K, step=.36 * K, lip=.025 * K, art=art, seed=seed * 100 + k * 20 + i)
            if win:
                a = rad(um)
                nn = unit(vec(math.sin(a), -math.cos(a), 0))
                p = (x0 + (r + .055) * math.sin(a), f0 + (r + .055) * math.cos(a), DECK + .12 + .66)
                turnpart(M, [(.30, -.02), (.33, .02), (.33, .055), (.29, .075), (.245, .06), (.235, .02)], p, nn, "steel", 28, caps=(False, False))
                turnpart(M, [(.24, .025), (.10, .040), (0, .043)], p, nn, "warm" if i % 2 == 0 else "darkglass", 24, caps=(False, False))
                bolts_on(M, [tuple(np.array(p) + np.array((nn[0], -nn[1], 0)) * .062 + (.30 * math.cos(b) * math.cos(a), -.30 * math.cos(b) * math.sin(a), .30 * math.sin(b))) for b in np.linspace(0, 6.283, 9)[:-1]], nn, .016, .014)
    for i in range(n):                                                        # ribs over the joints
        u = w * i
        if any(g0 - 2 < u % 360 < g1 + 2 for g0, g1 in gone):
            ts_ = np.linspace(1.75, top * .93, 6)
        elif door is not None and abs((u - door + 180) % 360 - 180) < 3:
            ts_ = np.linspace(1.2, top * .93, 7)
        else:
            ts_ = np.linspace(0, top * .93, 10)
        P = [o.P(t, u) + o.N(t, u) * .055 * K for t in ts_]
        grid_tube(M, rings_along(P, lambda i: [(-.045 * K, -.03 * K), (.045 * K, -.03 * K), (.045 * K, .03 * K), (-.045 * K, .03 * K)]), "steel", RT)
    for t, k, h in ((0, .10, .12), (1.15, .085, .07)):
        rr, z = o.ring(t, k)
        gaps = [(g0, g1) for g0, g1 in gone] + ([(door - math.degrees(.62 / r), door + math.degrees(.62 / r))] if door is not None and t < 1 else [])
        for i in range(n):
            a = np.linspace(w * i, w * (i + 1), 5)
            if any(g0 - 1 < a[2] % 360 < g1 + 1 or g0 - 1 < a[2] - 360 < g1 + 1 for g0, g1 in gaps):
                continue
            grid_tube(M, rings_along([g3(x0 + rr * math.sin(rad(b)), f0 + rr * math.cos(rad(b)), z + (0 if t else -.02)) for b in a], lambda i: [(-.05 * K, -h / 2 * K), (.05 * K, -h / 2 * K), (.05 * K, h / 2 * K), (-.05 * K, h / 2 * K)]), "steel", RT)
    # crown: vent cowl with a lamp
    z = DECK + .12 + top
    turnpart(M, [(r * .52, -.30), (r * .50, -.20), (r * .36, -.10), (r * .33, .06), (r * .20, .09), (.18, .10), (.18, .32), (.30, .36), (.30, .44), (.05, .52), (0, .52)], (x0, f0, z), Z_, "steel", 32)
    # platform and stilts
    turnpart(M, [(0, -.14), (r + .18, -.14), (r + .22, -.10), (r + .22, .06), (r + .16, .10), (0, .10)], (x0, f0, DECK), Z_, "gun", 48)
    m = 6 if r > 1.6 else 5
    for i in range(m):
        a = rad(360 * i / m + 30)
        sx, sf = math.sin(a), math.cos(a)
        p = (x0 + (r - .15) * sx, f0 + (r - .15) * sf)
        e = (x0 + (r + .25) * sx, f0 + (r + .25) * sf)
        run(M, [(*p, DECK - .10), (*e, .10)], .075, band, 14)
        run(M, [((p[0] + e[0]) / 2, (p[1] + e[1]) / 2, DECK * .52), (*e, .02)], .055, "steel", 12)
        turnpart(M, [(0, 0), (.30, 0), (.31, .03), (.24, .07), (.10, .12), (.10, .2)], (*e, .0), Z_, "steel", 20)
        run(M, [(p[0], p[1], DECK - .55), (x0 + (r - 1.1) * sx, f0 + (r - 1.1) * sf, DECK - .12)], .035, "steel", 8)
        flange(M, (*p, DECK - .22), Z_, .085, "steel", .05, 6, seg=16)
    return o


def tunnel(M, S, a, b, r=.78):
    """Bellows corridor from pod to pod."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    d = (b - a) / L
    n = int(L / .16)
    prof = []
    for i in range(n + 1):
        prof += [(r + (.055 if i % 2 else -.02), L * i / n)]
    turnpart(M, prof, tuple(a), unit(vec(d[0], -d[1], d[2])), "canvas_", 28, caps=(False, False))
    for t in (.04, .5, .96):
        turnpart(M, [(r + .02, -.05), (r + .10, -.05), (r + .11, 0), (r + .10, .05), (r + .02, .05)], tuple(a + d * L * t), unit(vec(d[0], -d[1], d[2])), "orange_", 28, caps=(False, False))
    m = a + d * L * .5
    for s in (-1, 1):
        e = np.array((-d[1], d[0], 0)) * s * .5
        run(M, [tuple(m + e + (0, 0, -r * .7)), (m[0] + e[0] * 1.4, m[1] + e[1] * 1.4, .02)], .045, "steel", 10)


def huts(M, S):
    A = pod(M, S, MAIN, 12, 2.85, "enamel", windows=(1, 3, 8, 10), door=15, name="G-2", seed=1)
    B = pod(M, S, LAB, 9, 2.25, "enamel", windows=(0, 2, 7), name="LAB", seed=2)
    C = pod(M, S, STORE, 8, 2.05, "enamel", gone=[(40, 135)], windows=(5,), seed=3)
    z = DECK + 1.05
    d = np.array((LAB[0] - MAIN[0], LAB[1] - MAIN[1]))
    d = d / np.linalg.norm(d)
    tunnel(M, S, (MAIN[0] + d[0] * 2.40, MAIN[1] + d[1] * 2.40, z), (LAB[0] - d[0] * 1.62, LAB[1] - d[1] * 1.62, z))
    d = np.array((STORE[0] - MAIN[0], STORE[1] - MAIN[1]))
    d = d / np.linalg.norm(d)
    tunnel(M, S, (MAIN[0] + d[0] * 2.40, MAIN[1] + d[1] * 2.40, z), (STORE[0] - d[0] * 1.42, STORE[1] - d[1] * 1.42, z))
    # main hatch, standing ajar, with a porch
    a = 15
    X, F = vec(math.cos(rad(a)), math.sin(rad(a)), 0), vec(math.sin(rad(a)), -math.cos(rad(a)), 0)
    q = lambda x, f, zz: (MAIN[0] + (2.55 + f) * math.sin(rad(a)) + x * math.cos(rad(a)), MAIN[1] + (2.55 + f) * math.cos(rad(a)) - x * math.sin(rad(a)), DECK + .12 + zz)
    yaw = -a
    for x, zz, w_, h_ in ((-.60, 1.0, .16, 2.05), (.60, 1.0, .16, 2.05), (0, 2.02, 1.36, .16)):
        cube(M, *q(x, .02, zz), w_, .46, h_, "orange_", .02, 2, yaw=yaw)
    cube(M, *q(0, -.10, .02), 1.2, .5, .06, "steel", .006, yaw=yaw)
    D = Hung(q(-.52, .12, 0), X, F, 38)
    B_ = lambda *v, **k: D.bar(M, *v, bone="door", **k)
    B_(.52, 0, .98, 1.02, .07, 1.86, "enamel", bev=.03, seg=2)
    D.flat(M, S, .52, .036, .98, .92, 1.76, "enamel", lambda d: (skin(.9)(d), stripe_(d), d.text("2", 0, .42 * K, .34 * K, 0, "decal")), .012, "door")
    D.flat(M, S, .52, -.036, .98, .92, 1.76, "gun", skin(.6), .012, "door", back=True)
    turnpart(M, [(.13, 0), (.15, .02), (.15, .05), (.11, .065)], D.q(.52, .045, 1.32), D.N, "steel", 24, "door", caps=(False, False))
    turnpart(M, [(.125, .03), (0, .040)], D.q(.52, .045, 1.32), D.N, "darkglass", 20, "door", caps=(False, False))
    turnpart(M, [(.10, -.015), (.125, -.015), (.135, 0), (.125, .015), (.10, .015)], D.q(.52, .11, .82), D.N, "steel", 24, "door", caps=(False, False))
    for b in range(3):
        run(M, [D.q(.52 + .11 * math.cos(b * 1.047), .11, .82 + .11 * math.sin(b * 1.047)), D.q(.52 - .11 * math.cos(b * 1.047), .11, .82 - .11 * math.sin(b * 1.047))], .010, "steel", 6, bone="door")
    turnpart(M, [(.045, -.08), (.075, -.07), (.075, .02), (.05, .05), (0, .055)], q(0, .27, 2.02), F, "orange", 16)
    # inside the doorway: floor, a locker and a suit hook in the light
    cube(M, *q(0, -.75, .03), 1.6, 1.3, .06, "gun", .006, yaw=yaw)
    cube(M, *q(.42, -1.15, .95), .5, .4, 1.8, "enamel", .01, yaw=yaw)
    cube(M, *q(-.35, -1.35, .62), .7, .35, 1.1, "orange_", .01, yaw=yaw)
    flood(M, S, q(0, -.55, 1.90), (0, 1, -1), .10, "gun", "warm")
    # stairs down into the drift
    for i in range(7):
        cube(M, *q(0, .62 + .27 * i, -.16 - .235 * i), 1.10, .29, .035, "steel", .004, yaw=yaw)
    for s in (-1, 1):
        beam(M, q(s * .58, .42, -.10), q(s * .58, 2.45, -1.86), .05, .20, "steel", "C")
        run(M, [q(s * .60, .40, .92), q(s * .60, .55, .92), q(s * .60, 2.40, -.72), q(s * .60, 2.55, -.80)], .024, "orange_", 9, .1)
        for f_ in (.55, 1.45, 2.38):
            run(M, [q(s * .60, f_, -.14 - .235 * (f_ - .62) / .27), q(s * .60, f_, .90 - .885 * (f_ - .55))], .020, "orange_", 8)
    # torn store: bent ribs, insulation, what is left on the shelves
    g = np.random.default_rng(5)
    for i, u in enumerate((45, 90, 131)):
        b = rad(u)
        P = [np.array((STORE[0] + rr * math.sin(b), STORE[1] + rr * math.cos(b), DECK + .12 + zz)) for rr, zz in ((1.55, .02), (1.62, .45 + .1 * i), (1.95 + .2 * (i % 2), .80), (2.25 + .15 * i, .72 - .2 * i))]
        run(M, [tuple(p) for p in P], .045, "steel", 8, .2)
    for i in range(3):
        cube(M, STORE[0] - .55, STORE[1] - .35, DECK + .55 + .55 * i, 1.2, .5, .03, "steel", .004, yaw=-30, roll=(0, 3, -7)[i])
        crate(M, S, (STORE[0] - .70 + .1 * i, STORE[1] - .35, DECK + .57 + .55 * i), .42, .34, .30, -30 + 12 * i, ("orange_", "enamel", "gun")[i], [])
    crate(M, S, (STORE[0] + 1.9, STORE[1] + 1.35, .42), .75, .5, .42, 35, "orange_", [("RATIONS", 0, 0, .075)])


def stripe_(d):
    d.paint("accent", d.box(0, -.62 * K, d.w, .22 * K))
    d.paint("cut", np.maximum(np.abs(((d.x + d.y) / (.18 * K)) % 1.0 - .5) - .25, d.box(0, -.62 * K, d.w, .22 * K) / (.18 * K)) * .18 * K, .9)


def kit_(M, S):
    # lattice mast with dish, aerials, wind gauge and lamp
    x, f = 6.05, -2.9
    H = 8.6
    c = [(.26 * math.cos(rad(90 + 120 * i)), .26 * math.sin(rad(90 + 120 * i))) for i in range(3)]
    for a, b in c:
        run(M, [(x + a, f + b, .05), (x + a * .55, f + b * .55, H)], .028, "orange_", 8)
    n = 16
    for i in range(n):
        z0, z1 = H * i / n, H * (i + 1) / n
        k0, k1 = 1 - .45 * i / n, 1 - .45 * (i + 1) / n
        for j in range(3):
            a, b = c[j], c[(j + 1) % 3]
            run(M, [(x + a[0] * k0, f + a[1] * k0, z0), (x + b[0] * k1, f + b[1] * k1, z1)], .012, "orange_", 5)
            run(M, [(x + a[0] * k1, f + a[1] * k1, z1), (x + b[0] * k1, f + b[1] * k1, z1)], .012, "orange_", 5)
    for i in range(3):                                                        # guy wires
        a = rad(120 * i + 25)
        run(M, sag((x, f, H * .82), (x + 1.55 * math.sin(a) * (1.2 if i else 1), f + 1.55 * math.cos(a), .10), .06, 6), .008, "steel", 5)
        cube(M, x + 1.55 * math.sin(a) * (1.2 if i else 1), f + 1.55 * math.cos(a), .06, .35, .35, .16, "concrete", .02)
    p = (x, f, 5.55)
    turnpart(M, [(.20, -.10), (.22, -.05), (.22, .05), (.20, .10)], p, Z_, "steel", 16, "dish")
    ax = unit(vec(-.55, -.75, .36))
    ctr = np.array(p) + np.array((ax[0], -ax[1], ax[2])) * .62
    run(M, [p, tuple(ctr)], .05, "steel", 10, bone="dish")
    prof = [(r_, .42 * (r_ / 1.05) ** 2) for r_ in np.linspace(.04, 1.05, 9)]
    turnpart(M, prof + [(1.07, .43), (1.05, .40)] + [(r_, .42 * (r_ / 1.05) ** 2 - .03) for r_ in np.linspace(1.0, .04, 8)], tuple(ctr), ax, "white_", 36, "dish", caps=(False, False))
    e = np.array((ax[0], -ax[1], ax[2]))
    for i in range(3):
        a = rad(120 * i)
        u1 = unit(np.cross(ax, Z_))
        u2 = np.cross(u1, ax)
        w = u1 * math.cos(a) + u2 * math.sin(a)
        run(M, [tuple(ctr + np.array((w[0], -w[1], w[2])) * .82 + e * .27), tuple(ctr + e * .88)], .012, "steel", 5, bone="dish")
    turnpart(M, [(0, -.10), (.07, -.10), (.09, 0), (.06, .09), (0, .10)], tuple(ctr + e * .90), ax, "gun", 14, "dish")
    run(M, [(x, f, H - .1), (x, f, H + 1.3)], .018, "steel", 8)
    for zz, l in ((7.3, .75), (7.7, .60), (8.1, .45)):
        run(M, [(x - l, f, zz), (x + l, f, zz)], .012, "steel", 6)
        for s in (-1, 1):
            run(M, [(x + s * l, f, zz - .28), (x + s * l, f, zz + .28)], .009, "steel", 5)
    turnpart(M, [(.05, 0), (.09, .01), (.09, .05), (.075, .06)], (x, f, H + .02), Z_, "gun", 16)
    turnpart(M, [(.074, .055), (.08, .14), (.07, .22), (0, .27)], (x, f, H + .02), Z_, "orange", 18, caps=(False, False))
    run(M, [(x, f, 6.6), (x + .7, f + .1, 6.6), (x + .7, f + .1, 6.85)], .014, "steel", 6, .05)
    for i in range(3):
        a = rad(120 * i)
        run(M, [(x + .7, f + .1, 6.88), (x + .7 + .20 * math.cos(a), f + .1 + .20 * math.sin(a), 6.88)], .006, "steel", 5, bone="cups")
        turnpart(M, [(.005, -.05), (.04, -.02), (.05, .02), (.045, .02), (.035, -.01), (0, -.035)], (x + .7 + .20 * math.cos(a), f + .1 + .20 * math.sin(a), 6.88), unit(vec(-math.sin(a), -math.cos(a), 0)), "red_", 12, "cups", caps=(False, False))
    # cable from mast to lab, hung with icicles
    P = sag((x, f, 4.6), (LAB[0] + .5, LAB[1] - .4, DECK + 2.5), .45, 9)
    run(M, P, .018, "hose", 7)
    icicles(M, [tuple(np.array(P[i]) + (0, 0, -.01)) for i in range(1, 9)], (.08, .30), .012, seed=6)
    # orange lamps on every hut and beside the steps
    for (cx, cf, r), top in ((MAIN, 2.85), (LAB, 2.25), (STORE, 2.05)):
        q = (cx, cf, DECK + .12 + top + .52)
        turnpart(M, [(.10, 0), (.11, .02), (.11, .06), (.09, .07)], q, Z_, "gun", 16)
        turnpart(M, [(.088, .065), (.095, .15), (.085, .23), (.04, .28), (0, .29)], q, Z_, "orange", 18, caps=(False, False))
    for x_, f_ in ((-3.6, 3.7), (.55, 3.55), (4.4, 2.4)):                     # marker poles
        run(M, [(x_, f_, 0), (x_ + .04, f_, 1.7)], .022, "orange_", 8)
        turnpart(M, [(.05, 0), (.06, .02), (.06, .05), (.055, .06), (.055, .14), (.03, .18), (0, .185)], (x_ + .04, f_, 1.7), Z_, "orange", 14)
    # solar panels, one row half buried and cracked
    for i in range(3):
        px, pf = -5.6 + .15 * i, 1.9 - 1.75 * i
        t = place((px, pf, 1.0 - .18 * i), 78 + 4 * i, 0, 0)
        def solar(d, i=i):
            cw, ch = d.w / 8, d.t / 6
            n = np.modf(np.abs(np.sin(np.floor(d.x / cw) * 12.99 + np.floor(d.y / ch) * 78.2 + i * 50) * 43758.5))[0]
            d.m["tone"] = (.4 + .5 * (n - .5)).astype(np.float32)
            grid = np.minimum(np.abs(d.x / cw - np.round(d.x / cw)) * cw, np.abs(d.y / ch - np.round(d.y / ch)) * ch)
            d.paint("trim", grid - .006 * K, .8, .003 * K)
            d.groove(grid, .012 * K, .0010, .3)
            d.paint("trim", np.maximum(np.abs(d.x) - d.w / 2, np.abs(d.y) - d.t / 2) * -1 - .035 * K, .9)
            if i == 1:
                d.scorch(.3 * K, -.1 * K, .22 * K, .8, True)
        pan(M, S, px, pf, 1.05 - .2 * i, 1.55, 1.15, "cell_", solar, .04, "front", bev=.004, yaw=-62 + 5 * i, tilt=52)
        for s in (-.6, .6):
            run(M, [(px + s * .45, pf + s * .85, 0), (px + s * .45, pf + s * .85, .95 - .2 * i)], .030, "steel", 8)
    # drums, sledge, crates, tools
    for i, (x_, f_, l) in enumerate(((5.2, 1.0, 0), (5.75, .55, 0), (5.35, .15, 0), (4.6, 1.75, 1))):
        ax = vec(.8, -.6, 0) if l else Z_
        turnpart(M, [(0, 0), (.27, 0), (.285, .02), (.285, .28), (.297, .295), (.285, .31), (.285, .58), (.297, .595), (.285, .61), (.285, .86), (.27, .88), (.24, .87), (0, .87)], (x_, f_, .28 if l else .02), ax, ("orange_", "enamel", "red_", "orange_")[i], 24)
    sl = place((1.5, 2.6, .20), 28, 0, 0)
    for s in (-1, 1):
        run(M, [sl(s * .33, -1.0, 0), sl(s * .33, .75, 0), sl(s * .33, 1.05, .10), sl(s * .33, 1.12, .32), sl(s * .33, .95, .40)], .022, "steel", 8, .1)
        for b in (-.7, 0, .6):
            run(M, [sl(s * .33, b, 0), sl(s * .30, b, .26)], .016, "steel", 6)
    for b in np.linspace(-.9, .7, 7):
        box(M, (g3(*sl(0, b, .275)), sl.X, sl.F, sl.Z), (.80 * K, .19 * K, .025 * K), "wood", RT, .004 * K, 1)
    crate(M, S, sl(0, -.35, .29), .66, .52, .42, 28, "orange_", [("ICE CORES", 0, 0, .070)])
    crate(M, S, sl(0, .32, .29), .60, .46, .34, 34, "enamel", [("G-2", 0, 0, .10)])


def ground_(M, S):
    def hi(x, f):
        z = .10 + .16 * fbm(np.array([[x * .5, f * .5, 0]], float), 4, 6)[0]
        for (cx, cf, r), h in ((MAIN, 1.25), (LAB, .95), (STORE, 1.0)):       # the wind has piled it against the left and back of each hut
            d = math.hypot(x - cx, f - cf)
            a = math.atan2(x - cx, f - cf)
            z += h * math.exp(-((d - r * .75) / 1.05) ** 2) * (.40 + .60 * max(0, math.cos(a + 1.9)))
        z += .55 * math.exp(-(((x + 1.0) / 1.4) ** 2 + ((f - 3.4) / .9) ** 2))
        e = max(abs(x) / 7.6, abs(f + .7) / 5.6)
        return max(.015, z * max(0, 1 - e ** 6))
    out = lambda u, v: (-7.5 + 15 * u + .35 * math.sin(v * 11) * (2 * u - 1), -6.2 + (10.9 + .5 * math.sin(u * 9)) * v)
    field(M, -7.5, 7.5, -6, 5, hi, "snow", 74, 54, base=-.08, edge=out)
    g = np.random.default_rng(9)
    for (cx, cf, r), top, k in ((MAIN, 2.85, 1), (LAB, 2.25, 2), (STORE, 2.05, 3)):
        o = Pod((cx, cf), r, 1.15, top)
        rows = []                                                             # thick cap that slid a little to one side
        for i in range(37):
            a = 10 * i
            low = 1.15 + (top - 1.15) * (.42 + .16 * math.sin(rad(a * 2 + 40 * k)) + .09 * math.sin(rad(a * 5 + 70 * k)) - .12 * math.cos(rad(a + 100)))
            sec = []
            for t, th in ((.985, .02), (.955, .22)):                          # melted back a little round the warm vent
                p = (o.P(top * t, a) + o.N(top * t, a) * th * K) / K
                sec.append((p[0], -p[1], p[2]))
            for q in np.linspace(0, 1, 7):
                t = top * .90 + (low - top * .90) * q
                th = .20 * (1 - q ** 5) + .07
                p = (o.P(t, a) + o.N(t, a) * th * K) / K
                sec.append((p[0], -p[1], p[2]))
            p = o.P(low, a) / K
            sec.append((p[0], -p[1], p[2] - .02))
            rows.append(sec)
        drift(M, rows, "snow", 14, 20 + k)
        P = [o.P(1.17, a) + o.N(.5, a) * .13 * K for a in np.arange(0, 360, 7) if g.uniform() < .75 and not (k == 3 and 38 < a < 138)]
        icicles(M, [(p[0] / K, -p[1] / K, p[2] / K - .03) for p in P], (.10, .48), .018, seed=30 + k)
        P = [(cx + (r + .20) * math.sin(rad(a)), cf + (r + .20) * math.cos(rad(a)), DECK - .12) for a in np.arange(0, 360, 5) if g.uniform() < .7]
        icicles(M, P, (.15, .75), .024, seed=40 + k)
    for i, (x, f, s) in enumerate(((-6.6, 3.4, .7), (-6.0, 3.9, .4), (6.7, 3.0, .55), (6.9, -5.0, .8), (-6.7, -4.6, .9), (3.0, 3.9, .35))):
        boulder(M, (x, f, s * .22), s, 80 + i)


def build_ice_outpost():
    a = rad(15)
    h = (MAIN[0] + 2.67 * math.sin(a) - .52 * math.cos(a), MAIN[1] + 2.67 * math.cos(a) + .52 * math.sin(a))
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("dish", RT, (6.05, -2.9, 5.4), (6.05, -2.9, 6.4)), ("door", RT, (*h, DECK + .2), (*h, DECK + 1.2)), ("cups", RT, (6.75, -2.8, 6.8), (6.75, -2.8, 7.2))]
    return build_place("Ice Outpost", 7.4, {"outpost_huts": huts, "outpost_kit": kit_, "outpost_snow": ground_}, bones, res=700, use=("rock", "ice", "snow", "darkglass", "wood", "concrete"),
                       paints={"cell_": ((.010, .026, .085), (.005, .012, .045)), "orange_": ((.62, .215, .030), (.46, .150, .020)), "canvas_": ((.36, .37, .36), (.28, .29, .29)), "red_": ((.46, .060, .035), (.34, .040, .025)), "white_": ((.66, .67, .67), (.54, .55, .56))}, lamps_={"orange": (1.0, .36, .040)},
                       settle=(.92, (.80, .85, .90)), dusty=.95, dustcol=(.84, .88, .92), dirt=(.55, .62, .70), paint=((.50, .53, .55), (.40, .43, .46)), accent=((.62, .215, .030), (.46, .150, .020)), mark=(.050, .055, .062),
                       rock=((.040, .043, .050), (.092, .096, .106), (.018, .020, .024)), strata=.5, cap=(.84, .88, .92), icec=((.36, .58, .72), (.66, .82, .90), (.10, .28, .42)))


if __name__ == "__main__":
    finish(build_ice_outpost(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
