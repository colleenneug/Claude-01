# ============================================================================
#  GLACIUS  (id: sky_glacius)
#  Pale blue sky, thin high clouds, two small suns, aurora.
#  Saves <id>.png (4096 x 2048) and <id>.hdr (2048 x 1024, for lighting)
# ============================================================================
ID = "sky_glacius"
WIDTH = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    D = Dome(WIDTH)
    sun, twin = toward(38, 15), toward(49.5, 19.5)
    air(D, sun, 17.0, rayleigh=(6.6e-6, 14.5e-6, 29e-6), mie=3.0e-6, dust=(.92, .97, 1.0), low=.80, size=.62)
    log("air")
    # colder and paler near the ground: ice needles hang in the air
    def rime(x, y, z, c):
        k = (.42 * np.exp(-np.abs(z) / .10))[..., None]
        return c * (1 - k) + rgb(.80, .92, 1.0) * c.mean(-1, keepdims=True) * 1.12 * k
    D.paint(rime)
    sundisk(D, twin, .40, D.sunlight * rgb(.80, .92, 1.10) / 20, 700.0, ((.7, .0035), (4.0, .0006)))

    def rings(x, y, z, c):                                                     # ice halo, with a mock sun each side
        m = np.degrees(np.arccos(np.clip(dots(x, y, z, sun), -1, 1)))
        h = np.where(m > 21.6, np.exp(-(m - 21.6) / 2.6), np.exp(-((m - 21.6) / .35) ** 2))
        red = np.exp(-((m - 21.7) / .5) ** 2)
        dog = np.exp(-((z - sun[2]) / .018) ** 2) * np.exp(-((m - 23.2) / 1.2) ** 2)
        return c + D.sunlight * (.0060 * h * (z > 0))[..., None] + rgb(1.0, .62, .38) * D.sunlight * (.0045 * red + .055 * dog)[..., None] * (z > 0)[..., None]
    D.paint(rings)
    aurora(D, 3, ((.10, 1.0, .52), (.08, .62, 1.0), (.60, .22, .95)), 1.75, width=.040, bands=2, lo=3, where=lambda x, y, z: .22 + .78 * sm(.45, -.35, dots(x, y, z, sun)))
    log("aurora")
    near = lambda x, y, z: D.sunlight * (.060 + .22 * np.exp((dots(x, y, z, sun) - 1) * 9))[..., None] + D.ambient * .55
    veil(D, 8200., near, 13, 1 / 9500., stretch=(1, .16), turn=-28, cover=.10, amount=.52, wisp=1.3)
    veil(D, 6100., near, 23, 1 / 6000., stretch=(1, .30), turn=12, cover=-.05, amount=.42, wisp=.8)
    log("ice cloud")
    save_sky(D, ID, OUT_DIR, .50, 1.05, (.06, 14, 5.0))


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
