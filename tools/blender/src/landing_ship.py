# ============================================================================
#  CYBER LANDING SHIP  (id: landing_ship)   22 m, drops soldiers
#  A seed pod with a claw for a nose: overlapping ribbed shell, amber gills down
#  both sides, spines along the back, two gripping claws, a ramp like a tongue.
#  Bones: hull, ramp, claw.L/.R, hook.L/.R, foot.L/.R, jet_mid, jet.L/.R
# ============================================================================
ID = "landing_ship"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = 22.0 / 2.25
HL, RP, CL, HK, FT, JM, JT = "hull", "ramp", "claw.L", "hook.L", "foot.L", "jet_mid", "jet.L"

UP = (0, 0, 1)
POD = Limb([(0.00, at(0, -.960, .100), .150, .130, .115, 2.2), (.12, at(0, -.800, .130), .245, .195, .165, 2.3), (.32, at(0, -.450, .165), .345, .255, .195, 2.4), (.52, at(0, -.020, .155), .345, .245, .185, 2.4), (.70, at(0, .420, .080), .245, .190, .150, 2.3),
             (.85, at(0, .800, -.080), .135, .125, .090, 2.2), (.95, at(0, 1.020, -.270), .056, .062, .045, 2.1), (1.0, at(0, 1.100, -.400), .008, .010, .008, 2.0)], front=UP)
BAY = (-.300, .230, .165)                                                     # hold: back end, front end, half width
HINGE = at(0, -.300, -.030)
FALL = unit(at(0, -.80, -.62))                                                # which way the ramp hangs
RIBS = [0.000, .085, .165, .245, .325, .405, .485, .565, .645, .725, .805, .880]


def amber_materials():
    M = cyber_materials(shell=((.017, .025, .046), (.052, .072, .112)), deep=((.0085, .0100, .0150), (.026, .030, .042)), steel=((.080, .088, .104), (.180, .195, .225)), bronze=((.150, .078, .030), (.330, .185, .075)),
                        shine=(.36, .41, .50), oil=(.050, .026, .100), burnt=(.034, .015, .007), dust=(.074, .066, .060), dusty=.30, cable=((.0070, .0074, .0090), (.020, .021, .025), (.072, .074, .082)), glow=(1.0, .30, .025), core=(1.0, .56, .16))
    M["plasma"] = plasma_glow("AmberPlasma", (.060, .010, .001), (1.0, .27, .020), (1.0, .66, .26), 1.2, .40)
    return M


def swell(top, k=1.6, side=.0):
    """A plate that lifts toward its back edge, like the scales of an armadillo."""
    return lambda a, b: top * (1 - a) ** k * (1 - side * abs(2 * b - 1) ** 2)


def hollow(p, t):
    """Open the belly for the hold."""
    f = -p[1]
    k = smooth(BAY[0] - .030, BAY[0] + .004, f) * (1 - smooth(BAY[1] - .004, BAY[1] + .030, f)) * (1 - smooth(BAY[2] - .004, BAY[2] + .034, abs(p[0])))
    if k > 0 and p[2] < .08:
        p = p.copy()
        p[2] += (.225 - p[2]) * k
    return p


def hull(M):
    solid(M, POD, .004, .992, 52, "deep", HL, 48, off=-.016, shape=hollow)
    art_top = lambda i: lambda d: art_shell(.0080, .0032, .0200, inlay=[[(-.80, -.35), (-.20, -.62), (.55, -.30)]] if i % 2 else (), songs=[dict(pts=[(-.70, .20), (-.05, -.05), (.72, .30)], lines=5, gap=.0070, notes=7, lit=1 if i % 3 else 2)],
                                            grooves=[[(-.92, .62), (0, .50), (.92, .62)], [(-.92, .78), (0, .68), (.92, .78)]], cracks=[((g_[0], g_[1]), g_[2], .110, .0022, 6)] if (g_ := {2: (.2, .1, 60), 5: (-.4, 0, 200), 8: (.1, .3, -80)}.get(i)) and d.side > 0 else ())(d)
    for i in range(len(RIBS) - 1):
        a, b = RIBS[i], RIBS[i + 1] + .020
        big = 1.0 if i < 8 else .55
        lift = .030 * big
        kw = dict(bev=.0042, step=.038, lip=.012, mirror=True, sided=True)
        # back: scalloped scales either side of the spines
        plate(M, POD, (a, b), (3, 58), .004, .014, "shell", HL, T0=[(0, a + .006), (.45, a - .016), (1, a + .012)], T1=[(0, b), (1, b + .010)], h=swell(lift), art=art_top(i), **kw)
        # flank: a narrower scale under the gill
        plate(M, POD, (a + .010, b), (84, 126 if .20 < a < .62 else 122), .003, .013, "deep" if i % 2 else "shell", HL, T0=[(0, a + .020), (.5, a - .004), (1, a + .020)], h=swell(lift * .85),
              art=lambda d: art_shell(.0070, .0028, slots=[(.10, .25, .050, .040, 4, 90)], grooves=[[(-.9, -.5), (0, -.62), (.9, -.5)]], more=lambda d: d.bolts(.0170, .0050))(d), **kw)
        # belly, left open round the hold
        if not (.255 < b and a < .640):
            plate(M, POD, (a + .014, b), (124, 178.5), .003, .012, "deep", HL, h=swell(lift * .6), art=art_shell(.0070, .0028, grooves=[[(-.8, y), (.8, y)] for y in (-.4, 0, .4)]), **kw)
        else:
            plate(M, POD, (a + .014, b), (130, 146), .003, .012, "deep", HL, h=swell(lift * .5), art=art_shell(.0060, .0026), **kw)
        if 1 <= i <= 8:
            gill(M, i, a, b, big)
    # keel ridge the spines grow from
    for i in range(len(RIBS) - 1):
        a, b = RIBS[i], RIBS[i + 1]
        plate(M, POD, (a + .004, b + .012), (-7.5, 7.5), .018, .020, "steel", HL, bev=.0050, step=.030, lip=.010, h=lambda q, w: .026 * (1 - q) * (1 - abs(2 * w - 1)), art=art_shell(.0060, .0030, lit=[[(-.0, -.7), (0, .7)]] if i % 2 == 0 else ()))


def gill(M, i, a, b, k):
    """Amber breathing slits between two scales: a hot wall behind slanted blades."""
    t0, t1 = a + .016, b - .012
    plate(M, POD, (t0, t1), (58.5, 85), -.010, .006, "plasma", HL, bev=.0010, step=.030, lip=.002, mirror=True, sided=True)
    for j in range(4):
        c = t0 + (t1 - t0) * (j + .5) / 4
        P_ = [POD.P(c - .012 + .020 * q, 57.5 + 29 * q) + POD.N(c - .012 + .020 * q, 57.5 + 29 * q) * (.004 + .013 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 7)]
        tube(M, P_, lambda q: .0075 * k * (.55 + .9 * math.sin(math.pi * min(1, max(0, q)))), "steel" if j % 2 else "deep", HL, 6, 8, mirror=True)
    for u, r in ((58, .0060), (85.5, .0050)):
        tube(M, [POD.P(q, u) + POD.N(q, u) * .008 for q in np.linspace(t0 - .006, t1 + .006, 6)], r, "bronze", HL, 7, 8, mirror=True)


def spines(M):
    for i, (t, L) in enumerate(((.040, .13), (.120, .20), (.200, .29), (.285, .36), (.370, .39), (.455, .36), (.540, .30), (.625, .23), (.710, .165), (.790, .11), (.860, .07))):
        p, n = POD.P(t, 0), POD.N(t, 0)
        d = unit(n + BACK * .62)
        e = unit(n * .40 + BACK)
        c = lambda k, L=L, p=p, d=d, e=e: tuple(p + n * .004 + d * L * k + e * L * .42 * k * k)
        w = .40 * L
        horn(M, [(0, c(0), .150 * w, .62 * w, .60 * w), (.22, c(.22), .125 * w, .46 * w, .44 * w), (.55, c(.55), .085 * w, .28 * w, .26 * w), (.85, c(.85), .040 * w, .11 * w, .10 * w), (1.0, c(1.0), .006 * w, .012 * w, .012 * w)], "steel", HL, 12, rows=11, front=tuple(MUZZLE))
        for s in (1,):
            if 1 <= i <= 8:                                                   # smaller pair beside each
                q, m = POD.P(t + .028, 30), POD.N(t + .028, 30)
                g, v = unit(m + BACK * .9), .42 * L
                z = lambda k, q=q, g=g, v=v: tuple(q + m * .012 + g * v * k + BACK * v * .30 * k * k)
                horn(M, [(0, z(0), .060 * v, .24 * v, .24 * v), (.5, z(.5), .038 * v, .13 * v, .13 * v), (1.0, z(1.0), .004 * v, .008 * v, .008 * v)], "bronze" if i % 3 == 0 else "steel", HL, 10, rows=7, front=tuple(MUZZLE), mirror=True)


def claw(M, pts, rs, bone, plates, tip, root=.055, seed=1):
    """Curved gripping claw: dark core, overlapping scales, one long honed point."""
    ts = [i / (len(pts) - 1) for i in range(len(pts))]
    S = Limb([(t, at(*p), r * .72, r, r * .92, 2.2) for t, p, r in zip(ts, pts, rs)], front=UP)
    solid(M, S, 0, tip + .04, 22, "deep", bone, 18, off=-.006, mirror=True)
    for i in range(plates):
        a, b = tip * i / plates, tip * (i + 1) / plates + .018
        for u0, u1, m in ((-76, 76, "shell"), (104, 256, "deep")):
            plate(M, S, (a, b), (u0, u1), .002, .010, m, bone, bev=.0032, step=.030, lip=.008, mirror=True, sided=True, eb=(.5,), T0=[(0, a + .010), (.5, a - .016), (1, a + .010)], h=swell(.018), seed=seed + i % 2,
                  art=art_shell(.0056, .0026, lit=[[(0, -.6), (0, .5)]] if m == "shell" and i % 2 else (), grooves=[[(-.8, .2), (0, 0), (.8, .2)]]))
        seam(M, S, [(a + .006, 90), ((a + b) / 2, 88), (b - .010, 90)], .004, .0045, "light", bone, True)
    k = [tip - .02, tip + (1 - tip) * .35, tip + (1 - tip) * .72, 1.0]
    horn(M, [(j / 3, tuple(S.C(t, 0)), q * .66, q * 1.05, q * 1.0) for j, (t, q) in enumerate(zip(k, (S.frame(k[0])[0][3] * 1.36, S.frame(k[1])[0][3] * 1.3, S.frame(k[2])[0][3] * 1.2, .003)))], "steel", bone, 12, rows=14, front=UP, mirror=True)
    o, ax = S.C(0, 0), S.axis(0)
    lathe(M, [(root * .8, -.050), (root * 1.12, -.040), (root * 1.18, .000), (root * 1.02, .022), (root * .8, .030)], o, ax, "steel", HL, 24, True, caps=(True, False))
    lathe(M, [(root * 1.19, -.022), (root * 1.25, -.015), (root * 1.19, -.008)], o, ax, "light", HL, 24, True, wear=False, caps=(False, False))
    return S


def claws(M):
    # two long gripping claws under the nose, two short hooks beside it, two feet behind
    A = claw(M, [(.265, .340, -.010), (.400, .560, -.060), (.420, .800, -.170), (.300, 1.010, -.330), (.150, 1.120, -.490)], [.070, .078, .066, .044, .004], CL, 5, .66, .070, 60)
    B = claw(M, [(.185, .560, .090), (.290, .740, .070), (.290, .930, -.020), (.200, 1.080, -.150), (.120, 1.140, -.260)], [.046, .050, .040, .026, .003], HK, 4, .60, .046, 70)
    C = claw(M, [(.290, -.420, .020), (.440, -.470, -.040), (.500, -.500, -.190), (.450, -.480, -.360), (.400, -.420, -.480)], [.064, .072, .058, .038, .004], FT, 4, .66, .064, 80)
    for (S, bone), pts in (((A, CL), ((.200, .250, -.020), (.300, .400, -.120), (.375, .640, -.180))), ((C, FT), ((.200, -.300, -.030), (.310, -.360, -.120), (.430, -.470, -.180)))):       # sinews that pull them shut
        for o in (0, .026):
            cable(M, [at(a + o, f, z - o * .6) for a, f, z in pts], .0125, "hose", HL, 9, .0082, 1.2, mirror=True, light=.45 if o else 0.0, gap=.0180)


def hold(M):
    """Inside: ribs, amber light, racks where the soldiers hang."""
    b0, b1, w = BAY
    for i in range(6):                                                        # arches
        f = b0 + .030 + i * (b1 - b0 - .060) / 5
        P_ = [at(w * math.cos(q) * 1.02, f, -.015 + .215 * max(0, math.sin(q)) ** .62) for q in np.linspace(.02, math.pi - .02, 17)]
        tube(M, P_, .0115, "steel" if i % 2 else "deep", HL, 7, 18)
    for s in (1,):
        tube(M, [at(.135, f, .168) for f in np.linspace(b0 + .02, b1 - .02, 6)], .0070, "light", HL, 7, 6, mirror=True)
        tube(M, [at(.162, f, .010) for f in np.linspace(b0 + .02, b1 - .02, 6)], .0050, "light", HL, 7, 6, mirror=True)
        tube(M, [at(.105, f, .186) for f in np.linspace(b0 + .02, b1 - .02, 6)], .0095, "steel", HL, 8, 6, mirror=True)
    wall = Flat((at(.166, b0 + .012, -.010), -MUZZLE * -1, Z_, -X_))
    plate(M, wall, (0, .150), (0, b1 - b0 - .024), .000, .006, "deep", HL, bev=.0020, step=.040, lip=.004, mirror=True, sided=True, art=lambda d: (art_shell(.006, .0024, grooves=[[(x, -.9), (x, .9)] for x in (-.8, -.6, -.4, -.2, 0, .2, .4, .6, .8)])(d)))
    for i in range(5):                                                        # drop pods for five soldiers a side
        f = b0 + .075 + i * .095
        c = at(.128, f, .105)
        S = Limb([(0, tuple(c - Z_ * .078), .012, .014, .014, 2.4), (.25, tuple(c - Z_ * .050), .026, .026, .020, 2.6), (.75, tuple(c + Z_ * .040), .030, .030, .022, 2.6), (1.0, tuple(c + Z_ * .070), .014, .016, .012, 2.4)], front=(-1, 0, 0))
        solid(M, S, 0, 1, 5, "deep", HL, 10, mirror=True)
        plate(M, S, (.10, .92), (-62, 62), .001, .0050, "shell", HL, bev=.0016, step=.040, lip=.004, mirror=True, sided=True, art=art_shell(.0040, .0020, lit=[[(0, -.5), (0, .6)]]))
        lathe(M, [(.0060, 0), (.0060, .030)], c + Z_ * .066, Z_, "steel", HL, 8, True)
    # lips of the opening
    for s in (1,):
        tube(M, [at(w + .012, f, float(POD.P(np.interp(f, (-.45, -.02, .42), (.32, .52, .70)), 152)[2]) - .004) for f in np.linspace(b0 - .01, b1 + .01, 9)], .0145, "bronze", HL, 9, 18, mirror=True)
    for f in (b0 - .006, b1 + .010):
        z = float(POD.P(np.interp(f, (-.45, -.02, .42), (.32, .52, .70)), 172)[2])
        tube(M, [at(x, f, z + .004) for x in np.linspace(-w - .010, w + .010, 7)], .0145, "bronze", HL, 9, 12)


def ramp(M):
    """A ribbed tongue with three teeth that bite the ground."""
    y, x = FALL, X_
    n = unit(np.cross(x, y))
    n = n if n @ Z_ > 0 else -n
    L, w = .520, .148
    F = Flat((HINGE, x, y, n))
    G = Flat((HINGE - n * .020, x, y, -n))
    taper = [(0, w), (.55, w * .96), (1, w * .74)]
    plate(M, F, (0, L), (-w, w), -.008, .016, "deep", RP, U0=[(a, -q) for a, q in taper], U1=taper, bev=.0040, step=.030, lip=.010,
          art=lambda d: (art_shell(.0090, .0034, lit=[[(-.80, -.86), (-.78, .50), (-.62, .84)], [(.80, -.86), (.78, .50), (.62, .84)]])(d), [d.raise_(np.maximum(np.abs(d.y - (i - 6.5) * .034 - .016 * np.abs(d.x) / .07) - .0050, np.abs(d.x) - .098), .0042, .0024) for i in range(14)], d.scuffs(6, (.02, .06))))
    plate(M, G, (0, L), (-w, w), -.004, .012, "shell", RP, U0=[(a, -q) for a, q in taper], U1=taper, bev=.0040, step=.036, lip=.010, art=art_shell(.0090, .0034, .0240, songs=[dict(pts=[(0, -.8), (.1, 0), (0, .8)], lines=6, gap=.0080, notes=9, lit=1)], grooves=[[(-.7, q), (0, q - .12), (.7, q)] for q in (-.6, -.2, .2, .6)]))
    for s in (1,):                                                            # side rails, rams
        rail_ = [HINGE + y * L * k + x * (float(np.interp(k, (0, .55, 1), (w, w * .96, w * .74))) + .004) for k in np.linspace(0, 1, 8)]
        tube(M, rail_, lambda k: .0140 * (1 - .25 * k), "steel", RP, 8, 12, mirror=True)
        a, b = at(BAY[2] - .020, -.150, .060), HINGE + y * .250 + x * (w - .004) + n * .012
        d, D = unit(b - a), float(np.linalg.norm(b - a))
        lathe(M, [(.0100, 0), (.0150, .008), (.0150, D * .52), (.0105, D * .55), (.0078, D * .56), (.0078, D)], a, d, "steel", RP, 14, True)
        lathe(M, [(.0152, D * .20), (.0172, D * .205), (.0172, D * .225), (.0152, D * .23)], a, d, "light", RP, 14, True, wear=False, caps=(False, False))
    for k, dx in ((-1, .0), (0, .080)):
        o = HINGE + y * (L - .020) + x * dx
        horn(M, [(0, tuple(o - y * .020), .017, .020, .020), (.4, tuple(o + y * .045 + n * .010), .014, .016, .016), (1.0, tuple(o + y * .120 - n * .030), .002, .002, .002)], "steel", RP, 10, rows=7, front=tuple(n), mirror=dx > 0)
    lathe(M, [(.012, -w - .012), (.020, -w - .006), (.020, w + .006), (.012, w + .012)], HINGE - n * .004, X_, "steel", HL, 14)


def jet(M, c, ax, r, bone, n=8, mirror=True, seed=90):
    """Alien engine: ringed throat, living fire, petals shaped like claws."""
    ax = unit(ax)
    T = lambda prof, m, seg=36, **k: lathe(M, [(p * r, h * r) for p, h in prof], c, ax, m, bone, seg, mirror, **k)
    T([(1.10, -.50), (1.24, -.36), (1.26, -.05), (1.16, .10), (1.04, .12)], "deep", caps=(False, False))
    T([(1.245, -.27), (1.300, -.22), (1.245, -.17)], "light", wear=False, caps=(False, False))
    for k in range(5):
        T([(1.00 - .055 * k, .02 + .17 * k), (.93 - .055 * k, .05 + .17 * k), (.93 - .055 * k, .12 + .17 * k), (1.00 - .055 * k, .17 + .17 * k)], "steel" if k % 2 else "deep", 30, caps=(False, False))
    T([(1.02, .02), (.62, .06), (.30, .02), (.001, .02)], "plasma", 30, wear=False)
    T([(.300, .00), (.310, .16), (.230, .42), (.110, .66), (.002, .80)], "steel", 20)
    for a in range(5):
        T([(.310 - .055 * a, .16 + .12 * a), (.335 - .055 * a, .19 + .12 * a), (.300 - .055 * a, .22 + .12 * a)], "light", 18, wear=False, caps=(False, False))
    Z = Limb([(t, tuple(c + ax * r * t), a * r, a * r, a * r, 2.0) for t, a in ((-.10, 1.12), (.35, 1.17), (.90, 1.05), (1.60, .74))], front=UP)
    for k in range(n):
        u = 360 / n
        plate(M, Z, (-.02, 1.15), (u * k + 3, u * k + u - 3), .003, .060 * r, ("shell", "deep")[k % 2], bone, bev=.022 * r, step=.030, lip=.05 * r, eb=(.5,), U0=[(0, u * k + 2), (.5, u * k + 4), (1, u * k + u * .42)], U1=[(0, u * k + u - 2), (.5, u * k + u - 4), (1, u * k + u * .58)], T1=[(0, 1.10), (.5, 1.55), (1, 1.10)],
              h=lambda a, b: .07 * r * (1 - abs(2 * b - 1)), seed=seed + k % 2, mirror=mirror, sided=mirror, art=art_shell(.0050, .0026, lit=[[(0, -.75), (0, .10)]]))


def engines(M):
    c, ax = POD.C(.012, 0), unit(-POD.axis(.02) + BACK * 1.5)
    jet(M, c + ax * .010, ax, .118, JM, 9, False, 90)
    # flank pods, grown out of the shell
    E = Limb([(0, at(.360, -.800, .070), .080, .085, .080, 2.1), (.30, at(.370, -.660, .080), .108, .112, .104, 2.2), (.65, at(.345, -.440, .090), .098, .100, .094, 2.2), (1.0, at(.265, -.200, .110), .020, .024, .020, 2.0)], front=UP)
    solid(M, E, .005, .990, 18, "deep", HL, 24, off=-.008, mirror=True)
    for i, (a, b) in enumerate(((.00, .26), (.24, .50), (.48, .74), (.72, .985))):
        for u0, u1, m in ((-70, 40, "shell"), (44, 136, "deep" if i % 2 else "shell"), (140, 286, "deep")):
            plate(M, E, (a, b), (u0, u1), .003, .011, m, HL, bev=.0034, step=.034, lip=.010, mirror=True, sided=True, T0=[(0, a + .012), (.5, a - .014), (1, a + .012)], h=swell(.022), seed=100 + i, art=art_shell(.0068, .0028, lit=[[(-.5, -.3), (.5, -.3)]] if m == "shell" and i in (1, 2) else (), grooves=[[(-.8, .3), (0, .15), (.8, .3)]]))
    jet(M, E.C(.0, 0) - BACK * .004, unit(BACK + X_ * .05), .086, JT, 8, True, 95)
    for o, r in ((0, .0165), (.040, .0125), (-.034, .0110)):                   # feed cables
        cable(M, [at(.120, -.900, .150 + o), at(.215, -.930, .180 + o), at(.320, -.860, .180 + o), at(.365, -.740, .160 + o * .5)], r, "hose", HL, 9, .0095, 1.25, mirror=True, light=.55 if o == 0 else 0.0, gap=.0210)


def face(M):
    """Eyes and mouth-plates low on the hook."""
    for t, u, w, L in ((.905, 62, 13, .040), (.868, 74, 11, .034), (.832, 84, 9, .030)):
        plate(M, POD, (t - L * .62, t + L * .62), (u - w - 5, u + w + 5), .006, .013, "bronze", HL, bev=.0030, step=.024, lip=.006, mirror=True, sided=True, eb=(.5,), T0=[(0, t), (.5, t - L * .8), (1, t)], T1=[(0, t), (.5, t + L * .8), (1, t)], art=art_shell(.0040, .0020))
        plate(M, POD, (t - L * .42, t + L * .42), (u - w, u + w), .020, .004, "eye", HL, bev=.0012, step=.020, lip=.002, mirror=True, sided=True, eb=(.5,), T0=[(0, t), (.5, t - L * .55), (1, t)], T1=[(0, t), (.5, t + L * .55), (1, t)], art=art_eye)
    horn(M, [(0, tuple(POD.C(.930, 0)), .050, .064, .050), (.4, tuple(POD.C(.970, 0) - Z_ * .004), .030, .038, .030), (1.0, tuple(POD.C(1.0, 0) + FWD_DOWN * .060), .003, .003, .003)], "steel", HL, 14, rows=11, front=UP)
    for u in (100, 126, 152):                                                 # feelers trailing from the jaw
        p = POD.P(.80, u)
        n = POD.N(.80, u)
        cable(M, [p, p + n * .050 - Z_ * .020, p + n * .055 - Z_ * .070 + BACK * .080, POD.P(.660, u) + POD.N(.660, u) * .006], .0085, "hose", HL, 8, .0070, 1.2, mirror=True, gap=.0170)


FWD_DOWN = unit(at(0, .42, -.90))


def shell_set(M):
    hull(M)
    spines(M)
    face(M)


def limb_set(M):
    claws(M)
    hold(M)
    ramp(M)
    engines(M)


def build_landing_ship():
    new_scene("Cyber Landing Ship")
    CANVASES.reset()
    CANVASES.res = float(os.environ.get("KIT_RES", 1500))
    mats = amber_materials()
    sets, every = {}, []
    for key, fn in (("lander_shell", shell_set), ("lander_limbs", limb_set)):
        M = Mesh()
        M.fine = 1.0
        fn(M)
        obs = M.build(key.title().replace("_", ""), mats)
        sets[key] = [(o, None) for o in obs.values()]
        every += list(obs.values())
    bones = [(HL, None, (0, .80, .10), (0, -.80, .10)), (RP, HL, tuple(HINGE), tuple(HINGE + FALL * .30)), (CL, HL, at(.265, .340, -.010), at(.400, .560, -.060)), (HK, HL, at(.185, .560, .090), at(.290, .740, .070)), (FT, HL, at(.290, -.420, .020), at(.440, -.470, -.040)),
             (JM, HL, at(0, -.960, .100), at(0, -1.100, .090)), (JT, HL, at(.360, -.800, .070), at(.366, -.920, .070))]
    check_bones(every, bones)
    CANVASES.finish(every, mats.values())
    for o in every:
        even_normals(o)
    log("ship modelled:", sum(len(o.data.polygons) for o in every), "faces")
    rig = machine_rig("LandingShip", bones)
    POSES[:] = [{}, {RP: [((1, 0, 0), 38)]}]
    return dict(rig=rig, sets=sets, mats=mats, cull=("none",), parts=every, detail=[], shrink=SIZE, power={"lander_limbs": 2.0, "lander_shell": 1.7})


if __name__ == "__main__":
    finish(build_landing_ship(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
