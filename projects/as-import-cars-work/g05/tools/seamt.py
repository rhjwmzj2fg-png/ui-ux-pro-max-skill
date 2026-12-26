"""seamt.py: проба общего искателя щели вдоль линии (видимые кромки лучами)"""
import numpy as np, car, asm, lib as L, time
np.set_printoptions(linewidth=200,suppress=True,precision=1)
c=car.Car(); t0=time.time()
def slit(K, g, step=6., w=14., ds=.2, slope=1.8, out=None):
    """щель между панелями вдоль опорной линии g (м): в каждой точке нормаль наружу, вдоль поперечной линии лучами ищутся видимые кромки; мм"""
    g=L.spline(np.asarray(g,float),400) if len(g)>2 else np.asarray(g,float); g=L.resample(g,step*1e-3); T=np.gradient(g,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); C=np.array([2.2,0,.9]); P=K[0]['P']; m=P.mean(1); N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); S=K[1]; R=[]
    for p,t in zip(g,T):
        o=p-C; o/=np.linalg.norm(o); q=((m-p)**2).sum(1)<.028**2; v=N[q]; v=v*np.sign((v*o).sum(1))[:,None]; k=(v@o)/np.linalg.norm(v,axis=1).clip(1e-15)>.55; n=v[k].sum(0); n-=t*(n@t); n/=np.linalg.norm(n); s=np.cross(n,t); x=np.arange(-w,w+.01,ds); h=np.array([(lambda r: -99. if r is None else ((np.asarray(r)-p)@n)*1e3)(S.ray(p+(n*25+s*a)*1e-3,-n)[0]) for a in x]); R.append((p,t,n,s,x,h))
    return R
D=[asm.smooth(c,(i,),4,True) for i in (408,409,563,565,891)]; P=np.concatenate([np.asarray(d['P']) for d in D]); K=(dict(P=P),L.Skin(*[dict(P=np.asarray(d['P']),N=np.asarray(d['N'])) for d in D])); print('поверхность',len(P),round(time.time()-t0,1),'c')
G1=np.array([(3793,-677,1167),(3791,-676.5,1174),(3768,-672,1207),(3740,-667.5,1229),(3714,-663.5,1246.5)])*1e-3
G2=np.array([(3697,-674,1254.5),(3671,-687.5,1263.5),(3627.5,-696,1282),(3577.5,-694.5,1315),(3497,-683,1382),(3416,-666,1449),(3355,-650,1500),(3301,-635,1545),(3277,-625,1570),(3257,-606,1600),(3246,-577,1629)])*1e-3
for nme,g in (('у фонаря',G1),('стойка',G2)):
    R=slit(K,g,20. if nme!='у фонаря' else 12.); print(nme,len(R),round(time.time()-t0,1),'c')
    for p,t,n,s,x,h in R:
        i=np.arange(0,len(x),5); print((p*1e3).round(0),'n',n.round(2),'s',s.round(2),'h:',h[i].round(1).tolist())
