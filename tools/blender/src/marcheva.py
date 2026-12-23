# ============================================================================
#  MARCHEVA - programme officer at Kourou: dark uniform coat, medals, no smile.
# ============================================================================
ID = "marcheva"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.60, .37, .275), warm=(.52, .16, .12), lip=(.36, .085, .085), age=.62, pores=1.0, spots=.22, hair=(.150, .142, .138), grey=.75, brow=.62, brow_width=.62, brow_arch=1.15, brow_colour=(.075, .066, .060), lips=.85, blush=.8, hairline=8.2, peak=.35, fill=.35)
IRIS = ((.050, .075, .100), (.20, .27, .33))
COAT = dict(base=((.0085, .0125, .0260), (.0140, .0200, .0380)), trim=((.0050, .0070, .0150), (.0080, .0110, .0220)), band=((.44, .27, .070), (.60, .39, .115)), third=((.170, .026, .024), (.230, .040, .034)), mark=(.60, .50, .28),
            thread=(.030, .038, .064), soil=.12, lift=1.9)
TROUSER = dict(base=((.0085, .0120, .0235), (.0130, .0180, .0330)), band=((.40, .25, .065), (.54, .35, .10)), thread=(.028, .034, .056), soil=.18, lift=1.8)
HEM, BELT = .560, 1.075


def hair(L, s):
    """Grey hair combed into a tight bun."""
    G, n = hair_tied(L, s, (0, 8.6, 3.2), volume=.0040, loose=.03, wisps=0)
    hair_bun(L, G, n + vec(0, 0, .15), .034)


def coat_art(d):
    z, Y = d.z, lambda h: on_body(h, dict(CUT, TZ=HEM - .03, TH=1.65 - HEM))
    over = .060                                                          # double-breasted: the left front laps over
    d.raise_(np.maximum(np.maximum(-over - d.x, d.x - .30), 0 * z), .0004, .0010)
    d.groove(np.abs(d.x + over), .0014, .0024, .9)
    d.stitch(np.abs(d.x + over - .006), z, pitch=.0050, r=.0005)
    for s in (-1, 1):
        q = .125 + .16 * np.clip(z - BELT, 0, .30) + .10 * np.clip(BELT - z, 0, .5)                       # princess seams
        seam(d, np.abs(np.abs(d.x) - q), z)
        seam(d, np.abs(np.abs(d.x) - .270 - .06 * np.clip(BELT - z, 0, .5)), z)
    for x in (-.53, .53):
        d.groove(np.maximum(np.abs(d.x - x), z - .98), .0016, .0030, .9)                                  # back vent
        seam(d, np.abs(d.x - x), z)
        for k in (-1, 1):
            seam(d, np.abs(d.x - x - k * .115 - k * .12 * np.clip(z - BELT, 0, .3)), z)
    for s in (-1, 1):                                                    # slanted welt pockets on the skirt
        c, h = s * .155, .955
        u, v = (d.x - c), (z - h)
        b = np.maximum(np.abs(u * .97 + v * .24 * s) - .058, np.abs(v * .97 - u * .24 * s) - .011)
        d.raise_(b, .0018, .0012)
        d.stitch(np.abs(b + .0022), d.x, pitch=.0045, r=.0004)
    b = d.box(.150, Y(1.300), .098, .013, .05, .0015)                    # breast pocket welt
    d.raise_(b, .0016, .0011)
    d.stitch(np.abs(b + .002), d.x, pitch=.0045, r=.0004)
    d.raise_(np.abs(z - HEM - .020) - .0004, .0010, .0010)
    d.stitch(np.abs(z - HEM - .024), d.x, pitch=.0052, r=.0005)


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .190), t)
    seam(d, np.abs(t - .006), d.x)
    for k, w in ((0, .0065), (1, .0040), (2, .0040)):                    # gold rings of rank
        q = np.abs(t - (L_ARM - .078) - .015 * k) - w / 2
        d.paint("accent", q, 1.0)
        d.raise_(q, .0008, .0010)
        d.groove(np.maximum(np.abs(((d.x + t * .5) / .0032) % 1 - .5) * .0032 - .0005, q), .0006, .0004, .2)
    if d.flip > 0:                                                       # programme patch
        r = np.hypot(d.x - .034, t - .110)
        d.raise_(r - .026, .0015, .0011)
        d.paint("trim", r - .026, 1.0)
        d.paint("accent", np.abs(r - .0238) - .0010)
        d.paint("accent", np.maximum(np.abs(np.hypot(d.x - .034, (t - .110) * 2.6) - .0150) - .0008, r - .021))
        d.paint("decal", np.maximum(np.abs(d.x - .034) - .0042 * np.clip((t - .092) / .030, 0, 1), np.abs(t - .110) - .0165))


def leg_art(d):
    z = d.z
    for x in (.140, -.140):
        seam(d, np.abs(d.x - x), z)
    q = np.abs(d.x - .140) - .0060                                       # gold stripe down the leg
    d.paint("accent", q, 1.0)
    d.raise_(q, .0008, .0007)
    d.raise_(np.maximum(np.abs(d.x) - .0012, z - .90), .0009, .0020)     # knife-edge crease


def build_marcheva():
    D = Dresser("marcheva", LOOK, IRIS, {"coat": (COAT, dict(weave=.8)), "trouser": (TROUSER, dict(weave=.8)), "band": (dict(COAT, base=((.30, .040, .036), (.38, .060, .050)), trim=((.030, .070, .150), (.045, .095, .190))), dict(weave=.3))},
                lambda z, t, c: np.abs(c[:, 0]) > .45, glow=(.12, .55, .80), polish=1.0, hidebot=((.0075, .0070, .0072), (.016, .015, .015), (.075, .070, .066), (.040, .036, .032)), hide=((.0085, .0075, .0075), (.020, .018, .017), (.080, .070, .060), (.05, .045, .040), (.006, .005, .005)))
    X, K = D.X, D.K
    legs = D.wear("trouser", "Trousers", {"T": lambda d: None, "L": leg_art, "R": leg_art}, None, None, .200, top=1.02, ease=(.008, .009, .010), k=.45, crush=.55, blouse=0, tuck=True)
    hole = NeckLine(D.P, side=.080, back=.072, front=.078)
    front = slit(((HEM, .010), (.95, .0015), (1.0, 0)), HEM - .1, .985)
    CUFF = L_ARM + .004
    lo = D.wear("coat", "Coat", {"T": coat_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, HEM, ease=(.021, .014, .020), k=.55, crush=.55, belt=BELT, blouse=.002, taper=.004, slits=(front,), voxel=.0165,
                coat=dict(flare=.075, least=.168, flutes=6, deepfold=.015))
    A, T = D.shape(lo, CUFF - .010, (HEM + .04, 1.45))
    B = "DEF-spine.003"
    net = band_collar(X, hole, lo, "coat", .046, 1.2, .0055, back=.016, art=lambda d: [d.paint("accent", np.abs(d.rim - .0048) - .0013), d.raise_(np.abs(d.rim - .0048) - .0013, .0006, .0008)])
    collar_pins(X, net)
    hem_band(K, lo, "coat", w=.014, which=lambda c: c[2] < .98)
    cuff_band(X, A, CUFF - .030, CUFF - .004, "coat", mirror=True)
    # belt, buttons, epaulettes, cord, medals
    belt(X, T, BELT, .046, .0040, .0050)
    for zz in (1.300, 1.225, 1.150, 1.005, .925):
        for sg in (1, -1):
            x = .052 + .10 * max(0, zz - 1.075) * 1.2
            u = u_at(T, zz, x) * sg
            lathe(X, [(.0098, 0), (.0104, .0022), (.0086, .0040), (.0060, .0046), (.0048, .0040), (.001, .0052)], T.P(zz, u) + T.N(zz, u) * .0012, T.N(zz, u), "brass", "DEF-spine" if zz < 1.05 else ("DEF-spine.001" if zz < 1.2 else "DEF-spine.002"), 16)
    epaulettes(X, lo, "coat", x0=.092, x1=.186)
    medal_row(X, D, 1.334, .078, 4, B, ("band", "trouser", "leather", "band"))
    medal_row(X, D, 1.358, .078, 4, B, ("trouser", "band", "band", "leather"), drop=False)
    fr = D.spot(-.112, 1.262, .0010, wide=.018)
    plate(X, Flat(fr), (-.0100, .0100), (-.041, .041), 0, .0024, "dark", B, bev=.0008, step=.03, lip=.002, art=lambda d: d.text("MARCHEVA", 0, 0, .0104))
    wings(X, D.spot(.103, 1.392, .0012), B, .85)
    shoulder_cord(X, T)
    tablet(X, D.grip(1, .195, .022), "DEF-hand.L", .150, .215)
    work_boots(D.B, D.S, D.mats, top=.225, tread=.013, mat="boot")
    return D.done(1.73, hair)


if __name__ == "__main__":
    finish(build_marcheva(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
