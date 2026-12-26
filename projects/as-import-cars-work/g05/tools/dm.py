# карта детали спереди: dm.py <номера через запятую> x0,x1,z0,z1 <шаг мм> <выход> [кривая камеры c3]
import sys, os, numpy as np
sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import car as C, lib as L
from PIL import Image, ImageDraw
ids=[int(i) for i in sys.argv[1].split(',')]; x0,x1,z0,z1=map(float,sys.argv[2].split(',')); st=float(sys.argv[3])*1e-3
car=C.Car(); sk=[(i,L.Skin(car.raw(i))) for i in ids]
xs=np.arange(x1,x0,-st); zs=np.arange(z1,z0,-st); Y=np.full((len(zs),len(xs)),np.nan); I=np.zeros(Y.shape,int); S=np.zeros(Y.shape)
for a,z in enumerate(zs):
    for b,x in enumerate(xs):
        best=None
        for i,s in sk:
            p,n=s.ray(np.array((x,-.55,z)),np.array((0,-1.,0)))
            if p is not None and (best is None or p[1]>best[0]): best=(p[1],i,n)
        if best: Y[a,b],I[a,b]=best[0],best[1]; n=np.array(best[2]); S[a,b]=abs(n@np.array((.35,.75,.56)))
np.savez('dm.npz',Y=Y,I=I,xs=xs,zs=zs)
rng=np.random.default_rng(3); col={i:rng.uniform(.45,1,3) for i in ids}; img=np.zeros(Y.shape+(3,))
for i in ids: img[I==i]=col[i]
img*=S[...,None]; k=int(1700/len(xs)) or 1; im=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).resize((len(xs)*k,len(zs)*k),0); d=ImageDraw.Draw(im); px=lambda x,z:((x1-x)/st*k,(z1-z)/st*k)
for x in np.arange(np.ceil(x0*20)/20,x1,.05): d.line([px(x,z0),px(x,z1)],fill=(0,140,140)); d.text(px(x,z1),'%.2f'%x,fill=(255,255,0))
for z in np.arange(np.ceil(z0*20)/20,z1,.05): d.line([px(x0,z),px(x1,z)],fill=(0,140,140)); d.text(px(x1,z),'%.2f'%z,fill=(0,255,255))
for x in np.arange(np.ceil(x0*20)/20,x1,.05):
    for z in np.arange(np.ceil(z0*20)/20,z1,.05):
        b=int((x1-x)/st); a=int((z1-z)/st)
        if a<len(zs) and b<len(xs) and Y[a,b]==Y[a,b]: d.text((px(x,z)[0]+2,px(x,z)[1]+2),'%.0f'%(-Y[a,b]*1e3),fill=(255,255,255))
if len(sys.argv)>5:
    import json; from tri3 import cam, ray
    for name,pts,cc in json.load(open(sys.argv[5])):
        c=cam(name); q=[]
        for p in pts:
            e,r=ray(c,*p); r=np.asarray(r); e=np.asarray(e); mir=1
            if r[1]>0: e=e*[1,-1,1]; r=r*[1,-1,1]
            h=[s.ray(e,r)[0] for i,s in sk]; h=[t for t in h if t is not None]
            if h: t=min(h,key=lambda t:np.linalg.norm(t-e)); q.append(px(t[0],t[2])); print(name,p,np.round(t,4))
            else: print(name,p,'мимо')
        d.line(q,fill=tuple(cc),width=2)
        for a in q: d.ellipse([a[0]-2,a[1]-2,a[0]+2,a[1]+2],fill=tuple(cc))
im.save(sys.argv[4]); print(im.size,col)
