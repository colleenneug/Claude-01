# ============================================================================
#  BRIGHT - range officer: cap on backwards, ear defenders, very sure of it all.
# ============================================================================
ID = "bright"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.52, .295, .200), age=.24, pores=1.0, freckles=.30, hair=(.150, .080, .034), brow=.75, brow_width=.85, brow_arch=.6, brow_colour=(.085, .046, .022), lips=.85, stubble=0.0, blush=1.2)
IRIS = ((.030, .095, .170), (.15, .31, .43))
SHIRT = dict(base=((.330, .245, .150), (.440, .335, .215)), trim=((.200, .140, .078), (.270, .195, .115)), third=((.016, .016, .018), (.030, .030, .033)), band=((.52, .13, .020), (.64, .19, .035)), mark=(.030, .028, .026), thread=(.46, .38, .27), soil=.45, lift=1.35)
CUFF, HEM, BELT = .196, .205, 1.040


def hair(L, s):
    hair_short(L, s, top=.050, side=.026, part=-1.5, fringe=.5, mess=.3, volume=.006, only=lambda c: c[2] < 8.2 and c[1] > -8.6 and (c[2] > 3.5 or c[1] > -5.8) or (c[1] < -5.0 and c[2] < 10.5 and abs(c[0]) < 3.4))


def shirt_art(d):
    z, Y = d.z, on_body
    d.paint("rubber", z - BELT, 1.0)
    up = BELT + .005 - z
    q = np.maximum(np.maximum(np.abs(d.x) - .0175, 1.300 - z), up)       # three-button placket
    d.raise_(q, .0016, .0010)
    for s in (-1, 1):
        d.stitch(np.abs(d.x - s * .0130) + 9 * (z < 1.302), z, pitch=.0046, r=.0005)
        seam(d, np.abs(d.x - s * .265) + 9 * (up > 0), z, twin=True)
    for k in range(3):
        d.bolt(0, Y(1.325 + .045 * k), .0046)
    y = 1.418 - .20 * np.clip(np.abs(d.x) - .05, 0, .3)                  # brown shooting patches on both shoulders
    d.paint("trim", np.maximum(y - z, .085 - np.abs(d.x)), 1.0)
    seam(d, np.maximum(np.abs(z - y), .085 - np.abs(d.x)), d.x, twin=True)
    pocket(d, .102, Y(1.325), .094, .108)
    b = d.box(-.102, Y(1.340), .104, .024, 0, .002)
    d.raise_(b, .0014, .0009)
    d.paint("trim", b, 1.0)
    d.stitch(np.abs(b + .0017), d.x + d.y, pitch=.0040, r=.0004)
    d.text("BRIGHT", -.102, Y(1.340), .0125)
    d.groove(np.maximum(np.abs(d.x - .010) - .0010, np.maximum(.93 - z, z - 1.02)), .0010, .0012, .7)
    d.stain(.20, Y(1.14), .04, .8)
    d.stain(-.16, Y(1.22), .03, .6)


def back_patch(d):
    d.stitch(np.abs(d.rim - .0035), d.x + d.y, pitch=.0045, r=.0005)
    d.text("RANGE", 0, .017, .030, name="trim")
    d.text("OFFICER", 0, -.021, .021, name="trim")


def leg_art(d):
    z = d.z
    d.paint("rubber", d.rim * 0 - 1, 1.0)
    for x, tw in ((.140, True), (-.140, True)):
        seam(d, np.abs(d.x - x), z, twin=tw)
    q = np.maximum(np.abs(d.x) - .076, np.abs(z - .490) - .100)          # padded knees with grip bars
    d.raise_(q, .0034, .0020)
    for k in range(5):
        d.groove(np.maximum(np.abs(z - .430 - .030 * k), q + .012), .0016, .0018, .5)
    d.stitch(np.abs(q + .0040), d.x + z, pitch=.0052, r=.0005)
    y = lambda h: h - CUT["LZ"] - CUT["LH"] / 2
    pocket(d, .150, y(.730), .118, .150, pleat=True)
    q = np.abs(z - .905 + .75 * (d.x - .10)) + 9 * (np.abs(d.x - .095) > .042)
    d.groove(q - .0004, .0012, .0016, .8)


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .200), t)
    d.paint("trim", t - .024, 1.0)
    seam(d, np.abs(t - .024), d.x, twin=True)
    if d.flip > 0:                                                       # target badge
        r = np.hypot(d.x - .040, t - .100)
        d.raise_(r - .025, .0015, .0011)
        d.paint("rubber", r - .025, 1.0)
        for k in (.0195, .0125):
            d.paint("accent", np.abs(r - k) - .0014)
        d.paint("accent", r - .0050)
    for k in (.0040, .0085):
        d.stitch(np.abs(t - CUFF + .010 + k), d.x, pitch=.0046, r=.0005)


def build_bright():
    D = Dresser("bright", LOOK, IRIS, {"shirt": (SHIRT, {}), "tee": (dict(base=((.030, .030, .033), (.050, .050, .054)), soil=.1), dict(weave=.5)), "hat": (dict(base=((.030, .031, .034), (.052, .053, .057)), trim=((.33, .245, .15), (.44, .335, .215)), thread=(.42, .33, .22), soil=.3, lift=1.7), {}), "paper": (dict(base=((.60, .59, .54), (.70, .69, .64)), third=((.03, .03, .035), (.05, .05, .055)), band=((.60, .10, .04), (.70, .14, .06)), soil=.15), dict(weave=.1))},
                lambda z, t, c: (z == 1) & (t > CUFF - .06) | (np.abs(c[:, 0]) > .45), glow=(.75, .30, .02), hide=((.020, .018, .017), (.046, .040, .036), (.150, .110, .075), (.22, .16, .10), (.010, .009, .008)))
    X, B = D.X, "DEF-spine.003"
    hole = NeckLine(D.P, vee=.048, wide=26)
    lo = D.wear("shirt", "Shirt", {"T": shirt_art, "L": leg_art, "R": leg_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, HEM, ease=(.013, .012, .013), k=1.0, crush=1.1, blouse=.008, belt=BELT, tuck=True, bell=.006)
    A, T = D.shape(lo, CUFF + .010)
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole), None))
    fold_collar(X, hole, lo, "shirt", stand=.026, fall=.038, spread=.5, point=.014, gap=11)
    hem_band(X, lo, "shirt", w=.012, th=.0026, which=lambda c: abs(c[0]) > .25)
    belt(X, T, BELT, .046, .0040, .0050)
    cap(D, "hat", turned=True, gap=.0105)
    spectacles(D, w=.0290, h=.0195, mat="dark", out=.0170, thick=.0012, round_=3.6, low=.0010, tint=((.75, .34, .02), .34), bridge=.005)
    # ear defenders resting round the neck
    cup = {}
    for sd in (1, -1):
        fr = D.spot(sd * .098, 1.440, .030, wide=.030)
        cup[sd] = (fr[0], fr[3])
    pts, nr = round_neck(D, X, {k: c[0] + vec(k * .004, -.004, .038) for k, c in cup.items()})
    headset(D, False, 0, neck=(pts, nr, cup), r=.034, ring="accentp")
    holster(X, on_belt(T, BELT, -76, .012, -.030), "DEF-spine", side=1)
    for u in (58, 76):
        pouch(X, on_belt(T, BELT, u, .024, -.046), .050, .094, .028, "DEF-spine")
    radio(X, on_belt(T, BELT, 118, .010, -.030), "DEF-spine")
    clipboard(X, D.grip(1, .195, .024), "DEF-hand.L")
    fr = up_frame(T.P(1.300, 180) + T.N(1.300, 180) * .0026, T.N(1.300, 180))
    plate(X, Flat(fr, .7), (-.044, .044), (-.094, .094), 0, .0014, "hat", B, bev=.0005, step=.022, lip=.004, art=back_patch)
    pen(X, T.P(1.350, 29) + T.N(1.350, 29) * .0032, vec(0, .10, 1), B, "accentp")
    stopwatch(X, D, lo)
    work_boots(D.B, D.S, D.mats)
    return D.done(1.78, hair)


def stopwatch(M, D, lo):
    fr = D.spot(.012, 1.232, .0010)
    neck_cord(D, M, tree_with([lo] + D.skins, M), fr[0] + fr[2] * .030 + fr[3] * .004, "cord", up=((.026, 1.300), (.048, 1.390), (.060, 1.440)), top=1.530)
    lathe(M, [(.0215, 0), (.0235, .002), (.0235, .0085), (.0215, .0105), (.0195, .0105), (.0190, .0090), (.001, .0090)], fr[0], fr[3], "dark", "DEF-spine.003", 24)
    lathe(M, [(.0188, .0091), (.001, .0094)], fr[0], fr[3], "paper", "DEF-spine.003", 24, wear=False, caps=(False, False))
    for a, l in ((.6, .0135), (-1.9, .0100)):
        d = fr[2] * math.cos(a) + fr[1] * math.sin(a)
        box(M, (fr[0] + d * l * .4 + fr[3] * .0100, np.cross(d, fr[3]), d, fr[3]), (.0014, l, .0008), "dark", "DEF-spine.003", .0003, 1)
    for a in (0, .7, -.7):
        d = fr[2] * math.cos(a) + fr[1] * math.sin(a)
        lathe(M, [(.0032, 0), (.0040, .0020), (.0040, .0050), (.0030, .0062), (.0004, .0062)], fr[0] + d * .0225 + fr[3] * .005, d, "steel", "DEF-spine.003", 10)


if __name__ == "__main__":
    finish(build_bright(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
