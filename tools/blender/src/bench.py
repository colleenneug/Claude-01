# ============================================================================
#  BENCH WITH A JACKET  (id: bench)   station seat, 2 m long
#  Bolted steel frame, patched pads, and a crew jacket somebody threw over the
#  backrest (folded by real cloth physics). Bone: root
# ============================================================================
ID = "bench"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SEAT, BACK_Z, BF, LEAN = .46, .93, -.235, 12                                    # seat height, top of the back, back's distance, its lean


def frame(M, S):
    for x in (-.82, 0, .82):                                                  # three cast stands
        prism(M, [(-.27, 0), (.25, 0), (.25, .035), (.20, .055), (.13, .30), (.20, .385), (.24, .395), (.24, .42), (-.22, .42), (-.25, .40), (-.315, .86), (-.355, .855), (-.30, .40), (-.13, .30), (-.20, .055), (-.27, .035)], MUZZLE, Z_, .050, (x + .025, 0, 0), "enamel", .008, 2)
        for f in (-.21, .20):
            bolts_on(M, [(x + a, f, .036) for a in (-.0,)], Z_, .017, .016)
        for q in (-1, 1):
            drum(M, (x + q * .026, .01, .34), X_ * q, .030, .008, "steel", 14, .002)
        cube(M, x, -.01, .022, .15, .54, .020, "steel", .004)
    for f, z in ((.20, .405), (-.18, .405)):
        beam(M, (-.98, f, z), (.98, f, z), .05, .035, "steel", "C", .005)
    beam(M, (-.98, -.302, .80), (.98, -.302, .80), .030, .06, "steel", "box", bev=.004, up=Z_)
    beam(M, (-.98, -.268, .56), (.98, -.268, .56), .030, .06, "steel", "box", bev=.004, up=Z_)
    for s in (-1, 1):                                                         # arm rests
        run(M, [(s * .95, .19, .42), (s * .97, .20, .64), (s * .97, -.27, .655)], .017, "steel", 10, .07)
        cube(M, s * .97, -.02, .668, .055, .36, .026, "third", .010, 2)
    pan(M, S, 0, .232, .402, 1.90, .052, "yellow_", lambda d: (d.stripes(np.full_like(d.x, -1), .16 * K, "rubber", 45), flake(d, .34, .10, "trim", streaks=0)), .003, bev=.001, step=1)
    pan(M, S, 0, -.322, .80, .52, .055, "blue", lambda d: d.text("DECK 04 REST", 0, 0, .028 * K, 0, "decal"), .003, "back", bev=.001)


def pads(M, S):
    def art(patched, name=None):
        def f(d):
            d.m["tone"] = np.full_like(d.x, d.rng.uniform(.3, .7))
            for x in (-.31, 0, .31):                                          # quilting: pulled seams
                d.h -= (.0045 * np.exp(-((d.x - x * K) / (.010 * K)) ** 2)).astype(np.float32)
                d.stitch(np.abs(d.x - x * K), d.y, .010 * K)
            d.rim_stitch(.022 * K, pitch=.010 * K)
            for _ in range(7):                                                # creases where people sat
                p = [(d.rng.uniform(-.45, .45) * d.w, d.rng.uniform(-.4, .4) * d.t)]
                a = d.rng.uniform(0, 6.28)
                p.append((p[0][0] + math.cos(a) * .10 * K, p[0][1] + math.sin(a) * .06 * K))
                d.h -= (.0012 * np.exp(-(d.path(p) / (.004 * K)) ** 2)).astype(np.float32)
            if patched:
                for x, y, w, h, r in patched:
                    q = d.box(x * K, y * K, w * K, h * K, r)
                    d.raise_(q, .0008, .001)
                    d.paint("accent", q, .9)
                    d.stitch(np.abs(q + .006 * K), d.arc * 0 + d.x + d.y, .011 * K)
            if name:
                d.text(name, .60 * K, -.12 * K, .045 * K, 0, "decal")
            d.scuffs(5, (.05 * K, .16 * K))
        return f
    puff = lambda a, b: .020 * K * max(0, 1 - (2 * a - 1) ** 6) * max(0, 1 - abs(2 * (b * 3 % 1) - 1) ** 6)
    P = dict(bev=.030 * K, step=.055 * K, lip=.02 * K, h=puff)
    s = Flat((g3(0, .015, SEAT - .045), X_, BACK, Z_))
    plate(M, s, (-.225 * K, .225 * K), (-.94 * K, .94 * K), 0, .062 * K, "pad", RT, art=art([(-.55, .04, .16, .12, 8)]), seed=2, **P)
    cube(M, 0, .015, SEAT - .040, 1.86, .43, .02, "dark", .004)
    a = rad(LEAN)
    u, n = Z_ * math.cos(a) - MUZZLE * math.sin(a), MUZZLE * math.cos(a) + Z_ * math.sin(a)
    s = Flat((g3(0, BF - .015, .715), X_, u, n))
    plate(M, s, (-.195 * K, .195 * K), (-.94 * K, .94 * K), 0, .052 * K, "pad", RT, art=art([(.62, .06, .13, .10, -6), (.20, -.08, .10, .10, 20)], "C-04"), seed=3, back=True, **P)


def on_cloth(P, N, flat, pts, off):
    """Points on the settled jacket for flat (u, v) places, lifted off it."""
    fl = np.array(flat)
    out = []
    for u, v in pts:
        d = np.hypot(fl[:, 0] - u, fl[:, 1] - v)
        k = np.argsort(d)[:4]
        w = 1 / (d[k] + 1e-4)
        w /= w.sum()
        p, n = (P[k] * w[:, None]).sum(0), unit((N[k] * w[:, None]).sum(0))
        out.append((p + n * off) * K)
    return out


def jacket(M, S):
    """Cut like a real one, laid flat, thrown over the back of the bench and left to fall."""
    def keep(u, v):
        a = abs(u)
        body = a < .27 + .015 * math.cos(v * 9) and -.36 < v < .30
        slope = v < .33 - .22 * max(0, a - .09)
        sleeve = a >= .25 and v < .315 - .62 * (a - .10) and v > .10 - .62 * (a - .10) - .02 and a < .70
        neck = math.hypot(u, v - .345) < .085
        return (body and slope or sleeve) and not neck
    P, F = sheet_grid(1.44, .76, 96, 50, keep)
    ca, sa = math.cos(rad(9)), math.sin(rad(9))
    a = rad(LEAN)
    start = []
    for u, v in P:                                                            # held over the backrest, collar forward, a little askew
        x, y = u * ca - v * sa, u * sa + v * ca
        s = y + .02
        z = BACK_Z + .075 - max(0, abs(s) - .05) * .75
        f = BF - .075 + (s if abs(s) < .05 else math.copysign(.05 + (abs(s) - .05) * .66, s))
        start.append((x - .36, f, z + .012 * math.sin(u * 11) * math.cos(v * 13)))
    bodies = [solid_box(0, BF - .035, .725, 1.90, .10, .43, 0, -LEAN), solid_box(0, .0, SEAT - .02, 1.90, .47, .10), solid_box(0, BF - .075, .915, 1.90, .09, .05, 0, -LEAN)]
    out = drop_cloth(start, F, bodies, frames=70, stiff=9, weight=.45, gap=.010, floor=0, grip=45)
    pts, nrm = cloth_part(M, out, F, P, "wool", .009)
    line = lambda q, r, m, off=.006: grid_tube(M, rings_along(on_cloth(pts, nrm, P, q, off), lambda i: [(r * K * math.cos(b), r * .6 * K * math.sin(b)) for b in np.linspace(0, 6.2832, 7)[:-1]]), m, RT)
    for q in (0.0,):                                                         # zip, storm flap
        line([(q, v) for v in np.linspace(.245, -.35, 40)], .0055, "steel", .0065)
        line([(q + .022, v) for v in np.linspace(.245, -.35, 40)], .0035, "wool2")
    for s in (-1, 1):
        line([(s * u, v) for u, v in [(k, -.345) for k in np.linspace(.01, .262, 16)]], .010, "wool2")         # ribbed hem
        line([(s * (.10 + .62 * k), (.215 - .36 * k)) for k in np.linspace(.36, .93, 22)], .0035, "wool2")       # sleeve seam
        line([(s * .69, v) for v in np.linspace(-.045, -.245, 9)], .011, "wool2")                              # cuff
        line([(s * (.10 + .12 * k), -.06 - .05 * k) for k in np.linspace(0, 1, 10)], .0045, "steel")             # slanted pocket
        line([(s * (.085 + .17 * k), .318 - .045 * k) for k in np.linspace(0, 1, 10)], .004, "wool2")            # shoulder seam
    line([(.092 * math.sin(b), .345 - .092 * math.cos(b)) for b in np.linspace(-1.35, 1.35, 20)], .016, "wool2", .010)   # collar
    patch_ = [(u, v) for v in (.10, .135, .17) for u in (.10, .135, .17)]
    Q = on_cloth(pts, nrm, P, patch_, .0062)
    M.add(Q, [[i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3] for i in range(2) for j in range(2)], [[(patch_[k][0] * K, patch_[k][1] * K) for k in (i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3)] for i in range(2) for j in range(2)], "badge", RT)


def leftovers(M, S):
    mug(M, (.62, .02, SEAT + .036), "white_", yaw=30)
    tablet(M, S, (.36, .03, SEAT + .034), -18, .22, .16, "SHIFT B", 0, 3)
    turnpart(M, [(0, .0), (.036, 0), (.040, .006), (.040, .17), (.034, .19), (.030, .195), (.030, .235), (.026, .24), (0, .24)], (-.88, .30, 0), Z_, "red_", 18)


def build_bench():
    paints = {**CRADLE_PAINT, "white_": ((.62, .60, .55), (.50, .49, .45)), "badge": ((.62, .36, .04), (.50, .27, .03))}
    return build_place("Bench", 1.05, {"bench_frame": lambda M, S: (frame(M, S), pads(M, S), leftovers(M, S)), "bench_jacket": jacket}, res=1300, use=("screen",), paints=paints, screen=((.04, .62, .90), (1.0, .46, .08)),
                       cloths=dict(pad=((.075, .095, .105), (.115, .140, .150), (.42, .23, .04)), wool=((.060, .075, .045), (.105, .125, .075)), wool2=((.030, .036, .026), (.055, .064, .045))), **{**CRADLE, "wear": .020})


if __name__ == "__main__":
    finish(build_bench(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
