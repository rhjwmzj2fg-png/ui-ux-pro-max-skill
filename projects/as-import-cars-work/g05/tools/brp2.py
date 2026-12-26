# развёртка тормозного диска: угол по горизонтали, радиус по вертикали (сверху 60 мм); три глубины одна под другой. brp.py <камера> <f|r> <выход> a0 a1 гамма d1 d2 d3
import sys; from whl import *; from PIL import ImageDraw
cam,wh,out,a0,a1,g=sys.argv[1],sys.argv[2],sys.argv[3],*[float(v) for v in sys.argv[4:7]]; w=Wh(cam,wh); I=[]
for d in [float(v) for v in sys.argv[7:]]:
    r=np.arange(60,215,1/2.2); a=np.radians(np.arange(a0,a1,.25)); R,A=np.meshgrid(r,a,indexing='ij'); im=np.clip(w.rgb(R*np.cos(A),R*np.sin(A),np.full(R.shape,d)),0,255)/255; im=np.clip(im**(1/g)*1.05,0,1); im=Image.fromarray((im*255).astype(np.uint8)).resize((int((a1-a0)*8.6),341)); q=ImageDraw.Draw(im)
    for v in range(60,215,10): y=(v-60)*2.2; q.line((0,y,10,y),fill=(255,60,60)); q.text((12,y-5),'%d'%v,fill=(255,255,0))
    for v in range(int(np.ceil(a0/10)*10),int(a1),10): x=(v-a0)*8.6; q.line((x,0,x,8),fill=(255,60,60)); q.text((x+2,1),'%d'%v,fill=(255,255,0))
    q.text((60,4),'d %g'%d,fill=(0,255,255)); I.append(im)
W=max(i.width for i in I); o=Image.new('RGB',(W,sum(i.height+3 for i in I))); y=0
for i in I: o.paste(i,(0,y)); y+=i.height+3
o.save(out,quality=92); print(o.size)
