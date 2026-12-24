# needs: home
# ============================================================================
#  SOFA AND COFFEE TABLE  (id: house_sofa)   three seats, 2.15 m, left in a hurry
#  Dark blue upholstery, cushions knocked about, a knitted throw sliding to the
#  floor (cloth physics), coffee table with a spilled mug and the remote.
#  Bone: root
# ============================================================================
ID = "house_sofa"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SW, SD, SF, SEAT = 2.14, .90, -.36, .30                                         # sofa width, depth, middle, top of the base
CX, CF, CW, CD, CH = -.16, .63, 1.06, .54, .40                                  # coffee table


def sofa(M, S):
    aw = .185
    inn = SW - 2 * aw
    PIPE = ("piping", .0050)
    # base, back and arms are upholstered blocks with piped seams
    cushion(M, place((0, SF + .02, .205)), inn + .03, SD - .08, .19, "blue_", 1.0, None, 2, (), .0025, 20)
    for s in (-1, 1):
        q = basis((s * (SW / 2 - aw / 2), SF, .345), (0, -s, 0), (0, 0, 1))
        cushion(M, q, SD, .47, aw, "blue_", .92, PIPE, 5 + s, ((.10, .13, .13, .012),), .0035, 28)
        cushion(M, place((s * (SW / 2 - aw / 2), SF + .012, .600)), aw + .030, SD - .03, .090, "blue_", .55, PIPE, 8 + s, ((0, .16, .10, .016),), .0045, 24)
    q = lean_back(0, SF - SD / 2 + .115, .535, 9)
    cushion(M, q, inn + .02, .66, .17, "blue_", .92, PIPE, 11, (), .0040, 30)
    for x in (-1, 1):
        for f in (-1, 1):
            turnpart(M, [(0, 0), (.017, 0), (.019, .006), (.030, .10), (.030, .115), (0, .115)], (x * (SW / 2 - .10), SF + f * (SD / 2 - .10), 0), Z_, "wood_z", 20)
    # seat cushions: one square, one pushed out, one twisted
    w = inn / 3 - .006
    seats = []
    for i, (dx, df, dz, yaw, pitch, roll, dents) in enumerate(((0, .0, 0, 0, 0, 0, ((.03, .02, .19, .030),)), (.012, .070, .004, 5, -2, 0, ((-.04, -.04, .20, .034),)), (-.02, .150, .010, -13, -7, 3, ((.05, .05, .15, .022),)))):
        c = ((i - 1) * (w + .006) + dx, SF + .095 + df, SEAT + .082 + dz)
        q = place(c, yaw, pitch, roll)
        cushion(M, q, w, .66, .168, "blue_", .74, PIPE, 20 + i, dents, .0055, 34)
        seats.append(as_body(q, w - .01, .64, .150))
    # back cushions: one in place, one slumped, one on the floor against the sofa
    zc = SEAT + .165 + .20
    cushion(M, lean_back(-(w + .006), SF - .135, zc + .010, 17), w + .01, .43, .165, "blue_", .42, PIPE, 31, ((0, -.02, .15, .030),), .0065, 32)
    cushion(M, lean_back(.035, SF - .085, zc - .010, 26, 9, -15), w + .01, .43, .165, "blue_", .42, PIPE, 32, ((.05, .04, .13, .026),), .0065, 32)
    cushion(M, lean_back(.900, SF + SD / 2 + .245, .190, 38, -24, 10), w + .01, .43, .165, "blue_", .42, PIPE, 33, ((-.04, .0, .13, .024),), .0065, 32)
    # scatter cushions
    cushion(M, lean_back(-.735, SF + .040, zc - .020, 28, -30, 14), .41, .41, .140, "mustard", .0, ("mustard", .0030), 41, ((0, .02, .10, .020),), .0060, 30)
    cushion(M, place((.18, .44, .052), 33, 3, 0), .41, .41, .135, "stripe1", .0, ("stripe1", .0030), 42, ((.02, .0, .10, .024),), .0060, 30)
    return seats


def throw(M, seats):
    """Knitted throw: dropped over the seat and the right arm until half of it lies on the floor."""
    P, F, flat = crumpled(1.25, 1.62, 60, 78, (.40, SF + .50), (.80, .84), SEAT + .32, 9, .045, 16)
    arm = solid_box(SW / 2 - .0925, SF, .32, .20, SD, .65)
    P = drop_cloth(P, F, [*seats, arm, solid_box(0, SF, .21, SW - .37, SD - .08, .19), solid_box(.18, .44, .05, .34, .34, .10, 33), solid_box(.900, SF + SD / 2 + .26, .15, .50, .22, .30, -24)], 52, stiff=9.0, weight=.6, gap=.011, floor=0.0, seed=9, grip=9.0)
    V = P
    lim = lambda v: abs((flat[v][1] / 1.62) % .125 - .0625) > .043
    a = [f for f in F if lim(f[0])]
    b = [f for f in F if not lim(f[0])]
    for part, mat in ((a, "wool"), (b, "wool2")):
        use = sorted({k for f in part for k in f})
        ix = {k: i for i, k in enumerate(use)}
        cloth_part(M, [V[k] for k in use], [tuple(ix[k] for k in f) for f in part], [flat[k] for k in use], mat, .0085)
    g = np.random.default_rng(2)
    for e in (-.81, .81):                                                     # fringe
        row = sorted((flat[k][0], k) for k in range(len(V)) if abs(flat[k][1] - e) < 1e-4)
        inner = {round(flat[k][0], 4): k for k in range(len(V)) if abs(abs(flat[k][1]) - (.81 - 1.62 / 78)) < 2e-3 and flat[k][1] * e > 0}
        for u, k in row[::2]:
            p = np.array(V[k])
            n_ = inner.get(round(u, 4))
            d = p - np.array(V[n_]) if n_ is not None else np.array((0, 0, -.01))
            d = d / (np.linalg.norm(d) + 1e-9)
            d = d + np.array((g.normal(0, .25), g.normal(0, .25), -.55))
            d /= np.linalg.norm(d)
            q1, q2 = p + d * .028, p + d * .055 + np.array((g.normal(0, .006), g.normal(0, .006), -.004))
            q1[2], q2[2] = max(q1[2], .005), max(q2[2], .004)
            run(M, [tuple(p), tuple(q1), tuple(q2)], .0024, "wool2", 5)


def coffee(M, S):
    cube(M, CX, CF, CH - .016, CW, CD, .032, "wood", .008, 3)
    for s in (-1, 1):
        for f in (-1, 1):
            cube(M, CX + s * (CW / 2 - .060), CF + f * (CD / 2 - .055), (CH - .03) / 2, .046, .046, CH - .03, "wood_z", .006, 2, taper=(1.30, 1.30))
        cube(M, CX + s * (CW / 2 - .060), CF, CH - .062, .022, CD - .14, .055, "wood_y", .003)
        cube(M, CX, CF + s * (CD / 2 - .055), CH - .062, CW - .15, .022, .055, "wood", .003)
    planks(M, S, CX, CF, .135, CW - .12, CD - .11, .016, "wood", 4, axis="x")
    for (x, f, w, l, h, yaw, m) in ((CX - .25, CF, .22, .29, .012, 8, "cover3"), (CX - .245, CF + .005, .215, .285, .010, -5, "cover2"), (CX - .25, CF, .21, .28, .012, 14, "cover4")):
        z = .144 + sum(v for v in ((0,), (.012,), (.022,))[("cover3", "cover2", "cover4").index(m)])
        book(M, (x, f, z), w, l, h, yaw, m)
    top = CH
    # mug on its side, tea running over the edge
    mug(M, (CX + .175, CF + .075, top + .040), "white_", yaw=-38, tea=None, roll=90)
    g = np.random.default_rng(8)
    ring = []
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 40)[:-1]):
        r = .075 + .020 * math.sin(3 * a + 1) + .010 * math.sin(7 * a)
        ring.append((CX + .290 + (r * 1.35 + .075 * max(0, math.cos(a - .9)) ** 6) * math.cos(a), min(CF + CD / 2 - .004, CF + .175 + r * 1.1 * math.sin(a))))
    prism(M, [(x, -f) for x, f in ring][::-1], X_, BACK, .0016, (0, 0, top + .0002), "spill", .0006, 2)
    for x, L in ((CX + .295, .055), (CX + .335, .11), (CX + .372, .03)):       # runs down the front
        run(M, [(x, CF + CD / 2 - .012, top + .0012), (x, CF + CD / 2 + .0005, top - .006), (x + .002, CF + CD / 2 + .0008, top - .030 if L > .04 else top - .02)], .0030, "spill", 7, .004)
    pool = [(CX + .335 + (.060 + .012 * math.sin(3 * a)) * math.cos(a), CF + CD / 2 + .035 + (.040 + .008 * math.cos(2 * a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30)[:-1]]
    prism(M, [(x, -f) for x, f in pool][::-1], X_, BACK, .0014, (0, 0, .0002), "spill", .0005, 2)
    remote(M, S, (CX - .07, CF + .10, top), 62)
    # bowl of popcorn, some of it out; a phone; a drawing with one crayon
    c = (CX - .34, CF - .055, top)
    turnpart(M, [(0, .003), (.050, 0), (.054, .006), (.095, .050), (.112, .078), (.108, .081), (.090, .052), (.048, .012), (0, .010)], c, Z_, "glaze", 36, caps=(False, False))
    where = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + .048 + .030 * (1 - (r / .085) ** 2) + g.uniform(-.004, .004)) for r, a in zip(.085 * np.sqrt(g.uniform(0, 1, 60)), g.uniform(0, 6.283, 60))]
    where += [(c[0] + g.uniform(-.13, .30), c[1] + g.uniform(-.14, .19), top + .008) for _ in range(12)] + [(CX - .70 + g.uniform(-.12, .15), CF + g.uniform(-.1, .30), .008) for _ in range(9)]
    for p in where:
        for _ in range(3):
            o = (p[0] + g.normal(0, .0045), p[1] + g.normal(0, .0045), p[2] + g.normal(0, .003))
            r = g.uniform(.0055, .0085)
            turnpart(M, [(0, -r), (r * .72, -r * .65), (r, 0), (r * .72, r * .65), (0, r)], o, unit(vec(*g.normal(0, 1, 3))), "corn", 7, wear=False)
    tablet(M, S, (CX + .06, CF - .13, top), 28, .070, .145, "NO SIGNAL", 0, 3, rows=3)
    pan(M, S, CX - .02, CF + .245 - .06, top + .0012, .20, .145, "paper", crayon, .0008, "up", bev=.0003, step=.05, lip=.002, yaw=-16)
    for x, f, yaw, m in ((CX + .085, CF + .215, 40, "red_"), (CX - .55, CF + .27, -20, "yellow_")):
        z = top if x > CX - CW / 2 else 0
        q = place((x, f, z + .0045), yaw)
        turnpart(M, [(0, 0), (.0042, .001), (.0042, .072), (.0036, .074), (.0014, .085), (0, .085)], q(-.04, 0, 0), q.X, m, 10)


def crayon(d):
    """A house with a sun, unfinished."""
    P = lambda *q: d.path([(a * K, b * K) for a, b in q]) - .0012 * K
    d.paint("accent", P((-.06, -.045), (-.06, .0), (-.02, .035), (.02, .0), (.02, -.045), (-.06, -.045)), .9)
    d.paint("accent", P((-.06, .0), (.02, .0)), .9)
    d.paint("thread", d.disc(.062 * K, .040 * K, .014 * K), .9)
    for a in np.linspace(0, 6.283, 9)[:-1]:
        d.paint("thread", P((.062 + .018 * math.cos(a), .040 + .018 * math.sin(a)), (.062 + .026 * math.cos(a), .040 + .026 * math.sin(a))), .9)
    for x, h in ((.040, .034), (.055, .030), (.070, .020)):
        d.paint("decal", P((x, -.045), (x, -.045 + h * .7)), .9)
        d.paint("decal", np.abs(d.disc(x * K, (-.045 + h * .9) * K, h * .16 * K)) - .0010 * K, .9)


def build_house_sofa():
    NATURE["wood_y"] = lambda G: _wood(G, 1)
    paints = {"red_": ((.46, .040, .030), (.36, .030, .022)), "yellow_": ((.62, .40, .05), (.50, .32, .04)), "white_": ((.62, .60, .56), (.52, .50, .46)), "black_": ((.030, .030, .032), (.020, .020, .022)), "glaze": ((.42, .36, .26), (.34, .29, .20)), "badge": ((.5, .5, .5), (.4, .4, .4))}
    keep = []
    return build_place("Sofa", 1.30, {"sofa_seats": lambda M, S: keep.append(sofa(M, S)), "sofa_things": lambda M, S: (throw(M, keep[0]), coffee(M, S))}, res=1350, use=("wood", "wood_z", "wood_y", "paper", "spill", "screen"), paints=paints,
                       screen=((.50, .66, .80), (1.0, .46, .08)), woodc=((.120, .058, .028), (.180, .092, .044), (.055, .024, .012)),
                       cloths=dict(blue_=((.017, .034, .085), (.030, .054, .122)), piping=((.012, .024, .062), (.022, .040, .092)), mustard=((.440, .260, .045), (.560, .350, .080)), stripe1=((.400, .380, .335), (.500, .480, .430)), wool=((.440, .405, .335), (.560, .520, .440)), wool2=((.250, .075, .045), (.340, .115, .070)),
                                   corn=((.620, .540, .360), (.740, .680, .520)), cover2=((.330, .210, .080), (.410, .280, .120)), cover3=((.050, .060, .110), (.080, .095, .160)), cover4=((.260, .055, .045), (.340, .085, .070))),
                       accent=((.10, .22, .50), (.08, .18, .42)), mark=(.05, .05, .055), wear=.005, dusty=.08, dustcol=(.45, .42, .37))


if __name__ == "__main__":
    finish(build_house_sofa(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
