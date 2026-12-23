# ============================================================================
#  HUSK DRONE  (id: drone)   flying attack machine of the shipmind, 1.5 m
#  One burning eye in an armoured core, a toothed ring that spins around it,
#  two sickles folded underneath. No legs, so a small skeleton of its own:
#  body, eye, ring (turn it about its own length to spin it), arm and blade.
# ============================================================================
ID = "drone"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BD, EY, RG, AR, BL = "body", "eye", "ring", "arm.L", "blade.L"
C0 = vec(0, 0, .930)                          # middle of the core
S0, E0, W0 = vec(.140, -.128, .752), vec(.292, -.168, .540), vec(.300, -.262, .400)       # shoulder, elbow, root of the blade
flipu = lambda pts: [(a, -u) for a, u in pts]
ridge = lambda hgt, w=.5: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1) / w))


def surfaces():
    s = {}
    # the core lies along y: u = 0 is the top, 90 the side, 180 underneath
    s["core"] = Limb([(t, (0, t, .930 + z), a, b, c, n) for t, z, a, b, c, n in (
        (-.262, -.004, .060, .060, .060, 2.0), (-.246, -.003, .118, .114, .112, 2.0), (-.200, -.002, .186, .178, .172, 2.1), (-.130, .000, .234, .226, .216, 2.2), (-.045, .000, .258, .250, .240, 2.2),
        (.045, .000, .258, .250, .240, 2.2), (.130, .004, .238, .236, .216, 2.2), (.215, .010, .194, .198, .172, 2.2), (.290, .014, .146, .152, .130, 2.1), (.345, .016, .112, .114, .106, 2.0), (.365, .016, .060, .060, .060, 2.0))], front=(0, 0, 1))
    s["nozzle"] = Limb([(t, (0, t, .946), a, a, a, 2.0) for t, a in ((.325, .108), (.370, .120), (.420, .114), (.475, .088))], front=(0, 0, 1))
    s["hoop"] = Hoop(C0, (0, 1, 0), .452, .050, .042, 2.5)
    d = unit(E0 - S0)
    s["arm"] = Limb([(t, tuple(S0 + (E0 - S0) * t), a, a * 1.1, a, 2.2) for t, a in ((-.05, .040), (.25, .046), (.60, .042), (1.0, .036))])
    s["fore"] = Limb([(t, tuple(E0 + (W0 - E0) * t), a, a * 1.15, a, 2.2) for t, a in ((0, .034), (.45, .040), (1.0, .034), (1.25, .026))], front=(0, -1, -.6))
    s["back"] = d
    return s


def muscles(S):
    K, m = S["core"], []
    add = lambda path, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: m.append((path, r if callable(r) else belly(r, ends, peak), n, tw, lit))
    on_ = lambda s, tus, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: add(along(s, tus, r if callable(r) else belly(r, ends, peak)), r, n, tw, lit, ends, peak)
    for k, u in enumerate((14, 44, 74, 104, 134, 164)):
        on_(K, [(.040, u), (.150, u + 9), (.262, u + 2), (.338, u)], .030, 10, .16 * (-1) ** k, .8 * (k % 2), .6, .35)
        on_(K, [(-.040, u), (-.130, u - 7), (-.224, u)], .026, 9, .14, .8 * (k % 2 == 0), .6)
    X = unit(np.cross(E0 - S0, vec(0, 1, 0)))
    Yv = unit(np.cross(X, E0 - S0))
    for k in range(5):
        a = rad(72 * k + 20)
        o = X * math.cos(a) + Yv * math.sin(a)
        add([S0 + vec(-.050, .040, .040) + o * .010, S0 + (E0 - S0) * .30 + o * .022, S0 + (E0 - S0) * .72 + o * .018, E0 + o * .012], .0185, 7, .30, .7 * (k % 2), .6)
    for k in range(3):
        o = X * (k - 1) * .017
        add([S0 + (E0 - S0) * .74 + o - Yv * .010, E0 + vec(.006, .012, -.022) + o, E0 + (W0 - E0) * .72 + o], .0150, 7, .24, .5, .7)
    return m


# -------------------------------------------------------------------- core ---
def eye(M, S):
    """A burning lens behind a stepped bezel, under a heavy frown."""
    c = C0 + vec(0, -.172, -.002)
    B = Ball(c, (.104, .104, .104), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0))

    def iris(d):
        q, a = np.hypot(d.x, d.y) / .078, np.arctan2(d.y, d.x)
        fibre = .5 + .5 * np.sin(a * 46 + 2.2 * np.sin(a * 7) + q * 5)
        g = 1.0 * np.exp(-(q / .17) ** 2) + .10 * np.exp(-(q / .55) ** 2)
        g += (.18 + .34 * fibre) * np.exp(-((q - .56) / .13) ** 2) + .55 * np.exp(-((q - .74) / .016) ** 2)
        for k in range(12):                                             # tiny focus marks
            g += .5 * np.exp(-((np.angle(np.exp(1j * (a - rad(30 * k))))) / .035) ** 2) * (np.abs(q - .90) < .05)
        d.m["glow"] = np.clip(g, 0, 1).astype(np.float32)
        d.m["accent"] = np.exp(-(q / .15) ** 2).astype(np.float32)
    plate(M, B, (-54, 54), (-54, 54), .000, .002, "eye", EY, bev=.0008, step=.013, lip=.002, art=iris)
    f = vec(0, -1, 0)
    lathe(M, [(.0800, .066), (.0800, .078), (.0850, .084), (.0900, .084), (.0930, .076), (.1010, .076), (.1040, .070), (.1160, .066), (.1220, .054), (.1220, .030)], c, f, "steel", BD, 40, caps=(False, False))
    lathe(M, [(.0932, .0770), (.0970, .0790), (.1008, .0770)], c, f, "light", BD, 40, wear=False, caps=(False, False))
    for k in range(1, 7):                                               # shutter claws that hold the lens
        a = rad(45 * k + 22.5)
        o = vec(math.sin(a), 0, math.cos(a))
        horn(M, [(0, tuple(c + o * .116 + f * .064), .0100, .0075, .0075), (.45, tuple(c + o * .094 + f * .089), .0082, .0065, .0060), (1, tuple(c + o * .066 + f * .083), .0012, .0016, .0016)], "deep", BD, 10, 6, front=tuple(o), sharp=1.7)


def shell(M, S):
    """Overlapping plates: a frowning mask in front, a segmented carapace behind."""
    K = S["core"]
    kw = dict(bev=.0040, step=.0225, lip=.010)
    # under layer closes the gaps; light leaks between it and the shell
    plate(M, K, (-.216, -.052), (-176, 176), .001, .005, "deep", BD, bev=.0024, step=.036, lip=.006, art=art_shell(0, .002))
    # brow: one thick plate, split by a keel, hanging over the eye
    plate(M, K, (-.236, -.050), (-68, 68), .0110, .0150, "shell", BD, eb=(.5,), T0=[(0, -.140), (.10, -.172), (.20, -.208), (.30, -.238), (.40, -.248), (.5, -.252), (.60, -.248), (.70, -.238), (.80, -.208), (.90, -.172), (1, -.140)], T1=[(0, -.062), (.5, -.044), (1, -.062)],
          h=lambda a, b: .020 * max(0.0, 1 - abs(2 * b - 1) / .34) * (1 - .55 * a) + .010 * (1 - a) ** 2, art=art_shell(.0074, .0030, .0170, inlay=[[(-.93, -.10), (-.55, -.42), (-.12, -.60)], [(.93, -.10), (.55, -.42), (.12, -.60)]], songs=[dict(pts=[(-.86, .30), (-.55, .05), (-.16, .42)], lines=5, gap=.0062, notes=7, lit=2), dict(pts=[(.86, .30), (.55, .05), (.16, .42)], lines=5, gap=.0062, notes=7, lit=1)],
                                                                                                                             cracks=[((.34, -.66), 62, .100, .0024, 7)], more=lambda d: d.bolts(.0165, .0050)), **kw)
    # crest: a narrow second plate riding the keel, with a slit of light either side
    plate(M, K, (-.232, -.062), (-15, 15), .0400, .0095, "deep", BD, bev=.0032, step=.0170, lip=.010, eb=(.5,), T0=[(0, -.176), (.5, -.236), (1, -.176)], T1=[(0, -.070), (.5, -.058), (1, -.070)], U0=[(0, -6), (.45, -15), (1, -11)], U1=[(0, 6), (.45, 15), (1, 11)], h=ridge(.0075, .9), art=art_shell(.0056, .0026, slots=[(-.42, .10, .012, .046, 5, 0), (.42, .10, .012, .046, 5, 0)], more=lambda d: d.bolts(.0110, .0036)))
    for q in (-1, 1):
        seam(M, K, [(-.200, 9 * q), (-.140, 17 * q), (-.066, 13 * q)], .0400, .0026, "light", BD, False, 14, 6)
    # lids: three thin leaves closing over the eye from above and below
    for k in range(3):
        for u, w in ((0, 58 - 9 * k), (180, 46 - 8 * k)):
            plate(M, K, (-.236 + .012 * k, -.150), (u - w, u + w), -.004 - .0075 * k, .0040, "steel" if k % 2 else "deep", BD, bev=.0014, step=.0300, lip=.004, T0=[(0, -.190 + .008 * k), (.5, -.238 + .010 * k), (1, -.190 + .008 * k)], art=art_shell(.0040, .0020))
    # cheeks: two blades either side, hooked forward
    plate(M, K, (-.226, -.050), (72, 116), .0090, .0140, "shell", BD, mirror=True, sided=True, eb=(.5,), T0=[(0, -.142), (.25, -.196), (.55, -.230), (1, -.190)], T1=[(0, -.058), (1, -.058)], h=ridge(.014, .9),
          art=lambda d: art_shell(.0064, .0028, slots=[(-.42, .35, .030, .030, 4, 0)], grooves=[[(.40, -.6), (.46, .8)]], cracks=[((.3, .1), -80, .070, .0018, 5)] if d.side < 0 else (), more=lambda d: d.bolts(.0140, .0044))(d), **kw)
    # chin: twin guard plates and a breathing slot
    plate(M, K, (-.222, -.050), (120, 176), .0080, .0130, "deep", BD, mirror=True, T0=[(0, -.186), (.6, -.222), (1, -.214)], h=lambda a, b: .008 * math.sin(math.pi * a), art=art_shell(.0060, .0026, slots=[(.1, .1, .050, .050, 6, 0)], more=lambda d: d.bolts(.0135, .0042)), **kw)
    for u in (70, 118):                                                 # light in the seams
        seam(M, K, [(-.200, u), (-.130, u), (-.056, u)], .0080, .0030, "light", BD, True, 14, 6)
    # bearing track for the ring
    lathe(M, [(.250, -.046), (.268, -.040), (.268, -.020), (.260, -.014), (.260, .014), (.268, .020), (.268, .040), (.250, .046)], C0, (0, 1, 0), "deep", BD, 56, caps=(False, False))
    for y in (-.0100, .0100):
        lathe(M, [(.2602, y - .0030), (.2630, y), (.2602, y + .0030)], C0, (0, 1, 0), "light", BD, 56, wear=False, caps=(False, False))
    # carapace: four slats down the back, long flank plates, belly plates
    for k in range(4):
        a, w = .050 + .064 * k, 40 - 4 * k
        plate(M, K, (a, a + .086), (-w, w), .0150 - .0022 * k, .0125, ("shell", "deep")[k % 2], BD, eb=(.5,), T0=[(0, a + .012), (.5, a - .002), (1, a + .012)], T1=[(0, a + .070), (.30, a + .080), (.5, a + .108), (.70, a + .080), (1, a + .070)], h=ridge(.013, .8), art=art_shell(.0056, .0026), **kw)
    plate(M, K, (.050, .300), (44, 106), .0090, .0145, "shell", BD, mirror=True, sided=True, eb=(.42,), T1=[(0, .250), (.42, .322), (1, .262)], U0=[(0, 44), (.6, 40), (1, 52)], h=lambda a, b: .013 * max(0.0, 1 - abs(b - .42) / .42) * math.sin(math.pi * min(1, .15 + .85 * a)),
          art=lambda d: art_shell(.0072, .0030, songs=[dict(pts=[(-.55, -.80), (-.30, -.10), (-.48, .62)], lines=5, gap=.0066, notes=9, lit=2, fan=.7)], slots=[(.52, -.30, .034, .060, 6, 0)], cracks=[((.0, .75), -100, .130, .0024, 8)] if d.side > 0 else [((.5, .4), 200, .070, .0017, 5)], more=lambda d: d.bolts(.0160, .0050))(d), **kw)
    plate(M, K, (.050, .285), (112, 176), .0070, .0130, "deep", BD, mirror=True, T1=[(0, .262), (.5, .300), (1, .262)], h=lambda a, b: .006 * math.sin(math.pi * a), art=art_shell(.0064, .0028, slots=[(0, .1, .046, .080, 8, 0)], more=lambda d: d.bolts(.0140, .0044)), **kw)
    for u in (42, 109):
        seam(M, K, [(.060, u), (.160, u), (.262, u)], .0085, .0030, "light", BD, True, 16, 6)
    # belly: sensor cluster between the arms
    p, x, y, n = on(K, -.110, 180, .012)
    lathe(M, [(.040, -.004), (.040, .010), (.034, .018), (.026, .018), (.024, .010), (.004, .010)], p, n, "steel", BD, 24)
    for k in range(3):
        a = rad(120 * k + 90)
        lathe(M, [(.0080, .008), (.0080, .0145), (.0052, .0180), (.0008, .0190)], p + (x * math.cos(a) + y * math.sin(a)) * .0125, n, "light", BD, 10, wear=False)


def tail(M, S):
    """Thruster: a clenched ring of petals round a white-hot throat."""
    Z, o, ax = S["nozzle"], vec(0, .325, .946), vec(0, 1, 0)
    lathe(M, [(.112, -.030), (.126, -.022), (.130, .000), (.130, .012), (.121, .018), (.121, .026), (.130, .032), (.130, .046), (.118, .052)], o, ax, "deep", BD, 36, caps=(False, False))
    lathe(M, [(.1212, .0185), (.1245, .0220), (.1212, .0255)], o, ax, "light", BD, 36, wear=False, caps=(False, False))
    for k in range(4):
        u = 22.5 + 45 * k
        plate(M, Z, (.366, .476), (u - 20.5, u + 20.5), .0020, .0105, ("shell", "deep")[k % 2], BD, bev=.0034, step=.0200, lip=.006, mirror=True, T1=[(0, .452), (.5, .486), (1, .452)], h=ridge(.0060, .8), art=art_shell(.0046, .0024, grooves=[[(0, -.5), (0, .6)]]))
    lathe(M, [(.104, .046), (.108, .090), (.086, .142), (.078, .142), (.082, .100), (.070, .050), (.050, .036)], o, ax, "steel", BD, 32, caps=(False, False))
    lathe(M, [(.0720, .0520), (.0500, .0600), (.0200, .0660), (.0010, .0680)], o, ax, "light", BD, 28, wear=False)
    for k in range(3):
        lathe(M, [(.0800 - .004 * k, .072 + .020 * k), (.0760 - .004 * k, .075 + .020 * k), (.0800 - .004 * k, .078 + .020 * k)], o, ax, "light", BD, 28, wear=False, caps=(False, False))
    # feed cables looping from the carapace into the nozzle
    for a0, a1, r, lit in ((58, 62, .0130, .35), (128, 120, .0120, 0.0)):
        K = S["core"]
        a, b = K.P(.205, a0) + K.N(.205, a0) * .018, Z.P(.352, a1) + Z.N(.352, a1) * .008
        cable(M, [a, a + K.N(.205, a0) * .050 + vec(0, .030, 0), (a + b) / 2 + K.N(.25, (a0 + a1) / 2) * .062 + vec(0, .030, 0), b + Z.N(.352, a1) * .040, b], r, "hose", BD, 10, .0074, 1.25, mirror=True, light=lit, gap=.0150)
        for p, n in ((a, K.N(.205, a0)), (b, Z.N(.352, a1))):
            lathe(M, [(r * 1.55, -.012), (r * 1.55, .004), (r * 1.25, .008), (r * 1.06, .008)], p, n, "deep", BD, 14, True)


def fins(M, S):
    """Swept blades, sharp enough to use."""
    horn(M, [(0, (0, .095, 1.150), .0170, .080, .090), (.28, (0, .160, 1.250), .0140, .074, .082), (.62, (0, .278, 1.372), .0095, .052, .060), (.88, (0, .392, 1.462), .0055, .026, .032), (1, (0, .456, 1.500), .0010, .004, .005)], "shell", BD, 14, 16, front=(0, -1, .55), sharp=1.35)
    horn(M, [(0, (0, .250, 1.120), .0120, .040, .050), (.45, (0, .330, 1.200), .0085, .034, .040), (1, (0, .452, 1.268), .0010, .004, .005)], "deep", BD, 12, 10, front=(0, -1, .7), sharp=1.35)
    horn(M, [(0, (.205, .125, 1.045), .0140, .066, .074), (.35, (.300, .190, 1.105), .0112, .056, .064), (.72, (.425, .315, 1.170), .0070, .032, .040), (1, (.530, .440, 1.205), .0010, .004, .005)], "shell", BD, 14, 14, True, front=(.4, -1, 0), sharp=1.35)
    horn(M, [(0, (.200, .130, .822), .0130, .056, .064), (.40, (.290, .210, .760), .0100, .044, .052), (1, (.440, .400, .668), .0010, .004, .005)], "steel", BD, 14, 12, True, front=(.4, -1, 0), sharp=1.35)
    for p, n in ((vec(0, .118, 1.168), vec(0, .3, 1)), (vec(.212, .130, 1.050), vec(.8, .2, .5)), (vec(.206, .135, .818), vec(.8, .2, -.5))):      # clamps at the roots
        c = p - unit(n) * .012
        for s in ((True,) if p[0] else (False,)):
            box(M, (c, unit(np.cross(vec(0, 1, 0), n)), vec(0, 1, 0), unit(n)), (.050, .128, .044), "deep", BD, .0085, 2, taper=(.62, .90), mirror=s)


# -------------------------------------------------------------------- ring ---
def ring(M, S):
    """Eight toothed segments on a wire of light, carried on four turbine spokes."""
    Q, N_ = S["hoop"], 8
    tube(M, [Q.C(t, 0) for t in range(0, 361, 15)], .0125, "light", RG, 8, 57, caps=(False, False))
    lathe(M, [(.278, -.026), (.298, -.026), (.304, -.018), (.304, .018), (.298, .026), (.278, .026), (.273, .018), (.273, -.018), (.278, -.026)], C0, (0, 1, 0), "steel", RG, 56, caps=(False, False))
    for k in range(N_):
        a, b = 45 * k + 4.5, 45 * k + 40.5
        m = (a + b) / 2
        plate(M, Q, (a, b), (-112, 112), .0000, .0110, "shell", RG, bev=.0036, step=.0210, lip=.008, eb=(.5,), T0=[(0, a + 3.0), (.5, a - 1.5), (1, a + 3.0)], T1=[(0, b), (.5, b - 4.0), (1, b)], h=ridge(.0120, .55), seed=70 + k,
              art=art_shell(.0062, .0028, songs=[dict(pts=[(-.52, -.80), (-.44, 0), (-.52, .80)], lines=4, gap=.0054, notes=7, lit=2)], cracks=[((.44, .5), -95, .080, .0019, 5)] if k in (1, 4, 6) else (), more=lambda d: d.bolts(.0130, .0042)))
        plate(M, Q, (a + 2, b - 2), (118, 242), -.001, .0085, "deep", RG, bev=.0028, step=.0260, lip=.006, seed=90 + k % 3, art=art_shell(.0050, .0022, slots=[(0, 0, .024, .060, 6, 0)]))
        plate(M, Q, (a + 7, b - 8), (-40, 40), .0118, .0075, "deep", RG, bev=.0026, step=.0200, lip=.007, eb=(.5,), T0=[(0, a + 12), (.5, a + 6), (1, a + 12)], T1=[(0, b - 8), (.5, b - 13), (1, b - 8)], h=ridge(.0125, .75), seed=110 + k % 4, art=art_shell(.0050, .0024, slots=[(0, -.25, .030, .070, 7, 0)], more=lambda d: d.bolts(.0100, .0034)))
        # tooth at the leading end, a clamp at each joint
        t, r = a + 1.5, Q.R + Q.ra
        p = lambda deg, out: tuple(Q.c + Q.dir(deg) * (r + out))
        horn(M, [(0, p(t + 9, -.006), .0130, .020, .020), (.40, p(t + 1, .012), .0105, .0165, .0165), (.76, p(t - 6.5, .036), .0062, .0095, .0100), (1, p(t - 11.5, .058), .0008, .0020, .0020)], "steel", RG, 12, 9, front=tuple(Q.dir(t)), sharp=1.45)
        for y in (-1, 1):
            box(M, (Q.C(45 * k, 0) + Q.a * y * .030, Q.along(45 * k), Q.dir(45 * k), Q.a), (.052, .040, .016), "bronze", RG, .0040, 1)
        for j in (-3.0, -1.0, 1.0, 3.0):                                # ribs of the wire between the clamps
            lathe(M, [(.0120, -.0036), (.0200, -.0036), (.0215, 0), (.0200, .0036), (.0120, .0036)], Q.C(45 * k + j, 0), Q.along(45 * k + j), "deep", RG, 12, caps=(False, False))
    for k in range(4):                                                  # spokes, bent like fan blades
        t = 90 * k
        c = lambda deg, R, y: tuple(Q.c + Q.dir(deg) * R + Q.a * y)
        horn(M, [(0, c(t + 26, .296, .000), .0100, .036, .036), (.35, c(t + 16, .338, .003), .0088, .030, .030), (.70, c(t + 5, .384, .000), .0082, .027, .027), (1, c(t, .428, .000), .0095, .022, .022)], "deep", RG, 12, 11, front=tuple(Q.along(t + 12) + Q.a * .55), sharp=1.5)


# -------------------------------------------------------------------- arms ---
def arms(M, S):
    A, F = S["arm"], S["fore"]
    K = S["core"]
    ax = unit(vec(.62, -.30, .46))                                       # hinge line of the elbow
    ax = unit(ax - unit(W0 - E0) * np.dot(ax, unit(W0 - E0)))
    # shoulder: socket collar on the core, ball inside it
    n0 = unit(S0 - C0 - vec(0, -.060, 0))
    lathe(M, [(.066, -.030), (.074, -.018), (.074, -.002), (.066, .008), (.056, .008), (.052, -.004), (.040, -.010)], S0 - n0 * .006, n0, "steel", BD, 28, True, caps=(False, False))
    lathe(M, [(.0662, -.0010), (.0690, .0030), (.0662, .0070)], S0 - n0 * .002, n0, "light", BD, 28, True, wear=False, caps=(False, False))
    lathe(M, [(.0050, -.050), (.030, -.042), (.044, -.022), (.049, .000), (.044, .022), (.030, .040), (.006, .049)], S0, n0, "deep", AR, 20, True)
    # upper arm: outer blade plate, inner strip
    w = [(0, 40), (.30, 74), (.72, 66), (1, 26)]
    plate(M, A, (.10, .88), (-74, 74), .0040, .0095, "shell", AR, bev=.0032, step=.0190, lip=.006, mirror=True, sided=True, eb=(.5,), U0=[(a, 62 - q) for a, q in w], U1=[(a, 62 + q) for a, q in w], h=ridge(.0095, .8),
          art=lambda d: art_shell(.0052, .0025, songs=[dict(pts=[(-.35, -.75), (-.25, 0), (-.32, .7)], lines=4, gap=.0050, notes=6, lit=1)], cracks=[((.3, -.2), 80, .060, .0017, 4)] if d.side > 0 else (), more=lambda d: d.bolts(.0110, .0038))(d))
    w = [(0, 26), (.40, 50), (1, 24)]
    plate(M, A, (.18, .82), (-50, 50), .0030, .0080, "deep", AR, bev=.0028, step=.0220, lip=.005, mirror=True, U0=[(a, 236 - q) for a, q in w], U1=[(a, 236 + q) for a, q in w], art=art_shell(.0046, .0022, slots=[(0, 0, .022, .040, 4, 0)]))
    horn(M, [(0, tuple(A.P(.30, 80) + A.N(.30, 80) * .010), .0085, .022, .022), (.5, tuple(A.P(.10, 80) + A.N(.10, 80) * .032), .0062, .015, .015), (1, tuple(A.P(-.10, 80) + A.N(-.10, 80) * .072), .0008, .002, .002)], "steel", AR, 10, 8, True, front=(0, -1, 0), sharp=1.5)
    hinge(M, E0, ax, .0430, .0400, BL)
    # ram along the outside of the elbow
    a, b = A.P(.42, 150) + A.N(.42, 150) * .012, F.P(.78, 170) + F.N(.78, 170) * .010
    d, L = unit(b - a), float(np.linalg.norm(b - a))
    lathe(M, [(.0070, 0), (.0100, .004), (.0100, L * .50), (.0125, L * .52), (.0125, L * .58), (.0064, L * .60)], a, d, "deep", AR, 12, True)
    tube(M, [a + d * L * .48, a + d * L * .78, b], .0054, "steel", AR, 8, 3, mirror=True, weights=lambda f: {AR: 1.0} if f <= 0 else {BL: 1.0} if f >= 1 else {AR: 1 - f, BL: f}, caps=(False, False))
    for p, bn in ((a, AR), (b, BL)):
        lathe(M, [(.0060, -.0130), (.0115, -.0110), (.0115, .0110), (.0060, .0130)], p, ax, "steel", bn, 12, True)
    # blade housing: two half shells with light between them
    for u0, u1 in ((-82, 78), (98, 262)):
        plate(M, F, (.18, 1.18), (u0, u1), .0030, .0090, "shell" if u0 < 0 else "deep", BL, bev=.0030, step=.0180, lip=.006, mirror=True, T0=[(0, .26), (.5, .14), (1, .26)], T1=[(0, 1.02), (.5, 1.26), (1, 1.02)], h=ridge(.0070, .8), art=art_shell(.0048, .0024, cracks=[((0, .2), -80, .046, .0015, 4)] if u0 < 0 else (), more=lambda d: d.bolts(.0110, .0036)))
    # the sickle: a long hooked blade, a back spine, and a barb on the inside
    P = [(0, tuple(W0 + vec(-.002, .006, .012)), .0120, .030, .030), (.16, (.312, -.318, .330), .0125, .043, .040), (.38, (.318, -.372, .222), .0112, .044, .040), (.60, (.282, -.386, .118), .0092, .037, .032), (.80, (.214, -.356, .044), .0066, .022, .018), (.93, (.146, -.306, .010), .0038, .012, .010), (1, (.092, -.256, .000), .0008, .002, .002)]
    horn(M, P, "steel", BL, 16, 30, True, front=(.5, -1, -.35), sharp=1.30)
    c = [vec(*q[1]) for q in P]
    f = unit(vec(.5, -1, -.35))
    horn(M, [(0, tuple(c[0] + f * .030), .0100, .012, .014), (.35, tuple(c[1] + f * .036), .0115, .013, .016), (.75, tuple(c[2] + f * .036), .0095, .011, .014), (1, tuple(c[3] + f * .031), .0010, .002, .003)], "shell", BL, 12, 15, True, front=tuple(f), sharp=1.7)
    horn(M, [(0, tuple(c[1] - f * .024), .0080, .020, .018), (.5, tuple(c[1] - f * .064 + vec(-.006, 0, -.022)), .0055, .013, .012), (1, tuple(c[1] - f * .098 + vec(-.018, 0, -.068)), .0008, .002, .002)], "steel", BL, 12, 9, True, front=(0, 0, 1), sharp=1.35)
    # cables from the chin into the arms
    for u, r, lit in ((150, .0115, .3), (118, .0100, 0.0)):
        a = K.P(-.165, u) + K.N(-.165, u) * .016
        b = A.P(.62, 300) + A.N(.62, 300) * .008
        cable(M, [a, a + K.N(-.165, u) * .046, (a + b) / 2 + vec(.010, -.052, -.030), b + A.N(.62, 300) * .034, b], r, "hose", BD, 10, .0072, 1.25, mirror=True, weights=lambda f: {BD: 1 - f, AR: f} if 0 < f < 1 else {BD if f <= 0 else AR: 1.0}, light=lit, gap=.0145)
        lathe(M, [(r * 1.6, -.010), (r * 1.6, .004), (r * 1.28, .008), (r * 1.06, .008)], a, K.N(-.165, u), "deep", BD, 14, True)


# ----------------------------------------------------------------- colours ---
def drone_materials():
    return cyber_materials(shell=((.074, .020, .015), (.158, .050, .036)), deep=((.018, .011, .011), (.042, .026, .025)), steel=((.128, .108, .104), (.255, .225, .215)), bronze=((.110, .048, .026), (.250, .125, .070)),
                           shine=(.50, .43, .40), oil=(.085, .022, .050), burnt=(.036, .012, .006), dust=(.078, .066, .058), dusty=.20, cable=((.0085, .0075, .0078), (.024, .020, .020), (.082, .070, .068)), glow=(.66, .040, .009), core=(1.0, .30, .085))


def build_drone():
    new_scene("Husk Drone")
    CANVASES.reset()
    mats = drone_materials()
    S = surfaces()
    sinew, sinew_hi = cable_body(muscles(S), [(S["core"], -.232, .338, -.020, 38, False)], mats, voxel=.0125)
    X, Y = Mesh(), Mesh()
    eye(X, S)
    shell(X, S)
    tail(X, S)
    fins(X, S)
    ring(Y, S)
    arms(Y, S)
    core, moving = X.build("Core", mats), Y.build("Moving", mats)
    log("armour modelled")
    sets = {"drone_core": [(core["hard"], None)], "drone_limbs": [(moving["hard"], None), (sinew, sinew_hi)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    assert all(o in every for q in (core, moving) for o in q.values()), "a part was left out of the texture sets"
    CANVASES.finish(every, mats.values())
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    tip = vec(.092, -.256, .0)
    rig = machine_rig("Drone", [("root", None, (0, 0, 0), (0, .20, 0)), (BD, "root", C0, C0 + vec(0, 0, .25)), (EY, BD, C0 + vec(0, -.172, 0), C0 + vec(0, -.300, 0)), (RG, BD, C0, C0 + vec(0, .30, 0)), (AR, BD, S0, E0), (BL, AR, E0, tip)])

    def w(p):
        seg = lambda a, b: float(np.linalg.norm(p - a - (b - a) * min(max(float((p - a) @ (b - a)) / float((b - a) @ (b - a)), 0), 1)))
        arm = float(smooth(.085, .050, seg(S0 + (E0 - S0) * .10, E0))) if p[1] < -.05 else 0.0
        fore = float(smooth(-.010, .014, (p - E0) @ unit(W0 - E0))) * arm if arm else 0.0
        return {BD: 1 - arm, AR: arm - fore, BL: fore}
    weigh(sinew, w)
    x, y = (1, 0, 0), (0, 1, 0)
    POSES[:] = [{}, {RG: [(y, 15)]}, {RG: [(y, 30)], AR: [(x, -40)], BL: [(x, 45)], "arm.R": [(x, 30)], "blade.R": [(x, -40)], EY: [(x, 12)]}, {RG: [(y, 22)], "arm.R": [(x, -55), (y, 20)], "blade.R": [(x, 60)], AR: [(y, 30)], EY: [((0, 0, 1), 15)]}]
    return dict(rig=rig, sets=sets, mats=mats, cull=("none",), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_drone(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
