# ============================================================================
#  RUINED CITY STREET  (id: ground_city)   4 x 4 m, repeats
#  Cracked asphalt, worn lane paint, tar seams, dust, broken concrete, ash.
#  Saves <id>_color, _roughness, _normal (2048) and also _ao, _height
# ============================================================================
ID = "ground_city"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    t = Tile(4.0, TEX, 11)
    g = t.g
    t.over = ("paint", "tar")
    t.H += .010 * t.noise(.5, 3, .5, 1) + .0025 * t.noise(3, 4, .55, 2)
    # net of cracks where the ground gave way
    P = t.spread(.135, 9000, 1)
    wx, wy = .035 * t.noise(5, 4, .6, 3), .035 * t.noise(5, 4, .6, 4)
    who, edge, ox, oy = t.cells(P, .42, wx, wy)
    weak = smooth(.05, .55, t.noise(.62, 3, .5, 5) + .18 * t.noise(4, 3, .5, 6)).astype(np.float32)
    drop = np.random.default_rng(3).normal(0, .0035, len(P))[who] * weak
    tilt = np.random.default_rng(4).normal(0, .035, (len(P), 2))
    t.H += drop + (tilt[who][..., 0] * ox + tilt[who][..., 1] * oy) * weak
    wide = .0035 + .0050 * np.clip(t.noise(2.5, 3, .5, 7), -.6, 1)
    crack = smooth(1.0, .30, edge / np.maximum(wide, .0012)) * smooth(.12, .5, weak)
    t.H -= .016 * crack * smooth(.0, .5, weak) + .004 * smooth(.022, 0, edge) * weak
    # long cracks that cross the whole street, one of them sealed with tar
    tar = np.zeros_like(t.H)
    for i, (a, b, s_) in enumerate((((0, .9), (4, .9), 0), ((1.35, 0), (1.35, 4), 1), ((0, 2.7), (4, 2.7), 2))):
        L = t.wander(a, b, .035, .30, i, .10 if i == 1 else .16)
        d, _ = t.line(L, .30)
        d = d + .006 * t.noise(9, 4, .6, 20 + i)
        if i == 1:
            tar = np.maximum(tar, smooth(.055, .040, d + .018 * t.noise(3, 4, .6, 30)))
        else:
            crack = np.maximum(crack, smooth(.010, .003, d))
            t.H -= .020 * smooth(.011, .002, d) + .004 * smooth(.06, 0, d)
        for k in range(9):
            q = L[int(g.integers(3, len(L) - 3))]
            e = q + g.normal(0, .42, 2)
            d2, _ = t.line(t.wander(q, e, .03, .08, 40 + 10 * i + k, .16), .06)
            crack = np.maximum(crack, smooth(.006, .0015, d2 + .003 * t.noise(12, 3, .6, 33)))
            t.H -= .010 * smooth(.006, .001, d2)
    # a hole worn through to the gravel
    hole = smooth(.62, .90, t.noise(.55, 2, .5, 61) + .30 * t.noise(3, 4, .6, 62)).astype(np.float32)
    t.H -= .034 * hole
    t.H += .0035 * tar * (1 - hole)
    # paint: a broken white line and a thin yellow one, both walked and burnt off
    u = np.abs(t.x - 3.05)
    dash = smooth(.0, .02, 1.25 - np.abs(t.y - 1.9))
    paint = smooth(.082, .074, u) * dash
    yellow = np.maximum(smooth(.052, .045, np.abs(t.x - .42)), smooth(.052, .045, np.abs(t.x - .60)))
    worn = smooth(-.55, .35, t.noise(3, 6, .66, 70) + .5 * t.noise(.8, 2, .5, 71))
    chips = smooth(.02, .30, t.noise(26, 4, .7, 72) + .55 * worn)
    k = (1 - crack) * (1 - hole) * (1 - tar) * chips * (.25 + .75 * worn)
    t.m["paint"], t.m["yellow"] = (paint * k).astype(np.float32), (yellow * k * .9).astype(np.float32)
    t.m["tar"] = (tar * (1 - hole)).astype(np.float32)
    # rubble, brick, glass
    for i, p in enumerate(t.spread(.035, 700, 9)):
        lots = float(t.at(hole, *p)) + .6 * float(t.at(weak, *p))
        if g.uniform() > .32 + .7 * lots:
            continue
        r = .005 + .030 * g.uniform() ** 3.2 * (1 + .5 * lots)
        t.shard(*p, r, "brick" if g.uniform() < .13 else "stone", .55, 100 + i, .12)
    for i, p in enumerate(t.spread(.012, 5200, 10)):
        if g.uniform() < .10 + .8 * float(t.at(hole, *p)) + .25 * float(t.at(weak, *p)):
            t.shard(*p, g.uniform(.0025, .0062), "stone", .7, 2000 + i, .1)
    for i in range(26):
        c = g.uniform(0, 4, 2)
        if i > 8:
            c = np.array((2.35, 1.5)) + g.normal(0, .22, 2)
        t.shard(*c, g.uniform(.006, .020), "glass", .10, 4000 + i, 0, (3, 5), .3, 1.0)
    # ash: flat grey flakes, and dust in everything low
    low = t.blur(t.H, .05) - t.H
    dust = smooth(-.001, .0065, low + .0035 * t.noise(2.2, 6, .6, 80)) * .85 + .25 * smooth(.2, .8, t.noise(1.1, 5, .6, 81))
    ash = np.zeros_like(t.H)
    for i in range(650):
        c, r = g.uniform(0, 4, 2), .0020 + .0065 * g.uniform() ** 3
        w, X, Y = t.window(*c, r * 1.5)
        a = np.arctan2(Y, X)
        q = np.hypot(X, Y) / (r * (1 + .28 * np.sin(3 * a + i) + .18 * np.sin(5 * a + 2 * i)))
        ash[w] = np.maximum(ash[w], np.where(q < 1, g.uniform(.4, 1), 0))
        t.H[w] += np.where(q < 1, .0006, 0)
    for n, a in (("crack", crack), ("dust", dust), ("ash", ash), ("hole", hole)):
        t.m[n] = np.clip(a, 0, 1).astype(np.float32)
    for n in ("stone", "brick", "glass"):
        t.m.setdefault(n, np.zeros_like(t.H))

    def shade(N):
        d1, c1, c2 = N.grains(120, 1)
        d2, c3, _ = N.grains(290, 2)
        n1, n2, n3 = N.noise(1.6, 6, .6, 1), N.noise(30, 5, .65, 2), N.noise(170, 3, .6, 3)
        chip = N.mul(N.step(.52, .30, d1), N.step(.25, .60, c1))               # stones showing in the binder
        col = N.mix(N.step(.3, .7, n1), (.034, .034, .036), (.062, .061, .060))
        col = N.mix(N.mul(chip, .75), col, N.mix(c2, (.085, .083, .080), (.215, .205, .190)))
        col = N.mix(N.mul(N.mul(N.step(.42, .22, d2), N.step(.80, .92, c3)), .55), col, (.22, .215, .20))
        pave = N.inv(N.mask("hole"))
        h = N.mul(pave, N.add(N.mul(chip, .0011), N.add(N.mul(n2, .0011), N.mul(n3, .0004))))
        r = N.add(.80, N.mul(N.sub(n2, .5), .20))
        col = N.mix(N.mask("hole"), col, N.mix(n2, (.060, .052, .043), (.135, .118, .098)))
        col = N.mix(N.mul(N.mask("tar"), .93), col, (.012, .012, .013))
        r = N.lerp(N.mask("tar"), r, N.add(.34, N.mul(n2, .25)))
        h = N.lerp(N.mask("tar"), h, N.mul(N.noise(9, 3, .5, 8), .0012))
        for k, c in (("paint", (.56, .55, .51)), ("yellow", (.52, .33, .045))):
            f = N.mul(N.mask(k), N.step(.16, .42, N.add(n2, N.mul(d1, .25))))
            col = N.mix(N.mul(f, .88), col, N.mix(n1, c, tuple(v * .72 for v in c)))
            r = N.lerp(f, r, .62)
            h = N.add(h, N.mul(f, .0007))
        soot = N.step(.52, .74, N.noise(.55, 4, .6, 9))                        # something burnt here
        col = N.mix(N.mul(soot, .62), col, (.012, .011, .011))
        st = N.mask("stone")
        on = N.step(.02, .06, st)
        col = N.mix(on, col, N.mix(st, (.075, .072, .068), (.255, .247, .232)))
        col = N.mix(N.step(.02, .06, N.mask("brick")), col, N.mix(n2, (.150, .042, .022), (.310, .100, .055)))
        gl = N.step(.4, .6, N.mask("glass"))
        col = N.mix(gl, col, (.035, .075, .068))
        col = N.mix(N.mul(N.mask("crack"), .85), col, (.012, .011, .010))
        du = N.mul(N.mask("dust"), N.add(.35, N.mul(n2, .8)))
        col = N.mix(N.math("MULTIPLY", du, .80, clamp=True), col, N.mix(n1, (.185, .165, .138), (.265, .240, .205)))
        r = N.lerp(du, r, .95)
        a = N.mask("ash")
        col = N.mix(N.mul(a, .9), col, N.mix(a, (.10, .10, .10), (.46, .455, .45)))
        r = N.lerp(gl, r, .06)
        return dict(color=col, rough=r, height=h)
    build_ground(ID, t, shade, OUT_DIR)


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
