# ============================================================================
#  ORACLE STRIDER, HELMET OFF  (id: oracle_unmasked)   the hacker, 1.80 m
# ============================================================================
ID = "oracle_unmasked"
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
GOLD = (.62, .40, .13)
LOOK = dict(tone=(.150, .072, .043), warm=(.215, .055, .036), cool=(.072, .036, .033), lip=(.200, .066, .056), age=.33, pores=.9, hair=(.0115, .0095, .0090), brow=.9, brow_width=.70, brow_arch=1.25, lips=.75, blush=.55, shine=.8,
            hairline=8.8, peak=.2, scalp=.75,
            ink=(([(2.3, -1.35), (3.4, -1.75), (4.7, -1.45), (5.9, -.55)], .040, GOLD, True), ([(2.7, -1.95), (3.6, -2.25), (4.7, -2.05)], .026, GOLD, True),
                 ([(0, 3.3), (0, 5.6)], .040, GOLD, False), ([(-.55, 4.0), (0, 4.5), (.55, 4.0)], .030, GOLD, False), ([(0, -7.6), (0, -9.6)], .036, GOLD, False)))
IRIS = ((.120, .060, .012), (.52, .30, .070))


def hair(L, s):
    """Tight rows of braids from the hairline over the head to the nape."""
    for i, x in enumerate((-5.8, -4.5, -3.05, -1.55, 0, 1.55, 3.05, 4.5, 5.8)):
        a = abs(x)
        way = [(x * .98, -9.6 + .10 * a * a, 8.7 - .115 * a * a), (x * 1.06, -5.5, 11.6 - .150 * a * a), (x * 1.10, 0, 12.4 - .150 * a * a), (x * 1.0, 5.0, 9.6 - .10 * a * a), (x * .80, 8.2, 4.0), (x * .62, 8.0, -1.5), (x * .50, 6.4, -6.2)]
        pts = []
        for k, c in enumerate(path_points([vec(*w) for w in way], 34)):   # every step lies on the scalp
            p, n = (L.front(x * .98, 8.75 - .078 * a * a) or scalp_spot(L, *c)) if k == 0 else scalp_spot(L, *c)
            pts.append(p + n * (.0012 if k == 0 else .0036))
        pts = [pts[0]] + [(pts[k - 1] + pts[k] * 2 + pts[k + 1]) / 4 for k in range(1, len(pts) - 1)] + [pts[-1]]
        mid = scalp_spot(L, x * 1.10, 0, 12.4 - .13 * a * a)[1]
        hair_braid(L, pts, .0062, 11, seed=20 + i, out=tuple(mid), tail=.012, start=.30)


def build_oracle_unmasked():
    return take_helmet_off(HeadOn(LOOK, IRIS, hair, size=.985, neck=(0, .010, 1.562), brim=(hz(1.60), hz(1.846)), neck_plug=True), build_strider_oracle)


if __name__ == "__main__":
    finish(build_oracle_unmasked(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
