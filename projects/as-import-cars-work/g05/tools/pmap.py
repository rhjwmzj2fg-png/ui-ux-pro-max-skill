# карта гладких участков (между изломами) выбранных деталей: python pmap.py "(глаз)" "(цель)" <фокус> <выход> "<номера>" [ширина] [высота] [k] [мин. px]
import sys, os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, colorsys, car, lib as L, geo
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
eye,tgt,f=np.array(eval(sys.argv[1]),float),np.array(eval(sys.argv[2]),float),float(sys.argv[3]); W=int(sys.argv[6]) if len(sys.argv)>6 else 1000; H=int(sys.argv[7]) if len(sys.argv)>7 else 1000; k=int(sys.argv[8]) if len(sys.argv)>8 else 1; mn=int(sys.argv[9]) if len(sys.argv)>9 else 150
c=car.Car(); I=[int(q) for q in sys.argv[5].split(',')]; Ds=[c.smooth(i,k=k) for i in I]; P=np.concatenate([d['P'] for d in Ds]); N=np.concatenate([d['N'] for d in Ds]); base=np.cumsum([0]+[d['G'].max()+1 for d in Ds]); G=np.concatenate([d['G']+b for d,b in zip(Ds,base)]); own=np.concatenate([np.full(len(d['P']),i) for i,d in zip(I,Ds)])
A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2; ar=np.bincount(G,A)
t=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist(),all_triangles=True); z=L.unit(tgt-eye); x=L.unit(np.cross(z,[0,0,1.])); y=np.cross(x,z); s=36/f/W
def row(j):
    a=np.full(W,-1); e=np.zeros(W)
    for i in range(W):
        d=Vector(z+x*((i+.5-W/2)*s)+y*((H/2-j-.5)*s)).normalized(); h=t.ray_cast(Vector(eye),d)
        if h[2] is not None: a[i]=G[h[2]]; e[i]=abs(h[1].dot(d))
    return a,e
if __name__=='__main__':
    with Pool(4) as p: R=p.map(row,range(H),8)
    M=np.array([r[0] for r in R]); E=np.array([r[1] for r in R]); im=np.zeros((H,W,3))
    for i in np.unique(M):
        if i>=0: im[M==i]=colorsys.hsv_to_rgb((i*.61803)%1,.5,1)
    im*=(.3+.7*E)[...,None]; g=Image.fromarray((im*255).astype(np.uint8)); q=ImageDraw.Draw(g); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
    from scipy import ndimage
    for i in np.unique(M):
        if i<0 or (M==i).sum()<mn: continue
        d=ndimage.distance_transform_edt(M==i); yy,xx=np.unravel_index(d.argmax(),d.shape); q.text((xx-8,yy-8),str(i),fill=(0,0,0),font=F); 
    g.save(sys.argv[4]); print('участков',len(ar)); 
    for i in np.argsort(-ar)[:40]:
        w=G==i; X=P[w].reshape(-1,3); print(i,'деталь',own[w][0],'см2 %.1f'%(ar[i]*1e4),'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f'%tuple(np.stack([X.min(0),X.max(0)],1).ravel()))
