# задний бампер: фото, развёрнутые на поверхность CAD: python orr.py <выход> <мм/px> s0,s1,z0,z1 <смещение h> "камера[R][:гамма],…" [сетка мм] [столбцов]
import sys, numpy as np, rbf as tlf, slz, os
from PIL import Image, ImageDraw; from scipy import ndimage; from scipy.interpolate import RegularGridInterpolator
out,mm,box,off,cams=sys.argv[1],float(sys.argv[2]),[float(v) for v in sys.argv[3].split(',')],float(sys.argv[4]),sys.argv[5].split(','); gr=float(sys.argv[6]) if len(sys.argv)>6 else 20; cols=int(sys.argv[7]) if len(sys.argv)>7 else 1
f=tlf.S+'rbh.npz'; a,b=np.arange(-1040,1041,5.),np.arange(300,700,3.)
if not os.path.exists(f): A,B=np.meshgrid(a,b,indexing='ij'); np.savez(f,H=tlf.hit(A,B))
H=np.load(f)['H'].copy(); A,B=np.meshgrid(a,b,indexing='ij'); H[(B<560)&(H<-32)]=np.nan; H[np.abs(H)>130]=np.nan
w=np.isfinite(H).astype(float); q=np.where(w>0,H,0)
for sg in ((1.2,1.),(6,3),(14,6),(40,12)):   # пустоты затягиваются соседями, всё чуть сглажено
    n_=ndimage.gaussian_filter(q*w,sg); m_=ndimage.gaussian_filter(w,sg); H=np.where(np.isfinite(H)&(sg[0]>2),H,np.where(m_>.15,n_/np.maximum(m_,1e-6),np.nan)) if sg[0]<2 else np.where(np.isfinite(H),H,np.where(m_>.05,n_/np.maximum(m_,1e-6),np.nan))
i=ndimage.distance_transform_edt(~np.isfinite(H),return_distances=False,return_indices=True); H=H[tuple(i)]; g=RegularGridInterpolator((a,b),H,method='linear',bounds_error=False,fill_value=None)
s=np.arange(box[0],box[1],mm); z=np.arange(box[3],box[2],-mm); Sg,Zg=np.meshgrid(s,z); hh=g((Sg,Zg))+off if off>-900 else 0*Sg+(off+1000)
ED=[]
if os.environ.get('CAD'):   # кромки деталей BMW: белым
    import lib as L
    for n in map(int,os.environ['CAD'].split(',')):
        for l in L.borders(tlf.c.raw(n)): v=tlf.inv(np.asarray(l[0])*1e3); ED.append(np.r_[v,v[:1]][:,:2])
SH={k:tuple(map(float,v.split(','))) for k,v in (q.split('=') for q in os.environ.get('SH','').split(';') if q)}
T=[]
for q in cams:
    q=q.split(':'); n=q[0]; ga=float(q[1]) if len(q)>1 else 1.; R=n.endswith('R'); n=n[:-1] if R else n; u=slz.U(n); ds,dz=SH.get(q[0],(0,0)); X=tlf.P3(Sg+ds,Zg+dz,hh); X=X*np.array([1,-1,1]) if R else X; p=u.px(X.reshape(-1,3)); im=np.asarray(Image.open(u.J['photo']).convert('RGB'),float)/255; kk=im.shape[1]/1920
    c=np.stack([ndimage.map_coordinates(im[...,j],[p[:,1]*kk+(kk-1)/2,p[:,0]*kk+(kk-1)/2],order=1,mode='nearest') for j in range(3)],-1).reshape(*Sg.shape,3); c=np.clip(c,0,1)**(1/ga); t=Image.fromarray((c*255).astype(np.uint8)); d=ImageDraw.Draw(t)
    if gr:
        for v in np.arange(np.ceil(box[0]/gr)*gr,box[1],gr): x=(v-box[0])/mm; d.line((x,0,x,t.height),fill=(0,200,255) if round(v/gr)%5 else (255,255,0)); d.text((x+1,1),'%g'%v,fill=(255,255,0))
        for v in np.arange(np.ceil(box[2]/gr)*gr,box[3],gr): y=(box[3]-v)/mm; d.line((0,y,t.width,y),fill=(0,200,255) if round(v/gr)%5 else (255,255,0)); d.text((1,y+1),'%g'%v,fill=(255,255,0))
    for l in ED: d.line([((v[0]-box[0])/mm,(box[3]-v[1])/mm) for v in l],fill=(255,255,255),width=1)
    d.text((t.width-70,t.height-13),q[0],fill=(255,255,255)); T.append(t)
w,h=T[0].size; r=-(-len(T)//cols); c=Image.new('RGB',(cols*(w+3),r*(h+3)),(255,255,255)); [c.paste(t,(i%cols*(w+3),i//cols*(h+3))) for i,t in enumerate(T)]; c.save(out,quality=92); print(c.size)
