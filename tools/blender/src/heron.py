# ============================================================================
#  HERON  (id: heron)   scout, one seat, 14 m long, wings swept up like a bird's
#  Long thin body, slim cockpit, three mint-green engines, dish under the nose.
#  Bones: hull, canopy, dish, engine_mid, engine.L/.R, feathers.L/.R, skid.L/.R
# ============================================================================
ID = "heron"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
HL, CN, DS, EM, EN, FE, SK = "hull", "canopy", "dish", "engine_mid", "engine.L", "feathers.L", "skid.L"

BODY = Hull([  # f, x, z, half width, up, down, squareness: a neck, a breast, a long tail
    (-.780, 0, .034, .050, .048, .044, 2.2), (-.620, 0, .028, .070, .066, .060, 2.3), (-.360, 0, .012, .088, .078, .080, 2.4), (-.060, 0, .000, .098, .080, .090, 2.4), (.220, 0, .004, .086, .070, .076, 2.3),
    (.460, 0, .012, .066, .050, .056, 2.3), (.700, 0, .010, .052, .040, .044, 2.2), (.920, 0, -.004, .032, .024, .026, 2.1), (1.060, 0, -.018, .007, .006, .006, 2.0)])
NX, NZ = .112, -.004
POD = Hull([(-.700, NX, NZ, .054, .054, .054, 2.0), (-.560, NX, NZ, .068, .066, .064, 2.1), (-.320, NX, NZ, .070, .066, .064, 2.3), (-.110, NX, NZ, .060, .056, .054, 2.5), (.010, NX, NZ, .052, .048, .046, 2.6)])
WING = Wing([(0.0, (.080, .140, .020), .520, .046), (.28, (.270, .130, .092), .420, .036), (.62, (.480, .020, .290), .290, .024), (1.0, (.620, -.200, .600), .110, .009)])
BUBBLE = Bubble(at(0, .560, .046), .210, .190, .050, .060, 2.2)
DISH = at(0, .640, -.128)
AIM = unit(at(0, 1, -.35))


def tub(p, t):
    k = smooth(.345, .395, t) * (1 - smooth(.715, .765, t))
    if k > 0 and abs(p[0]) < .060 and p[2] > -.012:
        p = p.copy()
        p[2] += (-.012 - p[2]) * k
    return p


def weathered(**k):
    return plating(**{**dict(size=.105, wear=.9, tone=.75, hatch=.18, vent=.08), **k})


def fuselage(M, S):
    en, bl, g, dk = "enamel", "blue", S.mat("gun"), S.mat("dark")
    solid(M, BODY, -.770, 1.050, 46, dk, HL, 28, off=-.005, shape=tub)
    kw = dict(bev=.0012, step=.032, lip=.005)
    P = lambda t, u, m, art, **k: plate(M, BODY, t, u, -.001, .0052, m, HL, mirror=True, sided=True, art=art, **{**kw, **k})
    P((.880, 1.055), (.6, 179.4), bl, plating(.08, hatch=0, vent=0, notes=0), T0=[(0, .850), (.5, .900), (1, .850)], step=.024)
    P((.7685, .895), (.6, 90), en, weathered(words=[("H-12", .10, .10, .0130, -90)]), T1=[(0, .8485), (1, .8985)])
    P((.7685, .895), (90.8, 179.4), en, weathered(), T1=[(0, .8985), (1, .8485)])
    P((.352, .765), (54, 104), en, weathered(size=.120, words=[("HERON", .06, .30, .0300, -90, "decal", .19)], stripe=[("accent", "x", -.78, .16)]), U0=[(0, 6), (.05, 40), (.14, 57), (.84, 57), (.94, 40), (1, 6)])
    P((.352, .765), (104.8, 179.4), en, weathered())
    P((.100, .3485), (.6, 88), en, weathered(hatch=.3, stripe=[("accent", "y", .84, .16), ("accent", "y", .56, .07)]))
    P((.100, .3485), (89, 179.4), en, weathered(hatch=.4))
    P((-.300, .0965), (.6, 60), bl, plating(.110, wear=.7, vent=.2, words=[("SCOUT", .30, .10, .0150, -90)]), U0=[(0, 9), (1, 9)])
    P((-.300, .0965), (118, 179.4), en, weathered(vent=.2))
    P((-.300, .0965), (61, 117), en, weathered(hatch=.3))
    P((-.610, -.3035), (.6, 90), en, weathered(vent=.3), U0=[(0, 9), (1, 9)])
    P((-.610, -.3035), (91, 179.4), en, weathered(vent=.25))
    P((-.776, -.6135), (.6, 90), g, plating(.06, hatch=0, vent=.3, notes=0, wear=1))
    P((-.776, -.6135), (91, 179.4), g, plating(.06, hatch=0, vent=.3, notes=0, wear=1))
    # crest: a fine ridge from the cockpit to the tail, rising into a low fin
    crest = Wing([(0.0, (0, .100, .076), .720, .018), (.5, (0, -.250, .118), .420, .015), (1.0, (0, -.520, .215), .170, .008)])
    solid(M, crest, 0, 1, 10, dk, HL, 18, (-1, 1), off=-.001)
    for U_ in ((.17, .97), (-.97, -.17)):
        plate(M, crest, (.03, .60), U_, -.0008, .0032, en, HL, art=weathered(size=.08, hatch=.1), **kw)
        plate(M, crest, (.604, .985), U_, -.0008, .0032, bl, HL, art=weathered(size=.08, hatch=0, notes=0), **kw)
    plate(M, crest, (.03, .985), (-.165, .165), -.0008, .0036, bl, HL, art=plating(0, edge=0), bev=.0010, step=.020, lip=.003)
    lamp(M, S, crest.P(.99, .5), Z_, .0042, HL, "red")
    engine(M, S, BODY.P(-.775, 0) * vec(0, 1, 0) + Z_ * .035, .046, .080, EM, petals=12, mirror=False)
    aerial(M, S, BODY.P(.280, 0), at(0, -.4, 1), .085, HL)
    aerial(M, S, BODY.P(.245, 0), at(0, -.4, 1), .055, HL)
    lathe(M, [(.0075, -.010), (.0075, .006), (.0050, .012), (.0022, .016), (.0018, .120), (.0006, .124)], at(0, 1.058, -.018), MUZZLE, g, HL, 14)
    for f, u in ((.830, 45), (.830, 140), (-.560, 70)):
        thruster(M, S, BODY.P(f, u) + BODY.N(f, u) * .004, BODY.N(f, u), MUZZLE, .019, HL)
    # breast lamps and skids
    skid(M, S, .056, -.190, .200, -.098, SK, .0068)
    lamp(M, S, BODY.P(.250, 180) - Z_ * .003, -Z_, .0065, HL, "white")
    # cockpit
    cockpit(M, S, at(0, .515, -.012), .074, HL)
    S.panes.append((canopy(M, S, BUBBLE, CN, bows=(-.40, .34), r=.0034, seg=12, n=20), CN))
    tube(M, [BUBBLE.P(-.99 + 1.98 * i / 40, 91, .005) for i in range(41)], .0056, g, HL, 8, 56, mirror=True)
    dish(M, S)


def dish(M, S):
    """Sensor dish on a gimbal: a ribbed bowl, a feed horn on three legs, a drum of electronics behind it."""
    g, dk, br, en = S.mat("gun"), S.mat("dark"), S.mat("steel"), "enamel"
    top = BODY.P(.640, 180)
    lathe(M, [(.030, .004), (.034, .000), (.034, -.008), (.024, -.014), (.018, -.016), (.018, -.030), (.0004, -.030)], top, Z_, g, HL, 24, caps=(False, False))
    for s in (1, -1):                                                         # yoke
        slab_ = [top - Z_ * .020 + X_ * s * .014, top - Z_ * .034 + X_ * s * .026, DISH - AIM * .022 + X_ * s * .028]
        tube(M, slab_, .0055, g, DS, 8, 14)
        lathe(M, [(.0085, -.004), (.0100, -.002), (.0100, .004), (.0070, .006), (.0003, .006)], DISH - AIM * .022 + X_ * s * .026, X_ * s, br, DS, 16)
    lathe(M, [(.0004, -.052), (.012, -.052), (.020, -.046), (.022, -.036), (.022, -.016), (.016, -.010), (.010, -.004)], DISH, AIM, dk, DS, 24)
    R = .088
    bowl = [(.006 + (R - .006) * k, .030 * k * k) for k in np.linspace(0, 1, 9)]
    lathe(M, [(r, h - .0035) for r, h in bowl] + [(R + .002, .030), (R + .002, .0335), (R - .001, .0340)], DISH, AIM, en, DS, 40, caps=(True, False))
    lathe(M, [(R - .001, .0338)] + [(r, h) for r, h in bowl[::-1]], DISH, AIM, "blue", DS, 40, caps=(False, True))
    up = unit(np.cross(AIM, X_))
    for i in range(12):                                                       # ribs, inside and out
        a = 2 * math.pi * i / 12
        e = X_ * math.cos(a) + up * math.sin(a)
        for off, r, m in ((.0010, .0011, br), (-.0052, .0018, g)):
            tube(M, [DISH + e * q + AIM * (h + off) for q, h in bowl[1:]], r, m, DS, 5, 8)
    for i in range(3):
        a = 2 * math.pi * i / 3 + .5
        e = X_ * math.cos(a) + up * math.sin(a)
        tube(M, [DISH + e * .066 + AIM * .018, DISH + e * .006 + AIM * .074], .0014, br, DS, 6, 6)
    lathe(M, [(.004, .000), (.0075, .004), (.0075, .012), (.0100, .016), (.0100, .020), (.0004, .020)], DISH + AIM * .066, AIM, g, DS, 16)
    lathe(M, [(.0060, .0000), (.0040, -.004), (.0004, -.006)], DISH + AIM * .066, AIM, S.mat("light"), DS, 14, wear=False, caps=(False, False))
    tube(M, [DISH - AIM * .050, DISH - AIM * .064 + Z_ * .010, top - Z_ * .020 - MUZZLE * .024, top - MUZZLE * .030], .0038, S.mat("hose"), DS, 8, 24, ribs=14)


def wings(M, S):
    en, bl, g, dk = "enamel", "blue", S.mat("gun"), S.mat("dark")
    kw = dict(bev=.0012, step=.034, lip=.005, mirror=True, sided=True)
    # --- side engines in slim pods
    solid(M, POD, -.690, -.040, 14, dk, HL, 26, off=-.005, mirror=True)
    rows = [POD.P(.010, 360 * j / 36) for j in range(36)]
    c = at(NX, .010, NZ)
    lip = lambda k, f: [c + MUZZLE * f + (p - c) * k for p in rows]
    grid_tube(M, [lip(1.00, -.012), lip(1.08, -.005), lip(1.10, .004), lip(1.05, .010), lip(.96, .008), lip(.90, .000), lip(.86, -.050)], bl, HL, (False, False), mirror=True)
    fan(M, S, at(NX, -.030, NZ), .041, HL, 18, sq=.94)
    P = lambda t, u, m, art, **k: plate(M, POD, t, u, -.001, .0050, m, HL, art=art, **{**kw, **k})
    P((-.250, .000), (100, 262), en, weathered(hatch=.3))
    P((-.250, .000), (-97, 62), en, weathered(stripe=[("accent", "y", .70, .16)]))
    P((-.560, -.2535), (100, 262), en, weathered(vent=.3))
    P((-.560, -.2535), (-97, 62), en, weathered(vent=.3, hatch=.1))
    P((-.560, -.2535), (63, 99), bl, plating(.08, wear=.8, hatch=0, vent=0))
    P((-.696, -.5635), (1, 179), g, plating(.06, hatch=0, vent=.35, notes=0, wear=1, soot=((0, -.9, .05),)))
    P((-.696, -.5635), (181, 359), g, plating(.06, hatch=0, vent=.35, notes=0, wear=1, soot=((0, -.9, .05),)))
    engine(M, S, at(NX, -.705, NZ), .052, .078, EN, petals=12)
    # --- wings: leading edge, two skins, and a row of feathers behind
    solid(M, WING, 0, 1, 22, dk, HL, 24, (-1, 1), off=-.0025, mirror=True)
    W = lambda t, u, m, art, bone=HL, th=.0042, **k: plate(M, WING, t, u, -.001, th, m, bone, art=art, **{**kw, **k})
    W((.02, .55), (-.230, .230), en, plating(0, edge=.0012, wear=.8), step=.022, sided=False)
    W((.5535, .992), (-.230, .230), bl, plating(0, edge=.0012, wear=.8), step=.022, sided=False)
    for up in (True, False):
        U = lambda q, w: (q, w) if up else (-.985, -q)
        W((.02, .30), U(.234, .780), en, weathered(stripe=[("accent", "y", .30, .10), ("accent", "y", .58, .05)], words=[("NO STEP", .3, -.62, .0080, -90)] if up else ()))
        W((.3035, .62), U(.234, .780), en, weathered(hatch=.1, words=[("H-12", .05, .05, .0340, -90, "accent", .20)] if up else ()))
        W((.6235, .985), U(.234, .780), bl, plating(.09, hatch=0, vent=0, notes=0, wear=.8))
    for i in range(7):                                                        # feathers: separate blades, each longer and freer than the last
        a, b = .060 + i * .128, .060 + (i + 1) * .128 - .010
        tm = (a + b) / 2
        p0, p1 = WING.P(a, .770), WING.P(b, .770)
        L = .050 + .026 * i + .018 * math.sin(i * .9)
        lean = unit(BACK + unit(p1 - p0) * (.10 + .085 * i))
        q = Wing([(0.0, tuple((p0 * vec(1, -1, 1)).tolist()), WING._at(a)[1] * .41 + L * .8, .014 - .0012 * i), (1.0, tuple((p1 * vec(1, -1, 1)).tolist()), WING._at(b)[1] * .41 + L, .011 - .0010 * i)])
        solid(M, q, 0, 1, 3, dk, FE, 16, (-1, 1), off=-.0010, mirror=True)
        for U_ in ((.02, .985), (-.985, -.02)):
            plate(M, q, (.03, .97), U_, -.0006, .0026, bl if i % 2 == 0 and i > 2 or i == 6 else en, FE, art=plating(.075, hatch=0, vent=0, notes=0, wear=.8, stripe=[("accent", "x", -.72, .26)] if not (i % 2 == 0 and i > 2) else ()), bev=.0009, step=.030, lip=.003, mirror=True, sided=True)
    # wing-tip light, shoulder hinge fairings
    lamp(M, S, WING.P(.995, .4), unit(at(1, 0, 1)), .0050, HL, "light", True)
    for t in (.10, .26):
        p = WING.P(t, .55)
        n = WING.N(t, .55)
        box(M, (p + n * .004, unit(WING.P(t + .05, .55) - p), MUZZLE, n), (.020, .110, .010), g, HL, .0024, 2, mirror=True, taper=(1, .55))
    # little tail blades
    tail = Wing([(0.0, (.050, -.600, .050), .150, .014), (1.0, (.190, -.720, .105), .070, .006)])
    solid(M, tail, 0, 1, 4, dk, HL, 16, (-1, 1), off=-.001, mirror=True)
    for U_ in ((.02, .97), (-.97, -.02)):
        plate(M, tail, (.05, .98), U_, -.0006, .0028, bl, HL, art=plating(.07, hatch=0, vent=0, notes=0, wear=.8), bev=.0009, step=.028, lip=.003, mirror=True, sided=True)


HERON_BONES = [(HL, None, (0, -.75, .03), (0, 1.0, 0)), (CN, HL, (0, .350, .046), (0, .600, .100)), (DS, HL, (0, .640, -.060), (0, .640, -.140)), (EM, HL, (0, -.780, .035), (0, -.880, .035)),
               (EN, HL, (NX, -.700, NZ), (NX, -.800, NZ)), (FE, HL, (.270, -.200, .070), (.480, -.250, .260)), (SK, HL, (.056, .0, -.070), (.056, .0, -.115))]


def build_heron():
    return build_ship("Heron", 14.0 / 1.94, {"heron_hull": fuselage, "heron_wings": wings}, HERON_BONES, glass=((.05, .22, .17), .30), res=1600,
                      paint=((.500, .515, .505), (.400, .415, .405)), aged=(.590, .590, .560), second=((.120, .470, .330), (.085, .370, .255)), accent=((.110, .480, .330), (.080, .390, .260)), mark=(.050, .070, .062), mark2=(.70, .74, .71), glow=(.10, .95, .52),
                      grime=.85, wear=-.040, streak=(.32, (.17, .15, .12)))


if __name__ == "__main__":
    finish(build_heron(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
