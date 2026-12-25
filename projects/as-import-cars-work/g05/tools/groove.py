# канавки швов: вогнутые рёбра сетки BMW, собранные в цепочки: python groove.py "<номера>" <выход.json> [угол] [мин. длина мм]
import sys, os, json; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, car, geo, lib as L
from collections import defaultdict
ids=[int(q) for q in sys.argv[1].split(',')]; ang=float(sys.argv[3]) if len(sys.argv)>3 else 18; mn=float(sys.argv[4]) if len(sys.argv)>4 else 60
c=car.Car(); out={}; n0=0
for i in ids:
    D=c.raw(i); P=D['P']; w,V=geo.weld(P,3e-5); ok=(w[:,0]!=w[:,1])&(w[:,1]!=w[:,2])&(w[:,0]!=w[:,2]); w=w[ok]; Nf=np.cross(V[w[:,1]]-V[w[:,0]],V[w[:,2]]-V[w[:,0]]); Nf/=np.maximum(np.linalg.norm(Nf,axis=1),1e-15)[:,None]; Nv=D['N'][ok].mean(1); s=np.sign((Nf*Nv).sum(1)); Nf*=s[:,None]; Cn=V[w].mean(1)
    E=defaultdict(list)
    for t,(a,b,d) in enumerate(w):
        for u,v in ((a,b),(b,d),(d,a)): E[(min(u,v),max(u,v))].append(t)
    G=defaultdict(set)
    for (u,v),ts in E.items():
        if len(ts)!=2: continue
        t1,t2=ts; cs=np.clip(Nf[t1]@Nf[t2],-1,1); a=np.degrees(np.arccos(cs))
        if a<ang: continue
        if (Cn[t2]-Cn[t1])@Nf[t1]>0: G[u].add(v); G[v].add(u)      # вогнутое
    used=set(); L_=[]
    def walk(a,b):
        ch=[a,b]; used.add((min(a,b),max(a,b)))
        while True:
            q=ch[-1]; nx=[k for k in G[q] if (min(q,k),max(q,k)) not in used]
            if not nx: break
            d=V[ch[-1]]-V[ch[-2]]; d/=np.linalg.norm(d); k=max(nx,key=lambda k:((V[k]-V[q])@d)/max(np.linalg.norm(V[k]-V[q]),1e-12)); e=V[k]-V[q]
            if e@d/np.linalg.norm(e)<.3: break
            used.add((min(q,k),max(q,k))); ch.append(k)
        return ch
    for u in sorted(G,key=lambda k:len(G[k])):
        for v in list(G[u]):
            if (min(u,v),max(u,v)) in used: continue
            a=walk(u,v); X=V[a]; 
            if len(G[u])>1:
                nx=[k for k in G[u] if (min(u,k),max(u,k)) not in used]
                if nx: b=walk(u,nx[0]); a=b[::-1]+a[1:]; X=V[a]
            l=np.linalg.norm(np.diff(X,axis=0),axis=1).sum()*1e3
            if l>mn: L_.append((l,X))
    L_.sort(key=lambda q:-q[0]); print('деталь',i,'канавок',len(L_))
    for l,X in L_: out[n0]=dict(part=i,mm=float(l),P=X.tolist()); print('  %d: %.0f мм, %d точек, (%.3f %.3f %.3f) -> (%.3f %.3f %.3f)'%(n0,l,len(X),*X[0],*X[-1])); n0+=1
json.dump(out,open(sys.argv[2],'w'))
