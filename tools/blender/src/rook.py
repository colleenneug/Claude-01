# ============================================================================
#  THE ROOK - appraiser of things that fell off somebody's ship.
# ============================================================================
ID = "rook"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.53, .335, .245), warm=(.42, .125, .095), cool=(.24, .150, .150), age=.50, pores=1.1, hair=(.0150, .0120, .0115), brow=.75, brow_width=.65, brow_arch=1.25, lips=0.75, blush=.55, hairline=8.8, peak=1.1)
IRIS = ((.055, .085, .045), (.27, .33, .16))
COAT = dict(base=((.0190, .0200, .0270), (.0340, .0355, .0460)), trim=((.034, .021, .040), (.056, .035, .064)), third=((.012, .012, .014), (.022, .022, .026)), band=((.34, .20, .06), (.46, .29, .09)), mark=(.40, .31, .16), thread=(.15, .11, .17), soil=.65, lift=2.0)
LINING = dict(base=((.070, .018, .040), (.112, .034, .064)), trim=((.040, .012, .026), (.062, .022, .040)), thread=(.42, .30, .14), soil=.35, lift=1.5)
UNDER = dict(base=((.060, .052, .046), (.098, .086, .076)), trim=((.030, .026, .024), (.050, .044, .040)), third=((.020, .019, .020), (.036, .034, .036)), band=((.34, .20, .06), (.46, .29, .09)), mark=(.40, .31, .16), thread=(.24, .19, .12), soil=.55, lift=1.6)
BELT, HEM = 1.045, .300


def hair(L, s):
    hair_short(L, s, top=.095, side=.080, part=.5, sweep=.9, volume=.005, mess=.10, fringe=.15, back=.050, seed=6, curl=.15, hug=.92, wide=.015, only=lambda c: c[1] < 3.0)


def coat_art(d):
    z = d.z
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), z, twin=True)
        seam(d, np.abs(d.x - s * (.40 + .10 * smooth(1.35, .95, z))) + 9 * (z > 1.36), z)
    d.groove(np.maximum(np.abs(np.abs(d.x) - .53) - .0008, z - .78), .0012, .0016, .7)      # back vent
    d.stain(.40, row_of(d, .42), .12, .9)
    d.stain(-.30, row_of(d, .40), .10, .9)


def coat_sleeve(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .200), t, twin=True)
    for k in range(3):                                                   # strapped forearms
        q = np.abs(t - .330 - .036 * k) - .0075
        d.raise_(q, .0024, .0013)
        d.paint("trim", q, 1.0)
        d.stitch(np.abs(np.abs(q + .0075) - .0052), d.x, pitch=.0046, r=.0004)
        r = np.maximum(np.abs(np.abs(d.x + .03) - .009) - .0016, np.abs(t - .330 - .036 * k) - .0090)
        d.raise_(r, .0014, .0008)
        d.paint("accent", r, 1.0)


def suit_art(d):
    z, Y = d.z, on_body
    q = np.abs(d.x) - .0022
    d.groove(np.maximum(q, BELT - z), .0012, .0014, .7)
    for k in range(6):
        d.bolt(.014, Y(1.09 + .055 * k), .0050)
        d.paint("accent", np.hypot(d.x - .014, z - 1.09 - .055 * k) - .0050, 1.0)
    for s in (-1, 1):
        for h in (1.335, 1.235, 1.135):                                  # small pockets, all in use
            pocket(d, s * .062, Y(h), .056, .060)
        seam(d, np.abs(d.x - s * .110) + 9 * (z < BELT), z)
        seam(d, np.abs(d.x - s * .265), z)


def leg_art(d):
    z = d.z
    for x in (.140, -.140):
        seam(d, np.abs(d.x - x), z)
    q = np.maximum(np.abs(d.x) - .078, np.abs(z - .490) - .105)
    d.raise_(q, .0022, .0014)
    d.paint("trim", q, 1.0)
    d.stitch(np.abs(q + .0045), d.x + z, pitch=.0052, r=.0005)
    for k in range(5):
        d.stitch(np.maximum(np.abs(z - .415 - .036 * k), q + .008), d.x, pitch=.0052, r=.0005, pucker=.0016)


def feather_art(d):
    p = .0072                                                            # fine quills running down to the points
    k = np.abs((d.x / p + .22 * np.sin(d.y * 60)) % 1 - .5) * p
    d.h += .0007 * smooth(.0002, .0026, k)
    d.groove(np.abs((d.x / (p * 6)) % 1 - .5) * p * 6 - .0003, .0008, .0012, .5)


def build_rook():
    D = Dresser("rook", LOOK, IRIS, {"coat": (COAT, dict(weave=1.4)), "lining": (LINING, dict(weave=.7)), "suit": (UNDER, {}), "tee": (dict(base=((.085, .080, .076), (.130, .122, .116)), soil=.3), dict(weave=.5)), "trim": (dict(base=((.032, .020, .038), (.054, .034, .062)), thread=(.34, .24, .12), soil=.5, lift=1.8), dict(weave=1.0))},
                lambda z, t, c: np.abs(c[:, 0]) > .45, glow=(.10, .55, .38), handles=((.30, .020, .030), (.44, .040, .050)), shade=((.050, .110, .085), (.095, .180, .140)), paint=((.52, .46, .34), (.36, .31, .22)),
                hide=((.022, .016, .013), (.050, .036, .029), (.130, .092, .064), (.19, .14, .10), (.010, .008, .007)))
    X, K = D.X, D.K
    B = "DEF-spine.003"
    hole = NeckLine(D.P, vee=.030, wide=30)
    suit = D.wear("suit", "Suit", {"T": suit_art, "L": leg_art, "R": leg_art}, hole, None, .205, ease=(.006, .009, .009), k=.65, crush=.8, blouse=.002, belt=BELT, tuck=True)
    A0, T0 = D.shape(suit, .3)
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole, rib=.034), None))
    fold_collar(X, hole, suit, "suit", stand=.026, fall=.030)
    belt(X, T0, BELT, .040, .0036, .0046)
    CUFF = L_ARM - .016
    wide = NeckLine(D.P, side=.088, back=.078, front=.090)
    gap = slit(((HEM, .108), (.80, .098), (1.05, .092), (1.25, .080), (1.42, .066), (1.60, .060)), HEM - .1, 1.70, .026)
    lo = D.wear("coat", "Coat", {"T": coat_art, "AL": coat_sleeve, "AR": coat_sleeve}, wide, CUFF, HEM, ease=(.022, .014, .020), k=.85, crush=1.0, belt=1.085, blouse=.001, taper=.004, slits=(gap,), voxel=.0180,
                coat=dict(flare=.095, least=.166, flutes=6, deepfold=.024, loose=True, front=.0))
    A, T = D.shape(lo, CUFF - .010, (HEM + .04, 1.44))
    hem_band(K, lo, "coat", w=.020, th=.0030)
    cuff_band(X, A, CUFF - .046, CUFF - .004, "trim", th=.0036, off=.0015, art=art_cloth(seams=(.0045, .0085)))
    # the coat falls open on its lining: rows of slim pockets and what is in them
    zs = np.linspace(HEM + .050, 1.432, 13)
    edge = [u_at(T, z, float(np.interp(z, [HEM, .80, 1.05, 1.25, 1.42], [.108, .098, .092, .080, .066])) + .010) for z in zs]
    for s in (1, -1):
        lo_, hi_ = [((z - zs[0]) / (zs[-1] - zs[0]), s * e) for z, e in zip(zs, edge)], [((z - zs[0]) / (zs[-1] - zs[0]), s * (e + 20 - 7 * abs(z - 1.05))) for z, e in zip(zs, edge)]
        plate(X, T, (zs[0], zs[-1]), (min(q[1] for q in lo_ + hi_), max(q[1] for q in lo_ + hi_)), .0050, .0036, "lining", "x", bev=.0014, step=.0230, lip=.004, U0=lo_ if s > 0 else hi_, U1=hi_ if s > 0 else lo_, art=art_cloth(seams=(.0045, .0085)))
        for k, z in enumerate((1.300, 1.205, 1.110)):
            u = s * (float(np.interp(z, zs, edge)) + 10)
            patch_pocket(X, T, z, u, .058, .062, "lining", "x", .008, .0084, flap=False)
            p, n = T.P(z + .024, u) + T.N(z + .024, u) * .0135, T.N(z, u)
            pick = ((("steel", .050), ("brass", .062)), (("accentp", .058), ("steel", .046)), (("brass", .050), ("accentp", .044)))[k if s > 0 else 2 - k]
            for i, (m, l) in enumerate(pick):
                pen(X, p + unit(np.cross(vec(0, 0, 1), n)) * (.013 * (2 * i - 1)), vec(.06 * (i - .5), 0, 1), B, m, l)
            trinket(X, T.P(z - .030, u) + n * .014, n, ("tag", "key", "disc")[(k + (s < 0)) % 3], B, .85, .15 * s, "brass" if k != 1 else "steel")
    # feathered mantle in two layers, hood up
    tr = tree_with([lo, suit] + D.skins)
    D.garments.append(D.garments.pop(D.garments.index(next(g for g in D.garments if g[0] is lo))))
    mantle(D, X, wide, tr, "coat", (.115, .165, .190), gap=26, teeth=19, deep=.34, off=.0060, art=feather_art, seed=4)
    mantle(D, X, wide, tr, "trim", (.080, .118, .135), gap=22, teeth=16, deep=.36, off=.0125, art=feather_art, seed=9, wave=.005)
    hood(D, X, "coat", gap=.022, tip=.014)
    eye_loupe(D, 1)
    # gloves and rings
    gloves_on(D, "glove", thick=.0019)
    finger_rings(D, X, ((1, "f_index", "brass", "accentp"), (1, "f_ring", "steel", None), (1, "f_pinky", "brass", "light"), (-1, "f_middle", "brass", "light"), (-1, "f_index", "steel", None), (-1, "thumb", "brass", None)))
    # satchel on the left hip
    body = tree_with([lo, suit], X)
    fr = on_belt(T, .860, 80, .044, 0)
    sling(D, X, body, (-.120, .0, 1.500), (.232, .0, .850), .038, off=.0045)
    pouch(K, fr, .235, .190, .072, "DEF-spine")
    o, x, y, n = fr
    for i, (dx, k, m, sw) in enumerate(((-.092, "tag", "brass", .1), (-.066, "disc", "steel", -.1), (-.040, "claw", "brass", .1), (.040, "key", "brass", -.15), (.064, "vial", "brass", .05), (.090, "tag", "steel", .1))):
        trinket(K, o + x * dx - y * (.012 + .006 * (i % 2)) + n * .044, n, k, "DEF-spine", 1.15, sw, m)
    for u, k, m in ((-22, "tag", "steel"), (-27, "disc", "brass"), (-33, "key", "brass"), (24, "vial", "brass")):
        q = T0.P(BELT - .020, u) + T0.N(BELT - .020, u) * .010
        trinket(X, q, T0.N(BELT, u), k, "DEF-spine", 1.0, .06, m)
    work_boots(D.B, D.S, D.mats, top=.216)
    return D.done(1.80, hair)


if __name__ == "__main__":
    finish(build_rook(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
