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
    d.stitch(np.maximum(k, -9 if m is None else m), d.x + (d.z if lines is not None else 0), pitch=.0052, r=.0005, pucker=.0016)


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
        out = (.010 + .014 * np.abs(n(41, 0)) + .026 * np.abs(n(13, 1.1)) ** 2 + .005 * np.abs(n(173, .4)) + .003 * np.abs(n(420, 2))) * deep - h
        for _ in range(cuts):
            c, d, w = r.uniform(.05, .97), r.uniform(.04, .15) * deep, r.uniform(.005, .014)
            cx = -W / 2 + c * W + .010 * np.sin(h * 34 + c * 20)
            out = np.maximum(out, np.where(h < d, w * (1 - np.minimum(h / d, 1)) ** .8 - np.abs(x - cx) + .0010 * np.sin(h * 900), -1))
        for _ in range(moth):
            cx, cy, q = r.uniform(-.40, .42) * W, r.uniform(.12, .24), r.uniform(.004, .009)
            out = np.maximum(out, q * (1 + .22 * np.sin(np.arctan2(h - cy, x - cx) * 2 + cx * 90) + .10 * np.sin(np.arctan2(h - cy, x - cx) * 7)) - np.hypot((x - cx) * 2.1, h - cy))
        return out
    return holes


def shoulder_cape(D, parts, lens=(.17, .22, .28, .34, .42, .47, .48, .46, .40), W=.66, seed=11, mark=.050, band=(.060, .088), clear=.016, bones=3, holes=None, art=None):
    """Short torn cape over the left shoulder, hung by Blender's cloth solver on whatever is worn beneath."""
    tr = tree_of(parts)
    raw = [vec(.104, -.120, 1.510), vec(.124, -.090, 1.535), vec(.137, -.046, 1.556), vec(.140, .000, 1.575), vec(.120, .085, 1.550), vec(.070, .15, 1.500), vec(.010, .18, 1.475), vec(-.050, .18, 1.455), vec(-.095, .18, 1.430)]
    out = [vec(.85, -.75, 0), vec(.95, -.5, 0), vec(1, -.25, 0), vec(1, .05, 0), vec(.9, .5, 0), vec(.55, .85, 0), vec(.15, 1, 0), vec(-.1, 1, 0), vec(-.3, 1, 0)]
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
            verts[j, i] = L[i] + O[i] * (o_ + .010 + w) + flare * d * d + vec(0, 0, .010 + z_)
    proxy = cloth_proxy(parts)
    pins = np.zeros((nv, nu))
    e, v = np.arange(nu) / (nu - 1), np.arange(nv)[:, None] / (nv - 1)
    pins[:] = .30 * smooth(.62, .40, e)[None] * smooth(.80, .25, v)      # friction of the shoulder holds it from sliding off
    pins[0], pins[1:3] = 1.0, .5
    P = hang_cloth(verts, bending=3.0, pins=pins)
    discard(proxy)
    log("cape draped")
    arm_dir = unit(EL - SH)
    H = float(max(lens)) * .95
    chain = [CH_] + ["DEF-cape.0%d" % (k + 1) for k in range(bones)]
    top, back = float(np.mean([q[2] for q in line[4:]])), .20
    for k in range(bones):
        D.extra.append(("cape.0%d" % (k + 1), "spine.003" if k == 0 else "cape.0%d" % k, (.05, back + .01 * k, top - H * k / bones), (.05, back + .01 * (k + 1), top - H * (k + 1) / bones)))

    def weights(p, v, x):
        f, q = v * bones, p - SH
        lo = min(int(f), bones - 1)
        run = min(max(float(q @ arm_dir), 0), L_UP + .04)
        k = .88 * float(smooth(.22, .10, np.linalg.norm(q - arm_dir * run))) * float(smooth(-.06, .07, q @ arm_dir))
        return {"DEF-upper_arm.L": k, chain[lo]: (1 - k) * (1 - f + lo), chain[lo + 1]: (1 - k) * (f - lo)}

    def paint(d, hem, a):
        for w in (.0045, .0105):
            d.stitch(np.abs(-d.y - w), d.x, pitch=.006, r=.0007)
        for c in band:
            q = np.abs(hem - c) - .0016
            d.paint("accent", q, .95, .0010)
            d.raise_(q, .0009, .0014)
        m = (band[0] + band[1]) / 2
        ph, y = (d.x / .030) % 1.0 - .5, (hem - m) / .030
        for q in ((np.abs(np.abs(ph) + np.abs(y) - .30) - .050) * .030, (np.abs(ph) + np.abs(y) - .10) * .030):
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
    tP, tN = lay_on(tr, [a + vec(-.004, -.006, -.004), a + vec(-.012, -.03, -.035), a + vec(-.018, -.05, -.075), a + vec(-.022, -.06, -.115)], .003, (0, -1, .3))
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
