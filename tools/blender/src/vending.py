# ============================================================================
#  VENDING MACHINE  (id: vending)   station food machine, 1.95 m tall
#  A battered steel cabinet with a window full of packets, a flickering screen,
#  a keypad and a dented delivery flap. Bones: root, flap
# ============================================================================
ID = "vending"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, H = 1.02, .80, 1.95


def cabinet(M, S):
    # hollow shell: back, sides, top, bottom, so that the shelves are really inside
    cube(M, 0, -D / 2 + .02, H / 2 + .04, W, .04, H - .08, "enamel", .010)
    for s in (-1, 1):
        cube(M, s * (W / 2 - .02), 0, H / 2 + .04, .04, D, H - .08, "enamel", .012, 2)
        pan(M, S, s * W / 2, 0, .92, D - .10, 1.50, "enamel", side, .014, "right" if s > 0 else "left", bev=.005, step=.4, cut=.04)
    cube(M, 0, 0, H - .06, W, D, .12, "blue", .022, 2)
    cube(M, 0, 0, .13, W, D, .10, "blue", .014, 2)
    cube(M, 0, -.02, .04, W - .08, D - .10, .08, "dark", .006)
    for x in (-.42, .42):
        for f in (-.32, .32):
            drum(M, (x, f, 0), Z_, .035, .05, "steel", 12, .004)
    grille(M, 0, -D / 2 - .001, .45, .62, .34, 8, "steel", "back", .03, .03)
    run(M, [(-.36, -D / 2 - .01, .30), (-.36, -D / 2 - .06, .28), (-.40, -D / 2 - .08, .02), (-.62, -D / 2 - .10, .012)], .012, "hose", 8, .05)
    # front: right-hand column with the works, frame round the window
    f = D / 2
    cube(M, .355, f - .14, 1.03, .28, .28, 1.62, "blue", .010)
    cube(M, -.485, f - .03, 1.03, .05, .06, 1.62, "blue", .010, 2)
    cube(M, .195, f - .03, 1.13, .045, .06, 1.42, "steel", .008, 2)
    cube(M, -.145, f - .03, 1.805, .66, .06, .07, "blue", .010, 2)
    cube(M, -.145, f - .06, .305, .66, .12, .23, "blue", .012, 2)
    pan(M, S, 0, f + .001, H - .06, W - .06, .095, "screen", lambda d: (d.paint("glow", -np.ones_like(d.x), .16), d.text("HOT MEALS  COLD DRINKS", 0, 0, .042 * K, 0, "decal", .18), d.paint("accent", np.abs(d.rim - .008 * K) - .002 * K)), .010, bev=.003, step=.4)


def side(d):
    skin(.8, hatch=0, vent=0, notes=0, rivets=1)(d)
    # faded picture: a bowl with steam
    y0 = .12 * K
    bowl = np.maximum(d.disc(0, y0, .21 * K), d.y - y0)
    d.paint("accent", bowl, 1.0)
    d.paint("decal", np.maximum(np.abs(d.y - y0 - .012 * K) - .012 * K, np.abs(d.x) - .235 * K))
    for x in (-.09, 0, .09):
        d.paint("decal", np.maximum(np.abs(d.x - x * K - .020 * K * np.sin((d.y - y0) / K * 26 + x * 30)) - .010 * K, np.abs(d.y - y0 - .16 * K) - .10 * K), 1.0, .003)
    d.text("NOODLES", 0, -.24 * K, .080 * K, 0, "decal")
    d.text("SINCE DAY ONE", 0, -.36 * K, .030 * K, 0, "decal")
    flake(d, .46, .22, "trim", streaks=6)
    d.dents(4, (.05 * K, .11 * K), .010 * K)
    d.scuffs(5, (.08 * K, .3 * K))


def works(M, S):
    f = D / 2
    x = .355
    pan(M, S, x, f, 1.03, .270, 1.60, "enamel", lambda d: (plain(.5, .02)(d), flake(d, .34, .12, "trim", streaks=3), d.scuffs(4, (.05 * K, .2 * K))), .012, bev=.004, step=.4)
    f += .012
    # screen, tilted hood
    cube(M, x, f + .010, 1.53, .240, .035, .30, "dark", .010, 2)
    pan(M, S, x, f + .026, 1.53, .200, .255, "screen", glitch, .003, bev=.001, step=.2)
    cube(M, x, f + .035, 1.695, .25, .075, .016, "steel", .004)
    # keypad, slot, card reader, coin return
    for i in range(3):
        for j in range(4):
            cube(M, x - .060 + .040 * i, f + .008, 1.315 - .036 * j, .030, .016, .026, "keys", .003)
    cube(M, x + .085, f + .008, 1.26, .042, .030, .13, "dark", .006, 2)
    cube(M, x + .085, f + .024, 1.27, .032, .004, .006, "strip", .001)
    pan(M, S, x, f, 1.115, .20, .055, "blue", lambda d: sign(d, [("TAP CARD", 0, 0, .021)], "decal"), .004, bev=.001)
    cube(M, x, f + .010, 1.02, .11, .022, .045, "steel", .006, 2)
    cube(M, x, f + .0215, 1.02, .070, .002, .008, "dark", .0005)
    turnpart(M, [(.018, 0), (.018, .014), (.013, .018), (0, .019)], (x + .085, f, 1.02), MUZZLE, "red_", 16)
    cube(M, x, f + .006, .84, .13, .016, .10, "dark", .004)
    cube(M, x, f + .013, .805, .11, .022, .012, "steel", .003)
    # taped note and stickers
    pan(M, S, x + .015, f, .60, .17, .22, "paper", lambda d: (sign(d, [("SLOT B4", 0, .055, .022), ("STICKS", 0, .022, .022), ("KICK HERE", 0, -.030, .018)], "decal"), d.paint("accent", d.box(0, .102 * K, .05 * K, .018 * K, 4)), d.paint("decal", d.box(0, -.068 * K, .006 * K, .030 * K))), .0015, bev=.0005, tilt=1, spin=-4)
    # delivery flap (on its hinge) in the lower left
    cube(M, -.145, D / 2 + .004, .305, .56, .010, .19, "dark", .003)
    flap(M, S)


def flap(M, S):
    def art(d):
        d.text("PUSH", 0, -.020 * K, .040 * K, 0, "decal")
        d.sink(d.box(0, .045 * K, .30 * K, .026 * K, 0, .012 * K), .0022)
        d.dents(7, (.03 * K, .08 * K), .012 * K)
        d.scrapes(16, (.03 * K, .16 * K), (.0006 * K, .0022 * K))
    cube(M, -.145, D / 2 + .016, .305, .53, .012, .165, "steel", .004, 2, bone="flap")
    pan(M, S, -.145, D / 2 + .021, .305, .52, .155, "steel", art, .003, bev=.001, step=.2, bone="flap")
    run(M, [(-.42, D / 2 + .014, .392), (.13, D / 2 + .014, .392)], .007, "steel", 8, bone="flap")


def glitch(d):
    """Screen that is on its last legs: menu page torn sideways in bands."""
    x0 = d.x.copy()
    for y, h, s in ((.055, .012, .035), (.010, .006, -.05), (-.050, .018, .022)):
        d.x = np.where(np.abs(d.y - y * K) < h * K, d.x + s * K, d.x)
    d.text("MENU", 0, .098 * K, .026 * K, 0, "decal", .16)
    for i, t in enumerate(("RAMEN", "BROTH", "RICE", "TEA", "COFFEE")):
        y = (.058 - .034 * i) * K
        d.text(t, -.040 * K, y, .015 * K, 0, "glow", .17)
        d.text("%d.%d" % (2 + i % 3, (i * 5) % 9), .062 * K, y, .015 * K, 0, "accent", .17)
    d.x = x0
    d.paint("glow", d.box(0, -.110 * K, .16 * K, .012 * K), .9)
    for y in np.arange(-.126, .126, .0042):                                   # scan lines, brighter where the picture rolls
        d.paint("glow", np.abs(d.y - y * K) - .0009 * K, .04 + .10 * (abs(y + .012) < .022), .0003)
    for _ in range(26):
        g = d.rng.uniform
        d.paint("glow", d.box(g(-.09, .09) * K, g(-.12, .12) * K, g(.004, .035) * K, .0024 * K), g(.4, 1), .0003)


def goods(M, S):
    g = np.random.default_rng(5)
    x0, x1, f0, f1 = -.455, .165, -.10, .315
    cube(M, (x0 + x1) / 2, f0 - .01, 1.10, x1 - x0, .02, 1.36, "white_", .003)
    for q in (-1, 1):
        cube(M, x0 + .008 if q < 0 else x1 - .008, D / 2 - .064, 1.10, .012, .016, 1.32, "strip", .003)
    names = ("RAMEN", "KELP", "RICE", "OAT", "FIG", "NUT", "COLA", "TEA")
    for r in range(5):
        z = .47 + .262 * r
        cube(M, (x0 + x1) / 2, .10, z, x1 - x0, .42, .012, "steel", .003)
        cube(M, (x0 + x1) / 2, f1 - .003, z + .008, x1 - x0, .008, .030, "white_", .002)
        n = 5 if r != 3 else 6
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5) / n
            pan(M, S, x, f1 + .001, z + .008, .034, .020, "yellow_", lambda d, t="ABCDE"[r] + str(i + 1): d.text(t, 0, 0, .012 * K, 0, "rubber"), .001, bev=.0003)
            P = []                                                            # the spiral that pushes the packets out
            for k in range(0, 73):
                a = k * 2 * math.pi / 12
                P.append((x + .034 * math.cos(a), f0 + .02 + .385 * k / 72, z + .046 + .034 * math.sin(a)))
            run(M, P, .0022, "steel", 4)
            left = int(g.integers(0, 4)) if (r, i) != (2, 1) else 0
            for k in range(max(1, left) if (r + i) % 5 else 0):
                f = f1 - .045 - .066 * k
                m = ("red_", "yellow_", "blue", "olive_", "white_", "foil")[int(g.integers(0, 6))] if k == 0 else m
                if r in (0, 3):                                               # cans and bottles
                    c = (x, f, z + .008)
                    if r == 0:
                        turnpart(M, [(0, .003), (.024, 0), (.030, .008), (.030, .105), (.025, .117), (.023, .114), (0, .113)], c, Z_, m, 14, caps=(False, False))
                    else:
                        turnpart(M, [(0, 0), (.026, 0), (.028, .004), (.028, .105), (.024, .125), (.011, .148), (.011, .162), (.013, .163), (.013, .178), (0, .179)], c, Z_, m, 12)
                else:
                    packet(M, S, x, f, z + .008, .088 if n == 5 else .07, .032, .150, m, names[(r * 3 + i) % 8], k == 0)
    # the one that got stuck, leaning on the glass
    packet(M, S, x0 + (x1 - x0) * 1.5 / 5, f1 + .028, .47 + .262 * 2 + .004, .088, .034, .150, "red_", "RAMEN", True, roll=13, pitch=-9)
    pane(S, [(-.462, D / 2 - .022, .418), (.176, D / 2 - .022, .418), (.176, D / 2 - .022, 1.772), (-.462, D / 2 - .022, 1.772)])


def packet(M, S, x, f, z, w, d_, h, mat, name, front, roll=0, pitch=0):
    """Pillow bag with crimped ends."""
    q = place((x, f, z), 0, pitch, roll)
    rows = []
    for k in np.linspace(0, 1, 9):
        fat = max(.06, math.sin(math.pi * min(1, max(0, (k - .05) / .90))) ** .55)
        ring = []
        for j in range(14):
            a = 2 * math.pi * j / 14
            c, s = math.cos(a), math.sin(a)
            ring.append(g3(*q(w / 2 * np.sign(c) * abs(c) ** .55 * (1 - .03 * fat), d_ / 2 * fat * np.sign(s) * abs(s) ** .9, h * k)))
        rows.append(ring)
    grid_tube(M, rows, mat, RT)
    if front:
        pan(M, S, *q(0, d_ / 2 - .0012, h * .5), w * .74, h * .42, "paper", lambda d: (d.text(name, 0, .012 * K, min(.019, .062 / len(name)) * K, 0, "decal", .2), d.paint("accent", d.disc(0, -.016 * K, .011 * K))), .0022, bev=.0006, step=.2, tilt=-pitch)


def build_vending():
    paints = {**CRADLE_PAINT, "white_": ((.66, .64, .58), (.54, .52, .47)), "olive_": ((.110, .260, .120), (.075, .185, .085)), "keys": ((.30, .30, .29), (.22, .22, .215))}
    R = build_place("Vending Machine", 1.02, {"vend_case": lambda M, S: (cabinet(M, S), works(M, S)), "vend_goods": goods}, [(RT, None, (0, 0, 0), (0, 0, .5)), ("flap", RT, (-.145, .414, .392), (-.145, .414, .22))], res=1500, use=("screen", "paper"), paints=paints,
                       lamps_={"strip": (1.0, .86, .62)}, screen=((.10, .95, .55), (1.0, .42, .08)), glass=((.60, .70, .70), .10),
                       **{**CRADLE, "paint": ((.430, .100, .060), (.320, .070, .042)), "aged": (.50, .22, .15), "second": ((.170, .175, .180), (.120, .126, .132)), "accent": ((.68, .42, .06), (.58, .34, .04)), "mark": (.66, .62, .52), "wear": .018})
    R["power"] = {"vend_case": 1.3, "vend_goods": 1.8}
    return R


if __name__ == "__main__":
    finish(build_vending(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
