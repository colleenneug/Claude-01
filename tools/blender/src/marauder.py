# ============================================================================
#  MARAUDER  (id: marauder)   the line soldier of the shipmind, 2.0 m, A-pose
#  Long narrow head, three amber eyes, a ridge of blades down the spine and a
#  tuning-fork rifle grown into the right forearm.
# ============================================================================
ID = "marauder"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = 1.062                                  # modelling size -> real size
CH, AB, LO, HD, NK, PE = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-spine.006", "DEF-spine.005", "DEF-spine"
UB, FB, HB = "DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"
TH, SHN, FT, TO = "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"

set_arm(vec(.206, .010, 1.490), vec(.404, .030, 1.262), vec(.582, -.012, 1.062), vec(.66, -.10, -.74), 1.08)
flipu = lambda pts: [(a, -u) for a, u in pts]
ridge = lambda hgt, w=.5: (lambda a, b: hgt * max(0.0, 1 - abs(2 * b - 1) / w))
tooth = lambda lo, hi, c=.5, w=.5: (lambda b: lo + (hi - lo) * max(0.0, 1 - abs(b - c) / w))
TOE_X = (-.027, .029)                         # the foot ends in two broad toes, side by side


def surfaces():
    s = body_surfaces(.93)
    s["torso"] = Limb([(z, (0, y, z), a, b, c, n) for z, y, a, b, c, n in (
        (.885, .010, .088, .068, .078, 2.2), (.93, .010, .134, .088, .106, 2.4), (.98, .008, .142, .094, .106, 2.4), (1.04, .004, .124, .088, .090, 2.3), (1.11, .002, .106, .080, .080, 2.2),
        (1.19, .002, .116, .090, .086, 2.3), (1.29, .004, .152, .114, .108, 2.4), (1.39, .006, .180, .126, .122, 2.5), (1.46, .010, .174, .108, .116, 2.4), (1.51, .014, .124, .080, .092, 2.2),
        (1.55, .014, .068, .060, .066, 2.0), (1.60, .012, .052, .052, .056, 2.0), (1.68, .012, .050, .050, .056, 2.0))])
    s["head"] = Limb([(0, (0, -.052, 1.584), .015, .022, .024, 2.0), (.09, (0, -.044, 1.612), .034, .050, .044, 1.9), (.27, (0, -.026, 1.668), .055, .080, .070, 1.9), (.45, (0, -.004, 1.728), .062, .088, .080, 2.0),
                      (.61, (0, .030, 1.774), .061, .078, .076, 2.0), (.75, (0, .086, 1.804), .053, .058, .060, 1.9), (.88, (0, .160, 1.818), .039, .038, .040, 1.8), (1.0, (0, .242, 1.820), .012, .012, .014, 1.7)])
    s["yoke"] = Limb([(.045, (.045, .020, 1.486), .094, .078, .092, 2.0), (.105, (.105, .016, 1.488), .074, .076, .090, 2.0), (.165, (.165, .010, 1.490), .050, .070, .082, 2.0), (.215, (.215, .008, 1.490), .044, .062, .070, 2.0)])
    s["collar"] = Limb([(1.478, (0, .012, 1.478), .150, .098, .112, 2.2), (1.52, (0, .014, 1.520), .112, .084, .100, 2.1), (1.56, (0, .016, 1.560), .098, .084, .104, 2.0), (1.62, (0, .022, 1.620), .108, .096, .120, 2.0), (1.68, (0, .030, 1.680), .124, .108, .138, 2.0)])
    s["hip"] = Limb([(z, (x, y, z), a, b, c, 2.2) for z, x, y, a, b, c in (
        (.74, .108, -.004, .086, .092, .088), (.86, .102, .000, .092, .098, .098), (.96, .086, .004, .094, .104, .104), (1.06, .064, .004, .090, .098, .098))])
    s["greave"] = Limb([(z, (x, y, z), a, b, c, 2.1) for z, x, y, a, b, c in (
        (.10, .126, .012, .040, .044, .046), (.18, .125, .012, .042, .046, .050), (.28, .122, .010, .052, .054, .064), (.37, .119, .008, .059, .062, .070), (.44, .117, .004, .059, .066, .062), (.51, .116, .000, .055, .066, .055))])
    s["foot"] = Limb([(t, (x, -t, z), a, b, c, n) for t, x, z, a, b, c, n in (
        (-.088, .127, .052, .016, .030, .022, 2.2), (-.070, .127, .056, .035, .046, .034, 2.4), (-.030, .127, .062, .042, .060, .038, 2.4), (.020, .128, .060, .043, .056, .036, 2.4),
        (.070, .129, .050, .049, .043, .030, 2.4), (.110, .130, .043, .053, .034, .026, 2.4), (.140, .130, .038, .048, .024, .022, 2.2), (.156, .130, .035, .030, .013, .014, 2.0))], front=(0, 0, 1))
    s["ank"] = Limb([(z, (x, y, z), a, b, c, 2.1) for z, x, y, a, b, c in (
        (.055, .127, .030, .035, .042, .042), (.10, .126, .016, .040, .046, .048), (.15, .125, .013, .040, .044, .048), (.225, .124, .012, .048, .048, .056))])
    for k, dx in enumerate(TOE_X):
        x, q = .130 + dx, (-1, 1)[k]
        s["toe%d" % k] = Limb([(t, (x + q * e, -t, z), a, b, c, n) for t, e, z, a, b, c, n in (
            (.100, .000, .038, .021, .027, .024, 2.3), (.130, .001, .035, .0250, .025, .024, 2.4), (.162, .002, .032, .0250, .022, .023, 2.4), (.190, .001, .028, .0215, .018, .020, 2.3),
            (.210, -.001, .023, .0155, .013, .015, 2.1), (.222, -.002, .019, .0080, .006, .009, 2.0))], front=(0, 0, 1))
    return s


# ----------------------------------------------------------------- muscles ---
def muscles(S):
    A, L, T = S["arm"], S["leg"], S["torso"]
    U, E = L_UP, L_ARM
    m = []
    add = lambda path, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: m.append((path, r if callable(r) else belly(r, ends, peak), n, tw, lit))
    on_ = lambda s, tus, r, n=9, tw=.18, lit=0.0, ends=.42, peak=.45: add(along(s, tus, r if callable(r) else belly(r, ends, peak)), r, n, tw, lit, ends, peak)
    # shoulder and arm
    on_(A, [(-.045, 35), (.04, 48), (.16, 82)], .031, 10, ends=.5)
    on_(A, [(-.050, 90), (.05, 92), (.175, 92)], .033, 11, ends=.5)
    on_(A, [(-.045, 148), (.04, 136), (.16, 102)], .031, 10, ends=.5)
    on_(A, [(.030, 335), (.14, 338), (.25, 345), (U + .015, 350)], .027, 9, .22, .7)
    on_(A, [(.030, 15), (.14, 16), (.25, 10), (U + .015, 5)], .027, 9, -.22, .7)
    on_(A, [(.110, 68), (.20, 60), (U + .010, 48)], .021, 8)
    on_(A, [(.020, 215), (.13, 205), (.24, 190), (U - .005, 180)], .029, 10, .15, .5)
    on_(A, [(.040, 150), (.13, 148), (.23, 162), (U - .005, 176)], .027, 9, -.15)
    on_(A, [(.090, 250), (.19, 246), (U - .010, 232)], .022, 8)
    on_(A, [(.020, 285), (.12, 288), (.22, 290)], .022, 8)
    for a, b, c, d, r in ((56, 46, 32, 20, .0235), (112, 110, 104, 95, .0225), (160, 154, 142, 130, .0215), (300, 310, 328, 345, .0220), (232, 240, 250, 262, .0220), (196, 195, 198, 204, .0190)):
        on_(A, [(U - .045 if a == 56 else U - .008, a), (U + .06, b), (U + .16, c), (E - .012, d)], r, 8, .20, .55, peak=.36)
    # thigh
    on_(L, [(.95, 22), (.78, 8), (.63, 0), (.548, 0)], .037, 11, .10, .3)
    on_(L, [(.92, 72), (.75, 62), (.62, 48), (.552, 34)], .035, 11, .16)
    on_(L, [(.78, 318), (.65, 318), (.555, 328)], .031, 10, -.16, .5, peak=.60)
    on_(L, [(.93, 288), (.78, 286), (.63, 290)], .035, 10, .12)
    on_(L, [(.91, 252), (.73, 254), (.56, 262), (.47, 292)], .022, 8, .10)
    on_(L, [(.91, 150), (.73, 145), (.58, 130), (.495, 112)], .034, 11, .14, .4)
    on_(L, [(.91, 205), (.73, 208), (.58, 222), (.49, 248)], .034, 11, -.14, .4)
    on_(L, [(.97, 98), (.77, 100), (.56, 92)], .024, 8, .08)
    on_(L, [(.88, 178), (.70, 178), (.60, 176)], .026, 8, .08)
    # calf
    on_(L, [(.505, 155), (.41, 150), (.30, 166)], .031, 10, .14, .4, peak=.42)
    on_(L, [(.505, 205), (.40, 208), (.29, 194)], .032, 10, -.14, .4, peak=.42)
    on_(L, [(.35, 180), (.23, 180), (.13, 180), (.075, 180)], lambda f: .0165 - .003 * f, 7, .30)
    on_(L, [(.475, 36), (.37, 28), (.22, 12), (.11, 352)], .021, 8, .12, peak=.32)
    on_(L, [(.475, 88), (.35, 90), (.20, 108), (.11, 128)], .021, 8, .12, peak=.32)
    on_(L, [(.42, 250), (.29, 242), (.15, 218)], .021, 8, .12)
    on_(L, [(.46, 318), (.30, 314), (.13, 324)], .017, 7, .12)
    # belly: two upright bands, five diagonal ones wrapping from the ribs
    on_(T, [(1.31, 9), (1.19, 11), (1.06, 11), (.95, 8)], .023, 8, .06, .9, .75)
    on_(T, [(1.30, 27), (1.18, 29), (1.06, 28), (.95, 22)], .021, 8, -.06, .9, .75)
    for k in range(6):
        on_(T, [(1.315 - .036 * k, 116 - 2 * k), (1.232 - .036 * k, 82), (1.140 - .034 * k, 46)], .0190, 8, .10, .6, .62)
    for k in range(3):
        on_(T, [(1.405 - .040 * k, 104), (1.360 - .040 * k, 72), (1.322 - .038 * k, 48)], .0185, 8, .12)
    on_(T, [(1.435, 108), (1.31, 116), (1.19, 134), (1.05, 156)], .028, 10, .12, .3)
    on_(T, [(1.445, 128), (1.32, 138), (1.19, 150), (1.05, 166)], .026, 9, -.12)
    on_(T, [(1.51, 170), (1.32, 168), (1.12, 167), (.95, 165)], .0225, 8, .10, 0, .8)
    for z, u, z2 in ((1.425, 12, 1.455), (1.385, 12, 1.435), (1.345, 14, 1.405)):
        on_(T, [(z, u), (z + .008, 45), (z2, 78)], .027, 9, .10)
    # neck, shoulder blade, collarbone
    add([vec(.030, .062, 1.640), vec(.080, .052, 1.545), vec(.170, .026, 1.512)], .026, 9)
    add([vec(.022, .080, 1.580), vec(.080, .094, 1.500), vec(.160, .072, 1.455)], .026, 9)
    add([vec(.030, .078, 1.415), vec(.100, .080, 1.415), vec(.170, .062, 1.435)], .027, 9)
    add([vec(.095, .086, 1.330), vec(.165, .064, 1.410), vec(.212, .036, 1.445)], .026, 9)
    add([vec(.030, -.066, 1.462), vec(.110, -.052, 1.488), vec(.182, -.022, 1.505)], .024, 8)
    add([vec(.050, .036, 1.690), vec(.046, -.018, 1.590), vec(.018, -.056, 1.498)], .0175, 7, .3, .7, ends=.6)
    add([vec(.050, .010, 1.660), vec(.054, .006, 1.570), vec(.078, -.006, 1.508)], .0180, 7, .3, .4, ends=.6)
    add([vec(.026, .070, 1.700), vec(.030, .066, 1.610), vec(.030, .080, 1.515)], .0235, 8, .2, 0, ends=.7)
    add([vec(.013, -.034, 1.640), vec(.015, -.042, 1.560), vec(.012, -.058, 1.488)], .0150, 7, .2, .7, ends=.8)
    # hips
    add([vec(.050, .082, 1.020), vec(.108, .094, .935), vec(.142, .034, .855)], .042, 12, .1)
    add([vec(.026, .082, .985), vec(.066, .092, .905), vec(.106, .062, .845)], .040, 11, .1)
    add([vec(.098, .036, 1.045), vec(.142, .016, .965), vec(.152, -.002, .890)], .034, 10, .1)
    add([vec(.070, -.056, 1.015), vec(.100, -.068, .945), vec(.104, -.058, .860)], .030, 9, .1)
    add([vec(.128, -.036, 1.000), vec(.120, -.084, .860), vec(.076, -.066, .720), vec(.062, -.012, .575)], .019, 8, .3)
    add([vec(.030, -.030, .975), vec(.044, -.028, .900), vec(.060, -.010, .840)], .030, 9, .1)
    return m


# -------------------------------------------------------------------- head ---
def head(M, S):
    H = S["head"]
    M.density = 1.30
    grid_tube(M, loft(H, .03, .985, 18, 18, -.0045), "deep_f", HD)
    # sockets: three slits, one upright and two slanting down toward it
    plate(M, H, (.225, .425), (-66, 66), -.0045, .0018, "deep_f", HD, bev=.0008, step=.020, lip=.001, art=lambda d: d.paint("cut", d.rim * 0 - 1, .9))
    lid = [(0, .290), (.14, .299), (1, .398)]                               # line of the side eyes, inner to outer
    lc = curve(lid)
    plate(M, H, (.27, .41), (8, 62), -.0026, .0030, "eye_f", HD, bev=.0012, step=.010, lip=.001, mirror=True, T0=lambda b: lc(b) - .0112 * (1 - b ** 3) - .002, T1=lambda b: lc(b) + .0112 * (1 - b ** 3) + .002, art=art_eye)
    plate(M, H, (.345, .520), (-3.4, 3.4), -.0026, .0030, "eye_f", HD, bev=.0010, step=.010, lip=.001, U0=[(0, -.8), (.22, -3.0), (.62, -3.4), (1, -.5)], U1=[(0, .8), (.22, 3.0), (.62, 3.4), (1, .5)], art=art_eye)
    M.fine = .80
    # muzzle: one long wedge from the chin to the lower lids
    up = lambda b: lc(min(1, max(0, (abs(2 * b - 1) * 66 - 8) / 54))) - .0125 if abs(2 * b - 1) * 66 > 8 else .2775 + (8 - abs(2 * b - 1) * 66) / 8 * .058
    plate(M, H, (.02, .30), (-66, 66), .0005, .0092, "shell_f", HD, bev=.0026, step=.0125, lip=.004, eb=(.40, .44, .5, .56, .60), T0=[(0, .175), (.24, .085), (.5, .012), (.76, .085), (1, .175)], T1=up,
          U0=[(0, -26), (.35, -58), (1, -66)], U1=[(0, 26), (.35, 58), (1, 66)], h=lambda a, b: .0090 * max(0.0, 1 - abs(2 * b - 1) / .34) * float(smooth(1.02, .55, a)) + .003 * bump(abs(2 * b - 1), .62, .16) * a,
          art=art_shell(.0050, .0021, songs=[dict(pts=[(.94, .62), (.52, .10), (.24, -.70)], lines=3, gap=.0042, notes=3, lit=0), dict(pts=[(-.94, .62), (-.52, .10), (-.24, -.70)], lines=3, gap=.0042, notes=3, lit=0)], cracks=[((.30, .52), -100, .034, .0011, 2)]))
    # brows: heavy lids that come together over the middle eye
    bt = lambda b: lc(b) + .0125
    plate(M, H, (.30, .56), (3.6, 68), .0005, .0105, "shell_f", HD, bev=.0026, step=.0125, lip=.004, mirror=True, sided=True, T0=bt, T1=[(0, .552), (.5, .560), (1, .520)], U0=[(0, 6.6), (.16, 4.4), (.62, 4.6), (.86, .6), (1, .4)], U1=[(0, 64), (1, 70)],
          h=lambda a, b: .0065 * bump(a, .16, .15) * (1 - .4 * b) + .004 * bump(b, .06, .10),
          art=lambda d: art_shell(.0050, .0021, songs=[dict(pts=[(-.45 * d.side, .92), (.05 * d.side, .15), (.90 * d.side, -.05)], lines=4, gap=.0043, notes=4, lit=1)], cracks=[((.10, .15), 60, .040, .0012, 3)] if d.side > 0 else ())(d))
    # crown: five scales running back into a crest
    for k in range(5):
        t = .515 + .095 * k
        w = 62 - 2 * k
        plate(M, H, (t, t + .13), (-w, w), .0010 + .0008 * (4 - k) * .5, .0085, ("shell_f", "deep_f")[k % 2], HD, bev=.0024, step=.0135, lip=.005, eb=(.44, .5, .56), T0=[(0, t + .045), (.5, t - .012), (1, t + .045)], T1=[(0, min(.985, t + .135)), (.5, min(.995, t + .115)), (1, min(.985, t + .135))],
              h=lambda a, b: .0120 * max(0.0, 1 - abs(2 * b - 1) / .22) * (.55 + .45 * a) , art=art_shell(.0046, .0021, grooves=[[(-.52, -.6), (-.34, .9)], [(.52, -.6), (.34, .9)]]))
        seam(M, H, [(t + .036, -w + 8), (t + .006, -w * .45), (t - .008, 0), (t + .006, w * .45), (t + .036, w - 8)], .0050, .0013, "light_f", HD, n=17)
    # temples: ear organ with three gills, then the jaw blade that hooks under the chin
    plate(M, H, (.12, .56), (62, 128), -.0008, .0085, "deep_f", HD, bev=.0026, step=.0150, lip=.005, mirror=True, T0=[(0, .19), (.4, .13), (1, .20)], T1=[(0, .52), (1, .60)], art=art_shell(.0050, .0021, slots=[(-.05, .28, .020, .034, 5, 18)]))
    plate(M, H, (.25, .50), (78, 122), .0072, .0062, "steel_f", HD, bev=.0022, step=.0130, lip=.004, mirror=True, T0=[(0, .34), (.55, .245), (1, .33)], T1=[(0, .42), (.6, .455), (1, .52)], art=art_shell(.0040, .0019, lit=[[(-.55, .10), (.0, -.12), (.5, .12)]]))
    plate(M, H, (.03, .26), (42, 104), .0088, .0075, "shell_f", HD, bev=.0024, step=.0125, lip=.004, mirror=True, T0=[(0, .035), (.35, .100), (1, .200)], T1=[(0, .110), (.45, .215), (1, .300)], h=lambda a, b: .004 * math.sin(math.pi * a), art=art_shell(.0042, .0021, grooves=[[(-.8, -.1), (.8, .25)]]))
    horn(M, [(0, (.036, -.058, 1.622), .0050, .013, .012), (.5, (.033, -.086, 1.596), .0045, .011, .009), (1, (.026, -.110, 1.572), .0008, .002, .0015)], "steel_f", HD, 10, 7, True, front=(0, -.6, -.8))
    # long cowl plates run from the temple to the tip of the crest
    plate(M, H, (.50, .985), (60, 132), .0012, .0082, "shell_f", HD, bev=.0026, step=.0150, lip=.005, mirror=True, T0=[(0, .56), (.45, .50), (1, .60)], T1=[(0, .955), (.5, .985), (1, .90)], U0=[(0, 64), (1, 56)], U1=[(0, 122), (.6, 128), (1, 108)],
          h=lambda a, b: .0050 * bump(b, .42, .22), art=art_shell(.0050, .0022, songs=[dict(pts=[(-.15, -.80), (.10, -.10), (.02, .72)], lines=3, gap=.0050, notes=5, lit=1)]))
    # crest blade
    cp = lambda t, h: tuple(H.P(t, 0) + H.N(t, 0) * h)
    horn(M, [(0, cp(.56, .004), .0045, .006, .020), (.25, cp(.68, .014), .0055, .013, .020), (.65, cp(.86, .013), .0045, .011, .018), (1, tuple(H.P(.995, 0) + vec(0, .040, .004)), .0008, .002, .002)], "steel_f", HD, 12, 15, front=(0, 0, 1))
    for (x, y, z), (x1, y1, z1), r in (((.056, .052, 1.752), (.066, .186, 1.782), .0145), ((.055, .040, 1.708), (.064, .150, 1.722), .0120)):
        a, e = vec(x, y, z), vec(x1, y1, z1)
        horn(M, [(0, tuple(a), .0045, r * .8, r * .8), (.4, tuple(a + (e - a) * .4 + vec(.005, 0, -.004)), .0045, r, r), (1, tuple(e), .0007, .0015, .0015)], "steel_f", HD, 10, 9, True, front=(0, 0, 1))
    M.fine = 1.0
    # hoses from the skull down into the spine ridge
    w = lambda f: {HD: 1 - float(smooth(.15, .60, f)), NK: 0.0} if f < .15 else {k: v for k, v in {HD: 1 - float(smooth(.15, .60, f)), NK: float(smooth(.15, .60, f)) * (1 - float(smooth(.55, .95, f))), CH: float(smooth(.55, .95, f))}.items() if v > .004}
    for k, (x, r) in enumerate(((.014, .0095), (.038, .0085), (.056, .0070))):
        cable(M, [vec(x, .104 - .012 * k, 1.752 - .020 * k), vec(x + .006, .128 - .016 * k, 1.690 - .012 * k), vec(x + .012, .118 - .012 * k, 1.610), vec(x + .016, .122 - .010 * k, 1.530)], r, "hose_f", NK, 9, .0074, mirror=True, weights=w, light=.9 if k == 1 else 0)
    M.density = 1.0


# ------------------------------------------------------------------- torso ---
def torso_armour(M, S):
    T, C = S["torso"], S["collar"]
    M.density = 1.10
    # the song core: a column of light behind ribs, framed by the breastplates
    plate(M, T, (1.255, 1.452), (-7, 7), .0010, .0030, "eye", CH, bev=.0012, step=.020, lip=.002, U0=[(0, -1), (.4, -5), (1, -6.5)], U1=[(0, 1), (.4, 5), (1, 6.5)], art=art_eye)
    for k in range(6):
        z = 1.300 + .027 * k
        w = 7.5 + .7 * k
        plate(M, T, (z, z + .012), (-w, w), .0055, .0070, "deep", CH, bev=.0022, step=.016, lip=.003, T0=[(0, z + .007), (.5, z - .003), (1, z + .007)], T1=[(0, z + .017), (.5, z + .009), (1, z + .017)], h=ridge(.0030), art=art_shell(0, .0016))
    # breastplates: a dark one below, the big shell over it
    plate(M, T, (1.285, 1.425), (9, 98), .0040, .0075, "deep", CH, bev=.0028, step=.0205, lip=.010, mirror=True, T0=[(0, 1.262), (.22, 1.290), (.55, 1.318), (1, 1.408)], T1=[(0, 1.40), (.5, 1.430), (1, 1.446)], U0=[(0, 5), (1, 9)], U1=[(0, 74), (.45, 90), (1, 72)],
          art=art_shell(.0062, .0025, grooves=[[(-.5, -1), (-.15, .1), (.9, .55)]], cracks=[((-.52, -.35), 35, .060, .0014, 3)]))
    keel = lambda a, b: .0120 * bump(b, .10, .13) * float(smooth(0, .3, a)) + .0085 * float(smooth(.60, 1, b)) * a + .004 * math.sin(math.pi * a) * bump(b, .45, .25)
    plate(M, T, (1.345, 1.492), (7, 80), .0110, .0090, "shell", CH, bev=.0032, step=.0165, lip=.010, mirror=True, sided=True, T0=[(0, 1.312), (.20, 1.342), (.42, 1.372), (.72, 1.398), (1, 1.458)], T1=[(0, 1.472), (.20, 1.494), (.6, 1.502), (1, 1.490)],
          U0=[(0, 6), (.5, 8.5), (1, 11)], U1=[(0, 52), (.45, 62), (1, 50)], h=keel,
          art=lambda d: art_shell(.0070, .0027, songs=[dict(pts=[(-.62 * d.side, -.62), (-.28 * d.side, .10), (.30 * d.side, .34), (.92 * d.side, .30)], lines=5, gap=.0062, notes=7, lit=2, fan=1.25)],
                                  cracks=[((.35, -.10), -35, .070, .0018, 5), ((-.45, .72), -20, .034, .0012, 2)] if d.side < 0 else [((-.55, .45), -70, .046, .0014, 3)])(d))
    seam(M, T, [(1.322, 10), (1.352, 24), (1.382, 38), (1.408, 56)], .0125, .0016, "light", CH, True, 22)
    # ribs: three hooked blades a side, sweeping up and back
    for k in range(3):
        z = 1.280 - .043 * k
        plate(M, T, (z - .03, z + .05), (15 + 2 * k, 100 - 8 * k), .0040 - .0006 * k, .0070, ("shell", "deep", "shell")[k], AB if k < 2 else LO, bev=.0024, step=.0195, lip=.008, mirror=True,
              T0=[(0, z - .044), (.18, z - .034), (.50, z - .006), (1, z + .068)], T1=[(0, z - .032), (.20, z - .006), (.55, z + .026), (1, z + .076)], h=lambda a, b: .0055 * math.sin(math.pi * a) * (1 - .5 * b), art=art_shell(.0044, .0022))
    # belly: narrow scutes, so the cable muscles show either side
    for k in range(4):
        z, w = 1.196 - .041 * k, 12.5 + .8 * k
        plate(M, T, (z - .03, z + .02), (-w, w), .0045, .0068, ("deep", "shell")[k % 2], AB if k == 0 else LO if k < 3 else PE, bev=.0022, step=.0165, lip=.006, eb=(.5,), T0=[(0, z - .012), (.5, z - .042), (1, z - .012)], T1=[(0, z + .014), (.5, z - .002), (1, z + .014)], h=ridge(.0055, .8), art=art_shell(.0042, .0021))
    # gorget: tall blades that stand clear of the neck
    plate(M, C, (1.492, 1.625), (28, 166), .0010, .0075, "shell", CH, bev=.0028, step=.0195, lip=.008, mirror=True, back=True, T0=[(0, 1.500), (.35, 1.512), (.7, 1.505), (1, 1.500)], T1=[(0, 1.526), (.22, 1.560), (.52, 1.604), (.80, 1.622), (1, 1.596)],
          h=lambda a, b: .004 * math.sin(math.pi * a), art=art_shell(.0062, .0025, songs=[dict(pts=[(-.72, -.20), (0, .05), (.82, .12)], lines=3, gap=.0056, notes=5, lit=1)]))
    plate(M, C, (1.486, 1.548), (-34, 34), .0030, .0075, "deep", CH, bev=.0026, step=.0185, lip=.008, back=True, eb=(.5,), T0=[(0, 1.496), (.5, 1.474), (1, 1.496)], T1=[(0, 1.530), (.5, 1.520), (1, 1.530)], h=ridge(.006, .4), art=art_shell(.0050, .0023, lit=[[(-.46, .1), (-.2, -.12)], [(.46, .1), (.2, -.12)]]))
    # back: shoulder-blade shells over dark lower ribs
    for k in range(3):
        z = 1.262 - .050 * k
        plate(M, T, (z - .04, z + .03), (112 + 4 * k, 166), .0030 - .0006 * k, .0068, ("deep", "shell", "deep")[k], AB if k < 2 else LO, bev=.0024, step=.0230, lip=.008, mirror=True, T0=[(0, z + .010), (.5, z - .018), (1, z - .034)], T1=[(0, z + .030), (.5, z + .022), (1, z + .016)], h=lambda a, b: .004 * math.sin(math.pi * a), art=art_shell(.0046, .0022))
    plate(M, T, (1.268, 1.482), (103, 165), .0075, .0085, "shell", CH, bev=.0030, step=.0205, lip=.010, mirror=True, sided=True, T0=[(0, 1.352), (.45, 1.290), (.8, 1.262), (1, 1.300)], T1=[(0, 1.462), (.5, 1.490), (1, 1.486)], U0=[(0, 120), (.4, 106), (1, 104)], U1=[(0, 162), (1, 164)],
          h=lambda a, b: .008 * bump(b, .42, .22) * math.sin(math.pi * a), art=lambda d: art_shell(.0066, .0026, songs=[dict(pts=[(.70 * d.side, -.50), (.10 * d.side, -.05), (-.60 * d.side, .62)], lines=4, gap=.0062, notes=6, lit=1)], cracks=[((.2, -.2), 120, .070, .0016, 4)] if d.side < 0 else ())(d))
    # yoke: lames over the trapezius tie the neck to the shoulders
    Y = S["yoke"]
    for k in range(2):
        t = .064 + .040 * k
        plate(M, Y, (t, t + .056), (18, 158), .0046 - .0016 * k, .0072, ("shell", "deep")[k], "DEF-shoulder.L" if k else CH, bev=.0026, step=.0180, lip=.007, mirror=True, back=True, T0=[(0, t + .012), (.5, t), (1, t + .012)], T1=[(0, t + .050), (.42, t + .064), (1, t + .046)],
              h=lambda a, b: .004 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_shell(.0048, .0023, songs=[dict(pts=[(-.1, -.8), (.15, .0), (-.1, .8)], lines=2, gap=.0052, notes=3, lit=1)] if k == 0 else ()))
    # spine ridge: eleven saddles, each carrying a blade
    for k in range(12):
        z = 1.500 - .049 * k
        b = CH if z > 1.31 else AB if z > 1.19 else LO if z > 1.05 else PE
        q = 14.5 - .55 * k + (3 if k > 7 else 0)
        plate(M, T, (z - .05, z), (180 - q, 180 + q), .0100 - .0004 * k, .0075, ("shell", "deep")[k % 2], b, bev=.0024, step=.0170, lip=.006, eb=(.5,), T0=[(0, z - .030), (.5, z - .056), (1, z - .030)], T1=[(0, z), (.5, z - .014), (1, z)], h=ridge(.0085, .7), art=art_shell(.0040, .0021))
        p, n = T.P(z - .018, 180), vec(0, 1, 0)
        L = .066 * (.62 + .38 * math.sin(math.pi * min(1, (k + 2.2) / 9))) * (1 if k < 9 else .8)
        horn(M, [(0, tuple(p + n * .008 + vec(0, 0, -.004)), .0052, .020, .022), (.45, tuple(p + n * (.012 + L * .45) + vec(0, 0, -L * .16)), .0040, .012, .016), (1, tuple(p + n * (.010 + L) + vec(0, 0, -L * .62)), .0007, .0015, .0015)], "steel", b, 10, 7, front=(0, 0, 1))
        if k < 11:
            seam(M, T, [(z - .036, 180 - q + 2), (z - .049, 172), (z - .054, 180), (z - .049, 188), (z - .036, 180 + q - 2)], .0140 - .0004 * k, .0014, "light", b, n=11)
    M.density = 1.0


# ---------------------------------------------------------------- shoulders ---
def pauldrons(M, S):
    c = SH + vec(.000, -.002, .008)
    P, A = Ball(c, (.094, .102, .094), n=2.05), S["arm"]
    kw = dict(mirror=True, back=True, lip=.009)
    plate(M, Ball(c, (.082, .090, .083)), (-22, 124), (-76, 76), .0010, .0060, "deep", UB, bev=.0026, step=.0250, mirror=True, lip=.008, T0=[(0, 4), (.5, -24), (1, 4)], U0=[(0, -52), (.4, -76), (1, -48)], U1=[(0, 52), (.4, 76), (1, 48)], art=art_shell(.0060, .0024, grooves=[[(-.6, -.5), (0, -.7), (.6, -.5)], [(-.7, .1), (0, -.1), (.7, .1)]]))
    # lowest lame lies on the arm
    w = [(0, 8), (.35, 48), (1, 60)]
    plate(M, A, (.060, .165), (30, 150), .0085, .0068, "deep", UB, bev=.0026, step=.0180, T0=[(0, .100), (.30, .130), (.5, .172), (.70, .130), (1, .100)], T1=.060, U0=[(a, 90 - x) for a, x in w], U1=[(a, 90 + x) for a, x in w], h=ridge(.007, .6), art=art_shell(.0052, .0024), **kw)
    w = [(0, 6), (.30, 44), (.65, 60), (1, 52)]
    plate(M, P, (-18, 46), (-60, 60), .0085, .0072, "shell", UB, bev=.0028, step=.0175, T0=[(0, 8), (.30, -4), (.52, -24), (.74, -4), (1, 8)], U0=flipu(w), U1=w, h=lambda a, b: .010 * max(0.0, 1 - abs(2 * b - 1.04) / .5), art=art_shell(.0056, .0025, cracks=[((-.5, .1), 10, .040, .0013, 3)]), **kw)
    # the great shell: rises to a hooked point behind the shoulder
    w = [(0, 10), (.24, 52), (.62, 60), (1, 30)]
    rise = lambda a, b: .0150 * max(0.0, 1 - abs(2 * b - 1.10) / .55) + .020 * max(0.0, 1 - a / .5) ** 1.6 + .010 * bump(a, .72, .20) * bump(b, .5, .3)
    plate(M, P, (10, 132), (-62, 64), .0115, .0092, "shell", UB, bev=.0032, step=.0145, sided=True, T0=[(0, 30), (.28, 20), (.55, -6), (.80, 22), (1, 36)], U0=flipu(w), U1=w, h=rise,
          art=lambda d: art_shell(.0074, .0028, songs=[dict(pts=[(-.80 * d.side, .10), (-.20 * d.side, -.22), (.25 * d.side, .15), (.62 * d.side, .72)], lines=5, gap=.0062, notes=7, lit=2, fan=.8)],
                                  cracks=[((.30, .35), -120, .075, .0018, 5)] if d.side > 0 else [((-.25, .45), -60, .055, .0015, 4)])(d), **kw)
    seam(M, P, [(18, -46), (4, -24), (-12, 2), (4, 28), (20, 48)], .0135, .0017, "light", UB, True, 21)
    seam(M, A, [(.108, 44), (.134, 66), (.160, 90), (.134, 114), (.108, 136)], .0070, .0015, "light", UB, True, 21)
    # hooked blades: a pair a side, longer on the left
    for sd, k in ((False, 1.0), ("R", .62)):
        for j, (y, l) in enumerate(((-.006, .098), (.034, .076))):
            o = c + vec(.036, y, .104)
            l *= k
            horn(M, [(0, tuple(o + vec(-.006, .004, -.014)), .0075, .026, .024), (.35, tuple(o + vec(.012, .010 + l * .08, l * .32)), .0062, .020, .020), (.70, tuple(o + vec(.034 * k, .024 + l * .16, l * .70)), .0045, .012, .013), (1, tuple(o + vec(.066 * k, .052, l * 1.05)), .0008, .002, .002)], "steel", UB, 12, 14, sd, front=(1, 0, -.2))


# -------------------------------------------------------------------- arms ---
def arms(M, S):
    A = S["arm"]
    U, E = L_UP, L_ARM
    w = [(0, 3), (.30, 30), (.75, 42), (1, 40)]
    plate(M, A, (.120, U - .030), (44, 136), .0030, .0072, "shell", UB, bev=.0028, step=.0195, lip=.008, mirror=True, T0=U - .030, T1=.120, U0=[(a, 74 - x * 1.25) for a, x in w], U1=[(a, 80 + x * 1.25) for a, x in w], h=ridge(.006, .6), art=art_shell(.0054, .0024, songs=[dict(pts=[(-.55, .80), (-.30, .10), (-.10, -.66)], lines=3, gap=.0052, notes=4, lit=1)], grooves=[[(.4, .9), (.15, -.5)]]))
    for k in range(2):
        t = U - .092 + .034 * k
        plate(M, A, (t, t + .036), (-104, 34), .0022 + .0012 * k, .0060, ("deep", "shell")[k], UB, bev=.0022, step=.0180, lip=.005, mirror=True, T0=[(0, t + .008), (.55, t + .012), (1, t - .004)], T1=[(0, t + .030), (.55, t + .038), (1, t + .026)], art=art_shell(.0042, .0021))
    # elbow: pointed cop with a spur that trails behind
    e = vec(*arm_c(U)) + vec(0, .004, 0)
    ax = unit(WR - SH)
    out = unit(vec(A45 * .72, .68, A45 * .72))
    B = Ball(e, (.060, .056, .055), out=tuple(out), up=tuple(-ax), side=tuple(np.cross(out, -ax)))
    w = [(0, 2), (.30, 44), (.55, 58), (.78, 40), (1, 2)]
    plate(M, B, (-68, 74), (-60, 60), -.0020, .0078, "deep", FB, bev=.0028, step=.0165, lip=.007, mirror=True, back=True, U0=flipu(w), U1=w, h=lambda a, b: .010 * max(0, 1 - abs(2 * b - 1) / .4) * math.sin(math.pi * a), art=art_shell(.0054, .0025))
    o = e + out * .060
    horn(M, [(0, tuple(o - out * .012 + ax * .012), .0060, .020, .020), (.5, tuple(o + out * .030 - ax * .012), .0048, .013, .014), (1, tuple(o + out * .052 - ax * .056), .0008, .002, .002)], "steel", FB, 12, 9, True, front=tuple(ax))
    # upper-arm feed hoses
    for k, (u0, u1, u2) in enumerate(((128, 118, 128), (142, 134, 146))):
        cable(M, [A.P(.075, u0) + A.N(.075, u0) * .004, A.P(.150, u1) + A.N(.150, u1) * .010, A.P(U - .045, u2) + A.N(U - .045, u2) * .008, A.P(U + .006, u2 + 8) - A.N(U + .006, u2 + 8) * .004], .0062, "hose", UB, 8, .0066, mirror=True, light=.8 if k else 0)


def wrists(M, S):
    """Bracelet of five overlapping scales."""
    A, E = S["arm"], L_ARM
    for k in range(5):
        u = 20 + 72 * k
        plate(M, A, (E - .058, E + .008), (u - 35, u + 35), .0112 - .0014 * (k % 2), .0056, "deep_f" if k % 2 else "shell_f", FB, bev=.0022, step=.0175, lip=.005, mirror=True, T0=[(0, E - .036), (.5, E - .060), (1, E - .036)], T1=[(0, E - .004), (.5, E + .008), (1, E - .004)], h=ridge(.003, .7), art=art_shell(.0040, .0020))


def gauntlet(M, S):
    """Left forearm: layered guard with a long blade along its outer edge."""
    A = S["arm"]
    U, E = L_UP, L_ARM
    w = [(0, 2), (.20, 46), (.60, 60), (1, 46)]
    plate(M, A, (U + .030, E - .008), (30, 150), .0035, .0075, "deep_f", FB, bev=.0028, step=.0185, lip=.007, T0=E - .004, T1=U + .030, U0=[(a, 92 - x) for a, x in w], U1=[(a, 92 + x) for a, x in w], art=art_shell(.0054, .0024, grooves=[[(-.72, .8), (-.45, -.4)], [(.72, .8), (.45, -.4)]]))
    w = [(0, 1), (.28, 30), (.66, 42), (1, 24)]
    plate(M, A, (U + .022, E - .034), (48, 136), .0112, .0080, "shell_f", FB, bev=.0030, step=.0150, lip=.007, eb=(.5,), T0=E - .034, T1=U + .022, U0=[(a, 92 - x) for a, x in w], U1=[(a, 92 + x) for a, x in w], h=ridge(.009, .55),
          art=art_shell(.0056, .0025, songs=[dict(pts=[(-.62, .82), (-.42, .15), (-.10, -.72)], lines=3, gap=.0050, notes=4, lit=1), dict(pts=[(.62, .82), (.42, .15), (.10, -.72)], lines=3, gap=.0050, notes=4, lit=1)], cracks=[((.15, .30), -80, .055, .0015, 3)]))
    plate(M, A, (U + .052, E - .060), (-128, -6), .0030, .0066, "deep_f", FB, bev=.0026, step=.0195, lip=.007, T0=[(0, E - .080), (.5, E - .058), (1, E - .072)], T1=[(0, U + .072), (.5, U + .044), (1, U + .060)], h=ridge(.004, .7), art=art_shell(.0050, .0023, grooves=[[(0, -.8), (0, .8)]]))
    d = unit(WR - EL)
    n = A.N(U + .13, 128)
    p = lambda s, h: tuple(EL + d * s + n * h)
    horn(M, [(0, p(-.055, .098), .0008, .002, .002), (.20, p(.010, .072), .0050, .012, .016), (.55, p(.120, .062), .0055, .010, .018), (.85, p(.215, .056), .0045, .007, .014), (1, p(.275, .058), .0008, .001, .002)], "steel_f", FB, 12, 15, front=tuple(n))
    seam(M, A, [(E - .052, 72), (U + .110, 54), (U + .050, 58)], .0112, .0014, "light_f", FB, n=16)
    seam(M, A, [(E - .052, 112), (U + .110, 130), (U + .050, 126)], .0112, .0014, "light_f", FB, n=16)


def rifle(M, S):
    """Right forearm (drawn on the left, then mirrored): receiver, cell, shroud and a two-pronged tuning fork."""
    A = S["arm"]
    U, E = L_UP, L_ARM
    d = unit(WR - EL)
    o = unit(A.N(U + .12, 90) - d * float(A.N(U + .12, 90) @ d))        # away from the body
    x = np.cross(d, o)                                                  # across the gun
    K = dict(mirror="R")
    at = lambda s, h, w=0.0: EL + d * s + o * h + x * w
    M.density = 1.35
    # cradle: two clamps round the forearm and a saddle between them
    for s_, wd in ((.045, .030), (.200, .026)):
        plate(M, A, (U + s_ - wd / 2, U + s_ + wd / 2), (-62, 242), .0030, .0072, "deep_f", FB, bev=.0024, step=.0185, lip=.005, art=art_shell(.0044, .0021), **K)
        for u in (4, 176):
            bolt(M, A, U + s_, u, .0100, .0058, "bronze_f", FB, "R", 10)
    plate(M, A, (U + .010, E - .010), (52, 128), .0040, .0120, "deep_f", FB, bev=.0026, step=.0200, lip=.005, art=art_shell(.0050, .0021), **K)
    # receiver: one sculpted body, wedge at the back, stepped at the front
    R = Limb([(s, tuple(at(s, h)), a, f, b, n) for s, h, a, f, b, n in (
        (-.130, .112, .007, .012, .014, 2.6), (-.092, .107, .021, .028, .026, 3.0), (-.020, .102, .0310, .040, .036, 3.4), (.060, .100, .0340, .044, .039, 3.6), (.150, .099, .0330, .043, .038, 3.6), (.225, .098, .0290, .037, .033, 3.2), (.290, .097, .0245, .030, .028, 2.8), (.345, .097, .0210, .025, .024, 2.6))], front=tuple(o))
    grid_tube(M, loft(R, -.120, .345, 24, 16), "deep_f", FB, mirror="R")
    M.fine = .85
    plate(M, R, (-.108, .205), (-46, 46), .0006, .0075, "shell_f", FB, bev=.0026, step=.0165, lip=.005, eb=(.5,), T1=[(0, .176), (.5, .222), (1, .176)], T0=[(0, -.070), (.5, -.112), (1, -.070)], h=ridge(.0050, .5), art=art_shell(.0046, .0021, slots=[(0, -.42, .012, .050, 7, 0)], lit=[[(0, .10), (0, .62)]]), **K)
    for sg in (1, -1):
        U0, U1 = (54, 132) if sg > 0 else (-132, -54)
        plate(M, R, (-.080, .120), (U0, U1), .0006, .0068, "shell_f", FB, bev=.0024, step=.0170, lip=.005, sided=False, T0=[(0, -.090), (1, -.055)] if sg > 0 else [(0, -.055), (1, -.090)], T1=[(0, .150), (.5, .118), (1, .096)] if sg > 0 else [(0, .096), (.5, .118), (1, .150)],
              art=art_shell(.0046, .0021, songs=[dict(pts=[(0, -.86), (.10, -.1), (-.05, .80)], lines=4, gap=.0050, notes=6, lit=2)], cracks=[((.1, .2), 80, .040, .0013, 3)]), **K)
        plate(M, R, (.140, .232), (U0 + 4, U1 - 4), .0006, .0056, "steel_f", FB, bev=.0020, step=.0160, lip=.004, T0=[(0, .168), (.5, .136), (1, .114)] if sg > 0 else [(0, .114), (.5, .136), (1, .168)], T1=.236, art=art_shell(.0038, .0018, slots=[(0, .05, .018, .040, 5, 0)]), **K)
    M.fine = 1.0
    # resonance cells: glass of light between finned ends, one each side under the receiver
    for side in (1, -1):
        c = at(.030, .074) + x * .0385 * side
        end = [(.0090, -.012), (.0132, -.009), (.0132, .007), (.0108, .009), (.0108, .013), (.0132, .015), (.0132, .020), (.0100, .023)]
        lathe(M, end, c, d, "bronze_f", FB, 14, **K)
        lathe(M, [(.0092, .0220), (.0092, .0800)], c, d, "light_f", FB, 14, wear=False, caps=(False, False), **K)
        for q in range(4):
            lathe(M, [(.0092, .0310 + .0118 * q), (.0122, .0318 + .0118 * q), (.0122, .0346 + .0118 * q), (.0092, .0354 + .0118 * q)], c, d, "deep_f", FB, 14, caps=(False, False), **K)
        lathe(M, end, c + d * .101, -d, "bronze_f", FB, 14, **K)
        for s_ in (.030, .118):
            box(M, (at(s_, .084) + x * .030 * side, x, o, d), (.020, .030, .012), "deep_f", FB, .0024, 2, mirror="R")
    # shroud: rings of cooling fins
    H_ = .097
    prof = [(.0185, 0)]
    for q in range(6):
        prof += [(.0262 - .0009 * q, .004 + .0125 * q), (.0262 - .0009 * q, .0105 + .0125 * q), (.0180, .0115 + .0125 * q), (.0180, .0150 + .0125 * q)]
    lathe(M, prof + [(.0235, .083), (.0235, .098), (.0170, .103)], at(.300, H_), d, "deep_f", FB, 16, scale=(1.18, .92), ref=tuple(o), **K)
    # the fork: two heavy tines, light strung between them
    for sg in (1, -1):
        horn(M, [(0, tuple(at(.360, H_ + sg * .0120)), .0135, .0130, .0130), (.10, tuple(at(.402, H_ + sg * .0290)), .0140, .0125, .0115), (.22, tuple(at(.445, H_ + sg * .0320)), .0125, .0115, .0105), (.70, tuple(at(.610, H_ + sg * .0300)), .0100, .0098, .0090), (.93, tuple(at(.692, H_ + sg * .0265)), .0076, .0080, .0072), (1, tuple(at(.738, H_ + sg * .0160)), .0012, .0014, .0014)],
             "steel_f", FB, 16, 26, "R", front=tuple(o * sg), sharp=2.3, art=art_tine)
        tube(M, [at(.424, H_ + sg * .0198), at(.520, H_ + sg * .0206), at(.610, H_ + sg * .0202), at(.688, H_ + sg * .0182)], .0022, "light_f", FB, 6, 16, mirror="R")
        for s_ in (.432, .508, .584):                                    # frets clasp each tine
            box(M, (at(s_, H_ + sg * .0312), x, o, d), (.0310, .0275, .0125), "bronze_f", FB, .0024, 2, mirror="R")
    tube(M, [at(.402, H_), at(.500, H_), at(.610, H_), at(.705, H_)], lambda f: .0038 * (1 - .75 * f), "light_f", FB, 8, 18, mirror="R")
    lathe(M, [(.0160, 0), (.0130, .007), (.0085, .015), (.0045, .026)], at(.396, H_), d, "bronze_f", FB, 16, **K)
    # sight fin and stock blade
    horn(M, [(0, tuple(at(-.020, .142)), .0055, .012, .012), (.4, tuple(at(.055, .158)), .0052, .015, .015), (.8, tuple(at(.125, .162)), .0050, .012, .015), (1, tuple(at(.165, .148)), .0010, .003, .004)], "steel_f", FB, 12, 12, "R", front=tuple(o))
    lathe(M, [(.0052, 0), (.0052, .004), (.0036, .005)], at(.136, .166), d, "light_f", FB, 10, wear=False, **K)
    horn(M, [(0, tuple(at(-.060, .112)), .0085, .030, .030), (.5, tuple(at(-.145, .126)), .0065, .022, .024), (1, tuple(at(-.225, .160)), .0008, .002, .002)], "steel_f", FB, 12, 13, "R", front=tuple(o))
    # feed hoses: back of the shoulder -> elbow -> receiver
    for k, w_ in enumerate((-.014, .014)):
        P = [A.P(.045, 150 + 14 * k) + A.N(.045, 150) * .010, A.P(.150, 148 + 12 * k) + A.N(.150, 150) * .026, A.P(U - .040, 140 + 10 * k) + A.N(U - .04, 140) * .052, at(-.062, .116 - .012 * k, w_ * 1.6), at(-.034, .104, w_ * 1.7)]
        f = lambda q: {UB: 1 - float(smooth(.48, .82, q)), FB: float(smooth(.48, .82, q))} if .48 < q < .82 else {UB: 1.0} if q <= .48 else {FB: 1.0}
        cable(M, P, .0092, "hose_f", UB, 10, .0078, mirror="R", weights=f, light=1.0 if k == 0 else 0)
    M.density = 1.0


def art_tine(d):
    e = np.abs(((d.x + d.w / 2) + d.w / 4) % (d.w / 2) - d.w / 4)
    d.rim = np.full_like(d.x, .012)
    k = np.abs(((d.y / .034) % 1) - .5) * .034
    d.paint("trim", e - .0016, .8, .0020)
    d.groove(k, .0009, .0008)
    d.scrapes(4)


def claws(M, mats):
    """Long hands: sinew under, scales on every joint, steel talons."""
    q = HK
    M.density = 1.55
    palm = gloves(M, mats, .0067)
    w = [(0, 8), (.35, 36), (.80, 46), (1, 32)]
    plate(M, palm, (.000, .088 * q), (44, 136), .0024, .0060, "shell_f", HB, bev=.0022, step=.0130, lip=.005, mirror=True, eb=(.5,), U0=[(a, 90 - x) for a, x in w], U1=[(a, 90 + x) for a, x in w], T0=[(0, .010), (.5, -.012), (1, .010)], h=ridge(.0045, .7),
          art=art_shell(.0040, .0019, lit=[[(0, -.42), (0, .30)]], grooves=[[(-.45, -.6), (-.40, .8)], [(.45, -.6), (.40, .8)]]))
    for nm, J in fingers():
        th = nm == "thumb"
        r = q * (.0126 if th else (.0098 if nm == "f_pinky" else .0109))
        if not th:
            kn = Ball(J[0] - PALM_N * .001, (.0148 * q, .0135 * q, .0126 * q), out=tuple(-PALM_N), up=tuple(-HAND), side=tuple(-Y_))
            plate(M, kn, (-52, 46), (-54, 54), .0004, .0036, "deep_f", "DEF-%s.01.L" % nm, bev=.0016, step=.0095, lip=.002, mirror=True, U0=[(0, -4), (.5, -54), (1, -30)], U1=[(0, 4), (.5, 54), (1, 30)], h=ridge(.0032), art=art_shell(0, .0014))
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            want = -PALM_N if not th else vec(.35, -.55, .5)
            up = unit(want - d * np.dot(want, d))
            bn = "DEF-%s.0%d.L" % (nm, k + 1)
            if k < 2:
                f0, f1 = (.32, .98) if k == 0 and not th else (.08, 1.0)
                fl = Limb([(f, tuple(a + (b - a) * (f0 + (f1 - f0) * f)), r * z, r * z, r * z, 2.1) for f, z in ((0, 1.0), (.6, .97), (1, .94))], front=tuple(up))
                plate(M, fl, (0, 1), (-66, 66), .0004, .0034, "deep_f" if k else "shell_f", bn, bev=.0015, step=.0110, lip=.002, mirror=True, U0=[(0, -44), (.30, -66), (1, -12)], U1=[(0, 44), (.30, 66), (1, 12)], h=ridge(.0024, .8), art=art_shell(0, .0014))
            else:                                                       # talon: grows over the last joint, curving in
                L = np.linalg.norm(b - a) * 1.55
                horn(M, [(0, tuple(a + d * L * .06 + up * r * .30), r * .72, r * .80, r * .70), (.35, tuple(a + d * L * .40 + up * r * .30), r * .66, r * .72, r * .62), (.75, tuple(a + d * L * .80 + up * r * .06), r * .34, r * .38, r * .34), (1, tuple(a + d * L * 1.06 - up * r * .55), r * .05, r * .07, r * .07)],
                     "steel_f", bn, 10, 8, True, front=tuple(up), sharp=1.7)
    M.density = 1.0


# ------------------------------------------------------------------ pelvis ---
def pelvis(M, S):
    T, Hp = S["torso"], S["hip"]
    for k in range(2):                                                  # segmented girdle
        z = 1.052 - .030 * k
        for u in range(0, 360, 24):
            if abs((u + 180) % 360 - 180) < 13 or abs(u - 180) < 13:
                continue
            plate(M, T, (z - .012, z + .012), (u - 10.6, u + 10.6), .0045 + .0015 * k, .0062, ("shell", "deep")[(u // 24 + k) % 2], PE, bev=.0022, step=.030, lip=.004, art=art_shell(.0036, .0018))
    # keel plate in front, three scutes hanging below it
    w = [(0, 3), (.45, 19), (.8, 26), (1, 21)]
    plate(M, T, (.940, 1.074), (-26, 26), .0110, .0085, "shell", PE, bev=.0030, step=.0165, lip=.008, eb=(.5,), U0=flipu(w), U1=w, h=ridge(.0095, .55), art=art_shell(.0054, .0025, songs=[dict(pts=[(-.72, .62), (-.35, .0), (-.08, -.62)], lines=2, gap=.0050, notes=2, lit=0), dict(pts=[(.72, .62), (.35, .0), (.08, -.62)], lines=2, gap=.0050, notes=2, lit=0)], lit=[[(0, .62), (0, -.10)]]))
    for sg, y0 in ((-1, -.092), (1, .118)):
        for k in range(3):
            z, wd = .950 - .046 * k, .034 - .0065 * k
            fr = (vec(0, y0 + sg * (.004 - .003 * k) - (.018 if sg > 0 else 0) * k * .5, z), vec(-sg, 0, 0), vec(0, 0, 1), vec(0, sg, 0))
            plate(M, Flat(fr, 5.0), (-.044, .022), (-wd, wd), 0, .0070, ("deep", "shell", "deep")[k], PE, bev=.0024, step=.0165, lip=.005, back=True, eb=(.5,), U0=[(0, -.002), (.45, -wd * .86), (1, -wd)], U1=[(0, .002), (.45, wd * .86), (1, wd)], h=ridge(.0055, .7), art=art_shell(.0042, .0021))
    # hip shells swing with the thigh
    plate(M, Hp, (.790, 1.000), (28, 142), .0010, .0070, "deep", TH, bev=.0026, step=.0215, lip=.008, mirror=True, back=True, T0=[(0, .930), (.35, .840), (.55, .775), (.8, .850), (1, .935)], T1=[(0, .985), (.5, 1.002), (1, .985)], art=art_shell(.0056, .0025))
    w0, w1 = [(0, 78), (.35, 52), (1, 42)], [(0, 92), (.35, 118), (1, 128)]
    plate(M, Hp, (.845, 1.012), (42, 128), .0090, .0082, "shell", TH, bev=.0030, step=.0175, lip=.008, mirror=True, sided=True, back=True, U0=w0, U1=w1, T1=[(0, 1.000), (.5, 1.018), (1, 1.000)], T0=.835, h=lambda a, b: .008 * max(0.0, 1 - abs(2 * b - 1) / .5) + .006 * a,
          art=lambda d: art_shell(.0060, .0026, songs=[dict(pts=[(-.80 * d.side, .62), (-.10 * d.side, .32), (.12 * d.side, -.70)], lines=4, gap=.0056, notes=5, lit=1)], cracks=[((.3, .2), -110, .050, .0014, 3)] if d.side > 0 else ())(d))
    seam(M, Hp, [(.925, 44), (.870, 62), (.822, 85), (.870, 108), (.925, 126)], .0082, .0015, "light", TH, True, 19)


# -------------------------------------------------------------------- legs ---
def legs(M, S):
    L, G = S["leg"], S["greave"]
    # thigh: long front shell, outer lames; the inside is bare muscle
    w0, w1 = [(0, -6), (.30, -30), (.75, -40), (1, -26)], [(0, 8), (.30, 38), (.75, 58), (1, 46)]
    plate(M, L, (.600, .850), (-40, 58), .0030, .0082, "shell", TH, bev=.0032, step=.0205, lip=.010, mirror=True, sided=True, U0=w0, U1=w1, T1=[(0, .828), (.5, .862), (1, .846)], T0=[(0, .612), (.5, .598), (1, .612)], h=lambda a, b: .009 * max(0.0, 1 - abs(2 * b - .92) / .5),
          art=lambda d: art_shell(.0068, .0027, songs=[dict(pts=[(.70 * d.side, .72), (.42 * d.side, .10), (.10 * d.side, -.72)], lines=4, gap=.0060, notes=6, lit=1, fan=.7)], cracks=[((-.25, .30), -100, .080, .0017, 5)] if d.side > 0 else [((-.30, -.10), 70, .050, .0014, 3)])(d))
    for k in range(3):
        z = .775 - .058 * k
        plate(M, L, (z - .05, z + .03), (52 - 3 * k, 128 - 4 * k), .0060 - .0014 * k, .0070, ("deep", "shell", "deep")[k], TH, bev=.0024, step=.0190, lip=.007, mirror=True, T0=[(0, z - .006), (.55, z - .050), (1, z - .012)], T1=[(0, z + .030), (.5, z + .022), (1, z + .038)], h=lambda a, b: .004 * math.sin(math.pi * a), art=art_shell(.0044, .0022))
    # knee: hooked cop with a blade standing off it
    K = Ball(vec(.115, .003, .505), (.064, .072, .058), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.05)
    w = [(0, 2), (.26, 42), (.50, 58), (.74, 42), (1, 2)]
    plate(M, K, (-72, 80), (-58, 58), .0010, .0082, "deep", SHN, bev=.0028, step=.0175, lip=.008, mirror=True, back=True, U0=flipu(w), U1=w, h=lambda a, b: .009 * max(0.0, 1 - abs(2 * b - 1) / .45) * math.sin(math.pi * a), art=art_shell(.0058, .0026))
    w = [(0, 1), (.36, 28), (.60, 30), (1, 1)]
    plate(M, K, (-50, 74), (-30, 30), .0130, .0068, "shell", SHN, bev=.0024, step=.0140, lip=.005, mirror=True, eb=(.5,), U0=flipu(w), U1=w, h=lambda a, b: .013 * (1 - abs(2 * b - 1)), art=art_shell(.0042, .0021, cracks=[((-.3, .0), 60, .030, .0011, 2)]))
    horn(M, [(0, (.115, -.070, .520), .0060, .018, .018), (.5, (.116, -.098, .552), .0050, .013, .013), (1, (.118, -.104, .604), .0008, .002, .002)], "steel", SHN, 12, 9, True, front=(0, -1, .5))
    # greave: keeled shin blade, side fins, split calf shells round the bare tendon
    w = [(0, 14), (.22, 52), (.60, 66), (.88, 52), (1, 10)]
    plate(M, G, (.150, .474), (-66, 66), .0010, .0088, "shell", SHN, bev=.0032, step=.0215, lip=.010, mirror=True, sided=True, eb=(.46, .5, .54), U0=flipu(w), U1=w, h=lambda a, b: .015 * max(0.0, 1 - abs(2 * b - 1)) ** 1.3 * (.5 + .5 * a),
          art=lambda d: art_shell(.0070, .0028, songs=[dict(pts=[(.55 * d.side, .55), (.46 * d.side, .0), (.22 * d.side, -.78)], lines=3, gap=.0058, notes=5, lit=1), dict(pts=[(-.55 * d.side, .55), (-.46 * d.side, .0), (-.22 * d.side, -.78)], lines=3, gap=.0058, notes=5, lit=0)], cracks=[((-.35, .15), -75, .070, .0016, 4)] if d.side < 0 else [((.30, -.25), 100, .045, .0013, 3)])(d))
    plate(M, G, (.225, .465), (58, 118), .0085, .0070, "deep", SHN, bev=.0026, step=.0190, lip=.006, mirror=True, T0=[(0, .330), (.5, .225), (1, .285)], T1=[(0, .392), (.6, .438), (1, .492)], art=art_shell(.0048, .0023, slots=[(.05, -.05, .020, .034, 5, 26)]))
    for u0, u1 in ((108, 168), (192, 252)):
        plate(M, G, (.225, .445), (u0, u1), -.0006, .0072, "deep", SHN, bev=.0026, step=.0225, lip=.008, mirror=True, T0=[(0, .262), (.5, .222), (1, .276)] if u0 < 180 else [(0, .276), (.5, .222), (1, .262)], T1=[(0, .418), (.5, .448), (1, .410)], h=lambda a, b: .004 * math.sin(math.pi * a) * math.sin(math.pi * b), art=art_shell(.0054, .0024, grooves=[[(0, -.8), (0, .8)]]))
    horn(M, [(0, (.150, .050, .250), .0045, .014, .014), (.4, (.158, .074, .335), .0056, .024, .022), (1, (.163, .108, .452), .0008, .002, .002)], "steel", SHN, 12, 11, True, front=(0, 1, -.4))
    seam(M, G, [(.462, 40), (.400, 58), (.300, 62), (.215, 48)], .0060, .0015, "light", SHN, True, 19)
    seam(M, G, [(.462, -40), (.400, -58), (.300, -62), (.215, -48)], .0060, .0015, "light", SHN, True, 19)


# -------------------------------------------------------------------- feet ---
def feet(M, S, mats):
    """Two broad toes, a braced heel and a flat tread: a foot that carries weight."""
    Ft, A, T = S["foot"], S["ank"], (S["toe0"], S["toe1"])
    B = Mesh()
    grid_tube(B, loft(Ft, -.088, .156, 26, 26), "boot", "x")
    grid_tube(B, loft(A, .055, .142, 9, 26), "boot", "x")
    for t in T:
        grid_tube(B, loft(t, .100, .218, 14, 18), "boot", "x")
    ob = fuse(B, mats, .0112, 2)
    absorb(M, ob, "boot", bone_weights([(SHN, vec(.120, .008, .36), vec(.126, .014, .140)), (FT, vec(.126, .014, .105), vec(.130, -.092, .034)), (TO, vec(.130, -.108, .034), vec(.130, -.21, .034))], 7, .004), True)
    # tread: heel and ball in one, a separate pad under each toe
    zed = lambda pts, z0, z1, bone, x0, n: _tread(M, pts, z0, z1, bone, x0, n)
    zed([(-.090, .016), (-.078, .033), (-.040, .040), (.010, .037), (.060, .044), (.098, .052), (.126, .050)], .000, .037, FT, .129, 20)
    for k, dx in enumerate(TOE_X):
        zed([(.122, .0190), (.136, .0235), (.165, .0240), (.192, .0210), (.212, .0140), (.222, .0060)], .000, .026, TO, .130 + dx, 9)
        # toes: a knuckle scale, a long cap, and a blunt steel hoof
        t = T[k]
        plate(M, t, (.098, .146), (-104, 104), .0006, .0060, "deep", TO, bev=.0022, step=.0140, lip=.005, mirror=True, eb=(.5,), T0=[(0, .100), (.5, .112), (1, .100)], T1=[(0, .138), (.5, .152), (1, .138)], h=ridge(.0035, .8), art=art_shell(.0036, .0019))
        plate(M, t, (.134, .196), (-108, 108), .0014, .0072, "shell", TO, bev=.0024, step=.0130, lip=.005, mirror=True, eb=(.5,), T0=[(0, .140), (.5, .128), (1, .140)], T1=[(0, .186), (.5, .200), (1, .186)], h=ridge(.0095, .7), art=art_shell(.0040, .0021, grooves=[[(-.36, -.75), (-.26, .45)], [(.36, -.75), (.26, .45)]]))
        x, q = .130 + dx, (-1, 1)[k]
        horn(M, [(0, (x + q * .001, -.182, .029), .0190, .0190, .0200), (.35, (x + q * .001, -.210, .0265), .0180, .0160, .0190), (.72, (x, -.240, .0185), .0110, .0090, .0125), (1, (x - q * .002, -.266, .0060), .0012, .0015, .0030)], "steel", TO, 14, 11, True, front=(0, -.25, 1), sharp=1.55)
    # arch: three lames over the instep, one broad guard across the root of the toes
    plate(M, Ft, (.070, .128), (-100, 100), .0012, .0074, "shell", FT, bev=.0028, step=.0165, lip=.007, mirror=True, eb=(.5,), T0=[(0, .066), (.5, .082), (1, .066)], T1=[(0, .108), (.28, .124), (.5, .112), (.72, .124), (1, .108)], h=ridge(.0045, .7), art=art_shell(.0048, .0023, songs=[dict(pts=[(-.8, -.2), (-.3, .2), (-.05, -.4)], lines=2, gap=.0048, notes=2, lit=0), dict(pts=[(.8, -.2), (.3, .2), (.05, -.4)], lines=2, gap=.0048, notes=2, lit=0)]))
    for k in range(3):
        a, w = -.012 + k * .031, 62 + 7 * k
        plate(M, Ft, (a, a + .044), (-w, w), .0062 - .0014 * k, .0066, ("deep", "shell", "deep")[k], FT, bev=.0022, step=.0175, lip=.006, mirror=True, eb=(.5,), T0=[(0, a - .008), (.5, a + .006), (1, a - .008)], T1=[(0, a + .026), (.5, a + .056), (1, a + .026)], h=ridge(.0070, .7), art=art_shell(.0042, .0021))
    # heel cup and a spur braced on the ground
    plate(M, Ft, (-.084, -.012), (-122, 122), .0010, .0078, "deep", FT, bev=.0028, step=.0180, lip=.006, mirror=True, T0=-.080, T1=[(0, .012), (.5, -.034), (1, .012)], art=art_shell(.0050, .0024, slots=[(-.42, .1, .014, .022, 3, 0), (.42, .1, .014, .022, 3, 0)]))
    horn(M, [(0, (.127, .066, .078), .0110, .017, .015), (.40, (.127, .102, .066), .0095, .014, .013), (.75, (.127, .128, .036), .0070, .010, .010), (1, (.127, .138, .004), .0020, .003, .003)], "steel", FT, 12, 11, True, front=(0, .5, .8), sharp=1.7)
    # ankle: drum joints alight, shin guard, tendons left bare behind
    for u in (90, 270):
        p, x, y, n = on(A, .102, u, .0010)
        lathe(M, [(.0190, -.004), (.0190, .005), (.0165, .0080), (.0115, .0080), (.0098, .0060), (.0070, .0060), (.0060, .0095), (.002, .0105)], p, n, "steel", FT, 14, True)
        lathe(M, [(.0114, .0064), (.0114, .0070), (.0098, .0070)], p, n, "light", FT, 14, True, wear=False, caps=(False, False))
    for u0, u1 in ((62, 178), (182, 298)):
        plate(M, A, (.112, .150), (u0, u1), .0016, .0066, "deep", SHN, bev=.0024, step=.0200, lip=.005, mirror=True, T0=[(0, .120), (.5, .112), (1, .118)], T1=[(0, .150), (.5, .144), (1, .158)] if u0 < 100 else [(0, .158), (.5, .144), (1, .150)], art=art_shell(.0044, .0021))
    w = [(0, 4), (.45, 42), (1, 52)]
    plate(M, A, (.104, .205), (-52, 52), .0040, .0074, "deep", SHN, bev=.0026, step=.0165, lip=.006, mirror=True, eb=(.5,), U0=flipu(w), U1=w, T1=[(0, .190), (.5, .212), (1, .190)], h=ridge(.0075, .9), art=art_shell(.0046, .0023))


def _tread(M, prof, z0, z1, bone, x0, n):
    """Metal sole with a flat, cut underside. prof: (toward the toe, half width)."""
    ts = [p[0] for p in prof]
    rings = []
    for i in range(n):
        t = ts[0] + (ts[-1] - ts[0]) * (.5 - .5 * math.cos(math.pi * i / (n - 1)))
        w = float(hermite(ts, [p[1] for p in prof], t))
        up = .008 * float(smooth(.190, .224, t)) + (.0110 * bump(t, .018, .026) if n > 14 else 0)      # sprung toe, open arch
        lo, b, m = z0 + up, .0030, z1 - .0065
        g = [(-w + b, lo), (-w, lo + b), (-w, m), (-w + .0022, m + .0012), (-w + .0022, m + .0026), (-w, m + .0038), (-w + .0012, z1), (-w + .008, z1 + .001),
             (w - .008, z1 + .001), (w - .0012, z1), (w, m + .0038), (w - .0022, m + .0026), (w - .0022, m + .0012), (w, m), (w, lo + b), (w - b, lo)]
        rings.append([vec(x0 + a, -t, z) for a, z in g])
    grid_tube(M, rings, "deep", bone, (True, True), wear=[0.0] * n, mirror=True)


# ------------------------------------------------------------------- build ---
def build_marauder():
    new_scene("Marauder")
    CANVASES.reset()
    mats = cyber_materials()
    S = surfaces()
    inner = [(S["torso"], .890, 1.66, -.016, 40, False), (S["leg"], .950, .090, -.018, 22, True), (S["arm"], -.040, L_ARM + .012, -.014, 16, True), (S["lat"], 0, .14, -.010, 18, True)]
    sinew, sinew_hi = cable_body(muscles(S), inner, mats, voxel=.0138)
    X, Y, W = Mesh(), Mesh(), Mesh()
    head(W, S)
    torso_armour(X, S)
    pauldrons(X, S)
    arms(X, S)
    pelvis(Y, S)
    legs(Y, S)
    feet(Y, S, mats)
    wrists(W, S)
    gauntlet(W, S)
    rifle(W, S)
    claws(W, mats)
    up, lo, fi = X.build("Torso", mats), Y.build("Legs", mats), W.build("Fine", mats)
    log("armour modelled")
    sets = {"marauder_armour": [(up["hard"], None), (lo["hard"], None)], "marauder_focus": [(fi["fine"], None)], "marauder_sinew": [(sinew, sinew_hi), (lo["soft"], None), (fi["soft"], None)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    assert all(o in every for q in (up, lo, fi) for o in q.values()), "a part was left out of the texture sets"
    CANVASES.finish(every, mats.values())
    joints, extra = scale_up(every, soldier_joints(shoulder_L=((.020, -.010, 1.480), (.180, .010, 1.500)), toe_L=((.131, -.100, .034), (.131, -.215, .030))), [], SIZE)
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Marauder", joints, extra)
    skin_suit(sinew, rig)
    return dict(rig=rig, sets=sets, mats=mats, power={k: 2.8 for k in sets}, cull=("Cloak",), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_marauder(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
