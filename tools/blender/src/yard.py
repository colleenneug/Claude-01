# ============================================================================
#  YARD - for places: walls, floors, buildings, machinery, rocks and furniture.
#  Everything here is given in REAL metres; K shrinks it onto the bench, where
#  every place is about 2 m across so that textures come out equally sharp.
# ============================================================================
K = 1.0
RT = "root"


def g3(x, f, z):
    """Real metres: x right, f toward the viewer, z up."""
    return at(x * K, f * K, z * K)


def turn(yaw=0, pitch=0, roll=0):
    """Axes (right, front, up) after turning about up, right and front."""
    a, b, c = rad(yaw), rad(pitch), rad(roll)
    X, F, Z = X_, MUZZLE, Z_
    X, F = X * math.cos(a) + F * math.sin(a), F * math.cos(a) - X * math.sin(a)
    F, Z = F * math.cos(b) + Z * math.sin(b), Z * math.cos(b) - F * math.sin(b)
    X, Z = X * math.cos(c) + Z * math.sin(c), Z * math.cos(c) - X * math.sin(c)
    return X, F, Z


# ------------------------------------------------------------------- shapes ---
def cube(M, x, f, z, w, l, h, mat, bev=.008, seg=1, yaw=0, pitch=0, roll=0, bone=RT, mirror=False, taper=(1, 1), puff=0.0, cuts=0):
    """Box round its middle: w across, l front to back, h high. Wear stays on the edges, however big it is."""
    if not puff and not cuts and max(w, l, h) > bev * 14 and min(w, l, h) > bev * 2.2:
        X, F, Z = turn(yaw, pitch, roll)
        o = g3(x, f, z)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            c = v.co
            a, b = (taper if c.z > 0 else (1, 1))
            v.co = Vector(o + X * c.x * w * a * K + F * c.y * l * b * K + Z * c.z * h * K)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        return _cut_edges(M, bm, mat, bone, min(bev, min(w, l, h) * .4) * K, seg, mirror, 20)
    box(M, (g3(x, f, z), *turn(yaw, pitch, roll)), (w * K, l * K, h * K), mat, bone, bev * K, seg, taper, puff * K, cuts, mirror)


_loose_box = box


def box(M, frame, size, mat, bone, bev=0.004, seg=2, taper=(1, 1), puff=0.0, cuts=0, mirror=False, shift=(0, 0)):
    """Box in a local frame, as before; the big ones keep their wear on the edges instead of all over."""
    a, b, c = sorted(size)
    if puff or cuts or tuple(shift) != (0, 0) or c < .30 * K or b < bev * 8 or a < bev * 2.2:
        return _loose_box(M, frame, size, mat, bone, bev, seg, taper, puff, cuts, mirror, shift)
    o, X, Y, Z = (np.asarray(q, float) for q in frame)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        q = v.co
        s, t = taper if q.z > 0 else (1, 1)
        v.co = Vector(o + X * q.x * size[0] * s + Y * q.y * size[1] * t + Z * q.z * size[2])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _cut_edges(M, bm, mat, bone, bev, seg, mirror, 20)


def pan(M, S, x, f, z, w, h, role, art=None, th=.02, look="front", cut=0.0, bev=.006, step=.35, lip=.02, bone=RT, off=0.0, seed=None, mirror=False, tilt=0, yaw=0, spin=0, rear=None):
    """Flat panel with a picture on it. look: front, back, left, right, up, down; tilt leans it back, yaw turns it.
    rear: closes the back too: True, or (role, picture) for a different one."""
    r, u = dict(front=(X_, Z_), back=(-X_, Z_), right=(BACK, Z_), left=(MUZZLE, Z_), up=(X_, BACK), down=(X_, MUZZLE))[look]
    if yaw:                                                                   # turned about the vertical, like turn()
        a = rad(yaw)
        r, u = [vec(v[0] * math.cos(a) + v[1] * math.sin(a), v[1] * math.cos(a) - v[0] * math.sin(a), v[2]) for v in (r, u)]
    n = np.cross(r, u)
    if tilt:
        a = rad(tilt)
        u, n = u * math.cos(a) - n * math.sin(a), n * math.cos(a) + u * math.sin(a)
    if spin:
        a = rad(spin)
        r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a)
    if rear:
        role2, art2 = (role, None) if rear is True else rear
        t2, keep = min(.004, th * .4), M.density
        M.density = keep * .55                                                # seen less often: a smaller share of the picture
        c2 = tuple(np.array([cut] * 4 if np.isscalar(cut) else cut)[[3, 2, 1, 0]] * K)
        face(M, S, g3(x, f, z) + n * (off + t2) * K, -r, u, w * K, h * K, role2, art2 or skin(), t2 * K, 0, c2, bone, min(bev * K, t2 * K * .5), step * K, min(lip, .02) * K, mirror, None if seed is None else seed + 500)
        M.density = keep
    return face(M, S, g3(x, f, z), r, u, w * K, h * K, role, art or skin(), th * K, off * K, tuple(c * K for c in cut) if not np.isscalar(cut) else cut * K, bone, bev * K, step * K, lip * K, mirror, seed)


def fillet(P, r):
    """Round the corners of a path."""
    P = [np.asarray(p, float) for p in P]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = a - b, c - b
        q = min(r, np.linalg.norm(u) * .49, np.linalg.norm(v) * .49)
        u, v = unit(u), unit(v)
        if q < 1e-6 or float(u @ v) < -.999:
            out.append(b)
            continue
        s, e = b + u * q, b + v * q
        out += [(1 - k) ** 2 * s + 2 * k * (1 - k) * b + k * k * e for k in (0, .25, .5, .75, 1)]
    return out + [P[-1]]


def rings_along(P, sect):
    """Sweep a closed section [(a, b), ...] along points without twisting."""
    P = np.array(P)
    T, A, B = _sweep_frames(P)
    return [[p + a * q[0] + b * q[1] for q in sect(i)] for i, (p, a, b) in enumerate(zip(P, A, B))]


def _sweep_frames(P):
    T = np.vstack([P[1] - P[0], (P[2:] - P[:-2]) if len(P) > 2 else np.zeros((0, 3)), P[-1] - P[-2]])
    T = T / np.linalg.norm(T, axis=1)[:, None]
    ref = Z_ if abs(T[0] @ Z_) < .9 else X_
    a = unit(np.cross(T[0], ref))
    A = []
    for t in T:
        a = unit(a - t * float(a @ t))
        A.append(a)
    A = np.array(A)
    return T, A, np.cross(T, A)


def run(M, pts, r, mat, seg=10, bend=0.0, bone=RT, mirror=False, ends=(True, True), weights=None):
    """Pipe or bar through exact points (real metres); bend: radius of its elbows. r may be a function of 0..1."""
    P = [g3(*p) for p in pts]
    P = fillet(P, bend * K) if bend else P
    rf = r if callable(r) else (lambda k: r)
    n = max(1, len(P) - 1)
    grid_tube(M, rings_along(P, lambda i: [(math.cos(2 * math.pi * j / seg) * rf(i / n) * K, math.sin(2 * math.pi * j / seg) * rf(i / n) * K) for j in range(seg)]), mat, bone, ends, mirror=mirror, weights=[weights(i / n) for i in range(n + 1)] if weights else None)


def sag(a, b, drop, n=8, sway=0.0):
    """Points of a cable hanging between a and b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return [tuple(a + (b - a) * k + vec(sway * math.sin(k * 7), sway * math.cos(k * 5), -drop * 4 * k * (1 - k))) for k in np.linspace(0, 1, n)]


OUTLINES = dict(
    I=lambda w, h, t: [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + t), (t / 2, -h / 2 + t), (t / 2, h / 2 - t), (w / 2, h / 2 - t), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, h / 2 - t), (-t / 2, h / 2 - t), (-t / 2, -h / 2 + t), (-w / 2, -h / 2 + t)],
    C=lambda w, h, t: [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + t), (-w / 2 + t, -h / 2 + t), (-w / 2 + t, h / 2 - t), (w / 2, h / 2 - t), (w / 2, h / 2), (-w / 2, h / 2)],
    L=lambda w, h, t: [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + t), (-w / 2 + t, -h / 2 + t), (-w / 2 + t, h / 2), (-w / 2, h / 2)],
    box=lambda w, h, t: [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])


def beam(M, a, b, w, h, mat, kind="I", t=.012, up=None, bev=0.0, bone=RT, mirror=False):
    """Rolled steel from a to b (real metres)."""
    p, q = g3(*a), g3(*b)
    d = unit(q - p)
    up = np.asarray(up, float) if up is not None else (Z_ if abs(d @ Z_) < .95 else MUZZLE)
    x = unit(np.cross(d, up))
    y = np.cross(x, d)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(p + x * u * K + y * v * K) for u, v in OUTLINES[kind](w, h, t)])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)], vec=q - p)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bev:
        _cut_edges(M, bm, mat, bone, bev * K, 1, mirror, 24)
    else:
        bm_part(M, bm, mat, bone, mirror)


def prism(M, pts, a, b, depth, org, mat, bev=.006, seg=1, bone=RT, mirror=False):
    """Outline [(along a, along b), ...] in real metres, pushed out by depth along a x b."""
    a, b, o = np.asarray(a, float), np.asarray(b, float), g3(*org)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(o + a * p * K + b * q * K) for p, q in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)], vec=np.cross(a, b) * depth * K)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _cut_edges(M, bm, mat, bone, min(bev, abs(depth) * .4) * K, seg, mirror, 24)


class Globe:
    """The tank itself: t = height angle, u = angle round (0 at the front)."""

    def __init__(self, c, r):
        self.c, self.r = np.asarray(c, float), r

    def P(self, t, u):
        a, b = rad(t), rad(u)
        return self.c + self.r * vec(math.sin(b) * math.cos(a), -math.cos(b) * math.cos(a), math.sin(a))

    def C(self, t, u):
        return self.c

    def N(self, t, u):
        return unit(self.P(t, u) - self.c)


def Strand(pts, front=(0, 1, 0), flat=(1.0, 1.0, .6), n=None, power=2.2):
    """Living tube along (x, f, z, radius) in real metres; front: the way its armour looks. t = 0..1, u = 0 on the armoured side."""
    P = np.array(pts, float)
    k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1))]
    k = list(k / k[-1])
    n = n or max(8, len(pts) * 4)
    rows = [hermite(k, [list(p) for p in P], i / (n - 1)) for i in range(n)]
    s = Limb([(i / (n - 1), tuple(g3(*q[:3])), q[3] * flat[0] * K, q[3] * flat[1] * K, q[3] * flat[2] * K, power) for i, q in enumerate(rows)], front=(front[0], -front[1], front[2]))
    s.fixed = True
    s.L = float(sum(np.linalg.norm(np.array(a[:3]) - np.array(b[:3])) for a, b in zip(rows, rows[1:])))
    s.r = lambda t: float(hermite(k, [[p[3]] for p in P], t)[0])
    return s


class Ribs:
    """Folded sheet steel: a flat wall whose ribs are really there. duty: width of the raised flat, of 1."""

    def __init__(self, frame, pitch, depth, duty=.42, slope=.12):
        self.o, self.x, self.y, self.z = [np.asarray(v, float) for v in frame]
        self.p, self.d, self.q, self.e = pitch, depth, duty / 2, slope

    def P(self, t, u):
        k = abs((u / self.p) % 1.0 - .5)
        return self.o + self.x * u + self.y * t + self.z * self.d * float(np.clip((self.q + self.e - k) / self.e, 0, 1))

    def C(self, t, u):
        return self.o + self.x * u + self.y * t - self.z

    def N(self, t, u):
        return self.z

    def knots(self, u0, u1):
        out = []
        for i in range(int(u0 / self.p) - 2, int(u1 / self.p) + 3):
            for k in (.5 - self.q - self.e, .5 - self.q, .5 + self.q, .5 + self.q + self.e):
                u = (i + k) * self.p
                if u0 < u < u1:
                    out.append((u - u0) / (u1 - u0))
        return out


def ribbed(M, S, x, f, z, w, h, role, art=None, pitch=.25, depth=.05, th=.01, look="front", bone=RT, duty=.42, step=1.2, seed=None, mirror=False, top=None, back=False):
    """Trapezoid steel cladding, ribs upright. top: outline of its upper edge [(0..1, metres down)]."""
    r, u = dict(front=(X_, Z_), back=(-X_, Z_), right=(BACK, Z_), left=(MUZZLE, Z_), up=(X_, BACK), down=(X_, MUZZLE))[look]
    R = Ribs((g3(x, f, z), r, u, np.cross(r, u)), pitch * K, depth * K, duty)
    T1 = [(a, (h / 2 - b) * K) for a, b in top] if top else None
    plate(M, R, (-h / 2 * K, h / 2 * K), (-w / 2 * K, w / 2 * K), 0, th * K, S.mat(role), bone, T1=T1, eb=R.knots(-w / 2 * K, w / 2 * K), bev=min(.003, th * .4) * K, step=step * K, lip=.01 * K, art=art or plain(), seed=seed, mirror=mirror, back=back)


def turnpart(M, prof, p, ax, mat, seg=20, bone=RT, mirror=False, **k):
    """Turned part; profile [(radius, height), ...] in real metres."""
    lathe(M, [(max(r, .0002) * K, h * K) for r, h in prof], g3(*p), ax, mat, bone, seg, mirror, **k)


def drum(M, p, ax, r, h, mat, seg=20, bev=.006, bone=RT, mirror=False):
    turnpart(M, [(0, 0), (r - bev, 0), (r, bev), (r, h - bev), (r - bev, h), (0, h)], p, ax, mat, seg, bone, mirror, caps=(False, False))


def flange(M, p, ax, r, mat, w=.05, bolts=6, bone=RT, mirror=False, seg=16, bolt="steel"):
    """Bolted collar on a pipe."""
    turnpart(M, [(r, -w / 2), (r * 1.42, -w / 2), (r * 1.46, -w * .30), (r * 1.46, w * .30), (r * 1.42, w / 2), (r, w / 2)], p, ax, mat, seg, bone, mirror, caps=(False, False))
    ax = unit(ax)
    x = unit(np.cross(ax, Z_ if abs(ax @ Z_) < .9 else X_))
    y = np.cross(ax, x)
    for i in range(bolts):
        a = 2 * math.pi * i / bolts
        c = g3(*p) + (x * math.cos(a) + y * math.sin(a)) * r * 1.22 * K
        lathe(M, [(r * .13 * K, -w * .80 * K), (r * .13 * K, w * .80 * K)], c, ax, bolt, bone, 6, mirror)


def bolts_on(M, pts, ax, r=.018, h=.014, mat="steel", bone=RT, mirror=False):
    """Hexagon heads at exact points."""
    for p in pts:
        lathe(M, [(r * K, 0), (r * K, h * .8 * K), (r * .82 * K, h * K)], g3(*p), ax, mat, bone, 6, mirror, caps=(False, True))


def line_of(a, b, n):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return [tuple(a + (b - a) * (i + .5) / n) for i in range(n)]


def handrail(M, pts, h=1.05, mat="steel", post=1.2, r=.022, mids=(.52,), toe=None, bone=RT, seg=8):
    """Posts and rails along a walkway edge."""
    P = [np.asarray(p, float) for p in pts]
    for k in (*mids, 1.0):
        run(M, [tuple(p + vec(0, 0, h * k)) for p in P], r if k == 1 else r * .72, mat, seg, .12 if len(P) > 2 else 0, bone)
    for a, b in zip(P, P[1:]):
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / post))
        for i in range(n + 1):
            p = a + (b - a) * i / n
            run(M, [tuple(p), tuple(p + vec(0, 0, h))], r * .92, mat, seg, 0, bone)
            turnpart(M, [(r * 2.1, 0), (r * 2.1, .012), (r * 1.1, .018)], tuple(p), Z_, mat, 8, bone)
        if toe:
            beam(M, tuple(a + vec(0, 0, .055)), tuple(b + vec(0, 0, .055)), .008, .10, toe, "box", bone=bone)


def ladder(M, x, f, z0, z1, w=.42, mat="steel", rung=.30, r=.020, cage=False, out=1, bone=RT, yaw=0):
    """Straight ladder; cage: hoops round the climber."""
    X, F, Z = turn(yaw)
    o = vec(x, f, 0)
    q = lambda a, b, z: tuple(o + vec(X[0] * a + F[0] * b, -(X[1] * a + F[1] * b), z))
    for s in (1, -1):
        run(M, [q(s * w / 2, 0, z0), q(s * w / 2, 0, z1)], r, mat, 8, 0, bone)
    n = int((z1 - z0) / rung)
    for i in range(n):
        z = z0 + (i + .7) * rung
        run(M, [q(-w / 2, 0, z), q(w / 2, 0, z)], r * .72, mat, 6, 0, bone, ends=(False, False))
    if cage:
        hoops = np.arange(z0 + 2.2, z1, .9)
        arc = [(math.cos(a) * .36, out * (math.sin(a) * .62 + .02)) for a in np.linspace(math.pi * 1.08, -math.pi * .08, 13)]
        for z in hoops:
            run(M, [q(a, b, z) for a, b in arc], .012, mat, 6, 0, bone)
        for j in (2, 4, 6, 8, 10):
            run(M, [q(*arc[j], hoops[0]), q(*arc[j], hoops[-1])], .010, mat, 6, 0, bone)


def flood(M, S, p, aim, r=.16, mat="gun", glow="white", bone=RT, yoke=True, seg=20, mirror=False):
    """Work light: finned bell, glass, yoke."""
    ax = unit(aim)
    turnpart(M, [(0, -.95 * r), (.42 * r, -.95 * r), (.50 * r, -.88 * r), (.50 * r, -.55 * r), (.86 * r, -.22 * r), (1.0 * r, .10 * r), (1.0 * r, .30 * r), (.90 * r, .32 * r), (.86 * r, .16 * r)], p, ax, mat, seg, bone, mirror, caps=(False, False))
    turnpart(M, [(.88 * r, .15 * r), (.60 * r, .21 * r), (0, .24 * r)], p, ax, glow, seg, bone, mirror, wear=False, caps=(False, False))
    for k in range(3):
        turnpart(M, [(.50 * r, (-.84 + .11 * k) * r), (.64 * r, (-.83 + .11 * k) * r), (.64 * r, (-.79 + .11 * k) * r), (.50 * r, (-.78 + .11 * k) * r)], p, ax, mat, seg, bone, mirror, caps=(False, False))
    if yoke:
        x = unit(np.cross(ax, Z_ if abs(ax @ Z_) < .95 else MUZZLE))
        q = np.cross(x, ax)
        c = g3(*p)
        back = lambda s, u, v: c + x * s * u * r * K + q * v * r * K
        P = [back(-1, 1.08, 0), back(-1, 1.12, -.9), back(-1, .7, -1.35), back(1, .7, -1.35), back(1, 1.12, -.9), back(1, 1.08, 0)]
        grid_tube(M, rings_along(P, lambda i: [(.05 * r * K, .16 * r * K), (-.05 * r * K, .16 * r * K), (-.05 * r * K, -.16 * r * K), (.05 * r * K, -.16 * r * K)]), "steel", bone, mirror=mirror)


# ------------------------------------------------------------ broken things ---
def _hash(ix, iy, iz, s):
    h = np.sin(ix * 127.1 + iy * 311.7 + iz * 74.7 + s * 53.3) * 43758.5453
    return h - np.floor(h)


def vnoise(P, s=0):
    """Smooth value noise, -1 .. 1, for arrays of points."""
    i = np.floor(P)
    f = P - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * _hash(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz, s)
    return out * 2 - 1


def fbm(P, octaves=4, s=0, gain=.5):
    a, out, t = 1.0, 0, 0
    for k in range(octaves):
        out, t = out + a * vnoise(P * 2 ** k + k * 17.3, s + k), t + a
        a *= gain
    return out / t


def chunk(M, p, size, mat, seed=1, cuts=3, planes=9, rough=.10, yaw=0, pitch=0, roll=0, bone=RT, sharp=.62):
    """Rock or lump: a rounded cube with flat faces knocked off it. size: across, deep, high in real metres; all quads."""
    g = np.random.default_rng(seed)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    V = np.array([v.co[:] for v in bm.verts])
    V = V / np.linalg.norm(V, axis=1)[:, None] * (1 + .30 * (np.max(np.abs(V), axis=1)[:, None] - 1 + np.linalg.norm(V, axis=1)[:, None] - 1).clip(0, .6))
    D = g.normal(size=(planes, 3))
    D /= np.linalg.norm(D, axis=1)[:, None]
    for d, h in zip(D, g.uniform(sharp, sharp + .26, planes)):
        q = V @ d - h
        V = V - np.where(q > 0, q, 0)[:, None] * d
    V = V * (1 + rough * fbm(V * 1.9 + seed * 3.1, 3, seed)[:, None])
    V = V / np.abs(V).max(0) * .5
    X, F, Z = turn(yaw, pitch, roll)
    o = g3(*p)
    for v, q in zip(bm.verts, V):
        v.co = Vector(o + X * q[0] * size[0] * K + F * q[1] * size[1] * K + Z * q[2] * size[2] * K)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm_part(M, bm, mat, bone)


def brokenpiece(M, p, size, mat, g, yaw=0, pitch=0, roll=0, bone=RT, n=9):
    """Angular lump, the way concrete, brick and rock break: flat faces, crisp edges a little crushed."""
    V = g.uniform(-1, 1, (n, 3))
    V = V / (np.abs(V).max(1)[:, None] ** .75 + 1e-6)
    V = (V - V.mean(0))
    V = V / np.abs(V).max(0) * .5
    X, F, Z = turn(yaw, pitch, roll)
    o = g3(*p)
    bm = bmesh.new()
    vs = [bm.verts.new(Vector(o + (X * a * size[0] + F * b * size[1] + Z * c * size[2]) * K)) for a, b, c in V]
    bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=rad(9), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _cut_edges(M, bm, mat, bone, min(size) * .045 * K, 1, False, 14)


def shape2d(g, n, w, h, jag=.18):
    """Broken outline about w x h, anticlockwise."""
    a = np.sort(g.uniform(0, 2 * math.pi, n) * .35 + np.linspace(0, 2 * math.pi, n, endpoint=False) * 1.0)
    r = 1 + g.uniform(-jag, jag, n)
    sq = np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))) ** -.8
    return [(float(math.cos(q) * k * s * w / 2), float(math.sin(q) * k * s * h / 2)) for q, k, s in zip(a, r, sq)]


def slabpiece(M, p, w, l, t, mat, seed=1, yaw=0, pitch=0, roll=0, n=9, bone=RT, rebar=0, bar="rusty"):
    """Broken plate of concrete, stone or plaster, with bent bars sticking out of its edges."""
    g = np.random.default_rng(seed)
    X, F, Z = turn(yaw, pitch, roll)
    o = g3(*p)
    P = shape2d(g, n, w, l)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(o + X * a * K + F * b * K - Z * t / 2 * K) for a, b in P])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=Z * t * K)
    for v in top:
        v.co += Vector((X * g.uniform(-.25, .25) + F * g.uniform(-.25, .25)) * t * K)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _cut_edges(M, bm, mat, bone, t * .10 * K, 1, False, 20)
    for i in range(rebar):
        a, b = P[int(g.integers(0, n))]
        d = unit(X * a + F * b)
        q = o + (X * a + F * b) * .82 * K
        L = g.uniform(.25, .75)
        e = q + d * L * K
        Q = [q, q + d * L * .45 * K, e + (Z * g.uniform(-.35, .5) + np.cross(d, Z) * g.uniform(-.4, .4)) * L * .7 * K]
        grid_tube(M, rings_along(fillet(Q, .12 * K), lambda i: [(math.cos(k) * .009 * K, math.sin(k) * .009 * K) for k in np.linspace(0, 2 * math.pi, 6, endpoint=False)]), bar, bone)


def bigslab(M, p, w, l, t, seed=1, yaw=0, pitch=0, roll=0, n=9, bone=RT, rebar=0, mat="concrete", bar="rusty", sag=.03):
    """Large piece of a concrete floor: torn edges full of gravel, spalled faces, a slight sag and its steel mesh sticking out."""
    g = np.random.default_rng(seed)
    X, F, Z = turn(yaw, pitch, roll)
    o = g3(*p)
    P = np.array(shape2d(g, n, w, l))
    A = np.concatenate([P, P[:1]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))])
    m = max(30, int(d[-1] / .058))
    at_ = np.linspace(0, d[-1], m, endpoint=False)
    Q = np.stack([np.interp(at_, d, A[:, i]) for i in (0, 1)], 1)
    T = np.roll(Q, -1, 0) - np.roll(Q, 1, 0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N_ = np.stack([T[:, 1], -T[:, 0]], 1)                                      # outwards (the outline runs anticlockwise)
    ns = lambda x, y, z, f, k: vnoise(np.stack([x * f, y * f, np.broadcast_to(z, x.shape) * f + seed * 3.7], -1), k)
    Q = Q + N_ * (.030 * ns(Q[:, 0], Q[:, 1], 0.0, 9, 1) + .016 * ns(Q[:, 0], Q[:, 1], 0.0, 23, 2))[:, None]
    c = Q.mean(0)
    Q = Q[np.argsort(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0]))]              # never folds back over itself
    for _ in range(2):
        Q = .7 * Q + .15 * (np.roll(Q, 1, 0) + np.roll(Q, -1, 0))
    N_ = (Q - c) / np.linalg.norm(Q - c, axis=1, keepdims=True)                # every ring moves along the same spokes: nothing can cross
    rows, wear = [], []
    ks = (0, .14, .34, .56, .78, .90, 1)
    side_ = []
    for k in ks:
        z = np.full(m, -t / 2 + t * k)
        off = -.016 * (k in (0, 1)) + (.020 * ns(Q[:, 0], Q[:, 1], z, 13, 7) + .013 * ns(Q[:, 0], Q[:, 1], z, 31, 8) - .10 * t * (k - .5) * (1 if seed % 2 else -1))
        q = Q + N_ * off[:, None]
        side_.append(np.stack([q[:, 0], q[:, 1], z - .006 * (k in (0, 1)) * np.sign(k - .5) * (1 + ns(Q[:, 0], Q[:, 1], z, 19, 9))], 1))

    def face_(s, up):
        q = c + (side_[-1 if up > 0 else 0][:, :2] - c) * s
        k = ns(q[:, 0], q[:, 1], up * 5.0, 3.1, 4) + .35 * ns(q[:, 0], q[:, 1], up * 5.0, 11, 5)
        gone = smooth(.20, .34, k)
        z = up * (t / 2 + .004 * ns(q[:, 0], q[:, 1], up, 6, 6) - .017 * gone)
        rows.append(np.stack([q[:, 0], q[:, 1], z], 1))
        wear.append(np.maximum(gone, 1.0 if s > .995 else 0))
    inner = (.12, .34, .55, .74, .89)
    for s in inner + (.965,):
        face_(s, -1)
    rows += side_
    wear += [np.ones(m)] * len(ks)
    for s in (.965,) + inner[::-1]:
        face_(s, 1)
    R = np.concatenate(rows + [np.array([[c[0], c[1], -t / 2], [c[0], c[1], t / 2]])])
    R[:, 2] -= sag * (R[:, 0] / (w / 2)) ** 2
    V = o + (R[:, :1] * X + R[:, 1:2] * F + R[:, 2:] * Z) * K
    W = np.concatenate(wear + [np.zeros(2)])
    B, f, uv = len(rows), [], []
    arc = np.append(at_, d[-1]) * K
    for j in range(B - 1):
        side = len(inner) < j < B - len(inner) - 2
        for i in range(m):
            b = (i + 1) % m
            q = [j * m + i, j * m + b, (j + 1) * m + b, (j + 1) * m + i]
            f.append(q)
            uv.append([(arc[i], R[q[0], 2] * K), (arc[i + 1], R[q[1], 2] * K), (arc[i + 1], R[q[2], 2] * K), (arc[i], R[q[3], 2] * K)] if side else [(R[v, 0] * K, R[v, 1] * K) for v in q])
    for i in range(m):
        b = (i + 1) % m
        for q in ([b, i, B * m], [(B - 1) * m + i, (B - 1) * m + b, B * m + 1]):
            f.append(q)
            uv.append([(R[v, 0] * K, R[v, 1] * K) for v in q])
    if np.dot(np.cross(X, F), Z) < 0:
        f, uv = [q[::-1] for q in f], [q[::-1] for q in uv]
    M.add(V, f, uv, mat, bone, wear=W)
    for i in range(rebar):                                                     # the mesh: bars side by side, torn off at different lengths
        s = 1 if i % 2 else -1
        b = (-.36 + .72 * (i // 2 + g.uniform(.3, .7)) / max(1, (rebar + 1) // 2)) * l
        e = Q[np.argmin(np.abs(Q[:, 1] - b) + 9 * (Q[:, 0] * s < .1 * w))]
        L = g.uniform(.16, .62)
        pt = lambda a, bb, z: o + (X * a + F * bb + Z * (z - sag * (min(abs(a), w / 2) / (w / 2)) ** 2)) * K
        q = [pt(e[0] - s * .10, e[1], 0), pt(e[0] + s * L * .45, e[1] + g.uniform(-.02, .02), g.uniform(-.02, .02)), pt(e[0] + s * L * g.uniform(.6, .95), e[1] + g.uniform(-.3, .3) * L, g.uniform(-.55, .45) * L)]
        grid_tube(M, rings_along(fillet(q, .10 * K), lambda i: [(math.cos(k) * .009 * K, math.sin(k) * .009 * K) for k in np.linspace(0, 2 * math.pi, 6, endpoint=False)]), bar, bone)


def scatter(M, n, where, sizes, mats, seed=1, flat=.55, planes=8, cuts=2, bone=RT):
    """Loose pieces. where(g) -> (x, f, z); sizes (small, big)."""
    g = np.random.default_rng(seed)
    for i in range(n):
        s = sizes[0] + (sizes[1] - sizes[0]) * g.uniform(0, 1) ** 2.2
        big = s > sizes[0] + (sizes[1] - sizes[0]) * .25
        brokenpiece(M, where(g), (s * g.uniform(.8, 1.35), s * g.uniform(.7, 1.2), s * g.uniform(flat * .7, flat * 1.3)), mats[int(g.integers(0, len(mats)))], g, g.uniform(0, 360), g.uniform(-25, 25), g.uniform(-25, 25), bone, int(g.integers(11, 15)) if big else 8)


def bricks_loose(M, n, where, seed=1, mat="brick", size=(.215, .102, .065), bone=RT):
    g = np.random.default_rng(seed)
    for i in range(n):
        k = 1 if g.uniform() < .6 else g.uniform(.35, .7)
        x, f, z = where(g)
        cube(M, x, f, z, size[0] * k, size[1], size[2], mat, .006, 1, g.uniform(0, 360), g.uniform(-30, 30), g.uniform(-30, 30), bone)


def field(M, x0, x1, f0, f1, height, mat, nx=24, nf=24, bone=RT, base=None, edge=None, cut=None):
    """Ground: height(x, f) in real metres on a grid; base: how far down the sides go; edge(u, v) -> (x, f) bends the outline."""
    V, F, uv = [], [], []
    xs, fs = np.linspace(0, 1, nx + 1), np.linspace(0, 1, nf + 1)
    for v in fs:
        for u in xs:
            x, f = edge(u, v) if edge else (x0 + (x1 - x0) * u, f0 + (f1 - f0) * v)
            V.append(g3(x, f, height(x, f)))
    W = nx + 1
    quad = lambda i, j: [j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i]
    for j in range(nf):
        for i in range(nx):
            q = quad(i, j)[::-1]                                              # front is -Y: turn it over so that it faces up
            if cut is not None and max(V[k][2] for k in q) <= cut * K:        # nothing lies here
                continue
            F.append(q)
            uv.append([(V[k][0], V[k][1]) for k in q])
    if base is not None:
        loop = [i for i in range(W)] + [j * W + nx for j in range(1, nf + 1)] + [nf * W + i for i in range(nx - 1, -1, -1)] + [j * W for j in range(nf - 1, 0, -1)]
        b0, d = len(V), 0.0
        for k in loop:
            V.append(np.array([V[k][0], V[k][1], base * K]))
        for a in range(len(loop)):
            b = (a + 1) % len(loop)
            q = [loop[b], loop[a], b0 + a, b0 + b]
            q = q[::-1]
            L = float(np.linalg.norm(V[loop[a]] - V[loop[b]]))
            F.append(q)
            uv.append([(d + (L if k in (loop[b], b0 + b) else 0), V[k][2]) for k in q])
            d += L
    M.add(V, F, uv, mat, bone)


# ----------------------------------------------------------------- pictures ---
def skin(size=.70, **k):
    """Riveted metal panelling (the shipyard's plating, sized in real metres)."""
    k = {**dict(tone=.6, hatch=.15, vent=.05, rivets=.5, wear=1, notes=.05), **k}
    w = [(t[0], t[1], t[2], t[3] * K, *t[4:]) for t in k.pop("words", ())]
    s = [(x, y, r * K) for x, y, r in k.pop("soot", ())]
    return lambda d: plating(size * K, words=w, soot=s, **k)(d)


def plain(tone=None, edge=0.0, dents=0, runs=0, scuffs=0, extra=None):
    """One sheet of anything, with wear."""
    def art(d):
        d.m["tone"] = np.full_like(d.x, d.rng.uniform(.25, .75) if tone is None else tone)
        if edge:
            d.groove(np.abs(d.rim - edge * K), .004 * K, .0010, .5)
        if extra:
            extra(d)
        if dents:
            d.dents(dents, (.02 * K, .06 * K), .004 * K)
        if runs:
            d.drips(runs, .02 * K)
        if scuffs:
            d.scuffs(scuffs, (.08 * K, .30 * K))
    return art


def tread(d, sd=None, p=.062, v=.0016):
    """Anti-slip lozenges, each row leaning the other way."""
    q = p * K
    i, j = np.floor(d.x / q), np.floor(d.y / q)
    x, y = d.x - (i + .5) * q, d.y - (j + .5) * q
    s = np.where((i + j) % 2 == 0, 1, -1)
    a, b = (x + s * y) * .7071, (y - s * x) * .7071
    e = np.hypot(a / .40, b / .115) - q
    e = np.where(d.rim > .02 * K, e * .115, 1)
    if sd is not None:
        e = np.maximum(e, sd)
    d.raise_(e, v, .0012)
    wornk = np.clip(.5 + .9 * np.sin(d.x / K * 1.7 + 1) * np.sin(d.y / K * 2.1 + .4), 0, 1)
    d.m["trim"] = np.maximum(d.m.get("trim", 0), (d.cov(e + .0006, .0008) * wornk * .85).astype(np.float32))


def hazard(d, sd, pitch=.22, rot=45):
    """Yellow and black."""
    d.paint("accent", sd, 1.0, .0012)
    return d.stripes(sd, pitch * K, "rubber", rot)


def brickwork(d, w=.225, h=.075, joint=.010, missing=0, soot=0):
    """Running bond, every brick its own colour, mortar raked back."""
    w, h, joint = w * K, h * K, joint * K
    j = np.floor((d.y + d.t / 2) / h)
    x = d.x + np.where(j % 2 == 0, 0, w / 2)
    i = np.floor(x / w)
    a, b = np.abs(x - (i + .5) * w) - w / 2, np.abs((d.y + d.t / 2) - (j + .5) * h) - h / 2
    e = np.maximum(a, b) + joint / 2
    s0 = float(d.rng.uniform(0, 50))
    r = _hash(i, j, 0, s0)
    d.m["tone"] = r.astype(np.float32)
    d.h += (.0030 * (d.cov(e, .0020) - 1) + .0009 * (_hash(i, j, 1, s0) - .5) * d.cov(e, .001)).astype(np.float32)
    d.m["thread"] = (1 - d.cov(e, .0016)).astype(np.float32)
    if missing:
        gone = (_hash(i, j, 2, s0) < missing) & (e < 0)
        d.h -= (.008 * gone).astype(np.float32)
        d._mask("cut", .75 * gone)


def tilework(d, w=.15, h=.15, joint=.006, cracked=.03, lost=.0, bond=False):
    """Glazed wall tiles."""
    w, h, joint = w * K, h * K, joint * K
    j = np.floor((d.y + d.t / 2) / h)
    x = d.x + d.w / 2 + (np.where(j % 2 == 0, 0, w / 2) if bond else 0)
    i = np.floor(x / w)
    a, b = np.abs(x - (i + .5) * w) - w / 2, np.abs((d.y + d.t / 2) - (j + .5) * h) - h / 2
    e = np.maximum(a, b) + joint / 2
    s0 = float(d.rng.uniform(0, 50))
    d.m["tone"] = _hash(i, j, 0, s0).astype(np.float32)
    d.h += (.0012 * (d.cov(e, .0012) - 1)).astype(np.float32)
    d.m["thread"] = (1 - d.cov(e, .0009)).astype(np.float32)
    n = int(d.w * d.t / (w * h))
    g = d.rng
    for _ in range(int(n * cracked)):
        cx, cy = (g.integers(0, max(1, int(d.w / w))) + .5) * w - d.w / 2, (g.integers(0, max(1, int(d.t / h))) + .5) * h - d.t / 2
        q = g.uniform(0, 6.28)
        inside = d.box(cx, cy, w - joint, h - joint)
        for k in range(int(g.integers(2, 4))):
            z = q + k * 2.2
            pt = [(cx, cy), (cx + math.cos(z) * w * .3 + g.uniform(-.1, .1) * w, cy + math.sin(z) * h * .3), (cx + math.cos(z) * w, cy + math.sin(z) * h)]
            d.groove(np.maximum(d.path(pt), inside), .0011, .0010, .8)
    if lost:
        gone = (_hash(i, j, 3, s0) < lost) & (e < 0)
        d.h -= (.004 * gone).astype(np.float32)
        d.m["rubber"] = np.maximum(d.m.get("rubber", 0), gone.astype(np.float32))


def corrug(d, pitch=.076, depth=.018, upright=True):
    """Rolled ribs."""
    q = (d.x if upright else d.y) / (pitch * K)
    d.h += (depth * K * .5 * np.sin(2 * math.pi * q)).astype(np.float32)
    d.m["trim"] = np.maximum(d.m.get("trim", 0), (np.clip((np.sin(2 * math.pi * q) - .93) / .05, 0, 1) * .35 * (d.rim > .003)).astype(np.float32))


def boxrib(d, pitch=.28, depth=.036, upright=True, duty=.5):
    """Folded ribs with flat tops, like the side of a shipping container."""
    q = ((d.x if upright else d.y) / (pitch * K)) % 1.0
    s = np.clip((np.abs(q - .5) - duty / 2) / .10, 0, 1)
    d.h += (depth * K * (.5 - s)).astype(np.float32)


def shutter(d, joints=(), ties=(1.2, .6), cracks=0, chips=0, **k):
    """Cast concrete: board joints, tie holes, cracks, broken edges."""
    g = d.rng.uniform
    d.m["tone"] = np.full_like(d.x, g(.3, .7))
    for ax, v in joints:
        d.groove(np.abs((d.x if ax == "x" else d.y) - v * K), .008 * K, .0016, .5)
    if ties:
        for x in np.arange(-d.w / K / 2 + ties[0] / 2, d.w / K / 2, ties[0]):
            for y in np.arange(-d.t / K / 2 + ties[1] / 2, d.t / K / 2, ties[1]):
                d.sink(d.disc(x * K, y * K, .016 * K), .0060, .0012)
                d.paint("cut", d.disc(x * K, y * K, .013 * K), .7)
    fissures(d, cracks)
    for _ in range(chips):
        x, y = g(-.5, .5) * d.w, g(-.5, .5) * d.t
        r = g(.03, .14) * K
        q = blotch(d, x, y, r)
        d.sink(q, g(.004, .010) * K * 2, r * .3)
        d.paint("thread", q, 1.0, .004)


def blotch(d, x, y, r, rough=1.0):
    """A ragged round patch (signed distance)."""
    a, g = np.arctan2(d.y - y, d.x - x), d.rng.uniform
    return d.disc(x, y, r) + rough * r * sum(k * np.sin(a * f + g(0, 6.28)) for f, k in ((2, .22), (3, .15), (5, .08), (9, .05), (16, .035)))


def fissures(d, n, w=.004, length=(.4, 1.4), name="cut"):
    """Wandering cracks."""
    g = d.rng.uniform
    for _ in range(n):
        p, a, L = np.array([g(-.5, .5) * d.w, g(-.5, .5) * d.t]), g(0, 6.28), g(*length) * K
        pts = [p.copy()]
        for i in range(12):
            a += g(-.7, .7)
            p = p + L / 12 * np.array([math.cos(a), math.sin(a)])
            pts.append(p.copy())
        q, arc = _seg_dist(d.x, d.y, [tuple(t) for t in pts])
        k = np.clip(1 - arc / L, .1, 1) ** .6
        d.h -= (.0035 * np.exp(-(q / (w * K * k)) ** 2)).astype(np.float32)
        d._mask(name, .9 * np.exp(-(q / (w * .6 * K * k)) ** 2))


def sign(d, words, kind="decal", border=None, back=None):
    """Lettering in real metres: [(text, x, y, height), ...]; back: paint for the whole plate, border: paint for a line round it."""
    if back:
        d.paint(back, -np.ones_like(d.x), 1.0)
    if border:
        d.paint(border, np.abs(d.rim - .025 * K) - .006 * K, 1.0)
    for t, x, y, h, *r in words:
        d.text(t, x * K, y * K, h * K, r[0] if r else 0, r[1] if len(r) > 1 else kind, .17)


def warn(d, x, y, r, kind="accent"):
    """Warning triangle."""
    q = np.maximum(-(d.y - y * K) - r * K * .5, (np.abs(d.x - x * K) * .866 + (d.y - y * K) * .5) - r * K * .5)
    if kind:                                                                  # None: the sign itself is the yellow
        d.paint(kind, q, 1.0)
    d.clear("rubber", q)
    d.paint("rubber", np.abs(q + r * K * .10) - r * K * .055, 1.0)
    d.paint("rubber", d.box(x * K, (y + r * .10) * K, r * K * .16, r * K * .50), 1.0)
    d.paint("rubber", d.disc(x * K, (y - r * .28) * K, r * K * .10), 1.0)


def patch(d, x, y, w, h, rot=0, tone=.9, bolts=True, heat=.02, rust=True, bare=False):
    """Repair plate welded over a hole: another sheet of steel, another shade, hand-laid bead."""
    x, y, w, h = x * K * d.side, y * K, w * K, h * K
    q = d.box(x, y, w, h, rot * d.side, .010 * K)
    d.raise_(q, .0022, .0010)
    for n in ("cut", "accent", "decal", "rubber"):
        d.clear(n, q)
    t = d.m.get("tone", np.full_like(d.x, .5))
    k = d.cov(q, .001)
    d.m["tone"] = (t * (1 - k) + tone * k).astype(np.float32)
    if bare:
        d.paint("trim", q + .004 * K, .95)
    c, s = math.cos(rad(rot * d.side)), math.sin(rad(rot * d.side))
    P = [(x + a * w / 2 * c - b * h / 2 * s, y + a * w / 2 * s + b * h / 2 * c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    for a, b in zip(P, P[1:]):
        d.weld([a, b], .0085 * K if K > .3 else .0026, heat * K)
    if bolts:
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            u, v = a * (w / 2 - .035 * K), b * (h / 2 - .035 * K)
            d.bolt(x + u * c - v * s, y + u * s + v * c, .011 * K)
    if rust:
        g = d.rng.uniform
        d.runs([(x + g(-.5, .5) * w, y - h / 2) for _ in range(4)], (.08 * K, .35 * K), .012 * K, .8)


def noise2(d, scale, octaves=5, gain=.55, stretch=1.0):
    """Fractal noise over a plate, about -1 .. 1; scale: size of its blobs in metres."""
    s = float(d.rng.uniform(0, 90))
    step = 1 if d.x.size < 90000 else 2
    P = np.stack([d.x[::step, ::step] / (scale * K) + s, d.y[::step, ::step] / (scale * stretch * K) - s, np.full_like(d.x[::step, ::step], s)], -1)
    n = fbm(P, octaves, 1, gain).astype(np.float32)
    return np.repeat(np.repeat(n, step, 0), step, 1)[:d.x.shape[0], :d.x.shape[1]] if step > 1 else n


def flake(d, amount=.5, scale=.5, rust="run", v=1.0, streaks=8):
    """Paint that let go in ragged sheets, rust underneath and rusty water below. amount: 0 none .. 1 most of it."""
    n = noise2(d, scale) + .35 * noise2(d, scale * .22, 4)
    cut = 1.02 - 1.0 * amount
    q = (cut - n) * scale * .30 * K
    d.paint(rust, q, v, .008 * K)
    d.sink(q, .0014, .0011)
    d.raise_(np.abs(q) - .0030 * K, .0008, .0010)
    for k in ("decal", "accent"):
        d.clear(k, q)
    low = np.argwhere((q < 0) & (np.roll(q, 1, 0) >= 0))
    if len(low) and streaks:
        pick = low[d.rng.integers(0, len(low), streaks)]
        d.runs([(float(d.x[i, j]), float(d.y[i, j])) for i, j in pick], (.15 * K, .9 * K), .022 * K, .9)


def readout(d, title="", rows=6, bars=True, kind="glow", frame=.02, seed=0):
    """A page of information on a screen or hologram: title bar, lists, a graph, a map ring."""
    g = np.random.default_rng(seed + 3).uniform
    W, H = d.w, d.t
    d.paint(kind, np.abs(d.rim - frame * K) - .0022 * K, .9, .0004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.paint(kind, d.box(sx * (W / 2 - frame * K * 2), sy * (H / 2 - frame * K), frame * K * 1.6, frame * K * .32), 1.0, .0004)
    if title:
        d.text(title, 0, H * .39, H * .085, 0, "decal", .15)
        d.paint(kind, d.box(0, H * .32, W * .86, H * .008), .9, .0004)
    for i in range(rows):
        y = H * (.24 - .60 * i / rows)
        w = g(.16, .30)
        d.paint(kind, d.box(-W * .40 + W * w / 2, y, W * w, H * .024), g(.45, .85), .0004)
        d.paint(kind, d.box(-W * .06, y, W * .05 * g(.6, 1.4), H * .024), g(.4, .7), .0004)
    if bars:
        for i in range(9):
            h = g(.06, .30)
            d.paint("accent" if i in (3, 6) else kind, d.box(W * (.10 + .038 * i), -H * .38 + H * h / 2, W * .022, H * h), .8, .0004)
        r = min(W, H) * .16
        for k, v in ((1, .9), (.66, .5), (.33, .5)):
            d.paint(kind, np.abs(d.disc(W * .27, H * .10, r * k)) - .0016 * K, v, .0004)
        a = np.arctan2(d.y - H * .10, d.x - W * .27)
        d.paint("accent", np.maximum(np.abs(d.disc(W * .27, H * .10, r * .83)) - r * .07, np.where((a > .3) & (a < 1.7), -1, 1)), 1.0, .0004)


def grille(M, x, f, z, w, h, n, mat="steel", look="front", frame=.035, depth=.05, tilt=-35, bone=RT):
    """Louvred vent: a frame and slanted blades with darkness behind."""
    s = 1 if look == "front" else -1
    cube(M, x, f + s * .004, z, w, .008, h, "dark", .001, bone=bone)
    for a, b, c, e in ((0, h / 2 - frame / 2, w, frame), (0, -h / 2 + frame / 2, w, frame), (w / 2 - frame / 2, 0, frame, h - 2 * frame), (-w / 2 + frame / 2, 0, frame, h - 2 * frame)):
        cube(M, x + a, f + s * depth / 2, z + b, c, depth, e, mat, .005, bone=bone)
    for i in range(n):
        cube(M, x, f + s * depth * .42, z - h / 2 + frame + (h - 2 * frame) * (i + .5) / n, w - 2 * frame, depth * .9, .006, mat, .0015, pitch=s * tilt, bone=bone)


def tray(M, a, b, w=.22, cables=5, seed=1, mat="steel", up=Z_, bone=RT, droop=.010):
    """Cable tray with a bundle lying in it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    beam(M, tuple(a), tuple(b), w, .06, mat, "C", .006, up=np.cross(unit(at(*(b - a))), up), bone=bone)
    g = np.random.default_rng(seed)
    side = unit(np.cross(b - a, vec(0, 0, 1)))
    for i in range(cables):
        o = side * w * ((i + .5) / cables - .5) * .82
        r = g.uniform(.45, .5) * w / cables * .82
        ph = g.uniform(0, 6.28)
        run(M, [tuple(a + (b - a) * k + o + vec(0, 0, r * .6 + droop * math.sin(k * 17 + ph)) + side * .006 * math.sin(k * 11 + ph)) for k in np.linspace(0, 1, 9)], r, ("hose", "hose", "red_", "blue", "hose")[i % 5], 7, 0, bone)


CRADLE = dict(paint=((.500, .498, .470), (.395, .398, .380)), aged=(.62, .59, .52), second=((.150, .185, .205), (.105, .135, .152)), accent=((.640, .390, .030), (.520, .300, .022)), mark=(.060, .075, .090), mark2=(.62, .60, .54),
              glow=(1.0, .56, .17), wear=.012, grime=.95, dust=.12, streak=(.42, (.20, .125, .07)), dusty=.18)
CRADLE_PAINT = {"red_": ((.440, .040, .024), (.330, .026, .018)), "yellow_": ((.620, .370, .025), (.500, .285, .020))}


def weep(d, name, spots, length=(.4, 2.0), width=(.02, .09), v=.8):
    """Long tapering water marks that start at the given places (sheet units / K = real metres)."""
    g = d.rng.uniform
    wob = noise2(d, .35, 3, stretch=.25) * .05 * K
    for x, y in spots:
        L, w = g(*length) * K, g(*width) * K
        t = (y * K - d.y) / L
        q = np.maximum(np.abs(d.x - x * K + wob) - w * np.clip(1.05 - t, 0, 1) ** .7 * np.clip(.25 + t * L / (.10 * K), .25, 1), -t * L)
        d.paint(name, np.where(t < 1.05, q, 1.0), v * g(.6, 1.0), w * .55)


def chain(M, pts, link=.085, wire=.0095, mat="rusty", bone=RT, seg=5):
    """Links along a path (real metres), every second one turned on its side."""
    P = np.array([p for p in pts], float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(2, int(L[-1] / (link * .72)))
    for i in range(n):
        s = L[-1] * (i + .5) / n
        c = np.array([np.interp(s, L, P[:, k]) for k in range(3)])
        e = np.array([np.interp(min(s + .02, L[-1]), L, P[:, k]) - np.interp(max(s - .02, 0), L, P[:, k]) for k in range(3)])
        e /= np.linalg.norm(e) + 1e-9
        a = np.cross(e, (0, 1, 0) if abs(e[1]) < .8 else (1, 0, 0))
        a /= np.linalg.norm(a)
        b = np.cross(e, a)
        a = a * math.cos(.35) + b * math.sin(.35) if i % 2 else b * math.cos(.35) - a * math.sin(.35)
        h, w = link / 2, link * .30
        run(M, [tuple(c + e * u * h + a * k * w) for u, k in ((-.55, -1), (.55, -1), (.95, -.55), (.95, .55), (.55, 1), (-.55, 1), (-.95, .55), (-.95, -.55), (-.55, -1))], wire, mat, seg, ends=(False, False), bone=bone)


def kelp(M, p, L, w, seed=0, out=(0, 1, 0), mat="leaf", bone=RT):
    """One strap of seaweed hanging from p."""
    g = np.random.default_rng(seed)
    a, o = g.uniform(0, 6.28, 3), np.array(out, float)
    side = np.cross(o, (0, 0, 1))
    R = []
    for i in range(9):
        t = i / 8
        c = np.array(p) + np.array((0, 0, -L * t)) + side * .05 * L * math.sin(t * 5 + a[0]) + o * (.012 + .05 * L * t * (1 - t) + .010 * math.sin(t * 9 + a[1]))
        k = w * (.35 + .65 * math.sin(math.pi * min(1, .12 + t * .95)) ** .8) * (1 + .22 * math.sin(t * 17 + a[2]))
        tw = .5 * math.sin(t * 6 + a[1])
        u = side * math.cos(tw) + o * math.sin(tw)
        n = o * math.cos(tw) - side * math.sin(tw)
        R.append([g3(*(c + u * k / 2)), g3(*(c + n * .004)), g3(*(c - u * k / 2)), g3(*(c - n * .003))])
    grid_tube(M, R, mat, bone)


class Hung:
    """A door leaf: o hinge foot, W along the leaf, N outward; q(w, n, z) gives real places after swinging it open by deg."""

    def __init__(self, o, W, N, deg):
        a = rad(deg)
        self.o, self.W, self.N = np.array(o, float), W * math.cos(a) + N * math.sin(a), N * math.cos(a) - W * math.sin(a)

    def q(self, w, n, z):
        v = self.W * w + self.N * n
        return self.o[0] + v[0], self.o[1] - v[1], self.o[2] + z

    def bar(self, M, w, n, z, l, d, h, mat, bev=.004, bone=RT, seg=1):
        box(M, (g3(*self.q(w, n, z)), self.W, self.N, Z_), (l * K, d * K, h * K), mat, bone, bev * K, seg)

    def flat(self, M, S, w, n, z, l, h, role, art, th=.01, bone=RT, back=False, **k):
        s = -1 if back else 1
        face(M, S, g3(*self.q(w, n, z)), np.cross(Z_, self.N * s), Z_, l * K, h * K, role, art, th * K, 0, 0, bone, .003 * K, .3 * K, .01 * K, False, k.get("seed"))


# ----------------------------------------------------------------- clutter ---
def place(p, yaw=0, pitch=0, roll=0):
    """A local frame: q(a, b, c) turns 'right, front, up' of a thing standing at p into place coordinates."""
    X, F, Z = turn(yaw, pitch, roll)
    p = np.asarray(p, float)
    f = lambda a, b, c: tuple(p + vec((X * a + F * b + Z * c)[0], -(X * a + F * b + Z * c)[1], (X * a + F * b + Z * c)[2]))
    f.X, f.F, f.Z = X, F, Z
    return f


def mug(M, p, mat="white_", r=.040, h=.092, yaw=0, tea="dark", bone=RT, roll=0):
    q = place(p, yaw, 0, roll)
    turnpart(M, [(0, .002), (r * .86, 0), (r * .95, .004), (r, .012), (r, h - .002), (r * .95, h), (r * .90, h - .003), (r * .89, .012), (0, .010)], p, q.Z, mat, 20, bone, caps=(False, False))
    if tea:
        turnpart(M, [(r * .895, h * .74), (0, h * .74)], p, q.Z, tea, 20, bone, wear=False, caps=(False, False))
    run(M, [q(r * .94, 0, h * .84), q(r * 1.62, 0, h * .80), q(r * 1.62, 0, h * .26), q(r * .94, 0, h * .20)], .0055, mat, 8, r * .5, bone)


def tablet(M, S, p, yaw=0, w=.25, l=.18, title="STOCK", pitch=0, seed=0, bone=RT, mat="dark", rows=5):
    """Flat computer: rubber-edged slab with a lit page, propped by pitch."""
    q = place(p, yaw, pitch)
    c = q(0, 0, .009)
    box(M, (g3(*c), q.X, q.F, q.Z), (w * K, l * K, .014 * K), mat, bone, .004 * K, 2)
    for a in (-1, 1):
        for b in (-1, 1):
            e = q(a * (w / 2 - .012), b * (l / 2 - .012), .009)
            box(M, (g3(*e), q.X, q.F, q.Z), (.036 * K, .036 * K, .020 * K), "hose", bone, .005 * K, 2)
    pan(M, S, *q(0, 0, .0150), w - .034, l - .034, "screen", lambda d: readout(d, title, rows, w > .2, frame=.006, seed=seed), .0025, "up", bev=.001, step=.2, yaw=yaw, tilt=-pitch, bone=bone)


def spanner(M, p, L=.24, yaw=0, mat="steel", bone=RT, th=.007):
    q = p if callable(p) else place(p, yaw)
    p = q(0, 0, 0)
    r = L * .085
    head = [(-L / 2 + r * 1.0, r * .95), (-L / 2 - r * .35, r * .80), (-L / 2 - r * .85, r * .42), (-L / 2 - r * .05, r * .36), (-L / 2 + r * .10, 0), (-L / 2 - r * .05, -r * .36), (-L / 2 - r * .85, -r * .42), (-L / 2 - r * .35, -r * .80), (-L / 2 + r * 1.0, -r * .95)]
    tail = [(L / 2 - r * .9, -r * .42), (L / 2 - r * .2, -r * .85), (L / 2 + r * .6, -r * .6), (L / 2 + r * .9, 0), (L / 2 + r * .6, r * .6), (L / 2 - r * .2, r * .85), (L / 2 - r * .9, r * .42)]
    pts = head + [(-L / 2 + r * 1.9, -r * .42)] + tail + [(-L / 2 + r * 1.9, r * .42)]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
        pts = pts[::-1]
    prism(M, pts, q.X, np.cross(q.Z, q.X), th, p, mat, .0012, 1, bone)
    drum(M, q(L / 2, 0, th * .5), q.Z, r * .42, th * .56, "dark", 6, .0004, bone)


def driver(M, p, L=.22, yaw=0, mat="red_", bone=RT, r=.014):
    q = p if callable(p) else place(p, yaw)
    o = q(-L / 2, 0, r)
    turnpart(M, [(0, 0), (r * .8, .001), (r, .006), (r * .92, L * .20), (r * 1.05, L * .30), (r * .70, L * .42), (r * .62, L * .45), (0, L * .45)], o, q.X, mat, 12, bone)
    turnpart(M, [(r * .24, L * .44), (r * .24, L * .94), (r * .34, L * .96), (r * .16, L)], o, q.X, "steel", 8, bone)


def hammer(M, p, L=.32, yaw=0, grip="hose", bone=RT, pitch=0):
    q = p if callable(p) else place(p, yaw, pitch)
    grid_tube(M, rings_along([g3(*q(-L / 2 + L * k, 0, .016)) for k in np.linspace(0, 1, 6)], lambda i: [((.010 + .003 * (i < 2)) * math.cos(a) * K, (.016 + .003 * (i < 2)) * math.sin(a) * K) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]), grip, bone)
    turnpart(M, [(0, -.062), (.014, -.060), (.016, -.050), (.016, -.034), (.011, -.028), (.015, -.016), (.015, .016), (.010, .024), (.013, .048), (.004, .078), (0, .078)], q(L / 2 - .006, 0, .016), np.cross(q.Z, q.X), "steel", 12, bone)


def book(M, p, w, l, h, yaw=0, mat="blue", bone=RT, roll=0, pitch=0):
    """w: spine to edge, l: along the spine, h: thickness."""
    q = place(p, yaw, pitch, roll)
    for z in (.0015, h - .0015):
        box(M, (g3(*q(0, 0, z)), q.X, q.F, q.Z), (w * K, l * K, .003 * K), mat, bone, .0006 * K, 1)
    box(M, (g3(*q(-w / 2 + .0015, 0, h / 2)), q.X, q.F, q.Z), (.003 * K, l * K, h * K), mat, bone, .0006 * K, 1)
    box(M, (g3(*q(-.002, 0, h / 2)), q.X, q.F, q.Z), ((w - .010) * K, (l - .008) * K, (h - .006) * K), "paper", bone, .0004 * K, 1)


def canister(M, p, r, h, mat, ax=None, bone=RT, seg=18, valve=True):
    ax = Z_ if ax is None else unit(ax)
    turnpart(M, [(0, .004), (r * .80, 0), (r, r * .22), (r, h * .30), (r * 1.04, h * .31), (r * 1.04, h * .35), (r, h * .36), (r, h - r * .5), (r * .82, h - r * .12), (r * .30, h), (r * .30, h + r * .16), (0, h + r * .16)], p, ax, mat, seg, bone)
    if valve:
        o = np.asarray(p, float) + vec(ax[0], -ax[1], ax[2]) * (h + r * .16)
        turnpart(M, [(r * .16, 0), (r * .16, r * .30), (r * .42, r * .32), (r * .42, r * .52), (0, r * .54)], tuple(o), ax, "steel", 10, bone)


def crate(M, S, p, w, l, h, yaw=0, mat="enamel", words=(), stripe=None, bone=RT, art=None, handles=True, trim="steel", seed=1):
    """Hard supply case: ribbed shell, lid line, steel corners, latches, side handles, stencils on every side."""
    q = place(p, yaw)
    cut = min(w, l, h) * .10
    base = .62 * h
    for z0, z1, e in ((0, base - .004, 0), (base + .004, h, .004)):
        c = q(0, 0, (z0 + z1) / 2)
        cube(M, *c, w - .012 + e, l - .012 + e, z1 - z0, mat, min(.016, cut), 2, yaw, bone=bone)
    cube(M, *q(0, 0, base), w - .030, l - .030, .012, "dark", .002, 1, yaw, bone=bone)
    k = min(.075, .22 * min(w, l))
    for a in (-1, 1):                                                         # corner irons, top and bottom
        for b in (-1, 1):
            for z in (k * .42, h - k * .42):
                cube(M, *q(a * (w / 2 - k * .46), b * (l / 2 - k * .46), z), k, k, k * .92, trim, .006, 1, yaw, bone=bone)
                turnpart(M, [(k * .13, 0), (k * .11, k * .06), (0, k * .07)], q(a * (w / 2 - k * .46), b * (l / 2 + k * .04), z), q.F * b, trim, 6, bone, caps=(False, False))
    for side, (W_, D_) in enumerate(((w, l), (l, w), (w, l), (l, w))):        # artwork on the four sides
        look = ("front", "right", "back", "left")[side]
        o = {0: (0, l / 2 - .004), 1: (w / 2 - .004, 0), 2: (0, -l / 2 + .004), 3: (-w / 2 + .004, 0)}[side]
        def paint(d, side=side):
            d.m["tone"] = np.full_like(d.x, .5)
            taken = art(d, side) if art else 0                                # art may keep part of the right-hand side for itself
            taken = taken if isinstance(taken, float) else 0
            lines = words if side % 2 == 0 else words[:1]
            room = d.w * (.92 - taken)
            tall = [min(t[3] * K, room / (len(t[0]) * .86 + .25), d.t * (.46 if len(lines) > 1 else .62)) for t in lines]      # stencils shrink until they fit
            low = d.t * (.24 if stripe else 0)                                # the hazard stripe keeps the bottom
            fit = min(1, (d.t * .84 - low) / (sum(tall) * 1.28 - .28 * tall[-1])) if lines else 1
            y = [t[2] * d.t / 2 for t in lines]
            if len(lines) > 1 and (stripe and y[-1] - tall[-1] / 2 < -.25 * d.t or any(y[i] - y[i + 1] < (tall[i] + tall[i + 1]) / 2 + .24 * tall[i] for i in range(len(lines) - 1))):      # lines that touch are spread out evenly
                tall = [q * fit for q in tall]
                top = (sum(tall) * 1.28 - .28 * tall[-1]) / 2 + low / 2
                y = []
                for q in tall:
                    y.append(top - q / 2)
                    top -= q * 1.28
            for t, hh, yy in zip(lines, tall, y):
                free = max(0, (room - hh * .86 * len(t[0])) / 2)
                d.text(t[0], min(max(t[1] * d.w / 2 + d.w * taken / 2, -free), free) - d.w * taken / 2, yy, hh, 0, t[4] if len(t) > 4 else "decal")
            if stripe:
                hazard(d, np.abs(d.y + d.t * .36) - d.t * .085, .09)
            d.groove(np.abs(np.abs(d.y) - d.t * .27), .006 * K, .0010, .5) if side % 2 else None
            d.scuffs(3, (.05 * K, .2 * K))
            d.scrapes(4, (.03 * K, .16 * K), (.0008 * K, .003 * K))
            d.drips(3, .01 * K)
        pan(M, S, *q(o[0], o[1], base * .5 + .006), W_ - k * 2.2, base - .050, mat, paint, .010, look, bev=.004, step=.35, yaw=yaw, bone=bone, seed=seed * 10 + side)
    n = 2 if w > .45 else 1
    for i in range(n):                                                        # latches front, hinges back
        x = (i - (n - 1) / 2) * w * .52
        cube(M, *q(x, l / 2 + .006, base + .002), .052, .020, .085, trim, .004, 1, yaw, bone=bone)
        cube(M, *q(x, l / 2 + .018, base + .014), .034, .010, .046, trim, .003, 1, yaw, bone=bone)
        cube(M, *q(x, -l / 2 - .004, base), .060, .014, .060, trim, .004, 1, yaw, bone=bone)
    if handles:
        for a in (-1, 1):
            z = base * .80
            m = min(.07, l * .22)
            run(M, [q(a * (w / 2 + .000), -m, z + .012), q(a * (w / 2 + .024), -m, z), q(a * (w / 2 + .024), m, z), q(a * (w / 2 + .000), m, z + .012)], .0065, trim, 8, .012, bone)
            for b in (-m, m):
                cube(M, *q(a * (w / 2 + .004), b, z + .012), .012, .030, .036, trim, .003, 1, yaw, bone=bone)
    for b in (-.28, .28):                                                     # ribs pressed into the lid
        cube(M, *q(0, b * l, h - .001), w - k * 2.3, .026, .010, mat, .004, 1, yaw, bone=bone)


def coil(M, p, R, r, n, mat="hose", ax=None, bone=RT, seg=7):
    """Loops of cable or rope lying on each other."""
    ax = Z_ if ax is None else unit(ax)
    a = unit(np.cross(ax, Z_ if abs(ax @ Z_) < .9 else X_))
    b = np.cross(ax, a)
    P = []
    for i in range(n * 16 + 1):
        t = 2 * math.pi * i / 16
        k = R * (1 + .05 * math.sin(t * .37) - .10 * ((i // 16) % 2))
        v = a * math.cos(t) * k + b * math.sin(t) * k + ax * (r + r * 1.05 * (i / 16) * .9)
        P.append(tuple(np.asarray(p, float) + vec(v[0], -v[1], v[2])))
    run(M, P, r, mat, seg, 0, bone)


def upright_book(M, x, f, z, t, l, h, mat, lean):
    q = place((x, f, z), 0, 0, lean)
    for a in (-1, 1):
        box(M, (g3(*q(a * (t / 2 - .0015), 0, h / 2)), q.X, q.F, q.Z), (.003 * K, l * K, h * K), mat, RT, .0005 * K, 1)
    box(M, (g3(*q(0, l / 2 - .002, h / 2)), q.X, q.F, q.Z), ((t - .001) * K, .004 * K, h * K), mat, RT, .001 * K, 1)
    box(M, (g3(*q(0, -.003, h / 2)), q.X, q.F, q.Z), ((t - .006) * K, (l - .008) * K, (h - .010) * K), "paper", RT, .0004 * K, 1)
    for k in (.18, .80):
        box(M, (g3(*q(0, l / 2 + .0004, h * k)), q.X, q.F, q.Z), ((t - .003) * K, .0016 * K, .010 * K), "case", RT, .0004 * K, 1)


def roll_up(M, p, r, L, mat, yaw=0):
    """Rolled blanket: spiral ends, two straps."""
    q = place(p, yaw - 90)
    P = []
    for i in range(46):
        t = i / 45
        a = t * 2 * math.pi * 3.2
        P.append((r * (.16 + .84 * t) * math.cos(a), r * (.16 + .84 * t) * math.sin(a)))
    rows = []
    for k in np.linspace(-L / 2, L / 2, 7):
        w = 1 + .02 * math.sin(k * 30) - .05 * (abs(abs(k) - L * .28) < .02)
        out = [(a * w, b * w) for a, b in P]
        inn = []
        for i, (a, b) in enumerate(out):
            n = math.hypot(a, b)
            inn.append((a * (1 - .10 * r / n), b * (1 - .10 * r / n)))
        rows.append([g3(*q(k, a, b)) for a, b in out + inn[::-1]])
    grid_tube(M, rows, mat, RT)
    for s in (-1, 1):
        R = r * 1.02
        run(M, [q(s * L * .28, R * math.cos(a), R * math.sin(a)) for a in np.linspace(0, 6.2832, 17)], .006, "leather_", 6, ends=(False, False))
        box(M, (g3(*q(s * L * .28, r * .72, r * .76)), q.X, q.F, q.Z), (.026 * K, .020 * K, .020 * K), "steel", RT, .003 * K, 1)


# ------------------------------------------------------------- real cloth ---
def faced(P, F, d=(0, 0, 1)):
    """Faces of an open sheet, turned so that on the whole it looks along d (place axes)."""
    q = np.array([[P[v] for v in f[:3]] for f in F], float) * (1, -1, 1)
    return [f[::-1] for f in F] if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) @ (np.array(d, float) * (1, -1, 1))).sum() < 0 else list(F)


def drop_cloth(pts, faces, bodies, frames=45, pins=(), stiff=6.0, weight=.35, gap=.006, puff=0.0, floor=None, wind=0.0, seed=1, shrink=0.0, grip=20.0):
    """Let a sheet fall: Blender's own cloth physics. pts: real metres (x, f, z); faces: vertex numbers;
    bodies: [(verts, faces)] in real metres that it lands on. Returns the settled points."""
    sc = bpy.context.scene
    old = (sc.frame_start, sc.frame_end, sc.frame_current)
    mk = lambda V, F, n: _tmp(n, [(v[0], -v[1], v[2]) for v in V], F)
    if floor is not None:
        bodies = [*bodies, ([(-9, -9, floor), (9, -9, floor), (9, 9, floor), (-9, 9, floor)], [(3, 2, 1, 0)])]
    cols = []
    for i, (V, F) in enumerate(bodies):
        o = mk(V, F, "body%d" % i)
        o.modifiers.new("c", "COLLISION")
        o.collision.thickness_outer = gap
        o.collision.thickness_inner = .02
        o.collision.cloth_friction = grip
        cols.append(o)
    ob = mk(pts, faces, "sheet")
    if pins:
        g = ob.vertex_groups.new(name="pin")
        g.add(list(pins), 1.0, "REPLACE")
    m = ob.modifiers.new("cloth", "CLOTH")
    s = m.settings
    s.quality, s.mass, s.air_damping = 6, weight / 10, 1.0
    s.tension_stiffness = s.compression_stiffness = 15
    s.shear_stiffness, s.bending_stiffness = 5, stiff * .1
    s.tension_damping = s.compression_damping = s.shear_damping = 8
    s.bending_damping = .8
    if shrink:
        s.shrink_min = shrink
    if puff:
        s.use_pressure, s.uniform_pressure_force = True, puff
    if pins:
        s.vertex_group_mass = "pin"
    c = m.collision_settings
    c.collision_quality, c.distance_min, c.use_self_collision, c.self_distance_min = 3, gap, True, gap * .9
    sc.frame_start, sc.frame_end = 1, frames
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    out = [(v.co.x, -v.co.y, v.co.z) for v in me.vertices]
    e.to_mesh_clear()
    for o in (ob, *cols):
        discard(o)
    sc.frame_start, sc.frame_end = old[:2]
    sc.frame_set(old[2])
    return np.array(out)


def _tmp(name, V, F):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], [list(f) for f in F])
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def solid_box(x, f, z, w, l, h, yaw=0, pitch=0, roll=0, n=1):
    """A block for cloth to land on, in place coordinates, faces outward."""
    X, F, Z = turn(yaw, pitch, roll)
    V = []
    for c in (-.5, .5):
        for b in (-.5, .5):
            for a in (-.5, .5):
                v = X * a * w + F * b * l + Z * c * h
                V.append((x + v[0], f - v[1], z + v[2]))
    return V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def sheet_grid(w, l, nx, ny, keep=None):
    """Flat grid (u, v) in metres round 0, with an optional silhouette: keep(u, v) -> bool for every little square."""
    P = [((i / nx - .5) * w, (j / ny - .5) * l) for j in range(ny + 1) for i in range(nx + 1)]
    F = []
    for j in range(ny):
        for i in range(nx):
            if keep is None or keep(((i + .5) / nx - .5) * w, ((j + .5) / ny - .5) * l):
                a = j * (nx + 1) + i
                F.append((a, a + 1, a + nx + 2, a + nx + 1))
    used = sorted({v for f in F for v in f})
    m = {v: k for k, v in enumerate(used)}
    return [P[v] for v in used], [tuple(m[v] for v in f) for f in F]


def iron(pts, faces, rounds=60, above=()):
    """Press out the tight pinches where settled cloth folds back on itself. above: [(x0, x1, f0, f1, z)] tops it must stay on."""
    P = np.array(pts, float)
    F = np.array(faces)
    n = len(P)
    side, pairs = {}, []
    for i, f in enumerate(faces):
        for a, b in zip(f, f[1:] + f[:1]):
            e = (min(a, b), max(a, b))
            if e in side:
                pairs.append((side[e], i))
            else:
                side[e] = i
    pairs = np.array(pairs)
    E = np.array(sorted(side))
    A, B = np.concatenate([E[:, 0], E[:, 1]]), np.concatenate([E[:, 1], E[:, 0]])
    count = np.bincount(A, minlength=n)[:, None] + 1e-9
    unit = lambda v: v / (np.linalg.norm(v, axis=1)[:, None] + 1e-12)

    def tight():
        a, b, c, d = (P[F[:, k]] for k in range(4))
        N = unit(np.cross(c - a, d - b))
        bad = np.zeros(len(F), bool)
        for u, v, w in ((a, b, c), (a, c, d), (b, c, d), (a, b, d)):          # any half of a square that leans far off its own square
            bad |= np.einsum("ij,ij->i", unit(np.cross(v - u, w - u)), N) < .55
        k = np.einsum("ij,ij->i", N[pairs[:, 0]], N[pairs[:, 1]]) < .30        # two neighbours more than 70 degrees apart
        bad[pairs[k].ravel()] = True
        return bad
    first = tight().sum()
    heat = np.zeros(n)
    for r in range(rounds):
        bad = tight()
        if not bad.any():
            break
        h = np.zeros(n)
        h[F[bad].ravel()] = 1.0
        for _ in range(2):
            m = h.copy()
            np.maximum.at(m, A, h[B] * .7)
            h = m
        heat = np.maximum(heat * .8, h)
        mean = np.zeros_like(P)
        np.add.at(mean, A, P[B])
        P += (mean / count - P) * (heat * .6)[:, None]
        for x0, x1, f0, f1, z in above:
            on = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > f0) & (P[:, 1] < f1) & (P[:, 2] > z - .06)
            P[on, 2] = np.maximum(P[on, 2], z)
    log("cloth pressed: %d tight squares -> %d" % (first, tight().sum()))
    return P


def cloth_part(M, pts, faces, flat, mat, th=.004, bone=RT):
    """Settled cloth with thickness: outside, inside and hems. flat: each point's place on the uncut cloth."""
    P = np.array([g3(*p) for p in pts])
    n = len(P)
    E = np.array(sorted({(min(a, b), max(a, b)) for f in faces for a, b in zip(f, f[1:] + f[:1])}))
    A, B = np.concatenate([E[:, 0], E[:, 1]]), np.concatenate([E[:, 1], E[:, 0]])
    hem = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            hem[(min(a, b), max(a, b))] = hem.get((min(a, b), max(a, b)), 0) + 1
    rim = np.zeros(n, bool)
    rim[[v for e, c in hem.items() if c == 1 for v in e]] = True
    count = np.bincount(A, minlength=n)[:, None] + 1e-9

    def out_():
        N = np.zeros_like(P)
        for f in faces:
            m = np.cross(P[f[2]] - P[f[0]], P[f[3]] - P[f[1]])
            for v in f:
                N[v] += m
        return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)

    def room(N):                                                              # how thick the cloth may be before its two sides cross in a tight fold
        e = P[B] - P[A]
        k = np.abs(np.einsum("ij,ij->i", N[B] - N[A], e)) / (np.einsum("ij,ij->i", e, e) + 1e-12)
        t = np.full(n, th * K / 2)
        np.minimum.at(t, A, .55 / (k + 1e-9))
        return t
    for _ in range(16):                                                       # ease the sharpest creases
        t = room(out_())
        k = (np.clip(1.8 - t / (th * K / 2) * 1.8, 0, 1) * .55)[:, None] * ~rim[:, None]
        mean = np.zeros_like(P)
        np.add.at(mean, A, P[B])
        P = P + (mean / count - P) * k
    N = out_()
    t = room(N)
    for _ in range(3):
        m = t.copy()
        np.minimum.at(m, A, t[B] * 1.35)
        t = m
    V = np.vstack([P + N * t[:, None], P - N * t[:, None]])
    F, U = [], []
    q = lambda v, o: (flat[v][0] * K + o, flat[v][1] * K)
    edge = {}
    for f in faces:
        F.append(list(f))
        U.append([q(v, 0) for v in f])
        k = (f[0], *f[:0:-1])                                                  # the same diagonal as in front: otherwise the back comes through in the folds
        F.append([v + n for v in k])
        U.append([q(v, 30) for v in k])
        for a, b in zip(f, f[1:] + f[:1]):
            edge[(a, b)] = edge.get((a, b), 0) + 1
    for a, b in edge:
        if (b, a) not in edge:
            F.append([b, a, a + n, b + n])
            x, y = q(a, 60), q(b, 60)
            U.append([y, x, (x[0], x[1] + th * K * 2), (y[0], y[1] + th * K * 2)])
    M.add(V, F, U, mat, bone)
    return P / K, N


# ---------------------------------------------------------------- materials ---
# ------------------------------------------------------ houses and streets ---
def draped(M, path, middle, x0, w, mats, amp=.028, seed=1, skew=.04, th=.007, nu=46, nv=40, bands=(), fringe=.0, waves=3.2):
    """Blanket laid over an edge. path: its section [(f, z), ...] from one hem to the other; middle: a point (f, z) inside what it lies on.
    Folds start at the top and open toward the hems. bands: [(from, to) along the path, 0..1] take the second cloth."""
    g = np.random.default_rng(seed)
    P = np.array(path, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    top = L[int(P[:, 1].argmax())] / L[-1]
    a = g.uniform(0, 6.28, 6)
    at_ = lambda v: np.array([np.interp(v * L[-1], L, P[:, k]) for k in (0, 1)])
    pts, flat = [], []
    for j in range(nv + 1):
        v = j / nv
        p, t = at_(v), at_(min(1, v + .02)) - at_(max(0, v - .02))
        n = np.array((-t[1], t[0])) / (np.linalg.norm(t) + 1e-9)
        if n @ (p - np.array(middle)) < 0:
            n = -n
        side = 1 if v < top else -1
        k = abs(v - top) / max(top, 1 - top)
        k = min(1, k * 1.5) ** 1.2
        for i in range(nu + 1):
            u = i / nu - .5
            q = u * waves * 2 * math.pi
            fold = math.sin(q + a[0] + side * .9 + .5 * math.sin(v * 5 + a[1])) + .45 * math.sin(q * 2.3 + a[2] * side) + .25 * math.sin(q * 4.1 + a[3])
            d = amp * k * max(0, .55 + .62 * fold) + .0025 * math.sin(q * 3 + v * 40 + a[4]) * (1 - k * .5)
            x = x0 + u * w * (1 - .07 * k + .02 * math.sin(v * 9 + a[5])) + skew * (v - top) + .010 * k * math.cos(q + a[0])
            z = p[1] + n[1] * d - (.016 * math.sin(u * 7 + a[1]) + .010 * math.sin(u * 15)) * k ** 3
            pts.append((x, p[0] + n[0] * d, z))
            flat.append((u * w, v * L[-1]))
    F = {m: [] for m in mats[:2]}
    for j in range(nv):
        m = mats[1] if any(b[0] <= (j + .5) / nv <= b[1] for b in bands) else mats[0]
        F[m] += [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for i in range(nu)]
    for m, f in F.items():
        if f:
            use = sorted({k for q in f for k in q})
            ix = {k: i for i, k in enumerate(use)}
            cloth_part(M, [pts[k] for k in use], [tuple(ix[k] for k in q) for q in f], [flat[k] for k in use], m, th)
    if fringe:
        for j in (0, nv):
            for i in range(0, nu + 1):
                c = np.array(pts[j * (nu + 1) + i])
                run(M, [tuple(c + np.array((0, 0, .004))), tuple(c + np.array((g.normal(0, .004), g.normal(0, .003), -fringe * .5))), tuple(c + np.array((g.normal(0, .009), g.normal(0, .005), -fringe * g.uniform(.85, 1.1))))], .0028, mats[-1], 5)


def wallcut(M, x0, x1, z0, z1, f, th, mat, art, xs=(), zs=(), keep=None, back=None, look=1, bone=RT, seed=None, ragged=0.0, rear=None, turn=None):
    """One wall with real holes in it: a sheet cut into little squares, of which keep(x, z) decides who stays.
    xs, zs: where the cuts run; back: material of the far side, rear: its own painting; ragged: how far broken edges are shaken, in metres.
    turn: (x, f, degrees) stands the wall there, turned about the vertical; 90 looks left, -90 looks right."""
    ox, of, yaw = turn or (0, 0, 0)
    ca, sa = math.cos(rad(yaw)), math.sin(rad(yaw))
    along, out = X_ * ca + MUZZLE * sa, MUZZLE * ca - X_ * sa
    spot = lambda x, f, z: g3(ox + x * ca - f * sa, of + x * sa + f * ca, z)
    X, Z = sorted({x0, x1, *[round(float(v), 4) for v in xs if x0 < v < x1]}), sorted({z0, z1, *[round(float(v), 4) for v in zs if z0 < v < z1]})
    W, H, cx, cz = (x1 - x0) * K, (z1 - z0) * K, (x0 + x1) / 2, (z0 + z1) / 2
    s = Flat((spot(cx, f, cz), along * look, Z_, out * look))
    tu = lambda a, b: ((a - .5) * H, (b - .5) * W)
    c_ = lambda v: (lambda q: v)
    can = CANVASES.new(s, tu, H, W, (c_(-H / 2), c_(H / 2), c_(-W / 2), c_(W / 2)), art, False, seed, [0, .5, 1], [0, .5, 1])
    nx, nz = len(X) - 1, len(Z) - 1
    ok = np.array([[keep is None or bool(keep((X[i] + X[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2)) for j in range(nz)] for i in range(nx)])
    g = np.random.default_rng(3 if seed is None else seed)
    V, wear, F, U, D, ids = [], [], [], [], [], {}
    full = lambda i, j: 0 <= i < nx and 0 <= j < nz and ok[i, j]

    def vert(i, j, side):
        k = (i, j, side)
        if k not in ids:
            n = sum(full(i + a, j + b) for a in (-1, 0) for b in (-1, 0))
            rim = n < 4
            loose = rim and ragged and 0 < i < nx and 0 < j < nz
            jx, jz = (g.uniform(-ragged, ragged, 2) if loose and (i, j, 1 - side) not in ids else (0, 0))
            if loose and (i, j, 1 - side) in ids:
                q = V[ids[(i, j, 1 - side)]]
                V.append(q - out * look * th * K if side else q + out * look * th * K)
            else:
                V.append(spot(X[i] + jx, f - (th if side else 0) * look, Z[j] + jz))
            wear.append(1.0 if rim else 0.0)
            ids[k] = len(V) - 1
        return ids[k]
    uv = lambda i, j, o=0.0: ((X[i] - x0) * K + o, (Z[j] - z0) * K)
    px = lambda i, j: CANVASES.pixel(((X[i] - x0) if look > 0 else (x1 - X[i])) * K, (Z[j] - z0) * K, W, H)
    BF, BU, BD = [], [], []
    if rear:                                                                  # the far side seen from behind: x runs the other way there
        s2 = Flat((spot(cx, f - th * look, cz), along * -look, Z_, out * -look))
        can2 = CANVASES.new(s2, tu, H, W, (c_(-H / 2), c_(H / 2), c_(-W / 2), c_(W / 2)), rear, False, None if seed is None else seed + 1, [0, .5, 1], [0, .5, 1])
        px2 = lambda i, j: CANVASES.pixel(((x1 - X[i]) if look > 0 else (X[i] - x0)) * K, (Z[j] - z0) * K, W, H)
    for i in range(nx):
        for j in range(nz):
            if not ok[i, j]:
                continue
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)][::look]
            F.append([vert(*k, 0) for k in q])
            U.append([uv(*k) for k in q])
            D.append([px(*k) for k in q])
            BF.append([vert(*k, 1) for k in q[::-1]])
            BU.append([uv(*k, -W * 1.2) for k in q[::-1]])
            if rear:
                BD.append([px2(*k) for k in q[::-1]])
            for a, b, p, r in ((-1, 0, (i, j + 1), (i, j)), (1, 0, (i + 1, j), (i + 1, j + 1)), (0, -1, (i, j), (i + 1, j)), (0, 1, (i + 1, j + 1), (i, j + 1))):
                if not full(i + a, j + b):                                      # the thickness, seen at every edge and hole
                    e = [(p, 1), (r, 1), (r, 0), (p, 0)][::look]
                    F.append([vert(*k, sd) for k, sd in e])
                    U.append([(uv(*k)[0] + a * th * K * sd, uv(*k)[1] + b * th * K * sd) for k, sd in e])
                    D.append([px(*k) for k, sd in e])
    M.add(V, F, U, mat, bone, wear, False, (can, D))
    used = sorted({v for q in BF for v in q})
    m = {v: k for k, v in enumerate(used)}
    M.add([V[v] for v in used], [[m[v] for v in q] for q in BF], BU, back or mat, bone, None, False, (can2, BD) if rear else None)


def shards(S, x0, x1, z0, z1, f, seed=1, left=.75, hole=.62, ax=None):
    """What is left of a window pane: a jagged piece in every corner. ax: (origin, right, up) for glass in moving frames."""
    g = np.random.default_rng(seed)
    W, H = x1 - x0, z1 - z0
    P = (lambda u, v: (x0 + u * W, f, z0 + v * H)) if ax is None else (lambda u, v: tuple(np.asarray(ax[0]) + np.asarray(ax[1]) * u * W + np.asarray(ax[2]) * v * H))
    for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
        if g.uniform() > left:
            continue
        r = lambda: g.uniform(.12, hole)
        u, v = r(), r()
        q = [(0, 0), (u, 0), (u * g.uniform(.25, .6), v * g.uniform(.25, .6)), (0, v)]
        q = [(abs(a - p), abs(b - k)) for p, k in q]
        pane(S, [P(*k) for k in (q if (a + b) % 2 == 0 else q[::-1])])


def window(M, S, x, z, w, h, f, cols=2, rows=2, mat="white_", d=.07, broken=1.0, seed=1, sill=None, bar=.035, gone=0.0):
    """Frame set into a wall hole, x is its middle, z its bottom; broken: how many panes are smashed."""
    g = np.random.default_rng(seed)
    b = .055
    for s in (-1, 1):
        cube(M, x + s * (w / 2 - b / 2), f, z + h / 2, b, d, h, mat, .006, 1)
        cube(M, x, f, z + (h - b / 2 if s > 0 else b / 2), w - 2 * b, d, b, mat, .006, 1)
    cw, ch = (w - 2 * b) / cols, (h - 2 * b) / rows
    for i in range(1, cols):
        cube(M, x - w / 2 + b + cw * i, f, z + h / 2, bar, d * .8, h - 2 * b, mat, .005, 1)
    for j in range(1, rows):
        if g.uniform() >= gone:
            cube(M, x, f, z + b + ch * j, w - 2 * b, d * .7, bar, mat, .005, 1)
    for i in range(cols):
        for j in range(rows):
            a = (x - w / 2 + b + cw * i, x - w / 2 + b + cw * (i + 1), z + b + ch * j, z + b + ch * (j + 1))
            if g.uniform() < broken:
                shards(S, *a, f, int(g.integers(1e6)), .7, .8)
            else:
                pane(S, [(a[0], f, a[2]), (a[1], f, a[2]), (a[1], f, a[3]), (a[0], f, a[3])])
    if sill:
        cube(M, x, f + d / 2 + .06, z - .03, w + .16, .22, .07, sill, .010, 1)


def leaves(M, pts, nrm, size=(.05, .10), seed=1, mat="leaf", droop=.35, bone=RT):
    """Folded leaves at given points, lying roughly along the surface."""
    g = np.random.default_rng(seed)
    V, F, U = [], [], []
    for p, n in zip(pts, nrm):
        n = unit(np.asarray(n, float) + g.normal(0, .35, 3))
        a = unit(np.cross(n, g.normal(size=3)) - Z_ * droop)
        b = np.cross(n, a)
        s = g.uniform(*size) * K
        o = g3(*p) + n * g.uniform(.2, .9) * s * .5
        k = len(V)
        V += [o, o + a * s * .5 + b * s * .42 + n * s * .12, o + a * s, o + a * s * .5 - b * s * .42 + n * s * .12, o + a * s * .5 - n * s * .02]
        F += [[k, k + 4, k + 2, k + 1], [k, k + 3, k + 2, k + 4]]
        q = [(0, 0), (.4, .5), (0, 1), (-.4, .5), (0, .5)]
        t = (float(g.uniform(0, 4)), float(g.uniform(0, 4)))
        for f in F[-2:]:
            U.append([(t[0] + q[i - k][0] * s, t[1] + q[i - k][1] * s) for i in f])
    M.add(V, F, U, mat, bone)


def ivy(M, roots, hold, reach=4.0, seed=1, step=.16, wander=.55, thick=.012, dense=7, size=(.05, .11), stop=None, nrm=(0, 1.0, 0)):
    """Climber: stems wander up a wall. hold(x, z) -> front of the wall there, or None where it must turn back."""
    g = np.random.default_rng(seed)
    P, N = [], []
    todo = [(x, z, 90 + g.uniform(-25, 25), reach * g.uniform(.6, 1), thick) for x, z in roots]
    while todo:
        x, z, a, L, r = todo.pop()
        path, n = [], int(L / step)
        for i in range(max(2, n)):
            f = hold(x, z)
            if f is None:
                break
            path.append((x, f + r * .7, z))
            for _ in range(dense):
                P.append((x + g.normal(0, .075), f + .01, z + g.normal(0, .075)))
                N.append(g3(*nrm) / K)
            a += g.normal(0, 16) + (90 - a) * .10
            x, z = x + math.cos(rad(a)) * step, z + math.sin(rad(a)) * step
            if r > .005 and i > 2 and g.uniform() < .13:
                todo.append((x, z, a + g.choice([-1, 1]) * g.uniform(35, 70), L * (1 - i / n) * g.uniform(.5, .9), r * .6))
        if len(path) > 1:
            m = len(path) - 1
            run(M, path, lambda k, r=r: r * (1 - .75 * k), "stem", 5)
    leaves(M, P, N, size, seed + 1)


def papered(d, kind=0, joint=.53):
    """Wallpaper or plain paint on an inside wall, with damp and tears. kind: 0 plain, 1 stripes, 2 flowers."""
    g = d.rng.uniform
    d.m["tone"] = np.full_like(d.x, .5)
    if kind == 1:
        d.paint("decal", np.abs(((d.x / K / .09) % 1) - .5) * .09 * K - .016 * K, .35, .001)
    if kind == 2:
        fx, fy = d.x / K / .16, d.y / K / .16
        ox = (np.floor(fy) % 2) * .5
        q = np.hypot((fx + ox) % 1 - .5, fy % 1 - .5) * .16
        a = np.arctan2(fy % 1 - .5, (fx + ox) % 1 - .5)
        d.paint("decal", (q - .030 * (1 + .35 * np.cos(5 * a))) * K, .45, .001)
    if kind:
        d.groove(np.abs(((d.x / K / joint) % 1) - .5) * joint * K, .0012 * K, .0004, .35)
    for _ in range(int(2 + d.w * d.t / K / K * .3)):
        d.stain(g(-.5, .5) * d.w, g(-.5, .5) * d.t, g(.10, .45) * K, g(.3, .8))
    d.runs([(g(-.5, .5) * d.w, d.t * .48) for _ in range(5)], (.3 * K, 1.4 * K), .05 * K, .6)
    d.scuffs(4, (.06 * K, .3 * K))


class _Ch:
    """The sculpt sheet by name."""

    def __init__(self, N):
        self.H, self.cvx, self.cav, self.rim = N.sheet(0)
        self.trim, self.accent, self.decal, self.glow = N.sheet(1)
        self.cut, self.thread, self.rubber, self.extra = N.sheet(2)
        self.scuff, self.run, self.tone, self.stain = N.sheet(3)


YARD = dict(SHIP_PAINT, dust=0.0, dirt=(.070, .058, .045), dustcol=(.30, .26, .21), dusty=0.0,
            concrete=((.235, .228, .212), (.330, .320, .298), (.120, .112, .098)), brickc=((.235, .070, .036), (.390, .155, .085), (.115, .042, .028)), mortar=(.36, .34, .30),
            plaster=((.60, .58, .53), (.50, .48, .43)), woodc=((.155, .078, .034), (.310, .175, .085), (.070, .034, .016)), rustc=((.075, .030, .014), (.230, .085, .026), (.360, .160, .055)), rustpaint=None,
            facet=.42, rock=((.060, .058, .064), (.125, .120, .125), (.030, .029, .034)), strata=0.0, cap=None, varnish=None, algae=None, cracks=0, icec=((.32, .52, .66), (.66, .80, .88), (.10, .24, .36)), soil=((.155, .112, .072), (.260, .195, .130), (.085, .060, .040)),
            leaf=((.030, .065, .014), (.085, .130, .030)), paper=((.62, .59, .50), (.50, .46, .37)), tilec=((.50, .53, .50), (.62, .64, .60)), grout=(.16, .15, .13), cloths={}, walls={}, waterc=(.010, .018, .020), snowc=((.70, .77, .84), (.88, .91, .94), (.36, .50, .64)), sandc=((.42, .22, .105), (.56, .32, .165), (.24, .110, .050)), screen=((.02, .60, .85), (1.0, .42, .08)))


def weather(N, c, col, r, G, amt=1.0, ao=.050):
    """Rust runs, stains, soot, grime in corners, dust on top."""
    n1 = N.noise(20, 5)
    wet = N.mul(c.run, N.add(.45, N.noise(60, 5, .65)))
    col = N.mix(N.mul(N.step(.10, .55, wet), .75), col, N.mix(N.step(.30, .75, wet), *G["rust"]) if "rust" in G else (.10, .04, .015))
    col = N.mix(N.mul(c.stain, .70), col, (.022, .017, .012))
    smoke = N.add(.62, N.mul(N.sub(N.noise(19, 7, .74, dist=.5), .5), 2.0))
    soot = N.mul(c.extra, smoke)
    soot = N.math("ADD", N.mul(N.step(.26, .60, soot), .62), N.mul(soot, .42), clamp=True)
    col = N.mix(N.mul(soot, .92), col, (.013, .012, .011))
    crev = N.mul(N.step(.90, .35, N.ao(ao)), N.step(.22, .55, n1))
    d = N.math("MULTIPLY", N.mx(crev, N.mul(c.cav, .55)), amt, clamp=True)
    col = N.mix(N.mul(d, .75), col, G["dirt"])
    if G["dusty"]:
        up = N.xyz(N.geo.outputs["Normal"])[2]
        q = N.math("MULTIPLY", N.mul(N.step(.30, .85, up), N.step(.28, .58, N.noise(9, 6, .62))), G["dusty"], clamp=True)
        col = N.mix(q, col, N.mix(n1, tuple(v * .7 for v in G["dustcol"]), G["dustcol"]))
        r = N.lerp(q, r, .95)
    col = N.mix(N.mul(c.cut, .86), col, (.010, .010, .011))
    return col, N.lerp(N.mx(d, N.mx(soot, c.cut)), r, .92)


def _painted(N, c, col, G):
    """Markings that flake off rough walls."""
    fl = N.step(.34, .50, N.noise(26, 7, .72))
    col = N.mix(N.mul(c.accent, fl), col, N.mix(N.noise(9, 4), *G["accent"]))
    col = N.mix(N.mul(c.decal, fl), col, G["mark"])
    if G.get("mark2"):
        col = N.mix(N.mul(c.extra, fl), col, G["mark2"])
    return N.mix(N.mul(c.rubber, N.mul(fl, .95)), col, (.020, .020, .021))


def _concrete(G):
    def fn(N):
        c = _Ch(N)
        n1, n2, n3 = N.noise(5, 6, .66), N.noise(42, 6, .62), N.noise(150, 3)
        a, b, k = G["concrete"]
        col = N.mix(N.step(.30, .70, n1), a, b)
        col = N.mix(N.mul(N.step(.50, .72, N.noise(11, 7, .72, dist=.4)), .42), col, k)
        col = N.mix(N.mul(N.step(.50, .95, c.tone), .5), col, tuple(min(1, q * 1.25) for q in b))
        st = N.mul(N.step(.54, .74, N.noise(1, 4, .6, N.coords((46, 46, 3)))), N.step(.42, .64, N.noise(3, 2)))
        col = N.mix(N.mul(st, .42), col, k)
        col = _painted(N, c, col, G)
        peb = N.voronoi(90)
        e = N.mx(N.mul(N.mx(c.cvx, N.attr("wear")), N.step(.36, .58, n2)), c.thread)
        col = N.mix(N.mul(e, .85), col, N.mix(N.step(.12, .45, peb), (.40, .37, .32), (.17, .155, .14)))
        pore = N.mul(N.step(.16, .06, N.voronoi(115)), N.step(.50, .62, N.noise(14, 3)))
        if G["cracks"]:                                                       # a few long wandering cracks
            line = N.math("ABSOLUTE", N.sub(N.noise(G["cracks"], 6, .62, dist=.5), .5))
            pore = N.mx(pore, N.mul(N.step(.0105, .0025, line), N.step(.44, .54, N.noise(G["cracks"] * .8, 2))))
        col = N.mix(N.mul(pore, .6), col, k)
        if G["algae"]:                                                        # paint "glow": green slime and moss, "scuff": wet
            gr = N.step(.24, .80, N.mul(c.glow, N.add(.22, N.add(N.mul(.62, N.noise(23, 7, .74, dist=.3)), N.mul(.50, N.noise(1, 5, .66, N.coords((58, 58, 5))))))))
            col = N.mix(N.mul(gr, .92), col, N.mix(N.step(.30, .70, n2), *G["algae"]))
            col = N.mix(N.mul(c.scuff, .62), col, tuple(v * .28 for v in a))
        col, r = weather(N, c, col, N.add(.80, N.mul(N.sub(n2, .5), .25)), G)
        if G["algae"]:
            r = N.lerp(N.math("MULTIPLY", c.scuff, .95, clamp=True), r, .10)
        h = N.add(N.mul(c.H, .001), N.add(N.mul(n2, .0011), N.add(N.mul(n3, .0002), N.add(N.mul(pore, -.0009), N.mul(N.mul(e, peb), -.0040)))))
        return dict(color=col, rough=r, metal=0.0, height=h, round=.0016)
    return fn


def _brick(G):
    def fn(N):
        c = _Ch(N)
        n1, n2 = N.noise(24, 6, .65), N.noise(95, 5, .65)
        a, b, k = G["brickc"]
        col = N.mix(c.tone, a, b)
        col = N.mix(N.mul(N.step(.80, .95, c.tone), .75), col, k)
        col = N.mix(N.mul(N.step(.52, .74, n1), .45), col, tuple(min(1, q * 1.5) for q in b))
        col = N.mix(N.mul(N.step(.55, .66, n2), .35), col, k)
        col = N.mix(c.thread, col, N.mix(n1, tuple(q * .7 for q in G["mortar"]), G["mortar"]))
        col = _painted(N, c, col, G)
        salt = N.mul(N.step(.58, .74, N.noise(6, 6, .7)), .30)
        col = N.mix(salt, col, (.46, .43, .39))
        col, r = weather(N, c, col, .90, G)
        return dict(color=col, rough=r, metal=0.0, height=N.add(N.mul(c.H, .001), N.add(N.mul(n1, .0010), N.mul(n2, .0009))), round=.0014)
    return fn


def _plaster(G):
    def fn(N):
        c = _Ch(N)
        n1, n2 = N.noise(4, 6, .62), N.noise(70, 5, .6)
        col = N.mix(N.step(.30, .70, n1), *G["plaster"])
        col = N.mix(N.mul(N.step(.52, .70, N.noise(9, 7, .7)), .22), col, tuple(q * .55 for q in G["plaster"][1]))
        col = N.mix(c.accent, col, N.mix(n1, *G["accent"]))
        col = N.mix(c.decal, col, G["mark"])
        col = N.mix(N.mul(c.rubber, .95), col, (.020, .020, .021))
        bare = N.mx(c.thread, N.mul(N.mul(N.math("POWER", N.attr("wear"), 9.0), N.step(.54, .66, N.noise(7, 5, .65))), N.step(.46, .60, n2)))      # chips only right at the edges
        col = N.mix(N.mul(bare, .9), col, N.mix(n2, (.30, .27, .22), (.46, .43, .37)))
        col, r = weather(N, c, col, N.add(.62, N.mul(n2, .2)), G)
        return dict(color=col, rough=r, metal=0.0, height=N.add(N.mul(c.H, .001), N.add(N.mul(n2, .00035), N.mul(bare, -.0011))), round=.0014)
    return fn


def _tile(G):
    def fn(N):
        c = _Ch(N)
        n1, n2 = N.noise(7, 6, .62), N.noise(60, 5, .6)
        col = N.mix(c.tone, *G["tilec"])
        col = N.mix(N.mul(N.step(.82, .95, c.tone), .35), col, tuple(q * .62 for q in G["tilec"][0]))
        col = N.mix(c.accent, col, N.mix(n1, *G["accent"]))
        col = N.mix(c.decal, col, G["mark"])
        film = N.mul(N.step(.44, .72, n1), .42)
        col = N.mix(film, col, tuple(q * .55 for q in G["tilec"][0]))
        col = N.mix(c.thread, col, N.mix(n2, tuple(q * .6 for q in G["grout"]), G["grout"]))
        col = N.mix(c.rubber, col, N.mix(n2, (.20, .185, .16), (.33, .31, .28)))                  # bare wall where a tile fell
        r = N.lerp(N.mx(c.thread, c.rubber), N.add(.10, N.add(N.mul(film, .55), N.mul(n2, .10))), .88)
        col, r = weather(N, c, col, r, G)
        return dict(color=col, rough=r, metal=0.0, height=N.add(N.mul(c.H, .001), N.mul(N.mul(c.rubber, n2), .0010)), round=.0012)
    return fn


def _wood(G, axis=2):
    long = [(62, 62, 3.4), (62, 3.4, 62), (3.4, 62, 62)][{2: 0, 1: 1, 0: 2}[axis]]

    def fn(N):
        c = _Ch(N)
        n1, n2 = N.noise(5, 4), N.noise(120, 4)
        grain = N.noise(1, 7, .66, N.coords(long), .55)
        fine = N.noise(1, 4, .6, N.coords(tuple(q * 3.1 for q in long)))
        a, b, k = G["woodc"]
        col = N.mix(N.step(.30, .68, grain), a, b)
        col = N.mix(N.mul(N.step(.52, .72, fine), .55), col, k)
        col = N.mix(N.mul(N.step(.45, .9, c.tone), .40), col, tuple(min(1, q * 1.3) for q in b))
        col = _painted(N, c, col, G)
        e = N.mul(N.attr("wear"), N.step(.40, .60, N.noise(40, 5)))
        col = N.mix(N.mul(e, .6), col, tuple(min(1, q * 1.7) for q in b))
        col, r = weather(N, c, col, N.add(.46, N.mul(fine, .30)), G)
        return dict(color=col, rough=r, metal=0.0, height=N.add(N.mul(c.H, .001), N.add(N.mul(grain, .0009), N.mul(fine, -.0007))), round=.0012)
    return fn


def _rusty(G):
    def fn(N):
        c = _Ch(N)
        n1, n2, n3 = N.noise(8, 7, .70), N.noise(38, 7, .70), N.noise(130, 4)
        a, b, k = G["rustc"]
        rust = N.mix(N.step(.30, .62, n2), a, b)
        rust = N.mix(N.mul(N.step(.56, .74, N.noise(20, 7, .75)), .75), rust, k)
        steel = N.mix(n2, (.085, .080, .078), (.170, .160, .150))
        q = N.step(.40, .56, N.add(n1, N.mul(N.sub(n2, .5), .5)))
        col, metal, r = N.mix(q, steel, rust), N.mul(N.inv(q), .8), N.lerp(q, .45, .92)
        if G["rustpaint"]:                                                    # some paint is still holding on
            keep = N.mul(N.step(.60, .50, N.add(N.add(n1, N.mul(N.sub(n2, .5), .55)), N.mul(N.mx(c.cvx, N.attr("wear")), .18))), N.inv(c.trim))
            pc = N.mix(N.noise(9, 5), *G["rustpaint"])
            pc = N.mix(c.accent, pc, N.mix(n1, *G["accent"]))
            pc = N.mix(c.decal, pc, G["mark"])
            pc = N.mix(N.mul(c.rubber, .95), pc, (.02, .02, .021))
            col, metal, r = N.mix(keep, col, pc), N.mul(metal, N.inv(keep)), N.lerp(keep, r, .58)
            relief = N.mul(keep, .0006)
        else:
            col = N.mix(N.mul(c.decal, N.step(.62, .45, n2)), col, G["mark"])
            col = N.mix(N.mul(c.accent, N.step(.66, .48, n2)), col, G["accent"][0])
            relief = 0.0
        col, r = weather(N, c, col, r, G)
        h = N.add(N.mul(c.H, .001), N.add(relief, N.mul(q, N.add(N.mul(n2, .0010), N.mul(n3, .0005)))))
        return dict(color=col, rough=r, metal=N.mul(metal, N.inv(N.mx(c.cut, c.extra))), height=h, emit=N.mix(c.glow, (0, 0, 0), G["glow"]), power=5.0, round=.0014)
    return fn


def cleave(N, size, slope=.25, wob=.35):
    """Height of a broken face: flat facets about `size` metres across, each tilted its own way."""
    s = size * K
    q = N.n("ShaderNodeVectorMath", operation="ADD")
    N.put(q.inputs[0], N.pos)
    m = N.n("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    t = N.n("ShaderNodeTexNoise")
    N.put(t.inputs["Vector"], N.pos)
    t.inputs["Scale"].default_value = 1.1 / s
    t.inputs["Detail"].default_value = 3
    N.put(m.inputs[0], t.outputs["Color"])
    m.inputs[1].default_value, m.inputs[2].default_value = (2 * wob * s,) * 3, (-wob * s,) * 3
    N.put(q.inputs[1], m.outputs[0])
    v = N.n("ShaderNodeTexVoronoi", feature="F1")
    N.put(v.inputs["Vector"], q.outputs[0])
    v.inputs["Scale"].default_value = 1 / s
    d = N.n("ShaderNodeVectorMath", operation="SUBTRACT")
    N.put(d.inputs[0], q.outputs[0])
    N.put(d.inputs[1], v.outputs["Position"])
    c = N.n("ShaderNodeVectorMath", operation="SUBTRACT")
    N.put(c.inputs[0], v.outputs["Color"])
    c.inputs[1].default_value = (.5, .5, .5)
    o = N.n("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    N.put(o.inputs[0], d.outputs[0])
    N.put(o.inputs[1], c.outputs[0])
    e = N.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")               # faces meet in a soft crease, not in a step
    N.put(e.inputs["Vector"], q.outputs[0])
    e.inputs["Scale"].default_value = 1 / s
    some = N.mul(N.step(.0, .26, e.outputs["Distance"]), N.step(.40, .60, N.noise(.55 / s, 3)))
    return N.mul(N.mul(o.outputs["Value"], 2 * slope), some), N.split(v.outputs["Color"])[0]


def _rock(G):
    def fn(N):
        c = _Ch(N)
        a, b, k = G["rock"]
        n1, n2, n3 = N.noise(6, 7, .66, dist=.5), N.noise(30, 7, .68), N.noise(120, 5, .65)
        col = N.mix(N.step(.32, .66, n1), a, b)
        if G["strata"]:                                                       # beds, tilted and wavy
            z = N.noise(1, 5, .62, N.coords((1.6, 1.6, 17), (7, -5, 0)), .35)
            col = N.mix(N.mul(N.step(.42, .60, z), G["strata"]), col, tuple(min(1, q * 1.55) for q in b))
            col = N.mix(N.mul(N.step(.62, .74, z), G["strata"]), col, k)
        col = N.mix(N.mul(N.step(.50, .70, n2), .50), col, k)
        col = N.mix(N.mul(N.step(.52, .66, N.geo.outputs["Pointiness"]), .55), col, tuple(min(1, q * 1.8) for q in b))
        col = N.mix(N.mul(N.mul(N.attr("wear"), N.step(.4, .6, n2)), .5), col, tuple(min(1, q * 1.7) for q in b))
        ridge = lambda sc, d: N.math("ABSOLUTE", N.sub(N.noise(sc, 6, .62, dist=d), .5))
        crack = N.mx(N.mul(N.step(.0085, .0020, ridge(3.4, 1.4)), N.step(.47, .58, N.noise(3, 4))), N.mul(N.step(.0070, .0020, ridge(9, 1.0)), N.step(.52, .62, N.noise(5, 4))))
        col = N.mix(N.mul(crack, .7), col, k)
        if G["varnish"]:                                                      # dark mineral streaks washed down from above: (how much, colour)
            v = N.mul(N.step(.46, .66, N.noise(1, 5, .62, N.coords((30, 30, 1.6)), .3)), N.step(.36, .58, N.noise(2.4, 4, .6)))
            col = N.mix(N.mul(v, N.mul(N.add(.55, N.mul(n2, .8)), G["varnish"][0])), col, G["varnish"][1])
        r = N.add(.72, N.mul(n2, .25))
        col = N.mix(c.accent, col, N.mix(n1, *G["accent"]))
        col, r = weather(N, c, col, r, G, .8)
        (f1, t1), (f2, t2) = cleave(N, G["facet"], .44), cleave(N, G["facet"] * .31, .36)
        h = N.add(N.add(f1, N.mul(f2, .8)), N.add(N.mul(c.H, .001), N.add(N.mul(n1, .0040), N.add(N.mul(n2, .0034), N.add(N.mul(n3, .0009), N.mul(crack, -.0050))))))
        col = N.mix(N.mul(N.step(.25, 1.0, t1), .16), col, k)                    # every face took the weather differently
        col = N.mix(N.mul(N.step(.55, 1.0, t2), .10), col, tuple(min(1, q * 1.45) for q in b))
        if G["cap"]:                                                          # snow, sand or ash lying on every ledge
            up = N.xyz(N.geo.outputs["Normal"])[2]
            q = N.step(.36, .52, N.add(N.mul(up, .62), N.mul(N.sub(n1, .5), .55)))
            col = N.mix(q, col, N.mix(n2, tuple(v * .82 for v in G["cap"]), G["cap"]))
            r = N.lerp(q, r, .88)
            h = N.lerp(q, h, N.add(.0060, N.mul(n3, .0005)))
        return dict(color=col, rough=r, metal=0.0, height=h, emit=N.mix(c.glow, (0, 0, 0), G["glow"]), power=5.0, round=.0018)
    return fn


def _ice(G):
    def fn(N):
        c = _Ch(N)
        a, b, k = G["icec"]
        n1, n2, n3 = N.noise(5, 6, .62, dist=.4), N.noise(30, 6, .68), N.noise(120, 4)
        near = N.ao(.16)
        col = N.mix(N.step(.30, .70, n1), a, b)
        col = N.mix(N.mul(N.step(.88, .30, near), .95), col, k)               # blue where light has a long way to go
        band = N.noise(1, 5, .60, N.coords((1.1, 1.1, 13), (6, -4, 0)), .25)     # summers of dust, frozen in
        col = N.mix(N.mul(N.step(.56, .64, band), .34), col, tuple(q * .42 for q in b))
        col = N.mix(N.mul(N.step(.40, .34, band), .40), col, (.86, .92, .95))
        frac = N.mul(N.step(.010, .002, N.math("ABSOLUTE", N.sub(N.noise(4.5, 5, .55, dist=.7), .5))), N.step(.45, .58, N.noise(4, 3)))
        col = N.mix(N.mul(frac, .55), col, (.84, .92, .96))
        edge = N.mx(N.attr("wear"), N.step(.52, .62, N.geo.outputs["Pointiness"]))
        (f1, t1), (f2, t2) = cleave(N, .75, .26), cleave(N, .22, .26)
        col = N.mix(N.mul(N.step(.45, 1.0, t1), .45), col, tuple(q * .62 for q in a))        # clear faces and milky ones
        frost = N.math("ADD", N.mul(N.mul(edge, .55), N.step(.36, .58, n2)), N.mul(N.step(.54, .68, N.noise(9, 6, .7)), .40), clamp=True)
        col = N.mix(N.mul(frost, .75), col, (.80, .88, .93))
        up = N.xyz(N.geo.outputs["Normal"])[2]
        q = N.step(.42, .56, N.add(N.mul(up, .62), N.mul(N.sub(N.noise(9, 6, .65), .5), .60)))
        col = N.mix(q, col, N.mix(n2, (.74, .79, .85), (.90, .93, .96)))
        r = N.lerp(q, N.add(N.lerp(frost, .07, .48), N.mul(n2, .16)), .84)
        h = N.lerp(q, N.add(N.add(f1, N.add(N.mul(f2, .7), N.mul(n1, .0050))), N.add(N.mul(n2, .0020), N.add(N.mul(frac, -.0022), N.mul(n3, .0004)))), N.add(.0070, N.add(N.mul(n2, .0020), N.mul(n3, .0004))))
        return dict(color=N.mix(N.mul(c.cut, .8), col, k), rough=r, metal=0.0, height=N.add(h, N.mul(c.H, .001)), emit=N.mix(N.mul(N.mul(N.inv(q), N.step(.92, .40, near)), .030), (0, 0, 0), (.06, .42, .80)), power=5.0, round=.0018)
    return fn


def _soil(G, name="soil"):
    def fn(N):
        c = _Ch(N)
        a, b, k = G[name]
        n1, n2, n3 = N.noise(7, 6, .65), N.noise(45, 6, .7), N.noise(170, 4)
        col = N.mix(N.step(.30, .70, n1), a, b)
        col = N.mix(N.mul(N.step(.54, .70, n2), .5), col, k)
        peb = N.voronoi(75)
        st = N.mul(N.step(.30, .16, peb), N.step(.52, .60, N.noise(18, 4)))
        col = N.mix(N.mul(st, .7), col, tuple(min(1, q * 1.4) for q in b))
        col, r = weather(N, c, col, .94, G, .6)
        return dict(color=col, rough=r, metal=0.0, height=N.add(N.mul(c.H, .001), N.add(N.mul(n1, .0040), N.add(N.mul(n2, .0026), N.add(N.mul(n3, .0007), N.mul(st, .0030))))), round=0)
    return fn


def _drift(G, name):
    """Wind-laid snow or sand: soft ripples, fine grain, darker where it has packed into corners."""
    def fn(N):
        a, b, k = G[name]
        n1, n2, n3 = N.noise(4, 5, .6), N.noise(26, 6, .65), N.noise(260, 3)
        rip = N.noise(1, 3, .5, N.coords((5, 38, 14), (0, 0, 24)), .8)
        col = N.mix(N.step(.30, .70, n1), a, b)
        col = N.mix(N.mul(N.step(.52, .72, n2), .30), col, a)
        col = N.mix(N.mul(N.step(.92, .45, N.ao(.10)), .70), col, k)
        col = N.mix(N.mul(N.step(.66, .74, n3), .22), col, tuple(min(1, q * 1.25) for q in b))
        return dict(color=col, rough=N.sub(.93, N.mul(N.step(.66, .74, n3), .35)), metal=0.0, height=N.add(N.mul(n1, .0060), N.add(N.mul(rip, .0030), N.add(N.mul(n2, .0012), N.mul(n3, .0004)))), round=0)
    return fn


def _cloth(G, cols, weave=900, shine=.88):
    def fn(N):
        c = _Ch(N)
        n1, n2 = N.noise(6, 5, .6), N.noise(60, 4)
        x = N.xyz()
        w = N.mul(N.math("SINE", N.mul(N.add(x[0], N.mul(x[1], .6)), weave)), N.math("SINE", N.mul(N.add(x[2], N.mul(x[1], .4)), weave)))
        col = N.mix(N.step(.30, .70, n1), *cols[:2])
        ridge = N.step(.52, .60, N.geo.outputs["Pointiness"])
        col = N.mix(N.mul(ridge, .4), col, tuple(min(1, q * 1.5) for q in cols[1]))
        col = N.mix(c.accent, col, cols[2] if len(cols) > 2 else tuple(q * .5 for q in cols[0]))
        col = N.mix(c.decal, col, G["mark"])
        col = N.mix(N.mul(c.thread, .9), col, tuple(min(1, q * 1.8 + .04) for q in cols[1]))
        col, r = weather(N, c, col, shine, G, .8)
        return dict(color=col, rough=r, metal=0.0, height=N.add(N.mul(c.H, .001), N.add(N.mul(w, .00016), N.mul(n2, .0004))), round=0)
    return fn


def _photo(G):
    """Printed photo. accent: far away, trim: ground, thread: skin, rubber: hair and dark clothes, decal: light clothes."""
    def fn(N):
        c = _Ch(N)
        n1 = N.noise(6, 4)
        col = N.mix(n1, (.62, .58, .50), (.70, .66, .58))
        col = N.mix(c.accent, col, N.mix(n1, (.30, .42, .52), (.52, .56, .55)))
        col = N.mix(c.trim, col, N.mix(N.noise(16, 5), (.12, .17, .07), (.24, .27, .12)))
        col = N.mix(c.decal, col, N.mix(n1, (.42, .16, .10), (.50, .42, .28)))
        col = N.mix(c.thread, col, N.mix(n1, (.42, .25, .17), (.36, .20, .13)))
        col = N.mix(c.rubber, col, (.060, .045, .040))
        return dict(color=col, rough=.35, metal=0.0, height=0.0, round=0)
    return fn


def _paper(G):
    def fn(N):
        c = _Ch(N)
        n1 = N.noise(12, 5)
        col = N.mix(n1, *G["paper"])
        col = N.mix(c.accent, col, G["accent"][0])
        col = N.mix(c.thread, col, (.35, .06, .04))
        col = N.mix(N.mul(c.decal, .9), col, (.035, .035, .040))
        col, r = weather(N, c, col, .85, G, .7)
        return dict(color=col, rough=r, metal=0.0, height=N.add(N.mul(c.H, .001), N.mul(N.noise(50, 4), .0004)), round=0)
    return fn


def _leaf(G):
    def fn(N):
        c = _Ch(N)
        col = N.mix(N.step(.25, .75, N.noise(16, 4)), *G["leaf"])
        col = N.mix(N.mul(N.step(.62, .74, N.noise(28, 4)), .6), col, (.150, .105, .030))
        return dict(color=col, rough=.55, metal=0.0, height=N.mul(N.noise(90, 3), .0006), round=0)
    return fn


def _darkglass(G):
    """Glass with a dark room behind it: dusty, some of it cracked."""
    def fn(N):
        c = _Ch(N)
        n1, n2 = N.noise(5, 6, .65), N.noise(40, 5)
        film = N.mul(N.step(.42, .74, n1), .40 + .4 * min(1, G["dusty"]))
        col = N.mix(film, (.012, .016, .019), tuple(q * .55 for q in G["dustcol"]))
        col = N.mix(N.mul(c.trim, .8), col, (.55, .60, .62))
        em = N.mix(c.glow, (0, 0, 0), G["glow"])
        return dict(color=col, rough=N.add(.04, N.add(N.mul(film, 1.2), N.mul(c.trim, .4))), metal=0.0, height=N.add(N.mul(c.H, .001), N.mul(n1, .0003)), emit=em, power=5.0, round=.0008)
    return fn


def _water(G):
    def fn(N):
        n1, n2 = N.noise(5, 3, .5, dist=.6), N.noise(17, 3, .5, dist=.4)
        col = N.mix(N.step(.45, .75, N.noise(4, 6, .65)), G["waterc"], tuple(q * 2.4 for q in G["waterc"]))
        return dict(color=col, rough=.05, metal=0.0, height=N.add(N.mul(n1, .010), N.mul(n2, .0030)), round=0)
    return fn


def _lava(G):
    def fn(N):
        n1, n2, n3 = N.noise(3.0, 6, .62, dist=1.2), N.noise(17, 6, .68, dist=.6), N.noise(70, 4)
        v = N.math("ADD", n1, N.mul(N.sub(n2, .5), .55), clamp=True)
        tear = N.mul(N.step(.020, .004, N.math("ABSOLUTE", N.sub(N.noise(6, 6, .6, dist=1.8), .5))), N.step(.36, .46, n1))       # skin stretched open
        skin = N.mul(N.step(.50, .40, v), N.inv(tear))
        em = N.mix(N.step(.36, .56, v), (.150, .0075, .0004), (.520, .070, .0030))
        em = N.mix(N.math("ADD", N.mul(N.step(.56, .74, v), .9), N.mul(tear, .5), clamp=True), em, (.860, .235, .020))
        em = N.mix(N.mul(skin, .93), em, (.020, .0008, 0))
        return dict(color=N.mix(skin, (.030, .010, .006), N.mix(n3, (.010, .009, .009), (.034, .030, .029))), rough=N.lerp(skin, .75, .55), metal=0.0, height=N.add(N.mul(v, .010), N.add(N.mul(skin, .006), N.mul(n3, .0008))), emit=em, power=5.0, round=0)
    return fn


def _screen(G):
    """Lit display: glow in the first colour, accent marks in the second, dark glass between."""
    def fn(N):
        c = _Ch(N)
        a, b = G["screen"]
        em = N.mix(c.glow, tuple(q * .035 for q in a), a)
        em = N.mix(c.accent, em, b)
        em = N.mix(c.decal, em, (.95, .97, 1.0))
        return dict(color=(.012, .014, .016), rough=.12, metal=0.0, height=N.mul(c.H, .001), emit=em, power=5.0, round=.0008)
    return fn


def _holo(G):
    """Light in the air: only the drawn lines exist (needs a texture set whose name ends in _cloth)."""
    def fn(N):
        c = _Ch(N)
        a, b = G["screen"]
        k = N.mx(N.mx(c.glow, c.accent), c.decal)
        em = N.mix(c.glow, (0, 0, 0), a)
        em = N.mix(c.accent, em, b)
        em = N.mix(c.decal, em, (.90, .97, 1.0))
        return dict(alpha=N.step(.10, .22, k), color=(.01, .012, .014), rough=.3, metal=0.0, emit=em, power=5.0, round=0)
    return fn


NATURE = dict(holo=_holo, stem=lambda G: _wood(G, 2), concrete=_concrete, brick=_brick, plaster=_plaster, tile=_tile, wood=lambda G: _wood(G, 0), wood_z=lambda G: _wood(G, 2), wood_f=lambda G: _wood(G, 1), rusty=_rusty, rustbare=lambda G: _rusty({**G, "rustpaint": None}), rock=_rock, ice=_ice, soil=_soil, snow=lambda G: _drift(G, "snowc"), sand=lambda G: _drift(G, "sandc"), paper=_paper, photo=_photo, leaf=_leaf, darkglass=_darkglass, water=_water, lava=_lava, screen=_screen)


def yard_materials(S, use=(), paints=None, lamps_=None, **colours):
    """Painted metals from the shipyard, plus what `use` names. paints: {name: (light, dark)}; lamps_: {name: colour}."""
    G = {**PALETTE, **YARD, **colours}
    base = {k: v for k, v in G.items() if k in PALETTE}
    m = ship_materials(S, **base)
    for (a, p), (b, q) in zip(*[iter(list((paints or {}).items()) + [("_", ((.3, .3, .3), (.2, .2, .2)))] * (len(paints or {}) % 2))] * 2):
        x = soldier_materials(**{**base, "paint": p, "second": q, "aged": tuple(min(1, v * 1.12) for v in p[0])})
        m[a], m[b] = x["enamel"], x["blue"]
    for n in use:
        m[n] = material(n.title().replace("_", ""), NATURE[n](G), "hard")
    for n, cols in G["cloths"].items():
        m[n] = material("Cloth" + n.title(), _cloth(G, cols, G.get("weaves", {}).get(n, 900)), "hard")
    for n, cols in G["walls"].items():                                        # plaster in other colours: (light, dark, pattern)
        m[n] = material("Wall" + n.title(), _plaster({**G, "plaster": cols[:2], "mark": cols[2]}), "hard")
    for n, c in {"warm": (1.0, .70, .36), **(lamps_ or {})}.items():
        m[n] = material("Lamp" + n.title(), lambda N, c=c: dict(color=(.05, .045, .04), rough=.2, emit=c, power=5.0, round=0), "hard")
    return m


def build_place(name, size, sets, bones=None, glass=None, res=1250, use=(), paints=None, lamps_=None, alien=None, **colours):
    """sets: {texture set: fn(M, S)}, given in real metres; size: metres per bench metre. Sets named ..._cloth may have holes."""
    global STYLE, K
    K = 1.0 / size
    S = STYLE = Maker()
    new_scene(name)
    CANVASES.reset()
    CANVASES.res = float(os.environ.get("KIT_RES", res))
    mats = yard_materials(S, use, paints, lamps_, **colours)
    if alien:
        mats.update(alien_mats(alien))
    S.panes, parts, out, built = [], [], {}, {}
    for key, fn in sets.items():
        M = Mesh()
        M.fine = 1.0
        fn(M, S)
        M.apart = True
        built[key] = M
    unflicker(list(built.values()))
    for key, M in built.items():
        obs = M.build(key.title().replace("_", ""), mats)
        out[key] = [(o, None) for o in obs.values()]
        parts += list(obs.values())
        log("  %s: %d faces" % (key, sum(len(o.data.polygons) for o in obs.values())))
    bones = bones or [(RT, None, (0, 0, 0), (0, 0, .5))]
    check_bones(parts, bones)
    CANVASES.finish(parts, mats.values())
    for o in parts:
        even_normals(o)
    rig = machine_rig(name.replace(" ", ""), [(n, p, g3(*a), g3(*b)) for n, p, a, b in bones])
    ready, extra = {}, []
    if S.panes:
        ob = glass_skin(S.panes, glass or ((.05, .10, .12), .22))
        ready[ID + "_glass"] = (ob, lambda o, m=ob.data.materials[0]: m)
        extra.append(ob)
    log("place modelled:", sum(len(o.data.polygons) for o in parts + extra), "faces")
    return dict(rig=rig, sets=out, ready=ready, mats=mats, parts=parts + extra, detail=[], shrink=size, power={k: 3.0 for k in out})


def pane(S, corners, bone=RT):
    """Clear glass between four corners (real metres): bottom left, bottom right, top right, top left."""
    a, b, c, d = [g3(*p) for p in corners]
    S.panes.append(([[a + (b - a) * u + ((d - a) + ((c - b) - (d - a)) * u) * v for u in (0, .5, 1)] for v in (0, .5, 1)], bone))


# --------------------------------------------------------- fences and paint cans ---
def chainlink(M, x0, x1, z0, z1, at=None, d=.12, r=.0045, mat="steel", hole=None, bone=RT, fine=.35):
    """Woven wire fence. at(x, z) -> real (x, f, z); hole(x, z) True: no wire there; d: height of a diamond."""
    at = at or (lambda x, z: (x, 0, z))
    n, m = max(2, int(round((x1 - x0) / (d / 2)))), max(2, int(round((z1 - z0) / (d / 2))))
    s, h = (x1 - x0) / n, (z1 - z0) / m
    for i in range(n):
        x = x0 + (i + .5) * s
        runs_, cur = [], []
        for j in range(m + 1):
            q = (x + (s / 2 if (i + j) % 2 else -s / 2), z0 + j * h)
            if hole and hole(*q):
                if len(cur) > 1:
                    runs_.append(cur)
                cur = []
            else:
                cur.append((*q, j))
        if len(cur) > 1:
            runs_.append(cur)
        for R in runs_:
            V, F, uv = [], [], []
            for a, b, j in R:
                p = g3(*at(a, b)) + MUZZLE * r * K * (1 if (i + j) % 2 else -1)
                V += [p - X_ * r * .95 * K - MUZZLE * r * .5 * K, p + X_ * r * .95 * K - MUZZLE * r * .5 * K, p + MUZZLE * r * K]
            for k in range(len(R) - 1):
                for c in range(3):
                    e = (c + 1) % 3
                    F.append([3 * k + c, 3 * k + e, 3 * k + 3 + e, 3 * k + 3 + c][::-1])
                    L = 1.42 * h * K * fine
                    uv.append([(c * r * 1.8 * K * fine, k * L), ((c + 1) * r * 1.8 * K * fine, k * L), ((c + 1) * r * 1.8 * K * fine, (k + 1) * L), (c * r * 1.8 * K * fine, (k + 1) * L)][::-1])
            M.add(V, F, uv, mat, bone)


def spray(d, kind, sd, soft=.010, v=1.0, mist=.05, drips=5, seed=0, length=(.10, .55)):
    """Paint from a can: soft edge, a haze round it, and runs where the hand was slow. sd: the shape, like any other paint."""
    d.paint(kind, sd, v, soft * K)
    if mist:
        n = noise2(d, .06, 7 + seed)
        d.paint(kind, sd - mist * K * (.4 + .4 * n), v * .28, mist * .7 * K)
    if drips:
        g = np.random.default_rng(seed + 1)
        edge = np.argwhere((sd < 0) & (np.roll(sd, 1, 0) >= 0))
        if len(edge):
            for i, j in edge[g.integers(0, len(edge), drips)]:
                x, y, L = float(d.x[i, j]), float(d.y[i, j]), g.uniform(*length) * K
                w = g.uniform(.006, .011) * K
                q = np.maximum(np.abs(d.x - x) - w * np.clip(1 - (y - d.y) / L * .5, .3, 1), np.maximum(d.y - y - .02 * K, y - L - d.y))
                d.paint(kind, np.minimum(q, np.hypot(d.x - x, d.y - (y - L)) - w * 1.25), v, .002 * K)


def stroke(d, pts, w, closed=False):
    """A line drawn by hand, in real metres."""
    return d.path([(x * K, y * K) for x, y in pts], closed) - w / 2 * K
