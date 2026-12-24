# ============================================================================
#  FLOODED LOWER DECK  (id: sump_deck)   under the Pit, 8 m wide
#  Knee-deep black water over grated floor plates, two big pumps to hide
#  behind, one drowned and one still trying; rusty mains on the back wall,
#  joints that spit and drip, emergency beacons, a catwalk with steps down.
#  Bones: root, beacon_1..3 (turn), fan (pump motor), wheel (stop valve)
# ============================================================================
# needs: cars
# needs: stone
ID = "sump_deck"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
WATER, WALK, ROOF = .52, 1.12, 3.95
BACK_ = -2.75
DRIPS = [(-2.95, -1.55), (.35, -2.05), (2.25, 1.85), (-.75, .35), (3.25, -1.0), (-3.2, 1.9)]        # where it comes down
POUR = (-.62, -2.02)


def grate(M, p, w, l, yaw=0, pitch=0, roll=0, mat="rusty", gap=.085, h=.040, bent=0.0):
    """Walkway plate of upright bars you can see through."""
    q = place(p, yaw, pitch, roll)
    B = lambda x0, f0, x1, f1, t, z0, z1: grid_tube(M, [[g3(*q(x + a * t / 2 * (f0 != f1), f + a * t / 2 * (f0 == f1), z + bent * math.sin(math.pi * ((f / l) + .5)))) for a, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for x, f in ((x0, f0), ((x0 + x1) / 2, (f0 + f1) / 2), (x1, f1))], mat, RT)
    n = int((w - .02) / gap)
    for i in range(1, n):
        x = -w / 2 + w * i / n
        B(x, -l / 2 + .01, x, l / 2 - .01, .007, -h, 0)
    for i in range(int(l / .22)):
        f = -l / 2 + .11 + .22 * i
        B(-w / 2 + .01, f, w / 2 - .01, f, .008, -.012, .002)
    for s in (-1, 1):
        B(s * (w / 2 - .006), -l / 2, s * (w / 2 - .006), l / 2, .012, -h - .006, .003)
        B(-w / 2, s * (l / 2 - .006), w / 2, s * (l / 2 - .006), .012, -h - .006, .003)


def main_(M, pts, r, mat, bend=.0, joints=(), seg=22, bone=RT):
    """Big pipe with flanged joints at the given shares of its length."""
    run(M, pts, r, mat, seg, bend, bone)
    P = [np.array(p, float) for p in pts]
    for k, t in joints:
        a, b = P[k], P[k + 1]
        flange(M, tuple(a + (b - a) * t), vec3_(b - a), r, mat, .07, 10, bone, seg=seg)


def vec3_(v):
    v = np.asarray(v, float)
    return unit(vec(v[0], -v[1], v[2]))


def valve(M, p, ax, r, bone=RT, mat="red_", spokes=5):
    """Hand wheel on its spindle."""
    ax = unit(ax)
    a = unit(np.cross(ax, Z_ if abs(ax[2]) < .8 else X_))
    b = np.cross(ax, a)
    c = g3(*p)
    P = [c + (a * math.cos(t) + b * math.sin(t)) * r * K for t in np.linspace(0, 2 * math.pi, 29)]
    grid_tube(M, rings_along(P, lambda i: [(.014 * K * math.cos(q), .014 * K * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 9)[:-1]]), mat, bone, (False, False))
    for i in range(spokes):
        t = 2 * math.pi * i / spokes
        d = a * math.cos(t) + b * math.sin(t)
        q = c + d * r * K
        o = c - ax * .02 * K
        run(M, [(o[0] / K, -o[1] / K, o[2] / K), (q[0] / K, -q[1] / K, q[2] / K)], .009, mat, 7, bone=bone)
    turnpart(M, [(0, -.12), (.018, -.12), (.018, -.04), (.035, -.03), (.035, .02), (.015, .035), (0, .035)], p, ax, "steel", 14, bone, caps=(False, False))


def motor(M, p, ax, r, L, mat, bone="fan", box_at=None):
    """Electric motor: finned drum, end shields, cowl with its fan."""
    ax = unit(ax)
    a = unit(np.cross(ax, Z_ if abs(ax[2]) < .8 else MUZZLE))
    b = np.cross(ax, a)
    turnpart(M, [(0, 0), (r * .55, 0), (r * .62, .03), (r * .98, .05), (r * 1.0, .07), (r * 1.0, .11), (r * .90, .12), (r * .90, L - .30), (r, L - .29), (r, L - .24), (r * .98, L - .22), (r * 1.02, L - .20), (r * 1.02, L - .03), (r * .92, L), (r * .84, L), (r * .84, L - .02)], p, ax, mat, 36, caps=(False, False))
    n = 40
    o = g3(*p)
    for i in range(n):
        t = 2 * math.pi * i / n
        d, e = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
        box(M, (o + (ax * (L - .18) / 2 + d * r * .955) * K, d, e, ax), (r * .13 * K, .008 * K, (L - .42) * K), mat, RT, .002 * K, 1)
    for k in range(5):
        t = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * math.pi, 29)]
        rr = r * (.16 + .15 * k)
        c = o + ax * (L - .015) * K
        grid_tube(M, rings_along([c + (a * x + b * y) * rr * K for x, y in t], lambda i: [(.006 * K, 0), (0, .006 * K), (-.006 * K, 0), (0, -.006 * K)]), "steel", RT, (False, False))
    for k in range(6):
        t = rad(60 * k + 15)
        d = a * math.cos(t) + b * math.sin(t)
        c = o + ax * (L - .015) * K
        box(M, (c + d * r * .44 * K, d, np.cross(ax, d), ax), (r * .84 * K, .010 * K, .008 * K), "steel", RT, .002 * K, 1)
    for k in range(7):
        t = 2 * math.pi * k / 7
        d = a * math.cos(t) + b * math.sin(t)
        e = np.cross(ax, d)
        c = o + ax * (L - .10) * K
        grid_tube(M, [[c + (d * u + (e * v * w + ax * v * w * .6 + ax * h)) * K for v, h in ((-1, 0), (1, 0), (1, .008), (-1, .008))] for u, w in ((r * .12, .03), (r * .45, .05), (r * .78, .055))], "steel", bone)
    turnpart(M, [(0, 0), (r * .15, 0), (r * .15, .06), (0, .07)], tuple(np.array(p) + np.array((ax[0], -ax[1], ax[2])) * (L - .13)), ax, "steel", 14, bone)


def pump_flat(M, S):
    """The horizontal one, still running: spiral casing, bearing frame, coupling guard and motor in a row."""
    y, z = .55, 1.18
    cube(M, 1.55, y, .36, 2.75, 1.12, .76, "concrete", .03, 2)
    pan(M, S, 1.55, y + .562, .60, 2.72, .24, "yellow_", lambda d: (hazard(d, -np.ones_like(d.x), .26), flake(d, .45, .25, streaks=9), d.scrapes(10)), .008, "front", bev=.002)
    for f in (-.30, .30):
        beam(M, (.25, y + f, .80), (2.85, y + f, .80), .12, .12, "gun", "I", up=Z_)
    for x in (.35, 1.35, 1.9, 2.7):
        cube(M, x, y, .885, .12, .74, .05, "gun", .008)
    # spiral casing
    xv = .52
    ang = np.linspace(rad(-70), rad(275), 34)
    P = [(xv, y + (.40 + .055 * k) * math.cos(a), z + (.40 + .055 * k) * math.sin(a)) for k, a in zip(np.linspace(0, 1, 34), ang)]
    run(M, P, lambda t: .095 + .125 * t, "teal_", 20)
    turnpart(M, [(0, -.17), (.30, -.17), (.37, -.14), (.44, -.10), (.44, .10), (.37, .14), (.30, .17), (.30, .21), (0, .21)], (xv, y, z), X_, "teal_", 36, caps=(False, False))
    for i in range(14):
        a = 2 * math.pi * i / 14
        turnpart(M, [(.018, 0), (.018, .016), (0, .02)], (xv + .165, y + .335 * math.cos(a), z + .335 * math.sin(a)), X_, "steel", 6, caps=(False, False))
    # outlet, up and back into the main
    main_(M, [(xv, y - .52, z - .05), (xv, y - .52, 2.10), (xv, y - .52, 2.62), (xv, BACK_ + .62, 2.62)], .20, "teal_", .30, ((0, .28), (0, .55), (1, .0), (2, .55)), 22)
    valve(M, (xv + .36, y - .52, 1.78), X_, .19, "wheel")
    turnpart(M, [(0, -.20), (.10, -.20), (.12, -.16), (.12, .10), (.16, .12), (.16, .17), (.05, .19), (0, .19)], (xv + .18, y - .52, 1.78), X_, "teal_", 20, caps=(False, False))
    # suction pipe, bent down into the water in front of the plinth's end
    main_(M, [(xv - .20, y, z), (xv - .80, y, z), (xv - .80, y, .10)], .17, "rusty", .26, ((0, .10), (0, .52)), 22)
    # shaft line
    run(M, [(xv + .2, y, z), (1.75, y, z)], .040, "steel", 14)
    turnpart(M, [(0, 0), (.13, 0), (.16, .02), (.16, .08), (.12, .10), (.12, .28), (.16, .30), (.16, .36), (.13, .38), (0, .38)], (.92, y, z), X_, "blue", 26, caps=(False, False))
    cube(M, 1.11, y, .98, .24, .22, .22, "blue", .03, 2)
    turnpart(M, [(.02, 0), (.028, .01), (.028, .05), (0, .055)], (1.11, y, z + .12), Z_, "brass_", 12, caps=(False, False))
    R = []                                                                    # guard over the coupling
    for x in (1.36, 1.38, 1.70, 1.72):
        w = .195 if x in (1.38, 1.70) else .185
        R.append([g3(x, y + w * math.sin(a), z + w * math.cos(a)) if abs(a) < 1.7 else g3(x, y + w * np.sign(a), .92) for a in np.linspace(-1.8, 1.8, 15)])
    grid_tube(M, R, "yellow_", RT)
    motor(M, (1.80, y, z), X_, .33, 1.02, "blue")
    cube(M, 2.22, y, .92, .62, .56, .08, "blue", .012)
    cube(M, 2.20, y + .02, z + .40, .30, .26, .18, "blue", .02, 2)
    run(M, [(2.20, y - .11, z + .42), (2.20, y - .30, z + .44), (2.20, y - .75, 2.4), (2.25, BACK_ + .5, 3.40)], .022, "hose", 10, .15)
    pan(M, S, 2.28, y + .335, z + .02, .20, .13, "steel", lambda d: (d.text("P-02", 0, .03 * K, .035 * K, 0, "cut"), [d.paint("cut", d.box(0, (-.005 - .018 * i) * K, .15 * K, .004 * K), .8) for i in range(3)]), .004, "front", bev=.001)


def pump_tall(M, S):
    """The vertical one, drowned: motor on a lantern frame."""
    x, f = -2.05, .85
    cube(M, x, f, .22, 1.10, 1.10, .46, "concrete", .03, 2)
    ang = np.linspace(rad(-20), rad(320), 32)
    run(M, [(x + (.36 + .05 * k) * math.cos(a), f + (.36 + .05 * k) * math.sin(a), .74) for k, a in zip(np.linspace(0, 1, 32), ang)], lambda t: .09 + .11 * t, "rust_", 18)
    turnpart(M, [(0, .46), (.34, .46), (.36, .50), (.36, .90), (.30, .96), (.24, .98), (.24, 1.04), (0, 1.04)], (x, f, 0), Z_, "rust_", 32, caps=(False, False))
    turnpart(M, [(.0, 1.02), (.33, 1.02), (.34, 1.03), (.34, 1.07), (0, 1.07)], (x, f, 0), Z_, "rust_", 32, caps=(False, False))
    for i in range(4):
        a = rad(45 + 90 * i)
        cube(M, x + .27 * math.cos(a), f + .27 * math.sin(a), 1.28, .07, .10, .46, "rust_", .010, yaw=45 + 90 * i)
    run(M, [(x, f, 1.0), (x, f, 1.55)], .035, "steel", 12)
    turnpart(M, [(0, 0), (.09, 0), (.095, .01), (.095, .10), (.09, .11), (0, .11)], (x, f, 1.23), Z_, "steel", 18, caps=(False, False))
    turnpart(M, [(0, 1.48), (.37, 1.48), (.38, 1.49), (.38, 1.53), (0, 1.53)], (x, f, 0), Z_, "rust_", 32, caps=(False, False))
    for i in range(10):
        a = 2 * math.pi * i / 10
        bolts_on(M, [(x + .345 * math.cos(a), f + .345 * math.sin(a), 1.53)], Z_, .016, .016)
    motor(M, (x, f, 1.53), Z_, .35, .98, "blue", RT)
    cube(M, x + .40, f, 1.95, .18, .28, .32, "blue", .02, 2)
    run(M, [(x + .42, f, 1.80), (x + .46, f - .1, 1.45), (x + .62, f - .35, 1.05), (x + .75, f - .5, .45)], .022, "hose", 10, .15)
    main_(M, [(x - .05, f - .42, .74), (x - .05, f - 1.05, .74), (x - .05, f - 1.05, 2.45), (x - .05, BACK_ + .30, 2.45)], .17, "rust_", .24, ((0, .75), (1, .35), (1, .80), (2, .5)), 20)
    pan(M, S, x, f + .558, .30, .90, .26, "yellow_", lambda d: (hazard(d, -np.ones_like(d.x), .26), flake(d, .6, .2, streaks=4)), .008, "front", bev=.002)
    tag = lambda d: (d.text("OUT OF", 0, .035 * K, .034 * K, 0, "cut"), d.text("ORDER", 0, -.025 * K, .034 * K, 0, "cut"))
    pan(M, S, x + .02, f + .37, 1.98, .24, .16, "yellow_", tag, .004, "front", bev=.001, spin=-7)


def shell_(M, S):
    """Tank floor, its curb, the steel wall above it, portal frames and what hangs on them."""
    pan(M, S, 0, 0, -.12, 8.0, 5.7, "gun", lambda d: (tread(d), d.stain(.8 * K, .5 * K, 1.4 * K, .9), d.stain(-1.6 * K, -.8 * K, 1.2 * K, .9)), .10, "up", bev=.01)
    for i in range(6):                                                        # grated floor plates, some of them gone
        for j in range(4):
            x, f = -3.32 + 1.33 * i, -1.85 + 1.18 * j
            if (i, j) in ((4, 3),):
                continue
            if (i, j) == (2, 2):                                              # one stands on edge in the hole it left
                grate(M, (x + .1, f + .1, .42), 1.30, 1.15, 12, 34, 8, bent=.03)
                continue
            grate(M, (x, f, .10), 1.31, 1.16)
    for i in range(7):
        beam(M, (-3.98 + 1.33 * i, -2.5, .0), (-3.98 + 1.33 * i, 2.85, .0), .08, .11, "rusty", "I", up=Z_)
    # back wall
    def curb(d):
        shutter(d, [("x", -.44 + .22 * k * 1.0) for k in range(5)], (1.0, .5), 5, 6)
        g = d.rng.uniform
        n = noise2(d, .5, 4)
        lvl = (WATER - .575) * K
        d.paint("glow", d.y - lvl - (.10 + .16 * n) * K, 1.0, .10 * K)
        weep(d, "stain", [(g(-4, 4), .55) for _ in range(26)], (.3, 1.0), (.03, .16))
        for k in (.34, .20):
            d.paint("stain", np.abs(d.y - k * K - .02 * K * n) - .018 * K, .7, .012 * K)
        d.text("DECK 9", 2.75 * K, .26 * K, .26 * K, 0, "accent", .17)
    pan(M, S, 0, BACK_, .575, 8.0, 1.15, "concrete", curb, .25, "front", bev=.02, step=.40)
    cols = ("gun", "teal_", "gun", "rust_", "gun", "teal_")
    for i in range(6):
        x = -3.32 + 1.33 * i

        def plate_(d, i=i):
            for v in (-.38, -.13, .13, .38):
                d.raise_(np.abs(d.x - v * d.w) - .030 * K, .0040)
            d.bolts(.05 * K, .010 * K)
            g = d.rng.uniform
            for h, a in ((-.42, .9), (-.30, .6), (-.12, .45)):                    # tide marks: how high it has stood
                d.paint("stain", np.abs(d.y - h * d.t - .03 * K * noise2(d, .4, 3)) - .014 * K, a, .02 * K)
            d.paint("run", d.y + d.t * .30 - .10 * K * noise2(d, .5, 5), .75, .22 * K)
            if i == 1:
                d.text("SUMP 2", 0, .30 * d.t, .24 * K, 0, "decal", .17)
        pan(M, S, x, BACK_ - .02, 2.55, 1.31, 2.76, cols[i], boxpaint([], .45, patches=1, extra=plate_), .05, "front", bev=.010, seed=70 + i)
    pan(M, S, 0, BACK_ - .16, 2.0, 8.0, 4.0, "gun", skin(1.0, tone=.4), .08, "front", bev=.01,
        rear=("rust_", boxpaint([("SUMP 04", -2.2, .5, .42, 0)], .5, patches=4, extra=lambda d: ([d.groove(np.abs(d.x - x * K), .012 * K, .002, .8) for x in (-2.66, -1.33, 0, 1.33, 2.66)], d.groove(np.abs(d.y), .012 * K, .002, .8)))))
    for s in (-1, 1):                                                         # portal frames
        for x in (s * 3.86,):
            beam(M, (x, BACK_ + .10, -.02), (x, BACK_ + .10, ROOF), .26, .26, "rusty", "I", .02, up=MUZZLE)
            beam(M, (x, 2.55, -.02), (x, 2.55, ROOF), .26, .26, "rusty", "I", .02, up=MUZZLE)
            beam(M, (x, BACK_, ROOF + .12), (x, 2.75, ROOF + .12), .24, .28, "rusty", "I", .02, up=Z_)
            for f in (BACK_ + .10, 2.55):
                prism(M, [(0, 0), (.42, 0), (0, -.42)], MUZZLE * (1 if f < 0 else -1), Z_, .03, (x + .015 * (1 if f < 0 else -1), f + (.13 if f < 0 else -.13), ROOF - .02), "rusty", .006, 1)
        pan(M, S, s * 3.86, 2.69, 1.75, .24, 1.5, "yellow_", lambda d: (hazard(d, -np.ones_like(d.x), .24), flake(d, .4, .2, streaks=3)), .008, "front", bev=.002)
    for f in (-1.3, .7):
        beam(M, (-3.9, f, ROOF + .02), (3.9, f, ROOF + .02), .16, .20, "rusty", "I", .014, up=Z_)
    tray(M, (-3.9, .30, ROOF - .16), (3.9, .30, ROOF - .16), .30, 6, 4, "steel")
    for x in (-3.0, -1.0, 1.0, 3.0):
        run(M, [(x, .13, ROOF - .02), (x, .13, ROOF - .20), (x, .47, ROOF - .20), (x, .47, ROOF - .02)], .010, "steel", 6, .02)
    g = np.random.default_rng(8)
    for i, (x, l) in enumerate(((-1.45, 1.3), (-1.30, .85), (2.9, 1.05))):       # cut cables hanging
        run(M, [(x, .30, ROOF - .12), (x + .05, .42, ROOF - .30), (x + .02, .46, ROOF - .3 - l * .6), (x + .10, .50, ROOF - .3 - l)], .013, ("hose", "red_", "hose")[i], 8, .06)
        for k in range(4):
            a = 1.57 * k
            run(M, [(x + .10, .50, ROOF - .3 - l), (x + .10 + .025 * math.cos(a), .50 + .025 * math.sin(a), ROOF - .35 - l)], .003, "copper_", 5)


def pipes(M, S):
    y = BACK_ + .30
    main_(M, [(-3.99, y, 2.95), (3.99, y, 2.95)], .27, "rusty", 0, ((0, .12), (0, .39), (0, .66), (0, .90)), 28)
    for x in (-3.3, -.3, 1.45, 3.45):                                         # saddles
        run(M, [(x, BACK_ + .02, 2.60), (x, y, 2.60), (x, y + .02, 2.655)], .03, "steel", 8, .04)
        R = [(x, y + .285 * math.sin(a), 2.95 + .285 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 29)]
        grid_tube(M, rings_along([g3(*p) for p in R], lambda i: [(-.03 * K, -.005 * K), (.03 * K, -.005 * K), (.03 * K, .005 * K), (-.03 * K, .005 * K)]), "steel", RT, (False, False))
    for i, (z, r, c) in enumerate(((2.18, .095, "red_"), (1.92, .075, "teal_"), (1.70, .060, "yellow_"))):
        main_(M, [(-3.99, BACK_ + .16, z), (-1.05 + .3 * i, BACK_ + .16, z), (-1.05 + .3 * i, BACK_ + .16, z - .4), (3.99, BACK_ + .16, z - .4)], r, c, .14, ((0, .3), (0, .75), (2, .25), (2, .7)), 16)
    main_(M, [(3.35, BACK_ + .55, ROOF + .2), (3.35, BACK_ + .55, 1.55), (3.35, BACK_ + .55, .10)], .13, "rust_", 0, ((0, .4), (1, .25)), 18)
    valve(M, (3.35, BACK_ + .86, 1.75), MUZZLE, .16)
    turnpart(M, [(0, 0), (.08, 0), (.09, .02), (.09, .10), (.05, .13), (0, .13)], (3.35, BACK_ + .66, 1.75), MUZZLE, "rust_", 16, caps=(False, False))
    valve(M, (-3.15, BACK_ + .42, 1.92), MUZZLE, .10, RT, "yellow_", 4)
    for x, z in ((-2.55, 2.36), (1.95, 1.98)):                                # gauges
        run(M, [(x, BACK_ + .16, z - .12), (x, BACK_ + .16, z)], .012, "steel", 8)
        turnpart(M, [(0, 0), (.075, 0), (.08, .01), (.08, .045), (.070, .05), (.068, .04), (0, .04)], (x, BACK_ + .15, z + .07), MUZZLE, "brass_", 22, caps=(False, False))
        pan(M, S, x, BACK_ + .195, z + .07, .125, .125, "white_", lambda d: ([d.paint("cut", np.maximum(np.abs(d.x * math.cos(a) - d.y * math.sin(a)) - .002 * K, np.maximum(.040 * K - (d.x * math.sin(a) + d.y * math.cos(a)), (d.x * math.sin(a) + d.y * math.cos(a)) - .054 * K)), 1) for a in np.linspace(-2.2, 2.2, 11)], d.paint("accent", stroke(d, [(0, 0), (-.030, .022)], .005), 1)), .003, "front", cut=.036, bev=.0005)
    # beacons in cages
    for i, (x, f, z) in enumerate(((-3.86, 2.62, 2.75), (.0, BACK_ + .06, 3.62), (3.86, 2.62, 2.75))):
        n = "beacon_%d" % (i + 1)
        cube(M, x, f + .05, z, .20, .06, .26, "gun", .01)
        run(M, [(x, f + .06, z - .02), (x, f + .18, z - .02), (x, f + .18, z)], .02, "gun", 10, .03)
        turnpart(M, [(0, 0), (.085, 0), (.09, .012), (.085, .03), (.07, .035)], (x, f + .18, z), Z_, "gun", 20, caps=(False, False))
        turnpart(M, [(.070, .032), (.072, .14), (.058, .185), (.03, .205), (0, .21)], (x, f + .18, z), Z_, "red", 22, n, caps=(False, False))
        for k in range(5):
            a = rad(72 * k)
            run(M, [(x + .09 * math.cos(a), f + .18 + .09 * math.sin(a), z + .01), (x + .092 * math.cos(a), f + .18 + .092 * math.sin(a), z + .16), (x + .02 * math.cos(a), f + .18 + .02 * math.sin(a), z + .235)], .005, "steel", 6, .05)
        pan(M, S, x, f + .085, z - .07, .16, .08, "yellow_", lambda d: d.text("FLOOD", 0, 0, .030 * K, 0, "cut"), .003, "front", bev=.0006)
    for x in (-3.0, 2.3):                                                    # emergency strips along the catwalk
        cube(M, x, BACK_ + .06, 1.32, .60, .05, .10, "gun", .008)
        cube(M, x, BACK_ + .095, 1.32, .52, .03, .055, "red", .008)


def catwalk(M, S):
    z, f0, f1 = WALK, BACK_ + .10, -1.55
    fm, l = (f0 + f1) / 2, f1 - f0
    for i in range(3):
        grate(M, (-3.30 + 1.32 * i, fm, z), 1.30, l, mat="rusty")
    for f in (f0 + .05, f1 - .03):
        beam(M, (-3.97, f, z - .10), (.0, f, z - .10), .07, .14, "gun", "C", up=Z_)
    for x in (-3.9, -1.95, -.02):
        run(M, [(x, f1 - .05, -.02), (x, f1 - .05, z - .04)], .045, "rusty", 14)
        turnpart(M, [(0, 0), (.12, 0), (.12, .02), (.06, .03)], (x, f1 - .05, -.02), Z_, "rusty", 14, caps=(False, False))
        beam(M, (x, f0, z - .10), (x, f1, z - .10), .06, .12, "gun", "C", up=Z_)
    handrail(M, [(-3.9, f1 - .04, z), (-.05, f1 - .04, z)], 1.05, "yellow_", 1.28, .021)
    n = 5                                                                      # steps down into it, off the right-hand end
    for s in (0, 1):
        f = f0 + .15 + s * (l - .20)
        beam(M, (.02, f, z - .06), (1.15, f, .10), .05, .16, "gun", "C", up=Z_)
        run(M, [(.02, f, z + 1.02), (.08, f, z + 1.02), (1.12, f, 1.18), (1.16, f, 1.12), (1.16, f, .12)], .021, "yellow_", 10, .06)
        run(M, [(.55, f, .66), (.55, f, z + .58)], .017, "yellow_", 8)
    for i in range(n):
        k = (i + .6) / n
        grate(M, (.02 + 1.13 * k, fm, z - .05 - (z - .16) * k), .26, l - .28, mat="steel", gap=.055, h=.03)


def loose(M, S):
    """What floats, what sank."""
    q = place((-.45, 1.75, WATER - .16), 24, 7, -9)
    crate(M, S, (3.15, 1.95, WATER - .20), .72, .50, .42, 33, "wood", [("SPARES", 0, 0, .08)])
    turnpart(M, [(0, 0), (.27, 0), (.285, .02), (.285, .28), (.297, .295), (.285, .31), (.285, .58), (.297, .595), (.285, .61), (.285, .86), (.27, .88), (.24, .87), (0, .87)], q(0, -.44, 0), q.F, "red_", 24)
    turnpart(M, [(0, 0), (.27, 0), (.285, .02), (.285, .28), (.297, .295), (.285, .31), (.285, .58), (.297, .595), (.285, .61), (.285, .86), (.27, .88), (.24, .87), (0, .87)], (3.35, -.55, .10), Z_, "yellow_", 24)
    g = np.random.default_rng(3)
    for i in range(7):
        cube(M, g.uniform(-3.6, 3.6), g.uniform(1.4, 2.6), WATER + .006, g.uniform(.4, 1.3), .14, .03, "wood", .005, yaw=g.uniform(0, 180), pitch=g.uniform(-2, 2), roll=g.uniform(-2, 2))
    for i in range(16):
        x, f = g.uniform(-3.7, 3.7), g.uniform(-1.4, 2.7)
        t = place((x, f, WATER + .012), g.uniform(0, 360), 84 + g.uniform(-6, 6))
        turnpart(M, [(0, 0), (.028, 0), (.033, .008), (.033, .105), (.028, .115), (.026, .112), (0, .110)] if i % 2 else [(0, 0), (.034, 0), (.036, .01), (.036, .15), (.030, .18), (.012, .205), (.012, .23), (0, .232)], t(0, 0, 0), t.Z, ("steel", "teal_", "white_")[i % 3], 12)
    ring = place((-1.0, 2.35, WATER + .02), 0, 5, 3)                             # life ring that nobody reached
    P = [g3(*ring(.30 * math.cos(a), .30 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 37)]
    grid_tube(M, rings_along(P, lambda i: [(.065 * K * math.cos(b), .055 * K * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 13)[:-1]]), "red_", RT, (False, False))
    for i in range(4):
        a = rad(90 * i + 45)
        R = [g3(*ring((.30 + .070 * math.cos(b)) * math.cos(a), (.30 + .070 * math.cos(b)) * math.sin(a), .060 * math.sin(b))) for b in np.linspace(0, 2 * math.pi, 15)]
        grid_tube(M, rings_along(R, lambda i: [(-.035 * K, -.002 * K), (.035 * K, -.002 * K), (.035 * K, .004 * K), (-.035 * K, .004 * K)]), "white_", RT, (False, False))
    for i in range(18):                                                       # weed and slime
        x = g.uniform(-3.9, 3.9)
        kelp(M, (x, BACK_ + .02, g.uniform(.62, .80)), g.uniform(.12, .34), g.uniform(.03, .07), i, mat="slime_")
    for i in range(12):
        x = (-3.9, -1.95, -.02)[i % 3] + g.uniform(-.05, .05)
        kelp(M, (x, -1.60 + .045, g.uniform(.60, .75)), g.uniform(.12, .25), .035, 40 + i, mat="slime_")


def leaks(M, S):
    """Drops, threads of water and the joint that has let go."""
    g = np.random.default_rng(4)
    for i, (x, f) in enumerate(DRIPS):
        z = ROOF - .12 if i in (2, 3, 4, 5) else (WALK - .18 if i == 0 else 2.62)
        turnpart(M, [(0, .02), (.012, .01), (.010, -.02), (.003, -.05), (0, -.055)], (x, f, z), Z_, "foam_", 8, caps=(False, False))
        k = z - .25 - .3 * g.uniform()
        while k > WATER + .1:
            r = g.uniform(.007, .012)
            turnpart(M, [(0, -r), (r * .8, -r * .6), (r, 0), (r * .6, r * 1.1), (r * .15, r * 2.4), (0, r * 2.6)], (x + g.normal(0, .004), f + g.normal(0, .004), k), Z_, "foam_", 8, caps=(False, False))
            k -= g.uniform(.22, .62)
        for a in range(6):
            q = g.uniform(0, 6.28)
            r = g.uniform(.004, .008)
            turnpart(M, [(0, -r), (r, 0), (0, r)], (x + .06 * math.cos(q), f + .06 * math.sin(q), WATER + g.uniform(.03, .11)), Z_, "foam_", 6, caps=(False, False))
    x, f = POUR                                                               # the burst flange: three sheets of water, falling apart
    f0 = BACK_ + .58
    for j, (dx, w, v, r) in enumerate(((0, .085, .92, .016), (.05, .040, .70, .011), (-.055, .045, .82, .012), (.02, .02, 1.15, .007))):
        T = np.linspace(0, .62 if j < 3 else .55, 15)
        P = [(x + dx * (1 + 1.5 * t), f0 + v * t * .95, 2.86 - .5 * 9.81 * t * t * .62 - .1 * t) for t in T]
        P = [p for p in P if p[2] > WATER - .03] + [(x + dx * 1.9, f0 + v * .62, WATER - .03)]
        grid_tube(M, [[g3(p[0] + w * (1 - .35 * i / len(P)) * u + .012 * math.sin(i * 1.9 + j * 2 + u * 3), p[1] + r * h + .010 * math.sin(i * 1.3 + j), p[2] + r * h * .5) for u, h in ((-.5, 0), (-.25, .9), (0, 1), (.25, .8), (.5, 0), (.25, -.7), (0, -.9), (-.25, -.8))] for i, p in enumerate(P)], "foam_", RT)
    for i in range(70):
        a, r = g.uniform(0, 6.28), abs(g.normal(0, .22))
        s = g.uniform(.006, .018)
        turnpart(M, [(0, -s), (s, 0), (0, s)], (x + r * math.cos(a), f0 + .58 + r * math.sin(a), WATER + abs(g.normal(0, .10)) * math.exp(-r)), Z_, "foam_", 6, caps=(False, False))
    for i in range(5):                                                        # froth driven outward
        rr = .16 + .11 * i
        P = [(x + rr * (1 + .16 * math.sin(3 * a + i)) * math.cos(a), f0 + .60 + rr * (1 + .14 * math.sin(4 * a + 2 * i)) * math.sin(a), WATER + .010) for a in np.linspace(.4 * i, .4 * i + (6.0 - i * .7), 34)]
        grid_tube(M, rings_along([g3(*p) for p in P], lambda k, i=i: [(-.030 * K * math.sin(math.pi * (k + 1) / 35) * (1.2 - .15 * i), 0), (0, .012 * K), (.030 * K * math.sin(math.pi * (k + 1) / 35) * (1.2 - .15 * i), 0), (0, -.008 * K)]), "foam_", RT)


def water_(S):
    def z(x, f):
        h = .010 * math.sin(1.7 * x + .9 * f) + .008 * math.sin(-1.1 * x + 2.3 * f + 1) + .012 * fbm(np.array([[x * 1.6, f * 1.6, 1]], float), 3, 5)[0]
        for a, b in DRIPS:
            r = math.hypot(x - a, f - b)
            h += .010 * math.cos(r * 24) * math.exp(-r * 2.6)
        r = math.hypot(x - POUR[0], f - (BACK_ + 1.18))
        return WATER + h + .030 * math.cos(r * 15) * math.exp(-r * 1.6) - .03 * math.exp(-(r / .2) ** 2)
    X, F = np.linspace(-3.98, 3.98, 104), np.linspace(BACK_ - .01, 2.83, 74)
    S.panes.append(([[g3(x, f, z(x, f)) for x in X] for f in F], RT))
    for f in (2.83,):                                                         # cut edge of the water, so that the block looks full
        S.panes.append(([[g3(x, f, z(x, f) * k - .05 * (1 - k)) for x in X] for k in (1, .5, 0)], RT))
    for x in (-3.98, 3.98):
        S.panes.append(([[g3(x, f, z(x, f) * k - .05 * (1 - k)) for f in F] for k in (1, .5, 0)], RT))


def build_sump_deck():
    b = lambda n, p, d=(0, 0, .3): (n, RT, tuple(p), tuple(np.array(p) + d))
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), b("beacon_1", (-3.86, 2.80, 2.80)), b("beacon_2", (0, BACK_ + .24, 3.67)), b("beacon_3", (3.86, 2.80, 2.80)), b("fan", (2.70, .55, 1.18)), b("wheel", (.88, .03, 1.78))]
    return build_place("Flooded Lower Deck", 4.6, {"sump_shell": lambda M, S: (shell_(M, S), catwalk(M, S)), "sump_pumps": lambda M, S: (pump_flat(M, S), pump_tall(M, S), pipes(M, S), loose(M, S), leaks(M, S), water_(S))}, bones, glass=((.006, .016, .015), .80, .16), res=760, use=("concrete", "wood", "rusty", "darkglass"),
                       paints={**CRADLE_PAINT, "teal_": ((.075, .215, .200), (.050, .155, .148)), "rust_": ((.300, .130, .060), (.200, .085, .040)), "white_": ((.62, .61, .57), (.50, .49, .45)), "brass_": ((.50, .35, .12), (.38, .26, .08)), "copper_": ((.42, .20, .10), (.30, .14, .07))},
                       walls={"foam_": ((.56, .66, .66), (.40, .50, .51), (.8, .85, .85)), "slime_": ((.030, .060, .018), (.055, .090, .030), (.05, .09, .03))}, algae=((.030, .052, .016), (.075, .105, .032)),
                       accent=((.56, .040, .022), (.44, .028, .016)), concrete=((.150, .148, .140), (.225, .220, .206), (.066, .064, .058)), dusty=.10, dirt=(.050, .044, .034), paint=((.085, .130, .175), (.060, .095, .130)))


if __name__ == "__main__":
    finish(build_sump_deck(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
