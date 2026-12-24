# ============================================================================
#  CRADLE DOORWAY  (id: cradle_door)   4 m wide block with a sliding blast door
#  Two heavy halves with interlocking teeth, armoured frame, warning stripes,
#  a lit control panel beside it and an amber lamp above; finished on both sides.
#  Bones: root, door_l, door_r (halves slide apart 0.95 m)
# ============================================================================
ID = "cradle_door"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
DW, DH = 1.02, 2.72                                                           # half width and height of the opening


def surround(M, S):
    # carcass: two hollow side walls the doors slide into, a header, a sill
    for s in (1, -1):
        for f in (.13, -.13):
            cube(M, s * (2 + DW) / 2, f, 2.0, 2 - DW, .06, 4.0, "dark", .008)
        cube(M, s * 1.97, 0, 2.0, .06, .32, 4.0, "dark", .008)
    cube(M, 0, 0, (4 + DH) / 2 + .06, 2 * DW, .32, 4 - DH - .12, "dark", .008)
    cube(M, 0, 0, .035, 2 * DW + .3, .56, .07, "steel", .012)
    for f in (-.21, .21):
        pan(M, S, 0, f, .068, 2 * DW, .13, "yellow_", lambda d: d.stripes(np.full_like(d.x, -1), .22 * K, "rubber", 45), .006, "up", bev=.002, step=1.2)
    beam(M, (-DW, 0, .078), (DW, 0, .078), .05, .012, "dark", "box")
    for s in (1, -1):                                                         # s = 1: the front, -1: the back
        look = "front" if s > 0 else "back"
        f0 = s * .16
        for q in (1, -1):
            # armoured jamb: a deep bevelled post with a striped inner edge
            jamb(M, q, s, f0)
            pan(M, S, q * (DW + .165), f0 + s * .155, 1.42, .17, 2.40, "yellow_", lambda d: (d.stripes(np.full_like(d.x, -1), .24 * K, "rubber", 45), flake(d, .22, .12, "trim", streaks=0), d.scuffs(6, (.05 * K, .2 * K))), .008, look, bev=.003, step=.8, cut=.03)
            for z in (.20, 2.72):
                cube(M, q * (DW + .165), f0 + s * .165, z, .24, .05, .20, "steel", .012, 2)
                bolts_on(M, [(q * (DW + .165) + a, f0 + s * .190, z + b) for a in (-.075, .075) for b in (-.055, .055)], MUZZLE * s, .018, .014)
            # wall fields either side
            A = lambda *w, **k: skin(.55, words=w, **k)
            x = q * (DW + .34 + 2.0) / 2
            w = 2 - DW - .34
            pan(M, S, x, f0, 2.62, w - .02, 1.30, "enamel" if q * s > 0 else "blue", A(("B-07", 0, .55, .15, 0, "decal")) if q > 0 else A(extra=lambda d: patch(d, .02, .12, .40, .44, 3, .1)), .062, look, bev=.012, step=.6)
            pan(M, S, x, f0, 3.64, w - .02, .70, "blue" if q * s > 0 else "enamel", A(rivets=.9, hatch=.4), .055, look, bev=.012, step=.6)
            pan(M, S, x, f0, .33, w - .02, .60, "blue", A(vent=0, hatch=0, extra=lambda d: (hazard(d, np.abs(d.y - .24 * K) - .032 * K, .13), d.scuffs(4, (.1 * K, .3 * K)))), .085, look, bev=.014, step=.6)
            if not (q > 0 and s > 0):
                pan(M, S, x, f0, 1.30, w - .02, 1.26, "enamel", A(rivets=.8, extra=(lambda d: d.vents(0, -.36 * K, .36 * K, .28 * K, 6)) if q > 0 else None), .050, look, bev=.012, step=.6)
        # header: heavy lintel, sign, lamp
        prism(M, [(0, 0), (0, .46), (.10, .46), (.19, .36), (.19, .06), (.13, 0)][::1 if s > 0 else -1], MUZZLE * s, Z_, 2 * DW + .74, (s * (DW + .37), f0, DH + .02), "enamel", .014, 2)
        pan(M, S, 0, f0 + s * .188, DH + .23, 1.62, .20, "blue", lambda d: (d.text("LOCK B-07  CREW DECK", 0, 0, .075 * K, 0, "decal"), d.bolts(.025 * K, .009 * K)), .010, look, bev=.003, step=.8)
        pan(M, S, 0, f0, 3.62, 2 * DW + .66, .72, "enamel", skin(.6, words=[("PRESSURE DOOR", -.45, .1, .080, 0, "decal")], extra=lambda d: patch(d, .72, -.02, .52, .36, -2, .9)), .070, look, bev=.012, step=.7, cut=(0, 0, .1, .1))
        for x in (-1.0, 1.0):
            cube(M, x, f0 + s * .175, DH + .23, .16, .06, .34, "steel", .014, 2)
            bolts_on(M, [(x, f0 + s * .205, DH + .23 + b) for b in (-.10, .10)], MUZZLE * s, .020, .016)
        drum(M, (0, f0 + s * .10, DH + .47), Z_, .10, .035, "dark", 18, .008)
        turnpart(M, [(.078, 0), (.086, .06), (.080, .13), (.052, .165), (0, .175)], (0, f0 + s * .10, DH + .505), Z_, "amber", 18, wear=False)
        for a in range(6):
            b = a * math.pi / 3
            run(M, [(.098 * math.cos(b), f0 + s * .10 + .098 * math.sin(b), DH + .49), (.098 * math.cos(b), f0 + s * .10 + .098 * math.sin(b), DH + .64), (0, f0 + s * .10, DH + .70)], .0065, "steel", 6, .06)
        # pipes over the top
        for z, r, m in ((3.90, .040, "yellow_"), (3.80, .026, "steel")):
            run(M, [(-2.0, f0 + s * .13, z), (2.0, f0 + s * .13, z)], r, m, 10)
        for x in (-1.6, -.6, .6, 1.6):
            cube(M, x, f0 + s * .10, 3.85, .05, .10, .20, "steel", .008)
    for q in (1, -1):                                                         # hydraulic rams showing in the header slot
        turnpart(M, [(.045, 0), (.045, .62), (.05, .63), (.05, .68), (.022, .685), (.022, 1.05)], (q * 1.75, .0, DH + .02), -X_ * q, "steel", 14)


def jamb(M, q, s, f0):
    a = [(DW - .02, 0), (DW + .34, 0), (DW + .34, .06), (DW + .26, .155), (DW + .06, .155), (DW - .02, .085)]
    P = [(b, x * q) for x, b in a]                                            # (toward the viewer, across)
    up = np.cross(MUZZLE * s, X_)[2] > 0
    prism(M, P, MUZZLE * s, X_, DH + .02, (0, f0, 0 if up else DH + .02), "enamel", .014, 2)


def control(M, S):
    """Panel beside the door: screen, keypad, big palm button."""
    x, f, z = 1.68, .21, 1.30
    pan(M, S, x, .16, 1.30, .60, 1.26, "enamel", skin(.4, hatch=0, vent=0, notes=0), .050, bev=.012, step=.5)
    cube(M, x, f + .055, z + .06, .34, .11, .62, "dark", .022, 2)
    for a in (-1, 1):
        cube(M, x + a * .185, f + .05, z + .06, .03, .13, .66, "steel", .008)
    pan(M, S, x, f + .108, z + .205, .285, .215, "screen", lambda d: (readout(d, "LOCK B-07", 4, False, frame=.012, seed=4), d.paint("accent", d.box(.055 * K, -.035 * K, .095 * K, .060 * K, 0, .006 * K)), d.text("SEALED", .055 * K, -.035 * K, .017 * K, 0, "cut")), .008, bev=.002, step=.2, tilt=0)
    for i in range(3):
        for j in range(4):
            cube(M, x - .085 + .060 * i, f + .116, z + .040 - .052 * j, .046, .016, .038, "keys", .004)
    for j, m in enumerate(("green", "red")):
        turnpart(M, [(.017, 0), (.017, .010), (.012, .014), (0, .015)], (x + .115, f + .110, z + .030 - .060 * j), MUZZLE, m, 14, wear=False)
    turnpart(M, [(.034, 0), (.034, .018), (.028, .022)], (x + .112, f + .108, z - .125), MUZZLE, "yellow_", 18)
    turnpart(M, [(.026, 0), (.026, .034), (.020, .040), (0, .041)], (x + .112, f + .108, z - .125), MUZZLE, "red_", 18)
    run(M, [(x - .09, f + .03, z - .24), (x - .09, f + .05, z - .42), (x - .05, f + .02, z - .60)], .014, "hose", 8, .08)
    run(M, [(x + .19, f + .03, z + .36), (x + .19, f + .03, z + .62)], .014, "hose", 8)
    pan(M, S, x, f + .003, z + .52, .30, .10, "yellow_", lambda d: sign(d, [("KEEP CLEAR", 0, .014, .024), ("DOORS CLOSE FAST", 0, -.024, .013)], "rubber", "rubber"), .005, bev=.002)
    # the back gets a plain hand crank
    pan(M, S, x, -.21, 1.35, .40, .40, "yellow_", lambda d: (sign(d, [("MANUAL", 0, .13, .045), ("RELEASE", 0, -.14, .045)], "rubber", "rubber"), d.bolts(.03 * K, .010 * K)), .012, "back", bev=.004)
    drum(M, (x, -.225, 1.35), BACK, .060, .040, "steel", 16, .006)
    run(M, [(x, -.26, 1.35), (x, -.30, 1.35), (x + .12, -.30, 1.42), (x + .12, -.39, 1.42)], .012, "red_", 8, .02)


def halves(M, S):
    n = 5
    for q, bone in ((-1, "door_l"), (1, "door_r")):
        # outline with square teeth that mesh with the other half
        zs = np.linspace(.085, DH + .015, 2 * n + 1)
        edge = []
        for i in range(2 * n):
            x = (.085 if i % 2 == 0 else -.085) + q * .004                    # the seam both halves share
            edge += [(x, zs[i]), (x, zs[i + 1])]
        out = [(q * (DW + .30), zs[0]), *edge, (q * (DW + .30), zs[-1])]
        pts = [(a, b) for a, b in out]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
        prism(M, pts if area > 0 else pts[::-1], X_, Z_, .13, (0, -.065, 0), "enamel", .008, 1, bone)
        for s in (1, -1):
            look = "front" if s > 0 else "back"
            f = s * .065
            # raised armour fields
            for z, h in ((.62, .92), (2.17, 1.02)):
                pan(M, S, q * .60, f, z, .76, h, "enamel", skin(.42, hatch=.1, vent=0, notes=0, wear=1.3, words=[("B" if q < 0 else "07", 0, .1, .42, 0, "decal")] if z > 2 else ()), .034, look, bev=.012, step=.6, cut=.08, bone=bone)
            # striped belt across the middle with the lock
            pan(M, S, q * .60, f, 1.37, .80, .40, "yellow_", lambda d: (d.stripes(np.full_like(d.x, -1), .26 * K, "rubber", 45), flake(d, .26, .16, "trim", streaks=0), d.scuffs(6, (.08 * K, .3 * K))), .024, look, bev=.006, step=.8, bone=bone)
            for z in (.115, 1.14, 1.60, 2.70):                                # clamped cross ribs
                cube(M, q * .60, f + s * .030, z, .84, .05, .045, "steel", .010, bone=bone)
            for a in (.26, .94):
                bolts_on(M, [(q * a, f + s * .034, z) for z in (.22, 1.02, 1.72, 2.62)], MUZZLE * s, .018, .014, bone=bone)
            for z in (.62, 2.17):
                bolts_on(M, [(q * (.60 + a), f + s * .034, z + b) for a in (-.33, .33) for b in (-.30, .30)], MUZZLE * s, .012, .010, bone=bone)
        cube(M, q * .235, 0, 1.37, .20, .24, .30, "steel", .024, 2, bone=bone)      # half of the lock block
        for s in (1, -1):
            turnpart(M, [(.055, 0), (.055, .020), (.040, .026), (.040, .012), (0, .012)], (q * .235, s * .12, 1.37), MUZZLE * s, "dark", 18, bone)
            turnpart(M, [(.034, 0), (.030, .012), (0, .016)], (q * .235, s * .130, 1.37), MUZZLE * s, "amber", 14, bone, wear=False)
        for z in (.45, 2.3):                                                  # hazard lamps' little brothers: edge sensors
            cube(M, q * .13, .071, z, .03, .014, .12, "dark", .004, bone=bone)


DOOR_BONES = [(RT, None, (0, 0, 0), (0, 0, .5)), ("door_l", RT, (-.6, 0, 1.3), (-.6, 0, 1.8)), ("door_r", RT, (.6, 0, 1.3), (.6, 0, 1.8))]


def build_cradle_door():
    return build_place("Cradle Door", 2.05, {"door_frame": lambda M, S: (surround(M, S), control(M, S)), "door_halves": halves}, DOOR_BONES, res=1050, use=("screen",),
                       paints={**CRADLE_PAINT, "keys": ((.30, .30, .29), (.22, .22, .215))}, lamps_={"amber": (1.0, .46, .06)}, screen=((1.0, .56, .17), (1.0, .10, .03)), **CRADLE)


if __name__ == "__main__":
    finish(build_cradle_door(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
