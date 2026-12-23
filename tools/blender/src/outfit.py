# ============================================================================
#  OUTFIT - what people wear: collars, cuffs, belts, boots, tools; and putting
#  a whole person together.
# ============================================================================
FONT.update({"J": "01 10 30 41 46", "Q": "10 30 41 45 36 16 05 01 10|22 40", "W": "06 10 23 30 46", "Z": "06 46 00 40"})
QUICK = int(os.environ.get("MODEL_TEX", 2048)) < 1500                       # small test textures: also paint the skin smaller


def on_body(z, C=CUT):
    """Height on the body -> height on the trunk pattern."""
    return z - C["TZ"] - C["TH"] / 2


def sleeve_ends(t):
    """Clean cutting planes for both sleeves."""
    a, b = vec(*arm_c(t)), vec(*arm_c(t - .04))
    return [(a * vec(sg, 1, 1), (a - b) * vec(sg, 1, 1), .09) for sg in (1, -1)]


def wear_weights(ob, person, calm=6):
    """Clothes move with the skin right underneath them."""
    from mathutils.bvhtree import BVHTree
    if not hasattr(person, "tree"):
        ok = person.part != 3
        person.solid = np.flatnonzero(ok[person.F].all(1) | (person.P[person.F].mean(1)[:, 2] > 1.5))
        person.tree = BVHTree.FromPolygons(person.P.tolist(), person.F[person.solid].tolist())
    nb = len(person.bones)
    P = np.array([v.co for v in ob.data.vertices])
    W = np.zeros((len(P), nb))
    for i, p in enumerate(P):
        q, _, f, _ = person.tree.find_nearest(Vector(p))
        c = person.F[person.solid[f]]
        d = 1 / (np.linalg.norm(person.P[c] - np.array(q), axis=1) + .002)
        d /= d.sum()
        for j, k in zip(c, d):
            for s in range(4):
                W[i, person.who[s, j]] += k * person.much[s, j]
    E = np.array([e.vertices[:] for e in ob.data.edges])
    cnt = np.bincount(E.ravel(), minlength=len(P))[:, None] + 1e-9
    for _ in range(calm):
        A = np.zeros_like(W)
        np.add.at(A, E[:, 0], W[E[:, 1]])
        np.add.at(A, E[:, 1], W[E[:, 0]])
        W = .5 * W + .5 * A / cnt
    for e in ".L", ".R":
        h = person.bones.index("DEF-shoulder-helper" + e)
        for n in ("DEF-shoulder" + e, "DEF-upper_arm" + e):
            W[:, person.bones.index(n)] += W[:, h] / 2
        W[:, h] = 0
    no = [i for i, n in enumerate(person.bones) if any(k in n for k in ("eye", "jaw", "f_", "thumb", "palm", "hand", "toe"))]
    W[:, no] = 0
    drop = np.argsort(-W, 1)[:, 4:]
    np.put_along_axis(W, drop, 0, 1)
    W /= W.sum(1, keepdims=True) + 1e-9
    ob.vertex_groups.clear()
    for j, n in enumerate(person.bones):
        l = np.flatnonzero(W[:, j] > .01)
        if len(l):
            g = ob.vertex_groups.new(name=n)
            for i in l:
                g.add([int(i)], float(W[i, j]), "REPLACE")


def skin_parts(person, spec, masks, keep, neck=1.46):
    """Head, neck and bare arms, painted. keep(part, run, centres): which skin is left uncovered."""
    zc = person.C[person.F].mean(1)
    u = person.tex[person.corner].mean(1)
    hu = HEAD_UV
    face = (u[:, 0] > hu[0]) & (u[:, 1] > hu[1]) & (u[:, 0] < hu[2]) & (u[:, 1] < hu[3])
    lost = ((u[:, 0] < .16) & (u[:, 1] > .54) & (u[:, 1] < .64)) | ((u[:, 0] > .75) & (u[:, 1] < .14))      # eye sockets and mouth cavity
    cp = person.P[person.F].mean(1)
    pt = person.part[person.F]
    head = (zc[:, 2] > 1.44) & (cp[:, 2] > neck + .5 * np.clip(cp[:, 1], -.1, .1)) & (np.abs(zc[:, 0]) < .20) & (pt == 0).all(1) & ~lost
    k = 1.0 if not QUICK else .5
    W, H = int(1600 * k), int(3032 * k)
    ob = body_part(person, np.flatnonzero(head), "Head", 1)
    F = skin_fields(ob, hu, W, H)
    q, r = (np.arange(H) + .5) / H * (hu[3] - hu[1]) + hu[1], (np.arange(W) + .5) / W * (hu[2] - hu[0]) + hu[0]
    UU, VV = np.meshgrid(r, q)
    c, h, ro, _ = paint_face(F, look_up(masks["lips"], UU, VV), spec)
    m1 = skin_material("SkinFace", c, h, ro, hu)
    ob.data.materials.clear()
    ob.data.materials.append(m1)
    out = [ob]
    lc = limb_coords({**person.S, "k": 1.0}, cp)
    rest = np.flatnonzero((pt != 0).any(1) & (cp[:, 2] > .55) & keep(lc[:, 3], lc[:, 2], cp))
    n = int(2048 * k)
    if len(rest):
        arms = body_part(person, rest, "Arms", 0)
        out.append(arms)
    F = skin_fields(out[-1], (0, 0, 1, 1), n, n)
    q = (np.arange(n) + .5) / n
    UU, VV = np.meshgrid(q, q)
    m2 = skin_material("SkinBody", *paint_body(F, look_up(masks["nails"], UU, VV) if "nails" in masks else np.zeros((n, n)), spec), (0, 0, 1, 1))
    ob.data.materials.append(m2)
    ob.data.polygons.foreach_set("material_index", np.repeat((~face[np.flatnonzero(head)]).astype(int), 4))
    for o in out[1:]:
        o.data.materials.clear()
        o.data.materials.append(m2)
    metric_uvs(ob, 1.75)
    if len(rest):
        metric_uvs(arms, 1.0)
    return out


class Net:
    """A smooth surface through a grid of points: rows are t = 0..1, columns lie at angles u (degrees). With closed=True it runs all the way round."""

    def __init__(self, G, us, centre=None, closed=True, ts=None):
        self.G, self.us, self.ce, self.closed = np.asarray(G, float), np.asarray(us, float), centre, closed
        self.ts = np.linspace(0, 1, len(G)) if ts is None else np.asarray(ts, float)
        self.du = self.us[1] - self.us[0]

    @staticmethod
    def _w(f):
        return np.array([-f + 2 * f * f - f ** 3, 2 - 5 * f * f + 3 * f ** 3, f + 4 * f * f - 3 * f ** 3, f ** 3 - f * f]) / 2

    def P(self, t, u):
        n, m = self.G.shape[:2]
        t = min(max(t, self.ts[0]), self.ts[-1])
        i = int(min(max(np.searchsorted(self.ts, t) - 1, 0), n - 2))
        a = (t - self.ts[i]) / (self.ts[i + 1] - self.ts[i])
        x = (u - self.us[0]) / self.du
        if self.closed:
            x %= m
        else:
            x = min(max(x, 0), m - 1.0001)
        j = int(x)
        I = np.clip(np.arange(i - 1, i + 3), 0, n - 1)
        J = np.arange(j - 1, j + 3) % m if self.closed else np.clip(np.arange(j - 1, j + 3), 0, m - 1)
        return np.einsum("i,j,ijk->k", self._w(a), self._w(x - j), self.G[np.ix_(I, J)])

    def C(self, t, u):
        return self.ce(t, u) if callable(self.ce) else np.asarray(self.ce, float)

    def N(self, t, u):
        e = (self.ts[-1] - self.ts[0]) / len(self.ts) * .5
        a = self.P(t + e, u) - self.P(t - e, u)
        b = self.P(t, u + self.du * .5) - self.P(t, u - self.du * .5)
        n = np.cross(a, b)
        if np.linalg.norm(n) < 1e-12:
            return unit(self.P(t, u) - self.C(t, u))
        n = unit(n)
        if getattr(self, "way", None):                                   # folded cloth turns over: trust the winding, not the centre
            return n * self.way
        return n if n @ (self.P(t, u) - self.C(t, u)) > 0 else -n


def tree_of(obs):
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for o in obs if isinstance(obs, (list, tuple)) else [obs]:
        k = len(V)
        V += [tuple(v.co) for v in o.data.vertices]
        F += [[k + i for i in f.vertices] for f in o.data.polygons]
    return BVHTree.FromPolygons(V, F)


def snug(limb, obs, t0, t1, step=.012, nu=48, reach=1.75, calm=1.2, least=0.0):
    """The real outside of finished clothes, measured round a limb's line and evened out: surface for things worn on top."""
    tree = tree_of(obs) if not hasattr(obs, "ray_cast") else obs
    ts = np.linspace(t0, t1, max(4, int(round((t1 - t0) / step)) + 1))
    us = np.arange(nu) * 360.0 / nu - 180
    lo, hi = limb.ts[0], limb.ts[-1]
    C, D, R = np.zeros((len(ts), 3)), np.zeros((len(ts), nu, 3)), np.full((len(ts), nu), np.nan)
    base = np.zeros((len(ts), nu))
    for i, t in enumerate(ts):
        q, T, F, S = limb.frame(min(max(t, lo), hi))
        C[i] = q[:3] + T * (t - min(max(t, lo), hi))
        for j, u in enumerate(us):
            w = limb.P(min(max(t, lo), hi), u) - q[:3]
            base[i, j] = np.linalg.norm(w)
            D[i, j] = w / base[i, j]
            far = max(base[i, j] * reach, base[i, j] + .03)
            h = tree.ray_cast(Vector(C[i] + D[i, j] * far), Vector(-D[i, j]), far * .98)
            if h[0] is not None:
                R[i, j] = max(np.linalg.norm(np.array(h[0]) - C[i]), base[i, j] * least)
    good = [i for i in range(len(ts)) if np.isfinite(R[i]).mean() > .5]
    for i in range(len(ts)):
        if i not in good and good:
            R[i] = R[min(good, key=lambda k: abs(k - i))]
    gain = np.nanmedian(R / base, axis=1, keepdims=True)
    R = np.where(np.isfinite(R), R, base * gain)
    k = np.exp(-np.arange(-3, 4) ** 2 / (2 * calm ** 2))
    k /= k.sum()
    R = sum(w * np.roll(R, o, 1) for w, o in zip(k, range(-3, 4)))
    Q = np.pad(R, ((3, 3), (0, 0)), mode="edge")
    R = sum(w * Q[3 + o:len(ts) + 3 + o] for w, o in zip(k, range(-3, 4)))
    G = C[:, None] + D * R[..., None]
    at = lambda t, u: np.array([np.interp(t, ts, C[:, c]) for c in range(3)])
    return Net(G, us, at, True, ts)


class NeckLine:
    """The hole a head goes through: a ring round the slanted line of the neck. vee: how much deeper it is cut in front."""

    def __init__(self, person, side=.070, back=.066, front=.068, vee=0.0, wide=24, nape=-.004):
        self.o, self.A = person.J["neck"] + vec(0, .004, -.030), unit(vec(0, -.36, 1))
        self.F = unit(vec(0, -1, 0) - self.A * float(vec(0, -1, 0) @ self.A))
        self.k, self.nape = (side, back, front, vee, wide), nape
        self.neck = neck_surface(person)

    def polar(self, P):
        d = np.asarray(P, float) - self.o
        s = d @ self.A
        q = d - s[:, None] * self.A
        return s, np.linalg.norm(q, axis=1), np.degrees(np.arctan2(q[:, 0], q @ self.F))

    def size(self, a):
        side, back, front, vee, wide = self.k
        c = np.cos(np.radians(a))
        return side + np.where(c > 0, (front - side) * c ** 2, (back - side) * c ** 2) + vee * np.exp(-(a / wide) ** 2)

    def level(self, P, more=0.0):
        """Below zero inside the hole. At the nape the edge is a height, elsewhere a distance from the neck's line."""
        s, r, a = self.polar(P)
        low = -.115 + (.115 + self.nape) * smooth(.25, -.35, np.cos(np.radians(a)))
        x, y = r - self.size(a) - more, low - s - more
        k = .008
        return np.maximum(x, y) + np.maximum(k - np.abs(x - y), 0) ** 2 / (4 * k)

    def outside(self, P, more=0.0):
        """Which points lie outside the hole (are cloth)."""
        return (self.level(P, more) > 0) & (self.polar(P)[0] < .045)

    def __call__(self, V):
        """Pull a ragged edge onto the line."""
        V = np.array(V, float)
        m = (np.abs(self.level(V)) < .030) & (np.abs(V[:, 0]) < .16) & (V[:, 2] > 1.36)
        for _ in range(4):                                               # straight down the slope toward the line, so pointed cuts stay clean
            Q = V[m]
            d = self.level(Q)
            g = np.stack([(self.level(Q + e) - self.level(Q - e)) / .002 for e in np.eye(3) * .001], 1)
            V[m] = Q - g * np.clip(d / (np.sum(g * g, 1) + 1e-6), -.02, .02)[:, None]
        return V

    def rim(self, ob, us):
        """Height and radius of the finished garment's edge at these angles."""
        me = ob.data
        cnt = {}
        for f in me.polygons:
            q = list(f.vertices)
            for a, b in zip(q, q[1:] + q[:1]):
                k = (min(a, b), max(a, b))
                cnt[k] = cnt.get(k, 0) + 1
        i = np.unique([v for k, n in cnt.items() if n == 1 for v in k])
        V = np.array([me.vertices[int(k)].co for k in i])
        s, r, a = self.polar(V)
        m = (np.abs(self.level(V)) < .014) & (V[:, 2] > 1.36)
        o = np.argsort(a[m])
        a, r, s = a[m][o], r[m][o], s[m][o]
        a3 = np.concatenate([a - 360, a, a + 360])
        f = lambda q: np.interp((np.asarray(us) + 180) % 360 - 180, a3, np.concatenate([q] * 3))
        S, Rr = f(s), f(r)
        for _ in range(3):
            S, Rr = ((np.roll(q, 1) + 2 * q + np.roll(q, -1)) / 4 for q in (S, Rr))
        return S, Rr

    def bare(self, s, u):
        """Radius of the bare neck."""
        L = self.neck
        s = min(max(s, L.ts[0]), L.ts[-1])
        return np.linalg.norm(L.P(s, u) - L.C(s, u) - 0) if False else float(np.linalg.norm((L.P(s, u) - self.o) - ((L.P(s, u) - self.o) @ self.A) * self.A))

    def at(self, s, r, u):
        a = rad(u)
        return self.o + self.A * s + (self.F * math.cos(a) + vec(1, 0, 0) * math.sin(a)) * r


def neck_surface(person):
    """The bare neck as a limb along its own slanted line. t in metres above the collar bone."""
    A = unit(vec(0, -.36, 1))
    F = unit(vec(0, -1, 0) - A * float(vec(0, -1, 0) @ A))
    R = vec(1, 0, 0)
    E = edges_of(person.F)
    near = (person.P[:, 2] > 1.40) & (np.abs(person.P[:, 0]) < .12) & (person.part == 0)
    E = E[near[E[:, 0]] & near[E[:, 1]]]
    o = person.J["neck"] + vec(0, .004, -.030)
    rows = []
    for s in (.02, .04, .06, .08, .10):
        x, y = _section(person.P, E, o + A * s, A, F, R)
        ok = (np.abs(x) < .080) & (np.abs(y) < .095)
        cx, cy, w, f, b, n = _girth(x[ok], y[ok], True)
        rows.append((s, tuple(o + A * s + F * cy), min(w, .070), min(f, .075), min(b, .075), 2.0))
    rows.insert(0, (0, tuple(o + unit(vec(0, 0, 0) + F) * 0), rows[0][2] * 1.03, rows[0][3], rows[0][4], 2.0))
    return Limb(rows, front=(0, -1, 0))


def art_cloth(paint=None, seams=(.0045,), more=None):
    """Hemmed piece of cloth: rows of stitches along the edge, soft wrinkles."""
    def art(d):
        for q in seams:
            d.rim_stitch(q, pitch=.0050, r=.0005)
        d.h += (.0006 * np.sin(d.x * 95 + 2.2 * np.sin(d.y * 60)) * np.sin(d.y * 70 + d.x * 30)).astype(np.float32)
        d.paint("cut", .0012 - d.rim, .6)
        if paint:
            d.paint(paint, d.rim * 0 - 1, 1.0)
        if more:
            more(d)
    return art


ROUND = np.arange(48) * 7.5 - 180


def fold_collar(M, hole, ob, mat, stand=.034, fall=.046, gap=14, spread=.45, point=.018, clear=.006, open_=.014, art=None, th=.0030, step=.0125, lie=.0055):
    """Turned-down collar sewn to a garment's neck edge, falling onto its shoulders. gap: degrees left open each side of the front."""
    tree = tree_of(ob)
    s0, r0 = hole.rim(ob if not isinstance(ob, (list, tuple)) else ob[0], ROUND)
    rows = []
    for j, u in enumerate(ROUND):
        fr = float(smooth(80, 12, abs(u)))
        st = stand * (1 - spread * fr)
        top = s0[j] + st
        rt = min(hole.bare(top, u) + clear + open_ * fr, r0[j] + .004 + .02 * fr)
        q = [hole.at(s0[j] - .007, r0[j] + .0015, u), hole.at(s0[j] + st * .42, r0[j] * .45 + rt * .55, u), hole.at(top - .002, rt, u), hole.at(top + .0022, rt + .0045, u), hole.at(top - .0010, rt + .0095, u)]
        L = (fall + point * fr) / 6
        d = unit(hole.at(0, 1, u) - hole.o) * .62 - hole.A * .78
        p = q[-1]
        for k in range(6):
            p = p + unit(d) * L
            w, n, _, _ = tree.find_nearest(Vector(p))
            w, n = np.array(w), np.array(n)
            n = n if n[2] > -.2 or n @ (w - hole.o) > 0 else -n
            h = float((p - w) @ n)
            if h < lie:
                p = p + n * (lie - h)
            d = unit(unit(p - q[-1]) * .7 - hole.A * .30)
            q.append(p)
        rows.append(q)
    G = np.array(rows).transpose(1, 0, 2)
    for _ in range(2):
        G[2:] = (np.roll(G, 1, 1) + 2 * G + np.roll(G, -1, 1))[2:] / 4
    net = Net(G, ROUND, hole.at(-.02, 0, 0))
    a, b = net.P(.95, 90) - net.P(.80, 90), net.P(.9, 95) - net.P(.9, 85)
    net.way = 1.0 if np.cross(a, b)[0] > 0 else -1.0
    plate(M, net, (0, 1), (gap, 360 - gap), 0, th, mat, "x", bev=.0014, step=step, lip=.004, back=True, art=art or art_cloth())
    return net


def band_collar(M, hole, ob, mat, height=.042, gap=1.0, clear=.007, lean=0.0, dip=0.0, art=None, th=.0036, step=.013, ease=.5):
    """Standing collar sewn to a garment's neck edge. dip: how much lower it is in front."""
    s0, r0 = hole.rim(ob, ROUND)
    rows = []
    for j, u in enumerate(ROUND):
        h = height * (1 - dip * float(smooth(70, 8, abs(u))))
        q = [hole.at(s0[j] - .007, r0[j] + .0015, u)]
        for k in (.33, .66, 1.0):
            rb = max(hole.bare(s0[j] + h * k, u) + clear + lean * k, r0[j] + (hole.bare(s0[j] + h * k, u) + clear + lean - r0[j]) * k ** ease)
            q.append(hole.at(s0[j] + h * k, rb, u))
        rows.append(q)
    net = Net(np.array(rows).transpose(1, 0, 2), ROUND, lambda t, u: hole.at(t * height, 0, 0))
    plate(M, net, (0, 1), (gap, 360 - gap), 0, th, mat, "x", bev=.0015, step=step, lip=.004, back=True, art=art or art_cloth())
    return net


def undershirt(M, person, mats, mat, hole, r_in=.0615, reach=.05, off=.0022, vee=0.0, rib=.016):
    """What shows in an open collar: a close-fitting shirt with a ribbed neckband. -> object for the garments list"""
    P = person.P
    own = NeckLine(person, r_in, r_in - .003, r_in + .002, vee, 34)
    c = P[person.F].mean(1)
    k = np.flatnonzero(own.outside(c) & ~hole.outside(c, reach) & (person.part[person.F] == 0).all(1) & (c[:, 2] > 1.36))
    ob = body_part(person, k, "Shirt", 1)
    level_rim(ob, [own], .012)
    ob.data.update()
    V, N = np.array([v.co for v in ob.data.vertices]), np.array([v.normal for v in ob.data.vertices])
    ob.data.vertices.foreach_set("co", (V + N * off).ravel())
    ob.data.attributes.new("cid", "INT", "FACE").data.foreach_set("value", [-1] * len(ob.data.polygons))
    ob.data.materials.append(mats[mat])
    metric_uvs(ob)
    ob.data.update()
    band_collar(M, own, ob, mat, rib, 0, .0035, th=.0030, art=lambda d: [d.groove(np.abs(((d.x / .0042) % 1) - .5) * .0042 - .0006, .0007, .0008, .3), d.stitch(np.abs(d.rim - .0012), d.arc, pitch=.0046, r=.0004)])
    return ob


def rolled_cuff(M, A, t, mat, wide=.052, layers=2, off=.0015, mirror=True, seed=1):
    """Sleeve rolled up in thick uneven layers. t: where the lower edge sits along the arm."""
    g = np.random.default_rng(seed)
    for k in range(layers):
        w = wide * (1 - .32 * k)
        t1 = t - .004 * k
        p = g.uniform(0, 6, 4)
        wob = lambda b, a=.003, p=p: a * math.sin(2 * math.pi * b + p[0]) + a * .5 * math.sin(6 * math.pi * b + p[1])
        plate(M, A, (t1 - w, t1), (-180, 180), off + .0052 * k, .0062, mat, "x", bev=.0034, step=.014, lip=.004, mirror=mirror, back=True,
              T0=lambda b, w=w, t1=t1, wob=wob: t1 - w + wob(b), T1=lambda b, t1=t1, wob=wob: t1 + wob(b + .3, .002),
              h=lambda a, b, p=p: .0022 * math.sin(2 * math.pi * (b * 5 + .35 * math.sin(a * 5 + p[2])) + a * 3) * math.sin(math.pi * a) + .0012 * math.sin(2 * math.pi * b * 11 + a * 7 + p[3]),
              art=art_cloth(seams=(.0050,) if k == 0 else ()))


def belt(M, T, z, width=.044, off=.0045, th=.0045, mat="leather", bone="DEF-spine", clasp=True, tilt=0.0, seg=54, keep=True, art=None):
    """Belt all the way round, lying on the clothes."""
    surf_strap(M, T, [(z + tilt * math.sin(rad(a)), a) for a in range(-180, 181, 15)], off, width, th, mat, bone, n=seg, art=art)
    if clasp:
        buckle(M, on(T, z, 0, off + th + .002), width * 1.12, width * 1.22, bone)
        surf_strap(M, T, [(z, 6), (z, 20), (z - .003, 34)], off + th + .0005, width * .94, .0040, mat, bone, n=9)
    if keep:
        for a in (48, -52, 128, -128):
            surf_strap(M, T, [(z - width * .66, a), (z, a), (z + width * .66, a)], off + th * .9, .014, .0030, mat, bone, n=6)


# ---------------------------------------------------------- hand-sized kit ---
def up_frame(o, n, up=(0, 0, 1)):
    n = unit(vec(*n))
    y = unit(vec(*up) - n * float(vec(*up) @ n))
    return vec(*o), np.cross(y, n), y, n


def on_belt(T, z, u, off, dz=0.0):
    """Upright frame hanging at a belt."""
    p = T.P(z, u)
    n = T.N(z, u)
    n = unit(n * vec(1, 1, .15))
    return up_frame(p + n * off + vec(0, 0, dz), n)


def screwdriver(M, o, d, bone, L=.19, handle="accentp"):
    d = unit(vec(*d))
    lathe(M, [(.004, 0), (.0115, .002), (.0125, .010), (.0110, .022), (.0125, .040), (.0130, .060), (.0105, .076), (.0070, .082), (.0072, .088)], o, d, handle, bone, 12)
    lathe(M, [(.0032, .086), (.0032, L - .012), (.0040, L - .008), (.0016, L)], o, d, "steel", bone, 8)


def spanner(M, fr, L, bone, mat="steel", w=.016, ring=True):
    """Combination spanner lying in a frame, jaws up."""
    o, x, y, n = fr
    s = Flat((o, x, y, n))
    plate(M, s, (-L * .5 + .012, L * .5 - .014), (-w / 2, w / 2), -.0028, .0056, mat, bone, bev=.0016, step=.05, lip=.003, back=True, U0=[(0, -w * .42), (.5, -w * .33), (1, -w * .5)], U1=[(0, w * .42), (.5, w * .33), (1, w * .5)],
          art=art_jog(.0036, .0014, 0, sink=[(0, 0, w * .32, L * .55, 0, .0010)]))
    c = o + y * (L * .5 - .004)
    plate(M, Flat((c, x, y, n)), (-.014, .004), (-w * .95, w * .95), -.0036, .0072, mat, bone, bev=.0018, step=.03, lip=.003, back=True, U0=[(0, -w * .45), (.6, -w * .95), (1, -w * .95)], U1=[(0, w * .45), (.6, w * .95), (1, w * .95)])
    for sg in (-1, 1):
        plate(M, Flat((c + x * sg * w * .72, x, y, n)), (.002, .024), (-w * .27, w * .27), -.0036, .0072, mat, bone, bev=.0018, step=.03, lip=.003, back=True, U0=[(0, -w * .27), (1, -w * .20 - sg * w * .12)], U1=[(0, w * .27), (1, w * .10 - sg * w * .12)])
    if ring:
        c = o - y * L * .5
        lathe(M, [(.0072, -.0036), (.0128, -.0036), (.0136, 0), (.0128, .0036), (.0072, .0036), (.0072, -.0036)], c, n, mat, bone, 14, caps=(False, False))


def hand_lamp(M, o, d, bone, L=.125, r=.0125, lens="light"):
    d = unit(vec(*d))
    lathe(M, [(r * .5, 0), (r * .92, .002), (r, .008), (r, .014), (r * .88, .016), (r * .88, .030), (r, .032), (r, L * .66), (r * .9, L * .68), (r * .9, L * .72), (r * 1.35, L * .80), (r * 1.42, L * .97), (r * 1.32, L), (r * 1.18, L), (r * 1.18, L - .004)], o, d, "dark", bone, 16, caps=(True, False))
    lathe(M, [(r * 1.18, L - .004), (.001, L - .003)], o, d, lens, bone, 16, wear=False, caps=(False, False))


def radio(M, fr, bone, w=.052, h=.088, d=.026, lit=True):
    """Belt radio with grille, knobs and stub aerial."""
    o, x, y, n = fr
    s = Flat((o, x, y, n))
    plate(M, s, (-h / 2, h / 2), (-w / 2, w / 2), 0, d, "dark", bone, bev=.0045, step=.03, lip=.005, art=art_jog(.0050, .0022, .0022, slots=[(0, -.30, w * .58, h * .34, 7, 0)], glow=[(.55, .72, .010, .0022)] if lit else ()))
    plate(M, Flat((o + n * d, x, y, n)), (h * .10, h * .36), (-w * .34, w * .34), 0, .0016, "glass" if False else "steel", bone, bev=.0008, step=.05, lip=.002, art=art_jog(.0026, .0010, 0))
    lathe(M, [(.0062, 0), (.0062, .010), (.0050, .012)], o + y * h / 2 + n * d * .5 - x * w * .28, y, "dark", bone, 12)
    lathe(M, [(.0052, 0), (.0048, .012), (.0040, .062), (.0046, .066), (.0030, .070)], o + y * h / 2 + n * d * .5 + x * w * .28, y, "rubber", bone, 10)


def pen(M, o, d, bone, mat="steel", L=.052):
    """The top of a pen sticking out of a pocket."""
    d = unit(vec(*d))
    lathe(M, [(.0018, 0), (.0042, .004), (.0042, L * .62), (.0046, L * .63), (.0046, L * .95), (.0026, L)], o, d, mat, bone, 8)


def ear_spot(person, s=1):
    """Middle of an ear's opening, and how far out the ear reaches."""
    P, C = person.P, person.C
    m = (P[:, 0] * s > .055) & (P[:, 2] > 1.62) & (P[:, 2] < 1.82)
    q = P[m]
    out = q[q[:, 0] * s > np.percentile(q[:, 0] * s, 80)]
    return out.mean(0), out


def earpiece(M, person, side=1, mic=True, lamp=True):
    """Small comm bud with a boom beside the cheek."""
    c, ear = ear_spot(person, side)
    n = unit(vec(side, -.25, .02))
    o = vec(side * (abs(c[0]) - .006), ear[:, 1].min() + .008, c[2] - .006)
    H = "DEF-spine.006"
    lathe(M, [(.0050, -.006), (.0088, 0), (.0100, .004), (.0094, .0085), (.0060, .0105), (.0010, .0110)], o, n, "dark", H, 16)
    lathe(M, [(.0100, .0050), (.0108, .0060), (.0100, .0070)], o, n, "steel", H, 16, caps=(False, False))
    if lamp:
        lathe(M, [(.0030, .0108), (.0026, .0118), (.0004, .0120)], o, n, "light", H, 8, wear=False)
    top = ear[ear[:, 2].argmax()]
    tube(M, [o + n * .004 + vec(0, .004, .006), vec(side * abs(top[0]) * .985, o[1] + .006, top[2] + .002), vec(side * abs(top[0]) * .965, ear[:, 1].max() - .004, top[2] - .002), vec(side * abs(c[0]) * .95, ear[:, 1].max() + .004, c[2])], .0019, "dark", H, 6, 12)
    if mic:
        ch = vec(side * .058, float(person.J["mouth"][1]) - .050, float(person.J["mouth"][2]) - .028)
        tube(M, [o + n * .005, o + n * .006 + vec(0, -.022, -.018), ch], .0014, "dark", H, 6, 14)
        lathe(M, [(.0012, 0), (.0034, .002), (.0036, .009), (.0012, .011)], ch, unit(vec(-side * .25, -1, -.2)), "rubber", H, 8)


# ------------------------------------------------------------------- boots ---
def art_boot(d):
    d.rim_stitch(.0040, pitch=.0046, r=.0006)
    d.rim_stitch(.0075, pitch=.0046, r=.0006)
    d.groove(np.abs(d.rim - .0058) - .0002, .0006, .0004)


def work_boots(M, S, mats, kx=.92, top=.225, mat="boot", cap="boot", laces=True, tread=.0225, sole_mat=None):
    """Laced leather work boots with a stitched toe cap, tongue, padded collar and lugged sole."""
    Ft, A = S["foot"], S["ank"]
    SHN, FT, TO = "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
    boot_shell(M, S, mats, voxel=.0085)
    plate(M, Ft, (.112, .197), (-100, 100), -.0010, .0052, cap, TO, bev=.0024, step=.018, lip=.006, mirror=True, T0=[(0, .096), (.5, .128), (1, .096)], T1=.191, art=art_boot)
    plate(M, Ft, (-.086, -.020), (-112, 112), .0004, .0050, mat, FT, bev=.0024, step=.018, lip=.006, mirror=True, T0=-.080, T1=[(0, .000), (.5, -.034), (1, .000)], art=art_boot)
    for s in (-1, 1):                                                    # eyelet stays either side of the tongue
        plate(M, A, (.098, top - .004), (min(s * 15, s * 62), max(s * 15, s * 62)), .0008, .0042, mat, SHN, bev=.0018, step=.018, lip=.005, mirror=True, art=art_boot)
        plate(M, Ft, (-.004, .092), (min(s * 13, s * 58), max(s * 13, s * 58)), .0006, .0042, mat, FT, bev=.0018, step=.018, lip=.005, mirror=True, art=art_boot)
    plate(M, A, (.100, top + .012), (-14, 14), .0006, .0040, mat, SHN, bev=.0018, step=.02, lip=.004, mirror=True, art=art_boot)
    surf_strap(M, A, [(top - .006, a) for a in range(-180, 181, 30)], .0012, .024, .0062, mat, SHN, n=22, mirror=True, art=art_boot)
    if laces:
        rows = [(Ft, .080, 20, FT), (Ft, .058, 20, FT), (Ft, .036, 20, FT), (Ft, .014, 20, FT), (A, .112, 21, SHN), (A, .136, 20, SHN), (A, .160, 20, SHN), (A, .184, 20, SHN), (A, .206, 20, SHN)]
        rows = [r for r in rows if r[0] is Ft or r[1] < top - .010]
        for i, (s, t, u, b) in enumerate(rows):
            for sg in (-1, 1):
                p, x, y, n = on(s, t, sg * u, .0050)
                lathe(M, [(.0040, -.001), (.0040, .0012), (.0024, .0016), (.0018, -.0006)], p, n, "brass", b, 8, True, wear=False, caps=(False, False))
            a, c = s.P(t, -u) + s.N(t, -u) * .0062, s.P(t, u) + s.N(t, u) * .0062
            m = s.P(t, 0) + s.N(t, 0) * .0075
            tube(M, [a, m, c], .0017, "cord", b, 5, 7, mirror=True)
            if i + 1 < len(rows):
                s2, t2, u2, b2 = rows[i + 1]
                for sg in (-1, 1):
                    q = s2.P(t2, sg * u2) + s2.N(t2, sg * u2) * .0066
                    r = s.P(t, -sg * u) + s.N(t, -sg * u) * .0066
                    mm = (q + r) / 2 + (s.N(t, 0) + s2.N(t2, 0)) * .0022
                    tube(M, [r, mm, q], .0017, "cord", [{b: 1.0}] * 0 or b2, 5, 7, mirror=True)
        s, t, u, b = rows[-1]
        o = s.P(t, 0) + s.N(t, 0) * .010
        for sg in (-1, 1):                                               # the bow and its loose ends
            tube(M, [o, o + vec(sg * .016, -.008, .004), o + vec(sg * .030, -.008, -.012), o + vec(sg * .018, -.008, -.014), o + vec(0, -.002, -.002)], .0016, "cord", b, 5, 13, mirror=True)
            tube(M, [o, o + vec(sg * .008, -.007, -.016), o + vec(sg * .013, -.009, -.044)], .0016, "cord", b, 5, 8, mirror=True)
    sole(M, FT, TO, kx=kx, tread=tread)


def outfit_materials(cloths, **colours):
    """Leather, metal and rubber from the shared kit, and one cloth material per entry of cloths."""
    M = soldier_materials(**colours)
    K = {k: M[k] for k in ("leather", "boot", "glove", "rubber", "brass", "dark", "enamel", "gun", "light")}
    K["steel"] = M["gun"]

    def cord(N):
        n1 = N.noise(60, 4)
        w = N.math("SINE", N.mul(N.add(N.xyz()[2], N.mul(N.xyz()[0], .8)), 2600))
        return dict(color=N.mix(n1, *colours.get("cords", ((.020, .018, .016), (.060, .052, .044)))), rough=.9, height=N.mul(w, .0003), round=0)

    def grip(N):
        n1, n2 = N.noise(30, 5), N.noise(160, 3)
        return dict(color=N.mix(n1, *colours.get("handles", ((.42, .055, .014), (.62, .110, .022)))), rough=N.add(.38, N.mul(n2, .20)), height=N.mul(n2, .0001))
    K["cord"], K["accentp"] = material("Cord", cord, "soft"), material("Handle", grip, "hard")
    for n, (c, kw) in cloths.items():
        K[n] = material(n.title(), fabric(c, **kw), "cloth")
    return K


def ready_person(who, scale, person, spec, skins, builds, garments, mats, fit, extra=(), hair=None, whole=(), folds=(), reach=None, split=None):
    """Weights, real height, skeleton. builds: Mesh.build results; garments: [(game, detailed)] -> dict for finish()."""
    parts = {"skin": [(o, None) for o in skins], "clothes": list(garments), "gear": []}
    for b in builds:
        for k, o in b.items():
            if k == "skin":
                parts["skin"].append((o, None))
            elif k == "cloth":
                wear_weights(o, person)
                parts["clothes"].append((o, None))
            else:
                parts["gear"].append((o, None))
    for lo, hi in garments:
        wear_weights(lo, person)
    sets = {who + "_" + k: v for k, v in parts.items() if v}
    if split:
        sets = split(sets)
    every = [o for ps in sets.values() for p in ps for o in p if o]
    for o in every:                                                      # painted pictures keep their own layout
        if "skin" in o.name.lower() and "cid" in o.data.attributes:
            o.data.attributes.remove(o.data.attributes["cid"])
    CANVASES.finish(every, mats.values())
    ex = face_bones(person) + list(extra)
    J, ex = scale_up(every + ([hair[0]] if hair else []), soldier_joints(**fit), ex, scale)
    for k, ps in sets.items():
        for o, h in ps:
            if h is None and "skin" not in k:
                even_normals(o)
    rig = make_rig(who.title(), J, ex)
    R = dict(rig=rig, sets=sets, mats=mats, cull=(), whole=tuple(whole), folds=tuple(folds), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])
    R["cull"] = ("nothing loose",)
    if reach:
        R["reach"] = reach
    if hair:
        ob, tex = hair
        R["ready"] = {who + "_hair": (ob, lambda out: hair_material(who + "_hair", strand_images(who + "_hair", tex, out)))}
        R["parts"].append(ob)
    return R


def head_of_hair(head, person, spec, mats, style=None, extra=None):
    """Brows, lashes and a hairstyle, sharing one strand texture. style: (function, arguments)."""
    s = {**SKIN, **spec}
    hc = np.array(s["hair"], float)
    sheet = strand_sheet(hc * .45, hc * 1.25, hc * 2.0 + .01, brow=np.array(spec.get("brow_colour", hc * 1.35)) * 1.1, grey=spec.get("grey", 0.0), size=1024 if QUICK else 2048)
    L = Locks(head)
    if style:
        style[0](L, s, **style[1])
    if extra:
        extra(L, s)
    lashes(L, person)
    brows(L, s)
    mats["hair"] = hair_material("Hair", strand_images("hair", sheet, None))
    return L.build("Hair", mats["hair"]), sheet
