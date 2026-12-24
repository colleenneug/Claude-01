# ============================================================================
#  LONG REACH  (id: long_reach)   explorer, 36 m long, made to be away for years
#  Armoured command deck in front, living drums, a truss with tanks along both
#  sides, folded solar sails, and an engine block with four violet engines.
#  Bones: hull, dish, ring (turns), sail_1.L/.R, sail_2.L/.R, engine_top.L/.R, engine_low.L/.R, tank_1-3.L/.R
# ============================================================================
ID = "long_reach"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
HL, RG, DS, S1, S2, ET, EL_ = "hull", "ring", "dish", "sail_1.L", "sail_2.L", "engine_top.L", "engine_low.L"

HEAD = Hull([(.560, 0, .000, .120, .092, .084, 4.6), (.640, 0, .002, .136, .108, .092, 5.0), (.820, 0, .000, .134, .102, .092, 5.0), (.980, 0, -.012, .108, .070, .076, 4.6), (1.120, 0, -.030, .066, .036, .046, 4.0), (1.180, 0, -.036, .036, .018, .026, 3.6)])
DRUM = Hull([(.170, 0, 0, .112, .112, .112, 2.0), (.200, 0, 0, .124, .124, .124, 2.0), (.500, 0, 0, .124, .124, .124, 2.0), (.535, 0, 0, .112, .112, .112, 2.0)])
BLOCK = Hull([(-1.020, 0, 0, .196, .176, .176, 5.5), (-.960, 0, 0, .214, .194, .194, 5.5), (-.640, 0, 0, .214, .194, .194, 5.5), (-.520, 0, 0, .176, .156, .156, 5.0), (-.455, 0, 0, .110, .100, .100, 4.0)])
EX, EZ = .104, .092
TANKS = ((.060, 14), (-.130, 0), (-.320, -14))


def heavy(**k):
    return plating(**{**dict(size=.090, wear=.7, tone=.65, hatch=.20, vent=.10, rivets=.7), **k})


def skin(M, S, H, spans, sectors, mat, art, off=-.001, th=.0055, step=.034, bone=HL, mirror=True, bev=.0014, lip=.005):
    for i, (a, b) in enumerate(spans):
        for j, (u0, u1) in enumerate(sectors):
            m, k = mat(i, j)
            plate(M, H, (a, b), (u0, u1), off, th, m, bone, bev=bev, step=step, lip=lip, mirror=mirror, sided=bool(mirror), art=art(i, j, k))


def head(M, S):
    """Command deck: armour all round, one band of thick windows, a docking collar below."""
    en, bl, g, dk, li = "enamel", "blue", S.mat("gun"), S.mat("dark"), S.mat("light")
    solid(M, HEAD, .566, 1.176, 24, dk, HL, 44, off=-.006)
    P = lambda t, u, m, art, off=-.001, th=.0065, **k: plate(M, HEAD, t, u, off, th, m, HL, mirror=True, sided=True, art=art, **{**dict(bev=.0016, step=.034, lip=.006), **k})
    P((.562, .760), (.6, 56), en, heavy(hatch=.3))
    P((.562, .760), (57, 122), en, heavy(words=[("LONG REACH", .30, .0, .0190, -90, "decal", .20), ("LR-01", -.10, .0, .0120, -90)], stripe=[("accent", "x", -.52, .16)]))
    P((.562, .760), (123, 179.4), en, heavy(hatch=.3))
    P((.7635, .900), (.6, 48), bl, heavy(vent=0))
    P((.7635, .900), (49, 122), en, heavy(stripe=[("accent", "x", -.52, .16)]))
    P((.7635, .900), (123, 179.4), en, heavy())
    P((1.0835, 1.178), (.6, 90), g, plating(.07, hatch=0, vent=0, notes=0, wear=.8))
    P((1.0835, 1.178), (91, 179.4), g, plating(.07, hatch=0, vent=0, notes=0, wear=.8))
    P((.9035, 1.080), (92, 179.4), en, heavy(vent=.2))
    P((.9035, 1.080), (.6, 90), en, lambda d: (heavy(size=0)(d)), th=.0040, off=-.004)
    # windows: five panes a side set deep under brow plates
    pane = Hull([(f, x, z, a + .0015, b + .0015, c, n) for f, x, z, a, b, c, n in ((.880, 0, -.004, .127, .092, .086, 4.8), (.980, 0, -.012, .108, .070, .076, 4.6), (1.090, 0, -.026, .076, .044, .053, 4.1))])
    for i, (u0, u1) in enumerate(((2, 26), (29, 48), (51, 66))):
        plate(M, pane, (.935 - .004 * i, 1.030 - .010 * i), (u0, u1), .001, .0030, dk, HL, mirror=True, sided=True, bev=.0010, step=.030, lip=.002,
              art=lambda d: (d.paint("cut", -np.ones_like(d.x), .8), d.paint("glow", .0040 - d.rim, .0), d.paint("glow", np.maximum(.0030 - d.rim, np.abs((d.x / .016) % 1 - .5) * .016 - .0062), .50)))
    for u in (0.8, 27.5, 49.5, 67.5):                                       # mullions
        tube(M, [pane.P(f, u) + pane.N(f, u) * .005 for f in np.linspace(.915, 1.045, 8)], .0052, g, HL, 8, 12, mirror=True)
    brow = lambda f, o: [pane.P(f, u) + pane.N(f, u) * o for u in np.linspace(.2, 70, 18)]
    tube(M, brow(.918, .008), .0085, "enamel", HL, 8, 26, mirror=True)
    tube(M, brow(1.042, .003), .0065, g, HL, 8, 26, mirror=True)
    # roof: sensor blister, aerials, hatch
    lathe(M, [(.034, -.006), (.034, .006), (.030, .010), (.026, .020), (.014, .027), (.0004, .029)], HEAD.P(.700, 0), Z_, en, HL, 28, caps=(False, True))
    for f, l in ((.620, .110), (.600, .070), (.600, .085)):
        aerial(M, S, HEAD.P(f, 12 if l != .070 else -14), at(0, -.2, 1), l, HL)
    for f, u in ((.860, 40), (.860, 140), (.600, 40), (.600, 140)):
        thruster(M, S, HEAD.P(f, u) + HEAD.N(f, u) * .006, HEAD.N(f, u), MUZZLE, .024, HL)
    c = HEAD.P(.690, 180)
    lathe(M, [(.050, -.010), (.054, .006), (.054, .014), (.046, .020), (.044, .034), (.050, .038), (.050, .046), (.042, .048), (.038, .040), (.036, .020), (.0004, .020)], c, -Z_, g, HL, 36, caps=(False, True))
    lathe(M, [(.0395, .041), (.0375, .043), (.0395, .045)], c, -Z_, li, HL, 30, wear=False, caps=(False, False))
    for i in range(6):
        a = math.pi * i / 3
        box(M, (c - Z_ * .044 + (X_ * math.cos(a) + Y_ * math.sin(a)) * .047, unit(X_ * -math.sin(a) + Y_ * math.cos(a)), X_ * math.cos(a) + Y_ * math.sin(a), -Z_), (.012, .008, .012), S.mat("steel"), HL, .0016, 1)
    lamp(M, S, at(0, 1.178, -.036), MUZZLE, .0085, HL, "white")
    lamp(M, S, HEAD.P(.780, 92) + X_ * .006, X_, .0060, HL, "red", True)


def living(M, S):
    """Drums the crew lives in: windows lit from inside, a turning ring round the middle."""
    en, bl, g, dk, li = "enamel", "blue", S.mat("gun"), S.mat("dark"), S.mat("light")
    solid(M, DRUM, .172, .533, 14, dk, HL, 40, off=-.006)

    def windows(d):
        heavy(size=.10, hatch=0, vent=0, notes=0)(d)
        for i in range(5):
            q = d.box(-.02 * d.side, (i - 2) * .021, .016, .0115, 0, .003)
            d.raise_(np.abs(q - .0016) - .0014, .0012, .0010)
            d.paint("trim", np.abs(q - .0016) - .0014)
            d.paint("cut", q, 1.0)
            d.paint("glow", q + .0008, (.9, .15, .7, .9, .4)[i])
    for a, b in ((.198, .300), (.400, .502)):
        for j, (u0, u1) in enumerate(((.6, 42), (43, 89), (90, 134), (135, 179.4))):
            plate(M, DRUM, (a, b), (u0, u1), -.001, .0060, en, HL, mirror=True, sided=True, bev=.0014, step=.032, lip=.005, art=windows if j in (1,) else heavy())
    for a, b in ((.171, .195), (.505, .534)):
        plate(M, DRUM, (a, b), (0, 359.9), -.001, .0060, g, HL, bev=.0014, step=.034, lip=.004, art=plating(.05, hatch=0, vent=0, notes=0, wear=.6))
    H_ = Hoop(at(0, .350, 0), MUZZLE, .150, .024, .040, 4.0)                   # the ring that turns, for weight underfoot
    solid(M, H_, 0, 360, 48, dk, RG, 20, off=-.004, ends=(False, False))
    for i in range(12):
        plate(M, H_, (i * 30 + .8, i * 30 + 29.2), (-88, 88), -.001, .0055, bl if i % 3 == 0 else en, RG, bev=.0014, step=.030, lip=.004, art=heavy(size=.07, hatch=.2, vent=0))
        plate(M, H_, (i * 30 + .8, i * 30 + 29.2), (92, 268), -.001, .0040, g, RG, bev=.0014, step=.034, lip=.004, art=plating(.06, hatch=0, vent=.2, notes=0, wear=.5))
        p = H_.P(i * 30 + 15, 0)
        e = H_.dir(i * 30 + 15)
        if i % 3:
            box(M, (p + e * .004, H_.along(i * 30 + 15), MUZZLE, e), (.034, .012, .006), dk, RG, .0016, 1)
            box(M, (p + e * .0068, H_.along(i * 30 + 15), MUZZLE, e), (.028, .0060, .0016), li, RG, .0005, 1)
    for i in range(4):
        e = H_.dir(45 + 90 * i)
        tube(M, [at(0, .350, 0) + e * .110, at(0, .350, 0) + e * .132], .016, g, RG, 14, 3)
    neck = [(.535, .100), (.545, .088), (.556, .088), (.566, .100)]
    lathe(M, [(r, f) for f, r in neck], at(0, 0, 0), MUZZLE, S.mat("rubber"), HL, 36, caps=(False, False))


def truss(M, S):
    """The spine: four rails with cross-bracing, pipes through the middle, frames that carry the tanks."""
    g, dk, br, bl = S.mat("gun"), S.mat("dark"), S.mat("steel"), "blue"
    f0, f1, w = -.470, .180, .050
    for sz in (1, -1):
        tube(M, [at(w, f0, sz * w), at(w, f1, sz * w)], .0085, g, HL, 10, 14, mirror=True)
    n = 7
    for i in range(n + 1):
        f = f0 + (f1 - f0) * i / n
        for a, b in (((w, w), (w, -w)),):
            tube(M, [at(a[0], f, a[1]), at(b[0], f, b[1])], .0058, g, HL, 8, 3, mirror=True)
        for sz in (1, -1):
            tube(M, [at(w, f, sz * w), at(-w, f, sz * w)], .0058, g, HL, 8, 3)
            lathe(M, [(.0125, -.012), (.0140, -.010), (.0140, .010), (.0125, .012)], at(w, f, sz * w), MUZZLE, br, HL, 12, True)
        if i < n:
            f2 = f + (f1 - f0) / n
            s = 1 if i % 2 else -1
            tube(M, [at(w, f, s * w), at(w, f2, -s * w)], .0042, br, HL, 7, 3, mirror=True)
            for sz in (1, -1):
                tube(M, [at(s * w, f, sz * w), at(-s * w, f2, sz * w)], .0042, br, HL, 7, 3)
    for y, z, r, m in ((0, 0, .024, dk), (.026, .020, .0085, bl), (-.024, .024, .0070, br), (.022, -.024, .0070, br), (-.026, -.018, .0095, "enamel")):
        tube(M, [at(y, f0 - .02, z), at(y, f1 + .02, z)], r, m, HL, 14 if r > .02 else 9, 10)
    for i in range(5):
        lathe(M, [(.025, -.010), (.031, -.008), (.031, .008), (.025, .010)], at(0, f0 + .08 + i * .125, 0), MUZZLE, g, HL, 20, caps=(False, False))


def tanks(M, S):
    """Three long tanks a side, strapped into cradles."""
    en, bl, g, dk, br = "enamel", "blue", S.mat("gun"), S.mat("dark"), S.mat("steel")
    for k, ang in enumerate((40, 90, 140)):
        b = "tank_%d.L" % (k + 1)
        x, z, r = math.sin(rad(ang)) * .148, math.cos(rad(ang)) * .148, .054
        T = Hull([(-.440, x, z, .012, .012, .012, 2.0), (-.425, x, z, .034, .034, .034, 2.0), (-.390, x, z, r, r, r, 2.0), (.090, x, z, r, r, r, 2.0), (.125, x, z, .034, .034, .034, 2.0), (.140, x, z, .012, .012, .012, 2.0)])
        solid(M, T, -.436, .136, 10, dk, b, 18, off=-.004, mirror=True)
        for i, (a, c) in enumerate(((-.392, -.268), (-.2645, -.090), (-.0865, .092))):
            for u0, u1 in ((-89, 89), (91, 269)):
                m = bl if (i + k) % 3 == 0 else en
                plate(M, T, (a, c), (u0, u1), -.001, .0045, m, b, mirror=True, sided=True, bev=.0012, step=.040, lip=.004,
                      art=heavy(size=.10, vent=0, hatch=.12, words=[("%s-%d" % ("FUEL" if k != 1 else "O2", k + 1), .28, 0, .0150, -90)] if i == 1 and u0 < 0 else (), stripe=[("accent", "y", .80, .10)] if m == en else ()))
        for a, c in ((-.434, -.3955), (.0955, .134)):
            plate(M, T, (a, c), (0, 359.9), -.001, .0045, g, b, mirror=True, bev=.0010, step=.030, lip=.003, art=plating(0, wear=.8))
        for f in (-.330, -.170, .010):                                        # straps and saddles
            ring = lambda o, q: [T.P(f + q, 360 * j / 22) + T.N(f + q, 360 * j / 22) * o for j in range(22)]
            grid_tube(M, [ring(.002, -.010), ring(.0075, -.008), ring(.0075, .008), ring(.002, .010)], br, HL, (False, False), mirror=True)
            c_ = at(x, f, z)
            q = unit(-c_ * vec(1, 0, 1))
            box(M, (c_ + q * (r + .016), np.cross(MUZZLE, q), MUZZLE, q), (.044, .026, .038), g, HL, .003, 2, mirror=True)
        P_ = [at(x, .138, z), at(x * .96, .160, z * .96), at(x * .70, .170, z * .70), at(x * .40, .168, z * .40)]
        tube(M, P_, .0062, S.mat("hose"), HL, 7, 18, mirror=True, ribs=9)


def sails(M, S):
    """Solar sails, furled: a mast and a fan of thin gold-and-violet leaves pressed together, tied with three clamps."""
    g, dk, br, li = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light")
    for b, ang in ((S1, 38), (S2, 142)):
        d = X_ * math.sin(rad(ang)) + Z_ * math.cos(rad(ang))
        t = np.cross(MUZZLE, d)
        root, r0, r1 = -.470, .232, .262
        base = lambda f, o, s=0.0: MUZZLE * f + d * o + t * s
        tube(M, [base(root, .170), base(root, .210), base(root + .020, .232)], .0120, g, HL, 12, 10, mirror=True)
        lathe(M, [(.012, -.030), (.022, -.028), (.024, -.022), (.024, .022), (.022, .028), (.012, .030)], base(root + .010, .236), t, br, HL, 20, True)
        tube(M, [base(root + .010, .236), base(.330, .254), base(.560, .262)], lambda k: .0100 * (1 - .55 * k), g, b, 10, 24, mirror=True)
        for i in range(9):                                                    # leaves
            s = (i - 4) * .0072
            L1, h = .500 - .028 * abs(i - 4) + .010 * (i % 2), .050 - .0045 * abs(i - 4)
            fr = (base(0, .262 + h * .5, s), MUZZLE, d, t)
            pl = Flat((base(-.430, .262, s), d, MUZZLE, t))
            plate(M, pl, (0, .430 + L1), (0, h), -.0011, .0022, "enamel" if i in (0, 8) else "blue" if i % 2 else S.mat("foil"), b, mirror=True, sided=True, bev=.0006, step=.060, lip=.0012,
                  U1=[(0, h * .55), (.06, h), (.70, h * .92), (.94, h * .55), (1, h * .20)], art=leaf)
        for f in (-.330, -.020, .270):
            box(M, (base(f, .282), t, MUZZLE, d), (.078, .022, .072), dk, b, .004, 2, mirror=True)
            box(M, (base(f, .312), t, MUZZLE, d), (.086, .014, .016), br, b, .003, 2, mirror=True)
            lamp(M, S, base(f, .321), d, .0045, b, "light", True)


def leaf(d):
    """Solar cells on a thin sheet."""
    d.groove(np.minimum(np.abs((d.y / .022) % 1 - .5) * .022, np.abs((d.x / .013) % 1 - .5) * .013), .0006, .0003, .8)
    d.paint("trim", np.abs(d.rim - .0012) - .0010)


def engines(M, S):
    en, bl, g, dk, br, li = "enamel", "blue", S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light")
    solid(M, BLOCK, -1.015, -.460, 22, dk, HL, 48, off=-.007)
    kw = dict(bev=.0018, step=.040, lip=.006, mirror=True, sided=True)
    P = lambda t, u, m, art, **k: plate(M, BLOCK, t, u, -.001, .0080, m, HL, art=art, **{**kw, **k})
    for a, b, m in ((-.700, -.5225, en), (-.9585, -.7035, en)):
        P((a, b), (.6, 40), m if a > -.8 else bl, heavy(size=.11, vent=.2))
        P((a, b), (41, 67), g, heavy(size=.09, hatch=0, vent=.4, notes=0))
        P((a, b), (68, 112), en, heavy(size=.11, words=[("LR-01", 0, .2, .0500, -90, "decal", .20)] if a < -.8 else (), stripe=[("accent", "x", -.80, .16), ("accent", "x", .80, .16)]))
        P((a, b), (113, 139), g, heavy(size=.09, hatch=0, vent=.4, notes=0))
        P((a, b), (140, 179.4), en, heavy(size=.11, vent=.2))
    P((-.519, -.458), (.6, 89), g, plating(.07, wear=.8, vent=.3, hatch=0, notes=0))
    P((-.519, -.458), (90, 179.4), g, plating(.07, wear=.8, vent=.3, hatch=0, notes=0))
    P((-1.018, -.962), (.6, 89), bl, plating(.08, wear=1, hatch=0, vent=0, notes=0, soot=((0, -.6, .05),)))
    P((-1.018, -.962), (90, 179.4), bl, plating(.08, wear=1, hatch=0, vent=0, notes=0, soot=((0, -.6, .05),)))
    # back wall, with machinery between the four engines
    wall = at(0, -1.018, 0)
    greebles(M, S, wall, X_, Z_, BACK, .070, .300, HL, 11, 16, .022, mirror=True)
    greebles(M, S, wall, X_, Z_, BACK, .340, .050, HL, 12, 14, .020, mirror=True)
    for s in (1, -1):
        engine(M, S, at(EX, -1.036, s * EZ), .084, .120, ET if s > 0 else EL_, petals=14, plain=True)
        lathe(M, [(.0900, -.020), (.0990, -.016), (.0990, .004), (.0900, .010)], at(EX, -1.018, s * EZ), BACK, dk, HL, 30, True, caps=(False, False))
    lamp(M, S, at(0, -1.030, .150), BACK, .0085, HL, "red")
    # radiator fins standing off the block
    for ang in (90,):
        for i in range(6):
            f = -.920 + i * .044
            W = Wing([(0.0, (.216, f + .030, 0), .060, .0060), (1.0, (.300, f + .012, 0), .046, .0040)])
            for dz in (-.075, 0, .075):
                w_ = Wing([(0.0, (.216, f + .018, dz), .034, .0060), (1.0, (.288 - abs(dz) * .3, f + .006, dz * 1.15), .028, .0040)])
                solid(M, w_, 0, 1, 2, br if i % 2 else g, HL, 10, (-1, 1), mirror=True)
    for s in (1, -1):
        for i in range(2):
            thruster(M, S, BLOCK.P(-.610 - i * .28, 34 if s > 0 else 146) + BLOCK.N(-.610 - i * .28, 34 if s > 0 else 146) * .008, BLOCK.N(-.610, 34 if s > 0 else 146), MUZZLE, .030, HL)
    # high-gain dish on a short mast behind the ring
    c, aim = at(0, .060, .205), unit(at(.0, .45, 1))
    tube(M, [at(0, .060, .050), at(0, .060, .140), c - aim * .020], .0095, g, DS, 10, 10)
    R = .078
    bowl = [(.005 + (R - .005) * k, .026 * k * k) for k in np.linspace(0, 1, 8)]
    lathe(M, [(r, h - .0035) for r, h in bowl] + [(R + .002, .026), (R + .002, .0295), (R - .001, .030)], c, aim, "enamel", DS, 36, caps=(True, False))
    lathe(M, [(R - .001, .0298)] + bowl[::-1], c, aim, "enamel", DS, 36, caps=(False, True))
    up = unit(np.cross(aim, X_))
    for i in range(3):
        a = 2 * math.pi * i / 3
        e = X_ * math.cos(a) + up * math.sin(a)
        tube(M, [c + e * .056 + aim * .015, c + e * .005 + aim * .062], .0014, br, DS, 6, 4)
    lathe(M, [(.004, 0), (.008, .004), (.008, .012), (.0004, .014)], c + aim * .058, aim, li, DS, 14, wear=False)


def front_half(M, S):
    head(M, S)
    living(M, S)
    truss(M, S)
    engines(M, S)


def back_half(M, S):
    tanks(M, S)
    sails(M, S)


REACH_BONES = [(HL, None, (0, -1.0, 0), (0, 1.1, 0)), (RG, HL, (0, .350, 0), (0, .420, 0)), (DS, HL, (0, .060, .140), (0, .060, .220)), (S1, HL, (.145, -.460, .186), (.160, .450, .205)), (S2, HL, (.145, -.460, -.186), (.160, .450, -.205)),
               (ET, HL, (EX, -1.036, EZ), (EX, -1.150, EZ)), (EL_, HL, (EX, -1.036, -EZ), (EX, -1.150, -EZ))] + [("tank_%d.L" % (k + 1), HL, (math.sin(rad(a)) * .148, -.40, math.cos(rad(a)) * .148), (math.sin(rad(a)) * .148, .10, math.cos(rad(a)) * .148)) for k, a in enumerate((40, 90, 140))]


def build_long_reach():
    return build_ship("Long Reach", 36.0 / 2.36, {"reach_hull": front_half, "reach_side": back_half}, REACH_BONES, res=1400,
                      paint=((.680, .680, .675), (.570, .570, .570)), aged=(.740, .735, .715), second=((.200, .085, .420), (.140, .060, .320)), accent=((.240, .095, .500), (.180, .070, .400)), mark=(.055, .050, .080), mark2=(.76, .74, .80), glow=(.42, .16, 1.0),
                      steel=((.052, .055, .064), (.105, .110, .122)), brass=((.30, .27, .20), (.48, .43, .32), (.74, .68, .54)), grime=.80, wear=-.040, streak=(.22, (.13, .12, .11)))


if __name__ == "__main__":
    finish(build_long_reach(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
