# needs: home
# ============================================================================
#  DOCK MANIFEST  (id: dock_manifest)   cracked tablet on a clipboard, 35 cm
#  Ruggedised tablet in a rubber case, its screen broken in one corner and
#  still showing the shipping list; under it a clipboard of damp papers, a
#  spring clip, an elastic band and a pencil on a string.
#  Bones: root, tablet (lifts off)
# ============================================================================
ID = "dock_manifest"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BW, BL = .236, .350                                                            # clipboard
TW, TL, TH_, ZT, YAW, TX, TF = .172, .238, .0165, .0092, -5.5, .004, .024      # tablet: size, height it lies at, turn, place
LIST = [("C-104", "GRAIN", "40 T", "B3", 1), ("C-105", "GRAIN", "40 T", "B3", 1), ("C-117", "WATER FILTERS", "6 T", "B1", 1), ("C-118", "MEDICAL", "2 T", "B1", 2), ("C-122", "DIESEL", "18 T", "B4", 1), ("C-131", "FUEL CELLS", "9 T", "B4", 0),
        ("C-140", "TINNED FISH", "12 T", "B2", 1), ("C-152", "SEED", "3 T", "B2", 1), ("C-166", "NO LABEL", "31 T", "B7", 2), ("C-167", "NO LABEL", "31 T", "B7", 2), ("C-170", "TIMBER", "22 T", "B5", 1)]


def left(d, s, x, y, h, name, v=1.0, w=.17):
    """Text that starts at x."""
    d.text(s, x + (len(s) - 1) * h * .43 + h * .33, y, h, 0, name, w, v)


def shipping(d):
    """The list, a dead corner where it was hit, stuck columns, cracks that run out from the blow."""
    W, H, k = d.w, d.t, K
    d.paint("glow", d.box(0, H / 2 - .0105 * k, W, .021 * k), .20)
    left(d, "SHIPPING LIST", -W / 2 + .005 * k, H / 2 - .0072 * k, .0080 * k, "decal")
    left(d, "HARBOUR 3   TIDE 04:20", -W / 2 + .005 * k, H / 2 - .0162 * k, .0046 * k, "glow")
    d.text("07:52", W / 2 - .014 * k, H / 2 - .0072 * k, .0064 * k, 0, "decal", .17)
    y = H / 2 - .0275 * k
    cols = (-W / 2 + .005 * k, -W / 2 + .034 * k, W / 2 - .042 * k, W / 2 - .020 * k)
    for x, t in zip(cols, ("BOX", "GOODS", "LOAD", "AT")):
        left(d, t, x, y, .0040 * k, "glow", .7)
    d.paint("glow", d.box(0, y - .0042 * k, W * .95, .0004 * k), .8, .0004)
    for i, (a, b, c, e, st) in enumerate(LIST):
        yy = y - (.0118 + .0128 * i) * k
        name = "accent" if st == 2 else "decal" if st else "glow"
        if i == 8:
            d.paint("glow", d.box(0, yy, W * .95, .0118 * k, 0, .001 * k), .30)
        elif i % 2:
            d.paint("glow", d.box(0, yy, W * .95, .0118 * k, 0, .001 * k), .07)
        for x, t in zip(cols, (a, b, c, e)):
            left(d, t, x, yy, .0056 * k, name, .95)
        if st == 1:
            q = W / 2 - .0055 * k
            d.paint("glow", d.path([(q - .0020 * k, yy), (q - .0006 * k, yy - .0018 * k), (q + .0024 * k, yy + .0022 * k)]) - .0004 * k, 1.0)
    d.paint("glow", d.box(0, -H / 2 + .0085 * k, W * .95, .0120 * k, 0, .0015 * k), .30)
    d.text("11 BOXES - 2 NOT CLEARED", 0, -H / 2 + .0085 * k, .0052 * k, 0, "accent", .17)
    # the blow
    g = np.random.default_rng(17).uniform
    cx, cy = W * .27, -H * .23
    r, a = np.hypot(d.x - cx, d.y - cy), np.arctan2(d.y - cy, d.x - cx)
    dead = r - (.0165 + .0045 * np.sin(a * 3 + 1) + .0030 * np.sin(a * 7)) * k
    for n in ("glow", "accent", "decal"):
        d.clear(n, dead)
    for i, (x, n, v) in enumerate(((.0050, "glow", 1.0), (.0062, "accent", .9), (-.0110, "glow", .8), (.0150, "decal", .7))):
        col = np.maximum(np.abs(d.x - cx - x * k) - .00022 * k, dead * -1)
        d.paint(n, col, v, .0003)
    lines, n = [], 15
    for i in range(n):
        t, L_ = 6.2832 * (i + g(-.3, .3)) / n, g(.035, .16) * k * (1.4 if i % 4 == 0 else .75)
        P, q = [(cx, cy)], np.array((cx, cy))
        for j in range(7):
            t += g(-.17, .17)
            q = q + L_ / 7 * np.array((math.cos(t), math.sin(t)))
            P.append(tuple(q))
        lines.append(P)
        if g(0, 1) < .6:                                                      # forks
            j = int(g(2, 5))
            t2, q2 = t + g(.35, .7) * (1 if g(0, 1) < .5 else -1), np.array(P[j])
            lines.append([tuple(q2 + L_ * .10 * m * np.array((math.cos(t2), math.sin(t2)))) for m in range(5)])
    for rr in (.0045, .0095, .0175, .0290):                                   # rings between the rays
        for i in range(n):
            if g(0, 1) < (.9 if rr < .01 else .5):
                a0 = 6.2832 * i / n + g(-.1, .1)
                a1 = a0 + 6.2832 / n
                lines.append([(cx + rr * k * g(.9, 1.1) * math.cos(a0), cy + rr * k * g(.9, 1.1) * math.sin(a0)), (cx + rr * k * g(.9, 1.1) * math.cos(a1), cy + rr * k * g(.9, 1.1) * math.sin(a1))])
    for i, P in enumerate(lines):
        sd = d.path(P)
        d.sink(sd - .00018 * k, .0030, .0010)
        d.paint("scuff", sd - (.00026 if i % 3 else .00040) * k, .95, .0003)
        d.paint("decal", sd - .00012 * k, .16, .0003)
    d.paint("scuff", r - .0022 * k, .9, .001), d.sink(r - .0020 * k, .006, .002)
    d.scuffs(9, (.006 * k, .05 * k)), d.stain(-W * .30, -H * .34, .018 * k, .35)


def paper(kind, seed):
    """What is under the tablet: a form, a tide table, a hand-drawn map of the berths."""
    def art(d):
        W, H, k = d.w, d.t, K
        g = np.random.default_rng(seed).uniform
        if kind == "form":
            left(d, "HARBOUR AUTHORITY", -W / 2 + .010 * k, H / 2 - .012 * k, .0072 * k, "decal")
            left(d, "GOODS INWARD - COPY 3", -W / 2 + .010 * k, H / 2 - .021 * k, .0046 * k, "decal", .9)
            for i in range(27):
                y = H / 2 - (.032 + .0092 * i) * k
                d.paint("decal", d.box(0, y, W * .90, .00035 * k), .8, .0003)
                if i < 25:
                    left(d, f"{int(g(100, 999))}-{int(g(10, 99))}", -W / 2 + .013 * k, y - .0046 * k, .0040 * k, "decal", .85)
                    left(d, ("GRAIN", "ROPE", "SALT", "PUMPS", "CABLE", "OIL", "TENTS")[int(g(0, 6.99))], -W / 2 + .046 * k, y - .0046 * k, .0040 * k, "decal", .85)
                    left(d, f"{int(g(1, 60))} T", W / 2 - .066 * k, y - .0046 * k, .0040 * k, "decal", .85)
                    if g(0, 1) < .8:                                          # ticked by hand
                        x, y0 = W / 2 - .026 * k + g(-.002, .002) * k, y - .0046 * k
                        d.paint("thread", d.path([(x - .003 * k, y0), (x - .001 * k, y0 - .003 * k), (x + g(.004, .007) * k, y0 + g(.003, .006) * k)]) - .00035 * k, .9, .0003)
            for x in (-W * .45, -W / 2 + .043 * k, W / 2 - .070 * k, W / 2 - .036 * k, W * .45):
                d.paint("decal", d.box(x, H / 2 - (.032 + .0092 * 13) * k, .00035 * k, .0092 * 26 * k), .8, .0003)
            d.paint("thread", np.abs(np.hypot((d.x - W * .36) / 1.5, d.y + H * .40) - .0105 * k) - .0005 * k, .95, .0004)
        elif kind == "tide":
            left(d, "TIDE TABLE", -W / 2 + .010 * k, H / 2 - .012 * k, .0085 * k, "decal")
            for c in range(4):
                for i in range(26):
                    left(d, f"{int(g(0, 23)):02d}:{int(g(0, 59)):02d}", -W / 2 + (.012 + .048 * c) * k, H / 2 - (.028 + .0092 * i) * k, .0045 * k, "decal", .85)
            d.paint("accent", d.box(0, H / 2 - .0195 * k, W * .92, .0020 * k), .9)
        else:
            for x, y, w, h, r in ((-.05, .07, .06, .04, 6), (.04, .05, .05, .07, -8), (-.03, -.05, .08, .03, 3), (.05, -.08, .05, .05, 12)):
                d.paint("thread", np.abs(d.box(x * k, y * k, w * k, h * k, r)) - .0005 * k, .9, .0004)
        cx, cy = g(-.3, .3) * W, g(-.4, -.1) * H
        d.stain(cx, cy, g(.02, .04) * k, .55), d.stain(W * .45, -H * .45, .05 * k, .7)
        d.paint("run", np.abs(np.hypot(d.x - g(-.2, .4) * W, d.y + H * .42) - .031 * k) - .0011 * k, .55, .0008)
        for _ in range(4):                                                    # creases
            t, o = g(0, 3.14), g(-.4, .4) * W
            d.groove(np.abs(d.x * math.cos(t) + d.y * math.sin(t) - o), .0010 * k, .0010)
    return art


def sheet(M, kind, x, f, yaw, z, curl, seed):
    """Curled sheet of paper, drawn on both sides."""
    w, l = .206, .292
    nx, ny = 13, 19
    q = place((x, f, 0), yaw)
    g = np.random.default_rng(seed)
    ph = g.uniform(0, 6, 4)

    def h(u, v):
        e = max(0, (-v + .22) / .72) ** 2                                      # lifts toward the free end
        c = max(0, u * (1 if curl > 0 else -1) - .10) ** 2 * abs(curl) * max(0, .5 - v) ** 1.5
        k = z + .0060 * e * (1 + .5 * math.sin(u * 5 + ph[0])) + c + .0007 * math.sin(v * 17 + ph[1]) * (.5 - v) * math.cos(u * 6 + ph[2])
        px, pf = q(u * w, -v * l, 0)[:2]                                       # the elastic band holds the sheets down where it crosses them
        band = max(z + .0004, float(np.interp(abs(px), (TW / 2 - .010, TW / 2 + .010, BW / 2), (.019, .0125, .0050))) - .0026 + (z - .0064)) + .42 * max(0, abs(pf - .078) - .010)
        return min(k, band) if k > band else k
    P = lambda a, b: g3(*q(a / K, -b / K, h(a / K / w, b / K / l)))

    class Skin:
        def P(self, t, u):
            return P(u, t)

        def C(self, t, u):
            return P(u, t) - Z_ * K * .1

        def N(self, t, u):
            e = .002 * K
            return unit(np.cross(P(u + e, t) - P(u - e, t), P(u, t + e) - P(u, t - e)))
    plate(M, Skin(), (-l / 2 * K, l / 2 * K), (-w / 2 * K, w / 2 * K), 0, .00035 * K, "paper", RT, bev=.0001 * K, step=.0155 * K, lip=.0006 * K, art=paper(kind, seed), sided=True, seed=seed)


def clipboard(M, S):
    zb = .0036
    folded(M, place((0, 0, 0)), BW, BL, .012, [(.0016, 0), (0, .0010), (0, zb - .0010), (.0012, zb)], "hardb", floor=("first", "last"), n=6)
    sheet(M, "map", -.008, -.006, 3.2, zb + .0006, .05, 3)
    sheet(M, "tide", .012, .004, -4.5, zb + .0016, .10, 4)
    sheet(M, "form", -.004, .008, 1.4, zb + .0028, -.14, 5)
    # spring clip: base plate, jaw, coil, thumb lever
    f = -BL / 2 + .026
    cube(M, 0, f - .004, zb + .0010, .128, .036, .0018, "steel", .0006, 2)
    J = [(.0205, .0050), (.0200, .0085), (.0120, .0120), (.0010, .0148), (-.0085, .0175), (-.0190, .0245), (-.0310, .0278)]
    for w, a, b in ((.112, 0, 4), (.070, 3, 6)):
        V, F, U = [], [], []
        acc = 0.0
        pts = [hermite([i / 6 for i in range(7)], [list(p) for p in J], t) for t in np.linspace(a / 6, b / 6, 11)]
        for i, p in enumerate(pts):
            t = pts[min(i + 1, 10)] - pts[max(i - 1, 0)]
            n = np.array((t[1], -t[0])) / np.linalg.norm(t) * .0008
            n = n if n[1] > 0 else -n
            ww = w * (1 - .12 * (i / 10) ** 3)
            acc += np.linalg.norm(p - pts[i - 1]) if i else 0
            for s in (1, -1):
                for x in (-ww / 2, ww / 2):
                    V.append(g3(x, f + p[0] + n[0] * s, zb + p[1] + n[1] * s))
        m = len(pts)
        for i in range(m - 1):
            A, B = 4 * i, 4 * i + 4
            F += [(A, B, B + 1, A + 1), (A + 2, A + 3, B + 3, B + 2), (A, A + 2, B + 2, B), (A + 1, B + 1, B + 3, A + 3)]
        F += [(0, 1, 3, 2), (4 * m - 4, 4 * m - 2, 4 * m - 1, 4 * m - 3)]
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in V]
        for q in F:
            bm.faces.new([vs[k] for k in q])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm_part(M, bm, "steel", RT)
    run(M, [(-.060, f - .003, zb + .0070), (.060, f - .003, zb + .0070)], .0022, "steel", 10)
    P = [(.030 * (2 * k / 90 - 1), f - .003 + .0046 * math.cos(k * .80), zb + .0070 + .0046 * math.sin(k * .80)) for k in range(91)]
    run(M, P, .0009, "steel", 5)
    for s in (-1, 1):
        cube(M, s * .058, f - .003, zb + .0055, .0030, .015, .0095, "steel", .0010, 2)
        turnpart(M, [(0, 0), (.0040, 0), (.0040, .0008), (.0022, .0020), (0, .0022)], (s * .050, f + .009, zb + .0019), Z_, "steel", 14)
    # pencil on its string
    a, b = np.array((.098, .070, .0125)), np.array((.143, -.085, .0042))
    d = (b - a) / np.linalg.norm(b - a)
    ax = vec(d[0], -d[1], d[2])
    L_ = np.linalg.norm(b - a)
    turnpart(M, [(0, 0), (.0008, .0012), (.0012, .0040)], tuple(a), ax, "dark", 6, caps=(False, False))
    turnpart(M, [(.0012, .0040), (.0036, .0175)], tuple(a), ax, "pinew", 6, caps=(False, False))
    turnpart(M, [(.0036, .0175), (.0037, .0180), (.0037, L_ - .014)], tuple(a), ax, "red_", 6, caps=(False, False))
    turnpart(M, [(.0040, L_ - .0145), (.0040, L_ - .006)], tuple(a), ax, "steel", 12)
    turnpart(M, [(.0036, L_ - .006), (.0036, L_ - .001), (.0028, L_), (0, L_)], tuple(a), ax, "eraser", 12)
    e = a + d * (L_ - .018)
    run(M, [(e[0] + .0042 * math.cos(t), e[1] + .001 * t / 6.28 * 1.6, e[2] + .0042 * math.sin(t)) for t in np.linspace(0, 18.85, 40)], .0007, "string", 5)
    run(M, [tuple(e + (.004, .003, 0)), (.158, -.050, .0015), (.150, -.150, .0012), (.095, -.196, .0012), (.045, -.180, .0030), (.036, f - .010, zb + .0125), (.034, f + .000, zb + .0148)], .0008, "string", 6, .03)


def tablet(M, S):
    b = "tablet"
    q = place((TX, TF, ZT), YAW)
    R = .015
    # rubber case with thick corners and grip ribs, glass set into it
    folded(M, q, TW, TL, R, [(.008, 0), (.0015, .0006), (0, .0022), (0, TH_ - .0030), (.0012, TH_ - .0006), (.0030, TH_), (.0058, TH_), (.0070, TH_ - .0008), (.0074, TH_ - .0022)], "case_", b, floor=("first", "last"), n=6)
    for a in (-1, 1):
        for c in (-1, 1):
            C = (a * (TW / 2 - R), c * (TL / 2 - R))
            A = [math.atan2(c, a) + t for t in np.linspace(-1.0, 1.0, 9)]
            for z, r in ((.0050, .0044), (.0115, .0044)):
                run(M, [q(C[0] + (R + .0004) * math.cos(t), C[1] + (R + .0004) * math.sin(t), z) for t in A], r, "case_", 8, 0, b)
    for s in (-1, 1):
        for i in range(9):
            box(M, (g3(*q(s * (TW / 2 + .0004), -.040 + .010 * i, TH_ / 2)), q.X, q.F, q.Z), (.0022 * K, .0052 * K, .0105 * K), "case_", b, .0008 * K, 1)
    X, U = q.X, -q.F
    sw, sl = TW - .0165, TL - .0165
    face(M, S, g3(*q(0, 0, TH_ - .0026)), X, U, sw * K, sl * K, "black_", lambda d: (d.scuffs(6, (.01 * K, .04 * K)),), .0010 * K, cut=.006 * K, bone=b, bev=.0003 * K, step=.05 * K, lip=.001 * K)
    face(M, S, g3(*q(0, .001, TH_ - .0018)), X, U, (sw - .013) * K, (sl - .024) * K, "screen", shipping, .0008 * K, bone=b, bev=.0002 * K, step=.03 * K, lip=.0008 * K)
    turnpart(M, [(.0022, 0), (.0022, .0004), (.0014, .0006), (0, .0002)], q(0, -sl / 2 + .0060, TH_ - .0017), q.Z, "steel", 14, b)
    turnpart(M, [(.0011, 0), (.0011, .0005), (0, .0007)], q(.014, -sl / 2 + .0060, TH_ - .0017), q.Z, "amberl", 10, b, wear=False)
    for i in range(3):                                                        # real buttons in the bottom bezel
        o = q((i - 1) * .026, sl / 2 - .0055, TH_ - .0014)
        box(M, (g3(*o), q.X, q.F, q.Z), (.013 * K, .0048 * K, .0016 * K), "case_", b, .0006 * K, 2)
    # splinters of glass that have come away at the blow
    g = np.random.default_rng(4).uniform
    for i in range(5):
        o = q((sw - .013) * .27 + g(-.012, .012), .001 + (sl - .024) * .23 + g(-.012, .012), TH_ - .0006 + g(0, .0006))
        s = g(.0022, .0048)
        pane(S, [tuple(np.array(o) + s * np.array((math.cos(t + i), math.sin(t + i), g(.05, .30)))) for t in (0, 1.7, 3.0, 4.6)], b)
    # power button, port flaps, stylus loop, antenna bump
    for y in (-.060, -.046):
        box(M, (g3(*q(TW / 2 + .0010, y, TH_ / 2)), q.X, q.F, q.Z), (.0024 * K, .0100 * K, .0052 * K), "red_" if y < -.05 else "gun", b, .0010 * K, 2)
    for x, w in ((-.036, .026), (.004, .018), (.036, .020)):
        box(M, (g3(*q(x, TL / 2 + .0006, TH_ / 2 - .0006)), q.X, q.F, q.Z), (w * K, .0024 * K, .0088 * K), "case_", b, .0010 * K, 2)
        run(M, [q(x - w * .3, TL / 2 + .0024, TH_ / 2), q(x + w * .3, TL / 2 + .0024, TH_ / 2)], .0008, "case_", 6, 0, b)
    turnpart(M, [(0, 0), (.0058, 0), (.0062, .0015), (.0058, .0240), (.0036, .0270), (0, .0275)], q(-TW / 2 + .024, -TL / 2 + .002, TH_ / 2), -q.F, "case_", 16, b)
    # asset label on the bottom bezel, elastic band that holds it to the board
    f0 = .078
    P = [(-BW / 2 - .0012, f0, .0002), (-BW / 2 - .0014, f0, .0040), (-TW / 2 - .010, f0 + .001, .0130), (-TW / 2 + .004, f0 + .001, ZT + TH_ + .0012), (0, f0, ZT + TH_ + .0010), (TW / 2 - .001, f0 - .001, ZT + TH_ + .0012), (TW / 2 + .012, f0 - .001, .0130), (BW / 2 + .0014, f0, .0040), (BW / 2 + .0012, f0, .0002)]
    V, F, uv = [], [], []
    T = np.linspace(0, 1, 41)
    C = [hermite([i / 8 for i in range(9)], [list(p) for p in P], t) for t in T]
    for i, c in enumerate(C):
        t = C[min(i + 1, 40)] - C[max(i - 1, 0)]
        n = np.array((-t[2], 0, t[0]))
        n = n / np.linalg.norm(n) * .0011
        for m, s in ((0, -1), (0, 1), (1, 1), (1, -1)):
            V.append(g3(c[0] + n[0] * m, c[1] + s * .0060, c[2] + n[2] * m))
    for i in range(40):
        a = 4 * i
        for m in range(4):
            j = (m + 1) % 4
            F.append((a + m, a + j, a + 4 + j, a + 4 + m))
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in V]
    for k in F:
        bm.faces.new([vs[j] for j in k])
    bm.faces.new(vs[:4]), bm.faces.new(vs[-4:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm_part(M, bm, "elastic", RT)


def build_dock_manifest():
    NATURE["hardb"] = lambda G: lambda N: dict(color=N.mix(N.mul(N.attr("wear"), .8), N.mix(N.noise(55, 6, .7), (.105, .052, .026), (.050, .026, .015)), (.26, .155, .085)), rough=N.add(.42, N.mul(N.noise(30, 4), .26)), metal=0.0, height=N.mul(N.noise(160, 4), .0004), round=.0006)
    for k, c, r in (("pinew", (.52, .34, .17), .75), ("eraser", (.50, .16, .15), .85), ("string", (.52, .46, .34), .92), ("elastic", (.022, .024, .030), .80)):
        NATURE[k] = lambda G, c=c, r=r: lambda N: dict(color=N.mix(N.noise(90, 4), c, tuple(q * .66 for q in c)), rough=r, metal=0.0, height=N.mul(N.noise(400, 2), .0003), round=0)
    paints = {"case_": ((.520, .175, .020), (.380, .125, .016)), "black_": ((.012, .013, .015), (.008, .009, .010)), "red_": ((.42, .035, .028), (.32, .025, .020))}
    R = build_place("Dock Manifest", .205, {"manifest_all": lambda M, S: (clipboard(M, S), tablet(M, S))}, [(RT, None, (0, 0, 0), (0, 0, .03)), ("tablet", RT, (TX, TF, ZT), (TX, TF, ZT + .03))],
                    res=1700, glass=((.62, .72, .74), .22), use=("screen", "paper", "hardb", "pinew", "eraser", "string", "elastic"), paints=paints, lamps_={"amberl": (1.0, .42, .06)}, screen=((.05, .55, .78), (1.0, .36, .06)),
                    paper=((.66, .62, .51), (.53, .49, .38)), accent=((.10, .24, .42), (.08, .19, .33)), mark=(.70, .70, .66), wear=.0022, dusty=.06, grime=.8)
    R["power"] = {"manifest_all": 1.0}
    return R


if __name__ == "__main__":
    finish(build_dock_manifest(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
