# needs: home
# needs: household
# ============================================================================
#  DINING TABLE  (id: dining_table)   wooden table for four, 3 m long
#  Supper stopped in the middle: plates half eaten, one glass tipped over, one
#  chair on its side.   Bone: root
# ============================================================================
ID = "dining_table"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, T = 3.0, .96, .750
CH = ("wood_z", "wood", "wood_y")


def table_(M, S):
    # top: five boards between two breadboard ends, pegs showing
    e, th = .11, .038
    n = 5
    for i in range(n):
        w = D / n
        cube(M, 0, -D / 2 + w * (i + .5), T - th / 2, W - 2 * e - .002, w - .0025, th, "wood", .0035, 2)
    for s in (-1, 1):
        cube(M, s * (W / 2 - e / 2), 0, T - th / 2, e - .001, D + .006, th + .002, "wood_y", .005, 3)
        for f in (-.36, -.12, .12, .36):
            turnpart(M, [(.0065, 0), (.0062, .0012), (0, .0014)], (s * (W / 2 - e / 2), f, T + .0008), Z_, "wood_z", 10)
    # apron and tapered legs with a turned foot, corner blocks
    lx, lf, z = W / 2 - .17, D / 2 - .085, T - th
    for s in (-1, 1):
        cube(M, 0, s * lf, z - .050, 2 * lx - .08, .024, .100, "wood", .004, 2)
        cube(M, s * lx, 0, z - .050, .024, 2 * lf - .08, .100, "wood_y", .004, 2)
        for t in (-1, 1):
            q = place((s * lx, t * lf, 0))
            st = [(0, .050), (.012, .056), (.10, .058), (.45, .076), (z - .130, .088), (z - .118, .090), (z, .090)]
            R = [[np.array(g3(*q(a, b, h))) for a, b in rounded(w, w, .010, 3)] for h, w in st]
            grid_tube(M, R, "wood_z", RT)
            turnpart(M, [(0, 0), (.018, 0), (.020, .004)], q(0, 0, -.0), Z_, "pl_black", 12, caps=(True, False))
    for x in (-.55, .55):                                                     # battens under the top
        cube(M, x, 0, z - .016, .07, D - .22, .030, "wood_y", .003, 1)


def chairs(M, S):
    y = D / 2
    dining_chair(M, place((-.68, -y - .015, 0), 4), CH)
    dining_chair(M, place((.72, -y - .05, 0), -9), CH)
    dining_chair(M, place((-.60, y + .035, 0), 174), CH)
    # the fourth went over: on its side in front of the table, legs partly under it
    q = place((.80, y + .110, .222), 78, 0, 90)
    dining_chair(M, q, CH)


def setting(M, S, x, side, food, seed, glass=True):
    """Place mat, plate, knife and fork, glass. side: -1 at the wall side, 1 in front."""
    g = np.random.default_rng(seed)
    q = place((x, side * .285, T + .0008), 0 if side > 0 else 180)
    bx(M, sub(q, 0, 0, .0012, g.uniform(-3, 3)), 0, 0, 0, .44, .31, .0026, "mat_", .0010, 2)
    p = sub(q, g.uniform(-.02, .02), g.uniform(-.015, .015), .0028)
    plate_of(M, p, .135)
    if food == "pasta":
        pasta_on(M, sub(p, .010, .005, .0082), .078, .024, seed, 18)
    elif food == "half":
        pasta_on(M, sub(p, -.030, .015, .0082), .052, .016, seed, 12)
        turnpart(M, [(.050, 0), (.048, .0010), (0, .0012)], p(.035, -.015, .0080), Z_, "sauce", 14, wear=False)
    elif food == "salad":
        salad_in(M, sub(p, 0, 0, .004), .085, .022, seed, 34)
    return q


def supper(M, S):
    z = T + .0008
    # four places
    q = setting(M, S, -.68, -1, "pasta", 3)
    cutlery(M, sub(q, -.185, .01, .003, 3), "fork"), cutlery(M, sub(q, .185, .0, .003, -4), "knife"), glass_of(S, sub(q, .175, -.165, .003), .034, .118), drink(M, sub(q, .175, -.165, .003), .0305, .010, .080, "juice", .90)
    q = setting(M, S, .72, -1, "half", 5)
    cutlery(M, sub(q, .03, .02, .022, 62), "fork"), cutlery(M, sub(q, .20, .02, .003, 14), "knife"), glass_of(S, sub(q, .19, -.150, .003), .034, .118), drink(M, sub(q, .19, -.150, .003), .0300, .010, .034, "juice", .90)
    q = setting(M, S, -.60, 1, "half", 8)
    cutlery(M, sub(q, -.20, .03, .003, -12), "fork"), cutlery(M, sub(q, -.02, -.03, .022, 100), "knife"), glass_of(S, sub(q, .195, -.150, .003), .034, .118), drink(M, sub(q, .195, -.150, .003), .0305, .010, .064, "juice", .90)
    q = setting(M, S, .78, 1, "pasta", 11)                                    # this one jumped up
    cutlery(M, sub(q, .16, .08, .003, 48), "fork"), cutlery(M, sub(q, .215, .02, .003, 8), "knife")
    o = sub(q, -.13, -.235, .0350, 62, 0, 90)                                 # the glass went over and what was in it
    glass_of(S, o, .034, .118)
    puddle(M, place((.60, .06, z), 25), .115, "juice", 5, .0022, 1.35), puddle(M, place((.45, .13, z)), .020, "juice", 2, .0016), puddle(M, place((.42, .06, z)), .010, "juice", 3, .0014)
    # middle of the table: pasta pot, salad, bread on a board, jug, sauce, candle
    c = place((-.02, -.05, z), 12)
    bx(M, c, 0, 0, .006, .25, .25, .011, "wood", .004, 2)
    p = sub(c, 0, 0, .012)
    turnpart(M, [(0, 0), (.112, 0), (.118, .005), (.121, .095), (.127, .099), (.127, .103), (.119, .103), (.115, .096), (.112, .010), (0, .008)], p(0, 0, 0), Z_, "pl_red", 38, caps=(False, False))
    for s in (-1, 1):
        pipe(M, p, [(s * .118, -.038, .078), (s * .150, -.034, .082), (s * .160, 0, .083), (s * .150, .034, .082), (s * .118, .038, .078)], .0070, "pl_red", 10, .014)
    pasta_on(M, sub(p, 0, 0, .050), .110, .034, 21, 22)
    cutlery(M, sub(p, .055, .030, .118, -52, -16), "spoon", L=.27)
    b = place((-.33, .02, z), -6)
    bowl_of(M, b, .125, .080, "wood"), salad_in(M, sub(b, 0, 0, .006), .112, .066, 9, 70)
    b = place((.315, -.13, z), 16)
    board(M, S, b, .34, .20, "wood", .018), loaf(M, sub(b, -.03, .0, .0185), .20, .105, .088, 2, 9), knife(M, sub(b, .03, .078, .0185, 172), .27)
    j = place((-.19, -.24, z), 40)
    prof = [(.0004, 0), (.050, 0), (.056, .004), (.060, .060), (.055, .115), (.042, .150), (.045, .180), (.0430, .180), (.0400, .150), (.0525, .115), (.0570, .060), (.052, .010), (.0004, .009)]
    S.panes.append(([[np.array(g3(*j(a * math.cos(t) * (1 + .20 * max(0, math.cos(t)) ** 6 * (h > .16)), a * math.sin(t), h))) for t in np.linspace(0, 2 * math.pi, 29)] for a, h in prof], RT))
    turnpart(M, [(0, .010), (.0515, .010), (.0562, .060), (.0540, .098), (.0530, .100), (0, .100)], j(0, 0, 0), Z_, "drop", 26, wear=False)
    pipe(M, j, [(-.042, 0, .162), (-.085, 0, .160), (-.098, 0, .110), (-.080, 0, .062), (-.057, 0, .055)], .0060, "tinted_glass", 10, .02)
    for i, (x, f, m) in enumerate(((.10, -.27, "pl_white"), (.145, -.255, "pl_black"))):
        turnpart(M, [(0, 0), (.018, 0), (.019, .003), (.0165, .040), (.0150, .062), (.0165, .064), (.0165, .074), (.010, .081), (0, .082)], (x, f, z), Z_, m, 20)
    k = place((.04, .27, z))
    turnpart(M, [(0, 0), (.045, .001), (.047, .005), (.020, .010), (.014, .022), (.0155, .034), (.0130, .034), (.0120, .020), (0, .018)], k(0, 0, 0), Z_, "chrome", 28)
    turnpart(M, [(.0118, .020), (.0116, .078), (.0100, .083), (.0040, .080), (0, .080)], k(0, 0, 0), Z_, "soap", 16), pipe(M, k, [(0, 0, .079), (.0010, 0, .090)], .0010, "pl_black", 5)
    # napkins: two folded, one dropped; the salt went over
    for i, (x, f, a) in enumerate(((-.99, -.27, 12), (1.03, -.25, -8), (-.92, .30, 28))):
        n = place((x, f, z), a)
        for h, dx in ((0, 0), (.0022, .004), (.0044, -.002)):
            bx(M, sub(n, dx, 0, .0014 + h, 1.5 * i), 0, 0, 0, .105, .19, .0020, "towel2" if i % 2 else "towel", .0007, 1)
    # crumbs
    g = np.random.default_rng(7)
    for i in range(46):
        x, f, r = g.uniform(-1.0, 1.05), g.normal(0, .2), g.uniform(.0012, .0030)
        if abs(f) < .44:
            turnpart(M, [(r, 0), (r * .8, r * .8), (0, r * 1.2)], (x, f, z), Z_, "crumb", 5, wear=False, caps=(False, False))


def build_dining_table():
    tinted("drop", (.30, .32, .33), (.36, .38, .39), .04, 5, 0)
    return build_place("Dining Table", 1.70, {"table_wood": lambda M, S: (table_(M, S), chairs(M, S)), "table_supper": supper}, res=1500,
                       use=("wood", "wood_y", "wood_z", "porcelain", "chrome", "inox_x", "soap", "drop", "juice", "tinted_glass", "crust", "crumb", "carrot", "salad", "tomato", "stalk", "pasta", "sauce", *PLASTIC), paints=daily(), walls=CASES, glass=((.74, .80, .80), .10, .06),
                       cloths=dict(towel=((.56, .54, .49), (.66, .64, .59)), towel2=((.090, .180, .190), (.130, .240, .250)), mat_=((.170, .200, .190), (.235, .270, .255)), seatpad=((.300, .275, .225), (.380, .350, .290))), woodc=((.225, .120, .055), (.315, .180, .088), (.110, .055, .024)),
                       mark=(.05, .05, .055), wear=.004, dusty=.05, dustcol=(.45, .42, .37), dirt=(.11, .10, .085))


if __name__ == "__main__":
    finish(build_dining_table(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
