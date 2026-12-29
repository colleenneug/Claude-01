# needs: home
# needs: household
# ============================================================================
#  DESK  (id: desk)   corner study desk, 2.4 m by 2.2 m
#  Light wood top on a steel frame with two drawer units. Homework stopped in
#  the middle: laptop open on an alert, books and papers everywhere, the lamp
#  still on, the swivel chair shoved back. The long side stands to the wall
#  behind, the short one runs forward on the left. Bone: root
# ============================================================================
ID = "desk"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, D, T = 2.40, 2.20, .720                                                    # footprint, height of the top
A, B = .72, .66                                                               # depth of the long side, width of the short one
TT = .032


def furniture(M, S):
    x0, x1, b, f = -W / 2, W / 2, -D / 2, D / 2
    # tops: the long board, the short one, a joint between them, a pale edge band
    cube(M, 0, b + A / 2, T - TT / 2, W, A, TT, "pale_x", .005, 3)
    cube(M, x0 + B / 2, (b + A + f) / 2 + .001, T - TT / 2, B, f - b - A - .002, TT, "pale_y", .005, 3)
    # steel frame under it
    leg = .045
    zt = T - TT - .0225
    for x, y in ((x0 + .06, b + .06), (x0 + .06, f - .06), (x0 + B - .06, f - .06), (x1 - .06, b + .06), (x1 - .06, b + A - .06), (x0 + B - .06, b + A - .06)):
        cube(M, x, y, (T - TT) / 2 + .006, leg, leg, T - TT - .012, "inox", .004, 2)
        turnpart(M, [(0, 0), (.018, 0), (.020, .003), (.020, .010), (.008, .012), (.008, .020)], (x, y, 0), Z_, "pl_black", 16, caps=(True, False))
    for a, c in (((x0 + .06, b + .06), (x1 - .06, b + .06)), ((x0 + B - .06, b + A - .06), (x1 - .06, b + A - .06)), ((x0 + .06, b + .06), (x0 + .06, f - .06)), ((x0 + B - .06, b + A - .06), (x0 + B - .06, f - .06)), ((x0 + .06, f - .06), (x0 + B - .06, f - .06)), ((x1 - .06, b + .06), (x1 - .06, b + A - .06))):
        l = math.dist(a, c) - leg
        along = abs(a[0] - c[0]) > .01
        cube(M, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, zt, l if along else .030, .030 if along else l, .045, "inox_x", .003, 2)
    cube(M, .05, b + .030, .50, W - .20, .016, .30, "pale_x", .003, 2)       # modesty board at the wall
    unit_(M, S, place((x1 - .335, b + A - .055, 0)), .40, A - .10, 1)
    unit_(M, S, place((x0 + B - .055, f - .345, 0), -90), .40, B - .11, 2)
    # cable grommet, socket strip on the frame, wires that go down to it
    turnpart(M, [(.040, 0), (.040, .002), (.036, .003), (.028, .003), (.026, .001)], (.62, b + .075, T), Z_, "pl_black", 28, caps=(False, False))
    turnpart(M, [(.027, .0008), (0, .0008)], (.62, b + .075, T), Z_, "dark", 20, wear=False)
    cube(M, .35, b + .055, .12, .34, .050, .038, "pl_white", .006, 2)
    for i in range(5):
        turnpart(M, [(.0165, 0), (.0165, .0012), (.013, .0012), (.012, .0004), (0, .0004)], (.23 + .06 * i, b + .055, .139), Z_, "pl_grey", 18, wear=False)
        if i in (1, 3):
            cube(M, .23 + .06 * i, b + .055, .160, .030, .030, .040, "pl_black", .006, 2)
    run(M, [(.29, b + .055, .178), (.29, b + .06, .24), (.42, b + .09, .30), (.60, b + .075, .52), (.62, b + .075, T + .004), (.60, b + .13, T + .006), (.42, b + .165, T + .005), (.335, b + .185, T + .006)], .0032, "pl_black", 7, .05)
    run(M, [(.41, b + .055, .178), (.42, b + .07, .22), (.30, b + .10, .10), (.10, b + .12, .010), (-.40, b + .16, .006), (-.60, b + .10, .02)], .0035, "pl_white", 7, .06)


def unit_(M, S, q, w, l, seed):
    """Drawer unit on castors, front face at q."""
    h0, h1 = .058, T - TT - .055
    t = .018
    for s in (-1, 1):
        bx(M, q, s * (w / 2 - t / 2), -l / 2, (h0 + h1) / 2, t, l, h1 - h0, "pale_y" if abs(q.F[1]) > .5 else "pale_x", .002, 2)
        for e in (-.06, -l + .06):
            turnpart(M, [(0, -.010), (.022, -.010), (.0245, -.007), (.0245, .007), (.022, .010), (0, .010)], q(s * (w / 2 - .055), e, .0246), q.X, "pl_black", 18)
            bx(M, q, s * (w / 2 - .055), e, .044, .034, .034, .030, "pl_black", .004, 2)
    for z in (h0 + t / 2, h1 - t / 2):
        bx(M, q, 0, -l / 2, z, w - 2 * t - .001, l - .002, t, "pale_x", .002, 2)
    bx(M, q, 0, -l + .005, (h0 + h1) / 2, w - 2 * t, .008, h1 - h0 - 2 * t, "pale_z", .001)
    hs = np.array((.27, .165, .125))
    hs = hs / hs.sum() * (h1 - h0 - .008)
    z = h0 + .004
    for i, k in enumerate(hs):
        out = {(1, 1): .13, (1, 2): .02, (2, 0): .05}.get((seed, i), 0)
        o = sub(q, 0, out, z + k / 2)
        bx(M, o, 0, .010, 0, w - .004, .019, k - .005, "pale_x", .003, 2)
        bar_handle(M, sub(o, 0, .0195, k / 2 - .045), .16, "inox_x")
        if out:
            for s in (-1, 1):
                bx(M, o, s * (w / 2 - .034), -l * .45, -.010, .012, l * .84, k - .045, "pale_x", .0015)
            bx(M, o, 0, -l * .45, -k / 2 + .022, w - .070, l * .84, .006, "pale_x", .001)
        if out > .1:                                                          # rummaged through: folders on end, a cable
            g = np.random.default_rng(3)
            for j in range(9):
                bx(M, sub(o, -.13 + .026 * j, -.13, -.004, g.uniform(-4, 4), 0, g.uniform(-9, 9)), 0, 0, 0, .004 + .004 * (j % 3), .22, .105, ("cover8", "cover2", "paper", "cover4")[j % 4], .001)
        z += k


def swell(d):
    """A page of homework: ruled lines, sums, one red tick."""
    g = d.rng
    d.paint("trim", np.abs(d.x + d.w * .36) - .0006 * K, .6)
    for j in range(11):
        y = d.t * (.36 - .072 * j)
        d.paint("trim", np.abs(d.y - y) - .0004 * K, .35)
        x = -d.w * .32
        while x < d.w * .30 and j not in (2, 10):
            l = g.uniform(.008, .026) * K
            if g.uniform() < .82:
                d.paint("decal", d.box(x + l / 2, y + .0030 * K, l, .0028 * K), .75, .0006)
            x += l + .006 * K
    d.paint("accent", d.path([(d.w * .30, -d.t * .30), (d.w * .335, -d.t * .345), (d.w * .42, -d.t * .22)]) - .0014 * K, .9)


def homework(M, S):
    b, x0 = -D / 2, -W / 2
    t = place((0, 0, T + .0004))
    g = np.random.default_rng(8)
    lap = sub(t, .12, b + .375, 0, -6)
    laptop(M, S, lap, 124, page=alert_page)
    m = sub(t, .395, b + .43, 0, 14)                                          # mouse on a mat
    bx(M, sub(m, 0, .01, .0012), 0, 0, 0, .20, .24, .0024, "cover6", .0008, 1)
    R = [[np.array(g3(*m(u, y, .0026 + h / 2 + v))) for u, v in rounded(w, h, min(w, h) * .45, 4)] for y, w, h in ((-.050, .034, .012), (-.044, .050, .022), (-.020, .058, .033), (.012, .057, .032), (.040, .050, .021), (.051, .032, .010))]
    grid_tube(M, R, "pl_black", RT)
    turnpart(M, [(0, -.003), (.007, -.003), (.007, .003), (0, .003)], m(0, .026, .029), m.X, "pl_grey", 14, wear=False)
    # lamp in the corner, still on
    desk_lamp(M, sub(t, x0 + .20, b + .20, 0, -38), .135, .30)
    # books: a stack, one fallen fan, one open on the short side with the exercise book beside it
    z = 0
    for i, (w, l, h, m_) in enumerate(((.225, .300, .026, "cover3"), (.215, .285, .034, "cover4"), (.200, .270, .020, "cover8"), (.175, .245, .030, "cover2"), (.150, .215, .018, "cover1"))):
        book_(M, sub(t, .80 + g.uniform(-.012, .012), b + .24 + g.uniform(-.01, .01), z, 90 + (4, -7, 3, 12, -16)[i]), w, l, h, m_)
        z += h + .0006
    for i, (x, f, a, m_) in enumerate(((-.36, .20, 30, "cover2"), (-.42, .235, 52, "cover3"), (-.46, .29, 78, "cover4"))):
        book_(M, sub(t, x, b + f, .000 + .0125 * i, a, 0, 0), .19, .255, .012, m_)
    open_book(M, S, sub(t, x0 + .33, .10, 0, 82), .20, .275, "cover8")
    q = sub(t, x0 + .36, .52, .0, 104)
    bx(M, q, 0, 0, .0035, .210, .297, .007, "cover3", .001, 1)
    book_(M, sub(t, x0 + .20, .86, 0, 15), .21, .28, .022, "cover1")
    for i, (x, f, a) in enumerate(((x0 + .47, .33, 65), (-.14, b + .56, -18), (.56, b + .60, 12), (-.66, b + .54, 48), (x0 + .44, .83, 100), (x0 + .16, .36, 84))):
        sheet(M, S, sub(t, x, f, .0004 + .0006 * i, a), 0, 0, 0, .210, .297, "paper", swell, "up", .0008, .0002, .3, .001, seed=20 + i)
    # sheets on the floor, a screwed-up one
    for i, (x, f, a) in enumerate(((.62, .02, 25), (.30, .82, -40))):
        sheet(M, S, place((x, f, .0005 + .001 * i), a), 0, 0, 0, .210, .297, "paper", swell, "up", .0010, .0002, .3, .001, seed=30 + i)
    # mug of pencils, some of them out on the desk
    c = sub(t, .56, b + .30, 0)
    turnpart(M, [(0, .004), (.036, .004), (.038, 0), (.040, .003), (.040, .092), (.0385, .095), (.0365, .092), (.0360, .012), (0, .010)], c(0, 0, 0), c.Z, "pl_blue", 30, caps=(False, False))
    pipe(M, c, [(.038, 0, .078), (.058, 0, .076), (.066, 0, .050), (.058, 0, .024), (.038, 0, .020)], .0055, "pl_blue", 10, .012)
    for i, (a, tl, L, m_) in enumerate(((10, 13, .175, "pl_yellow"), (80, 15, .160, "pl_red"), (150, 12, .185, "pl_yellow"), (215, 15, .150, "pl_blue"), (290, 14, .170, "pl_green"), (330, 9, .150, "pl_black"))):
        o = sub(c, .016 * math.cos(rad(a + 180)), .016 * math.sin(rad(a + 180)), .012, a - 90, -tl)
        turnpart(M, [(0, 0), (.0036, 0), (.0036, L - .018), (.0010, L - .003), (0, L)], o(0, 0, 0), o.Z, m_, 6)
    for i in range(8):
        pencil(M, sub(t, x0 + g.uniform(.10, .56), g.uniform(.04, .92), .0045, g.uniform(0, 180)), g.uniform(.12, .18), ("pl_yellow", "pl_red", "pl_blue", "pl_green")[i % 4])
    # ruler, rubber, sharpener, calculator
    bx(M, sub(t, x0 + .52, .62, .0024, 70), 0, 0, 0, .30, .030, .0028, "pl_mint", .0008)
    bx(M, sub(t, x0 + .50, .22, .0064, 30), 0, 0, 0, .042, .018, .012, "pl_white", .003, 2)
    k = sub(t, -.30, b + .47, 0, 22)
    bx(M, k, 0, 0, .007, .078, .150, .014, "pl_black", .004, 2)
    bx(M, k, 0, .050, .0145, .060, .026, .0016, "pl_mint", .0006)
    for j in range(5):
        for i in range(4):
            bx(M, k, -.0235 + .0157 * i, .020 - .019 * j, .0150, .0118, .0125, .0030, "pl_red" if (i, j) == (0, 0) else "pl_grey", .0012)
    # headphones thrown down
    h = sub(t, -.60, b + .24, 0, -20)
    P = [(.082 * math.sin(a), .100 * math.cos(a) * 1.0, .012 + .004 * math.cos(a)) for a in np.linspace(-2.2, 2.2, 25)]
    grid_tube(M, rings_along([g3(*h(*p)) for p in P], lambda i: [(.0055 * K * math.cos(a), .0110 * K * math.sin(a)) for a in np.linspace(0, 6.2832, 11)[:-1]]), "pl_black", RT)
    for s in (-1, 1):
        o = sub(h, s * .078, -.066, .018, s * 28, 0, s * 74)
        turnpart(M, [(0, -.018), (.030, -.018), (.036, -.013), (.036, -.002), (.030, .001), (0, .001)], o(0, 0, 0), o.Z, "pl_grey", 24)
        turnpart(M, [(.018, .000), (.036, .002), (.040, .009), (.034, .015), (.020, .012), (.016, .004), (0, .003)], o(0, 0, 0), o.Z, "seat_", 24, wear=False)


def on_floor(M, S):
    # chair shoved back from the desk, turned toward the door
    swivel_chair(M, place((.36, .42, 0), 148), "seat_", "pl_grey", "chrome", .445, .885, turn_=0)
    # waste basket and what missed it
    q = place((1.02, -.10, 0))
    n = 30
    for k, z in enumerate((.004, .030, .240, .262)):
        r = .105 + .032 * z / .26
        turnpart(M, [(r - .002, z - .004), (r + .002, z - .004), (r + .002, z + .004), (r - .002, z + .004)], q(0, 0, 0), q.Z, "pl_black", 32, caps=(False, False))
    for i in range(n):
        a = 2 * math.pi * i / n
        r0, r1 = .1055, .1365
        pipe(M, q, [(r0 * math.cos(a), r0 * math.sin(a), .004), (r1 * math.cos(a), r1 * math.sin(a), .260)], .0016, "pl_black", 5, ends=(False, False))
    turnpart(M, [(0, .002), (.104, .002), (.104, .005), (0, .005)], q(0, 0, 0), q.Z, "pl_black", 28)
    for i, (x, f, z, r) in enumerate(((1.00, -.10, .20, .050), (1.06, -.13, .22, .046), (1.02, -.05, .235, .044), (.96, -.14, .235, .040), (.90, .10, .040, .042), (1.10, .16, .036, .038))):
        ball_(M, (x, f, z), r, i)
    backpack(M, place((-.24, -.46, 0), 25))


def ball_(M, p, r, seed):
    """Screwed-up sheet of paper."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    g = np.random.default_rng(seed + 40)
    D_ = g.normal(size=(26, 3))
    D_ /= np.linalg.norm(D_, axis=1)[:, None]
    h = g.uniform(.72, 1.0, 26)
    V = []
    for v in bm.verts:
        n = np.array(v.co)
        k = min(h[i] / max(.2, n @ D_[i]) for i in range(26))
        V.append(np.array(g3(*p)) + n * min(k, 1.15) * r * K)
    F = [[v.index for v in f.verts] for f in bm.faces]
    M.add(V, F, [[(V[k][0] - V[f[0]][0], V[k][2]) for k in f] for f in F], "paper", RT)
    bm.free()


def book_(M, q, w, l, h, mat):
    """Closed book lying flat: boards, rounded spine on the left, pages."""
    t = .0028
    bx(M, q, 0, 0, t / 2, w, l, t, mat, .0009, 1)
    bx(M, q, 0, 0, h - t / 2, w, l, t, mat, .0009, 1)
    bx(M, q, .002, 0, h / 2, w - .010, l - .010, h - 2 * t + .0004, "paper", .0006, 1)
    R = [[np.array(g3(*q(-w / 2 + .003 - (.005 + h * .10) * math.sin(a) + dx, y, h / 2 - (h / 2 - .0003) * math.cos(a)))) for a, dx in [(a_, 0) for a_ in np.linspace(0, math.pi, 7)] + [(math.pi, .003), (0, .003)]] for y in (-l / 2, l / 2)]
    grid_tube(M, R, mat, RT)
    bx(M, q, w * .02, l * .18, h + .0002, w * .56, l * .22, .0006, "case", .0002)


def backpack(M, q):
    """School bag slumped against the desk leg, its flap open."""
    k = sub(q, 0, 0, .205, 0, 12)
    st = [(.0, .26, .15, .045), (.02, .31, .185, .055), (.10, .335, .205, .06), (.22, .325, .190, .06), (.33, .30, .160, .06), (.395, .26, .115, .05), (.415, .20, .060, .028)]
    R = [[np.array(g3(*k(a + .006 * math.sin(z * 30 + b * 20), b - .05 * (z / .4) ** 2 + .005 * math.sin(a * 25 + z * 18), z - .20))) for a, b in rounded(w, l, r, 6)] for z, w, l, r in st]
    grid_tube(M, R, "bag", RT)
    st = [(.0, .20, .030, .014), (.015, .235, .055, .024), (.09, .245, .066, .028), (.15, .235, .058, .025), (.175, .20, .030, .014)]
    R = [[np.array(g3(*k(a, .100 + b + .004 * math.sin(a * 40), z - .175))) for a, b in rounded(w, l, r, 5)] for z, w, l, r in st]
    grid_tube(M, R, "bag2", RT)
    for s in (-1, 1):                                                         # zip line, straps, handle
        pipe(M, k, [(s * .168, .03, -.12), (s * .165, .025, .05), (s * .150, .005, .14), (s * .105, -.022, .196), (0, -.030, .214)], .0032, "pl_grey", 7, .04, ends=(False, False))
        P = [(s * .07, -.095, .150), (s * .085, -.150, .12), (s * .095, -.172, .0), (s * .10, -.150, -.12), (s * .13, -.098, -.17)]
        grid_tube(M, rings_along(fillet([g3(*k(*p)) for p in P], .05 * K), lambda i: rounded(.050 * K, .011 * K, .004 * K, 2)), "bag2", RT)
    pipe(M, k, [(-.035, -.03, .205), (-.032, -.03, .245), (.032, -.03, .245), (.035, -.03, .205)], .0060, "bag2", 8, .02)
    pipe(M, k, [(-.09, .128, -.010), (.09, .128, -.010)], .0030, "pl_grey", 7)


def build_desk():
    cl = dict(bag=((.180, .055, .040), (.250, .085, .062)), bag2=((.050, .052, .060), (.080, .084, .095)), seat_=((.050, .075, .095), (.075, .105, .130)))
    cl.update(COVERS)
    d = build_place("Desk", 1.45, {"desk_wood": lambda M, S: (furniture(M, S), homework(M, S)), "desk_chair": on_floor}, res=1350,
                       use=("pale_x", "pale_y", "pale_z", "chrome", "inox", "inox_x", "laptop_", "ink", "print", "paper", "screen", *PLASTIC), paints=daily(), lamps_={"warm": (1.0, .66, .32)}, screen=((.50, .66, .80), (1.0, .30, .05)), walls=CASES, cloths=cl,
                       accent=((.50, .035, .025), (.42, .030, .020)), mark=(.05, .05, .055), wear=.004, dusty=.07, dustcol=(.45, .42, .37), dirt=(.11, .10, .085))
    d["power"].update(desk_wood=1.1)  # the laptop screen stays readable
    return d


if __name__ == "__main__":
    finish(build_desk(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
