# ============================================================================
#  EXECUTOR-1  (id: executor_1)   alien champion, 3.8 m, A-pose, boss
#  The shipmind's headsman. Black ceremonial plate over the same cable flesh as
#  every Cyber, a crown of blades behind the helm, a gun that is also an axe,
#  and a shield that is also a sword.
# ============================================================================
ID = "executor_1"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = 1.895                                  # modelling size -> real size
CH, AB, LO, HD, NK, PE = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-spine.006", "DEF-spine.005", "DEF-spine"
UB, FB, HB = "DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"
TH, SHN, FT, TO = "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
CAN = "DEF-cannon"                            # the gun turns on its own bone
EXTRA_BONES.update({CAN: CH})
BLACK, GUN, DARK, BLOOD, GOLD, SWORD = "enamel", "gun", "dark", "third", "bronze", "sword"

set_arm(vec(.262, .008, 1.500), vec(.452, .040, 1.236), vec(.600, -.022, 1.004), vec(.46, -.10, -.88), 1.42)
ridge = lambda hgt, w=.5: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1) / w))
X_, Z_ = vec(1, 0, 0), vec(0, 0, 1)
FW = vec(0, -1, 0)


def stance(z):
    """How far each leg stands outside a normal stance."""
    return .034 + .036 * float(smooth(.95, .10, z))


FX = .127 + stance(0.0)
GC = vec(.300, .030, 1.800)                   # the gun's pivot
HC, HU = vec(0, .150, 1.585), unit(vec(0, .16, 1))      # middle and up of the blade crown
GUARD = [(0, 14.5), (.08, 18.5), (.30, 20.5), (.62, 15.0), (.86, 7.0), (1, 1.6)]       # half width of the shield, in degrees


def surfaces():
    s = body_surfaces(1.16, stance)
    row = lambda rows: Limb([(z, (0, y, z), a, b, c, n) for z, y, a, b, c, n in rows])
    s["torso"] = row([(.870, .010, .130, .096, .110, 2.3), (.94, .008, .158, .116, .128, 2.4), (1.02, .002, .150, .112, .116, 2.3), (1.10, .000, .142, .112, .110, 2.3), (1.20, -.004, .176, .136, .128, 2.4),
                      (1.32, -.008, .226, .176, .160, 2.6), (1.42, -.004, .242, .172, .168, 2.6), (1.50, .004, .196, .128, .148, 2.4), (1.55, .008, .110, .092, .104, 2.1), (1.61, .000, .074, .074, .080, 2.0), (1.68, -.006, .068, .068, .072, 2.0)])
    s["chest"] = row([(1.160, .000, .184, .150, .142, 2.4), (1.24, -.008, .226, .188, .166, 2.5), (1.33, -.014, .264, .212, .188, 2.7), (1.42, -.012, .282, .204, .196, 2.8), (1.49, -.002, .270, .172, .188, 2.7),
                      (1.545, .008, .214, .130, .160, 2.4), (1.585, .012, .150, .104, .134, 2.2)])
    s["belly"] = row([(.985, .002, .190, .148, .152, 2.5), (1.05, .000, .172, .140, .138, 2.4), (1.12, -.002, .166, .140, .132, 2.4), (1.20, -.006, .194, .162, .146, 2.5), (1.27, -.010, .226, .186, .162, 2.5)])
    s["hips"] = row([(.830, .006, .070, .088, .100, 2.3), (.880, .006, .140, .122, .132, 2.4), (.945, .004, .190, .148, .158, 2.6), (1.005, .002, .194, .154, .158, 2.6), (1.050, .000, .176, .144, .146, 2.5)])
    s["collar"] = row([(1.500, .006, .206, .150, .168, 2.3), (1.555, .010, .156, .130, .146, 2.2), (1.620, .010, .140, .132, .146, 2.1), (1.700, .016, .158, .148, .170, 2.1)])
    leg = lambda rows: Limb([(z, (x + stance(z), y, z), a, b, c, n) for z, x, y, a, b, c, n in rows])
    s["thigh"] = leg([(.530, .113, -.002, .076, .084, .080, 2.4), (.62, .111, -.004, .090, .100, .094, 2.5), (.74, .107, -.006, .106, .118, .110, 2.6), (.85, .101, -.003, .110, .122, .118, 2.6), (.95, .092, .002, .102, .110, .114, 2.4)])
    s["greave"] = leg([(.095, .126, .012, .052, .060, .064, 2.2), (.18, .125, .012, .058, .068, .074, 2.4), (.28, .123, .006, .080, .086, .108, 2.7), (.37, .121, .004, .097, .096, .120, 2.8), (.45, .119, .003, .098, .098, .104, 2.8), (.52, .117, .000, .088, .092, .082, 2.6)])
    arm = lambda rows: Limb([(t, arm_c(t), a, b, c, n) for t, a, b, c, n in rows])
    s["upper"] = arm([(.010, .084, .088, .086, 2.3), (.09, .088, .092, .090, 2.4), (.19, .080, .084, .082, 2.4), (L_UP - .02, .068, .072, .070, 2.3)])
    s["gaunt"] = arm([(L_UP + .010, .070, .074, .070, 2.3), (L_UP + .070, .090, .094, .088, 2.4), (L_UP + .140, .090, .092, .086, 2.4), (L_UP + .215, .074, .076, .070, 2.4), (L_ARM + .004, .062, .064, .058, 2.3)])
    s["foot"] = Limb([(t, (FX, -t, z), a, b, c, n) for t, z, a, b, c, n in ((-.110, .058, .036, .046, .032, 2.4), (-.060, .066, .058, .080, .040, 2.5), (.010, .066, .063, .078, .042, 2.5), (.080, .056, .068, .056, .036, 2.5),
                                                                             (.145, .046, .068, .038, .030, 2.4), (.200, .040, .048, .027, .026, 2.2), (.238, .036, .020, .015, .018, 2.0))], front=(0, 0, 1))
    s["ank"] = leg([(.050, .127, .026, .050, .062, .062, 2.2), (.10, .126, .014, .054, .062, .066, 2.2), (.16, .125, .012, .056, .062, .068, 2.2), (.21, .124, .012, .062, .068, .076, 2.2)])
    s["head"] = row([(1.590, -.034, .052, .066, .062, 2.0), (1.625, -.036, .072, .096, .080, 2.0), (1.680, -.034, .087, .112, .098, 2.1), (1.735, -.028, .092, .112, .108, 2.1), (1.785, -.018, .087, .100, .108, 2.1), (1.825, -.004, .068, .076, .090, 2.0),
                     (1.850, .008, .038, .042, .052, 2.0), (1.858, .012, .008, .008, .010, 2.0)])
    s["dome"] = Ray(s["head"], (0, -.018, 1.735))
    s["pad"] = Ball(SH + vec(.052, -.002, .016), (.172, .172, .150), n=2.7)
    q, D, F, R = s["gaunt"].frame(L_UP + .14)
    s["fore"] = (D, F, R)
    s["shield"] = Limb([(t, tuple(EL + D * t + R * (.158 - .460)), .460, .460, .460, 2.0) for t in (-.20, .10, .32, .56, .80)])
    s["gun"] = Limb([(t, tuple(GC + FW * t), a, b, b, 4.6) for t, a, b in ((-.250, .036, .046), (-.215, .052, .072), (-.02, .056, .080), (.085, .052, .076), (.115, .040, .062))], front=(0, 0, 1))
    for nm, z in (("rail_t", .050), ("rail_b", -.050)):
        s[nm] = Limb([(t, tuple(GC + FW * t + Z_ * z), a, b, b, 5.0) for t, a, b in ((.080, .036, .026), (.30, .036, .026), (.44, .032, .023), (.475, .024, .017))], front=(0, 0, 1 if z > 0 else -1))
        s[nm].fixed = True
    return s


# ---------------------------------------------------------------- artwork ---
def flourish(d, x, y, s, rot=0.0, flip=1, name="accent", w=.0011):
    """Engraved thorn scroll, gold leaf left in the cuts."""
    c, k = math.cos(rad(rot)), math.sin(rad(rot))
    clear = .0085 - d.rim

    def put(pts, w):
        q = d.path([(x + s * (a * c - flip * b * k), y + s * (a * k + flip * b * c)) for a, b in pts])
        sd = np.maximum(q - w, clear)
        d.sink(sd, .0010, .0008)
        d.paint(name, sd + .0002, .95, .0006)
    stem = [(.62 * t, .11 * math.sin(math.pi * t * .9)) for t in np.linspace(0, 1, 12)]
    o = (.60, .215)
    for i in range(1, 25):
        t = i / 24
        a, r = rad(-86 + 540 * t), .185 * (1 - t) ** .8 + .016
        stem.append((o[0] + r * math.cos(a), o[1] + r * math.sin(a)))
    put(stem, w * 1.15)
    for t, L, a in ((.16, .20, -42), (.42, .24, -46), (.72, .22, -40), (.30, .17, 60)):          # thorns
        px, py = .62 * t, .11 * math.sin(math.pi * t * .9)
        e = (math.cos(rad(a)), math.sin(rad(a)))
        put([(px + e[0] * L * q + .10 * L * q * q, py + e[1] * L * q * (1 - .25 * q)) for q in (0, .35, .7, 1)], w * .8)


def sigil(d, cx, cy, s, name="accent", v=1.0, deep=.0012):
    """The headsman's mark: a sword point down through a broken ring."""
    x, y = np.abs(d.x - cx) / s, (d.y - cy) / s
    blade_ = np.maximum(np.maximum(x - .105 * np.clip((y + 1.42) / .55, 0, 1), y - .52), -1.42 - y)
    guard = np.maximum(np.abs(y - .56 - .16 * x) - .055, x - .46)
    grip = np.maximum(np.maximum(x - .045, .56 - y), y - .92)
    ring = np.maximum(np.abs(np.hypot(x, y) - .86) - .062, .20 - x)
    thorn = np.maximum(np.abs(y + .10 + (x - .98) * .9) - .060 * np.clip((1.45 - x) / .4, 0, 1), np.maximum(.94 - x, x - 1.42))
    sd = np.minimum.reduce([blade_, guard, grip, np.hypot(x, y - 1.0) - .095, ring, thorn]) * s
    if deep:
        d.sink(sd, deep, .0010)
    return d.paint(name, sd + .0002, v, .0007)


def art_wound(d):
    """Light deep in a cut: white-hot thread, red walls, ribs of shadow crossing it."""
    x, y = d.x / (d.w / 2), d.y / (d.t / 2)
    beat = .72 + .28 * np.sin(d.y * 210 + 1.5 * np.sin(d.y * 47))
    ends = np.clip((1 - np.abs(y)) * 5, 0, 1)
    ribs = 1 - .75 * np.exp(-(((d.y / .0165) % 1.0 - .5) / .13) ** 2)
    d.m["glow"] = np.clip((.90 * np.exp(-(x / .20) ** 2) * beat + .30 * np.exp(-(x / .62) ** 2)) * ribs * ends, 0, 1).astype(np.float32)
    d.m["accent"] = np.clip(np.exp(-(x / .13) ** 2) * beat * ends * ribs, 0, 1).astype(np.float32)
    d.h += (.0016 * np.abs(x) - .0012 * (1 - ribs)).astype(np.float32)


def stamp(d, s, cx, cy, h):
    """Letters struck deep into the plate, silvered at the bottom, worn bright round the lips."""
    adv = h * .86
    x0 = cx - (len(s) - 1) * adv / 2 - h * .33
    q = np.full_like(d.x, 9.0)
    for i, ch in enumerate(s):
        for st in FONT.get(ch, "").split("|"):
            if st:
                q = np.minimum(q, d.path([(x0 + i * adv + int(p[0]) / 6 * h, cy + (int(p[1]) / 6 - .5) * h) for p in st.split()]))
    sd = q - h * .098
    d.raise_(sd - .0018, .0007, .0016)
    d.sink(sd, .0036, .0012)
    d.paint("trim", np.abs(sd) - .0007, .9, .0006)
    d.paint("decal", sd + .0009, .95, .0006)


def art_regal(line=.0098, trim=.0042, step=0.0, scrolls=(), cuts=(), lit=(), songs=(), cracks=(), slots=(), soot=(), bolts=0.0, notches=1.0, wire=True, extra=None, age=.65):
    """Ceremonial plate: honed rim, engraved border with a gold wire laid in it, thorn scrolls, and the nicks of real use."""
    def art(d):
        W, H = d.w / 2, d.t / 2
        if trim:
            d.raise_(d.rim - trim, .0009, .0014)
            d.paint("trim", d.rim - trim + .0002)
        if line and d.r > line + .003:
            d.groove(np.abs(d.rim - line), .0013, .0015)
            if wire and d.r > line + .009:
                q = np.abs(d.rim - line - .0044)
                d.sink(q - .0009, .0007, .0006)
                d.paint("accent", q - .0008, 1.0, .0005)
        if step and d.r > step + .004:
            d.raise_(step - d.rim, .0020, .0032)
        for pts in cuts:
            d.groove(d.path([(x * W, y * H) for x, y in pts]), .0015, .0016)
        for a in scrolls:
            flourish(d, a[0] * W, a[1] * H, *a[2:])
        for s in songs:
            song(d, **s)
        for (cx, cy, w, h, n, rot) in slots:
            d.vents(cx * W, cy * H, w, h, n, rot)
        for pts in lit:
            q = d.path([tuple(q) for q in _smooth_path([(x * W, y * H) for x, y in pts], 18)])
            d.sink(q - .0022, .0020, .0012)
            d.paint("cut", q - .0020, .9)
            d.paint("glow", q - .0011, 1.0, .0006)
        if extra:
            extra(d)
        if bolts:
            d.bolts((line or trim) + .0085, bolts)
        for cx, cy, r in soot:
            d.scorch(cx * W, cy * H, r)
        for c in cracks:
            crack(d, *c)
        g = d.rng.uniform
        for _ in range(int(notches * (d.w + d.t) * 9)):                    # sword cuts along the rim
            i = d.rng.integers(len(d.poly))
            p, a, L = d.poly[i], g(0, 180), g(.006, .022)
            e = np.array([math.cos(rad(a)), math.sin(rad(a))]) * L
            q = d.path([tuple(p - e), tuple(p + e)])
            d.sink(q - .0009, .0016, .0012)
            d.paint("trim", q - .0011, .95, .0008)
        d.dents(int(3 + d.w * d.t * 90), (.002, .010), .0006)
        d.scrapes(min(9, int(d.w * d.t * 130)))
        d.aged(age)
    return art


# --------------------------------------------------------------- hard parts ---
def art_sword(double, etch):
    """Ground steel: bright honed edge with nicks in it, polishing lines, a scroll etched near the hilt."""
    def art(d):
        d.rim = np.full_like(d.x, .012)
        e = d.w / 2 - np.abs(d.x)                                          # from the edge, over the flat, to the back
        b = np.abs(d.x)
        d.paint("trim", e - .0030, 1.0, .0022)
        d.groove(np.abs(e - .0085), .0007, .0004, .45)
        if double:
            d.paint("trim", b - .0030, 1.0, .0022)
            d.groove(np.abs(b - .0085), .0007, .0004, .45)
        g = d.rng.uniform
        for _ in range(int(d.t * 60)):                                      # nicks
            y, k = g(-.5, .5) * d.t, g(.0012, .0034)
            for q in (e, b) if double else (e,):
                if g(0, 1) < .6:
                    d.sink(np.hypot(q * .8, d.y - y) - k, .0012, .0010)
        hatch = np.sin(d.y * 5200 + 9 * np.sin(d.y * 60) + d.x * 300)
        d.h += (.00006 * hatch).astype(np.float32)
        if etch:
            for s in (-1, 1):
                flourish(d, s * d.w * .25, -.46 * d.t, min(etch, d.t * .42), 88, s, "cut", .0008)
        d.scrapes(min(5, int(d.w * d.t * 260)), (.010, .035), (.0003, .0008))
    return art


def blade(M, st, mat, bone, mirror=False, double=True, etch=0.0):
    """Sword steel. st: (point, way the edge faces, flat normal, reach to the edge, reach behind, half thickness)."""
    rings, wear = [], []
    for p, e, n, w, b, t in st:
        p, n = np.asarray(p, float), unit(np.asarray(n, float))
        e = np.asarray(e, float)
        e = unit(e - n * float(np.dot(e, n)))
        tb = .0004 if double else t * .8
        a, c = max(w * .82, w - .0060), max(b * .82, b - .0060)
        za, zc = t * (w - a) / max(w * .50, 1e-6), (tb + (t - tb) * (b - c) / max(b * .50, 1e-6))
        up = [(a, za), (w * .50, t), (w * .15, t * .58), (-b * .15, t * .58), (-b * .50, t), (-c, zc), (-b, tb)]
        rings.append([p + e * x + n * z for x, z in [(w, 0)] + up + [(x, -z) for x, z in up[::-1]]])
        k = .55 if double else .10
        wear += [.60, 0, 0, 0, 0, 0, 0, k, k, 0, 0, 0, 0, 0, 0]
    m, n = 15, len(rings)
    big = max(rings, key=lambda r: sum(np.linalg.norm(r[(q + 1) % m] - r[q]) for q in range(m)))
    fr = np.concatenate([[0], np.cumsum([np.linalg.norm(big[(q + 1) % m] - big[q]) for q in range(m)])])
    per, fr = float(fr[-1]), fr / fr[-1]
    ln = np.concatenate([[0], np.cumsum([np.linalg.norm(rings[i + 1][4] - rings[i][4]) for i in range(n - 1)])])
    L, ln = float(ln[-1]), ln / ln[-1]
    can = CANVASES.flat(per, L, art_sword(double, etch)) if CANVASES.on else None
    V = [p for r in rings for p in r]
    F, uv, px = [], [], []

    def face(q):
        F.append([i * m + j % m for i, j in q])
        uv.append([(per * fr[j], L * ln[i]) for i, j in q])
        px.append([CANVASES.pixel(per * fr[j], L * ln[i], per, L) for i, j in q])
    for i in range(n - 1):
        for j in range(m):
            face([(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)])
    for i in (0, n - 1):
        cap = [[(i, 0), (i, 1), (i, 14)]] + [[(i, k), (i, k + 1), (i, 14 - k), (i, 15 - k)] for k in range(1, 7)]
        for q in cap:
            face(q[::-1] if i == 0 else q)
    if inside_out(V, F):
        F, uv, px = [f[::-1] for f in F], [f[::-1] for f in uv], [f[::-1] for f in px]
    M.add(V, F, uv, mat, bone, wear, mirror, ((can, can), px) if can is not None else None)


def hub(M, p, n, r, h, bone, mat=GUN, mirror=True, lit=False, seg=24):
    """Joint boss: stepped cover, gold ring, pointed cap."""
    lathe(M, [(r, -.004), (r, h * .50), (r * .88, h * .74), (r * .66, h * .74), (r * .62, h * .55), (r * .48, h * .55), (r * .43, h * 1.00), (r * .16, h * 1.30), (r * .02, h * 1.42)], p, n, mat, bone, seg, mirror)
    lathe(M, [(r * .89, h * .73), (r * .84, h * .84), (r * .76, h * .84), (r * .70, h * .73)], p, n, GOLD, bone, seg, mirror, caps=(False, False))
    if lit:
        lathe(M, [(r * .615, h * .58), (r * .55, h * .66), (r * .485, h * .58)], p, n, "light", bone, seg, mirror, wear=False, caps=(False, False))


def muscles(S):
    A, L, T = S["arm"], S["leg"], S["torso"]
    m = []
    add = lambda path, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: m.append((path, r if callable(r) else belly(r, ends, peak), n, tw, lit))
    on_ = lambda s, tus, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: add(along(s, tus, r if callable(r) else belly(r, ends, peak)), r, n, tw, lit, ends, peak)
    for k, u in enumerate((0, 48, 92, 138, 182, 228, 270, 315)):
        on_(A, [(-.030, u), (.14, u + 6), (L_UP - .012, u)], .031, 9, .12 * (-1) ** k, .6 * (k % 3 == 0))
        on_(A, [(L_UP - .070, u), (L_UP + .010, u + 10), (L_UP + .110, u)], .028, 8, .16, .7 * (k % 3 == 1), .55)
    for k, u in enumerate(range(0, 360, 45)):
        on_(L, [(.95, u), (.76, u + 5), (.57, u)], .039, 10, .12 * (-1) ** k, .5 * (k % 3 == 0))
        on_(L, [(.45, u), (.30, u + 5), (.11, u)], .028, 9, .12 * (-1) ** k, .5 * (k % 3 == 1))
    for k, u in enumerate((110, 145, 180, 215, 250)):
        on_(L, [(.610, u), (.505, u), (.395, u)], .029, 9, .14, .6 * (k % 2), .5)
    for k, u in enumerate((9, 27, 46, 66, 88, 110, 132, 152, 171)):
        on_(T, [(1.230, u), (1.09, u + (5 if k % 2 else -4)), (.940, u)], .032, 9, .08 * (-1) ** k, .8 * (k % 2 == 0), .7, .6)
    for k, u in enumerate((14, 44, 76, 108, 140, 168)):
        on_(T, [(1.670, u), (1.600, u + 6), (1.500, u)], .026, 8, .2, .7 * (k % 2), .8)
    add([vec(.080, .080, .985), vec(.140, .085, .925), vec(.185, .036, .850)], .042, 11, .1)
    add([vec(.120, .030, 1.020), vec(.180, .012, .950), vec(.200, -.004, .880)], .038, 10, .1)
    add([vec(.080, -.066, .990), vec(.134, -.074, .925), vec(.166, -.062, .845)], .038, 10, .1)
    for a, b in ((-.055, 1.500), (.010, 1.520), (.070, 1.505)):          # chest to shoulder
        add([vec(.130, a, b - .010), vec(.215, a * .9, b), vec(.300, a * .7 + .004, b - .045)], .036, 9, .15, .5)
    return m


# -------------------------------------------------------------------- helm ---
def head(M, S):
    H, D = S["head"], S["dome"]
    M.density = .60
    grid_tube(M, loft(H, 1.594, 1.856, 16, 28, -.010), DARK, HD)
    M.density = 1.45

    def gaze(d):
        """One long wound of light across the face, hottest toward the nose."""
        x, v = d.x / (d.w / 2) * d.side, d.y / (d.t / 2)
        g = np.exp(-(v / .66) ** 4) * (.34 + .58 * np.exp(-((x + .62) / .55) ** 2))
        d._mask("glow", g * np.clip(d.rim / .0020, 0, 1))
        d._mask("accent", .8 * np.exp(-(v / .26) ** 2 - ((x + .60) / .42) ** 2))
    vz = [(0, 1.7060), (.30, 1.7300), (.70, 1.7480), (1, 1.7600)]
    plate(M, H, (1.710, 1.770), (2.5, 78), -.0050, .003, "eye", HD, bev=.0008, step=.012, lip=.002, mirror=True, sided=True, T0=[(b, z - .002) for b, z in vz], T1=[(b, z + .0165 + .006 * math.sin(math.pi * b)) for b, z in vz], art=gaze)
    # face: a sharp prow, three slanted breaths a side with embers behind them

    def breaths(d):
        W, T = d.w / 2, d.t / 2
        for s in (-1, 1):
            for k in range(4):
                b = d.box(s * (.30 + .145 * k) * W, (-.10 + .13 * k) * T, .0062, .040 - .0042 * k, s * -24, .002)
                d.raise_(b - .0022, .0008, .0016)
                d.sink(b, .0036, .0012)
                d.paint("cut", b, .95)
                d.paint("glow", b + .0016, .50, .0016)
            flourish(d, s * .20 * W, -.62 * T, .034, 28 if s > 0 else 152, s)
    plate(M, H, (1.570, 1.740), (-70, 70), .0040, .0135, BLACK, HD, bev=.0042, step=.013, lip=.008, eb=(.5,), T0=[(0, 1.664), (.22, 1.626), (.40, 1.592), (.5, 1.574), (.60, 1.592), (.78, 1.626), (1, 1.664)], T1=[(0, 1.752), (.16, 1.739), (.34, 1.721), (.5, 1.698), (.66, 1.721), (.84, 1.739), (1, 1.752)],
          h=lambda a, b: .040 * max(0, 1 - abs(2 * b - 1) / .80) ** 1.15 * (.55 + .45 * math.sin(math.pi * min(1, .15 + .8 * a))), art=art_regal(.0074, .0034, extra=breaths, cracks=[((-.62, .30), -70, .060, .0014, 5)], notches=.8))
    # chin guard hangs from the prow
    plate(M, H, (1.590, 1.640), (-52, 52), .0190, .010, GUN, HD, bev=.0034, step=.014, lip=.006, eb=(.5,), T0=[(0, 1.632), (.3, 1.592), (.5, 1.556), (.7, 1.592), (1, 1.632)], T1=[(0, 1.652), (.3, 1.622), (.5, 1.596), (.7, 1.622), (1, 1.652)], h=ridge(.026, .8), art=art_regal(0, .0030, wire=False))
    # brow: beaked, thrown forward over the light
    plate(M, H, (1.735, 1.815), (-92, 92), .0055, .0165, BLACK, HD, bev=.0046, step=.0135, lip=.009, eb=(.5,), T0=[(0, 1.786), (.14, 1.780), (.32, 1.758), (.44, 1.736), (.5, 1.716), (.56, 1.736), (.68, 1.758), (.86, 1.780), (1, 1.786)], T1=[(0, 1.812), (.25, 1.822), (.5, 1.836), (.75, 1.822), (1, 1.812)],
          h=lambda a, b: .015 * (1 - a) ** 1.4 * float(smooth(.04, .20, b) * smooth(.96, .80, b)) + .024 * max(0, 1 - abs(2 * b - 1) / .34) * (1 - .35 * a),
          art=art_regal(.0076, .0036, scrolls=[(.24, .02, .046, 4, 1), (-.24, .02, .046, 176, -1)], cracks=[((.70, .2), 172, .050, .0013, 5)]))
    # skull shells and the central comb
    plate(M, D, (52, 158), (9, 72), .0020, .0125, BLACK, HD, bev=.0040, step=.018, lip=.008, mirror=True, sided=True, U0=[(0, 9), (1, 9)], U1=[(0, 44), (.25, 66), (.8, 70), (1, 52)],
          art=lambda d: art_regal(.0076, .0036, scrolls=[(-.10, -.55, .050, 78, 1)], songs=[dict(pts=[(-.5, .8), (0, .35), (.7, .30)], lines=4, gap=.0050, notes=5, lit=2)] if d.side > 0 else ())(d))
    plate(M, H, (1.612, 1.790), (74, 126), .0050, .0135, GUN, HD, bev=.0042, step=.020, lip=.008, mirror=True, sided=True, T0=[(0, 1.662), (.4, 1.622), (1, 1.640)], T1=[(0, 1.756), (.3, 1.776), (1, 1.786)], art=art_regal(.0074, .0036, slots=[(.18, -.18, .030, .040, 4, 0)], lit=[[(-.55, .62), (0, .48), (.6, .58)]]))
    plate(M, H, (1.600, 1.780), (120, 240), .0020, .0125, BLACK, HD, bev=.0040, step=.022, lip=.008, eb=(.5,), T0=[(0, 1.640), (.5, 1.596), (1, 1.640)], h=ridge(.010, .5), art=art_regal(.0076, .0036, cuts=[[(-.4, 1), (-.25, -1)], [(.4, 1), (.25, -1)]]))
    comb = []
    for k in range(9):
        f = k / 8
        t = 26 + 132 * f
        p, n = D.P(t, 0), D.N(t, 0)
        e = unit(n + vec(0, .55, .10) * (.3 + f))
        comb.append((p + n * .006, e, X_, .030 + .046 * math.sin(math.pi * min(1, .12 + f * .80)) ** 1.2, .010, .0060 * (1 - .4 * f)))
    blade(M, comb, SWORD, HD, double=False)
    for k in range(5):                                                     # gold claws hold the comb
        p, n = D.P(48 + 24 * k, 0), D.N(48 + 24 * k, 0)
        t = unit(np.cross(n, X_))
        box(M, (p + n * .014, X_, t, n), (.022, .014, .022), GOLD, HD, .0030, 2, taper=(.7, .8))
    # winged temples
    p = H.P(1.738, 92) + H.N(1.738, 92) * .016
    hub(M, p, H.N(1.738, 92), .026, .012, HD, GUN, True, True, 20)
    st = []
    for f, w in ((0, .012), (.10, .021), (.35, .025), (.70, .017), (1, .0012)):
        q = p + vec(.012 + .040 * f, .010 + .150 * f, .012 + .165 * f - .030 * f * f)
        st.append((q, vec(0, -.72, .69), vec(1, -.15, -.15), w, w * .8, .0046 * (1 - .8 * f)))
    blade(M, st, SWORD, HD, True)
    M.density = 1.0


def crown(M, S):
    """Seven headsman's swords fanned behind the helm, on an iron arc bolted to the backplate."""
    fwd = unit(np.cross(X_, HU))                                           # faces front
    fwd = fwd if fwd[1] < 0 else -fwd
    at = lambda a, r: HC + (X_ * math.sin(rad(a)) + HU * math.cos(rad(a))) * r
    arc = np.linspace(-66, 66, 27)
    prof = [(-.013, -.012), (.013, -.012), (.017, .000), (.013, .012), (-.013, .012), (-.017, .000)]
    M.density = 1.1
    grid_tube(M, [[at(a, .150 + r) + fwd * z for r, z in prof] for a in arc], GUN, CH, wear=[.5] * len(arc))
    grid_tube(M, [[at(a, .150 + r) + fwd * z for r, z in ((-.0040, .0110), (.0040, .0110), (.0040, .0150), (-.0040, .0150))] for a in arc], GOLD, CH)
    for k, a in enumerate((-54, -36, -18, 0, 18, 36, 54)):
        d = unit(at(a, 1) - at(a, 0))
        e = np.cross(fwd, d)
        L = .272 - .0021 * abs(a)
        w = .0265 - .00010 * abs(a)
        o = at(a, .150)
        blade(M, [(o + d * .010, e, fwd, w * .55, w * .55, .0066), (o + d * .040, e, fwd, w * .62, w * .62, .0066), (o + d * .054, e, fwd, w, w, .0062), (o + d * (L * .45), e, fwd, w * .86, w * .86, .0056), (o + d * (L * .80), e, fwd, w * .92, w * .92, .0046), (o + d * L, e, fwd, .0010, .0010, .0008)], SWORD, CH)
        box(M, (o + d * .040, e, d, fwd), (.066, .014, .024), GOLD, CH, .0036, 2, taper=(.6, 1))
        lathe(M, [(.020, -.016), (.023, -.012), (.023, .012), (.019, .017), (.010, .018), (.008, .024), (.001, .025)], o, fwd, (GUN, DARK)[k % 2], CH, 16)
        tube(M, [o + d * (L * f) + fwd * .0042 for f in (.26, .48, .70)], lambda f: .0026 * (1 - .4 * f), "light", CH, 6, 8)
    for s in (-1, 1):                                                      # brackets
        tube(M, [vec(s * .110, .150, 1.440), vec(s * .128, .196, 1.540), at(s * 44, .150)], .0150, DARK, CH, 10, 9)
        tube(M, [vec(s * .040, .170, 1.460), vec(s * .036, .206, 1.600), at(s * 13, .150)], .0120, DARK, CH, 10, 9)
        box(M, (vec(s * .112, .176, 1.440), X_, Z_, Y_), (.056, .070, .034), GUN, CH, .0060, 2)


# ------------------------------------------------------------------- torso ---
def torso_armour(M, S):
    C, B, K = S["chest"], S["belly"], S["collar"]
    M.density = .5
    grid_tube(M, loft(C, 1.175, 1.575, 16, 40, -.010), DARK, CH)
    M.density = 1.0
    # breastplate: two halves meeting at a keel, a wound of light down the join
    plate(M, C, (1.200, 1.480), (2.6, 82), .0060, .024, BLACK, CH, bev=.0068, step=.030, lip=.014, mirror=True, sided=True, T0=[(0, 1.176), (.22, 1.206), (.62, 1.232), (1, 1.292)], T1=[(0, 1.478), (1, 1.462)], U1=[(0, 64), (.35, 82), (1, 82)],
          h=lambda a, b: .030 * (1 - b) ** 2.4 * (.5 + .5 * a) + .012 * math.sin(math.pi * min(1, a * 1.05)) * math.sin(math.pi * b) ** .8,
          art=lambda d: art_regal(.0130, .0058, step=.030, scrolls=[(-.62, -.46, .105, 62, -1), (-.06, -.44, .080, 16, 1)], cracks=[((.78, .10), 196, .150, .0026, 8)] if d.side > 0 else [((-.80, .38), -30, .080, .0020, 5)], soot=[(.35, .30, .070)] if d.side < 0 else ())(d))
    plate(M, C, (1.180, 1.450), (-3.4, 3.4), .0200, .0030, "eye", CH, bev=.0008, step=.024, lip=.002, art=art_wound)
    # three long feathers of steel fan out over each breast
    for k, (u0, u1, zp, z0, m) in enumerate(((12, 38, 1.236, 1.330, GUN), (30, 60, 1.262, 1.352, BLACK), (52, 82, 1.306, 1.384, GUN))):
        plate(M, C, (zp, 1.478), (u0, u1), .0340 + .0050 * k, .0150, m, CH, bev=.0050, step=.026, lip=.012, mirror=True, sided=True, eb=(.42,), T0=[(0, z0), (.42, zp), (1, z0 + .012)], T1=1.478, h=lambda a, b: .024 * max(0, 1 - abs(b - .42) / (.42 if b < .42 else .58)) * (1 - .45 * a) + .010 * (1 - a) ** 2,
              art=lambda d, k=k: art_regal(.0088, .0044, scrolls=[(-.10, -.30, .082, 78, 1)] if k != 1 else (), songs=[dict(pts=[(-.05, -.62), (-.10, .1), (.05, .8)], lines=4, gap=.0056, notes=6, lit=3)] if k == 1 else (),
                                           cracks=[((.2, .5), -100, .110, .0022, 7)] if k == 1 and d.side < 0 else [((-.3, .8), -80, .080, .0018, 5)] if k == 0 and d.side > 0 else ())(d))
    seam(M, C, [(1.336, 13), (1.240, 23), (1.330, 36), (1.268, 43), (1.366, 58), (1.312, 65), (1.390, 80)], .0300, .0052, "light", CH, True, 34, 6)

    def name(d):
        stamp(d, "EXECUTOR-1", 0, .0045, .0385)
    # the name, struck into a slab across the collarbones
    plate(M, C, (1.440, 1.526), (-68, 68), .0530, .0200, BLACK, CH, bev=.0056, step=.030, lip=.012, eb=(.5,), T0=[(0, 1.492), (.12, 1.452), (.42, 1.446), (.5, 1.424), (.58, 1.446), (.88, 1.452), (1, 1.492)], T1=[(0, 1.544), (.12, 1.531), (.5, 1.527), (.88, 1.531), (1, 1.544)], h=lambda a, b: .006 * (1 - a) * max(0, 1 - abs(2 * b - 1) / .2), art=art_regal(.0074, .0036, extra=name, wire=False, notches=1.0))
    plate(M, C, (1.516, 1.580), (-88, 88), .0200, .0200, GUN, CH, bev=.0056, step=.030, lip=.012, T0=[(0, 1.500), (.2, 1.522), (.8, 1.522), (1, 1.500)], T1=[(0, 1.562), (.5, 1.580), (1, 1.562)], art=art_regal(.0092, .0044, scrolls=[(.30, -.10, .050, 6, 1), (-.30, -.10, .050, 174, -1)]))
    # gorget: stepped, rising to points beside the jaw
    plate(M, K, (1.530, 1.640), (-128, 128), .0060, .0160, BLACK, CH, bev=.0052, step=.028, lip=.010, back=True, eb=(.5,), T0=[(0, 1.546), (.5, 1.526), (1, 1.546)], T1=[(0, 1.690), (.17, 1.700), (.30, 1.650), (.42, 1.598), (.5, 1.584), (.58, 1.598), (.70, 1.650), (.83, 1.700), (1, 1.690)], h=ridge(.018, .22), art=art_regal(.0092, .0046, scrolls=[(.42, -.30, .070, 40, 1), (-.42, -.30, .070, 140, -1)]))
    plate(M, K, (1.530, 1.720), (112, 248), .0120, .0150, GUN, CH, bev=.0050, step=.030, lip=.010, back=True, eb=(.5,), T1=[(0, 1.690), (.3, 1.716), (.5, 1.744), (.7, 1.716), (1, 1.690)], h=ridge(.012, .5), art=art_regal(.0092, .0046, lit=[[(-.5, .1), (0, .42), (.5, .1)]]))
    # flanks: three swept ribs
    for k in range(4):
        t = 1.196 + .064 * k
        plate(M, C, (t, t + .082), (78, 132), .0040 + .0020 * k, .0140, (GUN, BLACK)[k % 2], CH, mirror=True, bev=.0044, step=.030, lip=.010, T0=[(0, t + .030), (.6, t), (1, t - .012)], T1=[(0, t + .098), (1, t + .062)], h=lambda a, b: .012 * (1 - a), art=art_regal(.0070, .0036))
        seam(M, C, [(t + .012, 84), (t - .008, 108), (t - .026, 130)], .0100, .0042, "light", CH, True, 10, 6)
    # belly: five lames, each cut to a point
    for k in range(5):
        z, w = 1.006 + k * .046, 62 + 2 * k
        plate(M, B, (z, z + .068), (-w, w), .0040 + .0032 * k, .0125, (GUN, BLACK)[k % 2], LO if k < 3 else AB, bev=.0042, step=.030, lip=.010, eb=(.5,), T0=[(0, z + .026), (.34, z + .010), (.5, z - .020), (.66, z + .010), (1, z + .026)], T1=[(0, z + .078), (.5, z + .052), (1, z + .078)], h=lambda a, b: .013 * max(0, 1 - abs(2 * b - 1) / .5) + .006 * (1 - a), art=art_regal(.0076, .0036))
        if k:
            seam(M, B, [(z + .022, -w * .9), (z + .006, -w * .32), (z - .026, 0), (z + .006, w * .32), (z + .022, w * .9)], .0070 + .0032 * k, .0034, "light", LO if k < 3 else AB, False, 24, 5)
        plate(M, B, (z - .004, z + .060), (150, 210), .0050, .0200, (DARK, GUN)[k % 2], LO if k < 3 else AB, bev=.0050, step=.032, lip=.010, eb=(.5,), h=ridge(.022, .8), art=art_regal(0, .0036))
    # backplate: two shells, a column of points, vents breathing red
    plate(M, C, (1.200, 1.560), (98, 174), .0050, .0210, BLACK, CH, bev=.0062, step=.036, lip=.014, mirror=True, sided=True, T0=[(0, 1.270), (.6, 1.214), (1, 1.190)], T1=[(0, 1.500), (.5, 1.550), (1, 1.566)], h=lambda a, b: .014 * math.sin(math.pi * a) * math.sin(math.pi * b),
          art=lambda d: art_regal(.0124, .0056, step=.030, scrolls=[(.46, -.66, .080, 100, 1)], slots=[(-.22, -.62, .070, .050, 4, 0)], cracks=[((.5, .7), -120, .130, .0024, 7)] if d.side < 0 else (), soot=[(-.2, -.5, .080)] if d.side > 0 else ())(d))
    # the same feathers again, folded down the back
    for k, (u0, u1, zp, z0, m) in enumerate(((144, 170, 1.300, 1.392, GUN), (124, 152, 1.334, 1.420, BLACK), (102, 134, 1.376, 1.452, GUN))):
        plate(M, C, (zp, 1.556), (u0, u1), .0270 + .0050 * k, .0150, m, CH, bev=.0050, step=.030, lip=.012, mirror=True, sided=True, eb=(.58,), T0=[(0, z0), (.58, zp), (1, z0)], T1=[(0, 1.540), (1, 1.560)], h=lambda a, b: .022 * max(0, 1 - abs(b - .58) / (.58 if b < .58 else .42)) * (1 - .45 * a) + .010 * (1 - a) ** 2,
              art=lambda d, k=k: art_regal(.0088, .0044, scrolls=[(.10, -.30, .080, 100, -1)] if k != 1 else (), songs=[dict(pts=[(.05, -.62), (.10, .1), (-.05, .8)], lines=4, gap=.0056, notes=6, lit=3)] if k == 1 else ())(d))
    seam(M, C, [(1.398, 170), (1.304, 159), (1.392, 146), (1.340, 140), (1.434, 128), (1.382, 120), (1.458, 104)], .0230, .0050, "light", CH, True, 34, 6)
    for k in range(6):
        z = 1.212 + .058 * k
        plate(M, C, (z - .004, z + .060), (170, 190), .0230, .0200, (GUN, BLACK)[k % 2], CH, bev=.0050, step=.026, lip=.010, eb=(.5,), T0=[(0, z + .010), (.5, z - .014), (1, z + .010)], h=lambda a, b: .024 * max(0, 1 - abs(2 * b - 1)) * (1 - .3 * a), art=art_regal(0, .0036))
        seam(M, C, [(z - .004, 171), (z - .020, 180), (z - .004, 189)], .0260, .0044, "light", CH, False, 9, 6)


# --------------------------------------------------------------- shoulders ---
def pauldrons(M, S):
    P = S["pad"]
    kw = dict(back=True, mirror=True, sided=True)
    for k, (t0, t1, w, off, m) in enumerate(((-62, -20, 54, .000, GUN), (-40, 6, 62, .0080, BLACK), (-16, 34, 68, .0165, GUN), (14, 118, 70, .0250, BLACK))):
        plate(M, P, (t0, t1), (-w, w), off, .0165, m, UB, bev=.0056, step=.032, lip=.014, eb=(.5,), T0=[(0, t0 + 20), (.26, t0 + 7), (.5, t0 - 9), (.74, t0 + 7), (1, t0 + 20)], T1=[(0, t1 - (16 if k == 3 else 0)), (.3, t1), (.7, t1), (1, t1 - (16 if k == 3 else 0))],
              h=lambda a, b, k=k: (.024 if k == 3 else .020) * (1 - a) ** 2 + .016 * max(0, 1 - abs(2 * b - 1) / .34) * (1 - .5 * a),
              art=lambda d, k=k: art_regal(.0108, .0052, step=.026 if k == 3 else 0, scrolls=[(.16, -.52, .100, 34, 1), (-.16, -.52, .100, 146, -1)] if k == 3 else [(.24, -.10, .052, 12, 1), (-.24, -.10, .052, 168, -1)] if k == 1 else (),
                                           songs=[dict(pts=[(-.80, .16), (-.3, .34), (.3, .34), (.80, .16)], lines=5, gap=.0072, notes=9, lit=4)] if k == 3 and d.side > 0 else (),
                                           cracks=[((.75, .2), 200, .150, .0026, 8)] if k == 3 and d.side < 0 else [((-.8, .1), 10, .080, .0018, 5)] if k == 2 and d.side > 0 else (), soot=[(-.4, .1, .080)] if k == 3 and d.side < 0 else ())(d), **kw)
        if k < 3:
            e = t1 - 8
            seam(M, P, [(e - 6, -w * .92), (e - 16, -w * .4), (e - 26, 0), (e - 16, w * .4), (e - 6, w * .92)], off + .0120, .0044, "light", UB, True, 20, 6)
    # left shoulder: a fan of headsman's swords, answering the crown
    for t, L in ((108, .150), (84, .215), (60, .235), (36, .170)):
        p, n = P.P(t, -30) + P.N(t, -30) * .030, P.N(t, -30)
        d = unit(vec(math.cos(rad(t * .92 - 4)), .26, math.sin(rad(t * .92 - 4))))
        e = unit(np.cross(d, Y_))
        z = unit(np.cross(d, e))
        w = .032
        blade(M, [(p, e, z, w * .6, w * .6, .0062), (p + d * .036, e, z, w * .6, w * .6, .0062), (p + d * .046, e, z, w, w, .0060), (p + d * L * .55, e, z, w * .84, w * .84, .0054), (p + d * L * .82, e, z, w * .88, w * .88, .0044), (p + d * L, e, z, .001, .001, .0008)], SWORD, UB)
        box(M, (p + d * .034, e, d, z), (.062, .013, .022), GOLD, UB, .0034, 2, taper=(.6, 1))
        lathe(M, [(.024, -.010), (.026, .004), (.020, .012), (.016, .013)], p, d, GUN, UB, 16)
    for u in (-44, -15, 15, 44):
        p, x, y, n = on(P, 74, u, .046)
        box(M, (p, x, y, n), (.030, .034, .022), GOLD, UB, .0040, 2, mirror=True, taper=(.8, .7))


# -------------------------------------------------------------------- arms ---
def arms(M, S):
    A, V, G = S["arm"], S["upper"], S["gaunt"]
    U, E = L_UP, L_ARM
    D, F, R = S["fore"]
    for k in range(3):
        t = .118 + .050 * k
        plate(M, V, (t, t + .066), (6, 174), .0030 - .0010 * k, .0110, (GUN, BLACK)[k % 2], UB, bev=.0040, step=.028, lip=.010, mirror=True, eb=(.5,), T1=[(0, t + .050), (.5, t + .076), (1, t + .050)], h=lambda a, b: .008 * a + .006 * max(0, 1 - abs(2 * b - 1) / .4), art=art_regal(.0070, .0036))
    plate(M, V, (.110, U - .060), (196, 344), .000, .0110, DARK, UB, bev=.0042, step=.036, lip=.010, mirror=True, art=art_regal(.0082, .0040, wire=False, slots=[(0, 0, .040, .060, 5, 0)]))
    # elbow: a winged cop
    for u in (90, 270):
        p, x, y, n = on(A, U, u, .012)
        hub(M, p, n, .046, .020, FB, GUN, True, u == 90)
    Eb = Ball(EL + F * -.002, (.092, .082, .078), out=tuple(-F), up=tuple(-D), side=tuple(R), n=2.3)
    plate(M, Eb, (-56, 56), (-62, 62), .000, .0140, BLACK, FB, bev=.0046, step=.024, lip=.010, mirror=True, eb=(.5,), U0=[(0, -14), (.38, -60), (.62, -60), (1, -16)], U1=[(0, 14), (.38, 60), (.62, 60), (1, 16)], h=lambda a, b: .030 * max(0, 1 - abs(2 * b - 1) / .7) * math.sin(math.pi * (.1 + .8 * a)), art=art_regal(.0076, .0038))
    p, n = Eb.P(4, 0), Eb.N(4, 0)
    st = []
    for f, w in ((0, .030), (.35, .026), (.72, .015), (1, .001)):
        st.append((p + n * (.010 + .105 * f) - D * .050 * f * f, -D, R, w, w * .8, .0070 * (1 - .8 * f)))
    blade(M, st, SWORD, FB, True)
    # gauntlet: long cuff flaring to a point past the elbow
    plate(M, G, (U + .020, E - .022), (14, 166), .000, .0160, BLACK, FB, bev=.0054, step=.028, lip=.012, mirror=True, sided=True, eb=(.5,), T0=[(0, U + .070), (.3, U + .040), (.5, U - .010), (.7, U + .040), (1, U + .070)], h=lambda a, b: .020 * (1 - a) ** 2 + .012 * max(0, 1 - abs(2 * b - 1) / .4),
          art=lambda d: art_regal(.0104, .0050, scrolls=[(-.10, .10, .080, 60, 1)], lit=[[(.52, .60), (.46, 0), (.40, -.66)]], cracks=[((-.7, -.3), 40, .090, .0020, 6)] if d.side < 0 else ())(d))
    plate(M, G, (U + .044, E - .022), (196, 344), .000, .0140, GUN, FB, bev=.0048, step=.032, lip=.012, mirror=True, art=art_regal(.0096, .0046, slots=[(0, -.2, .044, .070, 6, 0)]))
    for u0, u1 in ((-15, 11), (169, 195)):
        plate(M, G, (U + .060, E - .030), (u0, u1), -.004, .0120, DARK, FB, bev=.0036, step=.036, lip=.008, mirror=True, art=lambda d: d._mask("glow", .9 * np.exp(-(d.x / .0036) ** 2) * np.clip(d.rim / .012, 0, 1)) and None)
    for k in range(2):
        t = E - .070 + .036 * k
        plate(M, G, (t, t + .046), (-178, 178), .0120 - .005 * k, .0110, (GOLD, GUN)[k], FB, bev=.0038, step=.026, lip=.008, mirror=True, h=lambda a, b: .006 * a, art=art_regal(0, .0036))
    lathe(M, [(.050, -.022), (.066, -.018), (.066, -.004), (.058, .000), (.058, .010), (.050, .014)], WR, D, DARK, FB, 28, True)
    # right forearm: three catching blades down the outside
    for k in range(3):
        t = U + .070 + .054 * k
        p, x, y, n = on(G, t, 90, .024)
        L = .088 - .012 * k
        blade(M, [(p - D * .020, -D, F, .030, .024, .0056), (p + n * L * .45 - D * .012, -D, F, .024, .018, .0046), (p + n * L * .82 - D * .034, -D, F, .014, .009, .0030), (p + n * L - D * .056, -D, F, .001, .001, .0006)], SWORD, FB, "R", double=False)
        box(M, (p - D * .016, D, F, n), (.064, .024, .020), GOLD, FB, .0036, 2, mirror="R")


def hands(M, S):
    """Articulated gauntlets ending in talons."""
    kw = dict(mirror=True)
    first = len(M.wear)
    X = unit(Y_ - HAND * np.dot(Y_, HAND))
    up = -PALM_N
    q = HK
    o = WR + HAND * .046 * q
    M.density = 1.25
    box(M, (o, X, HAND, up), (.080 * q, .080 * q, .034 * q), DARK, HB, .0080, 2, cuts=1, taper=(1.08, 1), **kw)
    Fl = Flat((o + up * .015 * q, X, HAND, up), 3.0)
    for k in range(3):
        a = (-.040 + .025 * k) * q
        plate(M, Fl, (a, a + .034 * q), (-.043 * q, .043 * q), .0010 + .0020 * (2 - k), .0090, (BLACK, GUN, BLACK)[k], HB, bev=.0034, step=.018, lip=.006, eb=(.5,), T0=[(0, a), (1, a)], T1=[(0, a + .028 * q), (.5, a + .042 * q), (1, a + .028 * q)], h=lambda a, b: .006 * a + .006 * max(0, 1 - abs(2 * b - 1) / .5), art=art_regal(0, .0030), **kw)
    for nm, J in fingers():
        th = nm == "thumb"
        r = q * (.0118 if th else (.0092 if nm == "f_pinky" else .0104))
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            L = float(np.linalg.norm(b - a))
            want = up if not th else vec(.35, -.55, .5)
            v = unit(want - d * np.dot(want, d))
            sd = np.cross(d, v)
            bn = "DEF-%s.0%d.L" % (nm, k + 1)
            lathe(M, [(r * .70, -r * 1.04), (r * .88, -r * .98), (r * .88, r * .98), (r * .70, r * 1.04)], a, sd, GUN, bn, 12, True)
            m = a + d * L * .53
            if k < 2:
                box(M, (m, sd, v, d), (r * 1.62, r * 1.60, L * .74), DARK, bn, .0030, 1, **kw)
                fl = Limb([(f, tuple(a + d * L * (.10 + .88 * f)), r * .92, r * .96, r * .92, 2.6) for f in (0, .5, 1)], front=tuple(v))
                fl.fixed = True
                plate(M, fl, (0, 1), (-76, 76), .0010, .0062, (BLACK, GUN)[k], bn, bev=.0026, step=.018, lip=.004, eb=(.5,), U0=[(0, -40), (.3, -76), (1, -20)], U1=[(0, 40), (.3, 76), (1, 20)], h=ridge(.0050, .8), art=art_regal(0, .0026, notches=.4), **kw)
            else:
                horn(M, [(0, tuple(a + d * L * .04), r * .86, r * .90, r * .84), (.35, tuple(a + d * L * .56 + v * r * .16), r * .80, r * .84, r * .72), (.72, tuple(a + d * L * 1.14 + v * r * .02), r * .44, r * .48, r * .44), (1, tuple(a + d * L * 1.62 - v * r * .75), r * .05, r * .08, r * .08)], "steel", bn, 12, 10, front=tuple(v), sharp=1.8, **kw)
    M.density = 1.0
    M.wear[first:] = [w * .7 for w in M.wear[first:]]


# ------------------------------------------------------------ blade-shield ---
def shield(M, S):
    """Kite shield on the left forearm, sharpened all the way round, the point of a greatsword below it."""
    Q = S["shield"]
    D, F, R = S["fore"]
    t0, t1 = -.130, .500
    wide = curve(GUARD)
    edge = lambda s, k=1.0, c=0.0: [(a, 90 + s * (c + (wide(a) - c) * k)) for a in np.linspace(0, 1, 13)]
    top = [(0, t0 + .020), (.16, t0 - .044), (.36, t0 + .034), (.5, t0 + .052), (.64, t0 + .034), (.84, t0 - .044), (1, t0 + .020)]
    M.density = 1.05
    plate(M, Q, (t0, t1), (70, 110), .000, .0120, GUN, FB, bev=.0050, step=.044, lip=.014, back=True, T0=top, U0=edge(-1), U1=edge(1), art=art_regal(.0150, .0060, wire=False, bolts=.0050))
    # two black wings either side of a burning spine
    for s in (-1, 1):
        a_, b_ = edge(s, .80, 2.4), [(a, 90 + s * 1.9) for a in (0, 1)]
        tt = [(0, t0 + .086), (.35, t0 + .070), (.80, t0 + .016), (1, t0 + .050)] if s > 0 else [(0, t0 + .050), (.20, t0 + .016), (.65, t0 + .070), (1, t0 + .086)]
        plate(M, Q, (t0 + .060, t1 - .055), (91.9, 106) if s > 0 else (74, 88.1), .0115, .0150, BLACK, FB, bev=.0056, step=.034, lip=.012, T0=tt, U0=b_ if s > 0 else a_, U1=a_ if s > 0 else b_, h=lambda a, b, s=s: .016 * (1 - (b if s > 0 else 1 - b)) ** 1.5,
              art=art_regal(.0112, .0054, step=.028, scrolls=[(-s * .30, -.62, .120, 84, s), (-s * .36, .06, .090, 88, s)], cracks=[((.80, -.20), 168, .160, .0030, 9)] if s > 0 else [((-.7, .35), 20, .080, .0020, 5)], soot=[(.2, .1, .100)] if s < 0 else (), notches=1.6))
    plate(M, Q, (t0 + .070, .456), (88.6, 91.4), .0150, .0040, "eye", FB, bev=.0008, step=.030, lip=.002, art=art_wound)
    for t in (.185, .275, .365):                                          # clasps across the light
        p, x, y, n = on(Q, t, 90, .0270)
        box(M, (p, x, y, n), (.050 - .05 * (t - .185), .020, .026), GOLD, FB, .0044, 2, taper=(.7, .9))
    # boss: a blood-red lozenge carrying the mark
    w = [(0, .4), (.5, 9.2), (1, .4)]
    plate(M, Q, (-.052, .150), (80, 100), .0260, .0200, GUN, FB, bev=.0060, step=.026, lip=.010, U0=[(a, 90 - x) for a, x in w], U1=[(a, 90 + x) for a, x in w], art=art_regal(0, .0050))
    w = [(0, .3), (.5, 6.8), (1, .3)]
    plate(M, Q, (-.022, .120), (82, 98), .0420, .0120, BLOOD, FB, bev=.0050, step=.022, lip=.008, U0=[(a, 90 - x) for a, x in w], U1=[(a, 90 + x) for a, x in w], art=art_regal(.0070, .0036, extra=lambda d: sigil(d, 0, .004, .0290), notches=.6))
    # cutting edges down both sides, then the sword itself
    for s in (-1, 1):
        st = []
        for i in range(15):
            a = .10 + .90 * i / 14
            t = t0 + (t1 - t0) * a
            u = 90 + s * wide(a)
            p = Q.P(t, u) + Q.N(t, u) * .007
            e = unit((Q.P(t, u + s) - Q.P(t, u - s)) * (1.0 if a < .9 else 1.0) + D * .012 * a)
            k = min(1, (a - .08) * 9)
            st.append((p, e, Q.N(t, u), .034 * k + .002, .016, .0062))
        blade(M, st, SWORD, FB, double=False)
        # raised corners finish in short blades
        t, u = t0 - .040, 90 + s * 9.8
        p = Q.P(t, u) + Q.N(t, u) * .007
        e = Q.P(t, u + s) - Q.P(t, u - s)
        blade(M, [(p + D * .034, e, R, .026, .026, .0060), (p, e, R, .024, .022, .0060), (p - D * .044 + unit(e) * .012, e, R, .013, .013, .0040), (p - D * .086 + unit(e) * .026, e, R, .001, .001, .0008)], SWORD, FB)
    q = lambda t: Q.P(t, 90) + Q.N(t, 90) * .0080
    blade(M, [(q(.400), F, R, .022, .022, .0085), (q(.440), F, R, .040, .040, .0095), (q(.500), F, R, .043, .043, .0095), (q(.600), F, R, .034, .034, .0085), (q(.690), F, R, .025, .025, .0065), (q(.770), F, R, .001, .001, .0008)], SWORD, FB)
    tube(M, [q(t) + Q.N(t, 90) * .0056 for t in (.500, .580, .660)], lambda f: .0036 * (1 - .5 * f), "light", FB, 6, 10)
    box(M, (Q.P(.440, 90) + Q.N(.440, 90) * .020, F, D, R), (.110, .026, .034), GOLD, FB, .0060, 2, taper=(.75, .8))
    # arm clamps behind
    for t in (.050, .165):
        b = EL + D * t
        box(M, (b + R * .118, F, D, R), (.086, .036, .076), DARK, FB, .0060, 2)
        for s in (-1, 1):
            lathe(M, [(.0100, 0), (.0100, .010), (.0065, .013)], b + R * .124 + F * s * .042, F * s, GUN, FB, 6)
    M.density = 1.0


# -------------------------------------------------------------- axe cannon ---
def cannon(M, S):
    """Twin-rail gun carried over the right shoulder. The rail below is an executioner's axe."""
    Q = S["gun"]
    kw = dict(mirror="R")
    at = lambda t, x=0.0, z=0.0: GC + FW * t + X_ * x + Z_ * z
    # mast behind the shoulder, trunnion each side
    tube(M, [vec(.190, .150, 1.420), vec(.250, .214, 1.560), at(-.095, 0, -.110)], .0300, DARK, CH, 14, 12, mirror="R")
    for f, r in ((.30, .038), (.62, .038)):
        p = vec(.190, .150, 1.420) * (1 - f) + at(-.095, 0, -.110) * f + vec(0, .036, .010)
        lathe(M, [(r * .84, -.016), (r, -.012), (r, .012), (r * .84, .016)], p, unit(vec(.10, .02, .35)), GOLD, CH, 20, "R")
    box(M, (at(-.095, 0, -.104), X_, Y_, Z_), (.150, .090, .036), GUN, CH, .0080, 2, **kw)
    for s in (-1, 1):
        box(M, (at(-.095, s * .076, -.050), X_, Y_, Z_), (.020, .078, .120), BLACK, CH, .0060, 2, cuts=1, taper=(1, .62), **kw)
        hub(M, at(-.095, s * .086), X_ * s, .036, .014, CAN, GUN, "R", s > 0, 20)
    # receiver
    M.density = .6
    grid_tube(M, loft(Q, -.246, .112, 10, 28, -.004), DARK, CAN, mirror="R")
    M.density = 1.1
    pk = dict(bev=.0052, step=.030, lip=.010)
    plate(M, Q, (-.238, .104), (-46, 46), .000, .0150, GUN, CAN, eb=(.5,), h=ridge(.016, .5), art=art_regal(.0090, .0044, scrolls=[(0, -.30, .060, 90, 1)], slots=[(0, -.76, .040, .046, 5, 0)]), **pk, **kw)
    for u0, u1, s in ((50, 130, 1), (230, 310, -1)):
        plate(M, Q, (-.232, .100), (u0, u1), .000, .0140, BLACK, CAN, art=art_regal(.0092, .0044, scrolls=[(0, -.62, .072, 90, s)], songs=[dict(pts=[(-.2, .20), (.15, .45), (0, .85)], lines=4, gap=.0066, notes=6, lit=3)], cracks=[((.3, -.1), 120, .070, .0018, 5)] if s > 0 else ()), **pk, **kw)
    plate(M, Q, (-.232, .100), (136, 224), .000, .0140, BLACK, CAN, art=art_regal(.0092, .0044), **pk, **kw)
    # rails, and the caged light between them
    for nm, z in (("rail_t", .050), ("rail_b", -.050)):
        L = S[nm]
        M.density = .7
        grid_tube(M, loft(L, .082, .474, 9, 20), DARK, CAN, mirror="R")
        M.density = 1.1
        for u0, u1 in ((-56, 56), (62, 118), (242, 298)):
            plate(M, L, (.100, .468), (u0, u1), .000, .0085, BLACK if u0 < 0 else DARK, CAN, bev=.0036, step=.036, lip=.006, art=art_regal(.0064 if u0 < 0 else 0, .0034, wire=False, notches=.3, age=.3), **kw)
    lathe(M, [(.004, .080), (.0150, .084), (.0150, .432), (.0110, .440), (.002, .452)], GC, FW, "light", CAN, 14, "R", wear=False)
    for k in range(9):
        t = .112 + .039 * k
        lathe(M, [(.0155, t - .0080), (.0250, t - .0070), (.0275, t), (.0250, t + .0070), (.0155, t + .0080)], GC, FW, (DARK, GOLD)[k % 4 == 0], CAN, 20, "R", caps=(False, False))
    for t in (.135, .268, .400):                                           # clamps hold the rails together
        for s in (-1, 1):
            box(M, (at(t, s * .040), X_, FW, Z_), (.016, .026, .130), GUN, CAN, .0040, 2, taper=(1, .8), **kw)
            lathe(M, [(.0070, 0), (.0070, .005), (.0045, .007)], at(t, s * .048), X_ * s, "steel", CAN, 6, "R", wear=False)
    # muzzle: two fangs
    for z in (1, -1):
        blade(M, [(at(.440, 0, z * .056), Z_ * z, X_, .034, .022, .0090), (at(.485, 0, z * .056), Z_ * z, X_, .038, .020, .0085), (at(.545, 0, z * .050), Z_ * z, X_, .026, .016, .0060), (at(.625, 0, z * .030), Z_ * z, X_, .0012, .0012, .0010)], SWORD, CAN, "R")
    # the axe: a great crescent hung under the lower rail, its horns running past the mounts
    st = []
    for f in np.linspace(0, 1, 23):
        t = .150 + .300 * f
        c = 2 * f - 1
        reach = .098 + .030 * c * c                                        # hollow in the middle, deep at the horns
        lean = .062 * c * abs(c)
        st.append((at(t, 0, -.076), -Z_ * reach + FW * lean, X_, math.hypot(reach, lean), .010, .0086))
    blade(M, st, SWORD, CAN, "R", double=False, etch=.085)
    for s in (-1, 1):                                                      # cheeks of the axe head, with the mark
        fl = Flat((at(.300, s * .0095, -.106), -FW * s * -1, Z_, X_ * s))
        plate(M, fl, (-.030, .034), (-.066, .066), .000, .0060, GUN, CAN, bev=.0028, step=.030, lip=.004, T0=[(0, -.006), (.5, -.040), (1, -.006)], art=art_regal(.0056, .0028, extra=lambda d: sigil(d, 0, -.002, .0150, deep=.0009), wire=False), **kw)
    for t in (.200, .310, .420):
        box(M, (at(t, 0, -.084), X_, FW, Z_), (.030, .034, .034), GOLD, CAN, .0046, 2, taper=(.8, .8), **kw)
    # breech and feed
    lathe(M, [(.030, .236), (.052, .242), (.056, .252), (.056, .286), (.046, .296), (.024, .298), (.020, .312), (.002, .316)], GC, -FW, GUN, CAN, 26, "R")
    lathe(M, [(.0565, .264), (.0600, .266), (.0600, .274), (.0565, .276)], GC, -FW, "light", CAN, 26, "R", wear=False, caps=(False, False))
    for s in (-1, 1):
        w_ = lambda f: {CAN: 1 - min(1, f * 1.6), CH: min(1, f * 1.6)} if 0 < f * 1.6 < 1 else {CAN if f <= 0 else CH: 1.0}
        cable(M, [at(-.240, s * .026, -.040), at(-.310, s * .030, -.060), vec(.240 + s * .026, .270, 1.610), vec(.150 + s * .026, .206, 1.480)], .0150, "hose", CH, 11, .0110, 1.5, mirror="R", weights=w_, light=.18, gap=.0200)
    M.density = 1.0


# ------------------------------------------------------------------ pelvis ---
def pelvis(M, S):
    H, Q = S["hips"], S["thigh"]
    plate(M, H, (.968, 1.036), (-94, 94), .004, .0170, BLACK, PE, bev=.0054, step=.038, lip=.012, art=art_regal(.0082, .0042, scrolls=[(.34, -.20, .048, 6, 1), (-.34, -.20, .048, 174, -1)]))
    plate(M, H, (.968, 1.036), (86, 274), .004, .0150, GUN, PE, bev=.0050, step=.042, lip=.012, art=art_regal(.0082, .0042, wire=False, bolts=.0044))
    w = [(0, 1), (.42, 19), (.62, 19), (1, 5)]
    plate(M, H, (.918, 1.066), (-19, 19), .0220, .0200, GUN, PE, bev=.0060, step=.026, lip=.012, eb=(.5,), U0=[(a, -x) for a, x in w], U1=w, h=ridge(.012, .9), art=art_regal(0, .0050))
    w = [(0, .6), (.42, 13.5), (.62, 13.5), (1, 3)]
    plate(M, H, (.940, 1.050), (-14, 14), .0420, .0110, BLOOD, PE, bev=.0044, step=.022, lip=.008, U0=[(a, -x) for a, x in w], U1=w, h=ridge(.010, .9), art=art_regal(.0060, .0034, extra=lambda d: sigil(d, 0, .002, .0235), notches=.5))
    plate(M, H, (.850, .975), (-40, 40), .002, .0160, GUN, PE, bev=.0050, step=.036, lip=.012, U0=[(0, -16), (.5, -32), (1, -40)], U1=[(0, 16), (.5, 32), (1, 40)], art=art_regal(.0090, .0044))
    plate(M, H, (.850, .975), (140, 220), .002, .0160, GUN, PE, bev=.0050, step=.040, lip=.012, U0=[(0, 162), (.5, 148), (1, 140)], U1=[(0, 198), (.5, 212), (1, 220)], art=art_regal(.0090, .0044))
    # tassets: long points hung from the belt, three a side, two deep
    for u0, u1, z0, off, m, k in ((6, 64, .655, .0180, BLACK, 0), (50, 116, .610, .0310, GUN, 1), (102, 164, .655, .0180, BLACK, 2)):
        plate(M, Q, (z0, .968), (u0, u1), off, .0150, m, PE, bev=.0052, step=.034, lip=.012, mirror=True, sided=True, back=True, eb=(.5,), T0=[(0, z0 + .150), (.24, z0 + .080), (.5, z0), (.76, z0 + .080), (1, z0 + .150)], h=lambda a, b: .034 * (1 - a) ** 1.6 + .020 * max(0, 1 - abs(2 * b - 1)),
              art=lambda d, k=k: art_regal(.0098, .0048, scrolls=[(.12, -.10, .070, 72, 1), (-.12, -.10, .070, 108, -1)] if k == 1 else (), lit=[[(0, -.52), (0, .30)]] if k != 1 else (), cracks=[((.6, .5), 210, .090, .0020, 6)] if k == 1 and d.side < 0 else (), soot=[(0, .2, .070)] if k == 0 and d.side < 0 else ())(d))
    for u in (38, 82, 131):
        p, x, y, n = on(Q, .946, u, .046 if u == 82 else .034)
        lathe(M, [(.0140, -.004), (.0140, .005), (.0100, .009), (.0050, .009), (.0040, .013), (.0004, .014)], p, n, GOLD, PE, 14, True)


# -------------------------------------------------------------------- legs ---
def legs(M, S):
    Q, G, A = S["thigh"], S["greave"], S["ank"]
    # cuisse: three lames sliding over each other, then the big plate
    plate(M, Q, (.585, .900), (-86, 128), .000, .0150, BLACK, TH, bev=.0056, step=.040, lip=.014, mirror=True, sided=True, T0=[(0, .640), (.40, .606), (1, .640)], art=lambda d: art_regal(.0118, .0054, step=.028, scrolls=[(-.12, -.30, .110, 80, -1)], cracks=[((-.8, .2), -30, .120, .0024, 7)] if d.side > 0 else ())(d))
    plate(M, Q, (.600, .800), (-52, 66), .0150, .0150, GUN, TH, bev=.0056, step=.034, lip=.014, mirror=True, sided=True, eb=(.5,), T0=[(0, .672), (.5, .604), (1, .672)], T1=[(0, .742), (.30, .776), (.5, .820), (.70, .776), (1, .742)], h=lambda a, b: .034 * max(0, 1 - abs(2 * b - 1)) * (1 - .45 * a),
          art=lambda d: art_regal(.0104, .0050, scrolls=[(.16, -.42, .070, 74, 1), (-.16, -.42, .070, 106, -1)], songs=[dict(pts=[(-.7, .05), (-.3, .30), (-.1, .72)], lines=4, gap=.0064, notes=6, lit=3)] if d.side < 0 else (), soot=[(.4, .1, .070)] if d.side > 0 else ())(d))
    seam(M, Q, [(.664, -46), (.592, 7), (.664, 60)], .0170, .0050, "light", TH, True, 16, 6)
    plate(M, Q, (.590, .840), (134, 268), -.002, .0130, DARK, TH, bev=.0050, step=.048, lip=.012, mirror=True, T0=[(0, .640), (.5, .690), (1, .640)], art=art_regal(.0110, .0050, wire=False, bolts=.0044))
    # knee: stepped cop, long point up the thigh, wing on the outside
    kx = .115 + stance(.505)
    for s in (-1, 1):
        hub(M, vec(kx + s * .066, .004, .505), X_ * s, .056, .022, SHN, GUN, True, s > 0, 26)
    Kn = Ball(vec(kx, -.004, .520), (.100, .096, .094), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=3.6)
    plate(M, Kn, (-64, 64), (-72, 72), .000, .0140, GUN, SHN, bev=.0048, step=.030, lip=.012, mirror=True, back=True, U0=[(0, -34), (.35, -70), (.65, -70), (1, -34)], U1=[(0, 34), (.35, 70), (.65, 70), (1, 34)], art=art_regal(.0090, .0044))
    plate(M, Kn, (-50, 66), (-50, 50), .0150, .0180, BLACK, SHN, bev=.0056, step=.024, lip=.012, mirror=True, eb=(.5,), U0=[(0, -3), (.36, -46), (.50, -34), (1, -3)], U1=[(0, 3), (.36, 46), (.50, 34), (1, 3)], h=lambda a, b: .030 * max(0, 1 - abs(2 * b - 1)) * (1 - .3 * a) + .016 * max(0, 1 - abs(a - .38) / .38), art=art_regal(.0082, .0042, scrolls=[(.10, .06, .034, 60, 1), (-.10, .06, .034, 120, -1)]))
    p = vec(kx + .088, .004, .505)
    blade(M, [(p + vec(-.006, .010, -.052), -Y_ * -1, X_, .020, .020, .0060), (p + vec(.004, .024, .000), Y_, X_, .042, .036, .0062), (p + vec(.018, .060, .060), Y_, X_, .028, .022, .0046), (p + vec(.030, .096, .118), Y_, X_, .001, .001, .0008)], SWORD, SHN, True)
    # greaves: keeled front, plain calf, red seams between
    plate(M, G, (.118, .470), (-84, 84), .000, .0160, BLACK, SHN, bev=.0056, step=.036, lip=.014, mirror=True, sided=True, eb=(.5,), T0=[(0, .150), (.35, .128), (.5, .150), (.65, .128), (1, .150)], T1=[(0, .462), (.24, .448), (.5, .486), (.76, .448), (1, .462)], h=lambda a, b: .026 * max(0, 1 - abs(2 * b - 1) / .5) * math.sin(math.pi * (.14 + .72 * a)),
          art=lambda d: art_regal(.0110, .0052, scrolls=[(.42, -.45, .100, 84, 1), (-.42, -.45, .100, 96, -1)], cracks=[((.7, .5), 220, .120, .0024, 7)] if d.side > 0 else [((-.6, -.2), 60, .070, .0018, 5)], soot=[(-.3, .3, .070)] if d.side < 0 else ())(d))
    plate(M, G, (.180, .470), (-46, 46), .0220, .0140, GUN, SHN, bev=.0046, step=.030, lip=.010, mirror=True, eb=(.5,), T0=[(0, .350), (.5, .176), (1, .350)], T1=[(0, .452), (.5, .476), (1, .452)], h=lambda a, b: .024 * max(0, 1 - abs(2 * b - 1) / .8) + .016 * a * abs(2 * b - 1), art=art_regal(.0086, .0042, lit=[[(-.5, .10), (-.12, -.55)], [(.5, .10), (.12, -.55)]]))
    plate(M, G, (.128, .442), (96, 264), .000, .0140, GUN, SHN, bev=.0050, step=.044, lip=.012, mirror=True, eb=(.5,), T1=[(0, .428), (.5, .396), (1, .428)], h=ridge(.010, .4), art=art_regal(.0104, .0050, slots=[(0, .20, .056, .090, 7, 0)]))
    for u in (90, 270):
        seam(M, G, [(.150, u), (.29, u), (.420, u)], .0060, .0052, "light", SHN, True, 14, 6)
    st = []                                                                # a blade down each calf
    for f in np.linspace(0, 1, 8):
        z = .410 - .250 * f
        st.append((G.P(z, 180) + vec(0, .008, 0), Y_ + Z_ * .5, X_, .008 + .040 * math.sin(math.pi * (.10 + .85 * f)) ** 1.3, .012, .0056))
    blade(M, st, SWORD, SHN, True, double=False)


def feet(M, S):
    """Sabatons: overlapping lames, a steel toe drawn to a point, a spur."""
    F_, A = S["foot"], S["ank"]
    M.density = .6
    grid_tube(M, loft(F_, -.106, .230, 16, 24, -.002), DARK, FT, mirror=True)
    grid_tube(M, loft(A, .055, .150, 6, 24, -.002), DARK, FT, mirror=True)
    M.density = 1.0
    prof = [(-.112, .024), (-.100, .044), (-.070, .056), (-.020, .060), (.040, .061), (.090, .066), (.140, .067), (.185, .053), (.216, .029), (.232, .008)]
    for t0, t1, bn, n in ((-.112, .122, FT, 13), (.128, .232, TO, 9)):         # flat steel sole, hinged at the ball of the foot
        rings = []
        for i in range(n):
            t = t0 + (t1 - t0) * i / (n - 1)
            w = float(hermite([q[0] for q in prof], [q[1] for q in prof], t))
            z = .010 * float(smooth(.190, .232, t)) + .009 * bump(t, .020, .034)
            rings.append([vec(FX + a, -t, c) for a, c in ((-w + .004, z), (-w, z + .004), (-w, .015), (-w + .003, .017), (-w + .003, .021), (-w, .023), (-w + .002, .034), (w - .002, .034), (w, .023), (w - .003, .021), (w - .003, .017), (w, .015), (w, z + .004), (w - .004, z))])
        grid_tube(M, rings, GUN, bn, mirror=True)
    for k in range(5):
        a, w = -.030 + .036 * k, 84 + 2 * k
        bn = FT if k < 4 else TO
        plate(M, F_, (a, a + .054), (-w, w), .0085 - .0016 * k, .0110, (GUN, BLACK)[k % 2], bn, bev=.0040, step=.026, lip=.010, mirror=True, eb=(.5,), T0=[(0, a - .010), (.5, a + .004), (1, a - .010)], T1=[(0, a + .032), (.5, a + .066), (1, a + .032)], h=lambda a, b: .012 * max(0, 1 - abs(2 * b - 1) / .5) + .004 * a, art=art_regal(.0066, .0034))
    plate(M, F_, (.130, .232), (-96, 96), .0010, .0125, BLACK, TO, bev=.0044, step=.022, lip=.010, mirror=True, eb=(.5,), T0=[(0, .120), (.5, .146), (1, .120)], T1=[(0, .200), (.5, .238), (1, .200)], h=lambda a, b: .020 * max(0, 1 - abs(2 * b - 1) / .7) * (1 - .4 * a), art=art_regal(.0076, .0038, scrolls=[(.24, -.30, .036, 60, 1), (-.24, -.30, .036, 120, -1)]))
    horn(M, [(0, (FX, -.206, .040), .040, .026, .026), (.35, (FX, -.246, .037), .028, .021, .022), (.72, (FX, -.290, .030), .013, .013, .013), (1, (FX, -.330, .020), .0012, .002, .002)], "steel", TO, 14, 11, True, front=(0, 0, 1), sharp=1.45)
    plate(M, F_, (-.104, -.020), (-118, 118), .001, .0125, GUN, FT, bev=.0046, step=.030, lip=.010, mirror=True, T0=[(0, -.086), (.5, -.104), (1, -.086)], art=art_regal(.0080, .0042))
    for s in (-1, 1):
        hub(M, vec(.126 + stance(.11) + s * .056, .014, .108), X_ * s, .036, .015, FT, GUN, True, s > 0, 20)
    plate(M, A, (.108, .205), (-62, 62), .0040, .0125, BLACK, SHN, bev=.0044, step=.024, lip=.010, mirror=True, eb=(.5,), T0=[(0, .150), (.5, .100), (1, .150)], T1=[(0, .200), (.5, .216), (1, .200)], h=ridge(.012, .6), art=art_regal(.0076, .0038))
    plate(M, A, (.112, .200), (110, 250), .0030, .0110, GUN, SHN, bev=.0040, step=.030, lip=.010, mirror=True, art=art_regal(.0076, .0038))
    q = vec(FX, .112, .066)
    blade(M, [(q + vec(0, -.012, 0), Z_, X_, .024, .020, .0070), (q + vec(0, .030, .004), Z_, X_, .020, .018, .0060), (q + vec(0, .076, .020), Z_, X_, .012, .010, .0040), (q + vec(0, .122, .046), Z_, X_, .001, .001, .0008)], SWORD, FT, True)


# ------------------------------------------------------------------ banner ---
def banner_holes(W, seed, torn):
    r0 = np.random.default_rng(seed)
    cuts = [(r0.uniform(.05, .95), r0.uniform(.10, torn), r0.uniform(.005, .014), r0.uniform(0, 6)) for _ in range(9)]
    moth = [(r0.uniform(-.40, .40) * W, r0.uniform(.10, .42), r0.uniform(.004, .012)) for _ in range(6)]

    def holes(x, h, a):
        """> 0 where the cloth is gone. x: metres across, h: metres up from the hem."""
        n = lambda f, p: np.sin(x * f + p + seed)
        out = .010 + .020 * np.abs(n(41, .3)) + .050 * np.abs(n(15, 1.9)) ** 2 + .006 * np.abs(n(190, .4)) + .003 * np.abs(n(430, 2)) - h
        for c, d, w, p in cuts:
            cx = (c - .5) * W + .009 * np.sin(h * 31 + p)
            out = np.maximum(out, np.where(h < d, w * (1 - np.minimum(h / d, 1)) ** .7 - np.abs(x - cx) + .0010 * np.sin(h * 900), -1))
        for cx, cy, q in moth:
            out = np.maximum(out, q * (1 + .22 * np.sin(np.arctan2(h - cy, x - cx) * 2 + cx * 90)) - np.hypot((x - cx) * 1.7, h - cy))
        return np.maximum(out, np.abs(x) - W / 2 + .003 + .004 * np.abs(np.sin(h * 33 + seed)) * (h < .40))
    return holes


def banner(body_parts, mats):
    """The headsman's banner, front and back, hung from the belt by Blender's cloth solver."""
    proxy = cloth_proxy(body_parts, .018, .006)
    low, hi, K = Mesh(), Mesh(), Mesh()
    for side, y0, z0, W, L, seed, torn in ((-1, -.176, .944, .235, .640, 5, .30), (1, .186, .960, .330, .800, 11, .40)):
        nu, nv = 37, 85
        G = np.zeros((nv, nu, 3))
        for j in range(nv):
            v = j / (nv - 1)
            for i in range(nu):
                x = (i / (nu - 1) - .5) * W
                bow = .022 * (1 - (2 * x / W) ** 2)
                wave = (.015 * math.sin(x * 62 + side) + .008 * math.sin(x * 131 + 2 * side)) * min(1, v * 2.5)
                G[j, i] = vec(-x * side * -1, y0 + side * (bow + wave + .010 + .070 * math.sin(min(v * 2.6, 1) * math.pi / 2)), z0 - L * v)
        P = hang_cloth(G, 45, .7, .55)
        holes = banner_holes(W, seed, torn)

        def art(d, hem, a, W=W, L=L, holes=holes, side=side):
            """Black mourning cloth: gold rolled edges, a blood-red field, the mark sewn large."""
            d.hem = hem
            for s in (-1, 1):
                for w in (.007, .013):
                    d.stitch(np.abs(d.x - s * (W / 2 - w)), d.y, pitch=.0066, r=.0008)
                d.paint("accent", np.abs(d.x - s * (W / 2 - .022)) - .0040, .95, .0010)
                d.paint("accent", np.abs(d.x - s * (W / 2 - .032)) - .0012, .90, .0008)
            yy = d.y.copy()
            d.y = hem
            k = .066 if side < 0 else .092
            c = L - (.250 if side < 0 else .300)
            sigil(d, 0, c, k, "decal", 1.0, 0)
            for q in range(3):                                             # falling chevrons under it
                y = hem - (c - k * 1.9 - .052 * q)
                d.paint("decal", np.maximum(np.abs(y - np.abs(d.x) * .80) - .0050, np.abs(d.x) - W * (.30 - .05 * q)), .95, .0010)
            d.y = yy
            fray(d, holes(d.x, hem, a))

        def weights(p, v, x, side=side):
            """Clamped to the belt, then each half is carried by the leg behind it."""
            leg = float(smooth(.0, .14, v)) * (1.0 if side < 0 else .80)
            l, r_ = float(smooth(-.040, .026, p[0])), float(smooth(.040, -.026, p[0]))
            leg *= max(l, r_)
            l, r_ = l / (l + r_), r_ / (l + r_)
            knee = .85 * float(smooth(.545, .440, p[2]))
            w = {"DEF-spine": 1 - leg}
            for sd, k in ((".L", l), (".R", r_)):
                w["DEF-thigh" + sd] = leg * k * (1 - knee)
                w["DEF-shin" + sd] = leg * k * knee
            return {b: q for b, q in w.items() if q > .004}
        cloth_sheet((low, hi), P, [L] * nu, W, L, art, holes, weights)
        w = [P[0, i] + vec(0, side * .004, 0) for i in range(0, nu, 4)]
        strap(K, w, [vec(.002 * i, side, .05) for i in range(len(w))], .030, .0090, GOLD, "DEF-spine", 17, art=art_regal(0, .0036))
        for i in (3, 11, 25, 33):
            p = P[0, i] + vec(0, side * .012, 0)
            lathe(K, [(.0090, 0), (.0090, .005), (.0050, .008), (.0004, .012)], p, (0, side, 0), "steel", "DEF-spine", 10, wear=False)
    discard(proxy)
    log("banner draped")
    return next(iter(low.build("Banner", mats).values())), next(iter(hi.build("Banner_detail", mats).values())), K


# ----------------------------------------------------------------- colours ---
BLOODLIGHT = (.220, .0012, .0008)
EXECUTOR_COLOURS = dict(
    paint=((.0150, .0150, .0170), (.0085, .0085, .0100)), second=((.050, .052, .058), (.028, .030, .034)), third=((.105, .0060, .0050), (.052, .0032, .0030)), shine=((.44, .43, .42), (.28, .27, .27)), mark=(.52, .47, .40), mark2=(.52, .47, .40),
    accent=((.340, .200, .052), (.220, .125, .032)), steel=((.050, .051, .056), (.098, .099, .107)), dark=((.016, .016, .018), (.034, .034, .038)),
    primer=(.062, .060, .062), chip=((.110, .110, .116), (.44, .43, .43)), wear=.055, burnt=True, streak=(.34, (.050, .030, .024)), grime=.85, dust=.22, aged=(.060, .056, .056),
    glow=BLOODLIGHT, visor=((.030, .0004, .0003), (1.0, .10, .05), (.40, .004, .003)),
    cloth=((.0130, .0105, .0115), (.034, .027, .029), (.070, .054, .056), (.0050, .0042, .0044), (.020, .016, .015)), cloth_mark=(.250, .0120, .0100), trim=((.230, .135, .036), (.380, .235, .068)), trim_metal=.35, hem=(.90, .42))


def executor_materials():
    M = soldier_materials(**EXECUTOR_COLOURS)
    keep = {k: M[k] for k in ("enamel", "gun", "dark", "third", "rubber", "leather", "cloth")}
    keep.update(cyber_materials(shell=((.030, .031, .036), (.075, .078, .088)), deep=((.012, .012, .014), (.032, .032, .037)), sword=((.200, .202, .212), (.300, .302, .315)), steel=((.120, .120, .127), (.255, .255, .268)), bronze=((.215, .130, .036), (.430, .285, .095)), shine=(.66, .64, .62), oil=(.050, .030, .050),
                                burnt=(.030, .012, .010), dust=(.120, .110, .105), dusty=.22, cable=((.0070, .0068, .0074), (.020, .019, .021), (.075, .073, .078)), glow=BLOODLIGHT, core=(1.0, .10, .050)))
    return keep


def build_executor_1():
    new_scene("Executor-1")
    CANVASES.res = float(os.environ.get("KIT_RES", 2400))               # finer sculpting to suit 4K textures
    CANVASES.reset()
    mats = executor_materials()
    S = surfaces()
    inner = [(S["torso"], .880, 1.68, -.016, 44, False), (S["leg"], .950, .100, -.016, 24, True), (S["arm"], -.030, L_UP + .100, -.014, 20, True)]
    sinew, sinew_hi = cable_body(muscles(S), inner, mats, voxel=.0225)
    X, A, W, Y = Mesh(), Mesh(), Mesh(), Mesh()
    head(X, S)
    crown(X, S)
    torso_armour(X, S)
    pauldrons(A, S)
    arms(A, S)
    hands(A, S)
    shield(W, S)
    cannon(W, S)
    pelvis(Y, S)
    legs(Y, S)
    feet(Y, S)
    up, ar, we, lo = X.build("Torso", mats), A.build("Arms", mats), W.build("Weapons", mats), Y.build("Lower", mats)
    log("armour modelled")
    cloth, cloth_hi, K = banner([sinew, *up.values(), *lo.values()], mats)
    ex = K.build("Clamps", mats)
    sets = {"executor_torso": [(up["hard"], None)], "executor_arms": [(ar["hard"], None), (we["hard"], None)], "executor_lower": [(lo["hard"], None), (ex["hard"], None)],
            "executor_cloth": [(sinew, sinew_hi), (cloth, cloth_hi)] + [(q["soft"], None) for q in (up, ar, we, lo, ex) if "soft" in q]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    assert all(o in every for q in (up, ar, we, lo, ex) for o in q.values()), "a part was left out of the texture sets"
    CANVASES.finish(every, mats.values())
    leg = lambda *p: tuple((x + stance(z), y, z) for x, y, z in p)
    fit = {"spine": ((0, .012, .95), (0, .006, 1.05)), "spine.001": ((0, .006, 1.05), (0, .002, 1.16)), "spine.002": ((0, .002, 1.16), (0, .004, 1.28)), "spine.003": ((0, .004, 1.28), (0, .012, 1.53)),
           "spine.004": ((0, .012, 1.53), (0, .004, 1.58)), "spine.005": ((0, .004, 1.58), (0, -.006, 1.635)), "spine.006": ((0, -.006, 1.635), (0, -.010, 1.86)), "pelvis_L": ((0, .012, .95), (.12, -.02, 1.04)),
           "shoulder_L": ((.030, -.010, 1.490), (.240, .008, 1.512)), "thigh_L": leg((.098, .000, .92), (.115, -.004, .505)), "shin_L": leg((.115, -.004, .505), (.126, .014, .108)),
           "foot_L": ((.126 + stance(.108), .014, .108), (FX, -.125, .040)), "toe_L": ((FX, -.125, .040), (FX, -.250, .034)), "heel.02_L": ((FX - .055, .100, 0), (FX + .055, .100, 0))}
    J = soldier_joints(**fit)
    g = GC * vec(-1, 1, 1)
    extra = [("cannon", "spine.003", tuple(g + vec(0, .095, 0)), tuple(g + vec(0, -.200, 0)))]
    joints, extra = scale_up(every, J, extra, SIZE)
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Executor", joints, extra)
    skin_suit(sinew, rig)
    return dict(rig=rig, sets=sets, mats=mats, cull=("Banner",), reach={"executor_cloth": (.008, .024)}, parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_executor_1(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
