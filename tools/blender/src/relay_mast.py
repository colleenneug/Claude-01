# ============================================================================
#  RELAY MAST  (id: relay_mast)   improvised human relay station, 2.8 m
#  A scaffold tower on a heavy steel plinth, two hand-aimed dishes, a drum
#  aerial, a rattling generator with orange lamps and far too much cable.
#  Bones: dish1 and dish2 (turn them on their posts) and fan (generator).
# ============================================================================
ID = "relay_mast"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BD, D1, D2, FN = "mast", "dish1", "dish2", "fan"
GREY, PATCH, YEL, GUN, DARK = "enamel", "blue", "third", "gun", "dark"
X, Y, Z = vec(1, 0, 0), vec(0, 1, 0), vec(0, 0, 1)
ORANGE = (.40, .078, .004)
T0 = vec(.130, .110, 0)                                                  # foot of the tower
LV = (.170, .620, 1.060, 1.480, 1.880, 2.260)                            # levels of the scaffold
half = lambda z: .185 - .092 * (z - .170) / 2.090
post = lambda i, z: T0 + vec((1, -1, -1, 1)[i] * half(z), (-1, -1, 1, 1)[i] * half(z), z)
P1, F1 = T0 + vec(-.115, -.150, 1.700), unit(vec(-.52, -1, .34))         # big dish: hinge, aim
P2, F2 = T0 + vec(.100, .040, 2.300), unit(vec(.90, -.42, .26))


def frame(o, face, up=Z):
    """(origin, right, up, out) of a flat side seen from outside."""
    f = unit(vec(*face))
    u = unit(up - f * float(up @ f))
    return o, np.cross(u, f), u, f


def bar(M, a, b, r, mat, bone=BD, seg=8):
    tube(M, [a, (a + b) / 2, b], r, mat, bone, seg, 4)


def clampon(M, p, d, r, mat=GUN, bone=BD):
    """Scaffold coupler: a collar with a bolt ear."""
    d = unit(d)
    lathe(M, [(r * 1.05, -.018), (r * 1.55, -.015), (r * 1.55, .015), (r * 1.05, .018)], p, d, mat, bone, 10, caps=(False, False))
    e = unit(np.cross(d, vec(.31, .22, .93)))
    box(M, (p + e * r * 1.9, d, np.cross(e, d), e), (.024, .014, .020), mat, bone, .0024, 1)


def lamp(M, p, n, r, bone=BD):
    """Warning lamp in a wire cage."""
    n = unit(n)
    x = unit(np.cross(n, vec(.3, .1, .9)))
    y = np.cross(n, x)
    lathe(M, [(r * 1.5, -r * .5), (r * 1.6, 0), (r * 1.5, r * .30), (r * 1.1, r * .34)], p, n, GUN, bone, 18)
    lathe(M, [(r * 1.02, r * .30), (r * 1.05, r * .9), (r * .80, r * 1.55), (r * .35, r * 1.85), (r * .03, r * 1.9)], p, n, "light", bone, 16, wear=False)
    for k in range(3):
        a = rad(60 * k)
        e = x * math.cos(a) + y * math.sin(a)
        tube(M, [p + e * r * 1.35 + n * r * .3, p + e * r * 1.35 + n * r * 1.3, p + e * r * .75 + n * r * 2.05, p + n * r * 2.15, p - e * r * .75 + n * r * 2.05, p - e * r * 1.35 + n * r * 1.3, p - e * r * 1.35 + n * r * .3], r * .10, GUN, bone, 5, 17)


# ------------------------------------------------------------------- parts ---
def base(M):
    """Steel plinth, chequer deck, corner jacks and ground spikes."""
    box(M, (vec(0, 0, .085), X, Y, Z), (1.040, 1.040, .110), GUN, BD, .0120, 2)
    lathe(M, [(.40, -.010), (.40, .0)], vec(0, 0, .030), Z, DARK, BD, 4)
    texts = {0: [("RELAY 28", -.52, 0, .0420, 0)], 1: [("RM-07", -.40, 0, .0420, 0)], 2: [("DO NOT MOVE", -.30, 0, .0340, 0)], 3: [("RM-07", .42, 0, .0420, 0)]}
    for k, f in enumerate((-Y, X, Y, -X)):
        o, r, u, n = frame(vec(0, 0, .085) + f * .5190, f)
        plate(M, Flat((o, r, u, n)), (-.0480, .0480), (-.4100, .4100), 0, .0110, (GREY, PATCH)[k == 3], BD, bev=.0036, step=.0480, lip=.010, seed=20 + k, art=panel(.0085, .0036, .030, .0050, words=texts[k], hazard=[((.42, .50, .52, -.30)[k], 0, .46, 1.0, .0500)], tint="accent"))
    # deck: chequer plates in four pieces, one of them a rough replacement
    def tread(d):
        art_jog(.0100, .0040, .0050)(d)
        a = np.abs(((d.x + d.y) / .034) % 1 - .5) * .034
        b = np.abs(((d.x - d.y) / .034) % 1 - .5) * .034
        s = np.floor((d.x + d.y) / .034) + np.floor((d.x - d.y) / .034)
        q = np.where(s % 2 == 0, np.hypot(a * 1.0, b * .28), np.hypot(a * .28, b * 1.0)) - .0036
        q = np.maximum(q, .0150 - d.rim)
        d.raise_(q, .0011, .0010)
        d.paint("trim", q + .0004, .75, .0010)
        d.aged(1.2)
        d.scuffs(6)
        d.stain(d.w * .18, -d.t * .15, .060)
    F = Flat((vec(0, 0, .1400), X, Y, Z))
    for i, (a, b, c, d) in enumerate(((-.505, -.006, -.505, -.006), (.006, .505, -.505, -.006), (-.505, -.006, .006, .505), (.006, .505, .006, .505))):
        plate(M, F, (a, b), (c, d), 0, .0080, GUN if i != 1 else PATCH, BD, bev=.0026, step=.0640, lip=.008, seed=30 + i, art=tread)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = vec(.500 * sx, .500 * sy, 0)
            e = unit(vec(sx, sy, 0))
            box(M, (c + Z * .092, unit(np.cross(Z, e)), e, Z), (.150, .130, .150), YEL, BD, .0120, 2, cuts=3)
            q = c + e * .088
            lathe(M, [(.020, -.060), (.026, -.054), (.026, .060), (.020, .066)], q + Z * .110, Z, GUN, BD, 14)
            lathe(M, [(.0135, -.120), (.0135, .130)], q + Z * .110, Z, DARK, BD, 10)
            lathe(M, [(.052, .000), (.056, .006), (.050, .016), (.026, .022), (.018, .040)], q, Z, GUN, BD, 20)
            bar(M, q + Z * .232 - unit(np.cross(Z, e)) * .038, q + Z * .232 + unit(np.cross(Z, e)) * .038, .0060, GUN)
            for s in (-1, 1):
                lathe(M, [(.0110, -.003), (.0110, .004), (.0080, .0075), (.0010, .0080)], c + Z * .167 + unit(np.cross(Z, e)) * .048 * s, Z, GUN, BD, 6)


def tower(M):
    """Bolted scaffold: four posts, ring beams, cross braces, ladder rungs up one side."""
    for i in range(4):
        tube(M, [post(i, z) for z in (.140, .9, 1.6, 2.300)], .0190, YEL if i == 1 else GUN if i == 2 else GREY, BD, 10, 14)
        box(M, (post(i, .160), X, Y, Z), (.092, .092, .0160), GUN, BD, .0030, 1)
        for sx in (-1, 1):
            lathe(M, [(.0085, 0), (.0085, .006), (.0060, .009), (.0010, .0095)], post(i, .168) + X * .033 * sx + Y * .033 * sx, Z, DARK, BD, 6)
    for j, z in enumerate(LV[1:]):
        for i in range(4):
            a, b = post(i, z), post((i + 1) % 4, z)
            bar(M, a, b, .0125, GUN if (i + j) % 3 else PATCH)
            clampon(M, a, Z, .0190)
    for j in range(5):
        for i in range(4):
            if (i, j) == (1, 2):                                          # a brace that never got replaced: lashed cable instead
                continue
            a, b = post(i, LV[j] + .030), post((i + 1) % 4, LV[j + 1] - .030)
            bar(M, a, b, .0085, GUN)
            if (i + j) % 2:
                a, b = post((i + 1) % 4, LV[j] + .030), post(i, LV[j + 1] - .030)
                bar(M, a, b, .0085, GUN)
                m = (a + b) / 2
                box(M, (m, unit(b - a), unit(np.cross(b - a, m - T0 - Z * m[2])), unit(m - T0 - Z * m[2])), (.044, .044, .010), DARK, BD, .0020, 1)
    for z in np.arange(.40, 2.1, .235):
        bar(M, post(2, z), post(3, z), .0100, GUN)
    # sign plates hung on the front
    for z, w, hh, mat, art in ((.850, .250, .170, YEL, panel(.0080, .0034, 0, .0050, words=[("DANGER", 0, .34, .0300, 0), ("LIVE CABLE", 0, -.20, .0190, 0)], hazard=[(0, -.72, 1.0, .20, .0300)])),
                               (1.285, .200, .130, GREY, panel(.0080, .0034, 0, .0046, words=[("RM-07", .02, .20, .0290, 0), ("KEEP CLEAR", .02, -.42, .0120, 0)]))):
        o = (post(0, z) + post(1, z)) / 2 - Y * .024
        plate(M, Flat(frame(o, -Y + Z * .05)), (-hh / 2, hh / 2), (-w / 2, w / 2), 0, .0060, mat, BD, bev=.0020, step=.0480, lip=.006, back=True, art=art, seed=int(z * 100))
        for s in (-1, 1):
            box(M, (o + X * (w / 2 - .022) * s + Z * (hh / 2 - .010) + Y * .012, X, Y, Z), (.018, .034, .022), GUN, BD, .0026, 1)
    # head plate
    box(M, (T0 + Z * 2.300, X, Y, Z), (.270, .270, .0200), GREY, BD, .0040, 2, cuts=3)
    for i in range(4):
        p = T0 + vec((1, -1, -1, 1)[i] * .070, (-1, -1, 1, 1)[i] * .070, 2.200)
        box(M, (p + Z * .050, X, Y, Z), (.012, .050, .090), GUN, BD, .0024, 1)


def bowl(M, hinge_, face, R, bone, tiles, patch, words, seed):
    """Dish of riveted petals on a ribbed back, with a feed horn on three struts."""
    o, r, u, f = frame(hinge_ + face * .110, face)
    D = Dish(o, -.62 / R * .5, face)
    w = 360 / tiles
    for k in range(tiles):
        a0, a1 = w * k, w * (k + 1)
        g = lambda t: math.degrees(.0016 / t)
        mat = PATCH if k == patch else YEL if k == (patch + 3) % tiles and tiles > 6 else GREY
        plate(M, D, (.055, R), (a0, a1), .002, .0060, mat, bone, bev=.0020, step=.0420, lip=.006, back=True, seed=seed + k, U0=[(q / 4, a0 + g(.055 + (R - .055) * q / 4)) for q in range(5)], U1=[(q / 4, a1 - g(.055 + (R - .055) * q / 4)) for q in range(5)],
              art=panel(.0060, .0030, .0240, .0036, words=words if k == 0 else (), hazard=[(0, .84, 1.0, .10, .0300)] if k in (2, 5) else (), hits=[(.2, .1, .0110)] if k == 3 else ()))
        m = w * k                                                         # rib behind every seam
        tube(M, [D.P(t, m) - D.N(t, m) * .012 for t in (.050, R * .55, R * .97)], .0070, GUN, bone, 6, 7)
    tube(M, [D.P(R, a) for a in np.linspace(0, 360, 33)], .0085, GUN, bone, 7, 41, caps=(False, False))
    lathe(M, [(.066, -.050), (.074, -.040), (.074, -.014), (.058, -.006), (.058, .004), (.050, .012), (.020, .012), (.016, .030)], o, f, DARK, bone, 24)
    tip = o + f * R * .98
    for k in range(3):
        a = 120 * k + 60
        tube(M, [D.P(R * .90, a), (D.P(R * .90, a) + tip) / 2 + D.N(R * .9, a) * .010, tip], .0060, GUN, bone, 6, 7)
    s = R / .34
    lathe(M, [(.012 * s, .060 * s), (.026 * s, .052 * s), (.030 * s, .020 * s), (.030 * s, -.020 * s), (.042 * s, -.050 * s), (.038 * s, -.052 * s), (.024 * s, -.024 * s), (.002, -.020 * s)], tip, f, GREY, bone, 18)
    lathe(M, [(.0305 * s, -.004), (.0330 * s, .000), (.0305 * s, .004)], tip + f * .010, f, "light", bone, 18, wear=False, caps=(False, False))
    # yoke and pivot
    for s_ in (-1, 1):
        box(M, (o - f * .070 + r * .066 * s_, r, u, f), (.014, .060, .110), YEL, bone, .0030, 1, cuts=2)
    lathe(M, [(.018, -.084), (.022, -.080), (.022, .080), (.018, .084)], o - f * .096, r, GUN, bone, 14)
    tube(M, [tip + f * .030, tip + f * .055 - u * .030, (tip + D.P(R * .90, 180)) / 2 - u * .030 + f * .02, D.P(R * .96, 180) + f * .010 - u * .010, D.P(R * .80, 180) - f * .040, o - f * .080 - u * .050], .0060, "hose", bone, 7, 26)
    return o


def aerials(M):
    # big dish on a side bracket, aimed by a threaded rod
    bowl(M, P1, F1, .345, D1, 8, 2, [("RM-07", 0, .46, .0300, 0)], 40)
    n1 = unit(F1 * vec(1, 1, 0))
    c = P1 - n1 * .030
    for z in (-.075, .075):
        a = post(1, P1[2] + z)
        box(M, ((a + c + Z * z) / 2, unit(c + Z * z - a), np.cross(Z, unit(c + Z * z - a)), Z), (float(np.linalg.norm(c + Z * z - a)) + .060, .040, .020), GUN, BD, .0036, 1)
        clampon(M, a, Z, .0190, YEL)
    lathe(M, [(.016, -.120), (.022, -.114), (.022, .114), (.016, .120)], c, Z, GUN, BD, 16)
    lathe(M, [(.030, -.040), (.034, -.034), (.034, .034), (.030, .040)], c, Z, DARK, D1, 18)
    box(M, (c + F1 * .030, np.cross(Z, n1), Z, n1), (.120, .050, .034), DARK, D1, .0050, 2)
    # second dish on the head plate
    bowl(M, P2 + Z * .090, F2, .210, D2, 6, 4, [("B", 0, .30, .0240, 0)], 60)
    lathe(M, [(.046, .000), (.050, .008), (.046, .018), (.024, .024), (.022, .090)], P2 + Z * .008, Z, GUN, BD, 20)
    lathe(M, [(.030, -.026), (.034, -.022), (.034, .022), (.030, .026)], P2 + Z * .090, Z, DARK, D2, 18)
    # drum aerial lower down the back
    o, r, u, f = frame(T0 + vec(.010, .200, 1.270), vec(.25, 1, .06))
    lathe(M, [(.030, -.080), (.090, -.066), (.128, -.040), (.134, -.030), (.134, .044), (.126, .052)], o, f, GREY, BD, 30)
    lathe(M, [(.126, .046), (.100, .066), (.050, .078), (.002, .082)], o, f, PATCH, BD, 30)
    lathe(M, [(.1345, -.016), (.1400, -.013), (.1400, .013), (.1345, .016)], o, f, YEL, BD, 30, caps=(False, False))
    for i in (2, 3):
        bar(M, post(i, 1.270), o - f * .040, .0110, GUN)
    # aerial pole, crossbar yagi and the beacon at the very top
    q = T0 + vec(-.050, .030, 0)
    tube(M, [q + Z * 2.300, q + Z * 2.500, q + Z * 2.700], .0140, GREY, BD, 10, 8)
    lathe(M, [(.034, .000), (.038, .006), (.034, .016), (.018, .022), (.018, .050)], q + Z * 2.308, Z, GUN, BD, 18)
    lamp(M, q + Z * 2.704, Z, .0420)
    a, b = q + vec(-.270, .060, 2.560), q + vec(.200, -.045, 2.560)
    bar(M, a, b, .0085, GUN)
    clampon(M, q + Z * 2.560, Z, .0140, YEL)
    e = unit(np.cross(Z, b - a))
    for i in range(7):
        p = a + (b - a) * (.03 + i / 6.4)
        ln = .115 - .0085 * i
        bar(M, p - e * ln, p + e * ln, .0042, GUN if i % 3 else "brass", seg=6)
    tube(M, [q + vec(.012, .020, 2.450), q + vec(.030, .050, 2.600), q + vec(.080, .070, 2.700)], lambda f: .0040 - .0022 * f, DARK, BD, 6, 10)


def generator(M):
    """Battered genset: tank on top, grille with a fan, exhaust, pull cord, two orange lamps."""
    c = vec(-.265, -.230, .148)
    W, D, H = .400, .330, .380
    box(M, (c + Z * (.040 + H / 2), X, Y, Z), (W - .020, D - .020, H - .020), DARK, BD, .0120, 2)
    for s in (-1, 1):                                                    # skid frame of bent tube
        o = c + X * (W / 2 + .012) * s
        tube(M, [o - Y * D * .56 + Z * .022, o - Y * D * .60 + Z * .080, o - Y * D * .60 + Z * (H + .070), o - Y * D * .50 + Z * (H + .110), o + Y * D * .50 + Z * (H + .110), o + Y * D * .60 + Z * (H + .070), o + Y * D * .60 + Z * .080, o + Y * D * .56 + Z * .022, o + Z * .020, o - Y * D * .56 + Z * .022], .0130, YEL, BD, 10, 60, caps=(False, False))
    for y in (-.58, .58):
        for z in (.085, H + .085):
            bar(M, c + X * (W / 2 + .012) + Y * D * y + Z * z, c - X * (W / 2 + .012) + Y * D * y + Z * z, .0110, YEL, seg=10)
    front = Flat(frame(c + vec(0, -D / 2 + .004, .040 + H / 2), -Y))
    # front: control panel left, grille right
    plate(M, front, (-H / 2 + .012, H / 2 - .012), (-W / 2 + .012, -.012), 0, .0120, GREY, BD, bev=.0036, step=.0360, lip=.010, art=panel(.0090, .0038, .0260, .0048, words=[("28 V DC", .0, .34, .0190, 0), ("60 A", 0, .16, .0190, 0)], hazard=[(0, -.80, 1.0, .16, .0300)], tint="accent"))
    plate(M, front, (.020, H / 2 - .012), (.004, W / 2 - .012), 0, .0120, PATCH, BD, bev=.0036, step=.0360, lip=.010, art=panel(.0090, .0038, .0260, .0048, words=[("PATCHED", 0, .20, .0170, 0), ("AGAIN", 0, -.18, .0170, 0)]))
    o, r, u, f = frame(c + vec(.098, -D / 2 - .004, .128), -Y)
    lathe(M, [(.086, -.010), (.092, -.004), (.092, .012), (.084, .018), (.078, .012), (.078, -.020)], o, f, GUN, BD, 34, caps=(False, False))
    for q in (.022, .040, .058, .074):
        lathe(M, [(q - .0028, .0090), (q, .0125), (q + .0028, .0090)], o, f, GUN, BD, 26, caps=(False, False))
    for k in range(4):
        a = rad(45 * k)
        e = r * math.cos(a) + u * math.sin(a)
        bar(M, o + e * .080 + f * .008, o - e * .080 + f * .008, .0030, GUN, seg=6)
    lathe(M, [(.018, -.022), (.018, .000), (.010, .004)], o, f, DARK, FN, 14)
    for k in range(6):
        a = rad(60 * k)
        e, t = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a)
        w = unit(t * .85 + f * .5)
        box(M, (o + e * .044 - f * .010, w, np.cross(e, w), e), (.034, .0030, .056), GREY, FN, .0010, 1)
    # gauges, switches, breaker lamp
    for i, (px, pz, q) in enumerate(((-.150, .190, .0230), (-.090, .190, .0230), (-.120, .140, .0140))):
        p = c + vec(px, -D / 2 - .006, pz)
        lathe(M, [(q * 1.16, .000), (q * 1.20, .008), (q * 1.05, .013), (q * .95, .011)], p, -Y, GUN, BD, 20, caps=(False, False))
        lathe(M, [(q, .0070), (q * .6, .0085), (.0005, .0090)], p, -Y, "light" if i != 1 else "brass", BD, 16, wear=False)
    for k in range(4):
        p = c + vec(-.066 + .0165 * k, -D / 2 - .008, .140)
        lathe(M, [(.0062, .000), (.0062, .006), (.0030, .008), (.0036, .020), (.0010, .022)], p, unit(vec(0, -1, .5 * (-1) ** k)), "brass", BD, 8)
    # sides: louvred doors
    for s in (-1, 1):
        plate(M, Flat(frame(c + vec(s * (W / 2 - .006), 0, .040 + H / 2), X * s)), (-H / 2 + .014, H / 2 - .014), (-D / 2 + .014, D / 2 - .014), 0, .0100, GREY if s < 0 else YEL, BD, bev=.0036, step=.0400, lip=.010, seed=80 + s, art=panel(.0090, .0038, .0260, .0050, slots=[(0, .20, .200, .150, 9, 0)], words=[("FUEL", 0, -.62, .0300, 0)] if s < 0 else [("HOT", 0, -.62, .0340, 0)]))
    # tank with straps and filler cap
    t = c + Z * (H + .078)
    box(M, (t, X, Y, Z), (W - .080, D - .070, .092), PATCH, BD, .0260, 3, taper=(.92, .90), puff=.006, cuts=4)
    for x_ in (-.095, .095):
        strap(M, [t + vec(x_, -.132, -.040), t + vec(x_, -.128, .036), t + vec(x_, -.080, .052), t + vec(x_, .080, .052), t + vec(x_, .128, .036), t + vec(x_, .132, -.040)], [(0, -1, 0), (0, -1, .3), (0, -.2, 1), (0, .2, 1), (0, 1, .3), (0, 1, 0)], .026, .0030, GUN, BD, n=22)
    lathe(M, [(.030, .000), (.034, .006), (.034, .020), (.028, .024), (.010, .024), (.008, .034), (.002, .035)], t + vec(.020, .010, .048), Z, "brass", BD, 18)
    lamp(M, t + vec(-.140, -.090, .046), Z, .0230)
    lamp(M, c + vec(W / 2 - .060, -D / 2 + .040, H + .128), Z, .0230)
    # exhaust: scorched pipe with a rain flap
    e = c + vec(-W / 2 + .060, D / 2 + .020, .250)
    tube(M, [e - Y * .060, e, e + vec(0, .022, .060), e + vec(0, .022, .200), e + vec(-.010, .030, .330)], .0190, "brass", BD, 12, 26)
    lathe(M, [(.024, -.070), (.036, -.060), (.036, .060), (.024, .070)], e + vec(0, .022, .130), Z, GUN, BD, 18)
    box(M, (e + vec(-.012, .044, .352), X, unit(vec(0, 1, .7)), unit(vec(0, -.7, 1))), (.046, .046, .0040), GUN, BD, .0014, 1)


def extras(M):
    """Cable spaghetti, junction cabinet, jerrycan, spare reel, and a lashed repair."""
    # junction cabinet bolted to the tower foot
    c = T0 + vec(.030, -.270, .330)
    box(M, (c, X, Y, Z), (.240, .130, .330), DARK, BD, .0080, 2)
    plate(M, Flat(frame(c - Y * .064, -Y)), (-.155, .155), (-.110, .110), 0, .0100, GREY, BD, bev=.0034, step=.0360, lip=.010, art=panel(.0090, .0036, .0240, .0046, words=[("BUS 04", 0, .52, .0220, 0), ("HIGH VOLTAGE", 0, .28, .0110, 0)], hazard=[(0, -.76, 1.0, .18, .0300)], tint="accent", slots=[(0, -.18, .110, .050, 5, 0)]))
    for k in range(3):
        lathe(M, [(.0080, -.004), (.0095, .003), (.0080, .006)], c + vec(-.040 + .040 * k, -.076, .018), -Y, GUN, BD, 12)
        lathe(M, [(.0072, .003), (.0050, .008), (.0005, .0095)], c + vec(-.040 + .040 * k, -.076, .018), -Y, "light", BD, 10, wear=False)
    box(M, (c + vec(.112, -.072, .0), X, Y, Z), (.016, .020, .050), "brass", BD, .0030, 1)
    for s in (-1, 1):
        box(M, (c + vec(.085 * s, .040, -.170), X, Y, Z), (.030, .060, .060), GUN, BD, .0040, 1)
    # cables. Each run ends in a gland
    g = np.random.default_rng(5)
    ends = []

    def run(pts, r, mat="hose", ribs=0):
        pts = [vec(*p) for p in pts]
        tube(M, pts, r, mat, BD, 7, None if ribs else max(16, len(pts) * 5), ribs=ribs)
        ends.append((pts[0], unit(pts[1] - pts[0]), r))
        ends.append((pts[-1], unit(pts[-2] - pts[-1]), r))
    G = vec(-.265, -.230, .148)
    for k in range(4):                                                   # generator to cabinet, sagging over the deck
        a, b = G + vec(.196, -.060 + .040 * k, .120 + .02 * (k % 2)), c + vec(-.118, -.040 + .026 * k, -.080 + .030 * k)
        run([a, a + X * .050, (a + b) / 2 + vec(g.uniform(-.02, .02), g.uniform(-.03, .03), -.080 - .018 * k), b - X * .050, b], .0095 + .0020 * (k % 2), ribs=26 if k == 1 else 0)
    for k, (i, top) in enumerate(((0, 2.10), (0, 1.60), (1, 1.52), (3, 1.18))):   # up the tower, tied on
        a = c + vec(-.060 + .040 * k, .010, .164)
        off = lambda z, i=i, k=k: post(i, z) + vec(.020 * (-1) ** k, -.026 - .004 * k, 0)
        run([a, a + Z * .060, off(.640), off(.95) + X * g.uniform(-.012, .012), off(1.15), off(top - .10) + X * g.uniform(-.012, .012), off(top)], .0085)
    q = P1 - F1 * .040
    run([post(0, 1.58) + vec(.020, -.030, 0), post(0, 1.52) + vec(-.06, -.09, -.05), (post(0, 1.50) + q) / 2 + vec(0, -.05, -.17), q - Z * .120, q - Z * .050], .0080)
    run([post(0, 2.08) + vec(.020, -.030, 0), post(0, 2.20) + vec(.06, -.06, 0), P2 + vec(.05, -.06, -.02), P2 + vec(.045, -.02, .06)], .0075)
    for z in (.70, 1.02, 1.36, 1.72, 2.02):                              # tape and cable ties
        for i in (0, 1):
            p = post(i, z) + vec(.004, -.014, 0)
            lathe(M, [(.0300, -.010), (.0330, -.008), (.0330, .008), (.0300, .010)], p, Z, "rubber", BD, 12, scale=(1, 1.15), caps=(False, False))
    a, b = post(1, LV[2] + .05), post(2, LV[3] - .05)                     # the missing brace, lashed with cable
    run([a, a * .65 + b * .35 + vec(-.020, 0, -.030), a * .3 + b * .7 + vec(-.016, 0, -.020), b], .0065)
    # ground leads off the plinth
    for k, (sx, y0) in enumerate(((1, -.22), (1, .16), (-1, .30))):
        s = vec(sx, 0, 0)
        run([s * .505 + vec(0, y0, .085), s * .585 + vec(0, y0 + .02, .070), s * .640 + vec(0, y0 + .07, .012), s * .720 + vec(0, y0 + .16 * (-1) ** k, .011), s * .800 + vec(0, y0 + .22 * (-1) ** k, -.020)], .0125, ribs=0)
    for p, d, r in ends:
        lathe(M, [(r * 1.9, -.006), (r * 1.9, .006), (r * 1.45, .010), (r * 1.45, .022), (r * 1.05, .026)], p, d, GUN, BD, 8, caps=(True, False))
    # cable reel and a coil left on the deck
    o = vec(-.300, .290, .245)
    ax = unit(vec(1, .25, 0))
    for s in (-1, 1):
        lathe(M, [(.100, -.006), (.104, .000), (.100, .006), (.030, .008), (.020, .012)], o + ax * .062 * s, ax * s, YEL, BD, 28)
    for k in range(6):
        lathe(M, [(.052, -.0095), (.074 + .004 * (k % 2), 0), (.052, .0095)], o + ax * (-.046 + .0185 * k), ax, "hose", BD, 22, caps=(False, False))
    e = np.cross(Z, ax)
    tube(M, [o + ax * .020 + e * .076, o + ax * .03 + e * .100 - Z * .060, o + ax * .05 + e * .130 - Z * .094, o + ax * .16 + e * .100 - Z * .094, o + ax * .22 + e * .010 - Z * .094], .0085, "hose", BD, 8, 20)
    # jerrycan strapped to the back of the plinth
    j = vec(-.060, .395, .148)
    box(M, (j + Z * .150, X, Y, Z), (.215, .105, .280), YEL, BD, .0200, 3, puff=.004, cuts=4)
    for s in (-1, 1):
        for q, w in (((-.085, .060, .085, .240), .0050), ((-.085, .240, .085, .060), .0050)):
            bar(M, j + vec(q[0], .053 * s, q[1]), j + vec(q[2], .053 * s, q[3]), w, YEL, seg=6)
    for y_ in (-.026, 0, .026):
        tube(M, [j + vec(-.050, y_, .285), j + vec(-.046, y_, .318), j + vec(.046, y_, .318), j + vec(.050, y_, .285)], .0055, YEL, BD, 7, 14)
    lathe(M, [(.018, -.010), (.020, .000), (.020, .016), (.014, .020)], j + vec(.082, 0, .294), unit(vec(.5, 0, 1)), "brass", BD, 14)
    for z in (.090, .215):
        strap(M, [j + vec(-.150, .020, z), j + vec(-.112, -.030, z), j + vec(-.100, -.060, z), j + vec(.100, -.060, z), j + vec(.112, -.030, z), j + vec(.150, .020, z)], [(-.5, -1, 0), (-1, -.6, 0), (-.5, -1, 0), (.5, -1, 0), (1, -.6, 0), (.5, -1, 0)], .024, .0030, "leather", BD, n=20)


# ----------------------------------------------------------------- colours ---
def relay_mast_materials():
    return soldier_materials(paint=((.155, .165, .168), (.100, .108, .112)), second=((.235, .088, .042), (.160, .056, .028)), third=((.480, .250, .022), (.330, .165, .015)), shine=((.38, .375, .37), (.24, .24, .245)), mark=(.62, .60, .53), mark2=(.60, .57, .48),
                             accent=((.500, .300, .040), (.350, .200, .026)), steel=((.105, .108, .112), (.190, .190, .194)), dark=((.026, .027, .030), (.056, .057, .062)), primer=(.180, .058, .026), chip=((.080, .076, .074), (.31, .30, .29)), wear=.050, burnt=True,
                             streak=(.75, (.105, .048, .020)), grime=1.15, dust=.45, aged=(.200, .205, .205), glow=ORANGE)


def build_relay_mast():
    new_scene("Relay Mast")
    CANVASES.reset()
    mats = relay_mast_materials()
    M = Mesh()
    for part in (base, tower, aerials, generator, extras):
        part(M)
    mast = M.build("Mast", mats)
    log("bolted together")
    every = list(mast.values())
    sets = {"relay_mast": [(o, None) for o in every]}
    CANVASES.finish(every, mats.values())
    for o in every:
        even_normals(o)
    n1 = unit(F1 * vec(1, 1, 0))
    c1, c2, f0 = P1 - n1 * .030, P2 + Z * .090, vec(-.167, -.399, .276)
    rig = machine_rig("RelayMast", [("root", None, (0, 0, 0), (0, .20, 0)), (BD, "root", (0, 0, .10), (0, 0, 1.2)), (D1, BD, c1, c1 + Z * .15), (D2, BD, c2, c2 + Z * .12), (FN, BD, f0, f0 - Y * .08)])
    POSES[:] = [{}, {D1: [((0, 0, 1), 32)], D2: [((0, 0, 1), -38)], FN: [((0, 1, 0), 30)]}]
    return dict(rig=rig, sets=sets, mats=mats, cull=("none",), parts=every, detail=[])


if __name__ == "__main__":
    finish(build_relay_mast(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
