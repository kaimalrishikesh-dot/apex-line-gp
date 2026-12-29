from body import *
import bmesh
def canopy(lv):
    # bubble canopy: elliptical sections along the car, windscreen and side windows inset
    st=[(1.2,.26,.52,.01),(.95,.4,.56,.18),(.62,.5,.58,.34),(.2,.52,.6,.43),(-.3,.52,.6,.42),(-.8,.46,.62,.35),(-1.3,.3,.66,.2),(-1.62,.16,.68,.06)]
    bm=bmesh.new();rings=[];N=7
    for (y,w,zb,h) in st:
        half=[(0,zb),(w*.96,zb),(w,zb+.12*h),(w*.9,zb+.55*h),(w*.62,zb+.88*h),(w*.3,zb+.98*h),(0,zb+h)]
        pts=half+[(-x,z) for (x,z) in reversed(half[1:-1])]
        rings.append([bm.verts.new((x,y,z)) for (x,z) in pts])
    n=len(rings[0]);me=bpy.data.meshes.new('can');ob=bpy.data.objects.new('can',me);bpy.context.collection.objects.link(ob)
    for m in MATS+TAGS:me.materials.append(bpy.data.materials[m])
    idx={m:i for i,m in enumerate(MATS+TAGS)}
    for si,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(n):
            j=(i+1)%n;f=bm.faces.new((a[i],a[j],b[j],b[i]));band=i if i<N-1 else n-1-i
            f.material_index=idx['livery']
            if 1<=si<=2 and 3<=band<=5: f.material_index=idx['g_ws']
            elif 2<=si<=4 and band==2: f.material_index=idx['g_side']
    bm.faces.new(list(reversed(rings[0])));bm.faces.new(rings[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me);bm.free();subsurf(ob,lv)
    for tag in ('g_ws','g_side'):
        bm=bmesh.new();bm.from_mesh(ob.data);fs=[f for f in bm.faces if f.material_index==idx[tag]]
        r=bmesh.ops.inset_region(bm,faces=fs,thickness=.022,depth=-.006,use_even_offset=True)
        for f in r['faces']:f.material_index=idx['dark']
        for f in fs:f.material_index=idx['glass']
        bm.to_mesh(ob.data);bm.free()
    return ob
def parts(lv):
    P=[canopy(lv)]
    # shark fin down the engine cover, roof scoop, rear wing on tall endplates, splitter, diffuser
    bm=bmesh.new();v=[bm.verts.new(p) for p in [(0,-.9,.95),(0,-2.45,1.04),(0,-2.45,.7),(0,-1.0,.66)]];bm.faces.new(v)
    me=bpy.data.meshes.new('fin');bm.to_mesh(me);bm.free();f=bpy.data.objects.new('fin',me);bpy.context.collection.objects.link(f)
    m=f.modifiers.new('s','SOLIDIFY');m.thickness=.03;m.offset=0;apply_mods(f);setmat(f,'paint');P.append(f)
    P.append(add_box('scoop',(.22,.36,.1),(0,-.15,1.05),'paint',.04))
    P.append(add_box('scoopi',(.16,.02,.06),(0,.04,1.05),'dark',0))
    P.append(airfoil('w1',2.0,.4,.12,(0,-2.46,1.05),pitch=.06))
    P.append(airfoil('w2',1.96,.17,.1,(0,-2.64,1.11),pitch=.4,mat='acc'))
    for s in (1,-1):
        P.append(add_box('ep',(.022,.78,.5),(s*1.01,-2.36,.92),'paint',.006))
        P.append(add_box('mir',(.16,.1,.07),(s*.86,.66,.82),'paint',.03))
    P.append(add_box('spl',(2.02,.45,.026),(0,2.22,.092),'carbon',.008))
    P.append(add_box('dif',(1.7,.36,.22),(0,-2.5,.22),'carbon',.01,rot=(-.32,0,0)))
    for x in (-.5,-.17,.17,.5):P.append(add_box('fin2',(.016,.45,.2),(x,-2.5,.22),'carbon',.004,rot=(-.32,0,0)))
    return P
SPEC={'name':'lmp','arches':[(1.55,.41),(-1.6,.42)],
 'rows':[
 (-2.64,.2,.6,.85,.3,.92,.5,.92,.78,.8,.82,.5,.78,0),
 (-2.55,.13,.8,.98,.25,1.0,.5,.98,.82,.86,.86,.5,.8,.01),
 (-2.2,.1,.88,1.04,.22,1.06,.5,1.02,.84,.86,.88,.45,.78,.01),
 (-1.95,.1,.9,1.06,.2,1.08,.5,1.04,.85,.84,.9,.42,.76,.01),
 (-1.6,.1,.9,1.07,.2,1.09,.5,1.05,.86,.84,.92,.4,.74,.01),
 (-1.2,.1,.88,1.04,.2,1.06,.5,1.01,.82,.8,.86,.42,.72,.01),
 (-.7,.1,.84,.96,.2,.98,.45,.94,.68,.8,.72,.46,.66,.01),
 (-.2,.1,.82,.94,.2,.96,.42,.92,.64,.78,.66,.48,.62,.01),
 (.3,.1,.82,.94,.2,.96,.42,.92,.62,.78,.64,.48,.6,.01),
 (.8,.1,.84,.98,.2,1.0,.42,.96,.66,.8,.7,.46,.56,.01),
 (1.2,.1,.86,1.04,.2,1.06,.45,1.02,.78,.8,.84,.42,.5,.01),
 (1.55,.1,.86,1.06,.2,1.08,.46,1.04,.82,.82,.88,.4,.46,.01),
 (1.9,.1,.84,1.04,.19,1.06,.4,1.02,.74,.82,.8,.4,.4,.01),
 (2.15,.1,.8,1.0,.17,1.02,.32,.98,.56,.82,.6,.42,.3,.01),
 (2.35,.1,.72,.94,.15,.96,.25,.92,.38,.8,.4,.44,.24,.0),
 (2.43,.12,.55,.8,.15,.84,.22,.8,.28,.7,.3,.4,.22,0)],
 'creases':[(4,.6,1,14),(2,.5,1,14)],
 'tags':[('t_head',12.55,13.95,4,5),('t_dark',14.05,14.95,0,1),('t_rl',0,.95,5,6),('t_vent',6.2,7.2,4,4),('t_vent',9.5,10.4,3,3)],
 'capf':'livery','parts':[parts]}
META={'zF':1.55,'zR':-1.6,'W':2.0,'len':5.1,'dec':[-.9,.55,.9,.45]}
