import numpy as np, car, json, post, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rail1 import cut
from PIL import Image, ImageDraw
c=car.Car(); ids=(1,2,111,112,1020,1093,927,1094,668,737,736,408,498,500,1196,1194,1067,920)
G={n:np.asarray(c.raw(n)['P'],float)*1e3 for n in ids}
cm=plt.get_cmap('tab20'); col={n:cm(i%20) for i,n in enumerate(G)}
f,ax=plt.subplots(2,3,figsize=(39,24))
for A,z in zip(ax.ravel(),(1610,1580,1500,1400,1280,1180)):
    o=np.array([0,0,float(z)]); t=np.array([0,0,1.]); xr=float(post.line(post.B1[1],min(z,1612))); hr=float(post.H('B1',xr,z))
    for n,P in G.items():
        lab=str(n)
        for e in cut(P,o,t):
            if e[:,1].max()>0 or e[:,0].max()<xr-22 or e[:,0].min()>xr+30 or (-e[:,1]).max()<hr-24: continue
            A.plot(e[:,0]-xr,-e[:,1]-hr,marker='.',color=col[n],ms=7,lw=2,label=lab); lab=None
    A.set_xlim(-22,30); A.set_ylim(-24,8); A.set_aspect('equal'); A.grid(alpha=.4); A.set_title(f'z={z} xr={xr:.0f}',fontsize=18); A.xaxis.set_major_locator(plt.MultipleLocator(2)); A.yaxis.set_major_locator(plt.MultipleLocator(2)); A.legend(fontsize=14); A.tick_params(axis='x',rotation=90)
plt.tight_layout(); plt.savefig('s8.png',dpi=46)
B='../ref/big/'
def cr(n,x0,y0,x1,y1,k2,g=1.):
    J=json.load(open(f'cam-{n}.json')); im=Image.open(B+J['photo'].split('/')[-1]).convert('RGB'); k=im.width/J['size'][0]; q=im.crop((int(k*x0),int(k*y0),int(k*x1),int(k*y1))); a=(np.asarray(q)/255.)**g; q=Image.fromarray((a*255).astype('uint8')); q=q.resize((int((x1-x0)*k2),int((y1-y0)*k2)),3); d=ImageDraw.Draw(q)
    for x in range(int(x0)+1,int(x1)):
        d.line([((x-x0)*k2,0),((x-x0)*k2,8 if x%5 else 20)],fill=(255,0,0))
        if x%5==0: d.text(((x-x0)*k2+2,20),str(x),fill=(255,0,0))
    for y in range(int(y0)+1,int(y1)):
        d.line([(0,(y-y0)*k2),(8 if y%5 else 20,(y-y0)*k2)],fill=(255,0,0))
        if y%5==0: d.text((22,(y-y0)*k2-5),str(y),fill=(255,0,0))
    return q
import whl
R=[]
for n,g in (('x32s',.7),('x28s',.7),('x31s',.8),('x27s',.8)):
    W=whl.Wh(n,'f') if hasattr(whl,'Wh') else None
    import slz
    u=slz.U(n); p=u.px(np.array([1862.,-672.,1612.])); p=np.asarray(p).ravel(); q=np.asarray(u.px(np.array([1790.,-789.,1360.]))).ravel(); print(n,p.round(1),q.round(1)); R+= [cr(n,p[0]-16,p[1]-10,p[0]+16,p[1]+14,30,g),cr(n,q[0]-16,q[1]-12,q[0]+16,q[1]+12,30,g)]
m=Image.new('RGB',(4*966,2*726),'white')
for i,r in enumerate(R): m.paste(r,((i//2)*966,(i%2)*726))
m=m.resize((m.width//2,m.height//2),1); m.save('r6.jpg',quality=93); print(m.size)
