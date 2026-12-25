# needs: home
# ============================================================================
#  MEDICAL SUPPLIES  (id: medical_case)   hospital supply case, 50 cm
#  White hard case with a red cross, both latches hanging open, lid up. Inside:
#  defibrillator pack with its two pads, glass vials in a rack, rolls of
#  bandage, gauze, syringes and tape; shears and packets in the lid.
#  Bones: root, lid, latch_l, latch_r, defib (lifts out)
# ============================================================================
ID = "medical_case"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, H, HL, OPEN, FT = .500, .360, .125, .052, 106, .008                       # case: across, deep, body, lid, how far it stands open, feet
ZR = FT + H                                                                    # the rim
LX = .176                                                                      # latches, out from the middle
FZ = ZR - .020                                                                 # top of the foam


def cross(d, x, y, s, name="accent"):
    """The red cross on its white ground."""
    sd = np.minimum(d.box(x, y, s, s * .333), d.box(x, y, s * .333, s))
    d.clear("run", sd - s * .10), d.paint(name, sd, 1.0, .0006)
    return sd


def used(d, n=10, chips=.16):
    """Years of ambulances: scuffs, rubbed corners, flakes."""
    d.scuffs(max(2, n // 3), (.01 * K, .05 * K)), d.scrapes(int(n * 1.6), (.01 * K, .06 * K), (.0002 * K, .0007 * K))
    flake(d, chips, .035, "trim", streaks=0)


def shell(M, S):
    q = place((0, 0, 0))
    folded(M, q, W, D, .034, [(.012, FT), (.003, FT), (.0008, FT + .002), (0, FT + .006), (0, ZR - .016), (-.0045, ZR - .014), (-.0060, ZR - .011), (-.0060, ZR - .003), (-.0040, ZR), (.0060, ZR), (.0080, ZR - .003), (.0080, FT + .010)], "enamel", floor=("first", "last"), n=6)
    P = rounded(W - .004, D - .004, .032, 6)
    run(M, [(x, f, ZR + .0010) for x, f in P + P[:1]], .0030, "hose", 6, ends=(False, False))
    for a in (-1, 1):
        for b in (-1, 1):
            turnpart(M, [(0, -.0005), (.016, -.0005), (.018, .002), (.018, FT + .001)], (a * (W / 2 - .050), b * (D / 2 - .050), 0), Z_, "hose", 18)
            for z in (.034, .058, .082):                                      # corner bumpers
                c = (a * (W / 2 - .034), b * (D / 2 - .034))
                A = [math.atan2(b, a) + t for t in np.linspace(-.80, .80, 9)]
                run(M, [(c[0] + .0350 * math.cos(t), c[1] + .0350 * math.sin(t), FT + z) for t in A], .0055, "hose", 8)
    # front: words either side of the handle; back and ends ribbed
    def front(d):
        d.groove(np.abs(d.rim - .006 * K), .0010 * K, .0012)
        cross(d, -.112 * K, 0, .052 * K)
        d.text("CITY HOSPITAL", .114 * K, .013 * K, .0064 * K, 0, "decal", .19)
        d.text("EMERGENCY SUPPLIES", .114 * K, 0, .0046 * K, 0, "decal", .18)
        d.text("CASE 7 OF 12", .114 * K, -.012 * K, .0052 * K, 0, "decal", .17)
        used(d, 12)
    pan(M, S, 0, D / 2 - .0006, FT + .053, W - .100, .076, "enamel", front, .0022, bev=.0008, step=.06, lip=.003)
    pan(M, S, 0, -D / 2 + .0006, FT + .053, W - .100, .076, "enamel", lambda d: ([d.raise_(d.box((-.17 + .034 * i) * K, 0, .014 * K, .056 * K, 0, .006 * K), .0035, .003) for i in range(11)], used(d, 9)), .0022, "back", bev=.0008, step=.06, lip=.003)
    for s, look in ((1, "right"), (-1, "left")):
        pan(M, S, s * (W / 2 - .0006), 0, FT + .053, D - .100, .076, "enamel", lambda d: (cross(d, 0, 0, .052 * K), used(d, 8)), .0022, look, bev=.0008, step=.06, lip=.003)
    # folding handle
    for s in (-1, 1):
        cube(M, s * .066, D / 2 + .007, FT + .066, .022, .014, .024, "greyp", .003, 2)
        turnpart(M, [(0, -.013), (.0040, -.013), (.0040, .013), (0, .013)], (s * .066, D / 2 + .012, FT + .068), X_, "steel", 12)
    run(M, [(-.066, D / 2 + .012, FT + .068), (-.066, D / 2 + .024, FT + .030), (.066, D / 2 + .024, FT + .030), (.066, D / 2 + .012, FT + .068)], .0062, "greyp", 12, .014)
    run(M, [(-.044, D / 2 + .024, FT + .030), (.044, D / 2 + .024, FT + .030)], .0098, "hose", 14)
    # latches: base on the body, claw plate hanging down, keeper on the lid
    for s, b in ((-1, "latch_l"), (1, "latch_r")):
        x, f = s * LX, D / 2 + .0055
        cube(M, x, f, ZR - .024, .044, .008, .028, "steel", .0016, 2)
        turnpart(M, [(0, -.024), (.0036, -.024), (.0036, .024), (0, .024)], (x, f + .007, ZR - .034), X_, "steel", 12)
        L = basis((x, f + .008, ZR - .034), (1, 0, 0), (0, .42, -.91))
        B = lambda a, c, z, w, l, h, m, bev=.0012: box(M, (g3(*L(a, c, z)), L.X, L.F, L.Z), (w * K, l * K, h * K), m, b, bev * K, 2)
        B(0, .021, 0, .040, .042, .0036, "steel"), B(0, .044, -.0035, .040, .0050, .0085, "steel"), B(0, .004, .003, .032, .012, .0040, "steel")
        for k in (-1, 1):
            B(k * .0175, .018, -.0035, .0032, .030, .0070, "steel", .0008)


def lid(M, S):
    b, t = "lid", rad(OPEN)
    hf, hz = -D / 2 - .006, ZR + .002
    L = basis((0, hf + math.cos(t) * (D / 2 + .006), hz + math.sin(t) * (D / 2 + .006)), (1, 0, 0), (0, math.cos(t), math.sin(t)))
    folded(M, L, W, D, .034, [(.0085, HL - .008), (.0085, .0030), (.0065, 0), (-.0040, 0), (-.0060, .003), (-.0060, .010), (-.0045, .013), (0, .015), (0, HL - .007), (.002, HL - .002), (.007, HL)], "enamel", b, floor=("first", "last"), n=6)
    at_ = lambda a, c, z: g3(*L(a, c, z))
    # outside: the big cross on a raised field, two stacking ribs
    def top(d):
        d.groove(np.abs(d.rim - .007 * K), .0012 * K, .0014)
        d.raise_(np.abs(d.box(0, .010 * K, .196 * K, .196 * K, 0, .022 * K)) - .0022 * K, .0030, .0014)
        cross(d, 0, .010 * K, .148 * K)
        for s in (-1, 1):
            for i in range(3):
                d.raise_(d.box(s * (.138 + .024 * i) * K, 0, .011 * K, .200 * K, 0, .005 * K), .0040, .003)
        d.text("CITY HOSPITAL", 0, -.108 * K, .0130 * K, 0, "decal", .19)
        used(d, 18, .20)
    face(M, S, at_(0, 0, HL - .0006), X_, -L.F, (W - .080) * K, (D - .080) * K, "enamel", top, .0024 * K, bone=b, bev=.0009 * K, step=.06 * K, lip=.003 * K)
    # lining with elastic loops; shears, packets and gloves held by them
    z0 = HL - .0085
    face(M, S, at_(0, 0, z0), X_, L.F, (W - .034) * K, (D - .034) * K, "foamb", lambda d: (stitches(d), d.scuffs(6, (.02 * K, .08 * K))), .0050 * K, bone=b, bev=.0014 * K, step=.05 * K, lip=.003 * K)
    zi = z0 - .0050
    inn = lambda a, c, k=0.0: L(a, c, zi - k)                                  # k: towards the viewer
    n = -L.Z
    P = [(a, .0060 + .0050 * abs(math.sin((a + .216) / .432 * math.pi * 6)) ** .7) for a in np.linspace(-.216, .216, 37)]
    band(M, [inn(P[0][0] - .004, .078, .0004)] + [inn(a, .078, k) for a, k in P] + [inn(P[-1][0] + .004, .078, .0004)], L, .026, "webr", b)
    for a0, a1, k in ((-.104, -.066, .0125), (.050, .092, .0160)):
        band(M, [inn(a0 - .010, -.036, .0004), inn(a0 - .002, -.036, .0006), inn(a0 + .003, -.036, k * .8), inn(a0 + .008, -.036, k), inn((a0 + a1) / 2, -.036, k + .0006), inn(a1 - .008, -.036, k), inn(a1 - .003, -.036, k * .8), inn(a1 + .002, -.036, .0006), inn(a1 + .010, -.036, .0004)], L, .030, "webr", b)
    # packets behind the elastic
    items = ((-.176, .072, .062, .092, "GAUZE", "pk_w", 3), (-.104, .066, .058, .084, "BURN GEL", "pk_b", -4), (-.032, .074, .060, .094, "STERILE", "pk_w", 2), (.040, .066, .058, .080, "SALINE", "pk_g", -2), (.112, .072, .060, .090, "GAUZE", "pk_w", 4), (.180, .068, .056, .084, "PLASTERS", "pk_y", -3))
    for i, (a, c, w, h, word, m, turn_) in enumerate(items):
        ca, sa = math.cos(rad(turn_)), math.sin(rad(turn_))
        U, V = X_ * ca + L.F * sa, L.F * ca - X_ * sa
        o = g3(*inn(a, c + .010, .0002))
        box(M, (o + n * .0024 * K, U, V, n), (w * K, h * K, .0042 * K), m, b, .0016 * K, 2, puff=.0)
        face(M, S, o + n * .0044 * K, U, V, (w - .006) * K, (h - .008) * K, m, lambda d, word=word: (d.groove(np.abs(np.abs(d.y) - d.t * .44), .0010 * K, .0010), d.text(word, 0, d.t * .30, min(.0085 * K, d.w / len(word) * .98), 0, "decal", .18), d.text("SINGLE USE", 0, d.t * .19, .0042 * K, 0, "decal", .16), cross(d, 0, -d.t * .06, .015 * K) if m == "pk_w" else None), .0004 * K, bone=b, bev=.0002 * K, step=.03 * K, lip=.001 * K)
    # lower row: trauma shears, tweezers, pen torch, folded gloves
    for s in (-1, 1):
        a = rad(9 * s)
        U = X_ * math.cos(a) + L.F * math.sin(a)
        V = np.cross(n, U)
        o = g3(*inn(-.120, -.036, .0045 + .0016 * s))
        blade = [(-.004, -.0055), (.060, -.0048), (.074, -.0020), (.074, .0006), (.056, .0040), (-.004, .0052)]
        shape(M, blade, o, U, V, .0020, "steel", b)
        run_b(M, [o, o - U * .024 * K - V * s * .005 * K, o - U * .034 * K - V * s * .012 * K], .0036, "red_", b)
        c = o - U * .050 * K - V * s * .0165 * K
        run_b(M, [c + (U * math.cos(k) * 1.3 + V * math.sin(k) * .95) * .0150 * K for k in np.linspace(0, 6.2832, 21)], .0038, "red_", b, ends=(False, False))
    turnpart(M, [(0, -.0022), (.0055, -.0022), (.0055, .0030), (.0040, .0042), (0, .0042)], inn(-.120, -.036, .0060), n, "steel", 14, b)
    turnpart(M, [(0, 0), (.0040, .001), (.0055, .004), (.0055, .092), (.0066, .094), (.0066, .112), (.0052, .114), (0, .1130)], inn(.030, -.050, .0070), X_ * .985 + L.F * .17, "steel", 16, b)
    for s in (-1, 1):
        shape(M, [(0, .0004 * s), (.030, .0040 * s), (.090, .0055 * s), (.118, .0010 * s), (.118, .0026 * s), (.090, .0074 * s), (.030, .0060 * s), (0, .0020 * s)][::s], g3(*inn(.030, -.020, .0040)), X_ * .99 - L.F * .05, L.F, .0024, "steel", b)
    box(M, (g3(*inn(.186, -.034, .0060)), X_, L.F, n), (.064 * K, .078 * K, .010 * K), "nitrile", b, .0040 * K, 3)
    # card with the list of contents, keepers for the latches, hinge
    face(M, S, g3(*inn(0, -.122, .0002)), X_, L.F, .300 * K, .044 * K, "pk_w", lambda d: (d.text("CHECK SEAL - COUNT VIALS - REPLACE PADS", 0, .009 * K, .0062 * K, 0, "decal", .17), d.text("LAST CHECKED BY  M. OKORO  WARD 4", 0, -.005 * K, .0052 * K, 0, "decal", .17), d.scuffs(4, (.01 * K, .05 * K))), .0008 * K, bone=b, bev=.0003 * K, step=.05 * K, lip=.001 * K)
    for s in (-1, 1):
        o = at_(s * LX, D / 2 + .004, .013)
        box(M, (o, X_, L.F, L.Z), (.038 * K, .010 * K, .012 * K), "steel", b, .0016 * K, 2)
        box(M, (o + L.F * .0065 * K + L.Z * .004 * K, X_, L.F, L.Z), (.030 * K, .005 * K, .004 * K), "steel", b, .0010 * K, 2)
        for k, (m, bb) in enumerate((("greyp", RT), ("steel", b), ("greyp", RT))):
            turnpart(M, [(0, -.0145), (.0055, -.0145), (.0062, -.0135), (.0062, .0135), (.0055, .0145), (0, .0145)], (s * .150 + (k - 1) * .030, hf, hz), X_, m, 14, bb)


def stitches(d):
    for k in range(-9, 10):                                                    # quilted
        for r in (45, -45):
            c, s = math.cos(rad(r)), math.sin(rad(r))
            d.groove(np.abs(d.x * c + d.y * s - k * .040 * K), .0012 * K, .0020)


def band(M, P, L, w, mat, bone):
    """Elastic: a strip through points P, w wide along the lid's own up."""
    V, F, U = [], [], []
    up = L.F * w / 2 * K
    acc = 0.0
    for i, p in enumerate(P):
        o = g3(*p)
        acc += np.linalg.norm(o - g3(*P[i - 1])) if i else 0
        V += [o - up, o + up]
        U += [(acc, 0), (acc, w * K)]
    for i in range(len(P) - 1):
        F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    M.add(np.array(V), F, [[U[k] for k in f] for f in F], mat, bone)


def shape(M, pts, o, U, V, th, mat, bone):
    """Flat ground part: outline in metres in the plane U, V round bench point o."""
    bm = bmesh.new()
    n = unit(np.cross(U, V))
    a = [bm.verts.new(Vector(o + (U * x + V * y) * K)) for x, y in pts]
    c = [bm.verts.new(Vector(o + (U * x + V * y + n * th) * K)) for x, y in pts]
    bm.faces.new(a[::-1]), bm.faces.new(c)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], c[j], c[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm_part(M, bm, mat, bone)


def run_b(M, P, r, mat, bone, ends=(True, True)):
    run(M, [(p[0] / K, -p[1] / K, p[2] / K) for p in P], r, mat, 8, 0, bone, ends=ends)


BOX_ = (-.112, .028, .190, .230)                                               # defibrillator: middle, size
RACK = (.110, .098, .210, .066)
ROLLS = [(.034, .012), (.092, .012), (.150, .012), (.204, .012)]


def contents(M, S):
    q = place((0, 0, 0))
    r4 = lambda cx, cy, w, l, r: [(cx + a, cy + b) for a, b in rounded(w, l, r, 3)]
    x, f, w, l = BOX_
    holes = [(r4(x, f, w + .008, l + .008, .020), .066), (r4(*RACK, .010), .042), (r4(.119, .012, .226, .050, .020), .034), (r4(.060, -.070, .108, .076, .010), .040), (r4(.176, -.066, .098, .084, .010), .040), (r4(-.112, -.126, .190, .040, .010), .034), (r4(.119, -.134, .226, .026, .010), .026)]
    foam(M, q, rounded(W - .018, D - .018, .026, 4), holes, FZ, "foamb", .0022)
    # defibrillator pack: rounded yellow case with rubber edges, screen, two buttons, cable to its pads
    b = "defib"
    zb, zt = FZ - .064, FZ + .012
    folded(M, place((x, f, 0)), w, l, .024, [(.006, zb), (.001, zb + .002), (0, zb + .006), (0, zt - .012), (.003, zt - .005), (.010, zt - .001), (.016, zt)], "yellow_", b, floor=("first", "last"), n=6)
    P = rounded(w + .001, l + .001, .0245, 6)
    for z in (zt - .016, zt - .022):
        run(M, [(x + a, f + c, z) for a, c in P + P[:1]], .0024, "hose", 6, ends=(False, False), bone=b)

    def panel(d):
        d.groove(np.abs(d.rim - .004 * K), .0009 * K, .0011)
        d.text("DEFIBRILLATOR", 0, .084 * K, .0120 * K, 0, "decal", .19)
        heart(d, -.050 * K, .050 * K, .030 * K)
        d.sink(d.box(.026 * K, .050 * K, .084 * K, .044 * K, 0, .004 * K), .0030, .001)
        for i, t in enumerate(("1  OPEN PADS", "2  STICK TO CHEST", "3  STAND CLEAR", "4  PRESS HEART")):
            d.text(t, -.002 * K - (.0052 * K * .43) * (17 - len(t)) * 1.0, (.012 - .0115 * i) * K, .0056 * K, 0, "decal", .18)
        d.sink(d.box(0, -.074 * K, .150 * K, .040 * K, 0, .006 * K), .0020, .0012)
        used(d, 7, .08)
    pan(M, S, x, f, zt - .0010, w - .030, l - .030, "yellow_", panel, .0022, "up", cut=.012, bev=.0008, step=.05, lip=.002, bone=b)
    pan(M, S, x + .026, f - .050, zt + .0004, .078, .038, "screen", lambda d: (d.paint("glow", d.path([(-.036 * K, -.004 * K), (-.016 * K, -.004 * K), (-.012 * K, .001 * K), (-.008 * K, -.004 * K), (-.004 * K, .012 * K), (.001 * K, -.014 * K), (.005 * K, -.002 * K), (.012 * K, -.004 * K), (.017 * K, .000 * K), (.021 * K, -.004 * K), (.036 * K, -.004 * K)]) - .0006 * K, 1.0), d.text("READY", -.022 * K, .0125 * K, .0052 * K, 0, "decal", .17), d.text("98%", .026 * K, .0125 * K, .0052 * K, 0, "glow", .17)), .0012, "up", bev=.0004, step=.03, lip=.001, bone=b)
    turnpart(M, [(.0190, 0), (.0200, .0010), (.0200, .0050), (.0175, .0056), (.0165, .0030)], (x - .044, f + .074, zt + .0010), Z_, "greyp", 28, b, caps=(False, False))
    turnpart(M, [(.0163, .0030), (.0155, .0068), (.0090, .0080), (0, .0082)], (x - .044, f + .074, zt + .0010), Z_, "redl", 26, b, wear=False)
    turnpart(M, [(.0120, 0), (.0125, .0010), (.0125, .0040), (.0105, .0062), (0, .0066)], (x + .006, f + .074, zt + .0010), Z_, "greenl", 22, b, wear=False)
    turnpart(M, [(.0100, 0), (.0105, .0010), (.0105, .0060), (.0080, .0070), (.0080, .0020), (0, .0020)], (x + .050, f + .074, zt + .0010), Z_, "steel", 18, b)
    # its two pads in their pouch, peeled half open, lead coiled
    for i, (a, c, y) in enumerate(((.040, -.062, 8), (.066, -.078, -10))):
        o = place((a, c, FZ - .012 + .006 * i), y)
        folded(M, o, .078, .056, .016, [(.001, -.0010), (0, -.0004), (0, .0012), (.0010, .0018), (.004, .0020)], "pk_w", RT, floor=("first", "last"), n=4)
        folded(M, place((a, c, FZ - .012 + .006 * i + .0018), y), .058, .038, .010, [(0, 0), (.0004, .0006), (.002, .0008)], "nitrile", RT, floor=("last",), n=4)
        turnpart(M, [(.0052, 0), (.0052, .0030), (.0035, .0042), (0, .0042)], o(.020, .012, .0026), Z_, "greyp", 14)
    A = np.linspace(0, 4.4 * math.pi, 60)
    coil = [(.176 + (.036 - .0012 * t) * math.cos(t), -.066 + (.030 - .0012 * t) * math.sin(t), FZ - .030 + .0014 * t) for t in A]
    run(M, coil + [(.150, -.040, FZ - .008), (.110, -.046, FZ + .004), (.060, -.052, FZ - .002)], .0022, "greyp", 7)
    # vials: glass, coloured fluid, crimped caps; one bay empty
    x0, f0, rw, rl = RACK
    zf = FZ - .042
    for r in range(2):
        for i in range(8):
            if (r, i) == (1, 5):
                continue
            c = (x0 - rw / 2 + .0135 + i * (rw - .027) / 7, f0 + (r - .5) * .030, zf)
            n, R = 10, .0098
            m = ("fluid_a", "fluid_b", "fluid_a", "fluid_c")[(i // 2 + r) % 4]
            turnpart(M, [(0, .0015), (R - .0014, .0015), (R - .0014, .024 + .003 * ((i * 7 + r) % 3)), (0, .0238 + .003 * ((i * 7 + r) % 3))], c, Z_, m, n)
            ring = lambda rr, z: [(c[0] + rr * math.cos(2 * math.pi * k / n), c[1] + rr * math.sin(2 * math.pi * k / n), c[2] + z) for k in range(n)]
            A0, A1, A2 = ring(R, .0005), ring(R, .0375), ring(R * .62, .0435)
            for k in range(n):
                j = (k + 1) % n
                pane(S, [A0[k], A0[j], A1[j], A1[k]]), pane(S, [A1[k], A1[j], A2[j], A2[k]])
            turnpart(M, [(.0070, .0425), (.0078, .0430), (.0078, .0500), (.0070, .0508), (.0042, .0508), (.0040, .0502), (0, .0502)], c, Z_, "steel", 14)
            turnpart(M, [(.0060, .0506), (.0068, .0512), (.0068, .0530), (.0055, .0540), (0, .0540)], c, Z_, ("red_", "bluep", "white_", "greenp")[(i // 2 + r) % 4], 14)
    for z in (.012, .030):
        cube(M, x0, f0, zf + z, rw - .004, .0040, .004, "greyp", .001)
    # rolls of bandage
    for i, (a, c) in enumerate(ROLLS):
        z = FZ - .010 + (.002 if i == 1 else 0)
        rr, y = .0225 - .0012 * (i % 2), (0, 4, -3, 2)[i]
        o = place((a, c, z), y)
        prof = [(.0045, -.0195), (.0052, -.0208)]
        for k in range(7):
            u = .0060 + (rr - .0060) * k / 7
            prof += [(u, -.0212 + .0008 * (k % 2)), (u + (rr - .0060) / 14, -.0218)]
        prof += [(rr - .0006, -.0218), (rr, -.0208), (rr + .0002, 0), (rr, .0208), (rr - .0006, .0218)]
        for k in range(7)[::-1]:
            u = .0060 + (rr - .0060) * k / 7
            prof += [(u + (rr - .0060) / 14, .0218), (u, .0212 - .0008 * (k % 2))]
        prof += [(.0052, .0208), (.0045, .0195)]
        turnpart(M, prof, o(0, 0, 0), o.X, "gauze", 26, caps=(False, False))
        if i in (0, 2):                                                       # a loose end over the foam
            T_ = [(-.0, rr * 1.0, .0005), (0, rr * 1.02, -.004), (.001, rr + .008, FZ + .0012 - z), (.002, rr + .030, FZ + .0010 - z)]
            web_(M, [o(*p) for p in T_], o.X, .040, "gauze")
        else:
            cube(M, *o(.004, .004, rr + .0004), .013, .010, .0010, "steel", .0003, yaw=y)
    # front trough: syringes, tape, strapping
    for i in range(3):
        c, y = (-.180 + .004 * i, -.116 - .0105 * i, FZ - .024), 2 - 2 * i
        X = unit(X_ * math.cos(rad(y)) + BACK * math.sin(rad(y)))
        turnpart(M, [(.0085, 0), (.0085, .0014), (.0050, .0018), (.0050, .066), (.0030, .070), (.0018, .074), (.0018, .080)], c, X, ("white_", "gauze", "white_")[i], 14)
        turnpart(M, [(.0051, .016), (.0051, .062)], c, X, ("fluid_a", "fluid_c", "fluid_b")[i], 14, caps=(False, False))
        turnpart(M, [(0, -.022), (.0062, -.022), (.0062, -.020), (.0022, -.0195), (.0022, 0)], c, X, "bluep", 12)
        turnpart(M, [(.0018, .079), (.0034, .081), (.0030, .108), (0, .110)], c, X, ("red_", "greenp", "bluep")[i], 12)
    for i, (m, r) in enumerate((("pk_w", .020), ("webr", .017))):
        turnpart(M, [(.0120, -.008), (r, -.008), (r, .008), (.0120, .008), (.0120, -.008)], (-.040 + .012 * i, -.126, FZ - .008 + .002 * i), unit(vec(1, .25 - .5 * i, .1)), m, 26, caps=(False, False))
    for i in range(6):                                                        # sachets on edge
        cube(M, .026 + .037 * i, -.134, FZ - .006, .033, .013, .030, ("pk_w", "pk_b", "pk_w", "pk_y", "pk_w", "pk_g")[i], .0025, 2, yaw=(3, -4, 2, 5, -3, 1)[i], pitch=8)


def web_(M, P, X, w, mat):
    V, F, U = [], [], []
    acc = 0.0
    for i, p in enumerate(P):
        o = g3(*p)
        acc += np.linalg.norm(o - g3(*P[i - 1])) if i else 0
        V += [o - X * w / 2 * K, o + X * w / 2 * K]
        U += [(acc, 0), (acc, w * K)]
    for i in range(len(P) - 1):
        F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    M.add(np.array(V), F, [[U[k] for k in f] for f in F], mat, RT)


def heart(d, x, y, s):
    X, Y = np.abs(d.x - x) / s, (d.y - y) / s + .10
    lobe = np.hypot(X - .25, Y - .22) - .28
    tri = np.maximum(X * .70 + (-Y) * .71 - .355, Y - .22)
    sd = np.minimum(lobe, np.maximum(tri, -Y - .52)) * s
    d.paint("accent", sd, 1.0, .0006)
    bolt_ = d.path([(x + a * s, y + (b - .10) * s) for a, b in ((.05, .30), (-.10, .02), (.08, .02), (-.05, -.26))]) - .030 * s
    d.clear("accent", bolt_)


def build_medical_case():
    NATURE["foamb"] = lambda G: lambda N: dict(color=N.mix(N.noise(60, 4), (.030, .033, .040), (.018, .020, .025)), rough=.92, metal=0.0, height=N.add(N.mul(_Ch(N).H, .001), N.mul(N.noise(420, 3), .0006)), round=0)
    NATURE["webr"] = lambda G: lambda N: dict(color=N.mix(N.noise(200, 3), (.36, .030, .026), (.25, .022, .020)), rough=.85, metal=0.0, height=N.mul(N.noise(700, 2), .0006), round=0)

    def gauze(G):
        def fn(N):
            n = N.noise(28, 4, .6)
            return dict(color=N.mix(n, (.70, .68, .62), (.56, .54, .48)), rough=.93, metal=0.0, height=N.add(N.mul(N.noise(520, 2), .0010), N.mul(n, .0012)), round=0)
        return fn
    NATURE["gauze"] = gauze
    for k, c in dict(pk_w=(.68, .67, .62), pk_b=(.27, .44, .62), pk_g=(.34, .56, .40), pk_y=(.66, .50, .15), nitrile=(.050, .200, .460)).items():
        def soft(G, c=c):
            def fn(N):
                q, n = _Ch(N), N.noise(26, 5, .6)
                col = N.mix(n, c, tuple(v * .84 for v in c))
                col = N.mix(N.mul(q.decal, .92), N.mix(q.accent, col, (.60, .020, .022)), G["mark"])
                return dict(color=col, rough=N.add(.46, N.mul(n, .2)), metal=0.0, height=N.add(N.mul(q.H, .001), N.mul(N.noise(48, 4, .6), .0009)), round=0)
            return fn
        NATURE[k] = soft
    for k, c in dict(fluid_a=(.62, .60, .52), fluid_b=(.70, .34, .035), fluid_c=(.42, .030, .050)).items():
        NATURE[k] = lambda G, c=c: lambda N: dict(color=c, rough=.10, metal=0.0, height=0.0, round=0)
    paints = {"white_": ((.70, .70, .67), (.58, .58, .55)), "red_": ((.52, .030, .026), (.40, .022, .020)), "yellow_": ((.66, .43, .020), (.55, .34, .018)), "greyp": ((.090, .096, .104), (.062, .067, .074)), "bluep": ((.060, .165, .360), (.045, .120, .270)), "greenp": ((.060, .270, .120), (.045, .200, .090))}
    R = build_place("Medical Supplies", .34, {"case_all": lambda M, S: (shell(M, S), lid(M, S), contents(M, S))},
                    [(RT, None, (0, 0, 0), (0, 0, .1)), ("lid", RT, (0, -D / 2 - .006, ZR + .002), (0, -D / 2 - .06, ZR + .2)), ("latch_l", RT, (-LX, D / 2 + .0125, ZR - .034), (-LX, D / 2 + .03, ZR - .07)), ("latch_r", RT, (LX, D / 2 + .0125, ZR - .034), (LX, D / 2 + .03, ZR - .07)), ("defib", RT, (BOX_[0], BOX_[1], FZ - .06), (BOX_[0], BOX_[1], FZ + .06))],
                    res=1700, glass=((.60, .68, .70), .14), use=("pk_w", "pk_b", "pk_g", "pk_y", "nitrile", "foamb", "webr", "gauze", "fluid_a", "fluid_b", "fluid_c", "screen"), paints=paints, lamps_={"redl": (1.0, .06, .04), "greenl": (.08, 1.0, .28)}, screen=((.06, .95, .35), (1.0, .42, .08)),
                    paint=((.66, .67, .65), (.54, .55, .53)), mark=(.060, .070, .085), accent=((.600, .020, .022), (.480, .016, .018)), wear=.003, dusty=.06, grime=.55)
    R["power"] = {"case_all": 2.0}
    return R


if __name__ == "__main__":
    finish(build_medical_case(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
