# ============================================================================
#  THE CRADLE  (id: cradle_station)   the whole station, 1.1 km long
#  A turning ring of 24 mismatched segments round a long spine: dock head with
#  four arms, the old town drum, cargo truss, hub, fuel balls, engineering with
#  radiator fins, patched solar wings, reactor tail, masts and dishes.
#  Bones: root (spine), ring (turns), dish
# ============================================================================
ID = "cradle_station"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
RR, RF, RA, RB = 262.0, 40.0, 21.0, 33.0                                      # ring: radius, place on the spine, half thickness, half width
RG = "ring"


def windows(d, row=9.0, col=4.6, w=2.6, h=1.5, lit=.52, turn=False, margin=4.0, v=1.0, shift=0.0):
    """Decks of small windows, whole blocks awake or asleep, a curtain here and there."""
    x, y = (d.y, d.x) if turn else (d.x, d.y)
    s0 = float(d.rng.uniform(0, 99))
    fx, fy = x / (col * K) + shift, y / (row * K)
    ix, iy = np.floor(fx), np.floor(fy)
    n = lambda k, a=ix, b=iy: np.modf(np.abs(np.sin(a * 12.9898 + b * 78.233 + s0 + k) * 43758.5453))[0]
    block = np.modf(np.abs(np.sin(np.floor(ix / 6) * 9.71 + iy * 31.3 + s0) * 9631.7))[0]
    there = (block < .74) & (d.rim > margin * K)
    sd = np.maximum(np.abs(fx - ix - .5) * col - w / 2, np.abs(fy - iy - .5) * row - h / 2) * K
    sd = np.where(there, sd, 1.0)
    d.sink(sd - .4 * K, .0011, .0008)
    d.paint("cut", sd - .25 * K, .95, .0008)
    on_ = n(0) < lit * np.where(n(3, np.floor(ix / 6), iy) < .7, 1.25, .25)
    d.paint("glow", np.where(on_, sd, 1.0), 1.0, .0007)
    dim = n(5) * .6 + .4
    if "glow" in d.m:
        d.m["glow"] = (d.m["glow"] * np.where(on_ & (sd < .001), dim, 1.0) * v).astype(np.float32)


def sheet(cell=17, words=(), win=None, patches=0, extra=None, dirt=6, **k):
    """Hull skin at station scale."""
    base = skin(cell, **{**dict(hatch=.10, vent=.08, rivets=0, notes=0, tone=.75, wear=0, line=.0011, edge=.0014, lift=.0008), **k})

    def art(d):
        base(d)
        g = d.rng.uniform
        for _ in range(patches):
            w, h = g(9, 22), g(7, 16)
            if d.w > w * 1.4 * K and d.t > h * 1.4 * K:
                patch(d, g(-.5, .5) * (d.w / K - w * 1.3), g(-.5, .5) * (d.t / K - h * 1.3), w, h, g(-6, 6), g(0, 1.2), False, 0, False, g(0, 1) < .35)
        if win:
            windows(d, **win)
        for t, x, y, h, *r in words:
            d.text(t, x * K, y * K, h * K, r[0] if r else 0, r[1] if len(r) > 1 else "decal", .19)
        if extra:
            extra(d)
        d.runs([(g(-.5, .5) * d.w, g(-.2, .5) * d.t) for _ in range(dirt)], (8 * K, 30 * K), 1.5 * K, .7)
    return art


def cage(M, a, b, w, h, n, mat="steel", r=.9, bone=RT, skip=()):
    """Lattice girder: four rails, frames, one diagonal on every side."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    u = np.cross(t, (0, 0, 1.0) if abs(t[2]) < .9 else (0, 1.0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(u, t)
    C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    at_ = lambda i, k: tuple(a + (b - a) * i / n + u * C[k % 4][0] * w / 2 + v * C[k % 4][1] * h / 2)
    for k in range(4):
        run(M, [at_(0, k), at_(n, k)], r * 1.35, mat, 5, 0, bone)
    for i in range(n + 1):
        for k in range(4):
            run(M, [at_(i, k), at_(i, k + 1)], r * .8, mat, 4, 0, bone, ends=(False, False))
            if i < n and (i, k) not in skip:
                run(M, [at_(i, k + i % 2), at_(i + 1, k + 1 - i % 2)], r * .7, mat, 4, 0, bone, ends=(False, False))


def bead(M, p, r, mat="amber", bone=RT):
    turnpart(M, [(0, -r), (r * .75, -r * .66), (r, 0), (r * .75, r * .66), (0, r)], p, Z_, mat, 8, bone, wear=False, caps=(False, False))


def body(M, H, f0, f1, n, seg=48, off=-1.2, ends=(True, True)):
    solid(M, H, f0, f1, n, "gun", RT, seg, off=off * K, ends=ends)


def skinned(M, H, f0, f1, u0, u1, art, mat="enamel", th=1.7, gap=.45, bone=RT, step=13, bev=.5, seed=None, off=0.0, **k):
    e = math.degrees(gap / max(8, np.linalg.norm(H.P((f0 + f1) / 2 * (K if isinstance(H, Hull) else 1), (u0 + u1) / 2) - H.C((f0 + f1) / 2 * (K if isinstance(H, Hull) else 1), 0)) / K))
    c = K if isinstance(H, Hull) else 1
    g_ = gap * c if c != 1 else math.degrees(gap / RR)
    plate(M, H, (f0 * c + g_, f1 * c - g_), (u0 + e, u1 - e), off * K, th * K, mat, bone, bev=bev * K, step=step * K, lip=1.2 * K, art=art, seed=seed, **k)


def tube_hull(st):
    return Hull([(f * K, x * K, z * K, a * K, b * K, c * K, n) for f, x, z, a, b, c, n in st])


def drum_hull(f0, f1, r0, r1=None, n=2.0):
    r1 = r0 if r1 is None else r1
    return tube_hull([(f0, 0, 0, r0, r0, r0, n), ((f0 + f1) / 2, 0, 0, (r0 + r1) / 2, (r0 + r1) / 2, (r0 + r1) / 2, n), (f1, 0, 0, r1, r1, r1, n)])


def collar(M, f, r, w=4, h=3, mat="steel", bone=RT, seg=48):
    turnpart(M, [(r - h, -w / 2), (r + h * .7, -w / 2), (r + h, -w / 4), (r + h, w / 4), (r + h * .7, w / 2), (r - h, w / 2)], (0, f, 0), MUZZLE, mat, seg, bone, caps=(False, False))


def on_drum(r, a, f):
    """Point r metres from the axis at clock angle a (0 = up, 90 = right)."""
    return (r * math.sin(rad(a)), f, r * math.cos(rad(a)))


# ------------------------------------------------------------------ the ring ---
SHADES = "e e b e e g e y e e b e e e r e e b e e o e e g".split()
LOOKS = dict(e="enamel", b="blue", y="yellow_", r="red_", o="olive_", g="glass")


def ring(M, S):
    H = Hoop(g3(0, RF, 0), MUZZLE, RR * K, RA * K, RB * K, 5.5)
    A = 15.0
    solid(M, H, 0, 360, 96, "gun", RG, 24, off=-1.4 * K, ends=(False, False))
    name = "EREBUS CRADLE"
    for i in range(24):
        t0, t1 = i * A + .55, (i + 1) * A - .55
        kind = LOOKS[SHADES[i]]
        mat = "enamel" if kind == "glass" else kind
        art_side = lambda front, i=i: sheet(15, win=dict(row=8.5, turn=True, lit=.60, margin=5), patches=1 + i % 2, extra=None if i % 5 else (lambda d: d.stripes(np.abs(d.rim - 3 * K) - 1.4 * K, 6 * K, "accent", 45)))
        # rim (outward), front side, inner side (toward the hub), back side
        skinned(M, H, t0, t1, -47, 47, sheet(16, patches=1, win=dict(row=11, turn=True, lit=.35, margin=6) if i % 3 == 0 else None, dirt=8), mat, bone=RG, seed=1000 + i)
        letter = name[(i - 5) % 24] if (i - 5) % 24 < len(name) else ""
        if letter.strip():
            def big(d, c=letter):
                sheet(18, dirt=5, patches=0)(d)
                d.text(c, 0, 0, 25 * K, 90, "decal", .20)
            side = big
        else:
            side = art_side(True)
        skinned(M, H, t0, t1, 49, 131, side, "enamel" if letter.strip() else mat, bone=RG, seed=2000 + i, step=16)
        skinned(M, H, t0, t1, 229, 311, art_side(False), mat if i % 4 else "blue", bone=RG, seed=4000 + i, step=16)
        if kind != "glass":
            skinned(M, H, t0, t1, 133, 227, sheet(15, win=dict(row=10, turn=True, lit=.62, margin=5), patches=i % 2), "blue" if i % 5 == 1 else "enamel", bone=RG, seed=3000 + i)
        else:                                                                 # gardens under glass, facing the hub
            for k in range(10):
                t = t0 + (t1 - t0) * (k + .5) / 10
                for u in (150, 168, 192, 210):
                    q = H.P(t, u) / K
                    n = H.N(t, u)
                    c = q - n * .5
                    s = 3.2 + 1.3 * math.sin(k * 5.1 + u)
                    turnpart(M, [(s, -.5), (s * .95, s * .5), (s * .55, s * 1.05), (0, s * 1.25)], (c[0], -c[1], c[2]), n, "leaf_", 7, RG, caps=(False, False), wear=False)
            for u in (141, 180, 219):
                P = [H.P(t0 + (t1 - t0) * k / 8, u) / K + H.N(t0 + (t1 - t0) * k / 8, u) * 8.5 for k in range(9)]
                run(M, [(p[0], -p[1], p[2]) for p in P], .7, "steel", 5, 0, RG)
            for k in range(6):
                t = t0 + (t1 - t0) * k / 5
                P = [H.P(t, u) / K + H.N(t, u) * (8.5 if 138 < u < 222 else 1.0) for u in (135, 141, 160, 180, 200, 219, 225)]
                run(M, [(p[0], -p[1], p[2]) for p in P], .8, "steel", 5, 0, RG)
            for u in (159, 201):
                P = [H.P(t0 + (t1 - t0) * k / 8, u) / K + H.N(t0 + (t1 - t0) * k / 8, u) * 6.6 for k in range(9)]
                run(M, [(p[0], -p[1], p[2]) for p in P], .55, "grow", 5, 0, RG)
            c = [[H.P(t, u) + H.N(t, u) * 8.6 * K for u in (137, 158, 180, 202, 223)] for t in np.linspace(t0, t1, 7)]
            S.panes.append((c, RG))
        # bulkhead between two segments, lamp on its outer edge
        t = i * A
        P = [H.P(t, u) + H.N(t, u) * 1.6 * K for u in np.linspace(0, 360, 29)[:-1]]
        along = H.along(t)
        grid_tube(M, [[p + along * w * K + H.N(t, u) * h * K for p, u in zip(P, np.linspace(0, 360, 29)[:-1])] for w, h in ((-2.2, -2.4), (-2.2, 0), (-1.4, .8), (1.4, .8), (2.2, 0), (2.2, -2.4))], "steel", RG, (False, False))
        for u in (0, 90, 270):
            p = (H.P(t, u) + H.N(t, u) * 3.6 * K) / K
            bead(M, (p[0], -p[1], p[2]), 1.5, "amber" if u else "red", RG)
        # small things on the rim: tanks, vents, dishes, airlocks
        g = np.random.default_rng(70 + i)
        for _ in range(4):
            tt, u = g.uniform(t0 + 2, t1 - 2), float(g.choice([-28, -12, 8, 24]))
            p, n, a_ = H.P(tt, u) / K + H.N(tt, u) * 1.5, H.N(tt, u), H.along(tt)
            k = int(g.integers(0, 3))
            q = (p[0], -p[1], p[2])
            if k == 0:
                box(M, (p * K, a_, MUZZLE, n), (g.uniform(5, 10) * K, g.uniform(5, 9) * K, g.uniform(3, 6) * K), S.mat("gun"), RG, .6 * K, 1)
            elif k == 1:
                turnpart(M, [(2.6, 0), (2.6, 2.6), (1.8, 3.6), (0, 3.8)], q, n, "steel", 10, RG)
            else:
                turnpart(M, [(2.1, -5), (2.6, -4), (2.6, 4), (2.1, 5)], tuple(np.array(q) + np.array((n[0], -n[1], n[2])) * 2.2), a_, "yellow_" if g.uniform() < .3 else "enamel", 10, RG)
    for u in (62, 118, 242, 298):                                             # pipes and cable runs all the way round both sides
        P = [H.P(t, u) / K + H.N(t, u) * 2.6 for t in np.linspace(0, 360, 97)]
        run(M, [(p[0], -p[1], p[2]) for p in P], .8 if u in (62, 298) else 1.1, "steel" if u != 118 else "yellow_", 6, 0, RG, ends=(False, False))
    # six spokes: lift shafts with a lamp line, collars, stays
    for i in range(6):
        a = 60 * i
        d_ = lambda r, da=0, f=RF: on_drum(r, a + da, f)
        st = [(k, g3(*d_(66 + (RR - RA - 62) * k)), r * K, r * K, r * K, 2.6) for k, r in ((0, 11), (.10, 8.2), (.5, 7.8), (.90, 8.2), (1, 12))]
        L = Limb(st, front=tuple(MUZZLE))
        L.fixed = True
        solid(M, L, 0, 1, 14, "gun", RG, 20, off=-.8 * K)
        for j in range(5):
            for q in range(4):
                e = 5.0
                plate(M, L, (.02 + .192 * j, .02 + .192 * (j + 1) - .008), (90 * q + e, 90 * q + 90 - e), 0, .9 * K, "enamel" if (i + j * 2 + q) % 7 else "blue", RG, bev=.35 * K, step=14 * K, lip=.8 * K, art=sheet(11, win=dict(row=6, col=5, w=2.0, h=1.6, lit=.75, margin=2) if q in (0, 2) else None, dirt=1), seed=5000 + i * 50 + j * 5 + q)
            q = d_(66 + (RR - RA - 62) * (.02 + .192 * j))
            turnpart(M, [(7, -1.3), (10.4, -1.3), (10.8, 0), (10.4, 1.3), (7, 1.3)], q, g3(*d_(1, 0, 0)) / K, "steel", 20, RG, caps=(False, False))
        for s in (-1, 1):
            for da in (-9, 9):
                run(M, [on_drum(60, a, RF + s * 34), on_drum(RR - RA - 1, a + da, RF + s * 24)], .55, "steel", 4, 0, RG, ends=(False, False))
        q = d_(RR - RA - 6)
        turnpart(M, [(12, -5), (19, 3), (20, 7), (12, 7)], q, g3(*d_(1, 0, 0)) / K, "enamel", 22, RG, caps=(False, False))
    # turning hub
    G = drum_hull(RF - 30, RF + 30, 64)
    solid(M, G, (RF - 30) * K, (RF + 30) * K, 4, "gun", RG, 48, off=-1.2 * K)
    for i in range(12):
        skinned(M, G, RF - 26, RF + 26, 30 * i - 15, 30 * i + 15, sheet(13, win=dict(row=9, lit=.6) if i % 2 else None, patches=i % 3 == 0, extra=None if i % 2 else (lambda d: d.stripes(np.abs(np.abs(d.y) - 21 * K) - 2 * K, 6 * K, "accent", 45))), "enamel" if i % 5 else "blue", bone=RG, seed=6000 + i)
    for f in (RF - 29, RF + 29):
        collar(M, f, 64, 5, 3.4, "steel", RG)


# ------------------------------------------------------------------ the spine ---
def drum_(M, H, f0, f1, rows, n, art, mats=("enamel",), seed=0, twist=0.0, ends=(True, True)):
    body(M, H, f0 * K, f1 * K, rows * 2, ends=ends)
    for j in range(rows):
        a, b = f0 + (f1 - f0) * j / rows, f0 + (f1 - f0) * (j + 1) / rows
        for i in range(n):
            u = 360 * (i + twist * (j % 2)) / n
            skinned(M, H, a, b, u, u + 360 / n, art(j, i), mats[(i * 7 + j * 3 + i // 2) % len(mats)], seed=seed + j * 40 + i)


def spine(M, S):
    E5 = ("enamel", "enamel", "blue", "enamel", "enamel", "enamel", "blue2_", "enamel")
    # core tube the whole length
    run(M, [(0, -470, 0), (0, 500, 0)], 12, "gun", 20)
    # --- dock head: wide collar, mouth with light inside, berth clamps
    H = tube_hull([(470, 0, 0, 40, 40, 40, 3.2), (492, 0, 0, 56, 56, 56, 3.2), (520, 0, 0, 58, 58, 58, 3.2), (552, 0, 0, 50, 50, 50, 3.2)])
    drum_(M, H, 470, 552, 3, 12, lambda j, i: sheet(15, win=dict(row=8, lit=.55) if j == 1 else None, patches=(i + j) % 3 == 0, words=[("0%d" % (i // 3 + 1), 0, 0, 13)] if j == 2 and i % 3 == 1 else ()), ("enamel", "enamel", "yellow_", "enamel", "blue"), 100, ends=(True, False))
    turnpart(M, [(47, 552), (47, 559), (42, 562), (35, 560), (33, 540), (31, 505), (0, 503)], (0, 0, 0), MUZZLE, "steel", 40, caps=(False, False))
    for i in range(8):                                                        # guide lights and rails inside the mouth
        run(M, [on_drum(32.2, 45 * i, 508), on_drum(33.6, 45 * i, 556)], 1.0, "strip" if i % 2 else "yellow_", 6)
    turnpart(M, [(16, 503.5), (16, 506), (12, 506), (12, 504)], (0, 0, 0), MUZZLE, "strip", 24, caps=(False, False), wear=False)
    pan(M, S, 0, 504, 0, 20, 20, "enamel", lambda d: (sheet(6)(d), d.text("1", 0, 0, 12 * K, 0, "decal")), .8, bev=.3, step=9)
    for i in range(4):                                                        # four long arms with a berth at the end of each
        a = 45 + 90 * i
        p0, p1, p2 = on_drum(50, a, 500), on_drum(128, a, 500), on_drum(128, a, 566)
        cage(M, p0, p1, 13, 13, 6, "steel", .75)
        run(M, [p0, p1], 4.2, "enamel", 12)
        cube(M, *p1, 21, 24, 21, "enamel" if i % 2 else "blue", 2, 2, roll=-a)
        cage(M, p1, p2, 11, 11, 5, "yellow_", .7)
        run(M, [p1, p2], 3.4, "enamel", 12)
        turnpart(M, [(4, 0), (9, 2), (9, 7), (6.4, 8), (6.4, 11), (4.4, 11.4), (4.2, 6), (0, 6)], p2, MUZZLE, "steel", 20, caps=(False, False))
        for q in range(3):
            c = on_drum(9, 120 * q + a, 0)
            cube(M, p2[0] + c[0], p2[1] + 8, p2[2] + c[2], 3, 12, 3, "red_", .5, roll=-120 * q - a)
        for q in (-1, 1):
            bead(M, tuple(np.array(p1) + np.array(on_drum(12, a + q * 90, 0)) * 1.0), 1.3, "amber")
        bead(M, tuple(np.array(p1) + np.array(on_drum(13, a, 0))), 1.5, "red")
    # --- old town: the first drum, forty years of patches
    H = drum_hull(330, 458, 60)
    drum_(M, H, 330, 458, 4, 12, lambda j, i: sheet(15, win=dict(row=8.6, lit=.62 if (i + j) % 4 else .25) if (i * 5 + j) % 9 else None, patches=1 + (i + j) % 2, words=[("OLD TOWN", 0, 4, 5.4)] if (i * 5 + j) % 9 == 0 and i % 2 == 0 else (("DECK %d" % (j + 2), 0, 0, 5.0),) if (i * 5 + j) % 9 == 0 else ()), E5, 300, .5)
    for f, r in ((330, 60), (362, 60), (394, 60), (426, 60), (458, 60)):
        collar(M, f, r, 3.4, 2.6 if f not in (330, 458) else 4.2)
    turnpart(M, [(60, 458), (52, 466), (40, 471)], (0, 0, 0), MUZZLE, "blue", 48, caps=(False, False))
    turnpart(M, [(17, 312), (40, 318), (60, 330)], (0, 0, 0), MUZZLE, "blue", 48, caps=(False, False))
    for a, f, r in ((22, 410, 8), (75, 378, 7), (140, 440, 9), (200, 350, 7), (262, 410, 10), (318, 378, 8)):                  # bays people added later: domes and boxes with windows
        p, ax = on_drum(60, a, f), g3(*on_drum(1, a, 0)) / K
        turnpart(M, [(r * 1.25, -1), (r * 1.25, 2), (r, 3), (r, r * .5), (r * .82, r * .95), (r * .45, r * 1.25), (0, r * 1.33)], p, ax, "enamel" if a % 2 else "steel", 20, caps=(False, False))
        for k in range(8):
            t = 2 * math.pi * k / 8
            u, v = np.array(on_drum(1, a + 90, 0)), np.array((0, 1.0, 0))
            q = np.array(p) + np.array(on_drum(1, a, 0)) * (r * .55) + (u * math.cos(t) + v * math.sin(t)) * r * .97
            bead(M, tuple(q), .85, "strip")
    # --- cargo truss
    cage(M, (0, 232, 0), (0, 318, 0), 40, 40, 5, "steel", 1.2)
    g = np.random.default_rng(3)
    cols = ("red_", "yellow_", "blue", "olive_", "enamel", "blue2_", "enamel", "rust_")
    for a in range(4):
        for i in range(6):
            for k in range(2):
                if g.uniform() < .86:
                    p = on_drum(29, 90 * a, 239 + 14.2 * i)
                    s = np.array(on_drum(1, 90 * a + 90, 0)) * (-9.6 if k else 9.6)
                    cube(M, p[0] + s[0], p[1], p[2] + s[2], 17.6, 12.6, 14, cols[int(g.integers(0, 8))], .7, 1, roll=-90 * a)
                    if g.uniform() < .35:
                        p = on_drum(43.5, 90 * a, 239 + 14.2 * i)
                        cube(M, p[0] + s[0], p[1], p[2] + s[2], 17.6, 12.6, 14, cols[int(g.integers(0, 8))], .7, 1, roll=-90 * a)
    # --- hub bearings
    H = drum_hull(70, 232, 40, 34)
    drum_(M, H, 74, 230, 3, 10, lambda j, i: sheet(14, win=dict(row=9, lit=.5) if (i + j) % 3 == 0 else None, patches=(i + j) % 2), ("enamel", "blue", "enamel", "enamel"), 600, .5)
    for f, r in ((74, 58), (232, 36), (180, 37), (128, 39)):
        collar(M, f, r, 6 if r == 58 else 3, 3)
    turnpart(M, [(40, 88), (52, 82), (60, 76), (60, 71), (30, 71)], (0, 0, 0), MUZZLE, "blue", 48, caps=(False, False))
    for i in range(24):                                                       # bearing blocks and lamps round the collar
        c = on_drum(54.5, 15 * i, 81)
        cube(M, *c, 5.5, 5, 9 if i % 2 else 6, "steel" if i % 3 else "yellow_", .6, 1, roll=-15 * i)
        if i % 4 == 0:
            bead(M, on_drum(61, 15 * i, 80), 1.2, "amber")
    turnpart(M, [(30, 9), (60, 9), (60, 4), (50, -4), (24, -14)], (0, 0, 0), MUZZLE, "steel", 48, caps=(False, False))
    # --- fuel balls round a truss
    cage(M, (0, -112, 0), (0, -8, 0), 26, 26, 6, "steel", 1.0)
    for f in (-36, -84):
        for i in range(4):
            a = 45 + 90 * i
            p = on_drum(38, a, f)
            G = Globe(g3(*p), 21.5 * K)
            solid(M, G, -88, 88, 10, "steel", RT, 24, (-180, 180), off=-.6 * K)
            for lo, hi, n in ((-60, 0, 3), (0, 60, 3)):
                for q in range(n):
                    plate(M, G, (lo + 1, hi - 1), (-180 + 120 * q + 2, -60 + 120 * q - 2), 0, .7 * K, "enamel" if (i, f) != (1, -84) else "rust_", RT, bev=.3 * K, step=12 * K, lip=.8 * K, art=sheet(13, hatch=0, vent=0, words=[("LOX %d" % (i + 1 + 4 * (f < -50)), 0, 0, 7)] if lo == 0 else (), dirt=3), seed=900 + i * 9 + q + (f < -50) * 60 + (lo == 0) * 4)
            for s in (-1, 1):
                run(M, [tuple(np.array(on_drum(16, a, f + s * 10))), tuple(np.array(p) + np.array((0, s * 17, 0)) + np.array(on_drum(-8, a, 0)))], 1.2, "steel", 6)
            run(M, [p, on_drum(12, a, f)], 2.0, "yellow_", 8)
    # --- engineering
    H = tube_hull([(-280, 0, 0, 44, 44, 44, 2.6), (-262, 0, 0, 56, 56, 56, 2.6), (-190, 0, 0, 60, 60, 60, 2.6), (-128, 0, 0, 56, 56, 56, 2.6), (-114, 0, 0, 42, 42, 42, 2.6)])
    drum_(M, H, -280, -114, 5, 12, lambda j, i: sheet(16, win=dict(row=10, lit=.4) if (i * 3 + j) % 5 == 0 else None, patches=1 + (i * j) % 2, vent=.35, words=[("KEEP CLEAR", 0, 0, 4.2)] if (i * 3 + j) % 7 == 3 else ()), ("enamel", "blue", "enamel", "rust_", "enamel", "enamel", "blue2_"), 1200)
    for f, r in ((-147, 58.5), (-213, 60), (-246, 58.5)):
        collar(M, f, r, 3.6, 3)
    for i in range(16):                                                       # machinery on its back: vents, tanks, stacks
        a, f = 22.5 * i + 11, -230 + 62 * (i % 3) / 2
        if i % 4 == 2:
            continue
        p, ax = on_drum(60.5, a, f), g3(*on_drum(1, a, 0)) / K
        turnpart(M, [(5.5, 0), (5.5, 4), (4.2, 5), (4.2, 9), (5, 9.6), (5, 11), (3.4, 11), (3.2, 7), (0, 7)], p, ax, ("steel", "enamel", "red_")[i % 3], 14, caps=(False, False))
    # --- reactor tail
    cage(M, (0, -400, 0), (0, -280, 0), 24, 24, 7, "steel", 1.0)
    turnpart(M, [(20, -404), (54, -408), (58, -411), (58, -416), (54, -419), (14, -424)], (0, 0, 0), MUZZLE, "gun", 40, caps=(False, False))
    for i in range(10):                                                       # shield tiles
        a = 36 * i
        F_ = Flat((g3(*on_drum(38, a, -407.4)), g3(*on_drum(1, a + 90, 0)) / K, g3(*on_drum(1, a, 0)) / K, MUZZLE))
        plate(M, F_, (-15 * K, 14 * K), (-7 * K, 7 * K), 0, 1.0 * K, "yellow_" if i % 5 == 0 else "enamel", RT, U0=lambda b: (-7 + 4 * (1 - b)) * K, U1=lambda b: (7 - 4 * (1 - b)) * K, bev=.3 * K, step=9 * K, lip=.6 * K, art=sheet(9, dirt=2), seed=1700 + i)
    G = Globe(g3(0, -446, 0), 25 * K)
    solid(M, G, -88, 88, 14, "blue", RT, 32, (-180, 180))
    for f in (-436, -446, -456):
        turnpart(M, [(23, f - 1.6), (26.6 if f == -446 else 25, f - 1.2), (26.6 if f == -446 else 25, f + 1.2), (23, f + 1.6)], (0, 0, 0), MUZZLE, "strip" if f == -446 else "steel", 36, caps=(False, False))
    for i in range(3):                                                        # thrusters that keep it in orbit
        p = on_drum(22, 120 * i + 60, -466)
        run(M, [on_drum(6, 120 * i + 60, -455), p], 3, "steel", 8)
        turnpart(M, [(5, 6), (6, 0), (5, -4), (9, -14), (13, -30), (12.2, -30), (8, -14), (3, -5), (0, -4)], p, MUZZLE, "gun", 22, caps=(False, False))
        turnpart(M, [(7, -13), (0, -9)], p, MUZZLE, "strip", 16, caps=(False, False), wear=False)


# --------------------------------------------- fins, wings, masts, small craft ---
def fin(M, S, a):
    """Radiator: eight panels on two booms, still hot near the root."""
    out, side = g3(*on_drum(1, a, 0)) / K, g3(*on_drum(1, a + 90, 0)) / K

    def art(hot):
        def f(d):
            d.m["tone"] = np.full_like(d.x, d.rng.uniform(.3, .75))
            q = np.abs((d.x / (2.6 * K)) % 1 - .5) * 2.6 * K
            d.h += (.0012 * np.clip(1 - q / (.8 * K), 0, 1)).astype(np.float32)
            d.groove(np.abs(np.abs(d.y) - d.t * .25), .0010, .0006, .5)
            if hot:
                d.m["glow"] = (np.clip(hot - (d.y / d.t + .5) * .5, 0, 1) * np.clip(1 - q / (.9 * K), 0, 1) * .55).astype(np.float32)
            d.runs([(d.rng.uniform(-.5, .5) * d.w, d.t * .4) for _ in range(5)], (8 * K, 26 * K), 1.2 * K, .6)
            if d.rng.uniform() < .4:
                patch(d, d.rng.uniform(-.2, .2) * d.w / K, d.rng.uniform(-.25, .25) * d.t / K, 11, 9, d.rng.uniform(-5, 5), .1, False, 0, False)
        return f
    for s in (-1, 1):
        run(M, [tuple(np.array(on_drum(58, a, -170)) + np.array((0, s * 41, 0))), tuple(np.array(on_drum(196, a, -170)) + np.array((0, s * 41, 0)))], 2.0, "steel", 8)
    run(M, [on_drum(58, a, -170), on_drum(200, a, -170)], 2.6, "enamel", 10)
    for j in range(4):
        for s in (-1, 1):
            if (a, j, s) == (225, 3, 1):
                continue                                                      # one panel was never replaced
            c = np.array(on_drum(82 + 31.5 * j, a, -170)) + np.array((0, s * 21, 0))
            for q in (-1, 1):
                F_ = Flat((g3(*c) + side * q * .5 * K, MUZZLE * q, out, side * q))
                plate(M, F_, (-14.6 * K, 14.6 * K), (-18 * K, 18 * K), 0, .7 * K, "white_" if (j + (s > 0)) % 3 else "enamel", RT, bev=.25 * K, step=18 * K, lip=.8 * K, art=art((.75, .35, .12, 0)[j]), seed=2100 + int(a) + j * 4 + (s > 0) * 2 + (q > 0))
        run(M, [tuple(np.array(on_drum(66.5 + 31.5 * j, a, -170)) + np.array((0, s * 42, 0))) for s in (-1, 1)], 1.1, "steel", 6)
    bead(M, on_drum(203, a, -170), 1.6, "red")


def wing(M, S, s):
    """Solar wing: boom, four blankets, no two the same age."""
    f = -335
    cage(M, (s * 14, f, 0), (s * 372, f, 0), 12, 12, 16, "steel", .8)
    run(M, [(s * 12, f, 0), (s * 372, f, 0)], 2.8, "enamel", 10)
    turnpart(M, [(15, -8), (17, -6), (17, 6), (15, 8)], (s * 34, f, 0), X_, "yellow_", 24, caps=(False, False))
    tilt = rad(24)
    up, nrm = Z_ * math.cos(tilt) - MUZZLE * math.sin(tilt), MUZZLE * math.cos(tilt) + Z_ * math.sin(tilt)

    def cells(age, dead):
        def fn(d):
            d.m["tone"] = np.full_like(d.x, age)
            cw, ch = d.w / 8, d.t / 16
            ix, iy = np.floor(d.x / cw), np.floor(d.y / ch)
            n = np.modf(np.abs(np.sin(ix * 12.99 + iy * 78.2 + age * 50) * 43758.5))[0]
            d.m["tone"] = (age + .5 * (n - .5)).astype(np.float32)
            gx, gy = np.abs(d.x / cw - np.round(d.x / cw)) * cw, np.abs(d.y / ch - np.round(d.y / ch)) * ch
            d.paint("trim", np.minimum(gx, gy) - .30 * K, .8, .0006)
            d.groove(np.minimum(gx, gy), .0010, .0006, .3)
            for k in (-.25, .25):
                d.paint("trim", np.abs(np.abs(d.y - iy * ch - ch * .5) - ch * .22) - .12 * K, .35, .0005)
            q = np.where(n < dead, np.maximum(np.abs(d.x - (ix + .5) * cw) - cw * .44, np.abs(d.y - (iy + .5) * ch) - ch * .44), 1.0)
            d.paint("cut", q, .95)
            d.sink(q, .0012)
        return fn
    k = 0
    for i, x in enumerate((96, 186, 276, 346)):
        w = 80 if i < 3 else 46
        for v in (-1, 1):
            k += 1
            if (s, i, v) == (1, 3, -1):                                       # torn off years ago: only the mast is left
                run(M, [tuple(np.array((s * x, f, 0))), tuple(np.array((s * x, f + math.sin(tilt) * 40 * v, v * 74)))], 1.0, "steel", 6)
                continue
            L = 168 if (s, i, v) != (-1, 2, 1) else 112                         # one stuck half open
            for h in range(2):
                c = g3(s * x, f, 0) + up * v * (14 + L * (h + .5) / 2) * K + nrm * .4 * K
                for q in (1, -1):
                    F_ = Flat((c + nrm * q * .35 * K, X_ * q, up, nrm * q))
                    age = (.25, .8, .5, .95, .1, .6)[(k * 5 + h * (k % 3 == 0)) % 6]
                    plate(M, F_, ((-L / 4 + .8) * K, (L / 4 - .8) * K), (-(w / 2) * K, w / 2 * K), 0, .5 * K, ("cell_" if (k + h) % 5 else "cell2_") if q > 0 else "white_", RT, bev=.2 * K, step=30 * K, lip=.7 * K, art=cells(age, .05 if k % 3 else .13) if q > 0 else (lambda d: (d.m.__setitem__("tone", np.full_like(d.x, .4)), [d.raise_(np.abs(d.y - t * d.t) - .8 * K, .0010) for t in (-.4, -.2, 0, .2, .4)], [d.raise_(np.abs(d.x - t * d.w) - .5 * K, .0010) for t in (-.3, 0, .3)])), seed=2600 + k * 8 + h * 2 + (q > 0) + (s > 0) * 100)
            o = g3(s * x, f, 0)
            for t in (0, .5, 1):
                e = o + up * v * (14 + L * t) * K
                box(M, (e, X_, up, nrm), ((w + 3) * K, 1.8 * K, 2.0 * K), S.mat("steel"), RT, .3 * K, 1)
            p = [o + up * v * t * K - nrm * 1.6 * K for t in (2, 14 + L)]
            run(M, [(q[0] / K, -q[1] / K, q[2] / K) for q in p], 1.2, "steel", 6)
    bead(M, (s * 378, f, 0), 1.8, "red" if s < 0 else "green")


def masts(M, S):
    # main mast on old town: tapering lattice, dishes, whips
    for z0, z1, w0, n in ((62, 118, 11, 5), (118, 168, 7, 5), (168, 206, 4, 4)):
        cage(M, (0, 402, z0), (0, 402, z1), w0, w0, n, "red_" if z0 == 118 else "steel", .55)
    run(M, [(0, 402, 206), (0, 402, 244)], .7, "steel", 6)
    bead(M, (0, 402, 245), 1.6, "red")
    for z, q, r in ((112, 1, 11), (146, -1, 8), (160, 1, 6), (186, -1, 5)):
        d_ = unit(at(q * .8, .5, .25))
        c = (q * (7 + r * .4), 404, z)
        run(M, [(0, 402, z), c], .8, "steel", 6)
        turnpart(M, [(0, 0), (r * .5, r * .08), (r * .85, r * .26), (r, r * .40), (r * .97, r * .43), (r * .82, r * .31), (r * .48, r * .13), (0, r * .05)], c, d_, "white_", 24, caps=(False, False))
        run(M, [c, tuple(np.array(c) + np.array((d_[0], -d_[1], d_[2])) * r * .75)], .4, "steel", 5)
    for i in range(6):
        run(M, [(0, 402, 96 + 18 * i), ((-1) ** i * 15, 402, 99 + 18 * i)], .35, "steel", 4)
    # the big ear: a 74 m dish on its own yoke under engineering
    c, ax = np.array((0, -30, -118.0)), unit(at(-.30, .72, -.62))
    cage(M, (0, -30, -20), (0, -30, -102), 14, 14, 6, "steel", .9)
    turnpart(M, [(9, -4), (9, 4), (6, 7), (0, 7)], (0, -30, -106), Z_, "yellow_", 20)
    R = 37
    prof = [(0, 8), (R * .3, 10), (R * .6, 16), (R * .85, 25), (R, 32), (R * .995, 33), (R * .84, 26.4), (R * .6, 17.6), (R * .3, 11.6), (0, 9.6)]
    turnpart(M, prof, tuple(c), ax, "white_", 48, "dish", caps=(False, False))
    A_ = unit(np.cross(ax, Z_))
    B_ = np.cross(ax, A_)
    r3 = lambda v: np.array((v[0], -v[1], v[2]))
    for i in range(16):                                                       # ribs on the back, feed legs in front
        t = i * math.pi / 8
        e = r3(A_ * math.cos(t) + B_ * math.sin(t))
        run(M, [tuple(c + r3(ax) * (z - 1.4) + e * r) for r, z in ((6, 7), (R * .6, 15.4), (R * .98, 31))], .7, "steel", 5, 0, "dish")
        if i % 4 == 0:
            run(M, [tuple(c + r3(ax) * 27 + e * R * .87), tuple(c + r3(ax) * 58 + e * 2)], .6, "steel", 5, 0, "dish")
    turnpart(M, [(3.4, 54), (4.2, 58), (3, 63), (0, 63)], tuple(c), ax, "red_", 14, "dish", caps=(False, False))
    turnpart(M, [(0, -2), (7, -1), (8, 7), (5, 11)], tuple(c), ax, "steel", 16, "dish", caps=(False, False))
    # whips and sensor booms
    for a, f, L in ((180, 372, 70), (118, 442, 55), (243, 344, 60), (12, -250, 60), (192, -262, 75)):
        run(M, [on_drum(58, a, f), on_drum(58 + L, a, f + 12)], .55, "steel", 5)
        bead(M, on_drum(58 + L, a, f + 12), 1.2, "amber")


def tender(M, p, L, yaw=0, pitch=0, mat="enamel", hot=True):
    """Small working craft: a cabin, a belly full of cargo, two engines."""
    q = place(p, yaw, pitch)
    P = lambda *v: tuple(q(*v))
    B = lambda x, f, z, w, l, h, m: box(M, (g3(*P(x * L, f * L, z * L)), q.X, q.F, q.Z), (w * L * K, l * L * K, h * L * K), STYLE.mat(m), RT, .02 * L * K, 1)
    B(0, .32, .02, .26, .30, .22, mat)
    B(0, .49, .04, .20, .06, .10, "strip")
    B(0, -.05, 0, .30, .46, .26, "blue")
    B(0, -.38, 0, .34, .20, .20, mat)
    for s in (-1, 1):
        B(s * .30, -.20, 0, .32, .16, .03, mat)
        turnpart(M, [(.07 * L, .20 * L), (.08 * L, 0), (.06 * L, -.10 * L), (0, -.06 * L)], P(s * .24 * L, -.38 * L, 0), q.F, "gun", 10, caps=(False, False))
        if hot:
            turnpart(M, [(.055 * L, -.11 * L), (0, -.10 * L)], P(s * .24 * L, -.38 * L, 0), q.F, "blueglow", 10, caps=(False, False), wear=False)
        bead(M, P(s * .46 * L, -.20 * L, .02 * L), .022 * L + .3, "red" if s < 0 else "green")


def traffic(M, S):
    e = on_drum(128, 45, 566)
    tender(M, (e[0], e[1] + 34, e[2]), 44, 180, 0, "enamel", False)
    e = on_drum(128, 225, 566)
    tender(M, (e[0], e[1] + 28, e[2]), 34, 180, 0, "yellow_", False)
    tender(M, (34, 690, 30), 30, 172, 4, "red_")
    tender(M, (-150, 610, -30), 24, 140, -6, "enamel")
    tender(M, (118, 300, 96), 18, -60, 0, "yellow_")


def build_cradle_station():
    paints = {**CRADLE_PAINT, "white_": ((.62, .60, .56), (.50, .49, .45)), "olive_": ((.150, .160, .095), (.105, .115, .066)), "cell_": ((.012, .030, .095), (.006, .014, .050)), "cell2_": ((.030, .020, .062), (.016, .010, .036)), "rust_": ((.300, .130, .060), (.200, .085, .040)), "blue2_": ((.180, .240, .235), (.125, .170, .168)),
              "leaf_": ((.050, .150, .030), (.025, .090, .015)), "spare_": ((.3, .3, .3), (.2, .2, .2))}
    lamps_ = {"strip": (1.0, .60, .22), "amber": (1.0, .46, .06), "grow": (1.0, .72, .80), "blueglow": (.30, .60, 1.0)}
    c = (0, -30, -106)
    return build_place("The Cradle", 330.0, {"cradle_ring": ring, "cradle_spine": spine, "cradle_wings": lambda M, S: ([fin(M, S, a) for a in (45, 135, 225, 315)], [wing(M, S, s) for s in (-1, 1)], masts(M, S), traffic(M, S))},
                       [(RT, None, (0, 0, 0), (0, 200, 0)), (RG, RT, (0, RF, 0), (0, RF + 60, 0)), ("dish", RT, c, (c[0], c[1] + 40, c[2]))], glass=((.55, .80, .75), .14), res=1300, paints=paints, lamps_=lamps_, **{**CRADLE, "wear": .004, "grime": .70, "dust": 0.0, "dusty": 0.0})


if __name__ == "__main__":
    finish(build_cradle_station(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
