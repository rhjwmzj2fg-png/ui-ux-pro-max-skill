# каркас деталей в рамке: wf.py "(o)" "(u)" "(v)" ширина высота px/мм выход "<номера>" [подписи вершин 0/1]
import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR','/tmp/claude-0/s/616312895387/scratchpad/x5')
import numpy as np, car, lib as L, geo
from PIL import Image, ImageDraw, ImageFont
a=sys.argv; f=L.F(eval(a[1]),eval(a[2]),eval(a[3])); W,H,k=float(a[4]),float(a[5]),float(a[6]); ids=eval('['+a[8]+']'); lab=int(a[9]) if len(a)>9 else 1
c=car.Car(); im=Image.new('RGB',(int(W*k),int(H*k)),(250,250,250)); d=ImageDraw.Draw(im); F=ImageFont.load_default(11); cols=[(200,30,30),(30,90,200),(20,140,60),(190,110,0),(130,40,170),(0,140,150),(90,90,90)]; T=[]
for n,i in enumerate(ids):
    D=c.raw(i); P=(D['P']-f[0])@f[1].T*1e3; nn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12
    for t,m in zip(P,nn): T.append((t[:,2].mean(),t,m,cols[n%7]))
T.sort(key=lambda q:q[0]); X=lambda p:((p[0]+W/2)*k,(H/2-p[1])*k)
for z,t,m,cl in T:
    if m[2]<=.02: continue
    s=.35+.65*max(0,m@np.array([.25,.45,.86])); d.polygon([X(p) for p in t],fill=tuple(int(255-(255-q)*.28) if 0 else int(min(255,(200+q*.2)*s)) for q in cl),outline=cl)
if lab:
    for n,i in enumerate(ids):
        D=c.raw(i); w,V=geo.weld(D['P'],1e-5); P=(V-f[0])@f[1].T*1e3
        for q in P:
            if abs(q[0])<W/2 and abs(q[1])<H/2: x=X(q); d.text((x[0]+1,x[1]-6),'%.0f'%q[2],fill=cols[n%7],font=F)
for t in np.arange(np.ceil(-W/20)*10,W/2,10): d.line([X((t,-H/2)),X((t,H/2))],fill=(215,215,215)); d.text((X((t,0))[0],1),'%g'%t,fill=(0,0,0),font=F)
for t in np.arange(np.ceil(-H/20)*10,H/2,10): d.line([X((-W/2,t)),X((W/2,t))],fill=(215,215,215)); d.text((1,X((0,t))[1]),'%g'%t,fill=(0,0,0),font=F)
im.save(a[7]); print(im.size,{i:len(c.raw(i)['P']) for i in ids})
