# ============================================================================
#  SUBMACHINE GUN  (id: smg)   0.45 m with the stock out
#  The magazine lies along the top; its cells sit crosswise and turn into the breech.
#  Bones: gun, mag, bolt, trigger, stock; the rest are marks.
# ============================================================================
ID = "smg"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BORE = .0760


def smg(M, S, glasses):
    g, dk = S.mat("gun"), S.mat("dark")
    # --- stubby body, deeper at the front where the front grip hangs
    body = straight([(-.078, .0140, .048, .0920), (-.062, .0180, .040, .0985), (.020, .0196, .036, .0985), (.090, .0200, .036, .0985), (.146, .0200, .040, .0985), (.158, .0186, .046, .0950)], .066, .0070, .0060)
    body.mesh(M, dk)
    k = dict(th=.0042)
    flank(M, S, body, .034, .156, .0420, .0930, "panel", side=1, **k, top=[(.034, .0850), (.050, .0930), (.128, .0930), (.156, .0850)], bot=[(.034, .0560), (.058, .0420), (.142, .0420), (.156, .0480)], front=[(.0420, .148), (.0600, .156), (.0930, .156)], back=[(.0420, .046), (.0600, .034), (.0930, .034)],
          art=lambda d: (S.art(line=.0042, bolts=.0020, cuts=[[(-1, .16), (-.30, .16), (-.06, -.36), (1, -.36)]], accent=((.36, -1), (.12, 1), .0052), slots=[(-.56, .55, .024, .009, 3, 90)])(d), d.text(S.words[0], -.18 * d.w, -.31 * d.t, .0032), d.text("07", .66 * d.w / 2, .30 * d.t / 2, .0110), d.scuffs(6, (.010, .036)), d.scrapes(2, (.012, .030))))
    flank(M, S, body, .094, .156, .0420, .0930, "panel", side=-1, **k, top=[(.094, .0930), (.128, .0930), (.156, .0850)], bot=[(.094, .0420), (.142, .0420), (.156, .0480)], front=[(.0420, .148), (.0600, .156), (.0930, .156)], back=[(.0420, .100), (.0600, .094), (.0930, .094)],
          art=lambda d: (S.art(line=.0042, bolts=.0020, accent=((-.72, -1), (-.16, 1), .0052))(d), d.text("07", .10 * d.w, -.20 * d.t, .0110), d.scuffs(5, (.010, .030))))
    flank(M, S, body, -.074, .028, .0420, .0930, "gun", side=1, th=.0030, top=[(-.074, .0840), (-.056, .0930), (.012, .0930), (.028, .0850)], bot=[(-.074, .0500), (-.040, .0420), (.028, .0420)],
          art=lambda d: (S.art(line=.0040, bolts=.0019, cuts=[[(-1, -.24), (.10, -.24), (.40, .30), (1, .30)]])(d), d.text(S.words[1], -.14 * d.w, -.36 * d.t, .0036), d.stripes(np.maximum(d.box(-.22 * d.w, .20 * d.t, .034, .011), .004 - d.rim), .0070, "decal"), d.scuffs(5, (.008, .030))))
    flank(M, S, body, -.074, .026, .0420, .0930, "gun", side=-1, th=.0030, top=[(-.074, .0840), (-.056, .0930), (.026, .0930)], bot=[(-.074, .0500), (-.040, .0420), (.026, .0420)],
          art=lambda d: (S.art(line=.0040, bolts=.0019, cuts=[[(.30, -1), (.30, 1)]])(d), d.vents(-.16 * d.w, 0, .034, .024, 5), d.scuffs(5, (.008, .030))))
    chamber(M, S, body, .040, .084, .0660, .0860)
    block(M, .0250, .100, .0905, .0150, .0085, .0070, g, "bolt", .0014)
    lathe(M, [(.0040, 0), (.0052, .0020), (.0052, .0095), (.0040, .0110)], at(.0310, .100, .0905), X_, S.mat("panel2"), "bolt", 16)
    flank(M, S, body, .034, .090, .0420, .0600, "gun", side=-1, th=.0024, art=lambda d: (S.art(line=.0032, bolts=.0016)(d), d.text("4.7 CSE", 0, 0, .0050), d.scuffs(3, (.008, .022))))
    for i in range(3):
        lens_ring(M, S, at(.0186, -.018 + i * .0110, .0375), X_, .0019)
    # --- magazine on top: a flat clear-sided box, cells lying crosswise, and the turning breech at the front
    MG, zt = "mag", .1000
    for s in (1, -1):                                                                                                     # cradle rails
        slab(M, [(-.070, .0920), (.132, .0920), (.132, zt + .0050), (.120, zt + .0100), (.096, zt + .0050), (-.052, zt + .0050), (-.070, zt - .0020)], s * .0160, s * .0205, g, GB, .0012)
    mag = straight([(-.082, .0132, zt, .1215), (-.070, .0150, zt - .0010, .1240), (.070, .0150, zt - .0010, .1240), (.082, .0150, zt - .0010, .1215)], .111, .0040, .0010)
    mag.mesh(M, S.mat("mag"), MG)

    def cells(q):
        q.sink(-q.rim + .0014, .0012, .0008)
        q.paint("cut", .0012 - q.rim, .9)
        n = 13
        for i in range(n):
            x = (i - (n - 1) / 2) * q.w * .95 / n
            c = np.hypot(q.x - x, q.y) - min(q.w * .95 / n * .40, q.t * .40)
            q.raise_(c, .0012, .0014)
            q.paint("glow", np.abs(c + .0014) - .0005, 1.0 if i * q.side < 4 * q.side + (0 if q.side > 0 else 8) else .22)
            q.paint("trim", c + .0026)
    flank(M, S, mag, -.066, .068, .1030, .1160, "dark", cells, th=.0018, off=.0002, bev=.0006, lip=.0015, bone=MG)
    plate(M, TopOf(mag), (.014, .148), (-.0098, .0098), .0002, .0022, S.mat("panel"), MG, bev=.0010, step=.012, lip=.003, art=lambda d: (S.art(line=.0030, bolts=.0016, accent=((-1, .52), (1, .52), .0034))(d), d.text("50 RDS", -.24 * d.w, 0, .0060), d.scuffs(4, (.010, .040))))
    slab(M, [(-.090, zt), (-.078, zt), (-.078, .1235), (-.086, .1235), (-.093, .1180), (-.093, .1040)], -.0142, .0142, S.mat("panel2"), MG, .0026, 3)
    for i in range(4):
        block(M, 0, -.0935, .1060 + i * .0036, .0200, .0016, .0016, dk, MG, .0004, 1)
    lathe(M, [(.0170, -.0105), (.0186, -.0095), (.0186, .0095), (.0170, .0105), (.0010, .0105)], at(0, .1010, .1040), Z_, g, GB, 40)                       # round breech that turns the cell to the bore
    for i in range(16):
        q = 2 * math.pi * i / 16
        e = X_ * math.cos(q) + Y_ * math.sin(q)
        box(M, (at(0, .1010, .1040) + e * .0186, np.cross(Z_, e), Z_, e), (.0036, .0130, .0016), g, GB, .0005, 1)
    lathe(M, [(.0120, .0105), (.0120, .0120), (.0104, .0130), (.0008, .0130)], at(0, .1010, .1040), Z_, S.mat("panel2"), GB, 32)
    lathe(M, [(.0086, .0131), (.0086, .0135), (.0066, .0135), (.0066, .0131)], at(0, .1010, .1040), Z_, S.mat("light"), GB, 30, wear=False, caps=(False, False))
    # --- open sights on two stalks beside the magazine line
    open_sight(M, S, -.0560, .1420, .1240, h=.0120)
    slab(M, [(-.066, .0960), (-.046, .0960), (-.046, .1250), (-.066, .1250)], .0162, .0200, g, GB, .0010, mirror=True)
    block(M, 0, -.0560, .1262, .0380, .0200, .0030, g, GB, .0010)
    slab(M, [(.128, .0950), (.156, .0930), (.151, .1250), (.133, .1250)], -.0090, .0090, g, GB, .0018)
    # --- stubby barrel in a jacket with cooling holes
    turned(M, [(.0084, 0), (.0084, .092)], .150, BORE, S.mat("steel"), GB, 24, caps=(False, False))
    roof, floor = shroud(M, S, .156, .222, BORE, .0170, .0190, .0190, 4, 0)
    flank(M, S, roof, .159, .219, BORE + .0092, BORE + .0180, "gun", th=.0020, art=S.art(line=.0026, bolts=.0014))
    flank(M, S, floor, .159, .214, BORE - .0190, BORE - .0056, "panel2", th=.0024, bot=[(.159, BORE - .0190), (.190, BORE - .0190), (.214, BORE - .0130)], art=lambda d: (S.art(line=.0030, bolts=.0015)(d), d.scuffs(4, (.008, .022))))
    turned(M, [(.0118, 0), (.0164, .0016), (.0164, .0070), (.0140, .0092), (.0140, .0220), (.0126, .0240), (.0072, .0240), (.0066, .0200), (.0066, .002), (.0004, .002)], .221, BORE, g, GB, 34, caps=(False, False))
    for i in range(8):
        q = 2 * math.pi * i / 8
        e = X_ * math.cos(q) + Z_ * math.sin(q)
        box(M, (at(0, .2368, BORE) + e * .0138, np.cross(MUZZLE, e), MUZZLE, e), (.0034, .0110, .0014), dk, GB, .0004, 1)
    # --- vertical front grip
    slab(M, [(.104, .0420), (.146, .0420), (.142, .0330), (.108, .0330)], -.0135, .0135, g, GB, .0020)
    d = Duct([(.1260, .0360), (.1255, .0160), (.1245, -.0080), (.1235, -.0320)], [.0135, .0128, .0132, .0128], [.0150, .0135, .0140, .0140], [.0150, .0138, .0134, .0140], bend=True, n=2.8)
    d.mesh(M, S.mat("grip"), GB, rows=18)
    for s in (1, -1):
        panel(M, S, d, .012, d.L - .008, -.0110, .0110, "inlay", rubbered(art_knurl(.0030)), .0014, .0002, side=s, bev=.0008, step=.006, lip=.002)
    slab(M, [(.1090, -.0310), (.1385, -.0310), (.1400, -.0350), (.1360, -.0400), (.1110, -.0400), (.1075, -.0350)], -.0140, .0140, S.mat("panel2"), GB, .0024, 3)
    # --- firing grip
    grip(M, S, top=(-.004, .040), bot=(-.032, -.060), hw=.0145)
    guard(M, S, .022, .086, .038, .030, .0056)
    trigger(M, S, .046, .0385)
    for s in (1, -1):
        lathe(M, [(.0060, -.001), (.0060, .0026), (.0048, .0036), (.0004, .0036)], at(s * .0186, .006, .0400), s * X_, g, GB, 18)
        block(M, s * .0212, -.0020, .0400, .0032, .0170, .0046, S.mat("panel2"), GB, .0012)
    # --- short folding stock: two bars and a flip-up plate
    ST = "stock"
    lathe(M, [(.0062, -.0230), (.0090, -.0220), (.0090, .0220), (.0062, .0230)], at(0, -.0800, .0760), X_, g, GB, 22)
    for s in (1, -1):
        Duct([(-.078, .0760), (-.110, .0770), (-.150, .0770), (-.166, .0740)], .0032, .0052, .0052, .0014, .0014, bend=True).mesh(M, g, ST, rows=14, x=s * .0186)
        lathe(M, [(.0078, 0), (.0078, .0026), (.0062, .0036), (.0004, .0036)], at(s * .0215, -.0800, .0760), s * X_, S.mat("panel2"), ST, 20)
    slab(M, [(-.160, .0980), (-.170, .0980), (-.176, .0920), (-.173, .0560), (-.177, .0240), (-.170, .0160), (-.161, .0180), (-.163, .0560), (-.160, .0840)], -.0225, .0225, g, ST, .0026, 3)
    slab(M, [(-.169, .1000), (-.177, .0985), (-.184, .0920), (-.181, .0560), (-.185, .0230), (-.179, .0130), (-.169, .0140), (-.175, .0240), (-.171, .0560), (-.174, .0910)], -.0205, .0205, S.mat("rubber"), ST, .0028, 3)
    if S.extras:
        S.extras(M, S, dict(up=body, lo=body, roof=roof, floor=floor))


SMG_BONES = [("gun", None, (0, 0), (.10, 0)), ("mag", "gun", (.060, .112), (-.060, .112)), ("bolt", "gun", (.100, .0905), (.066, .0905)), ("trigger", "gun", (.046, .044), (.046, .020)), ("stock", "gun", (-.080, .076), (-.120, .076)),
             ("muzzle", "gun", (.246, BORE), (.276, BORE)), ("sight", "gun", (-.056, .1340), (-.020, .1340)), ("hand_front", "gun", (.1245, .002), (.1545, .002)), ("eject", "gun", (.062, .076), (.062, .100))]


def build_smg():
    return build_gun("SMG", smg, SMG_BONES, paint=((.066, .070, .080), (.042, .045, .052)), second=((.62, .175, .018), (.44, .110, .012)), accent=((.62, .175, .018), (.46, .115, .012)), mark=(.62, .60, .55), mark2=(.05, .05, .055), wear=-.004, steel=((.040, .043, .050), (.088, .092, .104)))


if __name__ == "__main__":
    finish(build_smg(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
