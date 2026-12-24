# ============================================================================
#  ABANDONED MINING DRILL  (id: drill_rig)   Erebus III, 8 m long
#  A tracked tunnel borer that stopped one day and was never fetched: stepped
#  drill head with carbide picks, cab with its windows out, one engine door
#  hanging open, paint going to rust, dust drifted up to the axles.
#  Bones: root, boom (lifts the drill), drill (turns), door (cab), hatch, fan
# ============================================================================
# needs: cyber
# needs: stone
# needs: cars
ID = "drill_rig"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
O_, TILT = np.array((0, 1.05, 1.66)), rad(-5)
AX = np.array((0, math.cos(TILT), math.sin(TILT)))
UPD = np.array((0, -math.sin(TILT), math.cos(TILT)))


def dq(s, a=0, r=0):
    """Point on the drill: s along its axis, a round it, r out from it."""
    return tuple(O_ + AX * s + (np.array((1.0, 0, 0)) * math.sin(a) + UPD * math.cos(a)) * r)


def vec3(v):
    return unit(vec(v[0], -v[1], v[2]))


def cone(s):
    """Radius of the head along its length: three steps and a pilot bit."""
    return float(np.interp(s, [.80, .90, 1.52, 1.60, 2.12, 2.20, 2.62, 2.68, 3.02], [1.02, 1.04, .84, .66, .50, .35, .22, .13, .05]))


def drill(M, S):
    ax = vec3(AX)
    prof = [(.55, .62), (.98, .66), (1.06, .72), (1.06, .84)] + [(cone(s), s) for s in (.90, 1.1, 1.3, 1.50, 1.56, 1.61, 1.8, 2.0, 2.10, 2.16, 2.21, 2.4, 2.60, 2.65, 2.70, 2.9, 3.0)] + [(0, 3.03)]
    turnpart(M, prof, tuple(O_), ax, "gun", 48, "drill", caps=(False, False))
    for i in range(24):                                                       # bolts of the back plate, scoops round its rim
        a = rad(15 * i)
        turnpart(M, [(.030, 0), (.030, .022), (.018, .026), (0, .026)], dq(.665 - .026, a, .82), -ax, "steel", 6, "drill", caps=(False, False))
    for i in range(12):
        a = rad(30 * i + 8)
        e, t = np.array(dq(0, a, 1)) - O_, np.array(dq(0, a + math.pi / 2, 1)) - O_
        c = np.array(dq(.76, a, 1.10))
        box(M, (g3(*c), ax, vec3(t), vec3(e)), (.20 * K, .13 * K, .13 * K), "steel", "drill", .018 * K, 2)
    n = 66
    for k in range(3):                                                        # three blades winding to the tip
        a0 = rad(120 * k)
        S_ = np.linspace(.84, 2.74, n)
        ang = lambda s, a0=a0: a0 + 2 * math.pi * 1.45 * ((s - .84) / 1.9) ** 1.12
        R = []
        for s in S_:
            h = .175 - .055 * (s - .84)
            w = .060 - .012 * (s - .84)
            rr = cone(s)
            R.append([g3(*dq(s + b, ang(s), rr + a)) for a, b in ((-.06, -w * 1.9), (h * .30, -w * 1.0), (h * .97, -w * .42), (h, w * .30), (h * .55, w * .46), (-.06, w * .62))])
        grid_tube(M, R, "steel", "drill")
        for s in np.concatenate([np.arange(.90, 1.55, .068), np.arange(1.58, 2.15, .075), np.arange(2.20, 2.72, .085)]):   # carbide picks, leaning into the cut
            a, h = ang(s) + .02, .175 - .055 * (s - .84)
            p = np.array(dq(s, a, cone(s) + h * .82))
            e, t = np.array(dq(0, a, 1)) - O_, np.array(dq(0, a + math.pi / 2, 1)) - O_
            d = e * .62 + AX * .42 + t * .66
            d /= np.linalg.norm(d)
            q = 1.0 if s < 2 else .75
            turnpart(M, [(0, -.05 * q), (.052 * q, -.05 * q), (.056 * q, .02 * q), (.050 * q, .055 * q), (.036 * q, .07 * q), (.033 * q, .10 * q), (.022 * q, .135 * q), (.006 * q, .175 * q), (0, .178 * q)], tuple(p), vec3(d), "rusty" if (int(s * 100) + k) % 4 == 0 else "steel", 10, "drill", caps=(False, False))
    for k in range(3):                                                        # pilot bit
        a = rad(120 * k + 20)
        horn(M, [(0, g3(*dq(2.62, a, .15)), .030 * K, .06 * K, .06 * K), (.6, g3(*dq(2.88, a + .5, .11)), .026 * K, .05 * K, .05 * K), (1, g3(*dq(3.08, a + .9, .015)), .008 * K, .015 * K, .015 * K)], "steel", "drill", 10, 8)
    # gearbox and motor behind it
    turnpart(M, [(0, -.62), (.40, -.62), (.44, -.58), (.44, -.30), (.62, -.24), (.70, -.18), (.70, .30), (.78, .36), (.78, .50), (.60, .56), (.60, .64)], tuple(O_), ax, "yellow_", 40, "boom", caps=(False, False))
    for i in range(20):
        a = rad(18 * i)
        e, t = np.array(dq(0, a, 1)) - O_, np.array(dq(0, a + math.pi / 2, 1)) - O_
        box(M, (g3(*dq(.06, a, .71)), ax, vec3(t), vec3(e)), (.44 * K, .024 * K, .07 * K), "yellow_", "boom", .005 * K, 1)
        turnpart(M, [(.024, 0), (.024, .02), (0, .024)], dq(.50, a, .69), ax, "steel", 6, "boom", caps=(False, False))
    for s in (-1, 1):                                                         # yoke, rams
        prism(M, [(.0, -.36), (1.45, -.26), (1.62, .02), (1.45, .30), (.0, .34)], MUZZLE, Z_, .12, (s * .90 + .06, -.35, 1.60), "yellow_", .02, 2, "boom")
        turnpart(M, [(0, -.10), (.11, -.10), (.12, -.08), (.12, .08), (.11, .10), (0, .10)], (s * .92, -.22, 1.60), X_, "steel", 20, "boom", caps=(False, False))
        turnpart(M, [(0, -.12), (.10, -.12), (.11, -.10), (.11, .10), (.10, .12), (0, .12)], dq(.15, s * math.pi / 2, .88), X_, "steel", 20, "boom", caps=(False, False))
        a, b = np.array((s * 1.12, -.55, 1.72)), np.array(dq(.34, s * 1.05, .92))
        d = (b - a) / np.linalg.norm(b - a)
        m = a + d * np.linalg.norm(b - a) * .56
        run(M, [tuple(a), tuple(m)], .085, "blue", 18, bone="boom")
        run(M, [tuple(m - d * .05), tuple(m + d * .02)], .098, "steel", 18, bone="boom")
        run(M, [tuple(m), tuple(b)], .046, "steel", 14, bone="boom")
        for p in (a, b):
            turnpart(M, [(0, -.09), (.09, -.09), (.10, -.07), (.10, .07), (.09, .09), (0, .09)], tuple(p), X_, "gun", 16, "boom", caps=(False, False))
    g = np.random.default_rng(4)
    for i in range(6):                                                        # hoses, one torn off
        a = rad(-62 + 24 * i)
        p = np.array(dq(-.46, a, .44))
        e = np.array((-.5 + .20 * i, -.62, 1.98))
        if i == 4:
            run(M, [tuple(p), tuple(p + (.1, -.05, .28)), tuple(p + (.32, .15, .10)), tuple(p + (.42, .42, -.75))], .030, "hose", 10, .12)
        else:
            m = (p + e) / 2 + (0, 0, .30 + .10 * g.uniform())
            run(M, [tuple(p), tuple(p + (0, .0, .16)), tuple(m), tuple(e + (0, .05, .1)), tuple(e)], .030, "hose", 10, .15)
        flange(M, tuple(p), vec3(np.array(dq(0, a, 1)) - O_), .034, "steel", .05, 0, "boom", seg=12)


def body(M, S):
    cube(M, 0, -1.05, 1.02, 1.95, 4.7, .82, "gun", .03, 1)
    for s in (-1, 1):
        crawler(M, s * 1.42, -3.62, 1.50, 1.30, .62, .25, ("rusty", "gun", "steel"), 5, out=s, missing=(38, 39) if s > 0 else ())
        # fender: long plate with rolled ends, front corner bent up on the left
        P = [(-3.92, 1.14), (-3.74, 1.42), (-3.50, 1.50), (-1.6, 1.50), (.3, 1.50), (1.18, 1.50), (1.52, 1.40 if s > 0 else 1.62), (1.78, 1.12 if s > 0 else 1.80)]
        grid_tube(M, rings_along([g3(s * 1.42, f, z) for f, z in P], lambda i: [(-.40 * K, -.018 * K), (.40 * K, -.018 * K), (.40 * K, .018 * K), (-.40 * K, .018 * K)]), "yellow_", RT)
        for f in (-3.0, -1.9, -.8, .3):
            beam(M, (s * .95, f, 1.44), (s * 1.80, f, 1.44), .06, .06, "gun", "box")
    # deck
    pan(M, S, 0, -1.15, 1.53, 2.06, 5.0, "gun", lambda d: tread(d), .05, "up", bev=.01)
    # engine house: slabs round a real engine bay
    f0, f1, z0, z1, w = -3.55, -.62, 1.55, 2.80, 1.28
    side = lambda words, extra=None: boxpaint(words, .36, extra=extra, patches=1)
    pan(M, S, -w, (f0 + f1) / 2, (z0 + z1) / 2, f1 - f0, z1 - z0, "yellow_", side([("EREBUS DEEP", .10, .22, .22, 0), ("DRILL 7", .10, -.10, .16, 0)], lambda d: (d.stripes(d.box(0, -.52 * K, 2.8 * K, .14 * K, 0, .004 * K), .22 * K, "rubber", 45), d.bolts(.05 * K, .009 * K))), .05, "left", cut=.05, bev=.012)
    pan(M, S, w, f0 + .38, (z0 + z1) / 2, .74, z1 - z0, "yellow_", side([]), .05, "right", bev=.012)
    pan(M, S, w, f1 - .38, (z0 + z1) / 2, .74, z1 - z0, "yellow_", side([("D-7", 0, .28, .22, 0)]), .05, "right", bev=.012)
    pan(M, S, w, (f0 + f1) / 2, z1 - .12, f1 - f0 - 1.52, .24, "yellow_", side([]), .05, "right", bev=.012)
    pan(M, S, w, (f0 + f1) / 2, z0 + .08, f1 - f0 - 1.52, .16, "yellow_", side([]), .05, "right", bev=.012)
    pan(M, S, 0, f1, (z0 + z1) / 2, 2 * w - .10, z1 - z0, "yellow_", side([]), .05, "front", bev=.012)
    for s in (-1, 1):
        pan(M, S, s * .92, f0, (z0 + z1) / 2, .66, z1 - z0, "yellow_", side([]), .05, "back", bev=.012)
    pan(M, S, 0, f0, z1 - .10, 1.18, .20, "yellow_", side([("D-7", 0, 0, .13, 0)]), .05, "back", bev=.012)
    pan(M, S, 0, f0, z0 + .08, 1.18, .16, "yellow_", side([]), .05, "back", bev=.012)
    prism(M, [(-w - .04, 0), (w + .04, 0), (w + .04, .05), (w - .22, .20), (-w + .22, .20), (-w - .04, .05)], X_, Z_, f1 - f0 + .10, (0, f0 - .05, z1), "yellow_", .014, 2)
    pan(M, S, -w + .06, (f0 + f1) / 2, (z0 + z1) / 2, f1 - f0 - .06, z1 - z0 - .02, "gun", skin(.6, tone=.35), .02, "right", bev=.004)     # what is seen of it from inside
    # radiator with its fan, behind bars
    cube(M, 0, f0 + .16, 2.13, 1.16, .10, .94, "dark", .01)
    for i in range(23):
        cube(M, -.55 + .05 * i, f0 + .105, 2.13, .010, .02, .92, "steel", .002)
    turnpart(M, [(.10, 0), (.10, .08), (.06, .10), (0, .10)], (0, f0 + .10, 2.13), BACK, "gun", 18, "fan", caps=(False, False))
    for i in range(7):
        a = rad(360 / 7 * i)
        e, t = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
        R = []
        for r_, tw, c in ((.09, 45, .06), (.22, 35, .09), (.36, 26, .10), (.42, 22, .07)):
            R.append([g3(e[0] * r_ + t[0] * u * c * math.cos(rad(tw)) * v_, f0 + .03 + u * c * math.sin(rad(tw)) + b, 2.13 + e[1] * r_ + t[1] * u * c * math.cos(rad(tw)) * v_) for u, b, v_ in ((-1, 0, 1), (1, 0, 1), (1, .008, 1), (-1, .008, 1))])
        grid_tube(M, R, "gun", "fan")
    for i in range(8):
        cube(M, 0, f0 - .045, 1.74 + .11 * i, 1.20, .022, .022, "rusty", .005)
    for x in (-.4, 0, .4):
        cube(M, x, f0 - .040, 2.13, .03, .015, .96, "rusty", .004)
    # the engine
    e0, e1 = f0 + .80, f1 - .80
    fm = (e0 + e1) / 2
    cube(M, .30, fm, 1.88, .74, 1.55, .56, "blue", .03, 2)
    cube(M, .12, fm, 2.28, .36, 1.45, .26, "blue", .03, 2)
    cube(M, .30, fm, 1.62, 1.0, 1.7, .10, "gun", .01)
    for i in range(6):
        f = fm - .62 + .248 * i
        turnpart(M, [(.075, 0), (.08, .02), (.08, .07), (.05, .09), (0, .09)], (.12, f, 2.40), Z_, "steel", 14, caps=(False, False))
        run(M, [(.55, f, 2.08), (.78, f, 2.12), (.88, f - .05, 2.30), (.88, f - .16, 2.38)], .036, "rusty", 12, .08)
        run(M, [(.16, f, 2.46), (.35, f + .04, 2.42), (.62, f + .06, 1.98)], .010, "copper_", 6, .05)
    run(M, [(.88, fm - .85, 2.38), (.88, fm + .55, 2.38)], .062, "rusty", 14)
    turnpart(M, [(0, 0), (.15, 0), (.17, .02), (.17, .12), (.12, .16), (.12, .24), (.17, .27), (.17, .34), (.14, .36), (0, .36)], (.80, fm + .38, 1.98), BACK, "steel", 24, caps=(False, False))
    turnpart(M, [(0, 0), (.075, 0), (.08, .01), (.08, .24), (.06, .26), (0, .26)], (.78, fm + .10, 1.72), Z_, "red_", 18, caps=(False, False))
    turnpart(M, [(0, 0), (.075, 0), (.08, .01), (.08, .24), (.06, .26), (0, .26)], (.78, fm - .14, 1.72), Z_, "red_", 18, caps=(False, False))
    for z, r in ((1.80, .17), (2.18, .11), (2.0, .08)):
        turnpart(M, [(0, 0), (r, 0), (r - .012, .02), (r, .04), (r, .06), (r * .4, .06), (0, .07)], (.42 if z != 2.0 else .68, e1 + .02, z), MUZZLE, "steel", 22, caps=(False, False))
    run(M, [(.42 - .165, e1 + .05, 1.80), (.42 - .11, e1 + .05, 2.18), (.42, e1 + .05, 2.29), (.53, e1 + .05, 2.18), (.76, e1 + .05, 2.0), (.68, e1 + .05, 1.93), (.58, e1 + .05, 1.76), (.42, e1 + .05, 1.63), (.255, e1 + .05, 1.80)], .012, "hose", 6, .05, ends=(False, False))
    for i, (a, b) in enumerate((((.7, e0 + .1, 1.7), (1.1, e0 - .1, 1.62)), ((.6, e1 - .1, 2.3), (1.0, e1 + .1, 1.7)), ((.75, fm, 2.05), (1.16, fm + .2, 1.60)))):
        run(M, sag(a, b, .12, 8), .014, "hose", 7)
    # its door, hanging from one hinge
    c = (w + .02, fm, z1 - .26)
    dl = f1 - f0 - 1.54
    H = rad(118)
    dn = np.array((math.sin(H), 0, math.cos(H)))                              # from the hinge to the lower edge of the open door
    face(M, S, g3(*(np.array(c) + dn * .44)), BACK, vec(-dn[0], 0, -dn[2]), dl * K, .84 * K, "yellow_", boxpaint([("HOT", 0, .10, .16, 0)], .40, extra=lambda d: (d.vents(0, -.20 * K, 1.0 * K, .26 * K, 5), d.bolts(.05 * K, .009 * K))), th=.03 * K, bone="hatch", bev=.008 * K, step=.35 * K, lip=.02 * K, seed=77)
    for f in (fm - .5, fm + .5):
        turnpart(M, [(0, -.09), (.026, -.09), (.026, .09), (0, .09)], (c[0] + .015, f, c[2]), MUZZLE, "steel", 10, caps=(False, False))
    run(M, [(c[0], fm + .55, 1.98), tuple(np.array(c) + dn * .60 + (0, .55, 0))], .014, "steel", 7)
    # stacks, air cleaner, lifting eyes
    for i, (x, f, h, bend) in enumerate(((.78, -2.9, 1.15, 0), (.42, -2.9, .82, .22))):
        run(M, [(x, f, z1 + .1), (x, f, z1 + .30)], .12, "rusty", 20)
        run(M, [(x, f, z1 + .25), (x, f, z1 + .25 + h * .7), (x + bend, f - .12 - bend * .3, z1 + .25 + h)], .068, "rusty", 18, .2)
        turnpart(M, [(.076, -.03), (.082, 0), (.076, .02)], (x + bend, f - .12 - bend * .3, z1 + .25 + h), Z_, "steel", 18, caps=(False, False))
        for z in (.45, .62):
            turnpart(M, [(.071, -.02), (.079, -.015), (.079, .015), (.071, .02)], (x, f, z1 + z), Z_, "steel", 18, caps=(False, False))
    t = place((.82, -2.98, z1 + .25 + 1.16), 0, 40, 0)
    turnpart(M, [(0, 0), (.085, 0), (.09, .006), (.085, .012), (0, .02)], t(0, -.03, .02), t.Z, "rusty", 18)
    turnpart(M, [(0, 0), (.20, 0), (.22, .03), (.22, .28), (.20, .31), (.10, .33), (.10, .40), (.24, .43), (.25, .48), (.12, .54), (0, .55)], (-.55, -1.15, z1 + .18), Z_, "gun", 28, caps=(False, False))
    run(M, [(-.55, -1.15, z1 + .1), (-.55, -1.15, z1 + .2)], .11, "gun", 18)
    for x in (-.9, .9):
        for f in (-3.2, -.95):
            run(M, [(x, f - .09, z1 + .16), (x, f - .09, z1 + .30), (x, f + .09, z1 + .30), (x, f + .09, z1 + .16)], .018, "steel", 8, .06)
    handrail(M, [(1.22, -.95, z1 + .06), (1.22, -3.45, z1 + .06), (-1.22, -3.45, z1 + .06), (-1.22, -1.7, z1 + .06)], .82, "rusty", 1.2, .020)
    ladder(M, -1.10, f0 - .10, 1.15, 3.55, .38, "rusty", .30, .018)
    # rear winch and hook, back lamps
    turnpart(M, [(0, -.34), (.19, -.34), (.20, -.32), (.20, -.29), (.10, -.27), (.10, .27), (.20, .29), (.20, .32), (.19, .34), (0, .34)], (0, -3.72, 1.10), X_, "gun", 24, caps=(False, False))
    run(M, [(-.25 + .50 * i / 60, -3.72 + .115 * math.sin(i * 1.05), 1.10 + .115 * math.cos(i * 1.05)) for i in range(61)], .012, "steel", 5)
    for s in (-1, 1):
        cube(M, s * .39, -3.62, 1.10, .05, .42, .46, "yellow_", .015, 1)
        turnpart(M, [(.075, 0), (.08, .02), (.08, .05), (.065, .06), (.06, .045), (0, .050)], (s * 1.05, f0 - .05, 1.72), BACK, "red", 18, caps=(False, False))
    run(M, [(.05, -3.83, 1.08), (.06, -3.86, .7), (.08, -3.88, .42)], .012, "steel", 6)
    horn(M, [(k / 6, g3(.08 + .10 * math.sin(k * .85), -3.88, .36 - .10 + .11 * math.cos(k * .85)), .022 * K, .026 * K * (1 - k / 9), .026 * K * (1 - k / 9)) for k in range(7)], "steel", RT, 8, 12)


def cab(M, S):
    x0, x1, f0, f1, z0, z1 = -1.62, -.28, -.42, 1.02, 1.55, 3.30
    b = .075
    top = lambda f: f if f < 0 else f - .16                                   # windscreen leans back
    for x in (x0, x1):
        for f in (f0, f1):
            beam(M, (x, f, z0), (x, top(f), z1), b, b, "yellow_", "box", bev=.012)
        beam(M, (x, f0, 2.22), (x, f1 - .06, 2.22), b * .8, b * .8, "yellow_", "box")
    for f in (f0, f1 - .06):
        beam(M, (x0, f, 2.22), (x1, f, 2.22), b * .8, b * .8, "yellow_", "box")
    pan(M, S, (x0 + x1) / 2, f1 - .02, 1.88, x1 - x0 - .04, .64, "yellow_", boxpaint([], .40, extra=lambda d: d.stripes(d.box(0, -.20 * K, 1.2 * K, .16 * K, 0, .004 * K), .22 * K, "rubber", 45)), .03, "front", tilt=5)
    pan(M, S, x1, (f0 + f1) / 2, 1.88, f1 - f0 - .06, .64, "yellow_", boxpaint([], .34), .03, "right")
    pan(M, S, (x0 + x1) / 2, f0, 1.88, x1 - x0 - .04, .64, "yellow_", boxpaint([], .34), .03, "back")
    pan(M, S, x0, .62, 1.88, .68, .64, "yellow_", boxpaint([], .5), .03, "left")
    cube(M, (x0 + x1) / 2, .30, 1.58, 1.28, 1.40, .05, "gun", .01)
    # roof
    cube(M, (x0 + x1) / 2, .25, z1 + .05, 1.56, 1.62, .11, "yellow_", .03, 2)
    pan(M, S, (x0 + x1) / 2, .25, z1 + .112, 1.36, 1.40, "yellow_", boxpaint([("7", 0, 0, .8, 0)], .45), .012, "up")
    for i, x in enumerate((-1.42, -1.10, -.78, -.46)):
        flood(M, S, (x, 1.10, z1 + .06), (.06 * (i - 1.5), 1, -.28 - .3 * (i == 2)), .095, "gun", "darkglass" if i != 1 else "warm", yoke=True, seg=16)
    turnpart(M, [(0, 0), (.09, 0), (.095, .02), (.09, .035), (.075, .04)], (-1.45, -.38, z1 + .11), Z_, "gun", 18, caps=(False, False))
    turnpart(M, [(.075, .035), (.078, .11), (.06, .17), (0, .185)], (-1.45, -.38, z1 + .11), Z_, "amber", 18, caps=(False, False))
    run(M, [(-.45, -.40, z1 + .08), (-.46, -.46, z1 + 1.35)], .008, "steel", 6)
    # what is left of the glass
    lean = (0, -.16 / (z1 - z0), 1)
    shards(S, 0, x1 - x0 - .10, 0, 1.0, 0, 5, .95, .75, ((x0 + .05, top(f1) + .115, 2.27), (1, 0, 0), lean))
    for x, k in ((x1, 8),):
        shards(S, 0, .66, 0, 1.0, 0, k, .9, .8, ((x, f0 + .05, 2.27), (0, 1, 0), (0, 0, 1)))
        shards(S, 0, .62, 0, 1.0, 0, k + 1, .9, .7, ((x, .32, 2.27), (0, 1, 0), (0, 0, 1)))
        cube(M, x, .28, 2.76, .05, .05, 1.0, "yellow_", .008)
    shards(S, 0, .60, 0, 1.0, 0, 21, .9, .7, ((x0, .34, 2.27), (0, 1, 0), (0, 0, 1)))
    shards(S, 0, x1 - x0 - .10, 0, 1.0, 0, 15, .9, .75, ((x0 + .05, f0, 2.27), (1, 0, 0), (0, 0, 1)))
    for i in range(5):                                                        # rock guard over the windscreen, two bars gone
        if i in (2,):
            continue
        x = x0 + .20 + .235 * i
        run(M, [(x, f1 + .06, 2.20), (x + (.10 if i == 3 else 0), f1 + .03 + (.12 if i == 3 else 0), 2.75), (x, top(f1) + .06, 3.26)], .013, "rusty", 8)
    for z, f in ((2.24, f1 + .06), (3.22, top(f1) + .065)):
        run(M, [(x0 + .05, f, z), (x1 - .05, f, z)], .013, "rusty", 8)
    # seat, console, levers
    cube(M, -1.0, .02, 1.74, .40, .36, .24, "gun", .03, 1)
    cube(M, -1.0, .06, 1.92, .54, .52, .14, "seat_", .05, 3, puff=.02, cuts=2)
    cube(M, -1.0, -.24, 2.28, .52, .13, .66, "seat_", .05, 3, pitch=-10, puff=.02, cuts=2)
    cube(M, -.92, .74, 1.95, 1.05, .26, .52, "gun", .03, 2)
    pan(M, S, -.92, .62, 2.235, .96, .28, "dark", lambda d: ([d.paint("decal", np.abs(d.disc(x * K, .02 * K, .050 * K)) - .003 * K, .9) for x in (-.36, -.24, -.12)], [d.paint("accent", d.disc(x * K, -.05 * K, .012 * K), 1) for x in (.05, .12, .19, .26, .33)], d.paint("glow", d.box(.20 * K, .05 * K, .30 * K, .07 * K), .8)), .02, "back", tilt=62)
    for i, x in enumerate((-1.36, -1.29, -.72, -.65, -.58)):
        a = (-.06, .05, .02, -.09, .04)[i]
        run(M, [(x, .30, 1.62), (x, .30 + a, 2.12)], .010, "steel", 7)
        turnpart(M, [(0, -.03), (.022, -.02), (.026, 0), (.022, .02), (0, .03)], (x, .30 + a * 1.05, 2.14), Z_, ("red_", "dark", "dark", "yellow_", "dark")[i], 12)
    steering(M, (-1.0, .56, 2.32), .17, 55, "gun", .0)
    # door, open and leaning
    D = place((x0, f0 + .07, z0 + .02), 0)
    for a, b_, c_, d_ in (((0, 0, .04), (0, .60, .04), .05, .06), ((0, 0, 1.70), (0, .60, 1.70), .05, .05), ((0, .02, .04), (0, .02, 1.70), .05, .05), ((0, .60, .04), (0, .60, 1.70), .05, .05), ((0, 0, .68), (0, .60, .68), .04, .05)):
        beam(M, D(*a), D(*b_), c_, d_, "yellow_", "box", bone="door")
    pan(M, S, x0 - .005, f0 + .07 + .31, z0 + .38, .58, .60, "yellow_", boxpaint([("CAB", 0, .08, .13, 0)], .42), .02, "left", bone="door")
    shards(S, 0, .54, 0, .94, 0, 31, .95, .7, (D(0, .04, .72), (0, 1, 0), (0, 0, 1)))
    run(M, [D(-.05, .50, .80), D(-.09, .50, .84), D(-.09, .50, 1.02), D(-.05, .50, 1.06)], .012, "steel", 8, .03, bone="door")
    # steps up to it
    for i in range(3):
        cube(M, x0 - .20, .02 - .0 * i, .55 + .32 * i, .30, .46, .03, "rusty", .005)
        for f in (-.20, .24):
            cube(M, x0 - .20, f, .72 + .32 * i, .03, .03, .34, "rusty", .004)
    # right-hand side of the front deck: fuel tank, tool chest, reel, lamps
    turnpart(M, [(0, 0), (.24, 0), (.29, .03), (.30, .06), (.30, 1.06), (.29, 1.09), (.24, 1.12), (0, 1.12)], (1.22, -.38, 1.90), MUZZLE, "yellow_", 28, caps=(False, False))
    for f in (-.12, .48):
        turnpart(M, [(.301, -.03), (.312, -.03), (.312, .03), (.301, .03)], (1.22, f, 1.90), MUZZLE, "steel", 28, caps=(False, False))
        cube(M, 1.22, f, 1.60, .56, .10, .16, "gun", .01)
    turnpart(M, [(.06, 0), (.065, .05), (.05, .06), (0, .06)], (1.22, .18, 2.19), Z_, "red_", 14, caps=(False, False))
    crate(M, S, (.52, -.10, 1.56), .80, .46, .42, 0, "gun", [("TOOLS", 0, 0, .10)])
    coil(M, (.45, .42, 1.56), .20, .020, 5, "hose")
    for s in (-1, 1):
        flood(M, S, (s * 1.55, 1.22, 1.72), (s * .15, 1, -.15), .13, "gun", "darkglass" if s > 0 else "warm")


def dust(M, S):
    g = np.random.default_rng(12)

    def hi(x, f):
        n = fbm(np.array([[x * .8, f * .8, 5]], float), 4, 3)[0]
        a = .06 + .07 * n
        a += .62 * math.exp(-((x - 2.15) / .55) ** 2) * (.5 + .5 * math.sin(f * 1.1 + .6)) * smooth(-4.4, -3.4, f) * smooth(2.6, 1.6, f)       # drift against the right track
        a += .30 * math.exp(-((x + 2.05) / .40) ** 2) * (.5 + .5 * math.sin(f * 1.5 + 2)) * smooth(2.4, 1.4, f)
        a += .46 * math.exp(-(((x - .3) / 1.1) ** 2 + ((f - 2.7) / .75) ** 2))                                   # spoil under the head
        a += .34 * math.exp(-(((x + .2) / 1.5) ** 2 + ((f + 4.0) / .45) ** 2))
        return a * smooth(0, .8, 3.0 - abs(x)) + .015
    ed = lambda u, v: ((-2.95 - .25 * math.sin(v * 9) + (5.9 + .25 * math.sin(v * 9) + .3 * math.sin(v * 7 + 2)) * u), -4.75 - .25 * math.sin(u * 8) + (9.0 + .25 * math.sin(u * 8) + .3 * math.sin(u * 6 + 1)) * v)
    field(M, 0, 1, 0, 1, hi, "sand", 48, 66, base=-.10, edge=ed)
    lay = lambda x, f: (x, f, hi(x, f) - .01)
    talus(M, 70, lambda g: lay(float(np.clip(g.normal(.3, .9), -2.7, 2.7)), float(np.clip(g.normal(2.8, .6), 1.6, 4.0))), (.06, .34), seed=5)
    talus(M, 40, lambda g: lay(g.uniform(-2.7, 2.7), g.uniform(-4.3, 4.0)), (.04, .18), seed=6)
    for i, (x, f, s) in enumerate(((-2.3, 3.0, .7), (2.2, 3.4, .5), (2.4, -4.0, .55))):
        boulder(M, (x, f, hi(x, f) + s * .18), s, 90 + i)
    # and lying on the machine itself
    def lie(x0, x1, f0, f1, z, h, k):
        a0 = 1.7 * k
        ed = lambda u, v: (lambda p, q: ((x0 + x1) / 2 + (x1 - x0) / 2 * p * math.sqrt(1 - q * q / 2) * (1 + .08 * math.sin(v * 9 + a0)), (f0 + f1) / 2 + (f1 - f0) / 2 * q * math.sqrt(1 - p * p / 2) * (1 + .10 * math.sin(u * 11 + a0))))(2 * u - 1, 2 * v - 1)
        cx, cf, w, l = (x0 + x1) / 2, (f0 + f1) / 2, (x1 - x0) / 2, (f1 - f0) / 2
        field(M, 0, 1, 0, 1, lambda x, f: z - .025 + h * max(0, 1 - ((x - cx) / w) ** 2 - ((f - cf) / l) ** 2) ** .8 * (1 + .4 * fbm(np.array([[x * 3, f * 3, k]], float), 3, 2)[0]), "sand", 16, 16, edge=ed)
    for k, v in enumerate(((-1.75, -1.10, -3.4, -.6, 1.52, .10), (1.10, 1.75, -3.2, -1.1, 1.52, .13), (1.10, 1.76, .55, 1.15, 1.52, .11), (-.25, .95, -.62, -.05, 1.56, .10), (-1.0, .2, -3.3, -1.5, 3.0, .07), (-1.50, -.55, -.35, .45, 3.42, .07), (-1.45, -.45, -.30, .55, 1.61, .06))):
        lie(*v, k)


def build_drill_rig():
    p = lambda v, d=(0, 0, .5): (tuple(v), tuple(np.array(v) + d))
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("boom", RT, *p((0, -.22, 1.60))), ("drill", "boom", tuple(O_ + AX * .7), tuple(O_ + AX * 1.7)), ("door", RT, *p((-1.62, -.35, 1.7))), ("hatch", RT, *p((1.30, -2.08, 2.54))), ("fan", RT, *p((0, -3.45, 2.13)))]
    return build_place("Mining Drill", 4.4, {"drill_body": lambda M, S: (body(M, S), cab(M, S)), "drill_head": drill, "drill_dust": dust}, bones, res=850, use=("rock", "sand", "rusty", "darkglass"),
                       paints={"yellow_": ((.52, .30, .035), (.41, .22, .025)), "red_": ((.36, .070, .040), (.27, .048, .030)), "copper_": ((.42, .20, .10), (.30, .14, .07))}, cloths={"seat_": ((.055, .042, .032), (.115, .088, .066))}, lamps_={"amber": (1.0, .42, .040)},
                       settle=(.86, (.46, .345, .215)), dusty=.85, dustcol=(.46, .345, .215), dirt=(.26, .185, .110), mark=(.055, .048, .040),
                       rock=((.190, .112, .058), (.330, .215, .118), (.078, .044, .024)), strata=.6, cap=(.44, .325, .20), sandc=((.34, .235, .135), (.44, .32, .195), (.16, .105, .060)), paint=((.125, .150, .160), (.090, .110, .120)))


if __name__ == "__main__":
    finish(build_drill_rig(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
