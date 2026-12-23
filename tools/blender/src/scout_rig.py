# ============================================================================
#  SCOUT RIG - fast armour set: few light plates, pouches and straps, goggles, hood.
# ============================================================================
ID = "scout_rig"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.42, .245, .155), warm=(.38, .105, .070), cool=(.20, .115, .095), age=.30, pores=1.0, hair=(.016, .011, .009), brow=1.0, brow_width=.80, brow_arch=1.0, lips=.55, blush=.6, dirt=.35, hairline=7.9, peak=.4, fill=.3)
IRIS = ((.030, .020, .012), (.150, .085, .040))
SUIT = dict(base=((.058, .062, .050), (.096, .102, .084)), trim=((.030, .032, .030), (.052, .055, .051)), third=((.020, .021, .021), (.036, .038, .038)), band=((.300, .085, .020), (.420, .140, .040)), mark=(.55, .52, .44), thread=(.23, .22, .17), soil=.65, lift=1.7)
HOOD = dict(base=((.150, .112, .070), (.225, .172, .112)), trim=((.095, .068, .042), (.145, .106, .068)), band=((.300, .085, .020), (.420, .140, .040)), thread=(.34, .27, .17), soil=.65, lift=1.35)
BELT, HEM = 1.035, .205


def hair(L, s):
    hair_tied(L, s, (0, 9.0, 2.0), volume=.0035, loose=.04, wisps=0)


def trunk_art(d):
    z, Y = d.z, on_body
    d.paint("trim", np.maximum(np.abs(np.abs(d.x) - .265) - .070, np.maximum(1.02 - z, z - 1.350)), 1.0)       # side panels
    d.stitch(np.maximum(np.abs(z - 1.350), np.abs(np.abs(d.x) - .265) - .070), d.x, pitch=.0052, r=.0005)
    for s in (-1, 1):
        seam(d, np.abs(np.abs(d.x) - .265 - s * .070), z, twin=True)
        seam(d, np.abs(z - 1.405 - .10 * np.abs(d.x)) + 9 * (np.abs(d.x) > .200), d.x)
    zip_(d, .020, z)
    d.stain(.13, Y(1.12), .06, .6)


def leg_art(d):
    z = d.z
    y = lambda h: row_of(d, h)
    for x, tw in ((.140, True), (-.140, False)):
        seam(d, np.abs(d.x - x), z, twin=tw)
    q = np.maximum(np.abs(np.abs(d.x) - .215) - .060, np.abs(z - .62) - .30)              # hard-wearing inside leg
    d.paint("trim", q, 1.0)
    d.stitch(np.abs(q + .0040), z, pitch=.0052, r=.0005)
    q = np.maximum(np.abs(d.x) - .080, np.abs(z - .500) - .125)
    d.raise_(q, .0020, .0014)
    d.paint("rubber", q, 1.0)
    for k in (.0036, .0080):
        d.stitch(np.abs(q + k), d.x + z, pitch=.0052, r=.0005)
    pocket(d, .140, y(.735), .104, .140, pleat=True)
    if d.flip > 0:
        for k in range(3):
            d.paint("accent", d.box(.112 + .015 * k, y(.660), .0080, .030, .35, .001), 1.0)
    d.stain(-.03, y(.60), .05, .6)
    d.stain(.05, y(.34), .07, .8)


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .200), t)
    q = np.maximum(np.abs(t - L_UP - .005) - .075, np.abs(np.abs(d.x) - .115) - .062)
    d.raise_(q, .0020, .0014)
    d.paint("rubber", q, 1.0)
    d.stitch(np.abs(q + .0040), t + d.x, pitch=.0052, r=.0005)
    quilt(d, .015, .0014, None, q + .010)
    if d.flip > 0:
        emblem(d, .040, row_of(d, .115), .0150, "decal", .9)
        for k in range(2):
            d.paint("accent", np.maximum(np.abs(t - .168 - .013 * k) - .0040, np.abs(d.x - .040) - .058), 1.0)


def hood_cloth(d):
    art_cloth(seams=(.0050, .0100), more=lambda d: [d.groove(np.abs(d.x) - .0004, .0012, .0014, .7)] + [d.stitch(np.abs(d.x - k), d.y, pitch=.0048, r=.0005) for k in (-.0045, .0045)])(d)


def build_scout_rig():
    D = Dresser("scout_rig", LOOK, IRIS, {"suit": (SUIT, dict(weave=1.0)), "hood": (HOOD, dict(weave=1.8)), "trim": (dict(base=((.090, .064, .040), (.140, .102, .066)), band=((.300, .085, .020), (.420, .140, .040)), thread=(.36, .28, .17), soil=.5, lift=1.5), dict(weave=1.8)),
                                           "web": (dict(base=((.050, .047, .036), (.084, .079, .062)), thread=(.24, .22, .16), soil=.4), dict(weave=1.9)), "tee": (dict(base=((.030, .032, .032), (.050, .053, .053)), soil=.2), dict(weave=.5))},
                lambda z, t, c: np.abs(c[:, 0]) > .45, armour=True, handles=((.300, .085, .020), (.420, .140, .040)), accent=((.250, .070, .016), (.360, .115, .032)), shade=((.012, .030, .040), (.030, .065, .085)),
                cords=((.150, .110, .062), (.260, .200, .120)),
                cloth=((.070, .019, .0070), (.150, .046, .0160), (.235, .090, .038), (.034, .010, .0050), (.044, .022, .0130)))
    X = D.X
    hole = NeckLine(D.P, vee=.010, wide=30)
    CUFF = L_ARM - .006
    suit = D.wear("suit", "Suit", {"T": trunk_art, "L": leg_art, "R": leg_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, HEM, ease=(.0100, .012, .011), k=.8, crush=1.05, belt=BELT, blouse=.003, tuck=True)
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole, rib=.034), None))
    A, T, L = D.shape(suit, L_ARM - .010, (.93, 1.46), (.10, .90))
    tr = tree_with([suit] + D.skins)
    # harness: two straps, a chest band, a yoke between the shoulder blades
    shoulder_straps(D, X, tr, .088, 1.330, (-4, 184), w=.034, mat="leather", art=art_leather)
    surf_strap(X, T, [(1.212 + .006 * math.cos(rad(a)), a) for a in range(-180, 181, 15)], .0035, .042, .0040, "web", CH_, 56, art=art_web)
    plate(X, T, (1.290, 1.412), (-27, 27), .0085, .0095, "enamel", CH_, bev=.0038, step=.018, lip=.008, T0=[(0, 1.330), (.24, 1.300), (.5, 1.290), (.76, 1.300), (1, 1.330)], T1=[(0, 1.396), (.26, 1.412), (.42, 1.404), (.58, 1.404), (.74, 1.412), (1, 1.396)],
          h=lambda a, b: .006 * (1 - abs(2 * b - 1)) * math.sin(math.pi * min(1, .2 + .75 * a)), art=lambda d: (art_jog(.0085, .0040, .0030, cuts=[[(-1, .10), (-.56, .10), (-.40, -.16), (.40, -.16), (.56, .10), (1, .10)]])(d), emblem(d, 0, .30 * d.t / 2, .0125), d.text("SCOUT", 0, -.44 * d.t / 2, .0110)))
    plate(X, T, (1.258, 1.408), (152, 208), .0075, .0095, "enamel", CH_, bev=.0036, step=.020, lip=.008, T0=[(0, 1.330), (.32, 1.262), (.68, 1.262), (1, 1.330)], T1=[(0, 1.380), (.3, 1.408), (.7, 1.408), (1, 1.380)], art=art_jog(.0085, .0040, .0030, cuts=[[(-.30, 1), (-.22, -1)], [(.30, 1), (.22, -1)]], slots=[(0, .15, .030, .040, 6, 0)]))
    # chest pouches: soft, soft, and a hard case; a radio
    for u, w, h_, dp, kd in ((-50, .058, .082, .030, "soft"), (-19, .056, .082, .028, "soft"), (12, .050, .078, .026, "hard"), (43, .062, .086, .032, "soft")):
        pouch(X, on(T, 1.196, u, .0060 + dp / 2), w, h_, dp, CH_, kd)
    radio(X, on(T, 1.236, 84, .0085), CH_, w=.042, h=.078, d=.022)
    # sling with power cells, right shoulder to left hip
    body = tree_with([suit], X)
    P, N = sling(D, X, body, (-.118, .0, 1.500), (.178, .0, 1.060), .034, off=.0040)
    front = [i for i, (p, n) in enumerate(zip(P, N)) if n[1] < -.55 and 1.24 < p[2] < 1.42]
    if front:
        a, b = front[0] / (len(P) - 1), front[-1] / (len(P) - 1)
        sling_cells(X, P, N, a + (b - a) * .10, a + (b - a) * .46, 4)
    p, x, y, n = on(T, 1.352, 52, .0230)
    spyglass(X, p + y * .052 + x * .004, -y + x * .10, n, CH_)
    for k in (.030, -.022):
        c = p + y * k
        ring = [c + x * math.cos(q) * .0200 + n * (math.sin(q) * .0200) for q in np.linspace(-.6, math.pi + .6, 11)]
        strap(X, ring, [unit(q - c) for q in ring], .012, .0024, "leather", CH_, 14, art=art_leather)
    # slim pack with a rolled blanket and the aerial
    o = T.P(1.250, 180) + T.N(1.250, 180) * .020
    bx, by, bz = vec(-1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)
    plate(X, Flat((o, bx, by, bz), .8), (-.100, .075), (-.074, .074), 0, .044, "leather", CH_, bev=.0125, step=.024, lip=.006, U0=[(0, -.062), (.2, -.074), (1, -.068)], U1=[(0, .062), (.2, .074), (1, .068)], h=lambda a, b: .008 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_leather)
    plate(X, Flat((o + bz * .044, bx, by, bz), .8), (-.088, -.012), (-.054, .054), 0, .018, "leather", CH_, bev=.0065, step=.022, lip=.004, h=lambda a, b: .005 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_leather)
    for s in (1, -1):
        strap(X, [o + bx * s * .040 + by * .078 + bz * .008, o + bx * s * .040 + by * .078 + bz * .044, o + bx * s * .040 + by * .035 + bz * .0520, o + bx * s * .040 - by * .015 + bz * .0640, o + bx * s * .040 - by * .070 + bz * .0660], [by, unit(by + bz), bz, bz, bz], .017, .0030, "web", CH_, 18, art=art_web)
        box(X, (o + bx * s * .040 + by * .010 + bz * .0610, bx, by, bz), (.025, .022, .0068), "dark", CH_, .0016, 1)
    lathe(X, [(.028, -.118), (.032, -.113), (.032, .113), (.028, .118)], o - by * .132 + bz * .024, bx, "hood", LO_, 20)
    for s in (1, -1):
        lathe(X, [(.0335, -.008), (.0342, -.007), (.0342, .007), (.0335, .008)], o - by * .132 + bz * .024 + bx * s * .062, bx, "leather", LO_, 20, caps=(False, False))
    q = o + bx * .066 + by * .050 + bz * .030
    box(X, (q + bx * .010, bx, by, bz), (.022, .054, .026), "dark", CH_, .0040, 2)
    for dx, L_, r in ((.004, .235, .0030), (.015, .110, .0022)):
        a, tip = q + bx * (.004 + dx) + by * .026, vec(-.10, .16, 1)
        tube(X, [a, a + tip * L_ * .35 + vec(0, -.004, 0), a + tip * L_], [(0, r), (.35, r * .72), (1, r * .40)], "gun", CH_, 6, 10)
        lathe(X, [(r * 2.0, -.003), (r * 2.0, .014), (r * 1.3, .019)], a, tip, "gun", CH_, 10)
        lathe(X, [(.0022, -.002), (.0027, .004), (.0010, .007)], a + tip * L_, tip, "light", CH_, 6, wear=False)
    # belt: everything within reach
    belt(X, T, BELT, .044, .0040, .0048, mat="leather")
    for u, w, h_, dp, kd in ((27, .056, .070, .028, "soft"), (-30, .062, .076, .030, "soft"), (54, .050, .064, .026, "hard"), (-128, .066, .082, .034, "soft"), (158, .060, .074, .030, "soft"), (-160, .056, .070, .028, "hard")):
        pouch(X, on_belt(T, BELT, u, .010 + dp / 2, -.044), w, h_, dp, PE_, kd)
    flask(X, on_belt(T, BELT, -92, .010, -.068), PE_, r=.036, h=.135)
    rope_coil(X, on_belt(T, BELT, 112, .010, -.092), PE_, mat="cord")
    lamp = on_belt(T, BELT, -60, .020, -.020)
    hand_lamp(X, lamp[0] + lamp[2] * .030, -lamp[2], PE_)
    # drop pouch strapped to the right thigh, small case on the left arm
    for h_ in (.715, .640):
        surf_strap(X, L, [(h_, 360 * i / 16) for i in range(17)], .0020, .024, .0032, "web", "DEF-thigh.L", n=30, mirror="R", art=art_web)
    pouch(X, on(L, .690, 82, .0060 + .019), .086, .118, .038, "DEF-thigh.L", "soft", mirror="R")
    strap(X, [on(L, h, 84, .004)[0] for h in (.750, .820, .880)] + [T.P(BELT - .02, 88) + T.N(BELT - .02, 88) * .008], [L.N(.75, 84), L.N(.82, 84), L.N(.88, 84), T.N(BELT - .02, 88)], .026, .0032, "web", "x", 16, mirror="R", art=art_web)
    # light plates: knees, shins, left forearm, right shoulder
    pad(X, L, .500, 0, .064, 56, "enamel", "DEF-shin.L", rise=.012, th=.0085)
    limb_strap(X, L, .544, 0, "DEF-shin.L", buckle_at=130)
    limb_strap(X, L, .456, 0, "DEF-shin.L")
    plate(X, L, (.268, .420), (-44, 44), .0030, .0080, "gun", "DEF-shin.L", bev=.0030, step=.020, lip=.007, mirror=True, U0=[(0, -30), (.3, -40), (.8, -44), (1, -32)], U1=[(0, 30), (.3, 40), (.8, 44), (1, 32)], h=lambda a, b: .007 * (1 - abs(2 * b - 1)) ** 1.3, art=art_jog(.0070, .0034, .0028, cuts=[[(-.34, 1), (-.26, -1)], [(.34, 1), (.26, -1)]]))
    limb_strap(X, L, .300, 0, "DEF-shin.L", w=.020, mat="leather")
    limb_strap(X, L, .385, 0, "DEF-shin.L", w=.020, mat="leather")
    out = 90
    plate(X, A, (L_UP + .070, L_ARM - .040), (out - 62, out + 62), .0030, .0080, "enamel", "DEF-forearm.L", bev=.0030, step=.018, lip=.007, U0=[(0, out - 44), (.2, out - 58), (.8, out - 50), (1, out - 38)], U1=[(0, out + 44), (.2, out + 58), (.8, out + 50), (1, out + 38)], h=lambda a, b: .005 * bump(b, .5, .2) * math.sin(math.pi * a),
          art=lambda d: (art_jog(.0078, .0038, .0028, cuts=[[(-1, .50), (-.2, .50), (.05, .30), (1, .30)]])(d), d.text("S-14", 0, .66 * d.t / 2, .0095)))
    fr = on(A, (L_UP + L_ARM) / 2 + .020, out, .0150)
    plate(X, Flat(fr), (-.034, .034), (-.021, .021), 0, .0065, "dark", "DEF-forearm.L", bev=.0022, step=.02, lip=.003, art=lambda d: [d.sink(d.box(0, 0, d.w * .80, d.t * .84, 0, .002), .0010, .0006)] + [d.paint("glow", d.box(-.004 + .004 * (k % 2), d.t * (.32 - .13 * k), d.w * (.44 - .10 * (k % 3)), .0020, 0, .0004), .8) for k in range(6)])
    for t in (L_UP + .092, L_ARM - .062):
        limb_strap(X, A, t, out, "DEF-forearm.L", w=.018, mat="leather", mirror=False)
    for k in range(5):                                                   # the other forearm is bound in leather
        surf_strap(X, A, [(L_UP + .080 + .026 * k + .012 * i / 16, 360 * i / 16) for i in range(17)], .0012, .022, .0026, "leather", "DEF-forearm.L", n=26, mirror="R", art=art_leather)
    P_ = shoulder_ball(D, [suit], s=-1)
    plate(X, P_, (0, 80), (-42, 42), .0010, .0090, "enamel", "DEF-upper_arm.L", bev=.0036, step=.020, lip=.008, mirror="R", back=True, U0=[(0, -20), (.22, -38), (.7, -40), (1, -20)], U1=[(0, 20), (.22, 38), (.7, 40), (1, 20)], h=lambda a, b: .005 * bump(b, .5, .14) * math.sin(math.pi * a),
          art=art_jog(.0090, .0042, .0030, cuts=[[(-1, .05), (-.4, .05), (-.22, -.20), (.22, -.20), (.4, .05), (1, .05)]], stripes=None))
    limb_strap(X, A, .118, 90, "DEF-upper_arm.L", w=.022, mat="web", mirror="R")
    gloves_on(D, "glove", half=True)
    # hood up over a cowl, goggles on
    field_goggles(D)
    D.garments.append(D.garments.pop(next(i for i, g in enumerate(D.garments) if g[0] is suit)))
    mantle(D, X, hole, tree_with([suit] + D.skins, X), "hood", (.100, .125, .150), off=.0070, seed=6, wave=.006, waves=9, th=.0040)
    hood(D, X, "hood", gap=.024, out=-25, tip=.004, wide=(.114, .122, .128), art=hood_cloth, seed=5)
    kit = settle_kit(D)
    shoulder_cape(D, [suit] + kit, seed=3, clear=.020, tie=.058)
    work_boots(D.B, D.S, D.mats, top=.216)
    return D.done(1.76, hair, more=D.built)


if __name__ == "__main__":
    finish(build_scout_rig(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
