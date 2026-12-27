// Что куда попадает: файл, узел (подвижная группа), класс материала и палитра. Один источник для сборщика и просмотрщика.
const X = 'Body,Hood,Tailgate,Flap,Trim_,Cladding,Gloss,Grille,Skid,Glass,Roof_Panorama,Roof_Front,Roof_Solid,Mirror_L,Mirror_R,Lamp_F,Lamp_Rear,Taillight,Tyre,Brake,Wheel1,Wheel2,Camera_F,Camera_R,Sensor,Tow_Cover,Badge,Front_Back,Fog,Bumper_Insert,Sill_Strip,Breather,Gap,Exhaust,Strip_Rear,Reflex_Rear,Plate,Wiper,Hidden,Rail'.split(',')
const J = /^(Jamb|Seal_Door|Striker|Hinge|Stay|Dash_End|Flap_In)|_(Seal_In|Hinge|Latch)$/, XD = /^Door[FB]_[LR]_(Paint|Chrome|Gap|Glass|Glass_Frit|Glass_Stamp|Plastic|Lip|Seal_Out|Pull)$/
export const PIVOT = { DoorF_L: [.60806, -.94942, .72858], DoorF_R: [.60806, .94942, .72858], DoorB_L: [1.7305, -.95962, .86189], DoorB_R: [1.7305, .95962, .86189] }
export function door(o) { let m; if ((m = o.match(/^(?:Ambient_)?(Door[FB]_[LR])/))) return m[1]; if ((m = o.match(/^(?:Mirror|Door_Icons)_([LR])(?:_|$)/))) return 'DoorF_'+m[1]; if ((m = o.match(/^Door_Icons_B([LR])$/))) return 'DoorB_'+m[1]; return null }
/** объект + материал -> { file, node, far } ; far: упрощённая копия салона, которую видно через стёкла */
export function place(o, mat, names) {
  let m; if (/^(Tyre|Wheel)(19|20|22)_/.test(o)) { m = o.match(/(19|20|22)_(..)/); return { file: m[1] === '20' ? 'car' : 'w'+m[1], node: `Wheel${m[1]}_${m[2]}` } }
  if ((m = o.match(/^Brake(M?)_(..)/))) return { file: m[1] ? 'w22' : 'car', node: `Brake${m[1]}_${m[2]}` }
  if ((m = o.match(/^Lamp_F[LR]_(Laser|LED)/))) return { file: m[1] === 'Laser' ? 'car' : 'led', node: 'Lamp_'+m[1] }
  const d = door(o), s = o.match(/_(HiFi|HK|BW)$/), root = d || 'Cabin'
  if (s && (s[1] !== 'HiFi' || names.has(o.slice(0, -4)+'HK') || names.has(o.slice(0, -4)+'BW'))) { const only = s[1] === 'HiFi' ? ['HK', 'BW'].filter(q => names.has(o.slice(0, -4)+q)).join('') : ''; return { file: s[1] === 'HiFi' ? 'cabin' : s[1].toLowerCase(), node: `${root}.${s[1]}${only}`, far: s[1] === 'HiFi' } }
  if (/^Roof_(Solid|Liner_Solid)/.test(o)) return { file: o === 'Roof_Solid' ? 'car' : 'cabin', node: 'Roof_Solid', far: o !== 'Roof_Solid' }
  if (/^Roof_(Panorama|Liner_Pano)/.test(o)) return { file: /Panorama/.test(o) ? 'car' : 'cabin', node: 'Roof_Pano', far: /Liner/.test(o) }
  if (/^HUD_/.test(o)) return { file: 'cabin', node: o === 'HUD_Blank' ? 'HUD_Blank' : o === 'HUD_Image' ? 'HUD_Image' : 'HUD' }
  if (/^Gap_(Fender|Door|Quarter)_[LR]$/.test(o)) return { file: 'car', node: o }
  if (/^Stay_/.test(o)) return { file: 'cabin', node: o }
  if (o === 'Console_TrayLid') return { file: 'cabin', node: o, far: true }
  if (J.test(o) || mat === 'paint_in') return { file: 'cabin', node: d || 'Jamb' }
  if (d) return XD.test(o) || /^Mirror_/.test(o) ? { file: 'car', node: d } : { file: 'cabin', node: d, far: true }
  if (o === 'Badge_X5' || X.some(p => o.startsWith(p)) && !/^Wheel(_|$)/.test(o)) return { file: 'car', node: 'Body' }
  return { file: 'cabin', node: 'Cabin', far: true } }
export const TINY = new Set('stitch stitch_dark stitch_dash stitch_rim icons icons_dark icons_white print print_dim label logo_dim logo_light gold ambient_wash'.split(' '))   // в дальней копии не нужны
const lin = h => [1, 3, 5].map(i => parseInt(h.slice(i, i+2), 16)/255).map(v => v <= .04045 ? v/12.92 : ((v+.055)/1.055)**2.4)
/** материал Blender -> класс шейдера и строка палитры */
export function klass(m, q = {}) {
  const c = { glow: q.emit ? lin(q.emit) : q.emap ? [1, 1, 1] : undefined, rgb: lin(q.col || '#808080'), a: q.alpha ?? 1, rough: q.rough ?? .5, metal: q.metal ?? 0, spec: (q.spec ?? .5)*.08, coat: q.coat ?? 0, nor: q.nor ?? 1, emit: q.emit ? lin(q.emit).map(v => v*(q.power || 0)) : [0, 0, 0], tile: q.tile ?? .06 }
  if (q.thin) return { ...c, cls: 'glass', a: 1-.95*(c.rgb[0]*.21+c.rgb[1]*.72+c.rgb[2]*.07), rgb: m === 'lens_red' ? [.25, .002, .002] : [0, 0, 0], rough: 0, uv: 0 }
  if (m === 'crystal') return { ...c, cls: 'glass', a: .45, rgb: [.10, .10, .11], rough: 0, coat: 0, uv: 0 }
  if (m === 'paint') return { ...c, cls: 'paint', uv: 0 }
  if (m === 'icons' || m === 'icons_dark') return { ...c, cls: 'icons', rgb: m === 'icons' ? [1, 1, 1] : [.0015, .0015, .0015], emit: m === 'icons' ? [.12, .12, .12] : [0, 0, 0], uv: 1 }
  if (/^scr_/.test(m)) return { ...c, cls: m, emit: [q.power, q.power, q.power], uv: 1 }
  if (m === 'label' || m === 'lamp') return { ...c, cls: m, emit: m === 'lamp' ? [q.power, q.power, q.power] : [0, 0, 0], uv: 1 }
  if (q.emap === 'glow_c.png') return { ...c, cls: 'glow', emit: [q.power || 0, q.power || 0, q.power || 0], uv: 1 }
  if (q.tex) return { ...c, cls: (q.blend === 'BLEND' ? 'b_' : 't_')+q.tex, rough: q.ormap === false ? c.rough : -1, uv: 1/(Array.isArray(q.tile) ? 1 : c.tile), uvs: Array.isArray(q.tile) ? q.tile.map(v => 1/v) : null, lum: q.ctex ? 1 : 0 }
  if (q.blend === 'BLEND') return { ...c, cls: 'blend', uv: 0 }
  return { ...c, cls: 'plain', uv: 0 } }
/** насколько мельче допуск: 1 = обычный, меньше = деталь смотрят в упор, больше = почти не видно */
export function care(o, mat) {
  if (/^(Wheel(19|20|22)|Tyre|Badge|Dash_|Screen|Wheel$|Wheel_|iDrive|Shifter|Console_|OHC|Speaker|Column|Stalk)/.test(o) || /_(HK|BW|HiFi|Switches|Switch|Handle)$/.test(o)) return .7
  if (/^(Hidden|Cargo|Floor|Seat_Rails|Body$|ISOFIX|Bench_Gap|Exhaust|Front_Back|Hood_In|Flap_In)/.test(o) && mat !== 'paint') return 1.8
  return 1 }
