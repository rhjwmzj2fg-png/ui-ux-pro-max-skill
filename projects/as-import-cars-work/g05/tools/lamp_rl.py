import sys,os; X=os.environ['X5DIR']; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path[:0]=[D0,X]; os.chdir(X)
import numpy as np, car as K, lib as L; from scipy.ndimage import gaussian_filter1d as gf
c=K.Car(); lens=c.smooth(1309,k=3); bs=L.borders(lens); print([ (len(b[0]),b[2]) for b in bs][:6]); unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
FRONT=unit(np.array([-.80,-.58,.12])); sk=L.Skin(c.raw(1309)); B=sorted(bs,key=lambda b:-len(b[0]))[0]; P=np.array(B[0]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([P,P[:1]]),axis=0),axis=1))]; t=np.linspace(0,s[-1],401)[:-1]; P=np.stack([np.interp(t,s,np.r_[P[:,i],P[:1,i]]) for i in range(3)],-1); C=P.mean(0)
T=unit(np.roll(P,-2,0)-np.roll(P,2,0)); N=sk.near(P+(C-P)*.03)[1]; N=N*np.sign(N@FRONT)[:,None]; N=unit(gf(N,3,axis=0,mode='wrap')); I=unit(np.cross(N,T)); I=I*np.sign(((C-P)*I).sum(1))[:,None]
for i in range(0,400,16): print(i,'P',(P[i]*[1e3,-1e3,1e3]).round(0),'N',N[i].round(2),'I',I[i].round(2),'T',T[i].round(2))
