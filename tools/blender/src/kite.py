# ============================================================================
#  KITE  (id: kite)   the first ship: one seat, 9.6 m long, 8.6 m across
#  Arrow body, swept-forward wings, bubble canopy, two pale-blue engines.
#  Bones: hull, canopy, engine.L/.R, flap.L/.R, skid.L/.R
# ============================================================================
ID = "kite"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
HL, CN, EN, FP, SK = "hull", "canopy", "engine.L", "flap.L", "skid.L"

BODY = Hull([  # f, x, z, half width, up, down, squareness
    (-.720, 0, .004, .070, .052, .040, 2.6), (-.560, 0, .004, .118, .082, .058, 2.7), (-.260, 0, .000, .150, .108, .076, 2.6), (.060, 0, -.004, .152, .100, .084, 2.5),
    (.320, 0, -.010, .134, .076, .082, 2.4), (.580, 0, -.020, .100, .054, .066, 2.3), (.820, 0, -.032, .056, .032, .040, 2.2), (.985, 0, -.040, .012, .009, .012, 2.0)])
NX, NZ = .205, .010
POD = Hull([(-.800, NX, NZ, .096, .092, .092, 2.1), (-.600, NX, NZ, .116, .112, .108, 2.3), (-.300, NX, NZ, .118, .114, .108, 2.6), (-.040, NX, NZ, .108, .104, .098, 2.9), (.110, NX, NZ, .098, .088, .088, 3.1)])
WING = Wing([(0.0, (.250, .060, .012), .560, .060), (.30, (.430, .190, .004), .420, .044), (.70, (.690, .370, -.010), .270, .026), (1.0, (.880, .510, -.022), .160, .013)])
STRAKE = Wing([(0.0, (.050, .760, -.030), .800, .034), (.5, (.120, .520, -.026), .560, .030), (1.0, (.176, .270, -.020), .330, .024)])
FIN = Wing([(0.0, (.236, -.360, .100), .330, .030), (.6, (.292, -.500, .215), .230, .020), (1.0, (.330, -.590, .290), .150, .012)])
BUBBLE = Bubble(at(0, .270, .046), .330, .270, .088, .112, 2.25)


def tub(p, t):
    """Leave room for the pilot."""
    k = smooth(-.050, .030, t) * (1 - smooth(.430, .520, t))
    if k > 0 and abs(p[0]) < .100 and p[2] > -.030:
        p = p.copy()
        p[2] = p[2] + (-.030 - p[2]) * k
    return p


def fuselage(M, S):
    en, bl, g, dk = "enamel", "blue", S.mat("gun"), S.mat("dark")
    solid(M, BODY, -.715, .975, 40, dk, HL, 32, off=-.006, shape=tub)
    kw = dict(bev=.0013, step=.034, lip=.005)
    P = lambda t, u, m, art, th=.0060, off=-.001, **k: plate(M, BODY, t, u, off, th, m, HL, mirror=True, sided=True, art=art, **{**kw, **k})
    # nose
    P((.800, .978), (1, 179), bl, plating(.10, hatch=0, vent=0, notes=0), T0=[(0, .770), (.25, .8155), (.5, .770), (.75, .8155), (1, .770)])
    P((.5575, .796), (1, 92), en, plating(.110, stripe=[("accent", "x", .55, .16)], words=[("KITE", .06, -.12, .0340, -90, "decal", .20), ("K-01", -.30, .22, .0110, -90)]), T0=[(0, .560), (1, .560)], T1=[(0, .768), (.5, .8135), (1, .7685)])
    P((.5575, .806), (93, 179), en, plating(.120), T1=[(0, .7685), (.5, .8135), (1, .768)])
    # beside the cockpit: a deep side panel with the name on it
    P((-.0615, .556), (46, 100.4), en, plating(.150, hatch=.12, vent=0, notes=.06, stripe=[("accent", "x", -.62, .13), ("accent", "x", -.86, .06)], words=[("RESCUE", .20, .10, .0070, -90)]), U0=[(0, 62), (.12, 58), (.40, 52), (.78, 44), (1, 6)])
    P((-.0615, .556), (101, 179), "enamel", plating(.140, hatch=.30))
    P((.500, .556), (1, 5.5), en, plating(0, edge=0), step=.02)
    # behind the cockpit: raised spine with a blue stripe, flanked by white
    P((-.4435, -.063), (20, 98), en, plating(.120, hatch=.25, vent=.18, wear=.3))
    P((-.4435, -.063), (99, 179), en, plating(.130, hatch=.35))
    P((-.700, -.445), (20, 99), en, plating(.110, vent=.30, soot=((0, -.8, .05),)), T0=[(0, -.690), (1, -.640)])
    P((-.700, -.445), (100, 179), g, plating(.090, vent=.30))
    spine = Hull([(-.700, 0, .046, .030, .026, .02, 2.4), (-.500, 0, .070, .040, .040, .02, 2.6), (-.250, 0, .088, .046, .046, .02, 2.6), (-.040, 0, .080, .046, .050, .02, 2.6), (.030, 0, .060, .040, .044, .02, 2.4)])
    solid(M, spine, -.700, .020, 14, dk, HL, 20, off=-.003)
    for a, b, m in ((-.200, .012, bl), (-.440, -.2015, en), (-.692, -.4415, bl)):
        plate(M, spine, (a, b), (.6, 100), -.001, .0060, m, HL, mirror=True, sided=True, art=plating(.090, hatch=.10, vent=.25 if m == bl else 0, notes=0), **kw)
    for f in (-.150, -.390):                                                 # air scoops on the spine
        box(M, (spine.P(f, 0) + Z_ * .004, X_, MUZZLE, Z_), (.030, .050, .010), g, HL, .003, 2)
        box(M, (spine.P(f, 0) + Z_ * .006 + MUZZLE * .022, X_, MUZZLE, Z_), (.022, .010, .008), dk, HL, .001, 1)
    aerial(M, S, spine.P(-.300, 0) + Z_ * .003, at(0, -.35, 1), .080, HL)
    aerial(M, S, spine.P(-.330, 0) + Z_ * .003, at(0, -.35, 1), .055, HL)
    # sensor nose tip, pitot tubes
    lathe(M, [(.0130, -.012), (.0130, .004), (.0100, .010), (.0040, .013), (.0034, .070), (.0010, .074)], at(0, .985, -.040), MUZZLE, g, HL, 16)
    for s in (1,):
        tube(M, [BODY.P(.700, 100), BODY.P(.700, 100) + X_ * .014 + MUZZLE * .010, BODY.P(.700, 100) + X_ * .016 + MUZZLE * .050], .0018, S.mat("steel"), HL, 6, 10, mirror=True)
    # strake: the blade that joins nose to wing
    solid(M, STRAKE, 0, 1, 6, dk, HL, 20, (-1, 1), off=-.002, mirror=True)
    for a, b, m in ((.02, .98, en),):
        plate(M, STRAKE, (a, b), (.16, .97), -.001, .0045, m, HL, mirror=True, sided=True, art=plating(.120, stripe=[("accent", "x", .78, .10)]), **kw)
        plate(M, STRAKE, (a, b), (-.97, -.16), -.001, .0045, m, HL, mirror=True, sided=True, art=plating(.120), **kw)
        plate(M, STRAKE, (a, b), (-.155, .155), -.001, .0050, bl, HL, mirror=True, art=plating(0, edge=0), bev=.0014, step=.020, lip=.004)
    # belly: two skids in their wells, a hoist ring, lamps
    skid(M, S, .085, -.240, .250, -.094, SK)
    lamp(M, S, BODY.P(.450, 180) - Z_ * .002, -Z_, .0085, HL, "white")
    lamp(M, S, BODY.P(-.500, 180) - Z_ * .002, -Z_, .0060, HL, "red")
    thruster(M, S, BODY.P(.768, 40) + BODY.N(.768, 40) * .005, BODY.N(.768, 40), MUZZLE, .026, HL)
    thruster(M, S, BODY.P(.690, 150) + BODY.N(.690, 150) * .005, BODY.N(.690, 150), MUZZLE, .022, HL)
    # cockpit
    cockpit(M, S, at(0, .235, -.030), .112, HL)
    S.panes.append((canopy(M, S, BUBBLE, CN, bows=(-.52,), r=.0046), CN))
    plate(M, BUBBLE, (-.985, -.54), (-86, 86), .0010, .0040, "enamel", CN, art=plating(.090, hatch=0, vent=0, notes=0, stripe=[("accent", "x", 0, .16)]), **kw)
    P_ = [BUBBLE.P(-.99 + 1.98 * i / 40, 91, .006) for i in range(41)]
    tube(M, P_, .0075, g, HL, 8, 60, mirror=True)


def wings(M, S):
    en, bl, g, dk = "enamel", "blue", S.mat("gun"), S.mat("dark")
    kw = dict(bev=.0013, step=.036, lip=.005, mirror=True, sided=True)
    # --- engine pods
    solid(M, POD, -.790, .022, 18, dk, HL, 32, off=-.006, mirror=True, ends=(True, True))
    rows = [POD.P(.110, 360 * j / 44) for j in range(44)]
    lip = lambda k, f: [at(NX, .110 + f, NZ) + (p - at(NX, .110, NZ)) * k for p in rows]
    grid_tube(M, [lip(1.00, -.014), lip(1.06, -.006), lip(1.075, .006), lip(1.04, .015), lip(.98, .014), lip(.94, .004), lip(.90, -.030), lip(.86, -.070)], bl, HL, (False, False), mirror=True)
    fan(M, S, at(NX, .036, NZ), .078, HL, sq=.95)
    P = lambda t, u, m, art, **k: plate(M, POD, t, u, -.001, .0065, m, HL, art=art, **{**kw, **k})
    P((-.1535, .098), (-60, 76), en, plating(.110, hatch=.2, stripe=[("accent", "y", .70, .16)]))
    P((-.1535, .098), (100, 299), en, plating(.110, hatch=.3, stripe=[("accent", "y", .70, .16)]))
    P((-.4235, -.155), (-66, 74), en, plating(.120, vent=.2, words=[("2", .02, .10, .050, 0, "accent", .22)], notes=0))
    P((-.4235, -.155), (104, 293), en, plating(.110, hatch=.3))
    P((-.664, -.425), (-66, 66), bl, plating(.110, vent=.25, hatch=.1))
    P((-.664, -.425), (67, 293), en, plating(.120, vent=.2))
    P((-.800, -.6655), (1, 179), g, plating(.070, hatch=0, vent=.35, notes=0, soot=((0, -.9, .06),)))
    P((-.800, -.6655), (181, 359), g, plating(.070, hatch=0, vent=.35, notes=0, soot=((0, -.9, .06),)))
    engine(M, S, at(NX, -.815, NZ), .092, .110, EN)
    # --- wings: a blue leading edge, white skin in three bays, flaps on hinges
    solid(M, WING, 0, 1, 16, dk, HL, 26, (-1, 1), off=-.003, mirror=True)
    W = lambda t, u, m, art, bone=HL, th=.0050, **k: plate(M, WING, t, u, -.001, th, m, bone, art=art, **{**kw, **k})
    for a, b, m in ((.02, .50, bl), (.5025, .990, bl)):
        W((a, b), (-.250, .250), m, plating(0, edge=.0012), step=.024, sided=False)
    for sgn in (1, -1):
        up = sgn > 0
        U = lambda q, w: (q, w) if up else (-w, -q)
        W((.02, .422), U(.254, .806), en, plating(.110, wear=.25, stripe=[("accent", "y", .55, .12), ("accent", "y", .80, .06)] if up else (), words=[("NO STEP", .60 if up else -.6, -.60, .0085, -90)] if up else ()))
        W((.4245, .722), U(.254, .806), en, plating(.110, hatch=.12, extra=roundel if up else None))
        W((.7245, .985), U(.254, .975), bl if up else en, plating(.090, hatch=.10, vent=0))
        W((.06, .422), U(.811, .990), en, plating(.090, hatch=0, vent=0, notes=0, stripe=[("accent", "x", -.75, .3)]), FP, .0046)
        W((.4245, .720), U(.811, .990), en, plating(.090, hatch=0, vent=0, notes=0), FP, .0046)
    for t in (.16, .36, .47, .66):                                           # flap hinges in fairings
        p = WING.P(t, -.80)
        box(M, (p - Z_ * .006, X_, MUZZLE, Z_), (.010, .090, .016), g, HL, .003, 2, mirror=True, taper=(1, .5))
    # wing tip: rail with a running light, small winglet
    tip = WING.P(1.0, 0)
    R = [tip + MUZZLE * .055, tip + MUZZLE * .030, tip + BACK * .060, tip + BACK * .175, tip + BACK * .215]
    grid_tube(M, [[q + (X_ * math.cos(2 * math.pi * j / 14) * .70 + Z_ * math.sin(2 * math.pi * j / 14)) * r for j in range(14)] for q, r in zip(R, (.0015, .0085, .0125, .0105, .0030))], g, HL, mirror=True)
    lamp(M, S, tip + BACK * .020 + X_ * .0085, X_, .0065, HL, "white", True)
    # --- fins, canted outward
    solid(M, FIN, 0, 1, 8, dk, HL, 20, (-1, 1), off=-.002, mirror=True)
    F = lambda t, u, m, art, **k: plate(M, FIN, t, u, -.001, .0040, m, HL, art=art, **{**kw, **k})
    F((.06, .985), (-.24, .24), bl, plating(0, edge=.0012), step=.024, sided=False)
    F((.06, .70), (.25, .96), en, plating(.090, hatch=.1, vent=0, notes=0, words=[("KITE", 0, -.10, .0260, 0, "decal", .20)]))
    F((.06, .70), (-.96, -.25), en, plating(.090, hatch=.1, vent=0, notes=0))
    F((.715, .985), (.25, .96), bl, plating(.090, hatch=0, vent=0, notes=0))
    F((.715, .985), (-.96, -.25), bl, plating(.090, hatch=0, vent=0, notes=0))
    lamp(M, S, FIN.P(1.0, .6), unit(at(.4, 0, 1)), .0045, HL, "red", True)
    # tail plate between the engines: a finned radiator, two lamps, a tow hook
    rim = [BODY.P(-.715, 360 * j / 36) for j in range(36)]
    mid = sum(rim) / 36
    ring = lambda k, f: [mid + (p - mid) * k + BACK * f for p in rim]
    grid_tube(M, [ring(.98, -.030), ring(1.10, -.022), ring(1.13, -.004), ring(1.08, .010), ring(.94, .014), ring(.88, .006)], S.mat("enamel"), HL, (False, False))
    grid_tube(M, [ring(.89, .008), ring(.86, .000), ring(.02, .000)], dk, HL, (False, True))
    for i in range(9):
        z = -.030 + i * .0085
        w = .060 * math.sqrt(max(.1, 1 - ((z - .004) / .058) ** 2))
        box(M, (mid + BACK * .006 + Z_ * z, X_, Z_, BACK), (2 * w, .0032, .012), g if i % 2 else S.mat("steel"), HL, .0008, 1)
    lamp(M, S, mid + BACK * .012 + Z_ * .052, BACK, .0050, HL, "red")
    # machinery seen between body and pods from behind
    greebles(M, S, at(.100, -.560, .058), X_, MUZZLE, unit(at(-.1, -.3, 1)), .060, .180, HL, 4, 14, .010)
    for z, r in ((.030, .0060), (.012, .0048), (-.030, .0060)):
        tube(M, [at(.060, -.660, z), at(.100, -.700, z * 1.1), at(.135, -.740, z), at(.150, -.700, z)], r, S.mat("hose"), HL, 8, 26, mirror=True, ribs=16)


def roundel(d):
    """Diamond kite with a tail: the ship's mark."""
    r = min(d.w, d.t) * .20
    q = lambda k: d.path([(0, 1.25 * r * k), (.80 * r * k, .10 * r), (0, -1.25 * r * k), (-.80 * r * k, .10 * r)], True)
    inside = np.maximum(np.abs(d.x) / (.80 * r) + np.abs(d.y - .0 * r) / (1.25 * r) - 1, -1) * r * .5
    d.clear("decal", inside - .02)
    d.paint("accent", inside, 1.0)
    d.paint("decal", np.abs(d.x) - .0016 + np.where(inside < 0, 0, 1), 1.0)
    d.paint("decal", np.abs(d.y - .10 * r) - .0016 + np.where(inside < 0, 0, 1), 1.0)
    d.paint("accent", d.path([(0, -1.25 * r), (.18 * r, -1.55 * r), (-.14 * r, -1.85 * r), (.12 * r, -2.15 * r)]) - .0014, 1.0)


KITE_BONES = [(HL, None, (0, -.70, 0), (0, .90, 0)), (CN, HL, (0, -.060, .050), (0, .300, .150)), (EN, HL, (NX, -.800, NZ), (NX, -.920, NZ)), (FP, HL, (.460, -.260, .0), (.700, .040, -.010)), (SK, HL, (.085, .0, -.060), (.085, .0, -.110))]


def build_kite():
    return build_ship("Kite", 9.6 / 2.02, {"kite_hull": fuselage, "kite_wings": wings}, KITE_BONES, glass=((.05, .20, .28), .28),
                      paint=((.74, .735, .715), (.64, .635, .615)), aged=(.80, .79, .76), second=((.155, .400, .620), (.115, .320, .520)), accent=((.120, .380, .640), (.090, .310, .540)), mark=(.060, .080, .110), mark2=(.78, .80, .82), glow=(.30, .72, 1.0))


if __name__ == "__main__":
    finish(build_kite(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
