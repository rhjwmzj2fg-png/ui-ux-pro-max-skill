import sys, slz, numpy as np
for cam in sys.argv[2].split(','):
    U=slz.U(cam); P=np.array([[float(v) for v in a.split(',')] for a in sys.argv[1].split()]); print(cam, np.round(U.px(P*1e3),1).tolist())
