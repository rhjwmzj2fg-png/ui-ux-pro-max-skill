import json, numpy as np, sys
D = sys.argv[1]; J = json.load(open(f'{D}/{D}.json')); buf = open(f'{D}/{D}.bin', 'rb'); R = {}
for e in J['items']:
    buf.seek(e['off']); q = np.frombuffer(buf.read(24*e['nv']), np.float32); P = q[:3*e['nv']].reshape(-1, 3).astype(float); N = q[3*e['nv']:].reshape(-1, 3); buf.seek(e['off']+32*e['nv']); I = np.frombuffer(buf.read(12*e['nt']), np.uint32).reshape(-1, 3)
    g = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); A = np.linalg.norm(g, axis=1)/2; s = np.einsum('ij,ij->i', g, N[I].sum(1)); R[e['obj'], e['mat']] = (A[s < 0].sum()*1e4, A.sum()*1e4, (s < 0).sum(), len(I))
for k, v in sorted(R.items(), key=lambda t: -t[1][0])[:45]: print(k, 'не туда %.1f из %.0f см2, %d из %d' % v)
