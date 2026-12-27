import numpy as np, car, asm, lib as L
c=car.Car(); B={}
for n in (408,415):
    D=asm.smooth(c,(n,),4,True); D=dict(P=np.asarray(D['P'],float),N=np.asarray(D['N'],float)); D=L.mirror(dict(D,uv=np.zeros(D['P'].shape[:2]+(2,)))) if n==415 else D
    bs=sorted(L.borders(D,2e-5),key=lambda q:-len(q[0])); print(n,[len(b[0]) for b in bs[:5]]); 
    b=min(bs[:6],key=lambda q:np.linalg.norm(np.asarray(q[0])*1e3-np.array([3150,-690,1480]),axis=1).min()); B[n]=(np.asarray(b[0])*1e3,np.asarray(b[1],float))
P,N=B[408]; Q,M=B[415]
near=lambda P,q: np.linalg.norm(P-np.array(q,float),axis=1).argmin()
a,m0,e=near(P,(2658,-647,1631)),near(P,(2872.2,-646.2,1619.2)),near(P,(2850,-833.5,1198.3)); s=1 if (m0-a)%len(P)<len(P)/2 else -1
i=[(a+s*k)%len(P) for k in range((s*(e-a))%len(P)+1)]
print('точка левого края | расстояние до правого края | нормаль лев | нормаль прав')
for k in i[::max(1,len(i)//60)]:
    j=np.linalg.norm(Q-P[k],axis=1).argmin(); print('(%.1f,%.1f,%.1f) %.2f  d=(%.2f,%.2f,%.2f) n=(%.2f,%.2f,%.2f) m=(%.2f,%.2f,%.2f)'%(*P[k],np.linalg.norm(Q[j]-P[k]),*(Q[j]-P[k]),*N[k],*M[j]))
np.savez('hem.npz',P=P,N=N,Q=Q,M=M)
