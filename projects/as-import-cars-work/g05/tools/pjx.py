import sys; sys.path.insert(0,'.'); import tri3, numpy as np
P=[float(v) for v in sys.argv[1].split(',')]
for n in 'c06k x27n x27k x31k x31F mw3k mw4k p44k mw4L mw4R p44B x31L x28k x32k'.split():
    try: C=tri3.cam(n); q=tri3.proj(C,np.array(P)); print(n,np.round(q,1))
    except Exception as e: print(n,'-',str(e)[:60])
