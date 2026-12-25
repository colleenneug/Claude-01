# ============================================================================
#  STANDARD STRIDER  (id: strider)   1.85 m, A-pose
# ============================================================================
ID = "strider"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def surfaces():
    s = body_surfaces()
    s["cuirass"] = Limb([
        (1.13, (0, 0.000, 1.13), .136, .104, .098, 2.4),
        (1.20, (0, 0.000, 1.20), .152, .120, .106, 2.5),
        (1.28, (0, 0.002, 1.28), .182, .142, .124, 2.5),
        (1.36, (0, 0.004, 1.36), .205, .156, .138, 2.5),
        (1.43, (0, 0.007, 1.43), .210, .152, .140, 2.5),
        (1.48, (0, 0.010, 1.48), .191, .131, .130, 2.4),
        (1.52, (0, 0.012, 1.52), .146, .103, .108, 2.2),
        (1.55, (0, 0.012, 1.55), .103, .086, .092, 2.0)])
    s["chest"] = Sculpt(s["cuirass"], lambda t, u: .007 * bump(t, 1.42, .070) * bump(fold(u), 42, 34) - .003 * bump(t, 1.318, .022) * bump(fold(u), 40, 45))
    s["collar"] = Limb([
        (1.500, (0, 0.010, 1.500), .136, .116, .116, 2.1),
        (1.535, (0, 0.008, 1.535), .108, .100, .102, 2.0),
        (1.575, (0, 0.004, 1.575), .094, .095, .097, 2.0),
        (1.625, (0, 0.002, 1.625), .096, .100, .102, 2.0)])
    # greaves and gauntlets ride on fuller shapes than the limbs beneath
    s["greave"] = Limb([
        (.13, (.125, .010, .13), .047, .053, .050, 2.3), (.20, (.124, .010, .20), .053, .056, .056, 2.3),
        (.29, (.122, .010, .29), .064, .064, .072, 2.3), (.37, (.119, .008, .37), .072, .072, .080, 2.3),
        (.44, (.117, .004, .44), .073, .078, .074, 2.3), (.49, (.116, .002, .49), .070, .078, .068, 2.3)])
    s["gaunt"] = Limb([(t, arm_c(t), a, b, c, 2.35) for t, a, b, c in (
        (L_UP + .020, .062, .060, .056), (L_UP + .060, .063, .061, .057), (L_UP + .12, .057, .056, .052), (L_UP + .18, .047, .048, .045), (L_ARM + .005, .040, .045, .042))])
    s["foot"], s["ank"] = foot_surfaces()
    k = .965
    hz = lambda z: 1.600 + (z - 1.600) * k
    H = [(1.585, -.012, .056, .066, .066, 2.1), (1.605, -.012, .070, .090, .082, 2.2), (1.640, -.010, .084, .109, .096, 2.3),
         (1.690, -.006, .095, .114, .107, 2.3), (1.735, -.004, .099, .113, .114, 2.2), (1.775, -.002, .094, .103, .113, 2.1),
         (1.808, .002, .081, .086, .100, 2.0), (1.832, .006, .058, .061, .076, 2.0), (1.846, .009, .032, .034, .045, 2.0), (1.852, .010, .006, .006, .008, 2.0)]
    s["head"] = Limb([(hz(z), (0, y, hz(z)), a * k, b * k, c * k, n) for z, y, a, b, c, n in H])
    s["dome"] = Ray(s["head"], (0, -.004, 1.722))
    return s


# ------------------------------------------------------------------- armour ---
def helmet(M, S):
    H, D, B = S["head"], S["dome"], "DEF-spine.006"
    M.density = .55                       # inner shell is almost hidden
    grid_tube(M, loft(H, 1.5865, 1.8425, 20, 32, -.006), "dark", B)
    M.density = 1.55
    dip = lambda b: -.013 * math.exp(-((b - .5) / .16) ** 2)          # the visor drops to a shallow V
    lift = lambda b: abs(2 * b - 1) ** 3
    plate(M, H, (1.712, 1.722), (-76, 76), -.003, .003, "visor", B, bev=.0009, step=.014, lip=.002,
          T0=lambda b: 1.7135 + dip(b) + .007 * lift(b), T1=lambda b: 1.7230 + dip(b) + .002 * lift(b), art=lambda d: (d.paint("glow", .0010 - d.rim, 1.0, .0050), d.paint("decal", np.abs(((d.x / .0105) % 1.0) - .5) * .0105 - .0004, .5)))
    # recessed frame above and below the slit
    for a, q, k in ((1.7245, 1.7360, .0025), (1.7000, 1.7118, .0075)):
        plate(M, H, (a, q), (-82, 82), .0005, .0065, "dark", B, bev=.0018, step=.016, lip=.004,
              T0=lambda b, a=a, k=k: a + dip(b) + k * lift(b), T1=lambda b, q=q, k=k: q + dip(b) + k * lift(b), art=art_jog(0, .0016, 0))
    # brow hood: heavy overhang with a notched centre
    plate(M, H, (1.735, 1.772), (-88, 88), .005, .013, "gun", B, bev=.0030, step=.018, lip=.006,
          T0=lambda b: 1.7355 + dip(b) + .001 * lift(b), T1=[(0, 1.752), (.14, 1.763), (.38, 1.766), (.43, 1.774), (.57, 1.774), (.62, 1.766), (.86, 1.763), (1, 1.752)],
          h=lambda a, b: .009 * (1 - a) * bump(b, .5, .30),
          art=art_jog(.0065, .003, .0022, cuts=[[(-.62, 1), (-.62, .2), (-.50, -.1), (-.50, -1)], [(.62, 1), (.62, .2), (.50, -.1), (.50, -1)]], slots=[(-.78, .1, .012, .010, 3, 0), (.78, .1, .012, .010, 3, 0)]))
    # crest fin, front to back, blue inlay
    fin = lambda a, b: .015 * math.sin(math.pi * min(1, .10 + a * 1.02) ** .75) * (1 - abs(2 * b - 1)) ** .7

    def crest_art(d):
        art_jog(.0045, .0022, 0)(d)
        d.paint("accent", np.maximum(np.abs(d.x) - .0052, np.abs(d.y + .010) - d.t * .36))
        for k in (-.30, .02, .34):
            d.groove(np.abs(d.y - k * d.t), .0014, .0013)
    plate(M, D, (37, 176), (-12, 12), .008, .008, "enamel", B, bev=.0025, step=.017, lip=.006, h=fin,
          U0=[(0, -5), (.10, -11), (.62, -14), (.70, -10), (1, -7)], U1=[(0, 5), (.10, 11), (.62, 14), (.70, 10), (1, 7)], art=crest_art)
    # skull plates
    plate(M, D, (36, 152), (15, 58), .005, .008, "enamel", B, bev=.0028, step=.019, lip=.006, mirror=True, sided=True,
          U0=[(0, 9), (.12, 15), (.66, 18), (.74, 14), (1, 13)], U1=[(0, 36), (.15, 56), (.52, 60), (.62, 52), (.86, 52), (1, 38)],
          art=lambda d: (art_jog(.0070, .0030, .0024, cuts=[[(-1, -.30), (-.1, -.30), (.25, -.02), (1, -.02)], [(-.1, -.30), (-.1, -1)]], slots=[(.45, .52, .020, .013, 3, 0)])(d),
                         d.text("07", -.02 * d.w, .04 * d.t, .017, -90) if d.side < 0 else None))
    # respirator: grille under a central keel
    plate(M, H, (1.600, 1.690), (-30, 30), -.001, .006, "dark", B, bev=.0020, step=.018, lip=.005, art=art_grille(.0060))
    plate(M, H, (1.601, 1.704), (-25, 25), .006, .009, "enamel", B, bev=.0026, step=.015, lip=.006,
          T1=lambda b: 1.6985 + dip(b) + .004, U0=[(0, -11), (.12, -16), (.42, -13), (.55, -20), (1, -29)], U1=[(0, 11), (.12, 16), (.42, 13), (.55, 20), (1, 29)],
          h=lambda a, b: .017 * (1 - abs(2 * b - 1)) ** 1.0 * (1 - .45 * a),
          art=art_jog(.0055, .0026, .0020, cuts=[[(-1, .15), (-.3, .15), (0, -.02), (.3, .15), (1, .15)]]))
    plate(M, H, (1.590, 1.616), (-46, 46), .003, .010, "gun", B, bev=.0024, step=.018, lip=.005,
          T1=[(0, 1.618), (.28, 1.618), (.36, 1.606), (.64, 1.606), (.72, 1.618), (1, 1.618)], art=art_jog(.005, .0024, .0020))
    # cheek guards
    plate(M, H, (1.612, 1.700), (31, 86), .003, .010, "gun", B, bev=.0028, step=.017, lip=.006, mirror=True, sided=True,
          T0=[(0, 1.620), (.35, 1.622), (.62, 1.640), (1, 1.660)], T1=lambda b: 1.6990 + dip(.5 + (31 + 55 * b) / 160) + .008 * b * b, U0=[(0, 26), (.45, 23), (.6, 30), (1, 36)],
          art=art_jog(.0060, .0028, .0023, slots=[(-.12, -.05, .021, .034, 5, 14)], cuts=[[(1, .45), (.52, .45), (.30, .15), (.30, -.6)]], text=[("E.C.", -.12, .60, .0052, 0)]))
    # ear modules
    p, x, y, n = on(H, 1.704, 97, .002)
    lathe(M, [(.036, 0), (.036, .009), (.031, .013), (.031, .017), (.0235, .017), (.0235, .0125), (.014, .0125), (.012, .020), (.004, .021)], p, n, "gun", B, 28, True)
    lathe(M, [(.0268, .0168), (.0268, .0186), (.0254, .0186), (.0254, .0168)], p, n, "light", B, 28, True, wear=False, caps=(False, False))
    for a in (20, 140, 260):
        q = p + (x * math.cos(rad(a)) + y * math.sin(rad(a))) * .0335 + n * .010
        box(M, (q, x, y, n), (.007, .007, .010), "dark", B, .0015, 1, mirror=True)
    # rear skull, neck guard, cable loom
    plate(M, H, (1.664, 1.748), (112, 248), .004, .009, "gun", B, bev=.0028, step=.022, lip=.006, U0=[(0, 122), (.35, 112), (.7, 112), (1, 124)], U1=[(0, 238), (.35, 248), (.7, 248), (1, 236)],
          T0=[(0, 1.672), (.34, 1.664), (.42, 1.676), (.58, 1.676), (.66, 1.664), (1, 1.672)],
          art=art_jog(.007, .003, .0024, sink=[(0, .20, .30, .26, 0, .0016)], slots=[(0, .20, .052, .016, 3, 0)], cuts=[[(-1, -.2), (-.55, -.2), (-.42, -.6), (.42, -.6), (.55, -.2), (1, -.2)]]))
    for k in range(3):
        z = 1.600 + k * .021
        plate(M, H, (z, z + .027), (106 + 3 * k, 254 - 3 * k), .011 - .002 * k, .0055, "dark" if k % 2 else "enamel", B, bev=.0020, step=.022, lip=.005, art=art_jog(0, .0022, 0, rivet=.030 if k == 0 else 0))
    for u, dy in ((168, 0), (180, .004), (192, 0)):
        a = H.P(1.668, u) + H.N(1.668, u) * .004
        tube(M, [a, a + vec(0, .020, -.014), a + vec(0, .026, -.050), vec(.045 * math.sin(rad(u)) * 2, .108 + dy, 1.560)], .0052, "hose", "x", 7, 9, mirror=False,
             weights=lambda f: {"DEF-spine.006": 1 - f, "DEF-spine.003": f}, caps=(False, False))
    # antennas on the left ear
    q = p + n * .013 + y * .010
    plate(M, Flat((q - y * .022, x, y, n)), (0, .046), (-.009, .009), 0, .015, "dark", B, bev=.0022, step=.03, lip=.003, art=art_jog(0, .002, 0, slots=[(0, -.35, .010, .009, 3, 0)]))
    for off, tip, r in ((.010, vec(.012, .050, .148), .0030), (-.004, vec(.014, .040, .070), .0022)):
        o = q + y * .020 + unit(np.cross(y, n)) * off * .5
        tube(M, [o, o + vec(.003, .012, .045), o + tip], [(0, r), (.35, r * .7), (1, r * .42)], "gun", B, 6, 9)
        lathe(M, [(r * 1.9, -.002), (r * 1.9, .015), (r * 1.3, .019)], o, y, "gun", B, 10)
        lathe(M, [(.0024, -.002), (.0030, .004), (.0012, .008)], o + tip, tip, "light", B, 6, wear=False)
    # breathing hoses
    a = H.P(1.622, 50) + H.N(1.622, 50) * .010
    lathe(M, [(.0135, -.004), (.0135, .005), (.0105, .008)], a, H.N(1.622, 50) * .6 + vec(0, 0, -.6), "gun", B, 12, True)
    tube(M, [a, a + vec(.020, -.018, -.020), a + vec(.038, -.002, -.052), vec(.104, -.050, 1.530)], .0088, "hose", "x", 9, ribs=13, mirror=True,
         weights=lambda f: {"DEF-spine.006": 1 - f, "DEF-spine.003": f})
    M.density = 1.0


def torso_armour(M, S):
    T, C, K, PC = S["torso"], S["cuirass"], S["collar"], S["chest"]
    CH, AB, LO = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001"
    M.density = 1.15
    # flared collar: tall at the back, cut away at the throat
    plate(M, K, (1.505, 1.592), (-88, 88), .000, .009, "gun", CH, bev=.0032, step=.022, lip=.010, back=True,
          T1=[(0, 1.606), (.16, 1.602), (.30, 1.584), (.40, 1.566), (.60, 1.566), (.70, 1.584), (.84, 1.602), (1, 1.606)],
          art=art_jog(.0085, .0038, .0026, cuts=[[(-.55, 1), (-.55, -.1), (-.48, -.4), (-.48, -1)], [(.55, 1), (.55, -.1), (.48, -.4), (.48, -1)]]))
    plate(M, K, (1.505, 1.625), (92, 268), .000, .009, "enamel", CH, bev=.0032, step=.024, lip=.010, back=True,
          T1=[(0, 1.606), (.22, 1.622), (.36, 1.630), (.44, 1.618), (.56, 1.618), (.64, 1.630), (.78, 1.622), (1, 1.606)], art=art_jog(.009, .004, .0030, slots=[(0, .1, .030, .018, 3, 0)]))
    # pectorals: broad upper slab over a stepped lower slab
    plate(M, PC, (1.300, 1.385), (8, 84), .005, .010, "enamel", CH, bev=.0036, step=.026, lip=.012, mirror=True,
          T0=[(0, 1.312), (.18, 1.296), (.52, 1.300), (.64, 1.314), (1, 1.334)], U0=[(0, 11), (1, 8)], U1=[(0, 74), (.4, 86), (1, 86)], art=art_jog(.0090, .0042, .0030, cuts=[[(-.30, -1), (-.30, 1)], [(.42, -1), (.55, 1)]], slots=[(.06, -.34, .034, .012, 3, 0)]))
    plate(M, PC, (1.352, 1.500), (8, 80), .008, .012, "enamel", CH, bev=.0042, step=.026, lip=.012, mirror=True, sided=True,
          T0=[(0, 1.372), (.22, 1.346), (.60, 1.352), (.72, 1.368), (1, 1.384)], T1=[(0, 1.490), (.55, 1.502), (1, 1.468)], U1=[(0, 78), (.20, 84), (.48, 80), (.60, 70), (.8, 61), (1, 46)],
          art=lambda d: (art_jog(.0125, .0050, .0036, cuts=[[(-.52, -1), (-.52, .30), (-.34, .52), (1, .52)], [(-1, -.18), (-.52, -.18)]], accent=((-.74, -1), (-.74, 1), .0050))(d),
                         d.text("STRIDER", .235 * d.w, .185 * d.t, .0092) if d.side < 0 else emblem(d, .20 * d.w, .19 * d.t, .0125)))
    plate(M, PC, (1.470, 1.532), (13, 58), .0200, .0075, "gun", CH, bev=.0028, step=.022, lip=.008, mirror=True,
          T0=[(0, 1.460), (.30, 1.462), (.42, 1.476), (1, 1.488)], U1=[(0, 52), (1, 60)], art=art_jog(.0065, .003, .0028, slots=[(.30, .05, .022, .012, 3, 0)], cuts=[[(-.25, 1), (-.25, -1)]]))
    # cooling block set into each pectoral
    plate(M, PC, (1.366, 1.428), (30, 68), .0195, .0055, "gun", CH, bev=.0022, step=.020, lip=.004, mirror=True,
          T0=[(0, 1.384), (.25, 1.366), (.85, 1.366), (1, 1.378)], T1=[(0, 1.420), (.55, 1.430), (.65, 1.422), (1, 1.410)],
          art=art_jog(.0055, .0026, .0024, sink=[(0, 0, .30, .34, 0, .0018)], slots=[(0, 0, .034, .028, 4, 0)]))
    # sternum with reactor light
    plate(M, PC, (1.286, 1.515), (-9, 9), .017, .013, "gun", CH, bev=.0032, step=.020, lip=.008,
          U0=[(0, -3), (.12, -7), (.30, -8), (.36, -6), (.58, -6), (.72, -12), (.94, -13), (1, -9)], U1=[(0, 3), (.12, 7), (.30, 8), (.36, 6), (.58, 6), (.72, 12), (.94, 13), (1, 9)],
          h=lambda a, b: .006 * (1 - abs(2 * b - 1)),
          art=art_jog(.0055, .0028, .0024, glow=[(0, -.18, .012, .0026), (0, -.26, .012, .0026), (0, -.34, .012, .0026)], cuts=[[(-1, .12), (-.4, .12), (0, .04), (.4, .12), (1, .12)]]))
    p, x, y, n = on(PC, 1.462, 0, .031)
    lathe(M, [(.0235, 0), (.0235, .006), (.0195, .010), (.0145, .010), (.0145, .0055)], p, n, "dark", CH, 6)
    lathe(M, [(.0140, .003), (.0140, .0070), (.006, .0088)], p, n, "light", CH, 6, wear=False)
    # ribs
    plate(M, C, (1.205, 1.312), (7, 86), -.001, .009, "gun", AB, bev=.0030, step=.026, lip=.010, mirror=True,
          T0=[(0, 1.242), (.26, 1.210), (.62, 1.202), (.72, 1.218), (1, 1.236)], U0=[(0, 14), (1, 6)], U1=[(0, 74), (.4, 90), (1, 88)],
          art=art_jog(.0085, .0038, .0030, cuts=[[(-.42, 1), (-.42, .1), (-.60, -.25), (-.60, -1)], [(-.42, .1), (1, .1)], [(-.52, -.35), (1, -.35)]], weld=[[(.15, .1), (.15, -.35)]]))
    # belly lames
    for k in range(-1, 4):
        z = 1.050 + k * .042
        w = 47 - 3 * max(k, 0) - (8 if k < 0 else 0)
        plate(M, T, (z, z + .053), (-w, w), .006 + .0024 * k, .0068, "enamel" if k == 3 else "dark", LO if k < 2 else AB, bev=.0024, step=.024, lip=.006,
              T0=[(0, z + .012), (.24, z + .004), (.36, z + .010), (.5, z - .002), (.64, z + .010), (.76, z + .004), (1, z + .012)], T1=lambda b, z=z: z + .053 + .010 * abs(2 * b - 1) ** 1.5,
              h=lambda a, b: .007 * (1 - abs(2 * b - 1)) ** 1.5, art=art_jog(.0060, .0030, .0024 if k == 3 else 0, cuts=[[(-.40, -1), (-.32, 1)], [(.40, -1), (.32, 1)]], slots=[(-.66, .1, .016, .010, 3, 0), (.66, .1, .016, .010, 3, 0)] if k == 2 else ()))
    for z in (1.112, 1.168):
        surf_strap(M, T, [(z, 46), (z + .004, 90), (z, 137)], .004, .022, .0036, "leather", LO, n=9, mirror=True)
        fr = on(T, z + .003, 80, .0085)
        buckle(M, fr, .026, .030, LO, True)
    # life-support hoses from the pack round to the ribs
    for dz in (0, .022):
        a = C.P(1.300 - dz, 122) + C.N(1.300 - dz, 122) * .020
        tube(M, [vec(.082, .185, 1.335 - dz), a + vec(.012, .022, 0), C.P(1.275 - dz, 96) + C.N(1.275 - dz, 96) * .021, C.P(1.262 - dz, 76) + C.N(1.262 - dz, 76) * .013],
             .0070, "hose", "x", 8, 12, mirror=True, weights=lambda f: {CH: 1 - f, AB: f})
    # back
    plate(M, C, (1.300, 1.505), (102, 171), .004, .011, "enamel", CH, bev=.0040, step=.030, lip=.012, mirror=True,
          U0=[(0, 112), (.4, 100), (.8, 118), (1, 132)], T0=[(0, 1.33), (1, 1.29)], h=lambda a, b: .008 * math.sin(math.pi * a) * math.sin(math.pi * b),
          art=art_jog(.0115, .005, .0034, cuts=[[(-1, .2), (.1, .2), (.35, -.1), (1, -.1)]]))
    plate(M, C, (1.165, 1.312), (112, 248), .001, .009, "gun", AB, bev=.0030, step=.030, lip=.010, T0=[(0, 1.180), (.3, 1.160), (.4, 1.148), (.6, 1.148), (.7, 1.160), (1, 1.180)],
          U0=[(0, 124), (1, 106)], U1=[(0, 236), (1, 254)], art=art_jog(.009, .004, .0030, slots=[(-.5, 0, .034, .024, 4, 0), (.5, 0, .034, .024, 4, 0)], cuts=[[(-.2, 1), (-.2, -1)], [(.2, 1), (.2, -1)]]))
    for k in range(4):
        z = 1.040 + k * .032
        plate(M, T, (z, z + .040), (161, 199), .008, .009, "dark", LO, bev=.0026, step=.020, lip=.006, h=lambda a, b: .007 * (1 - abs(2 * b - 1)), art=art_jog(0, .0028, 0))
    backpack(M, S, CH)
    M.density = 1.0


def backpack(M, S, CH):
    X, Y, Z = vec(-1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)         # read from behind
    o = vec(0, .142, 1.385)
    plate(M, Flat((o, X, Y, Z)), (-.105, .108), (-.076, .076), 0, .062, "gun", CH, bev=.009, step=.035, lip=.01,
          U0=[(0, -.058), (.12, -.076), (.85, -.076), (1, -.060)], U1=[(0, .058), (.12, .076), (.85, .076), (1, .060)], art=art_jog(.012, .0045, .0034, rivet=.018))
    plate(M, Flat((o + Z * .062, X, Y, Z)), (-.080, .070), (-.050, .050), 0, .016, "enamel", CH, bev=.0045, step=.03, lip=.006,
          U0=[(0, -.036), (.18, -.050), (1, -.044)], U1=[(0, .036), (.18, .050), (1, .044)],
          art=art_jog(.0075, .0035, .0028, slots=[(0, -.42, .058, .046, 6, 0)], glow=[(0, .52, .040, .0040)], text=[("AIR 2", 0, .22, .0095, 0)]))
    c = vec(.100, .172, 1.285)
    lathe(M, [(.014, -.012), (.023, 0), (.028, .012), (.028, .060), (.0250, .064), (.0250, .072), (.028, .076), (.028, .150), (.022, .164), (.012, .170), (.012, .184), (.007, .186)],
          c, (0, 0, 1), "enamel", CH, 16, True)
    tube(M, [c + vec(0, 0, .186), c + vec(-.002, .004, .206), c + vec(-.030, .008, .212), c + vec(-.052, .004, .196)], .006, "hose", CH, 7, 9, mirror=True, caps=(False, False))
    for z in (.032, .112):
        lathe(M, [(.0300, z), (.0300, z + .013)], c, (0, 0, 1), "dark", CH, 16, True, caps=(False, False))


def pelvis_kit(M, S):
    T, PE = S["torso"], "DEF-spine"
    k = 41
    pts = [T.P(1.012, 360 * i / (k - 1)) + T.N(1.012, 360 * i / (k - 1)) * .004 for i in range(k)]
    nr = [unit(T.N(1.012, 360 * i / (k - 1)) * vec(1, 1, 0)) for i in range(k)]
    strap(M, pts, nr, .044, .0055, "leather", PE, k)
    fr = on(T, 1.012, 0, .008)
    plate(M, Flat(fr), (-.030, .030), (-.038, .038), 0, .010, "gun", PE, bev=.003, step=.03, lip=.005, U0=[(0, -.028), (.25, -.038), (.75, -.038), (1, -.028)], U1=[(0, .028), (.25, .038), (.75, .038), (1, .028)], art=art_jog(.0045, .0022, .0022))
    plate(M, Flat((fr[0] + fr[3] * .010, *fr[1:])), (-.017, .017), (-.020, .020), 0, .004, "brass", PE, bev=.0015, step=.03, lip=.003, art=lambda d: emblem(d, 0, -.001, .0115, "cut"))
    rows = ((36, .044, .062, .026, "soft"), (66, .050, .074, .032, "hard"), (102, .050, .068, .030, "soft"), (-36, .044, .062, .026, "soft"), (-70, .064, .084, .036, "soft"), (-112, .040, .058, .028, "hard"), (180, .112, .060, .036, "soft"))
    for u, w, h_, d, kd in rows:
        pouch(M, on(T, 1.000, u, .012 + d / 2), w, h_, d, PE, kd)
    for u in (51, 85, -53, -92):
        fr = on(T, 1.012, u, .009)
        plate(M, Flat(fr), (-.026, .026), (-.0055, .0055), 0, .0045, "brass", PE, bev=.0014, step=.04, lip=.002)
    # two spare air cells on the left hip
    for i in range(2):
        q = on(T, 1.000, 126 + 13 * i, .026)
        lathe(M, [(.008, -.040), (.012, -.036), (.012, .026), (.009, .031), (.006, .032), (.006, .040)], q[0], (0, 0, 1), "enamel" if i else "gun", PE, 12)
    # groin and seat guards
    plate(M, T, (.918, .990), (-19, 19), .012, .008, "gun", PE, bev=.0030, step=.020, lip=.008, U0=[(0, -6), (.40, -16), (1, -20)], U1=[(0, 6), (.40, 16), (1, 20)], h=lambda a, b: .009 * (1 - abs(2 * b - 1)),
          art=art_jog(.0075, .0035, .0026, cuts=[[(-1, .35), (-.4, .35), (0, .05), (.4, .35), (1, .35)]]))
    plate(M, T, (.912, .990), (146, 214), .010, .009, "gun", PE, bev=.0030, step=.024, lip=.008, U0=[(0, 160), (1, 146)], U1=[(0, 200), (1, 214)], art=art_jog(.008, .0035, .0028))
    # layered hip plates
    hip = Limb([(.990, (.082, .004, .990), .102, .110, .120, 2.2), (.90, (.102, 0, .90), .106, .114, .116, 2.2), (.80, (.112, -.004, .80), .106, .108, .108, 2.2), (.72, (.114, -.004, .72), .104, .106, .104, 2.2)][::-1])
    plate(M, hip, (.745, .915), (52, 130), .002, .008, "gun", "DEF-thigh.L", bev=.0030, step=.028, lip=.010, mirror=True, back=True,
          T0=[(0, .800), (.28, .756), (.40, .744), (.60, .744), (.72, .756), (1, .790)], art=art_jog(.0085, .0038, .0030, slots=[(0, -.52, .030, .016, 3, 0)]))
    plate(M, hip, (.846, .988), (44, 138), .012, .011, "enamel", "DEF-thigh.L", bev=.0038, step=.028, lip=.010, mirror=True, back=True, sided=True,
          T0=[(0, .894), (.20, .884), (.32, .852), (.68, .846), (.80, .878), (1, .890)], h=lambda a, b: .005 * math.sin(math.pi * b),
          art=lambda d: (art_jog(.0110, .0050, .0034, accent=((-.2, -1), (.12, 1), .0062), cuts=[[(.45, 1), (.45, .2), (.62, -.05), (1, -.05)]])(d), d.text("CR-07" if d.side < 0 else "E.C.", -.27 * d.w, .10 * d.t, .0115)))


def pauldron(M, side):
    """side 'R': tall three-shell guard. side 'L': slimmer, lives under the cape."""
    big = side == "R"
    mir = "R" if big else False
    c = SH + vec(.010, -.004, -.004)
    UB = "DEF-upper_arm.L"
    k = 1.0 if big else .93
    P = Ball(c, (.112 * k, .108 * k, .100 * k), n=2.35)
    kw = dict(lip=.012, mirror=mir, back=True)
    plate(M, P, (-4, 106), (-58, 58), .002, .012, "enamel", UB, bev=.0045, step=.028, **kw,
          U0=[(0, -40), (.10, -52), (.24, -60), (.55, -58), (.64, -50), (1, -28)], U1=[(0, 40), (.10, 52), (.24, 60), (.55, 58), (.64, 50), (1, 28)],
          h=lambda a, b: .008 * bump(b, .5, .10) * smooth(.1, .4, a) + .003 * math.sin(math.pi * a),
          art=lambda d: (art_jog(.0130, .0055, .0038, cuts=[[(-1, -.18), (-.55, -.18), (-.38, .02), (.38, .02), (.55, -.18), (1, -.18)]])(d),
                         d.text("07", .27 * d.w, -.29 * d.t, .024, 0) if big else None,
                         d.stripes(np.maximum(d.box(-.27 * d.w, -.29 * d.t, .046, .015), .015 - d.rim), .0092, "decal") if big else None))
    plate(M, P, (-26, 12), (-54, 54), -.004, .009, "gun", UB, bev=.0032, step=.028, **kw, U0=[(0, -34), (.4, -50), (1, -56)], U1=[(0, 34), (.4, 50), (1, 56)], art=art_jog(.0075, .0036, .0028, slots=[(-.55, 0, .022, .014, 3, 0), (.55, 0, .022, .014, 3, 0)]))
    plate(M, P, (-50, -18), (-46, 46), -.011, .008, "dark", UB, bev=.0030, step=.028, **kw, U0=[(0, -24), (.5, -42), (1, -48)], U1=[(0, 24), (.5, 42), (1, 48)], art=art_jog(.007, .0032, 0))
    plate(M, Ball(c, (.090 * k, .092 * k, .082 * k), n=2.2), (-20, 116), (-52, 52), 0, .014, "dark", UB, bev=.0045, step=.040, lip=.004, mirror=mir, U0=[(0, -36), (.5, -54), (1, -40)], U1=[(0, 36), (.5, 54), (1, 40)], art=art_knurl(.0060))
    if not big:
        return
    # over-plate with the Strider mark, standing off on spacers
    plate(M, P, (22, 78), (-27, 27), .0200, .0070, "blue", UB, bev=.0026, step=.022, lip=.006, mirror=mir, sided=True,
          U0=[(0, -10), (.18, -23), (.60, -28), (.72, -20), (1, -16)], U1=[(0, 10), (.18, 23), (.60, 28), (.72, 20), (1, 16)], art=art_jog(.0055, .0026, .0024, mark=(0, -.10, .0175)))
    # raised guard ridge toward the neck
    plate(M, P, (80, 103), (-36, 36), .0130, .009, "gun", UB, bev=.0030, step=.024, lip=.008, mirror=mir, back=True, U0=[(0, -46), (1, -34)], U1=[(0, 46), (1, 34)], art=art_jog(.0055, .0030, .0024, slots=[(0, 0, .030, .010, 3, 90)]))


def arms(M, S):
    A, G = S["arm"], S["gaunt"]
    UB, FB = "DEF-upper_arm.L", "DEF-forearm.L"
    pauldron(M, "R")
    pauldron(M, "L")
    # upper arm
    plate(M, A, (.105, .240), (14, 172), .004, .009, "gun", UB, bev=.0030, step=.026, lip=.008, mirror=True, T1=[(0, .206), (.25, .214), (.36, .240), (.64, .240), (.75, .214), (1, .206)], U0=[(0, 26), (1, 14)], U1=[(0, 160), (1, 172)],
          art=art_jog(.0085, .0038, .0030, sink=[(0, .05, .24, .36, 0, .0015)], slots=[(0, .05, .026, .034, 4, 0)], cuts=[[(-.55, -1), (-.55, 1)], [(.55, -1), (.55, 1)]]))
    for t in (.146, .188):
        surf_strap(M, A, [(t, 172 + 14 * i) for i in range(15)], .003, .019, .0036, "leather", UB, n=11, mirror=True)
    buckle(M, on(A, .167, 318, .006, up=-HAND), .030, .026, UB, True)
    # elbow cop
    e = vec(*arm_c(L_UP)) + vec(0, .004, 0)
    ax = unit(WR - SH)
    out = unit(vec(A45 * .55, .80, A45 * .55))
    E = Ball(e, (.070, .064, .062), out=tuple(out), up=tuple(-ax), side=tuple(np.cross(out, -ax)))
    plate(M, E, (-50, 50), (-60, 60), -.004, .009, "enamel", FB, bev=.0030, step=.022, lip=.008, mirror=True, back=True,
          U0=[(0, -26), (.28, -46), (.40, -60), (.60, -60), (.72, -46), (1, -26)], U1=[(0, 26), (.28, 46), (.40, 60), (.60, 60), (.72, 46), (1, 26)],
          h=lambda a, b: .011 * bump(b, .5, .13) * math.sin(math.pi * a), art=art_jog(.0085, .0038, .0034))
    # gauntlet: outer shell, inner shell, cuff ring, raised spine
    F0, F1 = L_UP + .052, L_ARM - .010
    plate(M, G, (F0, F1), (2, 178), .000, .010, "enamel", FB, bev=.0036, step=.026, lip=.010, mirror=True, sided=True,
          T0=[(0, F0 + .010), (.24, F0), (.34, F0 - .010), (.66, F0 - .010), (.76, F0), (1, F0 + .010)], T1=[(0, F1 - .006), (.3, F1), (.7, F1), (1, F1 - .006)],
          art=lambda d: (art_jog(.0100, .0045, .0032, cuts=[[(-1, .30), (-.62, .30), (-.48, .10), (-.48, -1)], [(1, .30), (.62, .30), (.48, .10), (.48, -1)]])(d),
                         d.text("LIFT" if d.side > 0 else "NO STEP", .30 * d.w, -.10 * d.t, .0068, 180)))
    plate(M, G, (F0 + .006, F1), (182, 358), -.002, .009, "gun", FB, bev=.0030, step=.028, lip=.010, mirror=True, art=art_jog(.009, .004, .0030, slots=[(0, -.1, .030, .040, 5, 0)]))
    plate(M, G, (F0 + .004, F1 - .026), (56, 124), .0095, .008, "gun", FB, bev=.0026, step=.022, lip=.005, mirror=True,
          U0=[(0, 76), (.16, 56), (.55, 56), (.65, 64), (1, 66)], U1=[(0, 104), (.16, 124), (.55, 124), (.65, 116), (1, 114)], h=lambda a, b: .004 * (1 - abs(2 * b - 1)),
          art=art_jog(.0055, .0028, .0026, sink=[(0, .06, .27, .28, 0, .0020)], glow=[(0, -.06, .016, .0036), (0, .06, .016, .0036), (0, .18, .016, .0036)]))
    # elbow-side fin on the gauntlet
    plate(M, G, (F0 + .008, F0 + .100), (128, 160), .0085, .010, "dark", FB, bev=.0026, step=.026, lip=.005, mirror=True, U0=[(0, 134), (.3, 128), (1, 140)], U1=[(0, 154), (.3, 160), (1, 150)], art=art_jog(.0045, .0024, .0022))
    for a, off in ((F1 - .024, .0098),):
        plate(M, G, (a, a + .014), (4, 176), off, .0045, "dark", FB, bev=.0015, step=.034, lip=.003, mirror=True, art=art_jog(0, .0018, 0, rivet=.026))


def legs(M, S):
    L, Gv = S["leg"], S["greave"]
    TH, SHN = "DEF-thigh.L", "DEF-shin.L"
    plate(M, L, (.566, .632), (-58, 58), .003, .009, "gun", TH, bev=.0030, step=.024, lip=.010, mirror=True,
          T0=[(0, .590), (.3, .576), (.42, .562), (.58, .562), (.7, .576), (1, .590)], U0=[(0, -40), (1, -60)], U1=[(0, 40), (1, 60)], art=art_jog(.0070, .0034, .0026, slots=[(0, .1, .026, .012, 3, 0)]))
    plate(M, L, (.600, .690), (-58, 66), .0040, .0105, "enamel", TH, bev=.0034, step=.028, lip=.012, mirror=True,
          T0=[(0, .652), (.22, .622), (.36, .602), (.62, .602), (.76, .622), (1, .648)], U0=[(0, -46), (.5, -60), (1, -60)], U1=[(0, 52), (.5, 68), (1, 68)], h=lambda a, b: .006 * (1 - abs(2 * b - 1)) ** 1.6,
          art=art_jog(.0100, .0045, .0032, cuts=[[(-.34, -1), (-.34, 1)], [(.34, -1), (.34, 1)]], rivet=0))
    plate(M, L, (.664, .866), (-62, 68), .0110, .012, "enamel", TH, bev=.0042, step=.030, lip=.012, mirror=True, sided=True,
          T0=[(0, .706), (.18, .690), (.30, .664), (.44, .664), (.52, .676), (.70, .676), (.82, .694), (1, .706)], T1=[(0, .776), (.24, .822), (.36, .826), (.46, .852), (.62, .866), (1, .874)],
          U0=[(0, -56), (.30, -64), (.55, -62), (.66, -54), (1, -48)], U1=[(0, 64), (.3, 70), (1, 68)], h=lambda a, b: .008 * (1 - abs(2 * b - 1)) ** 1.6,
          art=lambda d: (art_jog(.0125, .0052, .0038, cuts=[[(-1, .02), (-.56, .02), (-.40, -.16), (-.40, -1)], [(-.56, .02), (-.36, .30), (-.36, 1)], [(-.40, -.52), (.02, -.52)]], accent=((-.40, .14), (1, .14), .0070))(d),
                         d.text("07" if d.side < 0 else "E.C.", -.245 * d.w, -.12 * d.t, .016 if d.side < 0 else .009),
                         d.stripes(np.maximum(d.box(-.08 * d.w, -.36 * d.t, .11 * d.w, .012), .0145 - d.rim), .0080, "decal") if d.side > 0 else None))
    plate(M, L, (.684, .822), (16, 58), .0240, .0065, "gun", TH, bev=.0024, step=.026, lip=.005, mirror=True, U0=[(0, 28), (.18, 16), (.62, 16), (.72, 23), (1, 24)], U1=[(0, 46), (.18, 58), (.80, 58), (1, 48)],
          art=art_jog(.0060, .0028, .0028, sink=[(0, -.10, .24, .32, 0, .0018)], slots=[(0, -.10, .024, .050, 6, 0)], glow=[(0, .62, .016, .0030)]))
    plate(M, L, (.625, .805), (76, 132), .004, .009, "gun", TH, bev=.0032, step=.030, lip=.010, mirror=True, T0=[(0, .636), (.5, .624), (1, .670)], T1=[(0, .800), (.6, .806), (1, .780)], art=art_jog(.009, .004, .0030, cuts=[[(-1, .1), (0, .1), (.3, -.1), (1, -.1)]]))
    for z in (.690, .765):
        surf_strap(M, L, [(z, 130 + 13.5 * i) for i in range(14)], .003, .024, .0038, "leather", TH, n=12, mirror=True)
        buckle(M, on(L, z, 222, .006), .026, .032, TH, True)
    q = on(L, .715, 100, .032)
    q = tuple(np.asarray(v) * vec(-1, 1, 1) for v in q)
    pouch(M, (q[0], -q[1], q[2], q[3]), .062, .098, .034, "DEF-thigh.R")
    # knee
    Kn = Ball(vec(.115, .002, .505), (.080, .082, .072), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.3)
    plate(M, Kn, (-54, 52), (-62, 62), .002, .011, "gun", SHN, bev=.0036, step=.024, lip=.010, mirror=True, back=True,
          U0=[(0, -24), (.24, -44), (.36, -62), (.60, -62), (.72, -48), (1, -30)], U1=[(0, 24), (.24, 44), (.36, 62), (.60, 62), (.72, 48), (1, 30)], h=lambda a, b: .008 * bump(b, .5, .13) * math.sin(math.pi * a),
          art=art_jog(.0085, .0038, .0032))
    plate(M, Kn, (-26, 38), (-30, 30), .0165, .0075, "enamel", SHN, bev=.0026, step=.020, lip=.005, mirror=True, U0=[(0, -8), (.45, -30), (.70, -30), (1, -16)], U1=[(0, 8), (.45, 30), (.70, 30), (1, 16)],
          h=lambda a, b: .009 * (1 - abs(2 * b - 1)), art=art_jog(.0065, .0032, .0026, cuts=[[(-1, .22), (-.35, .22), (0, .02), (.35, .22), (1, .22)]]))
    for u in (90, 270):
        p, x, y, n = on(L, .505, u, .004)
        lathe(M, [(.027, 0), (.027, .008), (.022, .012), (.014, .012), (.012, .017), (.004, .018)], p, n, "dark", SHN, 18, True)
    # greave: front shell with keel, side fins, calf shell
    plate(M, Gv, (.150, .470), (-72, 72), .000, .011, "enamel", SHN, bev=.0042, step=.030, lip=.012, mirror=True, sided=True,
          T0=[(0, .150), (.28, .160), (.40, .184), (.60, .184), (.72, .160), (1, .150)], T1=[(0, .412), (.22, .426), (.36, .458), (.64, .458), (.78, .426), (1, .412)],
          U0=[(0, -84), (.35, -78), (.8, -70), (1, -60)], U1=[(0, 84), (.35, 78), (.8, 70), (1, 60)], h=lambda a, b: .012 * (1 - abs(2 * b - 1)) ** 2,
          art=lambda d: (art_jog(.0120, .0052, .0036, cuts=[[(-.30, 1), (-.30, .52), (-.16, .36), (-.16, -.30), (-.34, -.52), (-1, -.52)], [(.30, 1), (.30, .52), (.16, .36), (.16, -.30), (.34, -.52), (1, -.52)]])(d),
                         d.stripes(np.maximum(np.abs(d.y + .325 * d.t) - .0085, np.maximum(.115 * d.w - np.abs(d.x), .0135 - d.rim)), .0100, "accent")))
    for u0, u1, sg in ((34, 72, 1), (-72, -34, -1)):
        plate(M, Gv, (.215, .418), (u0, u1), .0115, .0065, "gun", SHN, bev=.0026, step=.028, lip=.005, mirror=True,
              T0=[(0, .222), (.5, .214), (1, .236)][::sg] if sg > 0 else [(0, .236), (.5, .214), (1, .222)], T1=[(0, .404), (.35, .404), (.5, .418), (1, .418)] if sg > 0 else [(0, .418), (.5, .418), (.65, .404), (1, .404)],
              art=art_jog(.0062, .0030, .0028, sink=[(0, -.12, .22, .34, 0, .0018)], slots=[(0, -.12, .020, .060, 7, 0)]))
    plate(M, Gv, (.170, .440), (100, 260), -.002, .010, "gun", SHN, bev=.0034, step=.032, lip=.010, mirror=True, sided=True, U0=[(0, 110), (.6, 98), (1, 104)], U1=[(0, 250), (.6, 262), (1, 256)],
          T1=[(0, .405), (.30, .418), (.42, .440), (.58, .440), (.70, .418), (1, .405)], art=art_jog(.010, .0045, .0032, cuts=[[(-.16, 1), (-.16, -1)], [(.16, 1), (.16, -1)]], slots=[(-.55, .30, .026, .030, 4, 0), (.55, .30, .026, .030, 4, 0)], text=[("CR-07", -.50, -.30, .0085, 0)]))
    for z in (.225, .350):
        for u0 in (74, 250):
            surf_strap(M, Gv, [(z, u0 + 9 * i) for i in range(5)], .005, .018, .0036, "leather", SHN, n=6, mirror=True)


def boots(M, S, mats):
    L, Ft = S["leg"], S["foot"]
    SHN, FT, TO = "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
    ank = S["ank"]
    boot_shell(M, S, mats)
    # shaft cuff and ankle straps
    for k, (z, w) in enumerate(((.112, .020), (.148, .020))):
        surf_strap(M, ank, [(z + .010 * math.cos(rad(a)), a) for a in range(-180, 181, 24)], .003, w, .0042, "leather", FT if k == 0 else SHN, n=17, mirror=True)
        buckle(M, on(ank, z + .004, 62, .0065), .024, .027, FT if k == 0 else SHN, True)
    # tongue and side guards close the gap under the greave
    plate(M, ank, (.098, .205), (-44, 44), .0065, .0080, "gun", SHN, bev=.0026, step=.022, lip=.006, mirror=True, T0=[(0, .118), (.30, .104), (.5, .094), (.70, .104), (1, .118)], U0=[(0, -30), (.4, -46), (1, -40)], U1=[(0, 30), (.4, 46), (1, 40)],
          h=lambda a, b: .006 * (1 - abs(2 * b - 1)), art=art_jog(.0065, .0032, .0026, cuts=[[(-.3, 1), (-.3, -1)], [(.3, 1), (.3, -1)]], slots=[(0, -.1, .016, .022, 4, 0)]))
    for u in (90, 270):
        plate(M, ank, (.070, .170), (u - 34, u + 34), .0065, .0080, "enamel", FT, bev=.0026, step=.022, lip=.006, mirror=True, U0=[(0, u - 34), (.45, u - 30), (.60, u - 18), (1, u - 14)], U1=[(0, u + 34), (.45, u + 30), (.60, u + 18), (1, u + 14)],
              art=art_jog(.0065, .0032, .0024, cuts=[[(-1, -.05), (1, -.05)]]))
        p, x, y, n = on(ank, .098, u, .0145)
        lathe(M, [(.0165, 0), (.0165, .005), (.013, .008), (.008, .008), (.006, .011), (.003, .0115)], p, n, "dark", FT, 14, True)
    # toe cap with bumper, instep lames, outer rail, heel counter
    plate(M, Ft, (.112, .197), (-100, 100), .000, .0085, "gun", TO, bev=.0030, step=.020, lip=.008, mirror=True, T0=[(0, .100), (.26, .112), (.38, .126), (.62, .126), (.74, .112), (1, .100)], T1=.191,
          art=art_jog(.0070, .0034, .0026, cuts=[[(-.30, -1), (-.30, 1)], [(.30, -1), (.30, 1)], [(-.30, .05), (.30, .05)]]))
    for k in range(4):
        a = -.006 + k * .031
        w = 58 + 5 * k
        plate(M, Ft, (a, a + .042), (-w, w), .0068 - .0012 * k, .0070, "enamel" if k in (0, 2) else "dark", FT, bev=.0022, step=.022, lip=.006, mirror=True,
              T0=[(0, a - .010), (.30, a), (.5, a + .004), (.70, a), (1, a - .010)], T1=[(0, a + .026), (.30, a + .034), (.42, a + .044), (.58, a + .044), (.70, a + .034), (1, a + .026)], h=lambda a, b: .004 * (1 - abs(2 * b - 1)),
              art=art_jog(.0055, .0028, .0022, cuts=[[(-.32, -1), (-.32, 1)], [(.32, -1), (.32, 1)]]))
    plate(M, Ft, (-.086, -.012), (-112, 112), .001, .009, "gun", FT, bev=.0028, step=.022, lip=.006, mirror=True, U0=[(0, -98), (.4, -112), (1, -130)], U1=[(0, 98), (.4, 112), (1, 130)], T0=-.080,
          art=art_jog(.0070, .0034, .0026, cuts=[[(-.4, -1), (-.4, 1)], [(.4, -1), (.4, 1)]], slots=[(0, -.1, .024, .018, 4, 0)]))
    sole(M, FT, TO)


def bandolier(M, S):
    """Leather strap from left shoulder to right hip, riding on the chest plates."""
    C = S["chest"]
    f = [(1.518, 31, .031), (1.470, 22, .031), (1.410, 8, .032), (1.350, -10, .031), (1.290, -32, .024), (1.225, -52, .019), (1.150, -72, .018)]
    surf_strap(M, C, [q[:2] for q in f], [(i / 6, q[2]) for i, q in enumerate(f)], .036, .0045, "leather", "x", 26,
               weights=lambda k: {"DEF-spine.003": 1 - float(smooth(.5, .95, k)), "DEF-spine.001": float(smooth(.5, .95, k))})
    buckle(M, on(C, 1.378, -1, .0370, up=(-.55, 0, .83)), .034, .046, "DEF-spine.003")
    for k, u in enumerate((-20, -36)):
        pouch(M, on(C, 1.322 - k * .052, u, .039 - k * .003, up=(-.45, 0, .89)), .038, .050, .021, "DEF-spine.002")


# --------------------------------------------------------------------- cape ---
CAPE_LEN = [.30, .36, .44, .54, .68, .80, .86, .86, .82]


def cape_len(a):
    return hermite(range(len(CAPE_LEN)), CAPE_LEN, (len(CAPE_LEN) - 1) * a)


def cape_holes(x, h, a):
    """> 0 where the cloth is gone. x: metres across, h: metres up from the hem, a: 0-1 across."""
    r = np.random.default_rng(11)
    n = lambda f, p: np.sin(x * f + p)
    hem = .012 + .016 * np.abs(n(41, 0)) + .030 * np.abs(n(13, 1.1)) ** 2 + .006 * np.abs(n(173, .4)) + .004 * np.abs(n(420, 2))
    out = hem - h
    W = float(np.max(x) - np.min(x)) if np.ndim(x) else 1.0
    for _ in range(13):
        c, d, w = r.uniform(.05, .97), r.uniform(.05, .20), r.uniform(.006, .017)
        cx = -CAPE_W / 2 + c * CAPE_W + .010 * np.sin(h * 34 + c * 20)
        out = np.maximum(out, np.where(h < d, w * (1 - h / d) ** .8 - np.abs(x - cx) + .0010 * np.sin(h * 900), -1))
    for _ in range(3):                                                   # worn through on the back only: on the chest they look like mistakes
        cx, cy, q = r.uniform(.08, .40) * CAPE_W, r.uniform(.15, .30), r.uniform(.005, .010)
        out = np.maximum(out, q * (1 + .22 * np.sin(np.arctan2(h - cy, x - cx) * 2 + cx * 90) + .10 * np.sin(np.arctan2(h - cy, x - cx) * 7)) - np.hypot((x - cx) * 2.1, h - cy))
    return out


CAPE_W = .74


def cape_art(d, hemdist, a):
    """Embroidered border, stitched hem, faded mark on the back, frayed threads."""
    H = hemdist
    top = -d.y
    for w in (.0045, .0105):
        d.stitch(np.abs(top - w), d.x, pitch=.006, r=.0007)
    band = lambda c, w: np.abs(H - c) - w
    for c in (.088, .124):
        d.paint("accent", band(c, .0016), .95, .0010)
        d.raise_(band(c, .0016), .0009, .0014)
    ph = (d.x / .036) % 1.0 - .5
    y = (H - .106) / .036
    dia = np.abs(np.abs(ph) + np.abs(y) - .30) - .050
    dot = np.abs(ph) + np.abs(y) - .10
    zig = np.abs(np.abs(((d.x / .036) % 1.0) - .5) * .8 - .27 + np.abs(y) * .0) - 9
    for q in (dia * .036, dot * .036):
        d.paint("accent", q, .95, .0010)
        d.raise_(q, .0009, .0014)
    side = np.minimum(d.x + CAPE_W / 2, CAPE_W / 2 - d.x)
    for c in (.012, .020):
        d.paint("accent", np.maximum(np.abs(side - c) - .0014, .124 - H), .9, .0010)
        d.raise_(np.maximum(np.abs(side - c) - .0014, .124 - H), .0008, .0014)
    e = Canvas.__new__(Canvas)
    e.x, e.y, e.m, e.rng = d.x, d.y, {}, d.rng
    emblem(e, .165, -.35, .080, "mark", 1.0)
    d.m["decal"] = e.m["mark"]
    d.hem = H
    fray(d, cape_holes(d.x, H, a))


def cape(body_parts, mats):
    """Half-cape over the left shoulder, draped by Blender's cloth solver."""
    proxy = cloth_proxy(body_parts)
    line = [vec(.066, -.186, 1.488), vec(.102, -.158, 1.536), vec(.134, -.090, 1.590), vec(.150, -.005, 1.626), vec(.128, .088, 1.606), vec(.070, .146, 1.572),
            vec(.000, .172, 1.545), vec(-.070, .180, 1.520), vec(-.120, .176, 1.486)]
    out = [vec(.35, -1, 0), vec(.65, -.8, 0), vec(.95, -.45, 0), vec(1, 0, 0), vec(.9, .5, 0), vec(.55, .85, 0), vec(.15, 1, 0), vec(-.1, 1, 0), vec(-.3, 1, 0)]
    nu, nv = 97, 81
    L, O = path_points(line, nu), [unit(v) for v in path_points(out, nu)]
    ln = [cape_len(i / (nu - 1)) for i in range(nu)]
    reach = [.060, .11, .19, .225, .17, .08, .045, .04, .04]
    slope = [84, 74, 54, 46, 58, 80, 86, 87, 87]                     # tail angle: follows the arm, hangs at the back
    verts = np.zeros((nv, nu, 3))
    for i in range(nu):
        R = hermite(range(9), reach, 8 * i / (nu - 1))
        ph = rad(hermite(range(9), slope, 8 * i / (nu - 1)))
        q = np.linspace(0, ph, 24)
        ax_, az_ = R * np.sin(q), -.80 * R * (1 - np.cos(q))          # over the shoulder, then straight down
        s_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ax_), np.diff(az_)))])
        e = i / (nu - 1)
        amp = .034 * float(smooth(.34, .62, e) * smooth(1, .92, e)) + .004
        flare = vec(-1, 0, 0) * .26 * float(smooth(.62, 1, e)) + vec(.10, 0, 0) * float(bump(e, .62, .12))
        for j in range(nv):
            d = ln[i] * j / (nv - 1)
            tail = max(0.0, d - s_[-1])
            o_, z_ = float(np.interp(d, s_, ax_)) + tail * math.cos(ph), float(np.interp(d, s_, az_)) - tail * math.sin(ph)
            w = amp * (math.sin(e * 43) + .5 * math.sin(e * 83 + 1)) * min(1, d / .22)
            verts[j, i] = L[i] + O[i] * (o_ + .012 + w) + flare * d * d + vec(0, 0, .016 + z_)
    P = hang_cloth(verts)
    discard(proxy)
    log("cape draped")
    arm_dir = unit(EL - SH)
    chain = ["DEF-spine.003", "DEF-cape.01", "DEF-cape.02", "DEF-cape.03", "DEF-cape.04"]
    pad, trunk = [], []                                                 # the armour on the left upper arm, which turns with it; the rest of the torso
    for o in body_parts:
        g, t = o.vertex_groups.get("DEF-upper_arm.L"), [k.index for k in o.vertex_groups if "spine" in k.name]
        pad += [tuple(o.matrix_world @ q.co) for q in o.data.vertices if g and any(e.group == g.index and e.weight > .5 for e in q.groups)]
        trunk += [tuple(o.matrix_world @ q.co) for q in o.data.vertices if sum(e.weight for e in q.groups if e.group in t) > .8]
    from mathutils.kdtree import KDTree
    tree, torso = KDTree(len(pad)), KDTree(len(trunk))
    for k, pts in ((tree, pad), (torso, trunk)):
        for i, q in enumerate(pts):
            k.insert(q, i)
        k.balance()
    log("cape rides on", len(pad), "points of the left arm")
    P = lift_cloth(P, tree_of(body_parts), lambda p: .008 + .013 * float(smooth(.045, .015, tree.find(Vector(p))[2])) * float(smooth(-.02, .04, p[1])), .030)

    def weights(p, v, x):
        # cloth resting on the arm moves with the arm, so the elbow cannot push through
        f, q = v * 4, p - SH
        lo = min(int(f), 3)
        run = min(max(float(q @ arm_dir), 0), L_UP + .04)
        k = .88 * float(smooth(.24, .10, np.linalg.norm(q - arm_dir * run))) * float(smooth(-.06, .07, q @ arm_dir))
        if len(pad):                                                    # and cloth lying on the shoulder guard moves with the guard
            k = max(k, .94 * float(smooth(.085, .035, tree.find(Vector(p))[2])) * float(smooth(.02, .16, v)))
        if len(pad) and len(trunk):                                     # cloth lying on the back stays with the back
            k *= float(smooth(-.075, .030, torso.find(Vector(p))[2] - tree.find(Vector(p))[2]))
        return {"DEF-upper_arm.L": k, chain[lo]: (1 - k) * (1 - f + lo), chain[lo + 1]: (1 - k) * (f - lo)}

    Ms = Mesh(), Mesh()
    cloth_sheet(Ms, P, ln, CAPE_W, .80, cape_art, cape_holes, weights)
    obs = [next(iter(m.build(n, mats).values())) for m, n in zip(Ms, ("Cape", "Cape_detail"))]
    # rolled neckline, cord and clasps
    K = Mesh()
    strap(K, [p + O[i] * .004 + vec(0, 0, .005) for i, p in enumerate(L)][::6], [unit(O[i] + vec(0, 0, .9)) for i in range(nu)][::6], .030, .0075, "leather", "DEF-spine.003", 30)
    for p, n in ((line[0], vec(.25, -1, .25)), (line[-1], vec(-.2, 1, .25))):
        q = p + unit(n) * .008
        lathe(K, [(.025, 0), (.025, .005), (.020, .009), (.016, .009), (.013, .0125), (.003, .0135)], q, n, "brass", "DEF-spine.003", 24)
        for t in range(8):
            fr = np.cross(unit(n), vec(0, 0, 1))
            up = np.cross(fr, unit(n))
            k = rad(45 * t)
            lathe(K, [(.0024, .006), (.0024, .0100), (.0012, .0108)], q + (fr * math.cos(k) + up * math.sin(k)) * .0222, n, "brass", "DEF-spine.003", 6, wear=False)
    tube(K, [p + O[i] * .008 + vec(0, 0, .010) for i, p in enumerate(L)][:nu // 3:6], .0032, "brass", "DEF-spine.003", 6, 16)
    return obs[0], obs[1], K


# --------------------------------------------------------------------- build ---
def build_strider():
    new_scene("Strider")
    CANVASES.reset()
    mats = soldier_materials()
    S = surfaces()
    suit, suit_hi = undersuit(S, mats)
    U, D = Mesh(), Mesh()                 # upper and lower body collectors
    helmet(U, S)
    torso_armour(U, S)
    arms(U, S)
    bandolier(U, S)
    pelvis_kit(D, S)
    legs(D, S)
    boots(D, S, mats)
    hands(D, mats)
    up, lo = U.build("Upper", mats), D.build("Lower", mats)
    log("armour modelled:", sum(len(o.data.polygons) for o in [*up.values(), *lo.values()]), "faces")
    cp, cp_hi, K = cape([suit, *up.values(), *lo.values()], mats)
    ex = K.build("Clasps", mats)
    sets = {"strider_upper": [(up["hard"], None), (ex["hard"], None)], "strider_lower": [(lo["hard"], None)],
            "strider_soft": [(suit, suit_hi), (up["soft"], None), (lo["soft"], None), (ex["soft"], None)], "strider_cape": [(cp, cp_hi)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    CANVASES.finish(every, mats.values())
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Strider", soldier_joints(), [("cape.01", "spine.003", (.06, .15, 1.56), (.06, .20, 1.38)), ("cape.02", "cape.01", (.06, .20, 1.38), (.06, .22, 1.20)),
                                                 ("cape.03", "cape.02", (.06, .22, 1.20), (.06, .24, 1.02)), ("cape.04", "cape.03", (.06, .24, 1.02), (.06, .25, .82))])
    skin_suit(suit, rig)
    return dict(rig=rig, sets=sets, mats=mats, power={k: 2.6 for k in sets}, parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_strider(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
