# нижняя кромка накладки (сегменты между выемками), кромка пластика над ней: слежение с поправкой снимков -> z, |y|
import json, sys, numpy as np, slz
from scipy.ndimage import gaussian_filter1d as gf
F=json.load(open('slcal.json')); us={c:slz.U(c) for c in slz.CAM}
def track(name,g,sw,sb,step=20.,win=4.5,sl=.02,Y=None,quiet=False,half=5.,only=None):
    gx=np.array(sorted(g)); gz=np.array([g[k][0] for k in gx],float); gy=np.array([g[k][1] for k in gx],float); out=[]; dz=.15
    for x0 in np.arange(gx[0],gx[-1]+1,step):
        z0=np.interp(x0,gx,gz); y0=np.interp(x0,gx,gy); b=[]; A=[]; q4=[]
        for i,(c,u) in enumerate(us.items()):
            if only and c not in only: continue
            off=np.polyval(F[i],np.clip(x0,640,2380)-1500); w=np.arange(-half,half+.01,1.); z=np.arange(7,-7.01,-dz); p=0
            for v in w: p=p+u.img(np.array([x0+v]),z0+z+sl*v+off,y0)[:,0]
            d=gf(p/len(w),3,order=1)*(sb if slz.CAM[c] else sw)*np.exp(-(z/win)**2/2); j=d.argmax(); zz=z[j]
            if 0<j<len(d)-1: a,bb,e=d[j-1:j+2]; zz=z[j]-(.5*(a-e)/(a-2*bb+e))*dz
            kz=(z0-u.e[2]*1e3)/(-y0-u.e[1]*1e3); A.append([1,kz]); b.append(z0+zz); q4.append(d[j])
        A=np.array(A); b=np.array(b); W=np.ones(len(b))
        for _ in range(8): s=np.linalg.lstsq(A*W[:,None],b*W,rcond=None)[0]; e=A@s-b; W=1/np.sqrt(1+(e/.6)**2)
        out.append([x0,s[0],y0+s[1]]);
        if not quiet: print(f'{name} x {x0:6.0f}: z {s[0]:6.1f} |y| {y0+s[1]:6.1f}  остаток',e.round(1),' сила',np.round(q4,1))
    return np.array(out)
if __name__=='__main__':
    # кромка серебро/тёмный шов: сверху светлое, снизу тёмное -> градиент сверху вниз отрицательный
    R={}
    R['B0']=track('B0',{640:(266,903),845:(267.4,902.2)},-1,-1)
    R['B1']=track('B1',{1095:(272.5,903.2),1345:(277,902.5)},-1,-1)
    R['B2']=track('B2',{1595:(282.6,904.5),1835:(288.2,904.4)},-1,-1)
    R['B3']=track('B3',{2085:(294.4,908.3),2180:(300,917),2300:(307,928),2400:(313.2,936)},-1,-1)
    json.dump({k:v.tolist() for k,v in R.items()},open('slb.json','w'))
