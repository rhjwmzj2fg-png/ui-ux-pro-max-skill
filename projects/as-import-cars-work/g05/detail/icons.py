# Значки и надписи на кнопках: свои векторные рисунки по знакам ISO, шрифт Barlow (OFL). python icons.py <папка> -> icons.png + icons.json
import json, sys, os, subprocess
W = '#eceae6'; S = f'fill="none" stroke="{W}" stroke-linecap="round" stroke-linejoin="round"'; K = 40  # px на мм
def t(s, h, w=600, c=W, x=None, y=None, sp=0, a='middle', f='bsc'): return f'<text x="{x if x is not None else "50%"}" y="{y}" text-anchor="{a}" font-family="{f}" font-weight="{w}" font-size="{h/.7:.3f}" letter-spacing="{sp}" fill="{c}">{s}</text>'
def text(s, h, w, weight=600, c=W, sp=.02): return (w, h*1.5, t(s, h, weight, c, y=h*1.25, sp=sp))
def two(a, b, h, w, gap=.55, weight=600, c=W): return (w, h*2+gap+h*.5, t(a, h, weight, c, y=h*1.25, sp=.02)+t(b, h, weight, c, y=h*2.25+gap, sp=.02))
wave = lambda x, y, h, a=.38: f'M{x} {y}c{a} {-h*.17} {a} {-h*.33} 0 {-h*.5}s{-a} {-h*.33} 0 {-h*.5}'
arrow = lambda x, y, dx, dy, s=.55: (lambda n, ux, uy: f'M{x} {y}l{dx} {dy}m{-ux*s-uy*s*.8} {-uy*s+ux*s*.8}L{x+dx} {y+dy}l{-ux*s+uy*s*.8} {-uy*s-ux*s*.8}')((dx*dx+dy*dy)**.5, dx/(dx*dx+dy*dy)**.5, dy/(dx*dx+dy*dy)**.5)
tri_up = lambda x, y, s, c: f'<path d="M{x-s} {y+s*.75}L{x} {y-s*.75}L{x+s} {y+s*.75}Z" fill="{c}"/>'
tri_dn = lambda x, y, s, c: f'<path d="M{x-s} {y-s*.75}L{x} {y+s*.75}L{x+s} {y-s*.75}Z" fill="{c}"/>'
seat = f'<path d="M2.0 1.0c.75-.3 1.45 0 1.7.8l1.35 4.1 2.5.35c.75.1 1.15.6 1.05 1.2-.1.5-.5.8-1.1.8H4.6c-.8 0-1.35-.4-1.6-1.15L1.35 2.3c-.2-.65.1-1.1.65-1.3z" fill="{W}"/>'
fan = lambda x, y, r, c: f'<g transform="translate({x} {y}) scale({r})">'+''.join(f'<path transform="rotate({a})" d="M0-.12C-.55-.3-.6-1 0-1c.5 0 .55.5.12.88z" fill="{c}"/>' for a in (0, 90, 180, 270))+f'<circle r=".16" fill="{c}"/></g>'
person = f'<circle cx="2.1" cy="1.1" r=".85" fill="{W}"/><path d="M1.1 2.5c.7-.35 1.5-.1 1.75.6l.75 2 1.9.1c.4 0 .7.2.8.6l.55 2.1-.9.25-.55-1.7-2.5-.05c-.5 0-.85-.25-1.05-.7L.8 3.6c-.15-.5 0-.9.3-1.1z" fill="{W}"/>'
D = '#2b2c2e'  # тёмный знак на серебристых клавишах
I = {
 'seatheat': (9, 9, seat+f'<path d="{wave(5.6, 5.2, 3.6)}{wave(6.9, 5.2, 3.6)}{wave(8.2, 5.2, 3.6)}" {S} stroke-width=".5"/>'),
 'defrost': (8, 6, f'<path d="M.6 1.7C2.7.5 5.3.5 7.4 1.7L6.2 4.9C4.7 4.3 3.3 4.3 1.8 4.9Z" {S} stroke-width=".5"/><path d="{wave(2.7, 5.7, 3.3, .3)}{wave(4, 5.7, 3.5, .3)}{wave(5.3, 5.7, 3.3, .3)}" {S} stroke-width=".42"/>'),
 'reardef': (8, 6, f'<rect x="1" y=".6" width="6" height="4.3" rx=".7" {S} stroke-width=".5"/><path d="{wave(2.7, 5.7, 3.7, .3)}{wave(4, 5.7, 3.7, .3)}{wave(5.3, 5.7, 3.7, .3)}" {S} stroke-width=".42"/>'),
 'airflow': (9.4, 8.4, person+f'<path d="{arrow(8.8, 1.4, -4.3, .2)}{arrow(8.8, 5.6, -2.1, 1.7)}" {S} stroke-width=".55"/>'),
 'recirc': (11, 5.4, f'<path d="M.7 4.1c-.2-1 .2-1.6 1.2-1.8l1.5-.25C4.4 1.1 5.2.7 6.2.7h.7c1 0 1.7.5 2.4 1.4.7.15 1 .55 1 1.2v.8" {S} stroke-width=".5"/><circle cx="2.7" cy="4.2" r=".75" {S} stroke-width=".5"/><circle cx="8.3" cy="4.2" r=".75" {S} stroke-width=".5"/><path d="M3.9 4.1h2.9M7.2 2.9c0-.7-.5-1.1-1.2-1.1h-.6M6.1 1.1l-.8.7.8.7" {S} stroke-width=".42"/>'),
 'hazard': (11, 10, '<path d="M5.5.9L10.1 9H.9Z" fill="none" stroke="#ff2a22" stroke-width="1" stroke-linejoin="round"/><path d="M5.5 4.1L7.6 7.6H3.4Z" fill="none" stroke="#ff2a22" stroke-width=".85" stroke-linejoin="round"/>'),
 'safety': (11, 11, f'<circle cx="5.5" cy="5.5" r="4.9" fill="none" stroke="#dff3c8" stroke-width=".65"/><path d="M4.1 3.0c.15-.75.6-1 1.4-1s1.25.25 1.4 1l.15 1.6-.1 3.2c-.05.8-.5 1.1-1.45 1.1s-1.4-.3-1.45-1.1l-.1-3.2z" fill="{W}"/><path d="M4.4 4.3c.7-.3 1.5-.3 2.2 0l-.2.85c-.6-.2-1.2-.2-1.8 0zM4.55 7.2c.6.2 1.3.2 1.9 0l.1.7c-.7.25-1.4.25-2.1 0z" fill="#101012"/>'),
 'temp': (4, 7.4, tri_up(2, 1.3, 1.25, '#c96a1e')+tri_dn(2, 6.1, 1.25, '#2f63a8')),
 'fanl': (11, 7.6, fan(3.4, 2.4, 1.9, D)+t('OFF', 1.7, 600, D, x=3.4, y=7.2)+tri_up(8.9, 1.5, 1.2, D)+tri_dn(8.9, 6.1, 1.2, D)), 'fanr': (11, 7.6, fan(7.6, 2.4, 1.9, D)+t('OFF', 1.7, 600, D, x=7.6, y=7.2)+tri_up(2.1, 1.5, 1.2, D)+tri_dn(2.1, 6.1, 1.2, D)),
 'max': text('MAX', 2.7, 9), 'rear': text('REAR', 2.7, 10), 'auto': text('AUTO', 2.9, 11), 'maxac': two('MAX', 'A/C', 2.7, 9), 'menuac': two('MENU', 'A/C', 2.35, 12, weight=500, c=D),
 'mode': text('MODE', 2.2, 10, 500), 'band': text('BAND', 2.2, 10, 500), 'vol': (6, 6, t('VOL', 1.45, 600, y=2.0)+f'<circle cx="3" cy="4.35" r="1.0" {S} stroke-width=".3" stroke-dasharray="4.9 1.4" stroke-dashoffset="-5.4"/><path d="M3 3.0v1.2" {S} stroke-width=".3"/>'),
 'prev': (8, 4, f'<path d="M1.2.7v2.6M4.1.7L1.6 2l2.5 1.3zM6.9.7L4.4 2l2.5 1.3z" {S} stroke-width=".45"/>'), 'next': (8, 4, f'<path d="M6.8.7v2.6M3.9.7L6.4 2 3.9 3.3zM1.1.7L3.6 2 1.1 3.3z" {S} stroke-width=".45"/>'),
}
I.update({
 'plus': (4, 4, f'<path d="M2 .5v3M.5 2h3" {S} stroke-width=".62" stroke-linecap="butt"/>'), 'minus': (4, 4, f'<path d="M.5 2h3" {S} stroke-width=".62" stroke-linecap="butt"/>'), 'plusd': (4, 4, '<path d="M2 .5v3M.5 2h3" fill="none" stroke="#1c1d1f" stroke-width=".5"/>'), 'minusd': (4, 4, '<path d="M.5 2h3" fill="none" stroke="#1c1d1f" stroke-width=".5"/>'),
 'mic': (6, 8, f'<rect x="1.9" y=".4" width="2.2" height="4.3" rx="1.1" fill="{W}"/><path d="M.9 3.2v.6a2.1 2.1 0 0 0 4.2 0v-.6M3 6v1.4M1.7 7.4h2.6" {S} stroke-width=".5"/>'),
 'list': (8, 6, f'<path d="M2.5 .9h5M2.5 3h5M2.5 5.1h5" {S} stroke-width=".85" stroke-linecap="butt"/><path d="M.5 .9h1.1M.5 3h1.1M.5 5.1h1.1" {S} stroke-width=".85" stroke-linecap="butt"/>'),
 'phone': (7, 6.4, f'<path d="M.9 5.6C.6 3.6 2.9 1.2 5.4.8c.5-.05.8.15.95.6l.3 1c.1.4-.05.7-.45.85l-1 .35c-.35.1-.65 0-.85-.3l-.2-.4C3.300 3.300 2.700 3.900 2.400 4.700l.45.3c.3.2.4.5.25.85l-.35.8c-.15.35-.5.5-.9.4-.45-.1-.85-.7-.95-1.45z" fill="{W}"/>'),
 'tril': (3, 3, '<path d="M2.4.4v2.200L.6 1.500z" fill="#1c1d1f"/>'), 'trir': (3, 3, '<path d="M.6.4v2.200L2.400 1.500z" fill="#1c1d1f"/>'),
 'resume': text('RESUME', 2.3, 14, 500), 'cancel': text('CANCEL', 2.3, 13, 500), 'set': text('SET', 2.4, 8, 500), 'lim': (13, 5, t('LIM', 2.4, 500, x=8.6, y=3.75, sp=.02)+f'<path d="M3.600 3.700A1.750 1.750 0 1 1 5.100 2.300M3.300 2.300L2.300 1.300" {S} stroke-width=".42"/>'),
 'spd': (6, 6, f'<path d="M1.300 4.600A2.300 2.300 0 1 1 4.700 4.600M3 3L4.300 1.700" {S} stroke-width=".45"/><circle cx="3" cy="3" r=".4" fill="{W}"/>'), 'dist': (4, 8, f'<path d="M1.100 1.500h1.800M2 .6v1.800M1.100 6.500h1.800M3.300 3.200A1.200 1.200 0 0 0 3.300 4.900" {S} stroke-width=".42" stroke-linecap="butt"/>'),
 'horn': (12, 8, f'<path d="M1 2.600v2.600h1.600c2.200 0 4.400.5 6.800 2V.6C7 2.100 4.800 2.600 2.600 2.600zM10.300 .5v6.800M3.200 5.300l.6 2h1.900l-.5-1.800" {S} stroke-width=".55"/>'), 'airbag': text('AIRBAG', 4.6, 30, 500, sp=.12), 'bc': (13, 5, t('BC', 2.6, 500, x=8.4, y=3.8)+f'<path d="M2.400 1.300v2.500L4.700 2.550z" {S} stroke-width=".42"/>'),
})
I.update({
 'fogf': (9, 6, f'<path d="M5.700 .9h1.100a2.100 2.100 0 0 1 0 4.200H5.700zM4.700 1.200L.9 2.100M4.700 3L.9 3.900M4.700 4.800L.9 5.500M2.900 .5c-.9 1 .9 1.600 0 2.600s.9 1.600 0 2.600" {S} stroke-width=".5"/>'),
 'fogr': (9, 6, f'<path d="M3.300 .9H2.200a2.100 2.100 0 0 0 0 4.200h1.100zM4.300 1.200h3.800M4.300 3h3.800M4.300 4.800h3.800M6.200 .5c-.9 1 .9 1.600 0 2.600s.9 1.600 0 2.600" {S} stroke-width=".5"/>'),
 'low': (9, 6, f'<path d="M5.300 .9h1.200a2.100 2.100 0 0 1 0 4.200H5.300zM4.300 1L.7 1.900M4.300 2.250L.7 3.150M4.300 3.500L.7 4.400M4.300 4.750L.7 5.600" {S} stroke-width=".5"/>'),
 'park': (12, 6, f'<path d="M4.700 1.200v3.600H4a1.800 1.800 0 0 1 0-3.600zM7.300 1.200v3.600H8a1.800 1.800 0 0 0 0-3.600zM1.500 1.300L.6 .9M1.300 3H.4M1.500 4.700l-.9.4M10.500 1.300l.9-.4M10.700 3h.9M10.500 4.700l.9.4" {S} stroke-width=".48"/>'),
 'autol': (15, 6, t('A', 4.2, 500, x=2.800, y=5.100)+f'<g transform="translate(5.500 0)"><path d="M5.300 .9h1.200a2.100 2.100 0 0 1 0 4.200H5.300zM4.300 1L.7 1.900M4.300 2.250L.7 3.150M4.300 3.500L.7 4.400M4.300 4.750L.7 5.600" {S} stroke-width=".5"/></g>'),
 'high': (9, 6, f'<path d="M5.300 .9h1.200a2.100 2.100 0 0 1 0 4.200H5.300zM4.300 1.100H.7M4.300 2.370H.7M4.300 3.630H.7M4.300 4.900H.7" {S} stroke-width=".5"/>'),
 'wiper': (10, 7, f'<path d="M1 2.200C3.500 .6 6.500 .6 9 2.200L7.700 5.900C6 5 4 5 2.300 5.900zM5 5.300L3.400 2.200" {S} stroke-width=".5"/>'), 'wash': (10, 8, f'<path d="M1 4.200C3.500 2.600 6.500 2.600 9 4.200L7.700 7.400C6 6.600 4 6.600 2.300 7.400zM5 6V2.400M5 2.400C4.600 1.500 3.900 1 3 .9M5 2.400C5.400 1.500 6.100 1 7 .9" {S} stroke-width=".48"/>'), 'aw': text('A', 3, 4, 500),
 'off0': text('0', 4.4, 5, 500), 'led': (4, 2, '<rect x=".5" y=".6" width="3" height=".8" rx=".4" fill="#7dff9a"/>'),
 'sunhi': (6, 6, f'<circle cx="3" cy="3" r="1.050" fill="{W}"/><path d="M3 .5v.8M3 4.700v.8M.5 3h.8M4.700 3h.8M1.230 1.230l.56.56M4.210 4.210l.56.56M1.230 4.770l.56-.56M4.210 1.790l.56-.56" {S} stroke-width=".42"/>'),
 'sunlo': (5, 5, f'<circle cx="2.500" cy="2.500" r=".7" fill="{W}"/><path d="M2.500 .9v.3M2.500 3.800v.3M.9 2.500h.3M3.800 2.500h.3M1.370 1.370l.2.2M3.430 3.430l.2.2M1.370 3.630l.2-.2M3.430 1.570l.2-.2" {S} stroke-width=".38"/>'),
})
I.update({   # двери
 'lockopen': (10, 7, f'<rect x=".8" y="2.700" width="5" height="3.700" rx=".5" {S} stroke-width=".68"/><rect x="2.850" y="3.950" width=".95" height="1.150" rx=".2" fill="{W}"/><path d="M5 2.700C5.100 1.300 6.200 .75 7.500 .75S9.400 1.500 9.200 2.800" {S} stroke-width=".68"/>'),
 'lockclosed': (7, 8, f'<rect x=".8" y="3.500" width="5" height="3.700" rx=".5" {S} stroke-width=".68"/><rect x="2.850" y="4.750" width=".95" height="1.150" rx=".2" fill="{W}"/><path d="M1.700 3.500V2.300a1.600 1.600 0 0 1 3.200 0v1.200" {S} stroke-width=".68"/>'),
 'win': (9, 7, f'<path d="M1.100 6.200V3.100C1.900 1.700 3.300 .8 5 .8h2.900v5.400z" {S} stroke-width=".55"/><path d="M1.300 3.500C2 1.900 3.300 1.050 5 1.050h2.700v2.450z" fill="{W}" opacity=".82"/><path d="M4.900 1.700v3.600M4 2.500l.9-.95.9.95M4 4.600l.9.95.9-.95" fill="none" stroke="#050506" stroke-width="1.150" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/><path d="M4.900 1.700v3.600M4.100 2.500l.8-.85.8.85M4.100 4.600l.8.85.8-.85" {S} stroke-width=".42"/>'),
 'seat2': (9, 8, f'<path d="M1.200 1.300C1.100 .5 2.300 .35 2.500 1.100L3.300 5.200L6.500 4.300C7.600 4 8.100 4.700 7.700 5.600C7.450 6.200 7 6.550 6.300 6.700L2.300 7.300z" {S} stroke-width=".72"/>'+t('2', 3.1, 600, x=5.550, y=3.650)),
 'mirr': (8, 5.6, f'<path d="M2.500 .9h4c.6 0 .85.35.7.9l-.6 1.800c-.15.5-.5.75-1 .75H1.500c-.5 0-.75-.3-.6-.75L1.500 1.700c.15-.5.500-.8 1-.8z" {S} stroke-width=".55"/><path d="M1.400 4.400v.7" {S} stroke-width=".8"/>'),
 'arr': (3, 2, f'<path d="M.5 1.500L1.500 .5L2.500 1.500" {S} stroke-width=".5"/>'),
 'fold': (8, 7, f'<g transform="translate(0 .55)"><path d="M2.600 2.100h3.300c.5 0 .75.3.6.800l-.5 1.500c-.12.4-.4.6-.85.6H1.700c-.45 0-.65-.25-.5-.65l.5-1.500c.13-.45.45-.75.9-.75z" {S} stroke-width=".52"/><path d="M1.500 5v.7M4.400 .6h1.900c.7 0 1.100.4 1.100 1.050M5.300 0L4.500 .6l.8.6" {S} stroke-width=".48"/></g>'),
 'trunk': (11, 7, f'<path d="M.8 5.800c.2-1.700 1.200-2.200 3-2.400C4.900 2.200 5.900 1.900 7.300 1.900M7.300 1.900L10.200 .8M7.300 1.900l1.500 1.700c.4.500.5 1.200.4 2.200H.8" {S} stroke-width=".52"/><circle cx="2.900" cy="5.900" r=".8" fill="{W}"/><circle cx="7.300" cy="5.900" r=".8" fill="{W}"/>'),
 'kset': text('SET', 3.5, 10, 500), 'k1': text('1', 3.5, 4, 500), 'k2': text('2', 3.6, 4, 500), 'ledg': (3, 2, '<rect x=".3" y=".5" width="2.400" height="1" rx=".5" fill="#a6ff5a"/>'),
})
I.update({   # консоль
 'start': (13, 13, ''.join(t(q, 2.75, 600, x=6.5, y=y, sp=.03) for q, y in (('START', 3.9), ('ENGINE', 7.85), ('STOP', 11.8)))), 'startd': (13, 13, ''.join(t(q, 2.75, 600, '#3a3b3d', x=6.5, y=y, sp=.03) for q, y in (('START', 3.9), ('ENGINE', 7.85), ('STOP', 11.8)))),
 'sport': text('SPORT', 3.0, 13, 500), 'comfort': text('COMFORT', 3.0, 18, 500), 'ecopro': text('ECO PRO', 3.0, 17, 500), 'adaptive': text('ADAPTIVE', 3.0, 18, 500), 'autoh': text('AUTO H', 3.0, 15, 500),
 'home': text('HOME', 3.0, 12, 500), 'map': text('MAP', 3.0, 10, 500), 'nav': text('NAV', 3.0, 10, 500), 'media': text('MEDIA', 3.0, 13, 500), 'back': text('BACK', 3.0, 12, 500), 'option': text('OPTION', 3.0, 15, 500),
 'dsc': (14, 6.5, f'<path d="M1.700 2.900L2.300 1.250C2.450 .85 2.700 .7 3.100 .7H5.300C5.700 .7 5.950 .85 6.100 1.250L6.700 2.900M1.350 2.900H7.050V4.300H1.350zM1.900 4.300v.7M6.500 4.300v.7" {S} stroke-width=".5"/><path d="M2.300 5.300c-.6.35.6.6 0 .95M6.100 5.300c-.6.35.6.6 0 .95" {S} stroke-width=".42"/>'+t('OFF', 2.700, 500, x=10.900, y=4.600)),
 'cam': (9, 6, f'<path d="M3.500 1.200h4c.4 0 .7.3.7.7v1.600c0 .4-.3.7-.7.7h-4c-.4 0-.7-.3-.7-.7V1.900c0-.4.3-.7.7-.7zM2.800 2.300L.8 1.500v2.700l2-.8M5.900 4.200v1h-1.300" {S} stroke-width=".52"/>'),
 'pdc': (9, 7, t('P', 3.700, 600, x=1.900, y=4.700)+f'<path d="M4.100 1.500c.7.900.7 2.300 0 3.200M5.200 1.100c.95 1.150.95 3 0 4.100M6.300 .7c1.200 1.400 1.200 3.600 0 4.950" {S} stroke-width=".5"/><path d="M7.300 6.300l.75-2.600.75 2.600z" fill="{W}"/>'),
 'aoff': (13, 6, f'<path d="M4.750 1.300A2.250 2.250 0 1 0 5.250 2.900M5.700 1.900l-.45 1.100-1-.55" {S} stroke-width=".5"/>'+t('A', 2.300, 600, x=3.050, y=4.150)+t('OFF', 2.900, 500, x=9.500, y=4.450)),
 'gate': (18, 32, ''.join(t(q, 4.1, 500, x=14, y=y) for q, y in (('R', 6), ('N', 15.3), ('D', 26.3)))+f'<path d="M14 7.400v1.900M14 16.900v3.300M10.700 24.250H8.700M8.700 21.300v5.900M7.400 20.400h2.600M8.700 28.700v2.600M7.400 30h2.600" {S} stroke-width=".55" stroke-linecap="butt"/>'+t('M/S', 3.700, 500, x=3.900, y=26.200)),
 'epb': (11, 9, f'<circle cx="5.500" cy="4.500" r="3" {S} stroke-width=".62"/><path d="M2.300 1.200C.6 3.200 .6 5.800 2.300 7.800M8.700 1.200c1.700 2 1.700 4.600 0 6.600" {S} stroke-width=".62"/>'+t('P', 3.500, 600, x=5.550, y=6.250)),
 'hdc': (10, 8, f'<path d="M1.300 7.200L8.900 5.600M2.700 5.500L3 3.900l1.500-.6 1-1.300 2.500-.3 1.200 1 .3 1.700" {S} stroke-width=".55"/><circle cx="4.200" cy="5.450" r=".75" {S} stroke-width=".5"/><circle cx="7.700" cy="4.750" r=".75" {S} stroke-width=".5"/><path d="M.8 2.300A1.700 1.700 0 0 1 3.900 1.500M2.300 2.300L3.100 1.300" {S} stroke-width=".45"/>'),
 'lift': (13, 14, f'<path d="M.8 1h2M.8 4h2M.8 7h2M.8 10h2M.8 13h2" {S} stroke-width=".55" stroke-linecap="butt"/><path d="M5 8.200V6.900l1.500-.5 1.100-1.300h2.700l1.200 1.300 1 .4v1.400" {S} stroke-width=".55"/><path d="M5 8.200h1M7.600 8.200h2.400M11.600 8.200h1" {S} stroke-width=".5"/><circle cx="6.750" cy="8.200" r=".75" {S} stroke-width=".5"/><circle cx="10.750" cy="8.200" r=".75" {S} stroke-width=".5"/><path d="M7.700 3.600L8.800 2.400l1.100 1.200M7.700 10.400l1.100 1.200 1.100-1.200" {S} stroke-width=".5"/>'),
 'bigp': (6, 9, t('P', 6.200, 600, x=3, y=7.600)), 'chev': (5, 3, f'<path d="M.7 2.200L2.500 .8L4.300 2.200" {S} stroke-width=".5"/>'),
 'qi': (24, 14, f'<path d="M9.500 2.500h11.500c.8 0 1.300.5 1.300 1.300v6.400c0 .8-.5 1.300-1.300 1.300H9.500c-.8 0-1.300-.5-1.300-1.300V3.800c0-.8.5-1.300 1.300-1.300zM20 6v2" {S} stroke-width=".6"/><path d="M12 7c.9-1.700 2-1.700 2.900 0s2 1.700 2.900 0-2-1.700-2.900 0-2 1.700-2.900 0z" {S} stroke-width=".5"/><path d="M6.200 3.500c-1.100 2.200-1.100 4.800 0 7M4.200 2.500c-1.600 2.800-1.600 6.200 0 9M2.200 1.500c-2 3.400-2 7.600 0 11" {S} stroke-width=".6"/>'),
})
for i in range(1, 9): I['n%d' % i] = text(str(i), 2.9, 4, 500)
EXTRA = {}
def build(out):
    from importlib import import_module
    L = dict(I); L.update(EXTRA); n = 4096; pad = .35; x = y = rowh = 0; pos = {}; H = 0
    for k, (w, h, s) in sorted(L.items(), key=lambda q: -q[1][1]):
        pw, ph = int((w+2*pad)*K), int((h+2*pad)*K)
        if x+pw > n: x = 0; y += rowh; rowh = 0
        pos[k] = (x+pad*K, y+pad*K, w*K, h*K, w, h); x += pw; rowh = max(rowh, ph); H = max(H, y+ph)
    N = next(q for q in (512, 1024, 2048, 4096) if q >= H); here = os.path.dirname(os.path.abspath(__file__)); css = ''.join(f"@font-face{{font-family:{f};font-weight:{w};src:url('file://{here}/fonts/barlow-{'semi-condensed-' if f == 'bsc' else ''}latin-{w}-normal.woff2')}}" for f in ('bsc', 'bar') for w in (400, 500, 600, 700))
    h = f'<!doctype html><meta charset=utf-8><style>{css}body{{margin:0}}svg{{position:absolute;overflow:visible}}</style>'+''.join(f'<svg style="left:{p[0]}px;top:{p[1]}px" width="{p[2]}" height="{p[3]}" viewBox="0 0 {p[4]} {p[5]}">{L[k][2]}</svg>' for k, p in pos.items()); f = os.path.join(out, 'icons.html'); open(f, 'w').write(h); subprocess.run(['node', os.path.join(here, 'web.cjs'), f, os.path.join(out, 'icons.png'), str(n), str(N)], check=True)
    json.dump({k: dict(uv=(p[0]/n, 1-(p[1]+p[3])/N, (p[0]+p[2])/n, 1-p[1]/N), mm=(p[4], p[5])) for k, p in pos.items()}, open(os.path.join(out, 'icons.json'), 'w')); print('значков', len(pos), 'атлас', n, N)
if __name__ == '__main__': build(sys.argv[1])
