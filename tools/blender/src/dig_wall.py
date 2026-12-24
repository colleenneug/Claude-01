# ============================================================================
#  EXCAVATION WALL  (id: dig_wall)   Erebus III, the Dig Site, 8 m wide
#  Tan rock cut back in three steps, tooth marks of the machines still in it,
#  a curve of something that is not rock coming out of the second step. Rusty
#  scaffold, a conveyor full of spoil, work lamps, dust over everything.
#  Bones: root, belt_top, belt_foot (rollers), barrow
# ============================================================================
# needs: cyber
# needs: stone
# needs: cars
ID = "dig_wall"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
STEPS = [(0.0, 2.05, .10), (2.05, 3.95, -1.45), (3.95, 5.90, -2.95)]          # bottom, top, where its face stands
A, B = np.array((2.95, 3.05, .62)), np.array((1.55, -1.05, 4.62))             # conveyor: foot and head


def cut_rock(M, S):
    g = np.random.default_rng(3)
    for k, (z0, z1, f) in enumerate(STEPS):
        wall = lambda a, o, z, f=f: (-4.0 + a, f + o + .10 * math.sin(a * .9 + k), z)
        out = lambda a, z, k=k, z0=z0: .10 - .15 * (z - z0) + .16 * math.sin(a * .8 + 2 * k) + .04 * math.sin(a * 13 + z * 3)
        strata(M, wall, 8.0, beds_between(z0 - (.05 if k else 0), z1, .34, 20 + k), "rock", out, 1.9, (.45, 2.4), .075, .050, .18, lambda a: .035 * a - .14, .05, 30 + k, cell=.24, back=True)
        back = STEPS[k + 1][2] if k < 2 else -4.3
        hi = lambda x, y, z1=z1, back=back, k=k: z1 + .035 * (x + 4) - .14 + .05 + .05 * fbm(np.array([[x * 1.4, y * 1.4, k]], float), 4, 5)[0] + .38 * math.exp(-max(0, y - back - .10) / .26) * (.6 + .4 * math.sin(x * 1.7 + k))
        ed = lambda u, v, f=f, back=back, k=k: (-4 + 8 * u, back - .25 + (f - .10 - back + .25 + .08 * math.sin(u * 21 + k) + .05 * math.sin(u * 47)) * v)
        field(M, -4, 4, 0, 1, hi, "sand", 46, 12, base=z1 - .3, edge=ed)
        talus(M, 26, lambda g, back=back, z1=z1, f=f: (lambda x: (x, back + .15 + abs(g.normal(0, .28)), z1 + .035 * (x + 4) - .02))(g.uniform(-3.9, 3.9)), (.05, .30), seed=40 + k)
    hi = lambda x, y: .04 + .07 * fbm(np.array([[x * .8, y * .8, 3]], float), 4, 8)[0] + .55 * math.exp(-max(0, y - .15) / .42) * (.55 + .45 * math.sin(x * 1.3 + 1)) + .75 * math.exp(-(((x - 2.9) / .9) ** 2 + ((y - 3.6) / .7) ** 2))
    ed = lambda u, v: (-4.05 + 8.1 * u, -.4 + (4.75 + .22 * math.sin(u * 13)) * v)
    field(M, -4, 4, 0, 1, hi, "sand", 54, 32, base=-.12, edge=ed)
    M.floor = hi
    talus(M, 52, lambda g: (g.uniform(-3.9, 3.9), .35 + abs(g.normal(0, .65)), .12), (.05, .42), seed=51)
    talus(M, 40, lambda g: (g.normal(2.9, .5), g.normal(3.5, .35), .55), (.05, .22), seed=52)
    for i, (x, f, s) in enumerate(((-3.3, .95, .75), (.45, .8, .55), (3.6, .75, .85))):
        boulder(M, (x, f, s * .25), s, 60 + i)


def relic(M, S):
    """What they were digging for: the rim of something huge, ribbed and dark, still asleep apart from one vein."""
    c, R = np.array((-1.9, -2.05, 1.55)), 2.15
    P = [(*(c + (R * math.sin(rad(a)), .55 + .30 * math.cos(rad(a)), R * math.cos(rad(a)))), r) for a, r in zip(np.linspace(-62, 58, 9), (.30, .34, .37, .38, .38, .37, .34, .30, .24))]
    s = Strand(P, front=(0, .8, .6), flat=(1, 1, .8), n=26)
    core_of(M, s, seg=18, n=30)
    armour(M, s, .50, seed=5, span=100, th=.040, lift=.05, ridge=.10, songs=.9, lit=.35, step=.15, thorns=0)
    for i in range(5):
        a = rad(-44 + 22 * i)
        o = c + (R * .98 * math.sin(a), .80, R * .98 * math.cos(a))
        e = c + (R * .62 * math.sin(a), .62, R * .62 * math.cos(a))
        horn(M, [(0, tuple(g3(*o)), .07 * K, .15 * K, .15 * K), (.5, tuple(g3(*((o + e) / 2 + (0, .14, 0)))), .06 * K, .12 * K, .12 * K), (1, tuple(g3(*(e + (0, -.25, 0)))), .02 * K, .05 * K, .05 * K)], "xsteel", RT, 10, 9)


def conveyor(M, S):
    d = (B - A) / np.linalg.norm(B - A)
    side = np.cross(d, (0, 0, 1.0))
    side /= np.linalg.norm(side)
    up = np.cross(side, d)
    if up[2] < 0:
        up = -up
    L = float(np.linalg.norm(B - A))
    q = lambda s, a, h: tuple(A + d * s + side * a + up * h)
    W = .36
    for s in (-1, 1):                                                         # lattice frame
        for h in (-.05, -.42):
            beam(M, q(0, s * (W + .06), h), q(L, s * (W + .06), h), .05, .07, "rusty", "box", up=up * np.array((1, -1, 1)))
        n = 12
        for i in range(n):
            run(M, [q(L * i / n, s * (W + .06), -.42 if i % 2 else -.05), q(L * (i + 1) / n, s * (W + .06), -.05 if i % 2 else -.42)], .016, "rusty", 6)
            run(M, [q(L * i / n, s * (W + .06), -.05), q(L * i / n, s * (W + .06), -.42)], .014, "rusty", 6)
        for i in range(6):                                                    # skirt boards
            box(M, (g3(*q(L * (i + .5) / 6, s * (W + .02), .13)), unit(vec(*(d * (1, -1, 1)))), unit(vec(*(side * (1, -1, 1)))), unit(vec(*(up * (1, -1, 1))))), ((L / 6 - .02) * K, .02 * K, .20 * K), "yellow_", RT, .003 * K, 1)
    for i in range(13):
        run(M, [q(L * i / 12, -W - .06, -.42), q(L * i / 12, W + .06, -.42)], .014, "rusty", 6)
    ax = unit(vec(*(side * (1, -1, 1))))
    for s_, b in ((-.02, "belt_foot"), (L + .02, "belt_top")):
        turnpart(M, [(0, -W - .10), (.05, -W - .10), (.05, -W), (.155, -W + .01), (.165, 0), (.155, W - .01), (.05, W), (.05, W + .10), (0, W + .10)], q(s_, 0, -.145), ax, "steel", 22, b)
    for i in range(1, 12):                                                    # carrying rollers, dished, and the return ones
        for a, t in ((-.24, 24), (0, 0), (.24, -24)):
            c = q(L * i / 12, a, .005 + abs(a) * .16 - .035)
            x = unit(ax * math.cos(rad(t)) - unit(vec(*(up * (1, -1, 1)))) * math.sin(rad(t)))
            turnpart(M, [(0, -.115), (.035, -.11), (.035, .11), (0, .115)], c, x, "steel", 10, caps=(False, False))
        if i % 3 == 0:
            turnpart(M, [(0, -W), (.035, -W), (.035, W), (0, W)], q(L * i / 12, 0, -.36), ax, "steel", 10, caps=(False, False))
    ring = []                                                                 # the belt: one closed loop, sagging between rollers
    for s_ in np.linspace(0, L, 40):
        ring.append((s_, .03 - .012 * math.sin(math.pi * s_ / (L / 12)) ** 2, 1))
    for a in np.linspace(80, -80, 7):
        ring.append((L + .02 + .18 * math.cos(rad(a)), -.145 + .18 * math.sin(rad(a)), 0))
    for s_ in np.linspace(L, 0, 22):
        ring.append((s_, -.325, 0))
    for a in np.linspace(-100, -260, 7):
        ring.append((-.02 + .18 * math.cos(rad(a)), -.145 + .18 * math.sin(rad(a)), 0))
    V, F, uv = [], [], []
    cs = np.linspace(-W + .03, W - .03, 9)
    for s_, h, dish in ring:
        for a in cs:
            V.append(g3(*q(s_, a, h + dish * .16 * max(0, abs(a) - .10))))
    n, w = len(ring), len(cs)
    acc = 0
    for i in range(n):
        j = (i + 1) % n
        l = float(np.linalg.norm(V[i * w + 4] - V[j * w + 4]))
        for k in range(w - 1):
            F.append([i * w + k, i * w + k + 1, j * w + k + 1, j * w + k])
            uv.append([(cs[k] * K, acc), (cs[k + 1] * K, acc), (cs[k + 1] * K, acc + l), (cs[k] * K, acc + l)])
        acc += l
    M.add(V, F, uv, "hose", RT)
    g = np.random.default_rng(7)
    for i in range(110):                                                      # spoil still lying on it
        s_ = g.uniform(.1, L - .1)
        r = g.uniform(.05, .20) * (.6 + .4 * g.uniform())
        brokenpiece(M, q(s_, g.normal(0, .11), .05 + r * .3), (r, r * .85, r * .7), "rock", g, g.uniform(0, 360), n=10)
    P = [q(s_, 0, .03) for s_ in np.linspace(.05, L - .05, 26)]
    R = []
    for i, s_ in enumerate(np.linspace(.05, L - .05, 26)):
        h = .10 * (.55 + .45 * math.sin(i * 1.3)) * min(1, i / 2, (25 - i) / 2)
        R.append([g3(*q(s_, a, z)) for a, z in ((-.26, .045), (-.14, .04 + h * .7), (0, .04 + h), (.14, .04 + h * .7), (.26, .045), (0, .02))])
    grid_tube(M, R, "sand", RT)
    for s_ in (.30, .62, .93):                                                # legs down to whichever step is below
        for a in (-1, 1):
            p = np.array(q(L * s_, a * (W + .06), -.42))
            ground = 0 if p[1] > .2 else 2.05 if p[1] > -1.35 else 3.95
            beam(M, tuple(p), (p[0] + a * .10, p[1], ground + .02), .07, .07, "rusty", "box")
            cube(M, p[0] + a * .10, p[1], ground + .05, .26, .26, .03, "steel", .004)
        p, r = np.array(q(L * s_, -W - .06, -.42)), np.array(q(L * s_, W + .06, -.42))
        z = max(0 if p[1] > .2 else 2.05 if p[1] > -1.35 else 3.95, 0)
        run(M, [(p[0] - .05, p[1], z + (p[2] - z) * .25), (r[0] + .05, r[1], z + (p[2] - z) * .8)], .02, "rusty", 6)
    # hopper at the foot, motor at the head
    x, f, z = A + (0, .10, .0)
    for s, (w0, w1) in enumerate(((.95, .5),)):
        R = [[g3(x + sx * w_ / 2, f + .15 + sf * w_ * .42, zz) for sx, sf in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w_, zz in ((.55, z + .12), (1.15, z + .72), (1.19, z + .74), (1.19, z + .80), (1.12, z + .80), (.50, z + .16))]
        grid_tube(M, R, "yellow_", RT, (False, False))
    q_ = q(L - .35, W + .28, -.10)
    turnpart(M, [(0, -.24), (.12, -.24), (.14, -.20), (.14, .16), (.10, .20), (.05, .24), (0, .24)], q_, ax, "blue", 18)
    for i in range(8):
        a = rad(45 * i)
        turnpart(M, [(.146, -.18), (.158, -.18), (.158, .14), (.146, .14)], q_, ax, "blue", 24, caps=(False, False)) if i == 0 else None


def gear(M, S):
    z1, z2, z3 = 2.05, 3.95, 5.9
    scaffold(M, S, -3.75, -.35, -.05, 1.15, 0, (1.95, 3.75), 1.7, "rusty", foot=lambda x, f: .06 if f > .5 else .34, seed=6)
    ladder(M, -3.95, .62, .05, 3.0, .40, "yellow_", .30, .018, yaw=90)
    ladder(M, -.62, .95, 1.95, 4.75, .40, "yellow_", .30, .018)
    ladder(M, .62, -1.28, 2.05, 4.75, .42, "rusty", .30, .020)
    ladder(M, 3.35, -2.78, 3.95, 6.9, .42, "rusty", .30, .020)
    handrail(M, [(-.1, -1.55, 4.10), (-3.9, -1.55, 3.95)], 1.05, "rusty", 1.3, .020)
    tripod_lamp(M, S, (-.05, 2.55, .06), (-.55, -1, .28), 1.75, heads=2)
    tripod_lamp(M, S, (3.35, -.55, 2.22), (-.8, -1, .3), 1.4)
    light_string(M, [(-3.95, 1.05, 5.0), (-2.05, 1.12, 4.95), (-.35, 1.12, 4.95), (.75, -1.35, 4.95), (3.9, -1.6, 5.2)], 1, .30)
    for x, f, z, a in ((-3.6, -2.75, 5.0, (.4, 1, -.5)), (3.75, -2.70, 5.35, (-.5, 1, -.7))):
        flood(M, S, (x, f, z), a, .16, "gun", "warm")
    # survey grid over the find
    for i in range(5):
        x = -3.3 + .62 * i
        run(M, [(x, -1.36, 2.15), (x, -1.30, 2.62)], .010, "wood_z", 5)
    for h in (2.38, 2.58):
        run(M, [(-3.35, -1.32, h), (-.78, -1.32, h)], .004, "red_", 4)
    for i, x in enumerate((-2.98, -1.74, .15)):
        pan(M, S, x, -1.28, 2.62, .16, .11, "yellow_", lambda d, i=i: d.text("E%d" % (4 + i), 0, 0, .07 * K, 0, "cut"), .003, bev=.0008)
    # barrow, spades, pick, crates, sieve
    b = place((1.25, 2.55, .06), -38, 0, 0)
    R = [[g3(*b(sx * w, sf * l + .05, z)) for sx, sf in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, l, z in ((.20, .24, .34), (.34, .42, .66), (.355, .435, .665), (.355, .435, .68), (.33, .41, .68), (.19, .23, .36))]
    grid_tube(M, R, "red_", "barrow", (False, False))
    grid_tube(M, [[g3(*b(sx * w, sf * l + .05, z)) for sx, sf in ((-1, -1), (0, -1.1), (1, -1), (1.1, 0), (1, 1), (0, 1.1), (-1, 1), (-1.1, 0))] for w, l, z in ((.26, .32, .56), (.20, .25, .70), (.08, .1, .80))], "sand", "barrow")
    turnpart(M, [(0, -.03), (.05, -.04), (.13, -.03), (.17, -.045), (.19, 0), (.17, .045), (.13, .03), (.05, .04), (0, .03)], b(0, .62, .19), b.X, "hose", 20, "barrow")
    for s in (-1, 1):
        run(M, [b(s * .05, .62, .19), b(s * .20, .20, .36), b(s * .28, -.40, .46), b(s * .29, -.95, .52)], .017, "steel", 7, .06, bone="barrow")
        run(M, [b(s * .29, -.86, .51), b(s * .29, -1.0, .525)], .024, "hose", 8, bone="barrow")
        run(M, [b(s * .26, -.25, .43), b(s * .27, -.34, .02), b(s * .27, -.20, .02)], .015, "steel", 6, .04, bone="barrow")
    for i, (x, f, lean_) in enumerate(((-.05, 1.05, 10), (.12, 1.0, 14))):
        t = place((x + .1, f + .15, .08), 10 * i, -lean_, 4)
        run(M, [t(0, 0, .28), t(0, 0, 1.15)], .017, "wood_z", 8)
        run(M, [t(-.07, 0, 1.20), t(.07, 0, 1.20)], .015, "wood", 8)
        R = [[g3(*t(sx * w, y + .010 * k, z)) for sx, y, k in ((-1, .02, 0), (0, 0, 0), (1, .02, 0), (1, .02, 1), (0, 0, 1), (-1, .02, 1))] for w, z in ((.03, .0), (.10, .07), (.115, .26), (.10, .30), (.02, .34))]
        grid_tube(M, R, "steel", RT)
    k = place((-.95, 2.35, .12), 55, 78, 0)
    run(M, [k(0, 0, 0), k(0, 0, .90)], .020, "wood_z", 8)
    horn(M, [(0, tuple(g3(*k(-.36, 0, .78))), .006 * K, .010 * K, .010 * K), (.5, tuple(g3(*k(0, 0, .90))), .026 * K, .026 * K, .026 * K), (1, tuple(g3(*k(.36, 0, .78))), .006 * K, .012 * K, .012 * K)], "steel", RT, 8, 11)
    crate(M, S, (-2.35, 1.85, .05), .95, .60, .52, -16, "enamel", [("SPECIMEN 4", 0, .06, .075), ("FRAGILE", 0, -.10, .055)], "yellow_")
    crate(M, S, (-2.30, 1.88, .58), .60, .45, .34, 12, "wood", [("DIG SITE", 0, 0, .070)])
    crate(M, S, (-3.25, 2.25, .05), .72, .52, .46, 22, "wood", [("EREBUS III", 0, 0, .065)])
    hardhat(M, (-2.30, 1.90, .93), 160, "yellow_", 0)
    for i, (x, f, z) in enumerate(((2.05, -.70, z1 + .12), (2.45, -.95, z1 + .12))):
        turnpart(M, [(0, 0), (.12, 0), (.13, .02), (.155, .27), (.165, .275), (.165, .295), (.15, .295), (.122, .03), (0, .03)], (x, f, z), Z_, ("blue", "steel")[i], 20, caps=(False, False))
        turnpart(M, [(.135, .20), (.08, .24), (0, .25)], (x, f, z), Z_, "sand", 16)
    coil(M, (.75, 1.75, .10), .26, .020, 5, "yellow_")
    pan(M, S, 3.35, .62, 1.55, .95, .55, "yellow_", lambda d: (warn(d, -.31, 0, .15, "cut"), d.text("KEEP OFF", .13 * K, .09 * K, .095 * K, 0, "cut"), d.text("THE BELT", .13 * K, -.08 * K, .095 * K, 0, "cut")), .012)
    for x in (3.02, 3.68):
        run(M, [(x, .60, .1), (x, .60, 1.82)], .022, "steel", 8)


def build_dig_wall():
    d = (B - A) / np.linalg.norm(B - A)
    bones = [(RT, None, (0, 0, 0), (0, 0, 1)), ("belt_foot", RT, tuple(A), tuple(A + (0, 0, .3))), ("belt_top", RT, tuple(B), tuple(B + (0, 0, .3))), ("barrow", RT, (1.25, 2.55, .1), (1.25, 2.55, .6))]
    return build_place("Excavation Wall", 4.6, {"dig_rock": lambda M, S: (cut_rock(M, S), relic(M, S)), "dig_gear": lambda M, S: (conveyor(M, S), gear(M, S))}, bones, res=720, use=("rock", "sand", "wood", "wood_z", "rusty"),
                       paints={"yellow_": ((.50, .32, .060), (.39, .24, .040)), "red_": ((.36, .070, .040), (.27, .048, .030))}, settle=(.80, (.46, .345, .215)), dusty=.80, dustcol=(.46, .345, .215), dirt=(.26, .185, .110),
                       alien=dict(scale=.8, dusty=.75, dust=(.40, .30, .19)), rock=((.190, .112, .058), (.330, .215, .118), (.078, .044, .024)), strata=.85, cap=(.44, .325, .20), sandc=((.34, .235, .135), (.44, .32, .195), (.16, .105, .060)), paint=((.110, .150, .095), (.080, .112, .070)))


if __name__ == "__main__":
    finish(build_dig_wall(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
