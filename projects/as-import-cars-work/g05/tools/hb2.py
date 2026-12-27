import numpy as np, car, asm, lib as L, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
c=car.Car(); n=int(sys.argv[1]); a,b=[ 'xyz'.index(q) for q in sys.argv[2]]; x0,x1,y0,y1=map(float,sys.argv[3].split(',')); 
f,ax=plt.subplots(1,2,figsize=(26,13*(y1-y0)/(x1-x0)+.5))
for q,D in zip(ax,(c.raw(n),asm.smooth(c,(n,),4,True))):
    P=np.asarray(D['P'],float)*1e3; N=np.asarray(D['N'],float); k=(P[...,a].max(1)>x0)&(P[...,a].min(1)<x1)&(P[...,b].max(1)>y0)&(P[...,b].min(1)<y1); P,N=P[k],N[k]
    s=np.concatenate([P[:,[i,j]][:,:,[a,b]] for i,j in ((0,1),(1,2),(2,0))]); q.add_collection(LineCollection(s,linewidths=.5 if q is ax[0] else .15,colors='k')); q.set_xlim(x0,x1); q.set_ylim(y0,y1); q.set_aspect('equal')
    if q is ax[0]: V=P.reshape(-1,3); W=N.reshape(-1,3); q.quiver(V[:,a],V[:,b],W[:,a],W[:,b],color='r',width=.0012,scale=28)
f.savefig(sys.argv[4],dpi=60,bbox_inches='tight'); print(k.sum())
