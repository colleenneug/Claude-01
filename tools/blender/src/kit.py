# ============================================================================
#  KIT - shared modelling, material, baking, rigging and export helpers
#  Front of every character is -Y, up is +Z, +X is the character's left.
# ============================================================================
import bpy, bmesh, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix

rad = math.radians
T_START = time.time()


def log(*a):
    print("[%6.1fs]" % (time.time() - T_START), *a, flush=True)


def vec(*a):
    return np.array(a, dtype=float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def smooth(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def bump(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def hermite(ts, vs, t):
    """Smooth interpolation through stations (non-uniform Catmull-Rom)."""
    ts = np.asarray(ts, float)
    vs = np.asarray(vs, float)
    t = min(max(t, ts[0]), ts[-1])
    i = int(min(max(np.searchsorted(ts, t) - 1, 0), len(ts) - 2))
    h = ts[i + 1] - ts[i]

    def tan(k):
        if k == 0:
            return (vs[1] - vs[0]) / (ts[1] - ts[0])
        if k == len(ts) - 1:
            return (vs[-1] - vs[-2]) / (ts[-1] - ts[-2])
        a = (vs[k] - vs[k - 1]) / (ts[k] - ts[k - 1])
        b = (vs[k + 1] - vs[k]) / (ts[k + 1] - ts[k])
        ha, hb = ts[k] - ts[k - 1], ts[k + 1] - ts[k]
        return (a * hb + b * ha) / (ha + hb)

    s = (t - ts[i]) / h
    h00 = 2 * s**3 - 3 * s**2 + 1
    h10 = s**3 - 2 * s**2 + s
    h01 = -2 * s**3 + 3 * s**2
    h11 = s**3 - s**2
    return h00 * vs[i] + h10 * h * tan(i) + h01 * vs[i + 1] + h11 * h * tan(i + 1)


def curve(v):
    """Turn a number, a callable or [(x, value), ...] control points into f(x)."""
    if callable(v):
        return v
    if isinstance(v, (int, float)):
        return lambda x: float(v)
    xs = [p[0] for p in v]
    ys = [p[1] for p in v]
    return lambda x: float(np.interp(x, xs, ys))


# ---------------------------------------------------------------- surfaces ---
class Limb:
    """A tube with varying cross-section.
    stations: (t, (cx, cy, cz), r_side, r_front, r_back, squareness)
    u is degrees around: 0 = front, 90 = outer side, 180 = back."""

    def __init__(self, stations, front=(0, -1, 0)):
        self.ts = [s[0] for s in stations]
        self.v = [list(s[1]) + list(s[2:6]) for s in stations]
        self.front = unit(vec(*front))

    def axis(self, t):
        e = 1e-3
        lo, hi = max(t - e, self.ts[0]), min(t + e, self.ts[-1])
        return unit(hermite(self.ts, self.v, hi)[:3] - hermite(self.ts, self.v, lo)[:3])

    def frame(self, t):
        q = hermite(self.ts, self.v, t)
        T = self.axis(t)
        F = unit(self.front - T * float(np.dot(self.front, T)))
        R = np.cross(T, F)
        if R[0] < 0 or (abs(R[0]) < 1e-6 and R[2] < 0):
            R = -R
        return q, T, F, R

    def P(self, t, u):
        q, T, F, R = self.frame(t)
        a = rad(u)
        n = 2.0 / max(q[6], 1.2)
        s, c = math.sin(a), math.cos(a)
        x = math.copysign(abs(s) ** n, s) * q[3]
        y = math.copysign(abs(c) ** n, c) * (q[4] if c > 0 else q[5])
        return q[:3] + R * x + F * y

    def C(self, t, u):
        return hermite(self.ts, self.v, t)[:3]

    def N(self, t, u):
        return _normal(self, t, u, 2e-3 * (1 if self.ts[-1] - self.ts[0] < 5 else 10), 1.0)


class Ball:
    """Ellipsoid patch. t = pitch degrees (0 = `out`, 90 = `up`),
    u = degrees sideways toward `side`."""

    def __init__(self, center, radii, out=(1, 0, 0), up=(0, 0, 1), side=(0, -1, 0), n=2.0):
        self.c = vec(*center)
        self.r = radii
        self.o, self.up, self.s = unit(out), unit(up), unit(side)
        self.n = n

    def P(self, t, u):
        a, b = rad(t), rad(u)
        d = vec(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
        k = (abs(d[0] / self.r[0]) ** self.n + abs(d[1] / self.r[1]) ** self.n
             + abs(d[2] / self.r[2]) ** self.n) ** (-1.0 / self.n)
        d = d * k
        return self.c + self.o * d[0] + self.up * d[1] + self.s * d[2]

    def C(self, t, u):
        return self.c

    def N(self, t, u):
        return _normal(self, t, u, 0.5, 0.5)


class Ray:
    """Re-parameterises a Limb by rays from a centre, so one plate can run over
    the closed top of a helmet. t = pitch (0 front, 90 top, 180 back), u = lateral."""

    def __init__(self, limb, center):
        self.l, self.c = limb, vec(*center)

    def _inside(self, p):
        l = self.l
        z = p[2]
        if z >= l.ts[-1] or z <= l.ts[0]:
            return False
        q = hermite(l.ts, l.v, z)
        d = p - q[:3]
        ry = q[4] if d[1] < 0 else q[5]
        return (abs(d[0] / q[3]) ** q[6] + abs(d[1] / ry) ** q[6]) < 1

    def P(self, t, u):
        a, b = rad(t), rad(u)
        d = vec(math.sin(b), -math.cos(a) * math.cos(b), math.sin(a) * math.cos(b))
        lo, hi = 0.0, 0.5
        for _ in range(26):
            m = (lo + hi) / 2
            if self._inside(self.c + d * m):
                lo = m
            else:
                hi = m
        return self.c + d * lo

    def C(self, t, u):
        return self.c

    def N(self, t, u):
        return _normal(self, t, u, 1.5, 1.5)


class Sculpt:
    """Another surface with a height function(t, u) added along its normal."""

    def __init__(self, base, fn):
        self.b, self.fn = base, fn

    def P(self, t, u):
        return self.b.P(t, u) + self.b.N(t, u) * self.fn(t, u)

    def C(self, t, u):
        return self.b.C(t, u)

    def N(self, t, u):
        return _normal(self, t, u, 2e-3, 1.0)


def _normal(s, t, u, et, eu):
    a = s.P(t + et, u) - s.P(t - et, u)
    b = s.P(t, u + eu) - s.P(t, u - eu)
    n = np.cross(a, b)
    if np.linalg.norm(n) < 1e-12:
        return unit(s.P(t, u) - s.C(t, u))
    n = unit(n)
    return n if np.dot(n, s.P(t, u) - s.C(t, u)) > 0 else -n


# ----------------------------------------------------------- mesh collector ---
class Mesh:
    """Collects parts; each vertex knows its bone, wear and distance to its rim."""

    def __init__(self):
        self.v, self.f, self.uv, self.m = [], [], [], []
        self.wear, self.rim, self.w = [], [], []
        self.mats = []

    def add(self, verts, faces, uvs, mat, bone, wear=None, rim=None, mirror=False):
        """uvs: per-face list of corner uvs, in metres."""
        verts = np.asarray(verts, float)
        n = len(verts)
        wear = [0.0] * n if wear is None else list(wear)
        rim = [1.0] * n if rim is None else list(rim)
        weights = bone if isinstance(bone, list) else [{bone: 1.0}] * n
        if mat not in self.mats:
            self.mats.append(mat)
        mi = self.mats.index(mat)
        for side in ((False, True) if mirror else (False,)):
            base = len(self.v)
            vv = verts * vec(-1, 1, 1) if side else verts
            self.v.extend(map(tuple, vv))
            for f, uv in zip(faces, uvs):
                f = [base + i for i in f]
                uv = list(uv)
                if side:
                    f.reverse()
                    uv = [(-a, b) for a, b in reversed(uv)]
                self.f.append(f)
                self.uv.append(uv)
                self.m.append(mi)
            self.wear.extend(wear)
            self.rim.extend(rim)
            self.w.extend([{_flip(k): x for k, x in d.items()} for d in weights] if side else weights)

    def build(self, name, materials):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(materials[m])
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        uvl = me.uv_layers.new(name="UVMap")
        uvl.data.foreach_set("uv", [c for f in self.uv for p in f for c in p])
        for nm, data in (("wear", self.wear), ("rim", self.rim)):
            at = me.attributes.new(nm, "FLOAT", "POINT")
            at.data.foreach_set("value", data)
        me.validate()
        me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        groups = {}
        for i, d in enumerate(self.w):
            for b, x in d.items():
                if x > 1e-3:
                    groups.setdefault(b, []).append((i, x))
        for b, lst in groups.items():
            g = ob.vertex_groups.new(name=b)
            for i, x in lst:
                g.add([i], x, "REPLACE")
        return ob


def _flip(b):
    if b.endswith(".L") or ".L." in b:
        return b.replace(".L", ".R")
    return b


def _orient(verts, faces, uvs, probe):
    """Flip winding if the first solid face disagrees with the outward direction."""
    for f in faces[: max(1, len(faces))]:
        p = [verts[i] for i in f]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        if np.linalg.norm(n) > 1e-12:
            c = sum(p) / len(p)
            if np.dot(n, probe(c, f)) < 0:
                return [list(reversed(f)) for f in faces], [list(reversed(u)) for u in uvs]
            break
    return faces, uvs


# ------------------------------------------------------------------ parts ---
def _rows(length, bev, step, extra):
    e = min(bev / length, 0.2)
    e2 = min(4.5 * bev / length, 0.33)
    n = max(2, int(round(length * (1 - 2 * e2) / (step * 1.55))))
    r = [0, e, e2] + [e2 + (1 - 2 * e2) * i / n for i in range(1, n)] + [1 - e2, 1 - e, 1]
    if bev >= 0.0035:
        r += [e * 0.35, 1 - e * 0.35]
    for x in extra:
        r.append(x)
    r = sorted(r)
    out = [r[0]]
    for x in r[1:]:
        if x - out[-1] > 0.08 * e:
            out.append(x)
    return out


def plate(M, s, T, U, off, th, mat, bone, T0=None, T1=None, U0=None, U1=None,
          h=None, bev=0.0035, step=0.026, lip=0.014, ea=(), eb=(), mirror=False, back=False):
    """Curved armour plate lying on surface `s`.
    T, U: ranges along/around. T0/T1(b) and U0/U1(a) reshape the four edges.
    off: gap to the surface, th: thickness, h(a, b): extra sculpted height."""
    t0, t1 = curve(T[0] if T0 is None else T0), curve(T[1] if T1 is None else T1)
    u0, u1 = curve(U[0] if U0 is None else U0), curve(U[1] if U1 is None else U1)

    def tu(a, b):
        return t0(b) + (t1(b) - t0(b)) * a, u0(a) + (u1(a) - u0(a)) * b

    def length(fix, along_a):
        pts = [s.P(*(tu(k / 12, fix) if along_a else tu(fix, k / 12))) for k in range(13)]
        return max(1e-3, sum(np.linalg.norm(pts[i + 1] - pts[i]) for i in range(12)))

    La, Lb = length(0.5, True), max(length(x, False) for x in (0.2, 0.5, 0.8))
    A, B = _rows(La, bev, step, ea), _rows(Lb, bev, step, eb)
    na, nb = len(A), len(B)
    top, low, wear, rim, uv = [], [], [], [], []
    for a in A:
        for b in B:
            t, u = tu(a, b)
            p, n = s.P(t, u), s.N(t, u)
            d = min(min(a, 1 - a) * La, min(b, 1 - b) * Lb)
            k = min(d / bev, 1.0)
            drop = min(bev, th * 0.7) * (1 - math.sqrt(max(0.0, 1 - (1 - k) ** 2)))
            hh = h(a, b) * float(smooth(0, 3 * bev, d)) if h else 0.0
            top.append(p + n * (off + th - drop + hh))
            low.append(p + n * off)
            wear.append(1.0 if d <= bev * 1.05 else 0.0)
            rim.append(d)
            uv.append((b * Lb, a * La))
    idx = lambda i, j: i * nb + j
    F, V = [], []
    for i in range(na - 1):
        for j in range(nb - 1):
            f = [idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)]
            F.append(f)
            V.append([uv[k] for k in f])
    ring = ([(0, j) for j in range(nb)] + [(i, nb - 1) for i in range(1, na)]
            + [(na - 1, j) for j in range(nb - 2, -1, -1)] + [(i, 0) for i in range(na - 2, 0, -1)])
    verts = list(top)
    prev = [idx(*r) for r in ring]
    cen = sum(top) / len(top)
    puv = [uv[k] for k in prev]

    def outward(i, j, d):
        x = -d if j == 0 else (d if j == nb - 1 else 0)
        y = -d if i == 0 else (d if i == na - 1 else 0)
        return x, y

    for stage in (0, 1):
        cur, cuv = [], []
        for r in ring:
            k = idx(*r)
            if stage == 0:
                p = low[k]
                e = outward(*r, th)
                w = 0.6
            else:
                a = min(max(A[r[0]], lip / La), 1 - lip / La) if lip / La < 0.5 else 0.5
                b = min(max(B[r[1]], lip / Lb), 1 - lip / Lb) if lip / Lb < 0.5 else 0.5
                t, u = tu(a, b)
                p = s.P(t, u) + s.N(t, u) * (off + min(th * 0.25, 0.002))
                e = outward(*r, th + lip)
                w = 0.0
            cur.append(len(verts))
            verts.append(p)
            wear.append(w)
            rim.append(0.0 if stage == 0 else 0.05)
            cuv.append((uv[k][0] + e[0], uv[k][1] + e[1]))
        for q in range(len(ring)):
            z = (q + 1) % len(ring)
            F.append([prev[q], prev[z], cur[z], cur[q]])
            V.append([puv[q], puv[z], cuv[z], cuv[q]])
        prev, puv = cur, cuv
    if back:
        base = len(verts)
        ia = [i for i in range(na) if lip / La < A[i] < 1 - lip / La][::2]
        ib = [j for j in range(nb) if lip / Lb < B[j] < 1 - lip / Lb][::2]
        for i in ia:
            for j in ib:
                verts.append(low[idx(i, j)] + (top[idx(i, j)] - low[idx(i, j)]) * 0.2)
                wear.append(0.0)
                rim.append(0.05)
        W = len(ib)
        for i in range(len(ia) - 1):
            for j in range(W - 1):
                f = [base + i * W + j, base + i * W + j + 1, base + (i + 1) * W + j + 1, base + (i + 1) * W + j]
                F.append(f)
                V.append([(-1 - B[ib[(k - base) % W]] * Lb, A[ia[(k - base) // W]] * La) for k in f])
    mid = idx(na // 2, nb // 2)
    tt, uu = tu(A[na // 2], B[nb // 2])
    nout = s.N(tt, uu)
    fm = (na // 2) * (nb - 1) + nb // 2 - 1
    p = [verts[i] for i in F[fm]]
    if np.dot(np.cross(p[2] - p[0], p[3] - p[1]), nout) < 0:
        F = [list(reversed(f)) for f in F]
        V = [list(reversed(q)) for q in V]
    M.add(verts, F, V, mat, bone, wear, rim, mirror)
    return tu


def grid_tube(M, rings, mat, bone, closed_ends=(True, True), wear=None, mirror=False, weights=None):
    """Skin a list of equal-size closed rings with quads."""
    n = len(rings[0])
    verts = [np.asarray(p, float) for r in rings for p in r]
    F, V = [], []
    acc = 0.0
    per = max(sum(np.linalg.norm(r[(i + 1) % n] - r[i]) for i in range(n)) for r in
              [[np.asarray(p, float) for p in rr] for rr in rings])
    for i in range(len(rings) - 1):
        d = float(np.mean([np.linalg.norm(np.asarray(rings[i + 1][k]) - np.asarray(rings[i][k])) for k in range(0, n, max(1, n // 6))]))
        for j in range(n):
            k = (j + 1) % n
            F.append([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j])
            V.append([(per * j / n, acc), (per * (j + 1) / n, acc), (per * (j + 1) / n, acc + d), (per * j / n, acc + d)])
        acc += d
    wr = [0.0] * len(verts) if wear is None else [w for w in wear for _ in range(n)]
    ws = [bone] * 0 if weights is None else [w for w in weights for _ in range(n)]
    for end, flag in ((0, closed_ends[0]), (len(rings) - 1, closed_ends[1])):
        if not flag:
            continue
        ids = list(range(end * n, end * n + n))
        c = sum(verts[i] for i in ids) / n
        verts.append(c)
        wr.append(0.0)
        if weights is not None:
            ws.append(weights[end])
        ci = len(verts) - 1
        ax = unit(verts[ids[0]] - c)
        rr = np.linalg.norm(verts[ids[0]] - c)
        base = (per * 0.5, -rr * 1.5 if end == 0 else acc + rr * 1.5)
        pt = lambda j: (base[0] + rr * math.cos(2 * math.pi * j / n), base[1] + rr * math.sin(2 * math.pi * j / n))
        for j in range(0, n, 2):
            k, l = (j + 1) % n, (j + 2) % n
            f = [ids[j], ci, ids[l], ids[k]] if end == 0 else [ids[j], ids[k], ids[l], ci]
            q = [pt(j), base, pt(j + 2), pt(j + 1)] if end == 0 else [pt(j), pt(j + 1), pt(j + 2), base]
            F.append(f)
            V.append(q)
    a = [verts[i] for i in F[0]]
    c = sum(verts[:n]) / n * 0.5 + sum(verts[n:2 * n]) / n * 0.5
    if np.dot(np.cross(a[2] - a[0], a[3] - a[1]), sum(a) / 4 - c) < 0:
        F = [list(reversed(f)) for f in F]
        V = [list(reversed(q)) for q in V]
    M.add(verts, F, V, mat, bone if weights is None else ws, wr, None, mirror)


def path_points(pts, n):
    pts = [np.asarray(p, float) for p in pts]
    d = [0.0]
    for i in range(1, len(pts)):
        d.append(d[-1] + np.linalg.norm(pts[i] - pts[i - 1]))
    return [hermite(d, pts, d[-1] * i / (n - 1)) for i in range(n)]


def tube(M, pts, r, mat, bone, seg=10, n=None, ribs=0, rib_depth=0.18, mirror=False, weights=None, caps=(True, True)):
    """Cable / hose along a smooth path. `ribs` gives a corrugated hose."""
    n = n or max(8, len(pts) * 5)
    if ribs:
        n = ribs * 4 + 1
    P = path_points(pts, n)
    rf = curve(r)
    ref = None
    rings = []
    for i, p in enumerate(P):
        T = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        if ref is None:
            ref = unit(np.cross(T, vec(0.3, 0.9, 0.2)))
        ref = unit(ref - T * np.dot(ref, T))
        q = np.cross(T, ref)
        k = rf(i / (n - 1))
        if ribs:
            k *= 1 + (rib_depth if i % 4 in (1, 2) else -rib_depth * 0.4)
        rings.append([p + (ref * math.cos(2 * math.pi * j / seg) + q * math.sin(2 * math.pi * j / seg)) * k for j in range(seg)])
    ws = None
    if weights:
        ws = [weights(i / (n - 1)) for i in range(n)]
    grid_tube(M, rings, mat, bone, caps, mirror=mirror, weights=ws)


def lathe(M, prof, origin, axis, mat, bone, seg=20, mirror=False, scale=(1, 1), ref=(0, 0, 1), wear=True, caps=(True, True)):
    """Turned part. prof: [(radius, height), ...] from base to tip."""
    o, ax = np.asarray(origin, float), unit(axis)
    ref = vec(*ref)
    if abs(np.dot(ref, ax)) > 0.95:
        ref = vec(0, 1, 0)
    x = unit(ref - ax * np.dot(ref, ax))
    y = np.cross(ax, x)
    P, W = [], []
    for i, (r, h) in enumerate(prof):
        prv = prof[i - 1] if i else prof[i]
        nxt = prof[i + 1] if i + 1 < len(prof) else prof[i]
        a, b = vec(r - prv[0], h - prv[1]), vec(nxt[0] - r, nxt[1] - h)
        corner = 0.0
        if np.linalg.norm(a) > 1e-9 and np.linalg.norm(b) > 1e-9:
            corner = 1.0 if np.dot(unit(a), unit(b)) < 0.8 else 0.0
        if corner and np.cross(np.append(a, 0), np.append(b, 0))[2] > 0:
            k = min(0.0012, 0.35 * np.linalg.norm(a), 0.35 * np.linalg.norm(b))
            P += [vec(r, h) - unit(a) * k, vec(r, h) + unit(b) * k]
            W += [1.0, 1.0]
        elif corner:
            k = min(0.0006, 0.3 * np.linalg.norm(a), 0.3 * np.linalg.norm(b))
            P += [vec(r, h) - unit(a) * k, vec(r, h) + unit(b) * k]
            W += [0.0, 0.0]
        else:
            P.append(vec(r, h))
            W.append(0.0)
    rings = [[o + ax * h + (x * math.cos(2 * math.pi * j / seg) * scale[0] + y * math.sin(2 * math.pi * j / seg) * scale[1]) * max(r, 1e-4)
              for j in range(seg)] for r, h in P]
    grid_tube(M, rings, mat, bone, caps, W if wear else None, mirror)


def bm_part(M, bm, mat, bone, mirror=False, wear_edges=True):
    """Add a bmesh, box-projecting its UVs and marking small bevel faces as worn."""
    bm.normal_update()
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    verts = [np.array(v.co) for v in bm.verts]
    lay = bm.faces.layers.int.get("bev")
    wear = [0.0] * len(verts)
    F, V = [], []
    for f in bm.faces:
        ids = [v.index for v in f.verts]
        n = f.normal
        k = max(range(3), key=lambda i: abs(n[i]))
        s = 1 if n[k] >= 0 else -1
        o = [i for i in range(3) if i != k]
        F.append(ids)
        V.append([(verts[i][o[0]] * s + 10 * k, verts[i][o[1]] + 5 * s) for i in ids])
        if wear_edges and lay is not None and f[lay]:
            for i in ids:
                wear[i] = 1.0
    M.add(verts, F, V, mat, bone, wear, None, mirror)
    bm.free()


def box(M, frame, size, mat, bone, bev=0.004, seg=2, taper=(1, 1), puff=0.0, cuts=0, mirror=False, shift=(0, 0)):
    """Bevelled box in a local frame (origin, x, y, z). size along x, y, z.
    taper scales the +z end; puff bulges it for soft goods."""
    o, X, Y, Z = frame
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    lay = bm.faces.layers.int.new("bev")
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        k = v.co.z + 0.5
        v.co.x *= 1 + (taper[0] - 1) * k
        v.co.y *= 1 + (taper[1] - 1) * k
        v.co.x += shift[0] * k
        v.co.y += shift[1] * k
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.normal_update()
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > rad(35)]
    r = bmesh.ops.bevel(bm, geom=sharp, offset=min(bev, min(size) * 0.45), segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
    for f in r["faces"]:
        f[lay] = 1
    for v in bm.verts:
        c = v.co
        if puff:
            a, b, d = 2 * c.x / size[0], 2 * c.y / size[1], 2 * c.z / size[2]
            c.x += puff * a * max(0, 1 - b * b) * max(0, 1 - d * d)
            c.y += puff * b * max(0, 1 - a * a) * max(0, 1 - d * d)
            c.z += puff * d * max(0, 1 - a * a) * max(0, 1 - b * b)
        p = np.asarray(o) + np.asarray(X) * c.x + np.asarray(Y) * c.y + np.asarray(Z) * c.z
        v.co = Vector(p)
    if np.dot(np.cross(X, Y), Z) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm_part(M, bm, mat, bone, mirror)


def on(s, t, u, off=0.0, up=None, roll=0.0):
    """Frame sitting on a surface: x across, y up, z out of the surface."""
    p, n = s.P(t, u), s.N(t, u)
    up = vec(0, 0, 1) if up is None else np.asarray(up, float)
    y = unit(up - n * np.dot(up, n))
    x = np.cross(y, n)
    if roll:
        c, k = math.cos(rad(roll)), math.sin(rad(roll))
        x, y = x * c + y * k, y * c - x * k
    return p + n * off, x, y, n


def bolt(M, s, t, u, off, r, mat, bone, mirror=False, seg=8):
    p, x, y, n = on(s, t, u, off)
    lathe(M, [(r * 1.0, -0.001), (r * 1.0, r * 0.35), (r * 0.72, r * 0.75), (r * 0.3, r * 0.8)], p, n, mat, bone, seg, mirror, wear=False)


def strap(M, pts, nrm, width, th, mat, bone, n=None, mirror=False, weights=None):
    """Flat band through points with given normals (leather, webbing)."""
    n = n or max(6, len(pts) * 4)
    P, N = path_points(pts, n), [unit(q) for q in path_points(nrm, n)]
    rings = []
    b = min(th * 0.4, width * 0.2)
    for i in range(n):
        T = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        N_ = unit(N[i] - T * np.dot(N[i], T))
        X = np.cross(T, N_)
        w = width / 2
        sec = [(-w, 0), (-w, th - b), (-w + b, th), (-w * 0.4, th * 1.08), (w * 0.4, th * 1.08), (w - b, th), (w, th - b), (w, 0)]
        rings.append([P[i] + X * a + N_ * c for a, c in sec])
    ws = [weights(i / (n - 1)) for i in range(n)] if weights else None
    grid_tube(M, rings, mat, bone, (True, True), None, mirror, ws)


def surf_strap(M, s, tus, off, width, th, mat, bone, n=None, mirror=False, weights=None):
    k = max(10, len(tus) * 6)
    d = [i / (len(tus) - 1) for i in range(len(tus))]
    tt = [hermite(d, [vec(*q) for q in tus], i / (k - 1)) for i in range(k)]
    of = curve(off)
    strap(M, [s.P(*q) + s.N(*q) * of(i / (k - 1)) for i, q in enumerate(tt)], [s.N(*q) for q in tt], width, th, mat, bone, n or k, mirror, weights)


def loft(s, t0, t1, n, seg=20, off=0.0):
    return [[s.P(t0 + (t1 - t0) * i / (n - 1), 360 * j / seg) + (s.N(t0 + (t1 - t0) * i / (n - 1), 360 * j / seg) * off if off else 0)
             for j in range(seg)] for i in range(n)]


# -------------------------------------------------------------- materials ---
class Nodes:
    """Tiny expression layer over shader nodes."""

    def __init__(self, tree):
        self.t = tree
        self.geo = self.n("ShaderNodeNewGeometry")
        self.pos = self.geo.outputs["Position"]

    def n(self, kind, **props):
        x = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(x, k, v)
        return x

    def put(self, sock, v):
        if hasattr(v, "is_output"):
            self.t.links.new(v, sock)
        elif sock.type == "RGBA" and len(v) == 3:
            sock.default_value = (*v, 1)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        x = self.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            self.put(x.inputs[i], v)
        return x.outputs[0]

    def add(self, a, b): return self.math("ADD", a, b)
    def sub(self, a, b): return self.math("SUBTRACT", a, b)
    def mul(self, a, b): return self.math("MULTIPLY", a, b)
    def mx(self, a, b): return self.math("MAXIMUM", a, b)
    def mn(self, a, b): return self.math("MINIMUM", a, b)
    def inv(self, a): return self.math("SUBTRACT", 1.0, a)

    def step(self, e0, e1, x):
        m = self.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.put(m.inputs[0], x)
        m.inputs[1].default_value, m.inputs[2].default_value = min(e0, e1), max(e0, e1)
        m.inputs[3].default_value, m.inputs[4].default_value = (0, 1) if e0 < e1 else (1, 0)
        return m.outputs[0]

    def mix(self, f, a, b):
        x = self.n("ShaderNodeMix", data_type="RGBA")
        ins = [s for s in x.inputs if s.enabled]
        self.put(ins[0], f)
        self.put(ins[1], a)
        self.put(ins[2], b)
        return [s for s in x.outputs if s.enabled][0]

    def lerp(self, f, a, b):
        return self.add(self.mul(self.inv(f), a), self.mul(f, b))

    def coords(self, scale=(1, 1, 1), rot=(0, 0, 0), src=None):
        m = self.n("ShaderNodeMapping")
        self.put(m.inputs["Vector"], src or self.pos)
        m.inputs["Scale"].default_value = scale
        m.inputs["Rotation"].default_value = [rad(r) for r in rot]
        return m.outputs[0]

    def noise(self, scale, detail=4, rough=0.55, vec=None, dist=0.0):
        x = self.n("ShaderNodeTexNoise")
        self.put(x.inputs["Vector"], vec or self.pos)
        x.inputs["Scale"].default_value = scale
        x.inputs["Detail"].default_value = detail
        x.inputs["Roughness"].default_value = rough
        x.inputs["Distortion"].default_value = dist
        return x.outputs[0]

    def voronoi(self, scale, feature="F1", vec=None):
        x = self.n("ShaderNodeTexVoronoi", feature=feature)
        self.put(x.inputs["Vector"], vec or self.pos)
        x.inputs["Scale"].default_value = scale
        return x.outputs["Distance"]

    def attr(self, name):
        return self.n("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]

    def ao(self, dist):
        x = self.n("ShaderNodeAmbientOcclusion", samples=12)
        x.inputs["Distance"].default_value = dist
        return x.outputs["AO"]

    def xyz(self, v=None):
        x = self.n("ShaderNodeSeparateXYZ")
        self.put(x.inputs[0], v or self.pos)
        return x.outputs

    def scratches(self, amount):
        """Fine directional scratches in three crossing directions."""
        out = None
        for i, (rot, sc) in enumerate((((20, 35, 10), (260, 9, 9)), ((-50, 10, 70), (9, 300, 9)), ((75, -30, 40), (9, 9, 240)))):
            s = self.step(0.70, 0.76, self.noise(1.0, 2, 0.5, self.coords(sc, rot)))
            m = self.step(0.50, 0.66, self.noise(7 + 2 * i, 2, 0.5, self.coords((1, 1, 1), (0, 0, 40 * i))))
            s = self.mul(s, m)
            out = s if out is None else self.mx(out, s)
        return self.mul(out, amount)


def material(name, fn, atlas):
    """fn(Nodes) -> dict(color, metal, rough, emit, height[, strength])."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    N = Nodes(t)
    d = fn(N)
    out = N.n("ShaderNodeOutputMaterial")
    pr = N.n("ShaderNodeBsdfPrincipled")
    N.put(pr.inputs["Base Color"], d["color"])
    N.put(pr.inputs["Metallic"], d.get("metal", 0.0))
    N.put(pr.inputs["Roughness"], d.get("rough", 0.5))
    if "emit" in d:
        N.put(pr.inputs["Emission Color"], d["emit"])
        pr.inputs["Emission Strength"].default_value = d.get("power", 1.0)
    if "height" in d:
        b = N.n("ShaderNodeBump")
        b.inputs["Strength"].default_value = d.get("strength", 1.0)
        b.inputs["Distance"].default_value = 1.0
        N.put(b.inputs["Height"], d["height"])
        t.links.new(b.outputs[0], pr.inputs["Normal"])
        plain = N.n("ShaderNodeBsdfDiffuse")
        t.links.new(b.outputs[0], plain.inputs["Normal"])
    else:
        plain = N.n("ShaderNodeBsdfDiffuse")
    flat = N.n("ShaderNodeBsdfDiffuse")
    t.links.new(pr.outputs[0], out.inputs[0])
    em = N.n("ShaderNodeEmission")
    m["atlas"] = atlas
    CHANNELS[m.name] = dict(tree=t, out=out, pr=pr, em=em, d=d, normal=plain, ao=flat)
    return m


CHANNELS = {}


def _route(mats, ch):
    for m in mats:
        c = CHANNELS[m.name]
        t, d = c["tree"], c["d"]
        if ch in ("normal", "ao"):
            t.links.new(c[ch].outputs[0], c["out"].inputs[0])
            continue
        v = d.get(ch, (0, 0, 0) if ch == "emit" else 0.0 if ch == "metal" else 0.5)
        s = c["em"].inputs["Color"]
        for l in list(s.links):
            t.links.remove(l)
        if hasattr(v, "is_output"):
            t.links.new(v, s)
        else:
            s.default_value = (v, v, v, 1) if isinstance(v, (int, float)) else (*v[:3], 1)
        t.links.new(c["em"].outputs[0], c["out"].inputs[0])


# ----------------------------------------------------------------- baking ---
def new_scene(name):
    """Work in a fresh scene so nothing in the open .blend is touched."""
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    CHANNELS.clear()
    sc = bpy.data.scenes.new(name)
    bpy.context.window.scene = sc
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.world = bpy.data.worlds.new(name + "_world")
    return sc


def select(*obs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def pack_uvs(ob, margin):
    select(ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")


def bake_atlas(ob, name, size, out_dir, ao_samples=32):
    """Bake every procedural material on `ob` to one PBR texture set."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.use_denoising = False
    sc.render.bake.margin = max(4, size // 170)
    sc.render.bake.use_clear = True
    mats = list(ob.data.materials)
    select(ob)
    raw = {}
    for ch, samples in (("color", 5), ("metal", 3), ("rough", 3), ("emit", 1), ("normal", 5), ("ao", ao_samples)):
        im = bpy.data.images.new("%s_%s" % (name, ch), size, size, float_buffer=(ch != "color"), alpha=False)
        im.colorspace_settings.name = "sRGB" if ch == "color" else "Non-Color"
        for m in mats:
            t = m.node_tree
            n = t.nodes.get("BAKE") or t.nodes.new("ShaderNodeTexImage")
            n.name = "BAKE"
            n.image = im
            t.nodes.active = n
        _route(mats, ch)
        sc.cycles.samples = samples
        if ch == "normal":
            bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
        elif ch == "ao":
            bpy.ops.object.bake(type="AO")
        else:
            bpy.ops.object.bake(type="EMIT")
        px = np.empty(size * size * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        raw[ch] = px.reshape(-1, 4)
        bpy.data.images.remove(im)
        log("baked", name, ch)
    ao = np.clip(raw["ao"][:, 0:1], 0, 1)
    orm = np.concatenate([ao, np.clip(raw["rough"][:, 0:1], 0.04, 1), np.clip(raw["metal"][:, 0:1], 0, 1), np.ones_like(ao)], 1)
    col = raw["color"].copy()
    col[:, :3] *= 0.72 + 0.28 * ao
    emit = raw["emit"].copy()
    lin = np.clip(emit[:, :3], 0, 1)
    emit[:, :3] = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    res = {}
    for key, data, cs in (("basecolor", col, "sRGB"), ("orm", orm, "Non-Color"), ("normal", raw["normal"], "Non-Color"), ("emissive", emit, "sRGB")):
        im = bpy.data.images.new("%s_%s" % (name, key), size, size, alpha=False)
        im.colorspace_settings.name = cs
        data[:, 3] = 1
        im.pixels.foreach_set(data.astype(np.float32).ravel())
        im.filepath_raw = os.path.join(out_dir, "%s_%s.png" % (name, key))
        im.file_format = "PNG"
        im.save()
        im.pack()
        res[key] = im
    return res


def baked_material(name, tex, glow):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    pr = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")

    def img(i):
        n = t.nodes.new("ShaderNodeTexImage")
        n.image = i
        return n.outputs[0]

    t.links.new(img(tex["basecolor"]), pr.inputs["Base Color"])
    sep = t.nodes.new("ShaderNodeSeparateColor")
    t.links.new(img(tex["orm"]), sep.inputs[0])
    t.links.new(sep.outputs[1], pr.inputs["Roughness"])
    t.links.new(sep.outputs[2], pr.inputs["Metallic"])
    nm = t.nodes.new("ShaderNodeNormalMap")
    t.links.new(img(tex["normal"]), nm.inputs["Color"])
    t.links.new(nm.outputs[0], pr.inputs["Normal"])
    if glow:
        t.links.new(img(tex["emissive"]), pr.inputs["Emission Color"])
        pr.inputs["Emission Strength"].default_value = glow
    g = bpy.data.node_groups.get("glTF Material Output") or bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    if not len(g.interface.items_tree):
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    gn = t.nodes.new("ShaderNodeGroup")
    gn.node_tree = g
    t.links.new(sep.outputs[0], gn.inputs[0])
    return m


# ---------------------------------------------------------------- rigging ---
def make_rig(name, joints, extra=()):
    """Fit Rigify's human meta-rig to `joints`, generate the control rig.
    joints: {bone: (head, tail)} for the centre and .L side; .R is mirrored.
    extra: [(name, parent, head, tail)] simple deform bones."""
    import addon_utils
    addon_utils.enable("rigify", default_set=True)
    bpy.ops.object.armature_human_metarig_add()
    meta = bpy.context.object
    meta.name = name + "_metarig"
    bpy.ops.object.mode_set(mode="EDIT")
    eb = meta.data.edit_bones
    if "face" in eb:
        for b in list(eb["face"].children_recursive) + [eb["face"]]:
            eb.remove(b)
    connected = [b.name for b in eb if b.use_connect]
    for b in eb:
        b.use_connect = False
    for k, (h, t) in joints.items():
        for s in (1, -1):
            kk = k if s == 1 else _flip(k)
            if s == -1 and kk == k:
                continue
            if kk in eb:
                eb[kk].head = Vector((h[0] * s, h[1], h[2]))
                eb[kk].tail = Vector((t[0] * s, t[1], t[2]))
    for n in connected:
        if n in eb and eb[n].parent and (eb[n].head - eb[n].parent.tail).length < 1e-5:
            eb[n].use_connect = True
    for nm, par, h, t in extra:
        b = eb.new(nm)
        b.head, b.tail = Vector(h), Vector(t)
        b.parent = eb[par]
    bpy.ops.object.mode_set(mode="OBJECT")
    for nm, *_ in extra:
        meta.pose.bones[nm].rigify_type = "basic.super_copy"
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.rigify_generate()
    if bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    rig = meta.data.rigify_target_rig
    rig.name = name + "_rig"
    meta.hide_render = True
    meta.hide_set(True)
    log("rig:", len(rig.data.bones), "bones,", sum(b.use_deform for b in rig.data.bones), "deform")
    return rig


def bind(ob, rig):
    names = {b.name for b in rig.data.bones if b.use_deform}
    bad = [g.name for g in ob.vertex_groups if g.name not in names]
    if bad:
        raise RuntimeError("weights on missing bones: %s" % bad)
    ob.parent = rig
    m = ob.modifiers.new("Armature", "ARMATURE")
    m.object = rig


def export_glb(path, rig, meshes):
    import addon_utils
    addon_utils.enable("io_scene_gltf2", default_set=True)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    obs = list(meshes) + ([rig] if rig else [])
    select(*obs)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_yup=True,
                              export_apply=False, export_skins=bool(rig), export_def_bones=bool(rig),
                              export_animations=False, export_tangents=False, export_image_format="JPEG",
                              export_image_quality=90, export_materials="EXPORT", export_attributes=False,
                              export_vertex_color="NONE") if bpy.app.version >= (4, 3, 0) else \
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_yup=True,
                                  export_apply=False, export_skins=bool(rig), export_def_bones=bool(rig),
                                  export_animations=False, export_tangents=False, export_image_format="JPEG",
                                  export_image_quality=90, export_materials="EXPORT", export_attributes=False)
    log("exported", path, "%.1f MB" % (os.path.getsize(path) / 1e6))
