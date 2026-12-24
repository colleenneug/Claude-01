# ============================================================================
#  HARBOUR COBBLES  (id: ground_cobbles)   2.4 x 2.4 m, repeats
#  Wet granite setts, puddles between them, seaweed and its stains.
#  Saves <id>_color, _roughness, _normal (2048) and also _ao, _height
# ============================================================================
ID = "ground_cobbles"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    t = Tile(2.4, TEX, 31)
    g = t.g
    T = t.T
    base = -.022 + .006 * t.noise(6, 5, .6, 1) + .010 * t.noise(.8, 2, .5, 2)
    t.H += base
    tone = np.zeros_like(t.H)
    rows, k = 16, 0
    sag_ = lambda x, y: float(t.at(big, x, y))
    big = (.0125 * t.noise(.62, 3, .5, 3) + .004).astype(np.float32)
    rough_ = (.0020 * t.noise(9, 3, .5, 4) + .0021 * t.noise(26, 5, .66, 6) + .0010 * t.noise(80, 4, .6, 5)).astype(np.float32)
    for j in range(rows):
        d = T / rows
        n = int(g.integers(11, 14))
        w = g.uniform(.75, 1.3, n)
        w = w / w.sum() * T
        x = g.uniform(0, T)
        for i in range(n):
            cx, cy = x + w[i] / 2, (j + .5) * d + g.normal(0, .004)
            a, b = w[i] / 2 - g.uniform(.004, .009), d / 2 - g.uniform(.004, .009)
            rot, hh, tx, ty = g.normal(0, .028), g.uniform(.034, .044), g.normal(0, .045), g.normal(0, .045)
            cut = [(q, g.uniform(.80, .99)) for q in np.array((.78, 2.36, 3.92, 5.50)) + g.normal(0, .12, 4)]
            f = [(m, g.normal(0, .012), g.uniform(0, 6.28)) for m in (3, 5, 7)]

            def sett(X, Y, a=a, b=b, rot=rot, hh=hh, tx=tx, ty=ty, cut=cut, f=f):
                c, s = math.cos(rot), math.sin(rot)
                u, v = (X * c + Y * s) / a, (Y * c - X * s) / b
                an = np.arctan2(v, u)
                q = (np.abs(u) ** 7 + np.abs(v) ** 7) ** (1 / 7) * (1 + sum(k2 * np.cos(m * an + p) for m, k2, p in f))
                for e, o in cut:                                                 # corners knocked off
                    q = np.maximum(q, (u * math.cos(e) + v * math.sin(e)) / (1.38 * o))
                top = np.clip(1 - np.clip(q, 0, 1) ** 9, 0, 1) ** .40 * (1 - .07 * np.clip(q, 0, 1) ** 2)
                return np.where(q < 1, hh * top + (tx * X + ty * Y), -1)
            px, py = cx % T, cy % T
            W, X, Y = t.window(px, py, max(a, b) * 1.25)
            h = sett(X, Y)
            z = -.022 + sag_(px, py) + h + rough_[W]
            q = (h > 0) & (z > t.H[W])
            t.H[W] = np.where(q, z, t.H[W])
            A = tone[W]
            A[q] = g.uniform(.10, 1.0)
            tone[W] = A
            x += w[i]
    t.m["sett"] = tone
    # weed thrown up by the last storm
    weed = np.zeros_like(t.H)
    heaps = ((.70, 1.62), (1.78, .52), (1.98, 1.86))
    lie = t.blur(t.H, .020)
    k = 0

    def frond(p, an, L, wd, deep_):
        nonlocal weed, k
        k += 1
        n = max(5, int(L / .012))
        turn_, P = g.normal(0, 3.2), [np.array(p, float)]
        for i in range(n):
            an += (turn_ + 2.2 * math.sin(i * .55 + k)) * L / n
            P.append(P[-1] + L / n * np.array((math.cos(an), math.sin(an))))
        d, s_ = t.line(P, .05)
        w = wd * (1 + .20 * np.sin(s_ * 120 + k) + .12 * np.sin(s_ * 263 + 2 * k)) * np.clip(1.12 - (s_ / L) ** 3, .1, 1) * smooth(-.01, .02, s_)
        q = d / np.maximum(w, 1e-4)
        z = lie + .0050 + .0012 * (k % 5) + .0030 * np.exp(-(q / .22) ** 2) + .0024 * np.sin(s_ * 75 + 2 * k) * np.clip(q, 0, 1) + .0012 * (1 - q * q)
        on = (q < 1) & (d < .045) & (z > t.H)
        t.H = np.where(on, z, t.H).astype(np.float32)
        weed = np.where(on, .22 + .078 * (k * 7 % 10), weed).astype(np.float32)
        if deep_:                                                               # it forks
            for e in (-.55, .50):
                i = int(n * g.uniform(.45, .75))
                frond(P[i], an + e * g.uniform(.7, 1.3), L * g.uniform(.45, .7), wd * .82, deep_ - 1)
        if g.uniform() < .5:
            for i in range(2, n, 3):                                            # air bladders
                pods.append((P[i], wd * g.uniform(.45, .62)))
    pods = []
    for i in range(27):
        c = np.array(heaps[i % 3]) + g.normal(0, (.10, .07, .09)[i % 3], 2)
        frond(c, g.uniform(0, 6.28), g.uniform(.09, .24), g.uniform(.0095, .0175), 2)
    for i in range(16):                                                         # torn pieces further off
        frond(g.uniform(0, T, 2), g.uniform(0, 6.28), g.uniform(.03, .10), g.uniform(.006, .011), 1)
    for c, r in pods:
        w, X, Y = t.window(*(np.array(c) % T), r * 1.3)
        q = np.hypot(X, Y) / r
        t.H[w] = np.where(q < 1, np.maximum(t.H[w], lie[w] + .006 + r * np.sqrt(np.clip(1 - q * q, 0, 1))), t.H[w])
        A = weed[w]
        A[q < 1] = .95
        weed[w] = A
    t.m["weed"] = weed
    t.m["stainw"] = np.clip(t.blur((weed > 0).astype(np.float32), .045) * 2.6, 0, 1).astype(np.float32)
    t.over = ("weed", "sett")
    for i in range(46):
        t.pebble(*g.uniform(0, T, 2), g.uniform(.004, .013), "pebble", .6, 700 + i, .2)
    for i in range(14):                                                        # mussel shells
        c = np.array(heaps[i % 3]) + g.normal(0, .24, 2)
        t.pebble(*c, g.uniform(.013, .022), "shell", .42, 900 + i, .1)
    for n in ("pebble", "shell"):
        t.m.setdefault(n, np.zeros_like(t.H))
    # water stands wherever the paving has sunk
    lvl = .0060
    deep_ = lvl - t.H
    wet = smooth(-.006, .0035, deep_ + .005 * t.noise(2, 5, .6, 60))
    t.m["pool"], t.m["wet"] = (deep_ > 0).astype(np.float32), np.clip(.30 + .55 * wet + .35 * smooth(-.3, .5, t.noise(.9, 5, .6, 61)), 0, 1).astype(np.float32)
    t.m["depth"] = np.clip(deep_ / .030, 0, 1).astype(np.float32)
    t.m["level"] = np.full_like(t.H, lvl) + .00012 * t.noise(5, 3, .5, 62)

    def shade(N):
        n1, n2, n3 = N.noise(2, 6, .62, 1), N.noise(34, 6, .66, 2), N.noise(230, 3, .6, 3)
        s = N.mask("sett")
        on = N.step(.02, .06, s)
        d1, c1, _ = N.grains(330, 4)
        stone = N.mix(s, (.070, .070, .073), (.205, .197, .188))
        stone = N.mix(N.mul(N.step(.45, .75, n1), .35), stone, (.120, .110, .096))
        stone = N.mix(N.mul(N.step(.70, .85, s), .7), stone, (.150, .098, .080))       # a few red ones
        stone = N.mix(N.mul(N.step(.48, .30, d1), .55), stone, N.mix(c1, (.050, .050, .052), (.420, .405, .385)))
        gap = N.mix(n2, (.030, .026, .020), (.085, .074, .056))
        gap = N.mix(N.mul(N.step(.50, .66, N.noise(7, 5, .65, 6)), .85), gap, N.mix(n3, (.020, .034, .010), (.052, .074, .022)))
        col = N.mix(on, gap, stone)
        slime = N.mul(N.mask("stainw"), N.add(.35, N.mul(n2, .8)))
        col = N.mix(N.math("MULTIPLY", slime, .72, clamp=True), col, N.mix(n1, (.040, .052, .018), (.070, .078, .030)))
        w = N.mask("wet")
        r = N.lerp(w, N.add(.62, N.mul(n2, .25)), N.add(.09, N.mul(n2, .24)))
        dark = N.mix(N.mul(w, .62), (1, 1, 1), (.30, .30, .32))
        x = N.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        ins = [q for q in x.inputs if q.enabled]
        N.put(ins[0], 1.0)
        N.put(ins[1], col)
        N.put(ins[2], dark)
        col = [q for q in x.outputs if q.enabled][0]
        we = N.mask("weed")
        k = N.step(.05, .12, we)
        col = N.mix(k, col, N.mix(we, (.018, .022, .006), N.mix(n2, (.060, .046, .010), (.090, .078, .018))))
        r = N.lerp(k, r, .22)
        col = N.mix(N.step(.02, .06, N.mask("pebble")), col, N.mix(N.mask("pebble"), (.070, .066, .062), (.340, .325, .300)))
        sh = N.step(.02, .06, N.mask("shell"))
        col = N.mix(sh, col, N.mix(N.mask("shell"), (.016, .020, .040), (.105, .110, .150)))
        r = N.lerp(sh, r, .18)
        p = N.mask("pool")
        col = N.mix(N.mul(p, N.add(.25, N.mul(N.mask("depth"), .70))), col, (.014, .017, .016))
        r = N.lerp(p, r, .035)
        h = N.mul(N.inv(p), N.add(N.mul(n2, .0007), N.mul(n3, .00025)))
        return dict(color=col, rough=r, height=h)
    build_ground(ID, t, shade, OUT_DIR, hollow=.62)


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
