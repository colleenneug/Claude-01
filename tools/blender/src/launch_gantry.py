# ============================================================================
#  LAUNCH GANTRY  (id: launch_gantry)   rocket launch tower, 30 m tall
#  Red and white steel lattice with stairs, platforms, two swing arms, cable
#  runs, floodlights and red warning lamps on a lightning mast.
#  Bones: root, arm_top, arm_low (both swing arms turn on the front column)
# ============================================================================
ID = "launch_gantry"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, H, DECKS = 2.2, 24.0, 6                                                     # half width of the tower, height of the lattice, storeys
STEP = H / DECKS
HX, HF = 2.55, 2.55                                                           # where the swing arms are hinged


def coat(z):
    """Aviation paint: red and white, storey by storey."""
    return "red_" if int(max(0, z - .9) / STEP) % 2 == 0 else "white_"


def lattice(M, S):
    corners = [(-W, -W), (W, -W), (W, W), (-W, W)]
    # concrete base, blast plates
    cube(M, 0, 0, .35, 6.6, 6.6, .70, "concrete", .06)
    cube(M, 0, 0, .80, 5.6, 5.6, .22, "concrete", .05)
    for k in range(4):
        pan(M, S, *{0: (0, 3.30, .36), 1: (3.30, 0, .36), 2: (0, -3.30, .36), 3: (-3.30, 0, .36)}[k], 6.4, .52, "concrete", lambda d: (shutter(d, [("x", -1.6), ("x", 1.6)], None, 2, 2), hazard(d, np.abs(d.y - .14 * K) - .10 * K, .5), d.scorch(.8 * K, 0, 1.3 * K, .8, 0)), .012, ("front", "right", "back", "left")[k], bev=.006, step=1.6)
    for i in range(DECKS):
        z0, z1 = .9 + i * STEP, .9 + (i + 1) * STEP
        m = coat(z0 + .1)
        for j, (x, f) in enumerate(corners):
            beam(M, (x, f, z0), (x, f, z1), .30, .30, m, "I", .045, up=MUZZLE)
            cube(M, x, f, z1 - .02, .42, .42, .05, "steel", .010)                # splice plate
            bolts_on(M, [(x + a, f + b, z1 + .005) for a in (-.17, .17) for b in (-.17, .17)], Z_, .032, .035)
            x2, f2 = corners[(j + 1) % 4]
            beam(M, (x, f, z1 - .16), (x2, f2, z1 - .16), .18, .26, m, "I", .030)
            mid, zm = ((x + x2) / 2, (f + f2) / 2), (z0 + z1) / 2
            if j == 2 and i in (0,):
                continue                                                      # open bay at the bottom front: the way in
            # K braces
            for a, b in (((x, f, z0 + .1), (*mid, z1 - .30)), ((x2, f2, z0 + .1), (*mid, z1 - .30))):
                beam(M, a, b, .12, .12, m, "L", .020)
            q = tuple((np.array((x, f, z0 + .1)) + np.array((*mid, z1 - .3))) / 2), tuple((np.array((x2, f2, z0 + .1)) + np.array((*mid, z1 - .3))) / 2)
            beam(M, q[0], q[1], .09, .09, m, "L", .016)
            n = at(*[(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][j])
            for p in (*q, (*mid, z1 - .34)):
                drum(M, (p[0], p[1], p[2]), n, .20, .03, "steel", 8, .005)
        # deck of grating with a stair well
        zt = z1 + .03
        grating(M, S, -.55, 0, zt, 3.3, 4.2, m)
        for f in (-1.45, 1.45):
            pan(M, S, 1.65, f, zt - .03, 1.1, 1.3, "steel", lambda d: tread(d, p=.16, v=.0010), .03, "up", bev=.004, step=.6)
        rail = [(-W + .1, -W + .1, zt), (W - .1, -W + .1, zt), (W - .1, W - .1, zt), (-W + .1, W - .1, zt), (-W + .1, -W + .1, zt)]
        handrail(M, rail, 1.05, "yellow_", 1.4, .030, (.52,), "yellow_", seg=6)
        # stairs in the right-hand bay, back and forth
        s = 1 if i % 2 == 0 else -1
        stair(M, 1.65, -s * .82, s * .82, z0 + (.03 if i else 0), z1 + .03)
    # mast, lamps, lightning rod
    zt = .9 + H
    for x, f in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
        run(M, [(x - .9, f, zt), (x * .30 - .9, f * .30, zt + 4.2)], .055, "red_", 8)
    for k in range(5):
        a, b = 1 - .7 * k / 5, 1 - .7 * (k + 1) / 5
        za, zb = zt + 4.2 * k / 5, zt + 4.2 * (k + 1) / 5
        c = [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]
        for j in range(4):
            run(M, [(c[j][0] * a - .9, c[j][1] * a, za), (c[(j + 1) % 4][0] * b - .9, c[(j + 1) % 4][1] * b, zb)], .026, "red_", 6)
            run(M, [(c[j][0] * b - .9, c[j][1] * b, zb), (c[(j + 1) % 4][0] * b - .9, c[(j + 1) % 4][1] * b, zb)], .026, "red_", 6)
    run(M, [(-.9, 0, zt + 4.1), (-.9, 0, zt + 5.6)], lambda k: .05 - .035 * k, "steel", 8)
    for x, f, z in ((-.9, .22, zt + 4.35), (-W, W + .2, zt + .3), (W, -W - .2, zt + .3), (-W, W + .2, .9 + 3 * STEP + .3), (W, -W - .2, .9 + 3 * STEP + .3)):
        drum(M, (x, f, z - .22), Z_, .10, .12, "dark", 12, .01)
        turnpart(M, [(.115, 0), (.125, .10), (.105, .22), (.05, .28), (0, .29)], (x, f, z - .10), Z_, "red", 14, wear=False)
        for a in range(4):
            run(M, [(x + .135 * math.cos(a * 1.571), f + .135 * math.sin(a * 1.571), z - .12), (x + .10 * math.cos(a * 1.571), f + .10 * math.sin(a * 1.571), z + .17), (x, f, z + .23)], .009, "steel", 5, .05)


def grating(M, S, x, f, z, w, l, m):
    """Open deck: bearing bars you can see through."""
    n = int(l / .30)
    for i in range(n + 1):
        cube(M, x, f - l / 2 + l * i / n, z, w, .035, .07, "steel", .004)
    for i in range(6):
        cube(M, x - w / 2 + w * (i + .5) / 6, f, z + .02, .03, l, .03, "steel", .003)
    for s in (-1, 1):
        beam(M, (x + s * w * .25, f - l / 2, z - .13), (x + s * w * .25, f + l / 2, z - .13), .10, .18, m, "I", .02)


def stair(M, x, f0, f1, z0, z1):
    zm = z1
    d = unit(vec(0, f1 - f0, zm - z0))
    for s in (-1, 1):
        beam(M, (x + s * .42, f0, z0), (x + s * .42, f1, zm), .035, .24, "steel", "box", up=Z_)
        run(M, [(x + s * .42, f0, z0 + 1.0), (x + s * .42, f1, zm + 1.0)], .026, "yellow_", 6)
        for k in (0, .5, 1):
            run(M, [(x + s * .42, f0 + (f1 - f0) * k, z0 + (zm - z0) * k), (x + s * .42, f0 + (f1 - f0) * k, z0 + (zm - z0) * k + 1.0)], .024, "yellow_", 6)
    n = 15
    for i in range(n):
        k = (i + .5) / n
        cube(M, x, f0 + (f1 - f0) * k, z0 + (zm - z0) * k, .80, .20, .035, "steel", .004)


def swing(M, S, z, bone, L, reach):
    """Walkway on a hinge: truss, floor, handrails, a white room or a fuel plate at its end."""
    o = (HX, HF)
    m = "white_" if bone == "arm_top" else "red_"
    for s in (-.75, .75):                                                     # hinge brackets on the column
        cube(M, W + .18, W + .18, z + s, .62, .62, .16, "steel", .02, yaw=45)
        drum(M, (HX, HF, z + s - .12), Z_, .20, .24, "dark", 16, .02)
    run(M, [(HX, HF, z - 1.0), (HX, HF, z + 1.0)], .11, "steel", 14, 0, bone)
    q = lambda a, b, c: (HX + b, HF + a, z + c)                                # a out along the arm, b to the right
    for b in (-.55, .55):
        for c in (-.70, .55):
            beam(M, q(.0, b, c), q(L, b * (1 if c < 0 else .9), c - (0 if c < 0 else .25)), .10, .10, m, "box", bev=.012, bone=bone)
        n = 7
        for i in range(n):
            a0, a1 = L * i / n, L * (i + 1) / n
            top = lambda a: .55 - .25 * a / L
            beam(M, q(a0, b, -.70), q(a1, b * .95, top(a1)), .055, .055, m, "box", bone=bone)
            beam(M, q(a1, b, -.70), q(a1, b * .95, top(a1)), .055, .055, m, "box", bone=bone)
    for i in range(int(L / .40)):
        cube(M, *q((i + .5) * .40, 0, -.66), 1.04, .34, .035, "steel", .006, bone=bone)
    for i in range(5):
        beam(M, q(L * i / 4, -.55, -.74), q(L * i / 4, .55, -.74), .06, .08, m, "box", bone=bone)
    for b, r, mt in ((-.70, .07, "steel"), (.68, .055, "yellow_"), (.80, .035, "hose")):
        run(M, [q(.1, b, -.35), q(L * .9, b, -.35), q(L + .3, b * .5, -.35)], r, mt, 8, .25, bone)
    run(M, [(W - .1, W - .3, z - .2), (W + .25, W + .55, z - .75), q(.35, -.62, -.38)], .06, "hose", 8, .3, bone)
    if bone == "arm_top":                                                     # the clean room the crew walks through
        cube(M, *q(L + .95, 0, .35), 2.1, 1.9, 2.3, "white_", .06, 2, bone=bone)
        pan(M, S, *q(L + .95 + .95, 0, .30), 1.30, 1.95, "dark", lambda d: (d.vents(0, .3 * K, .9 * K, .5 * K, 6), d.text("CREW", 0, -.5 * K, .22 * K, 0, "decal")), .05, "front", bev=.02, bone=bone)
        for s, look in ((1, "right"), (-1, "left")):
            pan(M, S, *q(L + .95, s * 1.05, .45), 1.5, 1.5, "white_", lambda d: (d.groove(np.abs(d.rim - .08 * K), .012 * K, .001), d.text("ACCESS 1", 0, .3 * K, .2 * K, 0, "decal"), hazard(d, np.abs(d.y + .55 * K) - .10 * K, .3), d.drips(6, .03 * K)), .03, look, bev=.01, bone=bone)
        for i in range(6):                                                    # rubber bellows that seals on the hull
            c = q(L + 1.95 + .07 * i, 0, .30)
            cube(M, *c, 1.6 - .06 * (i % 2), .05, 2.1 - .06 * (i % 2), "hose", .015, bone=bone)
    else:                                                                     # quick-release plate for propellant and power
        cube(M, *q(L + .35, 0, .0), 1.4, .30, 1.5, "yellow_", .05, 2, bone=bone)
        for b, c, r in ((-.40, .35, .15), (.05, .35, .15), (.42, .30, .09), (-.35, -.25, .10), (.0, -.25, .08), (.35, -.25, .08)):
            turnpart(M, [(r, 0), (r, .16), (r * 1.25, .18), (r * 1.25, .26), (r * .8, .28), (r * .8, .16), (0, .16)], q(L + .48, b, c), MUZZLE, "steel", 14, bone, caps=(False, False))
            run(M, [q(L + .25, b, c), q(L - .25, b, c + .02), q(L - .8, b * .8 - .1, -.30)], r * .55, "hose", 8, .25, bone)


def services(M, S):
    # cable ladder and pipes up the left side
    for f, r, m in ((-1.2, .12, "steel"), (-.85, .09, "yellow_"), (-.55, .07, "steel")):
        run(M, [(-W - .32, f, .7), (-W - .32, f, .9 + H * .9), (-W + .2, f, .9 + H * .9)], r, m, 10, .3)
        for i in range(DECKS):
            flange(M, (-W - .32, f, .9 + STEP * (i + .45)), Z_, r, "steel", .08, 6, seg=12)
    for f in (.25, .95):
        beam(M, (-W - .26, f, .7), (-W - .26, f, .9 + H), .04, .10, "steel", "box")
    for i in range(48):
        run(M, [(-W - .26, .25, 1.0 + i * .5), (-W - .26, .95, 1.0 + i * .5)], .015, "steel", 4, ends=(False, False))
    for j in range(5):
        run(M, [(-W - .32, .34 + .12 * j + .01 * math.sin(z * 2 + j), z) for z in np.linspace(.4, .4 + H, 13)], .035, "hose", 6)
    for i in range(DECKS):
        z = .9 + (i + 1) * STEP - .4
        cube(M, -W - .18, -.15 + 0, z - .02, .10, 3.0, .08, "steel", .008)
    # number boards and a sign at the door
    pan(M, S, 0, W + .22, 7.0, 2.6, 1.6, "white_", lambda d: (sign(d, [("ELA 3", 0, .22, .58), ("LAUNCH ZONE", 0, -.45, .22)], "rubber", "rubber"), d.drips(9, .04 * K), d.dents(5, (.1 * K, .25 * K), .01 * K)), .05, bev=.012, cut=.08)
    for x in (-.9, .9):
        cube(M, x, W + .16, 7.0, .08, .14, 1.4, "steel", .01)
    # floodlights on the corners, aimed at the rocket (front right)
    for x, f, z in ((-W, W + .1, 9.6), (-W, W + .1, 17.6), (W + .1, -W, 13.6), (W + .1, -W, 21.6)):
        run(M, [(x, f, z), (x * 1.18, f * 1.18, z + .22)], .05, "steel", 8)
        for k in (-.28, .28):
            flood(M, S, (x * 1.24 + (k if f > 0 else 0), f * 1.24 + (0 if f > 0 else k), z + .12), at(.8, .8, -.45), .24, seg=14)
    # guy cables from the arms' tips back up to the tower
    for z, L, b in ((19.3, 5.2, "arm_top"), (8.6, 4.2, "arm_low")):
        for s in (-.5, .5):
            run(M, [(HX, HF, z + 2.6), (HX + s, HF + L * .9, z + .30)], .020, "dark", 6, 0, b)
        run(M, [(HX, HF, z + .9), (HX, HF, z + 2.7)], .07, "steel", 10, 0, b)
        cube(M, W + .18, W + .18, z + 2.35, .5, .5, .12, "steel", .02, yaw=45)


GANTRY_BONES = [(RT, None, (0, 0, 0), (0, 0, 4)), ("arm_top", RT, (HX, HF, 18.3), (HX, HF, 20.3)), ("arm_low", RT, (HX, HF, 7.6), (HX, HF, 9.6))]


def build_launch_gantry():
    return build_place("Launch Gantry", 15.0, {"gantry_tower": lattice, "gantry_arms": lambda M, S: (swing(M, S, 19.3, "arm_top", 5.2, 1), swing(M, S, 8.6, "arm_low", 4.2, 0), services(M, S))}, GANTRY_BONES, res=1100, use=("concrete",),
                       paints={"red_": ((.440, .040, .024), (.330, .026, .018)), "white_": ((.640, .630, .600), (.530, .520, .490)), "yellow_": ((.620, .370, .025), (.500, .285, .020))},
                       accent=((.640, .390, .030), (.520, .300, .022)), mark=(.050, .055, .065), mark2=(.050, .055, .065), wear=.016, grime=.9, dust=.12, streak=(.60, (.22, .11, .05)), dusty=.22)


if __name__ == "__main__":
    finish(build_launch_gantry(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
