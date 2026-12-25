# куски детали: python pp.py <номер детали,..>
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import bpy, numpy as np, geo, json
S='/tmp/claude-0/s/616312895387/scratchpad/'; J=json.load(open(S+'x5/parts.json')); bpy.ops.wm.open_mainfile(filepath=S+'x5/ids.blend'); C={}
for i in sys.argv[1].split(','):
    p=J[i]; D=C.setdefault(p['o'],geo.read(bpy.data.objects[p['o']])); D=geo.pick(D,[p['r']]); E=geo.tess(D,1); print('==',i,p)
    P,N,G=E['P'],E['N'],E['G']; ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
    for g in np.argsort(-np.bincount(G,ar))[:14]:
        k=G==g; q=P[k].reshape(-1,3); n=(N[k].mean(1)*ar[k,None]).sum(0); n/=np.linalg.norm(n)+1e-12; print('  группа',g,'тр',k.sum(),'см2 %.1f'%(ar[k].sum()*1e4),'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f'%tuple(np.c_[q.min(0),q.max(0)].ravel()),'n',n.round(2))
