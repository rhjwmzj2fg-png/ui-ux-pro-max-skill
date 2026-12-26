# проверка формы стекла фонаря: чёрный глянец, свет: python lgloss.py <выход> <smooth|raw> "(глаз)" "(цель)" фокус [свет] [детали]
import sys,os; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0); os.chdir(D0)
import bpy, numpy as np, car as K, ext, asm
out,mode,eye,tgt,f=sys.argv[1:6]; lt=sys.argv[6] if len(sys.argv)>6 else 'studio'; ids=[int(v) for v in (sys.argv[7] if len(sys.argv)>7 else '572,1315,909,1317').split(',')]; c=K.Car(); O=K.Out()
for n in ids:
    D=c.raw(n) if mode=='raw' else asm.smooth(c,[n],4,mode=='sleek'); O.add('p%d'%n,'g',dict(P=D['P'],N=D['N']))
import mats; q=os.environ.get('COL','').split(','); M={'g':mats.make('zz','#0a0a0b',rough=.05,coat=1.,coat_rough=.02) if len(q)<3 else mats.make('zz',q[0],rough=float(q[1]),metal=float(q[2]))}
sc=bpy.data.scenes.new('r'); bpy.context.window.scene=sc; O.emit(M,sc.collection); ext.stage(sc,lt); ext.frame(sc,eval(eye),eval(tgt),float(f),os.path.join(os.environ['X5DIR'],out),6,1000,620); bpy.ops.render.render(write_still=True)
