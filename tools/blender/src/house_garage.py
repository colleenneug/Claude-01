# needs: home
# ============================================================================
#  HOME GARAGE  (id: house_garage)   6 m wide, 3 m deep, seen from the open side
#  Painted block walls, a roller door stuck half way, a workbench with a
#  pegboard of real tools, shelves of paint and boxes, a bicycle on the wall and
#  an oil stain where the car used to be. Bones: root, door
# ============================================================================
ID = "house_garage"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W2, DEEP, H, T_ = 3.0, 3.0, 2.70, .20                                           # half width, depth, height, wall thickness
DX, DW, DH, OPEN = -1.42, 2.55, 2.22, 1.02                                      # roller door: middle, width, height, how far it is up
BX, BW, BH, BD = 1.42, 2.30, .92, .66                                           # workbench


def blocks(d, z0=H / 2, dado=True):
    """Concrete blocks under two coats of paint, blue-grey up to the elbow."""
    brickwork(d, .44, .215, .010, 0)
    d.h *= .55
    d.m.pop("cut", None)
    if dado:
        d.paint("accent", d.y - (1.18 - z0) * K, 1.0, .002)
        d.paint("rubber", np.abs(d.y - (1.18 - z0) * K) - .012 * K, .5, .002)
    flake(d, .25, .5, "stain", .6, 0)
    fissures(d, 3, .002, (.4, 1.3), "decal")
    d.scuffs(14, (.05 * K, .3 * K))
    weep(d, "stain", [(d.rng.uniform(-.5, .5) * d.w / K, d.t / K / 2) for _ in range(5)], (.3, 1.3), (.02, .08), .5)
    d.stain(d.rng.uniform(-.4, .4) * d.w, -d.t / 2, .5 * K, .7)


def shell_(M, S):
    hole = lambda x, z: abs(x - DX) < DW / 2 and z < DH
    wallcut(M, -W2, W2, 0, H, 0, T_, "wall_a", blocks, [DX - DW / 2, DX + DW / 2, 1.4], [DH, 1.1], lambda x, z: not hole(x, z), "wall_a", seed=4, rear=lambda d: blocks(d, dado=False))
    for s, look in ((-1, "right"), (1, "left")):
        pan(M, S, s * W2, DEEP / 2, H / 2, DEEP, H, "wall_a", blocks, T_ * .5, look, bev=.004, step=.4, off=-T_ * .5)
        cube(M, s * (W2 + T_ * .55), DEEP / 2 - T_ / 2, H / 2, T_ * .9, DEEP + T_, H, "wall_a", .008)
        cube(M, s * (W2 + T_ * .05), -T_ / 2, H / 2, T_ * .2, T_ - .006, H - .006, "wall_a", .002)                 # closes the corner behind
        pan(M, S, s * (W2 + T_ - .004), DEEP / 2 - T_ / 2, H / 2, DEEP + T_ - .01, H - .01, "wall_a", lambda d: blocks(d, dado=False), .014, "right" if s > 0 else "left", bev=.003, step=.6)      # its outside
    # floor: poured slab with a saw cut, tyre marks and the oil
    def slab(d):
        d.m["tone"] = noise2(d, 1.6) * .9
        for q in (np.abs(d.x - .28 * K), np.abs(d.y + .15 * K)):
            d.groove(q, .007 * K, .0030, .9)
        fissures(d, 5, .0022, (.5, 1.8))
        k = noise2(d, .30, 5)
        for x, y, r, v in ((-1.42, -.10, .40, 1.0), (-1.05, .22, .15, .9), (-1.86, .30, .10, .8), (-1.30, -.68, .07, .9), (1.2, .62, .16, .6)):
            q = np.hypot(d.x - x * K, (d.y - y * K) * 1.15) - r * K * (.72 + .60 * k)
            d.paint("scuff", q, v, .03 * K)                                   # soaked in
            d.paint("rubber", q + .10 * r * K + .02 * K, v, .022 * K)
        for s in (-.74, .74):                                                 # where the wheels always stop
            q = np.maximum(np.abs(d.x - (DX + s) * K) - .095 * K, -(d.y - .2 * K) - 1.9 * K)
            tr = np.maximum(q, np.abs(((d.x - (DX + s) * K) / (.045 * K)) % 1 - .5) * .045 * K - .015 * K)
            d.paint("rubber", tr, .42, .012 * K)
        for _ in range(16):
            d.paint(("decal", "accent")[int(d.rng.integers(0, 2))], blotch(d, d.rng.uniform(.4, 2.7) * K, d.rng.uniform(.2, 1.4) * K, d.rng.uniform(.006, .022) * K), .8)
        d.stain(0, d.t / 2, .5 * K, .6)
    pan(M, S, 0, DEEP / 2, 0, 2 * W2, DEEP, "concrete", slab, .10, "up", bev=.006, step=.35, off=-.10)
    cube(M, DX, -T_ / 2 - .22, -.050, DW + .5, T_ + .44, .10, "concrete", .01, 2)                             # threshold outside the door
    # ceiling timbers, a lit batten hanging from them
    for f in (.55, 1.75, 2.90):
        cube(M, 0, f, H + .06, 2 * W2 + .2, .055, .17, "wood", .004)
    for x in (-1.6, .3, 2.0):
        cube(M, x, 1.6, H + .17, .60, 3.1, .018, "ply", .002, roll=0)
    for x, y0 in ((.80, 1.40),):
        cube(M, x, y0, H - .20, 1.50, .095, .055, "white_", .010, 2)
        for s in (-1, 1):
            cube(M, x + s * .755, y0, H - .225, .030, .13, .085, "white_", .008, 2)
            run(M, [(x + s * .58, y0, H - .17), (x + s * .58, y0, H + .06)], .0035, "steel", 6)
        for f in (-.030, .030):
            turnpart(M, [(.0130, -.735), (.0130, .735)], (x, y0 + f, H - .243), X_, "tube", 14, wear=False)
        run(M, [(x + .4, y0, H - .17), (x + .42, y0 + .02, H - .06), (x + .5, y0 + .10, H + .0), (x + .5, .60, H + .0), (x + .5, .02, H - .02), (2.42, .02, H - .05), (2.42, .02, 1.45)], .0055, "white_", 7, .05)
    # wall socket and switch by the bench
    for x, z in ((2.42, 1.42), (.44, 1.16)):
        cube(M, x, .020, z, .09, .040, .13, "white_", .006, 2)
        cube(M, x, .042, z + .02, .030, .010, .045, "white_", .003, 2, pitch=10)
        turnpart(M, [(.0055, 0), (.0055, .004), (0, .005)], (x, .040, z - .038), MUZZLE, "red", 10)


def roller(M, S):
    """The door: curtain of rolled slats in two rails, coil box over it. It stopped half way."""
    b = "door"
    for s in (-1, 1):
        x = DX + s * (DW / 2 + .035)
        beam(M, (x, .045, 0), (x, .045, DH + .02), .075, .070, "steel", "C", .006, up=X_ * -s, bev=.002)
        bolts_on(M, [(x + s * .028, .082, z) for z in (.15, .8, 1.45, 2.05)], MUZZLE, .010, .008)
        cube(M, x, .13, DH + .20, .010, .40, .44, "steel", .004)
    # coil and its cover, one end cap showing the spring
    turnpart(M, [(.150, -DW / 2 + .01), (.150, DW / 2 - .01)], (DX, .150, DH + .20), X_, "door_", 32)
    prism(M, [(.345, -.03), (.345, .15), (.27, .235), (.0, .235), (.0, .228), (.265, .228), (.338, .146), (.338, -.03)], MUZZLE, Z_, DW + .06, (DX + DW / 2 + .03, 0, DH + .195), "door_", .002)
    for s in (-1, 1):
        drum(M, (DX + s * (DW / 2 + .038), .150, DH + .20), X_ * s, .045, .035, "steel", 18, .004)
    # slats: a rolled profile, 21 of them
    z0, p = OPEN, .078
    n = int((DH + .06 - z0) / p)
    prof = [(0, 0), (.010, .006), (.0165, .020), (.0165, .046), (.010, .060), (.002, .066), (.002, .074), (.007, .078)]
    out = [(f + .0, i * p + z) for i in range(n) for f, z in prof[:-1]]
    back = [(f - .0025, z) for f, z in out[::-1]]
    d_ = [(1.30, 9, .020), (-.35, 14, .012)]                                  # two dents where somebody pushed

    def row(x):
        k = sum(a * math.exp(-((x - c) / .16) ** 2) for c, _, a in d_)
        return [g3(DX + x, .045 + f + (-.0 if i >= len(out) else 0) - k * math.exp(-((z - .55) / .20) ** 2), z0 + z) for i, (f, z) in enumerate(out + back)]
    grid_tube(M, [row(x) for x in np.linspace(-DW / 2 + .004, DW / 2 - .004, 17)], "door_", b)
    # bottom rail with rubber lip, lift handles, lock
    cube(M, DX, .052, z0 - .036, DW - .008, .040, .072, "steel", .005, 2, bone=b)
    cube(M, DX, .052, z0 - .080, DW - .02, .022, .026, "hose", .006, 2, bone=b)
    for x in (-.55, .55):
        run(M, [(DX + x - .06, .070, z0 - .035), (DX + x - .06, .105, z0 - .035), (DX + x + .06, .105, z0 - .035), (DX + x + .06, .070, z0 - .035)], .0065, "steel", 9, .015, b)
    pan(M, S, DX, .064, z0 + p * 3.5, .13, .10, "steel", lambda d: (d.disc(0, 0, .02 * K), d.bolts(.012 * K, .005 * K)), .006, bev=.0015, bone=b)
    turnpart(M, [(.017, 0), (.017, .016), (.013, .020), (0, .020)], (DX, .068, z0 + p * 3.5), MUZZLE, "brass", 18, b)
    # pull chain on the right rail
    chain(M, [(DX + DW / 2 + .085, .18, DH + .12), (DX + DW / 2 + .088, .185, 1.6), (DX + DW / 2 + .085, .175, .92), (DX + DW / 2 + .105, .20, .86), (DX + DW / 2 + .125, .185, .93), (DX + DW / 2 + .125, .18, DH + .10)], .034, .0030, "steel")


def bench_(M, S):
    x0, x1 = BX - BW / 2, BX + BW / 2
    planks(M, S, BX, .02 + BD / 2, BH - .024, BW, BD, .048, "wood", 4, axis="x", bev=.005, gap=.003)
    for x in (x0 + .10, BX, x1 - .10):
        for f in (.10, BD - .06):
            cube(M, x, f, (BH - .05) / 2, .088, .088, BH - .05, "wood_z", .006, 2)
        cube(M, x, BD / 2 + .02, .20, .045, BD - .15, .09, "wood_y", .004)
    for z, t in ((BH - .105, .11), (.20, .09)):
        cube(M, BX, BD - .03, z, BW - .06, .040, t, "wood", .005, 2)
        cube(M, BX, .07, z, BW - .06, .040, t, "wood", .005)
    planks(M, S, BX, .02 + BD / 2, .262, BW - .12, BD - .10, .020, "ply", 2, axis="x")
    # drawer under the left half, a rag over the front edge
    cube(M, x0 + .62, BD - .005, BH - .115, .62, .024, .125, "ply", .004, 2)
    for s in (-1, 1):
        turnpart(M, [(.012, 0), (.010, .010), (.018, .020), (.018, .026), (0, .029)], (x0 + .62 + s * .18, BD + .006, BH - .115), MUZZLE, "wood", 16)
    # pegboard: hardboard with a hole every inch, outlines painted round the tools
    px, pz, pw, ph = BX + .02, 1.62, 2.10, .92
    tools = [("saw", -.72, .20, 8), ("saw", -.72, -.16, -4), ("hammer", -.33, .10, 0), ("hammer", -.21, .11, 0), ("gone", -.10, .10, 0), ("spanner", .03, .21, 0), ("spanner", .10, .22, 0), ("spanner", .165, .23, 0), ("spanner", .225, .24, 0), ("pliers", .36, .24, 0), ("pliers", .47, .24, 0),
             ("driver", .06, -.16, 0), ("driver", .12, -.16, 0), ("driver", .18, -.16, 0), ("driver", .24, -.17, 0), ("level", .72, .34, 90), ("tape", .60, .16, 0), ("clamp", .82, .04, 0), ("clamp", .64, -.12, 0), ("tapeb", -.33, -.30, 0), ("tapeb", -.20, -.31, 0)]

    def board(d):
        a, b = (d.x / (.0254 * K)) % 1 - .5, (d.y / (.0254 * K)) % 1 - .5
        q = np.hypot(a, b) * .0254 * K - .0034 * K
        d.sink(q, .0030, .0006)
        d.paint("cut", q, .95, .0004)
        ln = lambda pts, w=.004: d.paint("decal", np.abs(d.path([(u * K, v * K) for u, v in pts]) - w * K) - .0022 * K, .75, .0008)
        ln([(-.10, .245), (-.10, -.06)], .020)                                # crowbar that is not there any more
        ln([(-.10, .245), (-.045, .262)], .020)
        for k, x, z, s in tools:
            if k == "hammer":
                ln([(x, z - .16), (x, z + .13)], .024)
        d.text("CROWBAR", -.10 * K, -.115 * K, .016 * K, 0, "decal", .15)
        d.stain(-.4 * K, -.3 * K, .2 * K, .5)
    pan(M, S, px, .020, pz, pw, ph, "ply", board, .006, bev=.001, step=.35, seed=6)
    for s in (-1, 1):
        cube(M, px, .008, pz + s * (ph / 2 - .03), pw, .024, .04, "wood", .003)
        bolts_on(M, [(px + a * .5, .026, pz + s * (ph / 2 - .03)) for a in (-2, -1, 0, 1, 2)], MUZZLE, .006, .003)
    hook = lambda x, z: run(M, [(x, .024, z), (x, .060, z), (x, .064, z + .014)], .0026, "steel", 6, .006)
    for k, x, z, s in tools:
        q = on_wall(px + x, .034, pz + z, s)
        if k == "saw":
            q = basis((px + x, .034, pz + z), (-math.cos(rad(s)), 0, -math.sin(rad(s))), (-math.sin(rad(s)), 0, math.cos(rad(s))))
            handsaw(M, q, .56, grip="wood" if s > 0 else "yellow_")
            hook(px + x + .20, pz + z + .02), hook(px + x - .16, pz + z - .02)
        elif k == "hammer":
            f_ = basis((px + x, .036, pz + z - .02), (0, 0, 1), (1, 0, 0))
            hammer(M, f_, .32, grip="hose" if x < -.3 else "red_")
            hook(px + x - .025, pz + z + .10), hook(px + x + .025, pz + z + .10)
        elif k == "spanner":
            spanner(M, q, .24 - (x - .03) * .42)
            hook(px + x, pz + z + .5 * (.24 - (x - .03) * .42) - .008)
        elif k == "driver":
            f_ = basis((px + x, .034, pz + z), (0, 0, -1), (-1, 0, 0))
            driver(M, f_, .22 - (x - .06) * .2, mat=("red_", "yellow_", "blue", "red_")[int(round((x - .06) / .06))])
        elif k == "pliers":
            pliers(M, on_wall(px + x, .030, pz + z), .19, "red_" if x < .4 else "blue")
            hook(px + x, pz + z + .055)
        elif k == "level":
            level(M, basis((px + x, .034, pz + z), (1, 0, 0), (0, 0, -1)), .52)
            hook(px + x - .16, pz + z - .034), hook(px + x + .16, pz + z - .034)
        elif k == "tape":
            tape(M, on_wall(px + x, .026, pz + z, 90))
        elif k == "clamp":
            clamp(M, on_wall(px + x, .034, pz + z), .34, .085, "blue" if x > .7 else "red_")
        elif k == "tapeb":
            turnpart(M, [(.028, 0), (.052, 0), (.052, .046), (.028, .046)], (px + x, .028, pz + z), MUZZLE, "steel" if x < -.3 else "black_", 28, caps=(False, False))
            hook(px + x, pz + z + .024)
    # on the bench
    t = BH
    vice(M, (x0 + .22, BD - .13, t), 0)
    toolbox(M, S, (BX + .86, .27, t), -8)
    anglelamp(M, (BX + .28, .16, t))
    birdhouse(M, (BX - .16, .36, t), 24)
    paint_can(M, S, (BX + .37, .36, t), .052, .12, "white_", "door_", "", 30, lid=False, seed=3, handle=False)
    run(M, [(BX + .30, .50, t + .012), (BX + .44, .44, t + .016)], .0062, "wood", 8)                     # brush across the bench
    cube(M, BX + .462, .431, t + .016, .030, .040, .014, "steel", .003, yaw=-23)
    cube(M, BX + .492, .418, t + .014, .045, .042, .013, "bristle", .004, yaw=-23, taper=(1, 1))
    pan(M, S, BX - .56, .30, t + .001, .42, .30, "paper", plan_, .0008, "up", bev=.0002, step=.05, lip=.002, yaw=9)
    mug(M, (BX - .74, .18, t), "red_", yaw=130)
    g = np.random.default_rng(5)
    for i in range(16):                                                       # loose screws
        a, b, w = BX - .02 + g.uniform(-.14, .14), .56 + g.uniform(-.05, .06), g.uniform(0, 360)
        q = place((a, b, t + .003), w)
        turnpart(M, [(0, 0), (.0042, .0004), (.0018, .0035), (.0017, .024), (0, .030)], q(0, 0, 0), q.X, "brass" if i % 3 else "steel", 8)
    # under it: bucket, crate of oil bottles, a rolled sleeping mat
    turnpart(M, [(0, .004), (.105, 0), (.108, .006), (.140, .27), (.147, .274), (.147, .284), (.138, .284), (.104, .012), (0, .012)], (BX - .82, .36, 0), Z_, "blue", 32, caps=(False, False))
    crate(M, S, (BX - .20, .36, .272), .46, .34, .24, 6, "red_", (("MOTOR OIL", 0, .02, .045),), handles=True, seed=4)
    for i, x in enumerate((.30, .42, .53)):
        bottle(M, (BX + x, .30 + .05 * (i % 2), .272), .046, .25, ("black_", "yellow_", "blue")[i], "red_", .34)
    roll_up(M, (BX + .84, .36, .38), .105, .50, "green_", 6)
    carton(M, S, (BX + .35, .38, 0), .62, .42, .24, 4, ("CAMPING",), seed=5)


def plan_(d):
    """Pencil drawing of a birdhouse with the measurements."""
    P = lambda *q: d.paint("decal", d.path([(a * K, b * K) for a, b in q]) - .0008 * K, .9)
    P((-.12, -.08), (-.12, .02), (-.06, .08), (.0, .02), (.0, -.08), (-.12, -.08))
    P((-.135, .012), (-.06, .092), (.015, .012))
    d.paint("decal", np.abs(d.disc(-.06 * K, .0, .017 * K)) - .0008 * K, .9)
    P((-.12, -.10), (.0, -.10)), P((.05, -.08), (.05, .02), (.13, .05), (.13, -.05), (.05, -.08))
    d.text("18 CM", -.06 * K, -.115 * K, .012 * K, 0, "decal", .15)
    d.text("FOR MIA", .09 * K, .095 * K, .016 * K, 0, "decal", .15)


def toolbox(M, S, p, yaw):
    q = place(p, yaw)
    w, l, h = .46, .22, .19
    prism(M, [(-l / 2, 0), (l / 2, 0), (l / 2, h * .62), (l / 2 - .012, h * .72), (.030, h), (-.030, h), (-l / 2 + .012, h * .72), (-l / 2, h * .62)], q.F, q.Z, w, q(w / 2, 0, 0), "red_", .006, 2)
    for s in (-1, 1):
        box(M, (g3(*q(s * .13, l / 2 + .004, h * .60)), q.X, q.F, q.Z), (.036 * K, .008 * K, .060 * K), "steel", RT, .002 * K, 1)
        box(M, (g3(*q(s * (w / 2 - .004), 0, h * .30)), q.X, q.F, q.Z), (.012 * K, (l + .006) * K, h * .55 * K), "black_", RT, .003 * K, 1)
    run(M, [q(-.10, 0, h - .004), q(-.09, 0, h + .040), q(.09, 0, h + .040), q(.10, 0, h - .004)], .0085, "black_", 10, .02)
    box(M, (g3(*q(0, 0, h * .66)), q.X, q.F, q.Z), ((w + .004) * K, (l + .008) * K, .006 * K), "black_", RT, .001 * K, 1)


def anglelamp(M, p):
    """Sprung desk lamp, on."""
    x, f, z = p
    drum(M, p, Z_, .085, .022, "black_", 30, .006)
    a, b, c = (x, f, z + .03), (x - .16, f + .02, z + .34), (x + .10, f + .14, z + .54)
    for u, v in ((a, b), (b, c)):
        for s in (-1, 1):
            run(M, [tuple(np.array(u) + (0, s * .012, 0)), tuple(np.array(v) + (0, s * .012, 0))], .0048, "black_", 8)
        m = lambda k: tuple(np.array(u) + (np.array(v) - np.array(u)) * k)
        n = 90
        run(M, [tuple(np.array(m(.08 + .32 * i / n)) + np.array((.0065 * math.cos(i * .9), 0, .0065 * math.sin(i * .9)))) for i in range(n)], .0014, "steel", 4)
    for q in (a, b, c):
        drum(M, (q[0], q[1] - .020, q[2]), MUZZLE, .014, .040, "steel", 14, .003)
    ax = unit(vec(.25, -.25, -.9))
    turnpart(M, [(.018, -.060), (.026, -.055), (.030, -.015), (.048, .010), (.078, .075), (.082, .078), (.080, .080), (.046, .016), (.026, -.008), (0, -.010)], c, ax, "black_", 30, caps=(False, False))
    turnpart(M, [(.012, -.008), (.014, .010), (.028, .034), (.029, .046), (.018, .062), (0, .067)], c, ax, "warm", 18, wear=False)


def birdhouse(M, p, yaw):
    """Half finished: one roof board is still off."""
    q = place(p, yaw)
    w, l, h = .14, .15, .15
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + .075), (-w / 2, h)]
    prism(M, pts, q.X, q.Z, .012, q(0, -l / 2 + .012, .006), "pine", .001)
    prism(M, pts, q.X, q.Z, .012, q(0, l / 2, .006), "pine", .001)
    drum(M, q(0, l / 2 + .0005, h * .62), q.F, .019, .0012, "black_", 20, .0002)
    run(M, [q(0, l / 2, h * .36), q(0, l / 2 + .045, h * .36)], .0035, "pine", 8)
    for s in (-1, 1):
        box(M, (g3(*q(s * (w / 2 - .006), 0, h / 2 + .006)), q.X, q.F, q.Z), (.012 * K, (l - .024) * K, h * K), "pine", RT, .001 * K, 1)
    box(M, (g3(*q(0, 0, .003)), q.X, q.F, q.Z), ((w + .02) * K, (l + .02) * K, .010 * K), "pine", RT, .001 * K, 1)
    a = math.atan2(.075, w / 2)
    u = q.X * math.cos(a) - q.Z * math.sin(a)
    box(M, (g3(*q(.044, .005, h + .0445)), u, q.F, np.cross(u, q.F)), (.125 * K, (l + .04) * K, .012 * K), "door_", RT, .001 * K, 1)
    box(M, (g3(*q(-.17, .04, .007)), unit(q.X + q.F * .4), unit(q.F - q.X * .4), q.Z), (.115 * K, (l + .04) * K, .012 * K), "pine", RT, .001 * K, 1)


def shelves(M, S):
    """Steel rack on the right-hand wall."""
    x1, f0, f1 = W2 - .02, 1.16, 2.86
    d_ = .46
    zs = (.12, .66, 1.20, 1.74, 2.16)
    for f in (f0, (f0 + f1) / 2, f1):
        for x, s in ((x1 - .02, -1), (x1 - d_, 1)):
            beam(M, (x, f, 0), (x, f, 2.20), .036, .036, "steel", "L", .003, bev=.0008)
    for z in zs:
        cube(M, x1 - d_ / 2 - .01, (f0 + f1) / 2, z, d_ - .02, f1 - f0 - .01, .012, "ply", .002)
        for x in (x1 - .02, x1 - d_ + .002):
            cube(M, x, (f0 + f1) / 2, z - .014, .010, f1 - f0, .045, "steel", .002)
    X = x1 - d_ / 2 - .01
    # top: Christmas and an old fan; then paint; then boxes; then heavy things
    carton(M, S, (X, 1.46, zs[4] + .006), .40, .50, .30, 90, ("XMAS", "LIGHTS"), seed=11)
    carton(M, S, (X, 2.05, zs[4] + .006), .36, .44, .24, 86, ("BABY CLOTHES",), seed=12)
    carton(M, S, (X, 2.56, zs[4] + .006), .38, .46, .28, 92, ("TAX", "2009 - 14"), open_=True, seed=13)
    g = np.random.default_rng(6)
    cols = [("white_", "door_", "SAGE"), ("blue", "blue", "HALL"), ("white_", "red_", "BRICK"), ("yellow_", "yellow_", "MIA"), ("white_", "wall_paint", "KITCHEN"), ("red_", "wall_paint", "GLOSS"), ("white_", "blue", "SAM")]
    f = f0 + .14
    for i, (m, dr, n) in enumerate(cols):
        r = (.085, .085, .060, .060, .085, .052, .085)[i]
        h = (.19, .19, .135, .135, .19, .12, .19)[i]
        paint_can(M, S, (X - .06 + g.uniform(-.03, .03), f + r, zs[2] + .006), r, h, m, dr, "", g.uniform(60, 120), seed=20 + i)
        if i in (0, 4):
            paint_can(M, S, (X - .05, f + r + .01, zs[2] + .006 + h), r * .72, h * .72, "white_", ("red_", "door_")[i // 4], "", g.uniform(60, 120), seed=40 + i, handle=False)
        f += 2 * r + g.uniform(.015, .055)
    for i in range(3):
        paint_can(M, S, (X + .13, f0 + .30 + .42 * i, zs[2] + .006), .085, .19, ("blue", "white_", "red_")[i], "wall_paint", "", 90, seed=50 + i, handle=False)
    carton(M, S, (X, 1.45, zs[1] + .006), .42, .50, .36, 90, ("KITCHEN",), seed=14)
    carton(M, S, (X, 2.02, zs[1] + .006), .40, .46, .30, 95, ("BOOKS", "KEEP"), open_=True, seed=15)
    for i in range(4):
        book(M, (X + .02, 1.90 + .075 * i, zs[1] + .05), .24, .06, .16, 0, ("cover1", "cover3", "cover4", "cover2")[i])
    turnpart(M, [(0, -.121), (.045, -.112), (.085, -.086), (.112, -.045), (.121, 0), (.112, .045), (.085, .086), (.045, .112), (0, .121)], (X, 2.55, zs[1] + .128), unit(at(.3, .3, 1)), "ball", 34)
    ball_lines(M, (X, 2.55, zs[1] + .128), .1212)
    crate(M, S, (X, 1.52, zs[0] + .006), .62, .40, .30, 90, "green_", (("TENT", 0, .02, .07),), seed=7)
    for i, f in enumerate((2.06, 2.26)):
        canister(M, (X, f, zs[0] + .006), .078, .34, ("red_", "green_")[i])
    jerry(M, S, (X, 2.58, zs[0] + .006), 90)
    bottle(M, (X - .10, 2.72, zs[3] + .006), .042, .24, "blue", "white_"), bottle(M, (X - .12, 2.60, zs[3] + .006), .036, .20, "yellow_", "black_"), bottle(M, (X - .08, 2.50, zs[3] + .006), .045, .27, "white_", "red_")
    roll_up(M, (X, 2.20, zs[3] + .100), .092, .38, "red_c", 0)
    carton(M, S, (X, 1.40, zs[3] + .006), .36, .38, .22, 88, ("SAM", "TOYS"), seed=16)
    cube(M, X, 1.80, zs[3] + .075, .24, .32, .14, "blue", .016, 3)                                     # cool box
    cube(M, X, 1.80, zs[3] + .165, .25, .33, .042, "white_", .010, 3)


def ball_lines(M, p, r):
    ax = unit(at(.3, .3, 1))
    u = unit(np.cross(ax, X_))
    v = np.cross(ax, u)
    for a, b in ((u, v), (ax, u), (ax, v)):
        c = [np.array(p) + np.array((a * math.cos(t) + b * math.sin(t))[[0, 1, 2]]) * np.array((1, -1, 1)) * r for t in np.linspace(0, 2 * math.pi, 41)]
        run(M, [tuple(q) for q in c], .0022, "black_", 5, ends=(False, False))


def jerry(M, S, p, yaw):
    q = place(p, yaw)
    box(M, (g3(*q(0, 0, .19)), q.X, q.F, q.Z), (.32 * K, .155 * K, .38 * K), "red_", RT, .030 * K, 4)
    for s in (-1, 1):
        for a, b in (((-.10, .08), (.10, .30)), ((.10, .08), (-.10, .30))):
            run(M, [q(a[0], s * .0775, a[1]), q(b[0], s * .0775, b[1])], .008, "red_", 8)
    for f in (-.045, 0, .045):
        run(M, [q(-.09, f, .375), q(-.07, f, .425), q(.05, f, .425), q(.07, f, .375)], .0085, "red_", 8, .02)
    turnpart(M, [(.030, 0), (.030, .030), (.034, .032), (.034, .052), (0, .054)], q(.115, 0, .365), unit(q.Z + q.X * .5), "black_", 18)


def corner(M, S):
    # bicycle on two hooks on the left wall
    z = 1.16
    q = basis((-W2 + .165, 1.72, z), (0, -1, 0), (1, 0, 0))
    bicycle(M, q, 1.02, "teal_")
    for f in (1.30, 1.93):                                                    # hooks hold the top tube
        cube(M, -W2 + .012, f, z + .80, .024, .06, .16, "wood_z", .004)
        run(M, [(-W2 + .02, f, z + .79), (-W2 + .13, f, z + .745), (-W2 + .185, f, z + .765), (-W2 + .20, f, z + .80)], .0085, "red_", 9, .02)
    # helmet, ball pump, broom, bin, step ladder left open to view
    turnpart(M, [(0, .075), (.045, .070), (.085, .050), (.108, .015), (.112, -.020), (.104, -.024), (.098, .010), (.075, .042), (0, .062)], (-W2 + .10, 2.62, 1.52), unit(at(.55, 0, .8)), "yellow_", 28)
    run(M, [(-W2 + .02, 2.62, 1.60), (-W2 + .07, 2.62, 1.59), (-W2 + .085, 2.62, 1.62)], .005, "steel", 7, .01)
    broom(M, (-W2 + .36, .16, .055), (-W2 + .13, .06, 1.42), "red_")
    bin_(M, (-W2 + .34, 2.62, 0))
    # box he carried and dropped by the door; jar of screws broken open
    carton(M, S, (-.02, 1.42, 0), .44, .34, .28, 31, ("MIA", "SCHOOL"), open_=True, seed=21)
    for (x, f, a, m) in ((.42, 1.66, 40, "cover3"), (.30, 1.90, -20, "cover4"), (.62, 1.42, 80, "cover1")):
        book(M, (x, f, .002), .15, .21, .018, a, m)
    turnpart(M, [(0, -.105), (.055, -.095), (.105, -.020), (.108, 0), (.105, .020), (.055, .095), (0, .105)], (.98, 2.05, .107), unit(at(.2, .9, .3)), "stripeball", 26)


def bin_(M, p):
    x, f, z = p
    turnpart(M, [(0, .012), (.175, .010), (.180, 0), (.186, .006), (.215, .58), (.224, .585), (.224, .600), (.210, .600), (.176, .02), (0, .02)], p, Z_, "steel", 36, caps=(False, False))
    for i in range(18):
        a = i * math.pi / 9
        run(M, [(x + r * math.cos(a), f + r * math.sin(a), k) for r, k in ((.187, .05), (.2135, .54))], .0055, "steel", 5)
    turnpart(M, [(.228, 0), (.232, .004), (.230, .022), (.19, .050), (.05, .072), (0, .074)], (x + .03, f - .02, .602), unit(at(.10, 0, 1)), "steel", 36, caps=(False, False))
    run(M, [(x - .02, f - .02, .672), (x - .01, f - .02, .705), (x + .06, f - .02, .702), (x + .07, f - .02, .664)], .006, "steel", 8, .012)


def build_house_garage():
    NATURE["wood_y"] = lambda G: _wood(G, 1)
    NATURE["pine"] = lambda G: _wood({**G, "woodc": ((.52, .37, .20), (.62, .46, .27), (.36, .23, .11))}, 0)
    NATURE["ply"] = lambda G: _wood({**G, "woodc": ((.330, .215, .115), (.420, .285, .160), (.210, .125, .060))}, 0)
    paints = {"red_": ((.42, .035, .028), (.32, .025, .020)), "yellow_": ((.60, .37, .035), (.48, .29, .028)), "white_": ((.60, .585, .545), (.50, .485, .45)), "black_": ((.030, .030, .032), (.020, .020, .022)), "door_": ((.215, .290, .235), (.165, .230, .185)), "green_": ((.050, .100, .062), (.036, .078, .048)),
              "teal_": ((.030, .200, .220), (.022, .150, .168)), "tyre": ((.030, .030, .031), (.020, .020, .021)), "saddle": ((.060, .032, .020), (.042, .022, .014)), "vial": ((.35, .52, .06), (.28, .42, .05)), "ball": ((.480, .170, .050), (.400, .135, .038)), "stripeball": ((.10, .22, .46), (.08, .17, .37)), "wall_paint": ((.560, .500, .360), (.480, .425, .300)), "leather_": ((.085, .048, .026), (.060, .034, .018)), "badge": ((.5, .5, .5), (.4, .4, .4))}
    return build_place("Home Garage", 2.35, {"garage_shell": lambda M, S: (shell_(M, S), roller(M, S)), "garage_bench": bench_, "garage_store": lambda M, S: (shelves(M, S), corner(M, S))}, [(RT, None, (0, 0, 0), (0, 0, 1)), ("door", RT, (DX, .045, OPEN), (DX, .045, OPEN + .5))], res=1050,
                       use=("concrete", "wood", "wood_z", "wood_y", "pine", "ply", "paper"), paints=paints, lamps_={"tube": (.92, .96, 1.0), "warm": (1.0, .66, .32)}, woodc=((.260, .150, .072), (.350, .215, .110), (.140, .074, .034)),
                       walls=dict(wall_a=((.520, .510, .475), (.445, .435, .400), (.11, .11, .105)), case=((.40, .31, .15), (.32, .24, .11), (.1, .08, .05)), card=((.360, .235, .125), (.300, .190, .098), (.045, .035, .028)), tape_=((.430, .310, .170), (.380, .265, .140), (.1, .08, .05))),
                       cloths=dict(bristle=((.075, .062, .045), (.120, .100, .072)), red_c=((.260, .050, .045), (.350, .085, .070)), cover1=((.045, .085, .070), (.070, .120, .100)), cover2=((.330, .210, .080), (.410, .280, .120)), cover3=((.050, .060, .110), (.080, .095, .160)), cover4=((.260, .055, .045), (.340, .085, .070))),
                       accent=((.155, .190, .215), (.120, .150, .172)), mark=(.045, .045, .05), wear=.010, dusty=.30, dustcol=(.42, .39, .34), concrete=((.215, .208, .195), (.300, .292, .275), (.110, .102, .092)), algae=((.055, .050, .044), (.075, .068, .058)))


if __name__ == "__main__":
    finish(build_house_garage(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
