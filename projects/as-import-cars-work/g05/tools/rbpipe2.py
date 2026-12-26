import numpy as np, rbf, slz, tri3
exec(open('rbpipe.py').read().split("def circ")[0].replace("print(q[","0 and print(q["))
c=rbf.c
def ray(k,x):
    # луч через пиксель снимка с поправкой сдвига: ищем направление по двум глубинам
    C=tri3.cam(k); e,d=tri3.ray(C,*(np.array(x)-OF[k])); return np.array(e)*1e3,np.array(d)
def plane(k,x,p0,n): e,d=ray(k,x); return e+d*((p0-e)@n)/(d@n)
n=np.array([76.,-48.,0]); n/=np.linalg.norm(n); p0=np.array([3775.,-705.,388.])
for nm,D in (('кромка трубы',R),('край кожуха',W),('граница коричневого',B)):
    for dep in (0,-20,-40):
        print(nm,'глубина',dep)
        for k in D: print('  ',k,[tuple(np.round([v[1],v[2]],1)) for v in (plane(k,x,p0+n*dep,n) for x in D[k])])
P=c.raw(949)['P'].reshape(-1,3)*1e3; b=np.unique(P[(P[:,0]>3695)].round(1),axis=0); d=(b-p0)@n; e=b[np.abs(d)<6]; print('торец BMW: точек',len(e)); a=np.degrees(np.arctan2(e[:,2]-388,e[:,1]+705)); print([ (round(x),*np.round(v[1:],1)) for x,v in sorted(zip(a,e),key=lambda t:t[0])])
