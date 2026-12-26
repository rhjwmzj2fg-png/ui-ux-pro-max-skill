# поза колеса на фото по кромке обода и «вид в лоб»: whl.py <камера> <f|r> <радиус кромки мм> [рад. диапазон]
import sys,os,json,glob,numpy as np; from PIL import Image; from scipy.optimize import least_squares; from scipy.ndimage import map_coordinates, gaussian_filter; from scipy.spatial.transform import Rotation as Ro
X=os.environ['X5DIR']+'/'
HUB=dict(f=np.array([-.0635,-.925,.3405]),r=np.array([2.9335,-.925,.3405]))
class Wh:
    def __init__(s,n,wh,photo=None):
        s.C=json.load(open(X+'cam-%s.json'%n)); s.n=n; s.wh=wh; p=photo or s.C['photo']; f=os.path.join(X,'../ref/full',os.path.basename(p)); s.src=f if os.path.exists(f) else p; im=Image.open(s.src).convert('RGB'); s.k=im.width/s.C['size'][0]; s.im=np.asarray(im,np.float32); s.g=s.im.mean(2); s.R=Ro.from_rotvec(s.C['rvec']).as_matrix(); s.e=np.array(s.C['eye']); s.p=np.r_[HUB[wh],0.,0.]
        q=X+'pose-%s-%s.json'%(n,wh)
        if os.path.exists(q): s.p=np.array(json.load(open(q)))
    def px(s,P):
        q=(P-s.e)@s.R.T; a=q[...,:2]/q[...,2:]; r2=(a*a).sum(-1,keepdims=True); d=1+s.C.get('k1',0)*r2+s.C.get('k2',0)*r2*r2; return (a*d*s.C['f']+np.array(s.C['size'])/2+np.array(s.C.get('c0',[0,0])))*s.k
    def W(s,u,v,d,p=None):   # u вправо (к корме x+), v вверх, d наружу от плоскости кромки, мм
        p=s.p if p is None else p; a,b=np.radians(p[3]),np.radians(p[4]); Q=np.stack(np.broadcast_arrays(np.asarray(u,float),-np.asarray(d,float),np.asarray(v,float)),-1)*1e-3; Rz=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); Rx=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]); return Q@(Rz@Rx).T+p[:3]
    def sample(s,u,v,d,p=None,img=None):
        q=s.px(s.W(u,v,d,p)); I=s.g if img is None else img; return map_coordinates(I,[q[...,1]-.5,q[...,0]-.5],order=1,mode='nearest')
    def rgb(s,u,v,d): q=s.px(s.W(u,v,d)); return np.stack([map_coordinates(s.im[...,i],[q[...,1]-.5,q[...,0]-.5],order=1,mode='nearest') for i in range(3)],-1)
    def fit(s,R,lo=-30,hi=22,it=6,sg=1.):
        t=np.linspace(0,2*np.pi,241)[:-1]; rr=np.arange(R+lo,R+hi,.5); g=gaussian_filter(s.g,sg)
        for j in range(it):
            I=s.sample(rr[None]*np.cos(t)[:,None],rr[None]*np.sin(t)[:,None],0,img=g); G=-np.gradient(I,axis=1); w=np.exp(-((rr-R)/((hi-lo)/(2+j*1.6)))**2); i=(G*w).argmax(1); e=rr[i]; v=G[np.arange(240),i]; ok=(v>np.percentile(v,25))&(i>2)&(i<len(rr)-3); q=s.px(s.W(e*np.cos(t),e*np.sin(t),0))[ok]; tt=t[ok]
            f=lambda p:((s.px(s.W(R*np.cos(tt),R*np.sin(tt),0,p))-q)*np.stack([np.cos(tt),-np.sin(tt)],-1)).sum(-1)
            r=least_squares(f,s.p,loss='soft_l1',f_scale=1.,x_scale=[.01,.01,.01,1,1]); s.p=r.x
        res=np.abs(f(s.p)); print(s.n,s.wh,'центр мм',(s.p[:3]*1e3).round(1),'поворот %.2f развал %.2f'%tuple(s.p[3:]),'точек',ok.sum(),'медиана %.2f px'%np.median(res)); json.dump(s.p.tolist(),open(X+'pose-%s-%s.json'%(s.n,s.wh),'w'))
    def front(s,H=330,mm=.5,d=0.): a=np.arange(-H,H,mm); u,v=np.meshgrid(a,-a); return np.clip(s.rgb(u,v,d),0,255).astype(np.uint8)
if __name__=='__main__':
    w=Wh(sys.argv[1],sys.argv[2]); R=float(sys.argv[3]); print(os.path.basename(w.src),'мм на пиксель %.2f'%(100/np.linalg.norm(np.diff(w.px(w.W(np.array([0,0]),np.array([0,100]),0)),axis=0)))); w.fit(R); Image.fromarray(w.front()).save(X+'whl-%s.jpg'%sys.argv[1],quality=92)
