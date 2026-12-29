import sys,importlib,json
sys.path.insert(0,'/home/claude/blender')
from lib import reset
import body,export
names=sys.argv[sys.argv.index('--')+1].split(',')
res={}
for nm in names:
    m=importlib.import_module(nm);lods=[]
    for lv in (2,1):
        reset();ob=(m.BUILD(lv) if hasattr(m,'BUILD') else body.build(m.SPEC,lv))
        lods.append(export.mesh_groups(ob))
    H,raw=export.pack(lods);hj,b64,nr,nz=export.encode(H,raw)
    H['meta']=getattr(m,'META',{})
    res[nm]={'h':H,'d':b64}
    print('MODEL',nm,'tris',[sum(g['i'].__len__() for g in G.values())//3 for G in lods],'raw',nr,'z',nz,'b64',len(b64))
json.dump(res,open('/home/claude/blender/out_'+'_'.join(names)+'.json','w'))
