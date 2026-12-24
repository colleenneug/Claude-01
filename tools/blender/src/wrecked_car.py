# ============================================================================
#  WRECKED CAR  (id: wrecked_car)   burnt-out hatchback, 4.05 m long
#  Four doors standing open, glass gone, one tyre burnt down to its wires, ash
#  on every ledge. Bones: root, door_fl, door_fr, door_rl, door_rr, bonnet, tailgate
# ============================================================================
# needs: cars
ID = "wrecked_car"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
FA, RA_, WR, ZC = 1.27, -1.27, .305, .285                                     # front and rear axles, wheel radius, hub height (it sits low on dead tyres)
BELT = .93
BODY = Shell([(.17, .800, 1.86, -1.90, 6.0), (.30, .845, 1.985, -1.985, 5.6), (.46, .868, 2.020, -2.010, 5.2), (.62, .870, 2.005, -1.995, 5.0), (.74, .858, 1.960, -1.965, 4.8), (.84, .838, 1.890, -1.930, 4.7), (BELT, .806, 1.800, -1.895, 4.6)],
             [(.80, 1.75, .60, .55, .16), (-.86, -.55, .55, .42, .05), (.4, -2.0, .55, .5, .07), (-.6, 1.95, .7, .4, .05)])
CABIN = Shell([(BELT - .02, .800, .930, -1.86, 6.5), (1.05, .770, .700, -1.80, 6.0), (1.20, .705, .445, -1.70, 5.6), (1.33, .625, .235, -1.575, 5.4), (1.405, .560, .130, -1.480, 5.4)])
ROOF = Deck([(-1.50, 1.392, .575, .045), (-1.10, 1.440, .605, .050), (-.60, 1.462, .615, .052), (-.10, 1.440, .600, .050), (.15, 1.400, .575, .045)], lambda x, f: -.055 * math.exp(-((x - .1) ** 2 + (f + .55) ** 2) / .10) - .02 * math.exp(-((x + .3) ** 2 + (f + 1.0) ** 2) / .03))
BONNET = Deck([(.86, .985, .755, .045), (1.10, .960, .765, .045), (1.45, .905, .755, .050), (1.72, .840, .730, .060), (1.88, .775, .690, .080)], lambda x, f: .035 * math.exp(-((x - .5) ** 2 + (f - 1.6) ** 2) / .05) + .030 * math.sin(x * 5 + f * 3) * math.exp(-(f - 1.35) ** 2 / .06))
DOORS = {"door_fr": (1, .85, -.22, 52), "door_fl": (-1, .85, -.22, 24), "door_rr": (1, -.24, -1.02, 0), "door_rl": (-1, -.24, -1.02, 63)}     # side, hinge end, latch end, how far open


def worn_panel(crease=True, words=(), extra=None, paint=0):
    """Pressed steel after a fire: swage lines, soot streaks, ash on the shoulders."""
    def art(d):
        g = d.rng.uniform
        d.groove(np.abs(d.rim - .010 * K), .003 * K, .0004, .3)
        for t, x, y, h in words:
            d.text(t, x * K, y * K, h * K, 0, "decal")
        d.dents(int(3 + 5 * d.w * d.t / K / K), (.04 * K, .13 * K), .006 * K)
        d.runs([(g(-.5, .5) * d.w, d.t * .47) for _ in range(int(3 + 7 * d.w / K))], (.12 * K, .5 * K), .020 * K, .8)
        for _ in range(3):
            d.scorch(g(-.5, .5) * d.w, g(.1, .55) * d.t, g(.16, .40) * K, .95, 0)
        d.scrapes(5, (.06 * K, .3 * K), (.001 * K, .004 * K))
        if extra:
            extra(d)
    return art


def bodywork(M, S):
    ar_f, ar_r = arch(FA, .365, ZC + .02), arch(RA_, .365, ZC + .02)
    P = worn_panel
    for s in (1, -1):
        # wing, with the wheel arch cut out of it
        cutout(M, BODY, lambda f: ar_f(f, .30), lambda f: BELT if f < 1.15 else BELT - (f - 1.15) * .20, .862, 1.66, s, "rusty", P(), ef=[.05, .10, .16, .24, .34, .5, .66, .76, .84, .90, .95], seed=10 + s, back=True)
        cutout(M, BODY, .175, .255, -.895, .895, s, "rusty", P(), seed=14 + s)                                          # sill
        # rear quarter
        cutout(M, BODY, lambda f: ar_r(f, .30), BELT, -1.665, -1.030, s, "rusty", P(extra=(lambda d: (d.groove(np.abs(d.box(-.05 * K, .20 * K, .15 * K, .15 * K, 0, .04 * K)), .004 * K, .0012))) if s > 0 else None), ef=[.04, .10, .18, .28, .4, .55, .7, .82, .90, .96], seed=18 + s, back=True)
        # inner arches
        for fc in (FA, RA_):
            R = [[(s * x, fc + .375 * math.cos(a), ZC + .02 + .375 * math.sin(a)) for a in np.linspace(-.15, math.pi + .15, 15)] for x in (.80, .50)]
            V = [g3(*p) for r in R for p in r]
            M.add(V, [([i, i + 1, 15 + i + 1, 15 + i] if s > 0 else [15 + i, 15 + i + 1, i + 1, i]) for i in range(14)], [[(0, 0), (.02, 0), (.02, .05), (0, .05)]] * 14, "soot", RT)
        # pillars and roof rail of the cabin
        zs = np.linspace(BELT, 1.375, 7)
        rail = lambda f, z, o=0: tuple(CABIN.raw(z, CABIN.u(z, f, s)) + np.array((s * o, 0, 0)))
        front = [tuple(CABIN.raw(z, s * 41)) for z in zs]
        strip(M, front, .070, .040, "rusty", (s * .6, .7, .3))
        strip(M, [rail(-.225 - (z - BELT) * .06, z, -.02) for z in zs], .085, .045, "rusty", (s, 0, .3))
        strip(M, [rail(-1.075 - (z - BELT) * .18, z, -.02) for z in zs], .070, .045, "rusty", (s, 0, .3))
        cutout(M, CABIN, BELT, 1.375, lambda z: -1.44 - (z - BELT) * .05, lambda z: -1.80 + (z - BELT) * .62, s, "rusty", P(), th=.03, seed=30 + s, back=True, step=.12)          # hind quarter of the cabin
        strip(M, [rail(f, 1.385, -.01) for f in np.linspace(.03, -1.40, 12)], .070, .050, "rusty", (s * .8, 0, .6))
        strip(M, [rail(f, BELT + .012, -.03) for f in np.linspace(-1.03, -1.52, 5)], .050, .035, "rusty", (s * .6, 0, .8))
    # roof: burnt white, caved in where something landed
    def roofart(d):
        P()(d)
        for x in (-.30, .30):
            d.raise_(np.abs(d.x - x * K) - .012 * K, .0016, .003)
        d.sink(blotch(d, .10 * K, -.05 * K, .05 * K), .004, .002)
    plate(M, ROOF, (-1.47, .12), (-1, 1), 0, .020 * K, "rusty", RT, bev=.012 * K, step=.13 * K, lip=.015 * K, art=roofart, seed=40, back=True)
    # bonnet, sprung and buckled
    s = Swing(BONNET, (0, .88, .97), X_, -7)
    plate(M, s, (.875, 1.875), (-1, 1), 0, .016 * K, "rusty", "bonnet", bev=.010 * K, step=.10 * K, lip=.014 * K, art=worn_panel(extra=lambda d: [d.raise_(np.abs(d.x - x * K * (1 - .15 * d.y / d.t)) - .014 * K, .0020, .004) for x in (-.34, .34)]), seed=41, back=True)
    # nose: bumper torn at one end, grille, dead headlamps
    cutout2(M, BODY, .20, .565, -47, 47, "plastic", lambda d: (d.sink(d.box(0, -.06 * K, .86 * K, .10 * K, 0, .03 * K), .010, .004), [d.groove(np.abs(d.box(0, (-.095 + .023 * i) * K, .84 * K, .004 * K)), .003 * K, .0016) for i in range(4)], d.sink(d.box(0, .09 * K, .54 * K, .125 * K), .003), d.scorch(.3 * K, .1 * K, .4 * K, .8, 0), d.scrapes(12, (.05 * K, .3 * K), (.001 * K, .005 * K))), off=.012, seed=42)
    pan(M, S, .02, 2.036, .425, .52, .112, "steel", lambda d: (d.groove(np.abs(d.rim - .006 * K), .003 * K, .0008), d.text("LK 41 MZC", 0, 0, .062 * K, 0, "decal"), d.dents(5, (.02 * K, .06 * K), .006 * K), d.scorch(.15 * K, 0, .12 * K, .8, 0)), .004, bev=.002, tilt=-5, spin=-7)
    cutout2(M, BODY, .585, .755, -24, 24, "plastic", lambda d: [d.sink(d.box(0, y * K, .92 * K, .020 * K, 0, .008 * K), .007) for y in (-.052, -.018, .016, .050)], seed=43)
    drum(M, (0, 1.985, .672), MUZZLE, .045, .018, "steel", 20, .005)
    for s in (-1, 1):
        cutout2(M, BODY, .585, .765, *((26, 50) if s > 0 else (-50, -26)), "soot", None, off=-.045, th=.012, seed=44 + s)
        for k, (u, r) in enumerate(((33, .062), (43, .050))):
            c = BODY.raw(.675, s * u)
            n = BODY.N(.675, s * u)
            turnpart(M, [(r, .012), (r * .97, .004), (r * .80, -.030), (r * .3, -.050), (0, -.052)], (c[0] - n[0] * .015, c[1] + n[1] * .015, .675), n, "steel", 20, caps=(False, False))
    # tail: bumper, lamps, open tailgate with its window frame
    cutout2(M, BODY, .22, .60, 134, 226, "plastic", lambda d: (d.groove(np.abs(np.abs(d.y) - .06 * K), .005 * K, .0014), d.scorch(-.3 * K, 0, .5 * K, .8, 0), d.scrapes(10, (.05 * K, .3 * K), (.001 * K, .005 * K))), off=.012, seed=50)
    for s in (-1, 1):
        cutout2(M, BODY, .625, .90, *((129, 150) if s > 0 else (210, 231)), "lamp_", lambda d: (d.groove(np.abs(d.y - .03 * K), .004 * K, .0012), d.groove(np.abs(d.y + .05 * K), .004 * K, .0012), [d.paint("cut", d.path([(0, 0), (.10 * K * math.cos(a), .12 * K * math.sin(a))]) - .0010 * K, 1) for a in (.4, 1.5, 2.6, 3.9, 5.2)]), off=.004, seed=52 + s)
    g_ = Swing(BODY, (0, -1.60, 1.36), X_, 76)
    plate(M, g_, (.62, BELT), (153, 207), 0, .022 * K, "rusty", "tailgate", bev=.010 * K, step=.12 * K, lip=.012 * K, art=worn_panel(extra=lambda d: d.sink(d.box(0, -.04 * K, .50 * K, .125 * K, 0, .01 * K), .004)), seed=55, back=True)
    w_ = Swing(CABIN, (0, -1.60, 1.36), X_, 76)
    for u in (152, 208):
        strip(M, [tuple(np.array(w_.P(z, u)) / K * np.array((1, -1, 1))) for z in np.linspace(BELT, 1.36, 6)], .060, .030, "rusty", (0, -1, .4), "tailgate")
    for z in (BELT + .01, 1.355):
        strip(M, [tuple(np.array(w_.P(z, u)) / K * np.array((1, -1, 1))) for u in np.linspace(152, 208, 9)], .050, .030, "rusty", (0, -1, .4), "tailgate")
    for s in (-1, 1):                                                         # gas struts
        a, b = (s * .60, -1.62, 1.02), w_.q(s * .56, -1.80, 1.12)
        run(M, [a, tuple((np.array(a) + np.array(b)) / 2)], .011, "steel", 7)
        run(M, [tuple((np.array(a) + np.array(b)) / 2), b], .006, "steel", 7)


def doors(M, S):
    for b, (s, f0, f1, open_) in DOORS.items():
        rear = "_r" in b
        H = Swing(BODY, (s * .83, f0, .6), Z_, open_ * s)
        C_ = Swing(CABIN, (s * .83, f0, .6), Z_, open_ * s)
        ar = arch(RA_, .365, ZC + .02)
        low = (lambda f: ar(f, .265)) if rear else .265
        art = worn_panel(extra=lambda d: (d.raise_(np.abs(d.y - .05 * K) - .008 * K, .0018, .003), d.raise_(np.abs(d.y + .24 * K) - .020 * K, .0022, .003)))
        cutout(M, BODY, low, BELT, f0 - .006, f1 + .006, s, "rusty", art, th=.030, bone=b, on=H, seed=60 + len(b) + hash_(b), back=False, ef=[.02, .08, .16, .3] if not rear else [.6, .7, .8, .88, .94, .98])
        # inside: steel frame with holes in it, all the trim burnt away
        cutout(M, BODY, (lambda f: ar(f, .29)) if rear else .29, BELT - .012, f0 - .02, f1 + .02, s, "soot", lambda d: [d.sink(d.box(x * d.w, y * d.t, .20 * d.w, .26 * d.t, 0, .03 * K), .006, .003) for x in (-.27, .02, .29) for y in (-.18, .20)], th=.012, off=.050, bone=b, on=Inward(H), seed=70 + hash_(b))
        edge_ = lambda f, z, H=H: tuple(np.array(H.P(z, BODY.u(z, f, s))) / K * np.array((1, -1, 1)))
        for f in (f0 - .012, f1 + .012):
            z0 = low(f) if callable(low) else low
            strip(M, [tuple(np.array(edge_(f, z)) - np.array((s * .028 * math.cos(rad(open_)), 0, 0))) for z in np.linspace(z0 + .01, BELT, 7)], .022, .070, "rusty", (s, 0, 0), b)
        # window frame, handle, mirror
        top = 1.352
        F_ = lambda f, z: tuple(np.array(C_.P(z, CABIN.u(z, f, s))) / K * np.array((1, -1, 1)))
        if rear:
            path = [F_(f0 - .02, BELT), F_(f0 - .02, 1.15), F_(f0 - .02, top)] + [F_(f, top) for f in np.linspace(f0 - .2, f1 + .0, 4)] + [F_(f1 - .02, 1.20), F_(f1 + .05, 1.05), F_(f1 + .06, BELT)]
        else:
            path = [F_(f1 + .02, BELT), F_(f1 + .02, 1.15), F_(f1 + .02, top)] + [F_(f, top) for f in np.linspace(f1 + .12, .14, 4)] + [F_(.36, 1.22), F_(.62, 1.07), F_(.80, BELT)]
        strip(M, path, .030, .030, "rusty", (s, 0, .2), b)
        h = np.array(edge_((f1 + .12), .845))
        run(M, [tuple(h + np.array((s * .01, -.06, 0))), tuple(h + np.array((s * .045, -.05, 0))), tuple(h + np.array((s * .045, .09, 0))), tuple(h + np.array((s * .01, .10, 0)))], .010, "plastic", 7, .015, b)
        if not rear:
            m = np.array(edge_(.70, BELT))
            strip(M, [tuple(m + np.array((s * a, .02, .05 + a * .2))) for a in (0, .05, .10)], .05, .03, "plastic", (0, 1, 0), b)
            q = place(tuple(m + np.array((s * .19, .02, .10))), -s * 12)
            box(M, (g3(*q(0, 0, 0)), q.X, q.F, q.Z), (.20 * K, .085 * K, .13 * K), S.mat("plastic"), b, .025 * K, 3, taper=(.85, .8))
        # teeth of glass still in the channel
        g = np.random.default_rng(hash_(b) + 5)
        a0, a1 = (f1 + .08, f0 - .05) if rear else (f1 + .05, .62)
        for i in range(7):
            f, w, hh = a0 + (a1 - a0) * i / 7, (a1 - a0) / 7, g.uniform(.02, .16)
            if g.uniform() < .8:
                pane(S, [F_(f, BELT + .01), F_(f + w * .96, BELT + .01), F_(f + w * g.uniform(.4, 1), BELT + hh), F_(f + w * g.uniform(0, .4), BELT + hh * g.uniform(.2, 1))][::1 if s > 0 else -1], b)


def hash_(b):
    return sum(ord(c) * (i + 3) for i, c in enumerate(b)) % 97


def inside(M, S):
    # floor pan, tunnel, bulkhead, seats, dashboard, engine under the sprung bonnet
    pan(M, S, 0, -.45, .235, 1.50, 2.75, "soot", lambda d: ([d.raise_(d.box(x * K, y * K, .10 * K, .7 * K, 0, .03 * K), .006, .004) for x in (-.55, -.25, .25, .55) for y in (-.8, .15, .95)], d.dents(4, (.1 * K, .2 * K), .01 * K)), .03, "up", bev=.01, step=.3)
    cube(M, 0, -.3, .30, .22, 2.4, .14, "soot", .03, 2)
    cube(M, 0, .87, .62, 1.52, .035, .72, "soot", .010)
    cube(M, 0, -1.72, .60, 1.50, .035, .66, "soot", .010)
    cube(M, 0, -1.05, .43, 1.42, .05, .40, "soot", .012, pitch=-10)
    prism(M, [(.86, .66), (.62, .70), (.55, .80), (.60, .90), (.72, .945), (.92, .955), (.92, .66)], MUZZLE, Z_, 1.50, (.75, 0, 0), "soot", .02, 2)
    for x in (-.37, .37):                                                     # hood over the instruments, vents
        cube(M, x, .62, .925, .34 if x < 0 else .22, .14, .06, "soot", .02, 2, pitch=-8)
    steering(M, (-.37, .44, .86), mat="rustbare")
    burnt_seat(M, (-.37, -.02, .24), 0, 16, mat="rustbare")
    burnt_seat(M, (.37, .05, .24), -4, 34, mat="rustbare")
    burnt_seat(M, (0, -.92, .28), 0, 18, 1.28, "rustbare", True)
    run(M, [(.12, .30, .30), (.13, .26, .52)], .008, "rustbare", 6)
    cube(M, .13, .26, .54, .035, .035, .05, "soot", .01, 2)
    cube(M, .06, 1.38, .60, .56, .46, .36, "rustbare", .03, 2)                   # engine, gearbox, battery, hoses
    cube(M, .06, 1.36, .80, .40, .24, .07, "rustbare", .02, 2)
    for i in range(4):
        run(M, [(-.10 + .11 * i, 1.48, .78), (-.10 + .11 * i, 1.62, .76), (-.10 + .11 * i, 1.68, .62)], .022, "rustbare", 8, .05)
    cube(M, -.50, 1.20, .68, .24, .18, .19, "soot", .01)
    run(M, [(-.45, 1.60, .74), (-.2, 1.66, .78), (.25, 1.70, .70), (.42, 1.55, .60)], .024, "soot", 8, .1)
    cube(M, 0, 1.80, .52, 1.10, .05, .44, "rustbare", .01)                       # radiator
    for i in range(13):
        cube(M, -.48 + .08 * i, 1.83, .52, .006, .02, .40, "rustbare", .001)
    # chassis and suspension seen through the arches
    for s in (-1, 1):
        for fc in (FA, RA_):
            run(M, [(s * .16, fc, ZC), (s * .62, fc, ZC)], .028, "rustbare", 8)
            run(M, [(s * .56, fc, ZC + .05), (s * .50, fc, ZC + .42)], .032, "rustbare", 10)
            run(M, [(s * (.55 - .05 * k / 40) + .06 * math.cos(k * .9), fc + .06 * math.sin(k * .9), ZC + .12 + .24 * k / 40) for k in range(41)], .009, "rustbare", 5)
        cube(M, s * .52, 0, .205, .08, 3.3, .06, "rustbare", .01)
    run(M, [(.30, .9, .19), (.30, -1.0, .19), (.45, -1.5, .22), (.45, -2.02, .24)], .026, "rustbare", 8, .15)
    turnpart(M, [(.08, -.26), (.09, -.24), (.09, .24), (.08, .26)], (.43, -1.68, .23), MUZZLE, "rustbare", 14)


def crazed(M, q, seed, n=6):
    """The net of fine white cracks that holds a laminated screen together, on both faces of the sheet."""
    g = np.random.default_rng(seed)
    at = lambda a, b: (q[0] * (1 - a) + q[1] * a) * (1 - b) + (q[3] * (1 - a) + q[2] * a) * b
    out = unit(np.cross(q[1] - q[0], q[3] - q[0]))
    P = [[at((i + (g.uniform(-.38, .38) if 0 < i < n else 0)) / n, (j + (g.uniform(-.38, .38) if 0 < j < n else 0)) / n) for i in range(n + 1)] for j in range(n + 1)]
    V, F, uv = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            for a, b in ((1, 0), (0, 1), (1, 1) if (i + j) % 2 else (-1, 1)):
                if not (0 <= i + a <= n and j + b <= n) or g.uniform() < .16:
                    continue
                p, r = P[j][i], P[j + b][i + a]
                s_ = unit(np.cross(r - p, out)) * g.uniform(.0005, .0013)
                k = len(V)
                V += [g3(*(c + out * .0016)) for c in (p - s_, p + s_, r + s_, r - s_)]
                F.append([k, k + 1, k + 2, k + 3])
                L = float(np.linalg.norm(r - p)) * K
                uv.append([(0, 0), (.004 * K, 0), (.004 * K, L), (0, L)])
    M.add(V, F, uv, "crack_", RT)


def glass_and_floor(M, S):
    # windscreen: laminated, so it sagged in one crazed sheet and tore
    row = lambda z, u: tuple(CABIN.raw(z, u))
    n = 9
    U, Zs = np.linspace(-39, 39, n), (BELT + .03, 1.08, 1.22, 1.35)
    grid = [[np.array(row(z, u)) + np.array((0, -.10 * math.sin(math.pi * i / (n - 1)) * (j > 0) * (1 - j / 3.4), -.13 * math.sin(math.pi * i / (n - 1)) * (j in (1, 2)))) for i, u in enumerate(U)] for j, z in enumerate(Zs)]
    for j in range(3):
        for i in range(n - 1):
            if (j, i) in ((2, 3), (2, 4), (1, 4), (2, 5), (1, 1)):
                continue
            pane(S, [tuple(grid[j][i]), tuple(grid[j][i + 1]), tuple(grid[j + 1][i + 1]), tuple(grid[j + 1][i])])
            crazed(M, [np.array(grid[j][i]), np.array(grid[j][i + 1]), np.array(grid[j + 1][i + 1]), np.array(grid[j + 1][i])], 100 * j + i)
    for a in (0, 1):
        strip(M, [tuple(np.array(row((BELT + .015, 1.375)[a], u)) + np.array((0, .012, 0))) for u in np.linspace(-41, 41, 13)], .055, .035, "rustbare", (0, .7, .7))
    g = np.random.default_rng(3)
    for i in range(130):                                                      # beads of glass and flakes of paint on the road
        s = float(g.choice([-1, 1]))
        x, f, k = s * (.92 + abs(g.normal(0, .28))), g.uniform(-1.6, 1.6), g.uniform(.008, .022)
        if i < 40:
            x, f = g.normal(0, .5), (2.15 + abs(g.normal(0, .18))) * (1 if i % 2 else -1)
        a = g.uniform(0, 360)
        q = place((x, f, .006), a, g.uniform(-15, 15))
        if i % 4:
            pane(S, [q(-k, -k, 0), q(k, -k * .6, 0), q(k * .8, k, .002), q(-k * .7, k * .8, .002)])
        else:
            box(M, (g3(*q(0, 0, .002)), q.X, q.F, q.Z), (k * 2.4 * K, k * 1.8 * K, .003 * K), "rustbare", RT, .0005 * K, 1)
    for s in (-1, 1):                                                         # wipers
        run(M, [(s * .1 - .25, .93, .985), (s * .1 + .20, .80, 1.05)], .007, "rustbare", 5)
    for k, (x, f, w, l, h) in enumerate(((.80, FA, .26, .34, .06), (-.74, FA, .22, .32, .035), (.15, 1.35, .55, .40, .045), (.76, RA_, .20, .30, .03), (-.76, RA_, .20, .30, .03), (.1, -1.75, .60, .30, .035), (.98, .35, .20, .42, .025), (-1.0, -.75, .24, .40, .022))):       # ash where something burned longest
        def high(a, b):
            n = [.5 + .5 * float(vnoise(np.array([[a * q, b * q, k * 3.1]]))[0]) for q in (5.0, 13.0, 34.0)]
            r = math.hypot((a - x) / w, (b - f) / l) + .34 * (n[0] - .5) + .20 * (n[1] - .5) + .13 * (n[2] - .5)          # the edge frays where it meets the road
            return max(0, 1 - r * r) ** .8 * (.55 + .9 * n[1]) - .10 if r < 1 else -.10
        V, F, uv, ns, nr = [g3(x, f, .004 + h * max(.1, high(x, f)))], [], [], 56, 7
        for i in range(ns):
            c, s_ = w * math.cos(2 * math.pi * i / ns), l * math.sin(2 * math.pi * i / ns)
            R = next((q for q in np.arange(.25, 1.6, .02) if high(x + c * q, f + s_ * q) <= 0), 1.0)
            for j in range(1, nr + 1):
                q = R * (j / nr) ** .8
                V.append(g3(x + c * q, f + s_ * q, .003 + h * max(0, high(x + c * q, f + s_ * q)) if j < nr else -.002))
        at = lambda i, j: 0 if j == 0 else 1 + (i % ns) * nr + j - 1
        for i in range(ns):
            for j in range(nr):
                q = [at(i, j), at(i, j + 1), at(i + 1, j + 1)] + ([at(i + 1, j)] if j else [])
                F.append(q[::-1])
                uv.append([(V[a][0], V[a][1]) for a in q[::-1]])
        M.add(V, F, uv, "ash", RT)
        for _ in range(16):                                                   # flakes the wind took a little further
            a, r, c = g.uniform(0, 6.283), g.uniform(1.0, 1.6), g.uniform(.008, .026)
            q = place((x + w * r * math.cos(a), f + l * r * math.sin(a), .004), g.uniform(0, 360), g.uniform(-8, 8))
            prism(M, shape2d(g, 6, c, c * g.uniform(.5, 1), .3), q.X, q.F, .0015, q(0, 0, .0015), "ash", 0)
    for (x, s, fc), (flat, bare, steer) in {(.745, 1, FA): (1, True, -14), (-.745, -1, FA): (1.0, False, -14), (.745, 1, RA_): (1.0, False, 0), (-.745, -1, RA_): (1.0, False, 0)}.items():
        tyre(M, (x, fc, WR * (1 - .16 * flat) if not bare else WR * .955), WR, .20, s, flat, ("hose", "rustbare"), 5, RT, bare, steer)


def build_wrecked_car():
    paints = {"soot": ((.030, .027, .025), (.018, .016, .015)), "plastic": ((.052, .050, .048), (.030, .029, .028)), "lamp_": ((.240, .018, .012), (.140, .010, .008)), "crack_": ((.50, .54, .52), (.36, .39, .38))}
    bones = [(RT, None, (0, 0, 0), (0, .5, 0))] + [(b, RT, (s * .83, f0, .30), (s * .83, f0, .90)) for b, (s, f0, f1, o) in DOORS.items()] + [("bonnet", RT, (0, .88, .97), (0, 1.4, .95)), ("tailgate", RT, (0, -1.60, 1.36), (0, -1.85, 1.0))]
    return build_place("Wrecked Car", 2.05, {"wreck_body": lambda M, S: (bodywork(M, S), doors(M, S)), "wreck_rest": lambda M, S: (inside(M, S), glass_and_floor(M, S))}, bones, res=1200, use=("rusty", "rustbare"), paints=paints, glass=((.100, .125, .118), .50),
                       cloths=dict(ash=((.110, .105, .098), (.190, .182, .170))), rustpaint=((.200, .196, .188), (.115, .112, .108)), rustc=((.085, .036, .019), (.235, .092, .036), (.330, .165, .080)), mark=(.03, .03, .03), dusty=.42, dustcol=(.34, .32, .29), wear=.005)


if __name__ == "__main__":
    finish(build_wrecked_car(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
