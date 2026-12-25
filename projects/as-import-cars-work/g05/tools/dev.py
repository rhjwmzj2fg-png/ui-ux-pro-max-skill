# проба функции bench на готовой подушке из keep/: python dev.py <файл> <функция> <параметры look.py…>
import sys,os,json,runpy; D='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D); os.chdir(D)
import numpy as np, bench
X=os.environ['X5DIR']; src,fn=sys.argv[1:3]
def trial(c,O,ic):
    Z=np.load(f'{X}/keep/{src}.npz',allow_pickle=True); M=json.loads(str(Z['meta']))
    for i,k in enumerate(M['key']): O.d.setdefault(k[0],{}).setdefault(k[1],[]).append((Z[f'{i}P'],Z[f'{i}N'],Z[f'{i}U'],Z[f'{i}A']))
    O.piv.update({k:tuple(v) for k,v in M['piv'].items()}); getattr(bench,fn)(O)
bench.trial=trial; s=os.environ.get('SCR','look.py'); sys.argv=[s]+sys.argv[3:]; runpy.run_path(s,run_name='__main__')
