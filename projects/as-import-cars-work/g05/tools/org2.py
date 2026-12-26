# org2.py: контуры деталей BMW (рёбра/ламели) поверх развёрток org-*.npz левой и правой стороны
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, car, lib as L, front
from PIL import Image, ImageDraw
c=car.Car(); T=[]
for side in 'RL':
    d=np.load('org-rib-%s.npz'%side); I=d['I']; a=d['a']; z=d['z']; I=(np.clip(I/255.,0,1)**(1/1.5)*255).astype(np.uint8)
    if side=='R': I=I[:, ::-1]; a=-a[::-1]
    W=Image.fromarray(I.copy()); dr=ImageDraw.Draw(W); mm=.2; q=lambda p:[((x-a[0])/mm,(z[0]-y)/mm) for x,y in p]
    for n in front.RIB:
        o=front.loop(c,n)[:, :2]; dr.line(q(np.vstack([o,o[:1]])),fill=(255,40,40),width=2)
    for n in front.SLAT:
        o=np.array(front.SLAT[n]); dr.line(q(np.vstack([o,o[:1]])),fill=(60,255,80),width=2)
    T.append(W)
w=Image.new('RGB',(T[0].size[0],T[0].size[1]*2+8)); w.paste(T[0],(0,0)); w.paste(T[1],(0,T[0].size[1]+8)); w.save('g5.jpg',quality=92); print(w.size)
fl=front.floor(c)
for n in front.RIB:
    o=front.loop(c,n); g=front.height(c,n); i=np.argsort(o[:,1]); lo,hi=o[i[0]],o[i[-1]]; zz=(lo[1]+hi[1])/2; m=np.abs(o[:,1]-zz)<14; print(n,'z',lo[1].round(1),hi[1].round(1),'a низ/верх',lo[0].round(1),hi[0].round(1),'ширина',np.ptp(o[m,0]).round(2),'h',g(np.array([lo[0]]),np.array([zz])).round(1),'пол',fl(np.array([lo[0]]),np.array([zz])).round(1),len(o))
