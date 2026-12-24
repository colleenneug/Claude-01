# needs: home
# ============================================================================
#  QUALIFIER CHIP  (id: qualifier_chip)   card 8 cm long, in its clear case
#  Thin metal card, cut corner, cyan circuit and the Division's chevron lit
#  from inside, gold contacts, lying on a cradle in a small hinged clear case.
#  Bones: root, chip (lifts out), lid
# ============================================================================
ID = "qualifier_chip"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
CW, CL, TH = .080, .050, .0024                                                 # the card
W, D, H, OPEN = .106, .076, .0150, 112                                         # the case, how far its lid stands open
CARD = [(-CW / 2, -CL / 2), (CW / 2, -CL / 2), (CW / 2, CL / 2 - .011), (CW / 2 - .011, CL / 2), (-CW / 2, CL / 2)]


def circuit(d):
    """Traces run from the contacts to the chevron, every one turns at 45 degrees and ends in a pad."""
    g = d.rng.uniform
    d.groove(np.abs(d.rim - .0022 * K), .00035 * K, .00016)
    d.sink(d.box(-.0290 * K, 0, .0150 * K, .040 * K, 0, .0015 * K), .0016, .0010)
    cx, cy = .0105 * K, 0
    for s, w in ((1.0, .0021), (.62, .0014)):                                  # chevron, twice
        p = [(cx - .0125 * s * K, cy - .0060 * s * K), (cx, cy + .0068 * s * K), (cx + .0125 * s * K, cy - .0060 * s * K)]
        o = (0, (.0032 if s < 1 else 0) * -K)
        sd = d.path([(a + o[0], b + o[1]) for a, b in p]) - w * K
        d.sink(sd, .0015, .0010), d.paint("glow", sd + .0004 * K, 1.0)
    ring = np.abs(np.hypot(d.x - cx, d.y - cy) - .0182 * K)
    gap = np.abs(((np.degrees(np.arctan2(d.y - cy, d.x - cx)) + 360) % 60) - 30) * .5
    d.sink(ring - .0006 * K, .0012, .0008), d.paint("glow", np.maximum(ring - .00042 * K, (2.2 - gap) * .0004 * K), .85)
    for i in range(7):
        y = (-.0168 + .0056 * i) * K
        x0, a = -.0208 * K, (i - 3) * .0056
        r = .0182
        ex = cx - math.sqrt(max(0, r * r - min(abs(a) * .62, r * .94) ** 2)) * K
        ey = a * .62 * K
        k = abs(y - ey)
        P = [(x0, y), (max(x0, ex - k - .0004 * K), y), (ex, ey)]
        sd = d.path(P) - .00032 * K
        d.sink(sd, .0009, .0007), d.paint("glow", sd, .75 if i % 2 else 1.0)
        d.sink(d.disc(x0, y, .0009 * K), .0012, .0007), d.paint("glow", d.disc(x0, y, .00055 * K), 1.0)
    for s in (-1, 1):                                                         # branches to the right edge
        for j in range(3):
            y0 = s * (.0070 + .0030 * j)
            x1 = cx + math.sqrt(max(0, .0182 ** 2 - y0 ** 2)) * K
            x2 = (.0345 - .0018 * j) * K
            y1 = s * (.0110 + .0034 * j) * K
            if s > 0 and j == 2:
                x2 -= .004 * K
            P = [(x1, y0 * K), (x1 + abs(y1 - y0 * K), y1), (x2, y1)]
            sd = d.path(P) - .00028 * K
            d.sink(sd, .0009, .0007), d.paint("glow", sd, .8)
            d.sink(d.box(x2, y1, .0020 * K, .0014 * K), .0012, .0007), d.paint("glow", d.box(x2, y1, .0013 * K, .0008 * K), .9)
    d.text("QUALIFIER", .0262 * K, -.0205 * K, .0021 * K, 0, "decal", .16)
    d.text("DIVISION  RANGE 7", .0120 * K, .0214 * K, .0019 * K, 0, "decal", .16)
    d.scuffs(10, (.004 * K, .02 * K)), d.scrapes(16, (.003 * K, .012 * K), (.00005 * K, .00016 * K))


def chip(M, S):
    b = "chip"
    z = .0088
    prism(M, CARD, X_, unit(vec(0, 1, 0)), TH, (0, 0, z), "steel", .0005, 2, b)
    face(M, S, g3(0, 0, z + TH), X_, unit(vec(0, 1, 0)), (CW - .0022) * K, (CL - .0022) * K, "blue", circuit, .0005 * K, bone=b, bev=.0002 * K, step=.004 * K, lip=.0006 * K)
    for i in range(8):                                                        # gold contacts
        x, y = -.0290, (-.0158 + .00452 * i)
        box(M, (g3(x, -y, z + TH + .00062), X_, unit(vec(0, 1, 0)), Z_), (.0112 * K, .0033 * K, .0005 * K), "goldb", b, .0002 * K, 1)
    # crystal under a little bezel in the middle of the ring's rim, two alignment holes, grip teeth
    for x, y in ((.0350, .0060), (-.0365, .0215), (-.0365, -.0215)):
        turnpart(M, [(.0012, .0000), (.0019, .0004), (.0021, .0007), (.0014, .0008), (.0012, .0003), (0, .0002)], (x, -y, z + TH + .0004), Z_, "goldb", 18, b)
    for s in (-1, 1):
        for i in range(9):
            box(M, (g3(.004 + .0030 * i, s * (CL / 2 + .0001), z + TH / 2), X_, unit(vec(0, 1, 0)), Z_), (.0014 * K, .0009 * K, (TH - .0007) * K), "dark", b, .0002 * K, 1)
    face(M, S, g3(0, 0, z), X_, unit(vec(0, -1, 0)), (CW - .004) * K, (CL - .004) * K, "blue", lambda d: (d.text("PROPERTY OF THE DIVISION", 0, 0, .0030 * K, 0, "decal", .17), d.text("NOT TRANSFERABLE", 0, -.0065 * K, .0022 * K, 0, "decal", .17), d.scuffs(8, (.005 * K, .02 * K))), .0003 * K, bone=b, bev=.0001 * K, step=.01 * K, lip=.0005 * K)


def case(M, S):
    # tray: black base with soft feet, a cradle with four posts, light strip
    q = place((0, 0, 0))
    folded(M, q, W, D, .0075, [(.0030, 0), (.0008, .0006), (0, .0018), (0, .0052), (.0006, .0058), (.0030, .0060), (.0034, .0050), (.0060, .0046)], "black_", floor=("first", "last"), n=5)
    for a in (-1, 1):
        for b in (-1, 1):
            turnpart(M, [(0, -.0008), (.0036, -.0008), (.0040, -.0002), (.0040, .0006)], (a * (W / 2 - .010), b * (D / 2 - .010), 0), Z_, "hose", 16)
            x, f = a * (CW / 2 + .0008), b * (CL / 2 + .0008)                      # corner cradle
            if a > 0 and b < 0:
                x, f = x - .0042, f + .0042
            turnpart(M, [(.0034, .0044), (.0034, .0084), (.0030, .0088), (0, .0088)], (x, f, 0), Z_, "black_", 18)
            turnpart(M, [(.0018, .0086), (.0018, .0120), (.0012, .0126), (0, .0126)], (x + a * .0012, f + b * .0012, 0), Z_, "black_", 14)
    cube(M, 0, 0, .0062, .030, .020, .0034, "foamb", .0010, 2)
    for s in (-1, 1):
        cube(M, s * .030, 0, .0062, .010, .034, .0034, "foamb", .0010, 2)
    # clear walls: a thick-looking frame of glass round the card
    e = .0030
    rim = rounded(W - 2 * e, D - 2 * e, .0055, 6)
    rin = rounded(W - 2 * e - .0036, D - 2 * e - .0036, .0040, 6)
    n = len(rim)
    for i in range(n):
        j = (i + 1) % n
        (a0, b0), (a1, b1) = rim[i], rim[j]
        (c0, d0), (c1, d1) = rin[i], rin[j]
        pane(S, [(a0, b0, .0054), (a1, b1, .0054), (a1, b1, H), (a0, b0, H)])
        pane(S, [(c1, d1, .0054), (c0, d0, .0054), (c0, d0, H), (c1, d1, H)])
        pane(S, [(a0, b0, H), (a1, b1, H), (c1, d1, H), (c0, d0, H)])
    # lid of the same clear plastic, standing open
    t = rad(OPEN)
    hinge = np.array((0, -D / 2 + .0008, H + .0012))
    L = basis(tuple(hinge), (1, 0, 0), (0, math.cos(t), math.sin(t)))
    p = lambda a, b, c: L(a, b + D / 2 - .0008, c)
    top = .0062
    for i in range(n):
        j = (i + 1) % n
        (a0, b0), (a1, b1) = rim[i], rim[j]
        (c0, d0), (c1, d1) = rin[i], rin[j]
        pane(S, [p(a0, b0, 0), p(a1, b1, 0), p(a1, b1, top - .0012), p(a0, b0, top - .0012)], "lid")
        k = lambda a, b: (a * .984, b * .978)
        pane(S, [p(a0, b0, top - .0012), p(a1, b1, top - .0012), p(*k(a1, b1), top), p(*k(a0, b0), top)], "lid")
        pane(S, [p(c1, d1, 0), p(c0, d0, 0), p(c0, d0, top - .0018), p(c1, d1, top - .0018)], "lid")
        pane(S, [p(a0, b0, 0), p(c0, d0, 0), p(c1, d1, 0), p(a1, b1, 0)], "lid")
    half = n // 2
    for zz, src in ((top, [(a * .984, b * .978) for a, b in rim]), (top - .0018, rin)):
        for i in range(half - 1):                                             # strips across the flat top
            a, b, c, d = src[i], src[i + 1], src[n - 2 - i], src[n - 1 - i]
            pane(S, [p(*a, zz), p(*b, zz), p(*c, zz), p(*d, zz)], "lid")
    # hinge barrels and the push catch
    for s in (-1, 1):
        for k, (m, b) in enumerate((("black_", RT), ("steel", "lid"), ("black_", RT))):
            x = s * .030 + (k - 1) * .0052
            turnpart(M, [(0, -.0024), (.0019, -.0024), (.0022, -.0021), (.0022, .0021), (.0019, .0024), (0, .0024)], (x, -D / 2 - .0004, H + .0004), X_, m, 14, b)
        cube(M, s * .030, -D / 2 + .0012, .0095, .015, .0022, .0100, "black_", .0006, 2)
        c = L(s * .030, .0060, .0040)
        box(M, (g3(*c), L.X, L.F, L.Z), (.0044 * K, .0110 * K, .0010 * K), "steel", "lid", .0003 * K, 1)
    cube(M, 0, D / 2 - .0006, .0100, .020, .0024, .0072, "black_", .0007, 2)
    cube(M, 0, D / 2 + .0011, .0104, .0130, .0016, .0040, "yellow_", .0006, 2)
    c = L(0, D - .0030, .0022)
    box(M, (g3(*c), L.X, L.F, L.Z), (.020 * K, .0030 * K, .0044 * K), "black_", "lid", .0007 * K, 2)
    # label on the front of the tray, status light
    pan(M, S, -.026, D / 2 + .0001, .0036, .038, .0034, "blue", lambda d: d.text("RANGE 7 - PASS", 0, 0, .0021 * K, 0, "decal", .17), .0002, bev=.00008, step=.01, lip=.0004)
    turnpart(M, [(.0013, 0), (.0013, .0004), (.0008, .0009), (0, .0010)], (.034, D / 2 - .0001, .0036), MUZZLE, "cyanl", 14, wear=False)


def build_qualifier_chip():
    NATURE["goldb"] = lambda G: lambda N: dict(color=N.mix(N.noise(300, 3), (.80, .52, .16), (.68, .42, .12)), rough=N.add(.20, N.mul(N.noise(500, 3), .22)), metal=1.0, height=N.mul(N.noise(900, 2), .00003), round=.0004)
    paints = {"black_": ((.030, .032, .036), (.020, .021, .024)), "yellow_": ((.60, .37, .030), (.48, .28, .022)), "white_": ((.60, .60, .57), (.48, .48, .46)), "foamb": ((.022, .023, .026), (.014, .015, .017))}
    R = build_place("Qualifier Chip", .068, {"chip_all": lambda M, S: (chip(M, S), case(M, S))}, [(RT, None, (0, 0, 0), (0, 0, .03)), ("chip", RT, (0, 0, .0095), (0, 0, .03)), ("lid", RT, (0, -D / 2, H), (0, -D / 2 - .01, H + .03))], res=1700, glass=((.42, .52, .56), .08), use=("goldb",), paints=paints,
                    lamps_={"cyanl": (.10, .78, 1.0)}, glow=(.05, .68, 1.0), second=((.052, .062, .074), (.034, .041, .050)), mark=(.60, .66, .70), wear=.0014, dusty=.05, grime=.35)
    R["power"] = {"chip_all": 1.9}                                            # the circuit glows, but its lines stay sharp
    return R


if __name__ == "__main__":
    finish(build_qualifier_chip(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
