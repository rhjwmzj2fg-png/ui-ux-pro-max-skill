# наложение контуров рендера (красным) на фото: python ovc.py <сшитая картинка фото|рендер> <выход> [яркость фото]
import sys, numpy as np
from PIL import Image, ImageFilter
im=Image.open(sys.argv[1]).convert('RGB'); a=np.asarray(im).astype(float); h,w=a.shape[:2]; g=float(sys.argv[3]) if len(sys.argv)>3 else 1
v=(a.min(2)>245)
rows=np.where(v.mean(1)>.98)[0]; cols=np.where(v.mean(0)>.98)[0]
if len(rows): i,j=rows.min(),rows.max()+1; p,r=a[:i],a[j:]
else: i,j=cols.min(),cols.max()+1; p,r=a[:,:i],a[:,j:]
H=min(p.shape[0],r.shape[0]); W=min(p.shape[1],r.shape[1]); p,r=p[:H,:W],r[:H,:W]
from scipy.ndimage import gaussian_filter, sobel
L=np.log(gaussian_filter(r.mean(2),1.1)+6); e=np.hypot(sobel(L,0),sobel(L,1)); t=np.quantile(e,.93); m=np.clip(e/t,0,1)**2
q=np.clip(255*(p/255)**(1/g),0,255); o=q*(1-m[...,None]*.85)+np.array([255,40,40])*m[...,None]*.85
Image.fromarray(o.astype(np.uint8)).save(sys.argv[2]); print(W,H)
