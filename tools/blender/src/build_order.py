# needs: cyber
# needs: stone
# needs: home
# ============================================================================
#  BUILD ORDER  (id: build_order)   alien data shard, 30 cm
#  Slab of dark crystal, broken off at both ends, with orange alien script
#  running through it, gripped by a hand-made frame of blackened metal claws.
#  Bones: root, slab (lifts out of its frame)
# ============================================================================
ID = "build_order"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, T, Z0, H = .118, .034, .030, .300                                           # slab: across, thick, foot, height
FIRE = (1.0, .165, .012)


def glyph(d, x, y, s, g, v):
    """One sign: strokes on a small lattice, every stroke starts where the last one stopped."""
    P = [(int(g.integers(0, 3)), int(g.integers(0, 4)))]
    for _ in range(int(g.integers(3, 6))):
        a, b = P[-1]
        for _ in range(8):
            c = (int(np.clip(a + g.integers(-1, 2), 0, 2)), int(np.clip(b + g.integers(-2, 3), 0, 3)))
            if c != (a, b):
                break
        P.append(c)
    q = lambda p: (x + (p[0] - 1) * s * .36, y + (p[1] - 1.5) * s * .30)
    sd = d.path([q(p) for p in P]) - s * .046
    d.sink(sd, .0035, .0012), d.paint("glow", sd + s * .010, v, .0008)
    if g.random() < .45:
        c = q((int(g.integers(0, 3)), int(g.integers(0, 4))))
        dot = np.hypot(d.x - c[0], d.y - c[1]) - s * .095
        d.sink(dot, .0035, .0012), d.paint("glow", dot + s * .012, v, .0008)


def script(seed, side):
    """Columns of signs strung on lines of light that run the whole length of the slab."""
    def art(d):
        g = np.random.default_rng(seed)
        n = 3
        xs = [(-.029 + .029 * i) * K for i in range(n)]
        for i, x in enumerate(xs):
            wob = lambda y, i=i: .0022 * K * np.sin(y / K * 38 + i * 1.7) * (1 if i == 1 else .5)
            line = np.abs(d.x - x - wob(d.y)) - (.00080 if i % 2 else .00120) * K
            v = .75 + .25 * np.sin(d.y / K * 25 + i * 2)
            d.sink(line, .0028, .0010)
            d.m["glow"] = np.maximum(d.m.get("glow", 0), (d.cov(line, .0008) * v).astype(np.float32))
            y = -.125 * K + g.uniform(0, .012) * K
            while y < .122 * K:
                s = g.uniform(.0185, .0235) * K
                off = (.0128 if (int(round(y / K * 1000)) + i) % 2 else -.0128) * K
                if abs(x + off) < .0445 * K:
                    glyph(d, x + off, y, s, g, float(g.choice([1.0, 1.0, .75, .40, .12], p=[.45, .25, .18, .08, .04])))
                    link = d.path([(x, y), (x + off * .55, y)]) - .0005 * K
                    d.sink(link, .0025, .0010), d.paint("glow", link, .7)
                y += s * g.uniform(.62, .95)
        if side > 0:                                                          # the order itself: a ring with a claw in it
            cy = .018 * K
            r = np.hypot(d.x, d.y - cy)
            hole = r - .0285 * K
            for k in ("glow", "cut"):
                if k in d.m:
                    d.m[k] = d.m[k] * (1 - d.cov(hole, .001))
            d.sink(hole, .0045, .002)
            for rr, w, gaps in ((.0245, .0011, 3), (.0200, .0006, 5), (.0110, .0008, 0)):
                sd = np.abs(r - rr * K) - w * K
                if gaps:
                    a = np.arctan2(d.y - cy, d.x) * gaps / (2 * math.pi) + .1 * rr * 100
                    sd = np.maximum(sd, (.060 - np.abs(a - np.round(a))) * rr * K)
                d.sink(sd, .0030, .001), d.paint("glow", sd, 1.0, .0008)
            for k in range(3):
                a = rad(120 * k + 90)
                p = [(math.cos(a + o) * q * K, cy + math.sin(a + o) * q * K) for q, o in ((.0190, .30), (.0135, .05), (.0050, -.25), (.0015, .6))]
                sd = d.path(p) - .0011 * K
                d.sink(sd, .0030, .001), d.paint("glow", sd, 1.0, .0008)
    return art


def slab(M, S):
    b = "slab"
    g = np.random.default_rng(12)
    w, t = W / 2, T / 2
    sec = [(-w, -t * .35), (-w + .013, -t), (w - .013, -t), (w, -t * .30), (w, t * .35), (w - .013, t), (-w + .013, t), (-w, t * .30)]
    foot = [(x * .92, f * .8, Z0 + .012 * math.sin(i * 1.9) + .004) for i, (x, f) in enumerate(sec)]
    top = [(x * (.93 if x > 0 else .96), f * .85, Z0 + H - .052 + .046 * (x + w) / W + .010 * math.sin(i * 2.3)) for i, (x, f) in enumerate(sec)]
    peak = [(.030, .004, Z0 + H + .004), (.041, -.003, Z0 + H + .002), (.020, -.005, Z0 + H - .008)]
    splinter(M, [foot, [(x, f, Z0 + .020) for x, f in sec], [(x, f, Z0 + H - .058 + .030 * (x + w) / W) for x, f in sec], top, peak], "slabm", bev=.0022 * K, seed=3, bone=b, jit=.0)
    # polished faces that carry the writing
    for s, (r, seed) in {1: (X_, 5), -1: (-X_, 9)}.items():
        face(M, S, g3(0, s * (t - .0004), Z0 + .020 + .117), r, Z_, (W - .030) * K, .228 * K, "slabm", script(seed, s), .0010 * K, cut=.0060 * K, bone=b, bev=.0004 * K, step=.012 * K, lip=.0016 * K)
    # smaller crystals grown on the broken shoulder, chips lying at the foot
    for x, f, z, dx, dz, L, r in ((-.046, .006, Z0 + H - .062, -.35, 1, .046, .0085), (-.034, -.006, Z0 + H - .052, -.10, 1, .034, .0070), (-.055, -.004, Z0 + H - .078, -.75, .8, .030, .0060), (.051, .004, Z0 + .030, .9, -.35, .026, .0055)):
        shard(M, np.array(g3(x, f, z)), vec(dx, .15, dz), L * K, r * K, int(1000 * L), "slabm", b)
    for i, (x, f, s) in enumerate(((.070, .052, .016), (.094, .030, .010), (-.080, .056, .013), (.055, .070, .008))):
        chunk(M, (x, f, s * .32), (s, s * .7, s * .6), "slabm", 40 + i, cuts=1, planes=7, rough=.02, yaw=g.uniform(0, 360))


def claw(M, a, b, c, r0, r1, mat, bone=RT):
    """Tapering hook through three points."""
    P = [hermite([0, .5, 1], [list(a), list(b), list(c)], t) for t in np.linspace(0, 1, 9)]
    run(M, [tuple(p) for p in P], lambda t: r0 + (r1 - r0) * t ** 1.3, mat, 8, 0, bone)


def frame(M, S):
    """Blackened forgings: a foot, two uprights, four claws that hold the slab, wedges and wire."""
    w, t = W / 2, T / 2
    prism(M, [(-.088, 0), (.088, 0), (.092, .006), (.086, .016), (.060, .020), (.050, .028), (-.050, .028), (-.060, .020), (-.086, .016), (-.092, .006)], X_, Z_, .060, (0, -.030, 0), "forged", .0022, 2)
    for s in (-1, 1):
        for e in (-1, 1):                                                     # splayed feet
            k = -1 if s * e < 0 else 1
            prism(M, [(0, 0), (.036, 0), (.040, .004), (.034, .008), (0, .016)], unit(vec(s * .55, -e * .85, 0)), Z_, .015, (s * .066 + k * s * .0065, e * .026, 0), "forged", .0014, 1)
        x = s * (w + .0105)
        # upright: a bar that thickens at its joints
        for z0, z1, a, bb in ((.014, .062, .013, .026), (.062, .150, .0095, .020), (.150, .176, .013, .026), (.176, .236, .0085, .017)):
            box(M, (g3(x, 0, (z0 + z1) / 2), X_, BACK, Z_), (a * K, bb * K, (z1 - z0 + .002) * K), "forged", RT, .0020 * K, 2)
        for z in (.038, .163):
            turnpart(M, [(0, 0), (.0080, 0), (.0086, .0012), (.0086, .0034), (.0060, .0048), (0, .0052)], (x + s * .0062, 0, z), X_ * s, "worn", 8)
            for e in (-1, 1):                                                 # claws: round the edge, tips on the face
                claw(M, (x, e * .010, z), (x - s * .004, e * (t + .0100), z + .006 * e), (x - s * .0250, e * (t + .0030), z + .012 * e), .0072, .0016, "worn")
        claw(M, (x, 0, .230), (x + s * .004, .002, .262), (x - s * .012, .004, .288 if s > 0 else .276), .0070, .0012, "worn")
        # wire that ties it, twisted off
        for k in range(4):
            z = .100 + .0042 * k
            P = [(x + .0115 * math.cos(a) * s, .0135 * math.sin(a), z + .0036 * a / 6.283) for a in np.linspace(0, 6.283, 13)]
            run(M, P, .0011, "copper", 5, ends=(False, False))
        run(M, [(x + s * .0115, 0, .116), (x + s * .021, .004, .121), (x + s * .026, .008, .114)], .0011, "copper", 5, .003)
    # tag wired to the foot by whoever found it
    pan(M, S, .024, .0325, .0150, .040, .0165, "paperish", lambda d: (d.text("ORDER 0", 0, .0030 * K, .0046 * K, 0, "decal", .17), d.text("DO NOT READ ALOUD", 0, -.0036 * K, .0026 * K, 0, "decal", .16), d.scuffs(4, (.004 * K, .012 * K))), .0008, bev=.0002, step=.01, lip=.0006, tilt=8, spin=-7)
    run(M, [(.007, .0310, .0205), (.002, .0315, .0290), (.008, .0290, .0305), (.008, .0318, .0215)], .0006, "copper", 5, .002)
    # rivets and hammer marks along the foot
    for x in (-.074, -.030, .0, .074):
        turnpart(M, [(0, 0), (.0040, 0), (.0040, .0010), (.0026, .0024), (0, .0028)], (x, .030, .0085), MUZZLE, "worn", 10)


def build_build_order():
    def crystal(G):
        def fn(N):
            c = _Ch(N)
            n1, n2, n3 = N.noise(9, 5, .6, dist=.6), N.noise(40, 5, .6), N.noise(3.2, 4, .55, dist=1.2)
            flaw = N.math("POWER", N.sub(1, N.math("ABSOLUTE", N.mul(N.sub(N.noise(7, 4, .55, dist=1.1), .5), 2))), 52)
            col = N.mix(n1, (.007, .006, .009), (.030, .024, .032))
            col = N.mix(N.mul(flaw, .55), col, (.085, .066, .080))                                # old healed breaks deep in the glass
            col = N.mix(N.mul(N.mul(N.attr("wear"), N.step(.45, .70, n2)), .55), col, (.120, .098, .112))
            halo = c.glow
            em = N.mix(N.math("ADD", N.mul(flaw, .018), N.mul(N.step(.58, .85, n3), .022), clamp=True), (0, 0, 0), FIRE)
            em = N.mix(halo, em, N.mix(N.step(.70, 1.0, halo), FIRE, (1.0, .30, .040)))
            return dict(color=col, metal=.10, rough=N.add(.05, N.mul(n2, .10)), height=N.add(c.H, N.mul(n2, .0003)), emit=em, power=3.0, round=.0008)
        return fn

    def forged(base, hot):
        def make(G):
            def fn(N):
                n, h = N.noise(30, 5, .6), N.noise(75, 3, .5)
                dents = N.step(.42, .62, h)
                col = N.mix(n, base, tuple(q * .55 for q in base))
                col = N.mix(N.mul(N.attr("wear"), N.step(.3, .6, n)), col, hot)
                return dict(color=col, metal=.9, rough=N.add(.38, N.mul(n, .26)), height=N.add(N.mul(dents, .0016), N.mul(n, .0006)), round=.0012)
            return fn
        return make
    NATURE["slabm"] = crystal
    NATURE["forged"], NATURE["worn"] = forged((.060, .056, .058), (.34, .32, .31)), forged((.135, .122, .115), (.50, .47, .44))
    NATURE["copper"] = lambda G: lambda N: dict(color=N.mix(N.noise(200, 3), (.70, .32, .17), (.40, .17, .09)), rough=.40, metal=1.0, height=0.0, round=0)
    paints = {"paperish": ((.60, .55, .42), (.50, .45, .34))}
    R = build_place("Build Order", .185, {"order_all": lambda M, S: (slab(M, S), frame(M, S))}, [(RT, None, (0, 0, 0), (0, 0, .03)), ("slab", RT, (0, 0, Z0), (0, 0, Z0 + .2))], res=1700, use=("slabm", "forged", "worn", "copper"), paints=paints,
                    mark=(.045, .035, .030), wear=.004, dusty=.10, grime=.5)
    R["power"] = {"order_all": 1.5}
    return R


if __name__ == "__main__":
    finish(build_build_order(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
