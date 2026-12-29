# ============================================================================
#  KIT - shared modelling, material, baking, rigging and export helpers
#  Front of every character is -Y, up is +Z, +X is the character's left.
# ============================================================================
import bpy, bmesh, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon, normal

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


def soft(*pts):
    """Like a list of control points, but flowing smoothly through them."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return lambda x: float(hermite(xs, ys, x))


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
        self.fixed = False                                              # True: never swap sides, for blades that lie across the body

    def axis(self, t):
        e = 1e-3
        lo, hi = max(t - e, self.ts[0]), min(t + e, self.ts[-1])
        return unit(hermite(self.ts, self.v, hi)[:3] - hermite(self.ts, self.v, lo)[:3])

    def frame(self, t):
        q = hermite(self.ts, self.v, t)
        T = self.axis(t)
        F = unit(self.front - T * float(np.dot(self.front, T)))
        R = np.cross(T, F)
        if not self.fixed and (R[0] < 0 or (abs(R[0]) < 1e-6 and R[2] < 0)):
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


class Flat:
    """A plane as a surface: t = metres up, u = metres across, from a frame."""

    def __init__(self, frame, bow=0.0):
        self.o, self.x, self.y, self.z = [np.asarray(v, float) for v in frame]
        self.bow = bow

    def P(self, t, u):
        return self.o + self.x * u + self.y * t - self.z * self.bow * u * u

    def C(self, t, u):
        return self.P(t, u) - self.z

    def N(self, t, u):
        return unit(self.z + self.x * 2 * self.bow * u)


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
    """Collects parts; each corner knows its texture position and sculpt canvas."""

    def __init__(self):
        self.v, self.f, self.uv, self.m, self.d = [], [], [], [], []
        self.wear, self.w = [], []
        self.mats = []
        self.density = 1.0
        self.fine = 1.0                             # < 1 spends more polygons on every plate

    def add(self, verts, faces, uvs, mat, bone, wear=None, mirror=False, canvas=None):
        """uvs: per-face corner uvs in metres.
        canvas: (ids for the two sides, per-face corner canvas pixels)."""
        verts = np.asarray(verts, float)
        n = len(verts)
        turn = looks_inward(verts, faces)
        if turn.any():                                                        # turn them round: they would bake dark
            faces = [list(f)[::-1] if t else f for f, t in zip(faces, turn)]
            uvs = [list(q)[::-1] if t else q for q, t in zip(uvs, turn)]
            if canvas:
                canvas = (canvas[0], [list(q)[::-1] if t else q for q, t in zip(canvas[1], turn)])
        wear = [0.0] * n if wear is None else list(wear)
        weights = bone if isinstance(bone, list) else [{bone: 1.0}] * n
        if mat not in self.mats:
            self.mats.append(mat)
        mi, k = self.mats.index(mat), self.density
        for side in ((True,) if mirror == "R" else (False, True) if mirror else (False,)):
            base = len(self.v)
            vv = verts * vec(-1, 1, 1) if side else verts
            self.v.extend(map(tuple, vv))
            cid = canvas[0][1 if side else 0] if canvas else -1
            for q, (f, uv) in enumerate(zip(faces, uvs)):
                f = [base + i for i in f]
                uv = [(a * k, b * k) for a, b in uv]
                cv = list(canvas[1][q]) if canvas else [(0, 0)] * len(f)
                if side:
                    f.reverse()
                    cv.reverse()
                    uv = [(-a, b) for a, b in reversed(uv)]
                self.f.append(f)
                self.uv.append(uv)
                self.d.append((cid, cv))
                self.m.append(mi)
            self.wear.extend(wear)
            self.w.extend([{_flip(k_): x for k_, x in d.items()} for d in weights] if side else weights)

    def build(self, name, materials):
        """One object per texture set: {atlas: object}."""
        out = {}
        if not getattr(self, "apart", False):
            unflicker([self])
        for atlas in sorted({materials[m]["atlas"] for m in self.mats}):
            mats = [m for m in self.mats if materials[m]["atlas"] == atlas]
            remap = {self.mats.index(m): i for i, m in enumerate(mats)}
            fs = [i for i, m in enumerate(self.m) if m in remap]
            used = sorted({v for i in fs for v in self.f[i]})
            new = {v: i for i, v in enumerate(used)}
            me = bpy.data.meshes.new(name + "_" + atlas)
            me.from_pydata([self.v[v] for v in used], [], [[new[v] for v in self.f[i]] for i in fs])
            for m in mats:
                me.materials.append(materials[m])
            me.polygons.foreach_set("material_index", [remap[self.m[i]] for i in fs])
            me.polygons.foreach_set("use_smooth", [True] * len(fs))
            uvl = me.uv_layers.new(name="UVMap")
            uvl.data.foreach_set("uv", [c for i in fs for p in self.uv[i] for c in p])
            dl = me.uv_layers.new(name="Detail")
            dl.data.foreach_set("uv", [c for i in fs for p in self.d[i][1] for c in p])
            me.uv_layers.active = me.uv_layers["UVMap"]
            me.attributes.new("cid", "INT", "FACE").data.foreach_set("value", [self.d[i][0] for i in fs])
            me.attributes.new("wear", "FLOAT", "POINT").data.foreach_set("value", [self.wear[v] for v in used])
            me.update()
            ob = bpy.data.objects.new(me.name, me)
            bpy.context.collection.objects.link(ob)
            groups = {}
            for v in used:
                for b, x in self.w[v].items():
                    if x > 1e-3:
                        groups.setdefault(b, []).append((new[v], x))
            for b, lst in groups.items():
                g = ob.vertex_groups.new(name=b)
                for i, x in lst:
                    g.add([i], x, "REPLACE")
            out[atlas] = ob
        return out


def looks_inward(verts, faces):
    """Faces of closed loose pieces that were wound the wrong way round (their volume comes out negative)."""
    if len(faces) < 4:
        return np.zeros(len(faces), bool)
    _, ids = np.unique(np.round(verts * 1e6).astype(np.int64), axis=0, return_inverse=True)
    n = np.array([len(f) for f in faces])
    end = np.cumsum(n)
    first = end - n
    raw = np.concatenate([np.asarray(f, int) for f in faces])
    c = ids.ravel()[raw]
    nxt = np.arange(len(c)) + 1
    nxt[end - 1] = first
    lab, own = np.arange(int(c.max()) + 1), np.repeat(np.arange(len(faces)), n)
    while True:                                                               # loose pieces: joined through shared corners
        low = np.minimum.reduceat(lab[c], first)
        new = lab.copy()
        np.minimum.at(new, c, low[own])
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    piece = lab[c[first]]
    a, b = c, c[nxt]
    k = len(lab)
    fwd, rev = a * k + b, b * k + a
    u, cnt = np.unique(fwd, return_counts=True)
    ok = (a == b) | ((cnt[np.searchsorted(u, fwd)] == 1) & np.isin(rev, u))
    shut = np.bincount(piece[own], ~ok, k) == 0
    o = np.zeros((k, 3))
    o[piece] = verts[raw[first]]
    o = o[piece][own]
    vol = np.bincount(piece[own], np.einsum("ij,ij->i", verts[raw[first]][own] - o, np.cross(verts[raw] - o, verts[raw[nxt]] - o)), k)
    return (shut & (vol < -1e-13))[piece]


def unflicker(meshes, tol=3e-5, lift=2.5e-4):
    """Two parts whose faces lie in exactly the same plane fight for the same pixels (they flicker in a game and bake
    black). Finds every such overlap between loose parts and lifts the smaller face by a hair."""
    P, base, tri, grp, own = [], 0, [], [], []
    for n, M in enumerate(meshes):
        if not M.v:
            continue
        up = list(range(len(M.v)))                                            # loose parts: joined through shared corners
        def root(i):
            while up[i] != i:
                up[i] = up[up[i]]
                i = up[i]
            return i
        for f in M.f:
            r = root(f[0])
            for i in f[1:]:
                q = root(i)
                if q != r:
                    up[q] = r
        for f in M.f:
            r = base + root(f[0])
            if len(f) <= 4:
                t = [(f[0], f[1], f[2])] + ([(f[0], f[2], f[3])] if len(f) == 4 else [])
            else:
                pts = [Vector(M.v[i]) for i in f]
                t = [tuple(f[i] for i in q) for q in tessellate_polygon([pts])]
                nn = normal(pts)
                t = [q if (Vector(M.v[q[1]]) - Vector(M.v[q[0]])).cross(Vector(M.v[q[2]]) - Vector(M.v[q[0]])).dot(nn) >= 0 else q[::-1] for q in t]
            for q in t:
                tri.append([base + i for i in q])
                own.append(r)
        P.append(np.array(M.v, float))
        base += len(M.v)
    if not tri:
        return 0
    P, T, own = np.concatenate(P), np.array(tri), np.array(own)
    size = float(np.max(P.max(0) - P.min(0)))
    tol, lift = tol * size, lift * size
    A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    N = np.cross(B - A, C - A)
    L = np.linalg.norm(N, axis=1)
    ok = L > (4 * tol) ** 2
    T, own, A, B, C, N, L = T[ok], own[ok], A[ok], B[ok], C[ok], N[ok] / L[ok][:, None], L[ok]
    D = np.einsum("ij,ij->i", N, (A + B + C) / 3)
    key = np.round(N * 400).astype(np.int64)
    key = (key[:, 0] + 500) * 1000003 + (key[:, 1] + 500) * 1009 + key[:, 2] + 500
    order = np.lexsort((D, key))
    cut = np.flatnonzero((np.diff(key[order]) != 0) | (np.diff(D[order]) > tol)) + 1
    move, found = {}, 0
    for c in np.split(order, cut):
        if len(c) < 2 or (own[c] == own[c[0]]).all():
            continue
        n = N[c[0]]
        u = np.cross(n, (0, 0, 1.0) if abs(n[2]) < .9 else (1.0, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        Q = np.stack([np.stack([X[c] @ u, X[c] @ v], 1) for X in (A, B, C)], 1)                   # triangles in the plane
        ids, g = np.unique(own[c], return_inverse=True)
        lo, hi = np.full((len(ids), 2), 1e9), np.full((len(ids), 2), -1e9)
        np.minimum.at(lo, g, Q.min(1)), np.maximum.at(hi, g, Q.max(1))
        area = np.bincount(g, L[c])
        gap, hits = 8 * tol, {}
        by = np.argsort(lo[:, 0])
        for k, a in enumerate(by):
            m = by[k + 1:][: np.searchsorted(lo[by[k + 1:], 0], hi[a, 0] - gap)]
            m = m[(lo[m, 1] < hi[a, 1] - gap) & (hi[m, 1] > lo[a, 1] + gap)]
            for b in m:
                ia, ib = np.flatnonzero(g == a), np.flatnonzero(g == b)
                ia = ia[((Q[ia].min(1) < hi[b] - gap) & (Q[ia].max(1) > lo[b] + gap)).all(1)]
                ib = ib[((Q[ib].min(1) < hi[a] - gap) & (Q[ib].max(1) > lo[a] + gap)).all(1)]
                if not len(ia) or not len(ib):
                    continue
                ia, ib = (x.ravel() for x in np.meshgrid(ia[:600], ib[:600], indexing="ij"))
                X, Y = Q[ia], Q[ib]
                both = np.abs(D[c][ia] - D[c][ib]) < 2 * tol
                for Z in (X, Y):                                              # no line keeps them apart: they overlap
                    for e in range(3):
                        d = Z[:, (e + 1) % 3] - Z[:, e]
                        w = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1), 1e-12)[:, None]
                        x, y = np.einsum("nij,nj->ni", X, w), np.einsum("nij,nj->ni", Y, w)
                        both &= (x.max(1) > y.min(1) + gap) & (y.max(1) > x.min(1) + gap)
                if both.any():
                    s, t = (a, b) if (area[a], a) < (area[b], b) else (b, a)
                    hits.setdefault(s, []).append(t)                          # s, the smaller one, goes above t
                    found += 1
        level = {}
        for s in sorted({*hits, *(t for q in hits.values() for t in q)}, key=lambda q: (-area[q], -q)):
            level[s] = min(5, 1 + max((level.get(t, 0) for t in hits.get(s, ())), default=-1))
            if level[s]:
                for i in np.unique(T[c[g == s]]):
                    move.setdefault(int(i), []).append(n * lift * level[s])
    base = 0
    for M in meshes:
        for i in range(len(M.v)):
            q = move.get(base + i)
            if q:                                                             # a corner in two lifted planes moves along both
                done = []
                for d in q:
                    if all(float(d @ e) < .9 * float(np.linalg.norm(d) * np.linalg.norm(e)) for e in done):
                        done.append(d)
                M.v[i] = tuple(np.array(M.v[i]) + sum(done))
        base += len(M.v)
    if found:
        log("  %d pairs of faces in the same plane pulled apart" % found)
    return found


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
    hard = [0, e, 1 - e, 1] + ([e * 0.35, 1 - e * 0.35] if bev >= 0.0035 else [])
    hard += [x for x in extra if 1.6 * e < x < 1 - 1.6 * e]
    n = max(1, int(round(length / step)))
    out = list(hard)
    for i in range(1, n):
        if min(abs(i / n - x) for x in hard) > 0.42 / n:
            out.append(i / n)
    out = sorted(set(round(x, 5) for x in out))
    keep = [out[0]]
    for x in out[1:]:
        if x - keep[-1] > 0.12 * e:
            keep.append(x)
    return keep


def _knots(*vs):
    return [p[0] for v in vs if isinstance(v, (list, tuple)) and v and isinstance(v[0], (list, tuple)) for p in v]


def plate(M, s, T, U, off, th, mat, bone, T0=None, T1=None, U0=None, U1=None,
          h=None, bev=0.0035, step=0.034, lip=0.014, ea=(), eb=(), mirror=False, back=False,
          art=None, sided=False, seed=None):
    """Curved armour plate lying on surface `s`.
    T, U: ranges along/around. T0/T1(b) and U0/U1(a) reshape the four edges.
    off: gap to the surface, th: thickness, h(a, b): extra modelled height.
    art(canvas): fine sculpting and paint masks, baked into the textures."""
    ea, eb = list(ea) + _knots(U0, U1), list(eb) + _knots(T0, T1)
    t0, t1 = curve(T[0] if T0 is None else T0), curve(T[1] if T1 is None else T1)
    u0, u1 = curve(U[0] if U0 is None else U0), curve(U[1] if U1 is None else U1)

    def tu(a, b):
        return t0(b) + (t1(b) - t0(b)) * a, u0(a) + (u1(a) - u0(a)) * b

    def length(fix, along_a):
        pts = [s.P(*(tu(k / 12, fix) if along_a else tu(fix, k / 12))) for k in range(13)]
        return max(1e-3, sum(np.linalg.norm(pts[i + 1] - pts[i]) for i in range(12)))

    La, Lb = max(length(x, True) for x in (0.2, 0.5, 0.8)), max(length(x, False) for x in (0.2, 0.5, 0.8))
    step *= M.fine
    A, B = _rows(La, bev, step, ea), _rows(Lb, bev, step, eb)
    na, nb = len(A), len(B)
    top, low, wear, uv = [], [], [], []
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
            wear.append(0.0)
            uv.append((b * Lb, a * La))
    can = CANVASES.new(s, tu, La, Lb, (t0, t1, u0, u1), art or art_plain, "R" if mirror == "R" else mirror and sided, seed, A, B) if CANVASES.on else None
    idx = lambda i, j: i * nb + j
    F, V, D = [], [], []
    pix = lambda p: CANVASES.pixel(p[0], p[1], Lb, La)
    for i in range(na - 1):
        for j in range(nb - 1):
            f = [idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)]
            F.append(f)
            V.append([uv[k] for k in f])
            D.append([pix(uv[k]) for k in f])
    ring = ([(0, j) for j in range(nb)] + [(i, nb - 1) for i in range(1, na)]
            + [(na - 1, j) for j in range(nb - 2, -1, -1)] + [(i, 0) for i in range(na - 2, 0, -1)])
    verts = list(top)
    prev = [idx(*r) for r in ring]
    puv = [uv[k] for k in prev]
    ruv = list(puv)

    def outward(i, j, d):
        x = -d if j == 0 else (d if j == nb - 1 else 0)
        y = -d if i == 0 else (d if i == na - 1 else 0)
        return x, y

    for stage in (0, 1):
        cur, cuv = [], []
        for r in ring:
            k = idx(*r)
            if stage == 0:
                p, e, w = low[k], outward(*r, th), 0.35
            else:
                a = min(max(A[r[0]], lip / La), 1 - lip / La) if lip / La < 0.5 else 0.5
                b = min(max(B[r[1]], lip / Lb), 1 - lip / Lb) if lip / Lb < 0.5 else 0.5
                t, u = tu(a, b)
                p, e, w = s.P(t, u) + s.N(t, u) * (off + min(th * 0.25, 0.002)), outward(*r, th + lip * 0.4), 0.0
            cur.append(len(verts))
            verts.append(p)
            wear.append(w)
            cuv.append((uv[k][0] + e[0], uv[k][1] + e[1]))
        for q in range(len(ring)):
            z = (q + 1) % len(ring)
            F.append([prev[q], prev[z], cur[z], cur[q]])
            V.append([puv[q], puv[z], cuv[z], cuv[q]])
            D.append([pix(ruv[q]), pix(ruv[z]), pix(ruv[z]), pix(ruv[q])])
        prev, puv = cur, cuv
    if back:
        own, bf, bv = [], [], []                               # plain inner skin: no artwork, no worn rim
        ea_, eb_ = min(lip / La, .45), min(lip / Lb, .45)
        ia, ib = np.linspace(ea_, 1 - ea_, max(2, na // 2)), np.linspace(eb_, 1 - eb_, max(2, nb // 2))
        skin = lambda: [s.P(t, u) + s.N(t, u) * (off + min(th * .25, .002)) for t, u in (tu(a, b) for a in ia for b in ib)]      # meets the turned-in lip all the way round
        own = skin()
        ka, kb = [i for i in range(na) if ea_ < A[i] < 1 - ea_], [j for j in range(nb) if eb_ < B[j] < 1 - eb_]
        if ka and kb:                                                   # half as many points are enough, unless it would cut a corner through a fold or a rib
            G = np.array(own).reshape(len(ia), len(ib), 3)
            G = np.stack([np.stack([np.interp([A[i] for i in ka], ia, G[:, j, k]) for j in range(len(ib))], 1) for k in range(3)], 2)
            G = np.stack([np.stack([np.interp([B[j] for j in kb], ib, G[i, :, k]) for i in range(len(ka))], 0) for k in range(3)], 2)
            room = min(float((top[idx(i, j)] - G[x, y]) @ s.N(*tu(A[i], B[j]))) for x, i in enumerate(ka) for y, j in enumerate(kb))
            if room < th * .30:
                ia, ib = np.array([ea_] + [A[i] for i in ka] + [1 - ea_]), np.array([eb_] + [B[j] for j in kb] + [1 - eb_])
                own = skin()
        W = len(ib)
        for i in range(len(ia) - 1):
            for j in range(W - 1):
                f = [i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j]
                bf.append(f)
                bv.append([(-1 - ib[k % W] * Lb, ia[k // W] * La) for k in f])
    tt, uu = tu(A[na // 2], B[nb // 2])
    nout = s.N(tt, uu)
    fm = (na // 2) * (nb - 1) + max(0, nb // 2 - 1)
    p = [verts[i] for i in F[fm]]
    if np.dot(np.cross(p[2] - p[0], p[3] - p[1]), nout) < 0:
        F = [list(reversed(f)) for f in F]
        V = [list(reversed(q)) for q in V]
        D = [list(reversed(q)) for q in D]
        if back:
            bf, bv = [f[::-1] for f in bf], [q[::-1] for q in bv]
    M.add(verts, F, V, mat, bone, wear, mirror, (can, D) if can else None)
    if back and bf:
        k = M.density
        M.density = k * float(back)                             # back=.5: the inside needs only half as many pixels each way
        M.add(own, bf, bv, mat, bone, None, mirror)
        M.density = k
    return tu


def inside_out(verts, F):
    """True when a skin faces inward: its volume, measured from its own middle, comes out negative."""
    P = np.array(verts, float)
    P = P - P.mean(0)
    Q = P[np.array([f if len(f) == 4 else list(f) + [f[-1]] for f in F])]
    return float((np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]) * Q.mean(1)).sum()) < 0


def grid_tube(M, rings, mat, bone, closed_ends=(True, True), wear=None, mirror=False, weights=None, drawn=False):
    """Skin a list of equal-size closed rings with quads. drawn: keep the winding as given (bowls, bells), do not guess the outside."""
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
    wr = [0.0] * len(verts) if wear is None else [x for w in wear for x in (w if isinstance(w, list) else [w] * n)]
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
    if not drawn and inside_out(verts, F):
        F = [list(reversed(f)) for f in F]
        V = [list(reversed(q)) for q in V]
    M.add(verts, F, V, mat, bone if weights is None else ws, wr, mirror)


def path_points(pts, n):
    pts = [np.asarray(p, float) for p in pts]
    d = [0.0]
    for i in range(1, len(pts)):
        d.append(d[-1] + max(np.linalg.norm(pts[i] - pts[i - 1]), 1e-7))          # equal points must not divide by zero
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


def lathe(M, prof, origin, axis, mat, bone, seg=20, mirror=False, scale=(1, 1), ref=(0, 0, 1), wear=True, caps=(True, True), drawn=False):
    """Turned part. prof: [(radius, height), ...] from base to tip. drawn: going up the profile the outside is on its right, also for bowls."""
    caps = (caps[0] or 0 < prof[0][0] < .00105, caps[1] or 0 < prof[-1][0] < .00105)       # a pin-prick in the middle is never meant to stay open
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
    if wear and seg > 9:                                                      # between two edges the wear dies out, it does not run across
        P2, W2 = [], []
        for i, (q, w) in enumerate(zip(P, W)):
            if i and w and W[i - 1]:
                e = q - P[i - 1]
                L = np.linalg.norm(e)
                if L > .016:
                    k = min(.0045, .25 * L)
                    P2 += [P[i - 1] + e * (k / L), q - e * (k / L)]
                    W2 += [0.0, 0.0]
            P2.append(q)
            W2.append(w)
        P, W = P2, W2
    rings = [[o + ax * h + (x * math.cos(2 * math.pi * j / seg) * scale[0] + y * math.sin(2 * math.pi * j / seg) * scale[1]) * max(r, 1e-4)
              for j in range(seg)] for r, h in P]
    grid_tube(M, rings, mat, bone, caps, W if wear else None, mirror, drawn=drawn)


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
                wear[i] = float(wear_edges)
    M.add(verts, F, V, mat, bone, wear, mirror)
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
    crisp = min(bev, min(size) * 0.45)
    if sorted(size)[1] > .016 and not cuts:
        flat = [f for f in bm.faces if not f[lay] and min(e.calc_length() for e in f.edges) > .012]
        if flat:
            t = min(max(crisp, .0025), .0045)
            bmesh.ops.inset_individual(bm, faces=flat, thickness=t, use_even_offset=True)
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
    bm_part(M, bm, mat, bone, mirror, 1.0 - .55 * min(1.0, max(0.0, (crisp - .003) / .006)) if seg > 1 else 1.0)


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


def strap(M, pts, nrm, width, th, mat, bone, n=None, mirror=False, weights=None, art=None, lite=False):
    """Flat band through points with given normals (leather, webbing). lite: fewer faces, for bands whose ends are hidden."""
    n = n or max(6, len(pts) * 4)
    P, N = path_points(pts, n), [unit(q) for q in path_points(nrm, n)]
    L = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(n - 1))
    b, w = min(th * 0.4, width * 0.2), width / 2
    sec = [(-w, 0), (-w, th - b), (-w + b, th), (0, th * 1.1), (w - b, th), (w, th - b), (w, 0)]
    xs = [0, 0, b, w, width - b, width, width]
    along = [-th * 1.5, -b, b, w, width - b, width + b, width + th * 1.5]
    if lite:
        sec, xs, along = [(-w, 0), (-w + b * .7, th), (w - b * .7, th), (w, 0)], [0, b, width - b, width], [-b, b, width - b, width + b]
    verts, ws, uv, px = [], [], [], []
    for i in range(n):
        t = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        N_ = unit(N[i] - t * np.dot(N[i], t))
        X = np.cross(t, N_)
        for (a, c), x, q in zip(sec, xs, along):
            verts.append(P[i] + X * a + N_ * c)
            uv.append((q, L * i / (n - 1)))
            px.append(CANVASES.pixel(x, L * i / (n - 1), width, L))
            if weights:
                ws.append(weights(i / (n - 1)))
    m, F = len(sec), []
    for i in range(n - 1):
        for j in range(m - 1):
            F.append([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j])
    for i, f in () if lite else ((0, 0), (n - 1, 1)):
        c = [i * m + k for k in (0, 1, 2, 3, 4, 5, 6)]
        q = [[c[0], c[1], c[5], c[6]], [c[1], c[2], c[4], c[5]], [c[2], c[3], c[4]]]
        F += [list(x) if f else list(reversed(x)) for x in q]
    p = [verts[k] for k in F[1 if lite else 2]]
    if np.dot(np.cross(p[2] - p[0], p[3] - p[1]), N[0]) < 0:
        F = [list(reversed(f)) for f in F]
    can = CANVASES.flat(width, L, art or art_strap) if CANVASES.on else None
    M.add(verts, F, [[uv[k] for k in f] for f in F], mat, ws if weights else bone, None, mirror,
          ((can, can), [[px[k] for k in f] for f in F]) if can is not None else None)


def surf_strap(M, s, tus, off, width, th, mat, bone, n=None, mirror=False, weights=None, art=None):
    k = max(10, len(tus) * 6)
    d = [i / (len(tus) - 1) for i in range(len(tus))]
    tt = [hermite(d, [vec(*q) for q in tus], i / (k - 1)) for i in range(k)]
    of = curve(off)
    strap(M, [s.P(*q) + s.N(*q) * of(i / (k - 1)) for i, q in enumerate(tt)], [s.N(*q) for q in tt], width, th, mat, bone, n or k, mirror, weights, art)


def tree_of(obs):
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for o in obs if isinstance(obs, (list, tuple)) else [obs]:
        k = len(V)
        V += [tuple(v.co) for v in o.data.vertices]
        F += [[k + i for i in f.vertices] for f in o.data.polygons]
    return BVHTree.FromPolygons(V, F)


def lift_cloth(P, tree, gap, reach=.030, rounds=3, skip=None):
    """Move a grid of cloth points clear of what lies under it. gap: metres, or a function of the point. skip(j, i): leave this one."""
    for turn in range(rounds):
        M_ = np.zeros_like(P)
        for j in range(1, P.shape[0]):
            for i in range(P.shape[1]):
                h = tree.find_nearest(Vector(P[j, i]), reach)
                if h[0] is None or (skip and skip(j, i)):
                    continue
                want = gap(P[j, i]) if callable(gap) else gap
                q, n = P[j, i] - np.array(h[0]), np.array(h[1])
                g = float(np.linalg.norm(q)) * (1 if float(q @ n) > 0 else -1)
                if g < want:
                    M_[j, i] = (q / g if abs(g) > 1e-4 else n) * (want - g)
        S_ = M_.copy()
        S_[1:-1, 1:-1] = (M_[:-2, 1:-1] + M_[2:, 1:-1] + M_[1:-1, :-2] + M_[1:-1, 2:]) / 4
        P = P + np.where((np.abs(M_).sum(2) > 0)[..., None], M_, S_)
    return P


def drape(ob, frames):
    """Run the cloth solver and freeze the last frame."""
    sc = bpy.context.scene
    cl = next(m for m in ob.modifiers if m.type == "CLOTH")
    sc.frame_start, sc.frame_end = 1, frames
    cl.point_cache.frame_start, cl.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    select(ob)
    bpy.ops.object.modifier_apply(modifier=cl.name)
    sc.frame_set(1)


def fuse(tmp, mats, voxel, smooths):
    """Union overlapping lofts into one even quad skin."""
    ob = next(iter(tmp.build("fuse", mats).values()))
    ob.vertex_groups.clear()
    select(ob)
    for kind, kw in (("REMESH", dict(mode="VOXEL", voxel_size=voxel)), ("SMOOTH", dict(factor=.5, iterations=smooths))):
        m = ob.modifiers.new(kind, kind)
        for k, v in kw.items():
            setattr(m, k, v)
        bpy.ops.object.modifier_apply(modifier=m.name)
    me = ob.data
    for a in ("wear", "cid", "Detail"):
        if a in me.attributes:
            me.attributes.remove(me.attributes[a])
    return ob


def unwrap(ob, angle=70):
    me = ob.data
    if "UVMap" not in me.uv_layers:
        me.uv_layers.new(name="UVMap")
    me.uv_layers.active = me.uv_layers["UVMap"]
    select(ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=rad(angle), island_margin=0.0, correct_aspect=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    metric_uvs(ob)


def absorb(M, ob, mat, weights, mirror):
    """Move a finished object's mesh into a collector and drop the object."""
    unwrap(ob)
    me = ob.data
    uv = me.uv_layers["UVMap"].data
    V = [np.array(v.co) for v in me.vertices]
    M.add(V, [list(p.vertices) for p in me.polygons], [[tuple(uv[i].uv) for i in p.loop_indices] for p in me.polygons],
          mat, [weights(v) for v in V], None, mirror)
    discard(ob)


def bone_weights(segs, sharp=5, pad=.003, keep=3):
    """Weight function from distance to named bone segments."""
    def w(p):
        d = []
        for n, a, b in segs:
            ab = b - a
            t = min(max(float((p - a) @ ab) / float(ab @ ab), 0), 1)
            d.append((np.linalg.norm(p - a - ab * t), n))
        d.sort(key=lambda x: x[0])
        k = [(1 / (q + pad) ** sharp, n) for q, n in d[:keep]]
        t = sum(x for x, _ in k)
        return {n: x / t for x, n in k if x / t > .03}
    return w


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

    def split(self, col):
        x = self.n("ShaderNodeSeparateColor")
        self.t.links.new(col, x.inputs[0])
        return x.outputs[0], x.outputs[1], x.outputs[2]

    def sheet(self, i):
        """Four channels of the sculpt canvas sheet."""
        x = self.n("ShaderNodeTexImage", name="SCULPT_%d" % i)
        self.put(x.inputs[0], self.n("ShaderNodeUVMap", uv_map="Detail").outputs[0])
        return (*self.split(x.outputs[0]), x.outputs[1])

    def tile(self, image, size, rot=(0, 0, 0)):
        """Tiling image projected from three sides, so left and right differ."""
        x = self.n("ShaderNodeTexImage", projection="BOX", projection_blend=0.2)
        x.image = image
        self.put(x.inputs[0], self.coords((1 / size,) * 3, rot))
        return self.split(x.outputs[0])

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


def wear_tile(size=1024, seed=5):
    """Hand-scratch texture: R hairlines, G deep gouges, B chips and pits."""
    rng = np.random.default_rng(seed)
    out = np.zeros((size, size, 4), np.float32)
    out[..., 3] = 1

    def splat(ch, xs, ys, v):
        x0, y0 = np.floor(xs).astype(int), np.floor(ys).astype(int)
        fx, fy = xs - x0, ys - y0
        for dx, dy, k in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            np.maximum.at(out[..., ch], ((y0 + dy) % size, (x0 + dx) % size), (k * v).astype(np.float32))

    for ch, n, lo, hi, wd in ((0, 620, 20, 330, 0.0), (1, 70, 14, 150, 1.1)):
        clusters = rng.uniform(0, size, (26, 2))
        for _ in range(n):
            L = lo + (hi - lo) * rng.random() ** 2.4
            c = clusters[rng.integers(26)] + rng.normal(0, size * 0.10, 2)
            a = rng.normal(0.6, 0.55) if rng.random() < 0.7 else rng.uniform(0, math.pi)
            t = np.linspace(-0.5, 0.5, int(L * 1.5) + 4)
            bend = rng.normal(0, 0.05) * L
            px = c[0] + math.cos(a) * t * L - math.sin(a) * bend * (t * t * 4)
            py = c[1] + math.sin(a) * t * L + math.cos(a) * bend * (t * t * 4)
            v = rng.uniform(0.35, 1.0) * np.clip(1.15 - np.abs(t) * 2, 0, 1) ** 0.5
            for o in (np.arange(-wd, wd + 0.1, 0.7) if wd else (0,)):
                splat(ch, px - math.sin(a) * o, py + math.cos(a) * o, v * (1 - 0.35 * abs(o) / (wd + 0.01)))
    for _ in range(420):
        c, rr = rng.uniform(0, size, 2), 0.8 + 5.5 * rng.random() ** 4
        k = int(rr * 9) + 6
        q, w = rng.uniform(0, 2 * math.pi, k * 5), np.sqrt(rng.random(k * 5))
        lob = 1 + 0.45 * np.sin(q * 3 + rng.uniform(0, 6)) + 0.25 * np.sin(q * 5 + rng.uniform(0, 6))
        splat(2, c[0] + np.cos(q) * w * rr * lob, c[1] + np.sin(q) * w * rr * lob, np.ones(k * 5))
    im = bpy.data.images.new("wear_tile", size, size, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(out.ravel())
    im.update()
    return im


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
    soft = N.n("ShaderNodeBevel", samples=6)
    soft.inputs[0].default_value = d.get("round", 0.0012)
    if "alpha" in d:
        N.put(pr.inputs["Alpha"], d["alpha"])
    if "height" in d:
        b = N.n("ShaderNodeBump")
        if d.get("round", 1):
            t.links.new(soft.outputs[0], b.inputs["Normal"])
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
    pk = N.n("ShaderNodeCombineColor")
    for i, (k, v) in enumerate((("metal", 0.0), ("rough", 0.5), ("alpha", 1.0))):
        N.put(pk.inputs[i], d.get(k, v))
    d["packed"] = pk.outputs[0]                 # three channels in one bake pass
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
        v = d.get(ch, (0, 0, 0))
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


def discard(ob):
    """Delete an object and refresh Blender's object list, which crashes if read stale."""
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.view_layer.update()


def select(*obs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def _bake_node(m, im):
    """Give a material an active image node to bake into."""
    t = m.node_tree
    n = t.nodes.get("BAKE") or t.nodes.new("ShaderNodeTexImage")
    n.name, n.image = "BAKE", im
    for o in t.nodes:
        o.select = False
    n.select = True
    t.nodes.active = n


def _uv_parts(me):
    """Every loop's texture position, the connected part each face belongs to, and the faces' loops."""
    n, m = len(me.loops), len(me.polygons)
    uv, vert, lo, lt = np.empty(n * 2), np.empty(n, int), np.empty(m, int), np.empty(m, int)
    me.uv_layers.active.data.foreach_get("uv", uv)
    me.loops.foreach_get("vertex_index", vert)
    me.polygons.foreach_get("loop_start", lo)
    me.polygons.foreach_get("loop_total", lt)
    uv = uv.reshape(-1, 2)
    face = np.repeat(np.arange(m), lt)
    _, k = np.unique(np.stack([vert, np.round(uv[:, 0] * 1e5).astype(np.int64), np.round(uv[:, 1] * 1e5).astype(np.int64)], 1), axis=0, return_inverse=True)
    k, part = k.ravel(), np.arange(m)
    while True:
        low = np.full(k.max() + 1, m)
        np.minimum.at(low, k, part[face])
        new = part.copy()
        np.minimum.at(new, face, low[k])
        new = new[new]
        if (new == part).all():
            return uv, part, face, lo, lt
        part = new


def cut_long(obs, longest=.70, piece=.45):
    """A strip longer than the picture (a pipe, a hem, a crossbar) would make everything else tiny: lay it down in shorter pieces."""
    area = 0.0
    for o in obs:
        uv, _, _, lo, lt = _uv_parts(o.data)
        nx = np.arange(len(uv)) + 1
        nx[lo + lt - 1] = lo
        area += float(np.abs(np.add.reduceat(uv[:, 0] * uv[nx, 1] - uv[nx, 0] * uv[:, 1], lo)).sum()) / 2
    side = math.sqrt(area / .65)                                             # the picture's side once everything is packed well
    pieces = 0
    for o in obs:
        me = o.data
        # single faces that long get cut across first
        ed = bmesh.new()
        ed.from_mesh(me)
        lay = ed.loops.layers.uv.active
        far = {}
        for f in ed.faces:
            for l in f.loops:
                d = (l[lay].uv - l.link_loop_next[lay].uv).length
                if d > longest * side:
                    far[l.edge] = max(far.get(l.edge, 0), int(math.ceil(d / (piece * side))) - 1)
        if far:
            kept = None
            if me.has_custom_normals:
                ns = [tuple(c.vector) for c in me.corner_normals]
                kept = ed.loops.layers.float_vector.new("kept")
                for f in ed.faces:
                    for l in f.loops:
                        l[kept] = ns[l.index]
            for n in sorted(set(far.values())):
                bmesh.ops.subdivide_edges(ed, edges=[e for e, k in far.items() if k == n and e.is_valid], cuts=n, use_grid_fill=False, quad_corner_type="STRAIGHT_CUT")
            ns = [tuple(l[kept]) for f in ed.faces for l in f.loops] if kept else None
            if kept:
                ed.loops.layers.float_vector.remove(kept)
            ed.to_mesh(me)
            if ns:
                me.normals_split_custom_set([tuple(unit(vec(*q))) if any(q) else (0, 0, 0) for q in ns])
        ed.free()
        uv, part, face, lo, lt = _uv_parts(me)
        order = np.argsort(part[face], kind="stable")
        ids, first = np.unique(part[face][order], return_index=True)
        moved = False
        for a, b in zip(first, list(first[1:]) + [len(order)]):
            k = order[a:b]
            q = uv[k] - uv[k].mean(0)
            if np.hypot(*np.ptp(q, 0)) < longest * side:
                continue
            axis = np.linalg.eigh(q.T @ q)[1][:, 1]
            t = q @ axis
            L = float(np.ptp(t))
            if L < longest * side:
                continue
            n = int(math.ceil(L / (piece * side)))
            fs, back = np.unique(face[k], return_inverse=True)
            mid = np.bincount(back.ravel(), t) / np.bincount(back.ravel())
            step = np.clip(((mid - t.min()) / L * n).astype(int), 0, n - 1)
            uv[k] += (step[back.ravel()] * 3.7 * side)[:, None]
            moved, pieces = True, pieces + n
        if moved:
            me.uv_layers.active.data.foreach_set("uv", uv.astype(np.float32).ravel())
            me.update()
    if pieces:
        print("long strips laid down in %d pieces" % pieces)


PACK_TURNS = ("ANY", "CARDINAL", "AXIS_ALIGNED")


def pack_uvs(obs, margin):
    """Pack several objects into one shared texture square, keeping true scale."""
    cut_long(obs)
    # Blender stretches the layout to the active image's shape, so make that image square
    im = bpy.data.images.get("square") or bpy.data.images.new("square", 8, 8)
    for m in {m for o in obs for m in o.data.materials}:
        _bake_node(m, im)
    select(*obs)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.object.mode_set(mode="OBJECT")

    def get():
        out = []
        for o in obs:
            q = np.empty(len(o.data.loops) * 2, np.float32)
            o.data.uv_layers.active.data.foreach_get("uv", q)
            out.append(q)
        return out

    def put(uvs):
        for o, q in zip(obs, uvs):
            o.data.uv_layers.active.data.foreach_set("uv", q)
            o.data.update()

    def used(uvs):
        """Share of the square that the parts fill: the tighter they lie, the sharper the picture."""
        a = 0.0
        for o, q in zip(obs, uvs):
            n = len(o.data.polygons)
            lo, lt = np.empty(n, int), np.empty(n, int)
            o.data.polygons.foreach_get("loop_start", lo)
            o.data.polygons.foreach_get("loop_total", lt)
            q = q.reshape(-1, 2).astype(float)
            nx = np.arange(len(q)) + 1
            nx[lo + lt - 1] = lo
            a += float(np.abs(np.add.reduceat(q[:, 0] * q[nx, 1] - q[nx, 0] * q[:, 1], lo)).sum()) / 2
        return a

    before, best = get(), (0.0, None, "")
    for how in PACK_TURNS:                       # no single way of turning the parts is best for every model
        put(before)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, rotate_method=how, margin_method="FRACTION", margin=margin)
        bpy.ops.object.mode_set(mode="OBJECT")
        now = get()
        best = max(best, (used(now), now, how), key=lambda t: t[0])
    put(best[1])
    print("packed %s: %.0f%% of the picture used" % (best[2], 100 * best[0]))


def metric_uvs(ob, density=1.0):
    """Scale an unwrapped object's UVs to metres."""
    me = ob.data
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers["UVMap"].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    a3 = sum(p.area for p in me.polygons)
    a2 = 0.0
    for p in me.polygons:
        q = uv[p.loop_start:p.loop_start + p.loop_total]
        a2 += abs(sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))) / 2
    me.uv_layers["UVMap"].data.foreach_set("uv", (uv * math.sqrt(a3 / a2) * density).ravel())


def even_normals(ob):
    """Weight normals by face size, so big plates shade flat and bevels stay crisp."""
    select(ob)
    m = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    m.mode, m.weight = "FACE_AREA", 60
    bpy.ops.object.modifier_apply(modifier=m.name)


def heal(img, ok):
    """Fill pixels the bake missed from their neighbours (coarse-to-fine)."""
    n = img.shape[0]
    if ok.all() or n < 2:
        return img
    w = ok.astype(np.float32)[..., None]
    a, k = (img * w).reshape(n // 2, 2, n // 2, 2, -1).sum((1, 3)), w.reshape(n // 2, 2, n // 2, 2, 1).sum((1, 3))
    low = heal(a / np.maximum(k, 1e-6), k[..., 0] > 0)
    return np.where(ok[..., None], img, low.repeat(2, 0).repeat(2, 1))


def grow(img, ok, steps):
    """Continue every painted area outwards a few pixels, so seams stay clean when the picture is made smaller."""
    n = img.shape[0]
    a, done = img.reshape(n * n, -1), ok.copy()
    for _ in range(steps):
        edge = np.zeros_like(done)
        edge[1:] |= done[:-1]
        edge[:-1] |= done[1:]
        edge[:, 1:] |= done[:, :-1]
        edge[:, :-1] |= done[:, 1:]
        edge &= ~done
        y, x = np.nonzero(edge)
        if not len(y):
            break
        total, k = np.zeros((len(y), a.shape[1]), np.float32), np.zeros((len(y), 1), np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            v, u = np.clip(y + dy, 0, n - 1), np.clip(x + dx, 0, n - 1)
            w = done[v, u].astype(np.float32)[:, None]
            total += a[v * n + u] * w
            k += w
        a[y * n + x] = total / k
        done[y, x] = True
    return done


def bake_atlas(parts, name, size, out_dir, ao_samples=24, alpha=False, reach=(0.008, 0.024), sharpen=0.7, folds=()):
    """Bake to one PBR set. parts: [(game mesh, detailed mesh or None), ...].
    folds: names of deeply pleated cloth. Rays from inside a pleat land on the next fold or the lining, so
    everything but the shape of the folds is baked from the cloth itself."""
    pleated = lambda o: any(k in o.name for k in folds)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.use_denoising = False
    bk = sc.render.bake
    bk.margin = 0                                           # Blender's own margin runs over the parts baked before: ours is grown at the end
    bk.use_clear = False
    bk.cage_extrusion, bk.max_ray_distance = reach
    pad = max(4, size // 170)
    highs = [h for _, h in parts if h]
    raw, cover = {}, None
    lit = any("emit" in CHANNELS[m.name]["d"] for lo, _ in parts for m in lo.data.materials)
    chans = [("color", 4), ("packed", 4), ("normal", 6), ("ao", ao_samples)] + ([("emit", 1)] if lit else [])
    for ch, samples in chans:
        px_ = size // 2 if ch == "ao" else size          # soft shadows need no fine pixels
        im = bpy.data.images.new("%s_%s" % (name, ch), px_, px_, float_buffer=(ch != "color"), alpha=False)
        im.colorspace_settings.name = "sRGB" if ch == "color" else "Non-Color"
        if ch != "color":                                   # less than nothing: marks what no part covers
            im.pixels.foreach_set(np.full(px_ * px_ * 4, -1, np.float32))
        mats = {m for lo, hi in parts for o in (lo, hi) if o for m in o.data.materials}
        for m in mats:
            _bake_node(m, im)
        _route(mats, ch)
        sc.cycles.samples = samples
        kind = {"normal": "NORMAL", "ao": "AO"}.get(ch, "EMIT")
        for i, (lo, hi) in enumerate(parts):
            if alpha and ch in ("color", "packed") and any(k in lo.name.lower() for k in ("cape", "tabard")):
                hi = None                               # cut-outs come from the mesh itself: no rays, no misses
            if pleated(lo) and ch != "normal":
                hi = None
            for h in highs:
                h.hide_render = h is not hi
            bk.use_selected_to_active = bool(hi)
            select(*([lo, hi] if hi else [lo]))
            lo.hide_render = False
            bpy.ops.object.bake(type=kind)
            lo.hide_render = ch != "ao" and bool(hi)
        for lo, _ in parts:
            lo.hide_render = False
        px = np.empty(px_ * px_ * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        if ch == "normal" and any(pleated(lo) and hi for lo, hi in parts):
            own = bpy.data.images.new("%s_own" % name, px_, px_, float_buffer=True, alpha=False)
            own.colorspace_settings.name = "Non-Color"
            own.pixels.foreach_set(np.full(px_ * px_ * 4, -1, np.float32))
            for m in mats:
                _bake_node(m, own)
            for h in highs:
                h.hide_render = True
            bk.use_selected_to_active = False
            for lo in [lo for lo, _ in parts if pleated(lo)]:
                select(lo)
                bpy.ops.object.bake(type="NORMAL")
            po = np.empty_like(px)
            own.pixels.foreach_get(po)
            bpy.data.images.remove(own)
            po, pn = po.reshape(px_, px_, 4), px.reshape(px_, px_, 4)
            astray = pn[..., 2] * 2 - 1 < .40                             # facing back into the cloth: the ray hit another layer
            for _ in range(2):
                astray = astray | np.roll(astray, 1, 0) | np.roll(astray, -1, 0) | np.roll(astray, 1, 1) | np.roll(astray, -1, 1)
            astray &= np.abs(np.linalg.norm(po[..., :3] * 2 - 1, axis=2) - 1) < .25
            pn[astray] = po[astray]
            log("%s: %.1f%% of the fold rays had gone astray" % (name, 100 * astray.mean()))
        if ch == "packed":
            cover = px.reshape(size, size, 4)[..., 1] > -.5
        if px_ != size:
            px = px.reshape(px_, px_, 4)
            ok = px[..., 0] > -.5
            grow(px, ok, 4)                                 # no dark rim along the seams
            for ax in (0, 1):                               # and no grain
                px = (np.roll(px, 1, ax) + 2 * px + np.roll(px, -1, ax)) / 4
            g = np.clip((np.arange(size) + 0.5) / 2 - 0.5, 0, px_ - 1)
            i0 = np.minimum(g.astype(int), px_ - 2)
            f = (g - i0).astype(np.float32)[:, None, None]
            px = px[i0] * (1 - f) + px[i0 + 1] * f
            f = f.reshape(1, -1, 1)
            px = px[:, i0] * (1 - f) + px[:, i0 + 1] * f
        raw[ch] = px.reshape(-1, 4)
        bpy.data.images.remove(im)
        log("baked", name, ch)
    # every shader is rougher than 0.02, so a zero there means the bake ray hit nothing
    hit = (raw["packed"][:, 1] > 0.02).reshape(size, size)
    raw["packed"] = np.maximum(raw["packed"], 0)
    raw["packed"][~hit.ravel(), 2] = 1
    long = np.linalg.norm(raw["normal"][:, :3] * 2 - 1, axis=1).reshape(size, size)
    log("%s: %.1f%% of texture covered, %.2f%% of the rays met nothing" % (name, 100 * cover.mean(), 100 * (cover & ~hit).mean()))
    # a surface cannot face away from itself: there the ray slipped through to the lining or a layer beneath,
    # and the spot would render black. Its direction and soft shadow are taken from the good cloth round it.
    astray = (raw["normal"][:, 2].reshape(size, size) < 0.46) & cover
    near4 = lambda q: (np.roll(q, 1, 0), np.roll(q, -1, 0), np.roll(q, 1, 1), np.roll(q, -1, 1))
    astray = astray & (sum(k.astype(np.int8) for k in near4(astray)) >= 2)        # single specks are only grain
    for _ in range(3):
        astray = np.logical_or.reduce((astray, *near4(astray)))
    log("%s: %.2f%% of the texture healed where rays slipped through" % (name, 100 * (astray & cover).mean()))
    for ch, ok in (("color", hit), ("packed", hit), ("normal", cover & (np.abs(long - 1) < 0.25) & ~astray), ("ao", hit & ~astray), ("emit", cover)):
        if ch not in raw:
            continue
        fill = raw[ch].reshape(size, size, 4)
        fill = heal(fill, grow(fill, ok, pad))
        if ch in ("normal", "ao") and astray.any():                       # no steps inside the filled spots
            for _ in range(6):
                fill = np.where(astray[..., None], (2 * fill + sum(near4(fill))) / 6, fill)
        raw[ch] = fill.reshape(-1, 4)
    v = raw["normal"][:, :3] * 2 - 1
    raw["normal"][:, :3] = np.where(astray.reshape(-1, 1), v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6), v) * .5 + .5
    if sharpen:                                             # unsharp mask: gives back the crispness lost to pixel averaging
        for ch in ("color", "packed", "normal"):
            a = raw[ch].reshape(size, size, 4)
            n = 2 if ch == "packed" else 3                  # leave the cut-out mask alone
            c = a[..., :n]
            soft_ = sum(k * np.roll(c, (dy, dx), (0, 1)) for dy, dx, k in ((0, 0, .25), (0, 1, .125), (0, -1, .125), (1, 0, .125), (-1, 0, .125), (1, 1, .0625), (1, -1, .0625), (-1, 1, .0625), (-1, -1, .0625)))
            a[..., :n] = np.clip(c + sharpen * (c - soft_), 0, 1)
            if ch == "normal":
                v = a[..., :3] * 2 - 1
                a[..., :3] = v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6) * .5 + .5
            raw[ch] = a.reshape(-1, 4)
    metal, rough, solid = (raw["packed"][:, i:i + 1] for i in range(3))
    ao = np.clip(raw["ao"][:, 0:1], 0, 1)
    pale = np.clip(raw["color"][:, :3], 0, 1) ** 2.2 @ np.array((.2126, .7152, .0722), np.float32)
    pale = np.clip(pale.reshape(-1, 1) * (1 - .5 * np.clip(metal, 0, 1)), 0, .85)                  # light that bounces about in the creases of pale things (Jimenez 2016)
    ao = np.maximum(ao, ((ao * (2.0404 * pale - .3324) + .6417 - 4.7951 * pale) * ao + 2.7552 * pale + .6903) * ao)
    orm = np.concatenate([ao, np.clip(rough, 0.04, 1), np.clip(metal, 0, 1), np.ones_like(ao)], 1)
    col = raw["color"].copy()
    col[:, :3] *= 0.72 + 0.28 * ao
    emit = raw.get("emit", np.zeros_like(col)).copy()
    lin = np.clip(emit[:, :3], 0, 1)
    emit[:, :3] = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    res = {}
    todo = [("basecolor", col, "sRGB"), ("orm", orm, "Non-Color"), ("normal", raw["normal"], "Non-Color")]
    if lin.max() > 0.02:
        todo.append(("emissive", emit, "sRGB"))
    for key, data, cs in todo:
        cut = alpha and key == "basecolor"
        im = bpy.data.images.new("%s_%s" % (name, key), size, size, alpha=cut)
        im.colorspace_settings.name = cs
        data[:, 3] = np.clip(solid[:, 0], 0, 1) if cut else 1
        if cut:
            im.alpha_mode = "CHANNEL_PACKED"
        im.pixels.foreach_set(data.astype(np.float32).ravel())
        sc.render.image_settings.quality = 92
        im.file_format = "PNG" if cut else "JPEG"
        im.filepath_raw = os.path.join(out_dir, "%s_%s.%s" % (name, key, "png" if cut else "jpg"))
        im.save(quality=92)
        res[key] = im
    return res


def baked_material(name, tex, glow, cutout=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    pr = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")

    def img(i):
        n = t.nodes.new("ShaderNodeTexImage")
        n.image = i
        return n.outputs[0]

    base = img(tex["basecolor"])
    t.links.new(base, pr.inputs["Base Color"])
    if cutout:
        clip = t.nodes.new("ShaderNodeMath")
        clip.operation = "GREATER_THAN"
        clip.inputs[1].default_value = 0.5
        t.links.new(base.node.outputs[1], clip.inputs[0])
        t.links.new(clip.outputs[0], pr.inputs["Alpha"])
    sep = t.nodes.new("ShaderNodeSeparateColor")
    t.links.new(img(tex["orm"]), sep.inputs[0])
    t.links.new(sep.outputs[1], pr.inputs["Roughness"])
    t.links.new(sep.outputs[2], pr.inputs["Metallic"])
    nm = t.nodes.new("ShaderNodeNormalMap")
    t.links.new(img(tex["normal"]), nm.inputs["Color"])
    t.links.new(nm.outputs[0], pr.inputs["Normal"])
    if glow and "emissive" in tex:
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
            if s == -1 and (kk == k or kk in joints):                   # a side with its own bones keeps them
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
    tidy_skeleton(rig)
    meta.hide_render = True
    meta.hide_set(True)
    log("rig:", len(rig.data.bones), "bones,", sum(b.use_deform for b in rig.data.bones), "deform")
    return rig


def tidy_skeleton(rig):
    """Rigify hangs the arms, legs and shoulders on control bones that are not exported, which leaves
    them loose in a game. Give every deform bone a deform parent; the controls still drive it."""
    names = [b.name for b in rig.data.bones if b.use_deform]
    moved = {}
    for n in names:
        b, want = rig.data.bones[n], _bone_parent(n, names)
        up = b.parent
        while up and not up.use_deform:
            up = up.parent
        if want and want in names and (up.name if up else None) != want:
            moved[n] = (b.parent.name if b.parent else None, want)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    for n, (_, want) in moved.items():
        eb[n].use_connect = False
        eb[n].parent = eb[want]
    bpy.ops.object.mode_set(mode="OBJECT")
    for n, (old, _) in moved.items():
        pb = rig.pose.bones[n]
        if old and not any(c.type == "COPY_TRANSFORMS" for c in pb.constraints):
            a, b = rig.data.bones[n].matrix_local, rig.data.bones[old].matrix_local
            if max(abs(a[i][j] - b[i][j]) for i in range(4) for j in range(4)) < 1e-3:
                c = pb.constraints.new("COPY_TRANSFORMS")
                c.target, c.subtarget = rig, old
            else:                                                       # keeps its own offset from the control bone
                c = pb.constraints.new("ARMATURE")
                t = c.targets.new()
                t.target, t.subtarget = rig, old
    bpy.context.view_layer.update()
    loose = [b.name for b in rig.data.bones if b.use_deform and not _bone_parent(b.name, names)]
    log("skeleton: %d bones re-hung, root %s" % (len(moved), ", ".join(loose)))


def check_bones(obs, bones):
    """Every part must hang on a bone that exists; found at once instead of at export."""
    names = {n for n, *_ in bones} | {n[:-2] + ".R" for n, *_ in bones if n.endswith(".L")}
    bad = sorted({g.name for ob in obs for g in ob.vertex_groups} - names)
    if bad:
        raise RuntimeError("parts on missing bones: %s" % bad)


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
                              export_animations=False, export_tangents=False, export_image_format="AUTO",
                              export_image_quality=92, export_materials="EXPORT", export_attributes=False,
                              export_vertex_color="NONE") if bpy.app.version >= (4, 3, 0) else \
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_yup=True,
                                  export_apply=False, export_skins=bool(rig), export_def_bones=bool(rig),
                                  export_animations=False, export_tangents=False, export_image_format="AUTO",
                                  export_image_quality=92, export_materials="EXPORT", export_attributes=False)
    log("exported", path, "%.1f MB" % (os.path.getsize(path) / 1e6))
