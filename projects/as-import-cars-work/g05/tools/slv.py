# выверенные развёртки порога: slv.py x0 x1 z0 z1 мм/px выход "x:y,.." [шаг x] [шаг z] [гамма]
import sys, json, numpy as np, slz
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates as mc
x0,x1,z0,z1,mm=[float(v) for v in sys.argv[1:6]]; out=sys.argv[6]; pr=np.array([[float(v) for v in q.split(':')] for q in sys.argv[7].split(',')]); gx=float(sys.argv[8]) if len(sys.argv)>8 else 20; gz=float(sys.argv[9]) if len(sys.argv)>9 else 5; g=float(sys.argv[10]) if len(sys.argv)>10 else 1.35
F=json.load(open('slcal.json')); a=np.arange(x0,x1,mm); z=np.arange(z1,z0,-mm); A,Z=np.meshgrid(a,z); H=np.interp(A,pr[:,0],pr[:,1]); T=[]
for i,cam in enumerate(slz.CAM):
    u=slz.U(cam); im=Image.open(u.J['photo']).convert('RGB'); G=np.asarray(im,float); dz=np.polyval(F[i],np.clip(A,640,2380)-1500); q=u.px(np.stack([A,-H,Z+dz],-1))*u.s-.5
    I=np.stack([mc(G[...,k],[q[...,1],q[...,0]],order=3,mode='constant') for k in range(3)],-1); I=(np.clip(I/255,0,1)**(1/g)*255).astype(np.uint8); W=Image.fromarray(I); d=ImageDraw.Draw(W)
    for t in np.arange(np.ceil(x0/gx)*gx,x1,gx): d.line([((t-x0)/mm,0),((t-x0)/mm,W.size[1])],fill=(255,220,0)); d.text(((t-x0)/mm+2,1),f'{t:.0f}',fill=(255,60,60))
    for t in np.arange(np.ceil(z0/gz)*gz,z1,gz): d.line([(0,(z1-t)/mm),(W.size[0],(z1-t)/mm)],fill=(90,200,255)); d.text((1,(z1-t)/mm+1),f'{t:.0f}',fill=(255,60,60))
    T.append(W)
w,h=T[0].size; c=Image.new('RGB',(w,4*h+24)); [c.paste(i,(0,k*(h+8))) for k,i in enumerate(T)]; c.save(out,quality=93); print(c.size)
