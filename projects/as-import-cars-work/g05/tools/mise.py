# полярные сечения зеркала вокруг оси стекла
import numpy as np, car
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mis import loc
c=car.Car(); ids=[(1287,'b'),(1260,'m'),(1220,'r'),(1259,'g'),(1299,'c'),(1300,'orange'),(1301,'k'),(1261,'y'),(1262,'y'),(1019,'brown')]; S=[(n,loc(c.raw(n)['P']),col) for n,col in ids]
G=np.concatenate([p for n,p,_ in S if n==1299]); f=np.cross(G[:,1]-G[:,0],G[:,2]-G[:,0]); a=np.linalg.norm(f,axis=1); f=f*np.sign((f*np.array([0,0,-1.])).sum(1))[:,None]; n=f.sum(0); n/=np.linalg.norm(n); O=(G.mean(1)*a[:,None]).sum(0)/a.sum(); print('центр стекла',O.round(1),'нормаль назад',n.round(4)); ff=f/np.maximum(a,1e-9)[:,None]; an=np.degrees(np.arccos(np.clip(ff@n,-1,1))); print('разброс нормалей стекла',np.percentile(an,[50,90,100]).round(2))
e1=np.array([0,1.,0]); e1-=e1@n*n; e1/=np.linalg.norm(e1); e2=np.cross(n,e1); print('e2',e2.round(3)); np.savez('mise.npz',O=O,n=n,e1=e1,e2=e2)
fig,ax=plt.subplots(3,4,figsize=(26,19)); ax=ax.ravel()
for i,t in enumerate(np.arange(0,360,30)):
    q=np.radians(t); d=np.cos(q)*e2+np.sin(q)*e1; m=np.cross(n,d); A=ax[i]
    for k,P,col in S:
        s=(P-O)@m; x=(P-O)@d; y=-(P-O)@n; h=(s.min(1)<0)&(s.max(1)>=0)
        for a_,b_,c_ in zip(s[h],x[h],y[h]):
            Q=[]
            for j in range(3):
                l=(j+1)%3
                if (a_[j]<0)!=(a_[l]<0): v=a_[j]/(a_[j]-a_[l]); Q.append((b_[j]+(b_[l]-b_[j])*v,c_[j]+(c_[l]-c_[j])*v))
            if len(Q)==2 and max(Q[0][0],Q[1][0])>0: A.plot([Q[0][0],Q[1][0]],[Q[0][1],Q[1][1]],col,lw=1.6)
    A.set_aspect('equal'); A.set_title(f'{t}° (0 наружу, 90 вверх)'); A.grid(alpha=.4); A.set_xlim(20,150); A.set_ylim(-30,75)
plt.tight_layout(); plt.savefig('mise.png',dpi=62)
