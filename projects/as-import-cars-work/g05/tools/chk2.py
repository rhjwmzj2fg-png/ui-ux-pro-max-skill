import numpy as np, car, post
c=car.Car()
for k,i in (('B1',1020),('B2',1093),('M',1091),('C',1088)):
    D=c.raw(i); P=np.asarray(D['P'],float).reshape(-1,3)*1e3; N=np.asarray(D['N'],float).reshape(-1,3); q=np.round(np.c_[P,N],3); q=np.unique(q,axis=0); q=q[q[:,4]<-.75]
    E={'B1':post.B1,'B2':post.B2,'M':post.M,'C':post.C}[k]; a=post.line(E[0],q[:,2]); b=post.line(E[1],q[:,2]); t=(q[:,0]-a)/(b-a); d=-q[:,1]-post.H(k,q[:,0],q[:,2]); o=np.argsort(q[:,2]); s=(t>-.05)&(t<1.05)
    print(k,i,len(q),'вершин; z, доля ширины, |y|-H:'); print('  '+'  '.join(f'{q[j,2]:.0f}/{t[j]:.2f}:{d[j]:+.2f}' for j in o if s[j])[:2600])
