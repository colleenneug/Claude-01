# needs: home
# ============================================================================
#  HOSPITAL CORRIDOR  (id: hospital_corridor)   4 m section of St. Anne's
#  Pale green wall with a handrail and wall guard, vinyl floor, a ceiling that
#  is coming down, a bed left against the wall, drip stand, ward signs, papers
#  all over the floor. Bones: root, lamp (hangs by one corner), sign, bed, drip
# ============================================================================
ID = "hospital_corridor"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
H, DEEP, TH = 2.70, 2.60, .16
BX, BF, BZ = -.55, .52, .56                                                     # bed: middle, distance from the wall, top of its frame


def shell_(M, S):
    def paint_(d):
        z = lambda v: (v - H / 2) * K
        d.m["tone"] = noise2(d, 1.1) * .7
        d.paint("accent", d.y - z(1.02), 1.0, .0015)                          # darker washable paint below the rail
        d.paint("rubber", np.abs(d.y - z(1.02)) - .010 * K, .55, .0015)
        d.paint("decal", np.maximum(np.abs(d.y - z(1.98)) - .045 * K, 0), .9, .001)                  # guide line: blue = wards
        d.text("WARD 3", 1.05 * K, z(1.98), .055 * K, 0, "trim", .18)
        d.text("WARD 3", -1.20 * K, z(1.98), .055 * K, 0, "trim", .18)
        d.scuffs(26, (.05 * K, .45 * K))
        weep(d, "stain", [(d.rng.uniform(-1.9, 1.9), H / 2) for _ in range(5)] + [(.62, H / 2), (.70, H / 2), (.55, H / 2)], (.4, 1.9), (.02, .10), .8)
        fissures(d, 3, .0022, (.4, 1.3), "decal")
        for _ in range(8):
            q = blotch(d, d.rng.uniform(-1.9, 1.9) * K, z(d.rng.uniform(.2, 2.4)), d.rng.uniform(.010, .035) * K)
            d.sink(q, .0018, .001), d.paint("thread", q, .9)
        for a in range(5):                                                    # a trolley went along the wall
            d.paint("rubber", d.path([(-1.9 * K, z(.62 + .012 * a)), (-.3 * K, z(.60 + .016 * a)), (1.6 * K, z(.70 + .010 * a))]) - .0016 * K, .35, .001)
    def next_door(d):                                                         # the store room behind it: same paint, no lettering
        z = lambda v: (v - H / 2) * K
        d.m["tone"] = noise2(d, 1.1) * .7
        d.paint("accent", d.y - z(1.02), 1.0, .0015)
        d.paint("rubber", np.abs(d.y - z(1.02)) - .010 * K, .55, .0015)
        weep(d, "stain", [(d.rng.uniform(-1.9, 1.9), H / 2) for _ in range(9)], (.4, 1.9), (.02, .10), .8)
        fissures(d, 5, .0022, (.4, 1.5), "decal")
        d.scuffs(16, (.05 * K, .45 * K))
        for x, w, h in ((-1.15, .9, 1.9), (.55, 1.3, 1.5)):                   # paler where shelves stood for years
            q = d.box(x * K, z(h / 2), w * K, h * K)
            d.paint("stain", np.abs(q) - .010 * K, .5, .004)
    wallcut(M, -2, 2, 0, H, 0, TH, "wall_a", paint_, [0], [1.02], None, "wall_a", seed=4, rear=next_door)

    def floor_(d):
        d.m["tone"] = noise2(d, 1.4) * .8
        for x in (-1.0, 1.0):
            d.groove(np.abs(d.x - x * K), .003 * K, .0008, .5)
        d.paint("accent", np.abs(d.y - .86 * K) - .09 * K, .85, .001)          # dark border strip along the wall
        d.paint("decal", np.abs(d.y - .20 * K) - .035 * K, .85, .001)          # blue line on the floor
        d.scuffs(40, (.05 * K, .5 * K))
        for _ in range(9):
            a, b = d.rng.uniform(-1.8, 1.8), d.rng.uniform(-1.1, 1.0)
            d.paint("rubber", d.path([(a * K, b * K), ((a + d.rng.uniform(-.7, .7)) * K, (b + d.rng.uniform(-.2, .2)) * K)]) - .005 * K, .35, .003 * K)
        q = blotch(d, .66 * K, .42 * K, .34 * K)                              # puddle under the broken ceiling
        d.paint("scuff", q, .9, .01 * K)
        d.stain(-1.4 * K, .9 * K, .4 * K, .6), d.stain(1.4 * K, -.6 * K, .5 * K, .5)
    pan(M, S, 0, DEEP / 2, 0, 4, DEEP, "vinyl", floor_, .06, "up", bev=.004, step=.35, off=-.06, seed=7)
    pts = [(.66 + (.30 + .05 * math.sin(3 * a) + .03 * math.sin(5 * a + 1)) * math.cos(a), -(.86 + (.20 + .03 * math.cos(2 * a)) * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 48)[:-1]]
    prism(M, pts, X_, Y_, .0022, (0, 0, .0004), "puddle", .001, 2)
    # coved skirting, handrail, crash rail, corner guards
    prism(M, [(0, .11), (.004, .11), (.006, .030), (.020, .010), (.045, .001), (0, .001)], MUZZLE, Z_, 4.0, (2, 0, 0), "vinyl2", .001)
    prism(M, [(.030, .845), (.058, .845), (.064, .870), (.064, .925), (.056, .955), (.036, .962), (.028, .950), (.028, .858)], MUZZLE, Z_, 4.0, (2, 0, 0), "wood", .006, 3)
    pan(M, S, 0, .012, .44, 4.0, .20, "vinyl2", lambda d: (d.scuffs(24, (.05 * K, .4 * K)), d.scrapes(20, (.05 * K, .4 * K), (.001 * K, .004 * K))), .022, bev=.007, step=.6)
    for x in (-1.6, -.55, .5, 1.55):
        cube(M, x, .018, .895, .045, .036, .055, "steel", .004, 2)
        bolts_on(M, [(x, .006, .935)], MUZZLE, .006, .003)
    # wall things: bed-head panel with gas outlets, sockets, gel dispenser, notice frame, clock
    cube(M, BX - .62, .024, 1.48, .56, .048, .19, "white_", .008, 2)
    for i, (x, m, t) in enumerate(((-.20, "blue_p", "O2"), (-.10, "black_", "AIR"), (.0, "yellow_", "VAC"))):
        turnpart(M, [(.024, 0), (.024, .008), (.016, .011), (.016, .020), (.010, .021), (.009, .014), (0, .014)], (BX - .62 + x, .048, 1.495), MUZZLE, m, 20)
        pan(M, S, BX - .62 + x, .0485, 1.445, .040, .018, "white_", lambda d, t=t: d.text(t, 0, 0, .012 * K, 0, "decal", .18), .0008, bev=.0002)
    for x in (.12, .21):
        pan(M, S, BX - .62 + x, .048, 1.48, .070, .070, "white_", lambda d: [d.sink(d.disc(s * .0095 * K, 0, .0040 * K), .004, .0005) for s in (-1, 1)] + [d.groove(np.abs(d.disc(0, 0, .024 * K)), .0015 * K, .001)], .007, bev=.002, step=.1)
    turnpart(M, [(.014, 0), (.016, .010), (.016, .10), (.012, .108)], (BX - .82, .10, 1.36), Z_, "clearish", 16)
    run(M, [(BX - .82, .062, 1.495), (BX - .82, .10, 1.50), (BX - .82, .10, 1.47)], .006, "steel", 8, .02)
    run(M, [(BX - .82, .105, 1.355), (BX - .80, .14, 1.12), (BX - .70, .20, .98), (BX - .60, .30, BZ + .20)], .0042, "tube_", 7, .06)
    cube(M, 1.60, .055, 1.36, .115, .11, .25, "white_", .014, 3)
    pan(M, S, 1.60, .111, 1.39, .085, .13, "white_", lambda d: (d.paint("accent", d.disc(0, .025 * K, .024 * K)), d.text("CLEAN HANDS", 0, -.025 * K, .010 * K, 0, "decal", .18), d.text("SAVE LIVES", 0, -.042 * K, .010 * K, 0, "decal", .18)), .0010, bev=.0003)
    turnpart(M, [(.010, 0), (.012, -.030), (.006, -.040), (0, -.041)], (1.60, .070, 1.235), Z_, "black_", 12)
    pan(M, S, .92, 0, 1.52, .62, .46, "cork", lambda d: d.scuffs(4), .012, bev=.002, step=.3)
    for s in (-1, 1):
        cube(M, .92 + s * .315, .010, 1.52, .022, .024, .50, "steel", .003)
        cube(M, .92, .010, 1.52 + s * .235, .65, .024, .022, "steel", .003)
    for i, (x, z, w, h, sp, t) in enumerate(((.73, 1.56, .17, .24, 3, "VISITING"), (.93, 1.60, .15, .21, -4, "ROTA"), (1.12, 1.55, .17, .22, 5, "PLEASE WAIT"), (.94, 1.385, .19, .12, -2, "LOST CAT"))):
        pan(M, S, x, .0125, z, w, h, "paper", sheet_of(t, i), .0009, bev=.0002, step=.06, lip=.002, spin=sp, tilt=1.5)
        drum(M, (x, .014, z + h / 2 - .014), MUZZLE, .005, .007, ("red_", "yellow_", "blue_p", "red_")[i], 10, .001)
    # an old clock that stopped
    turnpart(M, [(0, .0), (.135, 0), (.142, .010), (.142, .030), (.132, .036), (.126, .030)], (-1.62, 0, 2.24), MUZZLE, "black_", 44, caps=(True, False))
    face(M, S, g3(-1.62, .026, 2.24), X_, Z_, .252 * K, .252 * K, "white_", dial_, .0010 * K, cut=.0738 * K, bone=RT, bev=.0003 * K, step=.05 * K)
    for a, L, w in ((222, .070, .010), (64, .098, .007)):
        d_ = X_ * math.sin(rad(a)) + Z_ * math.cos(rad(a))
        box(M, (g3(-1.62, .0285, 2.24) + d_ * (L / 2 - .010) * K, np.cross(d_, MUZZLE), d_, MUZZLE), (w * K, L * K, .0014 * K), "black_", RT, .0003 * K, 1)


def dial_(d):
    for i in range(60):
        a = rad(6 * i)
        k = .116
        d.paint("decal", d.path([(k * K * math.sin(a), k * K * math.cos(a)), ((.108 if i % 5 else .098) * K * math.sin(a), (.108 if i % 5 else .098) * K * math.cos(a))]) - (.0008 if i % 5 else .0022) * K)
    for i in range(1, 13):
        a = rad(30 * i)
        d.text(str(i), .080 * K * math.sin(a), .080 * K * math.cos(a), .021 * K, 0, "decal", .15)


def sheet_of(title, seed=0):
    def f(d):
        g = np.random.default_rng(seed + 3)
        d.text(title, 0, .36 * d.t, min(.075 * d.t, d.w / max(len(title), 1) / .95), 0, "decal", .17)
        n = int(d.t / (.0105 * K))
        for i in range(n):
            y = .24 * d.t - i * .0105 * K
            if y < -.42 * d.t:
                break
            if g.uniform() < .14:
                continue
            w = d.w * g.uniform(.45, .84)
            d.paint("decal", d.box(-.42 * d.w + w / 2, y, w, .0026 * K), .7)
        if seed % 3 == 0:
            d.paint("thread", d.path([(.10 * d.w, -.36 * d.t), (.18 * d.w, -.33 * d.t), (.22 * d.w, -.38 * d.t), (.36 * d.w, -.32 * d.t)]) - .0006 * K, .9)
        for a in (-.17, .17):
            d.groove(np.abs(d.y - a * d.t), .0010 * K, .0006, .15)
        d.stain(g.uniform(-.3, .3) * d.w, g.uniform(-.3, .3) * d.t, .03 * K, .5)
    return f


def ceiling(M, S):
    """Suspended ceiling, two bays deep; three boards are gone, one hangs, wet edges."""
    g = np.random.default_rng(9)
    t = .60
    nx, nf = 6, 4
    x0 = -t * nx / 2
    for i in range(nx + 1):
        x = max(-1.995, min(1.995, x0 + i * t)) if 0 < i < nx else (-1.99 if i == 0 else 1.99)
        prism(M, [(-.012, 0), (.012, 0), (.012, .002), (.0015, .002), (.0015, .032), (-.0015, .032), (-.0015, .002), (-.012, .002)], X_, Z_, DEEP, (x, 0, H - .004), "white_", .0003)
    for j in range(nf + 1):
        f = .10 + j * t
        cube(M, 0, f, H - .003, 3.98, .024, .002, "white_", .0004)
        cube(M, 0, f, H + .012, 3.98, .003, .030, "white_", .0004)
    gone, lamp_at = {(3, 1), (4, 1), (3, 0)}, (4, 2)
    for i in range(nx):
        for j in range(nf):
            xa, xb = max(-1.985, x0 + i * t), min(1.985, x0 + (i + 1) * t)
            x, f, w = (xa + xb) / 2, .10 + (j + .5) * t, xb - xa
            if (i, j) in gone or (i, j) == lamp_at or (i, j) == (1, 2):
                continue
            wet = min(math.hypot(i - a, j - b) for a, b in gone) < 1.5
            pan(M, S, x, f, H + .010, w - .008, t - .008, "board", lambda d, wet=wet: (d.stain(d.rng.uniform(-.2, .2) * K, d.rng.uniform(-.2, .2) * K, .30 * K, 1.0) if wet else None, d.stain(.1 * K, 0, .12 * K, .6) if wet else None), .012, "down", bev=.002, step=.3, tilt=g.uniform(-1.2, 1.2), seed=60 + i * 7 + j, rear=True)
    # one board fell and broke, another hangs by an edge
    pan(M, S, x0 + 3.5 * t + .02, .10 + 1.5 * t - .02, H - .20, .56, .55, "board", lambda d: d.stain(0, .1 * K, .3 * K, 1.0), .012, "down", bev=.002, step=.2, tilt=48, seed=91, rear=True)
    for k, (x, f, w, l, a) in enumerate(((.92, 1.42, .34, .26, 20), (1.22, 1.20, .22, .20, -35), (.60, 1.60, .16, .12, 60), (.98, 1.72, .10, .14, 10))):
        P = shape2d(g, 9, w, l, .16)
        q = place((x, f, .006 + .004 * (k == 1)), a, 2 * (k == 1), 3 * (k == 0))
        prism(M, P, q.X, q.F, .012, q(0, 0, .012), "board", .0015)
    # what is above it: duct, pipes, cables that hang out
    turnpart(M, [(.115, -1.9), (.115, 1.9)], (0, .75, H + .28), X_, "steel", 20)
    for x in np.arange(-1.6, 1.8, .4):
        turnpart(M, [(.115, -.010), (.120, -.006), (.120, .006), (.115, .010)], (x, .75, H + .28), X_, "steel", 20, caps=(False, False))
    run(M, [(-1.95, .32, H + .20), (1.95, .32, H + .20)], .022, "copper", 10)
    run(M, [(-1.95, .24, H + .20), (1.95, .24, H + .20)], .016, "steel", 9)
    for i in range(3):
        run(M, [(.10 + .1 * i, .55 + .1 * i, H + .16), (.50 + .05 * i, .75 + .04 * i, H + .04), (.62 + .05 * i, .84 + .05 * i, H - .30 - .16 * i), (.60 + .07 * i, .86, H - .48 - .22 * i)], .0045, ("black_", "white_", "red_")[i], 6, .06)
    for x in (-1.2, .0, 1.2):
        for f in (.7, 1.9):
            run(M, [(x, f, H + .03), (x, f, H + .50)], .0020, "steel", 4)
    # light that still works
    x, f = x0 + 1.5 * t, .10 + 2.5 * t
    troffer(M, S, place((x, f, H + .002)), RT)


def troffer(M, S, q, b):
    w = .588
    folded(M, q, w, w, .006, [(.0, .0), (.0, .070), (.02, .075)], "white_", b, floor=("last",), n=2)
    for s in (-1, 1):
        box(M, (g3(*q(s * (w / 2 - .012), 0, -.002)), q.X, q.F, q.Z), (.024 * K, w * K, .008 * K), "white_", b, .001 * K, 1)
        box(M, (g3(*q(0, s * (w / 2 - .012), -.002)), q.X, q.F, q.Z), ((w - .048) * K, .024 * K, .008 * K), "white_", b, .001 * K, 1)
    box(M, (g3(*q(0, 0, .040)), q.X, q.F, q.Z), ((w - .03) * K, (w - .03) * K, .004 * K), "white_", b, .001 * K, 1)
    for k in (-.17, 0, .17):
        c = q(0, k, .022)
        turnpart(M, [(.0125, -.262), (.0125, .262)], c, q.X, "tube", 12, b, wear=False)
        for s in (-1, 1):
            box(M, (g3(*q(s * .272, k, .024)), q.X, q.F, q.Z), (.020 * K, .030 * K, .036 * K), "white_", b, .002 * K, 1)
    for i in range(9):                                                        # louvre
        a = (i - 4) * .060
        box(M, (g3(*q(a, 0, .004)), q.X, q.F, q.Z), (.0016 * K, (w - .05) * K, .016 * K), "steel", b, .0003 * K, 1)
    for i in range(4):
        a = (i - 1.5) * .135
        box(M, (g3(*q(0, a, .004)), q.X, q.F, q.Z), ((w - .05) * K, .0016 * K, .016 * K), "steel", b, .0003 * K, 1)


def hanging(M, S):
    # the second light came down at one end: chain, bare wires
    t = .60
    x, f = -1.8 + 4.5 * t, .10 + 2.5 * t
    c = (x + .02, f - .02, H - .235)
    q2 = place(c, 8, 0, -44)
    troffer(M, S, q2, "lamp")
    e = [q2(.27, s * .25, .074) if q2(.27, 0, 0)[2] > q2(-.27, 0, 0)[2] else q2(-.27, s * .25, .074) for s in (-1, 1)]
    for p in e:
        run(M, [p, (p[0], p[1], H + .02)], .0022, "steel", 5, 0, "lamp")
    run(M, [q2(0, .0, .074), (x - .03, f, H + .08), (x + .06, f - .10, H + .16)], .0050, "white_", 7, .05, "lamp")
    # ward sign on two rods
    zs, xs, fs = 2.36, -1.02, 1.36
    cube(M, xs, fs, zs, 1.20, .040, .30, "white_", .006, 2, bone="sign")
    for look, s in (("front", 1), ("back", -1)):
        def art(d, s=s):
            d.paint("accent", -np.ones_like(d.x), 1.0)
            for i, (n, a) in enumerate((("WARD 3   CHILDREN", 180), ("X-RAY   THEATRES", 0))):
                y = (.066 - .132 * i) * K
                k = 1 if (a == 0) == (s > 0) else -1
                d.text(n, -k * .06 * K, y, .058 * K, 0, "trim", .17)
                px = k * .50 * K
                d.paint("trim", d.box(px - k * .012 * K, y, .070 * K, .016 * K))
                d.paint("trim", np.maximum(np.abs(d.y - y) - k * (px + k * .055 * K - d.x) * .75, -k * (d.x - px)))
            d.paint("trim", np.abs(d.y) - .002 * K)
            d.scuffs(8, (.03 * K, .2 * K))
        pan(M, S, xs, fs + s * .0205, zs, 1.17, .275, "sign_", art, .0015, look, bev=.0005, step=.4, bone="sign")
    for s in (-1, 1):
        run(M, [(xs + s * .5, fs, zs + .15), (xs + s * .5, fs, H + .02)], .006, "steel", 8, 0, "sign")


def bed(M, S):
    b, x, f, z = "bed", BX, BF, BZ
    L, W = 2.02, .88
    # chassis, castors, lifting legs
    for s in (-1, 1):
        beam(M, (x - L / 2 + .10, f + s * .30, .22), (x + L / 2 - .10, f + s * .30, .22), .040, .060, "cream", "box", bev=.005, bone=b)
        run(M, [(x - .62, f + s * .27, .24), (x + .30, f + s * .27, z - .06)], .018, "steel", 10, 0, b)
        run(M, [(x + .62, f + s * .24, .24), (x - .30, f + s * .24, z - .06)], .018, "steel", 10, 0, b)
    for a in (-1, 1):
        beam(M, (x + a * (L / 2 - .14), f - .32, .22), (x + a * (L / 2 - .14), f + .32, .22), .040, .060, "cream", "box", bev=.005, bone=b)
        for s in (-1, 1):
            castor(M, (x + a * (L / 2 - .14), f + s * .32, .19), 24 * a * s + 10, b)
    drum(M, (x - .16, f - .27, (z + .18) / 2), MUZZLE, .022, .54, "steel", 14, .003, b)
    # deck: frame, mattress base in two parts, the head part raised
    for s in (-1, 1):
        beam(M, (x - L / 2 + .04, f + s * (W / 2 - .03), z - .045), (x + L / 2 - .04, f + s * (W / 2 - .03), z - .045), .035, .050, "cream", "box", bev=.005, bone=b)
    for a in (-.92, -.3, .3, .92):
        beam(M, (x + a, f - W / 2 + .03, z - .045), (x + a, f + W / 2 - .03, z - .045), .030, .040, "cream", "box", bev=.003, bone=b)
    hd = 30                                                                   # degrees the head end is up
    xh = x - .30
    P = lambda s_, c, h=0: (xh - s_ * math.cos(rad(hd)) - h * math.sin(rad(hd)), c, z + s_ * math.sin(rad(hd)) + h * math.cos(rad(hd)))
    cube(M, x + .35, f, z - .010, 1.27, W - .10, .018, "steel", .003, bone=b)
    m_ = P(.34, f)
    cube(M, m_[0], m_[1], m_[2] - .010, .70, W - .10, .018, "steel", .003, roll=-hd, bone=b)
    run(M, [P(.40, f, -.02), (xh - .10, f, z - .12)], .016, "steel", 10, 0, b)
    q1 = place((x + .335, f, z + .062))
    b1 = cushion(M, q1, 1.25, W - .06, .125, "matt", 1.0, ("matt", .0040), 3, ((-.2, .05, .20, .012),), .0030, 28, b)
    q2 = basis(P(.355, f, .062), (math.cos(rad(hd)), 0, -math.sin(rad(hd))), (0, 1, 0))
    b2 = cushion(M, q2, .73, W - .06, .125, "matt", 1.0, ("matt", .0040), 4, (), .0030, 24, b)
    q3 = basis(P(.48, f + .03, .185), (math.cos(rad(hd)), 0, -math.sin(rad(hd))), (0, 1, 0))
    b3 = cushion(M, q3, .42, .64, .140, "linen", 0.0, ("linen", .0026), 6, ((.02, .02, .11, .045),), .0055, 30, b)
    # sheet: dropped, half dragged off the front
    Pt, F, flat = crumpled(1.55, 1.80, 60, 70, (x + .30, f + .34), (.86, .74), z + .26, 14, .040, 10)
    Pt = drop_cloth(Pt, F, [b1, b2, b3, solid_box(x, f, .22, L - .16, .70, .07), solid_box(x + .35, f + W / 2 + .035, z + .12, .80, .04, .30), solid_box(x + L / 2 + .02, f, z + .12, .10, W + .04, .46)], 80, stiff=1.6, weight=.45, gap=.007, floor=0.0, seed=2)
    cloth_part(M, Pt, F, flat, "linen", .0042, b)
    # end boards and the fall rail (front one still up)
    for a in (-1, 1):
        xe = x + a * (L / 2 - .01)
        zt = z + (.46 if a < 0 else .34)
        prism(M, [(-W / 2 + .02, z - .02), (W / 2 - .02, z - .02), (W / 2 - .02, zt - .08), (W / 2 - .10, zt), (-W / 2 + .10, zt), (-W / 2 + .02, zt - .08)], MUZZLE, Z_, .020, (xe + .010, f, 0), "wood_y", .006, 2, b)
        P_ = [(xe, f - W / 2 + .02, z - .05), (xe, f - W / 2 + .02, zt - .06), (xe, f - W / 2 + .10, zt + .012), (xe, f + W / 2 - .10, zt + .012), (xe, f + W / 2 - .02, zt - .06), (xe, f + W / 2 - .02, z - .05)]
        run(M, P_, .015, "steel", 10, .05, b)
        for s in (-1, 1):
            turnpart(M, [(.045, 0), (.050, .004), (.050, .022), (.045, .026)], (xe + .03 * a, f + s * (W / 2 - .02), z - .02), Z_, "hose", 18, b)
    fr = f + W / 2 + .035
    for h in (z + .27, z + .02):
        run(M, [(x - .02, fr, h), (x + .74, fr, h)], .0125, "steel", 10, 0, b)
    for i in range(6):
        run(M, [(x + .02 + .136 * i, fr, z + .02), (x + .02 + .136 * i, fr, z + .27)], .0085, "steel", 8, 0, b)
    for x_ in (x + .05, x + .67):
        run(M, [(x_, fr - .035, z - .045), (x_, fr, z - .02), (x_, fr, z + .02)], .010, "steel", 8, .01, b)
    # clipboard hooked on the foot end
    xe = x + L / 2 + .020
    q = basis((xe + .012, f + .10, z + .14), (0, -1, 0), (0, 0, 1))
    box(M, (g3(*q(0, 0, 0)), q.X, q.F, q.Z), (.225 * K, .315 * K, .004 * K), "wood_y", b, .001 * K, 1)
    pan(M, S, xe + .0145, f + .10, z + .130, .205, .270, "paper", sheet_of("PATIENT CHART", 3), .0010, "right", bev=.0002, step=.06, lip=.002, bone=b)
    box(M, (g3(xe + .018, f + .10, z + .285), X_, Y_, Z_), (.010 * K, .10 * K, .022 * K), "steel", b, .002 * K, 1)


def castor(M, p, yaw, b, r=.062):
    x, f, z = p
    q = place((x, f, 0), yaw)
    turnpart(M, [(.012, 0), (.012, .05), (.026, .052), (.026, .062), (0, .064)], (x, f, z - .055), Z_, "steel", 14, b)
    for s in (-1, 1):
        prism(M, [(-.030, .130), (.026, .130), (.046, .070), (.044, .050), (.024, .050), (-.024, .110)], q.F, q.Z, .004, q(s * .0215 + .002, 0, 0), "cream", .001, 1, b)
    turnpart(M, [(r * .62, -.013), (r * .92, -.016), (r, -.010), (r, .010), (r * .92, .016), (r * .62, .013), (.012, .012), (.012, -.012)], q(0, .034, r), q.X, "hose", 26, b, caps=(False, False))
    turnpart(M, [(.0075, -.026), (.0075, .026)], q(0, .034, r), q.X, "steel", 10, b)
    box(M, (g3(*q(0, .100, .100)), q.X, q.F, q.Z), (.030 * K, .045 * K, .008 * K), "red_", b, .002 * K, 1)


def drip(M, S):
    b, x, f = "drip", .76, .42
    for i in range(5):
        a = rad(72 * i + 20)
        run(M, [(x, f, .115), (x + .10 * math.cos(a), f + .10 * math.sin(a), .100), (x + .27 * math.cos(a), f + .27 * math.sin(a), .070)], .0105, "steel", 8, .02, b)
        c = (x + .275 * math.cos(a), f + .275 * math.sin(a), .026)
        turnpart(M, [(.018, -.010), (.026, -.009), (.026, .009), (.018, .010)], c, unit(vec(-math.sin(a + .4), -math.cos(a + .4), 0)), "hose", 18, b)
        run(M, [(c[0], c[1], .07), (c[0], c[1], .045)], .005, "steel", 6, 0, b)
    turnpart(M, [(.032, .085), (.034, .10), (.030, .135), (.014, .150)], (x, f, 0), Z_, "steel", 20, b)
    run(M, [(x, f, .12), (x, f, 1.12)], .0125, "steel", 12, 0, b)
    turnpart(M, [(.017, 1.09), (.020, 1.10), (.020, 1.15), (.014, 1.16)], (x, f, 0), Z_, "black_", 16, b)
    run(M, [(x, f, 1.12), (x, f, 1.92)], .0085, "steel", 10, 0, b)
    for i in range(4):
        a = rad(90 * i + 30)
        d = np.array((math.cos(a), math.sin(a), 0))
        o = np.array((x, f, 1.92))
        run(M, [tuple(o), tuple(o + d * .06 + (0, 0, .025)), tuple(o + d * .115 + (0, 0, .005)), tuple(o + d * .125 + (0, 0, .032))], .0040, "steel", 7, .015, b)
    # pump box with a screen, two bags, lines
    cube(M, x, f + .055, 1.26, .125, .10, .19, "cream", .012, 3, bone=b)
    pan(M, S, x, f + .106, 1.295, .095, .060, "screen", lambda d: (d.paint("glow", -np.ones_like(d.x), .10), d.text("ALARM", 0, .012 * K, .0150 * K, 0, "accent", .17), d.text("000 ML", 0, -.013 * K, .0125 * K, 0, "glow", .17)), .0012, bev=.0004, step=.1, bone=b)
    for i in range(4):
        box(M, (g3(x - .036 + .024 * i, f + .107, 1.235), X_, MUZZLE, Z_), (.016 * K, .004 * K, .012 * K), ("blue_p", "blue_p", "yellow_", "red_")[i], b, .0015 * K, 1)
    for i, (a, full) in enumerate(((30, .55), (210, .10))):
        d = np.array((math.cos(rad(a)), math.sin(rad(a)), 0))
        c = np.array((x, f, 1.90)) + d * .120
        rows = []
        for t in np.linspace(0, 1, 12):
            w = .052 * min(1, .35 + 3 * t, .30 + 3.6 * (1 - t))
            h = (.004 + .017 * full * smooth(.15, .7, t) * (1 - smooth(.86, 1.0, t)) + .004 * math.sin(t * 9)) 
            rows.append([g3(c[0] + (-d[1] * math.cos(k) * w + d[0] * math.sin(k) * h), c[1] + (d[0] * math.cos(k) * w + d[1] * math.sin(k) * h), c[2] - .02 - .20 * t) for k in np.linspace(0, 2 * math.pi, 19)[:-1]])
        grid_tube(M, rows, "clearish", b)
        q_ = tuple(c + (0, 0, -.228))
        turnpart(M, [(.0055, 0), (.0055, .014), (.004, .016)], q_, Z_, "blue_p" if i else "white_", 10, b)
        turnpart(M, [(.004, -.070), (.0095, -.062), (.0095, -.020), (.005, -.014), (.004, 0)], q_, Z_, "clearish", 12, b)
        run(M, [(q_[0], q_[1], q_[2] - .068), (q_[0] + .02, q_[1] + .03, 1.42), (x + .02 * (1 - 2 * i), f + .10, 1.36)], .0028, "tube_", 6, .05, b)
    run(M, [(x, f + .10, 1.16), (x - .04, f + .16, .86), (x - .16, f + .22, .40), (x - .18, f + .34, .008), (x - .06, f + .50, .005), (x + .12, f + .46, .005), (x + .20, f + .60, .005)], .0028, "tube_", 6, .08, b)
    run(M, [(x + .20, f + .60, .005), (x + .235, f + .635, .006)], .0045, "blue_p", 8, 0, b)


def papers(M, S):
    g = np.random.default_rng(23)
    T = ["DISCHARGE", "NOTES", "X-RAY REQUEST", "TRANSFER", "BLOOD TEST", "EVACUATE NOW", "MENU", "CONSENT"]
    for i in range(26):
        x, f = g.uniform(-1.85, 1.85), g.uniform(.95, 2.5) if i % 4 else g.uniform(.2, .95)
        if abs(x - .66) < .32 and abs(f - .86) < .24:
            continue
        w, h = (.21, .297) if i % 5 else (.148, .21)
        a = g.uniform(0, 360)
        curl(M, S, (x, f, .0012 + .0006 * (i % 4)), w, h, a, sheet_of(T[i % len(T)], i), g.uniform(.0, .030) if i % 3 == 0 else 0, i)
    # folder burst open, a dropped shoe cover box, a teddy somebody will miss
    for k, (x, f, a) in enumerate(((-.30, 1.62, 25), (-.46, 1.70, -30))):
        cube(M, x, f, .003 + .003 * k, .24, .32, .0022, "folder", .0005, yaw=a)
    bear(M, (1.52, .55, 0), -28)


def curl(M, S, p, w, h, yaw, art, lift, seed):
    """Sheet of paper, one corner lifting."""
    q = place(p, yaw)

    class Leaf:
        def P(self, t, u):
            k = max(0, (t / h + u / w + .25)) / 1.25
            return g3(*q(u, t, lift * k ** 2.2))

        def C(self, t, u):
            return self.P(t, u) - Z_

        def N(self, t, u):
            return Z_
    s = Leaf()
    s2 = Leaf()
    s2.P = lambda t, u: Leaf.P(s, -t, u)
    plate(M, s2, (-h / 2, h / 2), (-w / 2, w / 2), 0, .0006 * K, "paper", RT, art=art, bev=.0002 * K, step=(.045 if lift else .15) * K, lip=.002 * K, seed=seed)


def bear(M, p, yaw):
    q = place(p, yaw)
    blob = lambda c, r, mat="fur", s=(1, 1, 1), n=16: grid_tube(M, [[g3(*q(c[0] + r * s[0] * math.sin(a) * math.cos(k), c[1] + r * s[1] * math.sin(a) * math.sin(k), c[2] + r * s[2] * math.cos(a))) for k in np.linspace(0, 2 * math.pi, n + 1)[:-1]] for a in np.linspace(.06, math.pi - .06, n // 2 + 1)], mat, RT)
    blob((0, 0, .075), .072, s=(1, .85, 1.08))
    blob((0, .012, .185), .056, s=(1.05, .95, .95))
    blob((0, .062, .176), .026, "fur2")
    turnpart(M, [(0, .006), (.007, .004), (.008, 0), (0, -.003)], q(0, .090, .184), unit(q.F), "black_", 10)
    for s in (-1, 1):
        blob((s * .042, -.004, .232), .020, s=(1, .5, 1), n=12)
        blob((s * .072, .036, .098), .026, s=(1.0, 1.6, .95), n=12)
        blob((s * .046, .082, .026), .030, s=(.95, 1.7, .9), n=12)
        blob((s * .046, .134, .028), .020, "fur2", s=(1, .25, 1), n=10)
        turnpart(M, [(0, .003), (.0045, .001), (.005, -.002)], q(s * .021, .062, .200), unit(q.F), "black_", 8)
    run(M, [q(.050 * math.cos(a), .050 * math.sin(a) + .004, .138) for a in np.linspace(0, 2 * math.pi, 17)], .0070, "red_c", 7, ends=(False, False))


def build_hospital_corridor():
    NATURE["wood_y"] = lambda G: _wood({**G, "woodc": ((.400, .270, .150), (.480, .340, .200), (.280, .175, .090))}, 1)
    NATURE["puddle"] = lambda G: lambda N: dict(color=N.mix(N.noise(5, 3), (.060, .068, .058), (.095, .100, .085)), rough=.05, metal=0.0, height=N.mul(N.noise(6, 2), .0003), round=0)
    NATURE["vinyl"] = lambda G: _plaster({**G, "plaster": ((.330, .345, .330), (.280, .295, .282)), "accent": ((.105, .165, .150), (.085, .138, .125)), "mark": (.055, .150, .280), "algae": None})
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("lamp", RT, (.92, 1.6, H), (.92, 1.6, H - .3)), ("sign", RT, (-1.02, 1.36, H), (-1.02, 1.36, H - .3)), ("bed", RT, (BX, BF, 0), (BX, BF, .5)), ("drip", RT, (.76, .42, 0), (.76, .42, .5))]
    paints = {"red_": ((.44, .035, .026), (.34, .026, .020)), "yellow_": ((.62, .40, .035), (.50, .31, .028)), "white_": ((.58, .585, .565), (.48, .485, .465)), "black_": ((.030, .030, .032), (.020, .020, .022)), "blue_p": ((.045, .150, .330), (.034, .115, .260)), "cream": ((.520, .500, .430), (.430, .410, .345)),
              "copper": ((.52, .24, .12), (.40, .17, .08)), "sign_": ((.050, .160, .330), (.042, .135, .280)), "clearish": ((.480, .520, .520), (.420, .460, .460)), "tube_": ((.50, .54, .53), (.44, .48, .47)), "vinyl2": ((.120, .180, .165), (.092, .142, .130)), "folder": ((.520, .370, .180), (.440, .305, .145))}
    return build_place("Hospital Corridor", 2.05, {"ward_shell": lambda M, S: (shell_(M, S), ceiling(M, S)), "ward_bed": bed, "ward_things": lambda M, S: (hanging(M, S), drip(M, S), papers(M, S))}, bones, res=1150, use=("wood", "wood_y", "paper", "vinyl", "puddle", "screen"), paints=paints, lamps_={"tube": (.80, .92, 1.0)},
                       screen=((.20, .85, .55), (1.0, .20, .08)), woodc=((.300, .180, .095), (.380, .240, .130), (.180, .100, .050)),
                       walls=dict(wall_a=((.500, .580, .505), (.440, .520, .448), (.055, .150, .280)), board=((.560, .555, .525), (.500, .495, .465), (.2, .18, .14)), cork=((.330, .210, .115), (.270, .165, .088), (.1, .08, .05))),
                       cloths=dict(matt=((.120, .200, .215), (.165, .255, .270)), linen=((.480, .500, .500), (.570, .590, .590)), fur=((.240, .140, .065), (.330, .200, .100)), fur2=((.430, .310, .190), (.520, .390, .250)), red_c=((.400, .050, .045), (.500, .085, .070))),
                       accent=((.215, .330, .275), (.180, .285, .235)), mark=(.055, .150, .280), wear=.006, dusty=.25, dustcol=(.42, .40, .36))


if __name__ == "__main__":
    finish(build_hospital_corridor(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
