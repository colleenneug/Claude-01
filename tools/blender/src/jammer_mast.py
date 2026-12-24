# needs: cyber
# needs: stone
# ============================================================================
#  ALIEN JAMMER MAST  (id: jammer_mast)   4 m tall
#  A dark living spine that has climbed a human scaffold and bitten into it:
#  ribbed antennae, a caged orange core that beats, cables with claws.
#  Bones: root, core (beats), crown (the antennae turn)
# ============================================================================
ID = "jammer_mast"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SX, SF, TOPS = .72, .50, 1.55                                                   # half size of the scaffold, height of its deck
CORE = (.02, .06, 2.32)
SPINE = [(.36, .0, -.03, .125), (.31, -.02, .14, .15), (.20, -.05, .55, .155), (.03, -.10, 1.05, .165), (-.05, -.10, 1.55, .175), (-.03, -.06, 1.95, .190), (.02, -.17, 2.35, .150), (.05, -.08, 2.78, .145), (.03, .0, 3.12, .110), (.0, .02, 3.50, .070), (.0, .02, 3.98, .012)]


def frame(M, S):
    g = np.random.default_rng(4)
    r = .024
    for sx in (-1, 1):                                                        # four standards, one bent inward by the thing's grip
        for sf in (-1, 1):
            x, f = sx * SX, sf * SF
            b = .10 if (sx, sf) == (-1, 1) else 0
            top = 2.55 if (sx, sf) != (-1, 1) else 2.36
            run(M, [(x, f, 0), (x, f, .9), (x + b, f - b * .6, 1.42), (x + b * .4, f - b * .2, 1.9), (x + b * 1.6, f - b, top)] if b else [(x, f, 0), (x, f, top)], r, "steel", 10, .08 if b else 0)
            turnpart(M, [(.036, 0), (.036, .11), (.028, .13)], (x, f, .012), Z_, "steel", 10)
            cube(M, x, f, .006, .17, .17, .012, "steel", .003)
            cube(M, x, f, -.014, .24, .24, .030, "wood", .004, yaw=g.uniform(-9, 9))
    for z in (.42, TOPS - .06, 2.05, 2.48):
        for sf in (-1, 1):
            if (z, sf) == (2.48, 1) or (z, sf) == (2.05, 1):
                continue
            run(M, [(-SX - .16, sf * SF, z), (SX + .16, sf * SF, z)], r, "steel", 9)
        for sx in (-1, 1):
            if z == 2.48 and sx < 0:
                continue
            run(M, [(sx * SX, -SF - .14, z + .05), (sx * SX, SF + .14, z + .05)], r, "steel", 9)
            for sf in (-1, 1):
                coupler(M, (sx * SX, sf * SF, z + .025), r)
                turnpart(M, [(.010, 0), (.010, .008), (.006, .010), (.006, .026)], (sx * SX + sx * .040, sf * SF, z + .025), X_ * sx, "steel", 6)
    run(M, [(-SX + .02, SF + .045, .20), (SX - .02, SF + .045, TOPS - .12)], r * .92, "rusty", 8)
    run(M, [(SX - .02, -SF - .045, .20), (-SX + .02, -SF - .045, TOPS - .12)], r * .92, "rusty", 8)
    for sx in (-1, 1):
        run(M, [(sx * SX + sx * .045, -SF + .02, .55), (sx * SX + sx * .045, SF - .02, TOPS - .14)], r * .92, "rusty", 8)
    # deck boards, split where the spine came through
    for j, f in enumerate(np.linspace(-SF + .10, SF - .10, 5)):
        cuts = [(-SX - .10, SX + .10)] if abs(f + .10) > .22 else [(-SX - .10, -.24 + g.uniform(-.05, .05)), (.22 + g.uniform(-.05, .05), SX + .10)]
        for a, b in cuts:
            cube(M, (a + b) / 2, f, TOPS + .022 + (.03 if len(cuts) > 1 else 0) * g.uniform(0, 1), b - a, .185, .038, "wood", .004, yaw=g.uniform(-1, 1), roll=g.uniform(-3, 3) if len(cuts) > 1 else 0, pitch=g.uniform(-3, 3))
    for i in range(9):                                                        # splinters
        a = g.uniform(0, 6.28)
        cube(M, .24 * math.cos(a), -.10 + .24 * math.sin(a), TOPS + .06, .15, .022, .014, "wood", .002, yaw=math.degrees(a), roll=g.uniform(20, 50))
    # what people left on it: a notice, a taped lamp lead, a hard hat on the deck
    pan(M, S, .10, SF + .085, 1.02, .58, .38, "yellow_", lambda d: (warn(d, -.195, 0, .105), d.text("DIVISION", .075 * K, .100 * K, .042 * K, 0, "decal"), d.text("KEEP OFF", .075 * K, .012 * K, .048 * K, 0, "decal"), d.text("NOT OURS", .075 * K, -.085 * K, .048 * K, 0, "decal"), flake(d, .30, .15, "trim", streaks=2), d.bolts(.022 * K, .007 * K)), .003, bev=.001, tilt=3, spin=-3)
    pan(M, S, .10, SF + .0815, 1.02, .58, .38, "steel", lambda d: (d.scuffs(6, (.05 * K, .2 * K))), .003, "back", bev=.001, tilt=-3, spin=3)
    for s in (-1, 1):
        run(M, [(.10 + s * .22, SF + .078, 1.17), (.10 + s * .22, SF + .060, 1.32), (.10 + s * .22, SF + .0, 1.47)], .0035, "steel", 5)
    hardhat(M, (.50, .22, TOPS + .045), 40, tip=0)


def ribs_on(M, s, ts, w, th, mat, bone):
    """Collars round a strand, like the rings of an antler moth's feeler."""
    for t in ts:
        c, ax, r = s.C(t, 0), s.axis(t), s.r(t)
        lathe(M, [(r * .9 * K, -th * K), (r * K + w * (1 - .55 * t) * K, -th * .3 * K), (r * K + w * (1 - .55 * t) * K, th * .3 * K), (r * .9 * K, th * K)], c, ax, mat, bone, 16, caps=(False, False))


def mast(M, S):
    spine = Strand(SPINE, n=44)
    core_of(M, spine, seg=20)
    armour(M, spine, .185, seed=7, thorns=2, span=76, t=(0, .50), lit=.7)
    armour(M, spine, .150, seed=8, thorns=2, span=76, t=(.68, .93), lit=.7)
    B = Strand([(x, f - .02, z, r) for x, f, z, r in SPINE], front=(0, -1, 0), n=44)
    armour(M, B, .21, seed=9, thorns=3, span=70, t=(.02, .93), lit=.5)
    # roots: strands that let themselves down the scaffold and hook round its tubes
    roots = [Strand([(.24, .02, .62, .10), (.52, .24, .62, .080), (SX - .02, SF - .06, .48, .062), (SX + .05, SF + .10, .22, .050), (SX + .16, SF + .20, .0, .038)]),
             Strand([(.02, .0, 1.12, .10), (-.34, .20, 1.24, .080), (-SX + .10, SF - .10, 1.40, .066), (-SX - .06, SF + .02, 1.18, .050), (-SX - .10, SF + .13, .80, .032), (-SX - .04, SF + .10, .50, .012)]),
             Strand([(-.04, -.16, 1.40, .10), (-.36, -.36, 1.62, .075), (-SX, -SF - .04, 1.72, .058), (-SX - .10, -SF - .08, 1.36, .044), (-SX - .02, -SF + .08, 1.02, .014)]),
             Strand([(.10, -.14, .82, .10), (.40, -.36, .96, .076), (SX + .02, -SF - .05, 1.10, .058), (SX + .10, -SF - .04, .70, .042), (SX + .02, -SF + .10, .40, .012)]),
             Strand([(.30, .06, .24, .12), (.10, .30, .16, .085), (-.20, .50, .08, .060), (-.52, .66, .02, .030)]),
             Strand([(.02, -.10, 1.92, .10), (.36, -.24, 2.02, .072), (SX - .02, -SF + .05, 2.10, .056), (SX + .08, -SF - .08, 1.86, .040), (SX - .03, -SF - .06, 1.62, .012)])]
    for i, s in enumerate(roots):
        core_of(M, s, seg=12)
        armour(M, s, .125, seed=20 + i, thorns=4, span=80, t=(0, .92), songs=.3, step=.12)
    for i, (x, f, z, a) in enumerate(((SX, SF, .34, 1), (-SX + .06, SF - .03, 1.34, -1), (-SX, -SF, 1.60, -1), (SX, -SF, 1.0, 1), (SX, -SF, 2.02, 1))):       # claws closed round the tubes
        for k in range(3):
            zz = z + (k - 1) * .070
            P = [(x + .085 * math.cos(q) * a, f + .085 * math.sin(q) * (1 if f > 0 else -1), zz + .012 * q) for q in (2.6, 1.4, .2, -1.0, -1.9)]
            horn(M, [(t, tuple(g3(*p)), w * .55 * K, w * K, w * K) for t, p, w in zip((0, .25, .5, .75, 1), P, (.022, .024, .021, .014, .002))], "xsteel", RT, 8, 12, front=(0, 0, 1))
    # ribs that hold the core
    cx, cf, cz = CORE
    for i in range(7):
        for s in (-1, 1):
            z0 = cz - .33 + .11 * i
            w = .235 * math.sqrt(max(.12, 1 - ((z0 - cz) / .42) ** 2))
            P = [(cx + s * .06, cf - .22, z0 + .02), (cx + s * w * .95, cf - .13, z0 + .04), (cx + s * w * 1.05, cf + .07, z0 + .01), (cx + s * w * .62, cf + .20, z0 - .03), (cx + s * w * .16, cf + .245, z0 - .05)]
            horn(M, [(t, tuple(g3(*p)), .013 * K, .026 * k * K, .026 * k * K) for t, p, k in zip((0, .3, .58, .82, 1), P, (1.1, 1.0, .85, .55, .08))], "shell" if i % 2 else "xsteel", RT, 8, 14, front=(0, 0, 1))
    # cables: from the core down into the junction box people had there, and round the tubes
    cube(M, SX - .17, -.02, TOPS + .24, .26, .22, .40, "enamel", .014, 2)
    pan(M, S, SX - .17, .092, TOPS + .24, .21, .34, "blue", lambda d: (warn(d, 0, .075, .060), d.text("CCTV 14", 0, -.055 * K, .030 * K, 0, "decal"), d.scorch(0, -.12 * K, .07 * K), d.bolts(.018 * K, .006 * K)), .006, bev=.0015, spin=2)
    hoses(M, [(cx + .10, cf - .06, cz - .22), (.34, .16, 2.06), (.50, .20, 1.98), (SX - .17, .11, TOPS + .36)], 4, .016, 1, .030, light=.6)
    hoses(M, [(-.10, .04, cz - .20), (-.38, .30, 1.94), (-SX + .10, SF - .04, 1.66), (-SX + .02, SF + .05, 1.10), (-SX + .02, SF + .06, .46), (-.40, SF + .12, .06), (.05, SF + .30, .02)], 4, .017, 2, .034, light=.6)
    hoses(M, [(.18, -.12, 1.62), (.44, -.30, 1.40), (SX + .02, -SF + .02, .92), (SX + .05, -.10, .50), (SX + .10, .28, .10), (SX + .34, .46, .02)], 3, .015, 3, .028)


def core(M, S):
    c = np.array(CORE)
    s = Limb([(k, tuple(g3(*(c + (0, 0, z)))), a * K, a * K, a * K, 2.0) for k, z, a in ((0, -.27, .020), (.16, -.20, .098), (.38, -.07, .150), (.60, .07, .146), (.84, .20, .092), (1, .27, .016))], front=(0, -1, 0))
    s.fixed = True
    solid(M, s, 0, 1, 18, "plasma", "core", 26, off=-.006 * K)
    for i in range(5):                                                        # broken shell round the light
        u = 72 * i + 20
        plate(M, s, (.10, .92), (u - 21, u + 21), .0, .016 * K, "shell" if i % 2 else "deep", "core", bev=.004, step=.05 * K, lip=.006, eb=(.5,), U0=[(0, u - 8), (.35, u - 26), (.7, u - 15), (1, u - 4)], U1=[(0, u + 8), (.4, u + 17), (.75, u + 25), (1, u + 4)],
              h=lambda y, x: .014 * K * max(0.0, 1 - abs(2 * x - 1) / .5) * math.sin(math.pi * y), art=art_shell(.0050, .0026, songs=[dict(pts=[(-.3, -.6), (-.1, 0), (-.2, .5)], lines=3, gap=.005, notes=4, lit=1, fan=.6)]), seed=70 + i)


def crown(M, S):
    """Five ribbed feelers and a ring of short ones."""
    o = np.array((.02, .0, 3.06))
    for i in range(5):
        a = rad(72 * i + 18)
        d = np.array((math.cos(a), math.sin(a), 0))
        L = (.92, .74, .86, .70, .80)[i]
        P = [tuple(o + d * .04) + (.036,), tuple(o + d * .26 + (0, 0, .08)) + (.030,), tuple(o + d * .46 + (0, 0, .30)) + (.024,), tuple(o + d * .52 + (0, 0, .30 + L * .34)) + (.017,), tuple(o + d * .44 + (0, 0, .30 + L * .66)) + (.010,), tuple(o + d * .30 + (0, 0, .30 + L * .86)) + (.0022,)]
        s = Strand(P, front=(d[0], d[1], .2), n=26)
        core_of(M, s, seg=10, mat="xsteel", bone="crown")
        ribs_on(M, s, np.linspace(.22, .93, 19), .034, .0065, "shell", "crown")
        ribs_on(M, s, np.linspace(.24, .91, 7) + .018, .012, .006, "vein", "crown")
        turnpart(M, [(0, -.016), (.013, -.010), (.017, 0), (.012, .011), (0, .015)], tuple(o + d * .30 + (0, 0, .30 + L * .86)), Z_, "vein", 12, "crown")
    turnpart(M, [(.10, -.10), (.16, -.06), (.185, 0), (.150, .045), (.10, .07)], tuple(o - (0, 0, .02)), Z_, "shell", 26, "crown")
    for i in range(10):
        a = rad(36 * i + 5)
        d = np.array((math.cos(a), math.sin(a), 0))
        horn(M, [(k, tuple(g3(*(o + d * r + (0, 0, z)))), w * .6 * K, w * K, w * K) for k, r, z, w in ((0, .13, .0, .024), (.4, .24, -.03, .022), (.75, .32, .04, .014), (1, .35, .16, .002))], "xsteel", "crown", 8, 10, front=(0, 0, 1))


def build_jammer_mast():
    bones = [(RT, None, (0, 0, 0), (0, 0, .6)), ("core", RT, CORE, (CORE[0], CORE[1], CORE[2] + .3)), ("crown", RT, (.02, 0, 3.04), (.02, 0, 3.4))]
    R = build_place("Alien Jammer Mast", 2.1, {"jammer_frame": frame, "jammer_body": lambda M, S: (mast(M, S), core(M, S), crown(M, S))}, bones, res=1300, use=("rusty", "wood"), paints={**CRADLE_PAINT, "yellow_": ((.62, .40, .035), (.50, .31, .028))},
                    alien=dict(fire=((.120, .010, .002), (1.0, .19, .02), (1.0, .48, .12)), glow=(1.0, .22, .03), core=(1.0, .42, .10)), paint=((.330, .350, .345), (.260, .278, .275)), second=((.080, .115, .130), (.055, .082, .095)), mark=(.045, .045, .05), wear=.012, dusty=.15)
    R["power"] = {"jammer_body": 2.7, "jammer_frame": 3.0}
    return R


if __name__ == "__main__":
    finish(build_jammer_mast(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
