# ============================================================================
#  KARRASH  (id: sky_karrash)
#  Hazy orange sky, heat shimmer, a huge red sun low on the horizon.
#  Saves <id>.png (4096 x 2048) and <id>.hdr (2048 x 1024, for lighting)
# ============================================================================
ID = "sky_karrash"
WIDTH = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    D = Dome(WIDTH)
    sun = toward(-14, 9.0)
    size = 12.0

    def wave(yaw, el):
        """Hot air over the plain bends the light: slow swells high up, quick slices near the ground."""
        o = np.zeros_like(yaw)
        k = np.exp(-np.maximum(el, 0) / 4.2)
        a = fbm((yaw / 9, el * 1.5, o), 1.0, 4, .55, 3)
        b = fbm((yaw / 30, el * 5.5, o + 4), 1.0, 3, .55, 5)
        return (.55 * k * k * b + .18 * k * a), (.30 * k * a + .10 * k * b)

    def base(x, y, z):
        m = np.degrees(np.arccos(np.clip(dots(x, y, z, sun), -1, 1)))
        e = np.maximum(z, 0)
        t = np.exp(-e / .20) * np.exp(-np.maximum(-z, 0) / .45)
        k = rgb(.200, .046, .014) * (1 - t)[..., None] + rgb(.80, .235, .048) * t[..., None]
        k = k + rgb(1.0, .33, .070) * (.40 * np.exp(-np.abs(z) / .040) * (.45 + .55 * np.exp(-(m / 70) ** 2)))[..., None]
        k = k + rgb(1.15, .30, .045) * (.30 * np.exp(-(np.maximum(m - 9, 0) / 11) ** 1.1) + .30 * np.exp(-(m / 50) ** 1.4))[..., None]
        return k * (1 - .62 * sm(0, .62, -z))[..., None]

    def go(x, y, z, c):
        k = base(x, y, z)
        o = np.zeros_like(x)
        el, yw = np.degrees(np.arcsin(z)), np.degrees(np.arctan2(x, y))
        u, v = wave(yw, el)
        e2 = el + v * 1.6
        cx, cy = np.cos(np.radians(yw + u)), np.sin(np.radians(yw + u))
        d1 = fbm((cx * 1.2, cy * 1.2, e2 / 7.5), 1.0, 8, .55, 11)                # sheets of dust, one over another
        d2 = fbm((cx * 2.4, cy * 2.4, e2 / 2.4), 1.0, 8, .58, 15)
        d3 = fbm((cx * 1.6, cy * 1.6, e2 / 26), .9, 7, .54, 19)
        n = np.exp(-np.abs(el - 2) / 11)
        k = k * (1 + .17 * d1 * (.35 + n) + .13 * d2 * n + .12 * d3)[..., None]
        dark = sm(.25, 1.15, d2 + .4 * d1) * np.exp(-((el - 3.2) / 3.4) ** 2)
        return k * (1 - .42 * dark)[..., None] + rgb(.30, .075, .020) * (.30 * dark)[..., None]
    D.paint(go)
    log("dust")

    def star(x, y, z, c):
        el, yw = np.degrees(np.arcsin(z)), np.degrees(np.arctan2(x, y))
        u, v = wave(yw, el)
        e, a = np.radians(el + v), np.radians(yw + u)
        X, Y, Z = np.cos(e) * np.sin(a), np.cos(e) * np.cos(a), np.sin(e)
        m = np.degrees(np.arccos(np.clip(dots(X, Y, Z, sun), -1, 1)))
        disc = sm(size * 1.012, size * .988, m)
        limb = np.sqrt(np.clip(1 - (m / size) ** 2, 0, 1))
        # its face: boiling grains, a few dark spots
        g = fbm((X, Y, Z), 13, 5, .60, 31)
        sp = sm(.80, 1.10, fbm((X, Y, Z), 6.0, 5, .55, 35)) * sm(.25, .6, limb)
        face = (rgb(2.3, .235, .022) * (limb ** .75)[..., None] + rgb(1.25, .060, .010) * (1 - limb ** .75)[..., None]) * (1 + .13 * g)[..., None] * (1 - .62 * sp)[..., None]
        thick = np.exp(-np.maximum(el, 0) / 2.1)                                # it drowns in the dust near the ground
        bars = sm(.10, 1.0, fbm((np.radians(yw) * 1.5, el / 1.25 + v, np.zeros_like(x)), 1.0, 5, .5, 37)) * np.exp(-((el - 2.6) / 3.2) ** 2)
        k = disc * (1 - .80 * thick) * (1 - .55 * bars) * (z > -.01)
        return c * (1 - k)[..., None] + face * k[..., None]
    D.paint(star)
    log("sun")
    hot = lambda x, y, z: base(x, y, z) * .62 + rgb(.95, .26, .050) * (.55 * np.exp((dots(x, y, z, sun) - 1) * 5))[..., None]
    veil(D, 5200., hot, 53, 1 / 9000., stretch=(1, .13), turn=64, cover=.34, amount=.62, wisp=.9, far=60000., lo=3)
    veil(D, 3300., lambda x, y, z: base(x, y, z) * .50, 63, 1 / 5200., stretch=(1, .22), turn=70, cover=.20, amount=.50, wisp=.8, far=42000., lo=2)
    log("thin cloud")
    save_sky(D, ID, OUT_DIR, .50, 1.12, (.10, 30, 1.6))


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
