# ============================================================================
#  DIVISION DROPSHIP  (id: dropship)   troop carrier, 14 m long
#  An armoured box with a blunt nose: engine pods that tilt on stubby wings,
#  a real troop bay behind a lowered ramp, a gun swung out of the side door.
#  Bones: root, ramp, engine.L/.R, door.L/.R, gunner, fin.L/.R, chin
# ============================================================================
# needs: cars
ID = "dropship"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
TILT = 38                                                                     # how far the pods are turned up, standing on the ground
PIV = (3.86, -.75, 3.36)                                                      # where a pod turns
HINGE = (0, -4.62, 1.10)


class Facet:
    """Hull made of flat faces. rows: (f, half outline from the middle of the roof to the middle of the belly).
    t = place along the ship, u = corner number: 0 .. 1 roof, 1 .. 2 shoulder, 2 .. 3 side, 3 .. 4 lower side, 4 .. 5 belly."""

    def __init__(self, rows):
        self.ts, self.v, self.n = [r[0] for r in rows], [[c for p in r[1] for c in p] for r in rows], len(rows[0][1]) - 1

    def raw(self, t, u):
        q = np.array(hermite(self.ts, self.v, min(max(t, self.ts[0]), self.ts[-1]))).reshape(-1, 2)
        i = min(max(int(math.floor(u)), 0), self.n - 1)
        x, z = q[i] + (q[i + 1] - q[i]) * (u - i)
        return np.array((x, t, z))

    def P(self, t, u):
        return g3(*self.raw(t, u))

    def C(self, t, u):
        p = self.raw(t, u)
        return g3(0, t, 2.3 + (p[2] - 2.3) * .2)

    def N(self, t, u):
        i = min(max(int(math.floor(u)), 0), self.n - 1)
        a, b = (self.P(t, i + k) for k in (.1, .9))
        lo, hi = max(t - .02, self.ts[0]), min(t + .02, self.ts[-1])
        n = unit(np.cross(self.P(hi, u) - self.P(lo, u), b - a))
        return n if float(n @ (self.P(t, u) - self.C(t, u))) > 0 else -n


BODY = Facet([(-6.60, [(0, 3.52), (.96, 3.52), (1.50, 3.10), (1.50, 2.60), (1.20, 2.30), (0, 2.30)]), (-4.60, [(0, 3.66), (1.04, 3.66), (1.62, 3.12), (1.62, 1.58), (1.30, 1.00), (0, 1.00)]),
              (-2.00, [(0, 3.72), (1.06, 3.72), (1.64, 3.16), (1.64, 1.56), (1.30, .98), (0, .98)]), (1.40, [(0, 3.72), (1.06, 3.72), (1.64, 3.16), (1.64, 1.56), (1.30, .98), (0, .98)]),
              (3.40, [(0, 3.66), (1.02, 3.66), (1.60, 3.10), (1.60, 1.56), (1.26, .99), (0, .99)]), (4.30, [(0, 3.50), (.92, 3.50), (1.48, 2.96), (1.50, 1.56), (1.18, 1.02), (0, 1.02)]),
              (5.45, [(0, 2.74), (.74, 2.74), (1.24, 2.42), (1.30, 1.58), (1.02, 1.10), (0, 1.10)]), (6.30, [(0, 2.44), (.62, 2.44), (1.04, 2.18), (1.10, 1.64), (.86, 1.24), (0, 1.24)]),
              (6.92, [(0, 2.16), (.48, 2.16), (.78, 2.02), (.82, 1.74), (.64, 1.44), (0, 1.44)])])


def real(p):
    return p[0] / K, -p[1] / K, p[2] / K


def fr(t, u, o=0.0, s=1):
    p = BODY.P(t, u) + BODY.N(t, u) * o * K
    x, f, z = real(p)
    return s * x, f, z


def hullart(**k):
    return plating(**{**dict(size=.105, wear=1.1, tone=.62, hatch=.15, vent=.07, rivets=.6, notes=.14), **k})


def chevron(x, y, r, kind="decal", w=.24, n=1):
    """The Division's mark: one plain chevron. x, y, r in real metres on the plate."""
    def put(d):
        for i in range(n):
            q = d.y - (y - i * r * .75) * K + np.abs(d.x - x * K * d.side) * .80
            d.paint(kind, np.maximum(np.abs(q - r * .30 * K) - w * r * K, np.abs(d.x - x * K * d.side) - r * .86 * K), 1.0, .0010)
    return put


def slab(M, T, u, th, mat, art, gap=.012, off=0.0, bone=RT, **k):
    kw = dict(bev=.012 * K, step=.42 * K, lip=.03 * K, mirror=True, sided=True)
    return plate(M, BODY, T, u if isinstance(u, tuple) else (u + gap, u + 1 - gap), off * K, th * K, mat, bone, art=art, **{**kw, **k})


def tail_line(b0, b1):
    """The back edge of the walls, cut to the slope of the closed ramp."""
    def f(b):
        z = BODY.raw(-4.6, b0 + (b1 - b0) * b)[2]
        return max(-6.42, -4.62 - max(0, z - 1.10) * .92)
    return f


def hull(M, S):
    en, bl, g, dk, st = "enamel", "blue", "gun", "dark", "steel"
    H = hullart
    # --- structure under the armour, with real holes for the doors and the windows
    U = lambda T, u, **k: slab(M, T, u, .06, dk, plain(), 0.0, -.062, back=True, bev=.004 * K, **k)
    for u in (0, 1):
        U((-6.42, 4.30), u)
    U((-5.4, 1.42), 2, T0=tail_line(2, 3))
    U((3.06, 3.62), 2)
    U((3.62, 5.05), (2.52, 3.0))
    U((5.05, 6.30), 2)
    U((5.50, 6.30), 0), U((5.50, 6.30), 1)
    for u in (3, 4):
        U((-4.62, 6.30), u)
    solid(M, Rescaled(BODY), 6.24, 6.90, 6, dk, RT, 40, (0, 10), off=-.004)
    # --- roof
    slab(M, (-6.42, -4.30), 0, .045, en, H(stripe=[("accent", "y", -.86, .10)]))
    slab(M, (-4.28, -1.72), 0, .045, en, H(hatch=.3))
    slab(M, (-1.70, .62), 0, .045, bl, H(vent=.35, hatch=.1, soot=((.3, 0, .07),)))
    slab(M, (.64, 2.90), 0, .045, en, H(extra=lambda d: chevron(-.52, -.25, .42, "decal")(d)))
    slab(M, (2.92, 4.26), 0, .045, en, H(size=.08))
    # --- shoulders
    for a, b, m, k in ((-6.42, -4.30, en, {}), (-4.28, -1.90, en, dict(hatch=.3)), (-1.88, .40, bl, dict(vent=.3)), (.42, 3.02, en, dict(words=[("LIFT HERE", 0, .5, .050 * K, 0)])), (3.04, 4.26, en, dict(size=.08))):
        slab(M, (a, b), 1, .045, m, H(**k), .02)
    # --- sides: thick tiles, each its own piece
    slab(M, (-5.4, -3.22), 2, .060, en, H(soot=((-.3, -.4, .06),), extra=chevron(0, .10, .50, "decal")), T0=tail_line(2, 3))
    slab(M, (-3.20, -1.30), (2.012, 2.62), .060, en, H(size=.13, words=[("DIVISION", 0, .10, .185 * K, 0, "decal", .19), ("LIFT GROUP 4", 0, -.46, .070 * K, 0, "decal", .17)]))
    slab(M, (-3.20, -1.30), (2.635, 2.988), .060, bl, H(vent=.3, size=.08))
    slab(M, (-1.28, 1.40), (2.012, 2.46), .046, en, H(size=.12, hatch=.05), off=0)
    slab(M, (-1.28, 1.40), (2.47, 2.988), .046, en, H(size=.12, words=[("DOOR SLIDES", .2, 0, .055 * K, 0)], stripe=[("accent", "x", .93, .05)]))
    slab(M, (3.08, 3.60), 2, .055, en, H(size=.08, stripe=[("accent", "x", -.80, .12)]))
    slab(M, (3.62, 5.03), (2.545, 2.988), .055, en, H(size=.09, words=[("07", -.45, .05, .30 * K, 0, "decal", .20)]))
    slab(M, (5.05, 6.22), 2, .055, en, H(size=.09), .02)
    # --- lower sides and belly
    for a, b, m, k in ((-4.60, -2.05, en, dict(hatch=.3)), (-2.03, .40, bl, dict(vent=.2)), (.42, 1.40, en, dict(stripe=[("accent", "y", -.8, .16)])), (1.42, 3.04, g, dict(size=.06, wear=1.6)), (3.06, 4.90, en, {}), (4.92, 6.22, en, dict(size=.08))):
        slab(M, (a, b), 3, .050, m, H(**k), .02)
    for a, b in ((-4.60, -1.6), (-1.58, 1.6), (1.62, 4.2), (4.22, 6.22)):
        slab(M, (a, b), 4, .045, bl if a > 0 else en, H(hatch=.35, soot=((0, .2, .08),)), .01)
    # --- blunt nose: brow, cheeks, an armoured beak
    slab(M, (5.52, 6.20), 0, .055, en, H(size=.09, extra=chevron(0, 0, .20, "accent")), .01)
    slab(M, (5.52, 6.20), 1, .055, en, H(size=.08), .02)
    for u in range(5):
        slab(M, (6.22, 6.90), u, .050, bl, H(size=.07, hatch=0, vent=0, notes=0), .02)
    pan(M, S, 0, 6.90, 1.80, .92, .50, "gun", lambda d: ([d.vents(x * K, .02 * K, .34 * K, .26 * K, 7, 0) for x in (-.22, .22)], d.bolts(.03 * K, .012 * K), d.scrapes(9, (.05 * K, .3 * K), (.001 * K, .005 * K))), .07, "front", bev=.02, step=.3)
    for x in (-.58, .58):                                                     # landing lamps in the beak
        flood(M, S, (x, 6.86, 1.74), (x * .2, 1, -.25), .085, "gun", "white")
    # --- add-on armour: thick tiles bolted over the ribs
    for a in (-2.95, -2.05):
        slab(M, (a, a + .72), (2.10, 2.55), .050, en, plating(0, trim=.006, wear=1.4, notes=0, extra=lambda d: d.bolts(.05 * K, .014 * K)), off=.0605, bev=.018 * K)
    for a in (3.70, 4.34):
        slab(M, (a, a + .60), (2.60, 2.95), .045, en, plating(0, trim=.005, wear=1.4, notes=0, extra=lambda d: d.bolts(.05 * K, .014 * K)), off=.0555, bev=.018 * K)
    # --- windows
    for a, b in ((fr(4.30, 0, -.01), fr(5.50, 0, -.01)), (fr(4.30, 1, 0), fr(5.50, 1, 0)), (fr(4.30, 1, 0, -1), fr(5.50, 1, 0, -1)), (fr(4.30, 2, 0), fr(5.50, 2, 0)), (fr(4.30, 2, 0, -1), fr(5.50, 2, 0, -1))):
        beam(M, a, b, .11, .10, g, "box", up=Z_, bev=.018)
    for t in (4.30, 5.50):
        run(M, [fr(t, u, .01, s) for s, us in ((-1, (2, 1)), (1, (0, 1, 2))) for u in us], .060, g, 8)
    for s in (-1, 1):
        for u0, u1 in ((.06, .94), (1.08, 1.92)):
            q = [fr(5.44, u0, .012, s), fr(5.44, u1, .012, s), fr(4.36, u1, .012, s), fr(4.36, u0, .012, s)]
            pane(S, q if s < 0 else [q[1], q[0], q[3], q[2]])
        q = [fr(3.70, 2.50, .01, s), fr(4.98, 2.50, .01, s), fr(4.98, 2.06, .01, s), fr(3.70, 2.06, .01, s)]
        pane(S, q if s < 0 else [q[1], q[0], q[3], q[2]])
        run(M, [fr(3.64, 2.02, .015, s), fr(5.03, 2.02, .015, s), fr(5.03, 2.53, .015, s), fr(3.64, 2.53, .015, s), fr(3.64, 2.02, .015, s)], .045, g, 8, .05)
        beam(M, fr(4.36, 2.02, .01, s), fr(4.36, 2.53, .01, s), .08, .07, g, "box", up=X_ * s, bev=.012)
    for s in (-1, 1):                                                         # wipers
        run(M, [(s * .10, 5.52, 2.80), (s * .16, 5.30, 2.93), (s * .52, 4.75, 3.27)], .010, dk, 6)
    # --- door frames, sills, steps
    for s in (-1, 1):
        for f in (1.42, 3.06):
            run(M, [fr(f, 1.90, 0, s), fr(f, 2.0, .02, s), fr(f, 3.0, .02, s), fr(f, 3.10, 0, s)], .050, g, 8)
        for z, w in ((3.14, .12), (1.56, .16)):
            beam(M, (s * 1.62, 1.42, z), (s * 1.62, 3.06, z), w, .09, g, "box", up=Z_, bev=.015)
        for z in (3.30, 1.44):                                                # rails the door runs on
            beam(M, (s * 1.67 if z < 2 else s * 1.60, -.30, z), (s * 1.67 if z < 2 else s * 1.60, 3.06, z), .05, .05, st, "C", .008, up=X_ * s)
        for f in (1.80, 2.60):
            run(M, [(s * 1.48, f, 1.30), (s * 1.80, f, 1.10), (s * 1.80, f, .70)], .022, st, 8, .08)
        cube(M, s * 1.82, 2.20, .69, .30, 1.10, .035, st, .008)
        cube(M, s * 1.82, 2.20, .70, .26, 1.04, .040, dk, .004)
        # door, slid open
        pan(M, S, s * 1.735, .50, 2.32, 1.62, 1.52, "enamel", hullart(size=.10, words=[("STAND CLEAR", 0, -.72, .07 * K, 0, "accent")], extra=lambda d: (d.paint("cut", d.box(0, .32 * K, .62 * K, .42 * K, 0, .08 * K)), d.raise_(np.abs(d.box(0, .32 * K, .68 * K, .48 * K, 0, .10 * K)) - .018 * K, .0022, .002), d.sink(d.box(-.55 * K, -.10 * K, .20 * K, .08 * K, 0, .02 * K), .003))),
            .055, "right" if s > 0 else "left", bev=.018, step=.35, bone="door.L" if s > 0 else "door.R", seed=71)
        cube(M, s * 1.70, .50, 2.32, .03, 1.58, 1.48, dk, .01, bone="door.L" if s > 0 else "door.R")
        run(M, [(s * 1.78, 1.10, 2.02), (s * 1.84, 1.10, 2.04), (s * 1.84, 1.10, 2.30), (s * 1.78, 1.10, 2.32)], .016, st, 8, .03, "door.L" if s > 0 else "door.R")
        for z, x in ((3.12, 1.70), (1.54, 1.72)):
            for f in (-.10, 1.10):
                turnpart(M, [(.045, -.03), (.055, -.02), (.055, .02), (.045, .03), (0, .03)], (s * x, f, z), Z_, st, 12, "door.L" if s > 0 else "door.R")
    # --- roof: a spine of ducts, hatch, aerials, lamps
    for x in (-.30, .30):
        run(M, [(x, -4.0, 3.74), (x, -3.9, 3.84), (x, .30, 3.86), (x, .45, 3.74)], .070, g, 10, .1)
    for f in (-3.4, -2.4, -1.2, -.2):
        cube(M, 0, f, 3.82, .92, .14, .12, dk, .02, 2)
    ship_grille(M, (0, -1.85, 3.80), .52, .90)
    turnpart(M, [(.40, 0), (.43, .02), (.43, .07), (.38, .10), (.12, .12), (0, .12)], (-.42, 1.10, 3.76), Z_, "enamel", 32)
    for a in range(0, 360, 60):
        cube(M, -.42 + .40 * math.cos(rad(a)), 1.10 + .40 * math.sin(rad(a)), 3.84, .07, .12, .05, st, .008, yaw=a)
    aerial(M, S, g3(.62, 2.30, 3.76), at(0, -.35, 1), .95 * K, RT)
    aerial(M, S, g3(.62, 2.02, 3.76), at(0, -.35, 1), .60 * K, RT)
    turnpart(M, [(.16, 0), (.17, .05), (.12, .12), (0, .14)], (0, 3.40, 3.70), Z_, "white_", 24)
    for p, n, m in ((fr(-6.40, 1.5, .05), (.5, -.6, .6), "red"), ((0, -6.2, 3.58), (0, 0, 1), "red")):
        lamp(M, S, g3(*p), unit(at(*n)), .055 * K, RT, m)
    lamp(M, S, g3(0, 0, .93), -Z_, .055 * K, RT, "red")
    for f, u in ((4.62, 3.4), (-4.1, 1.5)):
        thruster(M, S, g3(*fr(f, u, .05)), BODY.N(f, u), MUZZLE, .26 * K, RT)
    # handholds
    for f, u in ((3.34, 2.32), (3.34, 2.72), (-4.95, 2.35)):
        a, b = fr(f, u, .06), fr(f, u + .16, .06)
        for s in (-1, 1):
            run(M, [(s * a[0], a[1], a[2]), (s * (a[0] + .09), a[1], a[2]), (s * (b[0] + .09), b[1], b[2]), (s * b[0], b[1], b[2])], .015, st, 7, .03)
    # chin: sensor ball with two lenses
    turnpart(M, [(.24, .06), (.24, -.04), (.19, -.10)], (0, 5.55, 1.05), Z_, g, 28)
    lathe(M, [(.19 * K * math.sin(a), -.19 * K * math.cos(a)) for a in np.linspace(.02, math.pi - .3, 12)], g3(0, 5.55, .84), Z_, dk, "chin", 28)
    for x, r in ((-.07, .062), (.075, .042)):
        turnpart(M, [(r, -.03), (r, .05), (r * .8, .055), (r * .78, .03)], (x, 5.55 + .15, .84), unit(at(0, 1, -.12)), g, 18, "chin", caps=(True, False))
        turnpart(M, [(r * .8, .032), (r * .4, .040), (0, .042)], (x, 5.55 + .15, .84), unit(at(0, 1, -.12)), "darkglass", 18, "chin", caps=(False, False))
    for s in (-1, 1):
        cube(M, s * .215, 5.55, .88, .05, .16, .26, g, .02, 2, bone="chin")
    gear(M, S)
    winch(M, S)


class Rescaled:
    """The same hull, closed: u runs 0 .. 10 all the way round."""

    def __init__(self, s):
        self.s = s

    def P(self, t, u):
        u = u % 10
        p = self.s.P(t, u if u <= 5 else 10 - u)
        return p if u <= 5 else p * vec(-1, 1, 1)

    def N(self, t, u):
        u = u % 10
        n = self.s.N(t, min(u, 9.999 - u) if u <= 5 else 10 - u)
        return n if u <= 5 else n * vec(-1, 1, 1)


def ship_grille(M, p, w, l):
    cube(M, p[0], p[1], p[2], w, l, .10, "gun", .02, 2)
    for i in range(9):
        cube(M, p[0], p[1] - l * .42 + l * .105 * i, p[2] + .055, w * .84, .05, .02, "dark", .004, pitch=30)


def gear(M, S):
    """Four legs with real pistons, links and hinged feet."""
    g, dk, st = "gun", "dark", "steel"
    for f, x, out, k in ((4.30, 1.02, .16, .86), (-2.75, 1.42, .34, 1.0)):
        top, foot = np.array((x, f, 1.30)), np.array((x + out, f - .10, .16))
        d = foot - top
        P = lambda a: tuple(top + d * a)
        cube(M, x, f, 1.10, .46 * k, .80 * k, .34, "blue", .05, 2, mirror=True)
        ax = unit(g3(*d))
        turnpart(M, [(.115 * k, -.05), (.125 * k, 0), (.125 * k, .46), (.105 * k, .50), (.075 * k, .50)], P(0), ax, g, 20, mirror=True)
        turnpart(M, [(.068 * k, .46), (.068 * k, 1.16)], P(0), ax, st, 18, mirror=True)
        turnpart(M, [(.135 * k, .44), (.145 * k, .46), (.145 * k, .52), (.110 * k, .54)], P(0), ax, st, 20, mirror=True)
        a, b, c = P(.34), P(.86), tuple(top + d * .58 + np.array((0, -.40 * k, 0)))
        for q in (-.055, .055):                                               # scissor link
            for u, v in ((a, c), (c, b)):
                beam(M, (u[0] + q, u[1], u[2]), (v[0] + q, v[1], v[2]), .030, .075, g, "box", up=X_, bev=.006, mirror=True)
        for u in (a, b, c):
            turnpart(M, [(.032, -.09), (.032, .09)], u, X_, st, 10, mirror=True)
        run(M, [(x - .10, f + .55 * k, 1.12), tuple(top + d * .52 + np.array((-.04, .05, 0)))], .045 * k, dk, 10, mirror=True)
        # foot: a pad with a turned-up rim, treads and a hinge
        q = (foot[0], foot[1], 0)
        cube(M, q[0], q[1], .045, .52 * k, .84 * k, .07, g, .02, 2, mirror=True)
        cube(M, q[0], q[1], .014, .46 * k, .76 * k, .028, "rubber", .006, mirror=True)
        for s in (-1, 1):
            cube(M, q[0], q[1] + s * .47 * k, .080, .48 * k, .16 * k, .045, g, .012, 2, pitch=s * 32, mirror=True)
            cube(M, q[0] + s * .10 * k, q[1], .13, .045, .26 * k, .14, st, .012, 2, mirror=True)
        turnpart(M, [(.055, -.15 * k), (.055, .15 * k)], (q[0], q[1], .16), X_, st, 14, mirror=True)
        for s in (-1, 1):
            run(M, [P(.03), tuple(top + d * .3 + np.array((-.13, .10 * s, 0))), tuple(top + d * .6 + np.array((-.12, .09 * s, 0))), P(.93)], .014, "hose", 7, .12, mirror=True)


def winch(M, S):
    """Rescue winch over the left-hand door, its hook clipped away."""
    g, st = "gun", "steel"
    b = (-1.42, 2.90, 3.52)
    run(M, [b, (-1.80, 2.84, 3.70), (-2.18, 2.70, 3.74)], .050, g, 10, .15)
    drum(M, (-1.92, 2.78, 3.60), MUZZLE, .13, .26, "blue", 20, .02)
    turnpart(M, [(.055, -.03), (.075, -.03), (.055, 0), (.075, .03), (.055, .03)], (-2.20, 2.70, 3.64), MUZZLE, st, 16)
    run(M, [(-2.20 - .055, 2.70, 3.64), (-2.255, 2.70, 2.96)], .008, st, 6)
    turnpart(M, [(.02, .10), (.035, .06), (.035, -.02), (.015, -.05)], (-2.255, 2.70, 2.92), Z_, "accent_", 12)
    run(M, [(-2.255, 2.70, 2.88), (-2.255, 2.70, 2.80), (-2.215, 2.70, 2.75), (-2.175, 2.70, 2.79), (-2.180, 2.70, 2.84)], .014, st, 8, .02)


def bay(M, S):
    """Inside: deck, ribs, two rows of seats, lamps, nets, a door to the cockpit."""
    g, dk, st, bl = "gun", "dark", "steel", "blue"
    f0, f1, z0, z1 = -4.62, 3.24, 1.16, 3.38
    fm, L = (f0 + f1) / 2, f1 - f0

    def deck(d):
        tread(d, None, .060 * K, .0012)
        for x in (-.62, .62):
            d.sink(np.abs(d.x - x * K) - .035 * K, .0030, .002)
            d.paint("cut", np.abs(d.x - x * K) - .026 * K, .6)
        for y in np.arange(-3.4, 3.5, .85):
            for x in (-.95, 0, .95):
                d.sink(np.hypot(d.x - x * K, d.y - y * K) - .055 * K, .0035, .002)
                d.raise_(np.abs(np.hypot(d.x - x * K, d.y - y * K) - .034 * K) - .008 * K, .0030, .001)
        hazard(d, np.maximum(-(d.y + d.t / 2) + 0, d.y + d.t / 2 - .34 * K), .20 * K)
        d.scuffs(9), d.scrapes(22, (.1 * K, .8 * K), (.002 * K, .008 * K))
    pan(M, S, 0, fm, z0, 2.72, L, g, deck, .06, "up", bev=.01, step=.5)
    cube(M, 0, fm, z0 - .09, 2.70, L, .08, dk, .01)

    def wall(d):
        plating(.10, hatch=.10, vent=.10, notes=.1, wear=.8, tone=.3)(d)
        for x in np.arange(-d.w / 2 / K + .3, d.w / 2 / K, .75):
            d.raise_(np.abs(d.x - x * K) - .045 * K, .0045, .003)
    for s, look in ((1, "left"), (-1, "right")):
        for a, b in ((f0 + .02, 1.42), (3.06, f1)):
            pan(M, S, s * 1.50, (a + b) / 2, 2.16, b - a, 1.92, bl, wall, .04, look, bev=.008, step=.5)
        a, b = (f0 + .02, f1) if True else ()
        face(M, S, g3(s * 1.30, (a + b) / 2, 3.28), MUZZLE * -s, unit(Z_ * .72 - X_ * s * .69), (b - a) * K, .54 * K, "blue", plating(.09, hatch=.1, vent=.2, wear=.6), .03 * K, bone=RT, bev=.006 * K, step=.5 * K, lip=.02 * K)
        # the gun bench of ribs that carry the roof
        for f in np.arange(f0 + .10, f1, .94):
            if 1.42 < f < 3.0:
                continue
            run(M, [(s * 1.46, f, z0), (s * 1.46, f, 3.08), (s * 1.08, f, 3.46), (0, f, 3.46)], .045, g, 8, .10)
        run(M, [(s * .98, f0 + .2, 3.22), (s * .98, f1 - .1, 3.22)], .022, st, 8)                                      # grab rail
        for f in np.arange(f0 + .5, f1, .94):
            run(M, [(s * .98, f, 3.22), (s * 1.02, f, 3.44)], .014, st, 6)
        run(M, [(s * .78, f0 + .1, 3.44), (s * .78, f1, 3.44)], .034, "hose", 8)
        run(M, [(s * .68, f0 + .1, 3.46), (s * .68, f1, 3.46)], .022, "hose", 8)
        for f in (-3.7, -1.9, -.1, 2.2):                                      # lamps
            cube(M, s * .42, f, 3.44, .16, .82, .06, g, .015, 2)
            cube(M, s * .42, f, 3.405, .10, .74, .02, "white" if s > 0 else "red", .006)
    pan(M, S, 0, fm, 3.50, 2.06, L, bl, plating(.10, hatch=.1, vent=.2, wear=.6), .03, "down", bev=.008, step=.6)
    # front bulkhead with a hatch
    def bulk(d):
        plating(.10, hatch=.1, vent=.1, wear=.9)(d)
        q = d.box(0, -.10 * K, .86 * K, 1.78 * K, 0, .10 * K)
        d.sink(q, .0040, .003), d.raise_(np.abs(q) - .035 * K, .0040, .003)
        d.text("CREW ONLY", 0, .42 * K, .085 * K, 0, "decal")
        hazard(d, np.abs(d.box(0, -.10 * K, .98 * K, 1.90 * K, 0, .12 * K)) - .022 * K, .12 * K)
    pan(M, S, 0, f1, 2.30, 2.94, 2.34, bl, bulk, .05, "back", bev=.01, step=.5)
    turnpart(M, [(.10, 0), (.11, .02), (.09, .05), (0, .05)], (.24, f1 - .03, 2.20), BACK, st, 20)
    for a in range(3):
        run(M, [(.24 + .02 * math.cos(a * 2.1), f1 - .10, 2.20 + .02 * math.sin(a * 2.1)), (.24 + .15 * math.cos(a * 2.1), f1 - .10, 2.20 + .15 * math.sin(a * 2.1))], .012, st, 7)
    run(M, [(.24 + .15 * math.cos(a), f1 - .10, 2.20 + .15 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)], .014, "red_", 7, ends=(False, False))
    # seats
    for s in (1, -1):
        for i in range(7):
            f = f0 + .52 + i * .76
            if f > 1.1:
                continue
            q = place((s * 1.40, f, z0), -90 * s)                              # q's "front" looks at the wall
            up = i in (3,) and s > 0
            C = lambda x, y, z, w, l, h, m, bev=.02, seg=2, pitch=0: cube(M, *q(x, y, z), w, l, h, m, bev, seg, yaw=-90 * s, pitch=pitch)
            if up:
                C(0, -.09, .62, .52, .09, .44, "leather", .035, 3)
            else:
                C(0, -.30, .42, .52, .44, .09, "leather", .035, 3, 4)
            C(0, -.05, .92, .50, .08, .78, "leather", .035, 3, 0)
            C(0, -.07, 1.42, .30, .10, .20, "leather", .040, 3)
            for x in (-.27, .27):
                run(M, [q(x, -.02, .30), q(x, -.02, 1.38)], .018, g, 7)
                if not up:
                    run(M, [q(x, -.04, .14), q(x, -.50, .38), q(x, -.52, .42)], .014, g, 7, .03)
            for x in (-1, 1):                                                 # harness, hanging the way people left it
                w = .03 * math.sin(i * 2.3 + x + s)
                ends = [q(x * .10, -.10, 1.34), q(x * .13, -.13, 1.05), q(x * (.16 + w), -.14, .78), q(x * (.10 + w), -.30 if not up else -.16, .50), q(x * (.03 + w), -.46 if not up else -.17, .475 if not up else .40)]
                strap_(M, ends, .040, "rubber")
            cube(M, *q(.03, -.42 if not up else -.17, .49 if not up else .40), .07, .05, .025, st, .006, yaw=-90 * s)
    # cargo net across the front of the bay, stowage, first aid, ammunition
    crate(M, S, (.55, 2.75, z0), .80, .62, .52, 6, "enamel", (("RATIONS", 0, .0, .09),), seed=4)
    crate(M, S, (.62, 2.78, z0 + .54), .66, .50, .36, -8, "blue", (("MED", 0, .0, .10),), seed=5)
    crate(M, S, (-.72, 2.80, z0), .70, .60, .60, -4, "blue", (("7.62 LINK", 0, 0, .08),), seed=6)
    for a, b in (((.55 - .42, 2.40, z0), (.55 - .42, 3.10, z0)), ((.55 + .25, 2.40, z0), (.55 + .25, 3.10, z0))):
        strap_(M, [a, (a[0], 2.45, z0 + .60), (a[0], 2.50, z0 + .94), (a[0], 3.02, z0 + .94), (a[0], 3.08, z0 + .60), b], .05, "accent_")
    turnpart(M, [(0, 0), (.075, .01), (.080, .04), (.080, .40), (.05, .46), (.02, .47), (.02, .52)], (1.36, 1.22, z0 + .30), Z_, "red_", 18)
    pan(M, S, -1.475, .86, 2.78, .40, .34, "white_", lambda d: (d.paint("accent", np.minimum(d.box(0, 0, .20 * K, .06 * K), d.box(0, 0, .06 * K, .20 * K))), d.groove(np.abs(d.rim - .02 * K), .004 * K, .0010)), .10, "right", bev=.02)
    net(M, (-1.30, 3.16), (-.95, 3.16), z0 + .05, 3.0)


def strap_(M, pts, w, mat, bone=RT, th=.007):
    """Webbing laid along points (real metres)."""
    P = np.array(path_points([g3(*p) for p in pts], 5 * (len(pts) - 1)))
    T = np.gradient(P, axis=0)
    R = []
    c = np.mean(P, axis=0)
    for p, t in zip(P, T):
        t = unit(t)
        side = MUZZLE if abs(float(t @ MUZZLE)) < .8 else X_
        side = unit(side - t * float(side @ t))
        n = np.cross(t, side)
        R.append([p + side * a * w / 2 * K + n * b * th / 2 * K for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    grid_tube(M, R, mat, bone)


def net(M, a, b, z0, z1):
    """Cargo net hanging from the rail."""
    n, m = 7, 11
    for i in range(n):
        u = i / (n - 1)
        x, f = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        run(M, [(x + .02 * math.sin(j * 1.3 + i), f - .03 - .03 * math.sin(j * .5), z1 + (z0 - z1) * j / m) for j in range(m + 1)], .007, "accent_", 5)
    for j in range(1, m):
        z = z1 + (z0 - z1) * j / m
        run(M, [(a[0] + (b[0] - a[0]) * i / 6 + .02 * math.sin(j * 1.3 + i), a[1] - .03 - .03 * math.sin(j * .5), z - .015 * (i % 2)) for i in range(7)], .007, "accent_", 5)


def cabin(M, S):
    """Two seats, a floor, an overhead panel, side consoles."""
    g, dk = "gun", "dark"
    cube(M, 0, 4.55, 1.52, 2.36, 2.56, .08, dk, .01)
    cube(M, 0, 3.32, 2.50, 2.90, .06, 2.0, dk, .01)
    for x in (-.52, .52):
        cockpit(M, S, g3(x, 4.35, 1.56), 1.02 * K, RT)
    cube(M, 0, 4.60, 1.84, .22, 1.0, .56, g, .03, 2)
    for i in range(4):
        cube(M, 0, 4.90 - i * .16, 2.14, .12, .07, .05, "light" if i % 2 else "steel", .01)
    cube(M, 0, 3.95, 3.42, .70, .62, .07, g, .02, 2)
    face(M, S, g3(0, 3.95, 3.375), X_, BACK * -1, .62 * K, .54 * K, "dark", screens, .01 * K, bone=RT, bev=.004 * K, step=.2 * K, lip=.01 * K)
    cube(M, 0, 5.36, 2.30, 1.9, .30, .20, dk, .05, 2)


def ramp(M, S):
    en, g, dk, st = "enamel", "gun", "dark", "steel"
    L, a = 2.62, math.asin((HINGE[2] - .085) / 2.62)
    D = unit(BACK * math.cos(a) - Z_ * math.sin(a))
    N = unit(Z_ * math.cos(a) + BACK * math.sin(a))
    h = g3(*HINGE)
    q = lambda x, l, n: real(h + (X_ * x + D * l + N * n) * K)

    def top(d):
        tread(d, np.abs(d.x) - .92 * K, .060 * K, .0012)
        for i in range(6):
            d.raise_(d.box(0, (-1.0 + i * .40) * K, 1.70 * K, .045 * K, 0, .01 * K), .0040, .002)
        d.scuffs(8), d.scrapes(26, (.1 * K, .7 * K), (.002 * K, .008 * K)), d.scorch(.3 * K, .6 * K, .5 * K, .5, 0)
    face(M, S, h + (D * L / 2 + N * .035) * K, X_, D, 2.36 * K, L * K, "gun", top, .03 * K, bone="ramp", bev=.008 * K, step=.35 * K, lip=.02 * K)
    box(M, (h + (D * L / 2 - N * .03) * K, X_, D, N), (2.34 * K, (L - .02) * K, .13 * K), dk, "ramp", .015 * K, 2)
    for x, l, w, ln in ((-1.03, L / 2 - .10, .22, L - .30), (1.03, L / 2 - .10, .22, L - .30), (0, L - .13, 2.30, .24)):      # painted edges: this is where feet slip
        face(M, S, h + (X_ * x + D * l + N * .066) * K, X_, D, w * K, ln * K, "enamel", lambda d: (hazard(d, d.rim * 0 - 1, .26), d.scuffs(9), d.scrapes(14, (.05 * K, .3 * K), (.002 * K, .007 * K))), .008 * K, bone="ramp", bev=.003 * K, step=.35 * K, lip=.01 * K)
    face(M, S, h + (D * L / 2 - N * .095) * K, -X_, D, 2.36 * K, L * K, "enamel", plating(.10, wear=1.3, soot=((0, .5, .10),), extra=lambda d: (chevron(0, 0, .42, "decal")(d), hazard(d, np.abs(d.y + 1.18 * K) - .07 * K, .24 * K))), .03 * K, bone="ramp", bev=.010 * K, step=.35 * K, lip=.02 * K)
    for s in (-1, 1):
        beam(M, q(s * 1.19, 0, -.02), q(s * 1.19, L, -.02), .08, .20, g, "box", up=N, bev=.015, bone="ramp")
        # ram: barrel on the wall, rod to the ramp's edge
        a_, b_ = (s * 1.36, -4.95, 2.70), q(s * 1.27, 1.25, .04)
        m = tuple((np.array(a_) * .48 + np.array(b_) * .52))
        run(M, [a_, m], .048, g, 12, bone="ramp"), run(M, [m, b_], .026, st, 10, bone="ramp")
        for p in (a_, b_):
            turnpart(M, [(.055, -.06), (.055, .06)], p, X_, st, 12, "ramp")
        lathe(M, [(.060 * K, -.04 * K), (.064 * K, 0), (.055 * K, .03 * K)], g3(*m), unit(g3(*b_) - g3(*a_)), st, "ramp", 14)
        for l in (.35, 1.05, 1.75):                                           # marker lamps
            cube(M, *q(s * 1.08, l, .058), .09, .16, .03, "light", .008, bone="ramp", pitch=math.degrees(a))
    for x in np.linspace(-1.0, 1.0, 5):
        turnpart(M, [(.065, -.10), (.070, -.09), (.070, .09), (.065, .10)], (x, HINGE[1], HINGE[2] - .02), X_, st, 14, "ramp")
    for x in (-.60, 0, .60):                                                  # toe flaps
        box(M, (h + (X_ * x + D * (L + .13) - N * .035) * K, X_, unit(D - N * .10), unit(N + D * .10)), (.54 * K, .26 * K, .04 * K), g, "ramp", .010 * K, 2, taper=(1, 1))
        turnpart(M, [(.022, -.26), (.022, .26)], q(x, L + .01, -.02), X_, st, 8, "ramp")
    # frame round the opening
    for s in (-1, 1):
        run(M, [(s * 1.30, -4.62, 1.06), (s * 1.53, -4.80, 1.50), (s * 1.55, -6.20, 2.92), (s * 1.50, -6.45, 3.12), (s * .98, -6.45, 3.54), (0, -6.45, 3.54)], .060, g, 10, .10)
    def lintel(d):
        plating(.08, hatch=0, vent=0, wear=1)(d)
        hazard(d, np.abs(d.y) - .055 * K, .20 * K)
    face(M, S, g3(0, -5.55, 3.44), X_, MUZZLE, 1.96 * K, 1.72 * K, "blue", plating(.10, hatch=.1, vent=.2), .02 * K, bone=RT, bev=.006 * K, step=.4 * K) if False else None
    pan(M, S, 0, -5.52, 3.47, 1.98, 1.78, "blue", lintel, .03, "down", bev=.01, step=.5)
    for x in (-.62, .62):
        flood(M, S, (x, -6.30, 3.36), (x * .1, -.7, -1), .075, "gun", "white")


def gunner(M, S):
    """Heavy machine gun on a swing arm in the right-hand door."""
    g, dk, st, ru = "gun", "dark", "steel", "rubber"
    B = "gunner"
    c = np.array((2.10, 2.30, 2.34))
    run(M, [(1.60, 2.86, 1.72), (1.92, 2.74, 1.70), (2.10, 2.30, 1.72), (2.10, 2.30, 2.06)], .042, g, 10, .10, B)
    drum(M, (1.62, 2.86, 1.72), Z_, .075, .22, st, 16, .01, B)
    turnpart(M, [(.060, 0), (.070, .02), (.070, .10), (.050, .14), (.045, .20)], (2.10, 2.30, 2.04), Z_, st, 18, B)
    q = place(tuple(c), 76, -7)                                               # turned out through the door, dipped a little
    C = lambda x, f, z, w, l, h, m, bev=.008, seg=2: box(M, (g3(*q(x, f, z)), q.X, q.F, q.Z), (w * K, l * K, h * K), S.mat(m) if m in ("gun", "dark", "steel", "rubber") else m, B, bev * K, seg)
    T = lambda prof, x, f, z, m, seg=18, ax=None: turnpart(M, prof, q(x, f, z), q.F if ax is None else ax, m, seg, B)
    C(0, -.02, 0, .13, .62, .17, g, .014), C(0, -.02, .10, .11, .50, .05, dk, .010), C(0, .02, -.11, .08, .34, .06, st, .01)
    C(.078, -.05, .02, .02, .34, .05, st, .004), C(0, -.34, 0, .11, .05, .13, dk, .01)
    T([(.050, .28), (.060, .29), (.060, .33), (.048, .34)], 0, 0, .01, st)
    T([(.046, .33), (.046, 1.02), (.040, 1.04)], 0, 0, .01, dk, 20)
    for i in range(9):
        T([(.047, .37 + i * .072), (.053, .375 + i * .072), (.053, .395 + i * .072), (.047, .40 + i * .072)], 0, 0, .01, g, 20)
    T([(.024, 1.0), (.024, 1.30), (.036, 1.31), (.036, 1.44), (.026, 1.45), (.016, 1.45), (.014, 1.36), (0, 1.36)], 0, 0, .01, st, 16)
    for s in (-1, 1):
        run(M, [q(s * .045, -.35, .03), q(s * .075, -.44, .05), q(s * .075, -.46, -.08), q(s * .045, -.36, -.06)], .014, g, 8, .03, B)
        run(M, [q(s * .075, -.452, .03), q(s * .075, -.458, -.06)], .021, ru, 10, bone=B)
    run(M, [q(0, .06, .12), q(0, .06, .17), q(0, .16, .17), q(0, .16, .12)], .010, st, 7, .02, B)
    T([(.034, 0), (.034, .03), (.028, .035), (.026, .010), (0, .010)], 0, -.06, .18, dk, 16)
    cube_ = lambda x, f, z, w, l, h, m: C(x, f, z, w, l, h, m, .012, 2)
    cube_(-.20, .02, -.06, .17, .30, .24, "blue"), cube_(-.20, .02, .07, .18, .31, .03, g)
    n = 9
    for i in range(n):                                                        # belt climbing out of the box
        u = i / (n - 1)
        x, z = -.17 + .12 * u, .10 + .055 * math.sin(math.pi * u) - .03 * u
        turnpart(M, [(.009, -.045), (.009, .020), (.006, .032), (.003, .050), (0, .052)], q(x, .05, z), q.F, "brass", 9, B)
    # shield with a slot
    for s in (-1, 1):
        C(s * .20, .26, .06, .24, .018, .46, "enamel", .010, 2)
    C(0, .26, -.14, .18, .018, .12, "enamel", .008), C(0, .26, .25, .18, .018, .10, "enamel", .008)
    for s in (-1, 1):
        for z in (-.10, .22):
            turnpart(M, [(.012, 0), (.012, .008), (0, .010)], q(s * .28, .27, z), q.F, st, 8, B)


def wings(M, S):
    en, bl, g, dk, st = "enamel", "blue", "gun", "dark", "steel"
    k = K
    H = hullart
    kw = dict(bev=.012 * K, step=.30 * K, lip=.03 * K, mirror=True, sided=True)
    W = Wing([(0.0, (1.30 * k, .62 * k, 3.32 * k), 2.90 * k, .40 * k), (.55, (2.20 * k, .42 * k, 3.36 * k), 2.45 * k, .36 * k), (1.0, (2.98 * k, .22 * k, 3.36 * k), 2.05 * k, .34 * k)])
    solid(M, W, 0, 1, 8, dk, RT, 30, (-1, 1), off=-.004, mirror=True)
    P = lambda t, u, m, art, **q: plate(M, W, t, u, -.0005, .040 * K, m, RT, art=art, **{**kw, **q})
    P((.16, .985), (-.24, .24), bl, plating(0, edge=.0012, wear=1.3), step=.12 * K, sided=False)
    for up in (True, False):
        U = lambda a, b: (a, b) if up else (-b, -a)
        P((.16, .56), U(.245, .74), en, H(words=[("NO STEP", 0, .3, .07 * K, 0)] if up else (), soot=((.2, 0, .05),)))
        P((.565, .985), U(.245, .74), en, H(extra=chevron(0, 0, .30, "decal") if up else None))
        P((.16, .985), U(.745, .985), bl, H(size=.08, stripe=[("accent", "y", 0, .16)] if up else ()))
    # knuckle the pod turns on
    x0 = 2.92
    turnpart(M, [(.40, 0), (.46, .03), (.46, .10), (.40, .12), (.40, .17), (.44, .19), (.44, .25), (.36, .28)], (x0, PIV[1], PIV[2]), X_, g, 36, mirror=True)
    for i in range(12):
        a = 2 * math.pi * i / 12
        turnpart(M, [(.022, 0), (.022, .025), (0, .028)], (x0 - .01, PIV[1] + .43 * math.cos(a), PIV[2] + .43 * math.sin(a)), -X_, st, 6, mirror=True)
    for f in (-1.30, -.35):
        run(M, [(1.55, f, 3.02), (2.30, f - .05, 3.04), (2.95, f * .7 - .25, 3.16)], .035, "hose", 9, .2, mirror=True)
    # --- pod, turned up about the knuckle
    x, f0, z = PIV
    B = "engine.L"
    HP = Hull([((f0 + a) * k, x * k, z * k, w * k, u * k, d * k, n) for a, w, u, d, n in ((-1.72, .56, .56, .54, 2.2), (-1.30, .70, .70, .66, 2.8), (-.40, .80, .82, .76, 3.6), (.70, .82, .84, .78, 3.8), (1.40, .76, .78, .72, 3.4), (1.62, .72, .74, .68, 3.2))])
    R = Swing(HP, PIV, X_, -TILT)
    FW = R.R @ MUZZLE
    UPW = R.R @ Z_
    at_ = lambda a, dx=0, dz=0: g3(x, f0, z) + (FW * a + X_ * dx + UPW * dz) * k
    T0 = lambda a: (f0 + a) * k
    solid(M, R, T0(-1.68), T0(1.20), 16, dk, B, 36, off=-.004, mirror=True)
    Q = lambda t, u, m, art, **q: plate(M, R, (T0(t[0]), T0(t[1])), u, -.0005, .045 * K, m, B, art=art, **{**kw, "step": .26 * K, **q})
    for (u0, u1), w in (((-48, 48), (("07", 0, .30, .34 * K, 0, "decal", .20),)), ((50, 130), ()), ((132, 228), ()), ((230, 310), ())):
        Q((-.38, .84), (u0, u1), en, H(size=.09, words=w, stripe=[("accent", "y", -.86, .10)]))
        Q((-1.22, -.40), (u0, u1), en if u0 != 132 else bl, H(size=.08, vent=.4, soot=((0, -.6, .05),)))
        Q((.86, 1.44), (u0, u1), bl, H(size=.07, hatch=0, vent=0))
    Q((-1.70, -1.24), (1, 179), g, plating(.06, hatch=0, vent=.35, notes=0, wear=1.5, soot=((0, -.9, .07),)))
    Q((-1.70, -1.24), (181, 359), g, plating(.06, hatch=0, vent=.35, notes=0, wear=1.5, soot=((0, -.9, .07),)))
    rows = [R.P(T0(1.44), -360 * j / 48) for j in range(48)]                  # intake lip
    c = at_(1.44)
    lip = lambda q, a: [c + FW * a * k + (p - c) * q for p in rows]
    grid_tube(M, [lip(1.00, -.05), lip(1.09, -.02), lip(1.115, .06), lip(1.08, .16), lip(1.0, .20), lip(.93, .16), lip(.90, .04), lip(.87, -.34)], bl, B, (False, False), mirror=True, drawn=True)
    fan(M, S, at_(1.16, 0, .03), .645 * k, B, 20, sq=1.02, ax=FW)
    for i in range(4):                                                        # guard vanes across the intake
        a = math.pi / 4 + i * math.pi / 2
        e = X_ * math.cos(a) + UPW * math.sin(a)
        tube(M, [at_(1.40) + e * .10 * k, at_(1.46) + e * .68 * k], .022 * k, S.mat("gun"), B, 8, 6, mirror=True)
    lathe(M, [(.11 * k, -.05 * k), (.12 * k, .02 * k), (.06 * k, .10 * k), (.0002, .12 * k)], at_(1.40), FW, st, B, 18, True, caps=(False, False))
    engine(M, S, at_(-1.74), .54 * k, .62 * k, B, petals=18, ax=-FW)
    for s in (-1, 1):                                                         # strake and vernier nozzles underneath
        turnpart(M, [(.07, 0), (.11, .16), (.09, .16), (.05, .02)], real(at_(.45, s * .34, -.80)), -UPW, g, 16, B, True, caps=(False, False))
        turnpart(M, [(.085, .12), (.04, .11), (0, .11)], real(at_(.45, s * .34, -.80)), -UPW, "light", 14, B, True, caps=(False, False))
    lamp(M, S, at_(.30, .87, .10), X_, .055 * k, B, "red", True)
    aerial(M, S, at_(1.2, 0, .82), UPW - FW * .3, .45 * k, B, True)
    # --- fins
    F = Wing([(0.0, (1.04 * k, -4.55 * k, 3.58 * k), 1.85 * k, .16 * k), (.60, (1.26 * k, -5.05 * k, 4.42 * k), 1.40 * k, .12 * k), (1.0, (1.40 * k, -5.42 * k, 4.94 * k), 1.02 * k, .07 * k)])
    solid(M, F, 0, 1, 8, dk, RT, 22, (-1, 1), off=-.003, mirror=True)
    for sg in (1, -1):
        U = lambda a, b: (a, b) if sg > 0 else (-b, -a)
        plate(M, F, (.02, .56), U(.02, .80), -.0005, .028 * K, en, RT, art=H(size=.09), **{**kw, "step": .22 * K})
        plate(M, F, (.565, .985), U(.02, .80), -.0005, .028 * K, bl, RT, art=H(size=.08, hatch=0, words=[("07", .1 * sg, 0, .24 * K, 0, "mark2" if False else "accent", .20)]), **{**kw, "step": .22 * K})
        plate(M, F, (.08, .95), U(.805, .985), -.0005, .026 * K, en, "fin.L", art=H(size=.08, hatch=0, vent=0, stripe=[("accent", "y", .7, .2)]), **{**kw, "step": .22 * K})
    lamp(M, S, F.P(.99, .4), unit(at(.2, -.3, 1)), .045 * k, RT, "red", True)
    lathe(M, [(.0004, -.05 * k), (.045 * k, -.03 * k), (.05 * k, .30 * k), (.03 * k, .5 * k), (.0004, .56 * k)], F.P(1.0, .3) - Z_ * .01 * k, MUZZLE, g, RT, 14, True)


SHIP_BONES = [(RT, None, (0, 0, 0), (0, 0, .8)), ("ramp", RT, HINGE, (0, -5.6, .70)), ("engine.L", RT, PIV, (PIV[0], PIV[1] + .9, PIV[2] + .7)), ("door.L", RT, (1.70, .50, 2.3), (1.70, .50, 2.9)),
         ("gunner", RT, (1.62, 2.86, 1.72), (1.62, 2.86, 2.2)), ("fin.L", RT, (1.16, -6.0, 3.9), (1.35, -6.2, 4.6)), ("chin", RT, (0, 5.55, 1.0), (0, 5.55, .7))]


def build_dropship():
    return build_place("Division Dropship", 7.0, {"dropship_hull": lambda M, S: (hull(M, S), cabin(M, S)), "dropship_bay": lambda M, S: (bay(M, S), ramp(M, S), gunner(M, S)), "dropship_wings": wings}, SHIP_BONES, res=1150, use=("darkglass",), glass=((.05, .10, .13), .34),
                       paints=dict(CRADLE_PAINT, accent_=((.64, .42, .05), (.42, .26, .03)), white_=((.60, .60, .58), (.46, .46, .44))),
                       paint=((.500, .510, .515), (.400, .412, .420)), aged=(.560, .555, .530), second=((.150, .170, .195), (.098, .112, .132)), accent=((.720, .470, .040), (.560, .350, .030)), mark=(.040, .055, .080), mark2=(.70, .72, .74), glow=(.17, .48, 1.0),
                       grime=1.0, wear=-.020, streak=(.40, (.10, .085, .065)), matte=.36)


if __name__ == "__main__":
    finish(build_dropship(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
