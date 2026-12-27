# Передние кресла: форма BMW, швы, строчка, перфорация и простёжка по фото. Строится правое кресло, левое = отражение.
import numpy as np, lib as L, geo, uph
m = .001; Y0 = .400; TAKES = tuple(range(954, 986)); DEPS = ('uph', 'geo')
# линии швов на внешней половине (y > 0,4), сняты с канавок сетки BMW
YOKE = [(1.8776, .5143, 1.2573), (1.8906, .5210, 1.2770), (1.8894, .5360, 1.2840), (1.8850, .5532, 1.2806), (1.8726, .5672, 1.2690), (1.8538, .5816, 1.2470), (1.8325, .5940, 1.2179), (1.8110, .6037, 1.1886), (1.7907, .6106, 1.1585), (1.7744, .6131, 1.1327), (1.7605, .6078, 1.1068), (1.7551, .5972, 1.0854), (1.7523, .5821, 1.0627), (1.7507, .5655, 1.0378), (1.7483, .5519, 1.0118), (1.7457, .5385, .9894), (1.7399, .5308, .9650), (1.7312, .5297, .9389), (1.7122, .5268, .8964), (1.6914, .5271, .8522), (1.6725, .5232, .8068), (1.6590, .5150, .7637), (1.6521, .5105, .7264), (1.6539, .5107, .6880)]
EDGE = [(1.7667, .6460, 1.0668), (1.7491, .6183, 1.0560), (1.7492, .6033, 1.0310), (1.7480, .5853, 1.0074), (1.7460, .5738, .9882), (1.7415, .5623, .9644), (1.7345, .5600, .9319), (1.7125, .5575, .8918), (1.6908, .5543, .8469), (1.6764, .5483, .7975), (1.6626, .5421, .7571), (1.6528, .5377, .7284), (1.6546, .5270, .6972)]
BOL = [(1.7471, .5834, 1.0037), (1.7231, .5866, .9891), (1.6970, .5884, .9706), (1.6685, .5934, .9509), (1.6408, .5978, .9294), (1.6202, .5989, .9031), (1.6107, .5960, .8741), (1.6049, .5948, .8384), (1.6057, .5909, .7898), (1.6130, .5868, .7502), (1.6213, .5785, .7080), (1.6330, .5731, .6699)]
STRIP = [(1.7624, .4453, .9852), (1.7360, .4431, .9331), (1.7126, .4414, .8875), (1.6877, .4382, .8377), (1.6680, .4371, .7743), (1.6587, .4357, .7377), (1.6568, .4336, .6813)]
OUT = [(1.9078, .6238, 1.1442), (1.8278, .6506, 1.1077), (1.7727, .6486, 1.0716), (1.7252, .6462, 1.0320), (1.7020, .6469, 1.0077), (1.6813, .6472, .9871), (1.6624, .6472, .9692), (1.6445, .6476, .9501), (1.6250, .6474, .9295), (1.6066, .6472, .9066), (1.5959, .6469, .8770), (1.5890, .6442, .8432), (1.5958, .6446, .7940), (1.6038, .6420, .7339), (1.6141, .6320, .6917)]
OUT2 = [(1.8661, .6450, 1.0858), (1.8249, .6547, 1.0640), (1.7923, .6597, 1.0208), (1.7565, .6612, .9871), (1.7244, .6624, .9469), (1.6950, .6640, .9142), (1.6752, .6646, .8798), (1.6675, .6631, .8373), (1.6600, .6626, .7960), (1.6688, .6580, .7598), (1.6788, .6531, .7397)]
SHOULD = [(1.9588, .5642, 1.2864), (1.9084, .6169, 1.2414), (1.8646, .6341, 1.2015), (1.8277, .6434, 1.1631), (1.7960, .6495, 1.1221), (1.7678, .6500, 1.0852), (1.7553, .6277, 1.0562)]
K_BOL = [(1.6656, .5724, .6547), (1.6130, .5813, .6698), (1.5532, .5945, .6887), (1.4962, .6057, .7116), (1.4451, .6099, .7350), (1.4078, .6119, .7564), (1.3864, .6104, .7647), (1.3646, .6054, .7724), (1.3425, .5898, .7668), (1.3252, .5764, .7586), (1.3102, .5633, .7452)]
K_PAN = [(1.6383, .5063, .6371), (1.5801, .5134, .6608), (1.5184, .5162, .6821), (1.4539, .5231, .7050), (1.4004, .5170, .7225), (1.3541, .5187, .7375), (1.3269, .5229, .7411)]
K_STRIP = [(1.6422, .4345, .6359), (1.5325, .4350, .6746), (1.4461, .4354, .7042), (1.3777, .4358, .7271), (1.3231, .4360, .7401)]
K_EDGE = [(1.6363, .5244, .6390), (1.6047, .5367, .6489), (1.5557, .5428, .6654), (1.4864, .5488, .6880), (1.4221, .5539, .7094), (1.3736, .5561, .7254), (1.3214, .5587, .7372)]
K_OUT = [(1.6138, .6342, .6805), (1.5545, .6422, .6950), (1.4854, .6419, .7235), (1.4306, .6407, .7541), (1.3850, .6403, .7827), (1.3530, .6389, .7980), (1.3264, .6370, .8012), (1.2941, .6395, .7938), (1.2533, .6345, .7777), (1.2300, .6268, .7692), (1.2125, .6212, .7595), (1.2035, .6184, .7505), (1.1972, .6168, .7400), (1.1935, .6158, .7250), (1.1912, .6150, .7050), (1.1898, .6146, .6850), (1.1905, .6142, .6690)]   # перед торцом валика шов уходит вниз, как на фото 8
PLAIN = [(1.2240, .6035, .7672), (1.2110, .6020, .7588), (1.2015, .6010, .7500), (1.1950, .6005, .7400), (1.1893, .6010, .7270), (1.1868, .6015, .7130), (1.1856, .6020, .7000)]   # гладкая вставка поверх складки BMW, которая сворачивала к подушке
K_REAR = [(1.6300, .1700, .6750), (1.6420, .2400, .6420), (1.6440, .3000, .6360), (1.6445, .4000, .6345), (1.6440, .5000, .6360), (1.6420, .5600, .6420), (1.6300, .6300, .6750)]
def drop(D):
    """кожа у тоннеля продолжена от края подушки BMW вниз и уходит за пластиковую накладку"""
    P, N, _ = L.borders(D, 1e-5)[0]; j = np.nonzero((P[:, 1] < .176) & (P[:, 0] > 1.204) & (P[:, 0] < 1.612))[0]; g = max(np.split(j, np.nonzero(np.diff(j) > 1)[0]+1), key=len); k = g[0]
    while P[k, 2] > .6625 and g[0]-k < 60: k -= 1
    edge = L.resample(np.vstack([P[k:g[0]+1][::-1], [[1.2005, .1835, .648]]]), .0005); P, N = P[g], N[g]
    zr = np.interp(P[:, 0], [1.20, 1.22, 1.26, 1.30, 1.36, 1.42, 1.50, 1.56, 1.60, 1.66], [.655, .676, .686, .685, .677, .667, .651, .641, .655, .660]); B = np.c_[P[:, 0], np.full(len(P), .167), np.minimum(zr, P[:, 2]-.012)]; q = np.exp(-((P[:, :1]-P[:, 0].min())/.016)**2); B = B*(1-q)+np.array([1.1995, .1850, .650])*q   # у переднего угла кожа сходится с передней стенкой BMW
    s = np.linspace(0, 1, 13)[None, :, None]; X = P[:, None]*(1-s)+B[:, None]*s; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.arange(0, l[-1], .002); y = np.interp(l, u, uph.gf(np.interp(u, l, P[:, 1]), 14)); w = np.clip(s[..., 0]*3.2, 0, 1); w = w*w*(3-2*w); w = w*(1-q); y = P[:, 1:2]*(1-w)+y[:, None]*w; X[..., 1] = y+(B[:, 1:2]-y)*s[..., 0]**2; X = X+q[:, None]*(edge[np.linspace(0, len(edge)-1, X.shape[1]).astype(int)]-X[0])[None]; n = L.unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1))); n *= np.sign(-n[..., 1:2]); w = np.clip(s*4, 0, 1); n = L.unit(N[:, None]*(1-w)+uph.gf(n, 4, axis=0)*w); X = np.concatenate([X[:1]+[.0009, .0032, 0], X]); n = np.concatenate([n[:1], n])   # заход под переднюю стенку
    f = lambda Y: np.stack([np.stack([Y[:-1, :-1], Y[1:, :-1], Y[1:, 1:]], 2), np.stack([Y[:-1, :-1], Y[1:, 1:], Y[:-1, 1:]], 2)], 2).reshape(-1, 3, 3); E = L.fixwind(dict(P=f(X), N=f(n), uv=None)); return dict(P=np.concatenate([D['P'], E['P']]), N=np.concatenate([D['N'], E['N']]))
def settle(c, name, base, r=.008):
    """концы гладкой вставки ложатся точно на кожу вокруг неё, без ступеньки"""
    for k, q in enumerate(c.S):
        if not q['name'].startswith(name): continue
        i = np.nonzero(np.isin(c.T, (2*k+1, 2*k+2)))[0]; X, N = c.P[i].reshape(-1, 3), c.N[i].reshape(-1, 3); own = uph.cKDTree(np.concatenate([h['X'].reshape(-1, 3) for h in q['half']])).query(X)[0] < 2e-6; w = np.zeros(len(X))
        for e, t in ((q['C'][0], q['T'][0]), (q['C'][-1], -q['T'][-1])): w = np.maximum(w, 1-st((X-e)@t, .001, r))
        j = np.nonzero(own & (w > 0))[0]; Y, M = base.near(X[j]); g = w[j][:, None]; X[j] = X[j]*(1-g)+Y*g; N[j] = L.unit(N[j]*(1-g)+M*g); c.P[i] = X.reshape(-1, 3, 3); c.N[i] = N.reshape(-1, 3, 3)
def cushion(car, O, ic, obj='Seat_FR'):
    A = uph.skirt(drop(car.smooth(972, k=4)), lambda p: (p[:, 0] < 1.345) & (p[:, 0] > 1.19) & (p[:, 1] > .2105) & (p[:, 1] < .595) & (p[:, 2] > .7285), r=5., tail=14.); B = uph.skirt(car.smooth(979, k=6), lambda p: (p[:, 2] > .727) & ((np.abs(p[:, 1]-Y0) < .1855) | (p[:, 0] > 1.193)), r=8., tail=16.)
    c = uph.Cloth(A, B); s2 = lambda n, P, **k: c.seam2(n, P, Y0, **k)
    c.seam('rear', K_REAR, left='fold', right='fold', w=8, dep=2.5, rows=[], snap=0); s2('strip', K_STRIP, left='fold', right='fold', w=9, dep=4.0, rows=[], ext=(4, 12)); s2('pan', K_PAN, left='roll', right='row', ext=(4, 12)); s2('bol', K_BOL, left='roll', right='row', ext=(0, 6)); s2('plain', PLAIN, w=10.5, dep=0, rows=[], snap=0, tip=(3, 3)); settle(c, 'plain', L.Skin(A)); s2('out', K_OUT); s2('edge', K_EDGE, left='fold', right='fold', w=10, dep=3.0, rows=[], ext=(4, 10))
    p = lambda x, y, z: [((x, Y0+q*y, z), 'leather_perf', (0, 1, 0)) for q in (1, -1)]
    lids = [L.slab(np.array([(1.205, a), (1.262, a), (1.262, b), (1.205, b)]), .753, .752, 0, 1) for a, b in ((.200, .238), (.562, .600))]   # щели по бокам подколенной части: подкладка идёт под ними без зубцов
    c.finish(O, obj, p(1.45, .078, .705)+p(1.47, .173, .712)+[((1.24, .40, .757), 'leather_perf', (0, 1, 0)), ((1.45, .40, .70), 'leather_perf', (0, 1, 0))]); c.strip(O, obj, (1.45, .40, .70), 'strip+', 'strip-', v0=20); c.emit(O, obj); c.threads(O, obj); O.add(obj, 'leather', uph.liner((A, B, *lids), (1.2165, 1.352), (.206, .594), deep=15.)); return c
FOLD = [(1.9078, .6238, 1.1442), (1.8678, .6400, 1.1262), (1.8278, .6500, 1.1077), (1.7900, .6512, 1.0830)]+EDGE+[(1.6550, .5080, .6864), (1.6535, .4680, .6855), (1.6550, .4349, .6820), (1.6570, .4000, .6775)]
st = lambda x, a, b: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a), 0, 1))
CREST = [(1.9700, .5450, 1.2872), (1.9745, .5350, 1.2855), (1.9772, .5250, 1.2805), (1.9783, .5150, 1.2690), (1.9782, .5050, 1.2612), (1.9778, .4950, 1.2602), (1.9775, .4800, 1.2592), (1.9780, .4600, 1.2588), (1.9785, .4300, 1.2575), (1.9790, .4000, 1.2572)]      # шов плеча продолжен по всей верхней кромке до оси: по рельефу BMW и по фото 10
TOP = [(1.9040, .5080, 1.2620), (1.9020, .4950, 1.2590), (1.9000, .4700, 1.2525), (1.8985, .4400, 1.2505), (1.8980, .4000, 1.2495)]      # стёжка кончается перед стойками подголовника, дальше гладкая кожа (фото 8 и 9)
def crest(c):
    """шов по верхней кромке спинки от плеча до плеча, сплошной двойной строчкой"""
    C, mir = c.mid(SHOULD, Y0); C = L.resample(L.spline(np.vstack([C[::-1][:-3:6], np.array(CREST)]), 400), .0025); C = uph.smooth(C, 2., .0025); C[-1, 1] = Y0; c.seam('should', np.vstack([C, mir(C)[::-1][1:]]), snap=0, ext=(4, 4), isl=(0, 1))
def level(car):
    """спинка: ступень BMW на ленте у бокового валика убрана в самой сетке (верхняя часть ленты плавно сходит на высоту нижней)"""
    D = car.raw(970); P, N = D['P'].copy(), D['N'].copy(); a = np.array([1.7298, .5575, .9292]); na = L.unit(np.array([-.86, .32, .39]))
    for sg in (1, -1):
        f = lambda v: np.array([v[0], Y0+sg*(v[1]-Y0), v[2]])
        for v in ((1.7319, .5509, .9333), (1.7345, .5600, .9319), (1.7346, .5600, .9322)):
            k = np.linalg.norm(P-f(v), axis=-1) < 1.5e-4; out = k & (N@(na*[1, sg, 1]) > .2); P[k] = f(a); N[out] = na*[1, sg, 1]
    return geo.tess(geo.mend(dict(D, P=P, N=N), soft=19.), 4)
def brim(D):
    """край кожи у пластиковой оболочки по порядку через 4 мм: точки, нормали, направление от кожи под пластик"""
    B = sorted((q[:2] for q in L.borders(D, 1e-5)), key=lambda q: -len(q[0])); P, N = B.pop(0); hit = lambda a, b: np.linalg.norm(a-b) < 2e-4
    for Q, M in B[:12]:      # у BMW край местами разорван на куски
        for Q, M in ((Q, M), (Q[::-1], M[::-1])):
            if hit(P[-1], Q[0]): P, N = np.vstack([P, Q[1:]]), np.vstack([N, M[1:]]); break
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, l[-1], int(l[-1]/.004)); f = lambda X: np.stack([np.interp(t, l, X[:, i]) for i in range(3)], 1); P, N = f(P), L.unit(f(N))
    k = (P[:, 0] > 1.815) & (P[:, 2] > 1.02); j = np.nonzero(~k)[0][0]; P, N, k = np.roll(P, -j, 0), np.roll(N, -j, 0), np.roll(k, -j); i = np.nonzero(k)[0]; g = max(np.split(i, np.nonzero(np.diff(i) > 1)[0]+1), key=len)
    p, n = P[g], L.unit(uph.gf(N[g], 3, axis=0)); e = np.cross(L.tangents(uph.gf(p, 2, axis=0, mode='nearest'), False), n); e *= -np.sign(((p-np.array([1.80, Y0, 1.02]))*[0, 1, 1]*e).sum(1).mean()); e = L.unit(uph.gf(L.unit(e), 3, axis=0)); return p, n, L.unit(e-n*(e*n).sum(1)[:, None]), N[g]
def lap(D, p, n, e, N, t, R=.065, closed=False):
    """к краю сетки приставлена полоса: уходит в сторону e на расстояния t и загибается внутрь по радиусу R"""
    t = np.array(t); X, Y = np.stack([p+e*x-n*(x*x/(2*R)) for x in t], 1), np.stack([L.unit(n+e*(x/R)) for x in t], 1); Y[:, 0] = N
    if closed: X, Y = np.concatenate([X, X[:1]]), np.concatenate([Y, Y[:1]])
    f = lambda Z: np.stack([np.stack([Z[:-1, :-1], Z[1:, :-1], Z[1:, 1:]], 2), np.stack([Z[:-1, :-1], Z[1:, 1:], Z[:-1, 1:]], 2)], 2).reshape(-1, 3, 3); E = L.fixwind(dict(P=f(X), N=f(Y), uv=None)); return {k: np.concatenate([D[k], E[k]]) for k in ('P', 'N')}
def hem(D):
    """край продолжен под пластик с лёгким подворотом: швы уходят за него, а не обрываются"""
    p, n, e, N = brim(D); return lap(D, p, n, e, N, [0, .002, .0045, .0075, .011, .016, .022, .028])
def tuck(D):
    """стёганая вставка продолжена под боковины: между ними нет чёрной щели"""
    P, N, cl = max(L.borders(D, 1e-5), key=lambda q: len(q[0])); g = lambda X, s=3: uph.gf(X, s, axis=0, mode='wrap'); n = L.unit(g(N)); e = L.unit(g(np.cross(L.tangents(P, True), n))); e *= np.sign(((P-P.mean(0))*e).sum(1).mean()); q, _ = L.Skin(D).near(P-e*.012); e = L.unit(g(L.unit(P-q))); n = L.unit(n-e*(n*e).sum(1)[:, None]); return lap(D, P, n, e, N, [0, .0015, .0035, .006, .009], R=.05, closed=True)
def part(c):
    """под боковинами вставка разрезана по линии поперечного шва: стёганая часть и гладкий верх — разные участки"""
    X = c.P.mean(1); k = ~((c.T == 0) & (c.isl == 1) & (np.abs(X[:, 0]-TOP[0][0]) < .012) & (np.abs(X[:, 1]-Y0) > .109) & (X[:, 2] > 1.2)); c.P, c.N, c.T, c.isl = c.P[k], c.N[k], c.T[k], c.isl[k]
def apart(c):
    """вставка и боковины остаются разными кусками кожи там, где общий шов свёл их вершины в одну точку"""
    k = c.T == 0; b = np.nonzero(k & (c.isl == 1))[0]; X = c.P[b]; d = uph.cKDTree(c.P[k & (c.isl == 0)].reshape(-1, 3)).query(X.reshape(-1, 3))[0].reshape(-1, 3) < 3e-5; g = X.mean(1, keepdims=True)-X; c.P[b] = X+g/np.maximum(np.linalg.norm(g, axis=2, keepdims=True), 1e-9)*(d*4e-5)[..., None]
def soften(c, lo, hi):
    """в коробке lo..hi (второй размер = расстояние от оси кресла) нормали BMW усреднены: пропадают изломы на гладкой коже"""
    X = c.P.mean(1); X[:, 1] = np.abs(X[:, 1]-Y0); lo, hi = np.array(lo), np.array(hi); i = np.nonzero((c.T == 0) & (X > lo-.03).all(1) & (X < hi+.03).all(1))[0]; w, V = geo.weld(c.P[i], 1e-5); a = np.linalg.norm(np.cross(c.P[i][:, 1]-c.P[i][:, 0], c.P[i][:, 2]-c.P[i][:, 0]), axis=1); S = np.zeros((len(V), 3)); np.add.at(S, w.ravel(), (c.N[i]*a[:, None, None]).reshape(-1, 3)); Y = c.P[i].copy(); Y[..., 1] = np.abs(Y[..., 1]-Y0); g = st(np.minimum(Y-lo, hi-Y).min(2), 0, .012)[..., None]; c.N[i] = L.unit(c.N[i]*(1-g)+L.unit(S[w])*g)
def flare(C):
    """недалеко от концов складки полоса замены шире сверху: она накрывает стык с лентой вдоль оболочки"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; s = np.minimum(s, s[-1]-s); k = 1+.5*(1-st(s, .040, .070)); return k, np.ones(len(s))
def under(P, rim, up, lean):
    """у оболочки линия шва плавно поворачивает и уходит под неё: up = на сколько выше начала шва она пересекает край кожи, lean = наклон вдоль края"""
    p, n, e, _ = rim; i = np.linalg.norm(p-np.array(P[0]), axis=1).argmin()-int(up/.004); t = L.unit(p[i-2]-p[i+2]); d = L.unit(e[i]+t*lean); return [tuple(p[i]+d*w-n[i]*(w*w/.13)) for w in (.020, .010, 0)]+list(P)
def ribbon(c, A, cross):
    """полоса вдоль оболочки натянута заново: у BMW там грани и излом; у швов cross лента прерывается"""
    p, n, e, _ = brim(A); sk = L.Skin(A); q, _ = sk.near(p-e*.0115); X = np.array([v for c_ in cross for v in (c_, c_*[1, -1, 1]+[0, 2*Y0, 0])]); d = np.sort(np.linalg.norm(p[:, None]-X[None], axis=2).argmin(0))
    for i, j in zip(d[:-1]+4, d[1:]-3):      # ниже шва с двойной строчкой край BMW ровный
        if j-i > 5: c.seam('hem', q[i:j], w=10., dep=0, rows=[], snap=0, hs=14., tip=(3, 3))
    settle(c, 'hem', sk, .012)
def within(D, S, gap=.002):
    """оставить от подкладки только то, что лежит за кожей спинки: у задней кромки она прорезала кожу наружу"""
    sk = [L.Skin(s) for s in S]; far = lambda p: min((h[0]-p[0] for s in sk if (h := s.ray(p, (1., 0, 0))[0]) is not None), default=-1.); V, i = np.unique(np.round(D['P'].reshape(-1, 3), 6), axis=0, return_inverse=True); k = (np.array([far(p) for p in V]) > gap)[i].reshape(-1, 3).all(1); return {n: v[k] for n, v in D.items() if v is not None}
def back(car, O, ic, obj='Seat_FR'):
    A0 = level(car); A, B = hem(A0), tuck(car.smooth(978, k=6)); c = uph.Cloth(A, B); soften(c, (1.800, .200, 1.020), (1.920, .275, 1.160)); R = brim(A0); F_, O_ = under(FOLD, R, .028, .7), under(OUT2, R, .012, .5); ribbon(c, A0, [np.array(q[2]) for q in (F_, O_)]); s2 = lambda n, P, **k: c.seam2(n, P, Y0, **k)
    s2('strip', STRIP, left='fold', right='fold', w=9, dep=4.0, rows=[], ext=(8, 6)); s2('bol', BOL, left='roll', right='row', ext=(6, 45)); s2('out2', O_, ext=(0, 45)); s2('out', OUT[2:], ext=(6, 45), wl=12., wr=13., snap=5.); crest(c); apart(c); c.loop2('top', TOP, Y0, left='row', right='roll', ext=(12, 0), isl=1, snap=0); part(c); s2('yoke', YOKE, left='roll', right='row', ext=(14, 6), wl=14., tip=(9, 0)); c.loop2('fold', F_, Y0, left='fold', right='fold', w=9, dep=3.2, rows=[], ext=(0, 0), wide=flare)
    p = lambda x, y, z: [((x, Y0+q*y, z), 'leather_perf', (0, 1, 0)) for q in (1, -1)]
    c.finish(O, obj, p(1.70, .083, .88)+p(1.63, .180, .87)+[((1.70, .40, .87), 'leather_perf', (0, 1, 0)), ((1.85, .40, 1.12), 'leather_perf', (0, 1, 0))]); c.info(); c.strip(O, obj, (1.70, .40, .87), 'strip+', 'strip-', v0=10); c.field(O, obj, (1.86, .40, 1.15)); c.emit(O, obj); c.threads(O, obj); [O.add(obj, 'leather', within(uph.liner((A, B), (1.862, 1.986), (min(Y0+q*.085, Y0+q*.200), max(Y0+q*.085, Y0+q*.200)), deep=5., low=4), (A, B))) for q in (1, -1)]; return c
H1 = [(1.8749, .5097, 1.2777), (1.9094, .5087, 1.2842), (1.9480, .5049, 1.2957), (1.9723, .5004, 1.3050), (1.9818, .4967, 1.3112), (1.9833, .4922, 1.3256), (1.9811, .4879, 1.3452), (1.9758, .4837, 1.3673), (1.9651, .4763, 1.3943), (1.9532, .4673, 1.4218), (1.9442, .4587, 1.4384), (1.9421, .4501, 1.4453), (1.9431, .4352, 1.4477), (1.9433, .4152, 1.4482), (1.9433, .4000, 1.4484)]
H2 = [(1.8970, .4000, 1.4670), (1.8968, .4300, 1.4668), (1.8935, .4540, 1.4645), (1.8599, .4738, 1.4509), (1.8420, .4841, 1.4294), (1.8334, .4904, 1.4077), (1.8286, .4960, 1.3858), (1.8290, .5006, 1.3630), (1.8342, .5060, 1.3392), (1.8473, .5097, 1.3097), (1.8630, .5110, 1.2840), (1.8840, .5010, 1.2680), (1.9020, .4720, 1.2660), (1.9135, .4360, 1.2665), (1.9140, .4000, 1.2659)]
H3 = [(1.8755, .4510, 1.4666), (1.8561, .4553, 1.4577), (1.8376, .4587, 1.4471), (1.8275, .4593, 1.4362), (1.8181, .4629, 1.4185), (1.8129, .4676, 1.3963), (1.8110, .4709, 1.3736), (1.8084, .4742, 1.3569), (1.8103, .4779, 1.3394), (1.8151, .4807, 1.3209), (1.8234, .4836, 1.3011), (1.8390, .4820, 1.2760), (1.8480, .4600, 1.2660), (1.8510, .4300, 1.2645), (1.8515, .4000, 1.2643)]
RAISE = np.array([.010, 0, .038]); POST = .080   # подголовник поднят на 39 мм, как на снимках; стойки в 80 мм от оси
def posts(O, obj, x=1.944, y0=Y0):
    """накладка снизу подголовника, прорези и хромированные стойки"""
    f = L.F((x, y0, 1.2752), (0, 1, 0), (1, 0, .30)); mm = lambda D: dict(P=D['P']*m, N=D['N'], uv=D['uv']*m); hs = [L.rect(20, 40, 9.9, (sy*POST*1e3, -3)) for sy in (-1, 1)]
    O.add(obj, 'plastic', L.put(mm(L.slab(L.rect(190, 56, 21, (0, 0), 10), 1.2, -8, .8, holes=hs, back=True)), f)); O.add(obj, 'black', L.put(mm(L.slab(L.rect(184, 50, 15), -5, -7, .3)), f))
    d = L.unit(np.array([-.30, 0, -1.])); 
    for sy in (-1, 1):
        a = np.array([x, y0+sy*POST, 1.2752]); q = np.linspace(-.012, .115, 14)[:, None]; P = a+d*q+np.array([1, 0, 0])*(.10*np.clip(q-.02, 0, None)**1.0*.25); O.add(obj, 'chrome', L.sweep(P, L.circle(1., 28)*[.0062, .0074], (0, 1, 0), closed=False, caps=True))
def head(car, O, ic, obj='Headrest_FR'):
    c = uph.Cloth(geo.tess(uph.plug(geo.mend(car.raw(971), soft=19.), (1.855, 1.930, .46, .53, 1.300, 1.395), (1.855, 1.930, .27, .34, 1.300, 1.395)), 4)); c.loop2('h1', H1, Y0, ext=(0, 0)); c.loop2('h3', H3, Y0, left='roll', right='row', ext=(6, 6), pitch=5.2, wr=14.); c.ring2('h2', H2, Y0, rms=2.2, left='fold', right='fold', w=12, wr=18., dep=8., rows=[], snap=9.)
    c.finish(O, obj, []); c.info(); c.field(O, obj, (1.812, .40, 1.37), Q=uph.Pleat(), mat='leather', fade=4.); c.emit(O, obj); c.threads(O, obj)
    posts(O, obj); return c
# --- задняя оболочка: край BMW, середина с аркой, стыком и карманом по фото заднего ряда
SH_Z = [.690, .72, .75, .78, .81, .84, .87, .90, .93, .96, .99, 1.02, 1.05, 1.08, 1.11, 1.14]; SH_X = [1.788, 1.794, 1.800, 1.806, 1.811, 1.817, 1.823, 1.830, 1.840, 1.854, 1.868, 1.882, 1.900, 1.923, 1.945, 1.960]
def rrect(x0, x1, y0, y1, rb, rt, n=14):
    q = lambda cx, cy, r, a: np.c_[cx+r*np.cos(np.radians(a)), cy+r*np.sin(np.radians(a))]; t = lambda a, b: np.linspace(a, b, n); return np.vstack([q(x1-rb, y0+rb, rb, t(-90, 0)), q(x1-rt, y1-rt, rt, t(0, 90)), q(x0+rt, y1-rt, rt, t(90, 180)), q(x0+rb, y0+rb, rb, t(180, 270))])
def sdf(poly):
    from matplotlib.path import Path; p = L.resample(np.vstack([poly, poly[:1]]), .0015); t = uph.cKDTree(p); q = Path(poly); return lambda X: t.query(X)[0]*np.where(q.contains_points(X), 1, -1)
def shell(car, O, ic, obj='Seat_FR_Shell'):
    from scipy.interpolate import CubicSpline, RectBivariateSpline; from scipy.ndimage import gaussian_filter as g2, distance_transform_edt as edt; D = car.smooth(974, k=4); sk = L.Skin(D); st = .003; Y, Z = np.arange(-.246, .2461, st), np.arange(.672, 1.1791, st); H = np.full((len(Y), len(Z)), np.nan)
    for i, y in enumerate(Y):
        for j, z in enumerate(Z):
            h, n = sk.ray((2.4, Y0+y, z), (-1, 0, 0)); H[i, j] = h[0] if h is not None and n[0] > .3 else np.nan
    G = np.stack(np.meshgrid(Y, Z, indexing='ij'), -1).reshape(-1, 2); xc = CubicSpline(SH_Z, SH_X); arch = sdf(rrect(-.214, .214, .60, 1.104, .03, .080)); d = arch(G).reshape(H.shape); ins = (d > 0) & (Z[None] > .684); far = np.isnan(H); k = edt(far, return_distances=False, return_indices=True); H = H[tuple(k)]; w = np.clip(d/.012, 0, 1); w = w*w*(3-2*w); X_ = xc(np.clip(Z, .69, 1.14))[None]+.004*np.clip(1-(np.abs(Y)/.2)**2, 0, 1)[:, None]
    # между краем арки и дном BMW рисует ступени: внутри арки берётся своя поверхность, у края она сходится с высотой края
    ed = edt(ins, return_distances=False, return_indices=True); Hb = np.where(ins, H[tuple(ed)], H); H2 = np.where(ins, Hb*(1-w)+X_*w, H); H2 = g2(H2, 1.3); f = RectBivariateSpline(Y, Z, H2, kx=3, ky=3)
    P0 = rrect(-.212, .212, .684, 1.160, .035, .075); q = sdf(P0)
    W = dict(P=D['P'], N=D['N'], f=q((D['P'][..., 1:]-[Y0, 0]).reshape(-1, 2)).reshape(D['P'].shape[:2]+(1,))); front = D['N'][..., 0].mean(1) < .15; W['f'][front] = -1; W, tg = uph.split(W, np.zeros((len(D['P']), 1), int), 'f', 0.); keep = W['f'][..., 0].mean(1) < 0; A = dict(P=W['P'][keep], N=W['N'][keep])
    g = L.gridfill(P0+np.sign(P0-[0, .93])*.0012, [], .005); p = g['P'].reshape(-1, 3); y, z = p[:, 0], p[:, 1]; n = L.unit(np.stack([np.ones(len(y)), -f.ev(y, z, 1, 0), -f.ev(y, z, 0, 1)], -1)); x = f.ev(y, z); U, iv = np.unique(np.round(p[:, :2], 6), axis=0, return_inverse=True); iv = iv.ravel(); dd = q(U); near = np.where(dd < .016)[0]; xu, nu, wu = np.zeros(len(U)), np.zeros((len(U), 3)), np.ones(len(U))   # у края заплата точно повторяет форму BMW и её нормали: шва не видно
    for k in near:
        h, nn = sk.ray((2.4, Y0+U[k, 0], U[k, 1]), (-1, 0, 0))
        if h is not None and nn[0] > .2: xu[k], nu[k], wu[k] = h[0], nn, np.clip((dd[k]-.002)/.013, 0, 1)
    wu = wu*wu*(3-2*wu); w_ = wu[iv]; x = x*w_+xu[iv]*(1-w_); n = L.unit(n*w_[:, None]+nu[iv]*(1-w_[:, None])); B = dict(P=(np.stack([x, y+Y0, z], -1)-n*3e-5).reshape(-1, 3, 3), N=n.reshape(-1, 3, 3)); B = L.fixwind(dict(**B, uv=np.zeros(B['P'].shape[:2]+(2,))))
    c = uph.Cloth(dict(P=np.concatenate([A['P'], B['P']]), N=np.concatenate([A['N'], B['N']]))); line = []; zc = lambda s: 1.032+.030*np.clip((abs(s)-.17)/.09, 0, 1)**1.6
    for s in np.linspace(-.200, .200, 40): line.append((float(f.ev(s, zc(s))), Y0+s, zc(s)))
    for sg in (-1, 1):   # стык огибает боковой край оболочки
        e = []
        for ph in np.radians(np.arange(16, 118, 5)):
            o = np.array([1.80, Y0+sg*.10, 0]); w_ = np.array([np.cos(ph), sg*np.sin(ph), 0]); h = None
            for it in range(3): zz = zc(.10+.16*np.sin(ph)) if h is None else zc(h[1]-Y0); h_ = sk.ray(o+w_*.6+[0, 0, zz], -w_)[0]; h = h if h_ is None else h_
            if h is not None and abs(h[1]-Y0) > .206 and (not e or np.linalg.norm(h-e[-1]) < .05): e.append(h)
        line = [tuple(q) for q in e[::-1]]+line if sg < 0 else line+[tuple(q) for q in e]
    c.seam('stik', np.array(line, float), left='gapa', right='gapb', w=10, rows=[], snap=0, sm=3, ext=(8, 8), step=.004, n=300, over=0., pad=1.); C_ = c.S[-1]['C']; [O.add(obj, 'plastic', (lambda k: dict(P=D['P'][k]-D['N'][k]*.0013, N=D['N'][k], uv=np.zeros((k.sum(), 3, 2))))((np.linalg.norm(D['P']-C_[i], axis=2) < .016).any(1) & (((D['P']-C_[i])@L.unit(C_[i]-C_[j])) > -.001).any(1))) for i, j in ((0, 3), (-1, -4))]      # подложка под концами стыка
    O.add(obj, 'plastic', dict(P=c.P, N=c.N, uv=geo.boxuv(dict(P=c.P, N=c.N), 1.))); module(O, ic, f, obj); pocket(O, f, obj); return c
def module(O, ic, f, obj, z=1.153):
    """база для планшета и разъём USB-C: рамка 258 x 58 мм со скошенными торцами, серебристые вставки, гнездо и крышка (размеры по фото заднего ряда)"""
    x = float(f.ev(0, z)); s = float(f.ev(0, z, 0, 1)); F = L.F((x-.001, Y0, z), (0, 1, 0), (s*.55, 0, 1)); R = L.rect
    def W(P): P = P.copy(); d = np.maximum(np.abs(P[:, 0])-101, 0); P[:, 2] -= np.where(P[:, 2] > -5, .30*(np.sqrt(d*d+9)-3), 0); return P
    mm = lambda D: dict(P=D['P']*m, N=D['N'], uv=D['uv']*m); a = lambda k, D: O.add(obj, k, L.put(mm(D), F)); q = lambda D: L.warp(D, W)
    win = R(134, 33, 3.5, (-12, 0)); a('plastic_smooth', q(L.plate(L.rnd(np.array([(-129, -29), (129, -29), (129, 29), (-129, 29)]), 9), 7.5, -14, 2.6, [win], hbev=1.6, step=4.))); a('black', L.put(L.flat(R(138, 37)), L.F((-12, 0, -8), (1, 0, 0), (0, 1, 0))))
    for sg in (-1, 1): a('satin_graphite', q(L.plate(R(25, 50, 6, (sg*114, 0)), 8.3, 0, 1.6, step=3.)))
    a('satin_graphite', L.slab(R(14, 31, 1.2, (-69, 0)), 3.4, -8, 1.0)); a('plastic', L.slab(R(56, 30, 1, (-33, 0)), -2.5, -8, .6)); a('satin_graphite', L.slab(R(8.5, 21, 3, (-9, 1)), 4.6, -8, 1.8)); a('plastic_smooth', L.slab(R(8.5, 33, 1, (0, 0)), 6.8, -8, 1.0)); a('satin_graphite', L.slab(R(4.5, 22, .8, (7, 5)), 6.2, -8, .8)); a('plastic', L.slab(R(43, 22, 1.4, (32, 5)), 4.4, -8, .7)); a('plastic_smooth', L.slab(R(44, 9.5, 1, (32, -11.6)), 1.5, -8, .7))
    ic_ = lambda D: a('icons_white', L.put(D, L.F((33, 5.5, 4.46), (1, 0, 0), (0, 1, 0))))
    ring = lambda w, h, r, t, c: L.flat(R(w, h, r, c), 0, [R(w-2*t, h-2*t, max(r-t, .2), c)]); ic_(ring(12, 6, 2.8, .85, (0, -3.4))); ic_(L.flat(R(6, 2.4, .5, (0, -3.4)))); ic_(ring(10, 5, .9, .75, (0, 3.8))); ic_(L.flat(np.array([(-2.5, 6.0), (2.5, 6.0), (0, 9.0)]))); ic_(L.flat(R(1.6, 3.2, 0, (0, 4.9))))
def pocket(O, f, obj, zt=.937, zb=.700):
    """карман: кожаный лист отстаёт от оболочки к верхнему краю, край с кантом"""
    out = rrect(-.205, .205, zb, zt, .050, .010, 10); p0 = out.copy(); p0[:, 1] = np.where(p0[:, 1] > .84, p0[:, 1]+.2, p0[:, 1]); d = sdf(np.vstack([p0]))
    def g(y, z): e = np.clip(d(np.c_[np.ravel(y), np.ravel(z)]).reshape(np.shape(y))/.045, 0, 1); e = e*(2-e); return f.ev(y, np.minimum(z, .93))+.0015+.019*e*(.55+.45*np.clip((z-zb)/(zt-zb), 0, 1))
    D = L.plate(out*1e3, 0, -2.2, 1.1, step=6., seg=3); D = dict(P=D['P']*m, N=D['N'], uv=D['uv']*m); E = L.drape(D, lambda y, z: g(y, z)); q = lambda X: np.stack([X[..., 2], X[..., 0], X[..., 1]], -1); O.add(obj, 'dash_low', L.fixwind(dict(P=q(E['P'])+[0, Y0, 0], N=q(E['N']), uv=D['uv'])))
def trims(car, O, obj='Seat_FR_Base'):
    """боковая накладка с кнопками, рельс, передний фартук: форма BMW; внутренняя накладка = отражённая наружная, прижатая к тоннелю"""
    side, sw = car.smooth(973, k=5), car.smooth(975, k=4); O.add(obj, 'plastic', side, car.smooth(976, k=4), car.smooth(981, 982, k=3)); O.add(obj, 'plastic_smooth', sw); O.add(obj, 'satin_silver', car.smooth(980, 983, 984, 985, k=4))
    def inn(D):
        P = D['P'].copy(); N = D['N'].copy(); P[..., 1] = .146+(.694-P[..., 1])*.75; N[..., 1] *= -1/.75; return dict(P=P[:, ::-1], N=L.unit(N[:, ::-1]), uv=geo.boxuv(dict(P=P[:, ::-1], N=N[:, ::-1]), 1.))
    O.add(obj, 'plastic', inn(side), inn(sw))
def left(O):
    """водительское кресло = отражение пассажирского"""
    for k in [q for q in O.d if '_FR' in q]:
        for mt, l in list(O.d[k].items()):
            for P, N, U, A in l: D = L.mirror(dict(P=P, N=N, uv=U)); O.add(k.replace('_FR', '_FL'), mt, dict(**D, A=A[:, ::-1]))
def lift(O, obj, v):
    for k, l in O.d.get(obj, {}).items(): O.d[obj][k] = [(P+np.asarray(v), N, U, A) for P, N, U, A in l]
def tidy(O):
    # внутренний передний угол подушки: под концом шва лежит гладкая кожа, а щель между боковым валиком и подколенной частью закрыта в глубине
    for q, x, deep in ([(-210.6, 717), (-194, 717), (-194, 727), (-197, 727.4), (-201.5, 730.2), (-206, 731.6), (-210.6, 732.4)], 1.1919, 24), ([(-262, 640), (-204.5, 640), (-204.5, 733), (-212, 740), (-262, 741)], 1.2125, 50):
        D = L.slab(L.rnd(q, 1.2), 0, -deep, 1.6, 4); D = L.put(dict(P=D['P']*m, N=D['N'], uv=D['uv']*m), L.F((x, 0, 0), (0, -1, 0), (0, 0, 1))); E = L.mirror(D, 1); E['P'] = E['P']+[0, 2*Y0, 0]; O.add('Seat_FR', 'leather', D, E)
def main(car, O, ic): cushion(car, O, ic); back(car, O, ic); head(car, O, ic); lift(O, 'Headrest_FR', RAISE); shell(car, O, ic); trims(car, O); tidy(O); left(O)
