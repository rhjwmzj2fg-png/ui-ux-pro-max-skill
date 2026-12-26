import sys, json, os, numpy as np, time, car, asm
from base import BODY, CABIN
from concurrent.futures import ProcessPoolExecutor as E
part=int(sys.argv[1]); c=car.Car(); ids=sorted({i for g in (BODY,) for l,_,_,_ in g for i in l})[part::3]; t=time.time(); J={str(i):asm.solid(c,i) for i in ids}; json.dump(J,open(f'cache/cnt-{part}.json','w')); print(part,len(ids),'%.0f с'%(time.time()-t))
