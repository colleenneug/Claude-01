# needs: home
# ============================================================================
#  RANGE TARGET  (id: range_target)   50 cm steel plate on a spring hinge
#  White plate with a red centre, shot to pieces: real dents, splashed lead and
#  chipped paint. Heavy coil spring, tripod of angle steel, one sandbag.
#  Bones: root, plate (falls back when it is hit)
# ============================================================================
ID = "range_target"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
R, TZ, HZ, TH = .25, 1.13, .70, .012                                            # plate radius, its middle, the hinge, plate thickness
g_ = np.random.default_rng(14)
HITS = [(x, y, r) for x, y, r in zip(np.clip(g_.normal(0, .085, 34), -.22, .22), np.clip(g_.normal(.0, .085, 34), -.22, .22), g_.uniform(.0060, .0105, 34)) if x * x + y * y < .225 ** 2]
HITS += [(-.10, -.02, .017), (.045, .055, .018), (.02, -.075, .015)]


def plate_(M, S):
    b = "plate"
    # disc with a real dish where the big rounds struck; its own sheet front and back
    for side, f0, mat in ((1, TH / 2, "white_"), (-1, -TH / 2, "gun")):
        plate(M, Disc(side, f0), (-1, 1), (-1, 1), 0, .0012 * K, mat, b, art=front if side > 0 else rear, bev=.0003 * K, step=.022 * K, lip=.002 * K, seed=5)
    turnpart(M, [(R - .0012, -TH / 2), (R, -TH / 2 + .0012), (R, TH / 2 - .0012), (R - .0012, TH / 2)], (0, 0, TZ), MUZZLE, "steel", 64, b, caps=(False, False))
    # arm bolted to the back, runs down to the hinge
    prism(M, [(-.030, -.165), (.030, -.165), (.042, .02), (.036, .12), (.0, .135), (-.036, .12), (-.042, .02)], X_, Z_, .010, (0, -TH / 2 - .0102, TZ), "steel", .0015, 1, b)
    prism(M, [(-.030, HZ - .005), (.030, HZ - .005), (.030, TZ - R - .010), (.030, TZ - .16), (-.030, TZ - .16)], X_, Z_, .012, (0, -TH / 2 - .0122, 0), "steel", .0015, 1, b)
    for s in (-1, 1):
        prism(M, [(-.030, 0), (.004, 0), (-.004, .22), (-.012, .22)], MUZZLE, Z_, .008, (s * .020 + .004, -TH / 2 - .006, HZ + .02), "steel", .001, 1, b)
    bolts_on(M, [(a, -TH / 2 - .0118, TZ + z) for a, z in ((0, .09), (-.018, .02), (.018, .02), (0, -.06), (-.015, -.135), (.015, -.135))], BACK, .0095, .009, bone=b)
    bolts_on(M, [(a, TH / 2 - .0005, TZ + z) for a, z in ((0, .09), (0, -.06))], MUZZLE, .010, .0045, bone=b)
    # hinge barrel
    turnpart(M, [(.013, -.034), (.016, -.031), (.016, .031), (.013, .034)], (0, -.004, HZ), X_, "steel", 20, b, caps=(False, False))


class Disc:
    """The round face as a stretched square, so that one picture covers it without a seam; big rounds really dish it."""

    def __init__(self, side, f):
        self.s, self.f = side, f

    def P(self, t, u):
        x, y = R * u * math.sqrt(max(0, 1 - t * t / 2)), R * t * math.sqrt(max(0, 1 - u * u / 2))
        return g3(x * self.s, self.f + sum(-r * .60 * math.exp(-((x * self.s - a) ** 2 + (y - c) ** 2) / (r * 2.0) ** 2) for a, c, r in HITS[-3:]), TZ + y)

    def C(self, t, u):
        return self.P(t, u) - MUZZLE * float(self.s) * .05

    def N(self, t, u):
        return MUZZLE * float(self.s)


def hit(d, x, y, r, deep=1.0):
    q = d.disc(x * K, y * K, r * K)
    d.sink(q, .0030 * K * deep * r / .008, r * .55 * K)
    d.raise_(np.abs(q - r * .10 * K) - r * .10 * K, .0008 * K, r * .10 * K)
    sp = blotch(d, x * K, y * K, r * 1.65 * K, 1.4)
    d.paint("trim", sp, 1.0)
    for k in range(int(d.rng.integers(4, 9))):                                # lead spray
        a = d.rng.uniform(0, 6.283)
        L = r * d.rng.uniform(2.2, 5.0)
        d.paint("cut", d.path([((x + r * 1.1 * math.cos(a)) * K, (y + r * 1.1 * math.sin(a)) * K), ((x + L * math.cos(a)) * K, (y + L * math.sin(a)) * K)]) - .0006 * K, .5, .0008 * K)
    d.paint("cut", q + r * .45 * K, .7, r * .4 * K)


def round_(d):
    """The sheet is a stretched square: x is already true distance, y still has to follow the curve of the plate."""
    t = np.clip(d.y / (d.t / 2), -1, 1)
    u = np.clip(d.x / (R * K * np.sqrt(1 - t * t / 2)), -1, 1)
    d.y = (R * K * t * np.sqrt(1 - u * u / 2)).astype(np.float32)


def front(d):
    round_(d)
    c = np.hypot(d.x, d.y)
    d.paint("accent", c - .075 * K, 1.0, .0006)
    d.paint("accent", np.abs(c - .1625 * K) - .0075 * K, .85, .0006)
    d.m["tone"] = noise2(d, .12) * .8
    flake(d, .30, .05, "trim", v=.9, streaks=0)
    for _ in range(26):                                                       # chips
        a, r = d.rng.uniform(0, 6.283), .25 * math.sqrt(d.rng.uniform(.3, 1))
        d.paint("trim", blotch(d, r * math.cos(a) * K, r * math.sin(a) * K, d.rng.uniform(.002, .007) * K, 1.4), 1.0)
    d.paint("trim", -(c - (R - .0035) * K) + .0035 * K * (noise2(d, .02) - .5) * 2, .9)
    for x, y, r in HITS:
        hit(d, x, y, r)
    weep(d, "run", [(HITS[i][0], HITS[i][1]) for i in (0, 3, 7, 11)], (.03, .10), (.0012, .003), .8)
    d.stain(0, -.18 * K, .09 * K, .8)


def rear(d):
    round_(d)
    for x, y, r in HITS[-3:]:
        d.raise_(d.disc(-x * K, y * K, r * 1.2 * K), .003 * K, r * .9 * K)
    d.scuffs(12, (.02 * K, .1 * K))


def stand(M, S):
    # head block with the hinge cheeks and the spring
    cube(M, 0, -.004, HZ - .075, .110, .080, .060, "enamel", .006, 2)
    for s in (-1, 1):
        prism(M, [(-.036, -.050), (.028, -.050), (.022, .016), (.010, .026), (-.018, .026), (-.030, .014)], MUZZLE, Z_, .009, (s * .046 + .0045, -.004, HZ), "steel", .0015, 1)
        turnpart(M, [(0, 0), (.0115, 0), (.0115, .007), (.009, .009), (0, .009)], (s * .0510, -.004, HZ), X_ * s, "steel", 6)
    run(M, [(-.054, -.004, HZ), (.054, -.004, HZ)], .0075, "steel", 12)
    n, turns = 150, 11                                                        # coil spring behind the arm: pulls the plate up again
    a, c = np.array((0, -.075, HZ - .115)), np.array((0, -.052, HZ + .085))
    ax = unit(vec(*(c - a) * (1, -1, 1)))
    u_ = X_
    v_ = np.cross(ax, u_)
    P = []
    for i in range(n + 1):
        t = i / n
        k = 2 * math.pi * turns * t
        o = (u_ * math.cos(k) + v_ * math.sin(k)) * .019
        q = a + (c - a) * (.08 + .84 * t)
        P.append((q[0] + o[0], q[1] - o[1], q[2] + o[2]))
    soft = lambda t: min(1, max(0, 1.12 * t - .06)) ** 2 * (3 - 2 * min(1, max(0, 1.12 * t - .06)))
    run(M, P, .0034, "spring", 7, weights=lambda t: {"plate": soft(t), RT: 1 - soft(t)} if 0 < soft(t) < 1 else {("plate" if soft(t) else RT): 1.0})  # squashes as the plate falls back
    for q, s in ((a, 1), (c, -1)):
        turnpart(M, [(.024, 0), (.024, .008), (.012, .012), (.012, .030), (0, .030)], tuple(q), ax * s, "steel", 20, RT if s > 0 else "plate")
    cube(M, 0, -.056, HZ - .125, .040, .060, .012, "steel", .002)
    cube(M, 0, -.034, HZ + .088, .034, .058, .010, "steel", .002, bone="plate")
    # number tag, hit counter with a cable
    pan(M, S, 0, .0368, HZ - .075, .090, .046, "yellow_", lambda d: (d.text("LANE 3", 0, .006 * K, .0150 * K, 0, "decal"), d.text("50 M", 0, -.012 * K, .0085 * K, 0, "decal"), flake(d, .25, .03, "trim", streaks=0)), .0012, bev=.0003)
    cube(M, .115, -.010, HZ - .095, .075, .055, .110, "blue", .008, 3)
    pan(M, S, .115, .0178, HZ - .085, .055, .050, "screen", lambda d: (d.paint("glow", -np.ones_like(d.x), .10), d.text("37", 0, .004 * K, .0230 * K, 0, "glow", .18), d.text("HITS", 0, -.0165 * K, .0055 * K, 0, "glow", .18)), .0010, bev=.0003, step=.05)
    drum(M, (.095, .0175, HZ - .128), MUZZLE, .0035, .0025, "green", 12, .0006)
    drum(M, (.132, .0175, HZ - .128), MUZZLE, .0060, .0030, "black_", 16, .0008)
    run(M, [(.115, -.010, HZ - .150), (.115, -.012, HZ - .22), (.150, .02, HZ - .42), (.245, .10, .10), (.300, .16, .007), (.36, .30, .005), (.30, .42, .005)], .0034, "black_", 8, .05)
    # tripod: angle steel, bolted knees, spreader, ground spikes
    for i, a_ in enumerate((90, 210, 330)):
        d = np.array((math.cos(rad(a_)), math.sin(rad(a_))))
        top_, foot = np.array((*(d * .040), HZ - .10)), np.array((*(d * .36), .020))
        beam(M, tuple(top_), tuple(foot), .038, .038, "enamel", "L", .0045, bev=.0008)
        p = top_ + (foot - top_) * .10
        bolts_on(M, [tuple(p + np.array((*(d * .012), .0)))], unit(vec(d[0], -d[1], .5)), .009, .008)
        cube(M, foot[0], foot[1], .006, .085, .085, .010, "steel", .002, yaw=a_)
        q = place((foot[0], foot[1], .0), a_ - 90)
        for s in (-1, 1):
            c_ = q(s * .028, .012, .011)
            turnpart(M, [(.0090, 0), (.0090, .006), (.0060, .008), (.0060, .010), (0, .011)], c_, Z_, "steel", 10)
        m = top_ + (foot - top_) * .62
        run(M, [tuple(m), (0, 0, m[2] + .02)], .0055, "steel", 8)
    drum(M, (0, 0, HZ - .118 - .62 * (HZ - .12) + .01), Z_, .020, .024, "steel", 16, .003)
    # sandbag on the back leg, brass on the ground
    q = place((.318, -.175, .070), 28, 0, 0)
    cushion(M, q, .36, .21, .120, "sack", .10, None, 4, ((.02, .0, .09, .012),), .0055, 26, slump=.35)
    run(M, [q(-.168, .0, .0), q(-.198, .01, .006), q(-.215, .03, .0)], .009, "sack", 8, .01)
    turnpart(M, [(.013, -.004), (.015, 0), (.013, .004)], q(-.176, .003, .001), q.X, "cord_", 12)
    g = np.random.default_rng(8)
    for i in range(12):
        x, f, w = g.uniform(-.40, .10), g.uniform(.16, .46), g.uniform(0, 360)
        c = place((x, f, .0049), w)
        turnpart(M, [(0, .0004), (.0046, .0004), (.0048, .0010), (.0040, .0016), (.0047, .0024), (.0044, .028), (.0030, .032), (.0030, .038), (.0026, .038), (.0026, .030)], c(0, 0, 0), c.X, "brass", 12, caps=(False, False))
    for i in range(16):                                                       # flattened bullets
        x, f, s = g.uniform(-.22, .22), g.uniform(-.05, .24), g.uniform(.004, .009)
        P = [(x + a, -(f + b_)) for a, b_ in shape2d(g, 7, s * 2, s * 1.6, .35)]
        prism(M, P, X_, Y_, .002, (0, 0, .0004), "steel", .0004)


def build_range_target():
    paints = {"white_": ((.66, .65, .61), (.56, .55, .51)), "yellow_": ((.62, .40, .035), (.50, .31, .028)), "black_": ((.032, .032, .034), (.022, .022, .024)), "spring": ((.34, .045, .030), (.26, .034, .022))}
    return build_place("Range Target", .66, {"target_all": lambda M, S: (plate_(M, S), stand(M, S))}, [(RT, None, (0, 0, 0), (0, 0, .3)), ("plate", RT, (0, -.004, HZ), (0, -.004, HZ + .3))], res=1900, use=("screen",), paints=paints,
                       screen=((.95, .10, .05), (1.0, .46, .08)), cloths=dict(sack=((.200, .165, .105), (.275, .232, .155)), cord_=((.36, .33, .26), (.46, .43, .35))),
                       paint=((.150, .165, .110), (.112, .125, .082)), aged=(.24, .26, .18), accent=((.560, .035, .022), (.440, .026, .018)), mark=(.045, .045, .05), wear=.012, dusty=.35, dustcol=(.40, .34, .25))


if __name__ == "__main__":
    finish(build_range_target(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
