# ============================================================================
#  HARBOUR CONTAINER CRANE  (id: harbour_crane)   25 m tall, 40 m from end to end
#  Portal legs on rail bogies, twin box girder with a long boom over the water,
#  stays from the A-frame, winch house, driver's cab, trolley, ropes, spreader.
#  Blistered blue paint, rust and hazard stripes.
#  Bones: root, trolley (runs along the girder), spreader (up and down)
# ============================================================================
ID = "harbour_crane"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
LX, LF, GZ, GX, TIP, TAIL, APEX = 5.0, 6.0, 17.6, 1.75, 25.6, -13.4, 24.5       # legs across and along, underside of the girder, girder beside the middle, both ends, top of the A-frame
TF, SZ = 15.6, 8.2                                                              # where the trolley stands, height of the spreader


def rusted(words=(), extra=None, seams=3.0, haz=None):
    """Side of a box girder: welded plates, bolted joints, paint letting go in sheets."""
    def art(d):
        g = d.rng.uniform
        along = d.w >= d.t
        L, x = (d.w, d.x) if along else (d.t, d.y)
        for k in np.arange(-L / 2 + seams * K / 2, L / 2, seams * K):
            d.raise_(np.abs(x - k) - .012 * K, .0016, .004)
        for s in (-1, 1):
            d.raise_(np.abs((d.y if along else d.x) - s * ((d.t if along else d.w) / 2 - .07 * K)) - .010 * K, .0012, .003)
        for w in words:
            d.text(w[0], w[1] * K, w[2] * K, w[3] * K, 0, w[4] if len(w) > 4 else "decal", .18)
        if haz:
            hazard(d, haz(d), .60)
        if extra:
            extra(d)
        n = d.w * d.t / K / K
        flake(d, .40, .9, streaks=int(3 + 1.4 * d.w / K))
        for _ in range(int(3 + 1.1 * n)):
            q = blotch(d, g(-.5, .5) * d.w, g(-.5, .5) * d.t, g(.04, .20) * K)
            d.paint("trim", q, .95), d.sink(q, .0012, .001)
        d.runs([(g(-.5, .5) * d.w, g(-.1, .5) * d.t) for _ in range(int(5 + 2.0 * d.w / K))], (.25 * K, 1.4 * K), .030 * K, .95)
        d.scuffs(int(2 + .6 * n), (.15 * K, .6 * K))
    return art


def boxed(M, S, a, b, w, h, mat="enamel", art=None, up=None, bone=RT, bev=.035):
    beam(M, a, b, w, h, mat, "box", bev=bev, up=up, bone=bone)


def bogies(M, S):
    for f in (-LF, LF):
        cube(M, 0, f, -.17, 15.0, 1.5, .34, "concrete", .03)                    # strip of quay with its rail
        beam(M, (-7.5, f, .075), (7.5, f, .075), .13, .15, "steel", "I", .03)
        for x in np.arange(-7.2, 7.3, .8):
            cube(M, x, f, .012, .16, .42, .024, "rusty", .004)
            bolts_on(M, [(x, f + s * .15, .024) for s in (-1, 1)], Z_, .022, .03, "rusty")
        # sill beam, hazard stripes on its water side
        boxed(M, S, (-LX - 1.5, f, 2.05), (LX + 1.5, f, 2.05), .80, 1.0)
        for s, look in ((1, "front"), (-1, "back")):
            pan(M, S, 0, f + s * .402, 2.05, 9.0, .84, "enamel", rusted([("KEEP CLEAR OF RAILS", .95, .02, .27)] if s * f > 0 else [("PORT OF BRISAY", 0, .02, .34)]), .008, look, bev=.002, step=1.0, seed=20 + s + int(f))
            for e in (-1, 1):
                pan(M, S, e * 5.55, f + s * .402, 2.05, 1.9, .84, "yellow_", lambda d: (hazard(d, d.rim * 0 - 1, .52), flake(d, .4, .4, streaks=4)), .008, look, bev=.002, step=1.0)
        for e in (-1, 1):
            x0 = e * LX
            # equaliser: one big beam, two trucks, four wheels
            prism(M, [(-1.45, .98), (-1.15, .98), (-.5, 1.22), (.5, 1.22), (1.15, .98), (1.45, .98), (1.45, 1.20), (.62, 1.62), (-.62, 1.62), (-1.45, 1.20)], X_, Z_, .42, (x0, f - .21, 0), "yellow_", .03, 2)
            drum(M, (x0, f, 1.42), MUZZLE, .16, .62, "steel", 20, .02)
            for k in (-1, 1):
                xt = x0 + k * 1.25
                prism(M, [(-.86, .30), (.86, .30), (.86, .58), (.42, .96), (-.42, .96), (-.86, .58)], X_, Z_, .34, (xt, f - .17, 0), "yellow_", .025, 2)
                pan(M, S, xt, f + (.172 if f > 0 else -.172), .56, 1.2, .34, "yellow_", lambda d: (hazard(d, d.rim * 0 - 1, .42), flake(d, .5, .3, streaks=3)), .006, "front" if f > 0 else "back", bev=.002, step=.5)
                drum(M, (xt, f, 1.02), MUZZLE, .10, .50, "steel", 16, .012)
                for w in (-.50, .50):
                    turnpart(M, [(.05, -.13), (.30, -.13), (.33, -.11), (.33, -.085), (.275, -.075), (.275, .075), (.33, .085), (.33, .11), (.30, .13), (.05, .13)], (xt + w, f, .15 + .275), MUZZLE, "steel", 28)
                    drum(M, (xt + w, f, .425), MUZZLE, .085, .46, "rusty", 14, .01)
                cube(M, xt + k * .55, f + .42, .62, .42, .40, .36, "blue", .04, 2)               # drive motor
                turnpart(M, [(.13, 0), (.15, .02), (.15, .36), (.12, .40), (0, .40)], (xt + k * .55, f + .50, .62), MUZZLE, "blue", 18)
            prism(M, [(0, .0), (.30, .12), (.30, .30), (0, .42)], X_ * e, Z_, .30, (x0 + e * 2.09, f - .15, .36), "yellow_", .02)                      # rail sweep and buffer
            turnpart(M, [(.11, 0), (.13, .02), (.13, .22), (.09, .30), (0, .31)], (x0 + e * 1.555, f, 2.05), X_ * e, "hose", 20)
            cube(M, x0 + e * 1.53, f, 2.05, .06, .46, .46, "steel", .01)                             # rubber buffer on its plate
            bolts_on(M, [(x0 + e * 1.56, f + a, 2.05 + b_) for a in (-.17, .17) for b_ in (-.17, .17)], X_ * e, .034, .03)
    # drum the power cable winds on, and its slot in the quay
    turnpart(M, [(.25, -.20), (1.15, -.20), (1.18, -.17), (1.15, -.14), (.30, -.12), (.30, .12), (1.15, .14), (1.18, .17), (1.15, .20), (.25, .20)], (-2.6, LF + .95, 2.35), MUZZLE, "yellow_", 40)
    for i in range(8):
        a = rad(45 * i)
        for s in (-1, 1):
            beam(M, (-2.6 + .28 * math.cos(a), LF + .95 + s * .19, 2.35 + .28 * math.sin(a)), (-2.6 + 1.13 * math.cos(a), LF + .95 + s * .19, 2.35 + 1.13 * math.sin(a)), .06, .03, "yellow_", "box", bev=.004)
    for r in (.42, .56, .70, .84):
        turnpart(M, [(r - .06, -.10), (r, -.06), (r + .01, 0), (r, .06), (r - .06, .10)], (-2.6, LF + .95, 2.35), MUZZLE, "hose", 36, caps=(False, False))
    run(M, [(-1.72, LF + .95, 2.35), (-1.70, LF + .95, 1.0), (-1.60, LF + .95, .10), (-1.1, LF + .95, .035), (4.0, LF + .70, .035), (7.4, LF + .70, .035)], .032, "hose", 8, .3)
    cube(M, -2.6, LF + .62, 2.35, .26, .50, .26, "steel", .03)


def portal(M, S):
    for x in (-LX, LX):
        for f in (-LF, LF):
            boxed(M, S, (x, f, 2.5), (x * .985, f * .985, GZ - .9), .95, .80, up=MUZZLE)
            s = 1 if f > 0 else -1
            pan(M, S, x, f + s * .478, 7.0, .74, 8.4, "enamel", rusted(haz=lambda d: np.maximum(d.y + d.t / 2 - 1.7 * K, -1e3)), .008, "front" if s > 0 else "back", bev=.002, step=1.2, seed=40 + s + int(x), tilt=.3)
            e = 1 if x > 0 else -1
            pan(M, S, x + e * .402, f, 7.0, .86, 8.4, "enamel", rusted(haz=lambda d: np.maximum(d.y + d.t / 2 - 1.7 * K, -1e3)), .008, "right" if e > 0 else "left", bev=.002, step=1.2, seed=44 + s + int(x), tilt=.3)
        # portal beam and braces in the side frames
        boxed(M, S, (x, -LF, 9.2), (x, LF, 9.2), .70, .95)
        e = 1 if x > 0 else -1
        pan(M, S, x + e * .352, 0, 9.2, 10.4, .78, "enamel", rusted([("04", -3.6, 0, .60, "accent"), ("SWL 40 T", .6, 0, .46)]), .008, "right" if e > 0 else "left", bev=.002, step=1.2, seed=50 + e)
        for a, b in (((x, -LF, 10.1), (x, .2, GZ - .8)), ((x, LF, 10.1), (x, -.2, GZ - .8))):
            run(M, [a, b], .22, "enamel", 14)
        for p in ((x, -LF + .25, 10.2), (x, LF - .25, 10.2)):
            cube(M, *p, .10, 1.0, .9, "enamel", .02)
        cube(M, x, 0, GZ - 1.0, .10, 1.5, 1.0, "enamel", .02)
        boxed(M, S, (x * .985, -LF - .3, GZ - .55), (x * .985, LF + .3, GZ - .55), .70, .80)
    for f in (-LF, LF):                                                       # cross beams the girder sits on
        boxed(M, S, (-LX - .2, f, GZ - .55), (LX + .2, f, GZ - .55), .90, 1.05)
        for s, look in ((1, "front"), (-1, "back")):
            pan(M, S, 0, f + s * .452, GZ - .55, 9.0, .86, "enamel", rusted([("BRISAY  CRANE 04", 0, 0, .52)] if f * s > 0 else []), .008, look, bev=.002, step=1.2, seed=60 + s + int(f))
        for x in (-LX, LX):
            prism(M, [(0, 0), (1.5, 0), (0, -1.6)], X_ * (-1 if x > 0 else 1), Z_, .10, (x * .985, f + (.05 if x > 0 else -.05), GZ - 1.05), "enamel", .02)
    # stairs up the landward leg, three flights, then a ladder in a cage
    z = 2.55
    x0 = LX + .95
    for i in range(3):
        z1 = z + 3.6
        a, b = (-LF + 3.6, -LF + .4) if i % 2 else (-LF + .4, -LF + 3.6)
        flight(M, x0, a, b, z, z1)
        cube(M, x0, b + (.45 if b > a else -.45), z1 - .02, .95, .95, .05, "steel", .01)
        f_ = b + (.90 if b > a else -.90)
        handrail(M, [(x0 - .44, b, z1), (x0 - .44, f_, z1), (x0 + .44, f_, z1), (x0 + .44, b, z1)], 1.05, "yellow_", .9, .020, (.52,), None, seg=6)
        beam(M, (LX + .3, b, z1 - .10), (x0 + .4, b, z1 - .10), .10, .14, "steel", "I", .014)
        z = z1
    ladder(M, x0, -LF + .15, z, GZ + 1.5, .46, "yellow_", .32, .020, True, -1)


def flight(M, x, f0, f1, z0, z1):
    n = 15
    for s in (-1, 1):
        beam(M, (x + s * .40, f0, z0), (x + s * .40, f1, z1), .035, .20, "yellow_", "box", bev=.004)
        run(M, [(x + s * .40, f0, z0 + .05), (x + s * .40, f0, z0 + 1.02), (x + s * .40, f1, z1 + 1.02), (x + s * .40, f1, z1 + .05)], .019, "yellow_", 6, .06)
        run(M, [(x + s * .40, f0, z0 + .55), (x + s * .40, f1, z1 + .55)], .013, "yellow_", 5)
    for i in range(n):
        t = (i + .5) / n
        cube(M, x, f0 + (f1 - f0) * t, z0 + (z1 - z0) * t, .78, .24, .028, "steel", .003)


def girder(M, S):
    h = 1.35
    zc = GZ + h / 2
    joint = 7.1
    for s in (-1, 1):
        x = s * GX
        boxed(M, S, (x, TAIL, zc), (x, joint - .15, zc), .75, h)
        boxed(M, S, (x, joint + .15, zc), (x, TIP - 2.0, zc), .75, h)
        boxed(M, S, (x, TIP - 2.0, zc), (x, TIP, zc + .18), .75, h * .80)
        look = "right" if s > 0 else "left"
        for a, b, w in ((TAIL + .1, -3.2, ()), (-3.0, joint - .3, [("BRISAY", 0, 0, .66)]), (joint + .3, 16.2, [("PORT AUTHORITY", .25, 0, .62)]), (16.4, TIP - 2.1, ())):
            pan(M, S, x + s * .377, (a + b) / 2, zc, b - a, h - .10, "enamel", rusted(w), .010, look, bev=.002, step=1.4, seed=int(80 + a * 3 + s))
        pan(M, S, x - s * .377, (TAIL + TIP - 2) / 2, zc, TIP - 2 - TAIL - .2, h - .12, "enamel", rusted(), .008, "left" if s > 0 else "right", bev=.002, step=2.5, seed=95 + s)
        # hinge of the boom
        for k in (-1, 1):
            turnpart(M, [(.62, -.05), (.66, -.02), (.66, .02), (.62, .05)], (x + k * .42, joint, zc + .25), X_, "steel", 24)
        drum(M, (x, joint, zc + .25), X_, .22, 1.02, "steel", 20, .02)
        # rail the trolley rolls on, walkway outside with its railing
        beam(M, (x - s * .12, TAIL + .3, GZ + h + .06), (x - s * .12, TIP - .4, GZ + h + .06), .10, .12, "steel", "I", .02)
        xw = x + s * .92
        for a, b in ((TAIL, joint - .1), (joint + .1, TIP - .3)):
            pan(M, S, xw, (a + b) / 2, GZ + h - .10, .84, b - a, "steel", lambda d: tread(d, p=.22, v=.0010), .04, "up", bev=.006, step=2.0)
            handrail(M, [(xw + s * .40, a, GZ + h - .08), (xw + s * .40, b, GZ + h - .08)], 1.05, "yellow_", 1.9, .020, (.52,), "yellow_", seg=6)
            for f in np.arange(a + .6, b, 2.4):
                prism(M, [(0, 0), (.92, 0), (.92, -.06), (0, -.62)], X_ * s, Z_, .05, (x + s * .37, f - .025 * s, GZ + h - .12), "enamel", .006)
    for f in (TAIL + .30, TIP - .22):
        boxed(M, S, (-GX - .37, f, zc + (.18 if f > 0 else 0)), (GX + .37, f, zc + (.18 if f > 0 else 0)), .60, 1.05)
    pan(M, S, 0, TIP + .082, zc + .18, 3.9, .86, "yellow_", lambda d: (hazard(d, d.rim * 0 - 1, .60), flake(d, .4, .4, streaks=8)), .008, "front", bev=.002, step=1.0)
    # buffers, floodlights on the boom, red lamps
    for s in (-1, 1):
        for f in (9.5, 14.0, 19.0, 23.6):
            flood(M, S, (s * (GX + .75), f, GZ - .22), at(s * .15, .1, -1), .20, "gun", "white", seg=16)
        cube(M, s * GX, TIP - .1, GZ + h + .28, .10, .10, .30, "steel", .01)
        turnpart(M, [(.07, 0), (.075, .02), (.07, .14), (.045, .19), (0, .20)], (s * GX, TIP - .1, GZ + h + .42), Z_, "redlamp", 16)


def aframe(M, S):
    h = 1.35
    zt = GZ + h
    top = (1.30, 4.9, APEX)
    for s in (-1, 1):
        p = (s * top[0], top[1], top[2])
        boxed(M, S, (s * (GX + .05), LF + .2, zt - .1), p, .55, .62, bev=.03)                    # mast leg
        run(M, [(s * GX, -LF - 3.2, zt), p], .20, "enamel", 12)                          # back leg
        cube(M, s * GX, -LF - 3.2, zt + .12, .70, 1.1, .30, "enamel", .04)
        foot, head = np.array((s * GX, -LF - 3.2, zt)), np.array(p)
        q = foot + (head - foot) * .47                                           # prop under the middle of the back leg
        g = (s * GX, q[1] + 1.05, zt - .02)
        run(M, [g, tuple(q)], .11, "enamel", 9)
        cube(M, g[0], g[1], zt + .06, .42, .62, .16, "enamel", .03)
        d = (head - foot) / np.linalg.norm(head - foot)
        turnpart(M, [(.20, -.24), (.255, -.22), (.255, -.14), (.235, -.13), (.235, .13), (.255, .14), (.255, .22), (.20, .24)], tuple(q), d, "enamel", 18)
        for f, z in ((13.2, zt + .10), (21.8, zt + .10)):                        # stays in three bars with pins between them
            a, b = np.array(p), np.array((s * GX, f, z))
            for k in range(3):
                q0, q1 = a + (b - a) * (k / 3 + .012), a + (b - a) * ((k + 1) / 3 - .012)
                for e in (-1, 1):
                    beam(M, tuple(q0 + (e * .075, 0, 0)), tuple(q1 + (e * .075, 0, 0)), .045, .19, "enamel", "box", bev=.006)
                if k:
                    drum(M, tuple(a + (b - a) * k / 3), X_, .14, .34, "steel", 16, .012)
            cube(M, s * GX, f, zt + .16, .34, .9, .34, "enamel", .05)
            drum(M, (s * GX, f, zt + .24), X_, .13, .50, "steel", 16, .012)
    boxed(M, S, (-top[0] - .3, top[1], APEX), (top[0] + .3, top[1], APEX), .80, .70)
    for k, z in enumerate((zt + 1.7, zt + 3.5)):
        t = (z - zt) / (APEX - zt)
        w = GX + (top[0] - GX) * t
        run(M, [(-w, LF + .2 + (top[1] - LF - .2) * t, z), (w, LF + .2 + (top[1] - LF - .2) * t, z)], .12, "enamel", 10)
    # sheaves at the top, platform, mast lamp, wind meter
    for s in (-1, 0, 1):
        turnpart(M, [(.10, -.06), (.48, -.08), (.44, -.03), (.44, .03), (.48, .08), (.10, .06)], (s * .42, top[1] + .1, APEX + .62), X_, "steel", 28)
    for s in (-1, 1):
        prism(M, [(-.36, 0), (.36, 0), (.14, .80), (-.14, .80)], MUZZLE, Z_, .06, (s * .72 - .03, top[1] + .1, APEX + .30), "enamel", .01)
    drum(M, (0, top[1] + .1, APEX + .62), X_, .09, 1.6, "steel", 14, .01)
    cube(M, 0, top[1] - .85, APEX + .02, 2.4, .9, .05, "steel", .01)
    handrail(M, [(-1.2, top[1] - .45, APEX + .04), (-1.2, top[1] - 1.28, APEX + .04), (1.2, top[1] - 1.28, APEX + .04), (1.2, top[1] - .45, APEX + .04)], 1.05, "yellow_", 1.2, .020, (.52,), None, seg=6)
    run(M, [(1.1, top[1] - 1.1, APEX), (1.1, top[1] - 1.1, APEX + 1.5)], .025, "steel", 7)
    turnpart(M, [(.09, 0), (.095, .02), (.09, .16), (.055, .23), (0, .24)], (1.1, top[1] - 1.1, APEX + 1.5), Z_, "redlamp", 16)
    # hoist ropes from the winch house over the top and down to the boom
    for s in (-1, 0, 1):
        run(M, [(s * .42, -7.4, zt + 1.9), (s * .42, top[1] - .35, APEX + .92), (s * .42, top[1] + .45, APEX + .92), (s * .42, 21.6, zt + .75)], .024, "steel", 5)
    beam(M, (-GX, 21.6, zt + .55), (GX, 21.6, zt + .55), .26, .40, "enamel", "box", bev=.02)
    for s in (-1, 1):
        cube(M, s * GX, 21.6, zt + .28, .40, .50, .56, "enamel", .03)


def winch_house(M, S):
    zt = GZ + 1.35
    f0, f1, w, h = -12.6, -7.6, 4.3, 2.5
    fm = (f0 + f1) / 2
    cube(M, 0, fm, zt + .16, w + .5, f1 - f0 + .5, .22, "enamel", .02)
    cube(M, 0, fm, zt + .27 + h / 2, w, f1 - f0, h, "white_", .03)
    for s, look in ((1, "right"), (-1, "left")):
        ribbed(M, S, s * w / 2, fm, zt + .27 + h / 2, f1 - f0 - .1, h - .1, "white_", rusted([("04", -1.2 * s, .05, 1.35)], seams=9), .25, .035, .01, look, seed=100 + s)
        for i in range(8):
            cube(M, s * (w / 2 + .06), fm + 1.55, zt + .95 + .15 * i, .07, 1.2, .012, "gun", .002, roll=38 * s)
        cube(M, s * (w / 2 + .03), fm + 1.55, zt + 1.48, .04, 1.32, 1.34, "gun", .01)
    ribbed(M, S, 0, f0, zt + .27 + h / 2, w - .1, h - .1, "white_", rusted([("PORT OF BRISAY", 0, .3, .30)], seams=9), .25, .035, .01, "back", seed=104)
    ribbed(M, S, 0, f1, zt + .27 + h / 2, w - .1, h - .1, "white_", rusted(seams=9), .25, .035, .01, "front", seed=105)
    pan(M, S, -1.2, f1 + .05, zt + 1.30, .85, 1.95, "blue", lambda d: (d.sink(d.box(0, .5 * K, .4 * K, .45 * K, 0, .03 * K), .006, .003), warn(d, 0, -.1, .16), flake(d, .3, .2, streaks=3)), .05, bev=.008, step=.6)
    prism(M, [(-w / 2 - .18, 0), (w / 2 + .18, 0), (w / 2 + .18, .06), (0, .42), (-w / 2 - .18, .06)], X_, Z_, f1 - f0 + .4, (0, f0 - .2, zt + .27 + h), "enamel", .012)
    for f in (f0 + 1.0, fm, f1 - 1.0):
        turnpart(M, [(.24, 0), (.24, .30), (.34, .34), (.34, .40), (.18, .52), (0, .54)], (1.0, f, zt + .27 + h + .18), Z_, "steel", 18)
    # counterweight under the tail
    cube(M, 0, TAIL + 1.4, GZ - .35, 3.0, 2.0, .62, "concrete", .03)
    pan(M, S, 0, TAIL + .39, GZ - .35, 2.8, .46, "yellow_", lambda d: (hazard(d, d.rim * 0 - 1, .50), flake(d, .4, .3, streaks=6)), .008, "back", bev=.002, step=.8)
    # festoon: the loops of cable that follow the trolley
    x = -GX + .62
    beam(M, (x, TAIL + .6, GZ - .10), (x, TIP - 1.0, GZ - .10), .10, .14, "steel", "I", .012)
    fs = list(np.linspace(-11.5, TF - 1.2, 15))
    for a, b in zip(fs, fs[1:]):
        for k in range(2):
            run(M, [(x + .06 * k - .03, f, z) for f, z in ((a, GZ - .20), (a + .12, GZ - .75 - .08 * k), ((a + b) / 2, GZ - 1.12 - .10 * k), (b - .12, GZ - .75 - .08 * k), (b, GZ - .20))], .022, "hose", 5, .35)
        cube(M, x, a, GZ - .20, .16, .16, .07, "yellow_", .01)


def trolley(M, S):
    b = "trolley"
    zr = GZ + 1.35 + .12
    for s in (-1, 1):
        beam(M, (s * (GX - .12), TF - 2.0, zr + .30), (s * (GX - .12), TF + 2.0, zr + .30), .30, .34, "yellow_", "box", bev=.02, bone=b)
        for k in (-1.6, 1.6):
            turnpart(M, [(.05, -.09), (.20, -.09), (.215, -.07), (.18, -.05), (.18, .05), (.215, .07), (.20, .09), (.05, .09)], (s * (GX - .12), TF + k, zr + .18), X_, "steel", 22, b)
    for k in (-1.7, -.55, .55, 1.7):
        beam(M, (-GX, TF + k, zr + .42), (GX, TF + k, zr + .42), .22, .30, "yellow_", "box", bev=.015, bone=b)
    for s in (-1, 1):
        for k in (-1, 1):
            turnpart(M, [(.08, -.05), (.34, -.07), (.31, -.025), (.31, .025), (.34, .07), (.08, .05)], (s * .86, TF + k * .95, zr + .55), MUZZLE, "steel", 24, b)
            cube(M, s * .86, TF + k * .95, zr + .50, .14, .26, .40, "yellow_", .02, bone=b)
    # driver's cab hung under the landward side, glass on three sides and in the floor
    cx, cf, cz, w, l, h = GX + .30, TF - 2.7, GZ - 1.72, 1.7, 2.1, 2.15
    for s in (-1, 1):
        beam(M, (cx + s * .55, TF - 2.0, zr + .30), (cx + s * .55, cf, zr + .30), .14, .18, "yellow_", "box", bev=.01, bone=b)
        beam(M, (GX - 1.2 if s < 0 else GX + 1.02, cf, zr + .36), (GX - 1.2 if s < 0 else GX + 1.02, cf, cz + h / 2 + .05), .12, .16, "yellow_", "box", bev=.01, bone=b)
    beam(M, (GX - 1.25, cf, cz + h / 2 + .10), (GX + 1.08, cf, cz + h / 2 + .10), .16, .20, "yellow_", "box", bev=.012, bone=b)
    P = [(-l / 2, -h / 2), (l / 2 - .55, -h / 2), (l / 2, -h / 2 + .60), (l / 2, h / 2 - .10), (l / 2 - .10, h / 2), (-l / 2, h / 2)]           # outline from the side
    for s in (-1, 1):
        x = cx + s * w / 2
        for (a, c), (a2, c2) in zip(P, P[1:] + P[:1]):
            beam(M, (x, cf + a, cz + c), (x, cf + a2, cz + c2), .08, .08, "white_", "box", bev=.012, bone=b)
        prism(M, [(cf - l / 2, -h / 2), (cf + .10, -h / 2), (cf + .10, .05), (cf - l / 2, .05)], MUZZLE, Z_, .05, (x - .025, 0, cz), "white_", .01, 1, b)
        prism(M, [(cf - l / 2, .0), (cf - .45, .0), (cf - .45, h / 2), (cf - l / 2, h / 2)], MUZZLE, Z_, .05, (x - .025, 0, cz), "white_", .01, 1, b)
        g = [(x, cf - .42, cz + .08), (x, cf + l / 2 - .04, cz + .08), (x, cf + l / 2 - .04, cz + h / 2 - .06), (x, cf - .42, cz + h / 2 - .06)]
        pane(S, g if s < 0 else [g[1], g[0], g[3], g[2]], b)
        g = [(x, cf + .13, cz - h / 2 + .05), (x, cf + l / 2 - .55, cz - h / 2 + .05), (x, cf + l / 2 - .06, cz + .02), (x, cf + .13, cz + .02)]
        pane(S, g if s < 0 else [g[1], g[0], g[3], g[2]], b)
        beam(M, (x, cf + .10, cz - h / 2), (x, cf + .10, cz + .05), .06, .06, "white_", "box", bev=.01, bone=b)
        beam(M, (x, cf - .45, cz + .05), (x, cf + l / 2, cz + .05), .06, .06, "white_", "box", bev=.01, bone=b)
    for a, c in P:
        beam(M, (cx - w / 2, cf + a, cz + c), (cx + w / 2, cf + a, cz + c), .08, .08, "white_", "box", bev=.012, bone=b)
    cube(M, cx, cf - l / 2, cz, w - .06, .05, h - .06, "white_", .01, bone=b)
    cube(M, cx, cf - .05, cz + h / 2 + .01, w + .10, l + .10, .06, "white_", .02, bone=b)
    cube(M, cx, cf - .50, cz - h / 2, w - .06, l - 1.05, .05, "gun", .01, bone=b)
    pane(S, [(cx - w / 2 + .04, cf + l / 2 + .0, cz - h / 2 + .64), (cx + w / 2 - .04, cf + l / 2, cz - h / 2 + .64), (cx + w / 2 - .04, cf + l / 2, cz + h / 2 - .14), (cx - w / 2 + .04, cf + l / 2, cz + h / 2 - .14)], b)
    pane(S, [(cx - w / 2 + .04, cf + l / 2 - .53, cz - h / 2 + .02), (cx + w / 2 - .04, cf + l / 2 - .53, cz - h / 2 + .02), (cx + w / 2 - .04, cf + l / 2 - .02, cz - h / 2 + .58), (cx - w / 2 + .04, cf + l / 2 - .02, cz - h / 2 + .58)], b)
    cube(M, cx, cf - .35, cz - .62, .52, .50, .14, "black_", .05, 2, bone=b)          # chair with its two consoles
    cube(M, cx, cf - .62, cz - .22, .50, .13, .78, "black_", .05, 2, pitch=8, bone=b)
    drum(M, (cx, cf - .35, cz - .85), Z_, .07, .40, "steel", 12, .01, b)
    for s in (-1, 1):
        cube(M, cx + s * .42, cf - .22, cz - .42, .20, .52, .12, "gun", .02, bone=b)
        run(M, [(cx + s * .42, cf - .10, cz - .36), (cx + s * .42, cf - .06, cz - .22)], .014, "black_", 6, 0, b)
    pan(M, S, cx, cf - l / 2 - .03, cz + .3, 1.3, .5, "white_", rusted([("CAB 04", 0, 0, .26)], seams=9), .008, "back", bev=.002, step=.8, bone=b)
    # platform round the cab
    cube(M, cx + 1.25, cf - .25, cz - h / 2, .70, 1.6, .05, "steel", .01, bone=b)
    handrail(M, [(cx + .92, cf - 1.02, cz - h / 2 + .02), (cx + 1.58, cf - 1.02, cz - h / 2 + .02), (cx + 1.58, cf + .52, cz - h / 2 + .02), (cx + .92, cf + .52, cz - h / 2 + .02)], 1.05, "yellow_", 1.0, .018, (.52,), None, b, 6)


def spreader(M, S):
    b = "spreader"
    z = SZ
    zr = GZ + 1.35 + .60
    for s in (-1, 1):
        for k in (-1, 1):
            for e in (-1, 1):
                run(M, [(s * .86 + e * .30, TF + k * .95, zr), (s * .86 + e * .20, TF + k * .52, z + 1.25)], .020, "steel", 5, 0, b)
            turnpart(M, [(.06, -.05), (.30, -.07), (.27, -.025), (.27, .025), (.30, .07), (.06, .05)], (s * .86, TF + k * .52, z + 1.14), MUZZLE, "steel", 22, b)
            for e in (-1, 1):
                prism(M, [(-.24, .52), (.24, .52), (.14, 1.32), (-.14, 1.32)], X_, Z_, .035, (s * .86, TF + k * .52 + e * .11 - .0175, z), "yellow_", .006, 1, b)
    # head block, then the spreader with its telescopic arms (12.2 m pattern across the rails)
    cube(M, 0, TF, z + .42, 2.9, 1.5, .34, "yellow_", .04, 2, bone=b)
    pan(M, S, 0, TF + .752, z + .42, 2.6, .26, "yellow_", lambda d: (d.text("40 T", 0, 0, .19 * K, 0, "decal", .19), flake(d, .4, .3, streaks=5)), .006, bev=.002, step=.8, bone=b)
    for s in (-1, 1):
        for k in (-1, 1):
            drum(M, (s * 1.2, TF + k * .55, z + .18), Z_, .07, .22, "steel", 14, .01, b)
    cube(M, 0, TF, z, 4.6, 1.15, .34, "yellow_", .03, bone=b)
    for k in (-1, 1):
        beam(M, (-5.7, TF + k * .32, z), (5.7, TF + k * .32, z), .24, .30, "yellow_", "box", bev=.015, bone=b)
        pan(M, S, 0, TF + k * .580, z, 4.2, .26, "yellow_", lambda d: (hazard(d, np.abs(d.x) * 0 - 1, .46), flake(d, .5, .3, streaks=6)), .006, "front" if k > 0 else "back", bev=.002, step=.8, bone=b)
    for s in (-1, 1):
        cube(M, s * 5.85, TF, z, .34, 2.44, .34, "yellow_", .025, bone=b)
        pan(M, S, s * 6.022, TF, z, 2.3, .28, "yellow_", lambda d: (hazard(d, d.rim * 0 - 1, .46), flake(d, .5, .3, streaks=6)), .006, "right" if s > 0 else "left", bev=.002, step=.8, bone=b)
        for k in (-1, 1):
            cube(M, s * 5.85, TF + k * 1.13, z - .21, .24, .20, .12, "steel", .01, bone=b)
            turnpart(M, [(.040, 0), (.040, -.05), (.058, -.07), (.050, -.13), (.018, -.17), (0, -.172)], (s * 5.85, TF + k * 1.13, z - .26), Z_, "steel", 14, b)
            prism(M, [(-.13, .10), (.13, .10), (.13, -.45), (.05, -.86), (-.05, -.86), (-.13, -.45)], X_, Z_, .035, (s * 5.85, TF + k * 1.245 - .0175, z), "steel", .006, 1, b)
            prism(M, [(-.13, .10), (.13, .10), (.13, -.45), (.05, -.86), (-.05, -.86), (-.13, -.45)], MUZZLE, Z_, .035, (s * 6.045 - .0175, TF + k * 1.0, z), "steel", .006, 1, b)
        run(M, [(s * .6, TF, z + .17), (s * 2.0, TF, z + .20), (s * 5.6, TF, z + .20)], .022, "hose", 6, .05, b)
        cube(M, s * 1.7, TF, z + .27, .5, .44, .22, "blue", .03, 2, bone=b)
    run(M, [(.25, TF - .3, zr - .2), (.45, TF - .35, 14), (.35, TF - .3, 11), (.30, TF - .1, z + .62)], .034, "hose", 7, 1.2, b)
    # a torn wire hanging from the boom tip, swinging in the wind
    run(M, [(-.9, 23.4, GZ + 1.2), (-.92, 23.5, 14.0), (-1.05, 23.7, 10.4), (-.95, 23.6, 9.2)], .020, "rusty", 5, 1.0)


def build_harbour_crane():
    paints = {"yellow_": ((.58, .36, .030), (.46, .27, .022)), "white_": ((.52, .53, .51), (.41, .42, .40)), "black_": ((.030, .030, .032), (.020, .020, .022)), "red_": ((.44, .035, .026), (.34, .026, .020))}
    bones = [(RT, None, (0, 0, 0), (0, 0, 4)), ("trolley", RT, (0, TF, GZ + 1.6), (0, TF, GZ + 3.4)), ("spreader", "trolley", (0, TF, SZ + 1.4), (0, TF, SZ - .4))]
    return build_place("Harbour Crane", 15.0, {"crane_legs": lambda M, S: (bogies(M, S), portal(M, S)), "crane_top": lambda M, S: (girder(M, S), aframe(M, S), winch_house(M, S)), "crane_trolley": lambda M, S: (trolley(M, S), spreader(M, S))}, bones, glass=((.05, .10, .12), .30), res=1250, use=("concrete", "rusty"), paints=paints,
                       lamps_={"redlamp": (1.0, .08, .03)}, paint=((.085, .185, .235), (.062, .140, .180)), aged=(.16, .27, .31), second=((.150, .165, .170), (.112, .125, .130)), accent=((.620, .400, .035), (.500, .310, .028)), mark=(.62, .63, .60),
                       wear=.016, grime=.95, streak=(.70, (.21, .100, .045)), dusty=.15)


if __name__ == "__main__":
    finish(build_harbour_crane(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
