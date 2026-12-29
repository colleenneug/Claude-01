# needs: home
# needs: household
# ============================================================================
#  KITCHEN COUNTER  (id: kitchen_counter)   straight run, 3 m long
#  White cupboard doors and drawers, grey stone worktop with a steel sink, a
#  kettle, and a chopping board left in the middle of a meal. Both ends are cut
#  flush, so copies stand side by side without a gap. Back to the wall.
#  Bone: root
# ============================================================================
ID = "kitchen_counter"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, T = 3.0, .65, .900
CF = D / 2 - .068                                                             # front of the boxes; doors and handles stay under the worktop
SX, SF = -.55, .015                                                           # middle of the sink bowl


def run_(M, S):
    x0 = -W / 2
    cabinets(M, S, x0, -x0, -D / 2 + .004, CF, .100, T - .042, [(.50, "drawers", ((.20, 0), (.24, .0), (.56, .0))), (.90, "doors", 0), (.55, "over", 1), (.50, "drawers", ((.20, .0), (.24, .055), (.56, 0))), (.55, "ajar", 6)], seed=3)
    cube(M, 0, CF - .050, .050, W, .016, .100, "cupboard", .002)               # plinth
    for x in (-1.40, -.5, .5, 1.40):
        turnpart(M, [(0, 0), (.022, 0), (.022, .008), (.014, .012), (.014, .100)], (x, -D / 2 + .08, 0), Z_, "pl_black", 14, caps=(True, False))
    # worktop with the sink cut into it, a low upstand at the wall
    q = place((0, 0, T))
    slab_with_hole(M, q, W, D, .040, (.470, .360, .060, SX, SF), "stonetop", .004, .003)
    cube(M, 0, -D / 2 + .009, T + .028, W, .018, .058, "stonetop", .002, 2)


def sink(M, S):
    q = place((SX, SF, T))
    w, l = .520, .410
    tub(M, q, [(w, l, .062, 0), (w, l, .062, .0022), (w - .003, l - .003, .061, .0034), (w - .030, l - .030, .052, .0030), (w - .040, l - .040, .050, .0010)] + hollow(w - .046, l - .046, .050, -.004, .170, .400, .290, .055, 9, .22), "inox", n=7)
    plughole(M, sub(q, .0, -.02, -.1738), .038, "chrome", False)
    turnpart(M, [(.024, .0005), (0, .0005)], q(0, -.02, -.1738), Z_, "dark", 20, wear=False)
    for i in range(6):
        a = i * 1.047
        bx(M, sub(q, 0, -.02, -.1730, math.degrees(a)), .012, 0, 0, .018, .0024, .0016, "chrome", .0004)
    # drainer to the right: a shallow pressed tray with ribs
    d = sub(q, .485, 0, 0)
    tub(M, d, [(.420, l, .040, 0), (.420, l, .040, .0022), (.417, l - .003, .039, .0034), (.396, l - .024, .030, .0030), (.388, l - .032, .028, .0008)], "inox_x", n=5)
    for i in range(9):
        bx(M, d, -.005, -.140 + .035 * i, .0014, .330, .0100, .0034, "inox_x", .0016, 2)
    mixer(M, sub(q, .02, -.232, .0), .150, .150, on=-20)
    # washing-up: two plates and a bowl on the drainer, a mug upside down, liquid, a sponge, the plug on its chain
    plate_of(M, sub(d, -.030, -.055, .0050), .125), plate_of(M, sub(d, -.026, -.052, .0165, 40), .125), bowl_of(M, sub(d, -.030, -.055, .0290), .072, .055, "pl_mint")
    mug(M, sub(d, .115, .115, .0965, 30, 180), "pl_red")
    bottle(M, (SX - .345, -.225, T), .029, .150, "pl_green", "pl_white", .30)
    s_ = sub(q, -.345, -.02, 0, 74)
    bx(M, s_, 0, 0, .0125, .105, .068, .025, "sponge", .005, 2), bx(M, s_, 0, 0, .0265, .104, .067, .006, "salad", .002, 2)
    pipe(M, q, [(-.235, .165, .0040), (-.200, .150, -.010), (-.185, .10, -.080), (-.150, .06, -.160), (-.110, .03, -.1705)], .0016, "chrome", 5, .02)
    turnpart(M, [(0, 0), (.018, 0), (.021, .009), (.018, .011), (0, .012)], q(-.10, .025, -.1735), Z_, "pl_black", 20)


def meal(M, S):
    q = place((0, 0, T))
    kettle(M, S, sub(q, .47, -.135, 0, 14), "inox", "pl_black")
    pipe(M, q, [(.50, -.215, .006), (.56, -.26, .004), (.64, -.285, .004), (.70, -.300, .030)], .0032, "pl_black", 7, .03)
    b = sub(q, 1.00, .045, 0, -7)
    board(M, S, b, .430, .290, "wood", .024)
    loaf(M, sub(b, -.095, -.055, .0245, 8), .225, .115, .098, 2, 4)
    carrot_(M, sub(b, .085, .100, .0245, 12), .150)
    g = np.random.default_rng(5)
    for i in range(9):
        o = sub(b, .005 + .017 * i + g.uniform(-.004, .004), .062 + g.uniform(-.012, .012), .0245 + .003 * (i % 3), 0, g.uniform(-25, 25), g.uniform(-40, 40))
        turnpart(M, [(0, 0), (.0135, 0), (.0150, .0015), (.0135, .004), (0, .004)], o(0, 0, 0), o.Z, "carrot", 14, wear=False)
    knife(M, sub(b, -.045, .098, .0245, -5), .30)
    tomato_(M, sub(q, .735, .11, 0, 20), .032), tomato_(M, sub(q, .675, .145, 0, 80), .030), tomato_(M, sub(q, .70, .055, 0, 120), .028)
    carrot_(M, sub(q, .72, .205, 0, 24), .165), carrot_(M, sub(q, .70, .245, 0, 8), .150)
    # storage jars, salt and pepper, a mug that was never filled
    jar_(M, S, sub(q, 1.235, -.235, 0), .048, .150, "pl_grey", "pasta", .74), jar_(M, S, sub(q, 1.350, -.230, 0), .048, .125, "pl_grey", "crumb", .60), jar_(M, S, sub(q, 1.120, -.240, 0), .042, .105, "pl_grey", "sauce", .52)
    for x, m in ((.885, "pl_white"), (.935, "pl_black")):
        turnpart(M, [(0, 0), (.018, 0), (.019, .003), (.0165, .040), (.0150, .062), (.0165, .064), (.0165, .074), (.010, .081), (0, .082)], q(x, -.215, 0), Z_, m, 20)
    mug(M, sub(q, .30, .075, 0, 215), "pl_yellow"), 
    pipe(M, q, [(.300, .080, .015), (.318, .058, .128)], .0024, "chrome", 7)
    # crumbs, drips, a letter pushed to the back
    for i in range(34):
        x, y, r = .98 + g.normal(0, .19), .06 + g.normal(0, .10), g.uniform(.0012, .0032)
        if abs(y) < .28 and x < 1.46:
            turnpart(M, [(r, 0), (r * .8, r * .8), (0, r * 1.2)], q(x, y, .0002), Z_, "crumb", 5, wear=False, caps=(False, False))
    sheet(M, S, sub(q, .13, -.20, .0003, 12), 0, 0, 0, .210, .100, "paper", lambda d: (d.text("PLEASE READ", -.02 * K, .012 * K, .012 * K, 0, "decal", .16), d.paint("accent", d.box(d.w * .38, d.t * .22, .022 * K, .026 * K), .9), [d.paint("trim", d.box(-.03 * K, (-.012 - .010 * i) * K, .10 * K, .0014 * K), .7) for i in range(3)]), "up", .0010, .0002, .2, .001, seed=3)
    for i, (x, y, r) in enumerate(((-.90, .20, .020), (-.82, .245, .010), (-.02, .19, .016))):
        puddle(M, sub(q, x, y, 0), r, "drop", i, .0010)


def below(M, S):
    # tea towel over the handle of the pulled-out drawer
    zt = T - .042
    h = zt - .100
    f = CF + .055 + .021 + .030
    z = zt - .20 * h - .12 * h
    towel_over(M, .725, f, z, .150, (.27, .20), seed=6, r=.008)
    # pans behind the door that hangs open
    p = place((1.22, .05, .120))
    turnpart(M, [(0, 0), (.105, 0), (.110, .004), (.112, .105), (.116, .108), (.112, .110), (.108, .106), (.106, .008), (0, .006)], p(0, 0, 0), Z_, "inox", 32, caps=(False, False))
    pipe(M, p, [(.06, .092, .085), (.12, .19, .092), (.13, .215, .092)], .009, "pl_black", 10)
    turnpart(M, [(0, 0), (.090, 0), (.095, .004), (.097, .070), (.093, .070), (.091, .008), (0, .006)], p(.0, 0, .112), Z_, "pl_red", 32, caps=(False, False))
    bowl_of(M, sub(p, -.02, .02, .360), .10, .075, "pl_yellow")


def build_kitchen_counter():
    tinted("drop", (.30, .32, .33), (.36, .38, .39), .04, 5, 0)
    tinted("sponge", (.62, .46, .10), (.56, .40, .08), .9, 60, .0012)
    return build_place("Kitchen Counter", 1.60, {"counter_base": lambda M, S: (run_(M, S), below(M, S)), "counter_top": lambda M, S: (sink(M, S), meal(M, S))}, res=1350,
                       use=("cupboard", "stonetop", "porcelain", "chrome", "inox", "inox_x", "wood", "wood_z", "paper", "drop", "sponge", "crust", "crumb", "carrot", "salad", "tomato", "stalk", "pasta", "sauce", "tinted_glass", *PLASTIC), paints=daily(), walls=CASES, glass=((.72, .78, .78), .10, .06),
                       cloths=dict(towel=((.56, .54, .49), (.66, .64, .59)), towel2=((.36, .060, .050), (.44, .085, .070))), accent=((.42, .035, .028), (.34, .028, .022)), mark=(.05, .05, .055), wear=.004, dusty=.05, dustcol=(.45, .42, .37), dirt=(.11, .10, .085))


if __name__ == "__main__":
    finish(build_kitchen_counter(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
