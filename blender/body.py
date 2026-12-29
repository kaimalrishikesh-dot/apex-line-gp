# Generic closed-car body builder: a lofted cage with tagged faces and creases, subdivided, arches cut, glass and lights inset.
import bpy,bmesh,math
from mathutils import Vector
from lib import *
K=['zf','wf','wS','zS','wM','zM','wB','zB','wG','zG','wR','zR','cr']
TAGS=['g_side','g_ws','g_rw','t_head','t_rl','t_dark','t_acc','t_vent']
NH=10 # points per half ring

def cage(spec,R=2):
    rows=spec['rows'];S=[(r[0],dict(zip(K,r[1:]))) for r in rows];nr=len(rows)
    for t in TAGS:
        if t not in bpy.data.materials: bpy.data.materials.new(t)
    bm=bmesh.new();rings=[];pos=[]
    for i in range(nr-1):
        for k in range(R):
            pos.append(i+k/R)
    pos.append(nr-1)
    for p in pos:
        i=min(int(p),nr-2);t=p-i;y=rows[i][0]+(rows[i+1][0]-rows[i][0])*t
        P={k:interp(S,y,k) for k in K};rings.append([bm.verts.new((x,y,z)) for (x,z) in ring(P)])
    n=len(rings[0]);cr=bm.edges.layers.float.new('crease_edge')
    faces=[]
    for si,(a,b) in enumerate(zip(rings,rings[1:])):
        rp=(pos[si]+pos[si+1])/2
        for i in range(n):
            j=(i+1)%n;f=bm.faces.new((a[i],a[j],b[j],b[i]));band=i if i<NH-1 else (n-1-i)  # mirrored band index 0..8
            faces.append((f,rp,band,i<NH-1))
    capb=bm.faces.new(list(reversed(rings[0])));capf=bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    # creases along ring points
    for (pt,c,r0,r1) in spec.get('creases',[]):
        for si in range(len(rings)-1):
            if r0<=pos[si]<r1:
                for idx in (pt,n-pt):
                    if 0<idx<n:
                        e=bm.edges.get((rings[si][idx%n],rings[si+1][idx%n]))
                        if e:e[cr]=c
    me=bpy.data.meshes.new(spec['name']);
    ob=bpy.data.objects.new(spec['name'],me);bpy.context.collection.objects.link(ob)
    for m in MATS+TAGS: me.materials.append(bpy.data.materials[m])
    idx={m:i for i,m in enumerate(MATS+TAGS)}
    for (f,rp,band,right) in faces:
        f.material_index=idx['livery']
        for (tag,r0,r1,b0,b1) in spec.get('tags',[]):
            if r0<=rp<=r1 and b0<=band<=b1: f.material_index=idx[tag]
    capb.material_index=idx[spec.get('capb','livery')];capf.material_index=idx[spec.get('capf','livery')]
    bm.to_mesh(me);bm.free();return ob,idx

def build(spec,lv):
    ob,idx=cage(spec)
    subsurf(ob,lv)
    az=spec.get('archz',.36)
    for (y,r) in spec['arches']: cut_cyl(ob,0,y,az,r,3.0)
    def inarch(c,n,p):
        return any(math.hypot(c.y-y,c.z-az)<r+.012 and abs(n.x)<.5 for (y,r) in spec['arches'])
    for p in ob.data.polygons:
        if inarch(Vector(p.center),Vector(p.normal),p) or p.material_index>=len(idx): p.material_index=idx['dark']
    for p in ob.data.polygons:
        if p.normal.z<-.7 and p.center.z<.16: p.material_index=idx['dark']
    # inset each tagged region: (tag, inner material, frame material, thickness, depth)
    ins=[('g_side','glass','dark',.024,-.008),('g_ws','glass','dark',.024,-.008),('g_rw','glass','dark',.024,-.008),
         ('t_head','head','dark',.018,-.012),('t_rl','rl','dark',.014,-.008),('t_dark','dark','carbon',.016,-.025),('t_vent','dark','livery',.012,-.02),('t_acc','acc','acc',.0,.0)]
    for (tag,mi_,mf,th,dp) in ins:
        bm=bmesh.new();bm.from_mesh(ob.data)
        fs=[f for f in bm.faces if f.material_index==idx[tag]]
        if fs:
            if th>0:
                r=bmesh.ops.inset_region(bm,faces=fs,thickness=th,depth=dp,use_even_offset=True)
                for f in r['faces']:f.material_index=idx[mf]
            for f in fs:f.material_index=idx[mi_]
        bm.to_mesh(ob.data);bm.free()
    ob.data.update()
    # drop the temp slots
    parts=[ob]
    for f in spec.get('parts',[]): parts+=f(lv)
    ob=join(parts,spec['name'])
    while len(ob.data.materials)>len(MATS): ob.data.materials.pop()
    return ob
