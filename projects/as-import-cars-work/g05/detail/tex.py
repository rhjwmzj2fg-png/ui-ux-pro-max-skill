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
    """потолок: плетение ромбами, 2,5 мм между узелками в ряду, соседний ряд через 1,25 мм со сдвигом (фото 3 и 10)"""
    n = 1024; tile = 25.; x, y = grid(n); X, Y = x*tile/2.5, y*tile/2.5; h = np.zeros((n, n))
    for ox, oy, s in ((0, 0, 1), (.5, .5, -1)):
        dx, dy = (X-ox+.5) % 1-.5, (Y-oy+.5) % 1-.5; c = np.cos(np.radians(32*s)); q = np.sin(np.radians(32*s)); u, v = dx*c+dy*q, -dx*q+dy*c; h = np.maximum(h, np.sqrt(np.clip(1-(np.abs(u)/.47)**2.2-(np.abs(v)/.34)**2.2, 0, 1))*(.9+.1*np.cos(v*60)))
    h = g(h, 1.6)+noise(n, 170, 3, 2)*.05+noise(n, 10, 4, 3)*.05; q = np.clip(h, 0, 1); save('knit_n', nrm(h, .30, tile)); orm('knit_orm', .9+.06*(1-q), 0., .45+.55*q); save('knit_c', np.stack([.70+.30*q]*3, -1))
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
def t_sheet(n=1024, p=1.8, dia=1.22):
    """листовая сталь в мелкое круглое отверстие: шаг 1,8 мм, ряды вдоль u; плитка 14,4 x 12,471 мм (8 x 8 рядов)"""
    tx, ty = 8*p, 4*p*3**.5; x, y = grid(n); X, Y = x*tx, (1-y)*ty; h_ = p*3**.5/2; row = np.floor(Y/h_); best = np.full((n, n), 9.)
    for dr in (-1, 0, 1, 2): R = row+dr; off = (R % 2)*.5; cx = (np.round(X/p-off)+off)*p; best = np.minimum(best, np.hypot(X-cx, Y-R*h_))
    q = 1/(1+np.exp((dia/2-best)/.022)); e = np.clip((best-dia/2)/.16, 0, 1); h = q*(.55+.45*np.sqrt(np.clip(1-(1-e)**2, 0, 1))); w = noise(n, 30, 77, 3)
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*n/tx/2*.45; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*n/ty/2*.45; v = np.stack([-dx, dy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); save('sheet_n', v*.5+.5); orm('sheet_orm', .90+(.30-.90)*q+.02*w*q, q, .12+.88*q); save('sheet_c', np.stack([.012+.988*q]*3, -1))
def t_hole(): punched('hole', .5, 1.02, .5, .03)
def t_dimple(): punched('dimple', .10, .62, .46, .62)
def t_prism(n=512, tile=8.):
    """микропризмы световода: ромбические пирамидки шагом 2 мм"""
    x, y = grid(n); a, b = (x+y)*4, (x-y)*4; q = lambda v: np.abs((v % 1)-.5)*2; h = .42*np.minimum(1-q(a), 1-q(b))*2; save('prism_n', nrm(g(h, 1.2), 1., tile)); orm('prism_orm', np.full((n, n), .10)); f = np.where(q(a) > q(b), np.where((a % 1) > .5, 1., .52), np.where((b % 1) > .5, .78, .34)); save('prism_c', np.stack([g(f, .8)]*3, -1))
def t_ticks(n=256, tile=6.):
    """частые вертикальные риски шагом 1,2 мм"""
    x, y = grid(n); h = .16*np.cos(2*np.pi*x*5); save('ticks_n', nrm(h, 1., tile)); orm('ticks_orm', np.full((n, n), .16))
def t_pillow(n=512, tile=9.2):
    """оптика окна фонаря: мелкие подушечки 2,3 x 1,3 мм"""
    x, y = grid(n); h = .34*np.sqrt(np.abs(np.sin(np.pi*x*4)))+.20*np.sqrt(np.abs(np.sin(np.pi*y*7))); save('pillow_n', nrm(g(h, 1.0), 1., tile)); orm('pillow_orm', np.full((n, n), .16))
def t_reflex(n=512):
    """катафот: уголковые отражатели шагом 1,3 мм (плитка 5,2 x 4,5 мм), у каждой ячейки три грани разной яркости"""
    x, y = grid(n); X, Y = x*4, y*4; best = np.full((n, n), 9.); F = np.zeros((n, n)); H = np.zeros((n, n))
    for ox, oy in ((0., 0.), (.5, 1.)):
        dx = (X-ox-np.round(X-ox))*1.3; dy = (Y-oy-2*np.round((Y-oy)/2))*1.126; d = np.hypot(dx, dy); k = d < best; w = ((np.arctan2(dy, dx)+np.pi/2) % (2*np.pi))/(2*np.pi/3); F = np.where(k, np.choose(w.astype(int) % 3, [1., .62, .80]), F); H = np.where(k, .42*(1-d/.75), H); best = np.minimum(best, d)
    F = F*np.where(best > .62, .55, 1.); save('reflex_n', nrm(g(H, 1.5), 1., 5.2)); orm('reflex_orm', np.full((n, n), .16)); save('reflex_c', np.stack([g(F, 1.)]*3, -1))
def t_glow(n=256):
    """свечение световода поперёк: край тёмно-красный, сердцевина оранжево-красная"""
    t = np.linspace(1, 0, n)[:, None]*np.ones((1, 8)); q = np.array([0, .12, .3, .55, .8, 1.]); C = np.array([(.03, 0, .001), (.16, 0, .004), (.42, .003, .014), (.74, .012, .028), (.96, .045, .042), (1., .08, .048)]); c = np.stack([np.interp(t, q, C[:, i]) for i in range(3)], -1); save('glow_c', np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4)-.055))
def t_lathe(n=1024, tile=12.):
    """точёный металл: тонкие риски резца вдоль u, шаг подачи .25 мм"""
    x, y = grid(n); r = np.random.default_rng(311); k = 48; a = r.uniform(.6, 1.2, k); i = (y*k).astype(int) % k; h = a[i]*(1-(((y*k) % 1)*2-1)**2); q = np.fft.rfft(r.normal(0, 1, n)); q *= np.exp(-(np.arange(len(q))/150.)**2); w = np.fft.irfft(q, n); w /= w.std(); h = h*.0016+(w[(y*n).astype(int) % n])*.0007; save('lathe_n', nrm(h, 1., tile)); orm('lathe_orm', np.clip(.80+.10*w[(y*n).astype(int) % n], .5, 1))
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
def t_lamp():
    """плафон: поперёк ребра x (канавка, светлая линия, золотистая грань), по y от дальнего угла к лампочке. lamp_c = пластик выключенной лампы, lamp_e = свечение"""
    x, y = grid(512); y = 1-y; f = lambda a, b, t: np.clip((t-a)/(b-a), 0, 1)**2*(3-2*np.clip((t-a)/(b-a), 0, 1)); c = lambda *v: np.array(v, float)+0*x[..., None]; mix = lambda p, q, w: p+(q-p)*w[..., None]
    k = f(.02, .13, x)*(1-f(.84, .97, x)); save('lamp_c', np.clip(mix(c(.16, .13, .09), c(.44, .40, .34), k), 0, 1).astype(np.float32))
    wave = lambda n, p: .5+.5*np.sin(2*np.pi*(y*n+p)); l1 = np.exp(-((x-.26-.03*wave(3, .1))/.055)**2)*(.55+.45*wave(4.3, .2)); l2 = np.exp(-((x-.62)/.06)**2)*(.15+.6*wave(6.1, .6)**2)
    side = mix(c(.60, .45, .14), c(.93, .79, .36), .35+.65*y)*(1-.38*f(.45, .85, x))[..., None]; E = mix(mix(c(.16, .08, .02), c(.36, .20, .06), y), side, k); E = mix(E, c(1., .97, .74), np.clip((l1+l2)*k*(.5+.5*y), 0, 1)); save('lamp_e', np.clip(E, 0, 1).astype(np.float32))
def t_label():
    """наклейка AIRBAG на козырьке пассажира: рисуется с нуля, 1024 x 836"""
    from PIL import Image, ImageDraw, ImageFont
    k = 3; W, H = 1024*k, 836*k; im = Image.new('RGB', (W, H), '#f2f2ee'); d = ImageDraw.Draw(im); q = lambda *v: [x*k for x in v]; ln = lambda P, w, c='#1b1b1b': d.line([(x*k, y*k) for x, y in P], fill=c, width=int(w*k), joint='curve'); el = lambda x, y, a, b, w, c='#1b1b1b': d.ellipse(q(x-a, y-b, x+a, y+b), outline=c, width=int(w*k))
    d.rectangle(q(0, 0, 1024, 188), fill='#f0d62a'); d.polygon(q(120, 160, 290, 160, 205, 24), fill='#1b1b1b'); d.polygon(q(196, 64, 214, 64, 209, 120, 201, 120), fill='#f0d62a'); d.ellipse(q(197, 128, 213, 144), fill='#f0d62a')
    f = None
    for n in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(n): f = ImageFont.truetype(n, 128*k); break
    f = f or ImageFont.load_default(128*k); t = Image.new('L', (W, 188*k), 0); ImageDraw.Draw(t).text((370*k, 94*k), 'AIRBAG', font=f, fill=255, anchor='lm'); im.paste(Image.new('RGB', t.size, '#1b1b1b'), (0, 0), t)
    ln([(0, 188), (1024, 188)], 5); ln([(0, 668), (1024, 668)], 5); ln([(500, 188), (500, 668)], 5); el(250, 430, 212, 212, 40, '#c62a2a'); ln([(108, 280), (392, 580)], 38, '#c62a2a')
    ln([(150, 330), (120, 520), (300, 520), (330, 470)], 11); ln([(140, 520), (150, 560), (310, 560)], 11); ln([(200, 480), (260, 430), (330, 440)], 14); d.ellipse(q(176, 396, 226, 446), fill='#1b1b1b'); el(376, 400, 46, 70, 10)
    ln([(590, 250), (560, 330), (580, 560), (760, 600), (800, 560)], 12); el(620, 260, 44, 52, 10); ln([(600, 330), (640, 440), (780, 460), (800, 540)], 12); ln([(660, 340), (760, 300)], 12); d.polygon(q(700, 330, 780, 300, 770, 330, 860, 320, 800, 370, 850, 400, 770, 390, 730, 420, 740, 370), fill='#c62a2a'); el(930, 410, 60, 96, 12); ln([(880, 540), (980, 560)], 16)
    ln([(150, 800), (170, 710), (290, 700), (330, 730), (210, 740), (200, 800), (150, 800)], 9); ln([(560, 800), (580, 700), (680, 712), (780, 700), (800, 800), (680, 812), (560, 800)], 9); ln([(680, 712), (680, 812)], 7); im.resize((1024, 836), Image.LANCZOS).save(f'{OUT}/label_c.png')
T = {k[2:]: v for k, v in list(globals().items()) if k.startswith('t_')}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in sys.argv[2:] or T: T[k](); print(k, end=' ', flush=True)
