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
