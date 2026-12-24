# shrink_textures.py in.glb out.glb SIZE : every embedded image scaled down to at most SIZE pixels a side.
import sys, json, struct, subprocess, tempfile, os
src, dst, size = sys.argv[1], sys.argv[2], int(sys.argv[3])
b = open(src, 'rb').read()
jl = struct.unpack('<I', b[12:16])[0]
g = json.loads(b[20:20 + jl])
bin_off = 20 + jl + 8
binlen = struct.unpack('<I', b[20 + jl:24 + jl])[0]
data = b[bin_off:bin_off + binlen]
image_views = {im['bufferView']: im for im in g.get('images', []) if 'bufferView' in im}
out = bytearray()
with tempfile.TemporaryDirectory() as tmp:
    for i, bv in enumerate(g['bufferViews']):
        chunk = data[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
        if i in image_views:
            mime = image_views[i].get('mimeType', 'image/png')
            ext = '.jpg' if 'jpeg' in mime else '.png'
            a, c = os.path.join(tmp, 'in' + ext), os.path.join(tmp, 'out' + ext)
            open(a, 'wb').write(chunk)
            args = ['convert', a, '-resize', f'{size}x{size}>']
            if ext == '.jpg': args += ['-quality', '88']
            subprocess.run(args + [c], check=True)
            chunk = open(c, 'rb').read()
        while len(out) % 4: out += b'\0'
        bv['byteOffset'] = len(out)
        bv['byteLength'] = len(chunk)
        out += chunk
while len(out) % 4: out += b'\0'
g['buffers'] = [{'byteLength': len(out)}]
js = json.dumps(g, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
total = 12 + 8 + len(js) + 8 + len(out)
open(dst, 'wb').write(struct.pack('<III', 0x46546C67, 2, total) + struct.pack('<II', len(js), 0x4E4F534A) + js +
                      struct.pack('<II', len(out), 0x004E4942) + bytes(out))
print(f'{dst}: {total/1e6:.1f} MB')
