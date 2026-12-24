# needs: home
# ============================================================================
#  HALL LIGHT  (id: hall_light)   long ceiling fixture, 3 m
#  Folded steel housing with cooling slots, a bright diffuser, two chains and a
#  coiled cable. Bones: root (ceiling), light (hangs and can swing)
# ============================================================================
ID = "hall_light"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
L, W, Z0, TOP = 3.0, .30, .0, 1.05                                              # length, width, underside, ceiling
CX = 1.08                                                                       # where the chains hold


def housing(M, S):
    b = "light"
    # folded body: sloping shoulders, flat top, returned lips round the diffuser
    prof = [(-W / 2, 0), (-W / 2, .062), (-.085, .128), (.085, .128), (W / 2, .062), (W / 2, 0), (W / 2 - .012, 0), (W / 2 - .012, .050), (-W / 2 + .012, .050), (-W / 2 + .012, 0)]
    prism(M, prof, MUZZLE, Z_, L - .06, (L / 2 - .03, 0, Z0 + .012), "enamel", .0035, 2, b)
    for s in (-1, 1):                                                         # cast end caps with bolts
        x = s * (L / 2 - .018)
        prism(M, [(-W / 2 - .006, -.004), (-W / 2 - .006, .068), (-.090, .138), (.090, .138), (W / 2 + .006, .068), (W / 2 + .006, -.004)], MUZZLE, Z_, .036, (x + .018, 0, Z0 + .010), "steel", .006, 2, b)
        bolts_on(M, [(s * (L / 2 + .000), f, Z0 + z) for f, z in ((-.115, .035), (.115, .035), (0, .115))], X_ * s, .010, .007, bone=b)
        pan(M, S, s * (L / 2 + .0002), 0, Z0 + .068, .110, .038, "yellow_", lambda d: (d.text("HALL B", 0, .006 * K, .012 * K, 0, "decal"), d.text("LINE 2", 0, -.009 * K, .009 * K, 0, "decal")), .0015, "right" if s > 0 else "left", bev=.0004, bone=b)
    # side plates with slots, screws, stencil: each side its own sheet
    for look, q in (("front", 1), ("back", -1)):
        def art(d):
            for i in range(-14, 15):
                if abs(i) % 5 in (1, 2, 3):
                    d.sink(d.box(i * .098 * K, .004 * K, .066 * K, .009 * K, 0, .004 * K), .0030, .0008)
                    d.paint("cut", d.box(i * .098 * K, .004 * K, .064 * K, .007 * K, 0, .003 * K), .95)
            d.bolts(.012 * K, .0045 * K)
            flake(d, .30, .12, "trim", streaks=0)
            d.scuffs(8, (.03 * K, .15 * K))
        pan(M, S, 0, q * (W / 2 + .0002), Z0 + .043, L - .10, .052, "enamel", art, .0025, look, bev=.0008, step=.5, bone=b)
        a = math.degrees(math.atan2(.066, W / 2 - .085))
        pan(M, S, 0, q * (W / 2 + .085) / 2 * .994, Z0 + .109, L - .10, .082, "enamel", lambda d: (d.text("58 W X 4   IP 54", -1.05 * K, 0, .022 * K, 0, "decal", .16), d.stain(.3 * K, .02 * K, .2 * K, .6), d.stain(-.6 * K, .02 * K, .2 * K, .6), d.scuffs(6, (.03 * K, .15 * K)), flake(d, .28, .12, "trim", streaks=0)), .0025, look, bev=.0008, step=.5, tilt=90 - a, bone=b)
    # diffuser: ribbed lens in a hinged frame, two lamp rows glowing through it
    for s in (-1, 1):
        cube(M, 0, s * (W / 2 - .018), Z0 + .004, L - .07, .016, .018, "steel", .002, bone=b)
        for x in (-1.2, -.4, .4, 1.2):                                        # catches
            cube(M, x, s * (W / 2 + .006), Z0 + .014, .036, .012, .030, "steel", .003, 2, bone=b)
    for x in (-L / 2 + .045, -.5, .5, L / 2 - .045):
        cube(M, x, 0, Z0 + .003, .020, W - .05, .016, "steel", .002, bone=b)
    for x0, x1 in ((-L / 2 + .055, -.51), (-.49, .49), (.51, L / 2 - .055)):
        n = 26
        P = []
        for i in range(n + 1):
            f = (i / n - .5) * (W - .054)
            P.append((f, -.004 - .006 * (1 - (2 * f / (W - .054)) ** 2) - .0016 * (i % 2)))
        prism(M, P + [((W - .054) / 2, .010), (-(W - .054) / 2, .010)], MUZZLE, Z_, x1 - x0, (x1, 0, Z0 + .012), "diffuse", .0002, 1, b)
        pan(M, S, (x0 + x1) / 2, 0, Z0 - .0035, x1 - x0, W - .054, "screen", lens, .002, "down", bev=.0006, step=.25, seed=int(40 + 10 * x0), bone=b)
    # spine with ballast box, earth lead, two eye bolts
    cube(M, .34, 0, Z0 + .162, .46, .105, .045, "gun", .006, 2, bone=b)
    pan(M, S, .34, 0, Z0 + .1845, .40, .075, "gun", lambda d: (warn(d, -.145, 0, .026), d.text("230 V  50 HZ", .03 * K, .012 * K, .013 * K, 0, "decal"), d.text("DO NOT OPEN WHEN HOT", .03 * K, -.012 * K, .010 * K, 0, "decal")), .0015, "up", bev=.0004, bone=b)
    for s in (-1, 1):
        x = s * CX
        cube(M, x, 0, Z0 + .146, .10, .070, .010, "steel", .002, bone=b)
        bolts_on(M, [(x + a, 0, Z0 + .151) for a in (-.036, .036)], Z_, .009, .007, bone=b)
        run(M, [(x + .020 * math.cos(a), 0, Z0 + .178 + .020 * math.sin(a)) for a in np.linspace(-1.2, 4.35, 17)], .0055, "steel", 8, 0, b)
        zc, top_ = Z0 + .20, TOP - .075
        chain(M, [(x, 0, zc), (x, 0, (zc + top_) / 2), (x, 0, top_)], .042, .0036, "steel", b, 6)
        # ceiling plate with a turnbuckle hook
        cube(M, x, 0, TOP - .008, .16, .12, .016, "steel", .003, 2)
        bolts_on(M, [(x + a, c, TOP - .016) for a in (-.058, .058) for c in (-.040, .040)], -Z_, .010, .009)
        run(M, [(x, 0, TOP - .012), (x, 0, TOP - .045), (x + .016, 0, TOP - .062), (x, 0, TOP - .082), (x - .014, 0, TOP - .068)], .0055, "steel", 9, .010)
    # cable: gland, coil, ceiling rose; a tie holds the slack to the chain
    turnpart(M, [(.020, 0), (.020, .012), (.014, .016), (.014, .030), (.010, .034)], (.62, 0, Z0 + .139), Z_, "black_", 14, b)
    n = 15
    P = [(.62, 0, Z0 + .165), (.62, 0, Z0 + .24)]
    P += [(.62 + .055 * t + .026 * math.cos(2 * math.pi * n * t), .026 * math.sin(2 * math.pi * n * t), Z0 + .27 + .42 * t) for t in np.linspace(0, 1, 15 * n)]
    P += [(.70, 0, Z0 + .74), (.74, .0, Z0 + .86), (.745, 0, TOP - .03)]
    run(M, P, .0062, "black_", 7, 0, b)
    turnpart(M, [(.012, -.045), (.022, -.040), (.045, -.012), (.048, 0)], (.745, 0, TOP), Z_, "white_", 24)


def lens(d):
    """Prism sheet: two lamps shine through it, dust lies in the corners, and a few flies never found the way out."""
    y = d.y / K
    lamps = sum(np.exp(-((y - s * W * .235) / .024) ** 2) + .45 * np.exp(-((y - s * W * .235) / .060) ** 2) for s in (-1, 1))
    ends = np.clip((d.w / 2 - np.abs(d.x)) / (.10 * K), 0, 1)                   # lamps get weaker at their ends
    ribs = .5 + .5 * np.cos(2 * np.pi * y / .0095)
    beads = .5 + .5 * np.cos(2 * np.pi * d.x / K / .0095)
    edge = np.clip(-d.rim / (.035 * K), 0, 1) if float(np.min(d.rim)) < 0 else np.clip(np.abs(d.rim) / (.035 * K), 0, 1)
    dust = .5 + .5 * noise2(d, .09)
    g = (.16 + .84 * np.clip(lamps, 0, 1) * (.55 + .45 * ends)) * (.86 + .14 * ribs * beads) * (.55 + .45 * edge) * (.86 + .14 * dust)
    u = d.rng.uniform
    for _ in range(7):
        x, y0, a = u(-.45, .45) * d.w, u(-.42, .42) * d.t, u(0, 180)
        body = np.minimum(d.box(x, y0, .0075 * K, .0032 * K, a, .0016 * K), d.box(x, y0, .0030 * K, .0085 * K, a, .0014 * K))
        g = g * (1 - .95 * np.clip(.5 - body / (.0012 * K), 0, 1))
    d.m["glow"] = np.clip(g, 0, 1).astype(np.float32)
    d.raise_(.35 - ribs * beads, .0006, .3)


def build_hall_light():
    NATURE["diffuse"] = lambda G: lambda N: dict(color=(.72, .74, .74), rough=.35, metal=0.0, height=0.0, emit=N.mix(N.step(.35, .62, N.noise(2.2, 3)), (.80, .86, .90), (.92, .97, 1.0)), power=4.0, round=0)
    paints = {**CRADLE_PAINT, "yellow_": ((.62, .40, .035), (.50, .31, .028)), "white_": ((.62, .60, .55), (.50, .49, .45)), "black_": ((.030, .030, .032), (.020, .020, .022)), "badge": ((.5, .5, .5), (.4, .4, .4))}
    R = build_place("Hall Light", 1.45, {"hall_light_all": housing}, [(RT, None, (0, 0, TOP), (0, 0, TOP - .2)), ("light", RT, (0, 0, TOP - .08), (0, 0, TOP - .5))], res=1500, use=("diffuse", "screen"), screen=((.86, .95, 1.0), (.86, .95, 1.0)), paints=paints,
                    paint=((.300, .315, .305), (.240, .252, .245)), mark=(.050, .055, .060), wear=.008, dusty=.25)
    R["power"] = {"hall_light_all": 1.5}
    return R


if __name__ == "__main__":
    finish(build_hall_light(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
