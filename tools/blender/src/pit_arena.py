# ============================================================================
#  THE PIT  (id: pit_arena)   underground fighting arena, one section 8 m wide
#  Concrete and steel wall marked with scoring lines, fighters' gate half up,
#  team signs from a spray can, crowd gallery behind a woven wire fence, a
#  truss of floodlights and a scoreboard that has seen better days.
#  Bones: root, gate (slides up), bag (swings), bell, fan
# ============================================================================
# needs: cars
ID = "pit_arena"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
H1, H2, TOP, TRUSS = 2.05, 3.20, 5.55, 6.55                                   # concrete, steel, fence top, lights
G0, G1, GH = -.92, .92, 2.45                                                  # the gate


def rat(d, cx, cy, s, kind="accent"):
    """Sign of the Sump Rats: a rat's skull over crossed spanners, three quick colours."""
    P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    X, Y = (d.x / K - cx) / s, (d.y / K - cy) / s
    skull = np.maximum(np.hypot(X * (1 + .55 * np.clip(-Y, 0, 1)), Y * .92) - .62, -(Y + .95))
    ears = np.minimum(np.hypot(X - .56, Y - .58) - .30, np.hypot(X + .56, Y - .58) - .30)
    snout = np.maximum(np.abs(X) - .20 - .22 * (Y + 1.0), np.maximum(Y + .30, -(Y + 1.02)))
    body = np.minimum(np.minimum(skull, ears), snout)
    eyes = np.minimum(np.hypot((X - .27), (Y - .02) * 1.35 + .45 * (X - .27)) - .185, np.hypot((X + .27), (Y - .02) * 1.35 - .45 * (X + .27)) - .185)
    nose = np.maximum(np.abs(X) - .10 * (1.0 + (Y + .55) * 4), np.maximum(Y + .48, -(Y + .66)))
    inner = np.minimum(np.hypot(X - .57, Y - .60) - .15, np.hypot(X + .57, Y - .60) - .15)
    teeth = np.maximum(np.maximum(np.abs(X) - .13, np.abs(Y + 1.10) - .13), .014 - np.abs(X))
    holes = np.minimum(np.minimum(eyes, nose), inner)
    bones = np.minimum(stroke(d, P([(-1.05, -.95), (1.05, .75)]), .13 * s), stroke(d, P([(1.05, -.95), (-1.05, .75)]), .13 * s)) / (K * s)
    ends = np.min([np.maximum(np.hypot(X - a, Y - b) - .20, -(np.hypot(X - a * 1.12, Y - b * 1.12) - .10)) for a, b in ((-1.08, -.97), (1.08, -.97), (-1.08, .77), (1.08, .77))], 0)
    cross = np.maximum(np.minimum(bones, ends), -(body - .07))
    q = K * s
    spray(d, "decal", cross * q, .008, .9, .03, 4, 2)
    spray(d, kind, np.maximum(body, -holes) * q, .006, 1.0, .02, 6, 3, (.10, .5))
    d.paint("rubber", np.maximum(holes, body) * q, .92, .006 * K)
    spray(d, "decal", teeth * q, .006, 1.0, 0, 1, 4)
    for a in (-1, 1):
        for k in range(3):
            spray(d, kind, stroke(d, P([(a * .30, -.62 - .05 * k), (a * .95, -.50 - .17 * k)]), .025 * s), .005, .9, 0, 0)


def crown_(d, cx, cy, s, kind="extra"):
    """Sign of the Deck Kings: a crown in five strokes with a fist mark below."""
    P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    X, Y = (d.x / K - cx) / s, (d.y / K - cy) / s
    q = K * s
    zig = stroke(d, P([(-.95, -.35), (-1.05, .55), (-.48, .08), (0, .82), (.48, .08), (1.05, .55), (.95, -.35)]), .17 * s)
    base = np.minimum(stroke(d, P([(-1.0, -.40), (1.02, -.36)]), .17 * s), stroke(d, P([(-.98, -.72), (.96, -.66)]), .13 * s))
    spray(d, kind, np.minimum(zig, base), .012, 1.0, .07, 11, 5, (.2, 1.0))
    for a, b in ((-1.05, .72), (0, 1.0), (1.05, .72)):
        spray(d, "accent", (np.hypot(X - a, Y - b) - .13) * q, .008, 1.0, .03, 1, int(a * 3 + 9))
    for k in (-.5, 0, .5):
        spray(d, "accent", (np.abs(X - k) + np.abs(Y + .10) - .13) * q, .006, 1.0, 0, 1, int(k * 4 + 20))
    spray(d, kind, np.minimum(stroke(d, P([(-.72, -1.02), (.72, -.98)]), .05 * s), stroke(d, P([(-.45, -1.15), (.5, -1.10)]), .04 * s)), .006, .9, 0, 2, 31)


def tally(d, x, y, n, h=.16, kind="decal", seed=0):
    g = np.random.default_rng(seed)
    for i in range(n):
        a, b = x + (i // 5) * h * 1.25 + (i % 5) * h * .22, y
        if i % 5 == 4:
            q = [(a - h * 1.0, b - h * .3), (a + h * .06, b + h * .35)]
        else:
            q = [(a + g.normal(0, .006), b - h / 2), (a + g.normal(0, .008), b + h / 2)]
        d.paint(kind, stroke(d, q, .016), .9, .004 * K)


def scoring(d, x0, w, z0, h):
    """Painted lines: three heights a fighter can be thrown to, with their points."""
    for i, z in enumerate((.55, 1.10, 1.65)):
        y = z - z0 - h / 2
        fade = noise2(d, .5, 20 + i)
        d.paint("decal", np.abs(d.y - y * K) - .035 * K + .012 * K * fade, .95, .003 * K)
        for x in np.arange(-w / 2 + .25, w / 2, .50):
            d.paint("decal", d.box(x * K, (y - .09) * K, .020 * K, .10 * K), .85, .003 * K)


def concrete_bay(words, left):
    def art(d):
        shutter(d, [("y", 0.0), ("x", -.44), ("x", .44)], (.88, .68), 3, 4)
        w, h = d.w / K, d.t / K
        g = d.rng.uniform
        scoring(d, 0, w, 0, h)
        for i, z in enumerate((.55, 1.10, 1.65)):
            d.text(str(i + 1), (-w / 2 + .16) * K * (1 if left else -1), (z - h / 2 + .19) * K, .20 * K, 0, "decal", .20)
        (rat if left else crown_)(d, .10 if left else -.12, .10 if left else .06, .72 if left else .80)
        for t, x, y, s_, r, k in words:
            spray(d, k, d_text(d, t, x, y, s_, r), .006, .95, .02, 3, int(x * 10 + 50))
        tally(d, -w / 2 + .30 if left else w / 2 - .95, -.86, 13 if left else 19, .15, "decal", 3)
        for _ in range(3):                                                    # where somebody landed
            x, y = g(-.4, .4) * d.w, g(-.30, .12) * d.t
            r = g(.07, .15) * K
            q = blotch(d, x, y, r)
            d.sink(q, .0060, .02 * K)
            d.paint("thread", q, .9, .010 * K)
            for k in range(7):
                a = g(0, 6.28)
                pts = [(x + math.cos(a + g(-.2, .2) * j) * r * (1 + j * .9), y + math.sin(a + g(-.2, .2) * j) * r * (1 + j * .9)) for j in range(4)]
                d.groove(d.path(pts), .004 * K, .0024, .9)
        d.scuffs(24, (.10 * K, .5 * K))
        q = d.y + d.t / 2 - (.16 + .10 * noise2(d, .4, 8)) * K                # damp and boot black along the floor
        d.paint("stain", q, .8, .10 * K)
        weep(d, "stain", [(g(-.5, .5) * w, h / 2) for _ in range(5)], (.3, 1.0), (.02, .07), .5)
    return art


def d_text(d, s, x, y, h, rot=0):
    """Hand lettering as one shape, so that it can be sprayed."""
    keep, d.m["_t"] = d.m.get("_t"), np.zeros_like(d.x)
    d.text(s, x * K, y * K, h * K, rot, "_t", .16)
    m = d.m.pop("_t")
    if keep is not None:
        d.m["_t"] = keep
    return (.5 - m) * .02 * K


def wall(M, S):
    for s in (-1, 1):                                                         # lower wall
        x0, x1 = (s * 3.82, s * 1.22)
        xm, w = (x0 + x1) / 2, abs(x0 - x1)
        words = [("SUMP RATS", .30, -.63, .20, 3, "accent")] if s < 0 else [("DECK KINGS", -.18, -.70, .19, -2, "extra")]
        pan(M, S, xm, 0, H1 / 2, w, H1, "concrete", concrete_bay(words, s < 0), .34, "front", bev=.02, step=.30, seed=40 + s,
            rear=("concrete", lambda d: (shutter(d, [("y", -.35), ("y", .45), ("x", 0)], (1.2, .6), 2, 3), weep(d, "stain", [(v * d.w, d.t / 2) for v in (-.3, .05, .38)], (.4, 1.2), (.03, .08), .5), d.scuffs(10, (.10 * K, .5 * K)))))
        # steel above it: two ribbed plates in a frame
        for k in range(2):
            x = xm + (k - .5) * w / 2
            pan(M, S, x, .02, (H1 + H2) / 2 + .02, w / 2 - .02, H2 - H1 - .10, ("teal_", "rust_", "teal_", "blue2_")[(s + 1) + k], boxpaint([(("9", "THE", "PIT", "4")[(s + 1) + k], 0, .05, .50, 0)] if (s, k) in ((-1, 1), (1, 0)) else [], .40, patches=1, extra=lambda d: ([d.raise_(np.abs(d.x - v * d.w) - .022 * K, .0035) for v in (-.36, -.12, .12, .36)], d.bolts(.05 * K, .010 * K), d.dents(3, (.08 * K, .20 * K), .010 * K))), .05, "front", bev=.008, seed=50 + s * 3 + k)
        beam(M, (s * 1.10, .02, H1 + .02), (s * 3.9, .02, H1 + .02), .16, .10, "rusty", "C", up=Z_)
        cube(M, xm, -.18, (H1 + H2) / 2, w, .10, H2 - H1, "gun", .01)
    for s in (-1, 1):                                                         # columns
        beam(M, (s * 4.0 - s * .10, .02, 0), (s * 4.0 - s * .10, .02, H2 + .05), .24, .26, "yellow_", "I", .018, up=MUZZLE)
        beam(M, (s * 1.10, .06, 0), (s * 1.10, .06, H2), .20, .24, "yellow_", "I", .016, up=MUZZLE)
        for x in (s * 3.90, s * 1.10):
            cube(M, x, .04, .03, .36, .40, .05, "rusty", .006)
            bolts_on(M, [(x + a, .04 + b, .055) for a in (-.14, .14) for b in (-.16, .16)], Z_, .020, .018)
        pan(M, S, s * 1.10, .182, 1.25, .19, 1.3, "yellow_", lambda d: (hazard(d, -np.ones_like(d.x), .20), d.scrapes(8, (.05 * K, .3 * K)), flake(d, .4, .2, streaks=2)), .006, "front", bev=.002)
    # gallery edge
    beam(M, (-4, -.02, H2 + .06), (4, -.02, H2 + .06), .26, .16, "rusty", "C", up=Z_)
    pan(M, S, 0, .125, H2 + .06, 8.0, .20, "yellow_", lambda d: (hazard(d, d.box(0, 0, 8 * K, .16 * K), .30), flake(d, .45, .3, streaks=20), d.scrapes(20)), .010, "front", bev=.002)
    # over the gate
    pan(M, S, 0, .04, (GH + H2) / 2 + .02, 2.0, H2 - GH - .10, "red_", boxpaint([("FIGHTERS ONLY", 0, -.02, .135, 0)], .36, extra=lambda d: (d.paint("decal", np.abs(d.rim - .05 * K) - .008 * K, .8, .002 * K), d.bolts(.03 * K, .009 * K))), .06, "front", bev=.008)


def gate(M, S):
    # tunnel behind
    for s in (-1, 1):
        pan(M, S, s * 1.0, -1.05, GH / 2, 2.0, GH, "concrete", lambda d: (shutter(d, [("y", .1)], (.9, .7), 2, 1), d.paint("accent", d.box(0, -.35 * K, 3 * K, .10 * K), .8)), .10, "right" if s < 0 else "left", bev=.008, rear=("concrete", plain(runs=3)))
    pan(M, S, 0, -1.05, GH, 2.0, 2.0, "concrete", plain(runs=4), .10, "down", bev=.008, rear=("concrete", plain(runs=2)))
    pan(M, S, 0, -2.05, GH / 2, 2.0, GH, "gun", skin(.6, tone=.4), .08, "front", bev=.008, rear=True)
    pan(M, S, 0, -2.0, 1.05, 1.0, 2.05, "red_", boxpaint([("RED CORNER", 0, .45, .10, 0)], .45), .04, "front", bev=.008)
    turnpart(M, [(.05, 0), (.09, .01), (.09, .05), (.06, .07), (0, .072)], (0, -1.95, 2.24), MUZZLE, "red", 18, caps=(False, False))
    for s in (-1, 1):
        beam(M, (s * .955, .10, 0), (s * .955, .10, H2 - .06), .07, .10, "steel", "C", up=X_ * -s)
        cube(M, s * .86, -1.5, .30, .24, .8, .06, "wood", .008)
    # bars, on their way up
    lift = 1.05
    for i in range(11):
        x = -.80 + .16 * i
        run(M, [(x, .11, lift + .05), (x, .11, lift + 2.10)], .020, "rusty", 10, bone="gate")
        lathe(M, [(.020 * K, 0), (.022 * K, .01 * K), (.004 * K, .10 * K), (0, .102 * K)], g3(x, .11, lift + .03), -Z_, "steel", "gate", 8, caps=(False, False))
    for z, h in ((.14, .10), (.95, .07), (2.02, .10)):
        cube(M, 0, .11, lift + z, 1.84, .055, h, "steel", .008, bone="gate")
    pan(M, S, 0, .145, lift + .95, .62, .40, "yellow_", lambda d: (warn(d, 0, .05, .15), d.text("MIND YOUR HEAD", 0, -.13 * K, .042 * K, 0, "decal"), flake(d, .3, .2, streaks=2)), .008, "front", bev=.002, bone="gate")
    for s in (-1, 1):
        chain(M, [(s * .72, .11, lift + 2.07), (s * .72, .11, H2 + .35)], .075, .009, "rusty", bone="gate")
        turnpart(M, [(0, -.05), (.10, -.05), (.115, -.045), (.10, -.02), (.10, .02), (.115, .045), (.10, .05), (0, .05)], (s * .72, .09, H2 + .36), X_, "steel", 20, caps=(False, False))
        cube(M, s * .72, .0, H2 + .40, .16, .30, .20, "gun", .01)
    # caged lamp and bell
    flood(M, S, (0, .30, H2 + .02), (0, .35, -1), .11, "gun", "warm")
    cube(M, 1.36, .10, 1.62, .26, .10, .34, "gun", .012)
    turnpart(M, [(.015, .10), (.05, .10), (.145, .055), (.155, .01), (.150, .0), (.13, .035), (.05, .08), (.0, .085)], (1.36, .20, 1.62), MUZZLE, "brass_", 32, "bell", caps=(False, False))
    turnpart(M, [(0, 0), (.03, 0), (.035, .02), (.02, .035), (0, .036)], (1.36, .295, 1.62), MUZZLE, "steel", 12, "bell")
    run(M, [(1.36, .12, 1.45), (1.40, .19, 1.38), (1.37, .235, 1.50)], .010, "steel", 7, .02)
    run(M, [(1.37, .235, 1.50), (1.36, .24, 1.32), (1.38, .23, 1.12)], .006, "red_", 5)


def gallery(M, S):
    Z0 = H2 + .10
    pan(M, S, 0, -1.65, Z0, 8.0, 3.1, "gun", lambda d: (tread(d), [d.groove(np.abs(d.x - v * K), .012 * K, .002, .8) for v in (-2.6, -1.3, 0, 1.3, 2.6)]), .06, "up", bev=.008)
    for f in (-.9, -2.0, -3.1):
        beam(M, (-4, f, Z0 - .17), (4, f, Z0 - .17), .20, .10, "rusty", "I", up=Z_)
    for x in (-3.9, -1.3, 1.3, 3.9):
        beam(M, (x, -3.1, 0), (x, -3.1, TRUSS if abs(x) > 3 else Z0), .18, .18, "rusty", "I", up=MUZZLE)
        beam(M, (x, -3.1, Z0 - .30), (x, -.1, Z0 - .30), .10, .16, "rusty", "I", up=Z_)
    handrail(M, [(-3.95, -.32, Z0), (3.95, -.32, Z0)], 1.08, "yellow_", 1.32, .024, (.36, .70), toe=None)
    # two steps of benches
    for k, (f, z) in enumerate(((-1.75, .42), (-2.55, .84))):
        for b in (-.13, .13):
            cube(M, 0, f + b, Z0 + z, 7.6, .22, .05, "wood", .008)
        cube(M, 0, f + .42, Z0 + z - .40, 7.6, .34, .04, "wood", .008)
        for x in (-3.6, -1.8, 0, 1.8, 3.6):
            run(M, [(x, f + .22, Z0 + z - .03), (x, f + .22, Z0)], .022, "steel", 8)
            run(M, [(x, f - .20, Z0 + z - .03), (x, f - .20, Z0)], .022, "steel", 8)
            run(M, [(x, f + .24, Z0 + z - .035), (x, f - .24, Z0 + z - .035)], .022, "steel", 8)
    g = np.random.default_rng(6)
    for i in range(26):                                                       # cans, cups, bottles
        x = g.uniform(-3.6, 3.6)
        f, z = ((-1.75, .445), (-2.55, .865), (g.uniform(-1.2, -.5), .03))[int(g.integers(3))]
        q = place((x, f + g.uniform(-.1, .1), Z0 + z + (.034 if i % 3 == 0 else 0)), g.uniform(0, 360), 90 if i % 3 == 0 else 0)
        turnpart(M, [(0, 0), (.028, 0), (.033, .008), (.033, .105), (.028, .115), (.026, .112), (0, .110)], q(0, 0, 0), q.Z, ("steel", "red_", "teal_", "yellow_")[i % 4], 12)
    crate(M, S, (3.1, -.85, Z0 + .03), .62, .46, .40, 14, "wood", [("BETS", 0, 0, .12)])
    crate(M, S, (3.05, -.88, Z0 + .43), .46, .34, .22, -8, "gun", [("NO CREDIT", 0, 0, .045)])
    # fence with its posts, leaning in at the top
    lean_ = lambda x, z: (x, .07 + max(0, z - 4.75) * .75, z - .10 * max(0, z - 4.75))
    bulge = lambda x, z: (lean_(x, z)[0], lean_(x, z)[1] + .24 * math.exp(-((x - 2.35) / .45) ** 2 - ((z - 4.1) / .38) ** 2) - .10 * math.exp(-((x + 2.4) / .5) ** 2 - ((z - 3.9) / .35) ** 2), lean_(x, z)[2])
    torn = lambda x, z: abs(x + .55) < .30 * max(0, (z - 4.35)) and z < 5.2
    chainlink(M, -3.92, 3.92, Z0 + .10, TOP, bulge, .135, .0052, "steel", torn)
    for x in (-3.92, -2.6, -1.3, 0, 1.3, 2.6, 3.92):
        run(M, [(x, .03, H2), lean_(x, 4.75), lean_(x, TOP + .02)], .026, "steel", 10)
        turnpart(M, [(.028, 0), (.032, .01), (.030, .03), (0, .04)], lean_(x, TOP + .02), Z_, "steel", 10)
    for z in (Z0 + .10, 4.75, TOP):
        a, b = lean_(-3.92, z), lean_(3.92, z)
        run(M, [(a[0], a[1] - .02, a[2]), (b[0], b[1] - .02, b[2])], .017, "steel", 8)
    # colours of both sides hung on it
    for x0, w, c, sd in ((-3.45, 1.05, ("flag_r", "flag_k"), 5), (2.62, 1.05, ("flag_y", "flag_k"), 8)):
        draped(M, [(.02, 4.78), (.06, 4.84), (.115, 4.80), (.125, 4.0), (.135, 3.42)], (-.4, 4.2), x0, w, c, .022, sd, bands=((.72, .80), (.84, .87)), fringe=.05)
    for i, (x, t, c) in enumerate(((-1.95, "BLOOD", "yellow_"), (.75, "ONE MORE", "white_"))):                    # crowd boards, wired on
        pan(M, S, x, .13, 3.95, .92, .50, c, lambda d, t=t: (spray(d, "accent" if t == "BLOOD" else "rubber", d_text(d, t, 0, .0, .22 if t == "BLOOD" else .135, 4), .004, 1, .015, 4, 3, (.04, .14)), d.stain(.2 * K, -.1 * K, .15 * K, .7), d.scuffs(6)), .010, "front", bev=.002, spin=(3, -5)[i], rear=("wood", None))


def lights(M, S):
    z, f = TRUSS, .55
    pts = ((f - .22, z), (f + .22, z), (f, z - .38))
    for a, b in pts:
        run(M, [(-4, a, b), (4, a, b)], .030, "gun", 10)
    n = 18
    for i in range(n):
        x0, x1 = -4 + 8 * i / n, -4 + 8 * (i + 1) / n
        for (a, b), (c, e) in ((pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0])):
            run(M, [(x0, a, b), (x1, c, e)] if i % 2 else [(x0, c, e), (x1, a, b)], .014, "gun", 6)
    for x in (-3.9, 3.9):
        beam(M, (x, -3.1, z + .05), (x, f + .25, z + .05), .16, .10, "rusty", "I", up=Z_)
        run(M, [(x, -1.6, z), (x, -3.05, z - 1.3)], .03, "rusty", 8)
    for i, x in enumerate((-3.3, -1.95, 1.95, 3.3)):
        flood(M, S, (x, f + .30, z - .30), (-.12 * np.sign(x), .55, -1), .24, "gun", "darkglass" if i == 2 else "white")
        run(M, [(x, f + .22, z), (x, f + .30, z - .10)], .022, "gun", 8)
        run(M, sag((x + .1, f + .2, z - .15), (x + .55, f, z + .02), .14, 8), .011, "hose", 6)
    # scoreboard on chains
    y0 = 5.45
    for s in (-1, 1):
        chain(M, [(s * .78, f + .10, z - .02), (s * .78, f + .10, y0 + .42)], .085, .010, "rusty")
    cube(M, 0, f + .10, y0, 2.10, .20, .86, "gun", .02, 2)

    def board(d):
        flake(d, .15, .25, streaks=6)
        d.paint("rubber", d.box(0, -.02 * K, 1.92 * K, .64 * K, 0, .02 * K), 1)
        for x, t, c, n_ in ((-.60, "RATS", "accent", "4"), (.60, "KINGS", "glow", "7")):
            d.text(t, x * K, .20 * K, .105 * K, 0, "glow", .16)
            d.text(n_, x * K, -.10 * K, .33 * K, 0, "glow", .15)
        d.text("3", 0, -.05 * K, .17 * K, 0, "glow", .16)
        d.text("ROUND", 0, .10 * K, .055 * K, 0, "glow", .16)
        d.paint("cut", d.box(-.60 * K, -.17 * K, .05 * K, .012 * K), 1)
    pan(M, S, 0, f + .205, y0, 2.04, .80, "gun", board, .012, "front", bev=.003)
    for s in (-1, 1):                                                         # horn loudspeakers
        p = (s * 1.42, f + .25, 5.72)
        ax = unit(vec(s * .35, -1, -.45))
        turnpart(M, [(0, -.26), (.07, -.26), (.075, -.12), (.045, -.10), (.05, .02), (.10, .14), (.21, .24), (.225, .245), (.198, .236), (.088, .142), (.036, .02), (0, .02)], p, ax, "white_", 28, caps=(False, False))
        run(M, [(s * 1.42, f + .15, z - .05), (s * 1.42, f + .15, 5.76), p], .016, "gun", 8, .04)
    for i in range(3):                                                        # string of bulbs over the crowd
        a, b = (-3.9 + 2.6 * i, -1.3, 6.2), (-1.3 + 2.6 * i, -1.3, 6.2)
        c = sag(a, b, .22, 13)
        run(M, c, .009, "hose", 6)
        for k in (2, 5, 8, 11):
            p = c[k]
            turnpart(M, [(.016, 0), (.018, -.045), (.012, -.05)], p, Z_, "dark", 10, caps=(True, False))
            turnpart(M, [(.012, -.05), (.026, -.08), (.030, -.105), (.018, -.13), (0, -.136)], p, Z_, "warm", 12, caps=(False, False))


def floor_(M, S):
    c = 3.95

    def art(d):
        shutter(d, [("x", -1.33), ("x", 1.33), ("y", -.25)], None, 5, 5)
        r = np.hypot(d.x, d.y + d.t / 2 - (c - 2.1 - .1 + .0) * K * 0 - 0)          # rings round the middle of the pit, out in front of this piece
        R = np.hypot(d.x, d.y + 2.25 * K)
        for q, w, k in ((1.15, .05, "accent"), (2.35, .05, "decal"), (3.75, .09, "decal")):
            d.paint(k, np.abs(R - q * K) - w * K + .015 * K * noise2(d, .4, int(q * 10)), .95, .003 * K)
        for a in (-60, -30, 0, 30, 60):
            s_, c_ = math.sin(rad(a)), math.cos(rad(a))
            d.paint("decal", np.maximum(np.abs(d.x * c_ - (d.y + 2.25 * K) * s_) - .022 * K, np.maximum(2.40 * K - R, R - 3.7 * K)), .85, .003 * K)
        for a, t in ((-45, "5"), (-15, "10"), (15, "10"), (45, "5")):
            d.text(t, 3.05 * K * math.sin(rad(a)), -2.25 * K + 3.05 * K * math.cos(rad(a)), .34 * K, -a, "decal", .18)
        n = noise2(d, .9, 3)
        d.paint("stain", (n - .1) * K * -.4 + .2 * K, .5, .2 * K)
        g = d.rng.uniform
        for _ in range(7):
            d.paint("stain", blotch(d, g(-.45, .45) * d.w, g(-.45, .4) * d.t, g(.06, .22) * K), .85, .02 * K)
        d.scuffs(90, (.15 * K, .9 * K))
        d.scrapes(40, (.1 * K, .8 * K), (.002 * K, .006 * K))
    pan(M, S, 0, 2.25, 0, 8.0, 4.5, "concrete", art, .24, "up", bev=.02, step=.40)
    cube(M, 0, -1.05, -.12, 2.0, 2.1, .24, "concrete", .01)
    cube(M, 0, .30, -.01, 7.4, .20, .03, "gun", .004)                         # gutter along the wall
    for i in range(62):
        cube(M, -3.65 + .118 * i, .30, .008, .030, .17, .012, "rusty", .002)
    # corners
    g = np.random.default_rng(2)
    for x, f, n, k in ((-3.45, .56, 3, 1), (3.44, .56, 3, 2), (2.76, .55, 1, 3)):       # tyres to fall against
        for i in range(n):
            c = (x + g.normal(0, .03), f + g.normal(0, .03), .012 + .205 * i)
            turnpart(M, [(.185, .012), (.215, 0), (.285, .004), (.312, .018), (.325, .045), (.330, .10), (.325, .155), (.312, .182), (.285, .196), (.215, .20), (.185, .188), (.180, .16), (.225, .14), (.235, .10), (.225, .06), (.180, .04), (.185, .012)], c, Z_, "hose", 34, caps=(False, False))
            for k in range(30):                                               # tread blocks
                a = 2 * math.pi * k / 30 + i
                for z, o in ((.062, 0), (.138, .10)):
                    e, tt = vec(math.cos(a + o), -math.sin(a + o), 0), vec(-math.sin(a + o), -math.cos(a + o), 0)
                    box(M, (g3(*c) + (e * .328 + Z_ * z) * K, e, tt, Z_), (.014 * K, .046 * K, .058 * K), "hose", RT, .003 * K, 1)
    turnpart(M, [(0, 0), (.27, 0), (.285, .02), (.285, .28), (.297, .295), (.285, .31), (.285, .58), (.297, .595), (.285, .61), (.285, .86), (.27, .88), (.24, .87), (0, .87)], (-3.42, 1.30, .01), Z_, "blue2_", 24)
    st = place((-1.62, .62, .01), 20)                                           # stool, bucket, towel
    turnpart(M, [(0, .42), (.17, .42), (.18, .43), (.18, .46), (.17, .47), (0, .47)], st(0, 0, 0), Z_, "wood", 22)
    for i in range(4):
        a = rad(45 + 90 * i)
        run(M, [st(.12 * math.cos(a), .12 * math.sin(a), .42), st(.19 * math.cos(a), .19 * math.sin(a), 0)], .014, "steel", 8)
    turnpart(M, [(.0, .0), (.115, 0), (.12, .01), (.15, .27), (.158, .275), (.158, .29), (.145, .285), (.112, .02), (0, .02)], (-1.32, .95, .01), Z_, "steel", 24, caps=(False, False))
    turnpart(M, [(0, .20), (.133, .20)], (-1.32, .95, .01), Z_, "water", 24, caps=(False, False))
    run(M, [(-1.32 - .15, .95, .29), (-1.32 - .13, 1.06, .36), (-1.32, 1.12, .33), (-1.32 + .13, 1.06, .36), (-1.32 + .15, .95, .29)], .005, "steel", 6, .05)
    draped(M, [(.53, .30), (.56, .478), (.63, .488), (.71, .478), (.75, .25), (.755, .12)], (.63, .30), -1.75, .24, ("towel", "towel"), .012, 4, nu=16, nv=26, fringe=.02)
    # heavy bag on a chain from the truss
    x, f = 3.62, 1.55
    chain(M, [(x, .77, TRUSS), (x, f, 5.0), (x, f, 2.05)], .085, .010, "rusty", bone="bag")
    for i in range(4):
        a = rad(90 * i + 20)
        run(M, [(x, f, 2.06), (x + .17 * math.cos(a), f + .17 * math.sin(a), 1.80)], .007, "steel", 6, bone="bag")
    turnpart(M, [(0, .52), (.10, .52), (.165, .56), (.180, .62), (.188, .85), (.182, 1.10), (.187, 1.12), (.182, 1.14), (.180, 1.45), (.186, 1.47), (.180, 1.49), (.176, 1.72), (.16, 1.79), (.10, 1.80), (0, 1.80)], (x, f, 0), Z_, "bagc", 30, "bag", caps=(False, False))
    for z in (1.02, 1.24):
        turnpart(M, [(.184, -.04), (.190, -.03), (.190, .03), (.184, .04)], (x, f, z), Z_, "tapec", 30, "bag", caps=(False, False))
    talus_ = [(g.uniform(-3.8, 3.8), .18 + abs(g.normal(0, .3)), .005) for _ in range(40)]
    scatter(M, 40, lambda q, it=iter(talus_): next(it), (.02, .07), ("concrete",), 5, .6)


def build_pit_arena():
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("gate", RT, (0, .11, 1.05), (0, .11, 2.05)), ("bag", RT, (3.62, 1.55, 5.0), (3.62, 1.55, 4.5)), ("bell", RT, (1.36, .2, 1.62), (1.36, .2, 1.9))]
    return build_place("The Pit", 4.6, {"pit_wall": lambda M, S: (wall(M, S), gate(M, S), floor_(M, S)), "pit_gallery": lambda M, S: (gallery(M, S), lights(M, S))}, bones, res=850, use=("concrete", "wood", "rusty", "darkglass", "water"),
                       paints={**CRADLE_PAINT, "teal_": ((.075, .205, .200), (.050, .150, .148)), "rust_": ((.300, .130, .060), (.200, .085, .040)), "blue2_": ((.085, .130, .205), (.060, .095, .155)), "white_": ((.60, .58, .53), (.47, .45, .40)), "brass_": ((.55, .38, .12), (.42, .28, .08))},
                       cloths={"flag_r": ((.20, .018, .012), (.40, .045, .030)), "flag_y": ((.36, .22, .02), (.60, .40, .05)), "flag_k": ((.022, .020, .020), (.060, .056, .054)), "towel": ((.46, .44, .40), (.66, .64, .58)), "bagc": ((.085, .034, .018), (.20, .090, .046)), "tapec": ((.20, .20, .20), (.36, .36, .35))},
                       accent=((.56, .040, .022), (.44, .028, .016)), mark=(.66, .64, .58), mark2=(.78, .52, .03), glow=(1.0, .20, .03), concrete=((.170, .166, .158), (.250, .243, .230), (.078, .072, .066)), dusty=.35, dirt=(.060, .050, .040))


if __name__ == "__main__":
    finish(build_pit_arena(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
