from body import *
from mathutils import Vector
import bmesh
def BUILD(lv):
    for t in TAGS:
        if t not in bpy.data.materials:bpy.data.materials.new(t)
    prof=[(-2.0,.02),(-1.98,.14),(-1.7,.24),(-1.2,.31),(-.5,.36),(.1,.36),(.7,.33),(1.3,.27),(1.8,.2),(2.02,.13),(2.1,.11)]
    bm=bmesh.new();rings=[];N=16
    for (y,r) in prof:
        rings.append([bm.verts.new((math.cos(a)*r*1.12,y,.42+math.sin(a)*r*.86)) for a in [2*math.pi*k/N for k in range(N)]])
    me=bpy.data.meshes.new('classic');ob=bpy.data.objects.new('classic',me);bpy.context.collection.objects.link(ob)
    for m in MATS+TAGS:me.materials.append(bpy.data.materials[m])
    idx={m:i for i,m in enumerate(MATS+TAGS)}
    for si,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(N):
            j=(i+1)%N;f=bm.faces.new((a[i],a[j],b[j],b[i]));f.material_index=idx['livery']
            if i in (3,4) and si<len(prof)-2: f.material_index=idx['t_acc']   # stripe along the top
    bm.faces.new(list(reversed(rings[0])));fc=bm.faces.new(rings[-1]);fc.material_index=idx['t_dark']
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    subsurf(ob,lv)
    # nose intake: inset the front face into a dark mouth
    bm=bmesh.new();bm.from_mesh(ob.data);fs=[f for f in bm.faces if f.material_index==idx['t_dark']]
    r=bmesh.ops.inset_region(bm,faces=fs,thickness=.018,depth=-.03,use_even_offset=True)
    for f in r['faces']:f.material_index=idx['trim']
    for f in fs:f.material_index=idx['dark']
    for f in bm.faces:
        if f.material_index==idx['t_acc']:f.material_index=idx['acc']
    bm.to_mesh(ob.data);bm.free()
    # give the shell an inner skin so the cockpit has walls
    sd=ob.modifiers.new('sd','SOLIDIFY');sd.thickness=.014;sd.offset=-1;sd.use_rim=True;apply_mods(ob)
    for p in ob.data.polygons:
        c=p.center;d=Vector((c.x,0,c.z-.42))
        if p.normal.dot(d)<0:p.material_index=idx['dark']
    # cockpit opening
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.32,.86));c=bpy.context.active_object;c.scale=(.5,1.0,.4)
    bv=c.modifiers.new('b','BEVEL');bv.width=.15;bv.segments=5;apply_mods(c)
    m=ob.modifiers.new('cut','BOOLEAN');m.operation='DIFFERENCE';m.object=c;m.solver='EXACT';apply_mods(ob);bpy.data.objects.remove(c,do_unlink=True)
    for p in ob.data.polygons:
        if p.material_index>=len(MATS) or (p.normal.z>-.2 and p.center.z>.6 and abs(p.center.x)<.26 and -.85<p.center.y<.2 and p.normal.z<.95 and abs(p.normal.x)<.97 and p.material_index not in (idx['livery'],idx['acc'])):p.material_index=idx['dark']
    # cockpit floor and seat back
    P=[ob,add_box('floor',(.46,.95,.02),(0,-.33,.62),'dark',0),add_box('seat',(.38,.05,.16),(0,-.74,.66),'dark',.02,rot=(-.25,0,0))]
    # headrest fairing behind the driver
    hb=bmesh.new();hr=[]
    for (y,w,h) in [(-.82,.12,.04),(-.95,.15,.14),(-1.25,.13,.11),(-1.6,.08,.05),(-1.8,.03,.01)]:
        hr.append([hb.verts.new((math.cos(a)*w,y,.66+max(0,math.sin(a))*h)) for a in [math.pi*k/6 for k in range(7)]])
    for a,b in zip(hr,hr[1:]):
        for i in range(6):hb.faces.new((a[i],a[i+1],b[i+1],b[i]))
    me2=bpy.data.meshes.new('hr');hb.to_mesh(me2);hb.free();h=bpy.data.objects.new('hr',me2);bpy.context.collection.objects.link(h);subsurf(h,max(1,lv-1));setmat(h,'livery');P.append(h)
    o=join(P,'classic')
    while len(o.data.materials)>len(MATS):o.data.materials.pop()
    return o
META={'zF':1.3,'zR':-1.1,'W':.8,'len':4.1,'dec':[-.9,.44,.7,.35]}
SPEC={'arches':[(1.3,.3),(-1.1,.3)]}
