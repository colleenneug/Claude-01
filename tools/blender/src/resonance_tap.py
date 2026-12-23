# ============================================================================
#  RESONANCE TAP  (id: resonance_tap)   the shipmind's tuning fork, 3.2 m
#  Five blades of blue-black metal grown round a column of violet light and
#  twisted like a rope, crystal pushing out of the seams, roots in the ground
#  and three broken rings that hang in the air around the crown.
#  Bones: ring1, ring2, ring3 - turn each about its own length to spin it.
# ============================================================================
ID = "resonance_tap"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BD, N_ = "spire", 5
ridge = lambda hgt, w=.5: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1) / w))
GIRTH = ((-.05, .400), (.12, .345), (.35, .268), (.70, .204), (1.10, .160), (1.50, .140), (1.85, .158), (2.12, .170), (2.40, .132), (2.70, .096), (3.20, .060))
RINGS = ((2.120, .500, (.22, -.14, 1), 8, 3), (2.530, .390, (-.26, .16, 1), 7, 1), (2.880, .285, (.16, .24, 1), 5, 2))


class Spire:
    """Twisted column. t = height in metres, u = degrees round, carried along by the twist."""

    def __init__(self, k=1.0):
        self.k = k

    def turn(self, t):
        return 138 * t + 14 * math.sin(2.1 * t)

    def C(self, t, u=0):
        return vec(.058 * math.sin(2.0 * t + .3) - .017, .040 * math.sin(1.6 * t + 2.0) - .036, t)

    def R(self, t):
        return float(hermite([g[0] for g in GIRTH], [[g[1]] for g in GIRTH], min(max(t, GIRTH[0][0]), GIRTH[-1][0]))[0]) * self.k

    def out(self, t, u):
        a = rad(u + self.turn(t))
        return vec(math.sin(a), -math.cos(a), 0)

    def P(self, t, u):
        lobe = 1 + .055 * math.cos(rad(N_ * u))
        return self.C(t) + self.out(t, u) * self.R(t) * lobe

    def N(self, t, u):
        return _normal(self, t, u, 4e-3, 1.0)


def shard(M, p, d, L, r, seed, mat="crystal", bone=BD):
    """Six-sided crystal with a crooked point."""
    g = np.random.default_rng(seed)
    d = unit(d)
    x = unit(np.cross(d, vec(.31, .87, .13)))
    y = np.cross(d, x)
    bm = bmesh.new()
    a0 = g.uniform(0, 60)
    rr = r * g.uniform(.78, 1.18, 6)
    loops = []
    for f, k in ((-.12, .80), (.58 + g.uniform(-.08, .08), 1.0)):
        loops.append([bm.verts.new(Vector(p + d * L * (f + (.05 * g.uniform(-1, 1) if f > 0 else 0)) + (x * math.cos(rad(a0 + 60 * i)) + y * math.sin(rad(a0 + 60 * i))) * rr[i] * k)) for i in range(6)])
    tip = [bm.verts.new(Vector(p + d * L * (1 - .05 * i) + x * r * (.16 - .30 * i) + y * r * (.10 * (-1) ** i))) for i in range(2)]
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new((loops[0][i], loops[0][j], loops[1][j], loops[1][i]))
    for i in range(6):
        j = (i + 1) % 6
        q = tip[0] if i in (5, 0, 1) else tip[1]
        w = tip[0] if j in (5, 0, 1) else tip[1]
        bm.faces.new((loops[1][i], loops[1][j], w) if q is w else (loops[1][i], loops[1][j], w, q))
    bm.faces.new(loops[0][::-1])
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lay = bm.faces.layers.int.new("bev")
    res = bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > rad(12)], offset=r * .085, segments=1, profile=.5, affect="EDGES", clamp_overlap=True)
    for f in res["faces"]:
        f[lay] = 1
    bm_part(M, bm, mat, bone)


# ------------------------------------------------------------------- parts ---
def core(M, S):
    """The voice: a column of light seen through the cracks, wrapped in cable."""
    col = Spire(.50)
    grid_tube(M, [[col.P(t, u) + col.out(t, u) * .010 * math.sin(13 * t + rad(3 * u)) for u in range(0, 360, 30)] for t in np.linspace(.02, 2.66, 56)], "plasma", BD)
    I = Spire(.80)
    for k in range(N_):
        for s in (-1, 1):
            cable(M, [I.P(t, 72 * k + 36 + s * (13 + 3 * math.sin(5 * t + k))) for t in np.linspace(.02, 2.52, 22)], lambda f: .0170 - .0070 * f, "hose", BD, 7, .0130, 1.2, light=.35 if (k + s) % 3 == 0 else 0.0, gap=.0340)


def blades(M, S):
    """Overlapping leaves climb each of the five blades to the crown."""
    cuts = (.055, .400, .760, 1.110, 1.450, 1.780, 2.080, 2.340, 2.560)
    for k in range(N_):
        for i in range(8):
            t0, t1 = cuts[i] + .030 * (k % 2), cuts[i + 1] + .030 * (k % 2) + .050
            u, w = 72 * k, (25.5, 24.5, 25.5, 26.5, 26.5, 24.5, 24, 23)[i]
            L, big = t1 - t0, i % 2 == 0
            song_ = dict(pts=[(-.46, -.80), (-.36, -.10), (-.52, .62)], lines=4, gap=.0068, notes=8, lit=2, fan=.7)
            crk = {(0, 1): [((.1, -.1), 74, .20, .0030, 10)], (0, 3): [((.4, .3), 230, .13, .0026, 7)], (2, 2): [((-.2, -.5), 80, .17, .0028, 9)], (3, 0): [((.2, .2), 262, .14, .0026, 8)], (4, 4): [((0, -.2), 96, .16, .0026, 8)], (1, 5): [((.2, -.6), 88, .15, .0026, 8)], (3, 6): [((-.1, 0), 70, .10, .0022, 6)]}.get((k, i), ())
            plate(M, S, (t0, t1), (u - w, u + w), .0080 + .0060 * (1 - i / 8), .0220 - .0085 * i / 8, "shell" if big else "deep", BD, bev=.0055 - .0018 * i / 8, step=.0640, lip=.014, eb=(.5,), seed=10 * k + i,
                  T0=[(0, t0 + .060), (.5, t0), (1, t0 + .060)], T1=[(0, t1 - .090), (.28, t1 - .030), (.5, t1 + .030), (.72, t1 - .030), (1, t1 - .090)], U0=[(0, u - w * .72), (.30, u - w), (.75, u - w * .92), (1, u - w * .62)], U1=[(0, u + w * .72), (.30, u + w), (.75, u + w * .92), (1, u + w * .62)],
                  h=lambda a, b, i=i: (.034 - .018 * i / 8) * max(0.0, 1 - abs(2 * b - 1) / .55) * (.35 + .65 * a), art=art_shell(.0090 - .003 * i / 8, .0038, .0190 if big else 0, songs=[song_, {**song_, "pts": [(-x_, y_) for x_, y_ in song_["pts"]], "lit": 1}] if big else (), inlay=[[(-.10, -.75), (-.13, 0), (-.05, .60)], [(.10, -.75), (.13, 0), (.05, .60)]] if big else [],
                                grooves=[] if big else [[(q, -.80 + .25 * abs(q)), (q * .92, .0), (q * .55, .66 - .3 * abs(q))] for q in (-.66, -.44, -.22, .22, .44, .66)], lit=[[(-.33, -.55), (-.31, .30)]] if not big and k % 2 else (), cracks=crk))
            # thorns where one leaf overlaps the next
            if (i + k) % 2 == 0 and i < 7:
                p, n = S.P(t1 - .010, u), S.out(t1, u)
                z, q = vec(0, 0, 1), .85 - .06 * i
                horn(M, [(0, tuple(p + n * .012 - z * .040), .0110 * q, .026 * q, .030 * q), (.45, tuple(p + n * .058 * q + z * .020), .0085 * q, .018 * q, .021 * q), (1, tuple(p + n * .118 * q + z * .105 * q), .0008, .002, .002)], "steel", BD, 10, 7, front=tuple(n), sharp=1.45)
    # thin ribs spiralling the other way, tying the blades together
    for k in range(3):
        path = [S.C(t) + vec(math.sin(a), -math.cos(a), 0) * (S.R(t) + .068 - .012 * t) for t, a in ((t, rad(120 * k - 235 * t)) for t in np.linspace(.10, 2.42, 26))]
        tube(M, path, lambda f: .0140 - .0060 * f, "deep", BD, 7, 56)
        for j in range(2, 24, 3):
            p, n = path[j], unit(path[j] - S.C(path[j][2]))
            lathe(M, [(.0090, -.016), (.0165, -.011), (.0165, .011), (.0090, .016)], p, path[j + 1] - path[j - 1], "deep", BD, 9, caps=(False, False))


def crown(M, S):
    """The blades open like a tuning fork around a naked crystal."""
    for k in range(N_):
        long_ = k % 2 == 0
        top = 3.200 if k == 0 else 3.080 if long_ else 2.930
        q = lambda t, r, tw=0: tuple(S.C(2.60) * vec(1, 1, 0) + vec(0, 0, t) + S.out(t, 72 * k + tw) * r)
        hh = top - 2.50
        horn(M, [(0, q(2.500, .118), .0200, .044, .044), (.25, q(2.50 + hh * .25, .148, -22), .0185, .042, .040), (.55, q(2.50 + hh * .55, .150, -52), .0145, .034, .032), (.82, q(2.50 + hh * .82, .112, -84), .0085, .020, .019), (1, q(top, .056, -108), .0009, .003, .003)], "shell" if long_ else "steel", BD, 14, 20, front=tuple(np.cross(S.out(2.7, 72 * k), vec(0, 0, 1))), sharp=1.35)
    c = S.C(2.60)
    shard(M, c + vec(0, 0, 0), vec(.02, -.03, 1), .420, .050, 3, "plasma")
    for k in range(3):
        a = rad(120 * k + 25)
        shard(M, c + vec(math.cos(a), math.sin(a), 0) * .050 - vec(0, 0, .05), vec(math.cos(a) * .30, math.sin(a) * .30, 1), .260 - .04 * k, .030, 5 + k, "plasma" if k == 1 else "crystal")


def crystals(M, S):
    """Dark crystal forcing its way out between the blades."""
    g = np.random.default_rng(12)
    for t, k, n, size in ((.10, 0, 5, 1.25), (.13, 2, 4, 1.10), (.08, 3, 5, 1.30), (.62, 4, 3, .72), (.98, 1, 4, .70), (1.38, 3, 3, .56), (1.72, 0, 3, .58), (2.02, 2, 3, .46), (.40, 1, 3, .85)):
        u = 72 * k + 36
        p, o = S.P(t, u) - S.out(t, u) * .030, S.out(t, u)
        side = np.cross(o, vec(0, 0, 1))
        for i in range(n):
            d = o * 1.0 + side * g.uniform(-.85, .85) + vec(0, 0, 1) * g.uniform(.25, 1.25)
            L = size * g.uniform(.15, .30) * (1.25 if i == 0 else .85)
            shard(M, p + side * g.uniform(-.040, .040) * size + vec(0, 0, 1) * g.uniform(-.06, .06) * size, d, L, L * g.uniform(.15, .21), int(g.integers(1e6)))


def roots(M, S):
    """Claws that hold the ground, and the cables that listen under it."""
    for k in range(N_):
        u = 72 * k + 6
        o = lambda r, z, du=0: tuple(S.C(0) * vec(1, 1, 0) + S.out(0, u + du) * r + vec(0, 0, z))
        horn(M, [(0, o(.250, .420), .0400, .085, .070), (.28, o(.395, .330, 4), .0420, .082, .066), (.60, o(.560, .150, 10), .0320, .058, .050), (.86, o(.670, .020, 16), .0170, .030, .028), (1, o(.720, -.070, 20), .0020, .004, .004)], ("shell", "deep")[k % 2], BD, 14, 18, front=tuple(S.out(0, u) * .5 + vec(0, 0, 1)), sharp=1.45)
        horn(M, [(0, o(.440, .345, 4), .0120, .030, .030), (.5, o(.500, .395, 6), .0090, .020, .022), (1, o(.585, .425, 10), .0008, .002, .002)], "steel", BD, 10, 7, front=(0, 0, 1), sharp=1.45)
    lathe(M, [(.300, -.030), (.352, .000), (.366, .040), (.352, .078), (.322, .092)], (S.C(0)[0], S.C(0)[1], 0), (0, 0, 1), "deep", BD, 40, caps=(False, False))
    lathe(M, [(.3560, .0320), (.3720, .0400), (.3560, .0480)], (S.C(0)[0], S.C(0)[1], 0), (0, 0, 1), "light", BD, 40, wear=False, caps=(False, False))
    g = np.random.default_rng(8)
    for k in range(17):
        a = rad(360 * k / 17 + g.uniform(-7, 7))
        e, s = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
        far, w = g.uniform(.72, 1.12), g.uniform(-.12, .12)
        r = g.uniform(.0130, .0215)
        pts = [e * .26 + vec(0, 0, g.uniform(.20, .36)), e * .40 + s * w * .2 + vec(0, 0, g.uniform(.10, .17)), e * (.40 + (far - .40) * .35) + s * w + vec(0, 0, r * 1.1), e * (.40 + (far - .40) * .70) + s * w * .1 + vec(0, 0, r * .9), e * far - s * w * .9 + vec(0, 0, -.045)]
        cable(M, pts, lambda f, r=r: r * (1 - .55 * f), "hose", BD, 7, .0130, 1.2, light=.45 if k % 4 == 0 else 0.0, gap=.0330)
        if k % 2:                                                       # a finer root splits off
            q = pts[2]
            tube(M, [q, q + e * .10 + s * .07 * (-1) ** (k // 2) + vec(0, 0, -.002), q + e * .20 + s * .17 * (-1) ** (k // 2) + vec(0, 0, -.030)], lambda f, r=r: r * .55 * (1 - .7 * f), "deep", BD, 6, 9)


def rings(M, S):
    """Three hoops of toothed plates that turn on nothing."""
    for j, (z, R, ax, n, gone) in enumerate(RINGS):
        c, b, sz = S.C(z), "ring%d" % (j + 1), (1.0, .82, .66)[j]
        Q = Hoop(c, ax, R, .034 * sz, .030 * sz, 2.6, up=(0, -1, .2))
        span = 360 / n
        for k in range(n):
            a, e = span * k + 3.2, span * (k + 1) - 3.2
            if k == gone:                                               # a broken stretch: splinters still in formation
                for i in range(4):
                    t = a + (e - a) * (i + .5) / 4
                    shard(M, Q.C(t, 0) + Q.a * .012 * (-1) ** i, Q.along(t) + Q.dir(t) * .25 * (-1) ** i, .075 * sz, .017 * sz, 40 + i + 9 * j, "deep" if i % 2 else "crystal", b)
                continue
            m = (a + e) / 2
            plate(M, Q, (a, e), (-118, 118), 0, .0095 * sz, ("shell", "deep")[(k + j) % 2], b, bev=.0032 * sz, step=.0420, lip=.007, eb=(.5,), seed=50 + 10 * j + k, T0=[(0, a + 4), (.5, a - 1), (1, a + 4)], T1=[(0, e), (.5, e - 4), (1, e)], h=ridge(.0110 * sz, .55),
                  art=art_shell(.0054, .0026, songs=[dict(pts=[(-.52, -.78), (-.44, 0), (-.52, .78)], lines=3, gap=.0054, notes=6, lit=2)] if k % 2 == 0 else (), cracks=[((.4, .2), -90, .070, .0019, 4)] if k == 0 else ()))
            tube(M, [Q.C(t, 0) for t in np.linspace(a + 1, e - 1, 7)], .0115 * sz, "light", b, 6, 9)
            p = lambda deg, o: tuple(Q.c + Q.dir(deg) * (R + .034 * sz + o))
            horn(M, [(0, p(m + 6, -.004), .0100 * sz, .019 * sz, .019 * sz), (.45, p(m, .030 * sz), .0075 * sz, .014 * sz, .014 * sz), (1, p(m - 8, .092 * sz), .0007, .0018, .0018)], "steel", b, 10, 7, front=tuple(Q.dir(m)), sharp=1.45)


# ----------------------------------------------------------------- colours ---
VIOLET = (.105, .008, .430)


def tap_materials():
    M = cyber_materials(shell=((.016, .024, .062), (.055, .076, .158)), deep=((.0085, .0105, .022), (.027, .033, .058)), steel=((.082, .088, .118), (.190, .200, .250)), bronze=((.085, .050, .170), (.200, .135, .350)), shine=(.40, .43, .56),
                        oil=(.075, .018, .130), burnt=(.020, .010, .036), dust=(.080, .076, .080), dusty=.55, cable=((.0070, .0072, .0100), (.020, .021, .030), (.070, .072, .095)), glow=VIOLET, core=(.62, .30, 1.0))

    def crystal(N):
        """Blue-black glass with light caught deep inside."""
        n1, n2 = N.noise(9, 5, .6, dist=.6), N.noise(34, 5, .6)
        vein = N.math("POWER", N.sub(1, N.math("ABSOLUTE", N.mul(N.sub(N.noise(7, 4, .55, dist=1.1), .5), 2))), 44)
        edge = N.attr("wear")
        col = N.mix(n1, (.006, .009, .030), (.024, .034, .100))
        col = N.mix(N.mul(edge, N.step(.35, .60, n2)), col, (.055, .070, .170))
        em = N.mix(N.math("MULTIPLY", vein, .42, clamp=True), (0, 0, 0), VIOLET)
        return dict(color=col, metal=.10, rough=N.add(.07, N.mul(n2, .16)), height=N.mul(n2, .0004), emit=em, power=5.0, round=.0010)

    def plasma(N):
        """The note itself: filaments of violet that never quite touch."""
        n1, n2 = N.noise(5, 5, .6, dist=1.4), N.noise(16, 5, .65, dist=.9)
        fil = N.math("POWER", N.sub(1, N.math("ABSOLUTE", N.mul(N.sub(n2, .5), 2.4))), 7)
        v = N.math("ADD", N.mul(fil, .78), N.mul(N.step(.40, .80, n1), .24), clamp=True)
        em = N.mix(N.step(.80, 1.0, v), N.mix(v, (.016, .002, .070), VIOLET), (.42, .16, .90))
        return dict(color=(.02, .006, .05), metal=0.0, rough=.35, height=N.mul(fil, .0012), emit=em, power=5.0, round=.0010)
    M["crystal"], M["plasma"] = material("Crystal", crystal, "hard"), material("Plasma", plasma, "hard")
    return M


def build_resonance_tap():
    new_scene("Resonance Tap")
    CANVASES.reset()
    mats = tap_materials()
    S, M = Spire(), Mesh()
    for part in (core, blades, crown, crystals, roots, rings):
        part(M, S)
    tap = M.build("Tap", mats)
    log("grown")
    sets = {"resonance_tap": [(o, None) for o in tap.values()]}
    every = list(tap.values())
    CANVASES.finish(every, mats.values())
    for o in every:
        even_normals(o)
    bones = [("root", None, (0, 0, 0), (0, .20, 0)), (BD, "root", (0, 0, .05), (0, 0, 1.6))]
    for j, (z, R, ax, n, gone) in enumerate(RINGS):
        bones.append(("ring%d" % (j + 1), BD, S.C(z), S.C(z) + unit(vec(*ax)) * .16))
    rig = machine_rig("ResonanceTap", bones)
    POSES[:] = [{}, {"ring%d" % (j + 1): [(tuple(unit(vec(*r[2]))), 25 + 30 * j)] for j, r in enumerate(RINGS)}]
    return dict(rig=rig, sets=sets, mats=mats, cull=("none",), parts=every, detail=[])


if __name__ == "__main__":
    finish(build_resonance_tap(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
