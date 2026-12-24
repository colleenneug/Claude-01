# ============================================================================
#  CYBER - the look every machine of the shipmind shares: muscles made of
#  ribbed cable, grown dark metal, engraved song lines, cracks full of light.
# ============================================================================
CYBER = dict(shell=((.054, .074, .106), (.108, .140, .186)), deep=((.013, .016, .023), (.030, .036, .049)), steel=((.115, .130, .155), (.230, .250, .285)),
             bronze=((.150, .078, .030), (.330, .185, .075)), shine=(.46, .50, .56), oil=(.060, .040, .105), burnt=(.040, .018, .008), dust=(.074, .070, .066), dusty=.40,
             cable=((.0075, .0080, .0098), (.021, .022, .026), (.075, .078, .088)), glow=(1.0, .33, .035), core=(1.0, .52, .13))


# --------------------------------------------------------- muscle bundles ---
def along(s, tus, r, sink=1.0):
    """Muscle path lying just under a limb surface: its skin touches the surface."""
    rf = curve(r)
    m = len(tus) - 1
    return [s.P(t, u) - s.N(t, u) * rf(i / m) * sink for i, (t, u) in enumerate(tus)]


def belly(r, ends=.42, peak=.45):
    """Radius of a muscle: thin tendons, full middle."""
    return soft((0, r * ends), (peak * .45, r * .86), (peak, r), (peak + (1 - peak) * .55, r * .84), (1, r * ends))


def _frames(P):
    n = len(P)
    T = unit(np.vstack([P[1] - P[0], P[2:] - P[:-2], P[-1] - P[-2]]))
    a = unit(np.cross(T[0], vec(.31, .87, .24)))
    A = []
    for t in T:
        a = unit(a - t * float(a @ t))
        A.append(a)
    A = np.array(A)
    return T, A, np.cross(T, A)


def cable_body(muscles, cores, mats, name="Sinew", voxel=.0125, smooths=3, mat="cable", seed=4):
    """Body built of cable bundles. muscles: (path, radius(f), cables, twist, light).
    Every cable is modelled on the detailed mesh; the game mesh is one even skin over them."""
    M = Mesh()
    rng = np.random.default_rng(seed)
    V, F, AT, base = [], [], [], 0

    def ropes(C, A, B, R, n, twist, light, core=False):
        nonlocal base
        m, sg = len(C), 8
        f = np.linspace(0, 1, m)
        own = rng.choice(3, p=(.52, .20, .28))                          # ribbed hose, fine wire wrap, bare tendon
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
        rc = np.maximum(R * math.sin(math.pi / n) * 1.10, .0016)
        th = np.arange(sg) * 2 * math.pi / sg
        for i in range(n):
            a = 2 * math.pi * i / n + twist * 2 * math.pi * f
            O = A * np.cos(a)[:, None] + B * np.sin(a)[:, None]
            W = np.cross(unit(np.gradient(C, axis=0)), O)
            k = own if rng.random() < .80 else rng.choice(3)            # a muscle is mostly one kind of cable
            pitch, amp = ((rng.uniform(.0060, .0070), .80), (.0048, .50), (.0200, .10))[k]
            r_ = rc * rng.uniform(.88, 1.10)
            cen = C + O * (R - rc * .80 + rng.uniform(-.0006, .0016))[:, None]
            ring = cen[:, None] + (O[:, None] * np.cos(th)[None, :, None] + W[:, None] * np.sin(th)[None, :, None]) * r_[:, None, None]
            idx = base + np.arange(m * sg).reshape(m, sg)
            q = np.stack([idx[:-1], np.roll(idx, -1, 1)[:-1], np.roll(idx, -1, 1)[1:], idx[1:]], -1).reshape(-1, 4)
            V.append(ring.reshape(-1, 3))
            F.append(q)
            rnd = rng.random()
            lit = light if rng.random() < .16 else 0.0
            AT.append(np.stack([np.repeat(d / pitch + rnd, sg), np.full(m * sg, amp), np.full(m * sg, rnd), np.full(m * sg, lit)], 1))
            base += m * sg

    def tube_(C, A, B, R, sg=14):
        """Dark filling inside a bundle, so no gap shows daylight."""
        nonlocal base
        th = np.arange(sg) * 2 * math.pi / sg
        ring = C[:, None] + (A[:, None] * np.cos(th)[None, :, None] + B[:, None] * np.sin(th)[None, :, None]) * R[:, None, None]
        idx = base + np.arange(len(C) * sg).reshape(len(C), sg)
        F.append(np.stack([idx[:-1], np.roll(idx, -1, 1)[:-1], np.roll(idx, -1, 1)[1:], idx[1:]], -1).reshape(-1, 4))
        V.append(ring.reshape(-1, 3))
        AT.append(np.zeros((len(C) * sg, 4)))
        base += len(C) * sg

    for path, r, n, twist, light in muscles:
        L = sum(np.linalg.norm(np.asarray(path[i + 1]) - path[i]) for i in range(len(path) - 1))
        rf = curve(r)
        C = np.array(path_points(path, max(10, int(L / .0075))))
        _, A, B = _frames(C)
        R = np.array([rf(q) for q in np.linspace(0, 1, len(C))])
        ropes(C, A, B, R, n, twist, light)
        tube_(C, A, B, R * .80)
        C2 = np.array(path_points(path, max(6, int(L / .017))))
        _, A2, B2 = _frames(C2)
        th = np.arange(14) * 2 * math.pi / 14
        grid_tube(M, [[c + (a * math.cos(t) + b * math.sin(t)) * (rf(i / (len(C2) - 1)) * .985 + .0004) for t in th] for i, (c, a, b) in enumerate(zip(C2, A2, B2))], mat, "x", mirror=True)
    for s, t0, t1, off, n, mir in cores:
        rings = loft(s, t0, t1, max(8, int(abs(t1 - t0) / .02)), 28, off)
        grid_tube(M, rings, mat, "x", mirror=mir)
        G = np.array(loft(s, t0, t1, max(10, int(abs(t1 - t0) / .010)), n, off))
        cen = G.mean(1)
        r = np.linalg.norm(G - np.roll(G, 1, 1), axis=2).mean(1) * .56
        for j in range(n):                                              # upright cables packed side by side
            O = unit(G[:, j] - cen)
            C = G[:, j] - O * r[:, None] * .7
            T = unit(np.gradient(C, axis=0))
            W = np.cross(T, O)
            sg, m = 8, len(C)
            th = np.arange(sg) * 2 * math.pi / sg
            ring = C[:, None] + (O[:, None] * np.cos(th)[None, :, None] + W[:, None] * np.sin(th)[None, :, None]) * r[:, None, None]
            idx = base + np.arange(m * sg).reshape(m, sg)
            V.append(ring.reshape(-1, 3))
            F.append(np.stack([idx[:-1], np.roll(idx, -1, 1)[:-1], np.roll(idx, -1, 1)[1:], idx[1:]], -1).reshape(-1, 4))
            d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
            rnd = rng.random()
            AT.append(np.stack([np.repeat(d / .0072 + rnd, sg), np.full(m * sg, .9), np.full(m * sg, rnd), np.zeros(m * sg)], 1))
            base += m * sg
    low = fuse(M, mats, voxel, smooths)
    low.name = name
    unwrap(low, 72)
    V, F, AT = np.concatenate(V), np.concatenate(F), np.concatenate(AT)
    # tubes have no up side: turn every face outwards from its own cable
    n0 = len(V)
    V = np.concatenate([V, V * vec(-1, 1, 1)])
    F = np.concatenate([F, F[:, ::-1] + n0])
    AT = np.concatenate([AT, AT + np.array([0, 0, .37, 0])])
    me = bpy.data.meshes.new(name + "_detail")
    me.vertices.add(len(V))
    me.loops.add(len(F) * 4)
    me.polygons.add(len(F))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 4, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    for j, nm in enumerate(("l_run", "l_id", "l_sin", "l_cos")):
        me.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", AT[:, j].astype(np.float32))
    me.materials.append(mats[mat])
    hi = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(hi)
    for nm in ("l_run", "l_id", "l_sin", "l_cos"):
        low.data.attributes.new(nm, "FLOAT", "POINT")
    low.data.polygons.foreach_set("use_smooth", [True] * len(low.data.polygons))
    log("%s: %d faces over %d cable faces" % (name, len(low.data.polygons), len(F)))
    return low, hi


def cable(M, pts, r, mat, bone, seg=8, pitch=.0072, deep=1.0, mirror=False, weights=None, light=0.0, gap=.0125, caps=(False, False)):
    """Loose ribbed cable. The ribs are drawn once and repeated along its whole length."""
    rf = curve(r)
    L = sum(np.linalg.norm(np.asarray(pts[i + 1], float) - np.asarray(pts[i], float)) for i in range(len(pts) - 1))
    tile = 2
    n = max(4, int(round(L / gap)))
    P = np.array(path_points(pts, n + 1))
    _, A, B = _frames(P)
    H = L / n * tile
    ribs = max(1, round(H / pitch))
    per = 2 * math.pi * rf(.5)

    def art(d):
        d.rim = np.full_like(d.x, .02)
        q = np.abs(np.cos(math.pi * (d.y + H / 2) / H * ribs))
        d.h += (.0013 * deep * (np.power(q, .55) - .55)).astype(np.float32)
        d.m["cut"] = np.clip(1 - q * 2.6, 0, .8).astype(np.float32)
        if light:
            d.m["glow"] = (light * np.clip(1 - q * 3.4, 0, 1)).astype(np.float32)
    can = CANVASES.flat(per, H, art) if CANVASES.on else None
    V, F, uv, px, ws = [], [], [], [], []
    for i in range(n + 1):
        k = rf(i / n)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            V.append(P[i] + (A[i] * math.cos(a) + B[i] * math.sin(a)) * k)
            if weights:
                ws.append(weights(i / n))
    for i in range(n):
        for j in range(seg):
            f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            F.append([p * seg + q % seg for p, q in f])
            uv.append([(per * q / seg, L * p / n) for p, q in f])
            y = i % tile
            px.append([CANVASES.pixel(per * q / seg, H * (y + p - i) / tile, per, H) for p, q in f])
    q = [V[k] for k in F[0]]
    if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), sum(q) / 4 - (P[0] + P[1]) / 2) < 0:
        F, uv, px = [f[::-1] for f in F], [f[::-1] for f in uv], [f[::-1] for f in px]
    M.add(V, F, uv, mat, ws if weights else bone, None, mirror, ((can, can), px) if can is not None else None)


def horn(M, st, mat, bone, seg=12, rows=None, mirror=False, art=None, front=(0, -1, 0), sharp=1.30, weights=None):
    """Blade, claw or fin with two honed edges. st: (t, centre, half thickness, front, back)."""
    s = Limb([(t, c, a, f, b, sharp) for t, c, a, f, b in st], front=front)
    s.fixed = True
    t0, t1 = s.ts[0], s.ts[-1]
    pts = [s.C(t0 + (t1 - t0) * i / 20, 0) for i in range(21)]
    L = sum(np.linalg.norm(pts[i + 1] - pts[i]) for i in range(20))
    n = rows or max(5, int(L / .016))
    R = loft(s, t0, t1, n, seg)
    per = max(sum(np.linalg.norm(r[(j + 1) % seg] - r[j]) for j in range(seg)) for r in R)
    can = CANVASES.flat(per, L, art or art_horn) if CANVASES.on else None
    V = [p for r in R for p in r]
    W = [1.0 if j % (seg // 2) == 0 else 0.0 for _ in R for j in range(seg)]
    F, uv, px = [], [], []
    for i in range(n - 1):
        for j in range(seg):
            f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            F.append([p * seg + q % seg for p, q in f])
            uv.append([(per * q / seg, L * p / (n - 1)) for p, q in f])
            px.append([CANVASES.pixel(per * q / seg, L * p / (n - 1), per, L) for p, q in f])
    for e in (0, n - 1):
        c = len(V)
        V.append(sum(R[e]) / seg)
        W.append(0.0)
        for j in range(0, seg, 2):
            f = [e * seg + j, c, e * seg + (j + 2) % seg, e * seg + j + 1]
            f = f if e == 0 else f[::-1]
            F.append(f)
            uv.append([(per + V[k] @ vec(1, .3, 0), V[k] @ vec(0, .3, 1)) for k in f])
            px.append([CANVASES.pixel(per * .25, L * (.02 if e == 0 else .98), per, L)] * 4)
    if inside_out(V, F):
        F, uv, px = [f[::-1] for f in F], [f[::-1] for f in uv], [f[::-1] for f in px]
    ws = [weights(i / (n - 1)) for i in range(n) for _ in range(seg)] + [weights(0), weights(1)] if weights else bone
    M.add(V, F, uv, mat, ws, W, mirror, ((can, can), px) if can is not None else None)
    return s


def seam(M, s, tus, off, r, mat, bone, mirror=False, n=None, seg=5):
    """Thread of light lying in the gap between two plates."""
    tus = [vec(*q) for q in tus]
    d = [i / (len(tus) - 1) for i in range(len(tus))]
    n = n or max(8, len(tus) * 5)
    q = [hermite(d, tus, i / (n - 1)) for i in range(n)]
    tube(M, [s.P(*p) + s.N(*p) * off for p in q], lambda f: r * (.35 + .65 * math.sin(math.pi * min(1, max(0, f))) ** .5), mat, bone, seg, n, mirror=mirror)


# ----------------------------------------------------------------- artwork ---
def _smooth_path(pts, n=26):
    k = [i / (len(pts) - 1) for i in range(len(pts))]
    return np.array([hermite(k, pts, i / (n - 1)) for i in range(n)])


def song(d, pts, lines=4, gap=.0052, notes=5, lit=2, fan=1.0, deep=1.0):
    """The shipmind's music: a stave of parallel lines with lens-shaped notes, a few of them alight."""
    P = _smooth_path([(x * d.w / 2, y * d.t / 2) for x, y in pts])
    T = unit(np.gradient(P, axis=0))
    Nr = np.stack([-T[:, 1], T[:, 0]], 1)
    open_ = np.linspace(1, fan, len(P))[:, None]
    clear = .0034 - d.rim
    rows = []
    for k in range(lines):
        Q = P + Nr * (k - (lines - 1) / 2) * gap * open_
        rows.append(Q)
        dist, arc = _seg_dist(d.x, d.y, [tuple(q) for q in Q])
        L = float(arc.max()) + 1e-6
        w = .00062 * np.clip(np.minimum(arc, L - arc) / .010, .15, 1)
        sd = np.maximum(dist - w, clear)
        d.sink(sd, .0011 * deep, .0008)
        d.paint("cut", sd, .75, .0006)
        d.paint("accent", np.maximum(np.abs(dist - .0015) - .0004, clear), .35, .0006)
    order = d.rng.permutation(notes)
    for i in range(notes):
        k = d.rng.integers(lines)
        f = (i + .5 + d.rng.uniform(-.25, .25)) / notes * .84 + .08
        j = min(len(P) - 1, int(f * len(P)))
        c, t = rows[k][j], T[j]
        a, b = (d.x - c[0]) * t[0] + (d.y - c[1]) * t[1], (d.y - c[1]) * t[0] - (d.x - c[0]) * t[1]
        ln = d.rng.uniform(.0042, .0078)
        sd = np.maximum((np.abs(a) / ln) ** 1.4 + (np.abs(b) / .0019) ** 1.4 - 1, clear / .002) * .0019
        d.sink(sd, .0014 * deep, .0010)
        if order[i] < lit:
            d.paint("glow", sd + .0003, 1.0, .0006)
        else:
            d.paint("cut", sd, .85, .0006)


def crack(d, at, ang, length, w=.0016, forks=4, v=1.0):
    """Split in the metal with light behind it. at: plate fractions, ang: degrees."""
    g = d.rng.uniform
    glow, heat, cut = np.zeros_like(d.x), np.zeros_like(d.x), np.zeros_like(d.x)

    def run(p, a, L, w, depth):
        pts, n = [np.array(p)], max(5, int(L / .0055))
        turn = 0.0
        for i in range(n):
            turn = .55 * turn + g(-26, 26)
            a_ = a + turn
            pts.append(pts[-1] + L / n * np.array([math.cos(rad(a_)), math.sin(rad(a_))]))
        dist, arc = _seg_dist(d.x, d.y, [tuple(q) for q in pts])
        f = np.clip(1 - arc / (L * 1.02), 0, 1)
        wd = w * f ** .7 * (1 + .30 * np.sin(arc * 900 + p[0] * 999)) + 1e-5
        glow[:] = np.maximum(glow, np.exp(-(dist / (wd * .75)) ** 2) * np.clip(f * 2.2, 0, 1))
        cut[:] = np.maximum(cut, np.clip(1.6 - dist / wd, 0, 1) * (f > .02))
        heat[:] = np.maximum(heat, np.exp(-dist / .0048) * np.clip(f * 1.6, 0, 1) * (.35 + .65 * w / .0016))
        if depth:
            for k in range(forks if depth == 2 else 1):
                i = int(g(.18, .82) * (len(pts) - 1))
                run(pts[i], a + g(28, 62) * d.rng.choice([-1, 1]), L * g(.22, .46), w * .62, depth - 1)
    run((at[0] * d.w / 2, at[1] * d.t / 2), ang, length, w, 2)
    d.h -= (.0016 * cut + .0004 * heat).astype(np.float32)
    d.m["glow"] = np.maximum(d.m.get("glow", 0), (v * glow).astype(np.float32))
    d.m["cut"] = np.maximum(d.m.get("cut", 0), (.9 * cut).astype(np.float32))
    d.m["thread"] = np.maximum(d.m.get("thread", 0), (v * heat).astype(np.float32))


def art_shell(line=.0062, trim=.0022, step=0.0, songs=(), cracks=(), slots=(), grooves=(), lit=(), inlay=(), pits=1.0, more=None):
    """Grown armour: honed rim, one flowing border, terraces, song lines, cracks full of light."""
    def art(d):
        W, H = d.w / 2, d.t / 2
        if trim:
            d.raise_(d.rim - trim, .0006, .0012)
            d.paint("trim", d.rim - trim + .0002)
        if line and d.r > line + .003:
            d.groove(np.abs(d.rim - line), .0011, .0012)
        if step and d.r > step + .003:                                  # the middle has grown one layer thicker
            d.raise_(step - d.rim, .0013, .0028)
            d.paint("accent", np.abs(d.rim - step) - .0006, .55, .0008)
        for pts in grooves:
            d.groove(d.path([tuple(q) for q in _smooth_path([(x * W, y * H) for x, y in pts], 18)]), .0014, .0014)
        for pts in inlay:
            q = d.path([tuple(q) for q in _smooth_path([(x * W, y * H) for x, y in pts], 18)])
            d.sink(q - .0009, .0006, .0006)
            d.paint("accent", q - .0007, 1.0, .0005)
        for s in songs:
            song(d, **s) if isinstance(s, dict) else song(d, *s)
        for (cx, cy, w, h, n, rot) in slots:
            d.vents(cx * W, cy * H, w, h, n, rot)
        for pts in lit:
            q = d.path([tuple(q) for q in _smooth_path([(x * W, y * H) for x, y in pts], 18)])
            d.sink(q - .0016, .0015, .0010)
            d.paint("cut", q - .0014, .9)
            d.paint("glow", q - .0008, 1.0, .0006)
        if more:
            more(d)
        for c in cracks:
            crack(d, **c) if isinstance(c, dict) else crack(d, *c)
        d.dents(int(3 + d.w * d.t * 900 * pits), r=(.0010, .0032), depth=.0005)
        d.scrapes(min(7, int(d.w * d.t * 190)))
        d.scuffs(min(3, int(d.w * d.t * 70)))
    return art


def art_horn(d):
    """Blade: polished edges, a fuller down each face."""
    e = np.minimum(np.abs(((d.x + d.w / 2) + d.w / 4) % (d.w / 2) - d.w / 4), 1)
    d.rim = np.full_like(d.x, .012)
    d.paint("trim", e - .0022, 1.0, .0024)
    q = np.abs(e - d.w / 4)
    taper = np.clip((d.t * .30 - d.y) / (d.t * .5), 0, 1)
    d.sink(q - d.w * .040 * taper, .0010, .0020)
    d.paint("cut", q - .0005 * taper, .6 * 1.0, .0010)
    d.scrapes(min(4, int(d.w * d.t * 160)))
    d.dents(3)


def art_eye(d):
    """Hot core with a dark socket."""
    c = np.clip(d.rim / max(d.r, 1e-4), 0, 1)
    d.m["glow"] = np.clip(np.power(c, .8) * 1.25, 0, 1).astype(np.float32)
    d.m["accent"] = np.clip((c - .45) / .5, 0, 1).astype(np.float32)


# --------------------------------------------------------------- materials ---
def cyber_materials(fine=(), **colours):
    """Shell metals, cable and light. fine: suffix "_f" copies of the hard materials go to a second, sharper texture set."""
    G = {**CYBER, **colours}
    WEAR = wear_tile()

    def grime(N, cav, amt=1.0):
        n1, n2 = N.noise(24, 5), N.noise(10, 6, .62)
        crev = N.mx(N.mul(N.step(.86, .36, N.ao(.035)), N.step(.24, .55, n1)), N.mul(cav, N.step(.30, .58, n2)))
        dust = N.mul(N.step(.72, .02, N.xyz()[2]), N.step(.34, .66, n2))
        return N.math("MULTIPLY", N.mx(N.mul(crev, .75), N.mul(dust, G["dusty"])), amt, clamp=True)

    def metal(c0, c1, rough=.36, bands=1.0, glint=1.0, patch=.42):
        """Metal that was grown, not cast: growth rings, oil sheen at the rims, burnt round the light."""
        def fn(N):
            H, cvx, cav, rim = N.sheet(0)
            trim, accent, decal, glow = N.sheet(1)
            cut, heat, rubber, extra = N.sheet(2)
            scuff = N.sheet(3)[0]
            hair, gouge, chip = N.tile(WEAR, .42)
            hair2, gouge2, chip2 = N.tile(WEAR, .95, (25, 40, 70))
            edge = N.mx(cvx, N.attr("wear"))
            big, mid, fine_ = N.noise(5, 4), N.noise(30, 6, .62), N.noise(140, 4, .6)
            ring = N.math("SINE", N.mul(N.noise(5.5, 2, .45, dist=.5), 150))
            ring = N.mul(ring, N.step(.38, .62, N.noise(9, 3)))
            tone = N.math("ADD", N.step(.30, .70, N.noise(8, 6, .62)), N.mul(ring, .10 * bands), clamp=True)
            col = N.mix(tone, c0, c1)
            col = N.mix(N.mul(N.step(1.3, .15, rim), .38), col, G["oil"])                      # oil colours toward the rim
            col = N.mix(N.mul(N.step(.52, .72, N.noise(12, 6, .7, dist=.8)), patch), col, tuple(q * .45 for q in c0))
            r = N.add(rough, N.add(N.mul(N.sub(mid, .5), .50), N.mul(ring, .035 * bands)))
            # bare bright metal: along edges, in scratches and where something heavy dragged past
            hit = N.add(N.add(N.mul(edge, .50), N.mul(mid, .55)), N.mul(fine_, .22))
            bright = N.mul(N.step(.70, .90, hit), .92)
            bright = N.mx(bright, N.mul(trim, N.step(.34, .56, N.add(N.mul(mid, .7), N.mul(fine_, .3)))))
            bright = N.mx(bright, N.mx(N.mul(hair, .26), N.mul(N.mx(gouge, gouge2), .46)))
            bright = N.mx(bright, N.mul(scuff, .75))
            bright = N.math("MULTIPLY", bright, glint, clamp=True)
            col = N.mix(bright, col, G["shine"])
            r = N.lerp(bright, r, .24)
            col = N.mix(N.mul(accent, N.step(.26, .50, mid)), col, N.mix(fine_, *G["bronze"]))
            r = N.lerp(accent, r, .34)
            coat = N.mul(N.mul(decal, N.step(.30, .47, N.add(N.mul(mid, .75), N.mul(fine_, .25)))), N.inv(N.mx(N.mul(edge, .9), N.mul(gouge, .8)))) if "paint" in G else None
            if coat:                                                                        # old enamel over the metal, worn off the edges
                col = N.mix(coat, col, N.mix(N.noise(18, 6, .7), *G["paint"]))
                r = N.lerp(coat, r, .58)
            col = N.mix(N.math("MULTIPLY", heat, .95, clamp=True), col, G["burnt"])
            r = N.lerp(heat, r, .62)
            col = N.mix(N.mul(cut, .90), col, (.004, .0045, .006))
            r = N.lerp(cut, r, .80)
            d = grime(N, cav)
            col = N.mix(N.mul(d, .70), col, N.mix(mid, tuple(q * .45 for q in G["dust"]), G["dust"]))
            r = N.lerp(d, r, .86)
            m = N.mul(.94, N.inv(N.mul(N.mx(N.mx(d, cut), N.mul(heat, .6)), .85)))
            m = N.mul(m, N.inv(coat)) if coat else m
            h = N.add(N.mul(H, .001), N.add(N.mul(ring, .00005 * bands), N.add(N.mul(N.noise(80, 5, .7), .00016), N.add(N.mul(N.mx(gouge, gouge2), -.00022), N.mul(N.mx(chip, chip2), -.00018)))))
            em = N.mix(glow, (0, 0, 0), G["glow"])
            em = N.mix(N.mul(N.step(.55, 1.0, heat), .10), em, G["glow"])
            return dict(color=col, metal=m, rough=r, height=h, emit=em, power=5.0, round=.0014)
        return fn

    def sinew(N):
        """Oiled black cable: ribs along the run, a few carrying light between the ribs."""
        run, amp, rnd, lit = (N.attr(k) for k in ("l_run", "l_id", "l_sin", "l_cos"))
        rib = N.math("POWER", N.math("ABSOLUTE", N.math("SINE", N.mul(run, math.pi))), .55)
        n1, n2 = N.noise(16, 5, .6), N.noise(75, 4)
        col = N.mix(N.math("FRACT", rnd), *G["cable"][:2])
        col = N.mix(N.mul(N.mul(N.step(.72, 1.0, rib), amp), N.mul(N.step(.38, .64, n1), .55)), col, G["cable"][2])
        valley = N.mul(N.step(.62, .18, rib), amp)
        col = N.mix(N.mul(valley, .8), col, (.0020, .0021, .0026))
        d = grime(N, 0.0, .55)
        col = N.mix(N.mul(d, .45), col, tuple(q * .45 for q in G["dust"]))
        r = N.lerp(d, N.add(.30, N.mul(n2, .24)), .80)
        r = N.lerp(valley, r, .75)
        pulse = N.step(.40, .52, N.noise(5, 2, .4))
        em = N.mix(N.mul(N.mul(valley, lit), pulse), (0, 0, 0), G["glow"])
        return dict(color=col, rough=r, metal=.10, height=N.add(N.mul(N.mul(rib, amp), .0013), N.mul(N.noise(210, 3), .00006)), emit=em, power=5.0, round=0)

    def hose(N):
        H, cvx, cav, rim = N.sheet(0)
        glow, cut = N.sheet(1)[3], N.sheet(2)[0]
        n1, n2 = N.noise(18, 5, .6), N.noise(75, 4)
        col = N.mix(n1, *G["cable"][:2])
        col = N.mix(N.mul(N.inv(cut), N.mul(N.step(.45, .68, n1), .45)), col, G["cable"][2])
        col = N.mix(N.mul(cut, .85), col, (.0020, .0021, .0026))
        d = grime(N, 0.0, .8)
        col = N.mix(N.mul(d, .55), col, tuple(q * .55 for q in G["dust"]))
        return dict(color=col, rough=N.lerp(N.mx(d, cut), N.add(.30, N.mul(n2, .24)), .78), metal=.10, height=N.mul(H, .001), emit=N.mix(glow, (0, 0, 0), G["glow"]), power=5.0, round=0)

    def hide(N):
        """Skin of the hands and feet: fine woven sinew, polished on the knuckles."""
        n1, n2 = N.noise(22, 5, .6), N.noise(90, 4)
        ridge = N.step(.52, .60, N.geo.outputs["Pointiness"])
        col = N.mix(N.mul(ridge, .7), N.mix(n1, *G["cable"][:2]), G["cable"][2])
        d = grime(N, 0.0, 1.0)
        col = N.mix(N.mul(d, .6), col, tuple(q * .6 for q in G["dust"]))
        cell = N.voronoi(300, "DISTANCE_TO_EDGE")
        return dict(color=col, rough=N.lerp(ridge, N.add(.42, N.mul(n2, .22)), .30), metal=.10, height=N.add(N.mul(N.step(0, .20, cell), .00040), N.mul(N.noise(60, 4), .00030)), round=0)

    def eye(N):
        glow, core = N.sheet(1)[3], N.sheet(1)[1]
        return dict(color=(.020, .010, .004), rough=.10, emit=N.mix(core, N.mix(glow, (.02, .004, .0), G["glow"]), G["core"]), power=5.0, round=0)

    def light(N):
        return dict(color=(.05, .02, .005), rough=.15, emit=G["glow"], power=5.0, round=0)

    out = {}
    for sfx, atlas in (("", "hard"), ("_f", "fine")):
        out["shell" + sfx] = material("Shell" + sfx, metal(*G["shell"]), atlas)
        out["deep" + sfx] = material("Deep" + sfx, metal(*G["deep"], rough=.42, bands=.22, glint=.72), atlas)
        out["steel" + sfx] = material("Blade" + sfx, metal(*G["steel"], rough=.28, bands=.5), atlas)
        if "sword" in G:                                                                    # polished, looked after
            out["sword" + sfx] = material("Sword" + sfx, metal(*G["sword"], rough=.21, bands=.12, patch=.10), atlas)
        out["bronze" + sfx] = material("Bronze" + sfx, metal(*G["bronze"], rough=.36, bands=.4), atlas)
        out["eye" + sfx] = material("Eye" + sfx, eye, atlas)
        out["light" + sfx] = material("Light" + sfx, light, atlas)
        out["hose" + sfx] = material("Hose" + sfx, hose, atlas)
    out["cable"] = material("Cable", sinew, "soft")
    out["glove"] = material("Hide", hide, "soft")
    out["boot"] = material("FootHide", hide, "soft")
    return out


def plasma_glow(name, low, mid, hot, scale=1.0, fill=.24):
    """Living light: filaments that never quite touch, white-hot where they cross."""
    def fn(N):
        n1, n2 = N.noise(5 * scale, 5, .6, dist=1.4), N.noise(16 * scale, 5, .65, dist=.9)
        fil = N.math("POWER", N.sub(1, N.math("ABSOLUTE", N.mul(N.sub(n2, .5), 2.4))), 7)
        v = N.math("ADD", N.mul(fil, .78), N.mul(N.step(.40, .80, n1), fill), clamp=True)
        em = N.mix(N.step(.80, 1.0, v), N.mix(v, low, mid), hot)
        return dict(color=(.03, .012, .012), metal=0.0, rough=.35, height=N.mul(fil, .0012), emit=em, power=5.0, round=.0010)
    return material(name, fn, "hard")


def crystal_glass(name, dark, pale, rim, vein, scale=1.0, veins=.42):
    """Deep glassy crystal with light caught in its flaws."""
    def fn(N):
        n1, n2 = N.noise(9 * scale, 5, .6, dist=.6), N.noise(34 * scale, 5, .6)
        flaw = N.math("POWER", N.sub(1, N.math("ABSOLUTE", N.mul(N.sub(N.noise(7 * scale, 4, .55, dist=1.1), .5), 2))), 44)
        col = N.mix(n1, dark, pale)
        col = N.mix(N.mul(N.attr("wear"), N.step(.35, .60, n2)), col, rim)
        return dict(color=col, metal=.10, rough=N.add(.07, N.mul(n2, .16)), height=N.mul(n2, .0004), emit=N.mix(N.math("MULTIPLY", flaw, veins, clamp=True), (0, 0, 0), vein), power=5.0, round=.0010)
    return material(name, fn, "hard")


def shard(M, p, d, L, r, seed, mat="crystal", bone="root"):
    """Six-sided crystal with a crooked point."""
    g = np.random.default_rng(seed)
    d = unit(d)
    x = unit(np.cross(d, vec(.31, .87, .13)))
    y = np.cross(d, x)
    bm = bmesh.new()
    a0 = g.uniform(0, 60)
    rr = r * g.uniform(.78, 1.18, 6)
    loops = []
    for f, k in ((-.12, .80), (.58 + g.uniform(-.08, .08), 1.0)):
        loops.append([bm.verts.new(Vector(p + d * L * (f + (.05 * g.uniform(-1, 1) if f > 0 else 0)) + (x * math.cos(rad(a0 + 60 * i)) + y * math.sin(rad(a0 + 60 * i))) * rr[i] * k)) for i in range(6)])
    tip = [bm.verts.new(Vector(p + d * L * (1 - .05 * i) + x * r * (.16 - .30 * i) + y * r * (.10 * (-1) ** i))) for i in range(2)]
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new((loops[0][i], loops[0][j], loops[1][j], loops[1][i]))
    for i in range(6):
        j = (i + 1) % 6
        q = tip[0] if i in (5, 0, 1) else tip[1]
        w = tip[0] if j in (5, 0, 1) else tip[1]
        bm.faces.new((loops[1][i], loops[1][j], w) if q is w else (loops[1][i], loops[1][j], w, q))
    bm.faces.new(loops[0][::-1])
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lay = bm.faces.layers.int.new("bev")
    res = bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > rad(12)], offset=r * .085, segments=1, profile=.5, affect="EDGES", clamp_overlap=True)
    for f in res["faces"]:
        f[lay] = 1
    bm_part(M, bm, mat, bone)
