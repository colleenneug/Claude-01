# ============================================================================
#  DUST SHELF CLAY  (id: ground_clay)   3 x 3 m, repeats
#  Dry cracked tan clay: curled plates, finer cracks inside them, pebbles, dust.
#  Saves <id>_color, _roughness, _normal (2048) and also _ao, _height
# ============================================================================
ID = "ground_clay"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    t = Tile(3.0, TEX, 61)
    g = t.g
    T = t.T
    t.H += .012 * t.noise(.55, 3, .5, 1)
    big = t.noise(.6, 2, .5, 2)
    # mud cracks as it dries: big plates first, then each one splits again
    P = t.spread(lambda x, y: .185 + .055 * float(t.at(big, x, y)), 9000, 1)
    wx, wy = .020 * t.noise(5, 4, .58, 3), .020 * t.noise(5, 4, .58, 4)
    who, edge, ox, oy = t.cells(P, .62, wx, wy)
    n = len(P)
    h0, tx, ty = g.normal(0, .0020, n), g.normal(0, .014, n), g.normal(0, .014, n)
    curl = np.clip(g.normal(.0055, .0030, n), .0006, .012)
    wide = .0042 + .0030 * np.clip(t.noise(1.6, 3, .5, 5), -.8, 1.2)
    e = edge - wide - .0016 * t.noise(26, 3, .6, 6)
    plate = smooth(-.0012, .0040, e)
    rim = curl[who] * np.exp(-np.clip(e, 0, None) / .020)
    top = h0[who] + tx[who] * ox + ty[who] * oy + rim
    P2 = t.spread(.062, 12000, 2)
    who2, e2, _, _ = t.cells(P2, .19, .011 * t.noise(13, 4, .6, 7), .011 * t.noise(13, 4, .6, 8))
    some = smooth(-.35, .35, t.noise(1.1, 4, .55, 9))
    fine = smooth(.0024, .0004, e2) * some
    top -= .0042 * fine + .0008 * smooth(.010, 0, e2) * some
    top += np.random.default_rng(5).normal(0, .0007, len(P2))[who2] * some
    top += .0007 * t.noise(9, 5, .6, 10) + .0004 * t.noise(45, 4, .6, 11)
    flake_ = smooth(.62, .74, t.noise(4.5, 4, .55, 12) + .15 * t.noise(20, 3, .6, 13)).astype(np.float32)      # skin peeled off
    top -= .0021 * flake_
    floor_ = -.030 + .006 * t.noise(8, 4, .6, 14)
    t.H += (floor_ * (1 - plate) + top * plate).astype(np.float32)
    # dust drifted over parts of it, filling the cracks
    cover = smooth(.05, .75, t.noise(.62, 4, .55, 15) + .10 * t.noise(7, 4, .6, 16))
    soft = t.blur(t.H, .055) + .0030 + .0016 * np.sin(2 * math.pi * (np.round(T * 11) * t.x / T + 1.2 * t.noise(1.2, 3, .5, 17))) * cover
    lay = np.clip(soft * cover + (t.H - .03) * (1 - cover) - t.H, 0, None)
    t.H = (t.H + lay).astype(np.float32)
    t.over = ()
    for i, p in enumerate(t.spread(.018, 5200, 3)):
        inn = 1 - float(t.at(plate.astype(np.float32), *p))
        if g.uniform() < .20 + .45 * inn:
            r = .0024 + .0115 * g.uniform() ** 2.8
            (t.pebble if g.uniform() < .65 else t.shard)(*p, r, "stone", .62, seed=100 + i)
    for i in range(26):
        t.pebble(*g.uniform(0, T, 2), g.uniform(.013, .036), "stone", .60, 9000 + i, .32)
    for i in range(260):                                                       # crumbs of clay
        t.shard(*g.uniform(0, T, 2), .003 + .009 * g.uniform() ** 2, "crumb", .5, 9500 + i, .1)
    for k, a in (("plate", plate), ("flake", flake_), ("dust", np.clip(lay / .004, 0, 1)), ("rim", np.exp(-np.clip(e, 0, None) / .012) * plate), ("fine", fine),
                 ("tone", np.random.default_rng(6).uniform(0, 1, n)[who])):
        t.m[k] = np.clip(a, 0, 1).astype(np.float32)

    def shade(N):
        n1, n2, n3 = N.noise(.9, 6, .62, 1), N.noise(28, 6, .66, 2), N.noise(240, 3, .65, 3)
        clay = N.mix(N.step(.28, .72, n1), (.300, .185, .098), (.455, .318, .192))
        clay = N.mix(N.mul(N.sub(N.mask("tone"), .5), .50), clay, (.580, .450, .310))
        clay = N.mix(N.mul(N.step(.50, .78, n2), .30), clay, (.600, .490, .355))
        clay = N.mix(N.mul(N.mask("rim"), .42), clay, (.640, .530, .395))                  # edges dry palest
        stain = N.step(.54, .74, N.noise(1.8, 6, .68, 5))
        clay = N.mix(N.mul(stain, .32), clay, (.255, .150, .082))
        clay = N.mix(N.mul(N.mask("flake"), .60), clay, (.330, .215, .128))
        clay = N.mix(N.mul(N.mask("fine"), .72), clay, (.120, .074, .044))
        gap = N.mix(n2, (.075, .046, .028), (.180, .118, .072))
        col = N.mix(N.mask("plate"), gap, clay)
        du = N.mask("dust")
        col = N.mix(N.mul(du, .88), col, N.mix(n1, (.520, .392, .262), (.610, .480, .335)))
        d1, c1, _ = N.grains(330, 6)
        col = N.mix(N.mul(N.mul(N.step(.38, .2, d1), N.step(.88, .94, c1)), .55), col, (.150, .100, .066))
        s = N.mask("stone")
        on = N.step(.02, .06, s)
        st = N.mix(s, (.075, .052, .040), (.390, .310, .235))
        st = N.mix(N.mul(N.step(.70, .84, s), .75), st, (.270, .130, .076))
        st = N.mix(N.mul(N.step(.45, .7, n2), .40), st, (.480, .360, .245))
        col = N.mix(on, col, st)
        col = N.mix(N.step(.02, .06, N.mask("crumb")), col, (.470, .335, .212))
        r = N.lerp(on, N.add(.80, N.mul(n2, .15)), N.add(.48, N.mul(n2, .30)))
        h = N.add(N.mul(n2, .0007), N.mul(n3, .00035))
        return dict(color=col, rough=r, height=h)
    build_ground(ID, t, shade, OUT_DIR, hollow=.60)


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
