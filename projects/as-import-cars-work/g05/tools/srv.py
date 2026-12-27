# Сервер рендера, запуск: python srv.py <узлы через запятую>. Ключи запросов описаны в srvx.py, клиент v.sh.
import sys, os, time, glob, importlib, traceback
import srvx, rig, ext, studio
Q = srvx.Q
def main():
    [os.remove(f) for f in glob.glob(os.path.join(Q, '*'))]; t = time.time(); s = srvx.Car([m for m in sys.argv[1].split(',') if m]); print('МАШИНА', len(s.ob), 'объектов', sum(len(b.data.polygons) for b in s.ob.values()), 'треугольников %.0f c' % (time.time()-t), flush=True); open(os.path.join(Q, 'ready'), 'w').write('1')
    while True:
        F = sorted(glob.glob(os.path.join(Q, '*.req')), key=os.path.getmtime)
        if not F: time.sleep(.15); continue
        f = F[0]; T = open(f).read().splitlines(); os.remove(f); R = []
        for l in [l for l in T if l.strip()]:
            v = dict(p.split('=', 1) for p in l.split()); t = time.time()
            try:
                do = v.get('do')
                if do == 'quit': open(f[:-4]+'.done', 'w').write('стоп'); return
                if do == 'reload': n = s.reload(v['mods'].split(',')); R.append('узлы обновлены: объектов %d, %.0f c' % (n, time.time()-t))
                elif do == 'mats': s.rmats(); R.append('материалы обновлены')
                elif do == 'code': [importlib.reload(m) for m in (rig, ext, studio, srvx)]; s.__class__ = srvx.Car; R.append('код обновлён')
                elif do == 'names': R.append(' '.join('%s:%d' % (n, len(b.data.polygons)) for n, b in sorted(s.ob.items()) if n.startswith(v.get('like', ''))))
                elif do: R.append(getattr(s, 'do_'+do)(v))
                else: R.append(s.view(v))
            except Exception: R.append(traceback.format_exc()[-900:])
            open(f[:-4]+'.part', 'w').write('\n'.join(R)); print(R[-1], flush=True)
        open(f[:-4]+'.tmp', 'w').write('\n'.join(R)); os.replace(f[:-4]+'.tmp', f[:-4]+'.done')
main()
