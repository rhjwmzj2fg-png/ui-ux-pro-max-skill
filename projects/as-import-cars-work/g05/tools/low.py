# нижняя кромка серебристых рамок и накладки торпедо по сечениям y
import sys,os; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0); os.chdir(D0)
import bpy, numpy as np, car as K
c=K.Car(); I=(581,583,584,588,590,595); T={i:c.raw(i)['P'] for i in I}; low=c.raw(580)['P'],c.raw(579)['P']
def sec(P,y):
    a=P[...,1]-y; k=(a.min(1)<0)&(a.max(1)>0); out=[]
    for t,b in zip(P[k],a[k]):
        q=[]
        for i,j in ((0,1),(1,2),(2,0)):
            if b[i]*b[j]<0: s=b[i]/(b[i]-b[j]); q.append(t[i]+(t[j]-t[i])*s)
        if len(q)==2: out.append(q)
    return np.array(out).reshape(-1,3) if out else np.zeros((0,3))
for y in np.arange(-.80,.80,.04):
    r=[]
    for i in I:
        s=sec(T[i],y)
        if len(s): j=np.argmin(s[:,2]); r.append((i,'низ z%.4f x%.4f'%(s[j,2],s[j,0]),'x %.3f..%.3f'%(s[:,0].min(),s[:,0].max())))
    s=sec(low[0],y); s=s[(s[:,0]>.75)]
    print('y%.2f'%y,r)
