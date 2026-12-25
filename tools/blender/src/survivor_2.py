# ============================================================================
#  SURVIVOR 2 - father: plaid shirt over a tee, work jeans, hiking pack, bound forearm.
# ============================================================================
ID = "survivor_2"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

TONE = (.545, .305, .205)
LOOK = dict(tone=TONE, age=.62, pores=1.15, hair=(.060, .038, .024), grey=.0, strands=.24, brow=.95, brow_width=1.1, stubble=.62, blush=1.15, dirt=.50, shine=.30, recede=1.3, bald=.4, veins=.5,
            ash=.70, tracks=((-2.7, 4.6, 1.2, .14), (4.9, 3.0, -4.0, .18)), soot=((-4.4, -1.8, 2.1, .8, -20, .60), (2.4, 5.4, 2.6, .7, 10, .55), (4.8, -6.4, 1.8, .9, 60, .45)))
IRIS = ((.045, .070, .085), (.200, .270, .300))
PLAID = cloth_of((.300, .034, .028), (.400, .054, .042), trim=((.024, .026, .034), (.040, .043, .054)), mark=(.56, .50, .36), third=((.46, .44, .40), (.58, .56, .52)), thread=(.070, .020, .018), oil=(.090, .050, .036))
CUFF, HEM = .238, .118


def checks(d, x, y):
    """Buffalo plaid: dark bands both ways, darkest where they cross, and a thin pale line."""
    p = .062
    a = (np.abs((x / p) % 1 - .5) < .25).astype(np.float32) * .58
    b = (np.abs((y / p) % 1 - .5) < .25).astype(np.float32) * .58
    tw = .5 + .5 * np.sin((x + y) * 2 * math.pi / .0022)                     # twill: the bands are woven, not printed
    k = a * (.75 + .25 * tw) + b * (1 - a) * (1.0 - .25 * tw)
    d.m["trim"] = np.maximum(d.m.get("trim", 0), k.astype(np.float32))
    for q, o in ((x, .5), (y, .5)):
        d.paint("decal", np.abs((q / p + .25) % 1 - o) * p - .0009, .55, .0006)


def shirt(d):
    z, Y = d.z, on_body
    checks(d, d.x, z)
    q = np.maximum(np.abs(d.x) - .0170, 1.0 - z - 9)
    d.raise_(q, .0016, .0010)
    for s in (-1, 1):
        d.stitch(np.abs(d.x - s * .0125), z, pitch=.0046, r=.0005)
        seam(d, np.abs(d.x - s * .265), z, twin=True)
        pocket(d, s * .100, Y(1.325), .112, .122, name=None)
    for k in range(6):
        d.bolt(0, Y(.985 + .072 * k), .0050)
    seam(d, np.abs(z - 1.432 + .05 * np.clip(np.abs(d.x), 0, .2)), d.x, twin=True)
    torn(d, .165, Y(1.130), .085, .034, 5, hang=.2, turn=52)
    torn(d, -.350, Y(1.300), .070, .024, 6, hang=.2, turn=-30)
    for x, h, r in ((.03, 1.20, .06), (-.14, 1.08, .06), (.22, 1.02, .05), (.46, 1.24, .08), (-.48, 1.12, .07)):
        d.stain(x, Y(h), r, .9)


def sleeve(d):
    checks(d, d.x, d.z)
    seam(d, np.abs(np.abs(d.x) - .200), d.z)
    seam(d, np.abs(d.z - .012), d.x, twin=True)
    if d.flip > 0:
        torn(d, .02, CUT["SH"] / 2 - (.130 - CUT["ST"]), .080, .026, 9, hang=.25, turn=-25)


def hair(L, s):
    hair_short(L, s, top=.052, side=.026, part=-1.5, sweep=.7, volume=.012, mess=.34, fringe=-.2, back=.036, seed=17, curl=.20, lift=.60)


def build_survivor_2():
    D = civil_dresser("survivor_2", LOOK, IRIS, {"shirt": (PLAID, dict(weave=1.1)), "jeans": (denim((.024, .032, .050), (.110, .130, .165), TONE, thread=(.40, .24, .09)), dict(weave=1.7)), "tee": (cloth_of((.070, .072, .078), (.115, .118, .126), ash=.5), dict(weave=.6)),
                                                 "canvas": (cloth_of((.100, .096, .086), (.155, .148, .132), thread=(.30, .28, .24)), dict(weave=2.2)), "suede": (cloth_of((.130, .082, .046), (.205, .135, .080), thread=(.36, .28, .18)), dict(weave=.5)),
                                                 "foam": (cloth_of((.170, .160, .140), (.245, .232, .205), soil=1.0, oil=(.070, .058, .044)), dict(weave=0, shine=.18)),
                                                 "pack": (cloth_of((.052, .066, .036), (.086, .104, .060), thread=(.18, .20, .13), mark=(.50, .50, .44), trim=((.55, .20, .03), (.66, .27, .05)), third=((.50, .48, .42), (.60, .58, .52)), band=((.55, .20, .03), (.66, .27, .05))), dict(weave=2.0)),
                                                 "packtrim": (cloth_of((.034, .040, .026), (.058, .066, .044), thread=(.18, .20, .13)), dict(weave=1.0)), "roll": (cloth_of((.080, .150, .190), (.120, .205, .250)), dict(weave=.8))},
                      lambda z, t, c: (z == 1) & (t > CUFF - .06) | (np.abs(c[:, 0]) > .45), cords=((.36, .10, .03), (.48, .15, .05)))
    X = D.X
    legs = D.wear("jeans", "Jeans", {"T": fly, "L": jeans(((1, .010, .515, .072, .026, 13),), fade=.8), "R": jeans(((-1, .000, .495, .092, .052, 18),), fade=.8)}, None, None, HEM, top=1.035, ease=(.010, .012, .016), k=1.45, crush=1.05, limits=(-.0012, .0015), straight=.015, blouse=0, belt=1.02)
    hem_band(X, legs, "jeans", w=.030, th=.0040, which=lambda c: c[2] < .2)
    hole = NeckLine(D.P, vee=.060, wide=30)
    lo = D.wear("shirt", "Shirt", {"T": shirt, "AL": sleeve, "AR": sleeve}, hole, CUFF, None, None, ease=(.018, .016, .016), k=1.0, crush=1.25, belt=1.03, blouse=.004, waist=.930)
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole), None))
    A, T = D.shape([lo, legs], CUFF + .010, (.95, 1.46))
    hem_band(X, lo, "shirt", w=.012, th=.0024, which=lambda c: c[2] < 1.0 and abs(c[0]) < .32)
    fold_collar(X, hole, lo, "shirt", stand=.030, fall=.046, spread=.55, point=.024, gap=9, art=lambda d: (checks(d, d.x, d.y), d.rim_stitch(.0045, pitch=.0046, r=.0005)))
    rolled_cuff(X, A, CUFF, "shirt", wide=.046, layers=3)
    arm = D.S["arm"]
    bandage(X, arm, CUFF + .042, L_ARM - .030, "DEF-forearm.L", mirror="R", turns=7, blood=((2.4, .55, .026),), w=.040, seed=8)
    # a cheap watch on the other wrist
    t = L_ARM - .016
    surf_strap(X, arm, [(t, 360 * i / 16) for i in range(17)], .0006, .019, .0030, "packtrim", "DEF-forearm.L", n=28)
    p, x, y, n = on(arm, t, 90, .0040)
    lathe(X, [(.0165, -.002), (.0178, 0), (.0178, .0055), (.0160, .0072), (.0150, .0072), (.0148, .0060)], p, n, "steel", "DEF-forearm.L", 28)
    lathe(X, [(.0149, .0050), (.0149, .0061), (.0005, .0063)], p, n, "dark", "DEF-forearm.L", 28)
    for a, L_ in ((40, .0110), (165, .0078)):
        d = x * math.sin(rad(a)) + y * math.cos(rad(a))
        box(X, (p + n * .0066 + d * L_ / 2, np.cross(d, n), d, n), (.0012, L_, .0004), "enamel", "DEF-forearm.L", .0001, 1)
    pk = backpack(D, X, [lo], T, ("pack", "packtrim", "web", "zip"), high=1.475, low=1.000, wide=.158, deep=.135, patches=((-.040, .050, .060, .016, "trim", 0),))
    # sleeping mat strapped under it
    q = pk.P(1.000, 180) + vec(0, -.050, -.044)
    lathe(X, [(.012, -.205), (.046, -.203), (.050, -.196), (.050, .196), (.046, .203), (.012, .205)], q, (1, 0, 0), "roll", CH_, 28)
    for k in range(3):
        lathe(X, [(.012 + .012 * k, .2036), (.0145 + .012 * k, .2048), (.017 + .012 * k, .2036)], q, (1, 0, 0), "roll", CH_, 24, caps=(False, False))
        lathe(X, [(.012 + .012 * k, .2036), (.0145 + .012 * k, .2048), (.017 + .012 * k, .2036)], q, (-1, 0, 0), "roll", CH_, 24, caps=(False, False))
    for s in (1, -1):
        ring = [q + vec(s * .105, math.cos(a) * .0508, math.sin(a) * .0508) for a in np.linspace(math.pi / 2, math.pi * 2.5, 21)]
        strap(X, ring, [unit(r - q - vec(s * .105, 0, 0)) for r in ring], .020, .0026, "web", CH_, 34, art=art_web)
        strap(X, [ring[0] + vec(0, 0, -.004), ring[0] + vec(0, .010, .030)], [vec(0, 1, 0), vec(0, 1, 0)], .020, .0026, "web", CH_, 6, art=art_web)
    sneakers(D.B, D.S, D.mats, swoop=False, rise=HEM + .010)
    return D.done(1.80, hair)


if __name__ == "__main__":
    finish(build_survivor_2(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
