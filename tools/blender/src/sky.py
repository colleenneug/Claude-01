# ============================================================================
#  SKY - the whole dome round the player, 4096 x 2048.
#  Air, clouds and smoke are marched through step by step like real volumes;
#  stars, nebulae and planets are worked out for every direction. Ships are
#  real geometry, photographed by Cycles with a 360 degree camera and set into
#  the same air. Front is the middle of the picture, right is right.
# ============================================================================
import zlib, struct
from concurrent.futures import ThreadPoolExecutor

THREADS = int(os.environ.get("SKY_THREADS", os.cpu_count() or 4))
F4 = np.float32
sm = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - e0) / (e1 - e0), 0, 1))
rgb = lambda *c: np.array(c, F4)


# ---------------------------------------------------------------- noise
def _axis(n, cells):
    t = (np.arange(n) + .5) / n * cells
    i = np.floor(t).astype(int)
    f = (t - i).astype(F4)
    w = np.stack([(1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6, (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6], 1)
    A = np.zeros((n, cells), F4)
    for k in range(4):
        np.add.at(A, (np.arange(n), (i + k - 1) % cells), w[:, k])
    return A


def blocky(shape, cells, seed):
    """Smooth random block (z, y, x) that wraps round; about -1 .. 1."""
    r = np.random.default_rng(seed).uniform(-1, 1, cells).astype(F4)
    r = np.tensordot(_axis(shape[2], cells[2]), r, (1, 2))                       # x, z, y
    r = np.tensordot(_axis(shape[1], cells[1]), r, (1, 2))                       # y, x, z
    r = np.tensordot(_axis(shape[0], cells[0]), r, (1, 2))                       # z, y, x
    return np.ascontiguousarray(r * 2.6).astype(F4)


def bubbly(n, cells, seed):
    """Distance to scattered points, turned round: 1 in the middle of a ball, 0 between them. Wraps."""
    P = np.random.default_rng(seed).uniform(0, 1, (cells, cells, cells, 3)).astype(F4)
    c = (np.arange(n, dtype=F4) + .5) / n * cells
    i = np.floor(c).astype(int)
    f = c - i
    best = np.full((n, n, n), 9, F4)
    for dz in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                q = P[(i + dz) % cells][:, (i + dy) % cells][:, :, (i + dx) % cells]
                d = (q[..., 0] + dx - f[None, None, :]) ** 2 + (q[..., 1] + dy - f[None, :, None]) ** 2 + (q[..., 2] + dz - f[:, None, None]) ** 2
                np.minimum(best, d, out=best)
    return np.clip(1 - np.sqrt(best), 0, 1)


_store = {}


def tile_noise():
    if "n" not in _store:
        _store["n"] = blocky((96,) * 3, (24,) * 3, 7)
    return _store["n"]


def tile_balls():
    """Three sizes of ball in one block: the cauliflower edge of a cloud."""
    if "b" not in _store:
        _store["b"] = (.60 * bubbly(96, 6, 1) + .28 * bubbly(96, 12, 2) + .12 * bubbly(96, 24, 3)).astype(F4)
    return _store["b"]


def look(G, x, y, z):
    """Read a block at positions in cells, wrapping round."""
    n2, n1, n0 = G.shape
    i, j, k = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32), np.floor(z).astype(np.int32)
    a, b, c = (x - i).astype(F4), (y - j).astype(F4), (z - k).astype(F4)
    i0, j0, k0 = i % n0, j % n1, k % n2
    i1, j1, k1 = (i0 + 1) % n0, (j0 + 1) % n1, (k0 + 1) % n2
    g = G.ravel()
    q = lambda k, j, i: g.take((k * n1 + j) * n0 + i)
    lo = (q(k0, j0, i0) * (1 - a) + q(k0, j0, i1) * a) * (1 - b) + (q(k0, j1, i0) * (1 - a) + q(k0, j1, i1) * a) * b
    hi = (q(k1, j0, i0) * (1 - a) + q(k1, j0, i1) * a) * (1 - b) + (q(k1, j1, i0) * (1 - a) + q(k1, j1, i1) * a) * b
    return lo * (1 - c) + hi * c


_R = [np.linalg.qr(np.random.default_rng(s).normal(size=(3, 3)))[0].astype(F4) for s in range(12)]


def fbm(P, freq, octaves=5, rough=.52, seed=0, kind="soft"):
    """Layered noise at points P = (x, y, z). freq: lumps in one unit. kind: soft, ridge (veins), billow (lumps)."""
    G, out, amp, tot = tile_noise(), 0.0, 1.0, 0.0
    for o in range(octaves):
        R, s = _R[(o + seed) % 12], freq * 2.03 ** o * 4
        v = look(G, (R[0, 0] * P[0] + R[0, 1] * P[1] + R[0, 2] * P[2]) * s + 13.1 * seed + 5.3 * o,
                 (R[1, 0] * P[0] + R[1, 1] * P[1] + R[1, 2] * P[2]) * s + 7.7 * seed, (R[2, 0] * P[0] + R[2, 1] * P[1] + R[2, 2] * P[2]) * s + 3.9 * seed)
        if kind == "ridge":
            v = 1 - 2 * np.abs(v)
        elif kind == "billow":
            v = 2 * np.abs(v) - .6
        out = out + amp * v
        tot += amp * amp
        amp *= rough
    return (out / math.sqrt(tot)).astype(F4)


# ---------------------------------------------------------------- the dome
class Dome:
    def __init__(self, w):
        self.w, self.h = w, w // 2
        self.yaw = ((np.arange(w, dtype=F4) + .5) / w - .5) * 2 * math.pi        # 0 in front, + to the right
        self.el = (.5 - (np.arange(self.h, dtype=F4) + .5) / self.h) * math.pi   # top row first
        self.c = np.zeros((self.h, w, 3), F4)

    def rays(self, a, b):
        e, y = self.el[a:b, None], self.yaw[None]
        return np.cos(e) * np.sin(y), np.cos(e) * np.cos(y), np.broadcast_to(np.sin(e), (b - a, self.w)).astype(F4)

    def rows(self, fn, lo=-90, hi=90, step=48):
        """fn(a, b) for strips of rows between two elevations (degrees), several at once."""
        a, b = int(round((90 - hi) / 180 * self.h)), int(round((90 - lo) / 180 * self.h))
        jobs = [(i, min(i + step, b)) for i in range(a, b, step)]
        with ThreadPoolExecutor(THREADS) as ex:
            list(ex.map(lambda j: fn(*j), jobs))

    def paint(self, fn, lo=-90, hi=90):
        """fn(x, y, z, old colour) -> new colour."""
        def go(a, b):
            self.c[a:b] = fn(*self.rays(a, b), self.c[a:b])
        self.rows(go, lo, hi)

    def spots(self, dirs, col, size):
        """Stars: directions (n, 3), colours (n, 3), radius in pixels (n)."""
        el, yaw = np.arcsin(np.clip(dirs[:, 2], -1, 1)), np.arctan2(dirs[:, 0], dirs[:, 1])
        u, v = (yaw / (2 * math.pi) + .5) * self.w - .5, (.5 - el / math.pi) * self.h - .5
        for i in range(len(dirs)):
            s = size[i]
            sx = min(s / max(math.cos(el[i]), .02), self.w / 6)
            rx, ry = int(sx * 3 + 1), int(s * 3 + 1)
            X, Y = np.arange(int(u[i]) - rx, int(u[i]) + rx + 2), np.arange(int(v[i]) - ry, int(v[i]) + ry + 2)
            Y = Y[(Y >= 0) & (Y < self.h)]
            g = np.exp(-((X - u[i]) / sx) ** 2 / 2)[None] * np.exp(-((Y - v[i]) / s) ** 2 / 2)[:, None]
            self.c[np.ix_(Y, X % self.w)] += (g[..., None] * col[i]).astype(F4)


def toward(az, el):
    """Direction: az degrees to the right of the front, el degrees up."""
    a, e = rad(az), rad(el)
    return np.array((math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e)), F4)


def dots(x, y, z, d):
    return x * d[0] + y * d[1] + z * d[2]


def warm(t):
    """Colour of a star of t kelvin, roughly."""
    t = np.asarray(t, float) / 100
    r = np.where(t <= 66, 1, 1.29 * np.clip(t - 60, .1, None) ** -.133)
    g = np.where(t <= 66, .39 * np.log(np.clip(t, 1, None)) - .63, 1.13 * np.clip(t - 60, .1, None) ** -.0755)
    b = np.where(t >= 66, 1, np.where(t <= 19, 0, .543 * np.log(np.clip(t - 10, .1, None)) - 1.196))
    return np.clip(np.stack([r, g, b], -1), 0, 1) ** 2.2


def stars(D, n, seed=1, bright=1.0, band=None, lo=-1.0, spikes=0):
    """n stars; most are faint. band: direction of the pole of a dense belt."""
    g = np.random.default_rng(seed)
    v = g.normal(size=(n * 3, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    if band is not None:
        v = v[g.uniform(size=len(v)) < .18 + .82 * np.exp(-((v @ band) / .22) ** 2)]
    v = v[v[:, 2] > lo][:n]
    m = g.uniform(size=len(v)) ** -.72                                          # few bright, many faint
    m = np.minimum(m, 140)
    col = warm(g.choice((3400, 4300, 5600, 6800, 9000, 14000), len(v), p=(.13, .17, .22, .22, .16, .10)) * g.uniform(.9, 1.1, len(v)))
    k = D.w / 4096
    D.spots(v.astype(F4), (col * (.028 * bright * m)[:, None]).astype(F4), np.clip(.50 + .075 * m ** .42, .5, 1.6) * max(k, .5))
    big = np.argsort(-m)[:spikes]
    for i in big:                                                             # soft halo round the brightest
        for s, a in ((5 * k, .055), (16 * k, .012)):
            D.spots(v[i:i + 1], (col[i] * bright * a * 1.6)[None].astype(F4), [s])


# ---------------------------------------------------------------- air
def air(D, sun, power=20.0, rayleigh=(5.8e-6, 13.5e-6, 33.1e-6), mie=4e-6, dust=(1, 1, 1), swallow=(1.1, 1.1, 1.1), g=.76, low=.75, disk=True, thick=(8000., 1200.), size=.27):
    """Daylight through real air: scattered sunlight summed along every ray. dust: colour of what floats in it."""
    Rg, Rt = 6360e3, 6440e3
    w, h = 192, 96
    el = np.concatenate([np.linspace(0, 1, h) ** 2 * math.pi / 2]).astype(float)
    yaw = (np.arange(w) + .5) / w * 2 * math.pi - math.pi
    E, Y = np.meshgrid(el, yaw, indexing="ij")
    d = np.stack([np.cos(E) * np.sin(Y), np.cos(E) * np.cos(Y), np.sin(E)], -1)
    s = np.asarray(sun, float)
    bR, bM = np.array(rayleigh), mie * np.array(dust, float)
    aM = mie * np.array(swallow, float)
    o = np.array((0, 0, Rg + 60.0))

    def out(p, v):
        b = (p * v).sum(-1)
        return -b + np.sqrt(np.maximum(b * b - (p * p).sum(-1) + Rt * Rt, 0))
    far = out(np.broadcast_to(o, d.shape), d)
    n, m = 40, 12
    ts = (np.linspace(0, 1, n + 1) ** 2)
    C, tr, tm = np.zeros(d.shape), np.zeros(d.shape[:2]), np.zeros(d.shape[:2])
    mu = d @ s
    pR = 3 / (16 * math.pi) * (1 + mu * mu)
    pM = (1 - g * g) / (4 * math.pi * (1 + g * g - 2 * g * mu) ** 1.5) * .75 + .25 / (4 * math.pi)
    for i in range(n):
        t, dt = far * (ts[i] + ts[i + 1]) / 2, far * (ts[i + 1] - ts[i])
        p = o + d * t[..., None]
        z = np.linalg.norm(p, axis=-1) - Rg
        hr, hm = np.exp(-z / thick[0]) * dt, np.exp(-z / thick[1]) * dt
        tr, tm = tr + hr, tm + hm
        L = out(p, s)
        sr, sM, dark = 0, 0, np.zeros(z.shape, bool)
        for j in range(m):
            q = p + s * (L * (j + .5) / m)[..., None]
            zz = np.linalg.norm(q, axis=-1) - Rg
            dark |= zz < -500
            sr, sM = sr + np.exp(-np.maximum(zz, 0) / thick[0]) * L / m, sM + np.exp(-np.maximum(zz, 0) / thick[1]) * L / m
        T = np.exp(-(bR * (tr + sr)[..., None] + aM * (tm + sM)[..., None])) * (~dark)[..., None]
        C += T * (hr[..., None] * bR * pR[..., None] + hm[..., None] * bM * pM[..., None])
        # light that has bounced more than once keeps the far air bright
        T2 = np.exp(-(bR * (.45 * tr + .35 * sr)[..., None] + aM * (.45 * tm + .35 * sM)[..., None]))
        C += .34 * T2 * (hr[..., None] * bR + hm[..., None] * bM) / (4 * math.pi)
    C = (C * power).astype(F4)
    D.air_, D.sun_ = C, np.asarray(sun, F4)

    def sky(x, y, z):
        e = np.arcsin(np.clip(np.abs(z), 0, 1))
        v = np.sqrt(e / (math.pi / 2)) * (h - 1)
        u = (np.arctan2(x, y) + math.pi) / (2 * math.pi) * w - .5
        i, j = np.floor(u).astype(int), np.minimum(np.floor(v).astype(int), h - 2)
        a, b = (u - i).astype(F4)[..., None], (v - j).astype(F4)[..., None]
        i0, i1 = i % w, (i + 1) % w
        return (C[j, i0] * (1 - a) + C[j, i1] * a) * (1 - b) + (C[j + 1, i0] * (1 - a) + C[j + 1, i1] * a) * b
    D.sky = sky
    path = out(o[None], s[None])[0]
    q = o + s * np.linspace(0, path, 200)[:, None]
    zz = np.linalg.norm(q, axis=-1) - Rg
    D.sunlight = (np.exp(-(bR * (np.exp(-zz / thick[0]).mean() * path) + aM * (np.exp(-zz / thick[1]).mean() * path))) * power).astype(F4)
    D.ambient = C[8:].mean((0, 1))

    def go(x, y, z, c):
        k = sky(x, y, np.where(z > .012, z, .012 + .10 * np.clip(-z, 0, 1)))       # below the horizon: far haze, slowly darker
        k = np.where(z[..., None] < 0, k * (1 - (1 - low) * sm(0, .60, -z)[..., None]), k)
        if disk:
            m_ = dots(x, y, z, D.sun_)
            a = np.degrees(np.arccos(np.clip(m_, -1, 1)))
            limb = np.sqrt(np.clip(1 - (a / size) ** 2, 0, 1)) * .6 + .4
            k = k + D.sunlight * (60 * sm(size * 1.06, size * .97, a) * limb + .10 * np.exp(-a / 1.1) + .020 * np.exp(-a / 5.0))[..., None] * (z[..., None] > -.02)
        return c * 0 + k
    D.paint(go)


# ---------------------------------------------------------------- clouds
class Clouds:
    """A slab of real cloud, repeated every `span` metres. cover 0..1, h0..h1 metres."""

    def __init__(self, sun, h0=1000., h1=3500., span=26000., cover=.45, lumps=6, n=416, nz=44, seed=1, thick=.045, flat=.12, soft=False, tall=0.0, erode=.42):
        self.h0, self.h1, self.span, self.n, self.nz, self.seed, self.erode = h0, h1, span, n, nz, seed, erode
        self.thick = thick
        z = (np.arange(nz, dtype=F4) + .5) / nz
        big = blocky((1, n, n), (1, lumps, lumps), seed + 1)[0]
        base = np.zeros((nz, n, n), F4)
        amp, tot = 1.0, 0
        for o in range(5):
            c = lumps * 2 ** (o + 1)
            v = blocky((nz, n, n), (max(1, int(round(c * (h1 - h0) / span))), c, c), seed + 10 + o)
            base += amp * (v if soft else (1 - 1.7 * np.abs(v)))
            tot += amp ** 2
            amp *= .56
        base /= math.sqrt(tot)
        top = np.clip(.42 + tall * .55 + (.45 + .25 * tall) * big, .10, 1.0)      # some towers, some pancakes
        prof = sm(0, flat, z)[:, None, None] * (1 - sm(.35, 1.0, z[:, None, None] / top[None]))
        d = base * .62 + .95 * big[None] - 1.6 * (1 - prof)
        d -= np.quantile(d.max(0)[::3, ::3], 1 - cover)                          # cover: this part of the sky has cloud over it
        self.d = np.clip(d * (1.2 if soft else 2.0), 0, 1).astype(F4)
        # light: look from every cell toward the sun, layer by layer from the top
        cell, dz = span / n, (h1 - h0) / nz
        s = np.asarray(sun, float)
        s = s / np.linalg.norm(s)
        up = max(s[2], .10)
        dx, dy = s[0] / up * dz / cell, s[1] / up * dz / cell
        sub = max(1, int(math.ceil(math.hypot(dx, dy) / 1.5)))
        t = np.zeros((n, n), F4)
        self.tau = np.zeros_like(self.d)

        def slide(A, u, v):
            i, j = math.floor(u), math.floor(v)
            a, b = u - i, v - j
            r = lambda p, q: np.roll(A, (-q, -p), (0, 1))
            return (r(i, j) * (1 - a) + r(i + 1, j) * a) * (1 - b) + (r(i, j + 1) * (1 - a) + r(i + 1, j + 1) * a) * b
        for k in range(nz - 1, -1, -1):
            for q in range(sub):
                t = slide(t, dx / sub, dy / sub) + self.d[k] * thick * dz / up / sub
            self.tau[k] = t
        self.over = np.cumsum(self.d[::-1], 0)[::-1] * thick * dz                # cloud above, for the light of the sky
        self.under = np.cumsum(self.d, 0) * thick * dz                          # cloud below, for the light of fires

    def draw(self, D, sun, sunlight, sky_top, sky_low, haze, far=42000., steps=60, g=.80, fire=None, detail=700., lo=.4, hi=90, mask=None, powder=.7, eye=60., wind=(0, 0), fire_k=.20):
        """March every ray through the slab. haze(x, y, z) -> colour of the far air. fire(px, py) -> light from below."""
        s = np.asarray(sun, F4)
        s = s / np.linalg.norm(s)
        R, B = 6360e3, tile_balls()
        cell, n, nz, h0, h1 = self.span / self.n, self.n, self.nz, self.h0, self.h1
        sunlight, sky_top, sky_low = (np.asarray(v, F4) for v in (sunlight, sky_top, sky_low))
        jit = np.array(((.125, .625), (.875, .375)), F4)                         # neighbours look at different depths; four together make one clean pixel
        CC, TT = np.zeros_like(D.c), np.ones(D.c.shape[:2] + (1,), F4)
        both = np.stack([self.d, self.tau, self.over, self.under], -1).reshape(-1, 4)

        def go(a, b):
            x, y, z = self_rays = D.rays(a, b)
            sh = x.shape
            hit = z > math.sin(rad(lo))
            idx = np.nonzero(hit.ravel())[0]
            if not len(idx):
                return
            X, Y, Z = x.ravel()[idx], y.ravel()[idx], z.ravel()[idx]
            q = lambda hh: -(R + eye) * Z + np.sqrt(((R + eye) * Z) ** 2 + 2 * R * (hh - eye) + hh * hh - eye * eye)
            t0, t1 = q(h0), q(h1)
            t1 = np.minimum(t1, t0 + (h1 - h0) * 9)
            dt = (t1 - t0) / steps
            r, c = np.divmod(idx, D.w)
            t = t0 + dt * jit[(r + a) % 2, c % 2]
            m = X * s[0] + Y * s[1] + Z * s[2]
            hg = lambda k: (1 - k * k) / (4 * math.pi * (1 + k * k - 2 * k * m) ** 1.5)
            ph = [(.70 * hg(g * .55 ** o) + .30 * hg(-.28 * .6 ** o)) * 4 * math.pi for o in range(3)]
            T, C, dist = np.ones_like(X), np.zeros((len(X), 3), F4), np.zeros_like(X)
            live = np.arange(len(X))
            fade = np.exp(-(t0 / far) ** 1.25)
            for i in range(steps):
                tt = t[live] + dt[live] * i
                px, py = X[live] * tt + wind[0], Y[live] * tt + wind[1]
                hh = Z[live] * tt + eye + (px * px + py * py) / (2 * R)
                w = (hh - h0) / (h1 - h0)
                u, v, k = px / cell - .5, py / cell - .5, np.clip(w, 0, 1) * nz - .5
                iu, iv, ik = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32), np.clip(np.floor(k).astype(np.int32), 0, nz - 2)
                fu, fv, fk = (u - iu)[:, None], (v - iv)[:, None], np.clip(k - ik, 0, 1)[:, None]
                iu, iv = iu % n, iv % n
                iu1, iv1 = (iu + 1) % n, (iv + 1) % n
                rd = lambda K, J, I: both.take((K * n + J) * n + I, 0)
                val = ((rd(ik, iv, iu) * (1 - fu) + rd(ik, iv, iu1) * fu) * (1 - fv) + (rd(ik, iv1, iu) * (1 - fu) + rd(ik, iv1, iu1) * fu) * fv) * (1 - fk) + \
                      ((rd(ik + 1, iv, iu) * (1 - fu) + rd(ik + 1, iv, iu1) * fu) * (1 - fv) + (rd(ik + 1, iv1, iu) * (1 - fu) + rd(ik + 1, iv1, iu1) * fu) * fv) * fk
                d = val[:, 0]
                if mask is not None:
                    d = d * mask(px, py)
                on = np.nonzero(d > .004)[0]
                if not len(on):
                    continue
                f = 96 / detail
                e = look(B, px[on] * f, py[on] * f, hh[on] * f)                    # cauliflower, wispy near the base
                e2 = look(B, px[on] * f * 3.7, py[on] * f * 3.7, hh[on] * f * 3.7)
                e = .70 * e + .30 * e2
                e = e + (1 - 2 * e) * np.clip(.35 - w[on] * 1.6, 0, 1)
                dd = np.clip((d[on] - self.erode * (1 - e)) / (1 - self.erode * (1 - e) + 1e-3), 0, 1)
                val = val[on]
                L = live[on]
                a_ = 1 - np.exp(-dd * self.thick * dt[L])
                tau = val[:, 1]
                sun_ = 0
                for o, (amp, kk) in enumerate(((1, 1), (.52, .26), (.30, .065))):
                    sun_ = sun_ + amp * np.exp(-tau * kk) * ph[o][L]
                sun_ = sun_ * (1 - powder * np.exp(-dd * 6.0 - tau * .8)) * .30
                am = np.exp(-val[:, 2] * .10)[:, None]
                lit = sunlight * sun_[:, None] + sky_top * (.25 + .75 * am) * (.45 + .55 * w[on][:, None]) + sky_low * (np.exp(-val[:, 3] * .16) * .55)[:, None]
                if fire is not None:
                    lit = lit + fire(px[on], py[on], hh[on]) * np.exp(-val[:, 3] * fire_k)[:, None]
                k = T[L] * a_
                C[L] += k[:, None] * lit
                dist[L] += k * tt[on]
                T[L] *= 1 - a_
                if i % 6 == 5:
                    live = live[T[live] > .012]
                    if not len(live):
                        break
            A = 1 - T
            dist = dist / np.maximum(A, 1e-4)
            far_ = np.exp(-(np.where(A > 1e-3, dist, t0) / far) ** 1.25)[:, None]
            hz = haze(X, Y, Z)
            C = C * far_ + hz * A[:, None] * (1 - far_)
            CC[a:b].reshape(-1, 3)[idx], TT[a:b].reshape(-1, 1)[idx] = C, T[:, None]
        D.rows(go, max(lo, 0), hi, 24)
        for A in (CC, TT):
            A[:] = (A + np.roll(A, 1, 1)) / 2
            A[1:] = (A[1:] + A[:-1]) / 2
        D.c = D.c * TT + CC


def veil(D, h, colour, seed=1, scale=1 / 9000., stretch=(1, .22), turn=20, cover=.5, amount=.8, far=90000., octaves=8, wisp=1.0, glow=None, lo=.5):
    """High thin cloud: combed sheets of ice at height h."""
    R, ct, st = 6360e3, math.cos(rad(turn)), math.sin(rad(turn))

    def go(x, y, z, c):
        t = -R * z + np.sqrt((R * z) ** 2 + 2 * R * h + h * h)
        px, py = (x * t).astype(F4), (y * t).astype(F4)
        u, v = (px * ct + py * st) * scale, (py * ct - px * st) * scale
        o = np.zeros_like(u)
        w1 = fbm((u, v, o), .45, 4, .5, seed)
        w2 = fbm((u, v, o + 3), .45, 4, .5, seed + 1)
        a = fbm((u * stretch[1] + .55 * wisp * w1, v * stretch[0] + .30 * wisp * w2, o + 7), 1.1, octaves, .60, seed + 2)
        p = fbm((u, v, o + 11), .33, 4, .55, seed + 3)
        d = sm(.55 - cover, 1.9 - cover, .75 * a + .95 * p + .35) * sm(math.sin(rad(lo)), math.sin(rad(lo + 6)), z)
        k = (np.clip(d * amount, 0, .97) * np.exp(-t / far))[..., None]
        col = colour(x, y, z)
        return c * (1 - k) + col * k
    D.paint(go, lo, 90)


# ---------------------------------------------------------------- pictures
def png(path, a, deep=False):
    """a: rows from the top, 0..1."""
    a = np.clip(a, 0, 1)
    g = np.random.default_rng(1).uniform(-.5, .5, a.shape).astype(F4)               # a grain of noise, so that slow blends do not band
    raw = (a * 255 + .5 + g * .9).clip(0, 255).astype(np.uint8)
    h, w = a.shape[:2]
    rows = raw.reshape(h, -1)
    left = np.zeros_like(rows)
    left[:, 3:] = rows[:, :-3]
    data = np.concatenate([np.ones((h, 1), np.uint8), rows - left], 1).tobytes()
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(data, 6)) + ch(b"IEND", b""))


def film(c, exposure=1.0, sat=1.06, black=.0):
    """Linear light to a picture: shoulder like film, colours keep their hue when bright."""
    c = np.maximum(c * exposure, 0)
    A = np.array(((.842, .0784, .0793), (.0423, .8784, .0793), (.0423, .0784, .8791)), F4)
    m = c @ A.T
    m = np.clip(m * (2.51 * m + .03) / (m * (2.43 * m + .59) + .14), 0, 1)
    B = np.linalg.inv(A).astype(F4)
    m = np.clip(m @ B.T, 0, 1)
    l = (m * rgb(.2126, .7152, .0722)).sum(-1, keepdims=True)
    m = np.clip(l + (m - l) * sat, 0, 1)
    return np.clip(np.where(m <= .0031308, m * 12.92, 1.055 * np.maximum(m, 1e-6) ** (1 / 2.4) - .055) - black, 0, 1) / (1 - black)


def bloom(D, k=.06, r=18, over=1.0):
    """Light that spills over in the lens, from everything brighter than `over`. Wraps round."""
    b = np.maximum(D.c - over, 0)
    b = b / (1 + b * .10)
    q = 4 * max(1, D.w // 4096)
    s = b.reshape(D.h // q, q, D.w // q, q, 3).mean((1, 3))
    f = np.fft.rfft2(s, axes=(0, 1))
    ky, kx = np.fft.fftfreq(s.shape[0])[:, None, None], np.fft.rfftfreq(s.shape[1])[None, :, None]
    rr = r * D.w / 4096 / q
    e = sum(a * np.exp(-2 * (math.pi * rr * m) ** 2 * (kx ** 2 + ky ** 2)) for a, m in ((.5, 1), (.3, 3), (.2, 9)))
    s = np.fft.irfft2(f * e, s.shape[:2], axes=(0, 1)).astype(F4)
    for ax, n in ((0, D.h), (1, D.w)):                                          # back to full size, softly
        t = (np.arange(n) + .5) / q - .5
        i = np.floor(t).astype(int)
        a = (t - i).astype(F4).reshape((-1, 1, 1) if ax == 0 else (1, -1, 1))
        m = s.shape[ax]
        i0, i1 = (np.clip(i, 0, m - 1), np.clip(i + 1, 0, m - 1)) if ax == 0 else (i % m, (i + 1) % m)
        s = np.take(s, i0, ax) * (1 - a) + np.take(s, i1, ax) * a
    D.c += np.maximum(s, 0) * k


# ---------------------------------------------------------------- real things in front of the sky, photographed by Cycles
def studio(name, res=512):
    new_scene(name)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Raw" if "Raw" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    cam = bpy.data.cameras.new("Camera360")
    cam.type = "PANO"
    for o in (cam, getattr(cam, "cycles", None)):                              # the setting moved between Blender versions
        if o is not None and hasattr(o, "panorama_type"):
            try:
                o.panorama_type = "EQUIRECTANGULAR"
            except Exception:
                pass
    cam.clip_start, cam.clip_end = .1, 1e6
    ob = bpy.data.objects.new("Camera360", cam)
    ob.rotation_euler = (math.pi / 2, 0, math.pi)                                # front of the picture is -Y
    sc.collection.objects.link(ob)
    sc.camera = ob
    return sc


W3 = lambda v: np.array((-v[0], -v[1], v[2]), float)                           # dome directions to Blender's: right -X, front -Y


def shoot(D, sc, az0, az1, el0, el1, samples=48):
    """Photograph only this part of the dome. Returns colour, alpha and where it goes."""
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = D.w, D.h, 100
    sc.render.use_border, sc.render.use_crop_to_border = True, True
    sc.render.border_min_x, sc.render.border_max_x = az0 / 360 + .5, az1 / 360 + .5
    sc.render.border_min_y, sc.render.border_max_y = el0 / 180 + .5, el1 / 180 + .5
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    sc.render.image_settings.file_format = "OPEN_EXR"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "32"
    p = os.path.join(bpy.app.tempdir or "/tmp", "shot_%d.exr" % os.getpid())
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    a = np.empty(w * h * 4, F4)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    os.remove(p)
    a = a.reshape(h, w, 4)[::-1]
    x0 = int(round((az0 / 360 + .5) * D.w))
    y0 = int(round((.5 - el1 / 180) * D.h))
    return a, x0, y0


def set_in(D, shot, haze=0.0, tint=(1, 1, 1)):
    """Lay a photographed thing over the dome; haze 0..1: how much of the air behind shows through."""
    a, x0, y0 = shot
    h, w = a.shape[:2]
    X = (np.arange(w) + x0) % D.w
    Y = np.arange(h) + y0
    k = (Y >= 0) & (Y < D.h)
    al = a[k][..., 3:] * (1 - haze)
    D.c[np.ix_(Y[k], X)] = D.c[np.ix_(Y[k], X)] * (1 - al) + a[k][..., :3] * (1 - haze) * rgb(*tint)


def save_sky(D, name, out, exposure=1.0, sat=1.06, glow=None, black=0.0):
    """<name>.png 4096 x 2048 to look at, <name>.hdr half that size to light a scene with; and a scene that shows it."""
    if glow:
        bloom(D, *glow)
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, name + ".png")
    pic = np.zeros_like(D.c)

    def go(a, b):
        pic[a:b] = film(D.c[a:b], exposure, sat, black)
    D.rows(go)
    png(p, pic)
    h, w = D.h // 2, D.w // 2
    s = (D.c.reshape(h, 2, w, 2, 3).mean((1, 3)) * exposure)[::-1]
    im = bpy.data.images.new(name + "_light", w, h, float_buffer=True, alpha=False)
    im.pixels.foreach_set(np.concatenate([np.minimum(s, 60000), np.ones((h, w, 1), F4)], -1).ravel())
    im.filepath_raw, im.file_format = os.path.join(out, name + ".hdr"), "HDR"
    im.save()
    # a scene with the finished sky as its world and the 360 degree camera inside
    sc = studio(name)
    sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y = D.w, D.h
    wd = bpy.data.worlds.new(name)
    wd.use_nodes = True
    sc.world = wd
    t = wd.node_tree
    t.nodes.clear()
    o, b, e = t.nodes.new("ShaderNodeOutputWorld"), t.nodes.new("ShaderNodeBackground"), t.nodes.new("ShaderNodeTexEnvironment")
    m, c = t.nodes.new("ShaderNodeMapping"), t.nodes.new("ShaderNodeTexCoord")
    e.image = bpy.data.images.load(p)
    m.inputs["Rotation"].default_value = (0, 0, math.pi / 2)
    t.links.new(c.outputs["Generated"], m.inputs["Vector"])
    t.links.new(m.outputs[0], e.inputs["Vector"])
    t.links.new(e.outputs[0], b.inputs[0])
    t.links.new(b.outputs[0], o.inputs[0])
    sc.view_settings.view_transform = "Standard"
    log("saved", p)


# ---------------------------------------------------------------- the invaders' ships
def hull(name, sections, mat, seg=40, cap=True):
    """Skin over sections (y, x, z, half width, half height, power, belly): a smooth shell with a keel."""
    bm = bmesh.new()
    rings = []
    for y, x0, z0, a, b, pw, belly in sections:
        r = []
        for k in range(seg):
            t = 2 * math.pi * k / seg
            c, s = math.cos(t), math.sin(t)
            u, v = math.copysign(abs(c) ** (2 / pw), c) * a, math.copysign(abs(s) ** (2 / pw), s) * (b if s > 0 else b * belly)
            r.append(bm.verts.new((x0 + u, y, z0 + v)))
        rings.append(r)
    for p, q in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((p[k], p[(k + 1) % seg], q[(k + 1) % seg], q[k]))
    if cap:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    return hang(name, bm, mat)


def hang(name, bm, mat, smooth_=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth_
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def horn_(name, pts, r, mat, seg=12, flat=.55):
    """A curved, tapering spine through pts."""
    bm = bmesh.new()
    P = [Vector(p) for p in pts]
    n = 18
    C = [Vector([hermite(range(len(P)), [q[i] for q in P], (len(P) - 1) * k / n) for i in range(3)]) for k in range(n + 1)]
    rings, up = [], Vector((0, 0, 1))
    for k, c in enumerate(C):
        d = (C[min(k + 1, n)] - C[max(k - 1, 0)]).normalized()
        u = d.cross(up).normalized() if abs(d.dot(up)) < .98 else Vector((1, 0, 0))
        v = u.cross(d)
        rr = r * max(.02, (1 - k / n) ** .8) * (1 + .12 * math.sin(k * 2.1))
        rings.append([bm.verts.new(c + u * (math.cos(2 * math.pi * j / seg) * rr * flat) + v * (math.sin(2 * math.pi * j / seg) * rr)) for j in range(seg)])
    for p, q in zip(rings, rings[1:]):
        for j in range(seg):
            bm.faces.new((p[j], p[(j + 1) % seg], q[(j + 1) % seg], q[j]))
    return hang(name, bm, mat)


def skin_of_ship(glow=6.0, vein=(1.0, .10, .55), base=(.030, .022, .040)):
    """Dark plated shell; light in the seams between plates and in rows of windows."""
    m = bpy.data.materials.new("ShipShell")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    N = Nodes(t)
    c = N.n("ShaderNodeTexCoord").outputs["Object"]
    warp = N.n("ShaderNodeVectorMath", operation="ADD")
    N.put(warp.inputs[0], N.coords((1.0, .42, 1.6), src=c))
    nn = N.n("ShaderNodeTexNoise")
    N.put(nn.inputs["Vector"], c)
    nn.inputs["Scale"].default_value = .5
    N.put(warp.inputs[1], nn.outputs["Color"])
    big = N.voronoi(.42, "DISTANCE_TO_EDGE", warp.outputs[0])
    small = N.voronoi(1.9, "DISTANCE_TO_EDGE", warp.outputs[0])
    tiny = N.voronoi(7.5, "DISTANCE_TO_EDGE", N.coords((1, .5, 1.8), src=c))
    n1, n2 = N.noise(.55, 5, .6, c), N.noise(5, 5, .6, c)
    col = N.mix(N.step(.3, .7, n1), base, tuple(v * 2.6 for v in base))
    col = N.mix(N.step(.03, .0, small), col, (.004, .003, .005))
    col = N.mix(N.mul(N.step(.55, .8, n2), .4), col, (.11, .08, .10))
    h = N.add(N.mul(N.step(.0, .05, big), .5), N.add(N.mul(N.step(0, .05, small), .16), N.mul(N.step(0, .10, tiny), .035)))
    b, o = N.n("ShaderNodeBsdfPrincipled"), N.n("ShaderNodeOutputMaterial")
    N.put(b.inputs["Base Color"], col)
    b.inputs["Metallic"].default_value = .55
    N.put(b.inputs["Roughness"], N.add(.36, N.mul(n2, .30)))
    bp = N.n("ShaderNodeBump")
    bp.inputs["Distance"].default_value = .22
    N.put(bp.inputs["Height"], h)
    N.t.links.new(bp.outputs[0], b.inputs["Normal"])
    seam = N.mul(N.step(.030, .006, big), N.step(.50, .66, N.noise(.45, 3, .5, c)))
    lamp = N.mul(N.step(.05, .02, N.voronoi(9.0, "F1", N.coords((1, 1, 3.2), src=c))), N.step(.56, .62, N.noise(.9, 3, .5, c)))
    e = N.mix(N.math("MINIMUM", N.add(seam, 0), 1.0), (0, 0, 0), vein)
    e = N.mix(N.math("MINIMUM", lamp, 1.0), e, (1.0, .55, .25))
    N.put(b.inputs["Emission Color"], e)
    b.inputs["Emission Strength"].default_value = glow
    N.t.links.new(b.outputs[0], o.inputs[0])
    return m


def glower(name, col, power):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = power
    return m


def ember(col, power):
    """The heart: hot in the cracks, dark skin between them."""
    m = bpy.data.materials.new("Ember")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    N = Nodes(t)
    c = N.n("ShaderNodeTexCoord").outputs["Object"]
    n = N.noise(.9, 6, .62, c, 1.4)
    crack = N.mx(N.step(.16, .02, N.voronoi(1.15, "DISTANCE_TO_EDGE", N.coords((1, .55, 1), src=c))), N.mul(N.step(.12, .01, N.voronoi(3.1, "DISTANCE_TO_EDGE", N.coords((1, .6, 1), src=c))), .55))
    k = N.mul(N.add(N.mul(crack, .95), .10), N.step(.22, .70, n))
    e = N.mix(N.math("MINIMUM", k, 1.0), tuple(v * .03 for v in col), tuple(min(1, v * .6 + .4) for v in col))
    b, o = N.n("ShaderNodeBsdfPrincipled"), N.n("ShaderNodeOutputMaterial")
    b.inputs["Base Color"].default_value = (.02, .008, .016, 1)
    b.inputs["Roughness"].default_value = .4
    N.put(b.inputs["Emission Color"], e)
    b.inputs["Emission Strength"].default_value = power
    t.links.new(b.outputs[0], o.inputs[0])
    return m


def warship(glow=6.0, vein=(1.0, .10, .55), heart=30.0, seed=1):
    """One invader, about 24 units long, nose toward -Y: arched shell, ribs under it, spines, a burning heart."""
    g = np.random.default_rng(seed)
    sk, ht, hot = skin_of_ship(glow, vein), ember(vein, heart), glower("Drive", vein, heart * .7)
    spine = lambda y: .9 * math.cos(y / 12 * 1.25) - .6
    top = [(y, 0, spine(y), a, b, 2.3, .34) for y, a, b in ((-13, .05, .05), (-12, .42, .26), (-10, 1.15, .62), (-7.5, 2.1, 1.0), (-4.5, 3.05, 1.35), (-1, 3.6, 1.6), (2.5, 3.3, 1.55), (5.5, 2.3, 1.25), (8.5, 1.35, .85), (10.5, .75, .5), (12.0, .30, .25))]
    parts = [hull("Shell", top, sk, 64)]
    for sd in (1, -1):                                                         # wings that sweep back and hook down
        parts.append(hull("Wing", [(y, sd * x, z, a, b, 2.0, .8) for y, x, z, a, b in
                                   ((-5.5, 2.4, .0, .10, .06), (-4, 3.4, -.05, .85, .26), (-2, 4.8, -.25, 1.30, .30), (.5, 6.2, -.75, 1.25, .26), (3, 7.2, -1.5, .85, .20), (5.2, 7.7, -2.3, .42, .13), (7.2, 7.8, -3.0, .05, .04))], sk, 32))
        for i in range(9):                                                     # ribs like fingers round the heart
            y = -5.8 + 1.45 * i
            w = 3.0 * math.sqrt(max(.05, 1 - ((y - .2) / 8.2) ** 2))
            parts.append(horn_("Rib", [(sd * w * .82, y, spine(y) - .15), (sd * w * 1.12, y + .15, spine(y) - 1.35), (sd * w * .72, y + .45, spine(y) - 2.75), (sd * w * .16, y + .9, spine(y) - 3.45)], .24, sk))
        for i in range(4):                                                     # tail blades
            parts.append(horn_("Tail", [(sd * (.4 + .35 * i), 9.0 - .5 * i, spine(9) - .1 * i), (sd * (1.2 + .7 * i), 12.0, .2 - .35 * i), (sd * (1.5 + 1.0 * i), 15.6 - .7 * i, .6 - 1.0 * i)], .30 - .03 * i, sk))
        parts.append(horn_("Tusk", [(sd * .5, -11.2, spine(-11)), (sd * 1.3, -13.4, -1.0), (sd * .9, -15.4, -1.6), (sd * .25, -16.8, -1.3)], .30, sk))
    for i in range(11):                                                        # crest
        y = -8.5 + 1.75 * i
        hgt = 2.4 * math.exp(-((y - 1.0) / 6.0) ** 2) + .5
        parts.append(horn_("Crest", [(0, y, spine(y) + .9), (0, y + .55, spine(y) + 1.0 + hgt * .55), (0, y + 1.6, spine(y) + 1.0 + hgt)], .28, sk, flat=.30))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 1.05, v.co.y * 2.9 + .4, v.co.z * .85 - 1.75))
    parts.append(hang("Heart", bm, ht))
    for i in range(3):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, segments=24, radius1=.34, radius2=.34, depth=.1, cap_ends=True)
        for v in bm.verts:
            v.co = Vector((v.co.x + (i - 1) * .95, 10.6 - abs(i - 1) * .9 + v.co.z, v.co.y * .8 + spine(10)))
        parts.append(hang("Drive", bm, hot))
    e = bpy.data.objects.new("Ship", None)
    bpy.context.scene.collection.objects.link(e)
    for p in parts:
        p.parent = e
    return e


def put_ship(e, az, el, dist, heading, scale=1.0, pitch=0.0, roll=0.0):
    p = W3(toward(az, el)) * dist
    e.location, e.scale = p, (scale,) * 3
    e.rotation_euler = (rad(pitch), rad(roll), rad(180 - heading))


def daylight(sun, col, sky, power=1.0):
    """Sun lamp and an even sky for photographing ships."""
    l = bpy.data.lights.new("Sun", "SUN")
    m = float(np.max(col))
    l.color, l.energy, l.angle = [float(v) / m for v in col], m * power, rad(.5)
    o = bpy.data.objects.new("Sun", l)
    o.rotation_euler = Vector(W3(sun)).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    w = bpy.data.worlds.new("Sky")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*[float(v) for v in sky], 1)
    bpy.context.scene.world = w
    return o


def invader(D, az, el, width, heading, seed=1, glow=20.0, samples=40, heart=90.0):
    """A warship hanging far off in daylight, `width` degrees across."""
    sc = studio("Invader")
    e = warship(glow, heart=heart, seed=seed)
    dist = 24 / (2 * math.tan(rad(width / 2)))
    put_ship(e, az, el, dist, heading, 1.0, 4, 6)
    daylight(D.sun_, D.sunlight * .9, D.ambient)
    return shoot(D, sc, az - width * .8, az + width * .8, max(el - width * .5, -20), el + width * .5, samples)


# ---------------------------------------------------------------- fire and smoke
def plume(D, az, dist, height, r0, drift, colour, fire, seed=1, dense=1.0, haze=0.0, air_=(0, 0, 0), steps=26, spread=.36):
    """A column of smoke: az degrees, dist and height in metres, drift: metres it has blown to the side at the top."""
    B, g = tile_balls(), np.random.default_rng(seed)
    b0 = toward(az, 0) * dist
    side = np.array((b0[1], -b0[0], 0), F4) / dist                             # to the right, seen from the middle
    top = r0 + spread * height
    half = math.degrees(math.atan2(max(abs(drift), 0) + top * 1.6, dist)) + 1
    hi = min(88, math.degrees(math.atan2(height * 1.15, max(dist - top, dist * .3))))
    off = g.uniform(0, 96, 3)
    col, fire, air_ = (np.asarray(v, F4) for v in (colour, fire, air_))

    def dens(px, py, pz, fine=True):
        k = np.clip(pz / height, 0, 1.2)
        lean = drift * k ** 1.35
        wob = .16 * (r0 + spread * pz) * (np.sin(pz / height * 7 + seed) + .5 * np.sin(pz / height * 17 + seed * 2.3))
        cx, cy = b0[0] + side[0] * (lean + wob), b0[1] + side[1] * (lean + wob)
        r = r0 * (.75 + .25 * np.exp(-pz / (r0 * 2))) + spread * pz * (1 - .25 * k)
        d = np.hypot(px - cx, py - cy) / r
        f = 96 / (3.4 * (r0 + .20 * height))
        e = look(B, px * f + off[0], py * f + off[1], pz * f * .8 + off[2])
        if fine:
            e = .60 * e + .28 * look(B, px * f * 2.9 + off[1], py * f * 2.9, pz * f * 2.6) + .12 * look(B, px * f * 8.3, py * f * 8.3 + off[2], pz * f * 7.7)
        v = 1.0 - d + (e - .50) * 2.5
        return np.clip(v * 2.2, 0, 1) * (1 - sm(.38, 1.05, k + .45 * (e - .5))) ** 1.3 * sm(-20, 30, pz)

    def go(a, b):
        x, y, z = D.rays(a, b)
        da = np.degrees(np.arctan2(x, y)) - az
        da = (da + 180) % 360 - 180
        idx = np.nonzero((np.abs(da) < half).ravel())[0]
        if not len(idx):
            return
        X, Y, Z = x.ravel()[idx], y.ravel()[idx], z.ravel()[idx]
        flat_ = np.maximum(np.hypot(X, Y), .05)
        t0, t1 = (dist - top * 1.15) / flat_, (dist + top * 1.15) / flat_
        dt = (t1 - t0) / steps
        r, c = np.divmod(idx, D.w)
        t = t0 + dt * np.array(((.125, .625), (.875, .375)), F4)[(r + a) % 2, c % 2]
        T, C = np.ones_like(X), np.zeros((len(X), 3), F4)
        for i in range(steps):
            tt = t + dt * i
            px, py, pz = X * tt, Y * tt, Z * tt
            v = dens(px, py, pz)
            on = np.nonzero(v > .01)[0]
            if not len(on):
                continue
            q = (px[on], py[on], pz[on])
            s_ = .05 * height + r0 * .5
            below = dens(q[0], q[1], np.maximum(q[2] - s_, 0), False) + dens(q[0], q[1], np.maximum(q[2] - 2.2 * s_, 0), False)
            above = dens(q[0], q[1], q[2] + s_, False) + .6 * dens(q[0] - side[0] * s_, q[1] - side[1] * s_, q[2] + s_ * .6, False)
            a_ = 1 - np.exp(-v[on] * dense * dt[on] / (r0 * .55 + .10 * height))
            glow = np.exp(-q[2] / (height * .055)) + .085 * np.exp(-q[2] / (height * .40)) * np.exp(-below * .9)
            lit = col * (.18 + .82 * np.exp(-above * 1.1))[:, None] + fire * glow[:, None]
            C[on] += (T[on] * a_)[:, None] * lit
            T[on] *= 1 - a_
        A = (1 - T)[:, None]
        C = C * (1 - haze) + air_ * A * haze
        f = D.c[a:b].reshape(-1, 3)
        f[idx] = f[idx] * (1 - A) + C
        D.c[a:b] = f.reshape(b - a, D.w, 3)
    D.rows(go, -3, hi, 24)


# ---------------------------------------------------------------- suns, worlds, northern lights
def sundisk(D, d, size, colour, power=60.0, halo=((1.1, .10), (5.0, .02)), wave=None, edge=.03):
    """A sun of `size` degrees radius. wave(yaw, el) -> degrees it is pushed about by hot air."""
    col = np.asarray(colour, F4)

    def go(x, y, z, c):
        if wave is not None:
            el, yw = np.arcsin(z), np.arctan2(x, y)
            u, v = wave(np.degrees(yw), np.degrees(el))
            el, yw = el + np.radians(v), yw + np.radians(u)
            x, y, z = np.cos(el) * np.sin(yw), np.cos(el) * np.cos(yw), np.sin(el)
        a = np.degrees(np.arccos(np.clip(dots(x, y, z, d), -1, 1)))
        limb = np.sqrt(np.clip(1 - (a / size) ** 2, 0, 1)) * .62 + .38
        disc = sm(size * (1 + edge), size * (1 - edge), a)
        k = power * disc * limb * (z > -.02)
        far = np.maximum(a - size, 0)
        h = sum(p * np.exp(-far / s) for s, p in halo) * (1 - disc)
        return c + col * (k + h * power)[..., None]
    D.paint(go)


def globe(D, centre, radius, skin, light, air_=None, rim=.02, rings=None, haze=0.0, haze_col=(0, 0, 0), dark=.004):
    """A world in the sky. centre: direction; radius: degrees. skin(nx, ny, nz) -> colour, shine.
    rings: (tilt axis, inner, outer, fn(r) -> colour, opacity), in radii."""
    c = np.asarray(centre, F4)
    dist = 1 / math.sin(rad(radius))
    L = np.asarray(light, F4)
    L = L / np.linalg.norm(L)
    P0 = c * dist

    def go(x, y, z, old):
        b = dots(x, y, z, P0)
        h2 = dist * dist - b * b                                                 # squared distance of the ray from the middle
        near = (b > 0) & (h2 < ((rings[2] if rings else 1 + rim * 9) ** 2))
        if not near.any():
            return old
        i = np.nonzero(near.ravel())[0]
        X, Y, Z = x.ravel()[i], y.ravel()[i], z.ravel()[i]
        b, h2 = b.ravel()[i], h2.ravel()[i]
        o = old.reshape(-1, 3)[i].copy()
        h = np.sqrt(np.maximum(h2, 0))
        pix = 2 * math.pi / D.w * dist * 1.2
        solid = np.clip((1 - h) / pix + .5, 0, 1)
        t = b - np.sqrt(np.maximum(1 - h2, 0))
        N = np.stack([X * t - P0[0], Y * t - P0[1], Z * t - P0[2]], -1)
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
        out = o
        on = np.nonzero(solid > 0)[0]
        if len(on):
            n = N[on]
            nl = n @ L
            col, shine = skin(n[:, 0], n[:, 1], n[:, 2])
            V = -np.stack([X[on], Y[on], Z[on]], -1)
            day = sm(-.10, .25, nl)[:, None] * np.clip(nl * 1.15 + .12, 0, None)[:, None]
            if rings:                                                              # the rings throw a shadow on the world
                ax, r0, r1, fn = rings
                ax = np.asarray(ax, F4)
                den = L @ ax
                tt = -(n @ ax) / (den if abs(den) > 1e-3 else 1e-3)
                q = n + L * tt[:, None]
                rr = np.linalg.norm(q, axis=1)
                day = day * (1 - (np.where((tt > 0) & (rr > r0) & (rr < r1), fn(rr)[1], 0) * .60)[:, None])
            H = V + L
            H = H / np.maximum(np.linalg.norm(H, axis=1, keepdims=True), 1e-6)
            spec = np.clip((n * H).sum(1), 0, 1) ** 90 * shine * 1.6 + np.clip((n * H).sum(1), 0, 1) ** 14 * shine * .10
            s = col * (day + dark) + spec[:, None] * rgb(1, .93, .82) * day
            if air_ is not None:
                f = (1 - np.clip((n * V).sum(1), 0, 1))
                s = s * (1 - .55 * f[:, None] ** 2.2) + np.asarray(air_, F4) * ((.035 + 1.0 * f ** 3.6) * sm(-.25, .35, nl))[:, None]
            k = solid[on][:, None]
            out[on] = o[on] * (1 - k) + s * k
        if air_ is not None:                                                    # air seen edge on, past the horizon
            q = np.stack([X * b - P0[0], Y * b - P0[1], Z * b - P0[2]], -1)
            q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
            nl = sm(-.30, .45, q @ L)
            e = np.maximum(h - 1, 0) / rim
            g = (1.05 * np.exp(-e * 1.5) + .22 * np.exp(-e * .5)) * nl * (1 - solid)
            out += np.asarray(air_, F4) * g[:, None]
        if rings:
            ax, r0, r1, fn = rings
            ax = np.asarray(ax, F4)
            den = X * ax[0] + Y * ax[1] + Z * ax[2]
            tr = float(P0 @ ax) / np.where(np.abs(den) < 1e-5, 1e-5, den)
            q = np.stack([X * tr - P0[0], Y * tr - P0[1], Z * tr - P0[2]], -1)
            rr = np.linalg.norm(q, axis=1)
            col, op = fn(rr)
            op = np.where((tr > 0) & (rr > r0) & (rr < r1), op, 0)
            qb = q @ L                                                          # the world's shadow lies across the rings
            sh = np.where(qb < 0, sm(.90, 1.10, np.sqrt(np.maximum(rr * rr - qb * qb, 0))), 1)
            hid = (tr > t) & (solid > .5)
            op = np.where(hid, 0, op) * np.where((tr > t) & (solid > 0), 1 - solid, 1)
            v = np.stack([X, Y, Z], -1)
            through = .72 + .28 * np.clip(np.sign(den * (L @ ax)) * -1, 0, 1)      # lit side or the light coming through
            out = out * (1 - op[:, None]) + (col * (sh * through)[:, None] * 1.1) * op[:, None]
        hz = np.asarray(haze_col(X, Y, Z) if callable(haze_col) else haze_col, F4)
        base = old.reshape(-1, 3)[i]
        res = old.reshape(-1, 3).copy()
        res[i] = base + (out - base) * (1 - haze) if haze else out
        return res.reshape(old.shape)
    D.paint(go)


def aurora(D, seed=3, colours=((.10, 1.0, .45), (.10, .55, .95), (.55, .18, .85)), power=.5, scale=1 / 520e3, width=.035, bands=2, lo=4, steps=44, where=None):
    """Curtains of light, 100 to 280 km up: thin folded sheets, with rays that run along the field of the world."""
    R = 6360e3
    c0, c1, c2 = (np.asarray(c, F4) for c in colours)

    def go(x, y, z, c):
        i = np.nonzero((z > math.sin(rad(lo))).ravel())[0]
        if not len(i):
            return c
        X, Y, Z = x.ravel()[i], y.ravel()[i], z.ravel()[i]
        out = np.zeros((len(X), 3), F4)
        hs = 100e3 + 190e3 * (np.arange(steps) + .5) ** 1.35 / steps ** 1.35
        dh = np.gradient(hs)
        for h, d in zip(hs, dh):
            t = -R * Z + np.sqrt((R * Z) ** 2 + 2 * R * h + h * h)
            u, v = X * t * scale, (Y * t - .28 * (h - 100e3)) * scale             # rays lean with the field
            o = np.zeros_like(u)
            I = 0
            for b in range(bands):
                f = fbm((u * .55 + 3.7 * b, v * 1.15 + 1.9 * b, o), .62, 3, .46, seed + b)
                f = f + .055 * fbm((u, v, o + b), 5.5, 2, .5, seed + 5)
                ray = .45 + .85 * np.clip(fbm((u, v, o + 5), 26, 3, .62, seed + 9) + .25, 0, 1.4)
                gaps = sm(-.35, .55, fbm((u, v, o + 9 + b), .8, 3, .5, seed + 7))
                fold = np.exp(-(f / width) ** 2) + .16 * np.exp(-(np.abs(f) / (width * 4)))
                I = I + fold * ray * gaps
            e = (h - 100e3) / 1e3
            p = sm(0, 5, e) * (np.exp(-e / 30) + .22 * np.exp(-e / 85))
            k = sm(18, 75, e)
            col = c0 * (1 - k) + (c1 * (1 - sm(70, 150, e)) + c2 * sm(70, 150, e)) * k
            out += (I * p * d / 1e3 / 30 / np.maximum(Z, .16))[:, None] * col
        out *= (np.exp(-.05 / np.maximum(Z, .02)) * power * sm(math.sin(rad(lo)), math.sin(rad(lo + 9)), Z))[:, None]
        if where is not None:
            out *= where(X, Y, Z)[:, None]
        f = c.reshape(-1, 3).copy()
        f[i] += out
        return f.reshape(c.shape)
    D.paint(go, lo, 90)
