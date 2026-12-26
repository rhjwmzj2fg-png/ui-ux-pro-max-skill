# верхний край накладки стойки A (837) и обшивка потолка рядом: расстояния
import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.chdir(sys.path[0])
import bpy, numpy as np, lib as L, car as K
c=K.Car(); D=c.raw(837); ch=L.borders(D); 
for q in sorted(ch,key=lambda t:-len(t[0]))[:4]:
    P,N,cl=q; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; print('край',len(P),'длина %.3f'%s[-1],cl)
    R=c.raw(433); sk=L.Skin(R)
    for i in np.linspace(0,len(P)-1,min(6,len(P))).astype(int):
        r=sk.near(P[i]); d=np.linalg.norm(np.array(r[0])-P[i])
        print('%3d s%.3f'%(i,s[i]),P[i].round(4),N[i].round(2),'до потолка %.1f мм'%(d*1e3))
