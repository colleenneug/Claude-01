# ============================================================================
#  WRAITH STRIDER  (id: strider_wraith)   the scout, 1.83 m, A-pose
#  "Nine-tenths of a person and all of a knife."  Matte blade armour, bound
#  forearms, thigh sheaths, a faceless mask under a deep hood and torn cloak.
# ============================================================================
ID = "strider_wraith"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = .989                                   # modelling size -> real size
CHAR, STEEL, DARK, JET = "enamel", "gun", "dark", "blue"
CH, AB, LO, HD, PE = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-spine.006", "DEF-spine"

set_arm(vec(.180, .008, 1.484), vec(.378, .026, 1.272), vec(.549, -.012, 1.088), vec(.64, -.10, -.76), .94)
HEAD_K = .945                                 # helmet size
hz = lambda z: 1.585 + (z - 1.585) * HEAD_K
flipu = lambda pts: [(a, -u) for a, u in pts]
ridge = lambda hgt, w=.5: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1) / w))


def surfaces():
    s = body_surfaces(.90)
    s["collar"] = Limb([(1.495, (0, .010, 1.495), .122, .100, .108, 2.1), (1.535, (0, .008, 1.535), .098, .090, .096, 2.0), (1.580, (0, .004, 1.580), .088, .090, .094, 2.0),
                        (1.625, (0, .004, 1.625), .091, .094, .100, 2.0), (1.660, (0, .006, 1.660), .097, .098, .108, 2.0)])
    s["wrap"] = Limb([(t, arm_c(t), a, b, c, 2.0) for t, a, b, c in (
        (L_UP + .010, .0470, .0480, .0470), (L_UP + .045, .0490, .0495, .0480), (L_UP + .085, .0480, .0490, .0465), (L_UP + .130, .0425, .0450, .0425), (L_UP + .180, .0355, .0390, .0360),
        (L_ARM - .020, .0300, .0350, .0320), (L_ARM + .010, .0285, .0345, .0320))])
    s["hip"] = Limb([(z, (x, y, z), a, b, c, 2.2) for z, x, y, a, b, c in (
        (.74, .105, -.004, .088, .094, .090), (.86, .099, .000, .093, .100, .100), (.96, .082, .004, .096, .108, .106), (1.05, .062, .004, .094, .104, .100))])
    s["greave"] = Limb([(z, (x, y, z), a, b, c, 2.15) for z, x, y, a, b, c in (
        (.12, .125, .010, .040, .044, .044), (.20, .124, .010, .043, .046, .047), (.29, .122, .010, .052, .051, .060), (.37, .119, .008, .058, .057, .066),
        (.44, .117, .004, .058, .062, .060), (.50, .116, .001, .055, .063, .055))])
    s["foot"], s["ank"] = foot_surfaces(.91, .93)
    H = [(1.566, -.050, .016, .030, .030, 2.0), (1.584, -.038, .040, .062, .054, 2.1), (1.620, -.021, .061, .094, .084, 2.2), (1.664, -.010, .078, .112, .100, 2.3),
         (1.708, -.004, .088, .116, .110, 2.35), (1.752, .002, .089, .107, .112, 2.25), (1.792, .010, .078, .088, .100, 2.1), (1.822, .018, .057, .061, .072, 2.0),
         (1.838, .022, .034, .036, .043, 2.0), (1.844, .024, .006, .007, .008, 2.0)]
    s["head"] = Limb([(hz(z), (0, y, hz(z)), a * HEAD_K, b * HEAD_K, c * HEAD_K, n) for z, y, a, b, c, n in H])
    return s


# ---------------------------------------------------------------- artwork ---
def art_blade(line=.0050, trim=.0021, bolts=0, lit=(), inlay=(), **k):
    """Matte blade plate: honed edge, one engraved border, thin seams that may carry light."""
    base = art_jog(line, trim, bolts, edge=.0006, **k)

    def art(d):
        base(d)
        W, H = d.w / 2, d.t / 2
        for pts in inlay:
            q = d.path([(x * W, y * H) for x, y in pts])
            d.sink(q - .0008, .0006, .0006)
            d.paint("trim", q - .0005, .80, .0004)
        for pts in lit:
            q = d.path([(x * W, y * H) for x, y in pts])
            d.sink(q - .0014, .0012, .0008)
            d.paint("cut", q - .0012, .9)
            d.paint("glow", q - .0006, 1.0, .0005)
        d.scrapes(min(6, int(d.w * d.t * 160)))
        d.aged(.3)
    return art


def turned(d, dist, run, a=.0045):
    """Folded edge with one line of thread."""
    d.sink(np.abs(dist - a - .0016) - .0006, .0005, .0010)
    d.stitch(np.abs(dist - a), run, pitch=.0060, r=.0006)


def sigil(d, cx, cy, s, v=1.0):
    """Umbral mark: eight curved blades turning round an empty centre."""
    x, y = (d.x - cx) / s, (d.y - cy) / s
    r, a = np.hypot(x, y), np.arctan2(y, x)
    k = (a + .55 * r) / (math.pi / 4)
    off = np.abs(k - np.round(k)) * math.pi / 4 * r
    long_ = np.where(np.round(k).astype(int) % 2 == 0, 1.0, .66)
    w = .100 * np.clip((r - .20) / .16, 0, 1) * np.clip((long_ - r) / (long_ - .36), 0, 1)
    d.paint("decal", np.where((r > .20) & (r < long_), off - w, 1) * s, v, .0010)
    d.paint("decal", (np.abs(r - 1.16) - .022) * s, v, .0010)
    d.paint("decal", np.maximum(np.abs(r - 1.26) - .010, .16 - np.abs(np.sin(a * 2))) * s, v, .0010)


def rags(L, seed, hem=.05, slits=12, reach=(.06, .24), moth=5, zone=(.12, .40)):
    """Torn hem: > 0 where cloth is gone. Long uneven tatters, slits that wander up, a few worn holes."""
    def fn(run, h):
        g = np.random.default_rng(seed)
        run, h = np.asarray(run, float), np.asarray(h, float)
        p = g.uniform(0, 6, 5)
        n = lambda f, k: np.abs(np.sin(run * f + p[k]))
        out = hem * (.16 + .42 * n(9.5, 0) ** 1.5 + .26 * n(23, 1) + .12 * n(71, 2) + .05 * n(260, 3)) - h
        for i in range(slits):
            c, d, w = (i + g.uniform(.2, .8)) / slits * L, g.uniform(*reach), g.uniform(.008, .021)
            cx = c + .012 * np.sin(h * 26 + c * 20)
            out = np.maximum(out, np.where(h < d, w * np.clip(1 - h / d, 0, 1) ** .8 - np.abs(run - cx) + .0010 * np.sin(h * 900), -1))
        for _ in range(moth):
            cx, cy, q = g.uniform(.08, .92) * L, g.uniform(*zone), g.uniform(.005, .013)
            b = np.arctan2(h - cy, run - cx)
            out = np.maximum(out, q * (1 + .22 * np.sin(b * 2 + cx * 90) + .10 * np.sin(b * 7)) - np.hypot((run - cx) * 2.0, h - cy))
        return out
    return fn


def art_joint(d):
    """Joint seal: a dark machined band with a few short lit dashes."""
    d.paint("trim", np.abs(np.abs(d.x) - (d.w / 2 - .0014)) - .0006, .9, .0004)
    p = .0300
    q = np.abs(((d.y / p) % 1) - .5) * p
    d.groove(np.maximum(np.abs(q - p / 2), np.abs(d.x) - d.w / 2 + .003), .0009, .0010)
    k = np.floor(d.y / p).astype(int) % 3 != 1
    b = np.maximum(q - .0062, np.abs(d.x) - .0009)
    d.sink(np.where(k, b - .0012, 1), .0010, .0008)
    d.paint("cut", np.where(k, b - .0010, 1), .9)
    d.paint("glow", np.where(k, b, 1), .85, .0006)


# ------------------------------------------------------------------ helmet ---
def helmet(M, S):
    H = S["head"]
    M.density = .6
    grid_tube(M, loft(H, hz(1.570), hz(1.842), 18, 32, -.0075), DARK, HD)
    M.density = 1.5
    Z = hz(1.703)
    UW = 72                                                             # the slit wraps this far round
    line = lambda b: Z + .0125 * abs(2 * b - 1) ** 1.6
    gap = lambda b: .0031 * (1 - abs(2 * b - 1) ** 2.4) + .0003

    def art_slit(d):
        """A hair of light in a dark channel, brightest over the eyes."""
        c = .0100 - d.rim
        far = np.abs(d.x) / (d.w / 2)
        eye = np.exp(-((far - .36) / .20) ** 2)
        g = np.exp(-(c / .0015) ** 2) * (.38 + .62 * eye) + .10 * np.exp(-(c / .0050) ** 2)
        d.m["glow"] = np.clip(g * (1 - .75 * smooth(.62, 1.0, far)), 0, 1).astype(np.float32)
        for x in (.50, .56, .62, .70, .80):
            d.paint("decal", np.abs(far - x) * d.w / 2 - .0005, .9, .0004)
    plate(M, H, (Z - .010, Z + .010), (-UW - 2, UW + 2), -.0052, .0030, "visor", HD, bev=.0010, step=.0120, lip=.002, T0=lambda b: line(b) - .0100, T1=lambda b: line(b) + .0100, art=art_slit)
    M.fine = .82
    crest = lambda a, b: .0042 * max(0.0, 1 - abs(b - .5) / .055) * float(smooth(1.0, .75, a))
    kn = (.445, .5, .555)
    # one unbroken mask: brow and face meet at the slit and share the same keel
    plate(M, H, (Z, hz(1.83)), (-UW, UW), .0008, .0075, JET, HD, bev=.0024, step=.0128, lip=.004, eb=kn, T0=lambda b: line(b) + gap(b), T1=[(0, hz(1.758)), (.22, hz(1.796)), (.5, hz(1.836)), (.78, hz(1.796)), (1, hz(1.758))],
          U0=[(0, -UW), (.35, -UW - 8), (1, -UW + 4)], U1=[(0, UW), (.35, UW + 8), (1, UW - 4)], h=crest, art=art_blade(.0044, .0016, 0))
    plate(M, H, (hz(1.572), Z), (-UW, UW), .0008, .0075, JET, HD, bev=.0024, step=.0128, lip=.004, eb=kn, T0=[(0, hz(1.612)), (.30, hz(1.588)), (.5, hz(1.569)), (.70, hz(1.588)), (1, hz(1.612))], T1=lambda b: line(b) - gap(b),
          U0=[(0, -40), (.45, -62), (1, -UW)], U1=[(0, 40), (.45, 62), (1, UW)], h=crest, art=lambda d: (art_blade(.0044, .0016, 0)(d), d.text("W-04", .235 * d.w, .22 * d.t, .0040, 0)))
    # cheek blades sweep back from the jaw and hold the mask
    plate(M, H, (hz(1.604), hz(1.772)), (58, 124), -.0004, .0085, CHAR, HD, bev=.0026, step=.0135, lip=.005, mirror=True,
          T0=[(0, hz(1.600)), (.35, hz(1.622)), (1, hz(1.690))], T1=[(0, hz(1.640)), (.30, hz(1.728)), (.55, hz(1.772)), (1, hz(1.760))], U0=[(0, 46), (.5, 76), (1, 80)], U1=[(0, 104), (.6, 122), (1, 128)],
          art=art_blade(.0044, .0019, 0, slots=[(-.10, -.28, .013, .020, 4, 24)], lit=[[(.10, .40), (.42, .52)]]))
    plate(M, H, (hz(1.655), hz(1.735)), (84, 116), .0085, .0050, STEEL, HD, bev=.0018, step=.0120, lip=.003, mirror=True, T0=[(0, hz(1.690)), (1, hz(1.655))], T1=[(0, hz(1.708)), (1, hz(1.742))], art=art_blade(.0032, .0016, 0))
    M.density = M.fine = 1.0


# ------------------------------------------------------------------- torso ---
def torso_armour(M, S):
    T = S["torso"]
    M.density = 1.15
    # stacked chevrons down the belly
    for k in range(3):
        z, w = 1.226 - .043 * k, 25 - 1.5 * k
        plate(M, T, (z - .03, z + .03), (-w, w), .0030 - .0004 * k, .0062, (DARK, CHAR, DARK)[k], AB if k == 0 else LO, bev=.0022, step=.0185, lip=.007, eb=(.5,),
              T0=[(0, z + .006), (.5, z - .034), (1, z + .006)], T1=[(0, z + .030), (.5, z + .010), (1, z + .030)], h=ridge(.0045), art=art_blade(.0046, .0021))
    # rib blades sweep up and back
    for k in range(3):
        z = 1.292 - .037 * k
        plate(M, T, (z - .03, z + .05), (18 + k, 92 - 7 * k), .0040 - .0008 * k, .0060, (CHAR, DARK, CHAR)[k], AB, bev=.0022, step=.0200, lip=.008, mirror=True,
              T0=[(0, z - .028), (.42, z - .012), (1, z + .056)], T1=[(0, z + .004), (.35, z + .022), (1, z + .062)], h=lambda a, b: .0030 * math.sin(math.pi * a), art=art_blade(.0044, .0021))
    # breast: a broad steel blade under a smaller hooked one
    plate(M, T, (1.300, 1.435), (8, 98), .0045, .0075, DARK, CH, bev=.0028, step=.0190, lip=.010, mirror=True, T0=[(0, 1.330), (.16, 1.298), (.46, 1.332), (.56, 1.318), (1, 1.412)], T1=[(0, 1.420), (.5, 1.432), (1, 1.446)],
          U0=[(0, 11), (1, 8)], U1=[(0, 78), (.45, 88), (1, 70)], h=lambda a, b: .004 * math.sin(math.pi * min(1, a * 1.2)) * bump(b, .40, .36),
          art=art_blade(.0064, .0026, .0022, cuts=[[(-.42, -1), (-.42, -.20), (-.20, .10), (-.20, 1)]], inlay=[[(-.80, -.10), (-.58, -.10), (-.58, -.52)]]))
    plate(M, T, (1.388, 1.498), (10, 76), .0110, .0078, CHAR, CH, bev=.0030, step=.0168, lip=.010, mirror=True, sided=True, T0=[(0, 1.402), (.13, 1.370), (.34, 1.392), (.42, 1.416), (.70, 1.398), (1, 1.452)],
          T1=[(0, 1.466), (.15, 1.490), (.6, 1.500), (1, 1.486)], U0=[(0, 10), (1, 14)], U1=[(0, 54), (.4, 60), (1, 46)], h=lambda a, b: .004 * bump(b, .30, .22) + .010 * float(smooth(.55, 1, b)),
          art=lambda d: (art_blade(.0064, .0027, .0022, cuts=[[(-.16 * d.side, -.62), (-.16 * d.side, .1), (.12 * d.side, .42), (.12 * d.side, 1)]], lit=[[(.44 * d.side, -.36), (.72 * d.side, -.02)]])(d),
                         d.text("STRIDER", .12 * d.w, .12 * d.t, .0038) if d.side > 0 else None))
    # sternum: a narrow spearhead with a lit fuller
    w = [(0, .8), (.34, 6), (.66, 9.5), (.80, 14), (1, 9)]
    plate(M, T, (1.186, 1.462), (-14, 14), .0125, .0085, JET, CH, bev=.0028, step=.0170, lip=.008, eb=(.5,), U0=flipu(w), U1=w, h=ridge(.0055), art=art_blade(.0052, .0024, 0, glow=[(0, .50, .0024, .034)]))
    # back: folded wings either side of a bladed spine
    plate(M, T, (1.175, 1.395), (102, 164), .0010, .0065, DARK, AB, bev=.0026, step=.0240, lip=.010, mirror=True, U0=[(0, 152), (.35, 128), (.7, 106), (1, 102)], U1=[(0, 162), (1, 160)], art=art_blade(.0060, .0026, 0, slots=[(.10, .40, .034, .020, 4, 0)]))
    plate(M, T, (1.270, 1.462), (106, 164), .0070, .0072, CHAR, CH, bev=.0028, step=.0225, lip=.010, mirror=True, U0=[(0, 152), (.30, 132), (.42, 118), (1, 106)], U1=[(0, 163), (1, 163)], art=art_blade(.0064, .0027, .0022, cuts=[[(-1, .20), (-.2, .20), (.1, -.10), (.1, -1)]]))
    for k in range(7):
        z = 1.445 - .046 * k
        q = 13 - .8 * k
        plate(M, T, (z - .05, z), (180 - q, 180 + q), .0110 - .0009 * k, .0070, STEEL if k % 2 else DARK, CH if k < 3 else AB if k < 5 else LO, bev=.0022, step=.0200, lip=.006, eb=(.5,),
              T0=[(0, z - .030), (.5, z - .062), (1, z - .030)], T1=[(0, z), (.5, z - .010), (1, z)], h=ridge(.0075), art=art_blade(.0040, .0021))
    M.density = 1.0
    # harness: one long strap over the right shoulder, with four phase cells
    tus = [(1.505, -42), (1.43, -26), (1.34, 2), (1.25, 34), (1.165, 66), (1.130, 100), (1.18, 146), (1.29, 186), (1.40, 220), (1.485, 246)]
    off = [(0, .0215), (.16, .0235), (.30, .0265), (.42, .0170), (.55, .0125), (.8, .0190), (1, .0190)]
    hold = lambda f: {CH: 1} if f < .28 or f > .82 else {AB: 1} if f < .40 or f > .66 else {LO: 1}
    surf_strap(M, T, tus, off, .025, .0036, "leather", CH, n=64, weights=hold)
    of = curve(off)
    for i in range(4):
        f = .235 + .046 * i
        t, u = hermite([j / 9 for j in range(10)], [vec(*q) for q in tus], f)
        o, x, y, n = on(T, t, u, of(f) + .0070)
        ax = unit(x * .62 + y * .78)
        lathe(M, [(.0062, -.021), (.0074, -.019), (.0074, .010), (.0062, .012), (.0062, .0155), (.0074, .0165), (.0074, .020), (.0040, .0225)], o, ax, STEEL, CH if i < 1 else AB, 12)
        lathe(M, [(.0068, .0118), (.0068, .0158)], o, ax, "light", CH if i < 1 else AB, 12, wear=False, caps=(False, False))
        strap(M, [o - n * .005 - x * .010, o + n * .0072, o - n * .005 + x * .010], [unit(n - x), n, unit(n + x)], .010, .0018, "leather", CH if i < 1 else AB, 9)
    buckle(M, on(T, 1.147, 80, .0165, roll=48), .032, .028, LO)


def pauldrons(M, S):
    """Four overlapping feathers a side, honed to points that trail backwards."""
    c = SH + vec(.002, -.002, .002)
    P, A = Ball(c, (.092, .094, .088), n=2.05), S["arm"]
    keel = lambda hgt, flare: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1.14) / .62) + flare * max(0.0, 1 - a / .55) ** 1.6)
    UB = "DEF-upper_arm.L"
    kw = dict(mirror=True, back=True, lip=.009, step=.0165)
    # the lowest one lies along the arm, the other two wrap the shoulder
    tip, top = [(0, .098), (.18, .112), (.5, .150), (.82, .112), (1, .098)], .058
    w = [(0, 34), (.45, 54), (1, 58)]
    plate(M, A, (top, .150), (34, 146), .0095, .0062, STEEL, UB, bev=.0024, T0=tip, T1=top, U0=[(a, 90 - x) for a, x in w], U1=[(a, 90 + x) for a, x in w], h=lambda a, b: .007 * max(0.0, 1 - abs(2 * b - 1) / .7), art=art_blade(.0050, .0024), **kw)
    w = [(0, 20), (.26, 46), (1, 55)]
    plate(M, P, (-12, 50), (-56, 56), .0085, .0066, DARK, UB, bev=.0026, T0=[(0, 10), (.26, 2), (.57, -13), (.80, 3), (1, 14)], U0=flipu(w), U1=w, h=keel(.009, .013), art=art_blade(.0056, .0026, 0, inlay=[[(-.60, .30), (.10, -.55), (.62, .34)]]), **kw)
    w = [(0, 18), (.24, 50), (.62, 56), (1, 24)]
    plate(M, P, (22, 116), (-60, 60), .0120, .0078, CHAR, UB, bev=.0030, T0=[(0, 40), (.26, 29), (.57, 4), (.80, 30), (1, 45)], U0=flipu(w), U1=w, sided=True, h=keel(.0125, .017),
          art=lambda d: (art_blade(.0070, .0028, .0024, cuts=[[(-1, -.02), (-.50, -.02), (-.30, -.26), (-.30, -.60)], [(1, .06), (.55, .06), (.40, -.10), (.40, -.42)]])(d),
                         emblem(d, 0, .10 * d.t, .0150) if d.side < 0 else d.text("04", 0, .10 * d.t, .020)), **kw)
    # light leaks out from under the feathers
    tube(M, [P.P(12 + 10 * abs(k) / 5, 44 * k / 5) + P.N(12, 44 * k / 5) * .0050 for k in range(-5, 6)], .0017, "light", UB, 5, 15, mirror=True)
    f = curve(tip)
    tube(M, [A.P(f(.10 + .08 * k) + .0012, 90 + 31 * (k - 5) / 5) + A.N(f(.10 + .08 * k), 90 + 31 * (k - 5) / 5) * .0100 for k in range(11)], .0016, "light", UB, 5, 24, mirror=True)


# -------------------------------------------------------------------- arms ---
def art_wrap(d, deep=1.0):
    """Bandage: pulled creases along its length, open weave, fluffed edges."""
    for k in range(5):
        y0 = (-.40 + .19 * k) * d.t
        y = d.y - y0 - .0026 * np.sin(d.x * (26 + 9 * k) + k * 2.1 + d.rng.uniform(0, 6)) - .0010 * np.sin(d.x * 90 + k)
        s = np.clip(.45 + .75 * np.sin(d.x * (17 + 6 * k) + 1.9 * k + d.rng.uniform(0, 6)), 0, 1)
        d.h += (s * (.0017 * np.exp(-np.maximum(y, 0) / .0026) * (y > 0) - .0010 * np.exp(-(y / .0010) ** 2))).astype(np.float32)
    for _ in range(int(d.w / .034)):                                    # short pulls across the weave
        x, y, a, h = d.rng.uniform(-d.w / 2, d.w / 2), d.rng.uniform(-.3, .3) * d.t, d.rng.uniform(.5, 1.1) * d.rng.choice([-1, 1]), d.rng.uniform(.006, .014)
        u, v = (d.x - x) * math.cos(a) + (d.y - y) * math.sin(a), (d.y - y) * math.cos(a) - (d.x - x) * math.sin(a)
        d.h -= (.0011 * np.exp(-(v / .0011) ** 2) * np.exp(-(u / h) ** 4)).astype(np.float32)
    d.h *= deep
    e = d.t / 2 - np.abs(d.y) + .0008 * np.sin(d.x * 410) + .0005 * np.sin(d.x * 973)
    d.m["cut"] = np.clip(np.exp(-np.maximum(e, 0) / .0014) * .9, 0, 1).astype(np.float32)


def band_wrap(Ms, s, t0, t1, turns, width, bone, lift=.0034, seg=18, u0=262.0, lean=.004, mirror=True, mat="sash", deep=1.0):
    """One long strip wound round a limb, each turn lying over the last."""
    n = int(turns * seg) + 1
    ring = [s.P((t0 + t1) / 2, 360 * i / 24) for i in range(25)]
    C = sum(np.linalg.norm(ring[i + 1] - ring[i]) for i in range(24))
    cans = [CANVASES.flat(C, width, lambda d: art_wrap(d, deep)) for _ in range(3)] if CANVASES.on else None
    prof = [(-.50, .25), (-.47, 1.0), (-.05, .88), (.50, .16)]
    for M in Ms:
        V, F, uv, px, turn = [], [], [], [], []
        for i in range(n):
            a = u0 + 360 * i / seg
            t = t0 + width / 2 + (t1 - t0 - width) * i / (n - 1) + lean * math.cos(rad(a + 40)) + .0010 * math.sin(i * 1.7)
            for w, h in prof:
                V.append(s.P(t + w * width, a) + s.N(t + w * width, a) * (lift * h + .0006 * math.sin(i * 2.3) * (h > .5)))
        m = len(prof)
        for i in range(n - 1):
            k, x = i // seg, i % seg
            for j in range(m - 1):
                F.append([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1])
                c = [(x, j), (x + 1, j), (x + 1, j + 1), (x, j + 1)]
                uv.append([(C * (k * seg + p) / seg, prof[q][0] * width) for p, q in c])
                px.append([CANVASES.pixel(C * p / seg, (prof[q][0] + .5) * width, C, width) for p, q in c])
                turn.append(k % 3)
        q = [V[k] for k in F[m]]
        if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), s.N(t0 + width / 2, u0 + 360 * 1.5 / seg)) < 0:
            F, uv, px = [f[::-1] for f in F], [f[::-1] for f in uv], [f[::-1] for f in px]
        b = len(M.d)
        M.add(V, F, uv, mat, bone, None, mirror, ((cans[0], cans[0]), px) if cans else None)
        if cans:
            for r in range(b, len(M.d)):
                M.d[r] = (cans[turn[(r - b) % len(F)]], M.d[r][1])


def arms(M, S, Cl):
    A, W = S["arm"], S["wrap"]
    UB, FB = "DEF-upper_arm.L", "DEF-forearm.L"
    # upper arm: one long feather and its strap
    w = [(0, 4), (.30, 34), (.75, 44), (1, 40)]
    plate(M, A, (.112, .240), (44, 136), .0035, .0068, CHAR, UB, bev=.0026, step=.0195, lip=.008, mirror=True, U0=[(a, 88 - x) for a, x in w][::1], U1=[(a, 92 + x) for a, x in w],
          T0=.240, T1=.112, h=ridge(.004), art=art_blade(.0056, .0025, .0020, slots=[(0, -.10, .018, .020, 4, 0)]))
    surf_strap(M, A, [(.182, 24 * i) for i in range(16)], .0025, .0145, .0030, "leather", UB, n=18, mirror=True)
    buckle(M, on(A, .182, 318, .0056, up=-HAND), .021, .022, UB, True)
    # elbow: light ring, pointed cop, narrow over-blade
    for t in (L_UP - .030, L_UP + .024):
        surf_strap(M, A, [(t, 24 * i) for i in range(16)], .0006, .0120, .0034, DARK, UB if t < L_UP else FB, n=18, mirror=True, art=art_joint)
    e = vec(*arm_c(L_UP)) + vec(0, .003, 0)
    ax = unit(WR - SH)
    out = unit(vec(A45 * .75, .62, A45 * .75))
    E = Ball(e, (.060, .056, .055), out=tuple(out), up=tuple(-ax), side=tuple(np.cross(out, -ax)))
    w = [(0, 2), (.30, 44), (.50, 58), (.70, 46), (1, 2)]
    plate(M, E, (-66, 74), (-60, 60), -.0025, .0072, DARK, FB, bev=.0026, step=.0165, lip=.007, mirror=True, back=True, U0=flipu(w), U1=w, h=lambda a, b: .008 * max(0, 1 - abs(2 * b - 1) / .4) * math.sin(math.pi * a), art=art_blade(.0052, .0025))
    w = [(0, 1), (.40, 22), (.62, 24), (1, 1)]
    plate(M, E, (-46, 60), (-24, 24), .0098, .0052, CHAR, FB, bev=.0020, step=.0135, lip=.004, mirror=True, eb=(.5,), U0=flipu(w), U1=w, h=lambda a, b: .007 * (1 - abs(2 * b - 1)), art=art_blade(.0038, .0020))
    # bound forearm, then a long guard strapped over the cloth
    F0, F1 = L_UP + .036, L_ARM - .002
    band_wrap(Cl, W, F0, F1, 8.2, .0345, FB)
    w = [(0, 1), (.20, 27), (.52, 30), (.80, 22), (1, 2)]
    G0, G1 = L_UP + .030, L_ARM - .010
    plate(M, W, (G0, G1), (60, 120), .0062, .0078, CHAR, FB, bev=.0028, step=.0165, lip=.006, mirror=True, eb=(.5,), U0=[(a, 90 - x) for a, x in w], U1=[(a, 90 + x) for a, x in w], h=lambda a, b: .0055 * (1 - abs(2 * b - 1)),
          art=art_blade(.0056, .0026, .0020, cuts=[[(-1, .28), (-.50, .28), (-.30, .10)], [(1, .28), (.50, .28), (.30, .10)]]))
    w = [(0, .6), (.35, 8), (.70, 9), (1, .8)]
    plate(M, W, (G0 + .030, G1 - .030), (80, 100), .0178, .0048, JET, FB, bev=.0018, step=.0150, lip=.003, mirror=True, eb=(.5,), U0=[(a, 90 - x) for a, x in w], U1=[(a, 90 + x) for a, x in w], h=lambda a, b: .003 * (1 - abs(2 * b - 1)),
          art=art_blade(0, .0018, 0, glow=[(0, .05, .0022, .030)]))
    for t in (L_UP + .080, L_ARM - .060):
        surf_strap(M, W, [(t, 112 + 13.6 * i) for i in range(17)], .0048, .0125, .0028, "leather", FB, n=17, mirror=True)
        buckle(M, on(W, t, 262, .0074, up=-HAND), .019, .019, FB, True)


def hands_(M, mats, Cl):
    """Thin gloves with bound palms; small blades on the first two joints, bare fingertips."""
    q = HK
    M.density = 1.45
    palm = gloves(M, mats, .0050)
    HB = "DEF-hand.L"
    band_wrap(Cl, palm, .012 * q, .078 * q, 3.2, .0300, HB, lift=.0026, seg=18, lean=.006)
    w = [(0, 2), (.35, 30), (.80, 40), (1, 26)]
    plate(M, palm, (.006 * q, .084 * q), (50, 130), .0040, .0050, CHAR, HB, bev=.0019, step=.0130, lip=.005, mirror=True, eb=(.5,), U0=[(a, 90 - x) for a, x in w], U1=[(a, 90 + x) for a, x in w], h=lambda a, b: .003 * (1 - abs(2 * b - 1)),
          art=art_blade(.0040, .0019, 0, lit=[[(0, -.35), (0, .30)]]))
    for nm, J in fingers():
        th = nm == "thumb"
        r = q * (.0124 if th else (.0095 if nm == "f_pinky" else .0107))
        if not th:
            kn = Ball(J[0] - PALM_N * .001, (.0142 * q, .0130 * q, .0122 * q), out=tuple(-PALM_N), up=tuple(-HAND), side=tuple(-Y_))
            plate(M, kn, (-50, 44), (-52, 52), .0006, .0032, STEEL, "DEF-%s.01.L" % nm, bev=.0014, step=.0095, lip=.002, mirror=True, U0=[(0, -4), (.5, -52), (1, -30)], U1=[(0, 4), (.5, 52), (1, 30)], h=ridge(.0022), art=art_jog(0, .0014, 0))
        for k in range(2):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            want = -PALM_N if not th else vec(.35, -.55, .5)
            up = unit(want - d * np.dot(want, d))
            f0, f1 = (.34, .96) if k == 0 and not th else (.10, .98)
            fl = Limb([(f, tuple(a + (b - a) * (f0 + (f1 - f0) * f)), r * s_, r * s_, r * s_, 2.1) for f, s_ in ((0, 1.0), (.6, .97), (1, .94))], front=tuple(up))
            plate(M, fl, (0, 1), (-60, 60), .0006, .0030, DARK if k else CHAR, "DEF-%s.0%d.L" % (nm, k + 1), bev=.0014, step=.0110, lip=.002, mirror=True, U0=[(0, -40), (.30, -62), (1, -10)], U1=[(0, 40), (.30, 62), (1, 10)],
                  h=ridge(.0016, .8), art=art_jog(0, .0014, 0))
    M.density = 1.0


# -------------------------------------------------------------------- belt ---
def around(T, z, off, n):
    a = [360 * i / (n - 1) for i in range(n)]
    return [T.P(z(u), u) + T.N(z(u), u) * off for u in a], [unit(T.N(z(u), u) * vec(1, 1, 0)) for u in a]


def belt_kit(M, S, Cl):
    T = S["torso"]
    P, N = around(T, lambda u: 1.050, .0120, 41)
    strap(M, P, N, .038, .0050, "leather", PE, 41)
    P, N = around(T, lambda u: 1.022 + .016 * math.cos(rad(u - 105)), .0175, 41)
    strap(M, P, N, .020, .0036, "leather", PE, 41)
    band_wrap(Cl, T, 1.062, 1.160, 3.6, .0440, LO, lift=.0092, seg=36, u0=180, lean=.017, mirror=False, mat="cloth", deep=1.15)
    # stitched strap that clamps the front cloth, with a rivet at each end
    a = [-15 + 52 * i / 12 for i in range(13)]
    strap(M, [T.P(1.033, u) + T.N(1.033, u) * .0245 for u in a], [unit(T.N(1.033, u) * vec(1, 1, 0)) for u in a], .015, .0034, "leather", PE, 17)
    for u in (-12.5, 34.5):
        o, x, y, n = on(T, 1.033, u, .0275)
        lathe(M, [(.0042, 0), (.0040, .0014), (.0024, .0024), (.0004, .0027)], o, n, STEEL, PE, 12)
    # arrowhead buckle
    o, x, y, n = on(T, 1.046, 0, .0160)
    w = [(0, -.002), (.30, -.026), (.62, -.034), (1, -.020)]
    plate(M, Flat((o, x, y, n), 1.2), (-.036, .024), (-.034, .034), 0, .0075, STEEL, PE, bev=.0024, step=.016, lip=.004, eb=(.5,), U0=w, U1=flipu(w), h=ridge(.003), art=art_blade(.0046, .0022))
    w = [(0, -.001), (.35, -.012), (.70, -.015), (1, -.009)]
    plate(M, Flat((o + n * .0090, x, y, n), 1.2), (-.023, .015), (-.015, .015), 0, .0035, JET, PE, bev=.0014, step=.014, lip=.002, eb=(.5,), U0=w, U1=flipu(w), h=ridge(.0015), art=art_blade(0, .0014, 0, glow=[(0, .1, .0018, .012)]))
    for u, w, h_, d, kd, z in ((-46, .044, .060, .024, "soft", 1.026), (-70, .050, .074, .028, "soft", 1.022), (62, .046, .064, .026, "soft", 1.026), (124, .052, .070, .028, "soft", 1.020), (-124, .046, .062, .024, "hard", 1.024), (152, .040, .054, .022, "hard", 1.026)):
        pouch(M, on(T, z, u, .0175 + d / 2), w, h_, d, PE, kd)
    for u in (30, -30, 88, -92, 178):
        plate(M, Flat(on(T, 1.050, u, .0170)), (-.022, .022), (-.0045, .0045), 0, .0034, STEEL, PE, bev=.0012, step=.04, lip=.002)
    # three picks in loops at the right hip
    for k, u in enumerate((-27, -23.5, -20)):
        o, x, y, n = on(T, 1.030, u, .0230)
        tube(M, [o + y * .012, o - y * .020, o - y * (.052 + .006 * k)], .0019, STEEL, PE, 6, 6)
        lathe(M, [(.0026, 0), (.0034, .003), (.0034, .010), (.0020, .013)], o + y * .010, y, (DARK, "brass", DARK)[k], PE, 8)


def knife(M, fr, bone, L=.160):
    """Fighting knife, sheathed: leather back, steel throat and chape, bound grip."""
    o, x, y, n = fr
    at = lambda u, v, w: o + x * u + y * v + n * w
    F = lambda w: Flat((at(0, 0, w), x, y, n))
    s = [(0, -.012), (.14, -.026), (1, -.028)]
    plate(M, F(0), (-L * .84, .050), (-.028, .028), 0, .0048, "leather", bone, bev=.0016, step=.022, lip=.003, mirror=True, U0=s, U1=flipu(s), art=art_leather)
    s = [(0, -.0012), (.12, -.0110), (.88, -.0180), (1, -.0180)]
    plate(M, F(.0045), (-L * .88, .036), (-.018, .018), 0, .0120, DARK, bone, bev=.0024, step=.0175, lip=.003, mirror=True, eb=(.5,), U0=s, U1=flipu(s), h=lambda a, b: .0022 * (1 - abs(2 * b - 1)), art=art_blade(.0042, .0020, 0, inlay=[[(0, -.55), (0, .55)]]))
    s = [(0, -.0010), (.30, -.0130), (.86, -.0168), (1, -.0120)]
    plate(M, F(.0042), (-L * .92, -L * .50), (-.017, .017), 0, .0142, STEEL, bone, bev=.0020, step=.0150, lip=.003, mirror=True, eb=(.5,), U0=s, U1=flipu(s), T1=[(0, -L * .54), (.5, -L * .46), (1, -L * .54)], h=lambda a, b: .0026 * (1 - abs(2 * b - 1)), art=art_blade(.0034, .0018))
    plate(M, F(.0042), (.016, .038), (-.0205, .0205), 0, .0145, STEEL, bone, bev=.0020, step=.0150, lip=.003, mirror=True, T0=[(0, .020), (.5, .012), (1, .020)], art=art_blade(.0034, .0018, 0))
    box(M, (at(0, .0430, .0115), x, y, n), (.060, .0085, .0170), STEEL, bone, .0022, 2, taper=(.86, .80), mirror=True)
    P = [at(0, .046, .0115), at(0, .070, .0112), at(0, .098, .0110), at(0, .126, .0114)]
    tube(M, P, lambda f: .0088 + .0018 * math.sin(math.pi * f) ** 2 + .0012 * f, "leather", bone, 10, 34, ribs=12, rib_depth=.13, mirror=True)
    lathe(M, [(.0090, -.002), (.0122, .001), (.0122, .008), (.0090, .013), (.0030, .0165)], P[-1], y, STEEL, bone, 12, True)
    lathe(M, [(.0100, .0022), (.0126, .0026), (.0126, .0044), (.0100, .0048)], P[-1], y, "light", bone, 12, True, wear=False, caps=(False, False))
    strap(M, [at(-.024, .028, .004), at(-.017, .054, .0120), at(0, .062, .0232), at(.017, .054, .0120), at(.024, .028, .004)], [unit(-x + n * .4), unit(-x * .8 + n), n, unit(x * .8 + n), unit(x + n * .4)], .0115, .0024, "leather", bone, 13, True)
    lathe(M, [(.0044, .0010), (.0044, .0030), (.0030, .0042)], at(0, .062, .0238), n, "brass", bone, 8, True, wear=False)


# -------------------------------------------------------------------- legs ---
def legs(M, S):
    L, G, Hp = S["leg"], S["greave"], S["hip"]
    TH, SHN = "DEF-thigh.L", "DEF-shin.L"
    # hip blades hang from the belt line
    plate(M, Hp, (.800, 1.000), (2, 72), -.0010, .0062, DARK, TH, bev=.0024, step=.0215, lip=.008, mirror=True, T0=[(0, .905), (.40, .792), (.62, .856), (1, .930)], T1=[(0, 1.000), (1, 1.006)], U0=[(0, 14), (1, 5)], U1=[(0, 52), (1, 74)], art=art_blade(.0052, .0024))
    plate(M, Hp, (.850, 1.005), (10, 64), .0055, .0066, CHAR, TH, bev=.0026, step=.0195, lip=.008, mirror=True, T0=[(0, .944), (.42, .844), (.60, .896), (1, .962)], T1=[(0, 1.004), (1, 1.010)], U0=[(0, 20), (1, 11)], U1=[(0, 48), (1, 66)],
          h=lambda a, b: .003 * bump(b, .42, .2), art=art_blade(.0054, .0025, .0020, lit=[[(-.05, -.05), (-.05, -.46)]]))
    # thigh: a long leaf in front, a dark one behind it
    plate(M, L, (.632, .800), (-46, 50), .0010, .0066, DARK, TH, bev=.0026, step=.0230, lip=.008, mirror=True, T0=[(0, .700), (.48, .618), (1, .696)], T1=[(0, .760), (.5, .800), (1, .765)], art=art_blade(.0058, .0026))
    plate(M, L, (.660, .840), (-38, 54), .0055, .0076, CHAR, TH, bev=.0030, step=.0205, lip=.010, mirror=True, sided=True, eb=(.5,), T0=[(0, .742), (.30, .690), (.50, .644), (.74, .704), (1, .752)], T1=[(0, .788), (.3, .846), (.62, .852), (1, .800)],
          h=lambda a, b: .006 * max(0.0, 1 - abs(2 * b - 1) / .6), art=lambda d: (art_blade(.0066, .0028, .0022, cuts=[[(-1, .16), (-.52, .16), (-.30, -.08), (-.30, -.70)], [(1, .16), (.55, .16), (.34, -.08), (.34, -.62)]])(d), d.text("EC-04", .16 * d.w, .25 * d.t, .0062) if d.side < 0 else None))
    # sheath rig: two thigh straps, a hanger from the belt, one knife a side
    for z in (.708, .800):
        surf_strap(M, L, [(z, 60 + 16.4 * i) for i in range(17)], .0030, .0190, .0034, "leather", TH, n=16, mirror=True)
        buckle(M, on(L, z, 158, .006), .022, .027, TH, True)
    fr = on(L, .768, 96, .0075, roll=-7)
    knife(M, fr, TH)
    a, b = on(S["torso"], 1.034, 92, .0190), fr
    strap(M, [a[0], (a[0] + b[0] + b[2] * .040) / 2 + b[3] * .006, b[0] + b[2] * .030 + b[3] * .0030], [a[3], b[3], b[3]], .022, .0034, "leather", PE, 10, True, weights=lambda f: {PE: 1 - f, TH: f})
    # knee: pointed cop, glowing seam above and below
    K = Ball(vec(.115, .003, .505), (.066, .072, .058), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.05)
    for t, b in ((.548, TH), (.468, SHN)):
        surf_strap(M, L, [(t, 24 * i) for i in range(16)], .0006, .0130, .0036, DARK, b, n=18, mirror=True, art=art_joint)
    w = [(0, 2), (.28, 44), (.50, 58), (.72, 44), (1, 2)]
    plate(M, K, (-70, 74), (-58, 58), .0005, .0078, DARK, SHN, bev=.0028, step=.0185, lip=.008, mirror=True, back=True, U0=flipu(w), U1=w, h=lambda a, b: .009 * max(0.0, 1 - abs(2 * b - 1) / .45) * math.sin(math.pi * a), art=art_blade(.0060, .0027))
    w = [(0, 1), (.38, 27), (.60, 28), (1, 1)]
    plate(M, K, (-46, 62), (-28, 28), .0130, .0060, CHAR, SHN, bev=.0022, step=.0150, lip=.005, mirror=True, eb=(.5,), U0=flipu(w), U1=w, h=lambda a, b: .009 * (1 - abs(2 * b - 1)), art=art_blade(.0044, .0021))
    # greave: keeled blade, side fins, calf shell
    w = [(0, 8), (.22, 50), (.60, 62), (.86, 50), (1, 4)]
    plate(M, G, (.160, .470), (-62, 62), .0010, .0080, CHAR, SHN, bev=.0030, step=.0235, lip=.010, mirror=True, eb=(.5,), U0=flipu(w), U1=w, h=lambda a, b: .011 * (1 - abs(2 * b - 1)) ** 1.2,
          art=art_blade(.0070, .0029, .0024, cuts=[[(-1, .30), (-.55, .30), (-.34, .06), (-.34, -.62)], [(1, .30), (.55, .30), (.34, .06), (.34, -.62)]], glow=[(0, .58, .0022, .020)]))
    plate(M, G, (.250, .455), (52, 104), .0070, .0062, STEEL, SHN, bev=.0024, step=.0205, lip=.006, mirror=True, T0=[(0, .330), (.45, .236), (1, .300)], T1=[(0, .372), (.6, .412), (1, .468)], art=art_blade(.0050, .0024, 0, slots=[(.05, -.05, .020, .024, 4, 28)]))
    plate(M, G, (.210, .430), (98, 262), -.0010, .0070, DARK, SHN, bev=.0026, step=.0270, lip=.010, mirror=True, T1=[(0, .390), (.5, .444), (1, .390)], T0=[(0, .250), (.5, .196), (1, .250)], art=art_blade(.0066, .0027, 0, cuts=[[(0, -1), (0, 1)]]))
    surf_strap(M, G, [(.300, 60 + 15 * i) for i in range(17)], .0075, .0150, .0030, "leather", SHN, n=15, mirror=True)


def boots(M, S, mats, Cl):
    Ft, A = S["foot"], S["ank"]
    SHN, FT, TO = "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
    boot_shell(M, S, mats, voxel=.0090)
    band_wrap(Cl, A, .112, .212, 4.2, .0310, SHN, seg=18, u0=180, lean=.005)
    w = [(0, 3), (.45, 40), (1, 46)]
    plate(M, A, (.098, .205), (-46, 46), .0050, .0066, STEEL, SHN, bev=.0024, step=.0175, lip=.006, mirror=True, eb=(.5,), U0=flipu(w), U1=w, T1=[(0, .190), (.5, .214), (1, .190)], h=ridge(.006, 1), art=art_blade(.0050, .0024))
    # toe split like a hoof, slim instep blades, spurred heel
    plate(M, Ft, (.106, .196), (-94, 94), .0000, .0066, CHAR, TO, bev=.0025, step=.0165, lip=.007, mirror=True, eb=(.5,), T0=[(0, .100), (.5, .142), (1, .100)], T1=.190, art=art_blade(.0054, .0025, 0, cuts=[[(0, -1), (0, 1)]]))
    for k in range(3):
        a, w = .000 + k * .036, 54 + 6 * k
        plate(M, Ft, (a, a + .046), (-w, w), .0048 - .0011 * k, .0058, (DARK, STEEL, DARK)[k], FT, bev=.0020, step=.0190, lip=.006, mirror=True, eb=(.5,), T0=[(0, a - .012), (.5, a + .010), (1, a - .012)], T1=[(0, a + .026), (.5, a + .058), (1, a + .026)], h=ridge(.0050, 1), art=art_blade(.0044, .0021))
    plate(M, Ft, (-.086, -.020), (-112, 112), .0010, .0072, DARK, FT, bev=.0026, step=.0190, lip=.006, mirror=True, T0=-.080, T1=[(0, .006), (.5, -.030), (1, .006)], art=art_blade(.0052, .0025))
    for u in (90, 270):
        p, x, y, n = on(A, .096, u, .0035)
        lathe(M, [(.0155, 0), (.0155, .004), (.0125, .0068), (.0080, .0068), (.0062, .0092), (.002, .0096)], p, n, STEEL, FT, 16, True)
        lathe(M, [(.0104, .0060), (.0104, .0076), (.0088, .0076)], p, n, "light", FT, 16, True, wear=False, caps=(False, False))
    sole(M, FT, TO, kx=.89, tread=.0265)


# ------------------------------------------------------------------- cloth ---
def cloak(parts, S, mats, Ms):
    """Long torn cloak from shoulder to calf, cut on the round and lined in wine silk."""
    proxy = cloth_proxy(parts, .016, .005, .004)
    nu, nv = 89, 113
    length = soft((0, 1.06), (.12, 1.16), (.32, 1.28), (.55, 1.34), (.76, 1.26), (.90, 1.14), (1, 1.02))
    Q = pattern(nv, nu, .52, .98, length)
    line = path_points([vec(.140, .062, 1.522), vec(.110, .086, 1.532), vec(.055, .101, 1.534), vec(0, .106, 1.534), vec(-.055, .101, 1.534), vec(-.110, .086, 1.532), vec(-.140, .062, 1.522)], nu)
    G = np.zeros((nv, nu, 3))
    for i in range(nu):
        e = i / (nu - 1)
        s = 1 - 2 * e
        o = unit(vec(.62 * s, 1, 0))
        for j in range(nv):
            d = length(e) * j / (nv - 1)
            wave = (.030 * math.sin(e * 40) + .013 * math.sin(e * 77 + 1.3) + .016 * math.sin(e * 21 + 4)) * min(1, d / .34)
            G[j, i] = line[i] + o * (.012 + .052 * float(smooth(0, .09, d)) + .200 * d + wave) + vec(s * .40 * d * (1 + .28 * d), 0, -.925 * d)
    pins = np.zeros((nv, nu))
    pins[:] = .050                                                      # a hint of the cutter's shape keeps it full
    pins[0], pins[1:3] = 1, .55
    P = hang_cloth(G, 46, 1.1, .5, pins, .012, .004)
    P = ease_cloth(P, proxy, .25, 4, .006, keep=2)
    discard(proxy)
    L = float(np.sum(np.linalg.norm(np.diff(Q[-1], axis=0), axis=1)))
    torn = rags(L, 5, .085, 15, (.07, .34), 8, (.14, .55))
    spine = Q[int(.32 * nv), nu // 2] - (Q.reshape(-1, 2).min(0) + Q.reshape(-1, 2).max(0)) / 2

    def art(d):
        for k in ("first", "last"):
            dist, run = d.edge[k]
            turned(d, dist, run)
            for c in (.013, .0175):
                q = np.abs(dist - c) - .0008
                d.raise_(q, .0006, .0010)
                d.paint("accent", q, .85, .0007)
        for f in (-.30, 0, .30):                                        # long panel seams
            q = np.abs(d.x - f * (.52 + .98 * np.clip(d.y.max() - d.y, 0, 2)))
            d.groove(q, .0008, .0010, .5)
            d.stitch(np.abs(q - .0042), d.y, pitch=.0062, r=.0006, pucker=.0012)
        sigil(d, spine[0], spine[1], .135, .95)
        emblem(d, spine[0], spine[1] - .205, .034)
        g = np.random.default_rng(8)
        for _ in range(6):                                              # old cuts, darned by hand
            x, y, a, h = g.uniform(-.36, .36), g.uniform(-.36, .22), g.uniform(-.9, .9), g.uniform(.018, .042)
            u, v = (d.x - x) * math.cos(a) + (d.y - y) * math.sin(a), (d.y - y) * math.cos(a) - (d.x - x) * math.sin(a)
            d.groove(np.maximum(np.abs(u), np.abs(v) - h), .0008, .0012, .7)
            z = np.maximum(np.maximum(np.abs(((v / .0062) % 1 - .5) * .0062 + u * .25) - .0006, np.abs(u) - .0055), np.abs(v) - h)
            d.raise_(z, .0008, .0006)
            d.paint("thread", z, .9, .0005)

    def weights(p, v, a):
        """Three chains of cloak bones; the legs carry a share so a back-swing lifts the cloth."""
        f = min(v * 4, 3.999)
        k = int(f)
        w = {}
        for nm, c in (("l", 0.0), ("c", .5), ("r", 1.0)):
            side = max(0.0, 1 - abs(a - c) / .5)
            for b, x in ((k, 1 - f + k), (k + 1, f - k)):
                n = CH if b == 0 else "DEF-cape_%s.0%d" % (nm, b)
                w[n] = w.get(n, 0) + side * x
        leg = LEGS[0] * float(smooth(LEGS[1], LEGS[2], v))
        l = float(smooth(-.09, .09, p[0]))
        w = {b: x * (1 - leg) for b, x in w.items()}
        w["DEF-thigh.L"], w["DEF-thigh.R"] = leg * l, leg * (1 - l)
        top = sorted(w.items(), key=lambda q: -q[1])[:4]
        t = sum(x for _, x in top)
        return {b: x / t for b, x in top if x > .004}
    cloth_panel(Ms, P, Q, art, weights, "cloth", "lining", .0030, (0, -.10, 1.0), holes=torn, settle=SETTLE, rows=[*range(0, 20, 2), *range(20, nv, 4)])
    log("cloak draped")
    return P


LEGS, SETTLE = (.65, .25, .60), 0


def cowl(parts, S, mats, Ms):
    """Ragged shoulder cowl, one closed ring with its seam behind."""
    proxy = cloth_proxy(parts, .011, .002, .002)
    nu, nv = 113, 33
    length = soft((0, .165), (.14, .150), (.27, .128), (.40, .142), (.5, .178), (.60, .142), (.73, .128), (.86, .150), (1, .165))
    Q = pattern(nv, nu, .610, 3.30, length)
    st, di, ln = [], [], []
    for i in range(nu):
        e = i / (nu - 1)
        u = 180 + 360 * e
        p, n = S["collar"].P(1.558, u), unit(S["collar"].N(1.558, u) * vec(1, 1, 0))
        k = float(smooth(100, 150, fold(u)))                            # behind, it lies over the cloak
        st.append(p + n * (.010 + .020 * k) + vec(0, 0, .010 * abs(math.sin(rad(u))) + .006 * k))
        di.append(n + vec(0, 0, -.55))
        ln.append(length(e))
    G = lay_cloth(proxy, st, di, ln, nv, .0090, .040)
    for _ in range(3):
        G[:, 1:-1] = (G[:, :-2] + 2 * G[:, 1:-1] + G[:, 2:]) / 4
    e, v = np.linspace(0, 1, nu)[None, :], np.linspace(0, 1, nv)[:, None]
    lift = v ** 1.2 * np.maximum(0, .0085 * np.sin(e * 56) + .0050 * np.sin(e * 97 + 1) + .004)
    G += lift[..., None] * vec(0, 0, 1) + (lift * .8)[..., None] * (np.array(di) * vec(1, 1, 0))[None]
    pins = np.zeros((nv, nu))
    pins[:, 0] = pins[:, -1] = .6
    pins[0], pins[1] = 1, .6
    P = hang_cloth(G, 14, 7, .35, pins, near=.003)
    P[:, 0] = P[:, -1] = (P[:, 0] + P[:, -1]) / 2
    P = ease_cloth(P, proxy, .40, 14, .0070)
    P[:, 0] = P[:, -1] = (P[:, 0] + P[:, -1]) / 2
    discard(proxy)
    L = float(np.sum(np.linalg.norm(np.diff(Q[-1], axis=0), axis=1)))
    torn = rags(L, 21, .040, 17, (.02, .075), 3, (.05, .09))

    def art(d):
        dist, run = d.edge["hem"]
        for c in (.052, .058):
            q = np.abs(dist - c) - .0009
            d.raise_(q, .0006, .0010)
            d.paint("accent", q, .85, .0007)
        z = np.maximum(np.abs(np.abs(((run / .030) % 1) - .5) * .030 - .0075 + (dist - .070) * 1.0) - .0008, np.abs(dist - .070) - .0075)
        d.raise_(z, .0006, .0008)
        d.paint("accent", z, .85, .0006)

    def weights(p, v, a):
        s = ".L" if p[0] > 0 else ".R"
        q = abs(p[0])
        k = .50 * float(smooth(.130, .205, q))
        c = .35 * float(smooth(.08, .16, q)) * (1 - k)
        return {b: x for b, x in {CH: 1 - k - c, "DEF-shoulder" + s: c, "DEF-upper_arm" + s: k}.items() if x > .004}
    cloth_panel(Ms, P, Q, art, weights, "cloth", "lining", .0030, (0, .01, 1.38), holes=torn, settle=1)
    log("cowl draped")
    return P


def art_roll(d):
    """Twisted cloth: long folds winding round the roll, gathered and creased."""
    k = 2 * math.pi / d.t
    for n, (tw, ph, dp) in enumerate(((9.0, 0.0, .0042), (9.0, 2.2, .0034), (9.0, 4.1, .0038), (15.0, 1.0, .0016), (-6.0, 3.0, .0012))):
        a = d.y * k + d.x * tw + ph + .35 * np.sin(d.x * (13 + 5 * n) + n)
        w = np.abs((a / (2 * math.pi)) % 1 - .5) * d.t * 2
        d.h -= (dp * np.exp(-(w / (.0042 + .0010 * n)) ** 2) * (.65 + .35 * np.sin(d.x * (21 + 4 * n) + 2 * n))).astype(np.float32)
        d.h += (.35 * dp * np.exp(-((w - .010) / .006) ** 2)).astype(np.float32)
    for _ in range(26):                                                 # pinched pulls
        x, y, a, h = d.rng.uniform(-.5, .5) * d.w, d.rng.uniform(-.5, .5) * d.t, d.rng.uniform(.2, .9), d.rng.uniform(.010, .026)
        u, v = (d.x - x) * math.cos(a) + (d.y - y) * math.sin(a), (d.y - y) * math.cos(a) - (d.x - x) * math.sin(a)
        d.h -= (.0016 * np.exp(-(v / .0016) ** 2) * np.exp(-(u / h) ** 4)).astype(np.float32)


def scarf_roll(Ms, S):
    """Twisted neck roll that hides where hood and cowl are sewn together."""
    K = S["collar"]
    n, m = 73, 16
    rings = []
    for i in range(n):
        u = 180 + 360 * i / (n - 1)
        c = K.P(1.556, u) * vec(1.17, 1.13 + .06 * max(0, -math.cos(rad(u))), 1) + vec(0, 0, .010 * abs(math.sin(rad(u))) - .012 * max(0, math.cos(rad(u))))
        o = unit(K.N(1.556, u) * vec(1, 1, 0))
        r0 = .0190 + .0035 * math.cos(rad(u)) + .0014 * math.sin(rad(3 * u + 40))
        ring = []
        for j in range(m + 1):
            a = -2 * math.pi * j / m                                    # starts inside, against the neck
            f = a + math.pi + rad(1.6 * u)
            r = r0 * (.88 + .20 * abs(math.cos(1.5 * f)) ** .6 + .05 * math.sin(rad(5 * u) + 2 * a))
            ring.append(c + o * r * -1.05 * math.cos(a) + vec(0, 0, 1) * r * .88 * math.sin(a))
        rings.append(ring)
    R = np.array(rings)
    L, C = .74, .118
    can = CANVASES.flat(L, C, art_roll) if CANVASES.on else None
    for M in Ms:
        V = [R[i, j] for i in range(n) for j in range(m + 1)]
        F, uv, px = [], [], []
        for i in range(n - 1):
            for j in range(m):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                F.append([a * (m + 1) + b for a, b in q])
                uv.append([(L * a / (n - 1), C * b / m) for a, b in q])
                px.append([CANVASES.pixel(L * a / (n - 1), C * b / m, L, C) for a, b in q])
        q = [V[k] for k in F[m // 2]]
        if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), q[0] - R[0, :m].mean(0)) < 0:
            F, uv, px = [f[::-1] for f in F], [f[::-1] for f in uv], [f[::-1] for f in px]
        M.add(V, F, uv, "cloth", [{CH: .55, "DEF-spine.005": .45}] * len(V), None, False, ((can, can), px) if can else None)


def hood(parts, S, mats, Ms):
    """Deep pointed hood: the peak hangs over the brow and throws the mask into shadow."""
    proxy = cloth_proxy(parts, .011, .002, .002)
    nu, nv = 97, 45
    J = [0, .25, .5, .75, 1]
    h3 = lambda rows, j: hermite(J, [vec(*r) for r in rows], j)
    base = lambda j: h3([(.062, -.088, 1.546), (.104, -.046, 1.556), (.112, .010, 1.562), (.088, .078, 1.560), (.0, .122, 1.552)], j)
    low = lambda j: h3([(.094, -.084, 1.628), (.112, -.034, 1.640), (.119, .024, 1.650), (.096, .100, 1.650), (.0, .156, 1.642)], j)
    mid = lambda j: h3([(.099, -.102, 1.716), (.114, -.032, 1.730), (.118, .034, 1.738), (.099, .112, 1.740), (.0, .180, 1.732)], j)
    top = lambda j: h3([(.066, -.124, 1.806), (.082, -.042, 1.824), (.084, .040, 1.832), (.067, .108, 1.816), (.0, .170, 1.790)], j)
    rdg = lambda j: h3([(0, -.150, 1.846), (0, -.056, 1.883), (0, .036, 1.892), (0, .106, 1.872), (0, .156, 1.832)], j)
    G = np.zeros((nv, nu, 3))
    for r in range(nv):
        j = r / (nv - 1)
        a, b, c, d, e = base(j), low(j), mid(j), top(j), rdg(j)
        m = vec(-1, 1, 1)
        G[r] = path_points([a, b, c, d, e, d * m, c * m, b * m, a * m], nu)
        q = np.linspace(-1, 1, nu)
        G[r] += vec(0, 1, 0) * (.0060 * np.cos(q * 2.6 * math.pi) * math.sin(math.pi * j))[:, None]
        G[r, :, 0] *= 1 + .060 * math.sin(math.pi * j) * math.sin(j * 5 * math.pi)
    wide = [float(np.sum(np.linalg.norm(np.diff(G[r], axis=0), axis=1))) for r in range(nv)]
    deep = float(np.mean(np.sum(np.linalg.norm(np.diff(G, axis=0), axis=2), axis=0)))
    Q = np.array([[((i / (nu - 1) - .5) * wide[r], -deep * r / (nv - 1)) for i in range(nu)] for r in range(nv)])
    pins = np.full((nv, nu), .06)
    pins[0], pins[1], pins[-1] = .85, .45, .45
    pins[:, 0] = pins[:, -1] = 1
    pins[:, 1] = pins[:, -2] = .5
    pins[:, nu // 2 - 1:nu // 2 + 2] = np.maximum(pins[:, nu // 2 - 1:nu // 2 + 2], .30)    # the ridge seam keeps its line
    P = hang_cloth(G, 34, 5, .30, pins, .010, .003)
    w = np.full((nv, nu), .45)
    w[:3] = .9
    w[:, :2] = w[:, -2:] = 0
    P = ease_cloth(P, proxy, w, 9, .0085, keep=0)
    discard(proxy)

    def art(d):
        dist, run = d.edge["top"]
        turned(d, dist, run)
        for c in (.013, .0175):
            q = np.abs(dist - c) - .0009
            d.raise_(q, .0006, .0010)
            d.paint("accent", q, .85, .0007)
        z = np.maximum(np.abs(np.abs(((run / .030) % 1) - .5) * .030 - .0075 + (dist - .029) * 1.0) - .0008, np.abs(dist - .029) - .0075)
        d.raise_(z, .0006, .0008)
        d.paint("accent", z, .85, .0006)
        d.m["cut"] = (.8 * np.exp(-(dist + .0008 * np.sin(run * 390)) / .0018)).astype(np.float32)
        q = np.abs(d.x)
        d.groove(q, .0008, .0010, .5)
        d.stitch(np.abs(q - .0042), d.y, pitch=.0062, r=.0006, pucker=.0012)
        turned(d, *d.edge["hem"])

    def weights(p, v, a):
        k = float(smooth(1.590, 1.665, p[2]))
        n = float(smooth(1.555, 1.610, p[2]))
        return {b: x for b, x in {HD: k, "DEF-spine.005": (1 - k) * n, CH: (1 - k) * (1 - n)}.items() if x > .004}
    cloth_panel(Ms, P, Q, art, weights, "cloth", "lining", .0032, (0, .01, 1.72), sewn=True)
    log("hood draped")
    return P


def tail(parts, S, mats, Ms):
    """Torn end of a sash, hanging off centre from the belt."""
    proxy = cloth_proxy(parts, .014, .004, .003)
    T = S["torso"]
    nu, nv = 17, 57
    length = soft((0, .40), (.35, .50), (.7, .47), (1, .36))
    Q = pattern(nv, nu, .098, .115, length)
    G = np.zeros((nv, nu, 3))
    for i in range(nu):
        e = i / (nu - 1)
        u = -13 + 48 * e
        p, n = T.P(1.034, u), unit(T.N(1.034, u) * vec(1, 1, 0))
        for j in range(nv):
            d = length(e) * j / (nv - 1)
            G[j, i] = p + n * (.021 + .030 * float(smooth(0, .10, d)) + .035 * d + .007 * math.sin(e * 15) * min(1, d / .1)) + vec((e - .5) * .05 * d, 0, -.985 * d)
    pins = np.zeros((nv, nu))
    pins[0], pins[1:3] = 1, .5
    P = ease_cloth(hang_cloth(G, 30, 1.2, .4, pins, .01, .004), proxy, .3, 4, .006, keep=2)
    discard(proxy)
    L = float(np.sum(np.linalg.norm(np.diff(Q[-1], axis=0), axis=1)))

    def art(d):
        for k in ("first", "last"):
            turned(d, *d.edge[k])
            q = np.abs(d.edge[k][0] - .0125) - .0008
            d.raise_(q, .0006, .0010)
            d.paint("accent", q, .85, .0007)
        sigil(d, 0, .06, .032, .9)

    def weights(p, v, a):
        leg = float(smooth(.02, .22, v))
        l = float(smooth(-.05, .04, p[0]))
        return {b: x for b, x in {PE: 1 - leg, "DEF-thigh.L": leg * l, "DEF-thigh.R": leg * (1 - l)}.items() if x > .004}
    cloth_panel(Ms, P, Q, art, weights, "cloth", "lining", .0028, (0, .10, .8), holes=rags(L, 9, .055, 4, (.05, .16), 2, (.10, .25)), settle=1)
    log("tail draped")


# ------------------------------------------------------------------- build ---
MAGENTA = (.78, .022, .33)
WRAITH_COLOURS = dict(
    suit_k=.42, shine=((.40, .40, .42), (.170, .170, .185)), paint=((.045, .046, .056), (.028, .029, .035)), second=((.0125, .0115, .0145), (.0075, .0070, .0088)), aged=(.092, .093, .106), rust=((.030, .028, .028), (.016, .015, .016)), burnt=True, chip=((.045, .045, .050), (.22, .22, .235)),
    mark=(.150, .146, .158), mark2=(.13, .125, .14), accent=((.15, .010, .060), (.22, .016, .090)), steel=((.066, .067, .076), (.120, .121, .135)), dark=((.024, .024, .029), (.046, .046, .054)),
    primer=(.040, .038, .042), streak=(.20, (.070, .064, .062)), grime=.80, dust=.20, wear=-.010, matte=.56, matte2=.27, brass=((.095, .082, .080), (.185, .165, .158), (.40, .37, .35)),
    glow=MAGENTA, visor=((.012, .0006, .005), (.86, .030, .38), (.004, .000, .002)), thread=(.105, .098, .105),
    cloth=((.0088, .0082, .0104), (.0155, .0143, .0182), (.047, .043, .055), (.0029, .0026, .0035), (.0110, .0096, .0098)), cloth_mark=(.130, .115, .145),
    sash=((.066, .061, .062), (.108, .100, .099), (.200, .186, .180), (.020, .018, .018), (.046, .040, .037)), lining=((.022, .0035, .0110), (.040, .0070, .0210), (.082, .0180, .0440)),
    trim=((.085, .078, .092), (.165, .152, .175)), trim_metal=.45, hem=(.50, .12),
    hide=((.013, .010, .010), (.034, .025, .022), (.120, .084, .064), (.190, .140, .110), (.006, .005, .005)),
    hidebot=((.011, .011, .013), (.027, .026, .029), (.13, .12, .115), (.065, .058, .054)))


def build_strider_wraith():
    new_scene("Strider Wraith")
    CANVASES.reset()
    mats = soldier_materials(**WRAITH_COLOURS)
    S = surfaces()
    suit, suit_hi = undersuit(S, mats, .0160, (("torso", .885, 1.62, 40, 40, False), ("leg", .955, .085, 48, 28, True), ("arm", -.05, L_ARM + .008, 40, 24, True), ("lat", 0, .14, 10, 24, True), ("glute", 0, .13, 10, 20, True)))
    U, A, D, X = Mesh(), Mesh(), Mesh(), Mesh()
    K_, W_, C_ = (Mesh(), Mesh()), (Mesh(), Mesh()), (Mesh(), Mesh())     # cloak and tail, cowl, hood and bindings
    helmet(U, S)
    torso_armour(U, S)
    legs(D, S)
    boots(D, S, mats, C_)
    belt_kit(X, S, C_)
    pauldrons(A, S)
    up, lo, ex, ar = U.build("Torso", mats), D.build("Legs", mats), X.build("Kit", mats), A.build("Arms", mats)
    log("armour modelled")
    body = [suit, *up.values(), *ex.values(), ar["hard"]]
    cloak([*body, *lo.values()], S, mats, K_)
    tail([suit, *lo.values(), *ex.values()], S, mats, K_)
    t = K_[0].build("tmp", mats)["cape"]
    cowl([suit, up["hard"], ar["hard"], t], S, mats, W_)
    t2 = W_[0].build("tmp2", mats)["cape"]
    hood([suit, up["hard"], t2], S, mats, C_)
    for o in (t, t2, *ar.values()):
        discard(o)
    scarf_roll(C_, S)
    arms(A, S, C_)
    hands_(A, mats, C_)
    ar = A.build("Arms", mats)
    ck, ck_hi = K_[0].build("Cloak", mats)["cape"], K_[1].build("Cloak_detail", mats)["cape"]
    cw, cw_hi = W_[0].build("Cowl", mats)["cape"], W_[1].build("Cowl_detail", mats)["cape"]
    hd, hd_hi = C_[0].build("Hood", mats)["cape"], C_[1].build("Hood_detail", mats)["cape"]
    sets = {"wraith_armour": [(up["hard"], None), (ar["hard"], None), (lo["hard"], None), (ex["hard"], None)], "wraith_cape": [(ck, ck_hi), (cw, cw_hi)], "wraith_hood": [(hd, hd_hi)],
            "wraith_gear": [(suit, suit_hi)] + [(p["soft"], None) for p in (up, ar, lo, ex)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    CANVASES.finish(every, mats.values())
    chain = []
    for nm, s in (("l", 1), ("c", 0), ("r", -1)):
        pts = [(s * x, y, z) for x, y, z in ((.110, .105, 1.545), (.220, .180, 1.265), (.325, .225, .985), (.450, .275, .680), (.570, .325, .360))]
        for k in range(4):
            chain.append(("cape_%s.0%d" % (nm, k + 1), "spine.003" if k == 0 else "cape_%s.0%d" % (nm, k), pts[k], pts[k + 1]))
    joints, extra = scale_up(every, soldier_joints(shoulder_L=((.020, -.010, 1.480), (.160, .010, 1.497))), chain, SIZE)
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Wraith", joints, extra)
    skin_suit(suit, rig)
    return dict(rig=rig, sets=sets, mats=mats, cull=("Cloak",), whole=("Hood", "Cowl"), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_strider_wraith(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
