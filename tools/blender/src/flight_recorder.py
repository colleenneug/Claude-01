# needs: home
# ============================================================================
#  FLIGHT RECORDER  (id: flight_recorder)   46 cm long
#  The orange box: armoured memory drum on a ribbed chassis, reflective tape,
#  carry handle, a crushed corner and a wiring loom ripped out of its socket.
#  Bones: root, handle
# ============================================================================
ID = "flight_recorder"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
L, W, H = .30, .150, .165                                                      # electronics box: long, deep, high
CX, DR, DL = .155, .074, .150                                                   # memory drum: where it starts, radius, length
Z0 = .020                                                                    # chassis height


def dented(M, i0, spots):
    """Push the skin in where it hit something. spots: (x, f, z, radius, depth, direction in place axes)."""
    P = np.array([(v[0] / K, -v[1] / K, v[2] / K) for v in M.v[i0:]], float)
    for x, f, z, r, dep, n in spots:
        k = np.linalg.norm(P - np.array((x, f, z)), axis=1) / r
        w = np.clip(1 - k, 0, 1) ** 1.4
        w = w * (1 + .30 * np.sin(k * 9 + P[:, 0] * 60))
        P += np.array(n, float) / np.linalg.norm(n) * (dep * w)[:, None]
    for i, p in enumerate(P):
        M.v[i0 + i] = np.array(g3(*p))


def tape_(d, x, w, upright=True):
    """Reflective tape: silver diamonds under a clear film, one end lifting."""
    q = np.abs((d.x if upright else d.y) - x) - w / 2
    d.raise_(q, .0010, .0008)
    d.paint("trim", q, 1.0)
    p = .0052 * K
    a, b = (d.x + d.y) / p, (d.x - d.y) / p
    net = np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b))) * p * .7
    d.paint("tone", np.maximum(q, net - .00022 * K), .9)
    d.paint("cut", np.abs(q + .0010 * K) - .00025 * K, .4)


def shell_art(words=(), bands=(), vents=False, seed=0):
    def art(d):
        g = d.rng.uniform
        d.groove(np.abs(d.rim - .0070 * K), .0008 * K, .0011)
        for x in bands:
            tape_(d, x * K, .024 * K)
        for t, x, y, h in words:
            d.text(t, x * K, y * K, h * K, 0, "decal", .18)
        d.bolts(.0040 * K, .0019 * K)
        d.scrapes(46, (.01 * K, .07 * K), (.0002 * K, .0009 * K))
        d.scuffs(18, (.01 * K, .06 * K))
        for _ in range(5):
            d.paint("stain", blotch(d, g(-.5, .5) * d.w, g(-.5, .5) * d.t, g(.01, .035) * K), g(.3, .8), .006 * K)
        flake(d, .22, .030, "trim", streaks=0)
    return art


def box_(M, S):
    zc = Z0 + H / 2 + .006
    i0 = len(M.v)
    # core box with rounded long edges, then armour plates on every side
    cube(M, -.008, 0, zc, L, W, H, "orange_", .010, 4, cuts=7)
    x0 = -.008
    pan(M, S, x0, W / 2 + .0002, zc, L - .022, H - .022, "orange_", shell_art([("FLIGHT RECORDER", 0, .028, .0165), ("DO NOT OPEN", 0, .004, .0125), ("RETURN TO DIVISION AIR SAFETY", 0, -.0145, .0066), ("S/N 0417-C", -.085, -.052, .0072)], (-.118, .118)), .0030, bev=.0012, step=.022, lip=.003)
    pan(M, S, x0, -W / 2 - .0002, zc, L - .022, H - .022, "orange_", shell_art([("ENREGISTREUR DE VOL", 0, .028, .0135), ("NE PAS OUVRIR", 0, .004, .0125), ("HANGAR THREE", 0, -.022, .0085)], (-.118, .118)), .0030, "back", bev=.0012, step=.022, lip=.003)
    pan(M, S, x0, 0, zc + H / 2 + .0002, L - .022, W - .022, "orange_", shell_art([("TOP", 0, .044, .0110)], (-.118, .118)), .0030, "up", bev=.0012, step=.022, lip=.003)
    dented(M, i0, [(-.155, .070, zc + .080, .085, .030, (1, -1, -1.1)), (.075, .078, zc - .02, .055, .0070, (0, -1, 0)), (-.03, -.080, zc + .03, .070, .0090, (0, 1, 0)), (.04, .02, zc + .088, .060, .0060, (0, 0, -1))])
    # chassis: folded steel sled with lightening holes, shock mounts under it
    for s in (-1, 1):
        prism(M, [(-.172, 0), (.300, 0), (.310, .006), (.310, .014), (.300, .020), (-.172, .020), (-.182, .014), (-.182, .006)], X_, Z_, .010, (0, s * .064 - .005, 0), "gun", .0014, 2)
        for x in (-.125, .010, .150, .265):
            turnpart(M, [(0, 0), (.0062, 0), (.0062, .0040), (.0044, .0052), (0, .0052)], (x, s * .0692, .010), MUZZLE * s, "steel", 6)
            turnpart(M, [(.0072, .0), (.0110, .0003), (.0110, .0018), (.0066, .0020)], (x, s * .0690, .010), MUZZLE * s, "steel", 16)
    for x in (-.15, -.02, .12, .285):
        cube(M, x, 0, .010, .024, .124, .012, "gun", .0014, 2)
    for x in (-.115, .098):                                                   # straps over the box down to the sled
        for s in (-1, 1):
            cube(M, x0 + x, s * (W / 2 + .0036), Z0 + .012, .020, .0050, .036, "steel", .0010, 1)
            bolts_on(M, [(x0 + x, s * (W / 2 + .0062), Z0 + .014)], MUZZLE * s, .0052, .0045)
    # left end: connector panel with the socket the loom was torn out of
    xl = x0 - L / 2
    pan(M, S, xl - .0002, 0, zc - .012, .120, .108, "gun", lambda d: (d.text("J1  POWER", .026 * K, .043 * K, .0052 * K, 0, "decal", .17), d.text("J2  DATA", -.030 * K, .043 * K, .0052 * K, 0, "decal", .17), d.text("TEST", .030 * K, -.034 * K, .0050 * K, 0, "decal", .17), d.bolts(.0050 * K, .0018 * K), d.scuffs(10, (.01 * K, .04 * K)), d.scorch(-.028 * K, .010 * K, .022 * K, .8, .003)), .0034, "left", bev=.0010, step=.02, lip=.003)
    for f, z, r in ((.026, zc + .004, .0165), (-.028, zc + .004, .0165)):
        # place f grows toward the viewer; the panel looks left
        turnpart(M, [(r - .003, -.004), (r - .003, .012), (r - .0012, .0135), (r, .0125), (r, .0040), (r + .0040, .0036), (r + .0044, .0020), (r + .0044, 0)], (xl - .0036, f, z), -X_, "steel", 28, caps=(False, False))
        turnpart(M, [(r - .003, .0030), (0, .0030)], (xl - .0036, f, z), -X_, "dark", 24, caps=(False, False))
        n = 0
        for rr, m in ((.0035, 4), (.0085, 9)):
            for i in range(m):
                a = 2 * math.pi * i / m
                n += 1
                if f > 0 and n in (3, 7, 8, 12):
                    continue
                turnpart(M, [(0, 0), (.0011, 0), (.0011, .0060), (.0006, .0068), (0, .0068)], (xl - .0062, f + rr * math.cos(a), z + rr * math.sin(a)), -X_, "goldb", 8)
    for i in range(3):
        turnpart(M, [(0, 0), (.0042, 0), (.0042, .0030), (.0030, .0036), (.0030, .0060), (0, .0064)], (xl - .0036, .036 - .013 * i - .018, zc - .034), -X_, ("steel", "goldb", "steel")[i], 14)
    # torn mounting ear and a lump of the airframe that came with it
    q = place((xl - .030, -.050, .008), 14, 0, -6)
    prism(M, [(-.05, -.020), (.03, -.024), (.035, .014), (.012, .022), (-.010, .012), (-.034, .024), (-.056, .004)], q.X, q.F, .0035, q(0, 0, 0), "steel", .0008)
    # handle: two posts and a rubber grip, a little bent
    zt = zc + H / 2 + .003
    for s in (-1, 1):
        cube(M, x0 + s * .072, 0, zt + .0035, .030, .034, .007, "gun", .0018, 2)
        bolts_on(M, [(x0 + s * .072, k * .0115, zt + .007) for k in (-1, 1)], Z_, .0042, .0036)
        turnpart(M, [(0, -.015), (.0066, -.015), (.0072, -.014), (.0072, .014), (.0066, .015), (0, .015)], (x0 + s * .072, 0, zt + .0145), MUZZLE, "steel", 16)
    hp = [(x0 - .072, 0, zt + .0145), (x0 - .071, .003, zt + .040), (x0 - .056, .005, zt + .056), (x0 + .054, .006, zt + .052), (x0 + .070, .003, zt + .038), (x0 + .072, 0, zt + .0145)]
    run(M, hp, .0052, "steel", 12, .014, "handle")
    grip = [(x0 - .044, .0052, zt + .0556), (x0 + .043, .0058, zt + .0525)]
    run(M, grip, lambda t: .0092 + .0010 * math.cos(t * 2 * math.pi * 4), "hose", 14, 0, "handle")
    # underwater locator beacon on the back of the sled end
    turnpart(M, [(0, 0), (.0150, 0), (.0165, .0016), (.0165, .0900), (.0150, .0920), (.0060, .0920), (.0060, .0960), (0, .0960)], (.186, -.094, .0225), X_, "white_", 22)
    for x in (.205, .258):
        turnpart(M, [(.0166, -.005), (.0182, -.005), (.0182, .005), (.0166, .005)], (x, -.094, .0225), X_, "steel", 22, caps=(False, False))
        cube(M, x, -.076, .012, .010, .030, .004, "steel", .0008)


def memory(M, S):
    """Crash-survivable memory: a thick orange drum with a bolted lid."""
    zc = Z0 + .006 + DR + .008
    x = CX - .010
    i0 = len(M.v)
    turnpart(M, [(.060, -.004), (.066, .0), (.066, .014), (DR, .018), (DR + .0012, .022), (DR + .0012, .036), (DR, .040), (DR, DL - .030), (DR + .0070, DL - .026), (DR + .0080, DL - .023), (DR + .0080, DL - .004), (DR + .0066, DL - .001), (DR - .010, DL + .0006)], (x, 0, zc), X_, "orange_", 56, caps=(True, False))
    for k, x1 in enumerate((.046, .098)):                                       # tape round the drum
        turnpart(M, [(DR + .0001, x1 - .011), (DR + .0008, x1 - .0106), (DR + .0008, x1 + .0106), (DR + .0001, x1 + .011)], (x, 0, zc), X_, "tapes", 56, caps=(False, False))
    turnpart(M, [(DR - .010, DL + .0004), (DR - .012, DL + .0046), (DR - .030, DL + .0060), (.020, DL + .0060), (.018, DL + .0030), (0, DL + .0030)], (x, 0, zc), X_, "orange_", 48, caps=(False, False))
    for i in range(12):
        a = 2 * math.pi * (i + .5) / 12
        if i == 4:
            turnpart(M, [(.0044, 0), (.0040, -.004), (0, -.004)], (x + DL + .0004, (DR - .002) * math.cos(a), zc + (DR - .002) * math.sin(a)), X_, "dark", 12, caps=(False, False))
            continue
        turnpart(M, [(.0074, 0), (.0074, .0012), (.0052, .0014), (.0052, .0060), (.0040, .0072), (0, .0072)], (x + DL - .0002, (DR - .002) * math.cos(a), zc + (DR - .002) * math.sin(a)), X_, "steel", 6)
    dented(M, i0, [(x + .085, .064, zc + .050, .048, .0100, (0, -1, -.8)), (x + DL, .055, zc - .045, .040, .0080, (-1, -.6, .5))])
    face(M, S, g3(x + DL + .0061, 0, zc), np.cross(Z_, X_), Z_, .086 * K, .086 * K, "orange_", lambda d: (d.text("MEMORY", 0, .012 * K, .0125 * K, 0, "decal", .18), d.text("1100 C", 0, -.0065 * K, .0085 * K, 0, "decal", .18), d.text("6000 M", 0, -.0205 * K, .0085 * K, 0, "decal", .18), d.scuffs(8, (.01 * K, .03 * K))), .0010 * K, cut=.026 * K, bone=RT, bev=.0003 * K, step=.02 * K, lip=.002 * K)
    # saddle and two clamp bands
    for x1 in (.024, .116):
        prism(M, [(-.060, 0), (.060, 0), (.066, .040), (.050, .020), (.030, .0105), (0, .0070), (-.030, .0105), (-.050, .020), (-.066, .040)], MUZZLE, Z_, .012, (x + x1 - .006, 0, Z0 - .001), "gun", .0010, 1)
        turnpart(M, [(DR + .0010, -.0055), (DR + .0032, -.0055), (DR + .0032, .0055), (DR + .0010, .0055)], (x + x1, 0, zc), X_, "steel", 48, caps=(False, False))
        cube(M, x + x1, .0, zc + DR + .0080, .013, .022, .012, "steel", .0012, 2)
        run(M, [(x + x1, -.016, zc + DR + .0090), (x + x1, .019, zc + DR + .0090)], .0024, "steel", 8)
    # short armoured cable from the box to the drum
    run(M, [(.136, .046, .150), (.150, .049, .172), (.176, .040, .186), (.196, .024, .182), (.202, .010, zc + DR + .001)], .0062, "hose", 12, .02)
    turnpart(M, [(.0110, 0), (.0110, .008), (.0078, .0100), (.0078, .016)], (.202, .010, zc + DR - .001), Z_, "steel", 18)


def loom(M, S):
    """What is left of the wiring: braided sleeve, burst end, bare copper, the plug lying loose."""
    zc = Z0 + H / 2 + .006
    xl = -.008 - L / 2
    p0 = (xl - .012, -.028, zc + .004)
    P = [p0, (xl - .040, -.026, zc + .002), (xl - .074, -.010, zc - .040), (xl - .080, .030, .020), (xl - .050, .080, .0098), (xl + .010, .128, .0092), (xl + .070, .136, .0092), (xl + .108, .152, .0100)]
    turnpart(M, [(.0190, 0), (.0190, .010), (.0170, .012), (.0150, .024), (.0100, .030)], (xl - .0145, -.028, zc + .004), -X_, "gun", 24)
    for i in range(12):
        a = 2 * math.pi * i / 12
        box(M, (g3(xl - .0195, -.028 + .0192 * math.cos(a), zc + .004 + .0192 * math.sin(a)), X_, vec(0, math.sin(a), math.cos(a)), vec(0, -math.cos(a), math.sin(a))), (.009 * K, .0026 * K, .0010 * K), "gun", RT, .0003 * K, 1)
    run(M, P, .0086, "braid", 14, .030)
    e, d = np.array(P[-1]), np.array(P[-1]) - np.array(P[-2])
    d = d / np.linalg.norm(d)
    turnpart(M, [(.0088, -.004), (.0104, -.003), (.0106, .004), (.0084, .006), (.0060, .004)], tuple(e), unit(vec(d[0], -d[1], d[2])), "braid", 18)
    g = np.random.default_rng(6)
    cols = ("red_", "hose", "white_", "blue", "yellow_", "hose", "red_", "white_", "green_", "blue")
    for i in range(10):                                                       # strands
        a = 2 * math.pi * i / 10
        side, up = np.array((-d[1], d[0], 0)), np.array((0, 0, 1))
        r = .0048
        s = e + side * r * math.cos(a) + up * r * math.sin(a)
        n = g.uniform(.022, .070)
        w = side * (math.cos(a) * g.uniform(.10, .60) + g.normal(0, .15)) + up * (math.sin(a) * .35 + .10)
        q = [s - d * .010, s + d * n * .3, s + d * n * .7 + w * n * .4, s + d * n + w * n * .9]
        q = [np.array((v[0], v[1], max(.0024, v[2]))) for v in q]
        q[-1][2] = max(.0022, q[-1][2] - n * .22)
        run(M, [tuple(v) for v in q], .0017, cols[i], 7, .010)
        t = q[-1] - q[-2]
        t = t / np.linalg.norm(t)
        for k in range(4):                                                    # frayed copper
            o = np.array((g.normal(0, .0007), g.normal(0, .0007), g.normal(0, .0005)))
            run(M, [tuple(q[-1] - t * .003 + o * .5), tuple(q[-1] + t * g.uniform(.004, .009) + o * 3)], .00036, "copper", 4, ends=(False, False))
    # the plug that belonged in J1, its pins bent
    c, ax = np.array((-.075, .165, .0148)), unit(vec(.90, .42, .06))
    turnpart(M, [(.0100, -.026), (.0122, -.024), (.0126, -.010), (.0144, -.008), (.0144, .010), (.0132, .012), (.0132, .0050), (0, .0050)], tuple(c), ax, "steel", 24)
    for i in range(9):
        a = 2 * math.pi * i / 9
        u, v = unit(np.cross(ax, Z_)), unit(np.cross(ax, np.cross(ax, Z_)))
        s = np.array(g3(*c)) + (ax * .0050 + (u * math.cos(a) + v * math.sin(a)) * .0082) * K
        b = np.array((s[0], -s[1], s[2])) / K
        k = np.array((ax[0], -ax[1], ax[2]))
        run(M, [tuple(b), tuple(b + k * .005), tuple(b + k * .008 + g.normal(0, .0010, 3))], .0009, "goldb", 6)
    back = np.array((ax[0], -ax[1], ax[2]))
    run(M, [tuple(c - back * .024), tuple(c - back * .045 + (0, 0, -.003)), (-.142, .150, .0085), (-.163, .172, .0080)], .0074, "braid", 12, .02)


def build_flight_recorder():
    NATURE["goldb"] = lambda G: lambda N: dict(color=N.mix(N.noise(300, 3), (.80, .52, .16), (.62, .38, .11)), rough=N.add(.22, N.mul(N.noise(500, 3), .25)), metal=1.0, height=N.mul(N.noise(900, 2), .00003), round=.0004)
    NATURE["copper"] = lambda G: lambda N: dict(color=N.mix(N.noise(200, 3), (.80, .36, .19), (.55, .22, .11)), rough=.35, metal=1.0, height=0.0, round=0)

    def braid(G):
        def fn(N):
            c = N.xyz()
            a = N.math("SINE", N.add(N.mul(c[0], 330), N.mul(c[2], 330)))
            b = N.math("SINE", N.sub(N.mul(c[1], 330), N.mul(c[2], 330)))
            w = N.mul(a, b)
            return dict(color=N.mix(N.step(-.4, .5, w), (.030, .031, .034), (.085, .088, .095)), rough=.62, metal=0.0, height=N.mul(w, .0010), round=0)
        return fn
    NATURE["braid"] = braid

    def tapes(G):
        def fn(N):
            c = N.xyz()
            a = N.math("ABSOLUTE", N.math("SINE", N.add(N.mul(c[0], 105), N.mul(c[1], 105))))
            b = N.math("ABSOLUTE", N.math("SINE", N.sub(N.mul(c[0], 105), N.mul(c[1], 105))))
            net = N.math("MINIMUM", a, b)
            dirt = N.mul(N.step(.52, .70, N.noise(12, 6, .65)), .7)
            return dict(color=N.mix(dirt, N.mix(N.step(.03, .12, net), (.36, .37, .38), (.70, .72, .73)), (.16, .12, .08)), rough=N.add(.22, N.mul(dirt, .5)), metal=.35, height=N.mul(N.step(.02, .10, net), .0002), round=0)
        return fn
    NATURE["tapes"] = tapes
    paints = {"orange_": ((.72, .165, .018), (.60, .125, .013)), "white_": ((.62, .62, .59), (.50, .50, .48)), "red_": ((.42, .035, .028), (.32, .025, .020)), "yellow_": ((.60, .37, .030), (.48, .28, .022)), "green_": ((.050, .200, .075), (.036, .150, .056)), "black_": ((.030, .030, .032), (.020, .020, .022))}
    return build_place("Flight Recorder", .30, {"recorder_all": lambda M, S: (box_(M, S), memory(M, S), loom(M, S))}, [(RT, None, (0, 0, 0), (0, 0, .1)), ("handle", RT, (-.008, 0, .21), (-.008, 0, .26))], res=1700, use=("goldb", "copper", "braid", "tapes"), paints=paints,
                       second=((.050, .110, .220), (.036, .082, .165)), mark=(.030, .030, .032), primer=(.62, .63, .64), wear=.006, dusty=.30, grime=.9)


if __name__ == "__main__":
    finish(build_flight_recorder(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
