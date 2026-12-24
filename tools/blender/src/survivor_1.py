# ============================================================================
#  SURVIVOR 1 - student: torn hoodie, ripped jeans, bandaged forearm, school pack.
# ============================================================================
ID = "survivor_1"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

TONE = (.300, .150, .088)
LOOK = dict(tone=TONE, warm=(.330, .095, .060), cool=(.165, .085, .075), lip=(.270, .095, .080), age=.22, pores=.9, hair=(.0150, .0100, .0080), brow=.9, brow_width=.95, freckles=.15, blush=.8, dirt=.42, shine=.35, grey=.10,
            ash=.72, tracks=((2.9, -.8, -5.4, .16), (-3.3, -.8, -4.2, .15), (3.6, -1.2, -6.6, .10)), soot=((4.6, -2.6, 2.0, .7, 18, .55), (-2.6, 5.0, 2.2, .6, -12, .50), (-5.4, -5.6, 1.6, .8, 40, .45)))
IRIS = ((.020, .010, .006), (.095, .046, .020))
HOOD = cloth_of((.150, .195, .175), (.225, .280, .250), trim=((.120, .160, .143), (.180, .226, .203)), third=((.32, .31, .29), (.44, .43, .40)), mark=(.60, .58, .50), thread=(.11, .15, .135), oil=(.075, .066, .050))
CUFF, HEM = .235, .118


def hair(L, s):
    """Pulled up in a hurry hours ago, half of it down again."""
    G, n = hair_tied(L, s, (0, 7.5, 6.0), volume=.0085, loose=.20, wisps=34, seed=14)
    hair_bun(L, G, n, .036, seed=9, flat=.85)


def build_survivor_1():
    D = civil_dresser("survivor_1", LOOK, IRIS, {"hoodie": (HOOD, dict(weave=1.5)), "jeans": (denim((.030, .058, .115), (.200, .270, .360), TONE), dict(weave=1.6)), "tee": (cloth_of((.46, .45, .42), (.58, .57, .54), ash=.4), dict(weave=.6)),
                                                 "canvas": (cloth_of((.340, .050, .040), (.450, .080, .060), thread=(.66, .64, .58)), dict(weave=1.8)), "suede": (cloth_of((.56, .54, .49), (.68, .66, .60), thread=(.44, .42, .38)), dict(weave=.4)),
                                                 "pack": (cloth_of((.022, .040, .090), (.040, .066, .135), thread=(.10, .14, .22), mark=(.58, .56, .50), trim=((.55, .30, .04), (.66, .40, .07)), third=((.36, .06, .05), (.46, .09, .07)), band=((.10, .32, .25), (.14, .40, .32))), dict(weave=2.0)),
                                                 "packtrim": (cloth_of((.110, .066, .038), (.170, .110, .066), thread=(.42, .34, .22)), dict(weave=.5))},
                      lambda z, t, c: (z == 1) & (t > CUFF - .06) | (np.abs(c[:, 0]) > .45), cords=((.44, .43, .39), (.58, .57, .52)))
    X = D.X
    legs = D.wear("jeans", "Jeans", {"T": fly, "L": jeans(((1, .004, .500, .098, .060, 3), (1, -.018, .690, .052, .020, 4)), cut=True), "R": jeans(((-1, -.004, .505, .070, .034, 8),), cut=True)}, None, None, HEM, top=1.035, ease=(.009, .012, .011), k=1.35, crush=1.05, limits=(-.0012, .0015), straight=.015, blouse=0, belt=1.02)
    hem_band(X, legs, "jeans", w=.014, th=.0024, which=lambda c: c[2] < .2)
    hole = NeckLine(D.P, side=.082, back=.074, front=.084, vee=.010, wide=30)
    lo = D.wear("hoodie", "Hoodie", {"T": hoodie(words=(("RIVERSIDE", 0, 1.345, .030), ("ATHLETICS 07", 0, 1.308, .0165)), tears=((-.170, 1.090, .070, .024, 5, 35), (.118, 1.395, .045, .016, 6, -30))), "AL": sweat_sleeve(((1, .02, .165, .060, .020, 9, 12),)), "AR": sweat_sleeve(((-1, .05, .120, .075, .026, 12, -20),))},
                hole, CUFF, None, None, ease=(.022, .021, .020), k=1.25, crush=1.35, belt=1.03, blouse=.014, waist=.985, taper=.001)
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole, rib=.018), None))
    A, T = D.shape([lo, legs], CUFF + .010, (.96, 1.46))
    hem_band(X, lo, "hoodie", w=.050, th=.0030, which=lambda c: c[2] < 1.02 and abs(c[0]) < .30, art=ribbing())
    rib_cuffs(X, A, CUFF - .052, CUFF + .004, "hoodie")
    hood_down(D, X, hole, lo, "hoodie", seed=5)
    arm = D.S["arm"]
    bandage(X, arm, CUFF + .030, L_ARM - .012, "DEF-forearm.L", turns=8, blood=((3, .46, .030), (4.4, .52, .022)), w=.036, seed=3)
    backpack(D, X, [lo], T, ("pack", "packtrim", "web", "zip"), words=(("MAYA R   ROOM 12", 0, -.052, .0085),), patches=((-.055, .035, .040, .030, "trim", 8), (.045, .020, .034, .034, "rubber", -14), (.010, .055, .030, .022, "accent", 5)))
    sneakers(D.B, D.S, D.mats, rise=HEM + .010)
    return D.done(1.68, hair)


if __name__ == "__main__":
    finish(build_survivor_1(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
