# пять групп спиц одного колеса в одинаковом положении: ось группы вверх, плоскость глубины d. grp.py <камера> <f|r> <фаза> <d> <выход> x0,y0,x1,y1 px/мм гамма [номера]
import sys; from whl import *; from PIL import ImageDraw
def par(w,ph,k,d=-10.):
    """сдвиг точки в осях группы на 1 мм глубины наружу"""
    from scipy.optimize import least_squares as LS
    a=np.radians(ph-72*k-90); P=w.px(w.W(0.,80.,d+5.)); z=LS(lambda z:w.px(w.W(z[0],z[1],d))-P,[0.,80.]).x-[0.,80.]; z=z/5; return z[0]*np.cos(a)+z[1]*np.sin(a),-z[0]*np.sin(a)+z[1]*np.cos(a)
if __name__=='__main__':
    cam,wh,ph,d,out,box,s,g=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5],[float(v) for v in sys.argv[6].split(',')],float(sys.argv[7]),float(sys.argv[8]); w=Wh(cam,wh); I=[]
    for k in ([int(v) for v in sys.argv[9].split(',')] if len(sys.argv)>9 else range(5)):
        a=np.radians(ph-72*k-90); u=np.arange(box[0],box[2],1/s); v=np.arange(box[3],box[1],-1/s); U,V=np.meshgrid(u,v); im=np.clip(w.rgb(U*np.cos(a)-V*np.sin(a),U*np.sin(a)+V*np.cos(a),np.full(U.shape,d)),0,255)/255; im=Image.fromarray((np.clip(im**(1/g),0,1)*255).astype(np.uint8)); q=ImageDraw.Draw(im)
        for t in np.arange(np.ceil(box[0]/10)*10,box[2],10): x=(t-box[0])*s; q.line((x,0,x,im.height),fill=(255,70,70) if t%50==0 else (150,50,50)); q.text((x+2,1),'%d'%t,fill=(255,255,0))
        for t in np.arange(np.ceil(box[1]/10)*10,box[3],10): y=(box[3]-t)*s; q.line((0,y,im.width,y),fill=(255,70,70) if t%50==0 else (150,50,50)); q.text((2,y+1),'%d'%t,fill=(255,255,0))
        q.text((30,12),'k%d  сдвиг %.2f %.2f'%((k,)+par(w,ph,k,d)),fill=(0,255,255)); I.append(im)
    o=Image.new('RGB',(sum(i.width+4 for i in I),I[0].height)); x=0
    for i in I: o.paste(i,(x,0)); x+=i.width+4
    o.save(out,quality=92); print(o.size)
