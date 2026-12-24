# needs: home
# ============================================================================
#  GUIDANCE CORE  (id: guidance_core)   rocket guidance unit, 50 cm long
#  Turned and milled cylinder with rings of blue light, a gyro turning behind
#  a window in the nose, connector pins at the other end, warning label.
#  Lies in its transport cradle. Bones: root, gyro (spins)
# ============================================================================
ID = "guidance_core"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
R, ZC = .078, .118                                                            # body radius, height of its middle
O = (-.25, 0, ZC)                                                             # connector end; the nose is at x = +.25


def label(d):
    """Printed film round the middle; it reads along the core, so 'down' is +x and 'right' is +y here."""
    k = K
    d.paint("decal", np.abs(d.rim - .0034 * k) - .0005 * k)
    X, Y, h = d.y + .0350 * k, -(d.x + .0230 * k), .0130 * k                        # warning triangle, turned with the text
    q = np.maximum(-Y - h * .5, (np.abs(X) * .866 + Y * .5) - h * .5)
    d.paint("decal", np.abs(q + h * .10) - h * .075, 1.0)
    d.paint("decal", np.maximum(np.abs(X) - h * .075, np.abs(Y - h * .12) - h * .24), 1.0)
    d.paint("decal", np.hypot(X, Y + h * .30) - h * .095, 1.0)
    for words, x, y, tall in (("DANGER", -.0225, .0110, .0118), ("GYRO SPINNING", -.0035, 0, .0070), ("DO NOT OPEN OR DROP", .0100, 0, .0050), ("KEEP LEVEL FOR 90 S", .0205, 0, .0050), ("DIVISION LAUNCH GROUP", .0305, 0, .0036)):
        d.text(words, x * k, y * k, tall * k, 90, "decal", .19 if tall > .006 else .17)
    d.scuffs(6, (.006 * k, .03 * k))


def body(M, S):
    T = lambda prof, m, seg=48, **k: turnpart(M, prof, O, X_, m, seg, **k)
    B = Barrel(O, X_, R)
    # skin from end to end, each run of the profile one turned step
    T([(.046, .012), (.062, .014), (.066, .018), (.066, .040), (.0685, .043), (.0685, .050), (.066, .053)], "machined")
    T([(.066, .052), (.0745, .054), (.0765, .057), (.0765, .066), (.0745, .069), (.0705, .0705)], "machined")
    T([(.0705, .070), (.0705, .078)], "dark", caps=(False, False))
    T([(.0705, .0775), (R, .0795), (R + .0012, .0815), (R + .0012, .150), (R, .152), (.0715, .1535)], "bluesteel")
    T([(.0715, .153), (.0715, .1615)], "bluel", wear=False, caps=(False, False))
    T([(.0715, .161), (R, .1625), (R + .0010, .1645), (R + .0010, .1710), (R, .173), (.0715, .1745)], "machined")
    T([(.0715, .174), (.0715, .1825)], "bluel", wear=False, caps=(False, False))
    T([(.0715, .182), (R, .1835), (R + .0012, .1855), (R + .0012, .300), (R, .302), (.0715, .3035)], "machined")
    T([(.0715, .303), (.0715, .3115)], "bluel", wear=False, caps=(False, False))
    T([(.0715, .311), (R, .3125), (R + .0012, .3145), (R + .0012, .386), (R, .388), (.070, .3895)], "bluesteel")
    T([(.070, .389), (.070, .397)], "dark", caps=(False, False))
    T([(.070, .3965), (.076, .398), (.0775, .400), (.0775, .4115), (.076, .4135), (.0655, .430), (.0640, .434), (.0640, .4405)], "machined", caps=(False, False))
    T([(.0640, .440), (.0610, .4415), (.0610, .4475)], "bluel", wear=False, caps=(False, False))
    T([(.0625, .447), (.0625, .4555), (.0605, .4575), (.0500, .4600), (.0480, .4585), (.0480, .4475)], "machined", caps=(False, False))
    # knurled bands: fine teeth catch the light
    for t0, t1, n, r in ((.0595, .0640, 40, .0768), (.4025, .4095, 44, .0778)):
        for i in range(n):
            u = 360 * i / n
            box(M, (g3(*B.at((t0 + t1) / 2, u, r - R)), X_, np.cross(X_, B.out(u)), B.out(u)), ((t1 - t0) * K, .0056 * K, .0014 * K), "machined", RT, .0005 * K, 1)
    # access panels milled into the blue sections, bolts, engraved numbers
    for u in (-62, 0, 62, 124, 180, 236):
        wrap(M, B, .0865, .1450, u - 25, u + 25, "bluesteel", lambda d, u=u: (d.groove(np.abs(d.rim - .0045 * K), .0006 * K, .0009), d.bolts(.0050 * K, .0019 * K), d.text(("A1", "A2", "A3", "A4", "A5", "A6")[int(u / 62) % 6], 0, .012 * K, .0085 * K, 90, "decal", .17), d.scuffs(8, (.006 * K, .03 * K)), d.scrapes(12, (.006 * K, .02 * K), (.0001 * K, .0003 * K))), .0012, .0016, .0005, .012, .0016, seed=int(u + 300))
    for u in (-90, 0, 90, 180):
        wrap(M, B, .3205, .3800, u - 40, u + 40, "bluesteel", lambda d: (d.groove(np.abs(d.rim - .0045 * K), .0006 * K, .0009), [d.sink(d.box(x * K, 0, .0042 * K, .034 * K, 0, .0021 * K), .0050, .0012) for x in np.linspace(-.036, .036, 9)], [d.paint("cut", d.box(x * K, 0, .0030 * K, .032 * K, 0, .0015 * K), .9) for x in np.linspace(-.036, .036, 9)], d.scuffs(8, (.006 * K, .03 * K))), .0012, .0016, .0005, .012, .0016, seed=int(u + 700))
    # middle: label, serial plate, lifting eyes, six long milled pockets
    wrap(M, B, .192, .294, -31, 31, "label", label, .0012, .0008, .0003, .010, .001, seed=3)
    wrap(M, B, .205, .281, 52, 98, "machined", lambda d: (d.sink(d.box(0, 0, d.w - .010 * K, d.t - .010 * K, 0, .004 * K), .0030, .0014), d.text("GDN CORE  MK IV", -.010 * K, 0, .0062 * K, 90, "decal", .17), d.text("KOUROU ARMS", 0, 0, .0062 * K, 90, "decal", .17), d.text("SN 000218", .010 * K, 0, .0062 * K, 90, "decal", .17), d.bolts(.0032 * K, .0014 * K)), .0012, .0012, .0004, .012, .0014, seed=4)
    for u in (125, 157, 189, 221, 253, 285):
        wrap(M, B, .194, .292, u - 12, u + 12, "machined", lambda d: (d.sink(d.box(0, 0, .0150 * K, .080 * K, 0, .0075 * K), .0065, .0018), d.paint("cut", d.box(0, 0, .0135 * K, .078 * K, 0, .0065 * K), .55, .002 * K), d.scuffs(4, (.006 * K, .02 * K))), .0012, .0014, .0005, .012, .0014, seed=int(u))
    # clamp screws round the joints
    for t, n, r in ((.0465, 16, .0685), (.1677, 12, R + .0010)):
        for i in range(n):
            u = 360 * (i + .5) / n
            turnpart(M, [(.0026, 0), (.0026, .0012), (.0016, .0018), (.0014, .0008), (0, .0008)], B.at(t, u, r - R), B.out(u), "steel", 10)
    # lifting handle in two posts on top
    for t in (.196, .290):
        p = B.at(t, -90, .0006)
        turnpart(M, [(.0090, 0), (.0090, .0030), (.0062, .0045), (.0062, .0130), (.0050, .0140), (0, .0140)], p, B.out(-90), "steel", 20)
    zt = ZC + R
    run(M, [(O[0] + .196, 0, zt + .0110), (O[0] + .196, 0, zt + .0290), (O[0] + .290, 0, zt + .0290), (O[0] + .290, 0, zt + .0110)], .0044, "steel", 12, .010)
    run(M, [(O[0] + .214, 0, zt + .0290), (O[0] + .272, 0, zt + .0290)], .0066, "hose", 14)


def nose(M, S):
    """Window in the nose: the gyro wheel turns in its gimbal behind it."""
    T = lambda prof, m, seg=48, bone=RT, **k: turnpart(M, prof, O, X_, m, seg, bone, **k)
    T([(.0480, .4300), (.0480, .4590)], "dark", caps=(False, False))
    T([(.0480, .4310), (0, .4310)], "dark", caps=(False, False))
    b = "gyro"
    T([(0, .4390), (.0120, .4390), (.0140, .4400), (.0140, .4430), (.0290, .4440), (.0300, .4400), (.0360, .4390), (.0375, .4405), (.0375, .4505), (.0360, .4520), (.0300, .4510), (.0290, .4470), (.0140, .4480), (.0120, .4540), (.0060, .4560), (0, .4560)], "goldb", 48, b)
    for i in range(6):
        a = rad(60 * i)
        d = Z_ * math.sin(a) + BACK * math.cos(a)
        box(M, (np.array(g3(O[0] + .4456, 0, ZC)) + d * .0215 * K, X_, np.cross(X_, d), d), (.0046 * K, .0050 * K, .0170 * K), "goldb", b, .0010 * K, 1)
        turnpart(M, [(.0018, 0), (.0018, .0012), (0, .0014)], tuple(np.array((O[0] + .4518, 0, ZC)) + np.array((d[0], -d[1], d[2])) * .0338), X_, "bluel", 10, b, wear=False)
    n = 24
    for i in range(n):                                                        # domed glass
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for (r0, x0), (r1, x1) in zip(((.0482, .4575), (.040, .4640), (.026, .4690), (.012, .4712)), ((.040, .4640), (.026, .4690), (.012, .4712), (.0008, .4718))):
            q = lambda r, x, a: (O[0] + x, r * math.cos(a), ZC + r * math.sin(a))
            pane(S, [q(r0, x0, a1), q(r0, x0, a0), q(r1, x1, a0), q(r1, x1, a1)])
    # guard: ring of three bars over the glass
    T([(.0500, .4590), (.0535, .4600), (.0545, .4620), (.0545, .4680), (.0530, .4700), (.0500, .4700), (.0490, .4680), (.0490, .4610), (.0500, .4590)], "machined", caps=(False, False))
    for i in range(3):
        a = rad(120 * i + 90)
        p = lambda r, x: (O[0] + x, r * math.cos(a), ZC + r * math.sin(a))
        run(M, [p(.0515, .4680), p(.0460, .4800), p(.0200, .4900), p(.0, .4925)], .0026, "steel", 9, .010)
    T([(0, .4880), (.0060, .4885), (.0070, .4910), (.0070, .4960), (.0055, .4985), (0, .4995)], "steel", 18)


def socket(M, S):
    """Connector end: shell with bayonet lugs, gold pins, keyway, status diodes."""
    ax = -X_
    c = (O[0] + .014, 0, ZC)
    T = lambda prof, m, seg=48, **k: turnpart(M, prof, c, ax, m, seg, **k)
    T([(.0610, -.0010), (.0610, .0016), (.0580, .0024), (.0410, .0024)], "machined", caps=(False, False))
    T([(.0410, .0010), (.0410, .0130), (.0400, .0140), (.0380, .0140), (.0370, .0130), (.0370, .0010)], "steel", caps=(False, False))
    T([(.0370, .0020), (0, .0020)], "black_", caps=(False, False))
    for i in range(3):
        a = rad(120 * i + 30)
        box(M, (g3(c[0] - .0085, .0424 * math.cos(a), ZC + .0424 * math.sin(a)), X_, vec(0, math.sin(a), math.cos(a)), vec(0, -math.cos(a), math.sin(a))), (.0050 * K, .0080 * K, .0036 * K), "steel", RT, .0008 * K, 2)
    k = 0
    for r, n, off in ((0, 1, 0), (.0105, 6, 0), (.0205, 12, 15), (.0300, 18, 5)):
        for i in range(n):
            a = rad(360 * i / n + off)
            k += 1
            if r > .029 and abs(math.degrees(a) - 95) < 8:
                continue                                                      # keyway
            p = (c[0] - .0018, r * math.cos(a), ZC + r * math.sin(a))
            turnpart(M, [(.0027, 0), (.0027, .0006), (.0013, .0010), (.0013, .0082), (.0007, .0098), (0, .0100)], p, ax, "goldb", 10)
    box(M, (g3(c[0] - .0050, 0, ZC + .0340), X_, vec(0, 1, 0), Z_), (.0090 * K, .0052 * K, .0060 * K), "black_", RT, .0008 * K, 1)
    for i, m in enumerate(("bluel", "bluel", "amberl", "deadl")):
        a = rad(-60 - 20 * i)
        turnpart(M, [(.0026, 0), (.0026, .0008), (.0018, .0014), (0, .0018)], (c[0] - .0022, .0500 * math.cos(a), ZC + .0500 * math.sin(a)), ax, m, 14, wear=False)
    # dust cap that belongs on it, hanging from its chain
    p = np.array((c[0] - .004, .048, ZC - .030))
    q = np.array((-.315, .085, .010))
    chain(M, sag(tuple(p), tuple(q + (.012, -.010, .004)), .020, 12), .0072, .0009, "steel")
    turnpart(M, [(.0, -.0060), (.0430, -.0060), (.0445, -.0045), (.0445, .0060), (.0430, .0070), (.0405, .0070), (.0400, -.0030), (0, -.0030)], tuple(q - (.010, -.004, 0) + (0, 0, -.003)), unit(vec(.03, .05, 1)), "black_", 40)


def cradle(M, S):
    """Steel saddles lined with rubber, tied by two tubes; strap over the back one."""
    for x in (-.145, .110):
        P = [(-.105, .006), (-.098, 0), (-.060, 0), (-.052, .010), (.052, .010), (.060, 0), (.098, 0), (.105, .006)]
        arc = [(.0835 * math.cos(a), ZC + .0835 * math.sin(a)) for a in np.linspace(rad(-22), rad(-158), 22)]
        prism(M, P + [(.098, .070), (.0890, ZC - .020)] + arc + [(-.0890, ZC - .020), (-.098, .070)], MUZZLE, Z_, .018, (x - .009, 0, 0), "yellow_", .0014, 2)
        for i in range(21):
            a0, a1 = np.linspace(rad(-24), rad(-156), 22)[i:i + 2]
            am = (a0 + a1) / 2
            box(M, (g3(x, .0815 * math.cos(am), ZC + .0815 * math.sin(am)), X_, vec(0, math.sin(am), math.cos(am)), vec(0, -math.cos(am), math.sin(am))), (.024 * K, .0091 * K, .0045 * K), "hose", RT, .0008 * K, 1)
        for s in (-1, 1):
            cube(M, x, s * .080, .003, .040, .036, .006, "gun", .0014, 2)
            bolts_on(M, [(x + e * .0135, s * .080, .006) for e in (-1, 1)], Z_, .0046, .0036)
            pan(M, S, x, 0, .030, .055, .020, "yellow_", lambda d: (hazard(d, d.rim * 0 - 1, .016), flake(d, .4, .02, "trim", streaks=0)), .0006, "right" if s > 0 else "left", bev=.0002, step=.03, off=.009)
    for s in (-1, 1):
        run(M, [(-.150, s * .086, .026), (.115, s * .086, .026)], .0062, "gun", 14)
    x = .110                                                                  # strap
    turnpart(M, [(R + .0016, -.0090), (R + .0042, -.0088), (R + .0042, .0088), (R + .0016, .0090)], (x, 0, ZC), X_, "webbing_", 64, caps=(False, False))
    cube(M, x, .022, ZC + R + .0040, .026, .034, .0050, "steel", .0010, 2, pitch=-15)


def build_guidance_core():
    lined("machined", (.60, .61, .63), .30)
    lined("goldb", (.80, .54, .18), .26)
    lined("bluesteel", (.115, .150, .205), .36)
    NATURE["label"] = lambda G: lambda N: dict(color=N.mix(N.mul(_Ch(N).decal, N.step(.30, .42, N.noise(40, 5, .6))), N.mix(N.noise(9, 4, .6), (.640, .390, .024), (.520, .300, .018)), (.020, .020, .022)), metal=0.0, rough=N.add(.34, N.mul(N.noise(26, 4), .22)), height=N.mul(N.noise(60, 3), .0001), round=.0004)
    paints = {"yellow_": ((.60, .37, .030), (.48, .28, .022)), "black_": ((.030, .031, .034), (.020, .021, .023)), "webbing_": ((.075, .078, .085), (.052, .054, .060))}
    R = build_place("Guidance Core", .285, {"core_all": lambda M, S: (body(M, S), nose(M, S), socket(M, S), cradle(M, S))}, [(RT, None, (0, 0, 0), (0, 0, .1)), ("gyro", RT, (O[0] + .4450, 0, ZC), (O[0] + .49, 0, ZC))], res=1700, glass=((.10, .16, .22), .20), use=("machined", "bluesteel", "goldb", "label"), paints=paints,
                    lamps_={"bluel": (.06, .38, 1.0), "amberl": (1.0, .45, .06), "deadl": (.02, .02, .02)}, glow=(.06, .38, 1.0), mark=(.62, .64, .66), accent=((.62, .38, .03), (.50, .29, .02)), wear=.003, dusty=.10, grime=.6)
    R["power"] = {"core_all": 2.0}
    return R


if __name__ == "__main__":
    finish(build_guidance_core(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
