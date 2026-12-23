# ============================================================================
#  MACHINES - shapes and a plain skeleton for things that fly
# ============================================================================
BONES, POSES = {}, []


def machine_rig(name, bones):
    """Small skeleton. bones: [(name, parent or None, head, tail)]; .L bones get a mirrored .R twin."""
    arm = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name + "_rig", arm)
    bpy.context.collection.objects.link(rig)
    select(rig)
    bpy.ops.object.mode_set(mode="EDIT")
    BONES.clear()
    for nm, par, h, t in bones:
        for s in ((1, -1) if nm.endswith(".L") else (1,)):
            n, q = (nm, par) if s == 1 else (_flip(nm), _flip(par) if par else None)
            b = arm.edit_bones.new(n)
            b.head, b.tail = Vector((h[0] * s, h[1], h[2])), Vector((t[0] * s, t[1], t[2]))
            if q:
                b.parent = arm.edit_bones[q]
            BONES[n] = q
    bpy.ops.object.mode_set(mode="OBJECT")
    log("rig:", len(arm.bones), "bones")
    return rig


def _bone_parent(n, names):
    return BONES[n]


def _pose_set():
    return POSES


def weigh(ob, w):
    """Skin a loose mesh with a weight function of position."""
    groups = {}
    for v in ob.data.vertices:
        p = np.array(v.co)
        side = p[0] < 0
        for b, x in w(p * vec(-1, 1, 1) if side else p).items():
            if x > .02:
                groups.setdefault(_flip(b) if side else b, []).append((v.index, x))
    for b, lst in groups.items():
        g = ob.vertex_groups.new(name=b)
        for i, x in lst:
            g.add([i], x, "REPLACE")


class Hoop:
    """Ring-shaped surface. t = degrees round the ring, u = degrees round its section (0 = outward, 90 = along the axis)."""

    def __init__(self, c, axis, R, ra, rb, n=2.4, up=(0, 0, 1)):
        self.c, self.a, self.R, self.ra, self.rb, self.e = vec(*c), unit(vec(*axis)), R, ra, rb, 2.0 / n
        up = vec(*up)
        self.u = unit(up - self.a * np.dot(up, self.a))
        self.v = np.cross(self.a, self.u)

    def dir(self, t):
        return self.u * math.cos(rad(t)) + self.v * math.sin(rad(t))

    def along(self, t):
        return self.v * math.cos(rad(t)) - self.u * math.sin(rad(t))

    def P(self, t, u):
        c, s = math.cos(rad(u)), math.sin(rad(u))
        return self.c + self.dir(t) * (self.R + self.ra * math.copysign(abs(c) ** self.e, c)) + self.a * (self.rb * math.copysign(abs(s) ** self.e, s))

    def C(self, t, u):
        return self.c + self.dir(t) * self.R

    def N(self, t, u):
        return _normal(self, t, u, .4, .5)


def hinge(M, p, ax, r, w, bone, mirror=True, mats=("deep", "steel", "light"), seg=20):
    """Joint drum seen from both ends, with a ring of light in each cap."""
    ax = unit(ax)
    lathe(M, [(r * .80, -w), (r, -w * .80), (r, -w * .34), (r * .88, -w * .26), (r * .88, w * .26), (r, w * .34), (r, w * .80), (r * .80, w)], p, ax, mats[0], bone, seg, mirror)
    for s in (-1, 1):
        lathe(M, [(r * .74, w * .98), (r * .70, w * 1.12), (r * .56, w * 1.12), (r * .52, w * 1.00), (r * .36, w * 1.00), (r * .30, w * 1.22), (r * .06, w * 1.28)], p, ax * s, mats[1], bone, seg, mirror)
        lathe(M, [(r * .52, w * 1.03), (r * .44, w * 1.06), (r * .36, w * 1.03)], p, ax * s, mats[2], bone, seg, mirror, wear=False, caps=(False, False))


class Dish:
    """Round bowl or dome. t = distance from the middle, u = clock angle seen from the front (0 = up).
    k > 0 bulges toward the viewer, k < 0 is hollow like an aerial."""

    def __init__(self, c, k, face=(0, -1, 0), up=(0, 0, 1)):
        self.c, self.k, self.f = vec(*c), k, unit(vec(*face))
        self.up = unit(vec(*up) - self.f * float(np.dot(vec(*up), self.f)))
        self.r = np.cross(self.up, self.f)                              # the viewer's right

    def P(self, t, u):
        return self.c + (self.r * math.sin(rad(u)) + self.up * math.cos(rad(u))) * t - self.f * (self.k * t * t)

    def C(self, t, u):
        return self.P(t, u) - self.f * .1

    def N(self, t, u):
        return unit(self.f + (self.r * math.sin(rad(u)) + self.up * math.cos(rad(u))) * (2 * self.k * t))


# ------------------------------------------------ painted, bolted, human-built ---
def worn(d, name, keep=1.15):
    """Paint rubbed thin in patches."""
    if name not in d.m:
        return
    g, n = d.rng.uniform, np.zeros_like(d.x)
    for f, k in ((38, 1.0), (85, .7), (190, .5), (420, .32)):
        a, b = g(0, 6.28), g(0, 6.28)
        n += k * np.sin(f * (d.x * math.cos(a) + d.y * math.sin(a)) + b + 1.7 * np.sin(f * .6 * (d.y * math.cos(a) - d.x * math.sin(a)) + a))
    d.m[name] = (d.m[name] * np.clip((n / 1.5 + keep) * 2.2, .10, 1)).astype(np.float32)


def panel(line=.0095, trim=.0040, rivet=.022, bolts=.0044, hazard=(), words=(), hits=(), extra=None, age=.8, tint="decal", **k):
    """Bolted training-range panel: stencils, white hazard stripes and paint-round hits."""
    base = art_jog(line, trim, 0, rivet=0, **k)

    def art(d):
        base(d)
        W, H = d.w / 2, d.t / 2
        if rivet:
            q = np.hypot((((d.arc / rivet) % 1.0) - .5) * rivet, d.rim - (line or trim) - .0055)
            d.sink(q - .0036, .0004, .0010)
            d.h += (.0015 * np.sqrt(np.clip(1 - (q / .0028) ** 2, 0, 1))).astype(np.float32)
            d.paint("trim", q - .0022, .5, .0010)
        for cx, cy, w, h, pitch in hazard:
            d.stripes(np.maximum(d.box(cx * W, cy * H, w * d.w, h * d.t), (line or trim) + .0020 - d.rim), pitch, tint)
        for s, x, y, h, r in words:
            d.text(s, x * W, y * H, h, r)
        if extra:
            extra(d)
        worn(d, "decal", 1.30)
        if hazard and tint != "decal":
            worn(d, tint, 1.10)
        if bolts:
            d.bolts((line or trim) + .0060, bolts)
        for cx, cy, r in hits:
            splat(d, cx * W, cy * H, r)
        d.dents(6, (.004, .012), .0006)
        d.scrapes(min(7, int(d.w * d.t * 140)))
        d.aged(age)
    return art


def splat(d, cx, cy, r):
    """Mark of a practice round: a small dent, chipped to metal, with a burnt ring."""
    q = np.hypot(d.x - cx, d.y - cy)
    a = np.arctan2(d.y - cy, d.x - cx)
    e = r * (1 + .22 * np.sin(5 * a + d.rng.uniform(0, 6)) + .14 * np.sin(11 * a + d.rng.uniform(0, 6)))
    d.scorch(cx, cy, r * 2.1)
    d.sink(q - r * .55, .0022, r * .5)
    d.paint("trim", q - e * .62, 1.0, .0012)
