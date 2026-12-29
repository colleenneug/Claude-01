# ============================================================================
#  SAND DUNE  (id: sand_dune)   30 m long, 10 m wide, 3 m high
#  One wind-built dune: long gentle back, steep face to the front, a crest that
#  winds along the top, ripples over all of it, dark rocks half buried. The edge
#  runs out flat to the ground.   Bone: root
# ============================================================================
ID = "sand_dune"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
LX, LF, LZ = 30.0, 10.0, 3.0
NX, NA, NB = 300, 74, 88                                                      # squares: along, down the front, down the back
SIZE = 14.0
ROCKS = [(-6.4, 3.05, 1.55, 3), (-7.9, 3.75, .80, 8), (-5.1, 3.95, .55, 14), (3.3, 2.75, 1.05, 21), (4.3, 3.35, .50, 5), (9.6, 1.9, 1.25, 33), (8.6, -2.6, .95, 40), (-1.4, -3.4, 1.35, 52), (-2.7, -3.9, .60, 61), (-11.2, -.9, .90, 70)]


def n2(x, f, scale, octaves=3, seed=1):
    """Smooth noise over the ground, about -1 .. 1; scale: size of its lumps in metres."""
    x, f = np.broadcast_arrays(np.asarray(x, float), np.asarray(f, float))
    P = np.stack([x.ravel() / scale + 7.3 * seed, f.ravel() / scale - 3.1 * seed, np.full(x.size, 1.7 * seed)], 1)
    return fbm(P, octaves, seed).reshape(x.shape) * 2


def lie_of_the_land():
    """Both faces of the dune as grids of points: [along x][crest -> foot]."""
    u = np.linspace(-1, 1, NX + 1)
    x = u * LX / 2
    H = np.clip(1 - np.abs(u + .06 * np.sin(u * 2.2)) ** 2.3, 0, 1) ** .95 * (1 + .055 * n2(x, 0 * x, 5.0, 2, 3)) * LZ
    crest = .50 + 1.45 * np.sin(x * .235 + .5) + .26 * np.sin(x * .52 + 2.0) + .10 * n2(x, 0 * x, 1.6, 2, 5)
    wide = np.clip(1 - np.abs(u) ** 2.7, 0, 1) ** .62
    crest = crest * wide
    out = []
    for side, n in ((1, NA), (-1, NB)):
        foot = side * (LF / 2) * (wide * (.93 + .07 * n2(x, 0 * x + side * 9, 4.0, 3, 7 + side)) + .012)
        t = np.linspace(0, 1, n + 1) ** (1.08 if side > 0 else 1.0)
        T = t[None, :]
        F = crest[:, None] + (foot - crest)[:, None] * T
        X = np.repeat(x[:, None], n + 1, 1)
        if side > 0:                                                          # steep face: straight, easing out at the foot
            g = .82 * (1 - T) ** 1.12 + .18 * (1 - T) ** 2.6
        else:                                                                 # wind side: rounds over toward the crest
            g = .42 * (.5 + .5 * np.cos(np.pi * T)) + .58 * (1 - T) ** 1.12
        Z = H[:, None] * g
        m = np.clip(Z / .35, 0, 1) * np.clip(1.25 - np.abs(u)[:, None] ** 8, 0, 1)
        Z = Z + m * .16 * n2(X, F, 3.2, 3, 11) * np.clip(T * 5, 0, 1)
        if side > 0:                                                          # tongues of sand that slid down
            s = n2(X, F * .16, .95, 3, 17)
            Z = Z + m * .085 * np.clip(s, -.5, .8) * np.sin(np.pi * np.clip(T, 0, 1)) ** .8
        d = np.abs(F - crest[:, None])
        ph = d / .43 + 1.15 * n2(X, F, 2.6, 3, 23) + .30 * n2(X, F, .8, 2, 29)
        q = ph % 1
        saw = np.where(q < .66, (q / .66) ** 1.3, ((1 - q) / .34) ** 1.1) - .5
        calm = np.clip(.62 + .85 * n2(X, F, 2.2, 3, 31), .10, 1)
        amp = (.070 if side > 0 else .088) * calm * np.clip(d / .8, 0, 1) * np.clip((1 - T) * 7, 0, 1)
        Z = Z + m * amp * saw
        for rx, rf, s, _ in ROCKS:                                            # sand banked against the stones, a hollow on the wind side
            r = np.hypot(X - rx, F - rf)
            Z = Z + m * (.17 * s * np.exp(-(r / (.72 * s)) ** 2) - .10 * s * np.exp(-(((X - rx) / (.8 * s)) ** 2 + ((F - rf + .95 * s) / (.5 * s)) ** 2)) + .12 * s * np.exp(-(((X - rx) / (.45 * s)) ** 2 + ((F - rf - 1.15 * s) / (.8 * s)) ** 2)))
        Z[:, -1] = 0
        Z = np.maximum(Z, 0)
        out.append(np.stack([X, F, Z], 2))
    out[0][:, 0, 2] = out[1][:, 0, 2] = (out[0][:, 0, 2] + out[1][:, 0, 2]) / 2
    lo, hi = min(o[..., 1].min() for o in out), max(o[..., 1].max() for o in out)
    top = max(o[..., 2].max() for o in out)
    for o in out:
        o[..., 1] = (o[..., 1] - lo) / (hi - lo) * LF - LF / 2
        o[..., 2] *= LZ / top
    return out, lo, hi


LAND = {}


def land():
    if not LAND:
        LAND["g"], LAND["lo"], LAND["hi"] = lie_of_the_land()
    return LAND["g"]


def height_at(x, f):
    G = np.concatenate([g.reshape(-1, 3) for g in land()])
    i = np.argsort((G[:, 0] - x) ** 2 + (G[:, 1] - f) ** 2)[:4]
    return float(G[i, 2].mean())


def face_of(M, P, pieces=4):
    """One side of the dune, laid out as a few flat pieces."""
    a, b = P.shape[0], P.shape[1]
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[a // 2], axis=0), axis=1))]
    V = [g3(*p) for p in P.reshape(-1, 3)]
    F, uv = [], []
    for i in range(a - 1):
        k = int(i * pieces / (a - 1))
        for j in range(b - 1):
            q = [i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j]
            F.append(q)
            uv.append([(P[v // b, 0, 0] * K, (arc[v % b] + 40 * k) * K) for v in q])
    n = np.cross(V[F[len(F) // 2][1]] - V[F[len(F) // 2][0]], V[F[len(F) // 2][2]] - V[F[len(F) // 2][0]])
    if n[2] < 0:
        F, uv = [f[::-1] for f in F], [u[::-1] for u in uv]
    M.add(V, F, uv, "dune", RT)


def rocks(M, S):
    land()
    add = M.add                                                               # nothing may reach below the ground: it is cut off level with it
    M.add = lambda verts, *a, **k: add([np.array((v[0], v[1], max(float(v[2]), 0.0))) for v in np.asarray(verts, float)], *a, **k)
    g = np.random.default_rng(4)
    for x, f, s, seed in ROCKS:
        z = height_at(x, f)
        chunk(M, (x, f, z - .07 * s), (s * g.uniform(1.05, 1.35), s * g.uniform(.8, 1.05), s * g.uniform(.75, 1.0)), "rock", seed, 9, 10, .10, g.uniform(0, 360), g.uniform(-16, 16), g.uniform(-16, 16), RT, .60)
    P = np.concatenate([q.reshape(-1, 3) for q in land()])

    def near(g):
        while True:                                                           # only where there is sand to lie on
            x, f, s, _ = ROCKS[int(g.integers(0, len(ROCKS)))]
            a, r = g.uniform(0, 6.28), s * g.uniform(.65, 1.5)
            x, f = x + r * math.cos(a), f + r * math.sin(a) * .8
            i = int(np.argmin((P[:, 0] - x) ** 2 + (P[:, 1] - f) ** 2))
            if math.hypot(P[i, 0] - x, P[i, 1] - f) < .08 and P[i, 2] > .06:
                return (x, f, float(P[i, 2]) + .004)

    scatter(M, 90, near, (.035, .17), ("rock",), 9, .6)
    del M.add


def _dune(G):
    """Ochre sand: fine ripples that fork and join, coarse dark grains in their hollows, pale dry crests."""
    def fn(N):
        a, b, k = G["sandc"]
        x = N.xyz()
        n1, n2_, n3 = N.noise(2.2, 5, .6), N.noise(14, 6, .62), N.noise(420, 3, .6)
        warp = N.add(N.mul(N.noise(3.2, 4, .55), 5.2), N.mul(N.noise(13, 4, .55), 1.35))
        w = N.math("SINE", N.add(N.mul(x[1], 6.2832 / (.165 / SIZE)), N.mul(warp, 6.2832)))
        rip = N.add(N.mul(w, .5), .5)
        rip = N.math("POWER", rip, 1.35)
        calm = N.step(.30, .62, N.noise(5.0, 4, .6, dist=.4))
        rip = N.mul(rip, N.add(.25, N.mul(calm, .75)))
        col = N.mix(N.step(.28, .72, n1), a, b)
        col = N.mix(N.mul(N.step(.45, .05, rip), .27), col, k)                # heavy grains stay low
        col = N.mix(N.mul(N.step(.62, 1.0, rip), .24), col, tuple(min(1, q * 1.22) for q in b))
        col = N.mix(N.mul(N.step(.52, .72, n2_), .26), col, a)
        col = N.mix(N.mul(N.step(.95, .55, N.ao(.030)), .60), col, k)
        col = N.mix(N.mul(N.step(.60, .72, n3), .20), col, k)
        col = N.mix(N.mul(N.step(.66, .76, N.noise(520, 2)), .30), col, tuple(min(1, q * 1.5) for q in b))
        h = N.add(N.mul(rip, .0115 / SIZE), N.add(N.mul(n2_, .010 / SIZE), N.mul(n3, .0030 / SIZE)))
        return dict(color=col, rough=N.sub(.93, N.mul(N.step(.62, .74, n3), .22)), metal=0.0, height=h, round=0)
    return fn


def build_sand_dune():
    NATURE["dune"] = _dune
    return build_place("Sand Dune", SIZE, {"dune_front": lambda M, S: face_of(M, land()[0]), "dune_back": lambda M, S: face_of(M, land()[1]), "dune_rocks": rocks}, res=140, use=("dune", "rock"),
                       sandc=((.375, .172, .052), (.515, .262, .092), (.205, .086, .028)), rock=((.050, .044, .044), (.105, .092, .088), (.022, .020, .022)), facet=.45, strata=.35, cap=(.44, .225, .080), dusty=.30, dustcol=(.42, .215, .076), dirt=(.25, .125, .048))


if __name__ == "__main__":
    finish(build_sand_dune(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
