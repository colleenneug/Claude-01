# ============================================================================
#  GRENADE LAUNCHER  (id: grenade_launcher)   0.66 m, six rounds in a turning cylinder
#  Bones: gun, cylinder (turns 60 degrees a shot), sight_leaf (flips), trigger; the rest are marks.
# ============================================================================
ID = "grenade_launcher"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
AXIS, RING, GR = .0720, .0345, .0168
BORE = AXIS + RING
CF, CB = .176, .064                                                      # front and back of the cylinder


def grenade(M, S, x, z, bone):
    """Fat round: brass base, lit body behind dark bands, domed nose."""
    m, dk, li = S.mat("steel"), S.mat("dark"), S.mat("light")
    f, L = CB + .0030, CF - CB - .0060
    turned(M, [(GR * .92, 0), (GR * 1.04, .0010), (GR * 1.04, .0040), (GR * .98, .0050), (GR * .98, L * .26), (GR * .92, L * .28)], f, z, m, bone, 28, x=x, caps=(True, False))
    turned(M, [(GR * .90, L * .27), (GR * .90, L * .74)], f, z, li, bone, 28, x=x, wear=False, caps=(False, False))
    for k in (.40, .56):
        turned(M, [(GR * .90, L * k), (GR * .97, L * (k + .008)), (GR * .97, L * (k + .042)), (GR * .90, L * (k + .050))], f, z, dk, bone, 28, x=x, caps=(False, False))
    for i in range(6):
        q = 2 * math.pi * i / 6
        e = X_ * math.cos(q) + Z_ * math.sin(q)
        box(M, (at(x, f + L * .50, z) + e * GR * .91, np.cross(MUZZLE, e), MUZZLE, e), (.0030, L * .48, .0022), dk, bone, .0005, 1)
    turned(M, [(GR * .92, L * .73), (GR * .99, L * .74), (GR * .99, L * .82), (GR * .88, L * .90), (GR * .60, L * .97), (GR * .10, L)], f, z, S.mat("panel2"), bone, 28, x=x)


def grenade_launcher(M, S, glasses):
    g, dk, br = S.mat("gun"), S.mat("dark"), S.mat("steel")
    CY = "cylinder"
    # --- cylinder: two scalloped discs on a core, six rounds lying open between them
    for f0, f1 in ((CB - .0010, CB + .0130), (CF - .0200, CF)):
        for i in range(6):
            q = math.pi / 2 + i * math.pi / 3
            turned(M, [(GR + .0008, 0), (GR + .0020, -.0008), (GR + .0064, 0), (GR + .0072, .0010), (GR + .0072, f1 - f0 - .0010), (GR + .0064, f1 - f0), (GR + .0020, f1 - f0 + .0008), (GR + .0008, f1 - f0), (GR + .0008, 0)], f0, AXIS + math.sin(q) * RING, g, CY, 32, x=math.cos(q) * RING, caps=(False, False))
        turned(M, [(.0060, 0), (.0250, 0), (.0262, .0010), (.0262, f1 - f0 - .0010), (.0250, f1 - f0), (.0060, f1 - f0)], f0, AXIS, g, CY, 30)
        for i in range(6):
            q = i * math.pi / 3
            e = X_ * math.cos(q + math.pi / 6 * 0) + Z_ * math.sin(q)
            box(M, (at(0, (f0 + f1) / 2, AXIS) + e * .0420, np.cross(MUZZLE, e), MUZZLE, e), (.0120, f1 - f0 - .0014, .0180), g, CY, .0020, 2)
            pin_at = at(0, f1, AXIS) + e * .0410
            lathe(M, [(.0026, 0), (.0026, .0010), (.0018, .0016), (.0003, .0016)], pin_at, MUZZLE, br, CY, 10)
    turned(M, [(.0140, 0), (.0140, CF - CB)], CB, AXIS, dk, CY, 24, caps=(False, False))
    for i in range(6):
        q = math.pi / 2 + i * math.pi / 3
        grenade(M, S, math.cos(q) * RING, AXIS + math.sin(q) * RING, CY)
        a = i * math.pi / 3
        e = X_ * math.cos(a) + Z_ * math.sin(a)
        box(M, (at(0, (CB + CF) / 2, AXIS) + e * .0460, np.cross(MUZZLE, e), MUZZLE, e), (.0080, CF - CB - .020, .0070), S.mat("panel"), CY, .0018, 2)
    # --- frame: back plate, front plate, top strap and lower rail
    back = straight([(-.078, .0170, .046, .1180), (-.056, .0230, .038, .1290), (.030, .0270, .030, .1360), (.0600, .0290, .020, .1410)], AXIS, .0110, .0080)
    back.mesh(M, dk)
    k = dict(th=.0050, bev=.0018)
    flank(M, S, back, -.070, .052, .0480, .1160, "panel", side=1, **k, top=[(-.070, .1040), (-.048, .1160), (.052, .1160)], bot=[(-.070, .0560), (-.040, .0480), (.052, .0400)], front=[(.0400, .052), (.1160, .052)],
          art=lambda d: (S.art(line=.0050, bolts=.0026, cuts=[[(-1, -.16), (-.12, -.16), (.12, .24), (1, .24)]])(d), d.text("LIVE", -.22 * d.w, .10 * d.t, .0090), d.text("40 MM", .16 * d.w, -.22 * d.t, .0070), d.stripes(np.maximum(d.box(-.24 * d.w, -.38 * d.t, .046, .011), .0050 - d.rim), .0110, "accent"), d.scuffs(6, (.010, .036))))
    flank(M, S, back, -.070, .052, .0480, .1160, "panel", side=-1, **k, top=[(-.070, .1040), (-.048, .1160), (.052, .1160)], bot=[(-.070, .0560), (-.040, .0480), (.052, .0400)],
          art=lambda d: (S.art(line=.0050, bolts=.0026, cuts=[[(-1, .24), (-.12, .24), (.12, -.16), (1, -.16)]])(d), d.text(S.words[0], .04 * d.w, .06 * d.t, .0050), d.text(S.words[1], .10 * d.w, -.30 * d.t, .0050), d.stripes(np.maximum(d.box(.10 * d.w, .34 * d.t, .060, .012), .0050 - d.rim), .0110, "accent"), d.scuffs(6, (.010, .036))))
    turned(M, [(.0060, 0), (.0520, 0), (.0536, .0012), (.0536, .0066), (.0520, .0078), (.0060, .0078)], .0530, AXIS, g, GB, 48)
    front = straight([(.1800, .0290, .020, .1410), (.2060, .0270, .030, .1380), (.2300, .0230, .060, .1330)], AXIS, .0110, .0100)
    front.mesh(M, dk)
    flank(M, S, front, .183, .224, .0560, .1200, "panel", th=.0044, bev=.0016, bot=[(.183, .0480), (.224, .0700)], art=lambda d: (S.art(line=.0040, bolts=.0022)(d), d.stripes(np.maximum(d.box(0, 0, .020, .030), .005 - d.rim), .0100, "accent"), d.scuffs(3, (.008, .024))))
    strap = straight([(.034, .0125, .1330, .1500), (.052, .0140, .1330, .1520), (.196, .0140, .1330, .1520), (.216, .0120, .1300, .1480)], .142, .0040, .0020)
    strap.mesh(M, g)
    flank(M, S, strap, .056, .190, .1350, .1465, "panel", th=.0026, art=lambda d: (S.art(line=.0030, bolts=.0016)(d), d.stripes(np.maximum(d.box(0, 0, .050, .012), .0030 - d.rim), .0070, "accent"), d.scuffs(3, (.008, .024))))
    low = straight([(.036, .0120, .0020, .0180), (.056, .0130, -.0020, .0140), (.186, .0130, -.0020, .0140), (.212, .0120, .0060, .0260)], .008, .0020, .0050)
    low.mesh(M, g)
    # --- short fat barrel
    turned(M, [(.0300, 0), (.0300, .0200), (.0270, .0250), (.0262, .1180), (.0300, .1210), (.0312, .1230), (.0312, .1520), (.0296, .1545), (.0216, .1545), (.0204, .1480), (.0204, .0300), (.0010, .0300)], .224, BORE, g, GB, 48, caps=(False, False))
    for i in range(5):
        turned(M, [(.0264, 0), (.0296, .0010), (.0296, .0050), (.0264, .0060)], .256 + i * .0118, BORE, dk, GB, 40, caps=(False, False))
    turned(M, [(.0314, 0), (.0326, .0008), (.0326, .0102), (.0314, .0110)], .3560, BORE, S.mat("panel2"), GB, 44, caps=(False, False))
    for i in range(10):
        q = 2 * math.pi * i / 10
        e = X_ * math.cos(q) + Z_ * math.sin(q)
        box(M, (at(0, .3440 + .0060, BORE) + e * .0316, np.cross(MUZZLE, e), MUZZLE, e), (.0070, .0080, .0020), dk, GB, .0006, 1)
    # --- chunky front grip under a tray
    tray = straight([(.226, .0190, .0520, .0740), (.336, .0180, .0560, .0740)], .064, .0030, .0070)
    tray.mesh(M, g)
    flank(M, S, tray, .236, .328, .0590, .0720, "panel2", th=.0030, art=lambda d: (S.art(line=.0034, bolts=.0018)(d), d.scuffs(4, (.008, .024))))
    fg = Duct([(.278, .0560), (.2805, .0300), (.2840, .0000), (.2870, -.0280)], [.0180, .0168, .0174, .0168], [.0215, .0192, .0200, .0204], [.0205, .0190, .0186, .0200], bend=True, n=2.8)
    fg.mesh(M, S.mat("grip"), GB, rows=22)
    for s in (1, -1):
        panel(M, S, fg, .014, fg.L - .010, -.0155, .0150, "inlay", rubbered(art_knurl(.0036)), .0018, .0002, side=s, bev=.0010, step=.006, lip=.002)
    slab(M, [(.2640, -.0270), (.3100, -.0300), (.3110, -.0370), (.2650, -.0340)], -.0186, .0186, g, GB, .0026, 3)
    # --- grip, guard, trigger
    grip(M, S, top=(-.020, .042), bot=(-.052, -.064), hw=.0168)
    Duct([(-.004, .0480), (-.002, .0330), (.004, .0150), (.016, .0090), (.034, .0110), (.042, .0280), (.044, .0380)], .0070, .0019, .0019, .0009, .0009, bend=True).mesh(M, g, GB, rows=32)
    trigger(M, S, .022, .0400)
    for s in (1, -1):
        lathe(M, [(.0068, -.001), (.0068, .0030), (.0055, .0040), (.0004, .0040)], at(s * .0232, -.030, .0480), s * X_, g, GB, 18)
        block(M, s * .0262, -.0390, .0480, .0036, .0190, .0052, S.mat("panel2"), GB, .0012)
    pin(M, -.060, .0540, .0205, .0040, "steel")
    pin(M, .044, .1230, .0275, .0034, "steel")
    # --- flip-up ladder sight
    LF = "sight_leaf"
    slab(M, [(.150, .1510), (.184, .1510), (.182, .1580), (.152, .1580)], -.0130, .0130, g, GB, .0020)
    lathe(M, [(.0036, -.0160), (.0050, -.0150), (.0050, .0150), (.0036, .0160)], at(0, .1600, .1600), X_, br, LF, 16)
    fr = (at(0, .1600, .1880), X_, Z_, Y_)
    for s in (1, -1):
        box(M, (at(s * .0125, .1600, .1880), X_, Z_, Y_), (.0040, .0580, .0050), g, LF, .0010, 2)
    for i, z in enumerate((.1640, .1770, .1880, .1980, .2070, .2170)):
        box(M, (at(0, .1600, z), X_, Z_, Y_), (.0230, .0018 if 0 < i < 5 else .0044, .0034), g, LF, .0005, 1)
        if 0 < i < 5:
            lathe(M, [(.0014, 0), (.0014, .0005), (.0002, .0007)], at(0, .1583, z), Y_, S.mat("light"), LF, 10, wear=False)
    glasses.append(([at(a, .1600, z) for a, z in ((-.0106, .1660), (.0106, .1660), (.0106, .2150), (-.0106, .2150))], LF))
    slab(M, [(.3360, BORE + .0300), (.3500, BORE + .0300), (.3470, BORE + .0440), (.3400, BORE + .0440)], -.0026, .0026, g, GB, .0008)
    # --- short stock
    beam = straight([(-.236, .0150, .0760, .1080), (-.100, .0165, .0700, .1160), (-.074, .0165, .0660, .1160)], .095, .0060, .0050)
    beam.mesh(M, g)
    flank(M, S, beam, -.224, -.096, .0800, .1040, "panel", th=.0040, bev=.0015, art=lambda d: (S.art(line=.0044, bolts=.0024)(d), d.stripes(np.maximum(d.box(.28 * d.w * d.side, 0, .030, .030), .0050 - d.rim), .0100, "accent"), d.scuffs(5, (.010, .032))))
    Duct([(-.080, .0580), (-.130, .0450), (-.180, .0270), (-.236, .0160)], [.0130, .0110, .0110, .0130], .0068, .0068, .0026, .0026, bend=True).mesh(M, g, GB, rows=18)
    slab(M, [(-.222, .1100), (-.242, .1100), (-.242, .0060), (-.226, .0060), (-.216, .0300), (-.214, .0780)], -.0150, .0150, g, GB, .0028, 3)
    butt(M, S, -.240, .0050, .1120, .0170, GB, pad=.024, ribs=6)
    slab(M, [(-.216, .1080), (-.112, .1150), (-.120, .1230), (-.208, .1180)], -.0120, .0120, S.mat("rubber"), GB, .0032, 3)
    if S.extras:
        S.extras(M, S, dict(up=back, lo=back, roof=strap, floor=low, arm=beam))


GRENADE_BONES = [("gun", None, (0, 0), (.10, 0)), ("cylinder", "gun", (CB, AXIS), (CF, AXIS)), ("sight_leaf", "gun", (.160, .160), (.160, .215)), ("trigger", "gun", (.022, .044), (.022, .020)),
                 ("muzzle", "gun", (.382, BORE), (.412, BORE)), ("sight", "gun", (.120, .1880), (.150, .1880)), ("hand_front", "gun", (.283, .010), (.313, .010))]


def build_grenade_launcher():
    return build_gun("Grenade Launcher", grenade_launcher, GRENADE_BONES, paint=((.080, .085, .096), (.054, .058, .067)), second=((.72, .45, .025), (.55, .33, .016)), accent=((.74, .47, .025), (.56, .34, .016)), glow=(.55, .85, .05), mark=(.68, .66, .60), mark2=(.05, .05, .055), wear=.0, steel=((.044, .047, .054), (.098, .102, .113)), power=0.9)


if __name__ == "__main__":
    finish(build_grenade_launcher(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
