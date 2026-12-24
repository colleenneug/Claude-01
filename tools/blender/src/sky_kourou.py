# ============================================================================
#  EARTH, KOUROU DAY  (id: sky_kourou)
#  Bright tropical sky, tall white clouds, a faint alien ship far away.
#  Saves <id>.png (4096 x 2048) and <id>.hdr (2048 x 1024, for lighting)
# ============================================================================
ID = "sky_kourou"
WIDTH = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    D = Dome(WIDTH)
    sun = toward(62, 48)
    air(D, sun, 20.0, mie=5.5e-6, low=.62)
    log("air")
    set_in(D, invader(D, -2, 22, 33, 222, glow=.8, heart=1.2), .46)
    veil(D, 9500., lambda x, y, z: D.sunlight * .165 + D.ambient * .5, 3, 1 / 12000., cover=.36, amount=.45)
    log("high cloud")
    c = Clouds(sun, 850., 6200., 27000., cover=.40, lumps=9, seed=41, tall=.9, flat=.05, thick=.030)
    log("clouds built")
    c.draw(D, sun, D.sunlight * .92, D.ambient * 1.35 + rgb(.02, .04, .08), rgb(.10, .13, .12) * D.sunlight.mean() * .32, D.sky, 52000., 96, mask=lambda px, py: sm(2200., 8500., np.hypot(px, py)), wind=(3000., 5200.))
    log("clouds")
    save_sky(D, ID, OUT_DIR, .40, 1.10, (.05, 14, 6.0))


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
