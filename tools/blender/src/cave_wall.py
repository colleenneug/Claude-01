# ============================================================================
#  GREAT CAVE CHAMBER  (id: cave_wall)   section 12 m wide, 11 m tall
#  A bay of the cavern: bedded dark rock leaning over a ledge, teeth of stone
#  overhead, violet crystal splitting the wall, and the camp the miners left:
#  scaffold, lamps on a wire, a winch over a drop that goes on down.
#  Bones: root, bucket (hangs), crank
# ============================================================================
# needs: cyber
# needs: stone
ID = "cave_wall"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
LEDGE, TOP = 4.0, 11.0
R0, CF = 7.4, 5.6                                                             # the wall bends round a point in front of it
ARC = rad(108)                                                                # how far round
LEN = R0 * ARC
WALL = bent_wall(0, CF, R0, -54, True)
BACK_ = lambda x: CF - math.sqrt(max(.1, R0 ** 2 - x * x))                    # where the wall's foot stands
EDGE = lambda x: 1.72 + .30 * math.sin(x * .9 + .5) + .14 * math.sin(x * 2.7)   # lip of the ledge


def lean(a, z):
    """How far the wall comes toward you: undercut at the ledge, then arching over into a roof."""
    k = max(0.0, (z - 7.4) / 3.6)
    cave = math.sin(a / LEN * math.pi)
    return .25 * math.sin(a * .8 + z * .5) - .35 * math.exp(-((z - 5.0) / .8) ** 2) + 2.9 * k ** 1.75 * (.55 + .45 * cave)


CRACKS = [(3.1, [(-.2, 4.5), (.10, 5.3), (-.15, 6.1), (.25, 6.9), (.05, 7.7)]), (9.6, [(.1, 4.3), (-.2, 5.0), (.15, 5.9), (-.05, 6.6), (.3, 7.4), (.1, 8.2)])]


def in_crack(a, z):
    for a0, pts in CRACKS:
        c = np.interp(z, [p[1] for p in pts], [a0 + p[0] for p in pts])
        if pts[0][1] - .1 < z < pts[-1][1] + .1 and abs(a - c) < .30:
            return True
    return False


def rock_(M, S):
    zs = beds_between(LEDGE - .1, TOP, .50, 3)
    fold = lambda a: .22 * math.sin(a * .45 + 1) + .05 * (a - LEN / 2) * .6
    push = lambda a, z: lean(a, z) - (.55 if in_crack(a, z) else 0)
    strata(M, WALL, LEN, zs, "rock", push, 1.3, (.45, 2.6), .17, .085, .22, fold, .06, 4, cell=.30, back=True)
    # the drop: the same beds going down under the ledge
    drop = lambda a, o, z: (-6.0 + a, EDGE(-6.0 + a) + o, z)
    strata(M, drop, 12.0, beds_between(0, LEDGE + .04, .60, 8), "rock", lambda a, z: -.25 + .30 * math.sin(a * .7 + z * 1.1) + .18 * (LEDGE - z) * math.sin(a * .5) * .5, 1.7, (.6, 3.0), .20, .085, .20, lambda a: .06 * math.sin(a * .6), .07, 11, cell=.36, back=True)
    # floor of the ledge
    g = np.random.default_rng(2)
    hi = lambda x, f: LEDGE + .05 + .10 * fbm(np.array([[x * .9, f * .9, 0]], float), 4, 5)[0] + .30 * max(0, 1 - (f - BACK_(x)) / .9) - .16 * smooth(.75, .30, EDGE(x) - f)
    out = lambda u, v: (-6 + 12 * u, BACK_(-6 + 12 * u) - .5 + (EDGE(-6 + 12 * u) - .32 + .14 * math.sin(u * 40) - BACK_(-6 + 12 * u) + .5) * v)
    field(M, -6, 6, -2, 2, hi, "soil", 44, 16, base=LEDGE - .3, edge=out)
    M.ground = hi
    talus(M, 46, lambda g: (lambda x: (x, BACK_(x) + .25 + abs(g.normal(0, .45)), LEDGE + .13))(g.uniform(-5.7, 5.7)), (.07, .55), seed=5)
    talus(M, 34, lambda g: (lambda x: (x, g.uniform(BACK_(x) + .4, EDGE(x) - .1), LEDGE + .08))(g.uniform(-5.8, 5.8)), (.03, .14), seed=6)
    for i, (x, f, s) in enumerate(((-5.0, .3, 1.0), (-4.3, .95, .55), (5.3, .1, .9), (4.7, .95, .6), (1.7, -1.2, .7))):
        boulder(M, (x, f, LEDGE + s * .28), s, 30 + i)
    # hanging stone along the roof's edge, thick at the back, thin in front
    for i in range(64):
        a = LEN * (i + g.uniform(.1, .9)) / 64
        z = g.uniform(9.4, 10.95)
        o = lean(a, z) + g.uniform(-.25, .10)
        x, f, _ = WALL(a, o, 0)
        L = g.uniform(.35, 1.0) * (1.9 if i % 7 == 0 else 1)
        dripstone(M, (x, f, z + fold(a) + .10), L, L * g.uniform(.10, .16) + .035, 70 + i, lean=(0, 0), rings=10 if L > 1 else 8)
    for i in range(9):                                                        # and what grew up under it
        x = g.uniform(-5.4, 5.4)
        f = BACK_(x) + g.uniform(.5, 1.0)
        L = g.uniform(.3, .95)
        dripstone(M, (x, f, hi(x, f)), L, L * .22 + .05, 150 + i, True)


def crystal_(M, S):
    g = np.random.default_rng(7)
    fold = lambda a: .22 * math.sin(a * .45 + 1) + .05 * (a - LEN / 2) * .6
    n = 0
    for a0, pts in CRACKS:
        path = [(a0 + d, z) for d, z in pts]
        P = [WALL(a, lean(a, z) - .34, z + fold(a)) for a, z in path]
        tube(M, [tuple(g3(*p)) for p in P], lambda t: (.05 + .10 * math.sin(math.pi * t)) * K, "plasma", RT, 8, 24)            # light deep in the split
        for z in np.arange(pts[0][1], pts[-1][1], .34):
            a = float(np.interp(z, [p[1] for p in path], [p[0] for p in path]))
            x, f, zz = WALL(a, lean(a, z) - .30, z + fold(a))
            y = rad(-54) + a / R0
            q = math.sin(math.pi * (z - pts[0][1]) / (pts[-1][1] - pts[0][1])) ** .6
            side = -1 if n % 2 else 1
            cluster(M, (x, f, zz), (-math.sin(y) * .9 + side * .55 * math.cos(y), math.cos(y) * .9, .25 * g.uniform(-1, 1.6)), 4 + int(3 * q), .42 + 1.0 * q * g.uniform(.7, 1.1), 200 + n, spread=.55)
            n += 1
    for i, (a, z, s) in enumerate(((6.4, 8.6, .8), (6.9, 5.1, .45), (1.3, 6.4, .55), (12.4, 6.2, .6), (5.2, 9.6, .7))):
        x, f, zz = WALL(a, lean(a, z) - .08, z + fold(a))
        y = rad(-54) + a / R0
        cluster(M, (x, f, zz), (-math.sin(y), math.cos(y), .1), 5, s, 240 + i)
    for i, (x, f, s) in enumerate(((-3.4, -.55, .75), (3.6, -.55, .95), (4.1, .1, .5), (-2.6, .3, .38))):
        cluster(M, (x, f, LEDGE + .02), (.1 * (i - 1), .15, 1), 7, s, 260 + i, spread=.5)
    for i, (x, z, s) in enumerate(((-3.8, 2.4, .7), (4.4, 1.7, .9), (.9, .9, .6))):          # more of it far down the drop
        cluster(M, (x, EDGE(x) - .15, z), (0, 1, .25), 6, s, 280 + i)
    face_ = lambda a, z: WALL(a, lean(a, z) + .10, z + fold(a))
    for i, (a, z, w) in enumerate([(3.1, 6.0, 0), (3.1, 6.6, 180), (9.7, 5.6, 0), (9.7, 7.0, 180), (9.6, 7.9, 60)]):
        vein_tree(M, (a + (.4 if w < 90 else -.4), z), w, 1.7, .020, face_, 300 + i, step=.16, wild=26, bark=None)


def camp(M, S):
    hi = lambda x, f: LEDGE + .06
    z = LEDGE
    # scaffold against the wall, standing half over the drop
    scaffold(M, S, -1.75, 2.25, -.62, .72, z, (z + 1.9, z + 3.75), 2.0, "rusty", foot=lambda x, f: z + .10, seed=3)
    ladder(M, -1.45, .96, z + .08, z + 2.9, .40, "yellow_", .30, .018, yaw=0)
    ladder(M, 1.95, -.30, z + 1.95, z + 4.6, .40, "yellow_", .30, .018, yaw=180)
    # deck built out over the hole, with a rail that somebody went through
    for i in range(9):
        x = -.9 + .235 * i
        cube(M, x, 1.95, z + .20 + .004 * (i % 2), .222, 2.55, .045, "wood", .006, yaw=(i * 37 % 5 - 2) * .25)
    for f in (1.05, 2.0, 2.95):
        cube(M, .05, f, z + .13, 2.35, .10, .10, "wood_f", .010)
    for x in (-.95, 1.05):
        run(M, [(x, 2.9, z + .10), (x, 1.45, z - 1.25)], .045, "rusty", 8)
    handrail(M, [(-1.05, 1.1, z + .22), (-1.05, 3.1, z + .22)], 1.05, "yellow_", 1.0, .020)
    handrail(M, [(1.15, 1.1, z + .22), (1.15, 2.1, z + .22)], 1.05, "yellow_", 1.0, .020)
    run(M, [(1.15, 2.1, z + 1.25), (1.22, 2.5, z + 1.12), (1.62, 2.9, z + .55)], .020, "yellow_", 8, .1)
    run(M, [(1.15, 2.1, z + .75), (1.30, 2.45, z + .50), (1.45, 2.6, z + .02)], .018, "yellow_", 8, .1)
    # winch: A-frame, drum with rope, crank, bucket down in the dark
    for x in (-.62, .72):
        beam(M, (x, 1.75, z + .22), (x, 2.55, z + 2.25), .09, .09, "wood_z", "box")
        beam(M, (x, 2.95, z + .22), (x, 2.55, z + 2.25), .09, .09, "wood_z", "box")
        cube(M, x, 2.22, z + 1.02, .06, .74, .10, "steel", .006)
    beam(M, (-.80, 2.55, z + 2.25), (.90, 2.55, z + 2.25), .11, .11, "wood", "box")
    turnpart(M, [(.12, 0), (.12, .02), (.075, .03), (.075, .80), (.12, .81), (.12, .83)], (-.36, 2.22, z + 1.12), X_, "steel", 20, "crank")
    turnpart(M, [(.096 + .008 * (i % 2), .05 + .019 * i) for i in range(39)], (-.36, 2.22, z + 1.12), X_, "rope", 18, "crank")
    run(M, [(-.75, 2.22, z + 1.12), (.98, 2.22, z + 1.12), (.98, 2.42, z + 1.38), (1.18, 2.42, z + 1.38)], .016, "steel", 8, .03, "crank")
    run(M, [(1.04, 2.42, z + 1.38), (1.18, 2.42, z + 1.38)], .024, "wood", 10, bone="crank")
    turnpart(M, [(.05, -.035), (.10, -.030), (.075, 0), (.10, .030), (.05, .035)], (.05, 2.55, z + 2.05), X_, "steel", 18)
    run(M, [(.05, 2.55, z + 2.05), (.05, 2.55, z + 2.24)], .018, "steel", 6)
    run(M, [(.05, 2.32, z + 1.15), (.05, 2.47, z + 2.02), (.05, 2.55, z + 2.135), (.05, 2.64, z + 2.03), (.05, 2.66, z + 1.0)], .011, "rope", 6, .06)
    run(M, [(.05, 2.66, z + 1.0), (.05, 3.35, z + .02), (.05, 3.38, z - 1.35)], .011, "rope", 6, .3)
    c = (.05, 3.38, z - 2.15)
    turnpart(M, [(0, 0), (.24, 0), (.26, .02), (.30, .48), (.315, .49), (.315, .52), (.29, .52), (.245, .04), (0, .035)], c, Z_, "enamel", 24, "bucket", caps=(False, False))
    for h in (.12, .36):
        turnpart(M, [(.262 + .0833 * h, h - .02), (.275 + .0833 * h, h - .015), (.275 + .0833 * h, h + .015), (.262 + .0833 * h, h + .02)], c, Z_, "steel", 24, "bucket", caps=(False, False))
    run(M, [(c[0] - .30, c[1], c[2] + .46), (c[0] - .28, c[1], c[2] + .72), (c[0], c[1], c[2] + .84), (c[0] + .28, c[1], c[2] + .72), (c[0] + .30, c[1], c[2] + .46)], .012, "steel", 7, .1, "bucket")
    g = np.random.default_rng(4)
    for i in range(16):
        brokenpiece(M, (c[0] + g.normal(0, .10), c[1] + g.normal(0, .10), c[2] + .44 + g.uniform(0, .07)), (.13, .11, .09), "rock" if i % 4 else "crystal", g, bone="bucket")
    # lamps on a wire from wall to wall, and floodlights
    light_string(M, [(-5.4, -.75, z + 3.1), (-3.2, -.95, z + 3.5), (-1.75, .72, z + 4.1), (.25, .74, z + 4.05), (2.25, .72, z + 4.1), (3.9, -.75, z + 3.3), (5.5, -.55, z + 2.9)], 1, .34)
    tripod_lamp(M, S, (3.35, .75, z + .08), (-.75, -1, .35), 1.7, heads=2)
    flood(M, S, (-1.62, .86, z + 3.05), (-.35, -.25, .55), .15, "gun", "white")
    flood(M, S, (2.10, .86, z + 1.2), (.1, -1, -.8), .13, "gun", "warm")
    # gear left behind
    crate(M, S, (-3.15, .75, z + .08), .95, .60, .52, 14, "enamel", [("DRILL BITS", 0, .06, .075), ("40 MM", 0, -.10, .055)], "yellow_")
    crate(M, S, (-3.05, .72, z + .62), .62, .44, .34, -9, "wood", [("SAMPLES", 0, 0, .070)])
    crate(M, S, (-4.05, .45, z + .06), .70, .55, .50, -22, "wood", [("EREBUS DIG", 0, .05, .060)])
    for i, (x, f) in enumerate(((3.95, .15), (4.35, .55))):
        turnpart(M, [(0, 0), (.27, 0), (.285, .02), (.285, .28), (.297, .295), (.285, .31), (.285, .58), (.297, .595), (.285, .61), (.285, .86), (.27, .88), (.24, .87), (0, .87)], (x, f, z + .06), Z_, "red_" if i else "enamel", 24)
    hardhat(M, (-3.0, .74, z + .97), 25)
    hardhat(M, (.72, 1.3, z + .235), -70, "white_", 8)
    # rock drill resting on its leg against the wall
    q = place((2.95, -.35, z + .95), 200, 12, 0)
    turnpart(M, [(0, -.42), (.07, -.42), (.085, -.38), (.085, -.12), (.07, -.10), (.07, .12), (.09, .15), (.09, .30), (.055, .36), (.045, .44), (0, .44)], q(0, 0, 0), q.F, "yellow_", 16)
    run(M, [q(0, .42, 0), q(0, 1.45, 0)], .014, "steel", 6)
    turnpart(M, [(0, 0), (.026, 0), (.030, .04), (.020, .06), (0, .062)], q(0, 1.42, 0), q.F, "steel", 8)
    run(M, [q(-.17, -.36, .06), q(.17, -.36, .06)], .016, "hose", 8)
    run(M, [q(0, -.10, -.06), (3.02, .42, z + .08)], .028, "steel", 10)
    run(M, [q(0, -.40, -.04), (2.90, .55, z + .45), (3.3, .95, z + .10), (4.3, 1.15, z + .09), (5.2, .55, z + .12), (5.7, .15, z + .3)], .020, "hose", 7, .25)
    coil(M, (-2.15, 1.15, z + .10), .24, .018, 5, "yellow_")
    for x in (-3.0, -2.24):
        run(M, [(x, .955, z + .08), (x, .955, z + 1.50)], .022, "steel", 8)
    ropes = [(-1.02, 2.9, z + 1.24), (-1.10, 2.98, z + .2), (-1.14, 3.02, z - 1.6)]
    run(M, ropes, .014, "rope", 6, .1)
    pan(M, S, -2.62, .98, z + 1.30, 1.10, .50, "yellow_", lambda d: (warn(d, -.38, 0, .15, "cut"), d.text("DEEP DROP", .13 * K, .08 * K, .10 * K, 0, "cut"), d.text("CLIP ON", .13 * K, -.09 * K, .10 * K, 0, "cut")), .012, tilt=0, yaw=0)


def build_cave_wall():
    z = LEDGE
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("bucket", RT, (.05, 3.38, z - .05), (.05, 3.38, z - 1.3)), ("crank", RT, (-.36, 2.22, z + 1.12), (.5, 2.22, z + 1.12))]
    return build_place("Great Cave Chamber", 6.4, {"cave_rock": rock_, "cave_crystal": crystal_, "cave_camp": camp}, bones, res=620, use=("rock", "soil", "wood", "wood_z", "wood_f", "rusty"),
                       paints={"yellow_": ((.52, .33, .045), (.40, .24, .03)), "white_": ((.62, .61, .57), (.50, .49, .45)), "red_": ((.40, .060, .035), (.30, .040, .025)), "sp_": ((.3, .3, .3), (.2, .2, .2))}, cloths=dict(rope=((.20, .15, .085), (.40, .32, .20))),
                       alien=dict(glow=(.42, .070, 1.0), fire=((.030, .003, .090), (.40, .070, 1.0), (.80, .60, 1.0)), gem=((.026, .010, .070), (.130, .050, .290), (.420, .260, .680), .15), scale=.6, gemscale=.9),
                       rock=((.052, .048, .054), (.118, .108, .112), (.024, .022, .027)), strata=.75, soil=((.082, .072, .064), (.140, .124, .108), (.040, .035, .034)), dusty=.35, dustcol=(.150, .135, .122), paint=((.075, .150, .105), (.055, .110, .078)))


if __name__ == "__main__":
    finish(build_cave_wall(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
