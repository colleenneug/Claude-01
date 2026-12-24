# ============================================================================
#  SURVIVOR 3 - neighbour in her sixties: cable jumper, torn padded vest, bound upper arm.
# ============================================================================
ID = "survivor_3"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

TONE = (.560, .345, .235)
LOOK = dict(tone=TONE, age=.85, pores=.9, hair=(.300, .285, .270), grey=.80, brow=.6, brow_width=.8, brow_colour=(.150, .135, .125), blush=.9, dirt=.36, shine=.20, spots=.35, veins=.6, moles=4,
            ash=.80, tracks=((2.8, -.9, -6.0, .15), (-3.1, -.9, -5.2, .17)), soot=((-4.8, -2.2, 1.8, .7, 25, .50), (3.2, 5.2, 2.4, .6, -14, .50)))
IRIS = ((.030, .018, .010), (.130, .080, .040))
KNIT = cloth_of((.330, .285, .215), (.450, .400, .310), trim=((.24, .20, .15), (.33, .285, .215)), third=((.10, .085, .065), (.14, .12, .09)), thread=(.24, .21, .16), mark=(.45, .40, .32), oil=(.110, .088, .060))
PUFF = cloth_of((.028, .105, .112), (.046, .150, .158), trim=((.022, .084, .090), (.036, .118, .126)), third=((.66, .65, .62), (.76, .75, .72)), thread=(.10, .22, .23), mark=(.70, .69, .66), oil=(.030, .050, .048))
HEM, WAIST = .118, .985


def stitches(d, x, z, m=None):
    """Hand-knitted wool: rows of little Vs."""
    px, pz = .0050, .0044
    u = (x / px) % 1 - .5
    v = (z / pz + np.abs(u) * 1.15) % 1 - .5
    q = np.sqrt(np.clip(1 - (v / .46) ** 2, 0, 1)) * np.sqrt(np.clip(1 - ((np.abs(u) - .25) / .24) ** 2, 0, 1))
    k = .0010 if m is None else .0010 * smooth(.001, -.001, m)
    d.h += (q * k).astype(np.float32)
    d.m["tone"] = np.maximum(d.m.get("tone", 0), ((1 - q) * (.55 if m is None else .55 * smooth(.001, -.001, m))).astype(np.float32))


def cable(d, x, z, x0, w=.014, turn=.052):
    """Two ropes of wool crossing over each other down a channel."""
    a = z / turn * math.pi
    for s, ph in ((1, 0), (-1, math.pi)):
        c = x0 + w * .52 * np.sin(a + ph)
        up = np.cos(a + ph) * .5 + .5
        q = np.clip(1 - ((x - c) / (w * .56)) ** 2, 0, 1)
        d.h = np.maximum(d.h, (.0012 + np.sqrt(q) * (.0030 + .0018 * up)) * (q > 0) + d.h * (q <= 0)).astype(np.float32)
    for s in (-1, 1):
        d.groove(np.abs(np.abs(x - x0) - w * 1.18) - .0006, .0016, .0020, .4)


def jumper(d):
    stitches(d, d.x, d.z)
    for x0 in (-.118, -.060, .0, .060, .118, .40, -.40, .530, -.530):
        cable(d, d.x, d.z, x0)
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), d.z)
    for x, h, r in ((.05, 1.36, .05), (-.16, 1.02, .05)):
        d.stain(x, on_body(h), r, .9)


def sleeve(d):
    stitches(d, d.x, d.z)
    for x0 in (.0, .055, -.055):
        cable(d, d.x, d.z, x0)
    side = 1 if d.flip > 0 else -1
    if side > 0:
        torn(d, .02, CUT["SH"] / 2 - (.375 - CUT["ST"]), .050, .030, 9, warp="thread", hang=.5, turn=10)
    d.stain(.03 * side, CUT["SH"] / 2 - (.30 - CUT["ST"]), .05, .9)


def puffer(d):
    z, Y = d.z, on_body
    up = 1.0 - z - 9
    quilt(d, p=.052, deep=.0125, lines=z + .004 * np.sin(d.x * 21) - .02)
    d.h += (.0016 * np.sin(d.x * 160 + 5 * np.sin(z * 40)) * np.exp(-((((z - .02) / .052) % 1 - .5) / .5 * 1.1) ** 2 * 0 - (np.abs((((z - .02) / .052) % 1) - .5) - .5) ** 2 / .012)).astype(np.float32)      # puckers along each seam
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), z, twin=True)
        m = np.maximum(np.abs(d.x - s * (.125 + .30 * np.clip(1.17 - z, 0, .2))) - .0030, np.maximum(1.055 - z, z - 1.165))
        d.groove(m, .0030, .0040, .8)
        d.paint("trim", np.maximum(np.abs(d.x - s * (.125 + .30 * np.clip(1.17 - z, 0, .2))) - .0080, np.maximum(1.045 - z, z - 1.175)), 1.0)
    zip_(d, 0, z)
    for x, h, w, t, sd, tu in ((.105, 1.268, .070, .026, 5, 24), (-.380, 1.190, .090, .034, 7, -35), (.330, 1.330, .040, .018, 9, 60)):      # ripped: the white filling is coming out
        q = torn(d, x, Y(h), w, t, sd, warp=None, turn=tu)
        d.h += (.0085 * np.clip(-q / .008, 0, 1) * (.65 + .35 * np.sin(d.x * 330 + 3 * np.sin(d.y * 270)) * np.sin(d.y * 390))).astype(np.float32)
    for x, h, r in ((-.09, 1.10, .06), (.19, 1.03, .06), (.45, 1.10, .07), (-.10, 1.34, .04)):
        d.stain(x, Y(h), r, .9)


def hair(L, s):
    G, n = hair_tied(L, s, (0, 9.4, 1.2), volume=.0080, loose=.17, wisps=30, seed=21, part=1.4)
    hair_bun(L, G, n + vec(0, 0, -.1), .030, seed=6, flat=.80)


def build_survivor_3():
    D = civil_dresser("survivor_3", LOOK, IRIS, {"knit": (KNIT, dict(weave=1.2)), "puffer": (PUFF, dict(weave=.35, shine=.30)), "jeans": (denim((.046, .070, .105), (.200, .240, .290), TONE), dict(weave=1.6)),
                                                 "canvas": (cloth_of((.36, .36, .37), (.47, .47, .48), thread=(.60, .60, .60)), dict(weave=2.0)), "suede": (cloth_of((.230, .215, .260), (.310, .295, .345), thread=(.50, .48, .54)), dict(weave=.4)),
                                                 "pack": (cloth_of((.150, .050, .062), (.215, .080, .095), thread=(.32, .16, .18), mark=(.55, .50, .45), trim=((.46, .36, .22), (.56, .45, .30))), dict(weave=2.0)),
                                                 "packtrim": (cloth_of((.105, .062, .036), (.165, .105, .064), thread=(.42, .34, .22)), dict(weave=.5))},
                      lambda z, t, c: np.abs(c[:, 0]) > .45, cords=((.030, .030, .032), (.060, .060, .064)))
    X = D.X
    legs = D.wear("jeans", "Jeans", {"T": fly, "L": jeans(((1, -.010, .490, .060, .022, 23),), fade=.75), "R": jeans((), fade=.75)}, None, None, HEM, top=1.035, ease=(.009, .012, .014), k=1.35, crush=1.05, limits=(-.0012, .0015), straight=.015, blouse=0, belt=1.02)
    hem_band(X, legs, "jeans", w=.016, th=.0024, which=lambda c: c[2] < .2)
    hole = NeckLine(D.P, vee=.0, wide=30)
    CUFF = L_ARM - .012
    lo = D.wear("knit", "Jumper", {"T": jumper, "AL": sleeve, "AR": sleeve}, hole, CUFF, None, None, ease=(.012, .0165, .012), k=.95, crush=1.0, belt=1.03, blouse=.006, waist=.955)
    band_collar(X, hole, lo, "knit", height=.064, th=.0066, art=ribbing(.0062, .0018))
    A, _ = D.shape([lo, legs], CUFF - .012, (.95, 1.46))
    hem_band(X, lo, "knit", w=.046, th=.0048, which=lambda c: c[2] < 1.0 and abs(c[0]) < .30, art=ribbing(.0062, .0016))
    plate(X, A, (CUFF - .052, CUFF - .002), (-180, 180), .0010, .0048, "knit", "x", bev=.0020, step=.012, lip=.004, mirror=True, back=True, art=ribbing(.0062, .0016))
    wide = NeckLine(D.P, side=.080, back=.068, front=.088, vee=.020, wide=34)
    vest = D.wear("puffer", "Vest", {"T": puffer}, wide, None, None, ease=(.034, .02, .02), k=.35, crush=.55, belt=1.03, blouse=.004, snugto=.158, waist=WAIST, tight=((1.0, .02),))
    hem_band(X, vest, "puffer", w=.018, th=.0040)
    band_collar(X, wide, vest, "puffer", height=.060, gap=22, lean=.030, ease=.85, th=.0080, art=lambda d: (quilt(d, p=.024, deep=.0040, lines=d.y), d.rim_stitch(.0040, pitch=.0046, r=.0005)))
    _, T = D.shape([lo, vest, legs], .3, (.95, 1.46))
    bandage(X, A, .120, .222, "DEF-upper_arm.L", mirror=False, turns=6, blood=((2.2, .48, .030), (3.3, .55, .018)), w=.040, seed=5)
    backpack(D, X, [lo, vest], T, ("pack", "packtrim", "web", "zip"), high=1.400, low=1.060, wide=.128, deep=.095, bottle=False)
    # reading glasses, still on
    spectacles(D, w=.0245, h=.0195, mat="brass", thick=.0011, round_=2.4)
    sneakers(D.B, D.S, D.mats, rise=HEM + .010)
    return D.done(1.62, hair)


if __name__ == "__main__":
    finish(build_survivor_3(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
