# ============================================================================
#  PEOPLE KIT, CLOTHES  (id: kit_scrapper)   quilted vest, plates cut from wrecks, tools
#  Clothes only: put any head of kit_faces and any style of kit_hair on top.
# ============================================================================
ID = "kit_scrapper"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

SHIRT = dict(base=((.150, .128, .098), (.225, .196, .152)), trim=((.085, .070, .052), (.135, .112, .084)), third=((.052, .040, .028), (.090, .070, .050)), mark=(.08, .07, .06), thread=(.40, .34, .24), soil=1.0, lift=1.4)
VEST = dict(base=((.028, .046, .052), (.052, .080, .088)), trim=((.050, .030, .017), (.090, .056, .032)), third=((.020, .026, .030), (.036, .046, .052)), band=((.420, .240, .040), (.560, .340, .075)), mark=(.55, .50, .40), thread=(.42, .30, .15), soil=.95, lift=1.6)
WORK = dict(base=((.070, .056, .038), (.116, .094, .066)), trim=((.040, .026, .016), (.072, .048, .030)), third=((.026, .034, .040), (.048, .060, .068)), thread=(.34, .27, .17), soil=1.0, lift=1.6)
RAG = dict(base=((.095, .016, .012), (.165, .036, .026)), trim=((.055, .010, .008), (.095, .022, .016)), thread=(.40, .30, .18), soil=.9, lift=1.5)
BELT = 1.040


def shirt_art(d):
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), d.z)
    for x, z, r, k in ((.10, 1.10, .07, 1.0), (-.14, 1.20, .05, .8), (.45, 1.25, .08, .9)):
        d.stain(x, on_body(z), r, k)


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .200), t)
    q = np.maximum(np.abs(t - L_UP - .010) - .058, np.abs(np.abs(d.x) - .175) - .040)
    d.raise_(q, .0016, .0011)
    d.paint("trim", q, 1.0)
    for k in (.0040,):
        d.stitch(np.abs(q + k), d.x + t, pitch=.0060, r=.0007)
    for x, z, r in ((.03, .16, .05), (-.05, .34, .05), (.06, .44, .04)):
        d.stain(x, z, r, .9)


def vest_art(d):
    z, x, Y = d.z, d.x, on_body
    quilt(d, .034, .0050, None, np.maximum(.030 - np.abs(x), 1.075 - z))
    q = np.maximum(np.abs(x) - .026, .9 - z)
    d.paint("trim", q, 1.0)
    d.raise_(q, .0020, .0014)
    zip_(d, 0, z)
    for k in (.0045,):
        d.stitch(np.abs(q + k), z, pitch=.0052, r=.0006)
    for s in (-1, 1):
        seam(d, np.abs(np.abs(x) - .262) + 9 * (z > 1.40), z, twin=True)
    q = np.maximum(np.abs(x + .128) - .054, np.abs(z - Y(1.150)) - .034)                  # sewn-on patch
    d.raise_(q, .0016, .0011)
    d.paint("accent", q, 1.0)
    d.stitch(np.abs(q + .0040), x + z, pitch=.0062, r=.0008)
    d.text("SALVAGE", -.128, Y(1.158), .0125)
    d.text("CREW 9", -.128, Y(1.136), .0125)
    for px, h, r in ((.14, 1.14, .07), (-.20, 1.30, .05), (.06, 1.38, .04)):
        d.stain(px, Y(h), r, .9)


def leg_art(d):
    z = d.z
    y = lambda h: row_of(d, h)
    seam(d, np.abs(d.x - .140), z, twin=True)
    seam(d, np.abs(d.x + .140), z, twin=True)
    q = np.maximum(np.abs(d.x) - .086, np.maximum(.330 - z, z - .800))   # leather-faced fronts
    d.raise_(q, .0020, .0014)
    d.paint("trim", q, 1.0)
    for k in (.0045, .0100):
        d.stitch(np.abs(q + k), d.x + z, pitch=.0056, r=.0007)
    pocket(d, .150, y(.690), .115, .150, pleat=False)
    if d.flip > 0:
        q = np.maximum(np.abs(d.x - .010) - .040, np.abs(z - .680 - .1 * d.x) - .046)
        d.raise_(q, .0014, .0010)
        d.paint("rubber", q, 1.0)
        d.stitch(np.abs(q + .0040), d.x + z, pitch=.0080, r=.0010)
    for px, h, r in ((.03, .33, .08), (-.06, .60, .07), (.09, .55, .06), (.02, .86, .05), (.05, .27, .08)):
        d.stain(px, y(h), r, 1.0)


def scrap(cuts=(), number=None, stripe=False):
    """Plate cut from something bigger: crooked seams, a weld and left-over markings."""
    def art(d):
        art_jog(.0085, .0042, .0036, cuts=cuts, weld=())(d)
        if number:
            d.text(number, .10 * d.w, .22 * d.t / 2, .0260, 0)
        if stripe:
            d.stripes(np.maximum(d.box(0, -.45 * d.t / 2, .42 * d.w, .0100), .012 - d.rim), .0120, "accent")
    return art


def build_kit_scrapper():
    D = Dresser("kit_scrapper", KIT_LOOK, KIT_IRIS, {"shirt": (SHIRT, dict(weave=.9)), "vest": (VEST, dict(weave=1.3)), "work": (WORK, dict(weave=1.3)), "rag": (RAG, dict(weave=2.2)), "web": (dict(base=((.050, .044, .034), (.086, .076, .060)), thread=(.24, .22, .16), soil=.6), dict(weave=1.9)),
                                                      "tee": (dict(base=((.052, .050, .046), (.084, .080, .074)), soil=.5), dict(weave=.6))},
                lambda z, t, c: np.abs(c[:, 0]) > .45, armour=True, handles=((.420, .200, .020), (.560, .300, .045)), accent=((.420, .220, .020), (.560, .320, .045)))
    X, K = D.X, D.K
    legs = D.wear("work", "Trousers", {"T": lambda d: None, "L": leg_art, "R": leg_art}, None, None, .205, top=1.055, ease=(.010, .012, .017), k=1.1, crush=1.25, blouse=0, belt=BELT, tuck=True)
    hole = NeckLine(D.P, vee=.012, wide=30)
    CUFF = L_ARM - .008
    lo = D.wear("shirt", "Shirt", {"T": shirt_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, None, None, ease=(.0060, .0145, .0100), k=1.0, crush=1.25, belt=BELT + .015, blouse=0, waist=1.012, taper=.001, tight=((1.02, .05), (1.10, .05), (1.18, .06)))
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole, rib=.034), None))
    A, T0, L = D.shape([lo, legs], CUFF - .012, (.90, 1.46), (.10, .86))
    wide = NeckLine(D.P, side=.090, back=.078, front=.094, vee=.016, wide=38)
    vest = D.wear("vest", "Vest", {"T": vest_art}, wide, None, None, ease=(.025, .02, .02), k=.30, crush=.45, belt=1.18, blouse=0, snugto=.156, waist=1.062, tight=((1.2, .3),))
    _, T = D.shape([lo, vest], .3, (.94, 1.46))
    hem_band(X, vest, "web", w=.016, th=.0032)
    band_collar(X, hole, lo, "shirt", height=.036)
    tr = tree_with([lo, vest] + D.skins)
    # harness that carries the plates
    shoulder_straps(D, X, tr, .094, 1.330, (-4, 184), w=.036, mat="leather", art=art_leather)
    surf_strap(X, T, [(1.236 + .006 * math.cos(rad(a)), a) for a in range(-180, 181, 15)], .0035, .038, .0042, "leather", CH_, 56, art=art_leather)
    p, x, y, n = on(T, 1.236, 0, .0085)
    lathe(X, [(.0180, -.0016), (.0212, 0), (.0212, .0040), (.0180, .0056), (.0150, .0040), (.0150, 0), (.0180, -.0016)], p, n, "steel", CH_, 24, caps=(False, False))
    plate(X, T, (1.262, 1.402), (150, 212), .0080, .0100, "gun", CH_, bev=.0036, step=.020, lip=.008, T0=[(0, 1.290), (.30, 1.262), (1, 1.300)], T1=[(0, 1.392), (.6, 1.402), (1, 1.360)], art=scrap([[(-1, .2), (-.1, .05), (1, .25)]], "K-7"))
    # three mismatched plates down the right arm, each lapping over the next
    P_ = shoulder_ball(D, [lo, vest], gap=.007, s=-1)
    plate(X, P_, (22, 94), (-60, 54), .0100, .0110, "enamel", "DEF-upper_arm.L", bev=.0042, step=.018, lip=.009, mirror="R", back=True, U0=[(0, -46), (.4, -60), (.9, -52), (1, -34)], U1=[(0, 40), (.3, 54), (.8, 50), (1, 26)], h=lambda a, b: .010 * bump(b, .45, .12) * math.sin(math.pi * a),
          art=scrap([[(-1, .30), (-.25, .10), (.35, .22), (1, -.05)]], "31", False))
    plate(X, P_, (-14, 34), (-52, 56), .0050, .0100, "brass", "DEF-upper_arm.L", bev=.0036, step=.020, lip=.008, mirror="R", back=True, U0=[(0, -44), (.5, -52), (1, -46)], U1=[(0, 36), (.4, 56), (1, 50)], art=scrap([[(.15, -1), (.05, .1), (.22, 1)]]))
    plate(X, P_, (-48, -4), (-46, 44), .0000, .0095, "gun", "DEF-upper_arm.L", bev=.0034, step=.020, lip=.008, mirror="R", back=True, U0=[(0, -24), (.4, -44), (1, -46)], U1=[(0, 30), (.5, 44), (1, 40)], art=scrap((), None, True))
    for t in (.140, .178):
        limb_strap(X, A, t, 90, "DEF-upper_arm.L", w=.022, mat="leather", mirror="R")
    # left forearm guard bent from sheet, right forearm wrapped
    out = 90
    plate(X, A, (L_UP + .062, L_ARM - .048), (out - 66, out + 60), .0040, .0085, "enamel", "DEF-forearm.L", bev=.0034, step=.018, lip=.008, U0=[(0, out - 48), (.2, out - 66), (.8, out - 54), (1, out - 40)], U1=[(0, out + 44), (.3, out + 60), (1, out + 42)], art=scrap([[(-1, -.2), (.1, .1), (1, 0)]], None, True))
    for t in (L_UP + .086, L_ARM - .072):
        limb_strap(X, A, t, out, "DEF-forearm.L", w=.020, mat="leather", mirror=False)
    for k in range(7):
        surf_strap(X, A, [(L_UP + .060 + .023 * k + .015 * i / 16, 360 * i / 16) for i in range(17)], .0014, .025, .0028, "web", "DEF-forearm.L", n=26, mirror="R", art=art_web)
    # tool belt
    belt(X, T0, BELT, .052, .0042, .0056, mat="leather")
    for u, w, h_, dp, kd in ((30, .070, .094, .036, "soft"), (-32, .062, .080, .032, "hard"), (148, .074, .090, .036, "soft"), (-140, .070, .084, .034, "soft")):
        pouch(X, on_belt(T0, BELT, u, .012 + dp / 2, -.050), w, h_, dp, PE_, kd)
    fr = on_belt(T0, BELT, 88, .013, -.052)
    plate(X, Flat((fr[0] - fr[3] * .006, *fr[1:]), 1.5), (-.066, .034), (-.040, .040), 0, .0170, "leather", PE_, bev=.0052, step=.018, lip=.004, art=art_leather)
    screwdriver(X, fr[0] + fr[2] * .074 - fr[1] * .020, -fr[2], PE_, .180)
    spanner(X, (fr[0] + fr[1] * .012 + fr[2] * .016 + fr[3] * .004, *fr[1:]), .200, PE_, w=.019)
    o, x, y, n = on_belt(T0, BELT, -86, .020, -.030)
    ring = [o + x * math.cos(q) * .021 + n * (.012 + math.sin(q) * .019) for q in np.linspace(0, 2 * math.pi, 15)]
    strap(X, ring, [unit(q - o - n * .012) for q in ring], .022, .0034, "leather", PE_, 18, art=art_leather)
    big_wrench(X, o + n * .012 + y * .060, -y, n, L=.33, bone=PE_)
    # knee plates and bound shins
    pad(X, L, .505, 0, .072, 60, "enamel", "DEF-shin.L", rise=.015, th=.0095)
    limb_strap(X, L, .555, 0, "DEF-shin.L", buckle_at=130)
    limb_strap(X, L, .455, 0, "DEF-shin.L")
    plate(X, L, (.262, .425), (-46, 46), .0040, .0085, "gun", "DEF-shin.L", bev=.0034, step=.020, lip=.008, mirror="R", U0=[(0, -34), (.4, -44), (1, -36)], U1=[(0, 30), (.5, 46), (1, 34)], h=lambda a, b: .007 * (1 - abs(2 * b - 1)) ** 1.3, art=scrap([[(-1, .3), (0, .1), (1, .35)]], "04"))
    limb_strap(X, L, .296, 0, "DEF-shin.L", w=.022, mat="leather", mirror="R")
    limb_strap(X, L, .392, 0, "DEF-shin.L", w=.022, mat="leather", mirror="R")
    for s in (.262, .300, .338, .376):
        surf_strap(X, L, [(s + .020 * i / 16, 360 * i / 16) for i in range(17)], .0030, .034, .0032, "web", "DEF-shin.L", n=30, art=art_web)
    gloves_on(D, "glove", thick=.0030, swell=.0014)
    # neck rag
    D.garments.append(D.garments.pop(next(i for i, g in enumerate(D.garments) if g[0] is lo)))
    scarf(D, X, hole, tree_with([lo, vest] + D.skins, X), "rag", w=.030, th=.0165, tails=((.014, .150, 4),), fringe="rag", seed=9, up=.036)
    work_boots(D.B, D.S, D.mats, top=.216, cap="gun")
    return only_clothes(D)


if __name__ == "__main__":
    finish(build_kit_scrapper(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
