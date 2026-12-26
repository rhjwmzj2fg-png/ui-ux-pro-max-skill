# развёртка бокового снимка в мм: python orsd.py <выход> <камера> <мм/px> x0,x1,z0,z1 (мм) "x:y,x:y,..." (|y| поверхности, мм) [гамма] [шаг сетки x] [шаг сетки z] [R] ; R = правая сторона, картинка зеркалится не будет
import sys,os; sys.path.insert(0,os.environ['X5DIR'])
import numpy as np, json
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates as mc
out,cam,mm,box,prof=sys.argv[1],sys.argv[2],float(sys.argv[3]),[float(v) for v in sys.argv[4].split(',')],sys.argv[5]; g=float(sys.argv[6]) if len(sys.argv)>6 else 1; gx=float(sys.argv[7]) if len(sys.argv)>7 else 50; gz=float(sys.argv[8]) if len(sys.argv)>8 else 10; sg=1 if len(sys.argv)>9 and sys.argv[9]=='R' else -1
J=json.load(open(f'cam-{cam}.json')); im=Image.open(J['photo']); G=np.asarray(im.convert('RGB'),float); s=G.shape[1]/J['size'][0]
pr=np.array([[float(v) for v in q.split(':')] for q in prof.split(',')]); a=np.arange(box[0],box[1],mm); z=np.arange(box[3],box[2],-mm); A,Z=np.meshgrid(a,z); H=np.interp(A,pr[:,0],pr[:,1]); P=np.stack([A,sg*H,Z],-1)/1e3
M=np.array(J['matrix']); R=M[:3,:3]; e=M[:3,3]; q=(P.reshape(-1,3)-e)@R; f=J['f']; x=q[:,0]/-q[:,2]; y=-q[:,1]/-q[:,2]; r2=x*x+y*y; d=1+J.get('k1',0)*r2+J.get('k2',0)*r2*r2; c0=J.get('c0',[0,0]); u=(J['size'][0]/2+c0[0]+f*x*d)*s; v=(J['size'][1]/2+c0[1]+f*y*d)*s
I=np.stack([mc(G[...,k],[v-.5,u-.5],order=3,mode='constant') for k in range(3)],-1).reshape(A.shape+(3,)); I=np.clip(I/255,0,1)**(1/g)*255; W=Image.fromarray(I.astype(np.uint8)); dr=ImageDraw.Draw(W)
if gx:
    for t in np.arange(np.ceil(box[0]/gx)*gx,box[1],gx): dr.line([((t-box[0])/mm,0),((t-box[0])/mm,W.size[1])],fill=(255,220,0)); dr.text(((t-box[0])/mm+2,1),f'{t:.0f}',fill=(255,60,60))
    for t in np.arange(np.ceil(box[2]/gz)*gz,box[3],gz): dr.line([(0,(box[3]-t)/mm),(W.size[0],(box[3]-t)/mm)],fill=(90,200,255)); dr.text((1,(box[3]-t)/mm+1),f'{t:.0f}',fill=(255,60,60))
W.save(out,quality=92); print(W.size)
