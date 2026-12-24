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


BIG, MID, SMALL = Cleft(-7, 7, 0, 10, 1.25, 3.4, .36, .20, 5), Cleft(-7, 7, 0, 10, .62, 1.25, .11, .20, 6, .3), Cleft(-7, 7, 0, 10, .26, .42, .032, .20, 7, .3)
CREVASSES = [(-3.35, 1.7, .30, 0), (-.9, 1.1, .16, 2.4), (2.55, 2.3, .34, 0), (4.35, 1.0, .18, 1.2), (-5.4, .8, .14, 3.0)]   # where, how deep, how wide, from which height


def relief(P):
    """How far the ice stands out at (x, z)."""
    x, z = P[:, 0], P[:, 1]
    q = np.stack([x * .35, z * .16, np.zeros(len(P))], 1)
    d = np.array([front(v) for v in x]) - .055 * z + .30 * fbm(q, 3, 3) + BIG(P) + MID(P) + SMALL(P)
    for c, deep, w, low in CREVASSES:
        wander = c + .22 * np.sin(z * .55 + c) + .09 * np.sin(z * 1.7 + 2 * c) + .05 * np.sign(np.sin(z * 2.3 + c * 3))
        k = np.clip(1 - np.abs(x - wander) / (w * (1 + .10 * z)), 0, 1)
        d -= deep * np.sqrt(k) * np.clip((z - low) / .8, 0, 1)
    d += .38 * np.exp(-(z / .9) ** 2)
    layer = np.sin(z * 5.2 + .9 * np.sin(x * .7))                               # softer summers melted back into fine ledges
    return np.maximum(d - .035 * np.clip(layer * 3 - 1.6, 0, 1), -2.70 + .05 * np.sin(x * 9 + z * 5))      # the deepest cleft still has ice behind it


TOPS = Cleft(-7, 7, 0, 1, 1.0, 3, .34, .06, 12, .1)


def rim_(x):
    return crown(x) + float(TOPS(np.array([(x, .5)]))[0])


def ice_(M, S):
    face_wall(M, -6.85, 6.95, rim_, relief, -3.2, .118, "ice")
    g = np.random.default_rng(23)
    for i, (x, f, h, lx, lf, r) in enumerate(((-3.9, -1.2, 2.0, -.10, .10, .75), (-1.9, -.9, 1.5, .10, .14, .55), (1.75, -1.3, 1.9, .06, .02, .80), (3.4, -1.0, 1.3, .16, .10, .55), (5.6, -1.4, 1.5, .12, .05, .7))):
        a = np.sort(g.uniform(0, 1.0, 6) + np.arange(6)) * math.pi / 3            # towers about to fall
        poly = np.array([(x + r * g.uniform(.75, 1.15) * math.cos(q), f + front(x) + .8 * r * g.uniform(.75, 1.15) * math.sin(q)) for q in a])
        z = rim_(x) - .5
        serac(M, poly, z, z + h, 60 + i, "ice", .35, (lx, lf), gap=0, piece=(.9, 1.6))


def rock_(M, S):
    """The mountain coming through: a buttress on the left, a rib on the right, the bed underneath."""
    strata(M, lambda a, o, z: (-7.2 + a, o, z), 3.3, beds_between(0, 5.6, .85, 5), "rock", lambda a, z: front(-7.2 + a) + 1.05 - .17 * z + .40 * math.sin(a * 1.4 + z * .4) - 1.0 * max(0, a - 2.1) ** 1.5, 2.2, (.6, 2.2), .22, .12, .2, lambda a: .42 * a, .06, 7, cell=.28, back=True)
    strata(M, lambda a, o, z: (3.4 + a, o, z), 3.7, beds_between(0, 3.0, .75, 6), "rock", lambda a, z: front(3.4 + a) + 1.0 - .26 * z + .35 * math.sin(a * 1.9 + 1) - 1.0 * max(0, .8 - a), 2.0, (.6, 2.2), .22, .12, .2, lambda a: -.16 * a, .06, 9, cell=.28, back=True)
    strata(M, lambda a, o, z: (-4.0 + a, o, z), 7.8, beds_between(0, 1.15, .6, 8), "rock", lambda a, z: front(-4.0 + a) * .6 + .55 - .3 * z + .4 * math.sin(a * 1.2), 1.6, (.6, 2.2), .24, .12, .2, lambda a: .05 * math.sin(a), .14, 10, cell=.30, back=True)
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


def snow_(M, S):
    g = np.random.default_rng(5)
    xs = np.linspace(-6.95, 7.05, 72)
    edge = lambda x: float(relief(np.array([(x, rim_(x) - .05)]))[0])
    soft = lambda f, x, w=.5: float(np.mean([f(x + w * k) for k in np.linspace(-1, 1, 9)]))
    top = lambda x: soft(rim_, float(np.clip(x, -6.8, 6.9))) - .05
    snowcap(M, lambda x: soft(edge, float(np.clip(x, -6.8, 6.9)), .35), lambda x: -3.35, top, xs, .55, .34, seed=5, skirt=.62)
    pts = []
    for x in np.arange(-6.7, 6.8, .085):                                      # icicles: under the cornice and off every ledge that sticks out
        if g.uniform() < .55:
            z = rim_(x) - .10 - .1 * g.uniform()
            pts.append((x, edge(x) + .10, z))
    icicles(M, pts, (.15, 1.10), .030, seed=20)
    P = np.array([(g.uniform(-6.6, 6.7), 0) for _ in range(2600)])
    P[:, 1] = [g.uniform(1.0, rim_(x) - .8) for x in P[:, 0]]
    d, u = relief(P), relief(P - (0, .16))
    ledge = [(p[0], q - .015, p[1]) for p, q, v in zip(P, d, u) if q - v > .11]
    icicles(M, ledge[:260], (.10, .55), .020, seed=21)
    hi = lambda x, f: max(.02, .10 + 1.25 * math.exp(-((f - .5) / 1.05) ** 2) * (.50 + .50 * math.sin(x * .9 + 2)) + .32 * fbm(np.array([[x * .7, f * .7, 0]], float), 4, 3)[0] + .05 * fbm(np.array([[x * 3, f * 3, 0]], float), 3, 4)[0]) * max(.0, 1 - max(0, (f - 3.4) / 1.6)) ** .8
    out = lambda u, v: (-7.3 + 14.5 * u, -1.0 + (5.3 + .5 * math.sin(u * 9) + .3 * math.sin(u * 23)) * v)
    field(M, -7, 7, -1, 4, hi, "snow", 74, 34, base=-.10, edge=out)
    for x0, x1, z, k in ((-7.1, -4.5, lambda x: 5.6 + .42 * (x + 7.2), 1), (4.0, 7.0, lambda x: 3.0 - .16 * (x - 3.4), 2)):        # and on the rock
        xs = np.linspace(x0, x1, 22)
        snowcap(M, lambda x: front(x) + (.12 if k == 1 else .30), lambda x: -1.3, z, xs, .22, .12, seed=5 + k)


def build_ice_cliff():
    return build_place("Ice Cliff", 7.6, {"glacier_ice": ice_, "glacier_rock": lambda M, S: (rock_(M, S), foot(M, S)), "glacier_snow": snow_}, None, res=520, use=("rock", "ice", "snow"),
                       rock=((.036, .039, .046), (.088, .092, .102), (.016, .018, .022)), strata=.6, cap=(.84, .88, .92), icec=((.300, .540, .690), (.610, .785, .870), (.012, .130, .310)))


if __name__ == "__main__":
    finish(build_ice_cliff(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
