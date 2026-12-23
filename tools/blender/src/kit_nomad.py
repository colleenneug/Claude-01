# ============================================================================
#  PEOPLE KIT, CLOTHES  (id: kit_nomad)   woven poncho over a long tunic, bound arms and legs
#  Clothes only: put any head of kit_faces and any style of kit_hair on top.
# ============================================================================
ID = "kit_nomad"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

TUNIC = dict(base=((.200, .172, .130), (.300, .262, .204)), trim=((.070, .052, .034), (.116, .088, .060)), third=((.120, .098, .072), (.180, .150, .112)), band=((.022, .060, .066), (.042, .104, .112)), mark=(.50, .44, .34), thread=(.12, .09, .06), soil=.8, lift=1.5)
PONCHO = dict(base=((.024, .050, .056), (.046, .088, .096)), trim=((.012, .024, .028), (.024, .044, .050)), third=((.180, .150, .105), (.270, .230, .168)), band=((.230, .070, .020), (.350, .120, .040)), mark=(.52, .44, .30), thread=(.42, .32, .18), soil=.75, lift=1.7)
SLACKS = dict(base=((.052, .044, .036), (.088, .076, .064)), trim=((.030, .024, .019), (.052, .043, .035)), thread=(.24, .20, .14), soil=.95, lift=1.6)
SCARF = dict(base=((.150, .040, .016), (.240, .078, .034)), trim=((.085, .022, .010), (.140, .044, .020)), band=((.230, .070, .020), (.350, .120, .040)), thread=(.20, .15, .09), soil=.6, lift=1.5)
BELT, HEM = 1.045, .700


def tunic_art(d):
    z, x = d.z, d.x
    q = np.maximum(np.abs(x) - .020, HEM - z)
    d.raise_(q, .0018, .0012)
    d.stitch(np.abs(q + .0040), z, pitch=.0052, r=.0005)
    for k, (h, w, m) in enumerate(((.030, .020, "accent"), (.062, .004, "trim"), (.074, .004, "trim"))):
        d.paint(m, np.abs(z - HEM - h) - w, 1.0)
        d.raise_(np.abs(z - HEM - h) - w, .0008, .0010)
    p = .036
    ph = np.abs((x / p) % 1.0 - .5)
    d.paint("decal", (np.abs(ph + np.abs(z - HEM - .030) / p - .30) - .06) * p, .85)
    for s in (-1, 1):
        seam(d, np.abs(np.abs(x) - .265) + 9 * (z > 1.42), z, twin=True)
    for px, h, r in ((.22, .76, .07), (-.34, .73, .05), (.50, .75, .06)):
        d.stain(px, row_of(d, h), r, .35)


def sleeve_art(d):
    seam(d, np.abs(np.abs(d.x) - .200), d.z)
    for x, z, r in ((.03, .30, .06), (-.05, .42, .05)):
        d.stain(x, z, r, .8)


def leg_art(d):
    z = d.z
    seam(d, np.abs(d.x - .140), z, twin=True)
    seam(d, np.abs(d.x + .140), z)
    q = np.maximum(np.abs(d.x) - .078, np.abs(z - .500) - .105)
    d.raise_(q, .0020, .0014)
    d.paint("trim", q, 1.0)
    for k in (.0045, .0095):
        d.stitch(np.abs(q + k), d.x + z, pitch=.0056, r=.0007)
    d.stain(.04, row_of(d, .34), .08, .9)


def poncho_art(d):
    """Stripes and diamonds woven along the lower edge, a stitched hem, faded folds."""
    e = d.rim
    for a, b, m in ((.018, .024, "accent"), (.034, .074, "trim"), (.084, .090, "accent"), (.098, .102, "rubber")):
        q = np.maximum(a - e, e - b)
        d.paint(m, q, 1.0)
        d.raise_(q, .0008, .0010)
    p = .052
    ph = np.abs((d.x / p) % 1.0 - .5)
    c = np.abs(e - .054) / p
    d.paint("rubber", (np.abs(ph + c - .28) - .055) * p, 1.0)
    d.paint("accent", (ph + c - .10) * p, 1.0)
    for k in (.0050, .0100):
        d.stitch(np.abs(e - k), d.x + d.y, pitch=.0060, r=.0007)
    for x, y, r in ((.1, .05, .07), (-.25, .02, .08), (.4, -.03, .07), (-.5, .04, .06)):
        d.stain(x, y, r, .7)


def build_kit_nomad():
    D = Dresser("kit_nomad", KIT_LOOK, KIT_IRIS, {"tunic": (TUNIC, dict(weave=1.7)), "poncho": (PONCHO, dict(weave=2.3)), "slacks": (SLACKS, dict(weave=1.3)), "scarf": (SCARF, dict(weave=2.2)), "web": (dict(base=((.085, .066, .044), (.140, .112, .078)), thread=(.36, .28, .17), soil=.6), dict(weave=2.0)),
                                                   "tee": (dict(base=((.052, .044, .036), (.084, .073, .062)), soil=.5), dict(weave=.7))},
                lambda z, t, c: np.abs(c[:, 0]) > .45, armour=True, handles=((.022, .070, .078), (.042, .118, .128)), cords=((.180, .120, .060), (.300, .215, .120)))
    X, K = D.X, D.K
    legs = D.wear("slacks", "Trousers", {"T": lambda d: None, "L": leg_art, "R": leg_art}, None, None, .205, top=1.02, ease=(.008, .011, .021), k=1.2, crush=1.3, blouse=0, tuck=True)
    hole = NeckLine(D.P, vee=.012, wide=30)
    front = slit(((HEM, .020), (.94, .003), (1.0, 0)), HEM - .1, .985)
    CUFF = L_ARM - .006
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole, rib=.034), None))
    lo = D.wear("tunic", "Tunic", {"T": tunic_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, HEM, ease=(.014, .017, .018), k=.8, crush=1.0, belt=BELT, blouse=.006, slits=(front,), voxel=.0165, coat=dict(flare=.075, least=.166, flutes=7, deepfold=.016))
    A, T, L = D.shape([lo, legs], CUFF - .012, (HEM + .04, 1.45), (.10, .60))
    hem_band(K, lo, "web", w=.014, th=.0030, which=lambda c: c[2] < .98)
    # belt over a wound cloth, with bits and pieces hanging from it
    for k, (z, w) in enumerate(((BELT + .020, .034), (BELT - .016, .036))):
        cloth_rope(X, [T.P(z + .004 * math.sin(a * .05 + k), a) + T.N(z, a) * .0065 for a in range(-180, 181, 20)], [T.N(z, a) for a in range(-180, 181, 20)], w, .0085, "scarf", "x", seg=16, n=66, seed=21 + k, crush=.9)
    T2 = snug(D.S["torso"], tree_with([lo, legs], X), .95, 1.14, calm=2.0)
    belt(X, T2, BELT, .040, .0030, .0052, mat="leather")
    for u, w, h_, dp, kd in ((34, .066, .086, .034, "soft"), (-36, .060, .076, .030, "soft"), (150, .070, .088, .036, "soft")):
        pouch(X, on_belt(T2, BELT, u, .012 + dp / 2, -.046), w, h_, dp, PE_, kd)
    flask(X, on_belt(T2, BELT, 90, .014, -.074), PE_, r=.040, h=.150)
    rope_coil(X, on_belt(T2, BELT, -94, .014, -.092), PE_, mat="cord")
    for u, k, m in ((14, "claw", "brass"), (19, "disc", "steel"), (-15, "vial", "brass"), (-20, "tag", "steel")):
        q = T2.P(BELT - .022, u) + T2.N(BELT - .022, u) * .012
        trinket(X, q, T2.N(BELT, u), k, PE_, 1.15, .06, m)
    # forearms and shins bound in strips
    for m in ("L", "R"):
        for k in range(8):
            tilt = .018 if (k % 2) else -.006
            surf_strap(X, A, [(L_UP + .058 + .021 * k + tilt * i / 16, 360 * i / 16) for i in range(17)], .0014 + .0008 * (k % 2), .025, .0028, "web" if k % 3 else "leather", "DEF-forearm.L", n=26, mirror="R" if m == "R" else False, art=art_web if k % 3 else art_leather)
    for k in range(7):
        surf_strap(X, L, [(.238 + .030 * k + (.022 if k % 2 else -.004) * i / 16, 360 * i / 16) for i in range(17)], .0030 + .0008 * (k % 2), .036, .0032, "web" if k % 3 else "leather", "DEF-shin.L", n=30, mirror=True, art=art_web if k % 3 else art_leather)
    gloves_on(D, "glove", thick=.0024, swell=.0010)
    # blanket roll and water skin on the back come first, the poncho falls over them
    kit = settle_kit(D)
    X = D.X
    D.garments.append(D.garments.pop(next(i for i, g in enumerate(D.garments) if g[0] is lo)))
    pon = mantle(D, X, hole, tree_with([lo] + kit + D.skins), "poncho", (.400, .400, .400), start=.006, off=.0150, thick=.022, seed=5, wave=.010, waves=9, th=.0046, art=poncho_art, n=28, step=.0170, clear=.0150)
    # bandolier over the poncho, with a row of power cells
    body = tree_with([lo], X)
    P, N = sling(D, X, body, (.118, .0, 1.500), (-.200, .0, 1.120), .040, off=.0055, art=art_leather)
    fr_ = [i for i, (p, n) in enumerate(zip(P, N)) if n[1] < -.55 and 1.20 < p[2] < 1.42]
    if fr_:
        a, b = fr_[0] / (len(P) - 1), fr_[-1] / (len(P) - 1)
        sling_cells(X, P, N, a + (b - a) * .25, a + (b - a) * .80, 5)
    scarf(D, X, hole, tree_with([lo] + kit + D.skins, X), "scarf", w=.034, th=.0185, tails=((-.030, .190, 7),), fringe="scarf", seed=12, up=.044, clear=.012, stripes=((24, 26, "web"),))
    work_boots(D.B, D.S, D.mats, top=.216)
    return only_clothes(D)


if __name__ == "__main__":
    finish(build_kit_nomad(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
