# lowmake.py in.glb out.glb [target] : light copy with the same skeleton, UVs, materials and textures
import bpy,sys,os,numpy as np,bmesh
src,dst,target=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 15000
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.type=='MESH' and 'Icosphere' in o.name: bpy.data.objects.remove(o)
ms=[o for o in bpy.data.objects if o.type=='MESH']; tri=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
full={o.name:tri(o) for o in ms}; size=max(max(o.dimensions) for o in ms)
def islands(me):
    n=len(me.vertices); E=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); lab=np.arange(n)
    while True:
        m=np.minimum(lab[E[:,0]],lab[E[:,1]]); new=lab.copy(); np.minimum.at(new,E[:,0],m); np.minimum.at(new,E[:,1],m); new=new[new]
        if (new==lab).all(): return lab
        lab=new
def weld(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bm.to_mesh(o.data); bm.free()
def drop(o,verts):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in verts],context='VERTS'); bm.to_mesh(o.data); bm.free()
hair=[o for o in ms if 'hair' in o.name.lower()]; ref={}
for o in ms:
    r=o.copy(); r.data=o.data.copy(); bpy.context.scene.collection.objects.link(r); r.modifiers.clear(); r.hide_render=True; ref[o.name]=r
    weld(o)
from mathutils.bvhtree import BVHTree
# tiny loose bits (rivets, screws) vanish first: they are still painted into the normal map nearby
for o in ms:
    if o in hair: continue
    me=o.data; lab=islands(me); co=np.array([v.co for v in me.vertices]); u,inv,cnt=np.unique(lab,return_inverse=True,return_counts=True)
    lo=np.full((len(u),3),9e9); hi=-lo; np.minimum.at(lo,inv,co); np.maximum.at(hi,inv,co); d=np.linalg.norm(hi-lo,axis=1)
    gone=np.flatnonzero((d<size*float(os.environ.get('TINY','.0075')))[inv]); 
    if len(gone) and len(gone)<len(co): drop(o,gone)
    print('LM',o.name,'tris',full[o.name],'pieces',len(u),'tiny dropped',int((d<size*.0075).sum()),'->',tri(o))
hs=float(os.environ.get('HAIR','.20')); th=int(target*hs) if hair else 0
arm=next((o for o in bpy.data.objects if o.type=='ARMATURE'),None); HEAD=None
if arm:
    J=[(b.name,np.array(arm.matrix_world@((b.head_local+b.tail_local)/2))) for b in arm.data.bones]; HEAD=next((q for n,q in J if n in('DEF-spine.006','DEF-head')),None)
K=max(size,.3)/1.8
def comb(o,want):                                                # hair: every strand becomes a clean strip with fewer rows; if that is not enough, fewer and wider strands
    me=o.data; n=len(me.vertices); lab=islands(me); u,inv=np.unique(lab,return_inverse=True); S=len(u); co=np.array([v.co for v in me.vertices]); g=np.random.default_rng(3)
    lo=np.full((S,3),9e9); hi=-lo; np.minimum.at(lo,inv,co); np.maximum.at(hi,inv,co); d=np.linalg.norm(hi-lo,axis=1)/K; mid=(lo+hi)/2
    L=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',L); uv=np.empty(len(L)*2); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    a,b=np.full((n,2),9e9),np.full((n,2),-9e9); np.minimum.at(a,L,uv); np.maximum.at(b,L,uv); split=np.zeros(S,bool); np.logical_or.at(split,inv,(b-a).max(1)>1e-4); vu=(a+b)/2     # one texture place per point = a flat card
    mem=[[] for _ in range(S)]; [mem[k].append(i) for i,k in enumerate(inv)]; rows=[None]*S; ok=np.zeros(S,bool)
    for k in range(S):
        if split[k]: continue
        r=sorted({round(float(vu[i,1]),4) for i in mem[k]}); q={v:sorted([i for i in mem[k] if round(float(vu[i,1]),4)==v],key=lambda i:vu[i,0]) for v in r}
        if 2<=len(r)<=24 and len({len(x) for x in q.values()})==1 and len(q[r[0]])>=2: rows[k]=[q[v] for v in r]; ok[k]=True
    eyes=[q for nm,q in J if 'eye' in nm.lower()]; brow=np.zeros(S,bool)
    for e in eyes: brow|=(np.linalg.norm(mid-e,axis=1)<.042*K)&(d<.03)
    beard=np.zeros(S,bool)
    if eyes: e=np.mean(eyes,0); beard=(mid[:,2]<e[2]-.02*K)&(mid[:,1]<e[1]+.085*K)
    T=np.bincount(inv[L[np.array([p.loop_start for p in me.polygons])]],minlength=S); short=ok&~brow&(d<.025); long_=ok&~brow&~short; rest=~ok
    if ok.sum()<.3*S and T[ok].sum()<.3*T.sum(): return False
    left=want-2*int((brow&ok).sum()); fr=T[rest].sum()/max(T[rest].sum()+T[long_].sum(),1); 
    for plan in ((5,7,10),(4,6,8),(3,4,6),(3,3,6),(2,3,6),(2,3,5)):
        R=np.where(short|brow,2,np.where(d<.05,plan[0],np.where(d<.1,plan[1],plan[2]))); need=2*(R-1); NL=need[long_].sum(); NS=2*short.sum(); room=left*(1-(.72*fr if rest.any() else 0)); ls=max(.52*room,room-NS) if short.any() else room
        if NL<=ls: break
    kl=min(1,ls/max(NL,1)); ks=min(1,max(room-min(NL,ls),0)/max(NS,1)); keep=np.ones(S,bool); wide=np.ones(S)
    for cl,k,top,pw in ((long_,kl,1.6,.7),(short,ks,2.4,.55)):
        idx=np.flatnonzero(cl)
        if len(idx) and k<1:
            pr=np.ones(len(idx))
            if cl is short: pr=d[idx]**1.5*np.where(beard[idx],3.,1.)              # stubble is painted on the skin too: beard and longer strands first
            pr=pr/pr.sum(); x=np.setdiff1d(idx,g.choice(idx,int(len(idx)*k),replace=False,p=pr)); keep[x]=False; wide[idx]=min(top,k**-pw)
    me.attributes.new('LMr','FLOAT','POINT').data.foreach_set('value',rest[inv].astype(float))
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); ul=bm.loops.layers.uv.active; tm={}; gone=[]
    for k in range(S):
        if not keep[k]: gone+=[bm.verts[i] for i in mem[k]]; continue
        if not ok[k]: continue
        q=rows[k]; m=min(R[k],len(q)); at=sorted({int(round(t)) for t in np.linspace(0,len(q)-1,m)})
        cc=np.array([co[r_].mean(0) for r_ in q]); up=np.zeros((len(q),3)); cn=np.zeros(len(q))
        for a_,b_ in zip(at[:-1],at[1:]):                                 # a straight piece would cut the corner into the head: lift both ends by what it cuts
            if b_-a_<2: continue
            t_=np.linspace(0,1,b_-a_+1)[1:-1,None]; dv=cc[a_+1:b_]-(cc[a_]*(1-t_)+cc[b_]*t_); v_=dv[np.linalg.norm(dv,axis=1).argmax()]
            for z in (a_,b_): up[z]+=v_; cn[z]+=1
        up=up/np.maximum(cn,1)[:,None]*.75
        for ri,r_ in enumerate(q):
            for i in r_: bm.verts[i].co=cc[ri]+(co[i]-cc[ri])*wide[k]+up[ri]
        for ri,r_ in enumerate(q):
            t=min(at,key=lambda z:abs(z-ri))
            for ci,i in enumerate(r_):
                w_=q[t][0 if ci<len(r_)/2 else -1] if ci in (0,len(r_)-1) or R[k]<=9 else q[t][ci]
                if w_!=i: tm[bm.verts[i]]=bm.verts[w_]
    for v,w_ in tm.items():
        for l in v.link_loops: l[ul].uv=vu[w_.index]
    bmesh.ops.weld_verts(bm,targetmap=tm); bmesh.ops.delete(bm,geom=[v for v in gone if v.is_valid],context='VERTS'); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
    print('LM comb',o.name,'strands',S,'long',int(long_.sum()),'kept %.2f'%kl,'short',int(short.sum()),'kept %.2f'%ks,'brows',int(brow.sum()),'braids',int(rest.sum()),'tris',tri(o),'want',want); return True
if hair and sum(len(np.unique(islands(o.data))) for o in hair)>2500: th=int(th*1.65); target+=1000          # cropped sides and beards need more
small=[o for o in ms if o not in hair and tri(o)<400]; bodies=[o for o in ms if o not in hair and o not in small]; now={o.name:tri(o) for o in bodies}
def squeeze(o,want,free=None):                                   # collapse edges until `want` triangles are left; free: only these vertices may move
    n=tri(o)
    if want>=n: return
    m=o.modifiers.new('d','DECIMATE'); m.ratio=max(want/n,.0005); m.use_collapse_triangulate=True; bpy.context.view_layer.objects.active=o
    if free is not None:
        g=o.vertex_groups.new(name='LMfree'); g.add([int(i) for i in np.flatnonzero(free)],1.0,'REPLACE'); m.vertex_group='LMfree'; m.vertex_group_factor=1
    while o.modifiers[0]!=m: bpy.ops.object.modifier_move_up(modifier=m.name)
    bpy.ops.object.modifier_apply(modifier=m.name)
    if free is not None: o.vertex_groups.remove(o.vertex_groups['LMfree'])
def decimate(o,want):
    near=lambda: np.linalg.norm(np.array([o.matrix_world@v.co for v in o.data.vertices])-HEAD,axis=1)<size*.085
    count=lambda k: sum(len(p.vertices)-2 for p in o.data.polygons if all(k[i] for i in p.vertices))
    if HEAD is None or o in hair: return squeeze(o,want)
    k=near(); h=count(k); n=tri(o)
    if h<60 or n-h<60: return squeeze(o,want)
    f=.40 if 'skin' in o.name else 2.2; hw=min(want*h*f/(h*f+n-h),h); bw=want-hw        # the head gets its own share of the budget
    squeeze(o,h+bw,~k); k=near(); squeeze(o,hw+tri(o)-count(k),k)
    print('LM split',o.name,'head',h,'->',int(hw),'rest',n-h,'->',int(bw))
# small parts (lamps, dials, buckles) are blown up while edges collapse, so that they keep their round shape, then shrunk back
POW,TOP=float(os.environ.get('POW','.45')),float(os.environ.get('TOP','3.2'))
PIX={}
def lit(o):                                                      # how much each corner glows, read from the emission picture
    m=o.data.materials[0] if o.data.materials else None
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m and m.use_nodes else None
    if not b or not b.inputs['Emission Color'].links: return None
    im=None; todo=[b.inputs['Emission Color'].links[0].from_node]
    while todo and im is None:
        n=todo.pop()
        if n.type=='TEX_IMAGE': im=n.image
        else: todo+=[l.from_node for i in n.inputs for l in i.links]
    if im is None: return None
    if im.name not in PIX:
        w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); PIX[im.name]=a.reshape(h,w,4)[...,:3].max(-1)
    a=PIX[im.name]; h,w=a.shape; uv=np.empty(len(o.data.loops)*2); o.data.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); return a[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
def blow(o):
    me=o.data; lab=islands(me); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); u,inv=np.unique(lab,return_inverse=True)
    lo=np.full((len(u),3),9e9); hi=-lo; np.minimum.at(lo,inv,co); np.maximum.at(hi,inv,co); d=np.linalg.norm(hi-lo,axis=1); c=(lo+hi)/2; s=np.clip((size*.14/np.maximum(d,1e-6))**POW,1,TOP)
    g=lit(o)
    if g is not None:                                            # lamps and eyes are what people look at
        k=np.zeros(len(u)); w=np.zeros(len(u)); L=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',L); np.add.at(k,inv[L],g); np.add.at(w,inv[L],1); s*=np.where((k/np.maximum(w,1)>.12)&(d<size*.12),2.6,1)
    me.attributes.new('LMc','FLOAT_VECTOR','POINT').data.foreach_set('vector',c[inv].ravel()); me.attributes.new('LMs','FLOAT','POINT').data.foreach_set('value',s[inv]); me.vertices.foreach_set('co',(c[inv]+(co-c[inv])*s[inv][:,None]).ravel()); me.update()
def shrink(o):
    me=o.data; n=len(me.vertices); co,c,s=np.empty(n*3),np.empty(n*3),np.empty(n); me.vertices.foreach_get('co',co); me.attributes['LMc'].data.foreach_get('vector',c); me.attributes['LMs'].data.foreach_get('value',s); co,c=co.reshape(-1,3),c.reshape(-1,3)
    me.vertices.foreach_set('co',(c+(co-c)/s[:,None]).ravel())
    for a in ('LMc','LMs'): me.attributes.remove(me.attributes[a])
    me.update()
left=target-th-sum(tri(o) for o in small); wt={o.name:now[o.name]*(1.1 if 'skin' in o.name else 1.0) for o in bodies}
area={o.name:sum(p.area for p in o.data.polygons)+1e-9 for o in bodies}; AR=float(os.environ.get('AREA','.35')); TW,TA=sum(wt.values()),sum(area.values())
wt={n:(wt[n]/TW)**(1-AR)*(area[n]/TA)**AR if 'skin' not in n else wt[n]/TW for n in wt}           # big smooth cloth needs its share too
def together(obs,want):                                          # reduce several meshes as one, so that triangles go where the shape needs them
    if len(obs)==1: blow(obs[0]); decimate(obs[0],want); shrink(obs[0]); return
    cp=[]
    for k,o in enumerate(obs):
        blow(o); c=o.copy(); c.data=o.data.copy(); bpy.context.scene.collection.objects.link(c); cp.append(c)
        a=c.data.attributes.new('LMo','INT','FACE'); a.data.foreach_set('value',[k]*len(c.data.polygons))
        while len(c.data.uv_layers)>1: c.data.uv_layers.remove(c.data.uv_layers[-1])
        c.data.uv_layers[0].name='LMuv'
    with bpy.context.temp_override(active_object=cp[0],object=cp[0],selected_objects=cp,selected_editable_objects=cp): bpy.ops.object.join()
    j=cp[0]; j.name='LMall'; decimate(j,want); lab=np.empty(len(j.data.polygons),int); j.data.attributes['LMo'].data.foreach_get('value',lab); names=[g.name for g in j.vertex_groups]
    for k,o in enumerate(obs):
        me=j.data.copy(); bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.flatnonzero(lab!=k)],context='FACES'); bm.to_mesh(me); bm.free()
        old=o.data; uv=old.uv_layers[0].name; mats=[m for m in old.materials]; me.uv_layers[0].name=uv; me.materials.clear(); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',[0]*len(me.polygons)); me.attributes.remove(me.attributes['LMo'])
        nm=old.name; o.vertex_groups.clear(); o.data=me; bpy.data.meshes.remove(old); me.name=nm; o.vertex_groups.clear() if False else None
        for n in names: o.vertex_groups.new(name=n) if n not in o.vertex_groups else None
        shrink(o)
    bpy.data.objects.remove(j)
soft=[o for o in bodies if any(k in o.name.lower() for k in ('skin','robe','cape','cloak'))]   # skin and big hanging cloth keep a share of their own
soft=soft if len(soft)<len(bodies) else []
hard=[o for o in bodies if o not in soft]
for o in soft: blow(o); decimate(o,left*wt[o.name]/sum(wt.values())); shrink(o)
if hard: together(hard,left*sum(wt[o.name] for o in hard)/sum(wt.values()))
for o in hair:
    want=int(th*full[o.name]/sum(full[h.name] for h in hair))
    if tri(o)<=want: continue
    if not comb(o,want): decimate(o,want); continue
    r=np.empty(len(o.data.vertices)); o.data.attributes['LMr'].data.foreach_get('value',r); o.data.attributes.remove(o.data.attributes['LMr'])
    if (r>.5).any() and tri(o)>want: squeeze(o,want,r>.5)                 # braids and tubes take what is left
# shade it like the full model, so the baked normal map still fits: nearest point on the matching side only
from mathutils.bvhtree import BVHTree
for o in ms:
    r=ref[o.name].data; r.calc_loop_triangles(); T=np.empty(len(r.loop_triangles)*3,int); r.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3); VI=np.empty(len(r.loops),int); r.loops.foreach_get('vertex_index',VI); RV=np.empty(len(r.vertices)*3); r.vertices.foreach_get('co',RV); RV=RV.reshape(-1,3)
    CN=np.empty(len(r.loops)*3); r.corner_normals.foreach_get('vector',CN); CN=CN.reshape(-1,3); tv=VI[T]; tree=BVHTree.FromPolygons(RV.tolist(),tv.tolist()); FN=np.cross(RV[tv[:,1]]-RV[tv[:,0]],RV[tv[:,2]]-RV[tv[:,0]]); FN/=np.linalg.norm(FN,axis=1,keepdims=True)+1e-20
    me=o.data; out=np.zeros((len(me.loops),3)); own=np.empty(len(me.loops)*3); me.corner_normals.foreach_get('vector',own); own=own.reshape(-1,3); miss=0; cache={}
    for p in me.polygons:
        fn=np.array(p.normal); c=np.array(p.center)
        for li in p.loop_indices:
            q=np.array(me.vertices[me.loops[li].vertex_index].co); q=q+(c-q)*.02; best=None
            for rad in (.002,.006,.016,.04):
                k=[(h[3],h[2],h[0]) for h in tree.find_nearest_range(q.tolist(),rad*max(size,.3)/1.8) if FN[h[2]]@fn>.25]
                if k: best=min(k,key=lambda z:z[0]); break
            if best is None: out[li]=own[li]; miss+=1; continue
            t=best[1]; A,B,C=RV[tv[t]]; h=np.array(best[2]); v0,v1,v2=B-A,C-A,h-A; d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1; D=d00*d11-d01*d01
            if abs(D)<1e-20: n=CN[T[t][0]]
            else: v=(d11*d20-d01*d21)/D; w=(d00*d21-d01*d20)/D; n=CN[T[t]].T@np.array([1-v-w,v,w])
            n=n/(np.linalg.norm(n)+1e-20)
            if n@fn<.05: n=n+fn*(.05-n@fn); n/=np.linalg.norm(n)     # never shade a face as if seen from behind
            out[li]=n
    me.normals_split_custom_set(out.tolist()); print('LM shade',o.name,'no match',miss,'of',len(out))
    # cloth with a lining: with so few triangles the lining cuts through the outside, so both layers are drawn from their front only
    m=o.data.materials[0] if len(o.data.materials)==1 else None
    if m is None or o in hair or 'skin' in o.name.lower() or m.use_backface_culling or (m.surface_render_method=='BLENDED') or any(l.to_socket.name=='Alpha' for l in (m.node_tree.links if m.use_nodes else [])): continue
    k=max(size,.3)/1.8; FU=FN; sheet=[]
    for p in me.polygons:
        fn=np.array(p.normal); q=[(h[3],h[2],h[0]) for h in tree.find_nearest_range(p.center,.03*k) if FU[h[2]]@fn>.4]
        if not q: continue
        b=min(q,key=lambda z:z[0]); n=FU[b[1]]; h=tree.ray_cast((np.array(b[2])-n*2e-4).tolist(),(-n).tolist(),.022*k)
        if h[0] is not None and FU[h[2]]@n<-.3: sheet.append(p.index)
    if len(sheet)<.12*len(me.polygons): print('LM lining',o.name,'none'); continue
    f=m.copy(); f.name=m.name+'_front'; f.use_backface_culling=True; me.materials.append(f)
    for i in sheet: me.polygons[i].material_index=1
    print('LM lining',o.name,len(sheet),'of',len(me.polygons),'triangles drawn from the front')
for r in ref.values(): bpy.data.objects.remove(r)
print('LM total',sum(full.values()),'->',sum(tri(o) for o in ms),{o.name:tri(o) for o in ms})
os.makedirs(os.path.dirname(dst) or '.',exist_ok=True)
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_yup=True,export_apply=False,export_skins=True,export_animations=False,export_tangents=False,export_image_format='AUTO',export_all_influences=False)
sys.stdout.flush(); os._exit(0)
