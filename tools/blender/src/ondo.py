# ============================================================================
#  ONDO - ground quartermaster: counts everything twice, armoured vest, no jokes.
# ============================================================================
ID = "ondo"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.135, .064, .038), warm=(.24, .060, .040), cool=(.070, .034, .034), lip=(.20, .072, .062), age=.52, pores=1.1, hair=(.0105, .0085, .0075), brow=.80, brow_width=.62, brow_arch=1.1, lips=.75, blush=.7, hairline=7.6, peak=.2, veins=.1, shine=.6)
IRIS = ((.020, .011, .006), (.095, .048, .022))
FATIGUE = dict(base=((.078, .082, .036), (.118, .122, .058)), trim=((.050, .054, .024), (.074, .078, .036)), band=((.62, .33, .015), (.74, .43, .030)), third=((.050, .050, .044), (.072, .072, .064)), mark=(.52, .52, .44), thread=(.19, .19, .12), soil=.55, lift=1.5)
VEST = dict(base=((.040, .042, .030), (.064, .066, .048)), trim=((.024, .025, .020), (.040, .042, .034)), band=((.62, .33, .015), (.74, .43, .030)), third=((.090, .086, .060), (.125, .120, .086)), mark=(.55, .55, .48), thread=(.15, .15, .11), soil=.50, lift=1.7)
CUFF, HEM, BELT = .225, .205, 1.030


def hair(L, s):
    hair_crop(L, s, .0060, gap=.0066, top=1.2, curl=.35, stand=.6, only=lambda c: not SIDES(c))
    ringlets(L, s, ((.0074, .003, .008), (.0062, .008, .014), (.0068, .013, .020)), 57, wide=.0040, turns=1.15, core=.008)      # small springy curls, layer on layer


def shirt_art(d):
    z, Y = d.z, on_body
    d.raise_(np.maximum(np.abs(d.x) - .017, .97 - z), .0016, .0010)
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), z, twin=True)
    y = 1.425 - .05 * np.clip(np.abs(d.x), 0, .2)
    seam(d, np.abs(z - y), d.x, twin=True)
    for x, h, w, u in ((-.22, 1.02, .03, .8), (.20, .98, .035, .7)):
        d.stain(x, Y(h), w, u)


def leg_art(d):
    z = d.z
    for x, tw in ((.140, True), (-.140, True)):
        seam(d, np.abs(d.x - x), z, twin=tw)
    q = np.maximum(np.abs(d.x) - .078 - .012 * np.cos((z - .49) * 20), np.abs(z - .490) - .105)
    d.raise_(q, .0024, .0016)
    d.paint("trim", q, 1.0)
    for k in (.0036, .0080):
        d.stitch(np.abs(q + k), d.x + z, pitch=.0052, r=.0005)
    d.stitch(np.abs(((d.x + z) / .030) % 1 - .5) * .030 + 9 * (q > -.014), d.x - z, pitch=.0060, r=.0005, pucker=.0012)      # quilted knees
    d.stitch(np.abs(((d.x - z) / .030) % 1 - .5) * .030 + 9 * (q > -.014), d.x + z, pitch=.0060, r=.0005, pucker=.0012)
    y = lambda h: h - CUT["LZ"] - CUT["LH"] / 2
    q = np.abs(z - .885 + .55 * (d.x - .02)) + 9 * (np.abs(d.x - .055) > .060)
    d.groove(q - .0006, .0014, .0016, .8)
    d.stain(-.03, y(.60), .045, .8)
    d.stain(.05, y(.33), .05, .9)


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .200), t)
    seam(d, np.abs(t - .010), d.x, twin=True)
    if d.flip < 0:                                                       # stores badge
        b = np.maximum(np.abs(d.x - .040) - .024, np.abs(t - .112) - .024)
        d.raise_(b, .0015, .0010)
        d.paint("trim", b, 1.0)
        d.stitch(np.abs(b + .0018), d.x + t, pitch=.0040, r=.0004)
        for i in range(3):                                               # stacked crates
            q = np.maximum(np.abs(d.x - .040 - (0, -.009, .009)[i]) - .0075, np.abs(t - (.104, .121, .121)[i]) - .0072)
            d.paint("decal", np.abs(q + .001) - .0008)


def vest_art(d):
    z, Y = d.z, on_body
    for k in range(9):                                                   # rows of carrying webbing, sewn every four centimetres
        h = 1.105 + .030 * k
        q = np.maximum(np.abs(z - h) - .0095, 1.075 - z)
        d.raise_(q, .0016, .0009)
        d.paint("rubber", q, 1.0)
        d.stitch(np.abs(((d.x / .038) % 1) - .5) * .038 + 9 * (q > 0), z, pitch=.0030, r=.0007, pucker=.0014)
    for q in (np.abs(z - 1.392), np.abs(z - 1.081)):
        seam(d, q, d.x, twin=True)
    for s in (-1, 1):
        for x in (.215,):                                                # side straps
            d.raise_(np.maximum(np.abs(d.x - s * .265) - .052, np.abs(np.abs(z - 1.20) - .055) - .020), .0030, .0014)


def back_patch(d):
    d.stitch(np.abs(d.rim - .0035), d.x + d.y, pitch=.0045, r=.0005)
    d.text("STORES", 0, 0, .021, name="rubber", v=1.0)


def build_ondo():
    D = Dresser("ondo", LOOK, IRIS, {"shirt": (FATIGUE, {}), "vest": (VEST, dict(weave=1.6)), "tee": (dict(base=((.050, .050, .044), (.074, .074, .066)), soil=.1), dict(weave=.5)), "haz": (dict(base=((.62, .33, .015), (.74, .43, .030)), trim=((.018, .018, .018), (.034, .034, .032)), mark=(.03, .03, .03), third=((.02, .02, .02), (.035, .035, .035)), thread=(.40, .24, .03), soil=.35, lift=1.15), dict(weave=.8))},
                lambda z, t, c: (z == 1) & (t > CUFF - .06) | (np.abs(c[:, 0]) > .45), glow=(.75, .30, .02), paint=((.150, .155, .080), (.105, .110, .058)))
    X = D.X
    B = "DEF-spine.003"
    hole = NeckLine(D.P, vee=.040, wide=30)
    lo = D.wear("shirt", "Fatigues", {"T": shirt_art, "L": leg_art, "R": leg_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, HEM, k=1.0, crush=1.2, blouse=.004, belt=BELT, tuck=True)
    A, T0 = D.shape(lo, CUFF + .010)
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole), None))
    fold_collar(X, hole, lo, "shirt")
    rolled_cuff(X, A, CUFF, "shirt")
    belt(X, T0, BELT, .046, .0040, .0050)
    # the vest
    deep = NeckLine(D.P, side=.098, back=.086, front=.092, vee=.050, wide=46)
    v = D.wear("vest", "Vest", {"T": vest_art}, deep, None, None, ease=(.030, .02, .02), k=.25, crush=.35, belt=1.18, blouse=0, snugto=.156, waist=1.072, tight=((1.2, .3),))
    _, T = D.shape(v, CUFF)
    hem_band(X, v, "vest", w=.014, th=.0032)
    for s_ in (0, 180):                          # hard plates in their covers
        plate(X, T, (1.255, 1.415) if s_ == 0 else (1.225, 1.400), (s_ - 38, s_ + 38), .0008, .0130, "enamel", B, bev=.0060, step=.020, lip=.006,
              U0=[(0, s_ - 38), (.62, s_ - 38), (1, s_ - 22)], U1=[(0, s_ + 38), (.62, s_ + 38), (1, s_ + 22)], art=art_hull(line=.010, trim=0, bolts=.0032))
    fr = up_frame(T.P(1.330, 180) + T.N(1.330, 180) * .0142, T.N(1.330, 180))
    plate(X, Flat(fr, 1.0), (-.020, .020), (-.072, .072), 0, .0016, "haz", B, bev=.0006, step=.03, lip=.002, art=back_patch)
    fr = up_frame(T.P(1.385, -14) + T.N(1.385, -14) * .0142, T.N(1.385, -14))
    plate(X, Flat(fr, .6), (-.0110, .0110), (-.034, .034), 0, .0018, "vest", B, bev=.0006, step=.03, lip=.002, art=lambda d: [d.stitch(np.abs(d.rim - .0022), d.x + d.y, pitch=.0040, r=.0004), d.text("ONDO", 0, 0, .0125)])
    for k, (u, w, h, dp) in enumerate(((-31, .070, .108, .034), (-10, .070, .108, .034), (11, .070, .108, .034), (33, .078, .098, .042))):      # pouches across the belly
        r = up_frame(T.P(1.160, u) + T.N(1.160, u) * (.004 + dp / 2), T.N(1.160, u))
        pouch(X, r, w, h, dp, "DEF-spine.001")
    for u, dp in ((-68, .040), (70, .038), (118, .034), (-120, .036)):
        pouch(X, up_frame(T.P(1.155, u) + T.N(1.155, u) * (.004 + dp / 2), T.N(1.155, u)), .076, .104, dp, "DEF-spine.001")
    # radio on the shoulder, pens and torch on the chest
    radio(X, up_frame(T.P(1.300, 47) + T.N(1.300, 47) * .010, T.N(1.300, 47)), B, w=.046, h=.080)
    q = up_frame(T.P(1.345, -44) + T.N(1.345, -44) * .016, T.N(1.345, -44))
    hand_lamp(X, q[0] + q[2] * .045, -q[2], B, .110, .0115)
    strap(X, [q[0] + q[1] * k * .017 + q[3] * (.012 if k == 0 else -.012) for k in (-1, 0, 1)], [unit(q[1] * k + q[3] * .5) for k in (-1, 0, 1)], .018, .0026, "vest", B, 10)
    # scanner on the belt, hazard band on the arm, fingerless gloves
    scanner(X, on_belt(T0, BELT, -74, .012, -.052), "DEF-spine")
    pouch(X, on_belt(T0, BELT, 78, .028, -.050), .074, .100, .036, "DEF-spine")
    def hazard(d):
        art_cloth(seams=(.0040,))(d)
        s_ = np.abs(((d.x + d.y) / .030) % 1 - .5) * .030 - .0075
        d.paint("rubber", np.maximum(s_ * .7, .0065 - d.rim), 1.0)
    plate(X, A, (.118, .168), (-180, 180), .0010, .0034, "haz", "x", bev=.0014, step=.014, lip=.004, back=True, art=hazard)
    gloves_on(D, "glove", half=True, thick=.0024)
    work_boots(D.B, D.S, D.mats)
    return D.done(1.72, hair)


if __name__ == "__main__":
    finish(build_ondo(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
