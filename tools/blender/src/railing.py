# ============================================================================
#  STATION RAILING  (id: railing)   straight section, 4 m long, 1.05 m tall
#  Three steel posts with yellow stripes, round top rail, mid rail, a kick
#  plate with real holes. The ends are cut flush at x = -2 and +2, so any
#  number of pieces join into one long rail with even posts. Bone: root
# ============================================================================
ID = "railing"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
L, H, R = 4.0, 1.05, .0245                                                    # length, height, radius of the top rail
POSTS = (-L / 3, 0.0, L / 3)


def rails(M, S):
    zt, zm = H - R, .56
    pipe_ = lambda z, r, mt, seg: [turnpart(M, [(r, a), (r, b)], (0, .012, z), X_, mt, seg, caps=(False, False)) for a, b in zip(cuts, cuts[1:])]
    cuts = [-L / 2, *[v for p in POSTS for v in (p - .055, p + .055)], L / 2]
    pipe_(zt, R, "enamel", 26)
    pipe_(zm, .0165, "enamel", 18)
    for x in POSTS:                                                           # clamp collars round both rails
        for z, r in ((zt, R), (zm, .0165)):
            turnpart(M, [(r - .001, -.054), (r + .0045, -.052), (r + .0060, -.046), (r + .0060, .046), (r + .0045, .052), (r - .001, .054)], (x, .012, z), X_, "steel", 24, caps=(False, False))
            for s in (-1, 1):
                turnpart(M, [(r + .0065, -.004), (r + .0085, -.003), (r + .0085, .003), (r + .0065, .004)], (x + s * .030, .012, z), X_, "gun", 24, caps=(False, False))
    for s in (-1, 1):                                                         # half a joint sleeve at each end: two pieces make a whole one
        for z, r in ((zt, R), (zm, .0165)):
            turnpart(M, [(r - .001, 0), (r + .0040, 0), (r + .0040, .070), (r + .0025, .073), (r - .001, .074)], (s * L / 2, .012, z), X_ * -s, "steel", 24, caps=(False, False))
            for v in (.022, .050):
                bolts_on(M, [(s * (L / 2 - v), .012 + r + .002, z)], MUZZLE, .0055, .005)
    # light under the hand rail: a slim bar in every bay, turned to the walkway
    for a, b in ((-L / 2 + .16, POSTS[0] - .12), (POSTS[0] + .12, POSTS[1] - .12), (POSTS[1] + .12, POSTS[2] - .12), (POSTS[2] + .12, L / 2 - .16)):
        w = b - a
        cube(M, (a + b) / 2, .012, zt - R - .004, w, .018, .012, "steel", .002)
        cube(M, (a + b) / 2, .012, zt - R - .0115, w - .03, .010, .005, "strip", .001)


def post_art(d):
    d.m["tone"] = np.full_like(d.x, d.rng.uniform(.3, .7))
    g = d.rng.uniform
    d.text("DECK B", 0, -.030 * K, .015 * K, 90, "decal")
    d.scuffs(6, (.03 * K, .14 * K)), d.scrapes(10, (.02 * K, .10 * K), (.0006 * K, .0022 * K))
    d.dents(3, (.008 * K, .02 * K), .002 * K)
    weep(d, "run", [(g(-.02, .02), .11), (g(-.02, .02), .35)], (.10, .35), (.003, .008), .7)


def band_art(d):
    """Yellow stripes on the cover plates, chipped by boots and boxes."""
    hazard(d, np.maximum(np.abs(d.x) - 9, -d.rim + .003 * K), .115)
    d.bolts(.012 * K, .0050 * K)
    d.scuffs(4, (.02 * K, .08 * K)), d.scrapes(7, (.015 * K, .06 * K), (.0006 * K, .0020 * K))


def posts(M, S):
    for k, x in enumerate(POSTS):
        # foot plate, gussets, bolts
        cube(M, x, 0, .008, .190, .160, .016, "steel", .004, 2)
        bolts_on(M, [(x + a, b, .016) for a in (-.070, .070) for b in (-.056, .056)], Z_, .0115, .012)
        for a in (-.070, .070):
            for b in (-.056, .056):
                drum(M, (x + a, b, .015), Z_, .0165, .004, "gun", 16, .001)
        # two flat blades with a gap between them, tied by spacers
        for s in (-1, 1):
            pts = [(-.036, .014), (.052, .014), (.052, .30), (.044, .62), (.036, H - .075), (.026, H - .047), (-.002, H - .047), (-.012, H - .075), (-.020, .62), (-.030, .30)]
            prism(M, pts, MUZZLE, Z_, .0085, (x + s * .0235 + .00425, 0, 0), "enamel", .0016, 1)
            face(M, S, g3(x + s * .0280, .010, .475), vec(0, 1, 0) if s > 0 else vec(0, -1, 0), Z_, .046 * K, .80 * K, "enamel", post_art, .0016 * K, 0, .006 * K, RT, .0005 * K, .3 * K, .004 * K, False, 10 + k * 2 + (s > 0))
            prism(M, [(-.052, .014), (-.036, .014), (-.031, .17), (-.034, .17)], MUZZLE, Z_, .008, (x + s * .0235 + .004, 0, 0), "steel", .001)
        for z in (.10, .33, .74, .90):
            turnpart(M, [(.0085, -.034), (.0085, .034)], (x, .008, z), X_, "steel", 12)
            for s in (-1, 1):
                bolts_on(M, [(x + s * .0296, .008, z)], X_ * s, .0105, .008)
        for z, h in ((.755, .285), (.270, .130)):                             # striped covers closing the gap, front and back
            pan(M, S, x, .0440 if z > .5 else .0500, z, .066, h, "yellow_", band_art, .0035, "front", cut=.006, bev=.0010, step=.3, lip=.003, rear=("yellow_", band_art))
            pan(M, S, x, -.0220 if z > .5 else -.0300, z, .066, h, "yellow_", band_art, .0035, "back", cut=.006, bev=.0010, step=.3, lip=.003)
        # saddle that carries the hand rail
        prism(M, [(-.018, H - .110), (.036, H - .110), (.040, H - .060), (.036, H - .046), (-.012, H - .046), (-.018, H - .060)], MUZZLE, Z_, .038, (x + .019, 0, 0), "steel", .002)
        # small lamp on the walkway side of the post
        cube(M, x, .046, .435, .030, .016, .066, "gun", .003, 2)
        cube(M, x, .0550, .435, .016, .005, .046, "strip", .002, 2)


def kick(M, S):
    """Folded kick plate: rows of round holes punched right through."""
    z0, z1, f, th_ = .030, .190, .062, .0032
    p, r = .040, .0118                                                        # hole spacing and radius
    nx, nz = int(round(L / p)), 3
    zc = (z0 + z1) / 2
    y0 = zc - nz * p / 2
    n = 10

    def ring(cx, cz, k):                                                      # the square cell cut like the hole: corner to corner
        a = 2 * math.pi * k / n + math.pi / n
        return cx + r * math.cos(a), cz + r * math.sin(a)
    V, F, U, ix = [], [], [], {}

    def pt(x, z, side):
        key = (round(x, 5), round(z, 5), side)
        if key not in ix:
            ix[key] = len(V)
            V.append(g3(x, f + (th_ / 2 if side else -th_ / 2), z))
        return ix[key]
    for i in range(nx):
        for j in range(nz):
            cx, cz = -L / 2 + (i + .5) * p, y0 + (j + .5) * p
            skip = any(abs(cx - x) < .050 for x in POSTS)                      # solid where it is bolted to a post
            sq = [(cx + p / 2, cz + p / 2), (cx - p / 2, cz + p / 2), (cx - p / 2, cz - p / 2), (cx + p / 2, cz - p / 2)]
            if skip:
                for side in (0, 1):
                    q = [pt(*v, side) for v in sq]
                    q = q if side else q[::-1]
                    F.append(q)
                    U.append([(V[v][0] + 9 * (1 - side), V[v][2]) for v in q])
                continue
            hole = [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in np.linspace(math.pi / 4, math.pi / 4 + 2 * math.pi, 13)[:-1]]
            for side in (0, 1):
                h = [pt(*v, side) for v in hole]
                s = [pt(*v, side) for v in sq]
                for c in range(4):
                    a = [h[(3 * c + t) % 12] for t in range(4)]
                    for q in ((s[c], s[(c + 1) % 4], a[2], a[1]), (s[c], a[1], a[0]), (s[(c + 1) % 4], a[3], a[2])):
                        q = list(q)
                        P = [V[v] for v in q]
                        want = -1 if side else 1                              # Blender y: the front looks along -y
                        if np.cross(P[1] - P[0], P[2] - P[0])[1] * want < 0:
                            q = q[::-1]
                        F.append(q)
                        U.append([(V[v][0] + 9 * (1 - side), V[v][2]) for v in q])
            a, b = [pt(*v, 0) for v in hole], [pt(*v, 1) for v in hole]
            for t in range(12):
                t2 = (t + 1) % 12
                q = [a[t], b[t], b[t2], a[t2]]
                P = [V[v] for v in q]
                inw = g3(cx, f, cz) - (P[0] + P[2]) / 2
                if np.cross(P[1] - P[0], P[2] - P[0]) @ inw < 0:
                    q = q[::-1]
                F.append(q)
                U.append([(20 + .0062 * K * (t + e), .0032 * K * g_) for e, g_ in ((0, 0), (0, 1), (1, 1), (1, 0))])
    M.add(V, F, U, "steel", RT)
    # folded edges above and below, a rubbing strip, brackets on the posts
    top = y0 + nz * p
    for z, s in ((top + .0085, 1), (y0 - .0085, -1)):
        cube(M, 0, f, z, L, .0050, .018, "enamel", .001)
        cube(M, 0, f - .010, z + s * .0070, L, .022, .0040, "enamel", .001)
    pan(M, S, 0, f + .0030, top + .0095, L - .002, .014, "yellow_", lambda d: (d.scrapes(16, (.02 * K, .10 * K), (.0006 * K, .002 * K)), d.scuffs(8, (.03 * K, .12 * K))), .0012, "front", bev=.0004, step=1.0, lip=.002)
    for x in POSTS:
        pan(M, S, x, f + .0018, zc, .085, .108, "enamel", lambda d: (d.bolts(.014 * K, .0055 * K), d.scuffs(3, (.02 * K, .05 * K))), .0035, "front", bev=.001, step=.3)
        for s in (-1, 1):
            cube(M, x + s * .0235, f - .006, zc, .0085, .016, .10, "steel", .001)


def build_railing():
    return build_place("Station Railing", 1.75, {"railing": lambda M, S: (rails(M, S), posts(M, S), kick(M, S))}, res=1500, paints={**CRADLE_PAINT, "yellow_": ((.600, .330, .014), (.460, .240, .010))}, lamps_={"strip": (1.0, .60, .22)},
                       **{**CRADLE, "paint": ((.300, .305, .300), (.225, .230, .228)), "aged": (.36, .35, .32), "second": ((.105, .135, .150), (.072, .096, .110)), "wear": .030, "dust": .06, "grime": 1.1})


if __name__ == "__main__":
    finish(build_railing(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
