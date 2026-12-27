import numpy as np, car, post
c=car.Car(); G=5
def fitp(k,i):
    D=c.raw(i); P=np.asarray(D['P'],float).reshape(-1,3)*1e3; N=np.asarray(D['N'],float).reshape(-1,3); q=np.unique(np.round(np.c_[P,N],4),axis=0); q=q[q[:,4]<-.8]
    E={'B1':post.B1,'B2':post.B2,'M':post.M,'C':post.C}[k]; a=post.line(E[0],q[:,2]); b=post.line(E[1],q[:,2]); t=(q[:,0]-a)/(b-a); s=(t>-.02)&(t<1.02)&(q[:,2]<(1600 if k=="C" else 1625)); q=q[s]; t=t[s]; u=2*t-1; w=(q[:,2]-1400)/200; h=-q[:,1]
    A=np.concatenate([np.stack([w**j for j in range(G+1)],1),np.stack([u*w**j for j in range(3)],1)],1); W=np.ones(len(h)); d0=np.abs(h-post.H(k,q[:,0],q[:,2])); W[d0>4]=0
    # наклон по z из нормалей: dh/dz = Nz/(-Ny)*(-1) -> h_z = -(-Nz/Ny)
    Az=np.concatenate([np.stack([j*w**max(j-1,0)/200 if j else 0*w for j in range(G+1)],1),np.stack([u*j*w**max(j-1,0)/200 if j else 0*w for j in range(3)],1)],1); hz=q[:,5]/q[:,4]*1.
    for it in range(60):
        R=np.r_[A*W[:,None]]; r=np.r_[h*W]; x=np.linalg.lstsq(np.r_[R,1e-4*np.eye(A.shape[1])],np.r_[r,np.zeros(A.shape[1])],rcond=None)[0]; e=h-A@x; sg=max(np.median(np.abs(e[W>0]))*1.5,.04)
        # край со скруглением лежит НИЖЕ лица: отрицательные отклонения отбрасывать сильнее
        W=np.where(d0>4,0,np.where(e<0,np.exp(-(e/sg/1.0)**2),np.exp(-(e/sg/2.5)**2)))
    on=W>.3; print(k,'вершин на лице',int(on.sum()),'из',len(h),'остаток max %.2f med %.2f'%(np.abs(e[on]).max(),np.median(np.abs(e[on]))),'z от %.0f до %.0f'%(q[on,2].min(),q[on,2].max()))
    dz=(Az@x)[on]; print('   наклон: модель против нормалей, разница град med %.2f max %.2f'%(np.degrees(np.median(np.abs(np.arctan(dz)-np.arctan(hz[on])))),np.degrees(np.max(np.abs(np.arctan(dz)-np.arctan(hz[on])))))); print('   ',np.round(x,3).tolist())
    lo=[(int(z),round(float(e[j]),2)) for j,z in zip(np.nonzero(on)[0],q[on,2])]; print('   ',lo[:70:3]); return x
for k,i in (('B1',1020),('B2',1093),('M',1091),('C',1088)): fitp(k,i)
