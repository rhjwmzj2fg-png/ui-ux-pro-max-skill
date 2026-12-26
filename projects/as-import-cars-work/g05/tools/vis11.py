from vis import *; from tri3 import ray, cam
def onF(c,px):
    C=cam(c); o=[]
    for p in px: 
        e,r=ray(C,*p); e=np.array([-e[1],-e[0],-e[2]])*1e3; r=np.array([-r[1],-r[0],-r[2]]); t=np.linspace(150,2600,4000); Q=e+r*t[:,None]; f=Q[:,2]-roof.Fv(Q[:,0],Q[:,1]); k=np.where((f[:-1]>0)&(f[1:]<=0))[0]; o.append(Q[k[0]][:2] if len(k) else (np.nan,)*2)
    return np.array(o)
print('наклейка',onF('c4',[(1486,221),(1645,219),(1560,287),(1427,288)]).round(1).tolist())
