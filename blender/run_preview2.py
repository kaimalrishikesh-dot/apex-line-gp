import sys,importlib
sys.path.insert(0,'/home/claude/blender')
from lib import reset
import body,preview
name=sys.argv[sys.argv.index('--')+1]
reset();m=importlib.import_module(name)
ob=m.BUILD(2) if hasattr(m,'BUILD') else body.build(m.SPEC,2)
print('TRIS',name,sum(len(p.vertices)-2 for p in ob.data.polygons))
tx={'classic':.74,'tc':.82,'sc':.85,'lmp':.845,'gt':.86}[name]
preview.wheels(m.META['zF'],m.META['zR'],tx)
preview.render(f'/tmp/bl/{name}.png',views=((-4.2,3.6,1.6),(3.6,-4.2,2.0)))
