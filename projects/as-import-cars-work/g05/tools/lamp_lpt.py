# точки вырезок (Париж a1/a2, Китай 27 верх/низ) на заданных поверхностях фары: мм (x, |y|, z)
import sys,os; X=os.environ['X5DIR']; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path[:0]=[D0,X]; os.chdir(X)
import numpy as np; from tri3 import cam, ray
import car as K, lib as L
P=cam('p44B'); Q=cam('x27k')
MAP=dict(a1=(P,430,600,230/1900.),a2=(P,620,570,280/1900.),b1=(Q,422,610,218/1700.),b2=(Q,620,552,270/1700.))
def R(k,u,v): C,x0,y0,s=MAP[k]; r=ray(C,x0+u*s,y0+v*s); return np.array(r[0]),np.array(r[1])/np.linalg.norm(r[1])
def plane(a,b,c): a,b,c=(np.array([p[0],-p[1],p[2]])*1e-3 for p in (a,b,c)); n=np.cross(b-a,c-a); return a,n/np.linalg.norm(n)
def onp(pl,k,pts,off=0.):
    out=[]
    for u,v in pts: e,d=R(k,u,v); t=((pl[0]-e)@pl[1])/(d@pl[1]); X=e+d*t; out.append((X*[1e3,-1e3,1e3]).round(1).tolist())
    return out
def onsk(sk,k,pts):
    out=[]
    for u,v in pts: e,d=R(k,u,v); p,n=sk.ray(tuple(e),tuple(d)); out.append(None if p is None else (np.array(p)*[1e3,-1e3,1e3]).round(1).tolist())
    return out
if __name__=='__main__':
    c=K.Car(); W1=plane((-812,506,848),(-755,557,848),(-728,564,806)); RB=plane((-515,880,850),(-375,912,850),(-515,880,800)); brow=L.Skin(c.raw(1199),c.raw(1289))
    print('кристалл P44 на W1',onp(W1,'a1',[(255,350),(565,290),(615,380),(590,490),(370,490)])); print('кристалл x27 на W1',onp(W1,'b1',[(290,355),(600,300),(655,370),(645,470),(400,470)]))
    print('линия E1 P44',onp(W1,'a1',[(550,210),(600,265),(640,310),(690,370),(750,435)])); print('рама лев. P44 внутр. край',onp(W1,'a1',[(155,200),(155,270),(260,370),(385,515)]))
    print('V-рама x27: верх, угол, низ',onp(RB,'b2',[(1340,166),(1462,275),(1000,585)])); print('V-рама P44',onp(RB,'a2',[(1310,90),(1463,205),(860,640)])); print('рама у световода P44 на пл. рёбер',onp(RB,'a2',[(800,215),(925,375),(935,450),(850,630)])); print('рама у световода x27',onp(RB,'b2',[(850,296),(985,480),(1000,500),(975,580)]))
    print('рёбра P44 (светлые), x=1000',onp(RB,'a2',[(1000,y) for y in (186,213,240,268,296,325,352,381,408,436,463,490,517,543)]))
    print('текст x27 на брови',onsk(brow,'b2',[(955,196),(1125,151),(955,180),(1125,135)])); print('табличка под текстом x27',onsk(brow,'b2',[(845,232),(900,185),(1300,115),(1400,135),(960,247),(1190,215)]))
