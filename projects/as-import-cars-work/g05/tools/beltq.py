# канал вокруг заднего бокового стекла: развёртка поперёк канала (мм от края краски внутрь) по фото, на точках пути
import numpy as np, json, slz, sys, importlib, car, top
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates as mc
B='../ref/big/'
c=car.Car(); O=car.Out(); 
top.two_=None
class Q:            # глушим вывод
    def add(s,*a,**k): pass
top.quarter(c,Q()); L_=top.quarter.log; ed=L_[:,:3]; W=L_[:,3]
cen=np.array([2980.,-720,1420]); T=np.gradient(ed,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
import lib as L, asm
# нормаль: от поверхности стекла примерно наружу
n=np.array([0,-.9,.42]); d=np.cross(T,n); d*=np.sign((d*(cen-ed)).sum(1))[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ed,axis=0),axis=1))]; print('длина',s[-1].round(),'W',[(int(a),round(float(b),1)) for a,b in zip(s[::12],W[::12])])
rows=[]; off=np.arange(-10,24,.15)
for a0,a1,nm in [(120,170,'верх'),(330,380,'зад верх'),(520,560,'зад низ'),(640,690,'пояс'),(760,810,'пояс перед')]:
    i=np.nonzero((s>=a0)&(s<=a1))[0]
    if len(i)<2: continue
    for cam,g in (('x32s',.8),('x28s',.8)):
        u=slz.U(cam); im=np.asarray(Image.open(B+u.J['photo'].split('/')[-1]).convert('RGB')).astype(float)/255; k=im.shape[1]/u.J['size'][0]; ss=np.linspace(a0,a1,40); E=np.stack([np.interp(ss,s,ed[:,j]) for j in range(3)],-1); D=np.stack([np.interp(ss,s,d[:,j]) for j in range(3)],-1)
        P=(E[:,None]+D[:,None]*off[None,:,None]).reshape(-1,3); q=np.asarray(u.px(P)).reshape(-1,2)*k; r=np.stack([mc(im[...,z],[q[:,1]-.5,q[:,0]-.5],order=3,mode='nearest') for z in range(3)],-1).reshape(40,len(off),3); a=Image.fromarray((np.clip(r,0,1)**g*255).astype('uint8')).resize((1360,100),3); dr=ImageDraw.Draw(a)
        for t in range(-10,24,2): dr.line([((t+10)*40,0),((t+10)*40,8 if t%10 else 22)],fill=(255,0,0)); dr.text(((t+10)*40+2,8),str(t),fill=(255,0,0))
        w=np.interp((a0+a1)/2,s,W); dr.line([((w+10)*40,0),((w+10)*40,100)],fill=(0,200,0)); dr.text((4,84),f'{nm} {cam} W={w:.1f} x={E[20,0]:.0f} z={E[20,2]:.0f}',fill=(255,0,0)); rows.append(a)
m=Image.new('RGB',(1360,len(rows)*106),'white')
for i,a in enumerate(rows): m.paste(a,(0,i*106))
m.save('r6.jpg',quality=93); print(m.size)
