# ============================================================================
#  RADIO TELESCOPE DISH  (id: radio_dish)   12 m across, 15 m tall
#  White panelled bowl on a turning steel mount: concrete footing, azimuth
#  ring, fork with gear sectors, ribbed back, receiver cabin on three legs,
#  cage ladder, walkway, cables. Dirt and rust run down from every joint.
#  Bones: root, turn (left and right), tilt (up and down)
# ============================================================================
ID = "radio_dish"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
R, FOC, ELEV, AXZ = 6.0, 4.7, 47.0, 7.6                                         # rim, focal length, angle above the horizon, height of the tilt axis
HUBO = 1.55                                                                    # from the tilt axis to the bottom of the bowl
A2 = np.array((0, math.cos(rad(ELEV)), math.sin(rad(ELEV))))                    # where it looks (x, front, up)
V2 = np.array((0, -math.sin(rad(ELEV)), math.cos(rad(ELEV))))                   # up along the bowl
O2 = np.array((0, 0, AXZ)) + A2 * HUBO
B2 = lambda v: np.array((v[0], -v[1], v[2]), float)
sag_ = lambda r: r * r / (4 * FOC)


def D(x, v, a):
    """Place in the bowl's own frame: right, up along it, out along its axis."""
    return tuple(O2 + np.array((x, 0, 0)) + V2 * v + A2 * a)


class Bowl:
    """t: distance from the middle, u: degrees round."""

    def __init__(self, back=False, off=0.0):
        self.k, self.off = -1.0 if back else 1.0, off

    def P(self, t, u):
        a = rad(u) * self.k
        return g3(*D(t * math.cos(a), t * math.sin(a), sag_(t) + self.off))

    def N(self, t, u):
        a = rad(u) * self.k
        s = -t / (2 * FOC)
        n = np.array((math.cos(a) * s, 0, 0)) + V2 * math.sin(a) * s + A2
        return unit(B2(n)) * self.k

    def C(self, t, u):
        return self.P(t, u) - self.N(t, u)


def downhill(d, ang, n, length, width, v=.8):
    """Rusty water: runs down the bowl whichever way this panel is turned. ang: where the panel sits, degrees round."""
    g = d.rng.uniform
    dx, dy = -math.cos(rad(ang)), -math.sin(rad(ang))
    m = np.zeros_like(d.x)
    for _ in range(n):
        sx, sy = g(-.5, .5) * d.w, g(-.5, .5) * d.t
        if g(0, 1) < .7:                                                      # most of it starts at a seam
            sy = (.49 if dy < 0 else -.49) * d.t
        L, w = g(*length) * K, g(*width) * K
        q, r = (d.x - sx) * dx + (d.y - sy) * dy, (d.x - sx) * dy - (d.y - sy) * dx
        k = np.clip(q / L, 0, 1)
        r = r + w * .5 * np.sin(q / K * 9 + sx)
        m = np.maximum(m, (q > 0) * (1 - k) ** .8 * np.exp(-(r / (w * (1 - .6 * k))) ** 2) * g(.4, 1))
    d.m["run"] = np.maximum(d.m.get("run", 0), (m * v).astype(np.float32))


def petal(ring, i, m):
    def art(d):
        g = d.rng.uniform
        d.groove(np.abs(d.rim - .010 * K), .004 * K, .0012, .5)
        d.bolts(.055 * K, .012 * K)
        downhill(d, 360 / m * (i + .5), 7 + int(4 * d.w / K), (.25, 1.3), (.010, .045), .95)
        flake(d, .09, .5, streaks=0)
        d.stain(g(-.4, .4) * d.w, g(-.4, .4) * d.t, g(.2, .6) * K, .55)
        d.m["tone"] = np.full_like(d.x, g(.2, .8)) + (noise2(d, .6) - .5) * .4
        if g(0, 1) < .12:                                                     # hail and stray shot
            for _ in range(4):
                q = blotch(d, g(-.4, .4) * d.w, g(-.4, .4) * d.t, g(.015, .04) * K)
                d.sink(q, .006, .01), d.paint("trim", q, .9)
    return art


def bowl(M, S):
    b = "tilt"
    front, rear = Bowl(), Bowl(True, -.045)
    n = 0
    for k, (r0, r1, m) in enumerate(((.42, 1.75, 8), (1.75, 3.2, 12), (3.2, 4.65, 24), (4.65, 6.0, 24))):
        for i in range(m):
            a0, a1 = 360 / m * i, 360 / m * (i + 1)
            gap = math.degrees(.0055 / r1)
            n += 1
            lost = (k == 3 and i in (14,))                                    # a panel the wind took
            if lost:
                continue
            plate(M, front, (r0 + .0055, r1 - .0055), (a0 + gap, a1 - gap), 0, .022 * K, "enamel", b, bev=.006 * K, step=.42 * K, lip=.02 * K, art=petal(k, i, m), seed=200 + n)
            if k > 0:
                plate(M, rear, (r0 + .008, r1 - .008), (-a1 + gap, -a0 - gap), 0, .010 * K, "gun", b, bev=.004 * K, step=.7 * K, lip=.01 * K, art=lambda d: (d.runs([(d.rng.uniform(-.5, .5) * d.w, d.t * .3) for _ in range(4)], (.2 * K, .8 * K), .02 * K, .6), d.stain(0, 0, .4 * K, .5)), seed=300 + n)
    ring = lambda r, a, m=49: [D(r * math.cos(t), r * math.sin(t), a) for t in np.linspace(0, 2 * math.pi, m)]
    run(M, ring(R + .01, sag_(R) - .01, 73), .055, "enamel", 8, bone=b, ends=(False, False))                                  # rolled rim
    # back structure: hub drum, 16 ribs of lattice, three hoops
    ax = B2(A2)
    turnpart(M, [(.55, -.95), (1.15, -.90), (1.20, -.84), (1.20, -.10), (1.15, -.04), (.60, -.02)], D(0, 0, 0), ax, "enamel", 40, b)
    for z in (-.86, -.12):
        for i in range(24):
            t = 2 * math.pi * i / 24
            turnpart(M, [(.022, 0), (.022, .03), (0, .032)], D(1.205 * math.cos(t), 1.205 * math.sin(t), z + (.06 if z < -.5 else -.06)), B2(np.array((math.cos(t), 0, 0)) + V2 * math.sin(t)), "steel", 6, b)
    deep = lambda r: sag_(r) - .08 - .82 * (1 - ((r - 1.1) / 4.9)) ** .8
    for i in range(16):
        t = 2 * math.pi * (i + .5) / 16
        P = lambda r, a: D(r * math.cos(t), r * math.sin(t), a)
        rr = [1.15, 2.1, 3.1, 4.1, 5.0, 5.85]
        run(M, [P(r, sag_(r) - .085) for r in rr], .038, "steel2", 6, bone=b)
        run(M, [P(r, deep(r)) for r in rr[:-1]] + [P(5.85, sag_(5.85) - .11)], .042, "steel2", 6, bone=b)
        for r0, r1 in zip(rr, rr[1:]):
            run(M, [P(r0, deep(r0)), P(r1, sag_(r1) - .085)], .022, "steel2", 5, bone=b)
            if r1 < 5.5:
                run(M, [P(r1, sag_(r1) - .085), P(r1, deep(r1))], .022, "steel2", 5, bone=b)
    for r in (2.1, 3.1, 4.1, 5.0):
        run(M, ring(r, deep(r), 33), .034, "steel2", 6, bone=b, ends=(False, False))
        if r in (3.1, 5.0):
            run(M, ring(r, sag_(r) - .085, 33), .026, "steel2", 5, bone=b, ends=(False, False))
    for i in range(16):                                                       # wind ties between the ribs
        t0, t1 = 2 * math.pi * (i + .5) / 16, 2 * math.pi * (i + 1.5) / 16
        run(M, [D(3.1 * math.cos(t0), 3.1 * math.sin(t0), deep(3.1)), D(5.0 * math.cos(t1), 5.0 * math.sin(t1), deep(5.0))], .017, "steel2", 5, bone=b)


def receiver(M, S):
    """Three legs that hold the cabin at the focus, its horn looking back into the bowl."""
    b, ax = "tilt", B2(A2)
    f = FOC + .25
    for t in (90, 210, 330):
        c, s = math.cos(rad(t)), math.sin(rad(t))
        rr = 4.45
        a = D(rr * c, rr * s, sag_(rr) + .02)
        e = D(.46 * c, .46 * s, f + .20)
        T = np.array((-s, 0, 0)) + V2 * c
        for k in (-1, 1):
            o = np.array(T) * k * .16
            run(M, [tuple(np.array(a) + o * 1.5), tuple(np.array(e) + o * .7)], .045, "enamel", 8, bone=b)
        a3, e3 = np.array(D(rr * c * 1.05, rr * s * 1.05, sag_(rr) + .40)), np.array(D(.54 * c, .54 * s, f + .42))
        run(M, [tuple(a3), tuple(e3)], .040, "enamel", 8, bone=b)
        run(M, [tuple(a3), D(rr * c, rr * s, sag_(rr))], .035, "enamel", 7, bone=b)
        n = 9
        for i in range(n):                                                    # zigzag lattice of the leg
            q = lambda j, side: np.array(a) * (1 - j / n) + np.array(e) * (j / n) + T * side * .16 * (1.5 - .8 * j / n)
            w = lambda j: a3 * (1 - j / n) + e3 * (j / n)
            s_ = 1 if i % 2 else -1
            run(M, [tuple(q(i, s_)), tuple(w(i + .5)), tuple(q(i + 1, -s_))], .018, "enamel", 5, bone=b)
            run(M, [tuple(q(i, s_)), tuple(q(i + 1, -s_))], .015, "enamel", 5, bone=b)
        turnpart(M, [(0, 0), (.24, 0), (.26, .02), (.26, .05), (.22, .07), (0, .075)], D(rr * c, rr * s, sag_(rr)), Bowl().N(rr, t), "steel", 16, b)
        for k in range(2):                                                    # signal cable strapped down one leg
            if t == 90:
                run(M, [D(.42, .3, f + .1)] + [tuple(np.array(e) * (1 - j / 8) + np.array(a) * (j / 8) + np.array(T) * (.05 + .05 * k) - A2 * .055) for j in range(9)] + [D(.12 + .05 * k, rr + .10, sag_(rr) + .05)], .018, "hose", 6, bone=b)
    # cabin: octagonal box, service hatch, horn, cooler, warning lamp
    turnpart(M, [(.38, -.42), (.50, -.38), (.54, -.30), (.54, .52), (.48, .62), (.20, .66), (0, .66)], D(0, 0, f), ax, "white_", 8, b)
    turnpart(M, [(.50, -.02), (.565, 0), (.565, .05), (.50, .07)], D(0, 0, f), ax, "yellow_", 8, b)
    turnpart(M, [(.10, -.38), (.12, -.52), (.30, -.92), (.33, -.93), (.33, -.90), (.13, -.50), (.0, -.44)], D(0, 0, f), ax, "gun", 36, b)
    for i in range(5):
        r = .15 + .036 * i
        turnpart(M, [(r + .012, -.56 - .072 * i), (r + .035, -.57 - .072 * i), (r + .035, -.59 - .072 * i), (r + .018, -.60 - .072 * i)], D(0, 0, f), ax, "steel", 36, b, caps=(False, False))
    turnpart(M, [(.16, .66), (.17, .68), (.17, .86), (.13, .90), (0, .90)], D(.18, .12, f), ax, "steel", 18, b)
    turnpart(M, [(.05, .66), (.055, .68), (.05, .78), (.03, .82), (0, .825)], D(-.22, -.1, f), ax, "redlamp", 14, b)
    for i in range(4):
        t = rad(45 + 90 * i)
        run(M, [D(.40 * math.cos(t), .40 * math.sin(t), f + .60), D(.40 * math.cos(t), .40 * math.sin(t), f + .74), D(.40 * math.cos(t + 1.2), .40 * math.sin(t + 1.2), f + .74), D(.40 * math.cos(t + 1.2), .40 * math.sin(t + 1.2), f + .60)], .014, "yellow_", 6, .04, b)
    # hub cover in the middle of the bowl, with the calibration horn
    turnpart(M, [(.42, .012), (.44, .03), (.40, .06), (.16, .12), (.14, .30), (.10, .34), (0, .34)], D(0, 0, 0), ax, "steel", 32, b)


def mount(M, S):
    # footing: octagon of cast concrete with anchor bolts, steps and a door
    turnpart(M, [(2.75, -.35), (2.75, .55), (2.62, .68), (0, .70)], (0, 0, 0), Z_, "concrete", 8)
    turnpart(M, [(1.95, .68), (1.95, 2.72), (1.84, 2.84), (0, 2.86)], (0, 0, 0), Z_, "concrete", 28)
    for z in (1.36, 2.06):
        turnpart(M, [(1.952, z - .012), (1.944, z), (1.952, z + .012)], (0, 0, 0), Z_, "dark", 28, caps=(False, False))
    pan(M, S, .0, 1.955, 1.72, .98, 2.05, "blue", lambda d: (d.groove(np.abs(d.box(0, 0, d.w - .12 * K, d.t - .12 * K, 0, .03 * K)), .008 * K, .003), d.text("4", 0, .52 * K, .42 * K, 0, "trim", .18), warn(d, 0, .02, .16), d.text("RADIATION", 0, -.22 * K, .072 * K, 0, "trim", .18), flake(d, .4, .3, "run", streaks=6)), .05, bev=.01, step=.5)
    for s in (-1, 1):
        cube(M, s * .57, 1.90, 1.74, .12, .22, 2.16, "steel", .012)
    cube(M, 0, 1.94, 2.84, 1.40, .42, .08, "steel", .012)
    run(M, [(.33, 2.01, 1.62), (.33, 2.07, 1.62), (.33, 2.07, 1.84), (.33, 2.01, 1.84)], .016, "steel", 8, .03)
    for i in range(3):
        cube(M, 0, 2.95 + .30 * i - .15, .56 - .19 * i - .10 + .02, 1.5, .34, .20, "concrete", .015)
    # azimuth ring: bearing, rack of teeth, bolts, motors
    turnpart(M, [(1.45, 2.86), (1.62, 2.86), (1.66, 2.90), (1.66, 3.02), (1.50, 3.06)], (0, 0, 0), Z_, "steel", 48)
    for i in range(60):
        t = 2 * math.pi * i / 60
        box(M, (g3(1.68 * math.cos(t), 1.68 * math.sin(t), 2.955), unit(vec(-math.sin(t), -math.cos(t), 0)), unit(vec(math.cos(t), -math.sin(t), 0)), Z_), (.085 * K, .07 * K, .10 * K), "steel", RT, .008 * K, 1, taper=(1, 1))
    b = "turn"
    turnpart(M, [(1.30, 3.05), (1.58, 3.06), (1.62, 3.10), (1.62, 3.22), (1.54, 3.28), (.95, 3.34), (0, 3.34)], (0, 0, 0), Z_, "enamel", 40, b)
    bolts_on(M, [(1.50 * math.cos(t), 1.50 * math.sin(t), 3.285) for t in np.linspace(0, 2 * math.pi, 29)[:-1]], Z_, .032, .035, "steel", b)
    for s in (-1, 1):
        for f in (-.95, .95):
            cube(M, s * 1.62, f, 3.30, .42, .42, .30, "enamel", .03, bone=b)
            turnpart(M, [(.15, 0), (.17, .02), (.17, .42), (.13, .48), (0, .49)], (s * 1.62, f, 3.44), Z_, "blue", 20, b)
            for k in range(6):
                turnpart(M, [(.172, .06 + .055 * k), (.186, .070 + .055 * k), (.186, .080 + .055 * k), (.172, .090 + .055 * k)], (s * 1.62, f, 3.44), Z_, "blue", 20, b, caps=(False, False))
    # fork: two box legs that lean outward, cross box between them
    cube(M, 0, 0, 3.62, 2.9, 1.7, .62, "enamel", .05, 2, bone=b)
    pan(M, S, 0, .855, 3.62, 2.3, .44, "enamel", lambda d: (d.text("ARRAY D4", 0, 0, .21 * K, 0, "decal", .18), flake(d, .3, .3, streaks=6), d.bolts(.05 * K, .014 * K)), .010, bev=.003, step=.8, bone=b)
    for s in (-1, 1):
        prism(M, [(-1.05, 3.45), (1.05, 3.45), (.62, 6.9), (.42, 8.05), (-.42, 8.05), (-.62, 6.9)], MUZZLE, Z_, .46, (s * 1.62 - .23, 0, 0), "enamel", .05, 2, b)
        look = "right" if s > 0 else "left"
        pan(M, S, s * 1.855, 0, 4.75, 1.35, 1.9, "enamel", lambda d: (d.groove(np.abs(d.box(0, .2 * K, .62 * K, .9 * K, 0, .10 * K)), .008 * K, .003), d.bolts(.06 * K, .015 * K), flake(d, .3, .4, streaks=8), d.runs([(d.rng.uniform(-.5, .5) * d.w, d.t * .45) for _ in range(9)], (.4 * K, 1.4 * K), .03 * K, .9)), .012, look, bev=.004, step=.8, bone=b, seed=8 + s)
        turnpart(M, [(.18, -.34), (.46, -.33), (.50, -.28), (.50, .28), (.46, .33), (.18, .34)], (s * 1.62, 0, AXZ), X_, "steel", 32, b)
        bolts_on(M, [(s * 1.97, .37 * math.cos(t), AXZ + .37 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)[:-1]], X_ * s, .030, .035, "steel", b)
        turnpart(M, [(.0, .34), (.17, .34), (.17, .40), (.12, .45), (0, .45)], (s * 1.62, 0, AXZ), X_ * s, "steel", 20, b)
    # stairs of rungs, cage ladder up the fork, walkway at the axis
    ladder(M, 0, -2.02, .0, 3.35, .46, "yellow_", .30, .020, False, -1)
    handrail(M, [(-.55, -1.62, 3.32), (-1.45, -1.10, 3.32)], 1.05, "yellow_", 1.0, .018, (.52,), None, b, 6)
    handrail(M, [(.55, -1.62, 3.32), (1.45, -1.10, 3.32)], 1.05, "yellow_", 1.0, .018, (.52,), None, b, 6)
    cube(M, 0, -1.55, 3.30, 2.4, 1.0, .05, "steel", .008, bone=b)
    ladder(M, 1.62, -.98, 3.34, 7.15, .44, "yellow_", .30, .018, True, -1, b)
    for z in (4.4, 5.6, 6.7):
        t = (z - 3.45) / 3.45
        for e in (-.22, .22):
            run(M, [(1.62 + e, -.98, z), (1.62 + e, -1.03 + .43 * t, z)], .014, "yellow_", 6, 0, b)
    pan(M, S, 2.35, -.35, 6.92, .95, 1.9, "steel", lambda d: tread(d, p=.16, v=.0012), .04, "up", bev=.006, step=.8, bone=b)
    handrail(M, [(1.90, -1.28, 6.96), (2.80, -1.28, 6.96), (2.80, .58, 6.96), (1.90, .58, 6.96)], 1.05, "yellow_", 1.0, .018, (.52,), "yellow_", b, 6)
    for f in (-1.0, .3):
        beam(M, (1.84, f, 6.28), (2.75, f, 6.88), .07, .09, "steel", "L", .010, bone=b)
        beam(M, (1.84, f, 6.88), (2.80, f, 6.88), .07, .09, "steel", "L", .010, bone=b)
    # control cabinet, conduits, cable loop that lets it turn
    cube(M, -1.05, -.98, 4.25, .80, .30, 1.10, "gun", .02, 2, bone=b)
    pan(M, S, -1.05, -1.135, 4.25, .70, 1.0, "gun", lambda d: (warn(d, 0, .28, .11), d.text("DRIVE", 0, .10 * K, .085 * K, 0, "decal", .18), d.text("400 V", 0, -.02 * K, .085 * K, 0, "decal", .18), flake(d, .3, .3, streaks=3)), .012, "back", bev=.004, step=.6, bone=b)
    for k in range(4):
        run(M, [(-1.30 + .10 * k, -.98, 4.80), (-1.34 + .10 * k, -.90, 5.4 + .06 * k), (-1.52 + .03 * k, -.72, 6.4), (-1.30 + .03 * k, -.86 - .05 * k, 7.0), (-.95 + .06 * k, -1.05 - .05 * k, 6.75), (-.55 + .08 * k, -.95, 6.55), (-.45 + .10 * k, -.62, 6.72)], .026, ("hose", "hose", "red_", "hose")[k], 7, .3, b)
    for k in range(3):
        run(M, [(-1.15 + .09 * k, -.96, 3.72), (-1.15 + .09 * k, -1.60, 3.30), (-1.18 + .09 * k, -1.98, 2.6), (-1.18 + .09 * k, -2.02, .74), (-1.22 + .09 * k, -2.60, .72), (-1.22 + .09 * k, -2.85, .06), (-1.4 + .09 * k, -3.6, .03)], .030, "hose", 7, .25)
    for z in (1.1, 1.9):
        cube(M, -1.09, -1.97, z, .36, .08, .05, "steel", .006)


def trunnion(M, S):
    """What tilts: axle, gear sectors, ballast boxes, elevation screw."""
    b, ax = "tilt", B2(A2)
    drum(M, (0, 0, AXZ), X_, .26, 2.74, "steel", 28, .015, b)
    for s in (-1, 1):
        x = s * 1.02
        N3 = lambda v, a: np.array((0, 0, AXZ)) + V2 * v + A2 * a
        P = [(-.95, HUBO - .85), (-.55, -.42), (0, -.62), (.55, -.42), (.95, HUBO - .85), (.95, HUBO - .30), (-.95, HUBO - .30)]
        prism(M, P, B2(V2), ax, .16, tuple(np.array((x - .08, 0, AXZ))), "enamel", .02, 1, b)
        # toothed sector behind
        c = [N3(1.62 * math.cos(t), 1.62 * math.sin(t)) for t in np.linspace(math.pi * 1.02, math.pi * 1.98, 25)]
        for p, q in zip(c, c[1:]):
            beam(M, tuple(p + (s * .42, 0, 0)), tuple(q + (s * .42, 0, 0)), .16, .16, "steel", "box", bev=.012, bone=b)
        for t in np.linspace(math.pi * 1.03, math.pi * 1.97, 34):
            p = N3(1.74 * math.cos(t), 1.74 * math.sin(t))
            r = V2 * math.cos(t) + A2 * math.sin(t)
            w = V2 * -math.sin(t) + A2 * math.cos(t)
            box(M, (g3(p[0] + s * .42, p[1], p[2]), X_, B2(w), B2(r)), (.16 * K, .07 * K, .10 * K), "steel", b, .008 * K, 1)
        for t in (math.pi * 1.04, math.pi * 1.30, math.pi * 1.70, math.pi * 1.96):
            beam(M, tuple(N3(.3 * math.cos(t), .3 * math.sin(t)) + (s * .42, 0, 0)), tuple(N3(1.56 * math.cos(t), 1.56 * math.sin(t)) + (s * .42, 0, 0)), .14, .16, "enamel", "box", bev=.01, bone=b)
        # ballast
        beam(M, tuple(N3(-.45, -.45) + (s * .42, 0, 0)), tuple(N3(-.25, -2.35) + (s * .42, 0, 0)), .16, .22, "enamel", "box", bev=.012, bone=b)
        beam(M, tuple(N3(.45, -.45) + (s * .42, 0, 0)), tuple(N3(.25, -2.35) + (s * .42, 0, 0)), .16, .22, "enamel", "box", bev=.012, bone=b)
        for k in range(4):
            box(M, (g3(*(N3(0, -2.10 - .17 * k) + (s * .42, 0, 0))), X_, B2(V2), ax), (.62 * K, 1.15 * K, .15 * K), "rusty", b, .02 * K, 1)
    # drive pinion on the fork
    cube(M, 0, -.30, 4.18, 1.5, .8, .50, "enamel", .04, 2, bone="turn")
    drum(M, (0, -.12, 5.82 - .02), X_, .14, 1.3, "steel", 20, .01, "turn")
    for s in (-1, 1):
        beam(M, (s * .74, -.25, 4.4), (s * .74, -.12, 5.82), .12, .30, "enamel", "box", bev=.015, bone="turn")
    turnpart(M, [(.19, 0), (.21, .02), (.21, .55), (.16, .62), (0, .63)], (.80, -.12, 5.80), X_, "blue", 20, "turn")


def grounds(M, S):
    scatter(M, 60, lambda g: (lambda a, r: (r * math.cos(a), r * math.sin(a), .0))(g.uniform(0, 6.28), g.uniform(2.8, 3.7)), (.03, .16), ("concrete",), 4)
    # rubble of the old footing, sign on two posts
    for s in (-1, 1):
        run(M, [(2.65 + s * .30, 2.25, 0), (2.65 + s * .30, 2.25, 1.55)], .025, "steel", 8)
    pan(M, S, 2.65, 2.285, 1.22, .90, .56, "yellow_", lambda d: (warn(d, -.315, .06, .095), d.text("MOVES", .10 * K, .150 * K, .080 * K, 0, "decal", .19), d.text("WITHOUT", .10 * K, .045 * K, .070 * K, 0, "decal", .18), d.text("WARNING", .10 * K, -.055 * K, .070 * K, 0, "decal", .18), d.text("LISTENING STATION", 0, -.190 * K, .042 * K, 0, "decal", .18), flake(d, .12, .15, streaks=3), d.scuffs(5, (.05 * K, .2 * K))), .006, bev=.002, step=.3)


def build_radio_dish():
    paints = {"white_": ((.62, .62, .60), (.50, .50, .48)), "yellow_": ((.58, .37, .030), (.46, .28, .022)), "steel2": ((.40, .41, .41), (.31, .32, .32)), "red_": ((.42, .035, .026), (.32, .026, .020))}
    bones = [(RT, None, (0, 0, 0), (0, 0, 1.5)), ("turn", RT, (0, 0, 3.05), (0, 0, 4.5)), ("tilt", "turn", (0, 0, AXZ), tuple(np.array((0, 0, AXZ)) + A2 * 1.5))]
    return build_place("Radio Dish", 7.6, {"dish_bowl": bowl, "dish_mount": lambda M, S: (mount(M, S), grounds(M, S)), "dish_works": lambda M, S: (receiver(M, S), trunnion(M, S))}, bones, res=1000, use=("concrete", "rusty"), paints=paints, lamps_={"redlamp": (1.0, .08, .03)},
                       paint=((.610, .615, .600), (.500, .505, .490)), aged=(.70, .68, .62), second=((.110, .150, .175), (.082, .112, .132)), accent=((.600, .380, .030), (.480, .290, .022)), mark=(.050, .060, .070), wear=.012, grime=1.0, streak=(.66, (.21, .115, .055)), dusty=.30)


if __name__ == "__main__":
    finish(build_radio_dish(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
