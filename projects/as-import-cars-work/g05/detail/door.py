# Передняя дверь изнутри: карта, ручка, клавиши, подлокотник со строчкой, световая полоса, динамики.
import numpy as np, lib as L, geo
from dash import sew
m = .001; TAKES = tuple(range(111, 241))
MAT = {116: ('dash_top', 4), 121: ('plastic', 4), 120: ('alu', 5), 156: ('black', 3), 114: ('leather', 4), 119: ('leather', 4), 124: ('leather_smooth', 4), 163: ('rubber', 2), 123: ('alu', 4), 118: ('dash_low', 4), 122: ('plastic', 4), 128: ('dash_low', 4), 129: ('plastic', 3), 130: ('plastic', 3), 134: ('dash_low', 4), 125: ('plastic', 4), 131: ('speaker', 3), 161: ('button', 3), 218: ('button', 3), 219: ('button', 3), 202: ('button', 3), 186: ('button', 3), 201: ('button', 3), 133: ('button', 4), 140: ('button', 4), 141: ('button', 4), 142: ('button', 4), 144: ('button', 4), 137: ('chrome', 2), 138: ('chrome', 2), 149: ('button', 4), 152: ('button', 4), 143: ('alu', 4), 221: ('button', 4), 183: ('black', 2), 151: ('plastic', 3), 159: ('plastic', 3), 170: ('black', 1), 173: ('black', 1), 111: ('rubber', 2), 112: ('rubber', 2), 113: ('rubber', 2), 115: ('rubber', 2), 117: ('rubber', 2)}
def main(car, O, ic):
    for i, (k, s) in MAT.items(): O.add('DoorF_L', k, car.smooth(i, k=s))
