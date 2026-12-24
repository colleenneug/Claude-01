# ============================================================================
#  DESERT ROCK ARCH OF KARRASH  (id: rock_arch)   12 m tall, 15 m wide
#  Red-orange sandstone cut by the wind into an arch: a heavy leg, a thin leg,
#  level beds running right through it, dark mineral streaks down its face,
#  fallen blocks and sand piled at the foot. Bone: root
# ============================================================================
# needs: stone
ID = "rock_arch"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def arch(M, S):
    carved(M, [(-6.0, -.2, -.6, 2.7), (-5.5, -.1, 1.6, 2.15), (-5.1, 0, 4.0, 1.75), (-4.5, .1, 6.6, 1.72), (-3.1, .15, 8.9, 1.72), (-.9, .1, 10.35, 1.55), (1.5, 0, 10.2, 1.30), (3.6, -.1, 8.7, 1.12), (4.75, -.1, 6.4, .98), (5.05, 0, 4.0, .92), (5.3, .05, 1.8, 1.20), (5.6, .1, -.5, 2.0)],
           seg=92, rings=170, bands=.36, thick=.62, rough=.19, front=(0, 1, 0), flat=(1, .92, .86), seed=4)
    # shoulder of the old wall on the left, and the stump of another arch on the right
    carved(M, [(-7.0, -1.3, -.5, 1.7), (-6.9, -1.2, 2.2, 1.35), (-6.75, -1.0, 4.6, 1.05), (-6.5, -.9, 6.2, .55), (-6.4, -.9, 6.9, .16)], seg=56, rings=58, bands=.34, thick=.62, rough=.17, seed=4)
    carved(M, [(7.0, -1.5, -.4, 1.0), (6.95, -1.5, 1.4, .72), (7.0, -1.45, 2.6, .52), (6.95, -1.4, 3.3, .78), (6.95, -1.4, 3.9, .70), (6.9, -1.4, 4.3, .20)], seg=48, rings=52, bands=.26, thick=.50, rough=.12, seed=9)
    carved(M, [(-2.55, 1.7, -.3, .85), (-2.5, 1.7, .9, .55), (-2.45, 1.7, 1.55, .40), (-2.45, 1.7, 2.0, .62), (-2.45, 1.7, 2.45, .52), (-2.4, 1.7, 2.7, .14)], seg=40, rings=40, bands=.20, thick=.42, rough=.10, seed=12)


def fallen(M, S):
    g = np.random.default_rng(6)
    for i, (x, f, s, t) in enumerate(((1.5, 1.3, 1.75, .75), (2.9, .4, 1.15, .8), (.4, -.9, 1.35, .7), (-.7, .9, .8, .8), (3.7, 1.9, .75, .8), (-4.0, 2.4, .95, .75), (6.4, 1.5, .8, .8), (-1.0, -2.0, .9, .8))):
        zs = [0, s * t * .34, s * t * .62, s * t]                             # blocks keep the beds they broke from
        yaw, tip = g.uniform(0, 360), g.uniform(-16, 16)
        q = place((x, f, -.16 * s), yaw, tip, g.uniform(-14, 14))
        for k, (a, b) in enumerate(zip(zs, zs[1:])):
            w, l = s * g.uniform(.86, 1.08), s * g.uniform(.66, .86)
            n = 13
            R = []
            for zz, sh in ((a, .93), (a + (b - a) * .18, 1.0), (a + (b - a) * .5, 1.01), (b - (b - a) * .18, 1.0), (b - .004, .93)):
                ring = []
                for j in range(4 * n):
                    e = j / n
                    c = [(1, -1 + 2 * (e % 1)), (1 - 2 * (e % 1), 1), (-1, 1 - 2 * (e % 1)), (-1 + 2 * (e % 1), -1)][int(e) % 4]
                    k_ = (abs(c[0]) ** 7 + abs(c[1]) ** 7) ** (-1 / 7)
                    ring.append((c[0] * k_ * w * sh / 2, c[1] * k_ * l * sh / 2, zz))
                R.append(ring)
            A = np.array(R)
            nz = fbm(A.reshape(-1, 3) * (2.2 / s) + i * 7 + k * 3, 4, i).reshape(A.shape[:2])
            A[..., 0] *= 1 + .16 * nz
            A[..., 1] *= 1 + .16 * nz
            grid_tube(M, [[g3(*q(*p)) for p in r] for r in A], "rock", RT, (True, True))
    talus(M, 90, lambda g: (g.normal(1.2, 3.2), g.normal(.8, 1.4), .14), (.05, .42), seed=5)
    talus(M, 34, lambda g: (g.normal(-4.6, 1.4), 1.9 + abs(g.normal(0, .8)), .24), (.06, .50), seed=7)


def ground_(M, S):
    def hi(x, f):
        z = .10 + .30 * fbm(np.array([[x * .28, f * .28, 0]], float), 3, 3)[0]
        for cx, cf, r, h in ((-5.9, -.2, 2.9, 1.5), (5.5, .1, 2.2, 1.15), (7.0, -1.5, 1.5, .7), (-2.5, 1.7, .9, .5), (1.3, .6, 1.6, .65), (-7.0, -1.4, 2.0, .9)):
            d = math.hypot(x - cx, (f - cf) * 1.1)
            z += h * math.exp(-(d / (r * .95)) ** 2.4) * (1 + .5 * math.sin(math.atan2(f - cf, x - cx) + .6))
        z += .035 * math.sin((x * .5 + f) * 5.2 + 1.8 * fbm(np.array([[x * .5, f * .5, 0]], float), 2, 8)[0])     # ripples
        e = max(abs(x) / 9.3, abs(f - .2) / 5.2)
        return max(.01, z * max(0, 1 - e ** 5))
    out = lambda u, v: (-9.0 + 18 * u + .6 * math.sin(v * 9) * (2 * u - 1), -4.6 + (9.4 + .5 * math.sin(u * 8) + .3 * math.sin(u * 21)) * v)
    field(M, -9, 9, -4.6, 4.8, hi, "sand", 104, 58, base=-.12, edge=out)
    g = np.random.default_rng(2)
    for k, (x, f, h) in enumerate(((3.6, 3.2, 1.35), (-7.6, 2.4, .8), (7.7, 1.2, .7))):       # dead thorn trees
        todo = [(np.array((x, f, hi(x, f) - .05)), np.array((.12, .05, 1.0)), h * .55, .050 * h, 0)]
        while todo:
            p, d, L, r, lv = todo.pop()
            P = [p]
            for _ in range(4):
                d = d + g.normal(0, .22, 3) + (0, 0, .03)
                d = d / np.linalg.norm(d)
                P.append(P[-1] + d * L / 4)
            tube(M, [tuple(g3(*q)) for q in P], lambda t, r=r: r * K * (1 - .5 * t), "stem", RT, 6, 8)
            if lv < 4:
                for _ in range(2 if lv else 3):
                    e = d + g.normal(0, .62, 3)
                    todo.append((P[-1] if g.uniform() < .7 else P[2], e / np.linalg.norm(e), L * g.uniform(.55, .85), r * .55, lv + 1))


def build_rock_arch():
    return build_place("Rock Arch", 8.6, {"arch_rock": arch, "arch_ground": lambda M, S: (fallen(M, S), ground_(M, S))}, None, res=450, use=("rock", "sand", "stem"),
                       rock=((.330, .105, .038), (.480, .185, .072), (.120, .040, .022)), strata=.85, varnish=(.90, (.036, .020, .018)), cap=(.50, .27, .13), sandc=((.42, .20, .088), (.55, .295, .140), (.22, .088, .038)), woodc=((.110, .082, .060), (.200, .155, .115), (.050, .036, .026)))


if __name__ == "__main__":
    finish(build_rock_arch(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
