# ============================================================================
#  THE TRANSPORT TO THE CRADLE  (id: transport)   orbital lifter, 30 m tall
#  Stands on four legs over its pad: four big engines, two orange tanks white
#  with frost, fuel lines down the side, a crew section with small windows.
#  Bones: root, leg_1 .. leg_4, engine_1 .. engine_4, hatch, nose, pad
# ============================================================================
ID = "transport"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
LEGS, BELLS = (45, 135, 225, 315), (0, 90, 180, 270)


class Turned:
    """Body turned about the upright axis. rows: (height, radius). t = height, u = degrees round: 0 front, 90 right."""

    def __init__(self, rows):
        self.z, self.r = [r[0] for r in rows], [[r[1]] for r in rows]

    def rad_(self, z):
        return float(hermite(self.z, self.r, min(max(z, self.z[0]), self.z[-1]))[0])

    def raw(self, z, u, o=0.0):
        r = self.rad_(z) + o
        return r * math.sin(rad(u)), r * math.cos(rad(u)), z

    def P(self, t, u):
        return g3(*self.raw(t, u))

    def C(self, t, u):
        return g3(0, 0, t)

    def N(self, t, u):
        s = (self.rad_(t + .02) - self.rad_(t - .02)) / .04
        return unit(g3(math.sin(rad(u)), math.cos(rad(u)), -s))


BODY = Turned([(3.30, 3.95), (4.30, 3.70), (5.40, 3.52), (6.40, 3.42), (10, 3.40), (14, 3.40), (18, 3.40), (22.4, 3.40), (23.6, 3.30), (24.8, 3.05), (26.0, 2.62), (27.0, 2.12), (28.0, 1.50), (28.7, 1.02)])


def polar(r, u, z):
    return r * math.sin(rad(u)), r * math.cos(rad(u)), z


def out(u, z=0.0):
    return unit(g3(math.sin(rad(u)), math.cos(rad(u)), z))


def _frosted(G):
    """Orange foam paint on a cold tank: frost grows where the art says (trim) and breaks up at its edges."""
    def fn(N):
        c = _Ch(N)
        G2 = {**G, "mark2": None}
        n1, n2, n3 = N.noise(4, 6, .62), N.noise(30, 7, .68), N.noise(120, 5, .6)
        col = N.mix(N.math("ADD", N.mul(c.tone, .55), N.mul(n1, .45), clamp=True), (.450, .120, .018), (.690, .235, .040))
        col = N.mix(N.mul(N.step(.56, .74, n2), .35), col, (.300, .090, .020))
        col = _painted(N, c, col, G2)
        col, r = weather(N, c, col, N.add(.50, N.mul(n2, .14)), G2, .9)
        f = N.step(.40, .60, N.add(N.mul(c.trim, .62), N.mul(N.add(N.mul(n2, .7), N.mul(n1, .3)), .42)))
        thin = N.mul(N.step(.24, .52, N.add(N.mul(c.trim, .62), N.mul(n2, .42))), .42)
        ice = N.mix(N.step(.35, .7, n3), (.52, .64, .74), (.80, .87, .92))
        col = N.mix(N.mx(f, thin), col, ice)
        return dict(color=col, metal=0.0, rough=N.lerp(f, r, N.add(.62, N.mul(n3, .25))), height=N.add(N.mul(c.H, .001), N.add(N.mul(f, .0010), N.add(N.mul(N.mul(f, n3), .0010), N.mul(n2, .00025)))), round=.0006)
    return fn


def shellart(**k):
    return plating(**{**dict(size=.110, wear=.9, tone=.5, hatch=.16, vent=.05, rivets=.7, notes=.10), **k})


def gores(M, z0, z1, n, mat, art, th=.05, gap=.35, first=0.0, skip=(), bone=RT, off=0.0, seed=0, **k):
    kw = dict(bev=.016 * K, step=.52 * K, lip=.04 * K)
    for i in range(n):
        if i in skip:
            continue
        a = first + 360 * i / n
        m = mat(i) if callable(mat) else mat
        plate(M, BODY, (z0, z1), (a - 180 / n + gap, a + 180 / n - gap), off * K, th * K, m, bone, art=art(i) if art.__name__ == "per" else art, seed=seed * 31 + i, **{**kw, **k})


def hoop(M, z, w, h, mat, o=0.0, bone=RT, seg=72):
    r = BODY.rad_(z)
    lathe(M, [((r + o) * K, -h / 2 * K), ((r + o + w * .8) * K, -h / 2 * K), ((r + o + w) * K, -h * .36 * K), ((r + o + w) * K, h * .36 * K), ((r + o + w * .8) * K, h / 2 * K), ((r + o) * K, h / 2 * K)], g3(0, 0, z), Z_, mat, bone, seg, caps=(False, False))


def tankart(zone):
    """zone: how far frost creeps from the lower and upper edges, 0 .. 1 of the height."""
    lo, hi = zone

    def per(i):
        def art(d):
            g = d.rng.uniform
            d.m["tone"] = np.clip(.5 + .22 * noise2(d, 1.4), 0, 1).astype(np.float32)
            y = d.y / d.t + .5
            n = noise2(d, .34, 5, .6) * .5
            f = np.maximum(1.25 - y / max(lo, .01) + n * .9, 1.25 - (1 - y) / max(hi, .01) + n * .9)
            for _ in range(6):                                                # tongues running down with the cold
                x, w, L = g(-.5, .5) * d.w, g(.05, .16) * K, g(.12, .42)
                f = np.maximum(f, (1.1 - np.abs(d.x - x) / w * .7) * (y > 1 - L) * np.clip((y - 1 + L) * 4, 0, 1) * .95)
            if i == 0:                                                        # kept clear so the crew can read it
                f = f - 1.6 * np.clip(1.15 - np.maximum(np.abs(d.x) / (1.9 * K), np.abs(d.y - d.t * .10 + .15 * K) / (1.0 * K)), 0, .35) / .35
            d.m["trim"] = np.clip(f, 0, 1).astype(np.float32)
            for q in np.arange(-d.t / 2 + .5 * K, d.t / 2, 1.5 * K):          # weld lines round the tank
                d.raise_(np.abs(d.y - q) - .012 * K, .0004, .001)
            d.runs([(g(-.5, .5) * d.w, d.t * .49) for _ in range(5)], (.3 * K, 1.6 * K), .05 * K, .5)
            if i == 0:
                d.text("LOX" if zone[0] > .3 else "LH2", 0, d.t * .10, .95 * K, 0, "decal", .19)
                d.text("CRYOGENIC", 0, d.t * .10 - .80 * K, .26 * K, 0, "decal", .18)
            if i % 2:
                d.text("NO STEP", 0, -d.t * .42, .12 * K, 0, "decal")
        return art
    return per


def body(M, S):
    en, bl, g, dk, st, fz = "enamel", "blue", "gun", "dark", "steel", "frosted"
    solid(M, BODY, 3.40, 28.6, 44, dk, RT, 56, (0, 360), off=-.0008)
    # --- thrust skirt
    def skirt(i):
        def art(d):
            shellart(size=.09, hatch=.25, vent=.12, soot=((0, -.9, .10), (.5, -.8, .07)))(d)
            hazard(d, np.abs(d.y + d.t / 2 - .22 * K) - .14 * K, .5 * K)
            if i % 2 == 0:
                d.text("ENG %d" % (i // 2 + 1), 0, .1 * d.t, .30 * K, 0, "decal", .18)
        return art
    skirt.__name__ = "per"
    gores(M, 3.34, 5.70, 8, bl, skirt, .07, seed=1)
    gores(M, 5.74, 6.52, 12, en, shellart(size=.06, hatch=0, vent=.3), .07, first=15, seed=2)
    # --- lower tank, inter-tank, upper tank
    gores(M, 6.86, 9.72, 8, fz, tankart((.36, .08)), .035, .18, seed=3)
    gores(M, 9.76, 12.60, 8, fz, tankart((.08, .34)), .035, .18, 22.5, seed=4)
    gores(M, 14.66, 18.46, 8, fz, tankart((.20, .18)), .035, .18, seed=5)
    for z in (6.69, 12.77, 14.49, 18.63):
        hoop(M, z, .13, .30, g)
        for a in range(0, 360, 10):
            p = BODY.raw(z, a, .13)
            turnpart(M, [(.040, 0), (.040, .030), (.02, .042), (0, .042)], p, out(a), st, 6, caps=(False, False))
    gores(M, 12.95, 14.31, 16, lambda i: en if i % 4 else bl, plating(.06, hatch=0, vent=.12, notes=.2, wear=1.0), .05, .3, seed=6)
    for a in np.arange(0, 360, 7.5):                                          # stringers of the inter-tank
        p, q = BODY.raw(12.98, a, .055), BODY.raw(14.28, a, .055)
        beam(M, p, q, .07, .09, en, "box", up=out(a), bev=.012)
    # --- cargo section
    def cargo(i):
        if i == 0:
            return shellart(size=.13, hatch=.05, words=[("DIVISION", 0, .56, .52 * K, 0, "decal", .19), ("ORBITAL LIFT", 0, .30, .22 * K, 0, "decal", .18)], extra=chev(0, -.75, .95))
        if i == 2:
            return shellart(size=.13, words=[("T-02", 0, .30, .80 * K, 0, "decal", .20)])
        return shellart(size=.13, hatch=.2)
    cargo.__name__ = "per"
    gores(M, 18.84, 22.36, 6, en, cargo, .055, .25, seed=7)
    def bay_(d):
        shellart(size=.10, hatch=0, vent=0)(d)
        d.raise_(np.abs(np.abs(d.x) - .55 * K) - .05 * K, .0022, .002)
        hazard(d, .16 * K - (d.rim), .45 * K)
        d.text("CARGO", 0, 0, .34 * K, 0, "decal", .18)
    plate(M, BODY, (19.15, 22.05), (146, 206), .055 * K, .07 * K, bl, RT, art=bay_, bev=.02 * K, step=.5 * K, lip=.05 * K)
    for z in (19.6, 20.6, 21.6):
        for a in (144.5, 207.5):
            drum(M, BODY.raw(z, a, .10), Z_, .09, .40, st, 12, .02)
    hoop(M, 22.52, .10, .24, bl)
    # --- crew section
    gores(M, 22.70, 24.36, 8, en, shellart(size=.09, hatch=.1), .055, .35, first=0, skip=(0,), seed=8)
    gores(M, 24.40, 26.10, 8, en, shellart(size=.08, hatch=.1, vent=0, stripe=[("accent", "y", -.80, .14)]), .055, .35, first=22.5, seed=9)
    gores(M, 26.14, 27.40, 8, bl, shellart(size=.07, hatch=0, vent=.15), .055, .4, seed=10)
    # nose cap with the docking ring
    gores(M, 27.44, 28.66, 8, en, shellart(size=.06, hatch=0, vent=0, notes=0), .055, .5, seed=11, bone="nose")
    turnpart(M, [(1.04, 0), (1.12, .04), (1.12, .22), (1.02, .30), (.92, .30), (.90, .52), (.84, .56), (.76, .56), (.74, .30), (0, .30)], (0, 0, 28.66), Z_, g, 48, "nose", caps=(False, False))
    for i in range(12):
        a = 30 * i
        cube(M, *polar(.83, a, 29.24), .14, .07, .10, st, .015, 2, yaw=-a, bone="nose")
    turnpart(M, [(.70, 0), (.70, .10), (.52, .26), (.20, .34), (0, .35)], (0, 0, 28.94), Z_, bl, 36, "nose")
    turnpart(M, [(.05, .30), (.05, .52), (.09, .56), (.09, .66), (.03, .72), (0, .72)], (0, 0, 28.94), Z_, st, 14, "nose")
    turnpart(M, [(.07, 0), (.07, .05), (.05, .11), (0, .13)], (.45, .30, 29.12), Z_, "red", 14, "nose", caps=(False, False))
    run(M, [(-.45, .1, 29.10), (-.47, .1, 30.0)], .018, g, 6, bone="nose")


def chev(x, y, r, kind="decal", w=.20):
    def put(d):
        q = d.y - y * K + np.abs(d.x - x * K) * .80
        d.paint(kind, np.maximum(np.abs(q - r * .30 * K) - w * r * K, np.abs(d.x - x * K) - r * .86 * K), 1.0, .0010)
    return put


def porthole(M, z, a, r=.19, lit=False):
    p, n = BODY.raw(z, a, .04), BODY.N(z, a)
    turnpart(M, [(r * 1.45, 0), (r * 1.45, .06), (r * 1.25, .095), (r * 1.05, .095), (r, .05), (r, .012)], p, n, "gun", 24, caps=(False, False))
    turnpart(M, [(r * 1.02, .020), (r * .6, .030), (0, .034)], p, n, "lit" if lit else "darkglass", 22, caps=(False, False))
    e = np.cross(n, unit(Z_ - n * float(n @ Z_)))
    f = np.cross(e, n)
    for i in range(8):
        q = 2 * math.pi * i / 8
        w = (e * math.cos(q) + f * math.sin(q)) * r * 1.34
        turnpart(M, [(.018, 0), (.018, .014), (0, .016)], (p[0] + w[0], p[1] - w[1], p[2] + w[2] + .0), n, "steel", 6, caps=(False, False)) if False else None


def fittings(M, S):
    en, bl, g, dk, st = "enamel", "blue", "gun", "dark", "steel"
    gr = np.random.default_rng(5)
    # windows: two rings of portholes, four bigger panes for the pilots
    for i in range(16):
        a = i * 22.5
        if abs((a + 180) % 360 - 180) < 30 or 78 < a < 102:
            continue
        porthole(M, 23.62, a, .19, gr.uniform() < .55)
    for i in range(12):
        a = 15 + i * 30
        if abs((a + 180) % 360 - 180) > 50:
            porthole(M, 25.05, a, .17, gr.uniform() < .45)
    for k in (-1.5, -.5, .5, 1.5):
        a = k * 24
        plate(M, BODY, (24.72, 25.62), (a - 9.6, a + 9.6), .050 * K, .045 * K, g, RT, art=plating(0, notes=0, extra=lambda d: d.bolts(.05 * K, .016 * K)), bev=.02 * K, step=.3 * K, lip=.04 * K, seed=80)
        plate(M, BODY, (24.84, 25.50), (a - 7.9, a + 7.9), .088 * K, .016 * K, "darkglass", RT, bev=.010 * K, step=.3 * K, lip=.01 * K, seed=81)
        for s in (-1, 1):
            run(M, [BODY.raw(24.80, a + s * 8.6, .10), BODY.raw(25.54, a + s * 8.6, .10)], .035, g, 8)
    plate(M, BODY, (25.70, 25.92), (-50, 50), .050 * K, .20 * K, bl, RT, art=shellart(size=.05, hatch=0, vent=0, notes=0), bev=.05 * K, step=.4 * K, lip=.04 * K, seed=82)   # brow
    # crew hatch, with a sill and grab rails
    def door(d):
        plating(.07, hatch=0, vent=0, notes=0, wear=1.0)(d)
        q = d.box(0, 0, 1.05 * K, 1.42 * K, 0, .20 * K)
        d.sink(q, .0022, .002), d.raise_(np.abs(q) - .05 * K, .0022, .002)
        hazard(d, np.abs(d.box(0, 0, 1.36 * K, 1.60 * K, 0, .24 * K) + .05 * K) - .06 * K, .30 * K)
        d.text("CREW", 0, .44 * K, .20 * K, 0, "decal", .18)
        d.sink(d.box(0, -.30 * K, .34 * K, .14 * K, 0, .03 * K), .0025, .002)
    plate(M, BODY, (22.70, 24.36), (-22, 22), 0, .055 * K, en, RT, art=shellart(size=.09), bev=.016 * K, step=.4 * K, lip=.04 * K, seed=83)
    plate(M, BODY, (22.72, 24.34), (-13.2, 13.2), .056 * K, .06 * K, en, "hatch", art=door, bev=.03 * K, step=.4 * K, lip=.04 * K, seed=84)
    turnpart(M, [(.15, 0), (.17, .02), (.17, .06), (.12, .08), (.12, .03), (0, .03)], BODY.raw(23.72, 0, .11), MUZZLE, dk, 26, "hatch")
    turnpart(M, [(.12, .035), (0, .045)], BODY.raw(23.72, 0, .11), MUZZLE, "lit", 22, "hatch", caps=(False, False))
    run(M, [BODY.raw(23.12, -3, .12), BODY.raw(23.12, -3, .24), BODY.raw(23.12, 3, .24), BODY.raw(23.12, 3, .12)], .024, st, 8, .04, "hatch")
    for s in (-1, 1):
        run(M, [BODY.raw(22.9, s * 16.5, .05), BODY.raw(22.9, s * 16.5, .20), BODY.raw(24.15, s * 16.5, .20), BODY.raw(24.15, s * 16.5, .05)], .026, "yellow_", 8, .06)
        for z in (23.0, 24.0):
            drum(M, BODY.raw(z, s * 14.0 if s > 0 else -14.0, .12), Z_, .06, .24, st, 12, .012)
    cube(M, 0, 3.62, 22.62, 1.5, .44, .07, g, .015), cube(M, 0, 3.62, 22.66, 1.42, .38, .03, "yellow_", .008)
    # ladder down the hull beside the hatch
    for z in np.arange(18.9, 22.5, .34):
        run(M, [BODY.raw(z, 27.5, .05), BODY.raw(z, 27.5, .20), BODY.raw(z, 34.5, .20), BODY.raw(z, 34.5, .05)], .020, st, 6, .03)
    # --- fuel lines: from the upper tank, past the lower one, into the skirt
    for a, r, top in ((62, .20, 15.4), (74, .14, 13.4), (298, .20, 15.4)):
        run(M, [BODY.raw(top, a, -.05), BODY.raw(top, a, .34), BODY.raw(6.2, a, .34), BODY.raw(5.6, a, .10)], r, "white_" if r > .15 else g, 16, .30)
        turnpart(M, [(r * 1.9, 0), (r * 2.0, .03), (r * 2.0, .09), (r * 1.3, .13)], BODY.raw(top, a, .03), out(a), g, 24)
        bolts_on(M, [tuple(np.array(BODY.raw(top, a, .13)) + np.array((math.cos(rad(a)) * r * 1.68 * math.cos(q), -math.sin(rad(a)) * r * 1.68 * math.cos(q), r * 1.68 * math.sin(q)))) for q in np.linspace(0, 2 * math.pi, 9)[:-1]], out(a), .026, .030)
        for z in np.arange(7.4, top - .4, 1.36):
            if any(abs(z - q) < .35 for q in (12.77, 14.49)):
                continue
            turnpart(M, [(r * 1.02, -.07), (r * 1.22, -.07), (r * 1.22, .07), (r * 1.02, .07)], BODY.raw(z, a, .34), Z_, st, 18, caps=(False, False))
            cube(M, *BODY.raw(z, a, .12), .16, .34, .12, g, .015, yaw=-a)
        for z in (8.6, 11.2):                                                 # bellows
            for j in range(5):
                turnpart(M, [(r, -.03), (r * 1.18, 0), (r, .03)], BODY.raw(z - .13 + j * .065, a, .34), Z_, st, 16, caps=(False, False))
    # cable raceway up the back
    for z0, z1 in ((5.9, 9.7), (9.74, 14.6), (14.64, 18.8), (22.7, 24.3)):
        s = [BODY.raw((z0 + z1) / 2, 215, .14)]
        cube(M, *s[0], .62, .30, z1 - z0, en if z0 < 20 else bl, .06, 2, yaw=-215)
        for z in np.arange(z0 + .4, z1, .9):
            cube(M, *BODY.raw(z, 215, .20), .70, .24, .08, g, .015, yaw=-215)
    # --- umbilical plates on the right-hand side
    for z, n, words in ((5.0, 5, "GSE"), (13.62, 6, "FUEL"), (20.4, 4, "DATA"), (23.55, 3, "AIR")):
        w = 15
        def ports(d, words=words):
            plating(0, trim=.004, notes=0, wear=1.2, extra=lambda d: d.bolts(.06 * K, .018 * K))(d)
            d.text(words, 0, d.t * .34, .15 * K, 0, "decal", .18)
            hazard(d, np.abs(d.y + d.t * .40) - .05 * K, .2 * K)
        plate(M, BODY, (z - .62, z + .62), (90 - w, 90 + w), .056 * K, .09 * K, g, RT, art=ports, bev=.02 * K, step=.4 * K, lip=.04 * K, seed=90 + n)
        for i in range(n):
            a = 90 + (i % 3 - 1) * 8.6
            q = z + (.20 if i < 3 else -.24)
            r = (.15, .11, .13, .10, .14, .09)[i]
            p, nn = BODY.raw(q, a, .14), out(a)
            turnpart(M, [(r * 1.25, 0), (r * 1.25, .05), (r, .07), (r, .20), (r * 1.12, .21), (r * 1.12, .26), (r * .86, .27), (r * .84, .10), (0, .10)], p, nn, (st, g, "yellow_")[i % 3], 20)
            if i % 3 == 0:                                                    # a hose still coupled, hanging down
                e = BODY.raw(q, a, .52)
                run(M, [BODY.raw(q, a, .30), e, (e[0] * 1.03, e[1] * 1.03, q - .9), (e[0] * 1.01, e[1] * 1.01, q - 1.7)], r * .62, "hose", 10, .35)
                turnpart(M, [(r * .75, 0), (r * .85, -.03), (r * .85, -.20), (r * .6, -.22), (0, -.22)], (e[0] * 1.01, e[1] * 1.01, q - 1.68), Z_, st, 14)
    # small steering jets in fours
    for a in (45, 135, 225, 315):
        p, n = BODY.raw(26.75, a, .06), out(a, .6)
        cube(M, *p, .50, .30, .50, bl, .06, 2, yaw=-a)
        side = np.cross(n, Z_)
        for v, d in ((Z_, .20), (-Z_, .20), (side, .22), (-side, .22)):
            q = np.array(BODY.raw(26.75, a, .16)) + np.array((v[0], -v[1], v[2])) * d
            turnpart(M, [(.05, 0), (.085, .16), (.075, .16), (.035, .02), (0, .02)], tuple(q), v, dk, 14, caps=(False, False))
    # drain and vent pipes, lamps
    for z, a in ((18.0, 150), (12.1, 330), (7.4, 160)):
        run(M, [BODY.raw(z, a, 0), BODY.raw(z, a, .26), BODY.raw(z - .35, a, .30)], .07, st, 12, .1)
        turnpart(M, [(.14, 0), (.15, .03), (.10, .06)], BODY.raw(z, a, .03), out(a), g, 16)
    for z, a, m in ((22.52, 60, "red"), (22.52, 300, "green"), (22.52, 180, "white"), (6.69, 0, "red"), (6.69, 180, "red")):
        lamp(M, S, g3(*BODY.raw(z, a, .13)), out(a), .075 * K, RT, m)


def engines(M, S):
    g, dk, st, bl = "gun", "dark", "steel", "blue"
    # heat shield closing the skirt
    lathe(M, [(3.86 * K, 0), (3.86 * K, .10 * K), (3.6 * K, .16 * K), (.0004, .16 * K)], g3(0, 0, 3.52), -Z_, dk, RT, 64)
    def tiles(d):
        tilework(d, .42 * K, .42 * K, .018 * K, .15, .02)
        for x, y in ((0, 1.72), (1.72, 0), (0, -1.72), (-1.72, 0)):
            d.scorch(x * K, y * K, 1.5 * K, .7, 0)
    face(M, S, g3(0, 0, 3.36), X_, MUZZLE * -1, 5.0 * K, 5.0 * K, dk, tiles, .03 * K, bone=RT, bev=.01 * K, step=1.0 * K, lip=.03 * K) if False else None
    for i, a in enumerate(BELLS):
        x, f, _ = polar(1.78, a, 0)
        b = "engine_%d" % (i + 1)
        c = (x, f, 3.50)
        T = lambda prof, m, seg=40, **k: turnpart(M, prof, c, -Z_, m, seg, b, caps=(False, False), **k)
        T([(1.12, -.10), (1.18, -.06), (1.18, .06), (1.02, .12), (.72, .16)], g)                                     # boot round the gimbal
        for j in range(5):
            T([(.74 - j * .035, .10 + j * .05), (.79 - j * .035, .125 + j * .05), (.74 - j * .035, .15 + j * .05)], "rubber", 30)
        bell = [(.30, .28), (.27, .42), (.30, .56), (.42, .78), (.60, 1.08), (.76, 1.42), (.88, 1.80), (.95, 2.18), (.975, 2.30)]
        T([(.52, .16), (.52, .30), (.34, .34)] + bell + [(1.0, 2.31), (1.0, 2.36), (.955, 2.36)], st, 48)
        T([(r - .035, h) for r, h in bell[::-1]] + [(.20, .26), (0, .26)], dk, 48)
        for h, r in ((.62, .33), (.90, .50), (1.18, .66), (1.48, .785), (1.80, .88), (2.10, .935)):
            T([(r - .01, h - .035), (r + .035, h - .02), (r + .035, h + .02), (r - .01, h + .035)], g, 40)
        for j in range(24):                                                   # cooling tubes laid along the bell
            q = 2 * math.pi * j / 24
            run(M, [(x + (r + .012) * math.cos(q), f + (r + .012) * math.sin(q), 3.50 - h) for r, h in bell[2:]], .020, st, 5, bone=b)
        for j in range(2):                                                    # turbopump, pipes, actuators
            q = rad(-a + 90 + (j * 2 - 1) * 62)
            p = (x + .62 * math.cos(q), f + .62 * math.sin(q))
            canister(M, (*p, 2.72), .15, .52, (bl, g)[j], bone=b, seg=16)
            run(M, [(*p, 3.2), (*p, 3.36), (x + .3 * math.cos(q + .5), f + .3 * math.sin(q + .5), 3.30), (x + .28 * math.cos(q + .8), f + .28 * math.sin(q + .8), 2.96)], .055, st, 9, .08, b)
            run(M, [(x + .98 * math.cos(q + .9), f + .98 * math.sin(q + .9), 3.42), (x + .60 * math.cos(q + .9), f + .60 * math.sin(q + .9), 2.60)], .040, st, 9, bone=b)
            run(M, [(x + .98 * math.cos(q + .9), f + .98 * math.sin(q + .9), 3.42), (x + .80 * math.cos(q + .9), f + .80 * math.sin(q + .9), 3.02)], .065, g, 11, bone=b)
        T([(.36, .46), (.43, .47), (.43, .54), (.36, .55)], "accent_", 32)
    turnpart(M, [(.62, 0), (.62, .10), (.50, .20), (0, .22)], (0, 0, 3.40), -Z_, g, 32)
    for i in range(4):
        x, f, _ = polar(1.10, 45 + 90 * i, 0)
        run(M, [(x * .3, f * .3, 3.25), (x, f, 3.12), (x * 1.6, f * 1.6, 3.42)], .10, st, 12, .2)


def legs(M, S):
    en, bl, g, dk, st = "enamel", "blue", "gun", "dark", "steel"
    for i, a in enumerate(LEGS):
        b = "leg_%d" % (i + 1)
        r3, sd = out(a), np.cross(Z_, out(a))
        W = lambda r, s, z: tuple(np.array(polar(r, a, z)) + np.array((sd[0], -sd[1], 0)) * s)
        hip, foot = W(3.95, 0, 5.55), W(6.75, 0, .72)
        v = np.array(foot) - np.array(hip)
        P = lambda k, s=0, o=0: tuple(np.array(hip) + v * k + np.array((sd[0], -sd[1], 0)) * s + np.array((nrm[0], -nrm[1], nrm[2])) * o)
        ax = unit(g3(*v))
        nrm = unit(r3 - ax * float(r3 @ ax))
        # hip block and main strut
        cube(M, *W(3.78, 0, 5.52), 1.05, .62, .95, g, .08, 2, yaw=-a, bone=b)
        for s in (-1, 1):
            turnpart(M, [(.26, -.07), (.29, -.04), (.29, .04), (.26, .07), (.10, .09), (0, .09)], W(4.02, s * .42, 5.52), sd * s, st, 24, b)
        turnpart(M, [(.25, 0), (.28, .05), (.28, 2.75), (.32, 2.80), (.32, 3.05), (.24, 3.12)], P(.02), ax, g, 26, b)
        turnpart(M, [(.185, 3.0), (.185, 5.45)], P(.02), ax, st, 24, b)
        turnpart(M, [(.33, 1.30), (.345, 1.33), (.345, 1.47), (.33, 1.50)], P(.02), ax, st, 26, b, caps=(False, False))
        for s in (-1, 1):                                                     # side struts to the skirt, with their own pistons
            q = W(3.72, s * 1.62, 4.05)
            e = P(.86, s * .10)
            m = tuple(np.array(q) + (np.array(e) - np.array(q)) * .55)
            run(M, [q, m], .125, g, 14, bone=b), run(M, [m, e], .078, st, 12, bone=b)
            turnpart(M, [(.15, -.05), (.16, 0), (.13, .06)], m, unit(g3(*e) - g3(*q)), st, 16, b)
            cube(M, *W(3.66, s * 1.62, 4.08), .42, .40, .46, g, .05, 2, yaw=-a, bone=b)
            turnpart(M, [(.13, -.24), (.13, .24)], q, sd, st, 14, b)
            run(M, [P(.06, s * .22, .10), P(.3, s * .33, .06), P(.52, s * .34, .06), P(.62, s * .20, .10)], .035, "hose", 8, .2, b)
        # blade of armour over the strut
        L = float(np.linalg.norm(v)) * .56
        def blade(d, i=i):
            shellart(size=.08, hatch=0, vent=0, notes=0)(d)
            hazard(d, np.abs(d.y + d.t * .36) - .40 * K, .5 * K)
            d.text(str(i + 1), 0, .16 * d.t, .62 * K, 0, "decal", .20)
        face(M, S, g3(*P(.30, 0, .36)), np.cross(-ax, nrm), -ax, .92 * K, L * K, en, blade, .07 * K, bone=b, bev=.025 * K, step=.5 * K, lip=.04 * K)
        for k in (.10, .28, .46):
            box(M, (g3(*P(k, 0, .30)), sd, ax, nrm), (.60 * K, .16 * K, .16 * K), S.mat("gun"), b, .02 * K, 1)
        # foot: ball joint, dish, crushed ribs
        turnpart(M, [(.0, .30), (.18, .26), (.26, .12), (.27, 0), (.22, -.14)], (foot[0], foot[1], .62), Z_, st, 24, b)
        turnpart(M, [(.40, .34), (.44, .30), (.62, .24), (1.02, .16), (1.12, .10), (1.12, .03), (1.06, 0), (0, 0)], (foot[0], foot[1], .36), Z_, g, 40, b, caps=(True, False))
        for j in range(8):
            q = 2 * math.pi * j / 8
            d = np.array((math.cos(q), math.sin(q)))
            prism(M, [(.34, .36), (.34, .60), (.48, .58), (1.04, .44), (1.06, .38)], unit(at(d[0], d[1], 0)), Z_, .05, (foot[0] - d[1] * .025, foot[1] + d[0] * .025, .02), g, .008, bone=b) if False else run(M, [(foot[0] + d[0] * .30, foot[1] + d[1] * .30, .70), (foot[0] + d[0] * .98, foot[1] + d[1] * .98, .50)], .05, g, 8, bone=b)


def pad(M, S):
    """The spot it stands on: a ring of concrete, a steel flame grate, marks."""
    B = "pad"
    n = 8
    R0, R1 = 3.0, 9.0
    def slab_(i):
        def art(d):
            shutter(d, [("x", 0)], None, 3, 3)
            y = d.y / K + (R0 + R1) / 2 if False else d.y / K
            hazard(d, np.abs(y - 2.35) - .20, .8 * K) if False else None
            d.paint("accent", np.abs(np.hypot(d.x / K, d.y / K + 6.0) - 7.95) * K - .11 * K, .9)
            d.scorch(0, -d.t * .62, 2.6 * K, .95, 0), d.scorch(d.rng.uniform(-1, 1) * K, -d.t * .3, 1.7 * K, .8, 0)
            if i == 0:
                d.text("PAD 2", 0, .30 * K, .80 * K, 180, "accent", .19)
            d.scuffs(5)
        return art
    for i in range(n):                                                        # eight wedges round the grate
        a = 45 * i
        class Wedge:
            def P(self, t, u, a=a):
                q = math.radians(a + u * 22.5)
                r = t / max(math.cos(math.radians(u * 22.5)), .1) if t > 5 else t + (t / math.cos(math.radians(u * 22.5)) - t) * max(0, (t - R0) / 2)
                return g3(r * math.sin(q), r * math.cos(q), 0)

            def C(self, t, u):
                return self.P(t, u) - Z_

            def N(self, t, u):
                return Z_
        plate(M, Wedge(), (R0 + .04, R1), (-.994, .994), 0, .34 * K, "concrete", B, art=slab_(i), bev=.05 * K, step=1.1 * K, lip=.1 * K, seed=60 + i)
    turnpart(M, [(R0 - .22, .0), (R0 - .22, .35), (R0 + .06, .38), (R0 + .10, .36), (R0 + .10, 0)], (0, 0, 0), Z_, "gun", 48, B, caps=(False, False))
    turnpart(M, [(R0 - .2, .02), (0, .02)], (0, 0, 0), Z_, "dark", 32, B, caps=(False, False))
    for i in range(23):
        x = -2.64 + .24 * i
        h = math.sqrt(max(0, (R0 - .22) ** 2 - x * x))
        cube(M, x, 0, .29, .045, 2 * h, .12, "rusty", .006, bone=B)
    for f in (-1.6, -.55, .55, 1.6):
        h = math.sqrt(max(0, (R0 - .22) ** 2 - f * f))
        cube(M, 0, f, .22, 2 * h, .09, .12, "rusty", .008, bone=B)
    for i in range(8):                                                        # lamps and tie-downs round the edge
        a = 22.5 + 45 * i
        x, f, _ = polar(8.75, a, 0)
        drum(M, (x, f, .44), Z_, .13, .22, "yellow_", 16, .02, B)
        turnpart(M, [(.10, .0), (.10, .07), (.06, .13), (0, .14)], (x, f, .55), Z_, "warm", 14, B, caps=(False, False))
        x, f, _ = polar(7.6, a - 9, 0)
        run(M, [(x - .12, f, .32), (x - .12, f, .46), (x + .12, f, .46), (x + .12, f, .32)], .035, "steel", 8, .06, B)
    # a hose reel cart and its line, left by the crew
    x, f = -6.9, 2.6
    cube(M, x, f, .62, 1.5, .85, .16, "yellow_", .03, 2, yaw=20, bone=B)
    q = place((x, f, 0), 20)
    for sx in (-.52, .52):
        for sf in (-.45, .45):
            turnpart(M, [(.17, -.06), (.19, -.04), (.19, .04), (.17, .06)], q(sx, sf, .53), q.F, "rubber", 18, B)
    turnpart(M, [(.52, -.42), (.52, -.38), (.20, -.36), (.20, .36), (.52, .38), (.52, .42), (.10, .44), (0, .44)], q(-.15, 0, 1.24), q.F, "red_", 30, B)
    for j in range(6):
        turnpart(M, [(.20, -.33 + j * .11), (.42, -.33 + j * .11), (.46, -.275 + j * .11), (.42, -.22 + j * .11), (.20, -.22 + j * .11)], q(-.15, 0, 1.24), q.F, "hose", 28, B, caps=(False, False))
    for s in (-1, 1):
        run(M, [q(-.45, s * .46, .70), q(-.15, s * .46, 1.24), q(.15, s * .46, .70)], .035, "gun", 8, bone=B)
    run(M, [q(.60, -.3, .70), q(.75, -.3, 1.45), q(.75, .3, 1.45), q(.60, .3, .70)], .028, "steel", 8, .08, B)
    run(M, [q(.30, .1, 1.1), q(.75, .4, .42), q(1.4, .9, .40), q(2.0, .2, .40), q(2.7, .5, .40), q(3.2, -.5, .40)], .058, "hose", 9, .4, B)


def spread(i):
    a = LEGS[i]
    return ("leg_%d" % (i + 1), RT, polar(3.95, a, 5.52), polar(5.4, a, 3.0))


SHIP_BONES = [(RT, None, (0, 0, 4), (0, 0, 8)), ("hatch", RT, BODY.raw(23.5, -14, .1), BODY.raw(24.3, -14, .1)), ("nose", RT, (0, 0, 27.44), (0, 0, 29)), ("pad", RT, (0, 0, 0), (0, 0, 1))] + [spread(i) for i in range(4)] \
    + [("engine_%d" % (i + 1), RT, polar(1.78, a, 3.35), polar(1.78, a, 2.2)) for i, a in enumerate(BELLS)]


def build_transport():
    NATURE["frosted"] = _frosted
    return build_place("Orbital Transport", 14.0, {"transport_hull": body, "transport_fittings": lambda M, S: (fittings(M, S), legs(M, S)), "transport_base": lambda M, S: (engines(M, S), pad(M, S))}, SHIP_BONES, res=720, use=("frosted", "concrete", "rusty", "darkglass"),
                       paints=dict(CRADLE_PAINT, accent_=((.62, .22, .030), (.44, .15, .022)), white_=((.60, .61, .60), (.47, .48, .48))), lamps_=dict(lit=(.20, .125, .050)),
                       paint=((.560, .570, .570), (.450, .462, .468)), aged=(.600, .590, .560), second=((.215, .232, .250), (.150, .165, .180)), accent=((.720, .440, .030), (.560, .330, .024)), mark=(.040, .050, .066), glow=(.17, .48, 1.0),
                       grime=.9, wear=-.030, streak=(.40, (.10, .085, .065)), matte=.36)


if __name__ == "__main__":
    finish(build_transport(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
