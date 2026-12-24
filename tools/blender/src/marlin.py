# ============================================================================
#  MARLIN  (id: marlin)   fighter, one seat, 17 m long
#  A fish with a spear: tall body, swept fins above and below, gills that glow,
#  two big amber engines, cargo pods under the wings.
#  Bones: hull, canopy, engine.L/.R, pod_1.L/.R, pod_2.L/.R, tail_top, tail_low, skid.L/.R
# ============================================================================
ID = "marlin"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
HL, CN, EN, P1, P2, TT, TL, SK = "hull", "canopy", "engine.L", "pod_1.L", "pod_2.L", "tail_top", "tail_low", "skid.L"

BODY = Hull([  # f, x, z, half width, up, down, squareness: spear, brow, deep belly, thin tail root
    (-.760, 0, .010, .060, .070, .064, 2.6), (-.600, 0, .008, .095, .104, .092, 2.7), (-.320, 0, .002, .132, .134, .120, 2.6), (.000, 0, -.004, .146, .138, .132, 2.5), (.260, 0, -.008, .130, .116, .120, 2.4),
    (.480, 0, -.014, .096, .080, .090, 2.3), (.660, 0, -.022, .058, .046, .054, 2.2), (.860, 0, -.030, .026, .022, .024, 2.1), (1.160, 0, -.038, .005, .005, .005, 2.0)])
NX, NZ = .172, .006
POD = Hull([(-.760, NX, NZ, .118, .114, .114, 2.0), (-.600, NX, NZ, .136, .130, .128, 2.1), (-.340, NX, NZ, .130, .122, .120, 2.4), (-.080, NX, NZ, .108, .098, .096, 2.7), (.080, NX, NZ, .090, .078, .078, 2.9)])
WING = Wing([(0.0, (.250, -.020, -.010), .500, .054), (.35, (.440, -.150, -.034), .380, .040), (.75, (.670, -.330, -.066), .260, .024), (1.0, (.820, -.470, -.088), .150, .011)])
TOP = Wing([(0.0, (0, .160, .118), .700, .036), (.40, (0, -.090, .240), .480, .028), (.80, (0, -.340, .370), .270, .018), (1.0, (0, -.500, .455), .130, .008)])
LOW = Wing([(0.0, (0, -.080, -.110), .440, .032), (.55, (0, -.290, -.210), .270, .020), (1.0, (0, -.470, -.300), .110, .008)])


def tub(p, t):
    k = smooth(.115, .165, t) * (1 - smooth(.440, .500, t))
    if k > 0 and abs(p[0]) < .078 and p[2] > .010:
        p = p.copy()
        p[2] += (.010 - p[2]) * k
    return p


def scarred(**k):
    return plating(**{**dict(size=.120, wear=1.5, tone=.70, hatch=.18, vent=.10, rivets=.6), **k})


def fuselage(M, S):
    en, bl, g, dk = "enamel", "blue", S.mat("gun"), S.mat("dark")
    solid(M, BODY, -.750, 1.150, 46, dk, HL, 32, off=-.006, shape=tub)
    kw = dict(bev=.0016, step=.036, lip=.006)
    P = lambda t, u, m, art, **k: plate(M, BODY, t, u, -.001, .0070, m, HL, mirror=True, sided=True, art=art, **{**kw, **k})
    P((.905, 1.155), (.6, 179.4), g, plating(.10, hatch=0, vent=0, notes=0, wear=.6), step=.030)
    P((.700, .902), (.6, 179.4), bl, plating(.12, hatch=0, vent=0, notes=0, wear=1), T0=[(0, .660), (.5, .715), (1, .660)], step=.026)
    P((.4655, .712), (.6, 88), en, scarred(stripe=[("accent", "x", -.10, .24), ("accent", "x", -.46, .10)]), T1=[(0, .6575), (1, .7125)])
    P((.4655, .712), (88.8, 179.4), en, scarred(soot=((-.2, .3, .04),)), T1=[(0, .7125), (1, .6575)])
    P((.120, .462), (52, 108), en, scarred(words=[("MARLIN", .00, .18, .0300, -90, "decal", .20)], stripe=[("accent", "x", -.72, .20)]), U0=[(0, 6), (.05, 44), (.13, 54), (.86, 50), (.95, 34), (1, 6)])
    P((.120, .462), (108.8, 179.4), en, scarred())
    P((-.235, .1165), (.6, 70), en, scarred(hatch=.3, stripe=[("accent", "x", .20, .20), ("accent", "x", .52, .08)]), U0=[(0, 7), (1, 7)])
    P((-.235, .1165), (113, 179.4), en, scarred(hatch=.35))
    P((-.500, -.2385), (.6, 88), en, scarred(vent=.3), U0=[(0, 7), (1, 7)])
    P((-.500, -.2385), (100, 179.4), en, scarred(vent=.3), U1=[(0, 173), (1, 173)])
    P((-.755, -.5035), (.6, 179.4), g, plating(.08, vent=.35, hatch=0, notes=0, wear=1.4, soot=((0, -.8, .06),)))
    # gills: five slanted louvres with fire behind them
    for i in range(5):
        f = .055 - i * .040
        P_ = [BODY.P(f - .030 * k, 72 + 38 * k) + BODY.N(f - .030 * k, 72 + 38 * k) * .0035 for k in np.linspace(0, 1, 9)]
        tube(M, P_, .0052, S.mat("light"), HL, 6, 14, mirror=True)
        plate(M, BODY, (f + .003, f + .034), (71, 112), .0015, .0100, g if i % 2 else dk, HL, mirror=True, sided=True, art=plating(0, edge=0, trim=.0016, wear=1), T0=[(0, f + .006), (1, f - .024)], T1=[(0, f + .037), (1, f + .007)], bev=.0024, step=.020, lip=.004,
              h=lambda a, b: .010 * (1 - a))
    # bill: rings and a sensor point
    for f in (.900, 1.000, 1.080):
        c, r = BODY.C(f, 0), float(np.linalg.norm(BODY.P(f, 90) - BODY.C(f, 90)))
        lathe(M, [(r + .003, -.007), (r + .0075, -.005), (r + .0075, .005), (r + .003, .007)], c, MUZZLE, S.mat("steel"), HL, 20, caps=(False, False))
    lathe(M, [(.0070, -.004), (.0062, .018), (.0025, .030), (.0006, .075)], at(0, 1.155, -.038), MUZZLE, S.mat("steel"), HL, 12)
    cannon(M, S)
    for f, u in ((.620, 38), (.620, 142), (-.560, 45)):
        thruster(M, S, BODY.P(f, u) + BODY.N(f, u) * .006, BODY.N(f, u), MUZZLE, .024, HL)
    skid(M, S, .080, -.230, .260, -.146, SK, .0095)
    lamp(M, S, BODY.P(.380, 180) - Z_ * .004, -Z_, .0085, HL, "white")
    fins(M, S)
    # tail plate: two vent grids and a lamp between the engines
    rim = [BODY.P(-.752, 360 * j / 32) for j in range(32)]
    mid = sum(rim) / 32
    ring = lambda k, f: [mid + (p - mid) * k + BACK * f for p in rim]
    grid_tube(M, [ring(1.02, -.010), ring(1.10, -.004), ring(1.10, .010), ring(.96, .016), ring(.88, .006), ring(.02, .006)], g, HL, (False, True))
    for i in range(8):
        z = -.044 + i * .013
        box(M, (mid + BACK * .010 + Z_ * z, X_, Z_, BACK), (.090 * math.sqrt(max(.1, 1 - (z / .066) ** 2)), .0050, .012), dk if i % 2 else S.mat("steel"), HL, .0010, 1)
    # cockpit under armour: slabs of plate with narrow panes between them
    cockpit(M, S, at(0, .285, .012), .092, HL)
    armour(M, S)


BUBBLE = Bubble(at(0, .290, .070), .235, .215, .078, .090, 2.7)


def armour(M, S):
    en, bl, g = "enamel", "blue", S.mat("gun")
    kw = dict(bev=.0024, step=.026, lip=.006)
    S.panes.append((canopy(M, S, BUBBLE, CN, bows=(-.50, .12, .62), frame="gun", r=.0052, seg=14, n=20), CN))
    for (a, b), (u0, u1), m in (((-.985, -.46), (-88, 88), en), ((.10, .60), (-26, 26), en), ((-.40, .04), (-24, 24), bl)):
        plate(M, BUBBLE, (a, b), (u0, u1), .0015, .0075, m, CN, art=scarred(size=.09, hatch=.1, notes=0), **kw)
    for (a, b), (u0, u1) in (((-.42, .58), (66, 90)), ((.64, .985), (30, 90))):
        plate(M, BUBBLE, (a, b), (u0, u1), .0015, .0075, en, CN, mirror=True, sided=True, art=scarred(size=.08, hatch=0, notes=0, vent=0), **kw)
    tube(M, [BUBBLE.P(-.99 + 1.98 * i / 40, 92, .008) for i in range(41)], .0080, g, HL, 8, 56, mirror=True)


def cannon(M, S):
    """A gun faired into each cheek."""
    g, dk, br = S.mat("gun"), S.mat("dark"), S.mat("steel")
    for f, u in ((.560, 112),):
        p = BODY.P(f, u) + BODY.N(f, u) * .004
        lathe(M, [(.0004, -.110), (.010, -.100), (.0165, -.060), (.0175, .010), (.0150, .030), (.0120, .034)], p, MUZZLE, g, HL, 18, True)
        lathe(M, [(.0085, .020), (.0085, .100), (.0070, .102), (.0050, .102), (.0045, .070), (.0002, .070)], p, MUZZLE, dk, HL, 14, True, caps=(False, True))
        for k in (.050, .066, .082):
            lathe(M, [(.0084, k), (.0106, k + .001), (.0106, k + .006), (.0084, k + .007)], p, MUZZLE, br, HL, 14, True, caps=(False, False))


def fins(M, S):
    en, bl, g, dk = "enamel", "blue", S.mat("gun"), S.mat("dark")
    kw = dict(bev=.0014, step=.036, lip=.005)
    for W, sp, bone in ((TOP, ((.03, .36), (.3635, .70), (.7035, .985)), TT), (LOW, ((.04, .46), (.4635, .985)), TL)):
        solid(M, W, 0, 1, 14, dk, HL, 22, (-1, 1), off=-.002)
        plate(M, W, (.03, .985), (-.200, .200), -.001, .0054, bl, HL, art=plating(0, edge=.0012, wear=1.2), step=.022, bev=.0014, lip=.005)
        for i, (a, b) in enumerate(sp):
            for sgn in (1, -1):
                U = lambda q, w: (q, w) if sgn > 0 else (-w, -q)
                plate(M, W, (a, b), U(.205, .760), -.001, .0044, en if i < len(sp) - 1 else bl, HL, seed=40 + i,
                      art=scarred(size=.10, words=[("17", .05 * sgn, 0, .070, 0, "decal", .20)] if W is TOP and i == 1 else (), stripe=[("accent", "x", .55 * sgn, .16), ("accent", "x", .82 * sgn, .07)] if i < len(sp) - 1 else ()), **kw)
                plate(M, W, (a, b), U(.766, .985), -.001, .0040, en, bone, seed=50 + i, art=scarred(size=.09, hatch=0, vent=0, notes=0), **kw)
    lamp(M, S, TOP.P(.99, .5), unit(at(0, -.3, 1)), .0055, HL, "red")
    lamp(M, S, LOW.P(.99, .5), unit(at(0, -.3, -1)), .0045, HL, "red")
    aerial(M, S, TOP.P(.30, 0), at(0, 1, .30), .070, HL)


def wings(M, S):
    en, bl, g, dk = "enamel", "blue", S.mat("gun"), S.mat("dark")
    kw = dict(bev=.0016, step=.038, lip=.006, mirror=True, sided=True)
    solid(M, POD, -.750, .000, 18, dk, HL, 32, off=-.006, mirror=True)
    rows = [POD.P(.080, 360 * j / 44) for j in range(44)]
    c = at(NX, .080, NZ)
    lip = lambda k, f: [c + MUZZLE * f + (p - c) * k for p in rows]
    grid_tube(M, [lip(1.00, -.016), lip(1.09, -.008), lip(1.11, .006), lip(1.06, .016), lip(.97, .014), lip(.92, .002), lip(.86, -.070)], g, HL, (False, False), mirror=True)
    fan(M, S, at(NX, .012, NZ), .070, HL, 24, sq=.90)
    P = lambda t, u, m, art, **k: plate(M, POD, t, u, -.001, .0070, m, HL, art=art, **{**kw, **k})
    P((-.250, .068), (-80, 66), en, scarred(stripe=[("accent", "y", .66, .20), ("accent", "y", .30, .08)]))
    P((-.250, .068), (108, 279), en, scarred(hatch=.3))
    P((-.520, -.2535), (-80, 72), en, scarred(vent=.2, soot=((.2, -.5, .06),)))
    P((-.520, -.2535), (106, 279), en, scarred(vent=.2))
    P((-.660, -.5235), (-80, 89), bl, plating(.10, wear=1.4, vent=.2, hatch=.1, notes=0))
    P((-.660, -.5235), (90, 279), en, scarred())
    P((-.760, -.6635), (1, 179), g, plating(.07, hatch=0, vent=.35, notes=0, wear=1.5, soot=((0, -.9, .07),)))
    P((-.760, -.6635), (181, 359), g, plating(.07, hatch=0, vent=.35, notes=0, wear=1.5, soot=((0, -.9, .07),)))
    engine(M, S, at(NX, -.775, NZ), .115, .130, EN, petals=18)
    solid(M, WING, 0, 1, 18, dk, HL, 26, (-1, 1), off=-.003, mirror=True)
    W = lambda t, u, m, art, th=.0056, **k: plate(M, WING, t, u, -.001, th, m, HL, art=art, **{**kw, **k})
    W((.02, .985), (-.230, .230), bl, plating(0, edge=.0012, wear=1.4), step=.024, sided=False)
    for up in (True, False):
        U = lambda q, w: (q, w) if up else (-w, -q)
        W((.02, .40), U(.234, .800), en, scarred(hatch=.2, soot=((.3, .2, .05),)))
        W((.4035, .74), U(.234, .800), en, scarred(stripe=[("accent", "y", .35, .16), ("accent", "y", .62, .07)] if up else (), words=[("17", .1, -.35, .055, -90, "decal", .20)] if up else ()))
        W((.7435, .985), U(.234, .975), bl, plating(.10, hatch=.1, vent=0, notes=0, wear=1.2))
        W((.03, .40), U(.805, .985), en, scarred(hatch=0, vent=0, notes=0))
        W((.4035, .74), U(.805, .985), en, scarred(hatch=0, vent=0, notes=0))
    lamp(M, S, WING.P(.995, .4), X_, .0060, HL, "light", True)
    cargo(M, S, .395, P1, 1)
    cargo(M, S, .575, P2, 2)


def cargo(M, S, x, bone, seed):
    """Cargo pod on a pylon: a ribbed box with rounded ends, straps, a lamp and a data plate."""
    en, bl, g, dk, br = "enamel", "blue", S.mat("gun"), S.mat("dark"), S.mat("steel")
    t = float(np.interp(x, [WING.v[i][0] for i in range(4)], WING.ts))
    top = WING.P(t, -.55)
    f0, z = float(-top[1]) + .015, float(top[2]) - .088
    k = 1.0 if seed == 1 else .84
    H = Hull([(f0 - .240 * k, x, z, .020, .020, .020, 2.6), (f0 - .205 * k, x, z, .046 * k, .046 * k, .046 * k, 3.6), (f0 - .150 * k, x, z, .056 * k, .054 * k, .054 * k, 4.4), (f0 + .130 * k, x, z, .056 * k, .054 * k, .054 * k, 4.4), (f0 + .190 * k, x, z, .044 * k, .044 * k, .044 * k, 3.4), (f0 + .235 * k, x, z, .014, .014, .014, 2.4)])
    solid(M, H, f0 - .236 * k, f0 + .230 * k, 18, dk, bone, 24, off=-.004, mirror=True)
    q = lambda a: f0 + a * k
    kw = dict(bev=.0018, step=.034, lip=.005, mirror=True, sided=True)
    for a, b, m in ((-.150, -.052, en), (-.0485, .032, bl if seed == 1 else en), (.0355, .130, en)):
        for u0, u1 in ((-44, 44), (46, 134), (136, 224), (226, 314)):
            plate(M, H, (q(a), q(b)), (u0, u1), -.001, .0050, m, bone, art=scarred(size=.07, hatch=.12, vent=0, notes=.2), **kw)
    plate(M, H, (q(.1335), q(.226)), (1, 179), -.001, .0050, en, bone, art=scarred(size=0), **kw)
    plate(M, H, (q(.1335), q(.226)), (181, 359), -.001, .0050, en, bone, art=scarred(size=0), **kw)
    plate(M, H, (q(-.232), q(-.1535)), (1, 179), -.001, .0050, g, bone, art=scarred(size=0), **kw)
    plate(M, H, (q(-.232), q(-.1535)), (181, 359), -.001, .0050, g, bone, art=scarred(size=0), **kw)
    for a in (-.050, .034):                                                   # steel bands
        ring = lambda o, f: [H.P(q(f), 360 * j / 32) + H.N(q(f), 360 * j / 32) * o for j in range(32)]
        grid_tube(M, [ring(.002, a - .008), ring(.0085, a - .006), ring(.0085, a + .008), ring(.002, a + .010)], br, bone, (False, False), mirror=True)
    # pylon
    P_ = Wing([(0.0, (x, q(.080), z + .050 * k), .170 * k, .022), (1.0, (x, q(.080) + .010, float(top[2]) + .010), .200 * k, .026)])
    solid(M, P_, 0, 1, 3, g, HL, 18, (-1, 1), mirror=True)
    for f in (-.040, .040):
        lathe(M, [(.0060, -.014), (.0072, -.012), (.0072, .012), (.0060, .014)], at(x, q(f), z + .060 * k), X_, br, bone, 12, True)
    lamp(M, S, at(x, q(-.234), z), BACK, .0060, bone, "red", True)


MARLIN_BONES = [(HL, None, (0, -.75, 0), (0, 1.0, 0)), (CN, HL, (0, .060, .075), (0, .300, .160)), (EN, HL, (NX, -.770, NZ), (NX, -.910, NZ)), (P1, HL, (.395, -.300, -.040), (.395, -.300, -.110)), (P2, HL, (.575, -.400, -.060), (.575, -.400, -.120)),
                (TT, HL, (0, -.420, .200), (0, -.560, .400)), (TL, HL, (0, -.420, -.160), (0, -.520, -.270)), (SK, HL, (.080, 0, -.110), (.080, 0, -.160))]


def build_marlin():
    return build_ship("Marlin", 17.0 / 2.14, {"marlin_hull": fuselage, "marlin_wings": wings}, MARLIN_BONES, glass=((.30, .13, .03), .42), res=1500,
                      paint=((.066, .072, .082), (.044, .048, .056)), aged=(.105, .108, .114), second=((.620, .185, .020), (.460, .125, .014)), accent=((.700, .205, .018), (.540, .150, .012)), mark=(.62, .60, .55), mark2=(.05, .04, .035), glow=(1.0, .40, .05),
                      primer=(.16, .10, .07), chip=((.16, .16, .165), (.42, .42, .42)), steel=((.090, .094, .102), (.170, .175, .186)), grime=.95, wear=-.012, matte=.32, streak=(.36, (.035, .030, .026)), rust=((.120, .044, .014), (.045, .024, .013)))


if __name__ == "__main__":
    finish(build_marlin(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
