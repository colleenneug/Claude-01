# ============================================================================
#  ALIEN GATE  (id: alien_gate)   12 m tall
#  A standing ring of armoured metal, heavy at the foot and thin at the crown,
#  with dark crystal bursting out of it. Inside, a second ring of claws turns
#  round a whirlpool of magenta light. Cables as thick as a man run into the
#  ground on every side.
#  Bones: root, field (turns), claws (turns the other way), shards (float)
# ============================================================================
# needs: cyber
ID = "alien_gate"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
CZ, RING = 6.05, 4.75                                                         # middle of the ring, radius of its spine


def spot(a, r=RING, f=0.0, rr=0.0):
    """a: degrees from the foot, going round to the viewer's right."""
    return r * math.sin(rad(a)), f, CZ - r * math.cos(rad(a)), rr


def fat(a):
    """How thick the ring is: a heavy foot, a slim crown, swollen where it grips crystal."""
    k = abs((a + 180) % 360 - 180) / 180
    return 1.02 * (1 - k) ** 1.5 + .42 + .06 * math.cos(rad(a * 9))


class Pool:
    """Flat round sheet that is sucked in toward its middle."""

    def __init__(self, f, deep, s=1):
        self.f, self.d, self.s = f, deep, s

    def P(self, t, u):
        r = math.hypot(t, u) / K
        a = math.atan2(t, u)
        w = .10 * math.sin(3 * a + 4.2 * math.log(r + .25)) * min(1, r / 1.2) * (1 - (min(r, 4.2) / 4.3) ** 6)
        return g3(0, 0, CZ) + X_ * u + Z_ * t + MUZZLE * (self.f - self.d * math.exp(-(r / 1.15) ** 1.3) + w) * K

    def C(self, t, u):
        return self.P(t, u) - MUZZLE * self.s

    def N(self, t, u):
        return MUZZLE * self.s


def swirl(d):
    """The whirlpool: three great arms of light, wound tighter toward the middle, torn into threads."""
    x, y = d.x / K, d.y / K
    r, a = np.hypot(x, y) + 1e-3, np.arctan2(y, x)
    lr = np.log(r + .18)
    q = np.stack([x * .9, y * .9, lr * 1.5], -1).reshape(-1, 3).astype(np.float32)
    n1 = noise2(d, 1.1)
    n2 = noise2(d, .32)
    v = np.zeros_like(r)
    for k, tw, ph, w, p in ((3, 4.2, 0, 1.0, 3.0), (5, 6.5, 1.3, .55, 5.0), (11, 9.5, .4, .42, 7.0), (23, 14.0, 2.0, .30, 9.0)):
        v += w * np.clip(.5 + .5 * np.cos(k * a + tw * lr * 1.6 + ph + 2.2 * n1 + .9 * n2), 0, 1) ** p
    rim = np.exp(-((r - 4.02) / .22) ** 2)
    eye = np.exp(-(r / .55) ** 2)
    v = v * (.40 + .60 * np.exp(-r / 2.4)) * (1 - .55 * np.exp(-(r / .85) ** 2)) + .85 * rim * (.6 + .4 * n2) + 1.5 * eye
    v = v * (1 + .5 * n1)
    d.m["glow"] = np.clip(.015 + .62 * v ** 1.7, 0, 1).astype(np.float32)
    d.m["accent"] = np.clip((v - 1.05) / .85, 0, 1).astype(np.float32)


def field_(M, S):
    R = 4.10 * K
    e = [(i / 60, math.sqrt(max(0, 1 - (2 * i / 60 - 1) ** 2)) * R + 1e-4) for i in range(61)]
    plate(M, Pool(0, 1.1), (-R, R), (-R, R), 0, .010 * K, "pool", "field", T0=[(b, -y) for b, y in e], T1=[(b, y) for b, y in e], bev=.002 * K, step=.21 * K, lip=.004 * K, art=swirl, seed=1)
    g = np.random.default_rng(5)
    for i in range(16):                                                       # streams that stand off the sheet, front and back
        a0, r0, side = g.uniform(0, 360), g.uniform(2.6, 3.95), 1 if i % 2 else -1
        turn_ = g.uniform(100, 210)
        P = []
        for k in np.linspace(0, 1, 13):
            r = r0 * (1 - .72 * k)
            a = a0 + turn_ * k ** .8
            P.append(tuple(g3(*spot(a, r, side * (.10 + .34 * math.sin(math.pi * k)) - 1.1 * math.exp(-(r / 1.15) ** 1.3))[:3])))
        w = g.uniform(.010, .030)
        tube(M, P, lambda t, w=w: w * K * max(.05, math.sin(math.pi * min(1, t * 1.05)) ** .7), "plasma", "field", 6, 34)


def ring(M, S):
    """The body: four overlapping skins of armour round a dark core."""
    A = np.linspace(0, 360, 37)
    loop = lambda f, k=1.0, r=RING: [(*spot(a, r, f)[:3], fat(a) * k) for a in A]
    core = Strand(loop(0, .80), front=(0, 1, 0), flat=(.62, .74, .74), n=74)
    core_of(M, core, "deep", 0, 26, 110, ends=(False, False))
    for s in (1, -1):
        sk = Strand(loop(0, .80), front=(0, s, 0), flat=(.66, .80, .5), n=74)
        for half in ((0.0, .5), (.5, 1.0)):                                   # plates climb both sides and meet at the crown
            if half[0] == 0:
                armour(M, sk, 1.42, seed=5 + s, span=64, th=.075, off=.02, lift=.17, ridge=.16, t=(0, .487), songs=.75, lit=.8, step=.30)
            else:
                mirror_ = Strand([(-x, f, z, r) for x, f, z, r in loop(0, .80)], front=(0, s, 0), flat=(.66, .80, .5), n=74)
                armour(M, mirror_, 1.42, seed=7 + s, span=64, th=.075, off=.02, lift=.17, ridge=.16, t=(0, .487), songs=.75, lit=.8, step=.30)
    # outer keel: blades like a cockscomb, tall at the shoulders
    for i in range(36):
        a = 10 * i + 5
        if min(a, 360 - a) < 30:
            continue
        w = fat(a)
        up = math.sin(rad(min(a, 360 - a) * .9)) ** 2
        L = (.38 + .75 * up * (1 if i % 3 == 0 else .55)) * (1.15 if i % 3 == 0 else 1)
        sw = 7 if a < 180 else -7                                             # they lean toward the crown
        r0 = RING + w * .42
        p = [spot(a, r0 - .10), spot(a + sw * .35, r0 + L * .45), spot(a + sw, r0 + L)]
        horn(M, [(0, tuple(g3(*p[0][:3])), .115 * w * K, .30 * w * K, .34 * w * K), (.5, tuple(g3(*p[1][:3])), .080 * w * K, .20 * w * K, .22 * w * K), (1, tuple(g3(*p[2][:3])), .008 * K, .014 * K, .014 * K)], "xsteel" if i % 3 else "shell", RT, 10, 9, front=(math.sin(rad(a)), 0, -math.cos(rad(a))))
    # inner race: a channel of bright metal with lamps, the claws run in it
    for s in (1, -1):
        for i in range(24):
            a0, a1 = 15 * i + .6, 15 * i + 14.4
            am = (a0 + a1) / 2
            rin = RING - fat(am) * .46
            class Band:
                P = staticmethod(lambda t, u, s=s, rin=rin: g3(*spot(u, rin - .05 - t / K + .10 * abs(math.sin(rad(u * 12))) ** 6, s * (.16 + .5 * max(0, t / K)))[:3]))
                C = staticmethod(lambda t, u: g3(*spot(u, RING, 0)[:3]))
                N = staticmethod(lambda t, u, s=s: MUZZLE * s)
            plate(M, Band, (-.10 * K, .20 * K), (a0, a1), 0, .05 * K, "bronze" if i % 4 == 0 else "xsteel", RT, bev=.008 * K, step=.30 * K, lip=.01 * K, seed=i, art=art_shell(.012, .005, lit=[[(-.6, .1), (.6, .1)]] if i % 2 else (), slots=() if i % 2 else [(0, 0, .30, .10, 5, 90)]))
    rr = [tuple(g3(*spot(a, RING - fat(a) * .46 - .03)[:3])) for a in np.linspace(0, 360, 73)]
    tube(M, rr, .06 * K, "vein", RT, 8, 144, caps=(False, False))


def claws(M, S):
    """Second ring: nine hooked emitters on a thin hoop, comb the field as they turn."""
    hoop = [tuple(g3(*spot(a, 4.02)[:3])) for a in np.linspace(0, 360, 73)]
    tube(M, hoop, .075 * K, "deep", "claws", 10, 120, caps=(False, False))
    for i in range(36):
        a = 10 * i
        c = g3(*spot(a, 4.02)[:3])
        t = unit(g3(*spot(a + 1, 4.02)[:3]) - g3(*spot(a - 1, 4.02)[:3]))
        turnpart(M, [(.078, -.10), (.105, -.08), (.112, 0), (.105, .08), (.078, .10)], tuple(np.array(spot(a, 4.02)[:3])), t, "xsteel" if i % 4 else "bronze", 12, "claws", caps=(False, False))
    for i in range(9):
        a = 40 * i
        for s in (1, -1):
            p = [spot(a, 4.10, s * .02), spot(a + 3, 3.86, s * .34), spot(a + 8, 3.40, s * .40), spot(a + 15, 2.86, s * .16)]
            horn(M, [(k, tuple(g3(*q[:3])), w * .5 * K, w * K, w * K) for k, q, w in zip((0, .30, .68, 1), p, (.15, .13, .085, .006))], "shell", "claws", 10, 13, front=(0, -s, 0))
        q = spot(a + 16.5, 2.76)
        turnpart(M, [(0, -.10), (.05, -.06), (.066, 0), (.05, .06), (0, .10)], q[:3], unit(g3(*spot(a + 24, 2.6)[:3]) - g3(*q[:3])), "vein", 12, "claws")
        run(M, [spot(a + 2, 3.95)[:3], spot(a + 6, 3.55)[:3], spot(a + 11, 3.12)[:3], spot(a + 16, 2.80)[:3]], .022, "bronze", 6, .1, bone="claws")


def crystals(M, S):
    g = np.random.default_rng(3)
    for i, (a, n, size) in enumerate(((62, 7, 1.7), (298, 7, 1.9), (112, 6, 1.35), (243, 6, 1.5), (152, 5, 1.0), (205, 5, 1.15), (28, 5, .9), (334, 5, 1.0))):
        for s in (1, -1):
            w = fat(a)
            x, f, z, _ = spot(a, RING + w * .30, s * w * .34)
            cluster(M, (x, f, z), (math.sin(rad(a)) * 1.1, s * .75, -math.cos(rad(a)) * 1.1 + .15), n - (s < 0), size, 100 + i * 2 + s, spread=.55)
    for i in range(11):                                                       # shards that have let go and hang in the air
        a = (g.uniform(70, 170) if i % 2 else g.uniform(190, 290))
        r = RING + fat(a) * .5 + g.uniform(.9, 1.7)
        x, f, z, _ = spot(a, min(r, 5.9), g.uniform(-.9, .9))
        shard(M, g3(x, f, min(z, 11.2)), unit(vec(math.sin(rad(a)), g.uniform(-.5, .5), .6 - math.cos(rad(a)))), g.uniform(.25, .62) * K, g.uniform(.05, .10) * K, 300 + i, "crystal", "shards")


def ground(M, S):
    """Foot: stepped slabs to walk through, roots and cables going down."""
    for s in (1, -1):
        for i, (w, d0, d1, z) in enumerate(((3.9, .2, 1.25, .90), (4.6, 1.15, 1.75, .60), (5.4, 1.65, 2.30, .30))):
            n = 5 + i
            for j in range(n):
                x0 = -w / 2 + w * j / n
                wj = w / n - .03
                pan(M, S, x0 + w / n / 2, s * (d0 + d1) / 2, z, wj, d1 - d0, "shell" if (i + j) % 2 else "deep", art_shell(.030, .010, .06, lit=[[(-.8, -.72), (.8, -.72)]] if j % 2 == i % 2 else (), songs=[dict(pts=[(-.5, -.3), (0, .1), (.5, -.2)], lines=4, gap=.03, notes=6, lit=1, fan=.7)] if (i * 3 + j) % 4 == 1 else ()), .30, "up", bev=.02, step=.4)
    g = np.random.default_rng(9)
    hi = lambda x, f: .10 + 1.05 * math.exp(-((x / 2.6) ** 2 + (f / 1.05) ** 2) ** 1.4) + .16 * fbm(np.array([[x * 1.1, f * 1.1, 0]], float), 4, 3)[0]
    out = lambda u, v: ((5.6 + .5 * math.sin(7 * v * 3.14)) * (2 * u - 1) * math.sqrt(max(.05, 1 - .72 * (2 * v - 1) ** 2)), (3.4 + .3 * math.sin(u * 17)) * (2 * v - 1))
    field(M, -5.6, 5.6, -3.4, 3.4, lambda x, f: max(.015, hi(x, f) * max(0, 1 - ((x / 5.9) ** 2 + (f / 3.7) ** 2) ** 2)), "deep", 44, 30, base=-.05, edge=out)
    for i in range(16):                                                       # roots
        a = 22.5 * i + g.uniform(-6, 6)
        if abs(math.sin(rad(a))) < .34:                                       # keep the way in clear
            continue
        d = np.array((math.sin(rad(a)), math.cos(rad(a))))
        s = 1 if d[0] > 0 else -1
        L = g.uniform(2.4, 3.6) * (1 if abs(d[0]) > .7 else .8)
        p0 = np.array((s * g.uniform(1.4, 2.2), g.uniform(-.4, .4)))
        e = np.array((-d[1], d[0])) * g.uniform(-.7, .7)
        P = [(*(p0), 1.55 + g.uniform(-.2, .5), .34), (*(p0 + d * L * .22), .95, .30), (*(p0 + d * L * .48 + e * .6), .38, .23), (*(p0 + d * L * .76 + e), .16, .15), (*(p0 + d * L * 1.0 + e * .7), -.02, .06)]
        st = Strand(P, front=(0, 0, 1), flat=(1, 1, .7), n=16)
        core_of(M, st, seg=14)
        armour(M, st, .62, seed=200 + i, span=84, th=.040, lift=.07, ridge=.08, songs=.5, lit=.5, thorns=2 if i % 3 == 0 else 0, step=.22)
    for i in range(12):                                                       # cables, bundled, sinking into the floor
        s = 1 if i % 2 else -1
        f = (-1) ** (i // 2)
        x0 = s * (2.0 + .30 * (i // 4))
        z0 = 2.0 + .75 * (i // 4)
        ex, ef = s * g.uniform(3.4, 5.5), f * g.uniform(1.2, 3.1)
        hoses(M, [(x0 + s * .35, f * .45, z0), (x0 + s * .75, f * .80, z0 - .25), (x0 * .6 + ex * .4, ef * .55, .75), (x0 * .25 + ex * .75, ef * .85, .22), (ex, ef, .03), (ex + s * .5, ef + f * .35, -.10)], 3 if i % 3 else 4, g.uniform(.055, .085), 60 + i, .13, light=.4 if i % 3 == 0 else 0)
        turnpart(M, [(.26, -.10), (.32, 0), (.29, .14), (.20, .22)], (x0 + s * .30, f * .42, z0 + .04), unit(vec(s, -f * .7, -.1)), "xsteel", 16)
    inside = lambda a, b: (a / 5.4) ** 2 + (b / 3.2) ** 2 < 1
    top = lambda a, b: (a, b, max(.015, hi(a, b) * max(0, 1 - ((a / 5.9) ** 2 + (b / 3.7) ** 2) ** 2)) + .012)
    for i in range(14):
        a = g.uniform(0, 360)
        vein_tree(M, (2.6 * math.sin(rad(a)), 1.5 * math.cos(rad(a))), 90 - a, 2.6, .034, top, 70 + i, inside=inside, step=.24, wild=20)
    for i, (x, f, n) in enumerate(((3.6, 1.9, 1.0), (-3.9, 1.5, 1.15), (-3.2, -2.0, .9), (3.9, -1.5, 1.05), (4.8, .4, .7), (-4.9, -.3, .75))):
        cluster(M, (x, f, .05), (x * .06, f * .06, 1), 6, n, 400 + i, spread=.5)
    scatter(M, 60, lambda g: (lambda a, q: (5.5 * q * math.sin(a), 3.3 * q * math.cos(a), .06))(g.uniform(0, 6.28), g.uniform(.62, .98)), (.06, .34), ("deep", "crystal", "deep"), 12)


def build_alien_gate():
    c = (0, 0, CZ)
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("field", RT, c, (0, 1, CZ)), ("claws", RT, c, (0, 1, CZ)), ("shards", RT, c, (0, 0, CZ + 1))]
    R = build_place("Alien Gate", 6.2, {"gate_ring": lambda M, S: (ring(M, S), crystals(M, S)), "gate_field": lambda M, S: (field_(M, S), claws(M, S)), "gate_foot": ground}, bones, res=700,
                       alien=dict(glow=MAGENTA_, core=(1.0, .62, .86), fire=((.060, .001, .030), MAGENTA_, (1.0, .50, .78)), gem=((.012, .006, .024), (.062, .022, .100), (.400, .170, .500), .18), gemscale=.9, shell=((.019, .017, .032), (.060, .054, .090)), deep=((.0085, .0078, .0128), (.027, .024, .038)), bronze=((.135, .055, .105), (.300, .145, .240)), oil=(.080, .020, .110), scale=.5))
    R["power"] = {"gate_field": 1.7, "gate_foot": 3.0, "gate_ring": 3.0}                                           # the whirlpool: strong, but its magenta must not wash out to white
    return R


if __name__ == "__main__":
    finish(build_alien_gate(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
