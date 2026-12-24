# ============================================================================
#  SURVIVOR 4 - night-shift courier: zipped hoodie with one sleeve ripped open, black jeans, cracked glasses.
# ============================================================================
ID = "survivor_4"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

TONE = (.470, .270, .180)
LOOK = dict(tone=TONE, age=.24, pores=1.0, hair=(.0125, .0100, .0092), grey=.10, brow=1.0, brow_width=1.0, stubble=.34, blush=1.0, dirt=.48, shine=.45, spots=.25,
            ash=.78, tracks=((3.0, -.8, -4.6, .13), (-5.2, 3.4, -3.0, .18)), soot=((3.8, -3.0, 2.2, .8, -24, .60), (-3.0, 4.8, 2.4, .6, 14, .55), (0.6, -8.8, 1.6, .7, 5, .45)))
IRIS = ((.030, .040, .022), (.120, .150, .075))
HOOD = cloth_of((.500, .275, .035), (.620, .365, .060), trim=((.052, .054, .060), (.084, .086, .094)), third=(tuple(v * .75 for v in TONE), TONE), mark=(.62, .60, .54), thread=(.38, .22, .04), oil=(.170, .095, .030))
CUFF, HEM = .420, .118


def hair(L, s):
    hair_short(L, s, top=.088, side=.042, part=-1.0, sweep=.8, volume=.019, mess=.55, fringe=.62, curl=.55, lift=.65, seed=31, back=.052)


def build_survivor_4():
    CUFF = L_ARM - .016
    D = civil_dresser("survivor_4", LOOK, IRIS, {"hoodie": (HOOD, dict(weave=1.5)), "jeans": (denim((.020, .021, .024), (.080, .083, .092), TONE, thread=(.060, .060, .066)), dict(weave=1.6)), "tee": (cloth_of((.050, .060, .085), (.082, .096, .130), ash=.4), dict(weave=.6)),
                                                 "canvas": (cloth_of((.030, .032, .036), (.052, .055, .062), thread=(.10, .10, .11)), dict(weave=2.4)), "suede": (cloth_of((.060, .062, .068), (.098, .100, .108), thread=(.20, .20, .21)), dict(weave=.4)),
                                                 "pack": (cloth_of((.058, .062, .070), (.092, .098, .108), thread=(.20, .21, .23), mark=(.62, .62, .60), trim=((.52, .56, .58), (.64, .68, .70)), band=((.52, .56, .58), (.64, .68, .70))), dict(weave=1.7)),
                                                 "packtrim": (cloth_of((.024, .025, .028), (.040, .042, .046), thread=(.14, .14, .15)), dict(weave=.8))},
                      lambda z, t, c: np.abs(c[:, 0]) > .45, cords=((.46, .45, .41), (.58, .57, .53)))
    X = D.X
    legs = D.wear("jeans", "Jeans", {"T": fly, "L": jeans(((1, .002, .498, .100, .064, 33), (1, .020, .735, .050, .018, 34)), fade=.7), "R": jeans(((-1, .006, .512, .088, .044, 38), (-1, -.014, .660, .046, .016, 36)), fade=.7)}, None, None, HEM, top=1.035, ease=(.008, .012, .009), k=1.25, crush=1.05, limits=(-.0012, .0015), straight=.010, blouse=0, belt=1.02)
    hem_band(X, legs, "jeans", w=.012, th=.0022, which=lambda c: c[2] < .2)
    hole = NeckLine(D.P, side=.082, back=.074, front=.084, vee=.034, wide=26)
    grey = ((.345, .012, "trim"), (.375, .005, "trim"))
    lo = D.wear("hoodie", "Hoodie", {"T": hoodie(zip_up=True, pocket=True, words=(("NIGHT", -.105, 1.345, .0130), ("COURIER", -.105, 1.325, .0130)), stripe=((1.262, .014, "trim"), (1.236, .005, "trim")), tears=((.180, 1.105, .080, .026, 5, -40), (-.300, 1.350, .070, .024, 6, 25))),
                                     "AL": sweat_sleeve(((1, .030, .330, .120, .045, 9, 84), (1, -.040, .150, .060, .022, 10, 10)), stripe=((.190, .013, "trim"), (.165, .005, "trim"))), "AR": sweat_sleeve(((-1, .040, .285, .070, .034, 12, 20),), stripe=((.190, .013, "trim"), (.165, .005, "trim")))},
                hole, CUFF, None, None, ease=(.019, .018, .020), k=1.2, crush=1.35, belt=1.03, blouse=.013, waist=.985, taper=.001)
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole, rib=.016), None))
    A, T = D.shape([lo, legs], CUFF - .012, (.96, 1.46))
    hem_band(X, lo, "hoodie", w=.050, th=.0030, which=lambda c: c[2] < 1.02 and abs(c[0]) < .30, art=ribbing())
    rib_cuffs(X, A, CUFF - .056, CUFF - .002, "hoodie")
    p, x, y, n = on(T, 1.392, 0, .0036)
    box(X, (p, x, y, n), (.011, .014, .0050), "steel", CH_, .0014, 1)
    tube(X, [p + n * .002, p + n * .005 - y * .010, p + n * .002 - y * .026], .0016, "cord", CH_, 6, 8)
    hood_down(D, X, hole, lo, "hoodie", seed=8)
    bandage(X, A, .100, .196, "DEF-upper_arm.L", mirror="R", turns=6, blood=((3.0, .50, .028),), w=.038, seed=15)
    hand = D.S["arm"]
    bandage(X, hand, L_ARM - .034, L_ARM + .006, "DEF-forearm.L", mirror=False, turns=3, w=.030, seed=16, tail=False)
    backpack(D, X, [lo], T, ("pack", "packtrim", "web", "zip"), high=1.480, low=1.020, wide=.155, deep=.140, bottle=True, words=(("24H", 0, .010, .042), ("BIKE COURIER", 0, -.040, .0125)), patches=((0, -.072, .180, .012, "accent", 0),))
    spectacles(D, w=.0255, h=.0205, mat="dark", thick=.0017, round_=3.2)
    sneakers(D.B, D.S, D.mats, rise=HEM + .010)
    return D.done(1.77, hair)


if __name__ == "__main__":
    finish(build_survivor_4(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
