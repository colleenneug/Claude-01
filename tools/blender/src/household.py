# ============================================================================
#  HOUSEHOLD - kitchens, bathrooms, desks and tables: glazed ceramic, mirror,
#  chrome, brushed steel, stone tops, painted cupboards, taps, chairs, food,
#  clothes on hangers. Everything in real metres, placed with frames (place).
# ============================================================================
def sub(q, a=0, b=0, c=0, yaw=0, pitch=0, roll=0):
    """A frame standing in another frame: moved by (right, front, up), then turned like turn()."""
    X, F, Z = q.X, q.F, q.Z
    p = np.array(q(a, b, c), float)
    u, v, w = rad(yaw), rad(pitch), rad(roll)
    X, F = X * math.cos(u) + F * math.sin(u), F * math.cos(u) - X * math.sin(u)
    F, Z = F * math.cos(v) + Z * math.sin(v), Z * math.cos(v) - F * math.sin(v)
    X, Z = X * math.cos(w) + Z * math.sin(w), Z * math.cos(w) - X * math.sin(w)

    def f(a, b, c):
        d = X * a + F * b + Z * c
        return tuple(p + vec(d[0], -d[1], d[2]))
    f.X, f.F, f.Z = X, F, Z
    return f


def bx(M, q, a, b, c, w, l, h, mat, bev=.004, seg=1, bone=RT, taper=(1, 1)):
    """Bevelled block round its middle (a, b, c) in frame q: w across, l front to back, h high."""
    box(M, (g3(*q(a, b, c)), q.X, q.F, q.Z), (w * K, l * K, h * K), mat, bone, bev * K, seg, taper)


def sheet(M, S, q, a, b, c, w, h, mat, art=None, look="front", th=.003, bev=.0008, step=.3, lip=.004, bone=RT, seed=None):
    """Flat panel with a picture on it, in frame q."""
    r, u = dict(front=(q.X, q.Z), back=(-q.X, q.Z), up=(q.X, -q.F), right=(-q.F, q.Z), left=(q.F, q.Z))[look]
    return face(M, S, g3(*q(a, b, c)), r, u, w * K, h * K, mat, art or plain(), th * K, 0, 0, bone, bev * K, step * K, lip * K, False, seed)


def pipe(M, q, pts, r, mat, seg=10, bend=0.0, bone=RT, ends=(True, True)):
    run(M, [q(*p) for p in pts], r, mat, seg, bend, bone, ends=ends)


def tub(M, q, rings, mat, bone=RT, n=8, floor=True, under=False):
    """Seamless cast or pressed shape: up the outside, over the rim, down to the floor.
    rings: rounded rectangles (w, l, corner radius, height, right, front) in frame q."""
    R = []
    for g in rings:
        w, l, r, z = g[:4]
        dx, dy = (tuple(g[4:]) + (0, 0))[:2]
        R.append([np.array(g3(*q(a + dx, b + dy, z))) for a, b in rounded(w, l, min(r, w / 2 - .0004, l / 2 - .0004), n)][::-1])
    grid_tube(M, R, mat, bone, (under, floor), drawn=True)


def hollow(w, l, r, z, depth, fw, fl, fr, n=9, sq=.42, dx=0, dy=0, fx=0, fy=0):
    """Rings of a basin from its rim (w x l) down to its floor (fw x fl): steep walls that turn softly into the bottom."""
    out = []
    for k in range(n + 1):
        a = k / n * math.pi / 2
        s, d = math.cos(a) ** (2 * sq), math.sin(a) ** (2 * sq * .95)
        out.append((fw + (w - fw) * s, fl + (l - fl) * s, fr + (r - fr) * s, z - depth * d, dx + (fx - dx) * (1 - s), dy + (fy - dy) * (1 - s)))
    return out


# ---------------------------------------------------------------- materials ---
def tinted(name, a, b, rough=.5, size=14, bump=.0003, fleck=None, metal=0.0, grain=None, dirt=.8):
    """Any plain stuff: fruit, soap, plastic, food. a, b: its two shades; fleck: (colour, share); grain: stretch of the pattern."""
    def make(G):
        def fn(N):
            c = _Ch(N)
            n1, n2 = N.noise(size, 5, .6, N.coords(grain) if grain else None), N.noise(size * 9, 4, .6)
            col = N.mix(N.step(.30, .70, n1), a, b)
            if fleck:
                e = .74 - .24 * fleck[1]
                col = N.mix(N.step(e, e + .05, N.noise(size * 5, 3, .7)), col, fleck[0])
            col = N.mix(c.accent, col, N.mix(n1, *G["accent"]))
            col = N.mix(c.decal, col, G["mark"])
            col = N.mix(N.mul(N.attr("wear"), .30), col, tuple(min(1, q * 1.5 + .03) for q in b))
            col, r = weather(N, c, col, N.add(rough - .05, N.mul(n2, .12)), G, dirt)
            return dict(color=col, rough=r, metal=metal, height=N.add(N.mul(c.H, .001), N.mul(n2, bump)), round=.0010)
        return fn
    NATURE[name] = make


def _glaze(G):
    """Glazed ceramic and enamel: glassy, with limescale where water dries."""
    def fn(N):
        c = _Ch(N)
        n1, n2 = N.noise(5, 5, .6), N.noise(34, 5, .65)
        col = N.mix(n1, *G["glazec"])
        col = N.mix(c.accent, col, G["accent"][0])
        col = N.mix(c.decal, col, G["mark"])
        lime = N.mul(N.step(.50, .74, n1), N.step(.40, .62, n2))
        col = N.mix(N.mul(lime, .30), col, (.60, .57, .49))
        col, r = weather(N, c, col, N.add(.07, N.mul(lime, .35)), G, .55)
        return dict(color=col, rough=r, metal=0.0, height=N.add(N.mul(c.H, .001), N.mul(N.noise(12, 2), .0002)), round=.0020)
    return fn


def _mirror(G):
    """Mirror glass for games: silvery even where nothing is there to be reflected, soft slanting streaks, smears near the edges."""
    def fn(N):
        c = _Ch(N)
        x = N.xyz()
        n1, n2 = N.noise(5, 5, .6), N.noise(34, 5, .65)
        w = N.math("SINE", N.add(N.mul(N.add(x[0], N.mul(x[2], .62)), 5.2), N.mul(n1, .8)))
        w2 = N.math("SINE", N.add(N.mul(N.add(x[0], N.mul(x[2], .62)), 13.0), 1.0))
        col = N.mix(N.step(-.55, .95, N.add(w, N.mul(w2, .35))), (.405, .470, .500), (.720, .775, .790))
        smear = N.mul(c.stain, N.step(.35, .70, n2))
        col = N.mix(N.mul(smear, .35), col, (.52, .53, .51))
        cut = N.step(.15, .8, c.cut)
        col = N.mix(N.mul(cut, .9), col, (.80, .83, .84))
        r = N.lerp(N.mul(smear, .8), .13, .45)
        return dict(color=col, rough=N.lerp(cut, r, .30), metal=.50, height=N.mul(c.H, .001), round=.0008)
    return fn


def _chrome(G):
    def fn(N):
        c = _Ch(N)
        n1, n2 = N.noise(16, 6, .7), N.noise(120, 4, .7)
        spots = N.mul(N.step(.54, .70, n1), N.step(.44, .60, n2))
        col = N.mix(N.mul(spots, .5), (.64, .65, .67), (.46, .45, .42))
        dull = N.mul(N.step(.92, .40, N.ao(.020)), .55)
        col = N.mix(dull, col, (.16, .15, .13))
        return dict(color=col, rough=N.add(.07, N.add(N.mul(spots, .30), N.mul(dull, .30))), metal=N.sub(1.0, N.mul(dull, .4)), height=N.mul(c.H, .001), round=.0010)
    return fn


def _inox(G, up=True):
    """Brushed stainless steel; up: which way the brushing runs. Only half metal, so that it still reads as steel where a game has nothing to reflect."""
    def fn(N):
        c = _Ch(N)
        s = (330, 330, 2.2) if up else (2.2, 330, 330)
        b, n1, n2 = N.noise(1, 5, .62, N.coords(s)), N.noise(5, 6, .62), N.noise(46, 5, .7)
        a, k = G["inoxc"]
        col = N.mix(b, a, k)
        film = N.math("ADD", N.mul(N.step(.50, .78, n1), .35), N.mul(N.mx(c.scuff, c.stain), .55), clamp=True)
        col = N.mix(N.mul(film, .45), col, (.30, .285, .26))
        col = N.mix(c.decal, col, G["mark"])
        col = N.mix(N.mul(N.attr("wear"), .5), col, (.66, .66, .66))
        d = N.mul(N.step(.90, .40, N.ao(.030)), .6)
        col = N.mix(N.mx(d, N.mul(c.cut, .9)), col, (.020, .020, .021))
        return dict(color=col, rough=N.add(N.add(.30, N.mul(b, .16)), N.mul(N.add(film, d), N.add(.08, N.mul(n2, .18)))), metal=N.mul(.52, N.sub(1.0, N.mul(N.mx(d, c.cut), .7))), height=N.add(N.mul(c.H, .001), N.mul(b, .00010)), round=.0012)
    return fn


def _worktop(G):
    """Polished stone: clouds, dark and pale grains, a few thin veins, rings left by cups."""
    def fn(N):
        c = _Ch(N)
        a, b, k = G["stonec"]
        n1, g1, g2 = N.noise(5, 7, .66), N.noise(230, 3, .75), N.noise(95, 5, .78)
        col = N.mix(N.step(.30, .70, n1), a, b)
        col = N.mix(N.mul(N.step(.54, .64, g1), .65), col, k)
        col = N.mix(N.mul(N.step(.56, .68, g2), .55), col, tuple(min(1, q * 1.65) for q in b))
        v = N.math("ABSOLUTE", N.sub(N.noise(3.1, 7, .60, dist=.8), .5))
        col = N.mix(N.mul(N.step(.016, .002, v), .42), col, tuple(min(1, q * 1.8) for q in b))
        col = N.mix(N.mul(N.attr("wear"), .35), col, tuple(min(1, q * 1.5) for q in b))
        film = N.mul(N.step(.50, .74, N.noise(9, 6, .65)), .5)
        col, r = weather(N, c, col, N.add(.16, N.mul(film, .28)), G, .8)
        return dict(color=col, rough=r, metal=0.0, height=N.add(N.mul(c.H, .001), N.mul(g2, .00008)), round=.0020)
    return fn


def _cupboard(G):
    """Satin paint on board: grey round the handles, rubbed corners down to primer and board."""
    def fn(N):
        c = _Ch(N)
        n1, n2 = N.noise(7, 6, .62), N.noise(52, 5, .7)
        col = N.mix(n1, *G["cupc"])
        col = N.mix(N.mul(c.tone, .22), col, tuple(q * .80 for q in G["cupc"][1]))
        col = N.mix(c.accent, col, N.mix(n1, *G["accent"]))
        col = N.mix(c.decal, col, G["mark"])
        chip = N.mul(N.attr("wear"), N.step(.53, .60, n2))
        col = N.mix(chip, col, (.33, .235, .145))
        film = N.mul(N.step(.50, .76, n1), .35)
        col, r = weather(N, c, col, N.add(.32, N.mul(film, .5)), G, .75)
        return dict(color=col, rough=N.lerp(chip, r, .85), metal=0.0, height=N.add(N.add(N.mul(c.H, .001), N.mul(chip, -.0008)), N.mul(N.noise(170, 3), .00012)), round=.0016)
    return fn


def _glowing(name, col, em, power=1.0, dim=None):
    """Surface that sits in light: painted plastic with a little of its own glow (the inside of a fridge)."""
    def make(G):
        def fn(N):
            c = _Ch(N)
            n1 = N.noise(6, 4)
            ao = N.step(.05, .95, N.ao(.20))
            return dict(color=N.mix(n1, col, tuple(q * .92 for q in col)), rough=.35, metal=0.0, height=N.mul(c.H, .001), emit=N.mix(ao, tuple(q * .25 for q in em), em), power=power, round=.0015)
        return fn
    NATURE[name] = make


YARD.update(glazec=((.72, .72, .70), (.66, .66, .63)), inoxc=((.440, .455, .470), (.600, .615, .630)), stonec=((.200, .200, .200), (.275, .272, .265), (.070, .070, .072)), cupc=((.66, .645, .605), (.60, .585, .545)))
NATURE.update(porcelain=_glaze, mirror=_mirror, chrome=_chrome, inox=_inox, inox_x=lambda G: _inox(G, False), stonetop=_worktop, cupboard=_cupboard)
NATURE["wood_y"] = lambda G: _wood(G, 1)
for n_, a_ in (("pale_x", 0), ("pale_y", 1), ("pale_z", 2)):
    NATURE[n_] = lambda G, a=a_: _wood({**G, "woodc": G.get("palec", ((.46, .335, .205), (.56, .425, .275), (.33, .225, .125)))}, a)


# ------------------------------------------------------------ kitchen & bath ---
def mixer(M, q, h=.17, reach=.15, mat="chrome", tall=False, r=.021, on=0):
    """Single-lever tap: q stands on the counter, the spout points to the front. tall: a swan neck."""
    o = lambda c: q(0, 0, c)
    turnpart(M, [(0, 0), (r * 1.45, 0), (r * 1.45, .004), (r * 1.12, .010), (r, .016), (r, h * .62), (r * 1.05, h * .64), (r * 1.05, h * .68), (r * .96, h * .72), (r * .60, h * .79), (0, h * .80)], o(0), q.Z, mat, 28)
    if tall:
        P = [(0, 0, h * .5), (0, 0, h * 1.05)] + [(0, reach / 2 - reach / 2 * math.cos(t), h * 1.05 + reach * .52 * math.sin(t)) for t in np.linspace(.2, math.pi, 13)] + [(0, reach, h * .92)]
        pipe(M, q, P, .0115, mat, 16)
        turnpart(M, [(.0118, 0), (.0150, .003), (.0150, .026), (.0118, .030)], q(0, reach, h * .92), -q.Z, mat, 20)
        turnpart(M, [(.011, .0305), (0, .0305)], q(0, reach, h * .92), -q.Z, "dark", 16, wear=False)
        l = sub(q, r * .9, 0, h * .42, 90 + on)
        pipe(M, l, [(0, 0, 0), (0, .001, 0)], .001, mat, 6)
        turnpart(M, [(.012, 0), (.012, .022), (.009, .026), (0, .027)], q(r * .8, 0, h * .42), q.X, mat, 20)
        pipe(M, q, [(r * .8 + .016, 0, h * .42), (r * .8 + .022, .010, h * .42 + .050), (r * .8 + .030, .016, h * .42 + .085)], lambda k: .0060 - .0018 * k, mat, 10)
    else:
        S_ = [(.030, .030), (.032, .028), (.034, .024), (.034, .020), (.032, .017)]
        R = []
        for i, k in enumerate(np.linspace(0, 1, 11)):
            w, t = np.interp(k, np.linspace(0, 1, 5), [v[0] for v in S_]), np.interp(k, np.linspace(0, 1, 5), [v[1] for v in S_])
            y, z = k * reach, h * .46 + .030 * math.sin(k * 2.3) - .006 * k
            tl = rad(6 - 34 * k)
            R.append([np.array(g3(*q(a, y - b * math.sin(tl), z + b * math.cos(tl)))) for a, b in rounded(w, t, .0085, 3)])
        grid_tube(M, R, mat, RT)
        turnpart(M, [(.0100, 0), (.0100, .010), (.0085, .0105), (0, .009)], q(0, reach - .014, h * .46 + .008), -q.Z, mat, 18)
        l = sub(q, 0, 0, h * .77, on, 13)
        turnpart(M, [(0, 0), (r * .98, 0), (r * 1.02, .003), (r * .98, .018), (r * .70, .025), (0, .027)], l(0, 0, 0), l.Z, mat, 26)
        R = [[np.array(g3(*l(a, .006 + k * .088, .014 + .010 * k * k + b))) for a, b in rounded(.017 + .008 * k, .008 - .003 * k, .0022, 3)] for k in np.linspace(0, 1, 7)]
        grid_tube(M, R, mat, RT)


def plughole(M, q, r=.022, mat="chrome", plug=True):
    turnpart(M, [(0, .0004), (r * .62, .0004), (r * .72, .0016), (r * .95, .0030), (r, .0010), (r, 0)], q(0, 0, 0), q.Z, mat, 26)
    if plug:
        turnpart(M, [(r * .60, .001), (r * .62, .006), (r * .50, .0085), (0, .0095)], q(0, 0, 0), q.Z, mat, 24)


def bar_handle(M, q, L=.16, mat="inox_x", up=False, r=.0055, out=.030):
    """Slim bar handle on two posts, middle at q, standing off to the front."""
    d = (lambda t: (0, t)) if up else (lambda t: (t, 0))
    a, b = d(-L / 2), d(L / 2)
    pipe(M, q, [(a[0], out, a[1]), (b[0], out, b[1])], r, mat, 12)
    for s in (-.36, .36):
        c = d(L * s)
        pipe(M, q, [(c[0], -.001, c[1]), (c[0], out, c[1])], r * .75, mat, 8, ends=(False, False))


def shaker(M, S, q, w, h, mat="cupboard", fr=.062, th=.021, handle=None, hmat="inox_x", seed=1, inner=None):
    """Framed cupboard door or drawer front: q = middle of its back face, front to the viewer.
    handle: (kind, right, up), kind "bar", "up" (upright bar), "knob" or "cup"."""
    e = .0045
    for s in (-1, 1):
        bx(M, q, s * (w / 2 - fr / 2), th / 2, 0, fr, th, h, mat, .0028, 2)
        bx(M, q, 0, th / 2 - .0002, s * (h / 2 - fr / 2), w - 2 * fr + .0006, th - .0008, fr, mat, .0028, 2)
    art = plain(None, 0, 0, 0, 2, inner)
    sheet(M, S, q, 0, .003, 0, w - 2 * fr + e, h - 2 * fr + e, mat, art, "front", th * .42, .0010, .25, .006, seed=seed)
    bx(M, q, 0, .002, 0, w - .008, .003, h - .008, mat, .0008)
    if handle:
        k, a, c = handle
        o = sub(q, a, th, c)
        if k == "bar":
            bar_handle(M, o, .15, hmat)
        elif k == "up":
            bar_handle(M, o, .15, hmat, True)
        elif k == "knob":
            turnpart(M, [(.0075, 0), (.0060, .010), (.0135, .018), (.0155, .024), (.0125, .029), (0, .031)], o(0, 0, 0), q.F, hmat, 22)
        else:                                                                 # cup pull: half a shell
            R = [[np.array(g3(*o(.044 * math.cos(t) * s, .003 + .024 * math.sin(p_) , .017 * math.sin(t) * s + .004))) for t in np.linspace(0, math.pi, 13)] for s, p_ in zip(np.linspace(1.0, .10, 7), np.linspace(0, math.pi / 2, 7))]
            _strip(M, R, hmat, .0014)
            bx(M, o, 0, .0012, .005, .100, .0024, .040, hmat, .001)


def _strip(M, R, mat, th=.002, bone=RT):
    """Open sheet through rows of points (already on the bench), with thickness."""
    n, m = len(R), len(R[0])
    pts = [tuple(np.array((p[0], -p[1], p[2])) / K) for r in R for p in r]
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
    flat = [(j * .006, i * .006) for i in range(n) for j in range(m)]
    cloth_part(M, pts, F, flat, mat, th, bone)


def kettle(M, S, q, body="inox", trim="black_"):
    """Electric kettle on its base, spout to the left."""
    turnpart(M, [(0, 0), (.088, 0), (.092, .003), (.092, .014), (.086, .018), (0, .018)], q(0, 0, 0), q.Z, trim, 30)
    turnpart(M, [(0, .019), (.082, .019), (.084, .022), (.084, .034), (.080, .037)], q(0, 0, 0), q.Z, trim, 30)
    turnpart(M, [(.0815, .036), (.083, .045), (.081, .090), (.074, .140), (.064, .172), (.0615, .180), (.0585, .183)], q(0, 0, 0), q.Z, body, 34, caps=(False, False))
    turnpart(M, [(.0600, .181), (.052, .190), (.030, .196), (.012, .197), (0, .197)], q(0, 0, 0), q.Z, trim, 30)
    turnpart(M, [(.010, .196), (.008, .202), (.013, .208), (.013, .214), (0, .216)], q(0, 0, 0), q.Z, trim, 16)
    R = []                                                                    # pouring lip
    for k, (x, z, w, t) in enumerate(((-.052, .128, .046, .060), (-.070, .146, .040, .046), (-.088, .164, .030, .030), (-.101, .177, .021, .017))):
        R.append([np.array(g3(*q(x + b * .55, a, z - b * .55))) for a, b in rounded(w, t, min(w, t) * .45, 3)])
    grid_tube(M, R, body, RT)
    P = [(.058, 0, .176), (.092, 0, .184), (.120, 0, .172), (.128, 0, .140), (.124, 0, .090), (.112, 0, .052), (.080, 0, .044)]
    path = [g3(*p) for p in [q(*p) for p in P]]
    path = fillet(path, .030 * K)
    grid_tube(M, rings_along(path, lambda i: [(a * K, b * K) for a, b in rounded(.026, .017, .0065, 3)]), trim, RT)
    bx(M, q, .118, 0, .176, .020, .012, .006, "red_", .001)
    sheet(M, S, q, .0, .0790, .092, .020, .070, "tinted_glass", lambda d: [d.paint("decal", d.box(-.004 * K, (-.028 + .011 * i) * K, .008 * K, .0012 * K), .9) for i in range(6)], "front", .003, .0008)


def board(M, S, q, w=.40, l=.26, mat="wood", th=.022, hole=True):
    """Chopping board with knife marks and a hole to hang it by."""
    def art(d):
        g = d.rng.uniform
        for _ in range(26):
            a, x, y, L = g(-.5, .5) + (1.5 if g(0, 1) < .3 else 0), g(-.32, .30) * w * K, g(-.34, .34) * l * K, g(.02, .09) * K
            v = (math.cos(a) * L, math.sin(a) * L)
            d.sink(d.path([(x - v[0], y - v[1]), (x + v[0], y + v[1])]) - .0004 * K, .0005, .0004)
        d.stain(-.10 * w * K, .1 * l * K, .06 * K, .5)
        if hole:
            d.sink(d.disc(w * .43 * K, 0, .012 * K), .02, .001)
            d.paint("cut", d.disc(w * .43 * K, 0, .0115 * K), .95)
        d.groove(np.abs(d.rim - .012 * K), .005 * K, .0016, .35)
    bx(M, q, 0, 0, th / 2 - .001, w, l, th - .002, mat, .006, 3)
    sheet(M, S, q, 0, 0, th - .003, w - .010, l - .010, mat, art, "up", .0032, .0012, .2, .003)


def knife(M, q, L=.30, mat="inox_x", grip="black_"):
    """Kitchen knife lying on its side along the frame's right."""
    b = L * .60
    prism(M, [(0, -.004), (b * .75, -.004), (b * .93, .008), (b, .024), (0, .024 + .012), (-.004, .030)][::1], q.X, q.F, .0022, q(0, 0, .001), mat, .0004)
    grid_tube(M, [[np.array(g3(*q(-.002 - k * L * .38, .016 + .003 * math.sin(k * 5) + a, .0085 + c))) for a, c in rounded(.024 + .005 * math.sin(k * 6 + 1), .015, .006, 3)] for k in np.linspace(0, 1, 8)], grip, RT)
    for k in (.2, .5, .8):
        turnpart(M, [(.0030, 0), (.0026, .0006), (0, .0007)], q(-.002 - k * L * .38, .016 + .003 * math.sin(k * 5), .0162), q.Z, "steel", 10)


# --------------------------------------------------------------------- table ---
def plate_of(M, q, r=.13, mat="porcelain"):
    turnpart(M, [(0, .004), (r * .56, .004), (r * .60, 0), (r * .64, .004), (r * .80, .011), (r * .985, .019), (r, .0205), (r * .985, .0225), (r * .80, .0145), (r * .66, .0085), (r * .58, .0075), (0, .0078)], q(0, 0, 0), q.Z, mat, 40, caps=(False, False))


def bowl_of(M, q, r=.080, h=.060, mat="porcelain"):
    turnpart(M, [(0, .003), (r * .46, .003), (r * .48, 0), (r * .52, 0), (r * .54, .005), (r * .80, h * .42), (r * .97, h * .92), (r, h), (r * .965, h * 1.01), (r * .93, h * .90), (r * .74, h * .42), (r * .44, h * .15), (0, h * .12)], q(0, 0, 0), q.Z, mat, 38, caps=(False, False))


def cutlery(M, q, kind="fork", mat="chrome", L=.195):
    """Lies along the frame's front, handle toward the viewer."""
    st = [(-.5, .0050), (-.42, .0095), (-.25, .0060), (.05, .0032), (.14, .0040)]
    P = [(w, k * L) for k, w in st]
    if kind == "knife":
        out = [(.0095, -.5 * L), (.0095, .0), (.0100, .30 * L), (.0085, .44 * L), (.0020, .5 * L), (-.0055, .5 * L), (-.0060, 0), (-.0075, -.5 * L)]
        prism(M, [(-b, -a) for a, b in [(y, x) for x, y in out]][::-1], q.F * -1, q.X * -1, .0022, q(0, 0, .0004), mat, .0006)
        return
    ring = lambda y, w, t, z: [np.array(g3(*q(a, y * L, z + b))) for a, b in rounded(w * 2, t, t * .45, 2)]
    z = lambda y: .0022 + .012 * max(0, y - .02) * (1.6 - 3.0 * max(0, y - .2)) + .010 * max(0, .1 - abs(y + .2)) * .6
    if kind == "spoon":
        grid_tube(M, [ring(y, w, .0024, z(y)) for y, w in st], mat, RT)
        o = sub(q, 0, .335 * L, z(.2) + .001)
        R = [[np.array(g3(*o(.0205 * s * math.sin(t), .0320 * s * math.cos(t), h))) for t in np.linspace(0, 2 * math.pi, 25)[:-1]] for s, h in ((.02, -.0046), (.55, -.0034), (.85, -.0006), (1.0, .0022), (.955, .0024), (.80, .0002), (.52, -.0024), (.02, -.0034))]
        grid_tube(M, R, mat, RT)
        return
    grid_tube(M, [ring(y, w, .0024, z(y)) for y, w in st] + [ring(y, w, .0022, z(y)) for y, w in ((.19, .0105), (.23, .0125), (.27, .0125))], mat, RT)
    for i in range(4):
        x = (i - 1.5) * .0068
        pipe(M, q, [(x, .265 * L, z(.27)), (x, .38 * L, z(.38)), (x * .95, .5 * L, z(.5) + .002)], lambda k: .0014 - .0005 * k, mat, 6)


def glass_of(S, q, r=.034, h=.115, wall=.0018, base=.010, seg=24, foot=1.0):
    """Drinking glass in the see-through material."""
    prof = [(.0003, 0), (r * .80 * foot, 0), (r * .86 * foot, .003), (r * (.90 + .1 * (1 - foot)), h * .4), (r, h), (r - wall, h), (r * .90 - wall, h * .4), (r * .82 * foot - wall, base), (.0003, base * .9)]
    S.panes.append(([[np.array(g3(*q(a * math.cos(t), a * math.sin(t), b))) for t in np.linspace(0, 2 * math.pi, seg + 1)] for a, b in prof], RT))


def drink(M, q, r=.031, z0=.010, z1=.07, mat="juice", taper=.88):
    turnpart(M, [(0, z0), (r * taper, z0), (r * (taper + 1) / 2, (z0 + z1) / 2), (r, z1 - .001), (r * .97, z1), (0, z1)], q(0, 0, 0), q.Z, mat, 22, wear=False)


def apple(M, q, r=.037, mat="apple", seed=0, stalk=True):
    g = np.random.default_rng(seed)
    a = g.uniform(0, 6)
    R = []
    for t in np.linspace(0, math.pi, 13):
        s = math.sin(t)
        rr = r * (s ** .86) * (1.02 + .06 * math.cos(t))
        z = r * (1 + .93 * -math.cos(t)) - (.36 * r * math.exp(-(s / .34) ** 2) if t > 1.6 else -.16 * r * math.exp(-(s / .3) ** 2))
        R.append([np.array(g3(*q((rr + .0002) * math.cos(u) * (1 + .025 * math.sin(5 * u + a)), (rr + .0002) * math.sin(u) * (1 + .025 * math.sin(5 * u + a)), z))) for u in np.linspace(0, 2 * math.pi, 19)[:-1]])
    grid_tube(M, R, mat, RT)
    if stalk:
        pipe(M, q, [(0, 0, 1.55 * r), (.002, .001, 1.95 * r), (.007, .002, 2.25 * r)], .0013, "stalk", 6)


def orange(M, q, r=.038, mat="orange"):
    turnpart(M, [(0, 0), (r * .30, r * .035), (r * .60, r * .20), (r * .86, r * .50), (r, r * .97), (r * .87, r * 1.46), (r * .60, r * 1.78), (r * .30, r * 1.92), (r * .10, r * 1.935), (0, r * 1.90)], q(0, 0, 0), q.Z, mat, 24, wear=False)
    turnpart(M, [(.0032, r * 1.905), (.0026, r * 1.945), (0, r * 1.95)], q(0, 0, 0), q.Z, "stalk", 6)


def banana(M, q, L=.19, r=.0165, bow=1.5, mat="banana"):
    """Lies in the frame's right-up plane, curving up at both ends."""
    R0 = L / bow
    path = [q(R0 * math.sin(a), 0, R0 - R0 * math.cos(a) + r) for a in np.linspace(-bow / 2, bow / 2, 15)]
    P = [g3(*p) for p in path]
    rad_ = lambda k: r * (np.interp(k, [0, .05, .16, .5, .84, .94, 1], [.30, .52, .90, 1, .88, .40, .34]))
    grid_tube(M, rings_along(P, lambda i: [(rad_(i / 14) * K * math.cos(t) * (1 + .05 * math.cos(5 * t)), rad_(i / 14) * K * math.sin(t) * (1 + .05 * math.cos(5 * t))) for t in np.linspace(0, 2 * math.pi, 16)[:-1]]), mat, RT)
    turnpart(M, [(r * .36, 0), (r * .30, .012), (r * .40, .020), (0, .021)], path[-1], q.X * math.cos(bow / 2) + q.Z * math.sin(bow / 2), "stalk", 8)


# ---------------------------------------------------------------------- food ---
for n_, a_, b_, r_, z_, u_ in (("crust", (.400, .200, .075), (.300, .135, .045), .75, 22, .0008), ("crumb", (.640, .520, .330), (.580, .450, .270), .85, 40, .0010), ("carrot", (.640, .200, .030), (.560, .160, .022), .45, 16, .0003), ("salad", (.120, .260, .040), (.240, .400, .090), .45, 18, .0006), ("tomato", (.520, .050, .025), (.430, .040, .022), .25, 7, .0001),
                               ("pasta", (.640, .450, .180), (.560, .370, .130), .40, 26, .0003), ("sauce", (.330, .055, .020), (.250, .038, .014), .35, 20, .0010), ("cheese", (.660, .430, .110), (.620, .390, .090), .45, 9, .0002), ("lemon", (.660, .500, .050), (.620, .450, .040), .40, 34, .0006), ("pear", (.420, .440, .100), (.500, .400, .110), .40, 14, .0002), ("milk", (.66, .65, .60), (.62, .61, .56), .2, 5, .0)):
    tinted(n_, a_, b_, r_, z_, u_, None)


def loaf(M, q, L=.24, w=.125, h=.105, cut=2, seed=1):
    """Loaf cut from its right end, slices fallen over beside it."""
    g = np.random.default_rng(seed)
    sec = lambda k: [(a * k, b * k + h * .5) for a, b in rounded(w, h, .036, 5)]
    ks = [(-.5, .55), (-.485, .78), (-.44, .93), (-.36, 1.0), (-.10, 1.02), (.16, 1.0), (.17, 1.0)]
    R = [[np.array(g3(*q(k * L, a, max(.001, b + .004 * math.sin(k * 30 + a * 40))))) for a, b in sec(s_)] for k, s_ in ks]
    grid_tube(M, R, "crust", RT, (True, False))
    face_ = [q(.1705 * L, a * .93, h * .5 + (b - h * .5) * .93) for a, b in sec(1.0)]
    c = q(.1705 * L, 0, h * .5)
    M.add([g3(*p) for p in face_] + [g3(*c)], [(i, (i + 1) % len(face_), len(face_)) for i in range(len(face_))], [[(math.cos(i / 24 * 6.283) * .05 * K, math.sin(i / 24 * 6.283) * .05 * K), (math.cos((i + 1) / 24 * 6.283) * .05 * K, math.sin((i + 1) / 24 * 6.283) * .05 * K), (0, 0)] for i in range(len(face_))], "crumb", RT, [0] * (len(face_) + 1))
    for i in range(cut):
        o = sub(q, .27 * L + .042 * i, g.uniform(-.01, .01), .006 + .010 * i, g.uniform(-10, 10), 0, 62 - 14 * i)
        th = .0065
        for r0, m, e in ((1.0, "crust", 0), (.93, "crumb", .0006)):
            R = [[np.array(g3(*o(x, a * r0, b * 1.0 if r0 == 1 else h * .5 + (b - h * .5) * r0))) for a, b in sec(1.0)] for x in (-th - e, th + e)]
            grid_tube(M, R, m, RT)


def carrot_(M, q, L=.17, r=.016):
    """Lies along the frame's right, leaves cut off."""
    turnpart(M, [(0, 0), (r * .55, .001), (r * .92, .006), (r, .018), (r * .90, L * .35), (r * .66, L * .7), (r * .30, L * .95), (0, L)], q(-L / 2, 0, r), q.X, "carrot", 14)
    for i in range(4):
        pipe(M, q, [(-L / 2 + .002, 0, r), (-L / 2 - .014, .004 * (i - 1.5), r + .003 * (i % 2)), (-L / 2 - .024 - .004 * i, .008 * (i - 1.5), r + .001)], .0016, "salad", 5)


def tomato_(M, q, r=.030):
    turnpart(M, [(0, .001), (r * .5, .002), (r * .92, r * .45), (r, r * .85), (r * .90, r * 1.32), (r * .55, r * 1.60), (r * .18, r * 1.56), (0, r * 1.50)], q(0, 0, 0), q.Z, "tomato", 20, wear=False)
    for i in range(5):
        a = i * 1.257
        pipe(M, q, [(0, 0, r * 1.53), (math.cos(a) * r * .28, math.sin(a) * r * .28, r * 1.64), (math.cos(a) * r * .52, math.sin(a) * r * .52, r * 1.60)], lambda k: .0020 - .0012 * k, "salad", 5)
    pipe(M, q, [(0, 0, r * 1.5), (.002, 0, r * 1.85)], .0016, "stalk", 5)


def pear(M, q, r=.034):
    turnpart(M, [(0, .003), (r * .4, .001), (r * .85, r * .35), (r, r * .85), (r * .90, r * 1.35), (r * .58, r * 1.95), (r * .42, r * 2.35), (r * .28, r * 2.62), (0, r * 2.66)], q(0, 0, 0), q.Z, "pear", 20, wear=False)
    pipe(M, q, [(0, 0, r * 2.6), (.002, .001, r * 2.95), (.006, .001, r * 3.2)], .0013, "stalk", 6)


def salad_in(M, q, r, h, seed=1, n=60):
    """Torn leaves and slices heaped in a bowl of radius r, filled to h."""
    g = np.random.default_rng(seed)
    turnpart(M, [(r * .90, h * .72), (r * .60, h * .92), (0, h * .98)], q(0, 0, 0), q.Z, "salad", 18, caps=(False, False), wear=False)
    P, N = [], []
    for i in range(n):
        a, d = g.uniform(0, 6.28), r * .86 * math.sqrt(g.uniform(0, 1))
        P.append(q(d * math.cos(a), d * math.sin(a), h * (1.0 - .22 * (d / r) ** 2) + g.uniform(-.002, .006)))
        N.append(g.normal(0, .5, 3) + (0, 0, 1))
    leaves(M, P, N, (.030, .055), seed, mat="salad", droop=.1)
    for i in range(7):
        a, d = g.uniform(0, 6.28), r * .6 * math.sqrt(g.uniform(0, 1))
        o = sub(q, d * math.cos(a), d * math.sin(a), h * 1.03, g.uniform(0, 360), g.uniform(-30, 30), g.uniform(-30, 30))
        turnpart(M, [(0, 0), (.017, 0), (.018, .002), (.017, .004), (0, .004)], o(0, 0, 0), o.Z, "tomato" if i % 2 else "carrot", 14, wear=False)


def pasta_on(M, q, r=.075, h=.020, seed=1, n=16, sauce=True):
    """A helping of spaghetti: a low mound with loops on it and sauce on top."""
    g = np.random.default_rng(seed)
    turnpart(M, [(r, .001), (r * .92, h * .30), (r * .66, h * .68), (r * .30, h * .90), (0, h * .95)], q(0, 0, 0), q.Z, "pasta", 22, caps=(False, False), wear=False)
    for i in range(n):
        a0, d, rr, sp = g.uniform(0, 6.28), r * .45 * math.sqrt(g.uniform(0, 1)), r * g.uniform(.28, .62), g.uniform(2.5, 5.5)
        c = (d * math.cos(a0), d * math.sin(a0))
        pts = []
        for t in np.linspace(0, 1, 12):
            a = a0 + sp * t
            x, y = c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)
            k = min(1.0, math.hypot(x, y) / r)
            pts.append((x, y, h * (1 - k * k) * .95 + .0016 + .0022 * math.sin(a * 3 + i)))
        pipe(M, q, pts, .0014, "pasta", 5)
    if sauce:
        turnpart(M, [(r * .50, h * .74), (r * .46, h * .98), (r * .26, h * 1.22), (0, h * 1.30)], q(.004, -.003, 0), q.Z, "sauce", 16, caps=(False, False), wear=False)


def puddle(M, q, r, mat="juice", seed=1, th=.0018, long_=1.0):
    """Spilt drink: a thin sheet with a wandering, rounded rim."""
    g = np.random.default_rng(seed)
    a_ = g.uniform(0, 6.28, 4)
    rad_ = lambda t: r * (1 + .22 * math.sin(2 * t + a_[0]) + .16 * math.sin(3 * t + a_[1]) + .09 * math.sin(5 * t + a_[2]))
    R = [[np.array(g3(*q(k * rad_(t) * math.cos(t) * long_, k * rad_(t) * math.sin(t), z))) for t in np.linspace(0, 2 * math.pi, 41)[:-1]] for k, z in ((1.0, .0002), (.985, th * .7), (.95, th), (.02, th))]
    grid_tube(M, R, mat, RT, (False, True))


def mug(M, q, mat="pl_blue", r=.040, h=.092, fill=None):
    turnpart(M, [(0, .004), (r * .88, .004), (r * .93, 0), (r, .003), (r, h - .003), (r - .0015, h), (r - .0036, h - .003), (r - .0042, .012), (0, .010)], q(0, 0, 0), q.Z, mat, 28, caps=(False, False))
    pipe(M, q, [(r - .002, 0, h * .84), (r + .018, 0, h * .82), (r + .026, 0, h * .54), (r + .018, 0, h * .26), (r - .002, 0, h * .22)], .0055, mat, 10, .012)
    if fill:
        turnpart(M, [(r - .004, h * .62), (0, h * .62)], q(0, 0, 0), q.Z, fill, 20, caps=(False, False), wear=False)


def jar_(M, S, q, r=.045, h=.13, lid="pl_red", fill=None, level=.7):
    """Glass jar with a screw lid and something in it."""
    prof = [(.0003, 0), (r * .92, 0), (r, .006), (r, h * .78), (r * .82, h * .88), (r * .82, h * .97)]
    S.panes.append(([[np.array(g3(*q(a * math.cos(t), a * math.sin(t), b))) for t in np.linspace(0, 2 * math.pi, 25)] for a, b in prof], RT))
    turnpart(M, [(r * .86, h * .885), (r * .88, h * .89), (r * .88, h * .995), (r * .84, h), (0, h)], q(0, 0, 0), q.Z, lid, 26, caps=(False, False))
    if fill:
        turnpart(M, [(0, .003), (r * .93, .003), (r * .955, .008), (r * .955, h * level), (r * .5, h * level + .004), (0, h * level + .002)], q(0, 0, 0), q.Z, fill, 22, wear=False)


def towel_over(M, x, f, z, w=.36, drop=(.30, .24), mats=("towel", "towel2"), seed=2, r=.010):
    """Tea towel hung over a bar at (x, f, z) that runs across."""
    draped(M, [(f - r * 1.3, z - drop[1]), (f - r * 1.2, z - .06), (f - r * .9, z - .002), (f, z + r * 1.15), (f + r * .9, z - .002), (f + r * 1.2, z - .06), (f + r * 1.4, z - drop[0])], (f, z - .10), x - w / 2, w, mats, .006, seed, .03, .004, 40, 26, ((.84, .87), (.89, .92)), .0, 2.0)


def cabinets(M, S, x0, x1, back, front, z0, z1, units, hmat="inox_x", ends=(True, True), mat="cupboard", seed=1, turned=0):
    """Row of base cupboards. units: [(width, kind, extra)], kind: "door", "doors", "drawers" (extra: heights), "over" (a drawer above a door).
    The fronts look to +f (turned=0) or to -f (turned=180); x runs along the front, seen from it."""
    t = .018
    at_ = (lambda x: place((x, front, 0), 0)) if not turned else (lambda x: place((-x, front, 0), 180))
    q0 = at_(0)
    d = abs(front - back)
    cb = lambda a, b, c, w, l, h, m=mat, bev=.0015: bx(M, q0, a, b, c, w, l, h, m, bev)
    cb((x0 + x1) / 2, -d / 2, z0 + t / 2, x1 - x0, d, t)
    cb((x0 + x1) / 2, -d + .004, (z0 + z1) / 2, x1 - x0, .008, z1 - z0)
    x = x0
    for e, s in ((ends[0], x0 + t / 2), (ends[1], x1 - t / 2)):
        if e:
            cb(s, -d / 2, (z0 + z1) / 2, t, d, z1 - z0)
    zc, h = (z0 + z1) / 2, z1 - z0 - .005
    for i, (w, kind, ex) in enumerate(units):
        if i:
            cb(x, -d / 2, zc, t, d - .002, z1 - z0)
        m = x + w / 2
        n = seed * 10 + i
        if kind == "door":
            shaker(M, S, sub(q0, m, 0, zc), w - .004, h, mat, handle=("up", (w / 2 - .035) * ex, h * .5 - .13), hmat=hmat, seed=n)
        elif kind == "ajar":                                                  # hung on its left side
            o = sub(q0, x + .002, 0, zc, ex)
            shaker(M, S, sub(o, w / 2 - .002, 0, 0), w - .004, h, mat, handle=("up", w / 2 - .035, h * .5 - .13), hmat=hmat, seed=n)
        elif kind == "doors":
            for s in (-1, 1):
                shaker(M, S, sub(q0, m + s * w / 4, 0, zc), w / 2 - .004, h, mat, handle=("up", -s * (w / 4 - .035), h * .5 - .13), hmat=hmat, seed=n + s)
        elif kind == "over":
            k = .155
            shaker(M, S, sub(q0, m, 0, z1 - k / 2 - .001), w - .004, k - .005, mat, .042, handle=("bar", 0, 0), hmat=hmat, seed=n)
            shaker(M, S, sub(q0, m, 0, z0 + (z1 - z0 - k) / 2 + .001), w - .004, z1 - z0 - k - .005, mat, handle=("up", (w / 2 - .035) * ex, (z1 - z0 - k) * .5 - .12), hmat=hmat, seed=n + 5)
        else:
            z = z1
            for j, (k, out) in enumerate(ex):
                k = k * (z1 - z0)
                o = sub(q0, m, out, z - k / 2)
                shaker(M, S, o, w - .004, k - .005, mat, .045, handle=("bar", 0, 0), hmat=hmat, seed=n * 3 + j)
                if out:
                    for s in (-1, 1):
                        bx(M, o, s * (w / 2 - .030), -d * .42, -.010, .012, d * .84, k - .050, mat, .001)
                    bx(M, o, 0, -d * .42, -k / 2 + .020, w - .06, d * .84, .008, mat, .001)
                z -= k
        x += w


# ------------------------------------------------------------------- seating ---
def dining_chair(M, q, mat=("wood_z", "wood", "wood_y"), seat="seatpad", h=.86, w=.44, d=.42, sh=.455, pad=True, bone=RT):
    """Wooden chair in frame q: stands on its floor point, looks to the front. Curved back rails, turned-in legs, stretchers."""
    up, ac, fr = mat
    for s in (-1, 1):
        # back leg and back post in one bent piece, front leg tapered
        P = [(s * (w / 2 - .030), -d / 2 - .035, 0), (s * (w / 2 - .024), -d / 2 + .022, sh * .55), (s * (w / 2 - .022), -d / 2 + .024, sh), (s * (w / 2 - .024), -d / 2 - .004, sh + .16), (s * (w / 2 - .030), -d / 2 - .062, h)]
        pts = path_points([np.array(p) for p in P], 12)
        R = [[np.array(g3(*q(p[0] + a, p[1] + b, p[2]))) for a, b in rounded(.030 - .006 * abs(k - .5), .038 - .012 * abs(k - .45), .0075, 2)] for k, p in zip(np.linspace(0, 1, 12), pts)]
        grid_tube(M, R, up, bone)
        R = [[np.array(g3(*q(s * (w / 2 - .024 + .006 * (1 - k)) + a, d / 2 - .024 + .010 * (1 - k) + b, k * (sh - .012)))) for a, b in rounded(.026 + .012 * k, .026 + .012 * k, .0075, 2)] for k in np.linspace(0, 1, 6)]
        grid_tube(M, R, up, bone)
        bx(M, q, s * (w / 2 - .024), 0, sh - .042, .020, d - .060, .056, fr, .003, 2, bone)
        pipe(M, q, [(s * (w / 2 - .022), -d / 2 + .012, .165), (s * (w / 2 - .020), d / 2 - .020, .165)], lambda k: .0095 + .003 * math.sin(k * math.pi), fr, 10, bone=bone)
    bx(M, q, 0, d / 2 - .024, sh - .042, w - .070, .020, .056, ac, .003, 2, bone)
    bx(M, q, 0, -d / 2 + .022, sh - .042, w - .070, .020, .056, ac, .003, 2, bone)
    pipe(M, q, [(-w / 2 + .024, -.02, .165), (w / 2 - .024, -.02, .165)], lambda k: .0095 + .003 * math.sin(k * math.pi), ac, 10, bone=bone)
    tub(M, sub(q, 0, .006, sh - .014), [(w - .010, d - .004, .030, 0), (w, d + .004, .034, .004), (w, d + .004, .034, .012), (w - .006, d - .002, .032, .017), (w - .10, d - .10, .030, .0145)], ac, bone, 4, True, True)
    if pad:
        cushion(M, sub(q, 0, .010, sh + .020), w - .040, d - .045, .042, seat, .35, None, 3, ((.02, .0, .13, .010),), .0022, 16, bone)
    # rails of the back: three curved boards
    for k, hh in ((.96, .066), (.72, .044), (.50, .044)):
        z = sh + (h - sh) * k - .012
        y = np.interp(z, [sh, sh + .16, h], [-d / 2 + .024, -d / 2 - .004, -d / 2 - .062])
        tl = .16 if k > .4 else 0
        R = [[np.array(g3(*q((t - .5) * (w - .052), y - .030 * math.sin(t * math.pi) - b_ * tl + a_, z + b_ + (.014 * math.sin(t * math.pi) if k > .9 else 0)))) for a_, b_ in rounded(.0155, hh, .006, 2)] for t in np.linspace(0, 1, 11)]
        grid_tube(M, R, ac, bone)


def bar_stool(M, q, h=.66, r=.165, mat="wood", leg="black_", bone=RT):
    turnpart(M, [(0, h - .038), (r * .90, h - .038), (r * .985, h - .030), (r, h - .018), (r * .985, h - .006), (r * .93, h), (r * .75, h - .003), (r * .40, h - .009), (0, h - .010)], q(0, 0, 0), q.Z, mat, 40, bone)
    turnpart(M, [(0, h - .046), (r * .62, h - .046), (r * .64, h - .037), (0, h - .037)], q(0, 0, 0), q.Z, leg, 28, bone)
    for a in (45, 135, 225, 315):
        c, s = math.cos(rad(a)), math.sin(rad(a))
        pipe(M, q, [(c * r * .48, s * r * .48, h - .042), (c * r * .74, s * r * .74, h * .5), (c * r * 1.03, s * r * 1.03, .006)], .0112, leg, 12, bone=bone)
        turnpart(M, [(.0125, 0), (.0135, .003), (.0135, .020), (.0115, .022)], q(c * r * 1.03, s * r * 1.03, 0), q.Z, "hose", 12, bone)
    k = .235
    rr = r * np.interp(k, [.006, h * .5, h], [1.03, .74, .48])
    pipe(M, q, [(rr * math.cos(t), rr * math.sin(t), k) for t in np.linspace(0, 2 * math.pi, 37)], .0085, leg, 10, bone=bone, ends=(False, False))


def swivel_chair(M, q, seat="seat_", shell="black_", metal="chrome", sh=.47, top=.90, bone=RT, arms=True, turn_=0):
    """Desk chair: five castors, gas spring, padded seat, curved mesh-free back."""
    for i in range(5):
        a = rad(72 * i + 12)
        c, s = math.cos(a), math.sin(a)
        R = [[np.array(g3(*q(c * t - s * u, s * t + c * u, z + v))) for u, v in rounded(w, h_, min(w, h_) * .38, 3)] for t, z, w, h_ in ((.020, .098, .046, .038), (.12, .090, .038, .030), (.22, .076, .030, .022), (.275, .070, .026, .018))]
        grid_tube(M, R, shell, bone)
        o = sub(q, c * .270, s * .270, 0, float(np.random.default_rng(i).uniform(0, 360)))
        pipe(M, o, [(0, 0, .066), (0, 0, .040)], .0050, metal, 8)
        for e in (-1, 1):
            turnpart(M, [(0, 0), (.022, 0), (.0245, .003), (.0245, .014), (.022, .017), (0, .017)], o(e * .017 - .0085, .010, .0246), o.X, shell, 20, bone)
        bx(M, o, 0, .004, .040, .013, .030, .026, shell, .004, 2, bone)
    turnpart(M, [(.034, .070), (.034, .120), (.026, .126), (.026, .290), (.030, .292), (.030, .300), (.0145, .302), (.0145, sh - .085)], q(0, 0, 0), q.Z, shell, 22, bone)
    turnpart(M, [(.0150, .300), (.0150, sh - .080)], q(0, 0, 0), q.Z, metal, 20, bone)
    p = sub(q, 0, 0, 0, turn_)
    bx(M, p, 0, 0, sh - .075, .15, .22, .032, shell, .008, 2, bone)
    pipe(M, p, [(.06, .02, sh - .080), (.21, .03, sh - .086), (.235, .03, sh - .078)], .0050, metal, 8, .02, bone)
    tub(M, sub(p, 0, .01, sh - .060), [(.36, .36, .09, 0), (.46, .45, .10, .014), (.475, .465, .105, .030), (.468, .458, .10, .036)], shell, bone, 6, True, True)
    cushion(M, sub(p, 0, .012, sh + .004), .47, .46, .078, seat, .62, None, 5, ((.0, -.03, .15, .010),), .0022, 26, bone)
    # back: a padded shell, bowed round the body, on a bent steel bar
    zc, bh, bw = (sh + .13 + top) / 2, top - sh - .13, .42

    def backpt(u, v, t):
        x = u * bw / 2 * (1 - .10 * v * v)
        y = -.235 - .055 * (v + .1) + .050 * u * u - .020 * math.cos(v * 2.2)
        return p(x, y + t, zc + v * bh / 2)
    m, n_ = 17, 15
    for side, th_, mt in ((1, .028, seat), (-1, .014, shell)):
        R = []
        for j in range(n_):
            v = -1 + 2 * j / (n_ - 1)
            row = []
            for i in range(m):
                u = -1 + 2 * i / (m - 1)
                r_ = max(0, abs(u) ** 5 + abs(v) ** 5) ** .2
                k = 1 / max(1, r_)
                e = max(0, 1 - min(1, r_) ** 6) ** .5
                row.append(np.array(g3(*backpt(u * k, v * k, side * th_ * e + (.003 * math.sin(u * 9 + v * 3) * e if side > 0 else 0)))))
            R.append(row if side > 0 else row[::-1])
        V = [p_ for r_ in R for p_ in r_]
        F = [[j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i] for j in range(n_ - 1) for i in range(m - 1)]
        U = [[(V[k][0] - V[0][0], V[k][2]) for k in f] for f in F]
        a_ = np.array(V)[F[len(F) // 2]]
        want = p.F * side
        if np.cross(a_[1] - a_[0], a_[3] - a_[0]) @ want < 0:
            F, U = [f[::-1] for f in F], [k[::-1] for k in U]
        M.add(V, F, U, mt, bone)
    pipe(M, p, [(0, -.05, sh - .078), (0, -.23, sh - .070), (0, -.262, sh + .02), (0, -.262, sh + .20)], .013, metal, 12, .06, bone)
    bx(M, p, 0, -.262, sh + .20, .10, .020, .10, shell, .006, 2, bone)
    if arms:
        for s in (-1, 1):
            pipe(M, p, [(s * .15, .02, sh - .068), (s * .285, .02, sh - .060), (s * .290, .01, sh + .19)], .011, metal, 12, .05, bone)
            bx(M, p, s * .290, .015, sh + .200, .052, .24, .024, shell, .010, 3, bone)


# --------------------------------------------------------------------- study ---
def laptop(M, S, q, open_=108, w=.335, d=.230, mat="laptop_", page=None, screen=True):
    """Notebook computer left open: q on the table, front edge to the viewer."""
    def keys(d_):
        kw, kh = w * .057 * K, d * .068 * K
        for j in range(5):
            for i in range(14):
                if j == 0 and 3 < i < 10:
                    continue
                x, y = (i - 6.5) * w * .0635 * K + (j % 2) * .003 * K, (d * (-.02 + .083 * j) + .004) * K
                k_ = d_.box(x, y, kw, kh, 0, .0018 * K)
                d_.raise_(k_, .0012, .0005)
                d_.paint("rubber", k_, .92, .0004)
        k_ = d_.box(-.002 * K, d * -.02 * K + .004 * K, w * .37 * K, kh, 0, .0018 * K)
        d_.raise_(k_, .0012, .0005), d_.paint("rubber", k_, .92, .0004)
        pad_ = d_.box(0, -d * .30 * K, w * .34 * K, d * .27 * K, 0, .003 * K)
        d_.groove(np.abs(pad_), .0014 * K, .0006, .6)
    bx(M, q, 0, 0, .0085, w, d, .0145, mat, .0045, 3)
    sheet(M, S, q, 0, 0, .0145, w - .012, d - .012, mat, keys, "up", .0018, .0005, .2, .001)
    for s in (-1, 1):
        bx(M, q, s * w * .40, d * .40, .0008, .020, .012, .0016, "hose", .0004)
        bx(M, q, s * w * .40, -d * .40, .0008, .020, .012, .0016, "hose", .0004)
    h = sub(q, 0, -d / 2 + .004, .0145, 0, open_ - 90)                         # the lid leans back from its hinge
    h = basis(h(0, 0, 0), *_place_axes(h))
    pipe(M, q, [(-w * .40, -d / 2 + .004, .0145), (w * .40, -d / 2 + .004, .0145)], .0048, "black_", 10)
    bx(M, h, 0, -.0028, d / 2, w, .0060, d, mat, .0022, 2)
    sheet(M, S, h, 0, .0002, d / 2, w - .008, d - .008, "black_", plain(.4), "front", .0014, .0004, .2, .001)
    if screen:
        sheet(M, S, h, 0, .0016, d / 2 + .003, w - .026, d - .030, "screen", page or (lambda d_: readout(d_, "HOMEWORK", 7, True)), "front", .0004, .0001, .2, .001)


def _place_axes(q):
    """Directions of a frame as (right, front, up) for basis()."""
    f = lambda v: (v[0], -v[1], v[2])
    return f(q.X), f(q.F)


def alert_page(d):
    """The last thing on the family's screen."""
    W, H = d.w, d.t
    d.paint("glow", d.box(0, H * .33, W * .92, H * .20), .85, .0004)
    d.paint("accent", d.box(0, H * .33, W * .92, H * .20), 1.0, .0004)
    d.text("EMERGENCY ALERT", 0, H * .33, H * .105, 0, "decal", .16)
    for i, t in enumerate(("LEAVE YOUR HOME NOW", "TAKE WATER AND WARM CLOTHES", "GO TO YOUR SCHOOL OR SHELTER", "THIS IS NOT A TEST")):
        d.text(t, 0, H * (.10 - .13 * i), H * .062, 0, "decal", .15)
    d.paint("glow", d.box(0, -H * .43, W * .92, H * .035), .5, .0004)


def desk_lamp(M, q, h1=.150, reach=.30, head=.060, mat="pl_green", metal="chrome", glow="warm", bone=RT):
    """Work lamp folded low: round foot, two arms with springs, a bell shade that looks down. q: foot, light to the front."""
    turnpart(M, [(0, 0), (.078, 0), (.080, .003), (.080, .014), (.074, .021), (.030, .025), (.012, .028), (.0105, .044), (0, .046)], q(0, 0, 0), q.Z, mat, 36, bone)
    a, b, c = (0, 0, .040), (0, -.085, h1 + .030), (0, reach, h1 + .008)
    for p, r in ((a, .012), (b, .013), (c, .011)):
        turnpart(M, [(0, -.017), (r * .8, -.017), (r, -.014), (r, .014), (r * .8, .017), (0, .017)], q(*p), q.X, mat, 18, bone)
        turnpart(M, [(0, 0), (r * .75, 0), (r * .75, .006), (r * .5, .008), (0, .008)], q(p[0] + .0168, p[1], p[2]), q.X, metal, 14, bone)
    for p0, p1 in ((a, b), (b, c)):
        for s in (-1, 1):
            pipe(M, q, [(s * .0095, p0[1], p0[2]), (s * .0095, p1[1], p1[2])], .0040, metal, 9, bone=bone)
    d = np.array(c) - np.array(b)                                              # spring under the upper arm
    n, m = 150, 17
    P = [np.array(b) + d * (.10 + .34 * i / n) + np.array((.0052 * math.cos(2 * math.pi * m * i / n), 0, .0052 * math.sin(2 * math.pi * m * i / n) - .010)) for i in range(n + 1)]
    pipe(M, q, [tuple(p) for p in P], .0011, metal, 5, bone=bone, ends=(False, False))
    o = sub(q, c[0], c[1] + .022, c[2] + .012, 0, -24)
    dn = o.Z * -1
    turnpart(M, [(0, -.036), (.020, -.036), (.024, -.030), (.024, .004), (.032, .012), (.052, .034), (head + .008, .066), (head + .012, .082), (head + .010, .083), (head + .006, .067), (.050, .037), (.030, .016), (0, .013)], o(0, 0, 0), dn, mat, 34, bone, caps=(False, False))
    for k in range(4):
        turnpart(M, [(.0246, -.026 + .008 * k), (.0254, -.025 + .008 * k), (.0254, -.022 + .008 * k), (.0246, -.021 + .008 * k)], o(0, 0, 0), dn, "black_", 24, bone, caps=(False, False), wear=False)
    turnpart(M, [(0, .014), (.013, .016), (.015, .026), (.025, .042), (.028, .054), (.022, .068), (.010, .075), (0, .077)], o(0, 0, 0), dn, glow, 20, bone, wear=False)
    pipe(M, q, [(0, -.075, .012), (.02, -.13, .006), (.05, -.20, .005)], .0032, "pl_black", 7, .03, bone)


def pencil(M, q, L=.17, mat="yellow_"):
    turnpart(M, [(0, 0), (.0036, .0004), (.0036, .010), (.0038, .0105), (.0038, .016), (.0036, .017), (.0036, L - .018), (.0010, L - .003), (0, L)], q(-L / 2, 0, .0036), q.X, mat, 6)


def soft_book(M, q, w, l, h, mat):
    """Exercise book or paperback, a little warped."""
    bx(M, q, 0, 0, h / 2, w, l, h, mat, .0012, 1)
    bx(M, q, .0012, 0, h / 2, w - .0006, l - .003, h - .0016, "paper", .0004, 1)


def open_book(M, S, q, w=.20, l=.27, mat="cover1", art=None):
    """Book lying open: two curved blocks of pages over a flat cover. art: what is printed on a page."""
    bx(M, q, 0, 0, .0012, w * 2 + .008, l + .006, .0024, mat, .0006, 1)
    n = 13
    prof = [(t * w * .985 + .0008, .0026 + .0135 * math.sin(min(1, t * 3.2) * math.pi / 2) * (1 - .42 * t ** 1.5)) for t in np.linspace(0, 1, n)]
    for s in (-1, 1):
        rows = np.linspace(l / 2, -l / 2, 7)
        pts = [q(s * x, y, z) for y in rows for x, z in prof]
        F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i)[::s] for j in range(6) for i in range(n - 1)]
        cloth_part(M, pts, F, [(x + .5 * (s > 0), y) for y in rows for x, _ in prof], "print", .0008)
        for y in (-1, 1):                                                     # the edges of the pages, head and foot
            for (x0, h0), (x1, h1) in zip(prof, prof[1:]):
                bx(M, q, s * (x0 + x1) / 2, y * (l / 2 - .001), (.0024 + (h0 + h1) / 2) / 2, x1 - x0, .0012, max(.0006, (h0 + h1) / 2 - .0030), "paper", .0001)
        bx(M, q, s * (w * .985), 0, .0050, .0012, l, .0050, "paper", .0002)
        for i in range(8):                                                    # lines of print, a picture on one side
            x, z = prof[7]
            if s > 0 and i < 3:
                continue
            bx(M, q, s * w * .52, -l * .36 + l * .092 * i, .0150 - .0008, w * (.62 if i % 4 else .40), .0050, .0006, "ink", .0001)
        if s > 0:
            bx(M, q, w * .52, -l * .27, .0146, w * .60, l * .24, .0010, "cover8", .0002)


def slab_with_hole(M, q, w, l, th, hole, mat, r=.006, bev=.004, n=8, bone=RT):
    """Table top with an opening. q: middle of its upper face. hole: (w, l, corner radius, right, front)."""
    hw, hl, hr, dx, dy = hole
    out = lambda d, z: [(a, b, z) for a, b in rounded(w - 2 * d, l - 2 * d, max(.0006, r - d), n)][::-1]
    inn = lambda d, z: [(a + dx, b + dy, z) for a, b in rounded(hw + 2 * d, hl + 2 * d, hr + d, n)][::-1]
    A, B = out(bev, 0), inn(bev, 0)
    mid = [[tuple(np.array(p) * (1 - k) + np.array(o) * k) for p, o in zip(A, B)] for k in (0, .33, .67, 1)]
    R = [out(0, -th), out(0, -bev), *mid, inn(0, -bev), inn(0, -th)]
    wear = [0, 1, 1, 0, 0, 1, 1, 0]
    m = len(A)
    V = [g3(*q(*p)) for ring in R for p in ring]
    F, U = [], []
    for i in range(len(R)):
        j = (i + 1) % len(R)
        s = 0.0
        for k in range(m):
            k2 = (k + 1) % m
            F.append((i * m + k, i * m + k2, j * m + k2, j * m + k))
            P = (R[i][k], R[i][k2], R[j][k2], R[j][k])
            e = math.dist(P[0], P[1])
            if max(p[2] for p in P) - min(p[2] for p in P) < 1e-6:
                U.append([(p[0] * K + (0 if i < 6 else 20), p[1] * K) for p in P])
            else:
                U.append([(s * K, P[0][2] * K + 40 + i), ((s + e) * K, P[1][2] * K + 40 + i), ((s + e) * K, P[2][2] * K + 40 + i), (s * K, P[3][2] * K + 40 + i)])
            s += e
    M.add(V, F, U, mat, bone, [v for v in wear for _ in range(m)])


# ------------------------------------------------------------------- clothes ---
def garment(M, q, kind="shirt", mat="cloth_a", L=.70, w=.21, seed=1, sleeves=.55, hanger="pale_x", rail=.045, bone=RT):
    """Something on a hanger. q: middle of the shoulders, its right = along the shoulders. kind: shirt, coat, dress, trousers."""
    g = np.random.default_rng(seed)
    a0 = g.uniform(0, 6.28, 5)
    # hanger: bent wood, wire hook over the rail
    R = [[np.array(g3(*q(t * w * .94, b, .010 - .055 * abs(t) ** 1.6 + c))) for b, c in rounded(.011, .016, .004, 2)] for t in np.linspace(-1, 1, 13)]
    grid_tube(M, R, hanger, bone)
    pipe(M, q, [(0, 0, .010), (0, 0, .042)] + [(.017 * math.sin(t), 0, .060 - .017 * math.cos(t)) for t in np.linspace(0, 4.2, 10)], .0016, "chrome", 6, bone=bone)
    if kind == "trousers":
        for s in (-1, 1):
            R = []
            for t in np.linspace(0, 1, 13):
                z = -.052 - L * t
                R.append([np.array(g3(*q(a * (1 + .02 * math.sin(t * 9 + a0[0])) + .006 * math.sin(t * 5 + a0[1]), s * (.010 + .006 * t) + b, z))) for a, b in rounded(.30 - .06 * t, .016 + .010 * t, .007, 3)])
            grid_tube(M, R, mat, bone)
        pipe(M, q, [(-w * .9, 0, -.040), (w * .9, 0, -.040)], .0048, hanger, 8, bone=bone)
        return
    st = dict(shirt=[(0, .36, .10), (.05, .72, .28), (.12, 1.0, .42), (.35, .96, .46), (.7, .97, .48), (1, 1.0, .50)], coat=[(0, .36, .14), (.05, .74, .36), (.12, 1.04, .52), (.35, 1.0, .56), (.7, 1.06, .62), (1, 1.12, .68)], dress=[(0, .40, .08), (.05, .66, .24), (.12, .86, .36), (.32, .74, .34), (.6, 1.04, .52), (1, 1.36, .74)])[kind]
    ks = [s_[0] for s_ in st]
    R = []
    N_ = 38
    for t in np.r_[np.linspace(0, .14, 7), np.linspace(.18, 1, 13)]:
        ww, dd = w * np.interp(t, ks, [s_[1] for s_ in st]), w * .30 * np.interp(t, ks, [s_[2] for s_ in st]) / .5
        ring = []
        for u in np.linspace(0, 2 * math.pi, N_ + 1)[:-1]:
            f = max(0, t - .10) ** .8
            fold = 1 + f * (.24 * math.sin(6 * u + a0[0] + t * 1.2) + .14 * math.sin(11 * u + a0[1] - t) + .08 * math.sin(17 * u + a0[2]))
            c, s = math.cos(u), math.sin(u)
            x = ww * abs(c) ** .80 * (1 if c > 0 else -1)
            drop = .30 * w * (abs(x) / w) ** 1.5 * max(0, 1 - t * 6)
            ring.append(np.array(g3(*q(x * (1 + .02 * math.sin(7 * t + a0[3])), dd * s * fold + .010 * math.sin(t * 4 + a0[4]) * t, .012 - L * t - drop - .006 * math.sin(3 * u + a0[2]) * t))))
        R.append(ring)
    grid_tube(M, R, mat, bone, (False, True))
    # collar and front opening
    turnpart(M, [(w * .285, .0), (w * .330, .010), (w * .330, .026), (w * .285, .034), (w * .250, .020), (w * .255, .004)], q(0, 0, -.004), q.Z, mat, 20, bone, caps=(False, False), wear=False)
    if kind != "dress":
        pts = [(.002 * math.sin(k * 7), w * .30 * np.interp(k, ks, [s_[2] for s_ in st]) / .5 * (1.02 + .20 * max(0, k - .1)), .0 - L * k) for k in np.linspace(.10, .98, 12)]
        for k, p in enumerate(pts[::2]):
            turnpart(M, [(.0062, 0), (.0062, .002), (.0045, .0032), (0, .0026)], q(p[0], p[1] + .004, p[2]), q.F, "case" if kind == "coat" else "white_", 10, bone)
    if sleeves:
        for s in (-1, 1):
            r0, r1 = (.056, .044) if kind == "coat" else (.046, .038)
            P = [(s * w * .80, 0, -.060), (s * w * 1.02, .004, -.110), (s * w * 1.07, .012, -.20), (s * w * 1.05, .022 + .01 * s, -.34), (s * w * 1.07, .020, -sleeves)]
            pts = path_points([np.array(p) for p in P], 12)
            Rr = []
            for i, p in enumerate(pts):
                k = i / 11
                r = r0 + (r1 - r0) * k
                Rr.append([np.array(g3(*q(p[0] + r * .62 * math.cos(u) * (1 + .12 * math.sin(3 * u + i * .8)), p[1] + r * math.sin(u) * (1 + .10 * math.sin(2 * u + i * 1.3)), p[2] + .3 * r * math.cos(u) * s * (1 - k)))) for u in np.linspace(0, 2 * math.pi, 15)[:-1]])
            grid_tube(M, Rr, mat, bone, (True, True))
            if kind == "shirt":
                turnpart(M, [(r1 * .84, 0), (r1 * .90, .003), (r1 * .90, .048), (r1 * .84, .050)], q(P[-1][0], P[-1][1], P[-1][2] - .036), q.Z, mat, 14, bone, wear=False)


def folded_pile(M, q, w, l, n, mats, th=.028, seed=1):
    """Folded jumpers on a shelf: rounded front folds, never quite square."""
    g = np.random.default_rng(seed)
    z = 0
    for i in range(n):
        t = th * g.uniform(.8, 1.2)
        cushion(M, sub(q, g.uniform(-.012, .012), g.uniform(-.012, .012), z + t / 2, g.uniform(-3, 3)), w * g.uniform(.92, 1.03), l * g.uniform(.94, 1.02), t * 1.12, mats[i % len(mats)], .55, None, seed + i, (), .0016, 11)
        z += t
    return z


def trainer(M, q, mat="white_c", sole="rubber_w", L=.27, stripe="blue_c"):
    """Shoe: toe to the front."""
    st = [(-.50, .058, .070, .004), (-.42, .066, .098, .0), (-.25, .070, .104, .0), (-.08, .076, .080, .0), (.10, .084, .058, .0), (.28, .088, .046, .0), (.42, .074, .038, .002), (.50, .040, .026, .008)]
    R = [[np.array(g3(*q(a * (1 - .20 * max(0, b / h + .5) * (y < .1)), y * L, .024 + z + h / 2 + b))) for a, b in rounded(w, h, min(w, h) * .42, 4)] for y, w, h, z in st]
    grid_tube(M, R, mat, RT)
    P = [(w / 2 * 1.06, y * L) for y, w, h, z in st]
    out = [(-a, b) for a, b in P] + [(a, b) for a, b in P[::-1]]
    prism(M, [(a, -b) for a, b in out][::-1], q.X, -q.F, .024, q(0, 0, .002), sole, .005, 2)
    for i in range(4):
        y = -.02 + .06 * i
        bx(M, q, 0, y * L * 1.0 + .005, .098 - .016 * i, .050, .008, .004, stripe, .0012)


# ------------------------------------------------------------- books in bulk ---
def lite(M, q, a, b, c, w, l, h, mat, bone=RT, floor=False):
    """Plain box of five faces for things seen by the hundred."""
    P = [(a + sx * w / 2, b + sy * l / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    V = [g3(*q(x, y, c + s * h / 2)) for s in (-1, 1) for x, y in P]
    F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)] + ([(3, 2, 1, 0)] if floor else [])
    u = np.r_[0, np.cumsum([w, l, w, l])] * K
    U = [[(u[i], 0), (u[i + 1], 0), (u[i + 1], h * K), (u[i], h * K)] for i in range(4)] + [[(x * K, 9 + y * K) for x, y in P]] + ([[(x * K, 19 + y * K) for x, y in P[::-1]]] if floor else [])
    M.add(V, F, U, mat, bone, [.6] * 8)


def spine(M, q, t, l, h, mat, band=None, bands=(), art=False, foot=False):
    """One book standing in frame q (its foot, spine to the front): round back, pages on top, gilt bands. bands: [(share of height, size)]."""
    r = min(.007, t * .45)
    left = [(-t / 2, -l / 2), (-t / 2, l / 2 - r), (-t * .40, l / 2 - r * .30), (-t * .16, l / 2)]
    ring = left + [(-x, y) for x, y in left[::-1]]
    n = len(ring)
    V = [g3(*q(x, y, z)) for z in (0, h) for x, y in ring]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    s_ = np.r_[0, np.cumsum([math.dist(ring[i], ring[(i + 1) % n]) for i in range(n)])] * K
    U = [[(-s_[i], 0), (-s_[i + 1], 0), (-s_[i + 1], h * K), (-s_[i], h * K)] for i in range(n)]
    M.add(V, F, U, mat, RT, [.8] * (2 * n))
    e = .0022 if t > .014 else .0012
    tops = [(z, inn, m_) for z, inn, m_ in ((h, 0, mat), (h - .0014, e, "paper"))]
    if foot:
        tops.append((0, 0, mat))
    for z, inn, m_ in tops:
        if m_ == mat and z:                                                    # rim of the boards round the pages
            a = [(x, y) for x, y in ring]
            b = [(max(-t / 2 + e, min(t / 2 - e, x)), min(y, l / 2 - r - .001) + (e if y < 0 else 0)) for x, y in ring]
            V = [g3(*q(x, y, h)) for x, y in a] + [g3(*q(x, y, h - .0014)) for x, y in b]
            F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
            U = [[(V[k][0] * 1.0, V[k][1] + V[k][2]) for k in f] for f in F]
            M.add(V, F, U, mat, RT, [.8] * n + [0] * n)
        else:
            y1 = l / 2 - r - .001 if m_ == "paper" else l / 2
            P = [(-t / 2 + inn, -l / 2), (t / 2 - inn, -l / 2), (t / 2 - inn, y1), (-t / 2 + inn, y1)]
            f_ = (3, 2, 1, 0) if z else (0, 1, 2, 3)
            M.add([g3(*q(x, y, z)) for x, y in P], [f_], [[(P[i][0] * K, P[i][1] * K) for i in f_]], m_, RT, [0] * 4)
    fr = [(x * 1.02, y + .0005) for x, y in ring[1:-1]]
    for k, s2 in bands:
        z0, z1 = h * k - s2 / 2, h * k + s2 / 2
        m = len(fr)
        V = [g3(*q(x, y, z)) for z in (z0, z1) for x, y in fr]
        u = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(fr, fr[1:])])] * K
        M.add(V, [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], [[(-u[i], z0 * K), (-u[i + 1], z0 * K), (-u[i + 1], z1 * K), (-u[i], z1 * K)] for i in range(m - 1)], band or "case", RT, [0] * (2 * m))


def title(M, S, q, t, l, h, words, ink="decal", seed=1):
    """Lettering up the back of a thick book (after spine(), same frame)."""
    o = sub(q, 0, l / 2, h * .52)
    f = lambda a, b, c: o(-b, c, a)                                            # reads upward
    f.X, f.F, f.Z = o.Z, o.F, o.X * -1
    face(M, S, g3(*o(0, .0004, 0)), o.Z, o.X * -1, h * .52 * K, t * .62 * K, "case", lambda d: d.text(words, 0, 0, min(d.t * .72, d.w / (len(words) * .72)), 0, ink, .16), .0004 * K, 0, 0, RT, .0001 * K, .2 * K, .0008 * K, False, seed)


def pot_plant(M, q, kind="blades", r=.075, pot="pl_white", seed=1, h=.34):
    """House plant in a pot. blades: tall stiff leaves; trail: long shoots that hang over the edge in front."""
    g = np.random.default_rng(seed)
    turnpart(M, [(0, .001), (r * .70, .001), (r * .74, .004), (r, r * 1.62), (r * 1.05, r * 1.66), (r * 1.05, r * 1.92), (r * .97, r * 1.94), (r * .93, r * 1.70), (0, r * 1.66)], q(0, 0, 0), q.Z, pot, 30, caps=(False, False))
    turnpart(M, [(r * .93, r * 1.68), (r * .5, r * 1.76), (0, r * 1.72)], q(0, 0, 0), q.Z, "soil", 18, caps=(False, False), wear=False)
    z0 = r * 1.66
    if kind == "blades":
        for i in range(13):
            a, d = g.uniform(0, 6.28), r * .62 * math.sqrt(g.uniform(0, 1))
            L, w, tl, tw = h * g.uniform(.55, 1.05), g.uniform(.016, .024), g.uniform(.05, .42), g.uniform(-.9, .9)
            c, s_ = math.cos(a), math.sin(a)
            R = []
            for t in np.linspace(0, 1, 8):
                b = w * (.55 + .9 * t) * (1 - t ** 3) ** .7 + .0008
                y, z = d + L * tl * t ** 1.8, z0 + L * t * (1 - .12 * tl)
                u = a + math.pi / 2 + tw * t
                cu, su = math.cos(u), math.sin(u)
                R.append([np.array(g3(*q(c * y + cu * x - su * k, s_ * y + su * x + cu * k, z))) for x, k in ((-b, 0), (0, -.0030 * (1 - t) - .0008), (b, 0), (0, .0008))])
            grid_tube(M, R, "leaf", RT)
        return
    P, N = [], []
    for i in range(17):
        a, L = g.uniform(-.25, 3.4), g.uniform(.10, h)
        d = np.array((math.cos(a), abs(math.sin(a)) * .95 + .05))
        path = []
        for t in np.linspace(0, 1, 8):
            o = r * 1.1 * min(1, t * 3.0) + L * .30 * t
            path.append((d[0] * o, d[1] * o, z0 + .05 * math.sin(min(1, t * 2.4) * math.pi) * (1 - t) + .02 - L * .95 * max(0, t - .28) * 1.35 * (d[1] > .55) - .02 * t))
        path = [(x, y, max(z, .006 if y < r * 1.45 or d[1] <= .55 else -1)) for x, y, z in path]
        pipe(M, q, path, .0017, "leaf", 4)
        for p in path[1:]:
            for _ in range(2):
                P.append(q(p[0] + g.normal(0, .007), p[1] + g.normal(0, .007), p[2] + g.normal(0, .005)))
                N.append((g.normal(0, .5), -.5, 1))
    leaves(M, P, N, (.022, .044), seed, droop=.5)


def book_row(M, frame, x0, x1, z, room, g, mats, bands, depth=.17, front=.0, lean=.10, stop=None):
    """Fill a shelf from x0 to x1. frame(x, z) -> frame at the foot of a book whose spine is `front` back from the edge."""
    x = x0
    while True:
        t, h = float(np.clip(g.gamma(6, .0052), .012, .058)), float(min(room, g.choice([.178, .198, .21, .24, .27], p=[.22, .30, .24, .16, .08]) * g.uniform(.97, 1.03)))
        if x + t > x1:
            return x
        l = min(depth, h * g.uniform(.62, .74))
        same = 1 if g.uniform() > .12 else int(g.integers(3, 7))               # volumes of one set
        m = mats[int(g.integers(0, len(mats)))]
        b = [] if g.uniform() < .35 else [(.14, .006), (.84, .006)] if g.uniform() < .5 else [(.72, h * .16)]
        bm_ = bands[int(g.integers(0, len(bands)))]
        for _ in range(same):
            if x + t > x1:
                return x
            q = frame(x + t / 2, z)
            spine(M, sub(q, 0, -l / 2 + g.uniform(-.012, .004), 0, g.uniform(-.8, .8)), t, l, h, m, bm_, b)
            x += t + g.uniform(.0004, .0016)
        if g.uniform() < lean and x + .10 < x1:                                # a gap with one that leans into it
            a = g.uniform(8, 17)
            tt, hh = g.uniform(.016, .030), min(room - .01, g.uniform(.19, .23))
            q = frame(x + tt / 2 + hh * math.sin(rad(a)) * 1.0, z + .001)
            spine(M, sub(q, 0, -.07, 0, 0, 0, -a), tt, .14, hh, mats[int(g.integers(0, len(mats)))], bm_, [(.8, .008)], foot=True)
            x += tt / math.cos(rad(a)) + hh * math.sin(rad(a)) + .002


def photo_frame(M, S, p, w, h, kind, lean=0, stand=False, spin=0, mat="wood_z"):
    """Photo in a frame. p: middle (hanging) or foot (standing)."""
    x, f, z = p if not stand else (p[0], p[1], p[2] + h / 2)

    def photo(d):
        g = d.rng.uniform
        b = .16 * min(d.w, d.t)
        q = b - d.rim
        d.paint("accent", q, 1.0)                                             # the picture, inside a white mount
        sky = np.maximum(q, d.y - d.t * (-.16 + .12 * g(0, 1)))
        d.paint("trim", sky, .55, .002)
        k = min(d.w, d.t)
        people = {1: [(-.14, 1.0), (.12, .92)], 2: [(-.2, 1.0), (.02, .95), (.17, .55), (.27, .45)], 3: [(0, .9)], 4: [(-.12, .55), (.12, .5)], 5: [(0, 1.15)], 6: [(-.22, .9), (-.05, .96), (.13, .9), (.26, .6)]}[kind]
        for i, (a, s) in enumerate(people):                                   # soft figures: head, hair, shoulders
            cx, base = a * d.w, -.5 * d.t + b
            hy = base + .46 * k * s
            body_ = np.maximum(np.hypot((d.x - cx) / (.135 * k * s), (d.y - base) / (.36 * k * s)) - 1, 0) * .1 * k
            d.paint("rubber" if i % 2 else "decal", np.maximum(q, body_ - .002 * K), .8, .0015)
            d.clear("trim", np.maximum(q, np.hypot(d.x - cx, (d.y - hy) * .85) - .070 * k * s))
            d.paint("thread", np.maximum(q, np.hypot(d.x - cx, (d.y - hy) * .85) - .066 * k * s), .9)
            d.paint("rubber", np.maximum(np.maximum(q, np.hypot(d.x - cx, d.y - hy - .02 * k * s) - .074 * k * s), -(d.y - hy - .026 * k * s)), .9)
    pan(M, S, x, f + .006, z, w - .02, h - .02, "photo", photo, .004, bev=.0008, step=.3, tilt=lean, spin=spin)
    q = place((x, f + .006, z), 0, lean, spin)
    b = .018
    for s in (-1, 1):
        for a, c, u, v in ((s * (w / 2 - b / 2), 0, b, h), (0, s * (h / 2 - b / 2), w - 2 * b, b)):
            box(M, (g3(*q(a, .004, c)), q.X, q.F, q.Z), (u * K, .020 * K, v * K), mat, RT, .003 * K, 1)
    pane(S, [q(-w / 2 + b, .009, -h / 2 + b), q(w / 2 - b, .009, -h / 2 + b), q(w / 2 - b, .009, h / 2 - b), q(-w / 2 + b, .009, h / 2 - b)])
    if stand:
        box(M, (g3(*q(0, -.045, -.03)), q.X, q.F, q.Z), (.04 * K, .004 * K, h * .7 * K), mat, RT, .001 * K, 1)


def child_drawing(d):
    """Our house, us, and a very large sun."""
    P = lambda *q: [(a * K, b * K) for a, b in q]
    ln = lambda pts, n="decal", w=.0013: d.paint(n, d.path(P(*pts)) - w * K, .9)
    ln([(-.09, -.055), (-.09, .0), (-.05, .035), (-.01, .0), (-.01, -.055), (-.09, -.055)])
    ln([(-.09, .0), (-.01, .0)])
    ln([(-.055, -.055), (-.055, -.025), (-.040, -.025), (-.040, -.055)])
    for i, (x, h) in enumerate(((.02, .050), (.045, .045), (.066, .028), (.083, .022))):
        ln([(x, -.055 + h * .35), (x, -.055 + h * .75)], "decal")
        ln([(x - h * .16, -.055), (x, -.055 + h * .35), (x + h * .16, -.055)], "decal")
        ln([(x - h * .2, -.055 + h * .6), (x + h * .2, -.055 + h * .6)], "decal")
        d.paint("decal", np.abs(d.disc(x * K, (-.055 + h * .88) * K, h * .12 * K)) - .001 * K, .9)
    d.paint("accent", d.disc(.085 * K, .055 * K, .017 * K), .9)
    for a in np.linspace(0, 6.283, 10)[:-1]:
        ln([(.085 + .021 * math.cos(a), .055 + .021 * math.sin(a)), (.085 + .031 * math.cos(a), .055 + .031 * math.sin(a))], "accent", .0016)
    ln([(-.115, -.057), (.115, -.056)], "accent", .002)


# --------------------------------------------------------------------- garage ---
def tool_box(M, S, p, yaw=0, mat="red_"):
    q = place(p, yaw)
    w, l, h = .46, .22, .19
    prism(M, [(-l / 2, 0), (l / 2, 0), (l / 2, h * .62), (l / 2 - .012, h * .72), (.030, h), (-.030, h), (-l / 2 + .012, h * .72), (-l / 2, h * .62)], q.F, q.Z, w, q(w / 2, 0, 0), mat, .006, 2)
    for s in (-1, 1):
        box(M, (g3(*q(s * .13, l / 2 + .004, h * .60)), q.X, q.F, q.Z), (.036 * K, .008 * K, .060 * K), "steel", RT, .002 * K, 1)
        box(M, (g3(*q(s * (w / 2 - .004), 0, h * .30)), q.X, q.F, q.Z), (.012 * K, (l + .006) * K, h * .55 * K), "black_", RT, .003 * K, 1)
    run(M, [q(-.10, 0, h - .004), q(-.09, 0, h + .040), q(.09, 0, h + .040), q(.10, 0, h - .004)], .0085, "black_", 10, .02)
    box(M, (g3(*q(0, 0, h * .66)), q.X, q.F, q.Z), ((w + .004) * K, (l + .008) * K, .006 * K), "black_", RT, .001 * K, 1)


def jerry_can(M, S, p, yaw=0, mat="red_"):
    q = place(p, yaw)
    box(M, (g3(*q(0, 0, .19)), q.X, q.F, q.Z), (.32 * K, .155 * K, .38 * K), mat, RT, .030 * K, 4)
    for s in (-1, 1):
        for a, b in (((-.10, .08), (.10, .30)), ((.10, .08), (-.10, .30))):
            run(M, [q(a[0], s * .0775, a[1]), q(b[0], s * .0775, b[1])], .008, mat, 8)
    for f in (-.045, 0, .045):
        run(M, [q(-.09, f, .375), q(-.07, f, .425), q(.05, f, .425), q(.07, f, .375)], .0085, mat, 8, .02)
    turnpart(M, [(.030, 0), (.030, .030), (.034, .032), (.034, .052), (0, .054)], q(.115, 0, .365), unit(q.Z + q.X * .5), "black_", 18)


def storage_box(M, S, q, w=.56, l=.40, h=.30, lid="pl_blue", body="frost", words=None, seed=1, lid_on=True):
    """Clear plastic box with ribs, a snap-on lid and two clips."""
    t = .006
    R = [(w * .88, l * .86, .030, 0), (w * .90, l * .88, .034, .010), (w * .975, l * .97, .036, h - .040), (w * .975, l * .97, .036, h - .036), (w, l, .040, h - .034), (w, l, .040, h - .020), (w - 2 * t, l - 2 * t, .036, h - .018), (w * .90 - 2 * t, l * .88 - 2 * t, .030, .014)]
    tub(M, q, R, body, n=5, under=True)
    g = np.random.default_rng(seed)
    for s in (-1, 1):                                                         # ribs down the long sides, handles at the ends
        for i in range(5):
            x = (i - 2) * w * .17
            o = sub(q, x, s * l * .465, h * .46, 0, -s * 3.4)
            bx(M, o, 0, 0, 0, .012, .008, h * .66, body, .002)
        bx(M, q, s * (w * .5 + .001), 0, h - .060, .018, l * .34, .014, body, .004, 2)
    if lid_on:
        tub(M, sub(q, 0, 0, h - .020), [(w + .012, l + .012, .044, -.012), (w + .016, l + .016, .046, .002), (w + .010, l + .010, .044, .014), (w - .030, l - .030, .034, .016), (w - .042, l - .042, .030, .008), (w - .30, l - .24, .024, .008), (w - .31, l - .25, .022, .013)], lid, n=5, under=False)
        for s in (-1, 1):
            bx(M, q, s * (w / 2 + .012), 0, h - .030, .010, l * .30, .050, lid, .003, 2)
    if words:
        sheet(M, S, q, 0, l * .478, h * .50, w * .42, h * .30, "paper", lambda d: [d.text(t_, 0, d.t * (.18 - .36 * i) if len(words) > 1 else 0, d.t * (.26 if len(words) > 1 else .40), 0, "decal", .18) for i, t_ in enumerate(words)], "front", .0016, .0004, .2, .001, seed=seed)


def hose_coil(M, p, R=.215, r=.0125, n=6, mat="pl_green", yaw=0):
    """Garden hose laid in a ring, its two ends loose, brass couplings."""
    x, f, z = p
    coil(M, p, R, r, n, mat, seg=9)
    q = place(p, yaw)
    e = [(R * math.cos(a) * 1.05, R * math.sin(a) * 1.05, r) for a in np.linspace(-.9, .1, 7)] + [(R * 1.20, R * .30, r), (R * 1.10, R * .72, r), (R * .74, R * 1.02, r * 1.2)]
    pipe(M, q, e, r, mat, 9)
    d = unit(np.array(g3(*q(*e[-1]))) - np.array(g3(*q(*e[-2]))))
    turnpart(M, [(r * 1.15, -.004), (r * 1.45, 0), (r * 1.45, .020), (r * 1.25, .024), (r * .8, .030), (r * .62, .075), (r * .95, .098), (r * .95, .104), (r * .5, .104)], q(*e[-1]), d, "brass", 18, caps=(False, True))
    for i in range(3):                                                        # ties
        a = 1.1 + i * 2.1
        o = place((x + R * math.cos(a), f + R * math.sin(a), z + r * n * .52), math.degrees(-a) + 90)
        P = [(0, .036 * math.cos(b), (r * n * .56 + .008) * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 17)]
        pipe(M, o, [(c, b_, max(b2, -r * n * .52 + .002)) for c, b_, b2 in P], .0035, "pl_black", 6, ends=(False, False))


def bedroll(M, p, r, L, mat, yaw=0, strap="pl_black"):
    """Rolled mat: spiral ends, two tight straps with buckles."""
    q = place(p, yaw - 90)
    P = []
    for i in range(61):
        a = i / 60 * 2 * math.pi * 4.2
        k = r * (.20 + .80 * i / 60)
        P.append((k * math.cos(a), k * math.sin(a)))
    rows = []
    for k in np.linspace(-L / 2, L / 2, 9):
        w = 1 - .05 * math.exp(-((abs(k) - L * .28) / .022) ** 2)
        out = [(a * w, b * w) for a, b in P]
        inn = [(a * (1 - .190 * r / math.hypot(a, b)), b * (1 - .190 * r / math.hypot(a, b))) for a, b in out]
        rows.append([g3(*q(k, a, b)) for a, b in out + inn[::-1]])
    grid_tube(M, rows, mat, RT, (False, False))
    n = len(P)
    for R_, s in ((rows[0], -1), (rows[-1], 1)):                              # the ends: one narrow strip that follows the spiral
        V = [np.asarray(v, float) for v in R_]
        F = [(i, i + 1, 2 * n - 2 - i, 2 * n - 1 - i) for i in range(n - 1)]
        out_ = np.asarray(g3(*q(s, 0, 0)), float) - np.asarray(g3(*q(0, 0, 0)), float)
        if np.cross(V[F[9][1]] - V[F[9][0]], V[F[9][2]] - V[F[9][0]]) @ out_ < 0:
            F = [f[::-1] for f in F]
        M.add(V, F, [[(P[j if j < n else 2 * n - 1 - j][0] * K + (0 if j < n else .004 * K), P[j if j < n else 2 * n - 1 - j][1] * K) for j in f] for f in F], mat, RT, [.4] * (2 * n))
    for s in (-1, 1):
        R = r * .965
        hug = lambda t: r * (.945 * (.20 + .80 * (3.2 + (t / 6.2832 - 3.2) % 1) / 4.2) + .002)        # the strap lies on the mat all the way round
        rg = [[g3(*q(s * L * .28 + a, (hug(t) + b) * math.cos(t), (hug(t) + b) * math.sin(t))) for a, b in ((-.013, .0), (.013, .0), (.013, .004), (-.013, .004))] for t in np.linspace(0, 6.2832, 41)]
        grid_tube(M, rg, strap, RT, (False, False))
        o = sub(q, s * L * .28, R * .72, R * .72, 0, 45)
        bx(M, o, 0, 0, .0, .040, .030, .008, strap, .002, 2)


def cordless_drill(M, q, body="pl_yellow", dark="pl_black", bit=True):
    """Cordless drill, upright on its battery. q: middle of the battery's foot, chuck to the front."""
    bx(M, q, 0, .012, .026, .076, .118, .046, dark, .008, 3)
    bx(M, q, 0, .010, .054, .066, .100, .014, body, .004, 2)
    st = [(.058, .046, .062, .000), (.075, .036, .048, -.004), (.110, .034, .044, -.010), (.145, .037, .050, -.014), (.168, .044, .068, -.012)]
    grid_tube(M, [[np.array(g3(*q(a, y + b, z))) for a, b in rounded(w, l, min(w, l) * .42, 4)] for z, w, l, y in st], body, RT)
    grid_tube(M, [[np.array(g3(*q(a, y + b, z))) for a, b in rounded(w * 1.05, l * .52, min(w, l * .5) * .42, 4)] for z, w, l, y in ((.082, .036, .048, -.022), (.110, .034, .044, -.026), (.140, .036, .050, -.030))], dark, RT)
    z = .196
    turnpart(M, [(0, -.092), (.020, -.090), (.028, -.080), (.031, -.060), (.031, .030), (.028, .052), (.025, .060)], q(0, 0, z), q.F, body, 28)
    turnpart(M, [(.0314, -.052), (.0322, -.050), (.0322, -.030), (.0314, -.028)], q(0, 0, z), q.F, dark, 28, caps=(False, False), wear=False)
    turnpart(M, [(.0252, .058), (.0262, .062), (.0262, .082), (.0240, .086)], q(0, 0, z), q.F, dark, 26)
    turnpart(M, [(.0180, .084), (.0215, .090), (.0215, .118), (.0165, .134), (.0090, .142), (.0060, .142)], q(0, 0, z), q.F, dark, 20)
    for i in range(10):
        a = i * .628
        bx(M, q, .0212 * math.cos(a), .104, z + .0212 * math.sin(a), .0026, .024, .0026, "pl_grey", .0006)
    if bit:
        turnpart(M, [(.0030, .140), (.0030, .205), (0, .211)], q(0, 0, z), q.F, "chrome", 10)
    bx(M, sub(q, 0, .030, .158, 0, 14), 0, 0, 0, .012, .014, .026, "pl_red", .003, 2)
    for s in (-1, 1):
        bx(M, q, s * .0305, -.012, z - .004, .003, .050, .016, dark, .001)
        turnpart(M, [(.0032, 0), (.0030, .0016), (0, .0018)], q(s * .0205, -.012, .150), q.X * s, "chrome", 8)


def screw(M, q, L=.030, mat="chrome", r=.0040):
    turnpart(M, [(0, 0), (r, .0004), (r * .45, .0030), (r * .42, L * .72), (0, L)], q(0, 0, r), q.X, mat, 7)


def tin(M, S, q, r=.034, h=.075, mat="pl_red", words=None, seed=1):
    turnpart(M, [(0, .001), (r * .93, .001), (r, .003), (r, h - .003), (r * .97, h), (r * .92, h - .002), (0, h - .003)], q(0, 0, 0), q.Z, mat, 26, caps=(False, False))


def pot_of_brushes(M, q, seed=1):
    turnpart(M, [(0, .001), (.040, .001), (.043, .004), (.043, .105), (.041, .107), (.039, .104), (.039, .008), (0, .007)], q(0, 0, 0), q.Z, "pl_white", 26, caps=(False, False))
    g = np.random.default_rng(seed)
    for i in range(4):
        o = sub(q, .018 * math.cos(i * 1.6), .018 * math.sin(i * 1.6), .010, math.degrees(i * 1.6) - 90, -g.uniform(6, 13))
        w = g.uniform(.020, .046)
        grid_tube(M, [[np.array(g3(*o(a, b, z))) for a, b in rounded(k, t, t * .45, 2)] for z, k, t in ((0, .010, .008), (.06, .012, .010), (.105, .018, .011), (.120, w * .8, .012))], ("pl_red", "wood_z", "pl_yellow", "wood_z")[i], RT)
        bx(M, o, 0, 0, .135, w, .014, .032, "chrome", .002), bx(M, o, 0, 0, .168, w * .96, .013, .040, "bristle_", .003, 2, taper=(.9, .5))


tinted("frost", (.42, .47, .49), (.36, .41, .43), .30, 6, .0001)
tinted("bristle_", (.090, .065, .045), (.150, .110, .075), .8, 60, .0008)
tinted("palew", (.600, .440, .270), (.490, .340, .195), .72, 18, .0006)
tinted("coffee", (.050, .026, .012), (.070, .038, .018), .14, 6, .0001)
tinted("dustw", (.560, .400, .230), (.480, .330, .180), .9, 60, .0010)


# ---------------------------------------------------------------- everyday palette ---
def daily(**more):
    """Paints, lamps and cloths that every room of this house shares."""
    p = {"red_": ((.42, .035, .028), (.32, .025, .020)), "yellow_": ((.60, .37, .035), (.48, .29, .028)), "white_": ((.62, .60, .56), (.52, .50, .46)), "black_": ((.030, .030, .032), (.020, .020, .022)), "green_": ((.050, .115, .062), (.036, .086, .048)), "blue2_": ((.045, .115, .260), (.032, .085, .200))}
    p.update(more)
    return p


COVERS = dict(cover1=((.045, .085, .070), (.070, .120, .100)), cover2=((.330, .210, .080), (.410, .280, .120)), cover3=((.050, .060, .110), (.080, .095, .160)), cover4=((.260, .055, .045), (.340, .085, .070)), cover5=((.380, .355, .300), (.480, .455, .390)),
              cover6=((.060, .058, .056), (.095, .092, .088)), cover7=((.115, .040, .055), (.165, .062, .080)), cover8=((.060, .140, .150), (.090, .190, .200)))
CASES = dict(case=((.40, .31, .15), (.32, .24, .11), (.1, .08, .05)))
for n_, a_, b_, r_, s_, u_, f_ in (("apple", (.38, .030, .022), (.46, .180, .040), .24, 9, .0001, ((.52, .36, .12), .35)), ("apple_g", (.26, .34, .055), (.36, .42, .085), .25, 9, .0001, ((.46, .48, .20), .4)), ("orange", (.66, .235, .022), (.72, .290, .036), .38, 12, .0008, None), ("banana", (.62, .42, .055), (.68, .49, .085), .45, 10, .0002, ((.16, .085, .030), .55)),
                                       ("stalk", (.090, .058, .026), (.130, .088, .040), .80, 30, .0005, None), ("juice", (.62, .27, .030), (.68, .32, .040), .10, 8, .0, None), ("tinted_glass", (.045, .055, .060), (.060, .072, .078), .08, 6, .0, None), ("soap", (.58, .52, .36), (.64, .58, .42), .42, 7, .0003, None), ("laptop_", (.30, .31, .325), (.34, .35, .365), .38, 8, .00006, None),
                                       ("rubber_w", (.56, .54, .49), (.62, .60, .55), .75, 16, .0003, None), ("ink", (.075, .075, .085), (.11, .11, .12), .8, 12, .0, None), ("print", (.62, .60, .53), (.56, .54, .47), .82, 12, .0002, None)):
    tinted(n_, a_, b_, r_, s_, u_, f_)
PLASTIC = ("pl_red", "pl_blue", "pl_green", "pl_white", "pl_black", "pl_yellow", "pl_mint", "pl_grey")
for n_, c_ in zip(PLASTIC, ((.44, .040, .032), (.045, .120, .300), (.055, .170, .075), (.64, .63, .60), (.026, .026, .028), (.62, .40, .045), (.21, .40, .37), (.20, .205, .21))):
    tinted(n_, c_, tuple(v * .86 for v in c_), .36, 9, .00010)
