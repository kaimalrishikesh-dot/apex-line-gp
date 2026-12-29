# Export a Blender body as compact data for the game: per material group, 16-bit positions, octahedral 8-bit normals, delta indices.
import bpy,math,struct,zlib,base64,json
from lib import MATS
def oct(n):
    x,y,z=n;s=abs(x)+abs(y)+abs(z) or 1;x/=s;y/=s
    if z<0: x,y=(1-abs(y))*(1 if x>=0 else -1),(1-abs(x))*(1 if y>=0 else -1)
    return max(-127,min(127,round(x*127))),max(-127,min(127,round(y*127)))
def mesh_groups(ob,angle=34):
    me=ob.data
    for p in me.polygons:p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(angle))
    me.calc_loop_triangles();cn=me.corner_normals
    G={}
    for t in me.loop_triangles:
        m=MATS[t.material_index] if t.material_index<len(MATS) else 'dark'
        g=G.setdefault(m,{'v':[],'n':[],'map':{},'i':[]})
        for li in t.loops:
            vi=me.loops[li].vertex_index;co=me.vertices[vi].co;nv=cn[li].vector
            P=(-co.x,co.z,co.y);N=(-nv.x,nv.z,nv.y);on=oct(N)
            key=(vi,on)
            if key not in g['map']:g['map'][key]=len(g['v']);g['v'].append(P);g['n'].append(on)
            g['i'].append(g['map'][key])
    return G
def pack(lods):
    """lods: list of {group: data}; returns header dict and raw bytes"""
    allp=[p for G in lods for g in G.values() for p in g['v']]
    mn=[min(p[k] for p in allp) for k in range(3)];mx=[max(p[k] for p in allp) for k in range(3)]
    sc=[(mx[k]-mn[k]) or 1 for k in range(3)]
    out=bytearray();H={'mn':mn,'sc':sc,'lods':[]}
    for G in lods:
        L=[]
        for m,g in G.items():
            nv,ni=len(g['v']),len(g['i']);assert nv<65536
            q=[struct.pack('<hhh',*[round((p[k]-mn[k])/sc[k]*65535)-32768 for k in range(3)]) for p in g['v']]
            pos=b''.join(q);nor=b''.join(struct.pack('<bb',*n) for n in g['n'])
            # high-watermark delta indices (small numbers deflate well)
            hw=0;ix=bytearray()
            for i in g['i']:ix+=struct.pack('<h',hw-i);hw=max(hw,i+1)
            L.append({'m':m,'nv':nv,'ni':ni});out+=pos+nor+bytes(ix)
            if len(out)%2:out+=b'\0'
        H['lods'].append(L)
    return H,bytes(out)
def encode(H,raw):
    c=zlib.compressobj(9,zlib.DEFLATED,-15);z=c.compress(raw)+c.flush()
    return json.dumps(H,separators=(',',':')),base64.b64encode(z).decode(),len(raw),len(z)
