# needs: home
# ============================================================================
#  FISH MARKET STALL  (id: fish_stall)   3.2 m wide, 2.6 m tall
#  Timber and steel counter under a striped awning that has lost a corner,
#  empty ice trays, fish crates, a dial scale on its chains, prices in chalk.
#  Bones: root, scale (swings), board
# ============================================================================
ID = "fish_stall"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, FB, FF, CZ = 3.0, -.62, .55, .92                                             # counter width, back and front posts, counter height
SCALE = (.98, .62, 1.98)


def frame(M, S):
    g = np.random.default_rng(4)
    for s in (-1, 1):
        for f, h in ((FB, 2.56), (FF + .06, 2.20)):
            beam(M, (s * (W / 2 + .03), f, 0), (s * (W / 2 + .03), f, h), .085, .085, "wood_z", "box", bev=.006)
            cube(M, s * (W / 2 + .03), f, .09, .115, .115, .012, "rusty", .002)
            bolts_on(M, [(s * (W / 2 + .075), f + a, .09) for a in (-.02, .02)], X_ * s, .009, .008)
        beam(M, (s * (W / 2 + .03), FB - .10, 2.52), (s * (W / 2 + .03), 1.32, 1.96), .060, .080, "wood_f", "box", bev=.005)     # rafters
        run(M, [(s * (W / 2 + .03), FF + .10, 1.62), (s * (W / 2 + .03), 1.02, 2.02)], .014, "rusty", 8)
    for f, z in ((FB, 2.545), (FF + .06, 2.235)):
        beam(M, (-W / 2 - .12, f, z), (W / 2 + .12, f, z), .070, .085, "wood", "box", bev=.005)
    beam(M, (0, FB - .06, 2.53), (0, 1.30, 1.985), .050, .070, "wood_f", "box", bev=.005)
    run(M, [(-W / 2 - .10, 1.32, 1.965), (W / 2 + .10, 1.32, 1.965)], .022, "steel", 10)
    # back wall: boards to waist height, a shelf, hooks
    for i in range(7):
        z = .22 + .158 * i
        cube(M, g.uniform(-.004, .004), FB - .055, z, W + .10, .022, .150, "wood", .004, pitch=g.uniform(-.6, .6), roll=g.uniform(-.25, .25))
    cube(M, 0, FB + .13, 1.52, W - .02, .26, .026, "wood", .004)
    for x in (-1.1, 0, 1.1):
        prism(M, [(0, 0), (.22, 0), (.22, -.018), (.018, -.20), (0, -.20)], MUZZLE, Z_, .018, (x, FB + .010, 1.506), "rusty", .002)
    # name board on two struts over the front of the roof, one screw gone
    for x in (-.92, .92):
        cube(M, x, FF + .085, 2.425, .045, .030, .36, "wood_z", .004)
        run(M, [(x, FF + .070, 2.555), (x, FF - .28, 2.480)], .009, "rusty", 8)
    cube(M, 0, FF + .112, 2.485, 2.30, .020, .27, "wood", .004, roll=-1.0)
    pan(M, S, 0, FF + .124, 2.485, 2.28, .25, "signb", lambda d: (d.text("MORAY + SONS", -.35 * K, 0, .128 * K, 0, "decal", .18), d.text("FRESH FISH DAILY", .75 * K, .040 * K, .046 * K, 0, "decal", .17), d.text("SINCE 1987", .75 * K, -.042 * K, .040 * K, 0, "decal", .17), d.paint("decal", np.abs(d.rim - .016 * K) - .0025 * K), d.bolts(.040 * K, .009 * K), d.scuffs(6, (.05 * K, .3 * K))), .006, bev=.002, step=.3, spin=-1.0)
    for x, z in ((-.92, 2.555), (-.92, 2.415), (.92, 2.585)):
        bolts_on(M, [(x, FF + .1305, z)], MUZZLE, .010, .006)


def counter(M, S):
    # timber front and sides, steel top that slopes to the customer, drain and lip
    g = np.random.default_rng(9)
    n = 20
    for i in range(n):
        x = -W / 2 + (i + .5) * W / n
        if i == 13:
            continue
        cube(M, x, FF + .02 + g.uniform(-.002, .002), .44 + g.uniform(-.006, .006), W / n - .005, .022, .74, "wood_z", .003, roll=g.uniform(-.3, .3))
    cube(M, -W / 2 + 13.5 * W / n + .05, FF + .075, .36, W / n - .005, .022, .74, "wood_z", .003, roll=-4, pitch=-6)              # sprung board
    for z in (.10, .74):
        cube(M, 0, FF - .012, z, W, .040, .075, "wood", .004)
        cube(M, 0, FB + .05, z, W, .040, .075, "wood", .004)
    for s in (-1, 1):
        for z in (.10, .74):
            cube(M, s * (W / 2 - .02), (FB + FF) / 2, z, .040, FF - FB, .075, "wood_f", .004)
        for k in range(6):
            cube(M, s * (W / 2 + .004), FB + .15 + .19 * k, .42, .018, .180, .70, "wood_z", .003)
    cube(M, 0, (FB + FF) / 2 - .10, .20, W - .06, FF - FB - .10, .022, "wood", .003)                                           # under-shelf
    # worktop in two sheets with a raised back edge; the display half leans forward
    pan(M, S, 0, FB + .20, CZ, W + .04, .42, "steel", lambda d: (d.scuffs(30, (.05 * K, .3 * K)), d.scrapes(60, (.02 * K, .12 * K), (.0006 * K, .0018 * K)), d.stain(-.9 * K, 0, .14 * K, .6), d.groove(np.abs(d.x), .002 * K, .001)), .030, "up", bev=.004, step=.35)
    tl = -9.0
    pan(M, S, 0, FF - .255, CZ - .042, W + .04, .72, "steel", lambda d: (d.scuffs(24, (.05 * K, .3 * K)), [d.raise_(np.abs(d.x - x * K) - .006 * K, .004, .003) for x in (-1.0, -.5, 0, .5, 1.0)], weep(d, "run", [(d.rng.uniform(-1.4, 1.4), .3) for _ in range(6)], (.1, .5), (.01, .04), .5)), .020, "up", bev=.004, step=.35, tilt=-tl)
    z1 = CZ - .042 - .36 * math.sin(rad(9))
    prism(M, [(0, -.075), (.012, -.075), (.012, .030), (.030, .042), (.030, .052), (.006, .052), (0, .045)], MUZZLE, Z_, W + .06, (W / 2 + .03, FF + .100, z1), "steel", .002)
    run(M, [(-W / 2 + .1, FF + .118, z1 - .080), (W / 2 - .30, FF + .118, z1 - .092), (W / 2 - .22, FF + .118, z1 - .15), (W / 2 - .22, FF + .116, .06), (W / 2 - .22, FF + .20, .03)], .019, "galv", 10, .04)
    # trays for ice: pressed steel, empty but for melt water, scales and lost price spikes
    zt = lambda f: CZ - .032 - (f - (FF - .255)) * math.sin(rad(9))
    for i, x in enumerate((-1.22, -.73, -.24, .25, .74, 1.23)):
        if i == 4:
            continue
        q = tray_frame(x + g.uniform(-.01, .01), FF - .25, zt(FF - .25) + .006, g.uniform(-2.5, 2.5) + (9 if i == 2 else 0), 9)
        icetray(M, S, q, .46, .56, .075, i)
    icetray(M, S, place((1.98, .80, .292), 82, 62, 0), .46, .56, .075, 9, puddle=False)                            # one was thrown at somebody
    # on the worktop: cutting board and knife, roll of paper, bucket, tin
    q = place((-.95, FB + .19, CZ + .002), 5)
    box(M, (g3(*q(0, 0, .013)), q.X, q.F, q.Z), (.52 * K, .30 * K, .026 * K), "white_", RT, .006 * K, 2)
    knife(M, place((-.90, FB + .16, CZ + .032), 24))
    knife(M, place((-1.07, FB + .24, CZ + .032), -8), .16)
    roll_up(M, (.18, FB + .16, CZ + .062), .060, .42, "paper")
    q = place((1.18, FB + .15, CZ + .002), -12)
    box(M, (g3(*q(0, 0, .055)), q.X, q.F, q.Z), (.26 * K, .19 * K, .11 * K), "tin", RT, .008 * K, 2)                                   # cash tin, lid up, empty
    box(M, (g3(*q(0, -.125, .165)), q.X, unit(q.F * .3 + q.Z * -.95) * -1, unit(q.F * .95 + q.Z * .3)), (.26 * K, .19 * K, .020 * K), "tin", RT, .006 * K, 2)
    face(M, S, g3(*q(0, 0, .1105)), q.X, -q.F, .235 * K, .165 * K, "dark", lambda d: [d.raise_(np.abs(d.x - x * K) - .002 * K, .004, .001) for x in (-.06, 0, .06)], .001 * K, bone=RT, bev=.0003 * K)
    # price spikes in the trays
    for i, (x, f, t, p, sp) in enumerate(((-1.18, .10, "COD", "14.50", 4), (-.70, .06, "HAKE", "12", -6), (-.20, .16, "SQUID", "9.80", 8), (.30, .08, "BREAM", "16", -4), (1.20, .12, "CRAB", "7 EACH", 5))):
        z = zt(f) + .10
        run(M, [(x, f, z - .085), (x, f, z + .03)], .0022, "steel", 5)
        pan(M, S, x, f + .004, z + .085, .155, .105, "slate", lambda d, t=t, p=p: (d.text(t, 0, .024 * K, .028 * K, 0, "decal", .16), d.text(p, 0, -.020 * K, .034 * K, 0, "decal", .16), d.paint("thread", d.rim - .0015 * K, .5)), .004, bev=.001, step=.05, lip=.002, spin=sp, tilt=10, rear=True)
    # apron on its hook, coil of hose under the counter, crab pot
    for x in (-1.36, -1.20, 1.30):
        run(M, [(x, FB - .035, 1.40), (x, FB + .02, 1.385), (x, FB + .035, 1.41)], .0045, "steel", 6, .01)
    for i in range(4):
        R = .20 - .014 * (i % 2)
        run(M, [(-.75 + R * math.cos(a), -.05 + R * math.sin(a), .235 + .030 * i) for a in np.linspace(.2, 6.2, 22)], .014, "hoseg", 7)
    for i in range(3):
        fishbox(M, place((.35 + .02 * i, -.08, .212 + .165 * i), 3 * i - 2), ("blue_p", "orange_", "blue_p")[i], .62, .40, .165)


def tray_frame(x, f, z, yaw, tilt):
    q = place((x, f, z), yaw, -tilt, 0)
    return q


def icetray(M, S, q, w, l, h, seed, puddle=True):
    folded(M, q, w, l, .030, [(.022, 0), (.006, .008), (.002, h - .004), (-.012, h), (-.016, h - .004), (-.012, h - .003), (.003, h - .006), (.008, .010), (.024, .003)], "steel", floor=("first", "last"), n=3)
    if puddle:
        P = [(a * .82, b * .80 + .05 * l) for a, b in rounded(w * .82, l * .74, .07, 5)]
        prism(M, P, q.X, q.F, .002, q(0, 0, .0045), "melt", .0006)
        g = np.random.default_rng(seed + 20)
        for i in range(7):                                                    # last lumps of ice
            r = g.uniform(.010, .026)
            chunk(M, q(g.uniform(-.32, .32) * w, g.uniform(-.30, .34) * l, .004 + r * .5), (r * 2, r * 2, r * 1.3), "icelump", seed * 20 + i, cuts=1, planes=6, rough=.03)


def knife(M, q, L=.22):
    prism(M, [(0, -.004), (L * .92, .004), (L, .022), (L * .86, .036), (0, .034)], q.X, q.F, .0024, q(0, 0, .0024), "steel", .0008)
    box(M, (g3(*q(-.062, .015, .008)), q.X, q.F, q.Z), (.125 * K, .026 * K, .018 * K), "black_", RT, .005 * K, 2)


def fishbox(M, q, mat, w=.62, l=.40, h=.17):
    folded(M, q, w, l, .030, [(.030, 0), (.024, .004), (.012, h - .018), (-.004, h - .014), (-.004, h), (.012, h), (.020, h - .012), (.034, .012)], mat, floor=("first", "last"), n=3)
    for s in (-1, 1):
        for k in np.linspace(-.36, .36, 5):
            box(M, (g3(*q(k * w, s * (l / 2 - .012), h * .46)), q.X, q.F, q.Z), (.012 * K, .012 * K, h * .74 * K), mat, RT, .002 * K, 1)
        box(M, (g3(*q(s * (w / 2 - .010), 0, h * .62)), q.X, q.F, q.Z), (.010 * K, .13 * K, .036 * K), "dark", RT, .003 * K, 1)
        for k in (-.3, .3):
            box(M, (g3(*q(s * (w / 2 - .012), k * l, h * .46)), q.X, q.F, q.Z), (.012 * K, .012 * K, h * .74 * K), mat, RT, .002 * K, 1)


def woodcrate(M, q, w, l, h, seed, lost=()):
    g = np.random.default_rng(seed)
    for a in (-1, 1):
        for b in (-1, 1):
            box(M, (g3(*q(a * (w / 2 - .022), b * (l / 2 - .022), h / 2)), q.X, q.F, q.Z), (.026 * K, .026 * K, h * K), "wood_z", RT, .002 * K, 1)
    m = 3
    for i in range(m):
        z = h * (i + .5) / m
        for b in (-1, 1):
            if (i, b) not in lost:
                box(M, (g3(*q(0, b * (l / 2 - .004), z)), q.X, q.F, q.Z), (w * K, .009 * K, (h / m - .016) * K), "wood", RT, .002 * K, 1)
        for a in (-1, 1):
            box(M, (g3(*q(a * (w / 2 - .004), 0, z)), q.X, q.F, q.Z), (.009 * K, (l - .012) * K, (h / m - .016) * K), "wood_f", RT, .002 * K, 1)
    for i in range(5):
        box(M, (g3(*q((i - 2) * w * .19, 0, .006)), q.X, q.F, q.Z), (w * .165 * K, (l - .02) * K, .009 * K), "wood_f", RT, .002 * K, 1)


def awning(M, S):
    """Canvas over the rafters, let go and settled; the front right corner has torn off its rail."""
    nx, ny = 66, 44
    w, l = W + .30, 2.24
    keep = lambda u, v: not (((u + .62) / .20) ** 2 + ((v + .10) / .13) ** 2 < 1 + .3 * math.sin(u * 50) * math.sin(v * 41)) and not (v > .95 and math.sin(u * 2 * math.pi / .30) ** 2 * .10 > l / 2 - v + .02) and not (u > 1.46 and v > .62 and u + v * .4 > 1.78)
    P, F = sheet_grid(w, l, nx, ny, keep)
    a, b = np.array((FB - .12, 2.615)), np.array((1.34, 2.020))
    L = float(np.linalg.norm(b - a))
    pts, pins = [], []
    for i, (u, v) in enumerate(P):
        s = v + l / 2
        if s <= L:
            c = a + (b - a) * s / L
            z = c[1] + .020 + .02 * math.sin(u * 9)
            pts.append((u, c[0], z))
            if s < .06 or (s > L - .055 and u < .95 and int((u + 9) / .05) % 2 == 0):
                pins.append(i)
        else:
            k = s - L
            pts.append((u, b[0] + .02 + k * .25, b[1] + .02 - k * .95))
    bars = []
    for x in (-W / 2 - .03, 0, W / 2 + .03):                                  # rafters and rails it lies on
        o, e = np.array((x, a[0], a[1] - .06)), np.array((x, b[0], b[1] - .045))
        d = (e - o) / np.linalg.norm(e - o)
        q = basis(tuple((o + e) / 2), (1, 0, 0), tuple(d))
        bars.append(as_body(q, .07, float(np.linalg.norm(e - o)), .085))
    for f, z in ((FF + .06, 2.235),):
        bars.append(solid_box(0, f, z - .010, W + .24, .07, .085))
    bars.append(solid_box(0, 1.32, 1.965, W + .20, .044, .044))
    pts = drop_cloth(pts, F, bars, 46, pins=pins, stiff=2.2, weight=.6, gap=.008, seed=3, grip=30.0)
    cols = {"awn_a": [], "awn_b": []}
    for f in faced(pts, F):
        u = sum(P[v][0] for v in f) / 4
        cols["awn_a" if int((u + w / 2) / .30) % 2 == 0 else "awn_b"].append(f)
    for m, fs in cols.items():
        used = sorted({v for f in fs for v in f})
        k = {v: i for i, v in enumerate(used)}
        V = [g3(*pts[v]) for v in used]
        ff = [tuple(k[v] for v in f) for f in fs]
        M.add(V, ff, [[(P[v][0] * K, P[v][1] * K) for v in f] for f in fs], m, RT)
    # laces that hold it to the back beam
    for u in np.linspace(-W / 2 - .08, W / 2 + .08, 12):
        run(M, [(u, FB - .125, 2.64), (u + .01, FB - .14, 2.56), (u, FB - .06, 2.495), (u - .01, FB + .02, 2.50)], .0030, "cord_", 5, .02)


def scale_(M, S):
    b = "scale"
    x, f, z = SCALE
    run(M, [(x, f + .0, 2.21), (x, f, 2.17)], .005, "steel", 6, 0, b)
    run(M, [(x - .018 * math.sin(a), f, z + .155 + .018 * math.cos(a)) for a in np.linspace(0, 6.283, 13)], .0042, "steel", 6, 0, b, ends=(False, False))
    turnpart(M, [(0, -.045), (.118, -.045), (.126, -.036), (.126, .036), (.118, .044), (.112, .040)], (x, f, z), MUZZLE, "galv", 36, b, caps=(True, False))
    face(M, S, g3(x, f + .036, z), X_, Z_, .222 * K, .222 * K, "white_", dial, .001 * K, cut=.065 * K, bone=b, bev=.0002 * K, step=.05 * K)
    d_ = unit(X_ * math.sin(rad(8)) + Z_ * math.cos(rad(8)))
    box(M, (g3(x, f + .0385, z) + d_ * .030 * K, np.cross(d_, MUZZLE), d_, MUZZLE), (.0045 * K, .125 * K, .0012 * K), "red_", b, .0003 * K, 1)
    turnpart(M, [(0, .006), (.008, .005), (.009, 0)], (x, f + .037, z), MUZZLE, "steel", 12, b)
    run(M, [(x, f, z - .12), (x, f, z - .20)], .006, "steel", 7, 0, b)
    turnpart(M, [(.0, -.206), (.014, -.204), (.014, -.196), (0, -.194)], (x, f, z), Z_, "steel", 12, b)
    pz = z - .66
    for i in range(3):
        a = rad(120 * i + 25)
        chain(M, [(x, f, z - .205), (x + .165 * math.cos(a), f + .165 * math.sin(a), pz + .052)], .024, .0024, "steel", b, 4)
    turnpart(M, [(0, .001), (.10, .004), (.150, .026), (.172, .055), (.178, .057), (.176, .061), (.168, .058), (.146, .030), (.098, .008), (0, .005)], (x, f, pz), Z_, "steel", 36, b)


def dial(d):
    for i in range(50):
        a = rad(7.2 * i)
        r0 = .094 if i % 5 else .084
        d.paint("decal", d.path([(r0 * K * math.sin(a), r0 * K * math.cos(a)), (.101 * K * math.sin(a), .101 * K * math.cos(a))]) - (.0006 if i % 5 else .0012) * K)
    for i in range(10):
        a = rad(36 * i)
        d.text(str(i), .070 * K * math.sin(a), .070 * K * math.cos(a), .017 * K, 0, "decal", .16)
    d.text("10 KG", 0, -.035 * K, .013 * K, 0, "decal", .16)
    d.paint("rubber", d.rim - .006 * K, .8)
    d.stain(.02 * K, -.05 * K, .05 * K, .7)


def boards(M, S):
    # the price list hung from the beam, and an A-board that fell on the quay
    def prices(d):
        for i, (a, b_) in enumerate((("TODAY", ""), ("COD", "14.50"), ("HAKE", "12.00"), ("BREAM", "16.00"), ("SQUID", "9.80"), ("MUSSELS", "6.00"), ("CRAB", "SOLD OUT"))):
            y = (.235 - .078 * i) * K
            d.text(a, (-.13 if i else 0) * K, y, (.052 if i == 0 else .040) * K, 0, "decal", .15)
            if b_:
                d.text(b_, .145 * K, y, (.040 if i < 6 else .026) * K, 0, "decal", .15)
        d.paint("decal", d.path([(-.17 * K, .188 * K), (0, .182 * K), (.17 * K, .190 * K)]) - .002 * K, .8)
        for _ in range(3):                                                    # wiped with a sleeve
            a = d.rng.uniform(-.2, .2, 2) * K
            d.paint("tone", d.path([(a[0], a[1]), (a[0] + .1 * K, a[1] + .02 * K)]) - .03 * K, .5, .02 * K)
        d.m["tone"] = noise2(d, .25)
    x = -.88
    pan(M, S, x, FF + .115, 1.76, .60, .62, "slate", prices, .016, bev=.002, step=.2, spin=2.2, bone="board", rear=("wood", None))
    for a, b_ in (((-.315, -.325), (.315, -.325)), ((-.315, .325), (.315, .325)), ((-.315, -.325), (-.315, .325)), ((.315, -.325), (.315, .325))):
        r = rad(2.2)
        p = lambda v: (x + v[0] * math.cos(r) - v[1] * math.sin(r), FF + .125, 1.76 + v[0] * math.sin(r) + v[1] * math.cos(r))
        beam(M, p(a), p(b_), .032, .030, "wood" if a[1] == b_[1] else "wood_z", "box", bev=.003, up=MUZZLE, bone="board")
    for s in (-1, 1):
        run(M, [(x + s * .24, FF + .125, 2.08), (x + s * .20, FF + .11, 2.20)], .0028, "cord_", 5, 0, "board")
    q = place((-1.95, 1.28, .018), 24, 0, 2)
    for k in range(2):
        z = .035 * k
        qq = place(q(0, .03 * k, z), 24 + 5 * k, 0, 2 + 1.5 * k)
        box(M, (g3(*qq(0, 0, 0)), qq.X, qq.F, qq.Z), (.54 * K, .84 * K, .012 * K), "wood_f", RT, .003 * K, 1)
        for s in (-1, 1):
            box(M, (g3(*qq(s * .27, 0, 0)), qq.X, qq.F, qq.Z), (.036 * K, .90 * K, .024 * K), "wood_f", RT, .003 * K, 1)
            box(M, (g3(*qq(0, s * .42, 0)), qq.X, qq.F, qq.Z), (.52 * K, .036 * K, .022 * K), "wood", RT, .003 * K, 1)
    face(M, S, g3(*qq(0, 0, .0062)), qq.X, -qq.F, .505 * K, .80 * K, "slate", lambda d: (d.text("FISH", 0, .24 * K, .115 * K, 0, "decal", .17), d.text("+ CHIPS", 0, .09 * K, .085 * K, 0, "decal", .17), d.text("OPEN TILL", 0, -.08 * K, .055 * K, 0, "decal", .17), d.text("THE TIDE", 0, -.17 * K, .055 * K, 0, "decal", .17), d.paint("decal", np.abs(np.hypot(d.x / 1.8, d.y + .29 * K) - .045 * K) - .002 * K), d.paint("decal", d.path([(.080 * K, -.29 * K), (.12 * K, -.255 * K), (.12 * K, -.325 * K), (.080 * K, -.29 * K)]) - .002 * K)), .0015 * K, bone=RT, bev=.0004 * K, step=.2 * K)


def harbour(M, S):
    """What stands and lies round it."""
    g = np.random.default_rng(17)
    fishbox(M, place((1.98, .22, 0), 6), "orange_")
    fishbox(M, place((1.99, .21, .150), 1), "blue_p")
    fishbox(M, place((1.96, .23, .300), -7), "white_")
    fishbox(M, place((1.72, 1.42, .20), 38, 0, 96), "blue_p")
    woodcrate(M, place((-2.02, .10, 0), 4), .56, .40, .30, 3)
    woodcrate(M, place((-2.00, .12, .302), -9), .56, .40, .30, 4, lost=((2, 1),))
    woodcrate(M, place((-1.98, -.42, 0), 12), .56, .40, .30, 5)
    # heap of net over the crates, floats strung on it
    P, F, flat = crumpled(1.15, 1.05, 24, 22, (-2.00, .16), (.74, .74), .80, 21, .05, 15)
    P = drop_cloth(P, F, [solid_box(-2.00, .12, .455, .56, .40, .30, -9), solid_box(-1.98, -.42, .15, .56, .40, .30, 12), solid_box(-2.02, .10, .15, .56, .40, .30, 4)], 60, stiff=.5, weight=.5, gap=.012, floor=.010, seed=6)
    links = {(min(a, b), max(a, b)) for f in F for a, b in zip(f, f[1:] + f[:1])}
    netcords(M, links, P, .0030, "netc")
    for i in range(0, 25, 4):
        c = P[min(i, len(P) - 1)]
        turnpart(M, [(.006, -.032), (.024, -.022), (.029, 0), (.024, .022), (.006, .032)], (c[0], c[1], c[2] + .02), X_ + Z_ * .2 * (i % 3), "orange_", 14)
    # buoys, bucket, mooring rope, broken bulb string
    run(M, [(1.38, FF + .30, 1.98), (1.46, .90, 1.70), (1.47, .90, 1.52)], .0055, "cord_", 6, .05)
    for i, (z, m) in enumerate(((1.42, "orange_"), (1.18, "white_"))):
        turnpart(M, [(.012, -.135), (.045, -.125), (.090, -.06), (.100, 0), (.090, .06), (.045, .115), (.022, .125), (.022, .15), (.010, .152)], (1.47, .90 + .03 * i, z), Z_, m, 24)
    q = place((-1.30, .98, 0), 0)
    turnpart(M, [(0, .006), (.105, .006), (.108, 0), (.112, .006), (.146, .27), (.152, .274), (.152, .282), (.142, .280), (.108, .018), (0, .016)], q(0, 0, 0), Z_, "galv", 30)
    run(M, [q(-.148, 0, .268), q(-.13, .09, .18), q(0, .165, .135), q(.13, .09, .18), q(.148, 0, .268)], .0040, "steel", 6, .06)
    turnpart(M, [(0, .15), (.124, .15)], q(0, 0, 0), Z_, "melt", 26, caps=(False, False))
    for i in range(5):
        R = .235 - .035 * i if i < 3 else .20 - .03 * (i - 3)
        run(M, [(.62 + R * math.cos(a), 1.28 + R * math.sin(a), .017 + (.032 if i > 2 else 0)) for a in np.linspace(.3 * i, 6.2 + .3 * i, 26)], .016, "cord_", 8)
    run(M, [(.62 + .2, 1.28 + .12, .018), (1.02, 1.30, .017), (1.20, 1.10, .017), (1.10, .86, .017), (1.32, .74, .017)], .016, "cord_", 8, .12)
    wire = [(x, 1.24, 1.93 - .10 * (1 - ((x * 2 + 3) % 1.5 / .75 - 1) ** 2)) for x in np.linspace(-1.5, 1.5, 33)]
    run(M, wire, .0040, "black_", 5)
    for i in range(2, 33, 5):
        p = wire[i]
        turnpart(M, [(.012, 0), (.013, -.03), (.010, -.034)], p, Z_, "black_", 10)
        if i not in (12, 27):
            turnpart(M, [(.009, -.034), (.017, -.052), (.022, -.070), (.018, -.088), (0, -.096)], p, Z_, "bulbd", 14)
    # newspapers, feathers of the gulls that finished the stock, puddles on the ground
    for i, (x, f, a, t) in enumerate(((.05, .92, 18, "HARBOUR CLOSED"), (-.55, 1.42, -40, "LIGHTS OVER THE BAY"), (1.62, .62, 75, "TIDE TABLES"))):
        pan(M, S, x, f, .003 + .001 * i, .40, .29, "paper", lambda d, t=t: (d.text(t, 0, .105 * K, min(.036, .34 / len(t) / .86) * K, 0, "decal", .19), d.paint("rubber", d.box(-.09 * K, .01 * K, .16 * K, .11 * K), .5), [d.paint("decal", d.box((.10 if j < 9 else -.09) * K, (.060 - .012 * (j % 9) - (.0 if j < 9 else .10)) * K, .16 * K, .0030 * K), .55) for j in range(12)], d.groove(np.abs(d.x), .002 * K, .001, .3), d.stain(.1 * K, -.05 * K, .10 * K, .8)), .0010, "up", bev=.0002, step=.05, lip=.002, yaw=a)
    for x, f, rx, rf, sd in ((1.45, 1.02, .42, .24, 1), (-.30, .98, .30, .16, 2)):
        P = [(x + rx * math.cos(a) * (1 + .16 * math.sin(3 * a + sd) + .08 * math.sin(7 * a)), -(f + rf * math.sin(a) * (1 + .18 * math.sin(2 * a + sd)))) for a in np.linspace(0, 6.283, 44)[:-1]]
        prism(M, P, X_, Y_, .0014, (0, 0, .0002), "melt", .0005)
    for i in range(16):
        x, f = g.uniform(-1.5, 1.9), g.uniform(.75, 1.6)
        q = place((x, f, .004), g.uniform(0, 360), g.uniform(-8, 8))
        V = [g3(*q(a, b_, .006 * math.sin(math.pi * (a + .05) / .1))) for a, b_ in ((-.05, -.001), (-.02, -.008), (.03, -.009), (.055, 0), (.03, .008), (-.02, .008), (-.05, .001))]
        M.add(V, [[0, 1, 5, 6], [1, 2, 4, 5], [2, 3, 4]], [[(0, 0), (.02, 0), (.02, .02), (0, .02)]] * 2 + [[(0, 0), (.02, 0), (0, .02)]], "feather", RT)


def netcords(M, links, P, r, mat):
    V, F, uv = [], [], []
    for a, b in links:
        p, q = g3(*P[a]), g3(*P[b])
        d = unit(q - p)
        u = unit(np.cross(d, vec(.31, .77, .55)))
        w = np.cross(d, u)
        i = len(V)
        for c in (p, q):
            V += [c + (u * math.cos(k) + w * math.sin(k)) * r * K for k in (0, 2.094, 4.189)]
        for k in range(3):
            e = (k + 1) % 3
            F.append([i + k, i + e, i + 3 + e, i + 3 + k])
            uv.append([(k * .01, 0), (k * .01 + .01, 0), (k * .01 + .01, .02), (k * .01, .02)])
    M.add(V, F, uv, mat, RT)


def build_fish_stall():
    def canvas_(a, b):
        def make(G):
            def fn(N):
                n1, n2 = N.noise(5, 6, .62), N.noise(60, 5, .6)
                st = N.noise(1, 5, .6, N.coords((26, 3, 26), (0, 0, 0)), .5)
                col = N.mix(N.step(.30, .70, n1), a, b)
                col = N.mix(N.mul(N.step(.52, .70, st), .55), col, tuple(q * .45 for q in a))      # rain has washed dirt down it
                col = N.mix(N.mul(N.step(.60, .72, N.noise(13, 6, .7)), .6), col, (.10, .105, .070))   # mildew
                w = N.math("SINE", N.mul(N.xyz()[0], 1500))
                return dict(color=col, rough=.92, metal=0.0, height=N.add(N.mul(w, .00012), N.mul(n2, .0006)), round=0)
            return fn
        return make
    NATURE["awn_a"], NATURE["awn_b"] = canvas_((.560, .545, .490), (.470, .455, .400)), canvas_((.060, .150, .220), (.045, .115, .170))
    def signb(G):
        def fn(N):
            chip = N.step(.37, .47, N.noise(17, 7, .70))
            col = N.mix(N.noise(9, 4), (.028, .105, .175), (.018, .070, .120))
            col = N.mix(_Ch(N).decal, col, (.700, .670, .570))
            col = N.mix(chip, N.mix(N.noise(30, 5), (.250, .205, .150), (.130, .100, .072)), col)      # bare board where the paint let go
            return dict(color=col, metal=0.0, rough=N.add(.50, N.mul(N.noise(24, 4), .30)), height=N.mul(chip, .0006), round=.0006)
        return fn
    NATURE["signb"] = signb
    NATURE["melt"] = lambda G: lambda N: dict(color=N.mix(N.noise(8, 3), (.050, .056, .054), (.085, .092, .088)), rough=.05, metal=0.0, height=N.mul(N.noise(9, 2), .0003), round=0)
    NATURE["icelump"] = lambda G: lambda N: dict(color=N.mix(N.noise(20, 3), (.50, .58, .62), (.70, .76, .79)), rough=N.add(.06, N.mul(N.noise(30, 3), .24)), metal=0.0, height=N.mul(N.noise(40, 3), .0012), round=0)
    NATURE["feather"] = lambda G: lambda N: dict(color=N.mix(N.step(.45, .55, N.noise(9, 2)), (.62, .62, .60), (.30, .31, .32)), rough=.8, metal=0.0, height=0.0, round=0)
    paints = {"white_": ((.58, .58, .55), (.47, .47, .44)), "black_": ((.030, .030, .032), (.020, .020, .022)), "red_": ((.44, .035, .026), (.34, .026, .020)), "orange_": ((.62, .17, .025), (.50, .13, .018)), "blue_p": ((.040, .140, .290), (.030, .108, .225)), "galv": ((.40, .42, .43), (.31, .33, .34)), "tin": ((.075, .125, .090), (.056, .095, .068)),
              "leather_": ((.115, .070, .038), (.085, .050, .028)), "cord_": ((.44, .37, .23), (.35, .29, .17)), "netc": ((.055, .180, .130), (.042, .140, .100)), "hoseg": ((.045, .130, .060), (.034, .098, .046)), "bulbd": ((.55, .52, .42), (.46, .43, .34))}
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("scale", RT, (SCALE[0], SCALE[1], 2.21), (SCALE[0], SCALE[1], 1.7)), ("board", RT, (-.88, FF + .12, 2.20), (-.88, FF + .12, 1.8))]
    return build_place("Fish Stall", 2.15, {"stall_frame": lambda M, S: (frame(M, S), counter(M, S)), "stall_awning": awning, "stall_things": lambda M, S: (scale_(M, S), boards(M, S), harbour(M, S))}, bones, res=1250, use=("wood", "wood_z", "wood_f", "rusty", "paper", "awn_a", "awn_b", "melt", "icelump", "feather", "signb"), paints=paints,
                       walls=dict(slate=((.045, .052, .050), (.034, .040, .038), (.62, .62, .58))), woodc=((.255, .215, .165), (.360, .310, .240), (.130, .105, .078)), second=((.050, .120, .185), (.038, .092, .145)), mark=(.040, .040, .042), wear=.012, dusty=.25, grime=.9)


if __name__ == "__main__":
    finish(build_fish_stall(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
