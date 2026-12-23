# ============================================================================
#  SCARAB  (id: scarab)   feral survey machine that hunts in swarms, 1.5 m long
#  A beetle in dusty bronze: two wing cases that open over a hot engine deck,
#  a spined shield, too many eyes, six legs folded underneath and a hover jet.
#  Bones: body, head, jaw, case (wing case), and thigh / shin for every leg.
# ============================================================================
ID = "scarab"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BD, HD, JW, CS = "body", "head", "jaw.L", "case.L"
ridge = lambda hgt, w=.5: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1) / w))
NECK, JAW, CASE = vec(0, -.350, .480), vec(.118, -.560, .420), vec(.110, .010, .700)
# legs: root on the body, knee, ankle, claw. Front pair folds forward, the others back
LEGS = {"1": ((.200, -.250, .375), (.385, -.395, .300), (.265, -.500, .120), (.215, -.455, .018)),
        "2": ((.235, -.060, .365), (.455, -.015, .275), (.330, .075, .100), (.265, .050, .000)),
        "3": ((.225, .150, .365), (.430, .330, .290), (.310, .440, .115), (.245, .400, .012))}


def surfaces():
    s = {}
    up = dict(front=(0, 0, 1))
    # every surface lies along y: u = 0 is the top, 90 the side, 180 underneath
    s["back"] = Limb([(y, (0, y, z), a, b, c, 2.2) for y, z, a, b, c in (
        (-.080, .505, .235, .160, .115), (.000, .505, .318, .210, .145), (.100, .505, .366, .250, .165), (.220, .502, .378, .266, .168), (.360, .494, .350, .248, .155),
        (.500, .482, .274, .196, .125), (.600, .470, .180, .130, .088), (.655, .462, .090, .070, .050))], **up)
    s["chest"] = Limb([(y, (0, y, z), a, b, c, 2.2) for y, z, a, b, c in (
        (-.400, .488, .150, .085, .085), (-.360, .490, .238, .130, .118), (-.270, .496, .312, .190, .146), (-.150, .502, .346, .226, .160), (-.050, .505, .340, .226, .155), (.030, .505, .290, .190, .130))], **up)
    s["head"] = Limb([(y, (0, y, z), a, b, c, 2.2) for y, z, a, b, c in (
        (-.660, .426, .046, .030, .034), (-.630, .430, .098, .052, .056), (-.560, .440, .148, .080, .080), (-.470, .455, .168, .102, .092), (-.390, .468, .160, .104, .092), (-.340, .474, .120, .076, .070))], **up)
    for k, (r, n, a, c) in LEGS.items():
        r, n, a = vec(*r), vec(*n), vec(*a)
        s["thigh" + k] = Limb([(t, tuple(r + (n - r) * t), q, q * 1.25, q * .95, 2.3) for t, q in ((-.12, .026), (.22, .034), (.62, .031), (1, .025))], **up)
        s["shin" + k] = Limb([(t, tuple(n + (a - n) * t), q, q * 1.20, q, 2.3) for t, q in ((0, .021), (.35, .025), (.80, .019), (1, .014))], front=(1, 0, .8))
    return s


def muscles(S):
    B, C, H, m = S["back"], S["chest"], S["head"], []
    add = lambda path, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: m.append((path, r if callable(r) else belly(r, ends, peak), n, tw, lit))
    on_ = lambda s, tus, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: add(along(s, tus, r if callable(r) else belly(r, ends, peak)), r, n, tw, lit, ends, peak)
    for k, u in enumerate((16, 48, 80, 112, 144, 168)):                   # neck
        a, b = C.P(-.352, u), H.P(-.400, u)
        mid = (a + b) / 2 + vec(0, 0, -.010 if u > 90 else .012)
        add([a + vec(0, .050, 0) - C.N(-.352, u) * .030, a - C.N(-.352, u) * .012, mid, b - H.N(-.400, u) * .010, b + vec(0, -.050, 0) - H.N(-.400, u) * .014], .0260, 8, .22 * (-1) ** k, .6 * (k % 2), .6)
    for k, u in enumerate((104, 126, 148, 170)):                          # belly, running the whole length
        on_(C, [(-.330, u), (-.200, u + 4), (-.060, u)], .032, 10, .16, .5 * (k % 2), .5)
        on_(B, [(-.040, u), (.120, u - 4), (.320, u), (.500, u + 4), (.610, u)], .032, 10, .20, .6 * (k % 2 == 0), .4)
    for k, u in enumerate((22, 62)):                                      # engine deck, under the wing cases
        on_(B, [(.000, u), (.180, u + 6), (.360, u), (.540, u - 8)], .024, 8, .14, .7, .5)
    for k, (r, n, a, c) in LEGS.items():
        r, n, a = vec(*r), vec(*n), vec(*a)
        T, d = S["thigh" + k], n - r
        X = unit(np.cross(d, vec(0, 0, 1)))
        Z = unit(np.cross(X, d))
        for j in range(4):
            o = X * math.cos(rad(90 * j + 45)) + Z * math.sin(rad(90 * j + 45))
            add([r - unit(d) * .070 + o * .020, r + d * .22 + o * .014, r + d * .70 + o * .011, n + o * .006], .0150, 7, .26, .6 * (j == int(k)), .6)
        for j in (-1, 1):
            add([r + d * .76 + X * .010 * j - Z * .008, n + X * .011 * j - Z * .014, n + (a - n) * .55 + X * .008 * j], .0112, 6, .22, 0.0, .7)
    return m


# ------------------------------------------------------------------ finish ---
def tan(line=.0062, trim=.0024, step=0.0, letters=(), stripes=(), **k):
    """Shell with what is left of its old survey paint."""
    base = art_shell(line, trim, step, **k)

    def art(d):
        base(d)
        for q in ("decal", "cut"):
            d.m.setdefault(q, np.zeros_like(d.x))
        d.m["decal"] = np.zeros_like(d.x)
        coat = np.clip((d.rim - line - .0015) / .0012, 0, 1) * .95
        for cx, cy, w, h, pitch in stripes:
            b = np.maximum(d.box(cx * d.w / 2, cy * d.t / 2, w * d.w, h * d.t), line + .002 - d.rim)
            q = d.m["decal"].copy()
            d.stripes(b, pitch, "decal")
            coat = coat * (1 - np.clip(d.m["decal"] - q, 0, 1))
            d.m["decal"] = q
        for s, x, y, h, r in letters:
            q = d.m["decal"].copy()
            d.text(s, x * d.w / 2, y * d.t / 2, h, r)
            coat = coat * (1 - np.clip(d.m["decal"] - q, 0, 1))
            d.m["decal"] = q
        d.m["decal"] = coat.astype(np.float32)
    return art


def lens(M, p, n, r, bone, mirror=True, iris=True):
    """Glass eye in a steel cup."""
    lathe(M, [(r * 1.30, -r * .60), (r * 1.42, r * .10), (r * 1.32, r * .34), (r * 1.10, r * .38), (r * 1.00, r * .18)], p, n, "steel", bone, 22 if r > .02 else 14, mirror, caps=(False, False))
    if not iris:
        return lathe(M, [(r * 1.03, r * .16), (r * .86, r * .44), (r * .50, r * .66), (r * .06, r * .74)], p, n, "light", bone, 12, mirror, wear=False)
    lathe(M, [(r * 1.12, r * .39), (r * 1.19, r * .43), (r * 1.27, r * .37)], p, n, "light", bone, 22, mirror, wear=False, caps=(False, False))

    def art(d):
        q, a = np.hypot(d.x, d.y) / r, np.arctan2(d.y, d.x)
        g = 1.0 * np.exp(-(q / .22) ** 2) + .16 * np.exp(-(q / .60) ** 2) + .55 * np.exp(-((q - .70) / .040) ** 2) + (.14 + .20 * np.sin(a * 24)) * np.exp(-((q - .52) / .14) ** 2)
        d.m["glow"] = np.clip(g, 0, 1).astype(np.float32)
        d.m["accent"] = np.exp(-(q / .20) ** 2).astype(np.float32)
    up = unit(np.cross(n, vec(1, 0, 0)))
    R = r * 1.25
    plate(M, Ball(p - unit(n) * R * .42, (R, R, R), out=n, up=up, side=np.cross(n, up)), (-54, 54), (-54, 54), 0, r * .05, "eye", bone, bev=r * .02, step=r * .30, lip=r * .05, mirror=mirror, art=art)


# -------------------------------------------------------------------- body ---
def head(M, S):
    H = S["head"]
    kw = dict(bev=.0034, step=.0180, lip=.008)
    plate(M, H, (-.640, -.360), (-176, 176), .000, .006, "deep", HD, bev=.0020, step=.030, lip=.005, art=art_shell(0, .0018))
    plate(M, H, (-.648, -.372), (-46, 46), .0085, .0120, "shell", HD, eb=(.5,), T0=[(0, -.560), (.30, -.626), (.5, -.650), (.70, -.626), (1, -.560)], T1=[(0, -.392), (.5, -.366), (1, -.392)], h=lambda a, b: .016 * max(0.0, 1 - abs(2 * b - 1) / .40) * (.4 + .6 * a),
          art=tan(.0058, .0026, .0140, songs=[dict(pts=[(-.66, .55), (-.48, .0), (-.24, -.5)], lines=3, gap=.0050, notes=5, lit=1)], cracks=[((.52, .62), 236, .070, .0018, 5)], more=lambda d: d.bolts(.0115, .0038)), **kw)
    plate(M, H, (-.610, -.376), (54, 132), .0065, .0110, "shell", HD, mirror=True, eb=(.5,), T0=[(0, -.468), (.35, -.500), (.62, -.590), (1, -.560)], h=ridge(.0085, .8), art=art_shell(.0050, .0025, slots=[(0, .62, .040, .026, 4, 0)], more=lambda d: d.bolts(.0105, .0035)), **kw)
    plate(M, H, (-.600, -.384), (140, 220), .0050, .0090, "deep", HD, eb=(.5,), h=ridge(.006, .7), art=art_shell(.0050, .0024, grooves=[[(-.4, -.8), (-.4, .8)], [(.4, -.8), (.4, .8)]]), **kw)
    for t, u, r, big in ((-.545, 62, .0330, 1), (-.478, 50, .0205, 1), (-.592, 82, .0165, 1), (-.505, 88, .0130, 0), (-.432, 58, .0105, 0), (-.606, 48, .0100, 0)):
        p, x, y, n = on(H, t, u, .013)
        lens(M, p, n, r, HD, True, bool(big))
    # mouth: rings of inward teeth round a hot throat
    o, f = vec(0, -.612, .428), vec(0, -1, -.06)
    sq = dict(scale=(1.0, .62), ref=(1, 0, 0))
    lathe(M, [(.074, -.030), (.086, -.008), (.092, .012), (.088, .024), (.078, .026), (.070, .016), (.064, -.004), (.052, -.030)], o, f, "steel", HD, 32, caps=(False, False), **sq)
    lathe(M, [(.0600, -.0240), (.0520, -.0330), (.0300, -.0360), (.0010, -.0370)], o, f, "deep", HD, 24, caps=(False, False), **sq)
    lathe(M, [(.0300, -.0300), (.0180, -.0330), (.0010, -.0340)], o, f, "light", HD, 18, wear=False, caps=(False, False), **sq)
    lathe(M, [(.0700, .0175), (.0735, .0215), (.0770, .0265)], o, f, "light", HD, 32, wear=False, caps=(False, False), **sq)
    for row, (n_, rr, y0, ln) in enumerate(((14, .074, .016, .036), (11, .062, -.008, .034))):
        for k in range(n_):
            g = 2 * math.pi * (k + .5 * row) / n_
            e = vec(math.cos(g), 0, math.sin(g) * .62)
            p = o + unit(f) * y0 + e * rr
            horn(M, [(0, tuple(p + e * .004), .0052, .0066, .0066), (.5, tuple(p - e * ln * .55 + unit(f) * .008), .0038, .0045, .0045), (1, tuple(p - e * ln * 1.05 - unit(f) * .006), .0005, .0010, .0010)], "steel" if row == 0 else "deep", HD, 8, 5, front=tuple(np.cross(f, e)), sharp=1.6)
    # brow blades between the eyes, and horned feelers swept back over the shield
    horn(M, [(0, (.072, -.430, .562), .0085, .024, .026), (.45, (.092, -.520, .556), .0072, .018, .020), (1, (.092, -.628, .505), .0008, .003, .003)], "steel", HD, 10, 9, True, front=(0, -.3, 1), sharp=1.4)
    for q in (0, 1):
        pts = [(.056 + .050 * q, -.420 - .040 * q, .560 - .020 * q), (.120 + .070 * q, -.470 - .030 * q, .650 - .020 * q), (.215 + .075 * q, -.400, .745 - .050 * q), (.330 + .060 * q, -.220 + .02 * q, .800 - .080 * q), (.420 + .050 * q, -.010 + .02 * q, .790 - .100 * q)]
        tube(M, pts, lambda f: .0088 * (1 - .80 * f) + .0010, "hose", HD, 8, 26, mirror=True)
        for f in (.0, .5):
            i = int(f * 4)
            lathe(M, [(.0085, -.010), (.0125, -.006), (.0125, .006), (.0085, .010)], pts[i], vec(*pts[min(4, i + 1)]) - vec(*pts[max(0, i - 1)]) if i else vec(*pts[1]) - vec(*pts[0]), "steel", HD, 12, True)
        lathe(M, [(.0010, -.026), (.0046, -.014), (.0046, .006), (.0010, .020)], pts[-1], vec(*pts[4]) - vec(*pts[3]), "light", HD, 8, True, wear=False)


def jaws(M, S):
    """Two toothed blades on driven hinges, with short feelers between them."""
    hinge(M, JAW, vec(.10, .10, 1), .0330, .0310, JW)
    c = [vec(.122, -.585, .420), vec(.176, -.680, .412), vec(.176, -.775, .402), (vec(.118, -.850, .394)), vec(.030, -.888, .390)]
    f = vec(1, -.4, 0)
    horn(M, [(0, tuple(c[0]), .0130, .026, .026), (.28, tuple(c[1]), .0135, .032, .034), (.56, tuple(c[2]), .0110, .027, .030), (.82, tuple(c[3]), .0072, .018, .019), (1, tuple(c[4]), .0008, .003, .003)], "steel", JW, 14, 22, True, front=tuple(f), sharp=1.30)
    horn(M, [(0, tuple(c[0] + vec(.012, 0, .010)), .0120, .016, .014), (.5, tuple(c[1] + vec(.022, -.004, .012)), .0105, .015, .013), (1, tuple(c[2] + vec(.022, -.012, .010)), .0010, .003, .003)], "shell", JW, 12, 12, True, front=tuple(f), sharp=1.7)
    for p, q, w in ((c[1] + vec(-.026, .010, 0), vec(-.080, -.022, -.004), .0150), (c[2] + vec(-.024, .020, 0), vec(-.066, -.030, -.004), .0130), (c[2] * .45 + c[3] * .55 + vec(-.018, .008, 0), vec(-.044, -.030, -.003), .0095)):
        horn(M, [(0, tuple(p - q * .15), .0075, w, w), (.5, tuple(p + q * .5), .0052, w * .66, w * .66), (1, tuple(p + q), .0007, .0015, .0015)], "steel", JW, 10, 7, True, front=(0, -1, 0), sharp=1.4)
    for q in (0, 1):                                                      # feelers
        tube(M, [(.030 + .026 * q, -.600, .392), (.046 + .034 * q, -.655, .372 - .010 * q), (.038 + .030 * q, -.700, .340 - .010 * q), (.022 + .026 * q, -.715, .305)], lambda f: .0090 * (1 - .72 * f), "hose", HD, 8, 12, mirror=True)
    # drive ram from cheek to blade
    a, b = vec(.170, -.450, .432), vec(.196, -.650, .420)
    d, L = unit(b - a), float(np.linalg.norm(b - a))
    lathe(M, [(.0070, 0), (.0110, .004), (.0110, L * .52), (.0135, L * .54), (.0135, L * .60), (.0068, L * .62)], a, d, "deep", HD, 12, True)
    tube(M, [a + d * L * .50, a + d * L * .80, b], .0056, "steel", HD, 8, 3, mirror=True, weights=lambda f: {HD: 1.0} if f <= 0 else {JW: 1.0} if f >= 1 else {HD: 1 - f, JW: f}, caps=(False, False))


def shield(M, S):
    """The spined plate behind the head."""
    C = S["chest"]
    kw = dict(bev=.0044, step=.0215, lip=.011)
    plate(M, C, (-.352, .010), (-178, 178), .000, .006, "deep", BD, bev=.0024, step=.040, lip=.006, art=art_shell(0, .002))
    plate(M, C, (-.392, -.012), (-104, 104), .0130, .0170, "shell", BD, eb=(.5,), T0=[(0, -.300), (.12, -.352), (.30, -.372), (.42, -.352), (.5, -.338), (.58, -.352), (.70, -.372), (.88, -.352), (1, -.300)], T1=[(0, -.066), (.20, -.030), (.40, -.022), (.5, -.004), (.60, -.022), (.80, -.030), (1, -.066)],
          h=lambda a, b: .014 * max(0.0, 1 - abs(2 * b - 1) / .12) * math.sin(math.pi * min(1, .25 + .6 * a)) + .012 * (1 - a) ** 3,
          art=art_shell(.0084, .0034, songs=[dict(pts=[(-.93, .30), (-.88, -.10), (-.80, -.60)], lines=4, gap=.0062, notes=7, lit=2)], cracks=[((.70, .92), 262, .120, .0024, 8), ((-.36, -.92), 78, .060, .0017, 4)], more=lambda d: d.bolts(.0170, .0052)), **kw)
    # painted survey panels, one either side of the keel
    plate(M, C, (-.338, -.052), (11, 66), .0300, .0115, "shell", BD, mirror=True, sided=True, U0=[(0, 24), (.28, 11), (1, 11)], U1=[(0, 52), (.30, 66), (.70, 66), (1, 46)], T0=[(0, -.300), (.4, -.334), (1, -.322)], T1=[(0, -.066), (1, -.082)], bev=.0036, step=.0200, lip=.009, h=lambda a, b: .007 * math.sin(math.pi * a) * math.sin(math.pi * b),
          art=lambda d: tan(.0064, .0028, 0, letters=[("SV", 0, .30, .0300, 0), ("114", 0, -.10, .0300, 0)] if d.side > 0 else [("SURVEY", 0, .30, .0150, 0), ("UNIT", 0, .08, .0150, 0)], stripes=[(0, -.66, 1.0, .13, .0200)], cracks=[((-.7, -.35), 30, .070, .0018, 5)] if d.side < 0 else (), more=lambda d: d.bolts(.0125, .0042))(d))
    # flank blades with light behind them
    for k in range(4):
        t = -.318 + .070 * k
        plate(M, C, (t, t + .082), (104, 134), .0080 + .0008 * k, .0100, ("deep", "shell")[k % 2], BD, mirror=True, bev=.0030, step=.0190, lip=.007, T0=[(0, t + .018), (1, t)], T1=[(0, t + .086), (1, t + .066)], h=lambda a, b: .008 * a, art=art_shell(.0046, .0024))
    seam(M, C, [(-.310, 104), (-.180, 106), (-.050, 104)], .0100, .0046, "light", BD, True, 20, 6)
    # corner spines
    for t, u, q, ln, w in ((-.318, 92, vec(.62, -1, .10), .190, .030), (-.236, 98, vec(1, -.62, .02), .130, .024), (-.150, 100, vec(1, -.18, -.04), .092, .020)):
        p, n = C.P(t, u) + C.N(t, u) * .014, C.N(t, u)
        e = unit(q)
        horn(M, [(0, tuple(p - e * .030), .0120, w, w), (.40, tuple(p + e * ln * .36), .0090, w * .72, w * .72), (.78, tuple(p + e * ln * .76 + vec(-.10, -.10, 0) * ln * .5), .0048, w * .36, w * .36), (1, tuple(p + e * ln + vec(-.22, -.16, 0) * ln * .5), .0007, .0015, .0015)], "steel", BD, 12, 10, True, front=(0, -1, 0) if abs(e[0]) > .8 else (-1, -.6, 0), sharp=1.4)
    plate(M, C, (-.330, -.040), (140, 220), .0060, .0110, "deep", BD, eb=(.5,), h=ridge(.008, .6), art=art_shell(.0060, .0028, slots=[(-.45, 0, .030, .090, 7, 0), (.45, 0, .030, .090, 7, 0)], more=lambda d: d.bolts(.0140, .0046)), **kw)


def deck(M, S):
    """What the wing cases hide: a burning engine behind cooling ribs."""
    B = S["back"]
    plate(M, B, (.000, .600), (-94, 94), -.002, .007, "deep", BD, bev=.0024, step=.034, lip=.006, art=art_shell(.0060, .002, slots=[(-.45, .1, .10, .30, 14, 0), (.45, .1, .10, .30, 14, 0)]))
    for k in range(6):
        t = .075 + .080 * k
        tube(M, [B.P(t, u) + B.N(t, u) * .0070 for u in range(4, 81, 11)], .0048, "light", BD, 6, 14, mirror=True)
        plate(M, B, (t + .022, t + .052), (3, 84), .0045, .0060, "steel", BD, mirror=True, bev=.0018, step=.0260, lip=.004, art=art_shell(0, .002))
    lathe(M, [(.040, -.010), (.046, .000), (.046, .012), (.036, .018), (.030, .012), (.004, .012)], B.P(.040, 0), B.N(.040, 0), "steel", BD, 22)
    # belly, tail and the glowing louvres that run along the rim
    plate(M, B, (.000, .560), (128, 232), .0050, .0115, "deep", BD, eb=(.5,), T0=[(0, .020), (1, .020)], T1=[(0, .500), (.5, .570), (1, .500)], bev=.0036, step=.0240, lip=.010, h=ridge(.006, .5), art=art_shell(.0070, .0030, grooves=[[(-.62, -.8), (-.62, .8)], [(.62, -.8), (.62, .8)]], slots=[(-.32, .62, .040, .070, 6, 0), (.32, .62, .040, .070, 6, 0)], more=lambda d: d.bolts(.0160, .0050)))
    seam(M, B, [(-.010, 108), (.200, 110), (.400, 109), (.590, 104)], .0105, .0078, "light", BD, True, 40, 7)
    for k in range(9):
        t = -.012 + .064 * k
        plate(M, B, (t, t + .058), (103, 128), .0075, .0105, ("shell", "deep")[k % 2], BD, mirror=True, bev=.0030, step=.0180, lip=.007, T0=[(0, t + .016), (1, t - .004)], T1=[(0, t + .060), (1, t + .040)], h=lambda a, b: .0095 * a * (1 - .5 * b), seed=30 + k % 3, art=art_shell(.0044, .0024))
    for k in range(3):                                                    # tail segments past the wing cases
        t = .515 + .034 * k
        plate(M, B, (t, t + .058), (-100 + 6 * k, 100 - 6 * k), .0100 - .0022 * k, .0095, ("shell", "deep")[k % 2], BD, eb=(.5,), bev=.0030, step=.0200, lip=.007, T1=[(0, t + .040), (.5, t + .064), (1, t + .040)], h=ridge(.008, .3), back=True, art=art_shell(.0046, .0024))
    # tail vent: slatted, with the engine burning behind it
    o, f = vec(0, .600, .462), vec(0, 1, -.10)
    sq = dict(scale=(1.0, .52), ref=(1, 0, 0))
    lathe(M, [(.112, -.050), (.128, -.018), (.128, .010), (.120, .022), (.106, .022), (.098, .008), (.094, -.050)], o, f, "deep", BD, 32, caps=(False, False), **sq)
    lathe(M, [(.0990, .0110), (.1025, .0165), (.1060, .0200)], o, f, "light", BD, 32, wear=False, caps=(False, False), **sq)
    lathe(M, [(.0950, -.0300), (.0500, -.0330), (.0010, -.0340)], o, f, "light", BD, 24, wear=False, caps=(False, False), **sq)
    for k in range(7):
        x_ = (k - 3) * .0255
        box(M, (o + vec(x_, -.020, 0), vec(1, .55, 0) / math.hypot(1, .55), vec(0, 0, 1), vec(-.55, 1, 0) / math.hypot(1, .55)), (.0060, .104 * math.sqrt(max(.1, 1 - (x_ / .098) ** 2)), .034), "steel", BD, .0016, 1)
    for q, w in ((vec(.055, .640, .492), 1.0), (vec(.096, .600, .470), .7)):
        horn(M, [(0, tuple(q - vec(0, .035, 0)), .0090, .016, .016), (.5, tuple(q + vec(.006, .045 * w, .010)), .0066, .011, .011), (1, tuple(q + vec(.010, .115 * w, .034)), .0007, .0015, .0015)], "steel", BD, 10, 8, True, front=(1, 0, 0), sharp=1.4)


def cases(M, S):
    """Wing cases: ribbed bronze outside, bare metal inside, hinged at the shield."""
    B = S["back"]
    edge0, edge1 = [(0, 1.6), (.80, 1.6), (.93, 5), (1, 14)], [(0, 74), (.10, 94), (.25, 101), (.70, 101), (.90, 84), (1, 48)]

    def swell(a, b):
        f = math.sin(math.pi * min(1, .12 + .88 * a)) ** .6
        return f * (.0140 * math.exp(-((b - .30) / .11) ** 2) + .0115 * math.exp(-((b - .64) / .10) ** 2)) + .010 * max(0.0, 1 - b / .10) * (1 - a)

    def outer(d):
        s = d.side
        art_shell(.0080, .0034, inlay=[[(s * .30, -.90), (s * .22, -.2), (s * .10, .70)]], grooves=[[(-s * .10, -.92), (-s * .08, 0), (-s * .02, .84)], [(-s * .62, -.86), (-s * .60, 0), (-s * .42, .74)]],
                  songs=[dict(pts=[(s * .74, -.70), (s * .60, -.10), (s * .40, .50)], lines=5, gap=.0072, notes=12, lit=3, fan=.6)], cracks=[((-.20, .30), 118, .190, .0028, 11)] if s > 0 else [((.55, -.55), 80, .120, .0022, 7), ((-.3, .7), 230, .080, .0018, 5)], more=lambda d: d.bolts(.0175, .0052))(d)
    plate(M, B, (-.006, .608), (1.6, 101), .0210, .0165, "shell", CS, mirror=True, sided=True, back=True, bev=.0048, step=.0190, lip=.012, U0=edge0, U1=edge1, T0=[(0, .006), (.5, -.006), (1, .020)], T1=[(0, .612), (1, .560)], h=swell, art=outer)
    # painted band across the shoulder of each case, and a clamp plate at the hinge
    plate(M, B, (.040, .165), (9, 90), .0440, .0085, "shell", CS, mirror=True, sided=True, bev=.0030, step=.0190, lip=.008, U0=[(0, 14), (.3, 9), (1, 9)], U1=[(0, 78), (.4, 90), (1, 84)], T0=[(0, .040), (.7, .046), (1, .066)], T1=[(0, .150), (.62, .165), (1, .140)],
          art=lambda d: tan(.0056, .0026, 0, stripes=[(0, 0, 1.0, .42, .0260)], letters=(), cracks=[((.3 * d.side, .8), 250, .060, .0016, 4)], more=lambda d: d.bolts(.0115, .0040))(d))
    plate(M, B, (.200, .470), (24, 62), .0400, .0080, "deep", CS, mirror=True, bev=.0028, step=.0200, lip=.008, eb=(.5,), U0=[(0, 36), (.22, 24), (.75, 25), (1, 37)], U1=[(0, 48), (.22, 62), (.75, 60), (1, 46)], h=ridge(.009, .7), art=art_shell(.0054, .0026, slots=[(-.30, .20, .030, .110, 8, 0), (.30, .20, .030, .110, 8, 0)], more=lambda d: d.bolts(.0110, .0038)))
    hinge(M, CASE + vec(0, .012, .036), vec(1, 0, -.30), .0240, .0300, CS, seg=18)
    # lit slits set into the edge
    for k in range(6):
        t = .120 + .068 * k
        u = 88 - 1.2 * abs(k - 2) - (6 if k == 5 else 0)
        p, x, y, n = on(B, t, u, .0385)
        e = unit(y * 1.0 + x * .45)
        box(M, (p, e, unit(np.cross(n, e)), n), (.046, .015, .010), "deep", CS, .0030, 2, mirror=True)
        box(M, (p + n * .0060, e, unit(np.cross(n, e)), n), (.034, .0062, .0036), "light", CS, .0012, 1, mirror=True)


def jet(M, S):
    """Hover jet: a gimballed bell under the middle of the body."""
    o, ax = vec(0, .150, .345), vec(0, 0, -1)
    lathe(M, [(.150, -.030), (.166, -.018), (.166, .004), (.152, .014), (.142, .014), (.138, .004)], o, ax, "deep", BD, 40, caps=(False, False))
    lathe(M, [(.1420, .0060), (.1455, .0110), (.1500, .0060)], o + ax * .006, ax, "light", BD, 40, wear=False, caps=(False, False))
    lathe(M, [(.118, -.010), (.128, .010), (.128, .034), (.120, .042), (.120, .050), (.126, .056), (.126, .064), (.114, .070), (.100, .118), (.090, .118), (.098, .070), (.082, .036), (.060, .020)], o, ax, "steel", BD, 36, caps=(False, False))
    lathe(M, [(.0840, .0370), (.0600, .0460), (.0250, .0520), (.0012, .0540)], o, ax, "light", BD, 28, wear=False)
    for k in range(3):
        lathe(M, [(.0960 - .0035 * k, .066 + .015 * k), (.0920 - .0035 * k, .069 + .015 * k), (.0960 - .0035 * k, .072 + .015 * k)], o, ax, "light", BD, 28, wear=False, caps=(False, False))
    Z = Limb([(t, tuple(o + ax * t), a, a, a, 2.0) for t, a in ((.030, .128), (.070, .130), (.110, .116), (.150, .098))], front=(0, -1, 0))
    for k in range(6):
        plate(M, Z, (.050, .146), (60 * k + 4, 60 * k + 56), .0020, .0085, ("shell", "deep")[k % 2], BD, bev=.0030, step=.0190, lip=.006, eb=(.5,), T1=[(0, .126), (.5, .152), (1, .126)], h=ridge(.006, .8), seed=50 + k % 2, art=art_shell(.0042, .0022))
    for a0 in (35, 145):                                                  # fuel lines and rams that aim it
        q = vec(math.sin(rad(a0)), -math.cos(rad(a0)), 0)
        a, b = o + q * .215 + vec(0, 0, .030), o + q * .128 + ax * .050
        cable(M, [a, a + ax * .055 + q * .012, (a + b) / 2 + ax * .055 + q * .012, b + q * .030, b], .0100, "hose", BD, 10, .0072, 1.25, mirror=True, light=.35, gap=.0140)
    for a0 in (90, 8, 172):
        q = vec(math.sin(rad(a0)), -math.cos(rad(a0)), 0)
        a, b = o + q * .200 + vec(0, 0, .020), o + q * .124 + ax * .060
        d, L = unit(b - a), float(np.linalg.norm(b - a))
        lathe(M, [(.0060, 0), (.0095, .004), (.0095, L * .55), (.0060, L * .58), (.0046, L * .60), (.0046, L)], a, d, "steel", BD, 10, True)


def legs(M, S):
    """Folded legs: armoured thigh, blade shin, hooked claw."""
    for k, (r, n, a, c) in LEGS.items():
        r, n, a, c = (vec(*q) for q in (r, n, a, c))
        T, Q, th, sh = S["thigh" + k], S["shin" + k], "thigh%s.L" % k, "shin%s.L" % k
        d, e = unit(n - r), unit(a - n)
        ax = unit(np.cross(d, e))
        lathe(M, [(.036, -.020), (.050, -.012), (.052, .004), (.044, .012), (.036, .012), (.030, .002)], r, d, "steel", BD, 22, True, caps=(False, False))
        lathe(M, [(.0445, .0060), (.0475, .0095), (.0505, .0055)], r + d * .003, d, "light", BD, 22, True, wear=False, caps=(False, False))
        lathe(M, [(.004, -.034), (.022, -.028), (.031, -.010), (.031, .010), (.022, .028), (.004, .034)], r + d * .006, d, "deep", th, 16, True)
        w = [(0, 34), (.30, 68), (.72, 60), (1, 22)]
        plate(M, T, (.14, .92), (-70, 70), .0030, .0085, "shell", th, mirror=True, bev=.0028, step=.0170, lip=.006, eb=(.5,), U0=[(t, 34 - q) for t, q in w], U1=[(t, 34 + q) for t, q in w], h=ridge(.0085, .8), art=art_shell(.0044, .0024, cracks=[((.2, -.1), 85, .050, .0015, 4)] if k == "2" else (), more=lambda d: d.bolts(.0098, .0034)))
        w = [(0, 26), (.40, 46), (1, 20)]
        plate(M, T, (.20, .84), (-50, 50), .0025, .0070, "deep", th, mirror=True, bev=.0024, step=.0200, lip=.005, U0=[(t, 196 - q) for t, q in w], U1=[(t, 196 + q) for t, q in w], art=art_shell(.0040, .0020, slots=[(0, 0, .018, .040, 4, 0)]))
        hinge(M, n, ax, .0300, .0290, sh, seg=18)
        p = r + (n - r) * .52 + T.N(.52, 20) * .032                       # spur on the thigh
        horn(M, [(0, tuple(p - T.N(.52, 20) * .016), .0060, .016, .016), (.5, tuple(p + T.N(.52, 20) * .012 + d * .012), .0046, .011, .011), (1, tuple(p + T.N(.52, 20) * .040 + d * .036), .0006, .0015, .0015)], "steel", th, 10, 7, True, front=tuple(d), sharp=1.45)
        out = unit(np.cross(ax, e))
        out = out if out @ (n - (r + a) / 2) > 0 else -out
        # shin: a curved blade with a guard over its spine, ending in a claw
        horn(M, [(0, tuple(n + e * .008), .0140, .024, .022), (.30, tuple(n + (a - n) * .40 + out * .010), .0125, .025, .022), (.60, tuple(n + (a - n) * .85 + out * .004), .0092, .017, .015), (.80, tuple(a * .55 + c * .45), .0062, .011, .010), (1, tuple(c), .0007, .0015, .0015)], "steel", sh, 12, 18, True, front=tuple(out), sharp=1.4)
        plate(M, Q, (.10, .86), (-64, 64), .0040, .0080, "shell" if k != "2" else "deep", sh, mirror=True, bev=.0026, step=.0160, lip=.005, eb=(.5,), T0=[(0, .22), (.5, .06), (1, .22)], T1=[(0, .70), (.5, .92), (1, .70)], h=ridge(.0080, .8), art=art_shell(.0040, .0022, more=lambda d: d.bolts(.0090, .0032)))
        a_, b_ = T.P(.44, 200) + T.N(.44, 200) * .010, n + (a - n) * .42 - out * .018
        dd, L = unit(b_ - a_), float(np.linalg.norm(b_ - a_))
        lathe(M, [(.0052, 0), (.0080, .003), (.0080, L * .50), (.0100, L * .52), (.0100, L * .57), (.0050, L * .59)], a_, dd, "deep", th, 10, True)
        tube(M, [a_ + dd * L * .48, a_ + dd * L * .78, b_], .0042, "steel", th, 6, 3, mirror=True, weights=lambda f, th=th, sh=sh: {th: 1.0} if f <= 0 else {sh: 1.0} if f >= 1 else {th: 1 - f, sh: f}, caps=(False, False))


# ----------------------------------------------------------------- colours ---
def scarab_materials():
    return cyber_materials(shell=((.098, .055, .022), (.225, .136, .062)), deep=((.018, .014, .011), (.044, .035, .026)), steel=((.120, .108, .090), (.250, .228, .195)), bronze=((.310, .225, .130), (.470, .360, .225)),
                           shine=(.58, .48, .34), oil=(.050, .036, .055), burnt=(.032, .016, .007), dust=(.235, .172, .108), dusty=.85, cable=((.0085, .0078, .0070), (.024, .021, .018), (.080, .072, .062)), glow=(.52, .135, .010), core=(1.0, .40, .070), paint=((.290, .180, .082), (.420, .285, .150)))


def build_scarab():
    new_scene("Scarab")
    CANVASES.reset()
    mats = scarab_materials()
    S = surfaces()
    sinew, sinew_hi = cable_body(muscles(S), [(S["back"], -.060, .630, -.020, 44, False), (S["chest"], -.380, .020, -.020, 40, False), (S["head"], -.630, -.350, -.014, 26, False)], mats, voxel=.0150)
    X, Y = Mesh(), Mesh()
    head(X, S)
    jaws(X, S)
    shield(X, S)
    deck(Y, S)
    cases(X, S)
    jet(Y, S)
    legs(Y, S)
    shell, under = X.build("Shell", mats), Y.build("Under", mats)
    log("armour modelled")
    sets = {"scarab_shell": [(shell["hard"], None)], "scarab_under": [(under["hard"], None), (sinew, sinew_hi)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    assert all(o in every for q in (shell, under) for o in q.values()), "a part was left out of the texture sets"
    CANVASES.finish(every, mats.values())
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    bones = [("root", None, (0, 0, 0), (0, .20, 0)), (BD, "root", (0, .050, .500), (0, .050, .720)), (HD, BD, NECK, (0, -.600, .440)), (JW, HD, JAW, (.176, -.700, .410)), (CS, BD, CASE, (.140, .450, .700))]
    for k, (r, n, a, c) in LEGS.items():
        bones += [("thigh%s.L" % k, BD, r, n), ("shin%s.L" % k, "thigh%s.L" % k, n, c)]
    rig = machine_rig("Scarab", bones)
    L = {k: [vec(*q) for q in v] for k, v in LEGS.items()}
    seg = lambda p, a, b: float(np.linalg.norm(p - a - (b - a) * min(max(float((p - a) @ (b - a)) / float((b - a) @ (b - a)), 0), 1)))

    def w(p):
        nod = float(smooth(-.345, -.420, p[1]))
        k = min(L, key=lambda q: min(seg(p, L[q][0], L[q][1]), seg(p, L[q][1], L[q][2])))
        r, n, a, _ = L[k]
        d = n - r
        f = float((p - r) @ d / (d @ d))
        leg = float(smooth(.062, .040, min(seg(p, r + d * .15, n), seg(p, n, a)))) * float(smooth(.02, .30, f)) if p[2] < .47 and p[0] > .12 else 0.0
        low = float(smooth(-.012, .012, (p - n) @ unit(a - n))) * leg if seg(p, n, a) < .06 and f > .7 else 0.0
        return {"thigh%s.L" % k: leg - low, "shin%s.L" % k: low, HD: (1 - leg) * nod, BD: (1 - leg) * (1 - nod)}
    weigh(sinew, w)
    x, y, z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    fly = {"case.L": [(z, -32), (x, 34)], "case.R": [(z, 32), (x, 34)], "jaw.L": [(z, 24)], "jaw.R": [(z, -24)], HD: [(x, -10)]}
    reach = {HD: [(x, 14), (z, 10)], "jaw.L": [(z, -14)], "jaw.R": [(z, 14)]}
    for k, a in (("1", -30), ("2", -10), ("3", 25)):
        for s, q in (("L", 1), ("R", -1)):
            reach["thigh%s.%s" % (k, s)] = [(y, 35 * q), (z, a * q)]
            reach["shin%s.%s" % (k, s)] = [(y, -45 * q)]
            fly["thigh%s.%s" % (k, s)] = [(y, -14 * q)]
    POSES[:] = [{}, fly, reach]
    return dict(rig=rig, sets=sets, mats=mats, cull=("none",), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_scarab(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
