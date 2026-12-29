# put the exported models into game.html between markers
import json,sys,glob,re
p='/home/claude/live/game.html';s=open(p).read()
D={}
for f in sorted(glob.glob('/home/claude/blender/out_*.json')):D.update(json.load(open(f)))
order=[k for k in ['lmp','gt','tc','sc','classic'] if k in D]
js='window.BLM_DATA={'+','.join(f'{k}:{{h:{json.dumps(D[k]["h"],separators=(",",":"))},d:"{D[k]["d"]}"}}' for k in order)+'};'
blk='<script id="apex-cars">/* car bodies modelled in Blender, exported by blender/export.py */'+js+'</script>\n'
if '<script id="apex-cars">' in s: s=re.sub(r'<script id="apex-cars">.*?</script>\n',lambda m:blk,s,flags=re.S)
else:
    a='<script>window.APEX_BUILD=';i=s.index(a);j=s.index('</script>\n',i)+10;s=s[:j]+blk+s[j:]
open(p,'w').write(s);print('models',order,'html',len(s))
