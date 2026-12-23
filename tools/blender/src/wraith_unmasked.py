# ============================================================================
#  WRAITH STRIDER, HELMET OFF  (id: wraith_unmasked)   the scout, 1.83 m
# ============================================================================
ID = "wraith_unmasked"
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
LOOK = dict(tone=(.560, .355, .255), warm=(.44, .125, .092), cool=(.255, .160, .150), lip=(.42, .150, .130), age=.27, pores=.95, hair=(.0110, .0098, .0105), brow=.95, brow_width=.78, brow_arch=.85, lips=.5, blush=.5,
            hairline=8.2, peak=.5, dirt=.22, warpaint=((.016, .015, .017), .80, 1.20, .95), scars=(([(-2.2, 3.6), (-2.7, 1.9)], .09, .20), ([(-3.0, -1.1), (-3.3, -3.3), (-3.2, -4.4)], .10, .22)))
IRIS = ((.060, .085, .075), (.27, .36, .31))


def hair(L, s):
    """Long on top and loose over the brow, tied back behind."""
    hair_short(L, s, top=.082, side=.034, part=-1.8, sweep=.85, volume=.007, mess=.26, fringe=.55, back=.045, seed=9, curl=.16, wide=.0150, hug=.80)


def build_wraith_unmasked():
    return take_helmet_off(HeadOn(LOOK, IRIS, hair, size=.975, neck=(0, .008, 1.560), brim=(hz(1.60), hz(1.843))), build_strider_wraith)


if __name__ == "__main__":
    finish(build_wraith_unmasked(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
