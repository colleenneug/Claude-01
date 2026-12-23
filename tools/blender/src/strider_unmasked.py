# ============================================================================
#  STANDARD STRIDER, HELMET OFF  (id: strider_unmasked)   1.85 m, A-pose
# ============================================================================
ID = "strider_unmasked"
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
LOOK = dict(tone=(.330, .178, .112), warm=(.36, .092, .060), cool=(.170, .090, .076), lip=(.33, .110, .088), age=.30, pores=1.0, hair=(.0165, .0120, .0100), brow=1.0, brow_width=.85, brow_arch=.75, lips=.5, blush=.65,
            hairline=8.2, peak=.4, scalp=1.0, dirt=.16, scars=(([(-4.6, 2.9), (-4.3, 1.9)], .08, .14), ([(-4.1, -.9), (-3.5, -2.2), (-3.3, -3.0)], .105, .20)))
IRIS = ((.030, .046, .052), (.13, .19, .20))


def hair(L, s):
    hair_short(L, s, top=.060, side=.013, part=0, sweep=.55, volume=.009, mess=.30, fringe=.25, back=.040, seed=12, curl=.10, lift=.50, wide=.0140, only=lambda c: not (abs(c[0]) > 5.8 and c[1] < -6.4 and c[2] < 3.6))


def build_strider_unmasked():
    return take_helmet_off(HeadOn(LOOK, IRIS, hair), build_strider)


if __name__ == "__main__":
    finish(build_strider_unmasked(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
