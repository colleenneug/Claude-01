# ============================================================================
#  ROCKET LAUNCHER  (id: launcher)   1.12 m, two tubes in one armoured shroud
#  Bones: gun, rocket_1, rocket_2 (slide out of the back), screen (folds), trigger; the rest are marks.
# ============================================================================
ID = "launcher"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BORE, UP, DN, R = .1600, .1990, .1210, .0345


def rocket(M, S, z, bone):
    """Rocket lying in its open cradle: nozzle, folded fins, banded body; the nose is already in the tube."""
    g, dk, br, li = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light")
    f, r = -.372, .0290
    turned(M, [(.0060, .012), (.0110, .004), (.0190, -.0010), (.0206, 0), (.0206, .0060), (.0176, .0090), (.0176, .0200), (r * .94, .0300), (r, .0325), (r, .3500), (r * .80, .3900), (r * .30, .4300), (.0004, .4360)], f, z, S.mat("rocket"), bone, 40)
    turned(M, [(.0106, .0046), (.0066, .0116), (.0004, .0118)], f, z, li, bone, 24, wear=False)
    for a, w, m, up in ((.0400, .0070, li, .0004), (.0560, .0200, S.mat("panel2"), .0009), (.0900, .0040, br, .0012), (.1300, .0036, dk, .0008), (.1900, .0300, S.mat("panel2"), .0009), (.2300, .0040, br, .0012), (.2440, .0070, li, .0004)):
        turned(M, [(r + .0001, 0), (r + up, .0006), (r + up, w - .0006), (r + .0001, w)], f + a, z, m, bone, 40, wear=m in (br, dk), caps=(False, False))
    for i in range(4):                                                                                             # folded tail fins
        q = math.pi / 2 * i + math.pi / 4
        e = X_ * math.cos(q) + Z_ * math.sin(q)
        box(M, (at(0, f + .0230, z) + e * .0250, np.cross(MUZZLE, e), MUZZLE, e), (.0034, .0420, .0170), S.mat("panel2"), bone, .0010, 2)
        box(M, (at(0, f + .0560 + .0340, z) + e * (r + .0024), np.cross(MUZZLE, e), MUZZLE, e), (.0060, .0600, .0044), dk, bone, .0012, 1)


def launcher(M, S, glasses):
    g, dk, br = S.mat("gun"), S.mat("dark"), S.mat("steel")
    # --- two launch tubes, open at both ends
    for z in (UP, DN):
        turned(M, [(R - .0050, .010), (R - .0046, 0), (R + .0010, -.0010), (R + .0060, .0010), (R + .0060, .0200), (R, .0230), (R, .5700), (R + .0050, .5730), (R + .0050, .6040), (R + .0010, .6070), (R - .0040, .6060), (R - .0050, .5940), (R - .0050, .1600), (.0010, .1600)], -.070, z, g, GB, 44, caps=(False, False))
        turned(M, [(R - .0052, .012), (R - .0052, .0900), (.0010, .0910)], -.070, z, dk, GB, 40, caps=(False, False))
        for f in (.440, .470):
            turned(M, [(R + .0002, 0), (R + .0034, .0010), (R + .0034, .0080), (R + .0002, .0090)], f, z, br if f > .45 else g, GB, 40, caps=(False, False))
    rocket(M, S, UP, "rocket_1")
    rocket(M, S, DN, "rocket_2")
    # --- armoured shroud round both
    H0, H1 = DN - R - .0070, UP + R + .0070
    sh = straight([(-.062, .0400, H0 + .004, H1 - .004), (-.046, .0450, H0, H1), (.060, .0460, H0 - .002, H1 + .002), (.350, .0450, H0, H1), (.396, .0410, H0 + .006, H1 - .006)], BORE, .0240, .0240)
    sh.mesh(M, dk)
    k = dict(th=.0068, bev=.0022)
    P0, P1 = H0 + .0300, H1 - .0300
    flank(M, S, sh, .134, .386, P0, P1, "panel", side=1, **k, top=[(.134, P1 - .016), (.154, P1), (.340, P1), (.386, P1 - .030)], bot=[(.134, P0), (.356, P0), (.386, P0 + .020)], front=[(P0, .366), (P0 + .024, .386), (P1, .386)], back=[(P0, .148), (P0 + .022, .134), (P1, .138)],
          art=lambda d: (S.art(line=.0062, bolts=.0032, cuts=[[(-1, .24), (-.34, .24), (-.22, -.20), (1, -.20)]], slots=[(-.74, -.44, .034, .016, 4, 90)])(d), d.stripes(np.maximum(d.box(.0, -.36 * d.t, d.w * .62, .0160), .0062 - d.rim), .0180, "accent"), d.text("WARNING", .10 * d.w, .22 * d.t, .0120), d.text("BACK BLAST AREA", .08 * d.w, .04 * d.t, .0062), d.scuffs(10, (.016, .060)), d.scrapes(3, (.020, .050))))
    flank(M, S, sh, -.030, .386, P0, P1, "panel", side=-1, **k, top=[(-.030, P1 - .016), (-.010, P1), (.340, P1), (.386, P1 - .030)], bot=[(-.030, P0), (.356, P0), (.386, P0 + .020)], front=[(P0, .366), (P0 + .024, .386), (P1, .386)],
          art=lambda d: (S.art(line=.0062, bolts=.0032, cuts=[[(-1, -.20), (.16, -.20), (.28, .24), (1, .24)]], slots=[(.80, -.36, .034, .016, 4, 90)])(d), d.stripes(np.maximum(d.box(-.18 * d.w, -.36 * d.t, d.w * .56, .0160), .0062 - d.rim), .0180, "accent"), d.text(S.words[0], -.20 * d.w, .20 * d.t, .0130), d.text("TWIN TUBE 84", -.20 * d.w, .02 * d.t, .0070), d.scuffs(12, (.016, .060)), d.scrapes(4, (.020, .050))))
    # --- open cradle at the back: ring clamps on four long bars, so both rockets are in plain sight
    for z in (UP, DN):
        for f in (-.344, -.206, -.092):
            turned(M, [(.0300, 0), (.0318, -.0010), (.0372, -.0010), (.0384, .0010), (.0384, .0110), (.0372, .0130), (.0318, .0130), (.0300, .0120), (.0300, 0)], f, z, g, GB, 40, caps=(False, False))
            pin(M, f + .006, z, .0380, .0034, "steel")
    for f in (-.344, -.206, -.092):
        slab(M, [(f, DN + .0330), (f + .012, DN + .0330), (f + .012, UP - .0330), (f, UP - .0330)], -.0150, .0150, dk, GB, .0016)
    for z, h in ((UP + .0400, .0090), (DN - .0400, .0090)):
        block(M, 0, -.198, z, .0320, .3080, h, g, GB, .0020)
    for s in (1, -1):
        block(M, s * .0330, -.198, BORE, .0080, .3080, .0140, g, GB, .0020)
        plaque(M, S, .0370, -.330, -.110, BORE - .0060, BORE + .0060, "panel2", side=s, th=.0016, bev=.0008, lip=.002, art=lambda d: d.stripes(.0010 - d.rim, .0140, "decal"))
    plate(M, Flat((at(0, -.198, UP + .0445), X_, MUZZLE, Z_)), (-.1400, .1400), (-.0130, .0130), .0002, .0040, S.mat("panel"), GB, bev=.0014, step=.016, lip=.003, art=lambda d: (S.art(line=.0044, bolts=.0024)(d), d.scuffs(6, (.012, .040))))
    plate(M, TopOf(sh), (.030, .430), (-.0190, .0190), .0006, .0060, S.mat("panel"), GB, bev=.0022, step=.020, lip=.004, art=lambda d: (S.art(line=.0056, bolts=.0030, cuts=[[(-1, -.30), (-.40, -.30), (-.20, .30), (1, .30)]])(d), d.vents(.0, .30 * d.t, .060, .012, 3), d.scuffs(9, (.016, .060))))
    for f in (-.048, .392):                                                                                         # bands
        q = sh.at(f - sh.f0)
        b = straight([(f - .012, q[2] + .0050, H0 - .0030, H1 + .0030), (f + .012, q[2] + .0050, H0 - .0030, H1 + .0030)], BORE, .0260, .0260)
        b.mesh(M, g)
        for z in (UP - .006, DN + .006):
            pin(M, f, z, q[2] + .0050, .0040, "steel")
    # --- targeting screen on a hinged arm, left side
    SC = "screen"
    block(M, .0560, .060, .1960, .0200, .0560, .0300, g, GB, .0030)
    lathe(M, [(.0070, -.0240), (.0086, -.0230), (.0086, .0230), (.0070, .0240)], at(.0700, .060, .1960), MUZZLE, br, SC, 22)
    block(M, .0860, .060, .1960, .0300, .0320, .0110, dk, SC, .0024)
    fr = (at(.1360, .0420, .1980), X_, at(0, .16, .987) / np.linalg.norm(at(0, .16, .987)), None)
    n = np.cross(fr[1], fr[2])
    n = n if n[1] > 0 else -n
    box(M, (fr[0], X_, fr[2], n), (.0880, .0640, .0170), dk, SC, .0040, 3)
    box(M, (fr[0] + n * .0080, X_, fr[2], n), (.0800, .0560, .0060), g, SC, .0020, 2)

    def screen(d):
        d.paint("cut", -np.ones_like(d.x), 1.0)
        r = np.hypot(d.x, d.y)
        d.paint("glow", np.abs(r - .0170) - .0006, 1.0)
        d.paint("glow", np.abs(r - .0100) - .0004, .55)
        for a in (0, 1):
            u, v = (d.x, d.y) if a else (d.y, d.x)
            d.paint("glow", np.maximum(np.abs(u) - .0004, np.maximum(.0060 - np.abs(v), np.abs(v) - .0215)), .9)
        for s in (1, -1):
            for t in (1, -1):
                q = np.minimum(np.maximum(np.abs(d.x - s * .0300) - .0030, np.abs(d.y - t * .0205) - .0005), np.maximum(np.abs(d.x - s * .0330) - .0005, np.abs(d.y - t * .0178) - .0030))
                d.paint("glow", q, .8)
        d.text("LOCK", -.0250, -.0085, .0042, 0, "glow", w=.15)
        d.text("412", .0258, .0080, .0050, 0, "glow", w=.14)
        for i in range(6):
            d.paint("glow", d.box(.0250, -.0060 - i * .0026, .0100 - i * .0012, .0011), .8)
        d.paint("glow", np.maximum(np.abs(d.x - .0040) + np.abs(d.y - .0030) - .0034, 0) - .0001, 1.0)
    side = np.cross(fr[2], n)
    plate(M, Flat((fr[0] + n * .0112, side, fr[2], n)), (-.0245, .0245), (-.0365, .0365), .0002, .0012, S.mat("dark"), SC, bev=.0005, step=.012, lip=.001, art=screen)
    for i in range(4):
        lathe(M, [(.0030, 0), (.0030, .0016), (.0022, .0022), (.0003, .0022)], fr[0] + n * .0085 + side * (.0245 - .0110 * i - .004) - fr[2] * .0290, n, br if i else S.mat("light"), SC, 12, wear=bool(i))
    lens_ring(M, S, fr[0] - n * .0090 + side * .020 + fr[2] * .010, -n, .0080, SC)
    tube(M, [fr[0] - fr[2] * .030 + side * -.020, fr[0] - fr[2] * .048 + side * -.040, at(.0720, .066, .1500), at(.0500, .078, .1480)], .0034, "hose", SC, 8, 26)
    # --- shoulder rest
    slab(M, [(-.214, H0 + .0050), (-.096, H0 + .0050), (-.100, H0 - .016), (-.206, H0 - .016)], -.0260, .0260, g, GB, .0030, 3)
    Duct([(-.226, H0 - .040), (-.206, H0 - .0230), (-.176, H0 - .0150), (-.140, H0 - .0150), (-.108, H0 - .0230), (-.088, H0 - .0400)], .0300, .0080, .0080, .0050, .0050, bend=True, n=3).mesh(M, S.mat("rubber"), GB, rows=30)
    # --- firing grip and front grip
    slab(M, [(-.046, H0 + .002), (.066, H0 + .002), (.060, H0 - .026), (-.036, H0 - .026)], -.0190, .0190, g, GB, .0030)
    grip(M, S, top=(-.012, .054), bot=(-.040, -.058), hw=.0160)
    Duct([(.006, .0560), (.008, .0400), (.014, .0220), (.026, .0160), (.044, .0180), (.052, .0360), (.054, .0560)], .0066, .0018, .0018, .0008, .0008, bend=True).mesh(M, g, GB, rows=30)
    trigger(M, S, .034, .0480)
    for s in (1, -1):
        slab(M, [(-.030, .0560), (.052, .0560), (.052, .0740), (-.030, .0740)], s * .0186, s * .0212, S.mat("panel"), GB, .0010)
    lathe(M, [(.0058, 0), (.0058, .0060), (.0046, .0070), (.0004, .0070)], at(.0212, .036, .0650), X_, S.mat("light"), GB, 18, wear=False)
    slab(M, [(.232, H0 + .002), (.318, H0 + .002), (.308, H0 - .014), (.242, H0 - .014)], -.0180, .0180, g, GB, .0026)
    fg = Duct([(.276, H0 - .010), (.279, H0 - .040), (.284, H0 - .074), (.288, H0 - .108)], [.0160, .0152, .0158, .0152], [.0190, .0170, .0178, .0180], [.0180, .0168, .0164, .0176], bend=True, n=2.8)
    fg.mesh(M, S.mat("grip"), GB, rows=22)
    for s in (1, -1):
        panel(M, S, fg, .018, fg.L - .010, -.0140, .0140, "inlay", rubbered(art_knurl(.0034)), .0016, .0002, side=s, bev=.0009, step=.006, lip=.002)
    slab(M, [(.268, H0 - .106), (.310, H0 - .109), (.310, H0 - .116), (.268, H0 - .113)], -.0168, .0168, g, GB, .0024)
    # --- top sight rail, carry strap loops, blast rings
    rail(M, S, -.020, .100, H1 + .0106, w=.0118)
    slab(M, [(.300, H1 + .004), (.322, H1 + .004), (.318, H1 + .030), (.304, H1 + .030)], .0070, .0110, g, GB, .0012, mirror=True)
    slab(M, [(.306, H1 + .004), (.318, H1 + .004), (.314, H1 + .022), (.309, H1 + .022)], -.0020, .0020, g, GB, .0008)
    for f in (-.330, .404):
        Duct([(f - .008, H0 + .002), (f - .010, H0 - .010), (f, H0 - .016), (f + .010, H0 - .010), (f + .008, H0 + .002)], .0060, .0018, .0018, .0008, .0008, bend=True).mesh(M, g, GB, rows=18)
    slab(M, [(.500, DN + R + .002), (.530, DN + R + .002), (.530, UP - R - .002), (.500, UP - R - .002)], -.0100, .0100, dk, GB, .0020)
    if S.extras:
        S.extras(M, S, dict(up=sh, lo=sh, roof=sh, floor=sh))


LAUNCHER_BONES = [("gun", None, (0, 0), (.10, 0)), ("rocket_1", "gun", (-.370, UP), (-.250, UP)), ("rocket_2", "gun", (-.370, DN), (-.250, DN)), ("screen", "gun", (.060, .196), (.060, .230)), ("trigger", "gun", (.034, .052), (.034, .028)),
                  ("muzzle_1", "gun", (.540, UP), (.570, UP)), ("muzzle_2", "gun", (.540, DN), (.570, DN)), ("sight", "gun", (-.020, 0.2560), (.020, .2560)), ("hand_front", "gun", (.283, .020), (.313, .020))]


def build_launcher():
    return build_gun("Launcher", launcher, LAUNCHER_BONES, paint=((.080, .084, .094), (.054, .057, .066)), second=((.56, .160, .016), (.40, .105, .011)), glow=(.95, .34, .04), accent=((.60, .185, .018), (.44, .125, .012)), mark=(.68, .66, .60), mark2=(.05, .05, .055), wear=.004, steel=((.042, .044, .050), (.092, .095, .104)), power=1.6)


if __name__ == "__main__":
    finish(build_launcher(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
