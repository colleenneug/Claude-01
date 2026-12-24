# ============================================================================
#  HOUSE WALL  (id: house_wall)   inside wall of a family home, 4 m wide, 2.7 m tall
#  A window with curtains, photos, a full bookshelf, a radiator, a light switch
#  and a door post where somebody measured the children. Bone: root
# ============================================================================
ID = "house_wall"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
H, TH = 2.70, .22
WX, WZ, WW, WH = -.62, .98, 1.40, 1.22                                        # window: middle, bottom, width, height


def shell_(M, S):
    def paint_(d):
        papered(d, 0)
        g = d.rng.uniform
        z = lambda v: (v - H / 2) * K
        for x, y, w, h in ((.62, 1.62, .34, .44), (-1.72, 1.55, .30, .24)):    # paler patches where pictures used to hang
            q = d.box(x * K, z(y), w * K, h * K)
            d.m["tone"] = (d.m["tone"] - .30 * d.cov(q, .004)).astype(np.float32)
        for i, (n, y) in enumerate((("MIA 4", 1.02), ("MIA 5", 1.09), ("SAM 3", .96), ("MIA 6", 1.16), ("SAM 5", 1.10), ("MIA 8", 1.29), ("SAM 7", 1.23))):         # pencil marks
            x = (.48 if n[0] == "M" else .62)
            d.paint("decal", d.box(x * K, z(y), .055 * K, .0022 * K), .8)
            d.text(n, x * K, z(y + .013), .0105 * K, 0, "decal", .16)
        d.paint("decal", d.path([(-1.86 * K, z(2.66)), (-1.80 * K, z(2.44)), (-1.88 * K, z(2.30)), (-1.80 * K, z(2.12))]) - .0014 * K, .8)          # settling crack
        d.sink(d.path([(-1.86 * K, z(2.66)), (-1.80 * K, z(2.44)), (-1.88 * K, z(2.30)), (-1.80 * K, z(2.12))]) - .002 * K, .0008, .001)
        for _ in range(4):
            q = blotch(d, g(.2, 1.9) * K, z(g(.15, .5)), g(.012, .03) * K)
            d.sink(q, .0018, .001)
            d.paint("thread", q, .9)
    def outside(d):                                                           # brick, seen from the garden (x runs the other way)
        brickwork(d)
        g = d.rng.uniform
        k = lambda v: (v - H / 2) * K
        for z, h in ((WZ + WH + .055, .115), (WZ - .040, .075)):              # stone lintel and sill
            q = d.box(-WX * K, k(z), (WW + .30) * K, h * K)
            d.h = np.where(q < 0, 0, d.h).astype(np.float32)
            d.paint("thread", q, 1.0)
            d.raise_(q, .0060, .0015)
        weep(d, "stain", [((-WX + s * (WW / 2 + .12) + g(-.03, .03)), WZ - .08 - H / 2) for s in (-1, 1)] + [(g(-1.9, 1.9), H / 2) for _ in range(9)], (.3, 1.3), (.03, .10), .6)
        d.paint("thread", d.path([(-1.10 * K, k(.02)), (-1.02 * K, k(.52)), (-1.16 * K, k(.98)), (-1.08 * K, k(1.52))]) - .0020 * K, .9)
        d.scuffs(8, (.05 * K, .2 * K))
    hole = lambda x, z: abs(x - WX) < WW / 2 and WZ < z < WZ + WH
    wallcut(M, -2, 2, 0, H, 0, TH, "wall_a", paint_, [WX - WW / 2, WX + WW / 2, 1.0], [WZ, WZ + WH, .5], lambda x, z: not hole(x, z), "brick", seed=4, rear=outside)
    # skirting, scuffed by years of shoes and toys
    def skirt(d):
        d.groove(np.abs(d.y - .030 * K), .004 * K, .0022, .3)
        d.raise_(d.y - .034 * K, .0010, .003)
        d.scuffs(26, (.04 * K, .22 * K))
        d.scrapes(22, (.03 * K, .16 * K), (.0008 * K, .003 * K))
        d.dents(12, (.006 * K, .02 * K), .002 * K)
    for x0, x1 in ((-2, -.05), (-.05, 2)):
        pan(M, S, (x0 + x1) / 2, 0, .062, x1 - x0 - .003, .124, "white_", skirt, .020, bev=.006, step=.5)
    prism(M, [(0, 0), (.085, 0), (.080, -.018), (.045, -.040), (.018, -.078), (0, -.085)][::-1], MUZZLE, Z_, 4.0, (2.0, 0, H), "white_", .004, 1)          # cornice
    # window: double sash, sill, one catch, evening light behind it
    window(M, S, WX, WZ, WW, WH, -.10, 2, 2, "white_", .06, 0, 5)
    prism(M, [(-.10, 0), (.095, 0), (.105, .012), (.105, .026), (.092, .034), (-.10, .034)], MUZZLE, Z_, WW + .16, (WX + WW / 2 + .08, 0, WZ - .034), "white_", .005, 2)
    for s in (-1, 1):
        cube(M, WX + s * (WW / 2 + .035), .008, WZ + WH / 2 + .02, .07, .020, WH + .10, "white_", .005)
    cube(M, WX, .008, WZ + WH + .035, WW + .14, .020, .07, "white_", .005)
    turnpart(M, [(.014, 0), (.014, .012), (.009, .016), (.009, .030)], (WX, -.066, WZ + WH / 2 + .05), MUZZLE, "steel", 12)
    cube(M, WX + .03, -.030, WZ + WH / 2 + .05, .085, .012, .018, "steel", .005, 2)
    # curtain pole and rings
    zp = WZ + WH + .20
    run(M, [(WX - 1.02, .185, zp), (WX + 1.02, .185, zp)], .013, "wood", 12)
    for s in (-1, 1):
        turnpart(M, [(.013, -.01), (.024, .004), (.030, .025), (.022, .046), (0, .054)], (WX + s * 1.02, .185, zp), X_ * s, "wood", 16)
        run(M, [(WX + s * .94, 0, zp - .03), (WX + s * .94, .14, zp - .03), (WX + s * .94, .185, zp - .014)], .007, "steel", 7, .02)
        turnpart(M, [(.022, 0), (.022, .004), (.012, .008)], (WX + s * .94, 0, zp - .03), MUZZLE, "steel", 14)


def curtains(M, S):
    """Each curtain is a pleated sheet: gathered at the pole, looser below, one caught on the radiator."""
    zp = WZ + WH + .20
    for s, w, z0 in ((-1, .46, .16), (1, .40, .165)):
        n, m = 70, 30
        cx = WX + s * (.94 - w / 2 - .02)
        pts, flat = [], []
        for j in range(m + 1):
            v = j / m
            z = zp - .022 - (zp - .022 - z0) * v
            for i in range(n + 1):
                u = i / n
                ph = u * 7 * 2 * math.pi
                amp = .023 * (.75 + .45 * v)
                x = cx + (u - .5) * w * (1 + .10 * v + (.05 * math.sin(v * 3 + s))) + .012 * math.sin(ph * 2 + v * 2) * v
                f = .185 + amp * math.sin(ph + .5 * math.sin(v * 4 + u * 3)) + .016 * math.sin(v * 7 + u * 5) * v + .012
                pts.append((x, max(.02, f), z + .004 * math.sin(ph * 1.7) * v))
                flat.append((u * w * 2.1, -v * 2.0))
        F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
        cloth_part(M, pts, F, flat, "curtain", .004)
        for i in range(8):
            x = cx + (i / 7 - .5) * w * .98
            run(M, [(x + .001 * math.cos(a), .185 + .020 * math.sin(a), zp - .004 + .020 * math.cos(a)) for a in np.linspace(0, 6.2832, 15)], .0028, "steel", 5, ends=(False, False))


def furniture(M, S):
    # bookshelf, 0.9 m wide
    X0, X1, D, T = 1.02, 1.94, .27, .022
    for x in (X0 + T / 2, X1 - T / 2):
        cube(M, x, D / 2 + .004, 1.02, T, D, 2.04, "wood_z", .003)
    cube(M, (X0 + X1) / 2, .010, 1.02, X1 - X0 - .02, .008, 2.0, "wood_z", .001)
    shelf = [.07, .44, .79, 1.13, 1.46, 1.77, 2.03]
    for z in shelf:
        cube(M, (X0 + X1) / 2, D / 2 + .004, z, X1 - X0 - 2 * T, D - .004, T, "wood", .002)
    cube(M, (X0 + X1) / 2, D - .02, .035, X1 - X0 - 2 * T, .014, .05, "wood", .002)
    g = np.random.default_rng(14)
    mats = ("cover1", "cover2", "cover3", "cover4", "cover5", "red_", "blue")
    for k, z in enumerate(shelf[:-1]):
        room = shelf[k + 1] - z - T - .02
        x = X0 + T + .012
        end = X1 - T - (.02, .30, .02, .34, .22, .30)[k]
        z += T / 2
        while x < end:
            t, h = g.uniform(.014, .042), min(room, g.uniform(.17, .27))
            lean = 0 if g.uniform() < .90 or x > end - .1 else -11
            upright_book(M, x + t / 2 + (.02 if lean else 0), .17, z, t, g.uniform(.13, .17), h, mats[int(g.integers(0, 5))], lean)
            x += t + .0015 + (.05 if lean else 0)
    zt = [z + T / 2 for z in shelf]
    q = lambda k, dx, f=.15: (X1 - T - dx, f, zt[k])
    book(M, q(1, .16), .16, .22, .035, 78, "cover3")                            # lying flat
    book(M, (X1 - T - .16, .15, zt[1] + .036), .15, .21, .028, 95, "cover2")
    # toy dinosaur, small globe, plant, framed photo, clock on the shelves
    dino(M, q(3, .17, .16), .20)
    c = q(4, .11, .15)
    turnpart(M, [(0, 0), (.045, .001), (.046, .008), (.012, .016), (.008, .035), (0, .036)], c, Z_, "wood", 20)
    turnpart(M, [(0, .034), (.030, .044), (.050, .070), (.055, .092), (.050, .114), (.030, .140), (0, .150)], c, Z_, "globe_", 24, caps=(False, False))
    run(M, [(c[0] + .062 * math.sin(a), c[1], c[2] + .092 - .062 * math.cos(a)) for a in np.linspace(0, math.pi, 12)], .003, "steel", 6)
    c = q(5, .15, .15)
    turnpart(M, [(0, 0), (.045, 0), (.060, .085), (.064, .090), (.058, .092), (.054, .080), (0, .076)], c, Z_, "pot_", 22, caps=(False, False))
    P, N = [], []
    for i in range(16):                                                       # trailing plant
        a, L = g.uniform(0, 6.283), g.uniform(.08, .30)
        d = np.array((math.cos(a), abs(math.sin(a)) * .9 + .05, 0))
        path = [tuple(np.array(c) + np.array((0, 0, .08)) + d * L * .55 * t + np.array((0, 0, .10 * t - .55 * L * t * t * 2.2 * (d[1] > .3)))) for t in np.linspace(0, 1, 7)]
        path = [(p[0], p[1], max(p[2], c[2] + .01) if p[1] < D and p[1] > 0 else p[2]) for p in path]
        run(M, path, .0018, "leaf", 4)
        for p in path[1:]:
            for _ in range(2):
                P.append((p[0] + g.normal(0, .008), max(.02, p[1] + g.normal(0, .008)), p[2] + g.normal(0, .006)))
                N.append((g.normal(0, .5), -.5, 1))
    leaves(M, P, N, (.022, .045), 6, droop=.5)
    frame_(M, S, (X0 + .20, .13, zt[6]), .16, .21, 5, lean=-9, stand=True)
    bx = (X1 - .24, .13, zt[6])
    cube(M, bx[0], bx[1], bx[2] + .10, .32, .22, .19, "cover2", .006, 2, 4)                      # storage box with a label
    pan(M, S, bx[0] - .008, bx[1] + .113, bx[2] + .10, .12, .05, "paper", lambda d: d.text("XMAS", 0, 0, .022 * K, 0, "decal"), .002, bev=.0006, yaw=-4)


def rad_panel(M, S, x0, x1, z0, z1):
    n = int((x1 - x0) / .050)
    for i in range(n):
        cube(M, x0 + (x1 - x0) * (i + .5) / n, .062, (z0 + z1) / 2, .036, .030, z1 - z0 - .03, "white_", .010, 2)
    for z in (z0 + .03, z1 - .03):
        cube(M, (x0 + x1) / 2, .062, z, x1 - x0, .034, .048, "white_", .010, 2)
    cube(M, (x0 + x1) / 2, .040, (z0 + z1) / 2, x1 - x0 - .02, .012, z1 - z0 - .06, "white_", .003)
    turnpart(M, [(.012, 0), (.012, .02), (.021, .024), (.023, .040), (.023, .068), (.019, .076), (0, .078)], (x1 + .03, .062, z0 + .035), Z_, "white_", 16)
    run(M, [(x1 - .01, .062, z0 + .035), (x1 + .03, .062, z0 + .035), (x1 + .03, .062, -.0)], .0075, "copper", 8, .02)
    run(M, [(x0 + .01, .062, z0 + .035), (x0 - .03, .062, z0 + .035), (x0 - .03, .062, -.0)], .0075, "copper", 8, .02)


def dino(M, p, yaw):
    q = place(p, 28)
    st = [(0, -.095, .030, .004), (.18, -.060, .036, .010), (.38, -.022, .046, .022), (.55, .010, .054, .025), (.70, .034, .068, .016), (.82, .050, .088, .012), (.92, .066, .098, .013), (1.0, .084, .096, .007)]
    L = Limb([(t, g3(*q(x, 0, z)), r * .8 * K, r * K, r * K, 2.0) for t, x, z, r in st], front=(0, 0, 1))
    solid(M, L, 0, 1, 18, "toy_", RT, 14)
    for a, b in ((-.018, 1), (-.018, -1), (.022, 1), (.022, -1)):
        run(M, [tuple(q(a, b * .012, .045)), tuple(q(a + .003, b * .018, .022)), tuple(q(a, b * .018, .004)), tuple(q(a + .012, b * .018, .003))], lambda k: .0105 - .003 * k, "toy_", 8)
    for t in np.linspace(.12, .86, 10):
        c = L.P(t, 0)
        box(M, (c, X_, MUZZLE, Z_), (.010 * K, .003 * K, .016 * K), "cover2", RT, .001 * K, 1)


def frame_(M, S, p, w, h, kind, lean=0, stand=False, spin=0, mat="wood_z"):
    """Photo in a frame. p: middle (hanging) or foot (standing)."""
    x, f, z = p if not stand else (p[0], p[1], p[2] + h / 2)

    def photo(d):
        g = d.rng.uniform
        b = .16 * min(d.w, d.t)
        q = b - d.rim
        d.paint("accent", q, 1.0)                                             # the picture, inside a white mount
        sky = np.maximum(q, d.y - d.t * (-.16 + .12 * g(0, 1)))
        d.paint("trim", sky, .55, .002)
        k = min(d.w, d.t)
        people = {1: [(-.14, 1.0), (.12, .92)], 2: [(-.2, 1.0), (.02, .95), (.17, .55), (.27, .45)], 3: [(0, .9)], 4: [(-.12, .55), (.12, .5)], 5: [(0, 1.15)], 6: [(-.22, .9), (-.05, .96), (.13, .9), (.26, .6)]}[kind]
        for i, (a, s) in enumerate(people):                                   # soft figures: head, hair, shoulders
            cx, base = a * d.w, -.5 * d.t + b
            hy = base + .46 * k * s
            body_ = np.maximum(np.hypot((d.x - cx) / (.135 * k * s), (d.y - base) / (.36 * k * s)) - 1, 0) * .1 * k
            d.paint("rubber" if i % 2 else "decal", np.maximum(q, body_ - .002 * K), .8, .0015)
            d.clear("trim", np.maximum(q, np.hypot(d.x - cx, (d.y - hy) * .85) - .070 * k * s))
            d.paint("thread", np.maximum(q, np.hypot(d.x - cx, (d.y - hy) * .85) - .066 * k * s), .9)
            d.paint("rubber", np.maximum(np.maximum(q, np.hypot(d.x - cx, d.y - hy - .02 * k * s) - .074 * k * s), -(d.y - hy - .026 * k * s)), .9)
    pan(M, S, x, f + .006, z, w - .02, h - .02, "photo", photo, .004, bev=.0008, step=.3, tilt=lean, spin=spin)
    q = place((x, f + .006, z), 0, lean, spin)
    b = .018
    for s in (-1, 1):
        for a, c, u, v in ((s * (w / 2 - b / 2), 0, b, h), (0, s * (h / 2 - b / 2), w - 2 * b, b)):
            box(M, (g3(*q(a, .004, c)), q.X, q.F, q.Z), (u * K, .020 * K, v * K), mat, RT, .003 * K, 1)
    pane(S, [q(-w / 2 + b, .009, -h / 2 + b), q(w / 2 - b, .009, -h / 2 + b), q(w / 2 - b, .009, h / 2 - b), q(-w / 2 + b, .009, h / 2 - b)])
    if stand:
        box(M, (g3(*q(0, -.045, -.03)), q.X, q.F, q.Z), (.04 * K, .004 * K, h * .7 * K), mat, RT, .001 * K, 1)


def little_things(M, S):
    for (x, z, w, h, k, sp, m) in ((.42, 1.86, .30, .24, 2, 0, "wood_z"), (.76, 1.93, .22, .28, 3, 1.5, "black_"), (.40, 1.55, .20, .26, 4, 0, "black_"), (.70, 1.56, .26, .20, 6, -2.5, "wood_z"), (.58, 2.22, .24, .18, 1, 0, "white_")):
        frame_(M, S, (x, .004, z), w, h, k, spin=sp, mat=m)
    # light switch and socket
    pan(M, S, .92, 0, 1.18, .088, .088, "white_", lambda d: (d.sink(d.box(0, 0, .030 * K, .050 * K, 0, .002 * K), .0010, .0006), d.scuffs(3, (.01 * K, .03 * K)), d.stain(.01 * K, .01 * K, .03 * K, .35)), .009, bev=.003, step=.2)
    cube(M, .92, .010, 1.18, .026, .012, .044, "white_", .003, 2, pitch=9)
    for x in (.50, .60):
        pan(M, S, x, 0, .30, .088, .088, "white_", lambda d: (d.groove(np.abs(d.disc(0, 0, .024 * K)), .002 * K, .0010), d.sink(d.disc(0, 0, .022 * K), .0024, .001), [d.sink(d.disc(s * .0095 * K, 0, .0028 * K), .004, .0005) for s in (-1, 1)], [d.paint("cut", d.disc(s * .0095 * K, 0, .0028 * K)) for s in (-1, 1)]), .009, bev=.003, step=.2)
    cube(M, .60, .028, .30, .036, .038, .036, "white_", .008, 2)
    run(M, [(.60, .045, .29), (.60, .075, .25), (.62, .05, .12), (.72, .04, .02), (.95, .05, .012), (1.00, .20, .01)], .0032, "white_", 6, .05)
    # calendar, child's drawing, hooks with a small coat
    pan(M, S, -1.77, .002, 1.62, .21, .30, "paper", lambda d: (d.paint("accent", -(d.y - .035 * K)), d.text("MARCH", 0, .012 * K, .020 * K, 0, "decal"), [d.paint("decal", np.abs(d.box((i - 3) * .027 * K, (-.018 - .025 * j) * K, .022 * K, .020 * K)) - .0004 * K, .7) for i in range(7) for j in range(5)], d.paint("rubber", np.abs(d.disc(.027 * K, -.068 * K, .013 * K)) - .0012 * K)), .002, bev=.0005, step=.2)
    pan(M, S, -1.77, .002, 1.20, .24, .17, "paper", drawing, .001, bev=.0004, step=.2, spin=4)
    cube(M, -1.76, .010, 2.02, .46, .018, .07, "wood", .004)
    for i in range(3):
        x = -1.91 + .15 * i
        run(M, [(x, .015, 2.015), (x, .055, 2.005), (x, .065, 2.035)], .005, "steel", 7, .012)
    raincoat(M, (-1.76, .058, 1.995))


def raincoat(M, p):
    """Child's yellow raincoat hanging from its loop: soft shoulders, folds that open toward the hem, sleeves straight down."""
    x, f, z = p
    st = [(0, .030, .022), (.03, .055, .034), (.07, .110, .045), (.12, .155, .052), (.20, .160, .055), (.32, .168, .058), (.45, .182, .062), (.56, .196, .066)]
    R = []
    for t in np.linspace(0, .56, 17):
        w, d = (np.interp(t, [a[0] for a in st], [a[k] for a in st]) for k in (1, 2))
        ring = []
        for a in np.linspace(0, 2 * math.pi, 41)[:-1]:
            k = (t / .56) ** 1.3
            fold = 1 + k * (.16 * math.sin(a * 5 + 1.2) + .08 * math.sin(a * 9 + t * 6))
            ring.append(g3(x + w * math.sin(a) * (1 + .03 * math.sin(t * 20)), f + max(-.050, d * math.cos(a) * fold), z - t - .010 * math.sin(a * 3 + 1) * k))
        R.append(ring)
    grid_tube(M, R, "coat", RT, (True, False))
    for s in (-1, 1):
        P = [(x + s * .115, f + .004, z - .085), (x + s * .172, f + .012, z - .13), (x + s * .196, f + .020, z - .25), (x + s * .200, f + .026, z - .37), (x + s * .206, f + .030, z - .455)]
        Q = [g3(*q) for q in fillet(P, .05)]
        n = len(Q) - 1
        grid_tube(M, rings_along(Q, lambda i: [((.034 + .014 * i / n) * K * math.cos(a) * (1 + .10 * math.sin(a * 3 + i)), (.026 + .010 * i / n) * K * math.sin(a) * (1 + .10 * math.sin(a * 2 + i * 1.7))) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]), "coat", RT, (True, True))
    H_ = [(0, .062, .030), (.05, .095, .052), (.10, .092, .060), (.15, .055, .046), (.175, .015, .016)]                  # hood fallen forward
    grid_tube(M, [[g3(x + w * math.sin(a), f + .030 + d * math.cos(a) * .8, z - .035 - t) for a in np.linspace(0, 2 * math.pi, 21)[:-1]] for t, w, d in H_], "coat", RT)
    for i in range(4):
        turnpart(M, [(.0085, 0), (.0085, .003), (.006, .0045), (0, .0035)], (x + .012, f + .066 + .006 * i, z - .24 - .085 * i), MUZZLE, "case", 12)
    run(M, [(x - .012, f + .02, z - .01), (x - .010, f + .006, z + .035), (x + .010, f + .006, z + .035), (x + .012, f + .02, z - .01)], .003, "coat", 6, .01)
    for s in (-1, 1):
        cube(M, x + s * .095, f + .066, z - .40, .085, .012, .070, "coat", .005, 2, s * -14)


def drawing(d):
    """Our house, us, and a very large sun."""
    P = lambda *q: [(a * K, b * K) for a, b in q]
    ln = lambda pts, n="decal", w=.0013: d.paint(n, d.path(P(*pts)) - w * K, .9)
    ln([(-.09, -.055), (-.09, .0), (-.05, .035), (-.01, .0), (-.01, -.055), (-.09, -.055)])
    ln([(-.09, .0), (-.01, .0)])
    ln([(-.055, -.055), (-.055, -.025), (-.040, -.025), (-.040, -.055)])
    for i, (x, h) in enumerate(((.02, .050), (.045, .045), (.066, .028), (.083, .022))):
        ln([(x, -.055 + h * .35), (x, -.055 + h * .75)], "rubber")
        ln([(x - h * .16, -.055), (x, -.055 + h * .35), (x + h * .16, -.055)], "rubber")
        ln([(x - h * .2, -.055 + h * .6), (x + h * .2, -.055 + h * .6)], "rubber")
        d.paint("rubber", np.abs(d.disc(x * K, (-.055 + h * .88) * K, h * .12 * K)) - .001 * K, .9)
    d.paint("accent", d.disc(.085 * K, .055 * K, .017 * K), .9)
    for a in np.linspace(0, 6.283, 10)[:-1]:
        ln([(.085 + .021 * math.cos(a), .055 + .021 * math.sin(a)), (.085 + .031 * math.cos(a), .055 + .031 * math.sin(a))], "accent", .0016)
    ln([(-.115, -.057), (.115, -.056)], "accent", .002)


def build_house_wall():
    paints = {"red_": ((.34, .05, .035), (.25, .035, .025)), "copper": ((.52, .24, .12), (.40, .17, .08)), "globe_": ((.055, .150, .210), (.035, .105, .150)), "pot_": ((.38, .16, .085), (.29, .115, .06)), "toy_": ((.130, .290, .085), (.090, .210, .060))}
    return build_place("House Wall", 1.40, {"house_shell": shell_, "house_room": lambda M, S: (rad_panel(M, S, WX - .56, WX + .56, .17, .74), curtains(M, S), little_things(M, S)), "house_shelf": furniture}, res=1350, use=("brick", "wood", "wood_z", "paper", "leaf", "photo"), paints=paints, glass=((.72, .76, .76), .08),
                       walls=dict(white_=((.62, .60, .54), (.53, .51, .46), (.12, .11, .10)), black_=((.040, .038, .037), (.026, .025, .024), (.3, .3, .3)), case=((.40, .31, .15), (.32, .24, .11), (.1, .08, .05)), wall_a=((.440, .500, .450), (.390, .450, .405), (.13, .12, .11))),
                       cloths=dict(curtain=((.520, .300, .160), (.620, .390, .230)), coat=((.560, .300, .035), (.680, .400, .060)), cover1=((.045, .085, .070), (.070, .120, .100)), cover2=((.330, .210, .080), (.410, .280, .120)), cover3=((.050, .060, .110), (.080, .095, .160)), cover4=((.260, .055, .045), (.340, .085, .070)), cover5=((.380, .355, .300), (.480, .455, .390))),
                       accent=((.62, .36, .09), (.50, .28, .06)), weaves=dict(curtain=0, coat=0), mark=(.12, .11, .105), wear=.006, dusty=.10, dustcol=(.45, .42, .37), aged=(.62, .58, .48))


if __name__ == "__main__":
    finish(build_house_wall(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
