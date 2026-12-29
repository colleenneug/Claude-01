# needs: home
# needs: household
# ============================================================================
#  BATH  (id: bath)   built-in tub in a tiled platform, 2.8 m by 1.6 m
#  Still half full. The shower curtain has come down with its rail and lies
#  half across the tub, a towel hangs over the front edge, bottles and a duck
#  stand on the tiles. The front is the side you step in from. Bone: root
# ============================================================================
ID = "bath"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, H = 2.80, 1.60, .500                                                    # platform
TX0, TX1, TF0, TF1 = -1.0, .90, -.50, .50                                     # the opening the tub hangs in
TC = ((TX0 + TX1) / 2, (TF0 + TF1) / 2)
TW, TL = TX1 - TX0, TF1 - TF0
Q = .10                                                                       # tile


def tiles(border=None, wet=()):
    """Square glazed tiles, one row in blue-green, grout darker where water stands."""
    def art(d):
        tilework(d, Q, Q, .0045, .012, 0)
        if border is not None:
            d.paint("accent", np.maximum(np.abs(d.y - border * K) - (Q / 2 - .0035) * K, -d.rim + .001 * K), .95, .0012)
        n_ = noise2(d, .35, 5)
        for x, y, r in wet:
            d.paint("stain", np.hypot(d.x - x * K, d.y - y * K) - r * K * (.8 + .4 * n_), .5, .06 * K)
        weep(d, "stain", [(d.rng.uniform(-.5, .5) * d.w / K, d.t / K / 2) for _ in range(4)], (.10, .35), (.006, .02), .35)
    return art


def platform(M, S):
    t = .012
    # deck: four fields of whole tiles round the opening
    for (x0, x1, f0, f1), wet in (((-W / 2, W / 2, TF1, D / 2), ((-.4, 0, .10), (.7, .05, .08))), ((-W / 2, W / 2, -D / 2, TF0), ((.4, 0, .14),)), ((-W / 2, TX0, TF0, TF1), ()), ((TX1, W / 2, TF0, TF1), ((0, .1, .12),))):
        pan(M, S, (x0 + x1) / 2, (f0 + f1) / 2, H - t, x1 - x0, f1 - f0, "tile", tiles(None, wet), t, "up", bev=.0025, step=.4, lip=.004)
    # sides
    for x, f, w, look in ((0, D / 2, W, "front"), (0, -D / 2, W, "back"), (W / 2, 0, D, "right"), (-W / 2, 0, D, "left")):
        pan(M, S, x, f, H / 2 - t / 2, w - .004, H - t - .002, "tile", tiles(.10 + t / 2, ()), t, look, bev=.0025, step=.4, lip=.004, off=-t)
    # glazed corner strips
    for x, f, l, a in ((0, D / 2 - .004, W, "x"), (0, -D / 2 + .004, W, "x"), (W / 2 - .004, 0, D, "f"), (-W / 2 + .004, 0, D, "f")):
        cube(M, x, f, H - .004, l if a == "x" else .012, l if a == "f" else .012, .012, "porcelain", .004, 3)
    for x in (-1, 1):
        for f in (-1, 1):
            cube(M, x * (W / 2 - .004), f * (D / 2 - .004), H / 2, .012, .012, H - .01, "porcelain", .004, 3)
    # inspection panel in the front, its two quarter-turn knobs
    pan(M, S, .90, D / 2 - .001, .20, .397, .297, "tile", lambda d: (tilework(d, Q, Q, .0045, .02, 0), d.groove(np.abs(d.rim), .004 * K, .002, 1.0)), .006, "front", bev=.001, step=.3, lip=.003)
    for s in (-1, 1):
        turnpart(M, [(.014, 0), (.014, .006), (.011, .009), (0, .009)], (.90 + s * .15, D / 2 + .004, .20), MUZZLE, "chrome", 20)


def tubbody(M, S):
    q = place((*TC, H))
    w, l = TW + .070, TL + .070
    rim = [(w, l, .085, -.004), (w, l, .085, .006), (w - .004, l - .004, .084, .011), (w - .012, l - .012, .082, .0135), (w - .100, l - .100, .150, .0140), (w - .125, l - .125, .175, .0125), (w - .142, l - .142, .190, .0070)]
    tub(M, q, rim + hollow(w - .150, l - .150, .200, -.002, .400, 1.22, .50, .17, 13, .34, fx=.05), "porcelain", n=12)
    plughole(M, sub(q, .52, 0, -.4005), .030)
    turnpart(M, [(0, 0), (.032, 0), (.034, .003), (.034, .008), (.030, .012), (0, .013)], q(.868, 0, -.085), -X_ + Z_ * .12, "chrome", 28)
    # taps on the back edge: spout, two handles, hand shower in its cradle with the hose looped on the tiles
    b = sub(q, .20, -.655, 0)
    turnpart(M, [(.030, 0), (.030, .004), (.022, .009), (.020, .020)], b(0, 0, 0), b.Z, "chrome", 28)
    R = []
    for k in np.linspace(0, 1, 15):
        a = k * 1.9
        y, z = .195 * k + .012 * math.sin(a), .012 + .088 * math.sin(min(a, 1.45)) - .028 * max(0, k - .7) / .3
        tl = rad(82 - 128 * min(1, k * 1.15))
        R.append([np.array(g3(*b(u, y - v * math.sin(tl), z + v * math.cos(tl)))) for u, v in rounded(.038 + .008 * k, .034 - .016 * k, .010 - .004 * k, 4)])
    grid_tube(M, R, "chrome", RT)
    for s, m in ((-1, "pl_red"), (1, "pl_blue")):
        c = sub(b, s * .125, 0, 0, s * 24)
        turnpart(M, [(.028, 0), (.028, .004), (.019, .009), (.017, .030), (.020, .034), (.020, .050), (.016, .056), (0, .058)], c(0, 0, 0), c.Z, "chrome", 28)
        turnpart(M, [(.0065, 0), (.006, .001), (0, .0012)], c(0, 0, .0578), c.Z, m, 14, wear=False)
        for a in (0, 90, 180, 270):
            e = sub(c, 0, 0, .043, a + 20)
            turnpart(M, [(.0065, .015), (.0060, .034), (.0085, .040), (.0085, .046), (.006, .049), (0, .0495)], e(0, 0, 0), e.X, "chrome", 12)
    h = sub(b, .33, .0, 0, 14)
    turnpart(M, [(.024, 0), (.024, .004), (.017, .008), (.017, .030), (.020, .034), (.014, .036)], h(0, 0, 0), h.Z, "chrome", 24, caps=(True, True))
    P = [(0, 0, .030), (0, .004, .060), (-.030, .030, .083), (-.085, .070, .085), (-.110, .088, .078)]
    grid_tube(M, rings_along(fillet([g3(*h(*p)) for p in P], .03 * K), lambda i: [(.0105 * K * math.cos(t), .0105 * K * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]), "chrome", RT)
    hd = unit(vec(*(np.array(g3(*h(-.110, .088, .02))) - np.array(g3(*h(-.095, .078, .078))))))
    turnpart(M, [(0, -.020), (.016, -.018), (.034, -.006), (.036, .002), (.034, .006), (0, .006)], h(-.112, .090, .078), hd, "chrome", 28)
    turnpart(M, [(.029, .0062), (.028, .0072), (0, .0074)], h(-.112, .090, .078), hd, "pl_grey", 24, wear=False)
    run(M, [h(0, 0, .006), h(.05, -.02, .010)] + [h(.09 + .075 * math.sin(a), .0 - .055 * math.cos(a) + .01 * a, .010 + .0045 * a) for a in np.linspace(.2, 8.6, 34)] + [h(.05, .06, .012)], .0075, "chrome", 9)


def body_of_platform():
    """What cloth lands on: the deck with a hole in it, and the tub's walls and floor."""
    bod = [solid_box(0, (TF1 + D / 2) / 2 - .012, H / 2, W, D / 2 - TF1 + .050, H + .026), solid_box(0, (TF0 - D / 2) / 2 + .012, H / 2, W, D / 2 + TF0 + .050, H + .026),
           solid_box((TX1 + W / 2) / 2 - .012, 0, H / 2, W / 2 - TX1 + .050, D, H + .026), solid_box((TX0 - W / 2) / 2 + .012, 0, H / 2, W / 2 + TX0 + .050, D, H + .026), solid_box(TC[0], 0, .05, TW, TL, .12)]
    return bod


def curtain(M, S):
    """Down with its rail: still on its rings, spread in long folds over half the tub and over the front edge."""
    a, b = np.array((-.98, -.66, H + .030)), np.array((.46, .76, H + .030))
    run(M, [tuple(a), tuple(b)], .0125, "chrome", 16)
    d = (b - a) / np.linalg.norm(b - a)
    for p, s in ((a, -1), (b, 1)):
        turnpart(M, [(.0125, 0), (.026, .001), (.028, .005), (.028, .010), (.0, .012)], tuple(p), vec(d[0], -d[1], d[2]) * s, "chrome", 24)
    n = np.array((-d[1], d[0], 0))                                            # away from the rail, toward the front left
    w, l, nx, ny = 1.92, 1.30, 112, 44
    rings, t0, t1 = 13, .50, 1.50                                             # hooks along this stretch of the rail
    P, F = sheet_grid(w, l, nx, ny)
    g = np.random.default_rng(11)
    out = []
    for u, v in P:
        k, c = v / l + .5, u / w + .5
        ph = 2 * math.pi * c * (rings - 1)
        t = t0 + (t1 - t0) * c
        spread = 1 + .55 * k                                                  # the hem opens like a fan
        x = a + d * ((t0 + t1) / 2 + (t - (t0 + t1) / 2) * spread) + n * (k * l * .93 - .010)
        z = .030 * math.cos(ph) * (1 - .3 * k) + .014 * math.sin(ph * .37 + 5 * k) * k
        out.append((x[0] + d[0] * .010 * math.sin(ph + 4 * k), x[1] + d[1] * .010 * math.sin(ph + 4 * k), H + .012 + z + .10 * math.sin(k * math.pi * .5) + g.normal(0, .0008)))
    top_ = [i for i, p in enumerate(P) if abs(p[1] + l / 2) < 1e-6]
    pins = [top_[round(j * nx / (rings - 1))] for j in range(rings)]
    water = solid_box(TC[0], 0, .13, TW, TL, .27)
    P2 = drop_cloth(out, F, [*body_of_platform(), water], 70, pins=pins, stiff=.5, weight=.30, gap=.006, floor=0.0, seed=3, grip=8.0)
    P2 = iron(P2, F, 40)
    for m, keep in (("curtain", lambda v: not (.80 < v < .93 or .955 < v < .975)), ("curtain2", lambda v: .80 < v < .93 or .955 < v < .975)):
        part = [f for f in F if keep(sum(P[i][1] for i in f) / 4 / l + .5)]
        use = sorted({k for f in part for k in f})
        ix = {k: i for i, k in enumerate(use)}
        cloth_part(M, [P2[k] for k in use], [tuple(ix[k] for k in f) for f in part], [P[k] for k in use], m, .0024)
    for k in pins:                                                            # rings on the rail, each through its hole in the hem
        p = np.array(P2[k])
        t = float((p - a) @ d)
        q = basis(tuple(a + d * t + (0, 0, -.006)), (0, 0, 1), tuple(n))
        run(M, [q(.0215 * math.cos(x), .0215 * math.sin(x), .003 * math.sin(x * .5)) for x in np.linspace(0, 6.2832, 21)], .0022, "chrome", 6, ends=(False, False))


def things(M, S):
    # towel over the front edge: outside down to the hem, inside into the tub
    f0 = TF1 - .022
    draped(M, [(f0 - .075, H - .20), (f0 - .058, H - .08), (f0 - .030, H + .006), (f0 + .012, H + .024), (f0 + .10, H + .022), (D / 2 - .03, H + .020), (D / 2 + .016, H + .004), (D / 2 + .022, H - .08), (D / 2 + .024, H - .30)], ((f0 + D / 2) / 2, .30), .98 - .30, .46, ("towel", "towel2"), .010, 7, .02, .007, 40, 54, ((.80, .84), (.86, .88), (.04, .07)), .0, 1.6)
    # bottles, a duck, a sponge, a razor and a candle that was never lit
    z = H + .0005
    bottle(M, (-1.24, -.62, z), .034, .165, "pl_mint", "pl_white", .30), bottle(M, (-1.15, -.67, z), .030, .150, "pl_yellow", "pl_black", .30)
    bottle(M, (-1.27, -.40, z + .033), .033, .165, "pl_blue", "pl_white", .30, yaw=35, pitch=0, roll=90)
    duck(M, sub(place((1.17, .34, z)), 0, 0, 0, -28))
    turnpart(M, [(0, 0), (.034, 0), (.036, .003), (.036, .055), (.034, .057), (.031, .050), (0, .046)], (1.23, -.42, z), Z_, "soap", 26)
    run(M, [(1.23, -.42, z + .045), (1.232, -.42, z + .058)], .0014, "pl_black", 6)
    d = sub(place((1.18, -.05, z)), 0, 0, 0, 20)
    tub(M, d, [(.098, .066, .028, 0), (.108, .074, .032, .003), (.126, .090, .040, .017), (.128, .092, .041, .0185), (.125, .089, .040, .0195), (.118, .082, .036, .017), (.100, .066, .028, .0065), (.070, .040, .016, .0055)], "porcelain", n=6)
    tub(M, sub(d, .003, .001, .0065, 14, 2), [(.052, .028, .013, 0), (.066, .040, .018, .004), (.070, .043, .020, .011), (.064, .038, .018, .018), (.044, .022, .010, .0215)], "soap", n=6, under=True)
    # the water, and what floats in it
    zq = H - .215
    q = place((TC[0], 0, zq))
    ring = lambda k, dz=0: [np.array(g3(*q(a + .016 * k, b, dz))) for a, b in rounded(1.76 * k, .88 * k, .26 * k, 10)]
    S.panes.append(([r + r[:1] for r in (ring(.005), ring(.35, .0015), ring(.7, -.001), ring(.985))], RT))


def duck(M, q):
    st = [(-.050, .034, .010, .012), (-.040, .036, .026, .022), (-.018, .034, .036, .030), (.010, .032, .038, .031), (.032, .034, .030, .026), (.044, .036, .014, .014)]
    R = [[np.array(g3(*q(w * math.cos(t), y, z - .004 + h * math.sin(t) * (1 if math.sin(t) > 0 else .95)))) for t in np.linspace(0, 2 * math.pi, 21)[:-1]] for y, z, w, h in st]
    grid_tube(M, R, "pl_yellow", RT)
    turnpart(M, [(0, -.024), (.012, -.021), (.022, -.010), (.024, .002), (.020, .014), (.010, .022), (0, .024)], q(0, .026, .080), q.Z, "pl_yellow", 20, wear=False)
    bx(M, q, 0, .052, .077, .018, .018, .006, "orange_", .0026, 2)
    for s in (-1, 1):
        turnpart(M, [(0, -.0035), (.0035, 0), (0, .0035)], q(s * .0135, .042, .086), q.F, "pl_black", 10, wear=False)


def build_bath():
    tinted("orange_", (.62, .20, .02), (.56, .17, .02), .35, 9, .0001)
    return build_place("Bath", 1.70, {"bath_tiles": platform, "bath_tub": lambda M, S: (tubbody(M, S), curtain(M, S), things(M, S))}, res=1250, use=("tile", "porcelain", "chrome", "soap", "orange_", *PLASTIC), paints=daily(), glass=((.30, .46, .48), .30, .03),
                       cloths=dict(curtain=((.560, .560, .520), (.660, .660, .620)), curtain2=((.055, .200, .210), (.085, .270, .280)), towel=((.440, .160, .090), (.560, .230, .140)), towel2=((.560, .520, .440), (.660, .620, .540))), weaves=dict(curtain=0, curtain2=0, towel=520, towel2=520),
                       tilec=((.52, .545, .53), (.60, .62, .60)), grout=(.24, .23, .20), accent=((.050, .190, .200), (.035, .150, .160)), mark=(.05, .05, .055), wear=.004, dusty=.05, dustcol=(.45, .42, .37), dirt=(.13, .115, .09))


if __name__ == "__main__":
    finish(build_bath(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
