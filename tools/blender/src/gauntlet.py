# ============================================================================
#  BULWARK GAUNTLET  (id: gauntlet)   0.50 m, the shield projector on the left arm
#  Fingers point forward, back of the hand up. Bones: gauntlet, hand, lens,
#  index_1-3, middle_1-3, ring_1-3, little_1-3, thumb_1-3.
# ============================================================================
ID = "gauntlet"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
ZOOM, RES = 1.6, 2100
FA, HN, LN = "gauntlet", "hand", "lens"
LENS_F, LENS_Z = .058, .0385
FINGERS = (                                                               # name, where the knuckle sits, segment lengths, width, how far each joint is bent
    ("index", (-.0465, .1120, .0020), (.0520, .0350, .0300), .0300, (8, 30, 52)),
    ("middle", (-.0155, .1180, .0045), (.0560, .0380, .0310), .0305, (10, 34, 58)),
    ("ring", (.0155, .1150, .0035), (.0530, .0360, .0300), .0300, (13, 40, 66)),
    ("little", (.0455, .1060, -.0010), (.0450, .0310, .0270), .0280, (17, 47, 74)))
THUMB = ((-.0570, .0280, -.0100), (.0460, .0420, .0330), .0330)


def finger_line(p, lens, bends):
    """Joints of a finger, bent downwards."""
    P, D = [at(*p)], []
    for L, a in zip(lens, bends):
        D.append(at(0, math.cos(rad(a)), -math.sin(rad(a))))
        P.append(P[-1] + D[-1] * L)
    return P, D


def thumb_line():
    p, lens, _ = THUMB
    D = [unit(at(*q)) for q in ((-.62, .72, -.32), (-.30, .88, -.40), (.02, .88, -.50))]
    P = [at(*p)]
    for L, d in zip(lens, D):
        P.append(P[-1] + d * L)
    return P, D


def ship(line=.0060, trim=.0026, rivet=.0125, **k):
    """Hull plate: rivets all round, welds, blast marks."""
    soot, welds, extra, small = k.pop("soot", ()), k.pop("welds", ()), k.pop("extra", None), k.pop("small", False)
    base = art_jog(line=line, trim=trim, bolts=0, rivet=0, **k)

    def art(d):
        W, H = d.w / 2, d.t / 2
        base(d)
        if rivet:
            i = (line or trim) + .0036
            ph = (d.arc / rivet) % 1.0 - .5
            q = np.hypot(ph * rivet, d.rim - i)
            d.sink(q - .0023, .0003, .0006)
            d.h += (.0011 * np.sqrt(np.clip(1 - (q / .0018) ** 2, 0, 1))).astype(np.float32)
            d.paint("trim", q - .0014, .55, .0006)
        for w in welds:
            d.weld([(x * W, y * H) for x, y in w], .0019, .0075)
        for x, y, r in soot:
            d.scorch(x * W, y * H, r)
        d.scrapes(1 if small else min(5, 2 + int(d.w * d.t * 300)), (.004, .012) if small else (.012, .050))
        d.scuffs(2 if small else 4, (.004, .012) if small else (.010, .045))
        d.aged(1.0)
        if extra:
            extra(d)
    return art


def sleeve(M, S):
    """Forearm: an open steel barrel, padded inside, with three lapped hull plates over it."""
    g, dk, br, li, ru = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light"), S.mat("rubber")
    sc = (.92, 1.0)                                                         # up, sideways
    L = Limb([(f, at(0, f, z), a, b, c, n) for f, z, a, b, c, n in (
        (-.300, .004, .0730, .0680, .0700, 2.5), (-.250, .004, .0735, .0690, .0700, 2.6), (-.180, .003, .0690, .0650, .0650, 2.7), (-.100, .002, .0610, .0580, .0560, 2.7), (-.040, .001, .0555, .0500, .0480, 2.7), (.010, .000, .0560, .0460, .0440, 2.7))], front=tuple(Z_))
    c = at(0, 0, .003)
    lathe(M, [(.0560, -.110), (.0600, -.200), (.0620, -.270), (.0610, -.2920), (.0650, -.3005), (.0730, -.3030), (.0790, -.2990), (.0800, -.2900), (.0790, -.2800), (.0700, -.2760)], c, MUZZLE, ru, FA, 44, scale=sc, caps=(False, False))
    lathe(M, [(.0004, -.150), (.0555, -.150)], c, MUZZLE, dk, FA, 44, scale=sc, caps=(False, False))
    for k in range(9):                                                        # quilted lining
        a = 2 * math.pi * k / 9
        tube(M, [c + X_ * math.cos(a) * r * sc[1] + Z_ * math.sin(a) * r * sc[0] + MUZZLE * f for r, f in ((.0590, -.293), (.0580, -.260), (.0565, -.200), (.0545, -.152))], .0075, S.mat("leather"), FA, 7, 5)
    lathe(M, [(.0792, -.2955), (.0826, -.2935), (.0826, -.2835), (.0792, -.2815)], c, MUZZLE, g, FA, 44, scale=sc, caps=(False, False))
    kw = dict(bev=.0026, step=.020, lip=.006)
    # inner barrel, seen between the plates
    plate(M, L, (-.282, .002), (0, 359.9), -.0060, .0070, dk, FA, bev=.0014, step=.026, lip=.004, art=lambda d: [d.groove(np.abs(d.y - k * .018), .0014, .0014) for k in range(-7, 8)])
    # belly plate with vents
    plate(M, L, (-.272, -.018), (112, 248), .0010, .0085, "gun", FA, **kw, art=ship(soot=((.2, -.5, .040),), slots=[(0, .55, .050, .034, 5, 0), (0, -.35, .050, .034, 5, 0)], welds=([(-1, .12), (1, .12)],)))
    # three hull plates, each tucked under the one behind it
    plate(M, L, (-.112, -.004), (-104, 104), .0030, .0100, "enamel", FA, **kw, T1=[(0, -.022), (.28, -.004), (.72, -.004), (1, -.022)], T0=[(0, -.100), (1, -.100)],
          art=ship(cuts=[[(-1, .10), (-.62, .10), (-.50, .42), (-.50, 1)], [(1, .10), (.62, .10), (.50, .42), (.50, 1)]], soot=((.10, .55, .050),)))
    plate(M, L, (-.192, -.088), (-108, 108), .0070, .0110, "enamel", FA, **kw, T1=[(0, -.108), (.25, -.088), (.75, -.088), (1, -.108)],
          art=ship(cuts=[[(-.66, -1), (-.66, 1)], [(.66, -1), (.66, 1)]], slots=[(-.83, .0, .024, .036, 4, 0), (.83, .0, .024, .036, 4, 0)], welds=([(-.60, -.70), (-.30, -.70)],), soot=((-.35, .20, .034),)))
    plate(M, L, (-.284, -.172), (-112, 112), .0110, .0120, "enamel", FA, **kw, T1=[(0, -.192), (.24, -.172), (.76, -.172), (1, -.192)], T0=[(0, -.268), (.20, -.284), (.80, -.284), (1, -.268)],
          art=ship(cuts=[[(-.64, -1), (-.64, 1)], [(.64, -1), (.64, 1)]], soot=((.50, -.20, .055),), extra=lambda d: (d.text("HULL 07", -.80 * d.w / 2, 0, .0110, 0), d.text("B-01", .80 * d.w / 2, .15 * d.t / 2, .0170, 0))))
    # spine: a thick deck plate bolted on top, hazard band at the back
    fr = lambda f, z: at(0, f, z)
    extrude(M, S, [(-.292, .1040), (-.176, .1020), (-.126, .0890), (-.112, .0780), (-.112, .0660), (-.292, .0760)], at(.0270, 0, 0), MUZZLE, Z_, .0540, "gun", FA, .0040, 3)

    def deck(d):
        ship(line=.0050, rivet=.0110, sink=[(0, .06, .30, .62, 0, .0016)], soot=((-.3, .6, .030),))(d)
        d.stripes(np.maximum(d.box(0, -.80 * d.t / 2, .80 * d.w, .0130), .0050 - d.rim), .0090, "accent")
    up = unit(fr(-.176, .1020) - fr(-.292, .1040))
    face(M, S, (fr(-.176, .1020) + fr(-.292, .1040)) / 2, np.cross(up, unit(np.cross(X_, up)) * (1 if np.cross(X_, up)[2] > 0 else -1)), up, .0460, .108, "enamel", deck, .0060, cut=.0060, bone=FA, bev=.0020, step=.018, lip=.004)
    # row of charge lamps down the middle of the deck
    for i in range(4):
        p = fr(-.262 + i * .0200, .1094 - i * .00033)
        box(M, (p, X_, MUZZLE, Z_), (.0190, .0125, .0050), dk, FA, .0014, 2)
        box(M, (p + Z_ * .0026, X_, MUZZLE, Z_), (.0130, .0066, .0022), li, FA, .0008, 1)
    # shield cell: a lit canister in a cradle on the outer side
    for s in (1, -1):
        c0 = at(s * .0850, -.226, .0260)
        if s > 0:
            lathe(M, [(.0040, -.052), (.0145, -.051), (.0165, -.048), (.0165, -.036), (.0150, -.034)], c0, MUZZLE, g, FA, 24, caps=(True, False))
            lathe(M, [(.0138, -.035), (.0138, .035)], c0, MUZZLE, li, FA, 24, wear=False, caps=(False, False))
            lathe(M, [(.0150, .034), (.0165, .036), (.0165, .048), (.0145, .051), (.0070, .052), (.0065, .060), (.0004, .060)], c0, MUZZLE, g, FA, 24, caps=(False, True))
            for i in range(6):
                a = math.pi * i / 3
                e = X_ * math.cos(a) + Z_ * math.sin(a)
                box(M, (c0 + e * .0152, np.cross(MUZZLE, e), MUZZLE, e), (.0034, .0740, .0034), br, FA, .0009, 1)
            for f in (-.018, .000, .018):
                lathe(M, [(.0148, -.0016), (.0170, -.0012), (.0170, .0012), (.0148, .0016)], c0 + MUZZLE * f, MUZZLE, g, FA, 24, caps=(False, False))
            for f in (-.044, .044):
                box(M, (c0 + MUZZLE * f - X_ * .012, MUZZLE, Z_, X_), (.0110, .0400, .0240), g, FA, .0030, 2)
            tube(M, [c0 + MUZZLE * .058, c0 + MUZZLE * .085 - X_ * .003 + Z_ * .004, at(.0700, -.090, .0480), at(.0560, -.030, .0560), at(.0400, .014, .0480), at(.0310, .036, .0400)], .0050, S.mat("hose"), FA, 9, 60, ribs=30)
        else:
            face(M, S, c0 - X_ * s * .0045, -MUZZLE * s, Z_, .0860, .0400, "enamel", ship(rivet=0, slots=[(.52, 0, .020, .022, 4, 90)], extra=lambda d: (d.text("SHIELD", -.22 * d.w, .22 * d.t, .0074), d.text("PROJECTOR", -.17 * d.w, -.08 * d.t, .0052), d.bolts(.0050, .0022))), .0100, off=-.004, cut=.0080, bone=FA, bev=.0022, step=.018, lip=.004)
            tube(M, [at(-.0700, -.150, .0420), at(-.0690, -.100, .0480), at(-.0560, -.030, .0560), at(-.0400, .014, .0480), at(-.0310, .036, .0400)], .0042, S.mat("hose"), FA, 9, 60, ribs=30)
        # wrist rams: a thick barrel on the sleeve, a bright rod to the hand
        a, b = at(s * .0720, -.128, .0060), at(s * .0610, .024, .0040)
        d = unit(b - a)
        lathe(M, [(.0050, -.006), (.0100, -.005), (.0110, -.002), (.0110, .070), (.0124, .072), (.0124, .082), (.0090, .085), (.0062, .085)], a, d, g, FA, 22, caps=(True, False))
        for q in (.010, .058):
            lathe(M, [(.0110, 0), (.0119, .0008), (.0119, .0052), (.0110, .0060)], a + d * q, d, br, FA, 22, caps=(False, False))
        lathe(M, [(.0060, .080), (.0060, np.linalg.norm(b - a) - .006)], a, d, S.mat("steel"), HN, 18, caps=(False, False))
        for p, bo in ((a - d * .008, FA), (b, HN)):
            lathe(M, [(.0060, -.0085), (.0088, -.0078), (.0088, .0078), (.0060, .0085)], p, Z_, g, bo, 18)
            lathe(M, [(.0044, -.0105), (.0050, -.0100), (.0050, .0100), (.0044, .0105)], p, Z_, br, bo, 12)
    # wrist: ribbed gaiter
    P = []
    for i in range(6):
        P += [(.0440, -.012 + i * .0072), (.0478, -.0095 + i * .0072), (.0478, -.0075 + i * .0072)]
    lathe(M, P, at(0, 0, 0), MUZZLE, ru, HN, 36, scale=(.80, 1.05), caps=(False, False))


def hand(M, S, glasses):
    g, dk, br, li, ru = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light"), S.mat("rubber")
    H = Limb([(f, at(0, f, z), a, b, c, n) for f, z, a, b, c, n in (
        (.010, .000, .0470, .0320, .0300, 2.8), (.034, .000, .0560, .0340, .0320, 3.2), (.075, .001, .0600, .0330, .0300, 3.6), (.108, .000, .0600, .0270, .0250, 3.8), (.124, -.001, .0570, .0190, .0190, 3.4))], front=tuple(Z_))
    kw = dict(bev=.0022, step=.016, lip=.005)
    plate(M, H, (.012, .120), (0, 359.9), -.0050, .0060, dk, HN, bev=.0012, step=.018, lip=.004, back=True)
    lathe(M, [(.0004, .1160), (.0480, .1160), (.0500, .1120)], at(0, 0, 0), MUZZLE, dk, HN, 36, scale=(.42, 1.08), caps=(False, False))
    # palm: sewn leather with rubber grip blocks
    plate(M, H, (.018, .114), (104, 256), .0005, .0050, "leather", HN, **kw, art=lambda d: ([d.sew([(-.42 * d.w, y * d.t), (.42 * d.w, y * d.t)], .0012, .0060) for y in (-.40, .40)] if hasattr(d, "sew") else None, [d.raise_(d.box(x * d.w, y * d.t, .017, .013, 0, .004), .0022, .0022) for x in (-.26, 0, .26) for y in (-.18, .06, .27)], [d.paint("rubber", d.box(x * d.w, y * d.t, .017, .013, 0, .004)) for x in (-.26, 0, .26) for y in (-.18, .06, .27)]))
    # back of the hand: two side plates and a collar round the projector
    for s in (1, -1):
        plate(M, H, (.020, .112), (34 if s > 0 else -98, 98 if s > 0 else -34), .0010, .0100, "enamel", HN, **kw, U0=[(0, s * 66 - 32 + (22 if s > 0 else 0)), (.25, s * 66 - 32 + (6 if s > 0 else 0)), (.8, s * 66 - 32), (1, s * 66 - 32)], U1=[(0, s * 66 + 32 - (22 if s < 0 else 0)), (.25, s * 66 + 32 - (6 if s < 0 else 0)), (.8, s * 66 + 32), (1, s * 66 + 32)],
              art=ship(line=.0050, rivet=.0100, soot=((-.3 * s, .5, .030),)))
    plate(M, H, (.014, .118), (-40, 40), .0010, .0080, "gun", HN, **kw, art=ship(line=.0045, rivet=0, soot=((0, .85, .030), (.6, -.7, .022))))
    # projector: a deep stepped barrel with clamps, a lit iris and a glass eye
    c = at(0, LENS_F, LENS_Z)
    T = lambda prof, m, b=LN, seg=40, **k: lathe(M, prof, c, Z_, m, b, seg, **k)
    T([(.0370, -.004), (.0370, .0040), (.0352, .0062), (.0320, .0066)], g, HN, caps=(False, False))
    T([(.0322, .0010), (.0322, .0120), (.0306, .0142), (.0280, .0146), (.0272, .0160), (.0272, .0205), (.0258, .0222), (.0226, .0224), (.0216, .0212), (.0212, .0120)], S.mat("steel"), caps=(False, False))
    T([(.0323, .0078), (.0330, .0082), (.0330, .0094), (.0323, .0098)], li, wear=False, caps=(False, False))
    T([(.0273, .0176), (.0280, .0179), (.0280, .0188), (.0273, .0191)], li, wear=False, caps=(False, False))
    for i in range(6):                                                        # clamps
        a = math.pi * (i + .5) / 3
        e = X_ * math.cos(a) + Y_ * math.sin(a)
        box(M, (c + e * .0336 + Z_ * .0070, np.cross(Z_, e), e, Z_), (.0110, .0130, .0170), g, HN, .0024, 2)
        lathe(M, [(.0032, 0), (.0032, .0014), (.0024, .0022), (.0002, .0022)], c + e * .0350 + Z_ * .0152, Z_, br, HN, 6)
    for i in range(18):                                                       # focus grips
        a = 2 * math.pi * i / 18
        e = X_ * math.cos(a) + Y_ * math.sin(a)
        if i % 3:
            box(M, (c + e * .0296 + Z_ * .0148, np.cross(Z_, e), e, Z_), (.0036, .0040, .0030), dk, LN, .0008, 1)

    def iris(d):
        r, a = np.hypot(d.x, d.y) / .0214, np.arctan2(d.y, d.x)
        for k in range(9):
            t = 2 * math.pi * k / 9
            x, y = d.x * math.cos(t) + d.y * math.sin(t), -d.x * math.sin(t) + d.y * math.cos(t)
            d.groove(np.abs(x - .0078 - .10 * y) + np.where(y > -.002, 0, .01), .0005, .0006, .8)
        g_ = np.exp(-np.maximum(r - .34, 0) / .16) * .95 + np.exp(-((r - .90) / .05) ** 2) * .9 + .10
        g_ = g_ * (.80 + .20 * np.sin(a * 30 + r * 26))
        hexa = np.abs(((d.x / .0021) + .5 * (np.floor(d.y / .0018) % 2)) % 1 - .5)
        g_ = np.where(r < .36, .55 + .45 * (hexa < .36), g_)
        d.m["glow"] = np.clip(g_, 0, 1).astype(np.float32)
        d.m["cut"] = np.clip(1.2 - 2 * g_, 0, .9).astype(np.float32)
    disc(M, S, c + Z_ * .0110, Z_, .0214, "dark", iris, LN)
    n = 28
    dome = [(r, .0120 + .0085 * math.sqrt(max(0, 1 - (r / .0228) ** 2))) for r in (.0213, .0170, .0112, .0050)]
    for (r0, z0), (r1, z1) in zip(dome, dome[1:]):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            glasses.append(([c + vec(math.cos(a) * r0, math.sin(a) * r0, z0), c + vec(math.cos(b) * r0, math.sin(b) * r0, z0), c + vec(math.cos(b) * r1, math.sin(b) * r1, z1), c + vec(math.cos(a) * r1, math.sin(a) * r1, z1)], LN))
    # knuckle guards: one heavy block each
    for nm, p, lens, w, bends in FINGERS:
        x, f, z = p
        extrude(M, S, [(f - .0290, z + .0385), (f - .0080, z + .0420), (f + .0065, z + .0350), (f + .0125, z + .0200), (f + .0040, z + .0150), (f - .0290, z + .0200)], at(x + w * .47, 0, 0), MUZZLE, Z_, w * .94, "enamel", HN, .0034, 3)
        lathe(M, [(.0040, 0), (.0040, .0018), (.0030, .0028), (.0002, .0028)], at(x, f - .0180, z + .0402), unit(at(0, -.18, 1)), br, HN, 6)


def segment(M, S, p, d, L, w, n, bone, prev, last, k):
    """One finger bone in armour: padded core, top plate, side cheeks, hinge and hydraulic ram."""
    g, dk, br, ru = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("rubber")
    x = np.cross(d, n)
    h = w * (1.0 - .06 * k)
    box(M, (p + d * L * .52, x, d, n), (w * .72, L * .94, h * .66), dk, bone, .0036, 2)
    box(M, (p + d * L * .54 - n * h * .30, x, d, n), (w * .66, L * .74, h * .26), ru, bone, .0030, 2)                 # grip pad
    m = L * (.86 if last else .70)
    face(M, S, p + d * (L * .16 + m / 2) + n * h * .30, x, d, w * .94, m, "enamel", ship(small=True, line=0, trim=.0012, rivet=0, soot=((.2, .5, .012),) if k == 0 else (), extra=lambda q: q.bolts(.0042, .0017)), h * .20, off=-.0004, cut=(.002, .0055, .0055, .002) if last else .003, bone=bone, bev=.0022, step=.012, lip=.0034)
    for s in (1, -1):                                                         # cheeks
        box(M, (p + d * L * .52 + x * s * w * .40 + n * h * .06, d, n, x * s), (L * .66, h * .52, w * .14), g, bone, .0018, 2)
        lathe(M, [(h * .27, 0), (h * .30, .0010), (h * .30, .0030), (h * .20, .0044), (h * .17, .0036), (.0002, .0036)], p + x * s * w * .42, x * s, br, prev, 14)
    lathe(M, [(h * .30, -w * .43), (h * .30, w * .43)], p, x, g, prev, 14)
    if last:                                                                  # steel fingertip
        box(M, (p + d * (L * .98) + n * h * .04, x, d, n), (w * .78, L * .22, h * .62), g, bone, .0050, 2)


def digits(M, S):
    g, br = S.mat("gun"), S.mat("steel")
    for nm, p, lens, w, bends in FINGERS + (("thumb", THUMB[0], THUMB[1], THUMB[2], None),):
        P, D = thumb_line() if bends is None else finger_line(p, lens, bends)
        side = X_ if bends else unit(at(-.42, -.10, -.75))
        for k in range(3):
            n = np.cross(side, D[k])
            n = unit(n if (n[2] > 0 if bends else n @ at(-.6, 0, .5) > 0) else -n)
            b, prev = "%s_%d" % (nm, k + 1), HN if k == 0 else "%s_%d" % (nm, k)
            segment(M, S, P[k], D[k], lens[k], w * (1 - .07 * k), n, b, prev, k == 2, k)
            if k:                                                             # ram across the joint
                n0 = np.cross(side, D[k - 1])
                n0 = unit(n0 if n0 @ n > 0 else -n0)
                a, c = P[k] - D[k - 1] * lens[k - 1] * .52 + n0 * w * .60, P[k] + D[k] * lens[k] * .34 + n * w * .57
                e, m = unit(c - a), np.linalg.norm(c - a)
                lathe(M, [(.0020, -.002), (.0036, -.001), (.0036, m * .56), (.0042, m * .58), (.0042, m * .66), (.0022, m * .68)], a, e, g, prev, 14, caps=(True, False))
                lathe(M, [(.0019, m * .60), (.0019, m)], a, e, S.mat("steel"), b, 12, caps=(False, True))
                for q, bo in ((a, prev), (c, b)):
                    lathe(M, [(.0030, -.0042), (.0036, -.0038), (.0036, .0038), (.0030, .0042)], q, np.cross(e, n), br, bo, 12)
    # thumb root: a ball in a socket
    p = at(*THUMB[0])
    lathe(M, [(.0040, -.013), (.0120, -.010), (.0165, -.002), (.0165, .004), (.0130, .010), (.0040, .013)], p + at(.006, -.004, .001), unit(at(-.62, .72, -.32)), S.mat("rubber"), HN, 22)


def make_gauntlet(M, S, glasses):
    sleeve(M, S)
    hand(M, S, glasses)
    digits(M, S)


def gauntlet_bones():
    q = lambda v: (float(v[0]), float(-v[1]), float(v[2]))
    B = [(FA, None, (0, -.290, 0), (0, -.010, 0)), (HN, FA, (0, .010, 0), (0, .105, 0)), (LN, HN, (0, LENS_F, LENS_Z), (0, LENS_F, LENS_Z + .03))]
    for nm, p, lens, w, bends in FINGERS + (("thumb", THUMB[0], THUMB[1], THUMB[2], None),):
        P, D = thumb_line() if bends is None else finger_line(p, lens, bends)
        for k in range(3):
            B.append(("%s_%d" % (nm, k + 1), HN if k == 0 else "%s_%d" % (nm, k), q(P[k]), q(P[k + 1])))
    return B


def build_gauntlet():
    return build_gun("Bulwark Gauntlet", make_gauntlet, gauntlet_bones(), paint=((.560, .215, .018), (.360, .128, .014)), third=((.120, .034, .009), (.070, .020, .007)), second=((.050, .054, .060), (.030, .033, .038)), mark=(.026, .026, .028), accent=((.020, .020, .022), (.046, .044, .042)),
                     steel=((.074, .077, .084), (.134, .136, .144)), dark=((.022, .023, .027), (.046, .048, .055)), brass=((.27, .275, .285), (.46, .465, .475), (.80, .80, .81)), primer=(.150, .042, .022), chip=((.055, .056, .060), (.25, .25, .255)), wear=-.010, burnt=True, streak=(.62, (.075, .045, .026)),
                     grime=1.10, dust=.34, aged=(.640, .310, .055), glow=(.92, .25, .010), hide=((.032, .017, .010), (.075, .040, .022), (.17, .105, .060), (.24, .16, .09), (.014, .008, .005)))


if __name__ == "__main__":
    finish(build_gauntlet(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
