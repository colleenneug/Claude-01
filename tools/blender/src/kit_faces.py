# ============================================================================
#  PEOPLE KIT, FACES  (id: kit_faces)   eight heads on one skull and skeleton
#  Every hairstyle of kit_hair fits every head; every outfit takes any of them.
# ============================================================================
ID = "kit_faces"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

HAIRLINE = dict(hairline=8.3, peak=.35)                                      # the same for all, or the hairstyles would not fit
FACES = {
    # fair, freckled, about thirty
    "face_01": (dict(tone=(.57, .345, .250), warm=(.50, .135, .100), cool=(.27, .160, .150), lip=(.43, .140, .120), age=.26, pores=.95, freckles=.90, hair=(.105, .046, .020), brow=.85, brow_width=.74, brow_arch=.80, lips=.62, blush=1.15, scalp=.42, dirt=.10),
                ((.040, .055, .060), (.22, .30, .33)), None),
    # deep brown skin, about sixty, short grey beard
    "face_02": (dict(tone=(.155, .076, .046), warm=(.235, .062, .042), cool=(.078, .040, .036), lip=(.200, .074, .064), age=.86, pores=1.25, spots=.25, hair=(.120, .114, .108), grey=.55, brow=.95, brow_width=1.0, brow_arch=.55, brow_colour=(.120, .114, .108), lips=.45, blush=.5,
                     scalp=.34, veins=.25, shine=.5, beard=.55, beard_line=-1.2, scars=(([(-3.4, 3.8), (-3.9, 1.9)], .09, .18),)),
                ((.030, .018, .009), (.125, .072, .032)), lambda L, s: hair_beard(L, s, ln=.0145, gap=.0036, wide=.0050, mess=.26, lift=.36, mat=2)),
    # light tan, forties, a scar through one brow
    "face_03": (dict(tone=(.46, .285, .185), warm=(.42, .110, .076), cool=(.22, .130, .115), lip=(.37, .125, .105), age=.48, pores=1.1, hair=(.0120, .0105, .0105), brow=.85, brow_width=.85, brow_arch=.55, lips=.45, blush=.65, scalp=.42, stubble=.18, dirt=.16,
                     scars=(([(3.9, 4.4), (3.5, 2.6), (3.2, 1.8)], .12, .30), ([(3.1, -1.6), (2.8, -3.4)], .10, .24))),
                ((.028, .016, .008), (.130, .078, .034)), None),
    # weathered and broad, nose broken long ago, full beard
    "face_04": (dict(tone=(.45, .255, .170), warm=(.50, .115, .080), cool=(.23, .125, .110), lip=(.36, .115, .095), age=.62, pores=1.5, spots=.35, hair=(.088, .046, .022), brow=1.15, brow_width=1.12, brow_arch=.40, lips=.40, blush=1.35, scalp=.40, stubble=.6, dirt=.32,
                     beard=.85, beard_line=-.6, scars=(([(-1.2, -1.0), (.2, -1.4), (1.3, -1.1)], .10, .28), ([(-5.2, -2.0), (-4.2, -3.6)], .10, .20))),
                ((.035, .050, .062), (.20, .30, .36)), lambda L, s: hair_beard(L, s, ln=.030, gap=.0045, wide=.0074, mess=.20, mat=1)),
    # warm brown, strong nose, thirties
    "face_05": (dict(tone=(.315, .172, .104), warm=(.36, .090, .058), cool=(.160, .084, .070), lip=(.31, .092, .078), age=.32, pores=.95, hair=(.0130, .0100, .0088), brow=1.15, brow_width=.92, brow_arch=1.05, lips=.72, blush=.75, scalp=.42, dirt=.08, moles=3),
                ((.034, .022, .010), (.175, .108, .042)), None),
    # pale, gaunt, short of sleep; three thin lines of ink
    "face_06": (dict(tone=(.60, .400, .310), warm=(.46, .150, .125), cool=(.27, .190, .190), lip=(.42, .175, .160), age=.55, pores=1.0, hair=(.052, .038, .026), brow=.80, brow_width=.75, brow_arch=.70, lips=.48, blush=.55, scalp=.40, stubble=.38, veins=.9, dirt=.12,
                     ink=(([(-6.6, 1.2), (-5.0, -.6), (-4.6, -2.6)], .050, (.020, .026, .034), False), ([(-6.9, .5), (-5.5, -1.1), (-5.1, -3.0)], .034, (.020, .026, .034), False), ([(-7.0, -.4), (-6.0, -1.7), (-5.7, -3.4)], .026, (.020, .026, .034), False))),
                ((.050, .060, .055), (.28, .33, .28)), None),
    # dark skin, young, high cheekbones
    "face_07": (dict(tone=(.118, .056, .034), warm=(.215, .054, .036), cool=(.062, .031, .031), lip=(.190, .062, .056), age=.22, pores=.95, hair=(.0095, .0080, .0075), brow=.95, brow_width=.80, brow_arch=1.05, lips=.72, blush=.55, scalp=.42, shine=.85, dirt=.06,
                     scars=(([(-2.6, 4.4), (-3.0, 3.0)], .08, .18),)),
                ((.022, .013, .007), (.100, .056, .026)), None),
    # light brown, round, late fifties, laughs a lot
    "face_08": (dict(tone=(.44, .262, .180), warm=(.46, .120, .085), cool=(.22, .128, .112), lip=(.38, .120, .100), age=.80, pores=1.15, spots=.55, freckles=.15, hair=(.115, .108, .102), grey=.6, brow=.80, brow_width=.85, brow_arch=.85, brow_colour=(.060, .052, .046), lips=.55, blush=1.2, scalp=.40, veins=.45, dirt=.10),
                ((.040, .026, .012), (.200, .130, .058)), None),
}


def one_face(name, look, iris, beard):
    P, fit = kit_person(name)
    look = {**look, **HAIRLINE, "sheet": 1024}
    mats = {"eye": eye_material(iris)}
    skin = skin_parts(P, look, region_masks(HUMAN_MASKS), lambda z, t, c: np.zeros(len(c), bool))[0]
    bust_cut(skin)
    E = Mesh()
    eyeballs(E, P)
    own = [skin, *E.build("Eyes", mats).values()]
    hair, sheet = head_of_hair(skin, P, look, mats)
    ready = {name + "_brows": (hair, lambda out: hair_material(name + "_brows", strand_images(name + "_brows", sheet, out)))}
    every = [*own, hair]
    if beard:                                                            # a part of its own, so a game can leave it off
        s, hc = {**SKIN, **look}, np.array(look["hair"], float)
        L = Locks(skin)
        beard(L, s)
        sh = strand_sheet(hc * .45, hc * 1.25, hc * 2.0 + .01, brow=hc * 1.35, grey=look.get("grey", 0.0), size=1024 if QUICK else 2048, seed=8)
        b = L.build("Beard", hair_material("Beard", strand_images("beard_" + name, sh, None)))
        ready[name + "_beard"] = (b, lambda out: hair_material(name + "_beard", strand_images(name + "_beard", sh, out)))
        every.append(b)
    rig = kit_rig(name.title(), P, fit, every)
    log("%s: %d faces" % (name, sum(len(o.data.polygons) for o in every)))
    return dict(rig=rig, sets={name + "_skin": [(o, None) for o in own]}, ready=ready, detail=[], parts=every)


def build_kit_faces():
    new_scene("Kit faces")
    CANVASES.reset()
    only = os.environ.get("KIT_ONLY", "").split(",")
    pack = {n: one_face(n, *v) for n, v in FACES.items() if only == [""] or n in only}
    in_a_row(pack)
    return dict(pack=pack, parts=[o for r in pack.values() for o in r["parts"]], sets={k: v for r in pack.values() for k, v in r["sets"].items()})


if __name__ == "__main__":
    finish(build_kit_faces(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
