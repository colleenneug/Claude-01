# ----------------------------------------------------------------------------
#  Vehicles: a body as one smooth shell, cut into real panels along shut lines
# ----------------------------------------------------------------------------
class Shell:
    """Body of a car as stacked outlines. rows: (z, half width, front end, back end, squareness), bottom first.
    t = height, u = degrees round: 0 nose, 90 right-hand side, 180 tail. dent: list of (x, f, z, radius, depth)."""

    def __init__(self, rows, dents=()):
        self.z, self.v, self.dents = [r[0] for r in rows], [list(r[1:]) for r in rows], [(np.array(d[:3], float), d[3], d[4]) for d in dents]

    def row(self, z):
        return hermite(self.z, self.v, min(max(z, self.z[0]), self.z[-1]))

    def u(self, z, f, side=1):
        """Where on the outline this place along the car lies."""
        a, f0, f1, n = self.row(z)
        c, b = (f0 + f1) / 2, (f0 - f1) / 2
        q = max(-1.0, min(1.0, (f - c) / b))
        return side * math.degrees(math.acos(math.copysign(abs(q) ** (n / 2), q)))

    def raw(self, t, u):
        a, f0, f1, n = self.row(t)
        c, b, s_, c_ = (f0 + f1) / 2, (f0 - f1) / 2, math.sin(rad(u)), math.cos(rad(u))
        p = np.array((a * math.copysign(abs(s_) ** (2 / n), s_), c + b * math.copysign(abs(c_) ** (2 / n), c_), t))
        for o, r, d in self.dents:
            e = np.linalg.norm(p - o) / r
            if e < 1:
                p[:2] -= (p[:2] - np.array((0, c))) / (np.linalg.norm(p[:2] - np.array((0, c))) + 1e-6) * d * (1 - e * e) ** 2
        return p

    def P(self, t, u):
        p = self.raw(t, u)
        return g3(*p)

    def C(self, t, u):
        a, f0, f1, n = self.row(t)
        p = self.raw(t, u)
        return g3(p[0] * .3, min(max(p[1], f1 + a), f0 - a) if f0 - f1 > 2 * a else (f0 + f1) / 2, t)

    def N(self, t, u):
        return _normal(self, t, u, .010, .6)


class Deck:
    """Bonnet, roof or boot lid: t = place along the car, u = across. rows: (f, z, half width, crown)."""

    def __init__(self, rows, warp=None):
        rows = sorted(rows)
        self.f, self.v, self.warp = [r[0] for r in rows], [list(r[1:]) for r in rows], warp

    def P(self, t, u):
        z, w, k = hermite(self.f, self.v, min(max(t, self.f[0]), self.f[-1]))
        x = u * w
        return g3(x, t, z - k * abs(u) ** 2.4 + (self.warp(x, t) if self.warp else 0))

    def C(self, t, u):
        return self.P(t, u) - Z_

    def N(self, t, u):
        return _normal(self, t, u, .010, .02)


class Swing:
    """Any surface turned about a hinge, for doors that stand open."""

    def __init__(self, s, p, ax, deg):
        self.s, self.o, self.R = s, g3(*p), np.array(Matrix.Rotation(rad(deg), 3, Vector(tuple(ax))))

    def P(self, t, u):
        return self.o + self.R @ (self.s.P(t, u) - self.o)

    def C(self, t, u):
        return self.o + self.R @ (self.s.C(t, u) - self.o)

    def N(self, t, u):
        return self.R @ self.s.N(t, u)

    def q(self, *p):
        """A plain place (x, f, z) after the swing."""
        v = self.o + self.R @ (g3(*p) - self.o)
        return v[0] / K, -v[1] / K, v[2] / K


class Inward:
    """The same surface seen from inside: liners and door cards."""

    def __init__(self, s):
        self.P, self.C, self.N = s.P, s.C, lambda t, u: -s.N(t, u)


def cutout(M, H, z0, z1, f0, f1, side, mat, art=None, th=.022, off=0.0, bone=RT, step=.16, bev=.010, seed=None, back=False, on=None, ez=(), ef=(), lip=.012):
    """Panel of a shell between two heights and two places along it. z0, z1: numbers or functions of f; f0, f1: numbers or functions of z. on: the swung shell to lay it on."""
    lo, hi = (z0 if callable(z0) else (lambda f: z0)), (z1 if callable(z1) else (lambda f: z1))
    a_, b_ = (f0 if callable(f0) else (lambda z: f0)), (f1 if callable(f1) else (lambda z: f1))
    zm = (lo((a_(.5) + b_(.5)) / 2) + hi((a_(.5) + b_(.5)) / 2)) / 2
    F = lambda b, z: a_(z) + (b_(z) - a_(z)) * b
    T0, T1 = (lambda b: lo(F(b, zm))), (lambda b: hi(F(b, zm)))
    mid = lambda a: (T0(.5) + (T1(.5) - T0(.5)) * a)
    U0, U1 = (lambda a: H.u(mid(a), a_(mid(a)), side)), (lambda a: H.u(mid(a), b_(mid(a)), side))
    return plate(M, on or H, (0, 1), (0, 1), off * K, th * K, mat, bone, T0=T0, T1=T1, U0=U0, U1=U1, bev=bev * K, step=step * K, lip=lip * K, art=art, seed=seed, back=back, ea=ez, eb=ef)


def cutout2(M, H, z0, z1, u0, u1, mat, art, off=0.0, th=.024, seed=None, bone=RT):
    return plate(M, H, (z0, z1), (u0, u1), off * K, th * K, mat, bone, bev=.010 * K, step=.11 * K, lip=.014 * K, art=art, seed=seed)


def strip(M, pts, w, d, mat, out, bone=RT):
    """Pillar: a box section swept along points; out: which way its broad face looks."""
    P = np.array([g3(*p) for p in pts])
    T = np.gradient(P, axis=0)
    o = g3(*out) / K
    R = []
    for p, t in zip(P, T):
        t = unit(t)
        n = unit(o - t * float(o @ t))
        b = np.cross(t, n)
        e = .16
        R.append([p + b * x * w / 2 * K + n * y * d / 2 * K for x, y in ((-1 + e, -1), (1 - e, -1), (1, -1 + e * 2), (1, 1 - e * 2), (1 - e, 1), (-1 + e, 1), (-1, 1 - e * 2), (-1, -1 + e * 2))])
    grid_tube(M, R, mat, bone)


def arch(fc, r, zc):
    """Lower edge of a panel that has to clear a wheel."""
    return lambda f, z0: max(z0, zc + math.sqrt(max(0.0, r * r - (f - fc) ** 2))) if abs(f - fc) < r else z0


def tyre(M, c, r, w, side, flat=0.0, mats=("hose", "steel"), spokes=5, bone=RT, bare=False, steer=0, lean=0, hub=.62, rim=True):
    """Wheel: c is the hub, flat: how far the rubber has sunk (0 .. 1), bare: burnt down to its wires."""
    X = turn(steer, 0, lean)[0] * side
    A = Z_ - X * float(Z_ @ X)
    A = unit(A)
    B = np.cross(X, A)
    o = g3(*c)
    ri = r * hub
    prof = [(ri, -w * .42), (ri * 1.06, -w * .50), (r * .86, -w * .56), (r * .965, -w * .47), (r, -w * .32), (r * 1.004, 0), (r, w * .32), (r * .965, w * .47), (r * .86, w * .56), (ri * 1.06, w * .50), (ri, w * .42)]
    n = 40
    floor = -r * (1 - .16 * flat) * K                                         # the rim drops as the rubber gives way
    R = []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = A * math.cos(a) + B * math.sin(a)
        ring = []
        for q, h in prof:
            p = d * q * K + X * h * K
            low = float(p @ Z_)
            if low < floor:
                sink = floor - low
                p = p + Z_ * sink + X * math.copysign(sink * 1.15 * min(1, abs(h) / (w * .3)), h)
            ring.append(o + p)
        R.append(ring)
    R.append(R[0])
    if bare:                                                                  # steel wires left of a burnt tyre
        for h in np.linspace(-.40, .40, 6):
            pts = [tuple((o + (A * math.cos(a) + B * math.sin(a)) * r * .93 * K + X * h * w * K)[[0, 1, 2]]) for a in np.linspace(0, 2 * math.pi, 33)]
            grid_tube(M, rings_along([np.array(p) for p in pts], lambda i: [(.006 * K * math.cos(k), .006 * K * math.sin(k)) for k in np.linspace(0, 2 * math.pi, 6)[:-1]]), "rustbare", bone, (False, False))
    else:
        grid_tube(M, R, mats[0], bone, (False, False))
        for i in range(n):                                                    # tread blocks
            a = 2 * math.pi * (i + .5) / n
            d, e = A * math.cos(a) + B * math.sin(a), B * math.cos(a) - A * math.sin(a)
            if float(d @ Z_) * r * K < floor * .97:
                continue
            for h in (-.30, 0, .30):
                box(M, (o + d * r * 1.004 * K + X * h * w * K + e * (.010 if h == 0 else 0) * K, e, X, d), (r * .125 * K, w * .25 * K, .014 * K), mats[0], bone, .002 * K, 1)
    if not rim:
        return
    m = mats[1]
    f3 = lambda v: (v[0], -v[1], v[2])
    turnpart(M, [(ri * 1.05, -w * .50), (ri * 1.09, -w * .46), (ri * .96, -w * .38), (ri * .92, 0), (ri * .96, w * .36), (ri * 1.09, w * .44), (ri * 1.05, w * .48), (ri * .93, w * .40), (ri * .86, w * .10), (ri * .84, -w * .30)], c, X, m, 36, bone, caps=(False, False))
    turnpart(M, [(0, w * .30), (ri * .17, w * .29), (ri * .20, w * .24), (ri * .20, w * .06), (0, w * .04)], c, X, m, 18, bone, caps=(False, False))
    for i in range(spokes):
        a = 2 * math.pi * i / spokes + .3
        d, e = A * math.cos(a) + B * math.sin(a), B * math.cos(a) - A * math.sin(a)
        box(M, (o + (d * ri * .55 + X * w * .20) * K, d, e, X), (ri * .80 * K, ri * .23 * K, w * .16 * K), m, bone, .008 * K, 2, taper=(1, 1))
        turnpart(M, [(.010, 0), (.010, .012), (0, .013)], f3((o + (d * ri * .115 + X * w * .29) * K) / K), X, m, 6, bone, caps=(False, False))
    turnpart(M, [(ri * .60, -w * .10), (ri * .62, -w * .06), (ri * .62, -w * .02), (ri * .30, 0)], c, X, "rustbare", 24, bone, caps=(False, False))        # brake disc


def burnt_seat(M, p, yaw=0, recline=14, w=.50, mat="rusty", bench=False):
    """What fire leaves of a seat: tube frame and springs."""
    q = place(p, yaw)
    P = lambda *v: tuple(q(*v))
    s, c = math.sin(rad(recline)), math.cos(rad(recline))
    B = lambda a, h: P(a, -.24 - h * s, .20 + h * c)
    h = w / 2
    run(M, [P(-h, .25, .16), P(-h, -.24, .16), P(h, -.24, .16), P(h, .25, .16), P(-h, .25, .16)], .013, mat, 6, .04)
    run(M, [B(-h, 0), B(-h * .96, .50), B(-h * .6, .60), B(h * .6, .60), B(h * .96, .50), B(h, 0)], .013, mat, 6, .06)
    for k in (-1, 1) if not bench else ():
        run(M, [B(.06 * k, .60), B(.06 * k, .70), B(.11 * k, .72)], .007, mat, 5)
    if not bench:
        run(M, [B(-.12, .72), B(-.13, .80), B(-.08, .86), B(.08, .86), B(.13, .80), B(.12, .72), B(-.12, .72)], .009, mat, 6, .03)
    n = 4 if not bench else 9
    for i in range(n):                                                        # zigzag springs in the seat and the back
        x = -h + w * (i + .5) / n
        run(M, [P(x + (.035 if j % 2 else -.035), .24 - .48 * j / 12, .165 + .02 * math.sin(j)) for j in range(13)], .0035, mat, 4)
        run(M, [B(x + (.035 if j % 2 else -.035), .03 + .54 * j / 12) for j in range(13)], .0035, mat, 4)
    for a in (-1, 1):
        cube(M, *P(a * h * .8, 0, .07), .05, .46, .12, mat, .006, 1, yaw)


def steering(M, p, r=.18, tilt=62, mat="rusty", bent=.03):
    c = np.array(p, float)
    F, U = np.array((0, -math.sin(rad(tilt)), math.cos(rad(tilt)))), np.array((0, math.cos(rad(tilt)), math.sin(rad(tilt))))       # toward the driver, up along the wheel
    pts = [tuple(c + np.array((r * math.cos(a), 0, 0)) + U * r * math.sin(a) + F * bent * math.sin(a * 2 + 1)) for a in np.linspace(0, 2 * math.pi, 29)]
    run(M, pts, .011, mat, 7, ends=(False, False))
    for a in (.2, 2.9, 4.7):
        run(M, [tuple(c + F * -.02), tuple(c + np.array((r * math.cos(a), 0, 0)) + U * r * math.sin(a))], .009, mat, 6)
    run(M, [tuple(c), tuple(c - F * .42)], .020, mat, 8)


# --------------------------------------------------------------- containers ---
class Dented:
    """A surface with real dents. spots: [(x, f, z, radius, depth)] in real metres."""

    def __init__(self, s, spots):
        self.s, self.d = s, [(g3(*p[:3]), p[3] * K, p[4] * K) for p in spots]

    def P(self, t, u):
        p = self.s.P(t, u)
        n = self.s.N(t, u)
        for o, r, d in self.d:
            e = np.linalg.norm(p - o) / r
            if e < 1:
                p = p - n * d * (1 - e * e) ** 2
        return p

    def C(self, t, u):
        return self.s.C(t, u) - self.s.N(t, u) * .2

    def N(self, t, u):
        return _normal(self, t, u, .006, .006)


def boxpaint(words=(), old=.30, seed=0, extra=None, patches=0, fat=1.0):
    """Side of a container that has crossed the sea too often: faded, chalky, scraped, rust bleeding from every seam."""
    def art(d):
        g = d.rng.uniform
        d.m["tone"] = np.clip(.5 + .28 * noise2(d, 1.6) + .25 * (d.y / d.t), 0, 1).astype(np.float32)
        for t, x, y, h, rot in words:
            d.text(t, x * K, y * K, h * K, rot, "decal", .17)
        flake(d, old, .34, streaks=int(7 * d.w / K))
        d.runs([(g(-.5, .5) * d.w, g(.30, .5) * d.t) for _ in range(int(6 * d.w / K))], (.2 * K, 1.5 * K), .028 * K, .85)
        d.scrapes(int(5 * d.w / K / fat), (.15 * K, 1.1 * K), (.0040 * fat * K, .0085 * fat * K))      # never thinner than a pixel
        q = (.10 + .07 * noise2(d, .5)) * K - (d.y + d.t * .5)              # rust creeping up from the bottom
        d.paint("run", -q, .9, .06 * K)
        for _ in range(patches):
            patch(d, g(-.35, .35) * d.w, g(-.3, .3) * d.t, g(.25, .5) * K, g(.25, .45) * K, g(-4, 4), .2)
        if extra:
            extra(d)
    return art


def container(M, S, p=(0, 0, 0), yaw=0, mat="enamel", code="EBCU 417 209 3", swing=(0, 0), L=6.058, W=2.438, H=2.591, seed=1, dents=(), bones=(RT, RT), old=.30, lite=False, bone=RT, name="22G1", part=None):
    """Steel box as used on ships; the doors are at its +x end. dents: (side, along, up, radius, depth). lite: for stacks, closed and without an inside.
    part: "walls" or "frame" makes only that half, so that each can have a texture of its own."""
    q = place(p, yaw)
    X, F = q.X, q.F
    P = lambda *v: tuple(q(*v))
    role = lambda m: S.mat(m)
    bar = lambda x, f, z, w, l, h, m=mat, b=.006: None if part == "walls" else cube(M, *P(x, f, z), w, l, h, m, b, 1, yaw, bone=bone)
    wall = lambda *a, **k: None if part == "frame" else plate(M, *a, **k)
    for s in (1, -1):                                                         # long sides
        n = F * s
        r = np.cross(Z_, n)
        h, w = H - .245, L - .30
        R = Ribs((g3(*P(0, s * (W / 2 - .046), .155 + h / 2)), r, Z_, n), .2754 * K, .036 * K, .50, .13)
        spots = [(*P(a, s * W / 2, z), rr, dd) for side, a, z, rr, dd in dents if side == s]
        T = [(code, w * .5 - 1.02, h * .5 - .24, .125, 0), (name, w * .5 - .42, h * .5 - .43, .10, 0), ("%02d" % (seed * 7 % 90 + 10), -w * .5 + .62, h * .5 - .55, .42, 0)]
        wall(Dented(R, spots) if spots else R, (-h / 2 * K, h / 2 * K), (-w / 2 * K, w / 2 * K), -.005 * K, .011 * K, role(mat), bone, eb=R.knots(-w / 2 * K, w / 2 * K), bev=.001 * K, step=(.20 if spots else 1.0) * K, lip=.004 * K, art=boxpaint(T, old, patches=1 if s < 0 else 0, fat=1.7 if lite else 1.0), seed=seed * 10 + s, back=0 if lite else .45)
        bar(0, s * (W / 2 - .030), H - .062, L - .30, .060, .062)              # rails
        bar(0, s * (W / 2 - .026), .082, L - .30, .050, .150)
        for x in (-1.03, 1.03):                                               # pockets for a forklift
            bar(x, s * (W / 2 - .004), .080, .36, .016, .110, "dark", .003)
            for z in (.132, .028):
                bar(x, s * (W / 2 + .004), z, .42, .012, .014)
    h, w = H - .245, W - .28                                                  # closed end
    n = -X
    R = Ribs((g3(*P(-L / 2 + .052, 0, .155 + h / 2)), np.cross(Z_, n), Z_, n), .24 * K, .040 * K, .50, .13)
    spots = [(*P(-L / 2, a, z), rr, dd) for side, a, z, rr, dd in dents if side == 0]
    wall(Dented(R, spots) if spots else R, (-h / 2 * K, h / 2 * K), (-w / 2 * K, w / 2 * K), -.005 * K, .011 * K, role(mat), bone, eb=R.knots(-w / 2 * K, w / 2 * K), bev=.001 * K, step=(.2 if spots else 1.0) * K, lip=.004 * K, art=boxpaint([(code, w * .5 - 1.02, h * .5 - .24, .115, 0), (name, w * .5 - .42, h * .5 - .42, .09, 0)], old, fat=1.7 if lite else 1.0), seed=seed * 10 + 3, back=0 if lite else .45)
    w, l = W - .13, L - .30                                                   # roof, ribs across
    R = Ribs((g3(*P(0, 0, H - .050)), X, np.cross(Z_, X), Z_), .209 * K, .020 * K, .50, .16)
    spots = [(*P(a, z, H), rr, dd) for side, a, z, rr, dd in dents if side == 2]
    wall(Dented(R, spots) if spots else R, (-w / 2 * K, w / 2 * K), (-l / 2 * K, l / 2 * K), -.005 * K, .011 * K, role(mat), bone, eb=R.knots(-l / 2 * K, l / 2 * K), bev=.001 * K, step=(.3 if spots else 1.2) * K, lip=.004 * K, art=boxpaint([], old + .10, fat=1.7 if lite else 1.0), seed=seed * 10 + 4, back=0 if lite else .45)
    if part == "walls":
        return
    for x in (-1, 1):                                                         # corner posts, castings, end beams
        for s in (-1, 1):
            bar(x * (L / 2 - .075), s * (W / 2 - .070), H / 2, .140, .135, H - .22)
            for z in (.059, H - .059):
                bar(x * (L / 2 - .087), s * (W / 2 - .079), z, .182, .166, .122, mat, .010)
                for a, b, nn, ww in ((x * (L / 2 + .0045), s * (W / 2 - .079), X * x, .10), (x * (L / 2 - .087), s * (W / 2 + .0045), F * s, .115)):
                    face(M, S, g3(*P(a, b, z)), np.cross(Z_, nn), Z_, ww * K, .078 * K, "dark", lambda d: (d.sink(d.box(0, 0, d.w - .010 * K, d.t - .010 * K, 0, .030 * K), .010, .002), d.paint("cut", d.box(0, 0, d.w - .016 * K, d.t - .016 * K, 0, .028 * K))), .003 * K, 0, .024 * K, bone, .001 * K, .1 * K, .004 * K, False)
        bar(x * (L / 2 - .050), 0, H - .070, .080, W - .30, .120)
        bar(x * (L / 2 - .050), 0, .078, .080, W - .30, .140)
    if not lite:
        for i in range(13):                                                   # floor on its cross members
            a = -L / 2 + .3 + (L - .6) * i / 12
            beam(M, P(a, -W / 2 + .05, .075), P(a, W / 2 - .05, .075), .045, .12, mat, "C", .006, bone=bone)
        for i in range(6):
            pan(M, S, *P(0, (i - 2.5) * (W - .14) / 6, .150), L - .20, (W - .14) / 6 - .003, "wood", lambda d: (d.scuffs(24, (.1 * K, .7 * K)), d.scrapes(10, (.1 * K, .9 * K), (.002 * K, .008 * K)), d.stain(d.rng.uniform(-.4, .4) * d.w, 0, .25 * K, .6), [d.groove(np.abs(d.x - k * K), .005 * K, .003) for k in (-1.8, -.6, .6, 1.8)], [d.sink(d.disc(k * K, 0, .008 * K), .002, .001) for k in (-2.4, -1.2, 0, 1.2, 2.4)]), .028, "up", bev=.003, step=1.0, yaw=yaw, seed=seed * 20 + i, bone=bone)
        for s in (-1, 1):                                                     # rings to tie the load to
            for a in np.linspace(-L / 2 + .5, L / 2 - .5, 6):
                c = P(a, s * (W / 2 - .085), .20)
                run(M, [tuple(np.array(c) + np.array((.03 * math.cos(k), 0, .03 * math.sin(k)))) for k in np.linspace(0, 6.2832, 13)], .006, "steel", 5, ends=(False, False), bone=bone)
    lw, hz = W / 2 - .148, H - .30                                            # doors
    for k, (s, ang) in enumerate(zip((1, -1), swing)):
        D = Hung(P(L / 2 - .012, s * (W / 2 - .148), .150), -F * s, X, ang)
        b = bones[k]
        B = lambda *a, D=D, b=b, **kw: D.bar(M, *a, bone=b, **kw)
        for w_ in (.040, lw - .040):
            B(w_, -.022, hz / 2, .078, .050, hz, mat)
        for z in (.040, hz - .040):
            B(lw / 2, -.022, z, lw - .15, .050, .080, mat)
        n = D.N                                                               # pressed sheet, ribs level
        ph = hz - .14
        R = Ribs((g3(*D.q(lw / 2, -.034, hz / 2)), Z_, np.cross(n, Z_), n), .46 * K, .034 * K, .52, .12)
        words = [(code, .73, -.02, .088, -90), (name, .60, .23, .075, -90), ("MAX GROSS 30480 KG", .14, -.02, .046, -90), ("TARE 2230 KG", .07, .083, .046, -90), ("NET 28250 KG", .0, .083, .046, -90), ("CU CAP 33.2 CU M", -.07, .021, .046, -90)] if s < 0 else [("KEEP DRY", .60, 0, .075, -90)]
        words = [(t, x, -y, hh, rot) for t, x, y, hh, rot in words]
        plate(M, R, (-(lw - .15) / 2 * K, (lw - .15) / 2 * K), (-ph / 2 * K, ph / 2 * K), 0, .005 * K, role(mat), b, eb=R.knots(-ph / 2 * K, ph / 2 * K), bev=.001 * K, step=.6 * K, lip=.004 * K, art=boxpaint(words, old * .8, fat=1.7 if lite else 1.0), seed=seed * 10 + 5 + k, back=.45)
        if not lite:                                                          # its inside is a sheet of its own, without the lettering
            R = Ribs((g3(*D.q(lw / 2, -.038, hz / 2)), Z_, np.cross(n, Z_), -n), .46 * K, -.034 * K, .52, .12)
            plate(M, R, (-(lw - .15) / 2 * K, (lw - .15) / 2 * K), (-ph / 2 * K, ph / 2 * K), 0, .002 * K, role(mat), b, eb=R.knots(-ph / 2 * K, ph / 2 * K), bev=.0005 * K, step=.6 * K, lip=.004 * K, art=boxpaint([], old * .8, fat=1.7 if lite else 1.0), seed=seed * 10 + 7 + k)
        for w_, z, l, h in ((.004, hz / 2, .022, hz + .02), (lw - .002, hz / 2, .022, hz + .02), (lw / 2, .004, lw, .020), (lw / 2, hz - .004, lw, .020)):       # rubber lip
            B(w_, -.006, z, l, .034, h, "hose", bev=.006)
        for z in (.18, hz * .36, hz * .64, hz - .18):                          # hinges
            B(.030, .012, z, .115, .014, .085, mat)
            c = D.q(-.036, .010, z - .060)
            turnpart(M, [(0, 0), (.015, .002), (.016, .006), (.016, .116), (.013, .122), (0, .123)], c, Z_, "steel", 10, b, caps=(False, False))
            B(-.012, .010, z, .052, .022, .062, mat)
        for i, w_ in enumerate((lw * .30, lw * .80)):                          # lock rods with cams, brackets and handles
            a = D.q(w_, .050, -.055)
            turnpart(M, [(.017, 0), (.017, hz + .110)], a, Z_, "steel", 12, b)
            for z, up in ((-.050, 1), (hz + .050, -1)):
                B(w_, .050, z, .060, .040, .030, "steel", bev=.006)
                B(w_ + .022, .040, z + .012 * up, .026, .056, .022, "steel", bev=.005)
                if ang == 0:
                    B(w_, .036, z - .018 * up, .13, .030, .024, "steel", bev=.004)
            for z in (.13, hz * .30, hz * .62, hz - .13):
                B(w_, .044, z, .085, .046, .055, mat, bev=.010, seg=2)
                for e in (-.032, .032):
                    turnpart(M, [(.009, 0), (.009, .006), (0, .008)], D.q(w_ + e, .067, z), n, "steel", 6, b, caps=(False, False))
            z = 1.02 + .16 * i - .15
            sx = -1 if i else 1
            B(w_ + .012 * sx, .062, z, .055, .030, .055, "steel", bev=.006)
            run(M, [D.q(w_ + .02 * sx, .076, z), D.q(w_ + .10 * sx, .088, z - .004), D.q(w_ + .30 * sx, .088, z - .010), D.q(w_ + .42 * sx, .082, z - .012)], .011, "steel", 7, .03, bone=b)
            B(w_ + .33 * sx, .055, z - .004, .050, .040, .075, mat, bev=.006)
            B(w_ + .33 * sx, .082, z + .022, .034, .030, .012, "steel", bev=.004)
            if i and ang == 0:                                                # padlock and customs seal
                B(w_ + .33 * sx, .096, z - .055, .044, .020, .040, "brass", bev=.005, seg=2)
                run(M, [D.q(w_ + (.33 + e) * sx, .096, z + o) for e, o in ((-.014, -.036), (-.014, -.006), (0, .004), (.014, -.006), (.014, -.036))], .004, "steel", 6, .006, bone=b)
        D.flat(M, S, .22 if s < 0 else lw - .24, -.004 + .022, hz * .30 + .12, .20, .13, "steel", lambda d: ([d.paint("decal", d.box(-.02 * K + .01 * K * (j % 2), (.045 - .015 * j) * K, (.13 - .02 * (j % 3)) * K, .005 * K), .8) for j in range(6)], d.bolts(.012 * K, .005 * K), d.scrapes(5, (.02 * K, .07 * K), (.001 * K, .002 * K))), .004, b, seed=seed)


# ------------------------------------------------------------ heavy machines ---
def crawler(M, x, f0, f1, h, w, shoe=.24, mats=("rusty", "gun", "steel"), wheels=5, bone=RT, lift=.0, slack=.05, missing=(), out=1):
    """Tank track from f0 (back) to f1 (front), h high, w wide, centred on x: shoes, drive wheel, idler, road wheels, side frame."""
    r = h / 2 - .06
    a0, a1 = np.array((f0 + r, r + .06)), np.array((f1 - r, r + .06))
    L = np.linalg.norm(a1 - a0)
    arc = math.pi * r
    total = 2 * L + 2 * arc
    n = int(round(total / shoe))

    def at_(s):
        s %= total
        if s < L:                                                             # along the ground, front to back
            return np.array((f1 - r - s, .06)), np.array((-1.0, 0.0))
        s -= L
        if s < arc:
            a = -math.pi / 2 - s / r
            return a0 + r * np.array((math.cos(a), math.sin(a))), np.array((math.sin(a), -math.cos(a)))
        s -= arc
        if s < L:
            t = s / L
            return np.array((f0 + r + s, 2 * r + .06 - slack * math.sin(math.pi * t * 2) ** 2)), np.array((1.0, 0.0))
        s -= L
        a = math.pi / 2 - s / r
        return a1 + r * np.array((math.cos(a), math.sin(a))), np.array((math.sin(a), -math.cos(a)))
    for i in range(n):
        if i in missing:
            continue
        p, t = at_(total * i / n)
        nn = np.array((t[1], -t[0]))                                          # out of the loop
        if (p - (a0 + a1) / 2) @ nn < 0:
            nn = -nn
        T, N_ = MUZZLE * t[0] + Z_ * t[1], MUZZLE * nn[0] + Z_ * nn[1]
        c = g3(x, p[0], p[1])
        box(M, (c, X_, T, N_), (w * K, (total / n - .022) * K, .045 * K), mats[0], bone, .008 * K, 1)
        box(M, (c + N_ * .045 * K, X_, T, N_), (w * .96 * K, .035 * K, .060 * K), mats[0], bone, .008 * K, 1)
        for s in (-1, 1):
            box(M, (c - N_ * .045 * K + X_ * s * w * .16 * K, X_, T, N_), (.045 * K, .11 * K, .070 * K), mats[2], bone, .008 * K, 1)
    for k, c in enumerate((a0, a1)):                                          # drive wheel with teeth, smooth idler
        rr = r - .055
        turnpart(M, [(0, -w * .40), (rr * .35, -w * .40), (rr * .42, -w * .30), (rr * .80, -w * .26), (rr * .98, -w * .30), (rr, -w * .24), (rr, -w * .08), (rr * .9, -w * .06), (rr * .9, w * .06), (rr, w * .08), (rr, w * .24), (rr * .98, w * .30), (rr * .80, w * .26), (rr * .42, w * .30), (rr * .35, w * .40), (0, w * .40)], (x, *c), X_, mats[1], 28, bone, caps=(False, False))
        for i in range(8):
            a = rad(45 * i)
            turnpart(M, [(.028, 0), (.028, .016), (.016, .02), (0, .02)], (x + out * w * .26, c[0] + rr * .6 * math.cos(a), c[1] + rr * .6 * math.sin(a)), X_ * out, mats[2], 6, bone, caps=(False, False))
        if k == 0:
            for i in range(16):
                a = rad(22.5 * i)
                e, tt = MUZZLE * math.cos(a) + Z_ * math.sin(a), Z_ * math.cos(a) - MUZZLE * math.sin(a)
                box(M, (g3(x, *c) + e * (rr + .02) * K, X_, tt, e), (w * .10 * K, .07 * K, .09 * K), mats[2], bone, .012 * K, 1)
    for i in range(wheels):
        c = (f0 + r + (f1 - f0 - 2 * r) * (i + .5) / wheels, .06 + .245 * h / 1.2)
        q = .22 * h / 1.2
        turnpart(M, [(0, -w * .42), (q * .5, -w * .42), (q * .6, -w * .36), (q, -w * .36), (q, -w * .10), (q * .8, -w * .07), (q * .8, w * .07), (q, w * .10), (q, w * .36), (q * .6, w * .36), (q * .5, w * .42), (0, w * .42)], (x, *c), X_, mats[1], 20, bone, caps=(False, False))
    for i in range(2):
        c = (f0 + r + (f1 - f0 - 2 * r) * (i + .5) / 2, h - .20)
        turnpart(M, [(0, -w * .3), (.08, -w * .3), (.08, w * .3), (0, w * .3)], (x, *c), X_, mats[1], 14, bone, caps=(False, False))
    cube(M, x, (f0 + f1) / 2, h * .53, w * .46, L * .98, h * .34, mats[1], .02, 1, bone=bone)
    cube(M, x + out * w * .30, (f0 + f1) / 2, h * .60, w * .16, L * .86, h * .16, mats[0], .02, 1, bone=bone)
