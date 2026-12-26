"""профиль яркости поперёк стыка верх/низ двери: положение минимума и ширина на полувысоте, мм"""
import sys, os, numpy as np, slz, json
from PIL import Image
from scipy.ndimage import map_coordinates
np.set_printoptions(linewidth=200,suppress=True,precision=1)
xs=lambda y: np.interp(abs(y),[0,150,300,400,500,560,620,670,690],[3877.4,3874.6,3865.6,3854.,3838.,3825.5,3810.4,3796.6,3790.5])
for cam in sys.argv[1].split(','):
    U=slz.U(cam); f=os.path.basename(U.J['photo']); b='../ref/big/'+f; im=np.asarray(Image.open(b if os.path.exists(b) else '../ref/hi/'+f).convert('L'),float); k=im.shape[1]/1920
    for y0 in [float(v) for v in sys.argv[2].split(',')]:
        z=np.arange(818,856,.2); A=[]
        for y in np.linspace(y0-12,y0+12,25):
            q=U.px(np.c_[np.full(len(z),xs(y)),np.full(len(z),y),z]); A.append(map_coordinates(im,[q[:,1]*k,q[:,0]*k],order=1))
        a=np.array(A); s=[i for i in range(-30,31)]; ref=a[12]; al=[]
        for r in a: j=max(s,key=lambda v: -np.abs(np.roll(r,v)[35:-35]-ref[35:-35]).mean()); al.append(np.roll(r,j))
        p=np.mean(al,0); i=60+np.argmin(p[60:140]); hi=min(np.median(p[max(i-40,0):max(i-20,1)]),np.median(p[i+20:i+40])); h=(p[i]+hi)/2; l=i
        while l>0 and p[l]<h: l-=1
        r=i
        while r<len(p)-1 and p[r]<h: r+=1
        print(cam,'y',y0,'мин z %.1f'%z[i],'ширина %.1f мм'%((r-l)*.2),'px/мм %.2f'%(np.linalg.norm(U.px(np.array([[xs(y0),y0,830.],[xs(y0),y0,831.]]))@np.array([[1,0],[0,1]])@np.array([1,1])*0+np.linalg.norm(np.diff(U.px(np.array([[xs(y0),y0,830.],[xs(y0),y0,831.]])),axis=0)))*k/np.sqrt(2)),'дно',round(p[i]),'фон',round(hi))
