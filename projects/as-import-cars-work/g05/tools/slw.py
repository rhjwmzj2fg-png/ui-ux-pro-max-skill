import sys,os; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0); os.chdir(D0)
import car as K, asm; from base import BODY; c=K.Car()
for ids,o,m,k in BODY:
    if m in asm.SHINE and (len(sys.argv)<2 or (not o.startswith(sys.argv[1][1:]) if sys.argv[1][0]=='-' else any(o.startswith(q) for q in sys.argv[1].split(',')))): D=asm.smooth(c,ids,k,True); print(o,len(D['P']))
