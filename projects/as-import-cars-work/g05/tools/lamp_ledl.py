# линии заднего угла светодиодной фары: точка фото -> плоскость детали 1277
import sys,os; X=os.environ['X5DIR']; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path[:0]=[D0,X]; os.chdir(X)
import numpy as np; from tri3 import cam, ray; import car as K, lib as L
c=K.Car(); C=cam('x31L')
def plane(i):
    D=c.raw(i); P=D['P']; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(n,axis=1); m=(n.sum(0)); m/=np.linalg.norm(m); q=(P.mean(1)*A[:,None]).sum(0)/A.sum(); r=((P.reshape(-1,3)-q)@m)*1e3; return q,m,(r.min().round(1),r.max().round(1))
q,m,r=plane(1277); print('плоскость 1277',(q*1e3).round(1),m.round(3),'разброс мм',r); sk=L.Skin(c.raw(1277))
def at(u,v):
    e,d=ray(C,520+u/20,418+v/20); e=np.array(e).ravel(); d=np.array(d).ravel(); h=sk.ray(tuple(e),tuple(d))[0]; t=((q-e)@m)/(d@m); p=e+d*t; f=lambda p:'(%.1f, %.1f, %.1f)'%(p[0]*1e3,-p[1]*1e3,p[2]*1e3)
    return f(p)+(' на детали '+f(h) if h is not None else ' мимо')
for nm,L_ in {'A':[(520,530),(770,475),(1000,445)],'B':[(440,635),(640,600),(720,585),(1095,515)],'C':[(360,745),(1030,615)],'D':[(0,910),(280,850),(860,735)],'E':[(0,985),(180,940),(650,845)],'F':[(0,1050),(450,965)],'G':[(0,1140),(250,1085)],'лев1':[(505,420),(210,850)],'лев2':[(555,400),(275,840)],'прав':[(840,325),(1110,535)],'верх':[(550,350),(830,318),(1000,295)],'рама внутр':[(1000,270),(1260,460),(1010,640),(450,985),(110,1195)],'рама внеш':[(1040,275),(1385,465),(800,850),(240,1200)]}.items(): print(nm,'; '.join(at(*p) for p in L_))
