# сравнить центры рельефа шва слева и справа (сиденье симметрично): python cen.py <номера> <имя=K_PAN:fold?> ...
import sys, os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, car, lib as L, uph, seat
c=car.Car(); I=[int(q) for q in sys.argv[1].split(',')]; ax=int(sys.argv[2]); cl=uph.Cloth(car.Car.smooth(c,*I,k=4)); sk=cl.skin()
for a in sys.argv[3:]:
    n,_,f=a.partition(':'); P=np.array(getattr(seat,n)); r=[]
    for sg in (1,-1):
        Q=P.copy(); Q[:,1]=.4+sg*(Q[:,1]-.4); C=L.resample(L.spline(Q,150),.0025); C=cl.center(sk,C,False,.0025,11.,bool(f),.03); C[:,1]=.4+sg*(C[:,1]-.4); r.append(C)
    t=np.linspace(P[0,ax],P[-1,ax],13); g=lambda C: np.interp(t,*(lambda k:(C[k,ax],C[k,1]))(np.argsort(C[:,ax])))
    print(n,'t',t.round(3)); print('  отметки',((g(P)-.4)*1e3).round(1)); print('  справа ',((g(r[0])-.4)*1e3).round(1)); print('  слева  ',((g(r[1])-.4)*1e3).round(1))
