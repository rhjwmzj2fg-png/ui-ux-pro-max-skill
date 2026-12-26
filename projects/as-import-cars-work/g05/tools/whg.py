# «вид в лоб» с сеткой: whg.py <камера> <f|r> <выход> <u0,v0,u1,v1 мм> <px на мм> [шаг сетки] [d]
import sys; from whl import *; from PIL import ImageDraw
def pic(n,wh,b,k,st=50,d=0.,rot=0.,mir=False,gam=1.):
    w=Wh(n,wh); u=np.arange(b[0],b[2],1/k); v=np.arange(b[3],b[1],-1/k); U,V=np.meshgrid(u,v); a=np.radians(rot); uu,vv=(-U if mir else U),V; q=w.rgb(uu*np.cos(a)-vv*np.sin(a),uu*np.sin(a)+vv*np.cos(a),d); im=Image.fromarray(np.clip(255*(np.clip(q,0,255)/255)**(1/gam),0,255).astype(np.uint8)); D=ImageDraw.Draw(im)
    if st:
        for g in np.arange(np.ceil(b[0]/st)*st,b[2],st): D.line(((g-b[0])*k,0,(g-b[0])*k,im.height),fill=(255,60,60)); D.text(((g-b[0])*k+3,3),'%g'%g,fill=(255,255,0))
        for g in np.arange(np.ceil(b[1]/st)*st,b[3],st): D.line((0,(b[3]-g)*k,im.width,(b[3]-g)*k),fill=(255,60,60)); D.text((3,(b[3]-g)*k+3),'%g'%g,fill=(255,255,0))
    return im
if __name__=='__main__':
    im=pic(sys.argv[1],sys.argv[2],[float(q) for q in sys.argv[4].split(',')],float(sys.argv[5]),float(sys.argv[6]) if len(sys.argv)>6 else 50,float(sys.argv[7]) if len(sys.argv)>7 else 0.); im.save(sys.argv[3],quality=90); print(im.size)
