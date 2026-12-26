# время и ошибки отдельных функций узла: python tf.py <модуль> "<выражение с car,O,ic>" …  (результат в keep/<имя>.npz для просмотра)
import sys,os,time,traceback; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import importlib, car as C_, numpy as np; M=importlib.import_module(sys.argv[1]); car=C_.Car(); ic=C_.Icons(os.environ['X5TEX']); O=C_.Out(); env=dict(vars(M)); env.update(car=car,O=O,ic=ic)
for e in sys.argv[2:]:
    t=time.time()
    try: exec(e,env)
    except Exception: traceback.print_exc()
    print('%.1f с'%(time.time()-t),e[:60],flush=True)
print(O.stat())
