# фара: детали BMW крупно, каждая своим цветом: hdl.py <номера через запятую | группы> <выход> "(глаз)" "(цель)" фокус [ширина]
import sys,os; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0); os.chdir(D0)
import bpy, numpy as np, car as K, ext, colorsys
from mathutils import Vector
ids=[]; [ids.extend(range(int(p.split('-')[0]),int(p.split('-')[-1])+1)) for p in sys.argv[1].split(',')]; c=K.Car(); O=K.Out(); M={}
for k,i in enumerate(ids):
    D=c.raw(i); D=dict(D); O.add('p%d'%i,'m%d'%i,D); h=(k*.61803)%1; col=colorsys.hsv_to_rgb(h,.65,.85); M['m%d'%i]=ext.simple('m%d'%i,col,.35)
sc=bpy.data.scenes.new('r'); bpy.context.window.scene=sc; O.emit(M,sc.collection); ext.stage(sc,'day'); ext.frame(sc,eval(sys.argv[3]),eval(sys.argv[4]),float(sys.argv[5]),os.path.join(os.environ["X5DIR"],sys.argv[2]),10,int(sys.argv[6]) if len(sys.argv)>6 else 1200,int((int(sys.argv[6]) if len(sys.argv)>6 else 1200)*.62)); sc.render.threads=2
for i in ids:
    k=ids.index(i); h=(k*.61803)%1; print(i,'цвет h%.2f'%h,'тр',len(c.raw(i)['P']))
bpy.ops.render.render(write_still=True)
