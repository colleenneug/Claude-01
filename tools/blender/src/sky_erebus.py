# ============================================================================
#  EREBUS III  (id: sky_erebus)
#  Dusty brown sky with a great ringed gas giant hanging overhead.
#  Saves <id>.png (4096 x 2048) and <id>.hdr (2048 x 1024, for lighting)
# ============================================================================
ID = "sky_erebus"
WIDTH = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


POLE = unit(np.array((.40, .52, .76)))                                         # the giant's axis, and its rings' too


def bands(nx, ny, nz):
    """Belts of cloud pulled out by the wind, storms rolling between them."""
    P = (nx, ny, nz)
    p = POLE.astype(F4)
    lat = nx * p[0] + ny * p[1] + nz * p[2]
    w = fbm((nx + p[0] * lat * 4, ny + p[1] * lat * 4, nz + p[2] * lat * 4), 1.6, 5, .55, 3)
    v = fbm((nx + p[0] * lat * 9, ny + p[1] * lat * 9, nz + p[2] * lat * 9), 3.6, 7, .60, 7)
    l = lat + .016 * w + .013 * v * (1 - lat * lat)
    o = np.zeros_like(l)
    b = fbm((l * 2.3, o, o + 2), 1.0, 6, .74, 11)
    f = fbm((l * 13, o + 1, o), 1.0, 4, .66, 13)
    t = np.clip(.5 + .55 * b + .16 * f + .10 * v, 0, 1)
    stops = ((0, (.165, .070, .034)), (.25, (.330, .160, .078)), (.45, (.560, .345, .190)), (.62, (.720, .530, .345)), (.80, (.830, .690, .500)), (1, (.60, .405, .250)))
    col = np.stack([np.interp(t, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], -1).astype(F4)
    # the great storm
    c = unit(np.array((-.30, -.86, -.22)))
    c = c - POLE * (c @ POLE + .33)
    c = unit(c).astype(F4)
    e1 = np.cross(POLE, c).astype(F4)
    dx, dy = nx * e1[0] + ny * e1[1] + nz * e1[2], lat - float(c @ POLE)
    r = np.sqrt((dx / .20) ** 2 + (dy / .085) ** 2) * (nx * c[0] + ny * c[1] + nz * c[2] > 0) + 9.0 * (nx * c[0] + ny * c[1] + nz * c[2] <= 0)
    sw = fbm((np.cos(np.arctan2(dy, dx) + 5 * r) * r, np.sin(np.arctan2(dy, dx) + 5 * r) * r, o), 1.6, 5, .55, 17)
    k = sm(1.12, .80, r)[:, None]
    col = col * (1 - k) + (rgb(.62, .215, .098) * (.80 + .35 * sw)[:, None] + rgb(.25, .20, .12) * sm(.45, .1, r)[:, None]) * k
    col = col * (1 - .35 * (np.exp(-((r - 1.05) / .10) ** 2))[:, None])
    return col, np.zeros_like(l)


def ring(r):
    """Thousands of thin ringlets, with gaps."""
    o = np.zeros_like(r)
    a = fbm((r * 6, o, o), 1.0, 7, .76, 23)
    op = np.clip(.78 + .50 * a, .10, .98) * sm(1.32, 1.42, r) * sm(2.42, 2.36, r)
    op = op * (1 - .92 * np.exp(-((r - 2.02) / .030) ** 4)) * (1 - .75 * np.exp(-((r - 2.27) / .010) ** 4)) * (.42 + .58 * sm(1.52, 1.62, r))
    t = np.clip(.5 + .45 * fbm((r * 3, o + 4, o), 1.0, 5, .7, 27), 0, 1)
    return (rgb(.50, .345, .215) * (1 - t)[:, None] + rgb(1.0, .86, .66) * t[:, None]).astype(F4), op.astype(F4)


def make():
    D = Dome(WIDTH)
    sun = toward(126, 27)

    def base(x, y, z):
        m = np.degrees(np.arccos(np.clip(dots(x, y, z, sun), -1, 1)))
        e = np.maximum(z, 0)
        b_ = np.maximum(-z, 0)
        t, h = np.exp(-e / .30) * np.exp(-b_ / .55), np.exp(-(e + b_ * .6) / .055)
        k = rgb(.105, .064, .040) * (1 - t)[..., None] + rgb(.400, .262, .160) * t[..., None] + rgb(.205, .150, .098) * h[..., None]
        k = k + rgb(1.0, .74, .47) * (.50 * np.exp(-(m / 9) ** 1.0) + .24 * np.exp(-(m / 36) ** 1.3))[..., None]
        return k * (1 - .60 * sm(0, .62, -z))[..., None]
    D.paint(lambda x, y, z, c: base(x, y, z))
    stars(D, 900, 9, .20, lo=.55)
    globe(D, toward(-16, 39), 17.5, bands, sun, air_=(.42, .27, .15), rim=.010, rings=(POLE, 1.30, 2.44, ring), dark=.030, haze=.0)
    log("giant")
    for d, r, s in ((toward(44, 50), 1.35, 3), (toward(-96, 33), .80, 5)):          # two of its moons
        globe(D, d, r, lambda a, b, c_, s=s: (np.clip(.40 + .16 * fbm((a, b, c_), 2.2, 7, .60, s) + .10 * fbm((a, b, c_), 5, 5, .6, s + 1, "billow"), .08, .8)[:, None] * rgb(.92, .84, .74), 0 * a), sun, dark=.010)

    def dusty(x, y, z, c):                                                     # the air in front of it all
        b = base(x, y, z)
        e = np.maximum(z, 0)
        k = np.clip(.13 + .72 * np.exp(-e / .17), 0, 1)
        a = fbm((x * 1.4, y * 1.4, z * 3.4), .9, 8, .56, 41)
        q = fbm((x * 3.0, y * 3.0, z * 11), 1.0, 8, .58, 45)
        n = np.exp(-np.abs(z) / .16)
        k = np.clip(k + .10 * a, 0, 1)[..., None]
        return (c * (1 - k) + b * 1.05 * k) * (1 + .14 * a * (.4 + n) + .15 * q * n)[..., None]
    D.paint(dusty)
    sundisk(D, sun, .36, (1.0, .78, .52), 24.0, ((.9, .022), (4.0, .006)))
    lit = lambda x, y, z: base(x, y, z) * .86 + rgb(.85, .60, .38) * (.35 * np.exp((dots(x, y, z, sun) - 1) * 6) + .035)[..., None]
    veil(D, 7000., lit, 73, 1 / 9000., stretch=(1, .17), turn=35, cover=.32, amount=.55, wisp=1.1, far=70000., lo=2)
    log("dust")
    save_sky(D, ID, OUT_DIR, 1.0, 1.12, (.08, 18, 1.2))


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
