# ============================================================================
#  CRADLE FLOOR  (id: cradle_floor)   station floor tile, 4 m by 4 m, flat
#  Worn deck plates with an anti-slip pattern, an open grating with the pipes
#  running under it, yellow edge lines, boot scuffs. Walkable top at 0. Bone: root
# ============================================================================
ID = "cradle_floor"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
GX, GW = .95, 1.00                                                            # the open channel: its middle and its width


def deck(i, label=None, patched=None, hatch=False):
    def art(d):
        g = d.rng.uniform
        d.m["tone"] = np.full_like(d.x, g(.3, .7))
        keep = np.full_like(d.x, -1.0)
        if label:
            keep = -d.box(label[1] * K, label[2] * K, len(label[0]) * .86 * .2 * K + .12 * K, .34 * K)
        if hatch:
            q = d.box(0, 0, .74 * K, .74 * K, 0, .05 * K)
            keep = np.maximum(keep, -(np.abs(q) - .05 * K))
        tread(d, keep, .058, .0017)
        d.groove(np.abs(d.rim - .022 * K), .004 * K, .0008, .7)
        if label:
            d.text(label[0], label[1] * K, label[2] * K, .20 * K, 0, "decal")
        if hatch:
            d.groove(np.abs(q), .012 * K, .0022)
            for a, b in ((-.28, -.28), (.28, -.28), (.28, .28), (-.28, .28)):
                d.bolt(a * K, b * K, .016 * K)
            for s in (-1, 1):
                d.sink(d.box(s * .20 * K, 0, .06 * K, .15 * K, 0, .02 * K), .0040, .0015)
                d.paint("cut", d.box(s * .20 * K, 0, .05 * K, .14 * K, 0, .02 * K), .8)
        if patched:
            patch(d, *patched)
        d.bolts(.050 * K, .015 * K)
        d.scuffs(int(7 * d.w * d.t / K / K), (.10 * K, .45 * K))
        d.scrapes(int(5 * d.w * d.t / K / K), (.05 * K, .30 * K), (.0010 * K, .0035 * K))
        for _ in range(int(3 * d.w * d.t / K / K)):                           # boots have carried oil about
            d.paint("stain", d.disc(g(-.5, .5) * d.w, g(-.5, .5) * d.t, g(.03, .13) * K), g(.15, .45), .10 * K)
    return art


def plates(M, S):
    x0, x1 = GX - GW / 2, GX + GW / 2
    cube(M, 0, 0, -.31, 4.0, 4.0, .02, "dark", .004)                              # underside
    for f in (-1.985, 1.985):
        cube(M, 0, f, -.17, 4.0, .03, .28, "steel", .006)
    for x in (-1.985, 1.985, x0 - .03, x1 + .03):
        cube(M, x, 0, -.17, .03, 3.94, .28, "steel", .006)
    L = x0 + 2.0 - .06                                                        # left field: 2 x 3 plates of uneven size
    w1 = L * .56
    for i, (x, w, f, l, k) in enumerate(((-2 + w1 / 2, w1, 1.18, 1.63, dict(label=("C-12", .0, -.55))), (-2 + w1 / 2, w1, -.36, 1.44, dict(hatch=True)), (-2 + w1 / 2, w1, -1.54, .91, {}),
                                         (-2 + w1 + (L - w1) / 2, L - w1, .84, 2.31, dict(patched=(.05, .45, .52, .62, 5, .9))), (-2 + w1 + (L - w1) / 2, L - w1, -1.155, 1.68, {}))):
        pan(M, S, x, f, -.016, w - .008, l - .008, "enamel" if i != 3 else "blue", deck(i, **k), .016, "up", bev=.004, step=.8)
    for i, (f, l) in enumerate(((1.0, 1.99), (-1.0, 1.99))):
        pan(M, S, (x1 + .06 + 2) / 2, f, -.016, 2 - x1 - .06 - .008, l, "blue" if i else "enamel", deck(7 + i), .016, "up", bev=.004, step=.8)
    # yellow lines either side of the open channel
    for x in (x0 - .055, x1 + .055):
        pan(M, S, x, 0, -.010, .105, 3.96, "yellow_", lambda d: (d.stripes(np.abs(d.x) - 9, .20 * K, "rubber", 45), d.scuffs(9, (.05 * K, .3 * K)), d.scrapes(12, (.03 * K, .2 * K), (.001 * K, .003 * K))), .011, "up", bev=.002, step=2)
    for x in (x0 - .055, x1 + .055):
        bolts_on(M, line_of((x, -1.95, .001), (x, 1.95, .001), 9), Z_, .014, .004)


def channel(M, S):
    x0, x1 = GX - GW / 2, GX + GW / 2
    for j in range(4):                                                        # four lift-out gratings
        f = -1.5 + j
        for s in (-1, 1):
            cube(M, GX + s * (GW / 2 - .018), f, -.020, .030, .975, .038, "steel", .003)
            cube(M, GX, f + s * .474, -.020, GW - .066, .026, .038, "steel", .003)
        n = 17
        for i in range(n):
            cube(M, x0 + .036 + (GW - .072) * (i + .5) / n, f, -.021, .0085, .92, .034, "steel", .0015)
        for i in range(7):
            cube(M, GX, f - .46 + .92 * (i + .5) / 7, -.012, GW - .072, .010, .016, "steel", .0015)
    for f in (-1.0, 0, 1.0):
        beam(M, (x0, f, -.085), (x1, f, -.085), .06, .085, "steel", "I", .010)
    cube(M, GX, 0, -.29, GW, 3.94, .02, "steel", .003)
    # what runs below
    for x, r, m, z in ((x0 + .15, .070, "yellow_", -.200), (x0 + .315, .045, "steel", -.215), (x0 + .43, .034, "red_", -.222), (x1 - .13, .055, "steel", -.205)):
        run(M, [(x, -2.0, z), (x, 2.0, z)], r, m, 12)
        for f in (-1.35, .55):
            flange(M, (x, f, z), MUZZLE, r, "steel", .04, 6, seg=14)
    for i in range(5):
        run(M, [(x1 - .40 + .036 * i + .010 * math.sin(f * 3 + i), f, -.262 + .012 * (i % 2)) for f in np.linspace(-2, 2, 15)], .016, ("hose", "hose", "blue", "hose", "red_")[i], 7)
    for f in (-1.7, -.45, .35, 1.45):
        cube(M, x1 - .33, f, -.245, .22, .035, .045, "steel", .004)
    for f in (-1.0, 1.0):                                                     # warm lamps down in the channel
        cube(M, x1 - .030, f + .5, -.130, .020, .34, .050, "strip", .006)
    turnpart(M, [(.045, -.09), (.075, -.07), (.075, .07), (.045, .09)], (x0 + .315, -.35, -.215), MUZZLE, "blue", 14)


def build_cradle_floor():
    return build_place("Cradle Floor", 2.05, {"floor_deck": plates, "floor_pipes": channel}, res=1150, paints={**CRADLE_PAINT, "yellow_": ((.600, .330, .014), (.460, .240, .010))}, lamps_={"strip": (1.0, .60, .22)},
                       **{**CRADLE, "paint": ((.170, .176, .176), (.118, .124, .126)), "aged": (.25, .24, .22), "second": ((.105, .135, .150), (.072, .096, .110)), "mark": (.60, .57, .48), "wear": .036, "dust": .04, "grime": 1.25})


if __name__ == "__main__":
    finish(build_cradle_floor(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
