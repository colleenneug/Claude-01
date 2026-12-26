# ============================================================================
#  BULWARK STRIDER, HELMET OFF  (id: bulwark_unmasked)   the tank, 2.04 m
# ============================================================================
ID = "bulwark_unmasked"
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
LOOK = dict(tone=(.360, .200, .125), warm=(.40, .105, .068), cool=(.185, .100, .082), lip=(.34, .115, .092), age=.52, pores=1.35, hair=(.0150, .0115, .0100), brow=1.15, brow_width=1.05, brow_arch=.45, lips=.40, blush=.75,
            stubble=.75, scalp=.85, beard=.9, beard_line=-.55, hairline=8.6, peak=.3, dirt=.28, shine=.4,
            scars=(([(-1.4, -.6), (.2, -.9), (1.5, -.5)], .10, .26), ([(2.4, 4.6), (3.1, 2.6), (3.4, 1.9)], .11, .26), ([(3.6, -.8), (4.3, -2.4)], .09, .22)))
IRIS = ((.030, .020, .010), (.150, .090, .036))


def hair(L, s):
    """Shaved sides, the long top tied up in a knot at the crown."""
    top = lambda c: c[2] > 5.0 and abs(c[0]) < 5.2 + .18 * c[2]
    G, n = hair_tied(L, s, (0, 5.0, 9.5), volume=.0062, loose=.05, wisps=0, only=top)
    soft_front(L, s)
    hair_bun(L, G, n, .027, seed=5)
    side = lambda c: not (c[2] > 5.6 and abs(c[0]) < 4.6 + .18 * c[2])                # runs on a little under the long hair
    hair_crop(L, s, ln=.0046, gap=.0033, wide=.0030, curl=.18, stand=.75, only=side)
    L.both = False                                                       # the long top is seen from outside only
    hair_beard(L, s, ln=.020, gap=.0046, wide=.0086, mess=.13, mat=2)


def build_bulwark_unmasked():
    return take_helmet_off(HeadOn(LOOK, IRIS, hair, size=.95, neck=(0, .006, 1.532), opening=.22, wide=True), build_strider_bulwark)


if __name__ == "__main__":
    finish(build_bulwark_unmasked(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
