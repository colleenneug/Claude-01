# ============================================================================
#  KOUROU WALL  (id: kourou_wall)   launch base wall section, 8 m wide, 6 m tall
#  Concrete plinth, folded steel cladding, painted bay number, hazard stripes,
#  floodlight, pipes and a warning sign; bleached by sun and eaten by salt.
#  Flat back and flush ends, so sections stand side by side. Bone: root
# ============================================================================
ID = "kourou_wall"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def cast(i):
    def art(d):
        shutter(d, [("y", -.28)], (.62, .56), 1, 2)
        d.runs([(d.rng.uniform(-.5, .5) * d.w, d.t * .5) for _ in range(16)], (.20 * K, 1.1 * K), .014 * K)
        d.paint("stain", (d.y + d.t / 2) - .10 * K - .05 * K * np.sin(d.x / K * 3 + i), .55, .10 * K)
        if i == 1:
            sign(d, [("SECTOR C", 0, -.12, .17)], "rubber")
    return art


def cladding(d):
    g = d.rng.uniform
    hazard(d, np.abs(d.y + d.t / 2 - .30 * K) - .19 * K, .42)
    x = d.x / K
    d.paint("rubber", d.box(-1.15 * K, .25 * K, 2.75 * K, 2.35 * K), .0)
    for t, cx in (("0", -2.05), ("7", -.45)):
        d.text(t, cx * K, .42 * K, 2.05 * K, 0, "decal", .17)
    d.text("KOUROU SPACE", 1.42 * K, 1.42 * K, .19 * K, 0, "decal", .16)
    d.text("CENTRE", 1.42 * K, 1.08 * K, .19 * K, 0, "decal", .16)
    d.paint("decal", d.box(1.42 * K, 1.25 * K, 1.95 * K, .022 * K))
    for j in np.arange(-3.0, 3.5, 1.0):                                       # sheet joints and their rows of screws
        d.groove(np.abs(d.x - j * K), .010 * K, .0010, .6)
    for y in (-1.45, 0.0, 1.45):
        for q in np.arange(-3.75, 3.8, .25):
            d.raise_(d.disc(q * K, y * K, .013 * K), .0012, .0010)
            if g(0, 1) < .35:
                d.runs([(q * K, y * K)], (.15 * K, .75 * K), .016 * K, 1.0)
    d.runs([(g(-.5, .5) * d.w, d.t / 2 - .02 * K) for _ in range(46)], (.4 * K, 1.9 * K), .013 * K, .9)
    flake(d, .16, .5, streaks=10)
    d.dents(14, (.05 * K, .18 * K), .010 * K)
    d.scuffs(6, (.15 * K, .5 * K))
    d.m["tone"] = (.45 + .25 * np.sign(np.sin(np.floor(x + 4) * 2.4))).astype(np.float32)


def shell(M, S):
    cube(M, 0, -.02, 3.0, 8.0, .30, 5.92, "concrete", .012)                                    # core: the plain back and the ends
    for i in range(4):
        pan(M, S, -3 + 2 * i, .13, .80, 1.984, 1.56, "concrete", cast(i), .12, bev=.018, step=.5, cut=(0, 0, .0, .0), seed=11 + i)
    prism(M, [(0, 0), (.115, 0), (0, .10)], MUZZLE, Z_, 7.96, (3.98, .13, 1.58), "concrete", .008)   # sloped shoulder that sheds the rain
    ribbed(M, S, 0, .135, 3.72, 7.96, 4.02, "enamel", cladding, .25, .050, .012, seed=5)
    cube(M, 0, .165, 1.735, 7.98, .09, .06, "steel", .008)
    # capping and gutter
    cube(M, 0, .07, 5.90, 8.0, .56, .10, "steel", .012)
    cube(M, 0, .345, 5.80, 8.0, .02, .24, "steel", .006)
    prism(M, OUTLINES["C"](.16, .15, .012), MUZZLE, Z_, 7.98, (3.99, .275, 5.66), "steel", .003)
    # half columns at the ends: two sections make a whole one
    for s in (1, -1):
        prism(M, [(b, -s * a) for a, b in OUTLINES["C"](.16, .22, .018)], MUZZLE, X_, 5.80, (s * 3.92, .24, 0), "steel", .004)
        cube(M, s * 3.86, .24, .02, .28, .30, .04, "steel", .006)
        bolts_on(M, [(s * 3.77, .33, .04), (s * 3.77, .15, .04)], Z_, .020, .022)
        bolts_on(M, [(s * 3.90, .352, z) for z in (.5, .62, 2.6, 2.72, 5.2, 5.32)], MUZZLE, .017, .014)
    # rubble-free kerb with a drain
    cube(M, 0, .27, .06, 7.66, .10, .12, "concrete", .014)
    for x in (-2.9, 1.1):
        cube(M, x, .29, .07, .30, .10, .09, "dark", .006)


def notice(d):
    d.paint("accent", -np.ones_like(d.x))
    sign(d, [("DANGER", .10, .115, .085), ("PROPELLANT LINES", 0, -.045, .036), ("NO NAKED FLAME", 0, -.115, .036)], "rubber", "rubber")
    warn(d, -.265, .115, .075, "decal")
    d.dents(3, (.02 * K, .05 * K), .004 * K)
    d.drips(4, .02 * K)


def fittings(M, S):
    # three pipes along the plinth, on brackets, one of them diving into the ground
    for z, r, m, f in ((1.30, .062, "enamel", .40), (1.12, .045, "accent_", .385), (.98, .036, "steel", .375)):
        if m == "accent_":
            run(M, [(-4.0, f, z), (1.75, f, z), (1.75, f, .0)], r, "blue", 12, .16)
            flange(M, (-1.0, f, z), X_, r, "steel", .045, 6)
            flange(M, (1.75, f, .42), Z_, r, "steel", .045, 6)
        else:
            run(M, [(-4.0, f, z), (4.0, f, z)], r, m, 12)
            for x in (-2.2, 2.55):
                flange(M, (x, f, z), X_, r, "steel", .05, 6)
    for x in (-3.3, -1.9, -.3, 1.2, 2.95):
        beam(M, (x, .33, .84), (x, .33, 1.42), .05, .05, "steel", "C", .007)
        for z, r, f in ((1.30, .062, .40), (1.12, .045, .385), (.98, .036, .375)):
            if x < 1.75 or z != 1.12:
                run(M, [(x, .30, z + r + .006), (x, f + r * .7, z + r + .006), (x, f + r + .006, z), (x, f + r * .7, z - r - .006), (x, .30, z - r - .006)], .008, "steel", 6, .03)
        bolts_on(M, [(x, .355, .88), (x, .355, 1.39)], MUZZLE, .013, .010)
    # valve with a red wheel
    turnpart(M, [(.075, -.10), (.10, -.07), (.10, .07), (.075, .10)], (.45, .40, 1.30), X_, "steel", 14)
    run(M, [(.45, .40, 1.30), (.45, .62, 1.30)], .018, "steel", 8)
    ring = [(.45 + .115 * math.cos(a), .62, 1.30 + .115 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)]
    run(M, ring, .012, "red_", 8, ends=(False, False))
    for a in (0, 60, 120):
        run(M, [(.45 - .11 * math.cos(rad(a)), .62, 1.30 - .11 * math.sin(rad(a))), (.45 + .11 * math.cos(rad(a)), .62, 1.30 + .11 * math.sin(rad(a)))], .008, "red_", 6)
    # floodlight on its arm
    beam(M, (2.65, .22, 5.30), (2.65, .98, 5.46), .06, .07, "steel", "box", bev=.006)
    beam(M, (2.65, .24, 4.92), (2.65, .72, 5.38), .035, .035, "steel", "box", bev=.004)
    cube(M, 2.65, .225, 5.12, .20, .03, .58, "steel", .006)
    bolts_on(M, [(2.65 + a, .24, z) for a in (-.07, .07) for z in (4.88, 5.36)], MUZZLE, .014, .012)
    flood(M, S, (2.65, 1.10, 5.20), at(-.18, .55, -1), .23)
    run(M, [(2.68, .25, 5.38), (2.68, .55, 5.33), (2.67, .96, 5.36), (2.66, 1.02, 5.30)], .012, "hose", 6, .05)
    run(M, [(3.35, .205, 4.40), (3.35, .205, 5.38), (2.72, .205, 5.38)], .016, "steel", 8, .08)
    # junction box, conduit
    cube(M, 3.35, .26, 4.12, .44, .16, .58, "steel", .012, 2)
    pan(M, S, 3.35, .335, 4.12, .38, .52, "enamel", lambda d: (warn(d, 0, .10, .11), sign(d, [("400 V", 0, -.10, .06)], "rubber"), d.bolts(.028 * K, .010 * K), d.drips(3, .03 * K)), .014, bev=.004)
    cube(M, 3.56, .345, 4.12, .02, .03, .10, "steel", .004)
    run(M, [(3.25, .24, 3.84), (3.25, .24, 1.62)], .020, "steel", 8)
    run(M, [(3.35, .24, 3.84), (3.35, .24, 1.62)], .014, "hose", 8)
    for z in (3.4, 2.7, 2.0):
        cube(M, 3.30, .235, z, .19, .04, .03, "steel", .004)
    # warning sign on stand-offs
    pan(M, S, 1.62, .245, 3.05, .86, .46, "enamel", notice, .010, bev=.003, cut=.02)
    for a in (-.36, .36):
        for b in (-.17, .17):
            run(M, [(1.62 + a, .15, 3.05 + b), (1.62 + a, .262, 3.05 + b)], .009, "steel", 6)
    # louvred vent high on the left
    cube(M, -3.05, .20, 5.08, .92, .14, .60, "steel", .010)
    for i in range(7):
        cube(M, -3.05, .285, 4.86 + i * .073, .82, .07, .008, "enamel", .002, pitch=-38)
    # tools of the trade: a hose coil and a jerrycan-sized drip tray
    for i in range(4):
        R = .24 - .012 * i
        run(M, [(-2.75 + R * math.cos(a), .43 + .032 * i, 2.18 + R * math.sin(a) - .02 * i) for a in np.linspace(0, 2 * math.pi, 25)], .018, "hose", 8, ends=(False, False))
    run(M, [(-2.52, .52, 2.12), (-2.50, .52, 1.75), (-2.42, .50, 1.55), (-2.44, .50, 1.44)], .018, "hose", 8, .1)
    beam(M, (-2.75, .18, 2.44), (-2.75, .56, 2.44), .10, .05, "steel", "box", bev=.006)


def build_kourou_wall():
    red = ((.46, .035, .022), (.33, .022, .016))
    return build_place("Kourou Wall", 4.0, {"kwall_shell": shell, "kwall_fittings": fittings}, res=1250, use=("concrete",), paints={"red_": red},
                       paint=((.560, .565, .530), (.430, .440, .410)), aged=(.66, .64, .58), second=((.330, .345, .330), (.250, .265, .255)), accent=((.640, .390, .030), (.520, .300, .022)), mark=(.050, .085, .115), mark2=(.62, .60, .54),
                       wear=.010, grime=.95, dust=.22, streak=(.62, (.21, .115, .055)), dusty=.35)


if __name__ == "__main__":
    finish(build_kourou_wall(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
