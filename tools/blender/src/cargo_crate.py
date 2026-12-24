# needs: home
# ============================================================================
#  CONVOY CARGO CRATE  (id: cargo_crate)   1.2 m long
#  Heavy military case: pressed ribs, cast corners with stacking feet, eight
#  locking clamps, fold-down handles, fuel stencils, a ratchet strap that has
#  snapped, mud thrown up the sides. Bones: root, lid, strap
# ============================================================================
ID = "cargo_crate"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
L, W, HB, HL, FT = 1.20, .62, .400, .130, .055                                  # length, depth, height of the body, of the lid, feet
ZS = FT + HB                                                                 # the seam


def flame(d, x, y, r):
    """Fuel stencil: a drop with a flame cut out of it, inside a diamond."""
    d.paint("decal", np.abs((np.abs(d.x - x) + np.abs(d.y - y)) * .7071 - r) - r * .055)
    X, Y = d.x - x, d.y - y + r * .18
    t = np.clip((Y + r * .50) / (r * 1.45), 0, 1)
    w = r * .50 * np.sqrt(np.clip(1 - ((t - .32) / .68) ** 2 * (t > .32) - ((.32 - t) / .32) ** 2 * (t <= .32), 0, 1)) * (1 - .30 * (t > .32) * (t - .32))
    drop = np.abs(X) - w
    drop = np.where((Y < -r * .50) | (Y > r * .95), r, drop)
    t2 = np.clip((Y + r * .36) / (r * .80), 0, 1)
    w2 = r * .24 * np.sin(np.pi * t2 ** .7) * (1 + .1 * np.sin(t2 * 9))
    fl = np.abs(X - r * .07 * np.sin(t2 * 6)) - w2
    fl = np.where((Y < -r * .36) | (Y > r * .44), r, fl)
    d.paint("decal", np.maximum(drop, -(fl - .0006 * K)))


def mud(d, top, seed=0, v=1.0):
    """Thrown up from the road: caked at the bottom, a dirty film above it, drops and upward streaks at the top."""
    y = (d.y + d.t / 2) / (top * K)
    n, up, fine = noise2(d, .20), noise2(d, .020, 4, stretch=9.0), noise2(d, .012, 4)
    dens = np.clip(1.30 - y + .62 * n + .42 * up * np.clip(y, .2, 1.4) + .16 * fine, 0, 1)
    film = np.clip(dens * 1.25 + .30 * fine, 0, 1) ** 1.6 * .62                      # paint still shows through this
    d.m["run"] = np.maximum(d.m.get("run", 0), (film * v).astype(np.float32))
    cake = (.80 - dens + .10 * fine) * .050 * K
    d.paint("run", cake, v, .010 * K)
    d.raise_(cake + .002 * K, .0040, .010)
    g = d.rng.uniform
    for _ in range(int(70 * d.w / K)):
        x, r = g(-.5, .5) * d.w, g(.0012, .0075) * K
        yy = min(.95 * d.t, top * K * (.9 + 2.2 * g(0, 1) ** 2.2))
        s = np.hypot((d.x - x) * g(.9, 1.6), (d.y + d.t / 2 - yy) * g(.45, .95)) - r
        d.paint("run", s, g(.5, 1.0), .0012 * K), d.raise_(s, .0014, .002)


def ribs_(d, n, x0, x1, y0, y1, w=.030):
    """Pressed swages, upright."""
    for i in range(n):
        x = (x0 + (x1 - x0) * i / max(1, n - 1)) * K
        q = d.box(x, (y0 + y1) / 2 * K, w * K, (y1 - y0) * K, 0, w * .48 * K)
        d.raise_(q, .0075, .010)
        d.paint("tone", np.abs(q + .001 * K) - .002 * K, .4)


def side(words=(), sym=None, seed=0, top=.13, ribs=None, haz=False):
    def art(d):
        if ribs:
            ribs_(d, *ribs)
        d.groove(np.abs(d.rim - .010 * K), .0018 * K, .0016)
        if haz:
            hazard(d, np.abs(d.y - d.t / 2 + .030 * K) - .020 * K, .10)
        for t, x, y, h in words:
            d.text(t, x * K, y * K, h * K, 0, "decal", .18)
        if sym:
            flame(d, sym[0] * K, sym[1] * K, sym[2] * K)
        d.dents(5), d.scuffs(20, (.03 * K, .20 * K)), d.scrapes(40, (.03 * K, .16 * K), (.0005 * K, .0020 * K))
        flake(d, .24, .10, "trim", streaks=0)
        if top:
            mud(d, top)
    return art


def cells(M, S):
    """The load: eight fuel cells standing in cut foam, one of them already gone."""
    q = place((0, 0, 0))
    R, C = .1060, [(x, f) for f in (-.125, .125) for x in (-.405, -.135, .135, .405)]
    ring = lambda x, f, r, n=26: [(x + r * math.cos(2 * math.pi * i / n), f + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    foam(M, q, rounded(L - .112, W - .112, .010, 3), [(ring(x, f, R + .003), .16) for x, f in C], ZS - .052, "foamk")
    for i, (x, f) in enumerate(C):
        if i == 5:
            continue
        z, p = ZS - .200, (x, f, ZS - .200)
        turnpart(M, [(R, 0), (R, .128), (R + .0022, .132), (R + .0022, .142), (R, .146), (R * .95, .160), (R * .80, .168), (R * .50, .172)], p, Z_, "cellw", 32, caps=(False, False))
        turnpart(M, [(R * .52, .170), (R * .50, .176), (R * .30, .178), (.022, .178), (.022, .170), (0, .170)], p, Z_, "steel", 24, caps=(False, True))
        turnpart(M, [(.0125, .168), (.0125, .180), (.0095, .183), (0, .183)], p, Z_, "glowc", 14, wear=False, caps=(False, True))       # charge light
        a0 = rad(35 + 71 * i)
        for k in (0, 1):                                                        # folding grip
            a = a0 + math.pi * k
            c = (x + .064 * math.cos(a), f + .064 * math.sin(a), z)
            t = (-math.sin(a) * .030, math.cos(a) * .030)
            run(M, [(c[0] - t[0], c[1] - t[1], z + .166), (c[0] - t[0], c[1] - t[1], z + .182), (c[0] + t[0], c[1] + t[1], z + .182), (c[0] + t[0], c[1] + t[1], z + .166)], .0046, "steel", 7, .010)


def body(M, S):
    zc = FT + HB / 2
    cube(M, 0, 0, FT + .030, L - .016, W - .016, .060, "enamel", .012, 2)
    for e in (-1, 1):                                                         # double walls round the load
        cube(M, 0, e * (W / 2 - .031), zc, L - .016, .046, HB, "enamel", .012, 2)
        cube(M, e * (L / 2 - .031), 0, zc, .046, W - .10, HB, "enamel", .010, 2)
    cells(M, S)
    # sides, ends (each pressed from one sheet)
    pan(M, S, 0, W / 2 - .008, zc, L - .10, HB - .040, "enamel", side([("DIVISION", -.335, -.002, .034), ("CONVOY 12", -.335, -.044, .027), ("GROSS 212 KG", .280, .108, .0190), ("NO OPEN FLAME", .280, .080, .0178), ("LOT 5581", .280, .053, .0178), ("FUEL CELLS  8 X 40 L", .335, -.008, .0190)], (.0, .040, .092), top=.115, ribs=(12, -.50, .50, -.170, -.030)), .008, bev=.003, step=.06, lip=.008)
    pan(M, S, 0, -W / 2 + .008, zc, L - .10, HB - .040, "enamel", side([("CAUSEWAY RUN", .025, .042, .036), ("THIS SIDE TO CAB", .025, -.002, .022)], (-.33, .040, .088), top=.16, ribs=(12, -.50, .50, -.170, -.030)), .008, "back", bev=.003, step=.06, lip=.008)
    for s, look in ((1, "right"), (-1, "left")):
        pan(M, S, s * (L / 2 - .008), 0, zc, W - .10, HB - .040, "enamel", side([("12", 0, -.095, .105)], None, top=.10 if s > 0 else .19, haz=True), .008, look, bev=.003, step=.06, lip=.008)
        # drop handle in its bracket
        x = s * (L / 2 + .001)
        for e in (-1, 1):
            cube(M, x + s * .010, e * .105, zc + .060, .022, .030, .046, "gun", .003, 2)
            bolts_on(M, [(x + s * .021, e * .105, zc + .060 + k * .014) for k in (-1, 1)], X_ * s, .0085, .007)
        run(M, [(x + s * .014, -.105, zc + .060), (x + s * .022, -.100, zc - .005), (x + s * .024, .100, zc - .005), (x + s * .014, .105, zc + .060)], .0080, "steel", 10, .022)
        run(M, [(x + s * .0245, -.066, zc - .0052), (x + s * .0245, .066, zc - .0052)], .0130, "hose", 12)
    # rim, foot rails with fork pockets
    for z, h in ((ZS - .014, .028), (FT + .014, .030)):
        for f in (-1, 1):
            cube(M, 0, f * (W / 2 - .002), z, L - .09, .016, h, "enamel", .004, 2)
        for s in (-1, 1):
            cube(M, s * (L / 2 - .002), 0, z, .016, W - .09, h, "enamel", .004, 2)
    for x in (-.40, .40):
        cube(M, x, 0, FT / 2, .15, W - .03, FT - .004, "gun", .006, 2)
    for f in (-1, 1):
        cube(M, 0, f * (W / 2 - .045), FT / 2 + .004, .22, .06, FT - .010, "gun", .005, 2)
    # cast corners: body posts with feet
    for a in (-1, 1):
        for b in (-1, 1):
            x, f = a * (L / 2 - .022), b * (W / 2 - .022)
            prism(M, [(p * a, q * b) for p, q in ((-.030, .030), (.022, .030), (.030, .022), (.030, -.030), (.014, -.030), (.014, .014), (-.030, .014))][::1 if a * b > 0 else -1], X_, unit(vec(0, 1, 0)), HB - .010, (x, f, FT + .002), "gun", .004, 2)
            cube(M, x, f, FT * .55, .072, .072, FT * 1.0, "gun", .008, 2)
            cube(M, x, f, .008, .056, .056, .016, "hose", .005, 2)
            for z in (.12, .28, .40):
                bolts_on(M, [(x, f + b * .030, FT + z - .02)], MUZZLE * b, .0085, .006)
                bolts_on(M, [(x + a * .030, f, FT + z - .02)], X_ * a, .0085, .006)


def clamp_(M, x, f, s, look):
    """Over-centre clamp: keeper on the lid, lever and link on the body. s: +1 or -1 away from the crate."""
    X = X_ if look in "fb" else BACK
    n = {"f": MUZZLE, "b": BACK, "r": X_, "l": -X_}[look]
    o = lambda a, b, z: (x + a, f + s * b, z) if look in "fb" else (x + s * b, f + a, z)
    fr = (unit(np.cross(Z_, n)), n, Z_)
    B = lambda a, b, z, w, l, h, m, bone=RT, bev=.002, seg=2: box(M, (g3(*o(a, b, z)), *fr), (w * K, l * K, h * K), m, bone, bev * K, seg)
    B(0, .004, ZS - .062, .062, .008, .074, "steel")
    for k in (-1, 1):
        B(k * .024, .016, ZS - .058, .006, .026, .052, "steel", bev=.0015)
        bolts_on(M, [o(k * .015, .008, ZS - .090)], n, .0065, .0045)
    turnpart(M, [(0, -.030), (.0050, -.029), (.0050, .029), (0, .030)], o(0, .020, ZS - .048), fr[0], "steel", 12)
    B(0, .030, ZS - .076, .040, .007, .078, "yellow_", bev=.0025)                    # lever
    B(0, .034, ZS - .118, .040, .010, .012, "yellow_", bev=.003)
    for k in (-1, 1):
        run(M, [o(k * .013, .024, ZS - .050), o(k * .013, .026, ZS + .006), o(k * .013, .022, ZS + .030)], .0032, "steel", 8, .006)
    run(M, [o(-.0135, .022, ZS + .030), o(.0135, .022, ZS + .030)], .0032, "steel", 8)
    B(0, .004, ZS + .034, .050, .008, .044, "steel", "lid")
    B(0, .014, ZS + .022, .044, .020, .007, "steel", "lid", .0015)
    B(0, .023, ZS + .028, .044, .005, .018, "steel", "lid", .0015)


def lid(M, S):
    b = "lid"
    zc = ZS + HL / 2 + .003
    cube(M, 0, 0, zc, L - .016, W - .016, HL, "enamel", .020, 3, bone=b)
    pan(M, S, 0, 0, ZS + HL - .005, L - .10, W - .10, "enamel", side([("DIVISION", -.255, .115, .074), ("FUEL", .345, -.165, .050)], (.345, .055, .125), top=0, ribs=(7, -.46, .02, -.200, -.010, .034)), .009, "up", bev=.004, step=.06, lip=.008, bone=b)
    for s, look, w in ((W / 2 - .008, "front", L - .10), (-W / 2 + .008, "back", L - .10)):
        pan(M, S, 0, s, zc, w, HL - .034, "enamel", side([("FLAMMABLE", 0, 0, .029)] if s > 0 else [], None, top=0), .007, look, bev=.003, step=.06, lip=.006, bone=b)
    for s, look in ((L / 2 - .008, "right"), (-L / 2 + .008, "left")):
        pan(M, S, s, 0, zc, W - .10, HL - .034, "enamel", side([], None, top=0, haz=False), .007, look, bev=.003, step=.06, lip=.006, bone=b)
    cube(M, 0, 0, ZS - .001, L - .13, W - .13, .010, "foamk", .003, 1, bone=b)                     # pad that holds the cells down
    # rubber seal in the seam
    P = rounded(L - .012, W - .012, .018, 4)
    run(M, [(x, f, ZS + .0015) for x, f in P + P[:1]], .0042, "hose", 6, ends=(False, False))
    for f in (-1, 1):
        cube(M, 0, f * (W / 2 - .002), ZS + .018, L - .09, .016, .026, "enamel", .004, 2, bone=b)
    for s in (-1, 1):
        cube(M, s * (L / 2 - .002), 0, ZS + .018, .016, W - .09, .026, "enamel", .004, 2, bone=b)
    for a in (-1, 1):                                                         # corners take the feet of the crate above
        for c in (-1, 1):
            x, f = a * (L / 2 - .022), c * (W / 2 - .022)
            cube(M, x, f, zc + .003, .070, .070, HL + .004, "gun", .012, 3, bone=b)
            turnpart(M, [(.024, .0), (.028, .002), (.028, .008), (.022, .010), (.020, .003), (0, .003)], (x, f, ZS + HL + .007), Z_, "steel", 20, b)
    # pressure valve and data plate
    turnpart(M, [(.034, 0), (.034, .003), (.024, .005), (.024, .016), (.020, .020), (0, .020)], (.10, -.215, ZS + HL + .003), Z_, "steel", 24, b)
    turnpart(M, [(.0, .020), (.010, .020), (.010, .023), (0, .024)], (.10, -.215, ZS + HL + .003), Z_, "red_", 14, b)


def strap(M, S):
    """Ratchet strap: round the crate on the left; on the right only a frayed end and the buckle on the ground."""
    g = np.random.default_rng(2)
    w = .044
    x = -.30
    r = lambda pts, mat="webb", bone="strap", x=x, w=w: web(M, pts, x, w, mat, bone)
    zt = ZS + HL + .012
    e = W / 2 + .010
    # still tight over the top and down the back; at the front it hangs torn
    r([(-e + .010, .020), (-e, .06), (-e, zt - .020), (-e + .016, zt), (e - .018, zt + .001), (e + .001, zt - .018), (e + .002, zt - .10), (e + .010, zt - .19), (e + .018, zt - .245), (e + .012, zt - .285)])
    for i in range(18):
        a = x + (i / 17 - .5) * w * .94
        z0 = zt - .284
        n = g.uniform(.012, .050)
        run(M, [(a, e + .0125, z0), (a + g.normal(0, .004), e + .012 + g.normal(0, .005), z0 - n * .6), (a + g.normal(0, .009), e + .012 + g.normal(0, .010), z0 - n)], .0011, "webb", 4, bone="strap")
    # ratchet on the top edge
    q = place((x, .10, zt + .004), 0, 0, 0)
    B = lambda a, f, z, ww, l, h, m, bev=.002: box(M, (g3(*q(a, f, z)), q.X, q.F, q.Z), (ww * K, l * K, h * K), m, "strap", bev * K, 2)
    for s in (-1, 1):
        prism(M, [(-.075, .0), (.050, .0), (.056, .012), (.040, .034), (.004, .036), (-.040, .020), (-.078, .012)], q.F, q.Z, .0030, q(s * .029 - .0015, 0, 0), "steel", .0008, 1, "strap")
        prism(M, [(-.010, .010), (.020, .008), (.085, .030), (.092, .044), (.080, .046), (.012, .038), (-.010, .030)], q.F, q.Z, .0030, q(s * .0335 - .0015, 0, 0), "steel", .0008, 1, "strap")
        turnpart(M, [(.004, -.004), (.017, -.003), (.017, .003), (.004, .004)], q(s * .0245, .006, .022), q.X, "gun", 12, "strap")
    turnpart(M, [(0, -.040), (.0075, -.040), (.0075, .040), (0, .040)], q(0, .006, .022), q.X, "steel", 16, "strap")
    turnpart(M, [(.0080, -.021), (.0150, -.021), (.0150, .021), (.0080, .021)], q(0, .006, .022), q.X, "webb", 18, "strap")
    turnpart(M, [(0, -.034), (.0085, -.034), (.0085, .034), (0, .034)], q(0, .086, .040), q.X, "hose", 14, "strap")
    B(0, -.062, .005, .056, .010, .005, "steel", .001)
    # second strap is gone but for its shorn hook and tail on the ground
    P = [(.24, .40), (.29, .47), (.36, .485), (.42, .44), (.49, .43), (.55, .49), (.60, .53)]
    V, F, uv = [], [], []
    C = np.array([hermite([i / 6 for i in range(7)], [list(p) for p in P], t) for t in np.linspace(0, 1, 34)])
    for i, c in enumerate(C):
        t = C[min(i + 1, 33)] - C[max(i - 1, 0)]
        n = np.array((-t[1], t[0])) / np.linalg.norm(t)
        k = i / 33
        z = .0040 + .020 * math.exp(-((k - .42) / .10) ** 2) + .006 * math.sin(k * 14) ** 2
        tw = .55 * math.sin(k * 7.5)
        for s in (-1, 1):
            for h in (1, -1):
                V.append(g3(c[0] + n[0] * s * w / 2 * math.cos(tw), c[1] + n[1] * s * w / 2 * math.cos(tw), max(.0012 + (h > 0) * .0022, z + s * w / 2 * math.sin(tw) * .8) + (h > 0) * .0022))
    for i in range(33):
        a = i * 4
        for p, q_ in ((0, 2), (3, 1), (2, 3), (1, 0)):
            F.append([a + p, a + 4 + p, a + 4 + q_, a + q_])
            uv.append([(i * .012 * K, p * .02), (i * .012 * K + .012 * K, p * .02), (i * .012 * K + .012 * K, p * .02 + w * K), (i * .012 * K, p * .02 + w * K)])
    M.add(V, F, uv, "webb", RT)
    q = place((.632, .555, .006), -48)
    for s in (-1, 1):
        run(M, [q(s * .020, -.030, .002), q(s * .017, .012, .002), q(s * .008, .040, .004), q(s * .008, .070, .010), q(s * .008, .080, .022), q(s * .008, .068, .032)], .0040, "steel", 8, .012)
    run(M, [q(-.026, -.030, .002), q(.026, -.030, .002)], .0044, "steel", 8)


def web(M, path, x, w, mat, bone, th=.0026):
    """Flat webbing along a side view [(f, z), ...] at x."""
    P = np.array(path, float)
    k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(16, int(k[-1] / .030))
    s_ = np.unique(np.r_[np.linspace(0, k[-1], n), k])
    Q = np.array([[np.interp(s, k, P[:, j]) for j in (0, 1)] for s in s_])
    V, F, uv = [], [], []
    for i, c in enumerate(Q):
        t = Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]
        t = t / (np.linalg.norm(t) + 1e-9)
        nn = np.array((-t[1], t[0]))
        for s in (-1, 0, 1):
            for h in (1, 0):
                p = c + nn * (h * th + (.0006 if s == 0 else 0))
                V.append(g3(x + s * w / 2, p[0], p[1]))
    for i in range(len(Q) - 1):
        a, L0, L1 = i * 6, s_[i] * K, s_[i + 1] * K
        for p, q in ((0, 2), (2, 4), (3, 1), (5, 3), (4, 5), (1, 0)):
            F.append([a + p, a + 6 + p, a + 6 + q, a + q])
            uv.append([(L0, p * .01 * K), (L1, p * .01 * K), (L1, p * .01 * K + w * K / 2), (L0, p * .01 * K + w * K / 2)])
    M.add(V, F, uv, mat, bone)


def build_cargo_crate():
    def webb(G):
        def fn(N):
            c = N.xyz()
            w = N.mul(N.math("SINE", N.mul(c[0], 900)), N.math("SINE", N.add(N.mul(c[1], 700), N.mul(c[2], 700))))
            col = N.mix(N.noise(6, 5), (.300, .235, .110), (.225, .172, .078))
            col = N.mix(N.mul(N.step(.50, .68, N.noise(9, 6, .65)), .75), col, (.075, .056, .036))
            return dict(color=col, rough=.86, metal=0.0, height=N.mul(w, .0009), round=0)
        return fn
    NATURE["webb"] = webb
    NATURE["foamk"] = lambda G: lambda N: dict(color=N.mix(N.noise(60, 4), (.030, .031, .033), (.058, .060, .063)), rough=.94, metal=0.0, height=N.mul(N.noise(220, 3), .0006), round=0)
    paints = {"cellw": ((.560, .330, .030), (.440, .245, .022)), "yellow_": ((.58, .36, .030), (.46, .27, .022)), "red_": ((.42, .035, .028), (.32, .025, .020))}

    def all_(M, S):
        body(M, S), lid(M, S), strap(M, S)
        for x in (-.42, -.14, .14, .42):
            for s, look in ((1, "f"), (-1, "b")):
                clamp_(M, x, s * (W / 2 + .004), s, look)
    return build_place("Cargo Crate", .72, {"cargo_all": all_}, [(RT, None, (0, 0, 0), (0, 0, .3)), ("lid", RT, (0, -W / 2, ZS), (0, -W / 2, ZS + .2)), ("strap", RT, (-.30, .1, .60), (-.30, .1, .75))], res=1500, use=("webb", "foamk"), paints=paints, lamps_={"glowc": (.10, .75, 1.0)},
                       paint=((.112, .122, .066), (.086, .094, .050)), aged=(.19, .19, .13), second=((.090, .098, .056), (.068, .074, .042)), mark=(.66, .65, .56), accent=((.600, .380, .030), (.480, .290, .022)), streak=(.52, (.135, .098, .062)), rust=((.165, .122, .078), (.088, .064, .041)), wear=.010, grime=1.0, dusty=.40)


if __name__ == "__main__":
    finish(build_cargo_crate(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
