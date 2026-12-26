# связка снимков 3, 4, 5, 9 по консоли: у каждой камеры малая поправка положения (4 мм) и поворота (5 мрад); край консоли = жёлоб обшивки BMW
from oh import *; from osym3 import T, EDGE; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro; import json, copy
T['T'].pop('c9'); T['T']['c9']=((834,122),None)
cams=['c3','c4','c5','c9']; C0={c:cam(c) for c in cams}; K=list(T)
def mod(c,s):
    C=copy.copy(C0[c]); C['eye']=list(np.array(C['eye'])+s[:3]/1e3); C['rvec']=(Ro.from_rotvec(s[3:6]/1e3)*Ro.from_rotvec(C['rvec'])).as_rotvec().tolist(); return C
def un(q): return {c:mod(c,q[6*i:6+6*i]) for i,c in enumerate(cams)},q[6*len(cams):].reshape(-1,3)
E0=(105.6,-8.4)
def rl(C,p): e,d=ray(C,*p); return loc(e),loc(e+d)-loc(e)
def f(q,full=False):
    cs,X=un(q); r=[]; out={}
    for k,x in zip(K,X):
        for c,(R,Lf) in T[k].items():
            for s,p in ((-1,R),(1,Lf)):
                if p is None: continue
                e=proj(cs[c],wor((s*x[0],x[1],x[2])))-p; r+=list(e/1.2); out.setdefault(k,[]).append((c,*[float(t) for t in e.round(1)]))
    ed={}
    for c,(R,Lf) in EDGE.items():
        for s,l in ((-1,R),(1,Lf)):
            for p in l: e,d=rl(cs[c],p); t2=(E0[1]-e[2])/d[2]; u=e[0]+d[0]*t2; r.append((s*u-E0[0])/1.5); ed.setdefault(c+'RL'[s>0],[]).append(round(float(s*u),1))
    if full: return out,ed
    r+=[x[0]*.5 for k,x in zip(K,X) if k in('ромб1','черта','ромб2')]
    pr=q[:6*len(cams)].reshape(-1,6)/[4,4,4,5,5,5]; return np.r_[np.array(r),pr.ravel()]
if __name__=='__main__':
    X0=dict(T=(84,-50,4),E=(29.6,-1,6),D=(27.6,55,6),C=(50.5,91,3),B=(91,88,0)); X0.update({'делит верх':(42,96,4),'делит низ':(55.5,119,1),'значок':(70,108,2),'ромб1':(0,13,3),'черта':(0,23,3),'ромб2':(0,34,3)})
    x0=np.r_[np.zeros(6*len(cams)),np.concatenate([X0[k] for k in K])]; s=least_squares(f,x0,loss='soft_l1'); cs,X=un(s.x); o,ed=f(s.x,True)
    for i,c in enumerate(cams): print(c,'глаз мм',s.x[6*i:6*i+3].round(1),'поворот мрад',s.x[6*i+3:6*i+6].round(1))
    print(ed)
    for k,x in zip(K,X): print('%-12s u %6.1f v %6.1f w %5.1f '%(k,*x),' '.join('%s(%.0f,%.0f)'%t for t in o[k]))
    json.dump({c:cs[c] for c in cams},open('ohcams.json','w'))
