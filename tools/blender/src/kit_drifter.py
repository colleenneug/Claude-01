# ============================================================================
#  PEOPLE KIT, CLOTHES  (id: kit_drifter)   waxed jacket, long scarf, cargo trousers
#  Clothes only: put any head of kit_faces and any style of kit_hair on top.
# ============================================================================
ID = "kit_drifter"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

JACKET = dict(base=((.066, .050, .030), (.118, .092, .056)), trim=((.036, .022, .013), (.066, .042, .025)), third=((.026, .027, .025), (.046, .047, .044)), band=((.330, .120, .022), (.460, .190, .045)), mark=(.55, .48, .36), thread=(.36, .27, .15), soil=.95, lift=1.5)
CARGO = dict(base=((.046, .052, .054), (.080, .090, .092)), trim=((.028, .030, .031), (.050, .054, .055)), third=((.070, .048, .030), (.115, .082, .054)), thread=(.26, .23, .17), soil=.95, lift=1.7)
SCARF = dict(base=((.130, .034, .010), (.225, .070, .023)), trim=((.120, .036, .012), (.200, .066, .022)), band=((.50, .44, .32), (.62, .55, .42)), thread=(.45, .33, .16), soil=.65, lift=1.6)
BELT, WAIST = 1.030, .952


def trunk_art(d):
    z, x, Y = d.z, d.x, on_body
    yoke = 1.385 + .030 * np.abs(x) / .2
    q = np.maximum(np.maximum(yoke - z, z - 1.53), .112 - np.abs(np.abs(x) - .265))      # leather yoke over the shoulders, ending at the sleeves
    d.paint("trim", q, 1.0)
    d.raise_(q, .0016, .0012)
    for k in (.0045, .0085):
        d.stitch(np.abs(q + k), x + z, pitch=.0052, r=.0006)
    q = np.maximum(np.abs(x - .012) - .030, .955 - z)                    # storm flap with snaps
    d.raise_(q, .0026, .0016)
    for k in (.0045, .0085):
        d.stitch(np.abs(q + k), z, pitch=.0052, r=.0006)
    for h in (1.005, 1.105, 1.180, 1.255, 1.330, 1.400):
        d.bolt(.012, Y(h), .0052)
    for s in (-1, 1):
        seam(d, np.abs(np.abs(x) - .262) + 9 * (z > 1.40), z, twin=True)
        pocket(d, s * .122, Y(1.262), .098, .112, pleat=True)
    d.paint("accent", np.maximum(np.abs(np.abs(x) - .122) - .044, np.abs(z - Y(1.312)) - .0035), .9)
    for px, h, r, k in ((.16, 1.12, .07, 1.0), (-.10, 1.16, .05, .8), (-.20, 1.34, .05, .8), (.05, 1.30, .04, .6), (.52, 1.20, .09, .8), (-.48, 1.30, .08, .8)):
        d.stain(px, Y(h), r, k)


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .200), t, twin=True)
    for s in (-1, 1):
        q = np.maximum(np.abs(t - L_UP - .008) - .070, np.abs(d.x - s * .175) - .044)      # leather elbows
        d.raise_(q, .0018, .0012)
        d.paint("trim", q, 1.0)
        for k in (.0040, .0085):
            d.stitch(np.abs(q + k), d.x + t, pitch=.0052, r=.0006)
    if d.flip > 0:
        for k in range(2):
            d.paint("accent", np.maximum(np.abs(t - .150 - .017 * k) - .0050, np.abs(d.x) - 9), .95)
        emblem(d, .040, .105, .0170, "decal", .85)
    d.stain(.02, .30, .05, .9)
    d.stain(-.05, .40, .05, .9)


def leg_art(d):
    z = d.z
    y = lambda h: row_of(d, h)
    seam(d, np.abs(d.x - .140), z, twin=True)
    seam(d, np.abs(d.x + .140), z)
    q = np.maximum(np.abs(d.x) - .080, np.abs(z - .490) - .130)
    d.raise_(q, .0022, .0014)
    d.paint("trim", q, 1.0)
    for k in (.0045, .0090):
        d.stitch(np.abs(q + k), d.x + z, pitch=.0054, r=.0006)
    for h in (.425, .490, .555):
        d.stitch(np.maximum(np.abs(z - h), q), d.x, pitch=.0054, r=.0005)
    pocket(d, .145, y(.700), .125, .165, pleat=True)
    if d.flip < 0:                                                       # a patch where the knee gave way
        q = np.maximum(np.abs(d.x + .012 + .1 * (z - .53)) - .034, np.abs(z - .520 - .08 * d.x) - .040)
        d.raise_(q, .0014, .0010)
        d.paint("rubber", q, 1.0)
        d.stitch(np.abs(q + .0040), d.x + z, pitch=.0075, r=.0009)
    for px, h, r in ((.03, .33, .08), (-.06, .44, .06), (.09, .60, .06), (-.10, .80, .06), (.05, .28, .08)):
        d.stain(px, y(h), r, 1.0)


def build_kit_drifter():
    D = Dresser("kit_drifter", KIT_LOOK, KIT_IRIS, {"jacket": (JACKET, dict(weave=1.1)), "cargo": (CARGO, dict(weave=1.2)), "scarf": (SCARF, dict(weave=2.4)), "web": (dict(base=((.050, .047, .036), (.084, .079, .062)), thread=(.24, .22, .16), soil=.5), dict(weave=1.9)),
                                                     "rib": (dict(base=((.030, .026, .022), (.056, .049, .042)), soil=.6), dict(weave=1.8)), "tee": (dict(base=((.120, .112, .098), (.180, .168, .148)), soil=.5), dict(weave=.6))},
                lambda z, t, c: np.abs(c[:, 0]) > .45, armour=True, handles=((.330, .120, .022), (.460, .190, .045)), cords=((.150, .110, .062), (.260, .200, .120)))
    X, K = D.X, D.K
    legs = D.wear("cargo", "Trousers", {"T": lambda d: None, "L": leg_art, "R": leg_art}, None, None, .205, top=1.02, ease=(.008, .012, .020), k=1.25, crush=1.35, blouse=0, tuck=True)
    hole = NeckLine(D.P, vee=.012, wide=30)
    CUFF = L_ARM - .010
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole, rib=.034), None))
    lo = D.wear("jacket", "Jacket", {"T": trunk_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, None, None, ease=(.021, .018, .018), k=1.05, crush=1.2, belt=BELT, blouse=.010, waist=WAIST, taper=.001)
    A, T, L = D.shape([lo, legs], CUFF - .012, (.90, 1.46), (.10, .86))
    hem_band(X, lo, "rib", w=.024, th=.0034, which=lambda c: c[2] < 1.0 and abs(c[0]) < .30)
    cuff_band(X, A, CUFF - .034, CUFF - .002, "rib", th=.0036, off=.0010, art=art_cloth(seams=(.0045,)))
    fold_collar(X, hole, lo, "jacket", stand=.036, fall=.044, gap=16)
    # belt with what a traveller needs
    belt(X, T, BELT, .046, .0040, .0052, mat="leather")
    for u, w, h_, dp, kd in ((28, .062, .080, .032, "soft"), (-30, .066, .084, .034, "soft"), (-128, .070, .088, .036, "soft"), (146, .064, .080, .032, "hard")):
        pouch(X, on_belt(T, BELT, u, .011 + dp / 2, -.046), w, h_, dp, PE_, kd)
    flask(X, on_belt(T, BELT, -88, .012, -.070), PE_, r=.036, h=.140)
    lamp = on_belt(T, BELT, 62, .022, -.020)
    hand_lamp(X, lamp[0] + lamp[2] * .030, -lamp[2], PE_)
    # shoulder bag, strap across the chest
    body = tree_with([lo, legs], X)
    fr = on_belt(T, .905, 98, .046, 0)
    sling(D, X, body, (-.122, .0, 1.500), (.230, .0, .905), .040, off=.0045)
    pouch(K, fr, .220, .180, .070, "DEF-spine")
    o, x, y, n = fr
    for dx, k, m in ((-.070, "tag", "steel"), (.072, "key", "brass")):
        trinket(K, o + x * dx - y * .016 + n * .044, n, k, "DEF-spine", 1.1, .1, m)
    # one light plate on the right shoulder, held by two straps
    P_ = shoulder_ball(D, [lo], s=-1)
    plate(X, P_, (-4, 80), (-46, 46), .0020, .0090, "enamel", "DEF-upper_arm.L", bev=.0038, step=.020, lip=.008, mirror="R", back=True, U0=[(0, -26), (.20, -42), (.7, -44), (1, -24)], U1=[(0, 26), (.20, 42), (.7, 44), (1, 24)], h=lambda a, b: .006 * bump(b, .5, .14) * math.sin(math.pi * a),
          art=lambda d: (art_jog(.0095, .0045, .0032, cuts=[[(-1, -.10), (-.4, -.10), (-.22, .14), (.22, .14), (.4, -.10), (1, -.10)]])(d), d.stripes(np.maximum(d.box(0, -.58 * d.t / 2, .30 * d.w, .0065), .010 - d.rim), .0080, "accent")))
    for t in (.110, .150):
        limb_strap(X, A, t, 90, "DEF-upper_arm.L", w=.020, mat="leather", mirror="R")
    # left forearm bound in cloth, with a small navigation screen
    out = 90
    for k in range(6):
        surf_strap(X, A, [(L_UP + .066 + .023 * k + .014 * i / 16, 360 * i / 16) for i in range(17)], .0014, .025, .0028, "web", "DEF-forearm.L", n=26, art=art_web)
    fr = on(A, L_UP + .118, out, .0085)
    plate(X, Flat(fr), (-.042, .042), (-.025, .025), 0, .0095, "dark", "DEF-forearm.L", bev=.0030, step=.02, lip=.004, art=lambda d: [d.sink(d.box(0, 0, d.w * .80, d.t * .84, 0, .002), .0010, .0006)] + [d.paint("glow", d.box(-.004 + .004 * (k % 2), d.t * (.32 - .16 * k), d.w * (.5 - .12 * (k % 3)), .0016), .8) for k in range(5)])
    # bound shins, gloves, boots
    for z in (.250, .300):
        surf_strap(X, L, [(z, 360 * i / 16) for i in range(17)], .0030, .022, .0034, "leather", "DEF-shin.L", n=30, mirror=True, art=art_leather)
    gloves_on(D, "glove", thick=.0026, swell=.0010)
    # long scarf over it all
    D.garments.append(D.garments.pop(next(i for i, g in enumerate(D.garments) if g[0] is lo)))
    scarf(D, X, hole, tree_with([lo] + D.skins, X), "scarf", w=.034, th=.0180, tails=((.038, .330, 3), (-.026, .230, 8)), fringe="scarf", seed=5, up=.040, stripes=((26, 28, "web"), (30, 31, "web")))
    work_boots(D.B, D.S, D.mats, top=.216)
    return only_clothes(D)


if __name__ == "__main__":
    finish(build_kit_drifter(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
