# ============================================================================
#  STONE - cliffs, caves and quarries: beds of rock that break into blocks,
#  hanging stone, fallen boulders. Places are given in real metres.
# ============================================================================
def beds_between(z0, z1, thick, seed=1, vary=.72):
    """Heights where one bed of rock ends and the next begins."""
    g = np.random.default_rng(seed)
    z = [z0]
    while z[-1] < z1:
        z.append(z[-1] + thick * (1 - vary + vary * 2.6 * g.uniform(0, 1) ** 1.5))
    z[-1] = z1
    if z[-1] - z[-2] < thick * .35:
        z.pop(-2)
    return z


def strata(M, place, length, zs, mat="rock", out=lambda a, z: 0.0, depth=1.0, block=(.5, 2.2), step=.20, rough=.05, swing=.16, warp=lambda a: 0.0, missing=.05, seed=1, bone=RT, round_=.22, cell=.42, hole=None, ends=True, back=False):
    """A wall of bedded rock. place(a, o, z): a along the wall, o outward -> real (x, f, z).
    zs: bed limits; out(a, z): how far the wall stands out there; block: length of the blocks a bed breaks into;
    step: how unevenly they stand; missing: share of blocks that fell out; warp(a): folds of the beds; hole(a, z) True: leave out; back: close it behind too."""
    g = np.random.default_rng(seed)
    for k, (z0, z1) in enumerate(zip(zs, zs[1:])):
        h = z1 - z0
        base = g.normal(0, step * .8)
        a, blocks = 0.0, []
        while a < length:
            w = min(g.uniform(*block) * (.6 + .8 * min(1.5, h / .5)), length - a)
            if length - a - w < block[0] * .5:
                w = length - a
            o = base + g.normal(0, step * .55) - (g.uniform(.25, .7) if g.uniform() < missing else 0)
            blocks.append((a, a + w, o, g.uniform(-.11, .11), g.uniform(-.10, .10), g.uniform(0, 1, 4)))
            a += w
        cols = []                                                             # columns, doubled where two blocks meet
        for a0, a1, o, t, tz, ch in blocks:
            n = max(1, int(round((a1 - a0) / cell)))
            e = min(.05, (a1 - a0) * .12)
            for q in [a0 + .004, a0 + e] + [a0 + e + (a1 - a0 - 2 * e) * i / n for i in range(1, n)] + [a1 - e, a1 - .004]:
                edge = min(q - a0, a1 - q)
                k0, k1 = (.12 + .55 * ch[0]) * h, (.12 + .55 * ch[1]) * h     # corners that split off
                chip = max(0, 1 - (q - a0) / k0) * k0 * .8 * (ch[2] > .45) + max(0, 1 - (a1 - q) / k1) * k1 * .8 * (ch[3] > .45)
                cols.append((q, o + t * (q - (a0 + a1) / 2) - chip - .045 * (1 - min(1, edge / max(e, 1e-6))), tz * (q - (a0 + a1) / 2), edge < e * .5))
        nr = max(1, int(round(h / cell)))
        c = min(round_ * h, .035)
        rows = [(0, 0.0), (1, 0.0), (2, 0.0)] + [(3, c + (h - 2 * c) * i / nr) for i in range(nr + 1)] + [(2, h), (1, h), (0, h)]
        V, wear = [], []
        for kind, dz in rows:
            for a, o, tz, joint in cols:
                z = z0 + dz
                s = out(a, z0 + h / 2) + (out(a, z) - out(a, z0 + h / 2)) * .75 + o + .4 * swing * h * math.sin(math.pi * min(1, max(0, dz / h))) * .5
                q = (min(s - .02, s * 0 - depth) if kind == 0 else max(s - depth * .45, min(s, -depth) + .02) if kind == 1 else s - c * .8 if kind == 2 else s)
                V.append((a, q, z + warp(a) + float(np.clip(tz, -.3 * h, .3 * h)) * (kind > 1)))
                wear.append(1.0 if kind == 2 or (kind == 3 and (dz <= c * 1.01 or dz >= h - c * 1.01)) else .6 if joint and kind == 3 else 0.0)
        V = np.array(V)
        P = np.array([place(*v) for v in V], float)
        big, fine = fbm(P * .55 + seed, 3, seed), fbm(P * 2.6 + 7, 4, seed + 3)
        amp = np.array([0, .4, 1, *([1] * (nr + 1)), 1, .4, 0])[np.repeat(np.arange(len(rows)), len(cols))]
        split = np.abs(fbm(P * np.array((1.0, 1.0, 1.5)) + 19, 3, seed + 6))      # broken faces: flat with sudden steps
        V[:, 1] += amp * (big * rough * 2.8 + fine * rough + rough * 2.2 * (np.clip(split * 7, 0, 1) - .6))
        V[:, 2] += amp * fbm(P * 1.7 + 31, 3, seed + 9) * min(rough, h * .16)
        P = [g3(*place(*v)) for v in V]
        W = len(cols)
        F, uv = [], []
        run_ = [0.0]
        for i in range(1, len(rows)):
            run_.append(run_[-1] + float(np.linalg.norm(P[i * W + W // 2] - P[(i - 1) * W + W // 2])))
        for i in range(len(rows) - 1):
            for j in range(W - 1):
                if hole and hole((cols[j][0] + cols[j + 1][0]) / 2, z0 + h / 2):
                    continue
                F.append([i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j])
                uv.append([(cols[j][0] * K, run_[i]), (cols[j + 1][0] * K, run_[i]), (cols[j + 1][0] * K, run_[i + 1]), (cols[j][0] * K, run_[i + 1])])
        if back:
            R = len(rows) - 1
            for j in range(W - 1):
                if not (hole and hole((cols[j][0] + cols[j + 1][0]) / 2, z0 + h / 2)):
                    F.append([R * W + j, R * W + j + 1, j + 1, j])
                    uv.append([(cols[j][0] * K, run_[R]), (cols[j + 1][0] * K, run_[R]), (cols[j + 1][0] * K, run_[R] + h * K), (cols[j][0] * K, run_[R] + h * K)])
        if ends:
            for j in (0, W - 1):                                              # close both ends of the course
                R = len(rows)
                for i in range(R // 2):
                    q = [i * W + j, (i + 1) * W + j, (R - 2 - i) * W + j, (R - 1 - i) * W + j]
                    if len(set(q)) == 4 and i + 1 < R - 2 - i:
                        F.append(q[::-1] if j else q)
                        uv.append([(V[v][1] * K, V[v][2] * K) for v in F[-1]])
                    elif i + 1 == R - 2 - i:                                  # an odd number of rows leaves a corner in the middle
                        q = q[:3]
                        F.append(q[::-1] if j else q)
                        uv.append([(V[v][1] * K, V[v][2] * K) for v in F[-1]])
        M.add(P, F, uv, mat, bone, wear)


def plain_wall(xc=0.0, f=0.0, yaw=0.0):
    """place() for a straight wall whose left end is at (xc, f), facing the viewer when yaw is 0."""
    c, s = math.cos(rad(yaw)), math.sin(rad(yaw))
    return lambda a, o, z: (xc + a * c - o * s, f + a * s + o * c, z)


def bent_wall(cx, cf, r, a0, inside=True):
    """place() for a wall that curves round (cx, cf); a runs along the arc from angle a0 (0 = far side, positive to the right)."""
    s = -1 if inside else 1
    return lambda a, o, z: (cx + (r + s * o) * math.sin(rad(a0) + a / r), cf - (r + s * o) * math.cos(rad(a0) + a / r), z)


def dripstone(M, p, L, r, seed=1, up=False, mat="rock", bone=RT, lean=(0, 0), seg=10, rings=9, lump=.16):
    """Stalactite; up=True: stalagmite."""
    g = np.random.default_rng(seed)
    s = 1 if up else -1
    R = []
    ph = g.uniform(0, 6.28, 3)
    for i in range(rings):
        t = i / (rings - 1)
        rr = r * ((1 - t) ** (.75 if up else 1.25) * .92 + .06) * (1 + lump * math.sin(t * 17 + ph[0]) * (1 - t)) * (1.35 if t == 0 else 1)
        c = (p[0] + lean[0] * t * L + .05 * r * math.sin(t * 9 + ph[1]), p[1] + lean[1] * t * L + .05 * r * math.cos(t * 7 + ph[2]), p[2] + s * L * (t - .04))
        R.append([g3(c[0] + rr * math.cos(b) * (1 + .13 * math.sin(3 * b + ph[1] + t * 2)), c[1] + rr * math.sin(b) * (1 + .13 * math.cos(2 * b + ph[0] - t * 3)), c[2]) for b in [6.28318 * k / seg for k in range(seg)]])
    if not up:
        R = R[::-1]
    grid_tube(M, R, mat, bone, (True, True))


def boulder(M, p, s, seed=1, mat="rock", bone=RT, tall=.8, cuts=4):
    """Fallen block of the same rock: flat breaks, blunt corners."""
    g = np.random.default_rng(seed)
    brokenpiece(M, p, (s * g.uniform(.8, 1.3), s * g.uniform(.75, 1.15), s * tall * g.uniform(.75, 1.2)), mat, g, g.uniform(0, 360), g.uniform(-14, 14), g.uniform(-14, 14), bone, int(g.integers(14, 20)))


def talus(M, n, where, sizes, mat="rock", seed=1, bone=RT):
    """Loose stones, a few big, many small."""
    scatter(M, n, where, sizes, (mat,), seed, .7, bone=bone)


# ----------------------------------------------------------- mining equipment ---
def coupler(M, p, r=.024, mat="steel", bone=RT):
    cube(M, *p, r * 3.6, r * 3.6, r * 3.0, mat, .006, 1, bone=bone)


def scaffold(M, S, x0, x1, f0, f1, z0, lifts, bay=2.0, mat="rusty", planks=True, brace=True, rail=True, missing=(), r=.024, bone=RT, seed=1, foot=None):
    """Tube-and-coupler scaffold. lifts: heights of the working decks; foot(x, f): the ground under each leg."""
    g = np.random.default_rng(seed)
    n = max(1, int(round((x1 - x0) / bay)))
    xs = np.linspace(x0, x1, n + 1)
    top = lifts[-1] + (1.05 if rail else .10)
    for x in xs:
        for f in (f0, f1):
            z = foot(x, f) if foot else z0
            run(M, [(x, f, z), (x, f, top + g.uniform(.02, .22))], r, mat, 8, bone=bone)
            cube(M, x, f, z + .010, .17, .17, .020, "steel", .003, bone=bone)
            turnpart(M, [(.034, 0), (.034, .10), (.026, .12)], (x, f, z + .02), Z_, "steel", 8, bone)
    for k, z in enumerate(lifts):
        for f in (f0, f1):
            run(M, [(x0 - .18, f, z - .06), (x1 + .18, f, z - .06)], r, mat, 8, bone=bone)
            if rail:
                for h in (.52, 1.0):
                    if (k, f == f1) not in missing:
                        run(M, [(x0 - .12, f, z + h), (x1 + .12, f, z + h)], r * .92, mat, 7, bone=bone)
        for x in xs:
            run(M, [(x, f0 - .14, z - .03), (x, f1 + .14, z - .03)], r, mat, 8, bone=bone)
            for f in (f0, f1):
                coupler(M, (x, f, z - .045), r, bone=bone)
        if planks:
            m = max(2, int((f1 - f0) / .235))
            for i in range(n):
                for j in range(m):
                    if g.uniform() < .06:
                        continue
                    f = f0 + (j + .5) * (f1 - f0) / m
                    cube(M, (xs[i] + xs[i + 1]) / 2 + g.uniform(-.06, .06), f, z + .020 + .006 * (i % 2), xs[i + 1] - xs[i] + .22, (f1 - f0) / m - .012, .038, "wood", .005, yaw=g.uniform(-.5, .5), roll=g.uniform(-.4, .4), bone=bone)
            cube(M, (x0 + x1) / 2, f1 + .020, z + .11, x1 - x0 + .1, .024, .15, "wood", .005, bone=bone)
        if brace:
            zl = lifts[k - 1] if k else z0
            for i in range(n):
                if (i + k) % 2 == 0:
                    lo = (foot(xs[i], f1) if foot and not k else zl) + .15
                    run(M, [(xs[i], f1 + .05, lo), (xs[i + 1], f1 + .05, z - .12)], r * .92, mat, 7, bone=bone)


def bulb(M, p, mat="warm", bone=RT, r=.055):
    """Work lamp in a wire cage, hanging from its cable."""
    x, f, z = p
    turnpart(M, [(0, 0), (.030, 0), (.034, -.03), (.034, -.09), (.026, -.10)], p, Z_, "hose", 10, bone)
    turnpart(M, [(0, -.225), (.028, -.215), (r * .80, -.185), (r * .82, -.15), (.030, -.105), (0, -.10)], p, Z_, mat, 12, bone)
    for i in range(4):
        a = rad(90 * i + 45)
        run(M, [(x + .030 * math.cos(a), f + .030 * math.sin(a), z - .09), (x + r * 1.25 * math.cos(a), f + r * 1.25 * math.sin(a), z - .15), (x + r * 1.1 * math.cos(a), f + r * 1.1 * math.sin(a), z - .22), (x, f, z - .262)], .0045, "steel", 5, .02, bone)
    turnpart(M, [(.070, -.090), (.085, -.075), (.040, -.045), (.036, -.05)], p, Z_, "steel", 12, bone)


def light_string(M, pts, every=1, drop=.35, mat="warm", bone=RT, r=.011, seed=1):
    """Festoon cable sagging from hook to hook, a caged lamp at the middle of each span."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        P = sag(a, b, drop, 8, .02)
        run(M, P, r, "hose", 6, bone=bone)
        cube(M, *a, .05, .05, .05, "steel", .008, bone=bone)
        if i % every == 0:
            bulb(M, tuple(P[len(P) // 2]), mat, bone)


def tripod_lamp(M, S, p, aim, h=1.5, glow="white", bone=RT, heads=1, mat="yellow_"):
    """Site floodlight on a folding stand."""
    x, f, z = p
    a0 = math.atan2(aim[0], aim[1])
    run(M, [(x, f, z + .25), (x, f, z + h)], .020, "steel", 8, bone=bone)
    run(M, [(x, f, z + .60), (x, f, z + h * .72)], .027, "gun", 8, bone=bone)
    for i in range(3):
        a = a0 + rad(120 * i)
        run(M, [(x, f, z + .62), (x + .46 * math.sin(a), f + .46 * math.cos(a), z + .02)], .013, "steel", 7, bone=bone)
        run(M, [(x, f, z + .28), (x + .26 * math.sin(a), f + .26 * math.cos(a), z + .27)], .008, "steel", 5, bone=bone)
        turnpart(M, [(0, 0), (.022, 0), (.024, .03), (.016, .045)], (x + .46 * math.sin(a), f + .46 * math.cos(a), z), Z_, "hose", 8, bone)
    s = [0] if heads == 1 else [-.24, .24]
    if heads > 1:
        run(M, [(x - .32 * math.cos(a0), f + .32 * math.sin(a0), z + h), (x + .32 * math.cos(a0), f - .32 * math.sin(a0), z + h)], .016, "steel", 8, bone=bone)
    yaw = -math.degrees(a0)
    pt = -math.degrees(math.asin(aim[2] / math.sqrt(aim[0] ** 2 + aim[1] ** 2 + aim[2] ** 2)))
    for k in s:
        q = place((x + k * math.cos(a0), f - k * math.sin(a0), z + h + .14), yaw, pt, 0)
        box(M, (g3(*q(0, 0, 0)), q.X, q.F, q.Z), (.34 * K, .11 * K, .25 * K), mat, bone, .018 * K, 2)
        for i in range(6):
            box(M, (g3(*q(0, -.075, -.09 + .036 * i)), q.X, q.F, q.Z), (.28 * K, .05 * K, .008 * K), "gun", bone, .002 * K, 1)
        box(M, (g3(*q(0, .052, 0)), q.X, q.F, q.Z), (.29 * K, .012 * K, .20 * K), "gun", bone, .004 * K, 1)
        box(M, (g3(*q(0, .058, 0)), q.X, q.F, q.Z), (.262 * K, .010 * K, .172 * K), glow, bone, .003 * K, 1)
        for i in (-1, 0, 1):
            run(M, [q(i * .085, .062, -.10), q(i * .085, .072, 0), q(i * .085, .062, .10)], .004, "steel", 5, bone=bone)
        for i in (-1, 1):
            box(M, (g3(*q(i * .186, 0, -.05)), q.X, q.F, q.Z), (.010 * K, .040 * K, .20 * K), "steel", bone, .002 * K, 1)


def hardhat(M, p, yaw=0, mat="yellow_", tip=0, bone=RT, lamp=True):
    q = place(p, yaw, tip, 0)
    R = []
    for t, z in ((1.0, 0), (1.0, .010), (.86, .014), (.85, .05), (.76, .095), (.55, .130), (.28, .146), (.04, .150)):
        R.append([g3(*q(.135 * t * math.cos(a) * (1 + (.0 if t < .9 else 0)), .165 * t * math.sin(a) + (.045 if t > .9 and math.sin(a) > .3 else 0) * math.sin(a), z)) for a in np.linspace(0, 6.28318, 21)[:-1]])
    grid_tube(M, R, mat, bone, (True, True))
    for k in (-.035, 0, .035):
        run(M, [q(k, -.12, .075), q(k, -.06, .143), q(k, .06, .143), q(k, .12, .075)], .007, mat, 6, .03, bone)
    if lamp:
        turnpart(M, [(0, 0), (.026, 0), (.030, .03), (.026, .036)], q(0, .125, .085), unit(q.F * 1.0 + q.Z * .3), "gun", 12, bone)
        turnpart(M, [(.024, .034), (0, .040)], q(0, .125, .085), unit(q.F * 1.0 + q.Z * .3), "white", 12, bone, caps=(False, False))


def drift(M, pts, mat="snow", nu=10, seed=1, bone=RT, lip=.0, skirt=.06):
    """Wind-piled snow or sand. pts: rows from left to right, each a section [(x, f, z), ...] from the back of the pile to its foot."""
    R = [np.array(r, float) for r in pts]
    V, F, uv = [], [], []
    for i, r in enumerate(R):
        k = np.linspace(0, 1, len(r))
        for u in np.linspace(0, 1, nu + 1):
            V.append(hermite(list(k), [list(p) for p in r], u))
    V = np.array(V)
    V[:, 2] += .05 * fbm(V * 1.3 + seed, 3, seed) * np.tile(np.sin(np.linspace(0, 1, nu + 1) * math.pi) ** .5, len(R))
    P = [g3(*v) for v in V]
    W = nu + 1
    for i in range(len(R) - 1):
        for j in range(nu):
            q = [i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j]
            F.append(q)
            uv.append([(V[v][0] * K, j_ * .25 * K) for v, j_ in zip(q, (j, j + 1, j + 1, j))])
    a, b, c = P[F[len(F) // 2][0]], P[F[len(F) // 2][1]], P[F[len(F) // 2][2]]
    if np.cross(b - a, c - a)[2] < 0:
        F, uv = [f[::-1] for f in F], [u[::-1] for u in uv]
    M.add(P, F, uv, mat, bone)


def snowcap(M, edge, back, z, xs, thick=.45, over=.35, mat="snow", seed=1, bone=RT, curl=.16, skirt=0):
    """Deep snow on a ledge with a rounded, overhanging lip. edge(x): where the ledge ends, z(x): its height, back(x): how far in the snow goes; skirt: how far it hangs down behind."""
    rows = []
    for x in xs:
        n = float(fbm(np.array([[x * .8, 3.1 * seed, 0]]), 3, seed)[0])
        n2 = float(fbm(np.array([[x * 2.7, 1.7 * seed, 4.0]]), 3, seed + 2)[0])
        t, o = thick * (1 + .55 * n), over * (1 + .9 * n + .5 * n2)
        e, h, b = edge(x), z(x), back(x)
        behind = [(x, b + .10, h - skirt * (1 + .5 * n2)), (x, b - .02, h - skirt * .35), (x, b - .05, h + t * .38)] if skirt else []
        rows.append(behind + [(x, b, h + t * .8), (x, (b + e) / 2, h + t * 1.15), (x, e - .10, h + t * 1.02), (x, e + o * .65, h + t * .78), (x, e + o, h + t * .34), (x, e + o * .82, h - curl * (.3 + n2)), (x, e + o * .30, h - curl * .4), (x, e - .25, h + .02)])
    drift(M, rows, mat, 21 if skirt else 16, seed, bone)


def icicles(M, pts, L=(.15, .8), r=.030, mat="ice", seed=1, bone=RT):
    """Row of icicles under an edge; pts: places along it."""
    g = np.random.default_rng(seed)
    for i, p in enumerate(pts):
        n = g.uniform(*L) * (1 + .8 * (g.uniform() < .15))
        dripstone(M, p, n, r * (.7 + n * .9), seed * 97 + i, mat=mat, seg=6, rings=6, lump=.22, bone=bone)


def ledges(z, thick=.6, seed=1, sharp=6.0):
    """How far each bed of soft and hard stone has been worn back at height z (0 .. 1), with crisp lips."""
    z = np.asarray(z, float) / thick
    i = np.floor(z)
    f = z - i
    a, b = _hash(i, i * 0 + 3, i * 0, seed), _hash(i + 1, i * 0 + 3, i * 0, seed)
    k = np.clip((f - .5) * sharp + .5, 0, 1)
    return a + (b - a) * k * k * (3 - 2 * k)


def carved(M, pts, mat="rock", seg=72, rings=110, bands=.28, thick=.55, rough=.16, front=(0, 1, 0), flat=(1, 1, 1), seed=1, fold=.25, foot=None, bone=RT, power=2.3):
    """Pillar, arch or hoodoo of layered stone carved by wind: beds stay level wherever the stone goes. pts: (x, f, z, radius)."""
    s = Strand(pts, front, flat, n=max(14, len(pts) * 5), power=power)
    P, N = [], []
    for i in range(rings + 1):
        t = i / rings
        c = s.C(t, 0)
        for j in range(seg):
            p = s.P(t, 360 * j / seg)
            n = p - c
            n = n * np.array((1, 1, .35))
            P.append(p / K)
            N.append(n / (np.linalg.norm(n) + 1e-9))
    P, N = np.array(P), np.array(N)
    warp = fold * fbm(P * .22 + 5, 3, seed)
    e = ledges(P[:, 2] + warp, thick, seed) - .5
    e2 = ledges(P[:, 2] + warp * 1.2, thick * .27, seed + 5, 4) - .5
    big, mid, fine = fbm(P * .32 + 11, 3, seed + 1), fbm(P * np.array((.9, .9, .5)) + 3, 4, seed + 2), fbm(P * 3.1, 3, seed + 3)
    flute = np.abs(fbm(P * np.array((1.3, 1.3, .16)) + 8, 3, seed + 4))        # grooves that rain and wind run down
    r = np.array([s.r(i / rings) for i in range(rings + 1) for _ in range(seg)])
    d = np.minimum(1, r / 1.2) * (bands * e * 1.5 + bands * .35 * e2 + rough * 2.0 * big + rough * mid - .55 * rough * np.clip(.18 - flute, 0, 1) * 5 + .035 * fine)
    P = P + N * d[:, None]
    if foot is not None:
        P[:, 2] = np.maximum(P[:, 2], foot)
    R = [[P[i * seg + j] * K for j in range(seg)] for i in range(rings + 1)]
    grid_tube(M, R, mat, bone, (True, True))
    return s


def cells(pts, box_):
    """Which piece of ground is nearest to each point: polygons, counter-clockwise. box_: (x0, x1, f0, f1)."""
    out = []
    P = np.array(pts, float)
    for i, p in enumerate(P):
        poly = [np.array(q, float) for q in ((box_[0], box_[2]), (box_[1], box_[2]), (box_[1], box_[3]), (box_[0], box_[3]))]
        for j in np.argsort(((P - p) ** 2).sum(1))[1:16]:
            m, n = (p + P[j]) / 2, P[j] - p
            new = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                da, db = (a - m) @ n, (b - m) @ n
                if da <= 0:
                    new.append(a)
                if (da < 0) != (db < 0) and da != db:
                    new.append(a + (b - a) * da / (da - db))
            poly = new
            if len(poly) < 3:
                break
        out.append(np.array(poly))
    return out


def crust(M, poly, z, depth, mat="rock", gap=.05, seed=1, bone=RT, step=.16, curl=.04, tilt=(0, 0), rough=.03, jag=.05, under=.35):
    """One plate of cracked ground: ragged outline, lips curled up by the heat or worn down (curl < 0), all quads."""
    g = np.random.default_rng(seed)
    c = poly.mean(0)
    A = []
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        n = max(1, int(round(np.linalg.norm(b - a) / step)))
        A += [a + (b - a) * k / n for k in range(n)]
    A = np.array(A)
    k = len(A)
    size = float(np.sqrt(np.mean(((A - c) ** 2).sum(1))))
    if size < .10 or k < 4:
        return
    q3 = np.concatenate([A * 2.3, np.zeros((k, 1)) + seed], 1)
    A = A + np.stack([fbm(q3, 4, 3), fbm(q3 + 40, 4, 4)], 1) * jag * 2.2
    dirn = (A - c) / np.linalg.norm(A - c, axis=1)[:, None]
    A = A - dirn * gap * (1 + .5 * fbm(q3 * .7 + 9, 2, 5))[:, None]
    R = np.linalg.norm(A - c, axis=1)
    m = max(3, int(size / step))
    V, wear = [], []
    rows = [(1 - under * .0, -depth, 0), (1.0, -depth * .55, 0), (1.0, -.030, .6), (1 - .022 / size, 0, 1)] + [(1 - e, 0, 0) for e in np.linspace(.10, .93, m)]
    for f, dz, w in rows:
        for j in range(k):
            p = c + (A[j] - c) * f
            d = R[j] * (1 - f)
            n1 = fbm(np.array([[p[0] * 1.6, p[1] * 1.6, seed * .37]]), 4, 6)[0]
            top = z + tilt[0] * (p[0] - c[0]) + tilt[1] * (p[1] - c[1]) + curl * math.exp(-d / .11) + rough * n1 * min(1, d / .06 + .3)
            if dz < -.04:
                p = p - dirn[j] * under * depth * (.5 + .5 * n1) * (-dz / depth)
            V.append((p[0], p[1], top + dz))
            wear.append(w)
    F, uv = [], []
    P = [g3(*v) for v in V]
    for i in range(len(rows) - 1):
        for j in range(k):
            b = (j + 1) % k
            q = [i * k + j, i * k + b, (i + 1) * k + b, (i + 1) * k + j]
            F.append(q)
            uv.append([(P[v][0], P[v][1] + (P[v][2] if i < 3 else 0)) for v in q])
    last = (len(rows) - 1) * k
    q = [last + j for j in range(k)]
    ctr = len(P)
    P.append(g3(*np.mean([V[v] for v in q], 0)))
    wear.append(0)
    for j in range(0, k - 1, 2):
        f = [q[j], q[j + 1], q[(j + 2) % k], ctr]
        F.append(f)
        uv.append([(P[v][0], P[v][1]) for v in f])
    if k % 2:
        f = [q[k - 1], q[0], ctr]
        F.append(f)
        uv.append([(P[v][0], P[v][1]) for v in f])
    a, b, d = P[F[3 * k][0]], P[F[3 * k][1]], P[F[3 * k][2]]
    if np.cross(b - a, d - a)[2] < 0:
        F, uv = [f[::-1] for f in F], [u[::-1] for u in uv]
    M.add(P, F, uv, mat, bone, wear)


def basalt(M, x, f, z0, h, r, mat="rock", seed=1, n=6, bone=RT, lean=(0, 0)):
    """One six-sided column of cooled lava, broken off flat."""
    g = np.random.default_rng(seed)
    a0 = 30
    bm = bmesh.new()
    rr = r * g.uniform(.94, 1.05, n)
    rows = []
    for z, k in ((z0, 1.0), (z0 + h, .985)):
        rows.append([bm.verts.new(Vector(g3(x + lean[0] * (z - z0) + rr[i] * k * math.cos(rad(a0 + 360 / n * i)), f + lean[1] * (z - z0) + rr[i] * k * math.sin(rad(a0 + 360 / n * i)), z + (g.uniform(-.05, .05) * r * 3 if z > z0 else 0)))) for i in range(n)])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
    bm.faces.new(rows[1])
    bm.faces.new(rows[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _cut_edges(M, bm, mat, bone, r * .07 * K, 1, False, 14)


def splinter(M, rings, mat="ice", bev=.035, seed=1, bone=RT, jit=.06):
    """Block broken along flat planes: the hull of a few ragged outlines, crisp edges slightly crushed. rings: [[(x, f, z), ...], ...]."""
    g = np.random.default_rng(seed)
    bm = bmesh.new()
    vs = [bm.verts.new(Vector(g3(*(np.array(p) + g.uniform(-jit, jit, 3))))) for r in rings for p in r]
    bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=rad(8), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    long_ = [e for e in bm.edges if e.calc_length() > .75 * K]                # enough faces for the shading to follow
    if not bm.faces:
        return
    _cut_edges(M, bm, mat, bone, bev * K, 2, False, 12)


def serac(M, poly, z0, z1, seed=1, mat="ice", spire=0.0, lean=(0, 0), bone=RT, gap=.05, piece=(1.4, 3.6)):
    """One tower of a broken glacier, standing on its outline and split across into blocks that have shifted. Returns the outline of its top."""
    g = np.random.default_rng(seed)
    c = poly.mean(0)
    z, k, off = z0, 1.0, np.zeros(2)
    zs = [z0]
    while zs[-1] < z1 - piece[0] * .7:
        zs.append(min(z1, zs[-1] + g.uniform(*piece)))
    zs[-1] = z1
    ring = None
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        last = i == len(zs) - 2
        s0, s1 = k * g.uniform(.93, 1.0), k * g.uniform(.84, .97) * (1 - spire * last)
        o = off + g.normal(0, .05, 2)
        out = lambda s, z: [((p - c) * (s - gap / max(.2, np.linalg.norm(p - c))) + c + o + np.array(lean) * (z - z0)) for p in poly]
        tip = g.normal(0, .10, 2) * (1 + 2 * (last and spire > 0))
        r0 = [(*p, a - .03 + g.normal(0, .02)) for p in out(s0, a)]
        rm = [(*p, a + (b - a) * g.uniform(.35, .65)) for p in out((s0 + s1) / 2 * g.uniform(1.0, 1.05), (a + b) / 2)]
        r1 = [(*p, b + float((p - c) @ tip)) for p in out(s1, b)]
        splinter(M, [r0, rm, r1], mat, .030, int(g.integers(1e6)), bone, .045)
        k, off, ring = s1 if g.uniform() < .6 else k * .98, o, r1
    return np.array([p[:2] for p in ring]), float(np.mean([p[2] for p in ring]))


class Cleft:
    """Relief of a wall that breaks along flat planes: every piece stands at its own depth and leans its own way."""

    def __init__(self, x0, x1, z0, z1, w, h, step, tilt, seed, wob=.25):
        g = np.random.default_rng(seed)
        n = max(3, int((x1 - x0 + 2 * w) * (z1 - z0 + 2 * h) / (w * h)))
        self.P = np.stack([g.uniform(x0 - w, x1 + w, n), g.uniform(z0 - h, z1 + h, n)], 1)
        for _ in range(6):                                                    # spread them out a little
            for i in range(n):
                d = (self.P - self.P[i]) / (w, h)
                q = np.hypot(d[:, 0], d[:, 1])
                k = (q > 0) & (q < .9)
                self.P[i] -= (d[k] / q[k][:, None] * (.9 - q[k])[:, None]).sum(0) * (w, h) * .25
        self.o, self.t = g.normal(0, step, n), g.normal(0, tilt, (n, 2)) * (1, .5)
        self.s, self.wob, self.seed = np.array((w, h)), wob, seed

    def __call__(self, p):
        """p: (n, 2) places on the wall -> how far each stands out."""
        q3 = np.concatenate([p / self.s.mean() * 1.3, np.full((len(p), 1), self.seed * .7)], 1)
        q = p + np.stack([fbm(q3, 3, self.seed), fbm(q3 + 30, 3, self.seed + 1)], 1) * self.wob * self.s * 2
        out = np.empty(len(p))
        for a in range(0, len(p), 4000):
            d = q[a:a + 4000, None] - self.P[None]
            k = ((d / self.s) ** 2).sum(2).argmin(1)
            out[a:a + 4000] = self.o[k] + (d[np.arange(len(k)), k] * self.t[k]).sum(1)
        return out


def face_wall(M, x0, x1, top, disp, back, cell, mat, bone=RT, z0=0.0, over=5):
    """A whole cliff in one skin: front from z0 up to top(x), over the crest and down the back. disp(P) for P = [(x, z), ...] gives the front."""
    nx = int(round((x1 - x0) / cell))
    X = np.linspace(x0, x1, nx + 1)
    T = np.array([top(x) for x in X])
    nz = int(round(T.mean() / cell))
    W = nx + 1
    V = []
    P = np.array([(x, z0 + (t - z0) * i / nz) for i in range(nz + 1) for x, t in zip(X, T)])
    D = disp(P)
    V += [(p[0], d, p[1]) for p, d in zip(P, D)]
    crest = D[-W:]
    for k in range(1, over + 1):
        q = k / over
        V += [(x, d + (back - d) * q, t + .06 * math.sin(3 * x + 5 * q)) for x, d, t in zip(X, crest, T)]
    rows = nz + 1 + over
    for q in (.66, .33, 0):
        V += [(x, back, z0 + (t - z0) * q) for x, t in zip(X, T)]
    rows += 3
    V = np.array(V)
    G_ = [g3(*v) for v in V]
    run_ = np.r_[0, np.cumsum([np.linalg.norm(V[(i + 1) * W + W // 2] - V[i * W + W // 2]) for i in range(rows - 1)])]
    F, uv = [], []
    for i in range(rows - 1):
        for j in range(nx):
            F.append([i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j])
            uv.append([(X[j + a] * K, run_[i + b] * K) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    M.add(G_, F, uv, mat, bone)
    for j, s in ((0, -1), (nx, 1)):                                           # its two ends
        f = [V[i * W + j] for i in range(nz + 1)]
        E, EF, EU = [], [], []
        m = 6
        for p in f:
            for k in range(m + 1):
                E.append((p[0] + s * .10 * math.sin(k * 1.9 + p[2] * 1.3) * (0 < k < m), p[1] + (back - p[1]) * k / m, p[2]))
        for i in range(nz):
            for k in range(m):
                q = [i * (m + 1) + k, (i + 1) * (m + 1) + k, (i + 1) * (m + 1) + k + 1, i * (m + 1) + k + 1]
                EF.append(q if s < 0 else q[::-1])
                EU.append([(E[v][1] * K, E[v][2] * K) for v in EF[-1]])
        a, b, c = (g3(*E[EF[0][k]]) for k in (0, 1, 2))
        if np.cross(b - a, c - a)[0] * s < 0:
            EF, EU = [q[::-1] for q in EF], [u[::-1] for u in EU]
        M.add([g3(*e) for e in E], EF, EU, mat, bone)
