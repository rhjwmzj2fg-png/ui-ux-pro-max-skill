# гнездо камеры и стекло зеркала в CAD BMW
import numpy as np, car, geo, exmir as E
c=car.Car(); np.set_printoptions(suppress=True,precision=3,linewidth=180)
def rings(n,tol=2e-5):
    d=c.raw(n); P=E.loc(d['P']); w,W=geo.weld(d['P'],tol); ed={}
    for t in range(len(P)):
        for k in range(3): a,b=w[t,k],w[t,(k+1)%3]; ed.setdefault((min(a,b),max(a,b)),[]).append((a,b))
    nx={}; pos={w[t,k]:P[t,k] for t in range(len(P)) for k in range(3)}
    for e,l in ed.items():
        if len(l)==1: nx.setdefault(l[0][0],[]).append(l[0][1])
    out=[]; seen=set()
    for s0 in list(nx):
        if s0 in seen: continue
        L=[s0]; seen.add(s0); cur=nx[s0][0]
        while cur!=s0 and cur in nx and cur not in seen: L.append(cur); seen.add(cur); cur=nx[cur][0]
        out.append(np.array([pos[i] for i in L]))
    return sorted(out,key=lambda q:-len(q))
def plane(Q): m=Q.mean(0); u,s,v=np.linalg.svd(Q-m); return m,v[2]*np.sign(v[2]@np.array([.5,-.3,.7])),s
if __name__=='__main__':
    for q in rings(1220):
        print(1220,len(q),q.mean(0),np.ptp(q,axis=0))
        if len(q)<16 and np.linalg.norm(q.mean(0)-[1103.5,1145.5,-910])<15: m,n,s=plane(q); print('камера: центр',m,'ось',n,'радиусы',np.linalg.norm(q-m,axis=1)); print(q)
    for n in (1221,1299,1300,1301,1261,1262):
        R=rings(n); print(n,[len(r) for r in R][:6],[r.mean(0).round(1).tolist() for r in R[:2]])
    q=E.loc(c.raw(1221)['P']).reshape(-1,3); print('1221',np.unique(q.round(1),axis=0)[:40])
    P=E.loc(c.raw(1299)['P']).reshape(-1,3); N=E.ln(c.raw(1299)['N']).reshape(-1,3); n=np.array([-.2771,.0408,-.96]); k=(N@n)>.97; Q=np.unique(P[k].round(1),axis=0); A=np.c_[2*Q,np.ones(len(Q))]; x=np.linalg.lstsq(A,(Q**2).sum(1),rcond=None)[0]; R=np.sqrt(x[3]+x[:3]@x[:3]); print('стекло: точек',len(Q),'сфера центр',x[:3],'R',R,'невязка',np.abs(np.linalg.norm(Q-x[:3],axis=1)-R).max()); m,nn,s=plane(Q); print('плоскость: невязка',np.abs((Q-m)@nn).max(),'нормаль',nn)
    r=rings(1299); print('контур стекла',r[0].round(1).tolist())
