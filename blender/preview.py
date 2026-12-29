import bpy,math
from mathutils import Vector
COL={'livery':(0.05,0.18,0.55),'paint':(0.05,0.18,0.55),'acc':(0.9,0.75,0.1),'trim':(0.9,0.9,0.9),'glass':(0.01,0.012,0.016),'carbon':(0.02,0.02,0.022),'dark':(0.008,0.008,0.009),
     'chrome':(0.8,0.8,0.82),'head':(1,1,1),'rl':(0.5,0.02,0.02)}
def setup_mats():
    for m in bpy.data.materials:
        m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF')
        c=COL.get(m.name,(0.5,0.5,0.5)); b.inputs['Base Color'].default_value=(*c,1)
        b.inputs['Roughness'].default_value={'glass':.05,'chrome':.15,'carbon':.35,'dark':.6}.get(m.name,.25)
        b.inputs['Metallic'].default_value={'chrome':1.}.get(m.name,0.)
        if m.name in('livery','paint','acc','trim'): b.inputs['Coat Weight'].default_value=1.
        if m.name=='head': b.inputs['Emission Color'].default_value=(1,1,1,1); b.inputs['Emission Strength'].default_value=3
def wheels(yf,yr,tx,r=.36):
    for y in (yf,yr):
        for s in (1,-1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=.36,location=(s*tx,y,r),rotation=(0,math.pi/2,0))
            o=bpy.context.active_object;o.data.materials.append(bpy.data.materials['dark'])
def render(path,views=((-5.5,4.8,1.9),(6.5,-2.,1.6),(0.01,-7,2.2),(7,0.01,0.8)),res=(640,360)):
    setup_mats()
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,0));g=bpy.context.active_object
    gm=bpy.data.materials.new('ground');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.25,.25,.27,1);g.data.materials.append(gm)
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.
    bpy.ops.object.light_add(type='SUN',rotation=(math.radians(50),math.radians(10),math.radians(30)));bpy.context.active_object.data.energy=3.5
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.cycles.device='CPU'
    sc.render.resolution_x,sc.render.resolution_y=res;sc.render.film_transparent=False
    cam=bpy.data.cameras.new('c');cam.lens=40;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
    import os
    for i,v in enumerate(views):
        co.location=v;d=Vector((0,0,.55))-Vector(v);co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=path.replace('.png',f'_{i}.png');bpy.ops.render.render(write_still=True)
