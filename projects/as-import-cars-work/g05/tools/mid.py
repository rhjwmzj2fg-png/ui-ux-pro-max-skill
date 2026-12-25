# где на плоскости средней спинки (профиль BMW x(z)) лежат линии снимка
import sys, numpy as np, tri3
Z=np.array([.72,.75,.78,.81,.83,.85,.88,.92,.97,1.02,1.07,1.11,1.13,1.15,1.17,1.19,1.21,1.23,1.25,1.27,1.29]); XX=np.array([2.5778,2.5668,2.5695,2.5776,2.5877,2.5892,2.5964,2.6107,2.629,2.6476,2.6664,2.6822,2.6904,2.698,2.7053,2.716,2.7253,2.7357,2.7418,2.7509,2.7664])
def hit(c,q):
    o,d=tri3.ray(tri3.cam(c),*q); t=np.linspace(.6,3,6000); P=o+d*t[:,None]; g=P[:,0]-np.interp(P[:,2],Z,XX); k=np.nonzero((g[:-1]<0)&(g[1:]>=0))[0]; return P[k[0]].round(4).tolist() if len(k) else None
for a in sys.argv[1:]:
    c,pts=a.split(':'); print(c,[(q,hit(c,[float(v) for v in q.split(',')])) for q in pts.split()])
