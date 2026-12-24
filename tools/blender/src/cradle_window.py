# ============================================================================
#  CRADLE WINDOW  (id: cradle_window)   observation window block, 4 m by 4 m
#  Big thick panes in a heavy bolted frame, a handrail in front, small warning
#  signs; the outside is finished too. Bone: root
# ============================================================================
ID = "cradle_window"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
Z0, Z1, WX, CC = .92, 3.36, 1.70, .42                                         # the opening: bottom, top, half width, cut corners
MUL = (-.60, .60)


def outline(g=0.0):
    """The opening's eight corners, grown by g; anticlockwise from bottom left."""
    c = CC + g * .41
    x, a, b = WX + g, Z0 - g, Z1 + g
    return [(-x + c, a), (x - c, a), (x, a + c), (x, b - c), (x - c, b), (-x + c, b), (-x, b - c), (-x, a + c)]


def ring(M, g0, g1, f0, f1, mat, bev=.010, seg=1):
    """Eight mitred beams round the opening, from outline g0 to g1, between depths f0 and f1."""
    A, B = outline(g0), outline(g1)
    for i in range(8):
        j = (i + 1) % 8
        a, b, c, d = A[i], A[j], B[j], B[i]
        P = [a, d, c, b] if g1 > g0 else [a, b, c, d]
        frame_piece(M, P, f0, f1, mat, bev, seg)


def frame_piece(M, P, f0, f1, mat, bev, seg):
    bm = bmesh.new()
    lo, hi = [bm.verts.new(g3(x, f0, z)) for x, z in P], [bm.verts.new(g3(x, f1, z)) for x, z in P]
    n = len(P)
    bm.faces.new(lo)
    bm.faces.new(hi[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], hi[i], hi[j], lo[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _cut_edges(M, bm, mat, RT, bev * K, seg, False, 24)


def wall(M, S):
    # carcass round the opening
    for x0, x1, z0, z1 in ((-2, 2, 0, Z0 - .16), (-2, 2, Z1 + .16, 4), (-2, -WX - .16, Z0 - .16, Z1 + .16), (WX + .16, 2, Z0 - .16, Z1 + .16)):
        cube(M, (x0 + x1) / 2, 0, (z0 + z1) / 2, x1 - x0, .20, z1 - z0, "dark", .006)
    O = outline(.10)
    for a, b, c in ((0, 7, (-WX - .17, Z0 - .17)), (1, 2, (WX + .17, Z0 - .17)), (3, 4, (WX + .17, Z1 + .17)), (5, 6, (-WX - .17, Z1 + .17))):
        frame_piece(M, [O[a], O[b], c], -.10, .10, "dark", .004, 1)
    # window frame: three steps, inside and out
    ring(M, -.02, .15, -.15, .15, "enamel", .016, 2)
    ring(M, .10, .24, -.11, .185, "blue", .014, 2)
    ring(M, -.075, .02, -.075, .075, "steel", .008)
    for g_, f, n, r in ((.170, .185, 3, .020), (.065, .150, 4, .015)):
        P = outline(g_)
        for i in range(8):
            a, b = P[i], P[(i + 1) % 8]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            m = max(2, round(L / .22))
            for k in range(m):
                q = (k + .5) / m
                x, z = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q
                bolts_on(M, [(x, f - .002, z)], MUZZLE, r, r * .8)
                if g_ < .1:
                    bolts_on(M, [(x, -.148, z)], BACK, r, r * .8)
    for x in MUL:                                                             # mullions, thicker in the middle of their depth
        prism(M, [(-.045, -.13), (.045, -.13), (.080, -.05), (.080, .05), (.045, .13), (-.045, .13), (-.080, .05), (-.080, -.05)], X_, BACK, Z1 - Z0 + .06, (x, 0, Z0 - .03), "enamel", .010, 2)
        for s in (1, -1):
            bolts_on(M, line_of((x, s * .129, Z0 + .10), (x, s * .129, Z1 - .10), 8), MUZZLE * s, .014, .011)
            for z in (Z0 + .02, Z1 - .02):
                cube(M, x, s * .135, z, .24, .035, .16, "steel", .010)
    # plates below and above, both sides
    A = lambda *w, **k: skin(.55, words=w, **k)
    for s, look in ((1, "front"), (-1, "back")):
        pan(M, S, -.95, s * .10, .36, 2.06, .68, "enamel", A(("VIEW C-04", -.55, .45, .085, 0, "decal"), extra=lambda d: patch(d, .55, -.06, .50, .34, 3, .15)), .085, look, bev=.014, step=.6, cut=(.0, 0, .10, 0))
        pan(M, S, 1.03, s * .10, .36, 1.88, .68, "blue", A(extra=lambda d: d.vents(.25 * K, 0, .6 * K, .30 * K, 6)), .070, look, bev=.014, step=.6)
        pan(M, S, 0, s * .10, 3.80, 3.96, .36, "enamel", A(("PANE RATED 9 ATM", .62, 0, .060, 0, "decal")), .085, look, bev=.014, step=.8)
        for x, z, w, h in ((-1.86, 3.40, .26, .40), (1.86, 3.40, .26, .40), (-1.86, .92, .26, .40), (1.86, .92, .26, .40)):
            pan(M, S, x, s * .10, z, w, h, "blue", A(rivets=1, hatch=0, vent=0, notes=0), .060, look, bev=.010, step=.5)
    cube(M, 0, .16, .055, 4.0, .13, .11, "steel", .016)


def details(M, S):
    # handrail with padded grip
    for x in (-1.72, -.60, .60, 1.72):
        prism(M, [(.10, .66), (.17, .66), (.46, .98), (.46, 1.05), (.385, 1.05), (.10, .80)], MUZZLE, Z_, .045, (x + .0225, 0, 0), "steel", .008)
        cube(M, x, .185, .74, .13, .03, .22, "steel", .008)
        bolts_on(M, [(x + a, .200, .74 + b) for a in (-.043, .043) for b in (-.075, .075)], MUZZLE, .012, .010)
    run(M, [(-1.95, .42, 1.06), (1.95, .42, 1.06)], .030, "yellow_", 16)
    for x0, x1 in ((-1.55, -.75), (-.45, .45), (.75, 1.55)):
        turnpart(M, [(.031, 0), (.040, .012), (.040, (x1 - x0) - .012), (.031, x1 - x0)], (x0, .42, 1.06), X_, "hose", 16)
    # signs
    pan(M, S, -.90, .185, .555, .34, .20, "yellow_", lambda d: (warn(d, -.095, .0, .065, "decal"), sign(d, [("DO NOT", .055, .035, .036), ("LEAN", .055, -.030, .036)], "rubber", "rubber")), .006, bev=.0015, tilt=0)
    pan(M, S, 1.72, .160, 3.40, .20, .20, "yellow_", lambda d: (warn(d, 0, .012, .075, "decal"), d.paint("rubber", np.abs(d.rim - .012 * K) - .003 * K)), .006, bev=.0015)
    pan(M, S, .0, .185, 3.80, .74, .14, "blue", lambda d: (d.text("EARTH SIDE", 0, 0, .062 * K, 0, "decal"), d.bolts(.018 * K, .007 * K)), .010, bev=.002)
    # shutter boxes on top: a roller blind with its crank, sensors, a warm lamp
    turnpart(M, [(0, 0), (.060, 0), (.060, 3.10), (0, 3.10)], (-1.55, .215, 3.500), X_, "steel", 18)
    for x in (-1.60, 1.60):
        cube(M, x, .205, 3.500, .10, .17, .20, "enamel", .020, 2)
    run(M, [(1.66, .215, 3.50), (1.74, .215, 3.50), (1.74, .215, 3.38)], .009, "steel", 8, .02)
    for x in (-.60, .60):
        cube(M, x, .215, 3.36, .46, .055, .040, "strip", .012, 2)
        for s in (-1, 1):
            cube(M, x + s * .25, .215, 3.365, .05, .075, .065, "steel", .008)
    # window controls at the left, conduit
    cube(M, -1.84, .205, 2.10, .17, .09, .40, "enamel", .014, 2)
    pan(M, S, -1.84, .250, 2.20, .115, .12, "screen", lambda d: readout(d, "", 4, False, frame=.008), .004, bev=.001)
    for i, m in enumerate(("green", "red_", "yellow_")):
        turnpart(M, [(.017, 0), (.017, .012), (.012, .016), (0, .017)], (-1.84, .250, 2.095 - .050 * i), MUZZLE, m, 14)
    run(M, [(-1.84, .20, 2.30), (-1.84, .20, 3.18)], .013, "hose", 8)
    run(M, [(-1.84, .20, 1.90), (-1.84, .20, 1.12)], .013, "hose", 8)
    run(M, [(-2.0, .225, .155), (2.0, .225, .155)], .026, "steel", 12)
    for x in (-1.5, -.5, .5, 1.5):
        cube(M, x, .205, .155, .040, .10, .075, "steel", .006)
    # thick panes: an inner and an outer sheet, clipped corners at the ends
    c = CC + .05
    for f in (.030, -.030):
        a, b = Z0 - .04, Z1 + .04
        pane(S, [(MUL[0], f, a), (MUL[1], f, a), (MUL[1], f, b), (MUL[0], f, b)])
        for s in (-1, 1):
            m = MUL[0] if s < 0 else MUL[1]
            e = s * (WX + .04 - c)
            g = s * (WX + .04)
            for A in ([(m, a), (e, a), (e, b), (m, b)], [(e, a), (g, a + c), (g, b - c), (e, b)]):
                P = [(x, f, z) for x, z in (A if s > 0 else [A[1], A[0], A[3], A[2]])]
                pane(S, P)


def build_cradle_window():
    return build_place("Cradle Window", 2.05, {"window_wall": wall, "window_details": details}, res=1100, use=("screen",), paints=CRADLE_PAINT, lamps_={"strip": (1.0, .60, .22)},
                       glass=((.16, .24, .26), .14), screen=((1.0, .56, .17), (1.0, .10, .03)), **CRADLE)


if __name__ == "__main__":
    finish(build_cradle_window(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
