# ============================================================================
#  MERCER - shipwright: oily overalls tied at the waist, goggles, soot.
# ============================================================================
ID = "mercer"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.44, .240, .155), age=.42, pores=1.35, hair=(.050, .028, .016), brow=1.0, brow_width=1.0, brow_arch=.5, lips=.45, stubble=.10, dirt=.55, soot=((-4.8, -3.2, 2.7, 1.25, 24, .95), (5.2, -2.3, 1.9, 1.0, -28, .85), (1.9, 5.0, 2.5, .95, 9, .90), (-1.4, -9.0, 1.7, .85, 12, .80), (.4, -1.3, 1.0, .55, 35, .70)), blush=1.3, shine=.5, hairline=8.2)
IRIS = ((.032, .020, .010), (.175, .115, .048))
OVERALL = dict(base=((.048, .062, .072), (.086, .106, .118)), trim=((.150, .092, .048), (.225, .145, .080)), third=((.022, .022, .022), (.042, .041, .040)), band=((.48, .20, .02), (.60, .28, .04)), mark=(.52, .50, .44), thread=(.38, .29, .16), soil=1.0, lift=1.7)
THERMAL = dict(base=((.300, .262, .205), (.415, .370, .300)), trim=((.23, .195, .150), (.32, .28, .22)), mark=(.10, .08, .06), thread=(.46, .42, .35), soil=.95, lift=1.35)
CUFF, HEM, WAIST = .478, .205, 1.050


def hair(L, s):
    hair_short(L, s, top=.042, side=.014, part=2.5, sweep=.7, volume=.012, mess=.38, fringe=.1, lift=.6, seed=12, only=lambda c: not (abs(c[0]) > 5.8 and c[1] < -6.4 and c[2] < 3.6))


def waffle(d):
    """Knitted squares of a thermal vest."""
    p = .0066
    a, b = np.abs((d.x / p) % 1 - .5) * p, np.abs((d.y / p) % 1 - .5) * p
    d.h += .00055 * smooth(.0012, .0026, np.maximum(a, b))


def shirt_art(d):
    waffle(d)
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), d.z)
    q = np.maximum(np.abs(d.x) - .0165, 1.330 - d.z)                     # buttoned neck
    d.raise_(q, .0018, .0011)
    d.stitch(np.abs(np.abs(d.x) - .0125) + 9 * (d.z < 1.332), d.z, pitch=.0044, r=.0005)
    for z in (1.350, 1.388, 1.426):
        d.bolt(0, on_body(z), .0044)
    for x, z, r, k in ((.09, 1.20, .065, 1.0), (-.12, 1.31, .040, .9), (-.05, 1.14, .055, 1.0), (.15, 1.36, .030, .8), (-.16, 1.16, .035, 1.0), (.03, 1.27, .020, .9), (.48, 1.25, .060, .7), (-.42, 1.33, .050, .7)):
        d.stain(x, on_body(z), r, k)


def sleeve_art(d):
    waffle(d)
    seam(d, np.abs(np.abs(d.x) - .200), d.z)
    q = np.maximum(np.abs(d.z - .262) - .062, np.abs(d.x + .175) - .038)    # elbow patches
    q2 = np.maximum(np.abs(d.z - .262) - .062, np.abs(d.x - .175) - .038)
    for k in (q, q2):
        d.raise_(k, .0014, .0010)
        d.paint("trim", k, 1.0)
        d.stitch(np.abs(k + .0036), d.x + d.z, pitch=.0046, r=.0005)
    d.stain(.02, .36, .05, 1.0)
    d.stain(-.06, .42, .04, 1.0)
    d.stain(.08, .16, .03, .7)


def leg_art(d):
    z = d.z
    y = lambda h: h - CUT["LZ"] - CUT["LH"] / 2
    seam(d, np.abs(d.x - .140), z, twin=True)
    seam(d, np.abs(d.x + .140), z, twin=True)
    q = np.maximum(np.abs(d.x) - .082, np.abs(z - .485) - .135)          # leather-faced knees
    d.raise_(q, .0024, .0014)
    d.paint("trim", q, 1.0)
    for k in (.0045, .0110):
        d.stitch(np.abs(q + k), d.x + z, pitch=.0054, r=.0006)
    for x in (-.058, .058):
        for h in (.372, .598):
            d.bolt(x, y(h), .0042)
    pocket(d, .150, y(.735), .120, .165, pleat=True)
    p = np.maximum(np.abs(d.x - .140) - .015, np.abs(z - .600) - .050)   # rule pocket and hammer loop
    d.groove(np.abs(p), .0009, .0011, .5)
    for x, h, r in ((.03, .70, .07), (-.06, .60, .05), (.08, .45, .06), (-.03, .34, .06), (.01, .86, .05), (-.10, .78, .05), (.17, .55, .05)):
        d.stain(x, y(h), r, 1.0)


def top_art(d):
    for x in (.35, -.35, .16, -.16):
        d.groove(np.abs(d.x - x), .0010, .0012, .6)
    for k in (.0050, .0095):
        d.stitch(np.abs(d.rim - k), d.x + d.y, pitch=.0048, r=.0005)
    for x in (-.30, .05, .22):
        d.stain(x, 0, .06, 1.0)


def build_mercer():
    D = Dresser("mercer", LOOK, IRIS, {"over": (OVERALL, {}), "therm": (THERMAL, dict(weave=.35)), "rib": (dict(base=((.23, .20, .155), (.33, .295, .235)), soil=.9), dict(weave=1.8))},
                lambda z, t, c: (z == 1) & (t > CUFF - .06) | (np.abs(c[:, 0]) > .45), glow=(.10, .50, .80), handles=((.50, .26, .012), (.66, .38, .025)), paint=((.46, .24, .014), (.32, .155, .010)),
                hide=((.050, .030, .017), (.105, .064, .034), (.240, .155, .088), (.31, .21, .13), (.020, .012, .008)), shade=((.020, .045, .030), (.045, .085, .055)))
    X, B = D.X, "DEF-spine.003"
    hole = NeckLine(D.P, side=.080, back=.066, front=.082, vee=.014, wide=46)
    legs = D.wear("over", "Overalls", {"T": lambda d: None, "L": leg_art, "R": leg_art}, None, None, HEM, top=1.055, ease=(.016, .013, .018), k=1.25, crush=1.35, blouse=0, belt=WAIST, tuck=True)
    lo = D.wear("therm", "Thermal", {"T": shirt_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, None, None, ease=(.0105, .0100, .010), k=.75, crush=1.0, belt=WAIST + .02, blouse=.007, waist=1.005, taper=.002)
    A, T = D.shape([legs, lo], CUFF, (.86, 1.45))
    hem_band(X, lo, "rib", w=.021, th=.0028, which=lambda c: c[2] > 1.35)
    tied_top(D, T, WAIST, "over", drop=.150, knot=-12, tail=(.22, .26), art=top_art, seed=5, rib="rib")
    # work belt slung over the lot
    over = tree_with([legs, lo], D.K)
    T2 = snug(D.S["torso"], over, .90, 1.10, calm=2.0)
    belt(D.K, T2, .985, .046, .0050, .0050, bone="DEF-spine", tilt=.012)
    goggles(D, el=33, mat="brass")
    gloves_on(D, "glove", t0=L_ARM - .062, swell=.0100, thick=.0042, over=True)
    for t0, t1, w in ((L_ARM - .056, L_ARM - .038, .0030), (L_ARM + .004, L_ARM + .017, .0036)):
        A2 = snug(D.S["arm"], tree_of([g[0] for g in D.garments]), L_ARM - .075, L_ARM + .03)
        cuff_band(X, A2, t0, t1, "leather", off=.0006, th=w)
    plasma_cutter(D.K, on_belt(T2, .985, -74, .010, -.060), "DEF-spine")
    o, x, y, n = on_belt(T2, .985, -74, .004, -.050)
    plate(D.K, Flat((o, x, y, n), 1.5), (-.050, .055), (-.036, .036), 0, .0050, "leather", "DEF-spine", bev=.0020, step=.02, lip=.004, back=True, art=art_leather)
    strap(D.K, [o - x * .036 + n * .004 + y * .008, o - x * .024 + n * .044 + y * .008, o + n * .048 + y * .008, o + x * .024 + n * .044 + y * .008, o + x * .036 + n * .004 + y * .008], [unit(n - x * 2), unit(n - x * .7), n, unit(n + x * .7), unit(n + x * 2)], .022, .0030, "leather", "DEF-spine", 16)
    for u in (52, 74):
        pouch(D.K, on_belt(T2, .985, u, .024, -.050), .066, .096, .036, "DEF-spine")
    fr = on_belt(T2, .985, 100, .012, -.050)
    screwdriver(D.K, fr[0] + fr[2] * .070 - fr[1] * .012, -fr[2], "DEF-spine", .17)
    spanner(D.K, (fr[0] + fr[1] * .014 + fr[2] * .014 + fr[3] * .004, *fr[1:]), .190, "DEF-spine", w=.018)
    plate(D.K, Flat((fr[0] - fr[3] * .006, *fr[1:]), 1.5), (-.060, .030), (-.034, .034), 0, .0150, "leather", "DEF-spine", bev=.0050, step=.018, lip=.004, art=art_leather)
    work_boots(D.B, D.S, D.mats)
    return D.done(1.75, hair)


if __name__ == "__main__":
    finish(build_mercer(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
