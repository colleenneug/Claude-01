# ============================================================================
#  SHIPYARD - hulls, wings, engines, canopies and landing gear
#  Ships are modelled about two metres long, the size the paint and panel work
#  is made for, and grow to their real size at the very end.
# ============================================================================
BACK = -MUZZLE


class Hull(Limb):
    """Body along the direction of flight. stations: (f, x, z, half width, up, down, squareness), tail first.
    t = f (grows toward the nose); u = degrees round: 0 = top, 90 = outer side, 180 = belly."""

    def __init__(self, stations):
        Limb.__init__(self, [(f, at(x, f, z), a, b, c, n) for f, x, z, a, b, c, n in stations], front=tuple(Z_))
        self.span = stations[0][0], stations[-1][0]

    def frame(self, t):
        q = hermite(self.ts, self.v, t)
        return q, MUZZLE, Z_, X_


class Wing:
    """Wing, fin or blade. stations: (t, (x, f, z) of the leading edge, chord, thickness), root first.
    t = station number, u = -1 .. 1 round the section: 0 leading edge, 1 trailing edge above, -1 below."""

    def __init__(self, stations, drop=0.0):
        self.ts = [s[0] for s in stations]
        self.v = [list(at(*s[1])) + [s[2], s[3]] for s in stations]
        self.drop = drop                                                    # how far the trailing edge hangs, as a slope

    def _at(self, t):
        q = hermite(self.ts, self.v, min(max(t, self.ts[0]), self.ts[-1]))
        e = 1e-3 * (self.ts[-1] - self.ts[0])
        lo, hi = max(t - e, self.ts[0]), min(t + e, self.ts[-1])
        s = hermite(self.ts, self.v, hi)[:3] - hermite(self.ts, self.v, lo)[:3]
        s = s - BACK * float(s @ BACK)
        up = np.cross(unit(s), BACK)
        return q[:3], q[3], q[4], up

    def P(self, t, u):
        p, c, th, up = self._at(t)
        k = abs(u)
        q = k * k
        y = 5 * th * (.2969 * k - .1260 * q - .3516 * q * q + .2843 * q ** 3 - .1015 * q ** 4)
        return p + BACK * c * q + up * (math.copysign(y, u) - self.drop * c * q)

    def C(self, t, u):
        p, c, th, up = self._at(t)
        q = min(1.0, u * u * .9 + .06)
        return p + BACK * c * q - up * self.drop * c * q

    def N(self, t, u):
        return _normal(self, t, min(max(u, -.996), .996), 2e-3 * (self.ts[-1] - self.ts[0]), 3e-3)


def solid(M, s, t0, t1, n, mat, bone, seg=28, u=(0, 360), off=0.0, mirror=False, shape=None, ends=(True, True)):
    """Plain body under the plating. shape(point, t): last word on where each corner goes."""
    R = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        r = [s.P(t, u[0] + (u[1] - u[0]) * j / seg) + (s.N(t, u[0] + (u[1] - u[0]) * j / seg) * off if off else 0) for j in range(seg)]
        R.append([shape(p, t) for p in r] if shape else r)
    grid_tube(M, R, mat, bone, ends, mirror=mirror)


# ------------------------------------------------------------------ plating ---
def cut_up(d, size, wild=.30):
    """Panel lines: split the plate into smaller and smaller rectangles, never quite evenly."""
    g = d.rng.uniform
    P = d.poly
    todo, out = [(P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max())], []
    while todo:
        x0, x1, y0, y1 = todo.pop()
        w, h = x1 - x0, y1 - y0
        if max(w, h) < size * g(.9, 1.5) or min(w, h) < size * .22:
            out.append((x0, x1, y0, y1))
            continue
        k = g(.5 - wild * .6, .5 + wild * .6)
        if w * g(.8, 1.25) > h:
            todo += [(x0, x0 + w * k, y0, y1), (x0 + w * k, x1, y0, y1)]
        else:
            todo += [(x0, x1, y0, y0 + h * k), (x0, x1, y0 + h * k, y1)]
    return out


NOTES = ("RESCUE", "NO STEP", "LOX", "GND", "VENT", "28V DC", "LIFT", "COOLANT", "H2O", "CAUTION", "HOIST", "FUEL")


def plating(size=.120, line=.0009, edge=.0016, tone=.50, hatch=.20, vent=.08, rivets=.45, trim=0.0, wear=0, soot=(), stripe=(), words=(), extra=None, notes=.12, lift=.0005):
    """Skin of a ship: panels of slightly different shade, riveted seams, hatches, vents and small print.
    stripe: [(kind of paint, 'x' or 'y', centre, width)], in fractions of the plate; words: [(text, x, y, height, turn[, paint])]."""
    def art(d):
        g = d.rng.uniform
        W, H = d.w / 2, d.t / 2
        shade, seam = np.zeros_like(d.x), np.full_like(d.x, 9.0)
        cells = cut_up(d, size) if size else []
        for x0, x1, y0, y1 in cells:
            sd = d.box((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
            shade[sd < 0] = .5 + tone * g(-.5, .5)
            seam = np.minimum(seam, np.abs(sd))
            d.h += (lift * g(-1, 1) * (sd < 0)).astype(np.float32)
        d.m["tone"] = shade.astype(np.float32) if cells else np.full_like(d.x, .5 + tone * g(-.4, .4))
        for kind, ax, c, w in stripe:
            q = (d.x - c * W * d.side, w * W) if ax == "x" else (d.y - c * H, w * H)
            d.paint(kind, np.abs(q[0]) - q[1] / 2, 1.0, .0010)
        if cells:
            d.groove(np.where(d.rim > .004, seam, 9), line, .0008, .85)
        if edge:
            d.groove(np.abs(d.rim - edge * 2.2), line * .8, .0006, .7)
        if trim:
            d.raise_(d.rim - trim, .0005)
            d.paint("trim", d.rim - trim)
        for x0, x1, y0, y1 in cells:
            cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
            i, j = min(max(int(np.searchsorted(d.y[:, 0], cy)), 0), d.x.shape[0] - 1), min(max(int(np.searchsorted(d.x[min(max(int(np.searchsorted(d.y[:, 0], cy)), 0), d.x.shape[0] - 1)], cx)), 0), d.x.shape[1] - 1)
            room = float(d.rim[i, j])                                        # how far the middle of this panel is from the plate's edge
            if room < min(w, h) * .45 or min(w, h) < .016:
                continue
            r = g(0, 1)
            if g(0, 1) < rivets:
                q = d.box(cx, cy, w, h)
                a = np.minimum(np.abs(((d.x - x0) / .0085) % 1 - .5) * .0085 + np.where(np.abs(np.abs(d.y - cy) - h / 2 + .0036) < .0012, 0, 1) + np.abs(np.abs(d.y - cy) - h / 2 + .0036),
                               np.abs(((d.y - y0) / .0085) % 1 - .5) * .0085 + np.where(np.abs(np.abs(d.x - cx) - w / 2 + .0036) < .0012, 0, 1) + np.abs(np.abs(d.x - cx) - w / 2 + .0036))
                d.raise_(np.maximum(a - .0010, q), .0004, .0006)
            if r < hatch and min(w, h) > .030:
                a, b = min(w * .62, .090), min(h * .62, .060)
                q = d.box(cx, cy, a, b, 0, .006)
                d.sink(q, .0005, .0008)
                d.groove(np.abs(q), line, .0009)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        d.bolt(cx + sx * (a / 2 - .0055), cy + sy * (b / 2 - .0055), .0017)
                d.sink(d.box(cx, cy, min(a, b) * .34, min(a, b) * .16, 0, .0015), .0016, .0010)
                d.paint("cut", d.box(cx, cy, min(a, b) * .30, min(a, b) * .10, 0, .0010), .8)
            elif r < hatch + vent and min(w, h) > .026:
                d.vents(cx, cy, min(w * .55, .050), min(h * .55, .036), 5, 0)
            elif r < hatch + vent + notes and w > .030:
                t = NOTES[int(g(0, len(NOTES)))]
                k = min(.0060, w / (len(t) + 1))
                d.text(t, cx, cy, k, 0 if w > h else 90, "decal")
        for q in words:
            d.text(q[0], q[1] * W * d.side, q[2] * H, q[3], q[4] * d.side, q[5] if len(q) > 5 else "decal", q[6] if len(q) > 6 else .17)
        if extra:
            extra(d)
        for x, y, r in soot:
            d.scorch(x * W * d.side, y * H, r, .8, 0)
        if wear:
            d.runs([(g(-W, W), g(-H, H)) for _ in range(int(3 * wear + d.w * d.t * 60 * wear))])
            d.scuffs(int(1 + 2 * wear))
            d.scrapes(int(round(d.w * d.t * 60 * wear)), (.008, .040), (.0003, .0009))
    return art


# ------------------------------------------------------------------ engines ---
def flame(d):
    """Looking up the pipe: a white-hot middle, a ring of injectors, a cooler rim."""
    r, a = np.hypot(d.x, d.y) / (d.w / 2), np.arctan2(d.y, d.x)
    g = np.exp(-(r / .52) ** 2) * .95 + .22
    g = g * (.86 + .14 * np.sin(a * 24)) + .5 * np.exp(-((r - .74) / .05) ** 2) * (np.cos(a * 18) > .1)
    for k in (.40, .60, .86):
        g = g * (1 - .75 * np.exp(-((r - k) / .016) ** 2))
    d.m["glow"] = np.clip(g, 0, 1).astype(np.float32)
    d.m["cut"] = np.clip(1.15 - 1.8 * g, 0, .9).astype(np.float32)


def engine(M, S, c, r, L, bone, petals=16, mirror=True, sq=1.0, ax=None, tight=.90, paint=None, plain=False):
    """Exhaust: collar, a ring of petals, ribbed throat, flame plate and plug. c = where the petals start; sq: height against width."""
    ax = BACK if ax is None else unit(ax)
    g, dk, br, li = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light")
    kw = dict(mirror=mirror, scale=(sq, 1.0))
    up = unit(Z_ - ax * float(Z_ @ ax))
    side = np.cross(ax, up)
    q_ = .68 if plain else 1.0                                                # plain: fewer polygons, for ships with many engines
    T = lambda prof, m, seg=44, **k: lathe(M, [(p * r, h * L) for p, h in prof], c, ax, m, bone, int(seg * q_), **{**kw, **k})
    T([(.90, -.22), (1.02, -.20), (1.06, -.12), (1.06, .02), (1.03, .06), (.98, .08)], paint or g, caps=(False, False))
    T([(1.055, -.09), (1.085, -.08), (1.085, -.04), (1.055, -.03)], br, caps=(False, False))
    T([(.95, .98), (.93, .96), (.90, .50), (.86, .20), (.84, .02)], dk, caps=(False, False))
    for k in ((.22, .46, .70) if plain else (.18, .32, .46, .60, .74, .88)):
        T([(.858 + .055 * k, k), (.836 + .055 * k, k + .012), (.836 + .055 * k, k + .034), (.858 + .055 * k, k + .046)], g, 36, caps=(False, False), wear=False)
    T([(.845, .06), (.820, .075), (.845, .09)], li, caps=(False, False), wear=False)
    w = 2 * math.pi * r / petals
    for i in range(petals):
        a = 2 * math.pi * i / petals
        e = up * math.cos(a) * sq + side * math.sin(a)
        n = unit(up * math.cos(a) / sq + side * math.sin(a))
        t = np.cross(ax, n)
        lean = unit(ax - n * (1 - tight) * r / L)
        m = np.cross(t, lean)
        m = m if m @ n > 0 else -m
        o = c + e * r * .985 + ax * L * .06
        box(M, (o + lean * L * .46, t, lean, m), (w * .93, L * .94, r * .062), g if i % 2 else dk, bone, .0022, 1 if plain else 2, mirror=mirror, taper=(.90, 1))
        box(M, (o + lean * L * .36 + m * r * .036, t, lean, m), (w * .34, L * .56, r * .030), g, bone, .0014, 1, mirror=mirror)
        if not plain:
            lathe(M, [(r * .030, 0), (r * .030, r * .016), (r * .016, r * .024), (.0002, r * .024)], o + lean * L * .05 + m * r * .035, m, br, bone, 8, mirror)
    disc(M, S, c + ax * L * .03, ax, r * .85, "dark", flame, bone, th=.0004, mirror=mirror)
    T([(.30, .02), (.31, .10), (.27, .26), (.17, .44), (.05, .56), (.0006, .58)], br, 26, caps=(False, False))
    T([(.312, .10), (.322, .115), (.312, .13)], li, 26, caps=(False, False), wear=False)
    for i in range(8):
        a = math.pi * (i + .5) / 4
        e = up * math.cos(a) * sq + side * math.sin(a)
        box(M, (c + e * r * .57 + ax * L * .10, np.cross(ax, unit(e)), unit(e), ax), (r * .030, r * .56, L * .10), dk, bone, .0010, 1, mirror=mirror)


def fan(M, S, c, r, bone, blades=22, mirror=True, sq=1.0, ax=None, lit=True):
    """Intake face: a spinner and swept blades in the dark, a thin ring of light round them."""
    ax = MUZZLE if ax is None else unit(ax)
    up = unit(Z_ - ax * float(Z_ @ ax))
    side = np.cross(ax, up)
    lathe(M, [(r, -.004), (.0004, -.004)], c, ax, S.mat("dark"), bone, 30, mirror, (sq, 1.0), caps=(False, False))
    for i in range(blades):
        a = 2 * math.pi * i / blades
        e, t = up * math.cos(a) * sq + side * math.sin(a), -up * math.sin(a) * sq + side * math.cos(a)
        box(M, (c + e * r * .62, unit(t + ax * .7), unit(e), unit(ax - t * .7)), (r * .15, r * .72, r * .020), S.mat("gun"), bone, .0006, 1, mirror=mirror)
    lathe(M, [(r * .30, 0), (r * .27, r * .13), (r * .15, r * .26), (.0004, r * .31)], c, ax, S.mat("steel"), bone, 24, mirror, (sq, 1.0), caps=(False, False))
    if lit:
        lathe(M, [(r * .985, .004), (r * .955, .006), (r * .985, .008)], c, ax, S.mat("light"), bone, 36, mirror, (sq, 1.0), wear=False, caps=(False, False))


# ------------------------------------------------------------------ cockpit ---
class Bubble:
    """Canopy: half an egg. t = -1 (tail) .. 1 (nose), u = degrees from the top."""

    def __init__(self, c, back, fore, w, h, flat=2.2):
        self.c, self.b, self.f, self.w, self.h, self.n = np.asarray(c, float), back, fore, w, h, flat

    def P(self, t, u, k=0.0):
        t = min(max(t, -1.0), 1.0)
        s = max(0.0, 1 - abs(t) ** self.n) ** (1 / self.n)
        a = rad(u)
        return self.c + MUZZLE * t * (self.f if t > 0 else self.b) + X_ * math.sin(a) * (self.w * s + k) + Z_ * math.cos(a) * (self.h * s + k)

    def C(self, t, u):
        return self.c + MUZZLE * t * .8 * (self.f if t > 0 else self.b)

    def N(self, t, u):
        return _normal(self, min(max(t, -.985), .985), u, 4e-3, .5)


def glass_skin(grids, tint, name="CanopyGlass"):
    """Smooth see-through skins with their own clear material. grids: [(rows of points, bone)]."""
    V, F, G = [], [], []
    for rows, bone in grids:
        k, m = len(V), len(rows[0])
        V += [tuple(p) for r in rows for p in r]
        G += [bone] * (len(rows) * m)
        F += [[k + i * m + j, k + i * m + j + 1, k + (i + 1) * m + j + 1, k + (i + 1) * m + j] for i in range(len(rows) - 1) for j in range(m - 1)]
    if inside_out(V, F):
        F = [f[::-1] for f in F]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.uv_layers.new(name="UVMap")
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tint[0], 1)
    b.inputs["Roughness"].default_value = tint[2] if len(tint) > 2 else .04
    b.inputs["Alpha"].default_value = tint[1]
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    me.materials.append(m)
    for n in sorted(set(G)):
        g = ob.vertex_groups.new(name=n)
        g.add([i for i, q in enumerate(G) if q == n], 1.0, "REPLACE")
    return ob


def canopy(M, S, B, bone, bows=(-.45, .30), base=88, frame="gun", r=.0045, spine=False, n=22, seg=16):
    """Frame of a bubble canopy; returns the rows of points for its glass."""
    rim = [B.P(-1 + 2 * i / 40, base) for i in range(41)]
    tube(M, rim, r * 1.25, S.mat(frame), bone, 8, 60, mirror=True)
    for t in bows:
        tube(M, [B.P(t, -base + 2 * base * i / 24, .0008) for i in range(25)], r, S.mat(frame), bone, 8, 40)
    if spine:
        tube(M, [B.P(-.97 + 1.94 * i / 30, 0, .0006) for i in range(31)], r * .7, S.mat(frame), bone, 8, 44)
    ts = [-math.cos(math.pi * i / n) for i in range(n + 1)]
    return [[B.P(t * .9995, -base + 2 * base * j / seg) for j in range(seg + 1)] for t in ts]


def screens(d):
    """Lit instruments."""
    d.paint("cut", -np.ones_like(d.x), 1.0)
    g = d.rng.uniform
    W, H = d.w, d.t
    for k, x in enumerate((-.33, 0, .33)):
        q = d.box(x * W, .04 * H, .29 * W, .74 * H, 0, .0012)
        d.paint("glow", np.abs(q + .0008) - .0004, .8)
        if k == 1:
            d.paint("glow", np.abs(np.hypot(d.x, d.y - .04 * H) - .24 * H) - .0004, 1.0)
            d.paint("glow", np.abs(np.hypot(d.x, d.y - .04 * H) - .12 * H) - .0003, .7)
        else:
            for i in range(6):
                d.paint("glow", d.box(x * W - .02 * W, (.30 - .115 * i) * H, .18 * W * g(.4, 1), .035 * H), g(.4, 1))


def cockpit(M, S, c, k, bone, seats=1, gap=.13):
    """Seat, headrest, harness, stick, side consoles and a lit dashboard. c = floor under the seat, k = size."""
    g, dk, br, li, ru, le = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light"), S.mat("rubber"), S.mat("leather")
    p = lambda x, f, z: c + X_ * x * k + MUZZLE * f * k + Z_ * z * k
    B = lambda q, sz, m, bev=.03, seg=2, tilt=0.0, **kw: box(M, (p(*q), X_, unit(MUZZLE * math.cos(rad(tilt)) + Z_ * math.sin(rad(tilt))), unit(Z_ * math.cos(rad(tilt)) - MUZZLE * math.sin(rad(tilt)))), tuple(s * k for s in sz), m, bone, bev * k, seg, **kw)
    for s in range(seats):
        o = -s * gap / k
        B((0, o, .30), (.52, .50, .14), le, .05, 3, 8)
        B((0, -.30 + o, .66), (.50, .13, .78), le, .05, 3, 14)
        B((0, -.37 + o, .66), (.60, .08, .86), dk, .04, 2, 14)
        B((0, -.42 + o, 1.12), (.28, .12, .22), le, .05, 3, 14)
        for x in (-.12, .12):
            tube(M, [p(x, -.44 + o, 1.04), p(x * 1.1, -.24 + o, .92), p(x * .9, -.17 + o, .62), p(x * .4, -.05 + o, .40)], .018 * k, S.mat("rubber"), bone, 6, 14)
        for x in (-1, 1):
            B((x * .30, .02 + o, .44), (.08, .50, .06), g, .02, 2)
    B((0, .62, .60), (.96, .12, .46), g, .04, 2, 0)
    face(M, S, p(0, .555, .68), -X_, unit(Z_ - BACK * -.25), .84 * k, .34 * k, "dark", screens, .02 * k, off=0, bone=bone, bev=.0010, step=.02, lip=.002)
    for x in (-1, 1):
        B((x * .43, .05, .40), (.16, 1.1, .12), g, .03, 2)
        for i in range(5):
            B((x * .43, .40 - i * .13, .47), (.09, .06, .03), li if i % 2 == 0 else br, .008, 1)
    tube(M, [p(0, .30, .16), p(0, .30, .36), p(0, .25, .46)], .026 * k, dk, bone, 8, 10)
    lathe(M, [(.030 * k, 0), (.040 * k, .03 * k), (.036 * k, .12 * k), (.020 * k, .15 * k)], p(0, .25, .44), Z_, ru, bone, 10)


# ---------------------------------------------------------- fittings outside ---
def lamp(M, S, p, n, r, bone, mat="light", mirror=False):
    """Running light under a small dome."""
    lathe(M, [(r * 1.5, -r * .3), (r * 1.5, r * .25), (r * 1.2, r * .45), (r * 1.0, r * .45)], p, n, S.mat("gun"), bone, 14, mirror, caps=(False, False))
    lathe(M, [(r, r * .3), (r * .85, r * .85), (r * .45, r * 1.2), (.0002, r * 1.3)], p, n, mat, bone, 14, mirror, wear=False, caps=(False, False))


def thruster(M, S, p, n, t, k, bone, mirror=True):
    """Block of small steering jets on the skin."""
    b = np.cross(n, t)
    box(M, (p + n * k * .10, t, b, n), (k * 1.5, k * 1.0, k * .45), S.mat("gun"), bone, k * .09, 2, mirror=mirror)
    for i in (-1, 1):
        for ax in (n, t * i):
            o = p + t * i * k * .40 + n * k * .20 if ax is n else p + t * i * k * .62 + n * k * .16
            lathe(M, [(k * .10, 0), (k * .19, k * .28), (k * .16, k * .28), (k * .08, k * .06), (.0002, k * .06)], o, ax, S.mat("dark"), bone, 12, mirror, caps=(False, False))


def aerial(M, S, p, d, L, bone, mirror=False):
    d = unit(d)
    lathe(M, [(L * .045, 0), (L * .050, L * .03), (L * .030, L * .09), (L * .014, L * .12), (L * .011, L * .80), (L * .016, L * .82), (L * .016, L * .86), (L * .004, L)], p, d, S.mat("gun"), bone, 10, mirror)


def greebles(M, S, c, x, y, n, w, h, bone, seed=1, count=16, tall=.012, mirror=True):
    """Machinery in a well: boxes, drums and pipes, never the same twice."""
    g = np.random.default_rng(seed).uniform
    ms = (S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("gun"))
    for i in range(count):
        a, b = g(-.42, .42) * w, g(-.42, .42) * h
        p, k = c + x * a + y * b, g(.4, 1)
        m = ms[int(g(0, 4))]
        q = g(0, 1)
        if q < .55:
            box(M, (p + n * tall * k * .5, x, y, n), (g(.08, .26) * w, g(.08, .26) * h, tall * k), m, bone, .0012, 1, mirror=mirror)
        elif q < .8:
            r = g(.04, .09) * min(w, h)
            lathe(M, [(r, 0), (r, tall * k * .8), (r * .8, tall * k), (r * .3, tall * k)], p, n, m, bone, 12, mirror)
        else:
            e = p + x * g(-.4, .4) * w * .8 + y * g(-.4, .4) * h * .8
            tube(M, [p, p + n * tall * .7, (p + e) / 2 + n * tall * .9, e + n * tall * .7, e], g(.0014, .0028), m, bone, 6, 14, mirror=mirror)


def skid(M, S, x, f0, f1, z, bone, r=.0085):
    """Landing skid folded flush: a runner, two struts laid flat, rams beside them."""
    g, br, ru = S.mat("gun"), S.mat("steel"), S.mat("rubber")
    P = [at(x, f0 - .012, z + .016), at(x, f0, z + .004), at(x, f0 + .02, z), at(x, f1 - .03, z), at(x, f1 - .008, z + .005), at(x, f1, z + .018)]
    tube(M, P, r, g, bone, 10, 26, mirror=True)
    box(M, (at(x, (f0 + f1) / 2, z - r * .75), X_, MUZZLE, Z_), (r * 1.7, (f1 - f0) * .72, r * .8), ru, bone, .0018, 2, mirror=True)
    for f in (f0 + (f1 - f0) * .24, f0 + (f1 - f0) * .70):
        a, b = at(x, f, z + r * .5), at(x * .55, f + .030, z + .020)
        tube(M, [a, b], r * .75, g, bone, 10, 4, mirror=True)
        tube(M, [a + MUZZLE * .022, b + MUZZLE * .030], r * .42, br, bone, 8, 4, mirror=True)
        lathe(M, [(r * 1.3, -r * 1.3), (r * 1.5, -r), (r * 1.5, r), (r * 1.3, r * 1.3)], a, MUZZLE, br, bone, 14, True)


# ------------------------------------------------------------------ building ---
SHIP_PAINT = dict(burnt=True, wear=-.060, grime=.55, dust=.10, steel=((.070, .074, .082), (.135, .140, .150)), dark=((.020, .022, .026), (.042, .045, .052)), matte=.30, streak=(.10, (.10, .09, .08)), chip=((.12, .12, .125), (.34, .34, .35)), brass=((.22, .225, .235), (.38, .385, .40), (.70, .70, .71)), third=((.03, .031, .034), (.018, .019, .021)))


def ship_materials(S, **colours):
    m = maker_materials(S, **{**SHIP_PAINT, **colours})
    lit = lambda c: lambda N: dict(color=(.03, .03, .03), rough=.12, emit=c, power=5.0, round=0)
    m["red"] = material("RedLamp", lit((1.0, .030, .015)), "hard")
    m["green"] = material("GreenLamp", lit((.03, .95, .20)), "hard")
    m["white"] = material("WhiteLamp", lit((1.0, .93, .80)), "hard")

    def foil(N):
        """Crinkled gold film, for sails and heat blankets."""
        H, cvx, cav, rim = N.sheet(0)
        cut = N.sheet(2)[0]
        n1 = N.noise(26, 5)
        col = N.mix(N.step(.30, .70, n1), (.400, .205, .045), (.760, .480, .150))
        col = N.mix(N.mul(cut, .75), col, (.045, .022, .040))
        return dict(color=col, metal=N.inv(N.mul(cut, .6)), rough=N.add(.20, N.mul(n1, .22)), height=N.add(N.mul(H, .001), N.mul(N.noise(60, 4), .0007)), round=0)
    m["foil"] = material("SolarFoil", foil, "hard")
    return m


def build_ship(name, size, sets, bones, glass=None, res=1500, **colours):
    """sets: {texture set: fn(M, S)}; bones: [(name, parent, head (x, f, z), tail)] with .L names mirrored;
    size: how many times larger than modelled; glass: {name: (fn() -> [(rows, bone)], tint)}."""
    global STYLE
    S = STYLE = Maker()
    new_scene(name)
    CANVASES.reset()
    CANVASES.res = float(os.environ.get("KIT_RES", res))
    mats = ship_materials(S, **colours)
    S.panes = []
    parts, out = [], {}
    for key, fn in sets.items():
        M = Mesh()
        M.fine = 1.0
        fn(M, S)
        obs = M.build(key.title().replace("_", ""), mats)
        out[key] = [(o, None) for o in obs.values()]
        parts += list(obs.values())
    check_bones(parts, bones)
    CANVASES.finish(parts, mats.values())
    for o in parts:
        even_normals(o)
    rig = machine_rig(name.replace(" ", ""), [(n, p, at(*a), at(*b)) for n, p, a, b in bones])
    ready, extra = {}, []
    if S.panes:
        ob = glass_skin(S.panes, glass or ((.05, .16, .22), .30))
        ready[ID + "_glass"] = (ob, lambda o, m=ob.data.materials[0]: m)
        extra.append(ob)
    log("ship modelled:", sum(len(o.data.polygons) for o in parts + extra), "faces")
    return dict(rig=rig, sets=out, ready=ready, mats=mats, parts=parts + extra, detail=[], shrink=size)
