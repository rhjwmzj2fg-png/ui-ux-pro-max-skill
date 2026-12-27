import os, sys, hashlib, car, asm
C=asm.C; ids=eval(sys.argv[1])
for sl in (0,1):
    f=os.path.join(C.X,'cache','bmw-%s.npz'%hashlib.sha1(repr((ids,4,C.geo.REV)+(((C.geo.SLEEK,)+((C.geo.STRIPS,) if C.geo.STRIPS else ())) if sl else ())).encode()).hexdigest()[:12]); print(f,os.path.exists(f)); os.path.exists(f) and os.remove(f)
