# ============================================================================
#  DATA CORE  (id: data_core)   0.40 m tall, a lit crystal in a gold-toothed frame
#  Bones: core, crystal (spins), ring_top, ring_bottom (turn), cap (lifts to let the crystal out).
# ============================================================================
ID = "data_core"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
ZOOM, RES = 2.0, 3000
B0, B1, T0, T1 = .0, .092, .308, .400                                     # base and cap; the crystal stands between
UPR = .0500                                                               # how far out the four posts stand


def contact_ring(M, S, z, r, n, bone, h=.0135, w=.0052, out=1):
    """Gold teeth all the way round."""
    au = S.mat("steel")
    for i in range(n):
        a = 2 * math.pi * i / n
        e = X_ * math.cos(a) + Y_ * math.sin(a)
        box(M, (e * r + Z_ * z, np.cross(Z_, e), Z_, e), (w, h, .0030), au, bone, .0007, 1)


def swirl(d):
    """Light turning inside the crystal: ribbons that rise, thin out and split."""
    u, v = d.x / d.w + .5, d.y / d.t + .5
    a = u * 2 * math.pi
    g = np.zeros_like(u)
    for k, (turns, ph, wd, st) in enumerate(((1.6, .3, .055, 1.0), (1.6, 2.5, .030, .75), (-1.1, 4.1, .035, .55), (2.6, 1.2, .016, .60), (-2.2, 5.3, .014, .50))):
        c = (a - 2 * math.pi * turns * v - ph + .35 * np.sin(v * 9 + k * 1.7) + .15 * np.sin(v * 23 + k)) % (2 * math.pi)
        c = np.minimum(c, 2 * math.pi - c) / (2 * math.pi)
        w = wd * (.55 + .45 * np.sin(v * math.pi * (1.5 + .4 * k) + k))
        g = np.maximum(g, st * np.exp(-(c / np.maximum(w, .004)) ** 2))
    n = .5 + .5 * np.sin(a * 3 + v * 17) * np.sin(a * 5 - v * 31)
    g = np.clip(g * (.72 + .40 * n) + .10 + .10 * n, 0, 1)
    end = np.clip(np.minimum(v, 1 - v) / .06, 0, 1)
    d.m["cut"] = np.clip(1 - g * 1.4, 0, .9).astype(np.float32)
    d.m["glow"] = (g * (.55 + .45 * end)).astype(np.float32)
    g2 = d.rng.uniform
    for _ in range(46):                                                       # motes
        d.paint("glow", np.hypot(d.x - g2(-.5, .5) * d.w, d.y - g2(-.46, .46) * d.t) - g2(.0004, .0011), 1.0)


def core(M, S, glasses):
    g, dk, au, li, wh = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light"), S.mat("enamel")
    O = vec(0, 0, 0)
    L = lambda prof, m, b="core", seg=40, **k: lathe(M, prof, O, Z_, m, b, seg, **k)
    # --- foot and base
    L([(.0400, 0), (.0520, .0004), (.0545, .0030), (.0545, .0100), (.0520, .0125), (.0480, .0135)], g)
    L([(.0470, .0130), (.0470, .0190)], dk, caps=(False, False))
    L([(.0480, .0185), (.0560, .0195), (.0585, .0220), (.0585, .0480), (.0560, .0505), (.0520, .0515), (.0500, .0530)], wh, caps=(False, False))
    L([(.0500, .0528), (.0500, .0700)], dk, caps=(False, False))
    L([(.0505, .0690), (.0560, .0700), (.0575, .0715), (.0575, .0790), (.0550, .0815), (.0440, .0880), (.0400, .0920), (.0355, .0920), (.0340, .0890), (.0004, .0880)], g, caps=(False, True))
    contact_ring(M, S, .0615, .0512, 28, "core")
    # --- cap: the same, upside down
    L([(.0004, .3120), (.0340, .3110), (.0355, .3080), (.0400, .3080), (.0440, .3120), (.0550, .3185), (.0575, .3210), (.0575, .3285), (.0560, .3300), (.0505, .3310)], g, "cap", caps=(True, False))
    L([(.0500, .3300), (.0500, .3472)], dk, "cap", caps=(False, False))
    contact_ring(M, S, .3385, .0512, 28, "cap")
    L([(.0500, .3470), (.0520, .3485), (.0560, .3495), (.0585, .3520), (.0585, .3720), (.0560, .3745), (.0500, .3760), (.0470, .3765)], wh, "cap", caps=(False, False))
    L([(.0470, .3760), (.0470, .3790), (.0440, .3810), (.0300, .3830), (.0290, .3860), (.0004, .3860)], g, "cap", caps=(False, True))
    # plugs into the wall: gold pins in a socket
    L([(.0300, .3825), (.0300, .3990), (.0275, .4000), (.0262, .3990), (.0258, .3880)], g, "cap", caps=(False, False))
    L([(.0110, .3855), (.0110, .3960), (.0095, .3975), (.0004, .3975)], dk, "cap", 20)
    for i in range(10):
        a = 2 * math.pi * i / 10
        lathe(M, [(.0022, 0), (.0022, .0085), (.0015, .0100), (.0002, .0102)], vec(math.cos(a) * .0186, math.sin(a) * .0186, .3858), Z_, au, "cap", 10)
    L([(.0060, .3974), (.0060, .3984), (.0040, .3990), (.0002, .3990)], li, "cap", 16, wear=False)
    # --- turning collars with engraved scale
    for z, b, s in ((.0350, "ring_bottom", 1), (.3620, "ring_top", -1)):
        L([(.0584, z - .0085), (.0612, z - .0078), (.0618, z - .0060), (.0618, z + .0060), (.0612, z + .0078), (.0584, z + .0085)], g, b, 48, caps=(False, False))
        for i in range(24):
            a = 2 * math.pi * i / 24
            e = X_ * math.cos(a) + Y_ * math.sin(a)
            box(M, (e * .0620 + Z_ * z, np.cross(Z_, e), Z_, e), (.0030 if i % 6 else .0070, .0105, .0022), au if i % 6 == 0 else dk, b, .0006, 1)
    # --- light under the crystal, both ends
    for z, s, b in ((.0890, 1, "core"), (.3110, -1, "cap")):
        lathe(M, [(.0338, .0002), (.0338, .0012), (.0300, .0018), (.0004, .0018)], vec(0, 0, z), Z_ * s, li, b, 32, wear=False)
        for i in range(8):                                                    # claws that hold it
            a = 2 * math.pi * (i + .5) / 8
            e = X_ * math.cos(a) + Y_ * math.sin(a)
            tube(M, [e * .0385 + Z_ * (z + s * .0010), e * .0372 + Z_ * (z + s * .0080), e * .0335 + Z_ * (z + s * .0170), e * .0312 + Z_ * (z + s * .0225)], lambda k: .0026 * (1 - .55 * k), au, b, 8, 12)
    # --- the crystal: eight-sided, bevelled ends, carrying the swirl on its inner column
    cz0, cz1, cr = .0960, .3040, .0205
    n = 40
    P = [[(vec(math.cos(2 * math.pi * j / n) * cr, math.sin(2 * math.pi * j / n) * cr, cz0 + (cz1 - cz0) * i / 10)) for j in range(n)] for i in range(11)]
    per, hh = 2 * math.pi * cr, cz1 - cz0
    can = CANVASES.flat(per, hh, swirl)
    V, F, uv, px = [p for r in P for p in r], [], [], []
    for i in range(10):
        for j in range(n):
            f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            F.append([a * n + b % n for a, b in f])
            uv.append([(per * b / n, hh * a / 10) for a, b in f])
            px.append([CANVASES.pixel(per * b / n, hh * a / 10, per, hh) for a, b in f])
    M.add(V, F, uv, dk, "crystal", None, False, ((can, can), px))
    L([(cr, cz0), (cr * .6, cz0 - .003), (.0004, cz0 - .004)], li, "crystal", n, wear=False, caps=(False, False))
    L([(cr, cz1), (cr * .6, cz1 + .003), (.0004, cz1 + .004)], li, "crystal", n, wear=False, caps=(False, False))
    side = [(math.cos(math.pi / 8 + math.pi / 4 * i), math.sin(math.pi / 8 + math.pi / 4 * i)) for i in range(8)]
    rings = [(.0190, .0925), (.0310, .1060), (.0310, .2940), (.0190, .3075)]
    for (r0, z0), (r1, z1) in zip(rings, rings[1:]):                          # clear facets
        for i in range(8):
            (a, b), (c, e) = side[i], side[(i + 1) % 8]
            glasses.append(([vec(a * r0, b * r0, z0), vec(c * r0, e * r0, z0), vec(c * r1, e * r1, z1), vec(a * r1, b * r1, z1)], "crystal"))
    # --- four posts with engraved labels
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        e = X_ * math.cos(a) + Y_ * math.sin(a)
        t = np.cross(Z_, e)
        extrude(M, S, [(-.0085, .066), (.0085, .066), (.0085, .098), (.0052, .112), (.0052, .288), (.0085, .302), (.0085, .334), (-.0085, .334), (-.0085, .302), (-.0052, .288), (-.0052, .112), (-.0085, .098)], e * (UPR - .0005), t, Z_, .0085, "gun", "core", .0014, 2)
        for z in (.086, .314):
            lathe(M, [(.0040, 0), (.0040, .0014), (.0032, .0022), (.0018, .0022), (.0016, .0008), (.0002, .0008)], e * (UPR + .0078) + Z_ * z, e, au, "core", 14)

        def label(d, i=i):
            d.groove(np.abs(d.rim - .0011), .0004, .0004)
            d.text(("DC 0417", "ARK LOG", "DO NOT OPEN", "CRADLE")[i], 0, 0, .0044, 90, "cut", .13)
            for s in (1, -1):
                d.paint("trim", d.box(0, s * d.t * .43, .0034, .0040), 1.0)
        face(M, S, e * (UPR + .0078) + Z_ * .200, t, Z_, .0080, .140, "gun", label, .0010, bone="core", bev=.0004, step=.012, lip=.001)
        tube(M, [e * (UPR - .0012) + t * .0072 + Z_ * z for z in (.100, .15, .25, .300)], .0011, li, "core", 8, 12)          # hairline of light down one edge


CORE_BONES = [("core", None, (0, 0), (0, .10)), ("cap", "core", (0, .308), (0, .400)), ("crystal", "core", (0, .096), (0, .300)), ("ring_bottom", "core", (0, .025), (0, .045)), ("ring_top", "cap", (0, .352), (0, .372))]


def build_data_core():
    return build_gun("Data Core", core, CORE_BONES, paint=((.72, .73, .74), (.62, .63, .645)), glow=(.06, .66, .95), mark=(.06, .065, .075), primer=(.42, .43, .44), wear=-.06, grime=.30, matte=.24, steel=((.110, .115, .128), (.170, .176, .192)), dark=((.020, .022, .027), (.044, .048, .056)),
                     brass=((.52, .305, .090), (.72, .455, .165), (.95, .72, .38)), chip=((.30, .30, .31), (.55, .55, .56)), streak=(0.0, (.1, .1, .1)))


if __name__ == "__main__":
    finish(build_data_core(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
