# ============================================================================
#  STANDARD STRIDER  (id: strider)   1.85 m, A-pose
# ============================================================================
ID = "strider"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

A45 = math.sqrt(0.5)
SH = vec(0.188, 0.008, 1.492)       # shoulder joint
EL = vec(0.392, 0.026, 1.286)       # elbow
WR = vec(0.566, -0.012, 1.104)      # wrist
HAND = unit(vec(0.66, -0.10, -0.74))
L_UP = float(np.linalg.norm(EL - SH))
L_FO = float(np.linalg.norm(WR - EL))
L_ARM = L_UP + L_FO


def arm_c(t):
    if t <= L_UP:
        return tuple(SH + (EL - SH) * (t / L_UP))
    return tuple(EL + (WR - EL) * ((t - L_UP) / L_FO))


def surfaces():
    s = {}
    s["torso"] = Limb([
        (0.885, (0, 0.010, 0.885), .095, .070, .085, 2.2),
        (0.93, (0, 0.010, 0.93), .150, .092, .115, 2.4),
        (0.98, (0, 0.008, 0.98), .163, .100, .118, 2.4),
        (1.04, (0, 0.004, 1.04), .150, .098, .102, 2.3),
        (1.11, (0, 0.000, 1.11), .132, .094, .090, 2.2),
        (1.19, (0, 0.000, 1.19), .137, .100, .094, 2.3),
        (1.29, (0, 0.002, 1.29), .160, .116, .112, 2.4),
        (1.39, (0, 0.006, 1.39), .178, .122, .122, 2.5),
        (1.46, (0, 0.010, 1.46), .172, .106, .116, 2.4),
        (1.51, (0, 0.014, 1.51), .125, .080, .092, 2.2),
        (1.55, (0, 0.010, 1.55), .068, .062, .068, 2.0),
        (1.60, (0, 0.002, 1.60), .058, .058, .060, 2.0),
        (1.66, (0, -0.004, 1.66), .056, .056, .058, 2.0)])
    s["cuirass"] = Limb([
        (1.13, (0, 0.000, 1.13), .136, .104, .098, 2.4),
        (1.20, (0, 0.000, 1.20), .150, .118, .106, 2.5),
        (1.28, (0, 0.002, 1.28), .176, .138, .122, 2.5),
        (1.36, (0, 0.004, 1.36), .196, .150, .134, 2.5),
        (1.43, (0, 0.007, 1.43), .200, .146, .136, 2.5),
        (1.48, (0, 0.010, 1.48), .182, .126, .126, 2.4),
        (1.52, (0, 0.012, 1.52), .140, .100, .106, 2.2),
        (1.55, (0, 0.012, 1.55), .100, .084, .090, 2.0)])
    s["chest"] = Sculpt(s["cuirass"], lambda t, u: .016 * bump(t, 1.402, .060) * bump(abs((u + 180) % 360 - 180), 44, 30))
    s["collar"] = Limb([
        (1.505, (0, 0.010, 1.505), .128, .112, .112, 2.1),
        (1.535, (0, 0.008, 1.535), .104, .098, .100, 2.0),
        (1.575, (0, 0.004, 1.575), .090, .092, .094, 2.0),
        (1.61, (0, 0.002, 1.61), .087, .092, .094, 2.0)])
    s["leg"] = Limb([
        (0.96, (.088, 0.006, 0.96), .092, .092, .108, 2.0),
        (0.86, (.100, -0.004, 0.86), .088, .090, .094, 2.1),
        (0.76, (.106, -0.006, 0.76), .080, .086, .082, 2.1),
        (0.64, (.111, -0.004, 0.64), .066, .071, .068, 2.0),
        (0.56, (.114, -0.002, 0.56), .057, .060, .058, 2.0),
        (0.50, (.115, 0.000, 0.50), .054, .060, .054, 2.1),
        (0.43, (.117, 0.006, 0.43), .056, .053, .062, 2.0),
        (0.35, (.120, 0.012, 0.35), .058, .050, .070, 2.0),
        (0.25, (.123, 0.014, 0.25), .047, .044, .054, 2.0),
        (0.15, (.125, 0.012, 0.15), .038, .040, .043, 2.0),
        (0.08, (.126, 0.012, 0.08), .038, .042, .045, 2.0)][::-1])
    up = [(-.055, .060, .066, .066), (0.0, .066, .068, .068), (.06, .061, .062, .062), (.13, .052, .052, .055),
          (.21, .045, .045, .048), (L_UP - .01, .042, .042, .043)]
    fo = [(L_UP + .045, .047, .047, .046), (L_UP + .10, .045, .045, .043), (L_UP + .17, .036, .038, .036),
          (L_UP + .225, .029, .034, .032), (L_ARM + .01, .028, .035, .033)]
    s["arm"] = Limb([(t, arm_c(t), a, b, c, 2.0) for t, a, b, c in up + fo])
    s["foot"] = Limb([
        (-.088, (.127, .086, .050), .020, .030, .022, 2.2),
        (-.070, (.127, .070, .052), .038, .046, .030, 2.4),
        (-.030, (.127, .030, .056), .044, .060, .034, 2.6),
        (.030, (.128, -.030, .052), .046, .052, .030, 2.7),
        (.090, (.131, -.090, .044), .052, .036, .024, 2.7),
        (.140, (.133, -.140, .040), .052, .029, .020, 2.6),
        (.175, (.132, -.175, .038), .042, .024, .018, 2.4),
        (.196, (.131, -.196, .036), .022, .014, .012, 2.2)], front=(0, 0, 1))
    s["head"] = Limb([
        (1.585, (0, -.012, 1.585), .056, .066, .066, 2.1),
        (1.605, (0, -.012, 1.605), .070, .088, .082, 2.2),
        (1.640, (0, -.010, 1.640), .083, .106, .096, 2.3),
        (1.690, (0, -.006, 1.690), .094, .112, .106, 2.3),
        (1.735, (0, -.004, 1.735), .098, .112, .112, 2.2),
        (1.775, (0, -.002, 1.775), .093, .102, .110, 2.1),
        (1.805, (0, .002, 1.805), .080, .084, .097, 2.0),
        (1.826, (0, .006, 1.826), .058, .060, .074, 2.0),
        (1.838, (0, .009, 1.838), .032, .034, .044, 2.0),
        (1.843, (0, .010, 1.843), .006, .006, .008, 2.0)])
    s["dome"] = Ray(s["head"], (0, -.004, 1.725))
    return s


# ------------------------------------------------------------ body + gloves ---
def undersuit(S, mats):
    """Flexible suit: overlapping lofts fused by a voxel remesh into even quads."""
    M = Mesh()
    grid_tube(M, loft(S["torso"], .885, 1.66, 40, 40), "suit", "x")
    grid_tube(M, loft(S["leg"], .955, .085, 48, 28), "suit", "x", mirror=True)
    grid_tube(M, loft(S["arm"], -.05, L_ARM + .008, 40, 24), "suit", "x", mirror=True)
    lat = Limb([(0, (.095, .006, 1.44), .05, .075, .085, 2.0), (.07, (.150, .008, 1.455), .066, .078, .082, 2.0),
                (.14, tuple(SH + (EL - SH) * .1), .060, .062, .064, 2.0)])
    grid_tube(M, loft(lat, 0, .14, 10, 24), "suit", "x", mirror=True)
    glute = Limb([(0, (.07, .035, 1.00), .06, .06, .06, 2.0), (.06, (.085, .040, .94), .078, .07, .075, 2.0), (.13, (.092, .02, .87), .07, .07, .07, 2.0)])
    grid_tube(M, loft(glute, 0, .13, 10, 20), "suit", "x", mirror=True)
    ob = M.build("Undersuit", mats)
    ob.vertex_groups.clear()
    select(ob)
    for kind, kw in (("REMESH", dict(mode="VOXEL", voxel_size=.0162)), ("SMOOTH", dict(factor=.5, iterations=7))):
        m = ob.modifiers.new(kind, kind)
        for k, v in kw.items():
            setattr(m, k, v)
        bpy.ops.object.modifier_apply(modifier=m.name)
    me = ob.data
    for p in me.polygons:
        p.use_smooth = True
    for nm, v in (("wear", 0.0), ("rim", 1.0)):
        if nm in me.attributes:
            me.attributes.remove(me.attributes[nm])
        me.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", [v] * len(me.vertices))
    me.materials.clear()
    me.materials.append(mats["suit"])
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=rad(75), island_margin=0.002)
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


Y_ = vec(0, 1, 0)
PALM_N = unit(np.cross(HAND, Y_))
if PALM_N[0] > 0:
    PALM_N = -PALM_N                 # points inwards, toward the thigh


def fingers():
    """(name, joints[4]) for each finger of the left hand, lightly curled."""
    out = []
    for nm, y, l, back, spread in (("f_index", -.034, .078, .092, -.10), ("f_middle", -.011, .086, .097, -.02),
                                   ("f_ring", .012, .080, .093, .05), ("f_pinky", .034, .064, .083, .13)):
        p = WR + HAND * back + Y_ * y - PALM_N * .002
        d = unit(HAND + Y_ * spread)
        J, ang = [p], 0.0
        for k, f in enumerate((.44, .31, .25)):
            ang += (13, 17, 14)[k]
            dd = unit(d * math.cos(rad(ang)) + PALM_N * math.sin(rad(ang)))
            p = p + dd * l * f
            J.append(p)
        out.append((nm, J))
    p = WR + HAND * .022 - Y_ * .030 + PALM_N * .010
    d = unit(HAND * .62 - Y_ * .66 + PALM_N * .42)
    J = [p]
    for k, f in enumerate((.040, .034, .028)):
        d = unit(d + HAND * .16 * k + PALM_N * .05 * k)
        p = p + d * f
        J.append(p)
    out.append(("thumb", J))
    return out


def hands(M):
    palm = Limb([(-.03, tuple(WR - HAND * .03), .027, .033, .031, 2.0), (0, tuple(WR), .027, .034, .032, 2.1),
                 (.03, tuple(WR + HAND * .03), .024, .044, .038, 2.4), (.06, tuple(WR + HAND * .06), .021, .049, .044, 2.6),
                 (.092, tuple(WR + HAND * .092), .017, .047, .045, 2.6), (.106, tuple(WR + HAND * .104), .010, .040, .036, 2.4)])
    grid_tube(M, loft(palm, -.03, .106, 14, 24), "glove", "DEF-hand.L", mirror=True)
    # armoured back of hand + knuckles
    plate(M, palm, (.012, .088), (38, 142), .002, .006, "gun", "DEF-hand.L", bev=.002, step=.014, lip=.006, mirror=True,
          U0=[(0, 58), (.45, 38), (1, 34)], U1=[(0, 122), (.45, 142), (1, 146)], h=lambda a, b: .004 * bump(b, .5, .22) * a)
    plate(M, palm, (.026, .066), (64, 116), .008, .004, "enamel", "DEF-hand.L", bev=.0015, step=.012, lip=.005, mirror=True,
          U0=[(0, 80), (.5, 64), (1, 64)], U1=[(0, 100), (.5, 116), (1, 116)])
    for nm, J in fingers():
        r = .0112 if nm == "thumb" else (.0088 if nm == "f_pinky" else .0098)
        seg = 10
        rings, ws = [], []
        for k in range(3):
            a, b = J[k], J[k + 1]
            nxt = J[k + 2] if k < 2 else None
            B = "DEF-%s.0%d.L" % (nm, k + 1)
            for f in ((.0, .22, .5, .80) if k else (-.25, .12, .35, .6, .85)):
                p = a + (b - a) * f
                sw = 1.0 + (.07 if f in (.0,) else -.05 if f == .5 else 0)
                rings.append((p, unit(b - a), r * sw * (1 - .06 * k)))
                if f == .0:
                    ws.append({B: .5, "DEF-%s.0%d.L" % (nm, k): .5})
                else:
                    ws.append({B: 1.0})
        e, d = J[3], unit(J[3] - J[2])
        for g, q in ((-.004, .84), (.001, .70), (.0045, .42)):
            rings.append((e + d * g, d, r * q))
            ws.append({"DEF-%s.03.L" % nm: 1.0})
        ref, R = Y_, []
        for p, T, k in rings:
            ref = unit(ref - T * np.dot(ref, T))
            q = np.cross(T, ref)
            R.append([p + (ref * math.cos(2 * math.pi * j / seg) + q * math.sin(2 * math.pi * j / seg)) * k for j in range(seg)])
        grid_tube(M, R, "glove", "x", (False, True), mirror=True, weights=ws)
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            L = np.linalg.norm(b - a)
            up = unit(-PALM_N - d * np.dot(-PALM_N, d)) if nm != "thumb" else unit(vec(.35, -.55, .5) - d * np.dot(vec(.35, -.55, .5), d))
            fr = tuple(a + d * L * .16)
            to = tuple(a + d * L * .84)
            fl = Limb([(0, fr, r, r, r, 2), (1, to, r * .97, r * .97, r * .97, 2)], front=tuple(up))
            plate(M, fl, (0, 1), (-72, 72), .0006, .0028, "gun" if k else "enamel", "DEF-%s.0%d.L" % (nm, k + 1), bev=.0011, step=.016, lip=.002, mirror=True,
                  U0=[(0, -50), (.3, -72), (1, -60)], U1=[(0, 50), (.3, 72), (1, 60)])


# ------------------------------------------------------------------- armour ---
def helmet(M, S):
    H, D, B = S["head"], S["dome"], "DEF-spine.006"
    grid_tube(M, loft(H, 1.585, 1.8425, 26, 40, -.005), "dark", B)
    dip = lambda b: -.013 * math.exp(-((b - .5) / .16) ** 2)          # the visor drops to a shallow V
    # glowing slit, sunk between brow and face plate
    plate(M, H, (1.712, 1.732), (-74, 74), -.001, .003, "visor", B, bev=.001, step=.010, lip=.002,
          T0=lambda b: 1.7180 + dip(b) + .006 * abs(2 * b - 1) ** 3, T1=lambda b: 1.7275 + dip(b) + .001 * abs(2 * b - 1) ** 3)
    for a, b_, w in ((1.7302, 1.7405, 80), (1.7035, 1.7150, 78)):
        plate(M, H, (a, b_), (-w, w), .001, .005, "dark", B, bev=.0012, step=.012, lip=.002,
              T0=lambda b, a=a: a + dip(b) + (.010 * abs(2 * b - 1) ** 3 if a < 1.72 else 0), T1=lambda b, q=b_: q + dip(b) + (.010 * abs(2 * b - 1) ** 3 if q < 1.72 else 0))
    # brow: overhanging visor hood
    plate(M, H, (1.739, 1.776), (-84, 84), .005, .011, "gun", B, bev=.0028, step=.014, lip=.006,
          T0=lambda b: 1.7405 + dip(b), T1=lambda b: 1.772 - .010 * abs(2 * b - 1) ** 2 + .012 * bump(b, .5, .10),
          h=lambda a, b: .008 * (1 - a) * bump(b, .5, .30))
    # skull plates and centre crest running front to back
    crest = lambda a, b: .010 * math.sin(math.pi * min(1, a * 1.15) ** .8) * (1 - abs(2 * b - 1)) ** .8
    plate(M, D, (36, 172), (-13, 13), .007, .007, "enamel", B, bev=.0025, step=.014, lip=.006, h=crest,
          U0=[(0, -6), (.12, -13), (.75, -15), (1, -9)], U1=[(0, 6), (.12, 13), (.75, 15), (1, 9)])
    plate(M, D, (33, 150), (16, 56), .005, .006, "enamel", B, bev=.0025, step=.015, lip=.006, mirror=True,
          U0=[(0, 9), (.12, 15), (1, 18)], U1=[(0, 40), (.16, 56), (.8, 54), (1, 40)])
    # face plate: central keel, cheeks, breathing slots
    plate(M, H, (1.603, 1.706), (-27, 27), .004, .009, "enamel", B, bev=.0025, step=.012, lip=.006,
          T1=lambda b: 1.7035 + dip(b), U0=[(0, -15), (.35, -21), (1, -30)], U1=[(0, 15), (.35, 21), (1, 30)],
          h=lambda a, b: .015 * (1 - abs(2 * b - 1)) ** 1.1 * (1 - .45 * a))
    plate(M, H, (1.608, 1.704), (31, 84), .003, .008, "gun", B, bev=.0025, step=.013, lip=.006, mirror=True,
          T0=[(0, 1.606), (.5, 1.616), (1, 1.650)], T1=lambda b: 1.7035 + dip(.5 + (31 + 53 * b) / 160) + .008 * b * b, U0=[(0, 20), (.35, 25), (1, 34)])
    for k in range(4):
        z = 1.632 + k * .0125
        plate(M, H, (z, z + .0055), (38 + k * 1.5, 60 + k * 1.5), .010, .0035, "dark", B, bev=.0009, step=.014, lip=.001, mirror=True)
    # ear modules
    p, x, y, n = on(H, 1.712, 97, .002)
    lathe(M, [(.034, 0), (.034, .010), (.029, .013), (.029, .017), (.021, .017), (.021, .013), (.013, .013), (.011, .019), (.004, .020)], p, n, "gun", B, 24, True)
    lathe(M, [(.0232, .0155), (.0232, .0178), (.0218, .0178), (.0218, .0155)], p, n, "light", B, 24, True, wear=False, caps=(False, False))
    # rear skull and overlapping neck guard
    plate(M, H, (1.672, 1.752), (112, 248), .004, .007, "gun", B, bev=.0025, step=.016, lip=.006, U0=[(0, 118), (.5, 112), (1, 120)], U1=[(0, 242), (.5, 248), (1, 240)])
    for k in range(3):
        z = 1.606 + k * .022
        plate(M, H, (z, z + .028), (106 + 3 * k, 254 - 3 * k), .010 - .002 * k, .005, "dark" if k % 2 else "enamel", B, bev=.002, step=.016, lip=.005)
    # antenna on the left ear
    q = p + n * .013 + y * .010
    box(M, (q, x, y, n), (.017, .042, .014), "dark", B, .0025)
    tip = q + vec(.012, .050, .150)
    tube(M, [q + y * .016, q + vec(.003, .010, .055), tip], [(0, .0032), (.35, .0024), (1, .0013)], "gun", B, 8, 12)
    lathe(M, [(.0055, 0), (.0055, .016), (.004, .019)], q + y * .017, y, "gun", B, 10)
    lathe(M, [(.0028, -.002), (.0034, .004), (.0015, .008)], tip, tip - q, "light", B, 8, wear=False)
    # breathing hoses from cheeks into the collar
    a = H.P(1.628, 47) + H.N(1.628, 47) * .006
    tube(M, [a, a + vec(.020, -.020, -.022), a + vec(.036, -.004, -.058), vec(.098, -.052, 1.528)], .0085, "hose", "x", 10, ribs=16, mirror=True,
         weights=lambda f: {"DEF-spine.006": 1 - f, "DEF-spine.003": f})


def torso_armour(M, S):
    T, C, K, PC = S["torso"], S["cuirass"], S["collar"], S["chest"]
    CH, AB, LO, PE = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-spine"
    # collar
    for m, k in ((0, 0), (180, 1)):
        plate(M, K, (1.512, 1.598), (m - 86, m + 86), .000, .008, "gun", CH, bev=.003, step=.016, lip=.010, back=True,
              T1=(lambda b: 1.574 + .012 * abs(2 * b - 1)) if not k else (lambda b: 1.590 + .012 * bump(b, .5, .35)))
    # pectorals
    plate(M, PC, (1.318, 1.500), (8, 76), .005, .011, "enamel", CH, bev=.004, step=.018, lip=.012, mirror=True,
          T0=[(0, 1.312), (.35, 1.322), (1, 1.352)], T1=[(0, 1.492), (.55, 1.502), (1, 1.468)], U1=[(0, 70), (.25, 82), (.55, 76), (.8, 60), (1, 46)])
    plate(M, PC, (1.468, 1.528), (13, 58), .0165, .007, "gun", CH, bev=.0028, step=.016, lip=.008, mirror=True,
          T0=[(0, 1.462), (.5, 1.474), (1, 1.486)], U1=[(0, 52), (1, 60)])
    # raised inset and slots on each pectoral
    plate(M, PC, (1.356, 1.436), (30, 68), .0162, .0045, "gun", CH, bev=.0018, step=.015, lip=.004, mirror=True,
          T0=[(0, 1.376), (.35, 1.354), (1, 1.368)], T1=[(0, 1.428), (.7, 1.438), (1, 1.416)])
    for k in range(3):
        plate(M, PC, (1.378 + k * .017, 1.385 + k * .017), (40, 58 - 3 * k), .0212, .0025, "dark", CH, bev=.0009, step=.02, lip=.001, mirror=True)
    for t, u in ((1.334, 15), (1.350, 66), (1.455, 17), (1.350, 22)):
        bolt(M, PC, t, u, .0162, .0040, "dark", CH, True)
    # sternum with reactor light
    plate(M, C, (1.292, 1.512), (-9, 9), .014, .012, "gun", CH, bev=.003, step=.014, lip=.008,
          U0=[(0, -4), (.18, -8), (.55, -7), (.8, -13), (1, -10)], U1=[(0, 4), (.18, 8), (.55, 7), (.8, 13), (1, 10)], h=lambda a, b: .005 * (1 - abs(2 * b - 1)))
    p, x, y, n = on(C, 1.462, 0, .027)
    lathe(M, [(.0215, 0), (.0215, .006), (.018, .009), (.0135, .009), (.0135, .0055)], p, n, "dark", CH, 6)
    lathe(M, [(.013, .003), (.013, .0068), (.006, .0085)], p, n, "light", CH, 6, wear=False)
    for k in range(3):
        fr = on(C, 1.405 - k * .020, 0, .031)
        box(M, fr, (.016, .005, .004), "dark", CH, .001)
    # ribs under the chest
    plate(M, C, (1.215, 1.330), (7, 84), .002, .008, "gun", AB, bev=.003, step=.018, lip=.010, mirror=True,
          T0=[(0, 1.236), (.4, 1.206), (1, 1.232)], U0=[(0, 14), (1, 6)], U1=[(0, 70), (1, 88)], h=lambda a, b: .004 * math.sin(a * math.pi * 3) ** 2 * smooth(.25, .5, b))
    # segmented belly lames, each tucked under the one above
    for k in range(4):
        z = 1.052 + k * .042
        w = 46 - 3 * k
        plate(M, T, (z, z + .053), (-w, w), .006 + .0022 * k, .006, "enamel" if k == 3 else "dark", LO if k < 2 else AB, bev=.0022, step=.017, lip=.006,
              T0=lambda b, z=z: z + .010 * abs(2 * b - 1) ** 1.5, T1=lambda b, z=z: z + .053 + .010 * abs(2 * b - 1) ** 1.5, h=lambda a, b: .006 * (1 - abs(2 * b - 1)) ** 1.5)
    for z in (1.115, 1.165):
        surf_strap(M, T, [(z, 48), (z + .004, 90), (z, 135)], .005, .020, .003, "leather", LO, mirror=True)
        fr = on(T, z + .004, 78, .009)
        box(M, fr, (.017, .026, .005), "brass", LO, .0015, mirror=True)
    # back: shoulder blades, spine, lower plate
    plate(M, C, (1.300, 1.505), (102, 171), .004, .010, "enamel", CH, bev=.0038, step=.020, lip=.012, mirror=True,
          U0=[(0, 112), (.4, 100), (.8, 118), (1, 132)], T0=[(0, 1.33), (1, 1.29)], h=lambda a, b: .008 * math.sin(math.pi * a) * math.sin(math.pi * b))
    plate(M, C, (1.165, 1.312), (112, 248), .001, .008, "gun", AB, bev=.003, step=.020, lip=.010, T0=lambda b: 1.150 + .03 * abs(2 * b - 1), U0=[(0, 124), (1, 106)], U1=[(0, 236), (1, 254)])
    for k in range(4):
        z = 1.040 + k * .032
        plate(M, T, (z, z + .040), (161, 199), .008, .008, "dark", LO, bev=.0025, step=.014, lip=.006, h=lambda a, b: .006 * (1 - abs(2 * b - 1)))
    backpack(M, S, CH)


def backpack(M, S, CH):
    C = S["cuirass"]
    o = vec(0, .172, 1.392)
    X, Y, Z = vec(1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)
    box(M, (o, X, Y, Z), (.150, .205, .062), "gun", CH, .009, 3, (.86, .90))
    box(M, (o + vec(0, .036, .010), X, Y, Z), (.098, .120, .022), "enamel", CH, .005, 2, (.88, .90))
    box(M, (o + vec(0, .048, .040), X, Y, Z), (.050, .020, .010), "dark", CH, .002)
    box(M, (o + vec(0, .053, .040), X, Y, Z), (.040, .006, .004), "light", CH, .001)
    for k in range(5):
        box(M, (o + vec(0, .048, -.004 - k * .012), X, Y, Z), (.064, .005, .008), "dark", CH, .001)
    for s in (1,):
        c = o + vec(.098, -.002, -.100)
        lathe(M, [(.014, -.012), (.023, 0), (.027, .012), (.027, .060), (.0245, .064), (.0245, .072), (.027, .076), (.027, .150), (.022, .164), (.012, .170), (.012, .184), (.007, .186)],
              c, (0, 0, 1), "enamel", CH, 18, True)
        tube(M, [c + vec(0, 0, .186), c + vec(-.002, .004, .206), c + vec(-.030, .012, .212), c + vec(-.052, .010, .196)], .006, "hose", CH, 8, 18, mirror=True)
        for z in (.035, .115):
            lathe(M, [(.0285, z), (.0285, z + .012)], c, (0, 0, 1), "dark", CH, 18, True)


def pelvis_kit(M, S):
    T, L, PE = S["torso"], S["leg"], "DEF-spine"
    belt = [(1.012, 360 * i / 24) for i in range(25)]
    k = 49
    pts = [T.P(1.012, 360 * i / (k - 1)) + T.N(1.012, 360 * i / (k - 1)) * .007 for i in range(k)]
    nr = [T.N(1.012, 360 * i / (k - 1)) for i in range(k)]
    rings = []
    for p, n in zip(pts, nr):
        n = unit(n * vec(1, 1, 0))
        rings.append([p + vec(0, 0, a) + n * c for a, c in ((-.021, -.004), (-.021, .003), (-.019, .005), (-.006, .0058), (.006, .0058), (.019, .005), (.021, .003), (.021, -.004))])
    grid_tube(M, rings, "leather", PE, (False, False))
    fr = on(T, 1.012, 0, .012)
    box(M, fr, (.064, .050, .010), "gun", PE, .003, 2)
    box(M, (fr[0] + fr[3] * .006, *fr[1:]), (.040, .028, .008), "brass", PE, .002, 2)
    box(M, (fr[0] + fr[3] * .010, *fr[1:]), (.026, .010, .005), "dark", PE, .001)
    # pouches around the belt, left and right sets differ
    for u, w, h_, d in ((36, .044, .062, .026), (68, .052, .074, .032), (104, .048, .066, .030), (-36, .044, .062, .026), (-72, .062, .082, .034), (-112, .040, .058, .028), (180, .110, .060, .036)):
        pouch(M, on(T, 1.000, u, .012 + d / 2), w, h_, d, PE)
    for u in (52, 87, -54, -93):
        fr = on(T, 1.012, u, .0125)
        box(M, fr, (.010, .046, .004), "brass", PE, .001)
    # groin guard
    plate(M, T, (.905, .990), (-24, 24), .012, .008, "gun", PE, bev=.0028, step=.014, lip=.008, U0=[(0, -20), (.4, -21), (1, -26)], U1=[(0, 20), (.4, 21), (1, 26)], h=lambda a, b: .008 * (1 - abs(2 * b - 1)))
    plate(M, T, (.915, .990), (146, 214), .010, .008, "gun", PE, bev=.0028, step=.016, lip=.008, U0=[(0, 160), (1, 146)], U1=[(0, 200), (1, 214)])
    # hip plates: two overlapping leaves hung off the belt
    hip = Limb([(.985, (.082, .004, .985), .100, .108, .118, 2.1), (.90, (.100, 0, .90), .102, .110, .112, 2.1), (.80, (.108, -.004, .80), .100, .104, .104, 2.1), (.74, (.110, -.004, .74), .098, .102, .1, 2.1)][::-1])
    plate(M, hip, (.775, .930), (54, 128), .004, .007, "gun", "DEF-thigh.L", bev=.0028, step=.018, lip=.010, mirror=True, back=True,
          T0=[(0, .800), (.5, .770), (1, .800)])
    plate(M, hip, (.858, .982), (48, 134), .013, .009, "enamel", "DEF-thigh.L", bev=.0035, step=.018, lip=.010, mirror=True, back=True,
          T0=[(0, .884), (.5, .850), (1, .884)], h=lambda a, b: .004 * math.sin(math.pi * b))


def pouch(M, fr, w, h_, d, bone):
    o, x, y, n = fr
    o = o - y * h_ * .12
    box(M, (o, x, y, n), (w, h_, d), "leather", bone, .005, 2, (.90, .92), puff=.0035, cuts=3)
    f = o + y * h_ * .27 + n * d * .52
    box(M, (f, x, y, n), (w * 1.03, h_ * .52, .005), "leather", bone, .002, 2, puff=.002, cuts=3)
    box(M, (o + y * h_ * .5 + n * .001, x, n, y), (w * 1.03, d * 1.02, .005), "leather", bone, .002, 2, cuts=1)
    s = f - y * h_ * .10 + n * .003
    box(M, (s, x, y, n), (w * .22, h_ * .42, .003), "leather", bone, .001)
    lathe(M, [(.0052, .001), (.0052, .0035), (.0035, .0048)], s - y * h_ * .10, n, "brass", bone, 10, wear=False)


def arms(M, S):
    A = S["arm"]
    # pauldron: three overlapping shells
    c = SH + vec(.012, -.004, .004)
    P1 = Ball(c, (.110, .100, .112), n=2.2)
    PB = "DEF-shoulder.L"
    UB = "DEF-upper_arm.L"
    plate(M, P1, (4, 122), (-56, 56), .002, .010, "enamel", UB, bev=.004, step=.018, lip=.012, mirror=True, back=True,
          U0=[(0, -46), (.18, -56), (.7, -50), (1, -30)], U1=[(0, 46), (.18, 56), (.7, 50), (1, 30)],
          h=lambda a, b: .006 * bump(b, .5, .10) + .003 * math.sin(math.pi * a))
    plate(M, P1, (-24, 14), (-52, 52), -.004, .008, "gun", UB, bev=.003, step=.018, lip=.010, mirror=True, back=True, U0=[(0, -42), (1, -54)], U1=[(0, 42), (1, 54)])
    plate(M, P1, (-46, -16), (-44, 44), -.010, .007, "dark", UB, bev=.003, step=.018, lip=.010, mirror=True, back=True, U0=[(0, -32), (1, -46)], U1=[(0, 32), (1, 46)])
    # raised rim and badge plate on the top shell
    plate(M, P1, (8, 24), (-46, 46), .0140, .004, "gun", UB, bev=.0016, step=.016, lip=.003, mirror=True)
    plate(M, P1, (38, 84), (-20, 20), .0165, .005, "blue", UB, bev=.0018, step=.015, lip=.004, mirror=True, U0=[(0, -9), (.5, -20), (1, -16)], U1=[(0, 9), (.5, 20), (1, 16)])
    for t, u in ((16, 38), (16, -38), (16, 0), (72, 40), (72, -40)):
        bolt(M, P1, t, u, .0135 if t != 16 else .0172, .0044, "dark", UB, True)
    # upper arm
    plate(M, A, (.105, .232), (18, 168), .004, .007, "gun", UB, bev=.0028, step=.017, lip=.008, mirror=True, T1=[(0, .205), (.5, .236), (1, .205)], U0=[(0, 26), (1, 18)], U1=[(0, 160), (1, 168)])
    surf_strap(M, A, [(.150, 20 + 340 * i / 12) for i in range(-4, 1)] , .004, .018, .003, "leather", UB, mirror=True)
    surf_strap(M, A, [(.185, 168 + 14 * i) for i in range(16)], .003, .016, .003, "leather", UB, mirror=True)
    # elbow cop, on the back of the joint
    e = vec(*arm_c(L_UP)) + vec(0, .004, 0)
    ax = unit(WR - SH)
    E = Ball(e, (.060, .058, .056), out=(A45 * .55, .80, A45 * .55), up=-ax, side=np.cross(vec(A45 * .55, .80, A45 * .55), -ax))
    plate(M, E, (-46, 46), (-54, 54), -.004, .008, "enamel", "DEF-forearm.L", bev=.0028, step=.015, lip=.008, mirror=True, back=True,
          U0=[(0, -34), (.5, -54), (1, -34)], U1=[(0, 34), (.5, 54), (1, 34)], h=lambda a, b: .007 * bump(b, .5, .16) * math.sin(math.pi * a))
    bolt(M, E, 0, 36, .004, .006, "dark", "DEF-forearm.L", True, 10)
    bolt(M, E, 0, -36, .004, .006, "dark", "DEF-forearm.L", True, 10)
    # gauntlet
    F0, F1 = L_UP + .048, L_ARM - .012
    FB = "DEF-forearm.L"
    plate(M, A, (F0, F1), (4, 176), .004, .009, "enamel", FB, bev=.0032, step=.018, lip=.010, mirror=True, T0=lambda b: F0 - .022 * math.sin(math.pi * b), h=lambda a, b: .006 * (1 - a) ** 2)
    plate(M, A, (F0 + .008, F1), (184, 356), .003, .007, "gun", FB, bev=.0028, step=.018, lip=.010, mirror=True, h=lambda a, b: .004 * (1 - a) ** 2)
    plate(M, A, (F0 + .020, F1 - .030), (58, 122), .0145, .006, "gun", FB, bev=.002, step=.016, lip=.005, mirror=True, U0=[(0, 78), (.25, 58), (1, 62)], U1=[(0, 102), (.25, 122), (1, 118)])
    fr = on(A, F0 + .105, 90, .0215, up=-HAND)
    box(M, fr, (.024, .050, .006), "dark", FB, .002, mirror=True)
    for k in range(3):
        box(M, (fr[0] + fr[2] * (.014 - .014 * k) + fr[3] * .0035, *fr[1:]), (.014, .006, .003), "light", FB, .0008, mirror=True)
    for a, off in ((F1 - .020, .013), (F0 + .010, .017)):
        plate(M, A, (a, a + .014), (2, 178), off, .004, "dark", FB, bev=.0014, step=.02, lip=.003, mirror=True)


def legs(M, S):
    L, Ft = S["leg"], S["foot"]
    TH, SHN, FT, TO = "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
    plate(M, L, (.566, .628), (-56, 56), .003, .008, "gun", TH, bev=.0028, step=.018, lip=.010, mirror=True,
          T0=lambda b: .578 - .016 * bump(b, .5, .30), U0=[(0, -36), (1, -58)], U1=[(0, 36), (1, 58)])
    plate(M, L, (.592, .862), (-60, 66), .007, .010, "enamel", TH, bev=.0038, step=.020, lip=.012, mirror=True,
          T0=lambda b: .632 - .034 * bump(b, .5, .30), T1=[(0, .770), (.30, .835), (.62, .864), (1, .872)], U0=[(0, -40), (.22, -60), (.7, -56), (1, -50)], U1=[(0, 42), (.22, 64), (1, 68)],
          h=lambda a, b: .007 * (1 - abs(2 * b - 1)) ** 1.6)
    plate(M, L, (.660, .800), (18, 54), .0195, .004, "gun", TH, bev=.0018, step=.016, lip=.004, mirror=True, U0=[(0, 30), (.3, 18), (1, 20)], U1=[(0, 46), (.3, 54), (1, 48)])
    plate(M, L, (.668, .690), (-46, -16), .0190, .004, "gun", TH, bev=.0016, step=.018, lip=.003, mirror=True)
    plate(M, L, (.625, .800), (74, 128), .004, .008, "gun", TH, bev=.003, step=.018, lip=.010, mirror=True, T0=[(0, .640), (1, .660)])
    for z in (.700, .770):
        surf_strap(M, L, [(z, 128 + 13.5 * i) for i in range(14)], .003, .022, .003, "leather", TH, mirror=True)
    for t, u in ((.650, -42), (.780, -44), (.835, 40)):
        bolt(M, L, t, u, .0178, .0045, "dark", TH, True)
    # thigh pouch on the right leg only
    q = on(L, .715, 100, .030)
    q = tuple(np.asarray(v) * vec(-1, 1, 1) for v in q)
    pouch(M, (q[0], -q[1], q[2], q[3]), .062, .098, .034, "DEF-thigh.R")
    # knee
    kc = vec(.115, .002, .505)
    Kn = Ball(kc, (.074, .076, .068), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.1)
    plate(M, Kn, (-52, 50), (-58, 58), .004, .010, "gun", SHN, bev=.0035, step=.016, lip=.010, mirror=True, back=True,
          U0=[(0, -28), (.4, -58), (1, -40)], U1=[(0, 28), (.4, 58), (1, 40)], h=lambda a, b: .008 * bump(b, .5, .13) * math.sin(math.pi * a))
    plate(M, Kn, (-22, 34), (-26, 26), .0165, .005, "enamel", SHN, bev=.002, step=.014, lip=.004, mirror=True, U0=[(0, -10), (.55, -26), (1, -18)], U1=[(0, 10), (.55, 26), (1, 18)],
          h=lambda a, b: .006 * (1 - abs(2 * b - 1)))
    for u in (90, 270):
        p, x, y, n = on(L, .505, u, .002)
        lathe(M, [(.024, 0), (.024, .008), (.019, .011), (.012, .011), (.010, .015), (.004, .016)], p, n, "dark", SHN, 18, True)
    # shin guard, layered
    plate(M, L, (.150, .452), (-72, 72), .005, .010, "enamel", SHN, bev=.0038, step=.020, lip=.012, mirror=True,
          T0=lambda b: .176 - .030 * abs(2 * b - 1), T1=lambda b: .430 + .030 * bump(b, .5, .32), U0=[(0, -84), (.5, -72), (1, -54)], U1=[(0, 84), (.5, 72), (1, 54)],
          h=lambda a, b: .010 * (1 - abs(2 * b - 1)) ** 2 + .003 * a)
    plate(M, L, (.215, .392), (30, 66), .0165, .004, "gun", SHN, bev=.0018, step=.016, lip=.004, mirror=True)
    plate(M, L, (.215, .392), (-66, -30), .0165, .004, "gun", SHN, bev=.0018, step=.016, lip=.004, mirror=True)
    plate(M, L, (.190, .425), (104, 256), .003, .008, "gun", SHN, bev=.003, step=.020, lip=.010, mirror=True, U0=[(0, 112), (1, 100)], U1=[(0, 248), (1, 260)], T1=lambda b: .408 + .022 * bump(b, .5, .3))
    for z in (.235, .360):
        for u0 in (76, 256):
            surf_strap(M, L, [(z, u0 - 4 + 9 * i) for i in range(5)], .008, .016, .003, "leather", SHN, mirror=True)
    # boot: rubber shell, armour over it, lugged sole
    grid_tube(M, loft(Ft, -.088, .196, 26, 24), "glove", "x", mirror=True, weights=[{FT: 1 - w, TO: w} for w in [float(smooth(.075, .125, -.088 + .284 * i / 25)) for i in range(26)]])
    grid_tube(M, loft(L, .235, .075, 10, 24, .006), "glove", "x", mirror=True, weights=[{SHN: float(smooth(.10, .16, .235 - .16 * i / 9)), FT: 1 - float(smooth(.10, .16, .235 - .16 * i / 9))} for i in range(10)])
    plate(M, Ft, (.112, .194), (-94, 94), .002, .007, "gun", TO, bev=.0028, step=.014, lip=.008, mirror=True, T0=lambda b: .118 - .014 * bump(b, .5, .3), T1=.188)
    for k in range(3):
        a = .020 + k * .031
        plate(M, Ft, (a, a + .038), (-66 - 6 * k, 66 + 6 * k), .0045 - .0008 * k, .006, "enamel" if k == 1 else "dark", FT, bev=.0022, step=.014, lip=.006, mirror=True)
    plate(M, Ft, (-.080, -.016), (-100, 100), .002, .007, "gun", FT, bev=.0025, step=.014, lip=.006, mirror=True, U0=[(0, -100), (.4, -104), (1, -122)], U1=[(0, 100), (.4, 104), (1, 122)],
          T0=-.074)
    ank = Limb([(.10, (.126, .012, .100), .046, .050, .054, 2), (.20, (.124, .014, .200), .050, .050, .058, 2)])
    for k in range(2):
        plate(M, ank, (.104 + .030 * k, .142 + .030 * k), (-88, 88), .002 + .002 * k, .005, "dark" if k == 0 else "gun", FT if k == 0 else SHN, bev=.002, step=.016, lip=.006, mirror=True)
    sole(M, FT, TO)


def sole(M, FT, TO):
    prof = [(-.092, .022), (-.078, .040), (-.03, .047), (.03, .047), (.09, .057), (.14, .058), (.178, .048), (.203, .024)]
    n = 22
    ts = [p[0] for p in prof]
    rings, ws = [], []
    for i in range(n):
        t = ts[0] + (ts[-1] - ts[0]) * (0.5 - 0.5 * math.cos(math.pi * i / (n - 1)))
        w = hermite(ts, [p[1] for p in prof], t)
        cx = .128 + .004 * float(smooth(0, .12, t))
        lift = .012 * float(smooth(.14, .203, t))
        y = -t - .002
        sec = [(-w, .012), (-w, .026), (-w + .004, .031), (w - .004, .031), (w, .026), (w, .012), (w - .005, .008), (-w + .005, .008)]
        rings.append([vec(cx + a, y, z + lift) for a, z in sec])
        q = float(smooth(.075, .125, t))
        ws.append({FT: 1 - q, TO: q})
    grid_tube(M, rings, "rubber", "x", (True, True), mirror=True, weights=ws)
    for i in range(9):
        t = -.074 + i * .031
        w = hermite(ts, [p[1] for p in prof], t) - .006
        if .015 < t < .035:
            continue
        lift = .012 * float(smooth(.14, .203, t))
        for s in (-1, 1):
            box(M, (vec(.128 + .004 * float(smooth(0, .12, t)) + s * w * .52, -t - .002, .0055 + lift), vec(1, 0, 0), vec(0, 1, 0), vec(0, 0, 1)), (w * .86, .018, .011), "rubber", TO if t > .1 else FT, .0018, 1, mirror=True)


def bandolier(M, S):
    """Leather strap from left shoulder to right hip, riding on the chest plates."""
    C = S["chest"]
    f = [(1.515, 30, .028), (1.470, 22, .029), (1.410, 8, .030), (1.350, -10, .029), (1.290, -32, .022), (1.225, -52, .018), (1.150, -72, .018)]
    surf_strap(M, C, [q[:2] for q in f], [(i / 6, q[2]) for i, q in enumerate(f)], .032, .004, "leather", "x", 34,
               weights=lambda k: {"DEF-spine.003": 1 - float(smooth(.5, .95, k)), "DEF-spine.001": float(smooth(.5, .95, k))})
    fr = on(C, 1.378, -1, .0355, up=(-.55, 0, .83))
    box(M, fr, (.042, .032, .005), "brass", "DEF-spine.003", .002)
    box(M, (fr[0] + fr[3] * .003, *fr[1:]), (.024, .016, .004), "leather", "DEF-spine.003", .001)
    for k, u in enumerate((-20, -36)):
        pouch(M, on(C, 1.322 - k * .052, u, .038 - k * .003, up=(-.45, 0, .89)), .036, .048, .020, "DEF-spine.002")


# --------------------------------------------------------------------- cape ---
def cape(body_parts, mats):
    """Half-cape over the left shoulder: draped by Blender's cloth solver, then torn."""
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in body_parts:
        bm.from_mesh(o.data)
    pm = bpy.data.meshes.new("proxy")
    bm.to_mesh(pm)
    bm.free()
    proxy = bpy.data.objects.new("proxy", pm)
    sc.collection.objects.link(proxy)
    select(proxy)
    m = proxy.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", .020
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = proxy.modifiers.new("d", "DISPLACE")
    m.strength, m.mid_level = .006, 0
    bpy.ops.object.modifier_apply(modifier=m.name)
    proxy.modifiers.new("c", "COLLISION")
    proxy.collision.thickness_outer = .006
    proxy.collision.cloth_friction = 12

    # neckline from the chest clasp, over the shoulder, to the right shoulder blade
    line = [vec(.062, -.176, 1.488), vec(.098, -.150, 1.532), vec(.128, -.085, 1.580), vec(.142, -.005, 1.612), vec(.122, .085, 1.592), vec(.068, .140, 1.560),
            vec(.000, .165, 1.535), vec(-.070, .172, 1.512), vec(-.118, .168, 1.480)]
    out = [vec(.35, -1, 0), vec(.65, -.8, 0), vec(.95, -.45, 0), vec(1, 0, 0), vec(.9, .5, 0), vec(.55, .85, 0), vec(.15, 1, 0), vec(-.1, 1, 0), vec(-.3, 1, 0)]
    leng = [.17, .25, .36, .46, .62, .74, .80, .80, .72]
    nu, nv = 56, 40
    L, O = path_points(line, nu), [unit(v) for v in path_points(out, nu)]
    ln = [hermite(range(len(leng)), leng, (len(leng) - 1) * i / (nu - 1)) for i in range(nu)]
    verts = []
    for j in range(nv):
        for i in range(nu):
            d = ln[i] * j / (nv - 1)
            wave = (.026 * math.sin(i * .72) + .012 * math.sin(i * 1.63 + 1)) * min(1, d / .10)
            verts.append(L[i] + O[i] * (d * .94 + .006) + vec(0, 0, .012 + wave - d * .22))
    faces = [[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]
    me = bpy.data.meshes.new("Cape")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    ob = bpy.data.objects.new("Cape", me)
    sc.collection.objects.link(ob)
    pin = ob.vertex_groups.new(name="pin")
    pin.add(list(range(nu)), 1.0, "REPLACE")
    pin.add(list(range(nu, 2 * nu)), .6, "REPLACE")
    select(ob)
    cl = ob.modifiers.new("Cloth", "CLOTH")
    s, c = cl.settings, cl.collision_settings
    s.vertex_group_mass = "pin"
    s.quality, s.mass, s.air_damping = 6, .45, 1.2
    s.tension_stiffness = s.compression_stiffness = 18
    s.shear_stiffness, s.bending_stiffness = 6, .12
    s.tension_damping = s.compression_damping = 8
    c.collision_quality, c.distance_min = 4, .006
    c.use_self_collision, c.self_distance_min = True, .005
    end = 64
    sc.frame_start, sc.frame_end = 1, end
    cl.point_cache.frame_start, cl.point_cache.frame_end = 1, end
    for f in range(1, end + 1):
        sc.frame_set(f)
    bpy.ops.object.modifier_apply(modifier=cl.name)
    sc.frame_set(1)
    bpy.data.objects.remove(proxy, do_unlink=True)
    log("cape draped")

    # tear the hem
    P = [np.array(v.co) for v in me.vertices]
    rng = np.random.default_rng(7)
    tears = [(rng.uniform(.04, .98), rng.uniform(.06, .26), rng.uniform(.010, .026)) for _ in range(17)]
    keep = []
    for k, f in enumerate(faces):
        i, j = k % (nu - 1), k // (nu - 1)
        a, b = i / (nu - 2), 1 - j / (nv - 2)
        edge = .010 + .030 * abs(math.sin(i * 1.7)) + .045 * abs(math.sin(i * .31 + 1)) ** 2
        cut = any(abs(a - x) < w * (1 - b / d) for x, d, w in tears if b < d)
        if b > edge and not cut:
            keep.append(f)
    M = Mesh()
    ids = sorted({i for f in keep for i in f})
    mp = {v: k for k, v in enumerate(ids)}
    count = {}
    for f in keep:
        for a, b in zip(f, f[1:] + f[:1]):
            count[frozenset((a, b))] = count.get(frozenset((a, b)), 0) + 1
    border = {v for e, c_ in count.items() if c_ == 1 for v in e}
    uvs = [[((i % nu) * .018, (i // nu) * .0165) for i in f] for f in keep]
    ws = []
    for v in ids:
        j = (v // nu) / (nv - 1)
        x = j * 4
        w = {}
        chain = ["DEF-spine.003", "DEF-cape.01", "DEF-cape.02", "DEF-cape.03", "DEF-cape.04"]
        lo = min(int(x), 3)
        w[chain[lo]] = 1 - (x - lo)
        w[chain[lo + 1]] = w.get(chain[lo + 1], 0) + (x - lo)
        ws.append(w)
    pts = [P[i] for i in ids]
    # fray: jitter border vertices, then smooth nothing else
    pts = [p + rng.normal(0, .0032, 3) if (i in border and i >= nu) else p for p, i in zip(pts, ids)]
    M.add(pts, [[mp[i] for i in f] for f in keep], uvs, "cloth", ws, [1.0 if (i in border) else 0.0 for i in ids], [1.0] * len(ids))
    bpy.data.objects.remove(ob, do_unlink=True)
    co = M.build("Cape", mats)
    select(co)
    sm = co.modifiers.new("s", "SMOOTH")
    sm.factor, sm.iterations = .35, 2
    bpy.ops.object.modifier_apply(modifier=sm.name)
    so = co.modifiers.new("t", "SOLIDIFY")
    so.thickness, so.offset = .0035, 0
    bpy.ops.object.modifier_apply(modifier=so.name)
    # clasps and rolled leather neckline
    K = Mesh()
    strap(K, [p + O[i] * .004 + vec(0, 0, .004) for i, p in enumerate(L)][::3], [unit(O[i] + vec(0, 0, .9)) for i in range(nu)][::3], .026, .006, "leather", "DEF-spine.003", 48)
    for p, n in ((line[0], vec(.25, -1, .25)), (line[-1], vec(-.2, 1, .25))):
        q = p + unit(n) * .006
        lathe(K, [(.021, 0), (.021, .005), (.017, .008), (.013, .008), (.011, .011), (.003, .012)], q, n, "brass", "DEF-spine.003", 20)
    return co, K


# ---------------------------------------------------------------- materials ---
def strider_materials():
    def dirt(N, amt=1.0):
        """Grime in crevices + dust building up toward the boots."""
        crev = N.mul(N.step(.97, .50, N.ao(.060)), N.step(.20, .52, N.noise(26, 5)))
        dust = N.mul(N.step(.85, .02, N.xyz()[2]), N.step(.30, .62, N.noise(11, 6, .62)))
        return N.math("MULTIPLY", N.mx(N.mul(crev, .85), N.mul(dust, .80)), amt, clamp=True)

    def engraved(N):
        """Panel line cut parallel to every plate edge."""
        r = N.attr("rim")
        return N.mul(N.step(.0095, .0103, r), N.step(.0122, .0114, r))

    def painted(paint, paint2, chip, gloss):
        def fn(N):
            edge = N.attr("wear")
            fine, mid, big = N.noise(120, 4, .6), N.noise(38, 5, .62), N.noise(6, 3)
            chips = N.mx(N.step(.575, .625, N.add(N.mul(edge, .30), N.add(N.mul(mid, .55), N.mul(fine, .20)))),
                         N.step(.520, .535, N.add(N.mul(N.noise(55, 6, .68), .80), N.mul(N.sub(big, .5), .62))))
            chips = N.math("MULTIPLY", chips, chip, clamp=True)
            halo = N.step(.50, .61, N.add(N.mul(edge, .30), N.add(N.mul(mid, .55), N.mul(fine, .20))))
            sc = N.scratches(1.0)
            bare = N.math("MAXIMUM", chips, N.mul(sc, .75))
            g = engraved(N)
            d = dirt(N)
            tone = N.mix(N.step(.35, .68, N.noise(9, 5, .6)), paint, paint2)
            tone = N.mix(N.mul(N.sub(halo, chips), .55), tone, tuple(c * .62 for c in paint2))
            metal = N.mix(N.step(.4, .6, mid), (.23, .235, .25), (.40, .40, .41))
            col = N.mix(bare, tone, metal)
            col = N.mix(N.mul(g, .85), col, (.025, .025, .03))
            streak = N.mul(N.step(.54, .72, N.noise(1, 4, .6, N.coords((70, 70, 5)))), N.step(.40, .62, N.noise(5, 2)))
            col = N.mix(N.mul(streak, .42), col, (.16, .125, .090))
            col = N.mix(N.mul(d, .82), col, (.085, .066, .048))
            r = N.lerp(bare, N.add(gloss, N.mul(N.sub(N.noise(17, 5), .5), .35)), N.add(.34, N.mul(N.sub(fine, .5), .3)))
            r = N.lerp(d, r, .86)
            h = N.add(N.mul(bare, -.00045), N.add(N.mul(g, -.0011), N.mul(N.noise(230, 2), .00005)))
            dent = N.mul(N.step(.62, .74, N.noise(15, 2, .4)), -.0011)
            return dict(color=col, metal=N.mul(bare, N.inv(N.mul(d, .7))), rough=r, height=N.add(h, dent))
        return fn

    def bare_metal(c1, c2, rough, edge_col, groove=True):
        def fn(N):
            edge = N.attr("wear")
            fine, mid = N.noise(140, 4, .6), N.noise(30, 6, .62)
            shine = N.step(.52, .72, N.add(N.mul(edge, .42), N.add(N.mul(mid, .40), N.mul(fine, .20))))
            sc = N.scratches(1.0)
            sh = N.math("MAXIMUM", N.mul(shine, .9), N.mul(sc, .6))
            d = dirt(N)
            g = engraved(N) if groove else 0.0
            col = N.mix(N.step(.32, .68, N.noise(8, 6, .65)), c1, c2)
            stain = N.step(.56, .74, N.noise(13, 5, .6, dist=.6))
            col = N.mix(N.mul(stain, .35), col, (.13, .085, .055))
            col = N.mix(sh, col, edge_col)
            if groove:
                col = N.mix(N.mul(g, .85), col, (.012, .012, .015))
            col = N.mix(N.mul(d, .72), col, (.075, .058, .042))
            r = N.lerp(sh, N.add(rough, N.mul(N.sub(mid, .5), .42)), .24)
            r = N.lerp(d, r, .88)
            h = N.add(N.mul(sc, -.00025), N.mul(N.noise(90, 5, .7), .00022))
            if groove:
                h = N.add(h, N.mul(g, -.0011))
            return dict(color=col, metal=N.inv(N.mul(d, .75)), rough=r, height=h)
        return fn

    def suit(N):
        """Rubberised weave with horizontal flex ribs at the joints."""
        x = N.xyz()
        p = N.t
        w = N.mul(N.math("SINE", N.mul(N.add(x[0], x[2]), 1150)), N.math("SINE", N.mul(N.add(N.sub(x[0], x[2]), N.mul(x[1], .7)), 1150)))
        z = x[2]
        rib = N.math("SINE", N.mul(z, 520))
        zones = N.mx(N.mx(N.mul(N.step(.43, .47, z), N.step(.60, .56, z)), N.mul(N.step(1.035, 1.06, z), N.step(1.20, 1.18, z))), N.mul(N.step(1.52, 1.54, z), 1.0))
        ax = N.math("ABSOLUTE", x[0])
        arm = N.step(.20, .23, ax)
        run = N.lerp(arm, N.add(z, N.mul(N.math("ABSOLUTE", x[1]), .7)), N.add(N.mul(N.sub(ax, z), .7071), N.mul(N.math("ABSOLUTE", x[1]), .7)))
        quilt = N.step(.0, .30, N.math("ABSOLUTE", N.math("SINE", N.mul(run, 135))))
        pad = N.mul(N.inv(zones), N.mx(N.mul(N.step(.238, .255, ax), N.step(.76, .80, z)), N.step(.97, .90, z)))
        pat = N.step(.46, .54, N.noise(7, 3))
        d = dirt(N, .8)
        col = N.mix(pat, (.018, .020, .025), (.032, .035, .042))
        col = N.mix(N.mul(N.step(.2, .9, rib), N.mul(zones, .5)), col, (.055, .058, .066))
        col = N.mix(N.mul(d, .55), col, (.085, .066, .048))
        col = N.mix(N.mul(pad, N.mul(N.inv(quilt), .8)), col, (.006, .006, .008))
        h = N.add(N.add(N.mul(N.inv(zones), N.mul(w, .00018)), N.mul(zones, N.mul(rib, .0013))), N.mul(pad, N.mul(quilt, .0030)))
        return dict(color=col, rough=N.lerp(zones, N.add(.68, N.mul(pat, .10)), .50), height=N.add(h, N.mul(N.noise(22, 3), .0022)))

    def glove(N):
        d = dirt(N)
        col = N.mix(N.noise(24, 5), (.020, .021, .024), (.050, .050, .052))
        col = N.mix(N.mul(d, .7), col, (.10, .078, .056))
        return dict(color=col, rough=N.add(.58, N.mul(N.noise(35, 4), .22)), height=N.add(N.mul(N.voronoi(420), .00025), N.mul(N.noise(40, 3), .0007)))

    def leather(N):
        edge = N.attr("wear")
        n1, n2 = N.noise(16, 6, .62), N.noise(70, 4)
        worn = N.step(.52, .76, N.add(N.mul(edge, .30), N.add(N.mul(n1, .45), N.mul(n2, .25))))
        d = dirt(N, .8)
        col = N.mix(n1, (.060, .028, .013), (.135, .066, .030))
        col = N.mix(N.mul(worn, .75), col, (.30, .175, .095))
        col = N.mix(N.mul(d, .6), col, (.05, .038, .028))
        grain = N.voronoi(330, "DISTANCE_TO_EDGE")
        crease = N.step(.60, .70, N.noise(1, 3, .5, N.coords((60, 60, 260))))
        return dict(color=col, rough=N.lerp(worn, N.add(.48, N.mul(n2, .24)), .72), height=N.add(N.mul(N.step(0, .12, grain), .00028), N.mul(crease, -.0005)))

    def brass(N):
        n1 = N.noise(45, 5)
        d = dirt(N)
        col = N.mix(N.step(.35, .65, n1), (.30, .175, .060), (.58, .385, .155))
        col = N.mix(N.mul(d, .7), col, (.05, .036, .022))
        return dict(color=col, metal=N.inv(N.mul(d, .7)), rough=N.add(.26, N.mul(n1, .34)), height=N.mul(N.noise(110, 4), .00015))

    def cloth(N):
        """Heavy sun-faded wool: deep blue, frayed lighter at the hem."""
        x = N.xyz()
        uv = N.n("ShaderNodeUVMap", uv_map="UVMap").outputs[0]
        fade = N.step(.36, .70, N.noise(5.5, 6, .62))
        stain = N.step(.55, .72, N.noise(8, 5, .6, dist=1.2))
        hem = N.step(1.30, .78, N.add(x[2], N.mul(N.sub(N.noise(16, 5), .5), .30)))
        col = N.mix(fade, (.014, .034, .070), (.040, .078, .130))
        col = N.mix(N.mul(stain, .5), col, (.020, .026, .040))
        col = N.mix(N.mul(hem, .72), col, (.050, .038, .027))
        col = N.mix(N.mul(N.attr("wear"), .45), col, (.12, .12, .125))
        wv = N.mul(N.math("SINE", N.mul(N.add(x[0], x[1]), 1700)), N.math("SINE", N.mul(x[2], 1700)))
        return dict(color=col, rough=.92, height=N.add(N.mul(wv, .00022), N.mul(N.noise(60, 4), .0009)))

    def rubber(N):
        d = dirt(N)
        return dict(color=N.mix(N.mul(d, .8), (.016, .016, .017), (.12, .094, .066)), rough=.88, height=N.mul(N.noise(90, 4), .0004))

    def hose(N):
        d = dirt(N)
        return dict(color=N.mix(N.mul(d, .5), (.030, .031, .034), (.08, .063, .046)), rough=.55, metal=.2)

    def glow(c, dim):
        return lambda N: dict(color=(.02, .05, .06), rough=.12, emit=N.mix(N.step(.25, .75, N.noise(60, 2)), tuple(k * dim for k in c), c), power=9.0)

    A, B = "armour", "soft"
    return {
        "enamel": material("Enamel", painted((.62, .59, .52), (.47, .445, .39), 1.0, .42), A),
        "blue": material("BluePaint", painted((.030, .085, .160), (.020, .055, .105), 1.0, .45), A),
        "gun": material("Gunmetal", bare_metal((.085, .090, .102), (.150, .155, .168), .42, (.46, .46, .47)), A),
        "dark": material("DarkSteel", bare_metal((.030, .032, .037), (.058, .061, .070), .48, (.30, .30, .31)), A),
        "brass": material("Brass", brass, A),
        "visor": material("VisorGlow", glow((.34, .88, 1.0), .85), A),
        "light": material("LightGlow", glow((.18, .78, 1.0), .80), A),
        "suit": material("Undersuit", suit, B),
        "glove": material("GloveRubber", glove, B),
        "leather": material("Leather", leather, B),
        "cloth": material("CapeCloth", cloth, B),
        "rubber": material("SoleRubber", rubber, B),
        "hose": material("Hose", hose, B)}


# --------------------------------------------------------------------- build ---
def strider_joints():
    J = {"spine": ((0, .012, .97), (0, .006, 1.06)), "spine.001": ((0, .006, 1.06), (0, .004, 1.18)), "spine.002": ((0, .004, 1.18), (0, .008, 1.30)),
         "spine.003": ((0, .008, 1.30), (0, .016, 1.52)), "spine.004": ((0, .016, 1.52), (0, .008, 1.57)), "spine.005": ((0, .008, 1.57), (0, .000, 1.625)),
         "spine.006": ((0, .000, 1.625), (0, .000, 1.85)), "pelvis.L": ((0, .012, .97), (.10, -.02, 1.06)), "breast.L": ((.08, -.02, 1.38), (.08, -.14, 1.38)),
         "shoulder.L": ((.020, -.010, 1.485), (.168, .010, 1.505)), "upper_arm.L": (SH, EL), "forearm.L": (EL, WR), "hand.L": (WR, WR + HAND * .085),
         "thigh.L": ((.098, .000, .94), (.115, -.006, .505)), "shin.L": ((.115, -.006, .505), (.126, .014, .105)), "foot.L": ((.126, .014, .105), (.131, -.100, .030)),
         "toe.L": ((.131, -.100, .030), (.131, -.190, .030)), "heel.02.L": ((.085, .080, .0), (.170, .080, .0))}
    fs = dict(fingers())
    for i, nm in enumerate(("f_index", "f_middle", "f_ring", "f_pinky")):
        p = fs[nm]
        J["palm.0%d.L" % (i + 1)] = (WR + HAND * .022 + Y_ * (-.018 + .012 * i), p[0])
        for k in range(3):
            J["%s.0%d.L" % (nm, k + 1)] = (p[k], p[k + 1])
    for k in range(3):
        J["thumb.0%d.L" % (k + 1)] = (fs["thumb"][k], fs["thumb"][k + 1])
    return {k: (np.asarray(a, float), np.asarray(b, float)) for k, (a, b) in J.items()}


def build_strider():
    sc = new_scene("Strider")
    mats = strider_materials()
    S = surfaces()
    suit = undersuit(S, mats)
    M = Mesh()
    helmet(M, S)
    torso_armour(M, S)
    pelvis_kit(M, S)
    arms(M, S)
    legs(M, S)
    hands(M)
    bandolier(M, S)
    hard = M.build("Parts", mats)
    log("armour modelled:", len(hard.data.polygons), "faces")
    cp, K = cape([suit, hard], mats)
    clasps = K.build("Clasps", mats)
    rig = make_rig("Strider", strider_joints(), [("cape.01", "spine.003", (.06, .15, 1.56), (.06, .20, 1.38)), ("cape.02", "cape.01", (.06, .20, 1.38), (.06, .22, 1.20)),
                                                 ("cape.03", "cape.02", (.06, .22, 1.20), (.06, .24, 1.02)), ("cape.04", "cape.03", (.06, .24, 1.02), (.06, .25, .82))])
    skin_suit(suit, rig)
    return dict(rig=rig, parts=[suit, hard, cp, clasps], mats=mats)


def skin_suit(ob, rig):
    """Smooth weights for the flexible suit from distance to the body bones."""
    names = [b.name for b in rig.data.bones if b.use_deform and not any(k in b.name for k in ("f_", "thumb", "palm", "cape", "breast", "pelvis", "toe"))]
    seg = [(np.array(rig.data.bones[n].head_local), np.array(rig.data.bones[n].tail_local)) for n in names]
    P = np.array([v.co for v in ob.data.vertices])
    D = []
    for n, (a, b) in zip(names, seg):
        ab = b - a
        t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
        d = np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
        if n.endswith((".L", ".L.001")):
            d = d + np.clip(-P[:, 0], 0, 1) * 4
        if n.endswith((".R", ".R.001")):
            d = d + np.clip(P[:, 0], 0, 1) * 4
        if "spine" in n:
            d = np.maximum(d - .055, .004)
        D.append(d)
    D = np.array(D).T
    W = 1.0 / (D + .006) ** 5
    top = np.argsort(-W, axis=1)[:, :4]
    for k, n in enumerate(names):
        ob.vertex_groups.new(name=n)
    for i in range(len(P)):
        w = W[i, top[i]]
        w = w / w.sum()
        for j, x in zip(top[i], w):
            if x > .02:
                ob.vertex_groups[names[j]].add([i], float(x), "REPLACE")


def finish(R, out_dir, tex):
    """Split into two texture sets, bake, swap materials, export."""
    os.makedirs(out_dir, exist_ok=True)
    rig, parts = R["rig"], R["parts"]
    select(*parts)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    whole = bpy.context.object
    whole.name = whole.data.name = "Strider"
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    soft = {i for i, m in enumerate(whole.data.materials) if m["atlas"] == "soft"}
    for p in whole.data.polygons:
        p.select = p.material_index in soft
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    a, b = whole, next(o for o in bpy.context.selected_objects if o is not whole)
    a.name, b.name = "Strider_Armour", "Strider_Soft"
    done = []
    for ob, nm, glow in ((a, "strider_armour", 5.0), (b, "strider_soft", 0)):
        select(ob)
        bpy.ops.object.material_slot_remove_unused()
        pack_uvs(ob, .0022)
        done.append((ob, nm, glow))
    baked = [(ob, baked_material(nm, bake_atlas(ob, nm, tex, out_dir), glow)) for ob, nm, glow in done]
    for ob, m in baked:
        ob.data.materials.clear()
        ob.data.materials.append(m)
        ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))
        for at in ("wear", "rim"):
            ob.data.attributes.remove(ob.data.attributes[at])
        bind(ob, rig)
    obs = [ob for ob, _ in baked]
    polys = sum(len(o.data.polygons) for o in obs)
    tris = sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
    quads = sum(len(p.vertices) == 4 for o in obs for p in o.data.polygons)
    zs = [v.co.z for o in obs for v in o.data.vertices]
    log("polygons %d  triangles %d  quads %.1f%%  height %.3f m" % (polys, tris, 100 * quads / polys, max(zs) - min(zs)))
    export_glb(os.path.join(out_dir, "body.glb"), rig, obs)
    return obs


if __name__ == "__main__":
    finish(build_strider(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
