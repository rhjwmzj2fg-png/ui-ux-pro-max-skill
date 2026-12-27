"""bv.py eye tgt lens [0|1 оболочка] : вид на последнюю сборку спинки (_bk.npz) без пересборки"""
import numpy as np, zb, sys
d = np.load('_bk.npz'); C = d['c']; S = [(d[f'a{i}'], tuple(int(v) for v in C[i])) for i in range(len(C))]; e, t, l = eval(sys.argv[1]), eval(sys.argv[2]), float(sys.argv[3])
if len(sys.argv) > 4 and sys.argv[4] == '0': S = [s for s in S if s[1] != (100, 104, 112)]
zb.view(S, e, t, l, out='_v.png', w=1100, h=800, edges=len(sys.argv) > 5)
