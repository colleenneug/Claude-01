# ============================================================================
#  THROWING DAGGER  (id: throwing_dagger)   0.27 m, the Wraith's
#  Lies along the gun axis: point forward. Bones: dagger, tip (for the trail).
# ============================================================================
ID = "throwing_dagger"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
ZOOM, RES = 3.0, 6000
KN = "dagger"


def dagger(M, S, glasses):
    g, dk, br, li = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light")
    # --- blade: a slim, forward-swept curve with a hollow ground edge that glows
    n = 30
    q = np.linspace(0, 1, n)
    F = .018 + q * .162
    spine = .0118 * (1 - q ** 3.2) + .0100 * np.sin(q * 2.2) * q - .0010                  # upper line
    edge = -.0125 + .0215 * q ** 2.3 - .0046 * np.sin(q * math.pi) ** 1.2                  # cutting line, sweeping up to the point
    tip = .0100 * math.sin(2.2) - .0010
    edge = edge + (tip - edge[-1]) * q ** 6
    spine = spine + (tip - spine[-1]) * q ** 6
    th = .0026 * (1 - q ** 2.6) + .00025                                                  # half thickness at the ridge
    R, W, G = [], [], []
    for i in range(n):
        a, b, t = spine[i], edge[i], th[i]
        h = a - b
        prof = [(0, a), (t * .42, a - h * .06), (t * .92, a - h * .30), (t, a - h * .44), (t * .70, a - h * .60), (t * .34, a - h * .80), (t * .13, a - h * .93), (0, b)]
        P = [at(x, F[i], z) for x, z in prof] + [at(-x, F[i], z) for x, z in reversed(prof[1:-1])]
        R.append(P)
    m = len(R[0])
    def blade(d):
        """Blackened steel, a groove along the spine, runes cut through to the light."""
        u, v = d.x / d.w + .5, d.y / d.t + .5                                             # along, up from the edge to the spine
        d.m["glow"] = np.clip(1 - v / .085, 0, 1).astype(np.float32) ** .6 + .42 * np.exp(-np.maximum(v - .085, 0) / .055).astype(np.float32) * (v >= .085)
        d.groove(np.abs(d.y - d.t * .10 - .0010 * np.sin(u * 3)) + np.where((u > .06) & (u < .70), 0, .01), .0009, .0008)
        d.groove(np.abs(d.y + d.t * .06) + np.where((u > .02) & (u < .93), 0, .01), .0004, .0004)
        for k in range(7):
            x = d.w * (-.36 + .075 * k)
            y = d.t * .27
            r = np.minimum(d.box(x, y, .0011, .0038, -20), d.box(x + .0016 * (1 if k % 2 else -1), y + (.0010 if k % 3 else -.0010), .0024, .0008, -20))
            d.sink(r, .0006, .0004)
            d.paint("cut", r - .0002, .8)
            d.paint("glow", r + .0001, .85)
        d.scrapes(5, (.006, .030))
    L, H = .170, .0235
    can = CANVASES.flat(L, H, blade)
    V = [p for r in R for p in r]
    Fc, uv, px, wr = [], [], [], []
    vv = [1, .94, .70, .56, .40, .20, .07, 0]
    vv = vv + vv[1:-1][::-1]
    for r in range(n):
        wr += [.55 if j == 0 else 0.0 for j in range(m)]
    for i in range(n - 1):
        for j in range(m):
            f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            Fc.append([a * m + b % m for a, b in f])
            pt = [(L * a / (n - 1), H * vv[b % m]) for a, b in f]
            uv.append(pt)
            px.append([CANVASES.pixel(x, y, L, H) for x, y in pt])
    if inside_out(V, Fc):
        Fc, uv, px = [f[::-1] for f in Fc], [f[::-1] for f in uv], [f[::-1] for f in px]
    M.add(V, Fc, uv, "gun", KN, wr, False, ((can, can), px))
    # --- collar where blade meets grip, with two short thorns for a guard
    slab(M, [(.0270, .0085), (.0215, .0128), (.0130, .0138), (.0060, .0100), (.0060, -.0098), (.0130, -.0140), (.0225, -.0150), (.0290, -.0090), (.0240, -.0010)], -.0052, .0052, g, KN, .0014, 3)
    for s, (a, b, c) in ((1, ((.0130, .0120), (.0150, .0190), (.0215, .0248))), (-1, ((.0135, -.0130), (.0145, -.0195), (.0190, -.0262)))):
        tube(M, [at(0, *a), at(0, *b), at(0, *c)], lambda k: .0034 * (1 - k) ** .7 + .0002, g, KN, 10, 14)
    for s in (1, -1):
        lathe(M, [(.0036, 0), (.0036, .0008), (.0026, .0015), (.0020, .0009), (.0002, .0008)], at(s * .0052, .0160, -.0004), s * X_, br, KN, 18)
        lathe(M, [(.0017, .0008), (.0010, .0014), (.0002, .0015)], at(s * .0052, .0160, -.0004), s * X_, li, KN, 12, wear=False)
    # --- grip: leather strip wound over a flat tang
    d = Duct([(.0080, .0000), (-.0200, -.0022), (-.0500, -.0020), (-.0800, .0012)], [.0054, .0062, .0060, .0050], [.0088, .0100, .0096, .0080], [.0088, .0098, .0096, .0080], bend=True, n=2.6)
    d.mesh(M, "leather", KN, rows=24)
    turns = 11
    for i in range(turns):
        t0 = .0040 + (d.L - .0140) * i / (turns - 1)
        P = []
        for j in range(33):
            r_, _ = d.ring(min(d.L - .001, t0 + .0066 * j / 32), grow=.0002)
            P.append(r_[j % 32])
        tube(M, P, .0011, "leather", KN, 6, 56)
    for t in (.0010, d.L - .0040):                                                        # whipping at both ends
        for k in range(3):
            r_, _ = d.ring(t + k * .0014, grow=.0008)
            tube(M, r_ + [r_[0]], .0008, S.mat("rubber"), KN, 6, 40)
    # --- pommel ring with a tag of cord
    c = at(0, -.0925, .0030)
    lathe(M, [(.0078, -.0024), (.0100, -.0030), (.0118, -.0018), (.0118, .0018), (.0100, .0030), (.0078, .0024), (.0070, 0), (.0078, -.0024)], c, X_, g, KN, 30, caps=(False, False))
    slab(M, [(-.0760, .0082), (-.0760, -.0060), (-.0835, -.0034), (-.0850, .0010), (-.0835, .0070)], -.0042, .0042, g, KN, .0012)
    for z, l in ((-.004, .040), (.003, .052)):
        tube(M, [at(0, -.1015, .0030), at(.0015, -.1075, .0010 + z * .4), at(-.0010, -.1200, -.0080 + z), at(.0012, -.1045 - l, -.0170 + z)], .0010, S.mat("rubber"), KN, 6, 26)
        lathe(M, [(.0016, -.003), (.0020, -.002), (.0020, .002), (.0016, .003)], at(.0012, -.1045 - l, -.0170 + z), at(0, 1, .4), br, KN, 10)
    lathe(M, [(.0018, -.0036), (.0024, 0), (.0018, .0036)], at(0, -.1030, .0030), X_, br, KN, 12)


DAGGER_BONES = [("dagger", None, (-.080, 0), (.010, 0)), ("tip", "dagger", (.176, .0070), (.190, .0076))]


def build_throwing_dagger():
    R = build_gun("Throwing Dagger", dagger, DAGGER_BONES, glow=(.85, .020, .42), paint=((.020, .021, .025), (.012, .013, .016)), steel=((.020, .021, .025), (.040, .042, .049)), shine=((.34, .34, .37), (.22, .22, .25)), hide=((.018, .013, .012), (.040, .028, .025), (.120, .090, .075), (.16, .13, .11), (.008, .006, .005)),
                  brass=((.085, .085, .095), (.190, .190, .210), (.55, .55, .60)), wear=-.02, grime=.35, dust=0.0)
    return R


if __name__ == "__main__":
    finish(build_throwing_dagger(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
