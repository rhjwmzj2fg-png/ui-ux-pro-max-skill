import numpy as np, sys; sys.path.insert(0,'.'); import car as C, lib as L; from scipy.optimize import least_squares
c=C.Car(); ids=list(range(812,833))+[410,411,408,415,413,414]
R=[]
for i in ids:
    P=c.raw(i,mend=False)['P'].reshape(-1,3); P=P[P[:,1]<0]; 
    if len(P): R.append((i,P.min(0).round(3),P.max(0).round(3)))
for r in R: print(*r)
print('шины', [ (i,c.raw(i,mend=False)['P'].reshape(-1,3).min(0).round(4),c.raw(i,mend=False)['P'].reshape(-1,3).max(0).round(4)) for i in (574,576)])
print('диски торм.', [ (i,c.raw(i,mend=False)['P'].reshape(-1,3).min(0).round(4),c.raw(i,mend=False)['P'].reshape(-1,3).max(0).round(4)) for i in (1060,1062,911,915,916)])
# край арки: наибольший |y| накладок: точки накладок рядом с кругом
A=np.concatenate([c.raw(i,mend=False)['P'].reshape(-1,3) for i in list(range(812,833))]); A=A[A[:,1]<-.85]
for nm,x0 in (('перед',-.0635),('зад',2.9335)):
    B=A[(np.abs(A[:,0]-x0)<.62)&(A[:,2]>.35)]; t=np.degrees(np.arctan2(B[:,2]-.3765,B[:,0]-x0)); r=np.hypot(B[:,2]-.3765,B[:,0]-x0); E=[]
    for a in np.arange(5,176,5):
        m=np.abs(t-a)<2.5
        if m.any(): j=np.where(m)[0][r[m].argmin()]; E.append((B[j,0],B[j,2],B[j,1],r[j]))
    E=np.array(E); f=lambda p:np.hypot(E[:,0]-p[0],E[:,1]-p[1])-p[2]; s=least_squares(f,[x0,.38,.42],loss='soft_l1',f_scale=.004); print(nm,'центр арки x %.4f z %.4f R %.4f'%tuple(s.x),'остаток мм',np.round(np.median(np.abs(f(s.x)))*1e3,1)); print(np.round(E,3).tolist())
