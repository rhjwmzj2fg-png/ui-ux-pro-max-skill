import numpy as np, car
c=car.Car(); g=lambda n: np.unique(np.round(np.asarray(c.raw(n)['P'],float).reshape(-1,3)*1e3,1),axis=0)
a=g(920); print('920 зад', a[a[:,0]>a[:,0].max()-9].tolist())
b=g(371); print('371 перед', b[(b[:,0]<b[:,0].min()+9)|((b[:,0]<2862)&(b[:,2]<1300))].tolist()[:60])
d=g(919); print('919 зад', d[d[:,0]>d[:,0].max()-9].tolist())
q=g(1269); A=lambda p: np.stack([p[:,0]*0+1,p[:,0]-2900,p[:,2]-1420,(p[:,0]-2900)**2,(p[:,0]-2900)*(p[:,2]-1420),(p[:,2]-1420)**2,(p[:,2]-1420)**3],1); s=np.linalg.lstsq(A(q),-q[:,1],rcond=None)[0]; r=-q[:,1]-A(q)@s; print('стекло 1269', len(q), 'откл макс',abs(r).max().round(2), [float('%.5g'%v) for v in s])
z=np.arange(1225,1611,40.); x=2754.8-.4447*(z-1400); print([(int(zz),round(float((A(np.array([[xx+28,0,zz]]))@s)[0]),1)) for xx,zz in zip(x,z)])
