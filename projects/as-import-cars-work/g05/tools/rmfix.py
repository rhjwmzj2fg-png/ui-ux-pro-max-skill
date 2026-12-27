"""удалить кеш сглаженных групп, в которые входит деталь: rmfix.py <номер>"""
import os, sys, hashlib, asm
from base import BODY
C = asm.C; n = int(sys.argv[1]); G = [tuple(ids) for ids, o, m, k in BODY if n in tuple(ids)]+[(n,)]
for ids in G:
    for k in (2, 3, 4):
        for sl in (0, 1):
            f = os.path.join(C.X, 'cache', 'bmw-%s.npz' % hashlib.sha1(repr((ids, k, C.geo.REV)+(((C.geo.SLEEK,)+((C.geo.STRIPS,) if C.geo.STRIPS else ())) if sl else ())).encode()).hexdigest()[:12])
            if os.path.exists(f): os.remove(f); print('удалён', len(ids), k, sl)
