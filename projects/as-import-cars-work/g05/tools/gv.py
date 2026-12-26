# видимые кромки деталей BMW в снимке: лучи из камеры, картинка номеров деталей с границами поверх фото. gv.py <камера> x0,y0,x1,y1 <масштаб> <выход> номера [яркость]
import sys,os,json; sys.path.insert(0,os.environ['X5DIR']); sys.path.insert(0,os.environ['PYTHONPATH'])
import numpy as np, car, lib as L
from PIL import Image
from scipy.spatial.transform import Rotation as Ro
from mathutils.bvhtree import BVHTree
from mathutils import Vector
cam,box,k,out,ids=sys.argv[1],[float(v) for v in sys.argv[2].split(',')],float(sys.argv[3]),sys.argv[4],[]; g=float(sys.argv[6]) if len(sys.argv)>6 else 1
for q in sys.argv[5].split(','):
    a,*b=q.split('-'); ids+=list(range(int(a),int((b or [a])[0])+1))
c=car.Car(); P=[];F=[];T=[];n0=0
for i in ids:
    q=np.asarray(c.raw(i)['P']).reshape(-1,3); P.append(q); F.append(np.arange(len(q)).reshape(-1,3)+n0); T+= [i]*(len(q)//3); n0+=len(q)
P=np.vstack(P);F=np.vstack(F);T=np.array(T); t=BVHTree.FromPolygons(P.tolist(),F.tolist())
C=json.load(open(f'cam-{cam}.json')); R=Ro.from_rotvec(C['rvec']).as_matrix(); e=np.array(C['eye']); f=C['f']; W,H=C['size']; c0=np.array(C.get('c0',[0,0])); k1,k2=C.get('k1',0),C.get('k2',0)
w,h=int((box[2]-box[0])*k),int((box[3]-box[1])*k); u,v=np.meshgrid(box[0]+(np.arange(w)+.5)/k,box[1]+(np.arange(h)+.5)/k); a=np.stack([(u-W/2-c0[0])/f,(v-H/2-c0[1])/f],-1); b=a.copy()
for _ in range(12): r2=(b**2).sum(-1,keepdims=True); b=a/(1+k1*r2+k2*r2*r2)
d=np.concatenate([b,np.ones(b.shape[:2]+(1,))],-1)@R; d/=np.linalg.norm(d,axis=-1,keepdims=True); I=np.zeros((h,w),int); D=np.zeros((h,w)); N=np.zeros((h,w,3))
for y in range(h):
    for x in range(w):
        q=t.ray_cast(Vector(e),Vector(d[y,x]))
        if q[0] is not None: I[y,x]=T[q[2]]; D[y,x]=q[3]; N[y,x]=q[1]
np.savez(out+'.npz',I=I,D=D,N=N,box=box,k=k)
im=Image.open(C['photo']).convert('RGB'); s=im.size[0]/W; im=im.crop([int(round(q*s)) for q in box]).resize((w*2,h*2),3); G=np.clip((np.asarray(im)/255.)**(1/g)*255,0,255).astype(np.uint8)
E=np.zeros((h,w),bool); E[:,1:]|=(I[:,1:]!=I[:,:-1])|(abs(D[:,1:]-D[:,:-1])>.006); E[1:]|=(I[1:]!=I[:-1])|(abs(D[1:]-D[:-1])>.006); K=np.zeros((h,w),bool); K[:,1:]|=(N[:,1:]*N[:,:-1]).sum(-1)<.94; K[1:]|=(N[1:]*N[:-1]).sum(-1)<.94
B=np.kron(K&~E,[[1,0],[0,0]]).astype(bool); G[B]=(60,170,255); B=np.kron(E,[[1,0],[0,0]]).astype(bool); G[B]=(255,40,40); Q=Image.fromarray(G)
from PIL import ImageDraw
dr=ImageDraw.Draw(Q); st=float(os.environ.get('GRID',10))
for t in np.arange(np.ceil(box[0]/st)*st,box[2],st): X_=(t-box[0])*k*2; dr.line([(X_,0),(X_,Q.size[1])],fill=(255,220,0)); dr.text((X_+2,1),f'{t:.0f}',fill=(255,0,200))
for t in np.arange(np.ceil(box[1]/st)*st,box[3],st): Y_=(t-box[1])*k*2; dr.line([(0,Y_),(Q.size[0],Y_)],fill=(0,220,255)); dr.text((1,Y_+1),f'{t:.0f}',fill=(255,0,200))
Q.save(out,quality=93); print(G.shape)
