# ============================================================================
#  UNMASKED - a Strider with the helmet off: the same armour, a real head,
#  and the locking ring the helmet sits on.  The face, the hair and the armour
#  come out as separate objects, so a game can swap one without the others.
# ============================================================================
class HeadOn:
    """Keeps one person's head between the steps of the armour's own recipe."""

    def __init__(self, look, iris, style, size=1.0, lift=0.0, neck=(0, .008, 1.568), collar=None, brim=None, neck_plug=False, opening=.13, wide=False):
        self.look, self.iris, self.style, self.size, self.lift, self.at, self.collar, self.brim = look, iris, style, size, lift, neck, collar, brim
        self.mats, self.own, self.neck_plug, self.plug, self.opening, self.wide = None, [], neck_plug, None, opening, wide

    def read(self):
        """This person's head, moved onto the neck of the suit. The suit's own arms and hands stay as they are."""
        global FINGERS
        keep, f = (SH, EL, WR, HAND, HK), FINGERS
        P = Person(HUMAN_BASE, HUMAN_SHAPE)
        wear_body(P)
        set_arm(*keep)
        FINGERS = f
        N = neck_surface(P)
        a = N.C(.035, 0)                                                  # middle of the neck a little above the collar bone
        to = np.asarray(self.at, float) + vec(0, 0, self.lift)
        move = lambda q: (np.asarray(q, float) - a) * self.size + to
        P.P, P.hairline = move(P.P), move(P.hairline)
        P.J = {n: move(q) for n, q in P.J.items()}
        P.eyes = np.array([[*move(e[:3]), e[3] * self.size] for e in P.eyes])
        self.P = P
        log("neck", a.round(3).tolist(), "->", to.round(3).tolist(), "top", round(float(P.P[:, 2].max()), 3), "neck size", [[round(x, 3) for x in v[3:6]] for v in N.v])
        self.neck = neck_surface_at(N, move, self.size)
        self.cut = to[2]

    def grow(self, mats):
        """Skin, eyes and hair."""
        P, who = self.P, region_masks(HUMAN_MASKS)
        mats["eye"] = eye_material(self.iris)
        self.skin = skin_parts(P, self.look, who, lambda z, t, c: np.zeros(len(c), bool), neck=self.cut - .055)[0]
        o, up = self.neck.C(self.neck.ts[0], 0), unit(vec(0, -.36, 1))

        def throat(c):                                                    # head and neck only: no bare shoulders beside the collar
            s = (c - o) @ up
            return (s > .070 * self.size) | ((s > .012 * self.size) & (np.linalg.norm(c - o - s[:, None] * up, axis=1) < .074 * self.size))
        cut_mesh(self.skin, throat)
        self.tree = tree_of([self.skin])
        E = Mesh()
        eyeballs(E, P, ri=.0056 * self.size)
        self.eyes = E.build("Eyes", mats)
        self.hair, self.sheet = head_of_hair(self.skin, P, self.look, mats, None, self.style)
        self.own = [self.skin, *self.eyes.values()]
        for o in self.own:
            if "skin" in o.name.lower() and "cid" in o.data.attributes:
                o.data.attributes.remove(o.data.attributes["cid"])
        log("head on: %d faces, hair %d" % (sum(len(o.data.polygons) for o in self.own), len(self.hair.data.polygons)))


def neck_surface_at(N, move, k):
    return Limb([(t * k, tuple(move(v[:3])), v[3] * k, v[4] * k, v[5] * k, v[6]) for t, v in zip(N.ts, N.v)], front=(0, -1, 0))


def gaiter(limb, tree, t0, t1, rows=8, nu=72):
    """Stretched cloth round a throat: every ring is pulled straight across the hollows, so nothing shows through."""
    ts, us = np.linspace(t0, t1, rows), np.arange(nu) * 360.0 / nu - 180
    C, G = np.zeros((rows, 3)), np.zeros((rows, nu, 3))
    th = np.radians(us)
    for i, t in enumerate(ts):
        q, T, F, S = limb.frame(t)
        C[i], F, S = q[:3], unit(F), unit(S)
        D = np.cos(th)[:, None] * F + np.sin(th)[:, None] * S
        r = np.full(nu, np.nan)
        for j in range(nu):
            p, reach = Vector(C[i]), 0.0                                  # walk outwards from the middle: the last skin met within reach
            for _ in range(6):
                h = tree.ray_cast(p, Vector(D[j]), .085 - reach)
                if h[0] is None:
                    break
                reach = float(np.linalg.norm(np.array(h[0]) - C[i]))
                r[j] = reach
                p, reach = h[0] + Vector(D[j]) * 1e-4, reach + 1e-4
                if reach > .080:
                    break
        ok = np.isfinite(r)
        r = np.interp(th, th[ok], r[ok], period=2 * math.pi)
        r = np.minimum(r, np.median(r) * 1.45)
        R = r.copy()
        for j in range(nu):
            for m in range(2, nu // 2):
                n_ = (j + m) % nu
                a = th[1] - th[0]
                k = np.arange(1, m)
                v = r[j] * r[n_] * math.sin(m * a) / (r[j] * np.sin(k * a) + r[n_] * np.sin((m - k) * a))
                R[(j + k) % nu] = np.maximum(R[(j + k) % nu], v)
        G[i] = C[i] + D * R[:, None]
        if i in (0, rows // 2, rows - 1):
            log("seal ring", round(float(t), 4), "z", round(float(C[i][2]), 3), "skin front/side/back mm", [round(float(r[(nu // 2 + x) % nu]) * 1000, 1) for x in (0, nu // 4, nu // 2)], "hull", [round(float(R[(nu // 2 + x) % nu]) * 1000, 1) for x in (0, nu // 4, nu // 2)])
    at = lambda t, u: np.array([np.interp(t, ts, C[:, c]) for c in range(3)])
    return Net(G, us, at, True, ts)


def lock_ring(M, H, mats_=("gun", "dark", "enamel"), t=.031, r=1.0, lugs=6):
    """Neck of the suit: a ribbed seal that fits this throat, and the metal ring that the helmet locks to."""
    N, B = gaiter(H.neck, H.tree, .000, .052 * H.size, rows=10), "DEF-spine.004"
    seal = lambda a, b: .0015 * math.cos(a * 6 * 2 * math.pi)
    plate(M, N, (max(t - .030, .001), t + .016), (-180, 180), .0020, .0046, "hose", B, bev=.0014, step=.0028, lip=.002, back=True, h=seal)
    c = [N.P(t, u) for u in range(0, 360, 15)]
    o, up = np.mean(c, 0), unit(vec(0, -.24, 1))
    y = unit(vec(0, -1, 0) - up * float(vec(0, -1, 0) @ up))
    a, b = (max(abs(float(q[0])) for q in c) + .0135) * r, (max(abs(float((q - o) @ y)) for q in c) + .0135) * r
    R = Limb([(-.05, tuple(o - up * .05), a * 1.08, b * 1.08, b * 1.08, 2.0), (-.012, tuple(o - up * .012), a, b, b, 2.0), (.03, tuple(o + up * .03), a, b, b, 2.0)], front=(0, -1, 0))
    plate(M, R, (-.030, -.006), (-180, 180), -.004, .0085, mats_[0], B, bev=.0022, step=.010, lip=.004, back=True, art=art_jog(0, .0018, 0, rivet=.026))
    plate(M, R, (-.0085, .0045), (-180, 180), -.009, .0100, mats_[1], B, bev=.0018, step=.010, lip=.003, back=True)
    for k in range(lugs):                                                 # locking lugs
        u = 360 / lugs * (k + .5)
        plate(M, R, (-.0110, .0060), (u - 11, u + 11), .0010, .0040, mats_[2], B, bev=.0012, step=.008, lip=.003, art=lambda d: d.bolt(0, 0, .0022))
    for u in (0, 180):
        p, x, y_, n = on(R, -.018, u, .0045)
        lathe(M, [(.0050, 0), (.0050, .0030), (.0034, .0038)], p, n, "light" if u == 0 else mats_[1], B, 12, wear=False)


def tuck_in(hair, cover, middle, gap=.0045):
    """Hair under a hood stays under it: strands that reach the cloth are laid flat along its inside."""
    tree, n = tree_of([cover]), 0
    for v in hair.data.vertices:
        d = np.array(v.co) - middle
        r = float(np.linalg.norm(d))
        q = tree.ray_cast(Vector(middle), Vector(d / r), r + gap)
        if q[0] is not None:
            v.co = Vector(middle + d / r * max(q[3] - gap, .05))
            n += 1
    hair.data.update()
    log("hair laid under", cover.name, n, "points")


def bmesh_copy(o):
    """A loose copy of a mesh object, outside every collection."""
    c = o.copy()
    c.data = o.data.copy()
    return c


def take_helmet_off(H, build):
    """Run an armour's own recipe with the helmet left on the shelf and the head put in its place."""
    G = globals()
    was = {n: G[n] for n in ("helmet", "soldier_materials", "undersuit", "make_rig", "cloth_proxy")}
    k = G.get("SIZE", 1.0)

    def materials(**c):
        H.mats = was["soldier_materials"](**c)
        return H.mats

    def open_neck(two):
        z = H.cut - .004
        for o in two:                                                     # clothes end under the ring
            if o is not None and max(v.co[2] for v in o.data.vertices) > z:
                if H.neck_plug and o is two[0]:                           # what is draped later must not fall down the open neck
                    H.plug = bmesh_copy(o)
                if H.wide:                                                # broad flat shoulders: the cloth runs level under the ring and ends inside it
                    for v in o.data.vertices:
                        r = math.hypot(v.co[0], v.co[1] - H.at[1])
                        if r < .125 and v.co[2] > z - .004:
                            v.co[2] = z - .004 + min(v.co[2] - z + .004, .030) * float(smooth(.085, .125, r))
                    cut_mesh(o, lambda c: (np.hypot(c[:, 0], c[:, 1] - H.at[1]) > .046) | (c[:, 2] < z - .03))
                    continue
                cut_mesh(o, lambda c: c[:, 2] < z)
                level_rim(o, [((0, .01, z), (0, 0, 1), .2)], .02)
        return two

    def suit(S, *a, **kw):
        if not hasattr(H, "P"):
            H.S = S
            H.read()
        return open_neck(was["undersuit"](S, *a, **kw))

    def bare(M, S):
        H.grow(H.mats)
        (H.collar or lock_ring)(M, H)

    def proxy(parts, *a, **kw):                                           # hoods still fall as if the helmet were there: room for hair
        if H.brim is None:
            return was["cloth_proxy"](parts, *a, **kw)
        M = Mesh()
        grid_tube(M, loft(H.S["head"], *H.brim, 24, 36, .004), "dark", "x")
        t = [*M.build("brim", H.mats).values()] + ([bmesh_copy(H.plug)] if H.plug else [])
        out = was["cloth_proxy"]([*parts, *t], *a, **kw)
        for o in t:
            discard(o)
        return out

    def rig(name, joints, extra=()):
        hd = H.P.J["head"] * k
        n0 = np.asarray(joints["spine.004"][0], float)
        mid = (n0 + hd) / 2
        joints = {**joints, "spine.004": (n0, mid), "spine.005": (mid, hd), "spine.006": (hd, vec(0, float(hd[1]), float(H.P.P[:, 2].max()) * k))}
        ex = [(n, p, tuple(np.asarray(a) * k), tuple(np.asarray(b) * k)) for n, p, a, b in face_bones(H.P)]
        return was["make_rig"](name, joints, list(extra) + ex)
    class Skull:
        """The bare head, for things that used to hold on to the helmet."""

        def P(self, z, u):
            d = vec(math.sin(rad(u)), -math.cos(rad(u)), 0)
            c = vec(0, float(H.P.J["head"][1]), z)
            q = H.tree.ray_cast(Vector(c + d * .3), Vector(-d), .4)
            return np.array(q[0]) if q[0] is not None else c + d * .07

        def N(self, z, u):
            return vec(math.sin(rad(u)), -math.cos(rad(u)), 0)
    if "coat" in G:
        was["coat"] = G["coat"]
        G["coat"] = lambda S, mats: open_neck(was["coat"](S, mats))
    if "relic" in G:
        was["relic"] = G["relic"]
        G["relic"] = lambda M, HP, S: was["relic"](M, HP, {**S, "head": Skull()})
    finish_ = CANVASES.finish
    CANVASES.finish = lambda obs, ms: finish_(list(obs) + H.own, ms)
    G.update(helmet=bare, soldier_materials=materials, undersuit=suit, make_rig=rig, cloth_proxy=proxy)
    try:
        R = build()
    finally:
        G.update(was)
        del CANVASES.finish
        if H.plug:
            discard(H.plug)
    scale_up(H.own + [H.hair], {}, [], k)
    for o in [o for ps in R["sets"].values() for o, _ in ps if "hood" in o.name.lower()]:
        tuck_in(H.hair, o, np.asarray(H.P.J["head"], float) * k + vec(0, 0, .09 * k))
    who = next(iter(R["sets"])).rsplit("_", 1)[0]
    R["sets"][who + "_skin"] = [(o, None) for o in H.own]
    R["ready"] = {**R.get("ready", {}), who + "_hair": (H.hair, lambda out: hair_material(who + "_hair", strand_images(who + "_hair", H.sheet, out), bool(H.hair.get("both"))))}
    R["parts"] += H.own + [H.hair]
    R["open"] = (np.asarray(H.at, float) * k, H.opening * k)
    if R.get("cull"):
        R["whole"] = tuple(R.get("whole", ())) + ("Head", "Eyes")
    R["power"] = {k: 2.8 for k in R["sets"]}
    return R
