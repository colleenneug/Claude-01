# needs: home
# needs: household
# ============================================================================
#  WORKBENCH  (id: workbench)   big garage bench, 4 m by 1.6 m
#  A thick plank top with a vice, a power drill, a jar of screws and tools left
#  where they were put down round a half-made toy boat. Six drawers, one open,
#  and a shelf underneath full of paint, timber and boxes.   Bone: root
# ============================================================================
ID = "workbench"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, T_, TH = 4.0, 1.6, .840, .075                                           # top surface, thickness
SHELF = .235


def board_art(i):
    """One plank of the top: saw cuts, drill holes, paint, a ring from a tin."""
    def art(d):
        g = np.random.default_rng(100 + i)
        d.m["tone"] = np.full_like(d.x, .32 + .36 * g.uniform())
        for k in range(5):                                                    # saw cuts across the edge or into the face
            x, y, a = g.uniform(-.46, .46) * d.w, g.uniform(-.35, .35) * d.t, rad(g.uniform(70, 110))
            L = g.uniform(.02, .10) * K
            d.groove(np.abs(d.path([(x, y), (x + L * math.cos(a), y + L * math.sin(a))])), .0016, .0022)
        for k in range(9):
            q = d.disc(g.uniform(-.47, .47) * d.w, g.uniform(-.38, .38) * d.t, g.uniform(.0022, .0042) * K)
            d.sink(q, .006, .0006), d.paint("cut", q, .85, .0005)
        for k in range(3):
            d.stain(g.uniform(-.45, .45) * d.w, g.uniform(-.3, .3) * d.t, g.uniform(.05, .14) * K, g.uniform(.4, .8))
        for k in range(7):                                                    # knocks
            d.sink(d.disc(g.uniform(-.47, .47) * d.w, g.uniform(-.4, .4) * d.t, g.uniform(.004, .009) * K), .0012, .004)
        if i in (1, 3, 4):                                                    # paint ring and drips
            c = (g.uniform(-.40, .40) * d.w, g.uniform(-.1, .1) * d.t)
            r = np.abs(np.hypot(d.x - c[0], d.y - c[1]) - .060 * K) - (.0028 + .0022 * np.sin(np.arctan2(d.y - c[1], d.x - c[0]) * 2 + i)) * K
            d.paint("decal" if i != 3 else "accent", r, .8, .0010)
            for k in range(6):
                d.paint("decal" if i != 3 else "accent", d.disc(c[0] + g.normal(0, .10) * K, c[1] + g.normal(0, .045) * K, g.uniform(.002, .007) * K), .8, .0008)
        d.scrapes(5, (.03 * K, .14 * K), (.0006 * K, .0016 * K))
    return art


def top(M, S):
    n = 6
    for i in range(n):
        l = D / n
        f = -D / 2 + l * (i + .5)
        joint = (None, .62, -.85, None, .35, None)[i]                         # some boards are in two lengths
        runs = [(-W / 2, W / 2)] if joint is None else [(-W / 2, joint - .0015), (joint + .0015, W / 2)]
        for k, (a, b) in enumerate(runs):
            pan(M, S, (a + b) / 2, f, T_ - TH, b - a, l - .004, "wood", board_art(i * 2 + k), TH, "up", bev=.006, step=.30, lip=.006, seed=30 + i * 3 + k, rear=True)
            for x in (a + .06, b - .06):
                for s in (-1, 1):
                    drum(M, (x, f + s * l * .28, T_ - .0008), Z_, .0085, .0016, "black_", 14, .0004)


def frame(M, S):
    legs = (-W / 2 + .11, -.62, .62, W / 2 - .11)
    z1 = T_ - TH
    for x in legs:
        for f in (-D / 2 + .10, D / 2 - .10):
            cube(M, x, f, z1 / 2, .115, .115, z1, "wood_z", .008, 3)
            cube(M, x, f, .006, .125, .125, .012, "steel", .002)
        for z, h in ((z1 - .070, .140), (SHELF - .062, .095)):
            cube(M, x, 0, z, .050, D - .30, h, "wood_y", .005, 2)
            for s in (-1, 1):
                bolts_on(M, [(x + k * .030, s * (D / 2 - .0425), z) for k in (-1, 1)], MUZZLE * s, .010, .007)
    for s in (-1, 1):
        cube(M, 0, s * (D / 2 - .080), z1 - .062, W - .14, .045, .124, "wood", .006, 2)
        cube(M, 0, s * (D / 2 - .080), SHELF - .062, W - .14, .045, .095, "wood", .006, 2)
    n = 7
    for i in range(n):
        cube(M, 0, -D / 2 + .13 + (D - .26) * (i + .5) / n, SHELF - .010, W - .20, (D - .26) / n - .006, .022, "wood", .004, 2)
    # braces at the back
    for s in (-1, 1):
        beam(M, (s * .70, -D / 2 + .055, .30), (s * 1.78, -D / 2 + .055, z1 - .10), .085, .030, "wood", "box", bev=.004)


def cup_pull(M, q, w=.105):
    """Shell drawer pull."""
    R = []
    for a in np.linspace(0, math.pi, 13):
        c, s = math.cos(a) * w / 2, math.sin(a)
        R.append([g3(*q(c, .001 + .026 * math.sin(t) * (.25 + .75 * s), -.030 + (.042 * s) * math.cos(t) + .008)) for t in np.linspace(0, math.pi / 2, 7)])
    M_, F, uv = [p for r in R for p in r], [], []
    n = 7
    for i in range(12):
        for j in range(6):
            F.append([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j])
            uv.append([(M_[v][0], M_[v][2]) for v in F[-1]])
    P = np.array(M_)
    f0 = F[len(F) // 2]
    if np.cross(P[f0[1]] - P[f0[0]], P[f0[2]] - P[f0[0]]) @ q.F < 0:
        F, uv = [f[::-1] for f in F], [u[::-1] for u in uv]
    M.add(M_, F, uv, "steel", RT)
    back = [p - q.F * .0022 * K for p in M_]
    M.add(back, [f[::-1] for f in F], [u[::-1] for u in uv], "steel", RT)
    for s in (-1, 1):
        bolts_on(M, [q(s * w * .36, .002, .014)], q.F, .0045, .002)


def drawers(M, S, x0, x1, n, pulled=()):
    """Chest of drawers hung between two legs. pulled: {number from the top: how far}."""
    f1, f0 = D / 2 - .035, -.06
    z1, z0 = T_ - TH - .004, SHELF + .004
    x = (x0 + x1) / 2
    for s in (-1, 1):
        cube(M, x + s * ((x1 - x0) / 2 - .011), (f0 + f1) / 2 - .012, (z0 + z1) / 2, .022, f1 - f0 - .024, z1 - z0, "pale_x", .002)
    cube(M, x, f0 + .008, (z0 + z1) / 2, x1 - x0 - .05, .016, z1 - z0, "pale_x", .002)
    cube(M, x, (f0 + f1) / 2 - .012, z0 + .010, x1 - x0 - .046, f1 - f0 - .03, .020, "pale_x", .002)
    h = (z1 - z0 - .026) / n
    w = x1 - x0 - .050
    for i in range(n):
        z = z1 - .004 - h * (i + .5)
        o = dict(pulled).get(i, 0)
        q = place((x, f1 + o, z), 0)
        if i:
            cube(M, x, f1 - .030, z + h / 2, w + .004, .036, .012, "pale_x", .002)
        bx(M, q, 0, -.012, 0, w, .024, h - .018, "door_", .004, 2)
        cup_pull(M, sub(q, 0, .0002, .004))
        L = f1 - f0 - .07 if o else .08
        for s in (-1, 1):
            bx(M, q, s * (w / 2 - .018), -.024 - L / 2, -.006, .014, L, h - .050, "pale_x", .002)
        if o:
            bx(M, q, 0, -.024 - L, -.006, w - .036, .014, h - .050, "pale_x", .002)
            bx(M, q, 0, -.024 - L / 2, -h / 2 + .024, w - .044, L, .010, "pale_x", .002)
            bx(M, q, .03, -.024 - L / 2, -.014, .010, L - .02, h - .070, "pale_x", .002)
            r = sub(q, 0, 0, -h / 2 + .030)
            for k, (a, b, y) in enumerate(((-.27, -.13, 90), (-.21, -.15, 84), (-.15, -.14, 95))):
                spanner(M, sub(r, a, b, .0, y), .22 - .03 * k)
            driver(M, sub(r, -.08, -.14, 0, 92), .20, mat="pl_red"), driver(M, sub(r, -.035, -.13, 0, 86), .17, mat="pl_yellow")
            pliers(M, sub(r, .16, -.12, 0, 80), .19, "pl_blue"), tape(M, sub(r, .26, -.10, 0, 20), .034, "pl_red")


def toy_boat(M, S, q):
    """Half made: hull shaped, cabin glued on, no mast yet."""
    st = np.linspace(0, 1, 13)
    rings = []
    for t in st:
        w = .064 * (1 - max(0, (t - .45) / .55) ** 2.2) * (1 if t > .06 else .92) + .0015
        kz = .012 + .030 * max(0, (t - .6) / .4) ** 2
        z1 = .070 + .018 * abs(t - .4) ** 1.6 * 2.5
        rings.append([g3(*q(-.20 + .42 * t + dx * t, a, b)) for a, b, dx in ((0, kz, 0), (w * .55, kz + .006, 0), (w * .92, kz + .028, .008), (w, z1, .018), (w - .008, z1, .016), (w - .010, z1 - .014, .012), (0, z1 - .014, .010), (-w + .010, z1 - .014, .012), (-w + .008, z1, .016), (-w, z1, .018), (-w * .92, kz + .028, .008), (-w * .55, kz + .006, 0))])
    grid_tube(M, rings, "palew", RT)
    bx(M, q, -.045, 0, .088, .13, .066, .060, "palew", .004, 2)
    bx(M, q, -.045, 0, .121, .15, .080, .009, "pl_red", .003, 2)
    for s in (-1, 1):
        for a in (-.080, -.045, -.010):
            drum(M, q(a, s * .0332, .094), q.F * s, .010, .0012, "pl_black", 16, .0003)
    drum(M, q(.075, 0, .071), q.Z, .0055, .002, "pl_black", 12, .0003)        # hole for the mast
    drum(M, q(-.085, 0, .125), q.Z, .014, .030, "palew", 18, .002)


def plane_tool(M, q, L=.24):
    """Smoothing plane."""
    w = .062
    bx(M, q, 0, 0, .003, w, L, .006, "steel", .0015)
    for s in (-1, 1):
        prism(M, [(-L / 2 + .02, 0), (L / 2 - .02, 0), (L * .20, .016), (0, .048), (-L * .16, .046), (-L / 2 + .03, .014)], q.F, q.Z, .0035, q(s * (w / 2 - .0018) + .0018, 0, .003), "steel", .0008)
    prism(M, [(-.040, .012), (.030, .012), (-.022, .092), (-.034, .090)], q.F, q.Z, w - .012, q((w - .012) / 2, .0, .0), "pl_blue", .002)
    turnpart(M, [(.012, 0), (.009, .010), (.013, .024), (.016, .034), (.012, .044), (0, .047)], q(0, L * .33, .006), q.Z, "wood_z", 18)
    pts = [(-L * .34, .006), (-L * .36, .035), (-L * .33, .065), (-L * .39, .092)]
    grid_tube(M, rings_along([g3(*q(0, a, b)) for a, b in pts], lambda i: [(.011 * math.cos(a) * K, .016 * math.sin(a) * K) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]), "wood_z", RT)


def curl(M, q, r=.012, w=.026, n=1.6, seed=0):
    """Wood shaving."""
    N = 14
    V, F, uv = [], [], []
    for i in range(N + 1):
        a = i / N * n * 2 * math.pi
        k = r * (.55 + .45 * i / N)
        for s in (-1, 1):
            V.append(g3(*q(s * w / 2 + .010 * i / N, k * math.sin(a), r + k * -math.cos(a))))
    for i in range(N):
        F.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2]), uv.append([(V[v][0], V[v][2]) for v in F[-1]])
    M.add(V, F, uv, "palew", RT), M.add([v + np.array((0, 0, .0004)) for v in V], [f[::-1] for f in F], [u[::-1] for u in uv], "palew", RT)


def on_top(M, S):
    z = T_ + .0006
    vice(M, (-1.62, D / 2 - .165, z), 0, "blue")
    # the job: a board clamped at the edge, saw half way through it
    c = place((-.62, .30, z), 4)
    bx(M, c, 0, 0, .018, .92, .19, .034, "pale_x", .003, 2)
    bx(M, c, .02, .19, .015, .66, .13, .028, "pale_x", .003, 2)
    handsaw(M, basis(c(.20, .02, .0365), c.X * (1, -1, 1) * .22 + c.F * (1, -1, 1) * .97, c.F * (1, -1, 1) * .22 - c.X * (1, -1, 1) * .97), .54, grip="wood")
    for a in (-.38,):
        clamp(M, sub(c, a, .16, .036, 90), .42, .062, "pl_red")
    # toy boat with the plans, pencil and glue
    pan(M, S, .30, -.10, z + .0012, .62, .44, "paper", boat_plan, .0010, "up", bev=.0002, step=.05, lip=.002, yaw=-6, seed=4)
    toy_boat(M, S, place((.34, -.06, z + .002), 14))
    pencil(M, sub(place((.62, .10, z + .003), 0), 0, 0, 0, 52), .16)
    bottle(M, (.06, -.34, z), .030, .125, "pl_white", "pl_red", .30)
    plane_tool(M, place((.98, .16, z), -24))
    # drill lying down, its case of bits, jar of screws, some spilled
    d = place((.60, .44, z + .0335), 118, 0, 90)
    cordless_drill(M, d)
    b = place((1.05, .52, z), 10)
    bx(M, b, 0, 0, .011, .20, .11, .022, "pl_black", .004, 2)
    for i in range(9):
        turnpart(M, [(0, 0), (.0012 + .0004 * i, .001), (.0012 + .0004 * i, .042 + .004 * i), (0, .044 + .004 * i)], b(-.080 + .020 * i, -.018, .020), Z_, "chrome", 8)
        if i % 2 == 0:
            turnpart(M, [(0, 0), (.0038, .001), (.0038, .024), (.0022, .026), (.0022, .034), (0, .035)], b(-.080 + .020 * i, .024, .020), Z_, "chrome", 8)
    j = place((1.42, .34, z))
    jar_(M, S, j, .050, .125, "pl_red", None)
    g = np.random.default_rng(8)
    for i in range(54):
        a, r, h = g.uniform(0, 6.28), .036 * math.sqrt(g.uniform()), .003 + .066 * i / 54
        o = sub(j, r * math.cos(a) * .7, r * math.sin(a) * .7, h, g.uniform(0, 360), g.uniform(-28, 28), 0)
        screw(M, sub(o, -.012, 0, 0), .026, "chrome" if i % 4 else "brass")
    for i in range(14):
        screw(M, place((1.32 + g.normal(0, .07), .50 + g.normal(0, .045), z), g.uniform(0, 360)), .030, "chrome" if i % 3 else "brass")
    # hand tools
    hammer(M, place((-1.16, .54, z), 24), .33, grip="pl_black")
    for i, (L, m) in enumerate(((.24, "pl_red"), (.20, "pl_yellow"), (.17, "pl_blue"))):
        driver(M, place((-1.02 + .035 * i, .10 - .05 * i, z), 68 + 9 * i), L, mat=m)
    spanner(M, place((1.60, .62, z), 12), .25), spanner(M, place((1.66, .56, z), 5), .21), spanner(M, place((1.70, .50, z), 9), .175)
    pliers(M, place((1.70, .22, z), -35), .20, "pl_red")
    tape(M, place((-.08, .56, z), 30), .037, "pl_yellow")
    level(M, place((-.10, -.50, z), 3), .62, "pl_yellow")
    # along the back: tins, brushes, tool box, timber
    paint_can(M, S, (-1.76, -.52, z), .062, .130, "white_", "red_", "", 0, seed=3)
    paint_can(M, S, (-1.60, -.60, z), .050, .110, "blue2_", "blue2_", "", 20, seed=4, handle=False)
    tin(M, S, place((-1.45, -.54, z)), .036, .085, "pl_yellow"), tin(M, S, place((-1.36, -.62, z)), .036, .085, "pl_green")
    for i, x in enumerate((-1.45, -1.36)):                                    # nails and bolts in the tins
        for k in range(9):
            a = k * 2.4
            o = place((x + .018 * math.cos(a), (-.54, -.62)[i] + .018 * math.sin(a), z + .055), a * 57, 74)
            screw(M, sub(o, -.020, 0, 0), .040, "steel")
    for i, (f, L, w, h, y) in enumerate(((-.62, 1.10, .07, .045, 1), (-.54, .95, .045, .045, -1.5), (-.585, .80, .06, .022, 2))):
        cube(M, 1.20 - .05 * i, f, z + (h / 2 if i < 2 else .056), L, w, h, "pale_x", .003, 2, yaw=y)
    mug(M, place((1.10, -.18, z), 40), "pl_mint", fill="coffee")
    r = place((1.56, -.24, z), -14)                                           # small radio
    bx(M, r, 0, 0, .052, .20, .060, .100, "pl_red", .012, 3), bx(M, r, 0, .0305, .052, .176, .003, .078, "pl_white", .003)
    for a in range(7):
        bx(M, r, -.040, .0325, .026 + a * .0088, .075, .002, .0036, "pl_black", .0006)
    for a, rr in ((.052, .017), (.052, .010)):
        turnpart(M, [(rr, 0), (rr, .006), (rr * .9, .008), (0, .008)], r(a, .031, (.066, .030)[rr < .012]), r.F, "pl_grey", 20, caps=(False, False))
    pipe(M, r, [(.085, -.012, .100), (-.06, -.016, .112)], .0020, "chrome", 6)
    for i in range(9):
        curl(M, place((-.45 + g.normal(0, .22), .50 + g.normal(0, .07), z), g.uniform(0, 360)), .010 + .006 * g.uniform(), .020 + .010 * g.uniform())
    for i in range(3):
        curl(M, place((1.05 + g.normal(0, .06), .06 + g.normal(0, .06), z), g.uniform(0, 360)), .012, .040)


def boat_plan(d):
    d.m["tone"] = np.full_like(d.x, .8)
    ln = lambda pts, w=.0011: d.paint("decal", np.abs(d.path([(a * d.w, b * d.t) for a, b in pts])) - w * K, .9, .0005)
    ln([(-.40, .10), (-.34, -.06), (.24, -.06), (.36, .14), (-.40, .10)])
    ln([(-.22, .10), (-.22, .26), (.02, .26), (.02, .11)])
    ln([(.12, .12), (.12, .40)]), ln([(.12, .38), (.30, .18), (.12, .18)])
    ln([(-.40, -.16), (.36, -.16)], .0006), ln([(-.40, -.13), (-.40, -.19)], .0006), ln([(.36, -.13), (.36, -.19)], .0006)
    d.text("42 CM", 0, -.21 * d.t, .016 * K, 0, "decal", .16)
    d.text("BOAT FOR MIA", -.18 * d.w, -.36 * d.t, .024 * K, 0, "decal", .16)
    d.paint("accent", np.abs(d.disc(.30 * d.w, -.34 * d.t, .024 * K)) - .0012 * K, .8, .0005)
    d.stain(.3 * d.w, .3 * d.t, .05 * K, .5)


def below(M, S):
    z = SHELF + .0016
    carton(M, S, (-.32, .34, z), .46, .38, .30, 3, ("PIPES", "BITS"), seed=11)
    crate(M, S, (.24, .36, z), .48, .36, .26, -4, "green_", (("NAILS", 0, .0, .040),), handles=True, seed=4)
    storage_box(M, S, place((-.30, -.36, z), 2), .56, .42, .28, "pl_blue", words=("GLUE",), seed=5)
    paint_can(M, S, (.18, -.30, z), .092, .20, "white_", "wall_p", "", 10, seed=6), paint_can(M, S, (.40, -.26, z), .092, .20, "yellow_", "yellow_", "", -20, seed=7)
    for i in range(6):                                                        # offcuts pushed in from the back, on the left and right
        cube(M, (-1.55, -1.38, -1.18, 1.30, 1.50, 1.66)[i], -.42, z + .030, (.14, .10, .09, .12, .09, .10)[i], .64, .055, ("pale_y", "wood_y")[i % 2], .003, 2, yaw=(3, -2, 1, 2, -3, 1)[i])
    cube(M, -1.44, -.42, z + .078, .16, .60, .035, "pale_y", .003, 2, yaw=-5)


def build_workbench():
    paints = daily(door_=((.135, .205, .185), (.105, .165, .148)), vial=((.35, .52, .06), (.28, .42, .05)), wall_p=((.520, .480, .390), (.440, .400, .320)))
    walls = dict(CASES, card=((.360, .235, .125), (.300, .190, .098), (.045, .035, .028)), tape_=((.430, .310, .170), (.380, .265, .140), (.1, .08, .05)))
    return build_place("Workbench", 1.9, {"workbench_top": top, "workbench_frame": lambda M, S: (frame(M, S), drawers(M, S, -1.83, -.68, 3), drawers(M, S, .68, 1.83, 3, {0: .20})), "workbench_things": lambda M, S: (on_top(M, S), below(M, S))},
                       res=1100, use=("wood", "wood_y", "wood_z", "chrome", "paper", "frost", "palew", "pale_x", "pale_y", "coffee", *PLASTIC), paints=paints, walls=walls, glass=((.74, .80, .80), .10, .06),
                       woodc=((.165, .098, .052), (.300, .190, .108), (.080, .042, .021)),
                       accent=((.42, .035, .028), (.34, .028, .022)), mark=(.05, .05, .055), wear=.006, dusty=.14, dustcol=(.46, .38, .27), dirt=(.09, .07, .05))


if __name__ == "__main__":
    finish(build_workbench(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
