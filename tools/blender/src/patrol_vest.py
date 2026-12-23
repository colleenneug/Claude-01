# ============================================================================
#  PATROL VEST - light armour set: padded tactical vest, cloth sleeves, open helmet.
# ============================================================================
ID = "patrol_vest"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.50, .300, .205), warm=(.42, .115, .080), cool=(.23, .135, .125), age=.34, pores=1.0, hair=(.022, .015, .011), brow=1.0, brow_width=.85, brow_arch=.8, lips=.45, blush=.65, hairline=8.0, peak=.5)
IRIS = ((.035, .070, .085), (.14, .23, .26))
FATIGUES = dict(base=((.052, .062, .072), (.088, .102, .114)), trim=((.030, .036, .043), (.052, .060, .070)), third=((.022, .025, .029), (.040, .045, .051)), band=((.022, .070, .140), (.040, .105, .190)), mark=(.55, .53, .47), thread=(.17, .19, .20), soil=.60, lift=1.7)
VEST = dict(base=((.034, .040, .046), (.060, .069, .078)), trim=((.056, .060, .062), (.088, .094, .096)), third=((.016, .017, .019), (.030, .032, .035)), band=((.022, .070, .140), (.040, .105, .190)), mark=(.58, .56, .50), thread=(.20, .21, .21), soil=.55, lift=1.8)
BELT, HEM = 1.035, .205


def hair(L, s):
    hair_crop(L, s, ln=.013, gap=.0052, curl=.35, stand=.7)


def trunk_art(d):
    z = d.z
    d.paint("trim", z - BELT, 1.0)                                       # darker trousers
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), z, twin=True)
        seam(d, np.abs(z - 1.42 - .05 * np.abs(d.x)) + 9 * (np.abs(d.x) > .22), d.x)


def leg_art(d):
    z = d.z
    y = lambda h: row_of(d, h)
    d.paint("trim", d.x * 0 - 1, 1.0)
    for x, tw in ((.140, True), (-.140, False)):
        seam(d, np.abs(d.x - x), z, twin=tw)
    q = np.maximum(np.abs(d.x) - .078, np.abs(z - .500) - .125)          # doubled knee
    d.raise_(q, .0020, .0014)
    d.paint("rubber", q, 1.0)
    for k in (.0036, .0080):
        d.stitch(np.abs(q + k), d.x + z, pitch=.0052, r=.0005)
    pocket(d, .140, y(.735), .112, .150, pleat=True)
    if d.flip > 0:
        b = d.box(.140, y(.690), .052, .017, 0, .002)
        d.paint("accent", b, 1.0)
        upright(d, lambda s: d.text("CR-07", s * .140, y(.690), .0095))
    d.stain(-.03, y(.63), .05, .5)
    d.stain(.06, y(.36), .06, .6)


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .200), t)
    seam(d, np.abs(t - .010), d.x, twin=True)
    for k in range(2):
        d.paint("accent", np.maximum(np.abs(t - .150 - .016 * k) - .0046, np.abs(d.x - .040) - .060), 1.0)
    q = np.maximum(np.abs(t - (L_ARM - .050)) - .013, np.abs(d.x - .02) - .062)                        # cuff tab
    d.raise_(q, .0020, .0012)
    d.stitch(np.abs(q + .0036), d.x + t, pitch=.0046, r=.0004)
    if True:                                                             # ribs over the elbow
        quilt(d, .016, .0016, None, np.maximum(np.abs(t - L_UP) - .046, np.abs(np.abs(d.x) - .115) - .060))


def vest_art(d):
    z = d.z
    side = np.abs(np.abs(d.x) - .265)
    quilt(d, .026, .0030, None, side - .088)
    front, back = np.abs(d.x) - .155, .375 - np.abs(d.x)
    molle(d, 1.085, 3, np.maximum(front, z - 1.170))
    molle(d, 1.095, 4, np.maximum(back, np.abs(d.x) * 0 - 1))
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .172), z, twin=True)
        seam(d, np.abs(d.x - s * .358), z, twin=True)
        for h in (1.115, 1.180):                                         # side adjusters
            q = np.maximum(np.abs(z - h) - .0130, side - .070)
            d.raise_(q, .0026, .0012)
            d.paint("trim", q, 1.0)
            d.stitch(np.abs(np.abs(z - h) - .0100) + 9 * (side > .068), d.x, pitch=.0044, r=.0004)
    d.stain(.12, row_of(d, 1.14), .05, .5)


def build_patrol_vest():
    D = Dresser("patrol_vest", LOOK, IRIS, {"suit": (FATIGUES, dict(weave=1.0)), "vest": (VEST, dict(weave=1.5)), "web": (dict(base=((.040, .044, .046), (.070, .076, .078)), thread=(.20, .21, .21), soil=.4), dict(weave=1.9)),
                                             "tee": (dict(base=((.034, .038, .043), (.056, .062, .070)), soil=.2), dict(weave=.5))},
                lambda z, t, c: np.abs(c[:, 0]) > .45, armour=True, handles=((.030, .085, .160), (.050, .130, .220)))
    X = D.X
    hole = NeckLine(D.P, vee=.022, wide=34)
    CUFF = L_ARM - .006
    suit = D.wear("suit", "Fatigues", {"T": trunk_art, "L": leg_art, "R": leg_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, HEM, ease=(.009, .013, .014), k=1.0, crush=1.15, belt=BELT, blouse=.004, tuck=True)
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole, rib=.030), None))
    A, T0, L = D.shape(suit, L_ARM - .010, (.93, 1.46), (.10, .90))
    wide = NeckLine(D.P, side=.092, back=.080, front=.096, vee=.018, wide=40)
    vest = D.wear("vest", "Vest", {"T": vest_art}, wide, None, None, ease=(.023, .02, .02), k=.20, crush=.30, belt=1.18, blouse=0, snugto=.158, waist=1.066, tight=((1.2, .3),))
    _, T = D.shape([suit, vest], .3, (.94, 1.46))
    hem_band(X, vest, "web", w=.014, th=.0030)
    fold_collar(X, hole, suit, "suit", stand=.028, fall=.030)
    tr = tree_with([suit, vest] + D.skins)
    # light plates
    plate(X, T, (1.180, 1.424), (-47, 47), .0010, .0130, "enamel", CH_, bev=.0044, step=.022, lip=.010, T0=[(0, 1.232), (.16, 1.206), (.34, 1.180), (.66, 1.180), (.84, 1.206), (1, 1.232)], T1=[(0, 1.378), (.12, 1.420), (.32, 1.424), (.40, 1.410), (.60, 1.410), (.68, 1.424), (.88, 1.420), (1, 1.378)],
          U0=[(0, -40), (.30, -48), (.66, -48), (.80, -40), (1, -36)], U1=[(0, 40), (.30, 48), (.66, 48), (.80, 40), (1, 36)], h=lambda a, b: .009 * (1 - abs(2 * b - 1)) ** 1.4 * math.sin(math.pi * min(1, .25 + .7 * a)) + .003 * math.sin(math.pi * a),
          art=lambda d: (art_jog(.0110, .0048, .0036, cuts=[[(-1, -.30), (-.52, -.30), (-.36, -.10), (.36, -.10), (.52, -.30), (1, -.30)], [(-.36, -.10), (-.30, 1)], [(.36, -.10), (.30, 1)]], slots=[(-.66, .12, .026, .020, 4, 0), (.66, .12, .026, .020, 4, 0)])(d),
                         d.text("PATROL", 0, -.42 * d.t / 2, .0170), emblem(d, 0, .42 * d.t / 2, .0165),
                         d.stripes(np.maximum(d.box(0, -.76 * d.t / 2, .34 * d.w, .0075), .012 - d.rim), .0085, "accent")))
    plate(X, T, (1.175, 1.425), (136, 224), .0010, .0120, "enamel", CH_, bev=.0042, step=.026, lip=.010, T0=[(0, 1.205), (.3, 1.175), (.7, 1.175), (1, 1.205)], T1=[(0, 1.380), (.25, 1.425), (.75, 1.425), (1, 1.380)], U0=[(0, 150), (.3, 137), (1, 148)], U1=[(0, 210), (.3, 223), (1, 212)],
          h=lambda a, b: .005 * math.sin(math.pi * a) * math.sin(math.pi * b), art=lambda d: (art_jog(.0110, .0048, .0036, cuts=[[(-1, .1), (-.5, .1), (-.35, .3), (.35, .3), (.5, .1), (1, .1)]], slots=[(0, -.55, .060, .022, 6, 0)])(d), d.text("PATROL", 0, 0, .0200)))
    shoulder_straps(D, X, tr, .100, 1.390, (4, 172))
    # chest: work light, radio with its lead, tag
    p, x, y, n = on(T, 1.386, -39, .0135)
    box(X, (p + n * .004, x, y, n), (.026, .046, .014), "dark", CH_, .0028, 1)
    lathe(X, [(.0095, 0), (.0115, .002), (.0115, .013), (.0098, .0145), (.0092, .0120)], p + n * .009 + y * .006, n, "gun", CH_, 18)
    lathe(X, [(.0092, .0118), (.0050, .0128), (.0004, .0130)], p + n * .009 + y * .006, n, "light", CH_, 16, wear=False)
    fr = on(T, 1.350, 42, .0270)
    radio(X, fr, CH_, w=.046, h=.082, d=.024)
    q = fr[0] + fr[2] * .040
    tube(X, [q, q + vec(.012, -.006, .030), T.P(1.45, 40) + T.N(1.45, 40) * .012, hole.at(.020, hole.bare(.020, 62) + .012, 62), hole.at(.060, hole.bare(.060, 74) + .007, 74), hole.at(.105, hole.bare(.105, 84) + .006, 84), vec(.086, .000, 1.690)], .0026, "rubber", "x", 7, 34, ribs=0)
    # pouches on the webbing
    for u, w, h_, dp, kd in ((-25, .062, .088, .028, "hard"), (0, .062, .088, .028, "hard"), (25, .062, .088, .028, "hard"), (68, .072, .084, .032, "soft"), (-70, .078, .092, .036, "soft"), (112, .060, .070, .030, "soft")):
        pouch(X, on(T, 1.128, u, .003 + dp / 2), w, h_, dp, LO_, kd)
    # small field pack
    o = T.P(1.300, 180) + T.N(1.300, 180) * .013
    bx, by, bz = vec(-1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)
    plate(X, Flat((o, bx, by, bz), .8), (-.085, .090), (-.088, .088), 0, .056, "leather", CH_, bev=.0140, step=.024, lip=.006, U0=[(0, -.078), (.2, -.088), (1, -.080)], U1=[(0, .078), (.2, .088), (1, .080)], h=lambda a, b: .008 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_leather)
    plate(X, Flat((o + bz * .0555, bx, by, bz), .8), (-.074, .000), (-.066, .066), 0, .020, "leather", CH_, bev=.0070, step=.022, lip=.004, h=lambda a, b: .005 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_leather)
    for s in (1, -1):
        strap(X, [o + bx * s * .046 + by * .092 + bz * .010, o + bx * s * .046 + by * .092 + bz * .056, o + bx * s * .046 + by * .050 + bz * .0640, o + bx * s * .046 - by * .004 + bz * .078, o + bx * s * .046 - by * .060 + bz * .0800], [by, unit(by + bz), bz, bz, bz], .020, .0032, "web", CH_, 18, art=art_web)
        box(X, (o + bx * s * .046 + by * .022 + bz * .0720, bx, by, bz), (.028, .024, .0070), "dark", CH_, .0016, 1)
    lathe(X, [(.034, -.115), (.038, -.110), (.038, .110), (.034, .115)], o - by * .118 + bz * .030, bx, "leather", LO_, 18)                    # rolled ground sheet
    for s in (1, -1):
        lathe(X, [(.0395, -.008), (.0400, -.007), (.0400, .007), (.0395, .008)], o - by * .118 + bz * .030 + bx * s * .060, bx, "web", LO_, 18, caps=(False, False))
    # belt, holster, pads
    belt(X, T0, BELT, .046, .0040, .0050, mat="leather")
    for u, w, h_, dp in ((58, .060, .078, .030), (-128, .064, .080, .032), (140, .070, .076, .032)):
        pouch(X, on_belt(T0, BELT, u, .010 + dp / 2, -.045), w, h_, dp, PE_)
    flask(X, on_belt(T0, BELT, -88, .010, -.070), PE_)
    lamp = on_belt(T0, BELT, -56, .020, -.022)
    hand_lamp(X, lamp[0] + lamp[2] * .030, -lamp[2], PE_)
    pad(X, L, .500, 0, .070, 62, "enamel", "DEF-shin.L", rise=.014)
    limb_strap(X, L, .548, 0, "DEF-shin.L", buckle_at=130)
    limb_strap(X, L, .452, 0, "DEF-shin.L")
    eu = 180 if A.N(L_UP, 180)[1] > A.N(L_UP, 0)[1] else 0
    pad(X, A, L_UP + .012, eu, .052, 62, "enamel", "DEF-forearm.L", rise=.011, th=.0080)
    # shoulder caps: one light shell each
    for side in ("R",):
        P_ = shoulder_ball(D, [suit], s=-1)
        plate(X, P_, (-12, 88), (-52, 52), .0010, .0100, "enamel", "DEF-upper_arm.L", bev=.0040, step=.022, lip=.010, mirror=side, back=True, U0=[(0, -34), (.12, -46), (.6, -50), (1, -30)], U1=[(0, 34), (.12, 46), (.6, 50), (1, 30)], h=lambda a, b: .006 * bump(b, .5, .12) * math.sin(math.pi * a),
              art=lambda d: (art_jog(.0110, .0050, .0036, cuts=[[(-1, -.25), (-.5, -.25), (-.34, -.05), (.34, -.05), (.5, -.25), (1, -.25)]])(d), d.text("07", 0, .30 * d.t / 2, .0240, 0) if side else None))
        plate(X, P_, (-40, -2), (-46, 46), -.0040, .0075, "gun", "DEF-upper_arm.L", bev=.0028, step=.024, lip=.008, mirror=side, back=True, U0=[(0, -28), (.4, -42), (1, -48)], U1=[(0, 28), (.4, 42), (1, 48)], art=art_jog(.0070, .0034, .0026))
    gloves_on(D, "glove", half=True)
    open_helmet(D)
    kit = settle_kit(D)
    shoulder_cape(D, [suit, vest] + kit, seed=3)
    work_boots(D.B, D.S, D.mats)
    return D.done(1.80, hair, more=D.built)


if __name__ == "__main__":
    finish(build_patrol_vest(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
