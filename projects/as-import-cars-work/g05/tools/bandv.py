# полоска у заднего стекла: развёртка поперёк (dx от задней кромки накладки) на высоте H-d, усреднение вдоль z, по фото
import numpy as np, json, slz, post, sys
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates as mc
B='../ref/big/'
def strip(n,z0,z1,d,dx,g=.8,nz=60):
    u=slz.U(n); im=np.asarray(Image.open(B+u.J['photo'].split('/')[-1]).convert('RGB')).astype(float)/255; k=im.shape[1]/u.J['size'][0]; Z=np.linspace(z1,z0,nz); e=post.line(post.C[1],Z); h=post.H('C',e,Z)-d
    P=np.stack([np.repeat((e[:,None]+dx[None]).ravel()[:,None],1,1)[:,0],-np.repeat(h[:,None],len(dx),1).ravel(),np.repeat(Z[:,None],len(dx),1).ravel()],-1); q=np.asarray(u.px(P)).reshape(-1,2)*k; r=np.stack([mc(im[...,c],[q[:,1]-.5,q[:,0]-.5],order=3,mode='nearest') for c in range(3)],-1).reshape(nz,len(dx),3); return np.clip(r,0,1)**g
if __name__=='__main__':
    dx=np.arange(-12,42,.1); rows=[]
    for z0,z1 in ((1400,1440),(1290,1330)):
        for n in ('x32s','x28s','x31s'):
            r=strip(n,z0,z1,5.,dx); a=Image.fromarray((r*255).astype('uint8')).resize((1620,150),3); d=ImageDraw.Draw(a)
            for t in range(-12,42,2): d.line([((t+12)*30,0),((t+12)*30,10 if t%10 else 26)],fill=(255,0,0)); d.text(((t+12)*30+2,10),str(t),fill=(255,0,0))
            d.text((4,130),f'{n} z{z0}-{z1}',fill=(255,0,0)); rows.append(a); L=r.mean((0,2)); G=np.gradient(np.convolve(L,np.ones(5)/5,'same'),dx); i=[j for j in range(3,len(G)-3) if abs(G[j])==np.abs(G[max(j-8,0):j+9]).max() and abs(G[j])>.012]; print(n,z0,' '.join(f'{dx[j]:.1f}{"+" if G[j]>0 else "-"}{abs(G[j])*100:.0f}' for j in i))
    m=Image.new('RGB',(1620,6*156),'white')
    for i,a in enumerate(rows): m.paste(a,(0,i*156))
    m.save('r6.jpg',quality=93); print(m.size)
