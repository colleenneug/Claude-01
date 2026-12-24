# rig.py: read a skinned .glb's node tree (names, parents, rest TRS, global rest matrices).
import json, struct
import numpy as np

def q2m(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

def m2q(R):
    t = np.trace(R)
    if t > 0:
        s = np.sqrt(t + 1.0) * 2; w = 0.25 * s
        x = (R[2,1]-R[1,2])/s; y = (R[0,2]-R[2,0])/s; z = (R[1,0]-R[0,1])/s
    elif R[0,0] > R[1,1] and R[0,0] > R[2,2]:
        s = np.sqrt(1.0 + R[0,0] - R[1,1] - R[2,2]) * 2
        w = (R[2,1]-R[1,2])/s; x = 0.25*s; y = (R[0,1]+R[1,0])/s; z = (R[0,2]+R[2,0])/s
    elif R[1,1] > R[2,2]:
        s = np.sqrt(1.0 + R[1,1] - R[0,0] - R[2,2]) * 2
        w = (R[0,2]-R[2,0])/s; x = (R[0,1]+R[1,0])/s; y = 0.25*s; z = (R[1,2]+R[2,1])/s
    else:
        s = np.sqrt(1.0 + R[2,2] - R[0,0] - R[1,1]) * 2
        w = (R[1,0]-R[0,1])/s; x = (R[0,2]+R[2,0])/s; y = (R[1,2]+R[2,1])/s; z = 0.25*s
    q = np.array([x, y, z, w]); return q / np.linalg.norm(q)

def axis_angle(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg)
    K = np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3) + np.sin(t)*K + (1-np.cos(t))*K@K

class Rig:
    def __init__(self, path):
        b = open(path, 'rb').read()
        ln = struct.unpack('<I', b[12:16])[0]
        self.gltf = json.loads(b[20:20+ln])
        self.nodes = self.gltf['nodes']
        self.parent = {}
        for i, n in enumerate(self.nodes):
            for c in n.get('children', []): self.parent[c] = i
        self.by_name = {n.get('name', f'node{i}'): i for i, n in enumerate(self.nodes)}
        self.rest_r = {}; self.rest_t = {}; self.rest_s = {}
        for i, n in enumerate(self.nodes):
            self.rest_r[i] = q2m(n.get('rotation', [0,0,0,1]))
            self.rest_t[i] = np.array(n.get('translation', [0,0,0]), float)
            self.rest_s[i] = np.array(n.get('scale', [1,1,1]), float)
        self.G = {}
        for i in range(len(self.nodes)): self.glob(i)
        self.joints = self.gltf['skins'][0]['joints'] if self.gltf.get('skins') else []

    def local(self, i):
        M = np.eye(4); M[:3,:3] = self.rest_r[i] @ np.diag(self.rest_s[i]); M[:3,3] = self.rest_t[i]; return M

    def glob(self, i):
        if i in self.G: return self.G[i]
        M = self.local(i) if i not in self.parent else self.glob(self.parent[i]) @ self.local(i)
        self.G[i] = M; return M

    def grot(self, i):  # the node's world rotation at rest (scale removed)
        R = self.G[i][:3,:3]
        return R / np.linalg.norm(R, axis=0)

    def pos(self, name): return self.G[self.by_name[name]][:3,3]
    def has(self, name): return name in self.by_name

    def posed_local(self, i, world_delta):
        # The local rotation that turns node i by `world_delta` (a 3x3 rotation
        # in the character's frame) from its rest pose, relative to its parent.
        Rg = self.grot(i)
        return self.rest_r[i] @ (Rg.T @ world_delta @ Rg)

    def to_parent(self, i, world_delta):
        # A movement in the character's frame, as a change of node i's translation.
        if i not in self.parent: return np.asarray(world_delta, float)
        L = self.G[self.parent[i]][:3,:3]
        return np.linalg.solve(L, np.asarray(world_delta, float))
