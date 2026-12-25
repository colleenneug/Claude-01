# needs: home
# ============================================================================
#  BED AND BEDSIDE TABLE  (id: house_bed)   single bed, 2 m, somebody just jumped out of it
#  Slatted wooden frame, real mattress and pillows, rumpled grey sheets that
#  were dropped with cloth physics, lamp and alarm clock. Bones: root, drawer
# ============================================================================
ID = "house_bed"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BX, BW, BL, TOP = -.27, .92, 1.94, .53                                          # middle of the bed, mattress width and length, height of its top
TX, TF, TW, TD, TH_ = .505, -.76, .44, .38, .52                                 # bedside table


def bedframe(M, S):
    h0, f0 = .25, BL / 2 + .035
    for s in (-1, 1):
        cube(M, BX + s * (BW / 2 + .022), 0, h0, .028, BL + .03, .145, "wood_y", .006, 2)
        cube(M, BX + s * (BW / 2 - .012), 0, h0 - .035, .030, BL - .02, .030, "wood_y", .003)
        for f, top in ((-f0, .98), (f0, .46)):                                # posts, a little tapered, rounded heads
            cube(M, BX + s * (BW / 2 + .015), f, top / 2, .058, .058, top, "wood_z", .010, 3)
            cube(M, BX + s * (BW / 2 + .015), f, top + .008, .068, .068, .018, "wood", .007, 3)
            for z in (h0 - .035, h0 + .035):
                turnpart(M, [(.011, 0), (.011, .003), (.005, .0055), (0, .004)], (BX + s * (BW / 2 + .044), f, z), X_ * s, "steel", 14)
    # headboard: two rails, a curved top rail and slats
    for z, t in ((.60, .070), (.30, .060)):
        cube(M, BX, -f0, z, BW - .02, .026, t, "wood", .005, 2)
    P = [(BX + u * (BW / 2 - .010), .905 + .055 * (1 - u * u)) for u in np.linspace(-1, 1, 15)]
    prism(M, [(x, z - .045) for x, z in P] + [(x, z + .040) for x, z in P[::-1]], X_, Z_, .030, (0, -f0 + .015, 0), "wood", .006, 2)
    for i in range(9):
        cube(M, BX + (i - 4) * .094, -f0, .755, .046, .014, .27, "wood_z", .003)
    # foot end
    for z, t in ((.40, .055), (.24, .13)):
        cube(M, BX, f0, z, BW - .02, .024, t, "wood", .005, 2)
    for i in range(9):
        cube(M, BX + (i - 4) * .094, f0, .345, .046, .012, .08, "wood_z", .003)
    for i in range(13):                                                       # the slats that carry the mattress
        cube(M, BX, -BL / 2 + .08 + i * (BL - .16) / 12, h0 - .008, BW - .03, .068, .016, "pine", .003)


def bedding(M, S):
    q = place((BX, 0, TOP - .105))
    b1 = cushion(M, q, BW, BL, .21, "sheet1", 1.0, ("sheet1", .0055), 3, ((.05, -.30, .24, .022), (-.02, .22, .26, .018), (-.30, .10, .12, .010)), .0050, 42)
    p1 = place((BX - .055, -.735, TOP + .100), 7, 5, -2)
    b2 = cushion(M, p1, .68, .45, .225, "sheet2", .10, ("sheet2", .0034), 5, ((.05, .00, .130, .062), (-.17, .06, .07, .018)), .0088, 44, ears=.030)
    # rumpled top sheet: gathered, then dropped on the bed until it settles; half of it goes over the side
    P, F, flat = crumpled(2.10, 2.10, 84, 84, (BX + .15, .20), (.74, .69), TOP + .17, 4, .085, 14)
    body = [b1, b2, *[solid_box(BX + e * (BW / 2 + .022), 0, .25, .040, BL + .06, .155) for e in (-1, 1)], solid_box(BX, BL / 2 + .035, .23, BW + .10, .070, .47), solid_box(TX, TF, TH_ / 2, TW + .02, TD + .02, TH_), solid_box(.36, .10, .036, .112, .266, .072, 24)]
    P = drop_cloth(P, F, body, 70, stiff=2.4, weight=.40, gap=.007, floor=0.0, seed=4)
    V = iron(P, F, 60, [(BX - BW / 2 + .03, BX + BW / 2 - .03, -BL / 2, BL / 2 - .03, TOP + .006)])
    cloth_part(M, V, F, flat, "sheet3", .0050)


def table(M, S):
    x, f = TX, TF
    cube(M, x, f, TH_ - .011, TW, TD, .022, "wood", .005, 2)
    for s in (-1, 1):
        cube(M, x + s * (TW / 2 - .026), f, (TH_ - .022) / 2 + .03, .018, TD - .030, TH_ - .022 - .06, "wood_z", .003)
        for g_ in (-1, 1):
            cube(M, x + s * (TW / 2 - .030), f + g_ * (TD / 2 - .030), .035, .034, .034, .07, "wood_z", .005, 2, taper=(1.25, 1.25))
    cube(M, x, f - TD / 2 + .022, .27, TW - .05, .010, .42, "wood_z", .002)
    for z in (.075, .325):
        cube(M, x, f, z, TW - .062, TD - .040, .016, "wood", .002)
    # what lives on the shelf
    book(M, (x - .06, f + .02, .084), .15, .22, .034, 84, "cover3")
    book(M, (x - .055, f + .02, .119), .14, .21, .026, 97, "cover2")
    book(M, (x - .06, f + .025, .146), .13, .19, .020, 80, "cover4")
    upright_book(M, x + .125, f + .02, .084, .030, .15, .22, "cover1", 0)
    upright_book(M, x + .158, f + .02, .084, .024, .14, .20, "cover5", 0)
    # power lead from the lamp, over the back and down
    run(M, [(x + .07, f - .13, TH_ + .012), (x + .07, f - TD / 2 - .006, TH_ + .010), (x + .075, f - TD / 2 - .014, TH_ - .06), (x + .09, f - TD / 2 - .012, .20), (x + .13, f - TD / 2 - .02, .012), (x + .22, f - TD / 2 - .05, .006), (x + .245, f - TD / 2 + .10, .005)], .0030, "white_", 7, .04)


def drawer(M, S):
    b, x, f, w, z0, z1 = "drawer", TX, TF, TW - .066, .338, TH_ - .026
    zc, h = (z0 + z1) / 2, z1 - z0 - .006
    cube(M, x, f + TD / 2 - .012, zc, w, .018, h, "wood", .004, 2, bone=b)
    for s in (-1, 1):
        cube(M, x + s * (w / 2 - .012), f - .010, zc - .008, .012, TD - .060, h - .035, "pine", .002, bone=b)
    cube(M, x, f - TD / 2 + .045, zc - .008, w - .02, .012, h - .035, "pine", .002, bone=b)
    cube(M, x, f - .010, z0 + .008, w - .02, TD - .06, .006, "pine", .001, bone=b)
    turnpart(M, [(.012, 0), (.012, .003), (.006, .006), (.0055, .014), (.013, .020), (.0145, .026), (.011, .031), (0, .032)], (x, f + TD / 2 - .003, zc), MUZZLE, "brass", 20, b)
    book(M, (x - .06, f - .02, z0 + .012), .12, .17, .018, 90, "cover5", b)
    remote(M, S, (x + .09, f + .02, z0 + .012), 15, bone=b)


def on_table(M, S):
    x, f, z = TX, TF, TH_
    # lamp: turned glazed foot, brass neck, cloth shade
    lx, lf = x + .065, f - .055
    turnpart(M, [(0, .001), (.058, 0), (.062, .005), (.060, .012), (.040, .018), (.036, .026), (.058, .055), (.070, .090), (.066, .125), (.044, .160), (.024, .182), (.019, .192), (.021, .197), (0, .198)], (lx, lf, z), Z_, "glaze", 40)
    turnpart(M, [(.0065, .19), (.0065, .245), (.0105, .247), (.0105, .252), (0, .253)], (lx, lf, z), Z_, "brass", 14)
    lampshade(M, (lx, lf, z + .215), .128, .092, .185, "shade", "warm")
    for k in range(9):                                                        # pull chain
        turnpart(M, [(0, -.0030), (.0028, 0), (0, .0030)], (lx + .045, lf + .060, z + .235 - .0072 * k), Z_, "brass", 6)
    alarm_clock(M, S, (x - .110, f + .070, z), 12, .050, "red_", (6, 52))
    # a glass of water, a phone lying face up, a hair tie
    gx, gf = x + .135, f + .110
    turnpart(M, [(.0285, .004), (.031, .10), (.0318, .108), (.0325, .108), (.0318, .100), (.0295, .0), (0, .0)], (gx, gf, z), Z_, "rimglass", 26, caps=(False, False))
    turnpart(M, [(.0300, .060), (0, .060)], (gx, gf, z), Z_, "water", 24, wear=False, caps=(False, False))
    tablet(M, S, (x + .015, f + .118, z), -24, .070, .145, "06:52", 0, 3, rows=3)
    # a slipper each side of nowhere: one by the bed, one kicked over
    for (sx, sf, yaw, side) in ((.36, .10, 24, 1), (.55, .34, -58, -1)):
        slipper(M, (sx, sf, 0), yaw, side)


def slipper(M, p, yaw, side):
    q = place(p, yaw)
    n = 22
    shape = lambda t: (.037 + .010 * math.sin(math.pi * min(1, t * 1.25)) - .004 * (t < .3), .125 - .250 * t)
    pts = [(shape(t)[0] * math.sqrt(max(0, 1 - max(0, abs(2 * t - 1) - .72) ** 2 / .0784)), shape(t)[1]) for t in np.linspace(0, 1, n)]
    out = [(a + side * .006 * math.sin(3 * b / .125), b) for a, b in pts] + [(-a + side * .006 * math.sin(3 * b / .125), b) for a, b in pts[::-1]]
    prism(M, out, q.X, q.F, .016, q(0, 0, .016), "hose", .003, 2)
    prism(M, [(a * .95, b * .97) for a, b in out], q.X, q.F, .006, q(0, 0, .022), "felt", .002, 2)
    rows = []
    for t in np.linspace(0, .52, 12):                                         # the closed toe
        w, y = shape(t)[0] * math.sqrt(max(.02, 1 - max(0, abs(2 * t - 1) - .72) ** 2 / .0784)), shape(t)[1]
        hh = .020 + .034 * math.sin(min(1, t / .42) * math.pi / 2)
        c = side * .006 * math.sin(3 * y / .125)
        ring = [(c + w * 1.04 * math.cos(a), hh * max(0, math.sin(a)) ** .8 + .010) for a in np.linspace(0, math.pi, 19)]
        inn = [(c + (w * 1.04 - .005) * math.cos(a), (hh - .005) * max(0, math.sin(a)) ** .8 + .011) for a in np.linspace(math.pi, 0, 19)]
        rows.append([g3(*q(a, y, z_)) for a, z_ in ring + inn])
    grid_tube(M, rows, "felt", RT)
    run(M, [tuple(q(a, shape(.52)[1], z_)) for a, z_ in [(side * .006 * math.sin(3 * shape(.52)[1] / .125) + shape(.52)[0] * 1.02 * math.cos(k), .052 * math.sin(k) ** .8 + .010) for k in np.linspace(.02, math.pi - .02, 17)]], .0050, "sheet2", 7)


def build_house_bed():
    NATURE["wood_y"] = lambda G: _wood(G, 1)
    NATURE["pine"] = lambda G: _wood({**G, "woodc": ((.50, .36, .20), (.60, .45, .27), (.34, .22, .11))}, 0)
    paints = {"red_": ((.46, .040, .030), (.36, .030, .022)), "white_": ((.62, .60, .56), (.52, .50, .46)), "black_": ((.030, .030, .032), (.020, .020, .022)), "glaze": ((.050, .135, .150), (.035, .100, .115)), "rimglass": ((.50, .58, .58), (.42, .50, .50)), "badge": ((.5, .5, .5), (.4, .4, .4))}
    R = build_place("Bed", 1.10, {"bed_frame": lambda M, S: (bedframe(M, S), table(M, S), drawer(M, S), on_table(M, S)), "bed_linen": bedding},
                    [(RT, None, (0, 0, 0), (0, 0, .5)), ("drawer", RT, (TX, TF, .42), (TX, TF + .2, .42))], glass=((.72, .76, .76), .10), res=1350, use=("wood", "wood_z", "wood_y", "pine", "paper", "shade", "screen", "water"), paints=paints, lamps_={"warm": (1.0, .66, .32)},
                    screen=((.50, .66, .80), (1.0, .46, .08)), woodc=((.200, .098, .042), (.290, .155, .072), (.095, .042, .018)),
                    walls=dict(case=((.40, .31, .15), (.32, .24, .11), (.1, .08, .05))),
                    cloths=dict(sheet1=((.300, .305, .315), (.370, .375, .385)), sheet2=((.420, .425, .430), (.500, .505, .510)), sheet3=((.092, .100, .114), (.135, .145, .162)), felt=((.120, .075, .050), (.165, .108, .075)),
                                cover1=((.045, .085, .070), (.070, .120, .100)), cover2=((.330, .210, .080), (.410, .280, .120)), cover3=((.050, .060, .110), (.080, .095, .160)), cover4=((.260, .055, .045), (.340, .085, .070)), cover5=((.380, .355, .300), (.480, .455, .390))),
                    accent=((.62, .36, .09), (.50, .28, .06)), mark=(.05, .05, .055), wear=.005, dusty=.10, dustcol=(.45, .42, .37))
    R["power"] = {"bed_frame": 1.3}
    return R


if __name__ == "__main__":
    finish(build_house_bed(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
