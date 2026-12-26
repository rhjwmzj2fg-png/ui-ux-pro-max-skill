# уточнение камеры снимка по контурам: python refine.py <имя> "скрыть,.." [радиус поиска px] ["брать,детали,.."]
import bpy, sys, os, json, numpy as np
from mathutils import Matrix
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from scipy import ndimage
from PIL import Image
S='/tmp/claude-0/s/616312895387/scratchpad/x5/'; nm=sys.argv[1]; C=json.load(open(S+f'cam-{nm}.json')); hide=[h for h in sys.argv[2].split(',') if h]; R0=float(sys.argv[3]) if len(sys.argv)>3 else 30; skip=set(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 and sys.argv[4] else set(); fixk=len(sys.argv)>5 and sys.argv[5]=='k0'
W,H=C['size']; BX=[float(v) for v in os.environ['BOX'].split(',')] if 'BOX' in os.environ else [8,8,W-8,H-8]; ES=float(os.environ.get('EYE',0)); OUT=os.environ.get('OUT',nm); G=np.asarray(Image.open(C['photo']).convert('L').resize((W,H)),np.float32)/255; G=ndimage.gaussian_filter(G,1.3); gx=ndimage.sobel(G,1); gy=ndimage.sobel(G,0); mg=np.hypot(gx,gy); loc=ndimage.uniform_filter(mg,61)+.02; mg=np.minimum(mg/loc,6)
bpy.ops.wm.open_mainfile(filepath=S+'ids.blend'); sc=bpy.context.scene
for o in sc.objects:
    if o.type=='MESH' and (any(h in o.name for h in hide) or 'glass' in o.name.lower() or 'Gass' in o.name): o.hide_render=True
pad=1.3; cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.sensor_fit='HORIZONTAL'; cam.data.clip_start=.05; cam.data.clip_end=1000
RW,RH=int(W*pad),int(H*pad); r=sc.render; r.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.pixel_filter_type='BOX'; sc.cycles.filter_width=.01; r.resolution_x=RW; r.resolution_y=RH; r.resolution_percentage=100; sc.world=None
sc.view_settings.view_transform='Raw'; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='32'; r.threads_mode='FIXED'; r.threads=2
nt=bpy.data.materials['ID'].node_tree; em=[n for n in nt.nodes if n.type=='EMISSION'][0]; at=[n for n in nt.nodes if n.type=='ATTRIBUTE'][0]; gn=nt.nodes.new('ShaderNodeNewGeometry')
def shot(sock,fn):
    nt.links.new(sock,em.inputs['Color']); r.filepath=S+fn; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(r.filepath); im.colorspace_settings.name='Non-Color'; p=np.array(im.pixels[:],np.float32).reshape(RH,RW,4)[::-1]; bpy.data.images.remove(im); return p
AN=json.load(open(S+f'anch-{nm}.json')); AX=np.array([a[2:5] for a in AN],float); AP=np.array([a[:2] for a in AN],float); AW=np.array([a[5] for a in AN],float)*float(os.environ.get('AW',4)); PT=json.load(open(S+os.environ['PTS']))['pts'] if 'PTS' in os.environ else []
q=np.r_[C['rvec'],C['eye'],C['f'],C['k1'],C.get('k2',0),C.get('c0',[0,0]),C.get('as',0),C.get('sk',0)]; f0=q[6]
AS=float(os.environ.get('AS',1e5)); C0W=float(os.environ.get('C0W',.3))
def M(q): R=Ro.from_rotvec(q[:3]).as_matrix(); m=np.eye(4); m[:3,:3]=R.T@np.diag([1,-1,-1]); m[:3,3]=q[3:6]; return m
def proj(q,B): R=Ro.from_rotvec(q[:3]).as_matrix(); c=(B-q[3:6])@R.T; x=c[:,0]/c[:,2]; y=c[:,1]/c[:,2]; r2=x*x+y*y; d=1+q[7]*r2+q[8]*r2*r2; return np.c_[W/2+q[9]+q[6]*(x+q[12]*y)*d,H/2+q[10]+q[6]*(1+q[11])*y*d]
if os.environ.get('RESET'):   # начальное решение только по точкам, центр кадра в середине, без искажений
    BP=[p for p in PT if not p[5].startswith('h')]; BX3=np.array([p[2:5] for p in BP]+AX.tolist(),float); B2=np.array([p[:2] for p in BP]+AP.tolist(),float); q[7:13]=0
    best=None
    for mul in (1.,1.35,.75,1.8,2.6):
        z0=q[:7].copy(); t0=np.array([1.2,0,.8]); z0[3:6]=t0+(z0[3:6]-t0)*mul; z0[6]*=mul
        g=lambda z:(proj(np.r_[z,0,0,0,0,0,0],BX3)-B2).ravel(); sl=least_squares(g,z0,loss='soft_l1',f_scale=2.,x_scale=[.1]*6+[300],max_nfev=400)
        if best is None or sl.cost<best.cost: best=sl
    q[:7]=best.x; f0=q[6]; C['eye']=q[3:6].tolist(); C['c0']=[0,0]; print('старт по точкам: ошибки',{n:d.round(1).tolist() for n,d in zip([p[5] for p in BP]+[a[6] for a in AN],proj(q,BX3)-B2)},'глаз',q[3:6].round(3),'f36',round(q[6]/W*36,1),flush=True)
DST=float(os.environ.get('DST',0))
if DST: t0=np.array([1.2,0,.8]); mul=DST/np.linalg.norm(q[3:6]-t0); q[3:6]=t0+(q[3:6]-t0)*mul; q[6]*=mul; f0=q[6]
for it,Rad in enumerate([R0,R0*.6,R0*.4] if ES else [R0,R0*.6,R0*.4,6,5]):
    cam.matrix_world=Matrix(M(q)); cam.data.lens=q[6]/W*36/pad; bpy.context.view_layer.update()
    a=shot(at.outputs['Color'],f'_a-{OUT}.exr'); I=(np.round(a[...,0]*255)+256*np.round(a[...,1]*255)).astype(int); P=shot(gn.outputs['Position'],f'_p-{OUT}.exr')[...,:3]
    # граничные пиксели: берём ту сторону, что ближе к камере
    D=np.linalg.norm(P-q[3:6],axis=2); D[I==0]=99; E=np.zeros(I.shape,bool)
    for dy,dx in ((0,1),(1,0)):
        s=np.roll(I,(-dy,-dx),(0,1))!=I; dd=np.roll(D,(-dy,-dx),(0,1)); E|=s&(D<=dd); s2=np.roll(I,(dy,dx),(0,1))!=I; dd=np.roll(D,(dy,dx),(0,1)); E|=s2&(D<dd)
    E[:2]=E[-2:]=False; E[:,:2]=E[:,-2:]=False; E&=(I>0)&~np.isin(I,list(skip))
    # направление нормали к контуру по сглаженной карте границ
    B=ndimage.gaussian_filter(E.astype(np.float32),2.5); jx=ndimage.sobel(B,1); jy=ndimage.sobel(B,0); xx=ndimage.gaussian_filter(jx*jx,3); yy=ndimage.gaussian_filter(jy*jy,3); xy=ndimage.gaussian_filter(jx*jy,3); th=.5*np.arctan2(2*xy,xx-yy)
    v,u=np.nonzero(E); rng=np.random.default_rng(it); k=(lambda r:(r if 'BOX' not in os.environ else r[(lambda z:(z[:,0]>BX[0])&(z[:,0]<BX[2])&(z[:,1]>BX[1])&(z[:,1]<BX[3]))(proj(q,P[v[r],u[r]].astype(float)))])[:6000])(rng.permutation(len(v))); v,u=v[k],u[k]; X=P[v,u].astype(float); n=np.c_[np.cos(th[v,u]),np.sin(th[v,u])]
    p=proj(q,X); ok=(p[:,0]>BX[0])&(p[:,0]<BX[2])&(p[:,1]>BX[1])&(p[:,1]<BX[3]); X,n,p=X[ok],n[ok],p[ok]
    t=np.arange(-Rad,Rad+.5,1.); sx=p[:,None,0]+t*n[:,None,0]; sy=p[:,None,1]+t*n[:,None,1]; g=ndimage.map_coordinates(mg,[sy,sx],order=1,mode='constant'); gx_=ndimage.map_coordinates(gx,[sy,sx],order=1); gy_=ndimage.map_coordinates(gy,[sy,sx],order=1); al=np.abs(gx_*n[:,None,0]+gy_*n[:,None,1])/(np.hypot(gx_,gy_)+1e-6)
    sco=g*al**2*np.exp(-t**2/(2*(Rad*.6)**2)); j=sco.argmax(1); best=sco[np.arange(len(j)),j]; good=best>1.6; X,n,p,j=X[good],n[good],p[good],j[good]; goal=(p*n).sum(1)+t[j]; w=np.sqrt(np.minimum(best[good],4))
    def res(z): return np.r_[((proj(z,X)*n).sum(1)-goal)*w,(z[7]-(0 if fixk else C['k1']))*(1e5 if fixk else 300),(z[6]/f0-1)*(0 if DST else 30),((np.linalg.norm(z[3:6]-[1.2,0,.8])-DST)*50 if DST else 0),z[8]*100,z[11]*AS,z[12]*AS,(z[9:11]-(C.get('c0',[0,0]) if ES else 0))*(30. if ES else C0W),(((z[3:6]-C['eye'])/ES*20) if ES else [])]
    if ES:   # местная поправка: только поворот и масштаб, глаз не трогаем
        FR=[0,1,2,6]; full=lambda z:(lambda y:(y.__setitem__(FR,z),y)[1])(q.copy()); s=least_squares(lambda z:((proj(full(z),X)*n).sum(1)-goal)*w,q[FR],loss='cauchy',f_scale=max(1.,Rad*.12),x_scale=[.1,.1,.1,300],max_nfev=60); q=full(s.x)
    else: fs=max(1.5,Rad*.12); soft=lambda r:np.sign(r)*fs*np.sqrt(np.log1p((r/fs)**2)); s=least_squares(lambda z:np.r_[(lambda r:np.r_[soft(r[:len(X)]),r[len(X):]])(res(z)),((proj(z,AX)-AP)*AW[:,None]*np.sqrt(len(X)/600.)).ravel()],q,x_scale=np.r_[np.ones(6)*.1,300,.1,.1,10,10,.01,.01],max_nfev=60); q=s.x
    e=np.abs((proj(q,X)*n).sum(1)-goal)
    print(f'{it} R{Rad:.0f} точек {len(X)} медиана {np.median(e):.2f}px, ближе 3px {np.mean(e<3)*100:.0f}%, глаз {q[3:6].round(3)} f36 {q[6]/W*36:.1f} k1 {q[7]:.3f} k2 {q[8]:.3f} c {q[9:11].round(1)} as {q[11]:.4f} sk {q[12]:.4f}',flush=True)
    print('   якоря',{a[6]:d.round(1).tolist() for a,d in zip(AN,proj(q,AX)-AP)},flush=True)
    if it>=2: C.update(matrix=M(q).tolist(),lens=q[6]/W*36,k1=q[7],k2=q[8],c0=q[9:11].tolist(),rvec=q[:3].tolist(),eye=q[3:6].tolist(),f=q[6],**({'as':q[11],'sk':q[12]} if AS<1e4 else {})); C.update(name=OUT) if ES else None; C.update(name=OUT); json.dump(C,open(S+f'cam-{OUT}.json','w'))
