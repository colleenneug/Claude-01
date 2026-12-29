# needs: home
# needs: household
# ============================================================================
#  FRIDGE  (id: fridge)   tall double-door fridge freezer, 1 m by 2 m
#  Brushed steel. The left door has a cold-water point, magnets and a child's
#  drawing; the right one was left open a little and the light inside is still
#  on. Back to the wall.   Bones: root, door
# ============================================================================
ID = "fridge"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, H = 1.0, 2.0
B, BF = -.400, .195                                                           # back, front of the body
DT = .062                                                                     # thickness of the doors
Z0, Z1 = .085, 1.965                                                          # doors, from and to
OPEN = -34                                                                    # how far the right door stands open


def body(M, S):
    d = BF - B
    fc = (B + BF) / 2
    t = .045
    # shell: left block (freezer, shut), right half a real, deep space
    cube(M, -.25, fc, (Z0 + Z1) / 2, .498, d, Z1 - Z0, "inox", .004, 2)
    cube(M, .5 - t / 2, fc, (Z0 + Z1) / 2, t, d, Z1 - Z0, "inox", .004, 2)
    cube(M, .25, fc, Z1 - t / 2 + .001, .50, d - .001, t, "inox", .004, 2)
    cube(M, .25, fc, Z0 + t / 2, .50, d - .001, t, "inox", .004, 2)
    cube(M, .25, B + .020, (Z0 + Z1) / 2, .49, .040, Z1 - Z0 - .01, "pl_grey", .003, 1)
    # hinge covers and top grille
    for x in (-.455, .455):
        cube(M, x, BF - .010, Z1 + .012, .070, .110, .026, "pl_grey", .006, 2)
        turnpart(M, [(.013, 0), (.013, .008), (.010, .011), (0, .011)], (x, BF + .028, Z1 + .022), Z_, "chrome", 18)
    cube(M, 0, BF - .13, Z1 + .008, .82, .16, .018, "pl_grey", .004, 2)
    for i in range(20):
        cube(M, -.37 + .039 * i, BF - .13, Z1 + .0185, .020, .12, .006, "pl_black", .001)
    # foot: grille with slots, wheels
    cube(M, 0, BF - .020, .048, .96, .030, .066, "pl_grey", .004, 2)
    for i in range(24):
        cube(M, -.43 + .0374 * i, BF - .003, .048, .024, .006, .038, "pl_black", .001)
    cube(M, 0, fc - .02, .060, .94, d - .08, .050, "pl_black", .003)
    for x in (-.42, .42):
        for f in (B + .07, BF - .07):
            turnpart(M, [(0, -.014), (.026, -.014), (.030, -.010), (.030, .010), (.026, .014), (0, .014)], (x, f, .030), X_, "pl_black", 20)
    # back: the black coil that warms the wall
    cube(M, 0, B + .001, 1.05, .86, .010, 1.70, "pl_black", .002)


def inside(M, S):
    x0, x1, b, f = .030, .455, B + .040, BF
    z0, z1 = Z0 + .045, Z1 - .044
    w, h = x1 - x0, z1 - z0
    # liner: five moulded walls that glow with the lamp
    c = place(((x0 + x1) / 2, 0, 0))
    g = lambda a, b_, c_, w_, l_, h_: bx(M, c, a, b_, c_, w_, l_, h_, "liner", .003, 1)
    g(0, b + .006, (z0 + z1) / 2, w, .012, h)
    for s in (-1, 1):
        g(s * (w / 2 + .004), (b + f) / 2, (z0 + z1) / 2, .012, f - b, h)
        for z in (.52, .80, 1.08, 1.36, 1.62):                               # ledges the shelves rest on
            g(s * (w / 2 - .005), (b + f) / 2 - .03, z - .010, .014, f - b - .08, .010)
    g(0, (b + f) / 2, z0 + .005, w, f - b, .012), g(0, (b + f) / 2, z1 - .005, w, f - b, .012)
    cube(M, .012, (b + f) / 2, (z0 + z1) / 2, .026, f - b, h + .04, "liner", .003, 1)
    # lamp: a strip in the ceiling, one down the back wall
    bx(M, c, 0, f - .12, z1 - .0135, w * .62, .042, .007, "cold", .002, 2)
    bx(M, c, 0, b + .0145, (z0 + z1) / 2 + .20, .022, .006, h * .52, "cold", .002, 2)
    fr = f - .055
    for z in (.52, .80, 1.08, 1.36, 1.62):                                    # glass shelves with a white front edge
        bx(M, c, 0, fr, z, w - .006, .014, .018, "pl_white", .003, 2)
        S.panes.append(([[np.array(g3(*c(a, y, z + dz))) for a in np.linspace(-w / 2 + .004, w / 2 - .004, 3)] for y, dz in ((b + .02, .004), (fr, .004))], RT))
    # drawer for vegetables: clear front, what is left inside
    zt = .505
    S.panes.append(([[np.array(g3(*c(a, fr + .006 * (1 - abs(a) / w), z))) for a in np.linspace(-w / 2 + .01, w / 2 - .01, 7)] for z in (z0 + .03, zt - .02)], RT))
    bx(M, c, 0, fr + .008, zt - .012, w - .016, .016, .022, "pl_white", .003, 2)
    bx(M, c, 0, fr + .004, z0 + .026, w - .016, .012, .012, "pl_white", .002, 1)
    for i, (a, y, r) in enumerate(((-.12, .02, .030), (-.05, .05, .032), (-.09, -.05, .030))):
        tomato_(M, sub(c, a, y, z0 + .030, 40 * i), r)
    for i in range(4):
        carrot_(M, sub(c, .08 + .008 * i, .06 - .030 * i, z0 + .030 + .010 * (i % 2), 6 * i - 10), .18)
    salad_in(M, sub(c, .06, -.08, z0 + .012), .10, .13, 3, 60)
    # shelves, bottom to top
    q = lambda a, y, z: sub(c, a, y, z + .0052)
    pot = q(-.09, .0, .52)
    turnpart(M, [(0, 0), (.095, 0), (.100, .004), (.102, .100), (.106, .103), (.106, .108), (.060, .124), (.012, .130), (0, .130)], pot(0, 0, 0), Z_, "pl_red", 32)
    turnpart(M, [(.010, .129), (.009, .138), (.016, .146), (.016, .154), (0, .156)], pot(0, 0, 0), Z_, "pl_black", 18)
    jar_(M, S, q(.10, .05, .52), .040, .125, "pl_yellow", "sauce", .66), jar_(M, S, q(.155, -.04, .52), .036, .11, "pl_white", "crumb", .5)
    # eggs in their tray
    e = q(-.09, .03, .80)
    bx(M, e, 0, 0, .014, .19, .10, .028, "card_", .005, 2)
    for i in range(5):
        for j in range(2):
            if (i, j) != (3, 1):
                turnpart(M, [(0, 0), (.012, .003), (.020, .015), (.0205, .024), (.016, .040), (.008, .049), (0, .051)], e(-.074 + .037 * i, -.024 + .048 * j, .012), Z_, "egg", 14, wear=False)
    o = q(.115, .01, .80)
    prism(M, [(-.055, -.040), (.060, -.040), (-.055, .055)], X_, BACK, .045, o(0, 0, 0), "cheese", .003, 2)
    bowl_of(M, q(-.10, .02, 1.08), .085, .068, "porcelain"), pasta_on(M, sub(q(-.10, .02, 1.08), 0, 0, .040), .068, .026, 5, 12)
    b2 = q(.10, .02, 1.08)
    bx(M, b2, 0, 0, .034, .150, .190, .066, "pl_blue", .008, 3), bx(M, b2, 0, 0, .070, .160, .200, .012, "pl_white", .004, 2)
    carton_(M, S, q(-.135, .03, 1.36), .068, .195, "pl_white", "MILK"), carton_(M, S, q(-.050, .05, 1.36), .064, .180, "orange", "JUICE")
    bottle(M, q(.045, .02, 1.36)(0, 0, 0), .030, .215, "pl_green", "pl_yellow", .34)
    jar_(M, S, q(.125, .04, 1.36), .038, .105, "pl_red", "tomato", .72)
    bx(M, q(-.06, .0, 1.62), 0, 0, .024, .24, .20, .046, "pl_mint", .008, 3), bx(M, q(-.06, .0, 1.62), 0, 0, .050, .25, .21, .010, "pl_white", .004, 2)
    plate_of(M, q(-.06, .0, 1.6755), .085), lemon_(M, q(-.075, .01, 1.684)), lemon_(M, q(-.03, -.02, 1.684)), jar_(M, S, q(.13, .03, 1.62), .036, .10, "pl_blue", "cheese", .8)


def lemon_(M, q, r=.026):
    turnpart(M, [(0, -r * 1.42), (r * .20, -r * 1.36), (r * .34, -r * 1.18), (r * .80, -r * .70), (r, 0), (r * .80, r * .70), (r * .36, r * 1.16), (r * .18, r * 1.30), (0, r * 1.32)], q(0, 0, r), q.X, "lemon", 18, wear=False)


def carton_(M, S, q, w, h, mat, words):
    """Drink carton with a gable top and a screw cap."""
    hs = h * .78
    bx(M, q, 0, 0, hs / 2, w, w, hs, mat, .0014, 1)
    gable(M, q, w, hs, h * .19, mat)
    bx(M, q, 0, 0, h * .985, w, .004, h * .05, mat, .0008)
    turnpart(M, [(.012, 0), (.012, .010), (.010, .012), (0, .012)], q(0, w * .26, hs + h * .095), unit(q.F + q.Z * 1.1), "pl_blue", 18)
    sheet(M, S, q, 0, w / 2 + .0002, hs * .5, w * .86, hs * .74, "paper", lambda d: (d.paint("accent", d.box(0, -d.t * .30, d.w * .9, d.t * .30), 1.0), d.text(words, 0, d.t * .18, d.w * .20, 0, "decal", .2)), "front", .0004, .0001, .2, .001, seed=len(words))


def gable(M, q, w, z, h, mat):
    V = [g3(*q(a * w / 2, b * w / 2, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [g3(*q(a * w / 2, 0, z + h)) for a in (-1, 1)]
    F = [(3, 2, 5, 4), (1, 0, 4, 5), (0, 3, 4), (2, 1, 5)]
    M.add(V, F, [[(0, 0), (w * K, 0), (w * K, h * K), (0, h * K)], [(0, 1), (w * K, 1), (w * K, 1 + h * K), (0, 1 + h * K)], [(0, 2), (w * K, 2), (w / 2 * K, 2 + h * K)], [(0, 3), (w * K, 3), (w / 2 * K, 3 + h * K)]], mat, RT, [.5] * 6)


def door_front(M, q, w, h, hinge, bone=RT):
    """Folded steel skin with soft edges round a grey core, long bar handle on the free side."""
    bx(M, q, 0, DT / 2 + .006, 0, w, DT - .012, h, "inox", .010, 4, bone)
    bx(M, q, 0, .003, 0, w - .012, .010, h - .012, "pl_grey", .002, 1, bone)
    for s in (-1, 1):                                                         # seal
        bx(M, q, s * (w / 2 - .018), -.005, 0, .016, .012, h - .03, "pl_white", .004, 2, bone)
        bx(M, q, 0, -.005, s * (h / 2 - .018), w - .05, .012, .016, "pl_white", .004, 2, bone)
    x = -hinge * (w / 2 - .040)
    pipe(M, q, [(x, DT + .042, -.46), (x, DT + .042, .40)], .0125, "chrome", 18, bone=bone)
    for z in (-.40, .34):
        pipe(M, q, [(x, DT - .004, z), (x, DT + .042, z)], .0095, "chrome", 14, bone=bone, ends=(False, False))
        turnpart(M, [(.017, 0), (.017, .003), (.012, .006)], q(x, DT - .001, z), q.F, "chrome", 20, bone)


def magnet(M, q, kind, mat, r=.013):
    if kind == "disc":
        turnpart(M, [(r, 0), (r, .005), (r * .8, .0075), (0, .008)], q(0, 0, 0), q.F, mat, 20)
    elif kind == "star":
        P = [((r * 1.3 if i % 2 == 0 else r * .58) * math.sin(math.pi * i / 5), (r * 1.3 if i % 2 == 0 else r * .58) * math.cos(math.pi * i / 5)) for i in range(10)]
        prism(M, [(-a, b) for a, b in P], q.X * -1, q.Z, .006, q(0, 0, 0), mat, .0012, 2)
    else:                                                                     # letter tile
        bx(M, q, 0, .003, 0, .030, .006, .034, mat, .002, 2)


def doors(M, S):
    h, zc = Z1 - Z0 - .006, (Z0 + Z1) / 2
    w = .4955
    # ---- left: shut
    q = place((-.2495, BF + .008, zc))
    door_front(M, q, w, h, -1)
    p = sub(q, -.045, DT, .215)                                               # water point: frame, dark recess, two spouts, tray
    for s in (-1, 1):
        bx(M, p, s * .098, .002, 0, .012, .010, .330, "chrome", .002, 2)
        bx(M, p, 0, .002, s * .160, .196, .010, .012, "chrome", .002, 2)
    bx(M, p, 0, -.004, 0, .188, .012, .312, "pl_black", .002)
    sheet(M, S, p, 0, .0025, .112, .180, .074, "screen", lambda d: (d.text("4", -.045 * K, .004 * K, .034 * K, 0, "glow", .16), d.text("-18", .040 * K, .004 * K, .030 * K, 0, "glow", .16), d.paint("glow", d.box(0, -.024 * K, .15 * K, .0012 * K), .8)), "front", .0016, .0004, .2, .001)
    for s in (-1, 1):
        turnpart(M, [(.011, 0), (.012, .003), (.009, .022), (.006, .022)], p(s * .030, .004, .060), -Z_ + q.F * .35, "chrome", 16)
        bx(M, sub(p, s * .030, .004, .005, 0, 8), 0, 0, 0, .034, .006, .070, "pl_grey", .002, 2)
    bx(M, p, 0, .012, -.146, .176, .030, .010, "chrome", .002, 2)
    for i in range(8):
        bx(M, p, -.070 + .020 * i, .014, -.1405, .010, .022, .003, "pl_black", .0008)
    # drawing, note, magnets
    d_ = sub(q, -.040, DT + .0006, .600, 0, 0, 3)
    sheet(M, S, d_, 0, 0, 0, .270, .195, "paper", child_drawing, "front", .0012, .0003, .3, .001, seed=4)
    magnet(M, sub(d_, -.110, .0012, .082), "disc", "pl_red"), magnet(M, sub(d_, -.108, .0012, -.080), "star", "pl_yellow")
    n = sub(q, .120, DT + .0006, .395, 0, 0, -5)
    sheet(M, S, n, 0, 0, 0, .085, .120, "paper", lambda d: ([d.text(t, -.004 * K, (.036 - .022 * i) * K, .0110 * K, 0, "decal", .15) for i, t in enumerate(("MILK", "BREAD", "TORCH", "BATTERY"))], [d.paint("decal", np.abs(d.box(-.034 * K, (.036 - .022 * i) * K, .007 * K, .007 * K)) - .0005 * K, .9) for i in range(4)]), "front", .0010, .0003, .2, .001, seed=8)
    magnet(M, sub(n, 0, .0010, .048), "disc", "pl_green")
    for i, (x, z, m, a) in enumerate(((-.150, -.10, "pl_red", 8), (-.105, -.085, "pl_blue", -12), (-.062, -.105, "pl_yellow", 5), (-.020, -.090, "pl_green", -7))):
        o = sub(q, x, DT, z, 0, 0, a)
        letter(M, o, "HOME"[i], m)
    magnet(M, sub(q, .06, DT, -.18), "star", "pl_mint"), magnet(M, sub(q, -.14, DT, -.21), "disc", "pl_white")
    # ---- right: open, hung on the right
    o = place((.4975, BF + .008, zc), OPEN)
    r = sub(o, -w / 2, 0, 0)
    door_front(M, r, w, h, 1, "door")
    bx(M, r, 0, -.010, 0, w - .075, .030, h - .075, "liner", .008, 3, "door")
    for z, k in ((-.78, .13), (-.40, .10), (-.05, .10), (.30, .08), (.60, .08)):   # racks on the door
        bw = w - .11
        bx(M, r, 0, -.060, z, bw, .080, .008, "pl_white", .002, 1, "door")
        for s in (-1, 1):
            bx(M, r, s * bw / 2, -.060, z + k / 2, .008, .080, k, "pl_white", .002, 1, "door")
        S.panes.append(([[np.array(g3(*r(a, -.100 - .006 * math.cos(a / bw * math.pi), z + c))) for a in np.linspace(-bw / 2, bw / 2, 7)] for c in (.0, k)], "door"))
        bx(M, r, 0, -.104, z + k, bw + .006, .010, .012, "pl_white", .003, 2, "door")
    dq = lambda a, z: sub(r, a, -.062, z + .0045)
    for a, z, rad_, hh, m, c in ((-.13, -.78, .034, .30, "pl_green", "pl_white"), (-.045, -.78, .036, .28, "milk", "pl_blue"), (.050, -.78, .032, .31, "sauce", "pl_yellow"), (.130, -.78, .034, .26, "pl_white", "pl_green"),
                                 (-.12, -.40, .026, .17, "pl_red", "pl_white"), (-.055, -.40, .026, .16, "pl_yellow", "pl_red"), (.10, -.40, .028, .18, "pl_green", "pl_black"), (.0, -.05, .026, .15, "pl_white", "pl_blue"), (-.12, .30, .022, .11, "pl_black", "pl_red")):
        bottle(M, dq(a, z)(0, 0, 0), rad_, hh, m, c, .36, bone="door", yaw=0)
    for a, z, m in ((.02, -.40, "cheese"), (.10, -.05, "tomato"), (-.10, -.05, "sauce"), (.0, .30, "carrot"), (.09, .30, "crust"), (-.06, .60, "cheese")):
        turnpart(M, [(0, 0), (.028, 0), (.030, .004), (.030, .070), (0, .070)], dq(a, z)(0, 0, 0), Z_, m, 18, "door", wear=False)
        turnpart(M, [(.031, .066), (.032, .068), (.032, .084), (.030, .086), (0, .086)], dq(a, z)(0, 0, 0), Z_, "pl_white", 20, "door", caps=(False, False))
    bx(M, dq(.10, .60), 0, 0, .025, .10, .055, .048, "pl_blue", .003, 2, "door")


def letter(M, q, c, mat):
    """Plastic fridge letter, 45 mm tall."""
    b = lambda x, z, w, h: bx(M, q, x, .0035, z, w, .007, h, mat, .0022, 2)
    if c == "H":
        b(-.012, 0, .008, .045), b(.012, 0, .008, .045), b(0, 0, .018, .008)
    elif c == "E":
        b(-.010, 0, .008, .045), b(.002, .0185, .022, .008), b(.001, 0, .018, .008), b(.002, -.0185, .022, .008)
    elif c == "M":
        b(-.015, 0, .008, .045), b(.015, 0, .008, .045)
        for s in (-1, 1):
            bx(M, sub(q, s * .0065, 0, -.006, 0, 0, s * -28), 0, .0035, 0, .008, .007, .030, mat, .0022, 2)
    else:
        turnpart(M, [(.0135, 0), (.0135, .0055), (.0150, .007), (.0215, .007), (.0230, .0055), (.0230, 0)], q(0, 0, 0), q.F, mat, 26, caps=(False, False))


def build_fridge():
    _glowing("liner", (.70, .73, .75), (.62, .80, 1.0), .055)
    tinted("egg", (.560, .360, .220), (.620, .440, .300), .55, 20, .0001)
    tinted("card_", (.330, .300, .260), (.290, .260, .220), .9, 30, .0008)
    d = build_place("Fridge", 1.10, {"fridge_body": lambda M, S: (body(M, S), inside(M, S)), "fridge_doors": doors}, [(RT, None, (0, 0, 0), (0, 0, .5)), ("door", RT, (.4975, BF + .008, 1.0), (.4975, BF + .1, 1.0))], res=1500,
                       use=("inox", "inox_x", "chrome", "liner", "screen", "paper", "porcelain", "egg", "card_", "crust", "crumb", "carrot", "salad", "tomato", "stalk", "pasta", "sauce", "cheese", "lemon", "milk", "orange", *PLASTIC), paints=daily(), walls=CASES, lamps_={"cold": (.80, .92, 1.0)},
                       glass=((.72, .78, .80), .10, .06), screen=((.55, .80, 1.0), (1.0, .46, .08)), accent=((.66, .30, .035), (.58, .26, .03)), mark=(.05, .05, .055), wear=.004, dusty=.04, dustcol=(.45, .42, .37), dirt=(.11, .10, .085))
    d["power"].update(fridge_body=.55, fridge_doors=.9)  # soft light, so the food still shows
    return d


if __name__ == "__main__":
    finish(build_fridge(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
