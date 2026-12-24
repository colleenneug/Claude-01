# ============================================================================
#  GLACIUS SNOW ON BLUE ICE  (id: ground_snow)   6 x 6 m, repeats
#  Wind-carved ridges of packed snow, blue ice showing between, small cracks.
#  Saves <id>_color, _roughness, _normal (2048) and also _ao, _height
# ============================================================================
ID = "ground_snow"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    t = Tile(6.0, TEX, 41)
    g = t.g
    T = t.T
    # the ice underneath: smooth, scalloped, cracked
    ice = .010 * t.noise(.9, 3, .5, 1) + .0022 * t.noise(5, 3, .5, 2)
    crack, white = np.zeros_like(t.H), np.zeros_like(t.H)
    for i in range(15):
        a = g.uniform(0, T, 2)
        L = g.uniform(1.6, 4.6)
        an = g.choice((.35, 1.45, 2.5)) + g.normal(0, .2)
        P = t.wander(a, a + L * np.array((math.cos(an), math.sin(an))), .04, .25, 10 + i, .10)
        d, s = t.line(P, .22)
        d = d + .0025 * t.noise(9, 4, .6, 25)
        taper = np.clip(np.minimum(s, L - s) / .5, .15, 1)
        crack = np.maximum(crack, smooth(.0075, .0015, d / taper))
        white = np.maximum(white, smooth(.11, .0, d / taper) * (.45 + .55 * np.clip(t.noise(5, 4, .6, 26 + i % 3) * 1.6 + .4, 0, 1)))
        ice -= .010 * smooth(.008, .001, d / taper)
    # snow: packed plates cut by the wind, all one way, steep on the windy side
    wx = t.x + .38 * t.noise(.45, 3, .5, 31)
    wy = t.y + .22 * t.noise(.6, 3, .5, 32)
    long_ = t.at(t.noise(.55, 4, .58, 33, sx=.55, sy=3.1), wx, wy)
    fine_ = t.at(t.noise(1.4, 4, .55, 34, sx=.6, sy=3.6), wx, wy)
    raw = .62 * long_ + .30 * fine_ + .55 * t.noise(.33, 2, .5, 35)
    snow = np.zeros_like(t.H)
    for k, (lv, th) in enumerate(((-.02, .044), (.26, .036), (.54, .032), (.86, .030))):      # layer on layer, each with its own cut edge
        e = raw + .13 * t.noise(3.2, 6, .62, 40 + k, sx=.6, sy=1.8) - lv
        under = smooth(-.006, .026, e) * (1 + .28 * smooth(.30, .03, e))
        snow += th * under * (1 - .25 * smooth(.0, .9, e))
    snow += .0060 * smooth(.0, .02, snow) * t.at(t.noise(2.4, 5, .62, 45, sx=.5, sy=4.2), wx, wy)
    # little ripples where loose snow has gathered in the lee
    lee = smooth(.012, .0, snow) * 0 + smooth(.25, .8, t.noise(.8, 3, .5, 46)) * smooth(.02, .05, snow)
    ph = 2 * math.pi * (np.round(T * 6.5) * t.y / T + 1.5 * t.noise(.9, 3, .5, 47) + .25 * t.noise(5, 3, .5, 48))
    snow += .0032 * lee * (np.sin(ph) + .35 * np.sin(2 * ph + .9))
    t.H = (ice + snow).astype(np.float32)
    t.over = ()
    for i in range(210):                                                       # broken-off crumbs and lumps of ice
        c = g.uniform(0, T, 2)
        bare = float(t.at(snow, *c)) < .012
        if g.uniform() < (.75 if bare else .35):
            t.shard(*c, .006 + .030 * g.uniform() ** 3, "chunk", .7, 500 + i, .25, value=.35 if bare else 1.0)
    t.m.setdefault("chunk", np.zeros_like(t.H))
    for n, a in (("snow", smooth(.0015, .011, snow + .004 * t.noise(9, 4, .6, 50))), ("thick", snow / .12), ("crack", crack), ("white", white)):
        t.m[n] = np.clip(a, 0, 1).astype(np.float32)

    def shade(N):
        n1, n2, n3 = N.noise(.7, 6, .6, 1), N.noise(18, 6, .66, 2), N.noise(190, 3, .65, 3)
        veil = N.noise(2.2, 7, .68, 4, .6)
        ice = N.ramp(veil, [(.28, (.006, .050, .115)), (.48, (.020, .155, .270)), (.62, (.095, .330, .450)), (.80, (.330, .570, .660))])
        ice = N.mix(N.mul(N.step(.45, .75, n1), .45), ice, (.010, .085, .165))
        bub, c1, _ = N.grains(42, 5)
        ice = N.mix(N.mul(N.mul(N.step(.20, .06, bub), N.step(.62, .7, c1)), .7), ice, (.55, .74, .80))       # air frozen in
        w = N.mul(N.mask("white"), N.add(.30, N.mul(n2, .9)))
        ice = N.mix(N.math("MULTIPLY", w, .72, clamp=True), ice, (.52, .70, .77))
        ice = N.mix(N.mul(N.mask("crack"), .8), ice, (.70, .82, .86))
        rime = N.step(.50, .68, N.noise(6, 6, .7, 7))
        ice = N.mix(N.mul(rime, .35), ice, (.62, .74, .80))
        ri = N.add(N.add(.085, N.mul(rime, .28)), N.mul(N.mask("white"), .18))
        s = N.mask("snow")
        th = N.mask("thick")
        sn = N.mix(N.step(.0, .35, th), (.60, .72, .82), (.835, .865, .900))
        sn = N.mix(N.mul(N.step(.45, .75, n1), .30), sn, (.700, .755, .820))
        sn = N.mix(N.mul(N.step(.55, .8, n2), .22), sn, (.90, .915, .935))
        dirt = N.mul(N.step(.60, .80, N.noise(1.3, 6, .68, 8, sx=.6, sy=2.4)), .16)      # dust blown in from the rocks
        sn = N.mix(dirt, sn, (.42, .41, .40))
        spark, c2, _ = N.grains(520, 9)
        sp = N.mul(N.step(.28, .12, spark), N.step(.93, .97, c2))                          # single crystals that catch the sun
        rs = N.lerp(sp, N.add(.58, N.mul(n2, .22)), .16)
        col = N.mix(s, ice, sn)
        ch = N.step(.02, .06, N.mask("chunk"))
        col = N.mix(N.mul(ch, N.step(.7, .5, N.mask("chunk"))), col, (.22, .47, .58))
        r = N.lerp(s, ri, rs)
        grain, _, _ = N.grains(150, 10)
        h = N.mul(s, N.add(N.mul(n2, .0011), N.add(N.mul(n3, .00055), N.mul(grain, .0005))))
        h = N.add(h, N.mul(N.inv(s), N.mul(n2, .00025)))
        return dict(color=col, rough=r, height=h)
    build_ground(ID, t, shade, OUT_DIR, hollow=.30)


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
