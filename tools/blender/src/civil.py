# ============================================================================
#  Ordinary clothes: hoodie, jeans, sneakers, backpack, a bandage, and ash
# ============================================================================
ASH = dict(soil=.85, ash=.85, dust=(.300, .285, .262))


def cloth_of(dark, light, **k):
    return {**dict(base=(dark, light)), **ASH, **k}


def denim(dark, light, skin, **k):
    """Washed jeans: light where they rub, orange seams, bare knees behind the holes."""
    return cloth_of(dark, tuple(a * .55 + b * .45 for a, b in zip(dark, light)), trim=(light, tuple(v * 1.25 for v in light)), third=(tuple(v * .72 for v in skin), skin), mark=(.60, .60, .57),
                    **{**dict(thread=(.46, .245, .075), lift=1.9, oil=(.055, .045, .034)), **k})


def soft(d, x, y, rx, ry, v, name="trim", grain=.35):
    """A worn patch with no edge at all."""
    q = np.exp(-np.abs((d.x - x) / rx) ** 2.2 - np.abs((d.y - y) / ry) ** 2.2) * v
    if grain:
        q = q * (1 - grain + grain * (np.sin(d.x * 1450 + np.sin(d.y * 60) * 2) * .5 + .5) * (np.sin(d.y * 1230 + np.sin(d.x * 45) * 2) * .5 + .5) * 2)
    d.m[name] = np.maximum(d.m[name], q.astype(np.float32)) if name in d.m else q.astype(np.float32)


def torn(d, x, y, w, h, seed=1, inside="rubber", warp="decal", hang=.55, turn=0.0):
    """A hole worn or ripped through: ragged edge, whatever is underneath, white cross threads still holding on."""
    g = np.random.default_rng(seed)
    a = rad(turn)
    X, Y = (d.x - x) * math.cos(a) + (d.y - y) * math.sin(a), (d.y - y) * math.cos(a) - (d.x - x) * math.sin(a)
    u, v = X / (w / 2), Y / (h / 2)
    p = g.uniform(0, 6.28, 6)
    q = np.hypot(u, v * (1 + .35 * np.abs(u))) - 1 + .12 * np.sin(u * 4 + p[0]) + .09 * np.sin(u * 11 + p[1]) + .07 * np.sin(v * 9 + p[2]) + .05 * np.sin(u * 31 + p[3]) + .04 * np.sin(v * 37 + p[4])
    q = q * min(w, h) / 2
    d.sink(q, .0018, .0012)
    for n in ("thread", "trim", "decal", "accent"):
        d.clear(n, q)
    if inside == "scuff":
        d.paint("scuff", q, 1.0)
    else:
        d.paint(inside, q, 1.0)
        d.paint("tone", np.abs(q + .0012) - .0014, .9, .0016)                # shade under the lip
    if warp:
        yy = Y + .0010 * np.sin(X * 90 + p[5]) + .0016 * np.sin(X * 31)
        pitch = .0034
        row = np.floor(yy / pitch).astype(int)
        there = g.uniform(size=509)[row % 509] < hang
        t = np.abs((yy / pitch) % 1 - .5) * pitch - .00055 + 9 * ~there
        t = np.maximum(t, q)
        d.raise_(t, .0010, .0005)
        d.paint(warp, t, .95, .0004)
        fr = np.abs(q + .0004) - .0022 * (.45 + .55 * np.abs(np.sin(X * 1700 + 3 * np.sin(Y * 900))) * np.abs(np.sin(Y * 1500 + 2 * np.sin(X * 800))))
        d.paint(warp, fr, .8, .0008)
        d.raise_(fr, .0007, .0010)
    return q


def jeans(rips=(), fade=1.0, cut=True, patch=None):
    """Five-pocket jeans. rips: (leg +1 left / -1 right, x, height, wide, tall, seed)."""
    def art(d):
        z, y = d.z, lambda h: h - CUT["LZ"] - CUT["LH"] / 2
        soft(d, .0, y(.70), .070, .17, .85 * fade)
        soft(d, .0, y(.500), .062, .055, .95 * fade)
        soft(d, .25, y(.80), .090, .10, .60 * fade)
        soft(d, -.27, y(.80), .060, .10, .45 * fade)
        soft(d, .0, y(.30), .050, .13, .45 * fade)
        for k in range(7):                                                   # whiskers fanning out from the hip crease
            q = np.abs((z - .875 + .020 * k) - (.10 - .045 * k) * (d.x - .02) - .8 * (d.x - .03) ** 2)
            m = np.exp(-(q / .0036) ** 2) * np.clip(1 - np.abs(d.x + .005) / .095, 0, 1) * .62 * fade
            d.m["trim"] = np.maximum(d.m.get("trim", 0), m.astype(np.float32))
        for k in range(6):                                                   # and stacked behind the knee
            q = np.abs((z - .555 + .021 * k) - .014 * np.sin(d.x * 40 + k))
            m = np.exp(-(q / .0032) ** 2) * np.clip(1 - np.abs(np.abs(d.x) - .27) / .10, 0, 1) * .5 * fade
            d.m["trim"] = np.maximum(d.m.get("trim", 0), m.astype(np.float32))
        for x, tw in ((.140, False), (-.140, True)):
            seam(d, np.abs(d.x - x), z, twin=tw, k=1.2)
            m = np.exp(-((d.x - x) / .006) ** 2) * (np.sin(z * 260) * .5 + .5) * .7 * fade
            d.m["trim"] = np.maximum(d.m.get("trim", 0), m.astype(np.float32))
        q = np.abs(np.hypot((d.x - .165) / .085, (z - 1.005) / .115) - 1) * .09 + 9 * ((z < .88) | (d.x > .150) | (d.x < .05))           # front pocket
        d.groove(q - .0004, .0012, .0018, .8)
        for k in (.0040, .0085):
            d.stitch(np.abs(q - k) + 9 * (np.hypot((d.x - .165) / .085, (z - 1.005) / .115) < 1), z + d.x, pitch=.0046, r=.0005)
        b = np.maximum(np.abs(d.x - .245) - .062 + .10 * np.clip(.86 - z, 0, .1), np.maximum(z - .905, .770 + .30 * np.abs(d.x - .245) - z))      # back pocket, pointed
        d.raise_(b, .0022, .0014)
        for k in (.0035, .0080):
            d.stitch(np.abs(b + k), d.x + z, pitch=.0046, r=.0005)
        d.stitch(np.abs(z - .848 + .16 * np.abs(d.x - .245)) + 9 * (b > -.008), d.x, pitch=.0046, r=.0005)
        d.groove(np.maximum(np.abs(d.x + .148) - .0009, z - .905), .0010, .0012, .6)
        if cut:                                                              # frayed or folded hem
            d.stitch(np.abs(z - .142), d.x, pitch=.0050, r=.0006)
        side = 1 if d.flip > 0 else -1
        for s, x, h, w, t, sd in rips:
            if s == side:
                torn(d, x, y(h), w, t, sd)
        for x, h, r in ((.06, .22, .07), (-.10, .17, .06), (.02, .50, .05), (-.04, .36, .05), (.10, .66, .05)):
            d.stain(x * side, y(h), r, .9)
        d.scorch(-.08 * side, y(.30), .060, .8, 0) if not cut else None
    return art


def fly(d):
    """What the trunk pattern shows of a pair of trousers: fly, waistband, yoke behind."""
    z, Y = d.z, on_body
    q = np.maximum(np.abs(d.x - .012) - .024, np.maximum(.925 - z, z - 1.03))
    d.groove(np.maximum(np.abs(d.x + .004) - .0008, np.maximum(.925 - z, z - 1.03)), .0012, .0016, .7)
    for k in (0, .0042):
        d.stitch(np.maximum(np.abs(np.where(z > .955, d.x - .036 + k, np.hypot(d.x - .004, z - .955) - .032 + k)), np.maximum(.925 - z, z - 1.03)), z, pitch=.0046, r=.0005)
    yk = np.abs(z - .985 - .10 * np.abs(np.abs(d.x) - .53)) + 9 * (np.abs(d.x) < .30)
    seam(d, yk, d.x, twin=True)


def hoodie(words=None, pocket=True, zip_up=False, tears=(), stripe=None, stains=(), raglan=True):
    """Sweatshirt body. words: ((text, x, height, size), ...); tears: (x, height, wide, tall, seed, turn)."""
    def art(d):
        z, Y = d.z, on_body
        for s in (-1, 1):                                                    # flat-locked seams
            seam(d, np.abs(d.x - s * .265), z, twin=True)
            seam(d, np.abs(np.abs(d.x) - .168 - .35 * np.clip(1.44 - z, 0, .16) * 0) + 9 * (z < 1.30), z, twin=True)
        seam(d, np.abs(z - 1.440 + .04 * np.clip(np.abs(d.x), 0, .2)), d.x)
        if stripe:
            for z0, w, nm in stripe:
                d.paint(nm, np.abs(z - z0) - w, .92)
        if pocket:                                                           # the front pouch: slanted openings, worn dark at the hands
            xw = .152 - .072 * smooth(1.125, 1.215, z)
            b = np.maximum(np.abs(d.x) - xw, np.maximum(1.045 - z, z - 1.222))
            d.raise_(b, .0032, .0020)
            for k in (.0042, .0088):
                d.stitch(np.abs(b + k), d.x + z, pitch=.0048, r=.0005)
            m = np.maximum(np.abs(np.abs(d.x) - xw + .001) - .0022, np.maximum(1.130 - z, z - 1.212))
            d.groove(m, .0030, .0034, .8)
            for s in (-1, 1):
                d.stain(s * .125, Y(1.165), .030, .7)
        if zip_up:
            zip_(d, 0, z, 1.00 - z)
            for s in (-1, 1):
                seam(d, np.abs(d.x - s * .0165), z)
        for t, x, h, s_ in words or ():
            d.text(t, x, Y(h), s_, 0, "decal", .16)
        for x, h, w, t, sd, tu in tears:
            torn(d, x, Y(h), w, t, sd, inside="scuff" if zip_up else "rubber", warp=None if zip_up else "decal", hang=.18, turn=tu)
        for x, h, r in (stains or ((.09, 1.29, .05), (-.12, 1.12, .06), (.20, 1.08, .06), (-.46, 1.30, .08), (.44, 1.16, .07))):
            d.stain(x, Y(h), r, .9)
    return art


def sweat_sleeve(tears=(), stripe=None):
    """tears: (arm +1/-1, x, run, wide, tall, seed, turn)."""
    def art(d):
        t = d.z
        seam(d, np.abs(np.abs(d.x) - .200), t)
        seam(d, np.abs(t - .010), d.x, twin=True)
        if stripe:
            for t0, w, nm in stripe:
                d.paint(nm, np.abs(t - t0) - w, .92)
        side = 1 if d.flip > 0 else -1
        for s, x, r, w, h, sd, tu in tears:
            if s == side:
                torn(d, x, CUT["SH"] / 2 - (r - CUT["ST"]), w, h, sd, hang=.2, turn=tu)
        for x, r, k in ((.05, .30, .05), (-.08, .16, .05), (.02, .42, .04)):
            d.stain(x * side, CUT["SH"] / 2 - (r - CUT["ST"]), k, .9)
    return art


def ribbing(pitch=.0044, deep=.0011):
    def art(d):
        k = np.abs((d.x / pitch) % 1 - .5)
        d.h += (deep * np.sqrt(np.clip(1 - (k * 2) ** 2, 0, 1))).astype(np.float32)
        d.paint("tone", pitch * (.42 - k) * -1 - pitch * .0, .35)
    return art


def rib_cuffs(M, A, t0, t1, mat, mirror=True):
    plate(M, A, (t0, t1), (-180, 180), .0008, .0036, mat, "x", bev=.0016, step=.012, lip=.004, mirror=mirror, back=True, art=ribbing())


def hood_down(D, M, hole, ob, mat, lining=None, full=1.0, seed=5, th=.0040, cords="cord", tips="steel", drop=(.115, .090)):
    """A hood lying on the shoulders: rolled round the neck, a slack bag behind. -> its surface"""
    us = np.linspace(-172, 172, 44)
    S0, R0 = hole.rim(ob, us + 180)                                          # u here: 0 at the nape, +-172 at the throat
    g = np.random.default_rng(seed)
    #        away from the neck, height above the seam: outside first, over the edge, then down the inside
    nape = [(.002, -.004), (.020, .000), (.042, -.030), (.060, -.085), (.078, -.128), (.102, -.128), (.118, -.085), (.114, -.030), (.096, .014), (.074, .024), (.058, .006), (.046, -.030), (.036, -.060)]
    side = [(.001, -.004), (.014, .002), (.030, .000), (.044, .002), (.054, .008), (.058, .018), (.056, .030), (.049, .042), (.038, .048), (.026, .045), (.016, .034), (.010, .020), (.007, .008)]
    front = [(.000, -.004), (.007, .002), (.013, .006), (.017, .012), (.020, .018), (.021, .025), (.020, .032), (.017, .037), (.012, .039), (.007, .037), (.003, .030), (.001, .020), (.000, .010)]
    n = len(nape)
    G = np.zeros((n, len(us), 3))
    for j, u in enumerate(us):
        a = abs(u)
        w1, w2 = float(smooth(18, 88, a)), float(smooth(92, 160, a))
        for i in range(n):
            q = np.array(nape[i]) * (1 - w1) + np.array(side[i]) * w1
            q = q * (1 - w2) + np.array(front[i]) * w2
            k = i / (n - 1)
            wob = float(lumps(np.array([[u / 26 + 3, k * 2.2, seed]]), seed)[0])
            fold_ = math.sin(math.pi * min(1, k * 1.2)) * (.0085 * wob * (1 - .5 * w2) + .0050 * math.sin(u * .21 + 3 * wob) * (1 - w1 * .6))
            d = hole.F * math.cos(rad(u + 180)) + vec(1, 0, 0) * math.sin(rad(u + 180))
            base = hole.o + hole.A * S0[j] + d * R0[j]
            out = unit(vec(d[0], d[1], 0))
            G[i, j] = base + out * (q[0] * full + fold_) + vec(0, 0, 1) * (q[1] + fold_ * .5)
    tr = tree_with([ob])                                                     # nothing sinks into the back or the shoulders
    for i in range(1, n):
        for j in range(len(us)):
            p = G[i, j]
            h = tr.find_nearest(Vector(p))
            if h[0] is not None:
                q, m = np.array(h[0]), np.array(h[1])
                m = m if m @ (q - vec(0, 0, 1.25)) > 0 else -m
                e = float((p - q) @ m)
                need = .0040 + .0045 * min(i, 3) / 3
                if e < need and h[3] < .06:
                    G[i, j] = p + m * (need - e)
    for _ in range(2):
        G[1:-1, 1:-1] = (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:] + 4 * G[1:-1, 1:-1]) / 8
    net = Net(G, us, lambda t, u: hole.o + vec(0, .02, -.05), False)
    net.way = 1
    p, nn = net.P(.35, 0), net.N(.35, 0)
    net.way = 1 if nn[1] > 0 or nn[2] < -.5 else -1

    def art(d):
        v = d.y / d.t + .5
        edge = d.path([(-d.w / 2, d.t * .20), (d.w / 2, d.t * .20)])
        for k in (.014, .018):
            d.stitch(np.abs(edge - k), d.x, pitch=.0050, r=.0006)
        d.groove(np.abs(d.x) - .0004, .0012, .0014, .6)
        for s in (-1, 1):
            d.stitch(np.abs(d.x - s * .005), d.y, pitch=.0048, r=.0005)
        d.paint("tone", -(d.y - d.t * .32), .75, .03)                       # deep inside is dark
        for x, y, r in ((.05, 0, .05), (-.12, .02, .05), (.2, -.03, .04)):
            d.stain(x, y, r, .8)
    plate(M, net, (0, 1), (-172, 172), 0, th, mat, "x", bev=.0016, step=.0165, lip=.004, back=True, art=art)
    if cords:
        T = tree_with([ob], M)
        for s, L in ((1, drop[0]), (-1, drop[1])):
            o = net.P(.40, 158 * s) + net.N(.40, 158 * s) * .004
            fr = [o + vec(s * .002, -.006, -.004)]
            pts = []
            for k in np.linspace(0, 1, 9):
                q = vec(o[0] * (1 - .25 * k) + .004 * s * math.sin(k * 5), 0, o[2] - .012 - L * k)
                h = T.ray_cast(Vector(vec(q[0], -.45, q[2])), Vector((0, 1, 0)), .6)
                pts.append((np.array(h[0]) if h[0] is not None else vec(q[0], o[1], q[2])) + vec(0, -.0042, 0))
            tube(M, [o, *fr, *pts], .0026, cords, "DEF-spine.003", 8, 34)
            lathe(M, [(.0020, -.002), (.0034, 0), (.0034, .016), (.0026, .019), (.001, .0195)], pts[-1] + vec(0, 0, .002), (0, 0, -1), tips, "DEF-spine.003", 12)
    return net


def sneakers(M, S, mats, top=.104, upper="canvas", over="suede", foam="foam", lace="lace", sock="sock", swoop=True, rise=.205):
    """Low trainers with a rubber cup sole, overlays, laces tied in a bow, and socks."""
    Ft, A = S["foot"], S["ank"]
    SHN, FT, TO = "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
    B = Mesh()
    grid_tube(B, loft(Ft, -.092, .202, 26, 26), "glove", "x")
    grid_tube(B, loft(A, .055, top, 8, 26), "glove", "x")
    ob = fuse(B, mats, .0078, 3)
    absorb(M, ob, upper, bone_weights([("DEF-shin.L", vec(.120, .008, .36), vec(.126, .014, .140)), ("DEF-foot.L", vec(.126, .014, .105), vec(.131, -.100, .034)), ("DEF-toe.L", vec(.131, -.112, .034), vec(.131, -.20, .034))], 7, .004), True)

    def line(d):
        for k in (.0030, .0058):
            d.rim_stitch(k, pitch=.0040, r=.0005)
        for _ in range(2):
            d.stain(d.rng.uniform(-.4, .4) * d.w, d.rng.uniform(-.4, .1) * d.t, .020, .9)

    def holes(d):
        d.rim_stitch(.0030, pitch=.0040, r=.0005)
    plate(M, Ft, (.128, .198), (-104, 104), -.0010, .0044, over, TO, bev=.0020, step=.016, lip=.005, mirror=True, T0=[(0, .088), (.28, .128), (.5, .142), (.72, .128), (1, .088)], T1=.193, art=lambda d: (line(d), [d.sink(d.disc(x, y, .0016), .0016, .0008) or d.paint("cut", d.disc(x, y, .0014), .8) for x in np.linspace(-.030, .030, 5) for y in (-.004, .006, .016)]))
    plate(M, Ft, (-.086, -.018), (-116, 116), .0004, .0044, over, FT, bev=.0020, step=.016, lip=.005, mirror=True, T0=-.080, T1=[(0, .004), (.35, -.030), (.5, -.040), (.65, -.030), (1, .004)], art=line)
    for s in (-1, 1):
        plate(M, Ft, (-.006, .100), (min(s * 15, s * 56), max(s * 15, s * 56)), .0006, .0038, over, FT, bev=.0016, step=.016, lip=.004, mirror=True, art=holes)
        if swoop:                                                            # a plain pair of slanted bars: nobody's logo
            for k in range(2):
                e = .030 + .022 * k
                plate(M, Ft, (e - .040, e + .034), (min(s * 60, s * 104), max(s * 60, s * 104)), .0006, .0026, foam, FT, bev=.0010, step=.014, lip=.003, mirror=True, T0=[(0, e + .016), (1, e - .024)] if s > 0 else [(0, e - .024), (1, e + .016)],
                      T1=[(0, e + .026), (1, e - .014)] if s > 0 else [(0, e - .014), (1, e + .026)], art=lambda d: d.rim_stitch(.0018, pitch=.0036, r=.0004))
    # tongue, padded collar, heel loop
    plate(M, A, (.074, top + .020), (-26, 26), .0010, .0062, upper, FT, bev=.0026, step=.014, lip=.004, mirror=True, back=True, T1=[(0, top + .010), (.5, top + .022), (1, top + .010)], art=lambda d: (d.rim_stitch(.0040, pitch=.0040, r=.0005), d.paint("trim", d.box(0, d.t * .24, d.w * .52, d.t * .28, 0, .001), 1.0)))
    surf_strap(M, A, [(top - .004 + .007 * math.cos(rad(a)) - .005 * (1 - math.cos(rad(a))) * 0, a) for a in range(28, 333, 16)], .0008, .021, .0068, upper, FT, n=30, mirror=True, art=lambda d: [d.stitch(np.abs(np.abs(d.x) - .0082), d.y, pitch=.0040, r=.0005)])
    p, x, y, nn = on(A, top - .004, 180, .006)
    strap(M, [p - y * .020, p - y * .002 + nn * .004, p + y * .012 + nn * .003, p + y * .012 - nn * .004], [nn, nn, y, -nn], .012, .0020, lace, FT, 14, mirror=True)
    # laces
    rows = [(Ft, .088, 21), (Ft, .068, 21), (Ft, .048, 21), (Ft, .028, 21), (Ft, .008, 22)]
    for i, (s, t, u) in enumerate(rows):
        for sg in (-1, 1):
            q, x, y, n = on(s, t, sg * u, .0046)
            lathe(M, [(.0036, -.001), (.0036, .0008), (.0022, .0012), (.0016, -.0006)], q, n, "steel", FT, 10, True, wear=False, caps=(False, False))
        a, c, m = s.P(t, -u) + s.N(t, -u) * .0058, s.P(t, u) + s.N(t, u) * .0058, s.P(t, 0) + s.N(t, 0) * .0086
        strap(M, [a, m, c], [s.N(t, -u), s.N(t, 0), s.N(t, u)], .0062, .0016, lace, FT, 9, mirror=True)
        if i + 1 < len(rows):
            s2, t2, u2 = rows[i + 1]
            for sg in (-1, 1):
                q, r = s2.P(t2, sg * u2) + s2.N(t2, sg * u2) * .0064, s.P(t, -sg * u) + s.N(t, -sg * u) * .0060
                mm = (s.P((t + t2) / 2, 0) + s.N((t + t2) / 2, 0) * (.0096 + .0010 * sg))
                strap(M, [r, mm, q], [s.N(t, -sg * u), s.N(t, 0), s.N(t2, sg * u2)], .0058, .0014, lace, FT, 9, mirror=True)
    s, t, u = rows[-1]
    o, n0, up = s.P(t, 0) + s.N(t, 0) * .0125, s.N(t, 0), unit(s.P(t + .02, 0) - s.P(t, 0))
    X = unit(np.cross(n0, up))
    blob = [o + n0 * .001]
    lathe(M, [(.0010, -.0035), (.0040, -.0020), (.0044, .0010), (.0010, .0032)], o, n0, lace, FT, 10, True, wear=False)
    for sg in (-1, 1):
        L = [o, o + X * sg * .013 + n0 * .006 + up * .002, o + X * sg * .029 + n0 * .003 + up * .010, o + X * sg * .034 - n0 * .002 + up * .017, o + X * sg * .022 + n0 * .000 + up * .015, o + n0 * .001 + up * .002]
        strap(M, L, [n0, n0, unit(n0 + X * sg), X * sg, -n0 * .4 + up, n0], .0054, .0013, lace, FT, 18, mirror=True)
        E = [o, o + X * sg * .010 + up * .014 + n0 * .004, o + X * sg * .021 + up * .036 - n0 * .001, o + X * sg * .024 + up * .052 - n0 * .004]
        strap(M, E, [n0] * 4, .0052, .0013, lace, FT, 12, mirror=True)
    # socks
    plate(M, A, (top - .016, rise), (-180, 180), .0010, .0026, sock, SHN, bev=.0010, step=.014, lip=.003, mirror=True, back=True, art=ribbing(.0036, .0007))
    # cup sole: foam, a coloured line, treaded rubber
    prof = [(-.099, .020), (-.083, .042), (-.035, .048), (.020, .045), (.08, .052), (.13, .054), (.172, .047), (.200, .031), (.213, .013)]
    ts = [q[0] for q in prof]
    W = lambda t: hermite(ts, [q[1] for q in prof], t) * .95
    cx = lambda t: .128 + .004 * float(smooth(0, .12, t))
    lift = lambda t: .015 * float(smooth(.12, .213, t)) + .003 * float(smooth(-.075, -.099, t))
    for part, secs, mat in ((0, lambda w: [(-w + .004, .009), (-w + .0006, .010), (-w - .0008, .016), (-w, .0215), (-w + .0010, .0222), (-w + .0010, .0236), (-w, .0243), (-w + .0006, .031), (-w + .0036, .0355), (-w + .007, .036), (w - .007, .036), (w - .0036, .0355), (w - .0006, .031), (w, .0243), (w - .0010, .0236), (w - .0010, .0222), (w, .0215), (w + .0008, .016), (w - .0006, .010), (w - .004, .009)], foam),
                            (1, lambda w: [(-w + .005, .0035), (-w + .0005, .0040), (-w, .0060), (-w, .0092), (-w + .004, .0100), (w - .004, .0100), (w, .0092), (w, .0060), (w - .0005, .0040), (w - .005, .0035)], "rubber")):
        rings, ws = [], []
        for i in range(28):
            t = ts[0] + (ts[-1] - ts[0]) * (.5 - .5 * math.cos(math.pi * i / 27))
            hgt = 1 + .22 * float(smooth(-.02, -.08, t)) + .16 * float(smooth(.15, .205, t))
            rings.append([vec(cx(t) + a, -t - .002, (.010 + (z - .010) * hgt if z > .010 else z) + lift(t)) for a, z in secs(W(t))])
            k = float(smooth(.080, .125, t))
            ws.append({FT: 1 - k, TO: k})
        grid_tube(M, rings, mat, "x", (True, True), mirror=True, weights=ws)
    for i in range(20):                                                      # tread
        t = -.086 + i * .0148
        w = W(t) - .005
        for s in (-1, 1):
            c = vec(cx(t) + s * w * .50, -t - .002, .0026 + lift(t))
            a = rad(24 * s)
            box(M, (c, vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0), vec(0, 0, 1)), (w * .86, .0082, .0050), "rubber", TO if t > .1 else FT, .0010, 1, mirror=True)


def bandage(M, A, t0, t1, bone, mat="gauze", mirror=False, turns=7, blood=None, off=.0012, w=.040, seed=3, tail=True, up=90):
    """Gauze wound round an arm, every turn at its own slant; blood has come through on one side. blood: (turn, where across 0-1, size)."""
    g = np.random.default_rng(seed)
    step = (t1 - t0 - w * .6) / max(turns - 1, 1)
    for k in range(turns):
        c, sl = t0 + w * .3 + step * k, (1 if k % 2 else -1) * g.uniform(.004, .010)
        path = [(c + sl * math.sin(rad(360 * i / 18 + 40 * k)), 360 * i / 18 + 25 * k) for i in range(19)]

        def art(d, k=k):
            d.h += (.00030 * np.sin(d.y * 2 * math.pi / .0021) * np.sin(d.x * 2 * math.pi / .0021)).astype(np.float32)
            d.groove(np.abs(d.rim - .0016) - .0002, .0006, .0004, .25)
            for b, at, r in blood or ():
                if abs(k - b) < 1.6:
                    y = (at - .5) * d.t
                    q = np.hypot((d.x - (b - k) * step), (d.y - y) * .9) / r
                    q = q + .16 * np.sin(np.arctan2(d.y - y, d.x) * 5) + .08 * np.sin(np.arctan2(d.y - y, d.x) * 11 + 2)
                    d.m["accent"] = np.maximum(d.m.get("accent", 0), np.clip(1.25 - q, 0, 1).astype(np.float32) * .95)
            d.stain(0, d.rng.uniform(-.4, .4) * d.t, .020, .7)
        surf_strap(M, A, path, off + .0011 * (k % 2) + .0002 * k, w, .0021, mat, bone, n=34, mirror=mirror, art=art)
    if tail:                                                                 # tucked end and a strip of tape
        p, x, y, n = on(A, t1 - w * .55, up, off + .0050)
        d_ = unit(y * .55 + x * .8)
        strap(M, [p - d_ * .024, p, p + d_ * .026 - n * .002], [n, n, n], .017, .0011, "tape", bone, 8, mirror=mirror)
        e = p + x * .010 - y * .012
        strap(M, [e, e + n * .003 - y * .012, e + n * .002 - y * .030 + x * .004, e - y * .046 + x * .010 - n * .001], [n, n, n, n], .022, .0010, mat, bone, 12, mirror=mirror)


def backpack(D, M, obs, T, K_, size=1.0, bottle=True, roll=False, words=None, low=1.030, high=1.440, wide=.150, deep=.115, strap_z=1.235, reach=None, patches=()):
    """Everyday rucksack on both shoulders. K_: material names body, trim, web, zip."""
    body, trim, web, zp = K_
    B = CH_
    yb = max(T.P(z, u)[1] for z in np.linspace(1.12, 1.40, 8) for u in (150, 165, 180, 195, 210)) + .006
    zs = np.linspace(0, 1, 9)
    wd = [.72, .95, 1.0, 1.0, 1.0, .985, .94, .80, .34]
    dp = [.50, .88, 1.0, 1.0, .97, .90, .78, .55, .20]
    H = high - low
    sag = lambda t: -.010 * math.sin(math.pi * t)
    st = [(low + H * t, (0, yb + .024, low + H * t), wide * a * size, .024, deep * b * size - .024 + .001, 3.4 if 0 < i < 8 else 2.4) for i, (t, a, b) in enumerate(zip(zs, wd, dp))]
    base = Limb(st)
    lump = lambda t, u: (.0055 * float(lumps(np.array([[t * 9, math.sin(rad(u)) * 1.7, math.cos(rad(u)) * 1.7]]), 4)[0]) + .0028 * math.sin(t * 95 + 2 * math.sin(rad(u) * 2))) * float(smooth(low, low + .05, t)) * float(smooth(high, high - .05, t)) * float(smooth(40, 85, abs((u + 180) % 360 - 180)))
    pk = Sculpt(base, lump)

    def sheet(d):
        d.h += (.00020 * np.sin(d.x * 2 * math.pi / .0030) * np.sin(d.y * 2 * math.pi / .0030)).astype(np.float32)
        for _ in range(7):
            d.stain(d.rng.uniform(-.5, .5) * d.w, d.rng.uniform(-.5, .2) * d.t, .05, .9)
        d.scuffs(6) if hasattr(d, "scuffs") else None
    grid_tube(M, loft(pk, low, high, 34, 56), body, B)
    plate(M, pk, (low + .006, high - .030), (72, 288), .0006, .0030, body, B, bev=.0012, step=.018, lip=.003, art=sheet)
    plate(M, pk, (low + .004, low + .070), (66, 294), .0030, .0030, trim, B, bev=.0014, step=.018, lip=.004, T1=[(0, low + .055), (.2, low + .072), (.8, low + .072), (1, low + .055)], art=lambda d: (d.rim_stitch(.0040, pitch=.0046, r=.0005), d.rim_stitch(.0080, pitch=.0046, r=.0005)))
    # the big zip arches over the top
    way = [(low + .16, 100), (low + H * .62, 104), (high - .055, 116), (high - .034, 140), (high - .029, 180), (high - .034, 220), (high - .055, 244), (low + H * .62, 256), (low + .16, 260)]
    surf_strap(M, pk, way, .0040, .021, .0024, zp, B, 70, art=lambda d: [d.stitch(np.abs(np.abs(d.x) - .0080), d.y, pitch=.0046, r=.0005)] + [d.raise_(np.maximum(np.abs(d.x) - .0036, np.abs((d.y / .0036) % 1 - .5) * .0036 - .0010), .0013, .0006), d.paint("trim", np.maximum(np.abs(d.x) - .0036, np.abs((d.y / .0036) % 1 - .5) * .0036 - .0010), 1.0)])
    for t, u in ((high - .040, 158), (low + H * .55, 257)):
        q, x, y, n = on(pk, t, u, .0072)
        box(M, (q, x, y, n), (.012, .015, .0050), "steel", B, .0014, 1)
        tube(M, [q + n * .002, q + n * .006 - y * .012, q + n * .003 - y * .030], .0016, "cord", B, 6, 8)
        tube(M, [q + n * .003 - y * .028, q + n * .002 - y * .046], .0030, "rubber", B, 8, 5)
    # front pocket, bulging
    zf0, zf1 = low + .036, low + H * .52
    fy = float(base.P(low + .10, 180)[1])
    fst = [(z, (0, fy - .006, z), wide * .74 * a * size, .010, .046 * b, 3.2) for z, a, b in ((zf0, .80, .30), (zf0 + .012, .97, .82), (zf0 + .05, 1.0, 1.0), ((zf0 + zf1) / 2, 1.0, .98), (zf1 - .045, .99, .80), (zf1 - .012, .93, .50), (zf1, .74, .18))]
    fp = Sculpt(Limb(fst), lambda t, u: .0042 * float(lumps(np.array([[t * 11 + 5, math.sin(rad(u)) * 1.5, 2.0]]), 6)[0]) * float(smooth(zf0, zf0 + .03, t)) * float(smooth(zf1, zf1 - .03, t)))
    grid_tube(M, loft(fp, zf0, zf1, 18, 44), body, B)

    def front(d):
        sheet(d)
        d.rim_stitch(.0050, pitch=.0046, r=.0005)
        for t, x, y, s_ in words or ():
            d.text(t, x, y, s_, 0, "decal", .16)
        for x, y, w, h, nm, tu in patches:                                   # sewn or ironed on
            q = d.box(x, y, w, h, tu, .003)
            d.raise_(q, .0012, .0008), d.paint(nm, q, 1.0), d.stitch(np.abs(q + .0022), d.x + d.y, pitch=.0036, r=.0004)
    plate(M, fp, (zf0 + .010, zf1 - .020), (100, 260), .0006, .0026, body, B, bev=.0012, step=.016, lip=.003, art=front)
    surf_strap(M, fp, [(zf1 - .030, a) for a in range(96, 265, 12)], .0032, .019, .0022, zp, B, 34, art=lambda d: [d.raise_(np.maximum(np.abs(d.x) - .0034, np.abs((d.y / .0036) % 1 - .5) * .0036 - .0010), .0013, .0006), d.paint("trim", np.maximum(np.abs(d.x) - .0034, np.abs((d.y / .0036) % 1 - .5) * .0036 - .0010), 1.0)])
    q, x, y, n = on(fp, zf1 - .030, 205, .0060)
    box(M, (q, x, y, n), (.014, .011, .0046), "steel", B, .0012, 1)
    tube(M, [q + n * .003 + x * .004, q + n * .005 + x * .016 - y * .004, q + n * .002 + x * .030 - y * .012], .0015, "cord", B, 6, 8)
    # side pocket with a bottle, compression straps, grab handle
    for s in (1, -1):
        c = 180 - 92 * s
        surf_strap(M, pk, [(low + .118, c - 30 + 7.5 * i) for i in range(9)], .0046, .014, .0030, web, B, 18)
        plate(M, pk, (low + .012, low + .118), (c - 32, c + 32), .0044, .0024, "net", B, bev=.0010, step=.018, lip=.003, art=lambda d: (d.rim_stitch(.0030, pitch=.0046, r=.0005), d.h.__iadd__((.0007 * np.abs(np.sin(d.x * math.pi / .0042 + d.y * math.pi / .0042) * np.sin(d.x * math.pi / .0042 - d.y * math.pi / .0042))).astype(np.float32))), h=lambda a, b: (.022 if bottle and s > 0 else .004) * math.sin(math.pi * b) ** .8)
        surf_strap(M, pk, [(low + H * .60, c - 34 + 8.5 * i) for i in range(9)], .0050, .015, .0026, web, B, 18)
        q, x, y, n = on(pk, low + H * .60, c + 12 * s, .0080)
        box(M, (q, x, y, n), (.026, .021, .0060), "dark", B, .0016, 1)
    if bottle:
        q, x, y, n = on(pk, low + .110, 88, .018)
        lathe(M, [(.026, -.082), (.0315, -.078), (.0325, -.070), (.0325, .040), (.0300, .056), (.0170, .070), (.0155, .076), (.0155, .080)], q, y, "bottle", B, 24)
        lathe(M, [(.0175, .078), (.0185, .080), (.0185, .100), (.0165, .103), (.001, .104)], q, y, "dark", B, 20)
    h0 = [base.P(high - .020, 0) + vec(x_, .006, 0) for x_ in (.040, -.040)]
    strap(M, [h0[0] + vec(0, 0, -.012), h0[0] + vec(-.002, .002, .030), (h0[0] + h0[1]) / 2 + vec(0, .004, .046), h0[1] + vec(.002, .002, .030), h0[1] + vec(0, 0, -.012)], [vec(1, 0, 0), unit(vec(1, 0, 1)), vec(0, 0, 1), unit(vec(-1, 0, 1)), vec(-1, 0, 0)], .022, .0036, web, B, 26, art=art_web)
    # shoulder straps: padded over the top, webbing back under the arms
    tr = tree_with(obs)
    for s in (1, -1):
        c = vec(s * .100, .020, 1.330)
        P, N = wrap_path(tr, c, [unit(vec(s * .10 + s * .06 * math.sin(rad(max(q, 0))), -math.cos(rad(q)), math.sin(rad(q)))) for q in np.linspace(-34, 158, 31)], .0045, .45)
        strap(M, P, N, .056, .0120, body, "x", 40, art=lambda d: [d.stitch(np.abs(np.abs(d.x) - .0225), d.y, pitch=.0048, r=.0006), d.groove(np.abs(np.abs(d.x) - .0195) - .0002, .0010, .0012, .4)] + [d.stain(0, y_ * d.t, .03, .8) for y_ in (-.3, .1, .35)])
        strap(M, [p + unit(q) * .0118 for p, q in zip(P[2:20], N[2:20])], N[2:20], .024, .0022, web, "x", 34, art=art_web)
        q0, n0 = P[0], N[0]
        t = unit(P[0] - P[2])
        box(M, (q0 + t * .008 + n0 * .006, np.cross(t, n0), t, n0), (.034, .026, .0090), "dark", CH_, .0022, 1)
        end = base.P(low + .040, 180 - 118 * s) if False else vec(s * wide * .86 * size, yb + .030, low + .040)
        u0 = math.degrees(math.atan2(q0[0], -(q0[1] - T.C(q0[2], 0)[1])))
        k_ = np.linspace(0, 1, 9)
        run_ = [T.P(q0[2] + (low + .060 - q0[2]) * k ** .85, u0 + (s * 128 - u0) * k) + T.N(q0[2] + (low + .060 - q0[2]) * k ** .85, u0 + (s * 128 - u0) * k) * .0070 for k in k_]
        nn_ = [T.N(q0[2] + (low + .060 - q0[2]) * k ** .85, u0 + (s * 128 - u0) * k) for k in k_]
        strap(M, [q0 + t * .006 + n0 * .006] + run_[1:] + [end], [n0] + nn_[1:] + [unit(vec(s, .3, 0))], .022, .0024, web, "x", 38, art=art_web)
        e = [q0 + t * .016 + n0 * .010, q0 + t * .050 + n0 * .010, q0 + t * .095 + n0 * .006 + vec(0, 0, -.01)]
        strap(M, e, [n0] * 3, .020, .0018, web, CH_, 12, art=art_web)
    return pk


def dusty_hair(L, s, style):
    style(L, s)


def civil_dresser(who, look, iris, cloths, bare, **colours):
    """Dresser with the cupboard everybody here shares."""
    skin = look["tone"]
    base = {
        "foam": (cloth_of((.52, .50, .455), (.66, .64, .59), soil=1.0, ash=.5, oil=(.120, .100, .078)), dict(weave=0, shine=.22)),
        "lace": (cloth_of((.54, .53, .50), (.66, .65, .62), ash=.4), dict(weave=1.2)),
        "sock": (cloth_of((.46, .46, .44), (.58, .58, .56), ash=.4), dict(weave=1.2)),
        "gauze": (cloth_of((.62, .60, .55), (.74, .72, .67), band=((.170, .012, .010), (.255, .022, .016)), soil=.7, ash=.35, oil=(.200, .160, .110), lift=1.2), dict(weave=1.6)),
        "tape": (cloth_of((.66, .65, .61), (.74, .73, .69), ash=.2), dict(weave=.3, shine=.2)),
        "net": (cloth_of((.020, .021, .023), (.040, .041, .044)), dict(weave=2.4)),
        "zip": (cloth_of((.022, .023, .025), (.036, .037, .040), trim=((.30, .30, .30), (.42, .42, .42)), ash=.4), dict(weave=1.0)),
        "web": (cloth_of((.026, .027, .030), (.046, .047, .051), thread=(.12, .12, .125)), dict(weave=1.9)),
        "bottle": (cloth_of((.040, .150, .215), (.050, .190, .270), ash=.6), dict(weave=0, shine=.55)),
    }
    base.update(cloths)
    return Dresser(who, look, iris, base, bare, **colours)
