# лучи снимка на плоскость: python pl.py <камера> x=2.74|y=0|z=1.3 "x,y x,y"
import sys, numpy as np, tri3
C=tri3.cam(sys.argv[1]); a,v=sys.argv[2].split('='); a='xyz'.index(a)
for v in [float(t) for t in v.split(',')]:
    print(sys.argv[2][0],v,[tuple((lambda o,d:(o+d*((v-o[a])/d[a])))(*tri3.ray(C,*[float(t) for t in q.split(',')])).round(3)) for q in sys.argv[3].split()])
