# пиксели снимка (кадр 1920) -> точки на плоскости: inv.py <камера> "x,y x,y ..." <ось 0|1|2> <значение, м>
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as Ro
J = json.load(open(f'cam-{sys.argv[1]}.json')); R = Ro.from_rotvec(J['rvec']).as_matrix(); W, H = J['size']; f, k1, k2 = J['f'], J.get('k1', 0), J.get('k2', 0); cx, cy = np.array([W, H])/2+J.get('c0', [0, 0]); e = np.array(J['eye']); ax = int(sys.argv[3]); v = float(sys.argv[4])
for q in sys.argv[2].split():
    x, y = map(float, q.split(',')); X, Y = (x-cx)/f, (y-cy)/f; a, b = X, Y
    for _ in range(40): r2 = a*a+b*b; d = 1+k1*r2+k2*r2*r2; a, b = X/d, Y/d
    w = R.T@np.array([a, b, 1.]); t = (v-e[ax])/w[ax]; print(q, '->', np.round(e+w*t, 4).tolist())
