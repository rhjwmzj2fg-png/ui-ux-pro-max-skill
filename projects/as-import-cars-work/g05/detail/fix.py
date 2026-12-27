"""мелкие правки деталей BMW, которые не относятся ни к одному узлу"""
import numpy as np, lib as L
TAKES = (825, 826)
# внутренняя стенка передней арки: у BMW плоская заслонка торчала углом под бампером
ARCH = [(-590, 262), (-493, 503), (-356, 753), (206, 814), (412, 503), (379, 193), (-440, 193), (-456, 262)]
def main(c, O, ic):
    D = L.put(L.flat(L.ccw(np.array(ARCH, float)*1e-3)), L.F((0, -.605, 0), (1, 0, 0), (0, 0, 1))); O.add('Cladding', 'plastic_ext', D); O.add('Cladding', 'plastic_ext', L.mirror(D))
