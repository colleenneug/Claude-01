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


def wear_weights(ob, person, calm=6, skirt=None):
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
    E = np.array([e.vertices[:] for e in ob.data.edges], int).reshape(-1, 2)
    cnt = np.bincount(E.ravel(), minlength=len(P))[:, None] + 1e-9
    for _ in range(calm):
        A = np.zeros_like(W)
        np.add.at(A, E[:, 0], W[E[:, 1]])
        np.add.at(A, E[:, 1], W[E[:, 0]])
        W = .5 * W + .5 * A / cnt
    if skirt:                                                            # below this height the two legs share the cloth softly
        lo = smooth(skirt + .05, skirt - .10, P[:, 2])[:, None]
        for _ in range(60):
            A = np.zeros_like(W)
            np.add.at(A, E[:, 0], W[E[:, 1]])
            np.add.at(A, E[:, 1], W[E[:, 0]])
            W = W + (A / cnt - W) * .5 * lo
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


def ride_along(ob, person):
    """Buttons, stars and the like: every loose piece marked "x" moves stiffly with the skin under its middle."""
    if "x" not in ob.vertex_groups:
        return
    gi = ob.vertex_groups["x"].index
    mine = {v.index for v in ob.data.vertices if any(g.group == gi and g.weight > 0 for g in v.groups)}
    up = {i: i for i in mine}

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    for e in ob.data.edges:
        a, b = e.vertices
        if a in up and b in up:
            up[root(a)] = root(b)
    bits = {}
    for i in mine:
        bits.setdefault(root(i), []).append(i)
    probe = bpy.data.meshes.new("probe")
    probe.from_pydata([tuple(np.mean([ob.data.vertices[i].co for i in l], 0)) for l in bits.values()], [], [])
    p = bpy.data.objects.new("probe", probe)
    bpy.context.scene.collection.objects.link(p)
    wear_weights(p, person, 0)
    names = [g.name for g in p.vertex_groups]
    ob.vertex_groups.remove(ob.vertex_groups["x"])
    for v, l in zip(probe.vertices, bits.values()):
        for g in v.groups:
            (ob.vertex_groups.get(names[g.group]) or ob.vertex_groups.new(name=names[g.group])).add(l, g.weight, "REPLACE")
    discard(p)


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
        s, r, _ = self.polar(P)
        return (self.level(P, more) > 0) & ((s < .045) | ((r > max(.095, self.k[0] + .004)) & (s < .085)))      # neck gone, shoulders kept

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


def band_collar(M, hole, ob, mat, height=.042, gap=1.0, clear=.007, lean=0.0, dip=0.0, art=None, th=.0036, step=.013, ease=.5, back=0.0):
    """Standing collar sewn to a garment's neck edge. dip: how much lower it is in front."""
    s0, r0 = hole.rim(ob, ROUND)
    rows = []
    for j, u in enumerate(ROUND):
        h = height * (1 - dip * float(smooth(70, 8, abs(u)))) + back * float(smooth(95, 170, abs(u)))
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
    K = {k: M[k] for k in ("leather", "boot", "glove", "rubber", "brass", "dark", "enamel", "gun", "light", "visor")}
    K["steel"] = M["gun"]

    def cord(N):
        n1 = N.noise(60, 4)
        w = N.math("SINE", N.mul(N.add(N.xyz()[2], N.mul(N.xyz()[0], .8)), 2600))
        return dict(color=N.mix(n1, *colours.get("cords", ((.020, .018, .016), (.060, .052, .044)))), rough=.9, height=N.mul(w, .0003), round=0)

    def grip(N):
        n1, n2 = N.noise(30, 5), N.noise(160, 3)
        return dict(color=N.mix(n1, *colours.get("handles", ((.42, .055, .014), (.62, .110, .022)))), rough=N.add(.38, N.mul(n2, .20)), height=N.mul(n2, .0001))
    def shade(N):                                                        # smoked, mirrored visor glass
        n1 = N.noise(120, 5)
        return dict(color=N.mix(N.noise(3, 1), *colours.get("shade", ((.030, .045, .060), (.060, .080, .100)))), metal=.75, rough=N.add(.05, N.mul(n1, .10)), round=.0006)
    K["shade"] = material("SmokedGlass", shade, "hard")
    K["cord"], K["accentp"] = material("Cord", cord, "soft"), material("Handle", grip, "hard")
    for n, (c, kw) in cloths.items():
        K[n] = material(n.title(), fabric(c, **kw), "cloth")
    return K


def ready_person(who, scale, person, spec, skins, builds, garments, mats, fit, extra=(), hair=None, whole=(), folds=(), reach=None, split=None, lenses=None):
    """Weights, real height, skeleton. builds: Mesh.build results; garments: [(game, detailed)] -> dict for finish()."""
    parts = {"skin": [(o, None) for o in skins], "clothes": list(garments), "gear": []}
    for b in builds:
        for k, o in b.items():
            if k == "skirt":
                continue
            if k == "skin":
                parts["skin"].append((o, None))
            elif k == "cloth":
                wear_weights(o, person, skirt=b.get("skirt"))
                parts["clothes"].append((o, None))
            else:
                ride_along(o, person)
                parts["gear"].append((o, None))
    for lo, hi in garments:
        if lo.get("own"):                                                # gloves are cut from the hand itself and keep its finger weights
            continue
        wear_weights(lo, person, lo.get("calm", 6), skirt=lo.get("skirt"))
    sets = {who + "_" + k: v for k, v in parts.items() if v}
    if split:
        sets = split(sets)
    every = [o for ps in sets.values() for p in ps for o in p if o]
    for o in every:                                                      # painted pictures keep their own layout
        if "skin" in o.name.lower() and "cid" in o.data.attributes:
            o.data.attributes.remove(o.data.attributes["cid"])
    CANVASES.finish(every, mats.values())
    ex = face_bones(person) + list(extra)
    J, ex = scale_up(every + ([hair[0]] if hair else []) + ([lenses] if lenses else []), soldier_joints(**fit), ex, scale)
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
    if lenses:
        R.setdefault("ready", {})[who + "_glass"] = (lenses, lambda out: lenses.data.materials[0])
        R["parts"].append(lenses)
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


# ---------------------------------------------------------------- wardrobe ---
def rims(ob):
    """Every open edge of a mesh, as closed loops of vertex numbers."""
    cnt = {}
    for f in ob.data.polygons:
        q = list(f.vertices)
        for a, b in zip(q, q[1:] + q[:1]):
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
    nxt = {}
    for (a, b), n in cnt.items():
        if n == 1:
            nxt.setdefault(a, []).append(b)
            nxt.setdefault(b, []).append(a)
    seen, out = set(), []
    for s in nxt:
        if s in seen:
            continue
        loop, prev, at = [s], None, s
        seen.add(s)
        while True:
            q = [i for i in nxt[at] if i != prev and i not in seen]
            if not q:
                break
            prev, at = at, q[0]
            seen.add(at)
            loop.append(at)
        if len(loop) > 5:
            out.append(loop)
    return out


def hem_band(M, ob, mat, w=.012, th=.0024, step=.013, which=None, art=None, even=3):
    """Folded and stitched edge along the openings of a garment: gives thin cloth a real thickness. which(centre) picks loops."""
    me = ob.data
    V = np.array([v.co for v in me.vertices])
    N = np.array([v.normal for v in me.vertices])
    mid = np.zeros_like(V)
    n_ = np.zeros(len(V))
    for f in me.polygons:
        for i in f.vertices:
            mid[i] += np.array(f.center)
            n_[i] += 1
    mid /= np.maximum(n_, 1)[:, None]
    for loop in rims(ob):
        i = np.array(loop)
        if which and not which(V[i].mean(0)):
            continue
        P, n, I = V[i], N[i], mid[i] - V[i]
        for _ in range(even):
            P, n, I = ((np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4 for q in (P, n, I))
        d = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
        s = np.concatenate([[0], np.cumsum(d)])
        L = s[-1]
        m = max(8, int(round(L / step)))
        t = np.arange(m) * L / m
        at = lambda Q: np.stack([np.interp(t, s, np.append(Q[:, c], Q[0, c])) for c in range(3)], 1)
        P, n, I = at(P), at(n), at(I)
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        n = n - T * np.sum(n * T, 1)[:, None]
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        J = np.cross(n, T)
        J *= np.where(np.sum(J * I, 1) >= 0, 1, -1)[:, None]
        sec = [(w, -.0004), (w - .0014, -th), (.0006, -th), (-.0014, 0), (.0006, th), (w - .0014, th), (w, .0004)]
        xs = [w, w - .0014, .0006, 0, .0006, w - .0014, w]
        run = [0, .002, w, w + .003, w + .006, 2 * w, 2 * w + .003]
        verts = [P[k] + J[k] * a + n[k] * b for k in range(m) for a, b in sec]
        F, uv, px = [], [], []
        for k in range(m):
            for j in range(len(sec) - 1):
                a, b = k * 7 + j, ((k + 1) % m) * 7 + j
                F.append([a, a + 1, b + 1, b])
                uv.append([(run[j], k * L / m), (run[j + 1], k * L / m), (run[j + 1], (k + 1) * L / m), (run[j], (k + 1) * L / m)])
                px.append([CANVASES.pixel(xs[j], k * L / m, w, L), CANVASES.pixel(xs[j + 1], k * L / m, w, L), CANVASES.pixel(xs[j + 1], (k + 1) * L / m, w, L), CANVASES.pixel(xs[j], (k + 1) * L / m, w, L)])
        f = F[4]
        q = [verts[c] for c in f]
        if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), n[0]) < 0:
            F, uv, px = ([x[::-1] for x in q] for q in (F, uv, px))
        can = CANVASES.flat(w, L, art or (lambda d: d.stitch(np.abs(d.x + d.w * .5 - w * .72), d.y, pitch=.0052, r=.0005))) if CANVASES.on else None
        M.add(verts, F, uv, mat, "x", None, False, ((can, can), px) if can is not None else None)


def glass_material(tint=None):
    """Clear spectacle glass, or tinted: (colour, how solid)."""
    m = bpy.data.materials.get("ClearGlass") or bpy.data.materials.new("ClearGlass")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*(tint[0] if tint else (.03, .035, .04)), 1)
    b.inputs["Roughness"].default_value = .04
    b.inputs["Alpha"].default_value = tint[1] if tint else .07
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    return m


def slit(gap, z0, z1, reach=.022):
    """Opening down a front: gap(z) is half its width in metres. -> (keep test, edge straightener)"""
    g = lambda q: np.interp(q, [p[0] for p in gap], [p[1] for p in gap])
    front = lambda c: c[:, 1] < .0

    def keep(c):
        return ~(front(c) & (np.abs(c[:, 0]) < g(c[:, 2])) & (c[:, 2] > z0) & (c[:, 2] < z1))

    def edge(V):
        V = np.array(V)
        m = front(V) & (np.abs(np.abs(V[:, 0]) - g(V[:, 2])) < reach) & (V[:, 2] > z0 - .01) & (V[:, 2] < z1 + .01) & (g(V[:, 2]) > .001)
        V[m, 0] = np.where(V[m, 0] < 0, -1, 1) * g(V[m, 2])
        return V
    return keep, edge


class Dresser:
    """Puts one person together, layer by layer."""

    def __init__(self, who, look, iris, cloths, bare, **colours):
        new_scene(who.title())
        CANVASES.reset()
        self.who, self.look = who, look
        self.P, self.masks = Person(HUMAN_BASE, HUMAN_SHAPE), region_masks(HUMAN_MASKS)
        self.S, self.fit = wear_body(self.P)
        self.mats = outfit_materials(cloths, **colours)
        self.mats["eye"] = eye_material(iris)
        self.skins = skin_parts(self.P, look, self.masks, bare)
        log("skin painted")
        self.X, self.B, self.E, self.K = Mesh(), Mesh(), Mesh(), Mesh()      # kit, boots, eyes, things that hang with a skirt
        eyeballs(self.E, self.P)
        self.garments, self.extra, self.lenses, self.skirt = [], [], None, None

    def wear(self, mat, name, arts, hole=None, arm=None, hem=None, top=None, ease=(.013, .011, .014), k=1.2, belt=1.045, blouse=.008, tuck=False, slits=(), coat=None, tight=(), calm=18, voxel=.015, C=None, crisp=110, grow=.12, snugto=None,
             cuff=None, taper=0.0, fold=None, bell=0.0, crush=1.0, waist=.94):
        """Cut one garment and fold it. arm: where sleeves end (None: sleeveless, cut at the shoulder); hem: where trousers or the coat end (None: ends at `top` upwards);
        top: upper edge for trousers; coat: dict(flare, wide) for clothes that hang round both legs down to hem; slits: openings from slit(); snugto: arm hole radius for vests."""
        P, S = self.P, self.S
        C = dict(C or CUT)
        tube = None
        if coat is not None:
            z1 = coat.get("from", 1.06)
            zs = np.linspace(z1, hem - .030, 14)
            rows, most = [], 0
            for z in zs:
                m = (np.abs(P.P[:, 2] - z) < .030) & (P.part != 1) & (np.abs(P.P[:, 0]) < .28) & (P.part != 3)
                q = P.P[m] if m.sum() > 6 else P.P[(np.abs(P.P[:, 2] - z) < .09) & (P.part == 2)]
                d = (z1 - z) / max(z1 - hem, .01)
                a, y0, y1 = np.abs(q[:, 0]).max(), q[:, 1].min(), q[:, 1].max()
                most = max(a, coat.get("least", .165), most)                    # never narrower than what is above it
                w = most + ease[0] + coat.get("flare", .05) * d
                rows.append((z, (0, (y0 + y1) / 2 + coat.get("back", .0) * d, z), w, (y1 - y0) / 2 + ease[0] + coat.get("deep", .8) * coat.get("flare", .05) * d ** .8, (y1 - y0) / 2 + ease[0] + coat.get("deep", .8) * coat.get("flare", .05) * d ** .8, coat.get("square", 2.35)))
            ys = np.array([r[1][1] for r in rows])                       # a calm middle line, or the surface tilts
            ys[0] = float(S["torso"].C(z1 + .03, 0)[1])
            for _ in range(24):
                ys[1:-1] = (ys[:-2] + 2 * ys[1:-1] + ys[2:]) / 4
                ys[-1] = (ys[-2] + ys[-1]) / 2
            rows = [(r[0], (0, float(y), r[0]), r[2], r[3] + abs(r[1][1] - y), r[4] + abs(r[1][1] - y), r[5]) for r, y in zip(rows, ys)]
            for _ in range(9):
                rows = [(r[0], r[1], *(sum(rows[min(max(i + o, 0), len(rows) - 1)][c] for o in (-1, 0, 1)) / 3 for c in (2, 3, 4)), r[5]) for i, r in enumerate(rows)]
            sk = Limb(rows[::-1])
            tube = [[sk.P(z, u) for u in np.arange(0, 360, 9)] for z in zs]
            up = [(t, tuple(v[:3]), v[3], v[4], v[5], v[6]) for t, v in zip(S["torso"].ts, S["torso"].v) if t > z1 + .02]
            S = dict(S, torso=Limb(rows[::-1] + up), fork=0.0)
            C.update(TZ=hem - .03, TH=1.62 - hem + .03)
            self.skirt = .96
        a_end = arm if arm is not None else 0.0

        def ease_(z, t, p):
            q = p[:, 2]
            body = ease[0] + blouse * np.exp(-((q - belt - .055) / .05) ** 2) - (.006 if arm is not None else 0) * smooth(1.44, 1.52, q)
            sl = ease[1] + (.006 - taper) * smooth(.10, .20, t) + bell * smooth(a_end - .16, a_end, t)
            lg = ease[2] + .003 * smooth(.42, .30, q) - .004 * smooth(.75, .85, q)
            if tuck:
                lg = lg * smooth(.207, .240, q)
            return np.where(z == 1, sl, np.where(z == 2, lg, body))

        def keep(z, t, c):
            q = c[:, 2]
            body = hole.outside(c) if hole else np.ones(len(c), bool)
            if top is not None:
                body = q < top
            if coat is not None or (hem is None and top is None):
                body = body & (q > (hem if hem is not None else waist))
            if snugto:                                                   # arm holes
                s_ = np.abs(c[:, 0]) - (snugto + .030 * smooth(1.42, 1.30, q))
                body = body & ((s_ < 0) | (q < 1.29))
            ok = np.where(z == 1, (t < a_end - .012) if arm is not None and top is None else np.zeros(len(c), bool), np.where(z == 2, q > (hem if hem is not None else 9), body))
            for s in slits:
                ok = ok & s[0](c)
            return ok
        planes = (sleeve_ends(a_end - .012) if arm is not None and top is None else []) + ([((sg * .13, .01, hem), (0, 0, 1), .13) for sg in (1, -1)] if hem is not None and coat is None else [])
        if coat is not None:
            planes.append(((0, 0, hem), (0, 0, 1), .45))
        elif hem is None and top is None:
            planes.append(((0, 0, waist), (0, 0, 1), .35))
        if top is not None:
            planes.append(((0, 0, top), (0, 0, 1), .30))
        if snugto:
            def armhole(V):
                V = np.array(V)
                m = (V[:, 2] > 1.28) & (np.abs(np.abs(V[:, 0]) - (snugto + .030 * smooth(1.42, 1.30, V[:, 2]))) < .013)
                V[m, 0] = np.where(V[m, 0] < 0, -1, 1) * (snugto + .030 * smooth(1.42, 1.30, V[m, 2]))
                return V
            planes.append(armhole)
        planes += [s[1] for s in slits] + ([hole] if hole else [])

        def tight_(z, t, p):
            q = p[:, 2]
            r_ = (z == 1) * (.8 * smooth(a_end - .05, a_end - .02, t) if arm is not None else 0)
            if hem is not None and coat is None:
                r_ = np.maximum(r_, (z == 2) * .9 * (smooth(.250, .225, t) if tuck else .6 * smooth(hem + .05, hem + .01, t)))
            r_ = np.maximum(r_, (z == 0) * (.9 if not coat else .55 if fall == belt else 0) * np.exp(-((q - belt) / .020) ** 2))
            r_ = np.maximum(r_, (z == 0) * smooth(1.46, 1.50, q))
            for zz, w in tight:
                r_ = np.maximum(r_, (z == 0) * .85 * np.exp(-((q - zz) / w) ** 2))
            return r_

        fall = .78 if coat is not None and coat.get("loose") else belt    # an open coat has no gathers at the waist

        def folds_(z, t, a, p):
            f = easy_folds(z, t, a, p, belt=fall, hem=.258 if tuck else (hem or .1) + .015 if coat is None else .1, k=k, cuff=cuff)
            if coat is not None:
                q, sg = p[:, 2], np.sign(p[:, 0])
                n = coat.get("flutes", 7)
                w = .6 * np.sin(a * 2.3 + 1.1) + .35 * np.sin(q * 11 + a * 3)
                fl = coat.get("deepfold", .012) * smooth(belt - .02, belt - .30, q) * (np.cos(a * n + w) * .75 + .25 * np.cos(a * n * 2.1 + 2 * w + 1)) * np.clip(coat.get("front", .45) + (1 - coat.get("front", .45)) * np.sin(a / 2) ** 2, 0, 1)
                f = np.where((z == 0) & (q < belt - .02), fl, f)
            f = np.where((z == 0) & (fall == belt), f * smooth(.020, .042, np.abs(p[:, 2] - belt)), f)       # flat where the belt lies
            return f + fold(z, t, a, p) if fold else f
        def fine_(z, t, a, p):
            f = small_folds(z, t, a, p, belt=fall, hem=.258 if tuck else (hem or .1) + .015 if coat is None else .1, k=crush, cuff=cuff)
            if coat is not None:                                         # hanging cloth: long soft falls, no crushing
                f = np.where((z == 0) & (p[:, 2] < belt - .02), crush * .0030 * creases(a * 3.2, p[:, 2] * 3, 0 * a, 53, .5) * smooth(belt - .02, belt - .12, p[:, 2]), f)
            return f
        g = garment(P, S, self.mats, mat, name, arts, ease_, keep, folds_, tight_, planes, fine=fine_, voxel=voxel, crisp=crisp, grow=grow, calm=calm, C=C, tube=tube)
        if coat is not None:
            g[0]["skirt"] = .96
        self.garments.append(g)
        self.C, self.Sx = C, S
        log("%s: %d polygons" % (name, len(g[0].data.polygons)))
        return g[0]

    def spot(self, x, z, off=.002, frm=(0, -1, 0), wide=.012):
        """Place on the front of the clothes, straight ahead of (x, z): an upright frame that clears what lies under it."""
        if getattr(self, "_n", 0) != len(self.garments):
            self._t, self._n = tree_of([g[0] for g in self.garments]), len(self.garments)
        f = unit(vec(*frm))
        s = unit(np.cross(f, vec(0, 0, 1)))
        hit = []
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            o = vec(x, 0, z) if abs(f[1]) > .5 else vec(0, x, z)
            h = self._t.ray_cast(Vector(o + s * a * wide + vec(0, 0, b * wide) + f * .5), Vector(-f), .6)
            if h[0] is not None:
                n = np.array(h[1])
                hit.append((np.array(h[0]), n if n @ f > 0 else -n))
        n = unit(sum(q[1] for q in hit))
        lift = max(float((q[0] - hit[0][0]) @ n) for q in hit)
        return up_frame(hit[0][0] + n * (off + max(0.0, lift)), n)

    def grip(self, side=1, along=.19, across=.022, depth=.0500):
        """Frame of something flat pinched between the fingers and the thumb: centre, right, up (toward the wrist), face (outward)."""
        F = {n: np.array(j, float) for n, j in fingers()}
        k = np.mean([F[n][0] for n in F if n != "thumb"], 0)
        al = unit(k - WR)
        ac = F["f_index"][0] - F["f_pinky"][0]
        ac = unit(ac - al * (ac @ al))
        n = np.cross(al, ac)
        n = n if (F["f_middle"][3] - F["f_middle"][0]) @ n > 0 else -n
        m = vec(side, 1, 1)
        o, y, f = (WR + al * along + ac * across + n * depth) * m, -al * m, -n * m
        return o, unit(np.cross(y, f)), y, f

    def shape(self, obs, arm=.40, body=(.95, 1.46), leg=None):
        """Snug surfaces over what is worn so far: (arm, torso[, leg])."""
        t = tree_of(obs)
        out = [snug(self.S["arm"], t, -.050, arm), snug(self.Sx["torso"] if body[0] < .9 else self.S["torso"], t, *body)]
        return out + ([snug(self.S["leg"], t, *leg)] if leg else [])

    def done(self, height, hair=None, more=(), whole=(), hides=()):
        h = head_of_hair(self.skins[0], self.P, self.look, self.mats, None, hair)
        k = self.K.build("Hang", self.mats) if self.K.v else {}
        if k:
            k["skirt"] = .96
        b = [self.E.build("Eyes", self.mats), self.X.build("Kit", self.mats), self.B.build("Boots", self.mats)] + ([k] if k else []) + list(more)
        log("dressed")
        return ready_person(self.who, height / 1.85, self.P, self.look, self.skins, b, self.garments, self.mats, self.fit, hair=h, extra=self.extra, whole=whole, lenses=self.lenses)


def wrap_path(tree, centre, dirs, off=.004, far=.6):
    """Points lying on the clothes where rays toward centre first meet them. -> (points, normals)"""
    P, N = [], []
    for d in dirs:
        d = unit(vec(*d))
        o = vec(*centre) + d * far
        h = tree.ray_cast(Vector(o), Vector(-d), far)
        if h[0] is None:
            continue
        n = np.array(h[1])
        n = n if n @ d > 0 else -n
        P.append(np.array(h[0]) + n * off)
        N.append(n)
    for _ in range(2):
        P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
        N = [N[0]] + [unit(N[i - 1] + N[i] + N[i + 1]) for i in range(1, len(N) - 1)] + [N[-1]]
    return P, N


def u_at(T, z, x):
    """Angle on a torso surface where the front is x metres from the middle."""
    lo, hi = 0.0, 85.0
    for _ in range(24):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if T.P(z, m)[0] < x else (lo, m)
    return lo


def cuff_band(M, A, t0, t1, mat, off=.0012, th=.0042, art=None, mirror=True):
    """Buttoned band at the end of a long sleeve."""
    def own(d):
        art_cloth(seams=(.0040,))(d)
        d.bolt(d.w * .30, 0, .0042)
    plate(M, A, (t0, t1), (-180, 180), off, th, mat, "x", bev=.0018, step=.014, lip=.004, mirror=mirror, back=True, art=art or own)


def gloves_on(D, mat, t0=None, thick=.0021, half=False, name="Gloves", swell=0.0):
    """Close-fitting gloves made from the hands themselves. half: fingers stay bare."""
    P = D.P
    c = P.P[P.F].mean(1)
    Q = c * vec(1, 1, 1)
    Q[:, 0] = np.abs(Q[:, 0])
    t, off = arm_run(Q)
    k = (t > (L_ARM - .035 if t0 is None else t0)) & (c[:, 2] > .55) & (np.abs(c[:, 0]) > .30)
    if half:
        for n, j in fingers():
            j = [np.asarray(q, float) for q in j]
            ax = unit(j[2] - j[1]) if n != "thumb" else unit(j[2] - j[1])
            cut = j[1] - ax * .006
            near = np.min([np.linalg.norm(Q - (j[1] + (j[3] - j[1]) * s), axis=1) for s in np.linspace(-.2, 1.1, 12)], 0) < .0145
            k &= ~(((Q - cut) @ ax > 0) & near)
    ob = body_part(P, np.flatnonzero(k), name, 0)
    V, N = np.array([v.co for v in ob.data.vertices]), np.array([v.normal for v in ob.data.vertices])
    run, _ = arm_run(np.abs(V) * vec(1, 0, 0) + V * vec(0, 1, 1))
    ob.data.vertices.foreach_set("co", (V + N * (thick + swell * smooth(L_ARM + .02, L_ARM - .03, run))[:, None]).ravel())
    ob.data.attributes.new("cid", "INT", "FACE").data.foreach_set("value", [-1] * len(ob.data.polygons))
    ob.data.materials.append(D.mats[mat])
    metric_uvs(ob)
    ob.data.update()
    ob["own"] = 1
    D.garments.append((ob, None))
    return ob


# ------------------------------------------------------------------ things ---
def tablet(M, fr, bone, w=.150, h=.215, th=.0095, lit=True):
    """Data tablet with a rubber edge and a screen full of readings."""
    o, x, y, n = fr
    s = Flat((o, x, y, n))
    plate(M, s, (-h / 2, h / 2), (-w / 2, w / 2), -th / 2, th, "dark", bone, bev=.0032, step=.06, lip=.004, back=True, art=art_plain)

    def screen(d):
        d.sink(d.rim * 0 - 1, .0003, .0003)
        g = np.random.default_rng(4)
        for i in range(11):
            y0 = d.t * (.42 - .078 * i)
            for j in range(1 if i > 6 else 2):
                L = d.w * g.uniform(.10, .38)
                x0 = d.w * (-.44 + .47 * j)
                d.paint("glow", np.maximum(np.abs(d.x - x0 - L / 2) - L / 2, np.abs(d.y - y0) - .0011), g.uniform(.35, .9))
        r = np.hypot(d.x - d.w * .22, d.y + d.t * .22)
        d.paint("glow", np.abs(r - d.w * .17) - .0009, .9)
        d.paint("glow", np.maximum(np.abs(r - d.w * .11) - .0030, np.abs(np.arctan2(d.y + d.t * .22, d.x - d.w * .22)) - 1.9), .7)
        d.paint("glow", np.abs(d.rim - .004) - .0004, .5)
    plate(M, Flat((o + n * th / 2, x, y, n)), (-h * .43, h * .45), (-w * .44, w * .44), .0002, .0010, "dark", bone, bev=.0005, step=.08, lip=.002, art=screen if lit else art_plain)
    for sy in (-1, 1):
        for sx in (-1, 1):
            box(M, (o + x * sx * w * .47 + y * sy * h * .47, x, y, n), (w * .13, h * .10, th * 1.35), "rubber", bone, .0025, 1)
    lathe(M, [(.0050, 0), (.0050, .0012), (.0038, .0016)], o + n * th / 2 - y * h * .465, n, "steel", bone, 10, wear=False)


def clipboard(M, fr, bone, w=.165, h=.235):
    o, x, y, n = fr
    s = Flat((o, x, y, n))
    plate(M, s, (-h / 2, h / 2), (-w / 2, w / 2), -.0018, .0036, "leather", bone, bev=.0012, step=.08, lip=.003, back=True, art=art_plain)

    def page(d):
        d.paint("trim", d.rim * 0 - 1, 1)
        for i in range(13):
            y0 = d.t * (.36 - .062 * i)
            L = d.w * (.36 if i % 4 == 3 else .43)
            d.paint("cut", np.maximum(np.abs(d.x) - L, np.abs(d.y - y0) - .0006), .75)
            if i % 2:
                d.paint("cut", d.box(-d.w * .40, y0 + .006, .005, .005, 0, .0005), .8)
    plate(M, Flat((o + n * .0018 - y * .006, x, y, n), .15), (-h * .45, h * .45), (-w * .46, w * .46), .0002, .0014, "paper", bone, bev=.0004, step=.05, lip=.002, art=page)
    box(M, (o + n * .0055 + y * h * .455, x, y, n), (w * .52, .020, .0055), "steel", bone, .0018, 1)
    lathe(M, [(.0055, -.030), (.0055, .030)], o + n * .0090 + y * h * .470, x, "steel", bone, 10)


def holster(M, fr, bone, mat="leather", side=1):
    """Belt holster with the grip of a pistol standing out of it. fr: upright frame on the hip."""
    o, x, y, n = fr
    s = Flat((o, x, y, n), 2.0)
    plate(M, s, (-.135, .040), (-.034, .034), 0, .0060, mat, bone, bev=.0024, step=.022, lip=.005, back=True, U0=[(0, -.020), (.4, -.027), (.8, -.034), (1, -.030)], U1=[(0, .018), (.4, .024), (.8, .034), (1, .030)], art=art_leather)
    plate(M, Flat((o + n * .006, x, y, n), 2.0), (-.132, .018), (-.032, .032), 0, .0235, mat, bone, bev=.0080, step=.018, lip=.005, U0=[(0, -.017), (.4, -.024), (.9, -.031), (1, -.026)], U1=[(0, .015), (.4, .021), (.9, .031), (1, .018)],
          h=lambda a, b: .004 * math.sin(math.pi * b), art=art_leather)
    c = o + n * .018
    f = side
    box(M, (c + y * .030, x, y, n), (.034, .050, .0225), "gun", bone, .0030, 2)                                   # slide
    for k in range(4):
        box(M, (c + y * (.034 + .0045 * k) - x * f * .012, x, y, n), (.010, .0018, .0236), "dark", bone, .0004, 1)
    ax = unit(y * .55 - x * f * .84)
    sx = unit(np.cross(ax, n))
    g = c + y * .036 - x * f * .034
    box(M, (g + ax * .012, sx, ax, n), (.029, .078, .0245), "dark", bone, .0062, 2, taper=(1.0, 1.0))
    box(M, (g + ax * .010, sx, ax, n), (.021, .056, .0272), "rubber", bone, .0040, 2)
    box(M, (g + ax * .053, sx, ax, n), (.031, .008, .0262), "gun", bone, .0022, 1)
    tube(M, [c + y * .006 - x * f * .016, c - y * .010 - x * f * .030, c + y * .012 - x * f * .046, c + y * .024 - x * f * .040], .0022, "gun", bone, 6, 9)
    p = c + n * .0145
    strap(M, [p - x * f * .030 + y * .050, p - x * .004 + y * .030 + n * .002, p + x * f * .016 - y * .006 + n * .001], [n, n, n], .014, .0028, mat, bone, 7)
    lathe(M, [(.0055, 0), (.0055, .002), (.0035, .0034)], p + x * f * .012 + y * .000 + n * .0035, n, "brass", bone, 10, wear=False)


def spectacles(D, w=.0245, h=.0205, mat="steel", out=.0165, thick=.0013, round_=2.6, low=.0015, tint=None, bridge=.004):
    """Glasses on the nose; the clear lenses become their own see-through part."""
    M, P, H = D.X, D.P, "DEF-spine.006"
    V, F = [], []
    front = min(float(e[1] - e[3]) for e in P.eyes) - out
    for e, sd in zip(P.eyes, (1, -1)):
        c = vec(e[0] + sd * .0010, front + .0015, e[2] - low)
        ring = []
        for k in range(28):
            a = 2 * math.pi * k / 28
            q = (abs(math.cos(a)) ** round_ + abs(math.sin(a)) ** round_) ** (-1 / round_)
            px, pz = q * math.cos(a) * w, q * math.sin(a) * h
            ring.append(c + vec(px, 5.0 * (px * sd > 0) * (px * sd) ** 2 * .9, pz))
        ring.append(ring[0])
        tube(M, ring, thick, mat, H, 6, 40)
        k0 = len(V)
        V += [tuple(p) for p in ring[:-1]] + [tuple(c + vec(0, -.0012, 0))]
        F += [[k0 + k, k0 + (k + 1) % 28, k0 + (k + 2) % 28, k0 + 28] for k in range(0, 28, 2)]
        ear, pts = ear_spot(P, sd)
        top = pts[pts[:, 2].argmax()]
        hx = c + vec(sd * w * 1.02, .0025, h * .35)
        for zz in (0,):
            box(M, up_frame(hx + vec(sd * .001, .002, 0), (0, -1, 0)), (.0050, .0060, .0050), mat, H, .0008, 1)
        tube(M, [hx, hx + vec(sd * .004, .012, .0005), vec(sd * (abs(top[0]) * .5 + abs(hx[0]) * .5 + .0035), (hx[1] + top[1]) / 2, (hx[2] + top[2]) / 2 + .003), vec(sd * abs(top[0]) * .985, top[1] - .010, top[2] + .0035), vec(sd * abs(top[0]) * .965, top[1] + .016, top[2] - .004), vec(sd * abs(top[0]) * .95, top[1] + .030, top[2] - .024)], thick * .95, mat, H, 6, 22)
        nb = vec(sd * .0085, front + .0065, e[2] - .012)
        lathe(M, [(.0030, 0), (.0034, .0008), (.0020, .0014)], nb, unit(vec(sd * .9, .5, 0)), "rubber", H, 8, wear=False)
        tube(M, [nb, c + vec(-sd * w * .97, .001, -.001)], .0006, mat, H, 5, 4)
    a, b = P.eyes[0], P.eyes[1]
    z = (a[2] + b[2]) / 2 - low + bridge
    tube(M, [vec(a[0] - w * .96, front + .0015, z), vec(0, front - .0030, z + .0030), vec(b[0] + w * .96, front + .0015, z)], thick, mat, H, 6, 9)
    me = bpy.data.meshes.new("Lenses")
    me.from_pydata(V, [], F)
    me.uv_layers.new(name="UVMap")
    ob = bpy.data.objects.new("Lenses", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(glass_material(tint))
    g = ob.vertex_groups.new(name=H)
    g.add(list(range(len(V))), 1.0, "REPLACE")
    D.lenses = ob


def headset(D, head=True, mic=1, gap=.017, mat="dark", pad="rubber", neck=None, r=.031, ring="light"):
    """Big working headset over the ears, or hanging round the neck (neck: list of points for the band)."""
    M, P = D.X, D.P
    bone = "DEF-spine.006" if head else "DEF-spine.003"
    if head:
        T = tree_of(D.skins[0])
        c0, e0 = ear_spot(P, 1)
        cup = {sd: (vec(sd * (abs(c0[0]) + .004), c0[1] - .002, c0[2] + .001), unit(vec(sd, -.10, .06))) for sd in (1, -1)}
        ctr = vec(0, c0[1] + .004, c0[2] + .018)
        pts, nr = wrap_path(T, ctr, [(math.sin(rad(a)), .02, math.cos(rad(a))) for a in range(-84, 85, 12)], gap)
    else:
        pts, nr, cup = neck
    strap(M, pts, nr, .021, .0036, mat, bone, 26)
    strap(M, [p - n * .0038 for p, n in zip(pts, nr)][3:-3], nr[3:-3], .025, .0040, pad, bone, 18)
    for sd, e in ((1, pts[-1]), (-1, pts[0])):
        c, n = cup[sd]
        for k in (-1, 1):
            v = unit(np.cross(n, vec(0, 0, 1)))
            tube(M, [e + v * k * .0070, c + n * .017 + v * k * .0070 + (e - c) * .15], .0018, "steel", bone, 6, 7)
        lathe(M, [(r * .55, -.002), (r * .98, .000), (r * 1.04, .005), (r * .98, .0115)], c, n, pad, bone, 24, caps=(False, False))
        lathe(M, [(r * .98, .0105), (r, .0125), (r, .0190), (r * .90, .0245), (r * .62, .0262), (r * .60, .0250), (r * .40, .0250), (r * .38, .0265), (.001, .0268)], c, n, mat, bone, 24)
        lathe(M, [(r * .56, .0251), (r * .56, .0258), (r * .47, .0258)], c, n, ring, bone, 24, wear=False, caps=(False, False))
        if mic == sd:
            if head:
                e_ = vec(sd * .030, float(P.J["mouth"][1]) - .068, float(P.J["mouth"][2]) - .026)
                m_ = [c + n * .018 + vec(0, -.012, -.012), c + n * .020 + vec(0, -.040, -.046), vec(sd * .062, float(P.J["mouth"][1]) - .040, float(P.J["mouth"][2]) - .034), e_]
            else:
                m_ = [c + n * .018, c + n * .024 + vec(sd * .01, -.030, -.012), c + n * .026 + vec(sd * .004, -.055, -.040)]
                e_ = m_[-1]
            tube(M, m_, .0020, mat, bone, 6, 16)
            lathe(M, [(.0020, 0), (.0058, .003), (.0066, .010), (.0050, .017), (.0010, .019)], e_, unit(m_[-1] - m_[-2]), pad, bone, 12)


def skull(D, gap=.0, centre=(0, -.010, 1.775)):
    """Smooth dome over head and hair for hats: t = height angle in degrees, u = way round (0 front, 90 left)."""
    T = tree_of(D.skins[0])
    c = vec(*centre) + vec(0, float(D.P.J["head"][1]) * .5, 0)
    el, us = np.arange(-24, 91, 6.0), ROUND
    R = np.zeros((len(el), len(us)))
    for i, e in enumerate(el):
        for j, u in enumerate(us):
            d = vec(math.sin(rad(u)) * math.cos(rad(e)), -math.cos(rad(u)) * math.cos(rad(e)), math.sin(rad(e)))
            h = T.ray_cast(Vector(c + d * .4), Vector(-d), .4)
            R[i, j] = np.linalg.norm(np.array(h[0]) - c) if h[0] is not None else .10
    ears = (el[:, None] < 14) & (np.abs(np.abs(us) - 96) < 30)          # look past the ears
    side = np.interp(np.abs(us), [60, 132], [0, 1])
    for i in range(len(el)):
        a, b = R[i, np.abs(us) == 60].mean(), R[i, np.abs(us) == 135].mean()
        R[i] = np.where(ears[i], np.minimum(R[i], a + (b - a) * side), R[i])
    for _ in range(4):
        R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
        R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    R[-1] = R[-1].mean()
    G = np.array([[c + vec(math.sin(rad(u)) * math.cos(rad(e)), -math.cos(rad(u)) * math.cos(rad(e)), math.sin(rad(e))) * (R[i, j] + gap) for j, u in enumerate(us)] for i, e in enumerate(el)])
    return Net(G, us, c, True, el)


def cap(D, mat, turned=False, gap=.012, badge=None, under=None):
    """Soft six-panel cap. turned: worn back to front, with its strap across the forehead."""
    M, H = D.X, "DEF-spine.006"
    K = skull(D, gap)
    way = 180 if turned else 0
    low = lambda u: 13 - 9 * math.cos(rad(u))                            # sits higher over the forehead than at the nape

    def crown(d):
        art_cloth(seams=())(d)
        for k in range(6):
            q = np.abs((d.x / d.w * 6 + .5 + 6) % 1 - .5) / 6 * d.w * np.clip(1.02 - (d.y / d.t + .5), .02, 1)
            d.groove(q, .0006, .0010, .5)
            d.stitch(np.abs(q - .0042), d.y, pitch=.0046, r=.0005)
        for k in range(4):
            d.stitch(np.abs(d.y + d.t * .5 - .010 - .0055 * k), d.x, pitch=.0046, r=.0005)
    off = lambda a, b: .010 * math.sin(math.pi * min(1, a * 1.15)) * (.6 + .4 * math.cos(2 * math.pi * b))
    u0 = -180 + (0 if not turned else 0)
    plate(M, K, (0, 86), (-180, 180), .0010, .0028, mat, H, bev=.0012, step=.016, lip=.004, back=True, T0=lambda b: 22 - low(-180 + 360 * b) + (0 if not turned else 34 * math.exp(-(((-180 + 360 * b)) / 21) ** 2)), T1=86, h=off, art=crown)
    p, x, y, n = on(K, 88, 0, .012)
    lathe(M, [(.0085, -.002), (.0085, .002), (.0050, .0045), (.001, .005)], K.P(90, 0) + vec(0, 0, .0035), (0, 0, 1), mat, H, 12)
    # the peak
    us = np.linspace(-62, 62, 13)
    rows = []
    for t in np.linspace(0, 1, 7):
        row = []
        for u in us:
            a = 22 - low(u + way) + .5
            p0 = K.P(a, u + way)
            d = p0 - K.C(0, 0)
            d = unit(vec(d[0] * .55, d[1], 0))
            L = .072 * math.cos(rad(u) * 1.40) ** .55 if abs(u) < 63 else 0
            q = p0 + d * L * t + vec(0, 0, -.016 * t ** 1.5 * (1 + .8 * (u / 62) ** 2) - .004 * t)
            row.append(q)
        rows.append(row)
    pk = Net(rows, us, lambda t, u: K.C(0, 0) - vec(0, 0, .5), False)
    plate(M, pk, (0, 1), (-62, 62), -.001, .0036, mat, H, bev=.0016, step=.013, lip=.004, back=True, art=lambda d: [d.stitch(np.abs(d.rim - .0045 - .0065 * k), d.arc, pitch=.0046, r=.0005) for k in range(5)])
    if turned:                                                           # size strap below the half-moon gap
        surf_strap(M, K, [(17, -26 + 6.5 * k) for k in range(9)], -.0035, .017, .0024, mat, H, 14)
        box(M, on(K, 17, 9, .0005), (.016, .020, .0030), "brass", H, .0010, 1)
    elif badge:
        badge(K)
    return K


def peaked_cap(D, mat, band, peak="glossy", gap=.012, badge=None):
    """Officer's cap: stiff band, wide soft crown and a polished peak."""
    M, H = D.X, "DEF-spine.006"
    K = skull(D, gap)
    base = lambda u: 26 - 6 * math.cos(rad(u))                           # tilt: lower at the back
    ring = lambda u, up, out: K.P(base(u), u) + unit((K.P(base(u), u) - K.C(0, 0)) * vec(1, 1, 0)) * out + vec(0, 0, up)
    rows = [[ring(u, z, o) for u in ROUND] for z, o in ((-.004, .0010), (.012, .0016), (.030, .0022))]
    b = Net(rows, ROUND, K.C(0, 0))
    plate(M, b, (0, 1), (-180, 180), 0, .0034, band, H, bev=.0014, step=.014, lip=.004, back=True, art=art_cloth(seams=(.0035,)))
    prof = ((.028, .002, 1), (.040, .010, 1), (.052, .026, 1), (.060, .036, 1), (.066, .034, 1), (.069, .022, 1), (.070, .0, .72), (.071, .0, .35), (.0715, .0, .04))
    top = K.C(0, 0) * vec(1, 1, 0)
    rows = []
    for z, o, k in prof:
        r_ = []
        for u in ROUND:
            p = ring(u, z + .016 * math.cos(rad(u)) * float(smooth(.028, .060, z)), o)
            mid = vec(top[0], top[1], p[2] if k == 1 else ring(0, .066, 0)[2] * .5 + ring(180, .066, 0)[2] * .5 + .004)
            r_.append(p if k == 1 else mid + (p - mid) * vec(k, k, k * .7))
        rows.append(r_)
    c = Net(rows, ROUND, K.C(0, 0))
    plate(M, c, (0, 1), (-180, 180), 0, .0030, mat, H, bev=.0010, step=.014, lip=.003, h=lambda a, b_: .0022 * math.sin(2 * math.pi * b_ * 5 + 3 * a) * math.sin(math.pi * a), art=lambda d: [d.groove(np.abs(d.y - d.t * (-.5 + .40)), .0009, .0012, .5), d.stitch(np.abs(d.y - d.t * (-.5 + .40) - .004), d.x, pitch=.005, r=.0005)])
    us = np.linspace(-64, 64, 13)
    rows = [[ring(u, .001 - .030 * t ** 1.15 * (1 - .25 * (u / 64) ** 2), .003) + unit(vec(math.sin(rad(u)) * .5, -math.cos(rad(u)), 0)) * (.056 * math.cos(rad(u) * 1.38) ** .6 if abs(u) < 65 else 0) * t for u in us] for t in np.linspace(0, 1, 6)]
    pk = Net(rows, us, lambda t, u: K.C(0, 0) - vec(0, 0, .4), False)
    plate(M, pk, (0, 1), (-64, 64), -.0008, .0030, peak, H, bev=.0014, step=.012, lip=.004, back=True, art=lambda d: [d.groove(np.abs(d.rim - .004), .0007, .0008, .3)])
    strap(M, [ring(u, .004, .0062) for u in range(-78, 79, 12)], [unit((ring(u, 0, .01) - K.C(0, 0)) * vec(1, 1, 0)) for u in range(-78, 79, 12)], .009, .0026, "brass", H, 26, art=lambda d: [d.groove(np.abs(((d.y / .006) % 1) - .5) * .006 - .0006, .0008, .0010, .4)])
    for u in (-80, 80):
        n = unit((ring(u, 0, .01) - K.C(0, 0)) * vec(1, 1, 0))
        lathe(M, [(.0066, 0), (.0066, .003), (.004, .005), (.001, .0055)], ring(u, .004, .0055), n, "brass", H, 12)
    if badge:
        n = unit((ring(0, .02, .01) - ring(0, .02, 0)))
        badge(M, up_frame(ring(0, .045, .019), unit(n + vec(0, 0, .25))), H)
    return K


def wings(M, fr, bone, s=1.0, mat="brass"):
    """Flight badge: a disc between two swept wings."""
    o, x, y, n = fr
    lathe(M, [(.0075 * s, 0), (.0075 * s, .0022), (.0058 * s, .0030), (.0050 * s, .0022), (.001, .0030)], o, n, mat, bone, 16)
    for sg in (-1, 1):
        for k in range(4):
            a0, L = .0065 * s, (.036 - .006 * k) * s
            c = o + y * (.0042 - .0033 * k) * s
            q = Flat((c, x * sg, y, n))
            plate(M, q, (-.0014 * s, .0014 * s), (a0, L), .0002 + .0002 * k, .0016, mat, bone, bev=.0005, step=.02, lip=.001, T0=[(0, -.0016 * s), (1, .0022 * s)], T1=[(0, .0014 * s), (1, .0034 * s)])


def medal_row(M, D, z, x0, n, bone, ribbons=("band", "trim"), drop=True, step=.0165, gap=.0012):
    """A row of small medals on coloured ribbons."""
    for k in range(n):
        fr = D.spot(x0 + step * k, z, gap, wide=.008)
        c = ribbons[k % len(ribbons)]
        plate(M, Flat(fr), (-.012, .010), (-.0070, .0070), 0, .0018, c, "x", bev=.0006, step=.03, lip=.002, art=lambda d, k=k: [d.paint("accent" if k % 3 else "decal", np.abs(d.x) - .0016), d.paint("decal" if k % 2 else "accent", np.abs(np.abs(d.x) - .0050) - .0007)])
        if drop:
            e = fr[0] - fr[2] * .0195 + fr[3] * .0012
            if k % 2:
                lathe(M, [(.0074, 0), (.0074, .0016), (.0058, .0024), (.0052, .0016), (.001, .0020)], e, fr[3], "brass", bone, 14)
            else:
                for a in range(4):
                    d = fr[1] * math.cos(rad(45 + 90 * a)) + fr[2] * math.sin(rad(45 + 90 * a))
                    box(M, (e + d * .0040 + fr[3] * .001, np.cross(d, fr[3]), d, fr[3]), (.0055, .0078, .0018), "brass", bone, .0005, 1, taper=(1.35, 1))
                lathe(M, [(.0026, .0016), (.0022, .0026), (.0004, .0030)], e, fr[3], "steel", bone, 8, wear=False)


def lay_on(tree, pts, off=.002, frm=(0, 0, 1)):
    """Drop points onto the clothes along a direction. -> (points, normals)"""
    P, N = [], []
    f = unit(vec(*frm))
    for p in pts:
        h = tree.ray_cast(Vector(vec(*p) + f * .25), Vector(-f), .6)
        if h[0] is None:
            h = tree.find_nearest(Vector(p))
        n = np.array(h[1])
        n = n if n @ f > 0 else -n
        P.append(np.array(h[0]) + n * off)
        N.append(n)
    for _ in range(3):
        N = [N[0]] + [unit(N[i - 1] + N[i] + N[i + 1]) for i in range(1, len(N) - 1)] + [N[-1]]
        P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
    return P, N


def epaulettes(M, ob, mat="trim", x0=.078, x1=.176, y=.012, w=.046, stars=2, border="accent", button="brass", off=.0035, metal="brass", board=True):
    """Shoulder boards lying along the seam of each shoulder, with a button at the neck end and metal stars."""
    T = tree_of(ob)
    for sg in (1, -1):
        P, N = lay_on(T, [(sg * (x0 + (x1 - x0) * k / 7), y + .006 * k / 7, 1.4) for k in range(8)], off)

        def art(d):
            d.paint(border, np.abs(d.rim - .0040) - .0014, 1.0)
            d.raise_(np.abs(d.rim - .0040) - .0014, .0006, .0008)
            if board:
                d.stitch(np.abs(d.rim - .0075), d.x + d.y, pitch=.0045, r=.0004)
        strap(M, P, N, w, .0042, mat, "x", 11, art=art)
        S = lambda k: (P[k], N[k], unit(P[min(k + 1, 7)] - P[max(k - 1, 0)]))
        p, n, _ = S(1)
        lathe(M, [(.0070, 0), (.0074, .0020), (.0060, .0034), (.0040, .0030), (.001, .0036)], p + n * .0040, n, button, "x", 14)
        for j in range(stars):
            p, n, t_ = S(5 - 2 * j if stars < 3 else 6 - 2 * j)
            q = unit(np.cross(n, t_))
            pts = []
            for i in range(4):
                a = math.pi / 4 + i * math.pi / 2
                e = t_ * math.cos(a) + q * math.sin(a)
                box(M, (p + n * .0050 + e * .0032, unit(np.cross(e, n)), e, n), (.0052, .0100, .0026), metal, "x", .0007, 1, taper=(.30, 1))
            lathe(M, [(.0030, .0052), (.0026, .0066), (.0004, .0070)], p, n, metal, "x", 10, wear=False)


def braid(M, pts, r, mat, bone, n=40):
    """Plaited cord: two strands twisting round each other."""
    pts = [np.asarray(p, float) for p in path_points(pts, n)]
    L = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])])])
    for ph in (0, math.pi):
        out = []
        for i, p in enumerate(pts):
            t = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            a = unit(np.cross(t, vec(.2, -1, .1)))
            b = np.cross(t, a)
            w = ph + L[i] / (r * 5.2) * math.pi
            out.append(p + (a * math.cos(w) + b * math.sin(w)) * r * .62)
        tube(M, out, r * .66, mat, bone, 6, n)


def shoulder_cord(M, T, mat="brass", bone="DEF-spine.003", side=-1, r=.0036):
    """Two loops of plaited cord from the shoulder to the breast."""
    p = lambda z, x, o: T.P(z, side * u_at(T, z, x)) + T.N(z, side * u_at(T, z, x)) * o
    for a in ([(1.452, .150), (1.395, .148), (1.330, .128), (1.300, .092), (1.322, .058), (1.362, .040)], [(1.450, .144), (1.400, .136), (1.352, .114), (1.335, .086), (1.348, .060), (1.372, .044)]):
        braid(M, [p(z, x, .0062) for z, x in a], r, mat, bone, 44)
    e = p(1.366, .042, .004)
    n = T.N(1.366, side * u_at(T, 1.366, .042))
    lathe(M, [(.0085, 0), (.0090, .0045), (.0070, .0080), (.0045, .0078), (.001, .0090)], e, n, mat, bone, 14)
    for k in (-1, 1):                                                    # metal tips
        q = p(1.350, .036 + k * .006, .0075)
        d = unit(vec(side * k * .10, 0, -1))
        tube(M, [e + n * .003, q + n * .002, q + d * .022], r * .7, mat, bone, 6, 8)
        lathe(M, [(r * .8, 0), (r * 1.15, .004), (r * 1.05, .020), (r * .55, .032), (.0004, .036)], q + d * .020, d, mat, bone, 10)


def collar_pins(M, net, u=24, mat="brass", s=1.0, bone="DEF-spine.004"):
    """A small bar and star on each side of a standing collar."""
    for sg in (1, -1):
        n = net.N(.52, sg * u)
        c = net.P(.52, sg * u) - net.C(.52, sg * u)
        n = n if n @ c > 0 else -n
        o, x, y, n = up_frame(net.P(.52, sg * u) + n * .0036, n)
        box(M, (o - y * .0060 * s, x, y, n), (.019 * s, .0034 * s, .0024), mat, bone, .0006, 1)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            e = x * math.cos(a) + y * math.sin(a)
            box(M, (o + y * .0040 * s + e * .0028 * s, unit(np.cross(e, n)), e, n), (.0048 * s, .0086 * s, .0024), mat, bone, .0006, 1, taper=(.30, 1))


def patch_pocket(M, s, z, u, w, h, mat, bone="x", deep=.016, off=.0008, flap=True, button="brass", art=None):
    """Bellows pocket sewn onto cloth: a real, slightly bulging bag with its flap. s: surface under it."""
    r = np.linalg.norm(s.P(z, u) - s.C(z, u))
    du = math.degrees(w / 2 / r)
    plate(M, s, (z - h, z), (u - du, u + du), off, deep, mat, bone, bev=.0062, step=.014, lip=.004, h=lambda a, b: .0045 * math.sin(math.pi * a) * math.sin(math.pi * b),
          art=art or art_cloth(seams=(.0040, .0085)))
    if flap:                                                             # sewn on above the pocket, then lying over it
        f = Sculpt(s, lambda t, v: off + .0035 + (deep + .0030) * float(smooth(z + .016, z - .016, t)) + .0035 * float(smooth(z - .01, z - h * .3, t)))
        plate(M, f, (z - h * .34, z + .022), (u - du * 1.05, u + du * 1.05), 0, .0038, mat, bone, bev=.0017, step=.012, lip=.004, back=True, T0=[(0, z - h * .30), (.5, z - h * .40), (1, z - h * .30)], art=art_cloth(seams=(.0035,)))
        if button:
            n = f.N(z - h * .29, u)
            lathe(M, [(.0062, 0), (.0066, .0016), (.0050, .0030), (.0030, .0024), (.0006, .0024)], f.P(z - h * .29, u) + n * .0036, n, button, bone if bone != "x" else "DEF-spine.002", 12, wear=False)


def big_wrench(M, o, d, face, L=.34, bone="DEF-spine", mat="gun"):
    """Heavy adjustable wrench. o: middle of the jaw, d: down the handle, face: normal of its flat side."""
    d = unit(d)
    n = unit(vec(*face) - d * (vec(*face) @ d))
    x = np.cross(d, n)
    s = Flat((o, x, d, n))
    plate(M, s, (.030, L), (-.016, .016), -.0065, .0130, mat, bone, bev=.0035, step=.03, lip=.003, back=True, U0=[(0, -.0165), (.25, -.0115), (.8, -.0140), (1, -.0175)], U1=[(0, .0165), (.25, .0115), (.8, .0140), (1, .0175)], art=lambda q: [q.sink(np.maximum(np.abs(q.x) - .0055, np.abs(q.y) - q.t * .32), .0024, .0016)])
    plate(M, s, (-.012, .036), (-.033, .030), -.0085, .0170, mat, bone, bev=.0045, step=.02, lip=.003, back=True, U0=[(0, -.030), (.5, -.034), (1, -.018)], U1=[(0, .020), (.5, .031), (1, .018)])
    plate(M, s, (-.048, -.008), (-.034, -.013), -.0080, .0160, mat, bone, bev=.0035, step=.02, lip=.003, back=True, U0=[(0, -.026), (1, -.034)])                              # fixed jaw
    plate(M, s, (-.036, .004), (.009, .029), -.0070, .0140, "steel" if mat != "steel" else "gun", bone, bev=.0030, step=.02, lip=.003, back=True)                                # sliding jaw
    lathe(M, [(.0078, -.0075)] + [(.0078 + .0010 * (k % 2), -.0065 + .0013 * k) for k in range(11)] + [(.0078, .0075)], o + x * .013 + d * .018, x, "brass", bone, 14)
    lathe(M, [(.0085, -.0085), (.0095, -.0070), (.0095, .0070), (.0085, .0085)], o + d * (L - .014), n, "dark", bone, 14)


def scanner(M, fr, bone, lit=True):
    """Pistol-grip stock scanner in a belt clip. fr: upright frame on the hip."""
    o, x, y, n = fr
    c = o + n * .022
    box(M, (c + y * .012, x, y, n), (.066, .088, .030), "enamel", bone, .0065, 2)
    box(M, (c - y * .070, x, y, n), (.034, .092, .026), "rubber", bone, .0070, 2, taper=(.92, 1))
    plate(M, Flat((c + y * .018 + n * .0152, x, y, n)), (-.027, .027), (-.026, .026), 0, .0016, "dark", bone, bev=.0006, step=.03, lip=.002,
          art=lambda d: [d.paint("glow", d.rim * 0 - 1, .10)] + [d.paint("glow", d.box(-.006 + .004 * (k % 2), .015 - .0085 * k, .034 - .010 * (k % 3), .0022, 0, .0005), .9) for k in range(4)] + [d.paint("glow", np.maximum(np.abs(((d.x / .0036) % 1) - .5) * .0036 - .0010, d.box(0, -.0175, .042, .009)), .8)])
    for k in range(3):
        box(M, (c - y * .020 + x * (k - 1) * .017 + n * .0150, x, y, n), (.012, .008, .0040), "accentp" if k == 1 else "rubber", bone, .0014, 1)
    box(M, (c + y * .066, x, y, n), (.052, .026, .024), "dark", bone, .0050, 2)
    lathe(M, [(.0085, 0), (.0100, .003), (.0100, .008), (.0080, .010), (.0074, .006), (.001, .006)], c + y * .077, y, "light" if lit else "dark", bone, 14, wear=False)
    box(M, (c - y * .036 - x * .020, x, y, n), (.010, .022, .014), "accentp", bone, .0030, 1)
    tube(M, [c - y * .114, c - y * .145 + x * .015, c - y * .120 + x * .045, c - y * .050 + x * .052, c - y * .004 + x * .040], .0021, "rubber", bone, 6, ribs=12)
    box(M, (o + n * .004 + y * .020, x, y, n), (.040, .050, .010), "dark", bone, .0030, 1)


def cloth_rope(M, pts, nrm, w, th, mat, bone="x", seg=16, n=None, seed=1, crush=1.0):
    """Twisted, folded-up cloth such as an empty sleeve. w, th: half width and half thickness along the way."""
    n = n or max(12, len(pts) * 7)
    P, Nn = path_points(pts, n), path_points(nrm, n)
    wf, tf = curve(w), curve(th)
    L = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])])
    A = np.arange(seg) * 2 * math.pi / seg
    rings = []
    for i, p in enumerate(P):
        T = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        b = unit(np.cross(T, Nn[i]))
        c = np.cross(b, T)
        c = c if c @ Nn[i] > 0 else -c
        k = i / (n - 1)
        f = creases(A * 1.4 + L[i] * 14, L[i] * np.full(seg, 11.0), np.full(seg, seed * 3.7), seed, .6) * crush
        g = creases(L[i] * np.full(seg, 34.0), np.cos(A) * 1.6, np.full(seg, seed * 1.9), seed + 5, .7) * crush
        rings.append([p + b * math.cos(a) * wf(k) * (1 + .20 * q) + c * (math.sin(a) * tf(k) * (1 + .60 * q) + .0085 * r) for a, q, r in zip(A, f, g)])
    grid_tube(M, rings, mat, bone)


def tied_top(D, T, z, mat, drop=.135, knot=9, tail=(.25, .21), M=None, art=None, seed=2, rib=None):
    """The top half of a suit peeled down and tied round the waist by its sleeves."""
    M = M or D.K
    us = ROUND
    g = lambda u, k: float(lumps(np.array([[math.sin(rad(u)) * 1.7 + 3, math.cos(rad(u)) * 1.7 + 5, k * 1.3 + seed]]), seed)[0])
    rows = []
    for k, (dz, off) in enumerate(((.022, .0020), (.026, .0100), (.018, .0200), (.000, .0255), (-.022, .0245), (-.045, .0215))):
        rows.append([T.P(z + dz + .006 * g(u, k * .4), u) + unit(T.N(z, u) * vec(1, 1, 0)) * (off + .0040 * g(u * 2, k * .5) * min(1, k)) for u in us])
    base = [T.P(max(z - .060, T.ts[0] + .002), u) for u in us]
    out = [unit(T.N(max(z - .060, T.ts[0] + .002), u) * vec(1, 1, 0)) for u in us]
    for j in range(1, 11):
        k = j / 10
        row = []
        for u, b, n in zip(us, base, out):
            d = drop + .030 * g(u, 9) + .035 * math.cos(rad(u)) * -1
            fold_ = (.0100 + .0060 * g(u, 7)) * smooth(0, .35, k) * math.cos(rad(u) * 11 + 2.8 * g(u, 4) + 1.2 * g(u, k)) + .0055 * g(u * 2.5, k * 3) + .0030 * math.sin(rad(u) * 27 + 5 * g(u, k * 1.5)) * (1 - .5 * k)
            row.append(b + n * (.0200 + .014 * k + fold_) + vec(0, 0, -.010 - (d - .05) * k))
        rows.append(row)
    G = np.array(rows)
    net = Net(G, us, lambda t, u: vec(0, float(G[:, :, 1].mean()), z - .3))
    a, b = net.P(.75, 90) - net.P(.60, 90), net.P(.7, 95) - net.P(.7, 85)
    net.way = 1.0 if np.cross(a, b)[0] > 0 else -1.0
    plate(M, net, (0, 1), (-180, 180), 0, .0034, mat, "x", bev=.0015, step=.0105, lip=.004, back=True, art=art or art_cloth(seams=(.0050, .0090)))
    ctr = T.P(z, knot) + T.N(z, knot) * .038
    for sg, hang, sd in ((1, tail[0], 3), (-1, tail[1], 8)):              # sleeves: from the back, round the hips, through the knot, down
        P_, N_ = [], []
        for u, dz, off in ((sg * 118, .004, .020), (sg * 92, .002, .028), (sg * 66, -.002, .031), (sg * 42, -.004, .033), (sg * 24 + knot * .4, -.002, .034)):
            P_.append(T.P(z + dz, u) + unit(T.N(z, u) * vec(1, 1, 0)) * off)
            N_.append(T.N(z, u))
        f = T.N(z, knot)
        P_ += [ctr + vec(-sg * .004, 0, .004) + f * (.004 if sg > 0 else -.004), ctr + vec(-sg * .022, 0, -.040) + f * .004, ctr + vec(-sg * .034, .004, -.040 - hang * .45), ctr + vec(-sg * .040, .012, -.040 - hang)]
        N_ += [f, f, unit(f + vec(-sg * .2, 0, 0)), unit(f + vec(-sg * .3, 0, 0))]
        cloth_rope(M, P_, N_, [(0, .026), (.35, .024), (.52, .017), (.60, .016), (.72, .030), (1, .040)], [(0, .013), (.35, .013), (.55, .012), (.72, .0105), (1, .0085)], mat, "x", n=52, seed=sd)
        e, d = P_[-1], unit(P_[-1] - P_[-2])                             # its cuff
        cloth_rope(M, [e - d * .006, e + d * .020, e + d * .036], [N_[-1], N_[-1] + vec(.01, 0, 0), N_[-1]], [(0, .0405), (1, .0390)], .0098, rib or mat, "x", n=6, seed=sd + 1, crush=.25)
    x = unit(np.cross(vec(0, 0, 1), T.N(z, knot)))
    f = T.N(z, knot)
    cloth_rope(M, [ctr - f * .016 + vec(0, 0, .030), ctr + f * .012 + vec(0, 0, .026), ctr + f * .022 + x * .004, ctr + f * .012 - vec(0, 0, .030) + x * .008, ctr - f * .012 - vec(0, 0, .036) + x * .010], [vec(0, 0, 1) - f * .2, unit(f + vec(0, 0, .8)), f, unit(f - vec(0, 0, .8)), -vec(0, 0, 1) + f * .1],
               [(0, .020), (.5, .025), (1, .019)], .0100, mat, "x", n=18, seed=12)


def flight_helmet(M, c, fwd, up, bone, name="", mat="enamel", second="accentp"):
    """Pilot's helmet with its visor half up, ear cups and a chin strap."""
    f, u_ = unit(fwd), unit(up)
    s = unit(np.cross(u_, f))
    B = Ball(c, (.128, .122, .104), f, u_, s, 2.25)
    # one shell from brow to nape, cut away round the face
    plate(M, B, (22, 212), (-74, 74), 0, .0075, mat, bone, bev=.0030, step=.016, lip=.004, back=True, T0=[(0, 58), (.12, 48), (.28, 26), (.5, 22), (.72, 26), (.88, 48), (1, 58)],
          art=lambda d: [d.paint("accent", np.maximum(np.abs(d.x) - .016, d.y * 0 - 1), 1.0), d.groove(np.abs(np.abs(d.x) - .021), .0008, .0010, .4), d.paint("decal", np.abs(np.abs(d.x) - .026) - .0014, 1.0), d.groove(np.abs(d.rim - .010), .0009, .0011)])
    for sg in (1, -1):
        plate(M, B, (62, 200), (sg * 60, sg * 88), .0010, .0062, mat, bone, bev=.0026, step=.016, lip=.004, back=True)
        o = c + s * sg * .097 - u_ * .022 - f * .006
        lathe(M, [(.030, -.012), (.0400, -.010), (.0425, .000), (.0415, .010), (.0360, .017), (.0350, .0155), (.0230, .0155), (.0215, .0180), (.001, .0185)], o, s * sg, "dark", bone, 26)
        lathe(M, [(.0290, .0160), (.0290, .0172), (.0255, .0172)], o, s * sg, "light", bone, 26, wear=False, caps=(False, False))
        lathe(M, [(.024, -.010), (.036, -.013), (.038, -.022), (.030, -.026)], o, s * sg, "rubber", bone, 22)
        lathe(M, [(.0095, 0), (.0105, .003), (.0105, .009), (.0070, .011), (.001, .011)], c + s * sg * .102 + u_ * .042 + f * .045, s * sg, "steel", bone, 14)
        # cheek guard under the ear
        plate(M, Flat((o - u_ * .030 + f * .020 - s * sg * .006, f * sg, u_, s * sg), .4), (-.045, .030), (-.036, .036), -.003, .0070, mat, bone, bev=.0026, step=.016, lip=.004, back=True, U0=[(0, -.016), (.5, -.034), (1, -.036)], U1=[(0, .020), (.6, .036), (1, .034)])
    plate(M, Ball(c, (.140, .133, .112), f, u_, s, 2.25), (14, 60), (-62, 62), 0, .0032, "shade", bone, bev=.0012, step=.014, lip=.003, back=True, T0=[(0, 34), (.2, 20), (.42, 15), (.5, 19), (.58, 15), (.8, 20), (1, 34)])
    plate(M, Ball(c, (.140, .133, .112), f, u_, s, 2.25), (57, 66), (-66, 66), -.001, .0060, "dark", bone, bev=.0016, step=.018, lip=.003, back=True)
    e = [c + s * .078 - u_ * .080 + f * .034, c + s * .050 - u_ * .116 + f * .062, c - u_ * .126 + f * .070, c - s * .050 - u_ * .116 + f * .062, c - s * .078 - u_ * .080 + f * .034]
    strap(M, e, [unit(p - (c - u_ * .04)) for p in e], .018, .0030, "leather", bone, 18)
    return c - u_ * .126 + f * .070


def goggles(D, el=30, u=17, r=.0245, gap=.010, mat="brass", glass=(.02, .055, .030), strap_mat="leather", bone="DEF-spine.006", hairgap=.006):
    """Round welding goggles pushed up on the forehead."""
    M = D.X
    K = skull(D, gap)
    low = lambda a: el - 22 * (1 - math.cos(rad(a))) / 2 * 1.0
    K2 = skull(D, gap + hairgap)
    surf_strap(M, K2, [(low(a), a) for a in range(24, 337, 12)], .0, .024, .0032, strap_mat, bone, 60)
    for sg in (1, -1):
        p = K.P(el, sg * u)
        n = unit(K.N(el, sg * u) * vec(.55, 1, .9))
        lathe(M, [(r * 1.02, -.016), (r * 1.16, -.012), (r * 1.10, .004), (r * 1.06, .010)], p, n, "rubber", bone, 26, caps=(False, False))
        lathe(M, [(r * 1.08, .006), (r * 1.18, .008), (r * 1.18, .020), (r * 1.10, .0225), (r * .90, .0225), (r * .88, .0185)], p, n, mat, bone, 26, caps=(False, False))
        lathe(M, [(r * .90, .0188), (r * .6, .0198), (.001, .0202)], p, n, "shade", bone, 26, wear=False, caps=(False, False))
        s = unit(np.cross(vec(0, 0, 1), n)) * sg
        s = s if s[0] * sg > 0 else -s
        box(M, (p + s * r * 1.30 + n * .008, s, np.cross(n, s), n), (.014, .022, .010), mat, bone, .0020, 1)
        for k in range(8):
            a = k * math.pi / 4
            q = np.cross(n, s)
            box(M, (p + (s * math.cos(a) + q * math.sin(a)) * r * 1.19 + n * .014, s * math.cos(a) + q * math.sin(a), n, np.cross(s * math.cos(a) + q * math.sin(a), n)), (.0030, .0090, .0060), mat, bone, .0006, 1)
    a, b = K.P(el, u - 11), K.P(el, -(u - 11))
    n = K.N(el, 0)
    tube(M, [a + n * .009, (a + b) / 2 + n * .013, b + n * .009], .0030, mat, bone, 8, 8)


def plasma_cutter(M, fr, bone):
    """Hand torch: pistol body, copper nozzle, gas line, hot tip."""
    o, x, y, n = fr
    c = o + n * .022
    d = -y
    box(M, (c + y * .020, x, y, n), (.044, .110, .034), "enamel", bone, .0070, 2)
    for k in range(5):
        box(M, (c + y * (.052 - .0095 * k) + n * .0172, x, y, n), (.030, .0042, .0020), "dark", bone, .0007, 1)
    box(M, (c + y * .052 - x * .046, unit(x + y * .35), unit(y - x * .35), n), (.070, .032, .027), "rubber", bone, .0075, 2)
    box(M, (c + y * .022 - x * .034, x, y, n), (.022, .011, .012), "accentp", bone, .0028, 1)
    lathe(M, [(.0165, 0), (.0175, .004), (.0175, .020), (.0150, .024), (.0150, .030), (.0165, .032), (.0165, .036), (.0150, .038), (.0150, .044)], c - y * .034, d, "dark", bone, 18)
    lathe(M, [(.0128, .042), (.0128, .056), (.0100, .066), (.0072, .080), (.0052, .080), (.0046, .074), (.001, .074)], c - y * .034, d, "brass", bone, 18)
    lathe(M, [(.0040, .0745), (.0036, .079), (.001, .081)], c - y * .034, d, "light", bone, 10, wear=False)
    tube(M, [c + y * .074, c + y * .105 - x * .010, c + y * .090 - x * .055, c - y * .020 - x * .070, c - y * .060 - x * .058], .0052, "rubber", bone, 8, ribs=16)
    lathe(M, [(.0140, 0), (.0150, .003), (.0150, .005), (.0125, .0052), (.0120, .0040), (.001, .0040)], c + y * .035 + n * .0168, n, "steel", bone, 16)
    lathe(M, [(.0112, .0042), (.001, .0046)], c + y * .035 + n * .0168, n, "light", bone, 14, wear=False, caps=(False, False))


def whistle(M, o, d, n, bone, mat="brass"):
    """Drill whistle hanging from a ring."""
    d, n = unit(d), unit(n)
    x = np.cross(d, n)
    lathe(M, [(.0098, -.0085), (.0110, -.0072), (.0110, .0072), (.0098, .0085)], o + d * .026, x, mat, bone, 20)
    box(M, (o + d * .018 + n * .0072, x, unit(d * .3 + n), np.cross(x, unit(d * .3 + n))), (.0135, .030, .0085), mat, bone, .0014, 1)
    box(M, (o + d * .0165 + n * .0040, x, d, n), (.0090, .0040, .0030), "dark", bone, .0004, 1)
    lathe(M, [(.0050, -.0010), (.0062, 0), (.0050, .0010)], o + d * .010, x, "steel", bone, 14, caps=(False, False))


def neck_cord(D, M, tree, low, mat="cord", w=.0050, th=.0040, up=((.030, 1.300), (.052, 1.400), (.066, 1.465)), top=1.540, bone="DEF-spine.003", off=.003, back=.080):
    """Cord or chain from a thing on the chest, up both sides and behind the neck. low: where it hangs from."""
    for sg in (1, -1):
        hs, ks = [z for _, z in up], [x for x, _ in up]
        way = [(float(np.interp(z, hs, ks)), z) for z in np.linspace(hs[0], hs[-1], max(4, int((hs[-1] - hs[0]) / .014)))]      # close steps, so it never dips into the cloth
        P_, N_ = lay_on(tree, [(sg * x, -.1, z) for x, z in way], off + w / 2, (0, -1, 0))
        pts = [low] + P_ + [vec(sg * .076, -.012, top - .012), vec(sg * .058, back * .62, top + .006), vec(0, back, top + .010)]
        tube(M, pts, w / 2, mat, bone, 7, 44)


def tree_with(obs, *meshes):
    """Search tree over finished objects and parts still being built (collars, vests)."""
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for o in obs:
        n = len(V)
        V += [tuple(v.co) for v in o.data.vertices]
        F += [tuple(i + n for i in p.vertices) for p in o.data.polygons]
    for M in meshes:
        n = len(V)
        V += [tuple(map(float, p)) for p in M.v]
        F += [tuple(int(i) + n for i in f) for f in M.f]
    return BVHTree.FromPolygons(V, F)


def round_neck(D, M, front, rx=.108, back=.100, fore=-.052, rise=.014, n=19):
    """A stiff band lying on the shoulders round the outside of the collar. front: {side: point it runs to}. -> (points, normals) from right to left"""
    T = tree_with([g[0] for g in D.garments] + D.skins, M)
    P_, N_ = [], []
    cy = (back + fore) / 2
    for a in np.linspace(-128, 128, n):
        d = vec(math.sin(rad(a)), math.cos(rad(a)), 0)
        p = vec(d[0] * rx, cy + d[1] * (back - fore) / 2, 0)
        z = max((float(h[0][2]) for h in (T.ray_cast(Vector(p + d * k + vec(0, 0, 1.585)), Vector((0, 0, -1)), .30) for k in (-.004, .004, .012)) if h[0] is not None), default=1.45)
        P_.append(vec(p[0], p[1], z))
        N_.append(unit(d + vec(0, 0, .25)))
    z = np.array([p[2] for p in P_])
    z = np.maximum(z, z[::-1])
    for _ in range(5):                                                   # it is stiff: bridges the dips
        q = np.pad(z, 1, mode="edge")
        z = np.maximum(z, (q[:-2] + 2 * q[1:-1] + q[2:]) / 4)
    q = np.pad(z, 2, mode="edge")
    z = (q[:-4] + q[1:-3] + q[2:-2] + q[3:-1] + q[4:]) / 5
    pts = [vec(p[0], p[1], k + rise) for p, k in zip(P_, z)]
    return [front[-1]] + pts + [front[1]], [unit(vec(-.35, -1, .25))] + N_ + [unit(vec(.35, -1, .25))]


def upright(d, draw):
    """Lettering on the right-hand copy of a leg or sleeve would come out mirrored: turn the sheet round while drawing."""
    if d.flip < 0:
        d.x = -d.x
        draw(-1)
        d.x = -d.x
    else:
        draw(1)
