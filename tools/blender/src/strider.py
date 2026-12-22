# ============================================================================
#  STANDARD STRIDER  (id: strider)   1.85 m, A-pose
# ============================================================================
ID = "strider"
TEX = int(os.environ.get("MODEL_TEX", 2048))
OUT_DIR = os.environ.get("MODEL_OUT") or os.path.join(os.path.expanduser("~"), "strider_models", ID)

A45 = math.sqrt(0.5)
SH = vec(0.196, 0.008, 1.490)       # shoulder joint
EL = vec(0.400, 0.026, 1.284)       # elbow
WR = vec(0.574, -0.012, 1.102)      # wrist
HAND = unit(vec(0.66, -0.10, -0.74))
L_UP = float(np.linalg.norm(EL - SH))
L_FO = float(np.linalg.norm(WR - EL))
L_ARM = L_UP + L_FO
Y_ = vec(0, 1, 0)
PALM_N = unit(np.cross(HAND, Y_))
if PALM_N[0] > 0:
    PALM_N = -PALM_N                 # points inwards, toward the thigh


def arm_c(t):
    if t <= L_UP:
        return tuple(SH + (EL - SH) * (t / L_UP))
    return tuple(EL + (WR - EL) * ((t - L_UP) / L_FO))


def fold(u):
    return abs((u + 180) % 360 - 180)


def surfaces():
    s = {}
    s["torso"] = Limb([
        (0.885, (0, 0.010, 0.885), .095, .070, .085, 2.2),
        (0.93, (0, 0.010, 0.93), .148, .092, .115, 2.4),
        (0.98, (0, 0.008, 0.98), .160, .100, .118, 2.4),
        (1.04, (0, 0.004, 1.04), .147, .098, .102, 2.3),
        (1.11, (0, 0.000, 1.11), .131, .094, .090, 2.2),
        (1.19, (0, 0.000, 1.19), .139, .100, .094, 2.3),
        (1.29, (0, 0.002, 1.29), .165, .116, .112, 2.4),
        (1.39, (0, 0.006, 1.39), .184, .122, .122, 2.5),
        (1.46, (0, 0.010, 1.46), .178, .106, .116, 2.4),
        (1.51, (0, 0.014, 1.51), .130, .080, .092, 2.2),
        (1.55, (0, 0.010, 1.55), .070, .062, .068, 2.0),
        (1.60, (0, 0.002, 1.60), .058, .058, .060, 2.0),
        (1.66, (0, -0.004, 1.66), .056, .056, .058, 2.0)])
    s["cuirass"] = Limb([
        (1.13, (0, 0.000, 1.13), .136, .104, .098, 2.4),
        (1.20, (0, 0.000, 1.20), .152, .120, .106, 2.5),
        (1.28, (0, 0.002, 1.28), .182, .142, .124, 2.5),
        (1.36, (0, 0.004, 1.36), .205, .156, .138, 2.5),
        (1.43, (0, 0.007, 1.43), .210, .152, .140, 2.5),
        (1.48, (0, 0.010, 1.48), .191, .131, .130, 2.4),
        (1.52, (0, 0.012, 1.52), .146, .103, .108, 2.2),
        (1.55, (0, 0.012, 1.55), .103, .086, .092, 2.0)])
    s["chest"] = Sculpt(s["cuirass"], lambda t, u: .007 * bump(t, 1.42, .070) * bump(fold(u), 42, 34) - .003 * bump(t, 1.318, .022) * bump(fold(u), 40, 45))
    s["collar"] = Limb([
        (1.500, (0, 0.010, 1.500), .136, .116, .116, 2.1),
        (1.535, (0, 0.008, 1.535), .108, .100, .102, 2.0),
        (1.575, (0, 0.004, 1.575), .094, .095, .097, 2.0),
        (1.625, (0, 0.002, 1.625), .096, .100, .102, 2.0)])
    s["leg"] = Limb([
        (0.96, (.088, 0.006, 0.96), .092, .092, .108, 2.0),
        (0.86, (.100, -0.004, 0.86), .089, .092, .095, 2.1),
        (0.76, (.106, -0.006, 0.76), .081, .088, .083, 2.1),
        (0.64, (.111, -0.004, 0.64), .067, .073, .069, 2.0),
        (0.56, (.114, -0.002, 0.56), .057, .061, .058, 2.0),
        (0.50, (.115, 0.000, 0.50), .054, .060, .054, 2.1),
        (0.43, (.117, 0.006, 0.43), .056, .053, .063, 2.0),
        (0.35, (.120, 0.012, 0.35), .059, .050, .072, 2.0),
        (0.25, (.123, 0.014, 0.25), .048, .044, .055, 2.0),
        (0.15, (.125, 0.012, 0.15), .038, .040, .043, 2.0),
        (0.08, (.126, 0.012, 0.08), .038, .042, .045, 2.0)][::-1])
    up = [(-.055, .062, .068, .068), (0.0, .069, .071, .071), (.06, .065, .066, .067), (.13, .056, .058, .060),
          (.21, .048, .049, .052), (L_UP - .01, .044, .044, .045)]
    fo = [(L_UP + .045, .050, .050, .049), (L_UP + .10, .048, .048, .046), (L_UP + .17, .038, .040, .038),
          (L_UP + .225, .029, .034, .032), (L_ARM + .01, .028, .035, .033)]
    s["arm"] = Limb([(t, arm_c(t), a, b, c, 2.0) for t, a, b, c in up + fo])
    # greaves and gauntlets ride on fuller shapes than the limbs beneath
    s["greave"] = Limb([
        (.13, (.125, .010, .13), .047, .053, .050, 2.3), (.20, (.124, .010, .20), .053, .056, .056, 2.3),
        (.29, (.122, .010, .29), .064, .064, .072, 2.3), (.37, (.119, .008, .37), .072, .072, .080, 2.3),
        (.44, (.117, .004, .44), .073, .078, .074, 2.3), (.49, (.116, .002, .49), .070, .078, .068, 2.3)])
    s["gaunt"] = Limb([(t, arm_c(t), a, b, c, 2.35) for t, a, b, c in (
        (L_UP + .020, .062, .060, .056), (L_UP + .060, .063, .061, .057), (L_UP + .12, .057, .056, .052), (L_UP + .18, .047, .048, .045), (L_ARM + .005, .040, .045, .042))])
    s["foot"] = Limb([
        (-.092, (.127, .090, .056), .018, .034, .020, 2.2),
        (-.074, (.127, .074, .058), .037, .050, .030, 2.4),
        (-.035, (.127, .035, .060), .043, .062, .034, 2.5),
        (.020, (.128, -.020, .058), .043, .056, .032, 2.5),
        (.075, (.130, -.075, .048), .046, .042, .026, 2.5),
        (.125, (.132, -.125, .042), .048, .031, .022, 2.4),
        (.165, (.132, -.165, .040), .042, .024, .019, 2.3),
        (.190, (.131, -.190, .038), .027, .017, .014, 2.1),
        (.202, (.130, -.202, .037), .014, .009, .008, 2.0)], front=(0, 0, 1))
    k = .965
    hz = lambda z: 1.600 + (z - 1.600) * k
    H = [(1.585, -.012, .056, .066, .066, 2.1), (1.605, -.012, .070, .090, .082, 2.2), (1.640, -.010, .084, .109, .096, 2.3),
         (1.690, -.006, .095, .114, .107, 2.3), (1.735, -.004, .099, .113, .114, 2.2), (1.775, -.002, .094, .103, .113, 2.1),
         (1.808, .002, .081, .086, .100, 2.0), (1.832, .006, .058, .061, .076, 2.0), (1.846, .009, .032, .034, .045, 2.0), (1.852, .010, .006, .006, .008, 2.0)]
    s["head"] = Limb([(hz(z), (0, y, hz(z)), a * k, b * k, c * k, n) for z, y, a, b, c, n in H])
    s["dome"] = Ray(s["head"], (0, -.004, 1.722))
    return s


# ---------------------------------------------------------- shared artwork ---
def emblem(d, cx, cy, s, name="decal", v=1.0):
    """Strider mark: a guiding star over two open wayfinder chevrons."""
    x, y = np.abs(d.x - cx) / s, (d.y - cy) / s
    star = (x ** .62 + np.abs(y - .62) ** .62) - .60 ** .62 * 1.0
    d.paint(name, star * s * .45, v, .0006)
    for k, (w, t) in enumerate(((.92, .13), (.62, .10))):
        c = np.maximum(np.abs(y + .10 + .36 * k - x * .55 + (.55 * w * .0)) - t * (1 - .45 * x / w), x - w)
        d.paint(name, np.maximum(c, .10 - x) * s, v, .0006)
    d.paint(name, np.maximum(np.abs(np.hypot(x, y - .1) - 1.18) - .035, np.maximum(-.35 - y, .16 - x)) * s, v, .0006)


def art_jog(line=.011, trim=.0045, bolts=.0034, cuts=(), slots=(), text=(), accent=None, edge=.0008, weld=(), sink=(), mark=None, stripes=None, glow=(), rivet=0):
    """Main armour recipe. Positions are fractions of the plate half-size, (0, 0) = centre."""
    def art(d):
        W, H = d.w / 2, d.t / 2
        q = lambda p: (p[0] * W, p[1] * H)
        if trim:
            d.raise_(d.rim - trim, edge, .0014)
            d.paint("trim", d.rim - trim + .0003)
        if line:
            d.groove(np.abs(d.rim - line), .0014, .0013)
        for (cx, cy, w, h, rot, dep) in sink:
            b = d.box(cx * W, cy * H, w * W * 2, h * H * 2, rot, .003)
            d.sink(b, dep, .0022)
            d.groove(np.abs(b + .0030), .0007, .0005, .5)
        for pts in cuts:
            d.groove(d.path([q(p) for p in pts]), .0015, .0014)
        for pts in weld:
            d.weld([q(p) for p in pts])
        if accent is not None:
            a, b = q(accent[0]), q(accent[1])
            w = accent[2]
            band = np.maximum(np.abs(d.side_of(a, b)) - w, (line or 0) + .0008 - d.rim)
            d.paint("accent", band)
        if stripes:
            cx, cy, w, h = stripes
            d.stripes(np.maximum(d.box(cx * W, cy * H, w * W * 2, h * H * 2), (line or 0) + .001 - d.rim), .0085, "decal")
        for (cx, cy, w, h, n, rot) in slots:
            d.vents(cx * W, cy * H, w, h, n, rot)
        for (cx, cy, w, h) in glow:
            b = d.box(cx * W, cy * H, w, h, 0, h * .4)
            d.sink(b - .0012, .0014, .0010)
            d.paint("cut", b - .0010, .9)
            d.paint("glow", b)
        if rivet:
            d.rivets(line + .005 if line else .006, rivet)
        d.dents(4)
        if bolts:
            d.bolts((line or .004) + .0075, bolts)
        for (s, cx, cy, h, rot) in text:
            d.text(s, cx * W, cy * H, h, rot)
        if mark:
            emblem(d, mark[0] * W, mark[1] * H, mark[2])
    return art


def art_grille(pitch=.0052, line=.0035):
    def art(d):
        d.groove(np.abs(d.rim - line), .0007, .0006)
        f = np.abs((d.y / pitch) % 1.0 - .5) * pitch
        b = np.maximum(pitch * .24 - f, line + .0016 - d.rim)
        d.sink(b, .0020, .0012)
        d.paint("cut", b + .0002, .9)
    return art


def art_knurl(pitch=.0045):
    """Moulded rubber grip insert."""
    def art(d):
        a = np.abs(((d.x + d.y) / pitch) % 1.0 - .5) + np.abs(((d.x - d.y) / pitch) % 1.0 - .5)
        k = np.clip((d.rim - .003) / .001, 0, 1)
        d.h += .0011 * np.clip(a, .25, .75) * k
        d.paint("rubber", .0022 - d.rim)
        d.groove(np.abs(d.rim - .0022), .0008, .0007)
    return art


# ------------------------------------------------------------ body + gloves ---
def limb_coords(S, P):
    """For suit patterns: cos/sin around the nearest limb, distance along it, limb id."""
    out = np.zeros((len(P), 4), np.float32)
    arm0, axis = SH, unit(WR - SH)
    for i, p in enumerate(P):
        x = abs(p[0])
        q = np.array([x, p[1], p[2]])
        t = float((q - SH) @ axis)
        off = np.linalg.norm(q - SH - axis * t)
        if x > .20 and t > .0 and off < .085:
            t = min(max(t, 0), L_ARM)
            c, T, F, R = S["arm"].frame(t)
            z = 1
        elif p[2] < .94:
            t = max(p[2], .08)
            c, T, F, R = S["leg"].frame(t)
            z = 2
        else:
            t = min(p[2], 1.65)
            c, T, F, R = S["torso"].frame(t)
            z = 0
        d = q - c[:3]
        a, b = float(d @ F), float(d @ R)
        n = math.hypot(a, b) + 1e-9
        out[i] = (a / n, b / n, t, z)
    return out


def undersuit(S, mats):
    """Flexible suit. A cloth simulation wrinkles a detailed copy, which is baked down."""
    M = Mesh()
    grid_tube(M, loft(S["torso"], .885, 1.66, 40, 40), "suit", "x")
    grid_tube(M, loft(S["leg"], .955, .085, 48, 28), "suit", "x", mirror=True)
    grid_tube(M, loft(S["arm"], -.05, L_ARM + .008, 40, 24), "suit", "x", mirror=True)
    lat = Limb([(0, (.095, .006, 1.44), .05, .075, .085, 2.0), (.07, (.155, .008, 1.455), .068, .080, .084, 2.0),
                (.14, tuple(SH + (EL - SH) * .1), .063, .065, .067, 2.0)])
    grid_tube(M, loft(lat, 0, .14, 10, 24), "suit", "x", mirror=True)
    glute = Limb([(0, (.07, .035, 1.00), .06, .06, .06, 2.0), (.06, (.085, .040, .94), .078, .07, .075, 2.0), (.13, (.092, .02, .87), .07, .07, .07, 2.0)])
    grid_tube(M, loft(glute, 0, .13, 10, 20), "suit", "x", mirror=True)
    low = fuse(M, mats, .0165, 7)
    low.name = "Undersuit"
    unwrap(low, 75)
    select(low)
    bpy.ops.object.duplicate()
    hi = bpy.context.object
    hi.name = "Undersuit_detail"
    for lv in range(1):
        m = hi.modifiers.new("s", "SUBSURF")
        m.levels = m.render_levels = 1
        bpy.ops.object.modifier_apply(modifier=m.name)
    base = np.array([v.co for v in hi.data.vertices])
    nrm = np.array([v.normal for v in hi.data.vertices])
    lc = limb_coords(S, base)
    # inner body for the cloth to press against
    select(low)
    bpy.ops.object.duplicate()
    body = bpy.context.object
    m = body.modifiers.new("d", "DISPLACE")
    m.strength, m.mid_level = -.0035, 0
    bpy.ops.object.modifier_apply(modifier=m.name)
    body.modifiers.new("c", "COLLISION")
    body.collision.thickness_outer = .001
    body.collision.cloth_friction = 6
    # tight ribbed zones hold still, loose panels get spare cloth and buckle into folds
    t, z = lc[:, 2], lc[:, 3]
    rib = np.zeros(len(t))
    rib = np.maximum(rib, (z == 2) * smooth(.030, .012, np.abs(t - .515)))
    rib = np.maximum(rib, (z == 1) * smooth(.030, .010, np.abs(t - L_UP)))
    rib = np.maximum(rib, (z == 0) * np.maximum(smooth(1.215, 1.200, t) * smooth(1.045, 1.055, t), smooth(1.50, 1.53, t)))
    rib = np.maximum(rib, (z == 2) * smooth(.12, .10, t))
    rib = np.maximum(rib, (z == 1) * smooth(L_ARM - .03, L_ARM - .01, t))
    pin = hi.vertex_groups.new(name="pin")
    tight = hi.vertex_groups.new(name="tight")
    for i, r in enumerate(rib):
        pin.add([i], float(.02 + .9 * r), "REPLACE")
        tight.add([i], float(r), "REPLACE")
    select(hi)
    cl = hi.modifiers.new("Cloth", "CLOTH")
    s = cl.settings
    s.vertex_group_mass, s.vertex_group_shrink = "pin", "tight"
    s.shrink_min, s.shrink_max = -.13, 0.0
    s.quality, s.mass, s.air_damping = 5, .30, 2
    s.tension_stiffness = s.compression_stiffness = 22
    s.shear_stiffness, s.bending_stiffness = 8, .06
    s.pin_stiffness = 1.0
    cl.collision_settings.collision_quality, cl.collision_settings.distance_min = 2, .002
    drape(hi, 22)
    discard(body)
    now = np.array([v.co for v in hi.data.vertices])
    d = now - base
    k = np.sum(d * nrm, 1)
    side = d - nrm * k[:, None]
    ln = np.linalg.norm(side, axis=1, keepdims=True)
    side *= np.minimum(1, .010 / (ln + 1e-9))
    d = side + nrm * np.clip(k, -.006, .0065)[:, None]
    d *= (1 - .85 * rib)[:, None]
    hi.data.vertices.foreach_set("co", (base + d).ravel())
    n = len(low.data.vertices)
    low.data.vertices.foreach_set("co", (base[:n] + d[:n] * .45).ravel() if len(base) >= n else base.ravel())
    for ob in (low, hi):
        ob.vertex_groups.clear()
        m = len(ob.data.vertices)
        for j, nm in enumerate(("l_cos", "l_sin", "l_run", "l_id")):
            ob.data.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", lc[:m, j])
        ob.data.attributes.new("rib", "FLOAT", "POINT").data.foreach_set("value", rib[:m].astype(np.float32))
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        ob.data.update()
    log("suit wrinkled: max fold %.1f mm" % (1000 * float(np.abs(k).max())))
    return low, hi


def fingers():
    """(name, joints[4]) for each finger of the left hand, lightly curled."""
    out = []
    for nm, y, l, back, spread in (("f_index", -.035, .088, .092, -.11), ("f_middle", -.011, .097, .097, -.02),
                                   ("f_ring", .013, .090, .093, .06), ("f_pinky", .035, .072, .083, .15)):
        p = WR + HAND * back + Y_ * y - PALM_N * .002
        d = unit(HAND + Y_ * spread)
        J, ang = [p], 0.0
        for k, f in enumerate((.44, .31, .25)):
            ang += (14, 19, 15)[k] + (4 if nm in ("f_ring", "f_pinky") else 0)
            dd = unit(d * math.cos(rad(ang)) + PALM_N * math.sin(rad(ang)))
            p = p + dd * l * f
            J.append(p)
        out.append((nm, J))
    p = WR + HAND * .020 - Y_ * .028 + PALM_N * .012
    d = unit(HAND * .66 - Y_ * .62 + PALM_N * .42)
    J = [p]
    for k, f in enumerate((.042, .034, .029)):
        d = unit(d + HAND * .18 * k + PALM_N * .05 * k)
        p = p + d * f
        J.append(p)
    out.append(("thumb", J))
    return out


def hands(M, mats):
    palm = Limb([(-.05, tuple(WR - HAND * .05), .029, .035, .033, 2.0), (0, tuple(WR), .026, .034, .032, 2.1),
                 (.03, tuple(WR + HAND * .03), .024, .043, .038, 2.4), (.06, tuple(WR + HAND * .06), .021, .049, .045, 2.6),
                 (.090, tuple(WR + HAND * .090), .017, .047, .045, 2.6), (.106, tuple(WR + HAND * .104), .011, .042, .038, 2.4)])
    G = Mesh()
    grid_tube(G, loft(palm, -.05, .106, 14, 24), "glove", "x")
    segs = [("DEF-hand.L", WR - HAND * .02, WR + HAND * .070)]
    for nm, J in fingers():
        r = .0128 if nm == "thumb" else (.0098 if nm == "f_pinky" else .0110)
        rings = []
        prof = [(-.30, 1.02), (.10, 1.0), (.45, .93), (.85, 1.02), (1.0, 1.07), (1.25, .98), (1.55, .90), (1.88, .97), (2.0, 1.0), (2.3, .92), (2.62, .93), (2.84, .84), (2.97, .64), (3.03, .34)]
        ref = Y_
        for f, k in prof:
            i = min(2, max(0, int(f)))
            a, b = J[i], J[i + 1]
            p = a + (b - a) * (f - i)
            T = unit(b - a)
            ref = unit(ref - T * np.dot(ref, T))
            q = np.cross(T, ref)
            rr = r * k * (1 - .035 * f)
            rings.append([p + (ref * math.cos(2 * math.pi * j / 14) + q * math.sin(2 * math.pi * j / 14) * 1.04) * rr for j in range(14)])
        grid_tube(G, rings, "glove", "x")
        for k in range(3):
            segs.append(("DEF-%s.0%d.L" % (nm, k + 1), J[k], J[k + 1]))
    # muscle pads: thumb base, heel of the hand, webbing
    for c, r_ in ((WR + HAND * .034 - Y_ * .022 + PALM_N * .010, (.020, .018, .030)), (WR + HAND * .036 + Y_ * .022 + PALM_N * .008, (.017, .017, .030)),
                  (WR + HAND * .050 - Y_ * .036 + PALM_N * .006, (.013, .014, .022))):
        rr = []
        for i in range(7):
            a = math.pi * (i + .35) / 7.7
            rr.append([c + HAND * r_[2] * -math.cos(a) + (Y_ * r_[1] * math.cos(2 * math.pi * j / 12) + PALM_N * r_[0] * math.sin(2 * math.pi * j / 12)) * math.sin(a) for j in range(12)])
        grid_tube(G, rr, "glove", "x")
    ob = fuse(G, mats, .0042, 3)
    absorb(M, ob, "glove", bone_weights(segs, 6, .002), True)

    # armour on the back of the hand
    plate(M, palm, (.006, .086), (38, 142), .003, .006, "gun", "DEF-hand.L", bev=.0022, step=.016, lip=.006, mirror=True,
          U0=[(0, 62), (.35, 40), (.8, 32), (1, 38)], U1=[(0, 118), (.35, 140), (.8, 148), (1, 142)], h=lambda a, b: .004 * bump(b, .5, .22) * a,
          art=art_jog(.006, .0026, 0, cuts=[[(-1, -.1), (-.45, -.1), (-.25, .25), (.25, .25), (.45, -.1), (1, -.1)]]))
    plate(M, palm, (.018, .062), (62, 118), .009, .004, "enamel", "DEF-hand.L", bev=.0018, step=.014, lip=.005, mirror=True,
          U0=[(0, 80), (.4, 62), (1, 66)], U1=[(0, 100), (.4, 118), (1, 114)], art=art_jog(.0045, .0018, 0, glow=[(0, .1, .010, .0022)]))
    for nm, J in fingers():
        r = .0122 if nm == "thumb" else (.0094 if nm == "f_pinky" else .0106)
        if nm != "thumb":
            fl = Ball(J[0] - PALM_N * .0015, (.0135, .0125, .0125), out=tuple(-PALM_N), up=tuple(-HAND), side=tuple(-Y_))
            plate(M, fl, (-48, 48), (-55, 55), .0008, .003, "gun", "DEF-%s.01.L" % nm, bev=.0014, step=.009, lip=.002, mirror=True, art=art_jog(0, .0016, 0))
        for k in range(3):
            a, b = J[k], J[k + 1]
            d = unit(b - a)
            want = -PALM_N if nm != "thumb" else vec(.35, -.55, .5)
            up = unit(want - d * np.dot(want, d))
            f0, f1 = (.36, .86) if k == 0 and nm != "thumb" else (.14, .84) if k < 2 else (.12, .78)
            fl = Limb([(0, tuple(a + (b - a) * f0), r, r, r, 2), (1, tuple(a + (b - a) * f1), r * .96, r * .96, r * .96, 2)], front=tuple(up))
            plate(M, fl, (0, 1), (-70, 70), .0010, .0026, "dark" if k == 1 else "gun", "DEF-%s.0%d.L" % (nm, k + 1), bev=.0011, step=.013, lip=.002, mirror=True,
                  U0=[(0, -44), (.35, -64), (1, -46)], U1=[(0, 44), (.35, 64), (1, 46)], art=art_jog(0, .0014, 0))


# ------------------------------------------------------------------- armour ---
def helmet(M, S):
    H, D, B = S["head"], S["dome"], "DEF-spine.006"
    M.density = .55                       # inner shell is almost hidden
    grid_tube(M, loft(H, 1.5865, 1.8425, 20, 32, -.006), "dark", B)
    M.density = 1.55
    dip = lambda b: -.013 * math.exp(-((b - .5) / .16) ** 2)          # the visor drops to a shallow V
    lift = lambda b: abs(2 * b - 1) ** 3
    plate(M, H, (1.712, 1.722), (-76, 76), -.003, .003, "visor", B, bev=.0009, step=.014, lip=.002,
          T0=lambda b: 1.7135 + dip(b) + .007 * lift(b), T1=lambda b: 1.7230 + dip(b) + .002 * lift(b), art=lambda d: (d.paint("glow", .0010 - d.rim, 1.0, .0050), d.paint("decal", np.abs(((d.x / .0105) % 1.0) - .5) * .0105 - .0004, .5)))
    # recessed frame above and below the slit
    for a, q, k in ((1.7245, 1.7360, .0025), (1.7000, 1.7118, .0075)):
        plate(M, H, (a, q), (-82, 82), .0005, .0065, "dark", B, bev=.0018, step=.016, lip=.004,
              T0=lambda b, a=a, k=k: a + dip(b) + k * lift(b), T1=lambda b, q=q, k=k: q + dip(b) + k * lift(b), art=art_jog(0, .0016, 0))
    # brow hood: heavy overhang with a notched centre
    plate(M, H, (1.735, 1.772), (-88, 88), .005, .013, "gun", B, bev=.0030, step=.018, lip=.006,
          T0=lambda b: 1.7355 + dip(b) + .001 * lift(b), T1=[(0, 1.752), (.14, 1.763), (.38, 1.766), (.43, 1.774), (.57, 1.774), (.62, 1.766), (.86, 1.763), (1, 1.752)],
          h=lambda a, b: .009 * (1 - a) * bump(b, .5, .30),
          art=art_jog(.0065, .003, .0022, cuts=[[(-.62, 1), (-.62, .2), (-.50, -.1), (-.50, -1)], [(.62, 1), (.62, .2), (.50, -.1), (.50, -1)]], slots=[(-.78, .1, .012, .010, 3, 0), (.78, .1, .012, .010, 3, 0)]))
    # crest fin, front to back, blue inlay
    fin = lambda a, b: .015 * math.sin(math.pi * min(1, .10 + a * 1.02) ** .75) * (1 - abs(2 * b - 1)) ** .7

    def crest_art(d):
        art_jog(.0045, .0022, 0)(d)
        d.paint("accent", np.maximum(np.abs(d.x) - .0052, np.abs(d.y + .010) - d.t * .36))
        for k in (-.30, .02, .34):
            d.groove(np.abs(d.y - k * d.t), .0014, .0013)
    plate(M, D, (37, 176), (-12, 12), .008, .008, "enamel", B, bev=.0025, step=.017, lip=.006, h=fin,
          U0=[(0, -5), (.10, -11), (.62, -14), (.70, -10), (1, -7)], U1=[(0, 5), (.10, 11), (.62, 14), (.70, 10), (1, 7)], art=crest_art)
    # skull plates
    plate(M, D, (36, 152), (15, 58), .005, .008, "enamel", B, bev=.0028, step=.019, lip=.006, mirror=True, sided=True,
          U0=[(0, 9), (.12, 15), (.66, 18), (.74, 14), (1, 13)], U1=[(0, 36), (.15, 56), (.52, 60), (.62, 52), (.86, 52), (1, 38)],
          art=lambda d: (art_jog(.0070, .0030, .0024, cuts=[[(-1, -.30), (-.1, -.30), (.25, -.02), (1, -.02)], [(-.1, -.30), (-.1, -1)]], slots=[(.45, .52, .020, .013, 3, 0)])(d),
                         d.text("07", -.25 * d.w, .10 * d.t, .017) if d.side < 0 else None))
    # respirator: grille under a central keel
    plate(M, H, (1.600, 1.690), (-30, 30), -.001, .006, "dark", B, bev=.0020, step=.018, lip=.005, art=art_grille(.0060))
    plate(M, H, (1.601, 1.704), (-25, 25), .006, .009, "enamel", B, bev=.0026, step=.015, lip=.006,
          T1=lambda b: 1.6985 + dip(b) + .004, U0=[(0, -11), (.12, -16), (.42, -13), (.55, -20), (1, -29)], U1=[(0, 11), (.12, 16), (.42, 13), (.55, 20), (1, 29)],
          h=lambda a, b: .017 * (1 - abs(2 * b - 1)) ** 1.0 * (1 - .45 * a),
          art=art_jog(.0055, .0026, .0020, cuts=[[(-1, .15), (-.3, .15), (0, -.02), (.3, .15), (1, .15)]]))
    plate(M, H, (1.590, 1.616), (-46, 46), .003, .010, "gun", B, bev=.0024, step=.018, lip=.005,
          T1=[(0, 1.618), (.28, 1.618), (.36, 1.606), (.64, 1.606), (.72, 1.618), (1, 1.618)], art=art_jog(.005, .0024, .0020))
    # cheek guards
    plate(M, H, (1.612, 1.700), (31, 86), .003, .010, "gun", B, bev=.0028, step=.017, lip=.006, mirror=True, sided=True,
          T0=[(0, 1.620), (.35, 1.622), (.62, 1.640), (1, 1.660)], T1=lambda b: 1.6990 + dip(.5 + (31 + 55 * b) / 160) + .008 * b * b, U0=[(0, 26), (.45, 23), (.6, 30), (1, 36)],
          art=art_jog(.0060, .0028, .0023, slots=[(-.12, -.05, .021, .034, 5, 14)], cuts=[[(1, .45), (.52, .45), (.30, .15), (.30, -.6)]], text=[("E.C.", .62, .02, .0055, 0)]))
    # ear modules
    p, x, y, n = on(H, 1.704, 97, .002)
    lathe(M, [(.036, 0), (.036, .009), (.031, .013), (.031, .017), (.0235, .017), (.0235, .0125), (.014, .0125), (.012, .020), (.004, .021)], p, n, "gun", B, 28, True)
    lathe(M, [(.0268, .0168), (.0268, .0186), (.0254, .0186), (.0254, .0168)], p, n, "light", B, 28, True, wear=False, caps=(False, False))
    for a in (20, 140, 260):
        q = p + (x * math.cos(rad(a)) + y * math.sin(rad(a))) * .0335 + n * .010
        box(M, (q, x, y, n), (.007, .007, .010), "dark", B, .0015, 1, mirror=True)
    # rear skull, neck guard, cable loom
    plate(M, H, (1.664, 1.748), (112, 248), .004, .009, "gun", B, bev=.0028, step=.022, lip=.006, U0=[(0, 122), (.35, 112), (.7, 112), (1, 124)], U1=[(0, 238), (.35, 248), (.7, 248), (1, 236)],
          T0=[(0, 1.672), (.34, 1.664), (.42, 1.676), (.58, 1.676), (.66, 1.664), (1, 1.672)],
          art=art_jog(.007, .003, .0024, sink=[(0, .20, .30, .26, 0, .0016)], slots=[(0, .20, .052, .016, 3, 0)], cuts=[[(-1, -.2), (-.55, -.2), (-.42, -.6), (.42, -.6), (.55, -.2), (1, -.2)]]))
    for k in range(3):
        z = 1.600 + k * .021
        plate(M, H, (z, z + .027), (106 + 3 * k, 254 - 3 * k), .011 - .002 * k, .0055, "dark" if k % 2 else "enamel", B, bev=.0020, step=.022, lip=.005, art=art_jog(0, .0022, 0, rivet=.030 if k == 0 else 0))
    for u, dy in ((168, 0), (180, .004), (192, 0)):
        a = H.P(1.668, u) + H.N(1.668, u) * .004
        tube(M, [a, a + vec(0, .020, -.014), a + vec(0, .026, -.050), vec(.045 * math.sin(rad(u)) * 2, .108 + dy, 1.560)], .0052, "hose", "x", 7, 9, mirror=False,
             weights=lambda f: {"DEF-spine.006": 1 - f, "DEF-spine.003": f}, caps=(False, False))
    # antennas on the left ear
    q = p + n * .013 + y * .010
    plate(M, Flat((q - y * .022, x, y, n)), (0, .046), (-.009, .009), 0, .015, "dark", B, bev=.0022, step=.03, lip=.003, art=art_jog(0, .002, 0, slots=[(0, -.35, .010, .009, 3, 0)]))
    for off, tip, r in ((.010, vec(.012, .050, .148), .0030), (-.004, vec(.014, .040, .070), .0022)):
        o = q + y * .020 + unit(np.cross(y, n)) * off * .5
        tube(M, [o, o + vec(.003, .012, .045), o + tip], [(0, r), (.35, r * .7), (1, r * .42)], "gun", B, 6, 9)
        lathe(M, [(r * 1.9, -.002), (r * 1.9, .015), (r * 1.3, .019)], o, y, "gun", B, 10)
        lathe(M, [(.0024, -.002), (.0030, .004), (.0012, .008)], o + tip, tip, "light", B, 6, wear=False)
    # breathing hoses
    a = H.P(1.622, 50) + H.N(1.622, 50) * .010
    lathe(M, [(.0135, -.004), (.0135, .005), (.0105, .008)], a, H.N(1.622, 50) * .6 + vec(0, 0, -.6), "gun", B, 12, True)
    tube(M, [a, a + vec(.020, -.018, -.020), a + vec(.038, -.002, -.052), vec(.104, -.050, 1.530)], .0088, "hose", "x", 9, ribs=13, mirror=True,
         weights=lambda f: {"DEF-spine.006": 1 - f, "DEF-spine.003": f})
    M.density = 1.0


def torso_armour(M, S):
    T, C, K, PC = S["torso"], S["cuirass"], S["collar"], S["chest"]
    CH, AB, LO = "DEF-spine.003", "DEF-spine.002", "DEF-spine.001"
    M.density = 1.15
    # flared collar: tall at the back, cut away at the throat
    plate(M, K, (1.505, 1.592), (-88, 88), .000, .009, "gun", CH, bev=.0032, step=.022, lip=.010, back=True,
          T1=[(0, 1.606), (.16, 1.602), (.30, 1.584), (.40, 1.566), (.60, 1.566), (.70, 1.584), (.84, 1.602), (1, 1.606)],
          art=art_jog(.0085, .0038, .0026, cuts=[[(-.55, 1), (-.55, -.1), (-.48, -.4), (-.48, -1)], [(.55, 1), (.55, -.1), (.48, -.4), (.48, -1)]]))
    plate(M, K, (1.505, 1.625), (92, 268), .000, .009, "enamel", CH, bev=.0032, step=.024, lip=.010, back=True,
          T1=[(0, 1.606), (.22, 1.622), (.36, 1.630), (.44, 1.618), (.56, 1.618), (.64, 1.630), (.78, 1.622), (1, 1.606)], art=art_jog(.009, .004, .0030, slots=[(0, .1, .030, .018, 3, 0)]))
    # pectorals: broad upper slab over a stepped lower slab
    plate(M, PC, (1.300, 1.385), (8, 84), .005, .010, "enamel", CH, bev=.0036, step=.026, lip=.012, mirror=True,
          T0=[(0, 1.312), (.18, 1.296), (.52, 1.300), (.64, 1.314), (1, 1.334)], U0=[(0, 11), (1, 8)], U1=[(0, 74), (.4, 86), (1, 86)], art=art_jog(.0090, .0042, .0030, cuts=[[(-.30, -1), (-.30, 1)], [(.42, -1), (.55, 1)]], slots=[(.06, -.34, .034, .012, 3, 0)]))
    plate(M, PC, (1.352, 1.500), (8, 80), .008, .012, "enamel", CH, bev=.0042, step=.026, lip=.012, mirror=True, sided=True,
          T0=[(0, 1.372), (.22, 1.346), (.60, 1.352), (.72, 1.368), (1, 1.384)], T1=[(0, 1.490), (.55, 1.502), (1, 1.468)], U1=[(0, 78), (.20, 84), (.48, 80), (.60, 70), (.8, 61), (1, 46)],
          art=lambda d: (art_jog(.0125, .0050, .0036, cuts=[[(-.52, -1), (-.52, .30), (-.34, .52), (1, .52)], [(-1, -.18), (-.52, -.18)]], accent=((-.74, -1), (-.74, 1), .0050))(d),
                         d.text("STRIDER", .235 * d.w, .185 * d.t, .0092) if d.side < 0 else emblem(d, .20 * d.w, .19 * d.t, .0125)))
    plate(M, PC, (1.470, 1.532), (13, 58), .0200, .0075, "gun", CH, bev=.0028, step=.022, lip=.008, mirror=True,
          T0=[(0, 1.460), (.30, 1.462), (.42, 1.476), (1, 1.488)], U1=[(0, 52), (1, 60)], art=art_jog(.0065, .003, .0028, slots=[(.30, .05, .022, .012, 3, 0)], cuts=[[(-.25, 1), (-.25, -1)]]))
    # cooling block set into each pectoral
    plate(M, PC, (1.366, 1.428), (30, 68), .0195, .0055, "gun", CH, bev=.0022, step=.020, lip=.004, mirror=True,
          T0=[(0, 1.384), (.25, 1.366), (.85, 1.366), (1, 1.378)], T1=[(0, 1.420), (.55, 1.430), (.65, 1.422), (1, 1.410)],
          art=art_jog(.0055, .0026, .0024, sink=[(0, 0, .30, .34, 0, .0018)], slots=[(0, 0, .034, .028, 4, 0)]))
    # sternum with reactor light
    plate(M, PC, (1.286, 1.515), (-9, 9), .017, .013, "gun", CH, bev=.0032, step=.020, lip=.008,
          U0=[(0, -3), (.12, -7), (.30, -8), (.36, -6), (.58, -6), (.72, -12), (.94, -13), (1, -9)], U1=[(0, 3), (.12, 7), (.30, 8), (.36, 6), (.58, 6), (.72, 12), (.94, 13), (1, 9)],
          h=lambda a, b: .006 * (1 - abs(2 * b - 1)),
          art=art_jog(.0055, .0028, .0024, glow=[(0, -.18, .012, .0026), (0, -.26, .012, .0026), (0, -.34, .012, .0026)], cuts=[[(-1, .12), (-.4, .12), (0, .04), (.4, .12), (1, .12)]]))
    p, x, y, n = on(PC, 1.462, 0, .031)
    lathe(M, [(.0235, 0), (.0235, .006), (.0195, .010), (.0145, .010), (.0145, .0055)], p, n, "dark", CH, 6)
    lathe(M, [(.0140, .003), (.0140, .0070), (.006, .0088)], p, n, "light", CH, 6, wear=False)
    # ribs
    plate(M, C, (1.205, 1.312), (7, 86), -.001, .009, "gun", AB, bev=.0030, step=.026, lip=.010, mirror=True,
          T0=[(0, 1.242), (.26, 1.210), (.62, 1.202), (.72, 1.218), (1, 1.236)], U0=[(0, 14), (1, 6)], U1=[(0, 74), (.4, 90), (1, 88)],
          art=art_jog(.0085, .0038, .0030, cuts=[[(-.42, 1), (-.42, .1), (-.60, -.25), (-.60, -1)], [(-.42, .1), (1, .1)], [(-.52, -.35), (1, -.35)]], weld=[[(.15, .1), (.15, -.35)]]))
    # belly lames
    for k in range(-1, 4):
        z = 1.050 + k * .042
        w = 47 - 3 * max(k, 0) - (8 if k < 0 else 0)
        plate(M, T, (z, z + .053), (-w, w), .006 + .0024 * k, .0068, "enamel" if k == 3 else "dark", LO if k < 2 else AB, bev=.0024, step=.024, lip=.006,
              T0=[(0, z + .012), (.24, z + .004), (.36, z + .010), (.5, z - .002), (.64, z + .010), (.76, z + .004), (1, z + .012)], T1=lambda b, z=z: z + .053 + .010 * abs(2 * b - 1) ** 1.5,
              h=lambda a, b: .007 * (1 - abs(2 * b - 1)) ** 1.5, art=art_jog(.0060, .0030, .0024 if k == 3 else 0, cuts=[[(-.40, -1), (-.32, 1)], [(.40, -1), (.32, 1)]], slots=[(-.66, .1, .016, .010, 3, 0), (.66, .1, .016, .010, 3, 0)] if k == 2 else ()))
    for z in (1.112, 1.168):
        surf_strap(M, T, [(z, 46), (z + .004, 90), (z, 137)], .004, .022, .0036, "leather", LO, n=9, mirror=True)
        fr = on(T, z + .003, 80, .0085)
        buckle(M, fr, .026, .030, LO, True)
    # life-support hoses from the pack round to the ribs
    for dz in (0, .022):
        a = C.P(1.300 - dz, 122) + C.N(1.300 - dz, 122) * .020
        tube(M, [vec(.082, .185, 1.335 - dz), a + vec(.012, .022, 0), C.P(1.275 - dz, 96) + C.N(1.275 - dz, 96) * .021, C.P(1.262 - dz, 76) + C.N(1.262 - dz, 76) * .013],
             .0070, "hose", "x", 8, 12, mirror=True, weights=lambda f: {CH: 1 - f, AB: f})
    # back
    plate(M, C, (1.300, 1.505), (102, 171), .004, .011, "enamel", CH, bev=.0040, step=.030, lip=.012, mirror=True,
          U0=[(0, 112), (.4, 100), (.8, 118), (1, 132)], T0=[(0, 1.33), (1, 1.29)], h=lambda a, b: .008 * math.sin(math.pi * a) * math.sin(math.pi * b),
          art=art_jog(.0115, .005, .0034, cuts=[[(-1, .2), (.1, .2), (.35, -.1), (1, -.1)]]))
    plate(M, C, (1.165, 1.312), (112, 248), .001, .009, "gun", AB, bev=.0030, step=.030, lip=.010, T0=[(0, 1.180), (.3, 1.160), (.4, 1.148), (.6, 1.148), (.7, 1.160), (1, 1.180)],
          U0=[(0, 124), (1, 106)], U1=[(0, 236), (1, 254)], art=art_jog(.009, .004, .0030, slots=[(-.5, 0, .034, .024, 4, 0), (.5, 0, .034, .024, 4, 0)], cuts=[[(-.2, 1), (-.2, -1)], [(.2, 1), (.2, -1)]]))
    for k in range(4):
        z = 1.040 + k * .032
        plate(M, T, (z, z + .040), (161, 199), .008, .009, "dark", LO, bev=.0026, step=.020, lip=.006, h=lambda a, b: .007 * (1 - abs(2 * b - 1)), art=art_jog(0, .0028, 0))
    backpack(M, S, CH)
    M.density = 1.0


def buckle(M, fr, w, h_, bone, mirror=False):
    """Square frame buckle with a centre bar."""
    o, x, y, n = fr
    t = .0042
    for dx, dy, a, b in ((0, h_ / 2 - t / 2, w, t), (0, -h_ / 2 + t / 2, w, t), (w / 2 - t / 2, 0, t, h_), (-w / 2 + t / 2, 0, t, h_), (0, 0, t * .8, h_)):
        box(M, (o + x * dx + y * dy, x, y, n), (a, b, .0048), "brass", bone, .0012, 1, mirror=mirror)


def backpack(M, S, CH):
    X, Y, Z = vec(1, 0, 0), vec(0, 0, 1), vec(0, 1, 0)
    o = vec(0, .142, 1.385)
    plate(M, Flat((o, X, Y, Z)), (-.105, .108), (-.076, .076), 0, .062, "gun", CH, bev=.009, step=.035, lip=.01,
          U0=[(0, -.058), (.12, -.076), (.85, -.076), (1, -.060)], U1=[(0, .058), (.12, .076), (.85, .076), (1, .060)], art=art_jog(.012, .0045, .0034, rivet=.018))
    plate(M, Flat((o + Z * .062, X, Y, Z)), (-.080, .070), (-.050, .050), 0, .016, "enamel", CH, bev=.0045, step=.03, lip=.006,
          U0=[(0, -.036), (.18, -.050), (1, -.044)], U1=[(0, .036), (.18, .050), (1, .044)],
          art=art_jog(.0075, .0035, .0028, slots=[(0, -.42, .058, .046, 6, 0)], glow=[(0, .52, .040, .0040)], text=[("AIR 2", 0, .22, .0095, 0)]))
    c = vec(.100, .172, 1.285)
    lathe(M, [(.014, -.012), (.023, 0), (.028, .012), (.028, .060), (.0250, .064), (.0250, .072), (.028, .076), (.028, .150), (.022, .164), (.012, .170), (.012, .184), (.007, .186)],
          c, (0, 0, 1), "enamel", CH, 16, True)
    tube(M, [c + vec(0, 0, .186), c + vec(-.002, .004, .206), c + vec(-.030, .008, .212), c + vec(-.052, .004, .196)], .006, "hose", CH, 7, 9, mirror=True, caps=(False, False))
    for z in (.032, .112):
        lathe(M, [(.0300, z), (.0300, z + .013)], c, (0, 0, 1), "dark", CH, 16, True, caps=(False, False))


def pouch(M, fr, w, h_, d, bone, kind="soft", mirror=False):
    """Belt pouch: moulded body, stitched flap, strap and stud."""
    o, x, y, n = fr
    o = o - y * h_ * .12
    mat = "leather" if kind == "soft" else "dark"
    back = o - n * d / 2
    body = art_leather if kind == "soft" else art_jog(.0045, .002, 0, slots=[(0, -.45, w * .5, .014, 3, 0)])
    plate(M, Flat((back, x, y, n), 1.6 if kind == "soft" else 0), (-h_ / 2, h_ / 2), (-w / 2, w / 2), 0, d, mat, bone, bev=min(.0065, d * .3), step=.030, lip=.004, mirror=mirror,
          U0=[(0, -w * .43), (.2, -w * .5), (1, -w * .48)], U1=[(0, w * .43), (.2, w * .5), (1, w * .48)], h=lambda a, b: d * .10 * math.sin(math.pi * a) * math.sin(math.pi * b), art=body)
    plate(M, Flat((back + n * d * .99, x, y, n), 1.6 if kind == "soft" else 0), (-h_ * .06, h_ / 2 + .003), (-w * .53, w * .53), 0, .0042, mat, bone, bev=.0016, step=.030, lip=.003, mirror=mirror,
          T0=[(0, h_ * .02), (.28, -h_ * .06), (.5, -h_ * .14), (.72, -h_ * .06), (1, h_ * .02)], h=lambda a, b: d * .09 * math.sin(math.pi * b), art=body if kind == "soft" else art_jog(.0045, .002, .0020))
    plate(M, Flat((o + y * (h_ / 2 + .0005), x, -n, y)), (-d * .52, d * .52), (-w * .52, w * .52), 0, .0040, mat, bone, bev=.0016, step=.04, lip=.003, mirror=mirror)
    s = back + n * (d + .0065) - y * h_ * .02
    plate(M, Flat((s, x, y, n)), (-h_ * .24, h_ * .26), (-w * .11, w * .11), 0, .0028, "leather", bone, bev=.0010, step=.04, lip=.002, mirror=mirror,
          T0=[(0, -h_ * .20), (.5, -h_ * .25), (1, -h_ * .20)], art=art_strap if w > .05 else art_leather)
    lathe(M, [(.0050, .0015), (.0050, .0040), (.0035, .0052)], s - y * h_ * .12, n, "brass", bone, 8, mirror, wear=False)


def pelvis_kit(M, S):
    T, PE = S["torso"], "DEF-spine"
    k = 41
    pts = [T.P(1.012, 360 * i / (k - 1)) + T.N(1.012, 360 * i / (k - 1)) * .004 for i in range(k)]
    nr = [unit(T.N(1.012, 360 * i / (k - 1)) * vec(1, 1, 0)) for i in range(k)]
    strap(M, pts, nr, .044, .0055, "leather", PE, k)
    fr = on(T, 1.012, 0, .008)
    plate(M, Flat(fr), (-.030, .030), (-.038, .038), 0, .010, "gun", PE, bev=.003, step=.03, lip=.005, U0=[(0, -.028), (.25, -.038), (.75, -.038), (1, -.028)], U1=[(0, .028), (.25, .038), (.75, .038), (1, .028)], art=art_jog(.0045, .0022, .0022))
    plate(M, Flat((fr[0] + fr[3] * .010, *fr[1:])), (-.017, .017), (-.020, .020), 0, .004, "brass", PE, bev=.0015, step=.03, lip=.003, art=lambda d: emblem(d, 0, -.001, .0115, "cut"))
    rows = ((36, .044, .062, .026, "soft"), (66, .050, .074, .032, "hard"), (102, .050, .068, .030, "soft"), (-36, .044, .062, .026, "soft"), (-70, .064, .084, .036, "soft"), (-112, .040, .058, .028, "hard"), (180, .112, .060, .036, "soft"))
    for u, w, h_, d, kd in rows:
        pouch(M, on(T, 1.000, u, .012 + d / 2), w, h_, d, PE, kd)
    for u in (51, 85, -53, -92):
        fr = on(T, 1.012, u, .009)
        plate(M, Flat(fr), (-.026, .026), (-.0055, .0055), 0, .0045, "brass", PE, bev=.0014, step=.04, lip=.002)
    # two spare air cells on the left hip
    for i in range(2):
        q = on(T, 1.000, 126 + 13 * i, .026)
        lathe(M, [(.008, -.040), (.012, -.036), (.012, .026), (.009, .031), (.006, .032), (.006, .040)], q[0], (0, 0, 1), "enamel" if i else "gun", PE, 12)
    # groin and seat guards
    plate(M, T, (.918, .990), (-19, 19), .012, .008, "gun", PE, bev=.0030, step=.020, lip=.008, U0=[(0, -6), (.40, -16), (1, -20)], U1=[(0, 6), (.40, 16), (1, 20)], h=lambda a, b: .009 * (1 - abs(2 * b - 1)),
          art=art_jog(.0075, .0035, .0026, cuts=[[(-1, .35), (-.4, .35), (0, .05), (.4, .35), (1, .35)]]))
    plate(M, T, (.912, .990), (146, 214), .010, .009, "gun", PE, bev=.0030, step=.024, lip=.008, U0=[(0, 160), (1, 146)], U1=[(0, 200), (1, 214)], art=art_jog(.008, .0035, .0028))
    # layered hip plates
    hip = Limb([(.990, (.082, .004, .990), .102, .110, .120, 2.2), (.90, (.102, 0, .90), .106, .114, .116, 2.2), (.80, (.112, -.004, .80), .106, .108, .108, 2.2), (.72, (.114, -.004, .72), .104, .106, .104, 2.2)][::-1])
    plate(M, hip, (.745, .915), (52, 130), .002, .008, "gun", "DEF-thigh.L", bev=.0030, step=.028, lip=.010, mirror=True, back=True,
          T0=[(0, .800), (.28, .756), (.40, .744), (.60, .744), (.72, .756), (1, .790)], art=art_jog(.0085, .0038, .0030, slots=[(0, -.52, .030, .016, 3, 0)]))
    plate(M, hip, (.846, .988), (44, 138), .012, .011, "enamel", "DEF-thigh.L", bev=.0038, step=.028, lip=.010, mirror=True, back=True, sided=True,
          T0=[(0, .894), (.20, .884), (.32, .852), (.68, .846), (.80, .878), (1, .890)], h=lambda a, b: .005 * math.sin(math.pi * b),
          art=lambda d: (art_jog(.0110, .0050, .0034, accent=((-.2, -1), (.12, 1), .0062), cuts=[[(.45, 1), (.45, .2), (.62, -.05), (1, -.05)]])(d), d.text("CR-07" if d.side < 0 else "E.C.", -.27 * d.w, .10 * d.t, .0115)))


def pauldron(M, side):
    """side 'R': tall three-shell guard. side 'L': slimmer, lives under the cape."""
    big = side == "R"
    mir = "R" if big else False
    c = SH + vec(.010, -.004, -.004)
    UB = "DEF-upper_arm.L"
    k = 1.0 if big else .93
    P = Ball(c, (.112 * k, .108 * k, .100 * k), n=2.35)
    kw = dict(lip=.012, mirror=mir, back=True)
    plate(M, P, (-4, 106), (-58, 58), .002, .012, "enamel", UB, bev=.0045, step=.028, **kw,
          U0=[(0, -40), (.10, -52), (.24, -60), (.55, -58), (.64, -50), (1, -28)], U1=[(0, 40), (.10, 52), (.24, 60), (.55, 58), (.64, 50), (1, 28)],
          h=lambda a, b: .008 * bump(b, .5, .10) * smooth(.1, .4, a) + .003 * math.sin(math.pi * a),
          art=lambda d: (art_jog(.0130, .0055, .0038, cuts=[[(-1, -.18), (-.55, -.18), (-.38, .02), (.38, .02), (.55, -.18), (1, -.18)]])(d),
                         d.text("07", .27 * d.w, -.29 * d.t, .024, 0) if big else None,
                         d.stripes(np.maximum(d.box(-.27 * d.w, -.29 * d.t, .046, .015), .015 - d.rim), .0092, "decal") if big else None))
    plate(M, P, (-26, 12), (-54, 54), -.004, .009, "gun", UB, bev=.0032, step=.028, **kw, U0=[(0, -34), (.4, -50), (1, -56)], U1=[(0, 34), (.4, 50), (1, 56)], art=art_jog(.0075, .0036, .0028, slots=[(-.55, 0, .022, .014, 3, 0), (.55, 0, .022, .014, 3, 0)]))
    plate(M, P, (-50, -18), (-46, 46), -.011, .008, "dark", UB, bev=.0030, step=.028, **kw, U0=[(0, -24), (.5, -42), (1, -48)], U1=[(0, 24), (.5, 42), (1, 48)], art=art_jog(.007, .0032, 0))
    plate(M, Ball(c, (.090 * k, .092 * k, .082 * k), n=2.2), (-20, 116), (-52, 52), 0, .014, "dark", UB, bev=.0045, step=.040, lip=.004, mirror=mir, U0=[(0, -36), (.5, -54), (1, -40)], U1=[(0, 36), (.5, 54), (1, 40)], art=art_knurl(.0060))
    if not big:
        return
    # over-plate with the Strider mark, standing off on spacers
    plate(M, P, (22, 78), (-27, 27), .0200, .0070, "blue", UB, bev=.0026, step=.022, lip=.006, mirror=mir, sided=True,
          U0=[(0, -10), (.18, -23), (.60, -28), (.72, -20), (1, -16)], U1=[(0, 10), (.18, 23), (.60, 28), (.72, 20), (1, 16)], art=art_jog(.0055, .0026, .0024, mark=(0, -.10, .0175)))
    # raised guard ridge toward the neck
    plate(M, P, (80, 103), (-36, 36), .0130, .009, "gun", UB, bev=.0030, step=.024, lip=.008, mirror=mir, back=True, U0=[(0, -46), (1, -34)], U1=[(0, 46), (1, 34)], art=art_jog(.0055, .0030, .0024, slots=[(0, 0, .030, .010, 3, 90)]))


def arms(M, S):
    A, G = S["arm"], S["gaunt"]
    UB, FB = "DEF-upper_arm.L", "DEF-forearm.L"
    pauldron(M, "R")
    pauldron(M, "L")
    # upper arm
    plate(M, A, (.105, .240), (14, 172), .004, .009, "gun", UB, bev=.0030, step=.026, lip=.008, mirror=True, T1=[(0, .206), (.25, .214), (.36, .240), (.64, .240), (.75, .214), (1, .206)], U0=[(0, 26), (1, 14)], U1=[(0, 160), (1, 172)],
          art=art_jog(.0085, .0038, .0030, sink=[(0, .05, .24, .36, 0, .0015)], slots=[(0, .05, .026, .034, 4, 0)], cuts=[[(-.55, -1), (-.55, 1)], [(.55, -1), (.55, 1)]]))
    for t in (.146, .188):
        surf_strap(M, A, [(t, 172 + 14 * i) for i in range(15)], .003, .019, .0036, "leather", UB, n=11, mirror=True)
    buckle(M, on(A, .167, 318, .006, up=-HAND), .030, .026, UB, True)
    # elbow cop
    e = vec(*arm_c(L_UP)) + vec(0, .004, 0)
    ax = unit(WR - SH)
    out = unit(vec(A45 * .55, .80, A45 * .55))
    E = Ball(e, (.070, .064, .062), out=tuple(out), up=tuple(-ax), side=tuple(np.cross(out, -ax)))
    plate(M, E, (-50, 50), (-60, 60), -.004, .009, "enamel", FB, bev=.0030, step=.022, lip=.008, mirror=True, back=True,
          U0=[(0, -26), (.28, -46), (.40, -60), (.60, -60), (.72, -46), (1, -26)], U1=[(0, 26), (.28, 46), (.40, 60), (.60, 60), (.72, 46), (1, 26)],
          h=lambda a, b: .011 * bump(b, .5, .13) * math.sin(math.pi * a), art=art_jog(.0085, .0038, .0034))
    # gauntlet: outer shell, inner shell, cuff ring, raised spine
    F0, F1 = L_UP + .052, L_ARM - .010
    plate(M, G, (F0, F1), (2, 178), .000, .010, "enamel", FB, bev=.0036, step=.026, lip=.010, mirror=True, sided=True,
          T0=[(0, F0 + .010), (.24, F0), (.34, F0 - .010), (.66, F0 - .010), (.76, F0), (1, F0 + .010)], T1=[(0, F1 - .006), (.3, F1), (.7, F1), (1, F1 - .006)],
          art=lambda d: (art_jog(.0100, .0045, .0032, cuts=[[(-1, .30), (-.62, .30), (-.48, .10), (-.48, -1)], [(1, .30), (.62, .30), (.48, .10), (.48, -1)]])(d),
                         d.text("LIFT" if d.side > 0 else "NO STEP", .335 * d.w, -.10 * d.t, .0072, 180)))
    plate(M, G, (F0 + .006, F1), (182, 358), -.002, .009, "gun", FB, bev=.0030, step=.028, lip=.010, mirror=True, art=art_jog(.009, .004, .0030, slots=[(0, -.1, .030, .040, 5, 0)]))
    plate(M, G, (F0 + .004, F1 - .026), (56, 124), .0095, .008, "gun", FB, bev=.0026, step=.022, lip=.005, mirror=True,
          U0=[(0, 76), (.16, 56), (.55, 56), (.65, 64), (1, 66)], U1=[(0, 104), (.16, 124), (.55, 124), (.65, 116), (1, 114)], h=lambda a, b: .004 * (1 - abs(2 * b - 1)),
          art=art_jog(.0055, .0028, .0026, sink=[(0, .06, .27, .28, 0, .0020)], glow=[(0, -.06, .016, .0036), (0, .06, .016, .0036), (0, .18, .016, .0036)]))
    # elbow-side fin on the gauntlet
    plate(M, G, (F0 + .008, F0 + .100), (128, 160), .0085, .010, "dark", FB, bev=.0026, step=.026, lip=.005, mirror=True, U0=[(0, 134), (.3, 128), (1, 140)], U1=[(0, 154), (.3, 160), (1, 150)], art=art_jog(.0045, .0024, .0022))
    for a, off in ((F1 - .024, .0098),):
        plate(M, G, (a, a + .014), (4, 176), off, .0045, "dark", FB, bev=.0015, step=.034, lip=.003, mirror=True, art=art_jog(0, .0018, 0, rivet=.026))


def legs(M, S):
    L, Gv = S["leg"], S["greave"]
    TH, SHN = "DEF-thigh.L", "DEF-shin.L"
    plate(M, L, (.566, .632), (-58, 58), .003, .009, "gun", TH, bev=.0030, step=.024, lip=.010, mirror=True,
          T0=[(0, .590), (.3, .576), (.42, .562), (.58, .562), (.7, .576), (1, .590)], U0=[(0, -40), (1, -60)], U1=[(0, 40), (1, 60)], art=art_jog(.0070, .0034, .0026, slots=[(0, .1, .026, .012, 3, 0)]))
    plate(M, L, (.600, .690), (-58, 66), .0040, .0105, "enamel", TH, bev=.0034, step=.028, lip=.012, mirror=True,
          T0=[(0, .652), (.22, .622), (.36, .602), (.62, .602), (.76, .622), (1, .648)], U0=[(0, -46), (.5, -60), (1, -60)], U1=[(0, 52), (.5, 68), (1, 68)], h=lambda a, b: .006 * (1 - abs(2 * b - 1)) ** 1.6,
          art=art_jog(.0100, .0045, .0032, cuts=[[(-.34, -1), (-.34, 1)], [(.34, -1), (.34, 1)]], rivet=0))
    plate(M, L, (.664, .866), (-62, 68), .0110, .012, "enamel", TH, bev=.0042, step=.030, lip=.012, mirror=True, sided=True,
          T0=[(0, .706), (.18, .690), (.30, .664), (.44, .664), (.52, .676), (.70, .676), (.82, .694), (1, .706)], T1=[(0, .776), (.24, .822), (.36, .826), (.46, .852), (.62, .866), (1, .874)],
          U0=[(0, -56), (.30, -64), (.55, -62), (.66, -54), (1, -48)], U1=[(0, 64), (.3, 70), (1, 68)], h=lambda a, b: .008 * (1 - abs(2 * b - 1)) ** 1.6,
          art=lambda d: (art_jog(.0125, .0052, .0038, cuts=[[(-1, .02), (-.56, .02), (-.40, -.16), (-.40, -1)], [(-.56, .02), (-.36, .30), (-.36, 1)], [(-.40, -.52), (.02, -.52)]], accent=((-.40, .14), (1, .14), .0070))(d),
                         d.text("07" if d.side < 0 else "E.C.", -.245 * d.w, -.12 * d.t, .016 if d.side < 0 else .009),
                         d.stripes(np.maximum(d.box(-.08 * d.w, -.36 * d.t, .11 * d.w, .012), .0145 - d.rim), .0080, "decal") if d.side > 0 else None))
    plate(M, L, (.684, .822), (16, 58), .0240, .0065, "gun", TH, bev=.0024, step=.026, lip=.005, mirror=True, U0=[(0, 28), (.18, 16), (.62, 16), (.72, 23), (1, 24)], U1=[(0, 46), (.18, 58), (.80, 58), (1, 48)],
          art=art_jog(.0060, .0028, .0028, sink=[(0, -.10, .24, .32, 0, .0018)], slots=[(0, -.10, .024, .050, 6, 0)], glow=[(0, .62, .016, .0030)]))
    plate(M, L, (.625, .805), (76, 132), .004, .009, "gun", TH, bev=.0032, step=.030, lip=.010, mirror=True, T0=[(0, .636), (.5, .624), (1, .670)], T1=[(0, .800), (.6, .806), (1, .780)], art=art_jog(.009, .004, .0030, cuts=[[(-1, .1), (0, .1), (.3, -.1), (1, -.1)]]))
    for z in (.690, .765):
        surf_strap(M, L, [(z, 130 + 13.5 * i) for i in range(14)], .003, .024, .0038, "leather", TH, n=12, mirror=True)
        buckle(M, on(L, z, 222, .006), .026, .032, TH, True)
    q = on(L, .715, 100, .032)
    q = tuple(np.asarray(v) * vec(-1, 1, 1) for v in q)
    pouch(M, (q[0], -q[1], q[2], q[3]), .062, .098, .034, "DEF-thigh.R")
    # knee
    Kn = Ball(vec(.115, .002, .505), (.080, .082, .072), out=(0, -1, 0), up=(0, 0, 1), side=(1, 0, 0), n=2.3)
    plate(M, Kn, (-54, 52), (-62, 62), .002, .011, "gun", SHN, bev=.0036, step=.024, lip=.010, mirror=True, back=True,
          U0=[(0, -24), (.24, -44), (.36, -62), (.60, -62), (.72, -48), (1, -30)], U1=[(0, 24), (.24, 44), (.36, 62), (.60, 62), (.72, 48), (1, 30)], h=lambda a, b: .008 * bump(b, .5, .13) * math.sin(math.pi * a),
          art=art_jog(.0085, .0038, .0032))
    plate(M, Kn, (-26, 38), (-30, 30), .0165, .0075, "enamel", SHN, bev=.0026, step=.020, lip=.005, mirror=True, U0=[(0, -8), (.45, -30), (.70, -30), (1, -16)], U1=[(0, 8), (.45, 30), (.70, 30), (1, 16)],
          h=lambda a, b: .009 * (1 - abs(2 * b - 1)), art=art_jog(.0065, .0032, .0026, cuts=[[(-1, .22), (-.35, .22), (0, .02), (.35, .22), (1, .22)]]))
    for u in (90, 270):
        p, x, y, n = on(L, .505, u, .004)
        lathe(M, [(.027, 0), (.027, .008), (.022, .012), (.014, .012), (.012, .017), (.004, .018)], p, n, "dark", SHN, 18, True)
    # greave: front shell with keel, side fins, calf shell
    plate(M, Gv, (.150, .470), (-72, 72), .000, .011, "enamel", SHN, bev=.0042, step=.030, lip=.012, mirror=True, sided=True,
          T0=[(0, .150), (.28, .160), (.40, .184), (.60, .184), (.72, .160), (1, .150)], T1=[(0, .412), (.22, .426), (.36, .458), (.64, .458), (.78, .426), (1, .412)],
          U0=[(0, -84), (.35, -78), (.8, -70), (1, -60)], U1=[(0, 84), (.35, 78), (.8, 70), (1, 60)], h=lambda a, b: .012 * (1 - abs(2 * b - 1)) ** 2,
          art=lambda d: (art_jog(.0120, .0052, .0036, cuts=[[(-.30, 1), (-.30, .52), (-.16, .36), (-.16, -.30), (-.34, -.52), (-1, -.52)], [(.30, 1), (.30, .52), (.16, .36), (.16, -.30), (.34, -.52), (1, -.52)]])(d),
                         d.stripes(np.maximum(np.abs(d.y + .325 * d.t) - .0085, np.maximum(.115 * d.w - np.abs(d.x), .0135 - d.rim)), .0100, "accent")))
    for u0, u1, sg in ((34, 72, 1), (-72, -34, -1)):
        plate(M, Gv, (.215, .418), (u0, u1), .0115, .0065, "gun", SHN, bev=.0026, step=.028, lip=.005, mirror=True,
              T0=[(0, .222), (.5, .214), (1, .236)][::sg] if sg > 0 else [(0, .236), (.5, .214), (1, .222)], T1=[(0, .404), (.35, .404), (.5, .418), (1, .418)] if sg > 0 else [(0, .418), (.5, .418), (.65, .404), (1, .404)],
              art=art_jog(.0062, .0030, .0028, sink=[(0, -.12, .22, .34, 0, .0018)], slots=[(0, -.12, .020, .060, 7, 0)]))
    plate(M, Gv, (.170, .440), (100, 260), -.002, .010, "gun", SHN, bev=.0034, step=.032, lip=.010, mirror=True, U0=[(0, 110), (.6, 98), (1, 104)], U1=[(0, 250), (.6, 262), (1, 256)],
          T1=[(0, .405), (.30, .418), (.42, .440), (.58, .440), (.70, .418), (1, .405)], art=art_jog(.010, .0045, .0032, cuts=[[(-.16, 1), (-.16, -1)], [(.16, 1), (.16, -1)]], slots=[(-.55, .30, .026, .030, 4, 0), (.55, .30, .026, .030, 4, 0)], text=[("CR-07", -.52, -.35, .010, 0)]))
    for z in (.225, .350):
        for u0 in (74, 250):
            surf_strap(M, Gv, [(z, u0 + 9 * i) for i in range(5)], .005, .018, .0036, "leather", SHN, n=6, mirror=True)


def boots(M, S, mats):
    L, Ft = S["leg"], S["foot"]
    SHN, FT, TO = "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
    B = Mesh()
    grid_tube(B, loft(Ft, -.092, .202, 26, 26), "glove", "x")
    ank = Limb([(.055, (.127, .030, .055), .036, .045, .042, 2.2), (.10, (.126, .016, .100), .043, .050, .050, 2.2), (.15, (.125, .012, .150), .046, .049, .052, 2.1), (.225, (.124, .013, .225), .055, .053, .062, 2.1)])
    grid_tube(B, loft(ank, .055, .225, 14, 26), "glove", "x")
    ob = fuse(B, mats, .0085, 3)
    heel = (vec(.126, .014, .105), vec(.131, -.100, .034))
    absorb(M, ob, "boot", bone_weights([(SHN, vec(.120, .008, .36), vec(.126, .014, .140)), (FT, *heel), (TO, vec(.131, -.112, .034), vec(.131, -.20, .034))], 7, .004), True)
    # shaft cuff and ankle straps
    for k, (z, w) in enumerate(((.112, .020), (.148, .020))):
        surf_strap(M, ank, [(z + .010 * math.cos(rad(a)), a) for a in range(-180, 181, 24)], .003, w, .0042, "leather", FT if k == 0 else SHN, n=17, mirror=True)
        buckle(M, on(ank, z + .004, 62, .0065), .024, .027, FT if k == 0 else SHN, True)
    # tongue and side guards close the gap under the greave
    plate(M, ank, (.098, .205), (-44, 44), .0065, .0080, "gun", SHN, bev=.0026, step=.022, lip=.006, mirror=True, T0=[(0, .118), (.30, .104), (.5, .094), (.70, .104), (1, .118)], U0=[(0, -30), (.4, -46), (1, -40)], U1=[(0, 30), (.4, 46), (1, 40)],
          h=lambda a, b: .006 * (1 - abs(2 * b - 1)), art=art_jog(.0065, .0032, .0026, cuts=[[(-.3, 1), (-.3, -1)], [(.3, 1), (.3, -1)]], slots=[(0, -.1, .016, .022, 4, 0)]))
    for u in (90, 270):
        plate(M, ank, (.070, .170), (u - 34, u + 34), .0065, .0080, "enamel", FT, bev=.0026, step=.022, lip=.006, mirror=True, U0=[(0, u - 34), (.45, u - 30), (.60, u - 18), (1, u - 14)], U1=[(0, u + 34), (.45, u + 30), (.60, u + 18), (1, u + 14)],
              art=art_jog(.0065, .0032, .0024, cuts=[[(-1, -.05), (1, -.05)]]))
        p, x, y, n = on(ank, .098, u, .0145)
        lathe(M, [(.0165, 0), (.0165, .005), (.013, .008), (.008, .008), (.006, .011), (.003, .0115)], p, n, "dark", FT, 14, True)
    # toe cap with bumper, instep lames, outer rail, heel counter
    plate(M, Ft, (.112, .197), (-100, 100), .000, .0085, "gun", TO, bev=.0030, step=.020, lip=.008, mirror=True, T0=[(0, .100), (.26, .112), (.38, .126), (.62, .126), (.74, .112), (1, .100)], T1=.191,
          art=art_jog(.0070, .0034, .0026, cuts=[[(-.30, -1), (-.30, 1)], [(.30, -1), (.30, 1)], [(-.30, .05), (.30, .05)]]))
    for k in range(4):
        a = -.006 + k * .031
        w = 58 + 5 * k
        plate(M, Ft, (a, a + .042), (-w, w), .0068 - .0012 * k, .0070, "enamel" if k in (0, 2) else "dark", FT, bev=.0022, step=.022, lip=.006, mirror=True,
              T0=[(0, a - .010), (.30, a), (.5, a + .004), (.70, a), (1, a - .010)], T1=[(0, a + .026), (.30, a + .034), (.42, a + .044), (.58, a + .044), (.70, a + .034), (1, a + .026)], h=lambda a, b: .004 * (1 - abs(2 * b - 1)),
              art=art_jog(.0055, .0028, .0022, cuts=[[(-.32, -1), (-.32, 1)], [(.32, -1), (.32, 1)]]))
    plate(M, Ft, (-.086, -.012), (-112, 112), .001, .009, "gun", FT, bev=.0028, step=.022, lip=.006, mirror=True, U0=[(0, -98), (.4, -112), (1, -130)], U1=[(0, 98), (.4, 112), (1, 130)], T0=-.080,
          art=art_jog(.0070, .0034, .0026, cuts=[[(-.4, -1), (-.4, 1)], [(.4, -1), (.4, 1)]], slots=[(0, -.1, .024, .018, 4, 0)]))
    sole(M, FT, TO)


def sole(M, FT, TO):
    prof = [(-.098, .020), (-.082, .041), (-.035, .047), (.020, .044), (.08, .051), (.13, .053), (.172, .046), (.200, .030), (.212, .013)]
    n = 24
    ts = [p[0] for p in prof]
    W = lambda t: hermite(ts, [p[1] for p in prof], t)
    cx = lambda t: .128 + .004 * float(smooth(0, .12, t))
    lift = lambda t: .016 * float(smooth(.12, .212, t)) + .004 * float(smooth(-.075, -.098, t))
    rings, ws = [], []
    for i in range(n):
        t = ts[0] + (ts[-1] - ts[0]) * (0.5 - 0.5 * math.cos(math.pi * i / (n - 1)))
        w = W(t)
        arch = .007 * bump(t, .025, .030)
        g = [(-w + .004, .012 + arch), (-w, .015 + arch), (-w, .021), (-w + .0022, .0225), (-w + .0022, .0255), (-w, .027), (-w + .001, .034), (-w + .006, .037),
             (w - .006, .037), (w - .001, .034), (w, .027), (w - .0022, .0255), (w - .0022, .0225), (w, .021), (w, .015 + arch), (w - .004, .012 + arch)]
        rings.append([vec(cx(t) + a, -t - .002, z + lift(t)) for a, z in g])
        q = float(smooth(.080, .125, t))
        ws.append({FT: 1 - q, TO: q})
    grid_tube(M, rings, "rubber", "x", (True, True), mirror=True, weights=ws)
    # chevron tread and heel block
    for i in range(9):
        t = -.080 + i * .032
        if -.012 < t < .050:
            continue
        w = W(t) - .004
        for s in (-1, 1):
            c = vec(cx(t) + s * w * .52, -t - .002, .0070 + lift(t))
            a = rad(16 * s)
            box(M, (c, vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0), vec(0, 0, 1)), (w * .86, .019, .014), "rubber", TO if t > .1 else FT, .0022, 1, mirror=True)


def bandolier(M, S):
    """Leather strap from left shoulder to right hip, riding on the chest plates."""
    C = S["chest"]
    f = [(1.518, 31, .031), (1.470, 22, .031), (1.410, 8, .032), (1.350, -10, .031), (1.290, -32, .024), (1.225, -52, .019), (1.150, -72, .018)]
    surf_strap(M, C, [q[:2] for q in f], [(i / 6, q[2]) for i, q in enumerate(f)], .036, .0045, "leather", "x", 26,
               weights=lambda k: {"DEF-spine.003": 1 - float(smooth(.5, .95, k)), "DEF-spine.001": float(smooth(.5, .95, k))})
    buckle(M, on(C, 1.378, -1, .0370, up=(-.55, 0, .83)), .034, .046, "DEF-spine.003")
    for k, u in enumerate((-20, -36)):
        pouch(M, on(C, 1.322 - k * .052, u, .039 - k * .003, up=(-.45, 0, .89)), .038, .050, .021, "DEF-spine.002")


# --------------------------------------------------------------------- cape ---
CAPE_LEN = [.30, .36, .44, .54, .68, .80, .86, .86, .82]


def cape_len(a):
    return hermite(range(len(CAPE_LEN)), CAPE_LEN, (len(CAPE_LEN) - 1) * a)


def cape_holes(x, h, a):
    """> 0 where the cloth is gone. x: metres across, h: metres up from the hem, a: 0-1 across."""
    r = np.random.default_rng(11)
    n = lambda f, p: np.sin(x * f + p)
    hem = .012 + .016 * np.abs(n(41, 0)) + .030 * np.abs(n(13, 1.1)) ** 2 + .006 * np.abs(n(173, .4)) + .004 * np.abs(n(420, 2))
    out = hem - h
    W = float(np.max(x) - np.min(x)) if np.ndim(x) else 1.0
    for _ in range(13):
        c, d, w = r.uniform(.05, .97), r.uniform(.05, .20), r.uniform(.006, .017)
        cx = -CAPE_W / 2 + c * CAPE_W + .010 * np.sin(h * 34 + c * 20)
        out = np.maximum(out, np.where(h < d, w * (1 - h / d) ** .8 - np.abs(x - cx) + .0010 * np.sin(h * 900), -1))
    for _ in range(5):
        cx, cy, q = r.uniform(-.40, .42) * CAPE_W, r.uniform(.10, .30), r.uniform(.005, .012)
        out = np.maximum(out, q * (1 + .22 * np.sin(np.arctan2(h - cy, x - cx) * 2 + cx * 90) + .10 * np.sin(np.arctan2(h - cy, x - cx) * 7)) - np.hypot((x - cx) * 2.1, h - cy))
    return out


CAPE_W = .74


def cape_art(d, hemdist, a):
    """Embroidered border, stitched hem, faded mark on the back, frayed threads."""
    H = hemdist
    top = -d.y
    for w in (.0045, .0105):
        d.stitch(np.abs(top - w), d.x, pitch=.006, r=.0007)
    band = lambda c, w: np.abs(H - c) - w
    for c in (.088, .124):
        d.paint("accent", band(c, .0016), .95, .0010)
        d.raise_(band(c, .0016), .0009, .0014)
    ph = (d.x / .036) % 1.0 - .5
    y = (H - .106) / .036
    dia = np.abs(np.abs(ph) + np.abs(y) - .30) - .050
    dot = np.abs(ph) + np.abs(y) - .10
    zig = np.abs(np.abs(((d.x / .036) % 1.0) - .5) * .8 - .27 + np.abs(y) * .0) - 9
    for q in (dia * .036, dot * .036):
        d.paint("accent", q, .95, .0010)
        d.raise_(q, .0009, .0014)
    side = np.minimum(d.x + CAPE_W / 2, CAPE_W / 2 - d.x)
    for c in (.012, .020):
        d.paint("accent", np.maximum(np.abs(side - c) - .0014, .124 - H), .9, .0010)
        d.raise_(np.maximum(np.abs(side - c) - .0014, .124 - H), .0008, .0014)
    e = Canvas.__new__(Canvas)
    e.x, e.y, e.m, e.rng = d.x, d.y, {}, d.rng
    emblem(e, .165, -.35, .080, "mark", 1.0)
    d.m["decal"] = e.m["mark"]
    holes = cape_holes(d.x, H, a)
    # loose vertical and horizontal threads bridging into the gaps
    thr = np.minimum(np.abs(((d.x + .0006 * np.sin(H * 700)) / .0042) % 1.0 - .5) * .0042 - .00045, np.abs((H / .0061) % 1.0 - .5) * .0061 - .00035)
    gone = np.where(holes > 0, np.where((thr < 0) & (holes < .0035 + .0045 * np.abs(np.sin(d.x * 731) * np.sin(H * 613))), 0.0, 1.0), 0.0)
    d.m["extra"] = gone.astype(np.float32)
    d.m["cut"] = (np.exp(-np.maximum(-holes, 0) / .0045) * .8).astype(np.float32)


def cape(body_parts, mats):
    """Half-cape over the left shoulder, draped by Blender's cloth solver."""
    sc = bpy.context.scene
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
    m.mode, m.voxel_size = "VOXEL", .018
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = proxy.modifiers.new("d", "DISPLACE")
    m.strength, m.mid_level = .007, 0
    bpy.ops.object.modifier_apply(modifier=m.name)
    proxy.modifiers.new("c", "COLLISION")
    proxy.collision.thickness_outer = .006
    proxy.collision.cloth_friction = 2

    line = [vec(.066, -.186, 1.488), vec(.102, -.158, 1.536), vec(.134, -.090, 1.590), vec(.150, -.005, 1.626), vec(.128, .088, 1.606), vec(.070, .146, 1.572),
            vec(.000, .172, 1.545), vec(-.070, .180, 1.520), vec(-.120, .176, 1.486)]
    out = [vec(.35, -1, 0), vec(.65, -.8, 0), vec(.95, -.45, 0), vec(1, 0, 0), vec(.9, .5, 0), vec(.55, .85, 0), vec(.15, 1, 0), vec(-.1, 1, 0), vec(-.3, 1, 0)]
    nu, nv = 97, 81
    L, O = path_points(line, nu), [unit(v) for v in path_points(out, nu)]
    ln = [cape_len(i / (nu - 1)) for i in range(nu)]
    reach = [.060, .11, .19, .225, .17, .08, .045, .04, .04]
    slope = [84, 74, 54, 46, 58, 80, 86, 87, 87]                     # tail angle: follows the arm, hangs at the back
    verts = np.zeros((nv, nu, 3))
    for i in range(nu):
        R = hermite(range(9), reach, 8 * i / (nu - 1))
        ph = rad(hermite(range(9), slope, 8 * i / (nu - 1)))
        q = np.linspace(0, ph, 24)
        ax_, az_ = R * np.sin(q), -.80 * R * (1 - np.cos(q))          # over the shoulder, then straight down
        s_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ax_), np.diff(az_)))])
        e = i / (nu - 1)
        amp = .034 * float(smooth(.34, .62, e) * smooth(1, .92, e)) + .004
        flare = vec(-1, 0, 0) * .26 * float(smooth(.62, 1, e)) + vec(.10, 0, 0) * float(bump(e, .62, .12))
        for j in range(nv):
            d = ln[i] * j / (nv - 1)
            tail = max(0.0, d - s_[-1])
            o_, z_ = float(np.interp(d, s_, ax_)) + tail * math.cos(ph), float(np.interp(d, s_, az_)) - tail * math.sin(ph)
            w = amp * (math.sin(e * 43) + .5 * math.sin(e * 83 + 1)) * min(1, d / .22)
            verts[j, i] = L[i] + O[i] * (o_ + .012 + w) + flare * d * d + vec(0, 0, .016 + z_)
    verts = verts.reshape(-1, 3)
    faces = [[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]
    me = bpy.data.meshes.new("CapeSim")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    ob = bpy.data.objects.new("CapeSim", me)
    sc.collection.objects.link(ob)
    pin = ob.vertex_groups.new(name="pin")
    pin.add(list(range(nu)), 1.0, "REPLACE")
    pin.add(list(range(nu, 3 * nu)), .5, "REPLACE")
    select(ob)
    cl = ob.modifiers.new("Cloth", "CLOTH")
    s, c = cl.settings, cl.collision_settings
    s.vertex_group_mass = "pin"
    s.quality, s.mass, s.air_damping = 5, .40, 1.2
    s.tension_stiffness = s.compression_stiffness = 20
    s.shear_stiffness, s.bending_stiffness = 6, .5
    s.tension_damping = s.compression_damping = 6
    c.collision_quality, c.distance_min = 2, .005
    c.use_self_collision, c.self_distance_min = True, .004
    drape(ob, 45)
    discard(proxy)
    P = np.array([v.co for v in me.vertices]).reshape(nv, nu, 3)
    discard(ob)
    log("cape draped")

    a = np.linspace(0, 1, nu)
    x = (a - .5) * CAPE_W
    lnA = np.array(ln)
    CW, CH_ = CAPE_W, .80
    # canvas in cloth space
    can = None
    if CANVASES.on:
        b_, a_ = CANVASES._grid(CW, CH_)
        X, V = np.meshgrid((b_ - .5) * CW, 1 - a_)
        ll = np.interp(X, x, lnA)
        poly = np.array([(-CW / 2, -CH_), (CW / 2, -CH_), (CW / 2, 0), (-CW / 2, 0)])
        can = CANVASES._put(Canvas(X, -V * ll, poly, 1, 77), lambda d: cape_art(d, (1 - V) * ll, X / CW + .5))
    arm_dir = unit(EL - SH)
    chain = ["DEF-spine.003", "DEF-cape.01", "DEF-cape.02", "DEF-cape.03", "DEF-cape.04"]
    obs = []
    for step, nm in ((2, "Cape"), (1, "Cape_detail")):
        I, J = list(range(0, nu, step)), list(range(0, nv, step))
        M = Mesh()
        Q, ws, uv, px, gone = [], [], [], [], []
        for j in J:
            for i in I:
                Q.append(P[j, i])
                h = ln[i] * (1 - j / (nv - 1))
                gone.append(float(cape_holes(np.float64(x[i]), np.float64(h), a[i])))
                uv.append((a[i] * CW, (1 - j / (nv - 1)) * CH_))
                px.append(CANVASES.pixel(a[i] * CW, (1 - j / (nv - 1)) * CH_, CW, CH_))
                f = j / (nv - 1) * 4
                lo = min(int(f), 3)
                # cloth resting on the arm moves with the arm, so the elbow cannot push through
                v = P[j, i] - SH
                run = min(max(float(v @ arm_dir), 0), L_UP + .04)
                k = .88 * float(smooth(.24, .10, np.linalg.norm(v - arm_dir * run))) * float(smooth(-.06, .07, v @ arm_dir))
                ws.append({"DEF-upper_arm.L": k, chain[lo]: (1 - k) * (1 - f + lo), chain[lo + 1]: (1 - k) * (f - lo)})
        w = len(I)
        F = [[j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i] for j in range(len(J) - 1) for i in range(w - 1)]
        F = [f for f in F if min(gone[k] for k in f) < .004]
        used = sorted({k for f in F for k in f})
        mp = {k: n for n, k in enumerate(used)}
        M.add([Q[k] for k in used], [[mp[k] for k in f] for f in F], [[uv[k] for k in f] for f in F], "cloth", [ws[k] for k in used], None, False,
              ((can, can), [[px[k] for k in f] for f in F]) if can is not None else None)
        o = next(iter(M.build(nm, mats).values()))
        obs.append(o)
    # rolled neckline, cord and clasps
    K = Mesh()
    strap(K, [p + O[i] * .004 + vec(0, 0, .005) for i, p in enumerate(L)][::6], [unit(O[i] + vec(0, 0, .9)) for i in range(nu)][::6], .030, .0075, "leather", "DEF-spine.003", 30)
    for p, n in ((line[0], vec(.25, -1, .25)), (line[-1], vec(-.2, 1, .25))):
        q = p + unit(n) * .008
        lathe(K, [(.025, 0), (.025, .005), (.020, .009), (.016, .009), (.013, .0125), (.003, .0135)], q, n, "brass", "DEF-spine.003", 24)
        for t in range(8):
            fr = np.cross(unit(n), vec(0, 0, 1))
            up = np.cross(fr, unit(n))
            k = rad(45 * t)
            lathe(K, [(.0024, .006), (.0024, .0100), (.0012, .0108)], q + (fr * math.cos(k) + up * math.sin(k)) * .0222, n, "brass", "DEF-spine.003", 6, wear=False)
    tube(K, [p + O[i] * .008 + vec(0, 0, .010) for i, p in enumerate(L)][:nu // 3:6], .0032, "brass", "DEF-spine.003", 6, 16)
    return obs[0], obs[1], K


# ---------------------------------------------------------------- materials ---
def strider_materials():
    WEAR = wear_tile()

    def grime(N, cav=0.0, amt=1.0):
        """Dirt in recesses and seams, dust building up toward the boots."""
        n1, n2 = N.noise(26, 5), N.noise(11, 6, .62)
        crev = N.mul(N.step(.88, .38, N.ao(.040)), N.step(.24, .55, n1))
        crev = N.mx(crev, N.mul(cav, N.step(.30, .58, n2)))
        dust = N.mul(N.step(.80, .02, N.xyz()[2]), N.step(.32, .64, n2))
        return N.math("MULTIPLY", N.mx(N.mul(crev, .82), N.mul(dust, .72)), amt, clamp=True)

    def hard(paint=None, paint2=None, steel=((.085, .090, .102), (.150, .155, .168)), shine=(.50, .50, .51), rough=.40, mark=(.055, .058, .065)):
        """One layered armour shader: steel, primer, paint, markings, wear, dirt."""
        def fn(N):
            H, cvx, cav, rim = N.sheet(0)
            trim, accent, decal, glow = N.sheet(1)
            cut, thread, rubber, extra = N.sheet(2)
            hair, gouge, chip = N.tile(WEAR, .40)
            hair2, gouge2, chip2 = N.tile(WEAR, .95, (25, 40, 70))
            edge = N.mx(cvx, N.attr("wear"))
            mid, fine, big = N.noise(34, 6, .62), N.noise(130, 4, .6), N.noise(5, 3)
            # --- how hard each spot has been knocked about
            f = N.add(N.add(N.mul(mid, .60), N.mul(fine, .16)), N.add(N.mul(edge, .245), N.mul(N.sub(big, .5), .34)))
            f = N.add(f, N.add(N.mul(N.mx(chip, chip2), .115), N.mul(N.mx(gouge, gouge2), .150)))
            # paint fails first in the band just inside each plate's bare-metal border
            f = N.add(f, N.mul(N.step(2.6, .5, rim), .138))
            bare = N.step(.590, .608, f)
            prim = N.step(.560, .575, f)
            worn = N.step(.50, .60, f)
            # --- steel
            st = N.mix(N.step(.32, .68, N.noise(8, 6, .65)), *steel)
            st = N.mix(N.mul(N.step(.56, .74, N.noise(13, 5, .6, dist=.6)), .30), st, (.12, .080, .052))
            polish = N.math("MULTIPLY", N.mul(edge, N.step(.36, .58, N.add(N.mul(mid, .7), N.mul(fine, .3)))), 1.0, clamp=True)
            polish = N.mx(polish, N.mul(N.mx(hair, gouge), .55))
            st = N.mix(polish, st, shine)
            st_r = N.lerp(polish, N.add(rough, N.mul(N.sub(mid, .5), .55)), .20)
            col, metal, r = st, 1.0, st_r
            relief = N.mul(N.noise(95, 5, .7), .00010)
            if paint:
                tone = N.mix(N.step(.33, .68, N.noise(9, 5, .6)), paint, paint2)
                tone = N.mix(N.mul(accent, .96), tone, N.mix(N.step(.3, .7, mid), (.022, .070, .140), (.040, .105, .190)))
                tone = N.mix(N.mul(decal, N.step(.62, .50, f)), tone, mark)
                tone = N.mix(N.mul(N.sub(worn, prim), .35), tone, tuple(min(1, c * 1.18) for c in paint))
                tone = N.mix(N.mul(hair, .38), tone, tuple(c * .55 for c in paint2))
                streak = N.mul(N.step(.54, .74, N.noise(1, 4, .6, N.coords((70, 70, 5)))), N.step(.42, .64, N.noise(5, 2)))
                tone = N.mix(N.mul(streak, .34), tone, (.17, .130, .092))
                inner = N.mix(N.step(.45, .62, fine), (.10, .10, .105), (.36, .36, .37))
                cover = N.mul(N.inv(trim), N.inv(bare))
                pc = N.mix(N.mul(prim, .92), tone, (.070, .060, .052))
                pr_ = N.lerp(prim, N.add(.40, N.add(N.mul(N.sub(N.noise(17, 5), .5), .42), N.mul(hair, .15))), .70)
                chipped = N.mul(N.inv(trim), bare)
                col = N.mix(cover, N.mix(chipped, st, inner), pc)
                r = N.lerp(cover, N.lerp(chipped, st_r, N.add(.30, N.mul(fine, .22))), pr_)
                metal = N.inv(cover)
                relief = N.add(relief, N.add(N.mul(cover, .00016), N.mul(N.mul(cover, N.noise(230, 2)), .00003)))
            else:
                col = N.mix(N.mul(decal, N.step(.60, .48, f)), col, (.52, .50, .44))
                metal = N.inv(N.mul(decal, .8))
            # --- rubber inserts, cut lines, dirt
            col = N.mix(rubber, col, (.018, .018, .020))
            metal = N.mul(metal, N.inv(rubber))
            r = N.lerp(rubber, r, .78)
            col = N.mix(N.mul(cut, .88), col, (.008, .008, .010))
            r = N.lerp(cut, r, .85)
            d = grime(N, cav)
            col = N.mix(N.mul(d, .82), col, N.mix(mid, (.055, .042, .030), (.115, .088, .062)))
            r = N.lerp(d, r, .90)
            metal = N.mul(metal, N.inv(N.mul(N.mx(d, cut), .85)))
            h = N.add(N.mul(H, .001), N.add(relief, N.add(N.mul(N.mx(gouge, N.mul(gouge2, .8)), -.00022), N.mul(hair, -.00006))))
            return dict(color=col, metal=metal, rough=r, height=h, emit=N.mix(glow, (0, 0, 0), (.18, .78, 1.0)), power=5.0, round=.0014)
        return fn

    def suit(N):
        """Technical softshell: ribbed joints, quilted inner panels, flat-felled seams."""
        ca, sa, run, lid, rib = (N.attr(k) for k in ("l_cos", "l_sin", "l_run", "l_id", "rib"))
        leg, arm = N.step(1.45, 1.55, lid), N.mul(N.step(.45, .55, lid), N.step(1.55, 1.45, lid))
        torso = N.step(.5, .4, lid)
        ribs = N.math("SINE", N.mul(run, 2 * math.pi / .0095))
        ribs = N.math("POWER", N.math("ABSOLUTE", N.math("SINE", N.mul(run, math.pi / .0095))), .6)
        # inner quilting
        panel = N.mx(N.mul(leg, N.mul(N.step(-.15, -.25, sa), N.mul(N.step(.60, .615, run), N.step(.885, .872, run)))),
                     N.mul(arm, N.mul(N.step(-.05, -.15, sa), N.mul(N.step(.045, .06, run), N.step(L_UP - .040, L_UP - .050, run)))))
        q = N.math("ABSOLUTE", N.math("SINE", N.mul(N.add(run, N.mul(N.math("ABSOLUTE", ca), .016)), math.pi / .0185)))
        quilt = N.math("POWER", N.mx(q, .001), .5)
        # seams: panel borders plus one down the back of each limb
        s1 = N.math("ABSOLUTE", N.add(sa, .20))
        s2 = N.mx(N.math("ABSOLUTE", N.sub(sa, .30)), N.step(0, -.1, N.mul(ca, -1)))
        s3 = N.mx(N.math("ABSOLUTE", N.sub(sa, .62)), N.step(.05, -.05, ca))
        on_ = N.mul(N.inv(rib), N.mx(N.mul(arm, N.step(.050, .062, run)), N.mul(leg, N.step(.885, .872, run))))
        seam = N.mul(N.mn(N.mn(s1, s2), s3), .060)
        gr = N.mul(N.step(.0022, .0006, seam), on_)
        dash = N.step(-.2, .3, N.math("SINE", N.mul(run, 2 * math.pi / .0050)))
        st = N.mul(N.mul(N.mul(N.step(.0030, .0036, seam), N.step(.0050, .0044, seam)), dash), on_)
        n1, n2 = N.noise(9, 5, .6), N.noise(48, 4)
        x = N.xyz()
        wv = N.mul(N.math("SINE", N.mul(N.add(x[0], x[2]), 1900)), N.math("SINE", N.mul(N.add(N.sub(x[0], x[2]), N.mul(x[1], .7)), 1900)))
        ridge = N.step(.52, .60, N.geo.outputs["Pointiness"])
        valley = N.step(.49, .43, N.geo.outputs["Pointiness"])
        col = N.mix(N.step(.35, .65, n1), (.026, .029, .036), (.044, .048, .058))
        col = N.mix(panel, col, (.017, .018, .022))
        col = N.mix(rib, col, (.013, .014, .016))
        col = N.mix(N.mul(ridge, .50), col, (.095, .098, .108))
        col = N.mix(N.mul(valley, .55), col, (.008, .008, .010))
        col = N.mix(N.mul(gr, .8), col, (.005, .005, .006))
        col = N.mix(N.mul(st, .85), col, (.150, .150, .155))
        d = grime(N, 0.0, .85)
        col = N.mix(N.mul(d, .60), col, (.095, .074, .054))
        r = N.add(.70, N.mul(N.sub(n2, .5), .25))
        r = N.lerp(rib, r, .48)
        r = N.lerp(N.mul(ridge, .5), r, .55)
        h = N.add(N.mul(N.mul(N.inv(rib), wv), .00016), N.add(N.mul(rib, N.mul(ribs, .0022)), N.mul(panel, N.mul(quilt, .0026))))
        h = N.add(h, N.add(N.mul(gr, -.0012), N.mul(st, .0007)))
        return dict(color=col, rough=r, height=N.add(h, N.mul(N.noise(60, 3), .0003)), round=0)

    def glove(N):
        """Goat-leather glove: tight grain, creased joints, worn pads."""
        n1, n2 = N.noise(28, 6, .6), N.noise(80, 4)
        d = grime(N)
        ridge = N.step(.52, .60, N.geo.outputs["Pointiness"])
        col = N.mix(n1, (.020, .020, .022), (.052, .048, .046))
        col = N.mix(N.mul(N.mul(ridge, N.step(.4, .6, n2)), .7), col, (.15, .125, .105))
        col = N.mix(N.mul(d, .7), col, (.10, .078, .056))
        grain = N.voronoi(520, "DISTANCE_TO_EDGE")
        crease = N.step(.57, .66, N.noise(1, 4, .6, N.coords((90, 90, 90), (0, 0, 0)), .8))
        return dict(color=col, rough=N.lerp(ridge, N.add(.52, N.mul(n2, .20)), .42), height=N.add(N.mul(N.step(0, .14, grain), .00020), N.mul(crease, -.00045)), round=0)

    def boot(N):
        """Oiled boot leather, scuffed pale at toe and heel."""
        n1, n2 = N.noise(20, 6, .62), N.noise(85, 4)
        hair, gouge, chip = N.tile(WEAR, .30)
        d = grime(N, 0.0, 1.0)
        scuff = N.mul(N.mx(hair, N.mx(gouge, chip)), N.step(.35, .55, n1))
        col = N.mix(n1, (.020, .017, .015), (.060, .046, .036))
        col = N.mix(N.mul(scuff, .8), col, (.24, .185, .135))
        col = N.mix(N.mul(d, .75), col, (.13, .100, .070))
        grain = N.voronoi(420, "DISTANCE_TO_EDGE")
        crease = N.step(.57, .67, N.noise(1, 4, .6, N.coords((26, 90, 60)), .6))
        return dict(color=col, rough=N.lerp(scuff, N.add(.44, N.mul(n2, .26)), .8), height=N.add(N.mul(N.step(0, .14, grain), .00022), N.add(N.mul(crease, -.0009), N.mul(scuff, -.0002))), round=0)

    def leather(N):
        """Veg-tan straps and pouches: burnished edges, cracks, waxed stitching."""
        H, cvx, cav, rim = N.sheet(0)
        cut, thread, rubber, extra = N.sheet(2)
        hair, gouge, chip = N.tile(WEAR, .28)
        n1, n2 = N.noise(16, 6, .62), N.noise(70, 4)
        edge = N.mx(cvx, N.attr("wear"))
        worn = N.step(.50, .70, N.add(N.mul(edge, .26), N.add(N.mul(n1, .50), N.mul(n2, .22))))
        d = grime(N, cav, .85)
        col = N.mix(n1, (.046, .021, .010), (.128, .060, .027))
        burn = N.mul(N.step(.45, .05, rim), .6)
        col = N.mix(burn, col, (.022, .011, .006))
        col = N.mix(N.mul(worn, .70), col, (.27, .150, .078))
        col = N.mix(N.mul(N.mx(hair, gouge), .55), col, (.33, .215, .130))
        col = N.mix(N.mul(cut, .7), col, (.012, .007, .004))
        col = N.mix(N.mul(thread, .95), col, N.mix(n2, (.34, .27, .17), (.52, .44, .30)))
        col = N.mix(N.mul(d, .62), col, (.045, .034, .025))
        grain = N.voronoi(380, "DISTANCE_TO_EDGE")
        crack = N.step(.60, .67, N.noise(1, 5, .62, N.coords((85, 85, 230)), .5))
        h = N.add(N.mul(H, .001), N.add(N.mul(N.step(0, .12, grain), .00022), N.add(N.mul(crack, -.00040), N.mul(gouge, -.0002))))
        return dict(color=col, rough=N.lerp(worn, N.add(.42, N.mul(n2, .26)), .70), height=h, round=.0010)

    def brass(N):
        H, cvx, cav, rim = N.sheet(0)
        cut = N.sheet(2)[0]
        hair, gouge, chip = N.tile(WEAR, .25)
        n1 = N.noise(45, 5)
        edge = N.mx(cvx, N.attr("wear"))
        d = grime(N, cav)
        col = N.mix(N.step(.35, .65, n1), (.24, .135, .045), (.46, .295, .110))
        col = N.mix(N.math("MULTIPLY", N.mx(N.mul(edge, .8), hair), .8, clamp=True), col, (.80, .59, .28))
        col = N.mix(N.mul(N.step(.55, .72, N.noise(30, 5)), .4), col, (.07, .11, .085))
        col = N.mix(N.mul(N.mx(cut, d), .8), col, (.035, .024, .014))
        return dict(color=col, metal=N.inv(N.mul(N.mx(d, cut), .75)), rough=N.lerp(edge, N.add(.30, N.mul(n1, .34)), .20), height=N.add(N.mul(H, .001), N.mul(N.noise(110, 4), .00012)), round=.0008)

    def cloth(N):
        """Heavy wool twill: sun-faded blue, gold-thread border, mud-stained hem."""
        H, cvx, cav, rim = N.sheet(0)
        trim, accent, decal, glow = N.sheet(1)
        fray, thread, rubber, gone = N.sheet(2)
        x = N.xyz()
        fade = N.step(.36, .70, N.noise(5.5, 6, .62))
        n2 = N.noise(70, 4)
        stain = N.step(.55, .72, N.noise(8, 5, .6, dist=1.2))
        hem = N.step(1.22, .78, N.add(x[2], N.mul(N.sub(N.noise(16, 5), .5), .34)))
        ridge = N.step(.50, .58, N.geo.outputs["Pointiness"])
        valley = N.step(.50, .42, N.geo.outputs["Pointiness"])
        col = N.mix(fade, (.010, .026, .058), (.026, .056, .102))
        col = N.mix(N.mul(ridge, .40), col, (.060, .100, .155))
        col = N.mix(N.mul(valley, .45), col, (.005, .012, .026))
        col = N.mix(N.mul(stain, .45), col, (.014, .018, .028))
        col = N.mix(N.mul(decal, N.mul(N.step(.30, .56, N.noise(24, 6, .65)), .78)), col, (.44, .42, .36))
        gold = N.mul(accent, N.step(.26, .44, N.noise(38, 5, .65)))
        col = N.mix(N.mul(gold, .92), col, N.mix(n2, (.30, .180, .060), (.56, .390, .160)))
        col = N.mix(N.mul(thread, .8), col, (.40, .32, .20))
        col = N.mix(N.mul(hem, .62), col, (.046, .035, .025))
        col = N.mix(N.mul(fray, .45), col, (.105, .110, .120))
        uv = N.n("ShaderNodeUVMap", uv_map="Detail").outputs[0]
        sx = N.xyz(uv)
        tw = N.math("SINE", N.add(N.mul(sx[0], 4096 * .9), N.mul(sx[1], 2600)))
        h = N.add(N.mul(H, .001), N.add(N.mul(tw, .00012), N.mul(N.noise(130, 4), .00045)))
        return dict(color=col, metal=N.mul(gold, .35), rough=N.lerp(gold, .93, .52), height=h, alpha=N.inv(gone), round=0)

    def rubber(N):
        d = grime(N)
        n1 = N.noise(45, 5)
        return dict(color=N.mix(N.mul(d, .55), N.mix(n1, (.012, .012, .013), (.034, .033, .032)), (.105, .082, .058)), rough=.86, height=N.mul(N.noise(120, 4), .0003), round=.0012)

    def hose(N):
        d = grime(N)
        return dict(color=N.mix(N.mul(d, .6), N.mix(N.noise(40, 4), (.020, .021, .023), (.045, .046, .050)), (.08, .063, .046)), rough=.50, metal=.15, height=N.mul(N.noise(200, 3), .00012), round=0)

    def visor(N):
        core, tick = N.sheet(1)[3], N.sheet(1)[2]
        return dict(color=(.02, .05, .06), rough=.08, emit=N.mix(N.mul(tick, .6), N.mix(core, (.03, .34, .62), (.42, .92, 1.0)), (.05, .42, .66)), power=5.0, round=0)

    def glow(c):
        return lambda N: dict(color=(.02, .05, .06), rough=.10, emit=c, power=5.0, round=0)

    A, B = "hard", "soft"
    return {
        "enamel": material("Enamel", hard((.60, .575, .515), (.46, .435, .380)), A),
        "blue": material("BluePaint", hard((.030, .085, .160), (.018, .052, .100), mark=(.62, .60, .53)), A),
        "gun": material("Gunmetal", hard(), A),
        "dark": material("DarkSteel", hard(steel=((.028, .030, .035), (.056, .059, .068)), shine=(.34, .34, .35), rough=.46), A),
        "brass": material("Brass", brass, A),
        "visor": material("VisorGlow", visor, A),
        "light": material("LightGlow", glow((.18, .78, 1.0)), A),
        "suit": material("Undersuit", suit, B), "glove": material("Glove", glove, B), "boot": material("BootLeather", boot, B),
        "leather": material("Leather", leather, B), "rubber": material("SoleRubber", rubber, B), "hose": material("Hose", hose, B),
        "cloth": material("CapeCloth", cloth, "cape")}


# --------------------------------------------------------------------- build ---
def strider_joints():
    J = {"spine": ((0, .012, .97), (0, .006, 1.06)), "spine.001": ((0, .006, 1.06), (0, .004, 1.18)), "spine.002": ((0, .004, 1.18), (0, .008, 1.30)),
         "spine.003": ((0, .008, 1.30), (0, .016, 1.52)), "spine.004": ((0, .016, 1.52), (0, .008, 1.57)), "spine.005": ((0, .008, 1.57), (0, .000, 1.625)),
         "spine.006": ((0, .000, 1.625), (0, .000, 1.85)), "pelvis.L": ((0, .012, .97), (.10, -.02, 1.06)), "breast.L": ((.08, -.02, 1.38), (.08, -.14, 1.38)),
         "shoulder.L": ((.020, -.010, 1.485), (.176, .010, 1.503)), "upper_arm.L": (SH, EL), "forearm.L": (EL, WR), "hand.L": (WR, WR + HAND * .085),
         "thigh.L": ((.098, .000, .94), (.115, -.006, .505)), "shin.L": ((.115, -.006, .505), (.126, .014, .105)), "foot.L": ((.126, .014, .105), (.131, -.100, .034)),
         "toe.L": ((.131, -.100, .034), (.131, -.195, .034)), "heel.02.L": ((.085, .080, .0), (.170, .080, .0))}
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
    new_scene("Strider")
    CANVASES.reset()
    mats = strider_materials()
    S = surfaces()
    suit, suit_hi = undersuit(S, mats)
    U, D = Mesh(), Mesh()                 # upper and lower body collectors
    helmet(U, S)
    torso_armour(U, S)
    arms(U, S)
    bandolier(U, S)
    pelvis_kit(D, S)
    legs(D, S)
    boots(D, S, mats)
    hands(D, mats)
    up, lo = U.build("Upper", mats), D.build("Lower", mats)
    log("armour modelled:", sum(len(o.data.polygons) for o in [*up.values(), *lo.values()]), "faces")
    cp, cp_hi, K = cape([suit, *up.values(), *lo.values()], mats)
    ex = K.build("Clasps", mats)
    sets = {"strider_upper": [(up["hard"], None), (ex["hard"], None)], "strider_lower": [(lo["hard"], None)],
            "strider_soft": [(suit, suit_hi), (up["soft"], None), (lo["soft"], None), (ex["soft"], None)], "strider_cape": [(cp, cp_hi)]}
    every = [o for ps in sets.values() for p in ps for o in p if o]
    CANVASES.finish(every, mats.values())
    for ps in sets.values():
        for o, h in ps:
            if h is None:
                even_normals(o)
    rig = make_rig("Strider", strider_joints(), [("cape.01", "spine.003", (.06, .15, 1.56), (.06, .20, 1.38)), ("cape.02", "cape.01", (.06, .20, 1.38), (.06, .22, 1.20)),
                                                 ("cape.03", "cape.02", (.06, .22, 1.20), (.06, .24, 1.02)), ("cape.04", "cape.03", (.06, .24, 1.02), (.06, .25, .82))])
    skin_suit(suit, rig)
    return dict(rig=rig, sets=sets, mats=mats, parts=[o for ps in sets.values() for o, _ in ps], detail=[h for ps in sets.values() for _, h in ps if h])


def skin_suit(ob, rig):
    """Smooth weights for the flexible suit from distance to the body bones."""
    names = [b.name for b in rig.data.bones if b.use_deform and not any(k in b.name for k in ("f_", "thumb", "palm", "cape", "breast", "pelvis", "toe"))]
    P = np.array([v.co for v in ob.data.vertices])
    D = []
    for n in names:
        a, b = np.array(rig.data.bones[n].head_local), np.array(rig.data.bones[n].tail_local)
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
    W = 1.0 / (np.array(D).T + .006) ** 5
    top = np.argsort(-W, axis=1)[:, :4]
    for n in names:
        ob.vertex_groups.new(name=n)
    for i in range(len(P)):
        w = W[i, top[i]]
        w = w / w.sum()
        for j, x in zip(top[i], w):
            if x > .02:
                ob.vertex_groups[names[j]].add([i], float(x), "REPLACE")


def finish(R, out_dir, tex):
    """Pack and bake each texture set, swap in the baked materials, export."""
    os.makedirs(out_dir, exist_ok=True)
    rig, obs = R["rig"], []
    for name, parts in R["sets"].items():
        pack_uvs([o for o, _ in parts], .0018)
        cutout = name.endswith("cape")
        m = baked_material(name, bake_atlas(parts, name, tex, out_dir, alpha=cutout, reach=(.006, .018) if cutout else (.008, .024)), 5.0, cutout)
        lows = [o for o, _ in parts]
        for o in lows:
            o.data.materials.clear()
            o.data.materials.append(m)
            o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        select(*lows)
        if len(lows) > 1:
            bpy.ops.object.join()
        ob = bpy.context.object
        ob.name = ob.data.name = name
        for at in ("wear", "rib", "l_cos", "l_sin", "l_run", "l_id"):
            if at in ob.data.attributes:
                ob.data.attributes.remove(ob.data.attributes[at])
        if "Detail" in ob.data.uv_layers:
            ob.data.uv_layers.remove(ob.data.uv_layers["Detail"])
        bind(ob, rig)
        obs.append(ob)
    for h in R["detail"]:
        discard(h)
    polys = sum(len(o.data.polygons) for o in obs)
    tris = sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
    quads = sum(len(p.vertices) == 4 for o in obs for p in o.data.polygons)
    log("polygons %d  triangles %d  quads %.1f%%" % (polys, tris, 100 * quads / polys))
    export_glb(os.path.join(out_dir, "body.glb"), rig, obs)
    return obs


if __name__ == "__main__":
    finish(build_strider(), OUT_DIR, TEX)
    log("DONE - saved in", OUT_DIR)
