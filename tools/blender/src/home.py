# ------------------------------------------------------------ soft furnishing ---
def cushion(M, q, w, l, h, mat, boxy=0.0, pipe=None, seed=1, dent=(), crease=.005, n=36, bone=RT, ears=.055, slump=0.0):
    """Stuffed cushion round the frame q (from place): w across, l deep, h thick. boxy: 0 pillow .. 1 upholstery block with a sewn band.
    dent: (across, along, radius, depth) in metres, where a head or a knee was. Returns its surface for drop_cloth."""
    s = np.linspace(-1, 1, n)
    s = s * .62 + np.sin(s * math.pi / 2) * .38
    U, V = np.meshgrid(s, s, indexing="ij")
    g = np.random.default_rng(seed)
    hb = h * .5 * (.70 * boxy)
    k, e = 2.3 + 4.5 * boxy, .46 - .20 * boxy
    c = .10 + .06 * boxy
    if boxy > .5:                                                             # sewn block: true rounded corners
        R = min(.085, .16 * min(w, l))
        X, Y = U * (w / 2 - R + np.sqrt(np.maximum(0, R * R - np.maximum(0, np.abs(V) * l / 2 - (l / 2 - R)) ** 2))), V * l / 2
    else:
        X = w / 2 * U * (1 - ears * (1 - boxy) * (1 - V ** 4)) * np.sqrt(1 - c * V ** 6 * (.3 + .7 * boxy))
        Y = l / 2 * V * (1 - ears * (1 - boxy) * (1 - U ** 4)) * np.sqrt(1 - c * U ** 6 * (.3 + .7 * boxy))
    full = ((1 - np.abs(U) ** k) * (1 - np.abs(V) ** k)) ** e
    edge = np.minimum(1 - np.abs(U), 1 - np.abs(V))
    run_ = np.where(np.abs(U) > np.abs(V), V * l, U * w)                     # along the seam: cloth puckers where it is pulled
    verts, uv = [], []
    for side in (1, -1):
        r = fbm(np.stack([X.ravel() * 5 + seed * 3, Y.ravel() * 5, np.full(X.size, side * 4.0)], 1), 4, seed).reshape(X.shape) - .5
        fine = fbm(np.stack([X.ravel() * 17 + seed, Y.ravel() * 17, np.full(X.size, side * 9.0)], 1), 3, seed + 5).reshape(X.shape) - .5
        z = hb + (h / 2 - hb) * full * (1 + .16 * r)
        z = z + crease * (np.sin(run_ * 95 + 5 * r) * np.exp(-edge * 5.5) * np.clip(edge * 9, 0, 1) + 1.6 * fine * full - 1.2 * np.clip(np.sin(X * 21 + 9 * r + g.uniform(0, 6)) - .72, 0, 1) * full)
        if side > 0:
            for x0, y0, r0, dp in dent:
                z = z - dp * np.exp(-(((X - x0) / r0) ** 2 + ((Y - y0) / r0) ** 2) ** 1.2) + .16 * dp * np.exp(-((np.hypot(X - x0, Y - y0) - r0 * 1.35) / (r0 * .35)) ** 2) * full
        z = np.maximum(z, hb) if side > 0 else z
        z = z * side - slump * ((X / (w / 2)) ** 2) * h * .5
        verts.append(np.stack([X, Y, z], -1))
    F, UV, P = [], [], []
    idx = lambda s_, i, j: s_ * n * n + i * n + j
    for s_ in (0, 1):
        for i in range(n):
            for j in range(n):
                P.append(g3(*q(*verts[s_][i, j])))
        for i in range(n - 1):
            for j in range(n - 1):
                f = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                f = f if s_ == 0 else f[::-1]
                F.append([idx(s_, *a) for a in f])
                UV.append([(verts[s_][a][0] * K + 30 * s_, verts[s_][a][1] * K) for a in f])
    ring = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, n)] + [(i, n - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(n - 2, 0, -1)]
    acc = 0.0
    for a, b in zip(ring, ring[1:] + ring[:1]):
        d = float(np.linalg.norm(verts[0][a] - verts[0][b]))
        F.append([idx(0, *b), idx(0, *a), idx(1, *a), idx(1, *b)])
        ha, hb_ = verts[0][a][2] - verts[1][a][2], verts[0][b][2] - verts[1][b][2]
        UV.append([((acc + d) * K, 60 + hb_ * K), (acc * K, 60 + ha * K), (acc * K, 60), ((acc + d) * K, 60)])
        acc += d
    c3 = g3(*q(0, 0, 0))
    a = np.array([P[k_] for k_ in F[(n - 1) * (n // 2) + n // 2]])
    if np.cross(a[2] - a[0], a[3] - a[1]) @ (a.mean(0) - c3) < 0:
        F, UV = [f[::-1] for f in F], [u[::-1] for u in UV]
    M.add(P, F, UV, mat, bone)
    if pipe:
        for s_ in ((0, 1) if boxy > .3 else (0,)):
            pts = [q(*(verts[s_][a] if boxy > .3 else (verts[0][a] + verts[1][a]) / 2)) for a in ring[::2]]
            run(M, pts + pts[:1], pipe[1], pipe[0], 6, 0.0, bone, ends=(False, False))
    return [(p[0] / K, -p[1] / K, p[2] / K) for p in P], F                    # what a sheet can land on


def as_body(q, w, l, h, n=1):
    """What cloth lands on: a block standing in frame q."""
    V = [q(a * w / 2, b * l / 2, c * h / 2) for c in (-1, 1) for b in (-1, 1) for a in (-1, 1)]
    return V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def crumpled(w, l, nx, ny, spot, squeeze=(.72, .85), z=.9, seed=1, amp=.075, turn_=0.0):
    """A sheet already full of folds, waiting to fall: flat size w x l, gathered to squeeze of that."""
    P, F = sheet_grid(w, l, nx, ny)
    g = np.random.default_rng(seed)
    a = g.uniform(0, 6.28, 8)
    c, s = math.cos(rad(turn_)), math.sin(rad(turn_))
    out = []
    for u, v in P:
        n1 = math.sin(u * 7 + a[0] + 1.6 * math.sin(v * 3 + a[1])) * .6 + math.sin(u * 15 + a[2] + 2 * math.sin(v * 5 + a[3])) * .4
        n2 = math.sin(v * 8 + a[4] + 1.8 * math.sin(u * 4 + a[5]))
        x, y = u * squeeze[0] + .018 * n2, v * squeeze[1] + .018 * n1
        out.append((spot[0] + x * c - y * s, spot[1] + x * s + y * c, z + amp * n1 * (1 - squeeze[0]) * 3 + amp * n2 * (1 - squeeze[1]) * 2.4 + g.normal(0, .001)))
    return out, F, P


def finer(pts, faces, flat):
    """Every square of a settled sheet becomes four, rounded: keeps the folds soft up close."""
    me = _tmp("finer", [tuple(p) for p in pts], faces)
    lay = me.data.uv_layers.new(name="flat")
    for p_ in me.data.polygons:
        for li, v in zip(p_.loop_indices, p_.vertices):
            lay.data[li].uv = flat[v]
    m = me.modifiers.new("s", "SUBSURF")
    m.levels = m.render_levels = 1
    m.uv_smooth = "NONE"
    dg = bpy.context.evaluated_depsgraph_get()
    e = me.evaluated_get(dg).to_mesh()
    V = [tuple(v.co) for v in e.vertices]
    F = [tuple(f.vertices) for f in e.polygons]
    fl = [(0, 0)] * len(V)
    for f in e.polygons:
        for li, v in zip(f.loop_indices, f.vertices):
            fl[v] = tuple(e.uv_layers[0].data[li].uv)
    discard(me)
    return V, F, fl


def lampshade(M, p, r0, r1, h, mat, glow="warm", bone=RT, wire="steel", tilt=(0, 0)):
    """Cloth drum on wire hoops with a lit bulb inside. p: middle of its lower rim."""
    q = place(p, 0, *tilt)
    turnpart(M, [(r0, 0), (r1, h), (r1 - .0025, h), (r0 - .0025, 0), (r0, 0)], p, q.Z, mat, 44, bone, caps=(False, False))
    for r, z in ((r0, .002), (r1, h - .002)):
        run(M, [q(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 33)], .0022, mat, 6, 0, bone, ends=(False, False))
    for a in (0, 120, 240):
        run(M, [q(.012 * math.cos(rad(a)), .012 * math.sin(rad(a)), h * .30), q((r0 - .004) * math.cos(rad(a)), (r0 - .004) * math.sin(rad(a)), .006)], .0016, wire, 5, 0, bone)
    turnpart(M, [(0, h * .24), (.013, h * .26), (.014, h * .36), (.026, h * .52), (.030, h * .62), (.024, h * .74), (0, h * .80)], p, q.Z, glow, 18, bone)
    turnpart(M, [(.016, h * .02), (.016, h * .30), (.013, h * .31)], p, q.Z, "dark", 14, bone)


def alarm_clock(M, S, p, yaw=0, r=.052, mat="red_", hands=(2, 14), bone=RT):
    """Twin bells on a round tin case."""
    q = place((p[0], p[1], p[2] + r + .016), yaw, 0)
    c, F_ = q(0, 0, 0), q.F
    turnpart(M, [(0, -.024), (r * .80, -.024), (r * .97, -.018), (r, -.010), (r, .014), (r * 1.03, .016), (r * 1.03, .022), (r * .96, .024), (r * .93, .020)], c, F_, mat, 40, bone, caps=(False, False))

    def dial(d):
        for i in range(60):
            a = rad(6 * i)
            k = .92 if i % 5 else .86
            d.paint("decal", d.path([(k * d.w / 2 * math.sin(a), k * d.w / 2 * math.cos(a)), (.97 * d.w / 2 * math.sin(a), .97 * d.w / 2 * math.cos(a))]) - (.0004 if i % 5 else .0009) * K, 1.0)
        for i in range(1, 13):
            a = rad(30 * i)
            d.text(str(i), .70 * d.w / 2 * math.sin(a), .70 * d.w / 2 * math.cos(a), .0105 * K, 0, "decal", .15)
    face(M, S, g3(*q(0, .0185, 0)), q.X, q.Z, 1.86 * r * K, 1.86 * r * K, "white_", dial, .0012 * K, bone=bone, bev=.0002 * K, step=.02 * K, lip=.002 * K)
    hr, mn = hands
    for a, L, w in ((30 * (hr + mn / 60), .52, .0042), (6 * mn, .78, .0028), (200, .40, .0010)):
        d_ = q.X * math.sin(rad(a)) + q.Z * math.cos(rad(a))
        o = g3(*q(0, .0205, 0)) + d_ * r * K * (L / 2 - .08)
        box(M, (o, np.cross(d_, F_), d_, F_), (w * K, r * L * K, .0006 * K), "black_", bone, .0001 * K, 1)
    drum(M, q(0, .0202, 0), F_, .0036, .002, "steel", 12, .0004, bone)
    n = 28
    P = [q(r * .96 * math.cos(a), .0232, r * .96 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n)]
    for s in (-1, 1):
        o = q(s * r * .62, -.002, r * 1.02)
        ax = unit(q.Z + q.X * s * .55)
        turnpart(M, [(.0035, -.010), (.0035, .004), (.024, .004), (.0245, .008), (.021, .016), (.012, .022), (0, .024)], o, ax, "steel", 24, bone)
        turnpart(M, [(.0045, .022), (.0045, .028), (0, .029)], o, ax, "steel", 10, bone)
        run(M, [q(s * r * .56, .0, -r * .80), q(s * r * .82, 0, -r - .016)], .0040, "steel", 8, 0, bone)
    run(M, [q(0, -.002, r * .95), q(0, -.002, r * 1.34)], .0022, "steel", 6, 0, bone)
    box(M, (g3(*q(0, -.002, r * 1.36)), q.X, q.F, q.Z), (.020 * K, .007 * K, .009 * K), "steel", bone, .001 * K, 1)
    run(M, [q(-r * .40, -.002, r * 1.44), q(-r * .30, -.002, r * 1.72), q(r * .30, -.002, r * 1.72), q(r * .40, -.002, r * 1.44)], .0026, "steel", 7, .02, bone)
    pane(S, [q(-r * .72, .0236, -r * .72), q(r * .72, .0236, -r * .72), q(r * .72, .0236, r * .72), q(-r * .72, .0236, r * .72)])


def remote(M, S, p, yaw=0, L=.19, w=.046, bone=RT):
    q = place(p, yaw)
    box(M, (g3(*q(0, 0, .010)), q.X, q.F, q.Z), (w * K, L * K, .017 * K), "black_", bone, .0055 * K, 3)
    box(M, (g3(*q(0, L * .40, .0195)), q.X, q.F, q.Z), (.010 * K, .010 * K, .003 * K), "red_", bone, .001 * K, 2)
    for i in range(6):
        for j in range(3):
            if i == 2 and j != 1:
                continue
            box(M, (g3(*q((j - 1) * .0125, L * (.24 - .115 * i), .0192)), q.X, q.F, q.Z), (.0088 * K, .0072 * K, .0026 * K), "blue", bone, .0008 * K, 1)
    turnpart(M, [(.0125, .0), (.0125, .0024), (.0112, .0030), (.0058, .0030), (.0050, .0022), (0, .0022)], q(0, L * (.24 - .115 * 2), .0184), q.Z, "blue", 20, bone)


def planks(M, S, x, f, z, w, l, th, mat, n=1, look="up", axis="x", bev=.004, gap=.002, bone=RT):
    """Solid boards side by side. axis: which way the grain runs."""
    for i in range(n):
        if axis == "x":
            cube(M, x, f + (i - (n - 1) / 2) * l / n, z, w, l / n - gap * (n > 1), th, mat, bev, 2, bone=bone)
        else:
            cube(M, x + (i - (n - 1) / 2) * w / n, f, z, w / n - gap * (n > 1), l, th, mat, bev, 2, bone=bone)


def carton(M, S, p, w, l, h, yaw=0, words=("THIS WAY UP",), open_=False, seed=1, mat="card", tape="tape_", bone=RT):
    """Corrugated cardboard box, taped, a little crushed. open_: flaps up."""
    q = place(p, yaw)
    g = np.random.default_rng(seed)

    def side(d):
        for _ in range(3):
            a = [(g.uniform(-.5, .5) * d.w, g.uniform(-.5, .5) * d.t)]
            a.append((a[0][0] + g.uniform(-.1, .1) * K, a[0][1] + g.uniform(-.06, .06) * K))
            d.groove(d.path(a), .002 * K, .0020 * K, .15)
        d.h += (.0005 * K * np.sin(d.x * 2 * math.pi / (.0075 * K))).astype(np.float32)
        for i, t in enumerate(words):
            d.text(t, 0, (.12 - .20 * i) * d.t, min(.11 * d.t, .85 * d.w / max(len(t), 1) / .9), 0, "decal", .15)
        d.stain(g.uniform(-.4, .4) * d.w, -.45 * d.t, .10 * K, .5)
    F, R = [(q.F, q.X * 1, w, l), (-q.F, -q.X, w, l), (q.X, -q.F, l, w), (-q.X, q.F, l, w)], None
    if open_:
        box(M, (g3(*q(0, 0, .004)), q.X, q.F, q.Z), ((w - .008) * K, (l - .008) * K, .005 * K), mat, bone, .001 * K, 1)
    if not open_:
        box(M, (g3(*q(0, 0, h / 2)), q.X, q.F, q.Z), ((w - .006) * K, (l - .006) * K, (h - .006) * K), mat, bone, .004 * K, 1)
    for n_, r_, ww, dd in F:
        o = g3(*q(0, 0, h / 2)) + n_ * (dd / 2 - .004) * K
        face(M, S, o, np.cross(q.Z, n_), q.Z, ww * K, h * K, mat, side, .004 * K, bone=bone, bev=.0012 * K, step=.12 * K, lip=.008 * K)
        if open_:
            box(M, (o - n_ * .001 * K, np.cross(q.Z, n_), q.Z, n_), ((ww - .004) * K, (h - .002) * K, .003 * K), mat, bone, .0008 * K, 1)
            t = g.uniform(100, 150)
            u = unit(n_ * math.sin(rad(t)) + q.Z * -math.cos(rad(t)) * 1.0)
            u = u if u[2] > -.5 else -u
            box(M, (g3(*q(0, 0, h)) + n_ * (dd / 2 - .002) * K + u * dd * .23 * K, np.cross(q.Z, n_), u, np.cross(np.cross(q.Z, n_), u)), ((ww - .006) * K, dd * .46 * K, .0035 * K), mat, bone, .0008 * K, 1)
    if not open_:
        face(M, S, g3(*q(0, 0, h - .004)), q.X, -q.F, w * K, l * K, mat, lambda d: (d.groove(np.abs(d.y) - .0008 * K, .002 * K, .002 * K, .8), d.stain(.1 * d.w, .2 * d.t, .06 * K, .5)), .004 * K, bone=bone, bev=.0012 * K, step=.12 * K, lip=.008 * K)
        for z, L_, ax_ in ((h + .0008, w + .001, q.X),):
            box(M, (g3(*q(0, 0, z)), q.X, q.F, q.Z), (L_ * K, .050 * K, .0008 * K), tape, bone, .0002 * K, 1)
        for s in (-1, 1):
            box(M, (g3(*q(s * (w / 2 + .0008), 0, h - .035)), q.F, q.Z, q.X * s), (.050 * K, .072 * K, .0008 * K), tape, bone, .0002 * K, 1)


def bottle(M, p, r, h, mat, cap="white_", neck=.32, bone=RT, yaw=0, pitch=0, roll=0):
    q = place(p, yaw, pitch, roll)
    turnpart(M, [(0, .003), (r * .85, 0), (r, r * .14), (r, h * .66), (r * .92, h * .72), (r * neck, h * .84), (r * neck, h * .90)], p, q.Z, mat, 24, bone)
    turnpart(M, [(r * neck * 1.12, h * .88), (r * neck * 1.15, h * .885), (r * neck * 1.15, h * .99), (r * neck * 1.0, h), (0, h)], p, q.Z, cap, 18, bone)


def paint_can(M, S, p, r=.085, h=.19, mat="white_", drip="red_", label="", yaw=0, lid=True, bone=RT, seed=1, handle=True):
    """Tin of house paint with what is left of it run down the side."""
    q = place(p, yaw)
    turnpart(M, [(0, .004), (r * .96, .004), (r * .98, 0), (r, .002), (r, .008), (r * .985, .010), (r * .985, h - .012), (r, h - .010), (r * 1.01, h - .004), (r, h), (r * .93, h), (r * .92, h - .008)], p, Z_, "steel", 32, bone, caps=(False, False))
    turnpart(M, [(r * .990, .014), (r * .994, .015), (r * .994, h - .018), (r * .990, h - .017)], p, Z_, mat, 32, bone, caps=(False, False))
    if lid:
        turnpart(M, [(r * .925, h - .004), (r * .90, h - .001), (r * .84, h - .001), (r * .82, h - .006), (0, h - .006)], p, Z_, "steel", 32, bone, caps=(False, False), drawn=True)
        g = np.random.default_rng(seed)
        turnpart(M, [(r * .60, h - .0058), (r * .55, h - .0044), (0, h - .0040)], p, Z_, drip, 24, bone, caps=(False, False))
    else:
        turnpart(M, [(r * .92, h * .62), (0, h * .62)], p, Z_, drip, 28, bone, wear=False, caps=(False, False))
    g = np.random.default_rng(seed + 7)
    for a, L in ((200 + yaw, .55), (212 + yaw, .30), (224 + yaw, .75), (239 + yaw, .22)):
        a = rad(a)
        d = vec(math.cos(a), math.sin(a), 0)
        P_ = [(p[0] + d[0] * r * 1.012, p[1] - d[1] * r * 1.012, p[2] + h - .003 - L * h * k) for k in np.linspace(0, 1, 5)]
        run(M, P_, .0042 * g.uniform(.7, 1.2), drip, 7, 0, bone)
    if label:
        face(M, S, g3(p[0], p[1] + r * .97, p[2] + h * .47), X_, Z_, r * 1.1 * K, h * .42 * K, "paper", lambda d: (d.paint("accent", -(d.y - d.t * .18), .9), d.text(label, 0, -.12 * d.t, .022 * K, 0, "decal", .16)), .0012 * K, bone=bone, bev=.0003 * K, step=.03 * K, lip=.003 * K)
    if handle:
        run(M, [q(-r * 1.01, 0, h * .84), q(-r * 1.04, .03, h * .70), q(-r * .6, r * .98, h * .40), q(0, r * 1.18, h * .30), q(r * .6, r * .98, h * .40), q(r * 1.04, .03, h * .70), q(r * 1.01, 0, h * .84)], .0018, "steel", 6, .04, bone)


def basis(p, X, F):
    """Any frame: X and F are directions given as (right, front, up); the third axis follows."""
    X, F = np.array(X, float) / np.linalg.norm(X), np.array(F, float)
    F = F - X * (F @ X)
    F /= np.linalg.norm(F)
    Z = np.cross(X, F)                                                        # the same hand as place()
    p = np.array(p, float)
    f = lambda a, b, c: tuple(p + X * a + F * b + Z * c)
    f.X, f.F, f.Z = (vec(v[0], -v[1], v[2]) for v in (X, F, Z))
    return f


def lean_back(x, f, z, deg, yaw=0, spin=0):
    """Frame of a cushion standing up: across, up, thickness toward the front."""
    a, y, s = rad(deg), rad(yaw), rad(spin)
    X, U = np.array((-math.cos(y), -math.sin(y), 0)), np.array((math.sin(y) * math.sin(a), -math.cos(y) * math.sin(a), math.cos(a)))
    return basis((x, f, z), X * math.cos(s) + U * math.sin(s), U * math.cos(s) - X * math.sin(s))


def _shade(G):
    """Lampshade cloth with the bulb behind it."""
    def fn(N):
        x = N.xyz()
        w = N.mul(N.math("SINE", N.mul(N.add(x[0], x[1]), 1500)), N.math("SINE", N.mul(x[2], 1500)))
        n1 = N.noise(9, 4)
        return dict(color=N.mix(n1, *G["shadec"][:2]), rough=.9, metal=0.0, height=N.add(N.mul(w, .00018), N.mul(n1, .0003)), emit=N.mix(n1, *G["shadec"][2:]), power=1.0, round=0)
    return fn


def _spill(G):
    def fn(N):
        return dict(color=N.mix(N.noise(9, 4), (.060, .024, .008), (.095, .042, .014)), rough=.06, metal=0.0, height=N.mul(N.noise(14, 3), .0004), round=0)
    return fn


NATURE["shade"], NATURE["spill"] = _shade, _spill
YARD["shadec"] = ((.62, .55, .42), (.70, .62, .48), (.52, .30, .13), (.64, .38, .17))


# ------------------------------------------------------------------ hand tools ---
def on_wall(x, f, z, spin=0, look="front"):
    """Frame of a thing hanging flat on a wall: its length runs down, its face toward the room."""
    n = dict(front=(0, 1, 0), right=(1, 0, 0), left=(-1, 0, 0), back=(0, -1, 0))[look]
    side = np.cross(n, (0, 0, 1.0))
    a = rad(spin)
    X = np.array((0, 0, -1.0)) * math.cos(a) + side * math.sin(a)
    F = np.cross(np.array(n, float), X)
    return basis((x, f, z), X, F)


def handsaw(M, q, L=.52, mat="steel", grip="wood"):
    h = L * .20
    prism(M, [(-L / 2 + .10, -h * .62), (L / 2, -h * .62), (L / 2, -h * .20), (-L / 2 + .10, h * .46)], q.X, q.F, .0016, q(0, 0, .010), mat, .0004)
    n = 40
    prism(M, [(-L / 2 + .12 + (L - .125) * i / n, -h * .62 - (.004 if i % 2 else 0)) for i in range(n + 1)] + [(L / 2, -h * .55), (-L / 2 + .12, -h * .55)], q.X, q.F, .0018, q(0, 0, .0099), mat, .0001)
    ring = [(-.052, -.036), (.034, -.050), (.052, -.030), (.046, .018), (.056, .044), (.030, .052), (.004, .040), (-.030, .050), (-.056, .040), (-.050, .010), (-.062, -.020)]
    c = -L / 2 + .070
    P = [q(c + a, b, .011) for a, b in ring]
    run(M, P + P[:1], .0105, grip, 9, .016, ends=(False, False))
    run(M, [q(c + .030, .046, .011), q(c + .038, .0, .011), q(c + .030, -.045, .011)], .0100, grip, 9, .02)
    for a, b in ((.052, .018), (.046, -.020)):
        drum(M, q(c + a, b, .014), q.Z, .006, .0085, "brass", 12, .001)


def pliers(M, q, L=.19, grip="red_"):
    for s in (-1, 1):
        prism(M, [(-L * .5, s * .001), (-L * .5, s * .010), (-L * .22, s * .017), (-L * .14, s * .012), (-L * .10, s * .001)][::s], q.X, q.F, .009, q(0, 0, .011), "steel", .0012)
        run(M, [q(-L * .16, -s * .006, .0065), q(-L * .02, -s * .015, .0065), q(L * .20, -s * .030, .0065), q(L * .49, -s * .026, .0065)], lambda k: .0050 + .0014 * (k > 0), grip, 8, .03)
    drum(M, q(-L * .17, 0, .001), q.Z, .0125, .012, "steel", 18, .0015)


def tape(M, q, r=.036, mat="yellow_"):
    box(M, (g3(*q(0, 0, .016)), q.X, q.F, q.Z), (r * 2 * K, r * 1.9 * K, .032 * K), mat, RT, .008 * K, 3)
    drum(M, q(0, 0, .031), q.Z, r * .62, .003, "black_", 24, .001)
    box(M, (g3(*q(r * .9, -r * .8, .016)), q.X, q.F, q.Z), (.030 * K, .0012 * K, .019 * K), "steel", RT, .0003 * K, 1)


def level(M, q, L=.50, mat="yellow_"):
    for s in (-1, 1):
        box(M, (g3(*q(0, s * .022, .012)), q.X, q.F, q.Z), (L * K, .007 * K, .022 * K), mat, RT, .0015 * K, 1)
    box(M, (g3(*q(0, 0, .012)), q.X, q.F, q.Z), ((L - .004) * K, .040 * K, .006 * K), mat, RT, .001 * K, 1)
    for a in (-L * .36, 0, L * .36):
        box(M, (g3(*q(a, 0, .012)), q.X, q.F, q.Z), (.050 * K, .038 * K, .020 * K), "black_", RT, .003 * K, 2)
        drum(M, q(a - .020, 0, .021), q.X, .0055, .040, "vial", 12, .001)
    for a in (-L / 2, L / 2):
        box(M, (g3(*q(a, 0, .012)), q.X, q.F, q.Z), (.008 * K, .054 * K, .025 * K), "black_", RT, .002 * K, 1)


def clamp(M, q, L=.36, reach=.085, mat="blue"):
    box(M, (g3(*q(0, .0, .010)), q.X, q.F, q.Z), (L * K, .020 * K, .007 * K), "steel", RT, .001 * K, 1)
    for a, s in ((-L / 2 + .012, 1), (L * .10, -1)):
        prism(M, [(-.016, -.014), (.016, -.014), (.012, reach), (.002, reach + .008), (-.012, reach)], q.X, q.F, .020, q(a, 0, .020), mat, .003, 2)
    drum(M, q(-L / 2 + .026, reach - .010, .010), q.X, .011, .010, "steel", 14, .002)
    run(M, [q(L * .10 - .070, reach - .010, .010), q(L * .10 + .060, reach - .010, .010)], .0050, "steel", 9)
    drum(M, q(L * .10 - .080, reach - .010, .010), q.X, .012, .010, "steel", 14, .002)
    turnpart(M, [(0, 0), (.010, .002), (.014, .012), (.012, .080), (.014, .096), (.008, .104), (0, .105)], q(L * .10 + .055, reach - .010, .010), q.X, "wood", 14)


def vice(M, p, yaw=0, mat="blue", bone=RT):
    """Bench vice, jaws toward the front."""
    q = place(p, yaw)
    bx = lambda a, b, c, w, l, h, m, bev=.005, seg=2: box(M, (g3(*q(a, b, c)), q.X, q.F, q.Z), (w * K, l * K, h * K), m, bone, bev * K, seg)
    turnpart(M, [(.075, 0), (.078, .003), (.078, .014), (.052, .020), (.044, .045), (.050, .050)], q(0, 0, 0), Z_, mat, 28, bone)
    for a in (45, 135, 225, 315):
        c = q(.064 * math.cos(rad(a)), .064 * math.sin(rad(a)), .014)
        turnpart(M, [(.009, 0), (.009, .006), (.007, .008)], c, Z_, "steel", 6, bone)
    bx(0, -.012, .075, .080, .130, .055, mat, .012, 3)
    bx(0, -.030, .120, .120, .050, .050, mat, .010, 3)
    bx(0, .072, .080, .058, .130, .034, "steel", .003)
    bx(0, .115, .106, .120, .046, .075, mat, .012, 3)
    for b in (-.0025, .0885):
        bx(0, b, .138, .118, .008, .030, "steel", .0015, 1)
    bx(0, -.050, .150, .060, .055, .014, "steel", .003)
    run(M, [q(0, .135, .080), q(0, .175, .080)], .0125, "steel", 14, 0, bone)
    run(M, [q(-.075, .165, .052), q(.075, .165, .108)], .0060, "steel", 10, 0, bone)
    for s in (-1, 1):
        turnpart(M, [(0, -.010), (.008, -.007), (.010, 0), (.008, .007), (0, .010)], q(s * .075, .165, .080 + s * .028), q.X, "steel", 12, bone)


def bicycle(M, q, L=1.02, frame="blue", R=.335, bone=RT, turn_=18):
    """Bicycle seen from its right side. q: right = forward, front = toward the viewer, up; origin between the axles, on the ground."""
    p = lambda a, c, b=0.0: q(a, b, c)
    rear, front, bb = (-L * .43, R), (L * .57, R), (-.045, .275)
    seat_, head0, head1 = (-.205, .800), (.385, .800), (.418, .690)
    T = lambda pts, r, m=frame, seg=12, bend=0.0: run(M, [p(*c) for c in pts], r, m, seg, bend, bone)
    T([bb, seat_], .0155)
    T([bb, head1], .0185)
    T([(seat_[0] + .010, seat_[1] - .045), head0], .0165)
    T([(head0[0] - .006, head0[1] + .020), (head1[0] + .006, head1[1] - .020)], .0215)
    for s in (-1, 1):
        T([(*bb, s * .018), (bb[0] - .10, bb[1] + .010, s * .040), (rear[0], rear[1], s * .066)], .0088, bend=.05)
        T([(seat_[0] + .012, seat_[1] - .055, s * .012), (rear[0] + .09, rear[1] + .16, s * .048), (rear[0], rear[1], s * .066)], .0075, bend=.10)
        T([(head1[0] + .010, head1[1] - .030, s * .040), (head1[0] + .055, head1[1] - .16, s * .050), (front[0] - .03, front[1] + .055, s * .052), (front[0], front[1], s * .052)], .0110, bend=.09)
    cube_ = lambda a, c, b, w, l, h, m, bev=.004: box(M, (g3(*p(a, c, b)), q.X, q.F, q.Z), (w * K, l * K, h * K), m, bone, bev * K, 2)
    cube_(head1[0] + .008, head1[1] - .024, 0, .042, .110, .030, frame)
    drum(M, p(bb[0], bb[1], -.036), q.F, .021, .072, frame, 20, .002, bone)
    # wheels: tyre, rim, hub, spokes laced the usual way
    for (c, h), w in ((rear, .066), (front, .052)):
        turnpart(M, [(R - .038, -.0165), (R - .022, -.0205), (R - .006, -.0130), (R, 0), (R - .006, .0130), (R - .022, .0205), (R - .038, .0165)], p(c, h), q.F, "tyre", 56, bone, caps=(False, False))
        turnpart(M, [(R - .036, -.0125), (R - .036, .0125), (R - .050, .0110), (R - .057, 0), (R - .050, -.0110), (R - .036, -.0125)], p(c, h), q.F, "steel", 56, bone, caps=(False, False))
        turnpart(M, [(.008, -w), (.008, -.040), (.0225, -.036), (.0225, -.032), (.011, -.026), (.011, .026), (.0225, .032), (.0225, .036), (.008, .040), (.008, w)], p(c, h), q.F, "steel", 16, bone)
        for s in (-1, 1):
            turnpart(M, [(.011, 0), (.011, .006), (.007, .009), (0, .009)], p(c, h, s * w), q.F * s, "steel", 6, bone)
            for i in range(16):
                a = 2 * math.pi * (i + (.5 if s > 0 else 0)) / 16
                b = a + (1 if i % 2 else -1) * 1.15
                run(M, [p(c + .021 * math.cos(b), h + .021 * math.sin(b), s * .034), p(c + (R - .052) * math.cos(a), h + (R - .052) * math.sin(a), s * .003)], .00125, "steel", 4, 0, bone, ends=(False, False))
        # mudguard and brake
        arc = [(c + (R + .020) * math.cos(a), h + (R + .020) * math.sin(a)) for a in np.linspace(rad(200 if c < 0 else 178), rad(60 if c < 0 else 48), 17)]
        rows = []
        for i, (x, z) in enumerate(arc):
            n = unit(q.X * (x - c) + q.Z * (z - h))
            rows.append([np.asarray(g3(*p(x, z)), float) + (n * -(.010 * (k / 3.0) ** 2) + q.F * .0085 * k) * K for k in np.linspace(-3, 3, 9)] + [np.asarray(g3(*p(x, z)), float) + (n * (-(.010 * (k / 3.0) ** 2) - .0014) + q.F * .0085 * k) * K for k in np.linspace(3, -3, 9)])
        grid_tube(M, rows, "steel", bone)
    # cranks, chainring, chain, pedals
    turnpart(M, [(.018, .040), (.090, .040), (.094, .042), (.094, .045), (.090, .047), (.018, .047)], p(*bb), q.F, "steel", 40, bone, caps=(False, False))
    turnpart(M, [(.012, .036), (.036, .036), (.036, .046), (.012, .046)], p(*rear), q.F, "steel", 18, bone, caps=(False, False))
    ch = []
    r1, r2 = .094, .037
    for a in np.linspace(rad(-88), rad(92), 13):
        ch.append((bb[0] + r1 * math.cos(a), bb[1] + r1 * math.sin(a)))
    for a in np.linspace(rad(94), rad(268), 9):
        ch.append((rear[0] + r2 * math.cos(a), rear[1] + r2 * math.sin(a)))
    P = [p(x, z, .0435) for x, z in ch + ch[:1]]
    long_ = []
    for a, b in zip(P, P[1:]):
        a, b = np.array(a), np.array(b)
        n = max(1, int(np.linalg.norm(b - a) / .024))
        long_ += [tuple(a + (b - a) * i / n) for i in range(n)]
    for i, (a, b) in enumerate(zip(long_, long_[1:] + long_[:1])):
        a, b = np.array(a), np.array(b)
        d = vec((b - a)[0], -(b - a)[1], (b - a)[2])
        k = np.linalg.norm(d)
        if k > 1e-5:
            box(M, (g3(*((a + b) / 2)), d / k, q.F, np.cross(d / k, q.F)), (k * .82 * K, (.0045 if i % 2 else .0068) * K, .0085 * K), "gun", bone, .0008 * K, 1)
    for s in (-1, 1):
        e = (bb[0] + s * .150, bb[1] - s * .065)
        T([(*bb, s * .050), (*e, s * .062)], .0095, "steel", 10)
        run(M, [p(*e, s * .060), p(*e, s * .125)], .0060, "steel", 8, 0, bone)
        for k in (-1, 1):
            cube_(e[0] + k * .030, e[1], s * .098, .016, .078, .020, "tyre", .004)
        cube_(e[0], e[1], s * .136, .070, .006, .012, "steel", .001)
        cube_(e[0], e[1], s * .060, .070, .006, .012, "steel", .001)
    # saddle on its post
    T([(seat_[0] + .005, seat_[1] - .03), (seat_[0] - .022, seat_[1] + .085)], .0125, "steel")
    sx, sz = seat_[0] - .020, seat_[1] + .105
    L_ = [(-.135, .072, .030), (-.120, .080, .038), (-.075, .078, .042), (-.02, .046, .038), (.05, .026, .032), (.11, .019, .028), (.135, .010, .018)]
    grid_tube(M, [[g3(*p(sx + a, sz + (c_ * .55 * math.sin(k) if math.sin(k) > 0 else c_ * .30 * math.sin(k)) + .006 * (a < -.09), w * math.cos(k))) for k in np.linspace(0, 2 * math.pi, 21)[:-1]] for a, w, c_ in L_], "saddle", bone)
    # bars, stem, grips, levers, bell, basket-free lamp
    ca, sa = math.cos(rad(turn_)), math.sin(rad(turn_))
    H0 = (head0[0] - .016, head0[1] + .080)
    bar = lambda a, b, c_: p(H0[0] + a * ca - b * sa, H0[1] + c_, b * ca + a * sa)
    T([(head0[0] - .004, head0[1] + .015), H0], .0125, "steel")
    run(M, [bar(0, 0, -.004), bar(.075, 0, .012)], .0130, "steel", 12, 0, bone)
    run(M, [bar(-.06, -.300, .040), bar(.045, -.160, .038), bar(.075, -.060, .012), bar(.075, .060, .012), bar(.045, .160, .038), bar(-.06, .300, .040)], .0110, "steel", 12, .05, bone)
    for s in (-1, 1):
        run(M, [bar(-.062, s * .306, .040), bar(-.012, s * .232, .039)], .0160, "tyre", 12, 0, bone)
        run(M, [bar(.004, s * .205, .034), bar(.032, s * .225, .020), bar(-.022, s * .300, .012)], .0048, "steel", 7, .02, bone)
        run(M, [bar(.022, s * .200, .030), bar(.13, s * .10, .06), bar(.12, s * .02, -.05), bar(.03, 0, -.12)], .0028, "black_", 6, .08, bone)
    turnpart(M, [(0, .030), (.018, .026), (.026, .014), (.027, .004), (.020, 0)], bar(.030, .125, .048), q.Z, "steel", 20, bone)
    c = bar(.125, 0, -.010)
    turnpart(M, [(0, -.055), (.018, -.050), (.030, -.020), (.034, 0), (.034, .006), (.030, .008), (.028, .004), (0, .002)], c, q.X * ca + q.F * sa, "steel", 24, bone)
    cube_(rear[0] - .20, rear[1] + .30, 0, .020, .040, .040, "red_", .006)


def broom(M, a, b, head="yellow_", w=.34, bone=RT):
    """Broom leaning from its head a to the end of the stick b."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    run(M, [tuple(a + d * .06), tuple(b)], .0115, "wood_z", 12, 0, bone)
    q = basis(tuple(a), (1, 0, 0), np.cross(d, (1, 0, 0)))
    s = 1 if vec(q.Z[0], q.Z[1], q.Z[2]) @ vec(d[0], -d[1], d[2]) > 0 else -1
    box(M, (g3(*q(0, 0, s * .045)), q.X, q.F, q.Z), (w * K, .055 * K, .030 * K), head, bone, .008 * K, 2)
    g = np.random.default_rng(3)
    for i in range(26):
        for j in (-1, 0, 1):
            x = (i / 25 - .5) * (w - .025)
            run(M, [q(x, j * .015, s * .034), q(x * 1.06 + g.normal(0, .003), j * .024 + g.normal(0, .004), -s * .022)], .0042, "bristle", 5, 0, bone)


def bar(M, a, b, w, h, mat, bone=RT, up=(0, 0, 1)):
    """Plain square bar without bevels, for gratings and the like."""
    a, b, up = np.array(a, float), np.array(b, float), np.array(up, float)
    d = b - a
    L = np.linalg.norm(d)
    d /= L
    s = np.cross(d, up)
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    V, k = [], [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for p in (a, b):
        V += [g3(*(p + s * i * w / 2 + u * j * h / 2)) for i, j in k]
    F = [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i + 4, (i + 1) % 4 + 4, (i + 1) % 4, i) for i in range(4)]
    P = np.array(V)
    f = F[2]
    if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[1]]) @ (P[list(f)].mean(0) - P.mean(0)) < 0:
        F = [q[::-1] for q in F]
    q = {0: (0, 0), 1: (w, 0), 2: (w, h), 3: (0, h)}
    U = []
    for f in F:
        if len({v // 4 for v in f}) == 1:
            U.append([(q[v % 4][0] * K, q[v % 4][1] * K) for v in f])
        else:
            i = min(v % 4 for v in f) if {v % 4 for v in f} != {0, 3} else 3
            ln = (w, h, w, h)[i]
            U.append([((v // 4) * L * K, (0 if v % 4 == i else ln) * K) for v in f])
    M.add(V, F, U, mat, bone, wear=[.55] * 8)


def grate(M, x0, x1, f0, f1, z, mat="steel", pitch=.034, h=.030, t=.005, rods=.10, frame=True, along="f", bone=RT, tilt=None):
    """Open steel grating: bearing bars on edge, thin cross rods, a flat frame. along: the way the bars run."""
    P = tilt or (lambda x, f, c: (x, f, c))
    if along == "f":
        for i in range(1, max(2, round((x1 - x0) / pitch))):
            x = x0 + (x1 - x0) * i / max(2, round((x1 - x0) / pitch))
            bar(M, P(x, f0, z - h / 2), P(x, f1, z - h / 2), t, h, mat, bone)
        for i in range(1, max(2, round((f1 - f0) / rods))):
            f = f0 + (f1 - f0) * i / max(2, round((f1 - f0) / rods))
            bar(M, P(x0, f, z - .004), P(x1, f, z - .004), .006, .006, mat, bone)
    else:
        for i in range(1, max(2, round((f1 - f0) / pitch))):
            f = f0 + (f1 - f0) * i / max(2, round((f1 - f0) / pitch))
            bar(M, P(x0, f, z - h / 2), P(x1, f, z - h / 2), t, h, mat, bone)
        for i in range(1, max(2, round((x1 - x0) / rods))):
            x = x0 + (x1 - x0) * i / max(2, round((x1 - x0) / rods))
            bar(M, P(x, f0, z - .004), P(x, f1, z - .004), .006, .006, mat, bone)
    if frame:
        for f in (f0, f1):
            bar(M, P(x0, f, z - h / 2), P(x1, f, z - h / 2), .007, h * 1.12, mat, bone)
        for x in (x0, x1):
            bar(M, P(x, f0, z - h / 2), P(x, f1, z - h / 2), .007, h * 1.12, mat, bone)


def extinguisher(M, S, p, mat="red_", yaw=0, bone=RT):
    """Fire extinguisher on its bracket; p: foot of the bottle."""
    q = place(p, yaw)
    turnpart(M, [(0, .006), (.060, 0), (.078, .012), (.080, .030), (.080, .385), (.072, .425), (.046, .455), (.022, .468), (.022, .485), (0, .486)], p, Z_, mat, 32, bone)
    turnpart(M, [(.0808, .060), (.0808, .072)], p, Z_, "steel", 32, bone, caps=(False, False))
    face(M, S, g3(*q(0, .0785, .235)), q.X, q.Z, .100 * K, .150 * K, "white_", lambda d: (d.paint("accent", -(d.y - .040 * K)), d.text("FOAM", 0, .056 * K, .018 * K, 0, "decal", .17), [d.paint("decal", d.box(0, (.020 - .014 * i) * K, .070 * K, .004 * K), .7) for i in range(5)]), .0012 * K, bone=bone, bev=.0003 * K, step=.03 * K, lip=.003 * K)
    turnpart(M, [(.017, .482), (.017, .505), (.013, .510), (.013, .535), (0, .536)], p, Z_, "brass", 14, bone)
    box(M, (g3(*q(0, .030, .520)), q.X, q.F, q.Z), (.022 * K, .100 * K, .010 * K), "steel", bone, .002 * K, 1)
    box(M, (g3(*q(0, .034, .550)), q.X, unit(q.F + q.Z * .28), unit(q.Z - q.F * .28)), (.022 * K, .115 * K, .008 * K), "steel", bone, .002 * K, 1)
    turnpart(M, [(.016, 0), (.016, .008), (.013, .010), (0, .010)], q(-.016, 0, .508), -q.X, "steel", 16, bone)
    run(M, [q(.014, 0, .515), q(.050, 0, .520), q(.108, .010, .470), q(.112, .018, .300), q(.106, .022, .180)], .0085, "hose", 9, .05, bone)
    turnpart(M, [(.0105, 0), (.013, -.020), (.018, -.075), (.0165, -.076), (.011, -.02)], q(.106, .022, .190), Z_, "hose", 14, bone, caps=(False, False))
    for z in (.10, .36):
        box(M, (g3(*q(0, -.088, z)), q.X, q.F, q.Z), (.060 * K, .020 * K, .040 * K), "steel", bone, .003 * K, 1)


def rounded(w, l, r, n=5):
    """Rounded rectangle, anticlockwise, about (w x l)."""
    out = []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            a = rad(a0 + 90 * k / n)
            out.append((cx * (w / 2 - r) + r * math.cos(a), cy * (l / 2 - r) + r * math.sin(a)))
    return out


def folded(M, q, w, l, r, prof, mat, bone=RT, floor=None, n=5, inner=False):
    """Pressed steel tray: one rounded rectangle after another. prof: [(how far in from the outline, height)];
    floor: which ends are closed ("first", "last"); inner: a liner, seen from inside."""
    V, F, U = [], [], []
    acc = 0.0
    for i, (d, z) in enumerate(prof):
        ring = rounded(w - 2 * d, l - 2 * d, max(r - d, .0008), n)
        V += [g3(*q(a, b, z)) for a, b in ring]
        N = len(ring)
        if i:
            step_ = math.hypot(d - prof[i - 1][0], z - prof[i - 1][1])
            s = 0.0
            for k in range(N):
                j = (k + 1) % N
                e = math.dist(ring[k], ring[j])
                F.append(((i - 1) * N + k, (i - 1) * N + j, i * N + j, i * N + k))
                U.append([(s * K, acc * K), ((s + e) * K, acc * K), ((s + e) * K, (acc + step_) * K), (s * K, (acc + step_) * K)])
                s += e
            acc += step_
    N = 4 * (n + 1)
    for end, i in (("first", 0), ("last", len(prof) - 1)):
        if floor and end in floor:
            f = [i * N + k for k in range(N)]
            f = f[::-1] if end == "first" else f
            d = prof[i][0]
            ring = rounded(w - 2 * d, l - 2 * d, max(r - d, .0008), n)
            F.append(tuple(f))
            U.append([(ring[v - i * N][0] * K + 20, ring[v - i * N][1] * K) for v in f])
    V = np.array(V)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in V]
    for f in F:
        bm.faces.new([vs[k] for k in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    idx = {v: i for i, v in enumerate(vs)}
    FF, UU = [], []
    for f, face_, u in zip(F, list(bm.faces), U):
        uv = dict(zip(f, u))
        o = [idx[v] for v in face_.verts]
        FF.append(tuple(o))
        UU.append([uv[k] for k in o])
    bm.free()
    if inner:
        FF, UU = [f[::-1] for f in FF], [u[::-1] for u in UU]
    M.add(V, FF, UU, mat, bone)


def grown(P, d):
    """Closed anticlockwise outline moved outward by d."""
    P = [np.array(p, float) for p in P]
    out = []
    for a, b, c in zip(P[-1:] + P[:-1], P, P[1:] + P[:1]):
        n1, n2 = [np.array((v[1], -v[0])) / (np.linalg.norm(v) + 1e-12) for v in (b - a, c - b)]
        n = n1 + n2
        out.append(tuple(b + n * d / max(.35, 1 + n1 @ n2)))
    return out


def smoothed(P, r):
    """Closed outline with round corners."""
    a, b = np.array(P[0], float), np.array(P[-1], float)
    m = tuple((a + b) / 2)
    q = fillet([(*m, 0), *[(*p, 0) for p in P], (*m, 0)], r)
    return [(float(p[0]), float(p[1])) for p in q[:-1]]


def foam(M, q, outer, holes, z, mat, soft=.0022, bone=RT):
    """Cut foam seen from above: outer outline, holes = [(outline, depth)], top at height z of frame q. Real recesses with soft lips."""
    from mathutils.geometry import delaunay_2d_cdt
    ccw = lambda P: P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]
    up = 1 if np.cross(q.X, q.F) @ q.Z > 0 else -1

    def fill(loops, zz, off):
        P, E = [], []
        for L_ in loops:
            b = len(P)
            P += [Vector(p) for p in L_]
            E += [(b + i, b + (i + 1) % len(L_)) for i in range(len(L_))]
        v, _, f, *_ = delaunay_2d_cdt(P, E, [], 0, 1e-7)
        keep = []
        for t in f:
            c = sum((v[i] for i in t), Vector((0, 0))) / len(t)
            hits = sum(1 for (i, j) in E if (P[i].y > c.y) != (P[j].y > c.y) and c.x < (P[j].x - P[i].x) * (c.y - P[i].y) / (P[j].y - P[i].y) + P[i].x)
            if hits % 2:
                keep.append(tuple(t))
        keep = [t if (sum(v[a].x * v[b].y - v[b].x * v[a].y for a, b in zip(t, t[1:] + t[:1])) > 0) == (up > 0) else t[::-1] for t in keep]
        M.add([g3(*q(p.x, p.y, zz)) for p in v], keep, [[(v[i].x * K + off, v[i].y * K) for i in t] for t in keep], mat, bone)
    holes = [(ccw(list(P)), d) for P, d in holes]
    fill([ccw(list(outer))] + [grown(P, soft) for P, _ in holes], z, 0)
    for k, (P, d) in enumerate(holes):
        rings = [(grown(P, soft), z), (grown(P, soft * .30), z - soft * .30), (P, z - soft), (P, z - d)]
        V, F, U = [g3(*q(a, b, h)) for R, h in rings for a, b in R], [], []
        N = len(P)
        for i in range(3):
            s = 0.0
            for a in range(N):
                b = (a + 1) % N
                e = math.dist(P[a], P[b])
                f = (i * N + a, i * N + b, (i + 1) * N + b, (i + 1) * N + a)
                uu = [(s * K, 40 + k + rings[i][1] * K), ((s + e) * K, 40 + k + rings[i][1] * K), ((s + e) * K, 40 + k + rings[i + 1][1] * K), (s * K, 40 + k + rings[i + 1][1] * K)]
                F.append(f if up > 0 else f[::-1])
                U.append(uu if up > 0 else uu[::-1])
                s += e
        M.add(V, F, U, mat, bone)
        fill([P], z - d, 20)


def egg_crate(M, q, w, l, h, mat, pitch=.024, n=4, bone=RT):
    """Dimpled packing foam, bumps toward +up of frame q."""
    nx, ny = int(w / pitch) * n, int(l / pitch) * n
    V, U0 = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            a, b = (i / nx - .5) * w, (j / ny - .5) * l
            e = min(i, nx - i, j, ny - j) == 0
            V.append(g3(*q(a, b, 0 if e else h * (.42 + .58 * (.5 + .25 * (math.cos(2 * math.pi * a / pitch) + math.cos(2 * math.pi * b / pitch)))))))
            U0.append((a * K, b * K))
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    if np.cross(q.X, q.F) @ q.Z < 0:
        F = [f[::-1] for f in F]
    M.add(V, F, [[U0[v] for v in f] for f in F], mat, bone)


class Barrel:
    """Skin of a cylinder: t = metres along its axis from p, u = degrees round, 0 where `front` looks (Blender directions).
    On a standing one writing reads as usual; on a lying one turn it by 90."""

    def __init__(self, p, ax, r, front=(0, -1, 0)):
        self.o, self.a, self.r = np.asarray(g3(*p), float), unit(np.asarray(ax, float)), r
        f = np.asarray(front, float)
        self.f = unit(f - self.a * (f @ self.a))
        self.s = np.cross(self.a, self.f)

    def out(self, u):
        return self.f * math.cos(rad(u)) + self.s * math.sin(rad(u))

    def rr(self, t):
        return self.r(t) if callable(self.r) else self.r

    def P(self, t, u):
        return self.o + (self.a * t + self.out(u) * self.rr(t)) * K

    def C(self, t, u):
        return self.o + self.a * t * K

    def N(self, t, u):
        if not callable(self.r):
            return self.out(u)
        k = (self.r(t + .001) - self.r(t - .001)) / .002
        return unit(self.out(u) - self.a * k)

    def at(self, t, u, off=0.0):
        """Real place coordinates of a point on the skin."""
        p = self.P(t, u) + self.N(t, u) * off * K
        return (p[0] / K, -p[1] / K, p[2] / K)


def wrap(M, B, t0, t1, u0, u1, mat, art=None, off=0.0, th=.0015, bev=.0006, step=.02, lip=.002, bone=RT, seed=None):
    """Curved plate on a Barrel, all in real metres."""
    plate(M, B, (t0, t1), (u0, u1), off * K, th * K, mat, bone, bev=bev * K, step=step * K, lip=lip * K, art=art, seed=seed)


def lined(name, base, gleam=.35, glow=None, power=5.0):
    """Machined metal: fine tool marks, oily patches, a little wear. base: colour."""
    def make(G):
        def fn(N):
            c = _Ch(N)
            n, f = N.noise(18, 5, .6), N.noise(260, 3)
            col = N.mix(n, base, tuple(q * .78 for q in base))
            col = N.mix(N.mul(N.step(.50, .74, N.noise(7, 5, .65)), .35), col, tuple(q * .45 for q in base))
            col = N.mix(c.decal, col, G["mark"])
            col = N.mix(N.mul(N.attr("wear"), .6), col, tuple(min(1, q * 1.5 + .08) for q in base))
            return dict(color=col, rough=N.add(gleam - .08, N.mul(f, .20)), metal=N.sub(1.0, c.decal), height=N.add(c.H, N.mul(f, .00006)), emit=N.mix(c.glow, (0, 0, 0), G["glow"]), power=power, round=.0008)
        return fn
    NATURE[name] = make
