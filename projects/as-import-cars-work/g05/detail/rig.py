# Подвижные части: оси и углы из официального файла BMW (main.rca, Logic_Car.lua). Координаты в метрах: x назад, y вправо, z вверх.
import numpy as np
# имя узла: (точка на оси, направление оси, угол открытия в градусах, начала имён объектов, объекты, которые прячутся при открытии)
PARTS = {
    'DoorF_L': ((.60806, -.94942, .72858), (0, 0, 1), -63., ('DoorF_L', 'Mirror_L', 'Ambient_DoorF_L', 'Door_Icons_L'), ('Gap_Fender_L', 'Gap_Door_L')),
    'DoorF_R': ((.60806, .94942, .72858), (0, 0, 1), 63., ('DoorF_R', 'Mirror_R', 'Ambient_DoorF_R', 'Door_Icons_R'), ('Gap_Fender_R', 'Gap_Door_R')),
    'DoorB_L': ((1.73050, -.95962, .86189), (0, 0, 1), -65., ('DoorB_L', 'Ambient_DoorB_L', 'Door_Icons_BL'), ('Gap_Door_L', 'Gap_Quarter_L')),
    'DoorB_R': ((1.73050, .95962, .86189), (0, 0, 1), 65., ('DoorB_R', 'Ambient_DoorB_R', 'Door_Icons_BR'), ('Gap_Door_R', 'Gap_Quarter_R')),
    'Tailgate': ((3.24635, 0, 1.65838), (0, 1, 0), -73., ('Tailgate', 'Taillight_Gate', 'Badge_X5', 'Badge_Type', 'Badge_40i', 'Badge_Gate', 'Camera_R', 'Plate_R', 'Plate_Light', 'Lamp_Rear_High', 'Glass_Tail', 'Wiper_Rear'), ('Gap_Gate',)),
    'Hood': ((.32648, 0, 1.17607), (0, 1, 0), 40., ('Hood', 'Badge_Hood'), ()),
    'Flap': ((3.01172, .92, 1.051), (0, 0, 1), -95., ('Flap',), ('Gap_Flap',)),
}
FIXED = ('Tailgate_Low', 'Flap_In')                         # нижняя створка багажника остаётся на месте, как в файле BMW
# тяги ограничителей: объект -> (дверь, точка на стойке, щель в двери); тяга поворачивается вокруг точки так, чтобы смотреть в щель
AIM = {'Stay_F_L': ('DoorF_L', (.636, -.900, .755), (.668, -.900, .755)), 'Stay_F_R': ('DoorF_R', (.636, .900, .755), (.668, .900, .755)), 'Stay_B_L': ('DoorB_L', (1.760, -.905, .755), (1.792, -.905, .755)), 'Stay_B_R': ('DoorB_R', (1.760, .905, .755), (1.792, .905, .755))}
def aim(name, k):
    """поворот тяги при доле открытия k -> (точка, матрица 3x3)"""
    d, p, q = AIM[name]; o, a, deg = PARTS[d][:3]; o, p, q = (np.array(v, float) for v in (o, p, q)); r = turn(o, a, deg*k)@(q-o)+o; f = lambda v: np.arctan2(v[1], v[0]); return p, turn(p, (0, 0, 1), np.degrees(f(r-p)-f(q-p)))
def member(name, part): return any(name.startswith(q) for q in PARTS[part][3]) and not any(name.startswith(q) for q in FIXED)
def turn(o, a, deg):
    """матрица поворота вокруг оси"""
    a = np.asarray(a, float); a = a/np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def pose(O, spec):
    """открыть части в собранной машине: spec = 'DoorF_L:1,DoorB_L:.5' (доля от полного угла)"""
    for s in [q for q in spec.split(',') if q]:
        p, k = (s.split(':')+['1'])[:2]; o, a, deg, _, hide = PARTS[p]; R = turn(o, a, deg*float(k)); o = np.array(o, float)
        for n in list(O.d):
            if float(k) > .001 and any(n.startswith(h) for h in hide): O.d.pop(n); continue
            if AIM.get(n, ('',))[0] == p: q, A = aim(n, float(k)); O.d[n] = {m: [((np.asarray(t[0], float)-q)@A.T+q, np.asarray(t[1], float)@A.T)+tuple(t[2:]) for t in l] for m, l in O.d[n].items()}; continue
            if member(n, p): O.d[n] = {m: [((np.asarray(t[0], float)-o)@R.T+o, np.asarray(t[1], float)@R.T)+tuple(t[2:]) for t in l] for m, l in O.d[n].items()}
