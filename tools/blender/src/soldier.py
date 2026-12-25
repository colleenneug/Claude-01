# ============================================================================
#  SOLDIER - what every armoured Strider shares: body, suit, gloves, soles,
#  materials, cloth, skeleton fit and the final bake.  Modelled at 1.85 m.
# ============================================================================
A45 = math.sqrt(0.5)
Y_ = vec(0, 1, 0)


def set_arm(sh, el, wr, hand, size=1.0):
    """Place the left arm; every arm, glove and finger part follows these."""
    global SH, EL, WR, HAND, L_UP, L_FO, L_ARM, PALM_N, HK
    SH, EL, WR, HAND, HK = sh, el, wr, unit(hand), size
    L_UP, L_FO = float(np.linalg.norm(EL - SH)), float(np.linalg.norm(WR - EL))
    L_ARM = L_UP + L_FO
    n = unit(np.cross(HAND, Y_))
    PALM_N = -n if n[0] > 0 else n          # points inwards, toward the thigh


set_arm(vec(0.196, 0.008, 1.490), vec(0.400, 0.026, 1.284), vec(0.574, -0.012, 1.102), vec(0.66, -0.10, -0.74))


def arm_c(t):
    if t <= L_UP:
        return tuple(SH + (EL - SH) * (t / L_UP))
    return tuple(EL + (WR - EL) * ((t - L_UP) / L_FO))


def fold(u):
    return abs((u + 180) % 360 - 180)


def body_surfaces(k=1.0, dx=lambda z: 0.0):
    """Suit surfaces: torso, leg, arm. k: bulk, dx(z): how far the legs stand apart."""
    s = {"k": k}
    TORSO = [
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
        (1.66, (0, -0.004, 1.66), .056, .056, .058, 2.0)]
    s["torso"] = Limb(TORSO)
    LEG = [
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
        (0.08, (.126, 0.012, 0.08), .038, .042, .045, 2.0)][::-1]
    s["leg"] = Limb(LEG)
    up = [(-.055, .062, .068, .068), (0.0, .069, .071, .071), (.06, .065, .066, .067), (.13, .056, .058, .060),
          (.21, .048, .049, .052), (L_UP - .01, .044, .044, .045)]
    fo = [(L_UP + .045, .050, .050, .049), (L_UP + .10, .048, .048, .046), (L_UP + .17, .038, .040, .038),
          (L_UP + .225, .029, .034, .032), (L_ARM + .01, .028, .035, .033)]
    s["arm"] = Limb([(t, arm_c(t), a, b, c, 2.0) for t, a, b, c in up + fo])
    if k != 1 or dx(0) or dx(1):
        s["torso"] = Limb([(z, c, a * k, b * k, e * k, n) for z, c, a, b, e, n in TORSO])
        s["leg"] = Limb([(z, (c[0] + dx(z), c[1], c[2]), a * k, b * k, e * k, n) for z, c, a, b, e, n in LEG])
        s["arm"] = Limb([(t, arm_c(t), a * k, b * k, c * k, 2.0) for t, a, b, c in up + fo])
    j = SH[0] / .196
    s["lat"] = Limb([(0, (.095 * j, .006, 1.44), .05 * k, .075 * k, .085 * k, 2.0), (.07, (.155 * j, .008, 1.455), .068 * k, .080 * k, .084 * k, 2.0),
                     (.14, tuple(SH + (EL - SH) * .1), .063 * k, .065 * k, .067 * k, 2.0)])
    g = dx(.94)
    s["glute"] = Limb([(0, (.07 + g, .035, 1.00), .06 * k, .06 * k, .06 * k, 2.0), (.06, (.085 + g, .040, .94), .078 * k, .07 * k, .075 * k, 2.0), (.13, (.092 + g, .02, .87), .07 * k, .07 * k, .07 * k, 2.0)])
    return s


FOOT = [(-.092, (.127, .090, .056), .018, .034, .020, 2.2), (-.074, (.127, .074, .058), .037, .050, .030, 2.4),
        (-.035, (.127, .035, .060), .043, .062, .034, 2.5), (.020, (.128, -.020, .058), .043, .056, .032, 2.5),
        (.075, (.130, -.075, .048), .046, .042, .026, 2.5), (.125, (.132, -.125, .042), .048, .031, .022, 2.4),
        (.165, (.132, -.165, .040), .042, .024, .019, 2.3), (.190, (.131, -.190, .038), .027, .017, .014, 2.1),
        (.202, (.130, -.202, .037), .014, .009, .008, 2.0)]
ANKLE = [(.055, (.127, .030, .055), .036, .045, .042, 2.2), (.10, (.126, .016, .100), .043, .050, .050, 2.2),
         (.15, (.125, .012, .150), .046, .049, .052, 2.1), (.225, (.124, .013, .225), .055, .053, .062, 2.1)]


def foot_surfaces(kx=1.0, kz=1.0, dx=0.0, ky=1.0):
    return (Limb([(t, (c[0] + dx, c[1] * ky, c[2]), a * kx, b * kz, e, n) for t, c, a, b, e, n in FOOT], front=(0, 0, 1)),
            Limb([(t, (c[0] + dx, c[1], c[2]), a * kx, b * kx, e * kx, n) for t, c, a, b, e, n in ANKLE]))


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
def arm_run(Q):
    """Distance along the bent left arm, and how far off its bones, for many points."""
    best, run = np.full(len(Q), 9.0), np.zeros(len(Q))
    for a, b, s0, L in ((SH, EL, 0.0, L_UP), (EL, WR, L_UP, L_FO)):
        k = ((Q - a) @ (b - a)) / L ** 2
        k = np.clip(k, -9 if s0 == 0 else 0, 1 if s0 == 0 else 9)
        d = np.linalg.norm(Q - a - k[:, None] * (b - a), axis=1)
        m = d < best
        best[m], run[m] = d[m], s0 + k[m] * L
    return run, best


def limb_coords(S, P):
    """For suit patterns: cos/sin around the nearest limb, distance along it, limb id."""
    if FINGERS:
        P = np.asarray(P, float)
        Q = P * vec(1, 1, 1)
        Q[:, 0] = np.abs(Q[:, 0])
        t, off = arm_run(Q)
        arm = (Q[:, 0] > SH[0] + .004) & (t > 0) & (off < .105 * S["k"]) & (Q[:, 2] > .80)
        leg = ~arm & (P[:, 2] < S.get("fork", .94))                      # coats and long shirts hang in one piece
        out = np.zeros((len(P), 4), np.float32)
        for m, limb, run, z in ((arm, "arm", t, 1), (leg, "leg", P[:, 2], 2), (~arm & ~leg, "torso", P[:, 2], 0)):
            L = S[limb]
            t0, t1 = L.ts[0], L.ts[-1]
            fr = [L.frame(t0 + (t1 - t0) * i / 199) for i in range(200)]
            k = np.clip(np.rint((run[m] - t0) / (t1 - t0) * 199).astype(int), 0, 199)
            c, F, R = (np.array([f[j][:3] for f in fr])[k] for j in (0, 2, 3))
            a, b = np.sum((Q[m] - c) * F, 1), np.sum((Q[m] - c) * R, 1)
            n = np.hypot(a, b) + 1e-9
            out[m] = np.stack([a / n, b / n, run[m], np.full(m.sum(), z)], 1)
        return out
    out = np.zeros((len(P), 4), np.float32)
    arm0, axis = SH, unit(WR - SH)
    for i, p in enumerate(P):
        x = abs(p[0])
        q = np.array([x, p[1], p[2]])
        t = float((q - SH) @ axis)
        off = np.linalg.norm(q - SH - axis * t)
        if x > SH[0] + .004 and t > .0 and off < .085 * S["k"]:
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


def undersuit(S, mats, voxel=.0165, spans=None, mat="suit", name="Undersuit", grow=.13, folds=(-.006, .0065), slide=.010, follow=.45, frames=22, bend=.06, inner=.0035, tight_at=None, dress=None, crisp=0, sculpt=None, base=None, fine=None):
    """Flexible suit. A cloth simulation wrinkles a detailed copy, which is baked down.
    spans: (surface, from, to, rings, segments, mirrored) of every tube that makes it up.
    sculpt(coordinates, points): designed folds in metres, laid over the solved ones.
    crisp: smoothing steps used to take out ballooning, so that only real folds are left.
    grow: spare cloth, folds: how far folds may sink and rise, follow: how much of that the game mesh keeps."""
    M = Mesh()
    for k_, a_, b_, n_, sg, mr in () if base else spans or (("torso", .885, 1.66, 40, 40, False), ("leg", .955, .085, 48, 28, True), ("arm", -.05, L_ARM + .008, 40, 24, True),
                                            ("lat", 0, .14, 10, 24, True), ("glute", 0, .13, 10, 20, True)):
        grid_tube(M, loft(S[k_], a_, b_, n_, sg), mat, "x", mirror=mr)
    low = base or fuse(M, mats, voxel, 7)
    low.name = name
    unwrap(low, 75)
    select(low)
    bpy.ops.object.duplicate()
    hi = bpy.context.object
    hi.name = name + "_detail"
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
    m.strength, m.mid_level = -inner, 0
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
    if tight_at:
        rib = np.clip(tight_at(t, z, base), 0, 1)
    pin = hi.vertex_groups.new(name="pin")
    tight = hi.vertex_groups.new(name="tight")
    for i, r in enumerate(rib):
        pin.add([i], float(.02 + .9 * r), "REPLACE")
        tight.add([i], float(r), "REPLACE")
    select(hi)
    cl = hi.modifiers.new("Cloth", "CLOTH")
    s = cl.settings
    s.vertex_group_mass, s.vertex_group_shrink = "pin", "tight"
    s.shrink_min, s.shrink_max = -grow, 0.0
    s.quality, s.mass, s.air_damping = 5, .30, 2
    s.tension_stiffness = s.compression_stiffness = 22
    s.shear_stiffness, s.bending_stiffness = 8, bend
    s.pin_stiffness = 1.0
    cl.collision_settings.collision_quality, cl.collision_settings.distance_min = 2, .002
    drape(hi, frames)
    discard(body)
    now = np.array([v.co for v in hi.data.vertices])
    d = now - base
    k = np.sum(d * nrm, 1)
    side = d - nrm * k[:, None]
    if crisp:
        e = np.array([q.vertices[:] for q in hi.data.edges])
        cnt = np.bincount(e.ravel(), minlength=len(k)) + 1e-9
        f = k.copy()
        for _ in range(crisp):
            f = .5 * f + .5 * (np.bincount(e[:, 0], f[e[:, 1]], len(k)) + np.bincount(e[:, 1], f[e[:, 0]], len(k))) / cnt
        k = k - f
        near_ = lambda q: (np.bincount(e[:, 0], q[e[:, 1]], len(k)) + np.bincount(e[:, 1], q[e[:, 0]], len(k))) / cnt
        for _ in range(4):                                              # no ripples finer than thick cloth can make
            k = .5 * k + .5 * near_(k)
            side = np.stack([.5 * side[:, c] + .5 * near_(side[:, c]) for c in range(3)], 1)
        k = np.where(k > 0, folds[1] * np.tanh(1.25 * k / folds[1]), folds[0] * np.tanh(1.25 * k / folds[0]))
    ln = np.linalg.norm(side, axis=1, keepdims=True)
    side *= np.minimum(1, slide / (ln + 1e-9))
    d = side + nrm * np.clip(k, *folds)[:, None]
    d *= (1 - .85 * rib)[:, None]
    if sculpt:
        d += nrm * np.asarray(sculpt(lc, base))[:, None]
    hi.data.vertices.foreach_set("co", (base + d).ravel())
    n = len(low.data.vertices)
    base0 = base
    if fine:                                                             # one step finer for the crisp little creases
        still = hi.copy()
        still.data = hi.data.copy()
        bpy.context.scene.collection.objects.link(still)
        still.data.vertices.foreach_set("co", base.ravel())
        two = []
        for ob in (hi, still):
            select(ob)
            ob.vertex_groups.clear()
            m = ob.modifiers.new("s", "SUBSURF")
            m.levels = m.render_levels = 1
            bpy.ops.object.modifier_apply(modifier=m.name)
            two.append((np.array([v.co for v in ob.data.vertices]), np.array([v.normal for v in ob.data.vertices])))
        discard(still)
        base = two[1][0]
        lc = limb_coords(S, base)
        rib = np.clip(tight_at(lc[:, 2], lc[:, 3], base), 0, 1) if tight_at else np.zeros(len(base))
        f = np.asarray(fine(lc, base)) * (1 - .9 * rib)
        hi.data.vertices.foreach_set("co", (two[0][0] + two[1][1] * f[:, None]).ravel())
        d[:n] += nrm[:n] * f[:n, None] * .6
    low.data.vertices.foreach_set("co", (base0[:n] + d[:n] * follow).ravel() if len(base0) >= n else base0.ravel())
    for ob in (low, hi):
        ob.vertex_groups.clear()
        m = len(ob.data.vertices)
        for j, nm in enumerate(("l_cos", "l_sin", "l_run", "l_id")):
            ob.data.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", lc[:m, j])
        ob.data.attributes.new("rib", "FLOAT", "POINT").data.foreach_set("value", rib[:m].astype(np.float32))
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        if dress:
            dress(ob, base[:m])
        ob.data.update()
    log("suit wrinkled: max fold %.1f mm" % (1000 * float(np.abs(k).max())))
    return low, hi


FINGERS = None                                # set for people, whose real hands decide where the joints are


def fingers():
    """(name, joints[4]) for each finger of the left hand, lightly curled."""
    if FINGERS:
        return FINGERS
    out = []
    for nm, y, l, back, spread in (("f_index", -.035, .088, .092, -.11), ("f_middle", -.011, .097, .097, -.02),
                                   ("f_ring", .013, .090, .093, .06), ("f_pinky", .035, .072, .083, .15)):
        y, l, back = y * HK, l * HK, back * HK
        p = WR + HAND * back + Y_ * y - PALM_N * .002
        d = unit(HAND + Y_ * spread)
        J, ang = [p], 0.0
        for k, f in enumerate((.44, .31, .25)):
            ang += (14, 19, 15)[k] + (4 if nm in ("f_ring", "f_pinky") else 0)
            dd = unit(d * math.cos(rad(ang)) + PALM_N * math.sin(rad(ang)))
            p = p + dd * l * f
            J.append(p)
        out.append((nm, J))
    p = WR + (HAND * .020 - Y_ * .028 + PALM_N * .012) * HK
    d = unit(HAND * .66 - Y_ * .62 + PALM_N * .42)
    J = [p]
    for k, f in enumerate((.042, .034, .029)):
        d = unit(d + HAND * .18 * k + PALM_N * .05 * k)
        p = p + d * f * HK
        J.append(p)
    out.append(("thumb", J))
    return out


def gloves(M, mats, voxel=.0042):
    """Leather gloves fused from palm, fingers and pads; returns the palm surface."""
    q = HK
    palm = Limb([(-.05, tuple(WR - HAND * .05 * q), .029 * q, .035 * q, .033 * q, 2.0), (0, tuple(WR), .026 * q, .034 * q, .032 * q, 2.1),
                 (.03, tuple(WR + HAND * .03 * q), .024 * q, .043 * q, .038 * q, 2.4), (.06, tuple(WR + HAND * .06 * q), .021 * q, .049 * q, .045 * q, 2.6),
                 (.090, tuple(WR + HAND * .090 * q), .017 * q, .047 * q, .045 * q, 2.6), (.106, tuple(WR + HAND * .104 * q), .011 * q, .042 * q, .038 * q, 2.4)])
    G = Mesh()
    grid_tube(G, loft(palm, -.05, .106, 14, 24), "glove", "x")
    segs = [("DEF-hand.L", WR - HAND * .02, WR + HAND * .070 * q)]
    for nm, J in fingers():
        r = HK * (.0128 if nm == "thumb" else (.0098 if nm == "f_pinky" else .0110))
        rings = []
        prof = [(-.30, 1.02), (.10, 1.0), (.45, .93), (.85, 1.02), (1.0, 1.07), (1.25, .98), (1.55, .90), (1.88, .97), (2.0, 1.0), (2.3, .92), (2.62, .93), (2.84, .84), (2.97, .64), (3.03, .34)]
        ref = Y_
        for f, k in prof:
            i = min(2, max(0, int(f)))
            a, b = J[i], J[i + 1]
            p = a + (b - a) * (f - i)
            T = unit(b - a)
            ref = unit(ref - T * np.dot(ref, T))
            w = np.cross(T, ref)
            rr = r * k * (1 - .035 * f)
            rings.append([p + (ref * math.cos(2 * math.pi * j / 14) + w * math.sin(2 * math.pi * j / 14) * 1.04) * rr for j in range(14)])
        grid_tube(G, rings, "glove", "x")
        for k in range(3):
            segs.append(("DEF-%s.0%d.L" % (nm, k + 1), J[k], J[k + 1]))
    # muscle pads: thumb base, heel of the hand, webbing
    for c, r_ in ((HAND * .034 - Y_ * .022 + PALM_N * .010, (.020, .018, .030)), (HAND * .036 + Y_ * .022 + PALM_N * .008, (.017, .017, .030)),
                  (HAND * .050 - Y_ * .036 + PALM_N * .006, (.013, .014, .022))):
        c, r_ = WR + c * q, [v * q for v in r_]
        rr = []
        for i in range(7):
            a = math.pi * (i + .35) / 7.7
            rr.append([c + HAND * r_[2] * -math.cos(a) + (Y_ * r_[1] * math.cos(2 * math.pi * j / 12) + PALM_N * r_[0] * math.sin(2 * math.pi * j / 12)) * math.sin(a) for j in range(12)])
        grid_tube(G, rr, "glove", "x")
    ob = fuse(G, mats, voxel, 3)
    absorb(M, ob, "glove", bone_weights(segs, 6, .002), True)
    return palm


def hands(M, mats):
    palm = gloves(M, mats)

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


def buckle(M, fr, w, h_, bone, mirror=False):
    """Square frame buckle with a centre bar."""
    o, x, y, n = fr
    t = .0042
    for dx, dy, a, b in ((0, h_ / 2 - t / 2, w, t), (0, -h_ / 2 + t / 2, w, t), (w / 2 - t / 2, 0, t, h_), (-w / 2 + t / 2, 0, t, h_), (0, 0, t * .8, h_)):
        box(M, (o + x * dx + y * dy, x, y, n), (a, b, .0048), "brass", bone, .0012, 1, mirror=mirror)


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


def boot_shell(M, S, mats, dx=0.0, voxel=.0085, ky=1.0):
    """Leather boot fused from foot and ankle."""
    B = Mesh()
    grid_tube(B, loft(S["foot"], -.092, .202, 26, 26), "glove", "x")
    grid_tube(B, loft(S["ank"], .055, .225, 14, 26), "glove", "x")
    ob = fuse(B, mats, voxel, 3)
    o = vec(dx, .100 * (1 - ky), 0)
    absorb(M, ob, "boot", bone_weights([("DEF-shin.L", o + vec(.120, .008, .36), o + vec(.126, .014, .140)), ("DEF-foot.L", o + vec(.126, .014, .105), o + vec(.131, -.100, .034)),
                                        ("DEF-toe.L", o + vec(.131, -.112, .034), o + vec(.131, -.20, .034))], 7, .004), True)


def sole(M, FT, TO, kx=1.0, dx=0.0, tread=.019, ky=1.0, outline=None):
    prof = outline or [(-.098, .020), (-.082, .041), (-.035, .047), (.020, .044), (.08, .051), (.13, .053), (.172, .046), (.200, .030), (.212, .013)]
    n = 30 if outline else 24
    ts = [p[0] for p in prof]
    W = lambda t: hermite(ts, [p[1] for p in prof], t) * kx
    cx = lambda t: .128 + dx + .004 * float(smooth(0, .12, t))
    lift = lambda t: .016 * float(smooth(.12, .212, t)) + .004 * float(smooth(-.075, -.098, t))
    rings, ws = [], []
    for i in range(n):
        t = ts[0] + (ts[-1] - ts[0]) * (0.5 - 0.5 * math.cos(math.pi * i / (n - 1)))
        w = W(t)
        arch = .007 * bump(t, .025, .030)
        g = [(-w + .004, .012 + arch), (-w, .015 + arch), (-w, .021), (-w + .0022, .0225), (-w + .0022, .0255), (-w, .027), (-w + .001, .034), (-w + .006, .037),
             (w - .006, .037), (w - .001, .034), (w, .027), (w - .0022, .0255), (w - .0022, .0225), (w, .021), (w, .015 + arch), (w - .004, .012 + arch)]
        rings.append([vec(cx(t) + a, -t * ky - .002, z + lift(t)) for a, z in g])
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
            c = vec(cx(t) + s * w * .52, -t * ky - .002, .0070 + lift(t))
            a = rad(16 * s)
            box(M, (c, vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0), vec(0, 0, 1)), (w * .86, tread, .014), "rubber", TO if t > .1 else FT, .0022, 1, mirror=True)


# ---------------------------------------------------------------- materials ---
PALETTE = dict(paint=((.60, .575, .515), (.46, .435, .380)), second=((.030, .085, .160), (.018, .052, .100)), mark=(.055, .058, .065), mark2=(.62, .60, .53), mark3=None, holds=0.0,
               accent=((.022, .070, .140), (.040, .105, .190)), steel=((.085, .090, .102), (.150, .155, .168)), dark=((.028, .030, .035), (.056, .059, .068)),
               primer=(.070, .060, .052), streak=(.34, (.17, .130, .092)), grime=1.0, dust=.72, aged=(.70, .66, .58), rust=((.150, .048, .014), (.050, .024, .012)), third=None, chip=((.10, .10, .105), (.36, .36, .37)), wear=0.0, burnt=False,
               glow=(.18, .78, 1.0), visor=((.03, .34, .62), (.42, .92, 1.0), (.05, .42, .66)),
               cloth=((.010, .026, .058), (.026, .056, .102), (.060, .100, .155), (.005, .012, .026), (.014, .018, .028)), cloth_mark=(.44, .42, .36),
               trim=((.30, .180, .060), (.56, .390, .160)), trim_metal=.35, matte=.40, matte2=None, suit_k=1.0, shine=((.50, .50, .51), (.34, .34, .35)), brass=((.24, .135, .045), (.46, .295, .110), (.80, .59, .28)), hem=(1.22, .78), thread=(.40, .32, .20), hidebot=((.020, .017, .015), (.060, .046, .036), (.24, .185, .135), (.13, .100, .070)), cloth_glow=None, sash=None, lining=None,
               hide=((.046, .021, .010), (.128, .060, .027), (.27, .150, .078), (.33, .215, .130), (.022, .011, .006)))


def soldier_materials(**colours):
    """All materials of one character. colours override PALETTE."""
    G = {**PALETTE, **colours}
    WEAR = wear_tile()

    def grime(N, cav=0.0, amt=1.0):
        """Dirt in recesses and seams, dust building up toward the boots."""
        n1, n2 = N.noise(26, 5), N.noise(11, 6, .62)
        crev = N.mul(N.step(.88, .38, N.ao(.040)), N.step(.24, .55, n1))
        crev = N.mx(crev, N.mul(cav, N.step(.30, .58, n2)))
        dust = N.mul(N.step(.80, .02, N.xyz()[2]), N.step(.32, .64, n2))
        return N.math("MULTIPLY", N.mx(N.mul(crev, .82), N.mul(dust, G["dust"])), amt, clamp=True)

    def hard(paint=None, paint2=None, steel=G["steel"], shine=G["shine"][0], rough=.40, mark=G["mark"], wear=G["wear"], matte=G["matte"]):
        """One layered armour shader: steel, primer, paint, markings, wear, dirt."""
        def fn(N):
            H, cvx, cav, rim = N.sheet(0)
            trim, accent, decal, glow = N.sheet(1)
            cut, thread, rubber, extra = N.sheet(2)
            if G["burnt"]:
                scuff, run, tone_k, stain = N.sheet(3)
            hair, gouge, chip = N.tile(WEAR, .40)
            hair2, gouge2, chip2 = N.tile(WEAR, .95, (25, 40, 70))
            edge = N.mx(cvx, N.attr("wear"))
            mid, fine, big = N.noise(34, 6, .62), N.noise(130, 4, .6), N.noise(5, 3)
            # --- how hard each spot has been knocked about
            f = N.add(N.add(N.mul(mid, .60), N.mul(fine, .16)), N.add(N.mul(edge, .245), N.mul(N.sub(big, .5), .34)))
            f = N.add(f, N.add(N.mul(N.mx(chip, chip2), .115), N.mul(N.mx(gouge, gouge2), .150)))
            # paint fails first in the band just inside each plate's bare-metal border
            f = N.add(f, N.mul(N.step(2.6, .5, rim), .138))
            if wear:
                f = N.add(f, wear)
            if G["burnt"]:
                # crisp chips in the open field, gathered in patches; scraped lines go to bare metal
                f = N.add(f, N.mul(N.mul(N.step(.40, .85, N.mx(chip, chip2)), N.step(.47, .60, N.noise(6.5, 4, .6))), .15))
                f = N.mx(f, N.mul(scuff, N.add(.56, N.mul(fine, .11))))
            if G["holds"]:                                                  # stencil enamel outlasts the coat under it
                f = N.sub(f, N.mul(decal, G["holds"]))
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
                if G["burnt"]:
                    # each plate its own shade; sun-bleached on top; roller marks; patchy old coat
                    k_ = N.add(N.mul(tone_k, .72), N.mul(N.step(.30, .70, N.noise(7, 6, .68)), .28))
                    old = tuple(c * .62 for c in paint2)
                    aged = G["aged"] if paint == G["paint"][0] else tuple(min(1, c * 1.5) for c in paint)
                    tone = N.mix(N.step(.44, .10, k_), tone, old)
                    tone = N.mix(N.mul(N.step(.50, .92, k_), .80), tone, aged)
                    roll = N.noise(1, 3, .55, N.coords((210, 210, 26)))
                    tone = N.mix(N.mul(N.step(.52, .72, roll), .26), tone, old)
                    tone = N.mix(N.mul(N.step(.57, .63, N.noise(23, 7, .74)), .30), tone, old)
                tone = N.mix(N.mul(accent, .96), tone, N.mix(N.step(.3, .7, mid), *G["accent"]))
                tone = N.mix(N.mul(decal, N.step(.62, .50, f)), tone, mark)
                tone = N.mix(N.mul(N.sub(worn, prim), .35), tone, tuple(min(1, c * 1.18) for c in paint))
                tone = N.mix(N.mul(hair, .38), tone, tuple(c * .55 for c in paint2))
                streak = N.mul(N.step(.54, .74, N.noise(1, 4, .6, N.coords((70, 70, 5)))), N.step(.42, .64, N.noise(5, 2)))
                tone = N.mix(N.mul(streak, G["streak"][0]), tone, G["streak"][1])
                inner = N.mix(N.step(.45, .62, fine), *G["chip"])
                if G["burnt"]:                                          # freshly scraped steel is bright
                    inner = N.mix(N.mul(scuff, .85), inner, N.mix(mid, (.20, .195, .19), (.46, .45, .44)))
                cover = N.mul(N.inv(trim), N.inv(bare))
                pc = N.mix(N.mul(prim, .92), tone, G["primer"])
                pr_ = N.lerp(prim, N.add(matte, N.add(N.mul(N.sub(N.noise(17, 5), .5), .42), N.mul(hair, .15))), .70)
                chipped = N.mul(N.inv(trim), bare)
                col = N.mix(cover, N.mix(chipped, st, inner), pc)
                r = N.lerp(cover, N.lerp(chipped, st_r, N.add(.30, N.mul(fine, .22))), pr_)
                metal = N.inv(cover)
                relief = N.add(relief, N.add(N.mul(cover, .00016), N.mul(N.mul(cover, N.noise(230, 2)), .00003)))
            else:
                col = N.mix(N.mul(decal, N.step(.60, .48, f)), col, (.52, .50, .44))
                metal = N.inv(N.mul(decal, .8))
            if G["burnt"]:
                # heat-tinted welds, then soot blown outward from each hit
                heat = N.mul(thread, N.step(.25, .60, N.add(thread, N.mul(N.sub(mid, .5), .5))))
                col = N.mix(N.mul(heat, .78), col, N.mix(N.step(.45, .90, thread), (.070, .036, .018), (.070, .072, .105)))
                col = N.mix(N.mul(N.step(.90, .97, thread), .85), col, N.mix(fine, (.14, .14, .145), (.36, .355, .35)))
                # rusty water: dark at the core, orange at its edges; spilt oil shines
                wet = N.mul(run, N.add(.45, N.mul(N.noise(60, 5, .65), 1.0)))
                col = N.mix(N.mul(N.step(.10, .55, wet), .80), col, N.mix(N.step(.30, .75, wet), *G["rust"]))
                col = N.mix(N.mul(stain, .72), col, (.020, .013, .008))
                r = N.lerp(N.step(.10, .50, wet), r, .80)
                r = N.lerp(N.mul(stain, .85), r, .24)
                metal = N.mul(metal, N.inv(N.mul(N.mx(N.step(.10, .55, wet), stain), .85)))
                smoke = N.add(.62, N.mul(N.sub(N.noise(19, 7, .74, dist=.5), .5), 2.0))
                soot = N.math("MULTIPLY", N.mul(extra, smoke), 1.0)
                soot = N.math("ADD", N.mul(N.step(.26, .60, soot), .62), N.mul(soot, .42), clamp=True)
                col = N.mix(N.mul(N.step(.04, .55, extra), .50), col, (.120, .050, .016))
                col = N.mix(N.mul(soot, .93), col, (.013, .012, .011))
                r = N.lerp(soot, r, .92)
                metal = N.mul(metal, N.inv(N.mul(soot, .9)))
            # --- rubber inserts, cut lines, dirt
            col = N.mix(rubber, col, (.018, .018, .020))
            metal = N.mul(metal, N.inv(rubber))
            r = N.lerp(rubber, r, .78)
            col = N.mix(N.mul(cut, .88), col, (.008, .008, .010))
            r = N.lerp(cut, r, .85)
            d = grime(N, cav, G["grime"])
            col = N.mix(N.mul(d, .82), col, N.mix(mid, (.055, .042, .030), (.115, .088, .062)))
            r = N.lerp(d, r, .90)
            metal = N.mul(metal, N.inv(N.mul(N.mx(d, cut), .85)))
            h = N.add(N.mul(H, .001), N.add(relief, N.add(N.mul(N.mx(gouge, N.mul(gouge2, .8)), -.00022), N.mul(hair, -.00006))))
            if G.get("settle"):                                         # snow, sand or dust that came down and stayed: (how much, colour)
                up = N.xyz(N.geo.outputs["Normal"])[2]
                q = N.step(.36, .56, N.add(N.mul(up, .60), N.mul(N.sub(N.noise(10, 7, .66), .5), .75)))
                q = N.math("MULTIPLY", N.mx(q, N.mul(d, .75)), G["settle"][0], clamp=True)
                q = N.mul(q, N.inv(N.mul(glow, .9)))
                col = N.mix(q, col, N.mix(mid, tuple(c * .80 for c in G["settle"][1]), G["settle"][1]))
                r, metal, h = N.lerp(q, r, .92), N.mul(metal, N.inv(q)), N.add(h, N.mul(q, N.add(.0011, N.mul(fine, .0005))))
            return dict(color=col, metal=metal, rough=r, height=h, emit=N.mix(glow, (0, 0, 0), G["glow"]), power=5.0, round=.0014)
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
        K = lambda *c: tuple(q * G["suit_k"] for q in c)
        col = N.mix(N.step(.35, .65, n1), K(.026, .029, .036), K(.044, .048, .058))
        col = N.mix(panel, col, K(.017, .018, .022))
        col = N.mix(rib, col, K(.013, .014, .016))
        col = N.mix(N.mul(ridge, .50), col, K(.095, .098, .108))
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
        shine = G.get("polish", 0.0)
        d = grime(N, 0.0, 1.0 - .8 * shine)
        scuff = N.mul(N.mul(N.mx(hair, N.mx(gouge, chip)), N.step(.35, .55, n1)), 1.0 - .75 * shine)
        col = N.mix(n1, *G["hidebot"][:2])
        col = N.mix(N.mul(scuff, .8), col, G["hidebot"][2])
        col = N.mix(N.mul(d, .75), col, G["hidebot"][3])
        grain = N.voronoi(420, "DISTANCE_TO_EDGE")
        crease = N.step(.57, .67, N.noise(1, 4, .6, N.coords((26, 90, 60)), .6))
        return dict(color=col, rough=N.lerp(scuff, N.add(.44 - .24 * shine, N.mul(n2, .26 - .14 * shine)), .8), height=N.add(N.mul(N.step(0, .14, grain), .00022 * (1 - .75 * shine)), N.add(N.mul(crease, -.0009 * (1 - .7 * shine)), N.mul(scuff, -.0002))), round=0)

    def leather(N):
        """Veg-tan straps and pouches: burnished edges, cracks, waxed stitching."""
        H, cvx, cav, rim = N.sheet(0)
        cut, thread, rubber, extra = N.sheet(2)
        hair, gouge, chip = N.tile(WEAR, .28)
        n1, n2 = N.noise(16, 6, .62), N.noise(70, 4)
        edge = N.mx(cvx, N.attr("wear"))
        worn = N.step(.50, .70, N.add(N.mul(edge, .26), N.add(N.mul(n1, .50), N.mul(n2, .22))))
        d = grime(N, cav, .85)
        col = N.mix(n1, *G["hide"][:2])
        burn = N.mul(N.step(.45, .05, rim), .6)
        col = N.mix(burn, col, G["hide"][4])
        col = N.mix(N.mul(worn, .70), col, G["hide"][2])
        col = N.mix(N.mul(N.mx(hair, gouge), .55), col, G["hide"][3])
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
        col = N.mix(N.step(.35, .65, n1), *G["brass"][:2])
        col = N.mix(N.math("MULTIPLY", N.mx(N.mul(edge, .8), hair), .8, clamp=True), col, G["brass"][2])
        col = N.mix(N.mul(N.step(.55, .72, N.noise(30, 5)), .4), col, (.07, .11, .085))
        col = N.mix(N.mul(N.mx(cut, d), .8), col, (.035, .024, .014))
        return dict(color=col, metal=N.inv(N.mul(N.mx(d, cut), .75)), rough=N.lerp(edge, N.add(.30, N.mul(n1, .34)), .20), height=N.add(N.mul(H, .001), N.mul(N.noise(110, 4), .00012)), round=.0008)

    def cloth(N, C=G["cloth"]):
        """Heavy wool twill: sun-faded blue, gold-thread border, mud-stained hem."""
        H, cvx, cav, rim = N.sheet(0)
        trim, accent, decal, glow = N.sheet(1)
        fray, thread, rubber, gone = N.sheet(2)
        x = N.xyz()
        fade = N.step(.36, .70, N.noise(5.5, 6, .62))
        n2 = N.noise(70, 4)
        stain = N.step(.55, .72, N.noise(8, 5, .6, dist=1.2))
        hem = N.step(*G["hem"], N.add(x[2], N.mul(N.sub(N.noise(16, 5), .5), .34)))
        ridge = N.step(.50, .58, N.geo.outputs["Pointiness"])
        valley = N.step(.50, .42, N.geo.outputs["Pointiness"])
        col = N.mix(fade, *C[:2])
        col = N.mix(N.mul(ridge, .40), col, C[2])
        col = N.mix(N.mul(valley, .45), col, C[3])
        col = N.mix(N.mul(stain, .45), col, C[4])
        col = N.mix(N.mul(decal, N.mul(N.step(.30, .56, N.noise(24, 6, .65)), .78)), col, G["cloth_mark"])
        gold = N.mul(accent, N.step(.26, .44, N.noise(38, 5, .65)))
        col = N.mix(N.mul(gold, .92), col, N.mix(n2, *G["trim"]))
        col = N.mix(N.mul(thread, .8), col, G["thread"])
        col = N.mix(N.mul(hem, .62), col, (.046, .035, .025))
        col = N.mix(N.mul(fray, .45), col, (.105, .110, .120))
        uv = N.n("ShaderNodeUVMap", uv_map="Detail").outputs[0]
        sx = N.xyz(uv)
        tw = N.math("SINE", N.add(N.mul(sx[0], 4096 * .9), N.mul(sx[1], 2600)))
        h = N.add(N.mul(H, .001), N.add(N.mul(tw, .00012), N.mul(N.noise(130, 4), .00045)))
        out = dict(color=col, metal=N.mul(gold, G["trim_metal"]), rough=N.lerp(gold, .93, .52), height=h, alpha=N.inv(gone), round=0)
        if G["cloth_glow"]:                                             # conductive thread that carries light
            out.update(emit=N.mix(glow, (0, 0, 0), G["cloth_glow"]), power=5.0)
        return out

    def lining(N):
        """Worn silk with a small woven diamond figure."""
        x = N.xyz(N.n("ShaderNodeUVMap", uv_map="Detail").outputs[0])
        k = 4096 / CANVASES.res * math.pi / .016
        u, v = N.mul(x[0], k), N.mul(N.mul(x[1], k), N.n("ShaderNodeValue", name="SHEET_RATIO").outputs[0])
        fig = N.mul(N.math("SINE", N.add(u, v)), N.math("SINE", N.sub(u, v)))
        fig = N.mul(N.step(.30, .52, N.math("ABSOLUTE", fig)), N.step(.30, .55, N.noise(18, 5, .6)))
        fold = N.step(.50, .42, N.geo.outputs["Pointiness"])
        a, b, c = G["lining"]
        col = N.mix(N.mul(fig, .7), N.mix(N.step(.35, .70, N.noise(6, 5)), a, b), c)
        col = N.mix(N.mul(fold, .5), col, tuple(q * .4 for q in a))
        return dict(alpha=N.inv(N.sheet(2)[3]), color=N.mix(N.mul(grime(N), .4), col, (.045, .036, .028)), rough=N.lerp(fig, .62, .40), height=N.add(N.mul(fig, .00010), N.mul(N.noise(90, 4), .0003)), round=0)

    def rubber(N):
        d = grime(N)
        n1 = N.noise(45, 5)
        return dict(color=N.mix(N.mul(d, .55), N.mix(n1, (.012, .012, .013), (.034, .033, .032)), (.105, .082, .058)), rough=.86, height=N.mul(N.noise(120, 4), .0003), round=.0012)

    def hose(N):
        d = grime(N)
        return dict(color=N.mix(N.mul(d, .6), N.mix(N.noise(40, 4), (.020, .021, .023), (.045, .046, .050)), (.08, .063, .046)), rough=.50, metal=.15, height=N.mul(N.noise(200, 3), .00012), round=0)

    def visor(N):
        core, tick = N.sheet(1)[3], N.sheet(1)[2]
        return dict(color=(.02, .05, .06), rough=.08, emit=N.mix(N.mul(tick, .6), N.mix(core, *G["visor"][:2]), G["visor"][2]), power=5.0, round=0)

    def glow(c):
        return lambda N: dict(color=(.02, .05, .06), rough=.10, emit=c, power=5.0, round=0)

    A, B = "hard", "soft"
    mats = {
        "enamel": material("Enamel", hard(*G["paint"]), A),
        "blue": material("SecondPaint", hard(*G["second"], mark=G["mark2"], matte=G["matte2"] or G["matte"]), A),
        "gun": material("Gunmetal", hard(), A),
        "dark": material("DarkSteel", hard(steel=G["dark"], shine=G["shine"][1], rough=.46), A),
        "brass": material("Brass", brass, A),
        "visor": material("VisorGlow", visor, A),
        "light": material("LightGlow", glow(G["glow"]), A),
        "suit": material("Undersuit", suit, B), "glove": material("Glove", glove, B), "boot": material("BootLeather", boot, B),
        "leather": material("Leather", leather, B), "rubber": material("SoleRubber", rubber, B), "hose": material("Hose", hose, B),
        "cloth": material("CapeCloth", cloth, "cape")}
    if G["sash"]:
        mats["sash"] = material("SashCloth", lambda N: cloth(N, G["sash"]), "cape")
    if G["lining"]:
        mats["lining"] = material("Lining", lining, "cape")
    if G["third"]:
        mats["third"] = material("ThirdPaint", hard(*G["third"], mark=G["mark3"] or G["mark"], wear=G["wear"] + .034), A)
    return mats


# ------------------------------------------------------------------- cloth ---
def cloth_proxy(parts, voxel=.018, push=.007, gap=.006):
    """One sealed, slightly swollen copy of the body for cloth to fall on."""
    bm = bmesh.new()
    for o in parts:
        bm.from_mesh(o.data)
    pm = bpy.data.meshes.new("proxy")
    bm.to_mesh(pm)
    bm.free()
    proxy = bpy.data.objects.new("proxy", pm)
    bpy.context.scene.collection.objects.link(proxy)
    select(proxy)
    m = proxy.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = proxy.modifiers.new("d", "DISPLACE")
    m.strength, m.mid_level = push, 0
    bpy.ops.object.modifier_apply(modifier=m.name)
    proxy.modifiers.new("c", "COLLISION")
    proxy.collision.thickness_outer = gap
    proxy.collision.cloth_friction = 2
    return proxy


def hang_cloth(grid, frames=45, bending=.5, mass=.40, pins=None, grow=0.0, near=.005):
    """Drape a (rows, columns, 3) sheet pinned along its first row, or by `pins`,
    a (rows, columns) array of 0-1. grow: spare cloth that has to fold away."""
    nv, nu = grid.shape[:2]
    faces = [[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]
    me = bpy.data.meshes.new("ClothSim")
    me.from_pydata([tuple(v) for v in grid.reshape(-1, 3)], [], faces)
    ob = bpy.data.objects.new("ClothSim", me)
    bpy.context.scene.collection.objects.link(ob)
    pin = ob.vertex_groups.new(name="pin")
    if pins is None:
        pin.add(list(range(nu)), 1.0, "REPLACE")
        pin.add(list(range(nu, 3 * nu)), .5, "REPLACE")
    else:
        for i, w in enumerate(np.asarray(pins).ravel()):
            if w > 0:
                pin.add([i], float(w), "REPLACE")
    select(ob)
    cl = ob.modifiers.new("Cloth", "CLOTH")
    s, c = cl.settings, cl.collision_settings
    s.vertex_group_mass = "pin"
    s.quality, s.mass, s.air_damping = 5, mass, 1.2
    s.tension_stiffness = s.compression_stiffness = 20
    s.shear_stiffness, s.bending_stiffness = 6, bending
    s.tension_damping = s.compression_damping = 6
    if grow:
        s.shrink_min = -grow
    c.collision_quality, c.distance_min = 2, near
    c.use_self_collision, c.self_distance_min = True, .004
    drape(ob, frames)
    P = np.array([v.co for v in me.vertices]).reshape(nv, nu, 3)
    discard(ob)
    return P


def cloth_sheet(Ms, P, lengths, W, H, art, holes, weights, mat="cloth"):
    """Add a draped sheet to two collectors: Ms[0] at half density, Ms[1] full.
    lengths: metres per column. art(canvas, hem distance, 0-1 across)
    holes(x, hem distance, 0-1 across) > 0 = torn away. weights(point, 0-1 down, x)."""
    nv, nu = P.shape[:2]
    ln = list(lengths)
    a = np.linspace(0, 1, nu)
    x = (a - .5) * W
    can = None
    if CANVASES.on:
        b_, a_ = CANVASES._grid(W, H)
        X, V = np.meshgrid((b_ - .5) * W, 1 - a_)
        ll = np.interp(X, x, np.array(ln))
        poly = np.array([(-W / 2, -H), (W / 2, -H), (W / 2, 0), (-W / 2, 0)])
        can = CANVASES._put(Canvas(X, -V * ll, poly, 1, 77), lambda d: art(d, (1 - V) * ll, X / W + .5))
    for step, M in ((2, Ms[0]), (1, Ms[1])):
        I, J = list(range(0, nu, step)), list(range(0, nv, step))
        Q, ws, uv, px, gone = [], [], [], [], []
        for j in J:
            for i in I:
                v = j / (nv - 1)
                Q.append(P[j, i])
                gone.append(float(holes(np.float64(x[i]), np.float64(ln[i] * (1 - v)), a[i])))
                uv.append((a[i] * W, (1 - v) * H))
                px.append(CANVASES.pixel(a[i] * W, (1 - v) * H, W, H))
                ws.append(weights(P[j, i], v, x[i]))
        w = len(I)
        F = [[j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i] for j in range(len(J) - 1) for i in range(w - 1)]
        F = [f for f in F if min(gone[k] for k in f) < .004]
        q = np.array(Q)[np.array(F)]                                          # its outside looks away from the body
        if (np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]) * (q.mean(1) * vec(1, 1, 0))).sum() < 0:
            F = [f[::-1] for f in F]
        used = sorted({k for f in F for k in f})
        mp = {k: n for n, k in enumerate(used)}
        M.add([Q[k] for k in used], [[mp[k] for k in f] for f in F], [[uv[k] for k in f] for f in F], mat, [ws[k] for k in used], None, False,
              ((can, can), [[px[k] for k in f] for f in F]) if can is not None else None)


def uncrumple(P, top, low, bend=.90):
    """Where cloth has crushed over itself between rows top and low, usually under a pouch, lay those
    columns again as one clean curve from the belt down to the good folds below."""
    P = P.copy()
    nu = P.shape[1]
    d = P[2:] - P[:-2]
    d /= np.linalg.norm(d, axis=2, keepdims=True) + 1e-12
    turn = np.sum(d[2:] * d[:-2], axis=2)[top - 2:low - 2]               # hanging pleats run straight: a sharp bend is a crush
    m = (turn.min(0) < bend) * 1.0
    if not m.any():
        return P
    m = np.array([m[max(0, i - 3):i + 4].max() for i in range(nu)])
    for _ in range(4):
        q = np.pad(m, 1, mode="edge")
        m = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    n = low - top
    a, b = (P[top] - P[top - 2]) / 2 * n, (P[low + 4] - P[low]) / 4 * n
    t = (np.arange(n + 1) / n)[:, None, None]
    H = (2 * t ** 3 - 3 * t ** 2 + 1) * P[top] + (t ** 3 - 2 * t ** 2 + t) * a + (3 * t ** 2 - 2 * t ** 3) * P[low] + (t ** 3 - t ** 2) * b
    P[top:low + 1] += (H - P[top:low + 1]) * m[None, :, None]
    log("cloth laid again in %d of %d columns" % (int((m > .5).sum()), nu))
    return P


def inside_only(back, P, L, cells):
    """Leave out lining faces that would come through their own cloth: in a closed fold there is no room for any."""
    from mathutils.bvhtree import BVHTree
    P, L = np.array(P), np.array(L)
    tree = BVHTree.FromPolygons(P.tolist(), cells)
    keep = []
    for f in back:
        q = L[[i - len(P) for i in f]]
        c = q.mean(0)
        for p in [c, *(c + (q - c) * .7), *(c + ((q + np.roll(q, -1, 0)) / 2 - c) * .8)]:
            loc, n, _i, _d = tree.find_nearest(Vector(p))
            if (Vector(p) - loc).dot(n) > 1e-5 and tree.ray_cast(loc + n * .0012, n, .015)[0] is None:
                break                                                    # through the cloth, and out where it can be seen
        else:
            keep.append(f)
    log("lining: %d of %d faces left out" % (len(back) - len(keep), len(back)))
    return keep


def cloth_panel(Ms, P, flat, art, weights, mat="cloth", lining=None, thick=.0032, centre=(0, 0, 1.2), sewn=False, inside=.62, holes=None, settle=4, rows=None, trim=False):
    """A tailored panel with its own lining and turned edge, for two collectors: Ms[0] half density, Ms[1] full.
    P: draped (rows, columns, 3). flat: the same grid laid out as a paper pattern, (rows, columns, 2) in metres.
    art(canvas) gets canvas.edge[name] = (distance, run) for top, hem, first, last.
    holes(run along the hem, distance from the hem) > 0 = torn away, cloth and lining alike.
    settle: how far the lining smooths out the folds; low for deep pleats.
    rows: for tight upright pleats the light mesh keeps every column and only these rows.
    trim: leave the lining out of folds too tight to hold any.
    sewn: the last row is folded in half and stitched to itself, like the back of a hood."""
    nv, nu = P.shape[:2]
    P = P.copy()
    if sewn:
        P[-1] = (P[-1] + P[-1][::-1] * vec(-1, 1, 1)) / 2
        P[-1, :, 0] = 0
    lo, hi_ = flat.reshape(-1, 2).min(0), flat.reshape(-1, 2).max(0)
    W, H = hi_ - lo
    q = flat - (lo + hi_) / 2
    can = None
    if CANVASES.on:
        b, a = CANVASES._grid(W, H)
        X, Y = np.meshgrid((b - .5) * W, (a - .5) * H)
        ring = np.concatenate([q[0], q[1:, -1], q[-1, :-1][::-1], q[1:-1, 0][::-1]])
        c = Canvas(X, Y, _thin(np.vstack([ring, ring[:1]]), .0004)[:-1], 1, 41)
        c.edge = {n: _seg_dist(c.x, c.y, _thin(e, .0004)) for n, e in (("top", q[0]), ("hem", q[-1]), ("first", q[:, 0]), ("last", q[:, -1]))}

        def tear(d):
            art(d)
            if holes:
                d.hem = d.edge["hem"][0]
                fray(d, holes(d.edge["hem"][1], d.hem))
        can = CANVASES._put(c, tear)
    gone = np.full((nv, nu), -1.0)
    if holes:
        cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[-1], axis=0), axis=1))])
        gone = holes(np.repeat(cum[None, :], nv, 0), np.linalg.norm(q[-1][None] - q, axis=2))
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    if np.sum(N * (P - vec(*centre))) < 0:
        N = -N
    if sewn:
        N[-1] = unit(P[-1].mean(0) - vec(*centre))
    def calm(a):
        for _ in range(settle):
            a = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode="edge")
            a = (a[:-2] + 2 * a[1:-1] + a[2:]) / 4
            a = (a[:, :-2] + 2 * a[:, 1:-1] + a[:, 2:]) / 4
        return a
    Nc = calm(N)
    Nc /= np.linalg.norm(Nc, axis=2, keepdims=True) + 1e-12
    L = calm(P) - Nc * thick
    L -= N * np.maximum(0, .8 * thick - np.sum((P - L) * N, axis=2, keepdims=True))
    e = np.zeros((nv, nu, 1))
    e[0], e[-1], e[:, 0], e[:, -1] = 1, 1, 1, 1                         # at the rim it stays one thickness behind the cloth
    L = L * (1 - e) + (P - N * thick) * e
    flip = np.dot(np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0]), N[0, 0]) > 0
    for step, M in ((2, Ms[0]), (1, Ms[1])):
        I, J = list(range(0, nu, step)), list(range(0, nv, step))
        if rows and step == 2:
            I, J = list(range(nu)), list(rows)
        w, h = len(I), len(J)
        pt = [P[j, i] for j in J for i in I]
        ln_ = [L[j, i] for j in J for i in I]
        uv = [q[j, i] for j in J for i in I]
        px = [CANVASES.pixel(u[0] + W / 2, u[1] + H / 2, W, H) for u in uv]
        ws = [weights(P[j, i], j / (nv - 1), i / (nu - 1)) for j in J for i in I]
        same = list(range(w * h))
        if sewn:
            for i in range(w):
                same[(h - 1) * w + i] = (h - 1) * w + min(i, w - 1 - i)
        cells = [[j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1] for j in range(h - 1) for i in range(w - 1)]
        if not flip:
            cells = [f[::-1] for f in cells]
        k = w * h
        lost = [gone[j, i] >= .004 for j in J for i in I]
        cells = [f for f in cells if not all(lost[i] for i in f)]
        tie = lambda fs: ((can, can), [[px[i % k] for i in f] for f in fs]) if can is not None else None

        def put(faces, uvs, name, V=None):
            """Add faces with their own compact vertex list."""
            real = [[same[i % k] + (k if i >= k else 0) for i in f] for f in faces]
            used = sorted({i for f in real for i in f})
            mp = {i: n for n, i in enumerate(used)}
            M.add([pt[i] if i < k else ln_[i - k] for i in used], [[mp[i] for i in f] for f in real], uvs, name, [ws[i % k] for i in used], None, False, tie(faces))

        out_f, out_uv = list(cells), [[tuple(uv[i]) for i in f] for f in cells]
        if lining:
            # the turned edge runs all the way round and joins cloth to lining
            loop = [i for i in range(w)] + [j * w + w - 1 for j in range(1, h)]
            loop += ([] if sewn else [(h - 1) * w + i for i in range(w - 2, -1, -1)] + [j * w for j in range(h - 2, 0, -1)])
            if sewn:
                loop = [j * w for j in range(h - 1, 0, -1)] + loop
            mid = np.mean(uv, axis=0)
            pairs = list(zip(loop, loop[1:] + ([] if sewn else loop[:1])))
            for a_, b_ in pairs:
                if lost[a_] and lost[b_]:
                    continue
                e = np.array([uv[b_][1] - uv[a_][1], uv[a_][0] - uv[b_][0]])
                e = e / (np.linalg.norm(e) + 1e-9) * thick
                if e @ (uv[a_] - mid) < 0:
                    e = -e
                out_f.append([a_, b_, b_ + k, a_ + k])
                out_uv.append([tuple(uv[a_]), tuple(uv[b_]), tuple(uv[b_] + e), tuple(uv[a_] + e)])
            # wind every edge strip opposite to the face it borders
            run = {(f[n], f[(n + 1) % 4]) for f in cells for n in range(4)}
            for n in range(len(cells), len(out_f)):
                f = out_f[n]
                if (f[0], f[1]) in run:
                    out_f[n], out_uv[n] = f[::-1], out_uv[n][::-1]
        put(out_f, out_uv, mat)
        if lining:
            back = [[i + k for i in (f[0], f[3], f[2], f[1])] for f in cells]      # same diagonal as the cloth
            if trim:
                back = inside_only(back, pt, ln_, cells)
            put(back, [[(-uv[i - k][0] * inside + 3, uv[i - k][1] * inside) for i in f] for f in back], lining)


def pattern(rows, columns, neck, angle, length):
    """Flared pattern piece: part of a ring, `neck` metres along the top edge, opening by `angle` radians.
    length(a): metres from top to hem at 0-1 across."""
    r0 = neck / angle
    out = np.zeros((rows, columns, 2))
    for i in range(columns):
        a = i / (columns - 1)
        q = (a - .5) * angle
        for j in range(rows):
            r = r0 + length(a) * j / (rows - 1)
            out[j, i] = r * math.sin(q), r0 - r * math.cos(q)
    return out


def lay_cloth(proxy, starts, dirs, lengths, rows, off=.006, bend=.030):
    """Start shape for draping: every column walks out from the neckline, hugging the body
    where there is one and falling where there is none."""
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons([v.co[:] for v in proxy.data.vertices], [p.vertices[:] for p in proxy.data.polygons])
    G = np.zeros((rows, len(starts), 3))
    for i, (p, d) in enumerate(zip(starts, dirs)):
        p, d = np.asarray(p, float), unit(d)
        step = lengths[i] / (rows - 1)
        for j in range(rows):
            G[j, i] = p
            q = p + unit(d + vec(0, 0, -1) * step / bend) * step
            loc, n, _, dist = T.find_nearest(Vector(q))
            if loc is not None and float((Vector(q) - loc).dot(n)) < off:
                q = np.array(loc + n * off)
            d = unit(q - p)
            p = p + d * step
    return G


def ease_cloth(P, proxy, weight, steps=10, off=.005, keep=1):
    """Press out creases too small for heavy cloth, then lift it clear of what it lies on.
    weight: 0-1 per point; the first `keep` rows stay where they were sewn."""
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons([v.co[:] for v in proxy.data.vertices], [p.vertices[:] for p in proxy.data.polygons])
    P = P.copy()
    w = np.broadcast_to(np.asarray(weight, float), P.shape[:2]).copy()
    w[:keep] = 0
    for _ in range(steps):
        A = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]], 0)
        A = np.concatenate([2 * A[:, :1] - A[:, 1:2], A, 2 * A[:, -1:] - A[:, -2:-1]], 1)
        m = (A[:-2, 1:-1] + A[2:, 1:-1] + A[1:-1, :-2] + A[1:-1, 2:]) / 4
        P += (m - P) * (.6 * w)[..., None]
    for j in range(P.shape[0]):
        for i in range(P.shape[1]):
            if w[j, i] > 0:
                loc, n, _, dist = T.find_nearest(Vector(P[j, i]))
                if loc is not None and dist < .04:
                    s = float((Vector(P[j, i]) - loc).dot(n))
                    if s < off:
                        P[j, i] += np.array(n) * (off - s)
    return P


def fray(d, holes):
    """Cut the torn shape into a cloth canvas, leaving loose threads in the gaps."""
    H = d.hem
    thr = np.minimum(np.abs(((d.x + .0006 * np.sin(H * 700)) / .0042) % 1.0 - .5) * .0042 - .00045, np.abs((H / .0061) % 1.0 - .5) * .0061 - .00035)
    gone = np.where(holes > 0, np.where((thr < 0) & (holes < .0035 + .0045 * np.abs(np.sin(d.x * 731) * np.sin(H * 613))), 0.0, 1.0), 0.0)
    d.m["extra"] = gone.astype(np.float32)
    d.m["cut"] = (np.exp(-np.maximum(-holes, 0) / .0045) * .8).astype(np.float32)


# ---------------------------------------------------------------- skeleton ---
def soldier_joints(**fit):
    """Bone positions for the left side; fit overrides, e.g. shin_L=(head, tail)."""
    J = {"spine": ((0, .012, .97), (0, .006, 1.06)), "spine.001": ((0, .006, 1.06), (0, .004, 1.18)), "spine.002": ((0, .004, 1.18), (0, .008, 1.30)),
         "spine.003": ((0, .008, 1.30), (0, .016, 1.52)), "spine.004": ((0, .016, 1.52), (0, .008, 1.57)), "spine.005": ((0, .008, 1.57), (0, .000, 1.625)),
         "spine.006": ((0, .000, 1.625), (0, .000, 1.85)), "pelvis.L": ((0, .012, .97), (.10, -.02, 1.06)), "breast.L": ((.08, -.02, 1.38), (.08, -.14, 1.38)),
         "shoulder.L": ((.020, -.010, 1.485), (.176, .010, 1.503)), "upper_arm.L": (SH, EL), "forearm.L": (EL, WR), "hand.L": (WR, WR + HAND * .085 * HK),
         "thigh.L": ((.098, .000, .94), (.115, -.006, .505)), "shin.L": ((.115, -.006, .505), (.126, .014, .105)), "foot.L": ((.126, .014, .105), (.131, -.100, .034)),
         "toe.L": ((.131, -.100, .034), (.131, -.195, .034)), "heel.02.L": ((.085, .080, .0), (.170, .080, .0))}
    J.update({k.replace("_L", ".L"): v for k, v in fit.items()})
    fs = dict(fingers())
    for i, nm in enumerate(("f_index", "f_middle", "f_ring", "f_pinky")):
        p = fs[nm]
        J["palm.0%d.L" % (i + 1)] = (WR + (HAND * .022 + Y_ * (-.018 + .012 * i)) * HK, p[0])
        for k in range(3):
            J["%s.0%d.L" % (nm, k + 1)] = (p[k], p[k + 1])
    for k in range(3):
        J["thumb.0%d.L" % (k + 1)] = (fs["thumb"][k], fs["thumb"][k + 1])
    return {k: (np.asarray(a, float), np.asarray(b, float)) for k, (a, b) in J.items()}


def scale_up(objects, joints, extra, k):
    """Bring the finished character from 1.85 m modelling size to its real height."""
    for o in objects:
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        o.data.vertices.foreach_set("co", co * k)
        o.data.update()
    q = lambda v: tuple(float(c) * k for c in v)
    return {n: (np.asarray(a) * k, np.asarray(b) * k) for n, (a, b) in joints.items()}, [(n, p, q(a), q(b)) for n, p, a, b in extra]


def skin_suit(ob, rig):
    """Smooth weights for the flexible suit from distance to the body bones."""
    names = [b.name for b in rig.data.bones if b.use_deform and not any(k in b.name for k in ("f_", "thumb", "palm", "cape", "breast", "pelvis", "toe", "tabard"))]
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


def _pose_set():
    """Test poses for finding what is never seen: {bone: (axis, degrees), ...}; .L and .R are given separately."""
    x, y, z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    curl = tuple(unit(np.cross(HAND, PALM_N)))
    out = [{}]

    def both(p):                                        # the pose and its mirror image
        q = {}
        for b, turns in p.items():
            q[_flip(b)] = [((a[0], -a[1], -a[2]), g) for a, g in turns]
        out.extend([p, q])

    def fist(s, k):
        c = curl if s == "L" else (curl[0], -curl[1], -curl[2])
        d = {"DEF-%s.0%d.%s" % (f, i, s): [(c, k * (62 if i < 3 else 40))] for f in ("f_index", "f_middle", "f_ring", "f_pinky") for i in (1, 2, 3)}
        return {**d, **{"DEF-thumb.0%d.%s" % (i, s): [(c, k * 22)] for i in (2, 3)}}

    both({"DEF-spine.002": [(z, 10)], "DEF-spine.003": [(z, 10)], "DEF-spine.006": [(z, 45)], "DEF-thigh.L": [(x, -45)], "DEF-shin.L": [(x, 60)], "DEF-thigh.R": [(x, 28)], "DEF-shin.R": [(x, 25)],
          "DEF-upper_arm.L": [(x, 45)], "DEF-forearm.L": [(x, -45)], "DEF-upper_arm.R": [(x, -50)], "DEF-forearm.R": [(x, -90)], "DEF-foot.L": [(x, -18)], "DEF-foot.R": [(x, 28)], "DEF-toe.R": [(x, -32)], **fist("L", 1)})
    both({"DEF-spine.001": [(x, 14)], "DEF-spine.002": [(x, 12)], "DEF-spine.005": [(x, -14)], "DEF-spine.006": [(x, -18)], "DEF-thigh.L": [(x, -88), (z, 14)], "DEF-shin.L": [(x, 112)], "DEF-foot.L": [(x, -24)],
          "DEF-thigh.R": [(x, -70), (z, -14)], "DEF-shin.R": [(x, 105)], "DEF-upper_arm.L": [(x, -88)], "DEF-forearm.L": [(x, -30)], "DEF-upper_arm.R": [(x, -70), (z, 35)], "DEF-forearm.R": [(x, -105)], **fist("R", 1)})
    both({"DEF-spine.001": [(x, -8)], "DEF-spine.002": [(y, 10)], "DEF-spine.003": [(x, -8)], "DEF-spine.006": [(x, 24)], "DEF-shoulder.L": [(y, -14)], "DEF-upper_arm.L": [(y, -105)], "DEF-forearm.L": [(y, -60)],
          "DEF-upper_arm.R": [(y, -35)], "DEF-hand.R": [(x, 35)], "DEF-hand.L": [(y, -35)], "DEF-thigh.L": [(y, -28)], "DEF-thigh.R": [(y, 28)], "DEF-toe.L": [(x, 20)], **fist("L", -.25)})
    both({"DEF-spine.002": [(z, -12), (y, -9)], "DEF-spine.003": [(z, -12)], "DEF-spine.006": [(y, 16), (z, -30)], "DEF-upper_arm.L": [(y, 38)], "DEF-forearm.L": [(y, -100)], "DEF-upper_arm.R": [(y, 95)], "DEF-shoulder.R": [(y, 12)],
          "DEF-hand.L": [(x, -40)], "DEF-hand.R": [(y, 40)], "DEF-thigh.R": [(x, -30), (z, -28)], "DEF-shin.R": [(x, 30)], "DEF-foot.L": [(y, 14)]})
    return out


EXTRA_BONES = {}                              # deform bone -> parent, for parts that move on their own (turret, drill)


def _bone_parent(n, names):
    """Plain body hierarchy for the deform bones (Rigify's own chain runs through control bones)."""
    if n in EXTRA_BONES:
        return EXTRA_BONES[n]
    b, s = (n[4:-2], n[-2:]) if n.endswith((".L", ".R")) else (n[4:], "")
    if b.startswith("cape"):
        return "DEF-spine.003" if b.endswith(".01") else "DEF-%s.0%d" % (b[:-3], int(b[-1]) - 1)
    if s == "" and ".L.0" in b or ".R.0" in b:                          # second half of a limb
        return n[:-4]
    if b.startswith("spine."):
        return "DEF-spine" if b == "spine.001" else "DEF-spine.%03d" % (int(b[-3:]) - 1)
    if b[-3:] in (".02", ".03") and not b.startswith("palm"):
        return "DEF-%s.0%d%s" % (b[:-3], int(b[-1]) - 1, s)
    up = {"thigh": "DEF-spine", "pelvis": "DEF-spine", "shoulder": "DEF-spine.003", "breast": "DEF-spine.003", "shin": "DEF-thigh" + s, "foot": "DEF-shin" + s, "toe": "DEF-foot" + s,
          "upper_arm": "DEF-shoulder" + s, "forearm": "DEF-upper_arm" + s, "hand": "DEF-forearm" + s, "tabard.F.01": "DEF-spine", "tabard.B.01": "DEF-spine"}.get(b)
    if up is None and b != "spine":
        up = "DEF-hand" + s
    return up + ".001" if up and up + ".001" in names and up[4:-2] in ("thigh", "shin", "upper_arm", "forearm") else up


def posed(rig, obs, pose):
    """Vertex positions of every object in a test pose (plain linear skinning)."""
    names = [b.name for b in rig.data.bones if b.use_deform]
    G = {}

    def world(n):
        if n not in G:
            p = _bone_parent(n, names)
            M = world(p) if p else np.eye(4)
            if n in pose:
                h = np.array(rig.data.bones[n].head_local)
                for ax, deg in pose[n]:
                    R = np.eye(4)
                    a, c, s = unit(ax), math.cos(rad(deg)), math.sin(rad(deg))
                    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
                    R[:3, :3] = np.eye(3) * c + s * K + (1 - c) * np.outer(a, a)
                    R[:3, 3] = h - R[:3, :3] @ h
                    M = M @ R
            G[n] = M
        return G[n]

    out = []
    for o in obs:
        n = len(o.data.vertices)
        P = np.empty(n * 3)
        o.data.vertices.foreach_get("co", P)
        P = np.concatenate([P.reshape(-1, 3), np.ones((n, 1))], 1)
        A = np.zeros((n, 4, 4))
        W = np.zeros(n)
        gn = [world(g.name) for g in o.vertex_groups]
        for v in o.data.vertices:
            for g in v.groups:
                A[v.index] += g.weight * gn[g.group]
                W[v.index] += g.weight
        out.append((np.einsum("nij,nj->ni", A, P) / np.maximum(W, 1e-6)[:, None])[:, :3])
    return out


def cull_hidden(rig, obs, swing=(), rays=56, grow=1, whole=(), near=None):
    """Delete faces that nobody can ever see, in any test pose. swing: names of loose
    cloth, which is never trimmed and never counts as cover. whole: covers, but stays whole. near: (point, radius) where people
    look down into an opening: everything stays."""
    from mathutils.bvhtree import BVHTree
    import bmesh
    obs = [o for o in obs if not any(k in o.name for k in swing)]
    first = np.cumsum([0] + [len(o.data.vertices) for o in obs])
    F = [[int(first[i]) + v for v in p.vertices] for i, o in enumerate(obs) for p in o.data.polygons]
    seen = np.zeros(len(F), bool)
    if near:
        mid = np.array([tuple(o.matrix_world @ p.center) for o in obs for p in o.data.polygons])
        seen |= np.linalg.norm(mid - np.asarray(near[0], float), axis=1) < near[1]
    rng = np.random.default_rng(3)
    D = rng.normal(size=(rays, 3))
    D /= np.linalg.norm(D, axis=1)[:, None]
    for pose in _pose_set():
        P = np.concatenate(posed(rig, obs, pose))
        T = BVHTree.FromPolygons(P.tolist(), F)
        for i in np.flatnonzero(~seen):
            q = P[F[i]]
            n = np.cross(q[2] - q[0], q[-1] - q[1])
            ln = np.linalg.norm(n)
            if ln < 1e-12:
                continue
            n, c = n / ln, q.mean(0)
            for n in (n, -n):                                 # thin sheets can be seen from behind too
                dirs = [Vector(d) for d in D[D @ n > .04]]
                if any(T.ray_cast(Vector(p + n * 4e-4), d, 5)[0] is None for p in [c, *(c + (q - c) * .75)] for d in dirs):
                    seen[i] = True
                    break
    start = 0
    for o in obs:
        k = len(o.data.polygons)
        keep = seen[start:start + k].copy()
        start += k
        if any(q in o.name for q in whole):
            continue
        polys = [list(p.vertices) for p in o.data.polygons]
        for _ in range(grow):                           # a safety border round everything visible
            v = np.zeros(len(o.data.vertices), bool)
            for i in np.flatnonzero(keep):
                v[polys[i]] = True
            keep = np.array([v[p].any() for p in polys])
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f, s in zip(list(bm.faces), keep) if not s], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
        log("%s: %d of %d faces can be seen" % (o.name, int(keep.sum()), k))


def finish(R, out_dir, tex):
    """Pack and bake each texture set, swap in the baked materials, export."""
    os.makedirs(out_dir, exist_ok=True)
    rig, obs = R["rig"], []
    if R.get("cull"):
        cull_hidden(rig, [o for ps in R["sets"].values() for o, _ in ps], R["cull"], whole=R.get("whole", ()), near=R.get("open"))
        for name, ps in list(R["sets"].items()):                         # e.g. eyes behind dark goggles: nothing of them is left
            R["sets"][name] = [(o, h) for o, h in ps if len(o.data.polygons)]
            if not R["sets"][name]:
                del R["sets"][name]
    for name, (ob, mat) in R.get("ready", {}).items():                   # arrives with its own finished texture
        ob.name = ob.data.name = name
        ob.data.materials.clear()
        ob.data.materials.append(mat(out_dir))
        bind(ob, rig)
        obs.append(ob)
    for name, parts in R["sets"].items():
        pack_uvs([o for o, _ in parts], .0018)
        cutout = name.endswith(("cape", "tabard", "cloth"))
        reach = R.get("reach", {}).get(name) or ((.006, .018) if cutout else (.008, .024))
        m = baked_material(name, bake_atlas(parts, name, tex, out_dir, alpha=cutout, reach=reach, folds=R.get("folds", ())), R.get("power", {}).get(name, 5.0), cutout)
        m.use_backface_culling = name in R.get("solid", ())                   # closed skins that need no inside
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
    if R.get("shrink"):                                                  # small things are painted large, so that scratches and grain come out finer
        k = Matrix.Scale(R["shrink"], 4)
        rig.data.transform(k)
        for o in obs:
            o.data.transform(k)
            o.data.update()
    polys = sum(len(o.data.polygons) for o in obs)
    tris = sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
    quads = sum(len(p.vertices) == 4 for o in obs for p in o.data.polygons)
    log("polygons %d  triangles %d  quads %.1f%%" % (polys, tris, 100 * quads / polys))
    export_glb(os.path.join(out_dir, "body.glb"), rig, obs)
    return obs
