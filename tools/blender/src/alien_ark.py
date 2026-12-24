# ============================================================================
#  THE ALIEN ARK  (id: alien_ark)   4 km long, seen far away in space
#  A dead whale of dark metal and crystal: a twisted spine, long ribs, thousands
#  of tiny lights still burning, and a magenta heart beating in the cage.
#  Bones: spine, prow, jaw.L/.R, heart, debris
# ============================================================================
ID = "alien_ark"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = 4000.0 / 3.86
SP, PR, JW, HT, DB = "spine", "prow", "jaw.L", "heart", "debris"
UP = (0, 0, 1)
MAGENTA = (1.0, .045, .36)


class Twist(Limb):
    """Backbone that rolls as it goes. roll: [(t, degrees), ...]."""

    def __init__(self, stations, roll):
        Limb.__init__(self, stations, front=UP)
        self.rt, self.rv = [q[0] for q in roll], [vec(q[1], 0, 0) for q in roll]

    def frame(self, t):
        q, T = hermite(self.ts, self.v, t), self.axis(t)
        F = unit(self.front - T * float(self.front @ T))
        R = np.cross(F, T)
        a = rad(float(hermite(self.rt, self.rv, min(max(t, self.rt[0]), self.rt[-1]))[0]))
        return q, T, F * math.cos(a) + R * math.sin(a), R * math.cos(a) - F * math.sin(a)


BACKBONE = Twist([(0.00, at(.150, -1.560, .180), .012, .012, .012, 2.2), (.12, at(.060, -1.200, .060), .026, .028, .026, 2.4), (.26, at(-.050, -.760, .090), .046, .050, .044, 2.6), (.40, at(-.060, -.320, .190), .060, .066, .058, 2.8), (.54, at(.020, .110, .230), .064, .072, .060, 2.8),
                  (.67, at(.080, .500, .170), .058, .064, .054, 2.7), (.78, at(.110, .850, .130), .056, .060, .054, 2.7), (.90, at(.030, 1.210, .075), .050, .052, .048, 2.6), (1.0, at(-.060, 1.500, .050), .038, .040, .036, 2.4)],
                 [(0, -62), (.26, -30), (.54, 0), (.78, 26), (1.0, 40)])
BREAK = (.700, .752)                                                          # where its back was broken
HEART = at(-.015, -.020, -.150)


def ark_materials():
    skin = dict(shell=((.020, .018, .030), (.064, .056, .088)), deep=((.0085, .0080, .0125), (.028, .025, .038)), steel=((.090, .084, .105), (.215, .200, .240)), bronze=((.140, .060, .110), (.300, .150, .240)), shine=(.42, .38, .50), oil=(.075, .020, .110),
                burnt=(.040, .010, .030), dust=(.090, .080, .092), dusty=0.0, cable=((.0080, .0070, .0095), (.024, .021, .029), (.078, .070, .092)))
    M = cyber_materials(glow=MAGENTA, core=(1.0, .46, .74), **skin)
    warm = cyber_materials(glow=(1.0, .56, .26), core=(1.0, .8, .6), **skin)
    M["hull"], M["hull_deep"] = warm["shell"], warm["deep"]
    M["plasma"] = plasma_glow("HeartFire", (.070, .001, .030), MAGENTA, (1.0, .42, .70), .9, .46)
    M["crystal"] = crystal_glass("DarkCrystal", (.014, .006, .026), (.070, .024, .110), (.190, .090, .260), MAGENTA, 1.3, .55)
    return M


def pinpricks(d, amount=.22, gx=.0062, gy=.0085, r=.00120, v=1.0):
    """Tiny windows in broken rows: whole districts dark, others still lit."""
    s0 = float(d.rng.uniform(0, 99))
    fx, fy = d.x / gx, d.y / gy
    ix, iy = np.floor(fx), np.floor(fy)
    h = lambda k: np.modf(np.abs(np.sin(ix * 12.9898 + iy * 78.233 + s0 + k) * 43758.5453))[0]
    town = .5 + .5 * np.sin(d.x * 41 + s0) * np.sin(d.y * 33 + s0 * 2.1) + .35 * np.sin(d.x * 97 + d.y * 71 + s0)
    lit = (h(0) < amount * np.clip(town * 1.7, 0, 2)) & (d.rim > .004)
    q = np.hypot((fx - ix - .5) * gx, (fy - iy - .5) * gy)
    d.m["glow"] = np.maximum(d.m.get("glow", 0), (np.exp(-(q / r) ** 2) * lit * (.35 + .65 * h(7)) * v).astype(np.float32))


def ruin(line=.0050, trim=.0018, n=.22, cracked=0, **k):
    """Old hull: terraces, scars, lights."""
    def art(d):
        g = d.rng.uniform
        art_shell(line, trim, more=lambda q: ([q.groove(np.abs(q.y - y * q.t / 2) + .4 * np.maximum(0, np.abs(q.x - x * q.w / 2) - w * q.w / 2), .0010, .0007) for x, y, w in ((g(-.4, .4), g(-.9, .9), g(.2, .9)) for _ in range(max(2, int(q.t / .012))))],
                                              [q.raise_(q.box(g(-.45, .45) * q.w, g(-.45, .45) * q.t, g(.006, .022), g(.004, .016)), g(.0005, .0014), .0006) for _ in range(int(3 + q.w * q.t * 2600))]),
                  cracks=[((g(-.5, .5), g(-.5, .5)), g(0, 360), g(.05, .11), .0016, 6) for _ in range(cracked)], **k)(d)
        if n:
            pinpricks(d, n)
    return art


def vertebrae(M):
    g = np.random.default_rng(5)
    solid(M, BACKBONE, .010, BREAK[0] + .004, 48, "deep", SP, 14, off=-.012)
    solid(M, BACKBONE, BREAK[1] - .004, .990, 18, "deep", PR, 14, off=-.012)
    n = 30
    for i in range(n):
        t0, t1 = .020 + .955 * i / n, .020 + .955 * (i + 1) / n - .0055
        if t1 > BREAK[0] and t0 < BREAK[1]:
            continue
        b = SP if t1 <= BREAK[0] else PR
        q = BACKBONE.frame((t0 + t1) / 2)[0]
        r = float(q[3])
        lost = int(g.integers(0, 9))                                          # which scale has fallen off
        for j, (u0, u1) in enumerate(((-42, 42), (48, 132), (138, 222), (228, 312))):
            if lost == j:
                continue
            plate(M, BACKBONE, (t0, t1), (u0, u1), .002, .010 + .10 * r, "hull" if (i + j) % 3 else "hull_deep", b, bev=.0030, step=.034, lip=.009, eb=(.5,), T0=[(0, t0 + .004), (.5, t0 - .004), (1, t0 + .004)], h=lambda a, w, r=r: .22 * r * math.sin(math.pi * min(1, max(0, a))) ** .7 * (1 - .6 * abs(2 * w - 1) ** 3),
                  art=ruin(.0046, .0020, .26, 1 if (i * 3 + j) % 7 == 0 else 0))
        if i % 4 == 1:
            seam(M, BACKBONE, [(t1 + .0028, u) for u in (10, 90, 170, 250, 330)], -.007, .0032, "light", b)
        # processes: a tall one above, two to the sides
        tm = (t0 + t1) / 2
        up, side = BACKBONE.frame(tm)[2], BACKBONE.frame(tm)[3]
        L = r * (3.6 + .9 * math.sin(i * .55)) * (.45 if i % 11 == 7 else 1.0)
        for d, k, w in ((up, 1.0, 1.0), (side, .62, .8), (-side, .62, .8)):
            if k < 1 and 7 <= i <= 20:                                        # ribs start here instead
                continue
            o = q[:3] + d * r * .9
            c = lambda f, o=o, d=d, k=k: tuple(o + (d + BACK * (.30 + .45 * f)) * L * k * f)
            horn(M, [(0, c(0), .20 * r * w, .62 * r * w, .62 * r * w), (.45, c(.45), .13 * r * w, .44 * r * w, .40 * r * w), (.85, c(.85), .08 * r * w, .30 * r * w, .26 * r * w), (1.0, c(1.0), .03 * r * w, .12 * r * w, .10 * r * w)], "steel" if k == 1 else "deep", b, 8, rows=6, front=tuple(MUZZLE))


RIBS = []


def ribs(M):
    """Fourteen pairs, no two alike; some snapped, their ends drifting beside them."""
    g = np.random.default_rng(21)
    RIBS.clear()
    snapped = {(3, 1): .44, (9, -1): .40, (12, 1): .56, (0, -1): .60}
    for i in range(14):
        t = .235 + .0325 * i
        q, T, F, R = BACKBONE.frame(t)
        k = math.sin(math.pi * (.16 + .74 * i / 13)) ** .75
        for s in (1, -1):
            a, b, sweep = .420 * k * g.uniform(.94, 1.06), .395 * k * g.uniform(.95, 1.05), g.uniform(.10, .17)
            end = 152 + g.uniform(-9, 7)
            stop = snapped.get((i, s), 1.0)

            def path(f, a=a, b=b, sweep=sweep, end=end, s=s, F=F, R=R, q=q):
                p = rad(12 + (end - 12) * f)
                return q[:3] - F * (b * .98) + F * b * math.cos(p) + R * s * a * math.sin(p) ** .86 + BACK * sweep * f ** 1.6

            def stations(f0, f1):
                out = []
                for j in range(9):
                    f = f0 + (f1 - f0) * j / 8
                    w = (1 - f) ** .55 * (.72 + .28 * math.sin(math.pi * min(1, f * 1.6))) + .03
                    ragged = .55 if (stop < 1 and (f1 == stop and j == 8 or f0 > 0 and j == 0)) else 1.0
                    out.append((j / 8, tuple(path(f)), .0155 * k * w * ragged, .036 * k * w * ragged, .036 * k * w * ragged))
                return out
            S = horn(M, stations(0, stop), "steel", SP, 10, rows=int(6 + 20 * stop), front=tuple(MUZZLE), sharp=1.5)
            RIBS.append((S, s, i, stop, k))
            for j, (c, e) in enumerate(((.02, .26), (.275, .47)) if stop == 1 else ((.03, .55),)):        # old armour still riveted on
                if (i + j + s) % 5:
                    plate(M, S, (c, e), (-68, 68) if (i + j) % 2 else (112, 248), .002, .0075, "hull" if i % 2 else "hull_deep", SP, bev=.0022, step=.036, lip=.006, art=ruin(.0036, .0018, .30))
            if (i * 2 + s) % 5 == 0:                                          # a few still carry light
                seam(M, S, [(c, 0) for c in np.linspace(.30, .72, 6)], .0022, .0017, "light", SP, seg=4)
            if stop < 1:                                                      # the piece that broke off
                n0 = len(M.v)
                horn(M, stations(stop + .07, 1.0), "steel", DB, 10, rows=int(20 * (1 - stop)), front=tuple(MUZZLE), sharp=1.5)
                c0, turn = path(stop + .07), rad(g.uniform(8, 18))
                drift = R * s * .040 + BACK * g.uniform(-.05, .05) - F * .030
                for m in range(n0, len(M.v)):
                    v = np.asarray(M.v[m], float) - c0
                    v = v * math.cos(turn) + np.cross(T, v) * math.sin(turn) + T * float(T @ v) * (1 - math.cos(turn))
                    M.v[m] = tuple(c0 + v + drift)


def heart(M):
    """The core: fire inside a cracked shell, arteries running up to the spine and out along the ribs."""
    g = np.random.default_rng(3)
    o, R = HEART, .215
    B0 = Ball(o, (R, R * .96, R * 1.06), out=(1, 0, 0), up=UP, side=tuple(MUZZLE))
    prof = [(R * math.cos(q) + .0001, R * 1.05 * math.sin(q)) for q in np.linspace(-math.pi / 2, math.pi / 2, 25)]
    lathe(M, prof, o, Z_, "plasma", HT, 40, wear=False)
    S = Limb([(j / 10, tuple(o + Z_ * R * 1.16 * math.sin(p)), *(max(.004, R * 1.13 * math.cos(p)),) * 3, 2.0) for j, p in enumerate(np.linspace(-1.45, 1.45, 11))], front=tuple(MUZZLE))
    bands = ((.03, .20, 4), (.215, .40, 6), (.415, .60, 7), (.615, .80, 6), (.815, .97, 4))
    for b, (t0, t1, n) in enumerate(bands):
        for j in range(n):
            if (b * 5 + j * 3) % 8 == 0:
                continue
            u0, w = 360 * j / n + 23 * b, 360 / n
            f = g.uniform(.04, .10)
            plate(M, S, (t0, t1), (u0 + w * f, u0 + w * (1 - f)), g.uniform(.000, .010), .013, "shell" if (b + j) % 3 else "deep", HT, bev=.0040, step=.030, lip=.010, ea=(.5,), eb=(.5,),
                  U0=[(0, u0 + w * (f + .10)), (.5, u0 + w * f), (1, u0 + w * (f + .12))], U1=[(0, u0 + w * (1 - f - .12)), (.5, u0 + w * (1 - f)), (1, u0 + w * (1 - f - .10))], h=lambda a, c: .012 * math.sin(math.pi * min(1, max(0, a))) * math.sin(math.pi * min(1, max(0, c))),
                  art=ruin(.0070, .0030, 0, 2))
    for j in range(16):                                                       # crystals bursting through the shell
        d = unit(vec(*g.normal(size=3)))
        L = R * g.uniform(.35, .75)
        shard(M, o + d * R * .98, d, L, L * g.uniform(.13, .20), int(g.integers(1e6)), "crystal", HT)
    # arteries
    top = [BACKBONE.C(t, 0) - BACKBONE.frame(t)[2] * float(BACKBONE.frame(t)[0][5]) * .8 for t in (.36, .43, .50, .57, .64)]
    for j, p in enumerate(top):
        d = unit(p - o)
        a = o + unit(d + MUZZLE * (.35 * (j - 2))) * R * 1.05
        m = (a + p) / 2 + X_ * (.05 if j % 2 else -.05) + Z_ * .02
        cable(M, [a, a + d * .05, m, p - d * .03, p], lambda f, j=j: .0165 - .0050 * abs(2 * f - 1) if j != 2 else .0230, "hose", SP, 9, .0100, 1.2, light=.95, gap=.0230)
        for c in (a, p):
            lathe(M, [(.012, -.012), (.026, -.006), (.028, .004), (.020, .014), (.012, .016)], c, d, "steel", SP if c is p else HT, 14, caps=(False, False))
    for S_, s, i, stop, k in RIBS:                                            # thin veins reaching the ribs
        if i in (4, 6, 8, 10) and stop == 1:
            p = S_.C(.62, 0)
            a = o + unit(p - o) * R * 1.02
            cable(M, [a, (a * .65 + p * .35) - Z_ * .040, (a * .3 + p * .7) - Z_ * .030, p], .0070, "hose", SP, 7, .0080, 1.0, light=.8, gap=.0240)


def wound(M):
    """Where the back is broken: torn cables, crystal growing in the gap, slabs drifting."""
    g = np.random.default_rng(8)
    a, b = BACKBONE.C(BREAK[0], 0), BACKBONE.C(BREAK[1], 0)
    ax = unit(b - a)
    x = unit(np.cross(ax, Z_))
    y = np.cross(x, ax)
    for j in range(7):
        q = 2 * math.pi * j / 7 + .3
        e = x * math.cos(q) + y * math.sin(q)
        r = g.uniform(.016, .036)
        if j % 3:
            cable(M, [a + e * r, a + ax * .05 + e * r * 1.9, b - ax * .05 + e * r * 2.1, b + e * r], g.uniform(.0050, .0085), "hose", SP, 7, .0080, 1.1, light=.7 if j % 2 else 0, gap=.0200)
        else:
            cable(M, [a + e * r, a + ax * .04 + e * r * 2.2, a + ax * .075 + e * r * 4.0 - Z_ * .03], g.uniform(.0050, .0085), "hose", SP, 7, .0080, 1.1, gap=.0200)
    for c, d, n, bone in ((a, ax, 9, SP), (b, -ax, 7, PR)):
        for j in range(n):
            q = g.uniform(0, 2 * math.pi)
            e = x * math.cos(q) + y * math.sin(q)
            L = g.uniform(.07, .17)
            shard(M, c + e * g.uniform(.01, .045) - d * .02, d * g.uniform(.5, 1.2) + e * g.uniform(.3, 1.1), L, L * g.uniform(.12, .19), int(g.integers(1e6)), "crystal", bone)
    for j in range(16):                                                       # slabs
        p = (a + b) / 2 + vec(*g.normal(0, 1, 3)) * vec(.12, .13, .11) + Z_ * .03
        n, u = unit(vec(*g.normal(size=3))), vec(*g.normal(size=3))
        u = unit(u - n * float(u @ n))
        w, h = g.uniform(.020, .055), g.uniform(.016, .040)
        plate(M, Flat((p, u, np.cross(n, u), n), bow=g.uniform(0, .5)), (-h, h), (-w, w), -.003, .007, "hull" if j % 2 else "hull_deep", DB, bev=.0020, step=.034, lip=.005, back=True, ea=(.4,), U0=[(0, -w * .6), (.4, -w), (1, -w * .8)], U1=[(0, w), (.6, w * .5), (1, w * .9)], art=ruin(.0036, .0016, .18 if j % 3 else 0))


def growths(M):
    """Crystal grown along the spine, bigger toward the heart."""
    g = np.random.default_rng(14)
    for t, u, n, size in ((.10, 150, 4, .5), (.18, 40, 5, .7), (.27, 200, 5, .8), (.35, 30, 6, 1.0), (.42, 330, 6, 1.0), (.50, 60, 7, 1.2), (.58, 310, 6, 1.0), (.65, 45, 5, .9), (.80, 100, 5, .8), (.87, 280, 4, .7), (.94, 40, 4, .6)):
        p, m = BACKBONE.P(t, u), BACKBONE.N(t, u)
        for j in range(n):
            d = m + vec(*g.normal(0, .45, 3))
            L = size * g.uniform(.05, .13) * (1.5 if j == 0 else 1)
            shard(M, p + vec(*g.normal(0, .012, 3)) * size - m * .008, d, L, L * g.uniform(.12, .20), int(g.integers(1e6)), "crystal", PR if t > BREAK[1] else SP)


def prow(M):
    """The skull: a long beak, two jaws open below it, dead eyes."""
    q, T, F, R = BACKBONE.frame(.985)
    o = q[:3]
    K = lambda f, x, z: o + T * f + R * x + F * z
    S = Twist([(0, K(-.130, 0, .000), .058, .060, .046, 2.6), (.22, K(-.010, 0, .012), .098, .080, .052, 2.7), (.45, K(.130, 0, .012), .082, .066, .040, 2.6), (.75, K(.330, 0, -.010), .040, .036, .022, 2.4), (1.0, K(.500, 0, -.050), .006, .006, .005, 2.0)], [(0, 40), (1, 40)])
    solid(M, S, .004, .985, 20, "deep", PR, 22, off=-.008)
    for i, (a, b) in enumerate(((.00, .20), (.185, .40), (.385, .60), (.585, .80), (.785, .985))):
        for u0, u1 in ((3, 52), (58, 112), (118, 177)):
            for s in (1, -1):
                U = (u0, u1) if s > 0 else (-u1, -u0)
                plate(M, S, (a, b), U, .002, .010, "hull" if (i + (u0 > 50)) % 3 else "hull_deep", PR, bev=.0030, step=.034, lip=.008, eb=(.5,), T0=[(0, a + .010), (.5, a - .010), (1, a + .010)], h=lambda p, w: .012 * (1 - p), art=ruin(.0048, .0022, .30, 1 if i == 1 and s > 0 and u0 > 50 else 0))
    for s in (1, -1):
        for t, u, w in ((.300, 74, 15), (.385, 80, 11), (.455, 84, 8)):
            plate(M, S, (t - .030, t + .030), (s * u - w, s * u + w), .013, .005, "eye", PR, bev=.0014, step=.020, lip=.002, eb=(.5,), T0=[(0, t), (.5, t - .036), (1, t)], T1=[(0, t), (.5, t + .036), (1, t)], art=art_eye)
    for i, t in enumerate((.10, .20, .30, .41, .53)):
        p, n = S.P(t, 0), S.N(t, 0)
        L = (.13, .17, .16, .12, .08)[i]
        c = lambda f, p=p, n=n, L=L: tuple(p + (n + T * -(.35 + .6 * f)) * L * f)
        horn(M, [(0, c(0), .012, .034 * L / .13, .034 * L / .13), (.5, c(.5), .008, .020 * L / .13, .020 * L / .13), (1.0, c(1.0), .002, .003, .003)], "steel", PR, 8, rows=7, front=tuple(T))
    for s, bone in ((1, "jaw.L"), (-1, "jaw.R")):                              # jaws
        c = [K(-.060, s * .070, -.050), K(.060, s * .165, -.125), K(.230, s * .170, -.175), K(.390, s * .095, -.165), K(.480, s * .030, -.130)]
        J = horn(M, [(j / 4, tuple(p), w, h, h) for j, (p, w, h) in enumerate(zip(c, (.016, .019, .016, .010, .002), (.030, .040, .032, .020, .003)))], "steel", bone, 10, rows=22, front=tuple(F))
        for a, b in ((.08, .34), (.36, .62)):
            plate(M, J, (a, b), (-70, 70), .002, .0075, "hull", bone, bev=.0022, step=.034, lip=.006, art=ruin(.0036, .0018, .26))
        for j in range(9):                                                    # baleen: a row of blades hanging from the beak
            t = .24 + .062 * j
            p = S.P(t, s * 118)
            L = .085 * math.sin(math.pi * (.18 + .74 * j / 8))
            horn(M, [(0, tuple(p), .0030, .0095, .0095), (.6, tuple(p - F * L * .6 + R * s * .010), .0022, .0070, .0070), (1.0, tuple(p - F * L), .0008, .0015, .0015)], "bronze", PR, 6, rows=4, front=tuple(T))


def tail(M):
    """Two great torn flukes and the cables it drags behind."""
    q, T, F, R = BACKBONE.frame(.055)
    for s in (1, -1):
        o = BACKBONE.C(.060, 0)
        L = .420 if s > 0 else .330
        c = lambda f: o + R * s * L * f + BACK * (.10 + .30 * f) * f + F * .05 * f * f
        S = horn(M, [(f, tuple(c(f)), .0130 * (1 - f) + .0012, .070 * (1 - .75 * f) * (.6 + .8 * math.sin(math.pi * min(1, f + .22))), .086 * (1 - .7 * f)) for f in (0, .2, .45, .7, 1.0)], "deep", SP, 10, rows=16, front=tuple(MUZZLE), sharp=1.7)
        for a, b in ((.06, .34), (.37, .62), (.65, .90)):
            for U in ((18, 162), (198, 342)):
                if not (s < 0 and a > .6):
                    plate(M, S, (a, b), U, .0015, .0060, "hull", SP, bev=.0020, step=.036, lip=.005, art=ruin(.0040, .0018, .28, 1 if a > .3 and s > 0 else 0))
        for j in range(5):
            f = .25 + .16 * j
            p = c(f) + BACK * .05
            shard(M, p, BACK + R * s * .35 + F * (.3 if j % 2 else -.3), .09 - .008 * j, .012, 700 + j + (50 if s < 0 else 0), "crystal", SP)
    o = BACKBONE.C(.012, 0)
    for j in range(5):
        q_ = 2 * math.pi * j / 5
        e = X_ * math.cos(q_) + Z_ * math.sin(q_)
        cable(M, [o + e * .008, o + BACK * .10 + e * .030, o + BACK * (.22 + .05 * (j % 3)) + e * .020 - Z_ * .030, o + BACK * (.32 + .07 * (j % 2)) + e * .055], lambda f: .0062 * (1 - .7 * f), "hose", SP, 6, .0080, 1.0, light=.5 if j % 2 else 0, gap=.0220)


def everything(M):
    for part in (vertebrae, ribs, heart, wound, growths, prow, tail):
        n = len(M.f)
        part(M)
        log("  %s: %d faces" % (part.__name__, len(M.f) - n))


def build_alien_ark():
    new_scene("Alien Ark")
    CANVASES.reset()
    CANVASES.res = float(os.environ.get("KIT_RES", 1900))
    mats = ark_materials()
    M = Mesh()
    M.fine = 1.0
    everything(M)
    obs = M.build("AlienArk", mats)
    every = list(obs.values())
    J = [BACKBONE.frame(.985)[0][:3]]
    q, T, F, R = BACKBONE.frame(.985)
    bones = [(SP, None, tuple(BACKBONE.C(.40, 0)), tuple(BACKBONE.C(.62, 0))), (PR, SP, tuple(BACKBONE.C(BREAK[1], 0)), tuple(BACKBONE.C(.95, 0))), ("jaw_a", PR, tuple(J[0] - T * .060 + R * .070 - F * .050), tuple(J[0] + T * .060 + R * .165 - F * .125)), ("jaw_b", PR, tuple(J[0] - T * .060 - R * .070 - F * .050), tuple(J[0] + T * .060 - R * .165 - F * .125)),
             (HT, SP, tuple(HEART), tuple(HEART + Z_ * .16)), (DB, SP, tuple(BACKBONE.C(sum(BREAK) / 2, 0)), tuple(BACKBONE.C(sum(BREAK) / 2, 0) + Z_ * .10))]
    for o in every:
        for a, b in (("jaw.L", "jaw_a"), ("jaw.R", "jaw_b")):
            if a in o.vertex_groups:
                o.vertex_groups[a].name = b
    check_bones(every, bones)
    CANVASES.finish(every, mats.values())
    for o in every:
        even_normals(o)
    log("ship modelled:", sum(len(o.data.polygons) for o in every), "faces")
    rig = machine_rig("AlienArk", bones)
    POSES[:] = [{}]
    return dict(rig=rig, sets={ID: [(o, None) for o in every]}, mats=mats, cull=("none",), parts=every, detail=[], shrink=SIZE)


if __name__ == "__main__":
    finish(build_alien_ark(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
