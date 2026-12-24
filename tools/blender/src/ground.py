# ============================================================================
#  GROUND - floors that repeat for ever.
#  The big shapes (stones, slabs, cracks, ripples, paint) are drawn on a sheet
#  that wraps round at all four edges; shader nodes put the grain on top. The
#  nodes read their noise from a torus, so the pattern closes on itself and no
#  seam exists that could show. Blender bakes both together.
# ============================================================================
import zlib, struct


class Tile:
    """One repeat of a floor: size metres wide, res pixels. Everything drawn here wraps round."""

    def __init__(self, size, res=2048, seed=1):
        self.T, self.n, self.px = float(size), res, size / res
        c = (np.arange(res, dtype=np.float32) + .5) * self.px
        self.x, self.y = np.meshgrid(c, c)
        self.H = np.zeros((res, res), np.float32)                             # height in metres
        self.m = {}                                                           # masks the shader can ask for
        self.g = np.random.default_rng(seed)

    # ---- noise that closes on itself
    def _axis(self, cells):
        t = (np.arange(self.n) + .5) / self.n * cells
        i = np.floor(t).astype(int)
        f = (t - i).astype(np.float32)
        w = np.stack([(1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6, (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6], 1)
        A = np.zeros((self.n, cells), np.float32)
        for k in range(4):
            np.add.at(A, (np.arange(self.n), (i + k - 1) % cells), w[:, k])
        return A

    def noise(self, scale, octaves=5, rough=.55, seed=0, sx=1.0, sy=1.0):
        """Cloudy noise, about -1 .. 1; scale: lumps in a metre; sx, sy: finer along one axis."""
        g = np.random.default_rng(1000 + seed)
        out, amp, tot = np.zeros((self.n, self.n), np.float32), 1.0, 0.0
        for k in range(octaves):
            a, b = max(1, int(round(self.T * scale * sx * 2 ** k))), max(1, int(round(self.T * scale * sy * 2 ** k)))
            if max(a, b) > self.n // 2:
                break
            r = g.uniform(-1, 1, (b, a)).astype(np.float32)
            out += amp * 1.9 * (self._axis(b) @ r @ self._axis(a).T)
            tot += amp ** 2
            amp *= rough
        return out / math.sqrt(tot)

    def at(self, A, x, y):
        """Read a sheet at other places (metres), wrapping round."""
        u, v = np.asarray(x) / self.px - .5, np.asarray(y) / self.px - .5
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        a, b = (u - i).astype(np.float32), (v - j).astype(np.float32)
        n = self.n
        i0, i1, j0, j1 = i % n, (i + 1) % n, j % n, (j + 1) % n
        return (A[j0, i0] * (1 - a) + A[j0, i1] * a) * (1 - b) + (A[j1, i0] * (1 - a) + A[j1, i1] * a) * b

    def warp(self, A, amount, scale=1.0, seed=50, octaves=4):
        return self.at(A, self.x + amount * self.noise(scale, octaves, .55, seed), self.y + amount * self.noise(scale, octaves, .55, seed + 1))

    def blur(self, A, r):
        """Soften by r metres."""
        f = np.fft.rfft2(A)
        ky, kx = np.fft.fftfreq(self.n, self.px)[:, None], np.fft.rfftfreq(self.n, self.px)[None]
        return np.fft.irfft2(f * np.exp(-2 * (math.pi * r) ** 2 * (kx ** 2 + ky ** 2)), (self.n, self.n)).astype(np.float32)

    # ---- places
    def spread(self, r, tries=4000, seed=0, keep=None):
        """Points at least r apart, also across the edges. r may be a function of (x, y)."""
        g = np.random.default_rng(2000 + seed)
        P = np.zeros((0, 2))
        for _ in range(tries):
            p = g.uniform(0, self.T, 2)
            if keep and not keep(*p):
                continue
            q = r(*p) if callable(r) else r
            if len(P):
                d = np.abs(P - p)
                d = np.minimum(d, self.T - d)
                if (d ** 2).sum(1).min() < q * q:
                    continue
            P = np.vstack([P, p])
        return P

    def window(self, cx, cy, r):
        """Index arrays and local coordinates of a square round a place."""
        k = int(math.ceil(r / self.px)) + 1
        i, j = int(cx / self.px), int(cy / self.px)
        I, J = np.arange(i - k, i + k + 1), np.arange(j - k, j + k + 1)
        if len(I) > self.n:
            I, J = np.arange(i - self.n // 2, i + self.n // 2), np.arange(j - self.n // 2, j + self.n // 2)
        X, Y = np.meshgrid((I + .5) * self.px - cx, (J + .5) * self.px - cy)
        return np.ix_(J % self.n, I % self.n), X.astype(np.float32), Y.astype(np.float32)

    def cells(self, P, reach, wx=0.0, wy=0.0):
        """Nearest point for every pixel. Returns (which, distance to the border of its cell, offset x, offset y)."""
        n, T = self.n, self.T
        best, who = np.full((n, n), 1e9, np.float32), np.zeros((n, n), np.int32)
        ox, oy = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
        wx, wy = np.broadcast_to(np.float32(wx), (n, n)), np.broadcast_to(np.float32(wy), (n, n))
        for i, p in enumerate(P):
            w, X, Y = self.window(*p, reach)
            X, Y = X + wx[w], Y + wy[w]
            d = X * X + Y * Y
            k = d < best[w]
            for A, v in ((best, d), (ox, X), (oy, Y)):
                t = A[w]
                t[k] = v[k]
                A[w] = t
            t = who[w]
            t[k] = i
            who[w] = t
        edge = np.full((n, n), 1e9, np.float32)
        for i, p in enumerate(P):
            w, X, Y = self.window(*p, reach)
            k = who[w] == i
            if not k.any():
                continue
            X, Y = ox[w][k], oy[w][k]
            D = P - p
            D -= T * np.round(D / T)
            L = np.hypot(D[:, 0], D[:, 1])
            e = np.full(len(X), 1e9, np.float32)
            for j in np.argsort(L)[1:14]:
                e = np.minimum(e, L[j] / 2 - (X * D[j, 0] + Y * D[j, 1]) / L[j])
            t = edge[w]
            t[k] = e
            edge[w] = t
        return who, edge, ox, oy

    # ---- lines
    def line(self, pts, reach=.5, closed=False):
        """Distance to a drawn line (metres), and how far along it. Lines may run over the edge."""
        n = self.n
        d, s = np.full((n, n), 1e9, np.float32), np.zeros((n, n), np.float32)
        P = [np.array(p, float) for p in pts]
        if closed:
            P.append(P[0])
        run = 0.0
        for a, b in zip(P, P[1:]):
            L = float(np.linalg.norm(b - a))
            if L < 1e-9:
                continue
            m = max(1, int(math.ceil(L / (self.T * .30))))
            for k in range(m):
                p, q = a + (b - a) * k / m, a + (b - a) * (k + 1) / m
                c = (p + q) / 2
                w, X, Y = self.window(*c, L / m / 2 + reach)
                u = (q - p) / (L / m)
                t = np.clip(X * u[0] + Y * u[1], -L / m / 2, L / m / 2)
                e = np.hypot(X - t * u[0], Y - t * u[1])
                z = e < d[w]
                for A, v in ((d, e), (s, run + L / m * (k + .5) + t)):
                    o = A[w]
                    o[z] = v[z]
                    A[w] = o
            run += L
        return d, s

    def wander(self, a, b, step=.10, amp=.12, seed=0, rough=.13):
        """A natural line from a to b: a crack, a scratch, a strand of weed. amp: how far it strays; rough: how broken it is."""
        g = np.random.default_rng(3000 + seed)
        P = np.array([a, b], float)
        L = float(np.linalg.norm(P[1] - P[0]))
        sway, first = amp, True
        while np.linalg.norm(P[1:] - P[:-1], axis=1).max() > step:
            d = P[1:] - P[:-1]
            l = np.linalg.norm(d, axis=1, keepdims=True)
            n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(l, 1e-9)
            o = g.normal(0, 1, (len(d), 1)) * (np.minimum(sway, l * .30) if len(d) < 4 else l * rough)
            mid = P[:-1] + d * g.uniform(.38, .62, (len(d), 1)) + n * o
            Q = np.empty((len(P) + len(mid), 2))
            Q[::2], Q[1::2] = P, mid
            P = Q
        return [p for p in P]

    # ---- things lying about
    def stamp(self, cx, cy, r, shape, name=None, value=1.0, base=None, sink=0.0):
        """Press one object into the sheet. shape(X, Y) -> height above its foot (negative outside)."""
        w, X, Y = self.window(cx, cy, r)
        h = shape(X, Y)
        ground = self.H[w]
        z = (float(np.median(ground[h > 0])) if base is None and (h > 0).any() else (base or 0.0)) - sink + h
        k = (h > 0) & (z > ground)
        ground = np.where(k, z, ground)
        self.H[w] = ground
        if name:
            A = self.m.setdefault(name, np.zeros((self.n, self.n), np.float32))
            t = A[w]
            t[k] = value
            A[w] = t
            for o in self.over:
                if o in self.m and o != name:                                  # what lies on top hides what was painted below
                    t = self.m[o][w]
                    t[k] = 0
                    self.m[o][w] = t

    over = ()

    def pebble(self, cx, cy, r, name="stone", flat=.55, seed=0, sink=.25):
        """Water-worn stone."""
        g = np.random.default_rng(seed)
        a, b, t = r, r * g.uniform(.62, .95), g.uniform(0, math.pi)
        f = [(k, g.uniform(-.5, .5) / k ** 1.4 * .20, g.uniform(0, 6.28)) for k in (2, 3, 4, 5)]
        c, s = math.cos(t), math.sin(t)
        hh = r * flat * g.uniform(.7, 1.2)
        tx, ty = g.normal(0, .12, 2)

        def shape(X, Y):
            u, v = (X * c + Y * s) / a, (Y * c - X * s) / b
            an = np.arctan2(v, u)
            q = np.hypot(u, v) * (1 + sum(k2 * np.cos(k * an + p) for k, k2, p in f))
            return np.where(q < 1, hh * (np.clip(1 - q ** 2.4, 0, 1) ** .55 + (tx * u + ty * v) * .6 * (1 - q ** 4)), -1)
        self.stamp(cx, cy, r * 1.35, shape, name, g.uniform(.12, 1.0), sink=hh * sink)

    def shard(self, cx, cy, r, name="stone", tall=.6, seed=0, sink=.1, sides=(4, 7), top=1.0, value=None):
        """Broken stone: flat breaks and crisp edges."""
        g = np.random.default_rng(seed)
        k = int(g.integers(*sides))
        a = np.sort(np.linspace(0, 2 * math.pi, k, endpoint=False) + g.uniform(-.45, .45, k) * 2 * math.pi / k)
        d, sl = r * g.uniform(.55, 1.0, k), g.uniform(.7, 2.6, k)
        hh = r * tall * g.uniform(.6, 1.25)
        tx, ty = g.normal(0, .28 * top, 2)
        e = [(g.uniform(0, 6.28), g.uniform(0, .5) * r, g.uniform(.2, .8)) for _ in range(3)]

        def shape(X, Y):
            q = np.min([(d[i] - X * math.cos(a[i]) - Y * math.sin(a[i])) * sl[i] for i in range(k)], 0)
            t = hh + tx * X + ty * Y
            for w, o, s in e:
                t = np.minimum(t, hh * .92 + (o - X * math.cos(w) - Y * math.sin(w)) * s)
            return np.where(q > 0, np.maximum(np.minimum(q, t), r * .02), -1)
        self.stamp(cx, cy, r * 1.6, shape, name, g.uniform(.12, 1.0) if value is None else value, sink=hh * sink)


def png(path, a):
    """a: rows from the bottom, 0..1; one channel is written 16 bit deep."""
    a = np.clip(a[::-1], 0, 1)
    if a.ndim == 2:
        raw, kind, deep = (a * 65535 + .5).astype(">u2"), 0, 16
    else:
        raw, kind, deep = (a * 255 + .5).astype(np.uint8), 2, 8
    h, w = a.shape[:2]
    rows = raw.reshape(h, -1).view(np.uint8).reshape(h, -1)
    data = np.concatenate([np.zeros((h, 1), np.uint8), rows], 1).tobytes()
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, deep, kind, 0, 0, 0)) + ch(b"IDAT", zlib.compress(data, 6)) + ch(b"IEND", b""))


class GroundNodes(Nodes):
    """The same little shader language, with noise that repeats every tile."""

    def __init__(self, tree, tile):
        super().__init__(tree)
        self.tile, self._t, self._i = tile, {}, {}
        x, y, _ = self.xyz(self.pos)
        self.px_, self.py_ = x, y

    def torus(self, sx, sy, seed):
        k = (sx, sy, seed)
        if k not in self._t:
            T = self.tile.T
            c = self.n("ShaderNodeCombineXYZ")
            out = []
            for v, s in ((self.px_, sx), (self.py_, sy)):
                a, r = self.mul(v, 2 * math.pi / T), T * s / (2 * math.pi)
                out += [self.mul(self.math("COSINE", a), r), self.mul(self.math("SINE", a), r)]
            for i in range(3):
                self.put(c.inputs[i], self.add(out[i], seed * 7.31 + i * 3.7))
            self._t[k] = (c.outputs[0], self.add(out[3], seed * 5.17))
        return self._t[k]

    def noise(self, scale, detail=4, rough=0.55, seed=0, dist=0.0, sx=1.0, sy=1.0):
        x = self.n("ShaderNodeTexNoise", noise_dimensions="4D")
        v, w = self.torus(sx, sy, seed)
        self.put(x.inputs["Vector"], v)
        self.put(x.inputs["W"], w)
        for k, q in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", dist)):
            x.inputs[k].default_value = q
        return x.outputs[0]

    def grains(self, scale, seed=0, feature="F1", sx=1.0, sy=1.0):
        """Round grains: (distance to the middle, a number of its own, another)."""
        x = self.n("ShaderNodeTexVoronoi", voronoi_dimensions="4D", feature=feature)
        v, w = self.torus(sx, sy, seed)
        self.put(x.inputs["Vector"], v)
        self.put(x.inputs["W"], w)
        x.inputs["Scale"].default_value = scale
        if feature != "F1":
            return x.outputs["Distance"], None, None
        c = self.split(x.outputs["Color"])
        return x.outputs["Distance"], c[0], c[1]

    def ramp(self, v, stops):
        x = self.n("ShaderNodeValToRGB")
        self.put(x.inputs[0], v)
        e = x.color_ramp.elements
        while len(e) < len(stops):
            e.new(.5)
        for q, (at, c) in zip(e, stops):
            q.position, q.color = at, (*c, 1)
        return x.outputs[0]

    def mask(self, name):
        """A sheet drawn in Tile.m."""
        if name not in self._i:
            A = self.tile.m[name]
            n = A.shape[0]
            im = bpy.data.images.new("mask_" + name, n, n, float_buffer=True, alpha=False)
            im.colorspace_settings.name = "Non-Color"
            im.pixels.foreach_set(np.repeat(A.astype(np.float32).ravel()[:, None], 4, 1).ravel())
            im.pack()
            x = self.n("ShaderNodeTexImage", interpolation="Linear", extension="REPEAT")
            x.image = im
            self.put(x.inputs[0], self.n("ShaderNodeUVMap", uv_map="UVMap").outputs[0])
            self._i[name] = self.split(x.outputs[0])[0]
        return self._i[name]


def relief(tile, H):
    """Normals and hollows from the finished height sheet."""
    px = tile.px
    gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px), (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * px)
    N = np.stack([-gx, -gy, np.ones_like(H)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    s = 2
    h = H[::s, ::s]
    dark = np.zeros_like(h)
    dirs = 10
    for k in range(dirs):
        a = 2 * math.pi * (k + .37) / dirs
        top = np.zeros_like(h)
        for r in (1, 2, 3, 5, 8, 13, 21, 34):
            i, j = int(round(r * math.cos(a))), int(round(r * math.sin(a)))
            top = np.maximum(top, (np.roll(h, (-j, -i), (0, 1)) - h) / (math.hypot(i, j) * px * s))
        dark += top / np.sqrt(1 + top * top)
    ao = 1 - dark / dirs
    ao = np.repeat(np.repeat(ao, s, 0), s, 1)
    return N, tile.blur(ao, px * 1.2)


def build_ground(name, tile, shade, out, deep=1.0, hollow=.55, use=("color", "rough")):
    """Bake one floor. shade(N) -> dict(color, rough, height in metres [, metal, emit])."""
    new_scene(name)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    T, n = tile.T, tile.n
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0, 0, 0), (T, 0, 0), (T, T, 0), (0, T, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    me.materials.append(mat)
    t = mat.node_tree
    t.nodes.clear()
    N = GroundNodes(t, tile)
    d = shade(N)
    em, res = N.n("ShaderNodeEmission"), N.n("ShaderNodeOutputMaterial")
    t.links.new(em.outputs[0], res.inputs[0])
    aim = N.n("ShaderNodeTexImage")
    got = {}
    sc.render.bake.margin = 0
    for ch in ("color", "rough", "height", "metal", "emit"):
        if ch not in d:
            continue
        for l in list(em.inputs[0].links):
            t.links.remove(l)
        v = d[ch]
        if ch == "height":                                                    # millimetres, so that single precision has room
            v = N.add(N.mul(v, 100.0), .5)
        if hasattr(v, "is_output") or ch in ("color", "emit"):
            N.put(em.inputs[0], v)
        else:
            em.inputs[0].default_value = (v, v, v, 1)
        im = bpy.data.images.new("bake_" + ch, n, n, float_buffer=True, alpha=False)
        im.colorspace_settings.name = "Non-Color"
        aim.image = im
        t.nodes.active = aim
        sc.cycles.samples = 4 if ch in ("color", "emit") else 3
        bpy.ops.object.bake(type="EMIT", margin=0)
        a = np.empty(n * n * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(n, n, 4)
        got[ch] = a[..., :3].copy() if ch in ("color", "emit") else a[..., 0].copy()
        bpy.data.images.remove(im)
        log("baked", ch)
    H = tile.H + (got["height"] - .5) / 100.0
    if "level" in tile.m:                                                     # standing water lies flat
        k = tile.m["level"]
        H = np.where(np.isfinite(k), np.maximum(H * 0 + k, H), H)
    Nm, ao = relief(tile, H * deep)
    srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - .055)
    col = np.clip(got["color"], 0, 1) * (1 - hollow + hollow * np.clip(ao, 0, 1) ** 1.3)[..., None]
    os.makedirs(out, exist_ok=True)
    p = lambda k: os.path.join(out, "%s_%s.png" % (name, k))
    png(p("color"), srgb(col))
    png(p("roughness"), np.repeat(np.clip(got["rough"], .02, 1)[..., None], 3, 2))
    png(p("normal"), Nm * .5 + .5)
    png(p("ao"), np.repeat(np.clip(ao, 0, 1)[..., None], 3, 2))
    lo, hi = float(H.min()), float(H.max())
    png(p("height"), (H - lo) / max(1e-9, hi - lo))
    if "metal" in got:
        png(p("metal"), np.repeat(got["metal"][..., None], 3, 2))
    if "emit" in got:
        png(p("glow"), srgb(np.clip(got["emit"], 0, 1)))
    log("height range %.1f mm" % ((hi - lo) * 1000))
    # finished material on the plane, four repeats, to look at in Blender
    for i, l in enumerate(uv.data):
        l.uv = tuple(np.array(((0, 0), (1, 0), (1, 1), (0, 1))[i], float) * 2)
    for v in me.vertices:
        v.co = v.co * 2
    t.nodes.clear()
    b, o = t.nodes.new("ShaderNodeBsdfPrincipled"), t.nodes.new("ShaderNodeOutputMaterial")
    t.links.new(b.outputs[0], o.inputs[0])

    def pic(k, data=True):
        x = t.nodes.new("ShaderNodeTexImage")
        x.image = bpy.data.images.load(p(k))
        if data:
            x.image.colorspace_settings.name = "Non-Color"
        return x.outputs[0]
    t.links.new(pic("color", False), b.inputs["Base Color"])
    t.links.new(pic("roughness"), b.inputs["Roughness"])
    nm = t.nodes.new("ShaderNodeNormalMap")
    t.links.new(pic("normal"), nm.inputs["Color"])
    t.links.new(nm.outputs[0], b.inputs["Normal"])
    if "metal" in got:
        t.links.new(pic("metal"), b.inputs["Metallic"])
    if "emit" in got:
        t.links.new(pic("glow", False), b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 4.0
    return ob
