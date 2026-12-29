# needs: home
# needs: household
# ============================================================================
#  BOOKSHELF  (id: bookshelf)   living-room wall of books, 4 m wide
#  Dark wood: cupboards below, five bays of shelves above, packed with books.
#  Family photos, plants, a globe, a clock, board games; some books have
#  toppled over and a few lie on the ledge. Back to the wall. Bone: root
# ============================================================================
ID = "bookshelf"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, H = 4.0, .60, 2.20
B = -D / 2                                                                    # the wall
LZ, LF = .560, D / 2                                                          # ledge height; the cupboards are deeper than the shelves
SF = B + .355                                                                 # front of the shelves
N = 5
T = .030
BAY = (W - .10 - T) / N
XB = [-W / 2 + .05 + T / 2 + BAY * i for i in range(N + 1)]                    # the uprights
ZS = [LZ + .012, .905, 1.245, 1.565, 1.870]                                   # tops of the shelves
ROOM = [.305, .305, .285, .270, .240]


def case_(M, S):
    # cupboards
    cube(M, 0, (B + LF - .045) / 2, .040, W - .03, LF - .045 - B, .080, "wood", .003, 2)
    for x in XB:
        cube(M, x, (B + LF - .035) / 2, (.080 + LZ - .030) / 2, T, LF - .035 - B, LZ - .110, "wood_z", .002)
    cube(M, 0, B + .012, .30, W - .10, .010, LZ - .12, "wood_z", .001)
    cube(M, 0, (B + LF - .04) / 2, .092, W - .10, LF - .04 - B, .022, "wood", .002)
    for s in (-1, 1):
        cube(M, s * (W / 2 - .034), (B + LF - .033) / 2, (.080 + LZ - .030) / 2, .032, LF - .033 - B, LZ - .110, "wood_z", .003, 2)
    for i in range(3):                                                        # the ledge, three boards
        l = (LF - B) / 3
        cube(M, 0, B + l * (i + .5), LZ - .012, W, l - .0015, .034, "wood", .005 if i == 2 else .002, 3)
    cube(M, 0, LF - .030, LZ - .037, W - .03, .016, .016, "wood", .005, 3)
    for i in range(N):
        a, b = XB[i] + .002, XB[i + 1] - .002
        w = (b - a) / 2
        for k in (0, 1):
            x = a + w * (k + .5)
            q = place((x, LF - .034, (.092 + LZ - .030) / 2))
            if (i, k) == (3, 0):                                              # this one never shuts
                q = sub(place((a, LF - .034, (.092 + LZ - .030) / 2), 14), w / 2, 0, 0)
            shaker(M, S, q, w - .004, LZ - .030 - .092 - .006, "wood_z", .058, .021, ("knob", (w / 2 - .030) * (1 if k == 0 else -1), .10), "brass", 3 + i * 2 + k)
    # shelves
    for x in XB:
        cube(M, x, (B + SF) / 2, (LZ + H - .07) / 2, T, SF - B, H - .07 - LZ, "wood_z", .003, 2)
        cube(M, x, SF + .006, (LZ + H - .10) / 2, T + .016, .014, H - .10 - LZ, "wood_z", .004, 3)      # fluted face strip
        for k in (-1, 1):
            cube(M, x + k * .009, SF + .0135, (LZ + H - .16) / 2 + .01, .005, .003, H - .40 - LZ, "wood_z", .0012, 2)
    for i in range(N):
        xm = (XB[i] + XB[i + 1]) / 2
        cube(M, xm, B + .010, (LZ + H - .08) / 2, BAY - T, .010, H - .10 - LZ, "wood_z", .001)
        for z in ZS[1:]:
            cube(M, xm, (B + .015 + SF) / 2, z - .013, BAY - T - .001, SF - B - .015, .026, "wood", .003, 2)
    # top board and cornice
    cube(M, 0, (B + SF + .02) / 2, H - .090, W - .04, SF + .02 - B, .030, "wood", .003, 2)
    prof = [(0, 0), (.022, 0), (.024, .012), (.036, .022), (.050, .040), (.052, .055), (.060, .058), (.060, .075), (0, .075)]
    prism(M, [(a, b) for a, b in prof], MUZZLE, Z_, W - .012, (W / 2 - .006, SF + .02 - .012, H - .075), "wood", .002, 2)
    cube(M, 0, (B + SF) / 2 + .003, H - .0375, W - .014, SF - B + .010, .074, "wood", .003, 2)


def flat_stack(M, S, q, hs, mats, seed=1, turn_=90):
    g = np.random.default_rng(seed)
    z = 0
    for (w, l, t), m in zip(hs, mats):
        o = sub(q, g.uniform(-.008, .008), g.uniform(-.008, .004), z, g.uniform(-7, 7))
        f = lambda a, b, c, o=o, l=l, t=t: o(c - l / 2, b, t / 2 - a)          # a standing book tipped on its side
        f.X, f.F, f.Z = o.Z * -1, o.F, o.X
        spine(M, f, t, w, l, m, "case", [(.16, .006), (.80, .012)], foot=True)
        z += t + .0006
    return z


def books(M, S):
    g = np.random.default_rng(21)
    mats = ("cover1", "cover2", "cover3", "cover4", "cover5", "cover6", "cover7", "cover8")
    fr = lambda x, z: place((x, SF - .035, z))
    fill = lambda i, k, a, b, lean=.08: book_row(M, fr, XB[i] + T / 2 + .004 + a * (BAY - T), XB[i] + T / 2 + b * (BAY - T) - .004, ZS[k] + .0005, ROOM[k] - .012, g, mats, ("case", "case", "white_"), .19, 0, lean)
    # which part of each shelf holds books; the rest is for other things
    plan = {(0, 0): [(0, .60)], (0, 1): [(0, 1)], (0, 2): [(.34, 1)], (0, 3): [(0, 1)], (0, 4): [(0, .62)],
            (1, 0): [(.30, 1)], (1, 1): [(0, .55)], (1, 2): [(0, 1)], (1, 3): [(0, .48)], (1, 4): [(0, 1)],
            (2, 0): [(0, .30)], (2, 1): [(0, 1)], (2, 2): [(0, .36), (.70, 1)], (2, 3): [(0, 1)], (2, 4): [(.45, 1)],
            (3, 0): [(.38, 1)], (3, 1): [(0, .62)], (3, 2): [(0, 1)], (3, 3): [(.36, 1)], (3, 4): [(0, .70)],
            (4, 0): [(0, .52)], (4, 1): [(.33, 1)], (4, 2): [(0, .60)], (4, 3): [(0, 1)], (4, 4): [(0, .36), (.72, 1)]}
    for (i, k), runs in plan.items():
        for a, b in runs:
            fill(i, k, a, b)
    x = lambda i, t: XB[i] + T / 2 + t * (BAY - T)
    f0 = SF - .13
    # toppled rows: each leans harder than the last
    for i, k, a, n, s in ((1, 1, .60, 7, 1), (3, 1, .66, 6, 1), (4, 2, .64, 5, 1)):
        px = x(i, a)
        for j in range(n):
            t, h, an = g.uniform(.016, .034), g.uniform(.19, .25), (10, 22, 33, 43, 52, 60, 66)[j]
            o = place((px + t / math.cos(rad(an)) * .5, SF - .125, ZS[k] + .001), g.uniform(-4, 4), 0, 0)
            spine(M, sub(o, t / 2, 0, 0, 0, 0, an), t, .16, h, mats[int(g.integers(0, 8))], "case", [(.8, .008), (.2, .005)], foot=True)
            px += t / math.cos(rad(an)) * .82
    # lying stacks
    flat_stack(M, S, place((x(0, .80), f0, ZS[0] + .0005)), ((.20, .27, .040), (.19, .26, .028), (.18, .25, .034), (.17, .22, .022)), ("cover3", "cover4", "cover5", "cover8"), 3)
    flat_stack(M, S, place((x(2, .52), f0 + .01, ZS[0] + .0005)), ((.22, .30, .045), (.21, .28, .030)), ("cover7", "cover2"), 4)
    flat_stack(M, S, place((x(0, .81), f0, ZS[4] + .0005)), ((.18, .24, .030), (.17, .23, .026), (.16, .21, .030)), ("cover6", "cover1", "cover4"), 5)
    # fallen on the ledge, one of them open on its face
    z = LZ + .0055
    for j, (a, f, y, m, dz) in enumerate(((-1.02, .17, 35, "cover4", 0), (-.90, .20, -22, "cover2", .026), (1.40, .18, 64, "cover8", 0), (.52, .21, 12, "cover5", 0))):
        o = place((a, f, z + dz), y)
        ff = lambda u, v, c, o=o: o(c - .11, v, .013 - u)
        ff.X, ff.F, ff.Z = o.Z * -1, o.F, o.X
        spine(M, ff, .026, .155, .22, m, "case", [(.16, .006), (.80, .012)], foot=True)
    o = place((-.10, .175, z), -14)                                           # open, face down: a low tent
    for s in (-1, 1):
        p_ = sub(o, 0, 0, .045, 0, 0, s * 17)
        bx(M, p_, s * .075, 0, .001, .152, .215, .0026, "cover3", .0008)
        bx(M, p_, s * .070, 0, -.006, .138, .205, .0100, "paper", .001)
    # thick volumes with their names on
    for i, k, a, words, m, t, h in ((2, 2, .43, "ATLAS OF THE STARS", "cover3", .052, .262), (4, 1, .055, "BIRDS OF THE COAST", "cover1", .044, .250), (4, 1, .125, "HOME COOKING", "cover4", .046, .238), (4, 1, .195, "OUR GARDEN YEAR", "cover8", .040, .244), (1, 0, .05, "MOUNTAINS", "cover7", .050, .270), (3, 3, .055, "FIRST AID", "cover4", .036, .230), (3, 3, .120, "THE LONG WAY HOME", "cover6", .044, .236)):
        o = place((x(i, a), SF - .035 - .09, ZS[k] + .0005))
        spine(M, o, t, .18, h, m, "case", [(.08, .006), (.94, .006)])
        title(M, S, o, t, .18, h, words)


def things(M, S):
    x = lambda i, t: XB[i] + T / 2 + t * (BAY - T)
    f = SF - .16
    ph = lambda i, k, a, w, h, kind, spin=0, mat="wood_z": photo_frame(M, S, (x(i, a), f + .05, ZS[k] + .001), w, h, kind, lean=11, stand=True, mat=mat)
    ph(0, 2, .165, .21, .25, 2), ph(1, 3, .66, .17, .22, 5, mat="pl_white"), ph(1, 3, .87, .15, .19, 1), ph(3, 0, .19, .24, .20, 6), ph(2, 4, .20, .26, .20, 4, mat="pl_black"), ph(3, 4, .86, .16, .20, 3)
    # plants: stiff one on the ledge shelf, a trailing one high up
    pot_plant(M, place((x(1, .14), f + .02, ZS[0] + .001)), "blades", .062, "pl_mint", 3, .19)
    pot_plant(M, place((x(4, .53), f + .06, ZS[4] + .001)), "trail", .052, "pl_white", 8, .42)
    # globe
    c = (x(3, .17), f + .02, ZS[3] + .001)
    turnpart(M, [(0, 0), (.055, .001), (.056, .010), (.016, .020), (.010, .042), (0, .043)], c, Z_, "wood", 26)
    turnpart(M, [(.082 * math.sin(a), .130 - .082 * math.cos(a)) for a in np.linspace(0, math.pi, 17)], c, unit(vec(.36, 0, .93)), "globe_", 34, caps=(False, False), wear=False)
    run(M, [(c[0] + .030 + .092 * math.sin(a) - .030, c[1], c[2] + .130 - .092 * math.cos(a)) for a in np.linspace(.15, math.pi + .3, 18)], .0034, "brass", 8)
    # mantel clock
    c = place((x(2, .53), f + .03, ZS[2] + .001))
    R = [(-.090, 0), (.090, 0), (.090, .100)] + [(.090 * math.cos(a), .100 + .080 * math.sin(a)) for a in np.linspace(.12, math.pi - .12, 15)] + [(-.090, .100)]
    prism(M, [(-a, b) for a, b in R][::-1], X_ * -1, Z_, .070, c(0, -.035, 0), "wood", .004, 2)
    bx(M, c, 0, 0, .008, .205, .090, .016, "wood", .003, 2)
    turnpart(M, [(.062, 0), (.066, .004), (.062, .009), (.056, .006)], c(0, .034, .100), MUZZLE, "brass", 34, caps=(False, False))

    def dial(d):
        for i in range(12):
            a = rad(30 * i)
            d.paint("decal", d.box(math.sin(a) * .046 * K, math.cos(a) * .046 * K, .0022 * K, (.010 if i % 3 == 0 else .006) * K, -30 * i), .95)
        for a, L, w in ((62, .026, .0030), (305, .040, .0022)):
            d.paint("decal", d.path([(0, 0), (math.sin(rad(a)) * L * K, math.cos(rad(a)) * L * K)]) - w * K / 2, .95)
    sheet(M, S, c, 0, .0350, .100, .112, .112, "paper", dial, "front", .0016, .0004, .2, .001)
    # board games on the bottom shelf, box ends to the front
    z = ZS[0] + .001
    for i, (w, l, h, m, t) in enumerate(((.300, .26, .050, "pl_red", "TOWER RUSH"), (.290, .26, .045, "pl_blue", "WORD STORM"), (.270, .25, .055, "pl_yellow", "MOON RACE"))):
        q = place((x(4, .78), f + .005, z), (1, -3, 4)[i])
        bx(M, q, 0, 0, h / 2, w, l, h, m, .003, 2)
        bx(M, q, 0, 0, h * .62, w + .004, l + .004, h * .76, m, .002, 1)
        sheet(M, S, q, 0, l / 2 + .0025, h * .60, w * .72, h * .46, "paper", lambda d, t=t: d.text(t, 0, 0, d.t * .56, 0, "decal", .18), "front", .0006, .0002, .2, .001, seed=i)
        z += h + .001
    # vase, two candlesticks, a wooden bird, a little radio on the ledge
    turnpart(M, [(0, .001), (.036, .001), (.038, .004), (.060, .060), (.062, .095), (.040, .140), (.024, .165), (.026, .190), (.030, .196), (.026, .197), (.021, .188), (.019, .166), (0, .160)], (x(2, .80), f + .05, ZS[0] + .001), Z_, "vase_", 32, caps=(False, False))
    q = place((1.02, .15, LZ + .0055), -9)
    bx(M, q, 0, 0, .075, .260, .080, .135, "wood", .012, 3)
    bx(M, q, 0, .0385, .075, .236, .006, .112, "pl_white", .004, 2)
    for i in range(9):
        bx(M, q, -.108 + .0135 * i, .0415, .075, .0060, .003, .086, "pl_black", .0010)
    turnpart(M, [(.026, 0), (.026, .008), (.023, .012), (0, .012)], q(.072, .0415, .092), q.F, "brass", 26)
    turnpart(M, [(.010, 0), (.010, .008), (0, .009)], q(.045, .0415, .040), q.F, "brass", 18), turnpart(M, [(.010, 0), (.010, .008), (0, .009)], q(.098, .0415, .040), q.F, "brass", 18)
    for s in (-1, 1):
        bx(M, q, s * .085, 0, .004, .020, .060, .010, "pl_black", .002)
    pipe(M, q, [(-.10, 0, .142), (-.10, 0, .156), (.10, 0, .156), (.10, 0, .142)], .0050, "brass", 9, .012)
    for s, h in ((0, .15), (.085, .105)):
        c = (-1.62 + s, .16 + s * .4, LZ + .0055)
        turnpart(M, [(0, 0), (.032, .001), (.034, .005), (.012, .014), (.008, .035), (.012, .045), (.007, .056), (.007, h - .020), (.014, h - .010), (.014, h), (.0105, h), (.0105, h - .008)], c, Z_, "brass", 24, caps=(True, False))
        turnpart(M, [(.0095, h - .008), (.0098, h + (.055 if s else .032)), (.006, h + (.060 if s else .036)), (0, h + (.057 if s else .033))], c, Z_, "soap", 14)


def build_bookshelf():
    tinted("globe_", (.055, .155, .210), (.330, .300, .160), .34, 3.2, .0004)
    tinted("vase_", (.055, .115, .160), (.090, .190, .230), .20, 5, .0001)
    return build_place("Bookshelf", 2.0, {"shelf_case": lambda M, S: (case_(M, S), things(M, S)), "shelf_books": books}, res=1250, use=("wood", "wood_z", "wood_y", "paper", "photo", "print", "leaf", "soil", "soap", "globe_", "vase_", *PLASTIC), paints=daily(), walls=CASES, cloths=COVERS,
                       glass=((.72, .76, .76), .08), woodc=((.100, .043, .020), (.158, .074, .034), (.045, .019, .009)), accent=((.30, .40, .50), (.26, .34, .42)), mark=(.05, .05, .055), wear=.004, dusty=.12, dustcol=(.45, .42, .37), dirt=(.10, .085, .07))


if __name__ == "__main__":
    finish(build_bookshelf(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
