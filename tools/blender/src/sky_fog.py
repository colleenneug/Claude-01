# ============================================================================
#  EARTH, COASTAL FOG  (id: sky_fog)
#  Thick grey sea fog, a pale sun barely showing.
#  Saves <id>.png (4096 x 2048) and <id>.hdr (2048 x 1024, for lighting)
# ============================================================================
ID = "sky_fog"
WIDTH = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    D = Dome(WIDTH)
    sun = toward(30, 27)
    D.sun_ = sun

    def fog(x, y, z):
        m = np.degrees(np.arccos(np.clip(dots(x, y, z, sun), -1, 1)))
        e = np.maximum(z, 0)
        b = .30 + .26 * sm(-.05, .75, z) + .10 * np.exp(-e / .10)
        k = rgb(.86, .945, 1.0) * b[..., None]
        k = k + rgb(1.0, .93, .80) * (.34 * np.exp(-(m / 17) ** 1.3) + .24 * np.exp(-(m / 48) ** 1.6))[..., None]
        return k * (1 - .42 * sm(0, .8, -z))[..., None]

    def go(x, y, z, c=None):
        k = fog(x, y, z)
        a = fbm((x * 1.0, y * 1.0, z * 2.6), .75, 7, .52, 21)                    # banks of thicker and thinner fog, one behind another
        b = fbm((x * 1.6, y * 1.6, z * 5.2), 1.15, 8, .56, 27)
        q = fbm((x * 2.6 + .3 * a, y * 2.6, z * 10.0 + .4 * b), 1.6, 7, .58, 31)
        near = np.exp(-(np.abs(z + .02) / .30) ** 1.4)
        return k * (1 + .115 * a + .085 * b * (.5 + near) + .070 * q * near)[..., None]
    D.paint(go)
    log("fog")
    # the sun: a pale coin, eaten at by drifting fog
    def coin(x, y, z, c):
        m = np.degrees(np.arccos(np.clip(dots(x, y, z, sun), -1, 1)))
        t = np.clip(.80 + .70 * fbm((x * 1.0, y * 1.0, z * 2.4), 6.0, 6, .56, 41) + .25 * fbm((x, y, z * 3.0), 2.4, 4, .5, 43), .10, 1.15)
        d = sm(.86, .76, m) * (1.5 * t) + .16 * np.exp(-(m / 1.25) ** 1.2) * t + .16 * np.exp(-m / 5.0)
        return c + rgb(1.0, .965, .88) * d[..., None]
    D.paint(coin)
    log("sun")
    # torn low cloud sliding past in front, close enough to see it is fog
    c = Clouds(sun, 70., 330., 2600., cover=.55, lumps=9, seed=23, soft=True, flat=.45, thick=.0026, erode=.80, tall=.5)
    c.draw(D, sun, rgb(1.0, .95, .86) * .95, rgb(.44, .49, .53), rgb(.26, .29, .31), lambda x, y, z: go(x, y, z), 900., 64, detail=170., powder=.2, eye=6., lo=.2,
           mask=lambda px, py: 1 - .85 * np.exp(-(np.hypot(px - 95, py - 165) / 150) ** 2))
    log("banks")
    save_sky(D, ID, OUT_DIR, .94, .92, (.04, 20, .85))


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
