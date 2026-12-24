# needs: home
# ============================================================================
#  DECODING CORE  (id: decoding_core)   signal decoder canister, 40 cm tall
#  Steel canister with a tall window; a violet crystal hangs between two
#  emitters and turns slowly. Cooling fins, valves, cables and a small readout.
#  Bones: root, crystal (turns)
# ============================================================================
ID = "decoding_core"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
R, Z0, Z1, OPEN = .066, .132, .272, 58                                          # radius, foot and top of the window, half its width in degrees
VIOLET = (.52, .10, 1.0)


def canister(M, S):
    o = (0, 0, 0)
    T = lambda prof, m, seg=56, bone=RT, **k: turnpart(M, prof, o, Z_, m, seg, bone, **k)
    B = Barrel(o, Z_, R)
    # foot: rubber ring, base casting with vents, clamp ring
    T([(0, 0), (.070, 0), (.0735, .003), (.0735, .010), (.071, .013)], "hose")
    T([(.071, .012), (.0755, .014), (.0770, .017), (.0770, .050), (.0755, .053), (.068, .056)], "gun")
    T([(.068, .055), (.068, .061)], "dark", caps=(False, False))
    # fins: seven thin discs round the lower body
    for i in range(7):
        z = .0615 + .0085 * i
        T([(.052, z), (.0755, z + .0004), (.0765, z + .0014), (.0765, z + .0024), (.0755, z + .0034), (.052, z + .0038)], "black_", 56, caps=(False, False))
    T([(.0535, .058), (.0535, .124)], "dark", 40, caps=(False, False))
    for u in (45, 135, 225, 315):                                             # tie rods through the fins
        turnpart(M, [(.0032, 0), (.0032, .066)], B.at(.0580, u, .0050), Z_, "steel", 10, caps=(False, False))
    T([(.054, .1205), (.0690, .1215), (.0705, .1235), (.0705, .1290), (.0690, .1310), (.0600, .1320)], "gun")
    # upper body
    T([(.0600, .2720), (.0690, .2730), (.0705, .2750), (.0705, .2810), (.0690, .2830), (R, .2840)], "gun")
    T([(R, .2835), (R, .3080), (.0645, .3100), (.0560, .3120)], "enamel")
    T([(.0560, .3115), (.0560, .3180)], "violetl", wear=False, caps=(False, False))
    T([(.0560, .3175), (.0640, .3185), (.0655, .3205), (.0655, .3400), (.0635, .3430), (.0480, .3510), (.0300, .3525), (0, .3525)], "enamel")
    # shell with the window cut out of it, inner lining
    wrap(M, B, .1315, .2725, OPEN + 7, 360 - OPEN - 7, "enamel", backside, -.0010, .0040, .0010, .016, .002, seed=5)
    In = Barrel(o, Z_, .0612)
    n0 = In.N
    In.N = lambda t, u: -n0(t, u)
    plate(M, In, (.1315, .2725), (360 - OPEN - 4, OPEN + 4), 0, .0010 * K, "dark", RT, bev=.0003 * K, step=.02 * K, lip=.001 * K, art=lambda d: ([d.sink(d.disc(x * K, y * K, .0040 * K), .003, .001) for x in np.linspace(-.10, .10, 9) for y in np.linspace(-.05, .05, 5)], [d.paint("glow", np.abs(d.y - y * K) - .0006 * K, .5) for y in (-.0375, -.0125, .0125, .0375)]), seed=6)
    # window frame: two upright posts, clear curved pane, three cage bars
    for s in (-1, 1):
        for u, w, th, m in ((OPEN + 2.5, .0135, .0120, "gun"),):
            box(M, (g3(*B.at((Z0 + Z1) / 2, s * u, -.0010)), B.s * math.cos(rad(s * u)) - B.f * math.sin(rad(s * u)), B.out(s * u), Z_), (w * K, th * K, .146 * K), m, RT, .0016 * K, 2)
        for z in np.linspace(.146, .258, 5):
            turnpart(M, [(.0030, 0), (.0030, .0014), (.0018, .0020), (.0016, .0009), (0, .0009)], B.at(z, s * (OPEN + 2.5), .0048), B.out(s * (OPEN + 2.5)), "steel", 10)
    n = 14
    for i in range(n):
        u0, u1 = -OPEN + 2 * OPEN * i / n, -OPEN + 2 * OPEN * (i + 1) / n
        pane(S, [B.at(Z0 - .002, u0, -.002), B.at(Z0 - .002, u1, -.002), B.at(Z1 + .002, u1, -.002), B.at(Z1 + .002, u0, -.002)])
    for z in (.1685, .2355):
        run(M, [B.at(z, u, .0030) for u in np.linspace(-OPEN - 1, OPEN + 1, 19)], .0024, "steel", 8)
    run(M, [B.at(.1290, 0, .0040), B.at(.1360, 0, .0032), B.at(.2680, 0, .0032), B.at(.2750, 0, .0040)], .0022, "steel", 8, .004)
    # emitters above and below the crystal
    for s, z in ((1, Z0 + .001), (-1, Z1 - .001)):
        turnpart(M, [(0, 0), (.0520, 0), (.0535, .0015), (.0535, .0040), (.0300, .0060), (.0280, .0150), (.0240, .0175), (.0160, .0180), (.0150, .0120), (0, .0120)], (0, 0, z), Z_ * s, "machined", 36)
        turnpart(M, [(.0150, .0125), (0, .0125)], (0, 0, z), Z_ * s, "violetl", 24, wear=False, caps=(False, False))
        for i in range(6):
            a = rad(60 * i)
            run(M, [(.026 * math.cos(a), .026 * math.sin(a), z + s * .0155), (.0235 * math.cos(a), .0235 * math.sin(a), z + s * .0260), (.0170 * math.cos(a), .0170 * math.sin(a), z + s * .0335)], lambda k: .0018 - .0012 * k, "goldb", 7)


def backside(d):
    d.groove(np.abs(d.rim - .0060 * K), .0007 * K, .0010)
    d.sink(d.box(0, .010 * K, .090 * K, .070 * K, 0, .006 * K), .0022, .0014)
    d.text("DECODING CORE", 0, .0290 * K, .0062 * K, 0, "decal", .18)
    d.text("LISTENING STATION 4", 0, .0165 * K, .0048 * K, 0, "decal", .17)
    d.text("DO NOT TURN CRYSTAL BY HAND", 0, .0070 * K, .0034 * K, 0, "decal", .16)
    warn(d, 0, -.0125, .0085)
    for s in (-1, 1):
        for i in range(8):
            q = d.box(s * .074 * K, (-.042 + .012 * i) * K, .022 * K, .0050 * K, 0, .0024 * K)
            d.sink(q, .0060, .0014), d.paint("cut", q + .0004 * K, .9)
    hazard(d, np.abs(d.y + d.t / 2 - .0125 * K) - .0045 * K, .018)
    d.bolts(.0042 * K, .0018 * K), d.scuffs(16, (.008 * K, .05 * K)), d.scrapes(24, (.008 * K, .03 * K), (.0001 * K, .0004 * K))
    flake(d, .20, .018, "trim", streaks=0)


def gem(M, S):
    """The crystal: a long double point with smaller ones grown out of its waist."""
    b, c = "crystal", (Z0 + Z1) / 2
    g = np.random.default_rng(8)
    ring = lambda r, z, a0=0, n=6, wob=.10: [(r * (1 + g.uniform(-wob, wob)) * math.cos(rad(a0 + 360 / n * i)), r * (1 + g.uniform(-wob, wob)) * math.sin(rad(a0 + 360 / n * i)), c + z) for i in range(n)]
    for rings, bev in (([[(.0010, .0006, c - .0445), (-.0008, .0010, c - .0445), (0, -.0012, c - .0445)], ring(.0205, -.0165, 10), ring(.0225, .0080, 10), [(.0014, .0004, c + .0470), (-.0010, .0010, c + .0470), (0, -.0012, c + .0470)]], .0010),):
        faceted(M, rings, "gemv", bev, b)
    for i in range(7):
        a, up = rad(51 * i + 20), g.uniform(-.8, 1.1)
        d = np.array((math.cos(a), math.sin(a), up))
        d /= np.linalg.norm(d)
        p0 = np.array((.010 * math.cos(a), .010 * math.sin(a), c + g.uniform(-.014, .010)))
        L, r = g.uniform(.022, .034), g.uniform(.0042, .0068)
        x = np.cross(d, (.3, .2, .9))
        x /= np.linalg.norm(x)
        y = np.cross(d, x)
        hexa_ = lambda k, rr: [tuple(p0 + d * L * k + (x * math.cos(rad(60 * j)) + y * math.sin(rad(60 * j))) * rr) for j in range(6)]
        faceted(M, [hexa_(0, r * .8), hexa_(.66, r), [tuple(p0 + d * L + x * r * .12), tuple(p0 + d * L - x * r * .10 + y * r * .08), tuple(p0 + d * L - y * r * .10)]], "gemv", .0004, b)


def faceted(M, rings, mat, bev, bone):
    """Hull of a few outlines with finely ground edges."""
    bm = bmesh.new()
    for r in rings:
        for p in r:
            bm.verts.new(Vector(g3(*p)))
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    junk = list({v for v in res["geom_interior"] + res["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(bm, geom=junk, context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=rad(5), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lay = bm.faces.layers.int.new("bev")
    done = bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > rad(8)], offset=bev * K, segments=1, profile=.5, affect="EDGES", clamp_overlap=True)
    for f in done["faces"]:
        f[lay] = 1
    bm_part(M, bm, mat, bone)


def fittings(M, S):
    """Cap with handle and valve, side box with a readout, cables that loop from the cap to the foot."""
    B = Barrel((0, 0, 0), Z_, .0655)
    for i in range(10):
        u = 36 * i + 18
        turnpart(M, [(.0040, 0), (.0040, .0010), (.0030, .0012), (.0030, .0040), (0, .0044)], tuple(np.array((.0565 * math.sin(rad(u)), .0565 * math.cos(rad(u)), .3462))), unit(vec(.45 * math.sin(rad(u)), -.45 * math.cos(rad(u)), 1)), "steel", 6)
    # folding handle over the top
    for s in (-1, 1):
        cube(M, s * .036, 0, .3540, .012, .018, .010, "gun", .0014, 2)
        turnpart(M, [(0, -.0050), (.0048, -.0050), (.0048, .0050), (0, .0050)], (s * .036, 0, .3600), X_, "steel", 14)
    run(M, [(-.036, 0, .3600), (-.036, .004, .3880), (.036, .004, .3880), (.036, 0, .3600)], .0036, "steel", 10, .012)
    run(M, [(-.0190, .004, .3880), (.0190, .004, .3880)], .0062, "hose", 14)
    # filler valve and antenna plug on the cap
    turnpart(M, [(.0110, 0), (.0110, .0050), (.0085, .0065), (.0085, .0130), (.0100, .0140), (.0100, .0190), (.0080, .0205), (0, .0205)], (.004, -.030, .3500), Z_, "steel", 18)
    turnpart(M, [(.0070, 0), (.0070, .0080), (.0040, .0100), (.0040, .0150), (0, .0150)], (-.020, -.028, .3490), unit(vec(-.3, .3, 1)), "goldb", 16)
    # readout box on the right side
    o, n = np.array(g3(*B.at(.2030, 112, .0)), float), B.out(112)
    r = unit(np.cross(Z_, n))
    box(M, (o + n * .0095 * K, r, n, Z_), (.050 * K, .022 * K, .078 * K), "gun", RT, .0030 * K, 3)
    face(M, S, o + n * .0204 * K + Z_ * .010 * K, r, Z_, .040 * K, .040 * K, "scope", lambda d: (d.paint("glow", d.path([(x * K, (.0085 * math.sin(x * 420) * math.exp(-(x / .011) ** 2) + .0016 * math.sin(x * 1500)) * K) for x in np.linspace(-.017, .017, 70)]) - .00045 * K, 1.0), [d.paint("glow", np.abs(d.x - x * K) - .00012 * K, .22) for x in np.linspace(-.016, .016, 5)], [d.paint("glow", np.abs(d.y - x * K) - .00012 * K, .22) for x in np.linspace(-.016, .016, 5)], d.text("LOCK 73%", 0, .0150 * K, .0034 * K, 0, "glow", .17)), .0006 * K, bone=RT, bev=.0002 * K, step=.012 * K, lip=.0008 * K)
    for i, m in enumerate(("violetl", "greenl", "deadl")):
        turnpart(M, [(.0034, 0), (.0034, .0010), (.0024, .0018), (0, .0022)], tuple((lambda p: (p[0] / K, -p[1] / K, p[2] / K))(o + n * .0206 * K + r * (-.012 + .012 * i) * K - Z_ * .0210 * K)), n, m, 14, wear=False)
    # cables: out of the cap, down the side, into the foot; one spare end lies on the floor
    for k, (u0, u1, mat, w) in enumerate(((-100, -118, "hose", .0050), (-116, -134, "redc", .0036), (-131, -148, "hose", .0044), (150, 166, "hose", .0050))):
        a, e = np.array(B.at(.3300, u0, -.002)), np.array(B.at(.0335, u1, .009))
        n0, n1 = B.out(u0), B.out(u1)
        n0, n1 = np.array((n0[0], -n0[1], n0[2])), np.array((n1[0], -n1[1], n1[2]))
        run(M, [tuple(a), tuple(a + n0 * .020), tuple(a + n0 * .034 + (0, 0, -.045)), tuple((a + e) / 2 + n0 * (.026 + .006 * k)), tuple(e + n1 * .030 + (0, 0, .050)), tuple(e + n1 * .018), tuple(e)], w, mat, 10, .022)
        for p, nn in ((a, n0), (e, n1)):
            turnpart(M, [(w + .0040, -.002), (w + .0040, .0060), (w + .0024, .0080), (w + .0010, .0130), (w + .0002, .0150)], tuple(p), unit(vec(nn[0], -nn[1], nn[2])), "steel", 14)
    P = [(.040, -.066, .0300), (.052, -.092, .0220), (.075, -.115, .0060), (.120, -.105, .0052), (.140, -.050, .0052), (.128, .010, .0052), (.142, .055, .0060)]
    run(M, P, .0046, "hose", 10, .030)
    d = np.array(P[-1]) - np.array(P[-2])
    turnpart(M, [(.0050, -.010), (.0078, -.008), (.0082, .006), (.0095, .008), (.0095, .020), (.0082, .022), (.0082, .012), (0, .012)], P[-1], unit(vec(d[0], -d[1], d[2])), "steel", 18)
    for i in range(5):
        a = 2 * math.pi * i / 5
        t = d / np.linalg.norm(d)
        u = np.array((-t[1], t[0], 0))
        p = np.array(P[-1]) + t * .0120 + (u * math.cos(a) + np.array((0, 0, 1)) * math.sin(a)) * .0042
        run(M, [tuple(p), tuple(p + t * .0075)], .0009, "goldb", 6)
    # plate on the base
    wrap(M, Barrel((0, 0, 0), Z_, .0770), .0220, .0450, -26, 26, "machined", lambda d: (d.text("CORE 7", -.0145 * K, 0, .0070 * K, 0, "decal", .18), d.text("40 KV", .0195 * K, .0035 * K, .0044 * K, 0, "decal", .17), d.text("HELIUM", .0195 * K, -.0042 * K, .0036 * K, 0, "decal", .17), d.bolts(.0030 * K, .0014 * K), d.scuffs(6, (.006 * K, .03 * K))), .0, .0014, .0005, .012, .0014, seed=9)


def build_decoding_core():
    lined("machined", (.58, .59, .61), .30)
    lined("goldb", (.80, .54, .18), .26)

    def gemv(G):
        def fn(N):
            n1, n2 = N.noise(16, 5, .6, dist=.8), N.noise(60, 4, .6)
            flaw = N.math("POWER", N.sub(1, N.math("ABSOLUTE", N.mul(N.sub(N.noise(11, 4, .55, dist=1.3), .5), 2))), 26)
            nx, ny, nz = N.xyz(N.geo.outputs["True Normal"])                                # each facet catches the light its own way
            tilt = N.add(N.add(N.mul(nx, .62), N.mul(nz, .46)), N.mul(ny, -.44))
            em = N.mix(N.step(-.75, .95, tilt), (.018, .002, .070), (.260, .050, .700))
            em = N.mix(N.mul(N.step(.45, .85, n1), .45), em, (.340, .080, .820))            # cloudy light inside
            em = N.mix(N.math("MULTIPLY", flaw, .85, clamp=True), em, (.800, .460, 1.0))     # flaws shine through
            return dict(color=N.mix(n1, (.045, .010, .100), (.160, .050, .300)), metal=.05, rough=N.add(.05, N.mul(n2, .10)), height=N.mul(n2, .0002), emit=em, power=.72, round=.0004)
        return fn
    NATURE["gemv"] = gemv
    NATURE["scope"] = lambda G: lambda N: dict(color=(.012, .010, .016), metal=0.0, rough=.14, height=0.0, emit=N.mix(_Ch(N).glow, (.004, .001, .010), (.62, .25, 1.0)), power=5.0, round=0)
    paints = {"redc": ((.42, .035, .028), (.32, .025, .020)), "black_": ((.030, .031, .034), (.020, .021, .023))}
    R = build_place("Decoding Core", .235, {"decoder_all": lambda M, S: (canister(M, S), gem(M, S), fittings(M, S))}, [(RT, None, (0, 0, 0), (0, 0, .1)), ("crystal", RT, (0, 0, Z0 + .02), (0, 0, Z1 - .02))], res=1700, glass=((.08, .07, .12), .14), use=("machined", "goldb", "gemv", "scope"), paints=paints,
                    lamps_={"violetl": VIOLET, "greenl": (.10, 1.0, .25), "deadl": (.02, .02, .02)}, glow=VIOLET, paint=((.245, .270, .285), (.185, .205, .218)), mark=(.72, .73, .72), accent=((.600, .380, .030), (.480, .290, .022)), wear=.004, dusty=.12, grime=.7)
    R["power"] = {"decoder_all": 2.1}
    return R


if __name__ == "__main__":
    finish(build_decoding_core(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
