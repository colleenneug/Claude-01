# needs: cars
# needs: home
# needs: household
# ============================================================================
#  GARAGE SHELVES  (id: garage_shelves)   steel rack, 2.5 m by 2.4 m by 1 m
#  Four steel shelves: camping things, paint, clear plastic boxes and a
#  toolbox, garden hose and fuel. The end posts are flush, so copies stand
#  side by side along a wall. Back to the wall.   Bone: root
# ============================================================================
ID = "garage_shelves"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, H = 2.5, 1.0, 2.40
ZS = (.150, .730, 1.330, 1.900)                                               # tops of the four shelves


def slots(d):
    """Keyhole slots up a post."""
    d.m["tone"] = np.full_like(d.x, .5)
    y = (d.y + d.t / 2) / (.050 * K)
    u = (y % 1 - .5) * .050 * K
    k = np.maximum(np.abs(d.x) - .0045 * K, np.abs(u) - .013 * K)
    d.sink(k, .003, .0008)
    d.paint("cut", k, .95, .0004)


def rack(M, S):
    t = .0030
    for s in (-1, 1):
        for f, e in ((D / 2 - .002, 1), (-D / 2 + .002, -1)):
            beam(M, (s * (W / 2 - .0225), f - e * .0225, .012), (s * (W / 2 - .0225), f - e * .0225, H), .045, .045, "blue", "box", t, bev=.0012)
            pan(M, S, s * (W / 2 - .0225), f, (H + .012) / 2, .040, H - .03, "blue", slots, .0020, "front" if e > 0 else "back", bev=.0006, step=.3, lip=.002, off=-.0012, seed=3)
            pan(M, S, s * (W / 2 - .0225 - .0225), f - e * .0225, (H + .012) / 2, .038, H - .03, "blue", slots, .0020, "left" if s > 0 else "right", bev=.0006, step=.3, lip=.002, off=-.0012, seed=4)
            cube(M, s * (W / 2 - .030), f - e * .030, .006, .060, .060, .012, "steel", .002)
            bolts_on(M, [(s * (W / 2 - .046), f - e * .046, .012)], Z_, .007, .005)
            cube(M, s * (W / 2 - .0225), f - e * .0225, H - .003, .045, .045, .006, "pl_black", .002)
        # ends: flat rungs and one diagonal
        for z in (.40, 1.03, 1.62, 2.22):
            cube(M, s * (W / 2 - .0225), 0, z, .022, D - .094, .034, "blue", .003, 2)
        for a, b in ((.40, 1.03), (1.62, 1.03), (1.62, 2.22)):
            beam(M, (s * (W / 2 - .0225), -D / 2 + .05, a), (s * (W / 2 - .0225), D / 2 - .05, b), .026, .004, "steel", "box")
    for z in ZS:
        for f, e in ((D / 2 - .025, 1), (-D / 2 + .025, -1)):                  # stepped beams with hooked end plates and a safety clip
            cube(M, 0, f, z - .040, W - .092, .040, .074, "orange_", .004, 2)
            cube(M, 0, f + e * .006, z - .040, W - .10, .032, .020, "orange_", .003)
            for s in (-1, 1):
                cube(M, s * (W / 2 - .050), f + e * .001, z - .045, .008, .046, .150, "orange_", .002)
                bolts_on(M, [(s * (W / 2 - .0225), f + e * .0265, z - .045 + k * .045) for k in (-1, 1)], MUZZLE * e, .0055, .004)
        n = 5                                                                 # folded steel deck trays
        for i in range(n):
            w = (W - .10) / n
            pan(M, S, -W / 2 + .05 + w * (i + .5), 0, z - .004, w - .004, D - .060, "steel", lambda d: (d.m.__setitem__("tone", np.full_like(d.x, .5)), [d.raise_(d.box(k * d.w * .24, 0, .034 * K, d.t * .92, 0, .010 * K), .004, .006) for k in (-1, 0, 1)], d.stain(d.rng.uniform(-.2, .2) * d.w, d.rng.uniform(-.3, .3) * d.t, .16 * K, .5)), .020, "up", bev=.002, step=.4, lip=.004, seed=int(z * 100) + i)


def stuff(M, S):
    z0, z1, z2, z3 = (z + .0008 for z in ZS)
    # ---- top: cartons, a sleeping bag, the camping lamp
    carton(M, S, (-.88, .06, z3), .56, .46, .34, 4, ("XMAS", "LIGHTS"), seed=11)
    carton(M, S, (-.90, .02, z3 + .345), .42, .36, .13, -7, ("PHOTOS",), seed=12)
    storage_box(M, S, place((-.20, .10, z3), -3), .60, .44, .34, "pl_red", words=("CAMPING",), seed=3)
    bedroll(M, (.42, .18, z3 + .120), .118, .46, "green_c", 4)
    bedroll(M, (.40, -.18, z3 + .105), .102, .44, "red_c", -3)
    cube(M, .93, .06, z3 + .135, .40, .32, .270, "blue2_", .022, 3), cube(M, .93, .06, z3 + .300, .415, .335, .062, "white_", .014, 3)       # cool box
    q = place((.93, .06, z3 + .300))
    pipe(M, q, [(-.205, 0, .0), (-.212, 0, .050), (.212, 0, .050), (.205, 0, .0)], .009, "white_", 10, .02)
    # ---- paint
    g = np.random.default_rng(6)
    cans = [("white_", "door_", "SAGE"), ("blue2_", "blue2_", "HALL"), ("white_", "red_", "RED"), ("yellow_", "yellow_", "MIA"), ("white_", "wall_p", "BATH"), ("red_", "red_", "RED"), ("white_", "blue2_", "SAM"), ("white_", "wall_p", "ROOF")]
    x = -1.13
    for i, (m, dr, n) in enumerate(cans):
        r, h = ((.092, .200), (.092, .200), (.066, .150), (.066, .150), (.092, .200), (.056, .125), (.092, .200), (.092, .200))[i]
        x += r
        paint_can(M, S, (x, .30 + g.uniform(-.03, .05), z2), r, h, m, dr, n if r > .06 else "", g.uniform(-16, 16), seed=20 + i)
        if i in (0, 4):
            paint_can(M, S, (x + .004, .305, z2 + h + .001), r * .72, h * .70, "white_", ("red_", "door_")[i // 4], "", g.uniform(-20, 20), seed=40 + i, handle=False)
        x += r + g.uniform(.012, .045)
    x += .02
    for i, m in enumerate(("pl_red", "pl_black", "pl_blue", "pl_yellow", "pl_white")):                                                  # spray cans
        q = place((x + .035 + .072 * i, .36 - .03 * (i % 2), z2))
        turnpart(M, [(0, 0), (.030, 0), (.0325, .003), (.0325, .150), (.030, .156), (.022, .168), (.018, .170)], q(0, 0, 0), Z_, m, 22), turnpart(M, [(.0265, .160), (.0275, .163), (.0275, .205), (.025, .209), (0, .209)], q(0, 0, 0), Z_, "pl_white" if i % 2 else m, 20, caps=(False, False))
    for i, (x, r, h, m) in enumerate(((-.95, .092, .20, "white_"), (-.70, .092, .20, "yellow_"), (-.46, .092, .20, "white_"), (.05, .11, .24, "white_"), (.33, .092, .20, "blue2_"))):
        paint_can(M, S, (x, -.02, z2), r, h, m, ("door_", "red_", "wall_p", "wall_p", "blue2_")[i], "", 0, seed=50 + i, handle=i % 2 == 0)
    pot_of_brushes(M, place((.62, .05, z2)), 3)
    q = place((.93, -.02, z2), 12)                                            # roller in its tray
    tub(M, q, [(.26, .32, .02, 0), (.30, .37, .025, .060), (.31, .38, .028, .064), (.30, .37, .025, .066), (.27, .33, .02, .012)], "pl_black", n=4)
    turnpart(M, [(0, 0), (.012, 0), (.030, .001), (.030, .229), (.012, .230), (0, .230)], sub(q, -.115, .02, .062)(0, 0, 0), X_, "wall_p", 22)
    pipe(M, sub(q, -.115, .02, .062), [(.228, 0, 0), (.262, 0, 0), (.262, .09, .012), (.115, .11, .016), (.115, .16, .020)], .0045, "chrome", 8, .012)
    pipe(M, sub(q, -.115, .02, .062), [(.115, .15, .020), (.115, .28, .030)], lambda k: .013 + .003 * math.sin(k * 3), "pl_red", 12)
    # ---- clear boxes and the toolbox
    storage_box(M, S, place((-.88, .12, z1), 3), .62, .46, .27, "pl_blue", words=("WINTER", "COATS"), seed=5)
    storage_box(M, S, place((-.89, .10, z1 + .272), -4), .52, .40, .20, "pl_yellow", words=("CABLES",), seed=6)
    storage_box(M, S, place((-.16, .10, z1), -2), .62, .46, .34, "pl_green", words=("TOYS",), seed=7, lid_on=False)
    for i, (x, f, z, r, m) in enumerate(((-.30, .14, .30, .085, "pl_red"), (-.13, .05, .305, .070, "pl_blue"), (.02, .16, .29, .080, "pl_yellow"))):
        turnpart(M, [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, math.pi, 15)], (x, f, z1 + z), unit(vec(.3, .2, .9)), m, 24, caps=(False, False), wear=False)
    q = place((-.02, .02, z1 + .345), 30, 60)
    bx(M, q, 0, 0, 0, .05, .05, .20, "pl_mint", .008, 2), bx(M, q, 0, 0, .10, .14, .045, .045, "pl_mint", .008, 2)
    tool_box(M, S, (.52, .20, z1), -5)
    tin(M, S, place((.34, -.12, z1)), .050, .13, "pl_blue"), tin(M, S, place((.46, -.14, z1)), .050, .13, "pl_red")
    storage_box(M, S, place((1.00, .10, z1), 2), .40, .52, .24, "pl_red", words=("SAM",), seed=9)
    turnpart(M, [(.098, -.012), (.106, -.010), (.110, 0), (.106, .010), (.098, .012)], (.98, .12, z1 + .262), Z_, "tape_", 26, caps=(False, False))
    # ---- floor level: hose, fuel, a bucket, the tent, a spare wheel
    hose_coil(M, (-.86, .10, z0), .225, .0130, 7, "pl_green", 25)
    turnpart(M, [(0, .004), (.105, 0), (.108, .006), (.140, .27), (.147, .274), (.147, .284), (.138, .284), (.104, .012), (0, .012)], (-.42, .22, z0), Z_, "pl_blue", 34, caps=(False, False))
    pipe(M, place((-.42, .22, z0)), [(-.143, 0, .272), (-.150, .06, .240), (-.10, .135, .195), (0, .160, .180), (.10, .135, .195), (.150, .06, .240), (.143, 0, .272)], .0032, "chrome", 7)
    jerry_can(M, S, (-.08, .16, z0), 8), jerry_can(M, S, (-.02, -.20, z0), -6, "green_")
    crate(M, S, (.45, .12, z0), .52, .40, .30, -7, "yellow_", (("TENT", 0, .02, .07),), handles=True, seed=7)
    tyre(M, (.96, .06, z0 + .300), .292, .20, 1, mats=("hose", "steel"), spokes=5)


def build_garage_shelves():
    paints = daily(orange_=((.62, .175, .025), (.50, .135, .020)), door_=((.130, .200, .150), (.100, .160, .120)), wall_p=((.520, .480, .390), (.440, .400, .320)))
    walls = dict(CASES, card=((.360, .235, .125), (.300, .190, .098), (.045, .035, .028)), tape_=((.430, .310, .170), (.380, .265, .140), (.1, .08, .05)))
    return build_place("Garage Shelves", 1.75, {"shelves_rack": rack, "shelves_things": stuff}, res=1200, use=("rustbare", "chrome", "paper", "frost", "bristle_", "wood_z", *PLASTIC), paints=paints, walls=walls,
                       cloths=dict(green_c=((.085, .120, .060), (.130, .170, .090)), red_c=((.260, .050, .040), (.340, .085, .065))),
                       accent=((.42, .035, .028), (.34, .028, .022)), mark=(.05, .05, .055), wear=.007, dusty=.14, dustcol=(.42, .39, .34), dirt=(.09, .08, .07))


if __name__ == "__main__":
    finish(build_garage_shelves(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
