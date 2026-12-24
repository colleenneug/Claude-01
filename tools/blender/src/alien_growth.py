# ============================================================================
#  ALIEN GROWTH ON A WALL  (id: alien_growth)   4 m wide, 3 m tall
#  An ordinary concrete corridor wall with a lamp, a sign and a fuse box, half
#  swallowed by blue-black ribs and cables, glowing veins and crystal spikes.
#  Bones: root, heart (beats)
# ============================================================================
# needs: cyber
ID = "alien_growth"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
H = 3.0
HEART = (.62, .30, 1.18)


def human(M, S):
    """What people built, and what is left of it."""
    def art(d):
        shutter(d, [("y", .55), ("x", -.68), ("x", .68)], (1.33, .8), 7, 6)
        d.paint("accent", np.abs(d.y + .56 * K) - .040 * K, .9)
        d.text("SECTOR 7", -1.02 * K, .92 * K, .20 * K, 0, "decal", .20)
        d.text("KEEP CLEAR", -1.25 * K, -.70 * K, .070 * K, 0, "decal", .20)
        g = d.rng.uniform
        d.scorch(.75 * K, -.2 * K, .95 * K, .75, 0)
        weep(d, "stain", [(g(-1.9, 1.9), 1.45) for _ in range(12)], (.5, 1.6), (.02, .08), .7)
        for a in np.linspace(0, 6.28, 14)[:-1]:                               # cracks running out from where it broke through
            r0, r1 = g(.55, .8), g(1.0, 1.75)
            pts = [((.62 + math.cos(a + .10 * math.sin(k * 3 + a)) * (r0 + (r1 - r0) * k) + g(-.03, .03)) * K, (-.32 + math.sin(a + .10 * math.sin(k * 3 + a)) * (r0 + (r1 - r0) * k) + g(-.03, .03)) * K) for k in np.linspace(0, 1, 7)]
            q = d.path(pts)
            d.groove(q, .007 * K, .0050, .9)
            d.paint("thread", q - g(.010, .022) * K, .9, .010 * K)
    pan(M, S, 0, -.11, H / 2, 3.996, H - .004, "concrete", art, .11, bev=.012, step=.35)
    cube(M, 0, -.17, H / 2, 3.99, .14, H - .02, "concrete", .012)

    def rear(d):                                                              # the room next door: it has begun to come through here too (x runs the other way)
        shutter(d, [("y", -.38), ("y", .56), ("x", -.98), ("x", .34)], (1.33, .8), 5, 5)
        g = d.rng.uniform
        weep(d, "stain", [(g(-1.9, 1.9), 1.45) for _ in range(9)], (.4, 1.5), (.02, .08), .6)
        d.text("B-07", 1.30 * K, .95 * K, .26 * K, 0, "decal", .20)
        d.scorch(-.62 * K, -.32 * K, .60 * K, .70, 0)
        for a in np.linspace(0, 6.28, 12)[:-1]:
            r1 = g(.7, 1.5)
            q = d.path([((-.62 + math.cos(a + .12 * math.sin(k * 3 + a)) * r1 * k + g(-.03, .03)) * K, (-.32 + math.sin(a + .12 * math.sin(k * 3 + a)) * r1 * k + g(-.03, .03)) * K) for k in np.linspace(.08, 1, 8)])
            d.groove(q, .009 * K, .0060, .9)
        d.scuffs(9, (.10 * K, .5 * K))
    pan(M, S, 0, -.237, H / 2, 3.98, H - .03, "concrete", rear, .035, "back", bev=.010, step=.35)
    pan(M, S, 0, -.02, .09, 3.99, .18, "concrete", lambda d: shutter(d, [], None, 1, 4), .06, bev=.012, step=.5)
    # pipes along the top, one torn down by the growth
    for z, r in ((2.80, .045), (2.67, .030)):
        run(M, [(-1.99, .09, z), (.35, .09, z), (.62, .16, z - .10), (.80, .33, z - .42)], r, "blue" if r > .04 else "rusty", 12, .12)
        for x in (-1.6, -.6):
            cube(M, x, .05, z, .05, .12, r * 2.6, "steel", .004)
    for x in (-1.1, -.1):
        flange(M, (x, .09, 2.80), X_, .045, "steel", .05, 6, seg=14)
    # lamp in a cage, cracked and leaning
    q = place((-.32, .03, 2.20), 0, 0, -14)
    box(M, (g3(*q(0, .02, 0)), q.X, q.F, q.Z), (.36 * K, .07 * K, .15 * K), "enamel", RT, .012 * K, 2)
    box(M, (g3(*q(0, .075, 0)), q.X, q.F, q.Z), (.28 * K, .060 * K, .09 * K), "warm", RT, .016 * K, 2)
    for a in (-.10, 0, .10):
        run(M, [q(a, .05, -.075), q(a, .125, -.055), q(a, .125, .055), q(a, .05, .075)], .006, "steel", 6, .02)
    run(M, [q(-.18, .03, 0), q(-.26, .03, .02), (-.66, .03, 2.40), (-.66, .03, 2.62)], .012, "dark", 7, .05)
    # fuse box forced open, wires pulled out
    x, z = -1.45, 1.36
    cube(M, x, .07, z, .44, .14, .62, "enamel", .010, 2)
    pan(M, S, x, .141, z, .38, .56, "dark", lambda d: ([d.sink(d.box((i - 1) * .10 * K, (.16 - .16 * j) * K, .07 * K, .11 * K, 0, .006 * K), .004, .001) for i in range(3) for j in range(3)], d.scorch(.05 * K, -.08 * K, .16 * K, .9, 0)), .003, bev=.002)
    for i in range(3):
        for j in range(3):
            cube(M, x - .10 + .10 * i, .152, z + .16 - .16 * j, .040, .024, .070, "red_" if (i + j) % 4 == 0 else "steel", .004)
    D = Hung((x - .22, .145, z - .31), X_, MUZZLE, 118)
    D.flat(M, S, .22, .010, .31, .43, .61, "enamel", lambda d: (skin(.4)(d), warn(d, 0, .10, .16, "accent"), d.text("400 V", 0, -.10 * K, .060 * K, 0, "decal"), flake(d, .2, .2)), .014)
    D.flat(M, S, .22, -.004, .31, .43, .61, "enamel", None, .010, back=True)
    for i in range(6):
        run(M, [(x + .12 - .05 * i, .16, z - .10), (x + .10 - .05 * i, .24, z - .20 - .02 * i), (x + .14 - .06 * i, .20, z - .46 - .05 * i), (x + .10 - .04 * i, .17 + .02 * i, z - .56 - .04 * i)], .0055, ("red_", "yellow_", "hose")[i % 3], 5, .04)


def growth(M, S):
    hx, hf, hz = HEART
    A = [Strand([(1.98, .16, .10, .25), (1.55, .22, .42, .25), (1.05, .26, .80, .23), (hx, .24, hz, .22), (.18, .20, 1.72, .17), (-.28, .15, 2.30, .13), (-.62, .10, 2.86, .08)]),
         Strand([(1.99, .14, 2.30, .19), (1.62, .20, 2.06, .19), (1.18, .22, 1.62, .18), (hx + .05, .22, hz + .04, .18)]),
         Strand([(hx, .22, hz, .19), (.22, .20, .88, .16), (-.35, .17, .66, .13), (-.92, .12, .62, .095), (-1.42, .07, .78, .05)]),
         Strand([(1.32, .16, 1.76, .13), (1.10, .17, 2.22, .12), (1.18, .14, 2.62, .10), (1.05, .10, 2.98, .07)]),
         Strand([(.95, .20, .74, .15), (.62, .18, .40, .13), (.20, .13, .16, .11), (.02, .10, -.0, .10)]),
         Strand([(.05, .17, 1.92, .10), (-.42, .13, 1.80, .085), (-.86, .10, 1.98, .065), (-1.18, .06, 2.32, .04)])]
    hi = webbing(M, A, -2, 2, 0, H, 104, 78)
    land = lambda x, f, z: (x, hi(x, z) - .02, z) if -1.97 < x < 1.97 and .03 < z < H - .03 else None
    for i, s in enumerate(A):
        core_of(M, s, seg=18)
        armour(M, s, (.24, .22, .20, .17, .20, .15)[i], seed=11 + i, thorns=(3, 3, 4, 4, 0, 4)[i], span=78, t=(0, .97) if i != 1 else (0, .90))
    grip(M, A[0], (.08, .19, .30, .41, .60, .70, .79, .87, .94), 2.3, land, seed=1)
    grip(M, A[1], (.10, .28, .46, .64), 2.3, land, seed=2)
    grip(M, A[2], (.20, .36, .50, .63, .75, .86), 2.5, land, seed=3)
    grip(M, A[3], (.25, .48, .70, .90), 2.5, land, seed=4)
    grip(M, A[4], (.40, .66), 2.4, land, seed=5)
    grip(M, A[5], (.30, .50, .70, .88), 2.6, land, seed=6)
    on = lambda x, z: (x, hi(x, z) + .006, z)
    inside = lambda x, z: -1.95 < x < 1.95 and .03 < z < H - .05
    for i, (s, t, side) in enumerate([(s, t, k) for s in A for t in (.34, .97) for k in (-1, 1)]):     # veins feel their way across the bare wall
        p, d = s.C(t, 0), s.axis(t)
        a = math.degrees(math.atan2(d[2], d[0])) + side * (70 - 45 * (t > .9))
        o = s.r(t) * 1.1
        vein_tree(M, (p[0] / K + o * math.cos(rad(a)), p[2] / K + o * math.sin(rad(a))), a, .55 + 1.7 * s.r(t), .0060 + .010 * s.r(t), on, 40 + i, inside=inside, forks=2 if s.r(t) < .15 else 1)
    for i, (x, z, n, c) in enumerate(((1.50, 1.12, .52, 6), (.30, 1.30, .30, 5), (1.78, 2.72, .36, 5), (-.05, .36, .34, 5), (-.30, 2.66, .24, 4), (1.30, .22, .40, 5), (-1.02, .86, .20, 4), (-.62, 1.64, .18, 3), (.72, 2.12, .26, 4))):
        cluster(M, (x, hi(x, z) - .02, z), (.15 * math.sin(i * 3), 1, .10 + .2 * math.cos(i * 2)), c, n, 60 + i)
    behind = lambda x, z: (x, -.274, z)                                       # and its first veins and crystals on the far side of the wall
    for i, (a, L) in enumerate(((20, .85), (75, .70), (135, 1.05), (190, 1.25), (250, .75), (310, .80))):
        vein_tree(M, (hx + .12 * math.cos(rad(a)), hz + .12 * math.sin(rad(a))), a, L, .013, behind, 90 + i, inside=lambda x, z: -1.92 < x < 1.92 and .05 < z < H - .08)
    for i, (dx, dz, n) in enumerate(((0, 0, .34), (.26, .20, .20), (-.24, .13, .24), (.08, -.28, .22), (-.42, -.22, .15))):
        cluster(M, (hx + dx, -.255, hz + dz), (.25 * math.sin(i * 2.2), -1, .12), (7, 4, 5, 4, 3)[i], n, 80 + i)
    # cables that plug the growth into the building
    hoses(M, [(1.95, .30, 1.60), (1.50, .44, 1.30), (1.10, .46, 1.28), (hx + .30, .46, hz + .04)], 4, .026, 1, .05, light=.5)
    hoses(M, [(hx - .26, .46, hz + .12), (.18, .42, 1.42), (-.10, .30, 1.86), (-.06, .22, 2.40), (.30, .20, 2.74), (.80, .24, 2.60)], 3, .021, 2, .04)
    hoses(M, [(hx, .46, hz - .30), (.52, .46, .72), (.85, .38, .34), (1.50, .30, .16), (1.96, .26, .30)], 4, .024, 3, .05, light=.5)
    hoses(M, [(-.36, .27, .76), (-.70, .28, 1.02), (-1.12, .24, 1.04), (-1.36, .16, 1.22)], 3, .014, 4, .025)


def heart(M, S):
    """The knot where all strands meet: a pod with light inside, held by five claws."""
    hx, hf, hz = HEART
    c = np.array((hx, .47, hz))
    B = 1.42
    s = Limb([(k, tuple(g3(*(c + (0, f * B, 0)))), a * B * K, b * B * K, b * B * K, 2.0) for k, f, a, b in ((0, -.16, .10, .10), (.3, -.05, .215, .235), (.65, .06, .185, .205), (1, .17, .03, .04))], front=(0, 0, 1))
    s.fixed = True
    solid(M, s, 0, 1, 14, "plasma", "heart", 26, off=-.012 * K)
    for i in range(6):
        u = 60 * i + 12
        plate(M, s, (.06, .90), (u - 21, u + 21), .0, .026 * K, "shell" if i % 2 else "deep", "heart", bev=.004, step=.05 * K, lip=.007, eb=(.5,), U0=[(0, u - 25), (.4, u - 19), (.8, u - 9), (1, u - 2)], U1=[(0, u + 25), (.4, u + 19), (.8, u + 9), (1, u + 2)],
              h=lambda y, x: .030 * K * max(0.0, 1 - abs(2 * x - 1) / .5) * math.sin(math.pi * y), art=art_shell(.0060, .0030, songs=[dict(pts=[(-.3, -.7), (-.1, 0), (-.2, .5)], lines=3, gap=.005, notes=4, lit=2, fan=.6)], lit=[[(0, -.6), (0, .4)]]), seed=90 + i)
    for i in range(5):
        a = rad(72 * i + 48)
        d, e = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
        P = [c + (d * .30 + (0, -.24, 0)) * B, c + (d * .36 + (0, .02, 0)) * B, c + (d * .30 + (0, .20, 0) + e * .05) * B, c + (d * .15 + (0, .30, 0) + e * .09) * B]
        horn(M, [(k, tuple(g3(*p)), w * .55 * K, w * K, w * K) for k, p, w in zip((0, .35, .70, 1), P, (.075, .066, .040, .004))], "xsteel", RT, 10, 14, front=(d[0], 0, d[2]))


def debris(M, S):
    g = np.random.default_rng(6)
    scatter(M, 46, lambda g: (g.normal(.8, .55), .16 + abs(g.normal(0, .20)), .02), (.03, .20), ("concrete",), 8)
    for i in range(3):
        slabpiece(M, (.30 + .62 * i, .28 + .10 * (i % 2), .06), .34, .24, .07, "concrete", 60 + i, 40 * i, 12, -14, 7, rebar=2)
    for i in range(9):                                                        # bars of the wall laid bare
        a = rad(40 * i)
        x, z = .62 + .62 * math.cos(a), 1.18 + .60 * math.sin(a)
        run(M, [(x, .0, z), (x + .05 * math.cos(a), .10, z + .05 * math.sin(a)), (x + .16 * math.cos(a + .5), .20, z + .16 * math.sin(a + .5))], .009, "rusty", 6, .04)


def build_alien_growth():
    bones = [(RT, None, (0, 0, 0), (0, 0, .5)), ("heart", RT, (HEART[0], .30, HEART[2]), (HEART[0], .60, HEART[2]))]
    R = build_place("Alien Growth", 2.0, {"growth_wall": lambda M, S: (human(M, S), debris(M, S)), "growth_body": lambda M, S: (growth(M, S), heart(M, S))}, bones, res=1300, use=("concrete", "rusty"), paints=CRADLE_PAINT, alien=dict(scale=1.1, gem=((.012, .008, .026), (.060, .032, .115), (.330, .200, .620), .17)),
                    paint=((.40, .42, .41), (.31, .33, .32)), second=((.080, .115, .130), (.055, .082, .095)), mark=(.055, .058, .062), accent=((.54, .34, .03), (.42, .26, .02)), concrete=((.215, .212, .205), (.310, .305, .292), (.100, .097, .090)), wear=.010)
    R["power"] = {"growth_wall": 2.6, "growth_body": 2.0}                       # bright, but the runes and veins stay readable
    return R


if __name__ == "__main__":
    finish(build_alien_growth(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
