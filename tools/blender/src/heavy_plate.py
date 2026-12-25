# ============================================================================
#  HEAVY PLATE - the heaviest armour set: overlapping steel lames, broad shoulders, armoured neck, great boots.
# ============================================================================
ID = "heavy_plate"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(age=.4)                                                      # nobody sees the wearer's face
IRIS = ((.035, .070, .085), (.14, .23, .26))
SUIT = dict(base=((.026, .026, .029), (.050, .050, .055)), trim=((.040, .020, .014), (.066, .034, .024)), third=((.016, .017, .019), (.030, .032, .035)), band=((.150, .014, .014), (.230, .026, .022)), mark=(.50, .47, .40), thread=(.20, .17, .13), soil=.55, lift=1.8)
BELT = 1.028


# ------------------------------------------------------------------- cloth ---
def trunk_art(d):
    quilt(d, .034, .0036, None, d.z * 0 - 1)                             # padded arming coat under the steel


def leg_art(d):
    z = d.z
    quilt(d, .034, .0036, None, .60 - z)
    for x in (.150, -.150):
        seam(d, np.abs(d.x - x), z, twin=True)


def sleeve_art(d):
    quilt(d, .030, .0034, None, np.abs(d.z - .15) - .16)


# ------------------------------------------------------------------ recipes ---
def lame(d, both=False):
    """Edge of one overlapping steel strip: rolled rim, rivets at the ends, a worn line where the next one rubs."""
    d.raise_(d.rim - .0034, .0010, .0014)
    d.paint("trim", d.rim - .0030)
    for s in (-1, 1):
        for k in ((-.2, .2) if d.t > .06 else (0,)):
            d.bolt(s * (d.w / 2 - .0130), k * d.t, .0034)
    d.dents(3)


def ridge(b, w=.5, k=1.6):
    return max(0.0, 1 - abs(2 * b - 1) / w) ** k


# ------------------------------------------------------------------ helmet ---
def heavy_helmet(M):
    """Closed steel helm: keeled face, one narrow slit, riveted brow, breathing slots."""
    B, cy = "DEF-spine.006", -.026
    H = Limb([(z, (0, y, z), a, f, b, n) for z, y, a, f, b, n in (
        (1.560, cy, .088, .110, .098, 2.1), (1.595, cy, .102, .130, .110, 2.15), (1.640, cy, .1120, .1420, .1180, 2.2), (1.695, cy, .1165, .1440, .1240, 2.2), (1.750, cy, .1170, .1390, .1260, 2.2),
        (1.800, cy, .1110, .1260, .1200, 2.15), (1.840, cy, .0950, .1040, .1040, 2.05), (1.870, cy, .0700, .0750, .0760, 2.0), (1.890, cy, .0380, .0400, .0410, 2.0), (1.898, cy, .0080, .0080, .0080, 2.0))])
    D = Ray(H, (0, cy, 1.725))
    M.density = .55
    grid_tube(M, loft(H, 1.572, 1.890, 20, 34, -.007), "dark", B)
    M.density = 1.55
    side = lambda b: abs(2 * b - 1)
    dip = lambda b: -.0130 * max(0.0, 1 - side(b) / .36) + .0060 * side(b) ** 1.5     # a crisp V under the keel, rising toward the ears
    plate(M, H, (1.7300, 1.7430), (-70, 70), -.0040, .003, "visor", B, bev=.0009, step=.013, lip=.002, T0=lambda b: 1.7300 + dip(b), T1=lambda b: 1.7425 + dip(b), art=lambda d: d.paint("glow", .0012 - d.rim, 1.0, .0050))
    # face plate: a broad keel, slots for breath, a rolled edge along the slit
    keel = lambda a, b: .0200 * ridge(b, .62, 1.25) * (1 - .25 * a)
    plate(M, H, (1.600, 1.7290), (-80, 80), .0040, .0120, "gun", B, bev=.0036, step=.015, lip=.009, h=keel, T0=[(0, 1.640), (.18, 1.616), (.38, 1.604), (.5, 1.592), (.62, 1.604), (.82, 1.616), (1, 1.640)], T1=lambda b: 1.7290 + dip(b),
          art=lambda d: (art_jog(.0075, .0038, .0030, slots=[(s * x, y, .0062, .022, 1, 0) for s in (-1, 1) for x, y in ((.13, .40), (.21, .40), (.29, .40), (.37, .40), (.17, -.02), (.25, -.02), (.33, -.02))], cuts=[[(-1, .28), (-.56, .28), (-.52, -1)], [(1, .28), (.56, .28), (.52, -1)]])(d),
                         d.raise_(np.abs(d.t / 2 - d.y - .0110) - .0040, .0016, .0014)))
    # steel under-shell at the temples: what shows between the plates is armour, not a hole
    plate(M, H, (1.600, 1.8250), (76, 124), -.0050, .0075, "gun", B, bev=.0020, step=.018, lip=.004, mirror=True, art=lambda d: (art_jog(0, 0, 0, slots=[(0, .60, .024, .016, 4, 0)], cuts=[[(-1, .40), (1, .40)]])(d), [d.bolt(x * d.w / 2, .52 * d.t / 2, .0021) for x in (-.5, .5)]))
    # brow: heavy overhang carried back to the ears
    gilded(M, H, (1.7440, 1.7860), (-84, 84), .0060, .0150, "gun", B, bev=.0036, step=.016, lip=.008, back=True, h=lambda a, b: .0130 * ridge(b, .5, 1.3) * (1 - .5 * a), T0=lambda b: 1.7425 + dip(b), T1=[(0, 1.766), (.25, 1.784), (.42, 1.792), (.5, 1.806), (.58, 1.792), (.75, 1.784), (1, 1.766)], art=art_jog(.0085, .0036, 0, rivet=.021))
    # skull: two halves under a comb with a crimson inlay
    for m in (True,):
        plate(M, D, (26, 170), (6, 66), .0040, .0110, "gun", B, bev=.0036, step=.018, lip=.009, mirror=m, sided=True, U0=[(0, 5), (1, 5)], U1=[(0, 44), (.16, 60), (.42, 66), (.56, 56), (.72, 60), (1, 44)],
              art=lambda d: (art_jog(.0085, .0040, .0030, cuts=[[(-1, .06), (.10, .06), (.34, -.10), (1, -.10)]])(d), d.text("IX", -.10 * d.w, -.26 * d.t, .0220, -90) if d.side < 0 else None))
    comb = lambda a, b: .0240 * math.sin(math.pi * min(1, .10 + .86 * a)) ** .8 * ridge(b, 1.0, .75)
    def comb_art(d):
        art_jog(.0052, .0026, 0)(d)
        d.paint("accent", np.maximum(np.abs(d.x) - .0048, np.abs(d.y) - d.t * .40))
        for k in (-.36, -.12, .12, .36):
            d.groove(np.abs(d.y - k * d.t), .0014, .0013)
    plate(M, D, (28, 186), (-9, 9), .0110, .0080, "enamel", B, bev=.0026, step=.015, lip=.006, h=comb, U0=[(0, -5), (.12, -9), (.8, -10), (1, -6)], U1=[(0, 5), (.12, 9), (.8, 10), (1, 6)], art=comb_art)
    # cheeks, nape and sliding neck lames
    plate(M, H, (1.625, 1.758), (82, 122), .0070, .0110, "enamel", B, bev=.0034, step=.017, lip=.007, mirror=True, T0=[(0, 1.650), (.5, 1.634), (1, 1.640)], art=art_jog(.0075, .0036, .0028, cuts=[[(-1, -.45), (1, -.45)]]))
    plate(M, H, (1.660, 1.770), (118, 242), .0050, .0100, "gun", B, bev=.0034, step=.020, lip=.008, T1=[(0, 1.752), (.3, 1.770), (.7, 1.770), (1, 1.752)], art=art_jog(.0080, .0038, .0030, slots=[(0, .1, .050, .030, 5, 0)]))
    for k in range(3):
        z = 1.600 + .0220 * k
        plate(M, H, (z, z + .032), (112, 248), .0180 - .0058 * k, .0070, "gun" if k != 1 else "enamel", B, bev=.0026, step=.019, lip=.006, h=lambda a, b: .0020 * (1 - a), art=lame)
    # pivots
    p, x, y, n = on(H, 1.732, 96, .0170)
    lathe(M, [(.0300, -.010), (.0300, .003), (.0265, .0075), (.0200, .0075), (.0190, .0045), (.0130, .0045), (.0120, .0100), (.0080, .0130), (.0020, .0135)], p, n, "gun", B, 26, True)
    lathe(M, [(.0188, .0040), (.0188, .0066), (.0166, .0066), (.0166, .0040)], p, n, "light", B, 24, True, wear=False, caps=(False, False))
    for a in range(6):
        k = rad(60 * a)
        lathe(M, [(.0026, .006), (.0026, .0094), (.0012, .0102)], p + (x * math.cos(k) + y * math.sin(k)) * .0232, n, "brass", B, 6, True, wear=False)
    # aerial on the left
    o = p + n * .006 + vec(0, .020, .010)
    for off, tip, r in ((vec(0, 0, 0), vec(.008, .050, .150), .0032), (vec(0, .012, -.006), vec(.010, .036, .074), .0024)):
        tube(M, [o + off, o + off + vec(.002, .012, .045), o + off + tip], [(0, r), (.35, r * .7), (1, r * .42)], "gun", B, 6, 9)
        lathe(M, [(r * 2.0, -.004), (r * 2.0, .014), (r * 1.3, .019)], o + off, (0, .2, 1), "gun", B, 10)
        lathe(M, [(.0024, -.002), (.0030, .004), (.0012, .008)], o + off + tip, tip, "light", B, 6, wear=False)
    M.density = 1.0
    return H


# ------------------------------------------------------------------- torso ---
def armoured_neck(M):
    """Gorget: three lames stacked round the neck and a tall bevor in front of the chin."""
    CH = CH_
    G = Limb([(1.44, (0, -.006, 1.44), .165, .148, .138, 2.15), (1.50, (0, -.012, 1.50), .142, .150, .126, 2.1), (1.56, (0, -.020, 1.56), .131, .158, .122, 2.05), (1.70, (0, -.024, 1.70), .134, .168, .126, 2.05)])
    lean = lambda u, k=.040: -k * math.cos(rad(u))
    grid_tube(M, [[G.P(t + lean(u), u) - G.N(t + lean(u), u) * .006 for u in np.linspace(0, 360, 41)[:-1]] for t in np.linspace(1.500, 1.590, 7)], "dark", CH, (False, False))
    full = lambda b, z: z + lean(-176 + 352 * b)
    M.density = 1.25
    for k, (z, off, mat) in enumerate(((1.4900, .0170, "gun"), (1.5200, .0092, "enamel"), (1.5500, .0015, "gun"))):
        plate(M, G, (z, z + .046), (-176, 176), off, .0095, mat, CH, bev=.0034, step=.022, lip=.008, back=True, T0=lambda b, z=z: full(b, z), T1=lambda b, z=z: full(b, z + .046), h=lambda a, b: .0025 * (1 - a) ** 1.4,
              art=lambda d: (d.raise_(d.rim - .0040, .0011, .0014), d.paint("trim", d.rim - .0036), d.rivets(.0105, .034), d.dents(5)))
    # clasp over the joint of the lowest lame
    plate(M, G, (1.5280, 1.5790), (172.5, 187.5), .0190, .0065, "gun", CH, bev=.0022, step=.014, lip=.004, art=lambda d: (d.raise_(d.rim - .0036, .0009, .0012), d.bolt(0, .26 * d.t, .0030), d.bolt(0, -.26 * d.t, .0030)))
    # bevor: rises in front of the jaw
    gilded(M, G, (1.505, 1.640), (-66, 66), .0190, .0120, "gun", CH, bev=.0042, step=.020, lip=.012, back=True, T0=[(0, 1.540), (.25, 1.505), (.5, 1.488), (.75, 1.505), (1, 1.540)], T1=[(0, 1.590), (.14, 1.622), (.34, 1.632), (.5, 1.620), (.66, 1.632), (.86, 1.622), (1, 1.590)],
          h=lambda a, b: .0160 * ridge(b, .7, 1.2) + .0040 * a, art=art_jog(.0100, .0046, .0034, cuts=[[(-.36, -1), (-.36, 1)], [(.36, -1), (.36, 1)]], slots=[(s * .62, .10, .026, .026, 4, 0) for s in (-1, 1)]))
    # nape guard
    gilded(M, G, (1.560, 1.680), (112, 248), .0120, .0110, "enamel", CH, bev=.0040, step=.022, lip=.012, back=True, T1=[(0, 1.640), (.25, 1.668), (.5, 1.680), (.75, 1.668), (1, 1.640)], h=lambda a, b: .0100 * a ** 1.5, art=art_jog(.0095, .0044, .0034, accent=((-1, -.30), (1, -.30), .0050)))
    M.density = 1.0


def heavy_torso(D, M, T, K):
    CH, AB, LO = CH_, "DEF-spine.002", "DEF-spine.001"
    M.density = 1.12
    # belly: five lames, each tucked under the one below
    for k in range(5):
        z = 1.040 + .0330 * k
        plate(M, T, (z, z + .050), (-84, 84), .0250 - .0052 * k, .0090, "enamel" if k == 2 else "gun", PE_ if k == 0 else LO if k < 3 else AB, bev=.0032, step=.024, lip=.008, back=True, T0=[(0, z + .010), (.35, z + .003), (.5, z - .008), (.65, z + .003), (1, z + .010)], T1=lambda b, z=z: z + .050,
              h=lambda a, b: .0100 * ridge(b, .4, 1.2), art=lame)
        plate(M, T, (z, z + .050), (98, 262), .0240 - .0052 * k, .0085, "gun", PE_ if k == 0 else LO if k < 3 else AB, bev=.0030, step=.028, lip=.008, back=True, h=lambda a, b: .0080 * ridge(b, .3, 1.2), art=lame)
    for z in (1.075, 1.140):                                             # side straps close the gap between front and back
        surf_strap(M, T, [(z, 70), (z, 91), (z, 112)], .0310, .026, .0044, "leather", LO, n=9, mirror=True, art=art_leather)
        buckle(M, on(T, z, 88, .0360), .032, .036, LO, True)
    # breastplate with a keel, and a second plate bolted over its upper half
    peak = lambda a, b: .0220 * ridge(b, .8, 1.15) * math.sin(math.pi * min(1, .18 + .62 * a)) + .0090 * math.sin(math.pi * a) * math.sin(math.pi * b)
    gilded(M, K, (1.176, 1.470), (-78, 78), .0010, .0160, "gun", CH, bev=.0052, step=.026, lip=.016, back=True, h=peak, T0=[(0, 1.226), (.2, 1.196), (.38, 1.184), (.5, 1.166), (.62, 1.184), (.8, 1.196), (1, 1.226)], T1=[(0, 1.390), (.12, 1.440), (.26, 1.470), (.42, 1.456), (.58, 1.456), (.74, 1.470), (.88, 1.440), (1, 1.390)],
          U0=[(0, -74), (.4, -80), (.75, -66), (1, -48)], U1=[(0, 74), (.4, 80), (.75, 66), (1, 48)],
          art=lambda d: (art_jog(.0140, .0060, .0044, cuts=[[(-1, -.44), (-.50, -.44), (-.34, -.62), (-.10, -.62)], [(1, -.44), (.50, -.44), (.34, -.62), (.10, -.62)]])(d), None))
    gilded(M, K, (1.292, 1.462), (-60, 60), .0190, .0120, "enamel", CH, bev=.0044, step=.024, lip=.012, h=lambda a, b: peak(.40 + .55 * a, .5 + (b - .5) * .78), T0=[(0, 1.330), (.18, 1.306), (.36, 1.312), (.5, 1.280), (.64, 1.312), (.82, 1.306), (1, 1.330)], T1=[(0, 1.420), (.14, 1.450), (.28, 1.460), (.42, 1.444), (.58, 1.444), (.72, 1.460), (.86, 1.450), (1, 1.420)],
          U0=[(0, -58), (.5, -62), (1, -46)], U1=[(0, 58), (.5, 62), (1, 46)],
          art=lambda d: (art_jog(.0110, .0050, .0038, cuts=[[(-.30, -1), (-.30, .10), (-.18, .40), (-.18, 1)], [(.30, -1), (.30, .10), (.18, .40), (.18, 1)]])(d),
                         d.paint("accent", np.maximum(np.abs(np.abs(d.x) - .345 * d.w) - .0150, .0120 - d.rim), 1.0), emblem(d, -.215 * d.w, .05 * d.t, .0200), d.text("HEAVY", .225 * d.w, .10 * d.t, .0088), d.text("IX", .225 * d.w, -.02 * d.t, .0130)))
    # heart light behind a barred port
    p, x, y, n = on(K, 1.378, 0, .0620)
    n = unit(vec(0, -1, .02))
    lathe(M, [(.0330, -.024), (.0330, .003), (.0290, .0080), (.0230, .0080), (.0220, .0020)], p, n, "gun", CH, 8)
    lathe(M, [(.0222, .0016), (.0120, .0040), (.0004, .0048)], p, n, "light", CH, 20, wear=False, caps=(False, False))
    lathe(M, [(.0338, -.0010), (.0352, .0004), (.0338, .0018)], p, n, "brass", CH, 8, caps=(False, False))
    for s in (-1, 0, 1):
        c = p + vec(s * .0110, 0, 0) + n * .0065
        box(M, (c, vec(1, 0, 0), vec(0, 0, 1), n), (.0042, .046 if s == 0 else .040, .0050), "gun", CH, .0010, 1)
    # back: shoulder blades and spine
    plate(M, K, (1.215, 1.480), (100, 172), .0010, .0150, "gun", CH, bev=.0048, step=.032, lip=.014, mirror=True, back=True, U0=[(0, 116), (.4, 100), (.75, 112), (1, 134)], T0=[(0, 1.250), (1, 1.206)], h=lambda a, b: .0100 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_jog(.0130, .0056, .0040, cuts=[[(-1, .2), (.1, .2), (.35, -.1), (1, -.1)]]))
    M.density = 1.0


def power_pack(M, K, CH):
    """Compact engine that carries the weight: cooling fins, two stacks, glowing core."""
    X, Y, Z = vec(-1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)
    o = vec(0, float(K.P(1.34, 180)[1]) + .013, 1.335)
    plate(M, Flat((o, X, Y, Z)), (-.125, .110), (-.092, .092), 0, .062, "gun", CH, bev=.0110, step=.034, lip=.010, U0=[(0, -.056), (.24, -.090), (.82, -.092), (1, -.070)], U1=[(0, .056), (.24, .090), (.82, .092), (1, .070)], art=art_jog(.014, .0052, .0040, rivet=.022))
    plate(M, Flat((o + Z * .062, X, Y, Z)), (-.092, .082), (-.040, .040), 0, .0240, "enamel", CH, bev=.0060, step=.028, lip=.007, U0=[(0, -.026), (.25, -.040), (1, -.034)], U1=[(0, .026), (.25, .040), (1, .034)],
          art=lambda d: (art_jog(.0085, .0040, .0032, slots=[(0, -.36, .044, .050, 6, 0)], accent=((-1, .40), (1, .40), .0070))(d), d.text("IX", 0, .33 * d.t, .0170)))
    for k in range(5):                                                   # fins
        z = -.052 + .026 * k
        for s in (1, -1):
            box(M, (o + X * s * .064 + Y * z + Z * .070, X, Y, Z), (.040, .0065, .030), "dark", CH, .0020, 1)
    for s in (1, -1):
        c = o + X * s * .0780 + Y * .072 + Z * .030
        a = unit(Y + X * s * .30 + Z * .28)
        lathe(M, [(.0200, -.020), (.0200, .010), (.0235, .014), (.0235, .024), (.0200, .028), (.0190, .092), (.0225, .096), (.0225, .110), (.0165, .110), (.0160, .070)], c, a, "gun", CH, 20)
        lathe(M, [(.0165, .080), (.0080, .084), (.0004, .085)], c, a, "light", CH, 14, wear=False, caps=(False, False))
        for t in (.040, .056, .072):
            lathe(M, [(.0205, t), (.0222, t + .003), (.0222, t + .006), (.0205, t + .009)], c, a, "dark", CH, 18, caps=(False, False))
        g = lambda t, u, r: K.P(t, s * u) + K.N(t, s * u) * r
        tube(M, [o + X * s * -.074 * -1 + Y * -.090 + Z * .040, g(1.235, 150, .034), g(1.215, 122, .030), g(1.222, 100, .022), g(1.236, 84, .008), g(1.244, 72, -.004)], .0100, "hose", CH, 10, 26, ribs=21)


# --------------------------------------------------------------- shoulders ---
def great_pauldron(D, M, side):
    """Broad shoulder: domed cap, raised guard toward the neck, four lames down the arm."""
    big = side == "R"
    mir = "R" if big else False
    UB = "DEF-upper_arm.L"
    k = 1.0 if big else .86                                             # the left one lies under the cape
    c = SH + vec(.012, -.002, -.004)
    P = Ball(c, (.156 * k, .144 * k, .134 * k), n=2.3)
    kw = dict(mirror=mir, back=True, lip=.013)
    for i in range(4):
        a, w = 6 - 20 * i, 66 - 5 * i
        plate(M, P, (a - 26, a + 6), (-w, w), -.0030 - .0075 * i, .0110, "enamel" if i == 1 else "gun", UB, bev=.0038, step=.028, **kw, T0=[(0, a - 14), (.3, a - 25), (.5, a - 29), (.7, a - 25), (1, a - 14)], h=lambda q, b: .0065 * (1 - q), art=lame)
    gilded(M, P, (-8, 104), (-66, 66), .0050, .0150, "gun", UB, bev=.0055, step=.028, **kw, U0=[(0, -56), (.12, -66), (.50, -68), (.80, -54), (1, -36)], U1=[(0, 56), (.12, 66), (.50, 68), (.80, 54), (1, 36)], T0=[(0, 0), (.3, -8), (.5, -13), (.7, -8), (1, 0)],
          h=lambda a, b: .0120 * ridge(b, .40, 1.2) * smooth(.0, .3, a) + .0040 * math.sin(math.pi * a), art=lambda d: (art_jog(.0150, .0062, .0046, cuts=[[(-1, -.36), (-.40, -.36), (-.24, -.16), (.24, -.16), (.40, -.36), (1, -.36)]])(d), None))
    if not big:
        return
    gilded(M, P, (20, 80), (-34, 34), .0270, .0090, "blue" if big else "enamel", UB, bev=.0034, step=.022, lip=.007, mirror=mir, sided=True, U0=[(0, -16), (.22, -30), (.7, -33), (1, -20)], U1=[(0, 16), (.22, 30), (.7, 33), (1, 20)], h=lambda a, b: .0090 * ridge(b, .45, 1.2),
          art=lambda d: (art_jog(.0070, .0034, .0030)(d), d.text("IX", .21 * d.w, 0, .0230, 0) if big else None, emblem(d, -.21 * d.w, 0, .0170) if big else None))
    # standing guard keeps blows off the neck
    q = SH + vec(-.050, .006, .114 * k)
    fr = (q, vec(0, 1, 0), unit(vec(.10, 0, 1)), unit(vec(1, 0, -.10)))
    gilded(M, Flat(fr, -5), (-.030, .062 if big else .048), (-.092, .092), 0, .0110, "gun", UB, bev=.0040, step=.022, lip=.010, mirror=mir, back=True, T0=[(0, -.004), (.3, -.026), (.7, -.026), (1, -.004)], T1=[(0, .012), (.22, .046 if big else .034), (.5, .064 if big else .048), (.78, .046 if big else .034), (1, .012)],
          art=art_jog(.0095, .0044, .0034, slots=[(0, .1, .050, .012, 3, 0)]))


# ------------------------------------------------------------- arms and legs ---
def heavy_arms(D, M, A):
    UB, FB = "DEF-upper_arm.L", "DEF-forearm.L"
    great_pauldron(D, M, "R")
    great_pauldron(D, M, "L")
    plate(M, A, (.110, L_UP - .026), (4, 178), .0050, .0120, "gun", UB, bev=.0040, step=.026, lip=.010, mirror=True, T1=[(0, L_UP - .046), (.5, L_UP - .022), (1, L_UP - .046)], h=lambda a, b: .0070 * ridge(b, .4, 1.2), art=art_jog(.0105, .0048, .0036, cuts=[[(-1, -.2), (1, -.2)]]))
    plate(M, A, (.116, L_UP - .046), (184, 352), .0030, .0090, "dark", UB, bev=.0030, step=.030, lip=.007, mirror=True, art=art_jog(.0080, .0036, .0028))
    # elbow: cap, two lames and a side wing
    eu = 180 if A.N(L_UP, 180)[1] > A.N(L_UP, 0)[1] else 0
    e = A.C(L_UP, 0)
    out = unit(A.N(L_UP, eu) + A.N(L_UP, 90) * .75)
    ax = unit(WR - SH)
    out = unit(out - ax * (out @ ax))
    r = float(np.linalg.norm(A.P(L_UP, eu) - e)) + .010
    E = Ball(e, (r * 1.22, r * 1.12, r * 1.05), out=tuple(out), up=tuple(-ax), side=tuple(np.cross(out, -ax)))
    for a0, a1 in ((-72, -34), (34, 72)):
        plate(M, E, (a0, a1), (-62, 62), .0010, .0085, "gun", FB if a0 < 0 else UB, bev=.0030, step=.022, lip=.008, mirror=True, back=True, art=lame)
    gilded(M, E, (-46, 46), (-66, 66), .0070, .0110, "enamel", FB, bev=.0038, step=.021, lip=.010, mirror=True, back=True, U0=[(0, -40), (.3, -64), (.7, -64), (1, -40)], U1=[(0, 40), (.3, 64), (.7, 64), (1, 40)], h=lambda a, b: .0150 * ridge(b, .5, 1.2) * math.sin(math.pi * a), art=art_jog(.0095, .0044, .0036))
    # vambrace with a flared cuff
    F0, F1 = L_UP + .058, L_ARM - .004
    flare = lambda a: .0170 * smooth(.62, 1.0, a)
    gilded(M, A, (F0, F1), (0, 180), .0050, .0130, "gun", FB, bev=.0044, step=.025, lip=.012, mirror=True, sided=True, h=lambda a, b: flare(a) + .0060 * ridge(b, .4, 1.2), T0=[(0, F0 + .010), (.5, F0 - .006), (1, F0 + .010)], T1=[(0, F1 - .010), (.5, F1 + .008), (1, F1 - .010)],
          art=lambda d: (art_jog(.0120, .0052, .0038, cuts=[[(-1, .26), (-.60, .26), (-.46, .06), (-.46, -1)], [(1, .26), (.60, .26), (.46, .06), (.46, -1)]])(d), d.paint("accent", np.maximum(np.abs(d.y + .30 * d.t) - .0085, .0125 - d.rim), 1.0)))
    plate(M, A, (F0 + .006, F1 - .004), (184, 356), .0040, .0110, "gun", FB, bev=.0038, step=.028, lip=.010, mirror=True, h=lambda a, b: flare(a), art=art_jog(.0100, .0046, .0034, slots=[(0, .1, .034, .040, 5, 0)]))
    plate(M, A, (F0 + .014, F1 - .062), (56, 124), .0195, .0090, "enamel", FB, bev=.0032, step=.022, lip=.006, mirror=True, h=lambda a, b: .0060 * ridge(b, .4, 1.2), art=art_jog(.0068, .0034, .0030, glow=[(0, -.30, .020, .0036), (0, -.06, .020, .0036)]))


def heavy_gloves(D, M):
    """Steel gauntlets: three lames over the back of the hand, knuckle bar, plated fingers."""
    gloves_on(D, "glove", t0=L_ARM - .030, thick=.0052, swell=.0030)
    o, x, y, n = hand_back()
    tr = tree_of([D.garments[-1][0]])
    h = tr.ray_cast(Vector(o + n * .08), Vector(-n), .12)
    if h[0] is not None:
        o, n = np.array(h[0]), unit(n * .6 + np.array(h[1]) * .4)
    x = unit(np.cross(y, n))
    y = np.cross(n, x)
    HB = "DEF-hand.L"
    M.density = 1.5
    F = Flat((o - n * .0020, x, y, n), -9)
    for k in range(3):
        a = .020 - .0230 * k
        plate(M, F, (a - .020, a + .016), (-.041, .041), .0062 - .0030 * k, .0078, "gun" if k != 1 else "enamel", HB, bev=.0028, step=.013, lip=.005, mirror=True, U0=[(0, -.040), (1, -.034 if k == 0 else -.040)], U1=[(0, .040), (1, .034 if k == 0 else .040)], h=lambda q, b: .0040 * ridge(b, .4, 1.2) + .0020 * (1 - q), art=lame)
    r = dict(f_index=.0136, f_middle=.0138, f_ring=.0134, f_pinky=.0124, thumb=.0150)
    for nm, J in fingers():
        J = [np.asarray(q, float) for q in J]
        th = nm == "thumb"
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            up = n if not th else unit(vec(.35, -.55, .5))
            up = unit(up - d * (up @ d))
            f0, f1 = (.10, .92) if k < 2 else (.06, 1.10)
            at = lambda f, s: (f, tuple(a + (b - a) * (f0 + (f1 - f0) * f)), r[nm] * s, r[nm] * s, r[nm] * s, 2.3)
            fl = Limb([at(0, 1), at(.6, .98), at(1, .96 if k < 2 else .72)], front=tuple(up))
            plate(M, fl, (0, 1), (-68, 68), .0010, .0052, "gun", "DEF-%s.0%d.L" % (nm, k + 1), bev=.0020, step=.0115, lip=.003, mirror=True, h=lambda q, b_: .0018 * ridge(b_, .5, 1), T0=lambda b_: .14 * (2 * b_ - 1) ** 2, T1=lambda b_: 1 - .14 * (2 * b_ - 1) ** 2, art=art_jog(0, .0019, 0))
        if not th:
            kn = Ball(J[0] + n * .002, (.0190, .0165, .0150), out=tuple(n), up=tuple(-unit(J[1] - J[0])), side=tuple(np.cross(n, -unit(J[1] - J[0]))))
            plate(M, kn, (-44, 44), (-56, 56), .0010, .0058, "enamel", "DEF-%s.01.L" % nm, bev=.0022, step=.0115, lip=.003, mirror=True, h=lambda a_, b_: .0045 * math.sin(math.pi * a_) * math.sin(math.pi * b_), art=art_jog(0, .0019, 0))
    M.density = 1.0


def heavy_legs(D, M, L, T):
    TH, SHN = "DEF-thigh.L", "DEF-shin.L"
    # hip: three lames hung from the belt, side to front
    for k in range(3):
        z = .930 - .052 * k
        plate(M, L, (z - .062, z + .012), (12 + 2 * k, 140 - 3 * k), .0240 - .0066 * k, .0110, "enamel" if k == 1 else "gun", TH, bev=.0040, step=.030, lip=.011, mirror=True, back=True, T0=[(0, z - .040), (.3, z - .060), (.5, z - .068), (.7, z - .060), (1, z - .040)], h=lambda a, b: .0070 * ridge(b, .3, 1.2), art=lame)
    # thigh
    gilded(M, L, (.582, .800), (-70, 78), .0060, .0130, "gun", TH, bev=.0046, step=.030, lip=.013, mirror=True, sided=True, T0=[(0, .626), (.3, .598), (.5, .582), (.7, .598), (1, .624)], T1=[(0, .742), (.25, .782), (.5, .800), (1, .800)], h=lambda a, b: .0120 * ridge(b, .55, 1.25),
          art=lambda d: (art_jog(.0130, .0056, .0040, cuts=[[(-1, .10), (-.46, .10), (-.30, -.10), (-.30, -1)], [(1, .10), (.46, .10), (.30, -.10), (.30, -1)]])(d), d.paint("accent", np.maximum(np.abs(d.y - .24 * d.t) - .0085, .0135 - d.rim), 1.0)))
    plate(M, L, (.592, .780), (84, 284), .0030, .0100, "dark", TH, bev=.0034, step=.036, lip=.009, mirror=True, art=art_jog(.0100, .0042, .0034, cuts=[[(-.3, -1), (-.3, 1)], [(.3, -1), (.3, 1)]]))
    # knee: cap with a keel, lames above and below, wing on the outside
    Kc = vec(float(L.C(.505, 0)[0]), float(L.C(.505, 0)[1]), .505)
    rk = float(np.linalg.norm(L.P(.505, 0) - Kc)) + .014
    Kn = Ball(Kc, (rk * 1.08, rk * 1.10, rk * 1.02), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.3)
    for a0, a1, bn in ((-74, -36, SHN), (36, 74, TH)):
        plate(M, Kn, (a0, a1), (-64, 64), .0, .0095, "gun", bn, bev=.0034, step=.024, lip=.009, mirror=True, back=True, art=lame)
    gilded(M, Kn, (-46, 48), (-70, 70), .0060, .0120, "gun", SHN, bev=.0044, step=.022, lip=.012, mirror=True, back=True, U0=[(0, -34), (.24, -54), (.40, -72), (.62, -72), (.78, -56), (1, -34)], U1=[(0, 34), (.24, 54), (.40, 72), (.62, 72), (.78, 56), (1, 34)],
           h=lambda a, b: .0100 * ridge(b, .6, 1.2) * math.sin(math.pi * a) ** .8, art=art_jog(.0110, .0050, .0038))
    plate(M, Kn, (-34, 36), (-32, 32), .0170, .0095, "enamel", SHN, bev=.0036, step=.019, lip=.007, mirror=True, U0=[(0, -6), (.35, -26), (.62, -32), (.82, -22), (1, -8)], U1=[(0, 6), (.35, 26), (.62, 32), (.82, 22), (1, 8)],
          h=lambda a, b: .0100 * math.sin(math.pi * a) ** .8 + .0150 * ridge(b, 1.0, 1.1) * math.sin(math.pi * a) ** .8, art=art_jog(.0080, .0038, .0030, cuts=[[(-1, .22), (-.35, .22), (0, .02), (.35, .22), (1, .22)]]))
    for u in (90, 270):
        p, x, y, n = on(L, .505, u, .0160)
        lathe(M, [(.0360, -.012), (.0360, .0040), (.0310, .0100), (.0200, .0100), (.0180, .0060), (.0110, .0060), (.0090, .0140), (.0030, .0150)], p, n, "gun", SHN, 22, True)
    # greaves
    gilded(M, L, (.190, .444), (-86, 86), .0070, .0140, "gun", SHN, bev=.0050, step=.030, lip=.014, mirror=True, sided=True, T0=[(0, .206), (.3, .196), (.5, .190), (.7, .196), (1, .206)], T1=[(0, .400), (.25, .424), (.42, .444), (.58, .444), (.75, .424), (1, .400)], h=lambda a, b: .0200 * ridge(b, .5, 1.3),
          art=lambda d: (art_jog(.0140, .0060, .0042, cuts=[[(-1, -.20), (-.56, -.20), (-.42, -.40), (-.42, -1)], [(1, -.20), (.56, -.20), (.42, -.40), (.42, -1)]])(d), None))
    gilded(M, L, (.262, .420), (-40, 40), .0320, .0100, "enamel", SHN, bev=.0036, step=.024, lip=.008, mirror=True, U0=[(0, -20), (.3, -36), (.75, -40), (1, -26)], U1=[(0, 20), (.3, 36), (.75, 40), (1, 26)], h=lambda a, b: .0170 * ridge(b, .7, 1.3) - .0050,
          art=lambda d: (art_jog(.0080, .0038, .0034)(d), d.paint("accent", np.maximum(np.abs(np.abs(d.x) - .30 * d.w) - .0050, .0090 - d.rim), 1.0)))
    plate(M, L, (.196, .420), (92, 268), .0050, .0120, "gun", SHN, bev=.0042, step=.034, lip=.012, mirror=True, T1=[(0, .392), (.3, .406), (.5, .422), (.7, .406), (1, .392)], art=art_jog(.0115, .0052, .0040, cuts=[[(0, 1), (0, -1)]], slots=[(-.5, .2, .032, .036, 4, 0), (.5, .2, .032, .036, 4, 0)]))


def heavy_boots(D):
    """Great boots: articulated steel over the instep, a bumper toe and a tall tread."""
    M, S = D.B, D.S
    S["foot"], S["ank"] = foot_surfaces(1.18, 1.22)
    S["ank"] = Limb([(z, (v[0], v[1], v[2]), v[3] * 1.12, v[4] * 1.12, v[5] * 1.12, v[6]) for z, v in zip(S["ank"].ts, S["ank"].v)])
    Ft, A = S["foot"], S["ank"]
    SHN, FT, TO = "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
    boot_shell(M, S, D.mats, voxel=.0085)
    for k in range(3):                                                   # ankle lames slide over one another
        z = .116 + .030 * k
        plate(M, A, (z, z + .044), (-172, 172), .0175 - .0055 * k, .0090, "enamel" if k == 1 else "gun", SHN if k == 2 else FT, bev=.0034, step=.022, lip=.008, mirror=True, back=True, art=lame)
    for u in (90, 270):
        p, x, y, n = on(A, .110, u, .0225)
        lathe(M, [(.0280, -.004), (.0280, .0070), (.0220, .0120), (.0140, .0120), (.0120, .0080), (.0070, .0080), (.0050, .0140), (.0020, .0145)], p, n, "gun", FT, 20, True)
    plate(M, Ft, (.098, .198), (-106, 106), .0010, .0150, "gun", TO, bev=.0052, step=.019, lip=.010, mirror=True, T0=[(0, .080), (.26, .096), (.38, .112), (.62, .112), (.74, .096), (1, .080)], T1=.192, h=lambda a, b: .0070 * ridge(b, .4, 1.2) * a,
          art=art_jog(.0100, .0048, .0040, cuts=[[(-.34, -1), (-.34, 1)], [(.34, -1), (.34, 1)]]))
    for k in range(4):
        a = -.016 + k * .030
        w = 72 + 5 * k
        plate(M, Ft, (a, a + .044), (-w, w), .0190 - .0050 * k, .0095, "gun" if k != 2 else "enamel", FT, bev=.0034, step=.021, lip=.008, mirror=True, T0=[(0, a - .012), (.5, a + .004), (1, a - .012)], T1=[(0, a + .028), (.42, a + .044), (.58, a + .044), (1, a + .028)], h=lambda q, b: .0070 * ridge(b, .35, 1.2), art=lame)
    plate(M, Ft, (-.088, -.006), (-118, 118), .0010, .0140, "gun", FT, bev=.0048, step=.021, lip=.009, mirror=True, U0=[(0, -102), (.4, -118), (1, -132)], U1=[(0, 102), (.4, 118), (1, 132)], T0=-.081, art=art_jog(.0095, .0046, .0036, slots=[(0, -.1, .034, .020, 4, 0)]))
    sole(M, FT, TO, kx=1.30, tread=.0290)


# ------------------------------------------------------------------- build ---
def build_heavy_plate():
    D = Dresser("heavy_plate", LOOK, IRIS, {"suit": (SUIT, dict(weave=1.6)), "web": (dict(base=((.040, .036, .032), (.070, .062, .054)), thread=(.20, .18, .15), soil=.4), dict(weave=1.9))},
                lambda z, t, c: np.zeros(len(c), bool), armour=True, handles=((.150, .014, .012), (.230, .030, .024)),
                paint=((.52, .495, .44), (.38, .355, .305)), second=((.170, .012, .012), (.095, .006, .007)), accent=((.160, .011, .011), (.250, .024, .020)), steel=((.066, .071, .082), (.128, .135, .150)), trim=((.27, .165, .060), (.50, .340, .145)),
                cloth=((.060, .005, .006), (.120, .011, .012), (.220, .030, .028), (.026, .002, .003), (.034, .010, .010)), cloth_mark=(.52, .42, .26))
    hole = NeckLine(D.P, side=.078, back=.070, front=.080, wide=34)
    suit = D.wear("suit", "Arming_suit", {"T": trunk_art, "L": leg_art, "R": leg_art, "AL": sleeve_art, "AR": sleeve_art}, hole, L_ARM - .010, .200, ease=(.012, .015, .016), k=.70, crush=.80, belt=BELT, blouse=.0, tuck=True)
    A, T, L = D.shape(suit, L_ARM - .012, (.93, 1.46), (.10, .93))
    K = barrel(T, [1.10, 1.14, 1.18, 1.22, 1.26, 1.30, 1.34, 1.38, 1.42], .016, 2.5, top=[(1.475, .008, .190, .114, .134), (1.520, .010, .166, .092, .122)])
    for v in K.v:
        v[3] = min(v[3], .212)
    M = D.X
    heavy_torso(D, M, T, K)
    armoured_neck(M)
    belt(M, T, BELT - .012, .052, .0150, .0060, mat="leather")
    for u, w, h_, dp, kd in ((38, .052, .070, .030, "soft"), (-38, .052, .070, .030, "soft"), (66, .058, .082, .034, "hard"), (-68, .068, .088, .038, "soft"), (-106, .056, .074, .032, "hard"), (112, .060, .078, .034, "soft"), (180, .112, .064, .038, "soft")):
        pouch(M, on(T, BELT - .026, u, .024 + dp / 2), w, h_, dp, PE_, kd)
    # hanging front and back guards
    f0 = on(T, .985, 0, .0160)
    for k, (w, top_) in enumerate(((.036, -.128), (.052, -.082), (.066, -.036))):
        g = up_frame(f0[0] + vec(0, .0120 - .0070 * k, 0), unit(vec(0, -1, -.10)))
        plate(M, Flat(g, -7), (top_ - .056, top_ + .018), (-w, w), 0, .0110, "enamel" if k == 1 else "gun", PE_, bev=.0040, step=.019, lip=.009, T0=[(0, top_ - .022), (.30, top_ - .040), (.5, top_ - .056), (.70, top_ - .040), (1, top_ - .022)], h=lambda a, b: .0120 * ridge(b, .7, 1.2), art=lame)
    f0 = on(T, .985, 180, .0160)
    for k, (w, top_) in enumerate(((.060, -.080), (.078, -.036))):
        g = up_frame(f0[0] + vec(0, -.0040 + .0070 * k, 0), unit(vec(0, 1, -.05)))
        plate(M, Flat(g, -4), (top_ - .056, top_ + .018), (-w, w), 0, .0110, "enamel" if k else "gun", PE_, bev=.0040, step=.022, lip=.009, T0=[(0, top_ - .034), (.5, top_ - .056), (1, top_ - .034)], h=lambda a, b: .0070 * ridge(b, .4, 1.2), art=lame)
    power_pack(M, K, CH_)
    heavy_arms(D, M, A)
    heavy_legs(D, M, L, T)
    heavy_helmet(M)
    kit = settle_kit(D)
    route = dict(raw=[vec(.104, -.130, 1.510), vec(.124, -.100, 1.550), vec(.150, -.056, 1.600), vec(.160, -.006, 1.625), vec(.162, .036, 1.620), vec(.160, .074, 1.600), vec(.154, .110, 1.565), vec(.146, .136, 1.530), vec(.138, .150, 1.500)],
                 out=[vec(.70, -.90, 0), vec(.90, -.55, 0), vec(1, -.25, 0), vec(1, 0, 0), vec(1, .18, 0), vec(.95, .38, 0), vec(.88, .55, 0), vec(.80, .70, 0), vec(.72, .80, 0)],
                 reach=[.12, .16, .190, .200, .200, .185, .16, .14, .12], slope=[62, 55, 49, 46, 46, 50, 57, 64, 70], x=.19, flare=.25, arch=.050, free=True)
    shoulder_cape(D, [suit] + kit, lens=(.20, .32, .48, .62, .72, .78, .79, .73, .62), W=.66, seed=8, route=route, tie=.050)
    heavy_gloves(D, D.X)
    heavy_boots(D)
    return sealed(D, 1.90, more=D.built)


if __name__ == "__main__":
    finish(build_heavy_plate(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
