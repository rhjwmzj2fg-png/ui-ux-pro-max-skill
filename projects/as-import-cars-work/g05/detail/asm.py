# Сборка салона и кузова: детали BMW (сглаженные) + доработанные узлы.
import os, sys, bpy, numpy as np, importlib, hashlib, json, glob
import car as C, lib as L, mats
TEX = os.environ.get('X5TEX', 'tex')
# материал остальных деталей BMW по номерам: (номера, объект, материал, дробление)
BASE = [
 ([579], 'Dash_Top', 'dash_top', 4), ([580, 589], 'Dash_Low', 'dash_low', 4), ([600], 'Dash_GloveBox', 'dash_low', 4), ([601], 'Dash_GloveBox', 'alu', 3), ([581, 583], 'Dash_Trim', 'alu', 4), ([585], 'Dash_Cluster', 'piano', 4), ([586], 'Dash_Light', 'piano', 4), ([588, 590], 'Dash_Vents', 'plastic_smooth', 4),
 ([592], 'Dash_Screen', 'glass_black', 3), ([599], 'Dash_Screen', 'alu', 3), ([602, 603], 'Column', 'dash_low', 4), ([616, 621], 'Pedals', 'steel', 3), ([598, 606, 607, 609, 610, 612], 'Column', 'plastic', 3)]
SKIP = {584, 596, 614, 618, 626, 627, 629, 632, 634, 635, 641, 642, 643, 644, 645, 647, 649, 651, 653, 654, 655, 660, 661}
def node(m, c, ic):
    """узел с кэшем: пока не менялись файл узла, его DEPS и lib.VERSION, детали берутся с диска"""
    md, fn = (m.split('.')+['main'])[:2]; mod = importlib.import_module(md); h = hashlib.sha1((fn+str(L.VERSION)).encode()); d = os.path.dirname(os.path.abspath(__file__))
    for q in (md,)+tuple(getattr(mod, 'DEPS', ())): h.update(open(os.path.join(d, q+'.py'), 'rb').read())
    f = os.path.join(C.X, 'cache', f'{m}-{h.hexdigest()[:12]}.npz'); o = C.Out(); os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.path.exists(f) and not os.environ.get('FRESH'):
        z = np.load(f); J = json.loads(str(z['meta'])); o.piv = J['piv']; [o.d.setdefault(a, {}).setdefault(b, []).append(tuple(z[f'{i}{k}'] for k in 'PNUA')) for i, (a, b) in enumerate(J['key'])]; return mod, o
    getattr(mod, fn)(c, o, ic); key, D = [], {}
    for a, ms in o.d.items():
        for b, l in ms.items():
            for k, x in zip('PNUA', (np.concatenate([q[j] for q in l]) for j in range(4))): D[f'{len(key)}{k}'] = x if k == 'P' else x.astype(np.float32)
            key.append((a, b))
    for old in glob.glob(os.path.join(C.X, 'cache', f'{m}-*.npz')): os.remove(old)
    t = f'{f}.{os.getpid()}.npz'; np.savez(t, meta=json.dumps(dict(key=key, piv={k: list(map(float, v)) for k, v in o.piv.items()})), **D); os.replace(t, f); return mod, o
def cabin(mods, base=True, mats_kw={}, only=None):
    c = C.Car(); O = C.Out(); ic = C.Icons(TEX); M = mats.cabin(**mats_kw); done = set(SKIP)
    for m in mods:
        md, o = node(m, c, ic); done |= set(getattr(md, 'TAKES', ())); O.piv.update(o.piv); [O.d.setdefault(a, {}).setdefault(b, []).extend(l) for a, ms in o.d.items() for b, l in ms.items()]
    if base and 595 not in done and (only is None or 'Dash_Trim' in only): O.add('Dash_Decor', 'decor', L.unwrap(dict(c.smooth(595, k=4), uv=None)))
    if base:
        for ids, obj, mat, k in BASE:
            ids = [i for i in ids if i not in done]
            if ids and (only is None or obj in only): O.add(obj, mat, c.smooth(*ids, k=k))
    return c, O, M
