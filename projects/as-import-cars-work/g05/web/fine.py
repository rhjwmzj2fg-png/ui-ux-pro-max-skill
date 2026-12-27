# Шаг 4а. Сетка мельчает там, где свет меняется резко: python fine.py <папка mid>. Нужны light.bin и vert.npy прошлого расчёта света (light.py).
# Краска и проёмы у зазоров и уплотнителей: ребро с перепадом света больше DIF и длиннее STEP мм делится, пока не станет короче. После этого bake.py с PLUS=1 досчитывает только новые точки.
import sys, os, json, numpy as np
D = sys.argv[1]; J = json.load(open(os.path.join(D, 'mid.json'))); T = J['items']; START = np.cumsum([0]+[e['nv'] for e in T]); R = np.load(os.path.join(D, 'vert.npy'), mmap_mode='r'); Q = json.load(open(os.path.join(D, 'vert.json'))); S = np.cumsum([0]+[q[2] for q in Q]); STEP, DIF = float(os.environ.get('STEP', 7))*1e-3, float(os.environ.get('DIF', .3)); buf = open(os.path.join(D, 'mid.bin'), 'rb'); at = {}; [at.setdefault(tuple(q), []).append(i) for i, q in enumerate(Q)]
KEEP = set(os.environ.get('MATS', 'paint,paint_in').split(',')); ok = lambda m: m in KEEP; stat = {}
out = open(os.path.join(D, 'mid-fine.bin'), 'wb'); off = 0; items = []; more = 0
for k, e in enumerate(T):
    buf.seek(e['off']); r = lambda t, n: np.frombuffer(buf.read(4*n), t).copy(); P, N, U, I = r(np.float32, 3*e['nv']).reshape(-1, 3), r(np.float32, 3*e['nv']).reshape(-1, 3), r(np.float32, 2*e['nv']).reshape(-1, 2), r(np.uint32, 3*e['nt']).reshape(-1, 3); a0 = len(P)
    if ok(e['mat']) and len(I):
        h = at[(e['obj'], e['mat'], e['nv'], e['nt'])].pop(0); L = np.asarray(R[S[h]:S[h+1]])[:, [0, 3]]; _, w = np.unique(np.rint(P/1e-5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel()
        hot = None
        for it in range(6):
            i, j = I, np.roll(I, -1, 1); l = np.linalg.norm(P[i]-P[j], axis=2)
            if hot is None: d = (np.abs(L[i]-L[j])/np.maximum(np.maximum(L[i], L[j]), .06)).max(2); d = np.where(np.isfinite(d), d, 0); hot = ((d > DIF) & (l > STEP)).any(1)
            key = np.minimum(w[i], w[j]).astype(np.int64)*(w.max()+1)+np.maximum(w[i], w[j]); u, inv = np.unique(key.ravel(), return_inverse=True); mark = np.zeros(len(u), bool); mark[inv[((l > STEP) & hot[:, None]).ravel()]] = True; cut = mark[inv].reshape(-1, 3)
            if not cut.any(): break
            # середина ребра у каждого треугольника своя по нормали и развёртке, общая по месту: повторы сшивает следующий шаг
            f, s = np.nonzero(cut); A, B = I[f, s], I[f, (s+1) % 3]; q = np.stack([np.minimum(A, B), np.maximum(A, B)], 1); uq, iv = np.unique(q, axis=0, return_inverse=True); iv = iv.ravel(); n0 = len(P); A, B = uq[:, 0], uq[:, 1]; n = N[A]+N[B]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); P = np.concatenate([P, (P[A]+P[B])/2]); N = np.concatenate([N, n]); U = np.concatenate([U, (U[A]+U[B])/2]); mid = np.full(I.shape, -1, np.int64); mid[f, s] = n0+iv
            c = cut.sum(1); new, nh = [I[c == 0]], [hot[c == 0]]
            for t in range(3):
                g = (c == 1) & cut[:, t]; a, b, o, m = I[g, t], I[g, (t+1) % 3], I[g, (t+2) % 3], mid[g, t]; new += [np.stack([a, m, o], 1), np.stack([m, b, o], 1)]; nh += [hot[g]]*2
                g = (c == 2) & ~cut[:, t]; a, b, o, m1, m2 = I[g, t], I[g, (t+1) % 3], I[g, (t+2) % 3], mid[g, (t+1) % 3], mid[g, (t+2) % 3]; new += [np.stack([m2, m1, o], 1), np.stack([a, b, m1], 1), np.stack([a, m1, m2], 1)]; nh += [hot[g]]*3
            g = c == 3; a, b, o = I[g].T; x, y, z = mid[g].T; new += [np.stack(v, 1) for v in ((a, x, z), (x, b, y), (z, y, o), (x, y, z))]; nh += [hot[g]]*4; I = np.concatenate(new).astype(np.uint32); hot = np.concatenate(nh); _, w = np.unique(np.rint(P/1e-5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel()
    x = dict(e, off=off, nv=len(P), nt=len(I)); [out.write(v.tobytes()) for v in (P.astype(np.float32), N.astype(np.float32), U.astype(np.float32), I.astype(np.uint32))]; off += 32*len(P)+12*len(I); items.append(x); more += len(P)-a0; stat[e['obj']+'/'+e['mat']] = len(P)-a0
out.close(); J['items'] = items; os.replace(os.path.join(D, 'mid-fine.bin'), os.path.join(D, 'mid.bin')); json.dump(J, open(os.path.join(D, 'mid.json'), 'w')); print(sorted(((v, k) for k, v in stat.items() if v), reverse=True)[:14]); print('добавлено вершин', more, 'всего', sum(e['nv'] for e in items), 'треугольников', sum(e['nt'] for e in items))
