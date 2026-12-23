# ============================================================================
#  KAUR - flight officer: white and navy deck uniform, peaked cap, calm voice.
# ============================================================================
ID = "kaur"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.300, .158, .094), warm=(.34, .085, .055), cool=(.150, .078, .066), lip=(.31, .095, .080), age=.38, pores=1.0, hair=(.0130, .0095, .0080), brow=1.0, brow_width=.80, brow_arch=1.05, lips=.65, blush=.7, hairline=7.9, peak=.4, fill=.35)
IRIS = ((.020, .011, .006), (.120, .060, .026))
JACKET = dict(base=((.50, .51, .53), (.62, .63, .65)), trim=((.0085, .0130, .0290), (.0130, .0190, .0400)), band=((.46, .29, .075), (.62, .41, .125)), third=((.0085, .0130, .0290), (.0130, .0190, .0400)), mark=(.62, .63, .64),
              thread=(.30, .31, .34), soil=.16, lift=1.22, oil=(.20, .17, .14))
TROUSER = dict(base=((.0085, .0130, .0290), (.0130, .0190, .0400)), band=((.50, .51, .53), (.60, .61, .63)), thread=(.030, .036, .060), soil=.18, lift=1.8)
CAP = dict(base=((.50, .51, .53), (.62, .63, .65)), thread=(.30, .31, .34), soil=.08, lift=1.2)


def hair(L, s):
    """Dark hair pinned up in a low bun under the cap."""
    G, n = hair_tied(L, s, (0, 9.0, -2.5), volume=.0040, loose=.03, wisps=0, part=0)
    hair_bun(L, G, n + vec(0, 0, -.1), .031)


def jacket_art(d):
    z, Y = d.z, on_body
    d.paint("trim", np.maximum(np.maximum(z - 1.075, .93 - z), 0 * z - 1), 1.0)                          # navy waistband
    d.raise_(np.abs(z - 1.050) - .025, .0016, .0012)
    for q in (1.030, 1.070):
        d.stitch(np.abs(z - q), d.x, pitch=.0050, r=.0005)
    up = 1.075 - z
    zip_(d, .026, z, up)                                                 # flight jackets close off centre
    d.raise_(np.maximum(np.abs(d.x - .006) - .032, up), .0012, .0010)
    y = 1.395 + .085 * np.clip(np.abs(d.x) - .02, 0, .3) ** .7 - .55 * np.clip(np.abs(d.x) - .18, 0, .2)     # navy yoke sweeping down to the side seams
    d.paint("trim", y - z, 1.0)
    seam(d, np.abs(z - y), d.x, twin=True)
    d.paint("accent", np.abs(z - y + .0085) - .0014, 1.0)
    for s in (-1, 1):
        seam(d, np.abs(np.abs(d.x) - .225 + .12 * np.clip(1.32 - z, 0, .3)) + 9 * (up > 0), z)
        b = np.maximum(np.abs((d.x - s * .110) * .94 + (d.y - Y(1.165)) * .34 * s) - .0070, np.abs((d.y - Y(1.165)) * .94 - (d.x - s * .110) * .34 * s) - .052)      # hand pockets
        d.raise_(b, .0016, .0011)
        d.stitch(np.abs(b + .0020), d.x + d.y, pitch=.0045, r=.0004)
    b = d.box(-.112, Y(1.330), .090, .020, 0, .002)
    d.raise_(b, .0014, .0009)
    d.paint("trim", b, 1.0)
    d.text("KAUR", -.112, Y(1.330), .0118)
    for x in (-.53, .53):
        seam(d, np.abs(d.x - x) + 9 * ((z > 1.38) | (up > 0)), z, twin=True)


def leg_art(d):
    z = d.z
    d.paint("rubber", d.rim * 0 - 1, 1.0)
    for x in (.140, -.140):
        seam(d, np.abs(d.x - x), z)
    q = np.abs(d.x - .140) - .0085                                       # white stripe down the leg
    d.paint("decal", q, 1.0)
    d.raise_(q, .0008, .0007)
    d.raise_(np.maximum(np.abs(d.x) - .0012, z - .90), .0009, .0020)
    q = np.abs(z - .905 + .75 * (d.x - .10)) + 9 * (np.abs(d.x - .095) > .042)
    d.groove(q - .0004, .0012, .0016, .8)


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(np.abs(d.x) - .190), t)
    d.paint("trim", t - .036, 1.0)                                       # the navy yoke runs over the shoulder seam
    seam(d, np.abs(t - .036), d.x, twin=True)
    cuff = L_ARM - .085 - t
    d.paint("trim", cuff, 1.0)
    seam(d, np.abs(cuff), d.x)
    for k in range(4):
        d.paint("accent", np.abs(t - (L_ARM - .060) - .0125 * k) - .0026, 1.0)
        d.raise_(np.abs(t - (L_ARM - .060) - .0125 * k) - .0026, .0007, .0008)
    if d.flip > 0:                                                       # flight badge
        r = np.hypot(d.x - .036, t - .115)
        d.raise_(r - .027, .0015, .0011)
        d.paint("trim", r - .027, 1.0)
        d.paint("accent", np.abs(r - .0245) - .0011)
        for a in (-1, 0, 1):                                             # three arrows climbing
            d.paint("decal", np.maximum(np.abs(np.abs(d.x - .036 - a * .0095) * 1.2 + (t - .108 + abs(a) * -.004)) - .0017, np.abs(d.x - .036 - a * .0095) - .0060))


def cap_badge(M, fr, bone):
    wings(M, (fr[0] + fr[3] * .001, *fr[1:]), bone, .95)


def wand(M, o, d, bone, L=.235):
    """Lit marshalling wand with a ribbed grip."""
    d = unit(d)
    lathe(M, [(.0110, 0), (.0135, .004), (.0135, .012), (.0120, .016)] + [(.0120 + .0010 * (k % 2), .020 + .0055 * k) for k in range(12)] + [(.0140, .090), (.0165, .096), (.0165, .104)], o, d, "rubber", bone, 16)
    lathe(M, [(.0128, .104), (.0132, .120), (.0124, L - .012), (.0098, L - .003), (.001, L)], o, d, "light", bone, 16, wear=False)
    for a in range(3):
        n = unit(np.cross(d, vec(0, 1, 0))) * math.cos(a * 2.094) + unit(np.cross(d, np.cross(d, vec(0, 1, 0)))) * math.sin(a * 2.094)
        tube(M, [o + d * .102 + n * .0140, o + d * (L - .010) + n * .0132], .0013, "dark", bone, 5, 6)
    lathe(M, [(.0140, .108), (.0146, .110), (.0146, .114), (.0140, .116)], o, d, "dark", bone, 16, caps=(False, False))


def build_kaur():
    D = Dresser("kaur", LOOK, IRIS, {"jacket": (JACKET, dict(weave=.8)), "hat": (CAP, dict(weave=.5)), "navy": (TROUSER, dict(weave=.7))}, lambda z, t, c: np.abs(c[:, 0]) > .45,
                glow=(.95, .22, .03), polish=.9, hidebot=((.0075, .0070, .0072), (.016, .015, .015), (.075, .070, .066), (.040, .036, .032)), hide=((.0085, .0075, .0075), (.020, .018, .017), (.080, .070, .060), (.05, .045, .040), (.006, .005, .005)))
    X = D.X
    CUFF = L_ARM + .002
    hole = NeckLine(D.P, side=.074, back=.069, front=.072)
    lo = D.wear("jacket", "Uniform", {"T": jacket_art, "L": leg_art, "R": leg_art, "AL": sleeve_art, "AR": sleeve_art}, hole, CUFF, .205, ease=(.013, .012, .011), k=.65, crush=.75, blouse=.004, belt=1.050, tuck=True)
    A, T = D.shape(lo, CUFF - .010)
    B = "DEF-spine.003"
    net = band_collar(X, hole, lo, "navy", .040, 1.6, .0060, back=.012, art=lambda d: [d.paint("accent", np.abs(d.rim - .0042) - .0011), d.stitch(np.abs(d.rim - .0075), d.arc, pitch=.0045, r=.0004)])
    collar_pins(X, net, 22)
    belt(X, T, 1.020, .036, .0036, .0042)
    epaulettes(X, lo, "navy", x0=.088, x1=.180, stars=3, border="accent")
    wings(X, D.spot(.108, 1.345, .0014, wide=.02), B, 1.25)
    medal_row(X, D, 1.316, .084, 3, B, ("navy", "leather", "navy"), drop=False)
    # two wands in a belt frog, radio on the other side
    fr = on_belt(T, 1.020, 76, .014, -.030)
    for k in (-1, 1):
        o = fr[0] + fr[1] * .0175 * k + fr[3] * .013
        d = unit(-fr[2] + fr[1] * .05 * k)
        lathe(X, [(.0160, -.030), (.0185, -.028), (.0185, .012), (.0160, .014)], o, d, "leather", "DEF-spine", 18, caps=(False, False))
        wand(X, o - d * .080, d, "DEF-spine")
    plate(X, Flat(fr), (-.028, .046), (-.036, .036), -.004, .0055, "leather", "DEF-spine", bev=.0022, step=.02, lip=.004, back=True, art=art_leather)
    radio(X, on_belt(T, 1.020, -64, .010, -.030), "DEF-spine")
    pouch(X, on_belt(T, 1.020, 122, .024, -.036), .066, .076, .028, "DEF-spine")
    peaked_cap(D, "hat", "navy", "dark", badge=cap_badge)
    headset(D, True, -1, gap=.0145)
    work_boots(D.B, D.S, D.mats, top=.225, tread=.013)
    return D.done(1.70, hair)


if __name__ == "__main__":
    finish(build_kaur(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
