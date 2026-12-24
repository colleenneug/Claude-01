# needs: home
# ============================================================================
#  DIVISION SUPPLY POD  (id: supply_pod)   1.5 m tall
#  Armoured drop capsule that has hammered itself into a small crater. Its
#  charges have blown the side panels open: a rack for a weapon, magazines and
#  a medical pouch inside. Beacon on top, scorched shell, parachute behind.
#  Bones: root, door_f (front flap), door_l, door_r, beacon
# ============================================================================
ID = "supply_pod"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
R, Z0, Z1, HOLE, LIFT = .43, .20, 1.12, 1.60, .175                              # radius of the shell, foot and top of the doors, radius of the crater, how much soil lies under it
LEAN = (7, 5)                                                                 # it did not land straight
POD = place((0, 0, LIFT - .115), 0, LEAN[0], LEAN[1])


class Shell:
    """Side of the capsule: t = height, u = degrees to the right of the front; swing: moves it about a hinge."""

    def __init__(self, off=0.0, swing=None):
        self.off, self.swing = off, swing or (lambda p: p)

    def at(self, t, u, r):
        a = rad(u)
        return g3(*POD(*self.swing(np.array((r * math.sin(a), r * math.cos(a), t)))))

    def rr(self, t):
        return R + self.off - .035 * float(smooth(.88, 1.14, t)) - .020 * float(smooth(.40, .16, t))

    def P(self, t, u):
        return self.at(t, u, self.rr(t))

    def C(self, t, u):
        return self.at(t, u, 0)

    def N(self, t, u):
        e = .004
        a, b = self.P(t + e, u) - self.P(t - e, u), self.P(t, u + .4) - self.P(t, u - .4)
        n = unit(np.cross(b, a))
        return n if n @ (self.P(t, u) - self.C(t, u)) > 0 else -n


def swing_down(deg, z=Z0 + .01, f=R - .01):
    """Front flap: falls outward about its lower edge."""
    c, s = math.cos(rad(deg)), math.sin(rad(deg))

    def fn(p):
        y, h = p[1] - f, p[2] - z
        return np.array((p[0], f + y * c + h * s, z - y * s + h * c))
    return fn


def swing_side(deg, u):
    """Side leaf: turns about an upright hinge on its back edge."""
    h = np.array((R * math.sin(rad(u)), R * math.cos(rad(u))))
    c, s = math.cos(rad(deg)), math.sin(rad(deg))

    def fn(p):
        d = np.array(p[:2]) - h
        return np.array((h[0] + d[0] * c + d[1] * s, h[1] - d[0] * s + d[1] * c, p[2]))
    return fn


FRONT = swing_down(104)
LEFT = swing_side(-74, -128)
RIGHT = swing_side(58, 128)
HALF = 40


def door_art(words, num, burn):
    def art(d):
        g = d.rng.uniform
        d.groove(np.abs(d.rim - .040 * K), .0035 * K, .0016)
        if num:
            d.raise_(d.box(0, .10 * K, .20 * K, .24 * K, 0, .03 * K), .0030, .003)
        if num:
            d.text(num, 0, .10 * K, .16 * K, 0, "decal", .19)
        for i, w in enumerate(words):
            d.text(w, 0, (-.075 - .055 * i) * K, .034 * K, 0, "decal", .17)
        hazard(d, np.abs(d.y + d.t / 2 - .085 * K) - .028 * K, .11)
        d.bolts(.020 * K, .0075 * K)
        for x, y, r in burn:
            d.paint("stain", blotch(d, x * K, y * K, r * K), .9, .10 * K)
        d.scrapes(30, (.03 * K, .18 * K), (.0006 * K, .0022 * K))
        d.scuffs(14, (.05 * K, .25 * K))
        flake(d, .26, .10, "trim", streaks=0)
    return art


def capsule(M, S):
    q = POD
    up = unit(np.array(g3(*q(0, 0, 1))) - np.array(g3(*q(0, 0, 0))))
    o = lambda z: q(0, 0, z)
    # heat shield, crushed on one side, and the ring of retro nozzles
    turnpart(M, [(0, -.030), (.16, -.022), (.30, .012), (.395, .070), (.432, .125), (.436, .150), (.425, .168), (.40, .176)], o(0), up, "burntm", 40)
    turnpart(M, [(.40, .160), (.428, .172), (.432, .182), (.432, .198), (.420, .206), (.34, .208), (.10, .208)], o(0), up, "steel", 40)
    # floor and roof of the bay, back spine
    turnpart(M, [(0, .214), (.36, .214), (.392, .222), (.394, .238), (.38, .246), (0, .246)], o(0), up, "gun", 36)
    turnpart(M, [(0, 1.095), (.355, 1.095), (.372, 1.103), (.374, 1.118), (.36, 1.128), (.2, 1.13)], o(0), up, "gun", 36)
    s = Shell()
    # four posts between the doors
    for u in (-44, 44, -136, 136):
        w = 5.2
        plate(M, s, (Z0 + .008, Z1 + .02), (u - w, u + w), -.052 * K, .054 * K, "gun", RT, bev=.005 * K, step=.10 * K, lip=.012 * K, art=lambda d: ([d.sink(d.disc(0, y * K, .012 * K), .006, .002) for y in (-.36, -.18, 0, .18, .36)], d.scuffs(6, (.03 * K, .1 * K)), d.paint("stain", d.box(0, d.t / 2, d.w, .30 * K), .8, .15 * K)), seed=int(200 + u))
        for z in (.30, .66, 1.02):                                            # spent explosive bolts
            a = rad(u)
            p = q((R + .001) * math.sin(a), (R + .001) * math.cos(a), z)
            n = np.array(g3(*q(math.sin(a), math.cos(a), 0))) - np.array(g3(*q(0, 0, 0)))
            turnpart(M, [(.016, 0), (.016, .010), (.011, .016), (.008, .016), (.007, .006), (0, .006)], p, unit(n), "burntm", 14)
    # back wall stays shut
    plate(M, s, (Z0 + .012, Z1 + .012), (141.8, 218.2), 0, .020 * K, "enamel", RT, bev=.007 * K, step=.045 * K, lip=.012 * K, art=door_art(("DIVISION", "SUPPLY"), "7", [(.0, .40, .22), (-.2, -.3, .10)]), seed=31)
    i = Shell(-.004)                                                          # its ribbed liner, seen through the open bay
    n0 = i.N
    i.N = lambda t, w: -n0(t, w)
    plate(M, i, (Z0 + .016, Z1 + .008), (217.6, 142.4), 0, .010 * K, "gun", RT, bev=.004 * K, step=.07 * K, lip=.008 * K, seed=391, art=lambda d: ([d.raise_(np.abs(d.y - y * K) - .012 * K, .007, .006) for y in (-.30, -.10, .10, .30)], d.scuffs(6, (.05 * K, .20 * K))))
    # shoulder: armoured collar, then the empty parachute well with its torn rim
    col = Shell()
    col.rr = lambda t: .398 - .165 * float(smooth(1.12, 1.33, t)) ** 1.3
    for i in range(6):
        plate(M, col, (1.135, 1.300), (60 * i + 1.2, 60 * i + 58.8), 0, .024 * K, "enamel", RT, bev=.007 * K, step=.045 * K, lip=.012 * K, art=lambda d, i=i: (d.groove(np.abs(d.rim - .022 * K), .003 * K, .0014), d.paint("accent", d.box(0, 0, .034 * K, .09 * K)) if i % 2 else (d.text("TOP", 0, 0, .040 * K, 0, "decal", .18) if i == 0 else d.sink(d.box(0, 0, .12 * K, .012 * K, 0, .006 * K), .006, .002)), d.bolts(.013 * K, .006 * K), d.paint("stain", d.box(0, d.t / 2, d.w, .10 * K), .8, .06 * K), d.scuffs(8, (.03 * K, .12 * K)), flake(d, .3, .08, "trim", streaks=0)), seed=60 + i)
        a = rad(60 * i)
        run(M, [q(r * math.sin(a), r * math.cos(a), z) for r, z in ((.402, 1.140), (.385, 1.19), (.33, 1.255), (.268, 1.31))], .013, "gun", 8)
    turnpart(M, [(.30, 1.275), (.292, 1.312), (.284, 1.318), (.262, 1.316), (.255, 1.300), (.255, 1.17), (0, 1.17)], o(0), up, "steel", 36, caps=(False, False), drawn=True)
    # beacon on its mast out of the well
    turnpart(M, [(.085, 1.17), (.085, 1.20), (.060, 1.215), (.034, 1.225), (.030, 1.36), (.052, 1.372), (.056, 1.380), (.056, 1.392), (0, 1.394)], o(0), up, "gun", 24)
    for i in range(3):
        a = rad(120 * i + 30)
        run(M, [q(.032 * math.cos(a), .032 * math.sin(a), 1.33), q(.19 * math.cos(a), .19 * math.sin(a), 1.178)], .007, "steel", 7)
    turnpart(M, [(.0, 1.392), (.040, 1.392), (.041, 1.400), (.041, 1.448), (.036, 1.462), (.022, 1.472), (0, 1.475)], o(0), up, "beacon", 24, "beacon", wear=False)
    for i in range(4):
        a = rad(90 * i + 45)
        run(M, [q(.050 * math.cos(a), .050 * math.sin(a), 1.390), q(.050 * math.cos(a), .050 * math.sin(a), 1.455), q(.030 * math.cos(a), .030 * math.sin(a), 1.488), q(0, 0, 1.494)], .0042, "steel", 6, .02)
    turnpart(M, [(0, 1.486), (.014, 1.487), (.015, 1.494), (.010, 1.500), (0, 1.501)], o(0), up, "steel", 12)
    run(M, [q(.075, -.02, 1.19), q(.09, -.03, 1.23), q(.052, -.015, 1.27), q(.034, -.005, 1.33)], .005, "hose", 7, .02)


def doors(M, S):
    b = {"door_f": (Shell(0, FRONT), 0, [(0, .42, .20), (.15, -.35, .10)], ("DIVISION", "ARMS"), "7"), "door_l": (Shell(0, LEFT), -90, [(-.1, .42, .2)], ("DOCTRINE", "ISSUE"), ""), "door_r": (Shell(0, RIGHT), 90, [(.1, .40, .2)], ("STAND", "CLEAR 5 M"), "")}
    for bone, (s, u, burn, words, num) in b.items():
        plate(M, s, (Z0 + .012, Z1 + .012), (u - HALF + 1, u + HALF - 1), 0, .020 * K, "enamel", bone, bev=.007 * K, step=.045 * K, lip=.012 * K, art=door_art(words, num, burn), seed=int(170 + u))
        # inside: ribbed liner, foam strips, the sheared halves of the bolts
        i = Shell(-.004, s.swing)
        n0 = i.N
        i.N = lambda t, w, n0=n0: -n0(t, w)
        plate(M, i, (Z0 + .030, Z1 - .004), (u + HALF - 3, u - HALF + 3), 0, .010 * K, "gun", bone, bev=.004 * K, step=.07 * K, lip=.008 * K, art=lambda d: ([d.raise_(np.abs(d.y - y * K) - .012 * K, .007, .006) for y in (-.33, -.165, 0, .165, .33)], d.scuffs(8, (.04 * K, .15 * K)), d.bolts(.018 * K, .006 * K), d.paint("stain", d.box(0, -.3 * K, d.w, .2 * K), .5, .1 * K)), seed=int(290 + u))
        for e in (-1, 1):
            for z in (.30, .66, 1.02):
                p, n = s.P(z, u + e * (HALF - 3.4)), s.N(z, u + e * (HALF - 3.4))
                M_ = tuple(np.array((p[0], -p[1], p[2])) / K)
                turnpart(M, [(.017, .018), (.017, .026), (.012, .031), (0, .031)], M_, n, "steel", 6, bone)
    # hinges
    for k in (-.17, 0, .17):
        turnpart(M, [(0, -.030), (.017, -.030), (.017, .030), (0, .030)], POD(k, R + .004, Z0 + .004), unit(np.array(g3(*POD(1, 0, 0))) - np.array(g3(*POD(0, 0, 0)))), "steel", 14)
    for u in (-129, 129):
        for z in (.32, .66, 1.00):
            turnpart(M, [(0, -.035), (.016, -.035), (.016, .035), (0, .035)], POD((R + .012) * math.sin(rad(u)), (R + .012) * math.cos(rad(u)), z), unit(np.array(g3(*POD(0, 0, 1))) - np.array(g3(*POD(0, 0, 0)))), "steel", 14)
    # gas struts of the front flap, one of them snapped
    a, e = POD(.335, .22, .62), POD(*FRONT(np.array((.24, .38, .74))))
    a, e = np.array(a), np.array(e)
    run(M, [tuple(a), tuple(a + (e - a) * .55)], .011, "gun", 10)
    run(M, [tuple(a + (e - a) * .53), tuple(e)], .006, "steel", 9)
    a = np.array(POD(-.335, .22, .62))
    run(M, [tuple(a), tuple(a + (.02, .10, -.22))], .011, "gun", 10)


def rack(M, S):
    """Spine with two cradles, the doctrine weapon's empty clips, magazines, grenades, a pouch."""
    q = POD
    X, F, Z = q.X, q.F, q.Z
    B = lambda x, f, z, w, l, h, mat, bev=.004, seg=2, **k: box(M, (g3(*q(x, f, z)), X, F, Z), (w * K, l * K, h * K), mat, RT, bev * K, seg, **k)
    B(0, -.20, .67, .30, .055, .84, "gun", .008)
    for x in (-.185, .185):
        B(x, -.17, .67, .030, .030, .84, "steel", .003, 1)
    # pale liner behind the weapon, with its shape painted on it
    face(M, S, g3(*q(0, -.1705, .66)), X, Z, .285 * K, .76 * K, "liner", lambda d: (d.groove(np.abs(d.rim - .012 * K), .002 * K, .0014), d.text("SERVICE RIFLE", -.105 * K, .02 * K, .024 * K, 90, "decal", .18), hazard(d, np.abs(d.y + d.t / 2 - .032 * K) - .012 * K, .06), d.bolts(.010 * K, .005 * K), d.scuffs(14, (.04 * K, .2 * K)), d.paint("stain", blotch(d, .05 * K, .34 * K, .14 * K), .7, .08 * K)), .006 * K, bone=RT, bev=.0016 * K, step=.08 * K, lip=.006 * K)
    # the rifle standing in it, side-on: receiver, handguard, barrel, stock, sight, magazine
    f = -.105
    R_ = lambda pts, th, mat, bev=.005: prism(M, [(x, z) for x, z in pts], X, Z, th, q(0, f - th / 2, 0), mat, bev, 2)
    R_([(-.030, .545), (.030, .535), (.034, .600), (.030, .775), (-.026, .775), (-.030, .700)], .044, "dark", .006)
    R_([(-.024, .772), (.026, .772), (.022, .930), (-.018, .930)], .040, "olive_", .006)
    for z in (.795, .825, .855, .885):
        B(0, f, z, .052, .046, .010, "gun", .002, 1)
    turnpart(M, [(.0090, 0), (.0090, .105), (.0130, .107), (.0130, .150), (.0095, .154), (.0055, .150), (.0055, .10)], q(.002, f, .928), Z, "steel", 16)
    R_([(-.026, .300), (.046, .286), (.044, .330), (.020, .430), (.022, .545), (-.024, .548), (-.020, .420), (-.028, .340)], .034, "olive_", .007)
    R_([(-.030, .286), (.050, .270), (.047, .292), (-.027, .304)], .036, "hose", .004)
    R_([(.026, .556), (.105, .528), (.114, .560), (.032, .592)], .030, "hose", .007)
    R_([(.028, .640), (.120, .618), (.142, .676), (.134, .690), (.030, .700)], .024, "steel", .004)
    run(M, [q(.034, f, .600), q(.062, f, .590), q(.066, f, .620), q(.034, f, .636)], .0035, "steel", 8, .012)
    R_([(-.056, .640), (-.030, .632), (-.030, .770), (-.056, .760)], .030, "gun", .006)
    turnpart(M, [(.0135, 0), (.0170, .004), (.0170, .012), (.0120, .012), (.0110, .005), (0, .005)], q(-.045, f, .760), Z, "cyanl", 16)
    for z in (.575, .720):
        turnpart(M, [(.006, 0), (.006, .002), (0, .003)], q(.0, f + .0222, z), F, "steel", 10)
    for z, w in ((.455, .10), (.910, .085)):                                   # cradles
        for s in (-1, 1):
            prism(M, [(-.17, -.030), (-.02, -.030), (.0, -.012), (.0, .030), (-.17, .030)], F, Z, .016, q(s * w / 2 - .008, 0, z), "yellow_", .004, 2)
        B(0, -.165, z, w, .030, .060, "yellow_", .004)
    B(.0, .004, .455, .118, .010, .030, "hose", .004)
    # left: four magazines in a comb; right: three grenades and a pouch
    for i in range(4):
        z = .36 + .115 * i
        if i == 2:
            B(-.225, -.09, z - .045, .075, .14, .010, "steel", .002, 1)
            continue
        B(-.225, -.075, z, .026, .125, .072, "gun", .004)
        B(-.225, .0, z, .022, .030, .064, "steel", .004)
        B(-.225, -.09, z - .045, .075, .14, .010, "steel", .002, 1)
    for i in range(3):
        z = .84 + .085 * i if i < 2 else .84
        p = q(.215, -.07 + (0 if i < 2 else .075), z)
        turnpart(M, [(0, -.034), (.020, -.032), (.029, -.018), (.030, .010), (.022, .026), (.010, .030), (.010, .040), (0, .041)], p, Z, "olive_", 18)
        turnpart(M, [(.0302, -.008), (.0312, -.006), (.0312, .000), (.0302, .002)], p, Z, "yellow_", 18, caps=(False, False))
    B(.215, -.055, .792, .085, .155, .010, "steel", .002, 1)
    c = place(q(.215, -.030, .52), 0, LEAN[0], LEAN[1])
    cushion(M, c, .135, .115, .19, "pouch", .75, None, 5, n=14)
    face(M, S, g3(*q(.215, .030, .53)), X, Z, .070 * K, .070 * K, "white_", lambda d: d.paint("rubber", np.minimum(d.box(0, 0, .016 * K, .048 * K), d.box(0, 0, .048 * K, .016 * K))), .002 * K, bone=RT, bev=.0006 * K, step=.03 * K, lip=.004 * K)
    B(.215, -.05, .405, .10, .14, .012, "steel", .002, 1)
    for x in (-.30, .30):                                                     # inside lamps
        B(x * .86, -.02, 1.085, .10, .030, .014, "whitel", .003, 1)
    face(M, S, g3(*q(0, -.170, 1.03)), X, Z, .20 * K, .070 * K, "dark", lambda d: (d.text("SIGN FOR IT", 0, .012 * K, .018 * K, 0, "decal", .18), d.text("7 / 40", 0, -.016 * K, .015 * K, 0, "decal", .17)), .003 * K, bone=RT, bev=.0008 * K, step=.05 * K, lip=.004 * K)


def hole_(x, f):
    """Shape of the ground: bowl, thrown-up rim, clods."""
    r = math.hypot(x, f + .02)
    a = math.atan2(f, x)
    rim = .86 + .07 * math.sin(3 * a + 1) + .04 * math.sin(7 * a)
    z = -.165 * float(1 - smooth(.34, rim, r))
    z += (.150 + .040 * math.sin(5 * a + 2) + .025 * math.sin(11 * a)) * math.exp(-((r - rim - .05) / .17) ** 2)
    n = float(fbm(np.array([[x * 5, f * 5, 0]]), 4, 3)[0])
    z += .020 * n * (1 - .7 * float(smooth(1.1, HOLE, r))) + .004 + LIFT * float(1 - smooth(1.02, HOLE * .95, r))      # it stands on flat ground: the bank runs out to nothing
    # the front flap came down hard: it pressed the rim flat under itself and pushed the soil out to both sides
    p0, p1 = np.array(POD(0, R, Z0)), np.array(POD(*FRONT(np.array((0, R, Z1)))))
    t = (f - p0[1]) / (p1[1] - p0[1])
    low = p0[2] + t * (p1[2] - p0[2]) + min(x * x / (2 * R), .16) - .055
    w = float(1 - smooth(.40, .56, abs(x))) * float(smooth(-.10, .05, t)) * float(1 - smooth(1.04, 1.16, t))
    side = math.exp(-((abs(x) - .56) / .07) ** 2) * float(smooth(.25, .5, t)) * float(1 - smooth(.95, 1.1, t))
    return z + w * min(0, low - z) + .035 * side


def crater(M, S):
    def edge(u, v):
        a, b = 2 * u - 1, 2 * v - 1
        x, f = a * math.sqrt(1 - b * b / 2), b * math.sqrt(1 - a * a / 2)
        t = math.atan2(f, x)
        k = HOLE * (1 + .05 * math.sin(4 * t) + .04 * math.sin(9 * t + 1))
        return x * k, f * k
    field(M, 0, 0, 0, 0, hole_, "burnsoil", 50, 50, edge=edge, base=-.012)
    g = np.random.default_rng(8)

    def ring(g):
        a, r = g.uniform(0, 6.283), abs(g.normal(.92, .16))
        x, f = r * math.cos(a), r * math.sin(a)
        return x, f, hole_(x, f) + .008
    scatter(M, 40, ring, (.025, .11), ("clod", "clod", "rock"), 12, cuts=1)
    for i, (a, r, s) in enumerate(((.3, .98, .20), (1.15, 1.10, .16), (2.6, .95, .22), (3.6, 1.12, .17), (5.4, 1.05, .19), (4.5, .98, .15))):
        x, f = r * math.cos(a), r * math.sin(a)
        slabpiece(M, (x, f, hole_(x, f) + .035), s * 1.25, s, .045, "concrete", 20 + i, g.uniform(0, 360), g.uniform(-32, 32), g.uniform(-32, 32), 7, rebar=0)


def chute(M, S):
    """The canopy came down over the rim behind and tangled in its own lines."""
    w, l = 2.75, 2.05
    P, F, flat = crumpled(w, l, 46, 34, (.30, -1.22), (.64, .62), .95, 14, .085, 20)
    bodies = []
    gx = np.linspace(-2.4, 2.4, 34)
    V = [(x, f, min(hole_(x, f), .4) if math.hypot(x, f) < HOLE else .0) for f in gx for x in gx]
    n = len(gx)
    Q = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i)[::-1] for j in range(n - 1) for i in range(n - 1)]
    bodies.append((V, Q))
    m = 16                                                                    # the capsule itself
    T = [POD(.45 * math.sin(2 * math.pi * i / m), .45 * math.cos(2 * math.pi * i / m), z) for z in (.05, 1.32) for i in range(m)]
    bodies.append((T, [(i, i + m, (i + 1) % m + m, (i + 1) % m)[::-1] for i in range(m)] + [tuple(range(m, 2 * m))[::-1], tuple(range(m))]))
    P = drop_cloth(P, F, bodies, 66, stiff=1.4, weight=.3, gap=.010, floor=.002, seed=4, grip=30.0)
    P, F, flat = finer(P, F, flat)
    cols = {"chute_a": [], "chute_b": []}
    for f in faced(P, F):
        u = sum(flat[v][0] for v in f) / len(f)
        cols["chute_b" if int((u + w) / .34) % 3 == 0 else "chute_a"].append(f)
    for mat, fs in cols.items():
        used = sorted({v for f in fs for v in f})
        k = {v: i for i, v in enumerate(used)}
        M.add([g3(*P[v]) for v in used], [tuple(k[v] for v in f) for f in fs], [[(flat[v][0] * K, flat[v][1] * K) for v in f] for f in fs], mat, RT)
    # lines from the well to the canopy
    g = np.random.default_rng(31)
    for i in range(9):
        a = rad(-60 + 15 * i + 180)
        s = np.array(POD(.262 * math.sin(a), .262 * math.cos(a), 1.318))
        e = P[int(g.integers(0, len(P)))] + np.array((0, 0, .012))
        mid = np.array(((s[0] + e[0]) / 2 + g.normal(0, .06), min(-.56, (s[1] + e[1]) / 2 + g.normal(0, .05)), 0))
        mid[2] = hole_(mid[0], mid[1]) + g.uniform(.05, .45)
        o = np.array(POD(.46 * math.sin(a), .46 * math.cos(a), 1.10))
        run(M, [tuple(s), tuple(s + (0, -.03, .02)), tuple(o + (0, -.03, 0)), tuple(mid), tuple(e)], .0030, "cordw", 5, .12)
    for i in range(4):                                                        # and the ones that snapped
        a = g.uniform(2.6, 5.6)
        x, f = 1.0 * math.cos(a), 1.0 * math.sin(a)
        pts = []
        for k in range(10):
            x, f = x + g.normal(.02, .05), f + g.normal(0, .05)
            pts.append((x, f, hole_(x, f) + .012))
        run(M, pts, .0030, "cordw", 5, .03)


def build_supply_pod():
    def cloth_(a, b):
        def make(G):
            def fn(N):
                n = N.noise(4, 5, .6)
                w = N.math("SINE", N.mul(N.xyz()[0], 2400))
                col = N.mix(n, a, b)
                col = N.mix(N.mul(N.step(.54, .72, N.noise(7, 6, .65)), .6), col, (.10, .080, .055))
                return dict(color=col, rough=.70, metal=0.0, height=N.add(N.mul(w, .00010), N.mul(N.noise(14, 3), .0012)), round=0)
            return fn
        return make
    def burnt(G):
        soil = _soil(G)

        def fn(N):
            r = soil(N)
            c = N.xyz()
            d = N.math("SQRT", N.add(N.mul(c[0], c[0]), N.mul(c[1], c[1])))
            v = N.n("ShaderNodeCombineXYZ")
            N.put(v.inputs[0], N.mul(N.math("ARCTAN2", c[1], c[0]), 2.2)), N.put(v.inputs[1], N.mul(d, .7))
            ray = N.noise(1, 4, .6, v.outputs[0])                             # thrown outward in tongues
            k = N.mul(N.sub(1.0, N.step(.78 * K, 1.75 * K, N.add(d, N.mul(N.sub(ray, .5), 2.6 * K)))), .90)
            r["color"] = N.mix(k, r["color"], (.013, .011, .010))
            return r
        return fn
    NATURE["burnsoil"] = burnt
    NATURE["chute_a"], NATURE["chute_b"] = cloth_((.62, .60, .54), (.52, .50, .44)), cloth_((.60, .16, .022), (.48, .12, .018))
    paints = {"yellow_": ((.60, .37, .030), (.48, .28, .022)), "white_": ((.60, .60, .57), (.48, .48, .46)), "olive_": ((.085, .100, .045), (.062, .074, .034)), "pouch": ((.105, .110, .070), (.076, .080, .052)), "cordw": ((.55, .53, .46), (.42, .40, .35)), "burntm": ((.050, .044, .040), (.022, .020, .019)), "liner": ((.36, .37, .36), (.28, .29, .28)), "clod": ((.090, .066, .044), (.060, .043, .029))}
    bones = [(RT, None, (0, 0, 0), (0, 0, .5)), ("door_f", RT, POD(0, R, Z0), POD(*FRONT(np.array((0, R, Z1))))), ("door_l", RT, POD(R * math.sin(rad(-128)), R * math.cos(rad(-128)), .3), POD(R * math.sin(rad(-128)), R * math.cos(rad(-128)), 1.0)), ("door_r", RT, POD(R * math.sin(rad(128)), R * math.cos(rad(128)), .3), POD(R * math.sin(rad(128)), R * math.cos(rad(128)), 1.0)), ("beacon", RT, POD(0, 0, 1.392), POD(0, 0, 1.5))]
    return build_place("Supply Pod", 1.60, {"pod_shell": lambda M, S: (capsule(M, S), doors(M, S), rack(M, S)), "pod_ground": lambda M, S: (crater(M, S), chute(M, S))}, bones, res=1500, use=("burnsoil", "rock", "concrete", "chute_a", "chute_b"), paints=paints,
                       lamps_={"beacon": (.10, .75, 1.0), "cyanl": (.12, .75, 1.0), "whitel": (.80, .92, 1.0)}, paint=((.255, .285, .295), (.185, .210, .220)), mark=(.70, .72, .70), accent=((.620, .380, .030), (.500, .290, .024)), soil=((.056, .041, .028), (.100, .074, .050), (.034, .025, .018)), wear=.007, grime=.95, dusty=.35)


if __name__ == "__main__":
    finish(build_supply_pod(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
