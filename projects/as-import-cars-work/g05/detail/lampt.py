"""Задний фонарь (левый; правый зеркально): под стеклом BMW свои световоды, катафот, рифлёное окно и тёмный корпус. Контуры сняты с развёрток снимков mw7, mw8, China 28 и 32.
Координаты, мм: u = -(длина вдоль базовой линии фонаря от стыка с крышкой; на крыло +), z высота, h наружу от базовой линии."""
import numpy as np, lib as L, uph
from scipy.interpolate import CubicSpline, RectBivariateSpline
from shapely.geometry import Polygon, LineString, box
TAKES = (*range(987, 989), *range(991, 995), *range(1052, 1056), *range(1305, 1309), *range(1311, 1315), *range(1319, 1323), *range(1324, 1332)); DEPS = ('side', 'uph')
_K = [-380, -320, -240, -160, -80, 0, 60, 110, 160, 210, 260, 320, 380, 450]
_X = CubicSpline(_K, [3875.7, 3883.3, 3873.0, 3857.4, 3842.0, 3822.9, 3799.2, 3769.4, 3730.6, 3686.4, 3639.3, 3581.0, 3522.1, 3453.0], bc_type='natural'); _Y = CubicSpline(_K, [320.6, 371.1, 450.4, 528.8, 607.1, 684.4, 739.3, 779.3, 810.6, 833.9, 850.6, 865.0, 876.1, 887.4], bc_type='natural')
def frame(s):
    s = np.asarray(s, float); c = np.clip(s, _K[0], _K[-1]); a, b = _X(c, 1), _Y(c, 1); m = np.hypot(a, b); a, b = a/m, b/m; return np.stack([_X(c)+a*(s-c), _Y(c)+b*(s-c)], -1), np.stack([b, -a], -1)
def world(P): P = np.asarray(P, float); q, n = frame(-P[..., 0]); q = q+n*P[..., 2:3]; return np.stack([q[..., 0], -q[..., 1], P[..., 1]], -1)*1e-3
def pl(*p): q = np.array(p, float); q[:, 0] *= -1; return q
def ring(*p): return L.ccw(pl(*p))
# --- контуры (s, z) ---
LBAND = ring((17, 1017), (97, 1016.5), (146, 1018), (195, 1019.5), (235, 1020.2), (263, 1021), (276, 1022.4), (286, 1025.6), (295.3, 1031.5), (305.4, 1042), (315.5, 1053), (325.6, 1065), (335.5, 1077), (345.4, 1090), (351.7, 1100), (354.8, 1107), (354.7, 1111), (350.8, 1113.3), (335.7, 1113.5), (295.6, 1112.8), (284.6, 1111.5), (278.4, 1107), (272.9, 1097), (264.5, 1083), (255.9, 1071.5), (246.9, 1061.5), (237.6, 1054), (226, 1050.2), (209.8, 1048.7), (146, 1048.5), (17, 1048.5))
UBAND = ring((17, 1126.5), (46.6, 1129), (97, 1130.5), (146, 1131), (193, 1130.5), (244, 1128), (296, 1126), (338, 1125.2), (343.6, 1126), (344.6, 1128), (340.8, 1131), (296, 1136.5), (244, 1141), (192, 1144), (146.7, 1145.5), (97, 1146), (46, 1144.2), (17, 1141.8))
REFL = pl((317.2, 1015.6), (335, 1015), (350, 1015.5), (365, 1017), (380.2, 1021.5), (394.8, 1030.5), (410, 1042), (424, 1055), (434.5, 1066.8), (443.6, 1078.5), (449.4, 1087), (451, 1092)); REFL2 = pl((389.5, 1092.5), (381, 1091.4), (373.4, 1087.7), (364.6, 1080), (354.7, 1066), (345.3, 1051.5), (335.3, 1037), (325.3, 1024))
REDLINE = pl((340, 1003.5), (360, 1004.5), (375, 1007.5), (395, 1015.5), (415, 1028), (434.4, 1045.5), (454.5, 1066.5), (465.9, 1081), (470.2, 1091))
SMALL = ring((30.5, 990.8), (156.8, 990.8), (153.7, 994.5), (147.6, 1004), (143.6, 1008.6), (134.8, 1010.7), (29.5, 1010.5))
UBAND_G = ring((-270.1, 1102.5), (-268.5, 1100.8), (-263.6, 1100.2), (-237.6, 1102), (-194, 1106.5), (-143, 1111.5), (-96, 1116), (-50, 1119.5), (-13.6, 1121.5), (-12, 1123), (-11.6, 1143), (-13, 1144.5), (-50, 1141.5), (-94, 1137.5), (-142, 1133), (-193, 1127.5), (-253, 1120.6), (-259.8, 1118), (-266.2, 1109))
LBAND_G = ring((-284.1, 1039), (-280.5, 1037.4), (-275.6, 1037), (-236, 1036.5), (-142, 1036), (-96, 1036), (-86, 1034.3), (-73, 1030.5), (-59, 1026), (-44, 1021.8), (-32, 1019), (-22.8, 1017.6), (-9.6, 1017), (-8, 1019), (-8, 1046), (-9.8, 1047.7), (-94, 1048), (-194, 1048.5), (-289, 1049), (-293, 1048), (-293.4, 1046.4), (-291.5, 1044))
WIN = ring((14.6, 1060.7), (43, 1060.9), (80, 1061.2), (119, 1061.6), (147, 1061.9), (170.6, 1062.3), (184, 1062.9), (195, 1064.4), (207, 1068.2), (217.6, 1076), (228.4, 1086.3), (244, 1103.4), (247.8, 1110.9), (247.9, 1114.5), (246.4, 1117.4), (243.5, 1119.3), (238, 1120.4), (229.9, 1121.1), (187, 1122.1), (142, 1122.5), (98, 1122), (70, 1121.2), (41, 1120.1), (11.8, 1118.7))
WIN_G = ring((6.2, 1060.6), (-63, 1060.2), (-125, 1059.8), (-195, 1059.5), (-251, 1059.3), (-284, 1059.1), (-291.5, 1060), (-294.6, 1061.8), (-295.3, 1064.4), (-293.2, 1069), (-286.6, 1079.4), (-276.5, 1091.3), (-272.5, 1093.7), (-266.6, 1095.3), (-236, 1099.6), (-201, 1103.3), (-128, 1109.8), (-69, 1114.4), (-21, 1117.4), (2.8, 1118.8))
ZONE = ring((20.3, 988), (45, 987.6), (76, 987.5), (134, 987.5), (180, 987.7), (222, 988.3), (268, 990.4), (296, 991.8), (326, 993.6), (351, 996.2), (377, 1002), (400.6, 1011.8), (414.3, 1020), (440, 1039.4), (449.8, 1047.8), (473.8, 1071.4), (488.5, 1090.6), (492.6, 1101), (492.7, 1115), (492.2, 1117), (488.8, 1123.6), (480, 1132.8), (467.4, 1140.6), (446.8, 1149.3), (426.2, 1153.8), (385.4, 1158.2), (350, 1161), (275, 1165), (208, 1167.2), (146, 1168), (97, 1167.4), (49, 1165.5), (9.6, 1163.6), (11.6, 1121), (17, 1059))
ZONE_G = ring((12.2, 987.6), (-19.5, 987.6), (-31, 990), (-52.8, 996.8), (-75, 1004), (-98, 1010.4), (-112, 1014), (-121, 1015.4), (-188, 1017.6), (-253, 1018.9), (-319, 1020), (-332.5, 1020.8), (-346, 1022.8), (-356, 1024.9), (-378, 1032.4), (-388.6, 1037.6), (-399, 1043.4), (-410, 1050.4), (-399, 1053), (-384, 1054.4), (-377, 1057.6), (-349, 1084), (-333.8, 1098), (-318.2, 1111.3), (-307.4, 1119.2), (-294.4, 1125.6), (-276.6, 1130.3), (-252.8, 1134.6), (-225.4, 1139), (-196, 1143.1), (-166, 1146.9), (-126, 1151.6), (-69, 1157.4), (-43.3, 1159.6), (0, 1162.8), (2.6, 1121), (5.8, 1059))
POCKET = ring((17.4, 1051.6), (194.5, 1052), (220, 1053.6), (235.1, 1058.5), (246.8, 1066.5), (256.9, 1077.5), (265.6, 1090.5), (273.4, 1103.5), (277.6, 1113), (278, 1119.5), (275.5, 1123.6), (268, 1125.4), (200, 1128.9), (100, 1129.2), (50, 1127.6), (11.6, 1124.8))
POCKET_G = ring((6, 1051.4), (-195, 1051.8), (-286.4, 1051.5), (-302, 1052.5), (-311.5, 1055), (-316.6, 1058.3), (-317.6, 1061.6), (-315.2, 1066.4), (-308, 1077.4), (-298.6, 1089), (-291.2, 1096.6), (-283, 1101.6), (-272, 1099.4), (-263, 1098.8), (-237.6, 1100.6), (-194, 1105.1), (-143, 1110.1), (-96, 1114.6), (-50, 1118.1), (2.4, 1121))
BEZEL = pl((-270, 1112.5), (-284, 1108.5), (-294, 1104.5), (-304, 1099), (-314, 1091), (-324, 1080), (-332, 1068), (-338.5, 1058), (-340.5, 1050), (-337, 1043), (-327, 1036), (-314, 1031.5), (-297, 1029.5), (-284, 1029))   # матовая скоба вокруг острого конца кармана, снаружи от неё чёрный глянец
def field(car, ids, zone, s0, s1, z0, z1, sm, inner=False):
    """высота внутренней стороны стекла h(u, z): лучи снаружи по сетке, дыры продлены соседями"""
    from scipy import ndimage
    sk = L.Skin(*[car.smooth(i, k=3) for i in ids]); s = np.linspace(s0, s1, int((s1-s0)/3)+1); z = np.linspace(z0, z1, int((z1-z0)/1.5)+1); q, n = frame(s); H = np.full((len(s), len(z)), np.nan)
    for i in range(len(s)):
        d = np.array([n[i, 0], -n[i, 1], 0.])
        for j in range(len(z)):
            o = np.array([q[i, 0], -q[i, 1], z[j]])*1e-3+d*.07; p, _ = sk.ray(o, -d)
            if p is not None: H[i, j] = 70-np.linalg.norm(np.array(p)-o)*1e3
    import shapely; S, Z = np.meshgrid(s, z, indexing='ij'); H[~shapely.contains_xy(Polygon(zone).buffer(-2.5), -S, Z)] = np.nan   # у самого края стекло подвёрнуто: берём соседние точки
    H[H < -52] = np.nan; k = ndimage.distance_transform_edt(~np.isfinite(H), return_distances=False, return_indices=True, sampling=(3, 1.5)); H = ndimage.median_filter(H[tuple(k)], 3); H = ndimage.gaussian_filter(ndimage.minimum_filter(H, (3, 5)), (.6, 1.)) if inner else H; f = RectBivariateSpline(s, z, H, s=sm*H.size); return lambda u, zz: f(np.clip(-np.asarray(u, float), s0, s1), np.clip(zz, z0, z1), grid=False)
def lay(D, f, d=0., uv=1e-3):
    """деталь (u, z, h) на поверхность f глубже на d"""
    D = dict(D); D['uv'] = D['uv']*uv; return L.warp(D, lambda P: world(np.c_[P[:, :2], P[:, 2]+f(P[:, 0], P[:, 1])-d]), 1e-2)
def wall(p, f, a, b, closed=True, n=1, step=4., uv=None):
    """стенка вдоль контура от глубины a до глубины b; длинные стороны дробятся, иначе на выпуклом стекле стенка идёт по хорде"""
    p = np.asarray(p, float); q = np.vstack([p, p[:1]]) if closed else p; q = np.vstack([a_+(b_-a_)*np.arange(k)[:, None]/k for a_, b_ in zip(q[:-1], q[1:]) for k in [max(1, int(np.ceil(np.linalg.norm(b_-a_)/step)))]]+[q[-1:]]); t = np.linspace(a, b, n+1); Q = np.stack([np.c_[q, f(q[:, 0], q[:, 1])-d] for d in t]); D = L.surf(world(Q), uv=None if uv is None else uv(Q)); return D
def line(p, f, d, r, n=6): p = np.asarray(p, float); return L.tube(world(np.c_[p, f(p[:, 0], p[:, 1])-d]), r*1e-3, n)
def off(p, d, side='left'): return np.array(LineString(p).parallel_offset(d, side, join_style=1).coords)
def polys(A): return [np.array(g.exterior.coords)[:-1] for g in (A.geoms if hasattr(A, 'geoms') else [A]) if g.area > 4]
def area(A, f, d, big=30.):
    """кусок корпуса: область A (с дырами) на глубине d"""
    from side import sheet
    return L.cat([sheet(np.array(g.exterior.coords)[:-1], lambda u, z: f(u, z)-d, [np.array(i.coords)[:-1] for i in g.interiors], area=big) for g in (A.geoms if hasattr(A, 'geoms') else [A]) if g.area > 4])
def solid(D): return L.warp(D, lambda P: world(P), 1e-2)
def rim(car, i, zone, k=.5, lim=.75, w=18.):
    """тёмная подложка под загнутым краем стекла: сам край, сдвинутый внутрь на k мм. Без неё под углом видно кузов сквозь борт фонаря"""
    import shapely; D = car.smooth(i, k=3); P, N = np.asarray(D['P'], float), np.asarray(D['N'], float); m = inv(P.mean(1)*1e3); g = N.mean(1); n = frame(-m[:, 0])[1]; c = g[:, 0]*n[:, 0]-g[:, 1]*n[:, 1]; z = Polygon(zone); ins = lambda d: shapely.contains_xy(z.buffer(d), m[:, 0], m[:, 1]); ok = ~ins(-2.) | (c < lim) & ~ins(-w); return dict(P=P[ok]-N[ok]*k*1e-3, N=N[ok])
def brim(car, i):
    """край стекла без загиба: точки (u, z, h) по кругу через 2 мм"""
    b = max(L.borders(car.smooth(i, k=3)), key=lambda x: len(x[0]))[0]; return inv(L.resample(np.vstack([b, b[:1]]), .002)[:-1]*1e3)
def soft(p, sg=2.2):
    """контур из редких точек -> плавная линия со скруглёнными углами"""
    from scipy.ndimage import gaussian_filter1d
    q = np.vstack([p, p[:1]]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(t[-1]); g = np.linspace(0, t[-1], n, endpoint=False); return gaussian_filter1d(np.c_[np.interp(g, t, q[:, 0]), np.interp(g, t, q[:, 1])], sg*n/t[-1], axis=0, mode='wrap')[::2]
def nose(car, i, zone, u0, u1, k0=10.3, k1=1.3):
    """острый кончик: тёмный слой поднимается к самому стеклу, иначе под углом виден просвет между ним и краем"""
    import shapely; D = car.smooth(i, k=3); P, N = np.asarray(D['P'], float), np.asarray(D['N'], float); q = inv(P.reshape(-1, 3)*1e3); m = q.reshape(-1, 3, 3).mean(1); ok = shapely.contains_xy(Polygon(zone).buffer(-1.5), m[:, 0], m[:, 1]) & (m[:, 0] > u0); t = np.clip((q[:, 0]-u0)/(u1-u0), 0, 1); q[:, 2] -= k0+(k1-k0)*t*t*(3-2*t); return dict(P=world(q).reshape(-1, 3, 3)[ok], N=N[ok])
def light(O, name, poly, f, d=5., th=7., low=0., e=6., end=0, add=0.):
    """световод: ровная плита с мягкой кромкой; v развёртки = расстояние от края (0 край, 1 сердцевина), по нему идёт карта свечения; low: снизу край мягче"""
    import shapely; from shapely.affinity import translate
    poly = np.array(poly, float)
    if end: j = (poly[:, 0]*end).max(); poly[:, 0] += end*add*np.clip((poly[:, 0]*end-j+30)/28, 0, 1)   # торец у стыка: ближе к краю стекла
    poly = soft(poly); D = L.plate(poly, 0., -th, 1.5, step=2.5, seg=4); P = D['P']; q = P[..., :2].reshape(-1, 2); G = Polygon(poly); G = shapely.union_all([translate(G, end*k*.8) for k in range(6)]) if end else G; v = np.minimum(shapely.distance(shapely.points(q), G.exterior)/e, 1.)
    if low: b = np.asarray(poly); m = np.argsort(b[:, 0]); g = np.linspace(b[:, 0].min(), b[:, 0].max(), 200); zb = np.array([min(np.array(shapely.intersection(Polygon(poly).buffer(.01), LineString([(x, 900), (x, 1200)])).coords)[:, 1]) for x in g[1:-1]]); v = v*np.clip((q[:, 1]-np.interp(q[:, 0], g[1:-1], zb))/low, .25, 1)
    t = np.clip((-q[:, 0]-165)/75, 0, 1); v = v*(1-.5*t*t*(3-2*t))   # боковая часть светит назад слабее
    D['uv'] = np.stack([np.full(len(v), .5), np.clip(v, .01, .99)], -1).reshape(P.shape[:2]+(2,)); O.add(name, 'tail', lay(D, f, d, 1.))
def halo(q, guides, far, top=.62, k=1.3):
    """развёртка для карты свечения: ярко у световодов, гаснет с расстоянием"""
    import shapely; q = np.asarray(q, float); G = shapely.union_all([Polygon(p) for p in guides]); v = top*np.clip(1-shapely.distance(shapely.points(q[..., :2].reshape(-1, 2)), G)/far, 0, 1)**k; return np.stack([np.full(len(v), .5), np.clip(v, .01, .99)], -1).reshape(q.shape[:-1]+(2,))
def flank(A, f, guides, d=5.5, big=8., far=15.):
    """стенка кармана под стеклом: свет от световодов гаснет с расстоянием"""
    import shapely
    D = area(A, f, d, big); q = D['P'][..., :2].reshape(-1, 2); G = shapely.union_all([Polygon(p) for p in guides]); v = .62*np.clip(1-shapely.distance(shapely.points(q), G)/far, 0, 1)**1.3; D['uv'] = np.stack([np.full(len(v), .5), np.clip(v, .01, .99)], -1).reshape(D['P'].shape[:2]+(2,)); return solid(D)
def window(O, S, win, f, ribs, kind):
    """окно: рамка, стенки, отражатели с рёбрами"""
    O.add(S, 'gloss', lay(L.plate(np.array(Polygon(win).buffer(1.3, join_style=1).exterior.coords)[:-1], -1.2, -2.2, .3, holes=[ribs], hbev=.5, hz0=-16., step=4., seg=3), f))
    b = soft(np.array(Polygon(win).buffer(.5, join_style=1).exterior.coords)[:-1], 1.); O.add(S, 'lamp_seal', L.tube(world(np.c_[b, f(b[:, 0], b[:, 1])-.5]), 1.0e-3, 8, closed=True))   # чёрный шов между окном и красным стеклом
    from side import sheet
    if kind == 'gate':   # шесть горизонтальных желобов, внутрь сужаются
        p = 8.4; b = lambda u: 1064.6-.026*u; T = lambda u, z: (z-b(u))/p; h = lambda u, z: f(u, z)-10.5-2.6*(1-(2*(T(u, z)-np.floor(T(u, z)))-1)**2); u = np.linspace(-20, 320, 60)
        D = sheet(ribs, h, lines=[np.c_[u, b(u)+p*k/2+1e-3] for k in range(-2, 16)], area=22., ax=6.); D['uv'] = np.stack([D['P'][..., 1], D['P'][..., 0]], -1)*1e-3; O.add(S, 'tail_rib', solid(D)); A = Polygon(ribs).buffer(-.6)
        for k in range(8):   # блестящие нити на гребнях
            for q in [LineString(np.c_[u, b(u)+p*k]) & A]:
                if q.length > 20: q = L.resample(np.c_[np.array(q.coords), np.zeros(len(q.coords))], 6.)[:, :2]; O.add(S, 'tail_bar', L.tube(world(np.c_[q, f(q[:, 0], q[:, 1])-10.3]), .85e-3, 6))
        return
    m = lambda u: 1094.6+.014*u    # перемычка между половинами
    up = Polygon(ribs) & Polygon([(-300, 1200), (-300, m(-300)+.8), (0, m(0)+.8), (0, 1200)]); lo = Polygon(ribs) & Polygon([(-300, 900), (0, 900), (0, m(0)-.8), (-300, m(-300)-.8)]); O.add(S, 'gloss', lay(L.plate(polys(Polygon(ribs) & Polygon([(-300, m(-300)-.8), (0, m(0)-.8), (0, m(0)+.8), (-300, m(-300)+.8)]))[0], -5.5, -16, .3, step=4., seg=2), f))
    def shell(A, zc, w, dep, facet, name, cut):
        up_ = lambda u: (lambda x: x*x*(3-2*x))(np.clip((np.asarray(u, float)+28.)/14., 0, 1))          # у стыка отражатель подходит к самому стеклу
        c = lambda u, z: f(u, z)-1.6-(4.9+dep*np.clip(1-((z-zc(u))/w)**2, 0, 1))*(1-up_(u))-(facet*(1-(2*((-u-55)/33.-np.floor((-u-55)/33.))-1)**2)*(-u > 55) if facet else 0)
        for a, b, mat in ((0, 53, 'tail_rib'), (53, cut, 'tail_grid'), (cut, 300, 'chrome_dark')):
            B = A & box(-b, 900, -a if a else 10, 1200)
            for q in polys(B):
                D = sheet(q, c, lines=[np.array([(-55-33*k, 900), (-55-33*k, 1200.)]) for k in range(6)] if facet else [], area=9.); D['uv'] = (D['P'][..., [1, 0]] if mat == 'tail_rib' else D['P'][..., :2])*1e-3; O.add(name, mat, solid(D))
    shell(up, lambda u: (m(u)+1121.5)/2, 15., 8., 2.2, S+'_Indicator', 236.); shell(lo, lambda u: (m(u)+1060.5)/2, 17.5, 8., 0., S+'_Reflector', 211.)
def fender(car, O):
    S = 'Taillight'; f = field(car, (572,), ZONE, 8, 496, 984, 1172, .25); fi = field(car, (572,), ZONE, 8, 496, 984, 1172, .05, True); B = car.raw(909); w = L.borders(B)[0][0]*1e3; W = L.tps(np.c_[inv(w)], 2.); g = lambda u, z: W(np.asarray(u, float), np.asarray(z, float)); win = Polygon(WIN)
    light(O, S+'_Light', LBAND, f, end=1); light(O, S+'_Light', UBAND, f, low=6., end=1, add=3.5); b = brim(car, 572); GD = (LBAND, UBAND)
    H = (Polygon(ZONE) | Polygon(b[:, :2]).buffer(0))-Polygon(POCKET)-win; sm = Polygon(SMALL); D = area(H-sm, f, 10.); D['uv'] = halo(D['P'], GD, 13.); O.add(S, 'tail_dark', dict(solid(D), hal=1), dict(wall(ZONE, f, 1.2, 34, n=2, uv=lambda Q: halo(Q, GD, 13.)), hal=1), wall(SMALL, f, 2.4, 10.8)); O.add(S, 'tail_flank', flank(Polygon(POCKET)-win.buffer(-1.4), fi, (LBAND, UBAND), 2.6))
    r = lambda p, d: np.array(Polygon(p).buffer(d, join_style=1).exterior.coords)[:-1]
    for d, a in ((2.6, 8.2), (4.9, 9.4)):   # две тонкие линии вокруг скобы: только снаружи и снизу
        e = arc(r(LBAND, d)); O.add(S, 'tail_line', line(L.resample(np.c_[e, 0*e[:, 0]], 3.)[:, :2], f, a-1.6, .42))
    # катафот: верхняя кромка зубчиками
    t = np.linspace(REFL[-1][0], REFL2[0][0], 49)[1:-1]; top = np.c_[t, np.where(np.arange(47) % 2, 1092.6, 1091.7)]; R = L.ccw(np.vstack([L.spline(np.c_[REFL, 0*REFL[:, 0]], 60)[:, :2], top, L.spline(np.c_[REFL2, 0*REFL2[:, 0]], 40)[:, :2]])); D = L.plate(R, 0., -5., .35, step=3., seg=2); O.add(S+'_Reflex', 'tail_reflex', lay(D, f, 5.5)); O.add(S, 'tail_line', line(L.resample(np.c_[REDLINE, 0*REDLINE[:, 0]], 3.)[:, :2], f, 6.5, .55))
    z = ZONE; z = np.roll(z, -int(np.argmin(np.abs(z-(-492.6, 1101)).sum(1))), 0)
    from scipy.spatial import cKDTree; Q = np.stack([np.c_[b[:, :2], b[:, 2]-d] for d in (.3, 6., 20.)]); O.add(S, 'tail_dark', dict(L.facing(L.surf(world(Q), cv=True, uv=halo(Q, GD, 13.)), lambda P: world(np.array([[-250., 1070., -10.]]))[0]-P), hal=1)); e = low(np.array(Polygon(b[:, :2]).buffer(-.5, join_style=1).exterior.coords)[:-1]); O.add(S, 'tail_line', L.tube(world(np.c_[e, b[cKDTree(b[:, :2]).query(e)[1], 2]-1.]), .5e-3, 6))          # стенка по самому краю стекла и красная нить на нём
    for d, a, q in ((4.2, 5., .4), (8., 8., .4)):   # ступени рамки вдоль нижнего края
        c = np.array(Polygon(ZONE).buffer(-d, join_style=1).exterior.coords)[:-1]; c = LineString(low(c)); c = c-Polygon(SMALL).buffer(2.) if d > 2 else c
        for g_ in (c.geoms if hasattr(c, 'geoms') else [c]):
            if g_.length > 15: O.add(S, 'tail_line', line(np.array(g_.coords), f, a, q))
    # прозрачная рифлёная вставка снизу
    O.add(S, 'tail_line', L.tube(world(np.c_[SMALL, f(SMALL[:, 0], SMALL[:, 1])-1.6]), .55e-3, 6, closed=True)); q = L.inset(SMALL, 1.5); O.add(S, 'chrome', L.tube(world(np.c_[q, f(q[:, 0], q[:, 1])-2.]), .35e-3, 6, closed=True)); O.add(S, 'tail_dark', lay(L.plate(SMALL, -2.2, -3, .2, holes=[L.inset(SMALL, 3.)], hbev=.3, hz0=-9., step=4., seg=2), f)); O.add(S+'_Reverse', 'tail_grid', lay(L.gridfill(L.inset(SMALL, 2.6), step=3., z=0.), f, 6.5))
    J = [(s0, z) for z, s0 in zip(np.linspace(984, 1166, 12), np.interp(np.linspace(984, 1166, 12), [984, 1059, 1120, 1166], [22, 19, 14, 11]))]; G = np.stack([pl(*[(a-k, z) for a, z in J]) for k in (0, 14, 28)]); O.add(S, 'lamp_seal', L.facing(L.surf(world(np.concatenate([G, np.full(G.shape[:2]+(1,), -66.)], -1))), (1, -.4, 0)))   # дно стыка с крышкой
    ribs = np.array(win.buffer(-1.).exterior.coords)[:-1]; window(O, S, WIN, g, ribs, 'fender')
def low(c):
    """часть контура вдоль нижнего и наружного края, от стыка до верхнего угла"""
    c = L.ccw(c); i = int(np.argmin(np.abs(c-(-17.5, 988)).sum(1))); c = np.roll(c, -i, 0)[::-1]; c = np.vstack([c[-1:], c[:-1]]); k = int(np.argmin(np.abs(c-(-489, 1112)).sum(1))); c = L.resample(np.c_[c[:k+1], 0*c[:k+1, 0]], 3.)[:, :2]; from scipy.ndimage import gaussian_filter1d; return gaussian_filter1d(c, 4., axis=0, mode='nearest')
def arc(c):
    """наружная часть обвода скобы: от стыка по низу и вверх до верхнего конца"""
    c = L.ccw(c); i = int(np.argmin(np.abs(c-(-17, 1012)).sum(1))); c = np.roll(c, -i, 0)[::-1]; c = np.vstack([c[-1:], c[:-1]]); k = int(np.argmin(np.abs(c-(-360, 1109)).sum(1))); return c[:k+1]
def inv(P):
    """м*1e3 -> (u, z, h)"""
    P = np.asarray(P, float); q = np.c_[P[:, 0], -P[:, 1]]; g = np.linspace(-460, 560, 2000); C = frame(g)[0]; s = g[((q[:, None]-C[None])**2).sum(-1).argmin(1)]
    for _ in range(8): c0, n = frame(s); t = np.c_[-n[:, 1], n[:, 0]]; s = s+np.clip(((q-c0)*t).sum(1)/(((frame(s+.5)[0]-c0)*t).sum(1)/.5), -20, 20)
    c0, n = frame(s); return np.c_[-s, P[:, 2], ((q-c0)*n).sum(1)]
def gate(car, O):
    S = 'Taillight_Gate'; f0 = field(car, (1315,), ZONE_G, -412, 12, 986, 1164, .25); fi = field(car, (1315,), ZONE_G, -412, 12, 986, 1164, .05, True)
    def f(u, z): k = np.clip((np.asarray(u, float)-388)/9, 0, 1); k = k*k*(3-2*k); return f0(np.minimum(u, 400.), z)*(1-k)+fi(u, z)*k          # у самого кончика сглаживающий сплайн улетает: берём плотный
    w = L.borders(car.raw(1317))[0][0]*1e3; W = L.tps(inv(w), 2.); g = lambda u, z: W(np.asarray(u, float), np.asarray(z, float)); win = Polygon(WIN_G)
    light(O, S+'_Light', LBAND_G, f, end=-1); light(O, S+'_Light', UBAND_G, f, low=9., end=-1, add=3.); GD = (LBAND_G, UBAND_G); K = Polygon(POCKET_G); H = (Polygon(ZONE_G)-K-win) & box(-60, 900, 345, 1300); D = area(H, f, 10.3); D['uv'] = halo(D['P'], GD, 13.); r_ = rim(car, 1315, ZONE_G); r_['uv'] = halo(inv(r_['P'].reshape(-1, 3)*1e3), GD, 13.).reshape(r_['P'].shape[:2]+(2,)); O.add(S, 'tail_dark', dict(solid(D), hal=1), dict(wall(ZONE_G, f, 1.2, 34, n=2, uv=lambda Q: halo(Q, GD, 13.)), hal=1), dict(r_, hal=1), nose(car, 1315, ZONE_G, 343., 392.))
    e = L.spline(np.c_[BEZEL, 0*BEZEL[:, 0]], 90)[:, :2]; B = Polygon(np.vstack([e, [(284, 1058), (272, 1100)]])).buffer(0)-K-win; O.add(S, 'tail_bezel', solid(area(B, f, 7.6, 12.)), wall(e, f, 7.6, 10.6, closed=False)); q = np.array(K.exterior.coords)[:-1]; q = np.roll(q, -int(np.argmin(np.abs(q-(277, 1100.4)).sum(1))), 0); q = L.spline(np.c_[q, 0*q[:, 0]], 1500)[:, :2]; q = q[(q[:, 0] > 280)]; O.add(S, 'tail_line', line(L.resample(np.c_[q, 0*q[:, 0]], 1.5)[:, :2], f, 7.3, .5))
    tip = Polygon([(271, 1130), (271, 1100), (297, 1054), (297, 1030), (340, 1030), (340, 1130)]); O.add(S, 'tail_flank', flank(K-win.buffer(-1.4)-tip, fi, (LBAND_G, UBAND_G), 2.6)); O.add(S, 'tail_dark', solid(area((K & tip)-win.buffer(-1.4), fi, 2.6, 5.)))
    ribs = np.array((win.buffer(-1.) & Polygon([(-20, 900), (290, 900), (290, 1048), (284, 1056), (257, 1100), (250, 1200), (-20, 1200)])).exterior.coords)[:-1]; window(O, S, WIN_G, g, ribs, 'gate')
def main(car, O, ic):
    class T:   # левая деталь плюс зеркальная правая
        def add(self, n, m, *D):
            for d in D:
                d = dict(d) if 'uv' in d else dict(d, uv=np.zeros(d['P'].shape[:2]+(2,)))
                if not d.pop('hal', 0) and m == 'tail_dark': d['uv'] = d['uv']*0+[.5, .01]          # без ореола
                a, _, b = n.partition('_Gate'); q = 'Taillight'+('_Gate' if '_Gate' in n else ''); r = n[len(q):]; O.add(q+'_L'+r, m, d); O.add(q+'_R'+r, m, L.mirror(d))
    t = T(); fender(car, t); gate(car, t)
