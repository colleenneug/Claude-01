# ============================================================================
#  FIELD PLATE - sealed, vacuum-rated armour set: hard torso, bottled air, chest light, thick gloves.
# ============================================================================
ID = "field_plate"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(age=.4)                                                      # nobody sees the wearer's face
IRIS = ((.035, .070, .085), (.14, .23, .26))
SUIT = dict(base=((.040, .045, .052), (.074, .081, .090)), trim=((.022, .025, .029), (.040, .044, .050)), third=((.016, .017, .019), (.030, .032, .035)), band=((.50, .125, .012), (.64, .200, .026)), mark=(.60, .59, .55), thread=(.22, .23, .23), soil=.55, lift=1.7)
BELT, WAIST = 1.030, 1.118


# ------------------------------------------------------------------- cloth ---
def trunk_art(d):
    z = d.z
    quilt(d, .030, .0026, None, np.maximum(1.045 - z, z - 1.20))         # insulated middle
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), z, twin=True)
    d.paint("trim", np.abs(np.abs(d.x) - .265) - .050, 1.0)


def leg_art(d):
    z = d.z
    y = lambda h: row_of(d, h)
    for x, tw in ((.150, True), (-.150, True)):
        seam(d, np.abs(d.x - x), z, twin=tw)
    q = np.abs(d.x - .150) - .012                                        # coloured piping down the outside
    d.paint("accent", np.abs(d.x - .150) - .0055, 1.0)
    for h in (.880, .640):
        seam(d, np.abs(z - h), d.x, twin=True)
    quilt(d, .030, .0026, None, np.maximum(np.abs(z - .76) - .115, np.abs(np.abs(d.x) - .235) - .070))
    d.stain(-.03, y(.60), .05, .5)
    d.stain(.05, y(.33), .06, .6)


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .180), t, twin=True)
    seam(d, np.abs(t - .012), d.x, twin=True)
    quilt(d, .026, .0024, None, np.maximum(np.abs(t - .125) - .080, np.abs(np.abs(d.x) - .125) - .050))


# ------------------------------------------------------------------ helmet ---
def field_helmet(M):
    """Round vacuum helmet: slit visor, raised sun shield, lamps at the temples, two air ports in the jaw."""
    B, cy = "DEF-spine.006", -.030
    H = Limb([(z, (0, y, z), a, f, b, n) for z, y, a, f, b, n in (
        (1.550, cy, .100, .108, .100, 2.1), (1.590, cy, .113, .129, .112, 2.2), (1.640, cy, .1210, .1405, .1210, 2.25), (1.695, cy, .1250, .1435, .1265, 2.25), (1.750, cy, .1245, .1400, .1270, 2.2),
        (1.800, cy, .1150, .1260, .1190, 2.1), (1.840, cy, .0960, .1030, .1000, 2.0), (1.868, cy, .0680, .0720, .0710, 2.0), (1.886, cy, .0360, .0375, .0375, 2.0), (1.893, cy, .0080, .0080, .0080, 2.0))])
    D = Ray(H, (0, cy, 1.725))
    low = lambda u: 1.6000 - .0230 * math.cos(rad(u))                    # the bottom edge rises toward the nape
    M.density = .55
    grid_tube(M, loft(H, 1.566, 1.886, 20, 36, -.006), "dark", B)
    M.density = 1.55
    side = lambda b: abs(2 * b - 1)
    droop = lambda b: -.0060 * side(b) ** 2.2
    # the slit, in a deep machined frame
    plate(M, H, (1.7290, 1.7470), (-74, 74), -.0030, .003, "visor", B, bev=.0009, step=.014, lip=.002, T0=lambda b: 1.7295 + droop(b), T1=lambda b: 1.7465 + droop(b),
          art=lambda d: (d.paint("glow", .0020 - d.rim, 1.0, .0060), d.paint("decal", np.abs(((d.x / .0125) % 1.0) - .5) * .0125 - .0004, .45)))
    for a, q, off, th in ((1.7470, 1.7620, .0010, .0100), (1.7130, 1.7290, .0010, .0085)):
        plate(M, H, (a, q), (-82, 82), off, th, "dark", B, bev=.0024, step=.016, lip=.005, T0=lambda b, a=a: a + droop(b), T1=lambda b, q=q: q + droop(b), art=art_jog(0, .0018, 0, rivet=.024))
    for s in (-1, 1):                                                    # bolted cheeks where the frame ends
        plate(M, H, (1.7060, 1.7700), (min(s * 74, s * 90), max(s * 74, s * 90)), .0050, .0100, "gun", B, bev=.0028, step=.016, lip=.005, art=art_jog(.0048, .0024, .0026))
    # steel under-shell at the temples: what shows between the white shells is armour, not a hole
    plate(M, H, (1.590, 1.8250), (78, 122), -.0050, .0070, "gun", B, bev=.0020, step=.018, lip=.004, mirror=True, T0=lambda b: low(78 + 44 * b) + .012,
          art=lambda d: (art_jog(0, 0, 0, slots=[(-.02, .66, .020, .016, 4, 0)], cuts=[[(-1, .42), (1, .42)], [(-1, .92), (1, .92)]])(d), [d.bolt(x * d.w / 2, y * d.t / 2, .0021) for x in (-.42, .42) for y in (.50, .84)]))
    # raised sun shield on two hinge drums
    plate(M, H, (1.7720, 1.8180), (-84, 84), .0200, .0045, "brass", B, bev=.0016, step=.015, lip=.004, back=True, T0=lambda b: 1.7730 - .0100 * side(b) ** 3, T1=lambda b: 1.8160 - .0230 * side(b) ** 2.4, h=lambda a, b: .0030 * math.sin(math.pi * a),
          art=lambda d: (d.raise_(d.rim - .0040, .0008, .0010), d.paint("trim", d.rim - .0040), d.dents(3)))
    # shell: orange spine, white halves, jaw and nape
    plate(M, D, (33, 188), (-13, 13), .0085, .0080, "blue", B, bev=.0028, step=.016, lip=.006, U0=[(0, -9), (.14, -12), (.8, -13), (1, -9)], U1=[(0, 9), (.14, 12), (.8, 13), (1, 9)], h=lambda a, b: .0045 * bump(b, .5, .22),
          art=lambda d: (art_jog(.0060, .0028, .0024, cuts=[[(-1, k), (1, k)] for k in (-.46, .08, .56)])(d), d.text("FIELD 5", 0, .32 * d.t / 2, .0125, -90)))
    plate(M, D, (31, 176), (15, 62), .0050, .0095, "enamel", B, bev=.0036, step=.018, lip=.008, mirror=True, sided=True, U0=[(0, 11), (.12, 15), (.86, 15), (1, 12)], U1=[(0, 46), (.14, 60), (.40, 64), (.50, 54), (.66, 54), (.76, 62), (1, 46)],
          art=lambda d: (art_jog(.0080, .0034, .0028, cuts=[[(-1, .02), (.05, .02), (.30, -.14), (1, -.14)], [(-1, .58), (1, .58)]], slots=[(.10, .34, .026, .020, 4, 0)])(d),
                         d.text("05", -.10 * d.w, -.28 * d.t, .019, -90) if d.side < 0 else None,
                         d.stripes(np.maximum(d.box(-.06 * d.w, .12 * d.t, .015, .040), .012 - d.rim), .0090, "accent") if d.side > 0 else None))
    U_ = lambda b, u0, u1: u0 + (u1 - u0) * b
    plate(M, H, (1.580, 1.7120), (-88, 88), .0050, .0100, "enamel", B, bev=.0036, step=.017, lip=.008, T0=lambda b: low(U_(b, -88, 88)) + .018, T1=lambda b: 1.7125 + droop(b) - .0020 * side(b),
          h=lambda a, b: .0100 * bump(b, .5, .26) * (1 - .6 * a), art=art_jog(.0080, .0036, .0028, cuts=[[(-.40, 1), (-.40, .35), (-.52, .10), (-.52, -1)], [(.40, 1), (.40, .35), (.52, .10), (.52, -1)]], slots=[(-.74, .30, .020, .022, 4, 0), (.74, .30, .020, .022, 4, 0)]))
    plate(M, H, (1.600, 1.7600), (94, 266), .0050, .0100, "enamel", B, bev=.0036, step=.020, lip=.008, T0=lambda b: low(U_(b, 94, 266)) + .018, T1=[(0, 1.742), (.2, 1.758), (.38, 1.744), (.62, 1.744), (.8, 1.758), (1, 1.742)],
          art=lambda d: (art_jog(.0085, .0036, .0028, cuts=[[(-.36, 1), (-.36, -1)], [(.36, 1), (.36, -1)]], slots=[(0, .10, .060, .036, 6, 0)])(d), d.text("NO STEP", 0, -.58 * d.t / 2, .0078)))
    # breathing block in the jaw
    plate(M, H, (1.606, 1.688), (-26, 26), .0215, .0100, "gun", B, bev=.0034, step=.015, lip=.006, U0=[(0, -16), (.25, -25), (.70, -25), (1, -17)], U1=[(0, 16), (.25, 25), (.70, 25), (1, 17)], h=lambda a, b: .0060 * bump(b, .5, .30),
          art=art_jog(.0055, .0028, .0024, sink=[(0, .02, .22, .42, 0, .0024)], slots=[(0, .02, .030, .040, 6, 0)]))
    for s in (1, -1):
        p, n = H.P(1.632, s * 33) + H.N(1.632, s * 33) * .013, unit(H.N(1.632, s * 33) + vec(0, 0, -.45))
        lathe(M, [(.0215, -.004), (.0215, .005), (.0185, .008), (.0185, .013), (.0205, .015), (.0205, .021), (.0160, .024)], p, n, "gun", B, 20, wear=True)
        lathe(M, [(.0212, .0088), (.0212, .0118)], p, n, "blue", B, 20, caps=(False, False))
    # hinge and radio drums over the ears
    p, x, y, n = on(H, 1.735, 98, .010)
    lathe(M, [(.0400, -.006), (.0400, .007), (.0360, .012), (.0300, .012), (.0290, .0085), (.0225, .0085), (.0215, .014), (.0150, .017), (.0030, .0175)], p, n, "gun", B, 30, True)
    lathe(M, [(.0286, .0080), (.0286, .0108), (.0260, .0108), (.0260, .0080)], p, n, "light", B, 28, True, wear=False, caps=(False, False))
    for a in range(6):
        k = rad(60 * a + 30)
        lathe(M, [(.0030, .011), (.0030, .0140), (.0016, .0148)], p + (x * math.cos(k) + y * math.sin(k)) * .0330, n, "steel", B, 6, True, wear=False)
    for s in (1, -1):                                                    # arms that carry the sun shield
        a = (p + n * .009) * vec(s, 1, 1)
        q = H.P(1.788, s * 76) + H.N(1.788, s * 76) * .0225
        d = q - a
        nn = unit(n * vec(s, 1, 1) + H.N(1.788, s * 76))
        t = unit(d - nn * (d @ nn))
        box(M, ((a + q) / 2 + nn * .003, np.cross(t, nn), t, nn), (.0150, float(np.linalg.norm(d)) + .012, .0050), "gun", B, .0016, 1)
    # lamps at the temples
    q, n2 = H.P(1.838, 50) + H.N(1.838, 50) * .004, unit(vec(.10, -1, .04))
    lathe(M, [(.0150, -.022), (.0165, -.004), (.0140, .004)], q, H.N(1.838, 50), "gun", B, 18, True)
    lamp_pod(M, q + H.N(1.838, 50) * .008 + n2 * .002, n2, .0125, B, .024, guard=False, mirror=True)
    # aerial on the left drum
    p, x, y, n = on(H, 1.735, 98, .022)
    o = p + vec(0, .020, .012)
    for off, tip, r in ((vec(0, 0, 0), vec(.010, .046, .165), .0030), (vec(0, .012, -.006), vec(.012, .034, .080), .0022)):
        tube(M, [o + off, o + off + vec(.002, .010, .05), o + off + tip], [(0, r), (.35, r * .7), (1, r * .42)], "gun", B, 6, 9)
        lathe(M, [(r * 2.0, -.004), (r * 2.0, .014), (r * 1.3, .019)], o + off, (0, .15, 1), "gun", B, 10)
        lathe(M, [(.0024, -.002), (.0030, .004), (.0012, .008)], o + off + tip, tip, "light", B, 6, wear=False)
    # locking ring at the bottom
    M.density = 1.2
    cuff_ring(M, H, 1.6000, .0260, .0040, .0130, "gun", B, seg=44, mirror=False, bolts=14, tilt=lambda u: -.0230 * math.cos(rad(u)))
    M.density = 1.0
    return H


# -------------------------------------------------------------- hard torso ---
def hard_torso(D, M, T, K):
    CH, AB = CH_, "DEF-spine.002"
    # neck: a ring the helmet locks into, leaning forward, with a rubber bellows between them
    R = Limb([(1.42, (0, -.004, 1.42), .110, .112, .104, 2.0), (1.70, (0, -.012, 1.70), .104, .112, .100, 2.0)])
    lean = lambda u: -.0440 * math.cos(rad(u))
    cuff_ring(M, R, 1.5640, .0440, .0, .0140, "gun", CH, seg=48, mirror=False, bolts=16, tilt=lean)
    cuff_ring(M, R, 1.5480, .0200, .0120, .0070, "blue", CH, seg=48, mirror=False, tilt=lean)
    us = np.linspace(0, 360, 41)[:-1]
    skirt_ = lambda f: [R.P(1.5500 - .0440 * math.cos(rad(u)), u) - R.N(1.55, u) * .005 - vec(0, 0, .060 * f) for u in np.linspace(0, 360, 49)[:-1]]
    grid_tube(M, [skirt_(f) for f in (0, .25, .5, .75, 1)], "hose", CH, (False, False))          # rubber seal inside the collar: no gap under the ring
    N0 = Limb([(1.42, (0, -.010, 1.42), .100, .104, .096, 2.0), (1.70, (0, -.030, 1.70), .100, .108, .098, 2.0)])
    rings, ws = [], []
    for i in range(17):
        f = i / 16
        t = lambda u: (1.5600 - .0440 * math.cos(rad(u))) * (1 - f) + (1.6100 - .0230 * math.cos(rad(u))) * f
        rings.append([N0.P(t(u), u) - N0.N(t(u), u) * (.0100 - .0070 * abs(math.sin(math.pi * i / 4)) ** .75) for u in us])
        ws.append({CH: 1 - f, "DEF-spine.006": f})
    grid_tube(M, rings, "hose", "x", (False, False), weights=ws)
    M.density = 1.15
    # front shell
    plate(M, K, (1.150, 1.480), (-64, 64), .0010, .0150, "enamel", CH, bev=.0050, step=.026, lip=.014, back=True, T0=[(0, 1.200), (.16, 1.168), (.32, 1.150), (.68, 1.150), (.84, 1.168), (1, 1.200)],
          T1=[(0, 1.410), (.10, 1.455), (.22, 1.482), (.34, 1.476), (.42, 1.462), (.58, 1.462), (.66, 1.476), (.78, 1.482), (.90, 1.455), (1, 1.410)], U0=[(0, -62), (.35, -70), (.72, -60), (1, -44)], U1=[(0, 62), (.35, 70), (.72, 60), (1, 44)],
          h=lambda a, b: .0100 * math.sin(math.pi * min(1, .12 + .8 * a)) * (math.sin(math.pi * b)) ** .6,
          art=lambda d: (art_jog(.0135, .0055, .0040, cuts=[[(-1, -.20), (-.62, -.20), (-.46, -.02), (.46, -.02), (.62, -.20), (1, -.20)], [(-.46, -.02), (-.46, 1)], [(.46, -.02), (.46, 1)]])(d),
                         [d.stripes(np.maximum(d.box(s * .215 * d.w, -.408 * d.t, .022, .0050), .012 - d.rim), .0090, "accent") for s in (-1, 1)], d.text("FIELD PLATE", 0, -.408 * d.t, .0098)))
    # side shells and back shell
    plate(M, K, (1.160, 1.400), (70, 116), .0005, .0120, "gun", AB, bev=.0040, step=.028, lip=.010, mirror=True, T1=[(0, 1.392), (.5, 1.372), (1, 1.392)], art=art_jog(.0100, .0044, .0032, slots=[(0, -.10, .034, .060, 6, 0)], cuts=[[(-1, -.60), (1, -.60)]]))
    plate(M, K, (1.150, 1.500), (120, 240), .0010, .0140, "enamel", CH, bev=.0046, step=.032, lip=.012, back=True, T1=[(0, 1.420), (.2, 1.492), (.8, 1.492), (1, 1.420)], art=art_jog(.0120, .0050, .0036))
    # padded yoke over the shoulders
    shoulder_straps(D, M, tree_with(D.garments[0][:1]), .128, 1.400, (2, 172), w=.062, mat="leather", off=.0030, art=art_leather, buckles=False)
    # raised pectoral plates
    for sg in (1, -1):
        u = (18, 57) if sg > 0 else (-57, -18)
        plate(M, K, (1.352, 1.462), u, .0260, .0085, "enamel" if sg > 0 else "gun", CH, bev=.0032, step=.022, lip=.007, T0=[(0, 1.366), (.24, 1.352), (1, 1.360)], T1=[(0, 1.456), (.6, 1.462), (1, 1.440)] if sg > 0 else [(0, 1.440), (.4, 1.462), (1, 1.456)],
              art=art_jog(.0070, .0032, .0028, mark=(0, .02, .0190)) if sg > 0 else art_jog(.0070, .0032, .0028, sink=[(0, 0, .40, .40, 0, .0018)]))
    # chest light: a work lamp on the right breast
    p, x, y, n = on(K, 1.408, -37, .0330)
    lamp_pod(M, p, unit(n + vec(0, -.6, -.05)), .0290, CH, .0340)
    # control box under it: gauges, switches, hose ports
    o, x, y, n = on(K, 1.262, 0, .0230)
    F = lambda dx, dy, dz=0.0: (o + x * dx + y * dy + n * dz, x, y, n)
    plate(M, Flat(F(0, 0, -.010)), (-.056, .056), (-.094, .094), 0, .0460, "gun", CH, bev=.0060, step=.026, lip=.006, U0=[(0, -.076), (.20, -.092), (.80, -.092), (1, -.080)], U1=[(0, .076), (.20, .092), (.80, .092), (1, .080)], art=art_jog(.0075, .0034, .0030))
    plate(M, Flat(F(0, 0, .0355)), (-.042, .044), (-.074, .074), 0, .0050, "enamel", CH, bev=.0022, step=.026, lip=.004, U0=[(0, -.064), (.2, -.074), (1, -.070)], U1=[(0, .064), (.2, .074), (1, .070)],
          art=lambda d: (art_jog(.0044, .0020, .0020, cuts=[[(-.12, 1), (-.12, -1)]], glow=[(.44, .44, .044, .0044), (.44, .16, .044, .0044)])(d), d.text("AIR", -.30 * d.w, .39 * d.t, .0072), d.text("PWR", .22 * d.w, .39 * d.t, .0072), d.text("05", .355 * d.w, -.33 * d.t, .0110)))
    for dx, need in ((-.056, 60), (-.026, -35)):
        dial(M, F(dx, .002, .0405), .0125, CH, needle=need)
    for k in range(3):                                                   # toggles with guards
        c = F(.002 + .017 * k, -.018, .0405)[0]
        lathe(M, [(.0052, 0), (.0052, .0022), (.0036, .0030), (.0020, .0030), (.0015, .0110), (.0022, .0125), (.0010, .0135)], c, unit(n + y * (.5 if k != 1 else -.5)), "steel", CH, 8)
    for s in (-1, 1):                                                    # carrying bars protect the dials
        a = [F(s * .083, -.040, .030)[0], F(s * .083, -.036, .054)[0], F(s * .083, .038, .054)[0], F(s * .083, .042, .030)[0]]
        tube(M, a, .0040, "steel", CH, 8, 14)
    # air hoses: helmet to chest box, chest box to the pack
    M.density = 1.0
    for s in (1, -1):
        h0 = vec(s * .0720, -.1780, 1.6060)
        h1 = F(s * .070, .052, .012)[0]
        lathe(M, [(.0165, -.006), (.0165, .010), (.0140, .014)], h1, y, "gun", CH, 16)
        lathe(M, [(.0168, .0015), (.0168, .0060)], h1, y, "blue", CH, 16, caps=(False, False))
        tube(M, [h0, h0 + vec(s * .010, -.012, -.040), h0 + vec(s * .010, -.012, -.120), h0 * .35 + h1 * .65 + vec(s * .006, -.030, 0), h1 + y * .010], .0122, "hose", "x", 12, 44, ribs=30, weights=lambda f: {"DEF-spine.006": 1 - float(smooth(.05, .75, f)), CH: float(smooth(.05, .75, f))})
        h2 = F(s * .088, -.020, .016)[0]
        lathe(M, [(.0140, -.004), (.0140, .010), (.0120, .013)], h2, x * s, "gun", CH, 14)
        g = lambda t, u, r: K.P(t, s * u) + K.N(t, s * u) * r
        tube(M, [h2 + x * s * .008, g(1.232, 46, .034), g(1.205, 68, .026), g(1.200, 92, .022), g(1.215, 118, .028), vec(s * .118, .205, 1.250)], .0112, "hose", CH, 12, 48, ribs=30)


def life_pack(M, K, CH):
    """Air for a shift: hard pack with two bottles in a cage, valves, gauge and a grab handle."""
    X, Y, Z = vec(-1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)                  # read from behind
    o = vec(0, float(K.P(1.33, 180)[1]) + .012, 1.330)
    plate(M, Flat((o, X, Y, Z)), (-.165, .165), (-.108, .108), 0, .086, "gun", CH, bev=.0110, step=.036, lip=.010, U0=[(0, -.080), (.14, -.108), (.86, -.108), (1, -.086)], U1=[(0, .080), (.14, .108), (.86, .108), (1, .086)], art=art_jog(.014, .0050, .0038, rivet=.022))
    plate(M, Flat((o + Z * .086, X, Y, Z)), (-.095, .148), (-.046, .046), 0, .0230, "enamel", CH, bev=.0060, step=.030, lip=.007, U0=[(0, -.034), (.14, -.046), (1, -.040)], U1=[(0, .034), (.14, .046), (1, .040)],
          art=lambda d: (art_jog(.0085, .0038, .0030, slots=[(0, -.56, .058, .046, 6, 0)], glow=[(0, .66, .040, .0044)])(d), d.text("O2", 0, .20 * d.t, .0200), d.text("VACUUM RATED", 0, .115 * d.t, .0058), d.stripes(np.maximum(d.box(0, .02 * d.t, .034, .0075), .010 - d.rim), .0090, "accent")))
    dial(M, (o + Z * .109 + Y * -.004, X, Y, Z), .0130, CH, needle=55)
    for s in (1, -1):
        c = o + X * s * .1020 + Z * .070 - Y * .150
        prof = [(.012, -.012), (.028, -.006), (.0385, .008), (.0400, .020), (.0400, .240), (.0385, .254), (.0300, .268), (.0170, .276), (.0150, .280), (.0150, .292), (.0190, .294), (.0190, .306), (.0110, .309), (.0100, .322), (.0040, .323)]
        lathe(M, prof, c, Y, "enamel" if s > 0 else "enamel", CH, 30)
        for z in (.052, .206):                                           # clamps
            lathe(M, [(.0415, z - .011), (.0432, z - .009), (.0432, z + .009), (.0415, z + .011)], c, Y, "gun", CH, 30, caps=(False, False))
            box(M, (c + Y * z + Z * .0440, X, Y, Z), (.018, .020, .0080), "steel", CH, .0018, 1)
        lathe(M, [(.0408, .112), (.0408, .146)], c, Y, "blue", CH, 30, caps=(False, False))
        q = c + Y * .300                                                  # valve wheel and the pipe into the pack
        lathe(M, [(.0050, 0), (.0050, .020), (.0170, .021), (.0200, .024), (.0170, .027), (.0040, .0275)], q + X * s * .016, X * s, "accentp", CH, 14)
        tube(M, [q - Y * .006 + Z * .012, q + Z * .026 + Y * .010, q - X * s * .034 + Z * .024 + Y * .012, q - X * s * .054 + Y * -.004 + Z * .010], .0062, "hose", CH, 8, 14)
        for dz in (.050,):                                               # guard rail outside each bottle
            tube(M, [c + X * s * .020 + Y * -.006 + Z * .020, c + X * s * .050 + Y * .006 + Z * .026, c + X * s * .056 + Y * .130 + Z * .026, c + X * s * .050 + Y * .262 + Z * .026, c + X * s * .014 + Y * .286 + Z * .010], .0052, "steel", CH, 8, 26)
    tube(M, [o + X * -.040 + Y * .150 + Z * .050, o + X * -.040 + Y * .190 + Z * .056, o + X * .040 + Y * .190 + Z * .056, o + X * .040 + Y * .150 + Z * .050], .0075, "accentp", CH, 10, 18)      # grab handle
    lathe(M, [(.0120, 0), (.0120, .006), (.0090, .008)], o + X * .078 + Y * .160 + Z * .040, Y, "gun", CH, 14)                         # beacon
    lathe(M, [(.0086, .007), (.0086, .020), (.0050, .026), (.0004, .027)], o + X * .078 + Y * .160 + Z * .040, Y, "light", CH, 14, wear=False)


# ------------------------------------------------------------- arms and legs ---
def field_arms(D, M, A):
    UB, FB = "DEF-upper_arm.L", "DEF-forearm.L"
    for side in (True,):
        P = shoulder_ball(D, [D.garments[0][0]], gap=.012, n=2.2)
        kw = dict(mirror=side, back=True, lip=.012)
        plate(M, P, (-16, 100), (-60, 60), .0010, .0130, "enamel", UB, bev=.0050, step=.026, sided=True, **kw, U0=[(0, -46), (.10, -58), (.55, -62), (.85, -50), (1, -34)], U1=[(0, 46), (.10, 58), (.55, 62), (.85, 50), (1, 34)],
              art=lambda d: (art_jog(.0130, .0055, .0040, cuts=[[(-1, -.40), (1, -.40)]])(d), d.stripes(np.maximum(np.abs(d.y + .30 * d.t) - .0090, .0145 - d.rim), .0110, "accent"), d.text("05" if d.side < 0 else "E.C.", 0, .12 * d.t, .0260 if d.side < 0 else .0160)))
        plate(M, P, (-44, -8), (-54, 54), -.0060, .0100, "gun", UB, bev=.0034, step=.026, **kw, U0=[(0, -40), (1, -56)], U1=[(0, 40), (1, 56)], art=art_jog(.0080, .0036, .0028, rivet=.022))
        plate(M, P, (30, 74), (-16, 16), .0125, .0080, "blue", UB, bev=.0030, step=.020, lip=.006, mirror=side, art=art_jog(.0060, .0028, .0026, slots=[(0, 0, .018, .022, 4, 0)]))
    bellows(M, A, .080, .112, 2, "hose", UB, off=.0030, amp=.0080, seg=30)
    plate(M, A, (.112, L_UP - .046), (6, 176), .0030, .0110, "enamel", UB, bev=.0036, step=.026, lip=.010, mirror=True, sided=True, U0=[(0, 10), (1, 16)], U1=[(0, 172), (1, 166)],
          art=lambda d: (art_jog(.0095, .0042, .0032)(d), d.paint("accent", np.maximum(np.abs(d.y - .24 * d.t) - .0075, .0105 - d.rim), 1.0), d.text("TETHER" if d.side > 0 else "LIFT", 0, -.10 * d.t, .0080, 180)))
    plate(M, A, (.116, L_UP - .050), (186, 350), .0025, .0080, "dark", UB, bev=.0028, step=.030, lip=.006, mirror=True, art=art_jog(.0075, .0032, .0026))
    bellows(M, A, L_UP - .048, L_UP + .050, 6, "hose", "x", off=.0020, amp=.0095, seg=32)
    eu = 180 if A.N(L_UP, 180)[1] > A.N(L_UP, 0)[1] else 0
    pad(M, A, L_UP + .004, eu, .040, 56, "enamel", FB, rise=.010, th=.0085, off=.0100)
    F0, F1 = L_UP + .054, L_ARM - .034
    plate(M, A, (F0, F1), (2, 178), .0040, .0115, "enamel", FB, bev=.0040, step=.026, lip=.010, mirror=True, T0=[(0, F0 + .008), (.3, F0), (.7, F0), (1, F0 + .008)], art=art_jog(.0110, .0048, .0034, cuts=[[(-1, .30), (-.60, .30), (-.46, .10), (-.46, -1)], [(1, .30), (.60, .30), (.46, .10), (.46, -1)]]))
    plate(M, A, (F0 + .004, F1), (182, 358), .0030, .0100, "gun", FB, bev=.0034, step=.028, lip=.010, mirror=True, art=art_jog(.0095, .0042, .0032, slots=[(0, -.1, .032, .040, 5, 0)]))
    plate(M, A, (F0 + .012, F1 - .014), (62, 118), .0150, .0080, "gun", FB, bev=.0028, step=.022, lip=.005, mirror=True, art=art_jog(.0060, .0030, .0028, sink=[(0, 0, .30, .34, 0, .0018)], glow=[(0, -.24, .018, .0036), (0, 0, .018, .0036), (0, .24, .018, .0036)]))
    cuff_ring(M, A, L_ARM - .020, .0270, .0060, .0130, "gun", FB, seg=36, bolts=10)
    cuff_ring(M, A, L_ARM - .020, .0110, .0170, .0040, "blue", FB, seg=36)


def field_gloves(D, M):
    """Thick pressure gloves with moulded plates on the back of the hand and fingers."""
    gloves_on(D, "glove", t0=L_ARM - .022, thick=.0046, swell=.0050)
    o, x, y, n = hand_back()
    tr = tree_of([D.garments[-1][0]])
    h = tr.ray_cast(Vector(o + n * .08), Vector(-n), .12)
    o = np.array(h[0]) if h[0] is not None else o + n * .016
    n = unit(n * .6 + np.array(h[1]) * .4) if h[0] is not None else n
    x = unit(np.cross(y, n))
    y = np.cross(n, x)
    HB = "DEF-hand.L"
    M.density = 1.5
    F = Flat((o - n * .0015, x, y, n), -9)
    plate(M, F, (-.030, .032), (-.036, .036), 0, .0080, "enamel", HB, bev=.0030, step=.013, lip=.005, mirror=True, U0=[(0, -.036), (.55, -.034), (1, -.024)], U1=[(0, .036), (.55, .034), (1, .024)], art=art_jog(.0062, .0028, .0026, slots=[(0, .10, .022, .018, 4, 0)]))
    r = dict(f_index=.0128, f_middle=.0130, f_ring=.0126, f_pinky=.0116, thumb=.0142)
    for nm, J in fingers():
        J = [np.asarray(q, float) for q in J]
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            up = n if nm != "thumb" else unit(vec(.35, -.55, .5))
            up = unit(up - d * (up @ d))
            f0, f1 = (.10, .86) if k < 2 else (.10, 1.10)
            at = lambda f, s: (f, tuple(a + (b - a) * (f0 + (f1 - f0) * f)), r[nm] * s, r[nm] * s, r[nm] * s, 2.3)
            fl = Limb([at(0, 1), at(.6, .98), at(1, .96 if k < 2 else .74)], front=tuple(up))
            plate(M, fl, (0, 1), (-58, 58), .0010, .0042, "gun" if k != 1 else "enamel", "DEF-%s.0%d.L" % (nm, k + 1), bev=.0018, step=.012, lip=.003, mirror=True, T0=lambda b_: .14 * (2 * b_ - 1) ** 2, T1=lambda b_: 1 - .14 * (2 * b_ - 1) ** 2, art=art_jog(0, .0018, 0))
    M.density = 1.0


def field_legs(D, M, L, T):
    TH, SHN = "DEF-thigh.L", "DEF-shin.L"
    # hip plates hang from the belt
    plate(M, L, (.752, .944), (20, 134), .0075, .0120, "enamel", TH, bev=.0044, step=.030, lip=.012, mirror=True, back=True, sided=True, T0=[(0, .812), (.22, .770), (.36, .752), (.66, .752), (.80, .770), (1, .806)], T1=[(0, .902), (.3, .944), (.8, .944), (1, .916)],
          h=lambda a, b: .0060 * math.sin(math.pi * b) + .0060 * a, art=lambda d: (art_jog(.0125, .0052, .0038, cuts=[[(-1, .12), (-.42, .12), (-.24, -.08), (1, -.08)]], slots=[(.30, -.48, .034, .016, 3, 0)])(d), d.text("05" if d.side < 0 else "E.C.", .22 * d.w, .19 * d.t, .0170)))
    # thigh shell and its orange band
    plate(M, L, (.585, .812), (-60, 74), .0040, .0120, "enamel", TH, bev=.0042, step=.030, lip=.012, mirror=True, sided=True, T0=[(0, .618), (.3, .594), (.5, .586), (.7, .594), (1, .618)], T1=[(0, .742), (.22, .778), (.45, .812), (1, .806)], h=lambda a, b: .0060 * math.sin(math.pi * b) ** 1.4,
          art=lambda d: (art_jog(.0120, .0050, .0038, cuts=[[(-.36, -1), (-.36, 1)], [(.36, -1), (.36, 1)]])(d), d.stripes(np.maximum(np.abs(d.y - .16 * d.t) - .0085, .0135 - d.rim), .0105, "accent")))
    plate(M, L, (.592, .770), (82, 288), .0020, .0085, "dark", TH, bev=.0030, step=.034, lip=.008, mirror=True, art=art_jog(.0090, .0036, .0030, cuts=[[(0, -1), (0, 1)]]))
    bellows(M, L, .438, .574, 7, "hose", "x", off=.0020, amp=.0100, seg=36)
    pad(M, L, .506, 0, .064, 62, "enamel", SHN, rise=.014, th=.0100, off=.0110)
    for u in (90, 270):
        p, x, y, n = on(L, .505, u, .0100)
        lathe(M, [(.0290, 0), (.0290, .0080), (.0240, .0120), (.0150, .0120), (.0130, .0170), (.0040, .0180)], p, n, "gun", SHN, 20, True)
    # shin shells
    plate(M, L, (.212, .440), (-74, 74), .0060, .0125, "enamel", SHN, bev=.0044, step=.030, lip=.012, mirror=True, sided=True, T0=[(0, .222), (.3, .214), (.7, .214), (1, .222)], T1=[(0, .402), (.24, .420), (.40, .440), (.60, .440), (.76, .420), (1, .402)], h=lambda a, b: .0080 * (1 - abs(2 * b - 1)) ** 1.6,
          art=lambda d: (art_jog(.0125, .0052, .0038, cuts=[[(-.34, 1), (-.34, .45), (-.20, .28), (-.20, -1)], [(.34, 1), (.34, .45), (.20, .28), (.20, -1)]], slots=[(-.62, -.10, .022, .050, 6, 0), (.62, -.10, .022, .050, 6, 0)])(d), d.paint("accent", np.maximum(np.abs(d.y + .36 * d.t) - .0080, .0130 - d.rim), 1.0)))
    plate(M, L, (.216, .424), (80, 280), .0040, .0110, "gun", SHN, bev=.0036, step=.032, lip=.010, mirror=True, T1=[(0, .400), (.3, .412), (.5, .426), (.7, .412), (1, .400)], art=art_jog(.0105, .0046, .0034, cuts=[[(-.20, 1), (-.20, -1)], [(.20, 1), (.20, -1)]], slots=[(-.58, .2, .030, .034, 4, 0), (.58, .2, .030, .034, 4, 0)]))


def field_boots(D):
    """Sealed boots: locking ring, tall armoured shaft, ankle joint and a thick lugged sole."""
    M, S = D.B, D.S
    S["foot"], S["ank"] = foot_surfaces(1.07, 1.12)
    S["ank"] = Limb([(z, (v[0], v[1], v[2]), v[3] * 1.10, v[4] * 1.10, v[5] * 1.10, v[6]) for z, v in zip(S["ank"].ts, S["ank"].v)])
    Ft, A = S["foot"], S["ank"]
    SHN, FT, TO = "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
    boot_shell(M, S, D.mats, voxel=.0085)
    bellows(M, A, .150, .196, 3, "hose", "x", off=.0010, amp=.0070, seg=34)
    cuff_ring(M, A, .2060, .0280, .0030, .0140, "gun", SHN, seg=38, bolts=12)
    cuff_ring(M, A, .2060, .0110, .0150, .0040, "blue", SHN, seg=38)
    plate(M, A, (.088, .176), (-46, 46), .0070, .0095, "gun", FT, bev=.0032, step=.020, lip=.007, mirror=True, T0=[(0, .110), (.3, .096), (.5, .088), (.7, .096), (1, .110)], U0=[(0, -34), (.5, -48), (1, -38)], U1=[(0, 34), (.5, 48), (1, 38)], h=lambda a, b: .0060 * (1 - abs(2 * b - 1)),
          art=art_jog(.0075, .0036, .0028, cuts=[[(-.36, 1), (-.36, -1)], [(.36, 1), (.36, -1)]], slots=[(0, .05, .020, .026, 4, 0)]))
    for u in (94, 266):
        plate(M, A, (.070, .172), (u - 42, u + 42), .0055, .0095, "enamel", FT, bev=.0034, step=.021, lip=.008, mirror=True, T1=[(0, .150), (.3, .172), (.7, .172), (1, .150)], art=art_jog(.0085, .0038, .0028, cuts=[[(-1, .15), (1, .15)]]))
        p, x, y, n = on(A, .104, u, .0140)
        lathe(M, [(.0230, 0), (.0230, .0070), (.0180, .0100), (.0110, .0100), (.0090, .0135), (.0030, .0140)], p, n, "gun", FT, 18, True)
    plate(M, A, (.076, .176), (138, 222), .0060, .0095, "gun", FT, bev=.0032, step=.021, lip=.007, mirror=True, art=art_jog(.0075, .0036, .0028, slots=[(0, .2, .030, .026, 4, 0)]))
    plate(M, Ft, (.104, .197), (-104, 104), .0005, .0110, "enamel", TO, bev=.0038, step=.019, lip=.008, mirror=True, T0=[(0, .088), (.26, .102), (.38, .116), (.62, .116), (.74, .102), (1, .088)], T1=.191,
          art=art_jog(.0080, .0038, .0030, cuts=[[(-.34, -1), (-.34, 1)], [(.34, -1), (.34, 1)]]))
    for k in range(3):
        a = -.002 + k * .035
        w = 64 + 5 * k
        plate(M, Ft, (a, a + .046), (-w, w), .0135 - .0045 * k, .0085, "gun" if k != 1 else "enamel", FT, bev=.0028, step=.021, lip=.007, mirror=True, T0=[(0, a - .010), (.5, a + .004), (1, a - .010)], T1=[(0, a + .030), (.42, a + .046), (.58, a + .046), (1, a + .030)], art=art_jog(.0062, .0030, .0024 if k == 1 else 0))
    plate(M, Ft, (-.088, -.010), (-116, 116), .0010, .0110, "enamel", FT, bev=.0036, step=.021, lip=.007, mirror=True, U0=[(0, -100), (.4, -116), (1, -130)], U1=[(0, 100), (.4, 116), (1, 130)], T0=-.081, art=art_jog(.0078, .0036, .0028, slots=[(0, -.1, .030, .018, 4, 0)]))
    sole(M, FT, TO, kx=1.16, tread=.0255)


# ------------------------------------------------------------------- build ---
def build_field_plate():
    D = Dresser("field_plate", LOOK, IRIS, {"suit": (SUIT, dict(weave=1.2)), "web": (dict(base=((.040, .044, .046), (.070, .076, .078)), thread=(.20, .21, .21), soil=.4), dict(weave=1.9))},
                lambda z, t, c: np.zeros(len(c), bool), armour=True, handles=((.42, .100, .010), (.58, .165, .020)),
                paint=((.64, .64, .615), (.48, .48, .455)), second=((.56, .150, .014), (.38, .092, .009)), accent=((.52, .135, .013), (.66, .205, .026)), trim=((.16, .165, .175), (.36, .37, .385)),
                cloth=((.006, .036, .042), (.014, .064, .070), (.036, .115, .118), (.003, .016, .019), (.010, .020, .023)), cloth_mark=(.50, .47, .40))
    hole = NeckLine(D.P, side=.078, back=.070, front=.080, wide=34)
    suit = D.wear("suit", "Pressure_suit", {"T": trunk_art, "L": leg_art, "R": leg_art, "AL": sleeve_art, "AR": sleeve_art}, hole, L_ARM - .010, .200, ease=(.012, .017, .018), k=.80, crush=.90, belt=BELT, blouse=.0, tuck=True)
    A, T, L = D.shape(suit, L_ARM - .012, (.93, 1.46), (.10, .93))
    top = [(1.475, .008, .180, .106, .128), (1.520, .010, .160, .084, .116)]
    K = barrel(T, [1.10, 1.14, 1.18, 1.22, 1.26, 1.30, 1.34, 1.38, 1.42], .010, 2.5, top=top)
    for v in K.v:
        v[3] = min(v[3], .196)
    M = D.X
    hard_torso(D, M, T, K)
    # waist joint
    bellows(M, T, 1.046, 1.108, 3, "hose", "x", off=.0065, amp=.0085, seg=44, mirror=False)
    cuff_ring(M, T, 1.1240, .0340, .0060, .0150, "gun", "DEF-spine.002", seg=48, mirror=False, bolts=18)
    cuff_ring(M, T, 1.1240, .0120, .0190, .0040, "blue", "DEF-spine.002", seg=48, mirror=False)
    belt(M, T, BELT, .046, .0050, .0055, mat="leather")
    for u, w, h_, dp, kd in ((34, .050, .068, .030, "soft"), (-34, .050, .068, .030, "hard"), (62, .056, .080, .034, "hard"), (-64, .066, .086, .036, "soft"), (112, .058, .076, .032, "soft"), (180, .110, .062, .038, "soft")):
        pouch(M, on(T, BELT - .012, u, .012 + dp / 2), w, h_, dp, PE_, kd)
    # tether reel with its hook on the right hip, spare air bottle on the left
    p, x, y, n = on(T, BELT - .010, -100, .012)
    lathe(M, [(.0360, 0), (.0360, .006), (.0300, .008), (.0300, .026), (.0360, .028), (.0360, .034), (.0280, .037), (.0120, .037), (.0100, .044), (.0030, .045)], p, n, "gun", PE_, 26)
    for k in range(5):
        lathe(M, [(.0302, .0095 + .0033 * k), (.0318, .0112 + .0033 * k), (.0302, .0128 + .0033 * k)], p, n, "cord", PE_, 22, wear=False, caps=(False, False))
    e = p + n * .018 - y * .031
    tube(M, [e + x * .010, e + x * .020 - y * .030, e + x * .012 - y * .058], .0024, "cord", PE_, 6, 12)
    ring_ = e + x * .012 - y * .078
    tube(M, [ring_ + (x * math.sin(q) + y * math.cos(q) * 1.45) * .0135 for q in np.linspace(.35, 2 * math.pi - .05, 19)], .0031, "steel", PE_, 7, 30)
    for i, u in enumerate((134, 147)):
        q = on(T, BELT - .010, u, .030)
        lathe(M, [(.010, -.052), (.0165, -.046), (.0165, .034), (.0120, .042), (.0075, .044), (.0075, .054), (.0100, .055), (.0100, .062), (.0030, .063)], q[0], (0, 0, 1), "enamel" if i else "blue", PE_, 16)
    f0 = on(T, 1.002, 0, .0120)
    for k, (w, top_) in enumerate(((.038, -.118), (.056, -.074), (.070, -.030))):       # three lames in front, the upper ones over the lower
        g = up_frame(f0[0] + vec(0, .0100 - .0060 * k, 0), unit(vec(0, -1, -.10)))
        plate(M, Flat(g, -7), (top_ - .052, top_ + .016), (-w, w), 0, .0090, "enamel" if k == 1 else "gun", PE_, bev=.0032, step=.018, lip=.007, T0=[(0, top_ - .024), (.30, top_ - .040), (.5, top_ - .052), (.70, top_ - .040), (1, top_ - .024)],
              h=lambda a, b: .0070 * (1 - abs(2 * b - 1)), art=art_jog(.0070, .0034, .0026 if k else 0))
    f0 = on(T, 1.000, 180, .0120)
    for k, (w, top_) in enumerate(((.078, -.092), (.096, -.040))):
        g = up_frame(f0[0] + vec(0, -.0020 + .0060 * k, 0), unit(vec(0, 1, -.05)))
        plate(M, Flat(g, -4), (top_ - .058, top_ + .018), (-w, w), 0, .0090, "enamel" if k else "gun", PE_, bev=.0032, step=.020, lip=.007, T0=[(0, top_ - .034), (.5, top_ - .058), (1, top_ - .034)], art=art_jog(.0070, .0034, .0026))
    life_pack(M, K, CH_)
    field_arms(D, M, A)
    field_legs(D, M, L, T)
    H = field_helmet(M)
    kit = settle_kit(D)
    route = dict(raw=[vec(.096, -.110, 1.500), vec(.116, -.085, 1.530), vec(.132, -.046, 1.560), vec(.138, -.006, 1.575), vec(.140, .030, 1.575), vec(.140, .062, 1.565), vec(.136, .092, 1.545), vec(.130, .114, 1.520), vec(.124, .126, 1.495)],
                 out=[vec(.70, -.90, 0), vec(.90, -.55, 0), vec(1, -.25, 0), vec(1, 0, 0), vec(1, .18, 0), vec(.95, .38, 0), vec(.88, .55, 0), vec(.80, .70, 0), vec(.72, .80, 0)],
                 reach=[.10, .13, .155, .165, .165, .155, .14, .12, .10], slope=[62, 55, 49, 46, 46, 50, 57, 64, 70], x=.17, flare=.25)
    shoulder_cape(D, [suit] + kit, lens=(.16, .24, .34, .42, .48, .52, .53, .50, .42), W=.52, seed=5, route=route, tie=.045)
    field_gloves(D, D.X)
    field_boots(D)
    return sealed(D, 1.85, more=D.built)


if __name__ == "__main__":
    finish(build_field_plate(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
