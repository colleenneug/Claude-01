# ============================================================================
#  DOCK SECTION  (id: dock_section)   harbour quay, 8 m wide
#  Concrete quay wall with tyre fenders on chains, bollards and mooring rope,
#  rusty railing, seaweed up to the high-water mark, four stacked containers.
#  z = 0 is low water, the deck is at 2.6 m. Bone: root
# ============================================================================
# needs: cars
ID = "dock_section"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
TOP = 2.60


def face_art(words=()):
    def art(d):
        g = d.rng.uniform
        shutter(d, [("y", .12), ("x", 0)], (1.2, .75), 3, 5)
        for t, x, y, h in words:
            d.text(t, x * K, y * K, h * K, 0, "decal", .20)
        n = noise2(d, .9)
        d.paint("glow", d.y - (-.05 + .22 * n) * K, 1.0, .10 * K)               # slime up to the high-water mark
        d.paint("scuff", d.y - (.28 + .25 * n) * K, .85, .16 * K)
        weep(d, "stain", [(g(-2, 2), 1.02) for _ in range(12)], (.5, 1.6), (.02, .09), .8)
        weep(d, "run", [(g(-2, 2), g(.6, 1.0)) for _ in range(5)], (.3, 1.2), (.015, .05), .9)
        weep(d, "glow", [(g(-2, 2), g(.1, .5)) for _ in range(9)], (.4, .9), (.03, .09), .9)
        for _ in range(110):                                                  # barnacles
            x, y, r = g(-.5, .5) * d.w, -d.t * .5 + abs(d.rng.normal(0, .42)) * K, g(.006, .014) * K
            d.raise_(d.disc(x, y, r), .0045, r * .8)
            d.sink(d.disc(x, y, r * .35), .004, r * .2)
            d.paint("decal", d.disc(x, y, r), .55, r * .4)
    return art


def quay(M, S):
    for x, w in ((-2, ()), (2, ())):
        pan(M, S, x, -.03, 1.12, 3.985, 2.24, "concrete", face_art(w), .06, bev=.012, step=.5, seed=int(3 + x))
    cube(M, 0, -4.19, 1.267, 7.86, 8.22, 2.533, "concrete", .02)
    for s in (-1, 1):                                                         # ends, where the next piece joins on
        pan(M, S, s * 3.93, -4.19, 1.265, 8.20, 2.50, "concrete", lambda d: (shutter(d, [("x", -1.4), ("x", 1.4)], (1.2, .75), 3, 5), d.paint("glow", d.y - (-.25 + .22 * noise2(d, .9)) * K, 1.0, .10 * K), weep(d, "stain", [(d.rng.uniform(-4, 4), 1.2) for _ in range(14)], (.4, 1.5), (.02, .09), .8)), .05, "right" if s > 0 else "left", bev=.012, step=.8, seed=50 + s)
    # coping stones with a steel nosing
    for i in range(4):
        x = -3 + 2 * i
        pan(M, S, x, -.36, TOP - .165, 1.985, .84, "concrete", lambda d: (shutter(d, [], None, 1, 4), hazard(d, np.abs(d.y + .30 * K) - .085 * K, .30), d.paint("scuff", blotch(d, d.rng.uniform(-.5, .5) * K, .1 * K, .30 * K), .9, .05 * K)), .165, "up", bev=.018, step=.5, seed=20 + i)
        pan(M, S, x, .055, TOP - .165, 1.985, .315, "concrete", lambda d: (shutter(d, [], None, 0, 3), d.text(("", "BERTH 04", "", "")[i], .225 * K, -.035 * K, .102 * K, 0, "decal", .20), weep(d, "run", [(d.rng.uniform(-.9, .9), .14) for _ in range(4)], (.1, .3), (.01, .04), .9)), .02, bev=.012, step=.5, seed=30 + i)
    beam(M, (-3.99, .070, TOP - .030), (3.99, .070, TOP - .030), .10, .10, "rusty", "L", .014, up=(0, 0, -1))
    # deck
    for i in range(4):
        for j, (f0, f1) in enumerate(((-.79, -2.9), (-2.9, -5.6), (-5.6, -8.3))):
            def deckart(d, i=i, j=j):
                g = d.rng.uniform
                shutter(d, [], None, 2, 2)
                for _ in range(2 if j == 0 else 1):
                    q = blotch(d, g(-.4, .4) * d.w, g(-.4, .4) * d.t, g(.18, .55) * K, .8)
                    d.paint("scuff", q, 1.0, .06 * K)
                    d.sink(q, .0012, .02 * K)
                d.scorch(g(-.4, .4) * d.w, g(-.4, .4) * d.t, .3 * K, .4, 0)
                if j == 0:
                    d.paint("accent", np.abs(d.y - d.t * .5 + 1.62 * K) - .05 * K, .9)
            pan(M, S, -3 + 2 * i, (f0 + f1) / 2, TOP - .07, 1.99, f0 - f1 - .01, "concrete", deckart, .06, "up", bev=.010, step=.7, seed=40 + i * 3 + j)
    for f in (-1.35, -2.12):                                                  # crane rail sunk into the deck
        beam(M, (-3.99, f, TOP - .035), (3.99, f, TOP - .035), .075, .09, "steel", "I", .02)
        for s in (-1, 1):
            cube(M, 0, f + s * .068, TOP - .020, 7.98, .028, .030, "rusty", .004)
    # oak piles in front of the wall, strapped to it
    for x in (-3.75, -1.32, 1.32, 3.75):
        cube(M, x, .16, 1.28, .26, .26, 2.56, "wood_z", .025, 2)
        cube(M, x, .16, 2.575, .27, .27, .05, "rusty", .010)
        for z in (.45, 1.95):
            cube(M, x, .165, z, .30, .292, .075, "rusty", .006)
            bolts_on(M, [(x - .08, .312, z), (x + .08, .312, z)], MUZZLE, .022, .022, "rusty")
            for s in (-1, 1):
                cube(M, x + s * .22, .012, z, .16, .022, .075, "rusty", .004)
                bolts_on(M, [(x + s * .25, .022, z)], MUZZLE, .020, .020, "rusty")


def fenders(M, S):
    for i, (x, z, r, lean) in enumerate(((-2.53, 1.48, .56, 3), (0, 1.38, .60, -4), (2.53, 1.52, .55, 6))):
        tyre(M, (x, .175, z), r, .27, 1, 0, ("hose", "rusty"), 5, RT, False, 90, lean, .52, rim=False)
        for s in (-1, 1):                                                     # two chains to eyes in the coping
            e = (x + s * .34, .085, TOP - .16)
            turnpart(M, [(.055, 0), (.055, .014), (.040, .020)], (e[0], .060, e[2]), MUZZLE, "rusty", 12)
            run(M, [(e[0], .075, e[2] + .03), (e[0], .125, e[2] + .03), (e[0], .125, e[2] - .03), (e[0], .075, e[2] - .03)], .012, "rusty", 6, .02)
            a = (x + s * r * .44, .20, z + r * .78)
            chain(M, [(e[0], .115, e[2] - .02), tuple((np.array(e) + np.array(a)) / 2 + np.array((s * .02, .05, 0))), a, (a[0] - s * .02, .33, a[2] - .06), (a[0] - s * .03, .29, a[2] - .17), (a[0] - s * .03, .10, a[2] - .19)], .095, .0105)
    g = np.random.default_rng(12)
    for i in range(150):                                                      # seaweed: thick low down, straps on piles, tyres and wall
        x = g.uniform(-3.9, 3.9)
        z = .30 + abs(g.normal(0, .42))
        f = .035
        if i % 4 == 0:
            x = float(g.choice([-3.75, -1.32, 1.32, 3.75])) + g.uniform(-.13, .13)
            f = .295
            z = g.uniform(.35, 1.15)
        L = min(z - .02, g.uniform(.16, .55))
        if L > .08:
            kelp(M, (x, f, z), L, g.uniform(.022, .055), i)
    for i in range(34):                                                       # weed at the foot of the tyres
        x0 = float(g.choice([-2.53, 0, 2.53]))
        a = g.uniform(-1, 1)
        kelp(M, (x0 + .52 * math.sin(a), .22 + g.uniform(0, .14), 1.44 - .56 * math.cos(a)), g.uniform(.15, .45), g.uniform(.02, .045), 300 + i)
    # ladder in its slot
    for s in (-1, 1):
        beam(M, (-3.2 + s * .22, .105, .1), (-3.2 + s * .22, .105, TOP + .02), .065, .014, "rusty", "box", up=(0, 1, 0))
        run(M, [(-3.2 + s * .22, .105, TOP), (-3.2 + s * .22, .06, TOP + .45), (-3.2 + s * .22, -.12, TOP + .72), (-3.2 + s * .22, -.42, TOP + .72), (-3.2 + s * .22, -.45, TOP + .02)], .021, "yellow_", 9, .12)
    for i in range(9):
        run(M, [(-3.42, .105, .25 + .28 * i), (-2.98, .105, .25 + .28 * i)], .013, "rusty", 8)


def bollard(M, x, f, turns=0):
    turnpart(M, [(.27, 0), (.27, .030), (.20, .045), (.155, .10), (.140, .20), (.145, .30), (.175, .36), (.215, .395), (.225, .435), (.205, .480), (.13, .515), (0, .525)], (x, f, TOP), Z_, "blue", 28, caps=(False, False))
    bolts_on(M, [(x + .225 * math.cos(a), f + .225 * math.sin(a), TOP + .030) for a in np.linspace(0, 6.283, 7)[:-1]], Z_, .024, .026, "rusty")
    for s in (-1, 1):                                                         # horns
        run(M, [(x, f, TOP + .27), (x + s * .30, f, TOP + .29)], lambda k: .050 - .010 * k, "blue", 10)
        turnpart(M, [(0, .02), (.052, .012), (.055, -.01), (.040, -.02)], (x + s * .30, f, TOP + .29), X_ * s, "blue", 12)


def rope(M, pts, r=.022):
    """Three-strand rope."""
    P = np.array([g3(*p) for p in pts])
    Q = P
    for k in range(3):
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))] / K
        out = []
        for i, p in enumerate(Q):
            t = unit(Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)])
            a = unit(np.cross(t, Z_ if abs(t @ Z_) < .9 else X_))
            b = np.cross(t, a)
            h = L[i] / .20 * 2 * math.pi + k * 2.0944
            out.append(p + (a * math.cos(h) + b * math.sin(h)) * r * .50 * K)
        grid_tube(M, rings_along(out, lambda i: [(r * .60 * K * math.cos(q), r * .60 * K * math.sin(q)) for q in np.linspace(0, 6.2832, 6)[:-1]]), "rope", RT)


def on_deck(M, S):
    bollard(M, -1.95, -.52)
    bollard(M, 2.05, -.52)
    spin_ = lambda c, R, z0, z1, n, a0=0.0, m=22: [(c[0] + R * math.cos(a0 + 6.2832 * i / m), c[1] + R * math.sin(a0 + 6.2832 * i / m), z0 + (z1 - z0) * i / (n * m)) for i in range(int(n * m) + 1)]
    A = spin_((2.05, -.52), .185, TOP + .10, TOP + .24, 3, 1.4)                # three turns round the bollard, then over the edge
    e = A[-1]
    rope(M, A)
    rope(M, sag((2.05 + .183, -.50, TOP + .10), (2.62, .10, TOP + .035), .02, 9) + [(2.66, .15, TOP - .02), (2.70, .185, TOP - .2), (2.76, .19, TOP - .8), (2.86, .20, 1.0), (2.95, .22, .4), (3.0, .24, .02)])
    C = []
    for k in range(5):                                                        # the rest lies in a coil
        C += spin_((1.20, -1.02), .34 - .030 * k + .008 * math.sin(k * 5), TOP + .030 + .016 * k, TOP + .040 + .016 * k, .97, .5 + k)
    rope(M, [e, (1.80, -.72, TOP + .10), (1.66, -.80, TOP + .03)] + C)
    # rusty railing, one length hit by something
    handrail(M, [(-3.95, -1.0, TOP), (-3.95, -.20, TOP), (-3.52, -.20, TOP)], 1.05, "rusty", 1.0, .024)
    handrail(M, [(3.05, -.20, TOP), (3.95, -.20, TOP)], 1.05, "rusty", .9, .024)
    run(M, [(3.05, -.20, TOP + 1.05), (2.82, -.16, TOP + .98), (2.62, -.02, TOP + .72), (2.55, .05, TOP + .40)], .024, "rusty", 8, .1)
    run(M, [(3.05, -.20, TOP + .55), (2.86, -.18, TOP + .53), (2.74, -.10, TOP + .42)], .022, "rusty", 8, .08)
    # lamp post and lifebuoy
    x, f = 3.62, -2.62
    turnpart(M, [(.16, 0), (.16, .02), (.095, .035), (.085, .60), (.070, .64), (.052, 3.9), (.046, 4.6)], (x, f, TOP), Z_, "blue", 16)
    bolts_on(M, [(x + .125 * math.cos(a), f + .125 * math.sin(a), TOP + .02) for a in (.8, 2.4, 3.9, 5.5)], Z_, .016, .018, "rusty")
    run(M, [(x, f, TOP + 4.5), (x, f + .1, TOP + 4.72), (x, f + .55, TOP + 4.86), (x, f + .85, TOP + 4.84)], .032, "blue", 12, .15)
    q = place((x, f + 1.02, TOP + 4.82), 0, 4)
    box(M, (g3(*q(0, 0, 0)), q.X, q.F, q.Z), (.24 * K, .56 * K, .10 * K), "enamel", RT, .035 * K, 3, taper=(.7, .85))
    box(M, (g3(*q(0, .02, -.055)), q.X, q.F, q.Z), (.18 * K, .42 * K, .020 * K), "warm", RT, .006 * K, 1)
    x, f = -3.45, -1.75
    for s in (-1, 1):
        cube(M, x + s * .28, f, TOP + .75, .06, .06, 1.5, "rusty", .006)
    pan(M, S, x, f + .035, TOP + 1.02, .74, .86, "enamel", lambda d: (d.groove(np.abs(d.rim - .02 * K), .004 * K, .001), d.paint("accent", d.box(0, .355 * K, .70 * K, .13 * K)), d.text("DEEP WATER", 0, .355 * K, .062 * K, 0, "decal"), flake(d, .22, .25)), .014, bev=.004)
    n = 40
    rings = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        c, o = np.array((x + .235 * math.cos(a), f + .115, TOP + .94 + .235 * math.sin(a))), np.array((math.cos(a), 0, math.sin(a)))
        rings.append([g3(*(c + o * .062 * math.cos(b) + np.array((0, .055 * math.sin(b), 0)))) for b in np.linspace(0, 6.2832, 13)[:-1]])
    for k in range(4):                                                        # white ring, red quarters
        i0 = k * 10
        grid_tube(M, rings[i0:i0 + 7], "white_", RT, (True, True))
        grid_tube(M, rings[i0 + 6:i0 + 11], "red_", RT, (True, True))
    run(M, [(x + .305 * math.cos(a) * (1 + .06 * math.sin(a * 4 + 1.5)), f + .15, TOP + .94 + .305 * math.sin(a) * (1 + .06 * math.sin(a * 4 + 1.5))) for a in np.linspace(0, 6.2832, 33)], .007, "rope", 5, ends=(False, False))
    # drain, pallet with fish boxes, a wet crate
    for i in range(16):
        cube(M, -.5 + .066 * i, -2.60, TOP - .012, .018, .30, .030, "rusty", .003)
    for s in (-1, 1):
        cube(M, -.005, -2.60 + s * .165, TOP - .008, 1.10, .030, .034, "rusty", .004)
    q = place((-1.75, -2.28, TOP), 12)
    for a in (-.38, 0, .38):
        box(M, (g3(*q(0, a, .045)), q.X, q.F, q.Z), (1.15 * K, .09 * K, .075 * K), "wood", RT, .004 * K, 1)
    for i in range(7):
        box(M, (g3(*q(-.51 + .17 * i, 0, .094)), q.X, q.F, q.Z), (.125 * K, .92 * K, .022 * K), "wood_f", RT, .003 * K, 1)
    for i, (a, b, c, y, m) in enumerate(((-.26, -.20, 0, 2, "yellow_"), (.32, -.18, 0, -4, "blue"), (-.25, .25, 0, -2, "blue"), (-.24, -.18, .21, 7, "yellow_"), (.33, .26, 0, 3, "yellow_"))):       # stacking fish boxes, open on top
        t = q(a, b, .106 + c)
        r = place(t, 12 + y)
        for u, v, w, l in ((0, .19, .52, .016), (0, -.19, .52, .016), (.252, 0, .016, .38), (-.252, 0, .016, .38)):
            box(M, (g3(*r(u, v, .10)), r.X, r.F, r.Z), (w * K, l * K, .20 * K), m, RT, .004 * K, 1)
            box(M, (g3(*r(u * 1.03, v * 1.04, .188)), r.X, r.F, r.Z), ((w + .02) * K, (l + .016) * K, .024 * K), m, RT, .004 * K, 1)
        box(M, (g3(*r(0, 0, .012)), r.X, r.F, r.Z), (.50 * K, .37 * K, .012 * K), m, RT, .002 * K, 1)


def stack(M, S):
    container(M, S, (.55, -4.45, TOP), 0, "red_", "EBCU 417 209 3", seed=2, lite=True, old=.38, dents=[(1, .8, .9, .8, .10)])
    container(M, S, (-.55, -7.02, TOP), 180, "blue", "EBCU 226 840 1", seed=5, lite=True, old=.32)
    container(M, S, (-.50, -4.52, TOP + 2.591), 180, "green_", "EBCU 530 118 6", seed=8, lite=True, old=.30, dents=[(-1, -1.2, 1.4, .9, .09)])
    container(M, S, (.30, -7.08, TOP + 2.591), 2, "yellow_", "EBCU 903 772 4", seed=11, lite=True, old=.34)


def build_dock_section():
    paints = {"red_": ((.330, .070, .042), (.245, .050, .030)), "green_": ((.095, .185, .130), (.068, .135, .095)), "yellow_": ((.560, .330, .050), (.440, .250, .036)), "white_": ((.62, .60, .55), (.50, .48, .43))}
    return build_place("Dock Section", 4.0, {"dock_quay": lambda M, S: (quay(M, S), fenders(M, S)), "dock_things": on_deck, "dock_stack": stack}, res=1150, use=("concrete", "rusty", "wood", "wood_z", "wood_f", "leaf"), paints=paints,
                       cloths=dict(rope=((.240, .215, .165), (.360, .325, .255))), paint=((.42, .43, .42), (.33, .34, .33)), second=((.050, .115, .165), (.036, .082, .122)), mark=(.58, .57, .53), accent=((.52, .33, .03), (.40, .25, .02)),
                       algae=((.040, .062, .020), (.085, .105, .032)), leaf=((.034, .038, .010), (.088, .078, .020)), concrete=((.185, .185, .178), (.275, .272, .258), (.090, .088, .080)), dirt=(.045, .045, .036), wear=.012)


if __name__ == "__main__":
    finish(build_dock_section(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
