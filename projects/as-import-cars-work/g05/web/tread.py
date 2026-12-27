# Протектор для телефона: гладкое кольцо + текстура нормалей и затенения одного шага рисунка (настоящие блоки остаются в версии для компьютера).
#   python tread.py <папка mid> <папка текстур> [сторона плитки]      добавляет в mid.bin детали с материалом tread_m и пишет s_tread.webp
import sys, os, json, numpy as np
import car, tyre, alloy, lib as L                                                       # car первым: подключает mathutils
from scipy import ndimage as nd
from shapely import contains_xy
from PIL import Image
D, TEX, N = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 256
SIZES = {'Tyre20': (('F', 9., 271.3, 275, 377.7), ('R', 10.5, 271.3, 305, 376.)), 'Tyre22': (('F', 9.5, 296.7, 275, 375.7), ('R', 10.5, 296.7, 315, 373.9)), 'Tyre19': (('F', 9., 258.6, 265, 373.8), ('R', 9., 258.6, 265, 373.8))}
# 1. карта одного шага: высота по блокам, нормаль, затенение
T = tyre.Tyre(9., 271.3, 275, 377.7); p, B, (g, w, e0, e1) = tyre.blocks(T, 50); K = 4; nx, ny = N*K, N*K; x = (np.arange(nx)+.5)/nx*p; y = e0+(np.arange(ny)+.5)/ny*(e1-e0); X, Y = np.meshgrid(x, y); dx, dy = p/nx, (e1-e0)/ny
top = np.zeros((ny, nx), bool)
for q, bev in B:
    for s in (-1, 0, 1): top |= contains_xy(q.buffer(-.25).buffer(.25), X+s*p, Y)
wide = np.tile(top, (1, 3)); d = nd.distance_transform_edt(wide, sampling=(dy, dx))[:, nx:2*nx]; o = nd.distance_transform_edt(~wide, sampling=(dy, dx))[:, nx:2*nx]; r = .9
H = np.where(top, -np.where(d < r, r-np.sqrt(np.maximum(r*r-(r-d)**2, 0)), 0), -r-np.minimum(o*4., 6.)); H = nd.gaussian_filter(H, (.18/dy, .18/dx), mode=('nearest', 'wrap')); gx = np.gradient(np.tile(H, (1, 3)), dx, axis=1)[:, nx:2*nx]; gy = np.gradient(H, dy, axis=0); k = np.hypot(gx, gy); m = np.minimum(1, 1.6/np.maximum(k, 1e-6)); nz = 1/np.sqrt(1+(k*m)**2); nX, nY = -gx*m*nz, -gy*m*nz
sky = 1-np.clip((nd.gaussian_filter(H, (3.2/dy, 3.2/dx), mode=('nearest', 'wrap'))-H)/4.2, 0, 1); ao = np.where(top, .82+.18*np.clip(d/2.5, 0, 1), np.clip(sky, .06, 1)*.30)
f = lambda a: a.reshape(N, K, N, K).mean((1, 3)); im = lambda a: a[::-1]                    # строка 0 картинки = верх (v = 1)
q = [im(f(nX))*127.5+127.5, im(f(nY))*127.5+127.5, np.full((N, N), .62*255), im(f(ao))**(1/2.2)*255]
Image.fromarray(np.block([[q[0], q[1]], [q[2], q[3]]]).round().clip(0, 255).astype(np.uint8), 'L').save(os.path.join(TEX, 's_tread.webp'), quality=86, method=6); print('s_tread', N, os.path.getsize(os.path.join(TEX, 's_tread.webp'))//1000, 'КБ, блоки занимают %.0f %%' % (top.mean()*100))
# 2. кольца
J = json.load(open(os.path.join(D, 'mid.json'))); J['items'] = [e for e in J['items'] if e['mat'] != 'tread_m']; off = max(e['off']+32*e['nv']+12*e['nt'] for e in J['items']); buf = open(os.path.join(D, 'mid.bin'), 'r+b'); buf.truncate(off); buf.seek(off); J['mats']['tread_m'] = dict(J['mats']['tread'], tex='tread', tile=1., ctex=True, nor=1.)
for name, S in SIZES.items():
    for ax, Jn, F, W, R in S:
        T = tyre.Tyre(Jn, F, W, R); e0, e1 = T.edge+1.5, T.L-T.edge-1.5; M = 201; ls = np.r_[e0-.9, np.linspace(e0, e1, 27), e1+.9]; xx = np.linspace(0, 2*np.pi*R, M); XX, LL = np.meshgrid(xx, ls, indexing='ij'); hh = np.where((LL < e0) | (LL > e1), -2., 0.)
        def pos(x, l): return T.map(np.stack([x, l, np.zeros_like(x)], -1).reshape(-1, 3)).reshape(x.shape+(3,))
        P = T.map(np.stack([XX, LL, hh], -1).reshape(-1, 3)); a = pos(XX+.5, LL)-pos(XX-.5, LL); b = pos(XX, LL+.5)-pos(XX, LL-.5); n = np.cross(a, b).reshape(-1, 3); n /= np.linalg.norm(n, axis=1, keepdims=True); m = len(ls); i, j = np.meshgrid(np.arange(M-1), np.arange(m-1), indexing='ij'); v = (i*m+j).ravel(); I = np.stack([v, v+m, v+m+1, v, v+m+1, v+1], 1).reshape(-1, 3); r = P[:, :2]; flip = (n[:, :2]*r).sum(1).mean() < 0; n = -n if flip else n
        g0 = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); I = I[:, ::-1] if (g0*n[I[:, 0]]).sum() < 0 else I; uv = np.stack([XX/(2*np.pi*R)*50, (LL-e0)/(e1-e0)], -1).reshape(-1, 2)
        for left in (True, False):
            o = f'{name}_{ax}{"L" if left else "R"}'; A = dict(P=P[I], N=n[I], uv=uv[I]); A = alloy.place(A, ax, left, alloy.lip(ax, Jn)+(alloy.ET22[ax] if F > 290 else 0.)); ref = next(e for e in J['items'] if e['obj'] == o); pv = np.array(ref['piv'])
            q = np.round(np.concatenate([A['P'].reshape(-1, 3), A['N'].reshape(-1, 3), A['uv'].reshape(-1, 2)], 1).astype(np.float64), 6); u, inv = np.unique(q, axis=0, return_inverse=True); Pn, Nn, Un = u[:, :3], u[:, 3:6], u[:, 6:]; If = inv.reshape(-1, 3); gg = np.cross(Pn[If[:, 1]]-Pn[If[:, 0]], Pn[If[:, 2]]-Pn[If[:, 0]]); If = If[:, ::-1] if (gg*Nn[If[:, 0]]).sum() < 0 else If
            e = dict(obj=o, mat='tread_m', off=buf.tell(), nv=len(u), nt=len(If), piv=ref['piv'], lo=Pn.min(0).tolist(), hi=Pn.max(0).tolist(), i=max(z['i'] for z in J['items'])+1); buf.write(Pn.astype(np.float32).tobytes()); buf.write(Nn.astype(np.float32).tobytes()); buf.write(Un.astype(np.float32).tobytes()); buf.write(If.astype(np.uint32).tobytes()); J['items'].append(e); t = next(z for z in J['items'] if z['obj'] == o and z['mat'] == 'tread'); assert max(abs(np.array(t['lo'])-e['lo']).max(), abs(np.array(t['hi'])-e['hi']).max()) < .012, (o, t['lo'], e['lo'], t['hi'], e['hi'])
buf.close(); json.dump(J, open(os.path.join(D, 'mid.json'), 'w')); print('ШИНЫ', sum(e['mat'] == 'tread_m' for e in J['items']), 'колец по', len(I), 'треугольников')
