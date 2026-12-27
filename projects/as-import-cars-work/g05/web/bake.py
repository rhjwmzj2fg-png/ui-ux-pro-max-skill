# Шаг 3. Свет студии запекается в вершины промежуточной сетки (Cycles). Значение = яркость идеально белой матовой поверхности в этой точке.
#   python bake.py <папка mid> <сэмплы> <проходы через запятую>       -> probe-<проход>.npz (опорные точки со светом и вершины, на которые он переносится)
# проходы: pano (двери закрыты, панорама), solid (глухая крыша), amb (только контурная подсветка), open (все двери открыты), b и c (детали других комплектаций)
import sys, os, json, time, numpy as np, bpy
import ext, rig, lights
from scipy.spatial import cKDTree
from mathutils.bvhtree import BVHTree
D, SPP, RUNS = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(','); J = json.load(open(os.path.join(D, 'mid.json'))); T, M = J['items'], J['mats']; buf = open(os.path.join(D, 'mid.bin'), 'rb'); START = np.cumsum([0]+[e['nv'] for e in T])
H = float(os.environ.get('H', 4)); MORE = int(os.environ.get('MORE', 4)); DIR = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]+[[a*.577, b*.577, c*.577] for a in (1, -1) for b in (1, -1) for c in (1, -1)])
def get(e):
    buf.seek(e['off']); r = lambda t, n: np.frombuffer(buf.read(4*n), t); P = r(np.float32, 3*e['nv']).reshape(-1, 3); N = r(np.float32, 3*e['nv']).reshape(-1, 3); r(np.float32, 2*e['nv']); return P, N, r(np.uint32, 3*e['nt']).reshape(-1, 3)
names = {e['obj'] for e in T}; has = lambda n, *p: any(n.startswith(q) for q in p)
def kit(n):
    """к какой комплектации относится объект: '' = есть всегда, a = показанная по умолчанию, b, c = другие, x = не считается"""
    if has(n, 'Tyre19', 'Tyre22', 'HUD_Image', 'Hidden'): return 'x'
    if n.endswith('_HK') or has(n, 'Wheel19', 'Tyre19', 'Lamp_FL_LED', 'Lamp_FR_LED', 'HUD_Tray', 'HUD_Glass'): return 'b'
    if n.endswith('_BW') or has(n, 'Wheel22', 'BrakeM'): return 'c'
    if has(n, 'Roof_Solid', 'Roof_Liner_Solid'): return 's'
    if has(n, 'Roof_Panorama', 'Roof_Liner_Pano'): return 'p'
    if n.endswith('_HiFi') and (n[:-5]+'_HK' in names or n[:-5]+'_BW' in names) or has(n, 'Wheel20', 'Tyre20', 'Brake_', 'Lamp_FL_Laser', 'Lamp_FR_Laser', 'HUD_Blank'): return 'a'
    return ''
def shown(n, run):
    k = kit(n)
    if k in ('', 'x'): return k == '' or n == 'Hidden' or has(n, 'Tyre19') and run == 'b' or has(n, 'Tyre22') and run == 'c'
    if k in 'sp': return k == ('s' if run == 'solid' else 'p')
    if run in ('b', 'c'):
        if k == run: return True
        if k == 'a':                                                     # своя деталь комплектации вытесняет базовую
            if n.endswith('_HiFi'): return n[:-5]+{'b': '_HK', 'c': '_BW'}[run] not in names
            return not has(n, *(('Wheel20', 'Tyre20', 'Lamp_FL_Laser', 'Lamp_FR_Laser', 'HUD_Blank') if run == 'b' else ('Wheel20', 'Tyre20', 'Brake_')))
        return False
    return k == 'a'
lin = lambda h: float(np.dot([v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in (int(h[i:i+2], 16)/255 for i in (1, 3, 5))], (.2126, .7152, .0722)))
ALB = {'decor': .35, 'paint': .55, 'paint_in': .55, 'steel_perf': .4, 'stitch': .3}
def clear(m): q = M.get(m, {}); return q.get('thin') or q.get('trans') or q.get('blend') == 'BLEND'
def mat(m, run):
    k = 'B_'+m; b = bpy.data.materials.get(k)
    if b: return b
    b = bpy.data.materials.new(k); b.use_nodes = True; t = b.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); q = M.get(m, {}); col = q.get('col', '#808080')
    if clear(m): s = t.nodes.new('ShaderNodeBsdfTransparent'); c = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in (int(col[i:i+2], 16)/255 for i in (1, 3, 5))]; s.inputs[0].default_value = (*(c if q.get('thin') else (.9, .9, .9)), 1); t.links.new(s.outputs[0], o.inputs[0]); return b
    s = t.nodes.new('ShaderNodeBsdfDiffuse'); a = ALB.get(m, max(.02, min(.6, lin(col)*(.55 if q.get('metal', 0) > .5 else 1)))); s.inputs[0].default_value = (a, a, a, 1); e = lights.AMBIENT.get(m)
    if e and run == 'amb': x = t.nodes.new('ShaderNodeEmission'); x.inputs[1].default_value = e[0]; z = t.nodes.new('ShaderNodeAddShader'); t.links.new(s.outputs[0], z.inputs[0]); t.links.new(x.outputs[0], z.inputs[1]); s = z
    t.links.new(s.outputs[0], o.inputs[0]); return b
PN = {}
def build(sc, name, idx, run, pose):
    """один объект Blender из многих кусков; возвращает его и номера вершин в общем списке"""
    P, N, I, S, V = [], [], [], [], []; n = 0; mm = {}
    for i in idx:
        e = T[i]; p, q, f = get(e); p, q = p.astype(float), q.astype(float)
        if pose:
            for part in ('DoorF_L', 'DoorF_R', 'DoorB_L', 'DoorB_R'):
                o, a, deg = rig.PARTS[part][:3]; o = np.array(o, float)
                if rig.AIM.get(e['obj'], ('',))[0] == part: c, A = rig.aim(e['obj'], 1.); p, q = (p-c)@A.T+c, q@A.T
                elif rig.member(e['obj'], part): A = rig.turn(o, a, deg); p, q = (p-o)@A.T+o, q@A.T
        P.append(p); N.append(q); I.append(f+n); S.append(np.full(len(f), mm.setdefault(e['mat'], len(mm)), np.int32)); V.append(np.arange(e['nv'])+START[i]); n += len(p)
    if not P: return None, None
    P, N, I, S, V = map(np.concatenate, (P, N, I, S, V)); me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(I.size); me.loops.foreach_set('vertex_index', I.astype(np.int32).ravel()); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(0, I.size, 3, dtype=np.int32)); me.polygons.foreach_set('material_index', S); me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); [me.materials.append(mat(m, run)) for m in mm]; me.update(); me.normals_split_custom_set_from_vertices(N.astype(np.float32)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); PN[name] = (P, N); return o, V
for run in RUNS:
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    if run == 'amb': w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0.
    else: ext.stage(sc, 'studio')
    pose = run == 'open'; hide = {q for p in ('DoorF_L', 'DoorF_R', 'DoorB_L', 'DoorB_R') for q in rig.PARTS[p][4]} if pose else set(); see = [i for i, e in enumerate(T) if shown(e['obj'], run) and not has(e['obj'], *hide)] if hide else [i for i, e in enumerate(T) if shown(e['obj'], run)]
    want = lambda e: not clear(e['mat']) and e['mat'] != 'tread' and e['obj'] != 'Hidden' and not has(e['obj'], 'Tyre19', 'Tyre22') and (run not in ('b', 'c') or kit(e['obj']) == run)
    glass, _ = build(sc, 'glass', [i for i in see if clear(T[i]['mat'])], run, pose); rest, _ = build(sc, 'rest', [i for i in see if not clear(T[i]['mat']) and not want(T[i])], run, pose); ob, V = build(sc, 'bake', [i for i in see if want(T[i])], run, pose)
    # опорные точки: одна на ячейку H мм и направление нормали, самая наружная в ячейке (под видимой кожей бывают скрытые слои)
    P, N = PN['bake']; l = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(l > .5, N/np.maximum(l, 1e-9), [[0., 0, 1]]); q = np.rint(P/(H*1e-3)).astype(np.int64); d = np.argmax(N@DIR.T, 1); h = ((q[:, 0]*73856093) ^ (q[:, 1]*19349663) ^ (q[:, 2]*83492791))*16+d; order = np.lexsort((-(P*DIR[d]).sum(1), h)); _, first = np.unique(h[order], return_index=True); first = order[first]; p, n = P[first], N[first]; K = len(p)
    # по прошлому расчёту видно, куда свет не доходит вовсе (скрытые слои не считаются) и где он слабый (там лучей в MORE раз больше)
    old = os.path.join(D, 'old', f'probe-{"pano" if run == "amb" else run}.npz'); was = np.full(K, .3)
    if os.path.exists(old):
        z = np.load(old); t = cKDTree(z['P']); o, on = z['L'], z['N']
        for k in range(0, K, 200000): dd, i = t.query(p[k:k+200000], 8, workers=4); was[k:k+200000] = np.where((dd < .009) & (np.einsum('nkj,nj->nk', on[i], n[k:k+200000]) > .4), o[i], 0).max(1)
    box = np.array([[.45, 3.40], [-.90, .90], [.28, 1.68]]) if run != 'open' else np.array([[-.1, 3.5], [-2.2, 2.2], [.28, 1.68]]); inner = ((p > box[:, 0]) & (p < box[:, 1])).all(1); seen = was > 3e-4; dim = seen & inner & (was < .6); lit = seen & ~dim; X = np.zeros(K, np.float32); t1 = time.time(); c = sc.cycles; c.use_denoising = False; c.max_bounces = 6; c.diffuse_bounces = 5; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 8; c.use_adaptive_sampling = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4; b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 0; b.use_clear = True
    def shoot(p, n, spp):
        """каждая точка = крошечный треугольник, накрывающий один пиксель картинки"""
        K = len(p); W = int(np.ceil(np.sqrt(K))); u = np.cross(n, np.where(np.abs(n[:, 2:]) < .9, [[0., 0, 1]], [[1., 0, 0]])); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(n, u); e = 2e-5; c0 = p+n*1.5e-4
        X = np.stack([c0-(u+v)*e, c0+(2*u-v)*e, c0+(2*v-u)*e], 1).reshape(-1, 3); me = bpy.data.meshes.new('probe'); me.vertices.add(3*K); me.vertices.foreach_set('co', X.astype(np.float32).ravel()); me.loops.add(3*K); me.loops.foreach_set('vertex_index', np.arange(3*K, dtype=np.int32)); me.polygons.add(K); me.polygons.foreach_set('loop_start', np.arange(0, 3*K, 3, dtype=np.int32)); me.update(); i, j = np.arange(K) % W, np.arange(K)//W; uv = np.stack([np.c_[i+.2, j+.2], np.c_[i+1.1, j+.2], np.c_[i+.2, j+1.1]], 1)/W; me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype(np.float32).ravel())
        im = bpy.data.images.new('bake', W, W, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; m = bpy.data.materials.new('probe'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); f = t.nodes.new('ShaderNodeBsdfDiffuse'); f.inputs[0].default_value = (.5, .5, .5, 1); t.links.new(f.outputs[0], o.inputs[0]); g = t.nodes.new('ShaderNodeTexImage'); g.image = im; t.nodes.active = g; me.materials.append(m); pb = bpy.data.objects.new('probe', me); sc.collection.objects.link(pb)
        pb.visible_diffuse = pb.visible_glossy = pb.visible_transmission = pb.visible_shadow = pb.visible_camera = False; [o.select_set(o == pb) for o in sc.objects]; bpy.context.view_layer.objects.active = pb; c.samples = spp
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='IMAGE_TEXTURES', margin=0); X = np.empty(W*W*4, np.float32); im.pixels.foreach_get(X); bpy.data.objects.remove(pb); bpy.data.images.remove(im); return X.reshape(-1, 4)[:K, :3]@np.array([.2126, .7152, .0722], np.float32)
    k = 2 if run in ('amb', 'b', 'c') else 1; f = os.path.join(D, f'probe-{run}.npz'); ready = os.environ.get('PLUS') and os.path.exists(f)   # PLUS=1: к готовому расчёту только добавить лучи на гладких светлых панелях
    if ready:   # точки прежнего расчёта узнаются по месту и нормали, новые считаются заново
        z = np.load(f); dd, i = cKDTree(np.c_[z['P'], z['N']*1e-3]).query(np.c_[p, n*1e-3].astype(np.float32), workers=4); same = dd < 1e-4; X[same] = z['L'][i[same]]; j = ~same & seen; print(run, 'из прошлого расчёта', same.sum(), 'новых', j.sum(), flush=True)
        if j.any(): X[j] = shoot(p[j], n[j], SPP*2//k)
    else:
        if lit.any(): X[lit] = shoot(p[lit], n[lit], SPP//k)
        print(run, 'светлых точек', lit.sum(), 'в тени', dim.sum(), 'скрытых', (~seen).sum(), '%.0f с' % (time.time()-t1), flush=True)
        if dim.any(): X[dim] = shoot(p[dim], n[dim], SPP*MORE//k)
    # краска под табличками, накладками и ручками: её не видно, но темнота оттуда тянулась бы по треугольникам на видимый край
    hid = np.zeros(K, bool); i = np.searchsorted(START, V[first], 'right')-1; pm = np.array([e['mat'] in ('paint', 'paint_in') for e in T])[i] & seen
    if pm.any():
        t = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get()); u = np.cross(n, np.where(np.abs(n[:, 2:]) < .9, [[0., 0, 1]], [[1., 0, 0]])); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(n, u)
        for a in np.nonzero(pm)[0]:
            o = (p[a]+n[a]*3e-4).tolist()
            if t.ray_cast(o, n[a].tolist(), .03)[0] is None: continue
            hid[a] = all(t.ray_cast(o, (n[a]*.7+w*.71).tolist(), .035)[0] is not None for w in (u[a], -u[a], v[a], -v[a]))
        del t; print(run, 'краска', pm.sum(), 'закрыта', hid.sum(), '%.0f с' % (time.time()-t1), flush=True)
    if run in ('pano', 'open', 'solid') and os.environ.get('EXTRA') != '0':   # на гладких светлых панелях зерно видно сразу. Краска: каждой видимой точке лучей в 16 раз больше; прочие панели: там, где соседей для усреднения мало
        g = np.nonzero(pm & ~hid & (X > .02))[0]
        for a in range(0, len(g), 60000): j = g[a:a+60000]; X[j] = (X[j]+16*k*shoot(p[j], n[j], SPP*16))/(1+16*k); print(run, 'краска', a+len(j), 'из', len(g), '%.0f с' % (time.time()-t1), flush=True)
        light = np.array([lin(M.get(e['mat'], {}).get('col', '#808080')) > .16 for e in T])[i]; g = np.nonzero(light & lit & ~pm & (X > .08))[0]; t = cKDTree(p[lit]); nl = n[lit]; nb = np.zeros(len(g), np.int32)
        for a in range(0, len(g), 200000): dd, q_ = t.query(p[g[a:a+200000]], 16, workers=4); nb[a:a+200000] = ((dd < .025) & (np.einsum('nkj,nj->nk', nl[np.minimum(q_, len(nl)-1)], n[g[a:a+200000]]) > .92)).sum(1)
        for lo, hi, x in ((0, 2, 15), (3, 4, 5), (5, 8, 2)):
            j = g[(nb >= lo) & (nb <= hi)]
            if len(j) and not ready: X[j] = (X[j]+x*k*shoot(p[j], n[j], SPP*x))/(1+x*k); print(run, 'соседей', lo, hi, 'точек', len(j), '%.0f с' % (time.time()-t1), flush=True)
    t2 = time.time()
    np.savez(os.path.join(D, f'probe-{run}.npz'), hid=hid, P=p.astype(np.float32), N=n.astype(np.float32), L=X, V=V, vP=P.astype(np.float32), vN=N.astype(np.float32)); print('СВЕТ', run, len(V), 'вершин', K, 'точек, подготовка %.0f с, запекание %.0f с, квантили' % (t1-t0, t2-t1), np.round(np.quantile(X, [.01, .1, .25, .5, .75, .9, .99, 1]), 4).tolist(), flush=True)
