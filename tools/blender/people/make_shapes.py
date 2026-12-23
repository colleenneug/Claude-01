"""Shape the crew's bodies and faces from the free MakeHuman / MPFB base mesh (CC0, free for any use).

    python3 -I make_shapes.py <mpfb2 checkout>/src/mpfb/data [id ...]

Writes base.b85 (faces, texture layout, bone weights: the same for everyone) and <id>.b85 (that
person's own points). build.py copies them into each model script, so the scripts need no add-on."""
import base64, gzip, json, os, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def load_obj(path):
    V, VT, F, g = [], [], [], None
    for l in open(path):
        p = l.split()
        if not p:
            continue
        if p[0] == "v":
            V.append([float(a) for a in p[1:4]])
        elif p[0] == "vt":
            VT.append([float(a) for a in p[1:3]])
        elif p[0] == "g":
            g = p[1]
        elif p[0] == "f":
            F.append(([int(a.split("/")[0]) - 1 for a in p[1:]], [int(a.split("/")[1]) - 1 for a in p[1:]], g))
    return np.array(V), np.array(VT), F


class Shaper:
    def __init__(self, data):
        self.d = data
        self.V, self.VT, self.F = load_obj(data + "/3dobjs/base.obj")
        self.names = {}
        for r, _, fs in os.walk(data + "/targets"):
            for f in fs:
                if f.endswith(".target.gz"):
                    self.names[f[:-10]] = os.path.join(r, f)
        self.cache = {}
        self.groups = json.load(open(data + "/mesh_metadata/basemesh_vertex_groups.json"))
        w = json.load(open(data + "/rigs/rigify/weights.human_toes.json"))["weights"]
        self.W = w

    def target(self, n):
        if n not in self.cache:
            D = np.zeros_like(self.V)
            for l in gzip.open(self.names[n], "rt"):
                p = l.split()
                if len(p) == 4 and p[0].isdigit():
                    D[int(p[0])] = [float(a) for a in p[1:]]
            self.cache[n] = D
        return self.cache[n]

    def body(self, male=.5, age=.5, muscle=.5, weight=.5, height=.5, proportions=.5, race=(0, 0, 1), **k):
        """race: shares of the african, asian and caucasian face targets."""
        def two(v, lo, mid, hi):
            return [(mid, 1 - (v - .5) * 2), (hi, (v - .5) * 2)] if v >= .5 else [(lo, 1 - v * 2), (mid, v * 2)]
        G = [("female", 1 - male), ("male", male)]
        A = [("young", 1 - (age - .5) * 2), ("old", (age - .5) * 2)]
        M, W = two(muscle, "minmuscle", "averagemuscle", "maxmuscle"), two(weight, "minweight", "averageweight", "maxweight")
        H, P = two(height, "minheight", None, "maxheight"), two(proportions, "uncommonproportions", None, "idealproportions")
        X = self.V.copy()
        for g, wg in G:
            for a, wa in A:
                for r, wr in zip(("african", "asian", "caucasian"), race):
                    if wg * wa * wr > 1e-4:
                        X += self.target("%s-%s-%s" % (r, g, a)) * wg * wa * wr
                for m, wm in M:
                    for w, ww in W:
                        q = wg * wa * wm * ww
                        if q < 1e-4:
                            continue
                        X += self.target("universal-%s-%s-%s-%s" % (g, a, m, w)) * q
                        for L in (H, P):
                            for n, wn in L:
                                if n and wn > 1e-4:
                                    t = "%s-%s-%s-%s-%s" % (g, a, m, w, n)
                                    if t in self.names:
                                        X += self.target(t) * q * wn
        for t, v in k.get("face", {}).items():
            for s in (("l-", "r-") if "l-" + t in self.names else ("",)):
                X += self.target(s + t) * v
        for t, v in k.get("unit", {}).items():                                  # expressions
            for s in ([t.replace("#", "left"), t.replace("#", "right")] if "#" in t else [t]):
                X += self.unit(s) * v
        return X

    def unit(self, n):
        k = "unit " + n
        if k not in self.cache:
            keep, self.names[k] = self.names, None
            self.names = {k: self.d + "/targets/expression/units/caucasian/%s.target.gz" % n}
            try:
                self.target(k)
            finally:
                self.names = keep
                self.names.pop(k, None)
        return self.cache[k]

    def joint(self, X, n):
        a, b = self.groups["joint-" + n][0]
        return X[a:b + 1].mean(0)


# Rigify weight groups -> the bones the finished models have
def bone_of(n):
    s = n[-2:] if n.endswith((".L", ".R")) else ""
    b = n
    if n.startswith("DEF-"):
        b = n[4:]
    for lim in ("thigh", "shin", "upper_arm", "forearm"):
        for s in (".L", ".R"):
            if b == lim + s + ".001":
                return "DEF-%s%s.001" % (lim, s)
            if b == lim + s:
                return "DEF-%s%s" % (lim, s)
    if b.startswith(("f_", "thumb", "palm", "hand", "foot", "shoulder", "spine", "toe.")):
        return "DEF-" + b
    if b.startswith("toe"):
        return "DEF-toe" + b[-2:]
    if b.startswith(("pelvis.", "breast.")):
        return "DEF-spine" if b.startswith("pelvis") else "DEF-spine.003"
    if "helper" in b or b.startswith("mhmask"):
        return None
    if b in ("jaw", "jaw_master", "chin", "chin.001", "chin.L", "chin.R", "teeth.B", "tongue", "tongue.001", "tongue.002", "lip.B.L", "lip.B.L.001", "lip.B.R", "lip.B.R.001"):
        return "DEF-jaw"
    return "DEF-spine.006"


def pack(**arrays):
    """Arrays -> one short text."""
    head, blob = [], b""
    for k, a in arrays.items():
        a = np.ascontiguousarray(a)
        head.append([k, a.dtype.str, list(a.shape)])
        blob += a.tobytes()
    h = json.dumps(head).encode()
    return base64.b85encode(zlib.compress(len(h).to_bytes(4, "little") + h + blob, 9)).decode()


STANCE = {"knee": (.115, -.004, .505), "ankle": (.126, .014, .105)}


def finish_shape(S, X):
    """Metres, Z up, facing -Y, 1.85 m tall, feet together under the hips like every other model."""
    f = lambda q: np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1) * .1
    P = f(X)
    body = P[:13380]
    k = 1.85 / (body[:, 2].max() - body[:, 2].min())
    P = P * k
    P[:, 2] -= P[:13380, 2].min()
    J = {n[6:]: P[a:b + 1].mean(0) for n, ((a, b), *_) in S.groups.items() if n.startswith("joint-") and isinstance(S.groups[n][0], list)}
    # move the legs in: one rigid turn for each segment, blended with the skin weights
    W = {}
    for n, l in S.W.items():
        b = bone_of(n)
        if b:
            d = W.setdefault(b, np.zeros(len(P)))
            for i, w in l:
                d[int(i)] += w
    tot = sum(W.values())
    for sd, sg in (("l", 1), ("r", -1)):
        q = ".L" if sg > 0 else ".R"
        hip, knee, ank = J[sd + "-upper-leg"], J[sd + "-knee"], J[sd + "-ankle"]
        toe = J[sd + "-toe-3-1"]
        kn, an = np.array(STANCE["knee"]) * (sg, 1, 1), np.array(STANCE["ankle"]) * (sg, 1, 1)
        kn[2], an[2] = knee[2], ank[2]
        kn[1], an[1] = hip[1] * .3 + knee[1] * .7, ank[1]
        # keep every length
        kn = hip + (kn - hip) / np.linalg.norm(kn - hip) * np.linalg.norm(knee - hip)
        an = kn + (an - kn) / np.linalg.norm(an - kn) * np.linalg.norm(ank - knee)

        def turn(a, b):
            a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
            v, c = np.cross(a, b), a @ b
            K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
            return np.eye(3) + K + K @ K / (1 + c)
        R1, R2 = turn(knee - hip, kn - hip), turn(ank - knee, an - kn)
        yaw = np.arctan2((toe - ank)[0], -(toe - ank)[1]) - .10 * sg                 # toes a touch outwards
        c, s = np.cos(-yaw), np.sin(-yaw)
        R3 = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        w1 = W["DEF-thigh" + q] + W["DEF-thigh%s.001" % q]
        w2 = W["DEF-shin" + q] + W["DEF-shin%s.001" % q]
        w3 = W["DEF-foot" + q] + W["DEF-toe" + q]
        # helper joints and clothes helpers follow the nearest skin
        far = np.flatnonzero(tot < 1e-6)
        D = np.zeros_like(P)
        for w, R, a, b in ((w1, R1, hip, hip), (w2, R2, knee, kn), (w3, R3, ank, an)):
            D += (w / np.maximum(tot, 1e-6))[:, None] * ((P - a) @ R.T + b - P)
        D[far] = 0
        P = P + D
        for n, R, a, b in (("knee", R2, knee, kn), ("ankle", R3, ank, an), *[("toe-%d-%d" % (i, j), R3, ank, an) for i in range(1, 6) for j in (1, 2)], ("foot-1", R3, ank, an), ("foot-2", R3, ank, an)):
            J[sd + "-" + n] = R @ (J[sd + "-" + n] - a) + b
    P[:, 2] -= P[:13380, 2].min()
    return P, J, W, tot


def main():
    from people import FACES, KIT, KIT_BASE, PEOPLE
    S = Shaper(sys.argv[1])
    want = [n for n in sys.argv[2:] if n != "faces"] or ([] if sys.argv[2:] else list(PEOPLE))
    faces = {}
    if "faces" in sys.argv[2:] or not sys.argv[2:]:
        PEOPLE.update(FACES)
        want = ["kit"] + [n for n in want if n != "kit"] + list(FACES)
    body = [f for f in S.F if f[2] == "body"]
    F = np.array([f[0] for f in body], np.uint16)
    T = np.array([f[1] for f in body])
    used, inv = np.unique(T, return_inverse=True)
    uv = np.round(S.VT[used] * 65535).astype(np.uint16)
    neutral, _, W, tot = finish_shape(S, S.body(male=.5, age=.55))
    names = sorted(W)
    top = np.array([W[n][:13380] / np.maximum(tot[:13380], 1e-6) for n in names])
    idx = np.argsort(-top, 0)[:4]
    val = np.take_along_axis(top, idx, 0)
    val = np.round(val / np.maximum(val.sum(0), 1e-6) * 255).astype(np.uint8)
    q = lambda P: np.round((P - (0, 0, .95)) / 2.4 * 65535 + 32767).clip(0, 65535).astype(np.uint16)
    eye = [S.groups["helper-%s-eye" % s][0] for s in "lr"]
    if not sys.argv[2:]:
        txt = pack(faces=F, tex=uv, corner=inv.reshape(F.shape).astype(np.uint16), who=idx.astype(np.uint8), much=val, canon=q(neutral[:13380]))
        open(HERE + "/base.b85", "w").write(json.dumps(names) + "\n" + txt)
        print("base", len(txt))
    shared = None
    for p in want:
        X = S.body(**PEOPLE[p])
        if p in KIT or p in FACES:                                                     # the face is this person's; skull, ears and neck are everybody's
            if shared is None:
                shared = S.body(**KIT_BASE)
            c = (neutral - (0, 0, 1.725)) * 100                          # cm on the average head, eyes at height 0
            up = lambda v, lo, hi: np.clip((v - lo) / (hi - lo), 0, 1) ** 2 * (3 - 2 * np.clip((v - lo) / (hi - lo), 0, 1))
            w = up(-c[:, 1], 2.5, 7.0) * up(-c[:, 2], -7.8, -4.2) * up(c[:, 2], -16.5, -12.0) * (np.abs(c[:, 0]) < 11)
            sk = (w[:13380] < .02) & (c[:13380, 2] > -9) & (np.abs(c[:13380, 0]) < 11)           # lay skull on skull first
            a, b = X[:13380][sk], shared[:13380][sk]
            X = (X - a.mean(0)) * np.sqrt(((b - b.mean(0)) ** 2).sum() / ((a - a.mean(0)) ** 2).sum()) + b.mean(0)
            X = shared + (X - shared) * w[:, None]
        P, J, _, _ = finish_shape(S, X)
        jn = sorted(J)
        eyes = np.array([[*P[a:b + 1].mean(0), np.ptp(P[a:b + 1, 2]) / 2] for a, b in eye])
        if p == "kit":
            base_, K = q(P[:13380]).astype(np.int32), J
        if p in FACES:                                                   # only the steps away from the shared head
            faces[p] = (q(P[:13380]).astype(np.int32) - base_, np.array([J[n] for n in sorted(J)], np.float32), eyes.astype(np.float32))
            print(p, "points moved", int((np.abs(faces[p][0]).max(1) > 1).sum()), "most mm", round(float(np.abs(faces[p][0]).max()) / 65535 * 2400, 1), "joints", round(float(np.abs(faces[p][1] - np.array([K[n] for n in sorted(K)])).max()) * 1000, 1), "eyes", eyes.round(4).tolist())
            continue
        # drop the noise a scan of 1/30 mm cannot show; neighbours differ little, so store steps
        txt = pack(points=q(P[:13380]), joints=np.array([J[n] for n in jn], np.float32), eyes=eyes.astype(np.float32), hair=q(P[18722:19150]))
        open(HERE + "/%s.b85" % p, "w").write(json.dumps(jn) + "\n" + txt)
        print(p, len(txt), "eyes", eyes.round(4).tolist())
    if faces:
        idx_ = np.flatnonzero(np.max([np.abs(d).max(1) for d, _, _ in faces.values()], 0) > 1)
        txt = pack(where=idx_.astype(np.uint16), **{n + "." + k: a for n, (d, j, e) in faces.items() for k, a in (("points", d[idx_].astype(np.int16)), ("joints", j), ("eyes", e))})
        open(HERE + "/faces.b85", "w").write(json.dumps(list(faces)) + "\n" + txt)
        print("faces", len(txt), "points", len(idx_))


if __name__ == "__main__":
    main()
