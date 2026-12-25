# размеры деталей BMW в местной рамке: python loc.py "(o)" "(u)" "(v)" <номера|авто:x0,x1,y0,y1,z0,z1> 
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import bpy, numpy as np, geo, json
S='/tmp/claude-0/s/616312895387/scratchpad/x5/'; bpy.ops.wm.open_mainfile(filepath=S+'ids.blend'); I={int(k):v for k,v in json.load(open(S+'parts.json')).items()}
o=np.array(eval(sys.argv[1]),float); u=geo.unit(np.array(eval(sys.argv[2]),float)); v=np.array(eval(sys.argv[3]),float); v=geo.unit(v-u*(u@v)); M=np.stack([u,v,np.cross(u,v)]); print('w',M[2].round(3))
a=sys.argv[4]
if a.startswith('авто:'):
    b=[float(x) for x in a[5:].split(',')]; ids=[i for i,p in I.items() if all(p['lo'][k]>=b[2*k]-1e-4 and p['hi'][k]<=b[2*k+1]+1e-4 for k in range(3))]
else: ids=[int(x) for x in a.split(',')]
C={}
for i in ids:
    p=I[i]; D=C.get(p['o']) or C.setdefault(p['o'],geo.read(bpy.data.objects[p['o']])); d=geo.pick(D,[p['r']]); q=(d['P'].reshape(-1,3)-o)@M.T*1000; fn=np.cross(d['P'][:,1]-d['P'][:,0],d['P'][:,2]-d['P'][:,0]); ar=np.linalg.norm(fn,axis=1); n=geo.unit((d['N'].mean(1)*ar[:,None]).sum(0))@M.T
    print(i,p['o'][:20],'тр',p['n'],'u %.1f..%.1f v %.1f..%.1f w %.1f..%.1f'%(*sum(zip(q.min(0),q.max(0)),()),),'n',n.round(2))
