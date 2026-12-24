# ============================================================================
#  THRALL  (id: thrall)   a crew member the shipmind has taken, 1.85 m, A-pose
#  Torn ship uniform, grafted plates, a cracked mask, claws far too big for the
#  arms that carry them, and a rank of singing pipes grown out of the back.
# ============================================================================
ID = "thrall"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = 1.0                                    # modelling size -> real size
CH, AB, LO, HD, NK, PE = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-spine.006", "DEF-spine.005", "DEF-spine"
UB, FB, HB = "DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"
TH, SHN, FT, TO = "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"

set_arm(vec(.214, -.004, 1.452), vec(.398, .016, 1.214), vec(.552, -.052, 1.000), vec(.48, -.16, -.82), 1.60)
flipu = lambda pts: [(a, -u) for a, u in pts]
ridge = lambda hgt, w=.5: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1) / w))
TORN_L, TORN_R, TORN_LEG = .178, .262, .470   # where the sleeves and the right trouser leg were ripped away
UP_H = unit(vec(0, -.30, .954))               # the head hangs forward
FACE = unit(vec(0, -.954, -.30))
SKULL = vec(0, -.104, 1.612)


def surfaces():
    s = body_surfaces(1.0)
    s["k"] = 1.12
    s["torso"] = Limb([(z, (0, y, z), a, b, c, n) for z, y, a, b, c, n in (
        (.885, .012, .098, .076, .092, 2.2), (.93, .012, .152, .098, .120, 2.4), (.98, .012, .164, .106, .122, 2.4), (1.04, .012, .154, .106, .108, 2.3), (1.11, .016, .146, .110, .100, 2.2),
        (1.19, .024, .154, .112, .102, 2.3), (1.29, .034, .177, .120, .118, 2.4), (1.38, .034, .194, .124, .128, 2.5), (1.45, .020, .182, .112, .124, 2.4), (1.50, -.006, .126, .084, .100, 2.2),
        (1.54, -.030, .076, .064, .072, 2.0), (1.60, -.062, .056, .056, .060, 2.0), (1.68, -.096, .054, .054, .058, 2.0))])
    s["hump"] = Limb([(z, (0, y, z), a, b, c, 2.2) for z, y, a, b, c in ((1.24, .082, .070, .05, .040), (1.32, .092, .122, .07, .072), (1.41, .086, .146, .08, .086), (1.48, .058, .122, .07, .072), (1.53, .030, .070, .05, .048))])
    up = [(-.055, .064, .070, .070), (0, .075, .077, .077), (.06, .071, .072, .073), (.13, .064, .066, .068), (.21, .058, .059, .062), (L_UP - .01, .052, .052, .054)]
    fo = [(L_UP + .05, .060, .060, .059), (L_UP + .11, .065, .066, .062), (L_UP + .18, .059, .062, .057), (L_UP + .235, .050, .056, .053), (L_ARM + .01, .045, .054, .050)]
    s["arm"] = Limb([(t, arm_c(t), a, b, c, 2.0) for t, a, b, c in up + fo])
    s["bare"] = Limb([(t, arm_c(t), a, b, c, 2.0) for t, a, b, c in ((.09, .046, .050, .052), (.15, .046, .053, .054), (.20, .043, .050, .050), (.25, .039, .043, .044), (.31, .040, .040, .042))])
    s["leg"] = Limb([(z, (x, y, z), a, b, c, 2.1) for z, x, y, a, b, c in (
        (.06, .126, .012, .046, .050, .054), (.15, .125, .012, .050, .052, .058), (.225, .124, .013, .060, .058, .068), (.28, .123, .014, .066, .062, .076), (.35, .120, .012, .066, .060, .080), (.43, .117, .006, .063, .062, .070),
        (.50, .115, .000, .063, .069, .062), (.56, .114, -.002, .067, .071, .066), (.64, .112, -.004, .077, .083, .077), (.76, .107, -.004, .090, .096, .090), (.86, .102, .000, .097, .098, .100), (.96, .090, .008, .098, .096, .110))])
    s["shin"] = Limb([(z, (x, y, z), a, b, c, 2.0) for z, x, y, a, b, c in (
        (.06, .126, .012, .036, .040, .044), (.12, .126, .012, .036, .040, .044), (.20, .124, .013, .043, .045, .052), (.30, .121, .012, .054, .052, .068), (.38, .118, .008, .056, .054, .068), (.46, .116, .002, .053, .058, .057), (.53, .115, -.001, .054, .060, .056))])
    c0 = SKULL - UP_H * .118
    s["head"] = Limb([(t, tuple(c0 + UP_H * .236 * t + FACE * f), a, b, c, n) for t, f, a, b, c, n in (
        (0, .034, .022, .026, .030, 2.0), (.10, .024, .046, .058, .050, 2.1), (.26, .010, .063, .078, .076, 2.1), (.44, .002, .072, .086, .096, 2.1), (.62, -.002, .0765, .087, .104, 2.05), (.78, -.004, .072, .079, .097, 2.0),
        (.90, -.006, .055, .060, .074, 2.0), (.97, -.008, .031, .033, .041, 2.0), (1.0, -.010, .006, .006, .008, 2.0))], front=tuple(FACE))
    s["collar"] = Limb([(1.475, (0, -.002, 1.475), .128, .094, .112, 2.1), (1.51, (0, -.020, 1.510), .098, .080, .092, 2.0), (1.55, (0, -.034, 1.550), .090, .078, .088, 2.0), (1.60, (0, -.046, 1.600), .098, .086, .098, 2.0)])
    s["foot"] = Limb([(t, (x, -t, z), a, b, c, n) for t, x, z, a, b, c, n in (
        (-.088, .127, .052, .018, .030, .022, 2.2), (-.070, .127, .056, .040, .046, .034, 2.5), (-.030, .127, .062, .048, .062, .038, 2.6), (.020, .128, .060, .050, .058, .036, 2.6),
        (.070, .130, .050, .055, .045, .030, 2.6), (.120, .131, .042, .058, .035, .026, 2.6), (.165, .131, .036, .050, .025, .022, 2.4), (.185, .131, .033, .030, .014, .014, 2.0))], front=(0, 0, 1))
    s["boot"] = Limb([(t, (c[0], -t, c[2]), a * 1.06, b * 1.04, d, n) for t, c, a, b, d, n in FOOT], front=(0, 0, 1))
    s["ank"] = Limb([(z, c, a, b, d, n) for z, c, a, b, d, n in ANKLE])
    return s


# --------------------------------------------------------------- materials ---
UNIFORM = dict(base=((.046, .049, .056), (.104, .107, .115)), ridge=(.195, .197, .204), valley=(.016, .017, .020), oil=(.014, .011, .014), band=((.150, .086, .020), (.300, .186, .050)), mark=(.40, .39, .36))
SKIN = dict(base=((.175, .150, .145), (.300, .262, .248)), vein=(.115, .070, .098), bruise=(.120, .062, .085), stubble=(.026, .022, .021))


def uniform(N):
    """Ship's grey twill: bleached on the folds, soaked in machine oil, ripped open in places."""
    H, cvx, cav, rim = N.sheet(0)
    trim, accent, decal, glow = N.sheet(1)
    fray_, thread, rubber, gone = N.sheet(2)
    rip, run, tone, stain = N.sheet(3)
    x = N.xyz()
    U = UNIFORM
    fade, n2 = N.step(.34, .70, N.noise(5.5, 6, .62)), N.noise(70, 4)
    ridge_, valley = N.step(.50, .58, N.geo.outputs["Pointiness"]), N.step(.50, .42, N.geo.outputs["Pointiness"])
    col = N.mix(fade, *U["base"])
    band = N.mul(accent, N.step(.30, .50, N.noise(30, 6, .65)))
    col = N.mix(N.mul(band, .92), col, N.mix(n2, *U["band"]))
    col = N.mix(N.mul(decal, N.mul(N.step(.30, .54, N.noise(26, 6, .65)), .85)), col, U["mark"])
    col = N.mix(N.mul(ridge_, .42), col, U["ridge"])
    col = N.mix(N.mul(valley, .55), col, U["valley"])
    # oil: big old blotches, runs below the grafts, black toward the boots and the waist
    blot = N.step(.47, .63, N.noise(7, 6, .62, dist=1.0))
    low = N.step(.78, .12, N.add(x[2], N.mul(N.sub(N.noise(13, 5), .5), .40)))
    wet = N.mx(N.mul(blot, .74), N.mx(N.mul(low, .70), N.mx(N.mul(stain, .85), N.mul(run, .8))))
    near = N.mul(N.step(.90, .45, N.ao(.030)), .75)
    wet = N.math("MULTIPLY", N.mx(wet, near), 1.0, clamp=True)
    col = N.mix(N.mul(wet, .82), col, U["oil"])
    dust = N.mul(N.step(.55, .02, x[2]), N.step(.36, .62, N.noise(12, 5)))
    col = N.mix(N.mul(dust, .50), col, (.085, .076, .066))
    col = N.mix(N.mul(thread, .8), col, (.235, .235, .230))
    col = N.mix(N.mul(fray_, .50), col, (.20, .20, .205))
    col = N.mix(N.mul(rip, .96), col, (.006, .005, .007))
    sx = N.xyz(N.n("ShaderNodeUVMap", uv_map="Detail").outputs[0])
    tw = N.math("SINE", N.add(N.mul(sx[0], 4096 * .9), N.mul(sx[1], 2600)))
    r = N.lerp(N.mul(wet, N.step(.35, .60, n2)), .93, .42)
    return dict(color=col, rough=r, height=N.add(N.mul(H, .001), N.add(N.mul(tw, .00012), N.mul(N.noise(130, 4), .00045))), alpha=N.inv(gone), round=0)


def backing(N):
    """Inside of the torn cloth."""
    n1 = N.noise(20, 5)
    return dict(alpha=N.inv(N.sheet(2)[3]), color=N.mix(n1, (.022, .023, .026), (.050, .051, .056)), rough=.95, height=N.mul(N.noise(120, 4), .0003), round=0)


def skin(N):
    """Bloodless skin: blotched, veined toward the metal, stubble where hair was shaved off."""
    K = SKIN
    n1, n2, n3 = N.noise(9, 6, .6), N.noise(36, 5, .6), N.noise(160, 4, .6)
    x = N.xyz()
    col = N.mix(N.step(.32, .68, n1), *K["base"])
    col = N.mix(N.mul(N.step(.52, .70, N.noise(13, 5, .6, dist=.6)), .55), col, K["bruise"])
    web = N.math("ABSOLUTE", N.sub(N.noise(17, 2, .5, dist=1.6), .5))
    fine = N.math("ABSOLUTE", N.sub(N.noise(41, 2, .5, dist=1.2), .5))
    vein = N.mul(N.mx(N.step(.016, .003, web), N.mul(N.step(.022, .004, fine), .55)), N.step(.40, .58, N.noise(9, 4)))
    col = N.mix(N.mul(vein, .75), col, K["vein"])
    near = N.mul(N.step(.92, .40, N.ao(.030)), .9)
    col = N.mix(N.mul(near, .80), col, (.060, .022, .036))
    hair = N.mul(N.step(1.618, 1.640, N.add(N.add(x[2], N.mul(x[1], .22)), N.mul(N.sub(N.noise(24, 4), .5), .030))), N.step(-.196, -.176, x[1]))
    dots = N.step(.30, .16, N.voronoi(520))
    col = N.mix(N.mul(hair, N.add(.62, N.mul(dots, .34))), col, K["stubble"])
    col = N.mix(N.mul(hair, N.mul(vein, .35)), col, K["bruise"])
    pore = N.voronoi(560, "DISTANCE_TO_EDGE")
    h = N.add(N.mul(N.step(0, .20, pore), .00010), N.add(N.mul(N.mul(vein, N.inv(hair)), .00045), N.mul(n2, .0006)))
    return dict(color=col, rough=N.add(.40, N.mul(n3, .24)), height=N.add(h, N.mul(N.mul(hair, dots), .0002)), round=0)


def thrall_materials():
    M = soldier_materials(hide=((.020, .015, .012), (.052, .037, .028), (.150, .110, .080), (.20, .155, .115), (.010, .007, .006)), hidebot=((.012, .011, .011), (.034, .029, .026), (.150, .125, .100), (.062, .052, .043)))
    keep = {k: M[k] for k in ("leather", "rubber", "brass")}
    keep["leg_boot"] = M["boot"]
    C = cyber_materials(shell=((.070, .057, .090), (.150, .126, .178)), deep=((.018, .015, .024), (.044, .037, .056)), steel=((.130, .122, .142), (.255, .242, .275)), bronze=((.115, .066, .058), (.260, .160, .135)),
                        shine=(.52, .49, .55), oil=(.090, .028, .086), burnt=(.046, .008, .026), dust=(.082, .076, .072), dusty=.42, glow=(1.0, .060, .37), core=(1.0, .34, .66))
    keep.update(C)
    keep["cloth"] = material("Uniform", uniform, "cape")
    keep["lining"] = material("UniformInside", backing, "cape")
    keep["skin"] = material("Skin", skin, "soft")
    return keep


# ------------------------------------------------------------------ uniform ---
TW, TH_, TZ = 1.16, .66, .905                 # trunk pattern: width, height, lowest point
LW, LH, LZ = .54, .92, .055
SW, SH_H, ST = .46, .34, -.055


def _tear(d, x, y, ang, L, w, mouth=1.0):
    """Rip in the cloth: dark inside, pale threads still holding across it."""
    c, s = math.cos(rad(ang)), math.sin(rad(ang))
    u, v = (d.x - x) * c + (d.y - y) * s, (d.y - y) * c - (d.x - x) * s
    f = np.clip(1 - (u / (L / 2)) ** 2, 0, 1)
    wd = w * f ** .8 * (.72 + .20 * np.sin(u * 95 + x * 99) + .13 * np.sin(u * 420 + x * 31)) * mouth
    side = np.sign(v)                                                   # each lip frays in its own way
    sd = np.abs(v + .004 * np.sin(u * 60)) - wd + .00085 * np.sin(u * 1700 + side * 2 + x * 60) + .00060 * np.sin(u * 3900 + side)
    lean = u + v * .55 * np.sin(u * 70 + x * 40) + .0018 * np.sin(u * 260 + x * 7)       # a few crooked threads, never a ladder
    n = np.floor(lean / .0088)
    thr = (np.abs((lean / .0088) % 1 - .5 - .32 * np.sin(n * 7.7 + x * 50)) * .0088 < .00034) & (np.sin(n * 12.9 + x * 80) > .10)
    k = d.cov(sd, .0010) * (f > 0)
    d._mask("scuff", np.where(thr, .25, 1.0) * k)
    d.h -= (.0022 * k).astype(np.float32)
    lip = np.exp(-(np.maximum(sd, 0) / .0022) ** 2) * (f > 0) * (1 - k)
    d.h += (.0012 * lip).astype(np.float32)
    d._mask("cut", lip * .9)


def _seam(d, q, run, gap=.0040, twin=False):
    d.groove(q, .0008, .0010, .5)
    d.stitch(np.abs(q - gap), run, pitch=.0052, r=.0005, pucker=.0010)
    if twin:
        d.stitch(np.abs(q - gap - .0045), run, pitch=.0052, r=.0005)


def _pocket(d, x, y, w, h, flap=True):
    b = d.box(x, y, w, h, 0, .006)
    d.raise_(b, .0018, .0018)
    d.stitch(np.abs(b + .0035), d.x + d.y, pitch=.0052, r=.0005)
    if flap:
        f = np.maximum(d.box(x, y + h * .36, w * 1.05, h * .36, 0, .003), -(d.y - (y + h * .20) + np.abs(d.x - x) * .22))
        d.raise_(f, .0020, .0014)
        d.stitch(np.abs(f + .0032), d.x + d.y, pitch=.0052, r=.0005)
        d.bolt(x, y + h * .26, .0042)


def trunk_art(d):
    z = d.y + TH_ / 2 + TZ
    d.raise_(np.abs(d.x) - .021, .0020, .0014)                          # fly front over a heavy zip
    _seam(d, np.abs(np.abs(d.x) - .0215), z)
    tooth_ = np.maximum(np.abs(d.x) - .0042, np.abs((z / .0040) % 1 - .5) * .0040 - .0011)
    d.sink(np.abs(d.x) - .0062, .0014, .0008)
    d.raise_(tooth_, .0014, .0006)
    d.paint("cut", tooth_, .55)
    for s in (-1, 1):
        _seam(d, np.abs(d.x - s * (.150 + .10 * np.clip(z - 1.25, -.4, .4))), z, twin=True)
        _seam(d, np.abs(d.x - s * .40), z)
    q = np.abs(z - 1.424 - .10 * np.abs(d.x)) - .0125                    # coloured yoke band: once the ship's pride
    d.paint("accent", np.maximum(q, .023 - np.abs(d.x)), 1.0)
    d.groove(np.abs(q), .0008, .0008, .5)
    _pocket(d, -.220, 1.292 - TZ - TH_ / 2, .086, .096)
    y = 1.351 - TZ - TH_ / 2
    b = d.box(-.113, y, .070, .019, 0, .002)
    d.raise_(b, .0014, .0009)
    d.stitch(np.abs(b + .0018), d.x + d.y, pitch=.0044, r=.0004)
    d.text("DECK 09", -.113, y, .0100)
    _tear(d, -.066, 1.180 - TZ - TH_ / 2, 62, .120, .0085)
    _tear(d, -.300, 1.225 - TZ - TH_ / 2, -35, .095, .0070)
    _tear(d, .190, 1.120 - TZ - TH_ / 2, 74, .110, .0080)
    _tear(d, .330, 1.215 - TZ - TH_ / 2, 28, .080, .0060)
    _tear(d, -.360, 1.130 - TZ - TH_ / 2, 80, .090, .0070)
    d.stain(.06, 1.17 - TZ - TH_ / 2, .050, .9)
    d.stain(-.16, 1.11 - TZ - TH_ / 2, .036, .8)


def leg_art(d):
    z = d.y + LH / 2 + LZ
    s = d.flip
    for x, tw in ((.135, True), (-.135, False), (LW / 2 - .004, False)):
        _seam(d, np.abs(d.x - x), z, twin=tw)
    for a, b in ((.375, .585),):                                         # knee patch, quilted
        q = np.maximum(np.abs(d.x) - .072 - .012 * np.cos((z - .48) * 22), np.maximum(a - z, z - b))
        d.raise_(q, .0022, .0016)
        d.stitch(np.abs(q + .0036), d.x + z, pitch=.0052, r=.0005)
        rib = np.abs(((z / .020) % 1) - .5) * .020
        d.groove(np.maximum(rib, q + .008), .0011, .0012, .5)
    _pocket(d, .160, .705 - LZ - LH / 2, .105, .125)
    q = np.abs(d.x - .135) - .010
    d.paint("accent", np.maximum(q, .60 - z), .9)
    if s > 0:
        _tear(d, -.010, .462 - LZ - LH / 2, 12, .100, .0110)
        _tear(d, -.105, .690 - LZ - LH / 2, 60, .110, .0080)
        _tear(d, .060, .300 - LZ - LH / 2, -70, .090, .0060)
    else:
        _tear(d, .010, .660 - LZ - LH / 2, 82, .150, .0100)
        _tear(d, -.080, .575 - LZ - LH / 2, -55, .080, .0070)
    d.stain(-.04, .62 - LZ - LH / 2, .045, .9)


def sleeve_art(d):
    t = ST + (SH_H / 2 - d.y)
    for x in (.0, .165):
        _seam(d, np.abs(d.x - x), t, twin=x == 0)
    q = np.maximum(np.abs(d.x - .050) - .030, np.abs(t - .112) - .034)   # ship's patch on the shoulder
    if d.flip < 0:
        d.raise_(q, .0016, .0012)
        d.stitch(np.abs(q + .0028), d.x + t, pitch=.0046, r=.0005)
        d.paint("accent", np.abs(q + .0060) - .0010, .9)
        r = np.hypot(d.x - .050, t - .108)
        d.paint("decal", np.abs(r - .0165) - .0012)
        d.paint("decal", np.maximum(np.abs(d.x - .050) * 1.6 + np.abs(t - .108) - .0110, 0) - .0004)
        _tear(d, -.090, .02, 65, .080, .0070)
    else:
        _tear(d, .055, .015, 50, .095, .0090)


def suit(S, mats):
    """Trunk, sleeve stumps and trousers in one garment, creased by the cloth solver."""
    cans = {}
    if CANVASES.on:
        for key, W, H, art, flip in (("T", TW, TH_, trunk_art, 1), ("L", LW, LH, leg_art, 1), ("R", LW, LH, leg_art, -1), ("AL", SW, SH_H, sleeve_art, 1), ("AR", SW, SH_H, sleeve_art, -1)):
            def go(d, art=art, flip=flip):
                d.flip = flip
                art(d)
            cans[key] = CANVASES.flat(W, H, go)
    ax = unit(WR - SH)

    def dress(ob, P):
        me = ob.data
        lid = np.empty(len(me.vertices), np.float32)
        me.attributes["l_id"].data.foreach_get("value", lid)
        Q = P * vec(1, 1, 1)
        Q[:, 0] = np.abs(Q[:, 0])

        def around(limb, X, t, t0, t1, n=160):
            """Angle round a limb for many points at once, from a table of its frames."""
            fr = [limb.frame(t0 + (t1 - t0) * i / (n - 1)) for i in range(n)]
            k = np.clip(np.rint((t - t0) / (t1 - t0) * (n - 1)).astype(int), 0, n - 1)
            C, F, R = (np.array([f[m][:3] for f in fr])[k] for m in (0, 2, 3))
            return np.degrees(np.arctan2(np.sum((X - C) * R, 1), np.sum((X - C) * F, 1)))
        ta = np.clip((Q - SH) @ ax, ST, .32)
        tl = np.clip(P[:, 2], .07, .955)
        spot = np.stack([around(S["arm"], Q, ta, ST, .32) - 90, ta, around(S["leg"], Q, tl, .07, .955), tl, around(S["torso"], P, P[:, 2], .89, 1.55), P[:, 2], P[:, 0]], 1).tolist()
        if "Detail" in me.uv_layers:
            me.uv_layers.remove(me.uv_layers["Detail"])
        uv, cid = [], []
        for f in me.polygons:
            v = [spot[i] for i in f.vertices]
            z = int(round(float(np.median([lid[i] for i in f.vertices]))))
            left = sum(q[6] for q in v) > 0
            a = [(q[4], q[0], q[2])[z] for q in v]
            a = [(q + 180) % 360 - 180 for q in a]
            if max(a) - min(a) > 180:
                a = [q + 360 if q < 0 else q for q in a]
            key = ("T", "AL" if left else "AR", "L" if left else "R")[z]
            W, H = ((TW, TH_), (SW, SH_H), (LW, LH))[z]
            cid.append(cans[key])
            for g, q in zip(a, v):
                y = (q[5] - TZ, SH_H - (q[1] - ST), q[3] - LZ)[z]
                uv += CANVASES.pixel(g / 360 * W + W / 2, y, W, H)
        me.uv_layers.new(name="Detail").data.foreach_set("uv", uv)
        me.uv_layers.active = me.uv_layers["UVMap"]
        me.attributes.new("cid", "INT", "FACE").data.foreach_set("value", cid)

    def tight(t, z, P):
        r = (z == 1) * .5 * smooth(.055, .010, t)
        r = np.maximum(r, (z == 0) * np.maximum(smooth(1.47, 1.51, P[:, 2]), .85 * np.exp(-((P[:, 2] - 1.035) / .018) ** 2)))
        r = np.maximum(r, (z == 0) * .45 * smooth(1.26, 1.34, P[:, 2]))
        return np.maximum(r, (z == 2) * .8 * smooth(.15, .11, t))

    pipe = lambda x: np.abs(np.sin(x)) ** .7 - .55

    def folds(lc, P):
        """Slack cloth: hangs off the hump, bags over the belt and the boots, drags from crotch and knee."""
        a, t, z = np.arctan2(lc[:, 1], lc[:, 0]), lc[:, 2], lc[:, 3]
        s = np.sign(P[:, 0])
        env = lambda c, w: np.exp(-((t - c) / w) ** 2)
        wob = .5 * np.sin(a * 2 + t * 21 + s) + .3 * np.sin(a * 5 - t * 33)
        arm = .0050 * pipe(math.pi * (t * 11 + a * .42 * s) + wob) * smooth(.03, .08, t) + .0035 * pipe(a * 4.5 + wob * 1.4 + 2 * s) * smooth(.10, .17, t)
        leg = .0060 * pipe(math.pi * (t - .30) / .027 + .9 * np.cos(a + .4 * s) + .8 * wob) * smooth(.40, .33, t) * smooth(.14, .20, t)                     # stacked over the boot
        leg = leg + .0050 * pipe(math.pi * (t - .50) / .024 + 1.5 * np.cos(a) + .7 * wob) * env(.50, .050) * (.45 - .55 * np.cos(a))                        # behind the knee
        leg = leg + .0050 * pipe(math.pi * (t * 9 - np.abs(a) * .55) + wob) * smooth(.56, .62, t) * smooth(.93, .84, t)                                     # drag lines up the thigh
        leg = leg + .0040 * pipe(a * 3.5 + wob * 1.5) * smooth(.58, .66, t) * smooth(.90, .80, t) + .0070 * env(.265, .045) + .0050 * env(.60, .06)
        q = P[:, 2]
        body = .0050 * pipe(a * 6 + .8 * np.sin(q * 40) + .5 * np.sin(a * 3)) * smooth(1.18, 1.10, q) * smooth(1.045, 1.065, q) + .0110 * np.exp(-((q - 1.092) / .030) ** 2)      # bags over the belt
        body = body + .0045 * pipe(math.pi * (q * 12 + np.abs(a) * .9) + .6 * np.sin(a * 4 + 2)) * np.abs(lc[:, 1]) ** 2 * smooth(1.12, 1.18, q) * smooth(1.44, 1.36, q)
        body = body + .0040 * pipe(math.pi * (q * 15 - a * .8) + wob) * smooth(1.10, 1.16, q) * smooth(1.34, 1.24, q) * np.clip(lc[:, 0], 0, 1)
        chest = .0050 * pipe(math.pi * (q * 10 + a * 1.1) + 1.2 * np.sin(a * 3 + q * 14)) * smooth(1.26, 1.32, q) * smooth(1.49, 1.43, q) * np.clip(1.2 - np.abs(a - .15), 0, 1)
        return np.where(z == 1, 1.30 * arm, np.where(z == 2, 1.20 * leg, 1.35 * body + chest))

    C = dict(S, k=S["k"])
    return undersuit(C, mats, .0142, (("torso", .885, 1.52, 40, 48, False), ("hump", 1.245, 1.525, 14, 32, False), ("leg", .955, .115, 48, 32, False), ("leg", .955, TORN_LEG, 30, 32, "R"),
                                      ("arm", -.05, TORN_L, 14, 28, False), ("arm", -.05, TORN_R, 18, 28, "R"), ("lat", 0, .14, 10, 24, True), ("glute", 0, .13, 10, 20, True)),
                     "cloth", "Suit", grow=.17, folds=(-.009, .010), slide=.010, follow=.80, frames=26, bend=1.2, inner=.012, crisp=140, tight_at=tight, dress=dress if CANVASES.on else None, sculpt=folds)


def rags(L, seed, hem=.05, slits=12, reach=(.06, .24)):
    """Torn hem: > 0 where cloth is gone. Long uneven tatters with slits that wander up."""
    def fn(run, h):
        g = np.random.default_rng(seed)
        run, h = np.asarray(run, float), np.asarray(h, float)
        p = g.uniform(0, 6, 5)
        n = lambda f, k: np.abs(np.sin(run * f + p[k]))
        out = hem * (.14 + .46 * n(19, 0) ** 1.4 + .28 * n(47, 1) + .12 * n(141, 2)) - h
        for i in range(slits):
            c, d, w = (i + g.uniform(.2, .8)) / slits * L, g.uniform(*reach), g.uniform(.005, .012)
            out = np.maximum(out, np.where(h < d, w * np.clip(1 - h / d, 0, 1) ** .8 - np.abs(run - c - .006 * np.sin(h * 46 + c * 20)), -1))
        return out
    return fn


def plain_cloth(d):
    for k in ("first", "last"):
        if k in d.edge:
            q, run = d.edge[k]
            d.stitch(np.abs(q - .006), run, pitch=.0052, r=.0005)
    g = d.rng.uniform
    for _ in range(3):
        d.stain(g(-.4, .4) * d.w, g(-.3, .4) * d.t, g(.018, .040), .8)


def stump(Ms, limb, t0, t1, side, bone, seed, flare=.010, wave=.0045, a0=0, along_=1):
    """Ragged end of a torn sleeve or trouser leg."""
    nu, nv = 45, 13
    P = np.zeros((nv, nu, 3))
    g = np.random.default_rng(seed)
    ph = g.uniform(0, 6, 4)
    for j in range(nv):
        v = j / (nv - 1)
        t = t0 + (t1 - t0) * v
        for i in range(nu):
            u = a0 + 360 * i / (nu - 1)
            r = rad(u)
            off = .0050 + flare * v ** 1.3 + wave * (.3 + v) * (math.sin(3 * r + ph[0] + 2 * v) + .6 * math.sin(7 * r + ph[1] - 3 * v)) + .003 * math.sin(math.pi * v * 3 + 2 * math.sin(r + ph[2]))
            P[j, i] = limb.P(t, u) + limb.N(t, u) * max(.0030, off)
    P[:, -1] = P[:, 0]
    P[..., 0] *= side
    per = float(np.sum(np.linalg.norm(np.diff(P[nv // 2], axis=0), axis=1)))
    H = float(np.linalg.norm(P[-1, 0] - P[0, 0]))
    Q = np.stack(np.meshgrid(np.linspace(-per / 2, per / 2, nu), np.linspace(0, -H, nv)), -1)
    c = P.reshape(-1, 3).mean(0)
    cloth_panel(Ms, P, Q, plain_cloth, lambda p, v, a: {bone: 1.0}, "cloth", "lining", .0026, tuple(c), holes=rags(per, seed, H * .62, 7, (H * .25, H * .72)), settle=0)


def skirt(parts, S, Ms):
    """What is left of the jacket below the belt: open in front, in ribbons behind."""
    proxy = cloth_proxy(parts, .014, .004, .003)
    nu, nv = 73, 33
    length = soft((0, .165), (.10, .235), (.24, .290), (.42, .330), (.55, .275), (.72, .345), (.88, .250), (1, .150))
    us = np.linspace(26, 334, nu)
    top = [S["torso"].P(1.040, u) + S["torso"].N(1.040, u) * .009 for u in us]
    neck = float(np.sum(np.linalg.norm(np.diff(np.array(top), axis=0), axis=1)))
    Q = pattern(nv, nu, neck, .95, length)
    G = np.zeros((nv, nu, 3))
    for i, u in enumerate(us):
        o = S["torso"].N(1.040, u)
        o = unit(vec(o[0], o[1], 0))
        for j in range(nv):
            d = length(i / (nu - 1)) * j / (nv - 1)
            G[j, i] = top[i] + o * (.050 * float(smooth(0, .10, d)) + .20 * d + .014 * math.sin(i * .55) * min(1, d / .12)) - vec(0, 0, .95 * d)
    pins = np.zeros((nv, nu))
    pins[:] = .04
    pins[0], pins[1:3] = 1, .6
    P = hang_cloth(G, 34, 1.1, .5, pins, .012, .004)
    P = ease_cloth(P, proxy, .25, 4, .005, keep=2)
    discard(proxy)
    L = float(np.sum(np.linalg.norm(np.diff(Q[-1], axis=0), axis=1)))

    def art(d):
        for k in ("first", "last"):
            q, run = d.edge[k]
            d.raise_(q - .012, .0012, .0012)
            for c in (.004, .010):
                d.stitch(np.abs(q - c), run, pitch=.0052, r=.0005)
        for f in (-.30, 0, .30):
            _seam(d, np.abs(d.x - f * d.w * (.80 + .4 * np.clip(.1 - d.y, 0, 1))), d.y, twin=f == 0)
        q, run = d.edge["top"]
        d.paint("accent", np.abs(q - .150) - .009, .9)
        d.groove(np.abs(np.abs(q - .150) - .009), .0008, .0008, .5)
        for x, y, r in ((-.2, .02, .05), (.16, -.02, .06), (.02, .06, .035)):
            d.stain(x, y, r, .9)

    def weights(p, v, a):
        l = float(smooth(-.07, .07, p[0]))
        leg = .62 * float(smooth(.12, .75, v)) * (.35 + .65 * min(1, abs(p[0]) / .09))
        w = {PE: 1 - leg, "DEF-thigh.L": leg * l, "DEF-thigh.R": leg * (1 - l)}
        return {k: x for k, x in w.items() if x > .004}
    cloth_panel(Ms, P, Q, art, weights, "cloth", "lining", .0030, (0, .01, .9), holes=rags(L, 12, .085, 15, (.05, .22)), settle=0, rows=[*range(0, nv, 2)])
    log("jacket tails draped")


# ----------------------------------------------------------------- muscles ---
def muscles(S):
    A, L = S["arm"], S["shin"]
    U, E = L_UP, L_ARM
    m = []
    add = lambda path, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: m.append((path, r if callable(r) else belly(r, ends, peak), n, tw, lit))
    on_ = lambda s, tus, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: add(along(s, tus, r if callable(r) else belly(r, ends, peak)), r, n, tw, lit, ends, peak)
    for a, b, c, d, r in ((56, 46, 32, 20, .0265), (112, 110, 104, 95, .0260), (160, 154, 142, 130, .0250), (300, 310, 328, 345, .0250), (232, 240, 250, 262, .0250), (196, 195, 198, 204, .0215)):
        on_(A, [(U - .025, a), (U + .06, b), (U + .16, c), (E - .006, d)], r, 8, .20, .7, peak=.36)
    on_(L, [(.50, 155), (.41, 150), (.30, 166)], .032, 10, .14, .5, peak=.42)
    on_(L, [(.50, 205), (.40, 208), (.29, 194)], .033, 10, -.14, .5, peak=.42)
    on_(L, [(.35, 180), (.23, 180), (.13, 180), (.075, 180)], lambda f: .0170 - .003 * f, 7, .30)
    on_(L, [(.475, 36), (.37, 28), (.22, 12), (.11, 352)], .022, 8, .12, peak=.32)
    on_(L, [(.475, 88), (.35, 90), (.20, 108), (.11, 128)], .022, 8, .12, peak=.32)
    on_(L, [(.42, 250), (.29, 242), (.15, 218)], .022, 8, .12)
    on_(L, [(.46, 318), (.30, 314), (.13, 324)], .018, 7, .12)
    # neck: nothing human left in it
    add([vec(.046, -.054, 1.600), vec(.050, -.052, 1.545), vec(.066, -.040, 1.480)], .0190, 8, .3, .7, ends=.7)
    add([vec(.018, -.098, 1.560), vec(.022, -.092, 1.525), vec(.024, -.072, 1.470)], .0170, 7, .3, .7, ends=.7)
    add([vec(.024, -.020, 1.620), vec(.034, -.006, 1.560), vec(.044, .020, 1.500)], .0230, 8, .3, .4, ends=.7)
    add([vec(.006, -.080, 1.590), vec(.007, -.066, 1.535), vec(.008, -.050, 1.470)], .0230, 7, .2, 0, ends=.8)
    return m


# -------------------------------------------------------------------- mask ---
def mask_h(t, u):
    """The mask's features: a mourning face with an open, singing mouth."""
    g = lambda x, c, w: math.exp(-((x - c) / w) ** 2)
    a = abs(u)
    nose = (.0225 * g(t, .405, .066) + .0125 * float(smooth(.40, .47, t)) * float(smooth(.68, .58, t))) * g(a, 0, 9.5 - 3.5 * float(smooth(.42, .60, t)))
    wing = .0062 * g(t, .372, .030) * g(a, 11, 5.5)
    eye = -.0165 * g(t, .565 - .0011 * (a - 27), .062) * g(a, 27, 14.5)
    brow = .0115 * g(t, .700 - .0019 * a, .036) * float(smooth(3, 12, a)) * float(smooth(62, 44, a))
    cheek = .0095 * g(t, .425, .070) * g(a, 43, 15)
    fold_ = -.0045 * g(a, 17 + 60 * max(0, .36 - t), 3.4) * float(smooth(.38, .33, t)) * float(smooth(.12, .20, t))
    r = math.hypot((t - .205) / .068, a / 12.5)
    mouth = -.0120 * float(smooth(1.0, .50, r)) + .0060 * math.exp(-((r - 1.22) / .24) ** 2)
    chin = .0085 * g(t, .060, .050) * g(a, 0, 15)
    return nose + wing + eye + brow + cheek + fold_ + mouth + chin


def art_lamp(d):
    """Eye: a small burning point in a dark red lens."""
    q = np.hypot(d.x / d.w, d.y / d.t) * 2
    ringed = .5 + .5 * np.cos(q * 26)
    d.m["glow"] = np.clip(.16 + .10 * ringed + 1.0 * np.exp(-(q / .42) ** 2), 0, 1).astype(np.float32)
    d.m["accent"] = np.exp(-(q / .25) ** 2).astype(np.float32)


def head(M, S):
    H = S["head"]
    M.density = 1.30
    grid_tube(M, loft(H, .015, .990, 26, 28), "skin", HD)
    # the mask: one casting, its lower left corner broken away over the jaw
    lo = curve([(0, .30), (.07, .20), (.20, .085), (.36, .010), (.50, -.012), (.585, .004), (.615, .060), (.655, .048), (.690, .150), (.745, .165), (.775, .265), (.835, .255), (.900, .345), (1, .400)])
    hi_ = curve([(0, .64), (.15, .765), (.34, .835), (.5, .852), (.66, .835), (.85, .765), (1, .64)])
    U_ = 84
    M.fine = .84

    def art(d):
        art_shell(.0050, .0021, songs=[dict(pts=[(-.88, .22), (-.62, .02), (-.52, -.42)], lines=4, gap=.0040, notes=5, lit=1)])(d)
        crack(d, (.30, .90), -104, .128, .0021, 6)                      # forehead, through the eye, to the break
        crack(d, (.52, -.12), -60, .040, .0014, 3)
        crack(d, (-.30, .80), -70, .046, .0010, 2, .8)
        crack(d, (.10, -.60), 40, .030, .0011, 2)
        my = ((.205 - lo(.5)) / (hi_(.5) - lo(.5)) - .5) * d.t - .001        # where the mouth lies on the drawing
        oval = np.hypot(d.x / .0165, (d.y - my) / .0190) - 1
        d.paint("cut", oval * .012, .72, .0050)
        for k in range(5):                                               # slots of the mouth: it sings through them
            x = (k - 2) * .0062
            q = np.maximum(np.abs(d.x - x) - .0013, np.abs(d.y - my) - .0150 * math.sqrt(1 - (k - 2) ** 2 / 7.0))
            d.sink(q, .0022, .0008)
            d.paint("cut", q - .0006, .9)
            d.paint("glow", q + .0005, .42, .0012)
        d.text("2208", -.026, .064, .0088, 0)
    plate(M, H, (0, .85), (-U_, U_), .0050, .0072, "shell_f", HD, bev=.0024, step=.0088, lip=.004, T0=lo, T1=hi_, eb=(.34, .42, .5, .58, .66), h=lambda a, b: mask_h(lo(b) + (hi_(b) - lo(b)) * a, -U_ + 2 * U_ * b), art=art)
    # eyes: lamps set deep, drooping outward
    for s in (1, -1):
        t, u = .560, 27 * s
        p, n = H.P(t, u), H.N(t, u)
        x = unit(np.cross(UP_H, n)) * s
        x = unit(x - UP_H * .24)
        y = np.cross(n, x)
        c = p + n * .0030
        lathe(M, [(.0118, -.002), (.0118, .0072), (.0108, .0088), (.0096, .0088), (.0088, .0068), (.0088, .0030)], c, n, "deep_f", HD, 22, scale=(1.42, .98), ref=tuple(x), caps=(False, False))
        B = Ball(c - n * .0010, (.0085, .0150, .0098), out=tuple(n), up=tuple(x), side=tuple(y))
        plate(M, B, (-74, 74), (-74, 74), -.0010, .0014, "eye_f", HD, bev=.0006, step=.0060, lip=.0008, art=art_lamp)
    M.fine = 1.0
    # clamps that hold it on: a band round the skull, screwed down
    for t0, t1, w_, mat in ((.640, .600, .0175, "deep_f"), (.330, .300, .0140, "steel_f")):
        for s in (1, -1):
            if s > 0 and t0 < .5:
                continue
            plate(M, H, (t0 - .05, t0 + .05), (70, 181) if s > 0 else (-181, -70), .0010, .0052, mat, HD, bev=.0018, step=.0170, lip=.003, T0=[(0, (t0 if s > 0 else t1) - w_ / .47), (1, (t1 if s > 0 else t0) - w_ / .47)], T1=[(0, (t0 if s > 0 else t1) + w_ / .47), (1, (t1 if s > 0 else t0) + w_ / .47)], art=art_shell(0, .0018, more=lambda d: d.bolts(.0085, .0034)))
    for s, u in ((1, 78), (-1, -78), (1, 116), (-1, -116)):
        bolt(M, H, .632 - .0003 * abs(u - 70), u, .0062, .0068, "bronze_f", HD, False, 10)
    # crown implant: scalp opened and plated over
    plate(M, H, (.60, .97), (118, 246), .0010, .0066, "shell_f", HD, bev=.0024, step=.0135, lip=.004, T0=[(0, .74), (.2, .675), (.5, .660), (.8, .690), (1, .77)], T1=[(0, .90), (.3, .955), (.5, .965), (.8, .94), (1, .89)], h=lambda a, b: .004 * math.sin(math.pi * a), art=art_shell(.0046, .0021, songs=[dict(pts=[(-.6, -.3), (0, .2), (.6, -.3)], lines=3, gap=.0046, notes=5, lit=2)], cracks=[((.35, -.6), 130, .040, .0013, 3)]))
    for k in range(6):                                                  # the cut they closed with wire
        t, u = .735 + .034 * k, -52 - 9 * k
        p, x, y, n = on(H, t, u, .0005)
        e = x * .80 + y * .60
        tube(M, [p - e * .0085 - n * .004, p - e * .0080 + n * .0022, p + n * .0030, p + e * .0080 + n * .0022, p + e * .0085 - n * .004], .0011, "steel_f", HD, 5, 9)
    # ears: the crew headset still sits on the right, a gill on the left
    p, n = H.P(.47, -93), H.N(.47, -93)
    lathe(M, [(.0330, -.004), (.0345, .004), (.0345, .012), (.0320, .016), (.0320, .021), (.0290, .025), (.0200, .025), (.0185, .0225), (.0080, .0225), (.0065, .024)], p, n, "deep_f", HD, 24, scale=(1.0, .82), ref=tuple(UP_H))
    tube(M, [p + n * .014 + FACE * .020, p + n * .020 + FACE * .055 - UP_H * .030, p + n * .012 + FACE * .088 - UP_H * .058], lambda f: .0026 if f < .86 else .0050, "steel_f", HD, 7, 14)
    p, n = H.P(.47, 96), H.N(.47, 96)
    lathe(M, [(.0270, -.004), (.0290, .003), (.0290, .009), (.0250, .012), (.0225, .012), (.0210, .008), (.0150, .008), (.0135, .015), (.0060, .017)], p, n, "steel_f", HD, 20)
    lathe(M, [(.0222, .0095), (.0222, .0102), (.0152, .0102)], p, n, "light_f", HD, 20, wear=False, caps=(False, False))
    M.density = 1.0


# ------------------------------------------------------------------- grafts ---
def port(M, p, n, r, bone, mats=("deep", "steel"), lit=True, mirror=False, seg=13):
    """Socket screwed into the body for a feed hose."""
    a, b = mats
    lathe(M, [(r * 1.62, -.004), (r * 1.62, .004), (r * 1.46, .0070), (r * 1.22, .0070), (r * 1.18, .0050), (r * 1.06, .0050)], p, n, a, bone, seg, mirror, caps=(True, False))
    lathe(M, [(r * 1.20, .0040), (r * 1.30, .0110), (r * 1.30, .0200), (r * 1.12, .0235), (r * .96, .0235)], p, n, b, bone, seg, mirror, caps=(False, False))
    if lit:
        lathe(M, [(r * 1.44, .0072), (r * 1.44, .0079), (r * 1.24, .0079)], p, n, "light" + ("_f" if a.endswith("_f") else ""), bone, seg, mirror, wear=False, caps=(False, False))


def staples(M, s, tus, bone, half=.010, off=.004, mat="steel"):
    """Wire staples that pull cloth and skin against the metal."""
    for t, u, a in tus:
        p, x, y, n = on(s, t, u, off)
        d = x * math.cos(rad(a)) + y * math.sin(rad(a))
        tube(M, [p - d * half - n * .008, p - d * half * .92 + n * .0035, p + n * .0050, p + d * half * .92 + n * .0035, p + d * half - n * .008], .0016, mat, bone, 6, 12)


def art_collar(d):
    d.stitch(np.abs(d.rim - .0045), d.arc, pitch=.0052, r=.0005)
    d.paint("accent", np.abs(d.y - .004) - .0045, .9)
    d.stain(d.rng.uniform(-.3, .3) * d.w, 0, .022, .9)


def harness(M, suit_):
    """Two iron belts of hinged links hold the machine to its host."""
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons([v.co[:] for v in suit_.data.vertices], [p.vertices[:] for p in suit_.data.polygons])

    def links(d):
        k = np.abs(((d.y / .030) % 1) - .5) * .030
        d.groove(k - .0004, .0018, .0020)
        d.paint("trim", np.abs(k - .0030) - .0009, .8)
        for y in np.arange(-.30, .31, .030):
            for x in (-.0135, .0135):
                if abs(y) < d.t / 2 - .010:
                    d.bolt(x, y, .0034)
        d.scrapes(5)
    for s in (1, -1):
        pts = [(.070, .150, 1.500), (.098, .090, 1.560), (.112, .030, 1.570), (.110, -.040, 1.560), (.094, -.120, 1.480), (.076, -.160, 1.420), (.052, -.180, 1.372)]
        P, N = [], []
        for x, y, z in path_points([vec(*q) for q in pts], 15):
            loc, n, _, _ = T.find_nearest(Vector((x * s, y, z)))
            P.append(np.array(loc) + np.array(n) * .0045)
            N.append(np.array(n))
        for _ in range(3):
            P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
            N = [N[0]] + [unit(N[i - 1] + 2 * N[i] + N[i + 1]) for i in range(1, len(N) - 1)] + [N[-1]]
        P = [p + n * .0035 for p, n in zip(P, N)]
        strap(M, P, N, .044, .0085, "deep", CH, 34, art=links)


def torso_grafts(M, S):
    T, C = S["torso"], S["collar"]
    M.density = 1.10
    # the heart: a singing chamber let into the breastbone
    p, x, y, n = on(T, 1.352, 4, .006)
    n = unit(n + vec(0, 0, -.05))
    lathe(M, [(.0600, -.014), (.0600, .004), (.0575, .0085), (.0500, .0085), (.0480, .0060), (.0440, .0060), (.0440, .0130), (.0415, .0160), (.0360, .0160), (.0345, .0120)], p, n, "deep", CH, 32, caps=(True, False))
    B = Ball(p - n * .020, (.034, .036, .036), out=tuple(n), up=(0, 0, 1), side=(1, 0, 0))
    plate(M, B, (-80, 80), (-80, 80), -.0010, .0016, "eye", CH, bev=.0010, step=.0130, lip=.001, art=art_eye)
    for k in range(5):                                                  # bars like the ribs of a bellows
        q = (k - 2) * .0136
        w = math.sqrt(max(.0001, .0385 ** 2 - q * q))
        o = p + n * .0135 + vec(0, 0, q)
        X = unit(np.cross(vec(0, 0, 1), n))
        tube(M, [o - X * w, o - X * w * .5 + n * .0040, o + n * .0058, o + X * w * .5 + n * .0040, o + X * w], .0032, "steel", CH, 8, 10)
    # breast graft on the left: thick, cracked, bolted through the uniform
    big = lambda a, b: .0075 * math.sin(math.pi * a) * bump(b, .40, .30) + .006 * float(smooth(.55, 1, b)) * a
    plate(M, T, (1.25, 1.47), (14, 92), .0085, .0105, "shell", CH, bev=.0034, step=.0165, lip=.010, T0=[(0, 1.300), (.12, 1.282), (.30, 1.262), (.55, 1.240), (.72, 1.262), (1, 1.330)], T1=[(0, 1.420), (.2, 1.452), (.5, 1.470), (.8, 1.468), (1, 1.440)], U0=[(0, 24), (.35, 30), (.62, 28), (1, 12)], U1=[(0, 78), (.5, 88), (1, 70)], h=big,
          art=art_shell(.0074, .0028, songs=[dict(pts=[(-.70, .30), (-.10, .46), (.80, .10)], lines=5, gap=.0062, notes=8, lit=2, fan=1.3)], cracks=[((-.62, -.10), -15, .105, .0021, 6), ((.45, -.10), 60, .050, .0014, 3)], more=lambda d: d.bolts(.0165, .0052)))
    # sternum bridge and the smaller graft on the right ribs
    plate(M, T, (1.425, 1.500), (-34, 30), .0065, .0080, "deep", CH, bev=.0028, step=.0170, lip=.008, eb=(.5,), T0=[(0, 1.448), (.3, 1.424), (.5, 1.418), (.7, 1.424), (1, 1.440)], T1=[(0, 1.474), (.5, 1.484), (1, 1.480)], h=ridge(.004, .8), art=art_shell(.0054, .0024, lit=[[(-.5, .1), (0, -.18), (.5, .1)]], more=lambda d: d.bolts(.0125, .0042)))
    plate(M, T, (1.17, 1.30), (-104, -46), .0060, .0085, "shell", AB, bev=.0030, step=.0190, lip=.008, T0=[(0, 1.215), (.4, 1.176), (.75, 1.196), (1, 1.236)], T1=[(0, 1.302), (.45, 1.286), (.7, 1.306), (1, 1.272)], h=lambda a, b: .005 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_shell(.0060, .0026, cracks=[((.2, .5), -120, .060, .0016, 4)], slots=[(-.35, -.05, .034, .030, 4, 12)], more=lambda d: d.bolts(.0145, .0046)))
    for k in range(3):                                                  # bands of bare rib on the left side
        z = 1.222 - .036 * k
        plate(M, T, (z - .02, z + .02), (40 + 4 * k, 128 - 6 * k), .0070 - .0008 * k, .0075, ("deep", "shell", "deep")[k], AB if k < 1 else LO, bev=.0024, step=.0215, lip=.006, T0=[(0, z - .010), (.5, z - .004), (1, z + .018)], T1=[(0, z + .012), (.5, z + .022), (1, z + .044)], h=lambda a, b: .0045 * math.sin(math.pi * a), art=art_shell(.0044, .0022, more=lambda d: d.bolts(.0095, .0034)))
    plate(M, T, (1.09, 1.18), (-60, -8), .0100, .0080, "deep", LO, bev=.0028, step=.0200, lip=.007, T0=[(0, 1.112), (.4, 1.092), (.8, 1.104), (1, 1.126)], T1=[(0, 1.158), (.3, 1.176), (.7, 1.168), (1, 1.182)], h=lambda a, b: .004 * math.sin(math.pi * a), art=art_shell(.0056, .0025, songs=[dict(pts=[(-.7, .1), (0, -.15), (.7, .15)], lines=3, gap=.0056, notes=5, lit=1)], more=lambda d: d.bolts(.0130, .0044)))
    staples(M, T, [(1.262, 26, 80), (1.246, 40, 95), (1.300, 24, 10), (1.330, 27, 5), (1.312, -44, 0), (1.285, -43, 10), (1.300, -62, 85), (1.165, -78, 85), (1.180, -60, 60), (1.452, -36, 30)], CH)
    # collar of the uniform, ripped open down to the cables
    plate(M, C, (1.480, 1.530), (-172, -122), .0040, .0055, "cloth", CH, bev=.0020, step=.0170, lip=.004, back=True, T0=1.474, T1=[(0, 1.522), (.3, 1.532), (.55, 1.524), (.72, 1.530), (.84, 1.504), (.92, 1.510), (1, 1.486)], h=lambda a, b: .005 * math.sin(9 * b + 1) * a, art=art_collar)
    plate(M, C, (1.480, 1.530), (122, 172), .0040, .0055, "cloth", CH, bev=.0020, step=.0170, lip=.004, back=True, T0=1.474, T1=[(0, 1.486), (.10, 1.504), (.20, 1.498), (.34, 1.524), (.6, 1.532), (1, 1.524)], h=lambda a, b: .005 * math.sin(8 * b + 2) * a, art=art_collar)
    M.density = 1.0


PIPES = [(-.108, .205, .0125), (-.074, .268, .0140), (-.038, .232, .0150), (.002, .322, .0165), (.042, .385, .0175), (.082, .300, .0160), (.116, .226, .0135)]


def hump(M, S):
    """The machine on the back: a dark carapace, a rank of pipes, and the hoses that feed on their host."""
    c = vec(0, .110, 1.392)
    B = Ball(c, (.128, .150, .176), out=(0, 1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.25)
    M.density = 1.05
    grid = [[c + vec(math.cos(2 * math.pi * j / 26) * .158 * r, math.sin(2 * math.pi * j / 26) * .112 * r, z) for j in range(26)] for r, z in ((.42, -.150), (.72, -.122), (.90, -.076), (.98, -.020), (.98, .036), (.88, .084), (.66, .118), (.38, .134))]
    grid_tube(M, grid, "deep", CH)
    # keel: vertebrae with light between them, down to the belt
    for k in range(6):
        t = 52 - 23 * k
        plate(M, B, (t - 14, t + 12), (-17 + k * .8, 17 - k * .8), .0050, .0095, ("shell", "deep")[k % 2], CH, bev=.0028, step=.0170, lip=.006, eb=(.5,), T0=[(0, t - 9), (.5, t - 16), (1, t - 9)], T1=[(0, t + 10), (.5, t + 6), (1, t + 10)], h=ridge(.0120, .7), art=art_shell(.0046, .0023))
        seam(M, B, [(t - 11, -15), (t - 15.5, 0), (t - 11, 15)], .0110, .0016, "light", CH, n=11)
    T = S["torso"]
    for k in range(4):
        z = 1.232 - .044 * k
        q = 13.5 - k
        plate(M, T, (z - .04, z), (180 - q, 180 + q), .0110 - .001 * k, .0080, ("deep", "shell")[k % 2], AB if k < 1 else LO if k < 3 else PE, bev=.0024, step=.0175, lip=.006, eb=(.5,), T0=[(0, z - .026), (.5, z - .050), (1, z - .026)], T1=[(0, z), (.5, z - .012), (1, z)], h=ridge(.0085, .7), art=art_shell(.0040, .0021))
        seam(M, T, [(z - .032, 180 - q + 2), (z - .047, 180), (z - .032, 180 + q - 2)], .0140, .0014, "light", LO, n=9)
    # side shells: overlapping, heavier on the left
    for s, n_ in ((1, 3), (-1, 2)):
        for k in range(n_):
            u0, u1 = 15 + 15 * k, 52 + 14 * k
            r = (u0, u1) if s > 0 else (-u1, -u0)
            f = (lambda q: q) if s > 0 else (lambda q: [(1 - b, v) for b, v in q][::-1])
            plate(M, B, (-52, 50), r, .0065 + .0060 * (n_ - 1 - k), .0095, ("shell", "deep", "shell")[k], CH, bev=.0032, step=.0205, lip=.010, back=True, T0=f([(0, -58 + 8 * k), (.5, -50 + 10 * k), (1, -22 + 8 * k)]), T1=f([(0, 44 - 5 * k), (.6, 52 - 7 * k), (1, 24 - 6 * k)]),
                  h=lambda a, b, s=s: .008 * math.sin(math.pi * a) * bump(b if s > 0 else 1 - b, .75, .25), art=lambda d, s=s, k=k: art_shell(.0066, .0027, songs=[dict(pts=[(-.2 * s, -.80), (.25 * s, -.05), (-.1 * s, .78)], lines=4, gap=.0060, notes=6, lit=2)] if k == 0 else (), cracks=[((.1, .2), -80, .080, .0018, 5)] if k == 0 and s > 0 else [((0, -.2), 70, .050, .0014, 3)] if k == 1 else (), more=(lambda d: d.bolts(.0150, .0050)) if k else None)(d))
    # the pipes
    for i, (x, L, r) in enumerate(PIPES):
        o = vec(x, .126 - .35 * abs(x - .01) ** 1.2, 1.455)
        d = unit(vec(x * .85, .20, 1))
        f = -Y_ * -1.0                                                   # mouths face backwards
        prof = [(r * .55, -.010), (r * .60, .010), (r * 1.02, .046), (r * 1.18, .049), (r * 1.18, .056), (r, .059)]
        lathe(M, prof + [(r, .064)], o, d, "bronze", CH, 16, caps=(True, False))
        lathe(M, [(r, .064), (r, L - .012), (r * 1.13, L - .009), (r * 1.13, L - .002), (r * 1.04, L), (r * .84, L), (r * .84, L - .030)], o, d, "shell" if i % 2 else "steel", CH, 18, caps=(False, True))
        m = o + d * .088 + unit(f - d * float(f @ d)) * r * .80          # the lip where it speaks
        y = d
        n = unit(f - d * float(f @ d))
        X = unit(np.cross(y, n))
        box(M, (m, X, y, n), (r * 1.25, r * 1.05, .0080), "light", CH, .0014, 1)
        box(M, (m + y * r * .95 + n * .0015, X, y, n), (r * 1.55, .0068, .0095), "steel", CH, .0016, 2)
        box(M, (m - y * r * .80 + n * .0010, X, y, n), (r * 1.50, .0060, .0088), "steel", CH, .0016, 2)
    # clasp across the rank
    pts = [vec(x, .126 - .35 * abs(x - .01) ** 1.2, 1.455) + unit(vec(x * .85, .20, 1)) * .150 + vec(0, r + .004, 0) for x, L, r in PIPES]
    strap(M, [pts[0] + vec(-.016, -.014, 0), *pts, pts[-1] + vec(.016, -.014, 0)], [vec(-.8, .6, 0)] + [unit(vec(x, 1, 0)) for x, _, _ in PIPES] + [vec(.8, .6, 0)], .0180, .0052, "deep", CH, 22, art=art_shell(.0036, .0018))


def hoses(M, S):
    """Thick feed lines from the machine into neck, arms, ribs and hip."""
    A, T, H = S["arm"], S["torso"], S["head"]
    M.density = .95
    mix = lambda a, b, e0, e1: (lambda f: {a: 1.0} if f <= e0 else {b: 1.0} if f >= e1 else {a: 1 - float(smooth(e0, e1, f)), b: float(smooth(e0, e1, f))})
    X = vec(-1, 1, 1)
    # into the arms: three on the left, two on the right
    for s, runs in ((1, ((1.452, .128, .085, 150, .125, .0150, .30), (1.405, .150, .150, 162, .150, .0130, 0), (1.352, .150, .214, 172, .160, .0120, .45))), (-1, ((1.446, .128, .110, 146, .120, .0150, .35), (1.385, .150, .200, 158, .150, .0135, 0)))):
        for z, x, t, u, lift, r, lit in runs:
            q, n = A.P(t, u), A.N(t, u)
            P = [vec(x * .80, .150, z), vec(x * 1.30, .185, z + .045), vec((x * 1.3 + q[0]) / 2 + .02, .150, (z + q[2]) / 2 + .070), q + n * .052 + vec(0, .01, .016), q + n * .012]
            sd = [p if s > 0 else p * X for p in P]
            b = UB if s > 0 else _flip(UB)
            cable(M, sd, r, "hose", CH, 10, .0084, 1.25, weights=mix(CH, b, .38, .80), light=lit, gap=.0165)
            port(M, (q if s > 0 else q * X) + (n if s > 0 else n * X) * .004, n if s > 0 else n * X, r, b)
            o = vec(x * .80, .150, z) if s > 0 else vec(x * .80, .150, z) * X
            port(M, o - vec(.012 * s, .010, 0), unit(vec(.45 * s, .85, .15)), r, CH, lit=False)
    # up into the skull
    for x, r, lit, b in ((.030, .0125, .40, .026), (-.034, .0135, 0, .030), (-.002, .0110, .30, .000)):
        q, n = H.P(.52, 180 - x * 700), H.N(.52, 180 - x * 700)
        P = [vec(x * 1.5, .120, 1.500), vec(x * 1.9, .120, 1.580), vec(x * 1.5, .070, 1.655), q + n * .034 + vec(0, 0, .006), q + n * .006]
        w = lambda f: {CH: 1.0} if f < .2 else {HD: 1.0} if f > .8 else {CH: 1 - float(smooth(.2, .55, f)), NK: float(smooth(.2, .55, f)) * (1 - float(smooth(.5, .8, f))), HD: float(smooth(.5, .8, f))}
        cable(M, P, r, "hose", CH, 10, .0084, 1.25, weights=lambda f: {k: v for k, v in w(f).items() if v > .004}, light=lit, gap=.0160)
        port(M, q + n * .002, n, r, HD, lit=x > 0)
    # round the ribs into the heart, and down to the hip
    for s, u, z, r, lit in ((1, 34, 1.250, .0135, 0), (-1, -22, 1.262, .0145, .55)):
        q, n = T.P(z, u), T.N(z, u)
        e = T.P(1.330, 4 + s * 15) + T.N(1.330, 4 + s * 15) * .014
        P = [T.P(1.300, s * 142) + T.N(1.300, s * 142) * .030, T.P(1.215, s * 112) + T.N(1.215, s * 112) * .030, T.P(1.180, s * 72) + T.N(1.180, s * 72) * .031, q + n * .034, e]
        cable(M, P, r, "hose", CH, 10, .0084, 1.25, weights=lambda f: {CH: 1.0} if f < .12 or f > .88 else {CH: 1 - .5 * math.sin(math.pi * (f - .12) / .76), AB: .5 * math.sin(math.pi * (f - .12) / .76)}, light=lit, gap=.0165)
    q, n = S["leg"].P(.900, 122), S["leg"].N(.900, 122)
    P = [vec(.068, .150, 1.312), vec(.100, .172, 1.235), T.P(1.120, 138) + T.N(1.120, 138) * .040, T.P(1.010, 118) + T.N(1.010, 118) * .046, q + n * .046 + vec(0, 0, .030), q + n * .010]
    cable(M, P, .0135, "hose", CH, 10, .0084, 1.25, weights=lambda f: {AB: 1.0} if f < .15 else {k: v for k, v in {AB: max(0, 1 - f / .5), PE: max(0, 1 - abs(f - .5) / .38), TH: float(smooth(.62, .92, f))}.items() if v > .004}, light=.35, gap=.0165)
    port(M, q + n * .004, n, .0135, TH)
    M.density = 1.0


# ---------------------------------------------------------------- shoulders ---
def pauldrons(M, S):
    c = SH + vec(.004, .000, .006)
    P, A = Ball(c, (.098, .110, .098), n=2.15), S["arm"]
    kw = dict(back=True, lip=.009)
    bolts_ = lambda i, r: (lambda d: d.bolts(i, r))
    # left: three slabs, the top one split
    w = [(0, 8), (.35, 50), (1, 62)]
    plate(M, A, (.060, .165), (24, 156), .0120, .0080, "deep", UB, bev=.0030, step=.0190, T0=[(0, .108), (.30, .128), (.5, .150), (.70, .128), (1, .108)], T1=.058, U0=[(a, 90 - x) for a, x in w], U1=[(a, 90 + x) for a, x in w], h=ridge(.006, .6), art=art_shell(.0056, .0025, more=bolts_(.0130, .0044)), **kw)
    w = [(0, 14), (.25, 52), (.65, 64), (1, 54)]
    plate(M, P, (-14, 52), (-64, 64), .0100, .0088, "shell", UB, bev=.0032, step=.0190, T0=[(0, 6), (.30, -8), (.52, -18), (.74, -8), (1, 6)], U0=flipu(w), U1=w, h=lambda a, b: .008 * math.sin(math.pi * b) * (1 - a), art=art_shell(.0062, .0027, cracks=[((-.5, .1), 10, .050, .0014, 3)], more=bolts_(.0145, .0048)), **kw)
    w = [(0, 26), (.24, 60), (.62, 64), (1, 36)]
    plate(M, P, (14, 128), (-66, 66), .0165, .0125, "shell", UB, bev=.0040, step=.0170, T0=[(0, 34), (.26, 20), (.48, 12), (.56, 24), (.78, 16), (1, 36)], U0=flipu(w), U1=w, h=lambda a, b: .013 * math.sin(math.pi * a) * math.sin(math.pi * b) + .010 * max(0.0, 1 - a / .4) ** 1.5,
          art=art_shell(.0080, .0031, songs=[dict(pts=[(-.80, .12), (-.20, -.20), (.25, .12), (.62, .70)], lines=5, gap=.0064, notes=8, lit=2, fan=.8)], cracks=[((.10, -.84), 78, .120, .0024, 7), ((-.62, .40), -40, .046, .0013, 3)], more=bolts_(.0190, .0062)), **kw)
    seam(M, P, [(20, -48), (6, -24), (-2, 2), (6, 28), (20, 50)], .0165, .0018, "light", UB, n=21)
    # right: one plate pinned over the torn sleeve
    w = [(0, 16), (.30, 44), (.70, 50), (1, 28)]
    P2 = Ball(c + vec(-.002, .000, -.006), (.086, .097, .088), n=2.1)
    plate(M, P2, (4, 104), (-50, 50), .0070, .0095, "shell", UB, bev=.0034, step=.0185, mirror="R", T0=[(0, 24), (.30, 4), (.55, -4), (.80, 10), (1, 28)], U0=flipu(w), U1=w, h=lambda a, b: .008 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_shell(.0068, .0028, cracks=[((-.2, .3), -70, .070, .0017, 4)], more=bolts_(.0160, .0052)), **kw)
    for t, u, a in ((.075, 48, 20), (.098, 72, 0), (.104, 98, -10), (.092, 124, -25)):
        p, x, y, n = on(A, t, u, .006)
        d = x * math.sin(rad(a)) + y * math.cos(rad(a))
        tube(M, [p - d * .011 - n * .008, p - d * .010 + n * .004, p + n * .0056, p + d * .010 + n * .004, p + d * .011 - n * .008], .0017, "steel", UB, 6, 12, mirror="R")


# --------------------------------------------------------------------- arms ---
def arms(W, S):
    """Forearms made for lifting hatches: cable muscle, thick guards, a ram on the outer side."""
    A, K = S["arm"], S["bare"]
    U, E = L_UP, L_ARM
    M = W
    grid_tube(M, loft(K, .10, .30, 16, 26), "skin", UB)                 # what still belongs to the crew member
    for mir, z0 in ((False, U - .052), ("R", U - .020)):                # iron cuffs where the arm ends and the machine begins
        plate(M, A, (z0, z0 + .034), (-179.5, 179.5), .0010, .0090, "steel_f", UB, bev=.0028, step=.0200, lip=.005, mirror=mir, art=art_shell(.0052, .0024, more=lambda d: [d.bolt(x, 0, .0048) for x in np.arange(-.15, .16, .05)]))
        if mir is False:
            plate(M, A, (z0 - .018, z0 + .006), (-179.5, 179.5), -.0050, .0072, "deep_f", UB, bev=.0022, step=.0230, lip=.004, art=art_shell(0, .0020))
    # elbow: a hinge drum through the joint, cop behind
    e = vec(*arm_c(U)) + vec(0, .002, 0)
    ax = unit(WR - EL)
    side = unit(np.cross(ax, Y_))
    side = side if side[0] > 0 else -side
    for s in (1, -1):
        lathe(M, [(.0330, -.030), (.0330, .008), (.0300, .0120), (.0230, .0120), (.0215, .0090), (.0120, .0090), (.0105, .0130), (.004, .0140)], e + side * .046 * s, side * s, "steel_f", FB, 22, True)
        lathe(M, [(.0226, .0096), (.0226, .0104), (.0124, .0104)], e + side * .046 * s, side * s, "light_f", FB, 22, True, wear=False, caps=(False, False))
    B = Ball(e, (.066, .062, .058), out=tuple(unit(Y_ * .9 + vec(.2, 0, .1))), up=tuple(-ax), side=tuple(np.cross(unit(Y_ * .9 + vec(.2, 0, .1)), -ax)))
    w = [(0, 12), (.30, 42), (.55, 50), (.78, 38), (1, 10)]
    plate(M, B, (-70, 66), (-52, 52), .0010, .0090, "deep_f", FB, bev=.0030, step=.0185, lip=.007, mirror=True, back=True, U0=flipu(w), U1=w, h=lambda a, b: .010 * max(0, 1 - abs(2 * b - 1) / .5) * math.sin(math.pi * a), art=art_shell(.0056, .0026))
    # guards: outer slab, inner slab, knuckle-side splint
    w = [(0, 26), (.25, 54), (.65, 62), (1, 46)]
    plate(M, A, (U + .036, E - .020), (26, 158), .0050, .0095, "shell_f", FB, bev=.0034, step=.0180, lip=.008, mirror=True, sided=True, T0=[(0, E - .040), (.5, E - .014), (1, E - .040)], T1=[(0, U + .052), (.5, U + .030), (1, U + .052)], U0=[(a, 92 - x) for a, x in w], U1=[(a, 92 + x) for a, x in w], h=lambda a, b: .010 * max(0.0, 1 - abs(2 * b - 1) / .7) * (1 - .4 * a),
          art=lambda d: art_shell(.0068, .0028, songs=[dict(pts=[(-.64 * d.side, .82), (-.40 * d.side, .10), (-.16 * d.side, -.74)], lines=4, gap=.0056, notes=6, lit=2)], cracks=[((.35, .35), -95, .085, .0020, 5)] if d.side > 0 else [((.25, -.45), 80, .060, .0016, 4)], more=lambda d: d.bolts(.0155, .0050))(d))
    plate(M, A, (U + .046, E - .040), (-140, -18), .0030, .0078, "deep_f", FB, bev=.0028, step=.0220, lip=.007, mirror=True, T0=[(0, E - .066), (.5, E - .040), (1, E - .062)], T1=[(0, U + .066), (.5, U + .040), (1, U + .058)], h=ridge(.005, .8), art=art_shell(.0056, .0025, slots=[(0, -.35, .040, .040, 5, 0)], more=lambda d: d.bolts(.0130, .0044)))
    for k, (u0, u1) in enumerate(((-12, 24), (164, 206))):
        plate(M, A, (U + .070, E - .050), (u0, u1), .0018, .0060, "steel_f", FB, bev=.0022, step=.0230, lip=.005, mirror=True, art=art_shell(.0040, .0020, grooves=[[(0, -.8), (0, .8)]]))
    # ram: cylinder on the forearm, rod to the back of the wrist
    n = unit(A.N(U + .12, 92) - ax * float(A.N(U + .12, 92) @ ax))
    y = np.cross(ax, n)
    for s in (1, -1):
        o = EL + ax * .030 + n * .080 + y * .021 * s
        lathe(M, [(.0070, -.012), (.0120, -.008), (.0120, .002), (.0098, .005), (.0098, .092), (.0124, .095), (.0124, .108), (.0090, .112)], o, ax, "deep_f", FB, 14, True)
        lathe(M, [(.0052, .108), (.0052, .182), (.0088, .184), (.0088, .200), (.0050, .204)], o, ax, "steel_f", FB, 12, True, caps=(False, True))
        lathe(M, [(.0104, .012), (.0104, .020)], o, ax, "light_f", FB, 14, True, wear=False, caps=(False, False))
    for s_, wd in ((.030, .050), (.216, .046)):
        box(M, (EL + ax * (s_ + .002) + n * .070, y, ax, n), (wd + .020, .020, .020), "steel_f", FB, .0034, 2, mirror=True)
    for k in range(5):                                                  # wrist scales
        u = 18 + 72 * k
        plate(M, A, (E - .044, E + .012), (u - 34, u + 34), .0085 - .0014 * (k % 2), .0064, "deep_f" if k % 2 else "shell_f", FB, bev=.0024, step=.0230, lip=.005, mirror=True, T0=[(0, E - .026), (.5, E - .046), (1, E - .026)], T1=[(0, E - .002), (.5, E + .010), (1, E - .002)], h=ridge(.003, .7), art=art_shell(.0042, .0021))


def claws(M, mats):
    """Hands three sizes too large: plated fingers, knuckle drums, long hooked talons."""
    q = HK
    M.density = 1.40
    palm = gloves(M, mats, .0106)
    w = [(0, 14), (.30, 40), (.80, 50), (1, 40)]
    plate(M, palm, (.000, .092 * q), (38, 142), .0030, .0085, "shell_f", HB, bev=.0030, step=.0175, lip=.007, mirror=True, sided=True, eb=(.5,), U0=[(a, 90 - x) for a, x in w], U1=[(a, 90 + x) for a, x in w], T0=[(0, .014), (.5, -.010), (1, .014)], h=ridge(.0065, .8),
          art=lambda d: art_shell(.0056, .0025, lit=[[(0, -.46), (0, .22)]], grooves=[[(-.45, -.6), (-.40, .8)], [(.45, -.6), (.40, .8)]], cracks=[((-.45, .2), -60, .050, .0014, 3)] if d.side > 0 else (), more=lambda d: d.bolts(.0125, .0042))(d))
    for nm, J in fingers():
        th = nm == "thumb"
        r = q * (.0128 if th else (.0100 if nm == "f_pinky" else .0112))
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            want = -PALM_N if not th else vec(.35, -.55, .5)
            up = unit(want - d * np.dot(want, d))
            sd = np.cross(d, up)
            bn = "DEF-%s.0%d.L" % (nm, k + 1)
            if k or not th:                                             # knuckle drum through every joint
                lathe(M, [(r * .55, -r * 1.16), (r * .86, -r * 1.10), (r * .86, r * 1.10), (r * .55, r * 1.16)], a + up * r * .16, sd, "deep_f", bn, 10, True)
            if k < 2:
                f0, f1 = (.30, .94) if k == 0 and not th else (.16, .94)
                fl = Limb([(f, tuple(a + (b - a) * (f0 + (f1 - f0) * f)), r * z, r * z, r * z, 2.3) for f, z in ((0, 1.04), (.6, 1.0), (1, .96))], front=tuple(up))
                plate(M, fl, (0, 1), (-92, 92), .0006, .0048, "deep_f" if k else "shell_f", bn, bev=.0020, step=.0165, lip=.003, mirror=True, U0=[(0, -70), (.30, -92), (1, -58)], U1=[(0, 70), (.30, 92), (1, 58)], h=ridge(.0034, .8), art=art_shell(.0034 if k == 0 else 0, .0018))
            else:
                L = np.linalg.norm(b - a) * 2.20
                horn(M, [(0, tuple(a + d * L * .02 + up * r * .22), r * .90, r * .98, r * .90), (.30, tuple(a + d * L * .34 + up * r * .42), r * .80, r * .92, r * .76), (.68, tuple(a + d * L * .72 + up * r * .16), r * .46, r * .54, r * .46), (1, tuple(a + d * L * 1.02 - up * r * 1.05), r * .05, r * .07, r * .07)],
                     "steel_f", bn, 12, 11, True, front=tuple(up), sharp=1.65)
    M.density = 1.0


# -------------------------------------------------------------------- belt ---
def belt(M, S):
    T = S["torso"]
    ring = [(1.036, u) for u in range(0, 361, 20)]
    surf_strap(M, T, ring, .0130, .040, .0050, "leather", PE, 60, art=art_strap)
    p, x, y, n = on(T, 1.036, 0, .0190)
    buckle(M, (p, x, y, n), .056, .050, PE)
    for u in (-62, -88):
        p, x, y, n = on(T, 1.012, u, .0170)
        pouch(M, (p, x, y, n), .062, .070, .030, PE)
    # tag that nobody took away: crew card on a clip
    p, x, y, n = on(T, .985, 34, .0260)
    tube(M, [p + y * .046 - n * .006, p + y * .040 + n * .004, p + y * .034 + n * .002], .0018, "steel", PE, 6, 8)
    r = unit(y + x * .16)
    X = unit(np.cross(r, n))
    X = X if X @ x > 0 else -X

    def card(d):
        d.paint("trim", d.rim - .0022, .9)
        d.box(0, 0, .01, .01)
        b = d.box(-.010, -.004, .017, .022, 0, .002)
        d.sink(b, .0006)
        d.paint("cut", b, .75)
        d.text("ID 2208", 0, .0165, .0062)
        for k in range(3):
            d.paint("decal", d.box(.0115, .004 - .0052 * k, .016 - .004 * (k == 2), .0016), .9)
    plate(M, Flat((p - r * .002, X, r, n)), (-.030, .030), (-.021, .021), 0, .0034, "steel", PE, bev=.0012, step=.03, lip=.002, art=card, back=True)
    # iron girdle let into the back of the belt, carrying the machine's weight
    for s in (1, -1):
        u0, u1 = (118, 168) if s > 0 else (-168, -118)
        plate(M, T, (1.000, 1.078), (u0, u1), .0200, .0078, "deep", PE, bev=.0028, step=.0215, lip=.008, back=True, T0=[(0, 1.020), (.5, 1.000), (1, 1.012)] if s > 0 else [(0, 1.012), (.5, 1.000), (1, 1.020)], T1=[(0, 1.064), (1, 1.084)] if s > 0 else [(0, 1.084), (1, 1.064)], art=art_shell(.0054, .0025, more=lambda d: d.bolts(.0125, .0042)))


# --------------------------------------------------------------------- legs ---
def legs(M, S):
    L, N_ = S["leg"], S["shin"]
    # left thigh: a brace strapped over the trousers
    for z in (.800, .690):
        surf_strap(M, L, [(z + .006 * math.sin(rad(u)), u) for u in range(0, 361, 24)], .0110, .026, .0042, "leather", TH, 40, art=art_strap)
    w = [(0, 26), (.3, 40), (.8, 44), (1, 30)]
    plate(M, L, (.655, .850), (26, 118), .0125, .0088, "shell", TH, bev=.0032, step=.0220, lip=.009, back=True, U0=[(a, 74 - x) for a, x in w], U1=[(a, 74 + x) for a, x in w], T0=[(0, .676), (.5, .648), (1, .672)], T1=[(0, .838), (.5, .858), (1, .836)], h=lambda a, b: .008 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_shell(.0066, .0028, songs=[dict(pts=[(.50, .72), (.30, .0), (.42, -.70)], lines=3, gap=.0060, notes=5, lit=1)], cracks=[((-.35, .30), -90, .085, .0018, 5)], more=lambda d: d.bolts(.0155, .0050)))
    # right leg: knee joint and shin are machine
    K = Ball(vec(.115, .000, .500), (.070, .080, .064), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.1)
    R = dict(mirror="R")
    w = [(0, 22), (.26, 48), (.50, 58), (.74, 48), (1, 20)]
    plate(M, K, (-66, 62), (-58, 58), .0040, .0095, "shell", SHN, bev=.0032, step=.0185, lip=.008, back=True, U0=flipu(w), U1=w, h=lambda a, b: .011 * max(0.0, 1 - abs(2 * b - 1) / .6) * math.sin(math.pi * a), art=art_shell(.0064, .0028, cracks=[((.1, .4), -110, .060, .0017, 4)], more=lambda d: d.bolts(.0140, .0046)), **R)
    for s in (1, -1):
        p = vec(.115 + .066 * s, .002, .498)
        lathe(M, [(.0320, -.022), (.0320, .006), (.0290, .0100), (.0225, .0100), (.0210, .0070), (.0110, .0070), (.0095, .0110), (.003, .0120)], p, vec(s, 0, 0), "steel", SHN, 22, "R")
        lathe(M, [(.0221, .0076), (.0221, .0084), (.0114, .0084)], p, vec(s, 0, 0), "light", SHN, 22, "R", wear=False, caps=(False, False))
    w = [(0, 24), (.22, 50), (.60, 62), (.88, 54), (1, 30)]
    plate(M, N_, (.140, .452), (-64, 64), .0030, .0098, "shell", SHN, bev=.0034, step=.0225, lip=.010, eb=(.5,), U0=flipu(w), U1=w, h=lambda a, b: .012 * max(0.0, 1 - abs(2 * b - 1)) * (.5 + .5 * a), art=art_shell(.0070, .0029, songs=[dict(pts=[(.55, .60), (.44, .0), (.24, -.76)], lines=3, gap=.0058, notes=5, lit=1)], cracks=[((-.35, .20), -80, .090, .0020, 5)], more=lambda d: d.bolts(.0160, .0052)), **R)
    for u0, u1 in ((78, 166), (194, 282)):
        plate(M, N_, (.215, .425), (u0, u1), .0016, .0080, "deep", SHN, bev=.0028, step=.0245, lip=.008, T0=[(0, .262), (.5, .214), (1, .250)] if u0 < 180 else [(0, .250), (.5, .214), (1, .262)], T1=[(0, .414), (.5, .432), (1, .392)] if u0 < 180 else [(0, .392), (.5, .432), (1, .414)], h=lambda a, b: .004 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_shell(.0056, .0025, slots=[(0, .25, .034, .034, 4, 0)]), **R)
    o, d = vec(.186, .034, .175), unit(vec(-.010, -.018, .300))         # ram beside the shin
    lathe(M, [(.0070, -.012), (.0115, -.008), (.0115, .004), (.0092, .007), (.0092, .150), (.0118, .153), (.0118, .166), (.0085, .170)], o, d, "deep", SHN, 14, "R")
    lathe(M, [(.0050, .166), (.0050, .262), (.0090, .265), (.0090, .286), (.0050, .290)], o, d, "steel", SHN, 12, "R", caps=(False, True))
    box(M, (vec(.170, .032, .182), vec(1, 0, 0), vec(0, 1, 0), vec(0, 0, 1)), (.052, .026, .024), "steel", SHN, .0036, 2, mirror="R")
    box(M, (vec(.166, .014, .452), vec(1, 0, 0), vec(0, 1, 0), vec(0, 0, 1)), (.046, .024, .022), "steel", SHN, .0036, 2, mirror="R")


def feet(M, S, mats):
    """Left: the boot they were issued. Right: an iron clamp of a foot."""
    B = Mesh()
    grid_tube(B, loft(S["boot"], -.092, .202, 26, 26), "leg_boot", "x")
    grid_tube(B, loft(S["ank"], .055, .222, 14, 26, .004), "leg_boot", "x")
    ob = fuse(B, mats, .0108, 3)
    absorb(M, ob, "leg_boot", bone_weights([(SHN, vec(.120, .008, .36), vec(.126, .014, .140)), (FT, vec(.126, .014, .105), vec(.131, -.100, .034)), (TO, vec(.131, -.112, .034), vec(.131, -.20, .034))], 7, .004), False)
    A, Fo = S["ank"], S["boot"]
    # boot: toe cap, laces, cuff
    plate(M, Fo, (.118, .204), (-100, 100), .0006, .0040, "leather", TO, bev=.0018, step=.0180, lip=.004, T0=[(0, .128), (.5, .112), (1, .128)], T1=.198, art=art_leather)
    surf_strap(M, A, [(.212, u) for u in range(0, 361, 24)], .0050, .030, .0050, "leather", SHN, 40, art=art_leather)
    for k in range(6):
        s_, a, b = (Fo, .058 - .026 * k, .036 - .026 * k) if k < 3 else (A, .118 + .026 * (k - 3), .138 + .026 * (k - 3))
        for f in (1, -1):
            P = [s_.P(a + (b - a) * q, f * (24 - 48 * q)) + s_.N(a + (b - a) * q, f * (24 - 48 * q)) * (.0042 + .0016 * math.sin(math.pi * q) * (f > 0)) for q in (0, .25, .5, .75, 1)]
            tube(M, P, .0021, "leather", FT if k < 3 else SHN, 6, 8)
            bolt(M, s_, a, f * 26, .0022, .0040, "brass", FT if k < 3 else SHN, False, 8)
    lone_sole(M)
    # clamp foot
    F_, R = S["foot"], dict(mirror="R")
    grid_tube(M, loft(F_, -.086, .183, 20, 22), "deep", FT, mirror="R")
    grid_tube(M, loft(S["shin"], .050, .150, 6, 22, -.002), "deep", FT, mirror="R")
    iron_sole(M)
    for k in range(3):
        a, w = -.004 + k * .034, 66 + 6 * k
        plate(M, F_, (a, a + .048), (-w, w), .0070 - .0016 * k, .0080, ("deep", "shell", "deep")[k], FT, bev=.0026, step=.0200, lip=.006, eb=(.5,), T0=[(0, a - .008), (.5, a + .004), (1, a - .008)], T1=[(0, a + .030), (.5, a + .056), (1, a + .030)], h=ridge(.0060, .8), art=art_shell(.0048, .0023), **R)
    plate(M, F_, (.092, .180), (-100, 100), .0024, .0100, "shell", TO, bev=.0034, step=.0185, lip=.007, eb=(.5,), T0=[(0, .088), (.5, .104), (1, .088)], T1=[(0, .160), (.5, .180), (1, .160)], h=ridge(.0070, .9), art=art_shell(.0064, .0028, cracks=[((.3, .4), -100, .040, .0014, 3)], more=lambda d: d.bolts(.0140, .0046)), **R)
    plate(M, F_, (-.086, -.010), (-120, 120), .0020, .0090, "deep", FT, bev=.0030, step=.0210, lip=.006, T0=-.082, T1=[(0, .010), (.5, -.034), (1, .010)], art=art_shell(.0056, .0026, slots=[(-.42, .1, .016, .024, 3, 0), (.42, .1, .016, .024, 3, 0)]), **R)
    for k in range(3):
        x = .131 + (k - 1) * .036
        y0 = -.166 - (.010 if k == 1 else 0)
        horn(M, [(0, (x, y0, .032), .0160, .0190, .0200), (.40, (x + (k - 1) * .003, y0 - .030, .029), .0150, .0165, .0190), (.75, (x + (k - 1) * .005, y0 - .056, .019), .0095, .0100, .0125), (1, (x + (k - 1) * .006, y0 - .076, .006), .0014, .0018, .0032)], "steel", TO, 12, 9, "R", front=(0, -.25, 1), sharp=1.7)
    for u in (90, 270):
        p, x, y, n = on(S["shin"], .100, u, .002)
        lathe(M, [(.0230, -.008), (.0230, .006), (.0200, .0095), (.0140, .0095), (.0120, .0070), (.0080, .0070), (.0070, .0110), (.002, .0120)], p, n, "steel", FT, 18, "R")
        lathe(M, [(.0138, .0074), (.0138, .0081), (.0122, .0081)], p, n, "light", FT, 18, "R", wear=False, caps=(False, False))


def lone_sole(M):
    """Lug sole of one worn boot (left foot only)."""
    X = Mesh()
    sole(X, FT, TO, 1.04)
    half = [i for i, p in enumerate(X.v) if p[0] > 0]
    mp = {i: n for n, i in enumerate(half)}
    fs = [k for k, f in enumerate(X.f) if all(i in mp for i in f)]
    M.add([X.v[i] for i in half], [[mp[i] for i in X.f[k]] for k in fs], [X.uv[k] for k in fs], "rubber", [X.w[i] for i in half], None, False)


def iron_sole(M):
    prof = [(-.092, .018), (-.078, .037), (-.040, .046), (.020, .046), (.070, .052), (.125, .058), (.165, .054), (.190, .036)]
    ts = [p[0] for p in prof]
    rings, n = [], 22
    for i in range(n):
        t = ts[0] + (ts[-1] - ts[0]) * (.5 - .5 * math.cos(math.pi * i / (n - 1)))
        w = float(hermite(ts, [p[1] for p in prof], t))
        lo, b, m, z1 = .010 * float(smooth(.150, .190, t)) + .011 * bump(t, .020, .026), .0030, .0285, .036
        g = [(-w + b, lo), (-w, lo + b), (-w, m), (-w + .0022, m + .0012), (-w + .0022, m + .0026), (-w, m + .0038), (-w + .0012, z1), (-w + .008, z1 + .001),
             (w - .008, z1 + .001), (w - .0012, z1), (w, m + .0038), (w - .0022, m + .0026), (w - .0022, m + .0012), (w, m), (w, lo + b), (w - b, lo)]
        rings.append([vec(.131 + a, -t, z) for a, z in g])
    grid_tube(M, rings, "deep", FT, (True, True), wear=[0.0] * n, mirror="R")


# ------------------------------------------------------------------- build ---
def stoop(P, bow=22, nod=-10, reach=-33):
    """Hunch the finished body: the back curls forward from the belt, the head tips up again and the arms hang ahead of the chest."""
    P = np.array(P, float)
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    arm = smooth(-.020, .060, x - np.interp(z, (.60, 1.00, 1.20, 1.35, 1.46, 1.60), (.36, .275, .240, .205, .185, .185)))
    head = smooth(1.475, 1.555, z) * smooth(.135, .095, y) * smooth(.160, .115, x)
    turn = lambda q, a, o: np.stack([o[0] + (q[:, 0] - o[0]) * np.cos(a) - (q[:, 1] - o[1]) * np.sin(a), o[1] + (q[:, 0] - o[0]) * np.sin(a) + (q[:, 1] - o[1]) * np.cos(a)], 1)
    hs = np.linspace(.94, 1.44, 101)                                      # the curled spine, step by step
    ang = np.radians(bow) * smooth(.94, 1.44, hs)
    cy, cz = .02 - np.concatenate([[0], np.cumsum(np.sin(ang[1:]) * .005)]), .94 + np.concatenate([[0], np.cumsum(np.cos(ang[1:]) * .005)])
    ze = np.clip(z + (1.44 - z) * arm, .94, 1.44)
    a, oy, oz = np.interp(ze, hs, ang), np.interp(ze, hs, cy), np.interp(ze, hs, cz)
    v, w = y - .02, z - ze
    Q = np.stack([oy + v * np.cos(a) - w * np.sin(a), oz + v * np.sin(a) + w * np.cos(a)], 1)
    top = lambda q: (cy[-1] + (q[1] - .02) * math.cos(ang[-1]) - (q[2] - 1.44) * math.sin(ang[-1]), cz[-1] + (q[1] - .02) * math.sin(ang[-1]) + (q[2] - 1.44) * math.cos(ang[-1]))
    Q = turn(Q, np.radians(reach) * arm, top(SH))
    Q = turn(Q, np.radians(nod) * head, top((0, -.010, 1.505)))
    P[:, 1:] = np.where((z < .94)[:, None] & (arm < 1e-6)[:, None], P[:, 1:], Q)
    return P


def build_thrall():
    new_scene("Thrall")
    CANVASES.reset()
    mats = thrall_materials()
    S = surfaces()
    cloth_lo, cloth_hi = suit(S, mats)
    inner = [(S["shin"], .520, .080, -.018, 20, True), (S["arm"], L_UP - .030, L_ARM + .014, -.016, 18, True), (S["torso"], 1.455, 1.625, -.020, 18, False)]
    sinew, sinew_hi = cable_body(muscles(S), inner, mats, voxel=.0140)
    X, Y, W, R0, R1 = Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
    head(W, S)
    arms(W, S)
    claws(W, mats)
    torso_grafts(X, S)
    harness(X, cloth_lo)
    hump(X, S)
    pauldrons(X, S)
    hoses(X, S)
    belt(Y, S)
    legs(Y, S)
    feet(Y, S, mats)
    stump((R0, R1), S["arm"], TORN_L - .034, TORN_L + .034, 1, UB, 3, .010)
    stump((R0, R1), S["arm"], TORN_R - .036, TORN_R + .022, -1, _flip(UB), 8, .007)
    stump((R0, R1), S["leg"], TORN_LEG + .080, TORN_LEG - .045, -1, _flip(TH), 21, .014, .0060)
    skirt([cloth_lo], S, (R0, R1))
    up, lo, fi, r0, r1 = X.build("Torso", mats), Y.build("Legs", mats), W.build("Fine", mats), R0.build("Rags", mats), R1.build("Rags_detail", mats)
    log("grafts modelled")
    sets = {"thrall_armour": [(up["hard"], None), (lo["hard"], None)], "thrall_focus": [(fi["fine"], None)],
            "thrall_flesh": [(sinew, sinew_hi), (fi["soft"], None), (lo["soft"], None)], "thrall_cloth": [(cloth_lo, cloth_hi), (r0["cape"], r1["cape"]), (up["cape"], None)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    left = [o.name for q in (up, lo, fi, r0, r1) for o in q.values() if o not in every]
    assert not left, "parts left out of the texture sets: %s" % left
    CANVASES.finish(every, mats.values())
    J = soldier_joints(**{"spine": ((0, .014, .97), (0, .016, 1.06)), "spine.001": ((0, .016, 1.06), (0, .026, 1.18)), "spine.002": ((0, .026, 1.18), (0, .034, 1.30)), "spine.003": ((0, .034, 1.30), (0, .000, 1.495)),
                          "spine.004": ((0, .000, 1.495), (0, -.028, 1.535)), "spine.005": ((0, -.028, 1.535), (0, -.060, 1.580)), "spine.006": ((0, -.060, 1.580), (0, -.128, 1.755)), "shoulder.L": ((.020, -.016, 1.450), (.190, -.006, 1.466))})
    for o in every:
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        o.data.vertices.foreach_set("co", stoop(co.reshape(-1, 3)).ravel())
        o.data.update()
    J = {n: tuple(stoop([p, q])) for n, (p, q) in J.items()}
    joints, extra = scale_up(every, J, [], SIZE)
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Thrall", joints, extra)
    skin_suit(sinew, rig)
    skin_suit(cloth_lo, rig)
    return dict(rig=rig, sets=sets, mats=mats, cull=("Rags",), folds=("Rags",), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_thrall(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
