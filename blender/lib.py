# Car-body modelling helpers for Blender (bpy + bmesh). Blender axes: X lateral, Y forward, Z up.
import bpy, bmesh, math
from mathutils import Vector, Matrix

MATS=['livery','acc','trim','glass','carbon','dark','chrome','head','rl','paint']
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n in MATS:
        m=bpy.data.materials.new(n)
def mi(name): return MATS.index(name)

def smooth(t): t=max(0.,min(1.,t)); return t*t*(3-2*t)
def interp(stations,y,key):
    # stations: list of (y, dict); Catmull-Rom-ish via smoothstep between neighbours
    ys=[s[0] for s in stations]
    if y<=ys[0]: return stations[0][1][key]
    if y>=ys[-1]: return stations[-1][1][key]
    for i in range(len(ys)-1):
        if ys[i]<=y<=ys[i+1]:
            a,b=stations[i][1][key],stations[i+1][1][key]; t=(y-ys[i])/(ys[i+1]-ys[i])
            # Catmull-Rom with neighbours for smooth curves
            a0=stations[i-1][1][key] if i>0 else a; b1=stations[i+2][1][key] if i+2<len(ys) else b
            t2,t3=t*t,t*t*t
            return .5*((2*a)+(-a0+b)*t+(2*a0-5*a+4*b-b1)*t2+(-a0+3*a-3*b+b1)*t3)

def ring(P):
    """half profile from bottom centre to top centre, as (x,z); returns full closed ring list of (x,z)"""
    f=P['zf'];h=[(0,f),(P['wf'],f),(P['wS'],P['zS']),(P['wM'],P['zM']),(P['wB'],P['zB']),(P['wB']-.05,P['zB']+.035),
       (P['wG'],P['zG']),(P['wR'],P['zR']-.03),(P['wR']*.55,P['zR']+P['cr']*.7),(0,P['zR']+P['cr'])]
    right=h; left=[(-x,z) for (x,z) in reversed(h[1:-1])]
    return right+left

def loft(name,stations,ys,keys=None):
    """loft rings at forward positions ys; returns object"""
    bm=bmesh.new(); rings=[]
    for y in ys:
        P={k:interp(stations,y,k) for k in stations[0][1]}
        rings.append([bm.verts.new((x,y,z)) for (x,z) in ring(P)])
    n=len(rings[0])
    for a,b in zip(rings,rings[1:]):
        for i in range(n):
            j=(i+1)%n
            bm.faces.new((a[i],a[j],b[j],b[i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for m in MATS: ob.data.materials.append(bpy.data.materials[m])
    return ob

def apply_mods(ob):
    bpy.context.view_layer.objects.active=ob
    for o in bpy.context.selected_objects:o.select_set(False)
    ob.select_set(True)
    for md in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)

def subsurf(ob,lv):
    m=ob.modifiers.new('ss','SUBSURF'); m.levels=lv; m.render_levels=lv; m.quality=3
    apply_mods(ob)

def cut_cyl(ob,x0,y,z,r,w,mat='dark',seg=40):
    """boolean-cut a wheel arch: cylinder along X, centred (x0,y,z)"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=w,location=(x0,y,z),rotation=(0,math.pi/2,0))
    c=bpy.context.active_object
    m=ob.modifiers.new('b','BOOLEAN'); m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'
    apply_mods(ob); bpy.data.objects.remove(c,do_unlink=True)

def faces_where(ob,fn,mat):
    me=ob.data
    for p in me.polygons:
        if fn(Vector(p.center),Vector(p.normal),p): p.material_index=mi(mat)

def bm_edit(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table(); return bm
def bm_done(ob,bm):
    bm.to_mesh(ob.data); bm.free(); ob.data.update()

def inset_region(ob,sel,mat_in,mat_frame,th=.025,depth=-.008,shrink=0.0):
    """inset each connected region of faces chosen by sel(center,normal,face) — frame ring gets mat_frame, inner gets mat_in"""
    bm=bm_edit(ob)
    fs=[f for f in bm.faces if sel(f.calc_center_median(),f.normal,f)]
    if not fs: bm.free(); return 0
    r=bmesh.ops.inset_region(bm,faces=fs,thickness=th,depth=depth,use_even_offset=True)
    for f in r['faces']: f.material_index=mi(mat_frame)
    for f in fs: f.material_index=mi(mat_in)
    bm_done(ob,bm); return len(fs)

def add_box(name,size,loc,mat,bevel=.01,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot)
    o=bpy.context.active_object; o.name=name; o.scale=size
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    if bevel>0:
        m=o.modifiers.new('bv','BEVEL'); m.width=bevel; m.segments=2; m.limit_method='ANGLE'
        apply_mods(o)
    setmat(o,mat); return o

def setmat(o,mat):
    o.data.materials.clear()
    for m in MATS:o.data.materials.append(bpy.data.materials[m])
    for p in o.data.polygons:p.material_index=mi(mat)

def airfoil(name,span,chord,thick,loc,pitch=0.,mat='carbon',n=14,dihedral=0.):
    """wing element: NACA-ish 00xx section extruded along X"""
    bm=bmesh.new(); pts=[]
    for i in range(n+1):
        t=i/n; x=(1-math.cos(math.pi*t))/2
        yt=5*thick*(.2969*math.sqrt(x)-.126*x-.3516*x*x+.2843*x**3-.1036*x**4)
        pts.append((x,yt))
    prof=[(x,y) for x,y in reversed(pts)]+[(x,-y) for x,y in pts[1:-1]]
    S=6; rings=[]
    for k in range(S+1):
        xs=-span/2+span*k/S
        rings.append([bm.verts.new((xs,-(px-.5)*chord,py*chord+abs(xs)*dihedral)) for px,py in prof])
    n2=len(prof)
    for a,b in zip(rings,rings[1:]):
        for i in range(n2):
            j=(i+1)%n2; bm.faces.new((a[i],a[j],b[j],b[i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(pitch,0,0)
    bpy.context.view_layer.objects.active=o
    for s in bpy.context.selected_objects:s.select_set(False)
    o.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=True)
    setmat(o,mat); return o

def cyl(name,r,depth,loc,rot,mat,seg=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=depth,location=loc,rotation=rot)
    o=bpy.context.active_object; o.name=name
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); setmat(o,mat); return o

def mirror_x(o):
    m=o.modifiers.new('mx','MIRROR'); m.use_axis[0]=True; m.use_bisect_axis[0]=False; apply_mods(o); return o

def join(objs,name):
    for s in bpy.context.selected_objects:s.select_set(False)
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); objs[0].name=name
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    return objs[0]

def mirror_mesh(o):
    """make a one-sided part into a symmetric pair (x -> -x copy)"""
    m=o.modifiers.new('mx','MIRROR'); m.use_axis[0]=True; m.use_mirror_merge=False
    o.location=o.location; apply_mods(o); return o
