# ============================================================================
#  COMBAT SHOTGUN  (id: shotgun)   0.80 m, two wide barrels one above the other
#  Bones: gun, pump, trigger, shell_1..5 (in the side holder); the rest are marks.
# ============================================================================
ID = "shotgun"
TEX = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
BORE, LOW = .1080, .0740


def shell(M, S, p, ax, bone, r=.0092, L=.052):
    """Glowing cartridge: brass head, lit body between dark bands, crimped nose."""
    lathe(M, [(r * 1.10, 0), (r * 1.12, .0008), (r * 1.12, .0026), (r * 1.00, .0032), (r * 1.00, L * .30), (r * .96, L * .32)], p, ax, S.mat("steel"), bone, 22, caps=(True, False))
    lathe(M, [(r * .30, -.0002), (r * .30, .0004), (r * .04, .0004)], p, -np.asarray(ax), S.mat("dark"), bone, 12)
    lathe(M, [(r * .93, L * .31), (r * .93, L * .94)], p, ax, S.mat("light"), bone, 22, wear=False, caps=(False, False))
    for k in (.47, .62, .77):
        lathe(M, [(r * .92, L * k), (r * .99, L * (k + .012)), (r * .99, L * (k + .045)), (r * .92, L * (k + .057))], p, ax, S.mat("dark"), bone, 22, caps=(False, False))
    lathe(M, [(r * .92, L * .92), (r * 1.00, L * .93), (r * .98, L * .98), (r * .70, L), (r * .10, L * .985)], p, ax, S.mat("dark"), bone, 22)


def shotgun(M, S, glasses):
    g, dk, br = S.mat("gun"), S.mat("dark"), S.mat("steel")
    # --- armoured receiver
    rc = straight([(-.084, .0180, .054, .1160), (-.062, .0230, .046, .1280), (.040, .0255, .040, .1320), (.110, .0260, .040, .1320), (.150, .0260, .044, .1310), (.162, .0245, .050, .1280)], .086, .0110, .0080)
    rc.mesh(M, dk)
    k = dict(th=.0056, bev=.0020)
    flank(M, S, rc, -.078, .012, .0520, .1190, "panel", side=1, **k, top=[(-.078, .1060), (-.058, .1190), (.012, .1190)], bot=[(-.078, .0620), (-.056, .0520), (.012, .0520)],
          art=lambda d: (S.art(line=.0050, bolts=.0026, cuts=[[(-1, -.16), (.20, -.16), (.50, .24), (1, .24)]])(d), d.text(S.words[1], -.06 * d.w, -.32 * d.t, .0050), d.scuffs(8, (.010, .040)), d.scrapes(3, (.012, .034))))
    flank(M, S, rc, .118, .160, .0520, .1190, "panel", side=1, **k, top=[(.118, .1190), (.146, .1190), (.160, .1110)], bot=[(.118, .0520), (.146, .0520), (.160, .0600)], art=lambda d: (S.art(line=.0050, bolts=.0026, accent=((-.9, -.62), (.9, -.62), .0050))(d), d.scuffs(5, (.010, .030))))
    flank(M, S, rc, .096, .160, .0520, .1190, "panel", side=-1, **k, top=[(.096, .1190), (.146, .1190), (.160, .1110)], bot=[(.096, .0520), (.146, .0520), (.160, .0600)], art=lambda d: (S.art(line=.0050, bolts=.0026, accent=((-.9, -.62), (.9, -.62), .0050), slots=[(0, .54, .024, .012, 3, 0)])(d), d.text("12", 0, .02 * d.t, .0160), d.scuffs(7, (.010, .034))))
    flank(M, S, rc, -.078, .004, .0520, .1190, "panel", side=-1, **k, top=[(-.078, .1060), (-.058, .1190), (.004, .1190)], bot=[(-.078, .0620), (-.056, .0520), (.004, .0520)],
          art=lambda d: (S.art(line=.0050, bolts=.0026, cuts=[[(-1, .24), (-.50, .24), (-.20, -.16), (1, -.16)]])(d), d.text(S.words[0], .02 * d.w, -.30 * d.t, .0038), d.scuffs(8, (.010, .040))))
    chamber(M, S, rc, .012, .086, .0860, .1140)
    flank(M, S, rc, .010, .090, .0500, .0800, "steel", side=-1, th=.0026, art=lambda d: (d.text("CRACK THE HULL", 0, 0, .0056, name="cut"), d.groove(np.abs(d.rim - .0036), .0008, .0006)))
    # --- shell holder on the left with five lit shells
    flank(M, S, rc, .014, .116, .0480, .1220, "gun", side=1, th=.0036, bev=.0012, art=S.art(line=.0036, bolts=0))
    for i in range(5):
        f = .0260 + i * .0195
        x = .0260 + .0036 + .0108
        shell(M, S, at(x, f, .0520), Z_, "shell_%d" % (i + 1), .0088, .060)
        for z, h in ((.0640, .0090), (.0960, .0070)):
            lathe(M, [(.0092, 0), (.0110, .0006), (.0110, h - .0006), (.0092, h)], at(x, f, z), Z_, g, GB, 24, caps=(False, False))
            block(M, x - .0098, f, z + h / 2, .0060, .0120, h, g, GB, .0010, 1)
    block(M, .0390, .065, .0496, .0170, .1000, .0050, g, GB, .0014)
    # --- barrels
    for z, L in ((BORE, .505), (LOW, .490)):
        turned(M, [(.0205, 0), (.0205, .030), (.0176, .036), (.0170, L - .168), (.0186, L - .166), (.0186, L - .150), (.0178, L - .1486), (.0126, L - .1486), (.0122, L - .154), (.0122, L - .260), (.0006, L - .260)], .148, z, g, GB, 40, caps=(False, False))
        turned(M, [(.0179, 0), (.0193, .0010), (.0193, .0060), (.0179, .0070)], .148 + L - .184, z, br, GB, 40, caps=(False, False))
    for f, w in ((.176, .016), (.420, .012)):                                                                              # bands that tie the barrels together
        slab(M, [(f, LOW - .0120), (f + w, LOW - .0120), (f + w, BORE + .0120), (f, BORE + .0120)], -.0205, .0205, dk, GB, .0020)
        for s in (1, -1):
            pin(M, f + w / 2, (BORE + LOW) / 2, .0205, .0030, "steel")
    slab(M, [(.196, LOW + .0080), (.418, LOW + .0080), (.418, BORE - .0080), (.196, BORE - .0080)], -.0060, .0060, dk, GB, .0010)                      # rib between
    # heat shield over the top barrel, with real slots
    for i in range(9):
        f = .200 + i * .0236
        slab(M, [(f, BORE + .0040), (f + .0130, BORE + .0040), (f + .0130, BORE + .0190), (f + .0110, BORE + .0230), (f + .0020, BORE + .0230), (f, BORE + .0190)], .0166, .0208, g, GB, .0010, mirror=True)
    top = straight([(.194, .0205, BORE + .0190, BORE + .0245), (.412, .0205, BORE + .0190, BORE + .0245)], BORE + .021, .0040, .0008)
    top.mesh(M, g)
    for s in (1, -1):
        block(M, s * .0190, .303, BORE + .0030, .0050, .2180, .0060, g, GB, .0012)
    plate(M, TopOf(top), (.006, .212), (-.0090, .0090), .0002, .0026, S.mat("panel"), GB, bev=.0012, step=.012, lip=.003, art=lambda d: (S.art(line=.0036, bolts=.0018)(d), d.vents(0, 0, .060, .008, 2), d.scuffs(6, (.010, .040))))
    slab(M, [(.424, BORE + .0170), (.442, BORE + .0170), (.440, BORE + .0260), (.430, BORE + .0290), (.426, BORE + .0260)], -.0030, .0030, g, GB, .0010)
    lathe(M, [(.0022, 0), (.0022, .0006), (.0003, .0010)], at(0, .4292, BORE + .0262), Y_, S.mat("light"), GB, 12, wear=False)
    # --- chunky pump
    P = "pump"
    pm = straight([(.236, .0250, LOW - .0260, LOW + .0180), (.250, .0290, LOW - .0330, LOW + .0190), (.350, .0290, LOW - .0330, LOW + .0190), (.392, .0260, LOW - .0240, LOW + .0180)], LOW, .0040, .0120)
    pm.mesh(M, dk, P)
    flank(M, S, pm, .246, .384, LOW - .0180, LOW + .0140, "inlay", lambda d: (rubbered(lambda q: None)(d), [d.sink(d.box((i - 4) * d.w * .105, 0, d.w * .046, d.t * .84, 0, .0020), .0022, .0012) for i in range(9)], d.scuffs(4, (.010, .030))), th=.0050, bone=P, bev=.0018)
    plate(M, TopOf(pm, -1), (.020, .108), (-.0150, .0150), .0004, .0040, S.mat("panel"), P, bev=.0014, step=.010, lip=.003, art=S.art(line=.0040, bolts=.0022))
    for f in (.2400, .3880):
        slab(M, [(f - .005, LOW - .0280), (f + .005, LOW - .0280), (f + .005, LOW + .0180), (f - .005, LOW + .0180)], .0225, .0285, br, P, .0012, mirror=True)
    for s in (1, -1):
        block(M, s * .0225, .200, LOW + .0020, .0040, .1100, .0080, br, P, .0010)
    # --- grip, guard, short heavy stock
    grip(M, S, top=(-.006, .044), bot=(-.040, -.062), hw=.0160)
    guard(M, S, .020, .094, .042, .034, .0068)
    trigger(M, S, .050, .0420)
    pin(M, -.030, .0480, .0238, .0036, "steel")
    pin(M, .104, .0470, .0262, .0036, "steel")
    ST = GB
    sk = straight([(-.262, .0180, .0100, .1040), (-.200, .0182, .0340, .1080), (-.140, .0186, .0560, .1130), (-.080, .0190, .0600, .1160)], .085, .0080, .0080)
    sk.mesh(M, g, ST)
    flank(M, S, sk, -.252, -.150, .0480, .0960, "panel", th=.0048, bev=.0018, top=[(-.252, .0930), (-.150, .0960)], bot=[(-.252, .0360), (-.206, .0480), (-.150, .0640)], art=lambda d: (S.art(line=.0048, bolts=.0026)(d), d.stripes(np.maximum(d.box(-.20 * d.w * d.side, 0, .034, .060), .0060 - d.rim), .0100, "decal"), d.scuffs(8, (.012, .040)), d.scrapes(2, (.010, .030))))
    for i, f in enumerate((-.142, -.128, -.114)):
        q = sk.at(f - sk.f0)
        slab(M, [(f, .0580 + i * .0004), (f + .009, .0585 + i * .0004), (f + .009, .1150), (f, .1145)], -.0196, .0196, S.mat("rubber"), ST, .0014)
    butt(M, S, -.262, .0080, .1060, .0190, ST, pad=.022, ribs=6)
    for s in (1, -1):
        slab(M, [(-.268, .1060), (-.256, .1060), (-.256, .0080), (-.268, .0080)], s * .0182, s * .0202, br, ST, .0008)
    # --- top: notch sight and brass opening lever
    block(M, 0, -.0300, .1335, .0240, .0340, .0060, g, GB, .0014)
    slab(M, [(-.0440, .1350), (-.0260, .1350), (-.0290, .1430), (-.0410, .1430)], .0028, .0095, g, GB, .0010, mirror=True)
    for s in (1, -1):
        lathe(M, [(.0016, 0), (.0016, .0005), (.0002, .0007)], at(s * .0060, -.0422, .1400), Y_, S.mat("light"), GB, 10, wear=False)
    slab(M, [(.030, .1325), (.090, .1325), (.084, .1380), (.040, .1380)], -.0060, .0060, br, GB, .0018)
    rail(M, S, .098, .158, .1330, w=.0110)
    if S.extras:
        S.extras(M, S, dict(up=rc, lo=rc, roof=top, floor=pm, arm=sk))


SHOTGUN_BONES = [("gun", None, (0, 0), (.10, 0)), ("bolt", "gun", (.078, .100), (.024, .100)), ("pump", "gun", (.310, LOW), (.250, LOW)), ("trigger", "gun", (.050, .046), (.050, .022))] + [("shell_%d" % (i + 1), "gun", (.0260 + i * .0195, .052), (.0260 + i * .0195, .112)) for i in range(5)] + [
    ("muzzle", "gun", (.510, .091), (.540, .091)), ("sight", "gun", (-.040, .1430), (0, .1430)), ("hand_front", "pump", (.310, .045), (.340, .045)), ("eject", "gun", (.050, .100), (.050, .125))]


def build_shotgun():
    return build_gun("Shotgun", shotgun, SHOTGUN_BONES, paint=((.105, .110, .122), (.070, .074, .084)), glow=(.80, .23, .02), accent=((.42, .26, .07), (.30, .18, .05)), mark=(.60, .58, .52), wear=.012, primer=(.10, .10, .105), steel=((.044, .046, .052), (.098, .101, .110)), power=0.9)


if __name__ == "__main__":
    finish(build_shotgun(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
