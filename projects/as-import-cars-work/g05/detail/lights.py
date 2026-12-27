# Состояния света: какие материалы и с какой силой горят. Одна таблица для рендера и для сайта (в браузере это emissiveIntensity).
# on=drl,beam,tail,brake,blink   dome=0|1 (потолочные лампы)   amb=#rrggbb:сила (контурная подсветка)
ON = {'drl': {'drl': 5., 'drl_edge': 2.5, 'drl_led': 5., 'lamp_mark': 3.}, 'beam': {'lamp_beam': 6., 'fog_refl': .72},
      'tail': {'tail': .9, 'tail_flank': .18, 'tail_line': .018, 'tail_dark': .315}, 'brake': {'brake': 1.6}, 'blink': {'blinker': 5.}}
REST = {'lamp_mark': .05}                                                              # едва видны и при выключенном свете
DOME = {'lamp': 1.15, 'lamp_rim': .60, 'lamp_gold': .13, 'lamp_hot': 6., 'lamp_lens': .10}
AMBIENT = {'ambient': (1.25, 0.), 'ambient_core': (3.2, .30), 'ambient_wash': (14., 0.)}   # сила, доля белого
def levels(on='', dome=True, amb=None):
    """материал -> (сила свечения, цвет или None)"""
    R = {m: (REST.get(m, 0.), None) for d in ON.values() for m in d}
    for q in [q for q in on.split(',') if q]: R.update({m: (v, None) for m, v in ON[q].items()})
    R.update({m: (v*float(dome), None) for m, v in DOME.items()})
    c, k = (amb.split(':')+['1'])[:2] if amb else (None, 1); h = [int(c[i:i+2], 16)/255 for i in (1, 3, 5)] if c else None
    R.update({m: (v*float(k), None if h is None else '#%02x%02x%02x' % tuple(int(round(255*(x+(1-x)*w))) for x in h)) for m, (v, w) in AMBIENT.items()}); return R
def apply(M, on='', dome=True, amb=None):
    """M: имя -> материал Blender"""
    import mats
    for m, (v, c) in levels(on, dome, amb).items():
        if m not in M: continue
        I = M[m].node_tree.nodes['Principled BSDF'].inputs; I['Emission Strength'].default_value = v
        if m in AMBIENT: I['Emission Color'].default_value = mats.srgb(c or {'ambient': '#0b18ff', 'ambient_core': '#4a5cff', 'ambient_wash': '#0b18ff'}[m])
