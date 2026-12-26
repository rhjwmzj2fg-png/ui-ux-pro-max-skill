# вершины детали BMW в рамке бампера, по кругу вокруг центра: rbv.py номер uц,zц
import sys, numpy as np, rbf, lib as L, geo
c=rbf.c; n=int(sys.argv[1]); uc,zc=[float(v) for v in sys.argv[2].split(',')]
D=c.raw(n); P=D['P'].reshape(-1,3)*1e3; N=D['N'].reshape(-1,3); v=rbf.inv(P); fr=rbf.frame(v[:,0])[1]; tx=np.stack([-fr[:,1],fr[:,0]],-1); nu=(N[:,:2]*tx).sum(1); nh=(N[:,:2]*fr).sum(1)
R={}
for q,a,b,e in zip(v.round(1),nu,N[:,2],nh): R.setdefault(tuple(q),[]).append((a,b,e))
o=[]
for q,l in R.items():
    l=np.array(l); u=[]
    for m in l:
        if not any(m@w>.985 for w in u): u.append(m)
    o.append((np.degrees(np.arctan2(q[1]-zc,q[0]-uc)),np.hypot(q[1]-zc,q[0]-uc),q,u))
o.sort(key=lambda t:(round(t[0]/float(sys.argv[3]) if len(sys.argv)>3 else t[0]/6),t[1]))
print(n,'вершин',len(o))
for a,r,q,u in o: print('%4.0f° r%5.0f  u%7.1f z%6.1f h%6.1f  '%(a,r,*q),' | '.join('%.2f,%.2f,%.2f'%tuple(m) for m in u[:3]))
