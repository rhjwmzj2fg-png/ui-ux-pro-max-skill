# org.py: фронтальный снимок, развёрнутый на поверхность ламелей (slat) или рёбер (rib) решётки BMW: a (подпись знаковая, + = левая сторона) × z, мм
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); sys.path.insert(0,'.')
import numpy as np, car, lib as L, front, os
from PIL import Image, ImageDraw
out,cam,mm,what,rng,gam=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4],[float(v) for v in sys.argv[5].split(',')],float(sys.argv[6]) if len(sys.argv)>6 else 1.
c=car.Car(); V=[]
for n in (tuple(front.SLAT) if what=='slat' else front.RIB):
    p=np.unique(front.loc(c.raw(n)['P']).reshape(-1,3).round(2),axis=0); g=front.height(c,n); o=front.loop(c,n); V.append(np.c_[o[:,:2],g(o[:,0],o[:,1])])
V=np.vstack(V); f=L.tps(V,50.); res=f(V[:,0],V[:,1])-V[:,2]; print(what,'невязка поверхности',round(float(np.sqrt((res**2).mean())),2),'мм, h от',V[:,2].min().round(1),'до',V[:,2].max().round(1))
np.savez('org-%s.npz'%what,V=V)
import json; from scipy.ndimage import map_coordinates as mc; from scipy.interpolate import RectBivariateSpline as RB
J=json.load(open(f'cam-{cam}.json')); G=np.asarray(Image.open(J['photo']).convert('RGB'),float); s=G.shape[1]/J['size'][0]
a=np.arange(rng[0],rng[1],mm); z=np.arange(rng[3],rng[2],-mm); A,Z=np.meshgrid(a,z); ga=np.arange(40.,400.,4.); gz=np.arange(600.,900.,4.); GA,GZ=np.meshgrid(ga,gz,indexing='ij'); H=RB(ga,gz,f(GA,GZ)).ev(np.abs(A),Z); P=np.stack([-H,-A,Z],-1)/1e3
M=np.array(J['matrix']); R=M[:3,:3]; e=M[:3,3]; q=(P.reshape(-1,3)-e)@R; F=J['f']; x=q[:,0]/-q[:,2]; y=-q[:,1]/-q[:,2]; r2=x*x+y*y; d=1+J.get('k1',0)*r2+J.get('k2',0)*r2*r2; c0=J.get('c0',[0,0]); u=(J['size'][0]/2+c0[0]+F*x*d)*s; v=(J['size'][1]/2+c0[1]+F*y*d)*s
I=np.stack([mc(G[...,k],[v-.5,u-.5],order=3,mode='nearest') for k in range(3)],-1).reshape(A.shape+(3,)); np.savez('org-%s-%s.npz'%(what,'L' if rng[0]>0 else 'R'),I=I.astype(np.uint8),a=a,z=z)
I=np.clip(I/255,0,1)**(1/gam)*255; W=Image.fromarray(I.astype(np.uint8)); dr=ImageDraw.Draw(W)
for t in np.arange(np.ceil(rng[0]/10)*10,rng[1],10): dr.line([((t-rng[0])/mm,0),((t-rng[0])/mm,W.size[1])],fill=(255,220,0)); dr.text(((t-rng[0])/mm+2,1),f'{t:.0f}',fill=(255,60,60))
for t in np.arange(np.ceil(rng[2]/20)*20,rng[3],20): dr.line([(0,(rng[3]-t)/mm),(W.size[0],(rng[3]-t)/mm)],fill=(90,200,255)); dr.text((1,(rng[3]-t)/mm+1),f'{t:.0f}',fill=(255,60,60))
W.save(out,quality=93); print(W.size)
