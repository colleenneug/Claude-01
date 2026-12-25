# ============================================================================
#  ORACLE STRIDER  (id: strider_oracle)   the hacker, 1.80 m, A-pose
#  "The implant behind your ear is older than you."  Light ceramic armour over
#  a hooded signal coat; an alien relic grips the helmet through the hood.
# ============================================================================
ID = "strider_oracle"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = .973                                   # modelling size -> real size
SHELL, STEEL, DARK, LACQUER = "enamel", "gun", "dark", "blue"
CH, AB, LO, HD = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-spine.006"

set_arm(vec(.180, .008, 1.484), vec(.378, .026, 1.272), vec(.549, -.012, 1.088), vec(.64, -.10, -.76), .94)
CUFF = L_UP + .150                            # where the sleeve is gathered into the bracer
HEAD_K = .935                                 # helmet size
hz = lambda z: 1.585 + (z - 1.585) * HEAD_K
EYE = vec(0, -.1135, hz(1.708))               # centre of the round visor
LENS = .0455


class Polar(Ray):
    """A helmet seen from its visor: t = degrees away from straight ahead, u = degrees round
    the visor (0 up, 90 the wearer's left). The shell flows forward to meet the lens ring."""

    def P(self, t, u):
        a, b = rad(t), rad(u)
        d = vec(math.sin(a) * math.sin(b), -math.cos(a), math.sin(a) * math.cos(b))
        lo, hi = 0.0, 0.5
        for _ in range(24):
            m = (lo + hi) / 2
            if self._inside(self.c + d * m):
                lo = m
            else:
                hi = m
        if t < 60:
            k = float(smooth(60, 22, t)) ** 1.3
            lo = lo * (1 - k) + max(lo, -EYE[1] / math.cos(a)) * k
        return self.c + d * lo


def surfaces():
    s = body_surfaces(.91)
    s["coat"] = Limb([(z, (0, y, z), a, b, c, n) for z, y, a, b, c, n in (
        (.975, .008, .158, .110, .120, 2.4), (1.03, .005, .145, .106, .106, 2.3), (1.08, .003, .134, .102, .098, 2.2), (1.14, .001, .137, .105, .100, 2.2),
        (1.22, .000, .151, .113, .108, 2.3), (1.30, .002, .169, .123, .120, 2.4), (1.38, .005, .179, .125, .126, 2.4), (1.45, .009, .172, .111, .121, 2.4),
        (1.50, .012, .134, .087, .099, 2.2), (1.54, .011, .090, .074, .080, 2.0), (1.58, .006, .076, .070, .074, 2.0))])
    s["sleeve"] = Limb([(t, arm_c(t), a, b, c, 2.0) for t, a, b, c in (
        (-.05, .066, .070, .070), (0, .072, .075, .076), (.06, .070, .073, .076), (.13, .066, .069, .073), (.21, .062, .064, .070), (L_UP - .01, .060, .061, .064),
        (L_UP + .045, .063, .064, .064), (L_UP + .095, .062, .063, .062), (L_UP + .130, .054, .055, .053), (CUFF, .042, .044, .042), (CUFF + .03, .036, .038, .036))])
    s["yoke"] = Limb([(0, (.090, .006, 1.440), .055, .076, .084, 2.0), (.07, (.142, .008, 1.452), .070, .080, .085, 2.0), (.14, tuple(SH + (EL - SH) * .1), .068, .071, .073, 2.0)])
    s["seat"] = Limb([(0, (.060, .030, 1.03), .07, .07, .07, 2.0), (.08, (.074, .030, .96), .082, .08, .082, 2.0)])
    s["collar"] = Limb([(1.495, (0, .010, 1.495), .122, .100, .108, 2.1), (1.535, (0, .008, 1.535), .098, .090, .096, 2.0), (1.580, (0, .004, 1.580), .088, .090, .094, 2.0),
                        (1.625, (0, .004, 1.625), .091, .094, .100, 2.0), (1.660, (0, .006, 1.660), .097, .098, .108, 2.0)])
    s["bracer"] = Limb([(t, arm_c(t), a, b, c, 2.25) for t, a, b, c in (
        (CUFF - .035, .056, .057, .054), (CUFF, .050, .052, .049), (CUFF + .045, .044, .047, .044), (L_ARM - .012, .038, .043, .040), (L_ARM + .012, .038, .044, .041))])
    s["greave"] = Limb([(z, (x, y, z), a, b, c, 2.2) for z, x, y, a, b, c in (
        (.12, .125, .010, .042, .047, .046), (.20, .124, .010, .046, .049, .050), (.29, .122, .010, .056, .055, .064), (.37, .119, .008, .063, .062, .071),
        (.44, .117, .004, .063, .067, .065), (.50, .116, .001, .060, .068, .060))])
    s["foot"], s["ank"] = foot_surfaces(.94, .98)
    H = [(1.572, -.034, .028, .040, .040, 2.0), (1.590, -.028, .047, .072, .066, 2.05), (1.622, -.018, .066, .098, .088, 2.1), (1.668, -.009, .083, .112, .104, 2.15),
         (1.712, -.004, .092, .114, .113, 2.2), (1.756, .001, .092, .106, .114, 2.2), (1.796, .009, .081, .088, .100, 2.1), (1.826, .017, .059, .061, .072, 2.0),
         (1.841, .021, .035, .036, .043, 2.0), (1.847, .023, .006, .007, .008, 2.0)]
    s["head"] = Limb([(hz(z), (0, y, hz(z)), a * HEAD_K, b * HEAD_K, c * HEAD_K, n) for z, y, a, b, c, n in H])
    s["face"] = Polar(s["head"], (0, 0, EYE[2]))
    return s


# ---------------------------------------------------------------- artwork ---
def art_fine(line=.0060, trim=.0022, bolts=0, inlay=(), nodes=(), **k):
    """Ceramic plate: thin polished edge, one engraved border, silver signal inlay with lit nodes."""
    base = art_jog(line, trim, bolts, edge=.0006, **k)

    def art(d):
        base(d)
        W, H = d.w / 2, d.t / 2
        for pts in inlay:
            q = d.path([(x * W, y * H) for x, y in pts])
            d.sink(q - .0008, .0005, .0006)
            d.paint("trim", q - .0006, .95, .0004)
        for x, y in nodes:
            r = np.hypot(d.x - x * W, d.y - y * H)
            d.sink(r - .0026, .0007, .0006)
            d.paint("trim", np.abs(r - .0028) - .0006, .95, .0004)
            d.paint("glow", r - .0014, 1.0, .0006)
        d.scrapes(min(5, int(d.w * d.t * 110)))
        d.aged(.55)
    return art


def lit_line(d, pts, core=.0012, halo=.10):
    """Light-carrying thread: a couched silver cord with a glowing core and a soft spill on the cloth."""
    q = d.path(pts)
    d.raise_(q - .0017, .0007, .0010)
    d.paint("accent", q - .0018, .95, .0006)
    d.paint("glow", q - core / 2, 1.0, .0007)
    if halo:
        d._mask("glow", halo * np.exp(-(q / .0042) ** 2))


def lit_node(d, x, y, r=.0042):
    q = np.hypot(d.x - x, d.y - y)
    d.raise_(np.abs(q - r) - .0009, .0008, .0008)
    d.paint("accent", np.abs(q - r) - .0011, .95, .0006)
    d.paint("glow", q - r * .42, 1.0, .0008)
    d._mask("glow", .10 * np.exp(-(q / (r * 1.7)) ** 2))


def bus(d, x0, offs, nodes, stops=None):
    """Parallel traces that jog together at 45 degrees. nodes: centre line (x, y) from top to cuff.
    stops[i]: how many corners trace i follows before it ends in a node."""
    for i, o in enumerate(offs):
        pts = [(x0 + o, nodes[0][1])]
        for k in range(1, len(nodes)):
            (xa, ya), (xb, yb) = nodes[k - 1], nodes[k]
            s = np.sign(xb - xa) if abs(xb - xa) > 1e-6 else 0
            if s:                                                       # keep the spacing even through the bend
                pts[-1] = (pts[-1][0], ya + o * .414 * s)
                pts.append((x0 + xb + o, yb + o * .414 * s))
            else:
                pts.append((x0 + xb + o, yb))
            if stops and stops[i] == k:
                break
        lit_line(d, pts)
        lit_node(d, *pts[-1])


def embroidery(d, dist, run, at=.021, unit_=.052, glow=True, w=1.0):
    """Silver border: two couched cords with a woven signal line between them."""
    for c in (at - .0125, at + .0125):
        q = np.abs(dist - c) - .0009
        d.raise_(q, .0006, .0010)
        d.paint("accent", q, .95, .0007)
    X, Y = ((run / unit_) % 1.0 - .5) * unit_, dist - at
    a = unit_ / 2
    for pts in ([(-a, .0045), (-.016, .0045), (-.0085, -.0030), (.0085, -.0030), (.016, .0045), (a, .0045)], [(-a, -.0045), (-.018, -.0045), (-.0135, .0)], [(a, -.0045), (.018, -.0045), (.0135, .0)]):
        q = _seg_dist(X, Y, pts)[0] - .0008
        d.raise_(q, .0006, .0008)
        d.paint("accent", q, .95, .0006)
    r = np.hypot(X, Y - .0040)
    d.paint("accent", np.abs(r - .0030) - .0008, .95, .0006)
    if glow:
        d.paint("glow", r - .0013, .9, .0007)
        d._mask("glow", .06 * np.exp(-(r / .0050) ** 2))


def hem(d, dist, run, a=.0045):
    d.sink(np.abs(dist - a - .0016) - .0006, .0005, .0010)
    d.stitch(np.abs(dist - a), run, pitch=.0055, r=.0006)


def orbits(d, cx, cy, radii, v=.55, seed=3):
    """Pale printed rings with travelling nodes, like a signal chart."""
    r = np.hypot(d.x - cx, d.y - cy)
    ang = np.arctan2(d.y - cy, d.x - cx)
    g = np.random.default_rng(seed)
    for k, q in enumerate(radii):
        gap = np.sin(ang * (2 + k % 3) + g.uniform(0, 6)) > -.80
        d.paint("decal", np.where(gap, np.abs(r - q) - (.0010 if k % 2 else .0018), 1), v, .0008)
        for _ in range(3):
            t = g.uniform(-math.pi, math.pi)
            p = np.hypot(d.x - cx - q * math.cos(t), d.y - cy - q * math.sin(t))
            d.paint("decal", np.abs(p - .0055) - .0010, v, .0008)
            d.paint("decal", p - .0022, v, .0008)
    d.paint("decal", np.where((np.abs(((ang / rad(6)) % 1) - .5) < .10) & (r > radii[0] - .010) & (r < radii[0] - .004), -1, 1), v, .0008)


# -------------------------------------------------------------------- coat ---
SLEEVE_W, SLEEVE_H = .405, .480
TRUNK_W, TRUNK_H = .900, .640


def sleeve_art(d):
    """Signal traces from shoulder to cuff: a main bus outside, short branches front and back."""
    y1, y0 = SLEEVE_H / 2 - .055, -SLEEVE_H / 2 + .075
    s = d.flip
    bus(d, 0, [-.0150, -.0075, 0, .0075, .0150], [(0, y1), (0, .118), (.022 * s, .096), (.022 * s, .012), (-.012 * s, -.022), (-.012 * s, y0)], [5, 5, 5, 3, 1] if s > 0 else [1, 3, 5, 5, 5])
    bus(d, -.078 * s, [-.0040, .0040], [(0, .120), (0, .060), (.018 * s, .042), (.018 * s, -.050)], [3, 2])
    bus(d, .082 * s, [-.0040, .0040], [(0, .150), (0, .085), (-.016 * s, .069), (-.016 * s, -.010), (-.004 * s, -.022), (-.004 * s, -.110)], [5, 3])
    for x in (-.052, .056):                                             # tailored seams either side of the main bus
        q = np.abs(d.x - x * s)
        d.groove(q, .0007, .0009, .5)
        d.stitch(np.abs(q - .0036), d.y, pitch=.0055, r=.0005, pucker=.0010)
    for y in (.142, -.055):                                             # reinforced bands with tack stitches
        q = np.abs(d.y - y)
        d.groove(np.maximum(q, np.abs(d.x) - .165), .0006, .0007, .4)
    inner = SLEEVE_W / 2 - np.abs(d.x)
    d.stitch(np.abs(inner - .004), d.y, pitch=.0055, r=.0005)


def trunk_art(d):
    """Wrapped front, side seams and a darted back."""
    f = lambda y: .020 + .16 * np.clip(y + .10, 0, 1) ** 1.2
    edge = d.x - f(d.y)
    d.h += (.0016 * d.cov(edge, .0014)).astype(np.float32)
    d.groove(np.abs(edge), .0009, .0008, .6)
    for a in (.0045, .0085):
        d.stitch(np.abs(edge + a), d.y, pitch=.0055, r=.0005)
    for x in (.185, -.185, .33, -.33):
        q = np.abs(d.x - x)
        d.groove(q, .0007, .0009, .5)
        d.stitch(np.abs(q - .0036), d.y, pitch=.0055, r=.0005, pucker=.0010)


def coat(S, mats):
    """Bodice and sleeves as one garment, wrinkled by the cloth solver, with its own sewing pattern."""
    C = dict(torso=S["coat"], arm=S["sleeve"], leg=S["leg"], yoke=S["yoke"], seat=S["seat"], k=1.12)
    cans = {}
    if CANVASES.on:
        for key, W, H, art, flip in (("L", SLEEVE_W, SLEEVE_H, sleeve_art, 1), ("R", SLEEVE_W, SLEEVE_H, sleeve_art, -1), ("T", TRUNK_W, TRUNK_H, trunk_art, 1)):
            def go(d, art=art, flip=flip):
                d.flip = flip
                art(d)
            cans[key] = CANVASES.flat(W, H, go)
    ax = unit(WR - SH)

    def dress(ob, P):
        """Give every corner its place on the sleeve or trunk pattern."""
        me = ob.data
        lid = np.empty(len(me.vertices), np.float32)
        me.attributes["l_id"].data.foreach_get("value", lid)
        spot = {}
        for i, p in enumerate(P):
            x = abs(p[0])
            q = np.array([x, p[1], p[2]])
            t = min(max(float((q - SH) @ ax), -.05), L_ARM)
            c, T, F, R = C["arm"].frame(t)
            a = math.degrees(math.atan2(float((q - c[:3]) @ R), float((q - c[:3]) @ F))) - 90
            c, T, F, R = C["torso"].frame(min(max(p[2], .98), 1.57))
            b = math.degrees(math.atan2(float((p - c[:3]) @ R), float((p - c[:3]) @ F)))
            spot[i] = ((a + 180) % 360 - 180, t, (b + 180) % 360 - 180, p[2], p[0])
        if "Detail" in me.uv_layers:
            me.uv_layers.remove(me.uv_layers["Detail"])
        uv, cid = [], []
        for f in me.polygons:
            v = [spot[i] for i in f.vertices]
            arm = sum(lid[i] > .5 for i in f.vertices) * 2 >= len(f.vertices)
            ang = [q[0] if arm else q[2] for q in v]
            if max(ang) - min(ang) > 180:
                ang = [q + 360 if q < 0 else q for q in ang]
            key = ("L" if v[0][4] > 0 else "R") if arm else "T"
            W, H = (SLEEVE_W, SLEEVE_H) if arm else (TRUNK_W, TRUNK_H)
            cid.append(cans[key])
            for g, q in zip(ang, v):
                x = g / 360 * W * (-1 if key == "R" else 1)
                y = (.045 + H - .055 - q[1] - .005) if arm else (q[3] - .955)
                uv += CANVASES.pixel(x + W / 2, y if arm else y, W, H)
        me.uv_layers.new(name="Detail").data.foreach_set("uv", uv)
        me.uv_layers.active = me.uv_layers["UVMap"]
        me.attributes.new("cid", "INT", "FACE").data.foreach_set("value", cid)

    def tight(t, z, P):
        r = (z == 1) * np.maximum(smooth(CUFF - .012, CUFF + .008, t), .55 * smooth(.055, .010, t))
        r = np.maximum(r, (z == 1) * .8 * smooth(.012, .004, np.abs(t - .215)))             # cinched under the garter
        r = np.maximum(r, (z == 0) * np.maximum(smooth(1.13, 1.09, P[:, 2]), smooth(1.49, 1.53, P[:, 2])))
        return np.maximum(r, (z != 1) * (.30 + .35 * smooth(1.30, 1.38, P[:, 2]) * smooth(.02, -.02, P[:, 1])))      # flat under the breastplates

    pipe = lambda x: np.abs(np.sin(x)) ** .7 - .55                       # round ridges, sharp valleys

    def folds(lc, P):
        """What a tailor would see: gathers at garter, elbow and cuff, drag lines between them, sag underneath."""
        a, t, z = np.arctan2(lc[:, 1], lc[:, 0]), lc[:, 2], lc[:, 3]
        s = np.sign(P[:, 0])
        env = lambda c, w: np.exp(-((t - c) / w) ** 2)
        wob = .5 * np.sin(a * 2 + t * 21 + s) + .3 * np.sin(a * 5 - t * 33)
        arm = .0036 * pipe(a * 4.5 + wob * 1.4 + 2 * s) * (env(.180, .030) + env(.250, .030))                           # drawn in by the garter
        arm = arm + .0050 * pipe(math.pi * (t - L_UP) / .021 + 1.5 * np.cos(a) + .7 * wob) * env(L_UP + .012, .034) * (.45 + .55 * np.cos(a))     # crushed inside the elbow
        arm = arm + .0046 * pipe(a * 5.5 + wob * 1.2 + s) * smooth(L_UP + .055, L_UP + .118, t) * smooth(CUFF, CUFF - .014, t)                    # gathered into the bracer
        arm = arm + .0052 * pipe(math.pi * (t * 11 + a * .42 * s) + wob) * smooth(.03, .08, t) * smooth(.17, .11, t)                              # drag lines off the shoulder
        arm = arm + .0040 * pipe(math.pi * (t * 13 - a * .50 * s) + 1.3 * wob) * env(L_UP + .070, .030)
        sag = np.clip(-(lc[:, 1] * .72 - 0 * lc[:, 0]), 0, 1)                                                                                  # cloth hangs under the arm
        arm = arm + .0085 * sag * (env(.120, .055) + 1.15 * env(L_UP + .080, .042)) + .0045 * (env(.150, .035) + env(L_UP + .092, .024))
        q = P[:, 2]
        body = .0036 * pipe(a * 6.5 + .8 * np.sin(q * 40) + .5 * np.sin(a * 3)) * smooth(1.21, 1.13, q) * smooth(1.09, 1.12, q)                  # gathers over the sash
        side = np.abs(lc[:, 1]) ** 3
        body = body + .0042 * pipe(math.pi * (q * 13 + np.abs(a) * .9) + .6 * np.sin(a * 4 + 2)) * side * smooth(1.15, 1.22, q) * smooth(1.42, 1.34, q)
        return np.where(z == 1, arm, np.where(z == 0, body, 0))

    return undersuit(C, mats, .0125, (("torso", .98, 1.575, 44, 56, False), ("arm", -.05, CUFF + .028, 40, 28, True), ("yoke", 0, .14, 10, 24, True), ("seat", 0, .08, 6, 20, True)),
                     "cloth", "Coat", grow=.17, folds=(-.010, .011), slide=.010, follow=.85, frames=30, bend=1.6, inner=.013, crisp=140, tight_at=tight, dress=dress if CANVASES.on else None, sculpt=folds)


# ------------------------------------------------------------------ helmet ---
def disc(M, fr, R, dome, mat, bone, art, nr=8, seg=40):
    """Round domed glass with a flat canvas, so its artwork keeps perfect circles."""
    o, x, y, n = fr
    can = CANVASES.flat(2 * R, 2 * R, art) if CANVASES.on else None
    pt, uv, px = [], [], []
    for i in range(nr + 1):
        for j in range(seg if i else 1):
            r, a = R * i / nr, 2 * math.pi * j / seg
            u, v = r * math.cos(a), r * math.sin(a)
            pt.append(o + x * u + y * v + n * dome * (1 - (r / R) ** 2))
            uv.append((u, v))
            px.append(CANVASES.pixel(u + R, v + R, 2 * R, 2 * R))
    at = lambda i, j: 0 if i == 0 else 1 + (i - 1) * seg + j % seg
    F = [[0, at(1, j), at(1, j + 1), at(1, j + 2)] for j in range(0, seg, 2)]
    F += [[at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)] for i in range(1, nr) for j in range(seg)]
    if np.dot(np.cross(x, y), n) < 0:
        F = [f[::-1] for f in F]
    M.add(pt, F, [[uv[i] for i in f] for f in F], mat, bone, None, False, ((can, can), [[px[i] for i in f] for f in F]) if can is not None else None)


def art_eye(d):
    """The visor: a calm iris of light. Bright outer ring, fine radial lines, a small lit pupil."""
    r, a = np.hypot(d.x, d.y), np.arctan2(d.y, d.x)
    R = LENS
    q = r / R
    base = .04 + .17 * smooth(.25, .80, q) - .15 * smooth(.90, 1.0, q)
    base += .62 * np.exp(-((q - .800) / .035) ** 2) + .30 * np.exp(-((q - .56) / .018) ** 2) + .85 * np.exp(-((q - .175) / .040) ** 2) + .10 * np.exp(-(q / .10) ** 2)
    fine = .5 + .5 * np.cos(a * 96)
    base += .20 * smooth(.60, .64, q) * smooth(.77, .73, q) * fine ** 3
    base += .13 * smooth(.24, .30, q) * smooth(.54, .48, q) * (.5 + .5 * np.cos(a * 24)) ** 6
    d.m["glow"] = np.clip(base, 0, 1).astype(np.float32)
    seg = np.abs((a / rad(30)) % 1 - .5) * rad(30) * r
    dark = np.maximum(np.maximum(seg - .0007, r * 0 + (.60 - q) * R), (q - .92) * R)
    d.paint("decal", dark, 1.0, .0007)
    for w, t in ((.665, .0004), (.90, .0005), (.42, .0004)):
        d.paint("decal", np.abs(r - w * R) - t, .85, .0006)


def helmet(M, S):
    H, F = S["head"], S["face"]
    M.density = .6
    grid_tube(M, loft(H, 1.580, 1.850, 18, 32, -.006), DARK, HD)
    M.density = 1.5
    # one smooth crown sweeping back from the lens, two cheeks and a chin split
    lead = lambda b: 27 + 1.5 * (2 * b - 1) ** 2

    def crown(d):
        art_fine(.0050, .0020, 0)(d)
        d.groove(np.abs(d.y + .40 * d.t), .0007, .0007, .7)
        for s in (-1, 1):                                               # panel break and silver inlay run back over the temples
            q = d.path([(s * .050, -.40 * d.t), (s * .066, -.22 * d.t), (s * .066, .06 * d.t), (s * .086, .20 * d.t), (s * .086, .6 * d.t)])
            d.groove(q, .0011, .0011)
            for o, w in ((.0042, .0006), (.0062, .0003)):
                d.paint("trim", np.maximum(np.abs(q - o) - w, s * d.x - s * s * .066 - .2), .9, .0004)
            q = d.path([(s * .118, -.28 * d.t), (s * .118, -.02 * d.t), (s * .104, .08 * d.t)])
            d.sink(q - .0008, .0005, .0006)
            d.paint("trim", q - .0006, .95, .0004)
            r = np.hypot(d.x - s * .118, d.y + .28 * d.t)
            d.paint("trim", np.abs(r - .0028) - .0006, .95, .0004)
            d.paint("glow", r - .0014, 1.0, .0006)
            d.vents(s * .100, -.16 * d.t, .012, .020, 4, 0)
    plate(M, F, (27, 112), (-118.6, 118.6), .0008, .0075, SHELL, HD, bev=.0024, step=.0135, lip=.005, T0=lead, T1=soft((0, 78), (.18, 98), (.5, 112), (.82, 98), (1, 78)), art=crown)
    plate(M, F, (27, 86), (119.4, 164.5), .0004, .0070, SHELL, HD, bev=.0024, step=.0125, lip=.005, mirror=True, sided=True, T0=lead, T1=soft((0, 78), (.4, 84), (1, 66)),
          art=lambda d: (art_fine(.0048, .0020, 0, slots=[(.18 * d.side, -.06, .0135, .026, 5, -12 * d.side)])(d), d.text("E.C.", .16 * d.side * d.w, .30 * d.t, .0046) if d.side < 0 else None))
    # keel: a raised lacquer blade from the lens back over the crown, with a brow sensor
    kw = soft((0, 7.5), (.25, 11), (.7, 13), (1, 10))
    plate(M, F, (28, 110), (-12, 12), .0072, .0050, LACQUER, HD, bev=.0022, step=.0120, lip=.004, U0=lambda a: -kw(a), U1=kw, h=lambda a, b: (.0045 + .0040 * math.sin(math.pi * min(1, a * 1.2))) * (1 - abs(2 * b - 1)) ** 1.1,
          art=art_fine(.0036, .0018, 0, inlay=[[(0, -.62), (0, .9)]], glow=[(0, -.76, .0034, .0100)]))
    plate(M, F, (30, 66), (167, 193), -.0010, .0060, STEEL, HD, bev=.0020, step=.011, lip=.004, T0=30, h=lambda a, b: .0045 * (1 - abs(2 * b - 1)) * smooth(0, .4, a), art=art_fine(.0042, .0018, 0, slots=[(0, .05, .010, .016, 3, 0)]))
    # lens ring: turned steel, a thin gold band, twelve index notches
    X, Z = vec(1, 0, 0), vec(0, 0, 1)
    n = vec(0, -1, 0)
    e = LENS
    lathe(M, [(e + .0115, -.018), (e + .0115, -.001), (e + .0085, .0034), (e + .0050, .0046), (e + .0025, .0034), (e + .0010, -.0010), (e + .0010, -.0090)], EYE, n, STEEL, HD, 56, caps=(False, False))
    lathe(M, [(e + .0088, .0016), (e + .0088, .0040), (e + .0070, .0054), (e + .0062, .0040)], EYE, n, "brass", HD, 56, caps=(False, False))
    for k in range(12):
        a = rad(30 * k + 15)
        q = EYE + (X * math.cos(a) + Z * math.sin(a)) * (LENS + .0043) + n * .0044
        box(M, (q, X * math.cos(a) + Z * math.sin(a), Z * math.cos(a) - X * math.sin(a), n), (.0042, .0018, .0016), DARK, HD, .0004, 1)
    M.density = 2.1
    disc(M, (EYE + n * -.0052, X, Z, n), LENS + .0018, .0105, "visor", HD, art_eye, 9, 48)
    M.density = 1.5
    # left ear: a plain listening disc
    p, x, y, nn = on(H, 1.700, 97, .002)
    lathe(M, [(.030, 0), (.030, .008), (.026, .011), (.020, .011), (.018, .0075), (.010, .0075), (.008, .012), (.002, .0125)], p, nn, STEEL, HD, 26)
    M.density = 1.0


# ------------------------------------------------------------------- torso ---
def collar(M, S):
    """Tall split collar, open at the throat."""
    K = S["collar"]
    M.density = 1.15
    for sgn in (1,):
        plate(M, K, (1.552, 1.625), (22, 116), .001, .0065, STEEL, CH, bev=.0024, step=.019, lip=.008, back=True, mirror=True,
              U0=soft((0, 34), (.5, 24), (1, 40)), T1=soft((0, 1.578), (.3, 1.600), (.7, 1.600), (1, 1.592)), art=art_fine(.0060, .0024, 0, cuts=[[(.35, -1), (.35, 1)]], slots=[(-.35, -.1, .018, .016, 3, 0)]))
    plate(M, K, (1.545, 1.606), (120, 240), .001, .0070, SHELL, CH, bev=.0026, step=.020, lip=.008, back=True, T1=soft((0, 1.592), (.5, 1.606), (1, 1.592)), art=art_fine(.0062, .0026, 0, inlay=[[(-.7, -.8), (-.7, .3), (-.45, .6), (.45, .6), (.7, .3), (.7, -.8)]]))
    M.density = 1.0


def torso_armour(M, S):
    C = S["coat"]
    M.density = 1.15
    # breast wings: two sweeping ceramic leaves
    # upper blade follows the collar bone out to the shoulder; the breast blade slides under it
    plate(M, C, (1.300, 1.425), (12, 92), .0035, .0075, STEEL, CH, bev=.0028, step=.0195, lip=.010, mirror=True, sided=True,
          T0=[(0, 1.318), (.16, 1.298), (.52, 1.322), (1, 1.392)], T1=[(0, 1.412), (.5, 1.424), (1, 1.440)], U0=[(0, 13), (1, 9)], U1=[(0, 80), (1, 92)], h=lambda a, b: .004 * math.sin(math.pi * min(1, a * 1.3)) * bump(b, .36, .40),
          art=lambda d: (art_fine(.0070, .0030, .0024, cuts=[[(-.30 * d.side, -1), (-.30 * d.side, -.05), (-.02 * d.side, .35), (-.02 * d.side, 1)]], slots=[(.42 * d.side, -.02, .026, .018, 4, 14 * d.side)], inlay=[[(-.72 * d.side, -.55), (-.72 * d.side, .10), (-.52 * d.side, .30)]], nodes=[(-.72 * d.side, -.55)])(d),
                         None))
    plate(M, C, (1.392, 1.492), (10, 70), .0095, .0080, SHELL, CH, bev=.0030, step=.0170, lip=.010, mirror=True, sided=True,
          T0=[(0, 1.396), (.10, 1.378), (.46, 1.400), (.60, 1.418), (1, 1.452)], T1=[(0, 1.470), (.12, 1.486), (.55, 1.498), (1, 1.484)], U0=[(0, 11), (1, 13)], U1=[(0, 60), (.5, 70), (1, 66)],
          h=lambda a, b: .0045 * bump(a, .30, .30),
          art=lambda d: (art_fine(.0070, .0030, .0022, cuts=[[(.16 * d.side, -1), (.16 * d.side, -.10), (.36 * d.side, .20), (.36 * d.side, 1)]], inlay=[[(-.78 * d.side, .10), (-.20 * d.side, .10), (-.02 * d.side, -.22)]], nodes=[(-.02 * d.side, -.22)])(d),
                         emblem(d, -.21 * d.side * d.w, .19 * d.t, .0088) if d.side > 0 else d.text("STRIDER", .155 * d.w, .19 * d.t, .0046)))
    # ribs: three slim blades a side, each tucked under the one above
    for k in range(4):
        z = 1.302 - .0330 * k
        plate(M, C, (z - .03, z + .03), (7, 82 - 9 * k), .0042 - .0010 * k, .0060, LACQUER if k % 2 == 0 else STEEL, AB, bev=.0022, step=.0195, lip=.008, mirror=True,
              T0=soft((0, z - .040), (.30, z - .026), (.70, z + .006), (1, z + .044)), T1=soft((0, z - .004), (.30, z + .014), (.70, z + .036), (1, z + .052)), h=lambda a, b: .0035 * math.sin(math.pi * a), art=art_fine(.0046, .0022, 0))
    # sternum leaf with the second eye
    plate(M, C, (1.165, 1.482), (-12, 12), .010, .0085, LACQUER, CH, bev=.0028, step=.0165, lip=.008, U0=soft((0, -1.5), (.22, -6.5), (.50, -8.5), (.78, -13), (.92, -11), (1, -5)), U1=soft((0, 1.5), (.22, 6.5), (.50, 8.5), (.78, 13), (.92, 11), (1, 5)),
          h=lambda a, b: .006 * (1 - abs(2 * b - 1)) ** 1.2 * (1 - .8 * bump(a, .76, .16)), art=art_fine(.0050, .0026, 0, inlay=[[(0, -.85), (0, .12)]], nodes=[(0, -.62), (0, -.38), (0, -.14)]))
    p, x, y, n = on(C, 1.408, 0, .0185)
    lathe(M, [(.0270, -.004), (.0270, .0030), (.0245, .0055), (.0215, .0055), (.0200, .0030), (.0200, -.0010)], p, n, STEEL, CH, 32, caps=(False, False))
    lathe(M, [(.0252, .0040), (.0252, .0060), (.0238, .0068), (.0232, .0056)], p, n, "brass", CH, 32, caps=(False, False))
    M.density = 1.9
    disc(M, (p + n * .0005, x, y, n), .0205, .0045, "visor", CH, lambda d: art_core(d, .0205), 5, 32)
    M.density = 1.15
    # back: shoulder leaves and a spine of signal vertebrae
    plate(M, C, (1.180, 1.400), (100, 166), .0020, .0070, LACQUER, CH, bev=.0028, step=.0215, lip=.010, mirror=True, U0=[(0, 154), (.30, 134), (.62, 108), (1, 100)], U1=[(0, 163), (1, 160)],
          art=art_fine(.0070, .0028, 0, cuts=[[(-1, .10), (.35, .10), (.62, -.20), (.62, -1)]], slots=[(.10, .42, .036, .020, 4, 0)]))
    plate(M, C, (1.275, 1.462), (104, 165), .0085, .0078, SHELL, CH, bev=.0030, step=.0200, lip=.010, mirror=True, U0=[(0, 150), (.24, 134), (.42, 112), (1, 104)], U1=[(0, 162), (.2, 164), (1, 164)], h=lambda a, b: .005 * math.sin(math.pi * a) * math.sin(math.pi * b),
          art=art_fine(.0075, .0030, .0024, cuts=[[(-1, .16), (-.25, .16), (.02, -.12), (.02, -1)]], inlay=[[(.62, -.70), (.62, .30), (.40, .52), (-.35, .52)]], nodes=[(-.35, .52), (.62, -.70)]))
    for k in range(10):
        z = 1.092 + k * .0385
        w = 7.5 + 2.6 * math.sin(math.pi * k / 9)
        plate(M, C, (z, z + .043), (180 - w, 180 + w), .0055 + .0008 * (k % 2), .0100, STEEL if k % 2 else DARK, LO if k < 3 else AB if k < 6 else CH, bev=.0024, step=.0145, lip=.006,
              T0=[(0, z + .008), (.5, z - .004), (1, z + .008)], T1=[(0, z + .045), (.5, z + .034), (1, z + .045)], h=lambda a, b: .0055 * (1 - abs(2 * b - 1)), art=art_fine(0, .0022, 0, glow=[(0, -.05, .0026, .0125)] if k % 2 else ()))
    M.density = 1.0


def art_core(d, R):
    q = np.hypot(d.x, d.y) / R
    a = np.arctan2(d.y, d.x)
    g = .14 + .75 * np.exp(-((q - .72) / .07) ** 2) + .95 * np.exp(-(q / .26) ** 2) + .18 * smooth(.35, .45, q) * smooth(.62, .54, q) * (.5 + .5 * np.cos(a * 12)) ** 3
    d.m["glow"] = np.clip(g * smooth(1.0, .92, q), 0, 1).astype(np.float32)
    d.paint("decal", np.abs(q - .50) * R - .0004, .9, .0005)


def pauldrons(M, S):
    """Three overlapping petals a side, each drawn to a point."""
    c = SH + vec(.004, -.002, .004)
    P = Ball(c, (.099, .100, .094), n=2.1)
    UB = "DEF-upper_arm.L"
    neg = lambda f: (lambda a: -f(a))
    tip = lambda lo, drop: (lambda b: lo - drop * (1 - abs(2 * b - 1)) ** 1.3)
    kw = dict(mirror=True, back=True, lip=.009, step=.0195)
    w = soft((0, 18), (.18, 34), (.5, 44), (1, 42))
    plate(M, P, (-46, 6), (-46, 46), -.0050, .0065, STEEL, UB, bev=.0024, T0=tip(-34, 24), U0=neg(w), U1=w, art=art_fine(.0052, .0024, 0), **kw)
    w = soft((0, 20), (.18, 40), (.5, 52), (1, 50))
    plate(M, P, (-18, 46), (-54, 54), .0005, .0070, LACQUER, UB, bev=.0026, T0=tip(-10, 24), U0=neg(w), U1=w, h=lambda a, b: .003 * bump(b, .5, .16), art=art_fine(.0060, .0026, 0, inlay=[[(-.62, .1), (-.25, -.42), (0, -.62), (.25, -.42), (.62, .1)]], nodes=[(0, -.62)]), **kw)
    w = soft((0, 22), (.16, 44), (.45, 58), (.75, 54), (1, 26))
    plate(M, P, (16, 112), (-58, 58), .0065, .0080, SHELL, UB, bev=.0030, T0=tip(24, 25), U0=neg(w), U1=w, sided=True, h=lambda a, b: .005 * bump(b, .5, .14) * smooth(1, .5, a),
          art=lambda d: (art_fine(.0080, .0030, 0, inlay=[[(-.70, .28), (-.42, -.10), (-.16, -.52)], [(.70, .28), (.42, -.10), (.16, -.52)]], nodes=[(-.16, -.52), (.16, -.52)])(d), emblem(d, 0, .02 * d.t, .0165) if d.side < 0 else d.text("03", 0, .02 * d.t, .022)), **kw)


# -------------------------------------------------------------------- arms ---
def art_screen(d):
    """Live data-pad: scope ring, waveform, columns of code and a status bar."""
    g = lambda q, v=1.0: d.paint("glow", q, v, .0004)
    W, H = d.w / 2, d.t / 2
    d.m["glow"] = np.zeros_like(d.x)
    d._mask("glow", .05 + .05 * (np.abs((d.y / .0011) % 1 - .5) > .25))
    fr = d.box(0, 0, 2 * W - .006, 2 * H - .006, 0, .002)
    g(np.abs(fr) - .00025, .8)
    cy = .40 * H
    r = np.hypot(d.x + .30 * W, d.y - cy)
    a = np.arctan2(d.y - cy, d.x + .30 * W)
    for q in (.0060, .0105, .0145):
        g(np.abs(r - q) - .00028, .75)
    g(np.where(np.abs(((a / rad(15)) % 1) - .5) < .08, np.abs(r - .0128) - .0009, 1), .9)
    sweep = ((a + 2.2) % (2 * math.pi)) / (2 * math.pi)
    d._mask("glow", np.where(r < .0144, .45 * np.clip(sweep * 1.6 - .6, 0, 1) ** 2, 0))
    for px, py in ((.004, .005), (-.006, .003), (.002, -.008)):
        g(np.hypot(d.x + .30 * W - px, d.y - cy - py) - .0009)
    rng = np.random.default_rng(12)
    for i in range(9):                                                  # code beside the scope
        x, y = .14 * W, cy + .0145 - i * .0036
        for _ in range(3):
            L = rng.uniform(.0015, .0065)
            if x + L > .84 * W:
                break
            g(d.box(x + L / 2, y, L, .0011), rng.uniform(.45, .95))
            x += L + .0013
    y0 = -.22 * H
    wave = y0 + .0070 * np.sin(d.x * 520) * np.exp(-(d.x / .010) ** 2) + .0016 * np.sin(d.x * 1450)
    g(np.maximum(np.abs(d.y - wave) - .00055, np.abs(d.x) - .84 * W))
    for y in (y0 - .0105, y0 + .0105):
        g(np.maximum(np.abs(d.y - y) - .0002, np.abs(d.x) - .84 * W), .45)
    d.text("LISTEN", -.30 * W, -.62 * H, .0052, name="glow")
    for i in range(6):
        g(d.box((.32 + .09 * i) * W, -.62 * H + .0005 * i, .0016, .0018 + .0010 * i), .95 if i < 4 else .3)
    g(np.maximum(np.abs(d.y + .84 * H) - .0010, np.maximum(np.abs(d.x) - .84 * W, d.x - .35 * W)), .8)
    d.m["glow"] *= .60


def arms(M, S, mats):
    B = S["bracer"]
    FB, HB = "DEF-forearm.L", "DEF-hand.L"
    F0, F1 = CUFF - .028, L_ARM - .006
    # sleeve garters above and below the elbow
    for t in (.215,):
        surf_strap(M, S["sleeve"], [(t, 24 * i) for i in range(16)], .0030, .014, .0030, "leather", "DEF-upper_arm.L", n=18, mirror=True)
        buckle(M, on(S["sleeve"], t, 40, .0065, up=-HAND), .020, .022, "DEF-upper_arm.L", True)
    # bracers: outer leaf over an inner shell, rolled cuff at the top
    plate(M, B, (F0, F1), (184, 356), .000, .0065, DARK, FB, bev=.0024, step=.019, lip=.008, mirror=True, art=art_fine(.0060, .0026, 0, slots=[(0, 0, .016, .036, 5, 0)]))
    plate(M, B, (F0 - .012, F1), (2, 178), .001, .0070, SHELL, FB, bev=.0026, step=.018, lip=.008, mirror=True, T0=soft((0, F0 + .010), (.5, F0 - .022), (1, F0 + .010)), T1=soft((0, F1 - .004), (.5, F1 + .008), (1, F1 - .004)),
          art=art_fine(.0062, .0026, 0, inlay=[[(-.70, -.85), (-.70, .35), (-.40, .72)], [(.70, -.85), (.70, .35), (.40, .72)]], nodes=[(-.40, .72), (.40, .72)]))
    plate(M, B, (F1 - .017, F1 - .004), (3, 177), .0085, .0035, STEEL, FB, bev=.0013, step=.022, lip=.003, mirror=True, art=art_fine(0, .0014, 0))
    # right arm: induction coils and a glass capacitor
    for k in range(3):
        t = F0 + .030 + k * .020
        plate(M, B, (t, t + .011), (34, 146), .0090, .0065, "brass" if k == 1 else STEEL, FB, bev=.0022, step=.020, lip=.004, mirror="R", art=art_fine(0, .0016, 0))
    a, b = (B.P(t, 90) + B.N(t, 90) * .0185 for t in (F0 + .024, F0 + .090))
    tube(M, [a, (a + b) / 2, b], .0042, "light", FB, 10, 6, mirror="R")
    for q in (a, b):
        lathe(M, [(.0070, -.006), (.0078, -.004), (.0078, .004), (.0070, .006)], q, b - a, STEEL, FB, 14, "R")
    # left arm: the data-pad
    fr = on(B, (F0 + F1) / 2 + .001, 84, .0095)
    o, x, y, n = fr
    at = lambda u, v, w: o + x * u + y * v + n * w
    M.density = 1.6
    plate(M, Flat(fr), (-.0600, .0600), (-.0350, .0350), 0, .0110, STEEL, FB, bev=.0034, step=.020, lip=.004, U0=soft((0, -.030), (.10, -.035), (.90, -.035), (1, -.030)), U1=soft((0, .030), (.10, .035), (.90, .035), (1, .030)),
          art=art_jog(0, .0024, .0020, sink=[(0, .13, .415, .39, 0, .0016)]))
    plate(M, Flat((at(0, .0078, .0098), x, y, n)), (-.0415, .0415), (-.0265, .0265), 0, .0016, "visor", FB, bev=.0007, step=.014, lip=.002, art=art_screen)
    for i in range(4):                                                  # keys under the screen
        box(M, (at(-.0195 + .013 * i, -.0445, .0115), x, y, n), (.0095, .0095, .0030), DARK, FB, .0010, 1)
    for i, (u, m_) in enumerate(((-.0195, "light"), (.0195, "brass"))):
        box(M, (at(u, -.0445, .0133), x, y, n), (.0042, .0010, .0008), m_, FB, .0002, 1)
    lathe(M, [(.0068, -.003), (.0068, .0030), (.0058, .0042), (.0020, .0042)], at(.0355, .030, .0055), x, STEEL, FB, 16)
    lathe(M, [(.0040, -.002), (.0040, .010), (.0028, .012), (.0022, .030), (.0010, .031)], at(-.026, .058, .0060), y, DARK, FB, 10)
    M.density = 1.0
    c = [at(.020, -.058, .005), at(.022, -.072, .010), at(.014, -.088, .008), WR - PALM_N * .026 + HAND * .012]
    tube(M, c, .0026, "hose", FB, 6, 12, weights=lambda f: {FB: 1 - f, HB: f})


def signal_gloves(M, mats):
    """Thin leather gloves; each fingertip wears a silver contact thimble."""
    q = HK
    M.density = 1.45
    palm = gloves(M, mats, .0050)
    HB = "DEF-hand.L"
    oval = dict(T0=lambda b: .16 * (2 * b - 1) ** 2, T1=lambda b: 1 - .16 * (2 * b - 1) ** 2)
    plate(M, palm, (.004 * q, .082 * q), (40, 140), .002, .0052, SHELL, HB, bev=.0020, step=.0135, lip=.006, mirror=True, U0=soft((0, 74), (.4, 50), (.85, 40), (1, 46)), U1=soft((0, 106), (.4, 130), (.85, 140), (1, 134)),
          h=lambda a, b: .003 * bump(b, .5, .25) * a, art=art_fine(.0046, .0020, 0, inlay=[[(0, -.8), (0, -.1), (-.45, .45)], [(0, -.1), (.45, .45)], [(0, -.1), (0, .55)]], nodes=[(-.45, .45), (.45, .45), (0, .55)]))
    for nm, J in fingers():
        th = nm == "thumb"
        r = q * (.0124 if th else (.0095 if nm == "f_pinky" else .0107))
        if not th:
            kn = Ball(J[0] - PALM_N * .001, (.0142 * q, .0130 * q, .0122 * q), out=tuple(-PALM_N), up=tuple(-HAND), side=tuple(-Y_))
            plate(M, kn, (-44, 40), (-54, 54), .0006, .0030, STEEL, "DEF-%s.01.L" % nm, bev=.0015, step=.0095, lip=.002, mirror=True, U0=lambda a: -54 + 14 * (2 * a - 1) ** 2, U1=lambda a: 54 - 14 * (2 * a - 1) ** 2,
                  T0=lambda b: -44 + 16 * (2 * b - 1) ** 2, T1=lambda b: 40 - 14 * (2 * b - 1) ** 2, art=art_jog(0, .0015, 0))
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            want = -PALM_N if not th else vec(.35, -.55, .5)
            up = unit(want - d * np.dot(want, d))
            f0, f1 = (.34, .92) if k == 0 and not th else (.12, .90) if k < 2 else (.18, 1.16)
            at = lambda f, s_: (f, tuple(a + (b - a) * (f0 + (f1 - f0) * f)), r * s_, r * s_, r * s_, 2.1)
            fl = Limb([at(0, 1.0), at(.6, .97), at(1, .96 if k < 2 else .60)], front=tuple(up))
            w = 62 if k < 2 else 118
            plate(M, fl, (0, 1), (-w, w), .0006, .0030, LACQUER if k == 1 else STEEL, "DEF-%s.0%d.L" % (nm, k + 1), bev=.0014, step=.0105, lip=.002, mirror=True, **oval,
                  h=(lambda a_, b_: .0010 * bump(b_, .5, .22) * math.sin(math.pi * a_)) if k < 2 else None, art=art_jog(0, .0015, 0, glow=[(0, .10, .0034, .0011)] if k == 2 and not th else ()))
    M.density = 1.0


# -------------------------------------------------------------------- belt ---
def sash_art(d):
    """Wound cloth sash: pulled pleats that wander along the waist, gathered and creased."""
    for k in range(9):
        y0 = (-.44 + .108 * k) * d.t
        y = d.y - y0 - .0052 * np.sin(d.x * (7 + 2 * k) + k * 1.7) - .0014 * np.sin(d.x * 37 + k)
        s = np.clip(.55 + .70 * np.sin(d.x * (6 + 3 * k) + 2.3 * k), .10, 1)
        d.h += (s * (.0025 * np.exp(-np.maximum(y, 0) / .0046) * (y > 0) - .0017 * np.exp(-(y / .0021) ** 2))).astype(np.float32)
    for _ in range(30):                                                 # short pulls across the weave
        x, y, a, h = d.rng.uniform(-.5, .5) * d.w, d.rng.uniform(-.36, .36) * d.t, d.rng.uniform(.25, .7) * d.rng.choice([-1, 1]), d.rng.uniform(.010, .024)
        u, v = (d.x - x) * math.cos(a) + (d.y - y) * math.sin(a), (d.y - y) * math.cos(a) - (d.x - x) * math.sin(a)
        d.h -= (.0016 * np.exp(-(v / .0021) ** 2) * np.exp(-(u / h) ** 4)).astype(np.float32)
    for s in (-1, 1):
        d.stitch(np.abs(d.y - s * (d.t / 2 - .0035)), d.x, pitch=.0055, r=.0005)


def around(S, z, off, n, start=0):
    T = S["coat"]
    a = [start + 360 * i / (n - 1) for i in range(n)]
    return [T.P(z, u) + T.N(z, u) * off for u in a], [unit(T.N(z, u) * vec(1, 1, 0)) for u in a]


def sash_band(M, S):
    """The sash is a real band of cloth, wound three times so each turn lies over the last."""
    n, h_ = 57, .096
    P, N = around(S, 1.082, .004, n, 180)
    L = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(n - 1))
    can = CANVASES.flat(L, h_, sash_art) if CANVASES.on else None
    prof = [(-.048, -.004), (-.047, .0040), (-.034, .0080), (-.0175, .0105), (-.0160, .0062), (-.001, .0088), (.0150, .0108), (.0165, .0064), (.033, .0085), (.047, .0040), (.048, -.004)]
    tilt = lambda i, z: .0085 * math.sin(2 * math.pi * i / (n - 1) + 1.1 + 40 * z) * max(0.0, 1 - abs(z) / .047)      # the turns cross at a slant
    lean = lambda z: .10 * z if z > 0 else -.32 * z                       # follows the hip below, the ribs above
    V, uv, px = [], [], []
    for i in range(n):
        for z, o in prof:
            z += tilt(i, z)
            V.append(P[i] + N[i] * (o + lean(z)) + vec(0, 0, z))
            x = L * i / (n - 1)
            uv.append((x, z + o * .5))
            px.append(CANVASES.pixel(x, z + h_ / 2, L, h_))
    m = len(prof)
    F = [[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(n - 1) for j in range(m - 1)]
    q = [V[k] for k in F[3]]
    if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), N[0]) < 0:
        F = [f[::-1] for f in F]
    M.add(V, F, [[uv[k] for k in f] for f in F], "sash", [{LO: .5, "DEF-spine": .5}] * len(V), None, False, ((can, can), [[px[k] for k in f] for f in F]) if can is not None else None)


def belt_kit(M, S):
    T, PE = S["coat"], "DEF-spine"
    P, N = around(S, 1.052, .0195, 41)
    strap(M, P, N, .034, .0050, "leather", PE, 41)
    fr = on(T, 1.052, 0, .0225)
    o, x, y, n = fr
    lathe(M, [(.0290, 0), (.0290, .0045), (.0262, .0080), (.0222, .0080), (.0205, .0050), (.0205, .0020)], o, n, STEEL, PE, 32, caps=(True, False))
    lathe(M, [(.0275, .0055), (.0275, .0080), (.0258, .0092), (.0250, .0078)], o, n, "brass", PE, 32, caps=(False, False))
    plate(M, Flat((o + n * .002, x, y, n)), (-.0150, .0150), (-.0150, .0150), 0, .0035, LACQUER, PE, bev=.0012, step=.02, lip=.002, art=lambda d: (d.paint("trim", d.rim - .0012), emblem(d, 0, -.0005, .0085)))
    rows = ((42, .046, .066, .026, "soft"), (68, .052, .078, .032, "soft"), (-44, .050, .072, .030, "soft"), (-76, .060, .086, .034, "soft"), (-108, .040, .058, .026, "hard"), (142, .056, .070, .030, "soft"))
    for u, w, h_, d, kd in rows:
        pouch(M, on(T, 1.030, u, .024 + d / 2), w, h_, d, PE, kd)
    for u in (25, 55, -28, -60, -93, 105, -140, 165):
        plate(M, Flat(on(T, 1.052, u, .0245)), (-.020, .020), (-.0050, .0050), 0, .0035, "brass", PE, bev=.0012, step=.04, lip=.002)
    # three data keys on cords at the left hip: each one belonged to a ship
    for k, (u, L) in enumerate(((92, .066), (97, .088), (102, .058))):
        q = on(T, 1.040, u, .031)
        a = q[0]
        b = a + vec(.006 + .004 * k, 0, -.030 - .010 * k)
        tube(M, [a + vec(-.003, 0, .010), a, b], .0012, "leather", PE, 5, 7)
        plate(M, Flat((b - vec(0, 0, L / 2), q[1], q[2], q[3])), (-L / 2, L / 2), (-.0060, .0060), -.0022, .0044, (STEEL, "brass", SHELL)[k], PE, bev=.0012, step=.02, lip=.002,
              U1=[(0, .0060), (.10, .0060), (.11, .0030), (.24, .0030), (.25, .0060), (.38, .0060), (.39, .0038), (.50, .0038), (.51, .0060), (1, .0060)], art=art_fine(0, .0012, 0, glow=[(0, .70, .0040, .0016)]))


# -------------------------------------------------------------------- legs ---
def legs(M, S):
    L, G = S["leg"], S["greave"]
    TH, SHN = "DEF-thigh.L", "DEF-shin.L"
    plate(M, L, (.655, .880), (-34, 92), .004, .0080, SHELL, TH, bev=.0030, step=.0225, lip=.010, mirror=True, sided=True, T0=soft((0, .735), (.30, .672), (.48, .652), (.70, .690), (1, .770)), T1=soft((0, .800), (.4, .868), (.75, .884), (1, .850)),
          h=lambda a, b: .005 * bump(b, .45, .30) * math.sin(math.pi * a),
          art=lambda d: (art_fine(.0085, .0030, 0, inlay=[[(-.72, .20), (-.35, .20), (-.12, -.14), (-.12, -.72)], [(.75, .30), (.30, .30), (.10, .02), (.10, -.55)]], nodes=[(-.12, -.72), (.10, -.55)])(d), d.text("EC-03", .24 * d.w, -.05 * d.t, .0105, -90) if d.side < 0 else None))
    plate(M, L, (.640, .760), (-30, 62), .0005, .0070, LACQUER, TH, bev=.0026, step=.024, lip=.008, mirror=True, T0=soft((0, .690), (.42, .626), (1, .690)), art=art_fine(.0062, .0026, 0))
    for z in (.690, .800):
        surf_strap(M, L, [(z, 86 + 14.5 * i) for i in range(17)], .003, .020, .0034, "leather", TH, n=14, mirror=True)
        buckle(M, on(L, z, 150, .006), .022, .028, TH, True)
    # knee: pointed two-part cop
    K = Ball(vec(.115, .004, .505), (.071, .078, .062), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.1)
    w = soft((0, 14), (.3, 46), (.6, 54), (1, 16))
    plate(M, K, (-56, 58), (-54, 54), .001, .0080, STEEL, SHN, bev=.0028, step=.0195, lip=.008, mirror=True, back=True, U0=lambda a: -w(a), U1=w, h=lambda a, b: .008 * bump(b, .5, .16) * math.sin(math.pi * a), art=art_fine(.0062, .0028, 0))
    w2 = soft((0, 5), (.35, 26), (.65, 26), (1, 5))
    plate(M, K, (-34, 42), (-28, 28), .0125, .0060, SHELL, SHN, bev=.0022, step=.016, lip=.005, mirror=True, U0=lambda a: -w2(a), U1=w2, h=lambda a, b: .007 * (1 - abs(2 * b - 1)), art=art_fine(.0048, .0022, 0, nodes=[(0, -.45)]))
    # greave: long front leaf, calf shell
    w3 = soft((0, 60), (.25, 66), (.7, 62), (1, 20))
    plate(M, G, (.150, .468), (-68, 68), .001, .0085, SHELL, SHN, bev=.0032, step=.0245, lip=.010, mirror=True, T0=soft((0, .166), (.5, .146), (1, .166)), U0=lambda a: -w3(a), U1=w3, h=lambda a, b: .009 * (1 - abs(2 * b - 1)) ** 1.6,
          art=art_fine(.0085, .0032, 0, inlay=[[(-.50, .62), (-.50, -.10), (-.28, -.34), (-.28, -.82)], [(.50, .62), (.50, -.10), (.28, -.34), (.28, -.82)]], nodes=[(-.50, .62), (.50, .62)], glow=[(0, .48, .0030, .020)]))
    plate(M, G, (.175, .430), (92, 268), -.001, .0075, DARK, SHN, bev=.0028, step=.027, lip=.010, mirror=True, T1=soft((0, .395), (.5, .440), (1, .395)), T0=soft((0, .185), (.5, .165), (1, .185)), art=art_fine(.0080, .0030, 0, cuts=[[(0, -1), (0, 1)]], slots=[(-.5, .25, .022, .030, 4, 0), (.5, .25, .022, .030, 4, 0)]))
    for z in (.225, .350):
        for u0 in (62, 262):
            surf_strap(M, G, [(z, u0 + 9 * i) for i in range(5)], .004, .015, .0032, "leather", SHN, n=6, mirror=True)


def boots(M, S, mats):
    Ft, A = S["foot"], S["ank"]
    SHN, FT, TO = "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
    boot_shell(M, S, mats, voxel=.0090)
    surf_strap(M, A, [(.128 + .008 * math.cos(rad(a)), a) for a in range(-180, 181, 24)], .003, .017, .0036, "leather", FT, n=17, mirror=True)
    buckle(M, on(A, .132, 66, .0058), .021, .023, FT, True)
    neg = lambda f: (lambda a: -f(a))
    plate(M, A, (.120, .205), (-46, 46), .004, .0070, STEEL, SHN, bev=.0024, step=.018, lip=.006, mirror=True, T0=soft((0, .150), (.5, .108), (1, .150)), h=lambda a, b: .004 * (1 - abs(2 * b - 1)), art=art_fine(.0052, .0024, 0))
    plate(M, Ft, (.112, .196), (-96, 96), .000, .0070, SHELL, TO, bev=.0026, step=.0165, lip=.007, mirror=True, T0=soft((0, .104), (.5, .136), (1, .104)), T1=.190, art=art_fine(.0058, .0026, 0, inlay=[[(-.45, -.55), (0, -.05), (.45, -.55)]]))
    for k in range(3):
        a = .000 + k * .036
        w = 56 + 6 * k
        plate(M, Ft, (a, a + .046), (-w, w), .0050 - .0012 * k, .0060, (LACQUER, STEEL, LACQUER)[k], FT, bev=.0020, step=.019, lip=.006, mirror=True, T0=soft((0, a - .010), (.5, a + .006), (1, a - .010)), T1=soft((0, a + .030), (.5, a + .052), (1, a + .030)),
              h=lambda a, b: .004 * (1 - abs(2 * b - 1)), art=art_fine(.0046, .0022, 0))
    plate(M, Ft, (-.086, -.020), (-114, 114), .001, .0075, STEEL, FT, bev=.0026, step=.019, lip=.006, mirror=True, T0=-.080, T1=soft((0, -.006), (.5, -.026), (1, -.006)), art=art_fine(.0056, .0026, 0, slots=[(0, 0, .020, .014, 3, 0)]))
    for u in (90, 270):
        p, x, y, n = on(A, .100, u, .004)
        lathe(M, [(.0175, 0), (.0175, .005), (.014, .008), (.009, .008), (.007, .0105), (.002, .011)], p, n, STEEL, FT, 18, True)
    sole(M, FT, TO, kx=.94, tread=.016)


# ----------------------------------------------------------- skirt and hood ---
def skirt(parts, S, mats, Ms):
    """Long split coat skirts: two flared panels, open at the front and vented at the back."""
    proxy = cloth_proxy(parts, .016, .006)
    nu, nv = 57, 73
    neck, angle = .420, 1.02
    length = soft((0, .560), (.14, .640), (.45, .720), (.80, .800), (.95, .850), (1, .830))
    Q = pattern(nv, nu, neck, angle, length)
    hub = Q[int(.62 * nv), -1] - (Q.reshape(-1, 2).min(0) + Q.reshape(-1, 2).max(0)) / 2
    z0 = 1.046
    out = []
    for sd in (1, -1):
        G = np.zeros((nv, nu, 3))
        for i in range(nu):
            a = i / (nu - 1)
            u = 15 + (184 - 15) * a
            p, n = S["coat"].P(z0, u), unit(S["coat"].N(z0, u) * vec(1, 1, 0))
            for j in range(nv):
                d = length(a) * j / (nv - 1)
                rip = (.013 * math.sin(a * 27 + sd) + .007 * math.sin(a * 53 + 2 * sd)) * min(1, d / .25)
                G[j, i] = (p + n * (.010 + .345 * d * (1 + .25 * math.cos(rad(u)) ** 2) + rip + (.004 if sd < 0 and a > .9 else 0)) - vec(0, 0, .940 * d)) * vec(sd, 1, 1)
        pins = np.zeros((nv, nu))
        pins[0], pins[1:3] = 1, .7
        out.append(uncrumple(hang_cloth(G, 52, .9, .5, pins, .015), 3, 23))
    discard(proxy)

    def art(d):
        e = d.edge
        side, run = e["first"]
        hd, hr = e["hem"]
        turn = np.minimum(side, hd)                                     # border runs down the front edge and along the hem
        embroidery(d, turn, np.where(side < hd, run, hr + .60), .026)
        hem(d, turn, np.where(side < hd, run, hr))
        for c in (.060, .064):
            q = np.abs(turn - c) - .0006
            d.paint("accent", q, .9, .0006)
        hem(d, *e["last"])
        for f in (-.17, .17):                                           # shaping seams
            q = np.abs(d.x - f * (neck + angle * np.clip(d.y.max() - d.y, 0, 1)) * 1.0)
            d.groove(q, .0007, .0009, .5)
            d.stitch(np.abs(q - .0036), d.y, pitch=.0055, r=.0005, pucker=.0010)
        orbits(d, *hub, (.040, .062, .095, .140, .172, .225), .55)      # centred on the vent, so both panels make one chart
        d.m["decal"] = d.m["decal"] * np.clip((turn - .068) / .004, 0, 1)

    def weights(sd):
        def w(p, v, a):
            """The belt holds the top; below it each panel is carried by its own leg."""
            leg = float(smooth(0, .12, v))
            knee = .85 * float(smooth(.610, .300, p[2]))
            s = ".L" if sd > 0 else ".R"
            r = {"DEF-spine": 1 - leg, "DEF-thigh" + s: leg * (1 - knee), "DEF-shin" + s: leg * knee}
            return {b: x for b, x in r.items() if x > .004}
        return w
    for sd, P in zip((1, -1), out):
        cloth_panel(Ms, P, Q, art, weights(sd), "cloth", "lining", .0034, (0, 0, .8), settle=0, trim=True)
    log("skirts draped")
    return out


def mantle(parts, S, mats, Ms):
    """Short shoulder cape at the root of the hood, falling to a point behind."""
    proxy = cloth_proxy(parts, .011, .002, .002)
    nu, nv = 97, 37
    length = soft((0, .100), (.10, .150), (.28, .165), (.42, .190), (.5, .235), (.58, .190), (.72, .165), (.90, .150), (1, .100))
    Q = pattern(nv, nu, .600, 3.30, length)
    st, di, ln = [], [], []
    for i in range(nu):
        e = i / (nu - 1)
        u = 9 + 342 * e
        p, n = S["collar"].P(1.555, u), unit(S["collar"].N(1.555, u) * vec(1, 1, 0))
        st.append(p + n * .009 + vec(0, 0, .008 * abs(math.sin(rad(u)))))
        di.append(n + vec(0, 0, -.6))
        ln.append(length(e))
    G = lay_cloth(proxy, st, di, ln, nv, .0085, .035)
    for _ in range(3):                                                  # ease neighbours into one another
        G[:, 1:-1] = (G[:, :-2] + 2 * G[:, 1:-1] + G[:, 2:]) / 4
    e, v = np.linspace(0, 1, nu)[None, :], np.linspace(0, 1, nv)[:, None]
    lift = v ** 1.3 * smooth(0, .10, np.minimum(e, 1 - e)) * np.maximum(0, .0075 * np.sin(e * 62) + .0045 * np.sin(e * 101 + 1) + .003)
    G += lift[..., None] * unit(vec(0, 0, 1)) + (lift * .8)[..., None] * (np.array(di) * vec(1, 1, 0))[None]
    pins = np.zeros((nv, nu))
    for i, k in enumerate((.60, .45, .30, .15)):                         # the front corners are weighted and hang flat
        pins[:, i] = pins[:, -1 - i] = k
    pins[0], pins[1] = 1, .6
    P = hang_cloth(G, 14, 8, .35, pins, near=.003)
    q = np.minimum(e, 1 - e)
    P = ease_cloth(P, proxy, .22 + .78 * smooth(.24, .12, q) * np.ones_like(v), 22, .0065)
    discard(proxy)

    def art(d):
        dist, run = d.edge["hem"]
        embroidery(d, dist, run, .024)
        hem(d, dist, run)
        for k in ("first", "last"):
            hem(d, *d.edge[k])

    def weights(p, v, a):
        s = ".L" if p[0] > 0 else ".R"
        q = vec(abs(p[0]), p[1], p[2])
        k = .55 * float(smooth(.135, .205, q[0]))
        c = .35 * float(smooth(.08, .16, q[0])) * (1 - k)
        return {b: x for b, x in {CH: 1 - k - c, "DEF-shoulder" + s: c, "DEF-upper_arm" + s: k}.items() if x > .004}
    cloth_panel(Ms, P, Q, art, weights, "cloth", "lining", .0030, (0, .01, 1.38))
    log("mantle draped")
    return P


def hood(parts, S, mats, Ms):
    """Raised hood: one folded rectangle sewn up the back, resting on the crown of the helmet."""
    proxy = cloth_proxy(parts, .011, .002, .002)
    nu, nv = 97, 41
    J = [0, .25, .5, .75, 1]
    h3 = lambda rows, j: hermite(J, [vec(*r) for r in rows], j)
    base = lambda j: h3([(.064, -.100, 1.546), (.104, -.050, 1.556), (.112, .010, 1.562), (.088, .078, 1.560), (.0, .122, 1.552)], j)
    low = lambda j: h3([(.101, -.078, 1.634), (.114, -.032, 1.642), (.119, .024, 1.650), (.096, .098, 1.650), (.0, .150, 1.644)], j)
    mid = lambda j: h3([(.111, -.066, 1.724), (.116, -.020, 1.732), (.118, .034, 1.738), (.100, .108, 1.738), (.0, .166, 1.728)], j)
    top = lambda j: h3([(.082, -.058, 1.818), (.084, -.012, 1.826), (.084, .040, 1.828), (.070, .106, 1.818), (.0, .164, 1.796)], j)
    ridge = lambda j: h3([(0, -.060, 1.866), (0, -.008, 1.876), (0, .046, 1.876), (0, .102, 1.860), (0, .152, 1.828)], j)
    G = np.zeros((nv, nu, 3))
    for r in range(nv):
        j = r / (nv - 1)
        a, b, c, d, e = base(j), low(j), mid(j), top(j), ridge(j)
        m = vec(-1, 1, 1)
        G[r] = path_points([a, b, c, d, e, d * m, c * m, b * m, a * m], nu)
        q = np.linspace(-1, 1, nu)                                      # soft folds fall from the crown to the neck
        G[r] += unit(vec(0, 1, 0)) * (.0050 * np.cos(q * 2.6 * math.pi) * math.sin(math.pi * j))[:, None]
        G[r, :, 0] *= 1 + .055 * math.sin(math.pi * j) * math.sin(j * 5 * math.pi)
    wide = [float(np.sum(np.linalg.norm(np.diff(G[r], axis=0), axis=1))) for r in range(nv)]
    deep = float(np.mean(np.sum(np.linalg.norm(np.diff(G, axis=0), axis=2), axis=0)))
    Q = np.array([[((i / (nu - 1) - .5) * wide[r], -deep * r / (nv - 1)) for i in range(nu)] for r in range(nv)])
    pins = np.zeros((nv, nu))
    pins[:] = .04
    pins[0] = .85                                                       # a wired front edge
    pins[1] = .45
    pins[-1] = .40
    pins[:, 0] = pins[:, -1] = 1
    pins[:, 1] = pins[:, -2] = .5
    P = hang_cloth(G, 34, 5, .30, pins, .006, .003)
    w = np.full((nv, nu), .55)
    w[:3] = .9                                                          # the wired edge runs in one clean line
    w[:, :2] = w[:, -2:] = 0
    P = ease_cloth(P, proxy, w, 12, .0085, keep=0)
    discard(proxy)

    def art(d):
        dist, run = d.edge["top"]
        embroidery(d, dist, run, .021)
        hem(d, dist, run)
        q = np.abs(d.x)                                                 # crown seam
        d.groove(q, .0008, .0010, .5)
        d.stitch(np.abs(q - .0040), d.y, pitch=.0055, r=.0005, pucker=.0010)
        hem(d, *d.edge["hem"])

    def weights(p, v, a):
        k = float(smooth(1.590, 1.665, p[2]))
        n = float(smooth(1.555, 1.610, p[2]))
        return {b: x for b, x in {HD: k, "DEF-spine.005": (1 - k) * n, CH: (1 - k) * (1 - n)}.items() if x > .004}
    cloth_panel(Ms, P, Q, art, weights, "cloth", "lining", .0032, (0, .01, 1.72), sewn=True)
    log("hood draped")
    return P


# ------------------------------------------------------------------- relic ---
def relic_shader(N):
    """Something grown, not built: dark bronze over violet-black, verdigris in the hollows, light in the cracks."""
    a, b, c = N.noise(22, 6, .62), N.noise(60, 5, .6), N.noise(9, 4)
    cell = N.voronoi(62, "DISTANCE_TO_EDGE")
    crack = N.mul(N.step(.034, .012, cell), N.step(.63, .70, N.noise(13, 4, .6)))
    ridge = N.step(.50, .60, N.geo.outputs["Pointiness"])
    hollow = N.step(.88, .40, N.ao(.014))
    col = N.mix(N.step(.36, .64, a), (.036, .024, .040), (.098, .056, .030))
    col = N.mix(N.mul(N.step(.45, .70, c), .55), col, (.034, .060, .078))
    col = N.mix(N.mul(hollow, N.step(.35, .60, b)), col, (.060, .165, .140))
    col = N.mix(N.mul(N.mul(ridge, .6), N.step(.42, .62, b)), col, (.300, .190, .095))
    r = N.lerp(N.mul(ridge, .5), N.add(.46, N.mul(N.sub(b, .5), .45)), .28)
    h = N.add(N.mul(N.step(0, .10, cell), .00045), N.add(N.mul(b, .0005), N.mul(crack, -.0006)))
    return dict(color=N.mix(crack, col, (.01, .02, .02)), metal=N.lerp(hollow, .88, .35), rough=r, height=h, emit=N.mix(crack, (0, 0, 0), (.05, .50, .72)), power=5.0, round=0)


def relic(M, HP, S):
    """The salvaged implant: a spiral shell whose claws hold the helmet through the hood."""
    nv, nu = HP.shape[:2]
    N = np.cross(np.gradient(HP, axis=0), np.gradient(HP, axis=1))
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    if np.sum(N * (HP - vec(0, .01, 1.72))) < 0:
        N = -N
    flat_, nrm = HP.reshape(-1, 3), N.reshape(-1, 3)

    def skin(p, off):
        """The point on the hood nearest p, lifted off the cloth."""
        w = 1 / (np.linalg.norm(flat_ - p, axis=1) + .004) ** 4
        w /= w.sum()
        return w @ flat_ + unit(w @ nrm) * off, unit(w @ nrm)

    o, n = skin(vec(-.125, .040, 1.728), .002)
    n = unit(n * vec(1, 1, .5))
    y = unit(vec(0, 0, 1) - n * n[2])
    x = np.cross(y, n)                                                  # x runs toward the face on the right-hand side
    if x[1] > 0:
        x = -x
    at = lambda u, v, w: o + x * u + y * v + n * w
    M.density = 1.7
    # seat: a worn bronze collar sewn round the opening in the hood
    lathe(M, [(.0430, -.004), (.0440, .0015), (.0415, .0050), (.0360, .0060), (.0320, .0040)], o, n, DARK, HD, 36, caps=(True, True))
    for k in range(8):
        a = rad(45 * k + 12)
        lathe(M, [(.0026, .003), (.0026, .0064), (.0014, .0074)], at(.0392 * math.cos(a), .0392 * math.sin(a), 0), n, STEEL, HD, 7, wear=False)
    # shell: a ribbed horn wound one and three quarter times, opening downward and back
    turn, pts, rr = 1.80, [], []
    for i in range(25):
        f = i / 24
        a = rad(205) - 2 * math.pi * turn * (1 - f)
        r = .0050 + .0245 * f ** 1.15
        pts.append(at(r * math.cos(a), r * math.sin(a), .0165 + .0080 * (1 - f)))
        rr.append((f, .0032 + .0112 * f ** 1.1))
    pts += [at(-.0325, -.0290, .0160), at(-.0350, -.0440, .0130)]
    tube(M, pts, [(q * .90, r) for q, r in rr] + [(.95, .0150), (1, .0172)], "relic", HD, 14, ribs=30, rib_depth=.13, caps=(True, False))
    mouth, down = pts[-1], unit(pts[-1] - pts[-2])
    lathe(M, [(.0168, -.002), (.0150, -.004), (.0120, -.010), (.0060, -.013)], mouth, down, "light", HD, 14, wear=False, caps=(False, True))
    lathe(M, [(.0052, .014), (.0044, .0190), (.0018, .0212)], at(0, 0, .010), n, "light", HD, 12, wear=False)
    # claws reach out over the cloth; the front pair closes on the bare temple
    for a, L, w, lift in ((8, .076, .0062, .010), (48, .066, .0055, .010), (92, .058, .0050, .009), (140, .050, .0046, .008), (-34, .068, .0056, .009)):
        c, s = math.cos(rad(a)), math.sin(rad(a))
        q = [at(.026 * c, .026 * s, .014), at(.040 * c, .040 * s, .0215)]
        for f, up in ((.62, .0100), (.86, .0045), (1.0, .0010)):
            b = rad(a + 16 * (f - .4))
            p, m = skin(at(L * f * math.cos(b), L * f * math.sin(b), 0), up)
            if p[1] < -.060:                                            # past the edge of the hood: bite the helmet itself
                t = S["head"]
                z = min(max(p[2], 1.60), 1.84)
                u = 270 + math.degrees(math.atan2(-(p[1] + .004), .093))
                p = t.P(z, u) + t.N(z, u) * (.010 + up * .5)
            q.append(p)
        tube(M, q, [(0, w), (.35, w * .95), (.75, w * .60), (1, .0010)], "relic", HD, 9, ribs=7, rib_depth=.08, caps=(True, True))
    # three listening spines swept back above the hood
    for a, L, r, bend in ((112, .165, .0042, .030), (128, .120, .0036, .024), (98, .085, .0030, .012)):
        c, s = math.cos(rad(a)), math.sin(rad(a))
        b = at(.030 * c, .030 * s, .016)
        d = x * c + y * s
        q = [b, b + d * L * .35 + n * .012, b + d * L * .72 + n * .016 - x * bend * .45, b + d * L + n * .012 - x * bend]
        tube(M, q, [(0, r * 1.5), (.12, r), (.6, r * .66), (1, r * .28)], "relic", HD, 7, ribs=6, rib_depth=.10)
        lathe(M, [(.0014, -.004), (.0022, .001), (.0016, .008), (.0004, .012)], q[-1], q[-1] - q[-2], "light", HD, 7, wear=False)
    # crystal growth between shell and seat
    g = np.random.default_rng(8)
    for k in range(7):
        a = rad(235 + 22 * k)
        d = unit(x * math.cos(a) + y * math.sin(a) + n * g.uniform(.5, 1.1))
        L = g.uniform(.008, .017)
        lathe(M, [(.0028, 0), (.0034, L * .55), (.0004, L)], at(.030 * math.cos(a), .030 * math.sin(a), .004), d, "light" if k % 3 == 0 else "relic", HD, 6, wear=False)
    # cables out of the mouth, down the hood and into the collar
    for k, (r, dy, dz, m) in enumerate(((.0054, .000, 0, "hose"), (.0040, .017, .010, "hose"), (.0040, -.015, .004, "hose"), (.0024, .028, .016, "brass"))):
        st = mouth - down * .008 + x * (.0045 - .0045 * k) + n * (.003 - .002 * k)
        p1, _ = skin(vec(-.13, .058 + dy * .7, 1.650 + dz), r + .003)
        p2, _ = skin(vec(-.13, .036 + dy, 1.606 + dz * .5), r + .004)
        p3 = vec(-.112 + .004 * k, .012 + dy, 1.578)
        p4 = vec(-.098 + .004 * k, .004 + dy * .8, 1.548)
        tube(M, [st, st + down * .022, p1, p2, p3, p4], r, m, "x", 8, 26, ribs=13 if k == 0 else 0, rib_depth=.12,
             weights=lambda f: {HD: 1 - float(smooth(.40, .80, f)), CH: float(smooth(.40, .80, f))}, caps=(True, True))
        if k in (1, 2):
            q = (p1 + p2) / 2
            lathe(M, [(r * 1.5, -.007), (r * 1.7, -.005), (r * 1.7, .005), (r * 1.5, .007)], q, p2 - p1, STEEL, HD, 10)
    M.density = 1.0


def torque(M, S):
    """Silver neck ring over the seam between hood and cape; its ends are lit."""
    K = S["collar"]
    P = [K.P(1.556, u) * vec(1.24, 1.15, 1) + vec(0, 0, -.004 + .012 * abs(math.sin(rad(u)))) for u in range(24, 337, 24)]
    P = [q + vec(0, -.010, -.004) * max(0, math.cos(rad(24 * i + 24))) for i, q in enumerate(P)]
    P = [q + vec(0, .010, 0) * max(0, -math.cos(rad(24 * i + 24))) for i, q in enumerate(P)]   # clear of the hood seam
    tube(M, P, .0078, STEEL, CH, 12, 40, ribs=18, rib_depth=.05)
    for a, b in ((P[0], P[1]), (P[-1], P[-2])):
        d = unit(a - b)
        lathe(M, [(.0098, -.012), (.0112, -.009), (.0112, .004), (.0092, .008), (.0062, .009)], a, d, "brass", CH, 18)
        lathe(M, [(.0064, .008), (.0058, .0135), (.0022, .0155)], a, d, "light", CH, 12, wear=False)


# ------------------------------------------------------------------- build ---
CYAN = (.045, .50, .74)
ORACLE_COLOURS = dict(
    paint=((.265, .305, .350), (.165, .198, .238)), second=((.012, .021, .048), (.007, .012, .028)), aged=(.400, .435, .465), rust=((.030, .030, .032), (.016, .017, .020)), burnt=True, chip=((.060, .064, .072), (.27, .28, .30)), mark=(.030, .040, .060), mark2=(.46, .54, .60), accent=((.040, .26, .34), (.060, .34, .42)),
    steel=((.120, .128, .142), (.205, .215, .232)), dark=((.026, .029, .036), (.052, .057, .068)), primer=(.050, .056, .068), streak=(.22, (.120, .120, .118)), grime=.95, dust=.40, wear=-.012,
    glow=CYAN, visor=((.001, .024, .046), (.050, .470, .640), (.000, .009, .018)), cloth_glow=CYAN, thread=(.150, .175, .215),
    cloth=((.0052, .0086, .0245), (.0092, .0160, .0410), (.030, .048, .098), (.0018, .0030, .0090), (.0070, .0085, .0150)), cloth_mark=(.085, .125, .200),
    sash=((.030, .040, .060), (.056, .072, .100), (.130, .155, .195), (.009, .012, .019), (.024, .028, .036)), lining=((.020, .085, .100), (.034, .120, .135), (.075, .200, .215)),
    trim=((.34, .38, .43), (.60, .65, .70)), trim_metal=.55, hem=(.46, .16),
    hide=((.017, .012, .011), (.048, .031, .024), (.165, .105, .070), (.24, .170, .120), (.008, .006, .005)),
    hidebot=((.014, .014, .016), (.036, .034, .036), (.17, .155, .14), (.075, .068, .060)))


def build_strider_oracle():
    new_scene("Strider Oracle")
    CANVASES.reset()
    mats = soldier_materials(**ORACLE_COLOURS)
    mats["relic"] = material("Relic", relic_shader, "hard")
    S = surfaces()
    suit, suit_hi = undersuit(S, mats, .0155, (("torso", .885, 1.02, 12, 40, False), ("leg", .955, .085, 48, 28, True), ("glute", 0, .13, 10, 20, True)))
    ct, ct_hi = coat(S, mats)
    U, A, D, X, K = Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
    helmet(U, S)
    collar(K, S)
    torso_armour(U, S)
    legs(D, S)
    boots(D, S, mats)
    up, lo, co = U.build("Torso", mats), D.build("Legs", mats), K.build("Collar", mats)
    log("armour modelled")
    R_, C_ = (Mesh(), Mesh()), (Mesh(), Mesh())
    skirt([ct, suit, *lo.values()], S, mats, R_)
    MP = mantle([ct, up["hard"]], S, mats, C_)
    cape = C_[0].build("tmp", mats)["cape"]
    HP = hood([ct, up["hard"], co["hard"], cape], S, mats, C_)
    discard(cape)
    arms(A, S, mats)
    signal_gloves(A, mats)
    pauldrons(A, S)
    sash_band(C_[0], S)
    sash_band(C_[1], S)
    belt_kit(X, S)
    relic(X, HP, S)
    torque(X, S)
    ar, ex = A.build("Arms", mats), X.build("Kit", mats)
    sk, sk_hi = R_[0].build("Skirt", mats)["cape"], R_[1].build("Skirt_detail", mats)["cape"]
    hd, hd_hi = C_[0].build("Hood", mats)["cape"], C_[1].build("Hood_detail", mats)["cape"]
    sets = {"oracle_armour": [(up["hard"], None), (co["hard"], None), (ar["hard"], None), (lo["hard"], None), (ex["hard"], None)], "oracle_coat": [(ct, ct_hi), (hd, hd_hi)], "oracle_robe": [(sk, sk_hi)],
            "oracle_gear": [(suit, suit_hi), (ar["soft"], None), (lo["soft"], None), (ex["soft"], None)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    CANVASES.finish(every, mats.values())
    joints = soldier_joints(shoulder_L=((.020, -.010, 1.480), (.160, .010, 1.497)))
    joints, extra = scale_up(every, joints, [], SIZE)
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Oracle", joints, extra)
    skin_suit(suit, rig)
    skin_suit(ct, rig)
    return dict(rig=rig, sets=sets, mats=mats, power={k: 2.8 for k in sets}, cull=("Skirt",), whole=("Hood",), folds=("Skirt",), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_strider_oracle(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
