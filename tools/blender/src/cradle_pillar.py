# ============================================================================
#  CRADLE PILLAR  (id: cradle_pillar)   station support column, 4 m tall
#  Thick armoured column with pipes running up it, a fire extinguisher box,
#  cable clamps and a small warm light. Bones: root, box_door
# ============================================================================
ID = "cradle_pillar"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
R = .40


def octo(r, c=.42):
    k = r * c
    return [(-r, -k), (-k, -r), (k, -r), (r, -k), (r, k), (k, r), (-k, r), (-r, k)]


def block(M, z0, z1, r, mat, bev=.012, seg=1, c=.42):
    prism(M, octo(r, c), X_, BACK, z1 - z0, (0, 0, z0), mat, bev, seg)


def core(M, S):
    block(M, .02, 3.98, .335, "dark", .010)
    # feet and head: stepped armour collars bolted to deck and ceiling
    for z0, z1, r, m in ((0, .055, .56, "steel"), (.055, .30, .515, "blue"), (.30, .38, .47, "steel"), (3.62, 3.70, .47, "steel"), (3.70, 3.945, .515, "blue"), (3.945, 4.0, .56, "steel")):
        block(M, z0, z1, r, m, .018 if m == "blue" else .010, 2 if m == "blue" else 1)
    for z, d in ((.055, Z_), (3.945, -Z_)):
        bolts_on(M, [(.535 * a, .535 * b, z) for a, b in ((.75, .32), (.75, -.32), (-.75, .32), (-.75, -.32), (.32, .75), (-.32, .75), (.32, -.75), (-.32, -.75))], d, .022, .022)
    # hazard band on the foot
    for look, x, f in (("front", 0, .515), ("back", 0, -.515), ("right", .515, 0), ("left", -.515, 0)):
        pan(M, S, x, f, .180, .40, .19, "yellow_", lambda d: (d.stripes(np.full_like(d.x, -1), .15 * K, "rubber", 45), flake(d, .28, .10, "trim", streaks=0), d.scuffs(5, (.05 * K, .2 * K))), .006, look, bev=.002, step=.5)
    # armour: three tiers of plates on all eight faces, gaps between them, no two quite alike
    k = .42
    g = np.random.default_rng(6)
    for tier, (z, h) in enumerate(((.86, .90), (1.96, 1.20), (3.06, .92))):
        for i in range(8):
            a = 45 * i
            n = at(math.sin(rad(a)), math.cos(rad(a)), 0)
            face_w = 2 * k * .40 if i % 2 == 0 else (1 - k) * .40 * math.sqrt(2)
            dist = .40 if i % 2 == 0 else (1 + k) * .40 / math.sqrt(2)
            if i in (0,):                                                     # the front is where the pipes climb
                continue
            if i == 2 and tier == 1:                                          # the right side holds the extinguisher
                continue
            w = face_w - .014
            words = {(1, 6): [("C-04", 0, .2, .085, 90, "decal")], (0, 4): [("LOAD 40 T", 0, .35, .045, 0, "decal")], (2, 6): [("DECK 04", 0, .1, .055, 90, "decal")]}.get((tier, i), ())
            ex = (lambda d: patch(d, 0, -.12, .20, .26, 3, .95)) if (tier, i) in ((1, 5), (0, 3), (2, 1)) else None
            face(M, S, g3(0, 0, z) + n * (dist - .064) * K, at(math.cos(rad(a)), -math.sin(rad(a)), 0), Z_, w * K, h * K, "blue" if (tier * 3 + i) % 7 == 0 else "enamel", skin(.36, words=words, hatch=.1, vent=.05, extra=ex), .060 * K, 0, tuple(c * K for c in ((.03, .03, .03, .03) if i % 2 == 0 else (0, 0, 0, 0))), RT, .010 * K, .5 * K, .02 * K, seed=int(g.integers(1e6)))
    for z in (1.335, 2.58):                                                   # belts between the tiers
        block(M, z - .030, z + .030, .425, "steel", .008)
        bolts_on(M, [(q * .2, s * .425, z) for q in (-.6, .6) for s in (1,)], MUZZLE, .012, .010)
        bolts_on(M, [(.425, q * .2, z) for q in (-.6, .6)], X_, .012, .010)
        bolts_on(M, [(-.425, q * .2, z) for q in (-.6, .6)], -X_, .012, .010)


def climbing(M, S):
    # pipes and cables up the open front
    for x, r, m, f in ((-.105, .044, "yellow_", .392), (-.005, .030, "steel", .378), (.075, .022, "red_", .370)):
        run(M, [(x, f, .30), (x, f, 3.70)], r, m, 14)
        flange(M, (x, f, 1.02 + r * 6), Z_, r, "steel", .034, 6, seg=14)
        flange(M, (x, f, 2.86 - r * 4), Z_, r, "steel", .034, 6, seg=14)
    for i in range(4):
        run(M, [(.118 + .017 * i + .004 * math.sin(z * 5 + i), .362 + .008 * (i % 2), z) for z in np.linspace(.30, 3.70, 17)], .0085, ("hose", "hose", "blue", "hose")[i], 7)
    for z in (.62, 1.335, 1.98, 2.58, 3.32):                                  # clamps
        cube(M, .0, .445 if z != 1.98 else .442, z, .36, .018, .055, "steel", .005)
        for x in (-.172, .172):
            cube(M, x, .390, z, .016, .11, .055, "steel", .004)
            bolts_on(M, [(x * .90, .453, z)], MUZZLE, .009, .010)
    turnpart(M, [(.044, -.10), (.066, -.075), (.072, 0), (.066, .075), (.044, .10)], (-.105, .392, 2.22), Z_, "steel", 16)
    run(M, [(-.105, .39, 2.22), (-.105, .53, 2.22)], .010, "steel", 8)
    run(M, [(-.105 + .060 * math.cos(a), .53, 2.22 + .060 * math.sin(a)) for a in np.linspace(0, 6.2832, 19)], .008, "red_", 8, ends=(False, False))
    for a in (0, 60, 120):
        c, s = math.cos(rad(a)) * .058, math.sin(rad(a)) * .058
        run(M, [(-.105 - c, .53, 2.22 - s), (-.105 + c, .53, 2.22 + s)], .0045, "red_", 6)
    # pressure gauge
    turnpart(M, [(.012, 0), (.012, .04), (.040, .045), (.040, .072), (.034, .076), (.033, .066), (0, .066)], (-.005, .40, 1.62), MUZZLE, "steel", 18)
    beam(M, (-.005, .469, 1.62), (.014, .469, 1.640), .003, .002, "red_", "box", up=MUZZLE)
    # small light under a cage, on the left side
    cube(M, -.44, 0, 2.86, .06, .16, .30, "steel", .014, 2)
    cube(M, -.478, 0, 2.86, .030, .10, .22, "strip", .012, 2)
    for z in (2.78, 2.86, 2.94):
        run(M, [(-.46, .060, z), (-.505, .045, z), (-.505, -.045, z), (-.46, -.060, z)], .004, "steel", 6, .02)
    run(M, [(-.43, 0, 3.01), (-.43, 0, 3.62)], .010, "hose", 7)


def firebox(M, S):
    # box let into the right side: red frame, window, a real extinguisher behind it
    x, z = .345, 1.96
    cube(M, x, 0, z, .012, .34, 1.02, "dark", .002)
    for f, z_, l, h in ((.180, z, .030, 1.08), (-.180, z, .030, 1.08), (0, z + .525, .33, .030), (0, z - .525, .33, .030)):
        cube(M, x + .085, f, z_, .20, l, h, "red_", .008, 2)
    turnpart(M, [(0, 0), (.070, .0), (.078, .012), (.078, .50), (.070, .55), (.040, .585), (.024, .59), (.024, .63), (0, .632)], (x + .095, 0, z - .47), Z_, "red_", 24)
    turnpart(M, [(.0795, 0), (.0795, .13)], (x + .095, 0, z - .28), Z_, "white_", 24, caps=(False, False))
    turnpart(M, [(.0798, 0), (.0798, .022)], (x + .095, 0, z - .225), Z_, "blue", 24, caps=(False, False))
    cube(M, x + .095, 0, z + .185, .035, .050, .045, "steel", .006)
    for s, dz in ((1, .02), (1, -.016)):
        beam(M, (x + .095, .01, z + .19 + dz), (x + .095, .105, z + .215 + dz * 1.4), .020, .010, "steel" if dz < 0 else "red_", "box")
    run(M, [(x + .095, -.02, z + .185), (x + .095, -.10, z + .17), (x + .115, -.125, z - .02), (x + .115, -.110, z - .24)], .011, "hose", 8, .07)
    turnpart(M, [(.011, 0), (.017, .05), (.021, .13)], (x + .115, -.108, z - .22), -Z_, "dark", 12)
    cube(M, x + .06, 0, z - .30, .012, .19, .022, "steel", .003)
    # door: frame, glass, handle; hinged at the back
    b = "box_door"
    for f, z_, l, h in ((.155, z, .046, 1.03), (-.155, z, .046, 1.03), (0, z + .492, .27, .046), (0, z - .492, .27, .046)):
        cube(M, x + .196, f, z_, .022, l, h, "red_", .006, 2, bone=b)
    pan(M, S, x + .200, 0, z + .355, .264, .16, "white_", lambda d: sign(d, [("FIRE", 0, 0, .065)], "accent"), .010, "right", bev=.002, bone=b)
    pane(S, [(x + .196, .134, z - .47), (x + .196, -.134, z - .47), (x + .196, -.134, z + .275), (x + .196, .134, z + .275)], b)
    cube(M, x + .216, .150, z - .06, .020, .022, .12, "steel", .005, bone=b)
    for q in (-.36, .36):
        run(M, [(x + .205, -.182, z + q - .04), (x + .205, -.182, z + q + .04)], .010, "steel", 8, bone=b)
    pan(M, S, .400 - .001, 0, z + .60, .30, .085, "yellow_", lambda d: sign(d, [("BREAK GLASS", 0, 0, .026)], "rubber", "rubber"), .004, "right", bev=.001)


PILLAR_BONES = [(RT, None, (0, 0, 0), (0, 0, .5)), ("box_door", RT, (.55, -.182, 1.5), (.55, -.182, 2.4))]


def build_cradle_pillar():
    return build_place("Cradle Pillar", 2.05, {"pillar_armour": core, "pillar_pipes": lambda M, S: (climbing(M, S), firebox(M, S))}, PILLAR_BONES, res=1500,
                       paints={**CRADLE_PAINT, "white_": ((.62, .60, .55), (.50, .49, .45))}, lamps_={"strip": (1.0, .60, .22)}, glass=((.55, .62, .62), .16), **{**CRADLE, "accent": ((.45, .04, .024), (.36, .03, .02))})


if __name__ == "__main__":
    finish(build_cradle_pillar(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
