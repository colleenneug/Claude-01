# ============================================================================
#  ALIEN - what the Cybers grow over walls, machines and caves: armoured
#  strands, gripping ribs, webbed skin, glowing veins and dark crystal.
#  Places are given in real metres, like in yard.py.
# ============================================================================
VIOLET, MAGENTA_ = (.36, .055, 1.0), (1.0, .045, .52)
ALIEN_SKIN = dict(shell=((.017, .021, .040), (.052, .062, .104)), deep=((.0085, .0088, .0140), (.026, .028, .042)), steel=((.078, .080, .104), (.185, .190, .235)), bronze=((.105, .055, .140), (.230, .130, .300)),
                  shine=(.38, .38, .50), oil=(.060, .020, .120), burnt=(.030, .012, .040), dust=(.090, .086, .082), dusty=.15, cable=((.0075, .0072, .0095), (.021, .021, .028), (.074, .072, .090)), glow=VIOLET, core=(.80, .56, 1.0))


def gemstone(dark, pale, rim, vein, light=.3, scale=1.0):
    """Clear dark crystal: each stone shades from deep to pale, bright cut edges, a few flaws that hold light."""
    def fn(N):
        n1, n2 = N.noise(5 * scale, 2, .5), N.noise(60 * scale, 4, .6)
        edge = N.mul(N.attr("wear"), N.step(.30, .50, n2))
        flaw = N.mul(N.step(.012, .002, N.math("ABSOLUTE", N.sub(N.noise(4.2 * scale, 3, .5, dist=1.4), .5))), N.step(.50, .60, N.noise(6 * scale, 2)))
        deep = N.step(.62, .30, n1)
        col = N.mix(N.mul(edge, .85), N.mix(deep, pale, dark), rim)
        glow = N.math("ADD", N.mul(flaw, light * 2.0), N.math("ADD", N.mul(N.inv(deep), light * .22), N.mul(edge, light * .16)), clamp=True)
        return dict(color=col, metal=0.0, rough=N.add(.06, N.mul(n2, .10)), height=N.mul(N.noise(26 * scale, 2), .0005), emit=N.mix(glow, (0, 0, 0), vein), power=5.0, round=.0008)
    return fn


def alien_mats(c):
    """c: colours that differ from the usual violet growth; also fire=(low, mid, hot), gem=(dark, pale, rim, light 0..1), scale, gemscale."""
    c = dict(c)
    fire = c.pop("fire", ((.020, .002, .060), VIOLET, (.78, .55, 1.0)))
    gem = c.pop("gem", ((.012, .008, .026), (.060, .032, .115), (.180, .110, .270), .55))
    scale, gemscale = c.pop("scale", 1.0), c.pop("gemscale", 1.0)
    G = {**ALIEN_SKIN, **c}
    m = {k: v for k, v in cyber_materials(**G).items() if not k.endswith("_f") and k not in ("cable", "glove", "boot")}
    ren = {"steel": "xsteel", "hose": "xhose", "light": "vein"}
    out = {ren.get(k, k): v for k, v in m.items()}
    out["plasma"] = plasma_glow("Plasma", *fire, scale, .42)
    out["crystal"] = material("DarkCrystal", gemstone(*gem[:3], G["glow"], gem[3], gemscale), "hard")
    lo = tuple(q * .012 for q in G["glow"])
    def pool(N):                                                              # painted light without a shine on it
        s1 = N.sheet(1)
        return dict(color=(.010, .006, .010), rough=.75, emit=N.mix(s1[1], N.mix(s1[3], lo, G["glow"]), G["core"]), power=5.0, round=0)
    out["pool"] = material("Pool", pool, "hard")
    return out


def core_of(M, s, mat="deep", off=-.010, seg=20, n=None, bone=RT, ends=(True, True)):
    solid(M, s, 0.0, 1.0, n or max(10, int(s.L / .12)), mat, bone, seg, off=off * K, ends=ends)


def armour(M, s, seg=.30, bone=RT, mats=("shell", "deep"), span=82, th=.022, off=.006, lift=.045, ridge=.05, t=(0, 1), songs=.6, lit=.5, seed=1, light="vein", thorns=0, step=.10):
    """Overlapping scales down a strand, each lifting toward the next, light leaking from under some of them."""
    g = np.random.default_rng(seed)
    n = max(2, int(round(s.L * (t[1] - t[0]) / seg)))
    q = (t[1] - t[0]) / n
    for i in range(n):
        a, b = t[0] + q * i, min(t[0] + q * (i + 1.30), 1.0)
        r = s.r((a + b) / 2)
        k = min(1.0, r / .16)
        w = span * (1 - .10 * (i % 2))
        song_ = [dict(pts=[(-.52, -.70), (-.34, 0), (-.56, .62)], lines=4, gap=.0060, notes=6, lit=2, fan=.7), dict(pts=[(.52, -.70), (.34, 0), (.56, .62)], lines=4, gap=.0060, notes=6, lit=1, fan=.7)] if g.uniform() < songs and r > .10 else []
        crk = [((g.uniform(-.4, .4), g.uniform(-.4, .4)), g.uniform(0, 360), g.uniform(.06, .13), .0022, 7)] if g.uniform() < lit * .5 and r > .10 else []
        li = [[(0, -.62), (0, .50)]] if g.uniform() < lit * .5 else []
        gr = [[(-.86, .55), (0, .35), (.86, .55)], [(-.86, .72), (0, .54), (.86, .72)]] if i % 2 else [[(-.70, -.4), (-.60, .5)], [(.70, -.4), (.60, .5)]]
        plate(M, s, (a, b), (-w, w), off * K, th * k * K, mats[i % len(mats)], bone, bev=.0045 * max(.5, k), step=step * K * max(.5, k), lip=.010 * k, eb=(.5,), seed=seed * 50 + i,
              T0=[(0, a + q * .30), (.5, a), (1, a + q * .30)], T1=[(0, b - q * .42), (.25, b - q * .16), (.5, b), (.75, b - q * .16), (1, b - q * .42)],
              h=lambda y, x, k=k: (lift * y ** 1.6 + ridge * max(0.0, 1 - abs(2 * x - 1) / .45) * (.4 + .6 * y)) * k * K, art=art_shell(.0080 * k, .0032, .018 if k > .8 else 0, songs=song_, cracks=crk, lit=li, grooves=gr if k > .5 else ()))
        if light and g.uniform() < .75:                                       # the glow between two scales
            e = min(.995, b - q * .30)
            seam(M, s, [(e, u) for u in np.linspace(-w * .92, w * .92, 7)], .004 * K, .011 * k * K, light, bone, n=14)
        if thorns and i % thorns == 0 and i < n - 1:
            c, nn, ax = s.P(b - q * .15, 0), s.N(b - q * .15, 0), s.axis(b - q * .15)
            H = r * 1.5 * K
            horn(M, [(0, tuple(c - nn * .02 * K), .10 * H, .26 * H, .30 * H), (.5, tuple(c + nn * .42 * H + ax * .22 * H), .07 * H, .17 * H, .20 * H), (1, tuple(c + nn * .80 * H + ax * .85 * H), .006 * H, .014 * H, .014 * H)], "xsteel", bone, 8, 7)


def grip(M, s, ts, reach, land, mat="shell", bone=RT, fat=.34, u=62, high=.45, seg=10, seed=3, curl=0.0):
    """Ribs that spring from both sides of a strand and claw into what it grows on. land(x, f, z) -> the surface under a real place, or None."""
    g = np.random.default_rng(seed)
    for t in ts:
        r = s.r(t)
        ax = s.axis(t)
        for side in (-1, 1):
            p, n = s.P(t, side * u), s.N(t, side * u)
            c = s.C(t, 0)
            lat = unit(p - c - s.frame(t)[2] * float((p - c) @ s.frame(t)[2]))
            f = s.frame(t)[2]
            L = reach * g.uniform(.8, 1.2) * r * K
            e = p + lat * L + ax * L * (g.uniform(-.15, .35) + curl)
            e = land(e[0] / K, -e[1] / K, e[2] / K)
            if e is None:                                                     # nothing there to hold on to
                continue
            e = g3(*e)
            m1 = p + lat * L * .30 + f * L * high * .55 + ax * L * .06
            m2 = p + lat * L * .74 + f * L * high * .42 + ax * L * .18
            w = r * fat * K
            horn(M, [(0, tuple(p - lat * r * .4 * K), w * .42, w * .62, w * .62), (.32, tuple(m1), w * .36, w * .56, w * .56), (.70, tuple(m2), w * .26, w * .42, w * .42), (1, tuple(e - f * .01 * K), w * .05, w * .08, w * .08)], mat, bone, seg, 11, front=tuple(f))


def webbing(M, strands, x0, x1, z0, z1, nx, nz, f0=0.0, mat="deep", spread=1.5, thick=.80, seed=5, bone=RT, holes=.16):
    """Skin stretched between strands that crawl over a wall. Returns the height function for things that sit on it."""
    pts = np.array([[s.C(t, 0)[0] / K, s.C(t, 0)[2] / K, s.r(t)] for s in strands for t in np.linspace(0, 1, 40)])

    def height(x, z):
        d = np.hypot(np.asarray(x, float)[..., None] - pts[:, 0], np.asarray(z, float)[..., None] - pts[:, 1])
        r = pts[:, 2]
        h = (r * thick * np.exp(-(d / (r * spread + .05)) ** 2)).max(-1)
        web = np.exp(-(d / (r * spread * 2.4 + .10)) ** 2).max(-1)
        q = np.stack([np.asarray(x, float) * 5, np.asarray(z, float) * 5, np.zeros_like(np.asarray(x, float))], -1).reshape(-1, 3)
        n1 = fbm(q, 4, seed).reshape(np.shape(x))
        vein_ = 1 - np.abs(fbm(q * 1.3 + 9, 3, seed + 1).reshape(np.shape(x))) * 3
        return h * (1 + .22 * n1) + web * (.030 + .055 * np.clip(vein_, 0, 1)) - .030 - holes * .10 * (1 - web) * (1 + n1)
    X, Z = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1))
    H = height(X, Z)
    use = {}
    V, F, uv = [], [], []

    def vert(j, i):
        if (j, i) not in use:
            use[(j, i)] = len(V)
            V.append(g3(X[j, i], f0 + max(-.03, H[j, i]), Z[j, i]))
        return use[(j, i)]
    for j in range(nz):
        for i in range(nx):
            if max(H[j, i], H[j, i + 1], H[j + 1, i], H[j + 1, i + 1]) > 0:
                q = [vert(j, i), vert(j, i + 1), vert(j + 1, i + 1), vert(j + 1, i)]
                F.append(q)
                uv.append([(V[k][0], V[k][2]) for k in q])
    M.add(V, F, uv, mat, bone)
    return lambda x, z: f0 + max(0.0, float(height(np.array([x]), np.array([z]))[0]))


def vein_tree(M, p, ang, L, r, front, seed=1, mat="vein", bone=RT, inside=None, forks=2, wild=24, step=.08, seg=5, bark="deep"):
    """Glowing vein that wanders and forks over a surface. p = (a, b) on the surface, front(a, b) -> real place."""
    g = np.random.default_rng(seed)
    todo = [(p, ang, L, r, forks)]
    while todo:
        (a, b), w, l, rr, k = todo.pop()
        P = [(a, b)]
        n = max(3, int(l / step))
        for i in range(n):
            w += g.normal(0, wild)
            a, b = a + step * math.cos(rad(w)), b + step * math.sin(rad(w))
            if inside and not inside(a, b):
                break
            P.append((a, b))
            if k > 0 and i > 1 and g.uniform() < 2.4 * k / n:
                todo.append(((a, b), w + float(g.choice([-1, 1])) * g.uniform(28, 62), l * g.uniform(.35, .65), rr * .70, k - 1))
        if len(P) > 3:
            pts = [tuple(g3(*front(*q))) for q in P]
            m = max(6, int(len(P) * 1.35))
            tube(M, pts, lambda t, rr=rr: rr * K * (1.0 - .82 * t), mat, bone, seg, m)
            if bark and rr == r:                                                          # dark flesh on both sides of the light
                for s in (-1, 1):
                    d = np.gradient(np.array(P), axis=0)
                    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
                    Q = [(q[0] - s * e[1] * rr * 1.5, q[1] + s * e[0] * rr * 1.5) for q, e in zip(P, d)]
                    tube(M, [tuple(g3(*front(*q))) for q in Q], lambda t, rr=rr: rr * 1.25 * K * (1.0 - .80 * t), bark, bone, 4, m)


def cluster(M, p, n, count=5, size=.4, seed=1, mat="crystal", bone=RT, spread=.75, lean=(0, 0, .3)):
    """Crystals bursting out of a surface. p: real place, n: (x, f, z) direction."""
    g = np.random.default_rng(seed)
    n = unit(vec(n[0], -n[1], n[2]))
    a = unit(np.cross(n, vec(.3, .2, 1)))
    b = np.cross(n, a)
    c = g3(*p)
    for i in range(count):
        d = n + a * g.uniform(-spread, spread) + b * g.uniform(-spread, spread) + vec(lean[0], -lean[1], lean[2])
        if i == 0:
            d = n + vec(lean[0], -lean[1], lean[2]) * .6
        L = size * K * (1.0 if i == 0 else g.uniform(.35, .75))
        shard(M, c + (a * g.uniform(-.16, .16) + b * g.uniform(-.16, .16)) * size * K * (i > 0), d, L, L * g.uniform(.12, .19), int(g.integers(1e6)), mat, bone)


def hoses(M, pts, k, r, seed=1, wander=.06, mat="xhose", bone=RT, light=.0, wrap=1.2):
    """Bundle of ribbed cables that twist round one another along a path of real places."""
    g = np.random.default_rng(seed)
    P = np.array(pts, float)
    m = max(len(P) * 3, 10)
    kk = [i / (len(P) - 1) for i in range(len(P))]
    C = np.array([hermite(kk, [list(p) for p in P], i / (m - 1)) for i in range(m)])
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    A = np.cross(T, (.31, .22, .92))
    A /= np.linalg.norm(A, axis=1)[:, None]
    B = np.cross(T, A)
    for i in range(k):
        a0, rr = 2 * math.pi * i / k, r * g.uniform(.65, 1.15)
        w = wander * g.uniform(.6, 1.2)
        Q = [tuple(g3(*(C[j] + (A[j] * math.cos(a0 + wrap * 6.283 * j / m) + B[j] * math.sin(a0 + wrap * 6.283 * j / m)) * w * (.55 + .45 * math.sin(j * .9 + i))))) for j in range(m)]
        cable(M, Q, lambda f, rr=rr: rr * K * (1 - .25 * f), mat, bone, 7, .0130, 1.2, light=light if i % 3 == 0 else 0.0, gap=.034)
