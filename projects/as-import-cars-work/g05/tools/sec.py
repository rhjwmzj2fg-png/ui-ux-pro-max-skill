# разрезы детали в местной рамке: python sec.py "(o)" "(u)" "(v)" <номера> u|v <значения мм> -> ломаные (вторая ось, w)
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import bpy, numpy as np, geo, json
S='/tmp/claude-0/s/616312895387/scratchpad/x5/'; bpy.ops.wm.open_mainfile(filepath=S+'ids.blend'); I={int(k):v for k,v in json.load(open(S+'parts.json')).items()}
o=np.array(eval(sys.argv[1]),float); u=geo.unit(np.array(eval(sys.argv[2]),float)); v=np.array(eval(sys.argv[3]),float); v=geo.unit(v-u*(u@v)); M=np.stack([u,v,np.cross(u,v)]); ax={'u':0,'v':1,'w':2}[sys.argv[5]]; C={}
for i in [int(x) for x in sys.argv[4].split(',')]:
    p=I[i]; D=C.get(p['o']) or C.setdefault(p['o'],geo.read(bpy.data.objects[p['o']])); d=geo.pick(D,[p['r']]); q=(d['P']-o)@M.T*1000
    for x in [float(s) for s in sys.argv[6].split(',')]:
        s=q[:,:,ax]-x; seg=[]
        for t,a in zip(q,s):
            pts=[]
            for k in range(3):
                a0,a1=a[k],a[(k+1)%3]
                if (a0<0)!=(a1<0): f=a0/(a0-a1); pts.append(t[k]+(t[(k+1)%3]-t[k])*f)
            if len(pts)==2: seg.append(np.array(pts)[:,[c for c in range(3) if c!=ax]])
        L=[list(map(tuple,np.round(g,1))) for g in seg if np.linalg.norm(g[0]-g[1])>.05]; ch=[]
        while L:
            c=L.pop()
            for _ in range(400):
                f=0
                for k,g in enumerate(L):
                    for e in (0,1):
                        for a,b in ((g[0],g[1]),(g[1],g[0])):
                            end=c[-1] if e else c[0]
                            if abs(end[0]-a[0])+abs(end[1]-a[1])<.15: (c.append(b) if e else c.insert(0,b)); L.pop(k); f=1; break
                        if f: break
                    if f: break
                if not f: break
            ch.append(c)
        print(i,sys.argv[5],x,'|',' || '.join(' '.join('%g,%g'%z for z in c) for c in sorted(ch,key=len,reverse=True)[:8]))
