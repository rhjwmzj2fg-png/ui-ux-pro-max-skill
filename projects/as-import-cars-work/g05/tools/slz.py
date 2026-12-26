# линии вдоль порога: из четырёх развёрток -> z и глубина. python slz.py
import json, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates as mc, gaussian_filter1d as gf
Y=np.array([[500,924],[900,923],[1300,923],[1700,921],[2000,920],[2200,926],[2400,940],[2600,955]],float)
CAM=dict(x31s=0,x28s=1,x27s=1,x32s=0)   # 1 = чёрная машина
class U:
    def __init__(s,cam):
        J=json.load(open(f'cam-{cam}.json')); s.J=J; im=Image.open(J['photo']); s.G=np.asarray(im.convert('L'),float); s.s=s.G.shape[1]/J['size'][0]; M=np.array(J['matrix']); s.R=M[:3,:3]; s.e=M[:3,3]
    def px(s,P):
        J=s.J; q=(np.asarray(P,float)/1e3-s.e)@s.R; f=J['f']; x=q[...,0]/-q[...,2]; y=-q[...,1]/-q[...,2]; r2=x*x+y*y; d=1+J.get('k1',0)*r2+J.get('k2',0)*r2*r2; c0=J.get('c0',[0,0]); return np.stack([J['size'][0]/2+c0[0]+f*x*d,J['size'][1]/2+c0[1]+f*y*d],-1)
    def img(s,x,z,y=None):   # яркость на поверхности Y
        A,Z=np.meshgrid(x,z); H=np.interp(A,Y[:,0],Y[:,1]) if y is None else np.full(A.shape,y); u=s.px(np.stack([A,-H,Z],-1))*s.s-.5; return mc(s.G,[u[...,1],u[...,0]],order=1,mode='nearest')
    def k(s,x,z): h=np.interp(x,Y[:,0],Y[:,1]); return (x-s.e[0]*1e3)/(-h-s.e[1]*1e3),(z-s.e[2]*1e3)/(-h-s.e[1]*1e3)
# догадка: линия -> (знак градиента сверху вниз для белой, для чёрной; точки x:z)
L=dict(L1=(-1,-1,{600:327.7,1100:339.6,1580:352.5,1700:356,2060:363,2380:367}),
 L3=(1,1,{620:312,700:314,1100:324.2,1580:336,1700:339.5,2060:347.7,2300:350.4,2390:349.6}),
 L4=(-1,-1,{640:304,700:304.6,1100:313.8,1580:324.8,1700:328.2,2060:337.8,2200:341}),
 L5=(-1,-1,{800:286.8,1100:294.8,1580:307,1700:309.4,2060:319,2200:321.7}))
if __name__=='__main__':
    us={c:U(c) for c in CAM}; dz=.2; T={}
    for n,(sw,sb,g) in L.items():
        gx=np.array(sorted(g)); gz=np.array([g[k] for k in gx]); xs=np.arange(gx[0],gx[-1]+1,40.); print(n)
        for x0 in xs:
            z0=np.interp(x0,gx,gz); r=[]
            for c,u in us.items():
                w=np.arange(-6,6.01,1.); z=np.arange(6,-6.01,-dz); sl=.025; prof=0
                for q in w: prof=prof+u.img(np.array([x0+q]),z0+z+sl*q)[:,0]
                d=gf(prof/len(w),3,order=1)*(sb if CAM[c] else sw); d=d*np.exp(-(z/4.5)**2/2); i=d.argmax(); zz=z[i]
                if 0<i<len(d)-1: a,b,e=d[i-1:i+2]; zz=z[i]-(.5*(a-e)/(a-2*b+e))*dz
                r.append((c,z0+zz,d[i]))
            A=np.array([[1,u.k(x0,z0)[1]] for u in us.values()]); b=np.array([q[1] for q in r]); W=np.ones(4); 
            for _ in range(6): s=np.linalg.lstsq(A*W[:,None],b*W,rcond=None)[0]; e=A@s-b; W=1/np.sqrt(1+(e/.8)**2)
            T.setdefault(n,[]).append([x0,s[0],s[1]]+b.tolist()); print(f'  x {x0:6.0f}: z {s[0]:6.1f} |y|-Y {s[1]:6.1f}   снимки '+' '.join(f'{q[1]:6.1f}({q[2]:4.1f})' for q in r)+'   остаток '+' '.join(f'{v:4.1f}' for v in e))
    json.dump(T,open('slz.json','w'))
