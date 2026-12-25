# серый вид детали с известной камерой для снятия линий: python pickv.py <имя> "(глаз)" "(цель)" <фокус> "<номера>" [ширина] [высота]
import sys, os, json; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, car, lib as L
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
nm=sys.argv[1]; eye,tgt,f=np.array(eval(sys.argv[2]),float),np.array(eval(sys.argv[3]),float),float(sys.argv[4]); W=int(sys.argv[6]) if len(sys.argv)>6 else 1100; H=int(sys.argv[7]) if len(sys.argv)>7 else 1000
json.dump(dict(eye=eye.tolist(),tgt=tgt.tolist(),f=f,W=W,H=H,ids=sys.argv[5]),open(f'pv-{nm}.json','w'))
c=car.Car(); I=[]
for q in sys.argv[5].split(','): a=[int(t) for t in q.split('-')]; I+=range(a[0],a[-1]+1)
D=c.smooth(*I,k=3); P=D['P']; N=D['N']; t=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist(),all_triangles=True); z=L.unit(tgt-eye); x=L.unit(np.cross(z,[0,0,1.])); y=np.cross(x,z); s=36/f/W
def row(j):
    n=np.zeros((W,3)); g=np.full(W,-1); d_=np.zeros(W)
    for i in range(W):
        d=Vector(z+x*((i+.5-W/2)*s)+y*((H/2-j-.5)*s)).normalized(); h=t.ray_cast(Vector(eye),d)
        if h[2] is not None:
            p=np.array(h[0]); k=h[2]; T=P[k]; v0,v1,v2=T[1]-T[0],T[2]-T[0],p-T[0]; a,b,c_,e,f_=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1; q=a*c_-b*b; v=(c_*e-b*f_)/q; w=(a*f_-b*e)/q; m=N[k][0]*(1-v-w)+N[k][1]*v+N[k][2]*w; n[i]=m/np.linalg.norm(m); g[i]=D['G'][k]; d_[i]=h[3]
    return n,g,d_
if __name__=='__main__':
    with Pool(4) as p: R=p.map(row,range(H),8)
    n=np.array([r[0] for r in R]); g=np.array([r[1] for r in R]); dd=np.array([r[2] for r in R]); lt=L.unit(-z*.55+x*.45+y*.7); sh=np.clip(n@lt,0,1)*.75+.2; 
    e=np.zeros((H,W)); 
    for ax in (0,1): dn=np.linalg.norm(np.diff(n,axis=ax,append=n[-1:] if ax==0 else n[:,-1:]),axis=2); e=np.maximum(e,dn)
    e=np.clip((e-.10)/.35,0,1); im=np.where(g[...,None]>=0,(sh*(1-e*.85))[...,None]*np.array([1,.97,.92]),0.05); G=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); q=ImageDraw.Draw(G); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11)
    for i in range(0,W,50): q.line([(i,0),(i,H)],fill=(90,110,60) if i%100 else (150,150,40)); q.text((i+2,1),str(i),fill=(255,255,0),font=F)
    for j in range(0,H,50): q.line([(0,j),(W,j)],fill=(60,110,110) if j%100 else (40,150,150)); q.text((2,j+1),str(j),fill=(0,255,255),font=F)
    G.save(f'pv-{nm}.png'); print('ok',nm)
