# ============================================================================
#  HALE - flight line pilot: suit tied at the waist, grease to the wrists.
# ============================================================================
ID = "hale"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.56, .335, .240), age=.27, pores=1.0, freckles=.85, hair=(.135, .044, .016), brow=.80, brow_width=.72, brow_arch=.75, brow_colour=(.070, .026, .012), lips=.65, lip=(.42, .135, .115), blush=1.1, hairline=8.1, peak=.4, fill=.4, hand_dirt=1.0)
IRIS = ((.040, .090, .050), (.20, .30, .14))
SUIT = dict(base=((.500, .115, .014), (.620, .175, .030)), trim=((.105, .112, .122), (.165, .174, .186)), third=((.018, .019, .021), (.034, .035, .038)), band=((.58, .60, .60), (.70, .72, .71)), mark=(.68, .67, .62), thread=(.40, .15, .05), soil=.70, lift=1.3)
TEE = dict(base=((.255, .258, .250), (.350, .352, .340)), trim=((.105, .112, .122), (.165, .174, .186)), mark=(.055, .058, .065), thread=(.42, .42, .40), soil=.55, lift=1.4)
CUFF, HEM, WAIST = .175, .205, 1.045


def hair(L, s):
    G, n = hair_tied(L, s, (0, 8.8, -1.5), volume=.0048, loose=.035, wisps=9, over=True)
    path = [G - n * .010, G + n * .010 + vec(0, 0, -.004), G + n * .014 + vec(.014, 0, -.026), vec(.074, .067, 1.606), vec(.112, .018, 1.582), vec(.121, -.046, 1.548), vec(.119, -.098, 1.490), vec(.115, -.138, 1.430), vec(.111, -.166, 1.372), vec(.108, -.174, 1.325)]
    hair_braid(L, path, .0175, 6.5, out=(0, -.6, .8), bone="DEF-spine.006")
    hair_wrap(L, G + n * .012 + vec(.001, 0, -.006), n + vec(.25, 0, -.45), .0132)


def tee_art(d):
    Y = on_body
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), d.z, twin=True)
    r = np.hypot(d.x - .098, d.z - 1.375)                                # squadron print
    d.paint("decal", np.abs(r - .0245) - .0014, .85)
    q = np.maximum(np.abs(d.z - 1.372 - .55 * np.abs(d.x - .098)) - .0030, np.abs(d.x - .098) - .0165)
    d.paint("decal", q, .85)
    d.paint("decal", np.maximum(np.abs(d.x - .098) - .0030, np.abs(d.z - 1.380) - .0125), .85)
    d.stain(-.09, 1.22, .05, .9)
    d.stain(.13, 1.13, .04, .8)
    d.stain(-.02, 1.30, .025, .7)


def tee_sleeve(d):
    seam(d, np.abs(np.abs(d.x) - .200), d.z)
    for k in (.0050, .0110):
        d.stitch(np.abs(d.z - CUFF + .010 + k), d.x, pitch=.0044, r=.0004)


def leg_art(d):
    z = d.z
    y = lambda h: h - CUT["LZ"] - CUT["LH"] / 2
    w = .034 - .012 * smooth(.9, .3, z)                                  # grey side panels edged with silver piping
    seam(d, np.abs(d.x + .140), z, twin=True)
    for x in (.140,):
        k = np.abs(d.x - x) - w
        d.paint("trim", k, 1.0)
        d.paint("accent", np.abs(k - .0035) - .0018, 1.0)
        seam(d, np.abs(k), z)
    q = np.maximum(np.abs(d.x) - .072, np.abs(z - .490) - .096)
    d.raise_(q, .0030, .0018)
    d.paint("trim", q, 1.0)
    for k in range(4):
        d.groove(np.maximum(np.abs(z - .445 - .030 * k), q + .012), .0016, .0018, .5)
    d.stitch(np.abs(q + .0040), d.x + z, pitch=.0052, r=.0005)
    pocket(d, .012, y(.760), .112, .150, pleat=True)
    if d.flip > 0:                                                       # mission patch and name tape
        r = np.hypot(d.x - .012, z - .745)
        d.raise_(r - .034, .0016, .0011)
        d.paint("rubber", r - .034, 1.0)
        d.paint("accent", np.abs(r - .0305) - .0014, 1.0)
        d.paint("decal", np.maximum(np.abs(z - .742 - .6 * np.abs(d.x - .012)) - .0035, np.abs(d.x - .012) - .019), 1.0)
        d.paint("decal", np.hypot(d.x - .026, z - .762) - .0035, 1.0)
    else:
        b = d.box(.012, y(.762), .096, .026, 0, .002)
        d.raise_(b, .0014, .0009)
        d.paint("rubber", b, 1.0)
        upright(d, lambda s: [d.text("HALE", s * .012, y(.762), .0145), d.text("PILOT", s * .012, y(.722), .0085)])
    zp = np.maximum(np.abs(d.x + .030 + .35 * (z - .33)) - .0032, np.abs(z - .33) - .065)      # calf zip
    d.raise_(zp, .0012, .0010)
    d.paint("rubber", zp, 1.0)
    d.stain(.04, y(.60), .06, 1.0)
    d.stain(-.06, y(.38), .05, .9)


def top_art(d):
    for x in (.35, -.35, .16, -.16):
        d.groove(np.abs(d.x - x), .0010, .0012, .6)
    for k in (.0050, .0095):
        d.stitch(np.abs(d.rim - k), d.x + d.y, pitch=.0048, r=.0005)


def build_hale():
    D = Dresser("hale", LOOK, IRIS, {"suit": (SUIT, {}), "tee": (TEE, dict(weave=.55)), "rib": (dict(base=((.030, .031, .034), (.055, .056, .060)), soil=.4), dict(weave=1.6))},
                lambda z, t, c: (z == 1) & (t > CUFF - .06) | (np.abs(c[:, 0]) > .45), glow=(.10, .55, .75), enamel=((.40, .41, .41), (.50, .51, .50), (.30, .31, .32), (.56, .57, .56), (.18, .18, .18)),
                hide=((.030, .022, .016), (.066, .046, .032), (.180, .125, .080), (.24, .175, .115), (.013, .010, .008)))
    X, B = D.X, "DEF-spine.003"
    hole = NeckLine(D.P, side=.070, back=.060, front=.080, vee=.012, wide=60)
    legs = D.wear("suit", "Flight suit", {"T": lambda d: None, "L": leg_art, "R": leg_art}, None, None, HEM, top=1.050, ease=(.015, .012, .015), k=1.1, crush=1.2, blouse=0, belt=WAIST, tuck=True)
    lo = D.wear("tee", "Tee", {"T": tee_art, "AL": tee_sleeve, "AR": tee_sleeve}, hole, CUFF, None, None, ease=(.0085, .010, .010), k=.75, crush=.8, belt=WAIST + .02, blouse=.007, waist=1.005, bell=.006)
    A, T = D.shape([legs, lo], CUFF + .005, (.86, 1.45))
    hem_band(X, lo, "tee", w=.020, th=.0026, which=lambda c: c[2] > 1.35)
    tied_top(D, T, WAIST, "suit", drop=.150, art=top_art, rib="rib")
    # headset round the neck, helmet on the hip under the arm
    cup = {}
    for sd in (1, -1):
        fr = D.spot(sd * .064, 1.400, .028, wide=.028)
        cup[sd] = (fr[0], fr[3])
    pts, nr = round_neck(D, X, {k: c[0] + vec(k * .004, -.004, .036) for k, c in cup.items()}, rx=.092, back=.088, fore=-.050)
    headset(D, False, -1, neck=(pts, nr, cup), r=.031)
    c = vec(.292, -.004, 1.000)
    chin = flight_helmet(X, c, vec(.25, -1, -.12), vec(.42, .10, 1), "DEF-helmet")
    EXTRA_BONES["DEF-helmet"] = "DEF-spine"
    D.extra.append(("helmet", "spine", tuple(c + vec(0, 0, .10)), tuple(c)))
    fr = on_belt(T, .985, 74, .034, 0)
    strap(X, [chin, chin * .5 + (fr[0] + fr[3] * .004) * .5 - vec(0, 0, .02), fr[0]], [vec(0, -1, .1), vec(.2, -1, .2), vec(.3, -1, .3)], .016, .0028, "leather", "DEF-helmet", 14)
    lathe(X, [(.010, -.002), (.0125, 0), (.010, .002)], fr[0] + fr[3] * .004, fr[3], "steel", "DEF-helmet", 16, caps=(False, False))
    work_boots(D.B, D.S, D.mats)
    return D.done(1.70, hair)


if __name__ == "__main__":
    finish(build_hale(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
