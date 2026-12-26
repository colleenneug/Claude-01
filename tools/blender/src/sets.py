# ============================================================================
#  Strider field gear worn over real clothes: open helmets, light plates, pads, webbing, capes
# ============================================================================
CH_, AB_, LO_, PE_, HD_ = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-spine", "DEF-spine.006"


def art_web(d):
    """Woven nylon webbing."""
    d.h += (.00035 * np.sin(d.y * 2 * math.pi / .0024) * np.sin(d.x * 2 * math.pi / .0034)).astype(np.float32)
    for k in (.0040, .0085):
        d.stitch(np.abs(d.rim - k), d.arc, pitch=.0044, r=.0004)
    d.paint("cut", .0012 - d.rim, .5)


def quilt(d, p=.030, deep=.0030, lines=None, m=None):
    """Padding held down by rows of stitches. lines: where across (metres); m: only where m < 0."""
    k = np.abs(((d.z if lines is None else lines) / p) % 1 - .5) * p
    on_ = 1.0 if m is None else smooth(.002, -.004, m)
    d.h += (deep * np.sqrt(np.clip(1 - (1 - k / (p / 2)) ** 2, 0, 1)) * on_).astype(np.float32)
    d.stitch(np.maximum(k, -9 if m is None else m), d.x + (lines if lines is not None else 0), pitch=.0052, r=.0005, pucker=.0016)


def molle(d, z0, n, m, step=.0300, half=.0115, pitch=.038):
    """Rows of load-carrying webbing sewn to the vest wherever m < 0."""
    for i in range(n):
        q = np.maximum(np.abs(d.z - z0 - step * i) - half, m)
        d.raise_(q, .0019, .0010)
        d.paint("trim", q, 1.0)
        d.h += (.0003 * np.sin(d.x * 2 * math.pi / .0030) * (q < 0)).astype(np.float32)
        tack = np.maximum(np.abs((d.x / pitch) % 1 - .5) * pitch - .0016, q)
        d.groove(tack, .0009, .0012, .5)
        d.stitch(np.abs(np.abs(d.z - z0 - step * i) - half + .0022) + 9 * (m > 0), d.x, pitch=.0046, r=.0004)


def shoulder_straps(D, M, tree, x=.098, z0=1.395, a=(-6, 176), w=.042, mat="web", off=.0030, art=None, buckles=True):
    """Webbing from the chest plate over each shoulder to the back."""
    for s in (1, -1):
        c = vec(s * x, .004, z0)
        P, N = wrap_path(tree, c, [vec(s * .06, -math.cos(rad(q)), math.sin(rad(q))) for q in np.linspace(a[0], a[1], 27)], off, .45)
        strap(M, P, N, w, .0046, mat, "x", 40, art=art or art_web)
        if buckles and len(P) > 8:
            i = 5
            t = unit(P[i + 1] - P[i - 1])
            n = unit(N[i] - t * (N[i] @ t))
            box(M, (P[i] + n * .0052, np.cross(t, n), t, n), (w + .010, .030, .0060), "dark", CH_, .0016, 1)
            box(M, (P[i] + n * .0082, np.cross(t, n), t, n), (w * .55, .012, .0050), "gun", CH_, .0012, 1)


def pad(M, S, t, u, half_t, half_u, mat, bone, rise=.013, th=.0095, off=.002, art=None, trim="rubber", mirror=True):
    """Moulded cap on a knee or an elbow, on a rubber cushion."""
    e = [(0, u - half_u * .52), (.24, u - half_u * .88), (.45, u - half_u), (.62, u - half_u), (.80, u - half_u * .82), (1, u - half_u * .50)]
    f = [(a, 2 * u - b) for a, b in e]
    dome = lambda a, b: rise * (math.sin(math.pi * a) * math.sin(math.pi * b)) ** .7
    plate(M, S, (t - half_t * 1.10, t + half_t * 1.12), (u - half_u * 1.16, u + half_u * 1.16), off, .0065, trim, bone, bev=.0026, step=.020, lip=.005, mirror=mirror, back=True, h=lambda a, b: dome(a, b) * .8,
          U0=[(a, u + (b - u) * 1.16) for a, b in e], U1=[(a, u + (b - u) * 1.16) for a, b in f], art=lambda d: d.groove(np.abs((d.y / .0080) % 1 - .5) * .0080 - .0010, .0012, .0012, .3))
    plate(M, S, (t - half_t, t + half_t), (u - half_u, u + half_u), off + .0060, th, mat, bone, bev=.0032, step=.018, lip=.007, mirror=mirror, U0=e, U1=f,
          h=lambda a, b: dome(a, b) + .004 * bump(b, .5, .16) * math.sin(math.pi * a), art=art or art_jog(.0080, .0038, .0030, cuts=[[(-1, .28), (-.42, .28), (-.20, .06), (.20, .06), (.42, .28), (1, .28)]]))


def limb_strap(M, S, t, u, bone, w=.024, mat="web", off=.0010, half=60, mirror=True, buckle_at=None):
    """Strap round a limb behind a pad."""
    surf_strap(M, S, [(t, u + half + (360 - 2 * half) * i / 14) for i in range(15)], off, w, .0034, mat, bone, n=22, mirror=mirror, art=art_web)
    if buckle_at is not None:
        buckle(M, on(S, t, buckle_at, off + .0030), w + .004, w + .008, bone, mirror)


# ----------------------------------------------------------------- helmets ---
def crest_sheet(K, side=66):
    """The top of a helmet as one sheet: t = angle front (0) over the top (90) to the nape (180), u = tilt to the side."""
    c = K.C(0, 0)
    from mathutils.bvhtree import BVHTree
    es, us = np.linspace(-24, 89.5, 26), np.arange(-180, 180, 8)
    V = [tuple(K.P(e, u)) for e in es for u in us]
    n = len(us)
    tr = BVHTree.FromPolygons(V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(es) - 1) for j in range(n)])
    ts, ws = np.arange(-6, 193, 6.0), np.arange(-side, side + .1, 6.0)
    G = np.zeros((len(ts), len(ws), 3))
    for i, t in enumerate(ts):
        for j, w in enumerate(ws):
            d = unit(vec(math.sin(rad(w)), -math.cos(rad(w)) * math.cos(rad(t)), math.cos(rad(w)) * math.sin(rad(t))))
            h = tr.ray_cast(Vector(c + d * .4), Vector(-d), .4)
            G[i, j] = np.array(h[0]) if h[0] is not None else c + d * np.linalg.norm(K.P(89, 0) - c)
    return Net(G, ws, c, False, ts)


def chin_strap(D, M, K, mat="web", w=.017, cup=True, start=-6, ear=74):
    """Two straps from the helmet, under the jaw, with a small chin cup."""
    T = tree_of(D.skins[0])
    jaw = D.P.J["mouth"]
    low = vec(0, float(jaw[1]) + .022, float(jaw[2]) - .058)
    c = (vec(0, -.012, 1.712) + low) / 2 + vec(0, .004, .010)
    v = unit(low - vec(0, -.012, 1.712))
    P, N = wrap_path(T, c, [vec(math.sin(rad(q)), 0, 0) + v * math.cos(rad(q)) for q in np.linspace(-104, 104, 33)], .0016, .3)
    a, b = K.P(start, -ear), K.P(start, ear)
    P, N = [a] + P + [b], [K.N(start, -ear)] + N + [K.N(start, ear)]
    strap(M, P, N, w, .0024, mat, "x", 44, art=art_web)
    if cup:
        i = len(P) // 2
        t = unit(P[i + 1] - P[i - 1])
        n = unit(N[i] - t * (N[i] @ t))
        plate(M, Flat((P[i] + n * .0020, t, np.cross(n, t), n), .10), (-.0125, .0125), (-.030, .030), 0, .0040, "rubber", "DEF-jaw", bev=.0016, step=.010, lip=.003, back=True, U0=[(0, -.020), (.5, -.030), (1, -.020)], U1=[(0, .020), (.5, .030), (1, .020)])
    for s in (3, -4):
        p, n = P[s], N[s]
        t = unit(P[s + 1] - P[s - 1])
        n = unit(n - t * (n @ t))
        box(M, (p + n * .0030, np.cross(t, n), t, n), (w + .006, .012, .0040), "dark", "x", .0010, 1)


def open_helmet(D, name="07", gap=.0150, mat="enamel", lamp=True, antenna=True, cape=None):
    """Simple open-faced field helmet: shell, brow guard, side rails, ear cups, nape guard."""
    M, B = D.X, HD_
    K = skull(D, gap)
    A = crest_sheet(K)

    def low(u):                                                          # lower edge: brow, over the ear cups, down at the nape
        a = abs((u + 180) % 360 - 180)
        return float(np.interp(a, [0, 40, 62, 80, 112, 128, 180], [5.5, 4.5, 2.5, 3, 3, -15, -19]))
    lo = lambda b: low(-180 + 360 * b)
    # soft liner showing under the rim
    plate(M, K, (-20, 30), (-180, 180), -.0060, .0062, "rubber", B, bev=.0022, step=.022, lip=.004, back=True, T0=lambda b: lo(b) - 3.4, art=lambda d: d.groove(np.abs((d.x / .020) % 1 - .5) * .020 - .0008, .0012, .0014, .3))
    # main shell in two courses with a step between
    plate(M, K, (-20, 47), (-180, 180), .0004, .0080, mat, B, bev=.0030, step=.016, lip=.007, back=True, T0=lo,
          art=lambda d: (d.groove(np.abs(d.rim - .0085), .0012, .0013), d.paint("trim", .0036 - d.rim, .8),
                         [d.groove(np.maximum(np.abs(np.abs(d.x) - q * d.w) - .0002, d.rim * 0 - 1), .0012, .0013) for q in (.118, .355)],
                         [d.bolt(s_ * q * d.w, .10 * d.t, .0032) for q in (.075, .16, .315, .395) for s_ in (-1, 1)]))
    plate(M, K, (43, 87.5), (-180, 180), .0038, .0085, mat, B, bev=.0032, step=.018, lip=.006, T1=87.5, art=lambda d: (d.groove(np.abs(d.y + .30 * d.t), .0012, .0013), d.paint("trim", np.abs(d.y + .47 * d.t) - .0040, .7)))
    lathe(M, [(.0160, -.004), (.0160, .0045), (.0120, .0065), (.0120, .0090), (.0060, .0100), (.0008, .0100)], K.P(89.5, 0) + vec(0, 0, .0090), (0, 0, 1), "gun", B, 20)
    # keel, front to back
    plate(M, A, (34, 164), (-9, 9), .0110, .0065, "gun", B, bev=.0024, step=.014, lip=.005, U0=[(0, -4.5), (.10, -8), (.85, -9), (1, -5)], U1=[(0, 4.5), (.10, 8), (.85, 9), (1, 5)], h=lambda a, b: .0045 * (1 - abs(2 * b - 1)) * math.sin(math.pi * min(1, .15 + a)),
          art=lambda d: (art_jog(.0045, .0022, .0020)(d), d.paint("accent", np.maximum(np.abs(d.x) - .0046, np.abs(d.y) - d.t * .36), 1.0), [d.groove(np.abs(d.y - k * d.t), .0014, .0013) for k in (-.30, 0, .30)]))
    # side skins with numbers
    plate(M, A, (52, 128), (24, 56), .0108, .0052, mat, B, bev=.0024, step=.016, lip=.005, mirror=True, sided=True, U0=[(0, 30), (.2, 24), (.8, 24), (1, 30)], U1=[(0, 42), (.25, 56), (.7, 56), (1, 40)],
          art=lambda d: (art_jog(.0062, .0028, .0022, cuts=[[(-1, -.45), (.1, -.45), (.35, -.70), (1, -.70)]])(d), d.text(name, -.02 * d.w, .10 * d.t, .0180, -90) if d.side < 0 else emblem(d, 0, .10 * d.t, .0125)))
    # brow guard: a thick lip that throws a shadow over the eyes
    plate(M, K, (0, 24), (-62, 62), .0080, .0085, "gun", B, bev=.0030, step=.013, lip=.006, T0=lambda b: low(-62 + 124 * b) - 2.0 - 1.2 * bump(b, .5, .2), T1=[(0, 12), (.16, 17), (.34, 20), (.40, 24), (.60, 24), (.66, 20), (.84, 17), (1, 12)],
          h=lambda a, b: .0125 * (1 - a) ** 1.6 * math.sin(math.pi * b) ** .6, art=art_jog(.0055, .0026, .0022, cuts=[[(-.55, 1), (-.55, .1), (-.45, -.2), (-.45, -1)], [(.55, 1), (.55, .1), (.45, -.2), (.45, -1)]], slots=[(-.74, .1, .012, .008, 3, 0), (.74, .1, .012, .008, 3, 0)]))
    # rails and ear cups
    for s in (1, -1):
        plate(M, K, (6, 17.5), (s * 90 - 24, s * 90 + 24), .0080, .0072, "dark", B, bev=.0020, step=.018, lip=.004, art=lambda d: [d.sink(d.box(k * d.w / 7, 0, .0075, .0050, 0, .001), .0020, .0008) for k in (-2.4, -1.2, 0, 1.2, 2.4)])
        e, ear = ear_spot(D.P, s)
        n = unit(vec(s, .02, .03))
        o = vec(s * (np.abs(ear[:, 0]).max() + .0055), float(e[1]) + .002, float(e[2]) - .002)
        lathe(M, [(.030, -.026), (.0365, -.022), (.0385, -.010), (.0370, -.004)], o, n, "rubber", B, 28, scale=(.86, 1.10))
        lathe(M, [(.0385, -.0060), (.0400, -.0030), (.0400, .0070), (.0350, .0125), (.0270, .0140), (.0262, .0118), (.0172, .0118), (.0150, .0160), (.0050, .0170), (.0006, .0170)], o, n, "gun", B, 30, True and False, scale=(.86, 1.10))
        lathe(M, [(.0248, .0116), (.0248, .0134), (.0226, .0134)], o, n, "light", B, 28, wear=False, caps=(False, False), scale=(.86, 1.10))
        a = o + n * .002 + vec(0, -.004, .036)
        b = K.P(12, s * 93) + K.N(12, s * 93) * .016
        for dy in (-.013, .013):
            tube(M, [a + vec(0, dy, 0), (a + b) / 2 + n * .006 + vec(0, dy, 0), b + vec(0, dy, 0)], .0022, "steel", B, 7, 8)
        box(M, (b + n * .001, vec(0, 1, 0), unit(np.cross(n, vec(0, 1, 0))), n), (.042, .013, .009), "dark", B, .0022, 1)
        if s > 0:                                                        # talk-through boom
            ch = vec(.050, float(D.P.J["mouth"][1]) - .046, float(D.P.J["mouth"][2]) - .026)
            tube(M, [o + n * .004 + vec(0, -.030, -.014), o + vec(.002, -.058, -.034), ch], .0021, "dark", B, 7, 14)
            lathe(M, [(.0015, 0), (.0046, .002), (.0050, .013), (.0016, .016)], ch + vec(.006, .002, 0), unit(vec(-1, -.35, -.1)), "rubber", B, 10)
    # nape guard and size dial
    plate(M, K, (-22, 14), (126, 234), .0078, .0066, "gun", B, bev=.0026, step=.018, lip=.006, back=True, T0=lambda b: low(126 + 108 * b) - 1.5, T1=[(0, 2), (.25, 9), (.36, 14), (.64, 14), (.75, 9), (1, 2)], h=lambda a, b: .007 * (1 - a) ** 1.5,
          art=art_jog(.0060, .0028, .0024, slots=[(-.58, .1, .024, .012, 3, 0), (.58, .1, .024, .012, 3, 0)]))
    p, x, y, n = on(K, 0, 180, .0150)
    lathe(M, [(.0150, 0), (.0150, .005), (.0135, .0075), (.0090, .0075), (.0080, .0062), (.0005, .0062)], p, n, "dark", B, 18)
    if lamp:                                                             # small work light on the front mount
        p, x, y, n = on(K, 24, 0, .0165)
        plate(M, Flat((p, x, y, n)), (-.015, .017), (-.0165, .0165), 0, .0060, "dark", B, bev=.0020, step=.02, lip=.003, art=art_jog(0, .0018, .0018))
        q = p + n * .0045 + y * .002
        lathe(M, [(.0085, -.004), (.0105, 0), (.0105, .020), (.0120, .0215), (.0120, .0260), (.0098, .0270), (.0094, .0245)], q, vec(0, -1, .02), "gun", B, 20)
        lathe(M, [(.0095, .0246), (.0050, .0256), (.0004, .0258)], q, vec(0, -1, .02), "light", B, 18, wear=False)
    if antenna:
        p, x, y, n = on(K, 30, 118, .0150)
        q = p + n * .006
        plate(M, Flat((q, x, y, n)), (-.014, .024), (-.0085, .0085), -.006, .012, "dark", B, bev=.0020, step=.02, lip=.003)
        for off, tip, r in ((.0035, vec(.010, .040, .150), .0026), (-.0035, vec(.012, .030, .076), .0020)):
            o = q + x * off + y * .016
            tube(M, [o, o + tip * .3 + vec(0, -.004, 0), o + tip], [(0, r), (.35, r * .7), (1, r * .42)], "gun", B, 6, 9)
            lathe(M, [(r * 1.9, -.002), (r * 1.9, .013), (r * 1.3, .017)], o, tip, "gun", B, 10)
            lathe(M, [(.0022, -.002), (.0027, .004), (.0010, .007)], o + tip, tip, "light", B, 6, wear=False)
    chin_strap(D, M, K)
    return K


def shoulder_ball(D, obs, gap=.004, n=2.3, s=1):
    """A cap surface measured on the clothed shoulder. Hard caps sit on it."""
    T = tree_of(obs)
    c = SH + vec(-.004, 0, -.012)
    far = lambda d: next((np.linalg.norm(np.array(h[0]) / vec(s, 1, 1) - c) for h in [T.ray_cast(Vector((c + unit(d) * .3) * vec(s, 1, 1)), Vector(-unit(d) * vec(s, 1, 1)), .3)] if h[0] is not None), .08)
    r = lambda *ds: max(far(vec(*d)) for d in ds) + gap
    a, b, u = r((1, 0, .15), (1, 0, .4)), r((.3, 1, .2), (.3, -1, .2)), r((0, 0, 1), (.3, 0, 1))
    log("shoulder", round(a, 3), round(b, 3), round(u, 3))
    return Ball(c, (a, b, u), n=n)


# -------------------------------------------------------------------- cape ---
def torn_edge(W, seed=11, cuts=13, moth=3, deep=1.0):
    def holes(x, h, a):
        """> 0 where the cloth is gone. x: metres across, h: metres up from the hem, a: 0-1 across."""
        r = np.random.default_rng(seed)
        n = lambda f, p: np.sin(x * f + p + seed)
        k = .16 + .84 * smooth(.12, .46, a)                               # the short front corner is only a little worn
        out = (.010 + .014 * np.abs(n(41, 0)) + .026 * np.abs(n(13, 1.1)) ** 2 + .005 * np.abs(n(173, .4)) + .003 * np.abs(n(420, 2))) * deep * k - h
        for _ in range(cuts):
            c, d, w = r.uniform(.30, .97), r.uniform(.04, .15) * deep, r.uniform(.005, .014)
            cx = -W / 2 + c * W + .010 * np.sin(h * 34 + c * 20)
            out = np.maximum(out, np.where(h < d, w * (1 - np.minimum(h / d, 1)) ** .8 - np.abs(x - cx) + .0010 * np.sin(h * 900), -1))
        for _ in range(moth):
            cx, cy, q = r.uniform(-.40, .42) * W, r.uniform(.12, .24), r.uniform(.004, .009)
            out = np.maximum(out, q * (1 + .22 * np.sin(np.arctan2(h - cy, x - cx) * 2 + cx * 90) + .10 * np.sin(np.arctan2(h - cy, x - cx) * 7)) - np.hypot((x - cx) * 2.1, h - cy))
        return out
    return holes


def shoulder_cape(D, parts, lens=(.13, .18, .26, .34, .42, .47, .48, .46, .40), W=.66, seed=11, mark=.050, band=(.060, .088), clear=.016, bones=3, holes=None, art=None, tie=.115, route=None):
    """Short torn cape over the left shoulder, hung by Blender's cloth solver on whatever is worn beneath."""
    tr = tree_of(parts)
    raw = [vec(.104, -.120, 1.510), vec(.124, -.090, 1.535), vec(.137, -.046, 1.556), vec(.140, .000, 1.575), vec(.120, .085, 1.550), vec(.070, .15, 1.500), vec(.010, .18, 1.475), vec(-.050, .18, 1.455), vec(-.095, .18, 1.430)]
    out = [vec(.85, -.75, 0), vec(.95, -.5, 0), vec(1, -.25, 0), vec(1, .05, 0), vec(.9, .5, 0), vec(.55, .85, 0), vec(.15, 1, 0), vec(-.1, 1, 0), vec(-.3, 1, 0)]
    route = route or {}                                                  # another way round the body: dict(raw, out, reach, slope, x)
    raw, out = route.get("raw", raw), route.get("out", out)
    line = []
    for p in raw:                                                        # let the neckline down onto the shoulders
        c = vec(p[0] * .55, .010, 1.400)
        d = unit(p - c)
        h = tr.ray_cast(Vector(c + d * .5), Vector(-d), .5)
        line.append((np.array(h[0]) if h[0] is not None else p) + d * clear)
    for _ in range(2):
        line = [line[0]] + [(line[i - 1] + 2 * line[i] + line[i + 1]) / 4 for i in range(1, 8)] + [line[-1]]
    nu, nv = 81, 65
    L, O = path_points(line, nu), [unit(v) for v in path_points(out, nu)]
    ln = [hermite(range(len(lens)), list(lens), (len(lens) - 1) * i / (nu - 1)) for i in range(nu)]
    reach, slope = [.11, .14, .16, .165, .14, .07, .040, .035, .035], [56, 52, 48, 46, 58, 80, 86, 87, 87]
    reach, slope, cx = route.get("reach", reach), route.get("slope", slope), route.get("x", .05)
    verts = np.zeros((nv, nu, 3))
    for i in range(nu):
        R, ph = hermite(range(9), reach, 8 * i / (nu - 1)), rad(hermite(range(9), slope, 8 * i / (nu - 1)))
        q = np.linspace(0, ph, 24)
        ax_, az_ = R * np.sin(q), -.80 * R * (1 - np.cos(q))             # over the shoulder, then straight down
        s_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ax_), np.diff(az_)))])
        e = i / (nu - 1)
        amp = .026 * float(smooth(.30, .60, e) * smooth(1, .92, e)) + .004
        flare = vec(-1, 0, 0) * .26 * float(smooth(.62, 1, e)) + vec(.10, 0, 0) * float(bump(e, .62, .12))
        for j in range(nv):
            d = ln[i] * j / (nv - 1)
            tail = max(0.0, d - s_[-1])
            o_, z_ = float(np.interp(d, s_, ax_)) + tail * math.cos(ph), float(np.interp(d, s_, az_)) - tail * math.sin(ph)
            w = amp * (math.sin(e * 43 + seed) + .5 * math.sin(e * 83 + 1)) * min(1, d / .18)
            verts[j, i] = L[i] + O[i] * (o_ + .010 + w) + flare * d * d * route.get("flare", 1.0) + vec(0, 0, .010 + z_ + route.get("arch", 0) * math.sin(math.pi * min(1.0, d / .24)))
    proxy = cloth_proxy(parts)
    if route.get("free"):                                                # a big shoulder plate: the cloth has to begin outside it
        from mathutils.bvhtree import BVHTree
        T = BVHTree.FromPolygons([q.co[:] for q in proxy.data.vertices], [f.vertices[:] for f in proxy.data.polygons])
        side, add = unit(vec(1, 0, .45)), np.zeros((nv, nu))             # seen from the shoulder joint every point has just one way out
        for j in range(1, nv):
            for i in range(nu):
                q = verts[j, i] - SH
                r = float(np.linalg.norm(q))
                k = float(smooth(.15, .60, q @ side / r)) * float(smooth(.02, .13, ln[i] * j / (nv - 1)))
                h = T.ray_cast(Vector(SH + q / r * .30), Vector(-q / r), .30) if k > 0 and r < .30 else (None,)
                if h[0] is not None:
                    add[j, i] = max(0.0, .30 - h[3] + .016 - r) * k
        far = add.copy()
        for _ in range(26):                                              # and its neighbours come along
            g = np.pad(add, 1, mode="edge")
            add = np.maximum((g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]) / 4, far)
        add *= smooth(.0, .10, np.array(ln)[None] * np.arange(nv)[:, None] / (nv - 1))
        q = verts - SH
        verts = verts + q / np.linalg.norm(q, axis=2, keepdims=True) * add[..., None]
        log("cape: started up to %.0f mm further out" % (add.max() * 1000))
    pins = np.zeros((nv, nu))
    e, v = np.arange(nu) / (nu - 1), np.arange(nv)[:, None] / (nv - 1)
    pins[:] = .30 * smooth(.62, .40, e)[None] * smooth(.80, .25, v)      # friction of the shoulder holds it from sliding off
    pins[0], pins[1:3] = 1.0, .5
    P = hang_cloth(verts, bending=3.0, pins=pins)
    discard(proxy)
    wf = (smooth(.50, .34, e)[None] * smooth(0, .06, v))[..., None]      # iron out the tight crumples in front of the shoulder
    for turn in range(5):
        for _ in range(7):
            Q = P.copy()
            Q[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
            Q[:, 1:-1] = (Q[:, :-2] + 2 * Q[:, 1:-1] + Q[:, 2:]) / 4
            P = P + (Q - P) * wf
        for j in range(1, nv):
            for i in range(nu):
                if wf[j, i, 0] > .02:
                    h = tr.find_nearest(Vector(P[j, i]))
                    n = np.array(h[1])
                    g = float((P[j, i] - np.array(h[0])) @ n)
                    want = .007 + .004 * math.sin(e[i] * 60 + 2 * v[j, 0])
                    if g < want:
                        P[j, i] += n * (want - g) * wf[j, i, 0]
    P = lift_cloth(P, tr, .0095, skip=lambda j, i: wf[j, i, 0] > .5)     # keep the whole sheet clear of thick sleeves and pouches
    arm_dir = unit(EL - SH)
    H = float(max(lens)) * .95
    chain = [CH_] + ["DEF-cape.0%d" % (k + 1) for k in range(bones)]
    top, back = float(np.mean([q[2] for q in line[4:]])), .20
    for k in range(bones):
        D.extra.append(("cape.0%d" % (k + 1), "spine.003" if k == 0 else "cape.0%d" % k, (cx, back + .01 * k, top - H * k / bones), (cx, back + .01 * (k + 1), top - H * (k + 1) / bones)))

    def weights(p, v, x):
        f, q = v * bones, p - SH
        lo = min(int(f), bones - 1)
        run = min(max(float(q @ arm_dir), 0), L_UP + .04)
        k = .88 * float(smooth(.22, .10, np.linalg.norm(q - arm_dir * run))) * float(smooth(-.06, .07, q @ arm_dir))
        if route.get("free"):                                            # what lies on the big shoulder plate moves with it
            k = max(k, .97 * float(smooth(.245, .195, np.linalg.norm(q))) * float(smooth(-.090, -.030, q @ unit(vec(1, 0, .45)))) * float(smooth(.0, .055, v * H)))
        return {"DEF-upper_arm.L": k, chain[lo]: (1 - k) * (1 - f + lo), chain[lo + 1]: (1 - k) * (f - lo)}

    def paint(d, hem, a):
        for w in (.0045, .0105):
            d.stitch(np.abs(-d.y - w), d.x, pitch=.006, r=.0007)
        for c in band:
            q = np.maximum(np.abs(hem - c) - .0016, .27 - a)
            d.paint("accent", q, .95, .0010)
            d.raise_(q, .0009, .0014)
        m = (band[0] + band[1]) / 2
        ph, y = (d.x / .030) % 1.0 - .5, (hem - m) / .030
        for q in ((np.abs(np.abs(ph) + np.abs(y) - .30) - .050) * .030, (np.abs(ph) + np.abs(y) - .10) * .030):
            q = np.maximum(q, .28 - a)
            d.paint("accent", q, .95, .0010)
            d.raise_(q, .0009, .0014)
        side = W / 2 - np.abs(d.x)
        for c in (.012, .020):
            q = np.maximum(np.abs(side - c) - .0014, band[1] - hem)
            d.paint("accent", q, .9, .0010)
            d.raise_(q, .0008, .0014)
        if mark:
            e = Canvas.__new__(Canvas)
            e.x, e.y, e.m, e.rng = d.x, d.y, {}, d.rng
            emblem(e, .18 * W, -.40 * max(lens), mark, "mark", 1.0)
            d.m["decal"] = e.m["mark"]
        d.hem = hem
        fray(d, holes(d.x, hem, a))
    holes = holes or torn_edge(W, seed)
    Ms = Mesh(), Mesh()
    cloth_sheet(Ms, P, ln, W, .54, art or paint, holes, weights)
    lo, hi = [next(iter(m.build(n, D.mats).values())) for m, n in zip(Ms, ("Cape", "Cape_detail"))]
    lo["own"] = 1
    D.garments.append((lo, hi))
    K = D.X
    a = line[0]                                                          # a strap ties the front clasp to the vest
    tP, tN = lay_on(tr, [a + vec(-.004, -.006, -.004), a + vec(-.012, -.03, -tie * .30), a + vec(-.018, -.05, -tie * .65), a + vec(-.022, -.06, -tie)], .003, (0, -1, .3))
    strap(K, tP, tN, .022, .0040, "leather", CH_, 16, art=art_leather)
    strap(K, [p + O[i] * .003 + vec(0, 0, .004) for i, p in enumerate(L)][::6], [unit(O[i] + vec(0, 0, .9)) for i in range(nu)][::6], .026, .0070, "leather", CH_, 30, art=art_leather)
    for p, n in ((line[0], vec(.45, -1, .55)), (line[-1], vec(-.2, 1, .25))):
        q = p + unit(n) * .007
        lathe(K, [(.022, 0), (.022, .005), (.0175, .0085), (.0140, .0085), (.0115, .0115), (.0025, .0125)], q, n, "brass", CH_, 22)
        fr = unit(np.cross(unit(n), vec(0, 0, 1)))
        up = np.cross(fr, unit(n))
        for t in range(8):
            k = rad(45 * t)
            lathe(K, [(.0021, .006), (.0021, .0095), (.0010, .0102)], q + (fr * math.cos(k) + up * math.sin(k)) * .0195, n, "brass", CH_, 6, wear=False)
    return lo


def settle_kit(D, name="Kit_a"):
    """Turn everything collected so far into objects, so that cloth can rest on it. -> objects"""
    b = D.X.build(name, D.mats)
    D.X = Mesh()
    D.built = getattr(D, "built", []) + [b]
    return list(b.values())


# ------------------------------------------------------------- field tools ---
def flask(M, fr, bone, r=.040, h=.150, mat="enamel", cover="leather"):
    """Water bottle, flattened to sit against the hip, in a stitched carrier."""
    o, x, y, n = fr
    c = o + n * r * .66
    s = dict(scale=(1.0, .62), ref=x)
    lathe(M, [(r * .80, -h * .50), (r * .97, -h * .47), (r, -h * .40), (r, h * .20), (r * .94, h * .30), (r * .66, h * .39), (r * .42, h * .42), (r * .42, h * .46)], c, y, mat, bone, 28, **s)
    lathe(M, [(r * 1.03, -h * .51), (r * 1.06, -h * .48), (r * 1.06, h * .02), (r * 1.03, h * .04)], c, y, cover, bone, 28, **s)
    lathe(M, [(r * .46, h * .44), (r * .50, h * .455), (r * .50, h * .56), (r * .44, h * .58), (.001, h * .585)], c, y, "dark", bone, 18)
    for k in (-1, 1):
        strap(M, [c + x * k * r * .42 - y * h * .50 + n * r * .52, c + x * k * r * .42 + n * r * .655, c + x * k * r * .42 + y * h * .20 + n * r * .60, c + x * k * r * .42 + y * h * .34 + n * r * .42, c + x * k * r * .36 + y * h * .40 - n * r * .30], [n, n, n, unit(n + y), y], .012, .0026, cover, bone, 18, art=art_leather)
    tube(M, [c + y * h * .56 + n * .004, c + y * h * .54 + x * .020 + n * .010, c + y * h * .36 + x * .031 + n * .012, c + y * h * .24 + x * .034 + n * .010], .0014, "steel", bone, 6, 10)
    box(M, (o + n * .002 + y * h * .12, x, y, n), (.034, h * .72, .008), cover, bone, .0026, 1)


def rope_coil(M, fr, bone, a=.046, b=.078, turns=6, r=.0052, mat="cord", seed=2):
    """A hank of climbing line tied round its middle, with a snap hook."""
    o, x, y, n = fr
    g = np.random.default_rng(seed)
    for k in range(turns):
        da, db, lift, sh = g.normal(0, .0035), g.normal(0, .0050), .008 + .0075 * (k % 3) + g.normal(0, .0010), g.normal(0, .0030)
        pts = []
        for q in range(25):
            t = 2 * math.pi * q / 24
            w = 1 - .42 * math.exp(-(math.sin(t) / .32) ** 2)             # drawn in at the waist
            pts.append(o + x * (math.cos(t) * (a + da) * w + sh) + y * math.sin(t) * (b + db) + n * (lift + .004 * math.sin(3 * t + k)))
        tube(M, pts, r, mat, bone, 7, 48, caps=(False, False))
    for k in range(5):
        c = o + y * (.0100 - .0050 * k * 1.0 - .0) + n * .0155
        ring = [c + x * math.cos(q) * (a * .66 + .006) + n * math.sin(q) * .0175 for q in np.linspace(0, 2 * math.pi, 17)]
        tube(M, ring, .0036, "leather", bone, 6, 26, caps=(False, False))
    h = o + y * (b + .012) + n * .013
    ring = [h + x * math.cos(q) * .0125 + y * (math.sin(q) * .024 + .012) for q in np.linspace(-.5 * math.pi, 1.5 * math.pi, 19)]
    tube(M, ring, .0034, "steel", bone, 7, 30, caps=(False, False))
    lathe(M, [(.0044, 0), (.0052, .002), (.0052, .020), (.0044, .022)], h + x * .0125 + y * .002, y, "brass", bone, 10)


def spyglass(M, o, d, n, bone, L=.112, r=.0165):
    """Short electronic monocular with rubber eyecup and a lit reticle dial."""
    d, n = unit(vec(*d)), unit(vec(*n))
    lathe(M, [(r * .84, 0), (r * 1.02, .003), (r * 1.02, .016), (r * .80, .021)], o, d, "rubber", bone, 20)
    lathe(M, [(r * .80, .020), (r * .86, .024), (r * .86, L * .46), (r * 1.10, L * .52), (r * 1.10, L * .60), (r * 1.02, L * .62), (r * 1.18, L * .74), (r * 1.18, L * .97), (r * 1.10, L), (r * .98, L), (r * .96, L - .006)], o, d, "gun", bone, 22, caps=(False, False))
    lathe(M, [(r * .97, L - .0055), (r * .5, L - .0042), (.001, L - .0038)], o, d, "shade", bone, 20, wear=False, caps=(False, False))
    for k in range(3):
        lathe(M, [(r * 1.105, L * .53 + .0032 * k), (r * 1.15, L * .53 + .0032 * k + .0006), (r * 1.15, L * .53 + .0032 * k + .0018), (r * 1.105, L * .53 + .0032 * k + .0024)], o, d, "rubber", bone, 22, wear=False, caps=(False, False))
    lathe(M, [(.0070, 0), (.0070, .0050), (.0055, .0062), (.0010, .0062)], o + d * L * .34 + n * r * .80, n, "dark", bone, 12)
    lathe(M, [(.0036, .0061), (.0004, .0066)], o + d * L * .34 + n * r * .80, n, "light", bone, 10, wear=False)


def field_goggles(D, r=.0265, gap=.0042, strap_mat="leather", rim="gun", lift=.0):
    """Goggles worn over the eyes: rubber skirts shaped to this face, dark glass with a lit slit, wide strap."""
    M, P, B = D.X, D.P, HD_
    F = tree_of(D.skins[0])
    eyes = sorted((e[:4] for e in P.eyes), key=lambda e: -e[0])
    front = min(float(e[1] - e[3]) for e in eyes) - .0200
    ez = float(np.mean([e[2] for e in eyes])) + lift
    for e, sg in zip(eyes, (1, -1)):
        n = unit(vec(sg * .16, -1, .02))
        o = vec(float(e[0]) + sg * .0010, front, ez)
        x = unit(np.cross(vec(0, 0, 1), n)) * sg                         # outward
        x = x if x[0] * sg > 0 else -x
        y = np.cross(x, n)
        y = y if y[2] > 0 else -y
        ang = np.linspace(0, 2 * math.pi, 33)[:-1]
        sq = lambda t, a, b, p=2.6: (abs(math.cos(t)) ** p + abs(math.sin(t)) ** p) ** (-1 / p) * np.array((a * math.cos(t), b * math.sin(t)))
        face, mid = [], []
        for t in ang:
            u_, v_ = sq(t, r * 1.22, r * 1.12)
            u_ = max(u_, -float(abs(o[0])) + .0075)                      # stops beside the nose
            q = o + x * u_ + y * v_
            h = F.ray_cast(Vector(vec(q[0], -.40, q[2])), Vector((0, 1, 0)), .5)
            z = float(h[0][1]) if h[0] is not None else front + .03
            face.append(vec(q[0], min(z, front + .046) - .0004, q[2]))
        for _ in range(2):
            face = [(face[i - 1] + 2 * face[i] + face[(i + 1) % 32]) / 4 for i in range(32)]
        ring = lambda k, off, a=1.0: [o + x * max(sq(t, r * k, r * k * .93)[0], -float(abs(o[0])) + .0068) + y * sq(t, r * k, r * k * .93)[1] + n * off for t in ang]
        back_ = ring(1.10, -.004)
        rows = [[p + vec(0, .003, 0) for p in face], [p + (p - o) * vec(.04, 0, .04) - vec(0, .0030, 0) for p in face]]
        rows += [[a * .45 + b * .55 + unit((b - o) * vec(1, 0, 1)) * .0022 for a, b in zip(face, back_)], back_]
        grid_tube(M, rows, "rubber", B, (False, False))
        prof = [(1.06, -.006), (1.17, -.0045), (1.19, .0000), (1.19, .0065), (1.13, .0095), (1.02, .0105), (.95, .0095), (.92, .0045)]
        grid_tube(M, [ring(k, z) for k, z in prof], rim, B, (False, False), wear=[.1, .5, .8, .8, .8, .5, .3, 0])
        grid_tube(M, [ring(k, z) for k, z in ((.935, .0062), (.905, .0074), (.875, .0062))], "light", B, (False, False))
        net_ = [[o + (p - o) * k + n * (.0050 + .0052 * (1 - k * k) - 0) - n * float((p - o) @ n) * k for p in ring(.90, 0)] for k in (1.0, .72, .42, .14)]
        grid_tube(M, net_, "shade", B, (False, True))
        # lit slit across the glass, following its curve
        s_ = [o + x * r * k + n * (.0050 + .0052 * (1 - (k / .90) ** 2) + .0009) for k in np.linspace(-.66, .70, 9)]
        strap(M, s_, [n] * 9, .0052, .0012, "light", B, 16, art=art_plain)
        for k in range(4):                                               # screws in the rim
            t = rad(45 + 90 * k)
            p = sq(t, r * 1.10, r * 1.10 * .93)
            lathe(M, [(.0022, 0), (.0022, .0012), (.0012, .0017)], o + x * max(p[0], -abs(o[0]) + .010) + y * p[1] + n * .0090, n, "steel", B, 7, wear=False)
        box(M, (o + x * r * 1.30 - n * .0020, x, y, n), (.0130, .0250, .0110), rim, B, .0022, 1)
    # bridge and brow bar
    a = vec(0, front - .0040, ez)
    box(M, (a + vec(0, .004, .001), vec(1, 0, 0), vec(0, 0, 1), vec(0, -1, 0)), (.0155, .0120, .0095), rim, B, .0024, 1)
    for k in (-1, 1):
        lathe(M, [(.0018, 0), (.0018, .0012), (.0010, .0016)], a + vec(k * .0045, -.0010, .001), (0, -1, 0), "steel", B, 7, wear=False)
    brow = [vec(s * r * 2.10, front - .003 + .008 * abs(s) ** 2, ez + r * (1.06 - .10 * abs(s) ** 3)) for s in np.linspace(-1, 1, 9)]
    strap(M, brow, [unit(vec(s * .25, -1, .75)) for s in np.linspace(-1, 1, 9)], .0125, .0042, rim, B, 22, art=art_jog(.0032, .0016, 0))
    # strap round the back of the head
    H = [t for t in (D.skins[0],)]
    T = tree_of(H[0])
    c = vec(0, float(eyes[0][1]) + .085, ez + .012)
    P_, N_ = wrap_path(T, c, [(math.sin(rad(q)), -math.cos(rad(q)), .10 * math.sin(rad(q - 90) / 1.0) if False else .0) for q in range(66, 295, 12)], gap + .002)
    ends = [vec(sg * (abs(float(eyes[0][0])) + r * 1.38), front + .006, ez) for sg in (1, -1)]
    strap(M, [ends[0]] + P_ + [ends[1]], [unit(vec(.7, -.7, 0))] + N_ + [unit(vec(-.7, -.7, 0))], .0240, .0030, strap_mat, B, 52, art=art_leather)
    return front, ez


def sling_cells(M, P, N, i0, i1, count, bone="DEF-spine.003", r=.0082, L=.050, lit=True):
    """A row of small power cells in loops along a sling. P, N: what sling() returned; i0-i1: 0-1 along it."""
    n = len(P)
    for k in range(count):
        i = int((i0 + (i1 - i0) * k / max(count - 1, 1)) * (n - 1))
        t = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        nn = unit(N[i] - t * (N[i] @ t))
        s = np.cross(t, nn)
        s = s if s[2] > 0 else -s
        c = P[i] + nn * (.0046 + r * .95)
        lathe(M, [(r * .72, -L * .5), (r * .96, -L * .47), (r, -L * .40), (r, L * .34), (r * .82, L * .38), (r * .82, L * .44), (r * .60, L * .47)], c, s, "gun", bone, 12)
        lathe(M, [(r * .56, L * .468), (r * .30, L * .50), (.0004, L * .505)], c, s, "light" if lit else "brass", bone, 10, wear=False)
        ring = [c + t * math.cos(q) * r * 1.16 + nn * math.sin(q) * r * 1.16 for q in np.linspace(-.35, math.pi + .35, 9)]
        strap(M, ring, [unit(p - c) for p in ring], .017, .0022, "leather", bone, 12, art=art_leather)


# ------------------------------------------------------------ cold weather ---
def woven(M, s, T, U, nt, nu, mats, bone, off=.0030, amp=.0021, cover=.95, th=.0026, mirror=False, lit=(), U0=None, U1=None, back="leather", edge="leather", arts=(None, None), rim=.017):
    """Cloth armour: flat bands really laid over and under each other, on a backing, with a bound edge.
    s: surface; T, U: the area; nt, nu: bands across and down; U0, U1: sides as functions of 0-1 along T; lit: rows with a heating thread."""
    lo, hi = U0 or (lambda a: U[0]), U1 or (lambda a: U[1])
    at = lambda a, b: (T[0] + (T[1] - T[0]) * a, lo(a) + (hi(a) - lo(a)) * b)
    P = lambda a, b, h: s.P(*at(a, b)) + s.N(*at(a, b)) * h
    N = lambda a, b: s.N(*at(a, b))
    plate(M, s, T, U, 0, off, back, bone, bev=.0010, step=.022, lip=.004, mirror=mirror, U0=[(a, lo(a)) for a in np.linspace(0, 1, 9)], U1=[(a, hi(a)) for a in np.linspace(0, 1, 9)], art=art_leather)
    half = lambda k: 1 if k % 2 else -1

    def band(along, k):
        n = nt if along else nu
        q = np.linspace(0, 1, n * 2 + 1)
        lift = [half(int(i // 2) + k + (0 if along else 1)) if i % 2 else 0 for i in range(len(q))]
        c = (k + .5) / (nu if along else nt)
        pq = [(a, c) if along else (c, a) for a in q]
        pts = [P(a, b, off + amp * (1.05 + l)) for (a, b), l in zip(pq, lift)]
        nn = [N(a, b) for a, b in pq]
        if along:
            w = min(np.linalg.norm(P(a, (k + 1) / nu, 0) - P(a, k / nu, 0)) for a in (.05, .5, .95))
        else:
            w = np.linalg.norm(P((k + 1) / nt, .5, 0) - P(k / nt, .5, 0))
        a_ = arts[0 if along else 1] or art_web
        strap(M, pts, nn, w * cover, th, mats[0 if along else 1], bone, n * 2 + 1, mirror=mirror, art=a_, lite=True)
        if not along and k in lit:                                       # heating thread
            tube(M, [p + m * (th + .0004) for p, m in zip(pts, nn)], .0011, "light", bone, 5, n * 2 + 1, mirror=mirror, caps=(False, False))
    for k in range(nu):
        band(True, k)
    for k in range(nt):
        band(False, k)
    if edge:
        ring = []
        for a0, b0, a1, b1, m in ((0, 0, 0, 1, nu), (0, 1, 1, 1, nt), (1, 1, 1, 0, nu), (1, 0, 0, 0, nt)):
            for q in np.linspace(.06, .94, m + 2):
                ring.append((a0 + (a1 - a0) * q, b0 + (b1 - b0) * q))
        ring.append(ring[0])
        strap(M, [P(a, b, off + amp * 1.7) for a, b in ring], [N(a, b) for a, b in ring], rim, .0044, edge, bone, len(ring) + 20, mirror=mirror, art=art_leather, lite=True)


def body_weights(D):
    """What moves the clothes at a point: weights of the nearest skin."""
    P = D.P
    if not hasattr(P, "tree"):
        me = bpy.data.meshes.new("probe")
        me.from_pydata([(0, 0, 1.2), (.01, 0, 1.2), (0, 0, 1.21)], [], [(0, 1, 2)])
        ob = bpy.data.objects.new("probe", me)
        bpy.context.scene.collection.objects.link(ob)
        wear_weights(ob, P, 0)
        discard(ob)
    no = ("eye", "jaw", "f_", "thumb", "palm", "hand", "toe")

    def w(p):
        q, _, f, _ = P.tree.find_nearest(Vector(p))
        c = P.F[P.solid[f]]
        d = 1 / (np.linalg.norm(P.P[c] - np.array(q), axis=1) + .002)
        d /= d.sum()
        out = {}
        for j, k in zip(c, d):
            for s in range(4):
                n = P.bones[P.who[s, j]]
                if "shoulder-helper" in n:
                    for m in ("DEF-shoulder", "DEF-upper_arm"):
                        out[m + n[-2:]] = out.get(m + n[-2:], 0) + k * P.much[s, j] / 2
                elif not any(x in n for x in no):
                    out[n] = out.get(n, 0) + k * P.much[s, j]
        top = sorted(out.items(), key=lambda x: -x[1])[:4]
        t = sum(x for _, x in top) or 1
        return {n: x / t for n, x in top if x / t > .02} or {"DEF-spine.003": 1.0}
    return w


def fur(L, spots, ln=.034, wide=.015, bone=None, seed=1, lift=.45, droop=.35, cols=(4, 4, 5, 5, 6)):
    """Pelt: a strand card for every (point, normal, way it lies). bone: a bone name or a function of the point."""
    g = np.random.default_rng(seed)
    for p, n, d in spots:
        n = unit(n)
        d = unit(unit(d) + g.normal(0, .20, 3))
        d = unit(d - n * float(d @ n) * .8)
        q, up = ln * g.uniform(.72, 1.22), lift * g.uniform(.6, 1.35)
        pts = [p - n * .0035, p + d * q * .42 + n * q * up * .55 - vec(0, 0, q * droop * .06), p + d * q + n * q * up * .52 - vec(0, 0, q * droop * .42)]
        b = bone(p) if callable(bone) else bone
        L.card(np.array(pts), [n] * 3, wide * g.uniform(.8, 1.2), wide * g.uniform(1.0, 1.4), int(g.choice(cols)), False, across=1, arch=.0, bone=b if isinstance(b, str) else (lambda p_, s_, b=b: b), v0=g.uniform(.0, .12), v1=1.0, flip=g.random() < .5, soft=.80, tilt=g.normal(0, .28))


def spots_on(s, ts, us, off, way, jitter=(.0, .0), seed=2, mirror=False):
    """Roots for fur on a surface. way(t, u): the direction it lies in."""
    g = np.random.default_rng(seed)
    out = []
    for i, t in enumerate(ts):
        for u in us:
            a, b = t + g.normal(0, 1) * jitter[0], u + g.normal(0, 1) * jitter[1] + (us[1] - us[0]) * .5 * (i % 2)
            p, n = s.P(a, b) + s.N(a, b) * off, s.N(a, b)
            out.append((p, n, np.asarray(way(a, b), float)))
    if mirror:
        k = vec(-1, 1, 1)
        out += [(p * k, n * k, d * k) for p, n, d in out]
    return out


def snow_visor(D, mat="enamel", rim="leather", high=.0400):
    """Slit snow goggles: one curved piece across both eyes, with a narrow lit slit. -> its surface"""
    M, P = D.X, D.P
    eyes = sorted((e[:4] for e in P.eyes), key=lambda e: -e[0])
    ez = float(np.mean([e[2] for e in eyes]))
    F = tree_of(D.skins[0])
    far = lambda x, z: float((F.ray_cast(Vector(vec(x, -.4, z)), Vector((0, 1, 0)), .6)[0] or (0, 0, 0))[1])
    front = min(far(x, z) for x in (0, .015, -.015) for z in (ez - .004, ez + .010, ez + .020)) - .0095
    side = max(float(abs(F.ray_cast(Vector(vec(sg * .4, eyes[0][1] + .030, ez)), Vector((-sg, 0, 0)), .5)[0][0])) for sg in (1, -1)) + .0075
    cy = float(eyes[0][1]) + .036
    S = Limb([(z, (0, cy, z), side + .10 * (ez - z) * .0, cy - front + (.10 * (z - ez) if z < ez else -.06 * (z - ez)), .09, 2.35) for z in np.linspace(ez - .05, ez + .05, 7)])
    low = [(0, ez - high * .34), (.16, ez - high * .46), (.34, ez - high * .52), (.43, ez - high * .40), (.5, ez - high * .10), (.57, ez - high * .40), (.66, ez - high * .52), (.84, ez - high * .46), (1, ez - high * .34)]
    top = [(0, ez + high * .34), (.2, ez + high * .50), (.5, ez + high * .46), (.8, ez + high * .50), (1, ez + high * .34)]
    y0 = .0

    def art(d):
        art_jog(.0062, .0030, .0024, slots=())(d)
        z = d.z if hasattr(d, "z") else d.y
        c = ez + .0010 if hasattr(d, "z") else 0
        q = np.maximum(np.abs(z - c) - .0050, np.abs(d.x) - d.w * .385)
        d.sink(q, .0022, .0012)
        d.paint("rubber", q, 1.0)
        d.paint("glow", np.maximum(np.abs(z - c) - .0018, np.abs(d.x) - d.w * .365), 1.0)
        for s in (-1, 1):
            for k in range(3):
                d.sink(np.maximum(np.abs(np.abs(d.x) - d.w * (.418 + .014 * k)) - .0010, np.abs(z - c) - .0070), .0010, .0005)
    plate(M, S, (ez - high * .55, ez + high * .55), (-72, 72), 0, .0062, mat, HD_, bev=.0022, step=.0085, lip=.005, T0=low, T1=top, h=lambda a, b: .0030 * math.sin(math.pi * a) * (1 - .5 * abs(2 * b - 1)), art=art)
    plate(M, S, (ez - high * .60, ez + high * .60), (-75, 75), -.0052, .0056, "rubber", HD_, bev=.0016, step=.0100, lip=.003, back=True, T0=[(b, t - .0022) for b, t in low], T1=[(b, t + .0022) for b, t in top], art=art_plain)
    T = tree_of(D.skins[0])
    P_, N_ = wrap_path(T, vec(0, cy + .030, ez + .012), [(math.sin(rad(q)), -math.cos(rad(q)), 0) for q in range(78, 283, 12)], .0055)
    e = [S.P(ez + .001, k) + S.N(ez + .001, k) * .0015 for k in (66, 76)]
    m = vec(-1, 1, 1)
    n = [S.N(ez, 66), S.N(ez, 76)]
    strap(M, e + P_ + [e[1] * m, e[0] * m], n + N_ + [n[1] * m, n[0] * m], .0210, .0030, rim, HD_, 50, art=art_leather)
    for sg in (1, -1):
        p, q = S.P(ez + .001, 67) * vec(sg, 1, 1), S.N(ez, 67) * vec(sg, 1, 1)
        lathe(M, [(.0062, .003), (.0062, .0062), (.0046, .0078), (.0010, .0078)], p, q, "brass", HD_, 12)
    return S, ez


def trapper_cap(D, L_, mat="indigo", lining="pelt", gap=.0125, antenna=True):
    """Quilted winter cap: fur flap over the forehead, fur-edged flaps over the ears, a small radio on one of them. L_: list that collects fur."""
    M, H = D.X, HD_
    K = skull(D, gap)
    low = lambda u: 1 + 10 * math.cos(rad(u))

    def crown(d):
        art_cloth(seams=())(d)
        for k in range(6):
            q = np.abs((d.x / d.w * 6 + .5 + 6) % 1 - .5) / 6 * d.w * np.clip(1.02 - (d.y / d.t + .5), .02, 1)
            d.groove(q, .0007, .0014, .5)
            d.stitch(np.abs(q - .0044), d.y, pitch=.0052, r=.0005)
        quilt(d, .026, .0030, d.y, None)
    off = lambda a, b: .013 * math.sin(math.pi * min(1, a * 1.1)) * (.7 + .3 * math.cos(2 * math.pi * b))
    plate(M, K, (0, 86), (-180, 180), .0010, .0042, mat, H, bev=.0014, step=.016, lip=.004, back=True, T0=lambda b: low(-180 + 360 * b), T1=86, h=off, art=crown)
    lathe(M, [(.0100, -.002), (.0100, .003), (.0065, .0060), (.001, .0066)], K.P(90, 0) + vec(0, 0, .0070), (0, 0, 1), "leather", H, 12)
    # forehead flap, turned up
    plate(M, K, (15, 41), (-52, 52), .0070, .0075, lining, H, bev=.0030, step=.014, lip=.004, T1=[(0, 33), (.25, 41), (.75, 41), (1, 33)], art=art_cloth())
    way = lambda t, u: K.P(min(t + 4, 88), u) - K.P(t, u)
    L_.append((spots_on(K, (12.2, 13.2, 14.2), np.linspace(-53, 53, 31), .0135, way, (.5, 1.2), 5), dict(ln=.020, wide=.0130, bone=H, lift=.50, droop=.0, seed=5)))      # closes the row where up meets down
    L_.append((spots_on(K, np.arange(15, 41, 2.4), np.linspace(-53, 53, 25), .0145, way, (.8, 1.2), 3), dict(ln=.024, wide=.0125, bone=H, lift=.40, droop=.0, seed=3)))
    L_.append((spots_on(K, (14, 14.5, 15), np.linspace(-54, 54, 29), .0125, lambda t, u: -way(t, u) + K.N(t, u) * .010, (.4, 1.2), 4), dict(ln=.017, wide=.0115, bone=H, lift=.60, droop=.2, seed=4)))
    # flaps over the ears
    out = {}
    for s in (1, -1):
        c, e = ear_spot(D.P, s)
        o = vec(s * (float((e[:, 0] * s).max()) + .0075), float(c[1]) - .010, float(c[2]) + .004)
        n = unit(vec(s, -.10, -.06))
        y = unit(vec(0, 0, 1) - n * n[2])
        x = np.cross(y, n)
        S = Flat((o, x, y, n), 2.4)
        U0, U1 = [(0, -.012), (.10, -.024), (.42, -.036), (1, -.050)], [(0, .012), (.10, .024), (.42, .036), (1, .050)]
        f = [lambda a, U_=U_: float(np.interp(a, [q[0] for q in U_], [q[1] for q in U_])) for U_ in (U0, U1)]
        plate(M, S, (-.078, .052), (-.05, .05), 0, .0070, mat, H, bev=.0024, step=.014, lip=.005, back=True, U0=U0, U1=U1, h=lambda a, b: .005 * math.sin(math.pi * b) * math.sin(math.pi * min(1, a + .1)) - .012 * max(0, a - .72) * 1.4, art=lambda d: (art_cloth(seams=(.0050, .0100))(d), quilt(d, .026, .0024, d.y, .014 - d.rim)))
        rim = []
        g = np.random.default_rng(8 + s)
        for a in np.linspace(.02, .86, 26):
            for i in (0, 1):
                rim.append((-.078 + .130 * a, f[i](a), -1 if i == 0 else 1, -.25))
        for b in np.linspace(-.012, .012, 7):
            rim.append((-.077, b, b * 30, -1))
        sp = []
        for t, u, dx, dy in rim:
            for lay in (-.0010, .0025, .0060):
                p = S.P(t + g.normal(0, .001), u) + n * lay
                sp.append((p, unit(n * (.4 if lay > 0 else -.1) + x * dx * .8 + y * dy * .5), x * dx + y * dy + n * (.35 if lay > 0 else -.15)))
        L_.append((sp, dict(ln=.019, wide=.0115, bone=H, lift=.25, droop=.35, seed=5 + s)))
        tip = S.P(-.074, 0) + n * .003
        tube(M, [tip, tip + vec(s * .001, -.004, -.030), tip + vec(-s * .004, -.012, -.066), tip + vec(-s * .008, -.016, -.098)], .0021, "cord", "x", 6, 16)
        lathe(M, [(.0030, -.006), (.0052, -.003), (.0052, .006), (.0030, .009)], tip + vec(-s * .008, -.016, -.100), (0, 0, -1), "brass", "x", 10)
        out[s] = (S, o, x, y, n)
    S, o, x, y, n = out[-1]
    c = o + n * .0125 + y * .004
    lathe(M, [(.0250, -.004), (.0262, .001), (.0262, .009), (.0225, .0125), (.0180, .0125), (.0172, .0110), (.0140, .0110), (.0128, .0130), (.0010, .0136)], c, n, "gun", H, 28)
    ring = [c + n * .0118 + (x * math.cos(q) + y * math.sin(q)) * .0162 for q in np.linspace(0, 2 * math.pi, 29)]
    tube(M, ring, .0011, "light", H, 6, 40, caps=(False, False))
    if antenna:
        d = unit(vec(0, .22, 1))
        a = c + n * .004 + x * 0 + y * .022
        lathe(M, [(.0062, -.008), (.0062, .010), (.0040, .016)], a, d, "dark", H, 12)
        tube(M, [a, a + d * .06, a + d * .165], [(0, .0026), (.4, .0018), (1, .0011)], "gun", H, 6, 10)
        lathe(M, [(.0020, -.002), (.0026, .003), (.0008, .006)], a + d * .165, d, "light", H, 6, wear=False)
    return K


def ice_axe(M, o, d, face, bone, L=.46):
    """Ice axe lying along d (head at the far end), blade in the plane whose normal is face."""
    d, n = unit(vec(*d)), unit(vec(*face))
    n = unit(n - d * (n @ d))
    x = np.cross(d, n)
    lathe(M, [(.0040, -L * .5 - .034), (.0062, -L * .5 - .006), (.0100, -L * .5), (.0112, -L * .5 + .006), (.0098, -L * .5 + .012), (.0098, L * .5 - .02), (.0120, L * .5 - .012), (.0120, L * .5 + .016), (.0090, L * .5 + .020)], o, d, "gun", bone, 14, scale=(1.0, .72), ref=x)
    lathe(M, [(.0112, -L * .44), (.0122, -L * .43), (.0122, -L * .13), (.0112, -L * .12)], o, d, "rubber", bone, 14, scale=(1.0, .74), ref=x)
    for k in range(6):
        lathe(M, [(.0121, -L * (.405 - .048 * k)), (.0133, -L * (.398 - .048 * k)), (.0133, -L * (.388 - .048 * k)), (.0121, -L * (.381 - .048 * k))], o, d, "rubber", bone, 14, scale=(1.0, .76), ref=x, caps=(False, False))
    c = o + d * L * .5 - n * .0045
    droop = lambda q: -.62 * q * q * 1.6
    S = Flat((c, x, d, n))
    bs = np.linspace(0, 1, 11)
    X = lambda b: -.075 + .215 * b                                       # adze on one side, long pick on the other
    half = lambda q: .0135 - .050 * max(0, q - .01) ** 1.0 if q > 0 else .0110 + .11 * -q
    mid = lambda q: -.95 * max(q, 0) ** 2 - .30 * max(-q, 0) ** 1.3
    plate(M, S, (-.05, .03), (X(0), X(1)), 0, .0090, "steel", bone, bev=.0030, step=.010, lip=.003, back=True, T0=[(b, mid(X(b)) - max(half(X(b)), .0022)) for b in bs], T1=[(b, mid(X(b)) + max(half(X(b)), .0022)) for b in bs],
          art=lambda d_: [art_jog(.0040, .0018, 0)(d_)] + [d_.sink(d_.box(-.010 + .022 * k, 0, .0100, .0060, .35, .002), .0018, .0008) for k in range(3)])
    for k in range(6):                                                   # teeth under the pick
        q = .055 + .012 * k
        p = c + x * q + d * (mid(q) - half(q) - .0005) + n * .0045
        lathe(M, [(.0034, 0), (.0004, .0060)], p + d * .002, -d + x * -.5, "steel", bone, 4, wear=False)


def heat_cells(M, fr, bone, n=3):
    """Little heater for the coat: glass cells in a frame."""
    o, x, y, z = fr
    box(M, (o + z * .009, x, y, z), (.068, .066, .018), "gun", bone, .0036, 2)
    for k in (-1, 1):
        box(M, (o + z * .021 + y * k * .0265, x, y, z), (.064, .0110, .0130), "dark", bone, .0026, 1)
    for k in range(n):
        c = o + z * .0225 + x * (k - (n - 1) / 2) * .0195
        lathe(M, [(.0070, -.022), (.0074, -.020), (.0074, .020), (.0070, .022)], c, y, "light", bone, 12, wear=False)
        for q in (-.0165, 0, .0165):
            lathe(M, [(.0076, q - .0022), (.0084, q - .0014), (.0084, q + .0014), (.0076, q + .0022)], c, y, "brass", bone, 12, caps=(False, False))


# ------------------------------------------------------------ sealed suits ---
def sealed(D, height, more=()):
    """Finish a suit that shows no skin: the body it was cut from is thrown away."""
    k = D.K.build("Hang", D.mats) if D.K.v else {}
    if k:
        k["skirt"] = .96
    b = [D.X.build("Kit", D.mats), D.B.build("Boots", D.mats)] + ([k] if k else []) + list(more)
    for o in D.skins:
        discard(o)
    log("dressed")
    return ready_person(D.who, height / 1.85, D.P, D.look, [], b, D.garments, D.mats, D.fit, extra=D.extra, lenses=D.lenses)


def bellows(M, s, t0, t1, folds, mat, bone="x", off=.0010, amp=.0080, seg=36, mirror=True, steps=4):
    """Rubberised concertina joint round a limb."""
    us = np.linspace(0, 360, seg + 1)[:-1]
    n = folds * steps
    rings = []
    for i in range(n + 1):
        t, h = t0 + (t1 - t0) * i / n, off + amp * abs(math.sin(math.pi * i / steps)) ** .75
        rings.append([s.P(t, u) + s.N(t, u) * h for u in us])
    grid_tube(M, rings, mat, bone, (False, False), mirror=mirror, wear=[.5 if i % steps == steps // 2 else 0 for i in range(n + 1)])


def cuff_ring(M, s, t, w, off, th, mat, bone, seg=40, mirror=True, bolts=0, bolt="steel", tilt=None):
    """Machined ring clamped round a limb or the body. t, w: middle and width along the surface."""
    us = np.linspace(0, 360, seg + 1)[:-1]
    b = min(w * .22, th * .6)
    prof = [(-w / 2, -.004), (-w / 2, th - b), (-w / 2 + b, th), (-w * .10, th), (-w * .06, th - .0016), (w * .06, th - .0016), (w * .10, th), (w / 2 - b, th), (w / 2, th - b), (w / 2, -.004)]
    d = tilt or (lambda u: 0.0)
    grid_tube(M, [[s.P(t + a + d(u), u) + s.N(t + a + d(u), u) * (off + h) for u in us] for a, h in prof], mat, bone, (False, False), mirror=mirror, wear=[0, .6, .8, .3, 0, 0, .3, .8, .6, 0])
    for k in range(bolts):
        u = 360 * (k + .5) / bolts
        p, n = s.P(t + d(u), u) + s.N(t + d(u), u) * (off + th - .0010), s.N(t + d(u), u)
        lathe(M, [(.0052, 0), (.0052, .0030), (.0040, .0042), (.0016, .0042), (.0010, .0030)], p, n, bolt, bone, 6, mirror, wear=False)


def barrel(T, zs, pad=.012, n=2.45, top=()):
    """Smooth hard shell round a dressed body. zs: heights measured on T; top: extra rows given outright (z, y, side, front, back)."""
    rows = []
    for z in zs:
        c = float(T.C(z, 0)[1])
        rows.append([z, c, float(abs(T.P(z, 90)[0])) + pad, c - float(T.P(z, 0)[1]) + pad, float(T.P(z, 180)[1]) - c + pad])
    rows += [list(r) for r in top]
    R = np.array(rows, float)
    for _ in range(2):
        R[1:-1, 1:] = (R[:-2, 1:] + 2 * R[1:-1, 1:] + R[2:, 1:]) / 4
    return Limb([(z, (0, y, z), a, f, b, n) for z, y, a, f, b in R])


def dial(M, fr, r, bone, face="dark", rim="gun", needle=40, lit=True):
    """Round gauge."""
    o, x, y, n = fr
    lathe(M, [(r * 1.10, -.003), (r * 1.18, .001), (r * 1.18, .0055), (r * 1.06, .0080), (r * .96, .0080), (r * .94, .0045)], o, n, rim, bone, 24)
    lathe(M, [(r * .95, .0044), (r * .5, .0046), (.0004, .0046)], o, n, face, bone, 20, wear=False, caps=(False, False))
    d = x * math.sin(rad(needle)) + y * math.cos(rad(needle))
    tube(M, [o - d * r * .2 + n * .0056, o + d * r * .72 + n * .0056], .0009, "accentp", bone, 5, 3)
    if lit:
        ring = [o + n * .0052 + (x * math.sin(q) + y * math.cos(q)) * r * .82 for q in np.linspace(rad(-120), rad(120), 19)]
        tube(M, ring, .0008, "light", bone, 5, 22)


def lamp_pod(M, o, n, r, bone, depth=.030, up=(0, 0, 1), guard=True, mirror=False):
    """Work light: deep housing, ribbed heat sink, bright lens, two guard bars."""
    n = unit(vec(*n))
    x, y = up_frame(vec(*o), n, up)[1:3]
    o = vec(*o)
    prof = [(r * .86, -.006), (r * 1.02, .0)]
    for k in range(3):
        a = depth * (.10 + .15 * k)
        prof += [(r * 1.02, a), (r * 1.14, a + depth * .03), (r * 1.14, a + depth * .07), (r * 1.02, a + depth * .10)]
    prof += [(r * 1.06, depth * .62), (r * 1.22, depth * .70), (r * 1.22, depth * .96), (r * 1.14, depth), (r * 1.00, depth), (r * .94, depth * .84)]
    lathe(M, prof, o, n, "gun", bone, 30, mirror, caps=(False, False))
    lathe(M, [(r * .95, depth * .84), (r * .70, depth * .92), (r * .35, depth * .96), (.0005, depth * .97)], o, n, "light", bone, 26, mirror, wear=False, caps=(False, False))
    if guard:
        for s in (-1, 1):
            c = o + n * depth * .96 + x * s * r * .42
            tube(M, [c - y * r * 1.08 - n * .004, c - y * r * .9 + n * .008, c + y * r * .9 + n * .008, c + y * r * 1.08 - n * .004], .0022, "gun", bone, 6, 12, mirror=mirror)


def hand_back(side=1):
    """Frame on the back of the left hand: middle, across (to the thumb side), along (to the wrist), outward."""
    F = {n: [np.array(q, float) for q in j] for n, j in fingers()}
    k = np.mean([F[n][0] for n in F if n != "thumb"], 0)
    al = unit(k - WR)
    ac = F["f_index"][0] - F["f_pinky"][0]
    ac = unit(ac - al * (ac @ al))
    n = np.cross(al, ac)
    n = n if (F["f_middle"][3] - F["f_middle"][0]) @ n > 0 else -n
    return (WR + k) / 2 + al * .012, np.cross(-al, -n), -al, -n


def gilded(M, s, T, U, off, th, mat, bone, inset=.0085, bead=.0046, metal="brass", **k):
    """An armour plate with a thin metal beading set just inside its edge."""
    plate(M, s, T, U, off, th, mat, bone, **k)
    t0, t1 = curve(T[0] if k.get("T0") is None else k["T0"]), curve(T[1] if k.get("T1") is None else k["T1"])
    u0, u1 = curve(U[0] if k.get("U0") is None else k["U0"]), curve(U[1] if k.get("U1") is None else k["U1"])
    tu = lambda a, b: (t0(b) + (t1(b) - t0(b)) * a, u0(a) + (u1(a) - u0(a)) * b)
    run = lambda f: float(sum(np.linalg.norm(s.P(*f((i + 1) / 12)) - s.P(*f(i / 12))) for i in range(12)))
    La, Lb = run(lambda x: tu(x, .5)), run(lambda x: tu(.5, x))
    ia, ib = inset / La, inset / Lb
    h, bev = k.get("h"), k.get("bev", .0035)
    na, nb = max(4, int(La / .009)), max(4, int(Lb / .009))
    ring = [(ia, ib + (1 - 2 * ib) * i / nb) for i in range(nb)] + [(ia + (1 - 2 * ia) * i / na, 1 - ib) for i in range(na)] + [(1 - ia, 1 - ib - (1 - 2 * ib) * i / nb) for i in range(nb)] + [(1 - ia - (1 - 2 * ia) * i / na, ib) for i in range(na + 1)]
    P, N = [], []
    for a, b in ring:
        t, u = tu(a, b)
        n = s.N(t, u)
        d = min(min(a, 1 - a) * La, min(b, 1 - b) * Lb)
        P.append(s.P(t, u) + n * (off + th - .0003 + (h(a, b) * float(smooth(0, 3 * bev, d)) if h else 0.0)))
        N.append(n)
    strap(M, P, N, bead, .0016, metal, bone, n=len(P), mirror=k.get("mirror", False), lite=True, art=lambda d: d.dents(1))
