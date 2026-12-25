import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, lib as L, car, bench, geo
c=car.Car(); d0=c.raw(536); d=bench.caps(d0); W=bench.bplan()
def rep(D,t):
    P,N=D['P'],D['N']; g=L.unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])); m=P.mean(1); z=(m[:,1]>.50)&(m[:,1]<.612)&(m[:,0]>2.76)&(m[:,0]<2.89)&(m[:,2]>1.24); s=(g*N.mean(1)).sum(1); lo=z&(s<.3); up=z&(g[:,2]<.3); print(t,'в зоне',z.sum(),'против нормали',lo.sum(),'крутые',up.sum()); 
    for i in np.nonzero(up)[0][:14]: print('   ',P[i].round(4).tolist(),'g',g[i].round(2).tolist())
rep(d0,'raw'); rep(d,'caps'); A=geo.mend(dict(d,P=W(d['P'])),soft=19.); rep(A,'mend'); A=geo.tess(A,4); rep(A,'tess'); B=geo.fair(A,[np.array([(2.800,.5560,1.284),(2.852,.5560,1.288)])],r=.0455); rep(B,'fair')
