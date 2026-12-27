import numpy as np, car
c=car.Car()
E={1020:((1732.5,.3085),(1810.9,.2565)),1093:((1816.1,.2565),(1904.3,.1265)),1088:((2720.3,-.4447),(2754.8,-.4447)),1091:((2468.1,.1245),(2491.6,.1250))}
T=[(0,0),(0,1),(0,2),(0,3),(1,0),(1,1),(1,2),(2,0),(2,1)]
for n in (1020,1093,1088,1091):
    D=c.raw(n); P=np.asarray(D['P'],float).reshape(-1,3)*1e3; N=np.asarray(D['N'],float).reshape(-1,3); N/=np.linalg.norm(N,axis=1)[:,None]; k=(N[:,1]<-.75)
    q,i=np.unique(np.round(np.c_[P[k],N[k]*50],0 if 0 else 1),axis=0,return_index=True); p=P[k][i]; nn=N[k][i]; (a,sa),(b,sb)=E[n]; z=p[:,2]-1400; xa,xb=a+sa*z,b+sb*z; hw=(xb-xa)/2; u=(p[:,0]-(xa+xb)/2)/hw; o=(abs(u)<1.02)&(p[:,2]>1130); p,u,z,nn,hw=p[o],u[o],z[o]/200,nn[o],hw[o]
    hx,hz=nn[:,0]/nn[:,1],nn[:,2]/nn[:,1]
    A=np.stack([u**i*z**j for i,j in T],1); du=np.stack([(i*u**(i-1) if i else 0*u)*z**j for i,j in T],1); dz=np.stack([u**i*(j*z**(j-1) if j else 0*z) for i,j in T],1)
    m=((sa+sb)/2+u*(sb-sa)/2*1.); Ax=du/hw[:,None]; Az=dz/200-du*(m/hw)[:,None]     # h_x, h_z при постоянных x/z
    M=np.r_[A,Ax*25,Az*25]; y=np.r_[-p[:,1],hx*25,hz*25]; w=np.ones(len(y))
    for _ in range(30): s=np.linalg.lstsq(M*w[:,None],y*w,rcond=None)[0]; r=y-M@s; w=1/np.sqrt(1+(r/.10)**2)
    k=len(p); print(n,k,'высота: медиана',np.median(abs(r[:k])).round(3),'80%',np.quantile(abs(r[:k]),.8).round(3),'| наклон x',np.median(abs(r[k:2*k])/25).round(4),'z',np.median(abs(r[2*k:])/25).round(4)); print('   ',s.round(3).tolist(),'прогиб u²',s[7].round(2),s[8].round(2))
    j=np.argsort(u); print('    наклон по x у краёв:',[(round(float(u[l]),2),int(p[l,2]),round(float(hx[l]),3)) for l in j[:8]],[(round(float(u[l]),2),int(p[l,2]),round(float(hx[l]),3)) for l in j[-8:]])
