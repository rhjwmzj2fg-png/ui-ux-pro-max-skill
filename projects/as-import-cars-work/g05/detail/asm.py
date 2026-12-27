# Сборка салона и кузова: детали BMW (сглаженные) + доработанные узлы.
import os, sys, bpy, numpy as np, importlib, hashlib, json, glob
import car as C, lib as L, mats
TEX = os.environ.get('X5TEX', 'tex')
from base import CABIN as BASE, BODY
SKIP = {584, 596, 614, 618, 626, 627, 629, 632, 634, 635, 641, 642, 643, 644, 645, 647, 649, 651, 653, 654, 655, 660, 661}
def node(m, c, ic):
    """узел с кэшем: пока не менялись файл узла, его DEPS и lib.VERSION, детали берутся с диска"""
    md, fn = (m.split('.')+['main'])[:2]; mod = importlib.import_module(md); h = hashlib.sha1((fn+str(L.VERSION)).encode()); d = os.path.dirname(os.path.abspath(__file__))
    for q in (md,)+tuple(getattr(mod, 'DEPS', ())): h.update(open(os.path.join(d, q+'.py'), 'rb').read())
    f = os.path.join(C.X, 'cache', f'{m}-{h.hexdigest()[:12]}.npz'); o = C.Out(); os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.path.exists(f) and not os.environ.get('FRESH'):
        z = np.load(f); J = json.loads(str(z['meta'])); o.piv = J['piv']; [o.d.setdefault(a, {}).setdefault(b, []).append(tuple(z[f'{i}{k}'] for k in 'PNUA')) for i, (a, b) in enumerate(J['key'])]; return mod, o
    getattr(mod, fn)(c, o, ic); key, D = [], {}
    for ms in o.d.values():                                                                    # загибы панелей: внутренний слой не должен торчать сквозь наружный
        if 'paint' in ms: g = C.geo.uncross(*(np.concatenate([q[j] for q in ms['paint']]) for j in (0, 1))); z = np.cumsum([0]+[len(q[0]) for q in ms['paint']]); ms['paint'] = [tuple(v[g[a:b]] for v in q) for q, a, b in zip(ms['paint'], z, z[1:])]
    for a, ms in o.d.items():
        for b, l in ms.items():
            for k, x in zip('PNUA', (np.concatenate([q[j] for q in l]) for j in range(4))): D[f'{len(key)}{k}'] = x if k == 'P' else x.astype(np.float32)
            key.append((a, b))
    for old in glob.glob(os.path.join(C.X, 'cache', f'{m}-*.npz')):
        if old != f and os.path.exists(old): os.remove(old)
    t = os.path.join(C.X, 'cache', f'tmp{os.getpid()}-{m}.npz'); np.savez(t, meta=json.dumps(dict(key=key, piv={k: list(map(float, v)) for k, v in o.piv.items()})), **D); os.replace(t, f); return mod, o
SHINE = ('paint', 'gloss', 'glass', 'glass_rear', 'glass_roof', 'lens', 'lens_red', 'alu')
def smooth(c, ids, k, sl=False):
    """сглаженные детали BMW с диска; sl: спокойные блики (лак)"""
    sl = sl and os.environ.get('SLEEK', '1') != '0'; f = os.path.join(C.X, 'cache', 'bmw-%s.npz' % hashlib.sha1(repr((ids, k, C.geo.REV)+((C.geo.SLEEK,)+((C.geo.STRIPS,) if C.geo.STRIPS else ()) if sl else ())).encode()).hexdigest()[:12])
    if not os.path.exists(f):
        D = c.smooth(*ids, k=k, strips=True) if sl and C.geo.STRIPS else smooth(c, ids, k) if sl else c.smooth(*ids, k=k); D = C.geo.fair3(D, k) if sl else D
        t = f'{f[:-4]}-tmp{os.getpid()}.npz'; np.savez(t, P=D['P'], N=D['N'].astype(np.float32), A=D['A'].astype(np.float32), G=D['G']); os.replace(t, f)
    return dict(np.load(f))
def solid(c, i): w = C.geo.weld(c.raw(i)['P'], 2e-5)[0]; return int(((w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2])).sum())          # треугольники, которые не выпадут при сглаживании
def rest(c, ids, k, sl, done):
    """сглаженная группа без деталей, заменённых узлами: считается один раз целиком, лишнее отбрасывается"""
    D = smooth(c, ids, k, sl); gone = np.isin(ids, list(done))
    if not gone.any(): return clean(ids, k, D) if sl else D
    f = os.path.join(C.X, 'cache', f'count-{C.geo.REV}.json'); J = json.load(open(f)) if os.path.exists(f) else {}; new = [i for i in ids if str(i) not in J]
    if new: J.update({str(i): solid(c, i) for i in new}); t = f'{f}-{os.getpid()}'; json.dump(J, open(t, 'w')); os.replace(t, f)
    q = np.repeat(np.repeat(~gone, [J[str(i)] for i in ids]), k*k); D = {a: b[q] for a, b in D.items()}; return clean([i for i, g in zip(ids, gone) if not g], k, D) if sl else D
def clean(ids, k, D):
    """без кусочков внутреннего слоя загибов, проткнувших наружный (маска хранится на диске)"""
    f = os.path.join(C.X, 'cache', 'cross-%s.npy' % hashlib.sha1(repr((tuple(ids), k, len(D['P']), C.geo.REV, C.geo.SLEEK, C.geo.STRIPS)).encode()).hexdigest()[:12])
    if not os.path.exists(f): t = f'{f[:-4]}-{os.getpid()}.npy'; np.save(t, C.geo.uncross(D['P'], D['N'])); os.replace(t, f)
    q = np.load(f); return {a: b[q] for a, b in D.items()}
def cabin(mods, base=True, mats_kw={}, only=None, body=None, paint={}):
    """салон; body (или BODY=1): вокруг него кузов со стёклами, свет входит только через окна; HIDE: объекты, которых нет в кадре"""
    c = C.Car(); O = C.Out(); ic = C.Icons(TEX); M = mats.cabin(**mats_kw); done = set(SKIP); body = bool(os.environ.get('BODY')) if body is None else body
    if body: M.update(mats.body(**paint))
    for m in mods:
        md, o = node(m, c, ic); done |= set(getattr(md, 'TAKES', ())); O.piv.update(o.piv); [O.d.setdefault(a, {}).setdefault(b, []).extend(l) for a, ms in o.d.items() for b, l in ms.items()]
    if base and 595 not in done and (only is None or 'Dash_Trim' in only): O.add('Dash_Decor', 'decor', L.unwrap(dict(c.smooth(595, k=4), uv=None)))
    if base:
        for ids, obj, mat, k in BASE:
            if set(ids)-done and (only is None or any(obj.startswith(q) for q in only)): O.add(obj, mat, rest(c, tuple(ids), k, False, done))
        for ids, obj, mat, k in (BODY if body else ()):
            if set(ids)-done and (only is None or any(obj.startswith(q) for q in only)): O.add(obj, mat, rest(c, tuple(ids), k, mat in SHINE, done))
    sy = '_'+os.environ.get('AUDIO', 'HiFi')                                                    # аудиосистема: HiFi | HK | BW; где своей решётки нет, остаётся базовая
    for q in [q for q in O.d for t in ('_HiFi', '_HK', '_BW') if q.endswith(t) and t != sy and (t != '_HiFi' or q[:-5]+sy in O.d)]: O.d.pop(q)
    led = os.environ.get('LAMP') == 'led'
    hud = {'1': ',HUD_Blank', '0': ',HUD_Tray,HUD_Glass,HUD_Image'}.get(os.environ.get('HUD'), ',HUD_Blank,HUD_Image')              # HUD=1: проекция горит, 0: машина без неё, иначе есть, но выключена
    for h in ((os.environ.get('HIDE') or '')+('' if os.environ.get('SOLID') else ',Roof_Liner_Solid')+(',Lamp_FL_Laser,Lamp_FR_Laser' if led else ',Lamp_FL_LED,Lamp_FR_LED')+hud).split(','):
        if h: [O.d.pop(q) for q in list(O.d) if q.startswith(h)]
    if os.environ.get('OPEN'): import rig; rig.pose(O, os.environ['OPEN'])                                     # OPEN=DoorF_L:1,DoorB_L:.5
    return c, O, M
