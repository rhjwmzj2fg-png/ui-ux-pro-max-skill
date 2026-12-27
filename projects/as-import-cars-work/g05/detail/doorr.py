# Правая передняя дверь: зеркало левой; одна клавиша стеклоподъёмника, без джойстика зеркал, памяти сидений и кнопки багажника.
import numpy as np, lib as L, car as C, door
TAKES = tuple(range(241, 371)); DEPS = ('door', 'arm', 'spk', 'dash', 'doorf', 'doorb', 'doorin', 'flank')
def main(car, O, ic):
    o = C.Out(); door.main(car, o, ic, right=True)
    for a, ms in o.d.items():
        for b, l in ms.items():
            for P, N, U, A in l:
                k = np.array([1, -1, 1.]); U = U.copy()
                if b == 'icons': U[..., 0] = U[..., 0].min()+U[..., 0].max()-U[..., 0]     # знак читается и на зеркальной двери
                O.add(a.replace('_L', '_R'), b, dict(P=(P*k)[:, ::-1], N=(N*k)[:, ::-1], uv=U[:, ::-1], A=A[:, ::-1]))
