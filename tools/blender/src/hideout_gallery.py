# needs: home
# ============================================================================
#  HIDEOUT GALLERY  (id: hideout_gallery)   raised steel walkway, 4 m, with stairs
#  Real open grating on channel beams, two portal legs with cross braces, rails
#  on both sides, a flight of stairs at the left end. The right end joins the
#  next section. Bone: root
# ============================================================================
ID = "hideout_gallery"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
X0, X1, F, Z = -.55, 3.45, .60, 2.60                                            # deck from, to, half width, height
STEPS, RISE = 12, .20
RUN = .245
XB = X0 - RUN * STEPS                                                           # foot of the stairs


def deck(M, S):
    # two long channels, cross beams, five panels of grating
    for s in (-1, 1):
        beam(M, (X0, s * (F + .028), Z - .085), (X1, s * (F + .028), Z - .085), .070, .17, "enamel", "C", .009, bev=.003)
        for x in np.arange(X0 + .20, X1, .60):
            bolts_on(M, [(x, s * (F + .066), Z - .085 + q) for q in (-.045, .045)], MUZZLE * s, .012, .010)
    for i in range(6):
        x = X0 + .04 + (X1 - X0 - .08) * i / 5
        beam(M, (x, -F, Z - .085), (x, F, Z - .085), .055, .10, "enamel", "I", .007, bev=.002)
    n = 5
    for i in range(n):
        a, b = X0 + (X1 - X0) * i / n + .004, X0 + (X1 - X0) * (i + 1) / n - .004
        grate(M, a, b, -F + .006, F - .006, Z, "steel", .034, .030, .005, .10)
        for x in (a + .06, b - .06):                                          # saddle clips
            for f in (-F + .06, F - .06):
                cube(M, x, f, Z + .002, .045, .030, .004, "gun", .001)
                bolts_on(M, [(x, f, Z + .004)], Z_, .008, .007)
    for s in (-1, 1):                                                         # toe boards, hazard painted at the stair end
        pan(M, S, (X0 + X1) / 2, s * (F + .004), Z + .062, X1 - X0, .112, "enamel", toe(s), .005, "front", bev=.001, step=.6, off=-.0025)
        pan(M, S, (X0 + X1) / 2, s * (F + .004) - .003, Z + .062, X1 - X0, .112, "enamel", toe(s), .002, "back", bev=.0006, step=.6)
    for x in np.arange(X0 + .5, X1, 1.0):                                     # cable tray and one pipe run under the deck
        for f in (-.30, .30):
            run(M, [(x, f, Z - .13), (x, f, Z - .262)], .006, "steel", 7)
    tray(M, (X0 + .1, 0, Z - .285), (X1, 0, Z - .285), .34, 6, 5)
    run(M, [(X0 + .1, .30, Z - .285), (X1, .30, Z - .285)], .024, "red_", 12)
    for x in (.55, 2.35):                                                     # lamps under the deck
        cube(M, x, -.30, Z - .275, .50, .075, .045, "gun", .008, 2)
        cube(M, x, -.30, Z - .305, .46, .055, .022, "strip", .008, 2)
        for k in range(6):
            run(M, [(x - .21 + .084 * k, -.340, Z - .285), (x - .21 + .084 * k, -.338, Z - .324), (x - .21 + .084 * k, -.262, Z - .324), (x - .21 + .084 * k, -.260, Z - .285)], .0024, "steel", 5, .008)
    pan(M, S, 1.45, F + .0655, Z - .085, .74, .115, "yellow_", lambda d: (d.text("MAX 500 KG", -.10 * K, 0, .052 * K, 0, "rubber"), warn(d, .29, -.002, .040), d.bolts(.012 * K, .005 * K), flake(d, .22, .1, "trim", streaks=0)), .003, bev=.0008)


def toe(s):
    def f(d):
        hazard(d, np.abs(d.y) - .040 * K, .13)
        flake(d, .35, .12, "trim", streaks=0)
        d.scuffs(24, (.03 * K, .2 * K))
        d.scrapes(16, (.03 * K, .2 * K), (.001 * K, .003 * K))
    return f


def legs(M, S):
    for x in (X0 + .30, X1 - .55):
        for s in (-1, 1):
            f = s * (F - .06)
            beam(M, (x, f, .016), (x, f, Z - .17), .10, .10, "enamel", "I", .008, bev=.002)
            cube(M, x, f, .009, .24, .24, .018, "steel", .003)
            for a in (-1, 1):
                for b in (-1, 1):
                    turnpart(M, [(.007, 0), (.007, .030)], (x + a * .085, f + b * .085, .014), Z_, "steel", 8)
                    bolts_on(M, [(x + a * .085, f + b * .085, .018)], Z_, .014, .012)
                    prism(M, [(0, 0), (.055, 0), (0, .085)], (X_ if a > 0 else -X_), Z_, .006, (x + a * .050, f + b * .003, .018), "enamel", .001) if b > 0 else None
            cube(M, x, f, Z - .176, .18, .16, .014, "steel", .002)
            pan(M, S, x, f + s * .0515, .62, .085, 1.10, "enamel", lambda d: (hazard(d, np.abs(d.x) - .040 * K, .12), flake(d, .35, .1, "trim", streaks=0), d.scuffs(9, (.03 * K, .1 * K))), .002, "front" if s > 0 else "back", bev=.0006, step=.3)
        beam(M, (x, -F + .06, Z - .36), (x, F - .06, Z - .36), .05, .08, "enamel", "C", .006)
        for s in (-1, 1):                                                     # cross braces between the feet
            run(M, [(x + s * .012, -s * (F - .08), .30), (x + s * .012, s * (F - .08), Z - .42)], .011, "steel", 8)
            for q, z in ((-s, .30), (s, Z - .42)):
                cube(M, x + s * .012, q * (F - .10), z, .010, .10, .10, "steel", .002)
        drum(M, (x - .025, 0, (.30 + Z - .42) / 2), X_, .045, .050, "steel", 18, .004)
    for s in (-1, 1):                                                         # knee braces along the walkway
        for x, d in ((X0 + .30, 1), (X1 - .55, -1)):
            beam(M, (x + d * .06, s * (F - .06), Z - .75), (x + d * .55, s * (F - .06), Z - .19), .045, .045, "enamel", "L", .005)


def rails(M, S):
    for s in (-1, 1):
        f = s * (F + .040)
        handrail(M, [(X0 + .02, f, Z), (X1 - .02, f, Z)], 1.05, "yellow_", 1.0, .021, (.36, .68))
        # stair rail follows the flight and turns into the deck rail
        fo = s * (F - .075)
        P = [(XB + .10, fo, .20), (X0 - .05, fo, Z - .02)]
        a, b = np.array(P[0]), np.array(P[1])
        for k, r in ((.95, .021), (.50, .015)):
            top_ = [tuple(a + (b - a) * t + np.array((0, 0, k))) for t in (0, 1)]
            run(M, [(top_[0][0] - .10, fo, top_[0][2] - .05), top_[0], top_[1], (X0 + .02, f, Z + 1.05 * (k / .95) if k > .9 else Z + .68 * 1.05)], r, "yellow_", 9, .06)
        for i, t in enumerate(np.linspace(.03, .96, 4)):
            p = a + (b - a) * t
            run(M, [(p[0], fo + s * .035, p[2] - .10), (p[0], fo, p[2] + .02), (p[0], fo, p[2] + .95)], .019, "yellow_", 9, .03)
            bolts_on(M, [(p[0] + q, fo + s * .062, p[2] - .09) for q in (-.03, .03)], MUZZLE * s, .010, .008)
    # chain across the open end, one hook undone
    for z in (.95, .52):
        chain(M, [(X1 - .02, -F - .04, Z + z), (X1 + .0, -.20, Z + z - .10), (X1 + .0, .20, Z + z - .10), (X1 - .02, F + .04, Z + z)] if z > .9 else [(X1 - .02, -F - .04, Z + z), (X1 + .015, -F - .03, Z + z - .22), (X1 + .012, -F - .02, Z + .12)], .040, .0034, "red_", seg=5)
    draped(M, [(f, Z + z) for f, z in ((F + .012, .62), (F + .010, .75), (F + .008, .88), (F + .010, 1.02), (F + .018, 1.066), (F + .040, 1.078), (F + .062, 1.066), (F + .070, 1.02), (F + .072, .90), (F + .074, .80), (F + .076, .70))], (F + .04, Z + 1.0), 2.15, .44, ("wool", "wool2"), .016, 3, .02, .004, 26, 34, ((.05, .09), (.91, .95)), 0, 2.2)


def stairs(M, S):
    for s in (-1, 1):                                                         # stringers: channel cut level at the floor and at the deck
        f = s * (F - .035)
        pts = [(XB - .02, 0), (XB + .20, 0), (X0 + .004, Z - RISE - .085 - .04), (X0 + .004, Z - .02), (X0 - .10, Z - .02), (XB - .02, .12)]
        prism(M, pts, X_, Z_, .010, (0, f + .005, 0), "enamel", .002)
        edge = [((XB - .02, .12), (X0 - .10, Z - .02)), ((XB + .20, 0), (X0 + .004, Z - RISE - .125))]
        for (p, r) in edge:                                                   # flanges
            bar(M, (p[0], f + s * .018, p[1]), (r[0], f + s * .018, r[1]), .046, .009, "enamel")
        cube(M, XB + .09, f + s * .010, .006, .24, .12, .012, "steel", .002)
        bolts_on(M, [(XB + .03, f + s * .045, .012), (XB + .16, f + s * .045, .012)], Z_, .013, .011)
    for i in range(1, STEPS + 1):                                             # treads
        z, x = i * RISE, XB + (i - .5) * RUN + .02
        w = F - .046
        grate(M, x - .125, x + .125, -w, w, z, "steel", .030, .026, .0045, .10, along="x")
        cube(M, x - .118, 0, z + .001, .046, 2 * w, .006, "yellow_", .0015, 2)
        cube(M, x - .139, 0, z - .016, .005, 2 * w, .040, "yellow_", .001)
        for s in (-1, 1):
            cube(M, x, s * (w + .003), z - .020, .22, .006, .060, "steel", .001)
            bolts_on(M, [(x + q, s * (F - .024), z - .022) for q in (-.075, .075)], MUZZLE * s, .009, .008)


def build_hideout_gallery():
    paints = {**CRADLE_PAINT, "yellow_": ((.62, .39, .030), (.50, .30, .024)), "badge": ((.5, .5, .5), (.4, .4, .4))}
    return build_place("Hideout Gallery", 3.0, {"gallery_deck": lambda M, S: (deck(M, S), legs(M, S)), "gallery_stairs": lambda M, S: (stairs(M, S), rails(M, S))}, res=950, paints=paints, lamps_={"strip": (.80, .92, 1.0)},
                       cloths=dict(wool=((.330, .335, .330), (.420, .425, .420)), wool2=((.055, .150, .150), (.080, .195, .195))),
                       paint=((.165, .190, .190), (.125, .148, .150)), aged=(.26, .28, .27), accent=((.640, .400, .030), (.520, .310, .024)), mark=(.050, .055, .060), wear=.012, dusty=.22, grime=.9)


if __name__ == "__main__":
    finish(build_hideout_gallery(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
