import numpy as np, car, lib as L
c=car.Car()
for i in (806,807,808):
    D=c.raw(i); P=np.unique(D['P'].reshape(-1,3).round(6),axis=0)*1e3; m=P.mean(0); 
    # плоскость по крайним точкам (край диска)
    u,s,v=np.linalg.svd(P-m); n=v[2]; o=np.array({806:(-1,0,1),807:(1,0,.5)}.get(i,(0,-1,0)),float); n=n if n@o>0 else -n
    q=P-m; h=q@n; r=np.linalg.norm(q-h[:,None]*n,axis=1); k=np.argsort(r); print(i,'точек',len(P),'центр',m.round(2),'нормаль',n.round(4)); 
    b=np.round(r).astype(int)
    for x in np.unique(b): print('  r≈%d: h %.2f…%.2f (%d)'%(x,h[b==x].min(),h[b==x].max(),(b==x).sum()),end=';')
    print()
