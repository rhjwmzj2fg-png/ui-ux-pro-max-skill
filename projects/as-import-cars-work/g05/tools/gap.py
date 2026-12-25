# пересечение лучей снимка с профилем кожаного валика 541 (протянут вдоль y): python gap.py "c10:x,y x,y" … ; s = длина дуги от нижнего края, мм
import sys, numpy as np, tri3
Q=np.array([(2.5385,.6500),(2.5404,.6589),(2.5428,.6706),(2.547,.6806),(2.5511,.6907),(2.5553,.7006),(2.5608,.7092),(2.5689,.7152),(2.5818,.7172),(2.6003,.7122),(2.6120,.7075),(2.6225,.7018)]); from scipy.interpolate import CubicSpline
l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; f=CubicSpline(l,Q); S=np.linspace(0,l[-1],3000); C=f(S)
def hit(c,q):
    o,d=tri3.ray(tri3.cam(c),*q); b=None   # в плоскости xz луч = прямая
    n=np.array([d[2],-d[0]]); g=(C-o[[0,2]])@n; k=np.nonzero(g[:-1]*g[1:]<=0)[0]
    if not len(k): return None
    t=[((C[i]-o[[0,2]])@d[[0,2]])/(d[[0,2]]@d[[0,2]]) for i in k]; j=int(np.argmin(t)); P=o+d*t[j]; return dict(y=round(float(P[1]),4),s=round(float(S[k[j]]*1e3),1),z=round(float(P[2]),4))
if __name__=='__main__':
    print('длина дуги',l.round(4))
    for a in sys.argv[1:]:
        c,pts=a.split(':'); print(c)
        for q in pts.split(): print('  ',q,hit(c,[float(v) for v in q.split(',')]))
