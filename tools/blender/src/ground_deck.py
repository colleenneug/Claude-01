# ============================================================================
#  STATION DECK PLATES  (id: ground_deck)   3 x 3 m, repeats
#  Steel plates with a raised grip pattern, countersunk bolts, scuffs, a drain slot.
#  Saves <id>_color, _roughness, _normal (2048) and also _ao, _height, _metal
# ============================================================================
ID = "ground_deck"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    t = Tile(3.0, TEX, 81)
    g = t.g
    T = t.T
    H = np.zeros_like(t.H)
    grip, smooth_, bolt, slot, edge_ = (np.zeros_like(H) for _ in range(5))
    tone = np.zeros_like(H)
    # plates: (x0, y0, w, h, kind)   grip: lozenges, plain: smooth hatch, grate: drain
    plates = ((0, 0, 1.5, 1.0, "grip"), (1.5, 0, 1.5, 1.0, "grip"), (0, 1.0, .75, 1.0, "hatch"), (.75, 1.0, 1.5, 1.0, "grip"), (2.25, 1.0, .75, 1.0, "grip"),
              (0, 2.0, 1.5, .82, "grip"), (1.5, 2.0, 1.5, .82, "grip"), (0, 2.82, 3.0, .18, "grate"))
    for n, (x0, y0, w, h, kind) in enumerate(plates):
        cx, cy = x0 + w / 2, y0 + h / 2
        X, Y = t.x - cx, t.y - cy
        X, Y = X - T * np.round(X / T), Y - T * np.round(Y / T)
        r = .018
        qx, qy = np.abs(X) - (w / 2 - .0035 - r), np.abs(Y) - (h / 2 - .0035 - r)
        d = -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)      # inside distance to the plate's edge
        d = np.minimum(d, 9.0)
        inn = d > 0
        base = .012 * smooth(0, .0035, d) + g.normal(0, .0005) + g.normal(0, .0006) * X + g.normal(0, .0006) * Y
        base += .0011 * t.noise(1.2, 3, .5, 60 + n) * smooth(.0, .12, d)                                   # walked hollow
        if kind == "grip":
            p = .0545
            field = smooth(.052, .054, d)
            a, b = (X + Y) * math.sqrt(.5), (X - Y) * math.sqrt(.5)
            i, j = np.round(a / p), np.round(b / p)
            u, v = a - i * p, b - j * p
            odd = ((i + j) % 2) > .5
            u, v = np.where(odd, v, u), np.where(odd, u, v)
            q = 1 - (np.abs(v) / (.0056 * np.sqrt(np.clip(1 - (u / .0225) ** 2, 0, 1)) + 1e-6)) ** 2                  # a raised lens
            q = np.where(np.abs(u) < .0225, np.clip(q, 0, 1), 0)
            base += .0026 * np.sqrt(q) * field
            grip = np.where(inn, np.sqrt(q) * field, grip)
            base += .0006 * smooth(.052, .054, d)
        elif kind == "hatch":
            base -= .0022 * smooth(.004, .001, np.abs(d - .045))
            base -= .0035 * smooth(.004, .002, np.abs(np.abs(X) - .155) - .055) * smooth(.004, .002, np.abs(np.abs(Y) - .33) - .017)      # finger wells
            smooth_ = np.where(inn & (d > .045), 1, smooth_)
        else:
            k = 60
            s = np.abs(((t.x * k / T) % 1) - .5) * T / k
            bar = smooth(.0155, .0125, s) * 0 + (s < .0115)
            hole = (1 - smooth(.0105, .0125, np.where(s < .0115, 9, np.abs(s - .0215)) * 0 + np.where((T / k / 2 - s) < .0125, 0.0, 1.0))) * smooth(.030, .033, d)
            base -= .060 * hole
            slot = np.where(inn, hole, slot)
            smooth_ = np.where(inn, .5, smooth_)
        H = np.where(inn, base, H - 0)
        H = np.where(~inn & (d > -.0045), np.minimum(H, -.004), H)
        edge_ = np.where(inn, np.maximum(edge_, smooth(.009, .001, d)), edge_)
        tone = np.where(inn, g.uniform(.1, 1), tone)
        if kind != "grate":
            nx, ny = max(2, int(round(w / .36)) + 1), max(2, int(round(h / .40)) + 1)
            for ix in range(nx):
                for iy in range(ny):
                    if 0 < ix < nx - 1 and 0 < iy < ny - 1:
                        continue
                    bx, by = cx + (ix / (nx - 1) - .5) * (w - .054), cy + (iy / (ny - 1) - .5) * (h - .054)
                    W, A, B = t.window(bx % T, by % T, .016)
                    rr = np.hypot(A, B)
                    c, an = H[W], g.uniform(0, 6.28)
                    hx = np.max([np.abs(A * math.cos(an + q * math.pi / 3) + B * math.sin(an + q * math.pi / 3)) for q in range(3)], 0)
                    head = np.where(rr < .0112, .0115 - .0010 * (rr / .0112) ** 6, np.where(rr < .0132, .0085, c))
                    head = np.where(hx < .0046, .0065, head)
                    H[W] = np.where(rr < .0132, head, c)
                    m = bolt[W]
                    m[rr < .0112] = g.uniform(.3, 1)
                    bolt[W] = m
    t.H = H.astype(np.float32)
    # traffic: the middle of the way is polished, things have been dragged across
    path = np.exp(-((t.x - 1.75 - .16 * np.sin(2 * math.pi * t.y / T)) / .52) ** 2)
    path = np.maximum(path, .75 * np.exp(-((t.y - .62) / .30) ** 2))
    path = np.clip(path * (.75 + .5 * t.noise(1.3, 4, .55, 5)), 0, 1)
    scr, rub = np.zeros_like(H), np.zeros_like(H)
    for i in range(120):
        a = g.uniform(0, T, 2)
        an, L = g.choice((1.5, 1.7, .15, .8)) + g.normal(0, .22), .04 + .55 * g.uniform() ** 2.5
        b = a + L * np.array((math.cos(an), math.sin(an)))
        d, s = t.line([a, (a + b) / 2 + g.normal(0, .02 * L, 2), b], .010)
        wd = g.uniform(.0006, .0017) * np.clip(np.sin(math.pi * np.clip(s / L, 0, 1)) * 1.6, .1, 1)
        scr = np.maximum(scr, smooth(1, .4, d / wd) * g.uniform(.35, 1))
    for i in range(20):                                                         # black heel marks
        a = np.array((g.normal(1.75, .55), g.uniform(0, T)))
        an, L = g.uniform(0, 6.28), g.uniform(.05, .20)
        P = [a + L * np.array((math.cos(an + q * .9), math.sin(an + q * .9))) * q for q in np.linspace(0, 1, 6)]
        d, s = t.line(P, .03)
        rub = np.maximum(rub, smooth(.011, .006, d + .004 * t.noise(14, 4, .6, 7)) * g.uniform(.4, .95))
    t.H -= (.0005 * scr).astype(np.float32)
    hollow = t.blur(t.H, .014) - t.H
    grime = np.clip(smooth(-.0003, .0016, hollow) * (1 - .55 * path) + .30 * smooth(.2, .9, t.noise(1.6, 5, .62, 8)), 0, 1) * (1 - grip)
    for n, a in (("grip", grip), ("plain", smooth_), ("bolt", bolt), ("slot", slot), ("edge", edge_), ("tone", tone), ("path", path), ("scr", scr), ("rub", rub * (1 - .0 * grip)), ("grime", grime)):
        t.m[n] = np.clip(a, 0, 1).astype(np.float32)

    def shade(N):
        n1, n2, n3 = N.noise(1.3, 6, .62, 1), N.noise(26, 6, .66, 2), N.noise(210, 3, .65, 3)
        brush = N.noise(1.0, 5, .75, 4, sx=3, sy=170)
        steel = N.mix(N.mask("tone"), (.150, .158, .170), (.235, .243, .254))
        steel = N.mix(N.mul(brush, .35), steel, (.330, .338, .350))
        steel = N.mix(N.mul(N.step(.52, .75, n1), .30), steel, (.105, .112, .125))
        shine = N.math("MAXIMUM", N.math("MAXIMUM", N.mul(N.mask("grip"), N.add(.45, N.mul(N.mask("path"), .75))), N.mul(N.mask("edge"), N.add(.35, N.mul(n2, .6)))), N.mul(N.mask("path"), N.mul(n2, .75)))
        shine = N.math("MINIMUM", shine, 1.0)
        col = N.mix(shine, steel, (.520, .525, .530))
        r = N.lerp(shine, N.add(.50, N.mul(N.sub(n2, .4), .34)), N.add(.24, N.mul(n2, .14)))
        # a dark blue-grey coating on the plain hatch, chipped
        coat = N.mul(N.step(.3, .7, N.mask("plain")), N.step(.36, .43, N.add(n2, N.mul(N.sub(n1, .5), .35))))
        col = N.mix(coat, col, N.mix(n1, (.052, .068, .086), (.090, .112, .135)))
        r = N.lerp(coat, r, N.add(.42, N.mul(n2, .18)))
        metal = N.inv(N.mul(coat, .95))
        b = N.step(.1, .25, N.mask("bolt"))
        col = N.mix(b, col, N.mix(N.mask("bolt"), (.160, .150, .140), (.430, .425, .415)))
        s = N.mul(N.mask("scr"), .9)
        col = N.mix(s, col, (.62, .62, .63))
        r = N.lerp(s, r, .26)
        rust = N.mul(N.step(.60, .72, N.noise(5, 7, .7, 6)), N.add(.25, N.mul(N.mask("edge"), .75)))
        col = N.mix(N.mul(rust, .75), col, N.mix(n2, (.110, .040, .015), (.260, .105, .038)))
        r = N.lerp(rust, r, .85)
        g_ = N.mul(N.mask("grime"), N.add(.35, N.mul(n2, .95)))
        g_ = N.math("MINIMUM", g_, 1.0)
        col = N.mix(N.mul(g_, .90), col, N.mix(n2, (.022, .020, .018), (.066, .058, .048)))
        r = N.lerp(g_, r, .82)
        k = N.mul(N.mask("rub"), N.add(.4, N.mul(n2, .8)))
        col = N.mix(N.mul(k, .85), col, (.014, .014, .015))
        r = N.lerp(k, r, .62)
        metal = N.mul(metal, N.mul(N.inv(N.mul(g_, .95)), N.mul(N.inv(rust), N.inv(N.mul(k, .9)))))
        sl = N.mask("slot")
        col = N.mix(sl, col, (.006, .006, .007))
        metal = N.mul(metal, N.inv(sl))
        oil = N.step(.66, .80, N.noise(1.0, 5, .6, 9))
        r = N.lerp(N.mul(oil, .7), r, .16)
        h = N.add(N.mul(n2, .00025), N.mul(n3, .00010))
        return dict(color=col, rough=r, height=h, metal=metal)
    build_ground(ID, t, shade, OUT_DIR, hollow=.50)


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
