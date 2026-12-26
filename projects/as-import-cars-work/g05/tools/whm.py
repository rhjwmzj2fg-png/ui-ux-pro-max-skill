# x27k: углы + средняя картина сектора по десяти видам при заданной глубине d(r)
from whs import *; from scipy.interpolate import PchipInterpolator
DR=PchipInterpolator([0,28,59,109,180,261,275],[-37,-35,-22.5,-6.3,-1.2,1.,1.])
def sector(w,ph,k,X_,Y_,mir=False,D=DR):
    a=np.radians(ph-72*k-90); x=-X_ if mir else X_; r=np.hypot(X_,Y_); return w.rgb(x*np.cos(a)-Y_*np.sin(a),x*np.sin(a)+Y_*np.cos(a),D(r))
def grid(im,x0,y1,k,st=10):
    d=ImageDraw.Draw(im)
    for g in range(-200,400,st):
        if x0<=g<=x0+im.width/k: X_=(g-x0)*k; d.line((X_,0,X_,im.height),fill=(255,70,70) if g%50 else (255,255,0)); d.text((X_+2,2),str(g),fill=(255,255,0))
        if y1-im.height/k<=g<=y1: Y_=(y1-g)*k; d.line((0,Y_,im.width,Y_),fill=(255,70,70) if g%50 else (255,255,0)); d.text((2,Y_+2),str(g),fill=(255,255,0))
    return im
from PIL import ImageDraw
if __name__=='__main__':
    G={'A верх L':[p(0,912,98),p(1,1785,652),p(2,1527,1632),p(3,530,1712),p(4,132,772)],'A верх R':[p(0,1355,188),p(1,1830,1095),p(2,1150,1825),p(3,222,1398),p(4,342,378)],
     'A низ L':[p(0,960,605),p(1,1300,890),p(2,1130,1280),p(3,710,1240),p(4,610,828)],'A низ R':[p(0,1040,620),p(1,1300,957),p(2,1068,1310),p(3,660,1192),p(4,637,768)],
     'B верх R':[p(0,1500,278),p(1,1790,1252),p(2,955,1830),p(3,160,1242),p(4,472,262)],'B верх L':[p(0,740,130),p(1,1695,497),p(2,1642,1512),p(3,677,1790),p(4,108,942)],'дырка':[p(0,917,755),p(1,1072,920),p(2,963,1123),p(3,742,1080),p(4,711,854)]}
    w=Wh('x27k','f'); z=solve5(w,79.6,G,(('A верх L','A верх R'),('A низ L','A низ R'),('B верх L','B верх R')))
    K=3.3; xs=np.arange(-150,150,1/K); ys=np.arange(275,15,-1/K); XX,YY=np.meshgrid(xs,ys); w1=Wh('x31k','f'); S=[]
    for ww,ph in ((w1,103.32),(w,z[0])):
        q=np.stack([sector(ww,ph,k,XX,YY,m) for k in range(5) for m in (0,1)]); S.append(Image.fromarray(np.clip(np.median(q,0),0,255).astype(np.uint8)))
    im=Image.new('RGB',(S[0].width*2+6,S[0].height)); [im.paste(grid(s,-150,275,K),(i*(s.width+6),0)) for i,s in enumerate(S)]; im.save(X+'t1.jpg',quality=90); print(im.size)
