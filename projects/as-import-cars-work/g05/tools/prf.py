import sys,time,faulthandler; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
t=time.time(); import car, pillar; c=car.Car(); f=getattr(pillar,sys.argv[1]); O=car.Out(); faulthandler.dump_traceback_later(int(sys.argv[2]),exit=True)
f(c,O,None); faulthandler.cancel_dump_traceback_later(); print('готово %.1f'%(time.time()-t),O.stat())
