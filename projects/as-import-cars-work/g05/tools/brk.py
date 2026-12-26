# тормоз сквозь спицы: вид спереди в плоскости глубины d, осветлённый; brk.py <камера> <f|r> <выход> u0,v0,u1,v1 px/мм d гамма
import sys; from whl import *; from PIL import ImageDraw
cam,wh,out,box,k,d,g=sys.argv[1],sys.argv[2],sys.argv[3],[float(v) for v in sys.argv[4].split(',')],float(sys.argv[5]),float(sys.argv[6]),float(sys.argv[7]); w=Wh(cam,wh)
u=np.arange(box[0],box[2],1/k); v=np.arange(box[3],box[1],-1/k); U,V=np.meshgrid(u,v); im=np.clip(w.rgb(U,V,np.full(U.shape,d)),0,255)/255; im=np.clip(im**(1/g)*1.05,0,1); im=Image.fromarray((im*255).astype(np.uint8)); q=ImageDraw.Draw(im)
for a in np.arange(np.ceil(box[0]/20)*20,box[2],20): x=(a-box[0])*k; q.line((x,0,x,8),fill=(255,60,60)); q.text((x+2,1),'%d'%a,fill=(255,255,0))
for a in np.arange(np.ceil(box[1]/20)*20,box[3],20): y=(box[3]-a)*k; q.line((0,y,8,y),fill=(255,60,60)); q.text((10,y-5),'%d'%a,fill=(255,255,0))
im.save(out,quality=92); print(im.size)
