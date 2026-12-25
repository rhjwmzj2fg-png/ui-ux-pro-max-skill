# карта номеров деталей BMW: python lab.py "(глаз)" "(цель)" <фокус мм> <выход> "<группы или номера через запятую>" [ширина] [высота] [скрыть номера] [мин. пикселей для подписи]
import sys, os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, json, car, lib as L, colorsys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
eye,tgt,f=np.array(eval(sys.argv[1]),float),np.array(eval(sys.argv[2]),float),float(sys.argv[3]); W=int(sys.argv[6]) if len(sys.argv)>6 else 1100; H=int(sys.argv[7]) if len(sys.argv)>7 else 750; hide=set(j for q in sys.argv[8].split(',') for j in range(int(q.split('-')[0]),int(q.split('-')[-1])+1)) if len(sys.argv)>8 and sys.argv[8] not in('','-') else set(); mn=int(sys.argv[9]) if len(sys.argv)>9 else 60
def ids(s,I):
    r=[]
    for q in s.split(','):
        if q.replace('-','').isdigit(): a=[int(t) for t in q.split('-')]; r+=list(range(a[0],a[-1]+1))
        else: r+=[i for i,p in I.items() if q in p['o']]
    return [i for i in dict.fromkeys(r) if i not in hide]
c=car.Car(); I=ids(sys.argv[5],c.I); D=[c.raw(i) for i in I]; own=np.concatenate([np.full(len(d['P']),i) for i,d in zip(I,D)]); P=np.concatenate([d['P'] for d in D]); N=np.concatenate([d['N'].mean(1) for d in D]); V=P.reshape(-1,3); t=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist())
z=L.unit(tgt-eye); x=L.unit(np.cross(z,[0,0,1.])); y=np.cross(x,z); s=36/f/W
def row(j):
    a=np.full(W,-1); e=np.zeros(W)
    for i in range(W):
        d=Vector(z+x*((i+.5-W/2)*s)+y*((H/2-j-.5)*s)).normalized(); h=t.ray_cast(Vector(eye),d)
        if h[2] is not None: a[i]=own[h[2]]; e[i]=abs(h[1].dot(d))
    return a,e
if __name__=='__main__':
    with Pool(4) as p: R=p.map(row,range(H),8)
    A=np.array([r[0] for r in R]); E=np.array([r[1] for r in R]); G=np.zeros((H,W,3))
    for i in np.unique(A):
        if i<0: continue
        G[A==i]=colorsys.hsv_to_rgb((i*.61803)%1,.45,1)
    G*=(.35+.65*E)[...,None]; g=Image.fromarray((G*255).astype(np.uint8)); q=ImageDraw.Draw(g); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
    from scipy import ndimage
    for i in np.unique(A):
        if i<0: continue
        m=A==i
        if m.sum()<mn: continue
        dt=ndimage.distance_transform_edt(m); j=np.unravel_index(dt.argmax(),dt.shape); q.text((j[1],j[0]),str(i),font=F,fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0),anchor='mm')
    g.save(sys.argv[4],quality=90); print(g.size,len(np.unique(A)))
