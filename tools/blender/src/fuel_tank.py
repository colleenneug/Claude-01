# ============================================================================
#  FUEL TANK  (id: fuel_tank)   ball-shaped propellant store, 10 m tall
#  Welded sphere on eight steel legs with cross bracing, a stair-ladder to the
#  crown, pipes, valves and hazard markings; white paint peeling, rust running.
#  Bone: root
# ============================================================================
ID = "fuel_tank"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
CZ, R0, LEGS = 5.35, 3.75, 8


def gore(i, row):
    """One welded steel plate of the ball."""
    def art(d):
        g = d.rng.uniform
        d.m["tone"] = np.full_like(d.x, g(.25, .75))
        d.weld([(-d.w / 2, d.t / 2 - .008 * K), (d.w / 2, d.t / 2 - .008 * K)], .016 * K)
        d.weld([(d.w / 2 - .008 * K, -d.t / 2), (d.w / 2 - .008 * K, d.t / 2)], .016 * K)
        if row == 2:
            hazard(d, np.abs(d.y + .30 * K) - .17 * K, .46)
        if row == 3:                                                          # lettering runs across four plates; every plate draws its share
            o = (1.5 - i % 4) * d.w
            if (i // 4) % 2 == 1:
                d.text("LOX-04", o, .16 * K, .84 * K, 0, "decal", .18)
                d.text("KOUROU FUEL FARM   1 200 M3", o, -.62 * K, .15 * K, 0, "decal", .15)
            else:
                d.text("OXIDISER", o, .02 * K, .40 * K, 0, "decal", .17)
                d.text("NO SMOKING WITHIN 50 M", o, -.46 * K, .15 * K, 0, "decal", .15)
                if i % 4 in (0, 3):
                    warn(d, .1 if i % 4 == 0 else -.1, .10, .34)
        flake(d, (.60, .54, .46, .40, .52, .50)[row] + g(-.07, .10), .50, streaks=8)
        d.runs([(g(-.5, .5) * d.w, d.t / 2 - .02 * K) for _ in range(13)], (.35 * K, 1.6 * K), .034 * K, 1.0)
        d.dents(3, (.08 * K, .22 * K), .010 * K)
    return art


def ball(M, S):
    G = Globe(g3(0, 0, CZ), R0 * K)
    rows = [(-88, -62, 8), (-62, -34, 12), (-34, -4, 16), (-4, 30, 16), (30, 62, 12), (62, 88, 8)]
    solid(M, G, -88, 88, 26, "steel", RT, 48, (-180, 180), off=-.0012)
    for j, (a, b, n) in enumerate(rows):
        for i in range(n):
            u0 = -180 + 360 * i / n + (0 if j % 2 else 180 / n)
            e = .16
            plate(M, G, (a + e, b - e), (u0 + e / math.cos(rad((a + b) / 2)), u0 + 360 / n - e / math.cos(rad((a + b) / 2))), -.0006, .030 * K, "enamel", RT, bev=.008 * K, step=.62 * K, lip=.004, art=gore(i, j), seed=100 * j + i)
    # equator ring beam, crown hatch with rail, bottom outlet
    ring = lambda r, z, n=48: [(r * math.sin(a), r * math.cos(a), z) for a in np.linspace(0, 2 * math.pi, n + 1)]
    for z, r in ((CZ - .30, R0 + .055),):
        grid_tube(M, [[g3(*(vec(p[0], p[1], 0) * (1 + q[0] / r) + vec(0, 0, z + q[1]))) for q in ((-.05, -.09), (.10, -.09), (.10, .09), (-.05, .09))] for p in ring(r, 0)], "steel", RT, (False, False))
    drum(M, (0, 0, CZ + R0 - .10), Z_, .62, .34, "enamel", 28, .03)
    drum(M, (0, 0, CZ + R0 + .24), Z_, .70, .06, "steel", 28, .012)
    bolts_on(M, [(.62 * math.cos(a), .62 * math.sin(a), CZ + R0 + .30) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], Z_, .026, .026)
    for x, h in ((-.24, .46), (.26, .34)):                                      # relief valves
        turnpart(M, [(.05, 0), (.05, h), (.09, h), (.09, h + .06), (.06, h + .08), (.06, h + .20), (.10, h + .22), (.10, h + .26)], (x, .10, CZ + R0 + .30), Z_, "steel", 14)
        run(M, [(x, .10, CZ + R0 + .30 + h + .14), (x, .10 + .30, CZ + R0 + .30 + h + .14), (x, .40, CZ + R0 + .30 + h - .02)], .035, "red_", 10, .08)


def leg_at(i):
    a = 2 * math.pi * (i + .5) / LEGS
    return (R0 * .985 * math.sin(a), R0 * .985 * math.cos(a)), a


def frame(M, S):
    foot = [leg_at(i)[0] for i in range(LEGS)]
    for i, (x, f) in enumerate(foot):
        a = leg_at(i)[1]
        run(M, [(x, f, .22), (x, f, CZ + .15)], .135, "enamel", 16, ends=(False, True))
        turnpart(M, [(.142, 0), (.142, .62), (.137, .64)], (x, f, .24), Z_, "blue", 16)          # hazard-yellow base sleeve
        cube(M, x, f, .10, .86, .86, .20, "concrete", .03, yaw=-math.degrees(a))
        cube(M, x, f, .215, .52, .52, .035, "steel", .006, yaw=-math.degrees(a))
        X, F, Z = turn(-math.degrees(a))
        bolts_on(M, [(x + X[0] * p * .20 + F[0] * q * .20, f - X[1] * p * .20 - F[1] * q * .20, .232) for p in (-1, 1) for q in (-1, 1)], Z_, .028, .030)
        for k in range(4):                                                    # gussets
            b = a + rad(45 + 90 * k)
            n = at(math.sin(b), math.cos(b), 0)
            prism(M, [(0, 0), (.13, 0), (0, .26)], n, Z_, .016, (x + .12 * math.sin(b), f + .12 * math.cos(b), .235), "steel", .003)
        prism(M, [(-.24, 0), (.24, 0), (.16, .95), (-.16, .95)], at(math.cos(a), -math.sin(a), 0), Z_, .05, (x * .985, f * .985, CZ - .62), "steel", .01)   # saddle plate
        # bracing to the next leg
        x2, f2 = foot[(i + 1) % LEGS]
        if i != LEGS - 1:                                                     # the pipes need one free bay (front)
            run(M, [(x, f, .95), (x2, f2, 3.55)], .032, "steel", 8)
            run(M, [(x, f, 3.55), (x2, f2, .95)], .032, "steel", 8)
            m = ((x + x2) / 2, (f + f2) / 2, 2.25)
            n = at(math.sin(a + math.pi / LEGS), math.cos(a + math.pi / LEGS), 0)
            drum(M, m, n, .13, .02, "steel", 12, .003)
            for z in (.95, 3.55):
                for (px, pf), (qx, qf) in (((x, f), (x2, f2)),):
                    for s, (ax_, af) in ((1, (px, pf)), (-1, (qx, qf))):
                        d = unit(vec(qx - px, qf - pf, 0)) * s * .17
                        drum(M, (ax_ + d[0], af + d[1], z), n, .10, .02, "steel", 8, .003)
        run(M, [(x, f, 3.75), (x2, f2, 3.75)], .055, "steel", 10)
    # ladder up the side, over the shoulder, with hoops
    a = math.pi / 2 - .42
    ladder(M, (R0 + .42) * math.sin(a), (R0 + .42) * math.cos(a), .0, CZ + .3, .46, "blue", .30, .022, True, 1, yaw=math.degrees(-a))
    arc = lambda e, w, up: tuple(vec(0, 0, CZ) + (R0 + up) * vec(math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)) + w * vec(math.cos(a), -math.sin(a), 0))
    es = np.linspace(.08, 1.38, 20)
    for w in (-.27, .27):                                                     # stair over the crown: strings, treads, rails
        run(M, [arc(e, w, .16) for e in es], .024, "blue", 8)
        run(M, [arc(e, w, 1.10) for e in es], .021, "blue", 8)
        run(M, [arc(e, w, .62) for e in es], .015, "blue", 6)
        for e in es[::3]:
            run(M, [arc(e, w, .06), arc(e, w, 1.10)], .018, "blue", 6)
    for e in np.linspace(.10, 1.36, 34):
        p, q = arc(e, -.27, .17), arc(e, .27, .17)
        beam(M, p, q, .17, .018, "steel", "box", up=Z_)
    drum(M, (0, 0, CZ + R0 - .02), Z_, 1.18, .035, "steel", 32, .006)
    handrail(M, [(1.12 * math.sin(b), 1.12 * math.cos(b), CZ + R0 + .01) for b in np.linspace(a + .30, a + 2 * math.pi - .30, 15)], .62, "blue", .5, .020, (.52,))


def pipework(M, S):
    # bottom outlet: nozzle, shut-off valve, elbow, run to the front
    turnpart(M, [(.30, 0), (.30, .55), (.40, .60), (.40, .70)], (0, 0, CZ - R0 - .55), Z_, "steel", 20)
    flange(M, (0, 0, CZ - R0 - .55), Z_, .27, "steel", .12, 12)
    run(M, [(0, 0, CZ - R0 - .40), (0, 0, .62), (0, 4.6, .62)], .17, "enamel", 18, .42)
    for f in (1.3, 3.0, 4.55):
        flange(M, (0, f, .62), MUZZLE, .17, "steel", .09, 10)
    for f in (.8, 2.2, 3.9):
        cube(M, 0, f, .14, .50, .26, .28, "concrete", .02)
        cube(M, 0, f, .35, .30, .10, .18, "steel", .01)
    turnpart(M, [(.17, -.24), (.30, -.18), (.32, 0), (.30, .18), (.17, .24)], (0, 2.62, .62), MUZZLE, "red_", 20)
    drum(M, (0, 2.62, .86), Z_, .19, .10, "steel", 16, .01)
    run(M, [(0, 2.62, .9), (0, 2.62, 1.40)], .030, "steel", 10)
    w = [(.27 * math.cos(b), 2.62 + .27 * math.sin(b), 1.34) for b in np.linspace(0, 2 * math.pi, 25)]
    run(M, w, .020, "red_", 8, ends=(False, False))
    for b in range(3):
        run(M, [(.27 * math.cos(b * 1.047), 2.62 + .27 * math.sin(b * 1.047), 1.34), (-.27 * math.cos(b * 1.047), 2.62 - .27 * math.sin(b * 1.047), 1.34)], .013, "red_", 6)
    # side line with a pump and gauge board
    run(M, [(0, 1.75, .62), (1.55, 1.75, .62), (1.55, 3.4, .62), (1.55, 3.4, 1.9), (1.55, 4.7, 1.9)], .075, "steel", 12, .20)
    turnpart(M, [(0, -.34), (.18, -.33), (.22, -.24), (.22, .10), (.26, .12), (.26, .30), (.12, .34), (.075, .36)], (1.55, 2.6, .62), MUZZLE, "blue", 20)
    for i in range(6):
        cube(M, 1.55, 2.44 + .05 * i, .62, .50, .012, .50, "blue", .003)
    cube(M, 1.55, 2.6, .20, .60, .85, .40, "concrete", .03)
    run(M, [(-.62, 3.7, .0), (-.62, 3.7, 1.55)], .03, "steel", 8)
    run(M, [(-1.42, 3.7, .0), (-1.42, 3.7, 1.55)], .03, "steel", 8)
    pan(M, S, -1.02, 3.73, 1.22, 1.02, .70, "enamel", board, .02, bev=.004)
    cube(M, -1.02, 3.72, 1.22, 1.0, .02, .68, "steel", .004)
    for x in (-1.27, -.98):
        turnpart(M, [(.105, 0), (.105, .055), (.090, .060), (.088, .045), (0, .045)], (x, 3.75, 1.36), MUZZLE, "steel", 20)
        run(M, [(x, 3.735, 1.24), (x, 3.735, .72), (x + .05, 3.6, .50), (0, 3.45, .62)], .010, "steel", 6, .08)
        beam(M, (x, 3.80, 1.36), (x + .055, 3.80, 1.42), .008, .004, "red_", "box", up=MUZZLE)
    # lamps
    for i in (1, 6):
        (x, f), a = leg_at(i)
        run(M, [(x, f, 3.2), (x * 1.09, f * 1.09, 3.42)], .022, "steel", 8)
        flood(M, S, (x * 1.12, f * 1.12, 3.34), at(math.sin(a) * .7, math.cos(a) * .7, -.8), .15)
    # spill, stones
    scatter(M, 26, lambda g: (g.uniform(-4, 4), g.uniform(-3.6, 4.4), .03), (.05, .16), ("concrete", "dark"), 3, .6, 7, 1)


def board(d):
    sign(d, [("DANGER", .22, .20, .10), ("LIQUID OXYGEN", 0, -.12, .065), ("NO SMOKING  NO OIL", 0, -.22, .042)], "rubber", "rubber")
    d.paint("accent", np.abs(d.y + .295 * K) - .02 * K)
    d.dents(3, (.03 * K, .08 * K), .004 * K)
    d.drips(5, .02 * K)


def build_fuel_tank():
    return build_place("Fuel Tank", 5.0, {"tank_ball": ball, "tank_steel": lambda M, S: (frame(M, S), pipework(M, S))}, res=1100, use=("concrete",), paints={"red_": ((.46, .035, .022), (.33, .022, .016))},
                       paint=((.640, .635, .600), (.520, .515, .480)), aged=(.60, .56, .46), second=((.600, .350, .025), (.480, .270, .020)), accent=((.640, .390, .030), (.520, .300, .022)), mark=(.040, .075, .130), mark2=(.05, .05, .05),
                       wear=.022, grime=.95, dust=.15, streak=(.75, (.235, .110, .045)), dusty=.30)


if __name__ == "__main__":
    finish(build_fuel_tank(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
