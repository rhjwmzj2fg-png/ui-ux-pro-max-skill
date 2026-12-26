# где сглаживание PN уходит от граней BMW: деталь, наибольший отход (мм), длина ребра, место
import numpy as np, car, asm, sys
c=car.Car(); k=4; R=[]
def flat(P,k):
    T=[]
    for i in range(k):
        for j in range(k-i):
            T.append([(i,j),(i+1,j),(i,j+1)])
            if i+j<k-1: T.append([(i+1,j),(i+1,j+1),(i,j+1)])
    return T
lo,hi=int(sys.argv[1]),int(sys.argv[2])
for n in sorted(c.I):
    if n<lo or n>hi: continue
    try: r=c.raw(n); s=c.smooth(n,k=k)
    except Exception as e: continue
    q=s['P'].reshape(-1,3); 
    import lib as L
    from mathutils.bvhtree import BVHTree
    P=r['P']; e=np.linalg.norm(np.roll(P,-1,1)-P,axis=2).max(1)
    t=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist(),all_triangles=True)
    u=np.unique(q.round(5),axis=0)
    if len(u)>30000: u=u[np.random.default_rng(1).permutation(len(u))[:30000]]
    d=[t.find_nearest(x) for x in u]; dd=np.array([v[3] for v in d])*1e3; i=dd.argmax()
    if dd[i]>.8: R.append((dd[i],n,u[i].round(3).tolist(),round(float(e[d[i][2]]*1e3)),int((dd>.8).sum())))
for v in sorted(R,reverse=True): print('%.1f мм деталь %d у %s, ребро %d мм, точек %d'%v)
