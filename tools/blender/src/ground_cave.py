# ============================================================================
#  GREAT CAVE ROCK  (id: ground_cave)   3 x 3 m, repeats
#  Dark wet rock, water in the hollows, tiny glowing violet crystals in the seams.
#  Saves <id>_color, _roughness, _normal (2048) and also _ao, _height, _glow
# ============================================================================
ID = "ground_cave"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def make():
    t = Tile(3.0, TEX, 71)
    g = t.g
    T = t.T
    # broken bedrock: tilted faces at three sizes, softened by water
    H = .040 * t.noise(.55, 3, .5, 1)
    seams = np.zeros_like(t.H)
    for k, (sp, sl, wb) in enumerate(((.42, .16, .060), (.17, .15, .028), (.070, .13, .012))):
        P = t.spread(sp, 6000, 10 + k)
        who, e, ox, oy = t.cells(P, sp * 3.0, wb * t.noise(3 / sp * .42, 4, .58, 20 + k), wb * t.noise(3 / sp * .42, 4, .58, 25 + k))
        a, b, c = g.normal(0, sl, len(P)), g.normal(0, sl, len(P)), g.normal(0, sp * .055, len(P))
        z = a[who] * ox + b[who] * oy + c[who]
        z = np.clip(z, -sp * .11, sp * .11)
        z = z * (1 if k == 0 else np.clip(.65 + .7 * t.noise(1.0, 3, .5, 30 + k), 0, 1))
        H += t.blur(z.astype(np.float32), sp * .022)
        if k < 2:
            s = smooth(.013 - .005 * k, .001, e + .003 * t.noise(20, 3, .6, 35)) * smooth(-.5, .45, t.noise(1.6, 3, .5, 37 + k))
            H -= (.022 - .010 * k) * s
            seams = np.maximum(seams, smooth(.040 - .012 * k, .004, e) * smooth(-.4, .5, t.noise(1.6, 3, .5, 37 + k)))
    H += .0042 * t.noise(5, 5, .62, 40) + .0012 * t.noise(34, 4, .62, 41)
    scal = 1 - np.abs(t.noise(2.6, 3, .5, 42))                                    # scallops where the stream ran
    H += .006 * scal * smooth(-.2, .5, t.noise(.7, 2, .5, 43))
    t.H = H.astype(np.float32)
    lvl = float(np.quantile(t.H, .13))
    # crystals: little six-sided points, in families along the seams
    t.over = ()
    field = (np.clip(seams, 0, 1) * smooth(.05, .55, t.noise(.75, 3, .5, 45)) * (t.H > lvl + .004)).astype(np.float32)
    lit = np.zeros_like(t.H)
    grown = 0
    for i, p in enumerate(t.spread(.0088, 26000, 4)):
        k = float(t.at(field, *p))
        if k < .22 or g.uniform() > k * .85:
            continue
        r = (.0026 + .0068 * g.uniform() ** 2.2) * (.6 + .7 * k)
        an, lean = g.uniform(0, 6.28), g.normal(0, .9, 2)
        L = r * g.uniform(1.6, 3.4)

        def point(X, Y, r=r, an=an, lean=lean, L=L):
            h = np.full(X.shape, 1e9)
            for q in range(6):
                u = math.cos(an + q * math.pi / 3), math.sin(an + q * math.pi / 3)
                w = r - X * u[0] - Y * u[1]
                h = np.minimum(h, np.minimum(w * 6.0, L * .72 + w * (.9 + .25 * (q % 3))))
            return np.where(h > 0, h + lean[0] * X * .5 + lean[1] * Y * .5, -1)
        t.stamp(*p, r * 1.4, point, "gem", g.uniform(.15, 1.0), sink=r * .3)
        grown += 1
    t.m.setdefault("gem", np.zeros_like(t.H))
    log(grown, "crystals")
    lit = np.clip(t.blur((t.m["gem"] > 0).astype(np.float32), .030) * 1.9, 0, 1)
    pits = t.H < lvl
    t.m["pool"] = pits.astype(np.float32)
    t.m["wet"] = np.clip(smooth(.030, .0, t.H - lvl) + .75 * smooth(-.15, .55, t.noise(.9, 5, .6, 50)), 0, 1).astype(np.float32)
    t.m["lit"] = lit.astype(np.float32)
    t.m["level"] = (np.full_like(t.H, lvl) + .00010 * t.noise(6, 3, .5, 51)).astype(np.float32)
    t.m["depth"] = np.clip((lvl - t.H) / .05, 0, 1).astype(np.float32)

    def shade(N):
        n1, n2, n3 = N.noise(1.1, 7, .64, 1), N.noise(24, 7, .68, 2), N.noise(200, 3, .65, 3)
        rock = N.mix(N.step(.28, .72, n1), (.022, .021, .026), (.074, .068, .076))
        rock = N.mix(N.mul(N.step(.48, .74, n2), .45), rock, (.125, .112, .118))
        vein = N.step(.030, .006, N.math("ABSOLUTE", N.sub(N.noise(1.9, 5, .6, 4, .9), .5)))
        rock = N.mix(N.mul(vein, .50), rock, (.185, .160, .185))
        ochre = N.step(.58, .76, N.noise(1.5, 6, .66, 5))
        rock = N.mix(N.mul(ochre, .34), rock, (.105, .062, .034))
        d1, c1, c2 = N.grains(260, 6)
        mica = N.mul(N.step(.30, .14, d1), N.step(.94, .97, c1))
        rock = N.mix(N.mul(mica, .7), rock, (.42, .38, .46))
        w = N.mask("wet")
        x = N.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        ins = [q for q in x.inputs if q.enabled]
        N.put(ins[0], 1.0)
        N.put(ins[1], rock)
        N.put(ins[2], N.mix(w, (1, 1, 1), (.44, .43, .47)))
        rock = [q for q in x.outputs if q.enabled][0]
        r = N.lerp(w, N.add(.60, N.mul(n2, .28)), N.add(.10, N.mul(n2, .24)))
        g_ = N.mask("gem")
        on = N.step(.02, .06, g_)
        col = N.mix(N.mul(N.mask("lit"), .28), rock, (.120, .040, .230))
        col = N.mix(on, col, N.mix(g_, (.150, .030, .420), (.420, .200, .800)))
        r = N.lerp(on, r, .10)
        p = N.mask("pool")
        col = N.mix(N.mul(p, N.add(.40, N.mul(N.mask("depth"), .55))), col, (.004, .005, .008))
        r = N.lerp(p, r, .03)
        h = N.mul(N.inv(N.add(N.mul(p, .999), 0)), N.mul(N.inv(on), N.add(N.mul(n2, .0016), N.mul(n3, .0004))))
        glow = N.mix(on, N.mix(N.mul(N.mul(N.mask("lit"), N.mask("lit")), N.inv(p)), (0, 0, 0), (.020, .004, .055)), N.mix(g_, (.060, .012, .240), (.330, .110, .780)))
        return dict(color=col, rough=r, height=h, emit=glow)
    build_ground(ID, t, shade, OUT_DIR, hollow=.62)


if __name__ == "__main__":
    make()
    log("DONE - saved in", OUT_DIR)
