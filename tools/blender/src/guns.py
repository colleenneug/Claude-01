# ============================================================================
#  GUNSMITH - shared parts for every gun
#  Side view coordinates: f = metres toward the muzzle, z = metres up, x = metres
#  to the gun's left.  (0, 0, 0) is the middle of the firing hand's grip.
# ============================================================================
X_, Z_ = vec(1, 0, 0), vec(0, 0, 1)
GB = "gun"
at = lambda x, f, z: vec(x, -f, z)
MUZZLE = -Y_
ZOOM = 2.4                                                               # guns are painted this much larger than life, for finer wear


class Duct:
    """A box section swept along a line in the side plane.
    path: [(f, z), ...]; hw = half width; dn, up = how far it reaches below and above the line;
    ct, cb = corner cut at the top and bottom. Numbers, or one value per path point. n: superellipse power for soft makers."""

    def __init__(self, path, hw, dn, up, ct=.003, cb=.003, bend=False, n=None):
        P = np.array(path, float)
        k = len(P)
        col = lambda v: np.full(k, float(v)) if np.isscalar(v) else np.array(v, float)
        self.t = np.concatenate([[0], np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), 1e-6))]) if bend else P[:, 0] - P[0, 0]
        self.v = np.column_stack([P, col(hw), col(dn), col(up), col(ct), col(cb)])
        self.bend, self.n, self.f0, self.L = bend, n, P[0, 0], self.t[-1]

    def at(self, t):
        if self.bend:
            return hermite(self.t, self.v, t)
        if STYLE.flow:                                                   # flat at every station, smooth between them
            i = int(min(max(np.searchsorted(self.t, t, side="right") - 1, 0), len(self.t) - 2))
            k = min(max((t - self.t[i]) / max(self.t[i + 1] - self.t[i], 1e-9), 0.0), 1.0)
            v = self.v[i] + (self.v[i + 1] - self.v[i]) * k * k * (3 - 2 * k)
            v[0] = np.interp(t, self.t, self.v[:, 0])
            return v
        return np.array([np.interp(t, self.t, c) for c in self.v.T])

    def frame(self, t):
        """centre, along, across (up for a line that runs forward)."""
        q = self.at(t)
        if self.bend:
            e = self.L * 2e-3
            d = self.at(min(t + e, self.L))[:2] - self.at(max(t - e, 0))[:2]
            d = d / (np.linalg.norm(d) + 1e-12)
        else:
            d = np.array([1.0, 0.0])
        return q, at(0, q[0], q[1]), at(0, d[0], d[1]), at(0, -d[1], d[0])

    def x(self, q, v):
        hw, dn, up, ct, cb = q[2:]
        n = self.n or STYLE.n
        if n:
            m, r = (up - dn) / 2, (up + dn) / 2
            return hw * max(0.0, 1 - min(1, abs((v - m) / r)) ** n) ** (1 / n)
        return hw - max(0.0, ct - (up - v)) - max(0.0, cb - (v + dn))

    def ring(self, t, e=.0012, grow=0.0):
        """Closed outline at t with small worn bevels; -> (points, wear)."""
        q, c, T, V = self.frame(t)
        hw, dn, up, ct, cb = q[2:]
        hw, dn, up = hw + grow, dn + grow, up + grow
        n = self.n or STYLE.n
        if n:
            m, r = (up - dn) / 2, (up + dn) / 2
            out = []
            for j in range(32):
                a = 2 * math.pi * j / 32
                s, k = math.sin(a), math.cos(a)
                out.append(c + X_ * math.copysign(abs(s) ** (2 / n), s) * hw + V * (m + math.copysign(abs(k) ** (2 / n), k) * r))
            return out, [0.0] * 32
        ct, cb = max(ct, .0004), max(cb, .0004)
        C = [(hw - cb, -dn), (hw, -dn + cb), (hw, up - ct), (hw - ct, up)]
        C = [np.array(p) for p in C + [(-x, v) for x, v in reversed(C)]]
        P, W = [], []
        for i, p in enumerate(C):
            a, b = C[i - 1] - p, C[(i + 1) % 8] - p
            la, lb = np.linalg.norm(a), np.linalg.norm(b)
            for d, l, k, w in ((a, la, 2.2, 0.0), (a, la, 1.0, 1.0), (b, lb, 1.0, 1.0), (b, lb, 2.2, 0.0)):
                o = p + d / (l + 1e-12) * min(e * k, l * (.45 if k > 2 else .28))
                P.append(c + X_ * o[0] + V * o[1])
                W.append(w)
        return P, W

    def mesh(self, M, mat, bone=GB, t0=None, t1=None, rows=None, mirror=False, x=0.0, ends=(True, True), e=.0012, grow=0.0):
        t0, t1 = 0 if t0 is None else t0, self.L if t1 is None else t1
        ts = sorted({t0, t1, *(q for q in self.t if t0 < q < t1)}) if rows is None else list(np.linspace(t0, t1, rows))
        k = min(e, (t1 - t0) * .2)
        if rows is None:
            if STYLE.flow:
                ts = [a + (b - a) * i / 5 for a, b in zip(ts, ts[1:]) for i in range(5)] + [t1]
            ts = [t0, t0 + k, t0 + 2.2 * k] + [q for q in ts if t0 + 2.5 * k < q < t1 - 2.5 * k] + [t1 - 2.2 * k, t1 - k, t1]
        R, W = [], []
        for i, t in enumerate(ts):
            end = (i == 0 and ends[0]) or (i == len(ts) - 1 and ends[1])
            P, w = self.ring(t, e, grow - (e if end else 0))
            R.append([p + X_ * x for p in P])
            W.append([1.0] * len(P) if end or (rows is None and i in (1, len(ts) - 2)) else w)
        grid_tube(M, R, mat, bone, ends, W, mirror)


class SideOf:
    """Left flank of a Duct as a surface: t = height above its line, u = - distance along it, so pictures stand upright."""

    def __init__(self, d, x=0.0):
        self.d, self.x0 = d, x

    def P(self, t, u):
        q, c, T, V = self.d.frame(-u)
        return c + V * t + X_ * (self.d.x(q, t) + self.x0)

    def C(self, t, u):
        return self.P(t, u) - X_ * .05

    def N(self, t, u):
        return _normal(self, t, u, 6e-4, 6e-4)


class TopOf:
    """Upper (or lower) face of a Duct: t = distance along, u = metres to the left."""

    def __init__(self, d, s=1):
        self.d, self.s = d, s

    def P(self, t, u):
        q, c, T, V = self.d.frame(t)
        return c + V * (q[4] if self.s > 0 else -q[3]) + X_ * u

    def C(self, t, u):
        return self.d.frame(t)[1]

    def N(self, t, u):
        return _normal(self, t, u, 1e-3, 1e-3)


# ----------------------------------------------------------------- styles ---
class Maker:
    """How one workshop finishes its guns. roles: part -> material name; the rest steers outlines and artwork."""

    def __init__(self, name="", **k):
        self.name = name
        self.th, self.wide, self.line, self.trim, self.bolt, self.edge, self.bev = 1.0, 1.0, .0050, .0022, .0021, "jog", .0016
        self.roles, self.words, self.colours, self.extras = {}, ("CRADLE ISSUE", "SER 0417"), {}, None
        self.n, self.flow, self.bevk, self.warp = None, False, 1.0, None       # round sections, flowing lengths, softer edges, a pull on the whole shape
        self.parts, self.ink, self.materials, self.bones = {}, {}, None, {}    # own versions of shared parts and brush strokes; own metals
        self.seg = 1
        self.__dict__.update(k)

    def mat(self, role):
        return self.roles.get(role, role)

    def outline(self, pts, inward=1, base=None):
        """Redraw one edge of a panel in the maker's hand. pts: [(0..1, value), ...]; inward: sign that shrinks the panel; base: a straight edge."""
        if pts is None or self.edge == "jog" or len(pts) < 3:
            return pts
        if self.edge == "plain":
            return [pts[0], pts[-1]] if abs(pts[0][1] - pts[-1][1]) < .012 and max(abs(p[1] - pts[0][1]) for p in pts) < .022 else pts
        x, y = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
        q = np.linspace(0, 1, 15)
        if self.edge == "round":
            f = np.interp(np.linspace(-.2, 1.2, 281), x, y)
            f = np.convolve(np.pad(f, 24, mode="edge"), np.hanning(49) / np.hanning(49).sum(), "valid")
            return list(zip(q.tolist(), np.interp(q, np.linspace(-.2, 1.2, 281), f).tolist()))
        return pts

    def art(self, line=None, trim=None, bolts=None, **k):
        return art_jog(self.line if line is None else line, self.trim if trim is None else trim, self.bolt if bolts is None else bolts, **k)


STYLE = Maker()                                                          # whoever is at the bench; build_gun() sets it


def panel(M, S, d, t0, t1, v0, v1, role, art=None, th=.0032, off=.0006, top=None, bot=None, front=None, back=None, bone=GB, side=0, x=0.0, h=None, step=.012, bev=None, lip=.004):
    """Armour panel on the flank of a Duct. top, bot: [(t, height), ...]; front, back: [(height, t), ...]. side: 0 both, 1 left only, -1 right only."""
    H = lambda e, i, b: S.outline(sorted([((t1 - t) / (t1 - t0), v) for t, v in e]) if e else None, i, b)
    K = lambda e, i, b: S.outline(sorted([((v - v0) / (v1 - v0), -t) for v, t in e]) if e else None, i, b)
    return plate(M, SideOf(d, x), (v0, v1), (-t1, -t0), off, th * S.th, S.mat(role), bone, H(bot, 1, v0), H(top, -1, v1), K(front, 1, -t1), K(back, -1, -t0), h, bev or min(S.bev, th * S.th * .6), step, lip,
                 mirror={0: True, 1: False, -1: "R"}[side], sided=side == 0, art=art or S.art())


def _cut_edges(M, bm, mat, bone, bev, seg, mirror, sharp):
    """Bevel the sharp edges, keep the wear on them alone, and leave clean quads."""
    lay = bm.faces.layers.int.new("bev")
    bm.normal_update()
    was = BVHTree.FromBMesh(bm)
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > rad(sharp)]
    for q in bmesh.ops.bevel(bm, geom=edges, offset=bev, segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)["faces"]:
        q[lay] = 1
    wide = [q for q in bm.faces if not q[lay] and q.calc_area() > (bev * 4.5) ** 2 and (min(e.calc_length() for e in q.edges) > bev * 1.2 or q.calc_area() > (bev * 14) ** 2)]
    keen = [q for q in wide if min(c.calc_angle() for c in q.loops) < rad(48)]     # an even inset runs away at a keen corner
    if keen:
        bmesh.ops.inset_individual(bm, faces=keen, thickness=bev * .9, use_even_offset=False)
    even = [q for q in wide if q not in keen]
    if even:
        bmesh.ops.inset_individual(bm, faces=even, thickness=bev * .9, use_even_offset=True)
    for v in bm.verts:                                                        # very sharp corners can shoot off: bring them home
        near, _, _, far = was.find_nearest(v.co)
        if near is not None and far > bev * 1.5:
            v.co = near
    big = [q for q in bm.faces if len(q.verts) > 4]
    if big:
        t = bmesh.ops.triangulate(bm, faces=big)
        bmesh.ops.join_triangles(bm, faces=t["faces"], cmp_seam=False, cmp_sharp=False, cmp_uvs=False, cmp_vcols=False, cmp_materials=False, angle_face_threshold=.02, angle_shape_threshold=2.4)
    bm_part(M, bm, mat, bone, mirror, wear_edges=bool(wide))


def slab(M, pts, x0, x1, mat, bone=GB, bev=.0012, seg=2, mirror=False):
    """Flat part cut from plate: outline [(f, z), ...] between x0 and x1."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x0, -a, z)) for a, z in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(x1 - x0, 0, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _cut_edges(M, bm, mat, bone, min(bev * STYLE.bevk, abs(x1 - x0) * .45), max(seg, STYLE.seg), mirror, 24)


def block(M, x, f, z, w, l, h, mat, bone=GB, bev=.0012, seg=2, tilt=0, mirror=False, taper=(1, 1)):
    """Bevelled block: w across, l along the barrel, h tall. tilt: degrees, nose up. taper narrows the top."""
    c, s = math.cos(rad(tilt)), math.sin(rad(tilt))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        k = v.co.z + .5
        p, q, r = v.co.x * w * (1 + (taper[0] - 1) * k), v.co.y * l * (1 + (taper[1] - 1) * k), v.co.z * h
        v.co = Vector(at(x, f, z) + X_ * p + at(0, -c, -s) * q + at(0, -s, c) * r)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _cut_edges(M, bm, mat, bone, min(bev * STYLE.bevk, min(w, l, h) * .4), max(seg, STYLE.seg), mirror, 30)


def turned(M, prof, f, z, mat, bone=GB, seg=28, x=0.0, axis=None, mirror=False, **k):
    """Lathe work round the bore line. prof: [(radius, metres forward of f), ...]."""
    lathe(M, prof, at(x, f, z), MUZZLE if axis is None else axis, mat, bone, seg, mirror, **k)


def pin(M, f, z, x, r, mat="gun", bone=GB, mirror=True, slot=True):
    """Cross pin or screw head on the flank, with a hex socket."""
    lathe(M, [(r, -.0010), (r, .0009), (r * .84, .0016)] + ([(r * .52, .0016), (r * .46, .0004), (r * .02, .0003)] if slot else [(r * .02, .0019)]), at(x, f, z), X_, mat, bone, 14 if r > .0032 else 10, mirror)


def rail(M, S, f0, f1, z, bone=GB, w=.0106, pitch=.0100, role="gun", h=.0046):
    """Accessory rail: a dovetail with cross slots."""
    m = S.mat(role)
    n = max(2, int(round((f1 - f0) / pitch)))
    block(M, 0, (f0 + f1) / 2, z - .0004, w * 1.52, f1 - f0, .0050, m, bone, .0008, 1)
    for i in range(n):
        f = f0 + (i + .5) * (f1 - f0) / n
        block(M, 0, f, z + .0020 + h / 2, w * 2, pitch * .54, h, m, bone, .0006, 1, taper=(.84, .96))


def grip(M, S, top=(.000, .040), bot=(-.031, -.064), hw=.0148, bone=GB, fingers=True, knurl=True, cap=True):
    """Raked pistol grip with palm swell, finger grooves and textured inlays."""
    w = S.wide
    P = [np.array(top) + (np.array(bot) - np.array(top)) * k for k in np.linspace(0, 1, 9)]
    fr = [.0235, .0205, .0190, .0205, .0190, .0205, .0192, .0205, .0225]
    bk = [.0250, .0225, .0205, .0205, .0212, .0220, .0222, .0220, .0225]
    if not fingers:
        fr = [.0235, .0210, .0200, .0198, .0198, .0200, .0203, .0208, .0220]
    d = Duct([tuple(p) for p in P], [hw * w * k for k in (.96, .98, 1.02, 1.05, 1.05, 1.03, 1.0, .99, 1.02)], bk, fr, bend=True, n=2.7)
    d.mesh(M, S.mat("grip"), bone, rows=26)
    if knurl:
        for side in (1, -1):
            panel(M, S, d, .020, d.L - .014, -.0165, .0135, "inlay", rubbered(art_knurl(.0030)), .0016, .0002, bone=bone, side=side, bev=.0009, step=.006, lip=.002,
                  top=[(.020, .0060), (.036, .0135), (d.L - .024, .0135), (d.L - .014, .0100)], bot=[(.020, -.0100), (.034, -.0165), (d.L - .020, -.0165), (d.L - .014, -.0120)])
    if cap:
        q, c, T, V = d.frame(d.L - .002)
        e = Duct([(c[1] * -1 - T[1] * -.000, c[2]), (-(c + T * .010)[1], (c + T * .010)[2])], hw * w * 1.06, .0235, .0238, .003, .003, bend=True, n=3.2)
        e.mesh(M, S.mat("gun"), bone, rows=5)
    return d


def guard(M, S, f0=.022, f1=.082, z=.034, drop=.030, hw=.0058, bone=GB):
    """Trigger guard loop."""
    P = [(f0 - .004, z + .004), (f0 + .001, z - .010), (f0 + .008, z - drop * .86), (f0 + .020, z - drop), (f1 - .022, z - drop), (f1 - .008, z - drop * .82), (f1 - .001, z - .010), (f1 + .001, z + .004)]
    Duct(P, hw * S.wide, .0017, .0017, .0008, .0008, bend=True).mesh(M, S.mat("gun"), bone, rows=34)


def trigger(M, S, f=.046, z=.036, bone="trigger", role="brass"):
    P = [(f, z + .006), (f + .0010, z - .003), (f - .0010, z - .012), (f + .0018, z - .0205)]
    Duct(P, [.0040, .0038, .0034, .0030], [.0040, .0030, .0024, .0014], [.0040, .0030, .0020, .0014], .0010, .0010, bend=True).mesh(M, S.mat(role), bone, rows=12)


def rubbered(art):
    """The same carving in black rubber."""
    def fn(d):
        d.paint("rubber", -np.ones_like(d.x), 1.0)
        art(d)
    return fn


def digits(txt, h, name="glow", extra=None):
    """Small lit display."""
    def art(d):
        d.paint("cut", d.box(0, 0, d.w, d.t), 1.0)
        d.text(txt, 0, 0, h, 0, name, w=.13)
        if extra:
            extra(d)
    return art


def counter(M, S, d, t, v, w=.034, h=.017, txt="36", side=1, bone=GB, x=0.0):
    """Ammunition counter: a hooded glass set into the flank."""
    s = SideOf(d, x)
    p, ex, ey, n = on(s, v, -t, 0)
    S.screen = True                                                             # nothing may hang in front of it
    p = p + n * max(0, .0036 * (S.th - 1.10))                                  # thick panels: lift the glass clear of them
    box(M, (p + n * .0022, ex, ey, n), (w * 1.24, h * 1.42, .0062), S.mat("dark"), bone, .0016, 2, mirror="R" if side < 0 else False)
    plate(M, Flat((p + n * .0050, ex, ey, n)), (-h / 2, h / 2), (-w / 2, w / 2), .0002, .0010, S.mat("dark"), bone, bev=.0005, step=.012, lip=.001, mirror="R" if side < 0 else False,
          art=digits(txt, h * .62, extra=lambda q: [q.paint("glow", q.box(q.w * (-.40 + .072 * i), -q.t * .40, q.w * .045, q.t * .07), 1.0 if i < 9 else .25) for i in range(12)]))
    for k in (-1, 1):
        for j in (-1, 1):
            q = p + ex * w * .55 * k + ey * h * .56 * j + n * .0052
            lathe(M, [(.0015, 0), (.0015, .0006), (.0009, .0010), (.0002, .0010)], q, n, S.mat("brass"), bone, 8, mirror="R" if side < 0 else False, wear=False)


def magazine(M, S, path, hw=.0122, deep=.0165, bone="mag", window=True, base=True, ribs=5, rows=22):
    """Box magazine along a (curved) line that runs down; the wide faces carry pressed ribs and a window on the cells."""
    d = Duct(path, hw * S.wide, deep, deep, .0022, .0022, bend=True)
    d.mesh(M, S.mat("mag"), bone, rows=rows)
    L = d.L

    def ribbed(q):
        q.raise_(q.rim - .0016, .0004, .0010)
        q.paint("trim", q.rim - .0014)
        for i in range(ribs):
            y = (i - (ribs - 1) / 2) * q.t / (ribs + .6)
            q.sink(q.box(0, y, q.w * .86, q.t / (ribs + .6) * .34, 0, .0012), .0009, .0014)
        q.dents(3)
        q.scuffs(3, (.010, .030))
    k = dict(bone=bone, th=.0016, off=.0002, bev=.0008, step=.010, lip=.002)
    panel(M, S, d, L * .30, L - .010, -deep * .78, -deep * .10 if window else deep * .78, "mag", ribbed, **k)
    if window:
        n = max(3, int(L * .56 / .0125))

        def cells(q):
            q.sink(-q.rim + .0012, .0008, .0008)
            q.paint("cut", .0010 - q.rim, .9)
            for i in range(n):
                x = (i - (n - 1) / 2) * q.w * .92 / n
                c = q.box(x, 0, q.w * .92 / n * .60, q.t * .56, 0, .0010)
                q.raise_(c, .0009, .0010)
                q.paint("glow", c + .0004, 1.0 if i > n * .15 else .3)
        panel(M, S, d, L * .34, L - .016, deep * .10, deep * .74, "dark", cells, **k)
    if base:
        q, c, T, V = d.frame(L)
        a = np.array([-c[1], c[2]])
        tt, vv = np.array([-T[1], T[2]]), np.array([-V[1], V[2]])
        pts = [a + vv * x + tt * y for x, y in ((-deep * 1.16, -.0035), (deep * 1.10, -.0035), (deep * 1.22, .0020), (deep * 1.10, .0085), (-deep * 1.02, .0085), (-deep * 1.16, .0050))]
        slab(M, [tuple(p) for p in pts], -hw * S.wide * 1.16, hw * S.wide * 1.16, S.mat("gun"), bone, .0014)
    return d


def brake(M, S, f, z, r=.0150, n=4, L=.052, bore=.0045, bone=GB, role="gun"):
    """Muzzle brake: discs on a core, joined by a spine above and below, so the ports are really open."""
    m = S.mat(role)
    turned(M, [(r * .62, 0), (r * .62, L - .003), (r * .55, L), (bore, L), (bore, L - .030), (.0004, L - .030)], f, z, S.mat("dark"), bone, 24)
    turned(M, [(r * .72, -.006), (r * .94, -.004), (r * .94, .004), (r * .80, .006)], f, z, m, bone, 28, caps=(False, False))
    for i in range(n):
        h = .010 + i * (L - .016) / max(1, n - 1)
        turned(M, [(r * .58, h - .0022), (r * .96, h - .0022), (r, h - .0012), (r, h + .0012), (r * .96, h + .0022), (r * .58, h + .0022)], f, z, m, bone, 28, caps=(False, False))
    for s in (-1, 1):
        block(M, 0, f + L * .50, z + s * r * .86, r * .86, L * .92, r * .30, m, bone, .0010, 2)
    turned(M, [(r * .94, L - .0045), (r * .94, L + .0005), (r * .82, L + .0020), (bore * 1.5, L + .0020), (bore, L - .001)], f, z, m, bone, 28, caps=(False, False))


def shroud(M, S, f0, f1, z, w=.0190, up=.0200, dn=.0215, n=7, lean=.35, bone=GB, role="panel", slat="gun"):
    """Vented barrel shroud: a roof and a floor joined by slanted ribs, with the barrel showing between them."""
    w *= S.wide
    roof = Duct([(f0, z), (f1, z)], [w, w * .93], [-.0085, -.0085], [up, up * .94], .0060, .0010)
    floor = Duct([(f0, z), (f0 + (f1 - f0) * .72, z), (f1, z)], [w * 1.04, w, w * .90], [dn * 1.10, dn, dn * .72], [-.0050, -.0050, -.0050], .0010, .0068)
    roof.mesh(M, S.mat("gun"), bone)
    floor.mesh(M, S.mat("gun"), bone)
    L, g = f1 - f0, (f1 - f0) / n
    for i in range(n):
        a = f0 + g * (i + .30)
        k = lean * .0160
        slab(M, [(a, z - .0070), (a + g * .36, z - .0070), (a + g * .36 + k, z + .0105), (a + k, z + .0105)], w * .70, w * (.985 - .06 * i / n), S.mat(slat), bone, .0010, 2, mirror=True)
    for a in (f0 + .004, f1 - .005):
        slab(M, [(a - .0045, z - .0080), (a + .0045, z - .0080), (a + .0045, z + .0110), (a - .0045, z + .0110)], w * .55, w * (.99 if a < (f0 + f1) / 2 else .92), S.mat(slat), bone, .0010, 2, mirror=True)
    return roof, floor


def holo(M, S, f, z, glasses, bone=GB, w=.0170, h=.0300, L=.050):
    """Short holographic sight: a clamp, a hooded frame and a pane with a floating ring."""
    g, d = S.mat("gun"), S.mat("dark")
    slab(M, [(f - L * .5, z), (f + L * .5, z), (f + L * .5, z + .0070), (f + L * .34, z + .0110), (f - L * .30, z + .0110), (f - L * .5, z + .0060)], -w * .92, w * .92, d, bone, .0014)
    for s in (-1, 1):
        slab(M, [(f - L * .26, z + .0080), (f + L * .40, z + .0080), (f + L * .30, z + h), (f + L * .10, z + h + .0030), (f - L * .10, z + h + .0030), (f - L * .16, z + h * .62)], s * w * .80, s * w * 1.02, g, bone, .0012)
        block(M, s * w * .98, f - L * .30, z + .0040, .0050, L * .30, .0062, g, bone, .0012)
    slab(M, [(f + L * .30, z + h - .0010), (f + L * .10, z + h + .0030), (f - L * .10, z + h + .0030), (f - L * .10, z + h - .0004), (f + L * .08, z + h - .0004), (f + L * .28, z + h - .0040)], -w * .90, w * .90, g, bone, .0010)
    lathe(M, [(.0062, 0), (.0062, .0060), (.0052, .0072), (.0010, .0072)], at(-w * .98, f + L * .02, z + .0125), -X_, S.mat("brass"), bone, 18)
    lathe(M, [(.0036, 0), (.0036, .0016), (.0026, .0024), (.0004, .0024)], at(w * .98, f - L * .30, z + .0040), X_, S.mat("light"), bone, 14, wear=False)
    c = z + .0085 + (h - .0085) * .54
    a, b = w * .80, (h - .0095) * .50
    glasses.append(([at(x, f + L * .10, c + v) for x, v in ((-a, -b), (a, -b), (a, b), (-a, b))], bone))
    ring = lambda r, t: lathe(M, [(r - t, .0), (r, .0), (r, .0003), (r - t, .0003), (r - t, .0)], at(0, f + L * .094, c), Y_, S.mat("light"), bone, 28, wear=False, caps=(False, False))
    ring(.0062, .0006)
    lathe(M, [(.0008, 0), (.0008, .0003), (.0002, .0003)], at(0, f + L * .094, c), Y_, S.mat("light"), bone, 8, wear=False)
    for k in range(4):
        q = math.pi / 2 * k
        block(M, .0078 * math.cos(q), f + L * .094, c + .0078 * math.sin(q), .0024 if k % 2 == 0 else .0006, .0003, .0006 if k % 2 == 0 else .0024, S.mat("light"), bone, .00005, 1)


def glass_panes(glasses, tint=((.10, .32, .40), .13)):
    """See-through panes with their own clear material."""
    V, F, G = [], [], []
    for pts, bone in glasses:
        k = len(V)
        V += [tuple(p) for p in pts]
        F.append(list(range(k, k + len(pts))))
        G += [bone] * len(pts)
    me = bpy.data.meshes.new("Glass")
    me.from_pydata(V, [], F)
    ob = bpy.data.objects.new("Glass", me)
    bpy.context.collection.objects.link(ob)
    me.uv_layers.new(name="UVMap")
    m = bpy.data.materials.new("SightGlass")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tint[0], 1)
    b.inputs["Roughness"].default_value = .03
    b.inputs["Alpha"].default_value = tint[1]
    m.use_backface_culling = False
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    me.materials.append(m)
    for n in sorted(set(G)):
        g = ob.vertex_groups.new(name=n)
        g.add([i for i, q in enumerate(G) if q == n], 1.0, "REPLACE")
    return ob


HOUSE = dict(holds=.075, dust=0.0, grime=.60, wear=-.022, steel=((.060, .064, .074), (.118, .123, .136)), dark=((.022, .024, .028), (.046, .049, .057)), third=((.030, .031, .034), (.018, .019, .021)))


def maker_materials(S, **colours):
    """Every role a gun part can have, in this maker's paint."""
    m = soldier_materials(**{**HOUSE, **colours, **S.colours})
    m.update(steel=m["brass"], panel=m["enamel"], panel2=m["blue"], grip=m["third"], inlay=m["dark"], mag=m["gun"], rocket=m["enamel"])
    return m


def loose(d, q, draw, gap=False):
    """Draw something small that makes way for lettering. q: distance to its outline; gap: only the stretch beside the words goes."""
    was = d.h.copy(), {k: np.copy(m) for k, m in d.m.items()}
    draw()
    d.loose = getattr(d, "loose", []) + [(q, gap, *was)]
    return d


def make_room(d, area):
    """Close every window and take away every loose piece that reaches into area (< 0), for a dial or an emblem."""
    bits = getattr(d, "loose", [])
    for q, was_h, was_m in [(q, h0, m0) for q, gap, h0, m0 in reversed(bits)] + [(q - .0006, *d.solid) for q in getattr(d, "windows", ())]:
        if (np.maximum(area, q) < .0010).any():
            gone = q < .0018
            d.h[gone] = was_h[gone]
            for k in d.m:
                d.m[k] = np.where(gone, was_m.get(k, 0), d.m[k]).astype(np.float32)
    d.loose = [b for b in bits if not (np.maximum(area, b[0]) < .0010).any()]
    d.windows = [q for q in getattr(d, "windows", ()) if not (np.maximum(area, q - .0006) < .0010).any()]


def clear_words(d, s, cx, cy, h):
    """Take away every loose piece that lettering s would run into."""
    near = np.maximum(np.abs(d.x - cx) - (len(s) * h * .43 + .0006), np.abs(d.y - cy) - (h * .5 + .0006))
    bits = getattr(d, "loose", [])
    for n in reversed(range(len(bits))):
        q, gap, h0, m0 = bits[n]
        if (np.maximum(near, q) < 0).any():
            gone = q < .0018
            if gap:                                                              # a line opens for the word; short ends left over go too
                a, b, w = cx - len(s) * h * .43 - .0020, cx + len(s) * h * .43 + .0020, d.w / 2
                a, b = (-w if a + w < d.w * .37 else a), (w if w - b < d.w * .37 else b)
                gone &= (d.x > a - 1e-6) & (d.x < b + 1e-6)
            d.h[gone] = h0[gone]
            for k in d.m:
                d.m[k] = np.where(gone, m0.get(k, 0), d.m[k]).astype(np.float32)
            bits[n] = (np.where(gone, 1.0, q), gap, h0, m0)                      # gone once is gone: never wipe it again


def inside(d, s, cx, cy, h):
    """Nudge a line of lettering up or down until it stands clear of the worn rim; failing that, take the best place there is."""
    want, best = getattr(STYLE, "calm", .0052), (-1, cy)
    for k in range(11):
        for y in (cy - .0008 * k, cy + .0008 * k):
            box_ = (np.abs(d.x - cx) < len(s) * h * .40) & (np.abs(d.y - y) < h * .5)
            room = d.rim[box_].min() if box_.any() else -1
            if room > want:
                return y
            if room > best[0] + .0004:
                best = (room, y)
    return best[1]


def build_gun(name, make, bones, S=None, power=2.6, **colours):
    """make(M, S, glasses) adds the parts; bones: [(name, parent, head (f, z) or (x, f, z), tail), ...]."""
    global STYLE
    S = STYLE = S or globals().get("MAKER") or Maker()
    S.bones = {n: (a[-2:], b[-2:]) for n, p, a, b in bones}
    joint = lambda q: at(*q) if len(q) == 3 else at(0, *q)                    # (f, z), or (x, f, z) for parts off the middle line
    for stroke, own in S.ink.items():
        setattr(Canvas, stroke, lambda d, *a, _own=own, _plain=getattr(Canvas, stroke), **k: (_own(_plain, d, *a, **k), d)[1])
    write = Canvas.text                                                        # bolts and trim lines keep off the words
    Canvas.text = lambda d, s, cx, cy, h, rot=0.0, name="decal", *a, **k: ([(clear_words(d, s, cx, y, h) if name == "decal" else None, write(d, s, cx, y, h, rot, name, *a, **k)) for y in (inside(d, s, cx, cy, h) if S.name and name == "decal" and not rot else cy,)], d)[1]
    Canvas.bolts = lambda d, inset=.011, r=.0036, turn=24: ([loose(d, d.disc(x, y, r * 1.45), lambda: d.bolt(x, y, r)) for x, y in d.corners(inset, turn)], d)[1]
    for part, own in S.parts.items():
        globals()[part] = lambda M, S, *a, _own=own, _plain=globals()[part], **k: _own(_plain, M, S, *a, **k)
    new_scene(name)
    CANVASES.reset()
    CANVASES.res = float(os.environ.get("KIT_RES", globals().get("RES", 3600)))
    if S.name and ID.startswith("pistol") and "wear" in S.colours:              # small panels: the same knocks would strip them bare
        S.colours = {**S.colours, "wear": S.colours["wear"] - .030}
    mats = (S.materials or maker_materials)(S, **colours)
    M, glasses = Mesh(), []
    M.fine = 1.0
    make(M, S, glasses)
    if S.warp:
        M.v = [np.asarray(S.warp(np.asarray(v, float)), float) for v in M.v]
        glasses = [([S.warp(np.asarray(v, float)) for v in pts], b) for pts, b in glasses]
        straight = joint
        joint = lambda q: np.asarray(S.warp(straight(q)), float)
    parts = M.build(name.replace(" ", ""), mats)
    own = ID
    sets = {own: [(o, None) for o in parts.values()]}
    every = list(parts.values())
    check_bones(every, bones)
    CANVASES.finish(every, mats.values())
    for o in every:
        even_normals(o)
    rig = machine_rig(name.replace(" ", ""), [(n, p, joint(a) * ZOOM, joint(b) * ZOOM) for n, p, a, b in bones])
    ready = {}
    if glasses:
        g = glass_panes(glasses)
        ready = {own + "_glass": (g, lambda out, m=g.data.materials[0]: m)}
        every.append(g)
    for o in every:
        o.data.transform(Matrix.Scale(ZOOM, 4))
        o.data.update()
    return dict(rig=rig, sets=sets, ready=ready, mats=mats, power={k: power for k in sets}, parts=every, detail=[], shrink=1 / ZOOM)


def flank(M, S, d, f0, f1, z0, z1, role, art=None, top=None, bot=None, front=None, back=None, **k):
    """panel() for a straight Duct, with everything in plain f and z."""
    o, c = d.f0, float(d.v[0, 1])
    if role == "dark":                                                          # lights sit here: loose wires pass above
        S.lit = getattr(S, "lit", []) + [(f0, f1, z0, z1)]
    lv = lambda e: [(f - o, z - c) for f, z in e] if e else None
    st = lambda e: [(z - c, f - o) for z, f in e] if e else None
    return panel(M, S, d, f0 - o, f1 - o, z0 - c, z1 - c, role, art, top=lv(top), bot=lv(bot), front=st(front), back=st(back), **k)


def straight(st, z, ct=.003, cb=.003):
    """Duct along the bore. st: [(f, half width, bottom z, top z), ...]."""
    a = np.array(st, float)
    return Duct([(f, z) for f in a[:, 0]], a[:, 1], z - a[:, 2], a[:, 3] - z, ct, cb)


def lens_ring(M, S, p, ax, r, bone=GB, role="gun", depth=.006):
    """Small lamp or lens in a turned bezel."""
    lathe(M, [(r * .92, -.004), (r * 1.22, -.003), (r * 1.22, .0024), (r * 1.08, .0034), (r * .96, .0034), (r * .92, .0010)], p, ax, S.mat(role), bone, 22, caps=(False, False))
    lathe(M, [(r * .95, .0002), (r * .60, .0014), (r * .02, .0018)], p, ax, S.mat("light"), bone, 18, wear=False, caps=(False, True))


def plaque(M, S, x, f0, f1, z0, z1, role, art=None, **k):
    """Panel on a flat flank at half width x."""
    return flank(M, S, straight([(f0 - .01, x, z0 - .02, z1 + .02), (f1 + .01, x, z0 - .02, z1 + .02)], (z0 + z1) / 2, .0004, .0004), f0, f1, z0, z1, role, art, **k)


def chamber(M, S, d, f0, f1, z0, z1, side=-1):
    """Ejection port: a dark well with the bolt lying in it."""
    def well(q):
        q.sink(.0014 - q.rim, .0022, .0010)
        q.paint("cut", .0010 - q.rim, 1.0)
    flank(M, S, d, f0, f1, z0, z1, "dark", well, th=.0008, off=.0002, side=side, bev=.0004, lip=.001)
    zc, L = (z0 + z1) / 2, f1 - f0
    x = side * (d.x(d.at((f0 + f1) / 2 - d.f0), zc - float(d.v[0, 1])))
    lathe(M, [(.0050, -L * .34), (.0056, -L * .30), (.0056, L * .20), (.0044, L * .24), (.0044, L * .34)], at(x - side * .0034, (f0 + f1) / 2, zc), MUZZLE, S.mat("steel"), "bolt", 18)
    for z in (z0 - .0010, z1 + .0010):
        block(M, x + side * .0004, (f0 + f1) / 2, z, .0030, L * 1.10, .0022, S.mat("gun"), GB, .0008, 1)
    for f in (f0 - .0010, f1 + .0010):
        block(M, x + side * .0004, f, zc, .0030, .0022, z1 - z0 + .0040, S.mat("gun"), GB, .0008, 1)


def looking(p, ax):
    """Frame at p that faces along ax: (p, right, up, ax)."""
    n = ax / np.linalg.norm(ax)
    u = Z_ if abs(n[2]) < .9 else X_
    r = np.cross(u, n)
    r = r / np.linalg.norm(r)
    return p, r, np.cross(n, r), n


def disc(M, S, p, ax, r, role, art, bone=GB, th=.0006, mirror=False):
    """Round plate with a picture on it."""
    q = [(i / 12, math.sqrt(max(.02, 1 - (i / 6 - 1) ** 2))) for i in range(13)]
    plate(M, Flat(looking(p, ax)), (-r, r), (-r, r), .0001, th, S.mat(role), bone, bev=min(.0004, th * .6), step=r / 7, lip=.0006, mirror=mirror, U0=[(a, -b * r) for a, b in q], U1=[(a, b * r) for a, b in q], art=art)


def lens(M, S, p, ax, r, bone=GB, power=1.0, rings=True):
    """Coated glass that glows from inside: a bright rim, a dark ring and a soft core."""
    def art(d):
        a = np.hypot(d.x, d.y) / r
        d.paint("cut", a * 0 - 1, 1.0)
        d.paint("glow", a * 0 - 1, np.clip(1.15 - a * 1.25, 0, 1) ** 1.3 * power)
        if rings:
            d.paint("glow", (np.abs(a - .84) - .035) * r, .85 * power)
            d.paint("glow", (np.abs(a - .62) - .012) * r, .50 * power)
        d.paint("glow", (np.hypot(d.x + r * .34, (d.y - r * .36) * 1.5) - r * .13), 1.0)
    disc(M, S, p, ax, r, "dark", art, bone)


def prongs(M, S, f, z, r=.0110, L=.040, n=4, bone=GB, role="gun"):
    """Open flash hider: a collar and n separate prongs."""
    m = S.mat(role)
    turned(M, [(r * .70, -.004), (r, -.002), (r, .009), (r * .82, .011), (.0045, .011), (.0045, -.002)], f, z, m, bone, 26, caps=(False, False))
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        e = X_ * math.sin(a) + Z_ * math.cos(a)
        box(M, (at(0, f + .009 + L / 2, z) + e * r * .72, np.cross(MUZZLE, e), MUZZLE, e), (r * 1.70 / n * 1.6, L, r * .46), m, bone, .0010, 2)
    turned(M, [(.0050, 0), (.0050, L * .30), (.0040, L * .30), (.0040, .001)], f + .010, z, S.mat("dark"), bone, 18, caps=(False, False))


def red_dot(M, S, f, z, glasses, bone=GB, r=.0128, L=.036, rise=.016):
    """Small red-dot sight: a short tube on a riser with glass at both ends."""
    g, dk, c = S.mat("gun"), S.mat("dark"), z + rise
    slab(M, [(f - L * .55, z), (f + L * .55, z), (f + L * .50, z + .0060), (f + L * .28, z + rise * .55), (f - L * .28, z + rise * .55), (f - L * .50, z + .0060)], -.0118, .0118, dk, bone, .0014)
    turned(M, [(r * .84, 0), (r, .0008), (r, .0050), (r * .93, .0062), (r * .93, L - .0090), (r, L - .0078), (r, L - .0008), (r * .84, L), (r * .80, L - .003), (r * .80, .003), (r * .84, 0)], f - L / 2, c, g, bone, 36, caps=(False, False))
    for a in (0, math.pi / 2):
        e = Z_ * math.cos(a) - X_ * math.sin(a)
        lathe(M, [(.0052, 0), (.0052, .0048), (.0045, .0058), (.0006, .0058)], at(0, f, c) + e * r * .90, e, g, bone, 18)
        for i in range(8):
            q = 2 * math.pi * i / 8
            t, u = np.cross(e, MUZZLE), MUZZLE
            box(M, (at(0, f, c) + e * (r * .90 + .0026) + (t * math.cos(q) + u * math.sin(q)) * .0052, t * -math.sin(q) + u * math.cos(q), e, t * math.cos(q) + u * math.sin(q)), (.0014, .0040, .0010), g, bone, .0003, 1)
    block(M, r * .98, f, c - .0010, .0040, L * .46, .0070, dk, bone, .0010)
    lathe(M, [(.0016, 0), (.0016, .0007), (.0003, .0009)], at(r * .98 + .0020, f + L * .12, c - .0010), X_, S.mat("light"), bone, 10, wear=False)
    for k in (-.34, .36):
        glasses.append(([at(r * .80 * math.sin(2 * math.pi * i / 20), f + L * k, c + r * .80 * math.cos(2 * math.pi * i / 20)) for i in range(20)], bone))
    lathe(M, [(.0011, 0), (.0011, .0003), (.0002, .0003)], at(0, f + L * .30, c), Y_, S.mat("light"), bone, 10, wear=False)
    return c


def scope(M, S, f0, f1, z, r=.0150, bell=.0230, eye=.0190, mounts=(), bone=GB, role="gun", caps=True, power=1.0):
    """Long sight: turned tube with objective bell, eyepiece, three turrets, ring mounts and lit glass."""
    g, dk, L = S.mat(role), S.mat("dark"), f1 - f0
    a, b = L * .24, L * .70
    turned(M, [(eye * .80, .004), (eye * .82, .0005), (eye * .94, 0), (eye, .0012), (eye, .012), (eye * .95, .0135), (eye * .95, a * .62), (r * 1.02, a), (r, a + .003), (r, L * .40), (r * 1.30, L * .41), (r * 1.34, L * .42), (r * 1.34, L * .545), (r * 1.30, L * .555), (r, L * .565), (r, b), (bell * .95, L * .84), (bell * .95, L - .016), (bell, L - .0145), (bell, L - .0012), (bell * .95, L), (bell * .86, L - .0005), (bell * .84, L - .006)], f0, z, g, bone, 44, caps=(False, False))
    for i in range(20):                                                                                              # focus ring
        q = 2 * math.pi * i / 20
        e = X_ * math.sin(q) + Z_ * math.cos(q)
        box(M, (at(0, f0 + .0185 + a * .10, z) + e * eye * .95, np.cross(MUZZLE, e), MUZZLE, e), (eye * .15, a * .26, .0018), S.mat("rubber"), bone, .0004, 1)
    for k, e in enumerate((Z_, -X_, X_)):                                                                               # turrets
        h, w = (.0150, .0092) if k < 2 else (.0100, .0100)
        lathe(M, [(w * 1.12, 0), (w * 1.12, .0030), (w, .0038), (w, h - .0014), (w * .88, h), (.0008, h)], at(0, f0 + L * .482, z) + e * r * 1.26, e, dk if k == 2 else g, bone, 24)
        t = np.cross(e, MUZZLE)
        if k < 2:
            for i in range(14):
                q = 2 * math.pi * i / 14
                n = t * math.cos(q) + MUZZLE * math.sin(q)
                box(M, (at(0, f0 + L * .482, z) + e * (r * 1.26 + h * .60) + n * w, np.cross(e, n), e, n), (.0018, h * .46, .0012), g, bone, .0003, 1)
        else:
            lathe(M, [(w * .60, h), (w * .60, h + .0004), (w * .08, h + .0006)], at(0, f0 + L * .482, z) + e * r * 1.26, e, S.mat("light"), bone, 16, wear=False)
    for f, foot in mounts:
        turned(M, [(r * .98, 0), (r * 1.24, .0006), (r * 1.24, .0134), (r * .98, .0140)], f - .007, z, dk, bone, 34, caps=(False, False))
        slab(M, [(f - .009, foot), (f + .009, foot), (f + .009, foot + .006), (f + .007, z - r * .80), (f - .007, z - r * .80), (f - .009, foot + .006)], -.0110, .0110, dk, bone, .0014)
        block(M, r * 1.26, f, z, .0060, .0140, .0100, dk, bone, .0012, mirror=True)
        pin(M, f, z + .0002, r * 1.26 + .0030, .0024, "steel")
        block(M, .0130, f, foot + .0040, .0050, .0110, .0060, S.mat("gun"), bone, .0010, mirror=True)
    lens(M, S, at(0, f1 - .0070, z), MUZZLE, bell * .86, bone, power)
    lens(M, S, at(0, f0 + .0050, z), -MUZZLE, eye * .81, bone, power * .55)
    if caps:                                                                                                          # flipped-up lens cover
        turned(M, [(bell * 1.00, -.006), (bell * 1.05, -.0055), (bell * 1.05, .0005), (bell * 1.00, .001)], f1 - .004, z, dk, bone, 40, caps=(False, False))
        lathe(M, [(bell * .98, 0), (bell * 1.02, .0006), (bell * 1.02, .0034), (bell * .92, .0044), (.0010, .0044)], at(0, f1 - .003, z + bell * 1.05 + bell * .98), at(0, -.985, .17), S.mat("rubber"), bone, 36)
        block(M, 0, f1 - .0045, z + bell * 1.05, .0120, .0080, .0060, dk, bone, .0012)


def bipod(M, S, f, z, L=.17, x=.016, bone="bipod", drop=.10):
    """Folded two-leg stand: a yoke, two telescoping legs lying back along the barrel, springs and rubber feet."""
    g, dk = S.mat("gun"), S.mat("dark")
    slab(M, [(f - .016, z), (f + .016, z), (f + .013, z - .013), (f - .010, z - .013)], -x * .80, x * .80, dk, GB, .0018)
    lathe(M, [(.0060, -x * 1.30), (.0060, x * 1.30)], at(0, f, z - .0085), X_, g, bone, 18)
    d = at(0, -1, -drop)
    d = d / np.linalg.norm(d)
    n = at(0, -drop, 1) / math.hypot(1, drop)
    for s in (1, -1):
        p = at(s * x * 1.12, f, z - .0085)
        box(M, (p + d * .012, X_, d, n), (.0085, .036, .0135), g, bone, .0016, 2)
        lathe(M, [(.0048, .02), (.0054, .021), (.0054, L * .56), (.0062, L * .565), (.0062, L * .62), (.0052, L * .63), (.0036, L * .63), (.0036, L * .93)], p, d, dk, bone, 16)
        for i in range(6):
            lathe(M, [(.0036, 0), (.0043, .0006), (.0043, .0018), (.0036, .0024)], p + d * (L * .66 + i * L * .038), d, g, bone, 12, caps=(False, False))
        box(M, (p + d * L * .97 - n * .0010, X_, d, n), (.0125, .024, .0125), S.mat("rubber"), bone, .0026, 3)
        lathe(M, [(.0034, 0), (.0034, .0020), (.0024, .0028), (.0004, .0028)], p + X_ * s * .0042 + d * .004, X_ * s, S.mat("steel"), bone, 14)
        tube(M, [p + n * .0085 + d * (.006 + .020 * k / 24) + (X_ * math.cos(k * 1.57) + n * math.sin(k * 1.57)) * .0026 for k in range(25)], .0006, "steel", bone, 5, 60)


def open_sight(M, S, f0, f1, z, bone=GB, h=.0150):
    """Fixed open sight: a notched rear blade between ears and a hooded front post, with lit dots."""
    g = S.mat("gun")
    slab(M, [(f0 - .010, z), (f0 + .010, z), (f0 + .005, z + h * .70), (f0 - .003, z + h), (f0 - .008, z + h)], .0030, .0092, g, bone, .0010, mirror=True)
    block(M, 0, f0, z + h * .22, .0180, .0180, h * .46, g, bone, .0010)
    for s in (1, -1):
        lathe(M, [(.0014, 0), (.0014, .0005), (.0002, .0007)], at(s * .0060, f0 - .0080, z + h * .74), Y_, S.mat("light"), bone, 10, wear=False)
    slab(M, [(f1 - .010, z), (f1 + .008, z), (f1 + .006, z + h * 1.04), (f1 - .002, z + h * 1.16), (f1 - .005, z + h * 1.04)], .0066, .0092, g, bone, .0010, mirror=True)
    block(M, 0, f1, z + h * .14, .0180, .0170, h * .30, g, bone, .0010)
    slab(M, [(f1 - .004, z), (f1 + .005, z), (f1 + .002, z + h * .86), (f1 - .001, z + h * .86)], -.0014, .0014, g, bone, .0006)
    lathe(M, [(.0012, 0), (.0012, .0005), (.0002, .0007)], at(0, f1 - .0014, z + h * .74), Y_, S.mat("light"), bone, 10, wear=False)


def lamps(n, lit, name="glow"):
    """Row of small lamp windows, standing across a slim plate."""
    def art(d):
        d.sink(-d.rim + .0008, .0006, .0006)
        d.paint("cut", .0008 - d.rim, .9)
        for i in range(n):
            d.paint(name, d.box((i - (n - 1) / 2) * d.w * .92 / n * d.side, 0, d.w * .92 / n * .62, d.t * .46, 0, .0004), 1.0 if i < lit else .22)
    return art


def tank_brake(M, S, f, z, hw=.022, h=.040, L=.090, n=3, r=.0062, bone=GB, role="gun"):
    """Big square muzzle brake: raked baffles between a floor and a roof, open to both sides."""
    m, dk = S.mat(role), S.mat("dark")
    turned(M, [(h * .34, 0), (h * .34, L), (r, L), (r, L - .040), (.0004, L - .040)], f, z, dk, bone, 26, caps=(False, False))
    slab(M, [(f, z + h * .30), (f + L, z + h * .30), (f + L, z + h * .42), (f + L - .010, z + h * .50), (f + .006, z + h * .50), (f, z + h * .44)], -hw * .80, hw * .80, m, bone, .0016)
    slab(M, [(f, z - h * .30), (f + L, z - h * .30), (f + L, z - h * .42), (f + L - .010, z - h * .50), (f + .006, z - h * .50), (f, z - h * .44)], -hw * .80, hw * .80, m, bone, .0016)
    for i in range(n + 1):
        a = f + .001 + i * (L - .013) / n
        w = .012 if i in (0, n) else .0075
        k = 0 if i in (0, n) else -.007
        for s in (1, -1):
            slab(M, [(a, z - h * .43), (a + w, z - h * .43), (a + w + k * .2, z - h * .20), (a + w + k, z), (a + w + k * .2, z + h * .20), (a + w, z + h * .43), (a, z + h * .43), (a + k * .2, z + h * .20), (a + k, z), (a + k * .2, z - h * .20)], s * h * .24, s * hw, m, bone, .0012)
    turned(M, [(h * .30, -.0050), (h * .40, -.0038), (h * .40, .0010), (h * .34, .0020)], f, z, m, bone, 32, caps=(False, False))
    turned(M, [(r * 1.9, L - .001), (r * 1.9, L + .0022), (r * 1.5, L + .0030), (r * 1.05, L + .0030), (r, L)], f, z, m, bone, 30, caps=(False, False))


def art_tape(pitch=.018, lean=.55):
    """Grip tape wound round a stock: overlapping edges, gritty face, rubbed and lifting in places."""
    def art(d):
        d.paint("rubber", -np.ones_like(d.x), .93)
        v = (d.x + d.y * lean * d.side) / pitch
        k = v - np.floor(v)
        d.raise_((k - .90) * pitch, .0005, .0012)
        d.groove(np.minimum(k, 1 - k) * pitch, .0011, .0007)
        a = .0021
        d.raise_(np.hypot(((d.x + d.y) / a) % 1 - .5, ((d.x - d.y) / a) % 1 - .5) * a - a * .24, .00016, .0005)
        d.clear("rubber", np.minimum(k, 1 - k) * pitch - .0006 - .0008 * np.sin(d.x * 310) * np.sin(d.y * 270 + 1), .0010)
        d.scuffs(7, (.010, .040))
    return art


def cheek(M, S, f0, f1, z, lift=.012, hw=.0150, bone="stock", posts=2):
    """Adjustable cheek rest: padded saddle on steel posts with a clamp wheel."""
    slab(M, [(f0, z + lift), (f1, z + lift), (f1 + .004, z + lift + .005), (f1 - .004, z + lift + .0140), (f0 + .008, z + lift + .0160), (f0 - .003, z + lift + .0060)], -hw, hw, S.mat("gun"), bone, .0034, 3)
    slab(M, [(f0 + .006, z + lift + .0135), (f1 - .006, z + lift + .0120), (f1 - .010, z + lift + .0180), (f0 + .012, z + lift + .0200)], -hw * .82, hw * .82, S.mat("rubber"), bone, .0030, 3)
    for i in range(posts):
        f = f0 + (f1 - f0) * (.22 + .56 * i / max(1, posts - 1))
        lathe(M, [(.0036, -.016), (.0036, lift + .001)], at(0, f, z), Z_, S.mat("steel"), bone, 14)
        lathe(M, [(.0062, -.003), (.0062, .0020), (.0050, .0030), (.0036, .0030)], at(0, f, z), Z_, S.mat("gun"), bone, 18, caps=(False, False))
    knob(M, S, at(hw * .80, f0 + (f1 - f0) * .5, z - .010), X_, .0078, bone)


def knob(M, S, p, ax, r=.008, bone=GB, role="gun", n=14, h=.007):
    """Knurled thumb wheel."""
    lathe(M, [(r * .5, -.002), (r * .5, .0010), (r, .0014), (r, h - .0010), (r * .86, h), (.0006, h)], p, ax, S.mat(role), bone, 24)
    t = np.cross(ax, Z_ if abs(ax[2]) < .9 else Y_)
    t = t / np.linalg.norm(t)
    b = np.cross(ax, t)
    for i in range(n):
        q = 2 * math.pi * i / n
        e = t * math.cos(q) + b * math.sin(q)
        box(M, (p + ax * h * .52 + e * r, np.cross(ax, e), ax, e), (r * .20, h * .62, .0012), S.mat(role), bone, .0003, 1)


def butt(M, S, f, z0, z1, hw=.0150, bone="stock", pad=.016, ribs=6):
    """Shoulder plate with a ribbed rubber pad. f = front of the plate."""
    g, r = S.mat("gun"), S.mat("rubber")
    slab(M, [(f, z1), (f - .010, z1 + .002), (f - .014, z1 - .006), (f - .012, (z0 + z1) / 2), (f - .014, z0 + .006), (f - .010, z0 - .002), (f, z0)], -hw, hw, g, bone, .0022, 3)
    slab(M, [(f - .0095, z1 + .004), (f - .0095 - pad * .55, z1 + .003), (f - .010 - pad, z1 - .008), (f - .010 - pad * .82, (z0 + z1) / 2), (f - .010 - pad, z0 + .008), (f - .0095 - pad * .55, z0 - .003), (f - .0095, z0 - .004), (f - .0135, z0 + .006), (f - .0115, (z0 + z1) / 2), (f - .0135, z1 - .006)], -hw * 1.08, hw * 1.08, r, bone, .0036, 3)
    for i in range(ribs):
        z = z0 + (z1 - z0) * (i + .8) / (ribs + .6)
        block(M, 0, f - .0100 - pad * (.90 + .06 * abs(i - ribs / 2 + .5) / ribs * 2), z, hw * 1.7, .0040, .0046, r, bone, .0008, 1)


def bolt_arm(M, S, f, z, x, drop=.026, out=.030, r=.0088, sweep=-.006):
    """Turned-down bolt handle on the right side, with a knurled ball."""
    a, b = at(-x, f, z), at(-x - out, f + sweep, z - drop)
    tube(M, [a, a * .7 + b * .3 - Z_ * .0010, a * .3 + b * .7 - Z_ * .0006, b], .0042, "steel", "bolt", 12, 14)
    d = (b - a) / np.linalg.norm(b - a)
    lathe(M, [(.0050, -.003), (.0064, -.001), (r, .0050), (r, .0140), (r * .86, .0180), (r * .5, .0202), (.0004, .0206)], b, d, S.mat("gun"), "bolt", 24)
    t = np.cross(d, MUZZLE)
    t = t / np.linalg.norm(t)
    u = np.cross(d, t)
    for i in range(16):
        q = 2 * math.pi * i / 16
        e = t * math.cos(q) + u * math.sin(q)
        box(M, (b + d * .0095 + e * r, np.cross(d, e), d, e), (.0017, .0080, .0012), S.mat("gun"), "bolt", .0003, 1)


# ------------------------------------------------- flat work for crates and tools ---
def face(M, S, c, right, up, w, h, role, art=None, th=.006, off=.0004, cut=0.0, bone=GB, bev=.0016, step=.05, lip=.006, mirror=False, seed=None):
    """Flat panel w x h centred on c with its picture upright; cut: chamfered corners (one number, or four from bottom left, clockwise)."""
    r, u = np.asarray(right, float), np.asarray(up, float)
    n = np.cross(r, u)
    k = (cut,) * 4 if np.isscalar(cut) else cut
    U0 = sorted({(0.0, -w / 2 + k[0]), (k[0] / h, -w / 2), (1 - k[1] / h, -w / 2), (1.0, -w / 2 + k[1])}) if max(k) else None
    U1 = sorted({(0.0, w / 2 - k[3]), (k[3] / h, w / 2), (1 - k[2] / h, w / 2), (1.0, w / 2 - k[2])}) if max(k) else None
    return plate(M, Flat((np.asarray(c, float), r, u, n)), (-h / 2, h / 2), (-w / 2, w / 2), off, th, S.mat(role), bone, U0=U0, U1=U1, bev=bev, step=step, lip=lip, mirror=mirror, art=art or S.art(), seed=seed)


def extrude(M, S, pts, org, a, b, depth, role, bone=GB, bev=.002, seg=2, mirror=False):
    """Any flat outline [(along a, along b), ...] pushed out by depth along a x b, with worn bevels."""
    a, b, o = np.asarray(a, float), np.asarray(b, float), np.asarray(org, float)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(o + a * p + b * q) for p, q in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)], vec=np.cross(a, b) * depth)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _cut_edges(M, bm, S.mat(role), bone, min(bev, abs(depth) * .45), seg, mirror, 24)
