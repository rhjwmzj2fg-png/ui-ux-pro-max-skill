from vis import *; from tri3 import tri
from PIL import Image; from scipy.ndimage import gaussian_filter, gaussian_filter1d
a=np.asarray(Image.open('../ref/big/BMW_G05_X5_xDrive40i_M_Sport_Merino_Leather_Coffee_(10).jpg').convert('L'),float); s=a.shape[1]/1920; a=gaussian_filter(a,(1.2,6))
for x in (840,960,1040,1120,1200):
    y=np.arange(20,130,1.0); v=a[(y*s).astype(int),int(x*s)]; v=gaussian_filter1d(v,1.0); d=np.gradient(v); mn=[int(y[i]) for i in range(2,len(y)-2) if v[i]==v[max(0,i-5):i+6].min()]; mx=[int(y[i]) for i in range(2,len(y)-2) if v[i]==v[max(0,i-5):i+6].max()]
    print('x',x,'тёмные',[(k,int(v[k-20]))+tuple(S('c10',(x,k))[0][:1].round(0)) for k in mn],'светлые',[(k,int(v[k-20]))+tuple(S('c10',(x,k))[0][:1].round(0)) for k in mx])
# углы козырька: пары c4-c9
for n,p4,p9 in (('вырез внутр',(781,317),(836.5,272)),('вырез наруж',(728,319),(826,293)),('угол зад внутр',(793,196),(733,206)),('угол зад внутр2',(800,205),(738,203)),('кончик',(158,252),(666,326)),('ступень',(352,337),(745,353))):
    try: X_,_,r=tri([('c4',p4),('c9',p9)]); print(n,'x %.4f y %.4f z %.4f'%tuple(X_),'невязка',np.round(r,1),'обшивка z %.4f'%(-G(-X_[1]*1e3,-X_[0]*1e3)/1e3))
    except Exception as e: print(n,e)
