# ============================================================================
#  SHAW - contract broker: good coat, better vest, everything has a price.
# ============================================================================
ID = "shaw"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.345, .185, .115), warm=(.38, .095, .062), cool=(.18, .095, .080), lip=(.33, .110, .090), age=.33, pores=1.0, hair=(.0180, .0120, .0095), brow=.95, brow_width=.80, brow_arch=.95, lips=.6, blush=.7, hairline=8.4, peak=.6)
IRIS = ((.040, .030, .012), (.25, .170, .060))
COAT = dict(base=((.150, .156, .166), (.215, .222, .234)), trim=((.080, .084, .092), (.120, .126, .136)), third=((.030, .030, .034), (.050, .050, .056)), band=((.42, .27, .09), (.54, .37, .14)), mark=(.55, .54, .50), thread=(.30, .31, .33), soil=.60, lift=1.35)
VEST = dict(base=((.026, .040, .046), (.046, .066, .074)), trim=((.050, .030, .020), (.080, .050, .034)), third=((.015, .015, .017), (.027, .027, .030)), band=((.46, .30, .09), (.58, .40, .14)), mark=(.5, .4, .2), thread=(.30, .22, .10), soil=.15, lift=1.6)
TROUSER = dict(base=((.036, .036, .041), (.060, .060, .067)), trim=((.020, .020, .023), (.034, .034, .038)), thread=(.12, .12, .13), soil=.70, lift=2.2)
BELT, HEM = 1.030, .330
EDGE = ((HEM, .135), (.80, .130), (1.03, .118), (1.20, .092), (1.34, .072), (1.45, .062), (1.60, .058))


def hair(L, s):
    hair_short(L, s, top=.095, side=.040, part=0, sweep=.25, volume=.013, mess=.10, fringe=-1.0, back=.060, seed=7, lift=.7, hug=.75)
    soft_front(L, s, .030)


def vest_art(d):
    z, Y = d.z, on_body
    p = .0125                                                            # quiet woven diamond
    a, b = np.abs(((d.x + z) / p) % 1 - .5) * p, np.abs(((d.x - z) / p) % 1 - .5) * p
    d.paint("trim", np.minimum(a, b) - .0006, .55)
    d.groove(np.maximum(np.abs(d.x) - .0004, z - 1.31), .0012, .0014, .8)
    d.stitch(np.abs(d.x - .0085) + 9 * (z > 1.31), z, pitch=.0046, r=.0004)
    for k in range(5):
        y = 1.060 + .056 * k
        d.bolt(.0, Y(y), .0056)
        d.paint("accent", np.hypot(d.x, z - y) - .0062, 1.0)
    for s in (-1, 1):
        q = np.maximum(np.abs(d.x - s * .078) - .036, np.abs(z - 1.145 - .10 * s * (d.x - s * .078)) - .0065)      # welt pockets
        d.raise_(q, .0016, .0010)
        d.stitch(np.abs(q + .0016), d.x + z, pitch=.0040, r=.0004)
        q = np.maximum(np.abs(d.x - s * .086) - .030, np.abs(z - 1.300 - .10 * s * (d.x - s * .086)) - .0060)
        d.raise_(q, .0014, .0009)
        seam(d, np.abs(d.x - s * (.112 + .03 * smooth(1.2, 1.4, z))), z)
        seam(d, np.abs(d.x - s * .265), z)


def leg_art(d):
    z = d.z
    for x in (.140, -.140):
        seam(d, np.abs(d.x - x), z)
    d.h += (.0011 * np.exp(-(d.x / .0022) ** 2)).astype(np.float32)      # pressed crease
    k = np.abs((d.x / .0190) % 1 - .5) * .0190                           # hair-thin stripe
    d.paint("trim", k - .0007, .8)
    d.stain(.02, row_of(d, .30), .07, .8)


def coat_art(d):
    z = d.z
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), z, twin=True)
    y = 1.395 - .10 * np.clip(np.abs(np.abs(d.x) - .53), 0, .3)          # storm flap across the back
    seam(d, np.abs(z - y) + 9 * (np.abs(d.x) < .30), d.x, twin=True)
    d.groove(np.maximum(np.abs(np.abs(d.x) - .53) - .0008, z - .84), .0012, .0016, .7)
    q = np.maximum(np.abs(np.abs(d.x) - .53) - .085, np.abs(z - 1.085) - .0190)      # half belt behind
    d.raise_(q, .0026, .0014)
    d.stitch(np.abs(q + .0040), d.x + z, pitch=.0050, r=.0005)
    for x in (-.60, -.46, .46, .60):
        d.bolt(x, row_of(d, 1.085), .0070)
        d.paint("accent", np.hypot(d.x - x, z - 1.085) - .0075, 1.0)
    for x, h, r in ((.42, .40, .13), (-.36, .38, .11), (.20, .37, .08), (-.55, .42, .10)):      # road dust
        d.stain(x, row_of(d, h), r, .4)


def coat_sleeve(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .200), t, twin=True)
    q = np.maximum(np.abs(t - .455) - .0105, np.abs(d.x) - .095)
    d.raise_(q, .0026, .0014)
    d.stitch(np.abs(q + .0036), d.x + t, pitch=.0048, r=.0005)


def build_shaw():
    D = Dresser("shaw", LOOK, IRIS, {"coat": (COAT, dict(weave=1.2)), "vest": (VEST, dict(weave=.6)), "trouser": (TROUSER, dict(weave=.7)), "shirt": (dict(base=((.52, .50, .46), (.62, .60, .555)), thread=(.5, .48, .44), soil=.12), dict(weave=.4)),
                                    "scarf": (dict(base=((.115, .020, .016), (.180, .038, .027)), trim=((.06, .012, .010), (.09, .02, .016)), thread=(.30, .12, .07), soil=.40, lift=1.4), dict(weave=1.9))},
                lambda z, t, c: np.abs(c[:, 0]) > .45, glow=(.06, .50, .72), handles=((.42, .20, .010), (.58, .30, .02)), hide=((.024, .015, .010), (.056, .034, .022), (.155, .095, .058), (.21, .14, .09), (.011, .008, .006)))
    X, K = D.X, D.K
    B = "DEF-spine.003"
    legs = D.wear("trouser", "Trousers", {"T": lambda d: None, "L": leg_art, "R": leg_art}, None, None, .205, top=1.035, ease=(.007, .009, .010), k=.55, crush=.65, blouse=0, belt=BELT, tuck=True)
    deep = NeckLine(D.P, side=.078, back=.070, front=.078, vee=.105, wide=20)
    vest = D.wear("vest", "Vest", {"T": vest_art}, deep, None, None, None, ease=(.0085, .010, .010), k=.35, crush=.55, belt=1.10, blouse=0, waist=1.014, bell=0)
    _, T0 = D.shape([legs, vest], .3, (.94, 1.46))
    D.garments.append((undershirt(X, D.P, D.mats, "shirt", deep, r_in=.066, reach=.06, off=.0036, rib=.010), None))
    hem_band(X, vest, "vest", w=.010, th=.0022)
    CUFF = L_ARM - .014
    wide = NeckLine(D.P, side=.090, back=.080, front=.092)
    gap = slit(EDGE, HEM - .1, 1.70, .028)
    lo = D.wear("coat", "Coat", {"T": coat_art, "AL": coat_sleeve, "AR": coat_sleeve}, wide, CUFF, HEM, ease=(.022, .014, .020), k=.75, crush=.85, belt=1.085, blouse=.001, taper=.004, slits=(gap,), voxel=.0172,
                coat=dict(flare=.085, least=.170, flutes=6, deepfold=.022, loose=True, front=.0))
    A, T = D.shape(lo, CUFF - .010, (HEM + .04, 1.455))
    x0 = lambda z: float(np.interp(z, [q[0] for q in EDGE], [q[1] for q in EDGE])) + .004
    for s in (1, -1):
        lapel(X, T, s, 1.075, 1.445, x0, 27, "coat")
    fold_collar(X, wide, lo, "coat", stand=.036, fall=.066, gap=42, spread=.30, point=.020, lie=.0100, th=.0042, clear=.030, open_=.022)
    hem_band(K, lo, "coat", w=.018, th=.0030)
    cuff_band(X, A, CUFF - .012, CUFF - .002, "coat", th=.0030, off=.0008, art=art_cloth(seams=(.0045,)))
    for sg in (1, -1):
        patch_pocket(K, T, .900, sg * 62, .135, .165, "coat", "x", .013, button="brass")
    body = tree_with([lo, vest, legs] + D.skins, X)
    scarf(D, X, deep, body, "scarf")
    # gun belt riding low over the vest
    belt(X, T0, BELT, .044, .0044, .0050)
    fr = on_belt(T0, BELT, -31, .011, -.040)
    holster(X, fr, "DEF-spine", side=-1)
    for u in (30, 41):
        q = T0.P(BELT, u) + T0.N(BELT, u) * .010
        lathe(X, [(.0040, -.017), (.0052, -.016), (.0052, .010), (.0034, .016), (.0010, .018)], q, vec(0, 0, 1), "brass", "DEF-spine", 12)
    tube(X, [T0.P(1.148, 22) + T0.N(1.148, 22) * .006, T0.P(1.118, 14) + T0.N(1.118, 14) * .006, T0.P(1.112, 8) + T0.N(1.112, 8) * .006, T0.P(1.116, 0) + T0.N(1.116, 0) * .008], .0016, "brass", "DEF-spine.002", 6, ribs=20, rib_depth=.5)      # watch chain
    contract_board(D, 1, ink=(.08, .62, .85))
    finger_rings(D, X, ((-1, "f_ring", "brass", None),))
    work_boots(D.B, D.S, D.mats, top=.225)
    return D.done(1.77, hair)


if __name__ == "__main__":
    finish(build_shaw(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
