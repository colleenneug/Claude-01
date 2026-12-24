# needs: home
# ============================================================================
#  HANGAR THREE - MAINTENANCE BAY WALL  (id: hangar_wall)   8 m wide, 10 m tall
#  Ribbed steel between heavy columns, the bay number two storeys high, a crane
#  rail with its hoist, emergency lamps, a tool cart, gas trolley and fuel
#  hoses on the floor. The weather side has cladding, a door, a caged ladder
#  and a gutter. Sections stand side by side.
#  Bones: root, hoist (runs along the rail), hook, cart, lamp_l, lamp_r
# ============================================================================
ID = "hangar_wall"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
DEEP, RAIL, HX = 3.4, 7.62, 1.55                                                # floor depth, height of the crane beam, where the hoist stands


def big_three(d, x, y, h, w):
    """The bay number: a squared three with stencil bridges."""
    b = .17 * h
    s = None
    for yy in (h / 2 - b / 2, 0, -h / 2 + b / 2):
        q = d.box((x + (0 if yy else .05 * w)) * K, (y + yy) * K, (w if yy else w * .80) * K, b * K, 0, .02 * K)
        s = q if s is None else np.minimum(s, q)
    for yy in (h / 4, -h / 4):
        s = np.minimum(s, d.box((x + w / 2 - b / 2) * K, (y + yy) * K, b * K, (h / 2) * K, 0, .02 * K))
    for sx, sy in ((1, 1), (1, -1)):                                          # corners taken off
        s = np.maximum(s, (sx * (d.x - x * K) + sy * (d.y - y * K)) * .7071 - ((w / 2 + h / 2) * .7071 - .16 * h * .5) * K)
    s = np.maximum(s, -(np.abs(d.x - (x - .02 * w) * K) - .035 * h * .5 * K))
    return s


def cladding(d):
    z = lambda v: (v - 4.30) * K
    q = big_three(d, -1.15, 4.42 - 4.30, 4.4, 2.75)
    d.paint("rubber", q, .95, .002)                                            # dark number in a yellow line, to be read from the far end
    d.paint("accent", np.abs(q - .085 * K) - .046 * K, 1.0, .002)
    d.text("HANGAR", 2.02 * K, z(5.95), .40 * K, 0, "decal", .18)
    d.text("MAINTENANCE BAY", 2.02 * K, z(5.52), .155 * K, 0, "decal", .17)
    d.paint("decal", d.box(2.02 * K, z(5.70), 1.95 * K, .022 * K))
    for j in np.arange(-3.0, 3.5, 1.0):
        d.groove(np.abs(d.x - j * K), .010 * K, .0010, .6)
    g = d.rng.uniform
    for zz in (1.45, 3.4, 5.3, 7.2):
        for x in np.arange(-3.6, 3.7, .25):
            d.raise_(d.disc(x * K, z(zz), .013 * K), .0012, .0010)
            if g(0, 1) < .22:
                d.runs([(x * K, z(zz))], (.15 * K, .9 * K), .016 * K, 1.0)
    d.runs([(g(-.5, .5) * d.w, d.t / 2 - .02 * K) for _ in range(40)], (.4 * K, 2.6 * K), .014 * K, .8)
    flake(d, .14, .6, streaks=12)
    d.dents(16, (.06 * K, .22 * K), .012 * K)
    d.scuffs(8, (.15 * K, .6 * K))
    for x, y in ((1.2, 2.2), (2.9, 3.1), (-3.2, 2.0)):
        d.scorch(x * K, z(y), .35 * K, .5, 0)
    d.m["tone"] = (.40 + .25 * np.sign(np.sin(np.floor(d.x / K + 4) * 2.4))).astype(np.float32)


def structure(M, S):
    cube(M, 0, -.03, 5.0, 8.0, .26, 9.98, "gun", .012)
    # kick wall: thick plates with hazard edge
    for i in range(4):
        def kick(d, i=i):
            hazard(d, np.abs(d.y - (d.t / 2 - .12 * K)) - .085 * K, .30)
            d.groove(np.abs(d.box(0, -.10 * K, d.w - .16 * K, d.t - .42 * K, 0, .04 * K)), .008 * K, .003, .8)
            d.scrapes(30, (.1 * K, .7 * K), (.002 * K, .008 * K)), d.scuffs(10, (.1 * K, .5 * K)), d.dents(7, (.05 * K, .2 * K), .014 * K)
            for x in (-.92, -.46, 0, .46, .92):
                d.bolt(x * K, -d.t / 2 + .05 * K, .016 * K)
            d.runs([(d.rng.uniform(-.5, .5) * d.w, d.rng.uniform(-.1, .3) * d.t) for _ in range(12)], (.1 * K, .5 * K), .012 * K)
            if i == 2:
                d.text("KEEP CLEAR", 0, -.10 * K, .15 * K, 0, "decal", .18)
        pan(M, S, -3 + 2 * i, .10, .66, 1.985, 1.24, "kickp", kick, .06, bev=.012, step=.4, seed=11 + i)
    ribbed(M, S, 0, .10, 4.30, 7.96, 6.0, "enamel", cladding, .25, .055, .012, seed=5)
    beam(M, (-4, .16, 1.32), (4, .16, 1.32), .14, .09, "steel", "C", .010)
    # columns at the ends (two sections make a whole one), a slim one in the middle right
    for s in (1, -1):
        prism(M, [(b, -s * a) for a, b in OUTLINES["C"](.24, .46, .022)], MUZZLE, X_, 9.95, (s * 3.88, .30, 0), "enamel2", .005)
        for z in np.arange(.8, 9.8, 1.5):                                     # stiffeners
            cube(M, s * 3.88, .30, z, .22, .40, .016, "enamel2", .003)
        cube(M, s * 3.84, .30, .02, .32, .56, .04, "steel", .006)
        bolts_on(M, [(s * 3.74, .30 + f, .04) for f in (-.20, .20)], Z_, .022, .03)
        pan(M, S, s * 3.88, .535, 1.55, .20, 1.1, "enamel2", lambda d: hazard(d, d.rim * 0 - 1, .30), .004, bev=.001, step=.5)
        pan(M, S, s * 3.88, .535, 2.60, .20, .34, "white_", lambda d, s=s: d.text("C%d" % (7 if s < 0 else 8), 0, 0, .13 * K, 0, "decal", .18), .004, bev=.001)
    for x in (-1.35, 1.30):
        beam(M, (x, .12, 7.3), (x, .12, 9.96), .16, .20, "enamel2", "H" if "H" in OUTLINES else "I", .012)
    # crane beam on corbels, its rail and stops
    beam(M, (-4, .62, RAIL), (4, .62, RAIL), .30, .56, "yellow_", "I", .022, bev=.003)
    for x in np.arange(-3.5, 3.6, 1.0):
        cube(M, x, .62, RAIL, .014, .26, .50, "yellow_", .002)
    beam(M, (-4, .62, RAIL + .315), (4, .62, RAIL + .315), .07, .07, "steel", "I", .02)
    for x in (-3.86, -1.35, 1.30, 3.86):
        prism(M, [(.10, RAIL - .82), (.24, RAIL - .82), (.80, RAIL - .36), (.80, RAIL - .29), (.10, RAIL - .29)], MUZZLE, Z_, .20 if abs(x) < 3 else .16, (x + .10 if abs(x) < 3 else x + .08, 0, 0), "enamel2", .008)
        bolts_on(M, [(x + a, f, RAIL - .285) for a in (-.05, .05) for f in (.52, .72)], Z_, .016, .02)
    run(M, [(-4, .40, RAIL + .16), (4, .40, RAIL + .16)], .016, "black_", 7)     # power line for the crane, on insulators
    for x in np.arange(-3.75, 3.9, .75):
        turnpart(M, [(.016, -.03), (.030, -.02), (.030, .02), (.016, .03)], (x, .40, RAIL + .16), X_, "white_", 12)
    # clerestory: louvres, truss feet, cable tray, lit strip
    for i, x in enumerate((-2.62, 0, 2.62)):
        w = 2.10 if i != 1 else 2.30
        cube(M, x, .10, 8.95, w + .12, .10, 1.42, "steel", .010)
        if i == 1:
            fan_(M, x, 8.95)
            continue
        for k in range(12):
            cube(M, x, .17, 8.34 + .112 * k, w, .10, .010, "enamel2", .002, pitch=-38)
        for a in (-1, 0, 1):
            cube(M, x + a * w * .5, .175, 8.95, .03, .12, 1.36, "steel", .003)
    for x in (-3.86, -1.35, 1.30, 3.86):
        for a, b in (((x, .22, 9.05), (x, 1.75, 9.86)), ((x, .22, 9.90), (x, 1.78, 9.90))):
            beam(M, a, b, .09, .09, "enamel2", "box", bev=.006)
        beam(M, (x, .95, 9.47), (x, .95, 9.88), .06, .06, "enamel2", "box", bev=.004)
    beam(M, (-4, 1.72, 9.90), (4, 1.72, 9.90), .12, .14, "enamel2", "box", bev=.006)
    tray(M, (-4, .34, 8.08), (4, .34, 8.08), .26, 6, 4)
    # floor slab with rail for the ground crews' trolley
    def floor_(d):
        z = lambda f: (DEEP / 2 - f) * K
        for x in (-2, 0, 2):
            d.groove(np.abs(d.x - x * K), .012 * K, .004, .6)
        d.groove(np.abs(d.y - z(1.75)), .012 * K, .004, .6)
        d.paint("accent", np.abs(d.y - z(1.05)) - .05 * K, .9, .002)
        hazard(d, np.abs(d.y - z(3.18)) - .12 * K, .36)
        d.text("BAY 3", -2.0 * K, z(2.4), .62 * K, 0, "accent", .18)
        for x, y, r in ((1.2, 1.9, .45), (-2.6, 1.5, .30), (2.9, 2.6, .35), (.1, 2.7, .22)):
            q = blotch(d, x * K, z(y), r * K)
            d.paint("scuff", q, .9, .02 * K), d.paint("stain", q - .05 * K, .7, .05 * K)
        for x in (1.0, 1.32, -1.5, -1.82):
            d.paint("rubber", np.abs(d.x - x * K - .1 * K * np.sin(d.y / K * .8 + x)) - .06 * K, .35 * noise2(d, .3), .02 * K)
        fissures(d, 5, .004)
    pan(M, S, 0, DEEP / 2, -.06, 8.0, DEEP, "concrete", floor_, .06, "up", bev=.008, step=.6, seed=33)
    cube(M, 0, DEEP / 2, -.10, 7.99, DEEP - .01, .10, "concrete", .004)
    for i in range(20):                                                       # drain
        cube(M, -3.8 + .4 * i, .72, .003, .36, .16, .006, "steel", .001)
        for k in range(5):
            cube(M, -3.93 + .4 * i + .065 * k, .72, .0075, .018, .12, .005, "dark", .0005)


def fan_(M, x, z):
    cube(M, x, .11, z, 2.30, .05, 1.36, "enamel2", .006)
    for k in (-.58, .58):
        turnpart(M, [(.46, .0), (.50, .02), (.52, .12), (.49, .15), (.46, .14)], (x + k, .13, z), MUZZLE, "steel", 32, caps=(False, False))
        turnpart(M, [(0, .0), (.455, 0)], (x + k, .137, z), MUZZLE, "dark", 28, caps=(False, False))
        turnpart(M, [(.09, 0), (.09, .06), (.05, .09), (0, .095)], (x + k, .15, z), MUZZLE, "steel", 18)
        for i in range(5):
            a = rad(72 * i + 12)
            c, s = math.cos(a), math.sin(a)
            V = [g3(x + k + c * q - s * w, .175 + h, z + s * q + c * w) for q, w, h in ((.08, -.05, -.02), (.08, .05, .03), (.44, .16, .035), (.45, -.06, -.03))]
            M.add(V, [[0, 1, 2, 3][::-1]], [[(0, 0), (.1, 0), (.1, .3), (0, .3)]], "steel", RT)
        for i in range(4):
            R = .12 + .11 * i
            run(M, [(x + k + R * math.cos(a), .275, z + R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 29)], .006, "steel", 5, ends=(False, False))
        for i in range(4):
            a = rad(45 * i)
            run(M, [(x + k - .49 * math.cos(a), .272, z - .49 * math.sin(a)), (x + k + .49 * math.cos(a), .272, z + .49 * math.sin(a))], .007, "steel", 5)


def hoist(M, S):
    b = "hoist"
    for s in (-1, 1):                                                         # end carriage straddling the rail
        cube(M, HX + s * .40, .62, RAIL + .43, .30, .24, .20, "yellow_", .02, 2, bone=b)
        turnpart(M, [(.09, -.05), (.115, -.05), (.115, -.032), (.095, -.030), (.095, .030), (.115, .032), (.115, .05), (.09, .05)], (HX + s * .40, .62, RAIL + .43), MUZZLE, "steel", 24, b)
    cube(M, HX, .62, RAIL + .60, 1.30, .34, .16, "yellow_", .02, 2, bone=b)
    pan(M, S, HX, .792, RAIL + .60, 1.0, .125, "yellow_", lambda d: d.text("SWL 12 T", 0, 0, .092 * K, 0, "decal", .19), .003, bev=.001, bone=b)
    beam(M, (HX, .62, RAIL + .80), (HX, 2.9, RAIL + .80), .34, .30, "yellow_", "I", .020, bev=.003, bone=b)          # jib over the bay
    cube(M, HX, .62, RAIL + .70, .50, .40, .10, "steel", .01, bone=b)
    f = 2.1
    cube(M, HX, f, RAIL + .56, .30, .56, .16, "steel", .015, 2, bone=b)
    for s in (-1, 1):
        for k in (-.18, .18):
            turnpart(M, [(.05, -.02), (.065, -.018), (.065, .012), (.075, .014), (.075, .022), (.03, .024)], (HX + s * .12, f + k, RAIL + .705), X_ * -s, "steel", 18, b)
    turnpart(M, [(.10, -.34), (.17, -.30), (.17, .30), (.10, .34)], (HX, f, RAIL + .33), MUZZLE, "yellow_", 24, b)   # motor and drum
    for i in range(8):
        turnpart(M, [(.172, -.012), (.186, -.008), (.186, .008), (.172, .012)], (HX, f - .24 + .035 * i, RAIL + .33), MUZZLE, "steel", 24, b, caps=(False, False))
    cube(M, HX - .22, f + .1, RAIL + .33, .12, .34, .26, "black_", .015, 2, bone=b)
    h = "hook"
    zt, zb = RAIL + .18, 5.15
    for s in (-1, 1):
        run(M, [(HX + s * .055, f, zt), (HX + s * .055, f, zb + .20)], .009, "steel", 7, 0, h)
    for s in (-1, 1):
        prism(M, [(-.13, -.12), (.13, -.12), (.15, .02), (.09, .16), (-.09, .16), (-.15, .02)], MUZZLE, Z_, .022, (HX + s * .058 + .011, f, zb + .12), "yellow_", .004, 1, h)
    turnpart(M, [(.05, -.040), (.105, -.045), (.092, -.015), (.092, .015), (.105, .045), (.05, .040)], (HX, f, zb + .15), X_, "steel", 24, h)
    turnpart(M, [(.035, -.10), (.045, -.09), (.045, 0), (.030, .02)], (HX, f, zb + .02), Z_, "steel", 16, h)
    P = [(HX, f, zb - .06), (HX, f, zb - .14), (HX, f + .055, zb - .20), (HX, f + .10, zb - .29), (HX, f + .055, zb - .38), (HX, f - .045, zb - .385), (HX, f - .105, zb - .30), (HX, f - .115, zb - .235)]
    s = Limb([(i / 7, tuple(g3(*p)), w * K, w * 1.25 * K, w * 1.25 * K, 2.2) for i, (p, w) in enumerate(zip(P, (.028, .030, .034, .042, .044, .038, .026, .008)))], front=(1, 0, 0))
    s.fixed = True
    solid(M, s, 0, 1, 30, "steel", h, 14)
    run(M, [(HX, f + .02, zb - .15), (HX, f - .09, zb - .235)], .006, "steel", 6, 0, h)
    # pendant control on its cable
    run(M, [(HX - .22, f + .22, RAIL + .20), (HX - .26, f + .24, 5.0), (HX - .24, f + .26, 1.95)], .010, "black_", 7, .3, b)
    cube(M, HX - .24, f + .26, 1.72, .085, .065, .42, "yellow_", .015, 3, bone=b)
    for i in range(5):
        drum(M, (HX - .24, f + .293, 1.86 - .065 * i), MUZZLE, .017, .012, ("red_", "black_", "black_", "black_", "black_")[i], 14, .003, b)


def fittings(M, S):
    # door to the crew passage, with a step of light round it
    x = 2.75
    cube(M, x, .20, 1.10, 1.20, .16, 2.22, "enamel2", .012, 2)
    pan(M, S, x, .275, 1.06, .96, 2.04, "blue", lambda d: (d.sink(d.box(0, .56 * K, .34 * K, .44 * K, 0, .04 * K), .010, .003), d.text("CREW ONLY", 0, .14 * K, .095 * K, 0, "decal", .18), hazard(d, np.abs(d.y + .86 * K) - .10 * K, .20), d.groove(np.abs(d.box(0, 0, d.w - .10 * K, d.t - .10 * K, 0, .03 * K)), .006 * K, .002), d.scuffs(10, (.05 * K, .3 * K))), .035, bev=.006, step=.4)
    pan(M, S, x, .306, 1.62, .30, .40, "dark", None, .004, bev=.001)
    run(M, [(x - .36, .31, .98), (x - .36, .37, .98), (x - .36, .37, 1.26), (x - .36, .31, 1.26)], .014, "steel", 8, .03)
    pan(M, S, x + .82, .175, 1.42, .20, .30, "gun", lambda d: d.bolts(.02 * K, .006 * K), .05, bev=.006)
    pan(M, S, x + .82, .226, 1.46, .13, .10, "screen", lambda d: (d.paint("glow", -np.ones_like(d.x), .06), d.text("LOCKED", 0, 0, .022 * K, 0, "accent", .18)), .002, bev=.0006, step=.1)
    cube(M, x, .42, 2.36, 1.50, .50, .05, "enamel2", .01)
    cube(M, x, .62, 2.30, .90, .06, .05, "redlamp", .012, 2)
    # emergency lamps in cages
    for lx, b in ((-3.30, "lamp_l"), (.52, "lamp_r")):
        zz = 2.62
        cube(M, lx, .17, zz, .24, .10, .34, "steel", .012, 2)
        turnpart(M, [(.085, 0), (.095, .012), (.095, .03), (.080, .04)], (lx, .25, zz), MUZZLE, "steel", 24)
        dome = [(.074, 0), (.074, .05), (.062, .085), (.036, .110), (0, .118)]
        turnpart(M, dome, (lx, .285, zz), MUZZLE, "redlamp", 24, b)
        for i in range(3):
            a = rad(60 * i)
            run(M, [(lx + .088 * math.cos(a) * k, f_, zz + .088 * math.sin(a) * k) for k, f_ in ((-1, .28), (-1, .345), (-.55, .420), (.55, .420), (1, .345), (1, .28))], .006, "steel", 6, .03)
        turnpart(M, [(.090, -.004), (.094, 0), (.090, .004)], (lx, .345, zz), MUZZLE, "steel", 24, caps=(False, False))
        run(M, [(lx, .16, zz + .17), (lx, .16, 7.1)], .014, "steel", 7)
    # dim strip lights below the crane beam
    for lx in (-2.45, .05, 2.55):
        cube(M, lx, .30, 7.16, 1.30, .16, .08, "steel", .010, 2)
        cube(M, lx, .32, 7.112, 1.20, .10, .030, "dimlamp" if lx != .05 else "white_", .008, 2)
        for s in (-1, 1):
            beam(M, (lx + s * .5, .10, 7.20), (lx + s * .5, .34, 7.20), .04, .03, "steel", "box", bev=.003)
    # fire point: hose reel, extinguishers, sign
    q = (-2.55, .30, 1.98)
    turnpart(M, [(.10, -.10), (.30, -.10), (.30, -.085), (.12, -.08), (.12, .08), (.30, .085), (.30, .10), (.10, .10)], q, MUZZLE, "red_", 32)
    for i in range(3):
        for k in range(6):
            turnpart(M, [(.142 + .042 * i, -.018), (.160 + .042 * i, 0), (.142 + .042 * i, .018), (.124 + .042 * i, 0)], (q[0], q[1] - .068 + .027 * k, q[2]), MUZZLE, "black_", 30, caps=(False, False)) if k % 2 == 0 or i == 2 else None
    run(M, [(q[0] + .24, q[1] + .03, q[2] - .02), (q[0] + .25, q[1] + .05, 1.50), (q[0] + .22, q[1] + .04, 1.30)], .017, "black_", 8, .1)
    turnpart(M, [(.018, 0), (.024, .02), (.024, .10), (.012, .19), (.012, .21)], (q[0] + .22, q[1] + .04, 1.30), -Z_, "brass", 14)
    extinguisher(M, S, (-1.75, .42, 0))
    pan(M, S, -2.55, .165, 2.62, .52, .26, "red_", lambda d: (d.text("FIRE POINT", 0, .03 * K, .066 * K, 0, "decal", .18), d.paint("decal", d.box(0, -.06 * K, .40 * K, .010 * K))), .006, bev=.0015)
    # breaker boxes, conduits, service pipes
    for i, (bx, w, h) in enumerate(((-.95, .60, .90), (-.40, .36, .52))):
        z = 2.05 if i == 0 else 2.24
        cube(M, bx, .22, z, w, .20, h, "enamel2", .012, 2)
        pan(M, S, bx, .32, z, w - .06, h - .06, "enamel2", (lambda d: (warn(d, 0, .22, .12), d.text("CRANE", 0, -.02 * K, .075 * K, 0, "decal", .18), d.text("690 V", 0, -.13 * K, .075 * K, 0, "decal", .18), d.bolts(.03 * K, .009 * K))) if i == 0 else (lambda d: (d.text("LIGHTS", 0, .12 * K, .05 * K, 0, "decal", .18), d.bolts(.02 * K, .007 * K))), .012, bev=.004)
        for k in range(3):
            run(M, [(bx + (k - 1) * .10, .19, z + h / 2), (bx + (k - 1) * .10, .19, 7.95)], .016, ("steel", "black_", "steel")[k], 7)
    for z, r, m in ((3.02, .055, "blue"), (2.88, .040, "yellow_")):
        run(M, [(-4, .30, z), (4, .30, z)], r, m, 12)
        for px in (-3.5, -1.2, 1.1, 3.4):
            flange(M, (px, .30, z), X_, r, "steel", .05, 6)
    for px in (-2.9, -.2, 1.75, 3.0):
        beam(M, (px, .13, 2.80), (px, .13, 3.12), .05, .05, "steel", "C", .006)
        beam(M, (px, .13, 2.80), (px, .36, 2.80), .04, .03, "steel", "box", bev=.003)
    # fuel point: two couplings with the hoses still on
    for k, fx in enumerate((1.22, 1.62)):
        run(M, [(fx, .30, 2.88 if k else 3.02), (fx, .30, 1.02), (fx, .46, 1.02)], .045, "yellow_" if k else "blue", 12, .10)
        turnpart(M, [(.060, 0), (.072, .01), (.072, .05), (.056, .07), (.056, .10)], (fx, .44, 1.02), MUZZLE, "steel", 20)
        turnpart(M, [(.020, 0), (.020, .10), (.030, .12)], (fx, .30, 1.55), MUZZLE, "steel", 12)
        ring = [(fx + .10 * math.cos(a), .42, 1.55 + .10 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)]
        run(M, ring, .010, "red_", 7, ends=(False, False))
        for a in (0, 60, 120):
            run(M, [(fx - .10 * math.cos(rad(a)), .42, 1.55 - .10 * math.sin(rad(a))), (fx + .10 * math.cos(rad(a)), .42, 1.55 + .10 * math.sin(rad(a)))], .007, "red_", 6)
    pan(M, S, 2.28, .17, 2.66, .62, .30, "yellow_", lambda d: (warn(d, -.21, 0, .10), d.text("FUEL", .08 * K, .045 * K, .085 * K, 0, "rubber", .19), d.text("NO SPARKS", .08 * K, -.065 * K, .046 * K, 0, "rubber", .18)), .006, bev=.0015)


def floor_things(M, S):
    # hoses: snake across the floor, one with its nozzle, one coiled
    for k, (P, m) in enumerate((([(1.22, .54, 1.02), (1.22, .72, .85), (1.20, .86, .25), (1.10, 1.05, .055), (.55, 1.45, .050), (-.10, 1.25, .050), (-.75, 1.65, .050), (-.35, 2.25, .050), (.65, 2.10, .050), (1.05, 2.55, .050), (.55, 2.95, .050), (-.15, 2.85, .052)], "black_"),
                                (([(1.62, .54, 1.02), (1.64, .74, .80), (1.72, .90, .20), (1.90, 1.10, .055), (2.35, 1.35, .050), (2.60, 1.70, .050)] + [(2.70 + (.42 - .012 * i) * math.cos(a), 2.15 + (.42 - .012 * i) * math.sin(a), .050 + .0060 * i) for i, a in enumerate(np.linspace(-1.4, 2 * math.pi * 2.6, 34))]), "orange_"))):
        n = 6 * len(P)
        kk = [i / (len(P) - 1) for i in range(len(P))]
        C = [tuple(hermite(kk, [list(p) for p in P], i / (n - 1))) for i in range(n)] if k == 0 else P
        run(M, C, .045, m, 10, .10 if k else 0)
        if k == 0:
            for i in range(4, n - 6, 9):
                a, b = np.array(C[i]), np.array(C[i + 1])
                turnpart(M, [(.0455, -.012), (.0475, -.010), (.0475, .010), (.0455, .012)], tuple(a), unit(vec(*(b - a) * (1, -1, 1))), "yellow_", 14, caps=(False, False))
    e = np.array((-.15, 2.85, .062))
    ax = unit(vec(-1, .10, 0))
    turnpart(M, [(.050, -.04), (.066, -.02), (.066, .06), (.078, .07), (.078, .12), (.052, .14), (.042, .30), (.036, .34), (.030, .34)], tuple(e), ax, "steel", 22)
    run(M, [(e[0] - .04, e[1] - .03, .12), (e[0] - .08, e[1] - .05, .21), (e[0] - .24, e[1] - .05, .20), (e[0] - .27, e[1] - .03, .10)], .013, "red_", 8, .04)
    # gas trolley: two bottles, wheels, gauges, a torch lead
    q = place((-3.15, 1.35, 0), 24)
    for i, m in enumerate(("o2", "red_")):
        c = q(-.13 + .26 * i, 0, .09)
        turnpart(M, [(.09, 0), (.112, .02), (.112, 1.14), (.095, 1.25), (.045, 1.32), (.042, 1.36)], c, Z_, m, 26)
        turnpart(M, [(.030, 1.36), (.030, 1.42), (.022, 1.44)], c, Z_, "brass", 12)
        t = q(-.13 + .26 * i, .05, .09 + 1.41)
        drum(M, t, unit(q.F), .020, .05, "brass", 12, .003)
        for s in (-1, 1):
            g_ = q(-.13 + .26 * i + s * .045, .085, .09 + 1.45)
            turnpart(M, [(0, 0), (.032, 0), (.034, .004), (.034, .020), (.030, .024), (0, .024)], g_, unit(q.F), "brass", 18)
            turnpart(M, [(0, .0245), (.028, .0245)], g_, unit(q.F), "white_", 16, caps=(False, False))
    box(M, (g3(*q(0, .0, .075)), q.X, q.F, q.Z), (.58 * K, .32 * K, .022 * K), "steel", RT, .004 * K, 1)
    for s in (-1, 1):
        run(M, [q(s * .27, -.14, .08), q(s * .27, -.17, .9), q(s * .24, -.24, 1.32), q(-s * .0, -.26, 1.36)], .014, "yellow_", 8, .05)
        turnpart(M, [(.012, -.022), (.085, -.026), (.115, -.022), (.120, 0), (.115, .022), (.085, .026), (.012, .022)], q(s * .335, -.14, .120), q.X, "black_", 28)
    run(M, [q(-.36, -.14, .120), q(.36, -.14, .120)], .012, "steel", 8)
    for z in (.42, .95):
        run(M, [q(-.27, -.16, z), q(-.27, .10, z), q(-.20, .135, z), q(.20, .135, z), q(.27, .10, z), q(.27, -.16, z)], .008, "steel", 6, .03)
    for i, m in enumerate(("blue", "red_")):
        run(M, [q(-.13 + .26 * i, .12, 1.52), q(-.10 + .22 * i, .30, 1.10), q(.10 + .10 * i, .34, .40), q(.30 + .06 * i, .42, .012), q(.62 - .05 * i, .70 + .06 * i, .010), q(.95, .52 + .05 * i, .010), q(1.15, .72 + .02 * i, .012)], .0085, m, 7, .15)
    turnpart(M, [(.012, 0), (.014, .02), (.014, .16), (.008, .20), (.007, .30), (.010, .31), (.004, .34)], q(1.15, .73, .016), unit(q.F * .8 + q.X * .5), "brass", 12)
    # blocks under nothing, a creeper board left on the floor, rags, a cone
    q = place((.55, 2.52, 0), -62)
    for a in ((-.40, -.17), (.40, -.17), (-.40, .17), (.40, .17)):
        turnpart(M, [(.004, -.012), (.022, -.012), (.022, .012), (.004, .012)], q(a[0], a[1], .022), q.X, "black_", 14)
        box(M, (g3(*q(a[0], a[1], .046)), q.X, q.F, q.Z), (.030 * K, .030 * K, .014 * K), "steel", RT, .003 * K, 1)
    box(M, (g3(*q(0, 0, .062)), q.X, q.F, q.Z), (1.0 * K, .42 * K, .018 * K), "red_", RT, .006 * K, 2)
    cushion(M, place(q(-.38, 0, .085), -62), .16, .34, .045, "rag", 1.0, None, 3, (), .002, 10)
    for i, (x, f) in enumerate(((3.45, 1.35),)):
        turnpart(M, [(.16, .035), (.13, .06), (.035, .62), (.028, .64), (0, .64)], (x, f, 0), Z_, "orange_", 24)
        cube(M, x, f, .018, .40, .40, .036, "orange_", .01, 2, yaw=12)
        turnpart(M, [(.1010, .22), (.0840, .32), (.0800, .32)], (x, f, .0), Z_, "white_", 24, caps=(False, False))
    for i, (x, f, w) in enumerate(((-.95, 2.35, 20), (2.0, 2.85, 70))):
        Pt, F, flat = crumpled(.42, .36, 22, 18, (x, f), (.62, .58), .06, w, .03, 30 + i)
        Pt = drop_cloth(Pt, F, [], 26, stiff=4.0, weight=.35, gap=.006, floor=.002, seed=4 + i)
        cloth_part(M, Pt, F, flat, "rag", .003)


def cart(M, S):
    """Rolling tool chest: seven drawers, one pulled out, tools across the top."""
    b = "cart"
    q = place((-1.55, 1.02, 0), -14)
    F = lambda v: g3(*q(*v))
    W, L, z0, h = .92, .52, .16, .78
    box(M, (F((0, 0, z0 + h / 2)), q.X, q.F, q.Z), (W * K, L * K, h * K), "red_", b, .012 * K, 2)
    for sx in (-1, 1):
        for sf in (-1, 1):
            c = q(sx * (W / 2 - .07), sf * (L / 2 - .07), .062)
            turnpart(M, [(.012, -.018), (.056, -.022), (.062, -.014), (.062, .014), (.056, .022), (.012, .018)], c, unit(q.X * .9 + q.F * .3 * sf), "black_", 20, b)
            box(M, (F((sx * (W / 2 - .07), sf * (L / 2 - .07), .125)), q.X, q.F, q.Z), (.07 * K, .09 * K, .07 * K), "steel", b, .008 * K, 1)
    zs, k = z0 + .05, 0
    for hh in (.17, .13, .10, .08, .08, .08):
        out = .22 if k == 3 else (.03 if k == 1 else 0)
        zc = zs + hh / 2
        face(M, S, F((0, L / 2 + .004 + out, zc)), q.X, Z_, (W - .10) * K, (hh - .012) * K, "red_", lambda d: (d.raise_(d.box(0, d.t * .30, d.w * .92, .014 * K), .006, .002), d.paint("trim", d.box(0, d.t * .30, d.w * .92, .014 * K), .9), d.scuffs(3, (.03 * K, .1 * K))), .014 * K, bone=b, bev=.003 * K, step=.3 * K)
        if out > .1:
            for s in (-1, 1):
                box(M, (F((s * (W / 2 - .06), L / 2 + out / 2, zc - .005)), q.X, q.F, q.Z), (.010 * K, out * K, (hh - .03) * K), "steel", b, .001 * K, 1)
            box(M, (F((0, L / 2 + out / 2, zc - hh / 2 + .012)), q.X, q.F, q.Z), ((W - .12) * K, out * K, .004 * K), "steel", b, .001 * K, 1)
            for i in range(9):
                r = .010 + .0016 * i
                turnpart(M, [(r, 0), (r + .001, .002), (r + .001, .040), (r * .6, .041), (r * .6, .025), (0, .025)], q(-.36 + .066 * i + .004 * i, L / 2 + .11, zc - hh / 2 + .015), Z_, "steel", 14, b)
        zs, k = zs + hh, k + 1
    box(M, (F((0, 0, z0 + h + .012)), q.X, q.F, q.Z), ((W + .03) * K, (L + .03) * K, .028 * K), "black_", b, .008 * K, 2)
    run(M, [q(W / 2, -L / 2 + .06, z0 + h - .06), q(W / 2 + .07, -L / 2 + .06, z0 + h - .04), q(W / 2 + .07, L / 2 - .06, z0 + h - .04), q(W / 2, L / 2 - .06, z0 + h - .06)], .013, "steel", 8, .03, b)
    pan_ = lambda d: (d.text("BAY 3", 0, .03 * K, .10 * K, 0, "decal", .18), d.text("PROPERTY OF ODIL", 0, -.07 * K, .024 * K, 0, "decal", .17), d.scuffs(6, (.05 * K, .2 * K)))
    face(M, S, F((-W / 2 - .001, 0, z0 + h * .60)), -q.F if float(np.cross(-q.F, Z_) @ -q.X) > 0 else q.F, Z_, .44 * K, .40 * K, "red_", pan_, .002 * K, bone=b, bev=.0006 * K, step=.3 * K)
    zt = z0 + h + .027
    T = lambda a, c, r_=0: place(q(a, c, zt + .004), -14 + r_)
    spanner(M, T(-.30, .06, 12), .28, bone=b)
    spanner(M, T(-.24, .10, 16), .22, bone=b)
    driver(M, T(-.05, .14, 70), .24, bone=b)
    hammer(M, T(.05, -.05, -25), .34, bone=b)
    pliers(M, T(.20, .13, 35))
    mug(M, q(.36, -.10, zt), "blue", yaw=40, bone=b)
    canister(M, q(-.34, -.15, zt), .045, .20, "yellow_", bone=b, valve=False)
    tablet(M, S, q(.12, -.16, zt + .004), -30, title="KITE 7 LEFT ENGINE", bone=b)


def outer(d):
    """Cladding on the weather side: the number again, rust running from every row of screws."""
    z = lambda v: (v - 5.55) * K
    q = big_three(d, -1.55, 6.05 - 5.55, 4.0, 2.5)
    d.paint("rubber", q, .95, .002)
    d.paint("accent", np.abs(q - .085 * K) - .046 * K, 1.0, .002)
    d.text("HANGAR", 1.14 * K, z(6.62), .46 * K, 0, "decal", .18)
    d.text("KEEP DOORWAY CLEAR", 1.14 * K, z(6.12), .14 * K, 0, "decal", .17)
    d.paint("decal", d.box(1.14 * K, z(6.31), 2.1 * K, .024 * K))
    g = d.rng.uniform
    for zz in (1.55, 3.5, 5.5, 7.5, 9.5):
        for x in np.arange(-3.6, 3.7, .25):
            d.raise_(d.disc(x * K, z(zz), .013 * K), .0012, .0010)
            if g(0, 1) < .34:
                d.runs([(x * K, z(zz))], (.2 * K, 1.3 * K), .018 * K, 1.0)
        d.groove(np.abs(d.y - z(zz + .10)), .010 * K, .0010, .6)
    d.runs([(g(-.5, .5) * d.w, d.t / 2 - .02 * K) for _ in range(60)], (.6 * K, 3.4 * K), .016 * K, .9)
    flake(d, .22, .7, streaks=18)
    d.dents(18, (.06 * K, .26 * K), .012 * K)
    d.scuffs(8, (.15 * K, .6 * K))
    for x, y in ((-2.6, 3.2), (2.4, 5.0)):
        d.scorch(x * K, z(y), .40 * K, .5, 0)
    d.m["tone"] = (.42 + .22 * np.sign(np.sin(np.floor(d.x / K + 4) * 2.4))).astype(np.float32)


def outside(M, S):
    """The weather side of the wall. Seen from there x runs the other way."""
    ribbed(M, S, 0, -.17, 5.55, 7.96, 8.70, "enamel", outer, .25, .055, .012, look="back", seed=61)

    def plinth(d):
        z = lambda v: (v - .60) * K
        for x in (-2, 0, 2):
            d.groove(np.abs(d.x - x * K), .012 * K, .004, .6)
        for x in np.arange(-3.5, 3.6, 1.0):                                   # holes left by the shuttering
            for y in (.25, .95):
                d.sink(d.disc(x * K, z(y), .022 * K), .008, .003)
        d.paint("accent", np.abs(d.y - z(1.08)) - .05 * K, .8, .002)
        g = d.rng.uniform
        d.runs([(g(-.5, .5) * d.w, d.t / 2 - .02 * K) for _ in range(46)], (.2 * K, 1.0 * K), .020 * K, .8)
        for _ in range(9):                                                    # damp creeping up from the ground
            d.paint("stain", blotch(d, g(-3.8, 3.8) * K, z(g(-.05, .18)), g(.25, .6) * K), .42, .22 * K)
        d.paint("scuff", np.abs(d.y - z(.02)) - .10 * K, .6, .08 * K)
        fissures(d, 7, .004)
    pan(M, S, 0, -.17, .60, 7.98, 1.18, "concrete", plinth, .16, "back", bev=.02, step=.4, seed=62)
    prism(M, [(0, 0), (.20, 0), (.20, .05), (0, .12)], BACK, Z_, 7.96, (-3.98, -.16, 1.19), "enamel2", .004)   # drip edge
    for s in (1, -1):                                                         # columns, half of each like on the inside
        beam(M, (s * 3.90, -.30, .02), (s * 3.90, -.30, 9.90), .18, .22, "enamel2", "I", .014, bev=.002)
        for z in np.arange(1.4, 9.8, 1.7):
            cube(M, s * 3.90, -.30, z, .17, .20, .014, "enamel2", .002)
        cube(M, s * 3.86, -.36, .14, .26, .36, .28, "concrete", .02)
    for z in (3.45, 7.45):                                                    # girts
        beam(M, (-3.8, -.27, z), (3.8, -.27, z), .09, .10, "enamel2", "C", .008)
    # steel door out to the apron
    x = 2.55
    cube(M, x, -.33, 1.12, 1.24, .24, 2.26, "enamel2", .012, 2)

    def leaf(d):
        d.raise_(np.abs(d.box(0, 0, d.w - .14 * K, d.t - .16 * K, 0, .03 * K)) - .012 * K, .003, .003)
        d.text("3-B", 0, .52 * K, .24 * K, 0, "decal", .18)
        d.text("ALARMED DOOR", 0, .22 * K, .060 * K, 0, "decal", .17)
        hazard(d, np.abs(d.y + .86 * K) - .10 * K, .20)
        d.scrapes(16, (.1 * K, .5 * K), (.002 * K, .006 * K)), d.dents(5, (.05 * K, .16 * K), .010 * K)
        d.runs([(d.rng.uniform(-.5, .5) * d.w, d.rng.uniform(.2, .5) * d.t) for _ in range(12)], (.2 * K, .9 * K), .012 * K)
    pan(M, S, x, -.452, 1.08, .98, 2.06, "blue", leaf, .03, "back", bev=.004, step=.3, seed=63)
    run(M, [(x + .37, -.48, 1.00), (x + .37, -.55, 1.00), (x + .37, -.55, 1.30), (x + .37, -.48, 1.30)], .014, "steel", 8, .03)
    for z in (.35, 1.10, 1.85):
        drum(M, (x - .50, -.485, z - .06), Z_, .018, .12, "steel", 12, .003)
    cube(M, x, -.62, 2.40, 1.56, .62, .05, "enamel2", .010)
    for s in (-1, 1):
        beam(M, (x + s * .70, -.45, 2.05), (x + s * .70, -.86, 2.37), .05, .05, "enamel2", "box", bev=.004)
    cube(M, x, -.70, 2.345, .80, .10, .055, "dimlamp", .012, 2)
    cube(M, x, -.62, .05, 1.40, .60, .10, "concrete", .014)
    pan(M, S, x - .86, -.19, 1.52, .20, .30, "gun", lambda d: d.bolts(.02 * K, .006 * K), .05, "back", bev=.006)
    pan(M, S, x - .86, -.242, 1.55, .13, .10, "screen", lambda d: (d.paint("glow", -np.ones_like(d.x), .06), d.text("LOCKED", 0, 0, .022 * K, 0, "accent", .18)), .002, "back", bev=.0006, step=.1)
    # caged ladder up to the roof, off the ground so nobody climbs it for fun
    ladder(M, -2.72, -.40, 1.55, 10.75, .46, "yellow_", .30, .020, cage=True, out=-1)
    for z in (1.9, 3.7, 5.5, 7.3, 9.1):
        for e in (-1, 1):
            beam(M, (-2.72 + e * .23, -.17, z), (-2.72 + e * .23, -.40, z), .05, .012, "yellow_", "box", bev=.002)
    pan(M, S, -2.72, -.555, 2.1, .52, 1.0, "enamel2", lambda d: (warn(d, 0, .26, .16), d.text("AUTHORISED", 0, .02 * K, .058 * K, 0, "decal", .18), d.text("CREW ONLY", 0, -.08 * K, .058 * K, 0, "decal", .18), d.bolts(.04 * K, .010 * K)), .012, "back", bev=.002, seed=64)
    # gutter and downpipe
    prism(M, [(0, 0), (.20, 0), (.20, .16), (.185, .16), (.185, .015), (.015, .015), (.015, .16), (0, .16)], BACK, Z_, 7.98, (-3.99, -.17, 9.74), "steel", .003)
    run(M, [(-3.46, -.27, 9.76), (-3.46, -.27, 9.45), (-3.46, -.31, 9.20), (-3.46, -.31, .42), (-3.46, -.44, .22)], .060, "steel", 14, .08)
    turnpart(M, [(.060, 0), (.13, .10), (.13, .20), (.12, .20), (.05, .10)], (-3.46, -.27, 9.55), Z_, "steel", 20)
    for z in (1.6, 3.2, 4.8, 6.4, 8.0):
        turnpart(M, [(.060, -.03), (.070, -.026), (.070, .026), (.060, .03)], (-3.46, -.31, z), Z_, "enamel2", 16, caps=(False, False))
        beam(M, (-3.46, -.17, z), (-3.46, -.26, z), .04, .04, "enamel2", "box", bev=.003)
    # extract vents with hoods, floodlights, cable
    for vx, vz in ((-.75, 2.35), (1.15, 2.95)):
        cube(M, vx, -.26, vz, .96, .16, .72, "steel", .010, 2)
        grille(M, vx, -.345, vz, .88, .64, 7, "enamel2", "back")
        prism(M, [(0, 0), (.30, -.10), (.30, -.085), (0, .02)], BACK, Z_, 1.0, (vx - .5, -.24, vz + .42), "steel", .003)
    for lx in (-1.05, 2.9):
        beam(M, (lx, -.20, 8.72), (lx, -.86, 8.80), .06, .06, "enamel2", "box", bev=.004)
        flood(M, S, (lx, -.92, 8.62), at(0, -.45, -.9), .19, "gun", "dimlamp")
        run(M, [(lx, -.24, 8.70), (lx + .06, -.24, 8.3), (lx + .06, -.24, 7.55)], .014, "black_", 7, .08)
    run(M, [(-3.8, -.24, 7.56), (3.8, -.24, 7.56)], .016, "black_", 7)
    run(M, [(3.35, -.24, 7.56), (3.35, -.24, 1.95)], .016, "black_", 7)
    cube(M, 3.35, -.26, 1.75, .30, .16, .42, "gun", .010, 2)
    pan(M, S, 3.35, -.342, 1.75, .25, .36, "yellow_", lambda d: (warn(d, 0, .07, .11), d.text("400 V", 0, -.09 * K, .046 * K, 0, "rubber", .18), d.bolts(.02 * K, .007 * K)), .006, "back", bev=.002, seed=65)


def build_hangar_wall():
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("hoist", RT, (HX, .62, RAIL + .4), (HX, .62, RAIL + 1.4)), ("hook", "hoist", (HX, 2.1, RAIL + .2), (HX, 2.1, 5.2)), ("cart", RT, (-1.55, 1.02, 0), (-1.55, 1.02, .9)), ("lamp_l", RT, (-3.30, .3, 2.62), (-3.30, .6, 2.62)), ("lamp_r", RT, (.52, .3, 2.62), (.52, .6, 2.62))]
    paints = {"red_": ((.40, .032, .022), (.30, .024, .017)), "yellow_": ((.60, .37, .030), (.48, .28, .022)), "white_": ((.58, .58, .56), (.48, .48, .46)), "black_": ((.030, .030, .032), (.020, .020, .022)), "orange_": ((.62, .16, .020), (.50, .12, .015)), "kickp": ((.165, .180, .185), (.120, .133, .138)), "enamel2": ((.100, .115, .125), (.074, .086, .095)), "o2": ((.052, .056, .060), (.040, .043, .046))}
    return build_place("Hangar Wall", 4.6, {"hangar_shell": structure, "hangar_fittings": lambda M, S: (fittings(M, S), hoist(M, S)), "hangar_floor": lambda M, S: (floor_things(M, S), cart(M, S)), "hangar_outside": outside}, bones, res=1000, use=("concrete", "screen"), paints=paints,
                       lamps_={"redlamp": (1.0, .10, .03), "dimlamp": (.95, .72, .42)}, screen=((.25, .80, .95), (1.0, .22, .08)), cloths=dict(rag=((.230, .085, .060), (.320, .130, .095))),
                       paint=((.300, .325, .330), (.225, .248, .254)), second=((.165, .180, .185), (.120, .133, .138)), accent=((.600, .370, .030), (.480, .280, .022)), mark=(.560, .565, .545), aged=(.36, .36, .34), wear=.010, grime=.9, dusty=.30)


if __name__ == "__main__":
    finish(build_hangar_wall(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
