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
    grid(M, np.stack(rows, 1), (0, .5, .8), wear=np.stack(wear, 1))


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
    grid(M, P, (side, 0, .4), wear=np.repeat(np.interp(k, [0, inner - 2, inner, inner + 2, inner + 5, P.shape[1] - 1], [0, .4, 1, 1, .2, 0])[None, :], n, 0), cuts=[int(n * q) for q in (.36, .62, .82)])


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
        return (x, NOSE[i] - k, RISE[i] + .004)
    talus(M, 330, on_tread, (.020, .105), seed=7)


def build_rock_steps():
    def stairs(M, S):
        for i in range(N):
            step(M, i)
        loose(M, S)

    def sides(M, S):
        shoulder(M, 1), shoulder(M, -1), back(M)
    return build_place("Rock Steps", 5.2, {"rock_steps_treads": stairs, "rock_steps_sides": sides}, res=360, use=("rock",),
                       rock=((.150, .112, .082), (.262, .205, .152), (.062, .046, .036)), facet=.085, strata=.45, cracks=1, varnish=(.35, (.085, .062, .050)), dusty=.24, dustcol=(.42, .29, .165), dirt=(.13, .095, .070))


if __name__ == "__main__":
    finish(build_rock_steps(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
