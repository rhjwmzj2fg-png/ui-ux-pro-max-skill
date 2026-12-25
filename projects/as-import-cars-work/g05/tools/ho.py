# силуэты подголовников BMW поверх снимка второго ряда
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, lib as L, tri3
from PIL import Image, ImageDraw
C=tri3.cam('c10'); c=car.Car(); im=Image.open('../ref/big/BMW_G05_X5_xDrive40i_M_Sport_Merino_Leather_Coffee_(10).jpg').convert('RGB'); k=im.width/1920; print(im.size,k)
b=(0,0,1000,560); im=im.crop([int(v*k) for v in b]).resize((1600,896)); im=im.point(lambda v:min(255,int(255*(v/255)**.75))); d=ImageDraw.Draw(im); s=1.6
def sil(P,col):
    q=np.array([tri3.proj(C,p) for p in P])
    from scipy.spatial import ConvexHull
    h=ConvexHull(q).vertices; pts=[(float(x)*s,float(y)*s) for x,y in q[h]]; d.line(pts+pts[:1],fill=col,width=2)
A=c.smooth(538,k=3)['P'].reshape(-1,3)[::5]; M=c.smooth(539,k=3)['P'].reshape(-1,3)[::5]
sil(A,(0,255,255)); sil(A*[1,-1,1],(0,255,255)); sil(np.concatenate([M,M*[1,-1,1]]),(255,80,80))
for x in range(0,1000,50): d.line([(x*s,0),(x*s,896)],fill=(90,90,90),width=1); d.text((x*s+2,2),str(x),fill=(255,255,0))
for y in range(0,560,50): d.line([(0,y*s),(1600,y*s)],fill=(90,90,90),width=1); d.text((2,y*s+2),str(y),fill=(255,255,0))
im.save('ho.jpg',quality=90)
