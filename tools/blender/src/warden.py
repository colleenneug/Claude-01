# ============================================================================
#  WARDEN FRAME  (id: warden)   station security robot, 2.5 m, A-pose
#  Built by people to guard corridors. The shipmind moved in and kept the badge:
#  old steel and hazard paint outside, living cable and amber light within.
# ============================================================================
ID = "warden"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = 1.425                                  # modelling size -> real size
CH, AB, LO, HD, NK, PE = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-spine.006", "DEF-spine.005", "DEF-spine"
UB, FB, HB = "DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"
TH, SHN, FT, TO = "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
HULL, GUN, DARK, BLACK, HAZ = "enamel", "gun", "dark", "blue", "third"
FONT.update({"J": "01 10 30 41 46", "Q": "10 30 41 45 36 16 05 01 10|22 40", "W": "06 10 23 30 46", "Z": "06 46 00 40"})

set_arm(vec(.300, .010, 1.452), vec(.462, .034, 1.196), vec(.604, -.020, .988), vec(.50, -.10, -.86), 1.50)
flipu = lambda pts: [(a, -u) for a, u in pts]
ridge = lambda hgt, w=.5: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1) / w))


def stance(z):
    """How far each leg stands outside a normal stance."""
    return .046 + .034 * float(smooth(.95, .10, z))


DXF, FOOT_L = stance(0.0), 1.26


def surfaces():
    s = body_surfaces(1.10, stance)
    row = lambda rows: Limb([(z, (0, y, z), a, b, c, n) for z, y, a, b, c, n in rows])
    s["torso"] = row([(.885, .010, .100, .080, .090, 2.2), (.94, .010, .140, .100, .112, 2.4), (1.00, .006, .142, .104, .110, 2.4), (1.07, .002, .126, .098, .100, 2.3), (1.14, .000, .138, .106, .106, 2.3),
                      (1.24, .002, .180, .130, .125, 2.4), (1.34, .004, .205, .140, .132, 2.5), (1.44, .008, .205, .124, .126, 2.4), (1.50, .012, .150, .096, .106, 2.2), (1.545, .012, .092, .082, .086, 2.0),
                      (1.60, .008, .078, .078, .080, 2.0), (1.66, .004, .072, .072, .076, 2.0)])
    s["chest"] = row([(1.130, -.008, .172, .148, .138, 3.0), (1.20, -.014, .218, .198, .168, 3.4), (1.29, -.014, .258, .226, .188, 3.7), (1.38, -.008, .278, .224, .196, 3.8), (1.46, .000, .272, .196, .190, 3.6),
                      (1.525, .008, .226, .150, .162, 3.0), (1.570, .012, .160, .112, .128, 2.6)])
    s["belly"] = row([(.990, .004, .152, .124, .128, 2.8), (1.07, .000, .140, .118, .116, 2.7), (1.14, -.004, .156, .130, .122, 2.8), (1.21, -.008, .196, .160, .140, 3.0)])
    s["collar"] = row([(1.470, .004, .214, .172, .172, 2.9), (1.530, .002, .184, .162, .164, 2.8), (1.590, .002, .176, .164, .166, 2.8), (1.660, .004, .180, .172, .176, 2.8)])
    s["hips"] = row([(.820, .004, .060, .072, .074, 2.6), (.875, .004, .112, .104, .108, 3.0), (.935, .004, .148, .130, .134, 3.2), (1.000, .004, .160, .134, .138, 3.3), (1.055, .004, .150, .122, .126, 3.0)])
    leg = lambda rows: Limb([(z, (x + stance(z), y, z), a, b, c, n) for z, x, y, a, b, c, n in rows])
    s["thigh"] = leg([(.540, .114, .000, .080, .088, .082, 3.0), (.60, .113, -.004, .096, .104, .096, 3.2), (.70, .110, -.006, .110, .118, .110, 3.4), (.80, .107, -.006, .117, .124, .118, 3.4),
                      (.88, .102, -.004, .114, .120, .120, 3.2), (.95, .096, .002, .104, .110, .114, 2.8)])
    s["greave"] = leg([(.095, .126, .008, .080, .088, .084, 3.2), (.17, .125, .008, .092, .100, .098, 3.6), (.27, .123, .008, .104, .114, .112, 3.8), (.37, .120, .006, .108, .120, .114, 3.8),
                       (.45, .118, .002, .100, .114, .102, 3.6), (.50, .116, .000, .088, .102, .088, 3.2)])
    arm = lambda rows: Limb([(t, arm_c(t), a, b, c, n) for t, a, b, c, n in rows])
    s["upper"] = arm([(.030, .078, .080, .078, 2.8), (.10, .080, .082, .080, 3.0), (.18, .076, .078, .076, 3.0), (L_UP - .02, .064, .066, .064, 2.8)])
    s["gaunt"] = arm([(L_UP + .015, .066, .068, .066, 2.8), (L_UP + .065, .088, .089, .086, 3.2), (L_UP + .13, .091, .092, .089, 3.4), (L_UP + .20, .079, .082, .079, 3.2), (L_ARM - .005, .064, .068, .065, 3.0)])
    s["foot"], s["ank"] = foot_surfaces(1.72, 1.55, DXF, FOOT_L)
    s["head"] = row([(1.538, -.010, .068, .086, .080, 2.8), (1.562, -.014, .094, .118, .098, 3.2), (1.598, -.014, .113, .136, .110, 3.7), (1.645, -.012, .122, .142, .118, 4.0), (1.682, -.008, .118, .132, .118, 3.9),
                     (1.704, -.004, .102, .110, .108, 3.6), (1.716, .000, .072, .076, .080, 3.0), (1.720, .000, .012, .012, .012, 2.2)])
    s["dome"] = Ray(s["head"], (0, .000, 1.622))
    q, D, F, R = s["gaunt"].frame(L_UP + .13)
    s["fore"] = (D, F, R)
    # the riot shield bends round the forearm; the cannon housing is a square tube beside it
    s["shield"] = Limb([(t, tuple(EL + D * t + R * (.158 - .460)), .460, .460, .460, 2.0) for t in (-.14, .10, .32, .56)])
    n = unit(R * .92 + F * .40)
    s["gun_axis"] = (EL + n * .158, D, n, np.cross(D, n))
    s["recv"] = Limb([(t, tuple(EL + n * .158 + D * t), a, a, a, 4.4) for t, a in ((-.060, .050), (-.044, .062), (.050, .066), (.140, .064), (.172, .054))], front=tuple(n))
    s["sleeve"] = Limb([(t, tuple(EL + n * .158 + D * t), .047, .047, .047, 2.0) for t in (.150, .25, .37)], front=tuple(n))
    return s


# ---------------------------------------------------------------- artwork ---
def faded(d, name, keep=.62):
    """Old stencil paint: rubbed away in patches, thinner where hands and doors touched it."""
    if name not in d.m:
        return
    g, n = d.rng.uniform, np.zeros_like(d.x)
    for f, k in ((38, 1.0), (85, .7), (190, .5), (420, .32)):
        a, b = g(0, 6.28), g(0, 6.28)
        n += k * np.sin(f * (d.x * math.cos(a) + d.y * math.sin(a)) + b + 1.7 * np.sin(f * .6 * (d.y * math.cos(a) - d.x * math.sin(a)) + a))
    d.m[name] = (d.m[name] * np.clip((n / 1.5 + keep) * 2.2, .10, 1)).astype(np.float32)


def art_steel(line=.0115, trim=.0052, rivet=.023, bolts=.0046, hazard=(), extra=None, soot=(), welds=(), cracks=(), step=0.0, age=1.0, **k):
    """Station plate: thick border, rivets, welds, hazard paint, sixty years of dents. Cracks glow."""
    base = art_jog(line, trim, 0, rivet=0, **k)

    def art(d):
        base(d)
        W, H = d.w / 2, d.t / 2
        if step and d.r > step + .004:
            d.raise_(step - d.rim, .0022, .0030)
        if rivet:
            i = (line or trim) + .0060
            q = np.hypot((((d.arc / rivet) % 1.0) - .5) * rivet, d.rim - i)
            d.sink(q - .0040, .0005, .0010)
            d.h += (.0017 * np.sqrt(np.clip(1 - (q / .0030) ** 2, 0, 1))).astype(np.float32)
            d.paint("trim", q - .0024, .55, .0010)
        for cx, cy, w, h, pitch in hazard:
            b = np.maximum(d.box(cx * W, cy * H, w * d.w, h * d.t), (line or trim) + .0020 - d.rim)
            d.stripes(b, pitch, "accent")
        if extra:
            extra(d)
        faded(d, "accent")
        faded(d, "decal", 1.40)
        if bolts:
            d.bolts((line or trim) + .0062, bolts)
        for w in welds:
            d.weld([(x * W, y * H) for x, y in w], .0034, .013)
        for cx, cy, r in soot:
            d.scorch(cx * W, cy * H, r)
        for c in cracks:
            crack(d, *c)
        d.dents(6, (.004, .013), .0007)
        d.scrapes(min(9, int(d.w * d.t * 150)))
        d.aged(age)
    return art


def fade_text(*rows):
    """rows: (text, x, y, height, turn) in plate fractions"""
    return lambda d: [d.text(s, x * d.w / 2, y * d.t / 2, h, r) for s, x, y, h, r in rows]


# ------------------------------------------------------------ machine parts ---
def ram(M, a, b, r, ba, bb, split=.56, mirror=True, side=None, lit=False):
    """Hydraulic ram. The barrel follows one bone; the rod stays tied to the other, so it slides when the joint moves."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    d, e = unit(b - a), L * split
    sd = unit(np.cross(d, vec(0, 1, 0)) if side is None else side)
    lathe(M, [(r * .72, .000), (r, .004), (r, e * .22), (r * 1.13, e * .24), (r * 1.13, e * .30), (r, e * .32), (r, e - .014), (r * 1.25, e - .012), (r * 1.25, e - .001), (r * .62, e + .003)], a, d, DARK, ba, 14, mirror)
    if lit:
        lathe(M, [(r * 1.04, e * .50), (r * 1.10, e * .51), (r * 1.10, e * .55), (r * 1.04, e * .56)], a, d, "light", ba, 14, mirror, wear=False, caps=(False, False))
    tube(M, [a + d * (e - .030), a + d * (e + (L - e) * .5), b], r * .54, "steel", ba, 10, 3, mirror=mirror, weights=lambda f: {ba: 1 - f, bb: f} if 0 < f < 1 else {ba if f <= 0 else bb: 1.0}, caps=(False, False))
    for p, bn in ((a, ba), (b, bb)):
        lathe(M, [(r * .55, -r * 1.55), (r * 1.10, -r * 1.35), (r * 1.10, r * 1.35), (r * .55, r * 1.55)], p, sd, GUN, bn, 12, mirror)


def drum(M, p, n, r, h, bone, mat=GUN, mirror=True, lit=False, seg=18):
    """Joint housing: stepped cover, bolt circle, grease cap."""
    x = unit(np.cross(n, vec(0, 0, 1) if abs(n[2]) < .9 else vec(0, 1, 0)))
    y = np.cross(n, x)
    lathe(M, [(r, -.004), (r, h * .55), (r * .88, h * .82), (r * .60, h * .82), (r * .56, h * .62), (r * .44, h * .62), (r * .40, h * 1.15), (r * .12, h * 1.22)], p, n, mat, bone, seg, mirror)
    if lit:
        lathe(M, [(r * .555, h * .66), (r * .50, h * .70), (r * .445, h * .66)], p, n, "light", bone, seg, mirror, wear=False, caps=(False, False))
    for k in range(6):
        a = rad(60 * k + 20)
        lathe(M, [(r * .085, h * .70), (r * .085, h * 1.02), (r * .05, h * 1.08)], p + (x * math.cos(a) + y * math.sin(a)) * r * .74, n, DARK, bone, 6, mirror, wear=False, caps=(False, True))


def lug(M, p, x, y, n, w, bone, mirror=True, mat=DARK):
    """Lifting eye."""
    for s in (-1, 1):
        box(M, (p + x * s * w * .42 + n * .008, x, y, n), (.010, .024, .026), mat, bone, .0028, 1, mirror=mirror)
    tube(M, [p - x * w * .44 + n * .016, p + n * .016, p + x * w * .44 + n * .016], .0058, "steel", bone, 8, 3, mirror=mirror)


def lamp(M, p, n, r, h, bone, mirror=False):
    """Caged warning lamp."""
    x = unit(np.cross(n, vec(0, 1, 0)))
    y = np.cross(n, x)
    lathe(M, [(r * 1.35, -.004), (r * 1.35, .006), (r * 1.10, .010), (r * 1.02, .010)], p, n, DARK, bone, 18, mirror)
    lathe(M, [(r * .86, .008), (r * .86, h * .72), (r * .62, h * .92), (r * .10, h)], p, n, "light", bone, 16, mirror, wear=False)
    for k in range(4):
        a = rad(90 * k + 45)
        o = x * math.cos(a) + y * math.sin(a)
        tube(M, [p + o * r * 1.14 + n * .004, p + o * r * 1.12 + n * h * .80, p + o * r * .62 + n * h * 1.12, p + n * h * 1.16], .0030, GUN, bone, 6, 8, mirror=mirror)


# ------------------------------------------------------------------- cable ---
def muscles(S):
    A, L, T = S["arm"], S["leg"], S["torso"]
    m = []
    add = lambda path, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: m.append((path, r if callable(r) else belly(r, ends, peak), n, tw, lit))
    on_ = lambda s, tus, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: add(along(s, tus, r if callable(r) else belly(r, ends, peak)), r, n, tw, lit, ends, peak)
    for k, u in enumerate((0, 48, 92, 138, 182, 228, 270, 315)):
        on_(A, [(-.030, u), (.12, u + 6), (L_UP - .015, u)], .031, 9, .12 * (-1) ** k, .6 * (k % 3 == 0))
        on_(A, [(L_UP - .070, u), (L_UP + .010, u + 10), (L_UP + .100, u)], .027, 8, .16, .7 * (k % 3 == 1), .55)
    for k, u in enumerate(range(0, 360, 45)):
        on_(L, [(.95, u), (.76, u + 5), (.57, u)], .038, 10, .12 * (-1) ** k, .5 * (k % 3 == 0))
        on_(L, [(.27, u), (.17, u + 14), (.075, u)], .023, 8, .20, .7 * (k % 3 == 1), .6)
    for k, u in enumerate((110, 145, 180, 215, 250)):
        on_(L, [(.615, u), (.505, u), (.385, u)], .030, 9, .14, .6 * (k % 2), .5)
    for k, u in enumerate((9, 27, 46, 66, 88, 110, 132, 152, 171)):
        on_(T, [(1.285, u), (1.12, u + (5 if k % 2 else -4)), (.950, u)], .030, 9, .08 * (-1) ** k, .8 * (k % 2 == 0), .7, .6)
    for k in range(4):
        on_(T, [(1.190 - .040 * k, 118), (1.130 - .040 * k, 84), (1.060 - .036 * k, 48)], .0190, 8, .10, .5, .6)
    for k, u in enumerate((14, 44, 76, 108, 140, 168)):
        on_(T, [(1.655, u), (1.585, u + 6), (1.505, u)], .0245, 8, .2, .7 * (k % 2), .8)
    add([vec(.060, .070, 1.000), vec(.118, .080, .930), vec(.156, .034, .850)], .040, 11, .1)
    add([vec(.098, .030, 1.040), vec(.160, .014, .965), vec(.176, -.002, .890)], .036, 10, .1)
    add([vec(.060, -.060, 1.010), vec(.112, -.072, .940), vec(.136, -.058, .850)], .036, 10, .1)
    return m


# -------------------------------------------------------------------- head ---
def head(M, S):
    H, D = S["head"], S["dome"]
    M.density = .60
    grid_tube(M, loft(H, 1.540, 1.718, 14, 28, -.012), DARK, HD)
    M.density = 1.55

    def lens(d):
        """One wide eye: scan lines behind thick amber glass, with a hot spot that hunts from side to side."""
        half = d.t / 2
        v = d.y / half
        g = .020 + .050 * np.exp(-(v / .70) ** 2) + .15 * np.exp(-(v / .12) ** 2)
        g += .95 * np.exp(-((d.x - .056) / .0130) ** 2 - (v / .46) ** 2) + .16 * np.exp(-((d.x - .056) / .046) ** 2 - (v / .6) ** 2)
        g *= .84 + .16 * np.sin(d.y / .00058)
        for x in np.arange(-.21, .22, .030):                            # glass is held in short panes
            g *= 1 - .75 * np.exp(-((d.x - x) / .0010) ** 2)
        d._mask("glow", np.clip(g, 0, 1) * np.clip(d.rim / .0022, 0, 1))
    plate(M, H, (1.624, 1.664), (-82, 82), -.0095, .003, "visor", HD, bev=.0009, step=.018, lip=.002, art=lens)
    # jaw: a shut gate with a speaker slot; brow: one beam that throws a shadow over the eye
    plate(M, H, (1.546, 1.626), (-88, 88), .001, .017, GUN, HD, bev=.0046, step=.018, lip=.010, T0=[(0, 1.566), (.26, 1.556), (.38, 1.546), (.62, 1.546), (.74, 1.556), (1, 1.566)], T1=[(0, 1.622), (.32, 1.622), (.38, 1.616), (.62, 1.616), (.68, 1.622), (1, 1.622)],
          eb=(.34, .38, .62, .66), h=lambda a, b: .012 * float(smooth(.33, .385, b) * smooth(.67, .615, b)), art=art_steel(.0078, .0036, 0, .0034, slots=[(0, -.06, .052, .036, 5, 0)], cuts=[[(-.36, 1), (-.36, -1)], [(.36, 1), (.36, -1)]], welds=[[(-.62, 1), (-.58, -1)]]))
    plate(M, H, (1.662, 1.704), (-100, 100), .003, .024, HULL, HD, bev=.0056, step=.0135, lip=.010, T0=[(0, 1.668), (.24, 1.664), (.32, 1.658), (.68, 1.658), (.76, 1.664), (1, 1.668)], T1=[(0, 1.692), (.22, 1.700), (.78, 1.700), (1, 1.692)],
          h=lambda a, b: .010 * (1 - a) * float(smooth(.16, .28, b) * smooth(.84, .72, b)), art=art_steel(.0074, .0036, 0, .0036, hazard=[(-.74, 0, .13, 1.0, .0130), (.74, 0, .13, 1.0, .0130)], cracks=[((-.22, .9), -58, .044, .0014, 4)], extra=fade_text(("WF-07", .37, .04, .0088, 0))))
    for u0, u1 in ((72, 106),):                                          # cheek blocks close the ends of the slot
        plate(M, H, (1.590, 1.690), (u0, u1), .006, .020, DARK, HD, bev=.0046, step=.024, lip=.008, mirror=True, T0=[(0, 1.606), (.4, 1.592), (1, 1.592)], art=art_steel(.0070, .0036, 0, .0040, slots=[(.1, -.2, .020, .034, 4, 0)]))
    # roof: flat plates either side of a low spine
    plate(M, D, (34, 152), (-19, 19), .004, .012, GUN, HD, bev=.0040, step=.018, lip=.008, h=ridge(.009, .9), art=art_steel(.0066, .0032, .019, 0, slots=[(0, -.45, .014, .026, 4, 0)]))
    plate(M, D, (26, 152), (17, 72), .002, .012, HULL, HD, bev=.0042, step=.018, lip=.010, mirror=True, sided=True, U0=[(0, 18), (.5, 17), (1, 22)], U1=[(0, 60), (.18, 72), (.80, 72), (1, 54)],
          art=lambda d: art_steel(.0080, .0038, .020, .0034, cuts=[[(-1, .15), (.2, .15), (.5, -.2), (1, -.2)]], cracks=[((-.7, .1), 28, .090, .0017, 6)] if d.side > 0 else (), soot=[(.1, -.35, .050)] if d.side < 0 else (), extra=fade_text(("07", .02, .34, .020, -90)) if d.side < 0 else None)(d))
    # back of the skull: cable gate
    plate(M, H, (1.560, 1.690), (106, 254), .002, .014, GUN, HD, bev=.0044, step=.022, lip=.010, T0=[(0, 1.590), (.3, 1.566), (.7, 1.566), (1, 1.590)], art=art_steel(.0084, .0040, .022, .0036, cuts=[[(-.3, 1), (-.3, -1)], [(.3, 1), (.3, -1)]], slots=[(-.62, .1, .026, .040, 4, 0), (.62, .1, .026, .040, 4, 0)]))
    p, x, y, n = on(H, 1.640, 90, .025)
    drum(M, p, n, .030, .016, HD, GUN, True, True, 20)
    # aerials on the left, a small spotlight on the right
    q = p + n * .004 + vec(0, .030, .010)
    box(M, (q, x, y, n), (.030, .036, .020), DARK, HD, .0036, 1)
    for k, L in ((0, .150), (1, .095)):
        o = q + vec(0, .009 - .018 * k, .014)
        lathe(M, [(.0060, 0), (.0060, .014), (.0034, .018), (.0022, L * .55), (.0032, L * .56), (.0032, L * .60), (.0015, L * .61), (.0012, L)], o, vec(.10, .22, 1), DARK, HD, 7)
    q = vec(-.150, -.052, 1.704)
    lathe(M, [(.012, -.034), (.021, -.028), (.0225, .000), (.0225, .012), (.0195, .014), (.0185, .006)], q, vec(-.05, -1, -.06), DARK, HD, 18)
    lathe(M, [(.0186, .006), (.010, .0085), (.001, .0092)], q, vec(-.05, -1, -.06), "light", HD, 16, wear=False)
    box(M, (q + vec(.014, .012, -.016), vec(1, 0, 0), vec(0, 1, 0), vec(0, 0, 1)), (.040, .022, .018), GUN, HD, .003, 1)
    M.density = 1.0


# ------------------------------------------------------------------- torso ---
def torso_armour(M, S):
    C, K, B, T = S["chest"], S["collar"], S["belly"], S["torso"]
    M.density = 1.10
    # collar: a welded coaming the head sits down inside
    plate(M, K, (1.488, 1.552), (-66, 66), .000, .018, GUN, CH, bev=.0050, step=.032, lip=.014, back=True, T1=[(0, 1.590), (.18, 1.576), (.34, 1.546), (.66, 1.546), (.82, 1.576), (1, 1.590)], art=art_steel(.0105, .0048, .022, 0, welds=[[(-.44, -1), (-.44, 1)], [(.44, -1), (.44, 1)]]))
    plate(M, K, (1.488, 1.612), (62, 298), -.001, .019, HULL, CH, bev=.0052, step=.036, lip=.014, back=True, T1=[(0, 1.588), (.20, 1.616), (.34, 1.640), (.66, 1.640), (.80, 1.616), (1, 1.588)],
          art=art_steel(.0115, .0054, .024, 0, cuts=[[(-.24, 1), (-.24, -1)], [(.24, 1), (.24, -1)]], hazard=[(0, .15, .20, .9, .0190)]))
    # ribs of the frame, then two breast doors either side of the lock
    plate(M, C, (1.186, 1.502), (-90, 90), .002, .014, GUN, CH, bev=.0046, step=.040, lip=.016, T0=[(0, 1.232), (.2, 1.206), (.36, 1.186), (.64, 1.186), (.8, 1.206), (1, 1.232)], art=art_steel(.0120, .0055, .024, .0044))
    door = dict(T0=[(0, 1.274), (.40, 1.274), (.66, 1.296), (1, 1.346)], T1=[(0, 1.470), (.12, 1.490), (.70, 1.490), (1, 1.452)], U0=[(0, 9), (1, 9)], U1=[(0, 54), (.30, 72), (.78, 72), (1, 58)])
    plate(M, C, (1.274, 1.490), (9, 72), .0160, .021, HULL, CH, bev=.0066, step=.030, lip=.016, mirror=True, sided=True, eb=(.18, .24), h=lambda a, b: .013 * float(smooth(.10, .42, a) * smooth(1.0, .70, a)) * float(smooth(1.0, .55, b)), **door,
          art=lambda d: art_steel(.0130, .0060, .022, .0050, cuts=[[(-1, -.42), (-.20, -.42), (.06, -.20), (1, -.20)]] if d.side > 0 else [[(-1, -.52), (1, -.52)]],
                                  welds=[[(.52, 1), (.44, .30), (.60, -.20)]] if d.side > 0 else (), soot=[(.30, -.55, .080)] if d.side > 0 else [(-.45, .45, .070)],
                                  cracks=[((-.92, .10), -14, .150, .0024, 8)] if d.side > 0 else [((.94, .66), 196, .070, .0016, 4)],
                                  extra=fade_text(("07", .10, .30, .046, 0), ("SECTOR C", -.40, -.66, .0100, 0)) if d.side > 0 else fade_text(("WARDEN", .36, -.28, .0170, 0), ("SECURITY", .36, -.70, .0090, 0)))(d))
    # lock: a deep bolted column. The seam down it is open, and something looks out
    plate(M, C, (1.196, 1.486), (-8.6, 8.6), .0130, .038, DARK, CH, bev=.0062, step=.026, lip=.012, ea=(.30, .34, .72, .76), T0=[(0, 1.214), (.3, 1.196), (.7, 1.196), (1, 1.214)], T1=[(0, 1.470), (.3, 1.488), (.7, 1.488), (1, 1.470)],
          h=lambda a, b: .010 * float(smooth(.30, .335, a) * smooth(.76, .725, a)), art=art_steel(.0070, .0040, 0, .0048, cuts=[[(-1, -.36), (1, -.36)], [(-1, .48), (1, .48)]],
                                                                                                   extra=lambda d: (d.sink(d.box(0, .06 * d.t / 2, .0105, .30 * d.t, 0, .004), .0050, .0014), d.paint("cut", d.box(0, .06 * d.t / 2, .0110, .31 * d.t, 0, .004), .9), d.paint("glow", d.box(0, .06 * d.t / 2, .0052, .27 * d.t, 0, .0024), 1, .0010))))
    for z in (1.236, 1.452):
        p, x, y, n = on(C, z, 0, .049)
        lathe(M, [(.0165, -.002), (.0165, .007), (.0125, .0105), (.0075, .0105), (.0060, .0070), (.001, .0070)], p, n, GUN, CH, 6)
    # speaker on the right breast
    p, x, y, n = on(C, 1.412, -43, .0480)
    lathe(M, [(.0430, -.012), (.0430, .008), (.0385, .0125), (.0320, .0125), (.0290, .0060), (.0180, .0010), (.0090, .0010), (.0080, .0065), (.001, .0075)], p, n, DARK, CH, 28)
    for a in range(0, 180, 45):
        k = rad(a + 20)
        u, v = x * math.cos(k) + y * math.sin(k), y * math.cos(k) - x * math.sin(k)
        box(M, (p + n * .0105, u, v, n), (.070, .0048, .0045), GUN, CH, .0012, 1)
    # top deflector and the hazard beam under the doors
    plate(M, C, (1.482, 1.532), (-58, 58), .0170, .019, GUN, CH, bev=.0054, step=.032, lip=.010, T0=[(0, 1.496), (.2, 1.488), (.4, 1.484), (.6, 1.484), (.8, 1.488), (1, 1.496)], h=lambda a, b: .012 * a, art=art_steel(.0074, .0040, 0, .0040, slots=[(-.5, 0, .040, .014, 3, 0), (.5, 0, .040, .014, 3, 0)]))
    plate(M, C, (1.182, 1.268), (10, 78), .0140, .020, BLACK, CH, bev=.0056, step=.034, lip=.012, mirror=True, sided=True, T0=[(0, 1.184), (.45, 1.192), (1, 1.236)], T1=[(0, 1.264), (.45, 1.264), (1, 1.318)], art=lambda d: art_steel(.0086, .0046, 0, .0046, hazard=[(0, 0, 1.0, 1.0, .0300)], soot=[(.5, 0, .055)] if d.side < 0 else ())(d))
    # flanks and back
    plate(M, C, (1.196, 1.470), (90, 132), .000, .013, DARK, CH, bev=.0046, step=.040, lip=.012, mirror=True, T0=[(0, 1.236), (1, 1.206)], art=art_steel(.0105, .0050, .024, .0042, slots=[(0, -.35, .060, .062, 7, 0)]))
    plate(M, C, (1.200, 1.504), (104, 176), .0135, .016, HULL, CH, bev=.0054, step=.040, lip=.014, mirror=True, sided=True, U0=[(0, 118), (.4, 106), (1, 122)], T0=[(0, 1.262), (.5, 1.214), (1, 1.204)],
          art=lambda d: art_steel(.0125, .0056, .024, .0046, cuts=[[(-1, .1), (0, .1), (.3, -.2), (1, -.2)]], cracks=[((.8, .5), 200, .110, .0019, 6)] if d.side > 0 else ())(d))
    # belly lames ride on the cable, a stack of vertebra blocks behind
    for k in range(4):
        z, w = 1.012 + k * .044, 40 + 4 * k
        plate(M, B, (z, z + .058), (-w, w), .0060 + .0022 * k, .0110, (GUN, DARK)[k % 2], LO if k < 2 else AB, bev=.0040, step=.036, lip=.010, T0=[(0, z + .014), (.36, z), (.64, z), (1, z + .014)], art=art_steel(.0070, .0038, 0, .0036, cuts=[[(-.30, -1), (-.30, 1)], [(.30, -1), (.30, 1)]]))
        plate(M, B, (z - .004, z + .050), (156, 204), .0080, .0200, (DARK, GUN)[k % 2], LO if k < 2 else AB, bev=.0050, step=.030, lip=.010, h=ridge(.014, .8), art=art_steel(.0066, .0036, 0, .0040))
    # rams that hold the chest up
    for u, r in ((62, .0165), (118, .0150)):
        a, b = S["hips"].P(1.022, u) + S["hips"].N(1.022, u) * .006, C.P(1.196, u) + C.N(1.196, u) * -.012
        ram(M, a, b, r, PE, CH, .60, True, lit=u < 90)
    # warning lamp on the left shoulder of the chest, lifting eyes
    p, x, y, n = on(C, 1.512, 58, .020)
    lamp(M, p + vec(.004, .020, .006), unit(vec(.12, .05, 1)), .0190, .044, CH)
    M.density = 1.0


def backpack(M, S):
    """Power pack, twin exhausts, and the thing that rides on them."""
    X, Y, Z = vec(-1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)                 # read from behind
    o = vec(0, .186, 1.352)
    oct_ = [(0, .112), (.18, .142), (.82, .142), (1, .112)]
    neg = [(a, -b) for a, b in oct_]
    plate(M, Flat((o, X, Y, Z)), (-.142, .142), (-.142, .142), 0, .074, GUN, CH, bev=.0105, step=.044, lip=.012, U0=neg, U1=oct_, art=art_steel(.0155, .0060, .025, .0050, hazard=[(0, -.84, .60, .13, .0240)], extra=fade_text(("HOT SURFACE", 0, .86, .0085, 0))))
    for s in (-1, 1):                                                    # cooling fins
        for k in range(6):
            box(M, (o + X * s * .150 + Y * (.080 - .032 * k) + Z * .036, X, Y, Z), (.052, .0095, .078), DARK, CH, .0028, 1)
        box(M, (o + X * s * .178 + Z * .036, X, Y, Z), (.010, .205, .060), GUN, CH, .003, 1)
    for s in (1, -1):                                                    # exhaust stacks, one torn short
        L = .270 if s > 0 else .205
        a, d = vec(.108 * s, .238, 1.440), unit(vec(.16 * s, .22, 1))
        lathe(M, [(.040, -.020), (.040, .018), (.0330, .026), (.0330, L * .52), (.0375, L * .54), (.0375, L * .60), (.0330, L * .62), (.0330, L - .030), (.0385, L - .026), (.0385, L), (.0290, L), (.0270, L - .014), (.0270, L - .070), (.004, L - .074)], a, d, DARK if s < 0 else GUN, CH, 20)
        lathe(M, [(.0262, L - .072), (.012, L - .070), (.001, L - .069)], a, d, "light", CH, 16, wear=False)
        for k in range(3):
            lathe(M, [(.0345, .045 + .022 * k), (.0385, .048 + .022 * k), (.0385, .054 + .022 * k), (.0345, .057 + .022 * k)], a, d, DARK, CH, 18, caps=(False, False))
    # the rider: a grown shell clamped over the pack, its claws sunk into the casing
    c = vec(0, .262, 1.362)
    R = Ball(c, (.066, .118, .092), out=(0, 1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.0)
    w = [(0, 10), (.22, 40), (.55, 58), (.82, 44), (1, 12)]
    plate(M, R, (-74, 78), (6, 58), .004, .012, "shell", CH, bev=.0036, step=.0165, lip=.008, mirror=True, sided=True, U0=[(0, 4), (.5, 9), (1, 4)], U1=w, h=lambda a, b: .010 * math.sin(math.pi * a) * math.sin(math.pi * b),
          art=lambda d: art_shell(.0064, .0027, songs=[dict(pts=[(-.6, .7), (.1, .1), (-.1, -.7)], lines=5, gap=.0058, notes=8, lit=2)], cracks=[((.1, .4), -70, .070, .0018, 5)] if d.side > 0 else ())(d))
    plate(M, R, (-80, 84), (-11, 11), -.002, .004, "light", CH, bev=.0010, step=.024, lip=.002)
    for k in range(6):
        t = -66 + 27 * k
        plate(M, R, (t, t + 21), (-10, 10), .0050, .0130, "deep", CH, bev=.0030, step=.0170, lip=.005, eb=(.5,), T0=[(0, t + 6), (.5, t - 4), (1, t + 6)], T1=[(0, t + 26), (.5, t + 14), (1, t + 26)], h=ridge(.010, .8), art=art_shell(.0040, .0020))
    for z0, z1, x1, r in ((.060, .150, .140, .0155), (.020, .050, .186, .0165), (-.024, -.062, .184, .0160), (-.066, -.152, .124, .0145)):
        a, b = c + vec(.072, .030, z0), vec(x1, .190, o[2] + z1)
        m = (a + b) / 2 + vec(.010, .062, (z1 - z0) * .25)
        horn(M, [(0, tuple(a), r, r, r), (.42, tuple(m), r * .88, r * 1.0, r * .9), (.78, tuple(b + (m - b) * .34 + vec(.006, .016, 0)), r * .62, r * .74, r * .6), (1, tuple(b - vec(0, .010, 0)), r * .10, r * .16, r * .12)], "deep", CH, 10, 11, True, front=(0, 1, .3), sharp=1.5)
    # cables: rider to skull, rider down the spine, rider into the shoulders
    P = lambda *q: [np.asarray(v, float) for v in q]
    HB_ = S["head"]
    for z, u, r, lit, k in ((1.622, 162, .0150, .22, 0), (1.600, 140, .0125, 0, 1)):
        e = HB_.P(z, u) + HB_.N(z, u) * .012
        a = c + vec(.030 + .034 * k, .050, .100 - .02 * k)
        cable(M, P(a, a + vec(.012 + .02 * k, .030, .062), (a + e) / 2 + vec(.022 + .03 * k, .036, .046), e + HB_.N(z, u) * .030, e), r, "hose", CH, 10, .0094, 1.25, mirror=True, weights=lambda f: {CH: 1.0} if f < .55 else {CH: 1 - (f - .55) / .45, HD: (f - .55) / .45} if f < 1 else {HD: 1.0}, light=lit, gap=.0165)
        lathe(M, [(r * 1.5, -.006), (r * 1.5, .006), (r * 1.2, .010), (r * 1.05, .010)], e, HB_.N(z, u), DARK, HD, 14, True)
    e = S["hips"].P(1.020, 158) + S["hips"].N(1.020, 158) * .012
    a = c + vec(.040, .020, -.100)
    cable(M, P(a, a + vec(.020, .020, -.060), vec(.092, .215, 1.130), e + vec(.006, .050, .050), e), .0165, "hose", CH, 10, .0094, 1.25, mirror=True, weights=lambda f: {CH: 1.0} if f < .35 else {PE: 1.0} if f > .92 else {CH: 1 - (f - .35) / .57, PE: (f - .35) / .57}, light=.22, gap=.0165)
    lathe(M, [(.025, -.006), (.025, .008), (.020, .012), (.0172, .012)], e, S["hips"].N(1.020, 158), DARK, PE, 14, True)
    # handle and stencil block on top
    lug(M, o + Y * .142 + Z * .034, X, Z, Y, .070, CH, False)


# --------------------------------------------------------------- shoulders ---
def pauldrons(M, S):
    c = SH + vec(.026, .000, .020)
    P = Ball(c, (.150, .142, .144), n=3.4)
    kw = dict(back=True, mirror=True)
    # inner bell, painted slab, top cap; number on one side, hazard paint on the other
    plate(M, P, (-44, 122), (-74, 74), .000, .014, GUN, UB, bev=.0052, step=.034, lip=.014, T0=[(0, -20), (.24, -36), (.5, -44), (.76, -36), (1, -20)], U0=[(0, -56), (.3, -74), (.8, -70), (1, -44)], U1=[(0, 56), (.3, 74), (.8, 70), (1, 44)], art=art_steel(.0115, .0055, .024, .0044), **kw)
    plate(M, P, (-26, 70), (-60, 60), .0150, .019, HULL, UB, bev=.0066, step=.026, lip=.014, sided=True, T0=[(0, -8), (.22, -26), (.78, -26), (1, -8)], T1=[(0, 58), (.24, 70), (.76, 70), (1, 58)], ea=(.28, .33), h=lambda a, b: .010 * float(smooth(.26, .34, a) * smooth(1.0, .80, a)),
          art=lambda d: art_steel(.0125, .0060, .022, .0052, cuts=[[(-1, -.46), (1, -.46)]], hazard=[(0, -.74, 1.0, .20, .0260)], extra=fade_text(("07", 0, -.06, .050, 0)) if d.side > 0 else fade_text(("WF", 0, .02, .040, 0), ("LETHAL FORCE", 0, -.30, .0088, 0)),
                                  soot=[(.62, .30, .075)] if d.side > 0 else [(-.40, .50, .090)], welds=[[(-.60, 1), (-.52, .20), (-.70, -.44)]] if d.side < 0 else (), cracks=[((-.75, .85), -62, .130, .0022, 7)] if d.side > 0 else [((.70, -.30), 100, .075, .0017, 5)])(d), **kw)
    plate(M, P, (62, 124), (-46, 46), .0110, .016, DARK, UB, bev=.0056, step=.030, lip=.012, T0=[(0, 78), (.5, 66), (1, 78)], art=art_steel(.0100, .0050, .024, .0046, slots=[(0, .1, .060, .040, 5, 0)]), **kw)
    # armoured edge at front and back, lifting eyes
    for s in (-1, 1):
        plate(M, P, (-16, 56), tuple(sorted((s * 58, s * 86))), .0080, .013, BLACK, UB, bev=.0046, step=.030, lip=.010, mirror=True, art=art_steel(.0076, .0042, 0, .0044, slots=[(0, 0, .024, .056, 6, 0)]))
    p, x, y, n = on(P, 84, 0, .024)
    lug(M, p, x, y, n, .062, UB)


# -------------------------------------------------------------------- arms ---
def arms(M, S):
    A, V, G = S["arm"], S["upper"], S["gaunt"]
    U, E = L_UP, L_ARM
    D, F, R = S["fore"]
    # upper arm: two half shells with the cable showing between
    plate(M, V, (.090, U - .058), (32, 148), .000, .013, GUN, UB, bev=.0046, step=.034, lip=.012, mirror=True, T1=[(0, U - .070), (.5, U - .050), (1, U - .070)], art=art_steel(.0100, .0048, .024, .0042, hazard=[(0, .42, .90, .22, .0190)]))
    plate(M, V, (.115, U - .062), (212, 328), .000, .012, DARK, UB, bev=.0044, step=.036, lip=.012, mirror=True, art=art_steel(.0096, .0046, .024, .0040, slots=[(0, 0, .040, .046, 5, 0)]))
    # elbow: drums on the hinge, a cap behind, twin rams
    for u in (90, 270):
        p, x, y, n = on(A, U, u, .010)
        drum(M, p, n, .046, .020, FB, GUN, True, True)
    Eb = Ball(EL + F * -.004, (.078, .070, .062), out=tuple(-F), up=tuple(-D), side=tuple(R), n=2.8)
    plate(M, Eb, (-48, 48), (-46, 46), .000, .014, HULL, FB, bev=.0048, step=.024, lip=.010, mirror=True, U0=[(0, -28), (.4, -46), (1, -30)], U1=[(0, 28), (.4, 46), (1, 30)], h=ridge(.012, .9), art=art_steel(.0080, .0042, 0, .0044))
    for u in (150, 210):
        a, b = V.P(.120, u) + V.N(.120, u) * .016, G.P(U + .082, u) + G.N(U + .082, u) * .008
        ram(M, a, b, .0145, UB, FB, .58, True, side=R)
    # forearm: outer and inner shells, side strips, wrist ring
    plate(M, G, (U + .040, E - .026), (24, 156), .000, .014, HULL, FB, bev=.0050, step=.034, lip=.012, mirror=True, T0=[(0, U + .064), (.5, U + .040), (1, U + .064)], art=art_steel(.0110, .0052, .024, .0044, cuts=[[(-1, 0), (-.4, 0), (-.2, .3), (.2, .3), (.4, 0), (1, 0)]]))
    plate(M, G, (U + .052, E - .026), (204, 336), .000, .013, GUN, FB, bev=.0046, step=.036, lip=.012, mirror=True, sided=True, art=lambda d: art_steel(.0104, .0050, .024, .0042, slots=[(0, -.35, .046, .040, 5, 0)], extra=fade_text(("KEEP CLEAR", 0, .42, .0085, 180)))(d))
    for u0, u1 in ((-20, 20), (160, 200)):
        plate(M, G, (U + .060, E - .034), (u0, u1), -.003, .011, DARK, FB, bev=.0040, step=.036, lip=.008, mirror=True, art=art_steel(.0066, .0036, 0, .0040, slots=[(0, 0, .016, .080, 9, 0)]))
    lathe(M, [(.060, -.030), (.074, -.026), (.074, -.012), (.066, -.008), (.066, .002), (.072, .006), (.072, .016), (.056, .020)], WR, D, DARK, FB, 28, True)
    lathe(M, [(.0665, -.0075), (.0685, -.0060), (.0685, .0000), (.0665, .0015)], WR, D, "light", FB, 28, True, wear=False, caps=(False, False))


def hands(M, S):
    """Three-jointed grippers: machined blocks on pins, rubber on the inside."""
    q, first = HK, len(M.wear)
    M.density = 1.15
    X = unit(Y_ - HAND * np.dot(Y_, HAND))
    up = -PALM_N
    o = WR + HAND * .072
    lathe(M, [(.040, -.034), (.050, -.026), (.050, -.010), (.044, -.004), (.044, .004)], WR + HAND * .034, HAND, GUN, HB, 20, True)
    box(M, (o + HAND * .004, X, HAND, up), (.128, .118, .054), DARK, HB, .0110, 2, mirror=True)
    Fl = Flat((o + up * .026, X, HAND, up))
    plate(M, Fl, (-.050, .066), (-.058, .058), .000, .015, HULL, HB, bev=.0046, step=.026, lip=.008, mirror=True, sided=True, U0=[(0, -.040), (.3, -.058), (1, -.058)], U1=[(0, .040), (.3, .058), (1, .058)], h=lambda a, b: .006 * a, art=lambda d: art_steel(.0078, .0038, 0, .0040, cuts=[[(-.5, 1), (-.5, .1)], [(0, 1), (0, .1)], [(.5, 1), (.5, .1)]], extra=fade_text(("07", 0, -.42, .016, 180)))(d))
    for nm, J in fingers():
        th = nm == "thumb"
        r = q * (.0128 if th else (.0108 if nm == "f_pinky" else .0118))
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            L = float(np.linalg.norm(b - a))
            want = up if not th else vec(.35, -.55, .5)
            v = unit(want - d * np.dot(want, d))
            sd = np.cross(d, v)
            bn = "DEF-%s.0%d.L" % (nm, k + 1)
            lathe(M, [(r * .74, -r * 1.10), (r * .87, -r * 1.05), (r * .87, r * 1.05), (r * .74, r * 1.10)], a, sd, DARK, bn, 8, True)
            m = a + d * L * .53
            if k < 2:
                box(M, (m, sd, v, d), (r * 1.72, r * 1.72, L * .72), DARK, bn, .0030, 1, mirror=True)
                fl = Limb([(f, tuple(a + d * L * (.18 + .72 * f)), r * .90, r * .90, r * .90, 3.6) for f in (0, .5, 1)], front=tuple(v))
                plate(M, fl, (0, 1), (-68, 68), .0010, .0056, HULL if k == 0 else GUN, bn, bev=.0024, step=.0190, lip=.004, mirror=True, art=art_steel(0, .0022, 0, .0026))
            else:
                box(M, (a + d * L * .62, sd, v, d), (r * 1.76, r * 1.80, L * 1.00), GUN, bn, .0042, 2, taper=(.74, .66), mirror=True)
            box(M, (m - v * r * .92, sd, v, d), (r * 1.30, r * .34, L * .56), "rubber", bn, .0014, 1, mirror=True)
    M.wear[first:] = [w * .42 for w in M.wear[first:]]
    M.density = 1.0


# ------------------------------------------------------------------ cannon ---
def cannon(M, S):
    """Corridor cannon bolted along the right forearm."""
    c, D, n, sd = S["gun_axis"]
    Q, Sl, G = S["recv"], S["sleeve"], S["gaunt"]
    kw = dict(mirror="R")
    M.density = .7
    grid_tube(M, loft(Q, -.058, .170, 8, 24, -.004), DARK, FB, mirror="R")
    M.density = 1.15
    top = dict(bev=.0056, step=.034, lip=.010)
    plate(M, Q, (-.046, .160), (-47, 47), .001, .017, HULL, FB, art=art_steel(.0105, .0052, .022, .0046, cuts=[[(-1, -.30), (1, -.30)]], hazard=[(0, .80, 1.0, .16, .0200)], extra=fade_text(("40 MM", 0, .22, .0170, 180), ("CLEAR BEFORE SERVICE", 0, -.02, .0046, 180)), cracks=[((-.8, .5), -70, .080, .0018, 5)]), **top, **kw)
    plate(M, Q, (-.040, .150), (50, 130), .001, .013, GUN, FB, art=art_steel(.0100, .0048, .023, .0044, slots=[(0, .30, .060, .050, 6, 0)], welds=[[(-1, -.3), (1, -.24)]]), **top, **kw)
    plate(M, Q, (-.040, .150), (230, 310), .001, .013, GUN, FB, art=art_steel(.0100, .0048, .023, .0044, slots=[(0, .30, .060, .050, 6, 0)]), **top, **kw)
    # barrel: slotted jacket, three charge coils, square brake
    for u0, u1 in ((3, 177), (183, 357)):
        plate(M, Sl, (.158, .352), (u0, u1), .000, .009, GUN, FB, bev=.0034, step=.022, lip=.006, art=art_steel(.0070, .0040, 0, 0, slots=[(x, y, .012, .030, 1, 90) for x in (-.62, -.21, .21, .62) for y in (-.52, 0, .52)]), **kw)
    lathe(M, [(.0350, .150), (.0350, .500)], c, D, DARK, FB, 22, "R", caps=(False, False))
    for k in range(3):
        s = .368 + .032 * k
        lathe(M, [(.0355, s), (.0470, s + .003), (.0470, s + .013), (.0355, s + .016)], c, D, DARK, FB, 22, "R", caps=(False, False))
        lathe(M, [(.0360, s + .017), (.0410, s + .019), (.0410, s + .029), (.0360, s + .031)], c, D, "light", FB, 22, "R", wear=False, caps=(False, False))
    lathe(M, [(.0360, .466), (.0560, .474), (.0600, .482), (.0600, .516), (.0510, .521), (.0510, .533), (.0600, .538), (.0600, .584), (.0560, .592), (.0400, .592), (.0370, .584), (.0350, .520), (.004, .516)], c, D, GUN, FB, 28, "R")
    lathe(M, [(.0345, .5220), (.018, .5245), (.001, .5255)], c, D, "light", FB, 20, "R", wear=False)
    for k in range(4):
        a = rad(90 * k + 45)
        o = n * math.cos(a) + sd * math.sin(a)
        box(M, (c + D * .561 + o * .060, unit(np.cross(D, o)), D, o), (.022, .034, .012), DARK, FB, .0026, 1, mirror="R")
    # recoil rams either side, sight on top
    for s in (-1, 1):
        o = sd * s * .056 + n * .034
        lathe(M, [(.0100, .150), (.0145, .154), (.0145, .270), (.0165, .272), (.0165, .284), (.0080, .286), (.0080, .462)], c + o, D, DARK, FB, 12, "R")
        box(M, (c + o * .72 + D * .470, sd, D, n), (.050, .018, .030), GUN, FB, .003, 1, mirror="R")
    box(M, (c + n * .088 + D * .080, sd, D, n), (.034, .086, .026), DARK, FB, .0046, 2, mirror="R")
    lathe(M, [(.0115, .043), (.0115, .050), (.0092, .051), (.0088, .047), (.001, .048)], c + n * .090 + D * .080, D, "light", FB, 14, "R", wear=False)
    # ammunition drum and its feed from the pack
    m = c - D * .038 + n * .050
    lathe(M, [(.030, -.052), (.066, -.050), (.070, -.044), (.070, -.016), (.064, -.012), (.064, .012), (.070, .016), (.070, .044), (.066, .050), (.034, .052), (.030, .046), (.012, .046), (.010, .056), (.001, .057)], m, sd, HAZ, FB, 28, "R")
    # saddle clamps round the forearm
    for t in (L_UP + .078, L_UP + .172):
        p = G.C(t, 0)
        lathe(M, [(.094, -.012), (.103, -.009), (.103, .009), (.094, .012)], p, D, DARK, FB, 28, "R", caps=(False, False))
        box(M, (p + n * .100, sd, D, n), (.080, .030, .034), GUN, FB, .004, 1, mirror="R")
    a = m + sd * .0 + n * .062
    pts = [a, a + n * .050 - D * .030, vec(.500, .150, 1.500), vec(.360, .236, 1.560), vec(.200, .262, 1.470), vec(.150, .236, 1.420)]
    cable(M, pts, .0250, "hose", CH, 12, .0124, 1.4, mirror="R", weights=lambda f: {FB: 1.0} if f < .10 else {FB: 1 - (f - .1) / .3, UB: (f - .1) / .3} if f < .40 else {UB: 1 - (f - .4) / .4, CH: (f - .4) / .4} if f < .80 else {CH: 1.0}, light=.10, gap=.0200)
    lathe(M, [(.034, -.012), (.034, .010), (.029, .014), (.0255, .014)], a, unit(n * .9 - D * .3), DARK, FB, 18, "R")


# ------------------------------------------------------------------ shield ---
def shield(M, S):
    """Riot shield on the left forearm: slab, rails, slit, badge."""
    Q, G = S["shield"], S["gaunt"]
    D, F, R = S["fore"]
    t0, t1 = -.106, .520
    M.density = 1.05
    clip = dict(T0=[(0, t0 + .050), (.17, t0), (.83, t0), (1, t0 + .050)], T1=[(0, t1 - .110), (.24, t1 - .004), (.5, t1 + .014), (.76, t1 - .004), (1, t1 - .110)])
    plate(M, Q, (t0, t1), (64, 116), .000, .012, GUN, FB, bev=.0050, step=.050, lip=.016, back=True, art=art_steel(.0110, .0052, .030, 0), **clip)
    # window: thick glass in a bolted frame
    plate(M, Q, (-.052, -.012), (76.5, 103.5), .0125, .004, "visor", FB, bev=.0010, step=.040, lip=.002, art=lambda d: d._mask("glow", (.018 + .070 * np.exp(-(d.y / .009) ** 2)) * (1 - .8 * (np.abs(((d.x / .030) % 1) - .5) < .025)) * np.clip(d.rim / .003, 0, 1)))
    plate(M, Q, (-.094, -.050), (69, 111), .0115, .017, HULL, FB, bev=.0050, step=.036, lip=.010, T0=[(0, -.078), (.12, -.094), (.88, -.094), (1, -.078)], art=art_steel(.0080, .0042, 0, .0046, hazard=[(0, 0, 1.0, 1.0, .0260)]))
    for u0, u1 in ((69, 77.5), (102.5, 111)):
        plate(M, Q, (-.056, -.008), (u0, u1), .0110, .016, DARK, FB, bev=.0042, step=.030, lip=.008, art=art_steel(0, .0040, 0, .0046))
    # main slab, pressed with an X brace
    plate(M, Q, (-.012, .378), (68.5, 111.5), .0115, .016, HULL, FB, bev=.0060, step=.040, lip=.014,
          art=art_steel(.0125, .0060, .026, .0052, cuts=[[(-1, -.62), (-.30, -.62), (-.20, -.52), (.20, -.52), (.30, -.62), (1, -.62)], [(-1, .66), (1, .66)]],
                        extra=lambda d: ([d.raise_(np.maximum(d.path([(-s * .78 * d.w / 2, -.44 * d.t / 2), (s * .78 * d.w / 2, .56 * d.t / 2)]) - .010, .030 - d.disc(0, .06 * d.t / 2, .046)), .0030, .0045) for s in (-1, 1)],
                                         d.text("WARDEN", 0, .80 * d.t / 2, .0330, 180), d.text("STAND BACK", 0, -.79 * d.t / 2, .0190, 180)),
                        soot=[(.46, -.20, .085), (-.55, .30, .060), (-.30, -.10, .034)], welds=[[(-1, .10), (-.62, .16)]], cracks=[((.96, .52), 200, .190, .0028, 10), ((-.90, -.30), 30, .080, .0017, 4)]))
    p, x, y, n = on(Q, .175, 90, .0270)
    lathe(M, [(.052, -.004), (.052, .008), (.046, .014), (.034, .014), (.031, .008), (.024, .008), (.021, .018), (.006, .021)], p, n, DARK, FB, 30)
    lathe(M, [(.0305, .0090), (.0275, .0110), (.0245, .0090)], p, n, "light", FB, 30, wear=False, caps=(False, False))
    # striped foot plate and a cutting edge
    plate(M, Q, (.380, .468), (68.5, 111.5), .0115, .018, BLACK, FB, bev=.0056, step=.040, lip=.012, T1=[(0, .404), (.22, .474), (.5, .486), (.78, .474), (1, .404)], art=art_steel(.0095, .0050, 0, .0052, hazard=[(0, 0, 1.0, 1.0, .0420)]))
    plate(M, Q, (.470, t1), (72, 108), .0100, .010, "steel", FB, bev=.0070, step=.040, lip=.008, T0=[(0, .440), (.16, .478), (.5, .490), (.84, .478), (1, .440)], T1=[(0, .452), (.18, t1 + .002), (.5, t1 + .024), (.82, t1 + .002), (1, .452)], art=art_shell(0, .0040, more=lambda d: d.scrapes(12)))
    for u0, u1 in ((63.6, 67.6), (112.4, 116.4)):                         # edge rails
        plate(M, Q, (-.070, .402), (u0, u1), .0040, .022, DARK, FB, bev=.0060, step=.050, lip=.008, art=art_steel(0, .0040, .030, .0044))
    # mounts, and a grab bar behind
    for t in (.066, .176):
        b = EL + D * t
        box(M, (b + R * .122, F, D, R), (.090, .040, .072), DARK, FB, .0060, 2)
        for s in (-1, 1):
            lathe(M, [(.0110, 0), (.0110, .010), (.0070, .013)], b + R * .128 + F * s * .044, F * s, GUN, FB, 6)
    M.density = 1.0


# ------------------------------------------------------------------ pelvis ---
def pelvis(M, S):
    H, Q = S["hips"], S["thigh"]
    # belt beam, buckle block, codpiece, tail plate
    plate(M, H, (.978, 1.046), (-92, 92), .002, .016, GUN, PE, bev=.0050, step=.038, lip=.012, art=art_steel(.0092, .0046, .024, .0042, cuts=[[(-.34, 1), (-.34, -1)], [(.34, 1), (.34, -1)]]))
    plate(M, H, (.978, 1.046), (88, 272), .002, .015, DARK, PE, bev=.0048, step=.040, lip=.012, art=art_steel(.0092, .0046, .024, .0042))
    plate(M, H, (.966, 1.056), (-15, 15), .0150, .019, HULL, PE, bev=.0058, step=.030, lip=.010, U0=[(0, -10), (.3, -15), (1, -13)], U1=[(0, 10), (.3, 15), (1, 13)], art=art_steel(.0084, .0044, 0, .0046, extra=fade_text(("SEC", 0, 0, .0150, 0))))
    plate(M, H, (.850, .982), (-40, 40), .002, .016, HULL, PE, bev=.0052, step=.032, lip=.012, U0=[(0, -20), (.45, -34), (1, -40)], U1=[(0, 20), (.45, 34), (1, 40)], h=ridge(.012, .8), art=art_steel(.0105, .0050, .024, .0044, cuts=[[(-.4, 1), (-.25, -1)], [(.4, 1), (.25, -1)]], cracks=[((.3, .7), -110, .060, .0016, 4)]))
    plate(M, H, (.862, .982), (140, 220), .002, .015, GUN, PE, bev=.0050, step=.036, lip=.012, U0=[(0, 160), (.5, 146), (1, 140)], U1=[(0, 200), (.5, 214), (1, 220)], h=ridge(.012, .8), art=art_steel(.0100, .0050, .024, .0044, slots=[(0, .3, .050, .040, 5, 0)]))
    # hip housings: the widest joints on the machine
    p, x, y, n = on(Q, .905, 90, .004)
    drum(M, p + vec(.004, 0, 0), unit(vec(1, 0, .10)), .062, .030, TH, GUN, True, True, 28)
    # hanging skirt plates
    plate(M, Q, (.800, .962), (-52, 40), .0180, .014, HULL, PE, bev=.0050, step=.034, lip=.012, mirror=True, sided=True, back=True, T0=[(0, .836), (.3, .804), (.75, .804), (1, .840)], T1=[(0, .952), (1, .952)], art=lambda d: art_steel(.0105, .0050, .023, .0046, hazard=[(0, -.62, 1.0, .20, .0230)], extra=fade_text(("KEEP CLEAR", .10, .24, .0090, 0)) if d.side > 0 else None, soot=[(.3, .1, .060)] if d.side < 0 else ())(d))
    plate(M, Q, (.815, .955), (134, 226), .0160, .013, DARK, PE, bev=.0048, step=.038, lip=.012, mirror=True, back=True, art=art_steel(.0100, .0048, .024, .0044))


# -------------------------------------------------------------------- legs ---
def legs(M, S):
    L, Q, G = S["leg"], S["thigh"], S["greave"]
    # thigh: shell, painted slab, vented outer strip
    plate(M, Q, (.588, .880), (-78, 130), .000, .013, GUN, TH, bev=.0048, step=.046, lip=.014, mirror=True, T0=[(0, .640), (.24, .606), (.38, .588), (.62, .596), (1, .650)], art=art_steel(.0115, .0054, .025, 0))
    plate(M, Q, (.622, .838), (-58, 60), .0125, .018, HULL, TH, bev=.0060, step=.034, lip=.014, mirror=True, sided=True, T0=[(0, .690), (.24, .650), (.36, .624), (.64, .624), (.78, .650), (1, .690)], U0=[(0, -40), (.25, -58), (1, -54)], U1=[(0, 44), (.25, 62), (1, 58)], eb=(.5,), h=ridge(.008, .8),
          art=lambda d: art_steel(.0130, .0060, .023, .0050, cuts=[[(-.40, 1), (-.40, -.20), (-.16, -.46), (1, -.46)]], extra=fade_text(("07", .24, .22, .040, 0)) if d.side < 0 else fade_text(("PRESS 210 BAR", .18, -.68, .0074, 0)), soot=[(.42, .10, .085)] if d.side > 0 else [(-.50, .30, .065)], cracks=[((-.9, .4), -40, .110, .0020, 6)] if d.side > 0 else ())(d))
    plate(M, Q, (.660, .850), (72, 124), .0130, .013, DARK, TH, bev=.0046, step=.038, lip=.010, mirror=True, art=art_steel(.0092, .0046, 0, .0048, slots=[(0, .1, .044, .090, 8, 0)]))
    plate(M, Q, (.606, .830), (132, 280), -.004, .012, DARK, TH, bev=.0046, step=.048, lip=.012, mirror=True, T0=[(0, .650), (.3, .690), (.7, .690), (1, .650)], art=art_steel(.0105, .0050, .025, .0042, cuts=[[(-.35, 1), (-.35, -1)], [(.35, 1), (.35, -1)]]))
    # knee: side drums, a two-part cap, rams behind and outside
    for u in (90, 270):
        p, x, y, n = on(L, .505, u, .020)
        drum(M, p, n, .056, .024, SHN, GUN, True, u == 90, 26)
    kx = .115 + stance(.505)
    Kn = Ball(vec(kx, .000, .520), (.108, .098, .098), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=3.2)
    plate(M, Kn, (-58, 54), (-60, 60), .000, .015, GUN, SHN, bev=.0050, step=.034, lip=.012, mirror=True, back=True, U0=[(0, -36), (.3, -56), (.65, -60), (1, -36)], U1=[(0, 36), (.3, 56), (.65, 60), (1, 36)], art=art_steel(.0105, .0052, .022, 0))
    plate(M, Kn, (-44, 46), (-38, 38), .0150, .017, HULL, SHN, bev=.0056, step=.026, lip=.010, mirror=True, eb=(.5,), U0=[(0, -16), (.34, -34), (.72, -38), (1, -26)], U1=[(0, 16), (.34, 34), (.72, 38), (1, 26)], h=lambda a, b: .014 * (1 - abs(2 * b - 1)) * math.sin(math.pi * (.14 + .78 * a)), art=art_steel(.0088, .0046, 0, .0048, hazard=[(0, -.42, 1.0, .40, .0250)], cuts=[[(-1, .42), (-.3, .42), (0, .20), (.3, .42), (1, .42)], [(-1, .0), (1, .0)]]))
    for u in (156, 204):
        a, b = Q.P(.705, u) + Q.N(.705, u) * .020, G.P(.352, u) + G.N(.352, u) * .022
        ram(M, a, b, .0195, TH, SHN, .58, True, side=vec(1, 0, 0), lit=True)
    # shin: shell, tall guard with a pressed panel, calf plate
    plate(M, G, (.112, .470), (-94, 94), .000, .014, GUN, SHN, bev=.0052, step=.046, lip=.014, mirror=True, T0=[(0, .118), (.30, .126), (.40, .150), (.60, .150), (.70, .126), (1, .118)], T1=[(0, .430), (.28, .446), (.40, .462), (.60, .462), (.72, .446), (1, .430)], art=art_steel(.0125, .0058, .024, 0))
    plate(M, G, (.160, .446), (-54, 54), .0125, .021, HULL, SHN, bev=.0066, step=.036, lip=.014, mirror=True, sided=True, T0=[(0, .196), (.20, .164), (.80, .164), (1, .196)], T1=[(0, .418), (.22, .448), (.78, .448), (1, .418)], ea=(.22, .27, .74, .79), eb=(.18, .24, .76, .82),
          h=lambda a, b: .008 * float(smooth(.215, .275, a) * smooth(.795, .735, a) * smooth(.17, .25, b) * smooth(.83, .75, b)),
          art=lambda d: art_steel(.0130, .0062, .024, .0054, hazard=[(0, -.76, 1.0, .15, .0280)], cuts=[[(-1, -.56), (1, -.56)], [(-1, .60), (-.4, .60), (-.25, .48), (.25, .48), (.4, .60), (1, .60)]], extra=fade_text(("WF-07", .25, .06, .0125, 0), ("MAG LOCK", .25, -.24, .0064, 0)), soot=[(.4, .3, .085)] if d.side > 0 else [(-.3, -.2, .070)],
                                  welds=[[(-1, .15), (-.58, .22), (-.42, .06)]] if d.side < 0 else (), cracks=[((.95, .74), 205, .070, .0019, 5)] if d.side > 0 else [((-.8, .5), -60, .060, .0015, 4)])(d))
    plate(M, G, (.130, .330), (98, 262), .001, .015, DARK, SHN, bev=.0050, step=.044, lip=.012, mirror=True, T0=[(0, .150), (.35, .140), (.5, .130), (.65, .140), (1, .150)], T1=[(0, .400), (.22, .390), (.34, .318), (.66, .318), (.78, .390), (1, .400)],
          art=art_steel(.0115, .0054, .024, .0046, slots=[(0, -.30, .070, .056, 6, 0)], cuts=[[(-.24, 1), (-.24, -1)], [(.24, 1), (.24, -1)]]))


def feet(M, S):
    """Magnetic boots: slab toes, stacked instep, heavy tread."""
    F_, K = S["foot"], S["ank"]
    ts = [-.092 + .294 * i / 15 for i in range(16)]
    ws = [{FT: 1 - float(smooth(.080, .125, t)), TO: float(smooth(.080, .125, t))} for t in ts]
    M.density = .5
    grid_tube(M, loft(F_, -.092, .202, 16, 24), DARK, "x", mirror=True, weights=ws)
    M.density = 1.05
    sole(M, FT, TO, 1.70, DXF, .024, FOOT_L)
    plate(M, F_, (.118, .201), (-108, 108), .002, .014, HULL, TO, bev=.0052, step=.028, lip=.010, mirror=True, T0=[(0, .110), (.3, .124), (.7, .124), (1, .110)], T1=[(0, .172), (.24, .190), (.76, .190), (1, .172)], h=lambda a, b: .008 * float(smooth(.25, .36, b) * smooth(.75, .64, b)) * math.sin(math.pi * a), eb=(.30, .36, .64, .70),
          art=art_steel(.0085, .0046, 0, .0046, hazard=[(0, .45, 1.0, .42, .0220)], cuts=[[(0, -1), (0, 1)]]))
    X_ = (vec(1, 0, 0), vec(0, 0, 1), vec(0, -1, 0))                     # steel bumper across the toe
    box(M, (vec(.131 + DXF, -.190 * FOOT_L - .006, .049), *X_), (.142, .040, .032), GUN, TO, .0070, 2, taper=(.86, .80), mirror=True)
    for s in (-1, 1):
        lathe(M, [(.0085, -.004), (.0085, .004), (.0055, .0065)], vec(.131 + DXF + s * .042, -.190 * FOOT_L - .021, .049), vec(0, -1, 0), DARK, TO, 6, True)
    plate(M, F_, (.074, .124), (-106, 106), .0060, .013, GUN, FT, bev=.0046, step=.030, lip=.010, mirror=True, T0=[(0, .062), (.5, .084), (1, .062)], T1=[(0, .108), (.5, .132), (1, .108)], art=art_steel(.0080, .0042, .022, 0))
    for k in range(2):
        a, w = .000 + .038 * k, 58 + 10 * k
        plate(M, F_, (a, a + .054), (-w, w), .0120 - .0020 * k, .0120, (HULL, DARK)[k], FT, bev=.0044, step=.030, lip=.010, mirror=True, T0=[(0, a - .010), (.5, a + .004), (1, a - .010)], T1=[(0, a + .038), (.5, a + .058), (1, a + .038)], art=art_steel(.0074, .0040, 0, .0044))
    plate(M, F_, (-.090, .010), (-128, 128), .002, .014, GUN, FT, bev=.0050, step=.034, lip=.010, mirror=True, T1=[(0, .040), (.30, .010), (.42, -.036), (.58, -.036), (.70, .010), (1, .040)], art=art_steel(.0095, .0048, .023, .0044, slots=[(-.62, 0, .030, .030, 4, 0), (.62, 0, .030, .030, 4, 0)]))
    # ankle: collar, drums, two short rams in front
    plate(M, K, (.108, .186), (-84, 84), .0050, .013, DARK, SHN, bev=.0046, step=.034, lip=.010, mirror=True, T0=[(0, .122), (.3, .116), (.5, .106), (.7, .116), (1, .122)], art=art_steel(.0085, .0044, 0, .0040, slots=[(0, 0, .036, .030, 4, 0)]))
    plate(M, K, (.108, .186), (92, 268), .0040, .012, GUN, SHN, bev=.0044, step=.036, lip=.010, mirror=True, art=art_steel(.0085, .0044, .023, 0))
    for u in (90, 270):
        p, x, y, n = on(K, .100, u, .008)
        drum(M, p, n, .033, .016, FT, GUN, True, False, 18)


# ----------------------------------------------------------------- colours ---
AMBER = (1.0, .33, .035)                      # the same song as the Marauder's
WARDEN_COLOURS = dict(
    paint=((.062, .080, .108), (.038, .050, .070)), second=((.026, .028, .032), (.016, .017, .020)), third=((.250, .138, .020), (.150, .082, .014)), shine=((.36, .355, .35), (.23, .23, .235)), mark=(.56, .54, .47), mark2=(.56, .54, .47),
    accent=((.480, .285, .036), (.330, .185, .022)), steel=((.082, .084, .090), (.150, .150, .156)), dark=((.026, .027, .030), (.054, .055, .060)),
    primer=(.165, .050, .024), chip=((.075, .074, .076), (.30, .295, .29)), wear=.040, burnt=True, streak=(.62, (.085, .046, .024)), grime=1.10, dust=.40, aged=(.118, .140, .168),
    glow=AMBER, visor=((.030, .0085, .0004), (1.0, .50, .10), (.42, .145, .012)))


def warden_materials():
    M = soldier_materials(**WARDEN_COLOURS)
    keep = {k: M[k] for k in ("enamel", "gun", "dark", "blue", "third", "brass", "visor", "rubber", "leather")}
    C = cyber_materials(glow=AMBER, core=(1.0, .74, .36), burnt=(.050, .018, .006), dusty=.40)
    keep.update(C)
    return keep


def build_warden():
    new_scene("Warden")
    CANVASES.reset()
    mats = warden_materials()
    S = surfaces()
    inner = [(S["torso"], .890, 1.66, -.016, 40, False), (S["leg"], .950, .090, -.018, 22, True), (S["arm"], -.030, L_ARM + .005, -.014, 18, True)]
    sinew, sinew_hi = cable_body(muscles(S), inner, mats, voxel=.0205)
    X, A, D, Y = Mesh(), Mesh(), Mesh(), Mesh()
    head(X, S)
    torso_armour(X, S)
    backpack(X, S)
    pauldrons(A, S)
    arms(A, S)
    hands(A, S)
    cannon(D, S)
    shield(D, S)
    pelvis(Y, S)
    legs(Y, S)
    feet(Y, S)
    up, ar, gu, lo = X.build("Torso", mats), A.build("Arms", mats), D.build("Weapons", mats), Y.build("Lower", mats)
    log("armour modelled")
    sets = {"warden_torso": [(up["hard"], None)], "warden_arms": [(ar["hard"], None), (gu["hard"], None)], "warden_lower": [(lo["hard"], None)],
            "warden_cable": [(sinew, sinew_hi)] + [(q["soft"], None) for q in (up, ar, gu, lo) if "soft" in q]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    assert all(o in every for q in (up, ar, gu, lo) for o in q.values()), "a part was left out of the texture sets"
    CANVASES.finish(every, mats.values())
    leg = lambda *p: tuple((x + stance(z), y, z) for x, y, z in p)
    fit = {"shoulder_L": ((.024, -.010, 1.455), (.270, .010, 1.470)), "thigh_L": leg((.098, .000, .915), (.115, -.004, .505)), "shin_L": leg((.115, -.004, .505), (.126, .014, .105)),
           "foot_L": leg((.126, .014, .105), (.131, -.126, .036)), "toe_L": leg((.131, -.126, .036), (.131, -.250, .036)), "heel.02_L": leg((.060, .112, 0), (.200, .112, 0)),
           "spine.004": ((0, .016, 1.52), (0, .010, 1.545)), "spine.005": ((0, .010, 1.545), (0, .002, 1.575)), "spine.006": ((0, .002, 1.575), (0, .000, 1.80))}
    joints, extra = scale_up(every, soldier_joints(**fit), [], SIZE)
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Warden", joints, extra)
    skin_suit(sinew, rig)
    return dict(rig=rig, sets=sets, mats=mats, power={k: 2.8 for k in sets}, cull=("none",), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_warden(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
