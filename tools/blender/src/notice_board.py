# ============================================================================
#  NOTICE BOARD  (id: notice_board)   wall-mounted hologram, 1.7 m wide
#  Steel wall frame with a projector bar at the bottom, crew notices floating
#  in front of a dark plate, paper notes stuck all over the frame.
#  Bones: root, hologram
# ============================================================================
ID = "notice_board"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
W, H = 1.70, 1.15                                                             # outside of the frame, centred on 0


def rack(M, S):
    cube(M, 0, .02, 0, W - .10, .04, H - .10, "dark", .006)
    pan(M, S, 0, .026, 0, W - .010, H - .010, "dark", plain(.3), .022, bev=.004, step=.5, cut=(.055, .055, .055, .055))      # closes the back of the frame
    pan(M, S, 0, .04, .02, W - .28, H - .34, "dark", lambda d: (plain(.3)(d), [d.groove(np.abs(((d.x if a else d.y) / (.10 * K)) % 1 - .5) * .10 * K, .0025 * K, .0005, .4) for a in (0, 1)]), .004, bev=.002, step=.5)
    F = lambda *w, **k: skin(.40, words=w, hatch=0, vent=0, notes=0, **k)
    pan(M, S, 0, .03, H / 2 - .075, W, .15, "enamel", F(("CREW NOTICES", -.50, 0, .062, 0, "decal"), ("DECK 04", .74, 0, .042, 0, "decal")), .060, bev=.012, step=.4, cut=(0, 0, .05, .05))
    pan(M, S, 0, .03, -H / 2 + .095, W, .19, "enamel", F(rivets=1), .060, bev=.012, step=.4, cut=(.05, .05, 0, 0))
    for s in (-1, 1):
        pan(M, S, s * (W / 2 - .065), .03, .02, .13, H - .34, "blue" if s > 0 else "enamel", F(extra=(lambda d: patch(d, 0, .12, .09, .20, 2, .95, bare=True, heat=.01)) if s < 0 else None), .055, bev=.010, step=.4)
        for z in (.36, -.33):                                                 # wall brackets with rubber mounts
            cube(M, s * (W / 2 + .035), .035, z, .11, .024, .11, "steel", .006, 2)
            turnpart(M, [(.028, 0), (.028, .010), (.020, .014)], (s * (W / 2 + .055), .046, z), MUZZLE, "hose", 14)
            bolts_on(M, [(s * (W / 2 + .055), .058, z)], MUZZLE, .014, .012)
    # projector bar: a trough with five lenses, vents and buttons
    prism(M, [(.085, -.545), (.215, -.545), (.235, -.520), (.215, -.440), (.150, -.415), (.085, -.415)], MUZZLE, Z_, 1.36, (.68, 0, 0), "blue", .010, 2)
    for i in range(5):
        x = -.50 + .25 * i
        turnpart(M, [(.030, 0), (.034, .006), (.034, .016), (.026, .018), (.024, .010), (0, .010)], (x, .176, -.424), unit(at(0, .36, 1)), "steel", 18, caps=(False, False))
        turnpart(M, [(.024, .010), (.014, .018), (0, .021)], (x, .176, -.424), unit(at(0, .36, 1)), "holo_lamp", 16, wear=False, caps=(False, False))
        if i < 4:
            grille(M, x + .125, .2235, -.482, .11, .050, 4, "steel", "front", .008, .012)
    for i, m in enumerate(("green", "red_", "yellow_")):
        turnpart(M, [(.012, 0), (.012, .008), (.008, .011), (0, .012)], (.575 + .032 * i, .228, -.480), MUZZLE, m, 12)
    # speaker, camera eye, cable up to the ceiling
    turnpart(M, [(.050, 0), (.055, .008), (.050, .014), (.046, .008), (0, .004)], (-W / 2 + .066, .085, -.21), MUZZLE, "steel", 22, caps=(False, False))
    for i in range(4):
        run(M, [(-W / 2 + .066 - .042, .092, -.21 - .024 + .016 * i), (-W / 2 + .066 + .042, .092, -.21 - .024 + .016 * i)], .0024, "steel", 5)
    turnpart(M, [(.018, 0), (.018, .016), (.012, .020), (.010, .012), (0, .014)], (W / 2 - .066, .085, .30), MUZZLE, "dark", 16)
    drum(M, (W / 2 - .066, .085, .255), MUZZLE, .005, .004, "red", 8, .001)
    for i, x in enumerate((.52, .56, .60)):
        run(M, [(x, .045, H / 2 - .02), (x, .045, H / 2 + .10 + .02 * i), (x + .10, .035, H / 2 + .16 + .02 * i), (x + .10, .035, H / 2 + .30)], .010, ("hose", "red_", "hose")[i], 8, .05)
    cube(M, .66, .030, H / 2 + .285, .22, .05, .04, "steel", .006)


def notes(M, S):
    T = [("LOST CAT", -.765, -.02, .13, .17, 5, "A"), ("BAND NITE", .775, -.04, .12, .16, -6, "B"), ("CHESS WED", .770, -.225, .13, .10, 3, "C"), ("KAUR OWES ME", .035, .505, .17, .09, -4, "C"), ("O2 TEST 0600", .30, .510, .17, .10, 2, "C"), ("TEA CLUB", .785, .155, .11, .13, 8, "B"), ("MISSING", -.775, .185, .11, .15, -3, "A")]
    for t, x, z, w, h, r, kind in T:
        def art(d, t=t, kind=kind):
            L = t.split()
            k = min(.022, .85 * w / (max(len(q) for q in L) * .86 + .3))
            for i, q in enumerate(L):
                d.text(q, 0, (h * .32 - i * k * 1.35) * K, k * K, 0, "decal", .19)
            if kind == "A":                                                   # a drawing: cat, or a face
                y = -.025 * K
                d.paint("decal", d.disc(0, y, .024 * K), .85)
                for s in (-1, 1):
                    d.paint("decal", np.maximum(np.abs(d.x - s * .016 * K) * 1.6 + (d.y - y - .040 * K) * .6, -(d.y - y - .010 * K)), .85)
                    d.clear("decal", d.disc(s * .009 * K, y + .004 * K, .0045 * K))
            else:
                for i in range(int(h / .022)):
                    yy = h * .32 - len(L) * k * 1.35 - .012 - i * .013
                    if yy > -h * .42:
                        d.paint("decal", d.box(-.004 * K * (i % 3), yy * K, w * .72 * K, .0028 * K), .6)
            if kind == "B":
                d.paint("accent", d.box(0, -h * .40 * K, w * .8 * K, .012 * K))
            d.paint("accent", d.box(0, h * .47 * K, .040 * K, .016 * K, 5), .9)
        f = .086 if abs(x) > .7 else .092
        pan(M, S, x, f, z, w, h, "paper", art, .0014, bev=.0005, step=.08, spin=r, tilt=-3, off=.0)
    for x, z in ((.035, .455), (.30, .465)):
        turnpart(M, [(.007, 0), (.007, .005), (.004, .006), (.006, .012), (0, .013)], (x, .094, z + .085), MUZZLE, "red_", 10)


def hologram(M, S):
    pan(M, S, 0, .205, .045, 1.36, .80, "holo", board, .0015, bev=.0005, step=1.2, bone="hologram")
    pan(M, S, -.44, .245, .10, .40, .30, "holo", card, .0015, bev=.0005, step=1, bone="hologram")


def raster(d, v=.12, p=.016):
    for y in np.arange(-.5, .5, p):
        if abs(y * K) < d.t / 2:
            d.paint("glow", np.abs(d.y - y * K) - .0007 * K, v, .0003)


def card(d):
    d.paint("accent", np.abs(d.rim - .006 * K) - .0022 * K, 1.0, .0004)
    d.text("TONIGHT", 0, .100 * K, .034 * K, 0, "accent", .17)
    d.text("MOVIE IN BAY 2", 0, .040 * K, .021 * K, 0, "decal", .16)
    d.text("BRING A CHAIR", 0, .002 * K, .021 * K, 0, "decal", .16)
    q = d.box(0, -.075 * K, .19 * K, .085 * K)
    d.paint("glow", np.abs(q) - .0015 * K, 1.0, .0004)
    d.paint("glow", np.maximum(np.abs(d.x) * .62 + np.abs(d.y + .075 * K) - .024 * K, -(d.x + .016 * K)), .9, .0004)


def board(d):
    raster(d)
    d.paint("glow", np.abs(d.rim - .010 * K) - .0018 * K, .9, .0004)
    d.text("STATION BOARD", -.40 * K, .345 * K, .036 * K, 0, "decal", .16, .55)
    d.text("19 42", .56 * K, .345 * K, .040 * K, 0, "accent", .17)
    d.paint("glow", d.box(0, .305 * K, 1.30 * K, .0030 * K), 1.0, .0004)
    for i, (t, v) in enumerate((("DOCK 02", "HERON"), ("DOCK 04", "OPEN"), ("DOCK 07", "KITE"), ("WATER", "71"), ("AIR", "98"), ("POWER", "64"))):
        y = (.245 - .058 * i) * K
        d.text(t, .10 * K, y, .024 * K, 0, "glow", .16)
        d.text(v, .33 * K, y, .024 * K, 0, "accent" if i in (1, 5) else "decal", .16)
        if i > 2:
            n = int(v) / 100
            d.paint("glow", np.abs(d.box(.535 * K, y, .20 * K, .018 * K)) - .0010 * K, .8, .0003)
            d.paint("accent" if i == 5 else "glow", d.box((.435 + .1 * n) * K, y, .20 * n * K, .012 * K), .9, .0004)
    # ring map of the station
    c = (-.05 * K, -.235 * K)
    for r, v in ((.115, 1), (.095, .7), (.030, 1)):
        d.paint("glow", np.abs(d.disc(*c, r * K)) - .0018 * K, v, .0004)
    for a in range(6):
        t = a * math.pi / 3
        d.paint("glow", d.path([(c[0] + .03 * K * math.cos(t), c[1] + .03 * K * math.sin(t)), (c[0] + .095 * K * math.cos(t), c[1] + .095 * K * math.sin(t))]) - .0013 * K, .9, .0004)
    d.paint("accent", d.disc(c[0] + .105 * K * math.cos(.7), c[1] + .105 * K * math.sin(.7), .010 * K), 1.0, .0004)
    for i, t in enumerate(("RATION DAY IS", "FRIDAY NOT THURSDAY", "SAY HI TO THE", "NEW ARRIVALS")):
        d.text(t, .36 * K, (-.165 - .042 * i) * K, .019 * K, 0, "decal" if i % 2 == 0 else "glow", .16)
    g = d.rng.uniform
    for i in range(24):
        h = g(.01, .07)
        d.paint("glow", d.box((-.63 + .017 * i) * K, (-.335 + h / 2) * K, .010 * K, h * K), .75, .0003)


def build_notice_board():
    return build_place("Notice Board", 1.0, {"board_frame": lambda M, S: (rack(M, S), notes(M, S)), "board_holo_cape": hologram}, [(RT, None, (0, 0, -.5), (0, 0, 0)), ("hologram", RT, (0, .2, -.35), (0, .2, .1))], res=1500, use=("holo", "paper"), paints=CRADLE_PAINT,
                       lamps_={"holo_lamp": (.10, .80, 1.0)}, screen=((.04, .62, .90), (1.0, .46, .08)), **{**CRADLE, "wear": .016})


if __name__ == "__main__":
    finish(build_notice_board(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
