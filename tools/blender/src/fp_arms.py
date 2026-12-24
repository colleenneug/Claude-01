# ============================================================================
#  FIRST-PERSON ARMS  (id: fp_arms)   what the player sees of themself
#  Both forearms from the elbow down, hands open and at rest.  Left wrist:
#  the glowing display.  Right wrist: a tool rail with three spare cells.
#  Bones carry the Strider's own names, so the same hand animations fit.
# ============================================================================
ID = "fp_arms"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
FB, HB = "DEF-forearm.L", "DEF-hand.L"
ELBOW, WRIST, PALM = vec(.232, .130, -.222), vec(.168, -.145, -.140), vec(-.62, .10, -.78)     # where the left arm rests, seen from the eyes at (0, 0, 0)


def surfaces_():
    s = body_surfaces()
    s["gaunt"] = Limb([(t, arm_c(t), a, b, c, 2.35) for t, a, b, c in (
        (L_UP - .030, .056, .057, .054), (L_UP + .020, .062, .060, .056), (L_UP + .060, .063, .061, .057), (L_UP + .12, .057, .056, .052), (L_UP + .18, .047, .048, .045), (L_ARM + .005, .040, .045, .042))])
    return s


def shells(M, G):
    """Forearm armour: three lapped enamel plates over a gunmetal half-shell."""
    a = lambda k: L_UP + k
    kw = dict(lip=.010, mirror=True, sided=True, back=True)
    plate(M, G, (a(.030), L_ARM - .012), (186, 354), -.002, .008, "gun", FB, bev=.0028, step=.020, lip=.010, mirror=True, sided=True, T1=[(0, L_ARM - .020), (.5, L_ARM - .006), (1, L_ARM - .020)],
          art=lambda d: art_jog(.0085, .0036, .0026, cuts=[[(-1, .28), (-.45, .28), (-.25, .10), (.25, .10), (.45, .28), (1, .28)], [(-.38, -1), (-.38, -.30), (.38, -.30), (.38, -1)]],
                      slots=[(0, -.62, .034, .030, 5, 0)], sink=[(0, .56, .34, .20, 0, .0012)], text=[("S-01" if d.side > 0 else "07", 0, .56, .0062, 0)], rivet=.0140)(d))
    plate(M, G, (a(.034), a(.118)), (4, 176), .000, .0105, "enamel", FB, bev=.0032, step=.018, **kw,
          T0=[(0, a(.050)), (.22, a(.036)), (.36, a(.026)), (.64, a(.026)), (.78, a(.036)), (1, a(.050))], T1=[(0, a(.104)), (.30, a(.118)), (.70, a(.118)), (1, a(.104))], h=lambda p, q: .0025 * bump(q, .5, .30),
          art=lambda d: (art_jog(.0088, .0038, .0028, cuts=[[(-1, .20), (-.60, .20), (-.46, -.05), (-.46, -1)], [(1, .20), (.60, .20), (.46, -.05), (.46, -1)]], accent=((-.30, -.9), (-.30, .9), .0028))(d),
                         d.text("S-01" if d.side > 0 else "07", -.76 * d.w / 2, -.42 * d.t / 2, .0072), d.scuffs(4, (.010, .030))))
    plate(M, G, (a(.110), a(.170)), (6, 174), -.0012, .0098, "enamel", FB, bev=.0030, step=.018, **kw,
          T0=[(0, a(.098)), (.30, a(.110)), (.70, a(.110)), (1, a(.098))], T1=[(0, a(.158)), (.32, a(.170)), (.68, a(.170)), (1, a(.158))], h=lambda p, q: .0020 * bump(q, .5, .30),
          art=lambda d: (art_jog(.0080, .0036, .0026, slots=[(-.74, .02, .018, .024, 4, 0)], cuts=[[(-.50, -1), (-.50, 1)], [(.50, -1), (.50, 1)]])(d),
                         d.scuffs(4, (.008, .026))))
    plate(M, G, (a(.162), L_ARM - .016), (8, 172), -.0024, .0092, "enamel", FB, bev=.0030, step=.018, **kw,
          T0=[(0, a(.150)), (.32, a(.162)), (.68, a(.162)), (1, a(.150))], T1=[(0, L_ARM - .030), (.30, L_ARM - .016), (.70, L_ARM - .016), (1, L_ARM - .030)],
          art=lambda d: (art_jog(.0076, .0034, .0026, cuts=[[(-1, -.1), (-.62, -.1), (-.50, .20), (-.50, 1)], [(1, -.1), (.62, -.1), (.50, .20), (.50, 1)]])(d),
                         d.stripes(np.maximum(d.box(-.78 * d.w / 2, .35 * d.t / 2, .020, .012), .010 - d.rim), .0064, "decal"), d.scuffs(3, (.008, .022))))
    # long side rails, screwed down over the seams between upper and lower shells
    for u in (-2, 182):
        s = [(a(.046) + (L_ARM - .030 - a(.046)) * i / 8, u) for i in range(9)]
        surf_strap(M, G, s, .0068, .0125, .0044, "dark", FB, n=20, mirror=True, art=art_jog(.0032, .0016, 0))
        for i in (0, 2, 4, 6, 8):
            bolt(M, G, s[i][0] + (.006 if i == 0 else -.006 if i == 8 else 0), u, .0110, .0028, "gun", FB, True, 6)


def spine(M, G, rail):
    """Raised ridge on top of the forearm; the right arm carries spare cells on it."""
    a = lambda k: L_UP + k
    plate(M, G, (a(.044), a(.150)), (64, 116), .0110, .0075, "gun", FB, bev=.0024, step=.014, lip=.005, mirror=True,
          U0=[(0, 80), (.14, 64), (.62, 64), (.72, 70), (1, 74)], U1=[(0, 100), (.14, 116), (.62, 116), (.72, 110), (1, 106)], h=lambda p, q: .0035 * (1 - abs(2 * q - 1)),
          art=art_jog(.0048, .0024, .0022, sink=[(0, -.02, .34, .40, 0, .0018)], slots=[(0, -.62, .016, .016, 3, 0)], glow=[(0, -.22, .0130, .0030), (0, -.02, .0130, .0030), (0, .18, .0130, .0030)]))
    # cable from the elbow housing into the cuff, tucked beside the ridge
    for u0, r in ((131, .0040), (139, .0033)):
        P = [(a(.030), u0 + 6, .006), (a(.050), u0, .0135), (a(.100), u0 - 1, .0140), (a(.150), u0, .0128), (a(.190), u0 + 1, .0105), (L_ARM - .030, u0 + 3, .0085), (L_ARM - .012, u0 + 6, .000)]
        tube(M, [G.P(t, u) + G.N(t, u) * o for t, u, o in P], r, "hose", FB, 9, 40, mirror=True)
    for t in (a(.076), a(.128), a(.184)):
        box(M, on(G, t, 135, .0140, up=unit(WR - EL)), (.0190, .0085, .0075), "dark", FB, .0018, 2, mirror=True)
        bolt(M, G, t, 126.5, .0155, .0022, "gun", FB, True, 6)
    if rail:
        for i, t in enumerate((a(.168), a(.186), a(.204))):               # right wrist: three spare power cells in clips
            p, x, y, n = on(G, t, 90, .0120, up=unit(WR - EL))
            box(M, (p, x, y, n), (.0400, .0140, .0060), "dark", FB, .0016, 2, mirror="R")
            lathe(M, [(.0034, -.0175), (.0056, -.0160), (.0056, -.0085), (.0050, -.0078), (.0050, .0078), (.0056, .0085), (.0056, .0160), (.0034, .0175)], p + n * .0062, x, "brass", FB, 16, mirror="R")
            lathe(M, [(.0052, -.0072), (.0053, 0), (.0052, .0072)], p + n * .0062, x, "light", FB, 16, mirror="R", wear=False, caps=(False, False))


def display(M, G):
    """Left wrist: a hooded screen on a hinge, three keys and a dial."""
    p, x, y, n = on(G, L_UP + .188, 90, .0098, up=unit(WR - EL))
    fr = (p, x, y, n)
    at = lambda i, j, k: p + x * i + y * j + n * k
    box(M, (at(0, 0, .0010), x, y, n), (.0560, .0640, .0100), "dark", FB, .0030, 3)
    plate(M, Flat((at(0, 0, .0060), x, y, n)), (-.0330, .0330), (-.0300, .0300), 0, .0062, "gun", FB, bev=.0020, step=.010, lip=.004, U0=[(0, -.0240), (.10, -.0300), (.86, -.0300), (1, -.0230)], U1=[(0, .0240), (.10, .0300), (.86, .0300), (1, .0230)],
          art=lambda d: (art_jog(0, .0022, .0020)(d), d.sink(d.box(0, .0040, .0470, .0420, 0, .0030), .0030, .0010), d.paint("cut", d.box(0, .0040, .0470, .0420, 0, .0030), .8)))

    def ui(d):
        """Readings: heartbeat, compass ring, ammunition bars and a small map."""
        d.paint("cut", d.box(0, 0, d.w, d.t), 1.0)
        d.paint("glow", np.maximum(d.box(0, 0, d.w - .003, d.t - .003), np.abs((d.y / .0016) % 1 - .5) * .0016 - .0003), .035)
        w = .0009
        r = np.hypot(d.x + .0100, d.y - .0060)
        a_ = np.degrees(np.arctan2(d.y - .0060, d.x + .0100))
        d.paint("glow", np.abs(r - .0082) - w * .6, 1.0, .0004)
        d.paint("glow", np.maximum(np.abs(r - .0066) - w * .9, np.abs((a_ % 30) - 15) - 6), .7, .0004)
        d.paint("glow", d.path([(-.0100, .0010), (-.0072, .0062), (-.0100, .0048), (-.0128, .0062), (-.0100, .0110)], True) - w * .5, 1.0, .0004)
        for i in range(7):
            d.paint("glow", d.box(.0085 + .0000 * i, .0135 - .0026 * i, (.0190, .0130, .0165, .0085, .0190, .0110, .0150)[i], .0012), (1.0, .7, .7, .7, 1.0, .7, .7)[i], .0003)
        q = [(-.0200 + .0010 * i, -.0105 + .0036 * (math.exp(-((i - 13) / 1.1) ** 2) - .45 * math.exp(-((i - 15.5) / 1.0) ** 2) + math.exp(-((i - 29) / 1.1) ** 2) - .45 * math.exp(-((i - 31.5) / 1.0) ** 2))) for i in range(41)]
        d.paint("glow", d.path(q) - w * .55, 1.0, .0004)
        for i in range(12):
            d.paint("glow", d.box(-.0190 + .00345 * i, -.0168, .0024, .0024), 1.0 if i < 9 else .25, .0003)

    plate(M, Flat((at(0, .0040, .0119), x, y, n)), (-.0200, .0200), (-.0225, .0225), 0, .0012, "dark", FB, bev=.0005, step=.0100, lip=.0014, art=ui)
    for i in range(3):
        box(M, (at(-.0165 + .0115 * i, -.0262, .0132), x, y, n), (.0085, .0050, .0040), ("light", "enamel", "enamel")[i], FB, .0012, 2)
    lathe(M, [(.0050, -.002), (.0050, .0032), (.0042, .0044), (.0012, .0046)], at(.0190, -.0262, .0124), n, "brass", FB, 18)
    for s in (-1, 1):                                                     # hinge knuckles and guard rails
        box(M, (at(s * .0300, .0030, .0125), x, y, n), (.0036, .0500, .0052), "dark", FB, .0014, 2)
        for q in (-.0170, .0230):
            lathe(M, [(.0019, 0), (.0019, .0010), (.0012, .0016), (.0004, .0017)], at(s * .0300, q, .0151), n, "gun", FB, 8, wear=False)
        lathe(M, [(.0034, -.0090), (.0040, -.0084), (.0040, .0084), (.0034, .0090)], at(s * .0180, .0350, .0055), x, "gun", FB, 14)
    surf_strap(M, G, [(L_UP + .188, 60 - 12 * i) for i in range(4)], [(0, .012), (1, .010)], .0300, .0030, "leather", FB, n=9)
    surf_strap(M, G, [(L_UP + .188, 120 + 12 * i) for i in range(4)], [(0, .012), (1, .010)], .0300, .0030, "leather", FB, n=9)


def elbow(M, S, G):
    """Elbow cop on a hinge, with its strap, and the ring where the sleeve ends."""
    e = vec(*arm_c(L_UP)) + vec(0, .004, 0)
    ax, out = unit(WR - EL), unit(-PALM_N * .75 + vec(0, .62, 0))
    out = unit(out - ax * float(out @ ax))
    E = Ball(e + ax * .004, (.068, .060, .064), out=tuple(out), up=tuple(-ax), side=tuple(np.cross(out, -ax)))
    plate(M, E, (-44, 46), (-60, 60), -.002, .010, "enamel", FB, bev=.0032, step=.016, lip=.008, mirror=True, back=True,
          U0=[(0, -28), (.26, -48), (.40, -60), (.62, -60), (.74, -48), (1, -28)], U1=[(0, 28), (.26, 48), (.40, 60), (.62, 60), (.74, 48), (1, 28)],
          h=lambda p, q: .008 * bump(q, .5, .14) * math.sin(math.pi * p), art=art_jog(.0085, .0038, .0032, cuts=[[(-1, .05), (-.42, .05), (-.28, .25), (.28, .25), (.42, .05), (1, .05)]]))
    plate(M, E, (-16, 18), (-24, 24), .0145, .005, "gun", FB, bev=.0020, step=.012, lip=.005, mirror=True, U0=[(0, -12), (.4, -24), (1, -16)], U1=[(0, 12), (.4, 24), (1, 16)], art=art_jog(.0044, .0022, .0020))
    A = S["arm"]
    c, up = vec(*arm_c(L_UP - .046)), unit(EL - SH)
    lathe(M, [(.0470, -.0080), (.0505, -.0060), (.0505, .0050), (.0480, .0070), (.0450, .0070)], c, up, "dark", FB, 44, True, caps=(False, False))
    lathe(M, [(.0465, -.0050), (.0440, -.0062), (.0300, -.0062), (.0285, -.0040), (.0120, -.0040), (.0004, -.0040)], c, up, "rubber", FB, 32, True, caps=(False, False))
    q = unit(np.cross(up, Y_))
    for i in range(12):
        d = q * math.cos(math.pi * i / 6) + np.cross(up, q) * math.sin(math.pi * i / 6)
        lathe(M, [(.0030, 0), (.0030, .0012), (.0021, .0021), (.0006, .0023)], c + d * .0502 - up * .0005, d, "gun", FB, 6, True, wear=False)
    for t, u0 in ((L_UP + .062, 186), (L_UP + .150, 186)):               # leather straps under the forearm
        surf_strap(M, G, [(t, u0 + 168 * i / 14) for i in range(15)], .0066, .0190, .0034, "leather", FB, n=26, mirror=True)
        buckle(M, on(G, t, 262, .0100, up=unit(np.cross(unit(WR - EL), PALM_N))), .0280, .0240, FB, True)


def cuff(M, G):
    """Sealed cuff where the glove locks on: a ribbed gaiter between two rings."""
    ax = unit(WR - EL)
    for k, (t, r, m) in enumerate(((L_ARM - .018, 1.0, "gun"),)):
        plate(M, G, (t, t + .0110), (0, 359.9), .0030, .0050, m, FB, bev=.0016, step=.018, lip=.003, mirror=True, art=art_jog(0, .0016, 0, rivet=.0125 if k == 0 else 0))
    for u in (30, 150, 270):                                              # locking lugs
        box(M, on(G, L_ARM - .010, u, .0092, up=ax), (.0130, .0190, .0056), "brass", FB, .0018, 2, mirror=True)


def knuckles(M, palm):
    """Tactical extras over the shared glove: a knuckle bar, wrist strap and grip pads."""
    oval = lambda w: dict(U0=[(0, -w * .45), (.05, -w * .74), (.16, -w * .94), (.32, -w), (.70, -w), (.86, -w * .93), (.95, -w * .74), (1, -w * .48)], U1=[(0, w * .45), (.05, w * .74), (.16, w * .94), (.32, w), (.70, w), (.86, w * .93), (.95, w * .74), (1, w * .48)])
    plate(M, palm, (.006, .080), (38, 142), .003, .0062, "gun", HB, bev=.0022, step=.010, lip=.006, mirror=True, sided=True,
          U0=[(0, 66), (.10, 54), (.35, 41), (.8, 33), (.94, 36), (1, 44)], U1=[(0, 114), (.10, 126), (.35, 139), (.8, 147), (.94, 144), (1, 136)], h=lambda a, b: .004 * bump(b, .5, .22) * a,
          art=lambda d: (art_jog(.0062, .0026, .0020, cuts=[[(-1, -.1), (-.45, -.1), (-.25, .25), (.25, .25), (.45, -.1), (1, -.1)]], slots=[(-.62, .34, .010, .012, 3, 0), (.62, .34, .010, .012, 3, 0)])(d), d.scuffs(3, (.006, .018))))
    plate(M, palm, (.014, .058), (62, 118), .0092, .0042, "enamel", HB, bev=.0018, step=.009, lip=.005, mirror=True, sided=True,
          U0=[(0, 82), (.12, 70), (.4, 62), (.9, 65), (1, 70)], U1=[(0, 98), (.12, 110), (.4, 118), (.9, 115), (1, 110)],
          art=lambda d: (art_jog(.0046, .0019, .0017, glow=[(0, -.30, .0110, .0020)])(d), d.text("S-01" if d.side > 0 else "07", 0, .18 * d.t / 2, .0056)))
    for nm, J in fingers():
        r = .0122 if nm == "thumb" else .0094 if nm == "f_pinky" else .0106
        for k in range(3):
            a_, b_ = J[k], J[k + 1]
            d = unit(b_ - a_)
            want = -PALM_N if nm != "thumb" else vec(.35, -.55, .5)
            up_ = unit(want - d * float(want @ d))
            f0, f1 = (.40, .90) if k == 0 and nm != "thumb" else (.16, .86) if k < 2 else (.14, .66)
            fl = Limb([(0, tuple(a_ + (b_ - a_) * f0), r, r, r, 2), (1, tuple(a_ + (b_ - a_) * f1), r * .96, r * .96, r * .96, 2)], front=tuple(up_))
            plate(M, fl, (0, 1), (-66, 66), .0008, .0024, ("enamel", "gun", "dark")[k] if nm != "thumb" else ("gun", "enamel", "dark")[k], "DEF-%s.0%d.L" % (nm, k + 1), bev=.0010, step=.0052, lip=.002, mirror=True, **oval(62 if k < 2 else 50),
                  h=lambda p, q: .0009 * bump(q, .5, .22), art=art_jog(.0030 if k < 2 else 0, .0013, 0))
    fs = dict(fingers())
    c = [fs[n][0] - PALM_N * .0140 - HAND * .0015 for n in ("f_index", "f_middle", "f_ring", "f_pinky")]
    pts = [c[0] - Y_ * .013 + PALM_N * .004, *c, c[3] + Y_ * .011 + PALM_N * .004]
    strap(M, pts, [-PALM_N + Y_ * k for k in (-.55, -.22, -.05, .05, .22, .55)], .0155, .0050, "gun", HB, n=22, mirror=True, art=art_jog(.0036, .0018, 0, rivet=.0100))
    for p in c:
        lathe(M, [(.0062, -.001), (.0064, .0016), (.0050, .0034), (.0012, .0040)], p - PALM_N * .0052, -PALM_N, "enamel", HB, 14, True)
    # ribbed gaiter that seals the glove to the cuff and bends with the wrist
    ax = unit(WR - EL)
    way = Limb([(-.040, tuple(WR - ax * .040), .0335, .0375, .0355, 2.1), (-.018, tuple(WR - ax * .018), .0325, .0375, .0355, 2.1), (.006, tuple(WR + HAND * .006), .0305, .0385, .0365, 2.1), (.020, tuple(WR + HAND * .020), .0290, .0425, .0390, 2.3), (.024, tuple(WR + HAND * .024), .0255, .0400, .0365, 2.3)])
    ts = np.linspace(-.040, .024, 53)
    rings = [[way.P(t, 360 * j / 40) + way.N(t, 360 * j / 40) * .0013 * math.sin(2 * math.pi * (t + .040) / .0075) * float(smooth(.024, .014, t)) for j in range(40)] for t in ts]
    grid_tube(M, rings, "rubber", HB, (False, False), None, True, weights=[{FB: 1 - k, HB: k} for k in (float(smooth(-.030, .012, t)) for t in ts)])
    lathe(M, [(.0052, -.001), (.0052, .0022), (.0040, .0034), (.0012, .0036)], way.P(.016, 0) + way.N(.016, 0) * .0010, way.N(.016, 0), "brass", HB, 14, True)
    for i, (t, u) in enumerate(((.040, 238), (.040, 270), (.040, 302), (.066, 246), (.066, 270), (.066, 294), (.084, 262), (.084, 282))):                     # rubber grip studs in the palm
        box(M, on(palm, t, u, .0016, up=HAND), (.0125, .0165, .0026), "rubber", HB, .0011, 1, mirror=True)
    for nm, J in fingers():
        if nm == "thumb":
            continue
        for k, f in ((1, .55), (2, .50)):                                # finger pads
            a_, b_ = J[k], J[k + 1]
            d = unit(b_ - a_)
            n = unit(PALM_N - d * float(PALM_N @ d))
            r = .0092 if nm == "f_pinky" else .0104
            box(M, (a_ + (b_ - a_) * f + n * r * .93, np.cross(d, n), d, n), (r * 1.25, r * 1.35, .0022), "rubber", "DEF-%s.0%d.L" % (nm, k + 1), .0009, 1, mirror=True)


def seat(objects, joints):
    """Turn the arms from the modelling pose into the player's view, each side as one rigid piece."""
    a, b = unit(WR - EL), unit(WRIST - ELBOW)
    pn, pt = unit(PALM_N - a * float(PALM_N @ a)), unit(PALM - b * float(PALM @ b))
    R = np.stack([b, pt, np.cross(b, pt)], 1) @ np.stack([a, pn, np.cross(a, pn)], 1).T
    go = lambda P: (np.asarray(P, float) - WR) @ R.T + WRIST
    for o in objects:
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        s = np.where(co[:, :1] < 0, -1.0, 1.0)
        co[:, :1] *= s
        co = go(co)
        co[:, :1] *= s
        o.data.vertices.foreach_set("co", co.ravel())
        o.data.update()
    return {k: (go(p), go(q)) for k, (p, q) in joints.items()}


def build_fp_arms():
    new_scene("First-Person Arms")
    CANVASES.reset()
    mats = soldier_materials(dust=0.0, grime=.80)
    S = surfaces_()
    G = S["gaunt"]
    suit, suit_hi = undersuit(S, mats, voxel=.0075, spans=[("arm", L_UP - .050, L_ARM + .012, 44, 40, True)], tight_at=lambda t, z, P: np.maximum(np.maximum(smooth(L_UP - .030, L_UP - .044, t), smooth(L_ARM - .030, L_ARM - .012, t)), smooth(.034, .012, np.abs(t - L_UP - .004))))
    M, H = Mesh(), Mesh()
    M.fine = .80
    shells(M, G)
    spine(M, G, True)
    display(M, G)
    elbow(M, S, G)
    cuff(M, G)
    H.density, H.fine = 1.45, .75
    knuckles(H, gloves(H, mats, .0050))
    a, h = M.build("Arms", mats), H.build("Hands", mats)
    sets = {"arms_armour": [(a["hard"], None), (h["hard"], None)], "arms_soft": [(suit, suit_hi), (a["soft"], None), (h["soft"], None)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    J = {"forearm.L": (EL, WR), "hand.L": (WR, WR + HAND * .085 * HK)}
    for nm, q in fingers():
        for k in range(3):
            J["%s.0%d.L" % (nm, k + 1)] = (q[k], q[k + 1])
    J = seat(every, J)
    CANVASES.finish(every, mats.values())
    for ps in sets.values():
        for o, hi in ps:
            if hi is None:
                even_normals(o)
    up = lambda n: None if n == "forearm.L" else "forearm.L" if n == "hand.L" else "hand.L" if n.endswith(".01.L") else n[:-3] + str(int(n[-3]) - 1) + ".L"
    rig = machine_rig("FirstPersonArms", [("DEF-root", None, (0, .10, -.20), (0, 0, -.20))] + [("DEF-" + n, "DEF-" + up(n) if up(n) else "DEF-root", p, q) for n, (p, q) in J.items()])
    for o in (suit, suit_hi):
        o.vertex_groups.clear()
    skin_sleeve([suit], J)
    return dict(rig=rig, sets=sets, mats=mats, parts=[o for ps in sets.values() for o, _ in ps], detail=[suit_hi])


def skin_sleeve(obs, J):
    """The sleeve follows the forearm and gives way over the last three centimetres before the hand."""
    e, w = (np.array(v) for v in J["forearm.L"])
    ax, L = unit(w - e), float(np.linalg.norm(w - e))
    for ob in obs:
        weigh(ob, lambda p: (lambda k: {FB: 1 - k, HB: k})(float(smooth(L - .012, L + .018, float((p - e) @ ax)))))


if __name__ == "__main__":
    finish(build_fp_arms(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
