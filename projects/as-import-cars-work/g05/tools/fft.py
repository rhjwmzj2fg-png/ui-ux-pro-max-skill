# решётка узора: fft.py <raw.png> <px/мм> u0 u1 v0 v1 [мин период мм] [макс период мм]
import sys, numpy as np
from PIL import Image
a=sys.argv; k=float(a[2]); u0,u1,v0,v1=[float(x) for x in a[3:7]]; pmin=float(a[7]) if len(a)>7 else .8; pmax=float(a[8]) if len(a)>8 else 9
A=np.asarray(Image.open(a[1]).convert('L'),float); H,W=A.shape; x0,x1=int((u0*k)+W/2),int((u1*k)+W/2); y0,y1=int(H/2-v1*k),int(H/2-v0*k); B=A[y0:y1,x0:x1]
from scipy.ndimage import gaussian_filter
B=B-gaussian_filter(B,k*3); B=B/(gaussian_filter(np.abs(B),k*4)+1e-6); w=np.hanning(B.shape[0])[:,None]*np.hanning(B.shape[1])[None]; n=2048; F=np.abs(np.fft.fft2(B*w,(n,n))); fy=np.fft.fftfreq(n)*k; fx=np.fft.fftfreq(n)*k; FX,FY=np.meshgrid(fx,-fy); R=np.hypot(FX,FY); F[(R<1/pmax)|(R>1/pmin)]=0; F[FY<0]=0; G=F.copy(); out=[]
for _ in range(8):
    i=np.unravel_index(G.argmax(),G.shape); fxx,fyy=FX[i],FY[i]; out.append((G[i]/F.max(),fxx,fyy)); G[np.hypot(FX-fxx,FY-fyy)<.05]=0
for s,x,y in out: print('сила %.2f  частота (%.4f, %.4f) 1/мм  период %.2f мм  угол волны %.1f°'%(s,x,y,1/np.hypot(x,y),np.degrees(np.arctan2(y,x))))
f1=np.array(out[0][1:]); 
for s,x,y in out[1:]:
    f2=np.array([x,y])
    if abs(f1[0]*f2[1]-f1[1]*f2[0])/(np.linalg.norm(f1)*np.linalg.norm(f2))>.25: M=np.linalg.inv(np.stack([f1,f2])).T; print('векторы решётки, мм:',M.round(2).tolist(),'длины',np.linalg.norm(M,axis=1).round(2)); break
