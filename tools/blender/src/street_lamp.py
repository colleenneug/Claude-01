# needs: home
# needs: household
# ============================================================================
#  STREET LAMP  (id: street_lamp)   5.5 m
#  Grey steel post on a square concrete base, curved arm to the front and a
#  flat LED head: glass broken, light dead. A torn evacuation poster is still
#  taped to the post.   Bone: root
# ============================================================================
ID = "street_lamp"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
B, BH = .45, .34                                                              # concrete base
A, ZT = .088, 2.42                                                            # eight-sided lower post: middle to flat side, top
FW = 2 * A * math.tan(math.pi / 8)
G_ = "galv_"


def facet(k):
    a = rad(45 * k)
    return math.sin(a), math.cos(a), -45 * k


def concrete_side(i):
    def art(d):
        d.m["tone"] = np.full_like(d.x, .5)
        d.groove(np.abs(d.y - .02 * K), .0016 * K, .0010)
        weep(d, "stain", [(x, .17) for x in np.random.default_rng(i).uniform(-.2, .2, 5)], (.06, .22), (.012, .035), .30)
        g = np.random.default_rng(20 + i)
        x, y = g.uniform(-.12, .12) * K, .5 * d.t                             # crack from the top edge
        P = [(x, y)]
        for _ in range(9):
            P.append((P[-1][0] + g.uniform(-.022, .022) * K, P[-1][1] - .026 * K))
        d.groove(np.abs(d.path(P)), .0012 * K, .0035)
        for _ in range(16):                                                   # air holes
            d.sink(d.disc(g.uniform(-.5, .5) * d.w, g.uniform(-.5, .5) * d.t, g.uniform(.002, .006) * K), .0022, .0010)
        d.stain(0, -.5 * d.t, .12 * K, .45)
    return art


def base(M, S):
    cube(M, 0, 0, BH / 2, B - .036, B - .036, BH - .02, "concrete", .012, 2)
    for i, (k, yaw) in enumerate(((0, 0), (1, 90), (2, 180), (3, 270))):
        s, c = math.sin(rad(yaw)), math.cos(rad(yaw))
        pan(M, S, s * (B / 2 - .020), c * (B / 2 - .020), (BH - .012) / 2, B - .010, BH - .012, "concrete", concrete_side(i), .020, "front", bev=.010, step=.15, lip=.012, yaw=-yaw, seed=60 + i)
    pan(M, S, 0, 0, BH - .020, B - .024, B - .024, "concrete", lambda d: (d.stain(0, 0, .17 * K, .7), [d.sink(d.disc(x * K, y * K, r * K), .006, .006) for x, y, r in ((.19, -.17, .030), (-.20, .19, .024), (.10, .20, .014))]), .020, "up", bev=.010, step=.15, lip=.012, seed=70)
    cube(M, 0, 0, BH + .010, .30, .30, .020, "steel", .003, 2)
    for a in (-1, 1):
        for b in (-1, 1):
            x, f = a * .118, b * .118
            turnpart(M, [(.020, 0), (.020, .0035), (.0, .0035)], (x, f, BH + .020), Z_, "steel", 18)
            turnpart(M, [(.0155, .0035), (.0155, .0170), (.0130, .019), (0, .019)], (x, f, BH + .020), Z_, "rusty" if a * b > 0 else "steel", 6)
            turnpart(M, [(.0085, .019), (.0085, .040), (.0070, .042), (0, .042)], (x, f, BH + .020), Z_, "rusty", 12)
    for k in range(4):                                                        # stiffeners between plate and post
        a = rad(90 * k)
        u = np.array((math.sin(a), math.cos(a), 0))
        prism(M, [(A - .004, 0), (.140, 0), (.140, .012), (A + .006, .105), (A - .004, .105)], vec(u[0], -u[1], 0), Z_, .008, tuple(np.array((0, 0, BH + .020)) - .004 * np.array((math.cos(a), -math.sin(a), 0))), G_, .0015)


def post_side(k):
    """One flat side of the post: water marks, rust climbing from the foot, scratches, what is left of old stickers."""
    def art(d):
        g = np.random.default_rng(200 + k)
        d.m["tone"] = np.full_like(d.x, .5)
        top_, bot = .5 * d.t, -.5 * d.t
        for i in range(5):
            weep(d, "stain", [(g.uniform(-.03, .03), g.uniform(-.9, 1.0))], (.2, .9), (.004, .010), g.uniform(.15, .35))
        d.stain(0, bot, .10 * K, 1.0)
        for i in range(6):                                                    # chips down to the steel
            q = d.disc(g.uniform(-.4, .4) * d.w, g.uniform(-.46, .1) * d.t, g.uniform(.003, .008) * K)
            d.paint("cut", q + .0013 * K * noise2(d, .012, 3), .95, .0006)
        d.scrapes(7, (.02 * K, .10 * K), (.0005 * K, .0014 * K))
        if k in (1, 2):                                                       # something with claws leaned here
            for i in range(3):
                x0, z0 = (-.020 + .018 * i) * K, (.62 + .03 * i) * K
                q = np.abs(d.path([(x0, z0), (x0 + .010 * K, z0 - .16 * K), (x0 + .004 * K, z0 - (.34 - .05 * i) * K)])) - .0022 * K
                d.sink(q, .0016, .0012), d.paint("cut", q, 1, .0008)
        if k in (6, 3):                                                       # old sticker, mostly scraped off
            q = np.maximum(d.box(0, .16 * K, .050 * K, .080 * K), -(noise2(d, .03, 4) * .05 * K + d.x * .5 + .004 * K))
            d.paint("decal", q, .55, .0008)
    return art


def post(M, S):
    z0 = BH + .018
    for k in range(8):
        s, c, yaw = facet(k)
        pan(M, S, s * (A - .012), c * (A - .012), (z0 + ZT) / 2, FW + .0004, ZT - z0, G_, post_side(k), .012, "front", bev=.0030, step=.16, lip=.006, yaw=yaw, seed=80 + k)
    R = A / math.cos(math.pi / 8)
    turnpart(M, [(R * 1.02, ZT - .030), (R * 1.03, ZT - .012), (R * 1.0, ZT + .004), (.072, ZT + .060), (.066, ZT + .064), (.064, ZT + .070)], (0, 0, 0), Z_, G_, 32, caps=(False, False))
    P = [(0, 0, ZT + .05), (0, 0, 3.4), (0, 0, 4.55), (0, .10, 5.06), (0, .42, 5.38), (0, .94, 5.445)]
    run(M, P, lambda k: .0635 - .0265 * k, G_, 24, .40)
    # service door, slightly sprung, and its lock
    s, c, yaw = facet(0)
    def door(d):
        d.m["tone"] = np.full_like(d.x, .5)
        d.groove(np.abs(d.rim - .006 * K), .0012 * K, .0010)
        q = np.abs(d.path([(-.012 * K, .066 * K), (.012 * K, .066 * K), (0, .090 * K), (-.012 * K, .066 * K)])) - .0016 * K
        d.paint("decal", d.box(0, .076 * K, .042 * K, .044 * K), .9), d.paint("accent", d.box(0, .076 * K, .038 * K, .040 * K), 1)
        d.paint("decal", q, 1, .0004)
        d.paint("decal", np.abs(d.path([(.002 * K, .084 * K), (-.003 * K, .076 * K), (.003 * K, .076 * K), (-.002 * K, .068 * K)])) - .0011 * K, 1, .0004)
        d.scrapes(5, (.02 * K, .07 * K), (.0005 * K, .0014 * K)), d.stain(0, -.12 * K, .05 * K, .8)
    pan(M, S, 0, A + .0005, .80, .062, .34, G_, door, .007, "front", bev=.0016, step=.1, lip=.004, seed=90, tilt=.6)
    turnpart(M, [(.0085, 0), (.0085, .0040), (.0070, .0050), (.0030, .0050), (.0030, .0010), (0, .0010)], (0, A + .0085, .690), MUZZLE, "steel", 18)
    for f in (.955, .645):
        turnpart(M, [(.0050, 0), (.0046, .0022), (0, .0028)], (.020, A + .0075, f), MUZZLE, "steel", 10)
    # clamps, the lamp's number on the lowest
    for z, h in ((3.02, .030), (3.62, .024), (3.50, .024)):
        r = .0635 - .0265 * max(0, (z - ZT) / 3.7) + .0006
        turnpart(M, [(r, -h / 2), (r + .0030, -h / 2 + .001), (r + .0030, h / 2 - .001), (r, h / 2)], (0, 0, z), Z_, "steel", 28, caps=(False, False))
        cube(M, 0, -r - .012, z, .026, .024, h * .9, "steel", .002), turnpart(M, [(.0055, -.022), (.0055, .022), (0, .022)], (0, -r - .014, z), X_, "steel", 8)
    pan(M, S, 0, .062, 3.02, .115, .165, "white_", lambda d: (d.groove(np.abs(d.rim - .006 * K), .0014 * K, .0006), d.paint("decal", np.abs(d.rim - .010 * K) - .0012 * K, .9), d.text("L", 0, .040 * K, .040 * K, 0, "decal", .20), d.text("214", 0, -.026 * K, .040 * K, 0, "decal", .20), d.scrapes(5, (.02 * K, .07 * K), (.0005 * K, .0014 * K))), .003, "front", bev=.001, step=.2, lip=.003, seed=91)


# --------------------------------------------------------------------- poster ---
PZ, PH = 1.545, .50                                                           # middle and height before it was torn


def poster_art(k, h):
    def art(d):
        d.m["tone"] = np.full_like(d.x, .7)
        d.x = d.x + k * FW * K                                                # measured on the whole poster, not on this side of the post
        d.y = d.y + (PH - h) / 2 * K
        d.paint("accent", d.box(0, .172 * K, 6 * FW * K, .100 * K), 1, .0006)
        d.text("EVACUATE", 0, .186 * K, .034 * K, 0, "rubber", .19)
        d.text("THE CITY", 0, .143 * K, .022 * K, 0, "rubber", .17)
        d.m["accent"] = d.m["accent"] * (1 - np.clip(d.m.pop("rubber"), 0, 1))
        d.text("NORTH GATE", 0, .088 * K, .0225 * K, 0, "decal", .18)
        d.paint("decal", d.box(-.030 * K, .010 * K, .110 * K, .028 * K), 1, .0006)
        d.paint("decal", np.maximum(-(d.x - .022 * K), np.abs(d.y - .010 * K) * .80 + (d.x - .092 * K) * .60), 1, .0006)
        d.text("GO ON FOOT", 0, -.075 * K, .020 * K, 0, "decal", .17), d.text("BRING WATER", 0, -.112 * K, .020 * K, 0, "decal", .17), d.text("DO NOT WAIT", 0, -.150 * K, .020 * K, 0, "decal", .17)
        for x, y in ((-.12, .05), (.05, -.05), (.10, .15), (-.05, -.18)):
            d.stain(x * K, y * K, .06 * K, .7)
        for y, t in ((.115, .12), (.040, -.20), (-.045, .10)):                 # folds
            d.groove(np.abs(d.y - y * K - t * d.x), .0010 * K, .0007)
    return art


def poster(M, S):
    # one piece on each flat side; the lower right was ripped away: (height, corners off at the bottom left and right)
    for k, h, bl, br in ((-2, .492, .012, .006), (-1, .470, .0, .034), (0, .438, .010, .022), (1, .352, .0, .066), (2, .245, .008, .050)):
        s, c, yaw = facet(k)
        out = A + .0012
        pan(M, S, s * out, c * out, PZ + PH / 2 - h / 2, FW + .0006, h, "paper", poster_art(k, h), .0009, "front", bev=.0001, step=.06, lip=.001, yaw=yaw, seed=400 + k, cut=(0, 0, bl, br))
    # corner that came loose and curls away from the post
    s, c, yaw = facet(2)
    o = place((s * (A + .0015), c * (A + .0015), PZ + .10), yaw)
    V, F, uv = [], [], []
    N = 12
    for i in range(N + 1):
        t = i / N
        for j, z in enumerate(np.linspace(.0, .150, 7)):
            a = t * 2.4 * (1 - .35 * j / 6)
            V.append(g3(*o(FW / 2 - .002 + .042 * math.sin(a), .042 * (1 - math.cos(a)), z - .02 * t * t)))
    for i in range(N):
        for j in range(6):
            q = [i * 7 + j, (i + 1) * 7 + j, (i + 1) * 7 + j + 1, i * 7 + j + 1]
            F.append(q), uv.append([(.012 * (v // 7) * K, .025 * (v % 7) * K) for v in q])
    M.add(V, F, uv, "paper", RT), M.add([v - np.array((0, 0, 0)) + o.F * -.0006 * K for v in V], [f[::-1] for f in F], [z[::-1] for z in uv], "paper", RT)
    # tape
    for k, a, z, spin, L in ((-2, -.012, .244, 38, .085), (0, .0, .248, 4, .070), (2, .006, .246, -32, .075), (-2, -.010, -.215, -36, .080), (-1, .010, -.240, 82, .060)):
        s, c, yaw = facet(k)
        out = A + .0030
        pan(M, S, s * out + a * c, c * out - a * s, PZ + z, min(L, FW * 1.02), .030, "tape_", lambda d: d.scrapes(4, (.01 * K, .03 * K), (.0004 * K, .001 * K)), .0007, "front", bev=.0002, step=.05, lip=.002, yaw=yaw, spin=spin * .25, seed=430 + k)


# ----------------------------------------------------------------------- head ---
def lamp_head(M, S):
    q = place((0, .90, 5.436), 0, 5, 3)
    st = [(-.02, .058, .058, 0), (.03, .070, .064, 0), (.075, .120, .068, .002), (.16, .235, .070, .003), (.30, .270, .068, .003), (.50, .268, .060, .000), (.66, .235, .048, -.004), (.705, .190, .036, -.008), (.715, .165, .026, -.010)]
    grid_tube(M, [[np.array(g3(*q(a, y, b + z))) for a, b in rounded(w, h, min(w, h) * .42, 4)] for y, w, h, z in st], G_, RT)
    turnpart(M, [(.045, 0), (.047, .002), (.047, .040), (.045, .042)], q(0, -.055, 0), q.F, "steel", 26, caps=(False, False))
    for s in (-1, 1):
        turnpart(M, [(.0065, 0), (.0065, .006), (0, .006)], q(s * .030, -.034, .034), q.Z, "steel", 6)
    for i in range(11):                                                       # cooling ribs, two of them bent
        a = (i - 5) * .0205
        r = sub(q, a, .40, .036, 0, 0, (0, 0, 0, 14, 0, 0, 0, 0, -20, 0, 0)[i])
        bx(M, r, 0, 0, .006, .0045, .30 - .05 * abs(i - 5) / 5, .026, G_, .0014, 2)
    turnpart(M, [(.026, 0), (.028, .004), (.028, .016), (.024, .030), (.012, .036), (0, .037)], q(0, .155, .034), q.Z, "pl_grey", 24)       # daylight sensor
    # underneath: frame, dead LED board
    z = -.036
    for s in (-1, 1):
        bx(M, q, s * .112, .40, z, .016, .43, .018, "pl_black", .003, 2), bx(M, q, 0, .40 + s * .207, z, .208, .016, .018, "pl_black", .003, 2)
    o = sub(q, 0, .40, z + .004)
    def board_(d):
        d.m["tone"] = np.full_like(d.x, .5)
        for a in range(4):
            for b in range(8):
                c = ((a - 1.5) * .046 * K, (b - 3.5) * .046 * K)
                d.paint("trim", d.disc(*c, .0165 * K), .8, .0006)
                if (a, b) in ((2, 5), (3, 5), (2, 6)):                          # burnt out
                    d.paint("rubber", d.disc(*c, .026 * K) + .004 * K * noise2(d, .02, 3), 1, .004)
        for a in range(3):
            d.groove(np.abs(d.x - (a - 1) * .046 * K), .0010 * K, .0006)
    pan(M, S, *q(0, .40, z + .008), .206, .398, "pcb", board_, .003, "down", bev=.0008, step=.1, lip=.004, tilt=0, seed=95)
    for a in range(4):
        for b in range(8):
            if (a, b) in ((2, 5), (1, 2)):
                continue
            turnpart(M, [(.0130, 0), (.0128, .0025), (.0095, .0068), (.0045, .0090), (0, .0095)], o((a - 1.5) * .046, (b - 3.5) * .046, -.0005), -q.Z, "lens", 14, caps=(False, False), wear=False)
    # what is left of the glass: long splinters held by the frame, cracks between them
    g = np.random.default_rng(5)
    zc = z - .0075
    hx, hy = .104, .200
    c0 = np.array((.028, .062))
    n = 15
    rim, inn = [], []
    for i in range(n + 1):
        a = 2 * math.pi * (i % n) / n + .2
        d_ = np.array((math.cos(a), math.sin(a)))
        t = min(((hx if d_[0] > 0 else -hx) - c0[0]) / d_[0] if abs(d_[0]) > 1e-6 else 9, ((hy if d_[1] > 0 else -hy) - c0[1]) / d_[1] if abs(d_[1]) > 1e-6 else 9)
        rim.append(c0 + d_ * t)
        inn.append(c0 + d_ * t * (.30, .62, .24, .55, .18, .48, .70, .26, .40, .16, .58, .33, .66, .22, .50)[i % n])
    p3 = lambda p, dz=0: q(p[0], .40 + p[1], zc + dz)
    for i in range(n):
        if i in (3, 11):
            continue
        a, b, c, d = rim[i], rim[i + 1], inn[i + 1], inn[i]
        tip = (c + d) / 2 if np.linalg.norm(c - d) < .02 else (c if i % 2 else d)
        c, d = tip + (c - tip) * .15, tip + (d - tip) * .15
        pane(S, [p3(a), p3(b), p3(c), p3(d)])
        for u, v in ((a, d), (b, c), (d, c)):                                 # bright broken edges
            run(M, [p3(u), p3(v)], .0011, "edge_", 4)
        for k in range(2):                                                    # crazing inside the splinter
            t1, t2 = g.uniform(.2, .8), g.uniform(.15, .85)
            u, v = a + (b - a) * t1, (a + (d - a) * t2 if k else b + (c - b) * t2)
            m = (u + v) / 2 + g.normal(0, .004, 2)
            run(M, [p3(u, -.0004), p3(m, -.0004), p3(v, -.0004)], .0006, "edge_", 4)


tinted("pcb", (.030, .034, .036), (.045, .050, .052), .55, 20, .0002)
tinted("lens", (.36, .37, .33), (.44, .44, .38), .22, 8, .0001)
tinted("edge_", (.60, .70, .70), (.74, .82, .82), .25, 30, .0001)


def build_street_lamp():
    paints = daily(galv_=((.265, .280, .290), (.205, .218, .228)))
    return build_place("Street Lamp", 2.5, {"street_lamp_post": lambda M, S: (base(M, S), post(M, S)), "street_lamp_head": lambda M, S: (lamp_head(M, S), poster(M, S))}, res=1000, use=("concrete", "rusty", "paper", "pcb", "lens", "edge_", *PLASTIC), paints=paints,
                       walls=dict(CASES, tape_=((.340, .345, .335), (.270, .275, .268), (.1, .1, .1))), glass=((.62, .72, .72), .16, .08), paper=((.62, .59, .50), (.52, .48, .39)),
                       accent=((.52, .060, .035), (.42, .045, .028)), mark=(.040, .042, .050), wear=.0022, dusty=.10, dustcol=(.36, .33, .28), dirt=(.075, .065, .055))


if __name__ == "__main__":
    finish(build_street_lamp(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
