# ============================================================================
#  SCULPT CANVAS - fine detail drawn in real units on every plate, then baked
#  Each canvas knows, for every pixel, its position in metres on the plate and
#  its distance to the plate's real outline, so cuts and trims follow the shape.
# ============================================================================
FONT = {
    "0": "10 30 41 45 36 16 05 01 10", "1": "15 26 20", "2": "05 16 36 45 44 00 40", "3": "05 16 36 45 44 33 13|33 42 41 30 10 01",
    "4": "30 36 02 42", "5": "46 06 03 33 42 41 30 10 01", "6": "45 36 16 05 01 10 30 41 42 33 03", "7": "06 46 10",
    "8": "13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33", "9": "01 10 30 41 45 36 16 05 04 13 43",
    "A": "00 04 26 44 40|02 42", "B": "00 06 36 45 44 33 03|33 42 41 30 00", "C": "45 36 16 05 01 10 30 41", "D": "00 06 26 44 42 20 00",
    "E": "46 06 00 40|03 33", "F": "46 06 00|03 33", "G": "45 36 16 05 01 10 30 41 43 23", "H": "00 06|40 46|03 43", "I": "20 26",
    "K": "00 06|46 03 40", "L": "06 00 40", "M": "00 06 23 46 40", "N": "00 06 40 46", "O": "10 30 41 45 36 16 05 01 10",
    "P": "00 06 36 45 44 33 03", "R": "00 06 36 45 44 33 03|23 40", "S": "45 36 16 05 04 13 33 42 41 30 10 01", "T": "06 46|26 20",
    "U": "06 01 10 30 41 46", "V": "06 20 46", "X": "00 46|06 40", "Y": "06 23 46|23 20", "-": "13 33", "/": "00 46", ".": "20 21",
    "W": "06 10 24 30 46", "J": "46 41 30 10 01", "Q": "10 30 41 45 36 16 05 01 10|22 40", "Z": "06 46 00 40", ":": "24 25|21 22", "!": "26 23|20 21",
    "%": "00 46|05 06 16 15 05|30 31 41 40 30", "+": "21 25|03 43", "(": "36 25 21 30", ")": "16 25 21 10"}


def _seg_dist(x, y, pts, closed=False):
    """Distance to a polyline and arc position of the closest point."""
    pts = np.asarray(pts, np.float32)
    if closed:
        pts = np.vstack([pts, pts[:1]])
    best = np.full(x.shape, 1e9, np.float32)
    arc = np.zeros(x.shape, np.float32)
    s0 = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a
        L2 = float(d @ d)
        if L2 < 1e-14:
            continue
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / L2, 0, 1)
        q = (x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2
        m = q < best
        best[m] = q[m]
        L = math.sqrt(L2)
        arc[m] = s0 + t[m] * L
        s0 += L
    return np.sqrt(best), arc


def _thin(pts, tol):
    """Drop polygon points that lie on a straight run."""
    out = [pts[0]]
    i = 0
    while i < len(pts) - 1:
        j = i + 1
        while j + 1 < len(pts):
            a, b = pts[i], pts[j + 1]
            d = b - a
            n = np.linalg.norm(d) + 1e-12
            if max(abs(d[0] * (p[1] - a[1]) - d[1] * (p[0] - a[0])) / n for p in pts[i + 1:j + 1]) > tol:
                break
            j += 1
        out.append(pts[j])
        i = j
    return np.array(out)


def _blur(a, r):
    r = max(1, int(round(r)))
    for ax in (0, 1):
        for _ in range(2):
            p = np.pad(a, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)], mode="edge")
            c = np.cumsum(p, axis=ax, dtype=np.float64)
            n = a.shape[ax]
            a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(0, n), ax)) / (2 * r + 1)).astype(np.float32)
    return a


class Canvas:
    PAINT = ("trim", "accent", "decal", "glow", "cut", "thread", "rubber", "extra", "scuff", "run", "tone", "stain")

    def __init__(self, x, y, poly, side, seed, down=(0.0, -1.0)):
        self.down = down                            # which way gravity pulls on this plate
        self.x, self.y, self.side = x.astype(np.float32), y.astype(np.float32), side
        self.poly = poly
        self.rim, self.arc = _seg_dist(self.x, self.y, poly, True)
        self.h = np.zeros(x.shape, np.float32)
        self.marks = []
        self.m = {}
        self.rng = np.random.default_rng(seed)
        self.w, self.t = float(np.ptp(poly[:, 0])), float(np.ptp(poly[:, 1]))
        self.r = float(self.rim.max())

    # --- shapes: signed distance, negative inside
    def inset(self, d):
        return d - self.rim

    def box(self, cx, cy, w, h, rot=0.0, r=0.0):
        c, s = math.cos(rad(rot)), math.sin(rad(rot))
        a = np.abs((self.x - cx) * c + (self.y - cy) * s) - w / 2 + r
        b = np.abs((self.y - cy) * c - (self.x - cx) * s) - h / 2 + r
        return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r

    def disc(self, cx, cy, r):
        return np.hypot(self.x - cx, self.y - cy) - r

    def hexa(self, cx, cy, r, rot=0.0):
        out = None
        for k in range(3):
            a = rad(rot + 60 * k)
            q = np.abs((self.x - cx) * math.cos(a) + (self.y - cy) * math.sin(a)) - r
            out = q if out is None else np.maximum(out, q)
        return out

    def path(self, pts, closed=False):
        return _seg_dist(self.x, self.y, pts, closed)[0]

    def side_of(self, a, b):
        """Half plane left of the line a -> b."""
        d = np.array([b[0] - a[0], b[1] - a[1]])
        d = d / np.linalg.norm(d)
        return (self.x - a[0]) * d[1] - (self.y - a[1]) * d[0]

    # --- sculpting
    @staticmethod
    def cov(sd, soft=0.0010):
        t = np.clip(0.5 - sd / soft, 0, 1)
        return t * t * (3 - 2 * t)

    def raise_(self, sd, height, soft=0.0012):
        self.h += height * self.cov(sd, soft)
        return self

    def sink(self, sd, depth, soft=0.0012):
        self.h -= depth * self.cov(sd, soft)
        return self

    def groove(self, dist, width=0.0015, depth=0.0012, dark=0.9):
        """Panel gap with a softly chamfered lip."""
        self.h -= depth * self.cov(dist - width / 2, 0.0008) + depth * 0.25 * self.cov(dist - width * 1.6, 0.0016)
        self.paint("cut", dist - width * 0.42, dark, 0.0006)
        return self

    def paint(self, name, sd, v=1.0, soft=0.0007):
        k = self.cov(sd, soft) * v
        self.m[name] = np.maximum(self.m[name], k) if name in self.m else k
        return self

    def clear(self, name, sd, soft=0.0007):
        if name in self.m:
            self.m[name] = self.m[name] * (1 - self.cov(sd, soft))
        return self

    # --- hardware
    def corners(self, d, turn=24):
        """Points inset from the outline's real corners, for fasteners."""
        P, out = self.poly, []
        n = len(P)
        cen = P.mean(0)
        for i in range(n):
            a, b, c = P[i - 1], P[i], P[(i + 1) % n]
            u, v = b - a, c - b
            lu, lv = np.linalg.norm(u), np.linalg.norm(v)
            if lu < 1e-6 or lv < 1e-6:
                continue
            ang = math.degrees(math.acos(max(-1, min(1, float(u @ v) / lu / lv))))
            if ang < turn:
                continue
            q = (c - b) / lv - (b - a) / lu
            q = q / (np.linalg.norm(q) + 1e-9)
            if q @ (cen - b) < 0:
                continue
            p = b + q * d / max(0.35, math.cos(rad(ang / 2)))
            if all(np.linalg.norm(p - o) > d * 1.6 for o in out):
                out.append(p)
        return out

    def bolt(self, x, y, r=0.0042):
        self.sink(self.disc(x, y, r * 1.45), 0.0011, 0.0009)
        self.paint("cut", np.abs(self.disc(x, y, r * 1.25)) - r * 0.12, 0.7)
        self.raise_(self.disc(x, y, r), 0.0016, 0.0009)
        self.sink(self.hexa(x, y, r * 0.48, self.rng.uniform(0, 60)), 0.0013, 0.0006)
        self.clear("trim", self.disc(x, y, r * 1.4)).paint("trim", self.disc(x, y, r * 1.3), 1.0)
        return self

    def bolts(self, d=0.011, r=0.0036, turn=24):
        for p in self.corners(d, turn):
            self.bolt(p[0], p[1], r)
        return self

    def rivets(self, inset, pitch=0.016, r=0.0016):
        ph = (self.arc / pitch) % 1.0 - 0.5
        self.raise_(np.hypot(ph * pitch, self.rim - inset) - r, 0.0008, 0.0008)
        return self

    def vents(self, cx, cy, w, h, n, rot=0.0, depth=0.0022):
        for k in range(n):
            o = (k - (n - 1) / 2) * h / n
            c, s = math.cos(rad(rot)), math.sin(rad(rot))
            q = self.box(cx - s * o, cy + c * o, w, h / n * 0.52, rot, h / n * 0.2)
            self.sink(q, depth, 0.0014)
            self.paint("cut", q + 0.0004, 0.95)
        return self

    def text(self, s, cx, cy, h, rot=0.0, name="decal", w=0.17, v=1.0):
        adv = h * 0.86
        x0 = -(len(s) - 1) * adv / 2 - h * 0.33
        c, k = math.cos(rad(rot)), math.sin(rad(rot))
        for i, ch in enumerate(s):
            for st in FONT.get(ch, "").split("|"):
                if not st:
                    continue
                q = [(x0 + i * adv + int(p[0]) / 6 * h, (int(p[1]) / 6 - 0.5) * h) for p in st.split()]
                q = [(cx + a * c - b * k, cy + a * k + b * c) for a, b in q]
                if name == "decal":
                    self.marks.append((s, q))
                self.paint(name, self.path(q) - h * w / 2, v, 0.0005)
        return self

    def stripes(self, sd, pitch, name="accent", rot=45.0, v=1.0):
        f = ((self.x * math.cos(rad(rot)) + self.y * math.sin(rad(rot))) / pitch) % 1.0
        band = np.abs(f - 0.5) * pitch - pitch * 0.25
        return self.paint(name, np.maximum(band, sd), v)

    def stitch(self, dist, arc, pitch=0.0042, r=0.00055, pucker=0.0007):
        """Row of raised stitches sitting in the dent they pull."""
        self.h -= pucker * np.exp(-(dist / 0.0016) ** 2)
        ph = np.abs((arc / pitch) % 1.0 - 0.5) * pitch
        sd = np.hypot(np.maximum(ph - pitch * 0.30, 0), dist) - r
        self.raise_(sd, 0.0008, 0.0005)
        return self.paint("thread", sd, 1.0, 0.0004)

    def rim_stitch(self, d, **k):
        return self.stitch(np.abs(self.rim - d), self.arc, **k)

    def weld(self, pts, r=0.0022, heat=0.0):
        """Raised weld bead. heat: metres of scorched, tinted steel either side."""
        d, a = _seg_dist(self.x, self.y, pts)
        rip = 0.75 + 0.25 * np.sin(a / 0.0011)
        if heat:
            # hand-laid: the bead wanders and every ripple is a half moon
            d = np.abs(d + 0.12 * r * np.sin(a * 210) + 0.08 * r * np.sin(a * 530 + 1))
            rip = 0.62 + 0.38 * np.abs(np.sin((a + 1.1 * d) / (0.55 * r)))
            k = (np.exp(-(d / heat) ** 2) * np.clip(self.rim / 0.003, 0, 1)).astype(np.float32)
            self.m["thread"] = np.maximum(self.m["thread"], k) if "thread" in self.m else k
        self.h += (0.0011 * r / 0.0022 * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) * rip).astype(np.float32)
        return self.paint("trim", d - r * 1.4, 0.9)

    def scorch(self, cx, cy, r, v=1.0, hit=0.006):
        """Blast mark: soot thrown outward in streaks round a small melted dimple."""
        X, Y = self.x - cx, self.y - cy
        q, ang = np.hypot(X, Y), np.arctan2(Y, X)
        ph = self.rng.uniform(0, 6.28, 6)
        lean = 1 + 0.30 * np.cos(ang - ph[5])                             # blown to one side
        ray = 0.30 * sum(np.sin(ang * f + p) / (i + 2) for i, (f, p) in enumerate(zip((2, 3, 7, 13, 29), ph)))
        t = q / (r * lean)
        k = v * np.exp(-(t * 1.35) ** 1.6) * np.clip(1 + ray * np.clip(t * 1.6, 0, 1), 0, 1.4)
        self.m["extra"] = np.maximum(self.m["extra"], k.astype(np.float32)) if "extra" in self.m else k.astype(np.float32)
        if hit:
            w = hit * (1 + 0.16 * np.sin(ang * 3 + ph[0]) + 0.08 * np.sin(ang * 7 + ph[1]))
            self.h += (0.0009 * np.exp(-((q - w) / (hit * 0.28)) ** 2) - 0.0022 * np.clip(1 - (q / w) ** 2, 0, 1)).astype(np.float32)
            self.paint("trim", np.abs(q - w * 0.9) - hit * 0.22, 0.95, 0.0014)
        return self

    def dents(self, n, r=(0.002, 0.005), depth=0.0003):
        x0, x1, y0, y1 = self.poly[:, 0].min(), self.poly[:, 0].max(), self.poly[:, 1].min(), self.poly[:, 1].max()
        for _ in range(n):
            R = self.rng.uniform(*r)
            d = np.hypot((self.x - self.rng.uniform(x0, x1)) * self.rng.uniform(0.7, 1.5), self.y - self.rng.uniform(y0, y1)) / R
            self.h -= depth * self.rng.uniform(0.5, 1) * np.clip(1 - d * d, 0, 1) ** 2
        return self

    def scrapes(self, n, length=(0.012, 0.050), width=(0.0004, 0.0013)):
        """Clusters of near-parallel gouges dragged through the paint to bare metal."""
        x0, x1, y0, y1 = self.poly[:, 0].min(), self.poly[:, 0].max(), self.poly[:, 1].min(), self.poly[:, 1].max()
        g = self.rng.uniform
        for _ in range(n):
            cx, cy, a = g(x0, x1), g(y0, y1), rad(g(-65, 65))
            U = (self.x - cx) * math.cos(a) + (self.y - cy) * math.sin(a)
            V = (self.y - cy) * math.cos(a) - (self.x - cx) * math.sin(a)
            for _ in range(int(g(1, 5))):
                L, w, du, dv, p = g(*length), g(*width), g(-0.010, 0.010), g(-0.006, 0.006), g(0, 6.28)
                s = np.clip((U - du) / L + 0.5, 0, 1)
                taper = np.sqrt(s * (1 - s)) * 2 * (0.62 + 0.38 * np.sin(U * 900 + p) * np.sin(U * 370 + 2 * p))
                sd = np.abs(V - dv - 1.2 * (U - du) ** 2) - w * taper + 0.002 * ((s <= 0) | (s >= 1))
                self.sink(sd, 0.0004, 0.0006)
                self.paint("trim", sd, 0.95, 0.0005)
        return self

    def _mask(self, name, k):
        k = k.astype(np.float32)
        self.m[name] = np.maximum(self.m[name], k) if name in self.m else k
        return self

    def runs(self, pts, length=(0.025, 0.085), width=0.0015, v=1.0):
        """Rust and dirty water that ran down from each point."""
        dx, dy = self.down
        m = math.hypot(dx, dy)
        if m < 0.25:
            return self
        dx, dy = dx / m, dy / m
        g = self.rng.uniform
        for x, y in pts:
            L, w, p = g(*length) * m, width * g(0.5, 1.5), g(0, 6.28)
            a = (self.x - x) * dx + (self.y - y) * dy
            c = (self.y - y) * dx - (self.x - x) * dy + 0.0007 * np.sin(a * 190 + p) + 0.0004 * np.sin(a * 460 + 2 * p)
            q = np.clip(a / L, 0, 1)
            self._mask("run", v * g(0.55, 1) * np.exp(-(c / (w * (1 + 0.9 * q))) ** 2) * (1 - q) ** 1.1 * np.clip(a / 0.0012 + 0.6, 0, 1))
        return self

    def drips(self, n, inset=0.012):
        """Runs that start at the fasteners along the upper edges."""
        P = self.poly
        seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
        acc, c = np.concatenate([[0], np.cumsum(seg)]), P.mean(0)
        d = np.array(self.down)
        reach = np.abs((P - c) @ d).max() + 1e-6
        pts = []
        for _ in range(n * 4):
            q = self.rng.uniform(0, acc[-1])
            i = min(int(np.searchsorted(acc, q)) - 1, len(P) - 1)
            p = P[i] + (P[(i + 1) % len(P)] - P[i]) * (q - acc[i]) / max(seg[i], 1e-6)
            p = p + (c - p) / (np.linalg.norm(c - p) + 1e-6) * inset
            if (p - c) @ d < 0.30 * reach and len(pts) < n:
                pts.append(p)
        return self.runs(pts)

    def scuffs(self, n, length=(0.020, 0.060)):
        """Broad scrapes: bundles of parallel scratches where something heavy dragged past."""
        x0, x1, y0, y1 = self.poly[:, 0].min(), self.poly[:, 0].max(), self.poly[:, 1].min(), self.poly[:, 1].max()
        g = self.rng.uniform
        for _ in range(n):
            cx, cy, a, L = g(x0, x1), g(y0, y1), rad(g(-80, 80)), g(*length)
            U = (self.x - cx) * math.cos(a) + (self.y - cy) * math.sin(a)
            V = (self.y - cy) * math.cos(a) - (self.x - cx) * math.sin(a) + 1.5 * U * U
            W = L * g(0.16, 0.34)
            t = self.rng.random(96)
            line = np.interp((V / 0.0011) % 95, np.arange(96), t)
            fade = np.interp((V / 0.0016 + 40) % 95, np.arange(96), t)          # every scratch stops somewhere else
            blob = np.exp(-(U / (L * (0.45 + 0.55 * fade))) ** 4 - (V / W) ** 2)
            self._mask("scuff", np.clip((blob * 0.80 + line - 1.13) * 4.0, 0, 1))
        return self

    def stain(self, cx, cy, r, v=1.0):
        """Spilt oil that dried with a dark tide line."""
        X, Y = self.x - cx, self.y - cy
        ang, p = np.arctan2(Y, X), self.rng.uniform(0, 6.28, 4)
        q = np.hypot(X, Y) / (r * (1 + 0.22 * np.sin(ang * 2 + p[0]) + 0.13 * np.sin(ang * 5 + p[1]) + 0.06 * np.sin(ang * 11 + p[2])))
        self._mask("stain", v * np.maximum(0.42 * np.clip((1 - q) / 0.05, 0, 1), np.exp(-((q - 0.985) / 0.035) ** 2) * (0.75 + 0.25 * np.sin(ang * 3 + p[3]))))
        return self.runs([(cx + self.rng.uniform(-0.5, 0.5) * r, cy) for _ in range(3)], (r * 1.5, r * 3.5), 0.0024, 0.7 * v)

    def aged(self, k=1.0):
        """Every plate has had its own life: its own shade, drips, scrapes and spills."""
        g, area = self.rng.uniform, self.w * self.t
        d = (self.x * self.down[0] + self.y * self.down[1]) / (0.5 * max(self.w, self.t))
        self._mask("tone", np.clip(g(0.18, 0.82) - 0.22 * d, 0, 1))
        self.runs([p for p in self.corners(0.012) if g(0, 1) < 0.6 * k])
        self.drips(int(min(14, self.w / 0.026) * k * g(0.5, 1.1)))
        self.scuffs(int(min(4, round(area * 85 * k * g(0.4, 1.4)))))
        if area > 0.012 and g(0, 1) < 0.45 * k:
            self.stain(g(-0.3, 0.3) * self.w, g(-0.1, 0.35) * self.t, g(0.012, 0.028))
        return self

    def channels(self, res):
        """-> height(mm), convex edges, cavities, rim(cm), then paint masks."""
        h = self.h - 0.0011 * np.clip(1 - self.rim / 0.0026, 0, 1) ** 2      # softly rolled outline
        d1 = h - _blur(h, 0.0011 * res)
        d2 = _blur(h, 0.0030 * res) - h
        convex = np.clip(d1 / 0.00030, 0, 1) * 0.42
        convex = np.maximum(convex, np.clip(1.25 - self.rim / 0.0024, 0, 1))
        cavity = np.clip(d2 / 0.00055, 0, 1)
        z = np.zeros_like(h)
        return [h * 1000, convex, cavity, np.clip(self.rim * 100, 0, 5)] + [self.m.get(k, z) for k in self.PAINT]


class Canvases:
    PAD = 3

    def __init__(self):
        self.on = True
        self.res = float(os.environ.get("KIT_RES", 1700))
        self.items, self.clipped = [], set()

    def reset(self):
        self.items, self.clipped = [], set()

    def pixel(self, x, y, W, H):
        c = lambda v, n: min(max(v, 0.0), n) * self.res + self.PAD
        return c(x, W), c(y, H)

    def _grid(self, W, H):
        nx, ny = max(4, int(math.ceil(W * self.res))), max(4, int(math.ceil(H * self.res)))
        return (np.arange(nx) + 0.5) / (W * self.res), (np.arange(ny) + 0.5) / (H * self.res)

    def _put(self, can, art, *a):
        art(can, *a)
        for s, q in can.marks:                                              # stencils should sit fully on their plate
            for px, py in q:
                d = np.hypot(can.x - px, can.y - py)
                k = np.unravel_index(d.argmin(), d.shape)
                if d[k] > 0.002 or can.rim[k] < 0.0015:
                    self.clipped.add(s)
        self.items.append([np.pad(c, self.PAD, mode="edge").astype(np.float32) for c in can.channels(self.res)])
        return len(self.items) - 1

    def flat(self, W, H, art, seed=None):
        b, a = self._grid(W, H)
        X, Y = np.meshgrid((b - 0.5) * W, (a - 0.5) * H)
        poly = np.array([(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)])
        return self._put(Canvas(X, Y, poly, 1, len(self.items) if seed is None else seed), art)

    def new(self, s, tu, La, Lb, edges, art, sided, seed, A, B):
        """Canvas x always runs to the right for someone looking at the plate."""
        t0, t1, u0, u1 = edges
        b, a = self._grid(Lb, La)
        clip = lambda v: np.clip(v, 0, 1)
        T0, T1 = np.array([t0(q) for q in clip(b)]), np.array([t1(q) for q in clip(b)])
        U0, U1 = np.array([u0(q) for q in clip(a)]), np.array([u1(q) for q in clip(a)])
        t = T0[None, :] + (T1 - T0)[None, :] * a[:, None]
        u = U0[:, None] + (U1 - U0)[:, None] * b[None, :]
        tc, uc = tu(0.5, 0.5)
        ts, us = np.linspace(t.min(), t.max(), 9), np.linspace(u.min(), u.max(), 41)
        P = np.array([[s.P(p, q) for q in us] for p in ts])
        # x is the distance walked over the plate's own polygons, so letters keep their shape on a bend
        A, B = np.asarray(A), np.asarray(B)
        walk = []
        for q in A:
            c = np.array([s.P(*tu(q, k)) for k in B])
            c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
            z = (uc - u0(q)) / ((u1(q) - u0(q)) or 1e-9)                      # where the centre line crosses this row
            zc = min(max(z, 0.0), 1.0)
            walk.append(c - np.interp(zc, B, c) - (z - zc) * c[-1])
        walk = np.array(walk)
        mid = walk[np.abs(A - 0.5).argmin()]
        walk = walk - (mid[0] + mid[-1]) / 2                                # x = 0 is the true middle of the plate

        def across(qa, qb):
            """Bilinear look-up of x at plate position (a, b)."""
            i = np.clip(np.searchsorted(A, qa, "right") - 1, 0, len(A) - 2)
            j = np.clip(np.searchsorted(B, qb, "right") - 1, 0, len(B) - 2)
            f, k = np.clip((qa - A[i]) / (A[i + 1] - A[i]), 0, 1), np.clip((qb - B[j]) / (B[j + 1] - B[j]), 0, 1)
            return (walk[i, j] * (1 - k) + walk[i, j + 1] * k) * (1 - f) + (walk[i + 1, j] * (1 - k) + walk[i + 1, j + 1] * k) * f
        st = float(np.linalg.norm(np.diff(P, axis=0), axis=2).mean() / (ts[1] - ts[0]))
        X = across(a[:, None], b[None, :])
        Y = (t - tc) * st
        q = np.linspace(0, 1, 49)
        kn = lambda *f: sorted(set(q))
        ring = ([(0, x) for x in kn()] + [(x, 1) for x in kn()[1:]] + [(1, x) for x in reversed(kn()[:-1])] + [(x, 0) for x in reversed(kn()[1:-1])])
        poly = np.array([(float(across(np.float64(qa), np.float64(qb))), (tu(qa, qb)[0] - tc) * st) for qa, qb in ring])
        poly = _thin(np.vstack([poly, poly[:1]]), 0.0003)[:-1]
        sd = len(self.items) if seed is None else seed
        o, e = s.P(tc, uc), 1e-3
        right = np.cross(s.P(tc, uc + (us[-1] - us[0]) * e) - o, s.P(tc + (ts[-1] - ts[0]) * e, uc) - o) @ s.N(tc, uc)
        ex = unit(s.P(tc, uc + (us[-1] - us[0]) * e) - o) * (-1 if right < 0 else 1)
        ey = unit(s.P(tc + (ts[-1] - ts[0]) * e, uc) - o)
        down = (-float(ex[2]), -float(ey[2]))
        if right < 0:
            X, poly = -X, poly * np.array([-1, 1])
        R_ = lambda k: Canvas(-X, Y, poly * np.array([-1, 1]), -1, k, (-down[0], down[1]))
        if sided == "R":
            j = self._put(R_(sd), art)
            return j, j
        i = self._put(Canvas(X, Y, poly, 1, sd, down), art)
        if not sided:
            return i, i
        return i, self._put(R_(sd + 1000), art)

    def finish(self, objects, mats):
        """Pack all canvases into one sheet and point every corner at its spot."""
        W = max([4096] + [-(-it[0].shape[1] // 4) * 4 for it in self.items])
        order = sorted(range(len(self.items)), key=lambda i: -self.items[i][0].shape[0])
        x, y, row, pos = 16, 0, 16, {}
        for i in order:
            h, w = self.items[i][0].shape
            if x + w > W:
                x, y, row = 0, y + row, 0
            pos[i] = (x, y)
            x += w
            row = max(row, h)
        H = max(64, y + row)
        H += -H % 4
        sheets = {}
        need = {int(n.name[7]) for m in mats for n in m.node_tree.nodes if n.name.startswith("SCULPT_")}
        for g in sorted(need):
            px = np.zeros((H, W, 4), np.float32)
            if g == 0:
                px[..., 3] = 5
            for i, (ox, oy) in pos.items():
                for c in range(4):
                    a = self.items[i][g * 4 + c]
                    px[oy:oy + a.shape[0], ox:ox + a.shape[1], c] = a
            im = bpy.data.images.new("sculpt_%d" % g, W, H, float_buffer=g == 0, alpha=True)      # masks need only 8 bits
            im.colorspace_settings.name = "Non-Color"
            im.alpha_mode = "CHANNEL_PACKED"
            im.pixels.foreach_set(px.ravel())
            im.update()
            sheets[g] = im
        for m in mats:
            for n in m.node_tree.nodes:
                if n.name.startswith("SCULPT_"):
                    n.image = sheets[int(n.name[7])]
                elif n.name == "SHEET_RATIO":
                    n.outputs[0].default_value = H / W
        ox = np.array([pos[i][0] for i in range(len(self.items))] + [8.0])
        oy = np.array([pos[i][1] for i in range(len(self.items))] + [8.0])
        for ob in objects:
            me = ob.data
            if "Detail" not in me.uv_layers or "cid" not in me.attributes:
                continue
            cid = np.empty(len(me.polygons), np.int32)
            me.attributes["cid"].data.foreach_get("value", cid)
            tot = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("loop_total", tot)
            c = np.repeat(cid, tot)
            uv = np.empty(len(me.loops) * 2, np.float32)
            me.uv_layers["Detail"].data.foreach_get("uv", uv)
            uv = uv.reshape(-1, 2)
            uv[:, 0] = (uv[:, 0] + ox[c]) / W
            uv[:, 1] = (uv[:, 1] + oy[c]) / H
            me.uv_layers["Detail"].data.foreach_set("uv", uv.ravel())
            me.attributes.remove(me.attributes["cid"])
        log("sculpt sheet %dx%d, %d canvases%s" % (W, H, len(self.items), "; lettering runs off: " + ", ".join(sorted(self.clipped)) if self.clipped else ""))


CANVASES = Canvases()


# ------------------------------------------------------- general-purpose art ---
def art_plain(d):
    """Any plate without its own design: rolled edge and one inset line."""
    if d.r > 0.011:
        d.groove(np.abs(d.rim - 0.0075), 0.0009, 0.0007)
    d.dents(2)


def art_strap(d):
    """Leather strap: burnished border, two stitch rows, stretch creases."""
    d.sink(np.abs(np.abs(d.x) - d.w / 2 + 0.0016) - 0.0004, 0.0004, 0.0006)
    e = d.w / 2 - 0.0036
    if e > 0.003:
        d.stitch(np.abs(np.abs(d.x) - e), d.y)


def art_leather(d):
    """Pouch leather: stitched border."""
    d.groove(np.abs(d.rim - 0.0022), 0.0006, 0.0005, 0.4)
    if d.r > 0.009:
        d.rim_stitch(0.0048)


def art_hull(line=0.011, trim=0.0045, bolts=0.0, rivet=False, edge=0.0007, extra=None):
    """Armour plate: raised bare-metal border, panel gap, fasteners, own design."""
    def art(d):
        if trim:
            d.raise_(d.rim - trim, edge)
            d.paint("trim", d.rim - trim)
        if line and d.r > line + 0.004:
            d.groove(np.abs(d.rim - line), 0.0011, 0.0010)
        d.dents(3)
        if extra:
            extra(d)
        if bolts:
            d.bolts(line + 0.0075 if line else 0.012, bolts)
    return art
