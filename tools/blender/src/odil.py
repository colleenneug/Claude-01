# ============================================================================
#  ODIL - muster trainer: old chest plate, wrapped fists, one scar, one whistle.
# ============================================================================
ID = "odil"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

LOOK = dict(tone=(.205, .102, .062), warm=(.27, .070, .048), cool=(.100, .050, .044), lip=(.225, .085, .070), age=.62, pores=1.4, hair=(.0125, .0110, .0105), brow=.8, brow_width=.9, brow_arch=.4, lips=.45, stubble=.45, scalp=.38, veins=.3, shine=.7,
            scars=(([(1.9, -.9), (3.4, -2.3), (4.9, -3.6), (6.1, -5.3)], .17, .42), ([(4.2, -2.6), (4.7, -3.9)], .08, .22)), scar_tone=1.75)
IRIS = ((.028, .017, .009), (.140, .080, .034))
SHIRT = dict(base=((.066, .064, .062), (.108, .104, .100)), trim=((.030, .030, .031), (.050, .050, .051)), thread=(.24, .23, .22), soil=.8, lift=1.5)
TROUSER = dict(base=((.115, .108, .066), (.165, .155, .100)), trim=((.055, .058, .034), (.086, .088, .054)), third=((.030, .030, .029), (.052, .051, .048)), band=((.205, .180, .120), (.265, .238, .165)), mark=(.50, .47, .38), thread=(.27, .25, .17), soil=.75, lift=1.5)
HEM, BELT = .205, 1.045


def shirt_art(d):
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), d.z, twin=True)
    d.stain(0, on_body(1.20), .06, .7)
    d.stain(.10, on_body(1.10), .05, .8)
    d.stain(-.13, on_body(1.15), .04, .7)
    d.stain(.50, on_body(1.30), .10, .7)


def leg_art(d):
    z = d.z
    y = lambda h: h - CUT["LZ"] - CUT["LH"] / 2
    p = np.stack([d.x * 7.5 + d.flip * 3.1, z * 5.2, 0 * z + 2.0], -1).reshape(-1, 3)      # broken field pattern
    q = lumps(p, 21).reshape(z.shape) + .45 * lumps(p * 2.7, 22).reshape(z.shape)
    d.paint("trim", (.16 - q) * .05, 1.0)
    d.paint("accent", (.40 + q + .5 * lumps(p * 1.7 + 9, 23).reshape(z.shape)) * .05, 1.0)
    seam(d, np.abs(d.x - .140), z, twin=True)
    seam(d, np.abs(d.x + .140), z)
    pocket(d, .148, y(.735), .124, .165, pleat=True)
    q = np.abs(z - .905 + .75 * (d.x - .10)) + 9 * (np.abs(d.x - .095) > .042)
    d.groove(q - .0004, .0012, .0016, .8)
    d.stain(.02, y(.62), .05, 1.0)
    d.stain(-.05, y(.36), .06, 1.0)


def number(d):
    art_hull(line=.012, trim=0, bolts=.0040)(d)
    d.text("07", .096, .034, .034, name="decal", v=.8)
    d.paint("decal", np.maximum(np.abs(d.y - .004) - .0022, np.abs(d.x - .096) - .026), .7)


def bandage(M, D, tree, side, k):
    """One turn of tape across the palm. k: 0..3, each lies a little differently."""
    F = {n: np.array(j, float) for n, j in fingers()}
    al = unit(np.mean([F[n][0] for n in F if n != "thumb"], 0) - WR)
    ac = F["f_index"][0] - F["f_pinky"][0]
    ac = unit(ac - al * (ac @ al))
    n = np.cross(al, ac)
    m = vec(side, 1, 1)
    c = WR + al * (.050 + .012 * k)
    tilt = (-.30, .12, .34, -.10)[k % 4]
    dirs = [(ac * math.cos(rad(a)) + n * math.sin(rad(a)) + al * tilt * math.cos(rad(a))) * m for a in range(0, 361, 20)]
    P_, N_ = wrap_path(tree, c * m, dirs, .0010 + .0004 * k, far=.09)
    strap(M, P_, N_, .021, .0016, "wrap", "DEF-hand.L" if side > 0 else "DEF-hand.R", 26)


def build_odil():
    D = Dresser("odil", LOOK, IRIS, {"tank": (SHIRT, dict(weave=.7)), "trouser": (TROUSER, {}), "wrap": (dict(base=((.36, .32, .25), (.50, .455, .37)), thread=(.4, .37, .3), soil=1.0, lift=1.2), dict(weave=1.3))},
                lambda z, t, c: (z == 1) | (np.abs(c[:, 0]) > .45), shoulders=.128, glow=(.75, .30, .02), paint=((.185, .190, .165), (.120, .125, .108)), mark=(.52, .20, .035),
                hide=((.030, .020, .013), (.066, .044, .028), (.180, .115, .070), (.24, .165, .105), (.013, .009, .007)))
    X, B = D.X, "DEF-spine.003"
    hole = NeckLine(D.P, side=.100, back=.080, front=.094, vee=.012, wide=52)
    legs = D.wear("trouser", "Trousers", {"T": lambda d: None, "L": leg_art, "R": leg_art}, None, None, HEM, top=1.050, ease=(.013, .012, .016), k=1.1, crush=1.2, blouse=0, belt=BELT, tuck=True)
    lo = D.wear("tank", "Tank", {"T": shirt_art}, hole, None, None, None, ease=(.0095, .010, .010), k=.55, crush=.8, belt=BELT + .02, blouse=.005, snugto=.158, waist=1.024)
    A, T, LG = D.shape([legs, lo], .40, (.95, 1.46), (.36, .66))
    hem_band(X, lo, "tank", w=.013, th=.0024, which=lambda c: c[2] > 1.16)
    belt(X, T, BELT, .050, .0046, .0052)
    # the old chest plate: front, back, two belly bands, leather straps
    T1f = [(0, 1.335), (.10, 1.385), (.22, 1.428), (.36, 1.434), (.5, 1.402), (.64, 1.434), (.78, 1.428), (.90, 1.385), (1, 1.335)]
    ridge = lambda a, b: .012 * math.exp(-((b - .5) / .10) ** 2) * (1 - .5 * a) + .010 * (math.exp(-((b - .27) / .17) ** 2) + math.exp(-((b - .73) / .17) ** 2)) * math.exp(-((a - .55) / .30) ** 2)
    plate(X, T, (1.17, 1.434), (-60, 60), .0050, .0120, "enamel", B, bev=.0050, step=.017, lip=.007, back=True, T0=[(0, 1.225), (.2, 1.190), (.5, 1.172), (.8, 1.190), (1, 1.225)], T1=T1f, h=ridge, art=number)
    plate(X, T, (1.165, 1.420), (122, 238), .0050, .0120, "enamel", B, bev=.0050, step=.019, lip=.007, back=True, T0=[(0, 1.225), (.2, 1.185), (.5, 1.168), (.8, 1.185), (1, 1.225)], T1=[(0, 1.33), (.12, 1.385), (.26, 1.42), (.5, 1.405), (.74, 1.42), (.88, 1.385), (1, 1.33)],
          h=lambda a, b: .006 * math.exp(-((b - .5) / .12) ** 2), art=art_hull(line=.012, trim=0, bolts=.0040))
    for k, z in enumerate((1.150, 1.103)):
        plate(X, T, (z - .034, z + .030), (-52 + 4 * k, 52 - 4 * k), .0040 - .0012 * k, .0090, "enamel", "DEF-spine.002" if k == 0 else "DEF-spine.001", bev=.0036, step=.018, lip=.005, back=True,
              T0=[(0, z - .012), (.5, z - .034), (1, z - .012)], T1=[(0, z + .040), (.5, z + .024), (1, z + .040)], art=art_hull(line=.008, trim=0, bolts=.0034))
    for s in (1, -1):
        for z, dz in ((1.305, .004), (1.235, .002)):                     # buckled sides
            surf_strap(X, T, [(z, s * 54), (z + dz, s * 75), (z + dz, s * 100), (z, s * 127)], .0050, .026, .0036, "leather", B, 18, art=art_leather)
            f = T.P(z + dz, s * 80) + T.N(z + dz, s * 80) * .0100
            buckle(X, up_frame(f, T.N(z + dz, s * 80)), .032, .030, B)
        tr = tree_with([legs, lo] + D.skins, X)                          # over the shoulders
        P_, N_ = [], []
        for pts, frm in (([(s * .098, -.1, z) for z in (1.385, 1.400, 1.415, 1.430, 1.445)], (0, -1, .15)), ([(s * .096, y, 1.45) for y in (-.052, -.030, -.008, .014, .036)], (0, 0, 1)), ([(s * .098, .1, z) for z in (1.445, 1.430, 1.412, 1.396, 1.380)], (0, 1, .15))):
            a, b = lay_on(tr, pts, .0035, frm)
            P_ += a
            N_ += b
        P_, N_ = lift_off(tr, P_, N_, .0045)
        strap(X, P_, N_, .040, .0052, "leather", "DEF-shoulder.L" if s > 0 else "DEF-shoulder.R", 34, art=art_leather)
        for p, n in ((P_[0] * .55 + P_[1] * .45, N_[0]), (P_[-1] * .55 + P_[-2] * .45, N_[-1])):
            lathe(X, [(.0070, 0), (.0076, .0036), (.0060, .0064), (.001, .0070)], p + n * .0045, n, "gun", B, 14)
    # wrapped fists
    gloves_on(D, "wrap", t0=L_ARM - .105, half=True, thick=.0022, name="Wraps")
    A2 = snug(D.S["arm"], tree_of([g[0] for g in D.garments]), L_ARM - .13, L_ARM + .025)
    tr = tree_of([D.garments[-1][0]])
    for k in range(8):
        t = L_ARM - .100 + .0155 * k
        for s in (1, -1):
            pts = [(t + .0065 * math.sin(rad(u) + .9 * k), u) for u in range(-180, 181, 24)]
            m = vec(s, 1, 1)
            strap(X, [(A2.P(*q) + A2.N(*q) * (.0004 + .0003 * (k % 2))) * m for q in pts], [A2.N(*q) * m for q in pts], .0215, .0016, "wrap", "DEF-forearm.L.001" if s > 0 else "DEF-forearm.R.001", 24)
    for s in (1, -1):
        for k in range(4):
            bandage(X, D, tr, s, k)
    # knee guards
    plate(X, LG, (.418, .560), (-56, 56), .0060, .0095, "enamel", "DEF-shin.L", bev=.0042, step=.017, lip=.006, mirror=True, back=True, T0=[(0, .470), (.25, .430), (.5, .418), (.75, .430), (1, .470)], T1=[(0, .520), (.25, .552), (.5, .560), (.75, .552), (1, .520)],
          h=lambda a, b: .012 * math.exp(-((b - .5) / .24) ** 2) * math.sin(math.pi * min(1, a + .1)), art=art_hull(line=.010, trim=0, bolts=.0036))
    for z in (.445, .530):
        plate(X, LG, (z - .012, z + .012), (-180, 180), .0020, .0032, "leather", "DEF-shin.L" if z < .5 else "DEF-thigh.L", bev=.0010, step=.022, lip=.003, mirror=True, back=True, art=art_leather)
    tr = tree_with([legs, lo] + D.skins, X)
    P_, N_ = lay_on(tr, [(.004, -.1, 1.262), (.004, -.1, 1.250), (.004, -.1, 1.238)], .005, (0, -1, 0))
    neck_cord(D, X, tr, P_[0], "cord", w=.0052, up=((.024, 1.300), (.050, 1.372), (.066, 1.424)), top=1.525)
    whistle(X, P_[0], vec(0, 0, -1), N_[0], B, k=1.35)
    for u in (64, -112):
        pouch(X, on_belt(T, BELT, u, .024, -.046), .064, .092, .034, "DEF-spine")
    radio(X, on_belt(T, BELT, -70, .012, -.030), "DEF-spine")
    work_boots(D.B, D.S, D.mats)
    return D.done(1.82, hair)


hair = None

if __name__ == "__main__":
    finish(build_odil(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
