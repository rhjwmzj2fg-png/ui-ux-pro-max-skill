# крупный план полированной грани диска M: среднее десяти видов на плоскости d=-1; и нижняя часть: сектор 2 крупно
from whm2 import *
w=Wh('p44k','f'); ph=55.78
def big(x0,x1,y0,y1,K,D,ks,ms,st):
    xs=np.arange(x0,x1,1/K); ys=np.arange(y1,y0,-1/K); XX,YY=np.meshgrid(xs,ys); L=[sector(w,ph,k,XX,YY,m,D) for k in ks for m in ms]; return grid(Image.fromarray(np.clip(np.median(L,0),0,255).astype(np.uint8)),x0,y1,K,st)
flat=PchipInterpolator([0,109,180,284,300],[-2.5,-2.2,-.5,1.,1.])
a=big(2,78,102,200,9,flat,range(5),(0,1),5); b=big(2,78,200,298,9,flat,range(5),(0,1),5); im=Image.new('RGB',(a.width*2+6,a.height)); im.paste(a,(0,0)); im.paste(b,(a.width+6,0)); im.save(X+'t1.jpg',quality=92); print(im.size)
