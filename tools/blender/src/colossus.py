# ============================================================================
#  CYBER COLOSSUS  (id: colossus)   excavation war machine, 3.0 m, A-pose, boss
#  A mountain-eater the shipmind taught to fight: a furnace for a heart, a drill
#  and claws for a left hand, a demolition gun on the right shoulder.
# ============================================================================
ID = "colossus"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = 1.667                                  # modelling size -> real size
CH, AB, LO, HD, NK, PE = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-spine.006", "DEF-spine.005", "DEF-spine"
UB, FB, HB = "DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"
TH, SHN, FT, TO = "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
CAN, DRL = "DEF-cannon", "DEF-drill.L"        # the turret and the drill turn on their own bones
EXTRA_BONES.update({CAN: CH, DRL: HB})
RUST, GUN, DARK, BROWN = "enamel", "gun", "dark", "blue"

set_arm(vec(.385, .012, 1.425), vec(.585, .046, 1.130), vec(.715, -.026, .885), vec(.30, -.10, -.93), 1.95)
grip = fingers                                # the right hand keeps ordinary fingers
ridge = lambda hgt, w=.5: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1) / w))
X_, Z_ = vec(1, 0, 0), vec(0, 0, 1)


def slab(hgt, ca=.24, cb=.24, lean=0.0):
    """Cast plate: a flat raised middle with chamfers all round. Returns the height and the edge rows it needs."""
    f = lambda a, b: hgt * max(0.0, min(1.0, a / ca, (1 - a) / ca, b / cb, (1 - b) / cb)) * (1 + lean * (a - .5))
    return dict(h=f, ea=(ca, 1 - ca), eb=(cb, 1 - cb))


AX = HAND                                     # the drill's axis
AO = unit(X_ - AX * np.dot(X_, AX))           # away from the body
AF = unit(np.cross(AO, AX))
AF = AF if AF[1] < 0 else -AF                 # forward
round_ = lambda deg: AO * math.cos(rad(deg)) + AF * math.sin(rad(deg))
TINES = {"thumb": 180, "f_index": 62, "f_ring": -62}
FURN = vec(0, -.372, 1.335)                   # middle of the furnace mouth
FAX = unit(vec(0, -1, -.05))


def fingers():
    """Left hand: three great claws round the drill. The two spare finger chains rest inside the chuck."""
    out = []
    for nm in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb"):
        if nm in TINES:
            o = round_(TINES[nm])
            out.append((nm, [WR + AX * a + o * r for a, r in ((.085, .150), (.215, .228), (.375, .222), (.520, .118))]))
        else:
            s = 1 if nm == "f_middle" else -1
            out.append((nm, [WR + AX * a + AF * s * r for a, r in ((.030, .040), (.050, .046), (.068, .046), (.084, .040))]))
    return out


def stance(z):
    """How far each leg stands outside a normal stance."""
    return .098 + .050 * float(smooth(.95, .10, z))


FX = .127 + stance(0.0)                       # middle of the foot


def surfaces():
    s = body_surfaces(1.45, stance)
    row = lambda rows: Limb([(z, (0, y, z), a, b, c, n) for z, y, a, b, c, n in rows])
    s["torso"] = row([(.860, .010, .150, .110, .120, 2.4), (.94, .008, .185, .135, .145, 2.5), (1.02, .002, .172, .128, .132, 2.4), (1.10, -.006, .190, .150, .140, 2.4), (1.20, -.012, .270, .220, .190, 2.7),
                      (1.32, -.014, .320, .255, .225, 3.0), (1.44, -.004, .330, .240, .235, 3.0), (1.54, .000, .240, .165, .190, 2.6), (1.60, -.030, .130, .120, .130, 2.2), (1.68, -.070, .090, .090, .095, 2.0)])
    s["chest"] = row([(1.080, .000, .235, .200, .190, 3.6), (1.16, -.018, .312, .268, .235, 4.2), (1.27, -.024, .366, .300, .268, 4.6), (1.38, -.020, .386, .300, .285, 4.6), (1.48, -.004, .372, .262, .285, 4.2),
                      (1.56, .012, .312, .205, .262, 3.4), (1.62, .028, .222, .140, .222, 2.6)])
    s["belly"] = row([(.960, .000, .212, .165, .170, 2.8), (1.04, -.002, .196, .162, .155, 2.8), (1.12, -.010, .222, .196, .170, 3.0), (1.20, -.018, .280, .250, .200, 3.1)])
    s["collar"] = row([(1.500, -.040, .230, .205, .220, 3.0), (1.560, -.050, .200, .196, .220, 2.9), (1.640, -.050, .196, .200, .230, 2.9)])
    s["hips"] = row([(.780, .004, .080, .090, .090, 2.6), (.850, .004, .160, .138, .142, 3.0), (.925, .004, .215, .172, .178, 3.3), (1.000, .002, .226, .178, .184, 3.3), (1.060, .000, .206, .160, .168, 3.0)])
    leg = lambda rows: Limb([(z, (x + stance(z), y, z), a, b, c, n) for z, x, y, a, b, c, n in rows])
    s["thigh"] = leg([(.520, .112, -.004, .104, .116, .112, 3.8), (.60, .110, -.008, .126, .140, .130, 4.4), (.70, .106, -.010, .146, .160, .150, 4.8), (.80, .102, -.008, .152, .162, .158, 4.8),
                      (.88, .098, -.004, .140, .148, .150, 4.0), (.95, .094, .002, .118, .126, .132, 3.2)])
    s["greave"] = leg([(.130, .126, .004, .072, .112, .102, 3.8), (.20, .125, .003, .086, .132, .120, 4.4), (.30, .122, .001, .100, .152, .132, 4.8), (.40, .119, -.001, .104, .158, .130, 4.8), (.49, .116, -.002, .094, .140, .112, 4.0)])
    arm = lambda rows: Limb([(t, arm_c(t), a, b, c, n) for t, a, b, c, n in rows])
    s["upper"] = arm([(.030, .098, .102, .098, 3.0), (.11, .108, .112, .108, 3.3), (.22, .102, .107, .102, 3.3), (L_UP - .02, .086, .090, .086, 3.0)])
    s["gaunt"] = arm([(L_UP + .015, .088, .090, .086, 2.8), (L_UP + .075, .128, .130, .122, 3.4), (L_UP + .150, .138, .140, .130, 3.7), (L_UP + .220, .124, .128, .118, 3.5), (L_ARM - .002, .098, .102, .094, 3.2)])
    s["foot"] = Limb([(-.150, (FX, .150, .062), .040, .040, .040, 2.6), (-.105, (FX, .105, .070), .080, .070, .050, 3.0), (-.030, (FX, .030, .078), .104, .104, .060, 3.2), (.040, (FX, -.040, .074), .110, .086, .056, 3.2),
                      (.105, (FX, -.105, .062), .104, .056, .046, 3.0), (.135, (FX, -.135, .056), .080, .036, .036, 2.6)], front=(0, 0, 1))
    h = lambda z: z + .030
    s["head"] = row([(h(1.505), -.105, .080, .090, .090, 2.8), (h(1.545), -.122, .104, .126, .104, 3.8), (h(1.600), -.130, .116, .142, .114, 4.6), (h(1.655), -.124, .114, .134, .118, 4.6), (h(1.695), -.110, .098, .108, .110, 4.0),
                     (h(1.716), -.096, .060, .068, .075, 2.6), (h(1.722), -.090, .010, .012, .012, 2.2)])
    s["dome"] = Ray(s["head"], (0, -.110, 1.640))
    s["hump"] = Ball(vec(0, .150, 1.470), (.255, .195, .205), out=(0, 1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.9)
    q, D, F, R = s["gaunt"].frame(L_UP + .15)
    s["fore"] = (D, F, R)
    s["gun"] = Limb([(t, (.345, -t, 1.722), a, b, c, 4.0) for t, a, b, c in ((-.235, .052, .050, .052), (-.205, .070, .066, .068), (-.10, .078, .074, .074), (.06, .078, .074, .074), (.115, .064, .062, .062))], front=(0, 0, 1))
    return s


# ---------------------------------------------------------------- artwork ---
def art_dig(line=.0150, trim=.0062, rivet=.030, bolts=.0060, step=0.0, songs=(), soot=(), welds=(), cracks=(), gouges=0, bars=(), extra=None, age=1.0, **k):
    """Digging-machine plate: thick border, rivets, welds and rock damage, with the shipmind's song cut over the top."""
    base = art_jog(line, trim, 0, rivet=0, **k)

    def art(d):
        base(d)
        W, H = d.w / 2, d.t / 2
        if step and d.r > step + .004:
            d.raise_(step - d.rim, .0026, .0034)
        if rivet:
            i = (line or trim) + .0076
            q = np.hypot((((d.arc / rivet) % 1.0) - .5) * rivet, d.rim - i)
            d.sink(q - .0050, .0006, .0012)
            d.h += (.0021 * np.sqrt(np.clip(1 - (q / .0038) ** 2, 0, 1))).astype(np.float32)
            d.paint("trim", q - .0030, .55, .0010)
        for cx, cy, w, h, pitch in bars:
            d.stripes(np.maximum(d.box(cx * W, cy * H, w * d.w, h * d.t), (line or trim) + .0026 - d.rim), pitch, "accent")
        if "accent" in d.m:                                              # signal paint, mostly rubbed off by rock
            g, n = d.rng.uniform, np.zeros_like(d.x)
            for f, j in ((30, 1.0), (70, .7), (160, .5), (380, .32)):
                a, b = g(0, 6.28), g(0, 6.28)
                n += j * np.sin(f * (d.x * math.cos(a) + d.y * math.sin(a)) + b + 1.7 * np.sin(f * .6 * (d.y * math.cos(a) - d.x * math.sin(a)) + a))
            d.m["accent"] = (d.m["accent"] * np.clip((n / 1.5 + .50) * 2.2, .06, 1)).astype(np.float32)
        for s in songs:
            song(d, **s)
        if extra:
            extra(d)
        if bolts:
            d.bolts((line or trim) + .0080, bolts)
        for w in welds:
            d.weld([(x * W, y * H) for x, y in w], .0044, .016)
        for cx, cy, r in soot:
            d.scorch(cx * W, cy * H, r)
        for c in cracks:
            crack(d, *c)
        for _ in range(gouges):                                          # three-pronged gouges, rock against plate
            a, o = d.rng.uniform(20, 70), (d.rng.uniform(-.6, .6) * W, d.rng.uniform(-.6, .6) * H)
            e, L = np.array([math.cos(rad(a)), math.sin(rad(a))]), d.rng.uniform(.030, .070)
            for j in range(3):
                p = np.array(o) + np.array([-e[1], e[0]]) * (j - 1) * .0085
                q = d.path([tuple(p - e * L * .5), tuple(p + e * L * (.35 + .1 * j))])
                d.sink(q - .0012, .0016, .0012)
                d.paint("trim", q - .0014, .9, .0010)
        d.dents(int(6 + d.w * d.t * 120), (.004, .017), .0010)
        d.scrapes(min(14, int(d.w * d.t * 190)))
        d.aged(age)
    return art


def art_throat(d):
    """Down a hot pipe: dark rim, a turning ring, white heat far inside."""
    r = np.hypot(d.x / d.w, d.y / d.t) * 2
    a = np.arctan2(d.y, d.x)
    d.m["glow"] = np.clip(.95 * np.exp(-(r / .36) ** 2) + .22 * np.exp(-((r - .66) / .09) ** 2) * (.6 + .4 * np.sin(a * 10)) + .04, 0, 1).astype(np.float32)
    d.m["accent"] = np.clip(1.1 * np.exp(-(r / .24) ** 2), 0, 1).astype(np.float32)
    d.h += (.003 * np.cos(np.clip(r, 0, 1) * 22)).astype(np.float32)


def throat(M, c, n, r, bone, mirror=False):
    n = unit(n)
    y = unit(Z_ - n * np.dot(Z_, n)) if abs(n[2]) < .9 else Y_
    B = Ball(np.asarray(c, float) - n * r * .5, (r * .5, r, r), out=tuple(n), up=tuple(y), side=tuple(np.cross(y, n)), n=2.0)
    plate(M, B, (-76, 76), (-76, 76), 0, .002, "eye", bone, bev=.0006, step=r * .30, lip=.001, mirror=mirror, art=art_throat)


def art_molten(d):
    """Slag in the furnace: dark skin breaking up over white heat."""
    g = d.rng.uniform
    P = np.array([(g(-.55, .55) * d.w, g(-.55, .55) * d.t) for _ in range(70)])
    a, b = np.full_like(d.x, 9.0), np.full_like(d.x, 9.0)
    wx, wy = d.x + .004 * np.sin(d.y * 160 + 1.0), d.y + .004 * np.sin(d.x * 140)
    for x, y in P:
        q = np.hypot(wx - x, wy - y)
        b = np.minimum(b, np.maximum(a, q))
        a = np.minimum(a, q)
    r = np.hypot(d.x / d.w, d.y / d.t) * 2
    seam_ = np.exp(-((b - a) / .0045) ** 1.2)
    heat = np.clip(1.15 - r, 0, 1)
    d.m["glow"] = np.clip(seam_ * (.55 + .6 * heat) + .60 * heat ** 1.6, 0.03, 1).astype(np.float32)
    d.m["accent"] = np.clip(seam_ * heat * 1.1 + .75 * np.clip(heat - .55, 0, 1), 0, 1).astype(np.float32)
    d.h += (.0030 * np.clip((b - a) / .012, 0, 1)).astype(np.float32)


# ------------------------------------------------------------ machine parts ---
def ram(M, a, b, r, ba, bb, split=.56, mirror=True, side=None, lit=False, seg=16):
    """Hydraulic ram. The barrel follows one bone, the rod stays tied to the other."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    d, e = unit(b - a), L * split
    sd = unit(np.cross(d, vec(0, 1, 0)) if side is None else side)
    lathe(M, [(r * .72, .000), (r, .004), (r, e * .20), (r * 1.14, e * .22), (r * 1.14, e * .30), (r, e * .32), (r, e - .020), (r * 1.24, e - .017), (r * 1.24, e - .002), (r * .64, e + .004)], a, d, DARK, ba, seg, mirror)
    if lit:
        lathe(M, [(r * 1.04, e * .50), (r * 1.10, e * .51), (r * 1.10, e * .55), (r * 1.04, e * .56)], a, d, "light", ba, seg, mirror, wear=False, caps=(False, False))
    tube(M, [a + d * (e - .030), a + d * (e + (L - e) * .5), b], r * .58, "steel", ba, 12, 3, mirror=mirror, weights=lambda f: {ba: 1 - f, bb: f} if 0 < f < 1 else {ba if f <= 0 else bb: 1.0}, caps=(False, False))
    for p, bn in ((a, ba), (b, bb)):
        lathe(M, [(r * .55, -r * 1.55), (r * 1.10, -r * 1.35), (r * 1.10, r * 1.35), (r * .55, r * 1.55)], p, sd, GUN, bn, 12, mirror)


def drum(M, p, n, r, h, bone, mat=GUN, mirror=True, lit=False, seg=26, bolts=8):
    """Joint housing: stepped cover, bolt circle, grease cap."""
    x = unit(np.cross(n, vec(0, 0, 1) if abs(n[2]) < .9 else vec(0, 1, 0)))
    y = np.cross(n, x)
    lathe(M, [(r, -.004), (r, h * .55), (r * .90, h * .82), (r * .62, h * .82), (r * .58, h * .60), (r * .46, h * .60), (r * .42, h * 1.15), (r * .12, h * 1.22)], p, n, mat, bone, seg, mirror)
    if lit:
        lathe(M, [(r * .575, h * .64), (r * .52, h * .70), (r * .465, h * .64)], p, n, "light", bone, seg, mirror, wear=False, caps=(False, False))
    for k in range(bolts):
        a = rad(360 / bolts * k + 20)
        lathe(M, [(r * .080, h * .70), (r * .080, h * 1.04), (r * .048, h * 1.10)], p + (x * math.cos(a) + y * math.sin(a)) * r * .76, n, DARK, bone, 6, mirror, wear=False, caps=(False, True))


def tooth(M, p, d, n, L, w, bone, mirror=False, mat="steel"):
    """Bucket tooth: a cast wedge in a socket. p: root, d: way it points, n: its broad face."""
    d, n = unit(d), unit(n)
    s = np.cross(d, n)
    box(M, (p + d * L * .16, s, n, d), (w * 1.24, w * .92, L * .44), DARK, bone, w * .10, 2, mirror=mirror)
    box(M, (p + d * L * .66, s, n, d), (w * .98, w * .72, L * .70), mat, bone, w * .09, 2, taper=(.62, .20), mirror=mirror)


# ------------------------------------------------------------------- cable ---
def muscles(S):
    A, L, T = S["arm"], S["leg"], S["torso"]
    m = []
    add = lambda path, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: m.append((path, r if callable(r) else belly(r, ends, peak), n, tw, lit))
    on_ = lambda s, tus, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: add(along(s, tus, r if callable(r) else belly(r, ends, peak)), r, n, tw, lit, ends, peak)
    for k, u in enumerate((0, 48, 92, 138, 182, 228, 270, 315)):
        on_(A, [(-.040, u), (.14, u + 6), (L_UP - .015, u)], .040, 9, .12 * (-1) ** k, .6 * (k % 3 == 0))
        on_(A, [(L_UP - .080, u), (L_UP + .010, u + 10), (L_UP + .110, u)], .036, 8, .16, .7 * (k % 3 == 1), .55)
    for k, u in enumerate(range(0, 360, 45)):
        on_(L, [(.95, u), (.76, u + 5), (.57, u)], .050, 10, .12 * (-1) ** k, .5 * (k % 3 == 0))
    for k, u in enumerate((110, 145, 180, 215, 250)):
        on_(L, [(.620, u), (.505, u), (.385, u)], .038, 9, .14, .6 * (k % 2), .5)
    for k, u in enumerate((9, 27, 46, 66, 88, 110, 132, 152, 171)):
        on_(T, [(1.230, u), (1.09, u + (5 if k % 2 else -4)), (.930, u)], .040, 9, .08 * (-1) ** k, .8 * (k % 2 == 0), .7, .6)
    for k, u in enumerate((14, 44, 76, 108, 140, 168)):
        on_(T, [(1.670, u), (1.600, u + 6), (1.500, u)], .034, 8, .2, .7 * (k % 2), .8)
    add([vec(.090, .090, .990), vec(.170, .095, .920), vec(.222, .040, .840)], .052, 11, .1)
    add([vec(.140, .036, 1.030), vec(.215, .014, .955), vec(.240, -.004, .880)], .046, 10, .1)
    add([vec(.090, -.080, 1.000), vec(.160, -.090, .930), vec(.200, -.076, .840)], .046, 10, .1)
    return m


# -------------------------------------------------------------------- head ---
def head(M, S):
    H, D = S["head"], S["dome"]
    M.density = .60
    grid_tube(M, loft(H, 1.538, 1.748, 16, 30, -.012), DARK, HD)
    M.density = 1.45

    def gaze(d):
        """Eyes: a hot slit under the brow, brightest toward the nose."""
        x, v = d.x / (d.w / 2) * d.side, d.y / (d.t / 2)
        g = np.exp(-((v + .05) / .62) ** 4) * (.16 + .72 * np.exp(-((x + .30) / .40) ** 2))
        d._mask("glow", g * np.clip(d.rim / .0024, 0, 1))
        d._mask("accent", np.exp(-(v / .30) ** 2 - ((x + .30) / .36) ** 2))
    plate(M, H, (1.660, 1.694), (9, 56), -.0060, .003, "eye", HD, bev=.0009, step=.014, lip=.002, mirror=True, sided=True, T0=[(0, 1.655), (1, 1.671)], T1=[(0, 1.668), (.30, 1.680), (1, 1.697)], art=gaze)
    # muzzle: a furnace door of its own, breathing between the bars
    plate(M, H, (1.578, 1.648), (-33, 33), -.0070, .003, "eye", HD, bev=.0009, step=.018, lip=.002, art=lambda d: d._mask("glow", (.025 + .26 * np.exp(-((d.y + d.t * .26) / (d.t * .20)) ** 2) * np.exp(-(d.x / (d.w * .34)) ** 2)) * np.clip(d.rim / .004, 0, 1)))
    for k in range(7):
        x_ = (k - 3) * .0235
        u = math.degrees(math.asin(min(.98, (abs(x_) / .116) ** 2.3))) * (1 if x_ > 0 else -1)
        p, x, y, n = on(H, 1.612, u, .004)
        horn(M, [(0, tuple(H.P(1.574, u * 1.08) + n * .016), .0052, .0090, .0110), (.5, tuple(p + n * .020), .0058, .0100, .0130), (1, tuple(H.P(1.654, u * .92) + n * .010), .0052, .0090, .0110)], "steel", HD, 8, 7, front=tuple(n), sharp=2.0)
    # jaw with four digging teeth, chin hung forward
    plate(M, H, (1.536, 1.590), (-80, 80), .0040, .024, RUST, HD, bev=.0056, step=.020, lip=.012, T0=[(0, 1.566), (.24, 1.552), (.36, 1.536), (.64, 1.536), (.76, 1.552), (1, 1.566)], T1=[(0, 1.630), (.18, 1.622), (.30, 1.588), (.70, 1.588), (.82, 1.622), (1, 1.630)],
          h=lambda a, b: .014 * float(smooth(.28, .38, b) * smooth(.72, .62, b)), art=art_dig(.0084, .0040, 0, .0040, cuts=[[(-.40, 1), (-.40, -1)], [(.40, 1), (.40, -1)]], soot=[(0, .3, .040)]))
    for u in (-24, -8.5, 8.5, 24):
        p, x, y, n = on(H, 1.562, u, .034)
        tooth(M, p - y * .004, unit(n * .55 - y * 1.0), unit(n + y * .55), .044, .019, HD)
    # brow: one cast beam that throws the eyes into shadow, split by a ram's keel
    plate(M, H, (1.690, 1.735), (-84, 84), .0030, .030, RUST, HD, bev=.0062, step=.0150, lip=.012, eb=(.5,), T0=[(0, 1.706), (.16, 1.702), (.40, 1.688), (.5, 1.664), (.60, 1.688), (.84, 1.702), (1, 1.706)], T1=[(0, 1.722), (.25, 1.732), (.75, 1.732), (1, 1.722)],
          h=lambda a, b: .024 * (1 - a) * float(smooth(.10, .20, b) * smooth(.90, .80, b)) + .014 * max(0, 1 - abs(2 * b - 1) / .16), art=art_dig(.0086, .0042, 0, .0044, cuts=[[(-.52, -1), (-.44, 1)], [(.52, -1), (.44, 1)]], cracks=[((-.30, .7), -40, .050, .0017, 4)], gouges=1))
    # cheeks sweep down to the jaw
    plate(M, H, (1.586, 1.712), (56, 112), .0050, .019, BROWN, HD, bev=.0052, step=.024, lip=.010, mirror=True, sided=True, T0=[(0, 1.632), (.3, 1.590), (1, 1.584)], U0=[(0, 42), (.45, 46), (.62, 64), (1, 70)],
          art=lambda d: art_dig(.0082, .0040, 0, .0044, slots=[(.15, -.10, .028, .046, 4, 0)], cracks=[((-.5, .6), -70, .050, .0015, 4)] if d.side > 0 else ())(d))
    # skull: two shells and a keel, cable gate behind
    plate(M, D, (22, 150), (15, 76), .0020, .015, RUST, HD, bev=.0050, step=.020, lip=.010, mirror=True, sided=True, U0=[(0, 20), (.4, 15), (1, 18)], U1=[(0, 58), (.2, 76), (.8, 76), (1, 58)],
          art=lambda d: art_dig(.0092, .0044, .026, 0, songs=[dict(pts=[(-.8, .2), (0, .5), (.8, -.1)], lines=4, gap=.0052, notes=5, lit=2)] if d.side > 0 else (), welds=[[(-1, .1), (-.2, .25), (.1, -.1)]] if d.side < 0 else (), gouges=1)(d))
    plate(M, D, (16, 156), (-17, 17), .0060, .018, "bronze", HD, bev=.0050, step=.020, lip=.008, eb=(.5,), U0=[(0, -9), (.4, -17), (1, -12)], U1=[(0, 9), (.4, 17), (1, 12)], h=ridge(.016, .8), art=art_shell(.0070, .0034))
    plate(M, H, (1.560, 1.720), (108, 252), .0020, .016, GUN, HD, bev=.0048, step=.026, lip=.010, T0=[(0, 1.596), (.3, 1.568), (.7, 1.568), (1, 1.596)], art=art_dig(.0090, .0044, .026, 0, slots=[(-.5, .1, .034, .050, 4, 0), (.5, .1, .034, .050, 4, 0)]))
    # work lamp on the left temple, ear drums on both sides
    p, x, y, n = on(H, 1.668, 90, .022)
    drum(M, p, n, .032, .018, HD, DARK, True, True, 20, 6)
    q = p + n * .020 + vec(0, -.020, .040)
    box(M, (q + vec(-.006, .016, -.016), X_, Y_, Z_), (.030, .044, .030), DARK, HD, .0040, 2)
    lathe(M, [(.016, -.040), (.027, -.034), (.0290, .000), (.0290, .016), (.0250, .018), (.0240, .008)], q, vec(.04, -1, -.10), GUN, HD, 20)
    lathe(M, [(.0240, .008), (.013, .0110), (.001, .0120)], q, vec(.04, -1, -.10), "light", HD, 18, wear=False)
    M.density = 1.0


# ----------------------------------------------------------------- furnace ---
def furnace(M, S):
    """The heart: a cast ring bolted over the breastbone, slag boiling behind five bars."""
    o, f = FURN, FAX
    x, y = X_, np.cross(f, X_) * -1
    y = y if y[2] > 0 else -y
    lathe(M, [(.158, -.075), (.196, -.060), (.196, .004), (.186, .018), (.170, .018), (.166, .028), (.150, .034), (.138, .034), (.130, .022), (.126, -.052)], o, f, GUN, CH, 48, caps=(False, False))
    lathe(M, [(.1975, -.030), (.2060, -.026), (.2060, -.010), (.1975, -.006)], o, f, "bronze", CH, 48, caps=(False, False))
    lathe(M, [(.1285, -.030), (.1235, -.026), (.1235, -.019), (.1285, -.015)], o, f, "light", CH, 40, wear=False, caps=(False, False))
    core = Ball(o - f * .092, (.062, .136, .136), out=tuple(f), up=tuple(y), side=tuple(x), n=2.0)
    M.density = 1.3
    plate(M, core, (-74, 74), (-74, 74), 0, .004, "eye", CH, bev=.0008, step=.020, lip=.002, art=art_molten)
    M.density = 1.0
    for k in range(5):                                                    # bowed bars, the middle one split by heat
        u = (k - 2) * .0480
        h = math.sqrt(.148 ** 2 - u * u)
        w = .0088 if k != 2 else .0105
        st = [(0, tuple(o + x * u - y * h + f * .020), w, .012, .014), (.18, tuple(o + x * u - y * h * .72 + f * .046), w, .012, .016), (.5, tuple(o + x * u + f * .060), w * 1.05, .013, .018), (.82, tuple(o + x * u + y * h * .72 + f * .046), w, .012, .016), (1, tuple(o + x * u + y * h + f * .020), w, .012, .014)]
        horn(M, st, "steel", CH, 10, 17, front=tuple(f), sharp=2.6)
    for s in (-1, 1):                                                     # two cross bars tie them together
        tube(M, [o + x * a + y * s * .052 + f * (.028 + .024 * math.cos(a * 9)) for a in (-.132, -.066, 0, .066, .132)], .0078, DARK, CH, 8, 15)
    for k in range(12):                                                   # lugs round the rim
        a = rad(30 * k + 15)
        e, t = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        box(M, (o + e * .180 + f * .020, t, e, f), (.030, .030, .022), DARK, CH, .0040, 2)
        lathe(M, [(.0085, .010), (.0085, .018), (.0060, .0210)], o + e * .180 + f * .020, f, "steel", CH, 6, wear=False, caps=(False, True))
    # tap spout under the ring: a lip still running with slag
    c = o - y * .206 + f * .004
    box(M, (c, x, f, y), (.110, .070, .046), GUN, CH, .0070, 2, taper=(.88, .90))
    box(M, (c + f * .022 - y * .004, x, f, y), (.066, .060, .018), "light", CH, .0030, 1)
    for s in (-1, 1):
        box(M, (c + x * s * .050 + f * .024 - y * .002, x, f, y), (.018, .080, .040), DARK, CH, .0040, 2)


# ------------------------------------------------------------------- torso ---
def torso_armour(M, S):
    C, B, K = S["chest"], S["belly"], S["collar"]
    M.density = .5
    grid_tube(M, loft(C, 1.100, 1.600, 18, 44, -.010), DARK, CH)
    M.density = 1.0
    # breast plates wrap the furnace; the left one was replaced, the right one burnt
    door = dict(T0=[(0, 1.196), (.30, 1.176), (.70, 1.214), (1, 1.262)], T1=[(0, 1.560), (.55, 1.548), (1, 1.486)], U0=[(0, 12.5), (.22, 15.5), (.55, 15.5), (.80, 8), (1, 3)], U1=[(0, 58), (.25, 76), (.75, 78), (1, 60)])
    plate(M, C, (1.180, 1.560), (12, 78), .0080, .030, RUST, CH, bev=.0100, step=.036, lip=.020, mirror=True, sided=True, **slab(.026, .26, .30), **door,
          art=lambda d: art_dig(.0190, .0080, .032, .0070, step=.034, cuts=[[(-1, -.30), (-.10, -.30), (.16, -.06), (1, -.06)]] if d.side > 0 else [[(-1, .34), (1, .20)]], bars=[(.30, .62, .60, .10, .0360)] if d.side > 0 else (),
                                songs=[dict(pts=[(-.10, -.84), (.24, -.56), (.70, -.52)], lines=5, gap=.0090, notes=8, lit=3)] if d.side > 0 else [dict(pts=[(-.60, .72), (.1, .60), (.72, .40)], lines=5, gap=.0090, notes=8, lit=3)],
                                soot=[(-.62, -.10, .130)] if d.side > 0 else [(-.50, -.15, .170), (.45, -.45, .080)], welds=[[(.42, 1), (.36, .40), (.62, -.02)]] if d.side < 0 else [[(1, -.50), (.60, -.40)]],
                                cracks=[((-.70, .20), 30, .190, .0034, 9)] if d.side < 0 else [((-.76, -.52), -18, .110, .0026, 6)], gouges=3)(d))
    plate(M, C, (1.300, 1.470), (30, 70), .0600, .017, BROWN, CH, bev=.0066, step=.036, lip=.014, mirror=True, sided=True, T0=[(0, 1.330), (.4, 1.300), (1, 1.340)], T1=[(0, 1.440), (.3, 1.470), (1, 1.440)], U0=[(0, 38), (.4, 31), (1, 34)], U1=[(0, 58), (.5, 70), (1, 62)],
          art=lambda d: art_dig(.0110, .0054, 0, .0066, slots=[(.10, -.30, .070, .046, 5, 0)] if d.side > 0 else (), songs=[dict(pts=[(-.7, .30), (0, .50), (.7, .30)], lines=4, gap=.0070, notes=6, lit=2)], welds=[[(-.2, 1), (-.1, .3), (-.4, -1)]] if d.side < 0 else (), gouges=2)(d))
    # stepped slabs over the breast: bronze yoke, then the gorget
    plate(M, C, (1.500, 1.592), (-66, 66), .0300, .024, "bronze", CH, bev=.0078, step=.034, lip=.014, T0=[(0, 1.508), (.25, 1.528), (.42, 1.546), (.58, 1.546), (.75, 1.528), (1, 1.508)], T1=[(0, 1.556), (.25, 1.584), (.75, 1.584), (1, 1.556)], h=lambda a, b: .012 * a,
          art=art_shell(.0120, .0056, 0, songs=[dict(pts=[(-.86, -.1), (-.5, .2), (-.18, .1)], lines=4, gap=.0070, notes=6, lit=2), dict(pts=[(.18, .1), (.5, .2), (.86, -.1)], lines=4, gap=.0070, notes=6, lit=1)], more=lambda d: d.bolts(.0200, .0062)))
    plate(M, K, (1.520, 1.620), (-128, 128), .0060, .024, RUST, CH, bev=.0070, step=.036, lip=.014, back=True, T0=[(0, 1.540), (.5, 1.530), (1, 1.540)], T1=[(0, 1.672), (.20, 1.652), (.36, 1.594), (.5, 1.576), (.64, 1.594), (.80, 1.652), (1, 1.672)], art=art_dig(.0130, .0060, .030, 0, soot=[(.35, 0, .080)], gouges=2))
    # ash gate below the furnace: louvres, light behind
    plate(M, C, (1.090, 1.190), (-64, 64), .0060, .026, "bronze", CH, bev=.0074, step=.034, lip=.014, T0=[(0, 1.136), (.3, 1.096), (.7, 1.096), (1, 1.136)], T1=[(0, 1.214), (.24, 1.196), (.36, 1.158), (.64, 1.158), (.76, 1.196), (1, 1.214)],
          h=lambda a, b: .020 * float(smooth(.18, .30, b) * smooth(.82, .70, b)) * (1 - .6 * a), art=art_shell(.0120, .0056, slots=[(-.66, 0, .070, .044, 4, 0), (.66, 0, .070, .044, 4, 0)], more=lambda d: d.bolts(.0170, .0062)))
    for u in (-34, -17, 0, 17, 34):                                       # and a row of scoop teeth under it
        p, x, y, n = on(C, 1.108, u, .040)
        tooth(M, p, unit(n * .45 - Z_), unit(n + Z_ * .45), .070, .034, CH)
    # flanks: overlapping ribs with the fire showing between
    for k in range(5):
        t = 1.150 + .072 * k
        plate(M, C, (t, t + .092), (80, 134), .0060 + .0010 * k, .0180, (BROWN, "shell")[k % 2], CH, mirror=True, bev=.0056, step=.032, lip=.012, T0=[(0, t + .022), (1, t)], T1=[(0, t + .100), (1, t + .076)], h=lambda a, b: .014 * (1 - a),
              art=art_dig(.0090, .0044, 0, .0050, gouges=1) if k % 2 == 0 else art_shell(.0090, .0040, songs=[dict(pts=[(-.8, 0), (0, .2), (.8, 0)], lines=4, gap=.0060, notes=6, lit=2)]))
        seam(M, C, [(t + .004, 84), (t - .004, 108), (t - .014, 130)], .0120, .0050, "light", CH, True, 10, 6)
    # belly: heavy lames over the cable
    for k in range(4):
        z, w = .972 + k * .050, 56 + 3 * k
        plate(M, B, (z, z + .070), (-w, w), .0060 + .0030 * k, .0160, (BROWN, RUST)[k % 2], LO if k < 2 else AB, bev=.0056, step=.040, lip=.012, T0=[(0, z + .020), (.36, z), (.64, z), (1, z + .020)], eb=(.5,), h=ridge(.012, .5), art=art_dig(.0090, .0044, .030, 0, cuts=[[(-.34, -1), (-.34, 1)], [(.34, -1), (.34, 1)]]))
        plate(M, B, (z - .004, z + .060), (152, 208), .0090, .0260, (DARK, GUN)[k % 2], LO if k < 2 else AB, bev=.0060, step=.036, lip=.012, h=ridge(.022, .8), art=art_dig(.0080, .0040, 0, .0056))
    for u, r in ((72, .0230), (112, .0210)):
        a, b = S["hips"].P(1.030, u) + S["hips"].N(1.030, u) * .010, C.P(1.160, u) + C.N(1.160, u) * -.020
        ram(M, a, b, r, PE, CH, .60, True, lit=u < 90)
    # back plates under the hump
    plate(M, C, (1.130, 1.440), (126, 178), .0060, .020, RUST, CH, bev=.0066, step=.046, lip=.016, mirror=True, sided=True, T0=[(0, 1.200), (.5, 1.140), (1, 1.130)], U0=[(0, 140), (.4, 126), (1, 130)],
          art=lambda d: art_dig(.0140, .0064, .032, .0064, cuts=[[(-1, .1), (0, .1), (.3, -.2), (1, -.2)]], soot=[(.4, .5, .120)], cracks=[((.7, -.3), 170, .130, .0026, 6)] if d.side > 0 else ())(d))

    # shoulder-blade radiators either side of the hump
    plate(M, C, (1.425, 1.600), (100, 164), .0040, .022, BROWN, CH, bev=.0066, step=.040, lip=.014, mirror=True, T0=[(0, 1.452), (.5, 1.428), (1, 1.440)], T1=[(0, 1.540), (.4, 1.592), (1, 1.600)], art=art_dig(.0130, .0060, .032, .0060, slots=[(-.10, 0, .110, .074, 6, 0)], gouges=1))
    for k in range(4):
        p, x, y, n = on(C, 1.462 + .030 * k, 122, .030)
        box(M, (p, x, y, n), (.120 - .010 * k, .0100, .034), GUN, CH, .0034, 1, mirror=True)


def hump(M, S):
    """Boiler, stacks and ore-dust filters on the back."""
    P, B = S["hump"], vec(0, 1, 0)
    kw = dict(bev=.0070, step=.036, lip=.014)
    M.density = .5
    grid_tube(M, [[vec(0, .150, 1.470) + vec(math.copysign(abs(math.sin(rad(a))) ** .7, math.sin(rad(a))) * .243 * w, q, math.copysign(abs(math.cos(rad(a))) ** .7, math.cos(rad(a))) * .193 * w) for a in range(0, 360, 12)] for q, w in ((-.10, 1.0), (.04, 1.0), (.12, .92), (.166, .70), (.182, .30))], DARK, CH)
    M.density = 1.0
    plate(M, P, (-58, 104), (10, 62), .0020, .022, RUST, CH, mirror=True, sided=True, U0=[(0, 14), (.5, 10), (1, 12)], U1=[(0, 44), (.30, 62), (.75, 62), (1, 46)], **slab(.018, .2, .26),
          art=lambda d: art_dig(.0150, .0066, .032, .0066, step=.030, slots=[(.05, .10, .110, .100, 7, 0)], bars=[(0, -.72, .80, .10, .0340)] if d.side < 0 else (), soot=[(.1, .72, .120)], cracks=[((-.6, -.4), 60, .100, .0024, 6)] if d.side > 0 else (), gouges=2)(d), **kw)
    for k in range(6):                                                    # keel of the hump: vertebrae
        t = -56 + 27 * k
        plate(M, P, (t, t + 24), (-12, 12), .0060, .0280, ("bronze", "deep")[k % 2], CH, bev=.0062, step=.030, lip=.010, eb=(.5,), T0=[(0, t + 6), (.5, t - 5), (1, t + 6)], T1=[(0, t + 30), (.5, t + 17), (1, t + 30)], h=ridge(.022, .8), art=art_shell(.0080, .0038))
        seam(M, P, [(t + 25, -10), (t + 21, 0), (t + 25, 10)], .0200, .0060, "light", CH, False, 9, 6)
    # stacks: two tall on the left, one stub on the right that lost a fight
    for x_, y_, z_, L, r, tilt in ((.170, .245, 1.560, .215, .040, .16), (.092, .285, 1.560, .185, .034, .06), (-.150, .275, 1.550, .120, .040, -.10)):
        a, d = vec(x_, y_, z_), unit(vec(tilt, .20, 1))
        lathe(M, [(r * 1.36, -.040), (r * 1.36, .016), (r, .026), (r, L * .56), (r * 1.14, L * .58), (r * 1.14, L * .64), (r, L * .66), (r, L - .036), (r * 1.20, L - .030), (r * 1.20, L), (r * .92, L), (r * .84, L - .016), (r * .84, L - .070), (.004, L - .074)], a, d, (GUN, DARK)[r < .036], CH, 22)
        throat(M, a + d * (L - .052), d, r * .82, CH)
        for k in range(3):
            lathe(M, [(r * 1.02, .044 + .022 * k), (r * 1.18, .047 + .022 * k), (r * 1.18, .054 + .022 * k), (r * 1.02, .057 + .022 * k)], a, d, DARK, CH, 20, caps=(False, False))
    # boiler across the small of the back
    o = vec(0, .262, 1.215)
    lathe(M, [(.004, -.232), (.050, -.226), (.082, -.206), (.092, -.176), (.092, .176), (.082, .206), (.050, .226), (.004, .232)], o, X_, BROWN, CH, 30)
    for s in (-.150, 0, .150):
        lathe(M, [(.0925, -.018), (.1010, -.014), (.1010, .014), (.0925, .018)], o + X_ * s, X_, "bronze", CH, 30, caps=(False, False))
        box(M, (o + X_ * s + vec(0, .098, 0), X_, Z_, B), (.030, .046, .020), DARK, CH, .0040, 2)
    for s in (-1, 1):
        lathe(M, [(.0925, -.0040), (.0950, -.0030), (.0950, .0030), (.0925, .0040)], o + X_ * .076 * s, X_, "light", CH, 30, wear=False, caps=(False, False))
        lathe(M, [(.030, .000), (.034, .006), (.034, .022), (.024, .028), (.012, .028), (.010, .040), (.002, .042)], o + X_ * .216 * s, X_ * s, GUN, CH, 16)
        for a, b in ((vec(.060 * s, .180, 1.280), vec(.060 * s, .286, 1.300)), (vec(.150 * s, .180, 1.150), vec(.150 * s, .276, 1.130))):
            tube(M, [a, (a + b) / 2 + vec(0, .014, .030), b], .0140, DARK, CH, 8, 8)
    # fuel lines from the boiler round the ribs into the furnace ring
    w = lambda f: {CH: 1.0}
    for k, (z0, z1, r, lit) in enumerate(((1.190, 1.214, .0230, .22), (1.236, 1.268, .0170, 0.0))):
        C = S["chest"]
        q = lambda z, u, off: C.P(z, u) + C.N(z, u) * off
        cable(M, [o + vec(.206, -.010, .024 * (k * 2 - 1)), o + vec(.262, -.040, .020 * (k * 2 - 1)), q(z0 - .030, 118, .046), q(z0 - .040, 88, .050), q(z1 - .030, 56, .058), q(z1, 40, .054), FURN + vec(.176, -.004, -.062 + .040 * k)], r, "hose", CH, 11, .0130, 1.5, mirror=True, weights=w, light=lit, gap=.0230)
        lathe(M, [(r * 1.45, -.010), (r * 1.45, .010), (r * 1.18, .015), (r * 1.04, .015)], FURN + vec(.182, .002, -.062 + .040 * k), unit(vec(1, -.25, -.1)), DARK, CH, 16, True)


# --------------------------------------------------------------- shoulders ---
def pauldrons(M, S):
    P = Ball(SH + vec(.066, -.004, .030), (.196, .186, .180), n=4.3)
    kw = dict(back=True, mirror=True)
    plate(M, P, (-48, 126), (-76, 76), .000, .020, GUN, UB, bev=.0070, step=.044, lip=.018, T0=[(0, -22), (.24, -40), (.5, -48), (.76, -40), (1, -22)], U0=[(0, -56), (.3, -76), (.8, -72), (1, -46)], U1=[(0, 56), (.3, 76), (.8, 72), (1, 46)], art=art_dig(.0150, .0068, .034, .0062, slots=[(-.55, -.55, .050, .050, 4, 0), (.55, -.55, .050, .050, 4, 0)]), **kw)
    # stacked slabs, thickest at the top, like scales of a digging bucket
    for k, (t0, t1, w, off, m) in enumerate(((-34, 22, 62, .0200, BROWN), (4, 62, 64, .0300, RUST), (48, 118, 56, .0380, RUST))):
        plate(M, P, (t0, t1), (-w, w), off, .0260, m, UB, bev=.0086, step=.036, lip=.018, sided=True, T0=[(0, t0 + 10), (.22, t0), (.78, t0), (1, t0 + 10)], T1=[(0, t1 - 6), (.22, t1), (.78, t1), (1, t1 - 6)], **slab(.016, .26, .16, -.7),
              art=lambda d, k=k: art_dig(.0150, .0070, .032, .0070, step=.028 if k else 0, songs=[dict(pts=[(-.84, .10), (-.2, -.16), (.4, .14), (.86, -.05)], lines=5, gap=.0096, notes=9, lit=3)] if k == 1 and d.side > 0 else (),
                                         bars=[(0, .0, 1.0, .46, .0420)] if k == 0 else (), soot=[(.4, .2, .110)] if (k + (d.side > 0)) % 2 else [(-.5, -.1, .080)], welds=[[(-.3, 1), (-.36, .2), (-.1, -1)]] if k == 1 and d.side < 0 else (),
                                         cracks=[((-.8, .3), -24, .180, .0030, 9)] if k == 2 and d.side > 0 else [((.8, -.2), 160, .120, .0026, 6)] if k == 1 and d.side < 0 else (), gouges=2)(d), **kw)
    for u in (-46, -23, 0, 23, 46):                                       # bucket teeth along the lower lip
        p, x, y, n = on(P, -24 - 5 * math.cos(rad(u * 1.6)), u, .034)
        tooth(M, p - y * .010, unit(n * .50 - y), unit(n + y * .50), .080, .034, UB, True)
    for s in (-1, 1):
        p, x, y, n = on(P, 88, s * 24, .064)
        for q in (-1, 1):
            box(M, (p + x * q * .024 + n * .012, x, y, n), (.016, .036, .040), DARK, UB, .0044, 1, mirror=True)
        tube(M, [p - x * .030 + n * .022, p + n * .022, p + x * .030 + n * .022], .0090, "steel", UB, 8, 3, mirror=True)
    # left shoulder only: three rock-breaker spikes
    for u, L in ((-34, .100), (0, .135), (34, .110)):
        p, x, y, n = on(P, 42, u, .050)
        e = unit(n * .7 + Z_ * .75)
        lathe(M, [(.036, -.012), (.038, .004), (.031, .014), (.026, .016)], p, n, DARK, UB, 16)
        horn(M, [(0, tuple(p - n * .006), .0230, .025, .025), (.4, tuple(p + e * L * .46), .0165, .018, .018), (1, tuple(p + e * L * 1.05 + Z_ * .012), .0012, .0016, .0016)], "steel", UB, 12, 9, sharp=1.8)


# -------------------------------------------------------------------- arms ---
def arms(M, S):
    A, V, G = S["arm"], S["upper"], S["gaunt"]
    U, E = L_UP, L_ARM
    D, F, R = S["fore"]
    plate(M, V, (.100, U - .070), (28, 152), .000, .018, RUST, UB, bev=.0062, step=.044, lip=.014, mirror=True, T1=[(0, U - .084), (.5, U - .060), (1, U - .084)], art=art_dig(.0130, .0060, .030, .0056, bars=[(0, .30, .92, .22, .0320)], gouges=1))
    plate(M, V, (.130, U - .074), (208, 332), .000, .016, DARK, UB, bev=.0056, step=.046, lip=.014, mirror=True, art=art_dig(.0120, .0056, .030, .0052, slots=[(0, 0, .056, .060, 5, 0)]))
    for u in (90, 270):
        p, x, y, n = on(A, U, u, .016)
        drum(M, p, n, .066, .030, FB, GUN, True, True)
    Eb = Ball(EL + F * -.004, (.112, .100, .092), out=tuple(-F), up=tuple(-D), side=tuple(R), n=2.8)
    plate(M, Eb, (-50, 50), (-48, 48), .000, .020, RUST, FB, bev=.0062, step=.034, lip=.012, mirror=True, U0=[(0, -28), (.4, -48), (1, -30)], U1=[(0, 28), (.4, 48), (1, 30)], eb=(.5,), h=ridge(.022, .9), art=art_dig(.0100, .0050, 0, .0058, gouges=1))
    for u in (148, 212):
        a, b = V.P(.130, u) + V.N(.130, u) * .026, G.P(U + .100, u) + G.N(U + .100, u) * .010
        ram(M, a, b, .0210, UB, FB, .58, True, side=R)
    # right forearm: a crushing block
    kw = dict(mirror="R")
    M.density = .6
    grid_tube(M, loft(G, U + .030, E - .004, 9, 28, -.006), DARK, FB, mirror="R")
    M.density = 1.0
    plate(M, G, (U + .046, E - .024), (18, 162), .000, .022, RUST, FB, bev=.0076, step=.040, lip=.016, T0=[(0, U + .080), (.5, U + .046), (1, U + .080)], art=art_dig(.0150, .0068, .032, .0066, step=.028, songs=[dict(pts=[(-.6, .7), (0, .2), (.1, -.7)], lines=5, gap=.0085, notes=8, lit=3)], soot=[(.4, -.3, .100)], cracks=[((-.8, -.4), 40, .120, .0026, 7)], gouges=2), **kw)
    plate(M, G, (U + .060, E - .024), (198, 342), .000, .020, BROWN, FB, bev=.0070, step=.044, lip=.016, art=art_dig(.0140, .0064, .032, .0062, slots=[(0, -.30, .070, .060, 5, 0)], gouges=2), **kw)
    for u0, u1 in ((-17, 17), (163, 197)):
        plate(M, G, (U + .070, E - .036), (u0, u1), -.002, .020, DARK, FB, bev=.0056, step=.044, lip=.010, art=art_dig(.0084, .0042, 0, .0056, slots=[(0, 0, .022, .120, 9, 0)]), **kw)
    plate(M, G, (E - .092, E - .030), (24, 156), .0230, .016, "bronze", FB, bev=.0056, step=.034, lip=.010, h=lambda a, b: .008 * a, art=art_shell(.0084, .0042, more=lambda d: d.bolts(.0140, .0056)), **kw)
    for k in range(4):                                                    # knuckle-duster studs down the outside
        p, x, y, n = on(G, U + .090 + .040 * k, 90, .022)
        tooth(M, p, n, D, .040 - .003 * k, .030, FB, "R")
    lathe(M, [(.086, -.036), (.106, -.030), (.106, -.012), (.096, -.006), (.096, .006), (.104, .010), (.104, .024), (.080, .030)], WR, D, DARK, FB, 32, "R")
    lathe(M, [(.0965, -.0055), (.0990, -.0040), (.0990, .0040), (.0965, .0055)], WR, D, "light", FB, 32, "R", wear=False, caps=(False, False))


def hand(M, S):
    """Right hand: a four-jawed crusher built from cast blocks."""
    kw = dict(mirror="R")
    first = len(M.wear)
    X = unit(Y_ - HAND * np.dot(Y_, HAND))
    up = -PALM_N
    o = WR + HAND * .090
    lathe(M, [(.060, -.040), (.074, -.030), (.074, -.010), (.066, -.004), (.066, .010)], WR + HAND * .040, HAND, GUN, HB, 24, "R")
    box(M, (o + HAND * .010, X, HAND, up), (.196, .160, .088), DARK, HB, .0150, 2, cuts=1, **kw)
    Fl = Flat((o + up * .042, X, HAND, up))
    plate(M, Fl, (-.074, .092), (-.092, .092), .000, .022, RUST, HB, bev=.0066, step=.034, lip=.012, U0=[(0, -.062), (.3, -.092), (1, -.092)], U1=[(0, .062), (.3, .092), (1, .092)], h=lambda a, b: .012 * a, art=art_dig(.0110, .0054, 0, .0060, cuts=[[(-.5, 1), (-.5, .1)], [(0, 1), (0, .1)], [(.5, 1), (.5, .1)]], gouges=2), **kw)
    for nm, J in grip():
        th = nm == "thumb"
        r = HK * (.0150 if th else .0132)
        if th:
            J = [J[0] + (J[0] - WR) * .18 + (p - J[0]) * 1.16 for p in J]
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            L = float(np.linalg.norm(b - a))
            want = up if not th else vec(.35, -.55, .5)
            v = unit(want - d * np.dot(want, d))
            sd = np.cross(d, v)
            bn = "DEF-%s.0%d.L" % (nm, k + 1)
            lathe(M, [(r * .74, -r * 1.06), (r * .92, -r * 1.00), (r * .92, r * 1.00), (r * .74, r * 1.06)], a, sd, GUN, bn, 12, "R")
            m = a + d * L * .53
            if k < 2:
                box(M, (m, sd, v, d), (r * 1.66, r * 1.66, L * .70), DARK, bn, .0044, 1, **kw)
                fl = Limb([(f, tuple(a + d * L * (.16 + .74 * f)), r * .90, r * .92, r * .90, 3.6) for f in (0, .5, 1)], front=tuple(v))
                plate(M, fl, (0, 1), (-70, 70), .0020, .0100, (RUST, BROWN)[k], bn, bev=.0036, step=.0260, lip=.006, h=lambda q, w: .006 * (1 - q), art=art_dig(0, .0036, 0, .0040), **kw)
            else:                                                         # each finger ends in a pick
                horn(M, [(0, tuple(a + d * L * .10), r * .86, r * .86, r * .86), (.45, tuple(a + d * L * .62), r * .74, r * .76, r * .74), (1, tuple(a + d * L * 1.36 - v * r * .5), r * .08, r * .10, r * .10)], "steel", bn, 12, 9, front=tuple(v), sharp=2.2, **kw)
            box(M, (m - v * r * .92, sd, v, d), (r * 1.26, r * .34, L * .54), "rubber", bn, .0018, 1, **kw)
    M.wear[first:] = [w * .5 for w in M.wear[first:]]


# -------------------------------------------------------------- drill-claw ---
def drill(M, S):
    """Left arm below the elbow: rotary head, a fluted bit as long as a man's leg, three claws that close round it."""
    U, E, G = L_UP, L_ARM, S["gaunt"]
    D, F, R = S["fore"]
    a0 = EL + D * .040
    L = float(np.linalg.norm(WR - a0))
    # motor housing: turned body, cooling fins, armour over the outside
    lathe(M, [(.070, -.020), (.104, .000), (.130, .030), (.130, L - .020), (.146, L - .012), (.146, L + .020), (.120, L + .034)], a0, D, DARK, FB, 36)
    for k in range(5):
        lathe(M, [(.1310, .052 + .026 * k), (.1420, .055 + .026 * k), (.1420, .065 + .026 * k), (.1310, .068 + .026 * k)], a0, D, GUN, FB, 36, caps=(False, False))
    B = Limb([(t, tuple(a0 + D * t), r, r, r, 2.0) for t, r in ((.010, .118), (.045, .143), (.12, .148), (L - .02, .148), (L + .02, .150))])
    plate(M, B, (.020, L - .006), (24, 156), .000, .026, RUST, FB, bev=.0082, step=.040, lip=.016, T0=[(0, .060), (.5, .020), (1, .060)], T1=[(0, L - .040), (.25, L - .006), (.75, L - .006), (1, L - .040)], h=lambda a, b: .016 * math.sin(math.pi * a) * math.sin(math.pi * b),
          art=art_dig(.0160, .0072, .032, .0070, step=.030, bars=[(0, .62, .80, .15, .0400)], songs=[dict(pts=[(-.7, -.5), (-.1, .05), (.7, -.2)], lines=5, gap=.0092, notes=8, lit=3)], soot=[(.5, -.5, .110)], cracks=[((.8, .2), 200, .150, .0030, 8)], gouges=3))
    plate(M, B, (.050, L - .024), (212, 328), .000, .020, BROWN, FB, bev=.0068, step=.044, lip=.014, art=art_dig(.0140, .0064, .032, .0064, slots=[(0, 0, .090, .070, 6, 0)], gouges=1))
    for u in (0, 180):                                                    # feed rams along the front and back
        p0, p1 = B.P(.036, u) + B.N(.036, u) * .022, B.P(L - .004, u) + B.N(L - .004, u) * .024
        ram(M, p0, p1, .0200, FB, HB, .62, False, side=R, lit=u == 0)
    # chuck
    c = WR
    lathe(M, [(.118, .016), (.140, .022), (.140, .034), (.158, .040), (.166, .050), (.166, .098), (.156, .110), (.136, .112), (.130, .098), (.118, .096)], c, AX, GUN, HB, 42)
    lathe(M, [(.1675, .066), (.1730, .069), (.1730, .079), (.1675, .082)], c, AX, "bronze", HB, 42, caps=(False, False))
    lathe(M, [(.1345, .102), (.1270, .108), (.1190, .102)], c, AX, "light", HB, 42, wear=False, caps=(False, False))
    for k in range(9):
        o = round_(40 * k + 20)
        box(M, (c + AX * .074 + o * .172, np.cross(AX, o), AX, o), (.030, .040, .012), DARK, HB, .0034, 1)
    # the bit: stepped core, three flutes wound round it, teeth along each
    s0, s1 = .096, .640
    rad_ = lambda s: .104 * max(0.0, 1 - (s - s0) / (s1 - s0)) ** .72 + .004
    x, y = AO, np.cross(AX, AO)
    seg, n = 24, 34
    ring = lambda s, r: [c + AX * s + (x * math.cos(2 * math.pi * j / seg) + y * math.sin(2 * math.pi * j / seg)) * r for j in range(seg)]
    M.density = 1.0
    ss = [s0 + (s1 - s0) * (i / (n - 1)) for i in range(n)]
    grid_tube(M, [ring(s, rad_(s) * .80) for s in ss], DARK, DRL)
    turns, m = 1.55, 58
    for k in range(3):
        rings, wear, seamp = [], [], []
        for i in range(m):
            f = i / (m - 1)
            s = s0 + .006 + (s1 - s0 - .010) * f
            a = 2 * math.pi * (turns * f ** .92 + k / 3)
            o = x * math.cos(a) + y * math.sin(a)
            r = rad_(s)
            slope = unit(AX * (s1 - s0) * .9 + np.cross(AX, o) * 2 * math.pi * turns * r)      # way the flute runs
            w = unit(np.cross(slope, o))
            t = max(.0025, r * .20)
            hgt = max(.004, .040 * (r / .104) ** .8) * min(1, .35 + f * 9)
            p = c + AX * s + o * r * .74
            rings.append([p - w * t * 1.5, p + o * (r * .10 + hgt * .55) - w * t * .85, p + o * (r * .26 + hgt) - w * t * .30, p + o * (r * .26 + hgt) + w * t * .20, p + o * (r * .10 + hgt * .40) + w * t * .95, p + w * t * 1.6])
            wear.append([0.0, .25, 1.0, 1.0, .25, 0.0])
            a2 = a + math.pi / 3
            seamp.append(c + AX * s + (x * math.cos(a2) + y * math.sin(a2)) * r * .81)
            if i % 7 == 4 and f < .90:
                q = p + o * (r * .26 + hgt)
                tooth(M, q - o * .012, unit(o + np.cross(AX, o) * .55), slope, .034 * (r / .104) ** .5, .020 * (r / .104) ** .5, DRL)
        grid_tube(M, rings, "steel", DRL, wear=wear)
        tube(M, seamp[2:-6], lambda f: .0052 * (1 - .6 * f), "light", DRL, 6, 44)
    horn(M, [(0, tuple(c + AX * (s1 - .040)), .0240, .0240, .0240), (.5, tuple(c + AX * (s1 - .006)), .0150, .0150, .0150), (1, tuple(c + AX * (s1 + .044)), .0010, .0012, .0012)], "bronze", DRL, 12, 7, front=tuple(AF), sharp=1.6)
    # claws
    for nm, J in fingers():
        if nm not in TINES:
            continue
        o = round_(TINES[nm])
        sd = unit(np.cross(AX, o))
        b1, b2, b3 = ("DEF-%s.0%d.L" % (nm, i) for i in (1, 2, 3))
        for s in (-1, 1):                                                 # hinge cheeks on the chuck
            box(M, (J[0] + sd * s * .040 + o * .004, sd, AX, o), (.020, .066, .060), GUN, HB, .0060, 2)
        lathe(M, [(.018, -.058), (.022, -.054), (.022, .054), (.018, .058)], J[0], sd, "steel", HB, 14)
        # arm of the claw, elbow, then the blade
        for i, bn, w0, w1, h0, h1, mat in ((0, b1, .030, .034, .034, .034, RUST), (1, b2, .034, .028, .034, .030, BROWN)):
            a, b = J[i], J[i + 1]
            d = unit(b - a)
            v = unit(o - d * np.dot(o, d))
            q = Limb([(f, tuple(a + (b - a) * f), w0 + (w1 - w0) * f, h0 + (h1 - h0) * f, h0 + (h1 - h0) * f, 3.4) for f in (-.02, .5, .98)], front=tuple(v))
            q.fixed = True
            M.density = .7
            grid_tube(M, loft(q, .02, .96, 6, 18), DARK, bn)
            M.density = 1.0
            plate(M, q, (.06, .92), (-76, 76), .000, .0150, mat, bn, bev=.0052, step=.030, lip=.010, eb=(.5,), h=lambda f, u: .012 * math.sin(math.pi * f) + .008 * (1 - abs(2 * u - 1)), art=art_dig(.0094, .0046, 0, .0052, gouges=1, cracks=[((0, .5), -80, .070, .0020, 5)] if nm == "f_index" and i == 0 else ()))
            lathe(M, [(.024, -.046), (.032, -.042), (.032, .042), (.024, .046)], b, unit(np.cross(d, v)), GUN, bn, 16)
        a, b = J[2], J[3]
        d = unit(b - a)
        v = unit(o - d * np.dot(o, d))
        horn(M, [(0, tuple(a - d * .010), .0270, .036, .036), (.30, tuple(a + d * .056 + v * .012), .0250, .040, .038), (.65, tuple(a + d * .120 + v * .006), .0180, .030, .028), (1, tuple(b + d * .042 - v * .014), .0014, .003, .003)], "steel", b3, 14, 15, front=tuple(v), sharp=1.5)
        p0 = WR + AX * .030 + o * .150
        p1 = J[0] + (J[1] - J[0]) * .62 + unit(o - unit(J[1] - J[0]) * np.dot(o, unit(J[1] - J[0]))) * .030
        ram(M, p0 + o * .030, p1 + o * .010, .0145, HB, b1, .56, False, side=sd, seg=12)


# ------------------------------------------------------------------ cannon ---
def cannon(M, S):
    """Demolition gun on the right shoulder: turret ring on the body, gun on its own bone."""
    Q = S["gun"]
    c = vec(.345, 0, 1.722)
    fw = vec(0, -1, 0)
    kw = dict(mirror="R")
    # ring and yoke belong to the torso
    lathe(M, [(.120, -.050), (.120, .000), (.110, .010), (.098, .010), (.094, .022), (.070, .026)], vec(.330, .055, 1.585), unit(vec(.10, .05, 1)), GUN, CH, 32, "R")
    lathe(M, [(.0965, .0100), (.0925, .0140), (.0885, .0100)], vec(.330, .055, 1.595), unit(vec(.10, .05, 1)), "light", CH, 32, "R", wear=False, caps=(False, False))
    for s in (-1, 1):
        box(M, (vec(.345 + s * .098, .050, 1.668), X_, Y_, Z_), (.026, .110, .150), RUST if s > 0 else DARK, CH, .0080, 2, taper=(1, .62), cuts=2, **kw)
        drum(M, vec(.345 + s * .108, .044, 1.722), X_ * s, .042, .018, CAN, GUN, "R", s > 0, 20, 6)
    # receiver
    M.density = .6
    grid_tube(M, loft(Q, -.232, .112, 10, 28, -.004), DARK, CAN, mirror="R")
    M.density = 1.1
    pk = dict(bev=.0070, step=.036, lip=.012)
    plate(M, Q, (-.215, .098), (-50, 50), .000, .020, RUST, CAN, art=art_dig(.0130, .0060, .030, .0060, cuts=[[(-1, -.35), (1, -.35)], [(-1, .45), (1, .45)]], slots=[(0, -.66, .070, .050, 5, 0)], songs=[dict(pts=[(-.6, -.18), (0, .10), (.6, .34)], lines=4, gap=.0078, notes=7, lit=3)], gouges=1), **pk, **kw)
    for u0, u1 in ((53, 127), (233, 307)):
        plate(M, Q, (-.205, .096), (u0, u1), .000, .015, BROWN, CAN, art=art_dig(.0120, .0056, .030, .0056, bars=[(0, .70, 1.0, .20, .0300)], soot=[(0, .5, .080)], gouges=1), **pk, **kw)
    # barrel: heavy sleeve, hoops, square brake with a molten throat
    lathe(M, [(.052, .090), (.060, .104), (.060, .300), (.054, .306), (.054, .470)], c, fw, DARK, CAN, 28, "R", caps=(False, False))
    for s, r, w in ((.124, .070, .020), (.176, .068, .014), (.214, .068, .014), (.292, .070, .020)):
        lathe(M, [(.0590, s - w), (r, s - w + .003), (r, s + w - .003), (.0590, s + w)], c, fw, GUN, CAN, 28, "R", caps=(False, False))
    for k in range(3):
        s = .338 + .034 * k
        lathe(M, [(.0535, s), (.0610, s + .003), (.0610, s + .012), (.0535, s + .015)], c, fw, "bronze", CAN, 28, "R", caps=(False, False))
        lathe(M, [(.0538, s + .017), (.0565, s + .019), (.0565, s + .029), (.0538, s + .031)], c, fw, "light", CAN, 28, "R", wear=False, caps=(False, False))
    lathe(M, [(.0540, .446), (.0760, .456), (.0840, .468), (.0840, .500), (.0740, .506), (.0740, .520), (.0840, .526), (.0840, .572), (.0780, .584), (.0600, .584), (.0540, .572), (.0510, .480), (.004, .474)], c, fw, GUN, CAN, 32, "R")
    throat(M, c + fw * .496, fw, .0500, CAN, "R")
    for k in range(4):
        a = rad(90 * k + 45)
        o = X_ * math.cos(a) + Z_ * math.sin(a)
        box(M, (c + fw * .549 + o * .084, unit(np.cross(fw, o)), fw, o), (.034, .050, .018), DARK, CAN, .0040, 1, **kw)
    # recoil rams on top, sight, counterweight at the breech
    for s in (-1, 1):
        o = X_ * s * .040 + Z_ * .072
        lathe(M, [(.0120, .080), (.0190, .086), (.0190, .230), (.0220, .233), (.0220, .250), (.0110, .253), (.0110, .446)], c + o, fw, DARK, CAN, 14, "R")
    box(M, (c + Z_ * .072 + fw * .454, X_, fw, Z_), (.112, .026, .034), GUN, CAN, .0050, 2, **kw)
    box(M, (c + vec(.076, .030, .070), X_, Y_, Z_), (.040, .110, .036), DARK, CAN, .0060, 2, **kw)
    lathe(M, [(.0150, .052), (.0150, .064), (.0125, .066), (.0120, .060), (.001, .062)], c + vec(.076, .030, .070), fw, "light", CAN, 16, "R", wear=False)
    lathe(M, [(.030, .200), (.056, .206), (.060, .216), (.060, .256), (.052, .264), (.022, .266), (.018, .276), (.002, .278)], c, -fw, GUN, CAN, 24, "R")
    # feed: shells climb out of the hump
    pts = [c + vec(-.050, .120, -.030), c + vec(-.110, .180, -.010), vec(.200, .270, 1.660), vec(.150, .270, 1.590)]
    cable(M, pts, .0300, "hose", CH, 12, .0150, 1.6, mirror="R", weights=lambda f: {CAN: 1 - min(1, f * 1.6), CH: min(1, f * 1.6)} if 0 < f * 1.6 < 1 else {CAN if f <= 0 else CH: 1.0}, light=.12, gap=.0240)
    M.density = 1.0


# ------------------------------------------------------------------ pelvis ---
def pelvis(M, S):
    H, Q = S["hips"], S["thigh"]
    plate(M, H, (.962, 1.048), (-94, 94), .002, .022, GUN, PE, bev=.0066, step=.046, lip=.014, art=art_dig(.0120, .0056, .032, .0056, cuts=[[(-.34, 1), (-.34, -1)], [(.34, 1), (.34, -1)]]))
    plate(M, H, (.962, 1.048), (86, 274), .002, .020, DARK, PE, bev=.0062, step=.050, lip=.014, art=art_dig(.0120, .0056, .032, .0056))
    plate(M, H, (.936, 1.066), (-20, 20), .0200, .030, "bronze", PE, bev=.0080, step=.034, lip=.014, eb=(.5,), U0=[(0, -9), (.4, -20), (1, -16)], U1=[(0, 9), (.4, 20), (1, 16)], h=ridge(.020, .8), art=art_shell(.0110, .0052, songs=[dict(pts=[(-.6, .4), (0, .1), (.6, .4)], lines=4, gap=.0066, notes=5, lit=2)], more=lambda d: d.bolts(.0160, .0060)))
    plate(M, H, (.800, .968), (-46, 46), .002, .024, RUST, PE, bev=.0070, step=.042, lip=.014, U0=[(0, -18), (.45, -36), (1, -46)], U1=[(0, 18), (.45, 36), (1, 46)], eb=(.5,), h=ridge(.022, .8), art=art_dig(.0130, .0060, .032, .0060, cuts=[[(-.4, 1), (-.25, -1)], [(.4, 1), (.25, -1)]], cracks=[((.3, .7), -110, .090, .0022, 5)], gouges=1))
    plate(M, H, (.812, .968), (136, 224), .002, .022, BROWN, PE, bev=.0066, step=.046, lip=.014, U0=[(0, 160), (.5, 144), (1, 136)], U1=[(0, 200), (.5, 216), (1, 224)], h=ridge(.018, .8), art=art_dig(.0130, .0060, .032, .0060, slots=[(0, .3, .070, .050, 5, 0)]))
    p, x, y, n = on(Q, .895, 90, .006)
    drum(M, p + vec(.006, 0, 0), unit(vec(1, 0, .10)), .086, .040, TH, GUN, True, True, 32)
    # skirts: three hanging slabs a side
    for u0, u1, z0, off, m, k in ((-58, -8, .800, .022, RUST, 0), (0, 52, .770, .030, RUST, 1), (128, 222, .800, .020, BROWN, 2)):
        plate(M, Q, (z0, .966), (u0, u1), off, .0200, m, PE, bev=.0066, step=.044, lip=.014, mirror=True, sided=True, back=True, T0=[(0, z0 + .036), (.3, z0), (.7, z0), (1, z0 + .036)], h=lambda a, b: .012 * (1 - a),
              art=lambda d, k=k: art_dig(.0130, .0060, .030, .0060, bars=[(0, -.62, 1.0, .20, .0320)] if k == 1 else (), songs=[dict(pts=[(-.6, .2), (0, .45), (.6, .2)], lines=4, gap=.0072, notes=6, lit=2)] if k == 0 and d.side > 0 else (), soot=[(.3, .1, .090)] if d.side < 0 else (), gouges=1)(d))


# -------------------------------------------------------------------- legs ---
def legs(M, S):
    L, Q, G = S["leg"], S["thigh"], S["greave"]
    plate(M, Q, (.560, .880), (-82, 134), .000, .018, GUN, TH, bev=.0064, step=.058, lip=.016, mirror=True, T0=[(0, .640), (.24, .590), (.38, .566), (.62, .574), (1, .640)], art=art_dig(.0150, .0066, .034, 0))
    plate(M, Q, (.600, .846), (-62, 64), .0170, .026, RUST, TH, bev=.0080, step=.044, lip=.018, mirror=True, sided=True, eb=(.5,), T0=[(0, .690), (.24, .636), (.36, .602), (.64, .602), (.78, .636), (1, .690)], U0=[(0, -42), (.25, -62), (1, -58)], U1=[(0, 46), (.25, 66), (1, 62)], h=lambda a, b: slab(.018, .2, .22)["h"](a, b) + .006 * max(0, 1 - abs(2 * b - 1) / .3),
          art=lambda d: art_dig(.0160, .0072, .032, .0070, step=.028, cuts=[[(-.40, 1), (-.40, -.20), (-.16, -.46), (1, -.46)]], songs=[dict(pts=[(-.70, -.70), (-.1, -.62), (.6, -.74)], lines=4, gap=.0080, notes=7, lit=2)] if d.side < 0 else (), soot=[(.42, .10, .120)] if d.side > 0 else [(-.50, .30, .090)],
                                cracks=[((-.9, .4), -40, .160, .0028, 8)] if d.side > 0 else (), gouges=2)(d))
    plate(M, Q, (.690, .800), (-34, 38), .0520, .015, BROWN, TH, bev=.0062, step=.040, lip=.012, mirror=True, sided=True, T0=[(0, .720), (.3, .690), (.7, .690), (1, .720)], U0=[(0, -20), (.4, -34), (1, -34)], U1=[(0, 24), (.4, 38), (1, 38)],
          art=lambda d: art_dig(.0100, .0050, 0, .0064, slots=[(0, 0, .084, .034, 3, 0)] if d.side > 0 else (), songs=[dict(pts=[(-.7, 0), (0, .24), (.7, 0)], lines=4, gap=.0070, notes=6, lit=3)] if d.side < 0 else (), gouges=1)(d))
    plate(M, Q, (.584, .640), (-46, 50), .0100, .016, "bronze", TH, bev=.0056, step=.040, lip=.012, mirror=True, T0=[(0, .640), (.30, .592), (.70, .592), (1, .640)], T1=[(0, .690), (.30, .634), (.70, .634), (1, .690)], art=art_shell(.0090, .0046, more=lambda d: d.bolts(.0130, .0052)))
    plate(M, Q, (.640, .860), (74, 128), .0180, .018, BROWN, TH, bev=.0062, step=.046, lip=.014, mirror=True, art=art_dig(.0120, .0056, 0, .0062, slots=[(0, .1, .064, .120, 8, 0)]))
    plate(M, Q, (.580, .834), (136, 276), -.004, .017, DARK, TH, bev=.0060, step=.058, lip=.014, mirror=True, T0=[(0, .640), (.3, .690), (.7, .690), (1, .640)], art=art_dig(.0140, .0064, .034, .0056))
    # knee: the biggest pin on the machine
    kx = .115 + stance(.505)
    kc = vec(kx, .000, .505)
    lathe(M, [(.070, -.150), (.084, -.144), (.084, .144), (.070, .150)], kc, X_, DARK, SHN, 26, True)
    for s in (-1, 1):
        drum(M, kc + X_ * s * .140, X_ * s, .086, .034, SHN, GUN, True, s > 0, 30)
    Kn = Ball(vec(kx, -.004, .520), (.150, .134, .132), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=3.1)
    plate(M, Kn, (-60, 56), (-62, 62), .000, .020, GUN, SHN, bev=.0068, step=.044, lip=.014, mirror=True, back=True, U0=[(0, -36), (.3, -58), (.65, -62), (1, -36)], U1=[(0, 36), (.3, 58), (.65, 62), (1, 36)], art=art_dig(.0130, .0062, .030, 0))
    plate(M, Kn, (-48, 50), (-42, 42), .0200, .026, RUST, SHN, bev=.0078, step=.034, lip=.014, mirror=True, eb=(.5,), U0=[(0, -14), (.34, -36), (.72, -42), (1, -26)], U1=[(0, 14), (.34, 36), (.72, 42), (1, 26)], h=lambda a, b: .030 * (1 - abs(2 * b - 1)) * math.sin(math.pi * (.14 + .78 * a)), art=art_dig(.0120, .0058, 0, .0064, bars=[(0, -.46, 1.0, .30, .0340)], gouges=2))
    for u in (-26, 26):                                                    # horned kneecap
        p, x, y, n = on(Kn, 44, u, .036)
        tooth(M, p, unit(n * .5 + Z_), unit(n - Z_ * .5), .070, .036, SHN, True)
    # piston shins: a central ram thick as a tree, two outriders, a guard hung in front
    c = lambda z, x=0.0, y=0.0: vec(.122 + stance(z) + x, .010 + y, z)
    top, bot = c(.440), c(.112)
    d = unit(bot - top)
    lathe(M, [(.060, -.030), (.086, -.020), (.086, .150), (.096, .154), (.096, .182), (.070, .190), (.058, .188)], top, d, DARK, SHN, 30, True)
    lathe(M, [(.0865, .060), (.0915, .063), (.0915, .074), (.0865, .077)], top, d, "light", SHN, 30, True, wear=False, caps=(False, False))
    lathe(M, [(.0560, .150), (.0560, .336)], top, d, "steel", SHN, 26, True, caps=(False, False))
    for x_ in (-.112, .112):
        ram(M, c(.470, x_, .030), c(.118, x_ * .82, .030), .0300, SHN, FT, .60, True, side=X_, lit=x_ > 0)
    for x_ in (-.060, .060):                                              # calf rams from the thigh
        ram(M, Q.P(.700, 180) + vec(x_, .030, 0), c(.230, x_, .120), .0240, TH, SHN, .58, True, side=X_)
    shin_cuffs(M, S)
    shin_keel(M, S)
    plate(M, c_plate(c, .115), (.190, .330), (-60, 60), .000, .022, BROWN, SHN, bev=.0066, step=.044, lip=.014, mirror=True, art=art_dig(.0120, .0056, .030, .0056, slots=[(0, 0, .080, .070, 6, 0)]))
    plate(M, G, (.200, .478), (-60, 60), .000, .020, GUN, SHN, bev=.0066, step=.058, lip=.016, mirror=True, back=True, T0=[(0, .330), (.30, .232), (.70, .232), (1, .330)], T1=[(0, .420), (.28, .440), (.40, .468), (.60, .468), (.72, .440), (1, .420)], art=art_dig(.0150, .0066, .034, 0))
    plate(M, G, (.178, .462), (-50, 50), .0180, .028, RUST, SHN, bev=.0086, step=.046, lip=.018, mirror=True, sided=True, eb=(.5,), T0=[(0, .350), (.22, .262), (.5, .172), (.78, .262), (1, .350)], T1=[(0, .420), (.22, .456), (.78, .456), (1, .420)], h=lambda a, b: slab(.014, .2, .2)["h"](a, b) + .016 * max(0, 1 - abs(2 * b - 1) / .34),
          art=lambda d: art_dig(.0165, .0074, .032, .0074, step=.030, bars=[(0, -.70, 1.0, .15, .0400)], cuts=[[(-1, .52), (-.4, .52), (-.25, .40), (.25, .40), (.4, .52), (1, .52)]], songs=[dict(pts=[(-.6, .0), (0, .22), (.6, .0)], lines=5, gap=.0090, notes=8, lit=3)] if d.side > 0 else (), soot=[(.4, .3, .120)] if d.side > 0 else [(-.3, -.2, .100)],
                                welds=[[(-1, .15), (-.4, .22), (-.1, -.10)]] if d.side < 0 else (), cracks=[((.9, .1), 190, .140, .0028, 7)] if d.side < 0 else [((-.8, -.3), 50, .090, .0022, 5)], gouges=3)(d))


def shin_keel(M, S):
    """Plough blade down the front of each shin."""
    G = S["greave"]
    plate(M, G, (.205, .438), (-26, 26), .0500, .020, BROWN, SHN, bev=.0066, step=.036, lip=.012, mirror=True, sided=True, eb=(.5,), T0=[(0, .300), (.5, .205), (1, .300)], T1=[(0, .418), (.3, .438), (.7, .438), (1, .418)], h=ridge(.020, .7),
          art=lambda d: art_dig(.0100, .0052, 0, .0064, slots=[(-.42, .40, .030, .050, 4, 0), (.42, .40, .030, .050, 4, 0)], gouges=2)(d))


def shin_cuffs(M, S):
    """Bronze clamps that tie the guard and the outriders to the column."""
    for z, w in ((.408, .150), (.262, .138)):
        c = vec(.122 + stance(z), .022, z)
        box(M, (c, X_, Y_, Z_), (w * 2, .074, .040), "bronze", SHN, .0080, 2, cuts=2, mirror=True)
        for s in (-1, 1):
            lathe(M, [(.030, -.026), (.036, -.022), (.036, .022), (.030, .026)], c + vec(s * .112, .008, 0), Z_, GUN, SHN, 18, True)


def c_plate(c, r):
    """Curved panel behind the shin column."""
    return Limb([(z, tuple(c(z)), r, r, r, 2.4) for z in (.18, .26, .34)], front=(0, 1, 0))


def feet(M, S):
    """Three splayed digging claws and a spur behind."""
    F_ = S["foot"]
    M.density = .6
    grid_tube(M, loft(F_, -.146, .132, 14, 26), DARK, FT, mirror=True)
    M.density = 1.0
    plate(M, F_, (-.060, .092), (-74, 74), .002, .022, RUST, FT, bev=.0070, step=.036, lip=.014, mirror=True, sided=True, T0=[(0, -.030), (.3, -.060), (.7, -.060), (1, -.030)], T1=[(0, .070), (.3, .098), (.7, .098), (1, .070)], h=ridge(.012, .6), art=lambda d: art_dig(.0125, .0060, .030, .0062, bars=[(0, .60, 1.0, .22, .0320)], soot=[(.3, 0, .070)] if d.side > 0 else (), gouges=2)(d))
    plate(M, F_, (-.140, -.040), (-116, 116), .000, .018, GUN, FT, bev=.0060, step=.040, lip=.012, mirror=True, T0=[(0, -.118), (.5, -.140), (1, -.118)], art=art_dig(.0110, .0054, .030, .0056))
    for s in (-1, 1):                                                      # skid plates down the sides
        plate(M, F_, (-.080, .108), tuple(sorted((s * 80, s * 122))), .0030, .018, BROWN, FT, bev=.0060, step=.040, lip=.012, mirror=True, art=art_dig(.0100, .0050, 0, .0060, gouges=1))
    a = vec(.126 + stance(.12), .012, .122)
    lathe(M, [(.056, -.112), (.068, -.106), (.068, .106), (.056, .112)], a, X_, DARK, FT, 24, True)
    for s in (-1, 1):
        drum(M, a + X_ * s * .104, X_ * s, .062, .024, FT, GUN, True, s > 0, 24, 6)
    for phi, L, w in ((-27, .205, .036), (0, .240, .042), (27, .205, .036)):
        e = vec(math.sin(rad(phi)), -math.cos(rad(phi)), 0)
        sd = vec(math.cos(rad(phi)), math.sin(rad(phi)), 0)
        q = vec(FX, -.040, .062) + e * .080 + vec(phi / 27 * .026, 0, 0)
        lathe(M, [(.030, -w * 1.10), (.038, -w * 1.04), (.038, w * 1.04), (.030, w * 1.10)], q, sd, GUN, TO, 18, True)
        T = Limb([(0, tuple(q + e * .012), w, .040, .040, 3.2), (.5, tuple(q + e * L * .30 + Z_ * .008), w * 1.04, .044, .046, 3.4), (1, tuple(q + e * L * .60 - Z_ * .004), w * .84, .034, .046, 3.0)], front=(0, 0, 1))
        T.fixed = True
        M.density = .7
        grid_tube(M, loft(T, .0, .98, 7, 18), DARK, TO, mirror=True)
        M.density = 1.0
        plate(M, T, (.10, .94), (-88, 88), .000, .0160, (BROWN, RUST)[phi == 0], TO, bev=.0056, step=.034, lip=.010, mirror=True, eb=(.5,), h=lambda f, u: .010 * (1 - abs(2 * u - 1)) + .008 * math.sin(math.pi * f), art=art_dig(.0096, .0048, 0, .0056, gouges=1))
        horn(M, [(0, tuple(q + e * L * .48 + Z_ * .004), w * .74, .034, .038), (.35, tuple(q + e * L * .82 + Z_ * .010), w * .66, .034, .034), (.72, tuple(q + e * L * 1.10 - Z_ * .016), w * .40, .024, .022), (1, tuple(q + e * L * 1.26 - Z_ * .056), .0016, .003, .003)], "steel", TO, 14, 15, True, front=(0, 0, 1), sharp=1.5)
    q = vec(FX, .120, .070)
    lathe(M, [(.028, -.044), (.034, -.040), (.034, .040), (.028, .044)], q, X_, GUN, FT, 16, True)
    horn(M, [(0, tuple(q - vec(0, .010, 0)), .030, .034, .036), (.4, tuple(q + vec(0, .056, .006)), .026, .030, .032), (.75, tuple(q + vec(0, .102, -.024)), .016, .020, .020), (1, tuple(q + vec(0, .126, -.066)), .0014, .003, .003)], "steel", FT, 14, 13, True, front=(0, 0, 1), sharp=1.5)


# ----------------------------------------------------------------- colours ---
FIRE = (.50, .042, .004)
COLOSSUS_COLOURS = dict(
    paint=((.168, .070, .025), (.092, .037, .015)), second=((.034, .026, .022), (.020, .016, .014)), third=((.200, .110, .030), (.120, .066, .020)), shine=((.42, .36, .29), (.27, .23, .19)), mark=(.40, .28, .16), mark2=(.40, .28, .16),
    accent=((.400, .150, .022), (.270, .092, .015)), steel=((.080, .066, .054), (.150, .128, .106)), dark=((.025, .021, .018), (.052, .044, .037)),
    primer=(.170, .046, .016), chip=((.080, .070, .062), (.32, .28, .235)), wear=.085, burnt=True, streak=(.75, (.105, .046, .018)), grime=1.20, dust=.85, aged=(.215, .140, .080),
    glow=FIRE, visor=((.030, .0070, .0004), (1.0, .40, .06), (.42, .10, .010)))


def colossus_materials():
    M = soldier_materials(**COLOSSUS_COLOURS)
    keep = {k: M[k] for k in ("enamel", "gun", "dark", "blue", "rubber", "leather")}
    keep.update(cyber_materials(shell=((.070, .034, .017), (.150, .078, .038)), deep=((.018, .013, .010), (.044, .033, .025)), steel=((.120, .108, .094), (.255, .232, .204)), bronze=((.230, .118, .036), (.450, .255, .090)), shine=(.60, .48, .34), oil=(.050, .030, .045),
                                burnt=(.036, .015, .006), dust=(.215, .145, .086), dusty=.80, cable=((.0085, .0076, .0070), (.024, .020, .017), (.080, .070, .060)), glow=FIRE, core=(1.0, .25, .028)))
    return keep


def build_colossus():
    new_scene("Colossus")
    CANVASES.res = float(os.environ.get("KIT_RES", 2400))               # finer sculpting to suit 4K textures
    CANVASES.reset()
    mats = colossus_materials()
    S = surfaces()
    inner = [(S["torso"], .870, 1.68, -.020, 46, False), (S["leg"], .950, .400, -.022, 24, True), (S["arm"], -.040, L_UP + .100, -.018, 20, True)]
    sinew, sinew_hi = cable_body(muscles(S), inner, mats, voxel=.0270)
    X, A, W, Y = Mesh(), Mesh(), Mesh(), Mesh()
    head(X, S)
    furnace(X, S)
    torso_armour(X, S)
    hump(X, S)
    pauldrons(A, S)
    arms(A, S)
    hand(A, S)
    drill(W, S)
    cannon(W, S)
    pelvis(Y, S)
    legs(Y, S)
    feet(Y, S)
    up, ar, we, lo = X.build("Torso", mats), A.build("Arms", mats), W.build("Weapons", mats), Y.build("Lower", mats)
    log("armour modelled")
    sets = {"colossus_torso": [(up["hard"], None)], "colossus_arms": [(ar["hard"], None), (we["hard"], None)], "colossus_lower": [(lo["hard"], None)],
            "colossus_cable": [(sinew, sinew_hi)] + [(q["soft"], None) for q in (up, ar, we, lo) if "soft" in q]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    assert all(o in every for q in (up, ar, we, lo) for o in q.values()), "a part was left out of the texture sets"
    CANVASES.finish(every, mats.values())
    leg = lambda *p: tuple((x + stance(z), y, z) for x, y, z in p)
    fit = {"spine": ((0, .012, .94), (0, .004, 1.04)), "spine.001": ((0, .004, 1.04), (0, -.004, 1.15)), "spine.002": ((0, -.004, 1.15), (0, .000, 1.27)), "spine.003": ((0, .000, 1.27), (0, -.010, 1.52)),
           "spine.004": ((0, -.010, 1.52), (0, -.030, 1.555)), "spine.005": ((0, -.030, 1.555), (0, -.055, 1.590)), "spine.006": ((0, -.055, 1.590), (0, -.080, 1.80)), "pelvis_L": ((0, .012, .94), (.14, -.02, 1.03)),
           "shoulder_L": ((.040, -.010, 1.440), (.350, .010, 1.445)), "thigh_L": leg((.096, .000, .905), (.115, -.004, .505)), "shin_L": leg((.115, -.004, .505), (.126, .012, .122)),
           "foot_L": ((.126 + stance(.122), .012, .122), (FX, -.110, .058)), "toe_L": ((FX, -.110, .058), (FX, -.280, .040)), "heel.02_L": ((FX - .070, .120, 0), (FX + .070, .120, 0))}
    J = soldier_joints(**fit)
    flip = lambda p: vec(-1, 1, 1) * np.asarray(p, float)
    for nm, q in grip():
        if nm == "thumb":
            q = [q[0] + (q[0] - WR) * .18 + (p - q[0]) * 1.16 for p in q]
        for k in range(3):
            J["%s.0%d.R" % (nm, k + 1)] = (flip(q[k]), flip(q[k + 1]))
        i = ("f_index", "f_middle", "f_ring", "f_pinky", "thumb").index(nm)
        if i < 4:
            J["palm.0%d.R" % (i + 1)] = (flip(WR + (HAND * .022 + Y_ * (-.018 + .012 * i)) * HK), flip(q[0]))
    extra = [("cannon", "spine.003", (-.345, .044, 1.722), (-.345, -.250, 1.722)), ("drill.L", "hand.L", tuple(WR + AX * .10), tuple(WR + AX * .40))]
    joints, extra = scale_up(every, J, extra, SIZE)
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Colossus", joints, extra)
    skin_suit(sinew, rig)
    return dict(rig=rig, sets=sets, mats=mats, cull=("none",), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_colossus(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
