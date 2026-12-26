"""pkr.py "(глаз)" "(цель)" фокус W H x,y …  -> (u,z) луча на глубинах h заднего бампера"""
import sys, ast, numpy as np, rear
eye,tgt=[np.array(ast.literal_eval(a),float) for a in sys.argv[1:3]]; f,W,H=map(float,sys.argv[3:6]); k=(tgt-eye)/np.linalg.norm(tgt-eye); r=np.cross(k,(0,0,1.)); r/=np.linalg.norm(r); up=np.cross(r,k)
for a in sys.argv[6:]:
    x,y=map(float,a.split(',')); d=k*f/36*max(W,H)+r*(x-W/2)-up*(y-H/2); d/=np.linalg.norm(d); t=np.linspace(1.,4.,30001); P=eye+t[:,None]*d; v=rear.inv(P[::1]); print(a,[(h,)+tuple(np.round(v[i][:2],1)) for h in (0,-10,-20,-30,-45,-60) for i in [int(np.argmin(np.abs(v[:,2]-h)))]])
