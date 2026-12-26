# контуры деталей модели поверх снимка: python ov.py <имя камеры> "скрыть,скрыть" [масштаб] -> ov-<имя>.jpg, idp-<имя>.npy
import bpy, sys, json, numpy as np
from mathutils import Matrix
S='/tmp/claude-0/s/616312895387/scratchpad/x5/'; C=json.load(open(S+f'cam-{sys.argv[1]}.json')); hide=[h for h in sys.argv[2].split(',') if h] if len(sys.argv)>2 else []; k=float(sys.argv[3]) if len(sys.argv)>3 else 1
bpy.ops.wm.open_mainfile(filepath=S+(sys.argv[4] if len(sys.argv)>4 else 'ids.blend')); sc=bpy.context.scene
for o in sc.objects:
    if o.type=='MESH' and (any(h in o.name for h in hide) or 'glass' in o.name.lower() or 'Gass' in o.name): o.hide_render=True
W,H=C['size']; pad=1.35; cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.matrix_world=Matrix(C['matrix']); cam.data.sensor_fit='HORIZONTAL'; cam.data.lens=C['lens']/pad; cam.data.clip_start=.01
RW,RH=int(W*pad*k),int(H*pad*k); sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.pixel_filter_type='BOX'; sc.cycles.filter_width=.01; sc.render.resolution_x=RW; sc.render.resolution_y=RH; sc.render.resolution_percentage=100; sc.world=None
sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.render.filepath=S+f'idp-{C["name"]}.exr'; bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(sc.render.filepath); im.colorspace_settings.name='Non-Color'; px=np.array(im.pixels[:],np.float32).reshape(RH,RW,4)[::-1]; I=(np.round(px[...,0]*255)+256*np.round(px[...,1]*255)).astype(int)
# дисторсия: для каждого пикселя фото ищем пиксель неискажённого рендера
w,h=int(W*k),int(H*k); u,v=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5); f=C['f']*k; c0=C.get('c0',[0,0]); xd=(u-w/2-c0[0]*k)/f; yd=(v-h/2-c0[1]*k)/f; x,y=xd.copy(),yd.copy()
for _ in range(12): r2=x*x+y*y; d=1+C['k1']*r2+C.get('k2',0)*r2*r2; x=xd/d; y=yd/d
ui=np.clip((x*f+RW/2).astype(int),0,RW-1); vi=np.clip((y*f+RH/2).astype(int),0,RH-1); I=I[vi,ui]; np.save(S+f'idp-{C["name"]}.npy',I)
from PIL import Image; from scipy import ndimage
g=np.array(Image.open(C['photo']).convert('RGB').resize((w,h),Image.LANCZOS)).astype(np.float32); e=np.zeros(I.shape,bool); e[:,1:]|=I[:,1:]!=I[:,:-1]; e[1:]|=I[1:]!=I[:-1]; g[ndimage.binary_dilation(e,iterations=1 if k>=1 else 0) if k>1.4 else e]=(255,40,200); Image.fromarray(g.astype(np.uint8)).save(S+f'ov-{C["name"]}.jpg',quality=93); print('ok',C['name'],(w,h))
