# сдвиг видимых (u,s) на поверхности со смещением h: python par.py "u,s,h u,s,h ..."
import sys, numpy as np; from tri3 import cam, ray; from unroll import CS
C=cam('c10'); E=None
def prof(s): q=CS(s); d=CS(s,1); t=d/np.linalg.norm(d); return q,t
def real(u,s,h):
    q,t=prof(s); P=np.array([q[0],u*1e-3,q[1]]); e=np.array(C['eye']); d=P-e
    a=s
    # ищем точку на луче, лежащую на смещённой поверхности
    from scipy.optimize import brentq
    def f(k):
        X=e+d*k; best=min(((X[0]-CS(v)[0])**2+(X[2]-CS(v)[1])**2,v) for v in np.linspace(max(0,s-25),min(286,s+25),201)); v=best[1]; q,t=prof(v); n=np.array([-t[1],t[0]]); return ((X[[0,2]]-q)@n)*1e3-h, v
    lo,hi=.93,1.07; g=lambda k:f(k)[0]
    k=brentq(g,lo,hi,xtol=1e-6); X=e+d*k; return X[1]*1e3, f(k)[1]
if __name__=='__main__':
    for w in sys.argv[1].split(): u,s,h=map(float,w.split(',')); a,b=real(u,s,h); print(w,'->','%.1f %.1f'%(a,b))
