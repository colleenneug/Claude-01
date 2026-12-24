# ============================================================================
#  SHIPPING CONTAINER  (id: sea_container)   6.06 m long, one door open
#  Real folded walls, lock rods, corner castings, plank floor with what was
#  left inside. Bones: root, door_r, door_l
# ============================================================================
# needs: cars
ID = "sea_container"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)


def outside(M, S, part="walls"):
    container(M, S, part=part, seed=4, swing=(0, 112), old=.36, bones=("door_r", "door_l"), dents=[(1, -.9, 1.0, .95, .15), (1, 1.6, .55, .55, .07), (1, 2.1, 1.7, .5, .05), (-1, .8, 1.3, 1.0, .12), (0, .3, 1.5, .8, .09), (2, 1.0, .2, .9, .08)])


def frame(M, S):
    outside(M, S, "frame")


def cargo(M, S):
    z0 = .165

    def pallet(x, f, yaw):
        q = place((x, f, z0), yaw)
        for a in (-.40, 0, .40):
            box(M, (g3(*q(0, a, .050)), q.X, q.F, q.Z), (1.0 * K, .09 * K, .080 * K), "wood", RT, .004 * K, 1)
        for i in range(7):
            box(M, (g3(*q(-.45 + .15 * i, 0, .101)), q.X, q.F, q.Z), (.10 * K, .95 * K, .020 * K), "wood_f", RT, .003 * K, 1)
        return q
    pallet(-2.0, -.42, 3)
    crate(M, S, (-1.98, -.42, z0 + .112), .92, .86, .70, 4, "blue", [("PARTS", 0, .1, .13)], seed=3)
    crate(M, S, (-1.90, -.46, z0 + .815), .62, .50, .42, -9, "yellow_", [("FRAGILE", 0, .1, .09)], seed=5)
    q = pallet(-.45, .50, -7)
    for i, (a, b, c, y) in enumerate(((-.24, -.20, 0, 2), (.22, -.22, 0, -3), (-.22, .24, 0, -2), (.24, .22, 0, 4), (-.05, -.10, .30, 12))):       # sacks
        bag_(M, *q(a, b, .112 + c), y, i)
    crate(M, S, (1.35, -.62, z0), .58, .44, .36, 24, "green_", [("DRY FOOD", 0, .1, .07)], seed=8)
    for i, (x, f, r) in enumerate(((-2.35, .72, 0), (-1.75, .80, 0))):          # drums, one on its side
        turnpart(M, [(0, 0), (.275, .004), (.288, .016), (.280, .030), (.280, .290), (.290, .300), (.280, .312), (.280, .570), (.290, .580), (.280, .592), (.280, .850), (.288, .866), (.276, .878), (.268, .866), (0, .864)], (x, f, z0), Z_, ("blue", "red_")[i], 26, caps=(False, False))
        turnpart(M, [(.030, 0), (.030, .014), (.022, .020), (0, .020)], (x + .15, f + .08, z0 + .864), Z_, "steel", 10, caps=(False, False))
    d = place((.55, -.30, z0 + .285), 62)
    turnpart(M, [(0, 0), (.275, .004), (.288, .016), (.280, .030), (.280, .290), (.290, .300), (.280, .312), (.280, .570), (.290, .580), (.280, .592), (.280, .850), (.288, .866), (.276, .878), (.268, .866), (0, .864)], d(-.43, 0, 0), d.X, "yellow_", 26, caps=(False, False))
    run(M, [(-2.4, 1.09, .20), (-2.1, .95, .19), (-1.4, .98, .19), (-1.0, 1.0, .175), (-.7, .95, .175), (-.4, 1.04, .175), (.3, .98, .175), (.9, 1.02, .175), (1.4, .85, .175), (1.75, .92, .175)], .012, "yellow_", 6, .1)           # loose strap
    turnpart(M, [(.05, 0), (.052, .012), (.052, .04), (.05, .052)], (1.84, .95, .168), Z_, "steel", 14)
    g = np.random.default_rng(5)
    for i in range(16):                                                       # litter blown in through the door
        q = place((1.2 + 1.7 * g.uniform() ** .6, g.uniform(-1.0, 1.0), z0 + .004), g.uniform(0, 360), g.uniform(-8, 8), g.uniform(-8, 8))
        box(M, (g3(*q(0, 0, .002)), q.X, q.F, q.Z), (g.uniform(.05, .16) * K, g.uniform(.05, .11) * K, .002 * K), "paper" if i % 3 else "wood", RT, 0, 1)


def bag_(M, x, f, z, yaw, seed):
    """Plump sack lying flat."""
    q = place((x, f, z), yaw)
    g = np.random.default_rng(seed)
    R = []
    for i in range(13):
        s = -1 + 2 * i / 12
        fat = max(.05, 1 - abs(s) ** 5) ** .5
        R.append([g3(*q(.24 * s, .20 * (.8 + .2 * fat) * np.sign(math.cos(a)) * abs(math.cos(a)) ** .7, .15 * .5 * (1 + fat * np.sign(math.sin(a)) * abs(math.sin(a)) ** .8) + .006 * math.sin(a * 5 + s * 7 + seed) * fat)) for a in np.linspace(0, 2 * math.pi, 19)[:-1]])
    grid_tube(M, R, "sack", RT)


def build_sea_container():
    paints = {"red_": CRADLE_PAINT["red_"], "yellow_": CRADLE_PAINT["yellow_"], "green_": ((.110, .170, .085), (.075, .120, .060)), "brass": ((.42, .31, .12), (.32, .22, .08))}
    bones = [(RT, None, (0, 0, 0), (0, 0, .5)), ("door_r", RT, (3.02, 1.10, .2), (3.02, 1.10, 1.2)), ("door_l", RT, (3.02, -1.10, .2), (3.02, -1.10, 1.2))]
    R = build_place("Shipping Container", 3.05, {"container_walls": outside, "container_frame": frame, "container_cargo": cargo}, bones, res=1150, use=("wood", "wood_f", "paper"), paints=paints,
                       cloths=dict(sack=((.300, .245, .160), (.400, .335, .230))), paint=((.335, .095, .050), (.250, .068, .038)), second=((.060, .135, .200), (.042, .095, .150)), mark=(.60, .57, .50), aged=(.44, .20, .13), dusty=.15, dustcol=(.33, .31, .27), wear=.012)
    R["solid"] = ("container_walls",)
    return R


if __name__ == "__main__":
    finish(build_sea_container(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
