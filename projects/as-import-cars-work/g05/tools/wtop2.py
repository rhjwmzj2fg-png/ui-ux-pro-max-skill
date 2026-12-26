# верхний силуэт крышки по оболочке (только внутри контура крышки) против BMW
import numpy as np, sys, car, exmir as E
from wprof import prof, us
c=car.Car(); a=prof(E.loc(c.raw(1287)['P']))[:,0]
low,rear=E.line(E.LOW,300,.02),E.line(E.REAR,600,.6); Z=E.Zone(np.r_[low,rear[::-1][1:-1]],1.5); U,V=np.meshgrid(np.arange(-112,236,.5),np.arange(20,192,.5))
def top(s):
    P=s.P(U,V); k=Z(P)<0; q=P[k]; return np.array([q[np.abs(q[:,0]-u)<.8][:,1].max() if (np.abs(q[:,0]-u)<.8).any() else np.nan for u in us])
for ws,cor in [eval(x) for x in sys.argv[1:]]:
    E.Shell.ws=ws; E.Shell.corner=staticmethod(cor); s=E.Shell(c,log=False); t=top(s)-a; print(ws,'откл. сред %.2f'%np.abs(s.res).mean(),' '.join('%.1f'%x for x in t))
