# extract_from_viewer.py viewer.html out/body.glb : the model a Blender session's viewer page carries
# (its base64 GLB), written out, with what it holds: size, triangles, materials, textures, skeleton.
import sys,json,struct,base64,re,os
src,out=sys.argv[1],sys.argv[2]
s=open(src,encoding='utf-8').read()
title=re.search(r'<title>(.*?)</title>',s).group(1)
i=s.index('const B64="')+11; j=s.index('"',i)
b=base64.b64decode(s[i:j]); os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(b)
ln=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+ln]); acc=g['accessors']; bin0=20+ln+8
tris=sum(acc[p['indices']]['count']//3 for m in g['meshes'] for p in m['primitives'])
lo=[1e9]*3; hi=[-1e9]*3
for m in g['meshes']:
  for p in m['primitives']:
    a=acc[p['attributes']['POSITION']]
    lo=[min(x,y) for x,y in zip(lo,a['min'])]; hi=[max(x,y) for x,y in zip(hi,a['max'])]
sizes=set()
for im in g.get('images',[]):
  bv=g['bufferViews'][im['bufferView']]; d=b[bin0+bv.get('byteOffset',0):][:bv['byteLength']]
  if d[:4]==b'\x89PNG': sizes.add(struct.unpack('>II',d[16:24]))
  else:
    k=2
    while k<len(d):
      m=d[k+1]; L=struct.unpack('>H',d[k+2:k+4])[0]
      if m in (0xC0,0xC2): sizes.add(struct.unpack('>HH',d[k+5:k+9])[::-1]); break
      k+=2+L
print(f"{title}: {len(b)/1e6:.1f}MB tris={tris} meshes={len(g['meshes'])} mats={[m.get('name') for m in g['materials']]} glow={[m.get('extensions',{}).get('KHR_materials_emissive_strength',{}).get('emissiveStrength') for m in g['materials']]}")
print(f"   size(m) x={hi[0]-lo[0]:.2f} y={hi[1]-lo[1]:.2f} z={hi[2]-lo[2]:.2f} minY={lo[1]:.2f}  textures={len(g.get('images',[]))} {sorted(sizes)}  anims={[a.get('name') for a in g.get('animations',[])]}")
for sk in g.get('skins',[]):
  print(f"   skeleton {sk.get('name')}: {len(sk['joints'])} bones: {[g['nodes'][k].get('name') for k in sk['joints']]}")
