# чья поверхность видна спереди вдоль верхнего края стекла фары
import sys,os; X=os.environ['X5DIR']; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path[:0]=[D0,X]; os.chdir(X)
import numpy as np; from tri3 import cam; import car as K, lib as L
c=K.Car(); ids=[407,410,411,431,432,833,1309,1235,1199,1198]+list(range(1029,1046)); S={i:L.Skin(c.raw(i)) for i in ids}
ln=c.smooth(1309,k=2); B=sorted(L.borders(ln),key=lambda b:-len(b[0]))[0][0]; B=np.array(B); C=B.mean(0); eye=np.array(cam('mw4L')['eye'])
up=[p for p in B[::6] if p[2]>.80]
for p in sorted(up,key=lambda p:p[1])[::1]:
    q=(C-p)*[0,0,1]; q=np.array([0,0,-1.]); r=[]
    for d in (-.004,.0,.004,.008,.012):
        t=p+q*d; v=t-eye; h=[(np.linalg.norm(np.array(s.ray(tuple(eye),tuple(v))[0])-eye),i) for i,s in S.items() if s.ray(tuple(eye),tuple(v))[0] is not None]; h.sort(); r.append('%s'%','.join('%d@%+.0f'%(i,(m-np.linalg.norm(v))*1e3) for m,i in h[:3]))
    print('a %.0f z %.0f'%(-p[1]*1e3,p[2]*1e3),' | '.join(r))
