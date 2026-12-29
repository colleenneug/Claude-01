# needs: stone
# ============================================================================
#  ROCK STEPS  (id: rock_steps)   3.6 m wide, climbs 4 m over 11 m
#  A rough stair hacked into living rock: uneven treads worn hollow in the
#  middle, broken edges, a shoulder of raw stone on both sides split by cracks,
#  loose gravel. The low end is at the front.   Bone: root
# ============================================================================
ID = "rock_steps"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, L, H, N = 3.6, 11.0, 4.0, 16
XI = 1.40                                                                     # where the treads meet the shoulders
_g = np.random.default_rng(31)
_r = _g.uniform(.72, 1.30, N)
RISE = np.cumsum(_r / _r.sum() * H)                                           # height of every tread
_d = _g.uniform(.72, 1.28, N)
NOSE = L / 2 - .12 - np.r_[0, np.cumsum(_d / _d.sum() * (L - .12))[:-1]]      # its front edge


TOPS = []                                                                     # the finished treads, for things to lie on


def noise_(P, scale, octaves=3, seed=1):
    return fbm(np.asarray(P, float) / scale + 5.7 * seed, octaves, seed) * 2


def tread_at(f):
    i = int(np.sum(NOSE >= f)) - 1
    return 0.0 if i < 0 else float(RISE[i])


def slope(f):
    """The line of the stair, without its steps."""
    return np.interp(-np.asarray(f, float), np.r_[-L / 2, -NOSE, L / 2], np.r_[0, RISE, H])


def grid(M, P, look, mat="rock", wear=None, cuts=()):
    """Grid of real places [i][j] as one surface facing `look`; cuts: columns where the picture is split."""
    P = np.asarray(P, float)
    a, b = P.shape[:2]
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]
    v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]
    F, uv = [], []
    Q = P.reshape(-1, 3)
    for i in range(a - 1):
        k = sum(i >= c for c in cuts)
        for j in range(b - 1):
            q = [i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j]
            F.append(q)
            uv.append([(u[w // b] * K, (v[w % b] + 30 * k) * K) for w in q])
    n = np.array([np.cross(Q[f[1]] - Q[f[0]], Q[f[2]] - Q[f[0]]) for f in F])
    if (n @ np.array(look, float)).sum() > 0:                                 # places are left-handed next to Blender's axes
        F, uv = [f[::-1] for f in F], [w[::-1] for w in uv]
    M.add([g3(*p) for p in Q], F, uv, mat, RT, wear=None if wear is None else list(np.asarray(wear, float).ravel()))


def step(M, i):
    g = np.random.default_rng(500 + i)
    z, z0 = RISE[i], RISE[i - 1] if i else 0.0
    f0 = NOSE[i]
    f1 = (NOSE[i + 1] if i + 1 < N else -L / 2 + .06) - .22
    xs = list(np.linspace(-XI - .10, XI + .10, 58))
    joints = sorted(g.uniform(-1.0, 1.0, int(g.integers(1, 4))))
    joints = [j for k, j in enumerate(joints) if k == 0 or j - joints[k - 1] > .35]
    for j in joints:                                                          # a crack runs through the whole step here
        xs = [x for x in xs if abs(x - j) > .030] + [j - .014, j - .005, j + .005, j + .014]
    x = np.array(sorted(xs))
    blk = np.searchsorted(joints, x)
    lift, push, lean = g.normal(0, .016, 9)[blk], g.normal(0, .045, 9)[blk], g.normal(0, .016, 9)[blk]
    gap = np.zeros_like(x)
    for j in joints:
        gap = np.maximum(gap, np.exp(-((x - j) / .008) ** 2))
    line = np.stack([x, np.full_like(x, f0), np.full_like(x, z)], 1)
    edge = push + .075 * noise_(line, .75, 3, 3 + i) + .030 * noise_(line, .20, 3, 40 + i)
    chip, drop = np.zeros_like(x), np.zeros_like(x)
    for _ in range(int(g.integers(3, 6))):                                    # pieces broken out of the front edge
        c, w, d = g.uniform(-1.3, 1.3), g.uniform(.10, .34), g.uniform(.06, .22)
        t = np.clip(1 - np.abs((x - c) / w + .3 * noise_(line, .15, 2, 60)) ** 1.6, 0, 1) ** .55
        chip, drop = np.maximum(chip, d * t), np.maximum(drop, min(.8 * (z - z0), g.uniform(.05, .16)) * t)
    worn = .030 * np.exp(-(x / .62) ** 2) * g.uniform(.7, 1.3)
    rows, wear = [], []
    rz = z - z0
    under = [-.10, .0, .12, .28, .46, .64, .80, .90]
    for t in under:                                                           # the riser, hacked rough
        q = np.stack([x, f0 + edge, np.full_like(x, z0 + rz * t)], 1)
        out = .040 * noise_(q * (1, 1, 1.6), .36, 4, 9) + .050 * (np.clip(np.abs(noise_(q, .55, 2, 13)) * 3.2, 0, 1) - .6)
        lim = np.clip((z0 + rz * t - (z - drop - .02)) / .05, 0, 1)
        q[:, 1] += out + .055 * (1 - max(t, 0)) - chip * lim - gap * .07
        q[:, 2] += lift * max(t, 0) - lim * np.clip(z0 + rz * t - (z - drop - .012), 0, 1)
        rows.append(q), wear.append(np.full_like(x, .15 + .5 * (t > .85)))
    depth = f0 - f1
    for d, dz, w_ in ((.0, -.030, 1), (-.020, -.008, 1), (-.060, .0, .8), (-.14, .0, .3), (-.24, .0, 0), (-.36, 0, 0), (-.50, 0, 0), (-.66, 0, 0), (-.82, 0, 0), (-1.0, 0, 0)):
        k = -d if d > -.2 else -d * depth
        q = np.stack([x, f0 + edge * np.exp(-k / .25) - k - chip * np.clip(1 - k / .30, 0, 1), np.full_like(x, z + dz)], 1)
        n = .020 * noise_(q, .60, 4, 21) + .013 * noise_(q, .16, 3, 22)
        q[:, 2] += lift + n + lean * k - worn * np.exp(-((k - .16) / .34) ** 2) - drop * np.clip(1 - k / .10, 0, 1) * (chip > .01) * .0 - gap * .075
        rows.append(q), wear.append(np.full_like(x, w_))
    P = np.stack(rows, 1)
    P[..., 1], P[..., 2] = np.maximum(P[..., 1], -L / 2), np.maximum(P[..., 2], 0)
    TOPS.append(P[:, len(under) + 1:].reshape(-1, 3))
    grid(M, P, (0, .5, .8), wear=np.stack(wear, 1))


def shoulder(M, side):
    """Raw rock left standing beside the stair: level beds broken into blocks, from inside the treads over the top and down to the ground outside."""
    g = np.random.default_rng(71 + side)
    f = np.linspace(L / 2, -L / 2, 200)
    ends = [L / 2]                                                            # where one block stops and the next begins
    while ends[-1] > -L / 2 + .35:
        ends.append(ends[-1] - g.uniform(.42, 1.35))
    ends[-1] = -L / 2 - .02
    for e in ends[1:-1]:                                                      # finer there, so that the joints stay sharp
        f = np.r_[f[np.abs(f - e) > .034], e + .030, e + .010, e - .010, e - .030]
    f = np.sort(f)[::-1]
    n = len(f)
    level = [min(H, float(slope(b)) + g.uniform(.02, .40)) for b in ends[1:]]
    push = [g.uniform(-.055, .045) for _ in level]
    tilt = [g.uniform(-.07, .07) for _ in level]
    knots = [k for a, b in zip(ends, ends[1:]) for k in (-(a - .018), -(b + .018))]
    mids = [(a + b) / 2 for a, b in zip(ends, ends[1:])]
    P0 = np.stack([np.full(n, side * 3.0), f, f * 0], 1)
    top = np.interp(-f, knots, [v + t * (c - m) for v, t, a, b, m in zip(level, tilt, ends, ends[1:], mids) for c in (a, b)])
    top = np.minimum(top + .035 * noise_(P0, .38, 3, 85 + side), H)
    out_ = np.interp(-f, knots, [q for q in push for _ in (0, 1)])
    end = np.clip((L / 2 - f) / .9, 0, 1) ** .5
    top = np.maximum(top * end, .06)
    low = np.minimum(np.array([tread_at(v) for v in f]) - .16, top - .10)
    secs = []
    inner, outer = 10, 40
    for t in np.linspace(0, 1, inner):                                        # inside face
        secs.append(np.stack([np.full(n, XI - .02 + .08 * t ** 1.5), f, low + (top - low) * t], 1))
    for x, dz in ((XI + .13, .010), (XI + .20, .0), (XI + .245, -.035)):
        secs.append(np.stack([np.full(n, x), f, top + dz * np.minimum(1, top / .3)], 1))
    for t in np.linspace(0, 1, outer)[1:]:
        secs.append(np.stack([np.full(n, XI + .255 + .060 * t), f, (top - .035 * np.minimum(1, top / .3)) * (1 - t)], 1))
    P = np.stack(secs, 1)
    Q = P.reshape(-1, 3) * (side, 1, 1)
    shp = P.shape[:2]
    k = np.arange(P.shape[1])
    toward = np.interp(k, [0, inner - 1, inner + 1, inner + 3, P.shape[1] - 1], [-1, -.8, 0, 1, 1])[None, :]
    bed = (ledges(Q[:, 2] + .045 * noise_(Q, 1.6, 2, 91), .30, 5 + side, 7.0) - .5).reshape(shp)
    big, fine = noise_(Q, .75, 3, 93).reshape(shp), noise_(Q, .20, 4, 94).reshape(shp)
    split = np.clip(np.abs(noise_(Q * (1, 1, 2.2), .80, 2, 95)).reshape(shp) * 5, 0, 1) - .6
    d = .135 * bed + .045 * big + .026 * fine + .060 * split + out_[:, None]
    crack = np.zeros(shp)
    for i, e in enumerate(ends[1:-1]):                                        # joints between the blocks, some wide open
        q = P[..., 1] - e - .05 * noise_(Q * (0, 0, 1), .5, 3, 99 + i).reshape(shp) * np.clip((top[:, None] - P[..., 2]) * 3, 0, 1)
        crack = np.maximum(crack, np.exp(-(q / g.uniform(.014, .030)) ** 2) * np.clip(1.15 - (top[:, None] - P[..., 2]) / g.uniform(1.0, 3.5), 0, 1))
    for i in range(5):                                                        # and a few that run aslant
        c, lean, w = g.uniform(-L / 2 + .5, L / 2 - 2.0), g.choice([-1, 1]) * g.uniform(.35, .8), g.uniform(.020, .034)
        q = P[..., 1] - c - lean * (P[..., 2] - slope(c)) - .12 * noise_(Q * (0, 0, 1), .45, 3, 140 + i).reshape(shp)
        crack = np.maximum(crack, np.exp(-(q / w) ** 2) * g.uniform(.5, .9))
    P[..., 0] += toward * d * np.where(toward < 0, .55, 1) - toward * crack * .12
    P[..., 2] += (1 - np.abs(toward)) * (.05 * big + .02 * fine - crack * .16)
    P[..., 2] = np.clip(P[..., 2], 0, H)
    P[:, -1, 2] = 0
    b = np.clip(1 - (f + L / 2) / .16, 0, 1)[:, None]                         # turns the corner at the back
    P[..., 0] -= b * np.clip(toward, 0, 1) * .10
    P[..., 0] = np.minimum(P[..., 0], W / 2) * side
    j = np.argsort(P[-1, inner + 3:, 2])
    CORNER[side] = (P[-1, inner + 3:, 2][j], np.abs(P[-1, inner + 3:, 0][j]))
    grid(M, P, (side, 0, .4), wear=np.repeat(np.interp(k, [0, inner - 2, inner, inner + 2, inner + 5, P.shape[1] - 1], [0, .4, 1, 1, .2, 0])[None, :], n, 0), cuts=[int(n * q) for q in (.36, .62, .82)])


CORNER = {}


def back(M):
    """The cut end, where the stair runs on into the hill."""
    xs, zs = np.linspace(-W / 2 + .06, W / 2 - .06, 34), np.linspace(0, 1, 34)
    top = np.interp(np.abs(xs), [0, XI, XI + .06, W / 2], [H - .05, H - .05, H - .06, H - .16])
    P = np.array([[(x, -L / 2, t * z) for z in zs] for x, t in zip(xs, top)])
    Q = P.reshape(-1, 3)
    d = (.09 * (ledges(Q[:, 2] + .16 * noise_(Q, 2.2, 2, 91), .34, 9, 5.0) - .5) + .05 * noise_(Q, .8, 3, 97) + .02 * noise_(Q, .2, 3, 98)).reshape(P.shape[:2])
    P[..., 1] += .07 - d
    P[..., 1] = np.maximum(P[..., 1], -L / 2)
    P[:, -1, 1] = -L / 2 + .16
    for s in (-1, 1):                                                         # stay inside the corners the sides make
        m = P[..., 0] * s > 0
        P[..., 0][m] = s * np.minimum(np.abs(P[..., 0][m]), np.interp(P[..., 2][m], *CORNER[s]) - .015)
    grid(M, P, (0, -1, 0))


def loose(M, S):
    g = np.random.default_rng(12)
    for x, i, back_, s, sd in ((-1.08, 1, .30, .30, 3), (1.16, 3, .34, .24, 9), (-1.18, 6, .28, .22, 14), (1.02, 8, .40, .34, 21), (-.92, 11, .36, .20, 27), (1.20, 13, .30, .26, 33), (-1.14, 14, .34, .28, 41)):
        boulder(M, (x, NOSE[i] - back_, RISE[i] + s * .22), s, sd)
    def on_tread(g):
        i = int(g.integers(0, N))
        deep = (NOSE[i] - NOSE[i + 1]) if i + 1 < N else NOSE[i] + L / 2
        x = float(np.clip(g.normal(0, 1.0) + .7 * g.choice([-1, 1]), -1.34, 1.34))
        k = deep * (.12 + .80 * g.uniform() ** .55)                           # it gathers at the foot of the next step
        q = TOPS[i][int(np.argmin((TOPS[i][:, 0] - x) ** 2 + (TOPS[i][:, 1] - NOSE[i] + k) ** 2))]
        return (float(q[0]), float(q[1]), float(q[2]) + .007)
    talus(M, 420, on_tread, (.022, .110), seed=7)


def _stone(G):
    """Weathered stone: level beds, broken faces, a few long cracks, grit in the corners, dark streaks where water ran."""
    def fn(N):
        a, b, k = G["rock"]
        n1, n2, n3 = N.noise(7, 7, .64, dist=.4), N.noise(34, 7, .66), N.noise(150, 5, .65)
        beds = N.noise(1, 5, .60, N.coords((1.2, 1.2, 26)), .30)
        col = N.mix(N.step(.30, .68, n1), a, b)
        col = N.mix(N.mul(N.step(.44, .60, beds), .50), col, tuple(min(1, q * 1.38) for q in b))
        col = N.mix(N.mul(N.step(.60, .72, beds), .55), col, k)
        col = N.mix(N.mul(N.step(.50, .70, n2), .42), col, k)
        col = N.mix(N.mul(N.step(.53, .66, N.geo.outputs["Pointiness"]), .50), col, tuple(min(1, q * 1.6) for q in b))
        col = N.mix(N.mul(N.mul(N.attr("wear"), N.step(.4, .6, n2)), .40), col, tuple(min(1, q * 1.5) for q in b))
        ridge = lambda sc, s: N.math("ABSOLUTE", N.sub(N.noise(sc, 7, .62, N.coords((1, 1, .45), (0, 24, 11 * s))), .5))
        crack = N.mul(N.step(.0042, .0010, ridge(2.6, 1)), N.step(.46, .56, N.noise(2.2, 3)))
        col = N.mix(N.mul(crack, .85), col, tuple(q * .5 for q in k))
        run = N.mul(N.step(.50, .70, N.noise(1, 5, .62, N.coords((22, 22, 1.4)), .3)), N.step(.40, .62, N.noise(2.4, 4, .6)))
        up = N.xyz(N.geo.outputs["Normal"])[2]
        col = N.mix(N.mul(N.mul(run, N.step(.55, .15, up)), .50), col, tuple(q * .85 for q in k))
        grit = N.mul(N.step(.35, .75, up), N.mul(N.step(.95, .50, N.ao(.06)), N.step(.30, .62, n2)))
        grit = N.mx(grit, N.mul(N.mul(N.step(.70, .95, up), N.step(.52, .70, n1)), .45))
        col = N.mix(N.mul(grit, .80), col, N.mix(n3, G["dustcol"], tuple(q * .72 for q in G["dustcol"])))
        col = N.mix(N.mul(N.step(.70, .30, N.ao(.10)), .55), col, tuple(q * .55 for q in k))
        (f1, t1), (f2, t2) = cleave(N, G["facet"], .40), cleave(N, G["facet"] * .31, .30)
        h = N.add(N.add(f1, N.mul(f2, .7)), N.add(N.mul(n1, .0032), N.add(N.mul(n2, .0030), N.add(N.mul(n3, .0009), N.mul(crack, -.0060)))))
        h = N.lerp(N.mul(grit, .75), h, N.add(.0030, N.mul(n3, .0016)))
        col = N.mix(N.mul(N.step(.25, 1.0, t1), .16), col, k)
        return dict(color=col, rough=N.add(.74, N.mul(n2, .22)), metal=0.0, height=h, round=.0018)
    return fn


def build_rock_steps():
    TOPS.clear()
    NATURE["rock"] = _stone
    def stairs(M, S):
        for i in range(N):
            step(M, i)
        loose(M, S)

    def sides(M, S):
        shoulder(M, 1), shoulder(M, -1), back(M)
    return build_place("Rock Steps", 5.2, {"rock_steps_treads": stairs, "rock_steps_sides": sides}, res=360, use=("rock",),
                       rock=((.142, .104, .078), (.240, .184, .138), (.060, .044, .036)), facet=.42, dustcol=(.400, .265, .140))


if __name__ == "__main__":
    finish(build_rock_steps(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
