# ============================================================================
#  HANGING LIGHT  (id: cable_light)   cable bundle with a lamp, 2 m drop
#  Ceiling plate, a thick bundle that dips and climbs again, one caged lamp
#  swinging below it. Bones: root, lamp
# ============================================================================
ID = "cable_light"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
TOPZ = 2.10


def ceiling(M, S):
    for x in (-.72, .72):                                                     # two anchor plates in the ceiling
        cube(M, x, 0, TOPZ - .012, .30, .26, .024, "steel", .006, 2)
        bolts_on(M, [(x + a, b, TOPZ - .024) for a in (-.115, .115) for b in (-.095, .095)], -Z_, .014, .012)
        cube(M, x, 0, TOPZ - .075, .16, .15, .11, "enamel", .014, 2)
        for look, q in (("front", 1), ("back", -1)):
            pan(M, S, x, q * .074, TOPZ - .075, .13, .080, "enamel", lambda d: (warn(d, -.036, 0, .024), d.text("24 V", .020 * K, 0, .018 * K, 0, "decal"), d.bolts(.010 * K, .004 * K)), .004, look, bev=.001)
        turnpart(M, [(.040, 0), (.052, .008), (.052, .030), (.040, .042), (.036, .075)], (x * .88, 0, TOPZ - .115), unit(at(-np.sign(x) * .45, 0, -1)), "steel", 14)
    run(M, [(-.60, .055, TOPZ - .05), (.60, .055, TOPZ - .05)], .013, "steel", 8)


def bundle(M, S):
    g = np.random.default_rng(12)
    ends = [np.array((-.72 * .88 + .028, 0, TOPZ - .180)), np.array((.72 * .88 - .028, 0, TOPZ - .180))]              # inside the glands
    mats = ("hose", "hose", "red_", "hose", "blue", "yellow_", "hose", "hose", "steel", "hose", "red_")
    for i, m in enumerate(mats):
        a, r = i * 2.4, .0
        o = np.array((0, .030 * math.sqrt(i / len(mats)) * math.cos(a), .030 * math.sqrt(i / len(mats)) * math.sin(a)))
        drop, ph = g.uniform(.50, .62) if i < 9 else g.uniform(.74, .92), g.uniform(0, 6.28)
        P = []
        for k in np.linspace(0, 1, 28 if i < 9 else 48):
            p = ends[0] + (ends[1] - ends[0]) * k
            w = 4 * k * (1 - k)
            tight = 1.0 if i < 9 else 1 + 1.5 * w
            tw = 5.5 * k
            q = np.array((0, o[1] * math.cos(tw) - o[2] * math.sin(tw), o[1] * math.sin(tw) + o[2] * math.cos(tw))) * tight
            P.append(tuple(p + q + np.array((.008 * math.sin(9 * k + ph), .012 * w * math.sin(5 * k + ph), -.58 * w if i < 9 else -drop * w))))
        run(M, P, (.0125, .011, .010, .013, .009, .0105, .0085, .012, .0105, .009, .008)[i], m, 9)
    at_ = lambda k: tuple(ends[0] + (ends[1] - ends[0]) * k + np.array((0, 0, -.58 * 4 * k * (1 - k))))
    for k in (.06, .20, .34, .5, .66, .80, .94):                              # ties
        c, d = np.array(at_(k)), np.array(at_(k + .01)) - np.array(at_(k - .01))
        turnpart(M, [(.044, -.011), (.050, -.008), (.050, .008), (.044, .011)], tuple(c), at(*d), "strap_" if k != .5 else "steel", 16, caps=(False, False))
        cube(M, c[0], c[1] + .050, c[2], .018, .020, .014, "strap_" if k != .5 else "steel", .003)
    # a cut cable with bare copper ends
    P = [(ends[1][0], .014, TOPZ - .178), (.560, .040, 1.80), (.455, .058, 1.55), (.405, .062, 1.24), (.42, .07, 1.05)]
    run(M, P, .0095, "red_", 9, .12)
    for a in range(5):
        run(M, [P[-1], (P[-1][0] + .012 * math.cos(a * 1.257), P[-1][1] + .012 * math.sin(a * 1.257), 1.012), (P[-1][0] + .026 * math.cos(a * 1.257), P[-1][1] + .026 * math.sin(a * 1.257), .992)], .0016, "copper", 5)


def lamp_unit(M, S):
    b, zc = "lamp", TOPZ - .20 - .56
    # hook, chain, coiled lead
    run(M, [(0, 0, zc - .045), (0, 0, zc - .075)], .008, "steel", 8, 0, b)
    for i in range(6):
        z = zc - .090 - .034 * i
        ring_ = [((.011 * math.cos(a) if i % 2 else 0), (0 if i % 2 else .011 * math.cos(a)), z + .021 * math.sin(a)) for a in np.linspace(0, 6.2832, 13)]
        run(M, ring_, .0036, "steel", 6, 0, b, ends=(False, False))
    zt = zc - .30
    coil = [(.045 + .024 * math.cos(t * 2 * math.pi * 7), .024 * math.sin(t * 2 * math.pi * 7), zc - .075 - .165 * t) for t in np.linspace(0, 1, 140)]
    run(M, [(.018, -.006, zc - .020), (.040, -.016, zc - .046), (.060, -.012, zc - .066)] + coil + [(.066, .014, zt + .052), (.050, .020, zt + .046), (.030, .012, zt + .040), (.012, .004, zt + .026)], .0052, "yellow_", 7, 0, b)      # from the bundle into the lamp's cap
    turnpart(M, [(0, .030), (.018, .030), (.024, .018), (.046, .012), (.060, 0), (.066, -.05), (.060, -.10), (.070, -.108), (.190, -.176), (.198, -.190), (.194, -.194), (.066, -.118), (0, -.112)], (0, 0, zt), Z_, "enamel", 56, b)
    for i in range(10):                                                       # cooling fins
        a = i * math.pi / 5
        cube(M, .070 * math.sin(a), .070 * math.cos(a), zt - .05, .006, .026, .080, "steel", .002, yaw=-math.degrees(a), bone=b)
    turnpart(M, [(.056, 0), (.062, -.02), (.066, -.10), (.060, -.150), (.040, -.182), (0, -.194)], (0, 0, zt - .112), Z_, "bulb", 24, b, wear=False)
    turnpart(M, [(.070, .004), (.074, -.004), (.074, -.024), (.068, -.030)], (0, 0, zt - .110), Z_, "steel", 24, b)
    for i in range(8):                                                        # cage
        a = i * math.pi / 4
        run(M, [(r * math.cos(a), r * math.sin(a), zt - .112 - h) for r, h in ((.080, .012), (.086, .10), (.078, .165), (.050, .208), (.012, .222))], .0036, "steel", 6, .03, b)
    for r, h in ((.0865, .06), (.0855, .125), (.060, .197)):
        run(M, [(r * math.cos(a), r * math.sin(a), zt - .112 - h) for a in np.linspace(0, 6.2832, 25)], .0034, "steel", 6, 0, b, ends=(False, False))
    turnpart(M, [(.014, 0), (.014, .010), (0, .012)], (0, 0, zt - .112 - .224), -Z_, "steel", 12, b)
    drum(M, (.064, 0, zt - .05), X_, .010, .012, "red", 10, .002, b)


def build_cable_light():
    zc = TOPZ - .20 - .56
    paints = {**CRADLE_PAINT, "strap_": ((.05, .05, .055), (.03, .03, .034)), "copper": ((.72, .30, .13), (.55, .21, .09))}
    return build_place("Hanging Light", 1.05, {"light_all": lambda M, S: (ceiling(M, S), bundle(M, S), lamp_unit(M, S))}, [(RT, None, (0, 0, TOPZ), (0, 0, TOPZ - .3)), ("lamp", RT, (0, 0, zc), (0, 0, zc - .4))], res=1500, paints=paints,
                       lamps_={"bulb": (1.0, .66, .30)}, **{**CRADLE, "paint": ((.560, .330, .045), (.430, .240, .030)), "aged": (.60, .42, .16), "mark": (.05, .055, .06), "wear": .024})


if __name__ == "__main__":
    finish(build_cable_light(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
