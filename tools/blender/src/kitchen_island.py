# needs: home
# needs: household
# ============================================================================
#  KITCHEN ISLAND  (id: kitchen_island)   3 m by 1.4 m
#  White cupboards on three sides under a grey stone top that reaches out over
#  two bar stools. A bowl of fruit, a cookbook left open, letters and keys.
#  The front is the stool side.   Bone: root
# ============================================================================
ID = "kitchen_island"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, T = 3.0, 1.40, .920
TH = .044
CB, CF = -D / 2 + .062, .285                                                  # cupboards: working side, stool side


def base(M, S):
    x1 = W / 2 - .040
    z0, z1 = .095, T - TH - .002
    # working side: drawers and doors that look to the back
    cabinets(M, S, -x1, x1, CF - .024, CB, z0, z1, [(.60, "drawers", ((.24, 0), (.38, 0), (.38, 0))), (.86, "doors", 0), (.60, "over", 1), (2 * x1 - 2.06, "doors", 0)], seed=5, turned=180, ends=(False, False))
    # panelled ends and stool side
    q = place((0, CF - .021, (z0 + z1) / 2))
    n = 4
    for i in range(n):
        w = 2 * x1 / n
        shaker(M, S, sub(q, -x1 + w * (i + .5), 0, 0), w - .002, z1 - z0, seed=40 + i, fr=.075)
    for s in (-1, 1):
        e = sub(place((s * (x1 - .020), (CB + CF) / 2 - .001, (z0 + z1) / 2)), 0, 0, 0, -90 * s)
        l = CF - CB - .044
        for k in (-1, 1):
            shaker(M, S, sub(e, k * l / 4, 0, 0), l / 2 - .001, z1 - z0, seed=50 + k + 3 * s, fr=.075)
        for f in (CF - .010, CB + .012):                                      # corner posts
            cube(M, s * (x1 - .009), f, (z0 + z1) / 2, .036, .036, z1 - z0, "cupboard", .003, 2)
        cube(M, s * (x1 - .060), (CB + CF) / 2, z0 / 2, .020, CF - CB - .12, z0, "cupboard", .002)
    cube(M, 0, CF - .070, z0 / 2, 2 * x1 - .12, .018, z0, "cupboard", .002), cube(M, 0, CB + .070, z0 / 2, 2 * x1 - .12, .018, z0, "cupboard", .002)
    cube(M, 0, (CB + CF) / 2, .060, 2 * x1 - .15, CF - CB - .16, .070, "pl_black", .002)
    # stone top, brackets that carry the part over the stools
    slab_with_hole(M, place((0, 0, T)), W, D, TH, (.52, .40, .055, -.62, -.30), "stonetop", .012, .005)
    for x in (-1.20, 0, 1.20):
        prism(M, [(0, 0), (.26, 0), (.26, -.018), (.030, -.20), (0, -.20)], MUZZLE, Z_, .036, (x + .018, CF - .001, T - TH - .001), "cupboard", .004, 2)
    # hob let into the hole: black glass with its rings
    q = place((-.62, -.30, T))
    bx(M, q, 0, 0, -.008, .56, .44, .022, "pl_black", .003, 2)
    bx(M, q, 0, 0, .0032, .57, .45, .0036, "chrome", .0012, 1)

    def hob(d):
        for x, y, r in ((-.135, .075, .080), (.135, .080, .062), (-.140, -.095, .062), (.130, -.070, .088)):
            for k in (1, .62):
                d.paint("decal", np.abs(d.disc(x * K, y * K, r * k * K)) - .0009 * K, .8)
        for i in range(5):
            d.paint("decal", np.abs(d.disc((-.06 + .03 * i) * K, -.195 * K, .0062 * K)) - .0006 * K, .8)
        d.stain(.13 * K, -.07 * K, .06 * K, .5)
    sheet(M, S, q, 0, 0, .0048, .556, .436, "hob_", hob, "up", .0014, .0005, .3, .002)


def on_top(M, S):
    q = place((0, 0, T + .0004))
    # fruit bowl
    b = sub(q, .34, -.06, 0)
    turnpart(M, [(0, .006), (.066, .006), (.070, 0), (.076, 0), (.080, .007), (.130, .034), (.170, .078), (.178, .098), (.174, .101), (.164, .082), (.124, .044), (.070, .018), (0, .015)], b(0, 0, 0), Z_, "wood", 44, caps=(False, False))
    for i, (x, y, z, k, a) in enumerate(((-.085, .015, .040, "apple", 10), (-.020, .085, .042, "orange", 0), (.070, .062, .040, "apple_g", 50), (.088, -.030, .040, "orange", 0), (.012, -.080, .042, "apple", 100), (-.066, -.066, .044, "pear", 0), (.005, .005, .030, "apple", 30), (-.040, .015, .098, "orange", 0), (.040, -.010, .098, "apple", 70), (.018, .056, .102, "apple_g", 5))):
        o = sub(b, x, y, z, a, (i % 3 - 1) * 14, (i % 2) * 12)
        orange(M, o) if k == "orange" else pear(M, sub(o, 0, 0, 0, 0, 30, 30)) if k == "pear" else apple(M, o, .036, k, i)
    for i in range(4):                                                        # bananas over the side of the bowl
        banana(M, sub(b, .085 + .012 * i, -.052 + .030 * i, .094 + .008 * (i % 2), 48 + 9 * i, 0, -14), .185, .0165)
    apple(M, sub(q, .605, .115, .0, 0, 0, 62), .036, "apple", 9), orange(M, sub(q, .66, -.09, .0005, 40))
    # cookbook on its page, a mixing bowl with a spoon, eggs, flour
    open_book(M, S, sub(q, -.10, .20, 0, -8), .195, .265, "cover4")
    m = sub(q, -.42, .235, 0)
    bowl_of(M, m, .120, .105, "porcelain"), turnpart(M, [(.092, .044), (.06, .050), (0, .053)], m(0, 0, 0), Z_, "crumb", 24, caps=(False, False), wear=False)
    pipe(M, m, [(.02, .01, .050), (.105, -.045, .125), (.175, -.080, .180)], .0055, "wood_z", 9)
    e = sub(q, -.70, .245, 0, 9)
    bx(M, e, 0, 0, .014, .19, .10, .028, "card_", .005, 2)
    for i in range(5):
        for j in range(2):
            if (i, j) not in ((3, 1), (4, 1), (4, 0)):
                turnpart(M, [(0, 0), (.012, .003), (.020, .015), (.0205, .024), (.016, .040), (.008, .049), (0, .051)], e(-.074 + .037 * i, -.024 + .048 * j, .012), Z_, "egg", 14, wear=False)
    # letters, keys, two mugs, a phone with a last message on it
    g = np.random.default_rng(6)
    for i, (x, y, a) in enumerate(((1.02, -.18, 18), (1.05, -.15, -9), (1.00, -.14, 41))):
        sheet(M, S, sub(q, x, y, .0004 + .0011 * i, a), 0, 0, 0, .220, .110, "paper", lambda d: (d.paint("accent", d.box(d.w * .40, d.t * .28, .020 * K, .024 * K), .9), [d.paint("decal", d.box(.01 * K, (-.006 - .010 * j) * K, (.075 - .015 * j) * K, .0022 * K), .8) for j in range(3)], d.groove(np.abs(d.y - d.t * .5 + np.abs(d.x) * .62), .0012 * K, .0003, .5)), "up", .0010, .0002, .2, .001, seed=i)
    p = sub(q, .86, .30, 0, -24)
    bx(M, p, 0, 0, .0045, .074, .152, .0085, "pl_black", .0035, 3)
    sheet(M, S, p, 0, 0, .0086, .068, .144, "screen", lambda d: (d.text("NO SIGNAL", 0, d.t * .34, .0085 * K, 0, "decal", .15), d.paint("glow", d.box(0, d.t * .06, d.w * .80, d.t * .26), .55), d.text("WHERE", 0, d.t * .11, .0095 * K, 0, "decal", .15), d.text("ARE YOU", 0, d.t * .01, .0095 * K, 0, "decal", .15)), "up", .0008, .0002, .2, .001, seed=2)
    mug(M, sub(q, -1.10, .30, 0, 200), "pl_mint", fill="sauce"), mug(M, sub(q, 1.17, .36, 0, 30), "pl_yellow", fill="sauce")
    k = sub(q, 1.24, .08, 0, 30)
    run(M, [k(.014 * math.cos(a), .014 * math.sin(a), .0024 + .001 * math.sin(a)) for a in np.linspace(0, 6.2832, 21)], .0011, "chrome", 6, ends=(False, False))
    for a in (-30, 15, 70):
        o = sub(k, .014 * math.cos(rad(a)), .014 * math.sin(rad(a)), .0008, a)
        turnpart(M, [(.0105, 0), (.0110, .0006), (.0110, .0018), (.0105, .0024), (0, .0024)], o(.011, 0, 0), Z_, "brass" if a == 15 else "chrome", 16)
        bx(M, o, .037, 0, .0012, .034, .0070, .0022, "brass" if a == 15 else "chrome", .0004)
    # a pan left on the hob
    r = sub(q, -.755, -.225, .0066, 205)
    turnpart(M, [(0, 0), (.088, 0), (.094, .004), (.112, .040), (.1145, .042), (.111, .043), (.092, .007), (0, .005)], r(0, 0, 0), Z_, "pl_black", 36, caps=(False, False))
    grid_tube(M, [[np.array(g3(*r(.104 + .19 * t, a, .036 + .020 * math.sin(t * 2.2) + b))) for a, b in rounded(.020 + .008 * t, .011, .004, 3)] for t in np.linspace(0, 1, 8)], "pl_black", RT)


def stools(M, S):
    for x, f, a in ((.42, .520, 12), (1.02, .500, -20)):
        bar_stool(M, place((x, f, 0), a), .665, .172, "wood", "pl_black")
    # a cardigan dropped over one of them
    x, f, z = 1.02, .500, .668
    draped(M, [(f - .185, z - .19), (f - .180, z - .06), (f - .165, z + .004), (f - .05, z + .010), (f + .06, z + .010), (f + .165, z + .006), (f + .182, z - .05), (f + .186, z - .30)], (f, z - .10), x - .125, .25, ("knit", "knit"), .012, 6, .06, .009, 34, 24, waves=2.2)


def build_kitchen_island():
    tinted("egg", (.560, .360, .220), (.620, .440, .300), .55, 20, .0001)
    tinted("card_", (.330, .300, .260), (.290, .260, .220), .9, 30, .0008)
    tinted("hob_", (.012, .012, .014), (.018, .018, .020), .10, 7, .0)
    return build_place("Kitchen Island", 1.70, {"island_base": lambda M, S: (base(M, S), stools(M, S)), "island_top": on_top}, res=1500,
                       use=("cupboard", "stonetop", "wood", "wood_z", "porcelain", "chrome", "inox_x", "hob_", "paper", "print", "ink", "screen", "egg", "card_", "apple", "apple_g", "orange", "banana", "pear", "stalk", "crumb", "sauce", *PLASTIC), paints=daily(), walls=CASES, cloths=dict(knit=((.085, .125, .150), (.125, .175, .205)), **COVERS),
                       screen=((.50, .66, .80), (1.0, .46, .08)), accent=((.42, .035, .028), (.34, .028, .022)), mark=(.05, .05, .055), wear=.004, dusty=.06, dustcol=(.45, .42, .37), dirt=(.11, .10, .085))


if __name__ == "__main__":
    finish(build_kitchen_island(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
