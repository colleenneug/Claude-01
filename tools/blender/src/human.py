# ============================================================================
#  HUMAN - real faces and hands: body shape, skin, eyes, brows, lashes, hair.
#  Body shape made from the MakeHuman / MPFB base mesh, which is CC0 (free for
#  any use, also in games that are sold): static.makehumancommunity.org
# ============================================================================
import base64
import json
import zlib


def _unpack(txt):
    names, blob = txt.strip().split("\n", 1)
    raw = zlib.decompress(base64.b85decode(blob.replace("\n", "")))
    n = int.from_bytes(raw[:4], "little")
    out, at = {}, 4 + n
    for k, dt, sh in json.loads(raw[4:4 + n]):
        c = int(np.prod(sh))
        out[k] = np.frombuffer(raw, dt, c, at).reshape(sh)
        at += c * np.dtype(dt).itemsize
    return json.loads(names), out


class Person:
    """One person's body: 13380 points, feet on the ground, facing -Y, 1.85 m tall."""

    def __init__(self, base, shape, other=None):
        self.bones, b = _unpack(base)
        jn, s = _unpack(shape)
        if other:                                                        # another face on the same skull: (all faces, name)
            _, f = _unpack(other[0])
            pts = s["points"].astype(np.int32)
            pts[f["where"]] += f[other[1] + ".points"]
            s = {**s, "points": pts, "joints": f[other[1] + ".joints"], "eyes": f[other[1] + ".eyes"]}
        real = lambda q: (q.astype(np.float64) - 32767) / 65535 * 2.4 + (0, 0, .95)
        self.F, self.tex, self.corner = b["faces"].astype(int), b["tex"] / 65535.0, b["corner"].astype(int)
        self.who, self.much = b["who"].astype(int), b["much"] / 255.0
        self.P, self.C, self.hairline = real(s["points"]), real(b["canon"]), real(s["hair"])
        self.J = {n: vec(*p) for n, p in zip(jn, s["joints"])}
        self.eyes = s["eyes"].astype(float)
        move = vec(0, .034, 0)                                          # ankles where the shared boots expect them
        self.P, self.hairline, self.J = self.P + move, self.hairline + move, {n: q + move for n, q in self.J.items()}
        self.eyes[:, 1] += .034
        self.shape_lips(*self.close_lips())

    def close_lips(self, left=0.0):
        """Bring the lips together at rest. The jaw bone still opens the mouth."""
        u = self.tex[self.corner].mean(1)
        inside = (u[:, 0] > .75) & (u[:, 1] < .14) & (self.P[self.F].mean(1)[:, 2] > 1.44)
        rim = np.array(sorted(set(self.F[inside].ravel()) & set(self.F[~inside].ravel())))
        q = self.P[rim]
        q = q[np.argsort(q[:, 0])]
        mid = np.interp(q[:, 0], [q[0, 0], q[-1, 0]], [q[0, 2], q[-1, 2]])
        for _ in range(4):                                               # line between the lips: halfway between the two edges
            up = q[:, 2] > mid
            hi, lo = np.interp(q[:, 0], q[up, 0], q[up, 2]), np.interp(q[:, 0], q[~up, 0], q[~up, 2])
            mid = (hi + lo) / 2
        x, y, z = self.P.T
        gap = np.interp(x, q[:, 0], hi - lo, 0, 0)
        m = np.interp(x, q[:, 0], mid)
        gap = np.maximum(gap - left, 0) * (np.abs(x) < .05) * (y < q[:, 1].max() + .035)
        d = z - m
        fall = lambda far: 1 - smooth(.003, far, np.abs(d) - gap / 2)
        self.P[:, 2] = z - np.where(d > 0, .40 * gap * fall(.016), -.60 * gap * fall(.030))
        mid = np.where(q[:, 2] > mid, mid + .60 * np.maximum(hi - lo - left, 0) * .5 - .40 * np.maximum(hi - lo - left, 0) * .5, mid + .10 * np.maximum(hi - lo - left, 0))
        return q[:, 0], q[:, 1], mid

    def shape_lips(self, rx, ry, rz):
        """Lips at rest: they press together right behind the front, meet in a soft wave, dip in the middle of the upper edge and thin out into the corners."""
        x, y, z = self.P.T.copy()
        cx, cy, cz = self.C.T * 1000                                     # the average face, in millimetres: tells which part of the mouth a point is
        a = np.abs(cx)
        order = np.argsort(rx)
        wide = np.ptp(rx) / 2
        bins = np.linspace(rx.min(), rx.max(), 13)
        soft = lambda v: np.interp(x, bins, np.array([np.median(v[np.argsort(np.abs(rx - b))[:4]]) for b in bins]))
        m, back = soft(rz), soft(ry)                                     # height of the line between the lips, and how deep it lies
        seam = np.interp(a, (0, 15, 20, 26), (1664.1, 1664.0, 1663.3, 1662.4))
        top = np.interp(a, (0, 5, 8.3, 11.3, 14.8, 17.7, 20.7, 23.2, 25.5, 40), (1670.9, 1671.7, 1671.4, 1670.8, 1669.8, 1668.6, 1667.0, 1665.4, 1663.9, 1663.0))
        low = np.interp(a, (0, 7, 14.4, 19.4, 23.5, 25.5, 40), (1653.0, 1653.0, 1654.4, 1655.8, 1657.9, 1660.5, 1661.0))
        area = (a < 40) & (cy < -140) & (cz > 1630) & (cz < 1695)
        front = area & (y < back + .0004)
        up, dn = z > m + 1e-5, z < m - 1e-5
        lip = front & (cz < top + 1) & (cz > low - 1) & (a < 25)
        steps = np.linspace(0, wide, 9)
        along = lambda k, v, how: np.interp(np.abs(x), steps, [how(v[k][np.argsort(np.abs(np.abs(x[k]) - b))[:14]]) for b in steps])
        fore, fore_up = along(np.flatnonzero(lip & dn), y, np.min), along(np.flatnonzero(lip & up), y, np.min)      # front of the lower lip, and of the upper one
        # how full this person's lips are, next to the average face
        edge = lambda c, far: np.flatnonzero(front & (np.abs(cz - c) < .9) & (a < 22) & far)
        full_up = np.clip(along(edge(top, up), (z - m) / np.maximum(top - seam, .8) * 1000, np.median), .12, 1.25)
        full_lo = np.clip(along(edge(low, dn), (m - z) / np.maximum(seam - low, .8) * 1000, np.median), .12, 1.25)
        meet = np.minimum(fore + .0011 + .0012 * smooth(.75, 1, np.abs(x) / wide), back)
        meet = np.where(up, np.minimum(np.maximum(meet, fore_up + .0030 + .0012 * full_up), back), meet)
        run = np.where(up, .0042 * np.minimum(full_up, 1), .0018) * np.clip((back - fore) / .006, .25, 1)
        near = front & (np.abs(z - m) < .0065 * np.minimum(np.where(up, full_up, full_lo), 1)) & (a < 26) & (cz < top - .4) & (cz > low + .4)
        z = np.where(near, m + (z - m) * smooth(0, 1, (meet - y) / run), z)
        # the line between the lips, as a wave that turns up a little in the corners
        q = np.abs(x) / wide
        slim = np.minimum(np.minimum(full_up, full_lo), 1)
        wave = slim * (-.0010 * np.exp(-(q / .17) ** 2) + .0005 * np.exp(-((q - .40) / .18) ** 2)) + .0006 * np.sqrt(slim) * smooth(.78, 1.02, q) * smooth(1.5, 1.05, q)
        z = z + wave * area * (1 - smooth(.002, .010, np.abs(z - m)))
        # upper edge: two peaks with a dip between them, falling away to the corners; lower edge: slimmer at the sides
        u, v = (cz - seam) / np.maximum(top - seam, .8), (seam - cz) / np.maximum(seam - low, .8)
        g = area * smooth(.15, 1, u) * smooth(3.0, 1.1, u) * np.minimum(full_up, 1) ** 1.3
        z = z + g * (-.0009 * np.exp(-(cx / 2.8) ** 2) + .0008 * np.exp(-((a - 6.0) / 3.2) ** 2) - .0011 * np.exp(-((a - 16.5) / 5.0) ** 2))
        g = area * smooth(.15, 1, v) * smooth(2.4, 1.1, v) * np.minimum(full_lo, 1)
        z = z + g * (.0013 * np.exp(-((a - 18.0) / 5.5) ** 2) - .0004 * np.exp(-(a / 6.0) ** 2))
        # even the thinnest lip keeps some height, so its skin never folds over itself
        line = m + wave
        thin = .0024 * np.interp(a, (0, 13, 19, 23.5), (1, 1, .5, 0))
        rolled = smooth(.85, .35, full_up) * area                         # a smile rolls the upper lip under: bring some of it back into view
        bow = 1 + .16 * np.exp(-((a - 5.5) / 3.0) ** 2) - .10 * np.exp(-(cx / 2.4) ** 2)
        full = bow * np.interp(a, (0, 13, 19, 23.5), (1, 1, .72, .45)) * np.interp(u, (0, .17, .29, .50, .74, .98, 1.2, 1.6), (0, .0002, .0006, .0018, .0032, .0044, .0053, .0062))
        k = rolled * front * smooth(-.30, -.02, u) * smooth(24, 17, a)
        z = np.where(u < 1.05, z + (line + full - z) * k, np.maximum(z, line + full * np.minimum(k * 1.2, 1)))
        y = y - rolled * .0016 * np.exp(-((u - .55) / .45) ** 2) * smooth(24, 12, a) * front
        z = np.where(front & (u > .35) & (a < 23.5), np.maximum(z, line + thin * np.clip(u - .35, 0, 1.4)), z)
        z = np.where(front & (v > .35) & (a < 23.5), np.minimum(z, line - thin * np.clip(v - .35, 0, 1.4)), z)
        # lower lip rests a little further back; the corners sink in
        y = y + .0009 * full_lo * area * np.exp(-((v - .55) / .55) ** 2) * smooth(26, 14, a)
        y = y + .0013 * area * np.exp(-((a - 25.0) / 3.6) ** 2 - ((cz - 1662.5) / 4.0) ** 2) * (cy < -148)
        # groove from nose to lip
        g = area * smooth(1.0, 1.5, u) * smooth(3.4, 2.0, u)
        y = y + g * (.0002 * np.exp(-(cx / 3.0) ** 2) - .00015 * np.exp(-((a - 6.0) / 2.6) ** 2))
        self.P = np.stack([x, y, z], 1)

    def weight(self, *names):
        """How much of every point belongs to these bones."""
        w = np.zeros(len(self.P))
        for k in range(4):
            w += np.isin(self.who[k], [self.bones.index(n) for n in names]) * self.much[k]
        return w

    def bones_of(self, i):
        d = {}
        for k in range(4):
            if self.much[k, i] > .004:
                n = self.bones[self.who[k, i]]
                for m in (("DEF-shoulder" + n[-2:], "DEF-upper_arm" + n[-2:]) if "helper" in n else (n,)):      # halfway bone: shared by its neighbours
                    d[m] = d.get(m, 0) + float(self.much[k, i]) / (2 if "helper" in n else 1)
        t = sum(d.values())
        return {n: x / t for n, x in d.items()}


# ------------------------------------------------------------------ fields ---
def bake_fields(ob, uv, w, h, fields):
    """Render shader values into plain arrays laid out like the texture. fields: name -> fn(Nodes) giving a colour or vector."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 1, False
    bk = sc.render.bake
    bk.use_selected_to_active, bk.use_clear, bk.margin = False, True, 6
    keep, was = [s.material for s in ob.material_slots], ob.data.uv_layers.active.name
    ob.data.uv_layers.active = ob.data.uv_layers[uv]
    select(ob)
    out = {}
    for name, fn in fields.items():
        m = bpy.data.materials.new("field")
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        N = Nodes(t)
        em, o = N.n("ShaderNodeEmission"), N.n("ShaderNodeOutputMaterial")
        N.put(em.inputs[0], fn(N))
        t.links.new(em.outputs[0], o.inputs[0])
        im = bpy.data.images.new("field", w, h, float_buffer=True, alpha=True)
        im.colorspace_settings.name = "Non-Color"
        im.generated_color = (0, 0, 0, 0)
        ob.data.materials.clear()
        ob.data.materials.append(m)
        _bake_node(m, im)
        bpy.ops.object.bake(type="EMIT")
        px = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(px)
        out[name] = px.reshape(h, w, 4)[..., :3].copy()
        bpy.data.images.remove(im)
        bpy.data.materials.remove(m)
    ob.data.materials.clear()
    for m in keep:
        ob.data.materials.append(m)
    ob.data.uv_layers.active = ob.data.uv_layers[was]
    return out


def three(N, a, b, c):
    x = N.n("ShaderNodeCombineXYZ")
    for i, v in enumerate((a, b, c)):
        N.put(x.inputs[i], v)
    return x.outputs[0]


def picture(name, a, data=False):
    """Array (h, w, 1-4 channels, 0-1) -> Blender image. Colours are given linear."""
    h, w = a.shape[:2]
    a = a.reshape(h, w, -1).astype(np.float32)
    if a.shape[2] == 1:
        a = a.repeat(3, 2)
    if a.shape[2] == 3:
        a = np.concatenate([a, np.ones((h, w, 1), np.float32)], 2)
    if not data:
        a = a.copy()
        c = np.clip(a[..., :3], 0, 1)
        a[..., :3] = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
    im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=False)
    im.colorspace_settings.name = "Non-Color" if data else "sRGB"
    im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(a.ravel())
    im.update()
    im.pack()
    return im


# -------------------------------------------------------------------- skin ---
SKIN = dict(tone=(.52, .285, .185), warm=(.50, .125, .085), cool=(.30, .165, .150), lip=(.42, .125, .105), age=.25, pores=1.0, stubble=0.0, freckles=0.0, spots=0.0, mottled=1.0,
            hair=(.040, .024, .016), brow=1.0, scalp=1.0, hairline=8.4, peak=.6, veins=.3, dirt=0.0, scars=(), shine=0.0, blush=1.0, beard_shadow=(.16, .13, .13))


class Face:
    """Skin of head and neck, drawn at each pixel's place on an average face: x across, z up from the eye line, in centimetres."""

    def __init__(self, F, real, spec):
        self.x, self.y = F["canon"][..., 0] * 100 - 100, F["canon"][..., 1] * 100 - 100
        self.z = F["canon"][..., 2] * 100 - 172.5
        self.on = F["canon"][..., 2] > .5
        self.a = np.abs(self.x)
        self.n, self.v = F["noise"], F["cells"]
        self.s = spec
        self.h = np.zeros(self.x.shape, np.float32)                     # height in millimetres
        self.front = np.clip((-6.5 - self.y) / 3.0, 0, 1)               # 1 on the face, 0 behind the ears

    def blob(self, x, z, rx, rz, both=True, p=2.0):
        d = (np.abs((self.a if both else self.x) - x) / rx) ** p + (np.abs(self.z - z) / rz) ** p
        return np.exp(-d)

    def near(self, pts, both=True, wide=.6, zone=None):
        """Distance in cm to a line drawn on the face, 0-1 along it, and the pixels close enough to matter."""
        q = np.array(pts, float)
        lo, hi_ = q.min(0) - wide, q.max(0) + wide
        X = self.a if both is True else (self.x if both is False else self.x * both)
        k = np.flatnonzero((X > lo[0]) & (X < hi_[0]) & (self.z > lo[1]) & (self.z < hi_[1]) & (self.y < -3.0 if zone is None else zone))
        px, pz = X.ravel()[k], self.z.ravel()[k]
        best, run = np.full(len(k), 9.0), np.zeros(len(k))
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        for i in range(len(q) - 1):
            ab = q[i + 1] - q[i]
            t = np.clip(((px - q[i, 0]) * ab[0] + (pz - q[i, 1]) * ab[1]) / (ab @ ab + 1e-12), 0, 1)
            d = np.hypot(px - q[i, 0] - ab[0] * t, pz - q[i, 1] - ab[1] * t)
            m = d < best
            best[m], run[m] = d[m], (L[i] + t[m] * (L[i + 1] - L[i])) / L[-1]
        return best, run, k

    def crease(self, pts, depth, width=.07, both=True, lip=.35, taper=.25, zone=None):
        """Fold line: a soft valley with slightly raised banks, fading out at its ends."""
        d, t, k = self.near(pts, both, width * 6, zone)
        f = np.clip(np.minimum(t, 1 - t) / taper, 0, 1) ** .7
        w = width * (1 + .5 * (self.n[..., 1].ravel()[k] - .5) * 2)
        self.h.ravel()[k] += (f * depth * (-np.exp(-(d / w) ** 2) + lip * np.exp(-((d - 2.6 * w) / (1.6 * w)) ** 2))).astype(np.float32)

    def strokes(self, roots, tips, bow, w0, layer, v, zone=None):
        """Single hairs drawn as thin tapering arcs."""
        for (x0, z0), (x1, z1), b, q in zip(roots, tips, bow, v):
            m = ((x0 + x1) / 2 + b * (z1 - z0), (z0 + z1) / 2 - b * (x1 - x0))
            c = [(x0, z0), *[((1 - t) ** 2 * x0 + 2 * t * (1 - t) * m[0] + t * t * x1, (1 - t) ** 2 * z0 + 2 * t * (1 - t) * m[1] + t * t * z1) for t in (.33, .66)], (x1, z1)]
            d, t, k = self.near(c, False, w0 * 3, zone)
            a = np.clip(1.5 - d / (w0 * (1 - .75 * t) + 1e-4), 0, 1) * q
            layer.ravel()[k] = np.maximum(layer.ravel()[k], a.astype(np.float32))


def brow_line(t, s):
    """Centre of the left brow at 0-1 from the nose outwards, its half width, and the way hairs point."""
    x = 1.35 + 4.15 * t
    k = s.get("brow_arch", 1)
    z = 2.00 + s.get("brow_lift", 0) + .50 * k * math.sin(min(t / .66, 1) * math.pi / 2) - .85 * k * max(0, (t - .60) / .40) ** 1.7 + s.get("brow_tilt", 0) * (t - .4)
    w = (.46 - .10 * t) * (1 - .72 * max(0, (t - .55) / .45) ** 1.3) * s.get("brow_width", 1)
    a = rad(66 - 52 * min(1, t / .40) - 32 * max(0, (t - .5) / .5))
    return x, z, w, a


def hair_edge(x, y, z, s=SKIN):
    """Centimetres inside the hairline (negative on bare skin), anywhere on the average head."""
    a = np.abs(x)
    top = z - (s["hairline"] - s["peak"] * np.exp(-(x / 1.6) ** 2) + .45 * np.clip(1 - np.abs(a - 4.3) / 1.9, 0, 1) * (1 + s.get("recede", 0)) + s.get("bald", 0) - s.get("arch", 0) * x * x)
    fore = np.interp(z, (-3, 0, 2.2, 3.6, 5.0, 6.6, 8.5), (-7.7, -7.9, -8.3, -9.5, -10.6, -11.4, -12.2)) + s.get("recede", 0) * .8 * np.clip((z - 3) / 3, 0, 1)
    low = np.interp(y, (-9.0, -7.5, -7.1, -3.5, -2.9, -1.5, .6, 6), (s.get("burns", -1.6), s.get("burns", -1.6), 2.0, 2.1, .9, -4.0, -5.6, -6.0))
    side = np.minimum(y - fore, z - low)
    return np.where(a > 5.6, side, np.where(y > -5.5, z - low, np.maximum(top, np.where(a > 4.4, side, -9))))


def paint_face(F, lips, spec):
    """-> colour (linear), height (mm), roughness for head and neck."""
    s = {**SKIN, **spec}
    f = Face(F, None, s)
    rng = np.random.default_rng(s.get("seed", 11))
    n0, n1, n2 = f.n[..., 0], f.n[..., 1], f.n[..., 2]
    pore, cell, crackle = f.v[..., 0], f.v[..., 1], f.v[..., 2]
    age, tone, warm, cool = s["age"], np.array(s["tone"]), np.array(s["warm"]), np.array(s["cool"])
    mixc = lambda c, k, t: c + (np.asarray(t, np.float32) - c) * np.clip(k, 0, 1)[..., None].astype(np.float32)
    ear = np.clip((f.a - 7.15) / .5, 0, 1) * np.clip((f.y + 9.5) / 1.5, 0, 1) * (f.z > -6.2) * np.clip((2.3 - f.z) / .7, 0, 1) * np.clip((-1.7 - f.y) / .9, 0, 1)
    lip = np.clip((lips - .28) / .40, 0, 1)
    face = f.front
    # ---- colour, from deep to shallow
    col = np.broadcast_to(tone.astype(np.float32), f.x.shape + (3,)).copy()
    col *= (1 + .16 * s["mottled"] * (n0 - .5) * 2)[..., None]
    red = .50 * f.blob(4.7, -2.9, 2.3, 1.9) + .62 * f.blob(0, -2.5, 1.5, 1.3) + .32 * f.blob(1.45, -2.9, .7, .8) + .30 * f.blob(0, -8.9, 1.8, 1.2) + .16 * f.blob(0, 3.0, 2.5, 1.6) + .22 * f.blob(3.3, .85, 1.7, .55)
    red = red * face * s["blush"] + .48 * ear + .10 * np.clip((-10.2 - f.z) / 3, 0, 1)
    red *= .62 + .76 * n1
    col = mixc(col, red * .62, warm)
    shade = .44 * f.blob(3.1, -1.25, 1.75, .62) + .34 * f.blob(1.75, .15, .5, .8) + .25 * f.blob(3.3, 1.35, 1.8, .55) + .22 * f.blob(2.9, -6.7, .8, 1.3)
    col = mixc(col, shade * face * (.7 + .9 * age), cool)
    col = mixc(col, .30 * f.blob(0, 6.2, 4.6, 2.1) * face, tone * (1.10, 1.09, .98))
    if s["veins"]:
        v = np.clip(1 - np.abs(n1 - .5) * 34, 0, 1) * np.clip((n0 - .45) * 5, 0, 1)
        col = mixc(col, v * s["veins"] * .20 * (f.blob(5.6, 3.4, 1.5, 2.2) + f.blob(3.3, 1.0, 1.6, .5) + .4 * np.clip((-11 - f.z) / 2, 0, 1)), tone * (.72, .86, 1.02))
    # ---- lips
    lc = np.array(s["lip"])
    mx = np.interp(f.a, (0, 1.5, 2.0, 2.6), (-6.09, -6.10, -6.17, -6.26))                    # where the lips meet
    ut, lt = np.interp(f.a, (0, .5, 1.1, 1.8, 2.3, 2.6), (.68, .77, .69, .50, .28, .10)), np.interp(f.a, (0, .7, 1.4, 1.9, 2.35, 2.6), (1.11, 1.11, .96, .80, .52, .15))
    deep = np.clip(np.where(f.z > mx, 1 - (f.z - mx) / ut, 1 - (mx - f.z) / lt), 0, 1)       # 0 at the outer edge of a lip, 1 where they meet
    upper = smooth(-.05, .05, f.z - mx)
    lip = lip * smooth(0, .10 + .22 * (1 - upper), deep + .10 * (n1 - .5) + .05) * smooth(2.62, 2.15, f.a)                    # the edge melts into the skin, most of all below and in the corners
    col = mixc(col, lip * s.get("lips", .60) * (.68 + .46 * deep) * (.92 + .20 * upper), lc * ((.86 + .3 * n1) * (1.10 - .17 * upper) * (1.06 - .26 * deep))[..., None] * (1.08, .98, .96))
    # ---- brown marks
    if s["freckles"]:
        k = np.clip((.30 - cell) * 6, 0, 1) * np.clip((n1 - .42) * 6, 0, 1) * (f.blob(3.2, -1.8, 4.0, 2.4) + .35 * face)
        col = mixc(col, k * .55 * s["freckles"], tone * (.50, .36, .30))
    if s["spots"]:
        for _ in range(int(26 * s["spots"])):
            x, z, r = rng.uniform(-6.5, 6.5), rng.uniform(-7, 9.5), rng.uniform(.06, .34)
            d = np.hypot(f.x - x, (f.z - z)) / r + (n2 - .5) * 1.1
            col = mixc(col, np.clip(1.25 - d, 0, 1) * face * rng.uniform(.18, .48), tone * (.56, .42, .34))
    for _ in range(s.get("moles", 2)):                                    # moles
        x, z, r = rng.uniform(-5.5, 5.5), rng.uniform(-8, 6), rng.uniform(.035, .075)
        d = np.hypot(f.x - x, f.z - z) / r
        k = np.clip(1.4 - d, 0, 1) * face * (f.a > 1.2)
        col = mixc(col, k * .75, tone * (.30, .20, .17))
        f.h += (.10 * k).astype(np.float32)
    # ---- shaved beard
    jaw = np.clip(1 - np.maximum(0, f.z - (-4.9 + .62 * np.clip(f.a - 2.2, 0, 9)) + .5 * (n1 - .5)) / .7, 0, 1) * np.clip((f.z + 12.2 + (n1 - .5)) / 1.6, 0, 1) * np.clip((-5.0 - f.y) / 1.2, 0, 1)
    jaw = np.maximum(jaw, f.blob(0, -4.9, 2.7, .62, p=4) * face) * (1 - lip) * (1 - .75 * f.blob(0, -7.35, .7, .35)) * (1 - .55 * f.blob(4.0, -5.2, 1.4, 1.2))
    if s["stubble"]:
        dots = np.clip((.34 - pore) * 7, 0, 1)
        col = mixc(col, jaw * .42 * min(1, s["stubble"]), np.array(s["beard_shadow"]) * tone / .45)
        col = mixc(col, jaw * dots * .80 * min(1.2, s["stubble"]), np.array(s["hair"]) * 1.4)
        f.h += (jaw * dots * .05 * s["stubble"]).astype(np.float32)
    # ---- skin of the scalp under the hair, and the hair's own soft edge
    scalp = np.clip((hair_edge(f.x, f.y, f.z, s) + s.get("fill", 0) + (n2 - .5) * .9 + (n1 - .5) * .5) / (.85 + 1.9 * min(1.0, max(0.0, (.75 - s["scalp"]) / .3))), 0, 1) * (1 - ear)      # a shaved head fades out, it has no drawn edge
    if s["scalp"]:
        st = np.clip((.40 - pore) * 5, 0, 1)
        hc = np.array(s["hair"])
        col = mixc(col, scalp * (.55 + .40 * min(1, s["scalp"]) + .45 * st * (1.6 - s["scalp"])) * min(1, s["scalp"] * 1.4) * .95, hc * 1.05 + tone * .03)
        f.h += (scalp * st * .05).astype(np.float32)
    if s.get("beard"):                                                    # and of the chin under a beard
        c3 = np.stack([f.x, f.y, f.z], -1).reshape(-1, 3)
        root = np.clip((beard_edge(c3, s).reshape(f.x.shape) + .10 + (n2 - .5) * 1.1 + (n1 - .5) * .5) / .9, 0, 1) * (1 - lip) * face * (f.z > -14.5)
        col = mixc(col, root * (.62 + .38 * np.clip((.45 - pore) * 5, 0, 1)) * s["beard"], np.array(s["hair"]) * 1.05 + tone * .03)
        scalp = np.maximum(scalp, root * s["beard"])
    # ---- brows: every hair drawn
    brow = np.zeros(f.x.shape, np.float32)
    if s["brow"]:
        for sd in (1, -1):
            R, T, B, V = [], [], [], []
            for _ in range(int(330 * s["brow"])):
                t = rng.beta(1.25, 1.35)
                x, z, w, a = brow_line(t, s)
                o = rng.normal(0, .42)
                a += rng.normal(0, .16) - o * .7 * (t > .18)
                L = rng.uniform(.42, .80) * (1 - .35 * t) * s.get("brow_length", 1)
                x, z = x, z + o * w
                R.append((sd * x, z))
                T.append((sd * (x + L * math.cos(a)), z + L * math.sin(a)))
                B.append(sd * rng.uniform(.02, .16))
                V.append(rng.uniform(.45, 1))
            f.strokes(R, T, B, .017, brow, V)
        soft = np.zeros_like(brow)
        d, t, k = f.near([brow_line(q, s)[:2] for q in np.linspace(.03, .97, 14)], True, .9)
        w = np.array([brow_line(q, s)[2] for q in np.linspace(0, 1, 30)])
        soft.ravel()[k] = np.exp(-(d / (.62 * np.interp(t, np.linspace(0, 1, 30), w))) ** 2) * np.clip(t * 9, .35, 1)
        bc = np.array(s.get("brow_colour", s["hair"]))
        col = mixc(col, soft * .34 * min(1, s["brow"]), bc * .9 + tone * .10)
        col = mixc(col, brow * .72, bc)
        f.h += .10 * brow + .06 * soft
    # ---- lash line and wet rims are darker and pinker
    col = mixc(col, .50 * np.exp(-(np.abs(np.hypot((f.a - 3.33) / 1.42, (f.z - .92) / .56) - 1) / .13) ** 2) * face, tone * (.62, .38, .34))
    # ---- wrinkles
    A = lambda lo: float(np.clip((age - lo) / (1 - lo), 0, 1))
    wig = lambda pts, k=.05: [(x, z + rng.normal(0, k)) for x, z in pts]
    f.crease([(1.72, -2.35), (2.25, -3.3), (2.85, -4.6), (3.20, -5.9)], .07 + .28 * age, .19, lip=.35)
    f.crease([(1.75, .0), (2.3, -.70), (3.1, -1.05), (3.9, -.9)], .02 + .20 * age, .16, taper=.45)
    for i, q in enumerate(np.arange(0, A(.12) * 4.5)):
        z = 4.1 + i * .95
        f.crease(wig([(-4.6 + i * .3, z - .3), (-2.6, z + .16), (-.8, z - .05), (.8, z - .02), (2.7, z + .18), (4.5 - i * .2, z - .28)], .07), .06 + .24 * age, .06 + .03 * age, both=False)
    if age > .2:
        f.crease(wig([(.78, 1.55), (.70, 2.4), (.86, 3.4)]), .26 * age, .06)
        f.crease(wig([(1.02, 1.9), (1.05, 2.7)]), .14 * age, .05)
        for q in range(int(2 + 5 * age)):
            g = rad(-34 + 68 * q / (1 + 5 * age))
            f.crease(wig([(5.0, .75 + .5 * math.sin(g)), (5.55, .75 + 1.0 * math.sin(g)), (6.1 + .4 * math.cos(g), .75 + 1.75 * math.sin(g))], .03), .05 + .20 * age, .035 + .02 * age)
        f.crease([(3.05, -6.75), (3.25, -7.5), (3.30, -8.6)], .34 * A(.25), .10)
        f.crease([(2.0, -1.0), (3.0, -1.75), (4.4, -1.75)], .20 * A(.3), .16, taper=.45)
        for q in range(7):
            x = -1.8 + 3.6 * q / 6 + rng.normal(0, .1)
            f.crease([(x, -5.35), (x * .94, -4.6)], .16 * A(.45), .035, both=False)
        for z in (-12.4, -13.9, -15.6):
            f.crease(wig([(-5.5, z + .9), (-2.5, z - .1), (0, z - .35), (2.5, z), (5.5, z + .8)], .12), .10 + .26 * age, .10, both=False)
        f.h += (A(.35) * .05 * (np.clip(crackle * 5, 0, 1) - 1) * (1 - lip)).astype(np.float32)
    # ---- pores, fine lines, lip ridges
    pk = (.46 + .70 * f.blob(0, -1.8, 1.9, 2.6) + .55 * f.blob(3.4, -2.5, 2.2, 1.9) + .25 * f.blob(0, 4.6, 3.4, 2.0) + .25 * f.blob(0, -8.6, 1.7, 1.0)) * (1 - lip) * (1 - .8 * f.blob(3.3, -.6, 1.9, 1.0))
    f.h -= (np.clip((.36 - pore) / .36, 0, 1) ** 1.4 * .120 * pk * s["pores"]).astype(np.float32)
    f.h -= ((1 - np.clip(crackle * 7, 0, 1)) * .040 * (1 - lip)).astype(np.float32)
    f.h += ((n2 - .5) * .085 + (n1 - .5) * .16 * (1 - lip)).astype(np.float32)          # living skin is never flat: it breaks up the shine
    f.h -= (lip * np.clip(1 - np.abs(np.sin(f.x * 15 + 5 * (n0 - .5) + 17 * (n1 - .5))) * 2.2, 0, 1) * .115 * (.5 + n0)).astype(np.float32)
    col = mixc(col, lip * np.clip(1 - np.abs(np.sin(f.x * 15 + 5 * (n0 - .5) + 17 * (n1 - .5))) * 2.2, 0, 1) * .13 * (.4 + 1.2 * n1), lc * .55)
    col *= (1 - .16 * pk * np.clip((.30 - pore) / .30, 0, 1) * (1 - scalp))[..., None]
    # ---- scars: ((points), width cm, how raised)
    for pts, w, up in s["scars"]:
        d, t, k = f.near(pts, False, w * 5)
        e = np.exp(-(d / w) ** 2) * np.clip(np.minimum(t, 1 - t) / .10, 0, 1)
        tmp = np.zeros(f.x.shape)
        tmp.ravel()[k] = e * (.75 + .5 * n2.ravel()[k])
        col = mixc(col, tmp * .72, tone * s.get("scar_tone", 1.0) * (1.10, .92, .92) + (.03, .0, .0))
        col = mixc(col, np.clip(tmp * (1 - tmp) * 2.4, 0, 1) * .35, warm * .9)
        f.h += (tmp * up).astype(np.float32)
    if s.get("warpaint"):                                                # smeared band across the eyes: colour, middle, half height, strength
        pc, z0, hh, k_ = s["warpaint"]
        e = hh - np.abs(f.z - z0 - .10 * f.a * (f.a > 4)) + (n1 - .5) * .55 + (n2 - .5) * .45 + .22 * np.sin(f.x * 1.7 + 6 * n0)
        w_ = smooth(-.05, .32, e) * smooth(8.6, 6.8, f.a + 1.2 * (n1 - .5)) * face * (1 - .55 * np.clip((n2 - .52) * 5, 0, 1) * (1 - smooth(.3, .9, e) * .6))
        col = mixc(col, w_ * k_ * (.86 + .2 * n1), pc)
        f.h += (.03 * w_).astype(np.float32)
    for pts, w_, ic, both in s.get("ink", ()):                            # fine lines drawn on the skin
        d, t, k = f.near(pts, both, .4)
        tmp = np.zeros(f.x.shape)
        tmp.ravel()[k] = np.clip((w_ - d) / .022 + .5, 0, 1) * (t > 0) * (t < 1)
        col = mixc(col, tmp * (.80 + .15 * n2), ic)
    for x0, z0, rx, rz, turn, v in s.get("soot", ()):                     # wiped by the back of a glove: long soft smears, streaked along the stroke
        c_, s_ = math.cos(rad(turn)), math.sin(rad(turn))
        a_, b_ = ((f.x - x0) * c_ + (f.z - z0) * s_) / rx, (-(f.x - x0) * s_ + (f.z - z0) * c_) / rz
        e = np.exp(-np.abs(a_ + 1.1 * (n0 - .5)) ** 2.4 - np.abs(b_ + 1.3 * (n1 - .5) + .5 * (n0 - .5)) ** 2.0) * face
        e = e * np.clip(.62 + 1.5 * (n1 - .45) + .55 * (n2 - .5), 0, 1) * (.90 + .10 * np.sin(b_ * 13 + 9 * n1))
        col = mixc(col, np.clip(e * 1.15, 0, .92) * v * (1 - .5 * lip), (.034, .029, .026))
    if s["dirt"]:
        d = np.clip((n0 - .50) * 4 + (n1 - .5) * 1.6 + (n2 - .5) * .8, 0, 1) * s["dirt"]
        col = mixc(col, d * (1 - .7 * lip) * .62, (.040, .032, .027))
    if s.get("ash"):                                                     # fine pale ash: caught on brow, nose and cheekbones, wiped thin round the eyes, streaked where sweat ran
        up = .35 * f.blob(0, 5.6, 6.5, 2.6) + .55 * f.blob(4.3, -2.2, 2.4, 1.5) + .35 * f.blob(0, -1.6, 1.1, 2.6) + .40 * f.blob(0, -9.2, 2.6, 1.2) + .30
        d = np.clip(.10 + (n0 - .44) * 2.6 + (n1 - .5) * 1.5 + (n2 - .5) * .9, 0, 1) * up
        for x0, z1, z0, wd in s.get("tracks", ()):                       # tears or sweat washed a line through it
            w_ = wd * (1 + .5 * (n1 - .5) * 2)
            d = d * (1 - .85 * np.exp(-((f.x - x0 - .16 * np.sin(f.z * 1.3 + x0)) / w_) ** 2) * smooth(z0 - .6, z0 + .4, f.z) * smooth(z1 + .2, z1 - .2, f.z))
        d = d * (1 - .75 * f.blob(3.1, .1, 1.7, 1.0)) * (1 - .55 * lip)
        col = mixc(col, np.clip(d, 0, 1) * s["ash"], s.get("ash_colour", (.330, .310, .285)))
    # the wet inner edge of the lips lies in shade: no hard glint there
    seam = lip * smooth(.70, .95, deep)
    line = smooth(2.75, 2.1, f.a) * face
    shut = np.clip((.80 - F["shade"][..., 0]) / .45, 0, 1) * smooth(.55, .25, np.abs(f.z - mx)) * line              # where the lips meet: deep red, never black
    col = mixc(col, shut * .80, lc * .20)
    col = mixc(col, np.exp(-(((f.z - mx) / .09) ** 2)) * line * .50, lc * .30)
    col = mixc(col, .22 * np.exp(-((f.a - 2.62) / .20) ** 2 - ((f.z - mx) / .16) ** 2) * face, tone * (.50, .36, .32))      # shade in the corners
    rough = .47 + .30 * seam + .10 * (n1 - .5) - .09 * f.blob(0, -1.5, 1.6, 3.0) - .06 * f.blob(0, 4.5, 3.4, 2.2) - .08 * lip - .05 * s["shine"] + .10 * brow + .20 * (n2 - .5) + .16 * np.clip((.34 - pore) / .34, 0, 1) * (1 - lip)
    rough = rough + .06 * jaw * min(1, s["stubble"])
    rough = rough + (.98 - rough) * np.maximum(scalp * min(1, s["scalp"] * 1.5), shut)     # skin under hair is matt
    return np.clip(col, 0, 1), f.h, np.clip(rough, .2, .98), dict(scalp=scalp)


def region_masks(txt, size=2048):
    """Lip and fingernail outlines in the body's texture layout."""
    head, blob = txt.strip().split("\n", 1)
    raw, at, out = zlib.decompress(base64.b85decode(blob.replace("\n", ""))), 0, {}
    for n, (x0, y0, h, w) in json.loads(head).items():
        out[n] = (x0 / size, y0 / size, (x0 + w) / size, (y0 + h) / size, np.frombuffer(raw, np.uint8, h * w, at).reshape(h, w) / 255.0)
        at += h * w
    return out


def look_up(mask, u, v):
    """Smooth reading of a region mask at texture positions."""
    x0, y0, x1, y1, a = mask
    h, w = a.shape
    x, y = (u - x0) / (x1 - x0) * w - .5, (v - y0) / (y1 - y0) * h - .5
    ok = (x > 0) & (x < w - 1.01) & (y > 0) & (y < h - 1.01)
    x, y = np.clip(x, 0, w - 1.01), np.clip(y, 0, h - 1.01)
    i, j = x.astype(int), y.astype(int)
    fx, fy = x - i, y - j
    return ok * ((a[j, i] * (1 - fx) + a[j, i + 1] * fx) * (1 - fy) + (a[j + 1, i] * (1 - fx) + a[j + 1, i + 1] * fx) * fy)


HEAD_UV = (.6410, .1490, .9945, .8190)                                    # where head and neck sit in the body's texture layout


def body_part(person, keep, name, levels=0):
    """Cut faces out of the body as their own object, with the body's texture layout and skin weights."""
    F = person.F[keep]
    used, inv = np.unique(F, return_inverse=True)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in person.P[used]], [], inv.reshape(F.shape).tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    uv = person.tex[person.corner[keep]].reshape(-1, 2)
    for n in ("UVMap", "Detail"):
        me.uv_layers.new(name=n).data.foreach_set("uv", uv.ravel())
    me.uv_layers.active = me.uv_layers["UVMap"]
    me.attributes.new("canon", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", (person.C[used] + (1, 1, 0)).ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    groups = {}
    for k, i in enumerate(used):
        for b, x in person.bones_of(i).items():
            groups.setdefault(b, []).append((k, x))
    for b, l in groups.items():
        g = ob.vertex_groups.new(name=b)
        for k, x in l:
            g.add([k], x, "REPLACE")
    if levels:
        select(ob)
        m = ob.modifiers.new("s", "SUBSURF")
        m.levels = m.render_levels = levels
        m.uv_smooth = "PRESERVE_BOUNDARIES"
        bpy.ops.object.modifier_apply(modifier=m.name)
    return ob


def round_fingers(ob, wide=.0165):
    """One more level of detail on the fingers alone: tips and knuckles stay round in close-up."""
    J = [[np.asarray(q, float) * vec(sg, 1, 1) for q in j] for sg in (1, -1) for n, j in fingers()]
    line = np.array([a + (b - a) * s for j in J for a, b in list(zip(j, j[1:])) + [(j[3], j[3] + (j[3] - j[2]))] for s in np.linspace(0, 1, 7)])
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    c = np.array([f.calc_center_median() for f in bm.faces]).reshape(-1, 3)
    near = np.array([np.linalg.norm(line - q, axis=1).min() < wide for q in c]) if len(c) else []
    E = list({e for f, k in zip(list(bm.faces), near) if k for e in f.edges})
    if E:
        bmesh.ops.subdivide_edges(bm, edges=E, cuts=1, use_grid_fill=True, smooth=1.0)
        bm.normal_update()
        bm.to_mesh(ob.data)
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    bm.free()
    ob.data.update()


def skin_fields(ob, crop, w, h):
    """What the skin painter needs to know at every pixel of a crop of the texture layout."""
    me = ob.data
    lay = me.uv_layers.new(name="Crop")
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers["Detail"].data.foreach_get("uv", uv)
    uv = (uv.reshape(-1, 2) - crop[:2]) / (np.array(crop[2:]) - crop[:2])
    lay.data.foreach_set("uv", uv.ravel())

    def cells(N):
        p = N.n("ShaderNodeTexVoronoi", feature="F1")
        N.put(p.inputs["Vector"], N.pos)
        p.inputs["Scale"].default_value = 1050
        q = N.n("ShaderNodeTexVoronoi", feature="F1")
        N.put(q.inputs["Vector"], N.pos)
        q.inputs["Scale"].default_value = 420
        c = N.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
        N.put(c.inputs["Vector"], N.pos)
        c.inputs["Scale"].default_value = 780
        return three(N, p.outputs["Distance"], q.outputs["Distance"], c.outputs["Distance"])
    def near_shade(N):                                                   # how closed-in the skin is, within a few millimetres
        a = N.n("ShaderNodeAmbientOcclusion", samples=24, only_local=True)
        a.inputs["Distance"].default_value = .0045
        return a.outputs["Color"]
    out = bake_fields(ob, "Crop", w, h, {
        "canon": lambda N: N.n("ShaderNodeAttribute", attribute_name="canon").outputs["Vector"],
        "noise": lambda N: three(N, N.noise(16, 3, .5), N.noise(75, 4, .55), N.noise(420, 3, .6)),
        "cells": cells, "shade": near_shade})
    me.uv_layers.remove(me.uv_layers["Crop"])
    return out


def skin_material(name, colour, height, rough, crop):
    """Painted skin, read through the body's own texture layout."""
    ims = [picture(name + "_colour", colour), picture(name + "_data", np.stack([height / 2.4 + .5, rough, np.zeros_like(rough)], -1), True)]
    hi = bpy.data.images.new(name + "_height", height.shape[1], height.shape[0], float_buffer=True)
    hi.colorspace_settings.name = "Non-Color"
    hi.pixels.foreach_set(np.concatenate([height[..., None].repeat(3, 2), np.ones(height.shape + (1,))], 2).astype(np.float32).ravel())
    hi.pack()

    def skin(N):
        m = N.n("ShaderNodeMapping")
        N.put(m.inputs["Vector"], N.n("ShaderNodeUVMap", uv_map="Detail").outputs[0])
        sx, sy = 1 / (crop[2] - crop[0]), 1 / (crop[3] - crop[1])
        m.inputs["Scale"].default_value = (sx, sy, 1)
        m.inputs["Location"].default_value = (-crop[0] * sx, -crop[1] * sy, 0)
        t = []
        for im in (ims[0], ims[1], hi):
            x = N.n("ShaderNodeTexImage", extension="EXTEND")
            x.image = im
            N.put(x.inputs[0], m.outputs[0])
            t.append(x.outputs[0])
        return dict(color=t[0], rough=N.split(t[1])[1], height=N.mul(N.split(t[2])[0], .001), round=0)
    return material(name, skin, "skin")


def paint_body(F, nails, spec):
    """Hands, arms, neck and chest: the same skin as the face, with knuckles, veins and fingernails."""
    s = {**SKIN, **spec}
    c, n, v = F["canon"], F["noise"], F["cells"]
    x, y, z = np.abs(c[..., 0] - 1), c[..., 1] - 1, c[..., 2]
    n0, n1, n2 = n[..., 0], n[..., 1], n[..., 2]
    pore, crackle = v[..., 0], v[..., 2]
    tone, warm, cool, age = np.array(s["tone"]), np.array(s["warm"]), np.array(s["cool"]), s["age"]
    mixc = lambda c, k, t: c + (np.asarray(t, np.float32) - c) * np.clip(k, 0, 1)[..., None].astype(np.float32)
    col = np.broadcast_to(tone.astype(np.float32), x.shape + (3,)).copy()
    col *= (1 + .16 * s["mottled"] * (n0 - .5) * 2)[..., None]
    red = np.where(x < .3, .10 * np.clip((1.623 - z) / .03, 0, 1) + .12 * np.clip((1.58 - z) / .06, 0, 1), .10)
    hand = np.clip((x - .60) / .03, 0, 1)
    J = s.get("knuckles", [])
    h = np.zeros(x.shape, np.float32)
    for p, r, k in J:                                                    # creased, reddish skin over every finger joint
        d = np.sqrt((x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2) / r
        g = np.exp(-d ** 2)
        red = red + .55 * k * g
        h -= (g * k * (.10 + .16 * age) * np.clip(1 - np.abs(np.sin(d * 9 + n1 * 5)) * 1.7, 0, 1)).astype(np.float32)
    red = (red + hand * .10) * (.62 + .76 * n1)
    col = mixc(col, red * .62, warm)
    vein = np.clip(1 - np.abs(n0 - .5) * 26, 0, 1) * np.clip((x - .50) / .1, 0, 1)
    col = mixc(col, vein * .26 * s["veins"], cool * (.85, 1.05, 1.25))
    h += (vein * .30 * s["veins"] * (.4 + age)).astype(np.float32)
    if s["spots"] or s["freckles"]:
        k = np.clip((.20 - v[..., 1]) * 6, 0, 1) * np.clip((n1 - .46) * 6, 0, 1)
        col = mixc(col, k * .45 * max(s["spots"], s["freckles"]), tone * (.55, .42, .34))
    nail = np.clip((nails - .25) / .4, 0, 1)
    col = mixc(col, nail * .8, tone * (1.10, 1.02, 1.0) + (.05, .02, .02))
    ridge = np.clip(1 - np.abs(nails - .30) / .22, 0, 1)
    col = mixc(col, ridge * .45, tone * (.50, .36, .32))
    h += (nail * .35 - ridge * .18).astype(np.float32)
    h -= ((1 - np.clip(crackle * 6, 0, 1)) * (.032 + .05 * hand * (.5 + age)) * (1 - nail)).astype(np.float32)
    h -= (np.clip((.36 - pore) / .36, 0, 1) ** 1.4 * .045 * s["pores"] * (1 - nail)).astype(np.float32)
    h += (((n2 - .5) * .085 + (n1 - .5) * .14) * (1 - nail)).astype(np.float32)
    grime, arm = s.get("hand_dirt", s["dirt"]), np.clip((x - .30) / .12, 0, 1)                  # hands may be dirtier than the neck, which matches the face
    if grime:
        k = (np.clip((n0 - .44) * 4 + (n1 - .5) * 1.6 + (n2 - .5), 0, 1) * min(1, grime * 1.5) + ridge * grime) * arm
        col = mixc(col, np.clip(k * (1 + .5 * max(0, grime - .5) * smooth(.62, .74, x)), 0, 1) * (.60 + .36 * max(0, grime - .62)), (.040, .032, .027))
    if s.get("ash"):
        col = mixc(col, np.clip((n0 - .44) * 2.4 + (n1 - .5) * 1.6 + (n2 - .5) * .9 + .12, 0, 1) * s["ash"] * .50, s.get("ash_colour", (.330, .310, .285)))
    if s["dirt"]:
        col = mixc(col, np.clip((n0 - .50) * 4 + (n1 - .5) * 1.6 + (n2 - .5) * .8, 0, 1) * s["dirt"] * (1 - arm) * .62, (.040, .032, .027))
    rough = .50 + .10 * (n1 - .5) + .18 * (n2 - .5) - .22 * nail
    return np.clip(col, 0, 1), h, np.clip(rough, .2, .9)


def paint_eye(iris=((.050, .100, .120), (.16, .24, .22)), size=768, R=.0157, ri=.0056, red=.5, seed=3, yellow=0.0):
    """Eyeball seen from the front, laid out as a disc: fibres, dark rim, veins, and the lid's soft shadow."""
    q = (np.arange(size) + .5) / size * 2 - 1
    x, z = np.meshgrid(q, q)
    span = rad(115)
    r = np.hypot(x, z) * span * R * 1000                                  # mm along the ball
    a = np.arctan2(z, x)
    g = np.random.default_rng(seed)
    mixc = lambda c, k, t: c + (np.asarray(t) - c) * np.clip(k, 0, 1)[..., None]
    wave = lambda k, n, amp: sum(g.uniform(.4, 1) * np.sin(a * int(g.integers(*k)) + g.uniform(0, 7) + amp * np.sin(r * g.uniform(.7, 2) + g.uniform(0, 7))) for _ in range(n)) / n ** .5
    col = np.broadcast_to(np.array((.58, .53 - .02 * yellow, .49 - .11 * yellow)), x.shape + (3,)).copy()
    # sclera: pinker towards the corners, thin crooked veins
    side = np.clip((np.abs(x) * span * R * 1000 - 7) / 8, 0, 1)
    col = mixc(col, side * (.32 + .3 * red), (.52, .20, .17))
    for _ in range(int(20 + 26 * red)):
        a0 = g.choice([0, math.pi]) + g.normal(0, .55)
        d = np.abs(np.angle(np.exp(1j * (a - a0 - .10 * np.sin(r * g.uniform(.8, 2.2) + g.uniform(0, 7)) - .05 * np.sin(r * 4 + g.uniform(0, 7)))))) * r
        r0 = g.uniform(7.5, 11)
        k = np.clip(1 - d / g.uniform(.05, .13), 0, 1) * np.clip((r - r0) / 5, 0, 1)
        col = mixc(col, k * g.uniform(.3, .7) * (.5 + .7 * red), (.46, .07, .06))
    i = ri * 1000
    lo, hi_ = np.array(iris[0]), np.array(iris[1])
    t = np.clip((r - 1.9) / (i - 1.9), 0, 1)
    fib = np.clip(.5 + .22 * wave((30, 90), 9, .5) + .16 * wave((90, 170), 7, .3), 0, 1)
    crypt = np.clip(wave((7, 22), 5, 1.2) - .75, 0, 1) * np.exp(-((t - .52) / .24) ** 2)
    ic = lo[None, None] + (hi_ - lo)[None, None] * (fib ** 1.3)[..., None]
    ic = mixc(ic, np.exp(-((t - .20 - .04 * wave((9, 20), 4, .2)) / .13) ** 2) * .55, hi_ * (1.35, 1.12, .75))
    ic = mixc(ic, crypt * .8, lo * .45)
    ic = ic * (1 - .62 * np.clip((t - .72) / .28, 0, 1) ** 1.4)[..., None] * (1.05 - .55 * np.clip(z * span * R * 1000 / i, -.6, 1))[..., None]
    ic = ic * .74 + ic.mean(-1, keepdims=True) * .26                      # real irises are never pure colour
    m = np.clip((i + .22 - r + .10 * wave((14, 40), 5, .1)) / .55, 0, 1)
    col = mixc(col, m, ic)
    col = mixc(col, np.clip((2.05 + .04 * wave((9, 30), 4, .1) - r) / .16, 0, 1), (.004, .004, .005))
    lid = np.clip((z * span * R * 1000 - .7) / 4.0, 0, 1)
    col *= (1 - .62 * lid - .22 * np.clip((-z * span * R * 1000 - 3.6) / 3.5, 0, 1))[..., None]
    rough = np.where(r < i + .6, .05, .16)
    return np.clip(col, 0, 1), rough


def eyeballs(M, person, look=(0, 0), ri=.0056, density=3.2, seg=28):
    """Both eyes with a real cornea bulge. look: degrees to the left and up."""
    for e, bone in zip(person.eyes, ("DEF-eye.L", "DEF-eye.R")):
        c, R = e[:3], e[3]
        d = unit(vec(math.sin(rad(look[0])), -math.cos(rad(look[0])) * math.cos(rad(look[1])), math.sin(rad(look[1]))))
        rx = unit(np.cross(d, vec(0, 0, 1)))
        up = np.cross(rx, d)
        rx = -rx if rx[0] < 0 else rx
        th = np.radians([0, 4, 9, 14, 18, 21.5, 25, 31, 39, 50, 63, 80, 98])
        ti = ri / R
        V, uv = [], []
        for q in th:
            b = R + .00115 * max(0.0, 1 - (q / (ti * 1.12)) ** 2)
            for k in range(seg):
                f = 2 * math.pi * k / seg
                V.append(c + b * (d * math.cos(q) + (rx * math.cos(f) + up * math.sin(f)) * math.sin(q)))
                uv.append((q * math.cos(f), q * math.sin(f)))
        F = [[i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k] for i in range(1, len(th) - 1) for k in range(seg)]
        F += [[0, seg + k, seg + (k + 1) % seg, seg + (k + 2) % seg] for k in range(0, seg, 2)]
        # outward facing
        n = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][3]] - V[F[0][0]])
        if n @ d < 0:
            F = [f[::-1] for f in F]
        M.add(V, F, [[(uv[i][0] * R * density, uv[i][1] * R * density) for i in f] for f in F], "eye", bone, None, False, ((-1, -1), [[(.5 + uv[i][0] / rad(115) / 2, .5 + uv[i][1] / rad(115) / 2) for i in f] for f in F]))


def eye_material(iris, **k):
    c, r = paint_eye(iris, **k)
    a, b = picture("eye_colour", c), picture("eye_rough", r, True)

    def eye(N):
        t = []
        for im in (a, b):
            x = N.n("ShaderNodeTexImage", extension="EXTEND")
            x.image = im
            N.put(x.inputs[0], N.n("ShaderNodeUVMap", uv_map="Detail").outputs[0])
            t.append(x.outputs[0])
        return dict(color=t[0], rough=N.split(t[1])[0], round=0)
    return material("Eye", eye, "skin")


# -------------------------------------------------------------------- hair ---
def strand_sheet(root, mid, tip, seed=5, lash=(.012, .009, .008), brow=None, grey=0.0, spread=.35, size=2048, fur=None):
    """Painted hair strands with cut-out edges. Upper part: eight long locks, from dense to wispy.
    Lower part: sixteen short tufts; 0-5 beard and hair ends, 6-10 brow, 11-15 lashes."""
    g = np.random.default_rng(seed)
    col, a = np.zeros((size, size, 3), np.float32), np.zeros((size, size), np.float32)
    nx, sh = np.zeros((size, size), np.float32), np.zeros((size, size), np.float32)
    root, mid, tip = (np.array(c, float) for c in (root, mid, tip))
    k = size / 2048

    def strand(cx, w0, w1, y0, y1, c0, c1, c2, lum, lo, hi_, late=0.0):
        """cx(v): centre in pixels at 0-1 from root to tip. Rows run downwards from the root.
        late: pixels before the hair leaves the skin, so that a hairline is never a straight cut."""
        rows = np.arange(int(y1), int(y0 - late))
        v = (y0 - rows) / (y0 - y1)
        x, w = cx(v), (w0 + (w1 - w0) * v ** 1.6) / 2
        if late:
            w = w * (.22 + .78 * np.clip((y0 - late - rows) / (70 * k), 0, 1) ** .8)
        n = int(math.ceil(w0 / 2 + 1))
        off = np.arange(-n, n + 1)
        X = np.floor(x)[:, None] + off
        d = (X + .5 - x[:, None]) / np.maximum(w, .35)[:, None]
        ok = (np.abs(d) < 1) & (X >= lo) & (X < hi_)
        R_, C_ = np.broadcast_to(rows[:, None], X.shape)[ok], X[ok].astype(int)
        t = np.broadcast_to(v[:, None], X.shape)[ok]
        c = np.where((t < .4)[:, None], c0 + (c1 - c0) * (t / .4)[:, None], c1 + (c2 - c1) * ((t - .4) / .6)[:, None])
        q = d[ok]
        col[R_, C_] = c * (lum * (1 - .45 * np.abs(q) ** 2))[:, None]
        a[R_, C_] = 1
        nx[R_, C_] = q * .75
        sh[R_, C_] = lum

    W, long_ = 256 * k, 1536 * k
    fur = None if fur is None else [np.array(c, float) for c in fur]      # pelt colours for the last four long locks
    for c, (n, fill, wisp) in enumerate(((95, .90, .10), (90, .84, .16), (78, .74, .25), (66, .60, .35), (52, .42, .5), (38, .25, .7), (24, .10, .9), (13, .04, 1.0))):
        pelt = fur is not None and c >= 4
        if pelt:
            n, fill, wisp = ((190, .52, .8), (170, .46, .9), (150, .38, 1.0), (120, .30, 1.1))[c - 4]
        x0 = c * W
        cl = g.uniform(.12, .88, 5 if n > 40 else 3)
        for i in range(n):
            under = i < n * .45
            p = g.uniform(.05, .95) if n > 40 else g.normal(.5, .20)
            to = cl[np.abs(cl - p).argmin()] + g.normal(0, .05)
            pull, wa, wf, ph = g.uniform(.35, .85), g.uniform(.004, .022), g.uniform(3, 9), g.uniform(0, 7)
            if pelt:
                to, pull = p + (to - p) * .35 + g.normal(0, .06), g.uniform(.2, .7)
            end = (fill + (1 - fill) * g.random() ** wisp) if under else min(1, fill * .8 + g.random() * (1.05 - fill * .8))
            lum = g.uniform(.45, .72) if under else g.uniform(1 - spread, 1 + spread)
            gr = mid + (np.array((.42, .41, .40)) - mid) * (.30 + .55 * g.random() ** 1.3 + .15 * grey) if g.random() < grey else None      # grey hairs keep some of their old colour
            c0, c1, c2 = fur if pelt else (root, mid, tip) if gr is None else (gr * .6, gr, gr * 1.15)
            f = lambda v, p=p, to=to, pull=pull, wa=wa, wf=wf, ph=ph, e=end: x0 + W * np.clip(p + (to - p) * pull * (v * e) ** 1.5 + wa * np.sin(v * e * wf + ph) * (v * e + .1), .015, .985)
            strand(f, (g.uniform(6, 10) if under else g.uniform(2.6, 4.6)) * k if pelt else g.uniform(9, 15) * k if under else g.uniform(3.2, 7) * k, 1.2 * k, size - 1, size - 1 - (long_ - 6 * k) * end, c0, c1, c2, lum, x0 + 1, x0 + W - 1, (4 + 70 * g.random() ** 1.5 if under else 4 + 150 * g.random() ** 1.7) * k)
    w, top = 128 * k, 500 * k
    brow = np.array(brow if brow is not None else mid, float)
    lash = np.array(lash, float)
    for c in range(16):
        x0 = c * w
        n, wd = ((26, 6), (22, 5.5), (18, 5), (14, 5), (10, 4.5), (7, 4))[c] if c < 6 else ((15, 5), (13, 5), (11, 5), (9, 5), (7, 5))[c - 6] if c < 11 else ((4, 13), (5, 12), (4, 12), (3, 13), (5, 11))[c - 11]
        for i in range(n):
            p, bow_ = (g.uniform(.10, .90), g.normal(0, .10)) if c < 11 else ((i + .5) / n * .7 + .15 + g.normal(0, .02), 0)
            to = p + (.5 - p) * (g.uniform(.1, .6) if c < 11 else g.uniform(.3, .75))
            f = lambda v, p=p, to=to, b=bow_: x0 + w * np.clip(p + (to - p) * v ** 1.3 + b * np.sin(v * math.pi), .02, .98)
            c0, c1, c2 = (root, mid, tip) if c < 6 else (brow, brow, brow) if c < 11 else (lash, lash, lash)
            strand(f, wd * k, 1.0 * k, top, top - (top - 8 * k) * g.uniform(.62, 1), c0, c1, c2, g.uniform(1 - spread, 1 + spread) if c < 11 else 1, x0 + 1, x0 + w - 1, (3 + 90 * g.random() ** 1.5) * k if c < 6 else 0.0)
    # colour bleeds outwards so that mipmaps do not pick up black
    ok = a > .5
    for ch in (col, ):
        full = heal(np.concatenate([ch, sh[..., None]], 2), ok)
        col, sh = full[..., :3], full[..., 3]
    normal = np.stack([nx * .5 + .5, np.full_like(nx, .5), np.sqrt(np.maximum(1 - nx ** 2, 0)) * .5 + .5], -1)
    orm = np.stack([np.clip(.55 + .45 * sh, 0, 1), np.clip(.70 + .12 * (1 - sh), 0, 1), np.zeros_like(sh)], -1)
    return col, a, normal, orm


def strand_images(name, sheet, out_dir):
    """Save the strand sheet and return the pictures a finished material needs."""
    col, a, normal, orm = sheet
    res = {"basecolor": picture(name + "_basecolor", np.concatenate([col, a[..., None]], 2)), "orm": picture(name + "_orm", orm, True), "normal": picture(name + "_normal", normal, True)}
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        bpy.context.scene.render.image_settings.quality = 92
        for k, im in res.items():
            im.unpack(method="REMOVE") if im.packed_file and False else None
            im.file_format = "PNG" if k == "basecolor" else "JPEG"
            im.filepath_raw = os.path.join(out_dir, "%s_%s.%s" % (name, k, "png" if k == "basecolor" else "jpg"))
            im.save(quality=92)
    return res


class Locks:
    """Collects strand cards; shading normals follow the head, which is what makes cards read as one head of hair."""

    def __init__(self, head):
        from mathutils.bvhtree import BVHTree
        self.both = False                                                 # True: tufts that stand up and are seen from either side
        me = head.data
        self.co = np.array([v.co for v in me.vertices])
        self.vn = np.array([v.normal for v in me.vertices])
        c = np.empty(len(me.vertices) * 3)
        me.attributes["canon"].data.foreach_get("vector", c)
        self.canon = c.reshape(-1, 3) * 100 - (100, 100, 172.5)
        F = [list(p.vertices) for p in me.polygons]
        self.F = [(q + q[-1:])[:4] for q in F]                           # a triangle counts its last corner twice
        self.T = BVHTree.FromPolygons(self.co.tolist(), F)
        self.Tc = BVHTree.FromPolygons(self.canon.tolist(), F)
        self.v, self.f, self.uv, self.n, self.w = [], [], [], [], []

    def skin(self, p):
        """Closest point on the head, and the way out of it."""
        loc, n, _, d = self.T.find_nearest(Vector(p))
        return np.array(loc), np.array(n)

    def canon_at(self, p):
        """Where the closest bit of skin sits on the average head, in cm."""
        loc, _, i, _ = self.T.find_nearest(Vector(p))
        q = self.F[i]
        w = 1 / (np.linalg.norm(self.co[q] - np.array(loc), axis=1) + 1e-6) ** 2
        return (w / w.sum()) @ self.canon[q]

    def front(self, x, z):
        """The point of this face that sits at (x, z) cm on the average face."""
        loc, n, i, d = self.Tc.ray_cast(Vector((x, -40, z)), Vector((0, 1, 0)))
        if loc is None:
            return None
        q = self.F[i]
        a = np.array([self.canon[k] for k in q])
        w = 1 / (np.linalg.norm(a - np.array(loc), axis=1) + 1e-6) ** 2
        w /= w.sum()
        p, n = self.skin(w @ self.co[q])
        return p, n

    def roots(self, inside, gap, seed=1, most=4000):
        """Evenly scattered points where inside(canon points) says there is hair: (point, normal, canon)."""
        g = np.random.default_rng(seed)
        A = np.array([self.co[f] for f in self.F])
        ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) / 2 + np.linalg.norm(np.cross(A[:, 2] - A[:, 0], A[:, 3] - A[:, 0]), axis=1) / 2
        cc = np.array([self.canon[f].mean(0) for f in self.F])
        ok = inside(cc) > -.6
        ar = ar * ok
        pick = g.choice(len(ar), min(most * 6, 30000), p=ar / ar.sum())
        st = g.random((len(pick), 2))
        kept, out, cell = [], [], {}
        for i, (s, t) in zip(pick, st):
            w = np.array([(1 - s) * (1 - t), s * (1 - t), s * t, (1 - s) * t])
            p, c = w @ A[i], w @ self.canon[self.F[i]]
            if inside(c[None])[0] < 0:
                continue
            key = tuple(np.floor(p / gap).astype(int))
            if any(np.linalg.norm(p - q) < gap for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for q in cell.get((key[0] + dx, key[1] + dy, key[2] + dz), ())):
                continue
            cell.setdefault(key, []).append(p)
            n = w @ self.vn[self.F[i]]
            out.append((p, unit(n), c))
            if len(out) >= most:
                break
        return out

    def grow(self, p, d, length, steps, keep, bend=None, fall=0.0, stiff=.7, hug=.6, ears=False):
        """Walk out from the scalp. keep(s): distance to hold from the skin at 0-1 along the lock; bend(p, s): direction wanted there.
        ears: hair from the temple goes over the ear instead of through it (and may come back too short to use)."""
        p, d = np.array(p, float), unit(d)
        q, n = self.skin(p)
        out, ns = [p + n * .0006], [n]
        st = length / steps
        fore = ears and self.canon_at(p)[1] < -7.0
        for k in range(steps):
            s = (k + 1) / steps
            want = bend(p, s) if bend is not None else d
            if fore:
                c = self.canon_at(p)
                if abs(c[0]) > 5.0 and c[2] < 2.5 and c[1] < -1.5:           # combed up in front of the ear, then back over it
                    want = unit(want) * .45 + vec(0, -.10, 1) * float(smooth(2.5, 1.5, c[2]))
            d = unit(d * stiff + unit(want) * (1 - stiff) + vec(0, 0, -1) * fall * s)
            p = p + d * st
            q, n = self.skin(p)
            if fore:
                c = self.canon_at(p)
                if abs(c[0]) > 6.9 and -6.0 < c[2] < 1.3 and c[1] > -7.9:
                    break
            h = float((p - q) @ n)
            near = np.linalg.norm(p - q)
            if near < .06 or h < 0:
                p2 = p + n * (keep(s) - h) * (1 if h < keep(s) else hug)
                d = unit(p2 - out[-1])
                p = p2
            out.append(p.copy())
            ns.append(n if near < .05 else unit(ns[-1] * .6 + n * .4))
        return np.array(out), np.array(ns)

    def card(self, pts, ns, w0, w1, column, short=False, across=1, arch=.12, bone="DEF-spine.006", v0=0.0, v1=1.0, flip=False, soft=.72, tilt=0.0, pinch=0.0):
        """Ribbon along pts, facing ns. column: which lock of the strand sheet."""
        n = len(pts)
        T = np.gradient(np.asarray(pts), axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
        base = len(self.v)
        cols = across + 1
        for i in range(n):
            s = i / (n - 1)
            side = np.cross(T[i], ns[i])
            side = unit(side) if np.linalg.norm(side) > 1e-6 else vec(1, 0, 0)
            up = unit(np.cross(side, T[i]))
            up = up if up @ ns[i] > 0 else -up
            if tilt:
                side, up = side * math.cos(tilt) + up * math.sin(tilt), up * math.cos(tilt) - side * math.sin(tilt)
            w = (w0 + (w1 - w0) * s) * (1 - pinch * max(0.0, 1 - s / .22))
            for j in range(cols):
                x = j / across - .5
                self.v.append(pts[i] + side * x * w + up * (arch * w * (1 - (2 * x) ** 2)))
                own = unit(up + side * x * 1.1)
                self.n.append(unit(own * (1 - soft) + ns[i] * soft))
                self.w.append(bone if isinstance(bone, dict) else ({bone: 1.0} if isinstance(bone, str) else bone(pts[i], s)))
        u0, u1 = ((column + .02) / 16, (column + .98) / 16) if short else ((column + .01) / 8, (column + .99) / 8)
        if flip:
            u0, u1 = u1, u0
        top, bot = (500 / 2048, 4 / 2048) if short else (2046 / 2048, 516 / 2048)
        for i in range(n - 1):
            for j in range(across):
                a, b = base + i * cols + j, base + (i + 1) * cols + j
                va, vb = (top + (bot - top) * (v0 + (v1 - v0) * (i + q) / (n - 1)) for q in (0, 1))
                ua, ub = (u0 + (u1 - u0) * (j + q) / across for q in (0, 1))
                self.f.append([a, a + 1, b + 1, b])
                self.uv.append([(ua, va), (ub, va), (ub, vb), (ua, vb)])

    def underlay(self, inside, g, off=.0010, deep=.95, flow=None):
        """A close mat of hair lying on the scalp itself, so that no skin shines between the tufts. Its edge follows the hairline.
        flow(place): which way it is combed; from the crown outwards if not told. off: how far above the skin, or a function of (the way inside the hairline, place)."""
        E = inside(self.canon)
        flow = flow or (lambda c: vec(c[0], c[1] - 3.5, -4.0 + .6 * (12 - c[2])))
        for q in self.F:
            e = [float(E[k]) for k in q]
            m = int(np.argmax(e))
            if e[m] <= deep + .02 or sum(k > deep for k in e) < 2 and min(e) < deep - 1.5:
                continue
            u, v, r = (int(g.integers(3)) + g.uniform(.44, .56)) / 8, g.uniform(.80, .94), g.uniform(0, 7)
            d = flow(self.canon[q].mean(0))                              # turn the strands of the picture that way
            A = np.stack([self.co[q[0]] - self.co[q[2]], self.co[q[1]] - self.co[q[3]]], 1)
            k0, k1 = np.linalg.lstsq(A, unit(d), rcond=None)[0]
            r = -math.pi / 2 - math.atan2(k1, k0) + g.normal(0, .16)
            base = len(self.v)
            best = self.co[q[m]] + self.vn[q[m]] * (off(e[m], self.canon[q[m]]) if callable(off) else off)
            for k in range(4):
                p, t = self.co[q[k]] + self.vn[q[k]] * (off(e[k], self.canon[q[k]]) if callable(off) else off), min(1.0, max(0.0, (deep - e[k]) / max(1e-6, e[m] - e[k]))) * .98
                self.v.append(p + (best - p) * t)
                self.n.append(self.vn[q[k]])
                self.w.append({"DEF-spine.006": 1.0})
            self.f.append([base, base + 1, base + 2, base + 3])
            self.uv.append([(u + .012 * math.cos(r + math.pi / 2 * k), v + .022 * math.sin(r + math.pi / 2 * k)) for k in range(4)])

    def build(self, name, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in self.v], [], self.f)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for f in self.uv for p in f for c in p])
        me.normals_split_custom_set_from_vertices([tuple(n) for n in self.n])
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(mat)
        ob["both"] = int(self.both)
        mat.use_backface_culling = not self.both
        G = {}
        for i, d in enumerate(self.w):
            for b, x in d.items():
                G.setdefault(b, []).append((i, x))
        for b, l in G.items():
            g = ob.vertex_groups.new(name=b)
            for i, x in l:
                g.add([i], float(x), "REPLACE")
        return ob


def lid_edge(L, p, e, up):
    """The visible edge of the lid above or below p. (The open rim of the head mesh lies hidden behind it.)"""
    def skin(z):
        h = L.T.ray_cast(Vector((p[0], e[1] - .06, z)), Vector((0, 1, 0)), .06)
        return None if h[0] is None or h[0][1] > e[1] - .001 else np.array(h[0])

    # start in the opening, then close in on the first height that has skin in front of the eye
    mid = next((z for z in np.linspace(p[2] - (.0012 if up else -.0012), e[2] + (-.004 if up else .004), 14) if skin(z) is None), None)
    if mid is None:
        return p
    a, b = mid, mid + (.012 if up else -.012)
    for z in np.linspace(a, b, 25)[1:]:
        if skin(z) is not None:
            b = z
            break
        a = z
    for _ in range(10):
        m = (a + b) / 2
        a, b = (a, m) if skin(m) is not None else (m, b)
    q = skin(b)
    return p if q is None else q + vec(0, .0002, .0002 if up else -.0002)


def lashes(L, person, long=1.0, seed=4):
    """Upper and lower lashes along the rims of the lids."""
    g = np.random.default_rng(seed)
    count = {}
    for f in L.F:
        for a, b in zip(f, f[1:] + f[:1]):
            count[(min(a, b), max(a, b))] = count.get((min(a, b), max(a, b)), 0) + 1
    rim = {}
    for (a, b), n in count.items():
        c = L.canon[a]
        if n == 1 and abs(abs(c[0]) - 3.3) < 2.2 and abs(c[2] - .9) < 1.4 and c[1] < -9:
            rim.setdefault(a, []).append(b)
            rim.setdefault(b, []).append(a)
    for sd in (1, -1):
        ids = [i for i in rim if L.canon[i][0] * sd > 0]
        if not ids:
            continue
        c = L.canon[ids]
        inner, outer = ids[int(np.argmin(np.abs(c[:, 0])))], ids[int(np.argmax(np.abs(c[:, 0])))]
        ways = []
        for first in rim[inner][:2]:
            w, prev = [inner, first], inner
            while w[-1] != outer and len(w) < 200:
                nx_ = [i for i in rim[w[-1]] if i != prev]
                if not nx_:
                    break
                prev = w[-1]
                w.append(nx_[0])
            ways.append(w)
        ways.sort(key=lambda w: -np.mean([L.canon[i][2] for i in w]))
        e = person.eyes[0 if sd > 0 else 1][:3]
        for up, w, n in ((True, ways[0], 30), (False, ways[-1], 20)):
            Q = np.array([L.co[i] for i in w])
            s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
            s /= s[-1]
            for t in np.linspace(.10 if up else .22, .985, n):
                t = t + g.normal(0, .008)
                p = np.array([np.interp(t, s, Q[:, k]) for k in range(3)])
                p = lid_edge(L, p, e, up)
                out = unit(p - e)
                fan = vec(sd, 0, 0) * (.95 * (t - .42))
                ln = (.0052 + .0034 * math.sin(math.pi * min(1, t * .80 + .12))) * long * g.uniform(.85, 1.12) if up else .0045 * long * g.uniform(.7, 1.1)
                d = unit(vec(0, -1, 0) + fan + vec(0, 0, -.10 if up else -.75))
                bend = vec(0, 0, 1.0 if up else -.10)
                pts = [p + vec(0, .0004, 0) + d * ln * q + bend * ln * (.62 if up else .2) * q * q for q in (0, .36, .70, 1.0)]
                L.card(np.array(pts), np.array([unit(bend * .5 + out)] * 4), .0034, .0026, 11 + int(g.integers(5)), True, arch=0, soft=.6)


def brows(L, spec, n=30, long=1.0, seed=8, lift=.0006):
    """A thin layer of real brow hair over the painted one."""
    g = np.random.default_rng(seed)
    for sd in (1, -1):
        for t in np.linspace(.01, .97, n):
            for o in ((-.55, .05), (-.05, .45)) if t < .7 else ((-.25, .25),):
                if t < .16 and g.random() < .55:                         # thins out toward the nose
                    continue
                x, z, w, a = brow_line(float(t), spec)
                z += g.uniform(*o) * w
                a += g.normal(0, .10) - .3 * (z - brow_line(float(t), spec)[1])
                ln = .66 * (1 - .30 * t) * long * g.uniform(.85, 1.15)
                P = [L.front(sd * (x + ln * q * math.cos(a)), z + ln * q * math.sin(a)) for q in (0, .5, 1)]
                if any(q is None for q in P):
                    continue
                pts = np.array([p + nn * (.0002 + lift * h * g.uniform(.8, 1.2)) for (p, nn), h in zip(P, (0, 1.0, .75))])
                L.card(pts, np.array([nn for _, nn in P]), .0044, .0030, 7 + int(g.integers(4)), True, arch=.05, soft=.9, flip=g.random() < .5)


def hair_material(name, tex, both=False):
    """Shared by the preview and the finished model. Combed hair shows only its outside: the undersides of locks on the far side of the head
    would stand out as black flakes along its outline. both: draw either side (tufts that stand up)."""
    m = baked_material(name, tex, 0, True)
    m.use_backface_culling = not both
    next(n for n in m.node_tree.nodes if n.type == "MATH").inputs[1].default_value = .38      # thin strands survive a few steps away
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Specular IOR Level"].default_value = .16                    # hair is matt between its strands; full shine turns dark curls white
    return m


def hair_short(L, s, top=.060, side=.022, part=2.0, sweep=1.0, volume=.010, mess=.25, gap=.0082, back=None, seed=2, fringe=.6, curl=0.0, wide=.017, lift=.35, up=0.0, hug=.62, only=None):
    """Short to medium hair falling from a parting. part: cm from the middle; sweep: how far the top is combed over;
    fringe: 1 falls forward on the forehead, 0 is combed off it, -1 is swept right back; curl: waves in each lock."""
    g = np.random.default_rng(seed)
    inside = lambda c: hair_edge(c[:, 0], c[:, 1], c[:, 2], s)
    R = [q for q in L.roots(inside, gap, seed) if q[2][2] > .6 or q[2][1] > -4.2 or q[2][2] > s.get("sideburn", 1.2)]      # no loose tufts in front of the ears
    over_ear = lambda c: abs(c[0]) > 6.6 and -7.6 < c[1] < -2.8 and c[2] < 3.6      # only short ones there, or they are squashed on top of the ear
    R += [q for q in L.roots(inside, gap * .55, seed + 1) if abs(q[2][0] - part) < 1.1 and q[2][2] > 4]
    low_ = lambda c: c[1] > -5.8 and c[2] < 4.2                            # behind the ears and at the nape: many fine ones, no lone drops
    R = [q for q in R if not low_(q[2]) or float(inside(q[2][None])[0]) > .30]
    R += [q for q in L.roots(inside, gap * .50, seed + 4) if low_(q[2]) and .18 < float(inside(q[2][None])[0]) < 1.0]
    burn = lambda c: abs(c[0]) > 5.5 and c[1] <= -5.8 and c[2] < 4.4       # the sideburns: a soft fade of short fine hair
    R = [q for q in R if not burn(q[2]) or float(inside(q[2][None])[0]) > .55]
    R += [q for q in L.roots(inside, gap * .42, seed + 6) if burn(q[2]) and .08 < float(inside(q[2][None])[0]) < 1.3 and q[2][2] > s.get("sideburn", 1.2) - .4]
    if only:                                                             # e.g. just what shows below a cap
        R = [q for q in R if only(q[2])]
    R.sort(key=lambda r: r[2][2])
    back = side * 1.3 if back is None else back
    for p, n, c in R:
        x, y, z = c
        e = float(inside(c[None])[0])
        h = float(smooth(2.6, 6.4, z)) * float(smooth(5.5, .5, y))
        bk = float(smooth(-3.0, 1.0, y)) * (1 - h)
        ln = (side + (top - side) * h + (back - side) * bk) * g.uniform(.78, 1.18) * (.55 + .45 * min(1, e / 1.2))
        if over_ear(c):
            ln = min(ln, g.uniform(.009, .013))
        if burn(c):
            ln = min(ln, g.uniform(.0085, .0125) * (.75 + .25 * min(1, e)) + .012 * float(smooth(2.8, 4.4, c[2])))
        sd = 1.0 if x > part + g.normal(0, .5) else -1.0
        near = float(smooth(.75, .25, abs(x - part)))
        across = sd * sweep * (1 - .85 * near)                           # hair on the parting itself lies along it and hides the scalp
        dtop = vec(across, -fringe * (1.0 if y < -3 else .35) + (.25 if y > -3 else 0), -.10 + up)
        dside = vec(.04 * (1 if x > 0 else -1), .42 - .25 * max(0, fringe) * (y < -6), -1.0)
        dback = vec(.10 * g.normal(), .10, -1.0)
        d0 = dtop * h + dside * (1 - h) * (1 - bk) + dback * bk
        d0 = unit(unit(d0) + g.normal(0, mess, 3))
        start = unit(d0 + n * (lift + up) * (.4 + .6 * h))
        ph, fq, am = g.uniform(0, 7), g.uniform(5, 9), curl * g.uniform(.5, 1.2)
        sideways = unit(np.cross(d0, n))
        bend = lambda q, t, d0=d0, sw=sideways, ph=ph, fq=fq, am=am: d0 + sw * math.sin(t * fq + ph) * am + vec(0, 0, -.35 * t)
        thick = volume * (.30 + .70 * h) * g.uniform(.25, 1.15)
        keep = lambda t, k=thick: .0012 + k * math.sin(min(1, t * 1.25 + .05) * math.pi * .55)
        k = 5 if ln < .03 else 7
        pts, ns = L.grow(p, start, ln, k, keep, bend, fall=.18, stiff=.62, hug=hug)
        edge = e < .8
        col = int(g.choice((2, 3, 3, 4))) if edge else int(g.choice((1, 2, 2, 3, 3, 4)) if g.random() < .72 else g.choice((4, 5, 5)))      # sparser ones would break up into dashes from a step away
        w = wide * g.uniform(.75, 1.2) * (.42 if edge else 1) * (.8 + .2 * h)
        if burn(c):
            w, col = wide * g.uniform(.24, .40), int(g.choice((3, 4, 4, 5)))
        elif edge and low_(c):
            w, col = w * .62, int(g.choice((3, 4, 5)))
        L.card(pts, ns, w, w * (.32 if edge else .62), col, flip=g.random() < .5, soft=.70, tilt=g.normal(0, .16), pinch=.45 if edge else 0)
    log("hair: %d locks" % len(R))


def close_part(L, s, part, half=1.5, seed=77, ln=.026, wide=.0068, out=.55, deep=2.2):
    """Fine hairs combed back from the hairline where a parting starts, so that no bare notch is left there."""
    g = np.random.default_rng(seed)
    inside = lambda c: hair_edge(c[:, 0], c[:, 1], c[:, 2], s)
    n_ = 0
    for p, n, c in L.roots(inside, .0030, seed):
        e = float(inside(c[None])[0])
        if abs(c[0] - part) > half or c[1] > -4.0 or c[2] < 4 or e > deep:
            continue
        sd = float(np.clip((c[0] - part) / min(half * .5, 1.2), -1, 1))
        d = unit(vec(sd * out + g.normal(0, .10), .9, .25))
        q = ln * g.uniform(.75, 1.2)
        pts, ns = L.grow(p, unit(d + n * .10), q, 6, lambda t: .0011 + .0016 * math.sin(math.pi * min(1, t + .1)), lambda q_, t, d=d: d + vec(0, 0, -.2 * t), fall=.05, stiff=.6, hug=.8)
        w = wide * g.uniform(.75, 1.25)
        L.card(pts, ns, w * (.6 if e < .4 else 1), w * .5, int(g.choice((1, 2, 2, 3))), soft=.70, flip=g.random() < .5, tilt=g.normal(0, .12), v0=.02, pinch=.45 if e < .5 else 0)
        n_ += 1
    log("parting closed with %d fine locks" % n_)


def soft_front(L, s, ln=.022):
    """Fine short hairs combed back along the whole brow, so that the hairline is not a row of blunt ends."""
    close_part(L, s, 0, 5.4, seed=78, ln=ln, wide=.0042, out=0, deep=.55)


def scalp_spot(L, x, y, z):
    """The place on this head that sits at (x, y, z) cm on the average one, and the way out of it."""
    loc, n, i, d = L.Tc.find_nearest(Vector((x, y, z)))
    q = L.F[i]
    w = 1 / (np.linalg.norm(np.array([L.canon[k] for k in q]) - np.array(loc), axis=1) + 1e-6) ** 2
    return L.skin((w / w.sum()) @ L.co[q])


def hair_tied(L, s, to=(0, 9.5, 2.0), gap=.0078, volume=.0050, wide=.0165, seed=2, loose=.06, wisps=10, part=None, only=None, over=False):
    """Hair combed tight toward one place at the back of the head. to: that place in cm on the average head. part: cm, combed to both sides of it first."""
    g = np.random.default_rng(seed)
    inside = lambda c: hair_edge(c[:, 0], c[:, 1], c[:, 2], s)
    G, gn = scalp_spot(L, *to)
    G = G + gn * .010
    top_ = scalp_spot(L, 0, 4.5, 12.5)[0] + vec(0, .010, .012)
    mid = vec(0, float(G[1]) * .35 + float(L.co[:, 1].min()) * .35, float(scalp_spot(L, 0, 0, 14)[0][2]) - .095)
    R = [q for q in L.roots(inside, gap, seed) if only is None or only(q[2])]
    front_ = [q for q in L.roots(inside, gap * .62, seed + 3) if (only is None or only(q[2])) and (float(inside(q[2][None])[0]) < 1.3 or (part is not None and abs(q[2][0] - part) < 1.2 and q[2][2] > 5))]
    R += front_                                                          # thicker along the hairline and the parting
    R.sort(key=lambda q: -np.linalg.norm(q[0] - G))
    for p, n, c in R:
        e = float(inside(c[None])[0])
        a, b = unit(p - mid), unit(G - mid)
        ln = math.acos(max(-1, min(1, float(a @ b)))) * .5 * (np.linalg.norm(p - mid) + np.linalg.norm(G - mid)) * 1.04
        if ln < .012:
            continue
        side = 0.0 if part is None else float(smooth(5.0, 0, abs(c[0] - part))) * float(smooth(0, 5, c[2])) * float(smooth(3.5, -1.5, c[1])) * (1 if c[0] > part else -1)      # it closes again behind the crown
        aim = lambda q, t, sd=side: unit(G - q) + vec(sd * .9 * (1 - t) ** 2, 0, 0)
        if over:                                                         # a low tail: hair from the brow first goes back over the crown
            k_ = float(smooth(-1.0, -6.0, c[1])) * float(smooth(3.0, 6.0, c[2]))
            ln *= 1 + .12 * k_
            aim = lambda q, t, k_=k_: unit(G - q) * (1 - k_ * float(smooth(.62, .30, t))) + unit(top_ + vec(q[0] * .95, 0, 0) - q) * k_ * float(smooth(.62, .30, t)) * 1.4
        d0 = aim(p, 0) - n * float(aim(p, 0) @ n)
        d0 = unit(d0) + g.normal(0, loose, 3)
        th = volume * g.uniform(.25, 1.15)
        keep = lambda t, k=th: .0012 + k * math.sin(min(1, .1 + t * 1.1) * math.pi * .6)
        k = 5 if ln < .06 else 7 if ln < .13 else 9
        pts, ns = L.grow(p, d0, ln, k, keep, aim, fall=.0, stiff=.45, hug=.9, ears=True)
        if len(pts) < 3:
            continue
        if over:                                                         # the head curves between two steps: lift both ends clear of it
            lift = np.zeros(len(pts))
            for i in range(len(pts) - 1):
                m = (pts[i] + pts[i + 1]) / 2
                q, n_ = L.skin(m)
                lift[i:i + 2] = np.maximum(lift[i:i + 2], .0011 - float((m - q) @ n_))
            pts = pts + ns * np.clip(lift, 0, .004)[:, None]
        edge = e < .7
        w = wide * g.uniform(.8, 1.2) * (.72 if edge else 1)
        L.card(pts, ns, w, w * .75, int(g.choice((2, 3, 4, 5))) if edge else int(g.choice((0, 1, 1, 2, 2, 3))), flip=g.random() < .5, soft=.70, tilt=g.normal(0, .10),
               v0=max(0.0, .046 - .0035 / ln), v1=g.uniform(.72, .9), pinch=.75 if edge else .5 * abs(side))      # v0: on long locks the painted uneven start would leave a bare strip along the parting
    for _ in range(wisps):                                               # a few hairs that got away
        near = [q for q in front_ if abs(q[2][0]) > 4.5 and -2 < q[2][2] < 7.5 and q[2][1] < -1]
        if not near:
            break
        p, n, c = near[int(g.integers(len(near)))]
        x = c[0]
        back = g.uniform(-.25, .55)                                      # each its own way, so that they do not hang in a row
        pts, ns = L.grow(p, vec(.25 * np.sign(x), back - .2, -.6), g.uniform(.022, .055), 7, lambda t: .0016 + .005 * t, lambda q, t, x=x, back=back: vec(.12 * np.sign(x), back, -1), fall=.3, stiff=.6, hug=.3)
        if len(pts) > 2:                                                 # a thin lock that is solid across: single hairs are finer than a pixel and would break up into dashes
            L.card(pts, ns, g.uniform(.0011, .0019), .0005, int(g.integers(2)), soft=.8, v0=.10, v1=.55, tilt=g.normal(0, .3))
    log("tied hair: %d locks, gathered at %s" % (len(R), np.round(G, 3)))
    return G, gn


def hair_bun(L, G, n, r=.030, seed=4, flat=.72, bone="DEF-spine.006", col=(1, 2, 2, 3)):
    """A coiled bun: ribbons of hair wound round a ball."""
    g = np.random.default_rng(seed)
    n = unit(n)
    a = unit(np.cross(n, vec(1, 0, .01)))
    b = np.cross(n, a)
    c = G + n * r * flat * .55
    base, W, H = len(L.v), 18, 7                                          # a solid middle, so that nothing shines through between the ribbons
    for i in range(H + 1):
        for j in range(W + 1):
            f, t = rad(-88 + 176 * i / H), 2 * math.pi * j / W
            d = (a * math.cos(t) + b * math.sin(t)) * math.cos(f)
            L.v.append(c + (d + n * math.sin(f) * flat) * r * .90)
            L.n.append(unit(d + n * math.sin(f) / flat))
            L.w.append({bone: 1.0})
    for i in range(H):
        for j in range(W):
            q = base + i * (W + 1) + j
            L.f.append([q, q + 1, q + W + 2, q + W + 1])
            L.uv.append([((.42 + .16 * (i + y) / H) / 8, .80 + .14 * abs(((j + x) / W * 4) % 2 - 1)) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))])
    for layer, (rr, cols, many) in enumerate(((.90, (0, 0), 16), (1.0, col, 30), (1.06, (4, 5, 6), 9))):
        for i in range(many):
            t0, turn = g.uniform(0, 7), g.uniform(1.3, 2.3)
            f0, f1 = g.uniform(-25, 30), g.uniform(45, 86)
            P, N = [], []
            for q in np.linspace(0, 1, 8):
                f, t = rad(f0 + (f1 - f0) * q ** 1.4), t0 + turn * q
                d = (a * math.cos(t) + b * math.sin(t)) * math.cos(f) + n * math.sin(f) * flat
                P.append(c + d * r * rr * g.uniform(.985, 1.015))
                N.append(unit((a * math.cos(t) + b * math.sin(t)) * math.cos(f) + n * math.sin(f) / flat))
            L.card(P, N, r * .62, r * .42, int(g.choice(cols)), arch=.10, soft=.75, flip=g.random() < .5, bone=bone, tilt=g.normal(0, .12), v1=.85)

    for i in range(5):                                                    # the end tucked in over the middle closes the coil
        t0, w = i * 2.4 + g.uniform(0, .5), g.uniform(48, 60)
        P, N = [], []
        for q in np.linspace(-1, 1, 7):
            f, t = rad(90 - w * abs(q)), t0 + .55 * q + (math.pi if q > 0 else 0)
            h = a * math.cos(t) + b * math.sin(t)
            P.append(c + (h * math.cos(f) + n * math.sin(f) * flat) * r * (.955 + .012 * i))
            N.append(unit(h * math.cos(f) + n * math.sin(f) / flat))
        L.card(P, N, r * .60, r * .44, int(g.choice(col)), arch=.08, soft=.75, flip=i % 2 == 0, bone=bone, v1=.85)
    hair_wrap(L, G - n * .001, n, r * .56, seed + 1, bone, 5, .0034)       # joins the bun to the head


def hair_braid(L, path, r=.017, turns=5.5, seed=6, bone="DEF-spine.006", out=(0, 0, 1), tail=.05, col=(1, 2, 3), start=.75):
    """Three-strand plait along a path. -> (end point, direction) for the hair tie."""
    g = np.random.default_rng(seed)
    N = int(turns * 9)
    C = np.array(path_points([vec(*q) for q in path], N))
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    for k in range(3):
        P, S_, U_ = [], [], []
        for i in range(N):
            t = i / (N - 1)
            f = 2 * math.pi * (turns * t / 1.5 + k / 3)
            u = unit(vec(*out) - T[i] * float(vec(*out) @ T[i]))
            sd = np.cross(T[i], u)
            rr = r * (1 - .35 * t) * (start + (1 - start) * float(smooth(0, .08, t)))
            P.append(C[i] + sd * math.sin(f) * rr * .62 + u * math.sin(2 * f) * rr * .30)
            S_.append(sd)
            U_.append(u)
        P = np.array(P)
        D = np.gradient(P, axis=0)
        for q in range(5):                                               # round strand out of overlapping cards
            h = 2 * math.pi * q / 5
            ns = [unit(U_[i] * math.cos(h) + S_[i] * math.sin(h) - unit(D[i]) * float((U_[i] * math.cos(h) + S_[i] * math.sin(h)) @ unit(D[i]))) for i in range(N)]
            w = r * .92
            pts = [P[i] + ns[i] * w * (.42 - .10 * i / N) * (1 - .3 * i / N) for i in range(N)]
            L.card(pts, ns, w * 1.02, w * .66, int(g.choice(col)), arch=.16, soft=.45, bone=bone, flip=g.random() < .5, v1=.80)
    e, d = C[-1], T[-1]
    for _ in range(12):
        q = unit(d + g.normal(0, .16, 3))
        o = unit(np.cross(q, g.normal(0, 1, 3)))
        pts = [e + q * tail * t + d * tail * .1 * t + o * .0035 * math.sin(t * 2) for t in np.linspace(-.1, 1, 6)]
        L.card(pts, [o] * 6, .012, .009, int(g.choice((3, 4, 5, 6))), arch=.15, soft=.4, bone=bone)
    return e, d


def hair_wrap(L, c, d, r=.010, seed=5, bone="DEF-spine.006", rows=4, step=.0034):
    """A lock wound round the start of a tail or plait, where it leaves the head. c: where, d: the way the tail goes."""
    g = np.random.default_rng(seed)
    d = unit(vec(*d))
    a = unit(np.cross(d, vec(1, .1, .02)))
    b = np.cross(d, a)
    for i in range(rows * 3):
        t0, o = i * 2.2 + g.uniform(0, .4), (i // 3 - (rows - 1) / 2) * step
        ns = [a * math.cos(t0 + t) + b * math.sin(t0 + t) for t in np.linspace(0, 2.7, 9)]
        pts = [vec(*c) + d * (o + .0012 * math.sin(k * .7 + i)) + n * r * g.uniform(.98, 1.03) for k, n in enumerate(ns)]
        L.card(pts, ns, step * 2.4, step * 2.2, int(g.choice((1, 2, 3))), arch=.14, soft=.6, bone=bone, v0=.15, v1=.80)


def hair_crop(L, s, ln=.012, gap=.0062, seed=3, stand=.9, wide=.0085, curl=.6, top=1.5, only=None, deep=.95):
    """Very short or tightly curled hair standing close to the head. deep: how far inside the hairline (cm) the solid mat under it begins;
    less than .9 also fills the strip in front of it with fine short tufts, for heads without painted hair roots."""
    L.both = True
    g = np.random.default_rng(seed)
    inside = lambda c: hair_edge(c[:, 0], c[:, 1], c[:, 2], s)
    R = [q for q in L.roots(inside, gap, seed) if (q[2][2] > s.get("sideburn", 1.2) or q[2][1] > -4.2) and (only is None or only(q[2]))]
    fine = deep < .9
    for off in (.0010, .0006)[:1 + fine]:                                # two sheets where the scalp below is bare: no pinholes
        L.underlay(lambda c: np.where((c[:, 2] > s.get("sideburn", 1.2)) | (c[:, 1] > -4.2), inside(c), -1) if only is None else np.array([float(inside(q[None])[0]) if only(q) else -1 for q in c]), g, off=off, deep=deep)
    if fine:
        R += [q for q in L.roots(inside, gap * .55, seed + 7) if (q[2][2] > 1.6 or q[2][1] > -4.2) and (only is None or only(q[2])) and float(inside(q[2][None])[0]) < 1.1]
    for p, n, c in R:
        e = float(inside(c[None])[0])
        if e < .18 and c[1] < -3.0 and c[2] < 4.5:                       # no loose tufts round the ear
            continue
        h = float(smooth(0, 8, c[2]))
        w = wide * g.uniform(.8, 1.25) * (min(1, .45 + .5 * e) if fine else 1)
        q = ln * (1 + (top - 1) * h) * g.uniform(.7, 1.2) * min(1, .45 + .4 * e)
        d = unit(n * stand + vec(0, .25 if c[1] > -5 else -.25, -.45 * (1 - h)) + g.normal(0, curl * .6, 3))
        sd = unit(np.cross(d, n) + g.normal(0, .2, 3))
        pts = [p + d * q * t + sd * curl * q * .30 * math.sin(t * 4) - n * curl * q * .22 * t * t for t in (0, .5, 1)]
        L.card(pts, [n] * 3, w, w * .9, int(g.choice((0, 1, 2))) if e > .5 else int(g.choice((3, 4, 5))), True, arch=.12, soft=.85, flip=g.random() < .5, tilt=g.normal(0, .3))
    log("cropped hair: %d tufts" % len(R))


def beard_edge(c, s):
    """How far (cm) inside the beard a place on the average face is."""
    x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
    line = -4.7 + .72 * np.clip(x - 2.4, 0, 9) + s.get("beard_line", 0)
    chin = np.minimum(np.minimum(line - z, z + 12.6), np.minimum(-4.6 - y, np.where(x > 5.2, -np.interp(z, (-13, -9.5, -6.5), (5.6, 6.7, 8.1)) - y + 2.5 * np.clip((6.4 - x) / 1.2, 0, 1), 9)))      # its back edge slants from the ear down to the throat
    lip = 1 - np.hypot(x / 2.6, (z + 6.15) / 1.05)                       # mouth stays free
    chin = np.where(z > -8.1, np.minimum(chin, -lip * 1.6), chin)
    tash = np.minimum(np.minimum(z + 5.5 + .25 * x, -3.62 - .28 * x - z), 3.3 - x) * 2.0
    return np.maximum(chin, tash)


SIDES = lambda c: abs(c[0]) > 5.8 and c[1] < -6.4 and c[2] < 3.6              # no stray tufts in front of the ears


def coils(L, s, layers, seed, size=(.0042, .0068), wide=.0112):
    """Layer upon layer of small round curls, each further out. layers: (gap between them, nearest, furthest)."""
    L.both = True
    g = np.random.default_rng(seed)
    inside = lambda c: hair_edge(c[:, 0], c[:, 1], c[:, 2], s)
    for layer, (gap, lo, hi) in enumerate(layers):
        for p, n, c in L.roots(inside, gap, seed + 9 + layer):
            if SIDES(c):
                continue
            e = min(1.0, .30 + .45 * float(inside(c[None])[0]))
            r = g.uniform(lo, hi) * e * (.72 + .28 * float(smooth(0, 7, c[2])))
            o = p + unit(n + vec(0, .10, .15)) * r
            a = unit(np.cross(n, g.normal(0, 1, 3)))
            b = np.cross(n, a)
            k, t0 = g.uniform(*size), g.uniform(0, 7)
            pts = [o + (a * math.cos(t0 + t * 5.2) + b * math.sin(t0 + t * 5.2)) * k + n * (.0100 * t - .004) for t in np.linspace(0, 1, 5)]
            L.card(pts, [n] * 5, wide, wide * .82, int(g.choice((0, 0, 1, 1, 2, 2, 3))), True, arch=.2, soft=.80, flip=g.random() < .5, tilt=g.normal(0, .4))


def ringlets(L, s, layers, seed, size=(.0030, .0046), wide=.0036, turns=1.35, core=0.0):
    """A cloud of small springy curls: narrow bands wound into coils. layers: (gap between them, nearest, furthest). core: height of the dark mass inside."""
    L.both = True
    g = np.random.default_rng(seed)
    inside = lambda c: hair_edge(c[:, 0], c[:, 1], c[:, 2], s)
    clear = lambda c: np.where((np.abs(c[:, 0]) > 5.8) & (c[:, 1] < -6.4) & (c[:, 2] < 3.6), -1, inside(c))
    if core:
        for part in (.45, .75, 1):
            L.underlay(clear, g, off=lambda e, c, q=part: .0012 + core * q * float(smooth(.4, 2.8, e)) * (.72 + .28 * float(smooth(0, 7, c[2]))), deep=.55, flow=lambda c: g.normal(0, 1, 3))
    m = 0
    for layer, (gap, lo, hi) in enumerate(layers):
        for p, n, c in L.roots(clear, gap, seed + 9 + layer):
            e = min(1.0, .22 + .40 * float(inside(c[None])[0]))
            o = p + unit(n + vec(0, .10, .15)) * g.uniform(lo, hi) * e * (.72 + .28 * float(smooth(0, 7, c[2])))
            ax = unit(n * g.uniform(.2, 1.0) + g.normal(0, .55, 3))
            a = unit(np.cross(ax, g.normal(0, 1, 3)))
            b = np.cross(ax, a)
            k, t0, way, w = g.uniform(*size) * (.75 + .25 * e), g.uniform(0, 7), g.choice((-1, 1)), wide * g.uniform(.8, 1.2)
            q = [t0 + way * t * turns * 2 * math.pi for t in np.linspace(0, 1, int(turns * 5.2) + 1)]
            rad_ = [a * math.cos(t) + b * math.sin(t) for t in q]
            pts = [o + r * k + ax * w * 1.15 * turns * (i / (len(q) - 1) - .5) for i, r in enumerate(rad_)]
            L.card(pts, [unit(r * .75 + n * .65) for r in rad_], w, w * .7, int(g.choice((0, 0, 1, 1, 2))), True, arch=.10, soft=.55, flip=g.random() < .5, v0=.06, v1=.80)
            m += 1
    log("ringlets: %d" % m)


def hair_beard(L, s, ln=.035, gap=.0058, wide=.0110, seed=9, tash=1.0, lift=.55, mess=.16, only=None, mat=0):
    """Full beard and moustache. mat: layers of short close hair under the locks."""
    g = np.random.default_rng(seed)
    for k in range(mat):
        L.underlay(lambda c: np.where((c[:, 1] < -4.6) & ~((np.abs(c[:, 0]) < 2.3) & (c[:, 2] < -5.6) & (c[:, 2] > -7.6)), beard_edge(c, s), -1), g, off=.0008 + .0007 * k, deep=.55, flow=lambda c: vec(-.10 * np.sign(c[0]), -.10, -1) + g.normal(0, .25, 3))
    R = [q for q in L.roots(lambda c: beard_edge(c, s), gap, seed) if q[2][1] < -4.6 and q[1][1] < .75]
    soft = [q for q in L.roots(lambda c: beard_edge(c, s) + .45, gap * .62, seed + 5) if q[2][1] < -4.6 and q[1][1] < .75 and float(beard_edge(q[2][None], s)[0]) < .55]
    R = R + soft                                                         # the edge thins out into single hairs
    R += [q for q in L.roots(lambda c: beard_edge(c, s), gap * .70, seed + 11) if q[2][1] < -4.6 and q[2][2] > -6.0 and abs(q[2][0]) < 3.4]      # a dense moustache
    R.sort(key=lambda q: q[2][2])
    for p, n, c in R:
        x, y, z = c
        e = float(beard_edge(c[None], s)[0])
        up = z > -5.7 and abs(x) < 3.4
        q = (.020 * tash if up else ln * (.55 + .45 * float(smooth(-5.5, -9.5, z)) + .35 * float(smooth(3.5, 0, abs(x))) * float(smooth(-7.6, -9.2, z)))) * g.uniform(.75, 1.15) * min(1, max(.22, .40 + .5 * e))
        d = vec(.75 * np.sign(x) * min(1, abs(x) / .7), -.12, -.85) if up else vec(-.10 * np.sign(x) * min(1, abs(x) / 2), -.10, -1)
        d = unit(unit(d) + g.normal(0, mess, 3))
        th = (.0035 if up else .0075) * g.uniform(.3, 1.2)
        pts, ns = L.grow(p, unit(d + n * lift), q, 4 if up else 6, lambda t, k=th: .0010 + k * math.sin(min(1, t * 1.4) * math.pi / 2), lambda a, t, d=d: d, fall=.25, stiff=.5, hug=.30)
        w = wide * g.uniform(.75, 1.2) * (.7 if up else 1)
        L.card(pts, ns, w, w * .6, int(g.choice((6, 7, 7))) if e < .25 else int(g.choice((5, 6, 6, 7))) if e < .7 else int(g.choice((3, 4, 5, 6))) if up or e < 1.1 else int(g.choice((1, 2, 3, 4, 5))), soft=.72, flip=g.random() < .5, tilt=g.normal(0, .18))
    log("beard: %d locks" % len(R))


# ------------------------------------------------------- a body to dress up ---
def edges_of(F):
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]])
    return np.unique(np.sort(e, 1), axis=0)


def _section(V, E, o, T, F, R):
    """Cut a mesh with a plane: points across (toward R) and forward (toward F)."""
    d = (V - o) @ T
    a, b = d[E[:, 0]], d[E[:, 1]]
    m = (a * b) < 0
    k = (a[m] / (a[m] - b[m]))[:, None]
    p = V[E[m, 0]] * (1 - k) + V[E[m, 1]] * k - o
    return p @ R, p @ F


def _girth(x, y, sym):
    """Side, front, back and squareness of a cross-section, and its centre."""
    cx = 0.0 if sym else (x.max() + x.min()) / 2
    w = np.abs(x - cx).max()
    cy = (y.max() + y.min()) / 2
    f = max((y.max() - y.min()) / 2, .01)
    best = (9e9, 2.0)
    for n in np.arange(1.8, 3.0, .1):
        q = (np.abs((x - cx) / w) ** n + np.abs((y - cy) / f) ** n) ** (1 / n)
        best = min(best, (float(np.abs(np.median(q) - .985)), float(n)))
    return cx, cy, w, f, f, best[1]


def fit_surfaces(V, F, part, legs=(.085, .97), cut_arm=None, torso=(.90, 1.62), base=None):
    """Smooth limbs (torso, left leg, left arm) measured from any mesh, for everything that is worn on top.
    part: 0 torso, 1 arm, 2 leg for every point."""
    s = dict(base or {"k": 1.0})
    E = edges_of(np.asarray(F))
    X, Y, Z = vec(1, 0, 0), vec(0, -1, 0), vec(0, 0, 1)
    of = lambda ks, sd=0: E[np.isin(part[E[:, 0]], ks) & np.isin(part[E[:, 1]], ks) & ((V[E[:, 0], 0] > 0) if sd else True)]
    rows = []
    Et, Eh = of((0,)), of((0, 2))
    for z in (.90, .94, .98, 1.04, 1.11, 1.19, 1.29, 1.38, 1.44, 1.485, 1.52, 1.555, 1.59, 1.62):
        if not torso[0] <= z <= torso[1]:
            continue
        x, y = _section(V, Eh if z < 1.02 else Et, vec(0, 0, z), Z, Y, X)
        if len(x) > 8:
            cx, cy, w, f, b, n = _girth(x, y, True)
            rows.append((z, (0, -cy, z), w, f, b, n))
    s["torso"] = Limb(rows)
    rows = []
    El = of((2,), 1)
    for z in (.085, .12, .16, .21, .27, .33, .40, .46, .505, .56, .64, .72, .79, .85):
        if not legs[0] <= z <= legs[1]:
            continue
        x, y = _section(V, El, vec(0, 0, z), Z, Y, X)
        if len(x) > 6:
            cx, cy, w, f, b, n = _girth(x, y, False)
            rows.append((z, (cx, -cy, z), w, f, b, min(n, 2.4)))
    z, c, w, f, b, n = rows[-1]
    rows += [(.90, (c[0] + .003, c[1] - .002, .90), w * 1.01, f * 1.02, b * 1.03, n), (.97, (c[0] + .006, c[1] - .003, .97), w, f, b, n)]
    s["leg"] = Limb(rows)
    rows = []
    Ea = of((1,), 1)
    guide = Limb([(t, arm_c(t), .05, .05, .05, 2) for t in (-.06, 0, .10, .20, L_UP - .02, L_UP + .02, L_UP + .10, L_UP + .18, L_ARM + .03)])
    for t in (.09, .13, .18, L_UP - .035, L_UP, L_UP + .035, L_UP + .08, L_UP + .13, L_UP + .18, L_ARM - .02, L_ARM + .01):
        if cut_arm and t > cut_arm:
            continue
        q, T, Fr, R = guide.frame(t)
        x, y = _section(V, Ea, q[:3], T, Fr, R)
        ok = np.hypot(x, y) < .13
        if ok.sum() > 6:
            cx, cy, w, f, b, n = _girth(x[ok], y[ok], False)
            rows.append((t, tuple(q[:3] + R * cx + Fr * cy), w, f, b, 2.0))
    t, c, w, f, b, n = rows[0]
    off = vec(*c) - vec(*arm_c(t))
    rows = [(q, tuple(vec(*arm_c(q)) + off * k), w * m, f * m, b * m, n) for q, k, m in ((-.06, .1, 1.22), (0, .4, 1.20), (.045, .8, 1.10))] + rows
    s["arm"] = Limb(rows)
    return s


def wear_body(person, hands=1.0):
    """Take over this person's skeleton for the whole kit; -> (surfaces of the bare body, joint overrides for the rig)."""
    global FINGERS
    J = person.J
    wr = J["l-hand"]
    set_arm(J["l-shoulder"], J["l-elbow"], wr, J["l-finger-3-1"] - wr, float(np.linalg.norm(J["l-finger-3-1"] - wr)) / .097 * hands)
    FINGERS = [(n, [J["l-finger-%d-%d" % (i, k)] for k in (1, 2, 3, 4)]) for i, n in ((2, "f_index"), (3, "f_middle"), (4, "f_ring"), (5, "f_pinky"), (1, "thumb"))]
    arm = person.weight("DEF-upper_arm.L", "DEF-upper_arm.L.001", "DEF-forearm.L", "DEF-forearm.L.001", "DEF-upper_arm.R", "DEF-upper_arm.R.001", "DEF-forearm.R", "DEF-forearm.R.001") > .5
    leg = person.weight(*("DEF-%s.%s%s" % (b, s, k) for b in ("thigh", "shin") for s in "LR" for k in ("", ".001"))) > .5
    other = person.weight(*(n for n in person.bones if any(q in n for q in ("f_", "thumb", "palm", "hand", "foot", "toe")))) > .5
    person.part = np.where(arm, 1, np.where(leg, 2, np.where(other, 3, 0)))
    S = fit_surfaces(person.P, person.F, person.part)
    S["foot"], S["ank"] = foot_surfaces(.94, .96)
    person.S = S
    n0, hd, ank, kn, hip = J["neck"], J["head"], J["l-ankle"], J["l-knee"], J["l-upper-leg"]
    mid = lambda z: (0, float(S["torso"].C(z, 0)[1]), z)
    fit = {"spine": (mid(.97), mid(1.06)), "spine.001": (mid(1.06), mid(1.18)), "spine.002": (mid(1.18), mid(1.30)), "spine.003": (mid(1.30), tuple(n0)),
           "spine.004": (tuple(n0), tuple(n0 * .5 + hd * .5)), "spine.005": (tuple(n0 * .5 + hd * .5), tuple(hd)), "spine.006": (tuple(hd), (0, float(hd[1]), 1.85)),
           "pelvis_L": (mid(.97), (.10, -.03, 1.06)), "breast_L": ((.08, -.02, 1.36), (.08, -.14, 1.36)), "shoulder_L": (tuple(J["l-clavicle"]), tuple(J["l-shoulder"] * .92 + J["l-clavicle"] * .08)),
           "thigh_L": (tuple(hip), tuple(kn)), "shin_L": (tuple(kn), (.126, .013, .106)), "foot_L": ((.126, .013, .106), (.131, -.100, .034)),
           "toe_L": ((.131, -.100, .034), (.131, -.195, .034)), "heel_02_L": ((.085, .080, .0), (.170, .080, .0))}
    fit["heel.02.L"] = fit.pop("heel_02_L")
    return S, fit


FACE_BONES = {"DEF-eye.L": "DEF-spine.006", "DEF-eye.R": "DEF-spine.006", "DEF-jaw": "DEF-spine.006"}


def face_bones(person):
    """Extra bones so that eyes can look around and the mouth can talk."""
    EXTRA_BONES.update(FACE_BONES)
    out = []
    for s, e in zip("LR", person.eyes):
        out.append(("eye.%s" % s, "spine.006", tuple(e[:3]), tuple(e[:3] + vec(0, -.035, 0))))
    jaw = person.J["jaw"]
    mouth = person.J["mouth"]
    return out + [("jaw", "spine.006", tuple(jaw), tuple(mouth + vec(0, -.01, -.035)))]


def cut_mesh(ob, keep):
    """Keep only the faces for which keep(centres) is true."""
    me = ob.data
    c = np.empty(len(me.polygons) * 3)
    me.polygons.foreach_get("center", c)
    k = keep(c.reshape(-1, 3))
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f, q in zip(list(bm.faces), k) if not q], context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.update()


def level_rim(ob, planes, reach=.012):
    """Pull ragged cut edges onto clean planes: planes = [(point, direction)] with a radius to look in."""
    me = ob.data
    V = np.array([v.co for v in me.vertices])
    cnt = {}
    for p in me.polygons:
        q = list(p.vertices)
        for a, b in zip(q, q[1:] + q[:1]):
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
    rim = np.unique([i for k, n in cnt.items() if n == 1 for i in k])
    for cut in planes:
        if callable(cut):
            V[rim] = cut(V[rim])
            continue
        o, d, r = cut
        o, d = np.asarray(o, float), unit(d)
        s = (V[rim] - o) @ d
        m = (np.abs(s) < reach * 1.8) & (np.linalg.norm(V[rim] - o - s[:, None] * d, axis=1) < r)
        V[rim[m]] -= s[m, None] * d
    me.vertices.foreach_set("co", V.ravel())
    me.update()


def shell(person, S, mats, mat, ease, keep, voxel=.0150, calm=18, smooths=9, planes=(), tube=None):
    """A garment before folding: the body swollen by ease(part, run, points) metres, made even, and cut to shape.
    tube: rings of points for a skirt that hangs round both legs.
    keep(part, run, points): which of it is cloth. calm: how far the body's own detail is evened out first."""
    P, F = person.P, person.F
    E = edges_of(F)
    n = len(P)
    Q = P.copy()
    cnt = np.bincount(E.ravel(), minlength=n)[:, None] + 1e-9
    for _ in range(calm):
        m = np.stack([np.bincount(E[:, 0], Q[E[:, 1], c], n) + np.bincount(E[:, 1], Q[E[:, 0], c], n) for c in range(3)], 1) / cnt
        Q = Q * .4 + m * .6
    f = Q[F]
    nn = np.cross(f[:, 2] - f[:, 0], f[:, 3] - f[:, 1])
    N = np.zeros_like(P)
    for k in range(4):
        for c in range(3):
            N[:, c] += np.bincount(F[:, k], nn[:, c], n)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    if np.sum(N * (P - P.mean(0))) < 0:
        N = -N
    lc = limb_coords(S, P)
    sink = np.sum((P - Q) * N, 1)                                         # smoothing must never drop below the skin
    Q = Q + N * (np.maximum(sink, 0) + ease(lc[:, 3], lc[:, 2], P))[:, None]
    me = bpy.data.meshes.new("shell")
    Q, F = [tuple(v) for v in Q], F.tolist()
    if tube is not None:
        k, m, n_ = len(Q), len(tube[0]), len(tube)
        Q += [tuple(v) for ring in tube for v in ring]
        f = [[k + i * m + j, k + i * m + (j + 1) % m, k + (i + 1) * m + (j + 1) % m, k + (i + 1) * m + j] for i in range(n_ - 1) for j in range(m)]
        f += [[k + j for j in range(m)][::-1], [k + (n_ - 1) * m + j for j in range(m)]]
        q = [np.array(Q[i]) for i in f[0]]
        if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), q[0] - np.mean(tube[0], 0)) < 0:
            f = [x[::-1] for x in f]
        F += f
    me.from_pydata(Q, [], F)
    ob = bpy.data.objects.new("shell", me)
    bpy.context.scene.collection.objects.link(ob)
    me.uv_layers.new(name="UVMap")
    me.materials.append(mats[mat])
    select(ob)
    for kind, kw in (("REMESH", dict(mode="VOXEL", voxel_size=voxel)), ("SMOOTH", dict(factor=.5, iterations=smooths))):
        m = ob.modifiers.new(kind, kind)
        for k, v in kw.items():
            setattr(m, k, v)
        bpy.ops.object.modifier_apply(modifier=m.name)

    def ok(c):
        q = limb_coords(S, c)
        return keep(q[:, 3], q[:, 2], c)
    cut_mesh(ob, ok)
    if planes:
        level_rim(ob, planes)
    return ob


def shells_apart(ob):
    """Forget loose crumbs that a cut left behind."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    seen, best = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        st, isle = [v], []
        seen.add(v)
        while st:
            q = st.pop()
            isle.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen:
                    seen.add(w)
                    st.append(w)
        best.append(isle)
    big = max(len(i) for i in best)
    bmesh.ops.delete(bm, geom=[v for i in best if len(i) < big * .12 for v in i], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


# ---------------------------------------------------------------- garments ---
CUT = dict(TW=1.06, TZ=.86, TH=.76, LW=.56, LZ=.04, LH=.95, SW=.42, ST=-.06, SH=.66)      # paper pattern sizes: trunk, legs, sleeves


def fabric(C, weave=1.0, shine=0.0, quilt=0.0):
    """Woven cloth. C: base (two shades), band and trim colours, mark, ridge, valley, oil, dust, thread, soil 0-1."""
    def fn(N):
        H, cvx, cav, rim = N.sheet(0)
        trim, accent, decal, glow = N.sheet(1)
        fray_, thread, rubber, gone = N.sheet(2)
        rip, run, tone, stain = N.sheet(3)
        x = N.xyz()
        fade, n2 = N.step(.34, .70, N.noise(5.5, 6, .62)), N.noise(70, 4)
        ridge_, valley = N.step(.50, .58, N.geo.outputs["Pointiness"]), N.step(.50, .42, N.geo.outputs["Pointiness"])
        col = N.mix(fade, *C["base"])
        worn = N.step(.24, .42, N.noise(30, 6, .65))
        col = N.mix(N.mul(trim, .97), col, N.mix(fade, *C.get("trim", C["base"])))
        col = N.mix(N.mul(rubber, .97), col, N.mix(fade, *C.get("third", C["base"])))
        col = N.mix(N.mul(N.mul(accent, worn), .94), col, N.mix(n2, *C.get("band", C["base"])))
        col = N.mix(N.mul(N.mul(decal, N.step(.26, .44, N.noise(26, 6, .65))), .90), col, C.get("mark", (.6, .6, .57)))
        lift = N.split(col)
        up = three(N, *(N.math("MINIMUM", N.add(N.mul(q, C.get("lift", 1.55)), .012), 1.0) for q in lift))
        low_ = three(N, *(N.mul(q, .42) for q in lift))
        col = N.mix(N.mul(ridge_, .38), col, up)
        col = N.mix(N.mul(valley, .52), col, low_)
        col = N.mix(N.mul(N.mx(tone, 0.0), .35), col, low_)
        soil = C.get("soil", .5)
        blot = N.step(.50, .66, N.noise(7, 6, .62, dist=1.0))
        low = N.step(.62, .10, N.add(x[2], N.mul(N.sub(N.noise(13, 5), .5), .36)))
        wet = N.math("MULTIPLY", N.mx(N.mul(blot, .28), N.mx(N.mul(low, .60), N.mx(N.mul(stain, 1.3), N.mul(run, .8)))), soil, clamp=True)
        col = N.mix(N.mul(wet, .80), col, C.get("oil", (.030, .025, .020)))
        dust = N.mul(N.step(.50, .02, x[2]), N.step(.36, .62, N.noise(12, 5)))
        col = N.mix(N.mul(dust, .60 * soil), col, C.get("dust", (.110, .092, .074)))
        col = N.mix(N.mul(thread, .8), col, C.get("thread", (.28, .28, .27)))
        col = N.mix(N.mul(fray_, .45), col, low_)
        col = N.mix(N.mul(rip, .92), col, (.008, .007, .007))
        if C.get("ash"):                                                 # it has been falling on them all night: thick on what faces up, thin everywhere else
            high = N.xyz(N.geo.outputs["Normal"])[2]
            fall = N.step(.10, .95, N.add(high, N.mul(N.sub(N.noise(9, 6, .65), .5), 1.5)))
            thin = N.step(.52, .74, N.noise(16, 6, .68))
            ash_ = N.mul(N.mx(N.mul(fall, .78), N.mul(thin, .34)), C["ash"])
            col = N.mix(N.mul(ash_, N.lerp(n2, .75, 1.0)), col, C.get("ashcol", (.300, .285, .262)))
        sx = N.xyz(N.n("ShaderNodeUVMap", uv_map="Detail").outputs[0])
        tw = N.math("SINE", N.add(N.mul(sx[0], 4096 * .9), N.mul(sx[1], 2600)))
        r = N.add(N.lerp(N.mul(wet, N.step(.35, .60, n2)), .90 - shine, .50), N.mul(N.sub(n2, .5), .12))
        h = N.add(N.mul(H, .001), N.add(N.mul(tw, .00004 * weave), N.mul(N.noise(130, 4), .00040 * weave)))
        out = dict(color=col, rough=r, height=h, alpha=N.inv(gone), round=0)
        if C.get("glow"):
            out.update(emit=N.mix(glow, (0, 0, 0), C["glow"]), power=5.0)
        return out
    return fn


def seam(d, q, run, gap=.0040, twin=False, k=1.0):
    d.groove(q, .0008, .0011 * k, .6)
    d.stitch(np.abs(q - gap), run, pitch=.0052, r=.0005, pucker=.0011 * k)
    if twin:
        d.stitch(np.abs(q - gap - .0045), run, pitch=.0052, r=.0005)


def pocket(d, x, y, w, h, flap=True, pleat=False, button=True, name=None):
    """Patch pocket drawn and raised on cloth."""
    b = d.box(x, y, w, h, 0, .006)
    d.raise_(b, .0020, .0018)
    d.stitch(np.abs(b + .0035), d.x + d.y, pitch=.0052, r=.0005)
    if name:
        d.paint(name, b, 1.0)
    if pleat:
        d.groove(np.maximum(np.abs(np.abs(d.x - x) - w * .10), b + .004), .0010, .0014, .5)
    if flap:
        f = np.maximum(d.box(x, y + h * .36, w * 1.05, h * .36, 0, .003), -(d.y - (y + h * .20) + np.abs(d.x - x) * .22))
        d.raise_(f, .0022, .0014)
        d.stitch(np.abs(f + .0032), d.x + d.y, pitch=.0052, r=.0005)
        if button:
            d.bolt(x, y + h * .26, .0042)


def zip_(d, x, z, m=None):
    """Heavy zip down a front."""
    m = np.zeros_like(z) - 1 if m is None else m
    a = np.abs(d.x - x)
    d.sink(np.maximum(a - .0066, m), .0014, .0008)
    t = np.maximum(np.maximum(a - .0044, np.abs((z / .0042) % 1 - .5) * .0042 - .0012), m)
    d.raise_(t, .0016, .0006)
    d.paint("cut", t, .55)


def garment(person, S, mats, mat, name, arts, ease, keep, folds, tight=None, planes=(), voxel=.0150, grow=.12, follow=.80, bend=1.0, crisp=110, frames=22, limits=(-.008, .010), calm=18, inner=.010, C=CUT, tube=None, fine=None):
    """Cut, fold and lay the drawn pattern on a piece of clothing. arts: {"T": trunk, "L"/"R": legs, "AL"/"AR": sleeves}.
    folds(part, run, angle, points) -> designed folds in metres. -> (game mesh, detailed mesh)"""
    low = shell(person, S, mats, mat, ease, keep, voxel, calm, planes=planes, tube=tube)
    shells_apart(low)
    cans = {}
    size = {"T": (C["TW"], C["TH"]), "L": (C["LW"], C["LH"]), "R": (C["LW"], C["LH"]), "AL": (C["SW"], C["SH"]), "AR": (C["SW"], C["SH"])}
    if CANVASES.on:
        for key, art in arts.items():
            W, H = size[key]

            def go(d, art=art, key=key):
                d.flip = -1 if key in ("R", "AR") else 1
                d.z = d.y + H / 2 + (C["TZ"] if key == "T" else C["LZ"]) if key[0] != "A" else C["ST"] + (H / 2 - d.y)
                art(d)
            cans[key] = CANVASES.flat(W, H, go)
    def dress(ob, P):
        me = ob.data
        lid = np.empty(len(me.vertices), np.float32)
        me.attributes["l_id"].data.foreach_get("value", lid)
        Q = P.copy()
        Q[:, 0] = np.abs(Q[:, 0])

        def around(limb, X, t, t0, t1, n=160):
            fr = [limb.frame(t0 + (t1 - t0) * i / (n - 1)) for i in range(n)]
            k = np.clip(np.rint((t - t0) / (t1 - t0) * (n - 1)).astype(int), 0, n - 1)
            c_, F_, R_ = (np.array([f[m][:3] for f in fr])[k] for m in (0, 2, 3))
            return np.degrees(np.arctan2(np.sum((X - c_) * R_, 1), np.sum((X - c_) * F_, 1)))
        ta = np.clip(arm_run(Q)[0], C["ST"], C["ST"] + C["SH"])
        a0, a1 = S["arm"].ts[0], S["arm"].ts[-1]
        l0, l1 = S["leg"].ts[0], S["leg"].ts[-1]
        b0, b1 = S["torso"].ts[0], S["torso"].ts[-1]
        spot = np.stack([around(S["arm"], Q, np.clip(ta, a0, a1), a0, a1) - 90, ta, around(S["leg"], Q, np.clip(P[:, 2], l0, l1), l0, l1), P[:, 2], around(S["torso"], P, np.clip(P[:, 2], b0, b1), b0, b1), P[:, 2], P[:, 0]], 1).tolist()
        if "Detail" in me.uv_layers:
            me.uv_layers.remove(me.uv_layers["Detail"])
        uv, cid = [], []
        for f in me.polygons:
            v = [spot[i] for i in f.vertices]
            q_ = sorted(lid[i] for i in f.vertices)
            z = int(round(float(q_[len(q_) // 2])))
            left = sum(q[6] for q in v) > 0
            a = [(q[4], q[0], q[2])[z] for q in v]
            a = [(q + 180) % 360 - 180 for q in a]
            if max(a) - min(a) > 180:
                a = [q + 360 if q < 0 else q for q in a]
            key = ("T", "AL" if left else "AR", "L" if left else "R")[z]
            if key not in cans:
                cid.append(-1)
                uv += [0.0, 0.0] * len(v)
                continue
            W, H = size[key]
            cid.append(cans[key])
            for g, q in zip(a, v):
                y = (q[5] - C["TZ"], C["SH"] - (q[1] - C["ST"]), q[3] - C["LZ"])[z]
                uv += CANVASES.pixel(g / 360 * W + W / 2, y, W, H)
        me.uv_layers.new(name="Detail").data.foreach_set("uv", uv)
        me.uv_layers.active = me.uv_layers["UVMap"]
        me.attributes.new("cid", "INT", "FACE").data.foreach_set("value", cid)

    sculpt = lambda lc, P: folds(lc[:, 3], lc[:, 2], np.arctan2(lc[:, 1], lc[:, 0]), P)
    small = (lambda lc, P: fine(lc[:, 3], lc[:, 2], np.arctan2(lc[:, 1], lc[:, 0]), P)) if fine else None
    return undersuit(S, mats, voxel, (), mat, name, fine=small, grow=grow, folds=limits, slide=.008, follow=follow, frames=frames, bend=bend, inner=inner, crisp=crisp,
                     tight_at=(lambda t, z, P: tight(z, t, P)) if tight else None, dress=dress if CANVASES.on else None, sculpt=sculpt, base=low)


def pipe(x):
    """Rounded ridges with sharp valleys: how thick cloth piles up."""
    return np.abs(np.sin(x)) ** .7 - .55


def wrap_round(fn):
    """Folds that run on round a sleeve or a leg: near the back they fade into the ones that arrive from the other side, so nothing breaks off there."""
    def out(z, t, a, P, *args, **kw):
        z, t, a = np.asarray(z), np.asarray(t, float), np.asarray(a, float)
        f = np.array(fn(z, t, a, P, *args, **kw), float)
        w = .5 * smooth(2.1, math.pi, np.abs(a))
        m = w > 1e-4
        if m.any():
            f[m] = f[m] * (1 - w[m]) + w[m] * fn(z[m], t[m], a[m] - np.sign(a[m]) * 2 * math.pi, P[m], *args, **kw)
        return f
    return out


@wrap_round
def easy_folds(z, t, a, P, belt=1.045, knee=None, hem=.16, k=1.0, cuff=None, chest=1.0):
    """Natural creases for a shirt and trousers: over the belt, armpit, elbow, crotch, knee and boot top."""
    knee = .505 if knee is None else knee
    s = np.sign(P[:, 0])
    env = lambda c, w: np.exp(-((t - c) / w) ** 2)
    wob = .5 * np.sin(a * 2 + t * 21 + s) + .3 * np.sin(a * 5 - t * 33 + s * 2)
    arm = .0042 * pipe(math.pi * (t * 10 + a * .42 * s) + wob) * smooth(.02, .08, t) * smooth(L_UP - .02, L_UP - .10, t)
    arm = arm + .0062 * pipe(math.pi * (t - L_UP) / .021 + 1.2 * np.cos(a) + .7 * wob) * env(L_UP, .050) * (.55 + .45 * np.cos(a))
    arm = arm + .0046 * pipe(math.pi * (t * 12 - a * .5) + wob) * smooth(L_UP + .04, L_UP + .10, t)
    if cuff:
        arm = arm + .0050 * pipe(math.pi * (t - cuff) / .017 + 1.3 * np.sin(a * 2 + s)) * env(cuff - .03, .035)
    leg = .0054 * pipe(math.pi * (t - hem) / .036 + 1.5 * np.cos(a + .4 * s) + 1.3 * wob) * smooth(hem + .19, hem + .07, t) * smooth(hem - .01, hem + .03, t) * (.62 + .38 * np.sin(a * 1.5 + t * 26 + s))
    leg = leg + .0052 * pipe(math.pi * (t - knee) / .024 + 1.5 * np.cos(a) + .7 * wob) * env(knee, .050) * (.45 - .55 * np.cos(a))
    leg = leg + .0046 * pipe(math.pi * (t * 9 - np.abs(a) * .55) + wob) * smooth(.56, .62, t) * smooth(.93, .84, t)
    leg = leg + .0036 * pipe(a * 3.5 + wob * 1.5) * smooth(.58, .66, t) * smooth(.90, .80, t) + .0030 * pipe(math.pi * (t * 13 + a * .6) + wob) * smooth(.46, .40, t) * smooth(hem + .10, hem + .18, t)
    q = P[:, 2]
    side = np.abs(np.sin(a))
    body = .0050 * pipe(a * 6 + .8 * np.sin(q * 40) + .5 * np.sin(a * 3)) * smooth(belt + .13, belt + .05, q) * smooth(belt, belt + .02, q) + .0090 * np.exp(-((q - belt - .045) / .030) ** 2)
    body = body + .0040 * pipe(math.pi * (q * 12 + np.abs(a) * .9) + .6 * np.sin(a * 4 + 2)) * side ** 2 * smooth(belt + .08, belt + .13, q) * smooth(1.44, 1.36, q)
    body = body + .0036 * pipe(math.pi * (q * 15 - a * .8) + wob) * smooth(belt + .06, belt + .12, q) * smooth(1.34, 1.24, q) * np.clip(np.cos(a), 0, 1)
    body = body + chest * .0036 * pipe(math.pi * (q * 10 + a * 1.1) + 1.2 * np.sin(a * 3 + q * 14)) * smooth(1.24, 1.30, q) * smooth(1.47, 1.41, q)
    return k * np.where(z == 1, arm, np.where(z == 2, leg, body))


def lumps(X, seed=0):
    """Smooth random field, about -1 to 1, on many points at once."""
    g = np.random.default_rng(seed)
    G = g.normal(size=(256, 3))
    G /= np.linalg.norm(G, axis=1, keepdims=True)
    T = np.tile(g.permutation(256), 3)
    i = np.floor(X).astype(int)
    f = X - i
    w = f * f * f * (f * (f * 6 - 15) + 10)
    i = i & 255
    out = np.zeros(len(X))
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = T[T[T[i[:, 0] + a] + (i[:, 1] + b & 255)] + (i[:, 2] + c & 255)]
                k = np.where(a, w[:, 0], 1 - w[:, 0]) * np.where(b, w[:, 1], 1 - w[:, 1]) * np.where(c, w[:, 2], 1 - w[:, 2])
                out += k * np.sum(G[h] * (f - (a, b, c)), 1)
    return out * 1.6


def creases(u, v, w, seed=0, bend=.55, sharp=2.2):
    """Long soft folds with a crisp crest that wander, fork and die out: across them u, along them v. About -.4 to .6."""
    X = np.stack([u, v, w], 1)
    X = X + bend * np.stack([lumps(X * .6 + 7, seed + 1), lumps(X * .6 + 31, seed + 2), 0 * u], 1)
    n = np.abs(lumps(X, seed + 3))
    r_ = np.clip(1 - n * 2.1, 0, 1) ** sharp
    gate = smooth(-.25, .35, lumps(X * (.45, .8, .5) + 13, seed + 4))
    return r_ * gate * 1.05 - .40 * gate


def small_folds(z, t, a, P, belt=1.045, hem=.16, k=1.0, cuff=None, knee=.505):
    """The fine layer, front and back; the two meet softly along the side seams."""
    kw = dict(belt=belt, hem=hem, k=k, cuff=cuff, knee=knee)
    z, t, a = np.asarray(z), np.asarray(t, float), np.asarray(a, float)
    u = smooth(-.030, .030, P[:, 1])
    f = np.zeros(len(t))
    for m, w, fr in ((u < .999, 1 - u, 0.0), (u > .001, u, 9.0)):
        if m.any():
            f[m] += w[m] * _small_folds(z[m], t[m], a[m], P[m], fr, **kw)
    return f


@wrap_round
def _small_folds(z, t, a, P, fr=0.0, belt=1.045, hem=.16, k=1.0, cuff=None, knee=.505):
    """The fine, crisp layer over easy_folds: gathers at the belt, rays from armpit and crotch, crushed elbows and knees."""
    q, s = P[:, 2], np.sign(P[:, 0])
    fr = np.full(len(q), float(fr))
    ax = np.abs(P[:, 0])
    env = lambda c, w: np.exp(-((t - c) / w) ** 2)
    arc = a * .15
    b1 = creases(arc * 36, q * 8, fr, 3, .5) * smooth(belt + .20, belt + .04, q) * smooth(belt - .004, belt + .016, q) * .0062
    px, pz = ax - .165, q - 1.385                                         # armpit
    b2 = creases(np.arctan2(pz, -px) * 3.6, np.hypot(px, pz) * 9, s * 5 + fr, 11, .4) * np.exp(-(np.hypot(px, pz) / .135) ** 2) * smooth(.012, .05, np.hypot(px, pz)) * .0056
    b3 = creases((q + .75 * ax) * 19, (ax - .5 * q) * 6, s * 3 + fr, 19, .7) * smooth(belt + .05, belt + .14, q) * smooth(1.47, 1.38, q) * .0034
    body = (b1 + b2 + b3) * smooth(.022, .044, np.abs(q - belt))          # flat under the belt
    A = a * .045
    arm = creases(t * 40 + 1.1 * np.cos(a) * s, A * 14, s * 4 + 40, 23, .6) * env(L_UP, .055) * (.75 + .25 * np.cos(a)) * .0060
    arm = arm + creases((t * .8 + A * s) * 24, (t - A * s) * 7, s * 6 + 60, 29, .7) * (1 - .5 * env(L_UP, .06)) * .0036
    if cuff:
        arm = arm + creases(t * 52, A * 16, s * 4 + 80, 31, .6) * env(cuff - .022, .030) * .0040
    cx, cz = ax - .030, q - .905                                          # crotch
    B = a * .075
    leg = creases(np.arctan2(-cz, cx) * 4.2, np.hypot(cx, cz) * 8, s * 5 + fr + 100, 37, .4) * np.exp(-(np.hypot(cx, cz) / .17) ** 2) * smooth(.015, .06, np.hypot(cx, cz)) * .0066
    leg = leg + creases(t * 34 + 1.0 * np.cos(a), B * 12, s * 4 + 120, 41, .6) * env(knee - .010, .065) * (.62 - .38 * np.cos(a)) * .0062
    leg = leg + creases(t * 30 + .8 * np.sin(a + s), B * 10, s * 4 + 140, 43, .7) * smooth(hem + .20, hem + .04, t) * smooth(hem - .012, hem + .012, t) * .0066
    leg = leg + creases((t * .5 + B * s) * 20, (t - B * s) * 5, s * 6 + 160, 47, .7) * .0032
    return k * np.where(z == 1, arm, np.where(z == 2, leg, body))
