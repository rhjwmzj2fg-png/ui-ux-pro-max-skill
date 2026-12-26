# развёртка шины со снимка: угол по горизонтали, вниз по профилю покрышки от закраины через боковину и плечо к протектору
import sys; from whl import *; from PIL import ImageDraw
def prof(R=377.7,F=271.3,w=137.5,J=9.,tw=112.):
    dc=-(J*12.7+14); from scipy.interpolate import PchipInterpolator as Pc
    p=np.array([(F+3,-4),(F+12,3),(F+28,12),(F+50,dc+w),(F+72,dc+w-2),(R-22,dc+w-9),(R-10,dc+w-19),(R-4,dc+w-31),(R-1.5,dc+tw-20),(R,dc+20),(R,dc)],float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return s,Pc(s,p)
cam,wh,out,a0,a1,k=sys.argv[1],sys.argv[2],sys.argv[3],*[float(v) for v in sys.argv[4:7]]; w=Wh(cam,wh); s,P=prof(); S=np.arange(0,s[-1]*.8,1/k); A=np.radians(np.arange(a0,a1,np.degrees(1/k/340))); r,d=P(S).T; im=np.clip(w.rgb(r[:,None]*np.cos(A)[None],r[:,None]*np.sin(A)[None],np.repeat(d[:,None],len(A),1)),0,255); im=(255*(im/255)**(1/1.6)).astype(np.uint8); im=Image.fromarray(im); q=ImageDraw.Draw(im)
for g in range(0,int(S[-1]),20): q.line((0,g*k,14,g*k),fill=(255,60,60)); q.text((16,g*k-5),'%d r%.0f d%.0f'%(g,*P(g)),fill=(255,255,0))
for g in np.arange(np.ceil(a0/5)*5,a1,5): x=np.radians(g-a0)*340*k; q.line((x,0,x,10),fill=(255,60,60)); q.text((x+2,1),'%g'%g,fill=(255,255,0))
im.save(out,quality=90); print(im.size)
