# ============================================================================
#  PEOPLE KIT, HAIR  (id: kit_hair)   fifteen hairstyles for the heads of kit_faces
#  All of them are made on the same skull, so any style fits any face.
# ============================================================================
ID = "kit_hair"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

HAIRLINE = dict(hairline=8.3, peak=.35)
DUMMY = dict(tone=(.300, .235, .200), warm=(.32, .20, .17), cool=(.25, .20, .19), lip=(.29, .19, .17), age=.25, hair=(.10, .085, .078), scalp=.80, brow=.6, blush=.3, **HAIRLINE)      # a plain head to show them on
FALL = lambda p, s=0: (lambda w: {"DEF-spine.006": 1 - w, "DEF-spine.003": w} if w > .01 else {"DEF-spine.006": 1.0})(.62 * float(smooth(1.600, 1.480, p[2])))      # long hair half follows the shoulders


def under(L, s, deep=.55):
    """Hair-coloured mat under a looser style, so that no scalp shows wherever locks part."""
    L.underlay(lambda c: np.where((c[:, 2] > 1.6) | (c[:, 1] > -4.0), hair_edge(c[:, 0], c[:, 1], c[:, 2], s), -1), np.random.default_rng(3), deep=deep)


def soft_front(L, s, ln=.022):
    """Fine short hairs combed back along the whole brow, so that the hairline is not a row of blunt ends."""
    close_part(L, s, 0, 5.4, seed=78, ln=ln, wide=.0042, out=0, deep=.55)


def eased(pts, times=2):
    """Takes the kinks out of a long lock."""
    p = np.array(pts)
    for _ in range(times):
        p[1:-1] = (p[:-2] + p[1:-1] * 2 + p[2:]) / 4
    return p


def buzz(L, s):
    hair_crop(L, s, ln=.0055, gap=.0046, wide=.0050, curl=.25, stand=.60, deep=.40)


def short_messy(L, s):
    under(L, s, .95)
    hair_short(L, s, top=.060, side=.022, part=1.5, sweep=.75, volume=.012, mess=.32, fringe=.30, back=.036, seed=12, curl=.15, lift=.55, wide=.0145, only=lambda c: not SIDES(c))


def side_part(L, s):
    under(L, s, .95)
    hair_short(L, s, top=.078, side=.022, part=3.4, sweep=1.1, volume=.012, mess=.09, fringe=-.40, back=.034, seed=21, lift=.55, hug=.80, wide=.0150, only=lambda c: not SIDES(c))
    close_part(L, s, 3.4, 1.3)


def swept_back(L, s):
    under(L, s, 1.2)
    hair_short(L, s, top=.100, side=.040, part=0, sweep=.22, volume=.014, mess=.09, fringe=-1.0, back=.062, seed=7, lift=.75, hug=.75, only=lambda c: not SIDES(c))
    soft_front(L, s, .030)


def tight_curls(L, s):
    """Close-cut coils: round curls sitting on a short dark crop."""
    hair_crop(L, s, .0065, top=1.2, curl=.9)
    coils(L, s, ((.0072, .004, .008), (.0066, .008, .014), (.0064, .013, .020)), 57, size=(.0034, .0054), wide=.0084)


def afro(L, s):
    """A round cloud of curls."""
    hair_crop(L, s, .016, top=1.4, curl=.9)
    coils(L, s, ((.0085, .016, .030), (.0074, .028, .044), (.0064, .040, .056)), 31)


def top_knot(L, s):
    top = lambda c: c[2] > 5.0 and abs(c[0]) < 5.2 + .18 * c[2]
    G, n = hair_tied(L, s, (0, 5.0, 9.5), volume=.0062, loose=.05, wisps=5, only=top)
    soft_front(L, s)
    hair_bun(L, G, n, .027, seed=5)
    hair_crop(L, s, ln=.0048, gap=.0046, wide=.0048, curl=.25, stand=.55, deep=.40, only=lambda c: not (c[2] > 6.4 and abs(c[0]) < 4.0 + .18 * c[2]))
    L.both = False


def low_bun(L, s):
    under(L, s, .95)
    G, n = hair_tied(L, s, (0, 9.0, -2.0), volume=.0044, loose=.03, wisps=6, over=True)
    soft_front(L, s)
    hair_bun(L, G, n + vec(0, 0, -.1), .031)


def tail_of(L, G, n, way, r, seed=5, many=46, spread=1.5):
    """Loose locks falling from a tie. way(t): offset from the tie at 0-1; r: thickness there."""
    g = np.random.default_rng(seed)
    P = np.array([way(t) for t in np.linspace(0, 1, 9)])
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    for i in range(many):
        a, q, l = g.uniform(0, 2 * math.pi), math.sqrt(g.uniform(.02, 1)), g.uniform(.72, 1.05)
        ph, am = g.uniform(0, 7), g.uniform(.001, .004)
        pts, ns = [], []
        for k in range(9):
            t = k / 8 * l
            j = min(int(t * 8), 7)
            f = t * 8 - j
            c, d = P[j] * (1 - f) + P[j + 1] * f, unit(T[j] * (1 - f) + T[j + 1] * f)
            x = unit(np.cross(d, vec(0, 1, .2)))
            y = np.cross(d, x)
            w = r * (.45 + spread * math.sin(min(1, .1 + t * 1.1) * math.pi * .62) * .55) * (1 - .55 * smooth(.75, 1.05, t))
            o = x * math.cos(a) + y * math.sin(a)
            pts.append(G + c + o * w * q + x * am * math.sin(t * 9 + ph))
            ns.append(o)
        L.card(eased(pts), ns, .0150, .0085, bone=FALL, column=int(g.choice((0, 1, 1, 2, 2, 3) if q < .7 else (2, 3, 4, 5))), soft=.65, flip=g.random() < .5, tilt=g.normal(0, .25), v1=g.uniform(.85, 1), pinch=.45)
    for k in range(9):                                                   # a lock wound round the tie
        a0 = k * .7
        pts = [G + n * (.004 + .0012 * (k % 4)) + (unit(np.cross(n, vec(1, 0, .01))) * math.cos(a0 + t) + np.cross(n, unit(np.cross(n, vec(1, 0, .01)))) * math.sin(a0 + t)) * r * .62 for t in np.linspace(0, 2.4, 6)]
        L.card(pts, [unit(p - G) for p in pts], .011, .009, 1, soft=.6, v1=.8)


def ponytail(L, s):
    G, n = hair_tied(L, s, (0, 9.0, 5.0), volume=.0048, loose=.04, wisps=9)
    soft_front(L, s)
    tail_of(L, G, n, lambda t: vec(.006 * math.sin(t * 4), .012 + .052 * math.sin(min(1, t * 1.6) * math.pi / 2) + .004 * t, .016 * math.sin(min(1, t * 3) * math.pi) - .215 * t ** 1.35), .0155, many=54)


def long_braid(L, s):
    G, n = hair_tied(L, s, (0, 8.9, -1.0), volume=.0046, loose=.035, wisps=9, over=True)
    soft_front(L, s)
    path = [G - n * .004, G + vec(0, .022, -.012), G + vec(.002, .042, -.060), G + vec(-.002, .052, -.130), G + vec(.002, .056, -.210), G + vec(0, .052, -.290)]
    hair_braid(L, path, .0170, 7.5, out=(0, 1, .1), bone=FALL)
    hair_wrap(L, G + n * .012 + vec(0, 0, -.004), n + vec(0, 0, -.35), .0130)


def cornrows(L, s):
    """Eleven rows plaited flat on the head, meeting low at the back."""
    hair_crop(L, {**s, "hairline": 8.25, "recede": -1, "peak": 0, "arch": .094}, ln=.0026, gap=.0046, wide=.0042, curl=.2, stand=.35, deep=.45)
    rows = (-6.2, -5.1, -3.9, -2.65, -1.35, 0, 1.35, 2.65, 3.9, 5.1, 6.2)
    for i, x in enumerate(rows):
        a = abs(x)
        way = [(x * .96, -9.9 + .10 * a * a, 8.3 - .100 * a * a), (x * 1.06, -5.5, 11.6 - .140 * a * a), (x * 1.12, 0, 12.4 - .140 * a * a), (x * 1.04, 5.0, 9.6 - .10 * a * a), (x * .86, 8.2, 4.0 - .03 * a * a), (x * .68, 8.0, -1.5 - .03 * a * a), (x * .52, 6.4, -6.4)]
        pts = []
        for m, w in enumerate(path_points([vec(*w) for w in way], 44)):
            p, n = L.front(x * .96, 8.15 - .092 * a * a) if m == 0 else scalp_spot(L, *w)
            pts.append(p + n * .0050)
        pts = eased(pts, 2)
        pts = [q if (q - L.skin(q)[0]) @ L.skin(q)[1] > .0042 else L.skin(q)[0] + L.skin(q)[1] * .0042 for q in pts]
        hair_braid(L, pts, .0084, 13, seed=20 + i, out=tuple(scalp_spot(L, x * 1.10, 0, 12.4 - .13 * a * a)[1]), tail=.014, start=.70)


def rope(L, pts, ns, r0, r1, g, col, sides=6):
    """One round, matted lock: a closed knobbly tube, with the hairs of the picture winding round it."""
    pts = np.asarray(pts, float)
    n = len(pts)
    T = np.gradient(pts, axis=0)
    base, ph, col = len(L.v), g.uniform(0, 7, 6), int(col) % 2
    wind, tall = g.uniform(.9, 1.7) * g.choice((-1, 1)), g.uniform(.62, .80)
    x = None
    for i in range(n):
        t = i / (n - 1)
        d = unit(T[i])
        x = unit(np.cross(d, ns[i])) if x is None else unit(x - d * (x @ d))
        y = np.cross(d, x)
        r = r0 + (r1 - r0) * t
        r *= 1 + .13 * math.sin(t * 17 + ph[0]) + .10 * math.sin(t * 31 + ph[1]) + .07 * math.sin(t * 53 + ph[2])
        r *= (.55 + .45 * float(smooth(0, .05, t))) * (1 - .72 * float(smooth(.93, 1.0, t)))
        for j in range(sides + 1):                                       # first and last corner share a place, not a spot in the picture
            h = 2 * math.pi * (j / sides + wind * t)                     # the tube itself is twisted
            k = r * (1 + .10 * math.sin(2 * h + t * 14 + ph[3]) + .06 * math.sin(3 * h - t * 23 + ph[4]))
            q = x * math.cos(h) + y * math.sin(h)
            L.v.append(pts[i] + q * k)
            L.n.append(unit(q * .86 + ns[i] * .14 + d * (.6 if i == n - 1 else 0)))
            L.w.append(FALL(pts[i], t) if callable(FALL) else dict(FALL) if isinstance(FALL, dict) else {FALL: 1.0})
    c = sides + 1
    at = lambda i, j: ((col + .08 + .84 * j / sides) / 8, (2046 - 1530 * tall * i / (n - 1)) / 2048)
    for i in range(n - 1):
        for j in range(sides):
            a, b = base + i * c + j, base + (i + 1) * c + j
            L.f.append([a, a + 1, b + 1, b])
            L.uv.append([at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)])
    e = len(L.v)                                                         # close the end
    L.v.append(pts[-1] + unit(T[-1]) * r1 * .35)
    L.n.append(unit(T[-1]))
    L.w.append(dict(L.w[-1]))
    for j in range(0, sides, 2):
        a = base + (n - 1) * c + j
        L.f.append([a, a + 1, a + 2, e])
        L.uv.append([at(n - 1, j), at(n - 1, j + 1), at(n - 1, j + 2), at(n - 1, j + 1)])


def dreads(L, s):
    """Thick locks from a middle parting to just above the collar."""
    g = np.random.default_rng(17)
    inside = lambda c: hair_edge(c[:, 0], c[:, 1], c[:, 2], s)
    L.underlay(inside, g, deep=.80, flow=lambda c: vec(1 if c[0] > 0 else -1, .15, -.15 * abs(c[0])))
    for p, n, c in L.roots(inside, .0235, 23) + [q for q in L.roots(inside, .0120, 24) if abs(q[2][0]) < 1.1 and q[2][2] > 5] + [q for q in L.roots(inside, .0135, 25) if inside(q[2][None])[0] < 1.5 and q[2][2] > 5]:
        if SIDES(c) or (abs(c[0]) > 6.2 and c[2] < 2.4 and c[1] < -3):
            continue
        sd = 1 if c[0] > g.normal(0, .3) else -1
        z0, z1 = p[2], g.uniform(1.500, 1.575) + .010 * smooth(2, 9, c[1])
        ln = (z0 - z1) * 1.12 + .035 * float(smooth(5, 11, c[2]))
        back = float(smooth(-9.5, -5.0, c[1]))
        out = 1 - float(smooth(-1.5, 4.0, c[1])) * float(smooth(10.0, 6.0, c[2]))      # at the back it just hangs down
        ph, am = g.uniform(0, 7, 2), g.uniform(.10, .34)
        aim = lambda q, t, sd=sd, back=back, out=out, ph=ph, am=am: vec(sd * out * (1.0 - .9 * float(smooth(.10, .42, t))), (1 - out) * .35 * float(smooth(.5, 0, t)) + .30 * (1 - back) * float(smooth(.75, 0, t)) + .10, -.30 - 1.5 * float(smooth(.05, .35, t))) + vec(math.sin(t * 9 + ph[0]), math.cos(t * 8 + ph[1]), 0) * am * float(smooth(.25, .6, t))
        lift = g.uniform(.004, .026)
        pts, ns = L.grow(p, unit(aim(p, 0) + n * .9), ln, 19, lambda t, k=lift: .005 + k * float(smooth(0, .25, t)), aim, fall=.15, stiff=.50, hug=.10)
        pts = eased(pts, 4)
        rope(L, pts, ns, g.uniform(.0074, .0102), g.uniform(.0052, .0072), g, int(g.integers(2)))


def shoulder_long(L, s):
    """Falls from a soft parting past the jaw, tucked behind one ear."""
    L.both = True
    g = np.random.default_rng(41)
    inside = lambda c: np.minimum(hair_edge(c[:, 0], c[:, 1], c[:, 2], s), np.where((np.abs(c[:, 0]) > 4.0) & (c[:, 1] < -4), c[:, 2] - 8.6 + 1.9 * (np.abs(c[:, 0]) - 4.2), 99))      # rounded corners
    L.underlay(lambda c: np.where((c[:, 2] > 1.2) | (c[:, 1] > -4.2), inside(c), -1), g, deep=.70, flow=lambda c: vec(1 if c[0] > 1.2 else -1, .15, -.15 * abs(c[0])))
    R = L.roots(inside, .0084, 5) + [q for q in L.roots(inside, .0040, 6) if abs(q[2][0] - 1.2) < 1.3 and q[2][2] > 4] + [q for q in L.roots(inside, .0034, 7) if inside(q[2][None])[0] < 1.3 and q[2][2] > 4.5]
    rim = lambda c: min(float(inside((c + vec(*o))[None])[0]) for o in ((0, 0, 0), (-.9, 0, 0), (.9, 0, 0), (0, 0, -.7), (0, -.7, 0)))      # also sees a corner of the hairline
    R += [q for q in L.roots(inside, .0034, 8) if q[2][2] > 3.6 and q[2][1] < -4 and abs(q[2][0]) > 3.2 and rim(q[2]) < .5]
    for p, n, c in R:
        if SIDES(c) or (abs(c[0]) > 6.6 and -7.6 < c[1] < -2.8 and c[2] < 3.0):
            continue
        e = rim(c)
        sd = 1 if c[0] > 1.2 + g.normal(0, .35) else -1
        z1 = g.uniform(1.520, 1.560)
        ln = (p[2] - z1) * 1.10 + .040 * float(smooth(5, 11, c[2]))
        front = float(smooth(-4.5, -8.5, c[1]))
        tuck = front * (.42 if sd < 0 else .30)
        near = float(smooth(1.1, .1, abs(c[0] - 1.2))) * float(smooth(2.0, 5.0, c[2]))
        out = 1 - float(smooth(-1.5, 4.0, c[1])) * float(smooth(10.0, 6.0, c[2]))
        aim = lambda q, t, sd=sd, front=front, tuck=tuck, out=out, near=near: vec(sd * out * (1.05 - .95 * float(smooth(.08, .38, t))) * (1 - near * .35 * float(smooth(.12, .02, t))), .40 * near * float(smooth(.12, .02, t)) + (1 - out) * .35 * float(smooth(.5, 0, t)) + .9 * tuck * float(smooth(.62, .10, t)) + .05, -.15 - 1.6 * float(smooth(.04, .34, t)))
        ph, am = g.uniform(0, 7), g.uniform(.05, .22)
        bend = lambda q, t, aim=aim, ph=ph, am=am: aim(q, t) + vec(math.sin(t * 8 + ph) * am, math.cos(t * 7 + ph) * am, 0) * float(smooth(.3, .7, t))
        lift = g.uniform(.004, .016)
        pts, ns = L.grow(p, unit(aim(p, 0) + n * (.55 - .30 * near) + g.normal(0, .07, 3)), ln, 16, lambda t, k=lift: .0014 + k * float(smooth(0, .30, t)), bend, fall=.12, stiff=.60, hug=.12)
        pts = eased(pts, 9)
        for i in range(6):                                               # the smoothing pulls the roots into the head: out again
            q, n_ = L.skin(pts[i])
            pts[i] = pts[i] + n_ * max(0.0, (.0016 if i == 0 else .0030) - float((pts[i] - q) @ n_))
        edge = e < (1.0 if c[2] > 4.5 and c[1] < -4 else .32)                # fine, pointed roots along the whole front
        w = .0165 * g.uniform(.75, 1.2) * (.70 if edge else 1)
        L.card(pts, ns, w, w * .70, int(g.choice((4, 5, 6))) if edge else int(g.choice((0, 1, 1, 2, 2, 3, 4))), soft=.72, flip=g.random() < .5, tilt=g.normal(0, .14), pinch=.88 if edge else 0, bone=FALL)
    close_part(L, s, 1.2, 4.6, ln=.040, wide=.0062, out=3.2, deep=1.5)


def mohawk(L, s):
    """Shaved sides and a stiff, uneven crest."""
    L.both = True
    g = np.random.default_rng(9)
    inside = lambda c: hair_edge(c[:, 0], c[:, 1], c[:, 2], s)
    mid = lambda c: abs(c[0]) < 1.9 and (c[2] > 3.5 or c[1] > 0) and c[2] > -3.0
    hair_crop(L, s, ln=.0045, gap=.0046, wide=.0048, curl=.25, stand=.55, deep=.40)
    for p, n, c in [q for k in (1, 2) for q in L.roots(inside, .0058, 50 + k) if mid(q[2])]:
        h = .050 * float(smooth(-10.5, -5.5, c[1]) * .45 + .55) * float(smooth(12.0, 4.0, c[1]) * .5 + .5) * float(smooth(-3.0, 4.0, c[2]) * .65 + .35)
        ln = h * g.uniform(.72, 1.12) * (1 - .16 * abs(c[0]))
        up = unit(n + vec(-.32 * n[0] - .10 * c[0] * .2, .30, .12) + g.normal(0, .10, 3))
        pts = [p + up * ln * t + vec(0, .010, -.002) * t * t for t in np.linspace(-.02, 1, 6)]
        L.card(pts, [unit(n * .75 + vec((1 if c[0] + g.normal(0, .6) > 0 else -1) * .8, g.normal(0, .4), .1))] * 6, .0135, .0060, int(g.choice((1, 2, 3, 4, 5))), soft=.80, flip=g.random() < .5, tilt=g.normal(0, .5))


def shaggy(L, s):
    under(L, s, .95)
    hair_short(L, s, top=.086, side=.044, part=-1.0, sweep=.8, volume=.017, mess=.40, fringe=.70, curl=.60, lift=.6, seed=8, back=.060, only=lambda c: not SIDES(c))


STYLES = {                                                                   # name: (recipe, colour, share of grey)
    "hair_01_buzz": (buzz, (.030, .021, .015), 0),
    "hair_02_short_messy": (short_messy, (.070, .040, .022), 0),
    "hair_03_side_part": (side_part, (.0150, .0115, .0100), 0),
    "hair_04_swept_back": (swept_back, (.230, .140, .066), 0),
    "hair_05_tight_curls": (tight_curls, (.0105, .0085, .0075), 0),
    "hair_06_afro": (afro, (.0160, .0110, .0085), 0),
    "hair_07_top_knot": (top_knot, (.0190, .0125, .0095), 0),
    "hair_08_low_bun": (low_bun, (.150, .142, .138), .75),
    "hair_09_ponytail": (ponytail, (.110, .046, .019), 0),
    "hair_10_long_braid": (long_braid, (.300, .195, .095), 0),
    "hair_11_cornrows": (cornrows, (.0110, .0090, .0085), 0),
    "hair_12_dreads": (dreads, (.0230, .0145, .0100), 0),
    "hair_13_shoulder_long": (shoulder_long, (.0145, .0110, .0105), 0),
    "hair_14_mohawk": (mohawk, (.150, .026, .018), 0),
    "hair_15_shaggy": (shaggy, (.085, .050, .027), 0),
}


def build_kit_hair():
    new_scene("Kit hair")
    CANVASES.reset()
    only = os.environ.get("KIT_ONLY", "").split(",")
    P, fit = kit_person()
    head = skin_parts(P, DUMMY, region_masks(HUMAN_MASKS), lambda z, t, c: np.zeros(len(c), bool))[0]
    bust_cut(head)
    E = Mesh()
    eyeballs(E, P)
    show = [head, *E.build("Eyes", {"eye": eye_material(((.05, .05, .05), (.20, .20, .20)))}).values()]
    pack = {}
    for name, (style, colour, grey) in STYLES.items():
        if only != [""] and not any(o in name for o in only):
            continue
        s, hc = {**SKIN, **DUMMY, "hair": colour}, np.array(colour, float)
        L = Locks(head)
        style(L, s)
        sheet = strand_sheet(hc * .45, hc * 1.25, hc * 2.0 + .01, brow=hc * 1.35, grey=grey, size=1024 if QUICK else 2048)
        ob = L.build(name, hair_material(name, strand_images("shown_" + name, sheet, None)))
        log("%s: %d faces" % (name, len(ob.data.polygons)))
        pack[name] = dict(sets={}, detail=[], parts=[ob], ready={name: (ob, lambda out, n=name, t=sheet, b=L.both: hair_material(n, strand_images(n, t, out), b))})
    k = 0
    for name, r in pack.items():
        r["rig"] = kit_rig(name, P, fit, r["parts"] + (show if k == 0 else []))
        k += 1
    in_a_row(pack)
    for r in pack.values():                                              # the plain head behind each style is only for looking at
        for o in show:
            c = o.copy()
            bpy.context.scene.collection.objects.link(c)
            c.location = r["parts"][0].location
            c.hide_select = True
    for o in show:
        o.hide_render = True
        o.hide_set(True)
    return dict(pack=pack, parts=[o for r in pack.values() for o in r["parts"]], sets={})


if __name__ == "__main__":
    finish(build_kit_hair(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
