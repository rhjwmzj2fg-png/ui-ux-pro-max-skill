# шаг решётки на фото: развёртка участка сетки в плоскость детали и поиск периодов (автокорреляция)
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, tri3, glob; from PIL import Image; from scipy.ndimage import map_coordinates, gaussian_filter
Image.MAX_IMAGE_PIXELS=None
C=tri3.cam('c10'); f=[p for p in glob.glob('../ref/big/*Coffee_(10)*')+glob.glob('../ref/hi/*Coffee_(10)*')][0]; im=np.asarray(Image.open(f).convert('L'),float); k=im.shape[1]/C['size'][0]; print(f.split('/')[-2:],im.shape,'масштаб',k)
# плоскость сетки по трём точкам контура (м)
A=np.array([2.0155,-.7171,1.0014]); B=np.array([1.9694,-.7281,.9378+.0]); D=np.array([2.1868,-.6909,.9404]); n=np.cross(B-A,D-A); n/=np.linalg.norm(n)
S=np.array([2.0,-.72,.97]); s=.25; u=np.arange(-95,0,s); v=np.arange(-24,14,s); U,V=np.meshgrid(u,v); X=2.0-U*1e-3; Z=.97+V*1e-3; Y=A[1]-((X-A[0])*n[0]+(Z-A[2])*n[2])/n[1]
P=np.stack([X,Y,Z],-1).reshape(-1,3); q=np.array([tri3.proj(C,p) for p in P])*k; I=map_coordinates(im,[q[:,1],q[:,0]],order=3).reshape(U.shape); I=I-gaussian_filter(I,12); I/=np.sqrt(gaussian_filter(I**2,16)+1); 
F=np.fft.fftshift(np.abs(np.fft.fft2(I*np.hanning(len(v))[:,None]*np.hanning(len(u))[None],s=(1024,1024)))); fx=np.fft.fftshift(np.fft.fftfreq(1024,s)); R=np.hypot(*np.meshgrid(fx,fx)); F[(R<.18)|(R>.9)]=0
pk=[]
G=F.copy()
for _ in range(14):
    j=np.unravel_index(G.argmax(),G.shape); pk.append((round(float(fx[j[1]]),4),round(float(fx[j[0]]),4),round(float(G[j]),0))); yy,xx=np.ogrid[:1024,:1024]; G[(yy-j[0])**2+(xx-j[1])**2<200]=0
print('частоты 1/мм (u вперёд, v вверх):',[p for p in pk if p[1]>0 or (p[1]==0 and p[0]>0)])
Image.fromarray(np.uint8(np.clip(128+60*I[::-1],0,255))).resize((I.shape[1]*4,I.shape[0]*4),3).save('h3.png')
import spk; M=np.linalg.inv(np.array([spk.A_,spk.B_],float)).T; print('передняя дверь: обратная решётка',M.round(4).tolist())
