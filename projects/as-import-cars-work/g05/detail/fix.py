"""мелкие правки деталей BMW, которые не относятся ни к одному узлу"""
import numpy as np, lib as L
DEPS = ('emblem', 'uph', 'front', 'asm', 'geo')
TAKES = (825, 826, 431, 432, 806)
# внутренняя стенка передней арки: у BMW плоская заслонка торчала углом под бампером
ARCH = [(-590, 262), (-493, 503), (-356, 753), (206, 814), (412, 503), (379, 193), (-440, 193), (-456, 262)]
sm = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def sink(D, o, n, r0=48.6, m=120):
    """круглое углубление с плоским дном (центр o, нормаль n, мм) в поверхности D: дальше r0 и там, где поверхность уже ниже дна, она не меняется"""
    import uph, geo; from front import ruled; from scipy.ndimage import gaussian_filter1d as gf
    n = np.asarray(n, float)/np.linalg.norm(n); u = np.array([0, 1., 0]); R = np.stack([u, np.cross(n, u), n]); P = (np.asarray(D['P'], float)*1e3-o)@R.T; N = np.asarray(D['N'], float)@R.T; uv = geo.boxuv(dict(P=np.asarray(D['P']), N=np.asarray(D['N']))); S = L.Skin(dict(P=P, N=N)); t = (np.arange(m)+.5)*2*np.pi/m
    ring = lambda r: gf(np.array([S.ray((r*np.cos(a), r*np.sin(a), 60.), (0, 0, -1.))[0][2] for a in t]), 1., mode='wrap')
    E = uph.punch(dict(P=P*1e-3, N=N, uv=uv), np.c_[np.cos(t), np.sin(t)]*r0*1e-3, (0, 1), sel=lambda X: (np.abs(X[..., 2].mean(1)) < .02) & (np.hypot(X[..., 0], X[..., 1]).min(1) < .07))
    rr = np.r_[r0+1.8, r0+.9, r0, r0-.4, np.arange(r0-.8, r0-6.3, -.35), r0-6.6, r0-7.6, r0-10.6, r0-14.6]; H = np.stack([ring(r) for r in rr]); k = sm((rr-r0+6.)/4.9)[:, None]; H = H-(1-k)*(H+np.sqrt(H*H+.25))/2; X = np.stack([np.c_[r*np.cos(t), r*np.sin(t), h-.03*max(r-r0, 0)] for r, h in zip(rr, H)]); H = L.facing(ruled(X[1:], np.gradient(X, axis=0)[1:], True), (0, 0, 1.)); H['uv'] = geo.boxuv(dict(P=H['P']*1e-3, N=H['N']))
    return [dict(P=(Q['P']@R+o)*1e-3, N=Q['N']@R, uv=Q['uv']) for Q in (dict(E, P=E['P']*1e3), H)]
def hood(c, O):
    """капот с углублением под эмблему: на пяти фото она стоит на 30 мм ближе к решётке, чем заготовка 806 в файле, наклонена на 29 градусов и утоплена"""
    import asm, emblem; a = np.radians(29.1); n = np.array([-np.sin(a), 0, np.cos(a)]); o = np.array([-852., 0, 950.2])-n*3.9
    O.add('Hood', 'paint', *sink(asm.smooth(c, (431, 432), 4, True), o, n)); f = L.F((o+n*3.4)*1e-3, (0, -1., 0), np.cross(n, (0, -1., 0)))
    for m, E in emblem.roundel(.0410, 'chrome', ring=39.3, dome=5.7, skirt=-4.4).items(): O.add('Badge_Hood', m, *[L.put(d, f) for d in (E if isinstance(E, list) else [E])])
    O.add('Badge_Hood', 'strip', L.put(L.revolve(np.array([(41.8, -3.9), (41.6, -3.25), (41.3, -2.95), (40.9, -2.9)])*1e-3, 96, 60), f))
def main(c, O, ic):
    hood(c, O)
    D = L.put(L.flat(L.ccw(np.array(ARCH, float)*1e-3)), L.F((0, -.605, 0), (1, 0, 0), (0, 0, 1))); O.add('Cladding', 'plastic_ext', D); O.add('Cladding', 'plastic_ext', L.mirror(D))
