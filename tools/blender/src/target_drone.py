# ============================================================================
#  TRAINING DRONE  (id: target_drone)   friendly practice target, 1.4 m
#  A round teal body with a glowing green bullseye bolted to its nose, two
#  little eyes above it, a pair of stabiliser fins and a ducted fan below.
#  Bones: body, fan (spins about its own length) and fin (left and right).
# ============================================================================
ID = "target_drone"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BD, FN, FI = "body", "fan", "fin.L"
HULL, WHITE, GUN, DARK = "enamel", "blue", "gun", "dark"
GREEN = (.0075, .190, .026)
C0 = vec(0, 0, .800)


def surfaces():
    s = {}
    s["body"] = Limb([(y, (0, y, .800), a, a, a, 2.0) for y, a in ((-.262, .300), (-.236, .336), (-.180, .372), (-.090, .396), (.000, .400), (.090, .392), (.180, .360), (.250, .304), (.310, .222), (.345, .140))], front=(0, 0, 1))
    s["dish"] = Dish((0, -.292, .800), .32)
    return s


# ----------------------------------------------------------------- artwork ---
def tile(r0, r1, band, half, words=(), hits=(), notch=False, dead=False):
    """Target tile: white enamel with a ring of luminous paint at radius `band`."""
    def art(d):
        W, H = d.w / 2, d.t / 2
        r = r0 + (d.y / d.t + .5) * (r1 - r0)
        d.raise_(d.rim - .0030, .0008, .0014)
        d.paint("trim", d.rim - .0032)
        sd = np.maximum(np.abs(r - band) - half, .0062 - d.rim)
        d.sink(np.abs(r - band) - half, .0007, .0012)
        d.groove(np.abs(np.abs(r - band) - half - .0035), .0011, .0009)
        if not dead:
            d.paint("cut", sd - .0008, .82, .0010)
            d.paint("glow", sd, 1.0, .0010)
            for k in (.45, -.45):                                       # brush streaks
                d.m["glow"] = (d.m["glow"] * (1 - .22 * np.exp(-((r - band - half * k) / .0016) ** 2))).astype(np.float32)
            worn(d, "glow", 1.35)
        else:
            d.paint("cut", sd, .85, .0010)
        if notch:                                                       # aiming mark
            d.paint("decal", np.maximum(np.abs(d.x) - .0022, .0050 - d.rim), 1.0)
        for s, x, y, h, q in words:
            d.text(s, x * W, y * H, h, q)
        worn(d, "decal", 1.35)
        d.bolts(.0110, .0040)
        for cx, cy, q in hits:
            splat(d, cx * W, cy * H, q)
        if hits and "glow" in d.m:
            for cx, cy, q in hits:
                d.m["glow"] = (d.m["glow"] * np.clip((np.hypot(d.x - cx * W, d.y - cy * H) - q * .75) / (q * .35), .0, 1)).astype(np.float32)
        d.dents(5, (.003, .009), .0006)
        d.scrapes(3)
        d.aged(.8)
    return art


# ------------------------------------------------------------------- parts ---
def target(M, S):
    """Segmented bullseye on the nose, inside a rubber bumper."""
    D, f = S["dish"], vec(0, -1, 0)
    c = D.c
    lathe(M, [(.310, -.050), (.330, -.034), (.330, -.008), (.312, .000), (.302, -.010), (.300, -.034), (.060, -.012), (.056, -.020)], c, f, DARK, BD, 64, caps=(False, False))
    ring = lambda r0, r1, n, off0, band, half, special: [plate(M, D, (r0, r1), (360 * k / n + off0, 360 * (k + 1) / n + off0), .004, .0130, special.get(k, {}).get("mat", WHITE), BD, bev=.0034, step=.0200, lip=.008, seed=20 + k + n,
                                                               U0=[(q / 4, 360 * k / n + off0 + math.degrees(.0022 / (r0 + (r1 - r0) * q / 4))) for q in range(5)], U1=[(q / 4, 360 * (k + 1) / n + off0 - math.degrees(.0022 / (r0 + (r1 - r0) * q / 4))) for q in range(5)],
                                                               art=special.get(k, {}).get("art") or tile(r0, r1, band, half, **{a: b for a, b in special.get(k, {}).items() if a not in ("mat", "art")})) for k in range(n)]
    ring(.072, .180, 4, 45, .128, .0135, {0: dict(words=[("5", .0, -.72, .0140, 0)]), 1: dict(hits=[(.30, .25, .0075)]), 3: dict(hits=[(-.2, -.35, .0060), (.45, .50, .0050)])})
    ring(.186, .298, 8, 22.5, .243, .0170, {7: dict(words=[("3", 0, .74, .0160, 0)], notch=False), 1: dict(hits=[(.15, -.20, .0095)]), 2: dict(mat=HULL, art=panel(.0090, .0036, 0, .0042, hazard=[(0, .0, 1.0, .46, .0240)])), 4: dict(dead=True, hits=[(-.30, .10, .0110)]), 5: dict(hits=[(.55, .65, .0070)])})
    # bullseye
    lathe(M, [(.0700, -.004), (.0700, .012), (.0650, .018), (.0560, .018), (.0520, .012)], c, f, GUN, BD, 40, caps=(False, False))
    lathe(M, [(.0530, .0110), (.0420, .0175), (.0240, .0215), (.0010, .0230)], c, f, "light", BD, 32, wear=False)
    for q in (.0225, .0390):
        lathe(M, [(q - .0032, .0150), (q - .0028, .0246 - q * .085), (q + .0028, .0240 - q * .095), (q + .0032, .0130)], c, f, DARK, BD, 32, caps=(False, False))
    for k in range(4):
        a = rad(90 * k)
        e = vec(math.sin(a), 0, math.cos(a))
        box(M, (c + e * .0610 + f * .0190, np.cross(e, f), e, f), (.0140, .0230, .0060), DARK, BD, .0018, 2)
    # rubber bumper held by steel clamps
    tube(M, [c + vec(math.sin(rad(a)), 0, math.cos(rad(a))) * .3330 + vec(0, .022, 0) for a in range(0, 361, 10)], .0235, "rubber", BD, 12, 73, caps=(False, False))
    for k in range(8):
        a = rad(45 * k + 22.5)
        e, x = vec(math.sin(a), 0, math.cos(a)), vec(math.cos(a), 0, -math.sin(a))
        o = c + e * .3330 + vec(0, .020, 0)
        box(M, (o + e * .0215, x, -f, e), (.0380, .0640, .0110), GUN, BD, .0030, 2)
        box(M, (o + f * .0210, x, e, f), (.0380, .0500, .0110), GUN, BD, .0030, 2)
        lathe(M, [(.0085, -.004), (.0085, .0040), (.0060, .0060), (.0010, .0062)], o + f * .0265, f, DARK, BD, 8)


def eyes(M, S):
    """Camera pod: two round lenses under a little hood."""
    o = vec(0, -.215, 1.196)
    X, Y, Z = vec(1, 0, 0), unit(vec(0, 1, .20)), unit(vec(0, -.20, 1))
    box(M, (o, X, Y, Z), (.215, .135, .086), HULL, BD, .0200, 3, taper=(.90, .88), cuts=4)
    box(M, (o - Y * .064 - Z * .002, X, Y, Z), (.180, .024, .058), DARK, BD, .0090, 3)
    box(M, (o - Y * .070 + Z * .040, X, unit(Y - Z * .22), unit(Z + Y * .22)), (.206, .060, .0110), WHITE, BD, .0040, 2, taper=(.96, .94), cuts=3)
    for s in (-1, 1):
        p, n = o + X * .046 * s - Y * .0740 - Z * .003, -Y
        lathe(M, [(.0250, -.004), (.0270, .003), (.0250, .009), (.0205, .009), (.0190, .004)], p, n, GUN, BD, 26, caps=(False, False))
        lathe(M, [(.0192, .0036), (.0160, .0068), (.0090, .0090), (.0006, .0098)], p, n, "light", BD, 22, wear=False)
        lathe(M, [(.0085, .0070), (.0088, .0102), (.0112, .0096), (.0116, .0060)], p, n, DARK, BD, 22, caps=(False, False))
        lathe(M, [(.0075, -.004), (.0095, .000), (.0095, .012), (.0060, .016)], o + X * .110 * s + Y * .010, X * s, DARK, BD, 14)
    lathe(M, [(.0040, .000), (.0052, .002), (.0040, .004)], o - Y * .0755 - Z * .018, -Y, "brass", BD, 10)
    for s in (-1, 1):                                                   # feed lines into the hull
        a, b = o + X * .070 * s + Y * .060, vec(.105 * s, -.045, 1.196)
        tube(M, [a, a + Y * .035 + Z * .012, (a + b) / 2 + vec(0, .010, .034), b + vec(0, 0, .030), b], .0085, "hose", BD, 10, 18, ribs=22)


def hull(M, S):
    B = S["body"]
    kw = dict(bev=.0040, step=.0240, lip=.010)
    plate(M, B, (-.255, .335), (-180, 180), -.002, .006, GUN, BD, bev=.0020, step=.050, lip=.005)
    # nose band: alternate teal and striped panels
    for k in range(8):
        a = 45 * k
        g = .55
        plate(M, B, (-.238, -.122), (a - 22.5 + g, a + 22.5 - g), .0060, .0120, HULL, BD, seed=40 + k, art=panel(.0085, .0036, .0200, .0040, hazard=[(0, 0, 1.0, 1.0, .0300)] if k % 2 else (), hits=[(.35, .1, .0090)] if k == 6 else (), words=[("TD-04", 0, .0, .0200, 180)] if k == 2 else ()), **kw)
    for y, r in ((-.115, .4010), (.112, .3990)):                          # ribs between the bands
        lathe(M, [(r - .012, -.0060), (r + .004, -.0060), (r + .0065, -.003), (r + .0065, .003), (r + .004, .0060), (r - .012, .0060)], C0 + vec(0, y, 0), vec(0, 1, 0), DARK, BD, 72, caps=(False, False))
    lathe(M, [(.4045, .1190), (.4075, .1220), (.4045, .1250)], C0, vec(0, 1, 0), "light", BD, 72, wear=False, caps=(False, False))
    # waist: big bolted panels with stencils; the side ones make room for the fins
    words = {0: [("NO STEP", 0, .30, .0140, 0)], 1: [("04", -.08, 0, .0800, 90)], 7: [("04", .08, 0, .0800, -90)], 3: [("PRACTICE", -.46, 0, .0190, 90), ("ROUNDS ONLY", -.26, 0, .0125, 90)], 5: [("RANGE UNIT", .46, 0, .0170, -90), ("RETURN TO CRADLE", .26, 0, .0090, -90)]}
    for k in range(8):
        a, g = 45 * k, .55
        plate(M, B, (-.106, .103), (a - 22.5 + g, a + 22.5 - g), .0060, .0135, HULL if k != 5 else WHITE, BD, seed=60 + k, ea=(.08, .92), eb=(.08, .92),
              art=panel(.0105, .0044, .0230, .0048, words=[] if k in (2, 6) else words.get(k, []), hazard=[(.74 if k == 1 else -.74, 0, .17, 1.0, .0260)] if k in (1, 7) else (), cuts=[[(-1, .45), (-.35, .45), (-.2, .30), (.2, .30), (.35, .45), (1, .45)]] if k == 4 else [], slots=[(.42 if k == 3 else -.42, 0, .070, .100, 7, 90)] if k in (3, 5) else [],
                        hits=[(.62, -.62, .0110)] if k == 7 else [(.05, .72, .0080)] if k == 3 else ()), **kw)
    # welded repair patch over an old hit
    fr = on(B, -.058, 250, .0195)
    p, x, y, n = fr
    box(M, (p + n * .0020, unit(x + y * .25), unit(np.cross(n, unit(x + y * .25))), n), (.095, .072, .0050), GUN, BD, .0020, 1)
    # tail: six panels round a service hatch
    for k in range(6):
        a, g = 60 * k + 30, .8
        plate(M, B, (.130, .286), (a - 30 + g, a + 30 - g), .0050, .0120, (HULL, WHITE)[k in (1, 4)], BD, seed=80 + k, art=panel(.0090, .0038, .0220, .0044, slots=[(0, -.10, .100, .060, 7, 0)] if k in (2, 3) else [], hazard=[(0, .66, 1.0, .20, .0240)] if k in (0, 5) else ()), **kw)
    # power pack on the back: latches, gauge lights, charge port and lead
    o, X, Y, Z = vec(0, .345, .800), vec(1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)
    lathe(M, [(.215, -.055), (.226, -.040), (.226, -.024), (.205, -.012), (.150, -.006), (.080, -.004)], o, Z, GUN, BD, 48, caps=(False, False))
    box(M, (o + Z * .016, X, Y, Z), (.230, .250, .070), DARK, BD, .0130, 3, taper=(.92, .92), cuts=3)
    plate(M, Flat((o + Z * .046, X, Y, Z)), (-.095, .095), (-.088, .088), .000, .0100, WHITE, BD, bev=.0034, step=.0240, lip=.010, art=panel(.0090, .0036, 0, .0044, words=[("CELL 04", .0, .52, .0170, 0), ("28 V", 0, .10, .0170, 0)], hazard=[(0, -.68, 1.0, .20, .0200)]))
    for s in (-1, 1):
        box(M, (o + X * .112 * s + Y * .055 + Z * .034, X, Y, Z), (.024, .050, .034), GUN, BD, .0036, 2)
        box(M, (o + X * .112 * s - Y * .055 + Z * .034, X, Y, Z), (.024, .050, .034), GUN, BD, .0036, 2)
        tube(M, [o + X * .121 * s - Y * .070 + Z * .020, o + X * .136 * s - Y * .070 + Z * .046, o + X * .136 * s + Y * .070 + Z * .046, o + X * .121 * s + Y * .070 + Z * .020], .0048, "gun", BD, 8, 20)
    for k in range(4):
        q = o + X * (-.030 + .020 * k) + Y * .1120 + Z * .049
        lathe(M, [(.0066, -.002), (.0066, .004), (.0048, .005)], q, Z, GUN, BD, 12, caps=(False, False))
        lathe(M, [(.0050, .0030), (.0030, .0056), (.0004, .0062)], q, Z, "light" if k < 3 else DARK, BD, 10, wear=False)
    a, b = o + X * .070 - Y * .120 + Z * .020, vec(.130, .245, .545)
    lathe(M, [(.0170, -.010), (.0170, .010), (.0130, .016)], a, -Y, GUN, BD, 16)
    tube(M, [a, a - Y * .045 + Z * .004, (a + b) / 2 + vec(.030, .040, -.030), b + vec(.010, .040, -.020), b], .0110, "hose", BD, 10, 24, ribs=30)


def fins(M, S):
    """Two stubby fins on pivots, each with a trim flap and a tip light."""
    r = vec(.402, .020, .815)
    Z = unit(vec(1, .10, .16))                                           # along the span
    Y = unit(vec(0, 1, 0) - Z * Z[1])
    X = np.cross(Y, Z)
    n0 = vec(1, 0, .03)
    lathe(M, [(.078, -.016), (.088, -.004), (.088, .010), (.076, .018), (.060, .018), (.052, .010)], r + n0 * .010, n0, GUN, BD, 36, True, caps=(False, False))
    lathe(M, [(.0560, .0080), (.0590, .0130), (.0620, .0180)], r + n0 * .010, n0, "light", BD, 36, True, wear=False, caps=(False, False))
    lathe(M, [(.050, -.020), (.050, .030), (.040, .038), (.030, .038)], r + n0 * .010, Z, DARK, FI, 28, True)
    o = r + Z * .048
    span, chord, tip = .205, .250, .150
    swept = lambda f: o + Z * span * f + Y * .085 * f                   # line of the leading third
    rows = [(f, swept(f), chord + (tip - chord) * f) for f in (0, 1)]
    # core and skins
    for y0, y1, bone in ((-.40, .16, FI), (.205, .44, FI)):
        a, w = (y0 + y1) / 2, y1 - y0
        box(M, (o + Y * chord * a + Z * span / 2 + Y * .0425, X, Y + Z * 0, unit(Z + Y * (.085 / span) * 1.0)), (.0180 if y0 < 0 else .0130, chord * w, span * 1.075), GUN, bone, .0060, 2, taper=(.62, tip / chord), mirror=True, shift=(0, (tip - chord) * a))
    F = lambda s: Flat((o + X * .0085 * s, Y, Z, X * s) if s > 0 else (o + X * .0085 * s, Y, Z, X * s))
    for s in (1, -1):
        e0 = lambda f: chord * -.365 + (chord - tip) * .365 * f + .085 * f
        e1 = lambda f: chord * .135 - (chord - tip) * .135 * f + .085 * f
        u0, u1 = [(0, e0(.06)), (1, e0(.90))], [(0, e1(.06)), (1, e1(.90))]
        plate(M, F(s), (span * .06, span * .90), (e0(.06), e1(.06)), -.0010, .0085, HULL, FI, U0=u0, U1=u1, bev=.0030, step=.0220, lip=.008, mirror=True, sided=True, art=lambda d: panel(.0075, .0032, 0, .0040, hazard=[(0, .62, 1.0, .30, .0240)], words=[("04", 0, -.25, .0340, 0)])(d))
        g0 = lambda f: chord * .225 - (chord - tip) * .225 * f + .085 * f
        g1 = lambda f: chord * .415 - (chord - tip) * .415 * f + .085 * f
        plate(M, F(s), (span * .08, span * .88), (g0(.08), g1(.08)), -.0030, .0070, WHITE, FI, U0=[(0, g0(.08)), (1, g0(.88))], U1=[(0, g1(.08)), (1, g1(.88))], bev=.0026, step=.0240, lip=.006, mirror=True, art=panel(.0060, .0028, 0, 0))
    for f in (.16, .80):                                                 # flap hinges
        q = o + Z * span * f + Y * (chord * .180 - (chord - tip) * .180 * f + .085 * f)
        lathe(M, [(.0060, -.018), (.0110, -.014), (.0110, .014), (.0060, .018)], q, unit(Z + Y * .20), GUN, FI, 12, True)
    q = o + Z * (span + .010) + Y * .085
    box(M, (q, X, Y, Z), (.0200, tip * .82, .0200), DARK, FI, .0060, 2, mirror=True)
    box(M, (q + Z * .0090 - Y * .010, X, Y, Z), (.0110, tip * .42, .0110), "light", FI, .0040, 2, mirror=True)


def top(M, S):
    """Carry handle, aerial and beacon."""
    for s in (-1, 1):
        box(M, (vec(.088 * s, .010, 1.214), vec(1, 0, 0), vec(0, 1, 0), vec(0, 0, 1)), (.036, .062, .030), GUN, BD, .0060, 2, taper=(.8, .8))
    tube(M, [(-.088, .010, 1.212), (-.088, .010, 1.262), (-.062, .010, 1.288), (.062, .010, 1.288), (.088, .010, 1.262), (.088, .010, 1.212)], .0100, GUN, BD, 12, 36)
    tube(M, [(-.052, .010, 1.288), (.052, .010, 1.288)], .0145, "rubber", BD, 12, 14, ribs=7, rib_depth=.14)
    o, z = vec(0, .120, 1.190), vec(0, 0, 1)
    lathe(M, [(.048, -.020), (.048, .010), (.040, .018), (.024, .022), (.020, .040), (.014, .046)], o, z, GUN, BD, 28, caps=(False, True))
    tube(M, [o + z * .040, o + z * .135], .0062, DARK, BD, 10, 6)
    for h in (.070, .092, .114):
        lathe(M, [(.0060, -.003), (.0120, -.003), (.0120, .003), (.0060, .003)], o + z * h, z, "brass", BD, 16)
    p = o + z * .140
    lathe(M, [(.0060, -.006), (.0190, -.004), (.0190, .004), (.0140, .006)], p, z, GUN, BD, 20)
    lathe(M, [(.0135, .004), (.0150, .018), (.0135, .034), (.0080, .042), (.0006, .045)], p, z, "light", BD, 18, wear=False)
    for k in range(4):
        e = vec(math.cos(rad(90 * k + 45)), math.sin(rad(90 * k + 45)), 0)
        tube(M, [p + e * .0170 + z * .002, p + e * .0200 + z * .020, p + e * .0165 + z * .040, p + e * .003 + z * .055], .0020, GUN, BD, 6, 9)
    lathe(M, [(.0060, -.003), (.0060, .003), (.0010, .006)], p + z * .055, z, GUN, BD, 10)
    # whip aerial, a little bent
    q = vec(-.150, .105, 1.160)
    lathe(M, [(.018, -.020), (.018, .006), (.011, .012), (.008, .030)], q, vec(-.25, .1, 1), DARK, BD, 16)
    tube(M, [q + vec(-.004, .002, .020), q + vec(-.022, .010, .100), q + vec(-.044, .030, .180)], lambda f: .0030 - .0015 * f, GUN, BD, 6, 12)


def thruster(M, S):
    """Ducted fan that keeps it in the air."""
    o, z = vec(0, .010, .400), vec(0, 0, -1)
    lathe(M, [(.180, -.050), (.196, -.030), (.196, -.012), (.176, .000), (.150, .006)], o, z, GUN, BD, 44, caps=(False, False))
    for k in range(6):
        a = rad(60 * k)
        e = vec(math.cos(a), math.sin(a), 0)
        box(M, (o + e * .156 + z * .024, np.cross(e, z), e, z), (.026, .018, .050), DARK, BD, .0040, 2)
    lathe(M, [(.140, .036), (.168, .040), (.178, .052), (.178, .070), (.172, .076), (.172, .100), (.178, .106), (.178, .128), (.164, .150), (.150, .152), (.144, .140), (.148, .100), (.148, .060), (.140, .036)], o, z, HULL, BD, 48, caps=(False, False))
    lathe(M, [(.1722, .0790), (.1755, .0880), (.1722, .0970)], o, z, "light", BD, 48, wear=False, caps=(False, False))
    lathe(M, [(.1475, .1180), (.1430, .1260), (.1475, .1340)], o, z, "light", BD, 44, wear=False, caps=(False, False))
    # fan, hub and guide vanes
    lathe(M, [(.020, .020), (.040, .030), (.046, .050), (.046, .084), (.038, .094)], o, z, GUN, FN, 24)
    for k in range(9):
        a = rad(40 * k)
        e, t = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
        w = unit(t * .80 - z * .60)
        box(M, (o + e * .092 + z * .066, w, np.cross(e, w), e), (.050, .0052, .106), DARK, FN, .0020, 1, taper=(1.25, .60))
    lathe(M, [(.036, .100), (.044, .104), (.044, .150), (.034, .176), (.016, .194), (.002, .198)], o, z, GUN, BD, 26)
    lathe(M, [(.0442, .1180), (.0465, .1230), (.0442, .1280)], o, z, "light", BD, 26, wear=False, caps=(False, False))
    for k in range(5):
        a = rad(72 * k + 18)
        e, t = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
        box(M, (o + e * .096 + z * .126, t, z, e), (.0060, .040, .106), GUN, BD, .0020, 1)
    # three stubby pads to park on
    for k in range(3):
        a = rad(120 * k + 90)
        e, t = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
        box(M, (o + e * .186 + z * .108, t, e, vec(0, 0, 1)), (.046, .022, .070), GUN, BD, .0050, 2)
        box(M, (o + e * .196 + z * .166, t, e, vec(0, 0, 1)), (.036, .018, .066), HULL, BD, .0046, 1, cuts=2)
        box(M, (o + e * .196 + z * .2000, t, e, vec(0, 0, 1)), (.046, .028, .016), "rubber", BD, .0040, 2)


# ----------------------------------------------------------------- colours ---
def target_drone_materials():
    return soldier_materials(paint=((.022, .150, .178), (.012, .098, .122)), second=((.560, .560, .520), (.420, .420, .390)), third=((.42, .20, .02), (.30, .14, .015)), shine=((.42, .42, .41), (.26, .26, .265)), mark=(.70, .70, .65), mark2=(.020, .105, .125),
                             accent=((.60, .60, .56), (.45, .45, .42)), steel=((.115, .120, .126), (.200, .205, .212)), dark=((.022, .024, .027), (.050, .053, .058)), primer=(.240, .230, .205), chip=((.110, .110, .110), (.36, .36, .35)), wear=.030, grime=.80, dust=.35,
                             glow=GREEN)


def build_target_drone():
    new_scene("Training Drone")
    CANVASES.reset()
    mats = target_drone_materials()
    S = surfaces()
    M = Mesh()
    for part in (target, eyes, hull, fins, top, thruster):
        part(M, S)
    drone = M.build("Drone", mats)
    log("armour modelled")
    sets = {"target_drone": [(o, None) for o in drone.values()]}
    every = [o for ps in sets.values() for o, _ in ps]
    CANVASES.finish(every, mats.values())
    low, k = .192, 1.176                                                # full size: 1.4 m from the pads to the beacon
    big = lambda p: vec(p[0] * k, p[1] * k, (p[2] - low) * k)
    for o in every:
        o.data.transform(Matrix.Translation((0, 0, -low * k)) @ Matrix.Scale(k, 4))
    for o in every:
        even_normals(o)
    r = vec(.402, .020, .815)
    rig = machine_rig("TrainingDrone", [("root", None, (0, 0, 0), (0, .20, 0)), (BD, "root", big(C0), big(C0) + vec(0, 0, .25)), (FN, BD, big((0, .010, .400)), big((0, .010, .300))), (FI, BD, big(r), big(r) + unit(vec(1, .10, .16)) * .25)])
    ax = tuple(unit(vec(1, .10, .16)))
    POSES[:] = [{}, {FN: [((0, 0, 1), 20)], FI: [(ax, 28)], "fin.R": [((-ax[0], ax[1], ax[2]), 28)]}]
    return dict(rig=rig, sets=sets, mats=mats, power={k: 3.0 for k in sets}, cull=("none",), parts=every, detail=[])


if __name__ == "__main__":
    finish(build_target_drone(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
