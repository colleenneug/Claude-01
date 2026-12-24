# ============================================================================
#  RANGER WEAVE - cold-weather set: woven insulated cloth armour, fur collar, long scarf.
# ============================================================================
ID = "ranger_weave"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.47, .275, .185), warm=(.46, .105, .075), cool=(.22, .125, .115), age=.42, pores=1.0, hair=(.030, .017, .010), brow=1.0, brow_width=.90, brow_arch=.9, lips=.40, blush=1.05, dirt=.12, hairline=7.9, peak=.4, fur=((.026, .018, .013), (.150, .114, .080), (.560, .490, .395)))
IRIS = ((.040, .055, .040), (.17, .21, .14))
WOOL = dict(base=((.255, .212, .158), (.365, .312, .240)), trim=((.018, .031, .066), (.036, .057, .106)), third=((.120, .098, .072), (.180, .150, .112)), band=((.225, .028, .018), (.340, .055, .032)), mark=(.58, .53, .43), thread=(.10, .080, .055), soil=.55, lift=1.45)
SLACKS = dict(base=((.034, .036, .042), (.060, .063, .072)), trim=((.018, .019, .023), (.034, .036, .042)), third=((.070, .048, .030), (.115, .082, .054)), band=((.225, .028, .018), (.340, .055, .032)), thread=(.20, .17, .13), soil=.65, lift=1.8)
INDIGO = dict(base=((.016, .028, .060), (.034, .054, .100)), trim=((.010, .017, .036), (.020, .032, .060)), band=((.300, .185, .055), (.430, .285, .100)), thread=(.36, .28, .14), soil=.50, lift=1.9)
OCHRE = dict(base=((.135, .078, .030), (.220, .136, .058)), trim=((.085, .048, .018), (.140, .084, .036)), band=((.225, .028, .018), (.340, .055, .032)), thread=(.50, .42, .28), soil=.60, lift=1.5)
SCARF = dict(base=((.120, .012, .009), (.215, .028, .019)), trim=((.080, .009, .007), (.140, .020, .014)), band=((.300, .185, .055), (.430, .285, .100)), thread=(.45, .33, .16), soil=.45, lift=1.7)
PELT = dict(base=((.050, .038, .028), (.110, .086, .062)), trim=((.034, .026, .020), (.070, .055, .040)), thread=(.12, .10, .08), soil=.3, lift=1.4)
BELT, HEM = 1.045, .640
FURS = []


def hair(L, s):
    hair_crop(L, s, ln=.014, gap=.0056, curl=.35, stand=.6, only=lambda c: c[2] < 5.5)
    for spots, kw in FURS:
        fur(L, spots, **kw)


def pattern(d, c, h, along, name="trim", inside=None):
    """Woven border: dark ground, two lines and a row of diamonds. c: middle, h: half its height."""
    y = d.z - c
    clip = -9 if inside is None else inside
    d.paint(name, np.maximum(np.abs(y) - h, clip), 1.0)
    for k in (-1, 1):
        q = np.maximum(np.abs(y - k * h * .78) - h * .07, clip)
        d.paint("decal", q, .9)
        d.raise_(q, .0008, .0010)
    p = h * 1.35
    ph = (along / p) % 1.0 - .5
    for q in ((np.abs(np.abs(ph) + np.abs(y) / p - .36) - .055) * p, (np.abs(ph) + np.abs(y) / p - .14) * p):
        q = np.maximum(q, clip)
        d.paint("accent" if q is not None else "mark", q, .95)
        d.raise_(q, .0010, .0010)
    q = np.maximum((np.abs(np.abs(ph) - .5) + np.abs(y) / p - .13) * p, clip)
    d.paint("decal", q, .9)
    d.raise_(q, .0009, .0010)


def coat_art(d):
    z, x = d.z, d.x
    quilt(d, .046, .0052, None, np.maximum(.012 - np.abs(x), HEM + .100 - z))
    d.stitch(np.maximum(np.abs(np.abs(x) - .0125), HEM - z), z, pitch=.0052, r=.0005)
    pattern(d, HEM + .052, .032, x)
    d.paint("trim", z - HEM - .030, 1.0)
    for s in (-1, 1):
        seam(d, np.abs(np.abs(x) - .265) + 9 * (z > 1.42), z, twin=True)
    seam(d, np.abs(z - HEM - .012), x)
    d.stain(.20, row_of(d, HEM + .06), .09, .7)
    d.stain(-.30, row_of(d, HEM + .10), .07, .6)


def sleeve_art(d):
    t = d.z
    quilt(d, .040, .0046, None, np.maximum(t - (L_ARM - .094), .030 - t))
    pattern(d, L_ARM - .062, .024, d.x)
    pattern(d, .165, .026, d.x)
    seam(d, np.abs(np.abs(d.x) - .200), t)


def leg_art(d):
    z = d.z
    seam(d, np.abs(d.x - .140), z, twin=True)
    seam(d, np.abs(d.x + .140), z)
    q = np.maximum(np.abs(d.x) - .082, np.abs(z - .505) - .115)
    d.raise_(q, .0024, .0016)
    d.paint("rubber", q, 1.0)
    quilt(d, .024, .0024, None, q + .008)
    for k in (.0036, .0080):
        d.stitch(np.abs(q + k), d.x + z, pitch=.0052, r=.0005)
    d.stain(.04, row_of(d, .34), .07, .8)


def build_ranger_weave():
    FURS.clear()
    D = Dresser("ranger_weave", LOOK, IRIS, {"coat": (WOOL, dict(weave=1.9)), "trouser": (SLACKS, dict(weave=1.3)), "indigo": (INDIGO, dict(weave=1.8)), "ochre": (OCHRE, dict(weave=1.9)), "scarf": (SCARF, dict(weave=2.3)), "pelt": (PELT, dict(weave=1.2)),
                                               "web": (dict(base=((.062, .046, .030), (.105, .080, .055)), thread=(.30, .23, .14), soil=.5), dict(weave=1.9)), "tee": (dict(base=((.030, .032, .036), (.050, .053, .060)), soil=.2), dict(weave=.6))},
                lambda z, t, c: np.abs(c[:, 0]) > .45, armour=True, cords=((.180, .120, .060), (.300, .215, .120)),
                cloth=((.017, .021, .026), (.040, .046, .054), (.090, .100, .112), (.008, .010, .013), (.022, .021, .020)), cloth_mark=(.44, .40, .32), trim=((.270, .036, .022), (.420, .072, .042)), trim_metal=0.0)
    X, K = D.X, D.K
    legs = D.wear("trouser", "Trousers", {"T": lambda d: None, "L": leg_art, "R": leg_art}, None, None, .205, top=1.02, ease=(.008, .010, .015), k=.95, crush=1.0, blouse=0, tuck=True)
    hole = NeckLine(D.P, vee=.012, wide=30)
    front = slit(((HEM, .012), (.95, .0015), (1.0, 0)), HEM - .1, .985)
    CUFF = L_ARM - .004
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole, rib=.034), None))
    lo = D.wear("coat", "Coat", {"T": coat_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, HEM, ease=(.022, .019, .020), k=.55, crush=.65, belt=BELT, blouse=.007, slits=(front,), voxel=.0165, coat=dict(flare=.060, least=.170, flutes=6, deepfold=.013))
    A, T, L = D.shape([lo, legs], CUFF - .010, (HEM + .04, 1.45), (.10, .60))
    hem_band(K, lo, "indigo", w=.016, th=.0032, which=lambda c: c[2] < .98)
    # interlaced armour: chest, back, hips, right shoulder, forearms
    weave = ("indigo", "ochre")
    woven(X, T, (1.170, 1.408), (-46, 46), 9, 10, weave, "x", off=.0060, amp=.0024, lit=(1, 4), U0=lambda a: -34 - 14 * math.sin(math.pi * min(1, a * .75 + .12)), U1=lambda a: 34 + 14 * math.sin(math.pi * min(1, a * .75 + .12)))
    woven(K, T, (.730, .985), (40, 82), 9, 5, weave, "x", off=.0060, amp=.0024, mirror=True, U0=lambda a: 45 - 5 * (1 - a), U1=lambda a: 79 + 4 * (1 - a))
    P_ = shoulder_ball(D, [lo], s=-1)
    woven(X, P_, (-14, 80), (-46, 46), 5, 5, weave, "DEF-upper_arm.L", off=.0045, amp=.0022, mirror="R", lit=(2,), U0=lambda a: -46 + 18 * a ** 2, U1=lambda a: 46 - 18 * a ** 2)
    limb_strap(X, A, .130, 90, "DEF-upper_arm.L", w=.022, mat="leather", mirror="R")
    out = 90
    woven(X, A, (L_UP + .050, L_ARM - .092), (out - 64, out + 64), 5, 5, weave, "DEF-forearm.L", off=.0035, amp=.0020, mirror=True, rim=.014)
    for t in (L_UP + .066, L_ARM - .108):
        limb_strap(X, A, t, out, "DEF-forearm.L", w=.016, mat="leather")
    # harness over the shoulders, wooden toggles down the front
    tr = tree_with([lo] + D.skins)
    shoulder_straps(D, X, tr, .094, 1.392, (4, 172), w=.034, mat="leather", art=art_leather)
    for z in (1.136, 1.092, .998, .950):
        bone = "x"
        for s in (1, -1):
            strap(X, [on(T, z, u_at(T, z, k) * s, .0016)[0] for k in (.004, .020, .040)], [T.N(z, u_at(T, z, k) * s) for k in (.004, .020, .040)], .0070, .0030, "cord", bone, 8)
            box(X, on(T, z, u_at(T, z, .046) * s, .0024), (.022, .026, .0036), "leather", bone, .0012, 1)
        p, x, y, n = on(T, z, 0, .0078)
        lathe(X, [(.0028, -.020), (.0052, -.017), (.0062, 0), (.0052, .017), (.0028, .020)], p, x, "leather", bone, 10)
    # little heater feeding the lit threads
    fr = on(T, 1.126, -58, .0060)
    heat_cells(X, fr, "DEF-spine.001")
    e = fr[0] + fr[2] * .034 + fr[3] * .014
    tube(X, [e, e + fr[2] * .020 + fr[3] * .008, on(T, 1.196, -52, .014)[0], on(T, 1.215, -44, .010)[0]], .0034, "rubber", "x", 8, 22)
    # belt
    belt(X, T, BELT, .050, .0050, .0052, mat="leather")
    for u, w, h_, dp, kd in ((24, .058, .072, .030, "soft"), (-24, .058, .072, .030, "soft"), (112, .064, .082, .034, "soft"), (-112, .064, .082, .034, "soft"), (150, .058, .070, .030, "hard")):
        pouch(X, on_belt(T, BELT, u, .012 + dp / 2, -.045), w, h_, dp, PE_, kd)
    fr = on_belt(T, BELT, -84, .012, -.074)
    flask(X, fr, PE_, r=.036, h=.135, mat="gun")
    lamp = on_belt(T, BELT, 60, .022, -.020)
    hand_lamp(X, lamp[0] + lamp[2] * .030, -lamp[2], PE_)
    # rucksack with a blanket roll and the axe
    o = T.P(1.250, 180) + T.N(1.250, 180) * .020
    bx, by, bz = vec(-1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)
    plate(X, Flat((o, bx, by, bz), .8), (-.110, .085), (-.084, .084), 0, .058, "leather", CH_, bev=.0150, step=.024, lip=.006, U0=[(0, -.070), (.2, -.084), (1, -.074)], U1=[(0, .070), (.2, .084), (1, .074)], h=lambda a, b: .010 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_leather)
    plate(X, Flat((o + bz * .058, bx, by, bz), .8), (-.092, -.004), (-.058, .058), 0, .022, "leather", CH_, bev=.0075, step=.022, lip=.004, h=lambda a, b: .006 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_leather)
    for s in (1, -1):
        strap(X, [o + bx * s * .044 + by * .088 + bz * .008, o + bx * s * .044 + by * .088 + bz * .058, o + bx * s * .044 + by * .040 + bz * .0680, o + bx * s * .044 - by * .010 + bz * .0830, o + bx * s * .044 - by * .070 + bz * .0850], [by, unit(by + bz), bz, bz, bz], .019, .0032, "web", CH_, 18, art=art_web)
        box(X, (o + bx * s * .044 + by * .014 + bz * .0800, bx, by, bz), (.027, .023, .0070), "brass", CH_, .0016, 1)
    roll = o - by * .152 + bz * .034
    lathe(X, [(.010, -.146), (.034, -.143), (.041, -.136), (.042, -.060), (.041, .000), (.042, .060), (.041, .136), (.034, .143), (.010, .146)], roll, bx, "ochre", LO_, 24)
    for s in (1, -1):
        for w in (.110, .122):
            lathe(X, [(.0422, -.004), (.0428, -.003), (.0428, .003), (.0422, .004)], roll + bx * s * w, bx, "scarf", LO_, 24, caps=(False, False))
        lathe(X, [(.0432, -.009), (.0446, -.007), (.0446, .007), (.0432, .009)], roll + bx * s * .058, bx, "leather", LO_, 24, caps=(False, False))
    ax = o + bx * .098 + bz * .030 + by * .010
    ice_axe(X, ax, by + bx * .10, bx, CH_, L=.47)
    for k in (.052, -.060):
        c = ax + (by + bx * .10) * k
        ring = [c + bx * math.cos(q) * .0150 + bz * math.sin(q) * .0150 for q in np.linspace(0, 2 * math.pi, 15)]
        strap(X, ring, [unit(p - c) for p in ring], .016, .0026, "leather", CH_, 18, art=art_leather)
    # shins bound crosswise over the trousers, boots with fur tops
    for s in (1, -1):
        surf_strap(X, L, [(.262 + .150 * i / 18, s * (180 + 30 * i)) for i in range(19)], .0016 if s > 0 else .0042, .018, .0028, "leather", "DEF-shin.L", n=44, mirror=True, art=art_leather)
    for z in (.256, .420):
        surf_strap(X, L, [(z, 360 * i / 16) for i in range(17)], .0030, .020, .0034, "leather", "DEF-shin.L", n=30, mirror=True, art=art_leather)
    side = lambda name: (lambda p: "DEF-%s.%s" % (name, "L" if p[0] > 0 else "R"))
    surf_strap(X, L, [(.232, 360 * i / 16) for i in range(17)], .0045, .044, .0060, "pelt", "DEF-shin.L", n=30, mirror=True, art=art_cloth())
    FURS.append((spots_on(L, (.254, .247, .240, .232, .224, .216), np.arange(0, 360, 14), .0100, lambda t, u: vec(0, 0, -1), (.002, 3), 11, True), dict(ln=.030, wide=.0150, bone=side("shin"), lift=.45, droop=.3, seed=11)))
    gloves_on(D, "glove", thick=.0036, swell=.0020)
    cuff = L_ARM - .020
    surf_strap(X, A, [(cuff, 360 * i / 16) for i in range(17)], .0010, .036, .0060, "pelt", "DEF-forearm.L", n=30, mirror=True, art=art_cloth())
    FURS.append((spots_on(A, (cuff - .018, cuff - .010, cuff - .002, cuff + .006), np.arange(0, 360, 20), .0065, lambda t, u: A.P(t + .002, u) - A.P(t - .010, u), (.001, 4), 12, True), dict(ln=.023, wide=.0135, bone=side("forearm"), lift=.50, droop=.1, seed=12)))
    # head: cap and slit goggles
    trapper_cap(D, FURS)
    snow_visor(D)
    # grey half cape, then the fur collar over it, then the scarf
    kit = settle_kit(D)
    X = D.X
    cape = shoulder_cape(D, [lo] + kit, seed=5, clear=.018, tie=.115)
    D.garments.append(D.garments.pop(next(i for i, g in enumerate(D.garments) if g[0] is lo)))
    ruff = mantle(D, X, hole, tree_with([lo, cape] + D.skins), "pelt", (.098, .088, .105), off=.0080, seed=6, wave=.0, waves=0, th=.0080, n=9)
    tree = tree_with([lo, cape] + kit + D.skins, X)
    tails = ((.036, .410, 3), (-.030, .290, 8))
    way = lambda t, u: ruff.P(min(t + .06, 1), u) - ruff.P(min(t, .94), u) if t > .20 else (ruff.P(0, u) - ruff.P(.1, u))
    under = lambda p: p[1] < -.02 and any(min(.4 * x, 1.35 * x) - .015 < p[0] < max(.4 * x, 1.35 * x) + .015 for x, _, _ in tails)
    sp = [q for q in spots_on(ruff, np.linspace(.04, .98, 14), np.arange(-180, 180, 4.0), .0070, way, (.03, 1.6), 13) if not under(q[0])]
    from mathutils.bvhtree import BVHTree
    before = len(X.v), len(X.f)
    scarf(D, X, hole, tree, "scarf", w=.031, th=.0170, tails=tails, fringe="ochre", seed=4, up=.046, stripes=((25, 26, "coat"), (27, 30, "indigo"), (31, 32, "coat"), (35, 36, "ochre"), (37, 40, "indigo"), (41, 42, "ochre")))
    wool = BVHTree.FromPolygons([Vector(v) for v in X.v[before[0]:]], [[q - before[0] for q in f] for f in X.f[before[1]:]])

    def free(p, n, d):                                                    # no fur through the scarf, or between it and the neck
        n, d = unit(n), unit(d)
        tip = p + d * .036 + n * .003
        for q in (p + d * .008, p + d * .016 + n * .007, p + d * .026 + n * .006, tip):
            h = wool.find_nearest(Vector(q), .05)
            if h[0] is not None and (float((q - np.array(h[0])) @ np.array(h[1])) < .002 or h[3] < .003):
                return False
        out = unit(p * vec(1, 1, 0) - hole.o * vec(1, 1, 0))
        return all(wool.ray_cast(Vector(q), Vector(w), .07)[0] is None for q, w in ((tip, n), (tip, out), (p + n * .001, out)))
    sp = [q for q in sp if free(*q)]
    FURS.append((sp, dict(ln=.034, wide=.0165, bone=body_weights(D), lift=.50, droop=.35, seed=13)))
    work_boots(D.B, D.S, D.mats, top=.225)
    return D.done(1.80, hair, more=D.built)


if __name__ == "__main__":
    finish(build_ranger_weave(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
