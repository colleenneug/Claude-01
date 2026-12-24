# ============================================================================
#  HACKING DISC  (id: hacking_disc)   0.19 m across, the Oracle's
#  Lies flat, lens up. Bones: disc, ring (spins), spike_1 ... spike_8 (dig in), lens (rises).
# ============================================================================
ID = "hacking_disc"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
ZOOM, RES = 2.6, 4200
MZ = .0150                                                                # height of the middle of the shell


def circuits(d):
    """Lit traces: rings broken by gates, with paths that step from one ring to the next."""
    r, a = np.hypot(d.x, d.y), np.arctan2(d.y, d.x)
    g = d.rng.uniform
    rings = (.0300, .0345, .0395, .0440, .0500)
    for k, q in enumerate(rings):
        sd = np.abs(r - q) - (.00055 if k % 2 else .00035)
        gap = np.full_like(r, 1.0)
        n = 3 + k
        for i in range(n):
            c = 2 * math.pi * i / n + .4 * k
            w = np.abs((a - c + math.pi) % (2 * math.pi) - math.pi) * q
            gap = np.minimum(gap, w - .0026)
        d.sink(np.maximum(sd - .0003, -gap), .0006, .0004)
        d.paint("cut", np.maximum(sd - .0003, -gap), .9)
        d.paint("glow", np.maximum(sd, -gap), 1.0 if k % 2 else .7)
    for i in range(22):                                                       # steps between rings, each ending in a pad
        k = int(d.rng.integers(0, 4))
        c, e = g(-math.pi, math.pi), g(.10, .30) * d.rng.choice([-1, 1])
        q0, q1 = rings[k], rings[k + 1]
        P = [(q0, c), (q0 + (q1 - q0) * .45, c), (q0 + (q1 - q0) * .55, c + e * .4), (q1, c + e * .4)]
        sd = d.path([(q * math.cos(t), q * math.sin(t)) for q, t in P]) - .00030
        d.sink(sd - .0002, .0005, .0004)
        d.paint("glow", sd, .9)
        for q, t in (P[0], P[-1]):
            d.paint("glow", np.hypot(d.x - q * math.cos(t), d.y - q * math.sin(t)) - .0010, 1.0)
    for i in range(14):                                                       # chips
        q, t = g(.031, .049), g(-math.pi, math.pi)
        b = d.box(q * math.cos(t), q * math.sin(t), g(.0022, .0046), g(.0018, .0030), math.degrees(t))
        d.raise_(b, .0005, .0003)
        d.paint("trim", b)
    d.scuffs(3, (.008, .030))
    d.scrapes(3, (.008, .030))


def hackdisc(M, S, glasses):
    g, dk, br, li, en = S.mat("gun"), S.mat("dark"), S.mat("steel"), S.mat("light"), S.mat("enamel")
    O = vec(0, 0, 0)
    L = lambda prof, m, b="disc", seg=64, **k: lathe(M, prof, O, Z_, m, b, seg, **k)
    R0 = .0800
    # --- lower shell, grip pad and magnets
    L([(.0004, .0018), (.0300, .0018), (.0310, .0008), (.0560, .0010), (.0620, .0024), (.0740, .0074), (R0 - .002, .0108), (R0, .0126)], g, caps=(True, False))
    L([(.0330, .0006), (.0345, -.0004), (.0520, -.0004), (.0535, .0008)], S.mat("rubber"), caps=(False, False))
    for i in range(3):
        a = 2 * math.pi * i / 3 + .5
        lathe(M, [(.0070, .0014), (.0070, -.0002), (.0060, -.0008), (.0003, -.0008)], vec(math.cos(a) * .0175, math.sin(a) * .0175, 0), Z_, br, "disc", 20)
    # --- lit waist between the two halves
    L([(R0 - .0040, .0122), (R0 - .0040, .0182)], li, wear=False, caps=(False, False))
    L([(R0 - .0042, .0146), (R0 - .0012, .0149), (R0 - .0012, .0155), (R0 - .0042, .0158)], dk, caps=(False, False))
    # --- upper shell: a dished ring of armour in six plates over a dark deck
    L([(R0, .0178), (R0 - .0016, .0196), (.0740, .0226), (.0600, .0262), (.0560, .0266), (.0545, .0256), (.0545, .0230)], g, caps=(False, False))
    L([(.0548, .0232), (.0230, .0232)], dk, caps=(False, False))

    class Dish:
        """Upper shell as a surface: t = metres out from the edge toward the middle, u = metres round."""
        def P(self, t, u):
            q = R0 - .0055 - t
            z = np.interp(q, [.0560, .0600, .0740, R0 - .0016, R0], [.0268, .0264, .0228, .0198, .0180])
            a = u / .066 - math.pi / 2
            return vec(math.cos(a) * q, math.sin(a) * q, z)

        def C(self, t, u):
            return self.P(t, u) - Z_ * .02

        def N(self, t, u):
            e = 5e-4
            n = np.cross(self.P(t, u + e) - self.P(t, u - e), self.P(t + e, u) - self.P(t - e, u))
            return n / np.linalg.norm(n) * (1 if n[2] > 0 else -1)
    s = Dish()
    W = 2 * math.pi * .066 / 6
    for i in range(6):
        c = (i - 2.5) * W
        h = W / 2 - .0014

        def plate_(d, i=i):
            S.art(line=.0024, trim=.0010, bolts=.0011, slots=[(0, -.12, .0120, .0050, 3, 0)] if i % 2 else ())(d)
            if i % 2 == 0:
                d.text(("ORACLE", "BREACH", "ICE 04")[i // 2], 0, -.0005, .0034)
            if i == 3:
                d.stripes(np.maximum(d.box(-.34 * d.w, 0, .0060, .0100), .0030 - d.rim), .0026, "accent")
            d.scuffs(3, (.006, .024))
        plate(M, s, (0, .0175), (c - h, c + h), .0004, .0026, en, "disc", bev=.0008, step=.006, lip=.0016, art=plate_, seed=i,
              U0=[(0, c - h), (.35, c - h), (.60, c - h + .0035), (1, c - h + .0035)], U1=[(0, c + h), (.35, c + h), (.60, c + h - .0035), (1, c + h - .0035)])
    # --- the spinning ring that carries the circuits
    q = [(i / 24, math.sqrt(max(0, 1 - (i / 12 - 1) ** 2))) for i in range(25)]
    plate(M, Flat((vec(0, 0, .0234), X_, Y_, Z_)), (-.0535, .0535), (-.0535, .0535), .0001, .0014, dk, "ring", bev=.0004, step=.008, lip=.0012, U0=[(a, -max(b, .05) * .0535) for a, b in q], U1=[(a, max(b, .05) * .0535) for a, b in q], art=circuits)
    for i in range(3):
        a = 2 * math.pi * i / 3 + math.pi / 6
        e = vec(math.cos(a), math.sin(a), 0)
        box(M, (e * .0400 + Z_ * .0256, np.cross(Z_, e), e, Z_), (.0060, .0220, .0022), g, "ring", .0008, 2)
        for z in (.0325, .0475):
            lathe(M, [(.0013, 0), (.0013, .0006), (.0009, .0010), (.0002, .0010)], e * z + Z_ * .0266, Z_, br, "ring", 10)
    # --- lens in a stepped barrel
    LL = lambda prof, m, **k: lathe(M, prof, O, Z_, m, "lens", 48, **k)
    LL([(.0275, .0236), (.0275, .0268), (.0262, .0282), (.0238, .0284), (.0232, .0296), (.0232, .0318), (.0220, .0330), (.0190, .0332), (.0180, .0322), (.0176, .0290)], g, caps=(False, False))
    LL([(.0277, .0248), (.0282, .0251), (.0282, .0257), (.0277, .0260)], li, wear=False, caps=(False, False))
    for i in range(16):
        a = 2 * math.pi * i / 16
        e = vec(math.cos(a), math.sin(a), 0)
        box(M, (e * .0234 + Z_ * .0307, np.cross(Z_, e), Z_, e), (.0030, .0056, .0016), dk, "lens", .0005, 1)

    def iris(d):
        r, a = np.hypot(d.x, d.y) / .0178, np.arctan2(d.y, d.x)
        d.m["cut"] = np.clip(np.abs(r - .72) * -8 + 1.5, 0, .9).astype(np.float32)
        glow = np.exp(-((r - .50) / .10) ** 2) * (.62 + .38 * np.sin(a * 24 + r * 18)) + np.exp(-((r - .88) / .035) ** 2) * .85 + .16
        glow = np.where(r < .24, .10, glow)
        d.m["glow"] = np.clip(glow, 0, 1).astype(np.float32)
        for k in range(8):                                                    # shutter blades
            t = k * math.pi / 4
            d.groove(np.abs((d.x * math.cos(t) + d.y * math.sin(t)) - .0062) + np.where(-d.x * math.sin(t) + d.y * math.cos(t) > 0, 0, .01), .00035, .0004, .6)
    disc(M, S, vec(0, 0, .0288), Z_, .0178, "dark", iris, "lens")
    n = 24
    dome = [(r, .0296 + .0052 * math.sqrt(max(0, 1 - (r / .0190) ** 2))) for r in (.0176, .0140, .0090, .0040)]
    for (r0, z0), (r1, z1) in zip(dome, dome[1:]):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            glasses.append(([vec(math.cos(a) * r0, math.sin(a) * r0, z0), vec(math.cos(b) * r0, math.sin(b) * r0, z0), vec(math.cos(b) * r1, math.sin(b) * r1, z1), vec(math.cos(a) * r1, math.sin(a) * r1, z1)], "lens"))
    # --- eight spikes round the rim, each on its own block
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8
        e = vec(math.cos(a), math.sin(a), 0)
        t = np.cross(Z_, e)
        b = "spike_%d" % (i + 1)
        box(M, (e * (R0 - .0010) + Z_ * MZ, t, Z_, e), (.0150, .0115, .0070), g, "disc", .0016, 2)
        lathe(M, [(.0018, -.0082), (.0024, -.0076), (.0024, .0076), (.0018, .0082)], e * (R0 + .0004) + Z_ * MZ, t, br, "disc", 12)
        P = [e * (R0 + .0015) + Z_ * MZ, e * (R0 + .0075) + Z_ * (MZ + .0006), e * (R0 + .0130) + Z_ * (MZ - .0020), e * (R0 + .0172) + Z_ * (MZ - .0068)]
        tube(M, P, lambda k: .0027 * (1 - k) ** .75 + .0002, br if i % 2 == 0 else g, b, 8, 12)
        lathe(M, [(.0031, 0), (.0031, .0014), (.0024, .0020)], e * (R0 + .0022) + Z_ * MZ, e, dk, b, 12, caps=(False, False))
        lathe(M, [(.0014, .0030), (.0010, .0036), (.0002, .0037)], e * (R0 - .0040) + Z_ * (MZ + .0028), Z_, li, "disc", 10, wear=False)


def spike_at(i, r):
    a = 2 * math.pi * i / 8 + math.pi / 8
    return math.cos(a) * r, -math.sin(a) * r, MZ


DISC_BONES = [("disc", None, (0, 0), (0, .012)), ("ring", "disc", (0, .0235), (0, .0300)), ("lens", "ring", (0, .0290), (0, .0400))] + [("spike_%d" % (i + 1), "disc", spike_at(i, .0800), spike_at(i, .0950)) for i in range(8)]


def build_hacking_disc():
    return build_gun("Hacking Disc", hackdisc, DISC_BONES, paint=((.048, .052, .062), (.030, .033, .041)), glow=(.04, .64, .95), mark=(.55, .60, .62), accent=((.030, .30, .40), (.02, .20, .28)), primer=(.09, .10, .11), wear=-.075, grime=.30, steel=((.026, .029, .036), (.058, .063, .075)), chip=((.07, .075, .085), (.20, .21, .225)),
                     brass=((.20, .205, .22), (.36, .37, .39), (.70, .71, .73)))


if __name__ == "__main__":
    finish(build_hacking_disc(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
