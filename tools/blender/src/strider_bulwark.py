# ============================================================================
#  BULWARK STRIDER  (id: strider_bulwark)   the tank, 2.04 m, A-pose
#  "They fed you a ship."  Armour cut from hull plate, bulkheads and hatches.
# ============================================================================
ID = "strider_bulwark"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)
SIZE = 1.135                                  # modelling size -> real size
HULL, STEEL, DARK, PATCH, RUST = "enamel", "gun", "dark", "blue", "third"

set_arm(vec(.246, .010, 1.462), vec(.462, .030, 1.250), vec(.640, -.012, 1.070), vec(.62, -.10, -.78), 1.20)


def stance(z):
    """How far each leg stands outside a normal stance."""
    return .022 + .024 * float(smooth(.95, .10, z))


DXF, FOOT_L = stance(0.0), 1.17


def surfaces():
    s = body_surfaces(1.13, stance)
    s["cuirass"] = Limb([
        (.97, (0, .004, .97), .176, .132, .134, 2.7), (1.06, (0, .002, 1.06), .172, .134, .126, 2.8), (1.14, (0, .000, 1.14), .186, .154, .134, 3.0),
        (1.23, (0, .000, 1.23), .216, .180, .150, 3.1), (1.32, (0, .002, 1.32), .242, .196, .164, 3.1),
        (1.40, (0, .005, 1.40), .252, .196, .170, 3.1), (1.46, (0, .008, 1.46), .240, .176, .164, 2.9),
        (1.51, (0, .010, 1.51), .204, .148, .148, 2.6), (1.56, (0, .010, 1.56), .160, .126, .130, 2.3)])
    s["collar"] = Limb([
        (1.470, (0, .006, 1.470), .196, .166, .160, 2.5), (1.530, (0, .004, 1.530), .168, .150, .148, 2.4),
        (1.590, (0, .002, 1.590), .160, .150, .148, 2.4), (1.690, (0, .002, 1.690), .170, .162, .160, 2.4)])
    s["thigh"] = Limb([(z, (c[0] + stance(z), c[1], z), a, b, e, n) for z, c, a, b, e, n in (
        (.52, (.115, .000), .080, .086, .078, 2.6), (.60, (.113, -.004), .092, .098, .088, 2.8), (.70, (.110, -.006), .104, .112, .102, 2.8),
        (.80, (.106, -.006), .112, .118, .112, 2.8), (.90, (.100, -.004), .114, .116, .118, 2.6), (.98, (.092, .004), .112, .112, .120, 2.4))])
    s["greave"] = Limb([(z, (c[0] + stance(z), c[1], z), a, b, e, n) for z, c, a, b, e, n in (
        (.09, (.126, .008), .066, .072, .068, 3.0), (.16, (.125, .008), .073, .080, .074, 3.4), (.26, (.123, .008), .084, .092, .088, 3.6),
        (.36, (.120, .006), .091, .100, .096, 3.6), (.44, (.118, .002), .090, .102, .090, 3.4), (.50, (.117, .000), .084, .098, .080, 3.0))])
    s["gaunt"] = Limb([(t, arm_c(t), a, b, c, n) for t, a, b, c, n in (
        (L_UP + .010, .072, .074, .070, 2.6), (L_UP + .055, .084, .084, .078, 3.0), (L_UP + .12, .084, .084, .078, 3.2),
        (L_UP + .19, .072, .076, .070, 3.0), (L_ARM + .010, .064, .072, .066, 2.8), (L_ARM + .045, .066, .078, .070, 2.8))])
    s["foot"], s["ank"] = foot_surfaces(1.44, 1.32, DXF, FOOT_L)
    s["rere"] = Limb([(t, arm_c(t), a, a, a, 2.6) for t, a in ((.02, .080), (.10, .084), (.20, .080), (L_UP - .02, .072))])
    H = [(1.522, -.004, .064, .078, .076, 2.5), (1.545, -.006, .082, .104, .092, 2.8), (1.580, -.006, .096, .121, .104, 3.1),
         (1.625, -.004, .104, .126, .112, 3.5), (1.670, -.002, .106, .124, .116, 3.7), (1.703, .000, .104, .118, .116, 3.8),
         (1.728, .003, .094, .102, .108, 3.7), (1.744, .006, .076, .080, .090, 3.4), (1.752, .008, .048, .052, .060, 3.0), (1.755, .009, .008, .008, .009, 2.2)]
    s["head"] = Limb([(z, (0, y, z), a, b, c, n) for z, y, a, b, c, n in H])
    s["dome"] = Ray(s["head"], (0, .000, 1.655))
    return s


# ---------------------------------------------------------------- artwork ---
def art_ship(line=.013, trim=.0055, rivet=.021, bolts=.0044, extra=None, soot=(), welds=(), **k):
    """Hull plate: thick border, rivet row, welds with heat tint, blast marks."""
    base = art_jog(line, trim, 0, rivet=0, **k)

    def art(d):
        base(d)
        W, H = d.w / 2, d.t / 2
        if rivet:
            i = (line or trim) + .0062
            ph = (d.arc / rivet) % 1.0 - .5
            q = np.hypot(ph * rivet, d.rim - i)
            d.sink(q - .0040, .0005, .0010)
            d.h += (.0017 * np.sqrt(np.clip(1 - (q / .0030) ** 2, 0, 1))).astype(np.float32)
            d.paint("trim", q - .0024, .55, .0010)
        if bolts:
            d.bolts((line or trim) + .0062, bolts)
        for w in welds:
            d.weld([(x * W, y * H) for x, y in w], .0034, .013)
        for cx, cy, r in soot:
            d.scorch(cx * W, cy * H, r)
        d.dents(6, (.004, .013), .0007)
        d.scrapes(min(9, int(d.w * d.t * 150)))
        d.aged()
        if extra:
            extra(d)
    return art


def art_door(d):
    """Shin bulkhead: recessed door, rubber seal, pressed ribs, stencil."""
    W, H = d.w / 2, d.t / 2
    art_ship(.0095, .0046, .024, 0)(d)
    f = d.box(0, 0, 1.17 * W, 1.43 * H, 0, .010)                          # seal just inside the recess
    d.sink(np.abs(f) - .0022, .0018, .0012)
    d.paint("rubber", np.abs(f) - .0022)
    for k in (-.30, .04, .38):                                          # stiffening ribs
        d.raise_(d.box(0, k * H, .80 * W, .015, 0, .006), .0042, .0060)
    d.text("BULKHEAD 02" if d.side < 0 else "BULKHEAD 07", 0, -.50 * H, .0072)
    d.stripes(np.maximum(d.box(0, .865 * H, 1.10 * W, .014), .0105 - d.rim), .0130, "accent")
    if d.side < 0:
        d.scorch(.42 * W, -.55 * H, .075)
    else:
        d.scorch(-.60 * W, .10 * H, .050, .8, 0)


# ----------------------------------------------------------------- helmet ---
def helmet(M, S):
    H, D, B = S["head"], S["dome"], "DEF-spine.006"
    M.density = .55
    grid_tube(M, loft(H, 1.525, 1.752, 16, 28, -.012), DARK, B)
    M.density = 1.50

    def lens(d):
        """Bridge window: a hot filament behind amber glass, split into panes, dimming to the frame."""
        wide = d.w > d.t
        v, L = (d.y, d.x) if wide else (d.x, d.y)
        half = (d.t if wide else d.w) / 2
        if wide:
            v = v + .22 * half                                          # the brow hides the top, so the filament sits low
        g = .03 + .19 * np.exp(-(v / (half * .60)) ** 2) + .74 * np.exp(-(v / (half * .13)) ** 2)
        if wide:
            g *= .72 + .28 * np.exp(-(L / (.30 * d.w)) ** 2)
            for k in (-.38, -.19, .19, .38):
                g *= 1 - .80 * np.exp(-((L - k * d.w) / .0011) ** 2)
        else:
            g *= np.clip(.45 + .75 * (L / d.t + .5), 0, 1)
        g *= .90 + .10 * np.sin(d.y / .00062)
        d._mask("glow", g * np.clip(d.rim / .0022, 0, 1))
    dip = lambda b: -.011 * math.exp(-((b - .5) / .20) ** 2)             # the slit frowns toward the middle
    # the T: one slit across, one slot down, set deep in the plate
    plate(M, H, (1.644, 1.668), (-62, 62), -.0078, .003, "visor", B, bev=.0009, step=.016, lip=.002, T0=lambda b: 1.643 + dip(b), T1=lambda b: 1.670 + dip(b), art=lens)
    plate(M, H, (1.536, 1.642), (-3.2, 3.2), -.0074, .003, "visor", B, bev=.0009, step=.016, lip=.002, art=lens)
    # face: two thick steel slabs, sloped like a ship's prow, leave the slot between them
    plate(M, H, (1.530, 1.650), (2, 98), .002, .018, STEEL, B, bev=.0046, step=.018, lip=.012, mirror=True, sided=True,
          T0=[(0, 1.536), (.30, 1.528), (.62, 1.546), (1, 1.576)], T1=lambda b: 1.6480 + dip(.5 + .5 * b) + .012 * float(smooth(.52, .72, b)),
          U0=[(0, 3.6), (.30, 1.9), (1, 1.5)], U1=[(0, 74), (.35, 96), (1, 98)], h=lambda a, b: .009 * bump(b, .03, .15) * (1 - .4 * a),
          art=lambda d: art_ship(.0075, .0036, 0, .0032, slots=[(.36, -.10, .032, .040, 5, 0)], cuts=[[(-.34, -1), (-.34, .36), (-.14, .60), (1, .60)]],
                                 welds=[[(-.34, -.30), (-1, -.36)]] if d.side < 0 else (), extra=lambda d: d.text("E.C." if d.side < 0 else "02", .36 * d.w / 2, .30 * d.t / 2, .0075))(d))
    plate(M, H, (1.536, 1.633), (1.0, 2.3), -.006, .017, DARK, B, bev=.0018, step=.022, lip=.003, mirror=True, art=art_jog(0, .0016, 0))
    # brow: a single heavy beam that overhangs the slit
    plate(M, H, (1.668, 1.722), (-102, 102), .003, .023, HULL, B, bev=.0054, step=.0125, lip=.010,
          T0=lambda b: 1.6675 + dip(b) - .007 * float(smooth(.30, .42, abs(b - .5))), T1=[(0, 1.704), (.20, 1.710), (.29, 1.721), (.71, 1.721), (.80, 1.710), (1, 1.704)],
          h=lambda a, b: .010 * (1 - a) * bump(b, .5, .32),
          art=art_ship(.0078, .0038, 0, .0036, cuts=[[(-.46, 1), (-.46, -1)], [(.46, 1), (.46, -1)]], welds=[[(.13, 1), (.10, .1), (.16, -1)]],
                       extra=lambda d: (d.rivets(.0125, .018, .0022), d.scorch(.20 * d.w, .10 * d.t, .055))))
    # crown: a low steel spine between two roof plates
    ridge = lambda a, b: .011 * (1 - abs(2 * b - 1)) ** .8 * math.sin(math.pi * min(1, .12 + a * .95))
    plate(M, D, (32, 150), (-17, 17), .005, .013, STEEL, B, bev=.0040, step=.016, lip=.008, h=ridge, U0=[(0, -15), (.5, -14), (1, -20)], U1=[(0, 15), (.5, 14), (1, 20)], art=art_ship(.0068, .0034, .019, 0, slots=[(0, -.52, .016, .022, 3, 0)]))
    plate(M, D, (24, 150), (15, 70), .002, .013, HULL, B, bev=.0044, step=.016, lip=.010, mirror=True, sided=True, eb=(.44,), h=lambda a, b: .0085 * (1 - abs(b - .44) / .56) * math.sin(math.pi * min(1, .08 + .92 * a)) ** .6, U0=[(0, 16), (.5, 15), (1, 20)], U1=[(0, 60), (.18, 70), (.80, 70), (1, 52)],
          art=lambda d: art_ship(.0088, .0042, .020, .0034, cuts=[[(-1, .15), (.2, .15), (.5, -.2), (1, -.2)]], soot=[(.1, -.35, .060)] if d.side > 0 else (), extra=lambda d: d.text("02", .02 * d.w, .10 * d.t, .022, -90) if d.side < 0 else None)(d))
    # ear drums: hatch hinges with a slotted cap
    p, x, y, n = on(H, 1.632, 94, .013)
    lathe(M, [(.036, 0), (.036, .013), (.0315, .018), (.0262, .018), (.0262, .0125), (.019, .0125), (.017, .021), (.006, .022)], p, n, STEEL, B, 26, True)
    for k in range(6):
        a = rad(60 * k + 15)
        lathe(M, [(.0034, .0165), (.0034, .0205), (.0018, .0215)], p + (x * math.cos(a) + y * math.sin(a)) * .0289, n, DARK, B, 7, True, wear=False)
    box(M, (p + n * .022, x, y, n), (.027, .0065, .006), DARK, B, .0016, 1, mirror=True)
    # back of the skull and neck lames
    plate(M, H, (1.588, 1.738), (100, 260), .002, .014, STEEL, B, bev=.0044, step=.020, lip=.010, T1=[(0, 1.716), (.18, 1.720), (.34, 1.7385), (.66, 1.7385), (.82, 1.720), (1, 1.716)], U0=[(0, 112), (.4, 101), (1, 103)], U1=[(0, 248), (.4, 259), (1, 257)],
          art=art_ship(.009, .0042, .021, .0036, slots=[(-.46, -.1, .036, .040, 5, 0), (.46, -.1, .036, .040, 5, 0)], cuts=[[(-.18, 1), (-.18, -1)], [(.18, 1), (.18, -1)]]))
    plate(M, H, (1.540, 1.600), (104, 256), .006, .009, DARK, B, bev=.0030, step=.030, lip=.006, art=art_jog(0, .0032, 0, cuts=[[(-1, 0), (1, 0)]]))
    # work lamp on the right temple
    p, x, y, n = on(H, 1.692, -60, .022)
    f = vec(0, -1, 0)
    lathe(M, [(.011, -.030), (.0150, -.024), (.0150, .010), (.0122, .014), (.0112, .0125)], p + n * .011, f, STEEL, B, 16)
    lathe(M, [(.0114, .011), (.0090, .0142), (.003, .0155)], p + n * .011, f, "light", B, 16, wear=False)
    box(M, (p + n * .002 + vec(0, .010, 0), x, y, n), (.020, .020, .016), DARK, B, .0025, 1)
    # breathing hoses drop from the jaw into the collar
    a = H.P(1.552, 60) + H.N(1.552, 60) * .010
    tube(M, [a, a + vec(.014, -.012, -.018), a + vec(.022, .000, -.040), a + vec(.020, .012, -.066)], .0110, "hose", "x", 10, ribs=8, mirror=True,
         weights=lambda q: {"DEF-spine.006": 1 - q, "DEF-spine.003": q})
    M.density = 1.0


# ------------------------------------------------------------------ torso ---
def ring_of(M, p, x, y, n, R, count, r, h, mat, bone, phase=0.0, mirror=False):
    for k in range(count):
        a = rad(360 * k / count + phase)
        lathe(M, [(r, -.001), (r, h * .7), (r * .62, h)], p + (x * math.cos(a) + y * math.sin(a)) * R, n, mat, bone, 6, mirror, wear=False)


def torso_armour(M, S):
    T, C, K = S["torso"], S["cuirass"], S["collar"]
    CH, AB, LO = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001"
    M.density = 1.12
    # gorget: a welded coaming the helmet sits down inside
    plate(M, K, (1.490, 1.580), (-66, 66), .000, .018, STEEL, CH, bev=.0050, step=.030, lip=.014, back=True,
          T1=[(0, 1.598), (.16, 1.586), (.34, 1.542), (.66, 1.542), (.84, 1.586), (1, 1.598)], art=art_ship(.011, .0050, .022, 0, welds=[[(-.44, -1), (-.44, 1)], [(.44, -1), (.44, 1)]]))
    plate(M, K, (1.490, 1.606), (62, 298), -.001, .018, STEEL, CH, bev=.0050, step=.034, lip=.014, back=True,
          T1=[(0, 1.598), (.22, 1.624), (.34, 1.634), (.66, 1.634), (.78, 1.624), (1, 1.598)],
          art=art_ship(.012, .0055, .024, 0, slots=[(0, .10, .060, .030, 4, 0)], cuts=[[(-.22, 1), (-.22, -1)], [(.22, 1), (.22, -1)]]))
    # under-breast: one steel slab, ear to ear
    plate(M, C, (1.268, 1.500), (-86, 86), .003, .014, STEEL, CH, bev=.0045, step=.036, lip=.016,
          T0=[(0, 1.310), (.2, 1.280), (.36, 1.262), (.64, 1.262), (.8, 1.280), (1, 1.310)], art=art_ship(.012, .0055, .024, .0044))
    # breastplate in two salvaged pieces: painted hull on one side, dark doubler with a port on the other
    plate(M, C, (1.292, 1.496), (-66, 18), .0165, .018, HULL, CH, bev=.0058, step=.030, lip=.016, mirror=False,
          T0=[(0, 1.352), (.22, 1.318), (.50, 1.290), (1, 1.290)], T1=[(0, 1.470), (.3, 1.490), (.52, 1.502), (1, 1.496)], U0=[(0, -44), (.32, -66), (.80, -62), (1, -50)], U1=[(0, 3), (.30, 5), (.62, 20), (1, 22)],
          art=lambda d: art_ship(.0135, .0062, .022, .0048, cuts=[[(-1, .10), (-.42, .10), (-.22, -.12), (-.22, -1)]], welds=[[(-.06, 1), (-.02, .20), (.10, -.25), (.12, -1)]],
                                 soot=[(.40, .46, .105), (-.66, -.50, .070)], extra=lambda d: (d.text("E.C.", -.27 * d.w, -.045 * d.t, .0085), d.text("02", -.30 * d.w, .12 * d.t, .030),
                                 None))(d))
    plate(M, C, (1.292, 1.496), (10, 66), .0165, .018, PATCH, CH, bev=.0058, step=.030, lip=.016,
          T0=[(0, 1.290), (.42, 1.290), (.74, 1.318), (1, 1.352)], T1=[(0, 1.496), (.45, 1.502), (.70, 1.490), (1, 1.470)], U0=[(0, 7), (.30, 9), (.62, 24), (1, 26)], U1=[(0, 44), (.32, 66), (.80, 62), (1, 50)],
          art=art_ship(.0135, .0062, .022, .0048, soot=[(-.60, -.55, .060)], extra=lambda d: emblem(d, .19 * d.w, .22 * d.t, .0150)))
    # porthole with a warm lamp behind it
    p, x, y, n = on(C, 1.372, 36, .0330)
    lathe(M, [(.045, -.002), (.045, .007), (.041, .011), (.0315, .011), (.0290, .0075), (.0290, .001)], p, n, STEEL, CH, 32)
    ring_of(M, p + n * .0105, x, y, n, .0365, 8, .0036, .0042, DARK, CH, 22)
    lathe(M, [(.0286, -.001), (.0286, .0020), (.018, .0060), (.004, .0075)], p, n, "light", CH, 24, wear=False)
    for a in (0, 90):
        k = rad(a + 45)
        u, v = x * math.cos(k) + y * math.sin(k), y * math.cos(k) - x * math.sin(k)
        box(M, (p + n * .0088, u, v, n), (.060, .0052, .0045), DARK, CH, .0012, 1)
    # deflector lip across the top of the chest
    plate(M, C, (1.478, 1.522), (-52, 52), .0230, .017, STEEL, CH, bev=.0052, step=.030, lip=.010, T0=[(0, 1.486), (.2, 1.480), (.4, 1.474), (.6, 1.474), (.8, 1.480), (1, 1.486)],
          h=lambda a, b: .010 * a, art=art_ship(.0070, .0040, 0, .0036, slots=[(-.55, 0, .030, .012, 2, 0), (.55, 0, .030, .012, 2, 0)]))
    # lower chest beam with hazard paint, then belly lames
    plate(M, C, (1.196, 1.288), (-72, 72), .004, .015, HULL, AB, bev=.0048, step=.032, lip=.014, T0=[(0, 1.232), (.24, 1.206), (.38, 1.186), (.62, 1.186), (.76, 1.206), (1, 1.232)],
          T1=[(0, 1.312), (.25, 1.294), (.75, 1.294), (1, 1.312)], art=art_ship(.0105, .0050, .023, .0040, cuts=[[(-.34, 1), (-.26, -1)], [(.34, 1), (.26, -1)]], slots=[(-.60, 0, .040, .022, 3, 0), (.60, 0, .040, .022, 3, 0)],
                                                                            extra=lambda d: d.stripes(np.maximum(d.box(0, 0, .22 * d.w, .024), .0125 - d.rim), .0165, "accent")))
    for k in range(-1, 3):
        z = 1.030 + k * .054
        w = 60 - 3 * max(k, 0)
        plate(M, C, (z, z + .070), (-w, w), -.004 + .0026 * k - .006 * (k < 0), .011, DARK if k % 2 else STEEL, LO if k < 2 else AB, bev=.0040, step=.036, lip=.010,
              T0=[(0, z + .014), (.3, z + .004), (.42, z - .004), (.58, z - .004), (.7, z + .004), (1, z + .014)], h=lambda a, b: .006 * bump(b, .5, .18),
              art=art_ship(.0080, .0042, 0, .0036, cuts=[[(-.28, -1), (-.28, 1)], [(.28, -1), (.28, 1)]]))
    for z, bn in ((.985, LO), (1.052, LO), (1.120, AB), (1.176, AB)):
        plate(M, C, (z, z + .066), (54, 128), -.008, .012, DARK, bn, bev=.0050, step=.040, lip=.008, mirror=True, art=art_knurl(.0070))
    plate(M, C, (1.196, 1.318), (76, 124), .000, .013, STEEL, AB, bev=.0045, step=.034, lip=.012, mirror=True, art=art_ship(.0100, .0048, .024, .0040, slots=[(0, 0, .044, .040, 5, 0)]))
    # back plates
    plate(M, C, (1.280, 1.500), (98, 172), .003, .016, RUST, CH, bev=.0052, step=.036, lip=.014, mirror=True, U0=[(0, 108), (.4, 98), (1, 122)], T0=[(0, 1.310), (1, 1.270)],
          art=art_ship(.0130, .0058, .024, .0044, cuts=[[(-1, .1), (0, .1), (.3, -.2), (1, -.2)]]))
    plate(M, C, (1.110, 1.296), (116, 244), -.001, .013, STEEL, AB, bev=.0045, step=.038, lip=.014, art=art_ship(.0115, .0052, .024, .0042, slots=[(-.56, 0, .046, .050, 6, 0), (.56, 0, .046, .050, 6, 0)], cuts=[[(-.22, 1), (-.22, -1)], [(.22, 1), (.22, -1)]]))
    for k in range(-1, 2):
        z = 1.030 + k * .046
        plate(M, C, (z, z + .060), (124, 236), -.004 + .002 * k, .010, DARK, LO, bev=.0036, step=.038, lip=.008, art=art_jog(0, .0036, .0034))
    backpack(M, S, CH)
    M.density = 1.0


def backpack(M, S, CH):
    """Airlock hatch and twin air tanks: the pack is a piece of the ship's door."""
    X, Y, Z = vec(-1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)         # read from behind
    o = vec(0, .182, 1.372)
    oct_ = [(0, .098), (.20, .134), (.80, .134), (1, .104)]
    neg = [(a, -b) for a, b in oct_]
    plate(M, Flat((o, X, Y, Z)), (-.146, .150), (-.134, .134), 0, .078, STEEL, CH, bev=.0110, step=.042, lip=.012, U0=neg, U1=oct_, art=art_ship(.016, .0062, .025, .0050))
    o2 = o + Z * .078
    k_ = lambda s: [(a, b * s) for a, b in oct_]
    plate(M, Flat((o2, X, Y, Z)), (-.118, .120), (-.106, .106), 0, .018, HULL, CH, bev=.0060, step=.036, lip=.008, U0=k_(-.79), U1=k_(.79),
          art=art_ship(.0115, .0055, .022, .0046, soot=[(-.62, -.60, .085)], extra=lambda d: (d.sink(d.disc(0, 0, .0700), .0024, .0020), d.groove(np.abs(d.disc(0, 0, .0740)), .0016, .0014),
                       d.text("PUSH TO OPEN", 0, .395 * d.t, .0090), [d.stripes(np.maximum(d.box(s * .385 * d.w, 0, .016, .100), .012 - d.rim), .0135, "accent") for s in (-1, 1)])))
    p = o2 + Z * .017
    # hand wheel: hub, spokes, ring
    lathe(M, [(.026, -.002), (.026, .010), (.021, .014), (.017, .014), (.015, .030), (.011, .034), (.004, .035)], p, Z, STEEL, CH, 20)
    ring = [p + Z * .026 + (X * math.cos(rad(a)) + Y * math.sin(rad(a))) * .058 for a in range(0, 361, 15)]
    tube(M, ring, .0068, STEEL, CH, 9, 25, caps=(False, False))
    for a in (90, 210, 330):
        d = X * math.cos(rad(a)) + Y * math.sin(rad(a))
        tube(M, [p + Z * .024 + d * .010, p + Z * .026 + d * .034, p + Z * .026 + d * .058], [(0, .0068), (1, .0052)], DARK, CH, 8, 5)
    for s in (-1, 1):
        q = o2 + X * s * .062 - Y * .092 + Z * .017
        lathe(M, [(.0105, -.002), (.0105, .004), (.0080, .0065)], q, Z, DARK, CH, 14)
        lathe(M, [(.0076, .003), (.0050, .0080), (.0015, .0088)], q, Z, "light", CH, 12, wear=False)
    # lifting lug
    for s in (-1, 1):
        box(M, (o + Y * .154 + X * s * .036 + Z * .040, X, Z, Y), (.012, .030, .030), DARK, CH, .003, 1)
    tube(M, [o + Y * .164 + X * v * .001 + Z * .040 for v in (-36, 0, 36)], .0070, STEEL, CH, 9, 5)
    # tanks strapped either side
    c = vec(.166, .214, 1.232)
    lathe(M, [(.016, -.014), (.028, 0), (.0370, .016), (.0370, .070), (.0345, .075), (.0345, .085), (.0370, .090), (.0370, .180), (.030, .200), (.016, .208), (.016, .224), (.009, .227)], c, (0, 0, 1), STEEL, CH, 18, True)
    for z in (.034, .140):
        lathe(M, [(.0395, z), (.0395, z + .018)], c, (0, 0, 1), DARK, CH, 18, True, caps=(False, False))
        box(M, (c + vec(-.030, .000, z + .009), X, Y, Z), (.050, .018, .030), DARK, CH, .003, 1, mirror=True)
    tube(M, [c + vec(0, 0, .224), c + vec(-.004, .002, .250), c + vec(-.040, .004, .258), c + vec(-.074, -.006, .240)], .0085, "hose", CH, 8, 10, mirror=True, caps=(False, False))
    # exhaust louvres under the pack
    plate(M, Flat((o - Y * .172 + Z * .020, X, Y, Z)), (-.028, .034), (-.090, .090), 0, .044, DARK, CH, bev=.006, step=.04, lip=.008, art=art_jog(.007, .0036, 0, slots=[(0, 0, .130, .034, 4, 0)]))


# ------------------------------------------------------------------ waist ---
def pelvis_kit(M, S):
    T, C, PE = S["torso"], S["cuirass"], "DEF-spine"
    belt = Limb([(.94, (0, .008, .94), .196, .146, .156, 2.7), (1.00, (0, .006, 1.00), .193, .145, .150, 2.7), (1.06, (0, .004, 1.06), .190, .145, .146, 2.7)])
    k = 45
    pts = [belt.P(1.004, 360 * i / (k - 1)) for i in range(k)]
    nr = [unit(belt.N(1.004, 360 * i / (k - 1)) * vec(1, 1, 0)) for i in range(k)]
    strap(M, pts, nr, .062, .0085, "leather", PE, k)
    for u0, u1 in ((26, 62), (66, 108), (112, 146)):                       # armoured belt links
        plate(M, belt, (.982, 1.026), (u0, u1), .0080, .0075, STEEL, PE, bev=.0030, step=.034, lip=.006, mirror=True, art=art_jog(.0070, .0034, .0034))
    plate(M, belt, (.978, 1.030), (154, 206), .0080, .012, STEEL, PE, bev=.0040, step=.034, lip=.006, art=art_ship(.0080, .0040, 0, .0038, slots=[(0, 0, .050, .022, 3, 0)]))
    # buckle: a small hatch
    fr = on(belt, 1.004, 0, .010)
    oc = [(0, .042), (.24, .060), (.76, .060), (1, .042)]
    plate(M, Flat(fr), (-.046, .046), (-.06, .06), 0, .017, STEEL, PE, bev=.0050, step=.030, lip=.008, U0=[(a, -b) for a, b in oc], U1=oc, art=art_ship(.0075, .0042, 0, .0042))
    oc2 = [(a, b * .64) for a, b in oc]
    plate(M, Flat((fr[0] + fr[3] * .017, *fr[1:])), (-.030, .030), (-.04, .04), 0, .007, HULL, PE, bev=.0026, step=.030, lip=.004, U0=[(a, -b) for a, b in oc2], U1=oc2, art=lambda d: (art_jog(.0045, .0022, 0)(d), emblem(d, 0, -.002, .0165)))
    # pouches and a strapped tool roll
    for u, w, h_, d, kd in ((86, .066, .100, .044, "hard"), (-78, .060, .092, .042, "soft"), (-108, .060, .092, .042, "soft"), (128, .056, .084, .040, "soft")):
        pouch(M, on(belt, .972, u, .016 + d / 2), w, h_, d, PE, kd)
    # hip lames: three thick plates each side, riding on the thigh
    hip = Limb([(z, (c, y, z), a, b, e, 2.7) for z, c, y, a, b, e in ((.70, .146, -.006, .122, .128, .122), (.80, .138, -.004, .126, .132, .130), (.90, .126, .000, .128, .134, .140), (.99, .108, .004, .124, .130, .140))])
    TH = "DEF-thigh.L"
    for k, (a, b, off, m) in enumerate(((.700, .800, .002, DARK), (.778, .886, .012, STEEL), (.862, .986, .022, HULL))):
        w0, w1 = 40 - 2 * k, 140 + 2 * k
        plate(M, hip, (a, b), (w0, w1 + 18), off, .015, m, TH, bev=.0050, step=.042, lip=.012, mirror=True, back=True, sided=m == HULL,
              T0=[(0, a + .030), (.20, a + .006), (.34, a), (.70, a), (.84, a + .006), (1, a + .026)],
              art=(lambda d: art_ship(.0120, .0056, .023, .0046, extra=lambda d: (d.text("HOLD 2" if d.side < 0 else "DECK 7", -.18 * d.w, .10 * d.t, .0130), None),
                                      soot=[(.50, -.2, .085)] if d.side < 0 else ())(d)) if m == HULL else art_ship(.0105, .0050, .025, .0042))
    plate(M, T, (.900, .985), (142, 218), .018, .014, STEEL, PE, bev=.0046, step=.036, lip=.010, U0=[(0, 158), (1, 142)], U1=[(0, 202), (1, 218)], art=art_ship(.0100, .0048, .024, 0))
    plate(M, T, (.900, .985), (-24, 24), .016, .014, STEEL, PE, bev=.0046, step=.030, lip=.010, U0=[(0, -9), (.4, -20), (1, -25)], U1=[(0, 9), (.4, 20), (1, 25)], art=art_ship(.0085, .0042, 0, .0034))


# -------------------------------------------------------------- shoulders ---
def pauldron(M, side):
    """Left: a cut from the ship's name board. Right: a bulkhead with ribs and a grab rail."""
    mir = "R" if side == "R" else False
    UB = "DEF-upper_arm.L"
    k_ = 1.08 if side == "L" else 1.0
    c = SH + vec(.022, -.002, .004)
    P = Ball(c, (.158 * k_, .140 * k_, .150 * k_), n=2.7)
    kw = dict(lip=.018, mirror=mir, back=True)
    plate(M, Ball(c, (.134 * k_, .118 * k_, .126 * k_), n=2.5), (-44, 118), (-68, 68), 0, .012, DARK, UB, bev=.0045, step=.052, lip=.004, mirror=mir, U0=[(0, -50), (.4, -68), (1, -50)], U1=[(0, 50), (.4, 68), (1, 50)], art=art_knurl(.0075))
    for k, (a, b, off, m) in enumerate(((-66, -34, -.018, DARK), (-46, -12, -.006, STEEL), (-24, 14, .005, STEEL if side == "L" else PATCH))):
        w = 54 + 6 * k
        plate(M, P, (a, b), (-w, w), off, .015, m, UB, bev=.0050, step=.040, **kw, U0=[(0, -w + 12), (.45, -w), (1, -w)], U1=[(0, w - 12), (.45, w), (1, w)], art=art_ship(.0105, .0050, .023, .0044))
    U0, U1 = soft((0, -60), (.10, -69), (.30, -74), (.60, -69), (.84, -52), (1, -36)), soft((0, 60), (.10, 69), (.30, 74), (.60, 69), (.84, 52), (1, 36))
    rim = lambda a, b: .003 * math.sin(math.pi * a) + .010 * bump(a, .95, .09) * math.sin(math.pi * b)      # rolled inner edge turns shots away from the neck
    if side == "L":
        def board(d):
            # ship's lettering runs off the edge: this was cut from something far bigger
            art_ship(.0160, .0068, .024, .0054, welds=[[(-1, .28), (-.40, .20), (.10, .24), (1, .10)]], soot=[(.42, .50, .11), (-.70, -.55, .070)])(d)
            d.text("RECOVERY", .06 * d.w, -.235 * d.t, .074, 0, w=.20)
            d.clear("decal", d.rim - .0175)
        plate(M, P, (-2, 120), (-74, 74), .016, .023, HULL, UB, bev=.0072, step=.025, **kw, U0=U0, U1=U1, h=rim, art=board)
        # doubler patch riveted over a hole
        plate(M, P, (50, 86), (8, 44), .0380, .008, STEEL, UB, bev=.0030, step=.030, lip=.006, mirror=mir, U0=[(0, 12), (.2, 7), (1, 11)], U1=[(0, 40), (.3, 45), (1, 36)], art=art_ship(.0040, .0030, .017, 0))
        return
    plate(M, P, (-2, 120), (-74, 74), .016, .021, HULL, UB, bev=.0068, step=.025, **kw, U0=U0, U1=U1, h=rim,
          art=art_ship(.0150, .0066, .024, .0052, soot=[(-.45, .05, .10)], cuts=[[(-1, -.50), (1, -.50)]], extra=lambda d: d.stripes(np.maximum(np.abs(d.y + .335 * d.t) - .0150, .0165 - d.rim), .0200, "accent")))
    for u in (-36, 0, 36):                                              # bulkhead ribs
        tt = ((20, 1), (38, 1), (56, .94), (74, .84), (92, .70))
        strap(M, [P.P(t, u * k) + P.N(t, u * k) * .034 for t, k in tt], [P.N(t, u * k) for t, k in tt], .024, .0135, STEEL, UB, 9, mirror=mir, art=art_jog(0, .0032, 0, rivet=.022))
    g = [P.P(47, u) + P.N(47, u) * o for u, o in ((-21, .034), (-20, .060), (-9, .067), (9, .067), (20, .060), (21, .034))]
    tube(M, g, .0068, DARK, UB, 9, 19, mirror=mir)
    for u in (-21, 21):
        p, x, y, n = on(P, 47, u, .0355)
        lathe(M, [(.0140, 0), (.0140, .004), (.009, .007)], p, n, STEEL, UB, 10, mir)
    p, x, y, n = on(P, 66, 18, .0370)
    lathe(M, [(.0105, -.002), (.0105, .005), (.0080, .0072)], p, n, DARK, UB, 14, mir)
    lathe(M, [(.0076, .004), (.0052, .0092), (.0015, .0100)], p, n, "light", UB, 12, mir, wear=False)


# ------------------------------------------------------------------- arms ---
def arms(M, S):
    A, G = S["arm"], S["gaunt"]
    UB, FB = "DEF-upper_arm.L", "DEF-forearm.L"
    pauldron(M, "R")
    pauldron(M, "L")
    plate(M, S["rere"], (.110, .262), (-22, 202), .000, .014, STEEL, UB, bev=.0048, step=.038, lip=.012, mirror=True, T1=[(0, .232), (.25, .244), (.36, .266), (.64, .266), (.75, .244), (1, .232)],
          art=art_ship(.0105, .0050, .022, .0040, slots=[(0, .25, .036, .032, 4, 0)]))
    for t in (.160, .206):
        surf_strap(M, A, [(t, 190 + 11.2 * i) for i in range(15)], .003, .024, .0046, "leather", UB, n=11, mirror=True)
    buckle(M, on(A, .183, 318, .007, up=-HAND), .036, .032, UB, True)
    # elbow: domed cop with a side wing
    e = vec(*arm_c(L_UP)) + vec(0, .004, 0)
    ax = unit(WR - SH)
    out = unit(vec(A45 * .60, .78, A45 * .60))
    E = Ball(e, (.086, .082, .080), out=tuple(out), up=tuple(-ax), side=tuple(np.cross(out, -ax)), n=2.5)
    plate(M, E, (-52, 52), (-64, 64), -.002, .013, RUST, FB, bev=.0045, step=.030, lip=.010, mirror=True, back=True, U0=[(0, -30), (.28, -50), (.40, -64), (.60, -64), (.72, -50), (1, -30)], U1=[(0, 30), (.28, 50), (.40, 64), (.60, 64), (.72, 50), (1, 30)],
          h=lambda a, b: .010 * bump(b, .5, .16) * math.sin(math.pi * a), art=art_ship(.0100, .0050, 0, .0044, extra=lambda d: d.rivets(.017, .020, .0024)))
    p, x, y, n = on(E, 0, 0, .020)
    lathe(M, [(.024, 0), (.024, .007), (.019, .011), (.013, .011), (.011, .016), (.003, .017)], p, n, STEEL, FB, 14, True)
    # gauntlet: hull sleeve, belly plate, armour block, flared cuff
    F0, F1 = L_UP + .050, L_ARM - .004
    plate(M, G, (F0, F1), (-6, 186), .000, .016, HULL, FB, bev=.0052, step=.034, lip=.014, mirror=True, sided=True, T0=[(0, F0 + .012), (.24, F0), (.34, F0 - .012), (.66, F0 - .012), (.76, F0), (1, F0 + .012)],
          art=lambda d: art_ship(.0125, .0056, .022, .0046, welds=[[(-1, -.35), (-.52, -.20), (-.44, .30), (-.60, 1)]], soot=[(.55, -.45, .080)] if d.side < 0 else [(-.60, .50, .070)],
                                 extra=lambda d: (d.text("LIFT" if d.side > 0 else "NO STEP", .345 * d.w, -.02 * d.t, .0095, 180)))(d))
    plate(M, G, (F0 + .008, F1), (188, 352), -.002, .013, STEEL, FB, bev=.0045, step=.036, lip=.012, mirror=True, art=art_ship(.0105, .0050, .024, .0040, slots=[(0, -.1, .044, .048, 6, 0)]))
    plate(M, G, (F0 + .010, F1 - .040), (50, 130), .0155, .015, STEEL, FB, bev=.0050, step=.032, lip=.008, mirror=True, U0=[(0, 66), (.20, 50), (.80, 50), (1, 62)], U1=[(0, 114), (.20, 130), (.80, 130), (1, 118)],
          ea=(.22, .27, .73, .78), eb=(.18, .23, .77, .82), h=lambda a, b: -.0070 * float(smooth(.20, .28, a) * smooth(.80, .72, a) * smooth(.16, .24, b) * smooth(.84, .76, b)),
          art=art_ship(.0060, .0040, 0, .0040))
    for k in (-1, 0, 1):
        p, x, y, n = on(G, (F0 + F1) / 2 - .015 + .0215 * k, 90, .0232)
        lathe(M, [(.0098, -.001), (.0098, .0034), (.0082, .0050), (.0070, .0040), (.0068, .0010)], p, n, DARK, FB, 16, True)
        lathe(M, [(.0069, .0008), (.0058, .0030), (.0034, .0044), (.0010, .0048)], p, n, "light", FB, 16, True, wear=False)
    plate(M, G, (F1 - .006, L_ARM + .040), (-4, 184), .008, .012, STEEL, FB, bev=.0042, step=.034, lip=.012, mirror=True, back=True, T1=[(0, L_ARM + .022), (.3, L_ARM + .038), (.7, L_ARM + .038), (1, L_ARM + .022)], art=art_ship(.0075, .0040, .021, 0))
    plate(M, G, (F1 - .004, L_ARM + .022), (190, 350), .004, .009, DARK, FB, bev=.0034, step=.034, lip=.010, mirror=True, back=True, art=art_jog(0, .0036, 0))


def heavy_hands(M, mats):
    """Work gauntlets: thick leather glove, plated knuckles and fingers, sewn grip pads."""
    q = HK
    M.density = 1.45                                                    # hands fill the screen in first person
    palm = gloves(M, mats, .0069)
    HB = "DEF-hand.L"
    # back of the hand: broad plate, raised knuckle bar
    plate(M, palm, (.010 * q, .078 * q), (26, 154), .003, .009, STEEL, HB, bev=.0032, step=.022, lip=.008, mirror=True, back=False, U0=[(0, 50), (.35, 30), (1, 26)], U1=[(0, 130), (.35, 150), (1, 154)],
          h=lambda a, b: .003 * a, art=art_ship(.0070, .0034, 0, .0030, cuts=[[(-.34, -1), (-.34, .1), (-.20, .3), (.20, .3), (.34, .1), (.34, -1)]], slots=[(0, -.35, .018, .018, 3, 0)]))
    plate(M, palm, (.066 * q, .094 * q), (22, 158), .010, .0095, HULL, HB, bev=.0032, step=.018, lip=.006, mirror=True,
          h=lambda a, b: .0040 * abs(math.sin(4 * math.pi * b)) * math.sin(math.pi * a), art=art_jog(.0050, .0026, 0, cuts=[[(k, -1), (k, 1)] for k in (-.5, 0, .5)]))
    # sewn palm patch
    plate(M, palm, (.012 * q, .088 * q), (218, 322), .0004, .0022, "leather", HB, bev=.0010, step=.024, lip=.003, mirror=True, U0=[(0, 236), (.3, 220), (1, 218)], U1=[(0, 304), (.3, 320), (1, 322)], art=art_leather)
    oval = dict(T0=lambda b: .17 * (2 * b - 1) ** 2, T1=lambda b: 1 - .17 * (2 * b - 1) ** 2)      # rounded shield outline, no sharp corners
    round_ = lambda w, e0=.62, e1=.62: soft((0, e0 * w), (.10, .84 * w if e0 < .8 else e0 * w), (.30, w), (.70, w), (.90, .84 * w if e1 < .8 else e1 * w), (1, e1 * w))
    neg = lambda f: (lambda x: -f(x))
    for nm, J in fingers():
        th = nm == "thumb"
        r = q * (.0124 if th else (.0095 if nm == "f_pinky" else .0107))
        if not th:                                                      # knuckle caps
            kn = Ball(J[0] - PALM_N * .001, (.0158 * q, .0138 * q, .0126 * q), out=tuple(-PALM_N), up=tuple(-HAND), side=tuple(-Y_))
            plate(M, kn, (-46, 40), (-58, 58), .0008, .0042, STEEL, "DEF-%s.01.L" % nm, bev=.0021, step=.010, lip=.003, mirror=True, U0=neg(round_(58)), U1=round_(58), T0=lambda b: -46 + 15 * (2 * b - 1) ** 2, T1=lambda b: 40 - 15 * (2 * b - 1) ** 2, art=art_jog(0, .0019, 0))
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            want = -PALM_N if not th else vec(.35, -.55, .5)
            up = unit(want - d * np.dot(want, d))
            f0, f1 = (.26, 1.0) if k == 0 and not th else (.03, 1.0) if k < 2 else (.0, 1.10)
            at = lambda f, s_: (f, tuple(a + (b - a) * (f0 + (f1 - f0) * f)), r * s_, r * s_, r * s_, 2.3)
            fl = Limb([at(0, 1), at(.62, .97), at(1, .97 if k < 2 else .66)], front=tuple(up))
            bone = "DEF-%s.0%d.L" % (nm, k + 1)
            w = round_(72, .72, .72)            # rounded shells that hug the finger; the last one hoods the tip
            plate(M, fl, (0, 1), (-70, 70), .0008, .0046, HULL if k == 1 else STEEL, bone, bev=.0023, step=.0105, lip=.003, mirror=True, U0=neg(w), U1=w, **oval,
                  h=lambda a_, b_: .0016 * bump(b_, .5, .24) * math.sin(math.pi * min(1, a_ + .1)), art=art_jog(.0044 if k == 1 else 0, .0019, 0, cuts=[[(-.55, -.45), (.55, -.45)]] if k == 0 else ()))
            if k < 2:                                                   # grip pad on the inside of each joint
                plate(M, fl, (.10, .90), (138, 222), .0002, .0016, "leather", bone, bev=.0008, step=.020, lip=.002, mirror=True, art=art_leather)
    M.density = 1.0


# ------------------------------------------------------------------- legs ---
def legs(M, S):
    L, Q, Gv = S["leg"], S["thigh"], S["greave"]
    TH, SHN = "DEF-thigh.L", "DEF-shin.L"
    # cuisse: dark underplate, painted slab, bolted wear strip
    plate(M, Q, (.590, .880), (-74, 128), .000, .013, STEEL, TH, bev=.0048, step=.042, lip=.014, mirror=True, T0=[(0, .640), (.24, .608), (.40, .590), (.62, .600), (1, .660)], T1=[(0, .800), (.3, .860), (1, .880)], art=art_ship(.0115, .0054, .025, 0))
    plate(M, Q, (.846, .968), (-60, 62), -.005, .012, DARK, TH, bev=.0045, step=.040, lip=.012, mirror=True, T1=[(0, .930), (.4, .955), (1, .968)], art=art_ship(.0100, .0048, .025, 0))
    plate(M, Q, (.648, .870), (-56, 66), .0125, .016, HULL, TH, bev=.0056, step=.036, lip=.014, mirror=True, sided=True,
          T0=[(0, .706), (.20, .680), (.32, .650), (.62, .650), (.76, .680), (1, .706)], T1=[(0, .792), (.26, .842), (.42, .866), (1, .878)], U0=[(0, -40), (.25, -56), (1, -50)], U1=[(0, 54), (.25, 68), (1, 64)], h=lambda a, b: .005 * bump(b, .46, .26),
          art=lambda d: art_ship(.0135, .0060, .023, .0048, cuts=[[(-.36, -1), (-.36, .24), (-.16, .46), (1, .46)]], welds=[[(-1, -.12), (-.62, -.02), (-.36, -.16)]], soot=[(.40, -.30, .095)] if d.side > 0 else [(-.50, .30, .070)],
                                 extra=lambda d: (d.text("07", .17 * d.w, .05 * d.t, .030) if d.side > 0 else d.text("CUT HERE", .15 * d.w, -.30 * d.t, .0095), None))(d))
    plate(M, Q, (.680, .850), (74, 122), .0135, .012, STEEL, TH, bev=.0044, step=.038, lip=.010, mirror=True, U0=[(0, 80), (.2, 74), (1, 76)], art=art_ship(.0090, .0046, 0, .0044, slots=[(0, .1, .036, .070, 7, 0)]))
    # back of the thigh: ribbed panel under the straps
    plate(M, Q, (.600, .850), (126, 288), -.006, .012, DARK, TH, bev=.0045, step=.046, lip=.012, mirror=True, T0=[(0, .640), (.5, .622), (1, .640)], T1=[(0, .850), (.5, .834), (1, .850)],
          art=art_ship(.0105, .0050, 0, .0040, cuts=[[(-.35, 1), (-.35, -1)], [(.35, 1), (.35, -1)]], slots=[(0, 0, .050, .080, 7, 0)]))
    for z in (.690, .785):
        surf_strap(M, Q, [(z, 122 + 13 * i) for i in range(14)], .006, .030, .0048, "leather", TH, n=12, mirror=True)
        buckle(M, on(Q, z, 222, .011), .034, .040, TH, True)
    # knee: heavy dome, brow plate, side pistons
    kx = .115 + stance(.505)
    Kn = Ball(vec(kx, .000, .512), (.100, .096, .092), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=3.1)
    plate(M, Kn, (-56, 56), (-66, 66), .000, .015, STEEL, SHN, bev=.0050, step=.034, lip=.012, mirror=True, back=True, U0=[(0, -36), (.26, -54), (.38, -66), (.62, -66), (.74, -54), (1, -36)], U1=[(0, 36), (.26, 54), (.38, 66), (.62, 66), (.74, 54), (1, 36)],
          art=art_ship(.0105, .0052, .022, 0))
    plate(M, Kn, (-42, 48), (-37, 37), .0150, .014, HULL, SHN, bev=.0048, step=.026, lip=.008, mirror=True, sided=True, U0=[(0, -9), (.34, -30), (.58, -37), (.80, -30), (1, -28)], U1=[(0, 9), (.34, 30), (.58, 37), (.80, 30), (1, 28)],
          h=lambda a, b: (.016 * (1 - abs(2 * b - 1)) + .006 * bump(b, .5, .10)) * math.sin(math.pi * (.12 + .80 * a)), art=lambda d: art_ship(.0085, .0044, 0, .0044, cuts=[[(-1, .42), (-.3, .42), (0, .22), (.3, .42), (1, .42)]], soot=[(.3, -.2, .070)] if d.side > 0 else ())(d))
    for u in (90, 270):
        p, x, y, n = on(L, .505, u, .012)
        lathe(M, [(.036, 0), (.036, .010), (.030, .015), (.019, .015), (.017, .021), (.005, .022)], p, n, DARK, SHN, 20, True)
        ring_of(M, p + n * .0145, x, y, n, .0245, 6, .0030, .0036, STEEL, SHN, 0, True)
    # greave shell, then the bulkhead door on the front with frame, latches and hinges
    plate(M, Gv, (.118, .478), (-92, 92), .000, .014, STEEL, SHN, bev=.0052, step=.042, lip=.014, mirror=True, T0=[(0, .118), (.30, .126), (.40, .150), (.60, .150), (.70, .126), (1, .118)], T1=[(0, .440), (.28, .456), (.40, .470), (.60, .470), (.72, .456), (1, .440)],
          art=art_ship(.0125, .0058, .024, 0))
    a0, a1, b0, b1 = .125, .855, .185, .815                              # clear opening of the frame
    pan = lambda a, b: float(smooth(a0 - .012, a0 + .012, a) * smooth(a1 + .012, a1 - .012, a) * smooth(b0 - .024, b0 + .024, b) * smooth(b1 + .024, b1 - .024, b))
    plate(M, Gv, (.160, .452), (-52, 52), .0120, .028, HULL, SHN, bev=.0060, step=.040, lip=.012, mirror=True, sided=True, seed=5,
          T0=[(0, .178), (.16, .162), (.84, .162), (1, .178)], T1=[(0, .436), (.16, .452), (.84, .452), (1, .436)], ea=(a0 - .013, a0, a0 + .013, a1 - .013, a1, a1 + .013), eb=(b0 - .025, b0, b0 + .025, b1 - .025, b1, b1 + .025),
          h=lambda a, b: -.0165 * pan(a, b), art=art_door)
    D = Sculpt(Gv, lambda t, u: .040)
    for z in (.232, .384):
        for u, s in ((43, 1), (-43, -1)):
            p, x, y, n = on(D, z, u)
            if s > 0:                                                    # dog latches on the outside edge
                box(M, (p + n * .003, x, y, n), (.030, .017, .010), DARK, SHN, .0024, 1, mirror=True)
                box(M, (p + n * .009 - x * .012, x, unit(y + x * .25), n), (.013, .036, .009), STEEL, SHN, .0024, 1, mirror=True)
            else:                                                        # hinge barrels on the inside edge
                lathe(M, [(.0085, -.026), (.0085, -.009), (.0074, -.008), (.0074, .008), (.0085, .009), (.0085, .026)], p + n * .001 - x * .006, y, DARK, SHN, 10, True)
    p, x, y, n = on(Gv, .418, 0, .0235)
    lathe(M, [(.0120, -.002), (.0120, .005), (.0090, .0072)], p, n, DARK, SHN, 14, True)
    lathe(M, [(.0086, .004), (.0060, .0090), (.0015, .0100)], p, n, "light", SHN, 12, True, wear=False)
    # calf
    plate(M, Gv, (.140, .452), (94, 266), .001, .015, STEEL, SHN, bev=.0050, step=.042, lip=.012, mirror=True, T0=[(0, .150), (.35, .140), (.5, .128), (.65, .140), (1, .150)], T1=[(0, .426), (.35, .440), (.45, .456), (.55, .456), (.65, .440), (1, .426)],
          art=art_ship(.0125, .0056, .024, .0044, slots=[(-.52, .32, .036, .040, 5, 0), (.52, .32, .036, .040, 5, 0)], cuts=[[(-.20, 1), (-.20, -1)], [(.20, 1), (.20, -1)]], welds=[[(-.20, -.10), (.20, -.02)]]))
    for s, u in ((1, 163), (-1, 197)):                                   # hydraulic rams behind the knee
        a, b = L.P(.640, u) + L.N(.640, u) * .022, Gv.P(.415, u) + Gv.N(.415, u) * .020
        d = b - a
        tube(M, [a - d * .10, a + d * .5], .0075, "brass", TH, 9, 3, mirror=True)
        tube(M, [a + d * .40, b], .0120, DARK, SHN, 10, 4, mirror=True)
        lathe(M, [(.014, -.004), (.014, .008), (.010, .011)], b, Gv.N(.400, u), STEEL, SHN, 10, True)


def boots(M, S, mats):
    L, Ft, ank = S["leg"], S["foot"], S["ank"]
    SHN, FT, TO = "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
    boot_shell(M, S, mats, DXF, .0140, FOOT_L)
    # ankle collar and side drums
    plate(M, ank, (.092, .168), (-62, 62), .0060, .013, STEEL, SHN, bev=.0042, step=.030, lip=.010, mirror=True, T0=[(0, .110), (.3, .096), (.5, .088), (.7, .096), (1, .110)], h=lambda a, b: .005 * bump(b, .5, .2), art=art_ship(.0085, .0044, 0, .0036, slots=[(0, 0, .030, .024, 3, 0)]))
    plate(M, ank, (.082, .168), (74, 286), .0050, .011, DARK, FT, bev=.0038, step=.034, lip=.010, mirror=True, art=art_jog(.0085, .0040, .0034, cuts=[[(-.2, 1), (-.2, -1)], [(.2, 1), (.2, -1)]]))
    for u in (90, 270):
        p, x, y, n = on(ank, .104, u, .013)
        lathe(M, [(.0270, 0), (.0270, .008), (.0215, .012), (.013, .012), (.011, .017), (.004, .018)], p, n, STEEL, FT, 16, True)
    # toe: painted cap under a bolted tug-boat fender
    plate(M, Ft, (.092, .190), (-114, 114), .001, .013, HULL, TO, bev=.0048, step=.026, lip=.010, mirror=True, sided=True, T0=[(0, .082), (.26, .096), (.38, .108), (.62, .108), (.74, .096), (1, .082)], T1=.190,
          art=lambda d: art_ship(.0090, .0046, 0, .0040, cuts=[[(-.30, -1), (-.30, 1)], [(.30, -1), (.30, 1)]], extra=lambda d: d.text("07" if d.side > 0 else "02", 0, .10 * d.t, .020, 180))(d))
    plate(M, Ft, (.140, .2005), (-116, 116), .0125, .0105, DARK, TO, bev=.0044, step=.022, lip=.008, mirror=True, T0=soft((0, .112), (.22, .140), (.38, .163), (.5, .168), (.62, .163), (.78, .140), (1, .112)), T1=.2005,
          art=art_ship(.0075, .0040, .020, 0))
    # rubber nose block closes the front of the fender
    lathe(M, [(.030, -.030), (.0325, -.004), (.0300, .010), (.0235, .019), (.012, .0245), (.002, .026)], vec(.132 + DXF, -.198 * FOOT_L, .0465), (0, -1, -.06), "rubber", TO, 24, True, scale=(.86, 1.75), ref=(0, 0, 1))
    # instep: three overlapping lames, held down by a strap
    for k in range(3):
        a = -.004 + k * .036
        w = 70 + 6 * k
        plate(M, Ft, (a, a + .052), (-w, w), .0085 - .0018 * k, .0115, (STEEL, HULL, STEEL)[k], FT, bev=.0040, step=.028, lip=.008, mirror=True, T0=[(0, a - .010), (.30, a), (.70, a), (1, a - .010)], T1=[(0, a + .036), (.30, a + .046), (.42, a + .056), (.58, a + .056), (.70, a + .046), (1, a + .036)],
              h=lambda a, b: .0035 * bump(b, .5, .3), art=art_ship(.0075, .0040, 0, .0034))
    surf_strap(M, Ft, [(.026 + .006 * math.cos(rad(1.6 * u)), u) for u in range(-104, 105, 16)], .0215, .026, .0046, "leather", FT, n=17, mirror=True)
    buckle(M, on(Ft, .029, 62, .0265), .036, .034, FT, True)
    for s in (-1, 1):                                                   # side rails tie the lames to the sole
        plate(M, Ft, (-.012, .100), (84, 118) if s > 0 else (-118, -84), .0055, .0105, DARK, FT, bev=.0036, step=.030, lip=.008, mirror=True, T1=[(0, .088), (1, .104)] if s > 0 else [(0, .104), (1, .088)], art=art_ship(.0065, .0036, .019, 0))
    plate(M, Ft, (-.088, -.004), (-116, 116), .002, .014, STEEL, FT, bev=.0046, step=.030, lip=.010, mirror=True, U0=[(0, -100), (.4, -116), (1, -132)], U1=[(0, 100), (.4, 116), (1, 132)], T0=-.080,
          art=art_ship(.0095, .0048, .022, 0, slots=[(0, -.1, .036, .024, 4, 0)], extra=lambda d: d.stripes(np.maximum(d.box(0, .30 * d.t, .46 * d.w, .013), .0110 - d.rim), .0130, "accent")))
    sole(M, FT, TO, 1.60, DXF, .024, FOOT_L, [(-.104, .018), (-.092, .036), (-.074, .0435), (-.035, .0465), (.020, .044), (.080, .0505), (.130, .0560), (.172, .0520),
                                             (.196, .0425), (.210, .0310), (.2175, .0180), (.2200, .0040)])


# ----------------------------------------------------------------- tabard ---
TAB_W, TAB_H = .30, .56


def tabard_holes(x, h, a):
    """> 0 where the cloth is gone. x: metres across, h: metres up from the hem."""
    r = np.random.default_rng(23)
    n = lambda f, p: np.sin(x * f + p)
    out = .008 + .012 * np.abs(n(47, .3)) + .022 * np.abs(n(17, 1.9)) ** 2 + .005 * np.abs(n(190, .4)) + .003 * np.abs(n(430, 2)) - h
    for _ in range(7):
        c, d, w = r.uniform(.06, .94), r.uniform(.05, .17), r.uniform(.005, .012)
        cx = (c - .5) * TAB_W + .008 * np.sin(h * 36 + c * 20)
        out = np.maximum(out, np.where(h < d, w * (1 - np.minimum(h / d, 1)) ** .8 - np.abs(x - cx) + .0010 * np.sin(h * 900), -1))
    for _ in range(3):
        cx, cy, q = r.uniform(-.38, .38) * TAB_W, r.uniform(.09, .26), r.uniform(.004, .009)
        out = np.maximum(out, q * (1 + .22 * np.sin(np.arctan2(h - cy, x - cx) * 2 + cx * 90)) - np.hypot((x - cx) * 1.8, h - cy))
    e = np.abs(x) - TAB_W / 2 + .003 + .003 * np.abs(np.sin(h * 37)) * (h < .30)
    return np.maximum(out, e)


def tabard_art(d, hem, a):
    """Sailcloth: rolled edges, painted chevrons and mark, long seams, patches."""
    d.hem = hem
    for s in (-1, 1):
        for w in (.010, .016):
            d.stitch(np.abs(d.x - s * (TAB_W / 2 - w)), d.y, pitch=.0070, r=.0008)
        d.paint("accent", np.abs(d.x - s * (TAB_W / 2 - .030)) - .0052, .95, .0012)
        d.stitch(np.abs(d.x - s * .072), d.y, pitch=.0070, r=.0007, pucker=.0010)
    for w in (.030, .037):
        d.stitch(np.abs(hem - w), d.x, pitch=.0070, r=.0008)
    y = hem - .245
    for k in range(3):
        c = np.abs(y - .066 * k + np.abs(d.x) * .62) - .0125
        d.paint("accent", np.maximum(c, np.abs(d.x) - .092), .95, .0012)
    yy = d.y.copy()
    d.y = hem
    emblem(d, 0, .455, .040)
    # a darned patch
    b = d.box(.052, .165, .054, .062, 9, .004)
    d.raise_(b, .0010, .0016)
    d.stitch(np.abs(b + .0035), np.arctan2(d.y - .165, d.x - .052) * .034, pitch=.0065, r=.0008)
    d.y = yy
    fray(d, tabard_holes(d.x, hem, a))


def tabard(body_parts, mats):
    """Front and back panels hung from the belt by Blender's cloth solver."""
    proxy = cloth_proxy(body_parts, .018, .006)
    nu, nv = 41, 73
    low, hi, K = Mesh(), Mesh(), Mesh()
    for side, y0, top, tag in ((-1, -.156, .976, "F"), (1, .172, .976, "B")):
        G = np.zeros((nv, nu, 3))
        for j in range(nv):
            v = j / (nv - 1)
            for i in range(nu):
                x = (i / (nu - 1) - .5) * TAB_W
                bow = .026 * (1 - (2 * x / TAB_W) ** 2)
                wave = (.014 * math.sin(x * 58 + side) + .008 * math.sin(x * 117 + 2 * side)) * min(1, v * 2.5)
                G[j, i] = vec(-x * side * -1, y0 + side * (bow + wave + .012 + .085 * math.sin(min(v * 2.6, 1) * math.pi / 2)), top - TAB_H * v)
        P = hang_cloth(G, 45, .7, .55)
        def weights(p, v, x):
            """Clamped to the belt, then each half is carried by the leg behind it, so a
            raised thigh lifts the cloth instead of punching through."""
            leg = float(smooth(.0, .12, v)) * (1.0 if side < 0 else .82)
            l, r_ = float(smooth(-.040, .026, p[0])), float(smooth(.040, -.026, p[0]))
            leg *= max(l, r_)
            l, r_ = l / (l + r_), r_ / (l + r_)
            knee = .85 * float(smooth(.545, .440, p[2]))
            w = {"DEF-spine": 1 - leg}
            for sd, k in ((".L", l), (".R", r_)):
                w["DEF-thigh" + sd] = leg * k * (1 - knee)
                w["DEF-shin" + sd] = leg * k * knee
            return {b: x_ for b, x_ in w.items() if x_ > .004}

        cloth_sheet((low, hi), P, [TAB_H] * nu, TAB_W, TAB_H, tabard_art, tabard_holes, weights)
        # clamp bar and studs that hold the cloth to the belt
        w = [P[0, i] + vec(0, side * .004, 0) for i in range(0, nu, 5)]
        strap(K, w, [vec(.002 * i, side, .05) for i in range(len(w))], .026, .0075, STEEL, "DEF-spine", 17, art=art_jog(0, .0034, 0, rivet=.030))
        for x in (-.092, .092):                                         # leather loops carry the bar from the belt
            y = y0 + side * (.026 * (1 - (2 * x / TAB_W) ** 2) + .012)
            b = side * (.150 if side < 0 else .164)
            q = [vec(x, b - side * .010, 1.040), vec(x, b + side * .008, 1.031), vec(x, (b + y) / 2 + side * .010, 1.006), vec(x, y + side * .016, .984), vec(x, y + side * .0145, .955)]
            strap(K, q, [vec(0, side * .2, 1), vec(0, side * .8, .8), vec(0, side, .7), vec(0, side, .15), vec(0, side, -.1)], .030, .0045, "leather", "DEF-spine", 13)
            lathe(K, [(.0062, .003), (.0062, .0068), (.0040, .0086)], vec(x, y + side * .015, .969), (0, side, 0), "brass", "DEF-spine", 9, wear=False)
    discard(proxy)
    log("tabard draped")
    return next(iter(low.build("Tabard", mats).values())), next(iter(hi.build("Tabard_detail", mats).values())), K


# ------------------------------------------------------------------ build ---
AMBER = (.27, .088, .005)
BULWARK_COLOURS = dict(
    paint=((.560, .215, .018), (.360, .128, .014)), third=((.200, .056, .012), (.105, .031, .009)), second=((.050, .054, .060), (.030, .033, .038)), mark=(.026, .026, .028), mark2=(.60, .29, .045),
    accent=((.020, .020, .022), (.046, .044, .042)), steel=((.074, .077, .084), (.134, .136, .144)), dark=((.022, .023, .027), (.046, .048, .055)),
    primer=(.150, .042, .022), chip=((.055, .056, .060), (.25, .25, .255)), wear=.044, burnt=True, streak=(.62, (.075, .045, .026)), grime=1.10, dust=.34, aged=(.640, .310, .055),
    glow=AMBER, visor=((.030, .0055, .0001), (.52, .185, .012), (.24, .080, .004)),
    cloth=((.026, .024, .023), (.062, .056, .050), (.112, .102, .090), (.009, .0085, .008), (.020, .017, .015)), cloth_mark=(.56, .29, .055),
    trim=((.36, .165, .022), (.56, .28, .045)), trim_metal=0.0, hem=(.86, .42))


def build_strider_bulwark():
    new_scene("Strider Bulwark")
    CANVASES.reset()
    mats = soldier_materials(**BULWARK_COLOURS)
    S = surfaces()
    suit, suit_hi = undersuit(S, mats, .0190)
    metric_uvs(suit, .80)                                               # mostly under armour: leave the pixels for what shows
    U, A, D = Mesh(), Mesh(), Mesh()
    U.fine, A.fine, D.fine = .83, .85, .89
    helmet(U, S)
    torso_armour(U, S)
    arms(A, S)
    heavy_hands(A, mats)
    pelvis_kit(D, S)
    legs(D, S)
    boots(D, S, mats)
    up, ar, lo = U.build("Torso", mats), A.build("Arms", mats), D.build("Lower", mats)
    log("armour modelled:", sum(len(o.data.polygons) for q in (up, ar, lo) for o in q.values()), "faces")
    tb, tb_hi, K = tabard([suit, *up.values(), *ar.values(), *lo.values()], mats)
    ex = K.build("Clamps", mats)
    # four 2K sets, each covering about the same area, so sharpness is even all over
    sets = {"bulwark_torso": [(up["hard"], None)], "bulwark_arms": [(ar["hard"], None)], "bulwark_lower": [(lo["hard"], None), (ex["hard"], None)],
            "bulwark_cloth": [(suit, suit_hi), (tb, tb_hi), (up["soft"], None), (ar["soft"], None), (lo["soft"], None), (ex["soft"], None)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    CANVASES.finish(every, mats.values())
    leg = lambda *p: tuple((x + stance(z), y, z) for x, y, z in p)
    fit = dict(shoulder_L=((.024, -.010, 1.462), (.216, .010, 1.476)), thigh_L=leg((.098, .000, .94), (.115, -.006, .505)), shin_L=leg((.115, -.006, .505), (.126, .014, .105)),
               foot_L=leg((.126, .014, .105), (.131, -.117, .034)), toe_L=leg((.131, -.117, .034), (.131, -.234, .034)))
    fit["heel.02_L"] = leg((.066, .100, 0), (.190, .100, 0))
    joints = soldier_joints(**fit)
    joints, extra = scale_up(every, joints, [], SIZE)
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Bulwark", joints, extra)
    skin_suit(suit, rig)
    return dict(rig=rig, sets=sets, mats=mats, cull=("Tabard",), parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


if __name__ == "__main__":
    finish(build_strider_bulwark(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
