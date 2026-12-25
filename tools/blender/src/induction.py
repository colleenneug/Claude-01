# ============================================================================
#  INDUCTION GUN  (id: induction)   0.86 m, energy rifle with two open coils
#  Bones: gun, mag (three capacitor cells), trigger, coil_a, coil_b; the rest are marks.
# ============================================================================
ID = "induction"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BORE = .0980


def coil(M, S, f, L, z, bone, r=.0225, turns=13, wire=.0026):
    """Open coil: a lit core, real copper windings that run round it, and bolted end plates."""
    cu, g, dk = S.mat("steel"), S.mat("gun"), S.mat("dark")
    turned(M, [(r * .56, .006), (r * .60, .010), (r * .60, L - .010), (r * .56, L - .006)], f, z, S.mat("light"), bone, 26, wear=False, caps=(False, False))
    n = turns * 12
    P = [at(math.cos(2 * math.pi * i / 12) * r * .90, f + .0115 + (L - .023) * i / n, z + math.sin(2 * math.pi * i / 12) * r * .90) for i in range(n + 1)]
    R = []
    for i, p in enumerate(P):
        c = at(0, f + .0115 + (L - .023) * i / n, z)
        e = (p - c) / np.linalg.norm(p - c)
        R.append([p + (e * math.cos(q) + MUZZLE * math.sin(q)) * wire for q in np.linspace(0, 2 * math.pi, 7)[:-1]])
    grid_tube(M, R, cu, bone, (True, True), [[.25] * 6 for _ in R], False)
    for a in (0, L - .0090):
        turned(M, [(r * .62, 0), (r * 1.16, 0), (r * 1.24, .0012), (r * 1.24, .0078), (r * 1.16, .0090), (r * .62, .0090)], f + a, z, g, bone, 34, caps=(False, False))
        for i in range(6):
            q = 2 * math.pi * (i + .5) / 6
            s = 1 if a else -1
            lathe(M, [(.0026, 0), (.0026, .0014), (.0016, .0022), (.0003, .0022)], at(math.cos(q) * r * 1.02, f + a + (.0090 if a else 0), z + math.sin(q) * r * 1.02), MUZZLE * s, cu, bone, 6)
    for i in range(3):                                                                                                   # insulated tie rods
        q = 2 * math.pi * (i + .25) / 3
        turned(M, [(.0022, .006), (.0022, L - .006)], f, z + math.sin(q) * r * 1.10, dk, bone, 8, x=math.cos(q) * r * 1.10, caps=(False, False))


def induction(M, S, glasses):
    g, dk, cu = S.mat("gun"), S.mat("dark"), S.mat("steel")
    # --- breech block, with a tower of cooling fins
    br = straight([(-.086, .0160, .056, .1160), (-.066, .0200, .050, .1230), (.060, .0215, .046, .1230), (.112, .0215, .048, .1230), (.126, .0195, .054, .1190)], .084, .0090, .0060)
    br.mesh(M, dk)
    k = dict(th=.0042)
    flank(M, S, br, -.078, .020, .0560, .1130, "panel", side=1, **k, top=[(-.078, .1010), (-.058, .1130), (.020, .1130)], bot=[(-.078, .0650), (-.044, .0560), (.020, .0560)],
          art=lambda d: (S.art(line=.0042, bolts=.0021, cuts=[[(-1, .10), (-.10, .10), (.16, -.30), (1, -.30)]])(d), d.text(S.words[0], .10 * d.w, -.36 * d.t, .0036), d.text("EXP 03", -.16 * d.w, (.17 if S.name == "Cradle Works" else .28) * d.t, .0062), d.scuffs(3, (.008, .028))))
    flank(M, S, br, -.078, .020, .0560, .1130, "panel", side=-1, **k, top=[(-.078, .1010), (-.058, .1130), (.020, .1130)], bot=[(-.078, .0650), (-.044, .0560), (.020, .0560)],
          art=lambda d: (S.art(line=.0042, bolts=.0021, stripes=(-.56, .40, .26, .24))(d), d.text("HIGH FLUX", .02 * d.w, -.10 * d.t, .0060), d.text(S.words[1], .02 * d.w, -.30 * d.t, .0040), d.scuffs(3, (.008, .028))))

    def meter(d):
        d.paint("cut", -np.ones_like(d.x), 1.0)
        for i in range(14):
            x = (i - 6.5) * d.w * .066 * d.side
            h = d.t * (.16 + .30 * abs(math.sin(i * .62 + .5)))
            d.paint("glow", d.box(x, -d.t * .40 + h / 2 + d.t * .06, d.w * .034, h), 1.0 if i < 10 else .35)
        d.paint("glow", np.abs(d.y + d.t * .40) - .0004, .8)
        d.text("KV", -.36 * d.w * d.side, .30 * d.t, .0052, 0, "glow", w=.14)
        d.text("88", .30 * d.w * d.side, .28 * d.t, .0080, 0, "glow", w=.13)
    for s in (1, -1):
        flank(M, S, br, .030, .104, .0780, .1130, "gun", side=s, th=.0036, art=S.art(line=0, bolts=.0018))
        x = float(br.at(.070 + .086)[2]) + .0036 * max(1.0, S.th)
        plaque(M, S, x, .036, .098, .0820, .1090, "dark", meter, side=s, th=.0014, off=.0006, bev=.0005, lip=.001)
        flank(M, S, br, .030, .118, .0540, .0720, "panel2", side=s, th=.0030, art=lambda d: (S.art(line=.0034, bolts=.0018)(d), d.text("0417", 0, 0, .0056), d.scuffs(2, (.006, .018))))
    for i in range(11):
        f = -.050 + i * .0082
        slab(M, [(f, .1200), (f + .0030, .1200), (f + .0030, .1380), (f + .0018, .1420), (f - .0010, .1420), (f - .0010, .1240)], -.0190, .0190, cu if i % 5 == 2 else g, GB, .0008, 1)
    turned(M, [(.0040, 0), (.0040, .092)], -.054, .1310, S.mat("light"), GB, 12, wear=False)
    for s in (1, -1):
        turned(M, [(.0026, 0), (.0026, .096)], -.056, .1310, cu, GB, 10, x=s * .0130)
    # --- open frame: a roof beam and a floor beam, tied by raked struts
    roof = straight([(.040, .0115, .1330, .1470), (.130, .0125, .1330, .1470), (.440, .0110, .1330, .1450), (.462, .0095, .1330, .1420)], .140, .0040, .0030)
    roof.mesh(M, g)
    floor = straight([(.118, .0165, .0480, .0640), (.200, .0155, .0480, .0630), (.430, .0130, .0500, .0630), (.462, .0110, .0520, .0620)], .056, .0030, .0050)
    floor.mesh(M, g)
    slab(M, [(.042, .1200), (.062, .1200), (.070, .1340), (.044, .1340)], -.0110, .0110, g, GB, .0020)
    slab(M, [(.108, .1180), (.126, .1180), (.132, .1340), (.112, .1340)], -.0110, .0110, g, GB, .0020)
    flank(M, S, floor, .128, .444, .0505, .0615, "panel", th=.0026, art=lambda d: (S.art(line=.0034, bolts=.0018, cuts=[[(-.30, -1), (-.26, 1)], [(.30, -1), (.26, 1)]])(d), d.stripes(np.maximum(d.box(.46 * d.w * .86 * d.side, 0, .030, .020), .0030 - d.rim), .0070, "decal"), d.scuffs(4, (.010, .030))))
    for f0, f1 in ((.268, .286), (.430, .450)):                                                                             # struts between and after the coils
        for s in (1, -1):
            slab(M, [(f0 - .006, .0610), (f0 + .008, .0610), (f0 + .012, .0800), (f0 + .012, .1160), (f0 + .008, .1350), (f0 - .006, .1350), (f0 + .001, .1160), (f0 + .001, .0800)], s * .0070, s * .0130, g, GB, .0016)
        turned(M, [(.0090, -.004), (.0150, -.003), (.0150, .011), (.0090, .012)], f0, BORE, dk, GB, 28, caps=(False, False))
        slab(M, [(f0, BORE - .0140), (f0 + .010, BORE - .0140), (f0 + .010, .0610), (f0, .0610)], -.0060, .0060, dk, GB, .0012)
        slab(M, [(f0, .1350), (f0 + .010, .1350), (f0 + .010, BORE + .0140), (f0, BORE + .0140)], -.0060, .0060, dk, GB, .0012)
    # --- barrel and the two coils
    turned(M, [(.0170, 0), (.0170, .012), (.0100, .018), (.0092, .400)], .122, BORE, S.mat("dark"), GB, 26, caps=(False, False))
    coil(M, S, .152, .108, BORE, "coil_a")
    coil(M, S, .312, .108, BORE, "coil_b")
    for f in (.300, .148):                                                                                                 # copper bus bars feeding the coils
        for s in (1, -1):
            Duct([(f - .004, .0640), (f - .002, .0700), (f + .006, .0745)], .0030, .0016, .0016, .0006, .0006, bend=True).mesh(M, cu, GB, rows=8, x=s * .0100)
    for s in (1, -1):
        tube(M, [at(s * .0170, .100, .0610), at(s * .0215, .140, .0630), at(s * .0225, .200, .0660), at(s * .0215, .262, .0670), at(s * .0160, .300, .0720)], .0027, "hose", GB, 8, 40)
        for f in (.168, .232):
            block(M, s * .0212, f, .0650, .0070, .0070, .0076, cu, GB, .0012, 1)
    # --- fork muzzle: two rails with a lit gap
    for s in (1, -1):
        slab(M, [(.462, BORE - .0060), (.540, BORE - .0040), (.548, BORE), (.540, BORE + .0040), (.462, BORE + .0060)], s * .0075, s * .0135, g, GB, .0014)
        slab(M, [(.470, BORE - .0022), (.536, BORE - .0016), (.536, BORE + .0016), (.470, BORE + .0022)], s * .0066, s * .0077, S.mat("light"), GB, .0003, 1)
        for i in range(3):
            block(M, s * .0140, .482 + i * .018, BORE, .0030, .0080, .0160, cu, GB, .0010, 1)
    turned(M, [(.0110, 0), (.0190, .0014), (.0190, .0110), (.0150, .0140), (.0092, .0150)], .452, BORE, g, GB, 32, caps=(False, False))
    turned(M, [(.0060, 0), (.0060, .040), (.0040, .046), (.0004, .047)], .462, BORE, cu, GB, 20)
    # --- short sight
    rail(M, S, .056, .140, .1478, w=.0100)
    holo(M, S, .098, .1530, glasses, w=.0155, h=.0270, L=.042)
    # --- three capacitor cells where a magazine would sit
    MG = "mag"
    slab(M, [(.052, .0500), (.144, .0500), (.144, .0380), (.136, .0320), (.060, .0320), (.052, .0380)], -.0200, .0200, g, GB, .0024)
    d = at(0, .10, -1)
    d = d / np.linalg.norm(d)
    for i in range(3):
        p = at(0, .0720 + i * .0270, .0350)
        lathe(M, [(.0100, 0), (.0118, .0012), (.0118, .0140), (.0104, .0156), (.0104, .0200)], p, d, cu, MG, 26, caps=(True, False))
        lathe(M, [(.0098, .0190), (.0098, .0720)], p, d, S.mat("light"), MG, 26, wear=False, caps=(False, False))
        for q in np.linspace(0, 2 * math.pi, 5)[:-1] + .4:
            e = X_ * math.cos(q) + np.cross(d, X_) * math.sin(q)
            box(M, (p + d * .0455 + e * .0104, np.cross(d, e), d, e), (.0046, .0560, .0026), dk, MG, .0007, 1)
        lathe(M, [(.0104, .0330), (.0114, .0336), (.0114, .0368), (.0104, .0374)], p, d, dk, MG, 26, caps=(False, False))
        lathe(M, [(.0104, .0540), (.0114, .0546), (.0114, .0578), (.0104, .0584)], p, d, dk, MG, 26, caps=(False, False))
        lathe(M, [(.0104, .0710), (.0120, .0722), (.0120, .0850), (.0100, .0880), (.0050, .0884), (.0046, .0930), (.0004, .0932)], p, d, cu if i == 1 else g, MG, 26, caps=(False, True))
    slab(M, [(.0700, -.0400), (.1370, -.0460), (.1380, -.0400), (.0710, -.0340)], -.0136, .0136, g, MG, .0018)
    # --- grip, guard, stock with a battery in it
    grip(M, S, top=(-.012, .046), bot=(-.044, -.058), hw=.0148)
    Duct([(.006, .0500), (.008, .0340), (.014, .0190), (.026, .0135), (.044, .0160), (.052, .0340)], .0056, .0017, .0017, .0008, .0008, bend=True).mesh(M, g, GB, rows=30)
    trigger(M, S, .032, .0430)
    beam = straight([(-.300, .0110, .0840, .1070), (-.110, .0130, .0800, .1110), (-.082, .0140, .0760, .1120)], .095, .0050, .0040)
    beam.mesh(M, g)
    flank(M, S, beam, -.288, -.232, .0860, .1040, "panel", th=.0028, art=S.art(line=.0034, bolts=.0018))
    turned(M, [(.0150, 0), (.0176, .0014), (.0176, .0100), (.0160, .0120), (.0160, .0780), (.0176, .0800), (.0176, .0886), (.0150, .0900)], -.214, .0700, dk, GB, 32)
    for i in range(3):
        turned(M, [(.0163, 0), (.0166, .0004), (.0166, .0076), (.0163, .0080)], -.196 + i * .0190, .0700, S.mat("light"), GB, 32, caps=(False, False), wear=False)
    for f in (-.208, -.133):
        turned(M, [(.0178, 0), (.0186, .0006), (.0186, .0030), (.0178, .0036)], f, .0700, cu, GB, 32, caps=(False, False))
    tube(M, [at(.0050, -.122, .0700), at(.0120, -.108, .0680), at(.0160, -.096, .0640), at(.0170, -.080, .0660)], .0030, "hose", GB, 8, 24)
    Duct([(-.090, .0600), (-.140, .0430), (-.220, .0320), (-.300, .0240)], [.0110, .0086, .0086, .0100], .0050, .0050, .0020, .0020, bend=True).mesh(M, g, GB, rows=20)
    slab(M, [(-.286, .1090), (-.306, .1090), (-.306, .0120), (-.292, .0120), (-.284, .0400), (-.282, .0820)], -.0120, .0120, g, GB, .0024, 3)
    butt(M, S, -.304, .0110, .1110, .0140, GB, pad=.015)
    for s in (1, -1):
        lathe(M, [(.0060, -.001), (.0060, .0026), (.0048, .0036), (.0004, .0036)], at(s * .0206, -.012, .0540), s * X_, cu, GB, 18)
        block(M, s * .0232, -.0200, .0540, .0032, .0170, .0046, g, GB, .0012)
    pin(M, .116, .0580, .0200, .0030, "steel")
    pin(M, -.070, .0640, .0180, .0030, "steel")
    if S.extras:
        S.extras(M, S, dict(up=br, lo=br, roof=roof, floor=floor, arm=beam))


INDUCTION_BONES = [("gun", None, (0, 0), (.10, 0)), ("mag", "gun", (.099, .034), (.108, -.050)), ("trigger", "gun", (.032, .046), (.032, .024)), ("coil_a", "gun", (.152, BORE), (.260, BORE)), ("coil_b", "gun", (.312, BORE), (.420, BORE)),
                   ("muzzle", "gun", (.550, BORE), (.580, BORE)), ("sight", "gun", (.098, .1730), (.128, .1730)), ("hand_front", "gun", (.210, .048), (.240, .048))]


def build_induction():
    return build_gun("Induction", induction, INDUCTION_BONES, paint=((.075, .080, .092), (.048, .052, .061)), brass=((.30, .105, .045), (.56, .225, .105), (.92, .52, .33)), glow=(.10, .62, .95), mark=(.62, .61, .56), accent=((.45, .17, .07), (.32, .12, .05)), steel=((.040, .043, .050), (.090, .095, .106)), power=1.1)


if __name__ == "__main__":
    finish(build_induction(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
