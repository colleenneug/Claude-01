# ============================================================================
#  ICE CLIFF OF GLACIUS  (id: ice_cliff)   14 m wide, 10 m tall
#  The broken end of a glacier: towers of blue-white ice split along flat
#  faces, deep blue in the cracks between them, black rock where it has scraped
#  the mountain bare, packed snow on every top, icicles, fallen blocks. Bone: root
# ============================================================================
# needs: stone
ID = "ice_cliff"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def front(x):
    """Plan of the cliff: a bulge, a bay, another bulge."""
    return .60 * math.sin(x * .62 + .9) + .40 * math.sin(x * 1.45) - .035 * x * x


def crown(x):
    """Height of the ice."""
    return float(np.interp(x, [-7, -5.2, -3.6, -2.4, -1.4, .2, 1.6, 2.7, 3.6, 5.2, 7], [5.6, 7.0, 8.6, 7.2, 9.0, 9.7, 9.2, 7.4, 6.9, 5.9, 4.4]))


def ice_(M, S):
    g = np.random.default_rng(23)
    P = []
    for _ in range(4000):                                                     # plan of the towers: narrow slabs at the front, thicker behind
        p = np.array((g.uniform(-6.9, 6.9), g.uniform(-3.4, .5)))
        r = .62 + .22 * max(0, -p[1] - .6)
        if all(np.hypot((p[0] - q[0]) * 1.0, (p[1] - q[1]) * .85) > r for q in P):
            P.append(p)
    M.tops = []
    for i, (p, poly) in enumerate(zip(P, cells(P, (-7.05, 7.05, -3.7, .75)))):
        if len(poly) < 3:
            continue
        c = poly.mean(0)
        fr = front(c[0])
        if c[1] > fr - .05:
            continue
        deep = fr - c[1]
        split = min(abs(c[0] + 2.35), abs(c[0] - 2.75) * 1.05)                  # two clefts run right in
        if split < .50 and deep < 1.9:
            continue
        top = crown(c[0]) - max(0, .95 - deep) * g.uniform(.4, 2.6) + g.normal(0, .42) - (2.4 if g.uniform() < .10 else 0)
        spire = g.uniform(.45, .75) if g.uniform() < .24 else 0
        ring, z = serac(M, poly, -.1, max(1.6, top), 100 + i, "ice", spire, (g.normal(0, .014), -.030 + g.normal(0, .018)), gap=g.uniform(.03, .10))
        M.tops.append((ring, z, spire, deep))
    for i in range(70):                                                       # slivers still hanging in the joints
        x = g.uniform(-6.6, 6.7)
        z = g.uniform(.4, crown(x) - 1.4)
        w, h, f = g.uniform(.16, .42), g.uniform(.5, 1.7), front(x) - .035 * z - g.uniform(.02, .32)
        a = [(x + w * u, f + w * v * .8, z + h * t) for t, k in ((0, .4), (.25, 1), (.8, .8), (1, .2)) for u, v in ((-k, -k), (k, -k), (.7 * k, .6 * k), (-.6 * k, .7 * k))]
        splinter(M, [a], "ice", .016, 700 + i, jit=.04)


def rock_(M, S):
    """The mountain coming through: a buttress on the left, a rib on the right, the bed underneath."""
    strata(M, lambda a, o, z: (-7.2 + a, o, z), 3.3, beds_between(0, 5.6, .85, 5), "rock", lambda a, z: front(-7.2 + a) + 1.05 - .17 * z + .40 * math.sin(a * 1.4 + z * .4) - 1.0 * max(0, a - 2.1) ** 1.5, 2.2, (.6, 2.2), .22, .12, .2, lambda a: .42 * a, .06, 7, cell=.28)
    strata(M, lambda a, o, z: (3.4 + a, o, z), 3.7, beds_between(0, 3.0, .75, 6), "rock", lambda a, z: front(3.4 + a) + 1.0 - .26 * z + .35 * math.sin(a * 1.9 + 1) - 1.0 * max(0, .8 - a), 2.0, (.6, 2.2), .22, .12, .2, lambda a: -.16 * a, .06, 9, cell=.28)
    strata(M, lambda a, o, z: (-4.0 + a, o, z), 7.8, beds_between(0, 1.15, .6, 8), "rock", lambda a, z: front(-4.0 + a) * .6 + .55 - .3 * z + .4 * math.sin(a * 1.2), 1.6, (.6, 2.2), .24, .12, .2, lambda a: .05 * math.sin(a), .14, 10, cell=.30)
    g = np.random.default_rng(3)
    for i in range(20):
        x = g.uniform(-6.8, 6.8)
        s = g.uniform(.25, 1.05)
        boulder(M, (x, 1.3 + abs(g.normal(0, .8)), s * .30), s, 40 + i)


def foot(M, S):
    g = np.random.default_rng(8)
    for i in range(44):                                                       # what has come down
        x = g.uniform(-6.4, 6.6)
        s = .20 + 1.25 * g.uniform() ** 2.2
        f = 1.0 + abs(g.normal(0, 1.0)) * (1.25 if s < .6 else .75)
        q = place((x, f, s * .10), g.uniform(0, 360), g.uniform(-28, 28), g.uniform(-28, 28))
        w, l, h = s * g.uniform(.4, .65), s * g.uniform(.35, .55), s * g.uniform(.6, 1.1)
        splinter(M, [[q(w * u * k, l * v * k, h * t) for u, v in ((-1, -1), (.2, -1.1), (1, -.8), (1.1, .5), (.3, 1), (-1, .9))] for t, k in ((0, .8), (.4, 1), (1, .62))], "ice", .020, 60 + i, jit=.10 * s)
    talus(M, 80, lambda g: (g.uniform(-6.8, 6.8), g.uniform(1.0, 4.2), .10), (.05, .24), "ice", 11)


def snow_(M, S, tops):
    g = np.random.default_rng(5)
    for i, (ring, z, spire, deep) in enumerate(tops):
        if spire and g.uniform() < .8:
            continue
        t = g.uniform(.12, .34) + .10 * min(1, deep)
        crust(M, ring, z + t, t + .10, "snow", -.07, 900 + i, step=.15, curl=-.13, rough=.09, jag=.05, under=.10)
        if deep < 1.3:                                                        # icicles along the front of each cap
            c = ring.mean(0)
            pts = []
            for a, b in zip(ring, np.roll(ring, -1, 0)):
                m = (a + b) / 2
                if (m - c)[1] > .08:
                    for k in np.arange(.05, 1, .11 / max(.12, np.linalg.norm(b - a))):
                        if g.uniform() < .72:
                            q = a + (b - a) * k
                            q = c + (q - c) * (1 + .05 / np.linalg.norm(q - c))
                            pts.append((q[0], q[1], z + g.uniform(-.06, .02)))
            if pts:
                icicles(M, pts, (.14, .85), .026, seed=20 + i)
    hi = lambda x, f: max(.02, .10 + 1.25 * math.exp(-((f - .5) / 1.05) ** 2) * (.50 + .50 * math.sin(x * .9 + 2)) + .32 * fbm(np.array([[x * .7, f * .7, 0]], float), 4, 3)[0] + .05 * fbm(np.array([[x * 3, f * 3, 0]], float), 3, 4)[0]) * max(.0, 1 - max(0, (f - 3.4) / 1.6)) ** .8
    out = lambda u, v: (-7.3 + 14.5 * u, -1.0 + (5.3 + .5 * math.sin(u * 9) + .3 * math.sin(u * 23)) * v)
    field(M, -7, 7, -1, 4, hi, "snow", 74, 34, base=-.10, edge=out)
    for x0, x1, z, k in ((-7.1, -4.5, lambda x: 5.6 + .42 * (x + 7.2), 1), (4.0, 7.0, lambda x: 3.0 - .16 * (x - 3.4), 2)):        # and on the rock
        xs = np.linspace(x0, x1, 22)
        snowcap(M, lambda x: front(x) + (.12 if k == 1 else .30), lambda x: -1.3, z, xs, .22, .12, seed=5 + k)


def build_ice_cliff():
    keep = []

    def ice(M, S):
        ice_(M, S)
        keep.extend(M.tops)
    return build_place("Ice Cliff", 7.6, {"glacier_ice": ice, "glacier_rock": lambda M, S: (rock_(M, S), foot(M, S)), "glacier_snow": lambda M, S: snow_(M, S, keep)}, None, res=520, use=("rock", "ice", "snow"),
                       rock=((.036, .039, .046), (.088, .092, .102), (.016, .018, .022)), strata=.6, cap=(.84, .88, .92), icec=((.42, .63, .75), (.72, .85, .91), (.022, .165, .345)))


if __name__ == "__main__":
    finish(build_ice_cliff(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
