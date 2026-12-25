# ============================================================================
#  THE SEVEN WORKSHOPS - each builds every gun in its own way
#  A maker changes the shape of the metal, how panels are cut, painted and lit,
#  swaps shared parts for its own, and hangs its own work on the finished gun.
# ============================================================================
def top_of(d, f):
    q = d.at(f - d.f0)
    return q[1] + q[4], q[1] - q[3], q[2]                                # upper z, lower z, half width


def body_of(D):
    """Receiver of any gun; None for the pistol, whose slide has to run free."""
    return D.get("up")


def around(d, f, a, off=0.0):
    """Point on the skin of a duct at f. a: degrees from the belly (0) over the left flank (90) to the top (180)."""
    q = d.at(f - d.f0)
    n = d.n or STYLE.n or 7
    s, k = math.sin(rad(a)), -math.cos(rad(a))
    m, r = (q[4] - q[3]) / 2, (q[4] + q[3]) / 2
    return at((abs(s) ** (2 / n) * q[2] + off * s) * (1 if s >= 0 else -1), f, q[1] + m + math.copysign(abs(k) ** (2 / n), k) * r + off * k)


def clear_of(d, f, z, off):
    """Point on the left flank of a duct at f, at or above height z."""
    return next((p for p in (around(d, f, a, off) for a in range(80, 172, 2)) if p[2] >= z), around(d, f, 170, off))


def band(M, d, f, w, mat, grow=.0062, bone=GB, e=.0012):
    t = f - d.f0
    d.mesh(M, mat, bone, max(0, t - w / 2), min(d.L, t + w / 2), grow=grow, e=e)


def fang(M, pts, r, mat, bone=GB, seg=10, n=None, mirror=False, root=.55):
    """Claw or thorn: a tapering, curved spike."""
    tube(M, pts, lambda k: r * max(.05, (1 - k) ** .8) * (1 if k > .12 else root + (1 - root) * k / .12), mat, bone, seg, n or 14, mirror=mirror)


def hexbolt(M, p, ax, r, h, mat, bone=GB, mirror=False):
    lathe(M, [(r * 1.34, 0), (r * 1.34, h * .20), (r * 1.22, h * .30)], p, ax, mat, bone, 18, mirror)
    lathe(M, [(r, h * .28), (r, h * .88), (r * .86, h), (r * .05, h)], p, ax, mat, bone, 6, mirror)


def halo(M, S, f, z, glasses, bone=GB, r=.0150, t=.0022, L=.0090, rise=.004, ring="gun", seg=36):
    """Ring sight on a slender post: a pane with a floating dot."""
    c = z + rise + r
    lathe(M, [(r - t * .4, 0), (r + t * .6, L * .10), (r + t, L * .5), (r + t * .6, L * .90), (r - t * .4, L), (r - t, L * .72), (r - t, L * .28), (r - t * .4, 0)], at(0, f - L / 2, c), MUZZLE, S.mat(ring), bone, seg, caps=(False, False))
    lathe(M, [(r + t * .96, 0), (r + t * 1.22, .0003), (r + t * 1.22, .0011), (r + t * .96, .0014)], at(0, f - .0007, c), MUZZLE, S.mat("steel"), bone, seg, caps=(False, False))
    slab(M, [(f - .016, z - .001), (f + .016, z - .001), (f + .008, z + rise * .8), (f + .0042, z + rise + t * 1.2), (f - .0042, z + rise + t * 1.2), (f - .008, z + rise * .8)], -.0062, .0062, S.mat("gun"), bone, .0014)
    glasses.append(([at(math.cos(a) * (r - t * .7), f, c + math.sin(a) * (r - t * .7)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], bone))
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        block(M, math.cos(a) * r * .34, f - .0006, c + math.sin(a) * r * .34, .0011, .0004, .0011, S.mat("light"), bone, .0001, 1)
    lathe(M, [(.0008, 0), (.0008, .0004), (.0002, .0004)], at(0, f - .0004, c), Y_, S.mat("light"), bone, 8, wear=False)


def painted(every):
    """Bare side panels get a coat too: all of them, or every second one."""
    n = [0]

    def fn(plain, M, S, d, t0, t1, v0, v1, role, *a, **k):
        n[0] += role == "gun"
        return plain(M, S, d, t0, t1, v0, v1, "panel" if role == "gun" and n[0] % every == 0 else role, *a, **k)
    return fn


# ------------------------------------------------------------- KOUROU ARMS ---
def _hazard(plain, d, sd, pitch, name="accent", *a, **k):
    plain(d, sd, pitch, "accent", *a, **k)


class Kourou(Maker):
    """Plain military issue: olive drab, hazard yellow, nothing that can break."""

    def __init__(self):
        yellow = ((.62, .385, .018), (.47, .280, .014))
        super().__init__("Kourou Arms", th=1.12, edge="plain", line=.0046, bolt=.0026, trim=.0016, bev=.0018, seg=2, words=("KOUROU ARMS", "KA 2217"), roles=dict(mag="enamel"),
                         colours=dict(paint=((.100, .104, .040), (.066, .070, .027)), second=yellow, accent=yellow, mark=(.60, .56, .40), mark2=(.05, .05, .05), glow=(.95, .52, .03), primer=(.12, .115, .085), wear=-.030,
                                      steel=((.046, .048, .044), (.098, .100, .094)), dark=((.020, .021, .019), (.044, .046, .042)), third=((.040, .042, .026), (.024, .026, .017)), brass=((.085, .080, .066), (.180, .170, .145), (.40, .39, .36))))
        self.ink = dict(stripes=_hazard)
        self.parts = dict(brake=self.cage, holo=self.ears, red_dot=self.ears, panel=painted(1))
        self.extras = self.fit

    def art(self, line=None, trim=None, bolts=None, cuts=(), slots=(), **k):
        return art_jog(self.line if line is None or line else 0, self.trim, self.bolt if bolts is None or bolts else 0, slots=slots, **k)

    def cage(self, plain, M, S, f, z, r=.0150, n=4, L=.052, bore=.0045, bone=GB, role="gun"):
        plain(M, S, f, z, r * .94, 2, L * .92, bore, bone, role)
        turned(M, [(r * .95, 0), (r * 1.04, .0008), (r * 1.04, .0072), (r * .95, .0080)], f + .003, z, S.mat("panel2"), bone, 32, caps=(False, False))

    def ears(self, plain, M, S, f, z, glasses, *a, **k):
        plain(M, S, f, z, glasses, *a, **k)
        g = S.mat("gun")
        for s in (1, -1):
            slab(M, [(f - .030, z - .001), (f + .030, z - .001), (f + .024, z + .020), (f + .012, z + .036), (f - .010, z + .036), (f - .024, z + .018)], s * .0205, s * .0240, g, GB, .0014)
            hexbolt(M, at(s * .0240, f, z + .0060), s * X_, .0026, .0028, S.mat("steel"))
        block(M, 0, f + .001, z + .0375, .0480, .0200, .0034, g, GB, .0012)

    def fit(self, M, S, D):
        g, y = S.mat("gun"), S.mat("panel2")
        d = body_of(D)
        if d is None:
            return
        f = d.f0 + .014
        for q, w in ((d.f0 + .010, .014), (d.f0 + d.L - .010, .014)):
            band(M, d, q, w, g, .0052 * S.th)
            z1, z0, hw = top_of(d, q)
            for z in (z1 - .011, z0 + .011):
                hexbolt(M, at(d.x(d.at(q - d.f0), z - d.at(q - d.f0)[1]) + .0052 * S.th, q, z), X_, .0030, .0032, S.mat("steel"), mirror=True)
        r = D.get("roof")
        if r is not None and r is not d and not r.bend:
            z1, z0, hw = top_of(r, r.f0 + r.L * .5)
            band(M, r, r.f0 + r.L - .012, .012, y, .0022)
        z1, z0, hw = top_of(d, f)
        for s in (1,):                                                                                      # sling loop: bent bar, nothing clever
            tube(M, [at(hw + .003, f + .002, z0 + .020), at(hw + .012, f - .002, z0 + .016), at(hw + .013, f - .004, z0 + .002), at(hw + .004, f - .002, z0 - .002)], .0022, S.mat("steel"), GB, 10, 20)


# ------------------------------------------------------------ CRADLE WORKS ---
class CradleWorks(Maker):
    """Rebuilt by hand from whatever was left: odd panels, weld beads, wire, tape and a signature."""

    def __init__(self):
        super().__init__("Cradle Works", th=1.05, edge="hand", line=.0050, bolt=.0024, bev=.0017, words=("CRADLE WORKS", "NO 12 OF 12"),
                         colours=dict(paint=((.50, .43, .30), (.36, .30, .21)), second=((.055, .155, .150), (.034, .100, .100)), accent=((.52, .150, .030), (.38, .100, .020)), mark=(.055, .050, .045), mark2=(.62, .60, .53), mark3=(.64, .59, .47), glow=(.95, .46, .09), primer=(.21, .062, .028), wear=-.012, burnt=True, aged=(.62, .55, .42), rust=((.150, .048, .014), (.050, .024, .012)), grime=1.0,
                                      steel=((.070, .062, .056), (.140, .124, .110)), dark=((.030, .027, .025), (.060, .054, .050)), third=((.40, .115, .024), (.27, .075, .017)), brass=((.24, .125, .048), (.46, .280, .115), (.80, .58, .29))))
        self.calm = .0072
        self.turn = 0
        self.ink = dict(text=self.stencil, scuffs=lambda plain, d, n, *a, **k: plain(d, max(1, n // 5), *a, **k))
        self.parts = dict(brake=self.pipe, grip=self.wrapped, magazine=self.taped, panel=painted(2))
        self.extras = self.fit

    def mat(self, role):
        if role == "panel":
            self.turn += 1
            return ("panel", "panel2", "third", "panel", "gun", "panel2", "panel")[self.turn % 7]
        return "leather" if role == "grip" else role

    def stencil(self, plain, d, s, cx, cy, h, rot=0.0, name="decal", *a, **k):
        plain(d, s, cx, cy, h, rot + (d.rng.uniform(-3, 3) if name == "decal" else 0), name, *a, **k)

    def outline(self, pts, inward=1, base=None):
        pts = pts or [(0, base), (1, base)]
        k = (hash((round(pts[0][1], 5), round(pts[-1][1], 5), len(pts))) % 97) / 97
        return [(x, v + inward * .0016 * abs(math.sin(k * 40 + x * 5))) for x, v in pts]

    def art(self, line=None, trim=None, bolts=None, cuts=(), slots=(), **k):
        base = art_jog(self.line if line is None else line, self.trim if trim is None else trim, 0, cuts=cuts, slots=slots, **k)

        def fn(d):
            base(d)
            g = d.rng.uniform
            if min(d.w, d.t) > .020:
                m = .0034
                W, H = d.w / 2 - m, d.t / 2 - m
                for a, b in (((-W, H), (W, H)), ((W, -H), (-W, -H))):                                       # stitched on by hand, a run at a time
                    if g(0, 1) < .75:
                        u, v = sorted((g(0, .45), g(.55, 1)))
                        P = [(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q + g(-.0007, .0007)) for q in np.linspace(u, v, 7)]
                        sd = np.clip(.0026 - d.rim, 0, 1).max()
                        d.weld([(x, y) for x, y in P], .0013, .0022) if sd < 1 else None
                for _ in range(int(1 + d.w * 18)):                                                          # a patch over an old hole
                    if g(0, 1) < .42:
                        cx, cy, w, h = g(-.7, .7) * W, g(-.5, .5) * H, g(.010, .020), g(.008, .014)
                        q = np.maximum(d.box(cx, cy, w, h, g(-12, 12), .002), .0040 - d.rim)
                        loose(d, q, lambda: (d.raise_(q, .0008, .0008), d.paint("trim", q), [d.bolt(cx + sx * w * .34, cy + sy * h * .32, .0011) for sx in (1, -1) for sy in (1, -1)]))
                d.bolts((line or .004) + .0060, .0022)
                d._mask("tone", np.full_like(d.x, g(.2, .8)))
        return fn

    def wrapped(self, plain, M, S, *a, **k):
        k.update(fingers=False, knurl=False)
        d = plain(M, S, *a, **k)
        n = 9
        for i in range(n):                                                                                   # leather strip wound round it
            t = .014 + (d.L - .030) * i / (n - 1)
            Q = []
            for j in range(17):
                r_, _ = d.ring(min(d.L - .004, max(.004, t + .0060 * j / 16)), grow=.0007)
                Q.append(r_[(j * 2) % 32])
            tube(M, Q, .0011, S.mat("rubber") if i in (0, n - 1) else "leather", GB, 6, 40)
        return d

    def pipe(self, plain, M, S, f, z, r=.0150, n=4, L=.052, bore=.0045, bone=GB, role="gun"):
        """Plain pipe with drilled holes, welded on, held by a hose clamp."""
        g, k = S.mat("gun"), S.mat("dark")
        turned(M, [(r * .60, -.002), (r * .74, 0), (r * .74, L), (r * .70, L + .001), (r * .56, L + .001), (r * .54, L - .003), (r * .54, L * .4), (.0004, L * .4)], f, z, g, bone, 30)
        for i in range(4):
            for j in range(6):
                a = 2 * math.pi * (j + .5 * (i % 2)) / 6
                e = X_ * math.cos(a) + Z_ * math.sin(a)
                lathe(M, [(.0024, 0), (.0024, .0008), (.0018, .0010), (.0016, .0002), (.0002, .0001)], at(0, f + L * (.34 + .17 * i), z) + e * r * .725, e, k, bone, 10)
        self.bead(M, S, [at(r * .76 * math.cos(q), f + .0005, z + r * .76 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 25)], .0016, bone)
        self.clamp(M, S, f + L * .16, z, r * .76, bone)

    def bead(self, M, S, P, r, bone=GB):
        """Weld: little overlapping puddles along a line."""
        P = path_points(P, max(8, int(sum(np.linalg.norm(np.asarray(b) - np.asarray(a)) for a, b in zip(P, P[1:])) / (r * 1.05))))
        for i, p in enumerate(P):
            ax = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
            lathe(M, [(r * .30, -r * .95), (r * .82, -r * .55), (r, 0), (r * .82, r * .55), (r * .30, r * .95)], p, ax, S.mat("steel") if i % 5 == 0 else "gun", bone, 8)

    def clamp(self, M, S, f, z, r, bone=GB):
        m = S.mat("steel")
        turned(M, [(r, 0), (r + .0012, .0004), (r + .0012, .0060), (r, .0064)], f, z, "gun", bone, 32, caps=(False, False))
        block(M, r * .30, f + .0032, z + r + .0022, .0120, .0078, .0046, "gun", bone, .0008, 1)
        lathe(M, [(.0020, 0), (.0020, .0140), (.0030, .0142), (.0030, .0170), (.0004, .0172)], at(r * .30 - .0070, f + .0032, z + r + .0030), X_, m, bone, 10)

    def taped(self, plain, M, S, *a, **k):
        d = plain(M, S, *a, **k)
        for t in (d.L * .16, d.L * .86):
            d.mesh(M, S.mat("rubber"), a[2] if len(a) > 2 and isinstance(a[2], str) else k.get("bone", "mag"), t - .008, t + .008, grow=.0011, rows=5, e=.0005)
        return d

    def fit(self, M, S, D):
        d = body_of(D)
        if d is None:
            return
        z1, z0, hw = top_of(d, d.f0 + d.L * .5)
        for q in (d.f0 + d.L * .035, d.f0 + d.L * .965):                                                      # beads where the halves were joined
            self.bead(M, S, [around(d, q, a, .0004) for a in np.linspace(12, 168, 11)], .0017)
            self.bead(M, S, [around(d, q, -a, .0004) for a in np.linspace(12, 168, 11)], .0017)
        r = D.get("roof")
        r = d if r is None or r.bend else r
        a0, a1 = d.f0 + d.L * .10, r.f0 + r.L * (.72 if r is not d else .92)                                   # wiring that never got a cover
        for i, (m, sag) in enumerate((("hose", .008), (S.mat("steel"), .003), ("rubber", .006))):
            za, zb = around(d, a0 + i * .010, 128 - i * 10, .001), around(r, a1 - i * .012, 100 - i * 6 if r is not d else 122 - i * 7, .001)
            mid = [around(d, a0 + (d.f0 + d.L - a0) * q, 118 - i * 9, .0076 + .0024 * i) - Z_ * sag * math.sin(math.pi * q) for q in (.18, .5, .85)]
            for f0, f1, v0, v1 in getattr(S, "lit", ()):                                                       # over the lights, not across them
                if d.f0 < f0 and f1 < d.f0 + d.L:
                    mid = [clear_of(d, f, v1 + .0052 + .0034 * (2 - i), .0040 + .0010 * i) for f in (f0 - .006, (f0 + f1) / 2, f1 + .006)] + [p for p in mid if -p[1] < f0 - .018 or -p[1] > f1 + .018]
                    mid.sort(key=lambda p: -p[1])
            tube(M, [za, *mid, zb + X_ * .006, zb], .0016 + .0003 * i, m, GB, 8, 40)
        q = d.f0 + d.L * .55
        p = around(d, q, 112, .0076)
        box(M, (p, MUZZLE, Z_, X_), (.0060, .0170, .0100), "gun", GB, .0010, 1)

        def plate_(d_):
            d_.paint("trim", d_.rim * 0 - 1)
            d_.groove(np.abs(d_.rim - .0014), .0005, .0004)
            W, H = d_.w / 2, d_.t / 2
            pen = [(-.80, .05), (-.66, .62), (-.58, -.40), (-.44, .30), (-.36, -.22), (-.24, .24), (-.16, -.24), (-.02, .20), (.06, -.20), (.20, .56), (.26, -.26), (.40, .16), (.52, -.14), (.86, .10)]
            P = [tuple(q) for q in path_points([vec(x, y, 0)[:2] for x, y in pen], 90)]
            sd = d_.path([(x * W, y * H) for x, y in P]) - .00034
            d_.sink(sd, .0007, .0004)
            d_.paint("cut", sd, .95)
            u = d_.path([(-.6 * W, -.62 * H), (.7 * W, -.50 * H)]) - .00022
            d_.sink(u, .0005, .0004)
            d_.paint("cut", u, .9)
        f0 = d.f0 + d.L * .10
        zc = z0 + (z1 - z0) * .24
        x = max(d.x(d.at(f0 + .018 - d.f0), zc - d.at(f0 + .018 - d.f0)[1]), .001)
        plate(M, Flat((at(-x - .0062 * S.th, f0 + .020, zc), MUZZLE * -1 * -1, Z_, -X_)), (-.0065, .0065), (-.0190, .0190), .0002, .0016, S.mat("steel"), GB, bev=.0005, step=.006, lip=.001, art=plate_)


# ----------------------------------------------------------------- HALCYON ---
class Halcyon(Maker):
    """Precision luxury: white ceramic, gold, and not one hard corner."""

    def __init__(self):
        super().__init__("Halcyon", th=.62, n=4.6, flow=True, edge="round", line=.0, trim=.0011, bolt=0, bev=.0024, bevk=1.9, seg=3, words=("HALCYON", "SERIES I"),
                         roles=dict(gun="enamel", panel="enamel", mag="enamel"),
                         colours=dict(paint=((.80, .79, .76), (.74, .73, .70)), second=((.050, .052, .060), (.034, .036, .042)), accent=((.055, .057, .065), (.040, .042, .050)), mark=(.42, .28, .09), glow=(.95, .62, .22), primer=(.62, .61, .58), wear=-.150, grime=.10, matte=.17, streak=(0.0, (.17, .13, .09)),
                                      steel=((.56, .335, .105), (.70, .445, .165)), dark=((.030, .032, .038), (.050, .053, .062)), third=((.040, .041, .046), (.028, .029, .033)), brass=((.52, .305, .090), (.72, .455, .165), (.95, .72, .38)), shine=((.95, .72, .38), (.80, .58, .28)), chip=((.45, .40, .30), (.70, .55, .30))))
        self.ink = dict(scuffs=lambda *a, **k: None, scrapes=lambda *a, **k: None, dents=lambda *a, **k: None, stripes=self.pinstripe, text=self.engrave)
        self.parts = dict(brake=self.muzzle, prongs=self.muzzle, tank_brake=self.big_muzzle, holo=self.ring, red_dot=self.ring, rail=self.spine, grip=self.smooth, magazine=self.window, guard=self.loop)
        self.parts["panel"] = lambda plain, M, S, d, t0, t1, v0, v1, role, *a, **k: plain(M, S, d, t0, t1, v0, v1, "panel" if role == "panel2" else role, *a, **k)
        self.extras = self.fit

    def pinstripe(self, plain, d, sd, pitch, *a, **k):
        q = np.abs(sd + .0014) - .0004
        d.paint("trim", q)

    def engrave(self, plain, d, s, cx, cy, h, rot=0.0, name="decal", *a, **k):
        if name != "decal":
            return plain(d, s, cx, cy, h, rot, name, *a, **k)
        plain(d, s, cx, cy, min(h, .0056), rot, "trim", .11)

    def art(self, line=None, trim=None, bolts=None, cuts=(), slots=(), **k):
        def fn(d):
            m = min(d.w, d.t)
            if m > .010:
                q = np.abs(d.rim - .0030) - .00080                                                          # gold wire let into the glaze
                d.sink(q, .0003, .0004)
                d.paint("trim", q)
            for (cx, cy, w, h, n, rot) in slots:
                d.vents(cx * d.w / 2, cy * d.t / 2, w, h * .8, max(2, n - 1), rot, .0016)
            if m > .024:
                W, H = d.w / 2 - .0030, d.t / 2 - .0030
                P = [(-W * .92, -H * .30), (-W * .3, -H * .62), (W * .25, -H * .10), (W * .92, -H * .42)]
                q = d.path([tuple(p) for p in path_points([np.array(p) for p in P], 40)]) - .00062
                q = np.maximum(q, .0030 - d.rim)
                loose(d, q, lambda: (d.sink(q, .0003, .0004), d.paint("trim", q)), d.w > .050)
        return fn

    def smooth(self, plain, M, S, *a, **k):
        k.update(fingers=False, knurl=False)
        d = plain(M, S, *a, **k)
        for v in (.0062, -.0128):
            tube(M, [on_skin(d, .016 + (d.L - .032) * i / 9, v * (1 - .25 * i / 9), .0003) for i in range(10)], .00075, S.mat("steel"), GB, 8, 34, mirror=True)
        return d

    def spine(self, plain, M, S, f0, f1, z, bone=GB, w=.0106, pitch=.0100, role="gun", h=.0046):
        n = 9
        d = Duct([(f0 + (f1 - f0) * i / (n - 1), z) for i in range(n)], [w * .78 * (.35 + .65 * math.sin(math.pi * (.06 + .88 * i / (n - 1))) ** .4) for i in range(n)], .0020, [h * (.25 + .75 * math.sin(math.pi * (.05 + .90 * i / (n - 1))) ** .5) for i in range(n)], n=3.2)
        d.mesh(M, S.mat("gun"), bone, rows=24)
        tube(M, [at(0, f0 + (f1 - f0) * k, z + h * (.25 + .75 * math.sin(math.pi * (.05 + .90 * k)) ** .5)) for k in np.linspace(.08, .92, 9)], .0009, S.mat("steel"), bone, 8, 24)

    def muzzle(self, plain, M, S, f, z, r=.0150, *a, L=.052, bone=GB, **k):
        L = a[1] if len(a) > 1 and isinstance(a[1], float) and a[1] > .02 else (a[0] if a and isinstance(a[0], float) and a[0] > .02 else L)
        r = max(r, .0110) * .92
        P = [(r * .66, 0), (r * .74, L * .10), (r * .72, L * .28), (r * .80, L * .52), (r * .98, L * .80), (r * 1.04, L * .94), (r * .98, L), (r * .78, L * .99), (r * .60, L * .90), (r * .46, L * .55), (.0004, L * .50)]
        turned(M, P, f, z, S.mat("gun"), bone, 40)
        for q, rr in ((.04, .75), (.10, .77), (.36, .77), (.78, .99), (.88, 1.05), (.94, 1.05)):
            turned(M, [(r * (rr - .04), 0), (r * (rr + .05), .0006), (r * (rr + .05), .0018), (r * (rr - .04), .0024)], f + L * q, z, S.mat("steel"), bone, 40, caps=(False, False))

    def big_muzzle(self, plain, M, S, f, z, hw=.022, h=.040, L=.090, *a, **k):
        self.muzzle(plain, M, S, f, z, h * .52, L=L)

    def ring(self, plain, M, S, f, z, glasses, bone=GB, *a, **k):
        halo(M, S, f, z, glasses, bone, .0145, .0021, ring="steel")

    def loop(self, plain, M, S, *a, **k):
        g, self.roles["gun"] = self.roles["gun"], "brass"
        plain(M, S, *a, **k)
        self.roles["gun"] = g

    def window(self, plain, M, S, path, hw=.0122, deep=.0165, bone="mag", **k):
        d = plain(M, S, path, hw, deep, bone, ribs=0, **{q: v for q, v in k.items() if q != "ribs"})
        return d

    def fit(self, M, S, D):
        gold = S.mat("steel")
        d = body_of(D)
        done = set()
        for key in ("up", "slide", "roof", "arm"):
            e = D.get(key)
            if e is None or id(e) in done or e.bend:
                continue
            done.add(id(e))
            bone = "slide" if key == "slide" else GB
            a, b = e.f0 + e.L * .05, e.f0 + e.L * .95
            for ang in ((146, 34) if key == "up" else (146,)):
                tube(M, [around(e, a + (b - a) * k, ang, .0002) for k in np.linspace(0, 1, 11)], .0010, gold, bone, 8, 40, mirror=True)
        if d is not None:
            for q in (.02, .98):
                band(M, d, d.f0 + d.L * q, .0080, gold, .0013, e=.0010)


def on_skin(d, t, v, off=0.0):
    """Point on the left flank of any duct at distance t, height v."""
    q, c, T, V = d.frame(t)
    return c + V * v + X_ * (d.x(q, v) + off)


# ------------------------------------------------------------------ BRANDT ---
class Brandt(Maker):
    """If it can be thicker, it is thicker."""

    def __init__(self):
        super().__init__("Brandt", th=1.75, wide=1.10, edge="big", line=.0064, trim=.0032, bolt=.0040, bev=.0030, bevk=1.5, seg=2, words=("BRANDT", "B 88"),
                         colours=dict(paint=((.150, .014, .011), (.098, .009, .007)), second=((.060, .062, .068), (.040, .042, .047)), accent=((.52, .47, .36), (.40, .36, .27)), mark=(.62, .56, .43), mark2=(.62, .59, .52), glow=(1.0, .155, .020), primer=(.075, .070, .068), wear=-.004,
                                      steel=((.078, .080, .086), (.150, .153, .162)), dark=((.030, .031, .034), (.062, .064, .070)), brass=((.120, .118, .115), (.250, .245, .238), (.52, .51, .49))))
        self.calm = .0078                                                                                     # its paint wears far in from the edge
        self.warp = self.swell
        self.parts = dict(brake=self.hammer, prongs=self.hammer_p, holo=self.cowl, red_dot=self.cowl, guard=self.thick, panel=painted(2))
        self.extras = self.fit

    def swell(self, p):
        """Everything ahead of the grip is a size too big."""
        b, f = globals().get("BORE", .1), -p[1]
        k = min(1, max(0, (f - .035) / .10))
        k = .17 * k * k * (3 - 2 * k)
        v = p[2] - b
        return vec(p[0] * (1.18 + .5 * k), p[1] * 1.015, b + v + max(-.040, min(.040, v)) * k)

    def outline(self, pts, inward=1, base=None):
        return pts

    def art(self, line=None, trim=None, bolts=None, cuts=(), slots=(), **k):
        def fn(d):
            m = min(d.w, d.t)
            art_jog(self.line if m > .024 else 0, min(self.trim, m * .12), 0, slots=slots if m > .030 else (), **k)(d)
            if m > .018:
                d.bolts((self.line if m > .024 else .002) + min(.0085, m * .20), min(self.bolt, m * .11))
        return fn

    def hammer(self, plain, M, S, f, z, r=.0150, n=4, L=.052, bore=.0045, bone=GB, role="gun"):
        tank_brake(M, S, f, z, r * 1.25, r * 2.5, L * 1.05, 2, bore * 1.4, bone, role)

    def hammer_p(self, plain, M, S, f, z, r=.0110, L=.040, n=4, bone=GB, role="gun"):
        tank_brake(M, S, f, z, r * 1.45, r * 2.9, L * 1.1, 2, r * .46, bone, role)

    def thick(self, plain, M, S, f0=.022, f1=.082, z=.034, drop=.030, hw=.0058, bone=GB):
        P = [(f0 - .006, z + .004), (f0 - .001, z - .010), (f0 + .006, z - drop * .90), (f0 + .018, z - drop - .002), (f1 - .016, z - drop - .002), (f1 - .002, z - drop * .86), (f1 + .004, z - .010), (f1 + .005, z + .004)]
        Duct(P, hw * 1.35, .0030, .0030, .0010, .0010, bend=True).mesh(M, S.mat("gun"), bone, rows=34)

    def cowl(self, plain, M, S, f, z, glasses, *a, **k):
        plain(M, S, f, z, glasses, *a, **k)
        g = S.mat("gun")
        for s in (1, -1):
            slab(M, [(f - .036, z - .002), (f + .038, z - .002), (f + .034, z + .022), (f + .020, z + .040), (f - .010, z + .040), (f - .030, z + .020)], s * .0185, s * .0250, g, GB, .0016)
            for q in (-.020, .022):
                hexbolt(M, at(s * .0250, f + q, z + .0075), s * X_, .0034, .0040, S.mat("steel"))
        block(M, 0, f + .005, z + .0420, .0500, .0300, .0060, g, GB, .0018)

    def fit(self, M, S, D):
        g, st = S.mat("gun"), S.mat("steel")
        d = body_of(D)
        if d is None:
            return
        for q, w in ((.045, .020), (.955, .020)):                                                           # forged collars
            f = d.f0 + d.L * q
            band(M, d, f, w, g, .0092, e=.0022)
            z1, z0, hw = top_of(d, f)
            for z in (z1 - .013, (z0 + z1) / 2, z0 + .013):
                x = d.x(d.at(f - d.f0), z - d.at(f - d.f0)[1]) + .0090
                hexbolt(M, at(x, f, z), X_, .0046, .0056, st, mirror=True)
        r = D.get("roof")
        if r is not None and r is not d and not r.bend and r.L > .12:
            for q in (.10, .90):
                f = r.f0 + r.L * q
                band(M, r, f, .014, g, .0060, e=.0018)
                z1, z0, hw = top_of(r, f)
                hexbolt(M, at(0, f, z1 + .0060), Z_, .0036, .0042, st)
        lo = D.get("floor")
        if lo is not None and lo is not d and lo is not r and not lo.bend and lo.L > .12:
            z1, z0, hw = top_of(lo, lo.f0 + lo.L * .5)
            slab(M, [(lo.f0 + lo.L * .16, z0 + .002), (lo.f0 + lo.L * .84, z0 + .002), (lo.f0 + lo.L * .78, z0 - .010), (lo.f0 + lo.L * .22, z0 - .010)], -hw * .72, hw * .72, g, GB, .0026)
            for q in (.30, .50, .70):
                hexbolt(M, at(0, lo.f0 + lo.L * q, z0 - .010), -Z_, .0036, .0036, st)
        z1, z0, hw = top_of(d, d.f0 + d.L * .5)
        f = d.f0 + d.L * .10                                                                                 # lifting eye: it needs one
        lathe(M, [(.0050, -.0030), (.0086, -.0030), (.0098, -.0016), (.0098, .0016), (.0086, .0030), (.0050, .0030), (.0044, .0014), (.0044, -.0014), (.0050, -.0030)], at(0, f - .024, z1 - .001), X_, st, GB, 26, caps=(False, False))


# ------------------------------------------------------------------ VESPER ---
class Vesper(Maker):
    """Carbon fibre and air."""

    def __init__(self):
        teal = ((.012, .330, .330), (.008, .230, .235))
        super().__init__("Vesper", th=.58, wide=.92, edge="jog", line=.0030, trim=.0009, bolt=.0013, bev=.0011, words=("VESPER", "V 09"),
                         colours=dict(paint=((.018, .019, .022), (.011, .012, .014)), second=teal, accent=((.060, .064, .074), (.046, .049, .057)), mark=(.030, .56, .54), mark2=(.60, .64, .64), glow=(.05, .95, .80), primer=(.05, .05, .055), wear=-.085, grime=.25, matte=.24, streak=(0.0, (.1, .1, .1)),
                                      steel=((.032, .034, .039), (.062, .065, .074)), dark=((.012, .013, .015), (.026, .028, .032)), third=((.014, .015, .017), (.009, .010, .011)), brass=((.020, .300, .300), (.040, .480, .470), (.42, .82, .80)), chip=((.04, .04, .045), (.11, .11, .12))))
        self.warp = lambda p: vec(p[0] * .82, p[1], p[2])
        self.ink = dict(text=self.lettering, vents=lambda plain, d, *a, **k: None if getattr(d, "windows", None) else plain(d, *a, **k), stripes=self.line_of, dents=lambda *a, **k: None, scrapes=lambda *a, **k: None, scuffs=lambda plain, d, n, *a, **k: plain(d, max(1, n // 4), *a, **k))
        self.parts = dict(brake=self.needle, prongs=self.needle, tank_brake=self.long_needle, holo=self.frame, red_dot=self.frame, rail=self.low_rail)
        self.extras = self.fit

    def lettering(self, plain, d, s, cx, cy, h, *a, **k):
        """A window that would cut through the words is never opened."""
        near = np.maximum(np.abs(d.x - cx) - (len(s) * h * .43 + .0012), np.abs(d.y - cy) - (h * .5 + .0012))
        if (k.get("name") or (a[1] if len(a) > 1 else "decal")) == "decal":
            d.clear("decal", near)
        hit = [q for q in getattr(d, "windows", ()) if (np.maximum(near, q) < .0010).any()]
        for q in hit:
            shut = q < .0024
            d.h[shut] = d.solid[0][shut]
            for k_ in d.m:
                d.m[k_] = np.where(shut, d.solid[1].get(k_, 0), d.m[k_]).astype(np.float32)
        d.windows = [q for q in getattr(d, "windows", ()) if not any(q is w for w in hit)]
        d.words = getattr(d, "words", []) + [((s, cx, cy, h, *a), k)]
        for a_, k_ in d.words if hit else d.words[-1:]:                                                        # and earlier words stay whole
            plain(d, *a_, **k_)

    def line_of(self, plain, d, sd, pitch, *a, **k):
        q = np.maximum(np.abs(sd + .0022) - .0005, sd)
        if not any((np.maximum(q, w) < .0012).any() for w in getattr(d, "windows", ())):
            d.paint("decal", q)

    def art(self, line=None, trim=None, bolts=None, cuts=(), slots=(), **k):
        def fn(d):
            p = .0021                                                                                         # 2 x 2 twill
            i, j = np.floor(d.x / p), np.floor(d.y / p)
            over = ((i + j) % 4) < 2
            u, v = d.x / p - i - .5, d.y / p - j - .5
            bow = np.where(over, 1 - (2 * v) ** 2, 1 - (2 * u) ** 2)
            d.h += (.00022 * bow).astype(np.float32)
            d.m["accent"] = np.maximum(d.m.get("accent", 0), np.where(over, .55 + .35 * bow, .06).astype(np.float32))
            m = min(d.w, d.t)
            if m > .010:
                d.raise_(d.rim - .0012, .0003, .0008)
                d.paint("decal", np.abs(d.rim - .0030) - .00032)
            if d.w > .070 and d.t > .024 and line != 0:                                                  # weight cut out of the shell: a row of raked windows
                n = int(d.w / .030)
                d.solid, d.windows = (d.h.copy(), {k_: np.copy(m_) for k_, m_ in d.m.items()}), []
                for a in range(n):
                    cx = (a - (n - 1) / 2) * d.w * .80 / n
                    q = np.maximum(d.box(cx + d.y * .55, d.t * -.02, d.w * .80 / n * .56, d.t * .30, 0, .0022), .0062 - d.rim)
                    d.clear("accent", q - .0004)
                    d.sink(q, .0028, .0010)
                    d.paint("cut", q + .0003, 1.0)
                    d.paint("decal", np.abs(q - .0009) - .00030, .9)
                    d.windows.append(q)
            elif bolts != 0:
                d.bolts(.0060, self.bolt)
        return fn

    def needle(self, plain, M, S, f, z, r=.0150, *a, bone=GB, **k):
        """Long three-finned compensator."""
        g, t = S.mat("gun"), S.mat("steel")
        r = max(r, .0120)
        L = .074
        turned(M, [(r * .52, 0), (r * .60, .003), (r * .50, L * .45), (r * .46, L), (r * .34, L + .001), (r * .32, L - .004), (.0004, L * .6)], f, z, g, bone, 28)
        for i in range(3):
            q = math.pi / 2 + i * 2 * math.pi / 3
            e = X_ * math.cos(q) + Z_ * math.sin(q)
            o = at(0, f, z)
            bm = bmesh.new()
            side = np.cross(MUZZLE, e)
            out = [(.004, r * .45), (.012, r * 1.02), (L * .62, r * .86), (L * .96, r * .52), (L * .96, r * .40), (.004, r * .30)]
            fc = bm.faces.new([bm.verts.new(o + MUZZLE * a + e * b - side * .0011) for a, b in out])
            x = bmesh.ops.extrude_face_region(bm, geom=[fc])
            bmesh.ops.translate(bm, verts=[v for v in x["geom"] if isinstance(v, bmesh.types.BMVert)], vec=side * .0022)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            _cut_edges(M, bm, g, bone, .0006, 1, False, 24)
            tube(M, [o + MUZZLE * a + e * b for a, b in ((.012, r * 1.03), (L * .62, r * .87), (L * .94, r * .54))], .0008, t, bone, 6, 14)

    def long_needle(self, plain, M, S, f, z, hw=.022, h=.040, *a, **k):
        self.needle(plain, M, S, f, z, h * .52)

    def frame(self, plain, M, S, f, z, glasses, bone=GB, *a, **k):
        g = S.mat("gun")
        w, h = .0155, .0300
        slab(M, [(f - .020, z), (f + .020, z), (f + .012, z + .0044), (f - .012, z + .0044)], -.0100, .0100, g, bone, .0010)
        for s in (1, -1):
            slab(M, [(f - .010, z + .002), (f + .004, z + .002), (f + .012, z + h), (f + .008, z + h)], s * w, s * (w - .0018), g, bone, .0006)
            block(M, s * (w * .80), f - .001, z + .0030, .0070, .0120, .0034, g, bone, .0008)
        block(M, 0, f + .0100, z + h + .0006, w * 2, .0046, .0016, S.mat("steel"), bone, .0006)
        glasses.append(([at(x, f + (.000 if v < .01 else .0098), z + v) for x, v in ((-w + .002, .0050), (w - .002, .0050), (w - .002, h), (-w + .002, h))], bone))
        for x, v, a, b in ((0, .0175, .0012, .0012), (0, .0110, .0006, .0060), (.0058, .0175, .0050, .0006), (-.0058, .0175, .0050, .0006)):
            block(M, x, f + .0036, z + v, a, .0004, b, S.mat("light"), bone, .0001, 1)

    def low_rail(self, plain, M, S, f0, f1, z, bone=GB, w=.0106, pitch=.0100, role="gun", h=.0046):
        plain(M, S, f0, f1, z, bone, w * .72, pitch * 1.4, role, h * .62)

    def fit(self, M, S, D):
        g, t = S.mat("gun"), S.mat("steel")
        d = body_of(D)
        if d is None:
            return
        r = D.get("roof")
        mz = S.bones.get("muzzle", S.bones.get("muzzle_1"))[0]
        fl = D.get("floor")
        a = d.f0 + d.L * .86
        z1, z0, hw = top_of(d, a)
        for s in (1, -1) if "muzzle" in S.bones else ():                                                       # tension rods: they keep the barrel true
            zf = mz[1] - .010
            p, q = at(s * hw * .92, a, z0 + .010), at(s * .0095, mz[0] - .070, zf)
            tube(M, [p, p + (q - p) * .5, q], .0011, t, GB, 8, 12)
            for e, k in ((p, .0030), (q, .0026)):
                lathe(M, [(k * .7, -.006), (k, -.005), (k, .005), (k * .7, .006)], e, q - p, g, GB, 14)
        z1, z0, hw = top_of(d, d.f0 + d.L * .12)                                                               # a dorsal fin, swept like the ship it is named for
        slab(M, [(d.f0 + .002, z1 - .004), (d.f0 + d.L * .34, z1 - .002), (d.f0 + d.L * .16, z1 + .0052), (d.f0 - .016, z1 + .0120), (d.f0 - .020, z1 + .0104)], -.0014, .0014, g, GB, .0006)
        tube(M, [at(0, d.f0 + d.L * .34, z1 - .001), at(0, d.f0 + d.L * .16, z1 + .0056), at(0, d.f0 - .016, z1 + .0124)], .0009, t, GB, 6, 14)
        if fl is not None and fl is not d and not fl.bend:
            z1, z0, hw = top_of(fl, fl.f0 + fl.L * .6)
            slab(M, [(fl.f0 + fl.L * .30, z0 + .003), (fl.f0 + fl.L * .92, z0 + .004), (fl.f0 + fl.L * .52, z0 - .012), (fl.f0 + fl.L * .40, z0 - .015)], -.0014, .0014, g, GB, .0006)


# ------------------------------------------------- shared by the two aliens ---
def _notes(plain, d, s, cx, cy, h, rot=0.0, name="decal", *a, **k):
    """They do not write. They keep score: small marks on a stave."""
    adv = h * .62
    for i, ch in enumerate(s):
        if ch == " ":
            continue
        x, y = cx + (i - (len(s) - 1) / 2) * adv, cy + ((ord(ch) * 7) % 5 - 2) * h * .16
        q = np.maximum(np.abs(d.x - x) - h * .055, np.abs(d.y - y) - h * (.16 + .10 * ((ord(ch) * 3) % 3)))
        if name == "decal":
            d.sink(q, .0005, .0004)
            d.paint("cut", q, .8)
        else:                                                                                                  # lit: a stem with as many strokes as there are left
            x, k = cx + (i - (len(s) - 1) / 2) * h * 1.35, int(ch) if ch.isdigit() else 3
            d.paint(name, d.box(x, cy, h * .085, h * 1.06, 0, h * .04), 1.0)
            for j in range(k):
                y = cy + h * (.42 - .84 * (j + .5) / k)
                sx = 1 if j % 2 else -1
                d.paint(name, d.box(x + sx * h * .25, y + h * .05, h * .42, h * .080, 24 * sx, h * .035), 1.0)


def alien_metal(S, **colours):
    """The machines' own metals under the names gun parts use."""
    m = cyber_materials(dusty=0.0, **S.colours)
    base = dict(gun="deep", dark="deep", steel="bronze", panel="shell", panel2="steel", grip="hose", inlay="deep", mag="shell", rocket="shell", rubber="hose", enamel="shell", blue="steel", third="hose", brass="bronze", visor="eye", leather="hose")
    M_ = {k: m[v] for k, v in {**base, **S.metal}.items()}
    M_.update({k: m[k] for k in ("light", "hose", "eye", "shell", "deep", "bronze")}, blade=m["steel"])
    return M_


# ----------------------------------------------------------- CYBER SALVAGE ---
class Salvage(Maker):
    """Torn out of a dead machine and still warm."""

    def __init__(self):
        super().__init__("Cyber Salvage", th=1.25, edge="torn", line=.0040, trim=.0012, bolt=0, bev=.0017, words=("", ""), colours=dict(glow=(.80, .215, .016), core=(1.0, .46, .09)))
        self.metal = {}
        self.materials = alien_metal
        self.warp = lambda p: vec(p[0] * (1 + .05 * math.sin(p[1] * 37 + 1.0)) + .0010 * math.sin(p[1] * 21), p[1], p[2] + .0012 * math.sin(p[1] * 27 + p[0] * 60))
        self.ink = dict(text=_notes, stripes=lambda *a, **k: None)
        self.parts = dict(brake=self.claws, prongs=self.claws, tank_brake=self.big_claws, holo=self.eye, red_dot=self.eye, grip=self.sinew, rail=self.teeth)
        self.extras = self.fit

    def outline(self, pts, inward=1, base=None):
        pts = pts or [(0, base), (1, base)]
        x, y = np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float)
        g = np.random.default_rng(int(abs(y.sum()) * 1e6) % 99991 + len(pts))
        q = np.linspace(0, 1, 23)
        v = np.interp(q, x, y)
        n = np.abs(np.interp(q, np.linspace(0, 1, 12), g.uniform(-1, 1, 12))) * .0016 + g.uniform(0, .0007, 23)
        for _ in range(2):                                                                                    # bitten out where it was pried loose
            c = g.uniform(.12, .88)
            n += .0042 * np.clip(1 - np.abs(q - c) / .055, 0, 1)
        return list(zip(q.tolist(), (v + inward * n).tolist()))

    def art(self, line=None, trim=None, bolts=None, cuts=(), slots=(), **k):
        def fn(d):
            g = d.rng.uniform
            W, H, m = d.w / 2, d.t / 2, min(d.w, d.t)
            kw = dict(line=self.line if m > .020 else 0, trim=self.trim, slots=slots if m > .024 else ())
            if m > .020:
                kw["songs"] = [dict(pts=[(-1.0, g(-.6, .6)), (-.3, g(-.7, .7)), (.3, g(-.7, .7)), (1.0, g(-.6, .6))], lines=3, gap=.0030, notes=int(3 + d.w * 40), lit=1, deep=.7)]
                kw["cracks"] = [((g(-.8, .8), g(-.7, .7)), g(0, 360), min(.030, m * .8), .0008, 3)] + ([((g(-.8, .8), g(-.5, .5)), g(-40, 40), min(.046, d.w * .5), .0009, 3)] if d.w > .060 else [])
            art_shell(**kw)(d)
        return fn

    def claws(self, plain, M, S, f, z, r=.0150, *a, bone=GB, L=.052, **k):
        r = max(r, .0120)
        turned(M, [(r * .55, -.004), (r * .92, -.002), (r * 1.00, .006), (r * .84, .016), (r * .60, .022), (r * .50, .040), (r * .34, .041), (r * .30, .030), (.0004, .028)], f, z, S.mat("gun"), bone, 28)
        turned(M, [(r * .30, 0), (r * .22, .0040), (.0004, .0042)], f + .029, z, S.mat("light"), bone, 18, wear=False)
        for i in range(3):
            q = math.pi / 2 + i * 2 * math.pi / 3
            e = X_ * math.cos(q) + Z_ * math.sin(q)
            o = at(0, f, z)
            fang(M, [o + e * r * .78 + MUZZLE * -.002, o + e * r * 1.42 + MUZZLE * .016, o + e * r * 1.30 + MUZZLE * .042, o + e * r * .52 + MUZZLE * .066], r * .32, "blade", bone, 10, 18)

    def big_claws(self, plain, M, S, f, z, hw=.022, h=.040, L=.090, *a, **k):
        self.claws(plain, M, S, f, z, h * .50)

    def eye(self, plain, M, S, f, z, glasses, bone=GB, *a, **k):
        """The machine's own eye, wired up as a gunsight."""
        r, c = .0125, z + .0185
        lathe(M, [(r * .50, -.026), (r * .86, -.022), (r * 1.22, -.010), (r * 1.34, .000), (r * 1.26, .010), (r * 1.04, .013), (r * .98, .010), (r * .94, .004)], at(0, f, c), MUZZLE, S.mat("gun"), bone, 30)
        disc(M, S, at(0, f + .0045, c), MUZZLE, r * .97, "visor", art_eye, bone)
        lens_ring(M, S, at(0, f - .0265, c), -MUZZLE, r * .42, bone)
        disc(M, S, at(0, f - .0262, c), -MUZZLE, r * .40, "visor", art_eye, bone)
        for q in (35, 90, 145):                                                                               # brow
            e = X_ * math.cos(rad(q)) + Z_ * math.sin(rad(q))
            o = at(0, f, c)
            fang(M, [o + e * r * 1.20 - MUZZLE * .012, o + e * r * 1.50 + MUZZLE * .002, o + e * r * 1.34 + MUZZLE * .018, o + e * r * .96 + MUZZLE * .027], r * .22, "blade", bone, 8, 14)
        for s in (1, -1):
            slab(M, [(f - .016, z - .001), (f + .012, z - .001), (f + .006, z + .012), (f - .010, z + .012)], s * .0050, s * .0092, S.mat("gun"), bone, .0012)
            cable(M, [at(s * .006, f - .020, c - .002), at(s * .013, f - .034, c - .008), at(s * .011, f - .040, z + .000), at(s * .006, f - .044, z - .006)], .0018, "hose", bone, 8, .0026, .5, light=.8)

    def teeth(self, plain, M, S, f0, f1, z, bone=GB, w=.0106, pitch=.0100, role="gun", h=.0046):
        """Vertebrae where the rail would be."""
        n = max(2, int(round((f1 - f0) / .0145)))
        for i in range(n):
            f = f0 + (i + .5) * (f1 - f0) / n
            slab(M, [(f - .0058, z - .002), (f + .0058, z - .002), (f + .0040, z + h * .8), (f - .0030, z + h * 1.5), (f - .0052, z + h * .9)], -w * .72, w * .72, S.mat("gun"), bone, .0012)

    def sinew(self, plain, M, S, *a, **k):
        k.update(fingers=True, knurl=False)
        d = plain(M, S, *a, **k)
        for j, v in enumerate((-.0140, -.0070, .0000, .0070, .0140)):
            cable(M, [on_skin(d, .006 + (d.L - .012) * i / 6, v + .0030 * math.sin(i * 1.1 + j), .0004) for i in range(7)], .0026, "hose", GB, 8, .0030, .6, mirror=True, light=.9 if j == 2 else 0.0)
        return d

    def fit(self, M, S, D):
        d = body_of(D)
        r = D.get("roof") if D.get("roof") is not None and not D["roof"].bend else d
        if d is None:                                                                                         # pistol: two cables along the frame
            e = D["frame"]
            for i, a in enumerate((58, 82)):
                cable(M, [around(e, e.f0 + e.L * q, a, .0044 + .003 * math.sin(math.pi * q)) for q in (.30, .5, .75, .95)], .0021, "hose", GB, 8, .0028, .5, mirror=True, light=.9 if i else 0.0)
            return
        fl = D.get("floor")
        fl = r if fl is None or fl.bend else fl
        a0, a1 = d.f0 + d.L * .06, fl.f0 + fl.L * (.86 if fl is not d else .94)
        ang = (62, 80, 98, 44)
        for i, a in enumerate(ang):                                                                            # its nerves, still running from end to end
            P = []
            for q in (0, .10, .28, .50, .72, .90, 1):
                f = a0 + (a1 - a0) * q + i * .004
                e = d if f < d.f0 + d.L else (fl if fl.f0 <= f <= fl.f0 + fl.L else None)
                if e is None:
                    continue
                lift = .0010 if q in (0, 1) else .0078 + .0034 * math.sin(q * 9 + i * 2.1)
                b = a + 10 * math.sin(q * 5 + i * 1.7)
                if getattr(S, "screen", False) and i in (1, 2):                                                 # one under the display, one over it
                    b = min(b, 77) if i == 1 else max(b, 97)
                P.append(around(e, f, b, lift))
            if len(P) > 3:
                cable(M, P, .0022 + .0007 * (i % 2), "hose", GB, 6, .0030, .6, mirror=True, light=.95 if i == 1 else 0.0)
        for q in (.24, .66):                                                                                    # staples that hold them down
            f = d.f0 + d.L * q
            tube(M, [around(d, f, a, .0125 if 36 < a < 106 else .001) for a in (26, 40, 62, 84, 104, 118)], .0017, "blade", GB, 8, 22, mirror=True)
        z1, z0, hw = top_of(fl, fl.f0 + fl.L * .5)                                                              # ribs torn open along the belly
        for i in range(4):
            f = fl.f0 + fl.L * (.18 + .20 * i)
            z1, z0, hw = top_of(fl, f)
            fang(M, [at(hw * .72, f - .004, z0 + .006), at(hw * .78, f + .004, z0 - .006), at(hw * .46, f + .018, z0 - .016 + .001 * i), at(hw * .10, f + .034, z0 - .017 + .001 * i)], .0040, "blade", GB, 8, 14, mirror=True)
        z1, z0, hw = top_of(d, d.f0 + .004)
        for s in (1, -1):
            fang(M, [at(s * hw * .5, d.f0 + .030, z1 - .003), at(s * hw * .62, d.f0 + .008, z1 + .010), at(s * hw * .50, d.f0 - .022, z1 + .016), at(s * hw * .36, d.f0 - .046, z1 + .013)], .0052, "blade", GB, 10, 16)


# ------------------------------------------------------------------- CHOIR ---
class Choir(Maker):
    """Grown, not made. It hums when nobody is holding it."""

    def __init__(self):
        super().__init__("Choir", th=.95, n=2.9, flow=True, edge="wave", line=0, trim=.0009, bolt=0, bev=.0022, bevk=2.2, seg=3, words=("", ""),
                         colours=dict(shell=((.028, .011, .044), (.074, .031, .108)), deep=((.012, .007, .017), (.031, .018, .043)), steel=((.150, .110, .185), (.310, .250, .370)), bronze=((.190, .055, .175), (.390, .145, .360)), shine=(.62, .52, .74), oil=(.105, .016, .125),
                                      burnt=(.045, .006, .030), cable=((.012, .006, .017), (.034, .017, .046), (.115, .070, .145)), glow=(.62, .012, .245), core=(1.0, .22, .62)))
        self.metal = dict(gun="shell", dark="deep", steel="steel", panel="shell", panel2="bronze", grip="deep", inlay="shell", brass="steel")
        self.materials = alien_metal
        self.warp = lambda p: vec(p[0] * (1 + .10 * math.sin(p[1] * 31 + p[2] * 22)), p[1], p[2] + .0034 * math.sin(p[1] * 17 + .6) + .0010 * math.sin(p[1] * 53))
        self.ink = dict(text=_notes, stripes=lambda *a, **k: None, scuffs=lambda plain, d, n, *a, **k: plain(d, max(1, n // 4), *a, **k))
        self.parts = dict(brake=self.bell, prongs=self.bell, tank_brake=self.big_bell, holo=self.orbit, red_dot=self.orbit, rail=self.crest, grip=self.bone, magazine=self.pod)
        self.extras = self.fit

    def outline(self, pts, inward=1, base=None):
        pts = pts or [(0, base), (1, base)]
        x, y = np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float)
        q = np.linspace(0, 1, 21)
        f = np.interp(np.linspace(-.2, 1.2, 281), x, y)
        f = np.convolve(np.pad(f, 24, mode="edge"), np.hanning(49) / np.hanning(49).sum(), "valid")
        v = np.interp(q, np.linspace(-.2, 1.2, 281), f)
        ph = (y.sum() * 1e4) % 6.28
        return list(zip(q.tolist(), (v + inward * (.0015 + .0015 * np.sin(q * 11 + ph) + .0040 * (2 * np.abs(q - .5)) ** 6)).tolist()))

    def art(self, line=None, trim=None, bolts=None, cuts=(), slots=(), **k):
        def fn(d):
            g = d.rng.uniform
            m = min(d.w, d.t)
            lit, inlay = [], []
            tall = d.t > d.w
            put = lambda P: [(y, x) for x, y in P] if tall else P
            if m > .012:
                y = [g(-.45, .45) for _ in range(5)]
                X = (-1.1, -.55, 0, .55, 1.1)
                lit.append(put(list(zip(X, y))))
                for _ in range(int(1 + max(d.w, d.t) * 34)):                                                    # veins branch off the big one
                    i = int(d.rng.integers(0, 4))
                    x0, y0, s = X[i], y[i], d.rng.choice([-1, 1])
                    lit.append(put([(x0, y0), (x0 + .14, y0 + s * .30), (x0 + .24, y0 + s * .66), (x0 + .42, s * 1.15)]))
            kw = dict(line=0, trim=self.trim, lit=lit, inlay=inlay, pits=.2)
            if m > .028:
                kw["songs"] = [dict(pts=[(-1.0, g(-.7, .7)), (-.3, g(-.7, .7)), (.3, g(-.7, .7)), (1.0, g(-.7, .7))], lines=4, gap=.0026, notes=int(4 + d.w * 50), lit=3, deep=.7, fan=1.5)]
            art_shell(**kw)(d)
        return fn

    def bell(self, plain, M, S, f, z, r=.0150, *a, bone=GB, L=.052, **k):
        """The mouth: a horn of petals round a throat full of light."""
        r = max(r, .0125)
        turned(M, [(r * .62, -.006), (r * .74, .000), (r * .66, .012), (r * .70, .026), (r * .92, .040), (r * 1.22, .050), (r * 1.26, .0520), (r * 1.10, .0505), (r * .78, .040), (r * .50, .026), (r * .34, .016), (.0004, .014)], f, z, S.mat("panel"), bone, 36)
        turned(M, [(r * .36, .0168), (r * .24, .0200), (.0004, .0206)], f, z, S.mat("light"), bone, 20, wear=False)
        for i in range(6):
            q = math.pi / 2 + i * math.pi / 3
            e = X_ * math.cos(q) + Z_ * math.sin(q)
            o = at(0, f, z)
            fang(M, [o + e * r * .66 + MUZZLE * .004, o + e * r * .86 + MUZZLE * .026, o + e * r * 1.30 + MUZZLE * .050, o + e * r * 1.46 + MUZZLE * .072, o + e * r * 1.20 + MUZZLE * .088], r * .21, "blade", bone, 8, 18)

    def big_bell(self, plain, M, S, f, z, hw=.022, h=.040, L=.090, *a, **k):
        self.bell(plain, M, S, f, z, h * .46)

    def orbit(self, plain, M, S, f, z, glasses, bone=GB, *a, **k):
        """A ring that seems to float, held by two thorns, with a small sun in it."""
        r = .0150
        c = z + .008 + r
        P = [at(math.cos(a) * r, f, c + math.sin(a) * r) for a in np.linspace(rad(-62), rad(242), 26)]
        tube(M, P, lambda k: .0020 * (.25 + .75 * math.sin(math.pi * min(1, max(0, k))) ** .6), S.mat("panel"), bone, 10, 44)
        for s in (1, -1):
            fang(M, [at(s * .008, f - .018, z - .002), at(s * .0150, f - .010, z + .006), at(s * .0195, f + .000, z + .020), at(s * .0165, f + .006, z + .038)], .0030, "blade", bone, 8, 16)
        glasses.append(([at(math.cos(a) * r * .90, f, c + math.sin(a) * r * .90) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], bone))
        lathe(M, [(.0003, -.0022), (.0015, -.0015), (.0021, 0), (.0015, .0015), (.0003, .0022)], at(0, f, c), Z_, S.mat("light"), bone, 14, wear=False)
        for a in (90, 210, 330):
            block(M, math.cos(rad(a)) * r * .52, f, c + math.sin(rad(a)) * r * .52, .0010, .0010, .0010, S.mat("light"), bone, .0002, 1)

    def crest(self, plain, M, S, f0, f1, z, bone=GB, w=.0106, pitch=.0100, role="gun", h=.0046):
        """Low thorns along the back, each leaning on the next."""
        n = max(2, int(round((f1 - f0) / .0170)))
        for i in range(n):
            f = f1 - (i + .3) * (f1 - f0) / n
            k = .55 + .45 * math.sin(math.pi * (i + .5) / n)
            fang(M, [at(0, f, z - .005), at(0, f - .006, z + .002 * k), at(0, f - .016, z + .0060 * k), at(0, f - .028, z + .0076 * k)], .0052, S.mat("panel"), bone, 8, 9)

    def bone(self, plain, M, S, *a, **k):
        k.update(fingers=False, knurl=False)
        d = plain(M, S, *a, **k)
        for i in range(6):                                                                                       # ribs that close round the hand
            t = .016 + (d.L - .034) * i / 5
            fang(M, [on_skin(d, t, -.0165, -.001), on_skin(d, t + .003, -.0090, .0010), on_skin(d, t + .005, .0010, .0012), on_skin(d, t + .004, .0120, .0002)], .0025, S.mat("inlay"), GB, 8, 14, mirror=True)
        tube(M, [on_skin(d, .010 + (d.L - .022) * i / 8, -.0135 + .0030 * math.sin(i * 1.3), .0004) for i in range(9)], .0009, S.mat("light"), GB, 6, 30, mirror=True)
        return d

    def pod(self, plain, M, S, path, hw=.0122, deep=.0165, bone="mag", **k):
        """Seed pod: swollen, lit from inside."""
        d = Duct(path, [hw * q for q in np.interp(np.linspace(0, 1, len(path)), [0, .35, .8, 1], [.92, 1.22, 1.10, .50])], [deep * q for q in np.interp(np.linspace(0, 1, len(path)), [0, .4, .85, 1], [.96, 1.12, .96, .45])], [deep * q for q in np.interp(np.linspace(0, 1, len(path)), [0, .4, .85, 1], [.96, 1.10, .94, .40])], bend=True, n=2.3)
        d.mesh(M, S.mat("panel"), bone, rows=18)
        for v in (-.55, 0.0, .55):
            tube(M, [on_skin(d, d.L * (.24 + .70 * i / 8), deep * v * (1 - .35 * (i / 8) ** 2), .0002) for i in range(9)], lambda q: .0016 * (.3 + .7 * math.sin(math.pi * min(1, max(0, q)))), S.mat("light"), bone, 8, 30, mirror=True)
        for i in range(4):
            t = d.L * (.34 + .16 * i)
            fang(M, [on_skin(d, t, -deep * .90, .0002), on_skin(d, t + .003, -deep * .40, .0014), on_skin(d, t + .002, deep * .35, .0014), on_skin(d, t - .004, deep * .85, .0002)], .0026, "blade", bone, 8, 14, mirror=True)
        return d

    def fit(self, M, S, D):
        d = body_of(D)
        li = S.mat("light")
        for key, n in (("up", 5), ("roof", 5), ("arm", 3), ("frame", 3)):                                       # ribs that grew over everything
            e = D.get(key)
            if e is None or e.bend or (key != "up" and e is d) or e.L < .07:
                continue
            for i in range(n):
                f = e.f0 + e.L * (.10 + .74 * i / max(1, n - 1))
                f -= .022 if key == "up" and i == 1 and getattr(S, "screen", False) else 0                       # not across the display
                P = [around(e, f + .030 * q ** 1.3, a, o) for q, a, o in ((0, 14, .0004), (.25, 46, .0052), (.5, 84, .0066), (.75, 124, .0052), (1.0, 156, .0024))]
                if key == "up":
                    P.append(P[-1] - MUZZLE * .016 + Z_ * .010)
                fang(M, P, .0033, S.mat("panel") if i % 2 else "blade", GB, 8, 16, mirror=True)
        if d is not None:
            for a, w in ((60, 6), (112, 8)):
                tube(M, [around(d, d.f0 + d.L * (.04 + .92 * k), a + w * math.sin(k * 14 + a), .0052) for k in np.linspace(0, 1, 15)], lambda q: .0013 * (.35 + .65 * math.sin(math.pi * min(1, max(0, q))) ** .5), li, GB, 6, 44, mirror=True)
            z1, z0, hw = top_of(d, d.f0 + .01)
            for s in (1, -1):
                fang(M, [at(s * hw * .4, d.f0 + .040, z1 - .004), at(s * hw * .55, d.f0 + .010, z1 + .010), at(s * hw * .62, d.f0 - .026, z1 + .020), at(s * hw * .40, d.f0 - .056, z1 + .016)], .0060, "blade", GB, 10, 18)
        fl = D.get("floor")
        if fl is not None and fl is not d and not fl.bend:
            for i in range(5):
                f = fl.f0 + fl.L * (.12 + .18 * i)
                z1, z0, hw = top_of(fl, f)
                fang(M, [at(hw * .60, f, z0 + .008), at(hw * .64, f + .003, z0 - .004), at(hw * .36, f + .014, z0 - .0120), at(hw * .08, f + .028, z0 - .0125)], .0034, "blade", GB, 8, 14, mirror=True)


MAKERS = dict(kourou=Kourou, cradle=CradleWorks, halcyon=Halcyon, brandt=Brandt, vesper=Vesper, salvage=Salvage, choir=Choir)
