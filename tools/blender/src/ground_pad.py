# ============================================================================
#  KOUROU LAUNCH PAD  (id: ground_pad)   4 x 4 m, repeats
#  Worn concrete slabs, hazard yellow, tyre marks, oil, a tie-down ring.
#  Saves <id>_color, _roughness, _normal (2048) and also _ao, _height
# ============================================================================
ID = "ground_pad"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    t = Tile(4.0, TEX, 21)
    g = t.g
    T = t.T
    t.H += .0035 * t.noise(.6, 3, .5, 1) + .0006 * t.noise(5, 4, .6, 2)
    # joints between slabs, filled with old sealant; edges chipped
    jx, jy = np.minimum(t.x % 2, 2 - t.x % 2), np.minimum(t.y, T - t.y)
    chip = .010 * np.clip(t.noise(7, 5, .65, 3), 0, 1) ** 2 * 4
    j = np.minimum(jx, jy)
    slab = smooth(.007, .011, j - chip * smooth(.05, .0, j))
    t.H -= .011 * (1 - slab) + .0015 * smooth(.02, .0, j - .008)
    seal = smooth(.0075, .0055, j)
    t.H += .007 * seal * (1 + .15 * t.noise(9, 3, .5, 4))
    # each slab was floated by hand: broom marks across it
    side = ((t.x // 2).astype(int) % 2).astype(np.float32)
    broom = side * t.noise(1.2, 4, .8, 5, sx=70, sy=1) + (1 - side) * t.noise(1.2, 4, .8, 6, sx=1, sy=70)
    t.H += .00042 * broom * slab
    crack = np.zeros_like(t.H)
    for i, (a, b) in enumerate((((.02, 1.3), (1.98, .55)), ((2.6, .02), (3.98, 1.5)), ((.9, 3.98), (1.98, 2.7)), ((2.02, 3.3), (3.1, 2.2)))):
        L = t.wander(a, b, .05, .16, 5 + i)
        d, _ = t.line(L, .12)
        d = d + .0022 * t.noise(18, 4, .6, 9 + i)
        crack = np.maximum(crack, smooth(.0045, .0010, d))
        t.H -= .006 * smooth(.005, .0008, d)
        for k in range(4):
            q = L[int(g.integers(4, len(L) - 3))]
            d2, _ = t.line(t.wander(q, q + g.normal(0, .25, 2), .04, .05, 60 + 5 * i + k), .05)
            crack = np.maximum(crack, .8 * smooth(.0028, .0006, d2))
            t.H -= .003 * smooth(.003, .0006, d2)
    spall = smooth(.80, 1.02, t.noise(1.1, 5, .62, 14)).astype(np.float32)       # skin broken off, stones showing
    t.H -= .0065 * spall
    # paint
    worn = smooth(-.75, .30, t.noise(2.4, 6, .66, 20) + .45 * t.noise(.7, 2, .5, 21))
    keep = np.clip(smooth(-.05, .30, t.noise(30, 4, .7, 22) + .75 * worn), 0, 1) * slab * (1 - crack) * (1 - spall)
    band = np.abs(t.y - 3.02) - .17
    diag = ((t.x + t.y) * math.sqrt(.5) * 2 / (T * math.sqrt(.5) / 10)) % 2             # ten pairs of stripes to a tile
    e = (np.abs(diag - .5) < .5).astype(np.float32)
    t.m["yellow"] = (np.maximum(smooth(.004, -.002, band) * e, smooth(.0625, .058, np.abs(t.x - .86))) * keep).astype(np.float32)
    t.m["black"] = (smooth(.004, -.002, band) * (1 - e) * keep).astype(np.float32)
    ring = np.abs(np.hypot(t.x - 2.95, t.y - 1.25) - .62) - .045
    t.m["white"] = (smooth(.004, -.002, ring) * keep).astype(np.float32)
    # tyres: heavy twin wheels that turn in here every day
    rub = np.zeros_like(t.H)
    for i, (x0, amp, k, v) in enumerate(((1.28, .10, 1, .95), (1.62, .10, 1, .8), (3.22, .10, 1, .7), (3.56, .10, 1, .85), (2.25, .22, 1, .35), (2.55, .22, 1, .30))):
        c = x0 + amp * np.sin(2 * math.pi * k * t.y / T + i // 2 * 1.3)
        u = t.x - c
        u -= T * np.round(u / T)
        tread = .55 + .45 * smooth(.25, .40, np.abs(((t.y * 24 + np.abs(u) * 34) % 1) - .5) * 2) * smooth(.012, .02, np.abs(np.abs(u) - .045))
        fade = np.clip(.62 + .55 * t.noise(.9, 4, .55, 30 + i // 2), 0, 1)
        rub = np.maximum(rub, smooth(.115, .098, np.abs(u) + .010 * t.noise(8, 3, .5, 33)) * tread * fade * v)
    t.m["rubber"] = (rub * slab).astype(np.float32)
    oil = np.zeros_like(t.H)
    for i, (x, y, r) in enumerate(((1.45, 1.72, .19), (1.66, 1.95, .06), (3.42, .62, .13), (3.30, .40, .04), (.45, 2.35, .10), (2.45, 3.62, .08), (2.72, 2.28, .05))):
        w, X, Y = t.window(x, y, r * 2.4)
        a = np.arctan2(Y, X)
        q = np.hypot(X, Y) / r + .22 * np.sin(2 * a + i) + .12 * np.sin(5 * a + 3 * i) + .25 * t.noise(5, 4, .6, 40)[w]
        oil[w] = np.maximum(oil[w], np.maximum(smooth(1.10, .80, q) * (.62 + .38 * smooth(.95, .35, q)), .50 * smooth(1.95, .95, q)))
    for i in range(60):
        c = np.array((1.5, 1.8)) + g.normal(0, .34, 2)
        w, X, Y = t.window(*c, .03)
        oil[w] = np.maximum(oil[w], smooth(1, .8, np.hypot(X, Y) / g.uniform(.003, .012)))
    t.m["oil"] = np.clip(oil, 0, 1).astype(np.float32)
    # tie-down: a steel cup with a bar across it
    w, X, Y = t.window(2.95, 1.25, .2)
    q = np.hypot(X, Y)
    cup = np.where(q < .098, -.034 * np.clip(1 - (q / .098) ** 6, 0, 1), 0) + np.where((q >= .098) & (q < .135), .004, 0)
    bar = np.where((np.abs(Y) < .013) & (q < .10), .034 + np.sqrt(np.clip(.013 ** 2 - Y ** 2, 0, None)), 0)
    t.H[w] = np.where(q < .14, t.H[w] * 0 + float(np.median(t.H[w])) + np.maximum(cup, cup + bar), t.H[w])
    m = np.zeros_like(t.H)
    m[w] = (q < .135).astype(np.float32)
    for k in range(6):
        a = 2 * math.pi * k / 6 + .3
        bx, by = 2.95 + .117 * math.cos(a), 1.25 + .117 * math.sin(a)
        w2, X2, Y2 = t.window(bx, by, .015)
        hx = np.max([np.abs(X2 * math.cos(b) + Y2 * math.sin(b)) for b in (.2, 1.247, 2.294)], 0)
        t.H[w2] += np.where(hx < .0075, .005, 0)
    t.m["steel"] = m
    t.over = ()
    for i, p in enumerate(t.spread(.05, 1500, 12)):
        near = float(t.at(smooth(.10, .0, j), *p))
        if g.uniform() < .10 + .6 * near:
            t.shard(*p, g.uniform(.002, .0065), "grit", .6, 300 + i, .1)
    t.m.setdefault("grit", np.zeros_like(t.H))
    for n, a in (("crack", crack), ("seal", seal), ("spall", spall), ("slab", side * .5 + .25 * (t.y > T).astype(np.float32))):
        t.m[n] = np.clip(a, 0, 1).astype(np.float32)

    def shade(N):
        n1, n2, n3 = N.noise(1.1, 6, .62, 1), N.noise(22, 6, .66, 2), N.noise(160, 3, .6, 3)
        d1, c1, c2 = N.grains(95, 4)
        pores = N.mul(N.step(.20, .10, N.grains(150, 5)[0]), N.step(.5, .6, N.noise(8, 3, .5, 6)))
        col = N.mix(N.step(.28, .72, n1), (.205, .200, .186), (.330, .322, .300))
        col = N.mix(N.mul(N.mask("slab"), .35), col, (.360, .345, .315))
        col = N.mix(N.mul(N.step(.50, .72, n2), .30), col, (.150, .144, .132))
        streak = N.step(.52, .74, N.noise(1.0, 5, .65, 7, sx=.35, sy=2.2))          # rain has carried dirt across
        col = N.mix(N.mul(streak, .35), col, (.120, .108, .090))
        h = N.sub(N.add(N.mul(n2, .0006), N.mul(n3, .00022)), N.mul(pores, .0011))
        r = N.add(.76, N.mul(N.sub(n2, .5), .22))
        stones = N.mul(N.mask("spall"), N.step(.55, .30, d1))
        col = N.mix(N.mask("spall"), col, N.mix(stones, (.245, .225, .190), N.mix(c1, (.100, .092, .084), (.330, .300, .260))))
        h = N.add(h, N.mul(stones, .0022))
        for k, c in (("yellow", (.640, .385, .022)), ("black", (.020, .020, .021)), ("white", (.60, .59, .55))):
            f = N.mul(N.mask(k), N.step(.14, .40, n2))
            col = N.mix(N.mul(f, .92), col, N.mix(n1, c, tuple(v * .74 for v in c)))
            r = N.lerp(f, r, .52)
            h = N.add(h, N.mul(f, .0006))
        f = N.mul(N.mask("rubber"), N.add(.30, N.mul(n2, .95)))
        col = N.mix(N.math("MULTIPLY", f, .86, clamp=True), col, (.019, .018, .018))
        o = N.mask("oil")
        col = N.mix(N.mul(o, .90), col, N.mix(o, (.075, .058, .040), (.014, .011, .009)))
        r = N.lerp(o, r, N.lerp(N.step(.6, .95, o), .60, .24))
        col = N.mix(N.mask("seal"), col, N.mix(n2, (.022, .021, .020), (.055, .052, .048)))
        col = N.mix(N.mul(N.mask("crack"), .85), col, (.032, .028, .024))
        s = N.mask("steel")
        rust = N.step(.46, .62, N.noise(26, 6, .7, 9))
        col = N.mix(s, col, N.mix(rust, (.30, .295, .285), (.155, .062, .024)))
        r = N.lerp(s, r, N.lerp(rust, .38, .82))
        col = N.mix(N.step(.02, .06, N.mask("grit")), col, (.24, .22, .19))
        return dict(color=col, rough=r, height=h, metal=N.mul(s, N.inv(rust)))
    build_ground(ID, t, shade, OUT_DIR, hollow=.45)


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
