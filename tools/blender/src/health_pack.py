# ============================================================================
#  HEALTH PACK  (id: health_pack)   0.36 m wide hard case, injector on the side
#  Bones: case, lid (opens on its hinge), injector (unclips).
# ============================================================================
ID = "health_pack"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
ZOOM, RES = 2.0, 2600
CS, LD, IN = "case", "lid", "injector"
HW, HD, H, MID = .165, .056, .230, .0                                      # half width, half depth, height; the case stands up and opens like a book cover


def rounded(w, h, r, n=5, cx=0.0, cy=0.0):
    """Outline of a rounded rectangle."""
    P = []
    for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            q = rad(a + 90 * i / n)
            P.append((cx + sx * (w - r) + r * math.cos(q), cy + sy * (h - r) + r * math.sin(q)))
    return P


def shell(M, S, f0, f1, role, bone, w=HW, h=H / 2, r=.030, bev=.0075, zc=None):
    """Half of the case: a rounded tray pushed from f0 to f1."""
    zc = H / 2 + .012 if zc is None else zc
    extrude(M, S, rounded(w, h, r), at(0, f0, zc), X_, Z_, f1 - f0, role, bone, bev, 4)


def cup(M, S, s, role, bone):
    """Hollow half of the case: back with soft corners, walls, rubber lip, lining. s: -1 the case, 1 the lid."""
    zc, B = H / 2 + .012, .0075
    R = [(B * (1 - math.sin(a)), HD - B * (1 - math.cos(a))) for a in np.linspace(math.pi / 2, 0, 5)][::-1]            # rounds the back edge
    rows = [(k, f, 1.0 if i in (1, 2, 3) else 0.0) for i, (k, f) in enumerate(R)] + [(0, .0052, .5), (.0008, .0030, 1.0), (.0060, .0030, 1.0), (.0068, .0044, 0), (.0070, .0330, 0), (.0110, .0360, 0)]
    grid_tube(M, [[at(x, s * f, zc + z) for x, z in rounded(HW - k, H / 2 - k, max(.004, .030 - k), 5)] for k, f, _ in rows], S.mat(role), bone, wear=[[w] * 24 for _, _, w in rows])
    n = lambda k, f: [at(x, s * f, zc + z) for x, z in rounded(HW - k, H / 2 - k, .030 - k, 5)]
    grid_tube(M, [n(*q) for q in ((.0040, .0034), (.0044, .0006), (.0068, .0006), (.0072, .0040), (.0040, .0034))], S.mat("rubber"), bone, (False, False))          # seal


def contents(M, S):
    """What a medic would want in a hurry: vials, bandages, shears, pens, pills; instructions in the lid."""
    g, br, li, wh, rd, dk = S.mat("gun"), S.mat("steel"), S.mat("light"), S.mat("enamel"), S.mat("panel2"), S.mat("rubber")
    zc = H / 2 + .012
    F = -.0345

    def foam(d):
        for x, y, w, h in ((-.090, .040, .110, .090), (.058, .044, .150, .080), (-.090, -.056, .110, .074), (.058, -.052, .150, .080)):
            d.sink(d.box(x, y, w, h, 0, .008), .0030, .0020)
            d.groove(np.abs(d.box(x, y, w, h, 0, .008)), .0008, .0006, .6)
        d.paint("rubber", -np.ones_like(d.x), 1.0)
    face(M, S, at(0, F, zc), X_, Z_, .306, .206, "dark", foam, .0060, cut=.018, bone=CS, bev=.0014, step=.030, lip=.002)
    F += .0060
    # five glowing vials in a rack, left above
    for i in range(5):
        c = at(-.1300 + .0200 * i, F + .0100, zc + .008)
        lathe(M, [(.0004, 0), (.0060, .0006), (.0074, .0026), (.0074, .0400), (.0050, .0450)], c, Z_, li if i != 3 else dk, CS, 18, wear=False)
        lathe(M, [(.0050, .0440), (.0066, .0450), (.0066, .0540), (.0056, .0552), (.0002, .0552)], c, Z_, rd if i % 2 else br, CS, 18)
        lathe(M, [(.0077, .0150), (.0077, .0230)], c, Z_, wh, CS, 18, caps=(False, False))
    for z in (.020, .042):
        box(M, (at(-.090, F + .0128, zc + z - .004), X_, Z_, MUZZLE), (.1080, .0050, .0090), g, CS, .0012, 2)
    # bandage rolls, right above
    for i, (x, z, r) in enumerate(((.012, .046, .0165), (.050, .046, .0165), (.086, .044, .0145))):
        c = at(x, F, zc + z)
        lathe(M, [(r - .0015, 0), (r, .0015), (r, .0285), (r - .0012, .0300), (r - .0030, .0294), (r - .0042, .0302), (r - .0062, .0295), (r - .0076, .0302), (r - .0096, .0294), (.0036, .0300), (.0030, .0220), (.0002, .0215)], c, MUZZLE, wh, CS, 28)
        lathe(M, [(r + .0004, .0100), (r + .0004, .0170)], c, MUZZLE, rd, CS, 28, caps=(False, False))
    lathe(M, [(.0112, 0), (.0120, .0010), (.0120, .0190), (.0110, .0200), (.0080, .0200), (.0074, .0185), (.0002, .0185)], at(.119, F, zc + .042), MUZZLE, g, CS, 26)             # tape
    # trauma shears, left below
    for s in (1, -1):
        a = rad(8 * s)
        u, v = X_ * math.cos(a) + Z_ * math.sin(a), Z_ * math.cos(a) - X_ * math.sin(a)
        o = at(-.092, F + .0052 + .0018 * s, zc - .056)
        M_ = [(-.004, -.0050), (.034, -.0044), (.0450, -.0020), (.0460, .0004), (.034, .0036), (-.004, .0046)]
        extrude(M, S, M_, o, u, v, .0018, "steel", CS, .0004, 1)
        tube(M, [o - u * .002, o - u * .018 - v * s * .004, o - u * .024 - v * s * .010], .0026, br, CS, 8, 8)
        q = o - u * .037 - v * s * .0125
        tube(M, [q + (u * math.cos(t) * 1.25 + v * math.sin(t) * .92) * .0125 for t in np.linspace(0, 2 * math.pi, 21)], .0030, rd, CS, 8, 32, caps=(False, False))
    lathe(M, [(.0042, 0), (.0042, .0024), (.0030, .0032), (.0002, .0032)], at(-.092, F + .0066, zc - .056), MUZZLE, g, CS, 14)
    # two more pens, right below; pill card; sachets
    for i in range(2):
        c = at(.000, F + .0095, zc - .036 - .023 * i)
        lathe(M, [(.0002, 0), (.0040, .0008), (.0062, .0040), (.0078, .0046), (.0078, .0560), (.0084, .0570), (.0084, .0720), (.0060, .0742), (.0002, .0742)], c, X_, wh, CS, 20)
        lathe(M, [(.0081, .0120), (.0081, .0360)], c, X_, li, CS, 20, wear=False, caps=(False, False))
        lathe(M, [(.0002, -.0120), (.0052, -.0116), (.0066, -.0100), (.0066, .0020)], c, X_, rd, CS, 20)
    pills = lambda d: ([(d.raise_(d.disc((i - 1.5) * .0105, (j - 1) * .0125, .0040), .0022, .0022), d.paint("accent" if (i + j) % 3 else "decal", d.disc((i - 1.5) * .0105, (j - 1) * .0125, .0036), .9)) for i in range(4) for j in range(3)], d.scuffs(3, (.008, .02)))
    face(M, S, at(.108, F + .0004, zc - .042), X_, Z_, .046, .042, "steel", pills, .0016, cut=.004, bone=CS, bev=.0004, step=.012, lip=.001)
    for i, (x, z, t) in enumerate(((.012, -.082, "BURN GEL"), (.052, -.084, "CLOT"), (.106, -.082, "SALINE"))):
        a = rad((4, -5, 2)[i])
        u, v = X_ * math.cos(a) + Z_ * math.sin(a), Z_ * math.cos(a) - X_ * math.sin(a)
        art = lambda d, t=t: (d.text(t, 0, -.0045, .0046 if len(t) > 6 else .0062, 0, "accent"), d.paint("accent", np.minimum(d.box(0, .0045, .0080, .0026), d.box(0, .0045, .0026, .0080))), d.groove(np.abs(np.abs(d.x) - d.w / 2 + .0030), .0007, .0004))
        face(M, S, at(x, F, zc + z), u, v, .038, .028, "steel", art, .0040, bone=CS, bev=.0012, step=.010, lip=.001)
    # lid: instruction card behind two straps, folded dressing
    def card(d):
        d.paint("accent", d.box(0, .066, d.w, .020))
        d.text("STOP THE BLEEDING FIRST", 0, .066, .0076, 0, "decal")
        for i, t in enumerate(("1 PRESS", "2 WRAP", "3 INJECT", "4 CALL")):
            x, y = (-.060 + .120 * (i % 2)) * 1.0, .024 - .064 * (i // 2)
            q = d.box(x, y, .106, .056, 0, .004)
            d.paint("cut", np.abs(q) - .0006, .9)
            d.text(t, x, y + .020, .0062, 0, "accent")
            if i == 0:
                d.paint("accent", d.disc(x, y - .012, .0060), .9)
                for a in (-1, 0, 1):
                    d.paint("cut", d.path([(x + a * .010, y + .012), (x + a * .004, y - .002)]) - .0008, .9)
            elif i == 1:
                for k in range(4):
                    d.paint("cut", np.abs(d.box(x, y - .008, .040, .024 - .006 * k, 0, .003)) - .0005, .9)
            elif i == 2:
                d.paint("accent", d.box(x, y - .006, .036, .008), .9)
                d.paint("cut", d.box(x + .026, y - .006, .014, .0012), .9)
            else:
                for k in (.008, .014, .020):
                    d.paint("cut", np.maximum(np.abs(d.disc(x - .010, y - .010, k)) - .0007, np.abs(d.y - y + .010) - (d.x - x + .010) * .9), .9)
        d.scuffs(4, (.01, .03))
    face(M, S, at(0, .0350, zc + .004), X_, -Z_, .286, .176, "enamel", card, .0016, cut=.010, bone=LD, bev=.0004, step=.030, lip=.001)
    for s in (1, -1):
        box(M, (at(s * .118, .0325, zc), X_, Z_, MUZZLE), (.014, .204, .0014), dk, LD, .0004, 2)


def medkit(M, S, glasses):
    g, dk, br, li, wh = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light"), S.mat("enamel")
    zc = H / 2 + .012
    cup(M, S, -1, "enamel", CS)
    cup(M, S, 1, "enamel", LD)
    contents(M, S)
    # --- bumpers on the corners, both halves
    for sx in (1, -1):
        for sz in (1, -1):
            for f0, f1, b in ((-HD - .0035, -.0060, CS), (.0060, HD + .0035, LD)):
                P = []
                for i in range(8):
                    q = rad(-14 + 118 * i / 7)
                    P.append((sx * (HW - .030 + .0345 * math.cos(q)), sz * (H / 2 - .030 + .0345 * math.sin(q))))
                I = [(sx * (HW - .030 + .0265 * math.cos(rad(-14 + 118 * i / 7))), sz * (H / 2 - .030 + .0265 * math.sin(rad(-14 + 118 * i / 7)))) for i in range(8)]
                O = P + I[::-1]
                extrude(M, S, O if sx * sz > 0 else O[::-1], at(0, f0, zc), X_, Z_, f1 - f0, "gun", b, .0018, 2)
    # --- front: red panel with the white cross
    def cross(d):
        a, b = .0400, .0142
        sd = np.minimum(np.maximum(np.abs(d.x) - a, np.abs(d.y) - b), np.maximum(np.abs(d.x) - b, np.abs(d.y) - a))
        d.raise_(sd, .0010, .0010)
        d.paint("decal", sd, 1.0)
        d.groove(np.abs(sd - .0022), .0007, .0006)
        d.groove(np.abs(d.rim - .0060), .0009, .0008)
        d.scuffs(5, (.010, .040))
        d.scrapes(3, (.010, .040))
        d.aged(.5)
    face(M, S, at(0, HD - .0008, zc + .004), X_, Z_, .158, .150, "panel2", cross, .0050, cut=.020, bone=LD, bev=.0014, step=.016, lip=.003)
    for s in (1, -1):
        def flank_(d, s=s):
            art_jog(line=.0040, trim=.0014, bolts=.0022, slots=[(0, -.52, .024, .024, 5, 0)])(d)
            d.text("MED" if s > 0 else "02", 0, .28 * d.t, .0150 if s > 0 else .0180, 0, "accent")
            d.paint("accent", d.box(0, .02 * d.t, .030, .0050), 1.0)
            d.scuffs(3, (.008, .030))
            d.aged(.4)
        face(M, S, at(s * -.1155, HD - .0008, zc + .004), X_, Z_, .052, .150, "enamel", flank_, .0036, cut=(.004, .004, .016, .016) if s > 0 else (.016, .016, .004, .004), bone=LD, bev=.0012, step=.016, lip=.003)
    face(M, S, at(0, HD - .0008, zc - .0900), X_, Z_, .220, .020, "gun", lambda d: (d.text("STERILE - PULL LATCHES TO OPEN", 0, 0, .0058), d.scuffs(3, (.01, .03))), .0030, cut=.005, bone=LD, bev=.0010, step=.020, lip=.002)
    # green status light in a hooded bezel, with a small bar of charge
    p = at(.0, HD, zc + .0945)
    box(M, (p + MUZZLE * .0020, X_, Z_, MUZZLE), (.110, .0170, .0080), g, LD, .0022, 2)
    lathe(M, [(.0050, .0050), (.0068, .0056), (.0068, .0078), (.0056, .0086), (.0046, .0082)], p - X_ * .040, MUZZLE, br, LD, 24, caps=(False, False))
    lathe(M, [(.0048, .0058), (.0036, .0084), (.0004, .0092)], p - X_ * .040, MUZZLE, li, LD, 20, wear=False)
    face(M, S, p + X_ * .010 + MUZZLE * .0058, X_, Z_, .064, .0090, "dark", lambda d: [d.paint("cut", -np.ones_like(d.x), 1.0)] + [d.paint("glow", d.box((i - 4.5) * .0060, 0, .0040, .0048, 0, .0006), 1.0 if i < 8 else .12) for i in range(10)], .0010, bone=LD, bev=.0004, step=.010, lip=.001)
    # --- latches on the top edge and hinge below
    for s in (1, -1):
        c = at(s * .088, 0, zc + H / 2)
        box(M, (c + Z_ * .0016, X_, MUZZLE, Z_), (.036, .050, .0050), g, CS, .0014, 2)
        box(M, (c + Z_ * .0056, X_, MUZZLE, Z_), (.026, .038, .0060), S.mat("panel2"), LD, .0018, 2)
        box(M, (c + Z_ * .0092 + MUZZLE * .0130, X_, MUZZLE, Z_), (.030, .0080, .0040), br, LD, .0012, 2)
        for e in (1, -1):
            lathe(M, [(.0026, 0), (.0026, .0016), (.0019, .0022), (.0002, .0022)], c + X_ * e * .0145 - MUZZLE * .0190 + Z_ * .0040, Z_, br, CS, 10)
        for j in range(3):
            lathe(M, [(.0052, 0), (.0060, .0008), (.0060, .0150), (.0052, .0158)], at(s * .088 - .0240 + j * .0160, 0, .0095), X_, g if j % 2 else br, LD if j % 2 else CS, 16)
    # --- carry handle
    P = [at(-.050, -.018, zc + H / 2 - .002), at(-.050, -.018, zc + H / 2 + .014), at(-.040, -.018, zc + H / 2 + .024), at(.040, -.018, zc + H / 2 + .024), at(.050, -.018, zc + H / 2 + .014), at(.050, -.018, zc + H / 2 - .002)]
    tube(M, P, .0044, g, CS, 12, 36)
    lathe(M, [(.0050, -.034), (.0074, -.032), (.0076, -.018), (.0070, 0), (.0076, .018), (.0074, .032), (.0050, .034)], at(0, -.018, zc + H / 2 + .0242), X_, S.mat("rubber"), CS, 18)
    for s in (1, -1):
        lathe(M, [(.0085, -.004), (.0085, .0036), (.0070, .0050), (.0040, .0052)], at(s * .050, -.018, zc + H / 2), Z_, br, CS, 16)
    # --- feet
    for s in (1, -1):
        for f in (-.034, .034):
            block(M, s * .110, f, .0060, .050, .026, .0125, S.mat("rubber"), CS if f < 0 else LD, .0030, 2)
    # --- back: ribbed pad, belt clip
    def pad(d):
        d.paint("rubber", -np.ones_like(d.x), 1.0)
        art_ribs = np.abs((d.y / .0105) % 1 - .5) * .0105 - .0032
        d.raise_(np.maximum(art_ribs, .006 - d.rim), .0016, .0014)
    face(M, S, at(0, -HD + .0008, zc), -X_, Z_, .230, .150, "dark", pad, .0050, cut=.018, bone=CS, bev=.0014, step=.024, lip=.003)
    slab(M, [(-HD - .004, zc + .050), (-HD - .012, zc + .046), (-HD - .012, zc - .040), (-HD - .0075, zc - .052), (-HD - .0075, zc + .040), (-HD - .004, zc + .042)], -.022, .022, br, CS, .0012)
    # --- injector clipped to the left side
    x, r = HW + .0215, .0125
    c = at(x, 0, .040)
    for z in (.076, .160):                                                    # spring clips
        P = [at(HW - .002, .0, z), at(HW + .0060, .0, z)]
        box(M, (at(HW + .003, 0, z), MUZZLE, Z_, X_), (.030, .018, .0070), g, CS, .0016, 2)
        for s in (1, -1):
            tube(M, [at(HW + .0050, s * .0110, z), at(x - .004, s * .0148, z), at(x + .006, s * .0130, z), at(x + .0125, s * .0082, z)], .0024, br, CS, 8, 14)
    turned_ = lambda prof, m, seg=26, **k: lathe(M, prof, c, Z_, m, IN, seg, **k)
    turned_([(.0009, -.012), (.0010, .000), (.0032, .0010), (.0044, .0060)], br, 12)                                # needle guard, nozzle
    turned_([(.0050, .0040), (.0072, .0052), (.0078, .0120), (.0112, .0180), (r, .0215), (r, .0300), (r * .86, .0315)], g, 26)
    turned_([(r * .84, .030), (r * .84, .094)], li, 24, wear=False, caps=(False, False))                                # the dose itself, lit
    for k in (.040, .052, .064, .076, .088):
        turned_([(r * .84, k), (r * .93, k + .0006), (r * .93, k + .0022), (r * .84, k + .0028)], dk, 24, caps=(False, False))
    for i in range(4):
        q = math.pi / 4 + i * math.pi / 2
        e = X_ * math.cos(q) + Y_ * math.sin(q)
        box(M, (c + Z_ * .062 + e * r * .90, np.cross(Z_, e), Z_, e), (.0042, .068, .0030), wh, IN, .0008, 1)
    turned_([(r * .88, .092), (r, .0935), (r * 1.04, .098), (r * 1.04, .124), (r, .1290), (r * .86, .1310)], wh, 28)
    turned_([(r * 1.05, .102), (r * 1.10, .1026), (r * 1.10, .1066), (r * 1.05, .1072)], S.mat("panel2"), 28, caps=(False, False))
    turned_([(r * .80, .129), (r * .80, .138), (r * 1.10, .1395), (r * 1.14, .1425), (r * 1.10, .1455), (r * .30, .1466), (.0003, .1466)], S.mat("panel2"), 28)
    for s in (1, -1):                                                         # finger wings
        box(M, (c + Z_ * .1265 + Y_ * s * .0190, Y_ * s, Z_, np.cross(Y_ * s, Z_)), (.0220, .0050, .0120), g, IN, .0018, 2)


HEALTH_BONES = [("case", None, (0, 0), (0, .10)), ("lid", "case", (0, .0095), (0, .10)), ("injector", "case", (0, .040), (0, .160))]


def build_health_pack():
    return build_gun("Health Pack", medkit, HEALTH_BONES, paint=((.70, .70, .685), (.58, .58, .565)), second=((.46, .012, .014), (.32, .008, .010)), accent=((.46, .012, .014), (.32, .008, .010)), mark=(.82, .82, .80), glow=(.05, .95, .22), primer=(.30, .30, .295), wear=-.012, burnt=True, aged=(.72, .70, .64), rust=((.10, .070, .045), (.05, .040, .030)), streak=(.25, (.22, .19, .15)),
                     steel=((.16, .165, .175), (.26, .265, .275)), chip=((.20, .20, .205), (.44, .44, .44)), brass=((.26, .262, .268), (.46, .462, .468), (.72, .72, .72)), third=((.05, .052, .056), (.035, .036, .04)), grime=.55, matte=.30)


if __name__ == "__main__":
    finish(build_health_pack(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
