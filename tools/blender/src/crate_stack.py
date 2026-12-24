# ============================================================================
#  CRATE STACK  (id: crate_stack)   supply crates on a pallet, about 1.7 m tall
#  Six cases of different makes with stencilled labels, held by ratchet straps.
#  Bone: root
# ============================================================================
ID = "crate_stack"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def label(d, side):
    """Shipping label or this-way-up arrows in the right-hand third; returns the share of the plate it took."""
    r = .36
    x, y = d.w * (.5 - r / 2) * .97, .06 * d.t
    k = min(r * d.w * .88 / .17, d.t * .66 / .12)
    if side == 0:
        d.paint("decal", d.box(x, y, .17 * k, .12 * k), 1.0)
        for i in range(12):
            d.paint("cut", d.box(x - .060 * k + .0105 * i * k, y - .030 * k, (.002 + .003 * ((i * 7) % 3 == 0)) * k, .034 * k), .95)
        for i in range(3):
            d.paint("cut", d.box(x - .012 * k, y + (.040 - .016 * i) * k, (.11 - .02 * i) * k, .006 * k), .9)
        return r
    if side == 1:
        for s in (-1, 1):                                                     # this way up
            for a in (-1, 1):
                d.paint("decal", d.box(x + s * .045 * k + a * .012 * k, y + .032 * k, .008 * k, .040 * k, a * 40), 1.0)
            d.paint("decal", d.box(x + s * .045 * k, y + .005 * k, .008 * k, .070 * k), 1.0)
        d.paint("decal", d.box(x, y - .040 * k, .15 * k, .007 * k), 1.0)
        return r
    return 0.0


def pallet(M, S):
    for f in (-.50, -.25, 0, .25, .50):
        cube(M, 0, f, .125, 1.36, .13, .024, "blue", .004)
    for x in (-.60, 0, .60):
        cube(M, x, 0, .065, .10, 1.10, .095, "blue", .008)
        for f in (-.50, -.25, 0, .25, .50):
            bolts_on(M, [(x + a, f, .137) for a in (-.028, .028)], Z_, .009, .005)
    for x in (-.64, 0, .64):
        cube(M, x, 0, .010, .12, 1.12, .020, "steel", .004)
    for f in (-.565, .565):
        cube(M, 0, f, .10, 1.38, .022, .060, "yellow_", .004)


def stack(M, S):
    crate(M, S, (-.33, .02, .138), .66, .98, .56, 0, "enamel", [("CRADLE 04", -.15, .1, .085), ("DRY STORES", -.15, -.42, .045)], True, art=label, seed=1)
    crate(M, S, (.345, .02, .138), .64, .98, .46, 0, "olive_", [("DIV 12", -.18, .15, .095), ("88 KG", -.18, -.45, .050)], art=label, seed=2)
    crate(M, S, (-.37, .10, .712), .54, .70, .42, 3, "blue", [("WATER", -.12, .1, .080), ("POTABLE", -.12, -.42, .040)], art=label, seed=3)
    crate(M, S, (.33, .00, .612), .60, .80, .40, -4, "red_", [("MEDICAL", .30, .05, .052)], seed=4, art=lambda d, s: (d.paint("decal", np.minimum(d.box(-.38 * d.w, 0, .080 * K, .026 * K), d.box(-.38 * d.w, 0, .026 * K, .080 * K)), 1.0) if s == 0 else None))
    crate(M, S, (.27, .05, 1.026), .56, .62, .34, 5, "enamel", [("FILTERS", -.10, .1, .065), ("LOT 88", -.10, -.42, .036)], art=label, seed=5)
    crate(M, S, (-.40, .06, 1.146), .44, .46, .30, -9, "yellow_", [("CELLS", 0, .1, .062), ("6.8 CSE", 0, -.42, .034)], seed=6)
    # ratchet straps: over the top and down to the pallet
    webbing(M, [(-.595, .522, .16), (-.595, .522, .702), (-.595, .462, .716), (-.595, .456, 1.134), (-.595, .30, 1.150), (-.595, -.22, 1.150), (-.595, -.248, 1.134), (-.595, -.262, .716), (-.595, -.482, .702), (-.595, -.482, .16)], .045, X_)
    webbing(M, [(.58, .515, .16), (.58, .515, .602), (.58, .412, .616), (.58, .404, 1.02), (.50, .35, 1.030), (.49, .35, 1.372), (.49, -.24, 1.376), (.50, -.27, 1.03), (.58, -.41, 1.016), (.58, -.412, .616), (.58, -.475, .602), (.58, -.475, .16)], .045, X_)
    for x, f, z in ((-.595, .472, .93), (.58, .528, .37)):                       # ratchets
        cube(M, x, f + .012, z, .062, .022, .110, "steel", .005)
        for s in (-1, 1):
            cube(M, x + s * .032, f + .026, z, .006, .046, .120, "steel", .002)
        turnpart(M, [(.011, -.036), (.011, .036)], (x, f + .034, z), X_, "steel", 10)
        turnpart(M, [(.009, -.036), (.009, .036)], (x, f + .036, z + .048), X_, "red_", 10)
        webbing(M, [(x, f + .042, z - .04), (x + .01, f + .050, z - .14), (x + .02, f + .035, z - .24)], .045, X_)
    # clipboard on the front case, a loose tool bag strap, a cup left on top
    pan(M, S, -.13, .528, .50, .15, .21, "paper", lambda d: (d.text("LOAD 7", 0, .075 * K, .020 * K, 0, "decal"), [d.paint("decal", d.box(-.01 * K, (.050 - .016 * i) * K, .11 * K, .003 * K), .6) for i in range(8)]), .004, bev=.0008, tilt=4)
    mug(M, (.36, .22, 1.374), "white_", yaw=40)
    coil(M, (-.42, .02, 1.450), .115, .011, 4, "hose")


def webbing(M, pts, w, across, th=.0035):
    P = fillet([g3(*p) for p in pts], .025 * K)
    rows = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        n = unit(np.cross(unit(b - a), across))
        rows.append([p + across * u * w / 2 * K + n * v * th / 2 * K for u, v in ((-1, -1), (-.33, -1), (.33, -1), (1, -1), (1, 1), (.33, 1), (-.33, 1), (-1, 1))])
    grid_tube(M, rows, "strap", RT)


def build_crate_stack():
    paints = {**CRADLE_PAINT, "white_": ((.62, .60, .55), (.50, .49, .45)), "olive_": ((.150, .165, .095), (.105, .120, .066))}
    return build_place("Crate Stack", 1.05, {"crates_low": lambda M, S: (pallet(M, S), stack(M, S))}, res=1500, use=("paper",), paints=paints, cloths=dict(strap=((.62, .22, .030), (.76, .32, .050))), **{**CRADLE, "wear": .020, "mark": (.050, .055, .062)})


if __name__ == "__main__":
    finish(build_crate_stack(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
