import sys; exec(open('rf27.py').read().split("def pr(v,P)")[0])
def pr(v,P):
    R=Ro.from_rotvec(v[:3]).as_matrix(); a=(np.atleast_2d(P)-v[3:6])@R.T; a=a[:,:2]/a[:,2:]; r2=(a**2).sum(1)[:,None]; return a*(1+v[9]*r2+v[10]*r2*r2)*v[6]+np.array(C1['size'])/2+v[7:9]
x0=np.r_[C1['rvec'],C1['eye'],C1['f'],C1['c0'],0,0]
up=[(1.2128,-.6413,1.5743),(1.2128,.6413,1.5743),(-.4538,-.8593,.9405),(-.6774,-.7705,.754),(-.3412,-.9288,.8929),(-.6182,-.779,.9313),(-.8415,-.4915,.8337)]
P27=np.array(C1['eye']); 
import geo
def feats(ids,sel,k):
    V=np.concatenate([c.raw(n)['P'].reshape(-1,3) for n in ids]); V=V[sel(V)]; return V[np.linspace(0,len(V)-1,k).astype(int)] if len(V) else V
S=[np.array(up)]
S.append(feats([432],lambda V:(V[:,1]<-.70)&(V[:,0]>-.6)&(V[:,0]<.45),14))      # кромка капота
S.append(feats([1268],lambda V:(V[:,2]>1.55),10)); S.append(feats([1268],lambda V:(np.abs(V[:,1])>.70)&(V[:,2]>1.12),12))
D411=c.raw(411)['P'].reshape(-1,3); S.append(D411[(D411[:,0]>.53)&(D411[:,2]>.55)][::9][:14])                                       # задняя кромка крыла
A=np.vstack(S); B=pr(x0,A); w=np.full(len(A),.35)
man=[((-.060,-.9235,.3405),(994/.98958,884/.98958),1.),((2.915,-.935,.3405),(1784/.98958,594/.98958),1.)]
A=np.vstack([A,[p for _,p,_,_ in q],[m[0] for m in man]]); B=np.vstack([B,[p for *_,p,_ in q],[m[1] for m in man]]); w=np.r_[w,[v for *_,v in q],[m[2] for m in man]]; nm=['верх']*(len(w)-len(q)-2)+[n for n,*_ in q]+['ступица п','ступица з']
s=np.array([1,1,1,.5,.5,.5,3000,1000,1000.,.5,.5])
for nk in (0,1):
    def fun(y):
        z=y.copy(); 
        if not nk: z[9:]=0
        else: z[10]=0
        return np.r_[((pr(x0+z*s,A)-B)*w[:,None]).ravel(),y[9]*.3]
    r=least_squares(fun,np.zeros(11),loss='soft_l1',f_scale=2.,max_nfev=600); y=r.x.copy(); y[10]=0
    if not nk: y[9]=0
    v=x0+y*s; e=np.linalg.norm(pr(v,A)-B,axis=1); print('k1' if nk else 'без искажений','глаз',v[3:6].round(3),'f',round(v[6]),'c0',v[7:9].round(0),'k1',round(v[9],3),'медиана',np.median(e).round(2)); print('  ',[(n,(pr(v,a)[0]-b).round(1).tolist()) for n,a,b in zip(nm,A,B) if n!='верх'],'верх max',e[:len(e)-len(q)-2].max().round(1),np.median(e[:len(e)-len(q)-2]).round(1))
C=dict(C1); C.update(name='x27m',rvec=v[:3].tolist(),eye=v[3:6].tolist(),f=float(v[6]),c0=v[7:9].tolist(),k1=float(v[9]),k2=0.); R=Ro.from_rotvec(v[:3]).as_matrix().T; M=np.eye(4); M[:3,0]=R[:,0]; M[:3,1]=-R[:,1]; M[:3,2]=-R[:,2]; M[:3,3]=v[3:6]; C['matrix']=M.tolist(); C['lens']=v[6]*36/1920; json.dump(C,open('cam-x27m.json','w'))
