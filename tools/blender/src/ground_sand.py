# ============================================================================
#  KARRASH RED SAND  (id: ground_sand)   4 x 4 m, repeats
#  Wind ripples in red-orange sand, dark volcanic gravel caught in the troughs.
#  Saves <id>_color, _roughness, _normal (2048) and also _ao, _height
# ============================================================================
ID = "ground_sand"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    t = Tile(4.0, TEX, 51)
    g = t.g
    T = t.T
    t.H += .020 * t.noise(.5, 3, .5, 1) + .003 * t.noise(2.5, 3, .5, 2)
    # ripples: sharp crests that fork and join, steep on one side
    bend = 1.35 * t.noise(.42, 3, .5, 3) + .42 * t.noise(1.5, 3, .55, 4) + .06 * t.noise(7, 3, .5, 5)
    for i in range(11):                                                        # places where a ripple forks: two that cancel far away
        c, gap = g.uniform(0, T, 2), g.uniform(.35, .9)
        for sg, o in ((1, -gap / 2), (-1, gap / 2)):
            X, Y = t.x - c[0] - o, t.y - c[1]
            X, Y = X - T * np.round(X / T), Y - T * np.round(Y / T)
            bend = bend + sg * np.arctan2(Y, X) / (2 * math.pi) * smooth(T * .5, T * .28, np.hypot(X, Y))
    q = (30 * t.y / T + bend) % 1
    saw = np.where(q < .70, (q / .70) ** 1.35, ((1 - q) / .30) ** 1.15)
    size = np.clip(.62 + .55 * t.noise(.7, 3, .5, 6), .12, 1.2)
    calm = smooth(.95, .35, t.noise(.45, 2, .5, 7) + .15 * t.noise(3, 4, .6, 8))           # places swept flat
    rip = .0185 * size * calm * saw + .0022 * t.noise(9, 4, .6, 16, sx=.35, sy=2.2) * calm
    t.H += t.blur(rip.astype(np.float32), .0022)
    low = calm * (1 - saw) * np.clip(size, .3, 1)
    # gravel gathers in the troughs and on the swept places
    t.over = ()
    gather = np.clip(.20 + .95 * smooth(.50, .95, 1 - saw) * calm + .95 * (1 - calm), 0, 1)
    gather = gather * np.clip(.75 + .85 * t.noise(.8, 4, .55, 9), .06, 1)
    gather = gather.astype(np.float32)
    for i, p in enumerate(t.spread(.0098, 15000, 1)):
        k = float(t.at(gather, *p))
        if g.uniform() < k * .80:
            r = .0022 + .0052 * g.uniform() ** 1.8
            (t.pebble if g.uniform() < .45 else t.shard)(*p, r, "gravel", .62, seed=100 + i)
    for i, p in enumerate(t.spread(.05, 1500, 2)):
        k = float(t.at(gather, *p))
        if g.uniform() < .06 + .60 * k ** 1.4:
            t.shard(*p, .008 + .024 * g.uniform() ** 2.4, "gravel", .62, 30000 + i, .30)
    for i, (x, y, r) in enumerate(((.8, 2.9, .070), (2.9, 1.1, .055), (3.3, 3.4, .040), (1.7, .5, .034))):      # bigger volcanic stones, with sand piled behind
        w, X, Y = t.window(x, y, r * 6)
        t.H[w] += r * .32 * np.exp(-(X / (r * 1.1)) ** 2 - ((Y - r * 1.1) / (r * np.where(Y > r, 2.2, .9))) ** 2)
        t.shard(x, y, r, "gravel", .62, 40000 + i, .34, (6, 9), .8, .30 + .1 * i)
    t.m["low"] = np.clip(low, 0, 1).astype(np.float32)
    t.m["swept"] = np.clip(1 - calm, 0, 1).astype(np.float32)
    st = (t.m["gravel"] > 0).astype(np.float32)
    drift = t.blur(t.H, .012) - t.H
    t.m["sandon"] = np.clip(smooth(-.0005, .0022, drift + .0008 * t.noise(8, 4, .6, 12)), 0, 1).astype(np.float32) * st

    def shade(N):
        n1, n2, n3 = N.noise(.6, 6, .6, 1), N.noise(26, 6, .66, 2), N.noise(260, 3, .7, 3)
        d1, c1, c2 = N.grains(430, 4)
        sand = N.mix(N.step(.25, .75, n1), (.390, .078, .022), (.560, .138, .038))
        sand = N.mix(N.mul(N.step(.35, .75, n2), .35), sand, (.640, .190, .056))
        sand = N.mix(N.mul(N.mask("low"), .50), sand, (.180, .036, .015))                 # heavy dark grains stay in the troughs
        sand = N.mix(N.mul(N.mask("swept"), .35), sand, (.235, .050, .020))
        one = N.step(.40, .22, d1)
        sand = N.mix(N.mul(N.mul(one, N.step(.74, .84, c1)), .85), sand, (.055, .034, .028))
        sand = N.mix(N.mul(N.mul(one, N.step(.92, .96, c2)), .7), sand, (.86, .60, .34))
        s = N.mask("gravel")
        on = N.step(.02, .06, s)
        pits, _, _ = N.grains(210, 6)
        rock = N.mix(s, (.020, .016, .016), (.085, .056, .046))
        rock = N.mix(N.mul(N.step(.88, .98, s), .7), rock, (.190, .070, .036))
        rock = N.mix(N.mul(N.step(.24, .10, pits), .6), rock, (.008, .007, .007))         # gas bubbles in the lava
        rock = N.mix(N.mul(N.mask("sandon"), .85), rock, (.420, .098, .030))
        rock = N.mix(N.mul(N.step(.52, .72, n2), .35), rock, (.300, .078, .028))
        col = N.mix(on, sand, rock)
        r = N.lerp(on, N.add(.80, N.mul(n2, .16)), N.add(.50, N.mul(n2, .28)))
        h = N.lerp(on, N.add(N.mul(n3, .00055), N.mul(n2, .0007)), N.mul(N.sub(n2, N.mul(N.step(.24, .10, pits), .6)), .0010))
        return dict(color=col, rough=r, height=h)
    build_ground(ID, t, shade, OUT_DIR, hollow=.50)


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
