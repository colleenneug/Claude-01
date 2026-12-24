# ============================================================================
#  AMMO CRATE  (id: ammo_crate)   0.98 m wide, lid open, twelve lit cells
#  Bones: crate, lid (turns on its hinge), cell_1 ... cell_12 (lift out one by one).
# ============================================================================
ID = "ammo_crate"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
ZOOM = 1.0                                                               # big enough to paint at its real size
RES = 1300                                                                # pixels per metre for the carving
CR, LD = "crate", "lid"
HW, HD, Z0, Z1 = .455, .265, .055, .580                                    # half width, half depth, floor, rim
OPEN = 108


def ammo_mark(d, cx, cy, s, name="decal"):
    """Stencil: three rounds standing side by side in a broken ring."""
    x, y = d.x - cx, d.y - cy
    for i, k in ((-1, .82), (0, 1.0), (1, .82)):
        u, v = x - i * s * .34, y + s * .06
        body = np.maximum(np.abs(u) - s * .125, np.abs(v + s * .10) - s * .34 * k)
        tip = np.maximum(np.hypot(u / .80, (v - s * (.34 * k - .10)) / 1.9) - s * .156, s * (.34 * k - .10) - v)
        gap = np.abs(v - s * (.34 * k - .13)) - s * .025
        base = np.abs(v + s * .33) - s * .022
        d.paint(name, np.maximum(np.minimum(body, tip), -np.minimum(gap, base)))
    r = np.abs(np.hypot(x, y) - s * .80) - s * .050
    brk = np.minimum(np.abs(x) - s * .10, np.abs(y) - s * .10)
    d.paint(name, np.maximum(r, -brk))


def cell(M, S, x, f, i):
    """Power cell for any gun: a lit glass core between two caps, with a bail to pull it out by."""
    b = "cell_%d" % (i + 1)
    g, dk, br, li = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light")
    z, r = .338, .0560
    p = at(x, f, z)
    lathe(M, [(r * .80, 0), (r * .96, .004), (r, .012), (r, .050), (r * .94, .058), (r * .86, .062)], p, Z_, dk, b, 16)
    lathe(M, [(r * .80, .058), (r * .80, .205)], p, Z_, li, b, 16, wear=False, caps=(False, False))
    for h in (.092, .128, .164):
        lathe(M, [(r * .80, h), (r * .92, h + .002), (r * .92, h + .010), (r * .80, h + .012)], p, Z_, dk, b, 16, caps=(False, False))
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        e = X_ * math.cos(a) + Y_ * math.sin(a)
        box(M, (p + Z_ * .132 + e * r * .90, np.cross(Z_, e), Z_, e), (.012, .150, .009), g, b, .002, 1)
    lathe(M, [(r * .82, .200), (r * .98, .203), (r, .210), (r, .238), (r * .93, .247), (r * .62, .250), (r * .58, .244), (r * .40, .244), (r * .36, .250), (r * .30, .252), (r * .02, .252)], p, Z_, g, b, 16)
    lathe(M, [(r * .70, .2490), (r * .78, .2512), (r * .84, .2490)], p, Z_, li, b, 16, wear=False, caps=(False, False))
    lathe(M, [(r * .24, .252), (r * .24, .2550), (r * .18, .2562), (r * .02, .2562)], p, Z_, li, b, 16, wear=False)
    s = .038
    tube(M, [p + X_ * -s + Z_ * .246, p + X_ * -s * .98 + Z_ * .266, p + X_ * -s * .60 + Z_ * .282, p + X_ * s * .60 + Z_ * .282, p + X_ * s * .98 + Z_ * .266, p + X_ * s + Z_ * .246], .0042, br, b, 8, 14)
    for q in (-s, s):
        lathe(M, [(.0085, .244), (.0085, .253), (.0060, .255), (.0002, .255)], p + X_ * q, Z_, dk, b, 8)


def latch(M, S, x, f, z, n, bone=CR):
    """Over-centre catch: plate, lever and hook."""
    g, br = S.mat("gun"), S.mat("steel")
    e = Y_ * -n
    r = np.cross(Z_, e)
    c = at(x, f, z)
    box(M, (c + e * .006, r, Z_, e), (.070, .110, .012), g, bone, .0030, 2)
    box(M, (c + e * .016 - Z_ * .012, r, Z_, e), (.044, .064, .012), br, bone, .0030, 2)
    box(M, (c + e * .023 - Z_ * .034, r, Z_, e), (.050, .016, .008), br, bone, .0025, 2)
    lathe(M, [(.0065, -.030), (.0080, -.028), (.0080, .028), (.0065, .030)], c + e * .014 + Z_ * .026, r, br, bone, 14)
    for s in (-1, 1):
        lathe(M, [(.0052, 0), (.0052, .003), (.0040, .0042), (.0003, .0042)], c + e * .012 + r * s * .027 - Z_ * .046, e, br, bone, 12)


def corner(M, S, x, f, z0, z1, bone=CR):
    """Cast corner guard that wraps three faces, bolted through."""
    g, br = S.mat("gun"), S.mat("steel")
    sx, sf = (1 if x > 0 else -1), (1 if f > 0 else -1)
    t, w = .014, .080
    for za, zb in ((z0, z0 + .085), (z1 - .085, z1)):
        zc, h = (za + zb) / 2, zb - za
        up = za > .2
        pts = [(0, 0), (w, 0), (w, h * .52), (w * .60, h), (0, h)] if not up else [(0, h), (0, 0), (w * .60, 0), (w, h * .48), (w, h)]
        for a, n, o in ((-X_ * sx, -Y_ * sf, at(x + sx * t, f + sf * .0005, za)), (Y_ * sf, X_ * sx, at(x + sx * .0005, f + sf * t, za))):
            d = np.cross(a, Z_)
            k = t if np.dot(d, n) > 0 else -t
            extrude(M, S, pts, o, a, Z_, k, "gun", bone, .0032)
            for q in (.30, .74):
                hexbolt_(M, o + a * w * .56 * (1.0 if q < .5 else .72) + Z_ * h * (q if not up else 1 - q) + n * t, n, .0080, .0070, br, bone)


def hexbolt_(M, p, ax, r, h, mat, bone):
    lathe(M, [(r * 1.35, 0), (r * 1.35, h * .22), (r * 1.22, h * .32)], p, ax, mat, bone, 10)
    lathe(M, [(r, h * .30), (r, h * .86), (r * .84, h), (r * .04, h)], p, ax, mat, bone, 6)


def carry(M, S, x, n, z=.36):
    """Folding side handle with a rubber grip."""
    g, br = S.mat("gun"), S.mat("steel")
    e = X_ * n
    box(M, (at(x, 0, z) + e * .005, Y_, Z_, e), (.260, .100, .010), g, CR, .003, 2)
    for s in (-1, 1):
        box(M, (at(x, s * .092, z + .016) + e * .020, Y_, Z_, e), (.034, .040, .030), g, CR, .005, 2)
        lathe(M, [(.0070, -.022), (.0085, -.020), (.0085, .020), (.0070, .022)], at(x, s * .092, z + .016) + e * .024, Y_, br, CR, 14)
    P = [at(x, s * q, z + h) + e * o for s, q, h, o in ((-1, .080, .016, .024), (-1, .080, -.012, .040), (-1, .068, -.030, .047), (1, .068, -.030, .047), (1, .080, -.012, .040), (1, .080, .016, .024))]
    tube(M, P, .0075, br, CR, 12, 40)
    lathe(M, [(.0090, -.056), (.0135, -.053), (.0140, -.030), (.0130, -.010), (.0140, .010), (.0130, .030), (.0135, .053), (.0090, .056)], at(x, 0, z - .030) + e * .047, Y_, S.mat("rubber"), CR, 20)


def crate(M, S, glasses):
    g, dk, br, en = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("enamel")
    t = .026
    # --- tub: four walls, a floor and a rolled rim
    slab(M, [(-HD + .006, Z0 - .004), (HD - .006, Z0 - .004), (HD - .006, Z0 + .030), (-HD + .006, Z0 + .030)], -HW + .006, HW - .006, dk, CR, .006, 3)
    for s in (1, -1):
        slab(M, [(s * HD, Z0), (s * HD, Z1), (s * (HD - t), Z1), (s * (HD - t), Z0)][::s], -HW, HW, en, CR, .004, 2)
        block(M, s * (HW - t / 2 - .0005), 0, (Z0 + Z1) / 2, t, 2 * HD - 2 * t - .001, Z1 - Z0 - .001, en, CR, .001, 1)
        block(M, 0, s * (HD - .010), Z1 + .004, 2 * HW + .012, .036, .020, g, CR, .005, 3)
        block(M, s * (HW - .010), 0, Z1 + .0035, .036, 2 * HD - .058, .020, g, CR, .002, 2)
    # tray the cells stand in
    slab(M, [(-HD + t, .322), (HD - t, .322), (HD - t, .342), (-HD + t, .342)], -HW + t, HW - t, dk, CR, .003)
    k = 0
    for j, f in enumerate((.158, 0, -.158)):
        for i, x in enumerate((-.300, -.100, .100, .300)):
            lathe(M, [(.0600, 0), (.0700, .002), (.0720, .010), (.0660, .018), (.0600, .018)], at(x, f, .342), Z_, g, CR, 16, caps=(False, False))
            if not (j == 0 and i == 3):                                      # one has been taken
                cell(M, S, x, f, k)
                k += 1
    for f in (.079, -.079):                                                  # dividers with finger holes
        slab(M, [(f - .004, .340), (f + .004, .340), (f + .004, .455), (f - .004, .455)], -HW + t, HW - t, g, CR, .0015)
    for x in (-.2, 0, .2):
        block(M, x, 0, .394, .008, 2 * HD - 2 * t, .105, g, CR, .0015, 1)
    # --- armour panels on all four faces
    def front(d):
        art_jog(line=.013, trim=.0050, bolts=.0060, cuts=[[(-1, -.50), (-.52, -.50), (-.40, -.28), (.40, -.28), (.52, -.50), (1, -.50)]], slots=[(-.80, .50, .070, .034, 4, 90), (.80, .50, .070, .034, 4, 90)])(d)
        ammo_mark(d, -.40 * d.w / 2, .16 * d.t, .062)
        d.text("AMMO", .20 * d.w, .20 * d.t, .050)
        d.text("CELL TYPE 6.8 CSE", .195 * d.w, .055 * d.t, .0150)
        d.text("12 UNITS - HANDLE WITH CARE", .195 * d.w, -.030 * d.t, .0105)
        d.stripes(np.maximum(d.box(0, -.365 * d.t, d.w * .72, .050), .015 - d.rim), .050, "accent")
        d.scuffs(26, (.030, .130))
        d.scrapes(9, (.030, .140))
        d.aged(1.0)
        d.dents(6)
    def back(d):
        art_jog(line=.013, trim=.0050, bolts=.0060, cuts=[[(-1, .30), (1, .30)], [(-.34, .30), (-.34, -1)], [(.34, .30), (.34, -1)]], slots=[(0, -.30, .120, .060, 5, 0)])(d)
        d.text("KOUROU GROUND STATION", 0, .31 * d.t, .020)
        d.text("LOT 0417", -.33 * d.w, -.12 * d.t, .016)
        d.text("STACK MAX 4", .33 * d.w, -.12 * d.t, .016)
        d.scuffs(20, (.030, .120))
        d.scrapes(6, (.030, .120))
        d.aged(1.0)
    def end(d):
        art_jog(line=.011, trim=.0045, bolts=.0052, slots=[(0, .74, .120, .022, 3, 0)])(d)
        d.stripes(np.maximum(d.box(0, -.40 * d.t, d.w * .70, .044), .014 - d.rim), .046, "accent")
        d.scuffs(12, (.030, .110))
        d.scrapes(4, (.030, .100))
        d.aged(1.0)
    h, zc = Z1 - Z0 - .070, (Z0 + Z1) / 2 - .004
    face(M, S, at(0, HD, zc), X_ * 1, Z_, 2 * HW - .120, h, "enamel", front, .010, cut=.034, bone=CR, bev=.0028, step=.06, lip=.010)
    face(M, S, at(0, -HD, zc), -X_, Z_, 2 * HW - .120, h, "enamel", back, .010, cut=.034, bone=CR, bev=.0028, step=.06, lip=.010)
    for s in (1, -1):
        face(M, S, at(s * HW, 0, zc), Y_ * s, Z_, 2 * HD - .110, h, "enamel", end, .010, cut=.030, bone=CR, bev=.0028, step=.06, lip=.010)
        carry(M, S, s * (HW + .010), s, .385)
        for f in (1, -1):
            corner(M, S, s * HW, f * HD, Z0, Z1 + .012)
            slab(M, [(f * .160 - .055, .062), (f * .160 + .055, .062), (f * .160 + .046, 0.0), (f * .160 - .046, 0.0)], s * .250, s * .375, S.mat("rubber"), CR, .006, 3)
        latch(M, S, s * .250, HD + .008, Z1 - .040, 1)
    # --- lid, thrown back on its hinge
    hz, hf = Z1 + .022, -HD - .012
    a = rad(OPEN)
    F, U = at(0, math.cos(a), math.sin(a)), at(0, -math.sin(a), math.cos(a))             # along the lid, and out of its top
    O = at(0, hf, hz)
    L, H = 2 * HD + .018, .085
    W = HW + .008
    lid = lambda p, q, x=0.0: O + F * p + U * q + X_ * x
    extrude(M, S, [(0, 0), (L, 0), (L, H * .55), (L - .034, H), (.034, H), (0, H * .55)], lid(0, 0, -W), F, U, 2 * W if np.dot(np.cross(F, U), X_) > 0 else -2 * W, "enamel", LD, .006, 3)
    def inside(d):
        d.paint("rubber", .020 - d.rim, 1.0)
        d.sink(.018 - d.rim, .004, .003)
        gx, gy = np.abs((d.x / .046) % 1 - .5), np.abs((d.y / .046) % 1 - .5)
        d.raise_(np.maximum(np.maximum(gx, gy) * .046 - .017, .022 - d.rim), .005, .006)
        d.paint("rubber", -np.ones_like(d.x), 1.0)
    face(M, S, lid(L / 2, 0), X_, F, 2 * W - .020, L - .020, "dark", inside, .006, cut=.02, bone=LD, bev=.002, step=.06, lip=.008)
    face(M, S, lid(L * .5, -.0075, -.230), X_, F, .240, .200, "steel", lambda d: (art_jog(line=.006, trim=.003, bolts=.0036)(d), d.text("LOAD ORDER", 0, .32 * d.t, .014, name="cut"), [d.text("%d" % (i + 1), (i - 1.5) * .046, .02, .020, name="cut") for i in range(4)], [d.groove(np.abs(d.box((i - 1.5) * .046, .02, .036, .036, 0, .004)), .0008, .0008) for i in range(4)], [d.paint("cut", d.box(0, -.022 - i * .014, .150 - .03 * (i % 2), .0036), .8) for i in range(4)], d.scuffs(4, (.02, .05))), .0024, cut=.012, bone=LD, bev=.001, step=.03, lip=.004)
    def top(d):
        art_jog(line=.013, trim=.0050, bolts=.0060, cuts=[[(-.62, -1), (-.62, 1)], [(.62, -1), (.62, 1)]], slots=[(-.80, 0, .100, .050, 5, 90), (.80, 0, .100, .050, 5, 90)])(d)
        ammo_mark(d, 0, .02 * d.t, .110)
        d.scuffs(22, (.030, .140))
        d.scrapes(8, (.030, .140))
        d.aged(.8)
    face(M, S, lid(L / 2, H), -X_, F, 2 * W - .090, L - .090, "enamel", top, .009, cut=.030, bone=LD, bev=.0028, step=.06, lip=.010)
    for s in (1, -1):
        for p in (.040, L - .040):                                           # lid corner caps
            box(M, (lid(p, H * .50, s * (W + .001)), F, U, X_ * s), (.090, H * .86, .016), g, LD, .004, 2)
            hexbolt_(M, lid(p, H * .50, s * (W + .008)), X_ * s, .0080, .0070, br, LD)
        box(M, (lid(L + .006, H * .30, s * .250), X_, U, F), (.074, .046, .014), g, LD, .004, 2)       # strikes for the latches
        lathe(M, [(.0060, -.026), (.0074, -.024), (.0074, .024), (.0060, .026)], lid(L + .016, H * .18, s * .250), X_, br, LD, 14)
        for x in (.170, .330):                                               # hinge knuckles
            for j in range(3):
                lathe(M, [(.0100, 0), (.0118, .002), (.0118, .026), (.0100, .028)], O + X_ * (s * x - .044 + j * .030), X_, g if j % 2 else br, LD if j % 2 else CR, 18)
            box(M, (at(s * x, hf + .002, hz - .044), X_, Z_, Y_), (.090, .070, .010), g, CR, .003, 2)
        q = lid(L * .56, .004, s * (W - .032))                                  # stays: gas struts
        p = at(s * (HW - .032), .060, Z1 + .006)
        d_ = q - p
        tube(M, [p, p + d_ * .5, p + d_ * .56], .0085, g, CR, 14, 6)
        tube(M, [p + d_ * .50, q], .0048, br, LD, 12, 6)
        for e in (p, q):
            lathe(M, [(.0110, -.008), (.0125, -.006), (.0125, .006), (.0110, .008)], e, X_, br, CR if e is p else LD, 16)
    # --- lit charge strip under the front rim
    face(M, S, at(0, HD - .001, Z1 - .024), X_, Z_, .300, .024, "dark", lambda d: [d.paint("cut", -np.ones_like(d.x), 1.0)] + [d.paint("glow", d.box((i - 5.5) * .0225, 0, .0160, .0085, 0, .001), 1.0 if i < 11 else .15) for i in range(12)], .012, bone=CR, cut=.006, bev=.0014, step=.03, lip=.003)


CRATE_BONES = [("crate", None, (0, 0), (0, .20)), ("lid", "crate", (-HD - .012, Z1 + .022), (-HD - .12, Z1 + .30))]
for _i in range(11):
    _j = _i if _i < 3 else _i + 1
    CRATE_BONES.append(("cell_%d" % (_i + 1), "crate", ((-.300, -.100, .100, .300)[_j % 4], (.158, 0, -.158)[_j // 4], .340), ((-.300, -.100, .100, .300)[_j % 4], (.158, 0, -.158)[_j // 4], .500)))


def build_ammo_crate():
    return build_gun("Ammo Crate", crate, CRATE_BONES, paint=((.108, .112, .050), (.070, .074, .034)), second=((.075, .080, .090), (.050, .054, .062)), accent=((.60, .37, .020), (.44, .26, .015)), mark=(.62, .59, .48), primer=(.115, .100, .078), wear=.034, burnt=True, aged=(.190, .190, .100), rust=((.125, .046, .016), (.048, .026, .014)), streak=(.40, (.060, .045, .026)), chip=((.09, .09, .092), (.33, .33, .33)), grime=1.0, dust=.45, steel=((.060, .062, .066), (.120, .123, .130)), third=((.03, .03, .03), (.02, .02, .02)))


if __name__ == "__main__":
    finish(build_ammo_crate(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
