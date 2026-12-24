# ============================================================================
#  SHIP CRADLE  (id: ship_cradle)   hangar dock for a small starship, 12 m long
#  Two heavy skids with four clamp arms, a maintenance gantry with a ladder,
#  fuel hoses on reels, hazard stripes and work lights.
#  Bones: root, clamp_fl, clamp_fr, clamp_bl, clamp_br (the arms open outward)
# ============================================================================
ID = "ship_cradle"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SX, L = 1.55, 12.0                                                            # skids at +-SX, whole length
ARMS = {"clamp_fr": (1, 3.1), "clamp_fl": (-1, 3.1), "clamp_br": (1, -2.9), "clamp_bl": (-1, -2.9)}
HZ = .92                                                                      # height of the clamp hinges


def skids(M, S):
    for s in (1, -1):
        x = s * SX
        # box girder with sloped noses, plated sides
        P = [(-L / 2, .10), (-L / 2 + .55, .02), (L / 2 - .55, .02), (L / 2, .10), (L / 2, .34), (L / 2 - .35, .56), (-L / 2 + .35, .56), (-L / 2, .34)]
        prism(M, P, MUZZLE, Z_, .56, (x + .28, 0, 0), "enamel", .022, 2)
        for f, l, m in ((-4.6, 1.9, "enamel"), (-1.0, 2.6, "blue"), (1.35, 1.7, "enamel"), (4.7, 1.8, "blue")):
            for look, q in (("right", 1), ("left", -1)):
                pan(M, S, x + q * .28, f, .30, l, .40, m, skin(.9, words=[({-4.6: "BAY 2", -1.0: "CRADLE 02", 1.35: "20 T", 4.7: "KEEP CLEAR"}[f], 0, .1, .15, 0, "decal")], hatch=.15), .022, look, bev=.008, step=1.0, cut=.05)
        pan(M, S, x, 0, .56, .50, L - .9, "yellow_", lambda d: (d.stripes(np.abs(d.x) - .19 * K, .55 * K, "rubber", 45), tread(d, None, .075, .0010), flake(d, .26, .35, "trim", streaks=0), d.scuffs(18, (.1 * K, .6 * K)), d.scrapes(20, (.1 * K, .5 * K), (.002 * K, .006 * K))), .014, "up", bev=.004, step=2.0)
        for f in (-5.80, -3.45, .40, 2.5, 5.80):                       # feet with levelling screws
            if f != .40:
                for q in (-1, 1):
                    cube(M, x + q * .40, f, .20, .24, .34, .10, "steel", .012, 2)
                    turnpart(M, [(.12, 0), (.12, .03), (.045, .05), (.045, .34), (.07, .345), (.07, .39), (0, .395)], (x + q * .42, f, .0), Z_, "steel", 12)
            else:
                bolts_on(M, [(x + q * .31, f + a, .30 + b) for q in (-1, 1) for a in (-.09, .09) for b in (-.10, .10)], X_, .022, .02)
    for f in (-5.3, -2.9, .1, 3.1, 5.3):                                      # cross beams
        beam(M, (-SX + .26, f, .28), (SX - .26, f, .28), .26, .30, "enamel" if abs(f) > 5 else "blue", "I", .030, bev=.004)
    # keel tray: cable channel and rubber keel blocks between the skids
    tray(M, (-.42, -5.1, .46), (-.42, 5.1, .46), .30, 6, 2)
    for f in (-4.2, -1.4, 1.6, 4.3):
        cube(M, .25, f, .50, .92, .55, .16, "steel", .02, 2)
        cube(M, .25, f, .64, .78, .42, .14, "hose", .03, 2)
        beam(M, (-SX + .26, f, .40), (SX - .26, f, .40), .10, .10, "steel", "box", bev=.01)
    run(M, [(.95, -5.6, .16), (.95, 4.9, .16)], .055, "yellow_", 12)
    run(M, [(.78, -5.6, .14), (.78, 3.0, .14), (.55, 3.3, .14), (.55, 5.4, .14)], .035, "steel", 10, .1)
    for f in (-3.9, -.6, 2.4):
        flange(M, (.95, f, .16), MUZZLE, .055, "steel", .06, 6)


def clamps(M, S):
    for b, (s, f) in ARMS.items():
        x = s * SX
        # fixed pedestal with a hinge pin
        for q in (-1, 1):
            prism(M, [(-.30, .55), (.30, .55), (.20, HZ + .12), (.10, HZ + .20), (-.10, HZ + .20), (-.20, HZ + .12)], X_, Z_, .07, (x, f + q * .33 + .035, 0), "enamel", .016, 2)
        turnpart(M, [(.095, -.44), (.095, .44)], (x, f, HZ), MUZZLE, "steel", 18)
        for q in (-1, 1):
            turnpart(M, [(.14, 0), (.14, .05), (.10, .07), (0, .07)], (x, f + q * .40, HZ), MUZZLE * q, "steel", 6)
        # arm: a heavy boomerang that leans in over the hull; section grows and thins
        C = [(x, HZ), (x + s * .52, HZ + .62), (x + s * .46, HZ + 1.20), (x - s * .06, HZ + 1.62)]
        W = (.24, .30, .24, .17)
        out, inn = [], []
        for i, (cx, cz) in enumerate(C):
            a, c = C[max(0, i - 1)], C[min(3, i + 1)]
            t = np.array((c[0] - a[0], c[1] - a[1]))
            t /= np.linalg.norm(t)
            n = np.array((t[1], -t[0])) * s
            out.append((cx + n[0] * W[i], cz + n[1] * W[i]))
            inn.append((cx - n[0] * W[i] * .8, cz - n[1] * W[i] * .8))
        P = out + inn[::-1]
        area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1]))
        P = P if area > 0 else P[::-1]
        prism(M, P, X_, Z_, .40, (0, f + .20, 0), "enamel", .024, 2, b)
        cen = np.mean(P, 0)
        for q in (1, -1):                                                     # side plates with lightening pockets and lettering
            sm = [(cen[0] + (p[0] - cen[0]) * .80, cen[1] + (p[1] - cen[1]) * .84) for p in P]
            prism(M, sm, X_, Z_, .030, (0, f + q * .20 + (.030 if q > 0 else 0), 0), "yellow_" if q > 0 else "blue", .008, 1, b)
            for i in (1, 2):
                drum(M, (C[i][0], f + q * .228, C[i][1]), MUZZLE * q, .075, .03, "steel", 16, .006, b)
            bolts_on(M, [(C[i][0] + a, f + q * .23, C[i][1] + e) for i in (1, 2) for a, e in ((-.11, -.02), (.02, .11), (.02, -.11))], MUZZLE * q, .018, .014, bone=b)
        turnpart(M, [(.21, -.19), (.21, .19)], (x, f, HZ), MUZZLE, "blue", 20, b)
        # jaw: swivel head with a ribbed rubber pad that follows the hull
        jx, jz = C[3]
        cube(M, jx - s * .10, f, jz + .02, .22, .62, .20, "steel", .03, 2, roll=-s * 38, bone=b)
        q_ = place((jx - s * .16, f, jz - .10), 0, 0, -s * 38)
        for i in range(9):
            c = q_(0, (-.36 + .09 * i), -.02)
            box(M, (g3(*c), q_.X, q_.F, q_.Z), (.40 * K, .074 * K, .12 * K), "hose", b, .018 * K, 2)
        box(M, (g3(*q_(0, 0, .055)), q_.X, q_.F, q_.Z), (.42 * K, .84 * K, .05 * K), "steel", b, .012 * K, 2)
        # hydraulic ram outside
        p1 = np.array((C[1][0] + s * .20, f, C[1][1] - .05))
        p0 = np.array((x + s * .40, f, .50))
        ax = at(*(p1 - p0))
        Lr = float(np.linalg.norm(p1 - p0))
        turnpart(M, [(.07, 0), (.085, .02), (.085, Lr * .58), (.095, Lr * .59), (.095, Lr * .64), (.05, Lr * .65)], tuple(p0), ax, "red_", 16)
        turnpart(M, [(.045, Lr * .40), (.045, Lr * .97), (.075, Lr * .975), (.075, Lr * 1.04)], tuple(p0), ax, "steel", 14, b)
        cube(M, x + s * .36, f, .50, .26, .24, .14, "steel", .02, 2)
        run(M, [(x + s * .34, f + .16, .52), (x + s * .55, f + .20, .75), (x + s * .52, f + .10, .95)], .020, "hose", 8, .1)
        turnpart(M, [(.045, 0), (.05, .03), (.04, .08), (0, .09)], (C[2][0] + s * .20, f, C[2][1] + .18), Z_, "amber", 14, b, wear=False)


def gantry(M, S):
    # walkway on the left-hand side: x from -4.1 to -3.0, deck at 2.4 m
    x0, x1, z, fa, fb = -4.15, -3.05, 2.40, -4.4, 4.2
    legs = (-4.1, -1.3, 1.5, 3.9)
    for f in legs:
        for x in (x0 + .06, x1 - .06):
            beam(M, (x, f, 0), (x, f, z - .10), .14, .14, "yellow_", "I", .018)
            cube(M, x, f, .02, .32, .32, .04, "steel", .008)
            bolts_on(M, [(x + a, f + b, .04) for a in (-.11, .11) for b in (-.11, .11)], Z_, .020, .02)
        beam(M, (x0 + .06, f, .5), (x1 - .06, f, z - .5), .05, .05, "steel", "L", .008)
        beam(M, (x0, f, z - .12), (x1, f, z - .12), .10, .14, "yellow_", "I", .014)
    for x in (x0 + .06, x1 - .06):
        beam(M, (x, fa, z - .06), (x, fb, z - .06), .10, .16, "yellow_", "C", .014)
        for a, b in zip(legs, legs[1:]):
            beam(M, (x, a, .35), (x, b, z - .35), .05, .05, "steel", "L", .008)
    n = 5
    for i in range(n):                                                        # deck: gratings with a tread strip
        f0, f1 = fa + (fb - fa) * i / n, fa + (fb - fa) * (i + 1) / n
        for k in range(8):
            cube(M, x0 + .10 + (x1 - x0 - .20) * k / 7, (f0 + f1) / 2, z + .012, .016, f1 - f0 - .03, .045, "steel", .003)
        for k in range(12):
            cube(M, (x0 + x1) / 2, f0 + (f1 - f0) * (k + .5) / 12, z + .022, x1 - x0 - .16, .014, .026, "steel", .003)
    handrail(M, [(x1, fb - .75, z + .03), (x1, fb, z + .03), (x0, fb, z + .03), (x0, fa, z + .03), (x1, fa, z + .03), (x1, 1.2, z + .03)], 1.05, "yellow_", 1.3, .024, (.52,), "yellow_", seg=8)
    ladder(M, x1 + .32, fa + .60, 0, z + 1.05, .46, "steel", .30, .020, False, 1, yaw=-90)
    # drop-down plank toward the ship
    cube(M, x1 + .55, 2.30, z - .02, 1.15, .80, .05, "steel", .008)
    pan(M, S, x1 + .55, 2.30, z + .005, 1.12, .78, "blue", lambda d: (tread(d, None, .07, .0012), hazard(d, np.abs(np.abs(d.y) - .33 * K) - .05 * K, .2)), .008, "up", bev=.002, step=.8)
    for f in (1.95, 2.65):
        run(M, [(x1, f, z + 1.02), (x1 + 1.08, f, z + .02)], .012, "dark", 6)
    # hose reels hanging under the deck side, hoses drooping to the cradle
    for i, (f, m, r) in enumerate(((-3.2, "red_", .034), (-2.1, "yellow_", .040), (.4, "hose", .046))):
        c = (x1 + .12, f, 1.55)
        for q in (-1, 1):
            turnpart(M, [(.36, -.012), (.38, 0), (.36, .012), (.05, .012)], (c[0] + q * .15, f, c[2]), X_, "blue", 24)
            for k in range(4):
                run(M, [(c[0] + q * .165, f + .05 * math.cos(k * 1.571), c[2] + .05 * math.sin(k * 1.571)), (c[0] + q * .165, f + .34 * math.cos(k * 1.571), c[2] + .34 * math.sin(k * 1.571))], .014, "steel", 6)
        turnpart(M, [(.05, -.24), (.05, .24)], c, X_, "steel", 14)
        for k in range(4):
            R = .15 + r * .5 + r * 1.7 * (k // 2)
            for q in range(3):
                run(M, [(c[0] - .10 + .10 * q + (.05 if k % 2 else 0), f + R * math.cos(a), c[2] + R * math.sin(a)) for a in np.linspace(0, 6.2832, 17)], r, m, 7, ends=(False, False)) if k in (0, 2) else None
        beam(M, (c[0], f - .30, 2.28), (c[0], f - .06, c[2]), .06, .03, "steel", "box", bev=.004)
        beam(M, (c[0], f + .30, 2.28), (c[0], f + .06, c[2]), .06, .03, "steel", "box", bev=.004)
        e = (-SX - .15, f + .9, 1.02 + .1 * i)
        run(M, [c[:1] + (f + .28, c[2] - .1), (c[0] + .15, f + .42, .55), (c[0] + .55, f + .7, .16), (-SX - .72, f + .88, .20), (e[0] - .16, e[1], e[2] - .20), e], r, m, 10, .35)
        turnpart(M, [(r, 0), (r * 1.5, .02), (r * 1.5, .10), (r * 1.9, .11), (r * 1.9, .17), (r * 1.2, .18), (r * 1.2, .26), (0, .26)], e, unit(at(.8, 0, .6)), "steel", 14)
        run(M, [(e[0] - .02, f + .9, .56), (e[0] - .02, f + .9, e[2] - .02)], .022, "steel", 8)
    # work lights on two masts and under the deck
    for f, y in ((fb - .15, .4), (fa + .15, -.4)):
        run(M, [(x0 + .02, f, z), (x0 + .02, f, z + 2.0)], .035, "steel", 10)
        cube(M, x0 + .02, f, z + 2.0, .70, .06, .06, "steel", .01, yaw=0)
        for q in (-.24, .24):
            flood(M, S, (x0 + .02 + q, f + (.02 if f < 0 else -.02), z + 2.14), at(.85, -y * .9, -.72), .16, seg=16)
    for f in (-2.7, .1, 2.7):
        cube(M, (x0 + x1) / 2, f, z - .17, .14, 1.0, .06, "strip", .02, 2)
    # control desk at the front of the gantry, fuel valve station
    prism(M, [(0, 0), (.34, 0), (.34, .82), (.10, 1.12), (0, 1.12)], X_, Z_, .80, (x1 + .10, 3.62 + .40, 0), "enamel", .018, 2)
    face(M, S, g3(x1 + .10 + .232, 3.62, .982), BACK, unit(at(-.24, 0, .30)), .66 * K, .30 * K, "screen", lambda d: readout(d, "CLAMPS", 5, True, frame=.012, seed=9), .010 * K, 0, 0, RT, .003 * K, .4 * K, .01 * K)
    for i, m in enumerate(("green", "red_", "yellow_", "red_")):
        turnpart(M, [(.028, 0), (.028, .02), (.02, .03), (0, .03)], (x1 + .44, 3.40 + .14 * i, .66), X_, m, 14)
    pan(M, S, x0 + .013, -.1, 1.45, 1.5, .55, "yellow_", lambda d: (sign(d, [("DOCK 02", 0, .06, .20), ("MAX 20 TONNES", 0, -.15, .085)], "rubber", "rubber"), d.dents(3, (.05 * K, .1 * K), .006 * K)), .012, "right", bev=.003)
    pan(M, S, x0 - .013, -.1, 1.45, 1.5, .55, "yellow_", lambda d: (sign(d, [("DOCK 02", 0, .06, .20), ("MAX 20 TONNES", 0, -.15, .085)], "rubber", "rubber"), d.dents(3, (.05 * K, .1 * K), .006 * K)), .012, "left", bev=.003)


def build_ship_cradle():
    bones = [(RT, None, (0, 0, 0), (0, 0, 1))] + [(b, RT, (s * SX, f, HZ), (s * SX, f, HZ + .8)) for b, (s, f) in ARMS.items()]
    return build_place("Ship Cradle", 6.1, {"cradle_skids": lambda M, S: (skids(M, S), clamps(M, S)), "cradle_gantry": gantry}, bones, res=1250, use=("screen",), paints=CRADLE_PAINT,
                       lamps_={"strip": (1.0, .60, .22), "amber": (1.0, .46, .06)}, screen=((1.0, .56, .17), (1.0, .10, .03)), **{**CRADLE, "wear": .022})


if __name__ == "__main__":
    finish(build_ship_cradle(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
