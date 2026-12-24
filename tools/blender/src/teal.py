# ============================================================================
#  TEAL - dispatch: rumpled work shirt, headset, two pass cards, no sleep.
# ============================================================================
ID = "teal"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.52, .315, .205), age=.30, pores=1.0, hair=(.0125, .0105, .0100), brow=.85, brow_width=.90, brow_arch=.5, lips=.5, stubble=.22, blush=.9)
IRIS = ((.022, .012, .007), (.110, .058, .027))
SHIRT = dict(base=((.022, .150, .160), (.040, .215, .222)), trim=((.014, .092, .100), (.024, .125, .134)), third=((.060, .054, .048), (.092, .083, .073)), band=((.60, .36, .06), (.72, .46, .10)), mark=(.66, .67, .64),
             thread=(.10, .30, .31), soil=.40, oil=(.105, .050, .018), lift=1.40)
TEE = dict(base=((.42, .42, .40), (.52, .52, .50)), soil=.08, lift=1.2)
CUFF, HEM = .222, .205


def hair(L, s):
    hair_short(L, s, top=.080, side=.036, part=-1.0, sweep=.8, volume=.017, mess=.42, fringe=.75, curl=.55, lift=.6, seed=8)


def trunk_art(d):
    z, Y = d.z, on_body
    low = z - 1.045                                                      # shirt above the belt, trousers below
    d.paint("rubber", low, 1.0)
    up = 1.05 - z
    q = np.maximum(np.abs(d.x) - .0165, up)                              # button placket
    d.raise_(q, .0016, .0010)
    for s in (-1, 1):
        d.stitch(np.abs(d.x - s * .0125) + 9 * (up > 0), z, pitch=.0046, r=.0005)
    for k in range(5):
        d.bolt(0, Y(1.085 + .072 * k), .0046)
    yoke = 1.432 - .05 * np.clip(np.abs(d.x), 0, .2)
    seam(d, np.abs(z - yoke), d.x, twin=True)
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265) + 9 * (up > 0), z, twin=True)
    pocket(d, .098, Y(1.330), .104, .118)
    pocket(d, -.098, Y(1.330), .104, .118, pleat=True)
    b = d.box(-.110, Y(1.411), .092, .020, 0, .002)
    d.raise_(b, .0015, .0009)
    d.paint("trim", b, 1.0)
    d.stitch(np.abs(b + .0017), d.x + d.y, pitch=.0040, r=.0004)
    d.text("DISPATCH", -.110, Y(1.411), .0100)
    d.groove(np.maximum(np.abs(d.x - .010) - .0010, np.maximum(.93 - z, z - 1.02)), .0010, .0012, .7)      # trouser fly
    for x in (-.53, .53):                                                # box pleat down the back
        d.groove(np.maximum(np.abs(np.abs(d.x - x) - .018), np.maximum(z - 1.40, up)), .0010, .0016, .6)
    for x, h, r in ((-.085, 1.190, .040), (-.052, 1.140, .022), (-.112, 1.128, .013), (.105, 1.175, .018)):  # coffee: ring, splash, drips
        d.stain(x, Y(h), r, .95)
        a_ = np.arctan2(d.y - Y(h), d.x - x)
        d.paint("stain", np.hypot(d.x - x, d.y - Y(h)) - r * (.93 + .16 * np.sin(a_ * 2 + x * 90) + .08 * np.sin(a_ * 5 + h * 50)), .72)
    r = np.hypot(d.x + .045, d.y - Y(1.215))
    d.paint("stain", np.abs(r - .034) - .0022 * (1 + .5 * np.sin(np.arctan2(d.y, d.x) * 3)), .9)


def leg_art(d):
    z = d.z
    d.paint("rubber", d.rim * 0 - 1, 1.0)
    for x, tw in ((.140, True), (-.140, True)):
        seam(d, np.abs(d.x - x), z, twin=tw)
    q = np.abs(z - .905 + .75 * (d.x - .10)) + 9 * (np.abs(d.x - .095) > .042)
    d.groove(q - .0004, .0012, .0016, .8)
    d.stitch(np.abs(q - .006), d.x, pitch=.0050, r=.0005)
    y = lambda h: h - CUT["LZ"] - CUT["LH"] / 2
    pocket(d, .245, y(.850), .104, .124, flap=False)
    d.raise_(np.maximum(np.abs(np.abs(d.x) - .0) - .0014, np.abs(z - .60) - .30), .0007, .0012)            # pressed crease, half gone


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .200), t)
    seam(d, np.abs(t - .012), d.x, twin=True)
    if d.flip > 0:
        b = np.maximum(np.abs(d.x - .040) - .024, np.abs(t - .120) - .019)
        d.raise_(b, .0015, .0010)
        d.paint("trim", b, 1.0)
        for k in range(3):                                               # routes in, routes out
            d.paint("accent", np.maximum(np.abs(t - .120 - (k - 1) * .0095) - .0016, np.abs(d.x - .040 - .003 * (k - 1)) - .015))
        d.stitch(np.abs(b + .0018), d.x + t, pitch=.0040, r=.0004)


def pass_card(D, T, z, u, col, bone="DEF-spine.003", turn=0.0):
    """Plastic pass in a clear sleeve, hanging against the chest."""
    fr = up_frame(T.P(z, u) + T.N(z, u) * .0075, T.N(z, u))
    x, y = fr[1] * math.cos(turn) + fr[2] * math.sin(turn), fr[2] * math.cos(turn) - fr[1] * math.sin(turn)

    def art(d):
        d.paint(col, np.maximum(d.rim * 0 - 1, d.t * .24 - d.y), 1.0)
        f = d.box(-d.w * .22, -d.t * .06, d.w * .36, d.t * .36, 0, .001)
        d.paint("rubber", f, .45)
        d.paint("rubber", np.hypot(d.x + d.w * .22, d.y + d.t * .02) - d.w * .085, .8)
        d.paint("rubber", np.maximum(np.hypot(d.x + d.w * .22, d.y + d.t * .25) - d.w * .15, f), .8)
        for k in range(4):
            d.paint("rubber", d.box(d.w * .22, d.t * (.08 - .085 * k), d.w * (.36 - .06 * (k % 2)), .0018, 0, .0004), .7)
        d.paint("rubber", np.maximum(np.abs(((d.x / .0032) % 1) - .5) * .0032 - .0009, d.box(0, -d.t * .36, d.w * .80, d.t * .12)), .8)
    plate(D.X, Flat((fr[0], x, y, fr[3])), (-.043, .043), (-.027, .027), 0, .0022, "card", bone, bev=.0006, step=.03, lip=.002, back=True, art=art)
    box(D.X, (fr[0] + y * .0465 + fr[3] * .001, x, y, fr[3]), (.018, .010, .0044), "steel", bone, .0010, 1)
    return fr[0] + y * .052


def build_teal():
    D = Dresser("teal", LOOK, IRIS, {"shirt": (SHIRT, {}), "tee": (TEE, dict(weave=.5)), "card": (dict(base=((.62, .63, .62), (.72, .73, .72)), third=((.03, .03, .035), (.05, .05, .055)), band=((.62, .16, .03), (.72, .22, .05)), trim=((.02, .22, .24), (.03, .30, .32)), soil=.1), dict(weave=.1, shine=.35))},
                lambda z, t, c: (z == 1) & (t > CUFF - .06) | (np.abs(c[:, 0]) > .45), glow=(.10, .62, .66), hide=((.030, .020, .014), (.058, .038, .024), (.17, .110, .070), (.30, .20, .12), (.014, .009, .006)),
                cords=((.020, .021, .024), (.050, .052, .058)))
    X = D.X
    hole = NeckLine(D.P, vee=.058, wide=30)
    lo = D.wear("shirt", "Shirt", {"T": trunk_art, "L": leg_art, "R": leg_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, HEM, ease=(.013, .012, .013), k=1.0, crush=1.25, blouse=.010, tuck=True)
    A, T = D.shape(lo, CUFF + .010)
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole), None))
    fold_collar(X, hole, lo, "shirt", stand=.030, fall=.044, spread=.55, point=.022, gap=9)
    rolled_cuff(X, A, CUFF, "shirt", wide=.044, layers=3)
    belt(X, T, 1.045, .036, .0040, .0044)
    # lanyard with two passes
    B = "DEF-spine.003"
    top = pass_card(D, T, 1.205, 5, "trim", turn=.06)
    for sg in (1, -1):
        zu = [(z, sg * u_at(T, z, x)) for z, x in ((1.268, .011), (1.300, .020), (1.340, .032), (1.380, .044), (1.420, .056), (1.446, .064), (1.460, .068))]
        P_, N_ = [top] + [T.P(z, u) + T.N(z, u) * .0045 for z, u in zu], [T.N(z, u) for z, u in [(1.25, 5)] + zu]
        v = unit(P_[-1] - P_[-3])                                        # and away under the collar
        for k, q in ((.020, .002), (.042, .008)):
            P_.append(P_[-1] * 0 + T.P(1.460, sg * u_at(T, 1.460, .068)) + T.N(1.460, sg * 30) * .003 + v * k + vec(sg * q * .5, q, 0))
            N_.append(N_[-1])
        strap(X, P_, N_, .0125, .0018, "cord", B, 34)
    two = pass_card(D, T, 1.180, -8, "accent", turn=-.16)
    strap(X, [two, two * .5 + top * .5 + vec(0, -.0025, .002), top + vec(0, -.002, .003)], [T.N(1.235, -7), T.N(1.24, -2), T.N(1.25, 4)], .0100, .0016, "cord", B, 8)
    # headset, glasses, slate in the hand
    headset(D, True, 1)
    spectacles(D, w=.0250, h=.0200, mat="dark", thick=.0016, round_=3.0)
    tablet(X, D.grip(1, .195, .022), "DEF-hand.L", .150, .215)
    work_boots(D.B, D.S, D.mats, top=.205)
    for k, m in ((0, "steel"), (1, "accentp"), (2, "dark")):
        pen(X, T.P(1.388, 26 + 4 * k) + T.N(1.388, 26 + 4 * k) * .0032, vec(0, .10, 1), B, m)
    fr = on_belt(T, 1.045, -62, .010, -.030)
    radio(X, fr, "DEF-spine")
    pouch(X, on_belt(T, 1.045, 70, .026, -.042), .066, .084, .030, "DEF-spine")
    return D.done(1.78, hair)


if __name__ == "__main__":
    finish(build_teal(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
