# needs: home
# ============================================================================
#  GUN LOCKBOX  (id: gun_lockbox)   40 cm long, open and empty
#  Pressed steel box and lid, keypad with a green light, foam with the shape of
#  a pistol cut out of it - somebody already took it. Bones: root, lid
# ============================================================================
ID = "gun_lockbox"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, H, LH, OPEN = .40, .270, .088, .046, 106                                  # width, depth, height of the box, of the lid, how far it stands open
STAY = ((.093, H - .014), -.062)                                                # gas stays: (distance, height) on the box, distance on the lid
PISTOL = [(-.114, .026), (-.114, .063), (-.100, .067), (.092, .067), (.101, .060), (.098, .040), (.113, .029), (.099, .012), (.119, -.066), (.112, -.077), (.072, -.083), (.064, -.076), (.050, -.012), (.036, -.026), (.008, -.027), (-.006, -.014), (-.010, .018), (-.030, .027)]


def box_(M, S):
    q = place((0, 0, 0))
    folded(M, q, W, D, .012, [(.006, .006), (.0015, .0075), (0, .012), (0, H - .003), (.0012, H), (.0085, H), (.0095, H - .0012), (.0095, H - .006), (.0030, H - .007), (.0030, .012)], "gun", floor=("first",))
    for a in (-1, 1):
        for b in (-1, 1):
            turnpart(M, [(0, 0), (.011, 0), (.012, .002), (.010, .008), (0, .008)], (a * (W / 2 - .035), b * (D / 2 - .035), 0), Z_, "hose", 18)
    # pressed line round the body, rivets at the hinge
    for s in (-1, 1):
        run(M, [(s * (W / 2 + .0004), -D / 2 + .03, .052), (s * (W / 2 + .0004), D / 2 - .03, .052)], .0016, "gun", 6)
    # keypad block: sloping face with twelve rubber keys, light, key lock
    y0, w = D / 2, .235
    prism(M, [(-.002, .010), (.040, .010), (.045, .016), (.045, .026), (.010, .079), (.004, .082), (-.002, .082)], MUZZLE, Z_, w, (w / 2, y0, 0), "gun", .0022, 3)
    a = math.atan2(.053, .035)
    mid = np.array((0, y0 + .0275, .0525))
    u, n = np.array((0, -math.cos(a), math.sin(a))), np.array((0, math.sin(a), math.cos(a)))
    P = lambda x, v, h=0: tuple(mid + np.array((x, 0, 0)) + u * v + n * h)
    U_, N_ = vec(0, -u[1], u[2]), vec(0, -n[1], n[2])
    face(M, S, g3(*P(0, 0, .0002)), X_, U_, (w - .014) * K, .054 * K, "black_", lambda d: (d.text("ENTER CODE", -.0475 * K, .0225 * K, .0045 * K, 0, "decal", .16), d.scuffs(6, (.01 * K, .04 * K)), d.stain(-.03 * K, 0, .03 * K, .7)), .0012 * K, bone=RT, bev=.0003 * K, step=.05 * K, lip=.003 * K)
    keys = "12345C67890#"
    for i, c in enumerate(keys):
        x, v = -.094 + .0215 * (i % 6), .0085 - .0195 * (i // 6)
        worn = c in "1479"
        box(M, (g3(*P(x, v, .0025)), X_, U_, N_), (.0175 * K, .0150 * K, .0050 * K), "keys", RT, .0016 * K, 3)
        face(M, S, g3(*P(x, v, .0048)), X_, U_, .0142 * K, .0118 * K, "keys", lambda d, c=c, worn=worn: (d.text(c, 0, 0, .0080 * K, 0, "decal", .18), d.scuffs(6, (.002 * K, .008 * K)) if worn else None), .0006 * K, bone=RT, bev=.0002 * K, step=.01 * K, lip=.001 * K)
    for x, m, r in ((.052, "green", .0048), (.052, "deadred", .0034)):
        v = .010 if m == "green" else -.010
        turnpart(M, [(r + .0026, 0), (r + .0026, .0018), (r + .0008, .0026), (r, .0014)], P(x, v, .0010), N_, "steel", 22, caps=(False, False))
        turnpart(M, [(r, 0), (r * .92, .0022), (r * .55, .0040), (0, .0046)], P(x, v, .0010), N_, m, 18, wear=False)
    turnpart(M, [(.0135, 0), (.0135, .0022), (.0115, .0034), (.0100, .0034), (.0095, .0026), (0, .0026)], P(.090, 0, .0010), N_, "steel", 30)
    box(M, (g3(*P(.090, 0, .0036)), unit(X_ * .5 + U_ * .87), np.cross(N_, unit(X_ * .5 + U_ * .87)), N_), (.0075 * K, .0014 * K, .0010 * K), "black_", RT, .0002 * K, 1)
    pan(M, S, .0, y0 + .0452, .0205, .115, .0075, "steel", lambda d: d.text("S/N 40-11729   9MM", 0, 0, .0042 * K, 0, "decal", .16), .0006, bev=.0002, step=.05)
    # bolts that lock the lid, drawn back
    for s in (-1, 1):
        cube(M, s * .150, D / 2 - .011, H - .012, .032, .010, .020, "steel", .0016, 2)
        turnpart(M, [(.0042, 0), (.0042, .007), (.0034, .0082), (0, .0082)], (s * .134, D / 2 - .011, H - .012), X_ * -s, "steel", 14)


def inside(M, S):
    q = place((0, 0, 0))
    iw, il = W - .0072, D - .0072
    c = (-.052, .030)                                                         # where the pistol lay
    pistol = smoothed([(a * 1.02 + c[0], b * 1.02 + c[1]) for a, b in PISTOL], .0060)
    mag = lambda x, y, rot=0: smoothed([((a * math.cos(rot) - b * math.sin(rot)) + x, (a * math.sin(rot) + b * math.cos(rot)) + y) for a, b in ((-.018, -.060), (.018, -.060), (.021, .060), (-.015, .060))], .0050)
    circle = lambda x, y, r, n=14: [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    rounds = [(-.160 + .0155 * i, -.102 + .0155 * j) for j in range(2) for i in range(7)]
    holes = [(pistol, .034), (mag(.105, .035), .022), (mag(.152, .035), .022), (circle(.1285, .034, .0085, 16), .020)][:3] + [(circle(x, y, .0056, 12), .022) for x, y in rounds]
    holes += [(smoothed([(.028, -.108), (.170, -.108), (.170, -.078), (.028, -.078)], .008), .018)]
    foam(M, q, rounded(iw, il, .010), holes, H - .010, "foam")
    # one magazine left, five cartridges, the cleaning brush
    m = place((.152 + .0015, .035, H - .010 - .012), 0, 0, 0)
    prism(M, [(-.0155, -.057), (.0150, -.057), (.0185, .050), (.0150, .057), (-.0115, .057)], m.X, m.F, .0205, m(0, 0, .0105), "steel", .0022, 2)
    prism(M, [(-.0180, -.0595), (.0175, -.0595), (.0175, -.0530), (-.0180, -.0530)], m.X, m.F, .0235, m(0, 0, .0120), "black_", .0016, 2)
    for i in range(5):
        cube(M, .152 + .0055, .035 - .036 + .017 * i, H - .010 - .0013, .0040, .0050, .0006, "black_", .0002)
    turnpart(M, [(0, -.0085), (.0048, -.0085), (.0048, .0060), (.0044, .0062)], m(-.0010, .064, 0), m.X, "brass", 14)
    for i in (0, 1, 3, 9, 12):
        x, y = rounds[i]
        turnpart(M, [(0, 0), (.0043, 0), (.0049, .0006), (.0049, .0014), (.0042, .0019), (.0048, .0026), (.0048, .0150), (0, .0150)], (x, y, H - .010 - .0118), Z_, "brass", 16)
        turnpart(M, [(0, .0151), (.0022, .0151), (.0022, .0152)], (x, y, H - .010 - .0118), Z_, "steel", 10)
    y = -.093
    run(M, [(.036, y, H - .0215), (.112, y, H - .0215)], .0052, "red_", 12)
    run(M, [(.112, y, H - .0215), (.166, y, H - .0215)], .0014, "steel", 6)
    for i in range(16):                                                       # bristles
        for a in range(8):
            t = a * math.pi / 4 + i * .4
            x = .122 + .0026 * i
            run(M, [(x, y, H - .0215), (x, y + .0058 * math.cos(t), H - .0215 + .0058 * math.sin(t))], .00055, "brass", 3, ends=(False, False))
    # note that stayed behind
    pan(M, S, -.098, -.012, H - .0094, .058, .030, "paper", lambda d: (d.text("IN CASE", 0, .006 * K, .0070 * K, 0, "decal", .15), d.text("I AM LATE  - DAD", 0, -.006 * K, .0048 * K, 0, "decal", .15)), .0006, "up", bev=.0001, step=.02, lip=.001, yaw=-11)


def lid(M, S):
    b = "lid"
    t = rad(OPEN)
    hinge = (0, -D / 2 - .002, H + .002)
    q0 = basis(hinge, (1, 0, 0), (0, math.cos(t), math.sin(t)))
    q = lambda a, l, c: q0(a, l + D / 2 + .002, c)
    q.X, q.F, q.Z = q0.X, q0.F, q0.Z
    folded(M, q, W, D, .012, [(.0030, .004), (.0030, .0005), (.0012, 0), (0, .0012), (0, LH - .008), (.0024, LH - .0022), (.008, LH)], "gun", b, floor=("last",))
    folded(M, q, W - .006, D - .006, .010, [(.0, .0010), (.0, LH - .004)], "gun", b, floor=("last",), inner=True)
    e = basis(q(0, 0, .022), (-1, 0, 0), tuple(np.array((q0.F[0], -q0.F[1], q0.F[2]))))
    egg_crate(M, e, W - .012, D - .012, .020, "foam", .0243, 4, b)
    # raised field on top, name plate, sticker, scratches
    c = np.array(g3(*q(0, 0, LH + .0002)))
    u = -q.F                                                                  # upright for somebody standing behind the open lid
    up_ = q.F
    n = q.Z
    r = np.cross(up_, n)
    face(M, S, c, r, up_, (W - .070) * K, (D - .070) * K, "gun", lambda d: (d.text("PRIVATE", -.075 * K, .070 * K, .016 * K, 0, "decal"), warn(d, .118, .062, .020), d.text("KEEP LOCKED", .118 * K, .040 * K, .0062 * K, 0, "decal", .17), d.scuffs(16, (.02 * K, .12 * K)), d.scrapes(14, (.02 * K, .12 * K), (.0004 * K, .0014 * K)), flake(d, .25, .06, "trim", streaks=0)), .0016 * K, cut=.010 * K, bone=b, bev=.0006 * K, step=.05 * K, lip=.004 * K)
    # catches, hinge, strut
    for s in (-1, 1):
        p = q(s * .150, D / 2 - .012, .004)
        box(M, (g3(*p), q.X, q.F, q.Z), (.026 * K, .0050 * K, .030 * K), "steel", b, .0010 * K, 1)
        box(M, (g3(*q(s * .150, D / 2 - .012, -.014)), q.X, q.F, q.Z), (.026 * K, .0050 * K, .010 * K), "steel", b, .0010 * K, 1)
        box(M, (g3(*q(s * .141, D / 2 - .012, -.006)), q.X, q.F, q.Z), (.008 * K, .0050 * K, .010 * K), "steel", b, .0008 * K, 1)
    for i in range(-3, 4):
        k = i * .048
        turnpart(M, [(.0052, -.0225), (.0052, .0225)], (k, hinge[1] - .002, hinge[2]), X_, "steel" if i % 2 else "gun", 14, b if i % 2 else RT)
    for s in (-1, 1):
        turnpart(M, [(0, 0), (.0070, .0006), (.0070, .0026), (.0052, .0038)], (s * .168, hinge[1] - .002, hinge[2]), X_ * -s, "steel", 14)
        a_, b_ = np.array((s * (W / 2 - .008), *STAY[0])), np.array(q(s * (W / 2 - .008), STAY[1], .012))      # gas stay: long enough to fold flat when the lid shuts
        d_ = b_ - a_
        run(M, [tuple(a_), tuple(a_ + d_ * .57)], .0042, "black_", 12, bone="stay")
        turnpart(M, [(.0042, 0), (.0050, .0006), (.0050, .0050), (.0026, .0062)], tuple(a_ + d_ * .555), unit(vec(0, -d_[1], d_[2])), "steel", 12, "stay")
        run(M, [tuple(a_ + d_ * .43), tuple(b_)], .0021, "steel", 10, bone="rod")
        for p, bn in ((a_, RT), (b_, b)):
            turnpart(M, [(0, -.0050), (.0046, -.0038), (.0058, 0), (.0046, .0038), (0, .0050)], tuple(p), X_, "steel", 12, bn)


def tether(M, S):
    """Steel cable that ties the box to a bed frame, now lying loose."""
    x = -W / 2
    cube(M, x - .002, -.060, .030, .006, .034, .030, "steel", .0016, 2)
    P = [(x - .008, -.060, .030), (x - .030, -.056, .022), (x - .060, -.020, .0042), (x - .058, .060, .0036), (x - .010, .150, .0036), (.060, .205, .0036), (.130, .185, .0036), (.150, .200, .0036), (.170, .225, .0040), (.150, .245, .0036), (.128, .226, .0050), (.140, .196, .0072), (.150, .190, .0072)]
    run(M, P, .0026, "cable_", 9, .030)
    c, d = np.array((.139, .1935, .0050)), unit(vec(.7, .25, 0))
    turnpart(M, [(.0040, -.010), (.0062, -.0085), (.0062, .0085), (.0040, .010)], tuple(c), d, "steel", 14)
    turnpart(M, [(.0036, 0), (.0052, .001), (.0052, .012), (.0036, .014)], (x - .006, -.060, .030), -X_, "steel", 14)


def build_gun_lockbox():
    NATURE["foam"] = lambda G: lambda N: dict(color=N.mix(N.mul(N.attr("wear"), .5), N.mix(N.step(.35, .65, N.noise(240, 3)), (.018, .019, .022), (.044, .046, .050)), (.09, .09, .095)), rough=.97, metal=0.0, height=N.add(N.mul(N.noise(260, 2), .0016), N.mul(N.noise(20, 4), .0006)), round=0)
    paints = {"red_": ((.42, .035, .028), (.32, .025, .020)), "white_": ((.62, .60, .55), (.50, .49, .45)), "black_": ((.034, .034, .036), (.022, .022, .024)), "keys": ((.115, .118, .125), (.085, .088, .094)), "cable_": ((.24, .24, .25), (.17, .17, .18)), "badge": ((.5, .5, .5), (.4, .4, .4))}
    return build_place("Gun Lockbox", .215, {"lockbox_all": lambda M, S: (box_(M, S), inside(M, S), lid(M, S), tether(M, S))}, [(RT, None, (0, 0, 0), (0, 0, .1)), ("lid", RT, (0, -D / 2 - .002, H + .002), (0, -D / 2 - .04, H + .12)), ("stay", RT, (0, *STAY[0]), (0, 0, H + .02)), ("rod", "stay", (0, -.169, .159), (0, -.20, .18))], res=1700, use=("foam", "paper"), paints=paints,
                       lamps_={"green": (.10, 1.0, .22), "deadred": (.02, .001, .001)}, mark=(.62, .62, .58), accent=((.62, .40, .035), (.50, .31, .028)), wear=.004, dusty=.12, dark=((.052, .055, .060), (.078, .081, .088)))


if __name__ == "__main__":
    finish(build_gun_lockbox(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
