import sys, numpy as np
sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car as K, arm, doorf as F, doorb as B, lib as L
c=K.Car(); D=c.raw(122); P=D['P'].reshape(-1,3,3)
def sec(P,x):
    o=[]
    for t in P[(P[...,0].min(1)<x)&(P[...,0].max(1)>x)]:
        for i in range(3):
            a,b=t[i],t[(i+1)%3]
            if (a[0]-x)*(b[0]-x)<0: s=(x-a[0])/(b[0]-a[0]); o.append(a+(b-a)*s)
    return np.array(o)
W=arm.Line(); Bl=W.at(W.dic(arm.B2_)); Ml=W.at(W.dic(arm.M_))
f=B.field(c,(128,),lambda u,v,w: True,1.,(6.,5.),(-190,165,-145,-30),f=F.S,gs=4.)
for x in np.arange(.88,1.45,.02):
    s=sec(P,x); 
    if len(s)==0: print('%.3f нет'%x); continue
    i=s[:,2].argmax(); j=np.argsort(-s[:,1])[:1]; zb=np.interp(x,Bl[:,0],Bl[:,2]) if Bl[0,0]<Bl[-1,0] else np.interp(x,Bl[::-1,0],Bl[::-1,2]); yb=np.interp(x,Bl[:,0],Bl[:,1]) if Bl[0,0]<Bl[-1,0] else np.interp(x,Bl[::-1,0],Bl[::-1,1])
    u,v=(1.04-x)*1e3,(zb-.945)*1e3; w=float(f(np.array([u]),np.array([v]))[0]); 
    print('%.3f верх 122 y %.1f z %.1f | ближе к салону y %.1f z %.1f | накладка B y %.1f z %.1f | панель там y %.1f, на 4 мм ниже %.1f, 10 мм ниже %.1f'%(x,s[i,1]*1e3,s[i,2]*1e3,s[j[0],1]*1e3,s[j[0],2]*1e3,yb*1e3,zb*1e3,-720+w,-720+float(f(np.array([u]),np.array([v-4]))[0]),-720+float(f(np.array([u]),np.array([v-10]))[0])))
