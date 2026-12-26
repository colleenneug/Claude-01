# ============================================================================
#  CREW - one of the ship's crew: utility jumpsuit, tool belt, worn boots.
# ============================================================================
ID = "crew"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

CREW = dict(tone=(.47, .255, .165), hair=(.030, .018, .012), age=.45, pores=1.15, brow=.72, brow_width=.80, brow_arch=.70, stubble=0.0, lips=.75)
IRIS = ((.035, .020, .010), (.20, .115, .050))
JUMP = dict(base=((.100, .132, .165), (.150, .186, .222)), trim=((.052, .068, .088), (.080, .100, .124)), band=((.52, .20, .030), (.64, .28, .050)), mark=(.62, .63, .60), thread=(.30, .33, .36), third=((.045, .050, .058), (.070, .076, .086)),
            soil=.55, lift=1.45)
TEE = dict(base=((.040, .042, .046), (.062, .064, .070)), soil=.1)
CUFF, HEM = .236, .205


def trunk_art(d):
    z, Y = d.z, on_body
    fly = .962 - z
    zip_(d, 0, z, fly)
    d.raise_(np.maximum(np.abs(np.abs(d.x) - .017) - .006, fly), .0014, .0012)
    seam(d, np.abs(np.abs(d.x) - .0255) + 9 * (fly > 0), z)
    d.raise_(d.box(0, on_body(.957), .030, .007, 0, .002), .0014, .0010)
    yoke = 1.425 + .10 * np.clip(np.abs(d.x) - .05, 0, .2)
    d.paint("trim", np.maximum(yoke - z, .020 - np.abs(d.x)), 1.0)       # darker shoulders
    seam(d, np.abs(z - yoke), d.x, twin=True)
    for s in (-1, 1):
        seam(d, np.abs(d.x - s * .265), z, twin=True)
        seam(d, np.abs(d.x - s * (.115 + .20 * np.clip(z - 1.06, 0, .36))) + ((z > 1.29) | (z < 1.05)) * 9, z)
    pocket(d, .098, Y(1.330), .098, .112, pleat=True)
    pocket(d, -.098, Y(1.330), .098, .112, pleat=True)
    for x, t, w in ((-.098, "HARLOW", .082), (.098, "DECK 4", .074)):    # name patch, deck patch
        b = d.box(x, Y(1.407), w, .021, 0, .002)
        d.raise_(b, .0016, .0009)
        d.paint("rubber", b, 1.0)
        d.stitch(np.abs(b + .0017), d.x + d.y, pitch=.0040, r=.0004)
        d.text(t, x, Y(1.407), .0105)
    d.raise_(np.abs(z - 1.045) - .026, .0020, .0018)
    for q in (1.018, 1.072):
        d.stitch(np.abs(z - q), d.x, pitch=.0052, r=.0005, pucker=.0014)
    for x in (-.53, .53):
        d.text("ENGINEERING", x, Y(1.375), .022)
    for x, w, u in ((-.30, .040, 1.0), (.33, .052, .9), (.12, .030, .8), (-.06, .026, .6)):
        d.stain(x, Y(1.16 + .1 * u), w, .7 * u)


def leg_art(d):
    z = d.z
    for x, tw in ((.140, True), (-.140, False), (.276, False)):
        seam(d, np.abs(d.x - x), z, twin=tw)
    q = np.maximum(np.abs(d.x) - .074 - .012 * np.cos((z - .49) * 20), np.abs(z - .490) - .098)      # knee patch
    d.raise_(q, .0024, .0016)
    d.paint("trim", q, 1.0)
    for k in (.0036, .0080):
        d.stitch(np.abs(q + k), d.x + z, pitch=.0052, r=.0005)
    for k in (.445, .490, .535):
        d.groove(np.maximum(np.abs(z - k), q + .010), .0010, .0012, .5)
    y = lambda h: h - CUT["LZ"] - CUT["LH"] / 2
    pocket(d, .150, y(.715), .118, .150, pleat=True)                     # cargo pocket
    q = np.maximum(np.abs(z - .885 + .55 * (d.x - .02)) - .0016, np.abs(d.x - .055) - .060)          # slanted hand pocket
    d.groove(q, .0014, .0016, .8)
    d.stitch(np.abs(np.abs(z - .885 + .55 * (d.x - .02)) - .006) + 9 * (np.abs(d.x - .055) > .062), d.x, pitch=.0052, r=.0005)
    if d.flip < 0:
        pocket(d, -.02, y(.700), .040, .110, flap=False)
    d.stain(-.03, y(.64), .045, .8)
    d.stain(.06, y(.40), .040, .7)


def sleeve_art(d):
    t = d.z
    seam(d, np.abs(d.x + .0), t, twin=True)
    seam(d, np.abs(np.abs(d.x) - .200), t)
    seam(d, np.abs(t - .010), d.x, twin=True)
    d.paint("trim", t - .010, 1.0)
    if d.flip > 0:                                                       # crew badge
        r = np.hypot(d.x - .046, t - .128)
        d.raise_(r - .027, .0016, .0012)
        d.paint("rubber", r - .027, 1.0)
        d.stitch(np.abs(r - .0252), np.arctan2(d.x - .046, t - .128) * .025, pitch=.0040, r=.0005)
        d.paint("decal", np.abs(r - .0195) - .0010)
        for k in (-1, 0, 1):
            d.paint("decal", np.maximum(np.abs(d.x - .046 - k * .0085) - .0018, np.abs(t - .128 + (.0045 if k == 0 else -.001)) - .0085))
    else:
        for k in range(3):
            d.paint("accent", np.maximum(np.abs(d.x - .046) - .021, np.abs(t - .112 - k * .0125) - .0031))


def build_crew():
    new_scene("Crew")
    CANVASES.reset()
    P, masks = Person(HUMAN_BASE, HUMAN_SHAPE), region_masks(HUMAN_MASKS)
    S, fit = wear_body(P)
    mats = outfit_materials({"jump": (JUMP, {}), "tee": (TEE, dict(weave=.5))}, glow=(.12, .55, .80), hide=((.060, .034, .018), (.120, .070, .036), (.26, .165, .095), (.33, .22, .14), (.022, .013, .008)))
    mats["eye"] = eye_material(IRIS)
    skins = skin_parts(P, CREW, masks, lambda z, t, c: (z == 1) & (t > CUFF - .06) | (np.abs(c[:, 0]) > .45))
    log("skin painted")
    hole = NeckLine(P, vee=.040, wide=30)

    def ease(z, t, p):
        q = p[:, 2]
        body = .013 + .008 * np.exp(-((q - 1.10) / .05) ** 2) - .006 * smooth(1.44, 1.52, q)
        arm = .011 + .006 * smooth(.10, .20, t)
        leg = (.014 + .003 * smooth(.42, .30, q) - .004 * smooth(.75, .85, q)) * smooth(.207, .240, q)
        return np.where(z == 1, arm, np.where(z == 2, leg, body))

    def keep(z, t, c):
        return np.where(z == 1, t < CUFF - .012, np.where(z == 2, c[:, 2] > HEM, hole.outside(c)))
    planes = sleeve_ends(CUFF - .012) + [((sg * .13, .01, HEM), (0, 0, 1), .12) for sg in (1, -1)] + [hole]
    tight = lambda z, t, p: np.where(z == 1, .8 * smooth(CUFF - .05, CUFF - .02, t), np.where(z == 2, .9 * smooth(.250, .225, t), np.maximum(.9 * np.exp(-((p[:, 2] - 1.045) / .020) ** 2), smooth(1.46, 1.50, p[:, 2]))))
    suit = garment(P, S, mats, "jump", "Jumpsuit", {"T": trunk_art, "L": leg_art, "R": leg_art, "AL": sleeve_art, "AR": sleeve_art}, ease, keep, lambda z, t, a, p: easy_folds(z, t, a, p, belt=1.045, hem=.258, k=1.2), tight, planes,
                   fine=lambda z, t, a, p: small_folds(z, t, a, p, hem=.258, cuff=CUFF))
    log("jumpsuit folded")
    lo = suit[0]
    tr = tree_of(lo)
    A, T = snug(S["arm"], tr, -.050, CUFF + .010), snug(S["torso"], tr, .95, 1.46)
    X, B, E = Mesh(), Mesh(), Mesh()
    eyeballs(E, P)
    tee = undershirt(X, P, mats, "tee", hole)
    fold_collar(X, hole, lo, "jump")
    plate(X, A, (-.036, .092), (22, 158), .0010, .0085, "jump", "x", bev=.0055, step=.016, lip=.008, mirror=True, U0=[(0, 58), (.45, 26), (1, 40)], U1=[(0, 122), (.45, 154), (1, 140)],
          art=art_cloth("rubber", (.0050, .0095), lambda d: [d.groove(np.maximum(np.abs(((d.x * c_ + d.y * s_) / .022) % 1 - .5) * .022 - .0002, .013 - d.rim), .0022, .0030, .5) for c_, s_ in ((.7, .7), (.7, -.7))]))
    rolled_cuff(X, A, CUFF, "jump")
    belt(X, T, 1.045, .046, .0040, .0050)
    G = Mesh()
    for u, w, h, dp in ((66, .078, .100, .036), (-104, .070, .088, .034)):
        pouch(X, on_belt(T, 1.045, u, .010 + dp / 2, -.045), w, h, dp, "DEF-spine")
    # open tool roll on the right hip
    fr = on_belt(T, 1.045, -68, .012, -.055)
    o, x, y, n = fr
    plate(X, Flat((o, x, y, n), 1.2), (-.070, .052), (-.048, .048), 0, .0050, "leather", "DEF-spine", bev=.0020, step=.02, lip=.004, back=True, U0=[(0, -.036), (.3, -.048), (1, -.048)], U1=[(0, .036), (.3, .048), (1, .048)], art=art_leather)
    plate(X, Flat((o + n * .006, x, y, n), 1.2), (-.066, -.004), (-.046, .046), 0, .0110, "leather", "DEF-spine", bev=.0040, step=.02, lip=.004, back=True, U0=[(0, -.034), (.35, -.046), (1, -.046)], U1=[(0, .034), (.35, .046), (1, .046)],
          h=lambda a, b: .004 * abs(math.sin(math.pi * b * 3)), art=lambda d: (art_leather(d), [d.stitch(np.abs(d.x - k * d.w / 6), d.y, pitch=.0046, r=.0006, pucker=.003) for k in (-1, 1)]))
    c = o + n * .0125
    screwdriver(X, c - x * .029 + y * .070, -y, "DEF-spine", .15)
    screwdriver(X, c + y * .078, -y, "DEF-spine", .16, "steel")
    spanner(X, (c + x * .029 + y * .010, x, y, n), .150, "DEF-spine", w=.015)
    fr = on_belt(T, 1.045, 38, .010, -.030)
    hand_lamp(X, fr[0] + fr[3] * .015 + fr[2] * .055, -fr[2], "DEF-spine", .115, .0115)
    surf = Flat((fr[0] + fr[3] * .002, *fr[1:]))
    plate(X, surf, (-.022, .036), (-.017, .017), 0, .0285, "leather", "DEF-spine", bev=.0070, step=.02, lip=.003, art=art_leather)
    radio(X, on_belt(T, 1.045, 122, .012, -.030), "DEF-spine")
    # coiled lead from the radio, pens in the chest pocket
    work_boots(B, S, mats)
    for k, m in ((0, "steel"), (1, "accentp")):
        u = 31 + 4.5 * k
        pen(X, T.P(1.384, u) + T.N(1.384, u) * .0030, vec(0, .10, 1), "DEF-spine.003", m)
    earpiece(X, P, 1, skin=skins[0])
    hair = head_of_hair(skins[0], P, CREW, mats, (hair_short, dict(top=.060, side=.022, part=2.0, only=lambda c: not (abs(c[0]) > 5.8 and c[1] < -6.4 and c[2] < 3.6))))
    log("dressed")
    return ready_person("crew", 1.76 / 1.85, P, CREW, skins, [E.build("Eyes", mats), X.build("Kit", mats), B.build("Boots", mats)], [suit, (tee, None)], mats, fit, hair=hair)


if __name__ == "__main__":
    finish(build_crew(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
