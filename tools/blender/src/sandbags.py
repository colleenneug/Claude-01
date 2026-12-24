# ============================================================================
#  SANDBAG BARRIER  (id: sandbags)   cover, 3 m wide, chest-high
#  Cast concrete block with a bolted steel plate, sandbags stacked on top and
#  spilling over the ends; one bag is torn open. Bone: root
# ============================================================================
ID = "sandbags"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def bag(M, x, f, z, yaw=0, pitch=0, roll=0, seed=0, size=(.56, .33, .155), limp=0.0, mat="sack"):
    """One filled sack: sags between its neighbours, folded and stitched at the mouth, wrinkled near the ends."""
    X, F, Z = turn(yaw, pitch, roll)
    o = g3(x, f, z)
    a, b, c = (q / 2 for q in size)
    n, m = 16, 20
    g = np.random.default_rng(seed)
    ph = g.uniform(0, 6.28, 6)
    lump = g.uniform(-.10, .10, 4)
    rings = []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        s = np.sign(t) * abs(t) ** .80
        fat = max(.0, 1 - abs(s) ** 5.5) ** .5                                  # full in the middle, flat at the seams
        w = b * (.80 + .20 * fat) * (1 + lump[0] * math.sin(s * 3 + ph[0]))
        h = c * max(.07, fat) * (1 + lump[1] * math.sin(s * 4 + ph[1]) - limp * (.5 + .5 * s))
        ring = []
        for j in range(m):
            q = 2 * math.pi * j / m
            cq, sq = math.cos(q), math.sin(q)
            y = w * np.sign(cq) * abs(cq) ** .72
            k = h * np.sign(sq) * abs(sq) ** .80
            wr = .0085 * math.sin(q * 5 + ph[2] + s * 6) * abs(s) ** 1.5 * fat + .0060 * math.sin(q * 3 + ph[3]) * math.sin(s * 7 + ph[4]) + .0040 * math.sin(q * 2 + s * 13 + ph[5])
            sag_ = -.018 * (1 - s * s) * (1 if sq < 0 else .4)
            ring.append(o + (X * a * s + F * (y * (1 + wr * 6)) + Z * (k + wr + sag_ + c * .10)) * K)
        rings.append(ring)
    grid_tube(M, rings, mat, RT)
    for e in (-1, 1):                                                         # the folded hem and its string
        P = [o + (X * a * e * 1.005 + F * b * .80 * v + Z * (c * .10 + .004 * math.sin(v * 9 + ph[5]))) * K for v in np.linspace(-1, 1, 7)]
        grid_tube(M, rings_along(P, lambda i: [(u * K, v * K) for u, v in ((-.012, -.006), (.012, -.006), (.014, .006), (-.014, .006))]), mat, RT)


def block(M, S):
    prof = [(-.34, 0), (.34, 0), (.34, .14), (.24, .30), (.19, .74), (-.19, .74), (-.24, .30), (-.34, .14)]   # front/back profile of a road barrier
    prism(M, prof, MUZZLE, Z_, 2.96, (1.48, 0, 0), "concrete", .016, 2)
    slope = math.degrees(math.atan2(.05, .44))
    for s, look in ((1, "front"), (-1, "back")):
        pan(M, S, 0, s * .216, .52, 2.86, .39, "concrete", lambda d, s=s: (shutter(d, [("x", -.72), ("x", .74)], None, 2, 5), hazard(d, np.maximum(np.abs(d.y - .02 * K) - .10 * K, np.abs(np.abs(d.x) - 1.12 * K) - .26 * K), .20), d.runs([(d.rng.uniform(-.5, .5) * d.w, d.t / 2) for _ in range(12)], (.12 * K, .4 * K), .02 * K), hits(d, 16)), .006, look, bev=.004, step=.4, tilt=-slope if s > 0 else -slope)
        pan(M, S, 0, s * .345, .07, 2.86, .125, "concrete", lambda d: (shutter(d, [], None, 1, 3), hits(d, 3)), .005, look, bev=.004, step=.5)
    for x in (-.95, .95):                                                     # forklift slots, lifting loops
        for f in (-.345, .345):
            cube(M, x, f, .055, .30, .022, .085, "dark", .004)
        run(M, [(x - .07, 0, .70), (x - .07, 0, .82), (x + .07, 0, .82), (x + .07, 0, .70)], .011, "rusty", 8, .04)
    # steel plate bolted over the front
    X, F, Z = turn(0, 0, 0)
    pan(M, S, .05, .262, .53, 1.34, .52, "enamel", armour, .016, "front", bev=.005, cut=.05, tilt=-slope)
    for a in (-.56, 0, .56):
        for b in (-.20, .20):
            p = (.05 + a, .280 - b * .114, .53 + b)
            drum(M, p, at(0, 1, .114), .030, .008, "steel", 12, .002)
            bolts_on(M, [(p[0], p[1] + .007, p[2])], at(0, 1, .114), .019, .016)
    for a in (-.44, .52):                                                     # weld-on hooks
        run(M, [(a, .285, .74), (a, .34, .755), (a, .345, .70)], .009, "steel", 6, .02)


def hits(d, n):
    g = d.rng.uniform
    for _ in range(n):
        x, y, r = g(-.48, .48) * d.w, g(-.46, .46) * d.t, g(.012, .032) * K
        q = blotch(d, x, y, r)
        d.sink(q, .0040, r * .7)
        d.paint("thread", q, 1.0, .0020)
        d.paint("extra", d.disc(x, y, r * .5), .5, r)


def armour(d):
    d.text("DIV 04", -.21 * K, .05 * K, .125 * K, 0, "decal")
    hazard(d, d.box(.42 * K, .04 * K, .34 * K, .30 * K), .11)
    d.groove(np.abs(d.rim - .035 * K), .006 * K, .0008, .5)
    g = d.rng.uniform
    for _ in range(13):                                                       # bullets that did not go through
        x, y, r = g(-.46, .46) * d.w, g(-.42, .42) * d.t, g(.008, .015) * K
        d.sink(d.disc(x, y, r), .0030, r)
        d.raise_(np.abs(d.disc(x, y, r * 1.15)) - r * .12, .0010, .0010)
        d.paint("trim", d.disc(x, y, r * 1.5), 1.0, r * .6)
    d.scrapes(7, (.05 * K, .25 * K), (.001 * K, .003 * K))
    d.drips(8, .02 * K)
    d.dents(5, (.04 * K, .10 * K), .006 * K)


def bags(M, S):
    g = np.random.default_rng(4)
    k = 0
    for row, (z, n, off) in enumerate(((.815, 6, 0), (.940, 5, .24), (1.062, 6, .02), (1.180, 4, .20))):   # stacked like bricks
        W = .50
        for i in range(n):
            k += 1
            x = (i - (n - 1) / 2) * W + (off if row % 2 and n > 5 else 0) + g.uniform(-.02, .02) + (-.15 if row == 3 else 0)
            bag(M, x, g.uniform(-.025, .025), z, g.uniform(-7, 7), g.uniform(-4, 4), g.uniform(-3, 3), k, limp=.1, mat="sack" if (k * 7) % 5 else "sack2")
    # a second skin of bags against the ends and the back foot
    for i, (x, f, z, y) in enumerate(((1.52, .05, .09, 82), (1.60, -.32, .09, 12), (1.50, .02, .225, 95), (1.55, .10, .35, 78), (-1.50, .10, .09, 98), (-1.58, .36, .08, 40), (-1.49, .04, .22, 85), (.85, .56, .08, 6), (1.38, .50, .08, -24), (.98, .53, .205, -10), (-.75, -.52, .08, 3), (-.22, -.55, .08, -8), (-.50, -.50, .205, 7), (-1.22, -.50, .08, 16))):
        bag(M, x, f, z, y, g.uniform(-5, 5), g.uniform(-5, 5), 50 + i, limp=.15, mat="sack2" if i % 4 == 1 else "sack")
    # torn bag: sand running out
    bag(M, -.62, .54, .07, -14, 4, 8, 90, (.52, .32, .11), .45, "sack2")
    for x, f, h, r, s in ((-.98, .66, .10, .30, 1), (-1.15, .72, .05, .22, 2), (-.80, .76, .045, .20, 3)):
        chunk(M, (x, f, h * .25), (r * 2, r * 1.5, h * 1.6), "soil", s, 5, 0, .10)
    scatter(M, 30, lambda g: (g.uniform(-1.6, 1.6), g.choice([-1, 1]) * g.uniform(.45, .80), .012), (.02, .06), ("concrete",), 8, .7, 7, 1)
    # shell cases by the firing step, a canteen-sized tin
    for i in range(16):
        x, f = g.uniform(-.9, .9), -g.uniform(.45, .95)
        turnpart(M, [(.006, 0), (.006, .034), (.0045, .037), (.0045, .044)], (x, f, .008), unit(at(g.uniform(-1, 1), g.uniform(-1, 1), .05)), "case", 7)


def build_sandbags():
    sack = dict(sack=((.150, .115, .068), (.245, .195, .122), (.10, .09, .06)), sack2=((.092, .098, .058), (.155, .158, .098), (.07, .07, .05)))
    return build_place("Sandbag Barrier", 1.65, {"bag_block": block, "bag_sacks": bags}, res=1250, use=("concrete", "soil", "rusty"), cloths=sack, paints={"case": ((.52, .33, .10), (.40, .24, .07))},
                       paint=((.160, .175, .110), (.120, .135, .082)), aged=(.26, .27, .19), accent=((.640, .390, .030), (.520, .300, .022)), mark=(.62, .60, .52), wear=.02, grime=1.0, dust=.40, streak=(.5, (.20, .10, .05)), dusty=.55, soil=((.330, .255, .165), (.430, .345, .235), (.23, .17, .11)))


if __name__ == "__main__":
    finish(build_sandbags(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
