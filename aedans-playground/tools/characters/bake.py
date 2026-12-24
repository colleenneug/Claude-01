# bake.py body.glb clip.glb out.glb : the body with the clip's animation inside (for --model previews).
import sys, json, struct
def read(p):
    b = open(p, 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]
    g = json.loads(b[20:20 + jl]); bl = struct.unpack('<I', b[20 + jl:24 + jl])[0]
    return g, bytearray(b[28 + jl:28 + jl + bl])
body, bbin = read(sys.argv[1]); clip, cbin = read(sys.argv[2])
while len(bbin) % 4: bbin.append(0)
off = len(bbin); bbin += cbin
bv0, acc0 = len(body['bufferViews']), len(body['accessors'])
for bv in clip['bufferViews']: bv['byteOffset'] = bv.get('byteOffset', 0) + off; body['bufferViews'].append(bv)
for a in clip['accessors']: a['bufferView'] += bv0; body['accessors'].append(a)
names = {n.get('name'): i for i, n in enumerate(body['nodes'])}
for an in clip['animations']:
    for s in an['samplers']: s['input'] += acc0; s['output'] += acc0
    for c in an['channels']: c['target']['node'] = names[clip['nodes'][c['target']['node']]['name']]
    body.setdefault('animations', []).append(an)
body['buffers'] = [{'byteLength': len(bbin)}]
js = json.dumps(body, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
while len(bbin) % 4: bbin.append(0)
total = 28 + len(js) + len(bbin)
open(sys.argv[3], 'wb').write(struct.pack('<III', 0x46546C67, 2, total) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bbin), 0x004E4942) + bytes(bbin))
