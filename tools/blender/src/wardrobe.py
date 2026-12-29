# needs: home
# needs: household
# ============================================================================
#  WARDROBE  (id: wardrobe)   fitted wardrobe and drawer unit, 3 m wide
#  Pale wood. Two sliding mirror doors, the right one half open on a rail of
#  clothes; drawers and open shelves on the right; shoe boxes on top. Somebody
#  packed in a hurry. Back to the wall. Bone: root
# ============================================================================
ID = "wardrobe"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, TOP = 3.0, 1.8, 2.085
FR = .800                                                                     # front of the carcass
XS = .560                                                                     # the upright between clothes and drawers
TH = .030
IN = .10                                                                      # the closet's own back wall


def carcass(M, S):
    x0, x1, b = -W / 2, W / 2, -D / 2
    # sides: three boards each, a skirting, a rail along the top
    for s in (-1, 1):
        for i in range(3):
            l = (FR - b) / 3
            cube(M, s * (W / 2 - TH / 2), b + l * (i + .5), (.09 + TOP) / 2, TH, l - .003, TOP - .09, "pale_z", .003, 2)
        cube(M, s * (W / 2 - TH / 2), (FR + b) / 2, .045, TH, FR - b, .088, "pale_y", .003, 2)
    # top, back, plinth, uprights
    for i in range(3):
        l = (FR + .012 - b) / 3
        cube(M, 0, b + l * (i + .5), TOP - TH / 2, W - 2 * TH - .001, l - .002, TH, "pale_x", .003, 2)
    for i in range(4):
        w = (W - .08) / 4
        cube(M, -W / 2 + .04 + w * (i + .5), b + .008, (.05 + TOP) / 2, w - .003, .012, TOP - .07, "pale_z", .002)
    cube(M, 0, FR - .050, .043, W - 2 * TH - .001, .020, .086, "pale_x", .002)
    for x, f0 in ((XS, IN - .01),):
        cube(M, x, (f0 + FR) / 2, (.09 + TOP) / 2 - TH / 2, TH, FR - f0, TOP - .09 - TH, "pale_z", .003, 2)
    cube(M, (x0 + XS) / 2, IN, (.09 + TOP) / 2, XS - x0 - TH, .014, TOP - .12, "pale_z", .002)
    cube(M, (x0 + XS) / 2, (IN + FR) / 2, .098, XS - x0 - 2 * TH + .03, FR - IN, .020, "pale_x", .002)
    cube(M, (x0 + XS) / 2, (IN + FR - .13) / 2, 1.900, XS - x0 - 2 * TH + .03, FR - IN - .13, .020, "pale_x", .002, 2)     # shelf over the rail
    # drawers' side: dividing shelves and back
    cube(M, (XS + x1) / 2, IN + .10, (.98 + TOP) / 2, x1 - XS - TH, .012, TOP - 1.0, "pale_z", .002)
    for z in (.985, 1.520):
        cube(M, (XS + x1) / 2, (IN + .10 + FR) / 2, z, x1 - XS - TH - .001, FR - IN - .10, .026, "pale_x", .003, 2)
    # tracks: twin channels above and below
    for z, h in ((TOP - TH - .016, .032), (.112, .010)):
        for f in (FR - .010, FR - .046, FR - .082):
            cube(M, (x0 + XS) / 2, f, z, XS - x0 - 2 * TH + .03, .004, h, "inox_x", .0008)
        cube(M, (x0 + XS) / 2, FR - .046, z + (h / 2 - .002 if z > 1 else -h / 2 + .001), XS - x0 - 2 * TH + .03, .076, .003, "inox_x", .0006)


def door(M, S, xc, f, w, seed, crack=False):
    z0, z1 = .118, TOP - TH - .012
    q = place((xc, f, (z0 + z1) / 2))
    h = z1 - z0
    b = .034
    for s in (-1, 1):
        bx(M, q, s * (w / 2 - b / 2), 0, 0, b, .026, h, "inox", .003, 2)
        bx(M, q, 0, 0, s * (h / 2 - b / 2), w - 2 * b, .024, b, "inox_x", .003, 2)
        # finger groove down the stile
        bx(M, q, s * (w / 2 - b / 2), .0125, .0, .010, .003, .34, "dark", .0008)
    for k in (-.18, .19):                                                     # glazing bars split each door in three
        bx(M, q, 0, .001, h * k, w - 2 * b, .020, .016, "inox_x", .002, 2)
    bx(M, q, 0, -.006, 0, w - 2 * b + .004, .006, h - 2 * b + .004, "pale_z", .001)

    def glass(d, hit=False):
        d.m["tone"] = np.full_like(d.x, .5)
        n_ = noise2(d, .30, 4)
        d.paint("stain", .012 * K - d.rim + (n_ - .5) * .02 * K, .55, .012 * K)
        for _ in range(3):                                                    # finger marks
            x, y = d.rng.uniform(-.35, .35) * d.w, d.rng.uniform(-.3, .3) * d.t
            for i in range(4):
                d.paint("stain", np.hypot((d.x - x - i * .022 * K), (d.y - y - .012 * K * (i % 3)) * .6) - .007 * K, .30, .004 * K)
        if hit:
            a0 = (.18 * d.w, -.12 * d.t)
            for i in range(11):
                a = i * .571 + d.rng.uniform(-.2, .2)
                P = [a0]
                for j in range(5):
                    a += d.rng.uniform(-.28, .28)
                    P.append((P[-1][0] + math.cos(a) * .09 * K, P[-1][1] + math.sin(a) * .09 * K))
                d.groove(d.path(P), .0016 * K, .0012, 1.0)
            for r in (.035, .080):
                d.groove(np.abs(np.hypot(d.x - a0[0], d.y - a0[1]) + (n_ - .5) * .05 * K - r * K), .0012 * K, .0008, .8)
    edges = [-h / 2 + b, h * -.18, h * .19, h / 2 - b]
    for i, (a, c) in enumerate(zip(edges, edges[1:])):
        sheet(M, S, q, 0, -.0030, (a + c) / 2, w - 2 * b - .001, c - a - .012, "mirror", (lambda d, i=i: glass(d, crack and i == 1)), "front", .004, .0012, .6, .004, seed=seed * 7 + i)


def drawers(M, S):
    x0, x1 = XS + TH / 2, W / 2 - TH
    xc, w = (x0 + x1) / 2, x1 - x0
    zs = [(.095, .330), (.330, .550), (.550, .765), (.765, .968)]
    for i, (a, c) in enumerate(zs):
        out = (0, .0, .100, .022)[i]                                          # third one yanked open
        f = FR - .020 + out - (.0 if out else .001)
        q = place((xc, f, (a + c) / 2), .0 if i != 3 else 1.0)
        bx(M, q, 0, 0, 0, w - .006, .020, c - a - .006, "pale_x", .003, 2)
        for s in (-1, 1):
            o = sub(q, s * w * .27, .010, .010)
            shaker_cup(M, o)
        if out > .05:
            for s in (-1, 1):
                bx(M, q, s * (w / 2 - .020), -.24, -.012, .014, .46, c - a - .050, "pale_y", .0015)
            bx(M, q, 0, -.24, -(c - a) / 2 + .030, w - .05, .46, .008, "pale_x", .001)
            folded_pile(M, sub(q, -.22, -.13, -.075), .34, .22, 4, ("cloth_c", "cloth_a", "cloth_f", "cloth_b"), .040, 6)
            folded_pile(M, sub(q, .20, -.12, -.075), .36, .22, 4, ("cloth_e", "cloth_b", "cloth_d", "cloth_a"), .038, 9)
    # a jumper half out of the open drawer, one sleeve down the front
    f, z = FR + .080, .765
    draped(M, [(f - .16, z - .035), (f - .09, z - .012), (f - .035, z + .004), (f - .004, z + .010), (f + .014, z - .006), (f + .016, z - .10), (f + .017, z - .205)], (f - .01, z - .15), xc - .035, .24, ("cloth_d", "cloth_d"), .006, 4, .05, .010, 28, 24, waves=2.0)
    draped(M, [(f - .10, z - .020), (f - .035, z + .014), (f - .002, z + .022), (f + .018, z + .002), (f + .022, z - .14), (f + .024, z - .37)], (f - .01, z - .15), xc + .115, .090, ("cloth_d", "cloth_d"), .004, 5, .12, .016, 28, 12, waves=1.0)
    # the open shelves
    q = place((xc, .60, .998))
    folded_pile(M, sub(q, -.24, .0, 0), .33, .27, 5, ("cloth_b", "cloth_f", "cloth_a", "cloth_c", "cloth_e"), .042, 2)
    folded_pile(M, sub(q, .13, .01, 0, -5), .32, .27, 3, ("cloth_a", "cloth_d", "cloth_b"), .044, 3)
    q = place((xc, .62, 1.533))
    g = np.random.default_rng(4)
    row = lambda x, z: place((xc + x, .775, z))
    end = book_row(M, row, -w / 2 + .02, -.02, 1.534, .42, g, ("cover1", "cover2", "cover4", "cover5", "cover8", "cover3"), ("case", "white_"), lean=.0)
    photo_frame(M, S, (xc + .15, .64, 1.534), .21, .26, 2, lean=10, stand=True, spin=0, mat="wood_z")
    shoe_box(M, S, place((xc + .33, .58, 1.534), -7), .17, .27, .10, "box_c", None, 3)


def shaker_cup(M, o):
    R = [[np.array(g3(*o(.046 * math.cos(t) * s, .002 + .024 * math.sin(p_), .018 * math.sin(t) * s + .002))) for t in np.linspace(0, math.pi, 15)] for s, p_ in zip(np.linspace(1.0, .10, 8), np.linspace(0, math.pi / 2, 8))]
    _strip(M, R, "chrome", .0014)
    bx(M, o, 0, .0008, .006, .104, .0020, .042, "chrome", .0008)


def shoe_box(M, S, q, w, l, h, mat, words="SIZE 7", seed=1, lid=0):
    """Card box with a loose lid; a label on its front end. lid: degrees askew, None = off."""
    t = .003
    for a, c, ww, ll in ((0, l / 2 - t / 2, w, t), (0, -l / 2 + t / 2, w, t), (w / 2 - t / 2, 0, t, l - 2 * t), (-w / 2 + t / 2, 0, t, l - 2 * t)):
        bx(M, q, a, c, h / 2, ww, ll, h, mat, .001)
    bx(M, q, 0, 0, t / 2, w - .004, l - .004, t, mat, .0008)
    if lid is not None:
        o = sub(q, 0, 0, h + .0025, lid, 0 if not lid else 1.5)
        bx(M, o, 0, 0, 0, w + .010, l + .010, t, mat, .0012, 2)
        for a, c, ww, ll in ((0, l / 2 + .0035, w + .010, t), (0, -l / 2 - .0035, w + .010, t), (w / 2 + .0035, 0, t, l + .004), (-w / 2 - .0035, 0, t, l + .004)):
            bx(M, o, a, c, -.017, ww, ll, .034, mat, .0010)
    if words:
        sheet(M, S, q, w * .18, l / 2 + .0002, h * .36, min(.085, w * .5), h * .46, "paper", lambda d: (d.text(words, 0, d.t * .16, d.t * .24, 0, "decal", .2), [d.paint("decal", d.box((i - 7) * d.w * .055, -d.t * .22, d.w * (.018 + .014 * (i * 7 % 3)), d.t * .24), .9) for i in range(15)]), "front", .0006, .0002, .1, .001, seed=seed)


def clothes(M, S):
    z, f = 1.800, .400
    x0, x1 = -W / 2 + TH, XS - TH / 2
    run(M, [(x0, f, z), (x1, f, z)], .0145, "chrome", 18, ends=(False, False))
    for x, s in ((x0, 1), (x1, -1)):
        turnpart(M, [(.030, 0), (.030, .004), (.020, .008), (.0205, .018)], (x, f, z), X_ * s, "chrome", 24)
    put = lambda x, yaw=0, dz=-.062: place((x, f, z + dz), 90 + yaw)
    rack = [(-.30, "coat", "cloth_e", .98, .23, 4), (-.18, "shirt", "cloth_a", .74, .21, -3), (-.10, "shirt", "cloth_c", .76, .21, 3), (.025, "dress", "cloth_f", 1.02, .19, 6), (.115, "shirt", "cloth_b", .72, .21, -4), (.185, "shirt", "cloth_g", .75, .21, 2), (.300, "coat", "cloth_d", 1.05, .23, -5), (.420, "trousers", "cloth_e", .62, .21, 8), (.480, "shirt", "cloth_a", .73, .21, 1)]
    for i, (x, k, m, L, w, a) in enumerate(rack):
        garment(M, put(x, a), k, m, L, w, 10 + i, .56 if k == "coat" else .50 if k == "shirt" else 0)
    for i, x in enumerate((-.62, -.52, .255)):                                # bare hangers
        q = put(x, (9, -14, 11)[i])
        R = [[np.array(g3(*q(t * .20, b, .010 - .055 * abs(t) ** 1.6 + c))) for b, c in rounded(.011, .016, .004, 2)] for t in np.linspace(-1, 1, 13)]
        grid_tube(M, R, "pale_x", RT)
        pipe(M, q, [(0, 0, .010), (0, 0, .042)] + [(.017 * math.sin(t), 0, .060 - .017 * math.cos(t)) for t in np.linspace(0, 4.2, 10)], .0016, "chrome", 6)
    # on the floor of it: shoes, a box, a jumper that slid off its hanger
    fl = .110
    trainer(M, place((.10, .58, fl), 12)), trainer(M, place((.215, .56, fl), -6))
    trainer(M, place((.40, .46, fl), 170), "blue_c", stripe="white_c")
    shoe_box(M, S, place((.38, .24, fl), 4), .20, .30, .11, "box_b", None, 7)
    folded_pile(M, place((-.22, .50, fl), 14), .34, .28, 3, ("cloth_c", "cloth_g", "cloth_b"), .050, 12)
    # blankets on the shelf over the rail
    folded_pile(M, place((.22, .42, 1.911), 2), .50, .36, 2, ("cloth_f", "cloth_b"), .062, 15)
    folded_pile(M, place((-.40, .42, 1.911), -2), .46, .36, 2, ("cloth_a", "cloth_c"), .060, 16)


def on_top(M, S):
    z = TOP + .0005
    shoe_box(M, S, place((-1.18, .50, z), 6), .21, .33, .100, "box_a", "SIZE 9", 1)
    shoe_box(M, S, place((-1.16, .49, z + .1045), -9), .20, .32, .098, "box_b", "SIZE 6", 2)
    shoe_box(M, S, place((-.88, .54, z), -14), .20, .32, .104, "box_c", "SIZE 4", 3, 7)
    shoe_box(M, S, place((-.42, .44, z), 78), .21, .33, .110, "box_d", None, 4, None)          # emptied, its lid beside it
    trainer(M, sub(place((-.40, .44, z + .036), 80), -.045, 0, 0, 0, 0, 0), "white_c", L=.25)
    o = place((-.14, .60, z + .004), 24)
    bx(M, o, 0, 0, .0, .22, .34, .003, "box_d", .001)
    for a, c, ww, ll in ((0, .1685, .22, .003), (0, -.1685, .22, .003), (.1085, 0, .003, .334), (-.1085, 0, .003, .334)):
        bx(M, o, a, c, .017, ww, ll, .034, "box_d", .001)
    # a soft bag and a spare pillow
    cushion(M, place((.48, .30, z + .075), 5), .60, .40, .150, "cloth_g", .30, None, 8, ((.0, .0, .22, .015),), .004, 26)
    shoe_box(M, S, place((1.12, .46, z), 5), .30, .36, .130, "box_a", "WINTER", 6)
    shoe_box(M, S, place((1.16, .47, z + .1345), -4), .20, .30, .076, "box_d", "BABY SHOES", 5)


def outside(M, S):
    """The children's marks on the side: a height chart in pencil, three stickers."""
    def chart(d):
        d.m["tone"] = np.full_like(d.x, .5)
        for i, h in enumerate((-.40, -.29, -.21, -.10, .02, .12, .24, .37)):
            d.paint("decal", d.box((-.18 + .06 * (i % 2)) * d.w, h * d.t, d.w * .34, .0022 * K), .8, .0004)
            d.text(("3", "4", "5", "4", "6", "7", "8", "9")[i], .22 * d.w, h * d.t, .026 * K, 0, "decal" if i % 2 else "accent", .16)
    q = place((W / 2, .60, 1.12), -90)
    sheet(M, S, q, 0, .0004, 0, .16, .92, "paper", chart, "front", .0008, .0002, .3, .001, seed=5)
    for s in (-1, 1):
        for a in (-1, 1):
            bx(M, q, s * .078, .0014, a * .452, .032, .0006, .016, "tape_", .0002, 1)


def build_wardrobe():
    for n, a in (("box_a", (.40, .29, .18)), ("box_b", (.115, .175, .235)), ("box_c", (.42, .13, .075)), ("box_d", (.52, .50, .45))):
        tinted(n, a, tuple(v * .84 for v in a), .72, 14, .0002)
    two = lambda a, b=None: (a, b or tuple(min(1, v * 1.35 + .01) for v in a))
    cl = dict(cloth_a=two((.075, .125, .215)), cloth_b=two((.480, .455, .400)), cloth_c=two((.285, .060, .050)), cloth_d=two((.330, .215, .065)), cloth_e=two((.055, .056, .062)), cloth_f=two((.095, .190, .165)), cloth_g=two((.230, .250, .275)), white_c=two((.50, .49, .46)), blue_c=two((.05, .10, .24)))
    cl.update({k: v for k, v in COVERS.items()})
    return build_place("Wardrobe", 1.75, {"wardrobe_case": lambda M, S: (carcass(M, S), door(M, S, -.958, FR - .028, 1.030, 1), door(M, S, -.500, FR - .064, 1.030, 2, True), on_top(M, S), outside(M, S)),
                                          "wardrobe_things": lambda M, S: (drawers(M, S), clothes(M, S))}, res=1150,
                       use=("pale_x", "pale_y", "pale_z", "wood_z", "mirror", "chrome", "inox", "inox_x", "paper", "photo", "rubber_w", "print", "box_a", "box_b", "box_c", "box_d"), paints=daily(tape_=((.46, .33, .15), (.40, .28, .12))), glass=((.72, .76, .76), .08), walls=CASES, cloths=cl,
                       accent=((.10, .22, .50), (.08, .18, .42)), mark=(.05, .05, .055), wear=.004, dusty=.10, dustcol=(.45, .42, .37), dirt=(.11, .10, .085))


if __name__ == "__main__":
    finish(build_wardrobe(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
