# anim.py RIG body.glb out_dir: writes idle/walk/run/attack/down .glb clips for a body (and talk, for a person).
# RIG: strider | marauder | thrall | warden | person | conductor | executor | colossus (humanoids), drone | scarab. Bones turn about the character's own axes (x its left,
# y up, z its front) from the rest pose; each clip file is the body's node tree with the
# animation and no mesh (CharacterModels.h).
import sys, json, struct, math, os
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from rig import Rig, m2q, axis_angle

FPS = 30
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def turn(*parts):
    """A world rotation from (axis, degrees) pairs, applied in order."""
    R = np.eye(3)
    for axis, deg in parts:
        if abs(deg) > 1e-6: R = axis_angle(axis, deg) @ R
    return R


class Clip:
    def __init__(self, rig, seconds):
        self.rig, self.seconds = rig, seconds
        self.times = [i / FPS for i in range(int(round(seconds * FPS)) + 1)]
        self.rot = {}    # node -> list of quaternions
        self.trans = {}  # node -> list of translations

    def pose(self, frame_fn):
        for k, t in enumerate(self.times):
            phase = t / self.seconds  # 0..1
            for name, value in frame_fn(phase).items():
                if not self.rig.has(name): continue
                i = self.rig.by_name[name]
                if isinstance(value, tuple) and value[0] == 'move':
                    self.trans.setdefault(i, [None] * len(self.times))[k] = self.rig.rest_t[i] + self.rig.to_parent(i, value[1])
                else:
                    self.rot.setdefault(i, [None] * len(self.times))[k] = m2q(self.rig.posed_local(i, value))
        return self

    def write(self, path):
        rig = self.rig
        g = {'asset': {'version': '2.0', 'generator': 'Erebus Cradle anim.py'}, 'nodes': [], 'scenes': [{'nodes': []}],
             'scene': 0, 'accessors': [], 'bufferViews': [], 'buffers': [], 'animations': []}
        for i, n in enumerate(rig.nodes):
            m = {k: n[k] for k in ('name', 'children', 'translation', 'rotation', 'scale') if k in n}
            g['nodes'].append(m)
        g['scenes'][0]['nodes'] = [i for i in range(len(rig.nodes)) if i not in rig.parent]
        blob = bytearray()

        def add(arr, kind, minmax=False):
            arr = np.asarray(arr, np.float32)
            while len(blob) % 4: blob.append(0)
            off = len(blob); blob.extend(arr.tobytes())
            g['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': arr.nbytes})
            acc = {'bufferView': len(g['bufferViews']) - 1, 'componentType': 5126, 'count': int(arr.shape[0]), 'type': kind}
            if minmax: acc['min'] = [float(arr.min())]; acc['max'] = [float(arr.max())]
            g['accessors'].append(acc); return len(g['accessors']) - 1

        times = add(np.array(self.times), 'SCALAR', True)
        anim = {'name': os.path.splitext(os.path.basename(path))[0], 'samplers': [], 'channels': []}
        for i, qs in self.rot.items():
            qs = [q if q is not None else m2q(rig.rest_r[i]) for q in qs]
            for k in range(1, len(qs)):  # the shorter way round, frame to frame
                if np.dot(qs[k], qs[k - 1]) < 0: qs[k] = -qs[k]
            anim['samplers'].append({'input': times, 'output': add(np.array(qs), 'VEC4'), 'interpolation': 'LINEAR'})
            anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': i, 'path': 'rotation'}})
        for i, ts in self.trans.items():
            ts = [t if t is not None else rig.rest_t[i] for t in ts]
            anim['samplers'].append({'input': times, 'output': add(np.array(ts), 'VEC3'), 'interpolation': 'LINEAR'})
            anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': i, 'path': 'translation'}})
        g['animations'].append(anim)
        while len(blob) % 4: blob.append(0)
        g['buffers'].append({'byteLength': len(blob)})
        js = json.dumps(g, separators=(',', ':')).encode()
        while len(js) % 4: js += b' '
        total = 12 + 8 + len(js) + 8 + len(blob)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, total) + struct.pack('<II', len(js), 0x4E4F534A) + js)
            f.write(struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))


def wave(phase, offset=0.0):
    return math.sin(2 * math.pi * (phase + offset))


# --------------------------------------------------------------------------- humanoids

def rest_arm_angle(rig):
    """How far below horizontal the upper arm points at rest (the A-pose), in degrees."""
    d = rig.pos('DEF-forearm.L') - rig.pos('DEF-upper_arm.L')
    return math.degrees(math.atan2(-d[1], abs(d[0])))


def humanoid(rig, kind):
    """kind: 'strider' | 'marauder' | 'thrall' | 'warden' (the first enemies), 'person' (crew, the
    unmasked Striders, anyone who only stands, walks and talks), or a boss: 'conductor',
    'executor', 'colossus'. Each stands and moves its own way."""
    L, R = '.L', '.R'
    bosses = ('conductor', 'executor', 'colossus')
    heavy = kind in ('warden', 'executor', 'colossus')
    hunch = 14.0 if kind == 'thrall' else 8.0 if kind == 'colossus' else 4.0 if heavy else 0.0 if kind == 'person' else 2.0
    # From the A-pose to the sides. The first four were tuned by eye; the rest
    # bring the arms to about 85 degrees below horizontal from wherever their
    # A-pose leaves them (a boss's plates and drills stay a little out).
    if kind in ('strider', 'marauder', 'thrall', 'warden'):
        arms_down = 32.0 if heavy else 40.0
    else:
        arms_down = max(0.0, (78.0 if kind in bosses else 84.0) - rest_arm_angle(rig))

    def arm_rest(side, extra_out=0.0, forward=0.0, elbow=10.0):
        sgn = 1 if side == L else -1  # +x is the character's left
        return {f'DEF-upper_arm{side}': turn((Z, -sgn * (arms_down - extra_out)), (X, -forward)),
                f'DEF-forearm{side}': turn((X, -elbow))}

    def stance(spine_lean=0.0, sway=0.0, breathe=0.0):
        p = {'DEF-spine.001': turn((X, hunch * 0.4 + spine_lean * 0.5), (Y, sway * 0.5)),
             'DEF-spine.003': turn((X, hunch * 0.6 + spine_lean * 0.5 + breathe), (Y, sway * 0.5)),
             'DEF-spine.005': turn((X, -hunch * 0.5))}  # the head comes back up to look ahead
        return p

    def legs(phase, stride, knee, lift_knee):
        out = {}
        for side, off in ((L, 0.0), (R, 0.5)):
            s = wave(phase, off)                   # +1: this leg forward
            swing = stride * s
            bend = knee * max(0.0, -wave(phase, off + 0.25)) + 4.0  # bends as it passes under, lifting the foot
            out[f'DEF-thigh{side}'] = turn((X, -swing - lift_knee * max(0.0, wave(phase, off - 0.15))))
            out[f'DEF-shin{side}'] = turn((X, bend))
            out[f'DEF-foot{side}'] = turn((X, -bend * 0.4 + swing * 0.3))
        return out

    def idle(ph):
        b = wave(ph)
        p = stance(breathe=1.2 * b, sway=1.0 * wave(ph, 0.25))
        p.update(arm_rest(L, extra_out=1.5 * b)); p.update(arm_rest(R, extra_out=1.5 * b))
        if kind == 'marauder':  # its forearm gun held ready, half raised
            p.update(arm_rest(R, forward=35.0, elbow=55.0))
        if kind in ('warden', 'executor'):
            p.update(arm_rest(R, forward=25.0, elbow=40.0)); p.update(arm_rest(L, forward=20.0, elbow=35.0))
        if kind == 'colossus':  # the drills held low and ready, turning a little
            for side, off in ((L, 0.0), (R, 0.5)):
                p.update(arm_rest(side, forward=30.0 + 4 * wave(ph, off), elbow=45.0, extra_out=6.0))
        if kind == 'conductor':  # arms lifted from the sides, as if about to lead an orchestra
            for side, off in ((L, 0.0), (R, 0.5)):
                p.update(arm_rest(side, forward=18.0 + 6 * wave(ph, off), elbow=35.0 + 8 * wave(ph, off + 0.2), extra_out=25.0))
            p['DEF-spine.005'] = turn((X, -4 + 3 * wave(ph, 0.1)))
        if kind == 'person':  # weight on one leg, then the other, hands loose
            shift = wave(ph * 0.5)
            p['DEF-spine.001'] = turn((Z, 2.0 * shift), (X, 0.6 * b))
            p['DEF-thigh.L'] = turn((Z, 1.5 * shift)); p['DEF-thigh.R'] = turn((Z, 1.5 * shift))
        p['DEF-spine'] = ('move', (0.0, -0.006 * (1 + b), 0.0))
        return p

    def gait(ph, run):
        stride = (36 if run else 28) * (0.75 if heavy else 1.0)
        p = stance(spine_lean=(12 if run else 3) + hunch * 0.2, sway=4 * wave(ph))
        p.update(legs(ph, stride, 60 if run else 35, 18 if run else 6))
        swing = (30 if run else 18) * (0.6 if heavy else 1.0)
        for side, off in ((L, 0.5), (R, 0.0)):  # arms against the legs
            a = arm_rest(side, forward=swing * wave(ph, off) + (15 if run else 0), elbow=(70 if run else 20))
            p.update(a)
        if kind == 'marauder' and not run:
            p.update(arm_rest(R, forward=40.0, elbow=50.0))
        bob = abs(wave(ph * 2)) * (0.05 if run else 0.025) * (0.6 if heavy else 1.0)
        p['DEF-spine'] = ('move', (0.0, bob - (0.03 if run else 0.01), 0.0))
        return p

    def attack(ph):
        p = stance(spine_lean=6.0)
        p.update(arm_rest(L)); p.update(arm_rest(R))
        if kind == 'thrall':  # a two-handed claw swipe, over and down
            k = math.sin(math.pi * min(1.0, ph * 1.4))
            for side in (L, R):
                p.update(arm_rest(side, forward=-30 + 150 * k, elbow=60 - 40 * k, extra_out=10))
            p.update(stance(spine_lean=6 + 22 * k))
        elif kind == 'colossus':  # a drill driven forward, right then left
            for side, off in ((R, 0.0), (L, 0.5)):
                k = math.exp(-((((ph - off) % 1.0) - 0.3) / 0.12) ** 2)
                p.update(arm_rest(side, forward=35 + 55 * k, elbow=60 - 55 * k, extra_out=4))
            p['DEF-spine.003'] = turn((X, hunch * 0.6 + 6), (Y, 14 * wave(ph, 0.05)))
        elif kind == 'conductor':  # both arms sweep up, hold, and cut down: the song strikes
            k = math.sin(math.pi * min(1.0, ph * 1.25))
            for side in (L, R):
                p.update(arm_rest(side, forward=20 + 130 * k, elbow=40 - 30 * k, extra_out=30 - 10 * k))
            p.update(stance(spine_lean=-10 * k))
        elif kind == 'person':  # nobody here fights: a startled step back
            k = math.sin(math.pi * ph)
            p.update(stance(spine_lean=-8 * k))
            for side in (L, R): p.update(arm_rest(side, forward=40 * k, elbow=70 * k))
        else:  # aim the gun arm and fire: a kick at a third of the way in
            kick = math.exp(-((ph - 0.33) / 0.06) ** 2)
            p.update(arm_rest(R, forward=88 - 10 * kick, elbow=5 + 12 * kick, extra_out=-10))
            if kind in ('warden', 'executor'): p.update(arm_rest(L, forward=60, elbow=40, extra_out=-5))
            p['DEF-spine.003'] = turn((X, hunch * 0.6 - 4 * kick), (Y, -8))
        return p

    root = rig.nodes[rig.parent[rig.by_name['DEF-spine']]]['name']  # the armature: every bone hangs off it

    def down(ph):
        # Flat on its back: the whole armature tips over about the feet, a
        # little raised so the back rests on the ground, limbs thrown loose.
        p = {root: turn((X, -84.0)), 'DEF-spine.003': turn((X, -5)), 'DEF-spine.005': turn((X, 15))}
        p.update(arm_rest(L, extra_out=50, elbow=20)); p.update(arm_rest(R, extra_out=35, elbow=40))
        p['DEF-thigh.L'] = turn((X, -12)); p['DEF-shin.L'] = turn((X, 20)); p['DEF-thigh.R'] = turn((X, -4))
        return p, ('move', (0.0, 0.16, 0.0)), root

    def talk(ph):  # a person explaining: one hand, then both, the head nodding along
        p = idle(ph)
        r = 0.5 + 0.5 * wave(ph * 2)
        p.update(arm_rest(R, forward=35 + 15 * r, elbow=75 + 15 * wave(ph * 3), extra_out=-5))
        both = max(0.0, wave(ph, 0.6))
        p.update(arm_rest(L, forward=10 + 35 * both, elbow=20 + 60 * both, extra_out=-3 * both))
        p['DEF-spine.005'] = turn((X, 3 * wave(ph * 4)), (Y, 5 * wave(ph, 0.3)))
        return p

    clips = {'idle': (3.0, idle), 'walk': (1.0, lambda ph: gait(ph, False)), 'run': (0.66, lambda ph: gait(ph, True)),
             'attack': (1.2 if kind not in bosses else 1.6, attack), 'down': (1.0, None, down)}
    if kind == 'person': clips['talk'] = (4.0, talk)
    return clips


# --------------------------------------------------------------------------- the drone

def drone(rig):
    # The ring turns in its own plane, about its own axis (the bone's y, as the
    # Blender session's viewer rolls it), one whole turn a clip so it loops clean.
    ring_axis = rig.grot(rig.by_name['ring'])[:, 1]

    def base(ph, tilt, speed):
        return {'body': turn((X, tilt + 3 * wave(ph, 0.1))), 'ring': turn((ring_axis, 360 * ph)),
                'root': ('move', (0.0, 0.05 * wave(ph), 0.0)),
                'arm.L': turn((Z, 6 * wave(ph, 0.3))), 'arm.R': turn((Z, -6 * wave(ph, 0.3)))}

    def idle(ph): return base(ph, 0, 1)
    def walk(ph): return base(ph, 10, 2)
    def run(ph): return base(ph, 20, 3)

    def attack(ph):
        p = base(ph, 14, 3)
        k = math.sin(math.pi * min(1.0, ph * 1.6))
        p['arm.L'] = turn((X, -70 * k), (Z, 20 * k)); p['arm.R'] = turn((X, -70 * k), (Z, -20 * k))
        p['blade.L'] = turn((X, -40 * k)); p['blade.R'] = turn((X, -40 * k))
        return p

    def down(ph):
        return {'body': turn((X, 70), (Z, 25)), 'root': ('move', (0.0, -0.8, 0.0)), 'arm.L': turn((Z, 40)),
                'arm.R': turn((Z, -40))}

    # 110 degrees a second idling (the viewer's speed), faster on the move and fastest attacking.
    return {'idle': (360 / 110, idle), 'walk': (360 / 220, walk), 'run': (360 / 330, run), 'attack': (0.9, attack),
            'down': (1.0, down)}


# --------------------------------------------------------------------------- the scarab

def scarab(rig):
    """It hovers (Erebus Cradle flies its Scarabs): wing cases open, legs paddling below."""
    legs = [('1', 0.0), ('2', 0.33), ('3', 0.66)]

    def base(ph, rate, lean):
        p = {'body': turn((X, lean + 2 * wave(ph * rate))), 'root': ('move', (0.0, 0.04 * wave(ph * rate), 0.0)),
             'case.L': turn((Z, 38 + 4 * wave(ph * rate * 4)), (X, -8)), 'case.R': turn((Z, -38 - 4 * wave(ph * rate * 4)), (X, -8))}
        for n, off in legs:
            for side, sgn in (('.L', 1), ('.R', -1)):
                s = wave(ph * rate, off + (0.5 if side == '.R' else 0.0))
                p[f'thigh{n}{side}'] = turn((Y, sgn * 14 * s), (Z, sgn * 22))  # tucked up, paddling
                p[f'shin{n}{side}'] = turn((Z, sgn * (30 + 10 * s)))
        p['jaw.L'] = turn((Y, 6 * wave(ph * rate * 2))); p['jaw.R'] = turn((Y, -6 * wave(ph * rate * 2)))
        return p

    def attack(ph):
        p = base(ph, 2, 18)
        k = math.sin(math.pi * min(1.0, ph * 2.0))
        p['head'] = turn((X, 20 * k)); p['jaw.L'] = turn((Y, 35 - 50 * k)); p['jaw.R'] = turn((Y, -35 + 50 * k))
        return p

    def down(ph):
        p = {'body': turn((Z, 170)), 'root': ('move', (0.0, -0.1, 0.0)), 'case.L': turn((Z, 5)), 'case.R': turn((Z, -5))}
        for n, _ in legs:
            for side, sgn in (('.L', 1), ('.R', -1)):
                p[f'thigh{n}{side}'] = turn((Z, sgn * 45)); p[f'shin{n}{side}'] = turn((Z, sgn * 70))
        return p

    return {'idle': (1.2, lambda ph: base(ph, 1, 0)), 'walk': (0.6, lambda ph: base(ph, 1, 8)),
            'run': (0.4, lambda ph: base(ph, 1, 15)), 'attack': (0.7, attack), 'down': (1.0, down)}


# --------------------------------------------------------------------------- spinners

# Machines whose parts turn (the training drone's fan, the resonance tap's
# rings, the relay mast's dishes): each named bone turns about its own length
# (a Blender bone's y) this many whole turns per clip; the body bobs.
SPINNERS = {
    'target': {'fan': 6, 'fin.L': 0, 'fin.R': 0},
    'tap': {'ring1': 1, 'ring2': -2, 'ring3': 3},
    'mast': {'dish1': 1, 'dish2': -1, 'fan': 8},
}


def spinner(rig, kind):
    turns = SPINNERS[kind]
    bob_bone = 'body' if rig.has('body') else None

    def frame(ph, speed):
        p = {}
        for bone, n in turns.items():
            if not rig.has(bone) or n == 0: continue
            axis = rig.grot(rig.by_name[bone])[:, 1]
            p[bone] = axis_angle(axis, 360.0 * n * speed * ph)
        if bob_bone: p[bob_bone] = ('move', (0.0, 0.05 * wave(ph), 0.0))
        if kind == 'target':  # its fins rock a little as it hangs there
            for side, off in (('fin.L', 0.0), ('fin.R', 0.5)):
                if rig.has(side): p[side] = turn((X, 6 * wave(ph, off)))
        return p

    return {'idle': (4.0, lambda ph: frame(ph, 1)), 'walk': (4.0, lambda ph: frame(ph, 1)),
            'run': (4.0, lambda ph: frame(ph, 1)), 'attack': (2.0, lambda ph: frame(ph, 2))}


def main():
    kind, body, out = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    rig = Rig(body)
    if kind == 'drone': clips = drone(rig)
    elif kind == 'scarab': clips = scarab(rig)
    elif kind in SPINNERS: clips = spinner(rig, kind)
    else: clips = humanoid(rig, kind)
    for name, spec in clips.items():
        if len(spec) == 3:  # humanoid down: (seconds, None, fn -> (pose, lie, node lie moves))
            seconds, _, fn = spec
            c = Clip(rig, seconds).pose(lambda ph, fn=fn: dict(fn(ph)[0]))
            _, lie, who = fn(0.0)
            i = rig.by_name[who]
            c.trans[i] = [rig.rest_t[i] + rig.to_parent(i, lie[1])] * len(c.times)
        else:
            seconds, fn = spec
            c = Clip(rig, seconds).pose(fn)
        c.write(os.path.join(out, name + '.glb'))
    print(out, sorted(os.listdir(out)))


if __name__ == '__main__':
    main()
