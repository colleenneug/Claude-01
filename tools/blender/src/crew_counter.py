# ============================================================================
#  CREW COUNTER  (id: crew_counter)   service post, 3 m wide
#  Worn steel desk with a hologram hanging over it, a cluttered top (tablets,
#  mugs, tools) and shelves behind, full of crates and gear. Bones: root, hologram
# ============================================================================
ID = "crew_counter"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
DF, TOP = .62, 1.02                                                           # the desk's middle (toward the visitor) and its height


def desk(M, S):
    # plinth and body: three bays with frames, a lit kick line
    cube(M, 0, DF - .02, .06, 2.86, .60, .12, "dark", .010)
    cube(M, 0, DF, .55, 2.92, .60, .86, "dark", .010)
    cube(M, 0, DF + .285, .145, 2.70, .020, .028, "strip", .006)
    A = lambda *w, **k: skin(.45, words=w, **{**dict(wear=1.5), **k})
    for i, (x, w, m, art) in enumerate(((-1.00, .86, "enamel", A(("POST 3", -.15, .55, .085, 0, "decal"))), (0, 1.02, "blue", A(hatch=0, vent=0, extra=lambda d: (patch(d, .12, -.12, .40, .30, 4, .95, bare=True), d.scuffs(6, (.08 * K, .3 * K))))), (1.00, .86, "enamel", A(extra=lambda d: d.vents(0, -.12 * K, .5 * K, .26 * K, 6))))):
        pan(M, S, x, DF + .292, .58, w, .74, m, art, .036, bev=.012, step=.5, cut=.05)
        pan(M, S, x, DF - .292, .58, w, .74, "blue", A(rivets=.8, hatch=.4), .020, "back", bev=.008, step=.6)
    for x in (-1.455, -.535, .535, 1.455):
        cube(M, x, DF + .315, .56, .075, .085, .88, "steel", .012, 2)
        bolts_on(M, [(x, DF + .357, z) for z in (.24, .56, .88)], MUZZLE, .012, .010)
    for s in (-1, 1):
        pan(M, S, s * 1.462, DF, .56, .56, .84, "enamel", A(("CRADLE", 0, .2, .075, 0, "decal")), .030, "right" if s > 0 else "left", bev=.012, step=.5, cut=.05)
    # hazard edge and the worn top: steel sheet with a raised rim, a rubber mat
    cube(M, 0, DF + .01, TOP - .035, 3.0, .76, .05, "steel", .012, 2)
    pan(M, S, 0, DF + .392, TOP - .036, 2.94, .036, "yellow_", lambda d: (d.stripes(np.full_like(d.x, -1), .14 * K, "rubber", 45), flake(d, .30, .10, "trim", streaks=0)), .003, bev=.001, step=2)
    pan(M, S, 0, DF + .01, TOP - .012, 2.96, .72, "blue", lambda d: (plain(.4, .02)(d), flake(d, .42, .22, "trim", streaks=0), d.scrapes(46, (.05 * K, .35 * K), (.0008 * K, .003 * K)), rings(d), d.scuffs(8, (.1 * K, .35 * K))), .012, "up", bev=.003, step=.5)
    pan(M, S, .10, DF + .06, TOP, .82, .46, "hose", lambda d: d.stripes(d.box(0, 0, d.w * .9, d.t * .86), .016 * K, "cut", 0, .5), .005, "up", bev=.002, step=.5, cut=.02)
    beam(M, (-1.48, DF - .355, TOP + .012), (1.48, DF - .355, TOP + .012), .012, .034, "steel", "box", bev=.003)


def rings(d):
    """Tea stains."""
    g = d.rng.uniform
    for _ in range(9):
        x, y = g(-.45, .45) * d.w, g(-.4, .4) * d.t
        d.paint("stain", np.abs(d.disc(x, y, .041 * K)) - .0022 * K, g(.35, .8), .004 * K)


def clutter(M, S):
    z = TOP + .001
    # projector for the hologram: a low console with a lens bar
    cube(M, .98, DF - .06, z + .045, .66, .26, .09, "dark", .018, 2)
    pan(M, S, .98, DF + .072, z + .045, .56, .060, "screen", lambda d: ([d.paint("glow", d.box((-.24 + .032 * i) * K, 0, .020 * K, .024 * K * (.5 + .5 * abs(math.sin(i * 1.7)))), .9, .0004) for i in range(9)], d.text("POST 3", .14 * K, 0, .024 * K, 0, "decal", .15)), .004, bev=.001)
    cube(M, .98, DF - .06, z + .098, .56, .045, .018, "holo_lamp", .006, 2)
    for s in (-1, 1):
        turnpart(M, [(.022, 0), (.022, .020), (.014, .026), (0, .027)], (.98 + s * .305, DF - .06, z + .088), Z_, "steel", 14)
    # tablets, mugs, tools
    tablet(M, S, (.12, DF + .08, z + .006), 9, .27, .19, "MANIFEST", 0, 2)
    tablet(M, S, (-.34, DF + .12, z), -16, .22, .16, "ORDERS", 0, 5)
    cube(M, -.92, DF - .10, z + .055, .30, .20, .11, "steel", .012, 2)            # small box the third tablet leans on
    tablet(M, S, (-.92, DF + .045, z + .070), 4, .25, .18, "SHIFT C", 62, 7)
    mug(M, (-.60, DF + .19, z), "white_", yaw=-140)
    mug(M, (.46, DF - .19, z), "red_", yaw=30, r=.043)
    mug(M, (-1.28, DF + .16, z), "yellow_", yaw=200, tea=None)
    spanner(M, (-.10, DF + .26, z), .25, 14)
    spanner(M, (-.055, DF + .20, z), .19, 30)
    driver(M, (.40, DF + .23, z), .22, -20)
    driver(M, (.45, DF + .26, z), .17, 8, "yellow_")
    hammer(M, (-1.16, DF - .22, z), .30, 24, "red_")
    turnpart(M, [(0, .003), (.074, .0), (.080, .006), (.084, .022), (.080, .023), (.074, .007), (0, .007)], (-.14, DF - .20, z), Z_, "steel", 22, caps=(False, False))
    g = np.random.default_rng(8)
    for i in range(16):                                                       # bolts and nuts in a tin dish
        a, r = g.uniform(0, 6.28), g.uniform(0, .058)
        turnpart(M, [(.0075, 0), (.0075, .006), (.0036, .0065), (.0036, .022), (0, .0225)], (-.14 + r * math.cos(a), DF - .20 + r * math.sin(a), z + .008 + g.uniform(0, .008)), unit(at(g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(0, .8))), "steel" if i % 3 else "case", 6)
    # desk lamp on a bent arm
    x, f = -1.30, DF - .22
    drum(M, (x, f, z), Z_, .075, .022, "dark", 22, .006)
    run(M, [(x, f, z + .02), (x - .02, f, z + .28), (x + .16, f + .06, z + .47)], .0085, "steel", 8, .03)
    turnpart(M, [(.020, 0), (.028, .012), (.030, .045), (.072, .120), (.070, .121), (.026, .048), (0, .046)], (x + .145, f + .055, z + .50), unit(at(.45, .30, -1)), "red_", 22, caps=(False, False))
    turnpart(M, [(0, 0), (.022, .004), (.030, .022), (.020, .040), (0, .046)], (x + .165, f + .067, z + .455), unit(at(.45, .30, -1)), "strip", 14, wear=False)
    # papers, a bell for service, pens
    for i, (x, f, y) in enumerate(((-.70, DF - .06, 12), (-.67, DF - .07, 4), (-.71, DF - .05, -7))):
        pan(M, S, x, f, z + .0008 * i, .20, .27, "paper", form if i == 2 else plain(), .0009, "up", bev=.0004, step=.2, yaw=y)
    run(M, [(-.78, DF - .02, z + .008), (-.65, DF + .02, z + .008)], .0042, "blue", 8)
    turnpart(M, [(.040, 0), (.040, .006), (.034, .008), (.034, .010), (.030, .026), (.014, .036), (.004, .037), (.004, .044), (.007, .046), (0, .049)], (.70, DF + .22, z), Z_, "case", 22)
    # cables down the back
    run(M, [(1.24, DF - .12, z + .05), (1.36, DF - .26, z + .03), (1.40, DF - .372, z - .04), (1.38, DF - .36, .50), (1.30, DF - .37, .02)], .010, "hose", 8, .06)
    run(M, [(-1.30, DF - .29, z + .012), (-1.32, DF - .372, z - .03), (-1.30, DF - .365, .4), (-1.34, DF - .37, .02)], .006, "hose", 7, .05)


def form(d):
    d.text("WORK ORDER", -.01 * K, .105 * K, .014 * K, 0, "decal")
    for i in range(10):
        d.paint("decal", d.box((-.012 - .006 * (i % 4)) * K, (.080 - .017 * i) * K, (.145 - .012 * (i % 4)) * K, .0035 * K), .6)
    d.paint("accent", d.box(.055 * K, -.105 * K, .055 * K, .030 * K, 12), .8)


def shelves(M, S):
    fb = -.78                                                                 # middle of the rack, behind the crew member
    H = 2.25
    for x in (-1.46, 0, 1.46):
        for f in (fb - .19, fb + .19):
            beam(M, (x, f, 0), (x, f, H), .045, .045, "steel", "L", .006)
        for z in (.30, 1.0, 1.7):
            run(M, [(x, fb - .19, z), (x, fb + .19, z + .42)], .008, "steel", 6)
    cube(M, 0, fb - .209, H / 2, 2.96, .010, H, "dark", .003)
    for x, w, m in ((-.99, .96, "enamel"), (0, 1.0, "blue"), (.99, .96, "enamel")):      # painted boards screwed on behind
        cube(M, x, fb - .219, H / 2, w, .012, H - .02, m, .004)
        bolts_on(M, [(x + q, fb - .225, z) for q in (-.42, .42) for z in (.10, H / 2, H - .10)], (0, 1, 0), .011, .004)
    zs = (.12, .72, 1.27, 1.80)
    for i, z in enumerate(zs):
        cube(M, 0, fb, z, 2.96, .42, .028, "blue" if i % 2 else "enamel", .006)
        beam(M, (-1.48, fb + .205, z + .012), (1.48, fb + .205, z + .012), .010, .055, "steel", "box", bev=.002)
    pan(M, S, 0, fb + .19, H + .05, 2.96, .17, "enamel", lambda d: (skin(.7, hatch=0, vent=0, notes=0)(d), [d.text(w_, x_ * K, 0, .078 * K, 0, "decal", .19) for w_, x_ in (("STORES", -.98), ("TOOLS", 0), ("REPAIRS", .98))]), .020, bev=.006, step=.8)
    cube(M, 0, fb, H + .05, 2.96, .38, .168, "blue", .006)
    cube(M, -.72, fb + .17, 1.755, 1.2, .030, .022, "strip", .006)
    cube(M, .72, fb + .17, 1.755, 1.2, .030, .022, "strip", .006)
    b = lambda i: zs[i] + .014
    # bottom: heavy cases
    crate(M, S, (-1.05, fb, b(0)), .66, .36, .40, 0, "olive_", [("TOOLS", 0, 0, .085)], seed=2)
    crate(M, S, (-.32, fb, b(0)), .60, .34, .46, 2, "enamel", [("AIR 04", 0, .05, .090)], True, seed=3)
    crate(M, S, (.42, fb + .01, b(0)), .64, .36, .34, -2, "red_", [("MEDICAL", 0, 0, .070)], seed=4)
    for i, x in enumerate((.92, 1.07, 1.22, 1.36)):
        canister(M, (x, fb + .02, b(0)), .066, .40, ("yellow_", "blue", "red_", "yellow_")[i], None, seg=16)
    # second: tins, gear, a spare helmet
    crate(M, S, (-1.18, fb, b(1)), .42, .32, .30, 3, "blue", [("FUSES", 0, 0, .060)], seed=5, handles=False)
    crate(M, S, (-.72, fb + .02, b(1)), .38, .30, .24, -5, "olive_", [("SEALS", 0, 0, .055)], seed=6, handles=False)
    crate(M, S, (-.70, fb + .01, b(1) + .247), .34, .27, .18, 6, "enamel", [("7B", 0, 0, .06)], seed=7, handles=False)
    coil(M, (-.22, fb + .02, b(1)), .150, .013, 5, "yellow_")
    coil(M, (-.22, fb + .02, b(1) + .072), .120, .010, 4, "hose")
    helmet(M, S, (.32, fb + .02, b(1)))
    for i, (x, r, h, m) in enumerate(((.66, .055, .13, "steel"), (.79, .055, .13, "red_"), (.725, .055, .13, "white_"), (.92, .045, .20, "blue"), (1.03, .045, .20, "blue"))):
        z = b(1) + (.134 if i == 2 else 0)
        turnpart(M, [(0, 0), (r * .96, 0), (r, .004), (r, h - .004), (r * .96, h), (r * .92, h - .004), (0, h - .004)], (x, fb + .06, z), Z_, m, 18)
    crate(M, S, (1.27, fb, b(1)), .30, .30, .34, 0, "yellow_", [("O2", 0, 0, .085)], seed=8, handles=False)
    # third: books, rolled blanket, radio, boxes
    x = -1.42
    g = np.random.default_rng(3)
    for i in range(11):
        t = g.uniform(.022, .050)
        upright_book(M, x + t / 2, fb + .05, b(2), t, g.uniform(.15, .19), g.uniform(.20, .27), ("cover1", "cover2", "cover3", "wool", "wool2")[int(g.integers(0, 5))], 0 if i < 9 else -9)
        x += t + .003 + (.012 if i >= 8 else 0)
    for i, (z, r) in enumerate(((.085, .083), (.245, .078))):
        roll_up(M, (-.62 + .02 * i, fb + .02, b(2) + z), r, .54 - .04 * i, "wool" if i == 0 else "wool2", 90)
    radio(M, S, (.10, fb + .04, b(2)))
    crate(M, S, (.68, fb, b(2)), .52, .34, .26, 0, "enamel", [("FILTERS", 0, 0, .060)], seed=9)
    crate(M, S, (.66, fb + .01, b(2) + .27), .40, .28, .17, 7, "blue", [("C-12", 0, 0, .055)], seed=10, handles=False)
    crate(M, S, (1.22, fb, b(2)), .40, .34, .38, -3, "olive_", [("CELLS", 0, .05, .065)], True, seed=11, handles=False)
    # top: long tube, crate, coil, plant pot (someone cares)
    crate(M, S, (-1.02, fb, b(3)), .72, .34, .26, 1, "enamel", [("SPARES", 0, 0, .070)], seed=12)
    canister(M, (-.55, fb + .07, b(3) + .070), .070, .82, "yellow_", X_, seg=18)
    canister(M, (-.50, fb - .08, b(3) + .070), .070, .72, "blue", X_, seg=18)
    turnpart(M, [(0, .0), (.055, 0), (.075, .13), (.080, .135), (.080, .15), (.070, .15), (.066, .13), (0, .125)], (.60, fb + .06, b(3)), Z_, "case", 18, caps=(False, False))
    for i in range(15):
        a = i * 2.4
        L = .10 + .012 * i
        base = np.array((.60, fb + .06, b(3) + .125))
        tip = lambda k: tuple(base + vec(math.cos(a) * L * k * 1.1, math.sin(a) * L * k * .8, L * (1.5 * k - 1.15 * k * k) + .02))
        P = [g3(*tip(k)) for k in (0, .3, .6, .85, 1)]
        grid_tube(M, rings_along(P, lambda i_: [(w * K, h * K) for w, h in ((-.014 * (.35 + 1.3 * i_ / 4) * (1.05 - .24 * i_), 0), (0, -.0012), (.014 * (.35 + 1.3 * i_ / 4) * (1.05 - .24 * i_), 0), (0, .0016))]), "leaf", RT)
    crate(M, S, (1.10, fb, b(3)), .62, .34, .28, -2, "red_", [("DIVISION", 0, 0, .065)], seed=13)


def helmet(M, S, p):
    """Old pressure helmet: shell, gold visor, neck ring."""
    x, f, z = p
    turnpart(M, [(.112, 0), (.120, .004), (.120, .028), (.112, .034), (.118, .050), (.140, .100), (.146, .150), (.134, .205), (.100, .250), (.050, .274), (0, .280)], p, Z_, "white_", 28)
    rows = []
    for v in np.linspace(-1, 1, 7):
        row = []
        for u in np.linspace(-62, 62, 13):
            a = rad(u)
            r = .149 - .010 * v * v + .012 * math.cos(a * 1.4)
            row.append(g3(x + r * math.sin(a), f + r * math.cos(a), z + .150 + .062 * v * (1 - .25 * (u / 62) ** 2)))
        rows.append(row)
    V = [q for r in rows for q in r]
    F = [[i * 13 + j, i * 13 + j + 1, (i + 1) * 13 + j + 1, (i + 1) * 13 + j] for i in range(6) for j in range(12)]
    if inside_out(V, F):
        F = [q[::-1] for q in F]
    M.add(V, F, [[(V[k][0], V[k][2]) for k in q] for q in F], "visor_", RT)
    rim = [rows[0][j] for j in range(13)] + [rows[i][12] for i in range(1, 7)] + [rows[6][j] for j in range(11, -1, -1)] + [rows[i][0] for i in range(5, -1, -1)]
    grid_tube(M, rings_along(rim, lambda i: [(.007 * K * math.cos(a), .007 * K * math.sin(a)) for a in np.linspace(0, 6.2832, 8, endpoint=False)]), "red_", RT, (False, False))
    for s in (-1, 1):
        drum(M, (x + s * .138, f - .01, z + .150), X_ * s, .038, .020, "steel", 16, .005)


def radio(M, S, p):
    x, f, z = p
    cube(M, x, f, z + .11, .40, .17, .21, "olive_", .020, 2)
    pan(M, S, x, f + .083, z + .11, .36, .17, "dark", lambda d: (d.stripes(d.disc(-.10 * K, 0, .062 * K), .010 * K, "cut", 0, .9), d.groove(np.abs(d.disc(-.10 * K, 0, .068 * K)), .003 * K, .001), d.paint("glow", d.box(.085 * K, .045 * K, .13 * K, .035 * K), .8), d.text("88 4", .085 * K, .045 * K, .022 * K, 0, "cut")), .006, bev=.002)
    for i in range(3):
        turnpart(M, [(.016, 0), (.016, .014), (.012, .018), (0, .018)], (x + .035 + .05 * i, f + .088, z + .065), MUZZLE, "steel", 14)
    run(M, [(x - .14, f, z + .20), (x - .14, f, z + .255), (x + .14, f, z + .255), (x + .14, f, z + .20)], .007, "steel", 8, .02)
    run(M, [(x + .17, f - .04, z + .20), (x + .26, f - .04, z + .52)], .0025, "steel", 6)


def hologram(M, S):
    pan(M, S, .98, DF - .06, TOP + .48, .86, .60, "holo", page, .002, bev=.0005, step=1, tilt=9, bone="hologram")


def page(d):
    readout(d, "POST 3  STORES", 8, True, frame=.014, seed=12)
    for y in np.arange(-.29, .29, .018):                                      # faint raster you can see through
        d.paint("glow", np.maximum(np.abs(d.y - y * K) - .0008 * K, np.abs(d.x) - .41 * K), .26, .0003)
    for s in (-1, 1):                                                         # beams down to the projector
        d.paint("glow", d.box(s * .36 * K, -.293 * K, .06 * K, .004 * K), 1.0, .0003)


COUNTER_BONES = [(RT, None, (0, 0, 0), (0, 0, .5)), ("hologram", RT, (.98, DF - .06, TOP + .14), (.98, DF - .06, TOP + .6))]


def build_crew_counter():
    paints = {**CRADLE_PAINT, "white_": ((.62, .60, .55), (.50, .49, .45)), "olive_": ((.150, .165, .095), (.105, .120, .066)), "case": ((.50, .32, .10), (.36, .22, .07)), "leather_": ((.120, .055, .024), (.075, .034, .015)), "visor_": ((.60, .33, .06), (.42, .20, .03))}
    return build_place("Crew Counter", 1.70, {"counter_desk": lambda M, S: (desk(M, S), clutter(M, S)), "counter_shelves": shelves, "counter_holo_cape": hologram}, COUNTER_BONES, res=1350, use=("screen", "holo", "paper", "leaf"), paints=paints,
                       lamps_={"strip": (1.0, .60, .22), "holo_lamp": (.10, .80, 1.0)}, screen=((.04, .62, .90), (1.0, .46, .08)), cloths=dict(cover1=((.045, .075, .050), (.070, .105, .070)), cover2=((.190, .125, .050), (.250, .170, .075)), cover3=((.035, .040, .060), (.060, .068, .095)), wool=((.120, .035, .025), (.200, .060, .040)), wool2=((.060, .085, .100), (.105, .140, .160))), **{**CRADLE, "wear": .026})


if __name__ == "__main__":
    finish(build_crew_counter(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
