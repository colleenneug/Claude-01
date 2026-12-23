# ============================================================================
#  THE CONDUCTOR  (id: conductor)   leader of the Cybers, 3 m, A-pose, boss
#  Built like an instrument: the waist of a violin, strings of light over a
#  bridge on the breastbone, a lyre for a crown. Plum robes hang from it all,
#  and rings of notes turn in the air around the shoulders.
# ============================================================================
ID = "conductor"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = 1.277                                  # modelling size -> real size
CH, AB, LO, HD, NK, PE = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-spine.006", "DEF-spine.005", "DEF-spine"
SB, UB, FB, HB = "DEF-shoulder.L", "DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"
TH, SHN, FT, TO = "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
RA, RB, RC, S1, S2 = "DEF-ring_a.L", "DEF-ring_b.L", "DEF-ring_c.L", "DEF-sleeve_a.L", "DEF-sleeve_b.L"
for _s in ".L", ".R":                          # rings and sleeves turn and swing on their own
    EXTRA_BONES.update({"DEF-ring_a" + _s: "DEF-shoulder" + _s, "DEF-ring_b" + _s: "DEF-shoulder" + _s, "DEF-ring_c" + _s: "DEF-upper_arm" + _s,
                        "DEF-sleeve_a" + _s: "DEF-upper_arm" + _s, "DEF-sleeve_b" + _s: "DEF-forearm" + _s})
LACQUER, PLUM, DARK, ROSE, GOLD, SWORD = "enamel", "gun", "dark", "third", "bronze", "sword"

set_arm(vec(.186, .010, 1.495), vec(.372, .036, 1.262), vec(.540, -.022, 1.048), vec(.50, -.12, -.86), 1.10)
X_, Z_, FW = vec(1, 0, 0), vec(0, 0, 1), vec(0, -1, 0)
ridge = lambda hgt, w=.5: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1) / w))


def fingers():
    """Long spider fingers, held as if a beat is about to fall: the index leads, the others follow."""
    out = []
    for nm, y, l, back, spread, curl in (("f_index", -.031, .150, .088, -.15, (3, 8, 9)), ("f_middle", -.010, .170, .093, -.03, (11, 16, 14)),
                                         ("f_ring", .011, .160, .090, .07, (19, 23, 17)), ("f_pinky", .030, .126, .080, .19, (24, 27, 19))):
        p = WR + (HAND * back + Y_ * y) * HK - PALM_N * .002
        d = unit(HAND + Y_ * spread)
        J, ang = [p], 0.0
        for k, f in enumerate((.42, .32, .26)):
            ang += curl[k]
            p = p + unit(d * math.cos(rad(ang)) + PALM_N * math.sin(rad(ang))) * l * HK * f
            J.append(p)
        out.append((nm, J))
    p = WR + (HAND * .024 - Y_ * .028 + PALM_N * .010) * HK
    d = unit(HAND * .66 - Y_ * .66 + PALM_N * .34)
    J = [p]
    for k, f in enumerate((.050, .050, .042)):
        d = unit(d + HAND * .20 * k + PALM_N * .05 * k)
        p = p + d * f * HK
        J.append(p)
    out.append(("thumb", J))
    return out


def surfaces():
    s = body_surfaces(.84)
    row = lambda rows: Limb([(z, (0, y, z), a, b, c, n) for z, y, a, b, c, n in rows])
    s["torso"] = row([(.870, .010, .100, .080, .092, 2.3), (.94, .008, .126, .092, .106, 2.4), (1.02, .002, .106, .084, .088, 2.3), (1.10, .000, .086, .078, .076, 2.2), (1.20, -.004, .108, .090, .088, 2.3),
                      (1.32, -.006, .144, .108, .106, 2.4), (1.42, -.002, .156, .104, .110, 2.5), (1.50, .006, .136, .082, .098, 2.3), (1.55, .010, .076, .062, .072, 2.1), (1.62, .002, .047, .048, .052, 2.0), (1.70, -.004, .043, .045, .048, 2.0)])
    s["chest"] = row([(1.170, -.002, .098, .086, .088, 2.3), (1.25, -.008, .122, .106, .104, 2.4), (1.34, -.011, .150, .122, .118, 2.5), (1.42, -.009, .168, .120, .122, 2.6), (1.49, .000, .164, .102, .117, 2.5),
                      (1.545, .008, .128, .080, .100, 2.3), (1.585, .010, .086, .066, .082, 2.1)])
    s["belly"] = row([(.985, .002, .126, .100, .102, 2.4), (1.05, .000, .104, .088, .088, 2.3), (1.11, .000, .094, .084, .082, 2.3), (1.17, -.002, .104, .092, .088, 2.3), (1.24, -.007, .130, .112, .102, 2.4)])
    s["hips"] = row([(.850, .006, .104, .092, .098, 2.3), (.900, .006, .142, .114, .122, 2.4), (.960, .004, .150, .118, .124, 2.5), (1.010, .002, .132, .106, .108, 2.4), (1.055, .000, .112, .094, .096, 2.3), (1.100, .000, .102, .090, .090, 2.3)])
    s["collar"] = row([(1.500, .010, .146, .104, .126, 2.3), (1.555, .012, .106, .088, .108, 2.2), (1.620, .018, .104, .094, .116, 2.1), (1.720, .034, .134, .112, .146, 2.1), (1.840, .058, .178, .130, .186, 2.1), (1.940, .078, .214, .140, .214, 2.1)])
    s["thigh"] = Limb([(z, (x, y, z), a, b, c, n) for z, x, y, a, b, c, n in ((.530, .113, -.002, .054, .062, .058, 2.3), (.62, .111, -.004, .064, .074, .068, 2.3), (.74, .107, -.006, .076, .086, .080, 2.4), (.85, .101, -.003, .082, .090, .088, 2.4), (.93, .094, .002, .080, .086, .090, 2.3))])
    s["greave"] = Limb([(z, (x, y, z), a, b, c, n) for z, x, y, a, b, c, n in ((.095, .126, .012, .038, .044, .046, 2.2), (.18, .125, .012, .040, .046, .052, 2.3), (.28, .123, .010, .050, .056, .070, 2.4), (.37, .120, .006, .058, .062, .078, 2.4), (.45, .118, .003, .058, .064, .066, 2.4), (.52, .116, .000, .054, .062, .056, 2.3))])
    arm = lambda rows: Limb([(t, arm_c(t), a, b, c, n) for t, a, b, c, n in rows])
    s["upper"] = arm([(.020, .058, .060, .058, 2.2), (.09, .058, .060, .058, 2.3), (.18, .050, .052, .052, 2.2), (L_UP - .02, .044, .046, .046, 2.1)])
    s["vam"] = arm([(L_UP + .012, .046, .048, .046, 2.2), (L_UP + .070, .054, .056, .052, 2.3), (L_UP + .140, .048, .050, .046, 2.3), (L_UP + .215, .038, .042, .038, 2.2), (L_ARM + .012, .040, .046, .042, 2.2)])
    s["foot"] = Limb([(t, (.128, -t, z), a, b, c, n) for t, z, a, b, c, n in ((-.090, .052, .026, .036, .026, 2.3), (-.050, .058, .040, .060, .032, 2.4), (.010, .058, .044, .060, .034, 2.4), (.080, .048, .046, .042, .030, 2.4),
                                                                               (.150, .038, .040, .028, .024, 2.3), (.210, .032, .022, .018, .018, 2.1), (.240, .030, .010, .010, .012, 2.0))], front=(0, 0, 1))
    s["head"] = row([(1.632, -.050, .010, .014, .022, 2.0), (1.655, -.044, .032, .042, .044, 2.0), (1.700, -.032, .054, .070, .066, 2.05), (1.750, -.024, .067, .084, .086, 2.1), (1.800, -.016, .072, .086, .100, 2.1), (1.845, -.006, .067, .076, .100, 2.05),
                     (1.882, .008, .047, .052, .076, 2.0), (1.900, .018, .014, .016, .024, 2.0)])
    s["dome"] = Ray(s["head"], (0, .004, 1.790))
    s["pad"] = Ball(SH + vec(.022, .000, .010), (.092, .092, .080), n=2.4)
    q = HK
    s["palm"] = Limb([(t * q, tuple(WR + HAND * t * q), a * q, b * q, c * q, n) for t, a, b, c, n in ((-.040, .026, .032, .030, 2.1), (0, .024, .032, .030, 2.2), (.030, .023, .040, .036, 2.4), (.060, .020, .045, .042, 2.6), (.088, .016, .043, .042, 2.6), (.104, .011, .038, .036, 2.4))])
    return s


# ---------------------------------------------------------------- artwork ---
def lyre(d, cx, cy, s, name="accent", v=1.0, deep=.0010, k=1.0):
    """The Conductor's mark: a lyre whose strings run on past the frame."""
    x, y = np.abs(d.x - cx) / s, (d.y - cy) / s
    horn_ = _seg_dist(x, y, [(.02, -.92), (.30, -.86), (.56, -.56), (.60, -.18), (.44, .22), (.36, .56), (.50, .84), (.70, .92)])
    sd = horn_[0] - .070 * k * np.clip(1.25 - .75 * horn_[1] / 2.2, .35, 1)
    sd = np.minimum(sd, np.maximum(np.abs(y - .50) - .045 * k, x - .56))
    for q in (0, .17):
        sd = np.minimum(sd, np.maximum(np.abs(x - q) - .024 * k, np.maximum(-.74 - y, y - (1.30 - q))))
    sd = np.minimum(sd, np.hypot(x, y + 1.10) - .085 * k) * s
    if deep:
        d.sink(sd, deep, .0009)
    return d.paint(name, sd + .0002, v, .0007)


def f_hole(d, cx, cy, h, flip=1, lit=1.0):
    """The sound-hole of a violin cut through the breastplate, with the song burning behind it."""
    pts = _smooth_path([(.150, .335), (.175, .440), (.085, .500), (-.015, .425), (-.022, .250), (.0, 0), (.022, -.250), (.015, -.425), (-.085, -.500), (-.175, -.440), (-.150, -.335)], 44)
    P = [(cx + flip * p[0] * h, cy + p[1] * h) for p in pts]
    dist, arc = _seg_dist(d.x, d.y, P)
    f = arc / (float(arc.max()) + 1e-6)
    sd = dist - h * (.0095 + .0265 * np.sin(math.pi * np.clip(f, 0, 1)) ** 2)
    for s in (-1, 1):
        sd = np.minimum(sd, np.hypot(d.x - cx - s * flip * .118 * h, d.y - cy - s * .345 * h) - .042 * h)
    sd = np.minimum(sd, np.maximum(np.abs(d.y - cy) - .0085 * h, np.abs(d.x - cx) - .062 * h))
    d.raise_(sd - .0032, .0008, .0016)
    d.paint("accent", np.abs(sd - .0022) - .0007, 1.0, .0005)
    d.sink(sd, .0052, .0012)
    d.paint("cut", sd - .0002, .96)
    d.m["glow"] = np.maximum(d.m.get("glow", 0), (lit * np.clip(-(sd + .0008) / (.020 * h), 0, 1) ** .7).astype(np.float32))


def art_score(line=.0078, trim=.0032, wire=True, scrolls=(), holes=(), mark=None, pits=.35, **k):
    """Lacquered plate of an instrument: honed rim, two gold wires, staves of music cut into the skin."""
    base = art_shell(0, trim, pits=pits, **k)

    def art(d):
        base(d)
        if line and d.r > line + .003:
            d.groove(np.abs(d.rim - line), .0010, .0012)
            if wire and d.r > line + .008:
                q = np.abs(d.rim - line - .0036)
                d.sink(q - .0008, .0006, .0006)
                d.paint("accent", q - .0007, 1.0, .0005)
        for cx, cy, h, flip, lit in holes:
            f_hole(d, cx * d.w / 2, cy * d.t / 2, h, flip, lit)
        for a in scrolls:
            volute(d, a[0] * d.w / 2, a[1] * d.t / 2, *a[2:])
        if mark:
            lyre(d, mark[0] * d.w / 2, mark[1] * d.t / 2, mark[2])
        d.aged(.25)
    return art


def volute(d, x, y, s, rot=0.0, flip=1, w=.0010, name="accent"):
    """Gold scroll, as on the head of a violin, with two leaves."""
    c, k = math.cos(rad(rot)), math.sin(rad(rot))
    clear = .0070 - d.rim

    def put(pts, w):
        q = d.path([(x + s * (a * c - flip * b * k), y + s * (a * k + flip * b * c)) for a, b in pts])
        sd = np.maximum(q - w, clear)
        d.sink(sd, .0008, .0007)
        d.paint(name, sd + .0002, 1.0, .0005)
    stem = [(.70 * t, .16 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)]
    for i in range(1, 31):
        t = i / 30
        a, r = rad(-90 + 680 * t), .20 * (1 - t) ** .9 + .012
        stem.append((.70 + r * math.cos(a), .20 + r * math.sin(a)))
    put(stem, w * 1.1)
    for t, L, a in ((.22, .30, 62), (.50, .26, -48)):
        px, py = .70 * t, .16 * math.sin(math.pi * t)
        e = (math.cos(rad(a)), math.sin(rad(a)))
        put([(px + e[0] * L * q + .16 * L * q * q, py + e[1] * L * q * (1 - .35 * q)) for q in (0, .35, .7, 1)], w * .8)


def art_mask(d):
    """No mouth, no nose: a lantern of rose glass. Two long eyes, and strings running down from them like tears."""
    W, T = d.w / 2, d.t / 2
    x, y = d.x / W, d.y / T
    rim = np.clip(d.rim / .013, 0, 1) ** 1.2
    n = .5 + .5 * np.sin(d.y * 95 + 3 * np.sin(d.x * 70)) * np.sin(d.x * 120 + 2 * np.sin(d.y * 41))
    g = (.105 + .150 * np.exp(-(x / .55) ** 2 - ((y - .15) / .60) ** 2) + .035 * n) * rim
    core = np.zeros_like(d.x)
    for s in (-1, 1):
        a, b = s * (d.x - s * .47 * W), d.y - .245 * T
        a, b = a * math.cos(rad(25)) + b * math.sin(rad(25)), -a * math.sin(rad(25)) + b * math.cos(rad(25))
        lid = np.abs(a / (.39 * W)) ** 1.9 + np.abs((b - .0010) / (.056 * T * (1 - .35 * a / (.39 * W)))) ** 1.7 - 1
        sd = lid * .0052
        d.raise_(sd - .0030, .0007, .0018)
        d.paint("cut", np.abs(sd - .0024) - .0016, 1.0, .0009)
        g = np.where(sd < .0040, g * np.clip(np.abs(sd - .0022) / .0018, .10, 1), g)
        g = np.maximum(g, np.clip(-sd / .0016, 0, 1))
        core = np.maximum(core, np.clip(-(sd + .0012) / .0034, 0, 1) * .85)
        for k in range(4):                                                  # tears: four strings a side, with notes on them
            x0, x1 = s * W * (.25 + .135 * k), s * W * (.050 + .062 * k)
            y0, y1 = (.135 + .034 * k) * T, (-.84 + .05 * k) * T
            t = np.clip((y0 - d.y) / (y0 - y1), 0, 1)
            q = np.abs(d.x - (x0 + (x1 - x0) * t ** .8))
            on_ = (d.y < y0) & (d.y > y1)
            line = np.where(on_, q - .00055, 1)
            d.sink(line, .0006, .0006)
            g = np.maximum(g, np.where(on_, (.62 - .30 * t) * np.clip(1.5 - q / .00080, 0, 1), 0))
            for f in d.rng.uniform(.12, .86, 2):
                yy = y0 + (y1 - y0) * f
                xx = x0 + (x1 - x0) * f ** .8
                e = np.hypot((d.x - xx) / .0021, (d.y - yy) / .0036) - 1
                g = np.maximum(g, np.clip(-e * 2.5, 0, 1) * .95)
    seam_ = np.abs(d.x) - .0007                                             # one dark join down the middle, open at the brow
    d.groove(np.abs(d.x), .0009, .0011)
    g *= np.clip(seam_ / .0010, .05, 1)
    for k in range(3):                                                      # arcs over the brow
        q = np.abs(np.hypot(d.x, d.y - .10 * T) - (.80 + .13 * k) * W * 1.05) - .0006
        q = np.where(d.y > .52 * T, q, 1)
        d.sink(q, .0006, .0006)
        g = np.maximum(g, .55 * np.clip(-q / .0005, 0, 1))
    d.m["glow"] = np.clip(g, 0, 1).astype(np.float32)
    d.m["accent"] = core.astype(np.float32)


# ------------------------------------------------------ parts made of light ---
def vein(M, pts, r, bone, mirror=False, seed=1, weights=None, seg=8, step=.018, clamps=.150):
    """Glass tube with the song running through it: long and short beats, gold collars."""
    rf = curve(r)
    L = sum(np.linalg.norm(np.asarray(pts[i + 1], float) - np.asarray(pts[i], float)) for i in range(len(pts) - 1))
    n = max(5, int(round(L / step)))
    P = np.array(path_points(pts, n + 1))
    T, A, B = _frames(P)
    per = 2 * math.pi * rf(.5)
    rng = np.random.default_rng(seed)
    beats, y = [], .006
    while y < L - .006:
        ln = rng.choice((.006, .012, .026, .052), p=(.34, .30, .22, .14))
        beats.append((y, min(y + ln, L - .004), rng.uniform(.45, 1.0)))
        y += ln + rng.choice((.0055, .010, .020), p=(.5, .35, .15))

    def art(d):
        d.rim = np.full_like(d.x, .02)
        y = d.y + L / 2
        g = np.full_like(d.x, .05)
        c = np.zeros_like(d.x)
        for a, b, v in beats:
            k = np.clip(np.minimum(y - a, b - y) / .0018 + .5, 0, 1)
            g = np.maximum(g, v * k)
            c = np.maximum(c, np.clip(v - .72, 0, 1) * 1.6 * k)
        d.m["glow"], d.m["accent"] = g.astype(np.float32), c.astype(np.float32)
        ring = np.abs(((y / .0060) % 1) - .5) * .0060 - .0004
        d.sink(ring, .0005, .0006)
    can = CANVASES.flat(per, L, art) if CANVASES.on else None
    V, F, uv, px, ws = [], [], [], [], []
    for i in range(n + 1):
        for j in range(seg):
            a = 2 * math.pi * j / seg
            V.append(P[i] + (A[i] * math.cos(a) + B[i] * math.sin(a)) * rf(i / n))
            if weights:
                ws.append(weights(P[i]))
    for i in range(n):
        for j in range(seg):
            f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            F.append([p * seg + q % seg for p, q in f])
            uv.append([(per * q / seg, L * p / n) for p, q in f])
            px.append([CANVASES.pixel(per * q / seg, L * p / n, per, L) for p, q in f])
    q = [V[k] for k in F[0]]
    if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), sum(q) / 4 - (P[0] + P[1]) / 2) < 0:
        F, uv, px = [f[::-1] for f in F], [f[::-1] for f in uv], [f[::-1] for f in px]
    M.add(V, F, uv, "glass", ws if weights else bone, None, mirror, ((can, can), px) if can is not None else None)
    ks = [0, n] + ([int(round(n * (i + 1) / (int(L / clamps) + 1))) for i in range(int(L / clamps))] if clamps else [])
    for i in ks:
        k = rf(i / n)
        b = max(weights(P[i]).items(), key=lambda q: q[1])[0] if weights else bone
        lathe(M, [(k * 1.10, -.0050), (k * 1.55, -.0040), (k * 1.55, .0040), (k * 1.10, .0050)], P[i], T[i], GOLD, b, 10, mirror)


def orbit(c, n, ref=(0, -1, 0)):
    """Points on a floating ring: angle 0 faces forward."""
    c, n = np.asarray(c, float), unit(vec(*n))
    x = unit(vec(*ref) - n * float(np.dot(vec(*ref), n)))
    y = np.cross(n, x)
    way = lambda a: x * math.cos(rad(a)) + y * math.sin(rad(a))
    return (lambda a, r, z=0.0: c + way(a) * r + n * z), way, n


def crescent(M, c, n, R, w, th, bone, a0, a1, mat=PLUM, seg=56):
    """Thin orbit that swells like a new moon and dies away to points; a thread of light rides its outer edge."""
    at, way, n = orbit(c, n)
    prof = [(-.50, -.72), (.10, -1.0), (.50, -.62), (.50, -.24), (.22, -.14), (.22, .14), (.50, .24), (.50, .62), (.10, 1.0), (-.50, .72)]
    A = np.linspace(a0, a1, seg)
    k = lambda f: .06 + .94 * math.sin(math.pi * min(1, max(0, f))) ** .8
    grid_tube(M, [[at(a, R + r * th * 2 * k(i / (seg - 1)), z * w * k(i / (seg - 1))) for r, z in prof] for i, a in enumerate(A)], mat, bone,
              wear=[[.7 if q in (1, 8) else .25 if q in (2, 7) else 0 for q in range(len(prof))]] * seg, mirror=True)
    tube(M, [at(a, R + .44 * th * k((a - a0) / (a1 - a0))) for a in np.linspace(a0 + 14, a1 - 14, 40)], lambda f: .0021 * math.sin(math.pi * (.08 + .84 * f)) ** .5, "light", bone, 5, 40, mirror=True)


def note(M, at, way, n, a, R, L, bone, lit=True, tail=True):
    """A note standing on its orbit: a slanted head, a stem, a flag."""
    o = at(a, R)
    d, s = way(a), np.cross(n, way(a))
    b = Ball(o, (.0115, .0080, .0080), out=tuple(unit(s + d * .45)), up=tuple(n), side=tuple(unit(d - s * .45)))
    grid_tube(M, [[b.P(t, u) for u in range(0, 360, 36)] for t in (-78, -50, -20, 12, 45, 76)], "light" if lit else GOLD, bone, mirror=True)
    p = o + s * .0095 + d * .003
    tube(M, [p, p + d * L * .5, p + d * L], .0016, GOLD, bone, 6, 4, mirror=True)
    if tail:
        q = p + d * L
        horn(M, [(0, tuple(q - d * .004), .0014, .0050, .0050), (.5, tuple(q + s * .013 - d * .010), .0014, .0044, .0044), (1, tuple(q + s * .021 - d * .028), .0004, .0006, .0006)], GOLD, bone, 8, 6, True, front=tuple(d))


def rings(M, S):
    """Three orbits a side. Nothing holds them up."""
    c, n = SH + vec(.102, -.023, .046), vec(.74, -.27, .62)
    at, way, nn = orbit(c, n)
    R = .150
    band = Limb([(t, tuple(np.asarray(c) + nn * t), R, R, R, 2.0) for t in (-.02, .02)], front=tuple(way(0)))
    band.fixed = True

    def score(d):
        """A whole bar of the song goes round the ring."""
        d.raise_(d.rim - .0022, .0006, .0010)
        d.paint("trim", d.rim - .0020)
        for k in range(5):
            q = np.abs(d.y - (k - 2) * .0032) - .00045
            d.sink(q, .0006, .0005)
            d.paint("accent", q, .9, .0005)
        g = d.rng
        for x in np.arange(-.48, .48, .021):
            if g.random() < .78:
                k, w = g.integers(5), g.choice((.0030, .0044, .0085))
                e = (np.hypot((d.x - (x + g.uniform(-.004, .004)) * 1.0) / w, (d.y - (k - 2) * .0032) / .0020) - 1) * .0020
                d.sink(e, .0010, .0008)
                d.paint("glow", e + .0002, float(g.choice((1.0, .85, .45))), .0006)
    plate(M, band, (-.0115, .0115), (3, 357), .000, .0055, PLUM, RA, bev=.0018, step=.016, lip=.0030, mirror=True, back=True, sided=True, art=score)
    for a, k in ((0, 1.0), (120, .72), (240, .72)):                        # clasps
        box(M, (at(a, R + .003), np.cross(nn, way(a)), nn, way(a)), (.024 * k, .031 * k, .017 * k), GOLD, RA, .0034, 2, mirror=True, taper=(.7, .9))
        lathe(M, [(.0070 * k, .006 * k), (.0060 * k, .012 * k), (.0010, .0150 * k)], at(a, R + .003), way(a), "light", RA, 12, True, wear=False)
    for a, L, lit in ((38, .034, 1), (57, .042, 0), (152, .036, 1), (171, .030, 1), (286, .044, 1), (304, .034, 0)):
        note(M, at, way, nn, a, R + .010, L, RA, lit, a in (57, 152, 286))
    n2 = vec(.79, -.10, .60)
    c2 = SH + vec(.144, .023, .021)
    crescent(M, c2, n2, .225, .0125, .0062, RB, 150, 470)
    at, way, nn = orbit(c2, n2)
    for a, lit in ((214, 1), (236, 1), (310, 0), (372, 1)):
        note(M, at, way, nn, a, .232, .030, RB, lit, a == 236)
    q, D, F, R_ = S["upper"].frame(.205)
    c3 = np.asarray(arm_c(.205)) + R_ * .004
    crescent(M, c3, D + F * .20 + R_ * .16, .102, .0090, .0050, RC, -120, 190, GOLD, 44)
    at, way, nn = orbit(c3, D + F * .20 + R_ * .16)
    for a in (20, 62, 128):
        note(M, at, way, nn, a, .108, .022, RC, a != 62, a == 20)


def hub(M, p, n, r, h, bone, mat=PLUM, mirror=True, lit=True, seg=20):
    """Joint boss: stepped cover, gold ring, a pupil of light."""
    lathe(M, [(r, -.004), (r, h * .50), (r * .90, h * .72), (r * .66, h * .72), (r * .62, h * .55), (r * .46, h * .55), (r * .41, h * .95), (r * .16, h * 1.20), (r * .02, h * 1.28)], p, n, mat, bone, seg, mirror)
    lathe(M, [(r * .89, h * .71), (r * .84, h * .82), (r * .76, h * .82), (r * .70, h * .71)], p, n, GOLD, bone, seg, mirror, caps=(False, False))
    if lit:
        lathe(M, [(r * .615, h * .56), (r * .54, h * .66), (r * .465, h * .56)], p, n, "light", bone, seg, mirror, wear=False, caps=(False, False))


# ------------------------------------------------------------------ sinew ---
def muscles(S):
    A, L, T = S["arm"], S["leg"], S["torso"]
    m = []
    add = lambda path, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: m.append((path, r if callable(r) else belly(r, ends, peak), n, tw, lit))
    on_ = lambda s, tus, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: add(along(s, tus, r if callable(r) else belly(r, ends, peak)), r, n, tw, lit, ends, peak)
    for k, u in enumerate((0, 60, 120, 180, 240, 300)):
        on_(A, [(-.030, u), (.13, u + 6), (L_UP - .012, u)], .024, 8, .14 * (-1) ** k, .7 * (k % 3 == 0))
        on_(A, [(L_UP - .060, u), (L_UP + .080, u + 8), (L_ARM - .004, u)], .020, 8, .18, .8 * (k % 3 == 1), .55, .35)
    for k, u in enumerate((0, 48, 92, 138, 182, 228, 270, 315)):
        on_(L, [(.94, u), (.76, u + 5), (.55, u)], .029, 9, .12 * (-1) ** k, .6 * (k % 3 == 0))
        on_(L, [(.47, u), (.32, u + 5), (.10, u)], .021, 8, .12 * (-1) ** k, .6 * (k % 3 == 1))
    for k, u in enumerate((110, 145, 180, 215, 250)):
        on_(L, [(.590, u), (.505, u), (.415, u)], .021, 8, .14, .7 * (k % 2), .5)
    for k, u in enumerate((10, 34, 58, 84, 112, 140, 168)):                 # long lines from rib to hip: the body of a cello
        on_(T, [(1.260, u), (1.10, u + (5 if k % 2 else -4)), (.930, u)], .025, 9, .10 * (-1) ** k, .9 * (k % 2 == 0), .75, .5)
    for k, u in enumerate((10, 44, 80, 116, 152)):
        on_(T, [(1.690, u), (1.610, u + 8), (1.500, u)], .019, 8, .24, .9 * (k % 2 == 0), .8)
    for k, u in enumerate((14, 48, 84, 120, 156)):
        on_(T, [(1.490, u), (1.370, u + 4), (1.230, u)], .028, 9, .10, .6 * (k % 2), .7)
    add([vec(.070, .060, .980), vec(.108, .060, .920), vec(.128, .026, .850)], .034, 10, .1)
    add([vec(.090, .020, 1.000), vec(.124, .008, .940), vec(.140, -.004, .870)], .030, 9, .1)
    add([vec(.060, -.050, .980), vec(.098, -.054, .920), vec(.116, -.044, .840)], .030, 9, .1)
    for a, b in ((-.034, 1.488), (.014, 1.506), (.056, 1.490)):
        add([vec(.080, a, b - .010), vec(.140, a * .9, b), vec(.205, a * .7 + .004, b - .030)], .027, 8, .15, .6)
    return m


# ------------------------------------------------------------- head, crown ---
def head(M, S):
    H, D = S["head"], S["dome"]
    M.density = .6
    grid_tube(M, loft(H, 1.640, 1.896, 16, 26, -.008), DARK, HD)
    M.density = 1.6
    w = [(0, 6), (.10, 26), (.30, 45), (.60, 57), (.82, 54), (1, 38)]
    plate(M, H, (1.634, 1.862), (-60, 60), .0010, .0085, "glass", HD, bev=.0034, step=.010, lip=.005, U0=[(a, -x) for a, x in w], U1=w, h=lambda a, b: .0050 * max(0, 1 - abs(2 * b - 1)) ** 1.3 * math.sin(math.pi * min(1, .2 + .8 * a)), art=art_mask)
    # the cowl of the skull: two long shells that frame the mask and meet at a point under it
    e0 = [(0, 5), (.10, 25), (.30, 45), (.60, 57), (.85, 52), (1, 40)]
    plate(M, H, (1.622, 1.872), (30, 128), .0050, .0120, LACQUER, HD, bev=.0036, step=.014, lip=.006, mirror=True, sided=True, U0=e0, U1=[(0, 24), (.12, 62), (.30, 108), (.5, 126), (1, 128)], h=lambda a, b: .010 * max(0, 1 - b / .16) + .004 * math.sin(math.pi * a),
          art=lambda d: art_score(.0068, .0030, songs=[dict(pts=[(-.45, -.55), (-.05, -.05), (.15, .75)], lines=5, gap=.0042, notes=8, lit=4)], scrolls=[(.42, .10, .046, 96, -1 if d.side > 0 else 1)])(d))
    seam(M, H, [(1.640, 9), (1.668, 34), (1.710, 49), (1.770, 60), (1.835, 57), (1.866, 44)], .0120, .0022, "light", HD, True, 26, 5)
    plate(M, H, (1.800, 1.892), (-62, 62), .0085, .0130, LACQUER, HD, bev=.0038, step=.012, lip=.007, eb=(.5,), T0=[(0, 1.856), (.22, 1.850), (.38, 1.842), (.5, 1.798), (.62, 1.842), (.78, 1.850), (1, 1.856)], T1=[(0, 1.880), (.5, 1.896), (1, 1.880)], h=lambda a, b: .014 * max(0, 1 - abs(2 * b - 1) / .5) * (1 - .3 * a), art=art_score(.0062, .0030, lit=[[(0, -.62), (0, .10)]]))
    plate(M, H, (1.650, 1.885), (122, 238), .0010, .0110, PLUM, HD, bev=.0036, step=.020, lip=.007, eb=(.5,), T0=[(0, 1.700), (.5, 1.655), (1, 1.700)], h=ridge(.010, .6), art=art_score(.0066, .0032, grooves=[[(-.45, 1), (-.25, -1)], [(.45, 1), (.25, -1)]]))
    plate(M, D, (62, 150), (0, 62), .0040, .0105, PLUM, HD, bev=.0036, step=.016, lip=.007, mirror=True, sided=True, U0=[(0, 2), (1, 2)], U1=[(0, 30), (.3, 56), (1, 60)], art=art_score(.0062, .0030))
    p, n = H.P(1.790, 98) + H.N(1.790, 98) * .012, H.N(1.790, 98)          # ear bosses
    hub(M, p, n, .0215, .012, HD)
    M.density = 1.0


def crest(M, S):
    """The lyre. Two horns, a yoke, seven strings that are never still."""
    M.density = 1.25
    hp = [(0, .058, .020, 1.822, .0110, .016, .018), (.10, .088, .044, 1.862, .0130, .018, .022), (.26, .130, .086, 1.935, .0145, .018, .024), (.44, .148, .122, 2.030, .0140, .017, .023), (.62, .128, .138, 2.128, .0120, .015, .020),
          (.78, .098, .136, 2.212, .0100, .012, .016), (.90, .088, .122, 2.276, .0070, .009, .011), (1, .104, .092, 2.350, .0010, .0015, .002)]
    horn(M, [(t, (x, y, z), a, f, b) for t, x, y, z, a, f, b in hp], LACQUER, HD, 14, 46, True, sharp=1.55)
    H = Limb([(t, (x, y, z), a, f, b, 1.55) for t, x, y, z, a, f, b in hp])
    H.fixed = True
    tube(M, [H.P(t, 0) + H.N(t, 0) * .0006 for t in np.linspace(.08, .90, 30)], lambda f: .0030 * (1 - .5 * f), GOLD, HD, 6, 30, mirror=True)
    for t in (.12, .20, .53, .60):                                          # gold bindings
        q, D, F, R = H.frame(t)
        rr = [[H.P(t + dt, u) + H.N(t + dt, u) * k for u in range(0, 360, 30)] for dt, k in ((-.012, .0002), (-.010, .0038), (.010, .0038), (.012, .0002))]
        grid_tube(M, rr, GOLD, HD, mirror=True)
    vein(M, [H.P(t, 262) + H.N(t, 262) * .0030 for t in np.linspace(.06, .56, 14)], .0038, HD, True, 21, seg=7, clamps=0)
    # yoke
    yk = lambda f: vec(.150 * f, .1310 + .010 * abs(f) - .004, 2.146 - .020 * (1 - f * f))
    grid_tube(M, [[yk(f) + vec(0, y * k, z * k) for y, z in ((-.0090, -.0045), (-.0090, .0045), (-.0045, .0080), (.0045, .0080), (.0090, .0045), (.0090, -.0045), (.0045, -.0080), (-.0045, -.0080))] for f, k in zip(np.linspace(-1.06, 1.06, 25), [.35, .8] + [1.0 + .30 * math.cos(math.pi * q) ** 2 for q in np.linspace(-.5, .5, 21)] + [.8, .35])], PLUM, HD, wear=[.4] * 25)
    base = lambda f: vec(.044 * f, .018 + .010 * abs(f), 1.902 - .010 * f * f)
    grid_tube(M, [[base(f) + vec(0, y * k, z * k) for y, z in ((-.013, -.006), (-.011, .006), (-.005, .010), (.005, .010), (.011, .006), (.013, -.006))] for f, k in zip(np.linspace(-1.2, 1.2, 13), [.4, .8] + [1] * 9 + [.8, .4])], GOLD, HD)
    for k in range(7):
        f = (k - 3) / 3
        a, b = base(f) + vec(0, -.002, .008), yk(f * .62) + vec(0, -.0095, 0)
        tube(M, [a, (a + b) / 2, b, b + vec(0, .004, .010)], .0019 + .0005 * (k % 2 == 0), "light", HD, 5, 10)
        lathe(M, [(.0052, -.010), (.0052, .010), (.0034, .012), (.0034, .017), (.0066, .019), (.0066, .024), (.0010, .026)], yk(f * .62), vec(0, -.35, 1), GOLD, HD, 10)
    # behind the strings a spear blade, and organ pipes stepping down to the ears
    horn(M, [(0, (0, .052, 1.880), .0060, .016, .016), (.12, (0, .074, 1.925), .0070, .023, .023), (.45, (0, .122, 2.050), .0062, .021, .021), (.72, (0, .149, 2.160), .0052, .024, .024), (1, (0, .150, 2.292), .0006, .0010, .0010)], LACQUER, HD, 12, 26, front=(1, 0, 0), sharp=1.35)
    tube(M, [vec(0, .078 - .0076, 1.935), vec(0, .122 - .0070, 2.050), vec(0, .149 - .0062, 2.160), vec(0, .1525 - .0045, 2.225)], lambda f: .0030 * (1 - .5 * f), "light", HD, 6, 16)
    for z, y in ((1.935, .077), (2.150, .147)):
        box(M, (vec(0, y, z), X_, unit(vec(0, .27, 1)), FW), (.052, .012, .018), GOLD, HD, .0030, 2, taper=(.7, .9))
    for k, (a, L) in enumerate(((20, .250), (38, .222), (56, .190), (75, .156), (95, .122))):
        d = unit(vec(math.sin(rad(a)), .46, math.cos(rad(a))))
        o = vec(.020 + .058 * math.sin(rad(a)), .066, 1.842 - .012 * k)
        e = unit(np.cross(d, unit(np.cross(X_, d))))
        side = unit(np.cross(d, vec(0, -1, .1)))
        w = .0125 - .0008 * k
        horn(M, [(0, tuple(o), .0050, w * .7, w * .7), (.18, tuple(o + d * L * .18), .0054, w, w), (.62, tuple(o + d * L * .62), .0046, w * .92, w * .92), (.82, tuple(o + d * L * .82), .0038, w * 1.12, w * 1.12), (1, tuple(o + d * L), .0005, .0008, .0008)], (LACQUER, PLUM)[k % 2], HD, 12, 16, True, front=tuple(side), sharp=1.4)
        lathe(M, [(w * 1.05, -.008), (w * 1.18, -.004), (w * 1.18, .006), (w * .9, .010)], o + d * L * .10, d, GOLD, HD, 12, True)
        tube(M, [o + d * L * f + np.cross(side, d) * .0050 * (1 if np.cross(side, d)[1] < 0 else -1) for f in (.22, .45, .72)], lambda f: .0018 * (1 - .4 * f), "light", HD, 5, 7, mirror=True)
    M.density = 1.0


def tendrils(M, S):
    """What it has for hair: cables that leave the skull and go down inside the robe."""
    H = S["head"]
    for k, u in enumerate((142, 155, 168, 180, 192, 205, 218)):
        f = (180 - u) / 38
        a = H.P(1.735 + .040 * (k % 2), u)
        pts = [a, a + vec(.012 * f, .040, .004), vec(.060 * f, .172, 1.690 - .012 * abs(f)), vec(.076 * f, .204 + .010 * (k % 2), 1.590), vec(.100 * f, .204 + .012 * (k % 2), 1.450), vec(.112 * f, .184, 1.300 - .030 * (k % 2)), vec(.104 * f, .150, 1.200)]
        w = lambda p: {HD: float(smooth(1.60, 1.72, p[2])), NK: float(1 - smooth(1.60, 1.72, p[2])) * float(smooth(1.48, 1.60, p[2])), CH: float(1 - smooth(1.48, 1.60, p[2]))}
        ww = lambda p: {b: x for b, x in w(p).items() if x > .004}
        r = .0100 - .0018 * abs(f)
        if k % 2 == 0:
            P = path_points(pts, 40)
            cable(M, pts, lambda q, r=r: r * (.75 + .35 * math.sin(math.pi * q)), "hose", CH, 8, mirror=False, weights=lambda f_, P=P: ww(P[min(39, int(f_ * 39.99))]), light=.6)
        else:
            vein(M, pts, r * .78, CH, False, 30 + k, ww, 8, clamps=.13)


# ------------------------------------------------------------------- torso ---
def torso_armour(M, S):
    C, B, K = S["chest"], S["belly"], S["collar"]
    M.density = .5
    grid_tube(M, loft(C, 1.262, 1.572, 14, 36, -.010), DARK, CH)
    M.density = 1.1
    # the belly of the instrument: two breasts of lacquer with sound-holes
    plate(M, C, (1.235, 1.548), (10, 88), .0050, .0170, LACQUER, CH, bev=.0052, step=.022, lip=.011, mirror=True, sided=True, T0=[(0, 1.262), (.30, 1.236), (.65, 1.262), (1, 1.332)], T1=[(0, 1.520), (.4, 1.542), (.8, 1.530), (1, 1.500)], U0=[(0, 12), (.4, 10), (1, 13)], U1=[(0, 58), (.28, 84), (.7, 90), (1, 72)],
          h=lambda a, b: .009 * math.sin(math.pi * min(1, .08 + a * .95)) * math.sin(math.pi * min(1, .16 + b * .84)) ** .9 + .007 * max(0, 1 - b / .12) + .006 * max(0, 1 - a / .10),
          art=lambda d: art_score(.0096, .0044, step=.0190, holes=[(-.34 * d.side, -.05, .158, d.side, 1.0)], songs=[dict(pts=[(.02 * d.side, -.70), (.30 * d.side, -.10), (.66 * d.side, .58)], lines=5, gap=.0062, notes=9, lit=4)] if d.side > 0 else [dict(pts=[(-.10, -.66), (-.36, 0), (-.60, .62)], lines=5, gap=.0062, notes=9, lit=3)],
                                  scrolls=[(.42 * d.side, -.62, .060, 90 - 24 * d.side, d.side)])(d))
    # fingerboard down the breastbone
    plate(M, C, (1.200, 1.560), (-9, 9), .0020, .0140, DARK, CH, bev=.0034, step=.020, lip=.007, U0=[(0, -4), (.18, -11), (.8, -9), (1, -13)], U1=[(0, 4), (.18, 11), (.8, 9), (1, 13)], h=ridge(.008, .9), art=art_score(.0050, .0024, wire=False, grooves=[[(-1, y), (1, y)] for y in (-.5, -.2, .1, .36, .58, .76)]))
    plate(M, C, (1.496, 1.582), (-58, 58), .0190, .0125, PLUM, CH, bev=.0042, step=.020, lip=.008, eb=(.5,), T0=[(0, 1.532), (.28, 1.528), (.42, 1.512), (.5, 1.486), (.58, 1.512), (.72, 1.528), (1, 1.532)], T1=[(0, 1.566), (.5, 1.576), (1, 1.566)], h=ridge(.010, .3), art=art_score(.0062, .0032, scrolls=[(.24, .10, .038, 8, 1), (-.24, .10, .038, 172, -1)]))
    # four strings over a bridge
    for k in range(4):
        x = (k - 1.5) * .0092
        top = C.P(1.506, 0) + vec(x * .8, -.0500, 0)
        br = C.P(1.318, 0) + vec(x * 1.35, -.052 + .0022 * (k in (0, 3)), .004)
        low = B.P(1.062, 0) + vec(x * .75, -.034, 0)
        w = lambda f, top=top, low=low: {CH: float(smooth(.62, .30, f)), AB: float(1 - smooth(.62, .30, f)) * float(smooth(.96, .66, f)), LO: float(1 - smooth(.62, .30, f)) * float(1 - smooth(.96, .66, f))}
        ww = lambda f, w=w: {b: q for b, q in w(f).items() if q > .004}
        P = [top + (br - top) * f for f in np.linspace(0, 1, 7)] + [br + (low - br) * f for f in np.linspace(0, 1, 9)[1:]]
        n = len(P)
        grid_tube(M, [[p + (X_ * math.cos(a) + Y_ * math.sin(a)) * (.0021 - .00022 * k) for a in np.linspace(0, 2 * math.pi, 7)[:-1]] for p in P], "light", CH, weights=[ww(i / (n - 1)) for i in range(n)])
    o = C.P(1.318, 0)
    box(M, (o + vec(0, -.044, -.002), X_, vec(0, 0, 1), FW), (.046, .0070, .015), GOLD, CH, .0022, 2, cuts=1)
    for s in (-1, 1):
        box(M, (o + vec(s * .0165, -.026, -.002), X_, vec(0, 0, 1), FW), (.0085, .0075, .030), GOLD, CH, .0020, 2)
        box(M, (o + vec(s * .0190, -.012, -.002), X_, vec(0, 0, 1), FW), (.020, .013, .007), GOLD, CH, .0020, 2)
    for s in (-1, 1):                                                       # tuning pegs either side of the throat
        for k in range(2):
            p = C.P(1.536 - .030 * k, s * (13 + 2 * k)) + vec(0, -.030, 0)
            d = unit(vec(s, -.28, .16))
            lathe(M, [(.0050, -.020), (.0042, .016), (.0058, .018), (.0058, .021), (.0030, .023), (.0100, .029), (.0112, .036), (.0070, .043), (.0008, .045)], p, d, GOLD, CH, 12)
    # collarbones and shoulder yoke
    plate(M, C, (1.500, 1.572), (54, 134), .0080, .0125, LACQUER, CH, bev=.0042, step=.022, lip=.008, mirror=True, sided=True, T0=[(0, 1.520), (1, 1.500)], T1=[(0, 1.560), (.5, 1.578), (1, 1.566)], art=art_score(.0068, .0032, lit=[[(-.7, -.1), (0, .22), (.7, -.1)]]))
    # ribs: five bows a side, light and sinew between them
    for k in range(6):
        t = 1.246 + .044 * k
        plate(M, C, (t, t + .030), (88, 164), .0040, .0115, (LACQUER, PLUM)[k % 2], CH, mirror=True, bev=.0036, step=.024, lip=.007, T0=[(0, t - .024), (.35, t - .012), (1, t + .012)], T1=[(0, t - .010), (.35, t + .012), (1, t + .042)], U0=[(0, 90 if k < 4 else 82), (1, 90 if k < 4 else 82)], h=lambda a, b: .008 * math.sin(math.pi * a), art=art_score(0, .0030, inlay=[[(-.8, 0), (.8, 0)]]))
    for k in range(3):
        t = 1.272 + .088 * k
        vein(M, [C.P(t - .030, 92) + C.N(t - .030, 92) * .004, C.P(t - .012, 118) + C.N(t, 118) * .004, C.P(t + .010, 150) + C.N(t, 150) * .003], .0052, CH, True, 40 + k, seg=6, clamps=0)
    # waist: a corset of points
    for k in range(6):
        z, w = 1.010 + k * .041, 56 - 3 * k
        plate(M, B, (z, z + .056), (-w, w), .0010 + .0020 * k, .0095, (PLUM, LACQUER)[k % 2], LO if k < 3 else AB, bev=.0034, step=.020, lip=.007, eb=(.5,), T0=[(0, z + .030), (.34, z + .012), (.5, z - .016), (.66, z + .012), (1, z + .030)], T1=[(0, z + .066), (.5, z + .046), (1, z + .066)], h=lambda a, b: .010 * max(0, 1 - abs(2 * b - 1) / .4) + .004 * (1 - a), art=art_score(.0058, .0028))
    for k in range(6):
        z = 1.000 + .040 * k
        bn = LO if k < 3 else AB
        plate(M, B, (z, z + .042), (152, 208), .0040, .0150, (DARK, PLUM)[k % 2], bn, bev=.0040, step=.024, lip=.007, eb=(.5,), h=ridge(.016, .7), art=art_score(0, .0030))
    wt = lambda p: (lambda c, l: {b: q for b, q in ((CH, c), (AB, (1 - c) * (1 - l)), (LO, (1 - c) * l)) if q > .004})(float(smooth(1.20, 1.27, p[2])), float(smooth(1.16, 1.09, p[2])))
    for k, u in enumerate((66, 96, 126)):                                   # the song runs down the open flanks
        T = S["torso"]
        vein(M, [T.P(z, u + 6 * math.sin(z * 40)) + T.N(z, u) * .0050 for z in np.linspace(1.262, 1.000, 9)], .0062 - .0006 * k, AB, True, 50 + k, wt, 8, clamps=.12)
    # back
    plate(M, C, (1.250, 1.560), (112, 174), .0060, .0140, LACQUER, CH, bev=.0046, step=.030, lip=.010, mirror=True, sided=True, T0=[(0, 1.330), (.6, 1.262), (1, 1.246)], T1=[(0, 1.520), (1, 1.560)], h=lambda a, b: .010 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_score(.0092, .0042, holes=[(0, 0, .120, 1, .8)]))
    for k in range(6):
        z = 1.240 + .054 * k
        plate(M, C, (z, z + .056), (171, 189), .0120, .0160, (PLUM, LACQUER)[k % 2], CH, bev=.0040, step=.020, lip=.007, eb=(.5,), h=ridge(.018, .9), art=art_score(0, .0030))
    # throat
    plate(M, S["torso"], (1.560, 1.640), (-46, 46), .0040, .0090, PLUM, NK, bev=.0032, step=.014, lip=.006, eb=(.5,), T0=[(0, 1.590), (.5, 1.556), (1, 1.590)], T1=[(0, 1.632), (.5, 1.620), (1, 1.632)], h=ridge(.008, .6), art=art_score(.0050, .0026, slots=[(0, .10, .022, .034, 5, 0)]))
    for u in (62, 100, 138):
        w = lambda p: {b: q for b, q in ((HD, float(smooth(1.640, 1.690, p[2]))), (NK, float(1 - smooth(1.640, 1.690, p[2])))) if q > .004}
        T = S["torso"]
        vein(M, [T.P(z, u) + T.N(z, u) * (.0050 + .010 * float(smooth(1.60, 1.54, z))) for z in np.linspace(1.540, 1.690, 7)], .0058, NK, True, 60 + u, w, 8, clamps=0)


class Inside:
    """The other face of a surface, for lining the inside of the collar."""
    def __init__(self, base):
        self.b, self.ts = base, base.ts

    def P(self, t, u):
        return self.b.P(t, u)

    def N(self, t, u):
        return -self.b.N(t, u)

    def C(self, t, u):
        return self.b.P(t, u) + self.b.N(t, u) * .1


def art_fan(d):
    """Lining of the collar: ribs like a scallop shell, a stave between them, notes climbing to the face."""
    d.raise_(d.rim - .0030, .0007, .0012)
    d.paint("accent", d.rim - .0028, .95)
    o = np.array([0.0, -d.t * .95])
    a = np.degrees(np.arctan2(d.x - o[0], d.y - o[1]))
    r = np.hypot(d.x - o[0], d.y - o[1])
    k = (a / 4.6) % 1 - .5
    d.h += (.0016 * np.cos(k * 2 * math.pi) * np.clip(d.rim / .012, 0, 1)).astype(np.float32)
    d.paint("accent", np.abs(np.abs(k) - .5) * rad(4.6) * r - np.where(d.rim > .006, .0009, -1), .9, .0006)
    g = np.random.default_rng(7)
    for m in range(-7, 8):
        for rr in np.arange(d.t * .62, d.t * 1.75, .034):
            if g.random() < .55:
                aa = rad(m * 4.6)
                x, y = o[0] + rr * math.sin(aa), o[1] + rr * math.cos(aa)
                u, v = (d.x - x) * math.cos(aa) - (d.y - y) * math.sin(aa), (d.x - x) * math.sin(aa) + (d.y - y) * math.cos(aa)
                e = np.where(d.rim > .007, (np.hypot((u + .3 * v) / .0030, v / .0056) - 1) * .0030, 1)
                d.sink(e, .0010, .0008)
                d.paint("glow", e, float(g.choice((1.0, .7, .35))), .0007)
    d.aged(.2)


def collar(M, S):
    """Two wings of a great collar, open at the back so the cables can fall through."""
    K = S["collar"]
    kw = dict(mirror=True, sided=True, back=True)
    plate(M, K, (1.530, 1.900), (60, 154), .0120, .0100, LACQUER, CH, bev=.0042, step=.026, lip=.009, eb=(.30, .62), T0=[(0, 1.545), (1, 1.535)], T1=[(0, 1.610), (.16, 1.690), (.30, 1.800), (.44, 1.800), (.62, 1.925), (.78, 1.820), (1, 1.750)],
          h=lambda a, b: .012 * a * a + .006 * max(0, 1 - abs(b - .30) / .12) + .008 * max(0, 1 - abs(b - .62) / .12), art=lambda d: art_score(.0098, .0044, songs=[dict(pts=[(-.72 * d.side, -.72), (-.10 * d.side, -.36), (.22 * d.side, .52)], lines=5, gap=.0078, notes=12, lit=6, fan=1.6)], lit=[[(.62 * d.side, -.70), (.56 * d.side, .02)]])(d), **kw)
    plate(M, K, (1.520, 1.700), (38, 122), .0250, .0095, PLUM, CH, bev=.0040, step=.022, lip=.008, eb=(.42,), T0=[(0, 1.530), (1, 1.530)], T1=[(0, 1.575), (.2, 1.640), (.42, 1.735), (.62, 1.660), (1, 1.590)], h=lambda a, b: .012 * a * a + .008 * max(0, 1 - abs(b - .42) / .2), art=lambda d: art_score(.0072, .0034, scrolls=[(-.10 * d.side, -.40, .070, 90 - 10 * d.side, d.side)])(d), **kw)
    plate(M, Inside(K), (1.560, 1.880), (66, 148), -.0112, .0050, ROSE, CH, bev=.0026, step=.026, lip=.007, mirror=True, sided=True, eb=(.30, .62), T0=[(0, 1.570), (1, 1.560)], T1=[(0, 1.625), (.16, 1.690), (.30, 1.782), (.44, 1.784), (.62, 1.896), (.78, 1.800), (1, 1.742)], h=lambda a, b: -.010 * a * a, art=art_fan)
    seam(M, K, [(1.560, 64), (1.690, 76), (1.798, 88), (1.800, 101), (1.918, 118), (1.822, 133), (1.752, 151)], .0240, .0024, "light", CH, True, 40, 5)


# --------------------------------------------------------- shoulders, arms ---
def pauldrons(M, S):
    P = S["pad"]
    kw = dict(back=True, mirror=True, sided=True, eb=(.5,))
    for k, (t0, t1, w, off, m) in enumerate(((-58, -8, 40, .000, PLUM), (-34, 26, 50, .0070, LACQUER), (-6, 104, 58, .0140, LACQUER))):
        plate(M, P, (t0, t1), (-w, w), off, .0115, m, UB, bev=.0042, step=.020, lip=.009, T0=[(0, t0 + 26), (.28, t0 + 10), (.5, t0 - 12), (.72, t0 + 10), (1, t0 + 26)], T1=[(0, t1 - 14), (.5, t1), (1, t1 - 14)], h=lambda a, b, k=k: .013 * (1 - a) ** 2 + .013 * max(0, 1 - abs(2 * b - 1) / .5) * (1 - .4 * a),
              art=lambda d, k=k: art_score(.0082, .0038, songs=[dict(pts=[(-.70, .10), (-.2, .30), (.2, .30), (.70, .10)], lines=5, gap=.0050, notes=8, lit=4)] if k == 2 else (), scrolls=[(.14, -.40, .052, 40, 1), (-.14, -.40, .052, 140, -1)] if k == 2 else ())(d), **kw)
    # a swept blade on the crown of each shoulder
    p, n = P.P(74, 0) + P.N(74, 0) * .024, P.N(74, 0)
    horn(M, [(0, tuple(p - n * .008), .0080, .034, .034), (.18, tuple(p + vec(.008, .004, .016)), .0080, .030, .034), (.50, tuple(p + vec(.022, .020, .044)), .0060, .018, .026), (.80, tuple(p + vec(.040, .042, .074)), .0038, .009, .014), (1, tuple(p + vec(.058, .062, .094)), .0005, .001, .001)], SWORD, UB, 12, 20, True, sharp=1.4)
    lathe(M, [(.0200, -.006), (.0215, .000), (.0180, .010), (.0120, .012)], p, n, GOLD, UB, 16, True)


def arms(M, S):
    A, V, G = S["arm"], S["upper"], S["vam"]
    U, E = L_UP, L_ARM
    q, D, F, R = G.frame(U + .12)
    plate(M, V, (.105, U - .030), (18, 162), .0020, .0090, LACQUER, UB, bev=.0036, step=.022, lip=.008, mirror=True, sided=True, eb=(.5,), T0=[(0, .150), (.5, .096), (1, .150)], T1=[(0, U - .070), (.5, U - .026), (1, U - .070)], h=ridge(.010, .6), art=art_score(.0068, .0032, songs=[dict(pts=[(-.35, -.7), (-.20, 0), (-.35, .6)], lines=4, gap=.0044, notes=6, lit=3)]))
    plate(M, V, (.120, U - .050), (204, 336), .0010, .0080, DARK, UB, bev=.0034, step=.026, lip=.007, mirror=True, art=art_score(.0066, .0030, wire=False, slots=[(0, 0, .026, .046, 6, 0)]))
    for u in (0, 180):
        p, x, y, n = on(A, U, u, .006)
        hub(M, p, n, .031, .013, FB)
    Eb = Ball(EL + R * .002, (.058, .054, .060), out=tuple(R), up=tuple(-D), side=tuple(F), n=2.2)
    plate(M, Eb, (-54, 60), (-62, 62), .000, .0095, PLUM, FB, bev=.0036, step=.016, lip=.007, mirror=True, eb=(.5,), U0=[(0, -10), (.38, -58), (.62, -58), (1, -8)], U1=[(0, 10), (.38, 58), (.62, 58), (1, 8)], h=lambda a, b: .020 * max(0, 1 - abs(2 * b - 1) / .7) * math.sin(math.pi * (.1 + .8 * a)), art=art_score(.0056, .0028))
    # vambrace: long, waisted, a flared cuff; a thorn grows back past the elbow
    plate(M, G, (U + .018, E + .008), (4, 176), .0010, .0110, LACQUER, FB, bev=.0040, step=.020, lip=.009, mirror=True, sided=True, eb=(.5,), T0=[(0, U + .064), (.32, U + .040), (.5, U + .004), (.68, U + .040), (1, U + .064)], T1=[(0, E - .012), (.5, E + .020), (1, E - .012)], h=lambda a, b: .012 * max(0, 1 - abs(2 * b - 1) / .5) * (1 - .4 * a) + .010 * float(smooth(.80, 1, a)),
          art=lambda d: art_score(.0078, .0036, songs=[dict(pts=[(-.42, -.66), (-.30, 0), (-.46, .70)], lines=5, gap=.0048, notes=9, lit=5)], scrolls=[(.24, -.34, .056, 78, 1)], lit=[[(0, -.62), (0, .66)]])(d))
    plate(M, G, (U + .050, E - .004), (190, 350), .0000, .0090, PLUM, FB, bev=.0036, step=.026, lip=.008, mirror=True, art=art_score(.0070, .0032, slots=[(0, -.2, .030, .070, 8, 0)]))
    grid_tube(M, [[G.P(t, u) + G.N(t, u) * k for u in range(0, 360, 15)] for t, k in ((E - .022, .008), (E - .021, .0165), (E - .012, .0178), (E - .011, .0100))], GOLD, FB, mirror=True, closed_ends=(False, False))
    p = G.P(U + .030, 90) + G.N(U + .030, 90) * .014
    horn(M, [(0, tuple(p + D * .040), .0060, .020, .016), (.22, tuple(p + R * .012), .0064, .020, .018), (.60, tuple(p - D * .052 + R * .038), .0044, .012, .012), (1, tuple(p - D * .112 + R * .050), .0005, .001, .001)], SWORD, FB, 12, 16, True, front=tuple(F), sharp=1.4)
    seg = bone_weights([(UB, SH, EL), (FB, EL, WR)], 6, .004)
    for k, u in enumerate((-16, 196)):
        vein(M, [A.P(t, u) + A.N(t, u) * (.0070 + .010 * math.exp(-((t - U) / .035) ** 2) + .004 * float(smooth(U + .05, U + .10, t))) for t in np.linspace(.075, E - .030, 15)], .0052, UB, True, 70 + k, seg, 8, clamps=.12)


def hands(M, S):
    """Long clawed fingers with a filament of light in every bone."""
    kw = dict(mirror=True)
    q, W = HK, S["palm"]
    up = -PALM_N
    M.density = 1.3
    grid_tube(M, loft(W, -.036 * q, .103 * q, 12, 20), DARK, HB, mirror=True)
    for k, (a, b) in enumerate(((-.012, .036), (.022, .072), (.056, .106))):
        plate(M, W, (a * q, b * q), (24, 156), .0010 + .0016 * (2 - k), .0068, (LACQUER, PLUM, LACQUER)[k], HB, bev=.0026, step=.014, lip=.005, eb=(.5,), T0=[(0, (a + .006) * q), (.5, a * q), (1, (a + .006) * q)], T1=[(0, (b - .012) * q), (.5, b * q), (1, (b - .012) * q)], h=lambda a, b: .004 * a + .004 * max(0, 1 - abs(2 * b - 1) / .5), art=art_score(.0046, .0024, wire=False, mark=(0, 0, .0135) if k == 1 else None), **kw)
    for nm, J in fingers():
        th = nm == "thumb"
        r = q * (.0098 if th else (.0078 if nm == "f_pinky" else .0088))
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            L = float(np.linalg.norm(b - a))
            want = up if not th else vec(.35, -.55, .5)
            v = unit(want - d * np.dot(want, d))
            sd = np.cross(d, v)
            bn = "DEF-%s.0%d.L" % (nm, k + 1)
            lathe(M, [(r * .66, -r * 1.02), (r * .90, -r * .94), (r * .90, r * .94), (r * .66, r * 1.02)], a, sd, GOLD if k == 1 else PLUM, bn, 12, True)
            if k < 2:
                tube(M, [a + d * L * .08, a + d * L * .5 - v * r * .12, a + d * L * .94], lambda f, r=r: r * (.74 - .10 * math.sin(math.pi * f)), DARK, bn, 8, 6, mirror=True)
                fl = Limb([(f, tuple(a + d * L * (.10 + .86 * f)), r * x, r * (x + .06), r * x, 2.3) for f, x in ((0, .92), (.45, .78), (1, .90))], front=tuple(v))
                fl.fixed = True
                plate(M, fl, (0, 1), (-84, 84), .0008, .0046, (LACQUER, PLUM)[k], bn, bev=.0020, step=.013, lip=.0034, eb=(.5,), U0=[(0, -34), (.25, -80), (1, -26)], U1=[(0, 34), (.25, 80), (1, 26)], h=ridge(.0036, .8), art=art_score(0, .0022, lit=[[(0, -.62), (0, .62)]]), **kw)
            else:
                horn(M, [(0, tuple(a + d * L * .04), r * .80, r * .86, r * .80), (.30, tuple(a + d * L * .55 + v * r * .14), r * .72, r * .80, r * .66), (.68, tuple(a + d * L * 1.20 + v * r * .04), r * .40, r * .46, r * .42), (1, tuple(a + d * L * 1.85 - v * r * .80), r * .05, r * .08, r * .08)], SWORD, bn, 12, 12, front=tuple(v), sharp=1.7, **kw)
                tube(M, [a + d * L * .10 + v * r * .92, a + d * L * .60 + v * r * .92, a + d * L * 1.10 + v * r * .54], lambda f: .0015 * (1 - .5 * f), "light", bn, 5, 7, mirror=True)
    M.density = 1.0


# ------------------------------------------------------------- belt, chimes ---
def belt(M, S):
    H = S["hips"]
    plate(M, H, (1.006, 1.052), (-88, 88), .0060, .0110, LACQUER, PE, bev=.0040, step=.026, lip=.009, eb=(.5,), T0=[(0, 1.010), (.40, 1.000), (.5, .962), (.60, 1.000), (1, 1.010)], h=ridge(.010, .25), art=art_score(.0064, .0032, scrolls=[(.34, .04, .036, 4, 1), (-.34, .04, .036, 176, -1)]))
    plate(M, H, (1.006, 1.052), (84, 276), .0050, .0110, LACQUER, PE, bev=.0040, step=.030, lip=.009, art=art_score(.0064, .0032))
    for z in (1.004, 1.054):
        grid_tube(M, [[H.P(z + dz, u) + H.N(z, u) * k for u in np.arange(0, 360, 7.5)] for dz, k in ((-.005, .002), (-.005, .0195), (-.002, .0225), (.002, .0225), (.005, .0195), (.006, -.008))], GOLD, PE, closed_ends=(False, False))
    w = [(0, 1), (.36, 17), (.60, 19), (1, 6)]
    plate(M, H, (.930, 1.074), (-20, 20), .0290, .0130, PLUM, PE, bev=.0046, step=.018, lip=.008, eb=(.5,), U0=[(a, -x) for a, x in w], U1=w, h=ridge(.010, .9), art=art_score(.0062, .0034, wire=False))
    w = [(0, .6), (.36, 11.5), (.60, 13.0), (1, 4)]
    plate(M, H, (.950, 1.060), (-14, 14), .0420, .0070, ROSE, PE, bev=.0032, step=.016, lip=.006, U0=[(a, -x) for a, x in w], U1=w, h=ridge(.008, .9), art=art_score(.0044, .0026, wire=False, mark=(0, .16, .0250)))
    for u in (30, 58, 86):
        p, x, y, n = on(H, 1.029, u, .0175)
        lathe(M, [(.0120, -.004), (.0120, .004), (.0090, .007), (.0050, .007), (.0040, .011), (.0004, .012)], p, n, GOLD, PE, 14, True)


def chimes(M, P, N, cols, sd, weights):
    """Tubular bells in falling lengths, hung over the robe on short links."""
    for q, i in enumerate(cols):
        L = (.070, .100, .138, .180, .138, .100)[q % 6]
        rowlen = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, i], axis=0), axis=1))])
        at = lambda s: vec(*[np.interp(s, rowlen, P[:, i, k]) for k in range(3)])
        nn = unit(np.mean(N[2:16, max(0, i - 2):i + 3].reshape(-1, 3), 0))
        far = max(float(np.dot(at(s) - at(.02), nn)) for s in np.linspace(.02, .05 + L, 12))
        a, b = at(.012) + nn * .016, at(.050 + L) + nn * .016
        b = b + nn * max(0, far - float(np.dot(b - a, nn)) + .004)
        d = unit(b - a)
        w = weights(at(.10), .10, .5)
        rod = a + d * .034
        r = .0062
        prof = [(r * .5, -.004), (r * 1.25, -.002), (r * 1.25, .008), (r, .011), (r, L - .010), (r * 1.2, L - .008), (r * 1.2, L), (r * .8, L + .001), (r * .75, L - .010)]
        x = unit(np.cross(d, vec(0, 0, 1) if abs(d[2]) < .9 else X_))
        y = np.cross(d, x)
        grid_tube(M, [[rod + d * z + (x * math.cos(t) + y * math.sin(t)) * k for t in np.linspace(0, 2 * math.pi, 13)[:-1]] for k, z in prof], (GOLD, SWORD)[q % 2], "DEF-spine", weights=[w] * len(prof), closed_ends=(True, True))
        tube(M, [a, a + d * .015, rod - d * .002], .0022, GOLD, "DEF-spine", 6, 4, weights=lambda f: w)
        if q % 2 == 0:
            tube(M, [rod + d * L * f + nn * r * .98 for f in (.25, .5, .78)], .0012, "light", "DEF-spine", 5, 5, weights=lambda f: w)


# -------------------------------------------------------------------- legs ---
def legs(M, S):
    Q, G = S["thigh"], S["greave"]
    plate(M, Q, (.590, .880), (-64, 118), .000, .0110, LACQUER, TH, bev=.0044, step=.030, lip=.010, mirror=True, sided=True, T0=[(0, .660), (.38, .596), (1, .680)], T1=[(0, .840), (.5, .880), (1, .850)], h=lambda a, b: .010 * max(0, 1 - abs(b - .38) / .30), art=lambda d: art_score(.0092, .0042, songs=[dict(pts=[(-.35, -.66), (-.10, 0), (-.30, .70)], lines=5, gap=.0060, notes=8, lit=4)])(d))
    kx = .115
    for s in (-1, 1):
        hub(M, vec(kx + s * .050, .004, .505), X_ * s, .038, .016, SHN, seg=22)
    Kn = Ball(vec(kx, -.004, .512), (.066, .070, .066), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.6)
    plate(M, Kn, (-60, 72), (-62, 62), .000, .0110, PLUM, SHN, bev=.0040, step=.018, lip=.008, mirror=True, eb=(.5,), U0=[(0, -4), (.40, -58), (.60, -46), (1, -3)], U1=[(0, 4), (.40, 58), (.60, 46), (1, 3)], h=lambda a, b: .022 * max(0, 1 - abs(2 * b - 1)), art=art_score(.0062, .0030))
    plate(M, G, (.110, .486), (-76, 76), .000, .0115, LACQUER, SHN, bev=.0044, step=.028, lip=.010, mirror=True, sided=True, eb=(.5,), T0=[(0, .160), (.5, .112), (1, .160)], T1=[(0, .440), (.5, .490), (1, .440)], h=lambda a, b: .018 * max(0, 1 - abs(2 * b - 1) / .7) * math.sin(math.pi * (.14 + .72 * a)), art=lambda d: art_score(.0086, .0040, lit=[[(0, -.70), (0, .60)]], songs=[dict(pts=[(-.50, -.6), (-.38, 0), (-.52, .6)], lines=4, gap=.0052, notes=7, lit=3)])(d))
    plate(M, G, (.130, .440), (100, 260), .000, .0100, PLUM, SHN, bev=.0040, step=.034, lip=.009, mirror=True, eb=(.5,), h=ridge(.010, .4), art=art_score(.0080, .0036, slots=[(0, .2, .036, .070, 7, 0)]))
    for u in (88, 272):
        vein(M, [G.P(z, u) + G.N(z, u) * .004 for z in np.linspace(.440, .130, 9)], .0050, SHN, True, 80 + u, seg=7, clamps=0)


def feet(M, S):
    """Slender pointed shoes of steel, three talons at the tip."""
    F_ = S["foot"]
    M.density = .6
    grid_tube(M, loft(F_, -.086, .232, 16, 22, -.002), DARK, FT, mirror=True)
    M.density = 1.0
    prof = [(-.092, .018), (-.080, .030), (-.050, .038), (.010, .040), (.070, .042), (.110, .044), (.150, .040), (.190, .027), (.216, .014), (.232, .006)]
    for t0, t1, bn, n in ((-.092, .112, FT, 12), (.116, .232, TO, 9)):
        R = []
        for i in range(n):
            t = t0 + (t1 - t0) * i / (n - 1)
            w = float(hermite([q[0] for q in prof], [q[1] for q in prof], t))
            z = .007 * float(smooth(.180, .232, t)) + .012 * bump(t, .000, .036)
            R.append([vec(.128 + a, -t, c) for a, c in ((-w + .003, z), (-w, z + .003), (-w, .013), (-w + .002, .015), (-w + .002, .026), (w - .002, .026), (w - .002, .015), (w, .013), (w, z + .003), (w - .003, z))])
        grid_tube(M, R, PLUM, bn, mirror=True)
    for k in range(5):
        a, w = -.020 + .034 * k, 84
        bn = FT if k < 4 else TO
        plate(M, F_, (a, a + .050), (-w, w), .0060 - .0011 * k, .0080, (LACQUER, PLUM)[k % 2], bn, bev=.0030, step=.018, lip=.007, mirror=True, eb=(.5,), T0=[(0, a - .010), (.5, a + .004), (1, a - .010)], T1=[(0, a + .028), (.5, a + .060), (1, a + .028)], h=lambda a, b: .008 * max(0, 1 - abs(2 * b - 1) / .5) + .003 * a, art=art_score(.0046, .0026, wire=False))
    plate(M, F_, (-.086, -.010), (-116, 116), .001, .0095, LACQUER, FT, bev=.0036, step=.022, lip=.008, mirror=True, art=art_score(.0060, .0030))
    for x, L in ((-.020, .058), (0, .084), (.020, .058)):
        o = vec(.128 + x, -.196 - .014 * (x == 0), .030)
        d = unit(vec(x * 4, -1, -.10))
        horn(M, [(0, tuple(o), .0110, .012, .012), (.35, tuple(o + d * L * .35 + vec(0, 0, .004)), .0092, .011, .010), (.72, tuple(o + d * L * .74), .0050, .006, .006), (1, tuple(o + d * L + vec(0, 0, -.010)), .0006, .001, .001)], SWORD, TO, 10, 9, True, front=(0, 0, 1), sharp=1.6)
    for s in (-1, 1):
        hub(M, vec(.126 + s * .040, .013, .106), X_ * s, .026, .011, FT, seg=18)


# ------------------------------------------------------------------- robes ---
def stave(d, dist, run, at=.030, gap=.0052, cell=.034, seed=3, lit=.45):
    """Border of the robe: five couched gold cords carrying the song, some of its notes alight."""
    for k in range(5):
        q = np.abs(dist - at - k * gap) - .00075
        d.raise_(q, .0005, .0008)
        d.paint("accent", q, .95, .0006)
    i = np.floor(run / cell)
    h = lambda s: np.abs(np.sin(i * 12.9898 + s * 78.233 + seed) * 43758.5453) % 1.0
    x = run - (i + .30 + .40 * h(1)) * cell
    ln = np.floor(h(2) * 5)
    y = dist - at - ln * gap
    here = h(3) < .80
    long_ = h(4) < .30
    a = np.where(long_, .0095, .0046)
    e = np.where(here, (np.hypot((x + .35 * y) / a, y / .0030) - 1) * .0030, 1)
    stem = np.where(here & ~long_, np.maximum(np.abs(x - .0042) - .0007, np.maximum(-y, y - .0190)), 1)
    d.raise_(np.minimum(e, stem), .0008, .0008)
    on_ = h(5) < lit
    d.paint("accent", np.where(on_, stem, np.minimum(e, stem)), .95, .0006)
    d.paint("glow", np.where(on_, e, 1), 1.0, .0006)
    for c in (at - .010, at + 4 * gap + .010):
        q = np.abs(dist - c) - .0014
        d.raise_(q, .0007, .0010)
        d.paint("accent", q, .95, .0007)


def turned(d, dist, run, a=.0050):
    d.sink(np.abs(dist - a - .0016) - .0006, .0005, .0010)
    d.stitch(np.abs(dist - a), run, pitch=.0060, r=.0006)


def spheres(d, cx, cy, radii, seed=3):
    """The music of the spheres, in gold thread: orbits, notes, and the lyre in the middle."""
    r = np.hypot(d.x - cx, d.y - cy)
    ang = np.arctan2(d.y - cy, d.x - cx)
    g = np.random.default_rng(seed)
    for k, q in enumerate(radii):
        gap = np.sin(ang * (2 + k % 3) + g.uniform(0, 6)) > -.86
        d.paint("accent", np.where(gap, np.abs(r - q) - (.0009 if k % 2 else .0016), 1), .95, .0007)
        for _ in range(3 + k):
            t = g.uniform(-math.pi, math.pi)
            u, v = d.x - cx - q * math.cos(t), d.y - cy - q * math.sin(t)
            u, v = u * math.cos(t) + v * math.sin(t), v * math.cos(t) - u * math.sin(t)
            e = (np.hypot(u / .0042, (v + .3 * u) / .0064) - 1) * .0042
            d.paint("accent", np.maximum(np.abs(v - .0060) - .0008, np.maximum(-u, u - .026)), .95, .0006)
            d.paint("glow" if g.random() < .6 else "accent", e, 1.0, .0007)
    lyre(d, cx, cy, radii[0] * .66, "accent", 1.0, 0, 1.0)


def rags(L, seed, hem=.05, slits=12, reach=(.06, .24)):
    """Hem coming apart into threads: > 0 where cloth is gone."""
    def fn(run, h):
        g = np.random.default_rng(seed)
        run, h = np.asarray(run, float), np.asarray(h, float)
        p = g.uniform(0, 6, 5)
        n = lambda f, k: np.abs(np.sin(run * f + p[k]))
        out = hem * (.12 + .40 * n(8.0, 0) ** 1.6 + .26 * n(21, 1) + .12 * n(67, 2) + .05 * n(260, 3)) - h
        for i in range(slits):
            c, d, w = (i + g.uniform(.2, .8)) / slits * L, g.uniform(*reach), g.uniform(.006, .014)
            cx = c + .012 * np.sin(h * 26 + c * 20)
            out = np.maximum(out, np.where(h < d, w * np.clip(1 - h / d, 0, 1) ** .8 - np.abs(run - cx) + .0010 * np.sin(h * 900), -1))
        return out
    return fn


def normals(P, centre):
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    return N if np.sum(N * (P - vec(*centre))) > 0 else -N


def skirts(parts, S, mats, Ms, K):
    """Two heavy panels from the belt to the ground, open down the front."""
    proxy = cloth_proxy(parts, .016, .006)
    nu, nv = 65, 85
    neck, angle = .290, 1.16
    length = soft((0, .780), (.10, .870), (.30, .960), (.60, .990), (1, .990))
    Q = pattern(nv, nu, neck, angle, length)
    H, z0 = S["hips"], 1.008
    out = []
    for sd in (1, -1):
        G = np.zeros((nv, nu, 3))
        for i in range(nu):
            a = i / (nu - 1)
            u = 19 + (150 - 19) * a
            p, n = H.P(z0, u), unit(H.N(z0, u) * vec(1, 1, 0))
            for j in range(nv):
                d = length(a) * j / (nv - 1)
                rip = (.017 * math.sin(a * 34 + sd) + .008 * math.sin(a * 61 + 2 * sd)) * min(1, d / .22)
                G[j, i] = (p + n * (.012 + .022 * float(smooth(0, .12, d)) + .120 * d + .115 * d * d + rip) - vec(0, 0, .968 * d)) * vec(sd, 1, 1)
        G[..., 2] = np.maximum(G[..., 2], .022)
        pins = np.zeros((nv, nu))
        pins[:] = .035
        pins[0], pins[1:3] = 1, .7
        P = hang_cloth(G, 48, 1.0, .5, pins, .012, .004)
        out.append(ease_cloth(P, proxy, .20, 3, .006, keep=2))
    discard(proxy)
    Lh = float(np.sum(np.linalg.norm(np.diff(Q[-1], axis=0), axis=1)))

    def art(d):
        e = d.edge
        side, run = e["first"]
        hd, hr = e["hem"]
        turn = np.minimum(side, hd)
        stave(d, turn, np.where(side < hd, run, hr + 1.31), .034, .0056, .036, 3, .5)
        turned(d, turn, np.where(side < hd, run, hr))
        for f in (-.17, .17):
            q = np.abs(d.x - f * (neck + angle * np.clip(d.y.max() - d.y, 0, 2)))
            d.groove(q, .0008, .0010, .5)
            d.stitch(np.abs(q - .0042), d.y, pitch=.0062, r=.0006, pucker=.0012)
        for k in range(3):                                              # single gold lines climb out of the border
            x0 = (-.30 + .24 * k) * d.w
            q = np.abs(d.x - x0 - .030 * np.sin(d.y * 7 + k * 2)) - .0008
            q = np.where((turn > .085) & (d.y < (-.05 + .08 * k) * d.t), q, 1)
            d.paint("accent", q, .85, .0007)

    def weights(sd):
        def w(p, v, a):
            leg = float(smooth(0, .14, v)) * (1 - .30 * a)
            knee = .80 * float(smooth(.590, .280, p[2]))
            s = ".L" if sd > 0 else ".R"
            r = {"DEF-spine": 1 - leg, "DEF-thigh" + s: leg * (1 - knee), "DEF-shin" + s: leg * knee}
            return {b: x for b, x in r.items() if x > .004}
        return w
    for sd, P in zip((1, -1), out):
        cloth_panel(Ms, P, Q, art, weights(sd), "cloth", "lining", .0034, (0, 0, .7), holes=rags(Lh, 6 + sd, .030, 10, (.03, .13)), settle=0, trim=True)
        chimes(K, P, normals(P, (0, 0, .7)), (9, 14, 19, 24, 29, 34), sd, weights(sd))
    log("robes draped")
    return out


def tabard(parts, S, mats, Ms):
    """The long front fall, with the score sewn down the middle."""
    proxy = cloth_proxy(parts, .014, .005, .004)
    nu, nv = 25, 69
    W = .190
    length = soft((0, .700), (.5, .840), (1, .700))
    G, Q = np.zeros((nv, nu, 3)), np.zeros((nv, nu, 2))
    for i in range(nu):
        a = i / (nu - 1)
        for j in range(nv):
            v = j / (nv - 1)
            x = (a - .5) * W * (1 + .35 * v)
            G[j, i] = vec(x, -.150 - .016 * (1 - (2 * a - 1) ** 2) - .105 * math.sin(min(v * 1.6, 1) * math.pi / 2) - .008 * math.sin(a * 19) * min(1, v * 3), .984 - length(a) * v)
            Q[j, i] = (x, -length(a) * v)
    pins = np.zeros((nv, nu))
    pins[:] = .03
    pins[0], pins[1:3] = 1, .6
    P = ease_cloth(hang_cloth(G, 40, 1.6, .5, pins, .004, .004), proxy, .25, 4, .006, keep=2)
    discard(proxy)

    def art(d):
        for k in ("first", "last"):
            dist, run = d.edge[k]
            q = np.abs(dist - .012) - .0016
            d.raise_(q, .0007, .0010)
            d.paint("accent", q, .95, .0007)
            turned(d, dist, run)
        hd, hr = d.edge["hem"]
        q = np.abs(hd - .012) - .0016
        d.paint("accent", q, .95, .0007)
        c = d.t / 2 - .200
        lyre(d, 0, c, .062, "accent", 1.0, 0)
        x = np.abs(d.x)
        for k in range(5):                                              # five strings run the whole length
            q = np.abs(d.x - (k - 2) * .0125) - .0012
            q = np.where((d.y < c - .100) & (hd > .040), q, 1)
            d.raise_(q, .0005, .0008)
            d.paint("accent", q, .95, .0006)
        g = np.random.default_rng(12)
        for y in np.arange(c - .125, -d.t / 2 + .060, -.0225):
            k = g.integers(5)
            e = (np.hypot((d.x - (k - 2) * .0125 + .3 * (d.y - y)) / .0072, (d.y - y) / .0048) - 1) * .0048
            e = np.where(hd > .034, e, 1)
            s_ = np.maximum(np.abs(d.y - y - .0046) - .0008, np.maximum(d.x - (k - 2) * .0125, (k - 2) * .0125 - .026 - d.x))
            d.paint("accent", np.where(hd > .034, s_, 1), .95, .0006)
            d.paint("glow" if g.random() < .55 else "accent", e, 1.0, .0007)

    def weights(p, v, a):
        leg = .80 * float(smooth(.0, .22, v))
        l = float(smooth(-.055, .055, p[0]))
        knee = .75 * float(smooth(.560, .420, p[2]))
        w = {"DEF-spine": 1 - leg, "DEF-thigh.L": leg * l * (1 - knee), "DEF-thigh.R": leg * (1 - l) * (1 - knee), "DEF-shin.L": leg * l * knee, "DEF-shin.R": leg * (1 - l) * knee}
        top = sorted(w.items(), key=lambda q: -q[1])[:4]
        t = sum(x for _, x in top)
        return {b: x / t for b, x in top if x > .004}
    cloth_panel(Ms, P, Q, art, weights, "cloth", "lining", .0030, (0, .1, .6), settle=1)
    log("tabard draped")
    return P


def mantle(parts, S, mats, Ms):
    """The great robe behind: from the shoulders to the ground and a little further."""
    proxy = cloth_proxy(parts, .016, .005, .004)
    nu, nv = 97, 117
    length = soft((0, 1.30), (.12, 1.42), (.32, 1.50), (.5, 1.53), (.68, 1.50), (.88, 1.42), (1, 1.30))
    neck, angle = .420, .92
    Q = pattern(nv, nu, neck, angle, length)
    line = path_points([vec(.172, .050, 1.532), vec(.142, .098, 1.546), vec(.080, .128, 1.548), vec(0, .138, 1.546), vec(-.080, .128, 1.548), vec(-.142, .098, 1.546), vec(-.172, .050, 1.532)], nu)
    G = np.zeros((nv, nu, 3))
    for i in range(nu):
        e = i / (nu - 1)
        s = 1 - 2 * e
        o = unit(vec(.60 * s, 1, 0))
        for j in range(nv):
            d = length(e) * j / (nv - 1)
            wave = (.028 * math.sin(e * 44) + .012 * math.sin(e * 83 + 1.3) + .014 * math.sin(e * 23 + 4)) * min(1, d / .34)
            G[j, i] = line[i] + o * (.012 + .040 * float(smooth(0, .09, d)) + .185 * d + .055 * d * d + wave) + vec(s * .30 * d * (1 + .22 * d), 0, -.955 * d)
    G[..., 2] = np.maximum(G[..., 2], .020)
    pins = np.zeros((nv, nu))
    pins[:] = .045
    pins[0], pins[1:3] = 1, .55
    P = hang_cloth(G, 46, 1.1, .5, pins, .012, .004)
    P = ease_cloth(P, proxy, .40, 7, .006, keep=2)
    P[..., 2] = np.maximum(P[..., 2], .012)
    discard(proxy)
    L = float(np.sum(np.linalg.norm(np.diff(Q[-1], axis=0), axis=1)))
    mid = Q[int(.40 * nv), nu // 2] - (Q.reshape(-1, 2).min(0) + Q.reshape(-1, 2).max(0)) / 2

    def art(d):
        e = d.edge
        hd, hr = e["hem"]
        fd, fr = e["first"]
        ld, lr = e["last"]
        side = np.minimum(fd, ld)
        turn = np.minimum(side, hd)
        stave(d, turn, np.where(side < hd, np.where(fd < ld, fr, lr), hr + .77), .040, .0066, .042, 5, .5)
        turned(d, turn, np.where(side < hd, np.where(fd < ld, fr, lr), hr))
        for f in (-.32, 0, .32):
            q = np.abs(d.x - f * (neck + angle * np.clip(d.y.max() - d.y, 0, 2)))
            q = np.where(np.hypot(d.x - mid[0], d.y - mid[1]) > .235, q, 1)
            d.groove(q, .0008, .0010, .5)
            d.stitch(np.abs(q - .0042), d.y, pitch=.0062, r=.0006, pucker=.0012)
        spheres(d, mid[0], mid[1], (.080, .118, .160, .205), 4)
        for k in range(5):                                              # strings fall from the lyre to the hem
            x0 = (k - 2) * .016
            t = np.clip((mid[1] - .205 - d.y) / 1.0, 0, 1)
            q = np.abs(d.x - x0 * (1 + 5.5 * t)) - .0010
            q = np.where((d.y < mid[1] - .222) & (turn > .100), q, 1)
            d.paint("accent", q, .9, .0007)

    def weights(p, v, a):
        """Three chains of robe bones; the legs carry a share so a back-swing lifts the cloth."""
        f = min(v * 4, 3.999)
        k = int(f)
        w = {}
        for nm, c in (("l", 0.0), ("c", .5), ("r", 1.0)):
            side = max(0.0, 1 - abs(a - c) / .5)
            for b, x in ((k, 1 - f + k), (k + 1, f - k)):
                n = CH if b == 0 else "DEF-cape_%s.0%d" % (nm, b)
                w[n] = w.get(n, 0) + side * x
        leg = .60 * float(smooth(.40, .75, v))
        l = float(smooth(-.10, .10, p[0]))
        w = {b: x * (1 - leg) for b, x in w.items()}
        w["DEF-thigh.L"], w["DEF-thigh.R"] = leg * l, leg * (1 - l)
        top = sorted(w.items(), key=lambda q: -q[1])[:4]
        t = sum(x for _, x in top)
        return {b: x / t for b, x in top if x > .004}
    cloth_panel(Ms, P, Q, art, weights, "cloth", "lining", .0034, (0, -.10, .9), holes=rags(L, 8, .045, 16, (.04, .20)), settle=0, rows=[*range(0, 20, 2), *range(20, nv, 4)])
    log("mantle draped")
    return P


def sleeves(parts, S, mats, Ms, K):
    """Hanging sleeves: caught along the top of the arm, falling behind it to a long point."""
    proxy = cloth_proxy(parts, .013, .004, .004)
    nu, nv = 41, 61
    D1, D2 = unit(EL - SH), unit(WR - EL)
    t0, t1 = .120, L_ARM - .034
    drop = soft((0, .360), (.25, .520), (.50, .610), (.78, .520), (1, .300))
    for sd in (1, -1):
        G, Q = np.zeros((nv, nu, 3)), np.zeros((nv, nu, 2))
        for i in range(nu):
            a = i / (nu - 1)
            t = t0 + (t1 - t0) * a
            c = np.asarray(arm_c(t))
            D = unit(D1 + (D2 - D1) * float(smooth(L_UP - .06, L_UP + .06, t)))
            up = unit(Z_ - D * float(np.dot(Z_, D)))
            back = unit(np.cross(D, up))
            back = back if back[1] > 0 else -back
            r = .078 - .012 * a
            L = drop(a) + r * 1.9
            for j in range(nv):
                s = L * j / (nv - 1)
                th = -34 + s / r * 180 / math.pi                        # over the top of the arm, then straight down behind it
                if th < 84:
                    p = c + (up * math.cos(rad(th)) + back * math.sin(rad(th))) * r
                    s0, p0 = s, p
                else:
                    e = s - s0
                    p = p0 + vec(.10 * (a - .45) * e, .20 * e + (.022 * math.sin(a * 30 + sd) + .009 * math.sin(a * 55)) * min(1, e / .12), -.97 * e)
                G[j, i] = p * vec(sd, 1, 1)
                Q[j, i] = (a * (t1 - t0), -s)
        pins = np.zeros((nv, nu))
        pins[:] = .03
        pins[:9] = np.linspace(1, .5, 9)[:, None]
        P = hang_cloth(G, 42, 1.0, .45, pins, .010, .004)
        P = ease_cloth(P, proxy, .20, 3, .005, keep=6)
        Lh = float(np.sum(np.linalg.norm(np.diff(Q[-1], axis=0), axis=1)))

        def art(d):
            hd, hr = d.edge["hem"]
            ld, lr = d.edge["last"]
            fd, fr = d.edge["first"]
            turn = np.minimum(hd, ld)
            stave(d, turn, np.where(ld < hd, lr, hr + .91), .026, .0046, .032, 9, .5)
            turned(d, np.minimum(turn, fd), np.where(ld < hd, lr, hr))
            td, tr = d.edge["top"]
            q = np.abs(td - .010) - .0020
            d.raise_(q, .0008, .0010)
            d.paint("accent", q, .95, .0007)

        def weights(p, v, a, sd=sd):
            """The arm holds the top; the fall swings on its own two bones."""
            s = ".L" if sd > 0 else ".R"
            t = t0 + (t1 - t0) * a
            f = float(smooth(L_UP - .05, L_UP + .05, t))
            h = float(smooth(.16, .46, v))
            w = {"DEF-upper_arm" + s: (1 - f) * (1 - h), "DEF-forearm" + s: f * (1 - h), "DEF-sleeve_a" + s: (1 - f) * h, "DEF-sleeve_b" + s: f * h}
            return {b: x for b, x in w.items() if x > .004}
        cloth_panel(Ms, P, Q, art, weights, "cloth", "lining", .0030, (sd * .30, -.10, 1.2), holes=rags(Lh, 14 + sd, .030, 5, (.04, .16)), settle=0)
        N = normals(P, (sd * .30, .02, 1.15))
        for a, w_ in ((.03, UB), (.38, UB), (.60, FB), (.97, FB)):         # gold bars pin it to the arm
            i = int(round(a * (nu - 1)))
            i = min(max(i, 1), nu - 2)
            bn = w_ if sd > 0 else w_.replace(".L", ".R")
            pts = [P[j, i] + N[j, i] * .0040 for j in (0, 3, 6, 9, 12)]
            strap(K, pts, [N[j, i] for j in (0, 3, 6, 9, 12)], .0140, .0050, GOLD, bn, 13, art=art_score(0, .0022, wire=False))
    discard(proxy)
    log("sleeves draped")


# ----------------------------------------------------------------- colours ---
ROSELIGHT = (.190, .0036, .066)
CONDUCTOR_COLOURS = dict(
    paint=((.0300, .0085, .0215), (.0150, .0040, .0105)), second=((.090, .024, .056), (.048, .013, .030)), third=((.150, .016, .070), (.070, .008, .032)), shine=((.46, .40, .43), (.27, .24, .26)), mark=(.60, .46, .38), mark2=(.60, .46, .38),
    accent=((.430, .240, .130), (.270, .145, .076)), steel=((.066, .028, .048), (.118, .056, .088)), dark=((.0125, .0080, .0115), (.027, .018, .025)),
    primer=(.070, .050, .062), chip=((.120, .105, .115), (.44, .40, .42)), wear=-.02, burnt=False, streak=(.22, (.040, .018, .028)), grime=.55, dust=.12, aged=(.080, .050, .068),
    glow=ROSELIGHT, visor=((.030, .0010, .010), (1.0, .20, .55), (.40, .010, .14)),
    cloth=((.0660, .0125, .0360), (.0330, .0062, .0185), (.150, .040, .092), (.0085, .0020, .0052), (.026, .008, .016)), cloth_mark=(.300, .080, .180), trim=((.330, .185, .090), (.560, .350, .190)), trim_metal=.45, hem=(.34, .02),
    cloth_glow=ROSELIGHT, lining=((.0600, .0045, .0230), (.0320, .0024, .0125), (.092, .010, .040)))


def conductor_materials():
    M = soldier_materials(**CONDUCTOR_COLOURS)
    keep = {k: M[k] for k in ("enamel", "gun", "dark", "third", "cloth", "lining")}
    keep.update(cyber_materials(shell=((.030, .012, .024), (.070, .030, .056)), deep=((.012, .008, .011), (.030, .020, .028)), steel=((.170, .150, .165), (.330, .295, .320)), bronze=((.300, .165, .085), (.540, .335, .185)), sword=((.190, .165, .185), (.300, .270, .295)), shine=(.70, .62, .60), oil=(.090, .030, .090),
                                burnt=(.030, .010, .020), dust=(.110, .090, .100), dusty=.12, cable=((.0085, .0048, .0075), (.024, .014, .021), (.085, .060, .076)), glow=ROSELIGHT, core=(.80, .13, .42)))

    def glass(N):
        """Rose glass with the song behind it."""
        H = N.sheet(0)[0]
        accent, glow, cut = N.sheet(1)[1], N.sheet(1)[3], N.sheet(2)[0]
        haze = N.noise(26, 5, .6)
        col = N.mix(cut, (.040, .0070, .022), (.0030, .0012, .0022))
        return dict(color=col, rough=N.add(.09, N.mul(haze, .16)), height=N.mul(H, .001), emit=N.mix(accent, N.mix(glow, (0, 0, 0), ROSELIGHT), (.80, .13, .42)), power=5.0, round=0)
    keep["glass"] = material("Glass", glass, "hard")
    return keep


def build_conductor():
    new_scene("The Conductor")
    fine = float(os.environ.get("KIT_RES", 2400))                          # finer sculpting to suit 4K textures
    CANVASES.res = fine
    CANVASES.reset()
    CANVASES.res = fine * .58                                              # cloth is large and soft
    mats = conductor_materials()
    CANVASES.res = fine
    S = surfaces()
    inner = [(S["torso"], .880, 1.69, -.013, 40, False), (S["leg"], .950, .090, -.012, 22, True), (S["arm"], -.030, L_ARM + .004, -.010, 18, True)]
    sinew, sinew_hi = cable_body(muscles(S), inner, mats, voxel=.0185)
    X, A, Y, R, K = Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
    head(X, S)
    crest(X, S)
    torso_armour(X, S)
    collar(X, S)
    belt(X, S)
    pauldrons(A, S)
    arms(A, S)
    hands(A, S)
    rings(R, S)
    legs(Y, S)
    feet(Y, S)
    up, ar, ri, lo = X.build("Torso", mats), A.build("Arms", mats), R.build("Rings", mats), Y.build("Lower", mats)
    log("armour modelled")
    CANVASES.res = fine * .58
    Cl = (Mesh(), Mesh())
    body = [sinew, *up.values(), *ar.values()]
    skirts([sinew, *up.values(), *lo.values()], S, mats, Cl, K)
    t = Cl[0].build("tmp", mats)["cape"]
    tabard([sinew, *up.values(), *lo.values(), t], S, mats, Cl)
    mantle([*body, *lo.values(), t], S, mats, Cl)
    sleeves(body, S, mats, Cl, K)
    tendrils(K, S)
    CANVASES.res = fine
    discard(t)
    ex = K.build("Chimes", mats)
    cl, cl_hi = Cl[0].build("Robe", mats)["cape"], Cl[1].build("Robe_detail", mats)["cape"]
    sets = {"conductor_torso": [(up["hard"], None), (ex["hard"], None)], "conductor_limbs": [(ar["hard"], None), (ri["hard"], None), (lo["hard"], None)], "conductor_cape": [(cl, cl_hi)], "conductor_sinew": [(sinew, sinew_hi)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    left = [o.name for q in (up, ar, ri, lo, ex) for o in q.values() if o not in every]
    assert not left, "parts left out of the texture sets: %s" % left
    CANVASES.finish(every, mats.values())
    fit = {"spine": ((0, .012, .95), (0, .006, 1.05)), "spine.001": ((0, .006, 1.05), (0, .002, 1.14)), "spine.002": ((0, .002, 1.14), (0, .002, 1.25)), "spine.003": ((0, .002, 1.25), (0, .012, 1.53)), "spine.004": ((0, .012, 1.53), (0, .006, 1.58)),
           "spine.005": ((0, .006, 1.58), (0, .000, 1.650)), "spine.006": ((0, .000, 1.650), (0, .000, 1.900)), "shoulder_L": ((.022, -.006, 1.490), (.168, .010, 1.506)),
           "shin_L": ((.115, -.006, .505), (.126, .013, .106)), "foot_L": ((.126, .013, .106), (.128, -.115, .034)), "toe_L": ((.128, -.115, .034), (.128, -.235, .030)), "heel.02_L": ((.088, .080, 0), (.168, .080, 0))}
    chain = []
    for nm, s in (("l", 1), ("c", 0), ("r", -1)):
        pts = [(s * x, y, z) for x, y, z in ((.130, .120, 1.545), (.200, .190, 1.180), (.280, .270, .810), (.360, .345, .440), (.430, .410, .060))]
        for k in range(4):
            chain.append(("cape_%s.0%d" % (nm, k + 1), "spine.003" if k == 0 else "cape_%s.0%d" % (nm, k), pts[k], pts[k + 1]))
    for s, sg in ((".L", 1), (".R", -1)):
        m = vec(sg, 1, 1)
        for nm, c, n in (("ring_a", SH + vec(.102, -.023, .046), vec(.74, -.27, .62)), ("ring_b", SH + vec(.144, .023, .021), vec(.79, -.10, .60)), ("ring_c", np.asarray(arm_c(.205)), unit(EL - SH))):
            c, n = np.asarray(c) * m, unit(n) * m                          # each ring spins about its own bone
            chain.append((nm + s, ("upper_arm" if nm == "ring_c" else "shoulder") + s, tuple(c), tuple(c + n * .08)))
        for nm, t, ln in (("sleeve_a", .20, .36), ("sleeve_b", L_UP + .13, .52)):
            c = (np.asarray(arm_c(t)) + vec(0, .070, -.02)) * m
            chain.append((nm + s, ("upper_arm" if nm == "sleeve_a" else "forearm") + s, tuple(c), tuple(c + vec(sg * .02, .05, -ln))))
    joints, extra = scale_up(every, soldier_joints(**fit), chain, SIZE)
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Conductor", joints, extra)
    skin_suit(sinew, rig)
    return dict(rig=rig, sets=sets, mats=mats, cull=("Robe",), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_conductor(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
