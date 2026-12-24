# ============================================================================
#  EARTH, NIGHT OF THE INVASION  (id: sky_invasion)
#  Night full of smoke, the city burning below, alien ships lit by its fires.
#  Saves <id>.png (4096 x 2048) and <id>.hdr (2048 x 1024, for lighting)
# ============================================================================
ID = "sky_invasion"
WIDTH = int(os.environ.get("MODEL_TEX", 4096))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


FIRE = rgb(1.0, .30, .055)


def night(D):
    """Dark sky, and the light of the burning city climbing up into it from all round."""
    def go(x, y, z, c):
        o = np.zeros_like(x)
        e = np.maximum(z, 0)
        k = rgb(.0050, .0085, .0190) * (.75 + .5 * np.exp(-e * 3))[..., None]
        town = .55 + .55 * fbm((x, y, o), 1.3, 3, .5, 3)                          # it burns more in some quarters
        town = np.clip(town, .10, 1.6)
        up = .30 * np.exp(-e / .055) + .075 * np.exp(-e / .22) + .010 * np.exp(-e / .7)
        k = k + FIRE * (up * town)[..., None]
        b = np.maximum(-z, 0)
        s = .5 + .5 * np.clip(fbm((x * 2, y * 2, z * 5), 1.2, 7, .58, 5), -1, 1)       # smoke below, lit through
        low = FIRE * (.30 * town * np.exp(-b / .20) * (.40 + 1.1 * s))[..., None] + rgb(.020, .0085, .0045) * (1 - sm(0, .9, b))[..., None]
        return np.where(z[..., None] >= 0, k, low)
    D.paint(go)


def fleet(D):
    """Ships over the city: one enormous, some near, many far."""
    out = []
    sc = studio("Fleet")
    e = warship(7.0, heart=55.0)
    w = bpy.data.worlds.new("Burning")
    w.use_nodes = True
    N = Nodes(w.node_tree)
    x, y, z = N.xyz(N.n("ShaderNodeTexCoord").outputs["Generated"])
    lit = N.mix(N.step(.10, -.35, z), (.0045, .0075, .016), (1.9, .52, .085))         # everything below burns
    lit = N.mix(N.mul(N.step(-.05, -.6, z), N.step(.48, .60, N.noise(2.2, 4, .6, N.n("ShaderNodeTexCoord").outputs["Generated"]))), lit, (6.5, 2.1, .38))
    N.put(w.node_tree.nodes["Background"].inputs[0], lit)
    sc.world = w
    moon = bpy.data.lights.new("Moon", "SUN")
    moon.color, moon.energy, moon.angle = (.55, .70, 1.0), .16, rad(2)
    m = bpy.data.objects.new("Moon", moon)
    m.rotation_euler = Vector(W3(toward(-70, 40))).to_track_quat("Z", "Y").to_euler()
    sc.collection.objects.link(m)
    g = np.random.default_rng(4)
    jobs = [(14, 40, 62, 152, .10, 8, 7), (-62, 21, 23, 118, .34, 3, -6), (96, 26, 27, 236, .30, 5, 9), (-128, 34, 30, 60, .26, -4, 6), (171, 19, 18, 12, .42, 2, 4), (52, 11.5, 9, 205, .60, 0, 5), (-24, 9.5, 7, 160, .66, 0, -4),
            (-95, 8.5, 6, 95, .68, 0, 4), (132, 9, 7.5, 280, .64, 0, 3)]
    jobs += [(g.uniform(-180, 180), g.uniform(5, 15), g.uniform(1.3, 3.4), g.uniform(0, 360), g.uniform(.66, .82), 0, g.uniform(-8, 8)) for _ in range(26)]
    for az, el, wd, head, hz, pitch, roll in sorted(jobs, key=lambda j: j[2]):
        put_ship(e, az, el, 24 / (2 * math.tan(rad(wd / 2))), head, 1.0, pitch, roll)
        m = max(wd * .75, 1.2)
        a0, a1 = az - m / max(.35, math.cos(rad(min(el + wd * .5, 80)))), az + m / max(.35, math.cos(rad(min(el + wd * .5, 80))))
        el1 = min(el + m * .85, 89.5)
        if a0 < -180 or a1 > 180:                                              # over the seam: photograph it in front, then move it
            continue
        set_in(D, shoot(D, sc, a0, a1, max(el - m * .8, -5), el1, 40 if wd > 12 else 24), hz)
        out.append((az, el, wd))
    return out


def make():
    D = Dome(WIDTH)
    night(D)
    stars(D, 5200, 3, .55, lo=.05)
    log("night")
    fleet(D)
    log("ships")
    D.ambient = rgb(.004, .006, .012)

    def fires(px, py, h):
        o = np.zeros_like(px)
        r = np.hypot(px, py)
        hot = sm(.05, .95, fbm((px / 5200., py / 5200., o), 1.0, 4, .55, 9)) * 1.25 + .10
        return FIRE * (hot * (.30 + .85 * sm(500, 5000, r)))[:, None] * .95
    air_ = lambda x, y, z: FIRE * (.055 + .22 * np.exp(-np.maximum(z, 0) / .06))[:, None] + rgb(.004, .005, .009)
    c = Clouds(toward(-70, 40), 480., 2100., 15000., cover=.60, lumps=6, seed=77, soft=False, flat=.22, thick=.016, erode=.55, tall=.4)
    c.draw(D, toward(-70, 40), rgb(.010, .014, .022), rgb(.0035, .0050, .0095), rgb(.020, .008, .003), air_, 11000., 90, fire=fires, detail=900., powder=.3,
           mask=lambda px, py: .35 + .65 * sm(200., 2600., np.hypot(px - 700, py - 1900)))
    log("smoke cloud")
    g = np.random.default_rng(12)
    for i in range(17):                                                        # columns of smoke from the biggest fires
        az = -180 + 360 * (i + g.uniform(.15, .85)) / 17
        d = g.uniform(1500, 5200)
        plume(D, az, d, g.uniform(900, 2100), g.uniform(45, 120), g.uniform(350, 1500), rgb(.0085, .0075, .0080), FIRE * g.uniform(1.1, 2.6), 100 + i, 1.5, haze=min(.62, d / 9500), air_=FIRE * .10)
    log("columns")
    n = 420                                                                    # sparks carried up
    v = np.stack([toward(g.uniform(-180, 180), abs(g.normal(0, 13)) - 1) for _ in range(n)])
    D.spots(v, FIRE[None] * (g.uniform(size=(n, 1)) ** 3 * 2.4 + .15).astype(F4), g.uniform(.45, .95, n) * D.w / 4096)
    save_sky(D, ID, OUT_DIR, 3.0, 1.08, (.10, 16, .35))


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
