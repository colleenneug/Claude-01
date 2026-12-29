# needs: home
# needs: household
# ============================================================================
#  BATHROOM BASIN  (id: bathroom_basin)   vanity unit, 1.1 m wide
#  White ceramic basin set in a grey stone top, chrome tap, painted cabinet
#  with a door left ajar, toothbrush cup, soap dish. Back edge to the wall.
#  Bone: root
# ============================================================================
ID = "bathroom_basin"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, T = 1.10, .56, .80                                                      # width, depth, height of the stone top
BX, BF = -.13, .025                                                           # middle of the basin


def cabinet(M, S):
    x0, x1, f0, f1, z0, z1 = -W / 2 + .010, W / 2 - .010, -D / 2 + .004, D / 2 - .034, .085, T - .030
    t = .018
    xs = x1 - .345                                                            # doors on the left, drawers on the right
    for x in (x0 + t / 2, xs, x1 - t / 2):
        cube(M, x, (f0 + f1) / 2, (z0 + z1) / 2, t, f1 - f0, z1 - z0, "cupboard", .0015)
    cube(M, (x0 + x1) / 2, (f0 + f1) / 2, z0 + t / 2, x1 - x0 - 2 * t, f1 - f0 - .004, t, "cupboard", .0015)
    cube(M, (x0 + x1) / 2, f0 + .004, (z0 + z1) / 2, x1 - x0 - .01, .006, z1 - z0 - .01, "cupboard", .001)
    cube(M, (x0 + xs) / 2, (f0 + f1) / 2 - .06, .42, xs - x0 - 1.5 * t, f1 - f0 - .14, .016, "cupboard", .0015)
    cube(M, (x0 + x1) / 2, f1 - .055, z0 / 2, x1 - x0 - .06, .018, z0, "cupboard", .002)              # plinth, set back
    for x in (x0 + .05, x1 - .05):
        cube(M, x, f0 + .12, z0 / 2, .05, .05, z0, "black_", .003)
    # doors and drawers
    q = place((0, f1, 0))
    dw, dh = (xs - x0) / 2 + .003, z1 - z0 - .006
    zc = (z0 + z1) / 2
    shaker(M, S, sub(q, x0 + dw / 2 + .001, 0, zc), dw - .004, dh, handle=("up", dw / 2 - .035, dh * .22), hmat="chrome", seed=2)
    h = sub(q, xs + .006, 0, zc, -13)                                         # hung on its right side, 13 degrees open

    shaker(M, S, sub(h, -dw / 2, 0, 0), dw - .004, dh, handle=("up", -dw / 2 + .035, dh * .22), hmat="chrome", seed=3)
    hs = [(.150, .1), (.215, .3), (.300, .5)]
    z = z1 - .003
    for i, (k, _) in enumerate(hs):
        k = k / .665 * dh
        shaker(M, S, sub(q, (xs + x1) / 2 + .005, .0 if i != 1 else .014, z - k / 2), x1 - xs - .001, k - .005, fr=.045, handle=("bar", 0, 0), hmat="chrome", seed=5 + i)
        z -= k
    # what is inside, seen through the gap
    bottle(M, (xs - .10, .06, z0 + t), .036, .24, "pl_blue", "pl_red")
    bottle(M, (xs - .20, .12, z0 + t), .040, .20, "pl_yellow", "pl_white")
    for i, (x, f, z) in enumerate(((xs - .11, .05, .428), (xs - .235, .06, .428), (xs - .17, .055, .428 + .100))):
        turnpart(M, [(.020, 0), (.054, 0), (.0555, .003), (.0555, .096), (.054, .099), (.020, .099)], (x, f, z), Z_, "roll_", 26, caps=(False, False))
        turnpart(M, [(.0185, .001), (.0205, .001), (.0205, .098), (.0185, .098)], (x, f, z), Z_, "case", 18, caps=(False, False), drawn=False)


def top(M, S):
    q = place((0, 0, T))
    bw, bl = .50, .375
    slab_with_hole(M, q, W, D, .030, (bw - .030, bl - .030, .130, BX, BF), "stonetop", .010, .004)
    cube(M, 0, -D / 2 + .010, T + .049, W, .020, .100, "stonetop", .003, 2)
    # the basin: a rolled rim standing on the stone, steep sides, a soft floor
    o = sub(q, BX, BF, 0)
    rim = [(bw - .004, bl - .004, .146, 0), (bw, bl, .148, .004), (bw, bl, .148, .010), (bw - .005, bl - .005, .146, .0145), (bw - .016, bl - .016, .142, .0165), (bw - .034, bl - .034, .134, .0155), (bw - .046, bl - .046, .128, .010)]
    tub(M, o, rim + hollow(bw - .052, bl - .052, .124, .002, .125, .100, .085, .040, 10, .42), "porcelain", n=9)
    plughole(M, sub(o, 0, 0, -.1225), .023)
    for x in (-.012, 0, .012):                                                # overflow slot under the front rim
        turnpart(M, [(.0040, 0), (.0040, .001), (0, .001)], sub(o, x, -.146, -.028)(0, 0, 0), unit(o.F + o.Z * .30), "dark", 10, wear=False)
    mixer(M, sub(q, BX, -.205, 0), .165, .135, on=14)
    # toothbrush cup: three brushes, one of them small; a tube squeezed from the middle
    c = sub(q, .265, -.150, 0)
    turnpart(M, [(0, .002), (.032, .002), (.034, 0), (.036, .003), (.0385, .092), (.0375, .0945), (.0355, .092), (.0330, .010), (0, .008)], c(0, 0, 0), c.Z, "pl_mint", 32, caps=(False, False))
    turnpart(M, [(.0372, .030), (.0376, .030), (.0381, .044), (.0377, .044)], c(0, 0, 0), c.Z, "pl_blue", 32, caps=(False, False), wear=False)
    for i, (a, tl, L, m) in enumerate(((20, 14, .185, "pl_red"), (150, 12, .190, "pl_blue"), (265, 15, .150, "pl_green"))):
        b = sub(c, .018 * math.cos(rad(a + 180)), .018 * math.sin(rad(a + 180)), .010, a - 90, -tl)
        P = [(0, 0, 0), (0, 0, L * .45), (0, .002, L * .62), (0, 0, L * .78), (0, 0, L)]
        R = [[np.array(g3(*b(u, y + v, z))) for u, v in rounded(w, t_, t_ * .42, 2)] for (x, y, z), w, t_ in zip(path_points([np.array(p) for p in P], 9), (.009, .012, .012, .010, .007, .007, .009, .0125, .010), (.006, .007, .007, .006, .005, .005, .005, .0055, .005))]
        grid_tube(M, R, m, RT)
        for j in range(3):
            bx(M, b, 0, .0075, L * (.86 + .045 * j), .0100, .0095, .0062, "bristle" if j != 1 else "pl_white", .0008)
    tb = sub(q, .395, .055, 0, 24)
    R = []
    for k, w, h in ((0, .048, .003), (.10, .046, .009), (.30, .042, .020), (.45, .037, .014), (.62, .035, .023), (.86, .032, .027), (.93, .022, .022), (.94, .014, .014)):
        R.append([np.array(g3(*tb(-.075 + .150 * k, a, .001 + h / 2 + b))) for a, b in rounded(w, h, min(w, h) * .46, 4)])
    grid_tube(M, R, "pl_white", RT)
    turnpart(M, [(.0085, 0), (.0095, .002), (.0085, .022), (0, .023)], tb(.067, 0, .015), tb.X, "pl_red", 16)
    bx(M, tb, .0, .0, .0215, .055, .018, .0016, "pl_red", .0005)
    # soap dish and a used bar of soap
    d = sub(q, .285, .115, 0, -12)
    tub(M, d, [(.098, .066, .028, 0), (.108, .074, .032, .003), (.126, .090, .040, .017), (.128, .092, .041, .0185), (.125, .089, .040, .0195), (.118, .082, .036, .017), (.100, .066, .028, .0065), (.070, .040, .016, .0055)], "porcelain", n=6)
    tub(M, sub(d, .003, .001, .0065, 14, 2), [(.052, .028, .013, 0), (.066, .040, .018, .004), (.070, .043, .020, .011), (.064, .038, .018, .018), (.044, .022, .010, .0215)], "soap", n=6, under=True)
    # drops and a small pool left on the stone
    g = np.random.default_rng(4)
    for i in range(26):
        a, r = g.uniform(0, 6.283), g.uniform(.0018, .0052)
        x, f = BX + (bw / 2 + g.uniform(.015, .13)) * math.cos(a), BF + (bl / 2 + g.uniform(.012, .05)) * math.sin(a)
        if abs(f) < D / 2 - .03 and f > -.17:
            turnpart(M, [(r, 0), (r * .8, r * .28), (r * .4, r * .42), (0, r * .46)], (x, f, T), Z_, "drop", 9, wear=False, caps=(False, False))
    # hair band and comb
    cb = sub(q, -.455, .080, .001, 64)
    bx(M, cb, 0, .009, .0020, .130, .009, .0038, "pl_black", .0012, 2)
    for i in range(30):
        bx(M, cb, -.062 + .00428 * i, -.0055, .0020, .0019, .021, .0026, "pl_black", .0004)


def build_bathroom_basin():
    tinted("drop", (.30, .32, .33), (.36, .38, .39), .04, 5, 0)
    tinted("roll_", (.68, .66, .61), (.62, .60, .55), .92, 40, .0008)
    paints = daily()
    return build_place("Bathroom Basin", .72, {"basin": lambda M, S: (cabinet(M, S), top(M, S))}, res=1700, use=("cupboard", "stonetop", "porcelain", "chrome", "soap", "drop", "roll_", "paper", *PLASTIC), paints=paints, walls=CASES,
                       cloths=dict(bristle=((.62, .62, .60), (.72, .72, .70))), cupc=((.50, .545, .520), (.445, .490, .470)), accent=((.10, .22, .50), (.08, .18, .42)), mark=(.05, .05, .055), wear=.004, dusty=.06, dustcol=(.45, .42, .37), dirt=(.11, .10, .085))


if __name__ == "__main__":
    finish(build_bathroom_basin(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
