# needs: home
# ============================================================================
#  UPLINK TERMINAL  (id: uplink_terminal)   1 m tall field set on a tripod
#  Sealed radio box with a fold-out screen, keys, a small dish on a mast, a
#  hot-swap battery on the leg brace and a progress bar that glows on the front.
#  Bones: root, screen (folds), turn, tilt (dish)
# ============================================================================
ID = "uplink_terminal"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BW, BD, BH, ZB = .400, .270, .120, .500                                         # box: across, deep, high, its underside
ZT = ZB + BH
LL, LT, OPEN = .262, .026, 109                                                 # screen lid
MX, MF, MZ = .262, -.085, .850                                                 # dish pivot


def tripod(M, S):
    turnpart(M, [(0, .430), (.026, .430), (.030, .434), (.030, .446), (.044, .452), (.050, .458), (.050, .482), (.044, .488), (.030, .490), (.030, .4965), (.075, .4975), (.078, .5005)], (0, 0, 0), Z_, "gun", 28)
    turnpart(M, [(.014, .210), (.016, .212), (.016, .432)], (0, 0, 0), Z_, "steel", 16)
    for az in (-62, 62, 180):
        dx, df = math.sin(rad(az)), math.cos(rad(az))
        hip, foot = np.array((dx * .046, df * .046, .468)), np.array((dx * .335, df * .335, .012))
        a = foot - hip
        L_ = np.linalg.norm(a)
        a /= L_
        ax, side = vec(a[0], -a[1], a[2]), unit(np.cross(vec(dx, -df, 0), Z_))
        p = lambda t, s=0.0: tuple(hip + a * t + np.array((side[0], -side[1], side[2])) * s)
        for s in (-1, 1):                                                     # twin upper tubes, one sliding tube between
            run(M, [p(.012, s * .0165), p(L_ * .56, s * .0165)], .0078, "enamel", 12)
        run(M, [p(L_ * .42), p(L_ * .955)], .0088, "steel", 12)
        up = np.cross(side, ax)
        for t, w, h in ((.018, .056, .034), (L_ * .30, .052, .020), (L_ * .56, .058, .038)):
            box(M, (g3(*p(t)), side, up, ax), (w * K, .026 * K, h * K), "gun", RT, .0040 * K, 2)
        turnpart(M, [(0, -.034), (.0080, -.034), (.0080, .034), (0, .034)], p(.006), side, "steel", 14)
        # clamp lever, spreader, spiked foot with rubber boot
        q = p(L_ * .56)
        turnpart(M, [(.0055, .012), (.0055, .026), (.0095, .027), (.0095, .034), (0, .035)], q, up if up @ vec(dx, -df, 0) > 0 else -up, "steel", 14)
        c = np.array(q) + np.array((dx, df, 0)) * .028 + np.array((0, 0, .012))
        run(M, [tuple(c), tuple(c + a * -.050 + np.array((dx, df, 0)) * .004)], lambda k: .0050 - .0012 * k, "yellow_", 8)
        run(M, [(dx * .018, df * .018, .236), p(L_ * .50)], .0050, "gun", 8)
        turnpart(M, [(.0110, -.045), (.0135, -.042), (.0165, -.012), (.0150, -.004), (.0060, -.002), (.0015, .020)], p(L_ * .985), ax, "hose", 16)
        turnpart(M, [(.0060, -.003), (.0045, .004), (.0008, .026)], p(L_ * .985), ax, "steel", 10)
    turnpart(M, [(.018, .226), (.024, .228), (.024, .246), (.018, .248)], (0, 0, 0), Z_, "gun", 18, caps=(False, False))
    # battery slung under the head: case, handle, lead up to the box
    cube(M, 0, 0, .148, .118, .076, .118, "yellow_", .008, 3)
    cube(M, 0, 0, .092, .124, .082, .014, "hose", .004, 2)
    cube(M, 0, 0, .204, .124, .082, .014, "hose", .004, 2)
    pan(M, S, 0, .0375, .150, .098, .074, "gun", lambda d: (d.text("24 V", 0, .015 * K, .017 * K, 0, "decal", .18), d.text("KEEP DRY", 0, -.012 * K, .0085 * K, 0, "decal", .17), d.bolts(.006 * K, .003 * K), d.scuffs(6, (.01 * K, .05 * K))), .002, bev=.0008, step=.05, lip=.002)
    run(M, [(.045, 0, .206), (.075, .010, .235), (.095, -.020, .36), (.110, -.045, .46), (.110, -.050, .503)], .0052, "hose", 8, .04)
    turnpart(M, [(.0100, 0), (.0100, .010), (.0070, .014), (.0060, .020)], (.110, -.050, .5005), -Z_, "steel", 14)


def console(M, S):
    zc = ZB + BH / 2
    cube(M, 0, 0, zc, BW - .010, BD - .010, BH, "enamel", .012, 4)
    # rubber corners, carrying handle, feet of the head plate
    for a in (-1, 1):
        for b in (-1, 1):
            cube(M, a * (BW / 2 - .012), b * (BD / 2 - .012), zc, .032, .032, BH + .005, "hose", .010, 3)
            for z in (-.045, .045):
                bolts_on(M, [(a * (BW / 2 - .014), b * (BD / 2 + .003), zc + z)], MUZZLE * b, .0045, .0025)
    cube(M, 0, 0, ZB - .002, .17, .15, .010, "gun", .003, 2)
    run(M, [(-.075, BD / 2 - .004, ZB + .018), (-.070, BD / 2 + .036, ZB + .012), (.070, BD / 2 + .036, ZB + .012), (.075, BD / 2 - .004, ZB + .018)], .0068, "hose", 12, .018)
    for s in (-1, 1):
        cube(M, s * .076, BD / 2, ZB + .019, .026, .012, .022, "gun", .003, 2)
    # front panel: the progress bar, ten cells, seven lit
    f = BD / 2 - .005

    def panel(d):
        d.groove(np.abs(d.rim - .0045 * K), .0010 * K, .0012)
        d.sink(d.box(0, .012 * K, .264 * K, .030 * K, 0, .005 * K), .0040, .001)
        d.paint("cut", d.box(0, .012 * K, .260 * K, .026 * K, 0, .004 * K), .9)
        d.text("UPLINK", -.103 * K, -.0205 * K, .0105 * K, 0, "decal", .18)
        d.text("73%", .114 * K, -.0205 * K, .0105 * K, 0, "decal", .18)
        d.text("HOLD UNTIL FULL", .005 * K, -.0205 * K, .0070 * K, 0, "decal", .17)
        d.bolts(.0060 * K, .0026 * K), d.scuffs(9, (.01 * K, .06 * K)), d.scrapes(18, (.01 * K, .05 * K), (.0002 * K, .0007 * K))
    pan(M, S, 0, f, zc + .013, .300, .074, "blue", panel, .003, cut=.008, bev=.0008, step=.05, lip=.002)
    for i in range(10):
        cube(M, (i - 4.5) * .0256, f + .0036, zc + .025, .0216, .0060, .0200, "cyanl" if i < 7 else "amberl" if i == 7 else "deadl", .0016, 2)
    # keys on the deck, trackball, two knobs
    zt = ZT + .0002
    pan(M, S, -.020, .030, ZT - .0010, .312, .142, "gun", lambda d: (d.groove(np.abs(d.rim - .004 * K), .0008 * K, .001), d.sink(d.box(-.030 * K, 0, .240 * K, .122 * K, 0, .004 * K), .0032, .001), d.scuffs(8, (.01 * K, .05 * K))), .0025, "up", bev=.0008, step=.05, lip=.002)
    for r in range(5):
        x, w = -.166, .0168
        n = (13, 13, 12, 12, 7)[r]
        ws = [w] * n if r < 4 else [w * 1.3, w * 1.3, w * 5.4, w * 1.3, w * 1.3, w, w]
        x += (0, .004, .008, .012, .0)[r]
        for i, kw in enumerate(ws):
            if x + kw > .068:
                break
            cube(M, x + kw / 2, .030 - .046 + r * .0232, zt + .0022, kw - .0030, .0190, .0054, "yellow_" if (r, i) == (0, 0) else "keys", .0013, 1, taper=(.88, .88))
            x += kw
    turnpart(M, [(.0220, 0), (.0225, .0020), (.0175, .0030), (.0165, .0010)], (.1050, .058, zt), Z_, "steel", 24, caps=(False, False))
    turnpart(M, [(.0160, .0010), (.0155, .0050), (.0120, .0095), (.0065, .0125), (0, .0135)], (.1050, .058, zt), Z_, "red_", 22)
    for x in (.090, .120):
        turnpart(M, [(.0105, 0), (.0110, .0010), (.0100, .0110), (.0090, .0125), (0, .0125)], (x, .000, zt), Z_, "hose", 18)
        cube(M, x, .005, zt + .0128, .0016, .009, .0010, "white_", .0003)
    # cooling fins left, sockets right, rating plate behind
    for i in range(11):
        cube(M, -BW / 2 - .0050, (i - 5) * .0175, zc, .022, .0052, .088, "gun", .0014, 1)
    for i, (y, z, r) in enumerate(((.070, .012, .0105), (.036, .012, .0105), (.070, -.024, .0085), (.036, -.024, .0085), (-.012, -.008, .0135))):
        turnpart(M, [(r + .003, 0), (r + .003, .004), (r, .005), (r, .012), (r - .002, .013), (r - .0025, .003), (0, .003)], (BW / 2 - .006, y, zc + z), X_, "steel", 16)
    pan(M, S, 0, -BD / 2 + .005, zc, .300, .080, "blue", lambda d: (d.text("FIELD UPLINK MK 4", 0, .018 * K, .0145 * K, 0, "decal", .18), d.text("DIVISION SIGNALS", 0, -.004 * K, .0095 * K, 0, "decal", .17), hazard(d, np.abs(d.y + d.t / 2 - .011 * K) - .0055 * K, .024), d.bolts(.006 * K, .0026 * K), d.scuffs(9, (.01 * K, .08 * K))), .003, "back", bev=.0008, step=.05, lip=.002)


def lid(M, S):
    b, t = "screen", rad(OPEN)
    hz, hf = ZT + .008, -BD / 2 + .022
    L = basis((0, hf + math.cos(t) * LL / 2, hz + math.sin(t) * LL / 2), (1, 0, 0), (0, math.cos(t), math.sin(t)))
    w = BW - .018
    folded(M, L, w, LL, .016, [(.016, -.0010), (.004, -.0010), (.001, .0010), (0, .0040), (0, LT - .006), (.002, LT - .002), (.006, LT)], "enamel", b, floor=("first", "last"), n=4)
    for a in (-1, 1):
        for c in (-1, 1):
            box(M, (g3(*L(a * (w / 2 - .010), c * (LL / 2 - .010), LT / 2 - .0010)), L.X, L.F, L.Z), (.030 * K, .030 * K, (LT + .006) * K), "hose", b, .0080 * K, 3)
    # inner bezel, the screen itself, hood over it
    face(M, S, g3(*L(0, 0, -.0010)), X_, L.F, (w - .044) * K, (LL - .030) * K, "gun", lambda d: (d.sink(d.box(0, .006 * K, d.w - .030 * K, d.t - .034 * K, 0, .004 * K), .0030, .0012), d.text("DIVISION SIGNALS", 0, -d.t / 2 + .0085 * K, .0062 * K, 0, "decal", .17), d.scuffs(8, (.01 * K, .05 * K))), .0020 * K, bone=b, bev=.0006 * K, step=.04 * K, lip=.002 * K)
    face(M, S, g3(*L(0, .006, -.0026)), X_, L.F, (w - .082) * K, (LL - .070) * K, "screen", screen_, .0012 * K, bone=b, bev=.0004 * K, step=.04 * K, lip=.002 * K)
    n = -L.Z
    for a, sx, sy, c in ((0, w - .040, .005, LL / 2 - .014), (-1, .005, LL - .060, 0), (1, .005, LL - .060, 0)):
        o = g3(*L(a * (w / 2 - .022), c if a == 0 else .012, 0))
        box(M, (o + n * .014 * K, L.X, L.F, n), (sx * K, sy * K, .028 * K), "gun", b, .0014 * K, 2, taper=(1, 1))
    # hinges with friction barrels, back stay, stencil on the back
    for s in (-1, 1):
        for k, (m, bb) in enumerate((("steel", RT), ("gun", b), ("steel", RT))):
            turnpart(M, [(0, -.0098), (.0070, -.0098), (.0078, -.0088), (.0078, .0088), (.0070, .0098), (0, .0098)], (s * .125 + (k - 1) * .0205, hf, hz), X_, m, 14, bb)
        cube(M, s * .125, hf - .001, ZT + .002, .062, .018, .008, "steel", .0015)
    face(M, S, g3(*L(0, .010, LT)), -X_, L.F, .250 * K, .150 * K, "enamel", lambda d: (d.groove(np.abs(d.rim - .006 * K), .0012 * K, .0014), [d.raise_(d.box(0, (-.030 + .020 * i) * K, .200 * K, .008 * K, 0, .004 * K), .003, .003) for i in range(3)], d.text("7", -.090 * K, .046 * K, .030 * K, 0, "decal", .2), d.text("PROPERTY OF THE DIVISION", .020 * K, .046 * K, .0070 * K, 0, "decal", .17), d.scuffs(12, (.01 * K, .09 * K)), d.scrapes(24, (.01 * K, .06 * K), (.0002 * K, .0008 * K))), .0022 * K, bone=b, bev=.0008 * K, step=.05 * K, lip=.003 * K)


def screen_(d):
    W, H = d.w, d.t
    g = np.random.default_rng(6).uniform
    d.text("UPLINK 73%", -W * .5 + .066 * K, H * .385, .0150 * K, 0, "decal", .16)
    d.text("LINK STEADY", W * .5 - .042 * K, H * .385, .0070 * K, 0, "glow", .16)
    # the bar
    y, w, h = H * .165, W * .92, H * .175
    d.paint("glow", np.abs(d.box(0, y, w, h, 0, .003 * K)) - .0006 * K, 1.0, .0006)
    m = 26
    for i in range(m):
        x = -w / 2 + .004 * K + (w - .008 * K) * (i + .5) / m
        d.paint("glow", d.box(x, y, (w - .008 * K) / m * .76, h - .0075 * K, 0, .0008 * K), 1.0 if i < m * .73 else .10, .0006)
    x = -w / 2 + .004 * K + (w - .008 * K) * .73
    d.paint("accent", d.path([(x - .0030 * K, y - h / 2 - .0065 * K), (x, y - h / 2 - .0020 * K), (x + .0030 * K, y - h / 2 - .0065 * K)]) - .0007 * K, 1.0, .0006)
    d.text("TIME LEFT 01:42", -W * .5 + .044 * K, y - h / 2 - .0085 * K, .0062 * K, 0, "accent", .16)
    # signal trace and log lines
    X = np.linspace(-W * .46, -W * .04, 130)
    tr = [(q, -H * .27 + H * .10 * math.sin(q / K * 520) * math.exp(-((q / K + .070) / .030) ** 2) + g(-1, 1) * H * .012) for q in X]
    for k in np.linspace(-.42, -.12, 5):
        d.paint("glow", np.maximum(np.abs(d.y - H * k) - .00018 * K, np.abs(d.x + W * .25) - W * .21), .22, .0005)
    d.paint("glow", d.path(tr) - .00055 * K, .95, .0006)
    for i, s in enumerate(("DISH LOCKED 214.5", "KEY ACCEPTED", "SENDING 412 OF 564", "WATCHER 4 PASSING", "DO NOT CLOSE LID")):
        d.text(s, W * .24, H * (-.115 - .078 * i), .0058 * K, 0, "accent" if i == 3 else "glow", .16, .95)


def dish(M, S):
    # bracket and mast on the right side of the box
    for z in (ZB + .028, ZB + .092):
        cube(M, BW / 2 + .034, MF, z, .080, .034, .014, "gun", .003, 2)
    turnpart(M, [(.0150, ZB + .010), (.0160, ZB + .012), (.0160, .700), (.0145, .702)], (MX, MF, 0), Z_, "enamel", 18)
    turnpart(M, [(.0115, .690), (.0115, .800)], (MX, MF, 0), Z_, "steel", 16)
    turnpart(M, [(.0160, .690), (.0215, .692), (.0215, .712), (.0180, .716), (.0115, .717)], (MX, MF, 0), Z_, "gun", 18, caps=(False, False))
    run(M, [(MX + .020, MF, .702), (MX + .044, MF + .006, .704)], .0040, "yellow_", 8)
    b = "turn"
    turnpart(M, [(.0140, .795), (.0250, .797), (.0250, .814), (.0200, .818), (0, .818)], (MX, MF, 0), Z_, "gun", 20, b)
    yaw, el = rad(26), rad(38)                                                # looks out to the right and up
    h = np.array((math.sin(yaw), math.cos(yaw), 0))
    r = np.array((math.cos(yaw), -math.sin(yaw), 0))
    d = h * math.cos(el) + np.array((0, 0, math.sin(el)))
    u = np.array((0, 0, 1)) * math.cos(el) - h * math.sin(el)
    vv = lambda a: vec(a[0], -a[1], a[2])
    o = np.array((MX, MF, MZ))
    for s in (-1, 1):
        box(M, (g3(*(o + r * s * .022 - np.array((0, 0, .017)))), vv(r), vv(h), Z_), (.006 * K, .030 * K, .050 * K), "gun", b, .0020 * K, 2)
    b = "tilt"
    turnpart(M, [(0, -.031), (.0085, -.031), (.0095, -.029), (.0095, .029), (.0085, .031), (0, .031)], tuple(o), vv(r), "steel", 16, b)
    box(M, (g3(*(o + d * .012)), vv(r), vv(u), vv(d)), (.036 * K, .034 * K, .034 * K), "gun", b, .0040 * K, 2)
    R, F_ = .125, .105                                                        # rim radius, focal length
    c = o + d * .030
    prof = [(q, q * q / (4 * F_)) for q in np.linspace(0, R, 9)]
    back = [(q, z - .0030) for q, z in prof][::-1]
    turnpart(M, back[:-1] + [(.0, -.0030)], tuple(c), vv(d), "enamel", 40, b, caps=(False, False))
    zr = prof[-1][1]
    turnpart(M, prof[::-1], tuple(c), vv(d), "white_", 40, b, caps=(False, False), drawn=True)
    turnpart(M, [(R - .0006, zr - .0036), (R + .0030, zr - .0030), (R + .0036, zr), (R + .0022, zr + .0022), (R - .0020, zr + .0006)], tuple(c), vv(d), "gun", 40, b, caps=(False, False))
    for i in range(6):                                                        # ribs behind
        a = rad(60 * i + 30)
        e = r * math.cos(a) + u * math.sin(a)
        run(M, [tuple(c + e * q + d * (q * q / (4 * F_) - .0062)) for q in (.016, .050, .085, .116)], .0036, "gun", 6, 0, b)
    for i in range(3):                                                        # struts and the feed horn
        a = rad(120 * i + 90)
        e = r * math.cos(a) + u * math.sin(a)
        run(M, [tuple(c + e * .104 + d * (.104 ** 2 / (4 * F_) + .001)), tuple(c + e * .012 + d * (F_ + .004))], .0021, "steel", 7, 0, b)
    turnpart(M, [(.0075, -.020), (.0140, -.016), (.0140, -.004), (.0110, .002), (.0110, .016), (.0070, .021), (0, .021)], tuple(c + d * F_), vv(d), "gun", 20, b)
    turnpart(M, [(.0110, .0155), (.0118, .0160), (.0118, .0190), (.0090, .0215)], tuple(c + d * F_), vv(d), "cyanl", 18, b, wear=False, caps=(False, False))
    # signal lead from the dish to the socket
    run(M, [tuple(o - d * .008), tuple(o - d * .035 - np.array((0, 0, .02))), (MX + .040, MF - .030, .780), (MX + .055, MF - .005, .640), (BW / 2 + .060, -.012, ZB + .052), (BW / 2 + .004, -.012, ZB + .052)], .0040, "hose", 8, .03)


def build_uplink_terminal():
    paints = {"yellow_": ((.62, .37, .025), (.50, .285, .020)), "red_": ((.42, .035, .028), (.32, .025, .020)), "white_": ((.58, .585, .56), (.47, .475, .455)), "keys": ((.050, .053, .058), (.034, .036, .040))}
    R = build_place("Uplink Terminal", .58, {"uplink_all": lambda M, S: (tripod(M, S), console(M, S), lid(M, S), dish(M, S))},
                    [(RT, None, (0, 0, 0), (0, 0, .2)), ("screen", RT, (0, -BD / 2 + .022, ZT + .008), (0, -BD / 2 - .05, ZT + .20)), ("turn", RT, (MX, MF, .800), (MX, MF, MZ - .005)), ("tilt", "turn", (MX, MF, MZ), (MX + .05, MF + .09, MZ + .08))],
                    res=1700, use=("screen",), paints=paints, lamps_={"cyanl": (.06, .72, 1.0), "amberl": (1.0, .42, .06), "deadl": (.02, .024, .028)}, paint=((.215, .235, .190), (.155, .172, .138)), second=((.075, .085, .092), (.050, .058, .064)),
                    mark=(.66, .67, .62), accent=((.620, .370, .025), (.500, .285, .020)), wear=.004, dusty=.16, grime=.7)
    R["power"] = {"uplink_all": 1.6}
    return R


if __name__ == "__main__":
    finish(build_uplink_terminal(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
