# Бесшовные текстуры салона и кузова. Всё считается формулами, чужих картинок нет.  python tex.py <папка> [имя ...]
import numpy as np, sys, os
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
g = lambda a, s: nd.gaussian_filter(a, s, mode='wrap')
def grid(n): t = (np.arange(n)+.5)/n; return np.meshgrid(t, t)
def cells(n, k, seed, sx=1., sy=1., relax=2):
    """клеточный узор: расстояния до двух ближайших центров и номер клетки"""
    r = np.random.default_rng(seed); kx, ky = int(round(k*sx)), int(round(k*sy)); gx, gy = np.meshgrid(np.arange(kx), np.arange(ky)); p = np.c_[((gx+.5*(gy % 2)+.5).ravel()+r.uniform(-.42, .42, kx*ky))/kx, ((gy+.5).ravel()+r.uniform(-.42, .42, kx*ky))/ky] % 1
    x, y = grid(n); q = np.c_[x.ravel(), y.ravel()]; S = np.array([kx/k, ky/k]); d, i = cKDTree(p*S, boxsize=S).query(q*S % S, k=2, workers=4); return (d[:, 0]*k).reshape(n, n), (d[:, 1]*k).reshape(n, n), i[:, 0].reshape(n, n), len(p)
def noise(n, f, seed, oct=4, gain=.55):
    r = np.random.default_rng(seed); out = np.zeros((n, n)); a = 1
    for o in range(oct):
        m = f*2**o
        if m > n//2: break
        out += a*nd.zoom(np.pad(r.normal(size=(m, m)), 2, mode='wrap'), n/m, order=3, grid_mode=True, mode='grid-wrap')[int(2*n/m):int(2*n/m)+n, int(2*n/m):int(2*n/m)+n]; a *= gain
    return out/out.std()
def nrm(h, mm, tile):
    """карта нормалей: h в мм, tile = сторона плитки в мм"""
    n = h.shape[0]; s = n/tile; dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*s/2*mm; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*s/2*mm; v = np.stack([-dx, dy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); return ((v*.5+.5)*255+.5).clip(0, 255).astype(np.uint8)
def save(name, a, mode=None):
    if a.dtype != np.uint8: a = (np.clip(a, 0, 1)*255+.5).astype(np.uint8)
    Image.fromarray(a).save(os.path.join(OUT, name+'.png'), optimize=False, compress_level=3)
def orm(name, rough, metal=0., ao=1.):
    n = rough.shape[0]; save(name, np.stack([np.broadcast_to(ao, (n, n)), rough, np.broadcast_to(metal, (n, n))], -1).astype(np.float32))

def leather(name, tile, cell, depth, seed, n=2048, rough=(.52, .62), sx=1., sy=1.):
    k = tile/cell; a, b, i, m = cells(n, k, seed, sx, sy); w = noise(n, 6, seed+1, 3)*.10; e = b-a+w*.3; h = 1-np.exp(-(np.maximum(e, 0)/.34)**1.6); r = np.random.default_rng(seed+2).uniform(.72, 1, m)[i]; h = g(h*r, n/tile*.05)+noise(n, int(k*2.2), seed+3, 2)*.045+noise(n, 5, seed+4, 2)*.05
    save(name+'_n', nrm(h, depth, tile)); q = np.clip((h-h.min())/(np.percentile(h, 98)-h.min()), 0, 1); orm(name+'_orm', rough[1]+(rough[0]-rough[1])*q, 0., .72+.28*np.clip(q*1.5, 0, 1)); return h
def t_leather(): leather('leather', 64, 1.05, .085, 11)
def t_nappa(): leather('nappa', 80, 1.55, .11, 21, rough=(.55, .68))
def t_grain(): leather('grain', 90, 1.75, .19, 31, rough=(.58, .74), sx=1.0, sy=1.25)
def t_perf():
    """перфорированная кожа: отверстия 0,9 мм шахматно через 3,2 мм"""
    n = 2048; tile = 51.2; px = n/tile; x, y = grid(n); X, Y = x*tile, y*tile; p = 3.2; u = X/p; v = Y/(p*.5); best = np.full((n, n), 9.)
    row = np.floor(v)
    for dr in (-1, 0, 1, 2):
        R = row+dr; off = (R % 2)*.5; cx = (np.round(u-off)+off)*p; cy = R*p*.5; best = np.minimum(best, np.hypot(X-cx, Y-cy))
    a, b, i, m = cells(n, tile/1.05, 41); h = 1-np.exp(-(np.maximum(b-a, 0)/.34)**1.6); h = g(h*np.random.default_rng(5).uniform(.72, 1, m)[i], px*.05)*.085+noise(n, 5, 44, 2)*.004
    hole = 1/(1+np.exp((best-.44)/.045)); lip = np.exp(-((best-.62)/.22)**2); H = h*(1-hole)-hole*.42-lip*.03; save('perf_n', nrm(H, 1., tile)); q = 1-hole; orm('perf_orm', .56+.3*hole, 0., .12+.88*q); save('perf_c', np.stack([.06+.94*q]*3, -1))
def t_merino(): leather('merino', 48, .62, .05, 71, rough=(.50, .58))
def t_rib():
    """рифление нижней панели двери: ряды продолговатых бугорков, ячейка 2,92 x 1,84 мм с бугорком в центре (снято с фото)"""
    n = 1024; W, H = 29.2, 29.44; x, y = grid(n); X, Y = x*W, (1-y)*H; h = np.zeros((n, n)); c, s = np.cos(np.radians(31)), np.sin(np.radians(31))
    for ox, oy in ((0, 0), (1.46, .92)):
        dx = (X-ox+1.46) % 2.92-1.46; dy = (Y-oy+.92) % 1.84-.92
        for ex in (-2.92, 0, 2.92):
            for ey in (-1.84, 0, 1.84): u = (dx-ex)*c+(dy-ey)*s; v = -(dx-ex)*s+(dy-ey)*c; h = np.maximum(h, np.clip(1-(np.abs(u)/.92)**3-(np.abs(v)/.42)**2, 0, 1)**.6)
    h = g(h, 1.1)+noise(n, 60, 81, 3)*.02; save('rib_n', nrm(h, .26, W)); orm('rib_orm', .62+.16*(1-h), 0., .45+.55*np.clip(h*1.3, 0, 1))
def t_knit():
    """потолок: мелкий трикотаж"""
    n = 1024; tile = 24.; x, y = grid(n); k = 24; u, v = x*k*2, y*k*1.5; off = (np.floor(v) % 2)*.5; a = np.abs(((u+off) % 1)-.5)*2; b = np.abs((v % 1)-.5)*2; h = np.sqrt(np.clip(1-a**2*.9, 0, 1))*np.sqrt(np.clip(1-b**2*.85, 0, 1)); h = g(h, 1.2)+noise(n, 180, 3, 2)*.10+noise(n, 10, 4, 3)*.08
    save('knit_n', nrm(h, .16, tile)); orm('knit_orm', .9+.06*(1-h), 0., .62+.38*np.clip(h, 0, 1)); save('knit_c', np.stack([.80+.2*np.clip(h, 0, 1)]*3, -1))
def fibres(n, seed, ln=11., wd=.8, k=8):
    """короткие волокна во всех направлениях: вытянутый шум под k углами, направление плавно меняется"""
    r = np.random.default_rng(seed); out = np.zeros((n, n)); y, x = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing='ij'); w = np.stack([noise(n, 14, seed+10+i, 2) for i in range(k)]); w = np.exp(w*.6); w /= w.sum(0)
    for i in range(k): t = np.pi*i/k; u, v = x*np.cos(t)+y*np.sin(t), -x*np.sin(t)+y*np.cos(t); f = np.exp(-2*np.pi**2*((u*ln)**2+(v*wd)**2)); q = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n)))*f).real; out += w[i]*q/q.std()
    return out/out.std()
def pile(name, tile, seed, depth, rows=0., spk=.16):
    n = 1024; h = fibres(n, seed)*.75+fibres(n, seed+1, 5., .7)*.45+noise(n, 60, seed+2, 3)*.35; x, y = grid(n)
    if rows: h = h+1.1*np.cos(2*np.pi*(y*rows+.10*noise(n, 5, seed+4, 2)))*(.8+.2*noise(n, 30, seed+5, 1))
    lo, hi = np.percentile(h, [2, 98]); d = np.clip((h-lo)/(hi-lo), 0, 1); r = np.random.default_rng(seed+6); f = g(r.normal(size=(n, n)), .9); f /= f.std(); save(name+'_n', nrm(h, depth, tile)); orm(name+'_orm', .93+.05*(1-d), 0., .55+.45*d); save(name+'_c', np.stack([(.62+.38*d)*(1+spk*f)*(1+.015*noise(n, 3, seed+7, 3))]*3, -1)*.92)
def punched(name, dep, dia, rough, dark):
    """тонкая перфорация пластика: отверстия dia мм шахматно, шаг 1,7 мм, плитка 13,6 мм"""
    n = 1024; tile = 13.6; x, y = grid(n); X, Y = x*tile, y*tile; p = 1.7; best = np.full((n, n), 9.); row = np.floor(Y/(p*.5))
    for dr in (-1, 0, 1, 2): R = row+dr; off = (R % 2)*.5; cx = (np.round(X/p-off)+off)*p; best = np.minimum(best, np.hypot(X-cx, Y-R*p*.5))
    q = 1/(1+np.exp((dia/2-best)/.045)); h = q+.015*noise(n, 40, 71, 3); save(name+'_n', nrm(h, dep, tile)); orm(name+'_orm', rough+.25*(1-q), 0., dark+(1-dark)*q); save(name+'_c', np.stack([dark+(1-dark)*q]*3, -1))
def t_hole(): punched('hole', .5, 1.02, .5, .03)
def t_dimple(): punched('dimple', .10, .62, .46, .62)
def t_carpet(): pile('carpet', 80., 6, .05)
def t_mat(): pile('mat', 72., 16, .045, rows=22)
def t_tetragon():
    """алюминий Tetragon: светлая сетка с утопленными четырёхугольными ячейками; размеры сняты с фото консоли (шаг 4,5 x 2,53 мм)"""
    n = 2048; W, H = 31.5, 30.36; x, y = grid(n); X, Y = x*W, (1-y)*H; a = np.array([4.5, -2.53/7]); b = np.array([0, 2.53]); C = np.array([(-3.05, -.55), (-1.35, .50), (2.15, 1.0), (.42, -.80)])  # ячейка, мм
    i = np.floor(X/a[0]); j = np.floor((Y-i*a[1])/b[1]); d = np.full((n, n), 9.)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1, 2):
            px = X-(i+di)*a[0]; py = Y-(i+di)*a[1]-(j+dj)*b[1]; e = np.full((n, n), 9.); ins = np.ones((n, n), bool)
            for k in range(4):
                p, q = C[k], C[(k+1) % 4]; ex, ey = q-p; t = np.clip(((px-p[0])*ex+(py-p[1])*ey)/(ex*ex+ey*ey), 0, 1); e = np.minimum(e, np.hypot(px-p[0]-t*ex, py-p[1]-t*ey)); ins &= (ex*(py-p[1])-ey*(px-p[0])) < 0
            d = np.minimum(d, np.where(ins, -e, e))
    d = d-.125; m = 1/(1+np.exp(-d/.035)); h = np.clip(.5+d/.36, 0, 1); h = g(h*h*(3-2*h), 1.5); br = nd.gaussian_filter1d(np.random.default_rng(8).normal(size=(n, n)), 40, axis=1, mode='wrap'); br /= br.std()
    save('tetragon_n', nrm(h*.22+br*.0006, 1., W)); orm('tetragon_orm', .27*m+.62*(1-m)+br*.012, .15+.85*m, .45+.55*m); col = m[..., None]*np.array([.66, .65, .625])+(1-m[..., None])*np.array([.016, .014, .0135]); save('tetragon_c', np.clip(col, 0, 1)**(1/2.2)*(1+br[..., None]*.012))
def t_brushed():
    n = 1024; r = np.random.default_rng(9); b = nd.gaussian_filter1d(r.normal(size=(n, n)), 90, axis=1, mode='wrap'); b = g(b, (0.7, 0)); b /= b.std(); save('brushed_n', nrm(b*.0022, 1., 50.)); orm('brushed_orm', .33+b*.035, 1., 1.)
def wood(name, seed, cols, stripe, n=2048, tile=240.):
    """тонкая полоса «Fineline»: вытянутый шум, годичные линии, поры"""
    x, y = grid(n); r = np.random.default_rng(seed); w = noise(n, 3, seed, 3)*.012+noise(n, 9, seed+1, 2)*.004; v = (y+w)*stripe; st = np.random.default_rng(seed+2).uniform(0, 1, stripe*4); i = np.floor(v*4).astype(int) % (stripe*4); a = st[i]; a = nd.gaussian_filter1d(a, 2.2, axis=0, mode='wrap'); f = nd.gaussian_filter1d(r.normal(size=(n, n)), 70, axis=1, mode='wrap'); f = f/f.std(); po = nd.gaussian_filter1d((r.uniform(size=(n, n)) > .9975).astype(float), 14, axis=1, mode='wrap'); po = np.clip(po/np.percentile(po, 99.6), 0, 1); t = np.clip(a*.85+f*.07+.05, 0, 1)[..., None]; c = np.array(cols[0])*(1-t)+np.array(cols[1])*t; c = c*(1-.55*po[..., None]); save(name+'_c', c); h = f*.004-po*.05+(a-.5)*.02; save(name+'_n', nrm(h, 1., tile)); orm(name+'_orm', .46+.14*po+.05*(1-a), 0., 1-.4*po)
def t_wood(): wood('fineline', 71, ((.105, .066, .044), (.33, .225, .15)), 46); wood('ash', 81, ((.030, .029, .030), (.105, .100, .098)), 30)
def t_belt():
    n = 512; tile = 12.; x, y = grid(n); u, v = x*8, y*12; s = ((u+v*.5) % 1); h = np.sqrt(np.clip(1-((s-.5)*2)**2, 0, 1))*(.8+.2*np.abs(np.sin(np.pi*v))); h = g(h, 1); save('belt_n', nrm(h, .22, tile)); orm('belt_orm', .7+.2*(1-h), 0., .5+.5*h)
def t_flake():
    """металлик: мелкие чешуйки в карте нормалей"""
    n = 1024; k = 420; a, b, i, m = cells(n, k, 91); r = np.random.default_rng(92); th = r.uniform(0, 2*np.pi, m); t = np.abs(r.normal(0, .16, m)); v = np.stack([np.cos(th)*np.sin(t), np.sin(th)*np.sin(t), np.cos(t)], -1)[i]; save('flake_n', (v*.5+.5).astype(np.float32))
T = {k[2:]: v for k, v in list(globals().items()) if k.startswith('t_')}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in sys.argv[2:] or T: T[k](); print(k, end=' ', flush=True)
