# Сервер рендера (классы; перечитываются командой do=code): машина один раз лежит в памяти, ракурсы снимаются по запросам из папки $X5DIR/srv.
#   python srv.py <узлы через запятую>        запрос = файл <имя>.req, строки «ключ=значение ...»; ответ = <имя>.done
# Ключи ракурса: out, eye=(x,y,z), tgt=(x,y,z), lens | cam=c3 box=x0,y0,x1,y1 (сравнение с фото); w, h, spp, exp, light=cabin|studio|day|zebra, sky, fill, paint=#hex,металл,шерох
#   on=drl,beam,tail,brake,blink, dome=0|1, amb=#цвет:сила (свет; таблица в detail/lights.py)
#   hide=, only= (начала имён), open=DoorF_L:1, audio=HiFi|HK|BW, hud=0|1, lamp=laser|led, solid=1, zoom=имя:x0,y0,x1,y1, back=1, clay=1, exr=1 (ещё и линейный кадр), who=x,y;x,y
# Команды: do=reload mods=door,dash; do=mats; do=code; do=names [like=начало]; do=cut o= n= u= r= out= (сечение); do=run file=x.py; do=quit
import sys, os, json, time, glob, importlib, hashlib, traceback, numpy as np, bpy
from mathutils import Vector, Matrix
import asm, car as C, mats, studio, ext, rig, lights, lib as L
from base import CABIN, BODY
X = os.environ['X5DIR']; Q = os.path.join(X, 'srv'); os.makedirs(Q, exist_ok=True)
class Unit:
    def __init__(s, m, c, ic):
        md, fn = (m.split('.')+['main'])[:2]; s.mod = importlib.import_module(md); h = hashlib.sha1((fn+str(L.VERSION)).encode()); d = os.path.dirname(os.path.abspath(asm.__file__))
        for q in (md,)+tuple(getattr(s.mod, 'DEPS', ())): h.update(open(os.path.join(d, q+'.py'), 'rb').read())
        f = os.path.join(X, 'cache', f'{m}-{h.hexdigest()[:12]}.npz')
        if not os.path.exists(f): asm.node(m, c, ic)
        s.z = np.load(f); J = json.loads(str(s.z['meta'])); s.key, s.piv, s.takes = [tuple(k) for k in J['key']], J['piv'], set(getattr(s.mod, 'TAKES', ()))
    def get(s, name): return [(b, tuple(s.z[f'{i}{k}'] for k in 'PNUA')) for i, (a, b) in enumerate(s.key) if a == name]
class Car:
    def __init__(s, mods):
        s.c = C.Car(); s.ic = C.Icons(asm.TEX); s.mods = list(mods); s.sc = bpy.data.scenes.new('r'); bpy.context.window.scene = s.sc; s.coll = bpy.data.collections.new('car'); s.sc.collection.children.link(s.coll); s.ob = {}; s.rigs = {}; s.views = {}; s.paints = {}; s.M = mats.cabin(); s.M.update(mats.body()); s.U = {m: Unit(m, s.c, s.ic) for m in s.mods}; [s.emit(n) for n in s.names()]
    def done(s): return set(asm.SKIP).union(*[u.takes for u in s.U.values()])
    def rows(s): d = s.done(); return [(ids, o, m, k, m in asm.SHINE if j else False) for j, T in enumerate((CABIN, BODY)) for ids, o, m, k in T if set(ids)-d]
    def names(s): return sorted({a for u in s.U.values() for a, _ in u.key} | {r[1] for r in s.rows()} | ({'Dash_Decor'} if 595 not in s.done() else set()))
    def emit(s, n):
        o = C.Out(); d = s.done()
        for u in s.U.values():
            for b, t in u.get(n): o.d.setdefault(n, {}).setdefault(b, []).append(t)
            if n in u.piv: o.piv[n] = u.piv[n]
        for ids, a, m, k, sl in s.rows():
            if a == n: o.add(n, m, asm.rest(s.c, tuple(ids), k, sl, d))
        if n == 'Dash_Decor': o.add(n, 'decor', L.unwrap(dict(s.c.smooth(595, k=4), uv=None)))
        if n in s.ob: q = s.ob.pop(n); me = q.data; bpy.data.objects.remove(q); bpy.data.meshes.remove(me)
        if set(o.d.get(n, ()))-set(s.M): s.rmats()      # у узла новый материал: палитра перечитывается, иначе в сцене остаётся недоделанная копия
        if o.d.get(n): b = o.emit(s.M, s.coll)[n]; b['keys'] = list(o.d[n]); s.ob[n] = b
    def reload(s, mods):
        old = {n: tuple(sorted(map(str, r[0]))) for r in s.rows() for n in [r[1]]}; d0 = s.done(); hit = set()
        for m in mods:
            md = m.split('.')[0]
            for q in tuple(getattr(sys.modules.get(md), 'DEPS', ()))+(md,):
                if q in sys.modules: importlib.reload(sys.modules[q])
            if m in s.U: hit |= {a for a, _ in s.U[m].key}
            else: s.mods.append(m)
            s.U[m] = Unit(m, s.c, s.ic); hit |= {a for a, _ in s.U[m].key}
        ch = d0 ^ s.done(); hit |= {o for T in (CABIN, BODY) for ids, o, m, k in T if set(ids) & ch}; [s.emit(n) for n in sorted(hit)]; return len(hit)
    def rmats(s):
        for m in list(bpy.data.materials):
            if m.name.startswith('X5_'): m.name = 'old_'+m.name[3:]
        importlib.reload(mats); s.paints = {}; s.M = mats.cabin(); s.M.update(mats.body())
        for b in s.ob.values():
            for i, k in enumerate(b['keys']): b.data.materials[i] = s.M[k]
    def paint(s, p):
        if p not in s.paints:
            for k in ('paint', 'paint_in'):
                m = bpy.data.materials.get('X5_'+k)
                if m: m.name = 'was_'+k
            h, me, ro = p.split(','); s.paints[p] = {k: v for k, v in mats.body(paint=h, metal=float(me), rough=float(ro)).items() if k in ('paint', 'paint_in')}
        for b in s.ob.values():
            for i, k in enumerate(b['keys']):
                if k in s.paints[p] and b.data.materials[i] != s.paints[p][k]: b.data.materials[i] = s.paints[p][k]
    def light(s, kind, sky, fill):
        k = kind if kind != 'cabin' else 'cabin%s' % sky
        if k not in s.rigs:
            was = set(s.sc.collection.objects); studio.setup(s.sc, sky) if kind == 'cabin' else ext.stage(s.sc, kind); s.rigs[k] = (s.sc.world, [o for o in s.sc.collection.objects if o not in was])
        if fill and 'fill' not in s.rigs:
            R = []
            for loc, size, en in (((1.45, 0, 1.52), (.9, .5), 4.), ((2.35, 0, 1.60), (1.1, .7), 9.), ((3.25, 0, 1.50), (.9, .5), 5.)): l = bpy.data.lights.new('f', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l['e'] = en; o = bpy.data.objects.new('f', l); s.sc.collection.objects.link(o); o.location = loc; o.visible_glossy = False; R.append(o)
            s.rigs['fill'] = (None, R)
        for n, (w, R) in s.rigs.items():
            for o in R:
                o.hide_render = not (n == k or (n == 'fill' and fill))
                if n == 'fill': o.data.energy = o.data['e']*float(fill or 0)
        s.sc.world = s.rigs[k][0]
    def state(s, v):
        hide = [q for q in v.get('hide', '').split(',') if q]; only = [q for q in v.get('only', '').split(',') if q]; sy = '_'+v.get('audio', 'HiFi'); hud = v.get('hud'); hide += ['HUD_Blank'] if hud == '1' else ['HUD_Tray', 'HUD_Glass', 'HUD_Image'] if hud == '0' else ['HUD_Blank', 'HUD_Image']; led = v.get('lamp') == 'led'; hide += ['Lamp_FL_Laser', 'Lamp_FR_Laser'] if led else ['Lamp_FL_LED', 'Lamp_FR_LED']; so = v.get('solid') == '1'; hide += ['Roof_Panorama', 'Roof_Liner_Pano'] if so else ['Roof_Liner_Solid', 'Roof_Solid']; op = dict((p.split(':')+['1'])[:2] for p in v.get('open', '').split(',') if p)
        for p, k in op.items(): hide += list(rig.PARTS[p][4]) if float(k) > .001 else []
        for n, b in s.ob.items():
            off = any(n.startswith(h) for h in hide) or bool(only) and not any(n.startswith(q) for q in only)
            for t in ('_HiFi', '_HK', '_BW'):
                if n.endswith(t) and t != sy and (t != '_HiFi' or n[:-5]+sy in s.ob): off = True
            b.hide_render = off; M = Matrix.Translation(Vector(b.get('pv', b.location))); 
            if 'pv' not in b: b['pv'] = list(b.location)
            for p, k in op.items():
                if rig.AIM.get(n, ('',))[0] == p: q, A = rig.aim(n, float(k)); M = Matrix.Translation(Vector(q))@Matrix(np.asarray(A).tolist()).to_4x4()@Matrix.Translation(-Vector(q))@M; continue
                if rig.member(n, p): o, a, deg = rig.PARTS[p][:3]; M = Matrix.Translation(Vector(o))@Matrix(rig.turn(o, a, deg*float(k)).tolist()).to_4x4()@Matrix.Translation(-Vector(o))@M
            b.matrix_world = M
    def view(s, v):
        t0 = time.time(); sc = s.sc; f = lambda k, d: float(v.get(k, d)); W, H = int(f('w', 1200)), int(f('h', 800)); s.state(v); s.paint(v.get('paint', '#dfe1e2,0,.32')); lights.apply(s.M, v.get('on', ''), float(v.get('dome', 1)), v.get('amb')); kind = v.get('light', 'cabin'); s.light(kind, f('sky', 3), f('fill', 0)); ph = v.get('cam'); post = None
        for o in [o for o in sc.collection.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o)
        co = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(co); sc.camera = co; co.data.sensor_fit = 'HORIZONTAL'; co.data.clip_start = .005 if kind == 'cabin' else .02
        if v.get('zoom'):
            n, bx = v['zoom'].split(':'); q = s.views[n]; b = [float(x) for x in bx.split(',')]; w = b[2]-b[0]; W0, H0 = q['W'], q['H']; v.setdefault('eye', q['eye']); v.setdefault('tgt', q['tgt']); v['lens'] = q['lens']*W0/w; co.data.shift_x = q['sx']*W0/w+((b[0]+b[2])/2-W0/2)/w; co.data.shift_y = q['sy']*W0/w-((b[1]+b[3])/2-H0/2)/w; H = int(W*(b[3]-b[1])/w)
        if ph: H, post = photo(co, ph, [float(x) for x in v['box'].split(',')], W)
        else:
            e, t = [eval(v[k]) if isinstance(v[k], str) else v[k] for k in ('eye', 'tgt')]; co.location = e; co.rotation_euler = (Vector(t)-Vector(e)).to_track_quat('-Z', 'Y').to_euler(); co.data.lens = float(v['lens']); s.views[os.path.splitext(os.path.basename(v['out']))[0]] = dict(eye=e, tgt=t, lens=co.data.lens, sx=co.data.shift_x, sy=co.data.shift_y, W=W, H=H)
        r = sc.render; r.engine = 'CYCLES'; r.use_persistent_data = True; c = sc.cycles; c.samples = int(f('spp', 10)); c.use_denoising = True; c.max_bounces = 12; c.glossy_bounces = 10; c.transparent_max_bounces = 20; c.sample_clamp_indirect = 0 if kind == 'cabin' else 6; r.resolution_x, r.resolution_y = W, H; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THR', 4)); vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Medium High Contrast'; vs.exposure = f('exp', 1.4 if kind == 'cabin' else .75); out = os.path.join(X, v['out']); L0 = sc.view_layers[0]; L0.material_override = None
        if v.get('back') or v.get('clay'): L0.material_override = special('back' if v.get('back') else 'clay')
        if v.get('who'): return s.who(co, W, H, v['who'])
        r.image_settings.file_format = 'PNG' if post else 'JPEG'; r.image_settings.quality = 92; r.filepath = out+('.png' if post else ''); bpy.ops.render.render(write_still=True)
        if v.get('exr'): r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; bpy.data.images['Render Result'].save_render(out+'.exr', scene=sc)      # линейная яркость для сверки с браузером
        if post: post(out)
        return '%s %.0f c' % (v['out'], time.time()-t0)
    def near(s, o, r):
        """видимые треугольники рядом с точкой: (имя, материал) -> P (n,3,3) в координатах машины"""
        R = {}; bpy.context.view_layer.update(); o = np.asarray(o, float)
        for n, b in s.ob.items():
            if b.hide_render: continue
            M = np.array(b.matrix_world); bb = np.array(b.bound_box)@M[:3, :3].T+M[:3, 3]
            if (bb.min(0) > o+r).any() or (bb.max(0) < o-r).any(): continue
            me = b.data; k = len(me.polygons); vi = np.empty(3*k, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(3*len(me.vertices), np.float32); me.vertices.foreach_get('co', co); P = (co.reshape(-1, 3)@M[:3, :3].T+M[:3, 3])[vi.reshape(-1, 3)]; g = ((P.min(1) < o+r) & (P.max(1) > o-r)).all(1)
            if not g.any(): continue
            mi = np.empty(k, np.int32); me.polygons.foreach_get('material_index', mi)
            for j, q in enumerate(b['keys']):
                h = g & (mi == j)
                if h.any(): R[(n, q)] = P[h]
        return R
    def do_run(s, v):
        """выполнить файл: в нём доступны s (машина), v (ключи), out(...) печатает в ответ"""
        import io; b = io.StringIO(); exec(compile(open(os.path.join(X, v['file'])).read(), v['file'], 'exec'), dict(s=s, v=v, np=np, bpy=bpy, X=X, out=lambda *a: print(*a, file=b))); return b.getvalue().rstrip()
    def do_cut(s, v):
        """сечение плоскостью: o=(точка) n=(нормаль) u=(куда вправо) r=полуразмер, м; out=картинка"""
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        s.state(v); o, n, u = (np.array(eval(v[k]), float) for k in 'onu'); n /= np.linalg.norm(n); u = u-n*(u@n); u /= np.linalg.norm(u); w = np.cross(n, u); w = w if w[2] > 0 or abs(w[2]) < 1e-6 else -w; r = float(v.get('r', .05)); R = s.near(o, r); fig = plt.figure(figsize=(11, 8.2), dpi=100); ax = fig.add_axes([.06, .06, .62, .9]); cm = plt.get_cmap('tab20'); i = 0; T = []
        for (a, m), P in sorted(R.items()):
            d = (P-o)@n; c = (d.min(1) < 0) & (d.max(1) >= 0)
            if not c.any(): continue
            P, d = P[c], d[c]; S = []
            for p, e in zip(P, d):
                q = [p[j]+(p[(j+1) % 3]-p[j])*e[j]/(e[j]-e[(j+1) % 3]) for j in range(3) if (e[j] < 0) != (e[(j+1) % 3] < 0)]
                if len(q) == 2: S.append(q)
            if not S: continue
            S = np.array(S)-o; xs, ys = S@u*1e3, S@w*1e3; ins = ((abs(xs) < r*1e3) & (abs(ys) < r*1e3)).any(1)
            if not ins.any(): continue
            for x, y in zip(xs[ins], ys[ins]): ax.plot(x, y, color=cm(i % 20), lw=1.2)
            ax.plot([], [], color=cm(i % 20), lw=3, label=f'{a}/{m}'); T.append(f'{a}/{m}'); i += 1
        ax.set_xlim(-r*1e3, r*1e3); ax.set_ylim(-r*1e3, r*1e3); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1), fontsize=8, frameon=False); fig.savefig(os.path.join(X, v['out'])); plt.close(fig); return v['out']+' '+' '.join(T)
    def who(s, co, W, H, px):
        """что стоит под пикселем: до четырёх поверхностей вдоль луча"""
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hid = {o.name: o.hide_viewport for o in s.ob.values()}; R = []
        for o in s.ob.values(): o.hide_viewport = o.hide_render
        fr = [Vector(p) for p in co.data.view_frame(scene=s.sc)]; tr, br, bl, tl = fr; dg = bpy.context.evaluated_depsgraph_get(); m = co.matrix_world
        for p in px.split(';'):
            x, y = map(float, p.split(',')); q = tl+(tr-tl)*(x/W)+(bl-tl)*(y/H); e = m.translation; d = (m@q-e).normalized(); o0 = e+d*co.data.clip_start; l = []
            for _ in range(4):
                ok, h, n, i, ob, _m = s.sc.ray_cast(dg, o0, d)
                if not ok: break
                k = ob.data.polygons[i].material_index; l.append('%s/%s (%.4f,%.4f,%.4f)%s' % (ob.name, ob['keys'][k] if 'keys' in ob else '?', *h, '' if n@d < 0 else ' изнанка')); o0 = h+d*2e-5
            R.append(f'{p}: '+' | '.join(l))
        for o in s.ob.values(): o.hide_viewport = hid[o.name]
        return '\n'.join(R)
def special(k):
    m = bpy.data.materials.get('sp_'+k)
    if m: return m
    m = ext.simple('sp_'+k, (.55, .55, .55), .5)
    if k == 'back': t = m.node_tree; b = t.nodes['Principled BSDF']; g = t.nodes.new('ShaderNodeNewGeometry'); q = t.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.inputs[6].default_value = (.5, .5, .5, 1); q.inputs[7].default_value = (1, 0, 0, 1); t.links.new(g.outputs['Backfacing'], q.inputs[0]); t.links.new(q.outputs[2], b.inputs['Base Color']); t.links.new(q.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .4
    return m
def photo(co, cam, box, W):
    """камера снимка; возвращает высоту кадра и сборку пары «фото | рендер»"""
    from scipy.spatial.transform import Rotation as Ro; from scipy import ndimage; from PIL import Image
    J = json.load(open(os.path.join(X, f'cam-{cam}.json'))); R = Ro.from_rotvec(J['rvec']).as_matrix(); W0, H0 = J['size']; f, k1, k2 = J['f'], J.get('k1', 0), J.get('k2', 0); cx, cy = np.array([W0, H0])/2+J.get('c0', [0, 0])
    def undo(x, y):
        a0, b0 = (x-cx)/f, (y-cy)/f; a, b = a0, b0
        for _ in range(30): r2 = a*a+b*b; d = 1+k1*r2+k2*r2*r2; a, b = a0/d, b0/d
        return a*f+cx, b*f+cy
    q = np.array([undo(x, y) for x in np.linspace(box[0], box[2], 5) for y in np.linspace(box[1], box[3], 5)]); x0, y0, x1, y1 = q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max(); H = int(W*(y1-y0)/(x1-x0)); w = x1-x0
    co.matrix_world = Matrix.Translation(Vector(J['eye']))@Matrix((R.T@np.diag([1, -1, -1.])).tolist()).to_4x4(); co.data.sensor_width = 36; co.data.lens = f/w*36; co.data.shift_x = ((x0+x1)/2-cx)/w; co.data.shift_y = -((y0+y1)/2-cy)/w; dd = float(np.linalg.norm(np.array(J['eye'])-[1.4, 0, .8])); co.data.clip_start = .01 if dd < 14 else dd-5.; co.data.clip_end = dd+300.
    def post(out):
        p = J['photo'].replace('/hi/', '/big/'); p2 = p.replace('_', ' '); p = p if os.path.exists(p) else p2 if os.path.exists(p2) else J['photo']
        if '/hi/' in p: g = os.path.join(os.path.dirname(p).replace('/hi', '/big'), os.path.basename(p).replace('_', ' ')); p = g if os.path.exists(g) else p
        im = np.asarray(Image.open(p).convert('RGB'), np.float32); s = im.shape[1]/W0; xx, yy = np.meshgrid(x0+(np.arange(W)+.5)*w/W, y0+(np.arange(H)+.5)*w/W); a, b = (xx-cx)/f, (yy-cy)/f; r2 = a*a+b*b; d = 1+k1*r2+k2*r2*r2; u, v = (a*d*f+cx)*s-.5, (b*d*f+cy)*s-.5; A = Image.fromarray(np.stack([ndimage.map_coordinates(im[..., i], [v, u], order=1, mode='constant') for i in range(3)], -1).clip(0, 255).astype(np.uint8)); b = Image.open(out+'.png').convert('RGB'); T = W > H*1.35; g = Image.new('RGB', (W, H*2+6) if T else (W*2+6, H), (255, 255, 255)); g.paste(A, (0, 0)); g.paste(b, (0, H+6) if T else (W+6, 0)); g.save(out, quality=93); os.remove(out+'.png')
    return H, post
