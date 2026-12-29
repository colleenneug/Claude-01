# needs: home
# ============================================================================
#  STATION STAIRS  (id: stairs_station)   one straight flight, 4 m wide,
#  3 m up over 6 m, ten steps of 0.30 m by 0.60 m
#  Diamond-plate treads with yellow nosing, four saw-toothed side beams, no
#  handrail. Its foot is at the front; the top step is level with the deck.
#  Bone: root
# ============================================================================
ID = "stairs_station"
TEX = int(os.environ.get("MODEL_TEX", 2048))
PACK_TURNS = ("AXIS_ALIGNED",)                                                # the other ways of packing these long parts never finish
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, N, RISE, RUN = 4.0, 10, .30, .60                                           # width, steps, height and depth of one step
F0, F1 = N * RUN / 2, -N * RUN / 2                                            # foot and top
SLOPE = math.atan2(RISE, RUN)


def step_art(i, side):
    """Anti-slip plate, bright where everybody walks, dark along the sides."""
    def art(d):
        g = d.rng.uniform
        d.m["tone"] = np.full_like(d.x, g(.30, .70))
        keep = np.full_like(d.x, -1.0)
        if i == 1 and side < 0:
            keep = -d.box(-.42 * K, .02 * K, .80 * K, .24 * K)
        tread(d, keep, .058, .0019)
        if i == 1 and side < 0:
            d.text("MIND YOUR STEP", -.42 * K, .02 * K, .085 * K, 0, "decal")
        path = np.exp(-((d.x / K + side * (1.0 - .72)) / .42) ** 2) * (.6 + .4 * np.sin(d.x / K * 3 + i))
        d.m["trim"] = np.maximum(d.m.get("trim", 0), (np.clip(path * (noise2(d, .16, 4) * .5 + .45) - .08, 0, 1) * .55).astype(np.float32))
        d.groove(np.abs(d.rim - .018 * K), .004 * K, .0008, .7)
        d.bolts(.045 * K, .013 * K)
        d.scuffs(10, (.08 * K, .35 * K))
        d.scrapes(9, (.05 * K, .22 * K), (.0010 * K, .0032 * K))
        for _ in range(4):
            d.paint("stain", d.disc(g(-.5, .5) * d.w, g(-.5, .5) * d.t, g(.03, .11) * K), g(.2, .5), .08 * K)
        if i in (3, 7) and side == (1 if i == 3 else -1):                     # one plate has been mended
            patch(d, side * .30 * K, .03 * K, .46 * K, .30 * K, 3, .85)
    return art


def nose_art(d):
    """Yellow safety edge: ribs across, paint walked off in the middle."""
    d.m["tone"] = np.full_like(d.x, d.rng.uniform(.3, .7))
    q = np.abs(((d.y + d.t / 2) / (.0165 * K)) % 1 - .5) * .0165 * K - .0042 * K
    d.raise_(q, .0016, .0008)
    walk = np.exp(-((np.abs(d.x / K) - .10) / .75) ** 2)
    n_ = noise2(d, .10, 5) * .5 + .5
    d.paint("trim", (.60 - n_ * (.45 + .75 * walk)) * .04 * K, .9, .006 * K)
    d.scrapes(14, (.03 * K, .14 * K), (.0010 * K, .0030 * K))
    d.paint("stain", d.disc(d.rng.uniform(-.8, .8) * K, 0, .20 * K), .4, .08 * K)


def treads(M, S):
    for i in range(1, N + 1):
        top, front, back = RISE * i, F0 - RUN * (i - 1), F0 - RUN * i
        mid = (front + back) / 2
        # folded pan: plate, front lip, back lip, end plates
        for s in (-1, 1):
            pan(M, S, s * W / 4, mid - .045, top - .008, W / 2 - .006, RUN - .100, "enamel" if (i + (s > 0)) % 4 else "blue", step_art(i, s), .008, "up", bev=.003, step=.5, seed=i * 2 + (s > 0))
            pan(M, S, s * W / 4, front - .047, top - .008, W / 2 - .006, .090, "yellow_", nose_art, .0080, "up", bev=.003, step=.5, seed=100 + i * 2 + (s > 0))
            pan(M, S, s * W / 4, front - .012, top - .040, W / 2 - .006, .062, "yellow_", lambda d: (hazard(d, d.rim * 0 - 1, .20), d.scrapes(9, (.03 * K, .15 * K), (.001 * K, .003 * K)), d.scuffs(5, (.05 * K, .2 * K)), d.drips(3, .004 * K)), .012, "front", bev=.003, step=.6, seed=200 + i * 2 + (s > 0))
            cube(M, s * (W / 2 - .006), mid - .008, top - .040, .012, RUN - .018, .062, "steel", .002)
        M.density = .5
        cube(M, 0, mid - .006, top - .014, W - .026, RUN - .026, .009, "steel", .001)
        cube(M, 0, back + .010, top - .044, W - .026, .012, .060, "steel", .003)
        for f in (.19, .39):                                                  # stiffeners under the plate
            beam(M, (-W / 2 + .02, front - f, top - .038), (W / 2 - .02, front - f, top - .038), .036, .040, "steel", "L", .006)
        M.density = 1.0
        # light under the nose, in four short bars
        for x in (-1.42, -.48, .48, 1.42):
            cube(M, x, front - .026, top - .078, .74, .016, .012, "steel", .002)
            cube(M, x, front - .024, top - .0865, .70, .009, .007, "strip", .0015)


def saw(th_, x):
    """One saw-toothed beam cut from plate, with a flange along its lower edge."""
    e = .045
    top = []
    for i in range(1, N + 1):
        f = F0 - RUN * (i - 1) - e
        top += [(f, 0 if i == 1 else RISE * (i - 1) - .076), (f, RISE * i - .076)]
    top.append((F1 + .002, RISE * N - .076))
    d = .360
    line = lambda f: (F0 - e - f) * RISE / RUN - .076 - d
    foot = F0 - e - (.076 + d) * RUN / RISE
    return top + [(F1 + .002, line(F1)), (foot, 0)], line, foot


def frame(M, S):
    for k, x in enumerate((-W / 2 + .075, -.62, .62, W / 2 - .075)):
        outer = k in (0, 3)
        th_ = .022 if outer else .016
        pts, line, foot = saw(th_, x)
        prism(M, pts, MUZZLE, Z_, th_, (x + th_ / 2, 0, 0), "enamel" if outer else "steel", .004, 1)
        a, b = (x, foot + .010, .008), (x, F1 + .012, line(F1) + .008)
        beam(M, a, b, .100, .016, "enamel" if outer else "steel", "box", up=Z_, bev=.003)
        for s in (-1, 1):                                                     # foot plate with its anchors
            bolts_on(M, [(x + s * .052, F0 - .045 - v, .016) for v in (.09, .30, .52)], Z_, .017, .018)
        cube(M, x, F0 - .355, .008, .148, .60, .016, "steel", .004)
        cube(M, x, F1 + .010, RISE * N - .26, .148, .020, .34, "steel", .004)       # hanger on the upper deck
        bolts_on(M, [(x + s * .052, F1 + .020, RISE * N - z) for s in (-1, 1) for z in (.13, .26, .39)], MUZZLE, .015, .014)
        for i in range(1, N + 1):                                             # angle under every tread
            f = F0 - RUN * (i - .5)
            cube(M, x, f - .01, RISE * i - .068, .090, RUN - .14, .012, "steel", .002)
            for v in (-.17, .15):
                bolts_on(M, [(x + s * .030, f + v, RISE * i - .074) for s in (-1, 1)], -Z_, .0095, .009)
    # painted side plates on the outer beams: stencils, stripes, bolts
    c, s_ = math.cos(SLOPE), math.sin(SLOPE)
    L = math.hypot(F0 - F1, RISE * N) - 1.02

    def flank(side):
        def art(d):
            d.m["tone"] = noise2(d, .8) * .8
            d.groove(np.abs(d.rim - .012 * K), .003 * K, .0008, .5)
            d.bolts(.030 * K, .008 * K)
            k = -side
            hazard(d, d.box(k * d.w * .46, 0, .30 * K, d.t), .20)
            d.text("DECK B", k * 1.55 * K, -.004 * K, .088 * K, 0, "decal")
            for j in range(3):                                                # arrows up the stairs
                x = k * (1.02 - .11 * j) * K
                d.paint("accent", np.maximum(np.abs(d.path([(x + k * .035 * K, .045 * K), (x - k * .010 * K, 0), (x + k * .035 * K, -.045 * K)])) - .010 * K, -9), .95)
            d.text("LOAD 5 KN/M2", -k * 1.2 * K, .010 * K, .040 * K, 0, "decal", .15)
            d.text("ST-04", -k * 1.2 * K, -.045 * K, .030 * K, 0, "decal", .15)
            d.scuffs(12, (.05 * K, .30 * K)), d.scrapes(12, (.04 * K, .20 * K), (.001 * K, .0030 * K))
            weep(d, "run", [(d.rng.uniform(-.48, .48) * d.w / K, d.t / 2 / K) for _ in range(9)], (.06, .20), (.004, .014), .7)
        return art
    for side in (-1, 1):
        x = side * (W / 2 - .075 + .011)
        m = (F0 - .045 + F1) / 2 - .02
        z = (F0 - .045 - m) * RISE / RUN - .076 - .176
        r = vec(0, -c, -s_) if side < 0 else vec(0, c, s_)                    # for somebody looking at that side
        r = r * 1.0
        u = np.cross(vec(side, 0, 0), r)
        face(M, S, g3(x, m, z), r, u, L * K, .185 * K, "enamel", flank(side), .006 * K, 0, .03 * K, RT, .0015 * K, .5 * K, .01 * K, False, 40 + side)
        # cable run clipped along the outside: two conduits and a junction box
        o = lambda f, h, y: (side * (W / 2 - .042) if y is None else x + side * y, f, (F0 - .045 - f) * RISE / RUN - .076 - h)
        for h, r_, mt in ((.305, .011, "steel"), (.330, .008, "red_")):
            p0 = o(F0 - .80, h, .020)
            run(M, [(p0[0], p0[1] + .03, 0), p0, o(F1 + .06, h, .020)], r_, mt, 8, .06)
        for f in np.linspace(F0 - 1.05, F1 + .35, 7):
            q = basis(o(f, .317, .018), (0, math.cos(SLOPE), -math.sin(SLOPE)), (side, 0, 0))
            box(M, (g3(*q(0, 0, 0)), q.X, q.F, q.Z), (.030 * K, .030 * K, .070 * K), "steel", RT, .003 * K, 1)
    # tubes that tie the beams together, a cable tray in the middle bay
    for i in (1, 3, 5, 7, 9):
        f = F0 - RUN * i - .06
        z = (F0 - .045 - f) * RISE / RUN - .076 - .22
        run(M, [(-W / 2 + .08, f, z), (W / 2 - .08, f, z)], .030, "steel", 12)
        for x in (-W / 2 + .075, -.62, .62, W / 2 - .075):
            for s in (-1, 1):
                turnpart(M, [(.030, 0), (.050, 0), (.050, .010), (.030, .012)], (x + s * .012, f, z), X_ * s, "steel", 14, caps=(False, False))
    a = lambda f, h: (F0 - .045 - f) * RISE / RUN - .076 - h
    for j, (x, r, mt) in enumerate(((-.20, .036, "yellow_"), (-.08, .022, "steel"), (.02, .022, "red_"), (.13, .014, "hose"), (.17, .014, "hose"), (.21, .014, "blue"))):
        run(M, [(x, F0 - .97, 0)] + [(x, f, a(f, .30) - .006 * math.sin(f * 4 + j) * (mt in ("hose", "blue"))) for f in np.linspace(F0 - 1.0, F1 + .02, 12)], r, mt, 10 if r > .02 else 6)
    for f in np.linspace(F0 - 1.2, F1 + .4, 6):
        beam(M, (-.30, f, a(f, .345)), (.30, f, a(f, .345)), .036, .036, "steel", "L", .005)


def on_floor(fn):
    """Nothing may reach below the floor: whatever does is cut off level with it."""
    def set_(M, S):
        add = M.add
        M.add = lambda verts, *a, **k: add([np.array((v[0], v[1], max(float(v[2]), 0.0))) for v in np.asarray(verts, float)], *a, **k)
        fn(M, S)
        del M.add
    return set_


def build_stairs_station():
    return build_place("Station Stairs", 2.9, {"stairs_treads": treads, "stairs_frame": on_floor(frame)}, res=1050, paints={**CRADLE_PAINT, "yellow_": ((.600, .330, .014), (.460, .240, .010))}, lamps_={"strip": (1.0, .60, .22)},
                       **{**CRADLE, "paint": ((.185, .192, .192), (.130, .136, .138)), "aged": (.27, .26, .24), "second": ((.105, .135, .150), (.072, .096, .110)), "mark": (.60, .57, .48), "wear": .036, "dust": .04, "grime": 1.2})


if __name__ == "__main__":
    finish(build_stairs_station(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
