# ============================================================================
#  SPACE AROUND THE CRADLE  (id: sky_cradle)
#  Deep space: violet and teal nebula, dense stars, a blue world below.
#  Saves <id>.png (4096 x 2048) and <id>.hdr (2048 x 1024, for lighting)
# ============================================================================
ID = "sky_cradle"
WIDTH = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def nebula(D):
    """Gas in seven sheets, one behind the other, with dark dust in front of the light."""
    heart, second = toward(-38, 24), toward(118, 34)
    belt = unit(np.array((.42, -.30, .86)))

    def go(x, y, z, c):
        P = (x, y, z)
        col, T = np.zeros(x.shape + (3,), F4), np.ones(x.shape, F4)
        zone = fbm(P, .62, 3, .5, 40)                                          # which colour rules where
        path = np.exp(-(dots(x, y, z, belt) / .42) ** 2)
        h1, h2 = np.exp((dots(x, y, z, heart) - 1) * 7.5), np.exp((dots(x, y, z, second) - 1) * 9)
        room = np.clip(.40 + .95 * path * (.60 + .6 * fbm(P, .9, 3, .5, 44)) + .85 * h1 + .60 * h2, .10, 1.7)
        for k in range(7):
            s = 1 + .13 * k
            w = [fbm((x * s + 1.7 * k, y * s, z * s), .80, 4, .50, 50 + 3 * i + k % 3) for i in range(3)]
            q = tuple(p * s + .30 * v + .9 * k for p, v in zip(P, w))
            a = fbm(q, 1.15, 8, .56, 60 + k)
            r = fbm(q, 1.9, 6, .54, 70 + k, "ridge")
            d = np.clip((.60 * a + .42 * r - .18) * 1.25 + .80 * (room - .62), 0, 1.7)
            hue = np.clip(.5 + .85 * zone + .45 * w[0] + .05 * (k - 3), 0, 1)
            teal, violet, rose = rgb(.030, .42, .46), rgb(.26, .070, .66), rgb(.86, .16, .40)
            e = teal * (1 - hue)[..., None] + violet * hue[..., None]
            e = e + (rose - e) * (sm(.75, 1.35, d) * .55 * sm(.25, .75, hue))[..., None]
            e = e + (rgb(.75, .90, 1.0) - e) * (sm(1.05, 1.7, d) * .60)[..., None]
            dust = sm(.12, .85, fbm(q, 1.35, 7, .57, 80 + k) + .35 * r - .10) * room
            col += (T * d ** 1.9 * .165)[..., None] * e
            T = T * np.exp(-dust * .62)
        glow = rgb(.95, .55, .85) * (h1 ** 3.2 * .16)[..., None] + rgb(.35, .85, .95) * (h2 ** 3.0 * .09)[..., None]
        return c * (T ** .8)[..., None] + col + glow * T[..., None] + rgb(.0016, .0019, .0034)
    D.paint(go)


def sea_world(nx, ny, nz):
    """Blue world: deep seas, a few brown-green lands, whirling white weather."""
    P = (nx, ny, nz)
    lat = ny * .30 + nz * .95
    land = -.12 + fbm(P, 1.05, 9, .56, 5) + .20 * fbm(P, 4.0, 5, .55, 9)
    k = sm(.30, .36, land)
    shelf = sm(.10, .34, land)
    sea = rgb(.0035, .022, .085) * (1 - shelf)[:, None] + rgb(.012, .125, .205) * shelf[:, None]
    dry = sm(-.3, .5, fbm(P, 1.7, 5, .5, 12))
    ground = rgb(.050, .085, .030) * (1 - dry)[:, None] + rgb(.235, .165, .085) * dry[:, None]
    ground = ground * (.7 + .5 * np.clip(fbm(P, 9, 6, .6, 14), -.6, .8))[:, None]
    ice = sm(.80, .87, np.abs(lat) + .05 * fbm(P, 5, 5, .55, 17))
    col = sea * (1 - k)[:, None] + ground * k[:, None]
    col = col * (1 - ice)[:, None] + rgb(.72, .80, .86) * ice[:, None]
    w = [fbm((nx, ny, nz * 2.0), 1.6, 5, .55, 20 + i) for i in range(3)]
    q = (nx + .16 * w[0], ny + .16 * w[1], (nz + .09 * w[2]) * 2.1)
    cl = fbm(q, 3.4, 9, .62, 25) + .45 * fbm(q, 1.3, 4, .5, 28) + .22 * np.cos(lat * 11)
    c1 = sm(.24, 1.05, cl)
    sh = sm(.24, 1.05, fbm((q[0] + .010, q[1] + .010, q[2]), 3.4, 7, .62, 25) + .45 * fbm(q, 1.3, 4, .5, 28) + .22 * np.cos(lat * 11))
    col = col * (1 - .45 * sh)[:, None]
    col = col * (1 - c1 * .94)[:, None] + rgb(.86, .89, .93) * (c1 * .94)[:, None]
    return col * .42, (1 - k) * (1 - c1) * (1 - ice) * .5


def make():
    D = Dome(WIDTH)
    belt = unit(np.array((.42, -.30, .86)))
    stars(D, 30000, 5, .42)
    stars(D, 42000, 6, .26, band=belt)
    log("far stars")
    nebula(D)
    log("nebula")
    stars(D, 9000, 7, .85, spikes=60)
    g = np.random.default_rng(8)                                               # a young cluster in the bright heart
    v = toward(-38, 24) + g.normal(0, .055, (240, 3)) * g.uniform(.2, 1.6, (240, 1))
    v = v / np.linalg.norm(v, axis=1, keepdims=True)
    D.spots(v.astype(F4), (warm(g.uniform(9000, 20000, 240)) * (.10 * g.uniform(size=(240, 1)) ** -.6)).astype(F4), g.uniform(.5, 1.0, 240) * D.w / 4096)
    log("stars")
    sun = toward(142, 21)
    globe(D, toward(18, -66), 57.0, sea_world, sun, air_=(.16, .46, 1.15), rim=.012)
    log("world")
    sundisk(D, sun, .34, (1.0, .95, .88), 60.0, ((.5, .030), (3.0, .0022), (14.0, .00025)))
    save_sky(D, ID, OUT_DIR, 1.65, 1.12, (.07, 12, 1.2))


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
