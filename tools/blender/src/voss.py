# ============================================================================
#  VOSS - quartermaster of the Cradle: forty years of patches and secrets.
# ============================================================================
ID = "voss"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(beard=.85, tone=(.50, .295, .220), warm=(.48, .13, .09), age=.92, pores=1.3, spots=.85, hair=(.60, .585, .555), grey=.12, brow=1.0, brow_width=1.15, brow_length=1.35, brow_colour=(.56, .545, .515), lips=.40, hairline=10.2, peak=.2, recede=2.2, scalp=.35, beard_line=-1.1, veins=.6)
IRIS = ((.060, .095, .120), (.25, .33, .37))
COAT = dict(base=((.120, .078, .044), (.185, .126, .074)), trim=((.058, .066, .058), (.092, .102, .088)), band=((.150, .040, .028), (.205, .064, .042)), third=((.036, .052, .080), (.058, .080, .114)), mark=(.46, .42, .34),
            thread=(.36, .31, .22), soil=.85, lift=1.6)
UNIFORM = dict(base=((.115, .130, .138), (.170, .186, .192)), trim=((.060, .070, .078), (.090, .102, .110)), band=((.40, .15, .035), (.50, .21, .055)), mark=(.55, .55, .50), thread=(.28, .30, .30), soil=.70, lift=1.4)
HEM, BELT = .420, 1.045


def hair(L, s):
    hair_short(L, s, top=.070, side=.048, part=0, sweep=.45, volume=.009, mess=.22, fringe=-1.0, back=.060, seed=5)
    hair_beard(L, s, .055, gap=.0047, wide=.0095, mess=.18)


def patch(d, x, y, w, h, rot, m, seed=1):
    """Hand-sewn repair: a square of other cloth with big uneven stitches."""
    c, s_ = math.cos(rot), math.sin(rot)
    u, v = (d.x - x) * c + (d.y - y) * s_, (d.y - y) * c - (d.x - x) * s_
    wob = .0022 * np.sin(u * 90 + seed) + .0018 * np.sin(v * 110 + seed * 2)
    b = np.maximum(np.abs(u) - w / 2, np.abs(v) - h / 2) + wob
    d.raise_(b, .0020, .0014)
    if m:
        d.paint(m, b, 1.0)
    d.stitch(np.abs(b + .0040), np.where(np.abs(u) / w > np.abs(v) / h, v, u), pitch=.0088, r=.0008, pucker=.0016)


def coat_art(d):
    z, Y = d.z, lambda h: on_body(h, dict(CUT, TZ=HEM - .03, TH=1.65 - HEM))
    for s in (-1, 1):
        seam(d, np.abs(np.abs(d.x) - .268 - .08 * np.clip(1.0 - z, 0, .6)), z, twin=True)
        seam(d, np.abs(np.abs(d.x) - .180), z)
    y = 1.402 - .05 * np.clip(np.abs(d.x), 0, .2)
    seam(d, np.abs(z - y), d.x, twin=True)
    for x in (-.53, .53):
        seam(d, np.abs(d.x - x), z)
        d.groove(np.maximum(np.abs(d.x - x), z - .92), .0016, .0030, .9)
        d.raise_(np.abs(z - 1.085) + 9 * (np.abs(d.x - x) > .16) - .021, .0024, .0016)                   # half belt across the back
        d.stitch(np.abs(np.abs(z - 1.085) - .0165) + 9 * (np.abs(d.x - x) > .16), d.x, pitch=.0052, r=.0005)
        for k in (-1, 1):
            d.bolt(x + k * .140, Y(1.085), .0085)
        patch(d, x + (.095 if x < 0 else .095), Y(1.255), .110, .096, .10, "trim", 3)
        patch(d, x + (.050 if x < 0 else .050), Y(.700), .130, .150, -.12, "third", 5)
        patch(d, x - .150, Y(.610), .080, .070, .20, "accent", 8)
    patch(d, .205, Y(.690), .100, .120, .08, "trim", 1)
    patch(d, -.225, Y(1.310), .074, .090, -.10, "third", 2)
    patch(d, -.200, Y(.560), .120, .080, .12, "trim", 6)
    patch(d, .240, Y(1.150), .070, .078, -.16, "accent", 9)
    for k in (.022, .030):
        d.stitch(np.abs(z - HEM - k), d.x, pitch=.0054, r=.0005)
    for x, h, w, u in ((-.16, .52, .06, 1.0), (.30, .50, .07, .9), (.10, 1.18, .035, .7), (-.30, .95, .05, .8), (.42, .60, .05, .8)):
        d.stain(x, Y(h), w, u)


def coat_sleeve(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .195), t, twin=True)
    seam(d, np.abs(t - .012), d.x, twin=True)
    if d.flip > 0:
        patch(d, .012, .27 - (L_UP + .012), .098, .112, .05, "trim", 4)    # elbow patches
        patch(d, .060, .27 - .120, .066, .070, -.12, "accent", 7)
    else:
        patch(d, .012, .27 - (L_UP + .010), .104, .108, -.06, "third", 4)
    d.raise_(np.abs(t - L_ARM + .050) - .0125, .0022, .0014)
    for k in (-1, 1):
        d.stitch(np.abs(t - L_ARM + .050 - k * .0095), d.x, pitch=.0050, r=.0005)
    d.stain(.02, .27 - L_ARM + .06, .05, .9)


def suit_art(d):
    z, Y = d.z, on_body
    zip_(d, 0, z, .962 - z)
    d.raise_(np.maximum(np.abs(np.abs(d.x) - .017) - .006, .962 - z), .0014, .0012)
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .100), z, twin=True)
    pocket(d, .075, Y(1.330), .080, .100, pleat=True)
    pocket(d, -.075, Y(1.330), .080, .100, pleat=True)
    b = d.box(-.049, Y(1.392), .056, .018, 0, .002)
    d.raise_(b, .0014, .0009)
    d.paint("trim", b, 1.0)
    d.text("VOSS", -.049, Y(1.392), .0100)
    r = np.hypot(d.x - .047, d.y - Y(1.395))                             # the station's old badge, half rubbed away
    d.raise_(r - .0185, .0014, .0010)
    d.paint("trim", r - .0185, 1.0)
    d.paint("accent", np.abs(r - .0155) - .0010)
    d.paint("decal", np.maximum(np.abs(np.abs(d.x - .047) + (d.y - Y(1.392)) * .55 - .0045) - .0012, np.abs(d.y - Y(1.394)) - .009))
    d.stain(.03, Y(1.20), .05, 1.0)
    d.stain(-.05, Y(1.12), .035, .8)


def leg_art(d):
    z = d.z
    for x, tw in ((.140, True), (-.140, False)):
        seam(d, np.abs(d.x - x), z, twin=tw)
    q = np.maximum(np.abs(d.x) - .070, np.abs(z - .490) - .090)
    d.raise_(q, .0024, .0016)
    d.paint("trim", q, 1.0)
    d.stitch(np.abs(q + .0040), d.x + z, pitch=.0066, r=.0007)
    d.stain(.02, .40 - .04 - CUT["LH"] / 2, .05, 1.0)
    d.stain(-.04, .60 - .04 - CUT["LH"] / 2, .04, .8)


def build_voss():
    D = Dresser("voss", LOOK, IRIS, {"coat": (COAT, dict(weave=1.5)), "suit": (UNIFORM, {}), "tee": (dict(base=((.30, .285, .25), (.38, .36, .32)), soil=.3, lift=1.2), dict(weave=.6))}, lambda z, t, c: np.abs(c[:, 0]) > .45,
                glow=(.70, .36, .08), hide=((.040, .022, .012), (.095, .052, .026), (.24, .150, .085), (.33, .22, .14), (.016, .010, .006)))
    X, K = D.X, D.K
    B = "DEF-spine.003"
    hole = NeckLine(D.P, vee=.040, wide=30)
    suit = D.wear("suit", "Uniform", {"T": suit_art, "L": leg_art, "R": leg_art}, hole, None, .205, ease=(.007, .009, .013), k=.8, crush=.9, blouse=.004, belt=BELT, tuck=True)
    A0, T0 = D.shape(suit, .3)
    D.garments.append((undershirt(X, D.P, D.mats, "tee", hole), None))
    fold_collar(X, hole, suit, "suit", stand=.028, fall=.036)
    belt(X, T0, BELT, .042, .0036, .0046)
    CUFF = L_ARM - .012
    wide = NeckLine(D.P, side=.090, back=.080, front=.090)
    gap = slit(((HEM, .100), (.80, .092), (1.05, .092), (1.25, .078), (1.42, .062), (1.60, .058)), HEM - .1, 1.70, .026)
    lo = D.wear("coat", "Coat", {"T": coat_art, "AL": coat_sleeve, "AR": coat_sleeve}, wide, CUFF, HEM, ease=(.026, .018, .024), k=.95, crush=1.1, belt=1.085, blouse=.001, taper=.002, slits=(gap,), voxel=.0165,
                coat=dict(flare=.070, least=.172, flutes=5, deepfold=.020, loose=True, front=.0))
    A, T = D.shape(lo, CUFF - .010, (HEM + .04, 1.44))
    fold_collar(X, wide, lo, "coat", stand=.030, fall=.070, gap=38, spread=.35, point=.024, lie=.0065, th=.0040)
    hem_band(K, lo, "coat", w=.018, th=.0030)
    cuff_band(X, A, CUFF - .050, CUFF - .004, "coat", th=.0036, off=.0015, art=art_cloth(seams=(.0045, .0085)))
    # pockets everywhere, all of them full
    for sg in (1, -1):
        patch_pocket(X, T, 1.345, sg * 47, .082, .100, "coat", "x")
        patch_pocket(X, T, 1.215, sg * 50, .096, .108, "coat", "x", .020)
        patch_pocket(K, T, .930, sg * 58, .130, .160, "coat", "x", .019)
        patch_pocket(K, T, .730, sg * 66, .112, .128, "coat", "x", .017)
    for k, (z, u, m) in enumerate(((1.372, 40, "steel"), (1.376, 45, "accentp"), (1.366, 50, "brass"))):
        pen(X, T.P(z, u) + T.N(z, u) * .010, vec(.02 * k, .10, 1), B, m, .075)
    n = T.N(1.24, -48)
    for k, h in ((-1, "accentp"), (0, "steel"), (1, "accentp")):
        q = T.P(1.268, -50 + 5.5 * k) + n * .012
        screwdriver(X, q, -vec(0, 0, 1) + n * .05, "DEF-spine.002", .15 + .01 * k, h)
    fr = on_belt(T, .930, 58, .016, .010)
    hand_lamp(K, fr[0] + fr[2] * .035 - fr[1] * .030, -fr[2], "DEF-thigh.L", .115, .0125)
    spanner(K, (fr[0] + fr[1] * .018 + fr[2] * .012, fr[1], fr[2], fr[3]), .170, "DEF-thigh.L", w=.017)
    # the wrench, through a loop on the belt
    u = u_at(T0, BELT, .062)
    fr = up_frame(T0.P(BELT, u) + T0.N(BELT, u) * .020, T0.N(BELT, u))
    big_wrench(X, fr[0] + fr[2] * .060, unit(-fr[2] + fr[1] * .10), fr[3], .30)
    strap(X, [fr[0] - fr[1] * .022 - fr[3] * .010, fr[0] - fr[1] * .019 + fr[3] * .006, fr[0] + fr[3] * .011, fr[0] + fr[1] * .023 + fr[3] * .006, fr[0] + fr[1] * .026 - fr[3] * .010], [-fr[1], fr[3] - fr[1] * .6, fr[3], fr[3] + fr[1] * .6, fr[1]], .030, .0034, "leather", "DEF-spine", 14)
    # reading glasses low on the nose, on a chain round the neck
    spectacles(D, w=.0205, h=.0135, mat="brass", out=.0230, thick=.0011, round_=2.4, low=.0155, bridge=.003)
    H = "DEF-spine.006"
    for sd in (1, -1):
        c, pts = ear_spot(D.P, sd)
        t_ = pts[pts[:, 2].argmax()]
        e = vec(sd * abs(t_[0]) * .95, t_[1] + .030, t_[2] - .024)
        tube(X, [e, e + vec(sd * .004, .004, -.030), vec(sd * .078, .020, 1.590), vec(sd * .070, .052, 1.560), vec(sd * .035, .083, 1.566), vec(0, .092, 1.572)], .0013, "brass", H, 5, ribs=26, rib_depth=.6)
    work_boots(D.B, D.S, D.mats, top=.215)
    return D.done(1.74, hair)


if __name__ == "__main__":
    finish(build_voss(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
