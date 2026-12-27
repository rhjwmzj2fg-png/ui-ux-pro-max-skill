// BMW X5 G05 в браузере: загрузка частей, палитра материалов, запечённый свет, двери, комплектации. Основа будущего конфигуратора.
import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
const DOORS = { DoorF_L: -63, DoorF_R: 63, DoorB_L: -65, DoorB_R: 65 }                      // углы из файла BMW, градусы вокруг вертикали
const GAPS = { DoorF_L: ['Gap_Fender_L', 'Gap_Door_L'], DoorF_R: ['Gap_Fender_R', 'Gap_Door_R'], DoorB_L: ['Gap_Door_L', 'Gap_Quarter_L'], DoorB_R: ['Gap_Door_R', 'Gap_Quarter_R'] }
const STAY = { Stay_F_L: ['DoorF_L', [.636, -.900], [.668, -.900]], Stay_F_R: ['DoorF_R', [.636, .900], [.668, .900]], Stay_B_L: ['DoorB_L', [1.760, -.905], [1.792, -.905]], Stay_B_R: ['DoorB_R', [1.760, .905], [1.792, .905]] }
const lin = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b] }                  // три.js сам переводит sRGB в линейное
const VERT = `attribute vec4 _lit; attribute vec4 _pal; uniform highp sampler2D palT; varying vec4 vLit; varying vec3 vCar; flat varying vec4 vP0; flat varying vec4 vP1; flat varying vec4 vP2;
#ifdef SETUV
varying vec2 vSet;
#endif
`, VBODY = `vLit = _lit; vCar = (modelMatrix*vec4(position, 1.)).xyz; { int i = int(_pal.x+.5); vP0 = texelFetch(palT, ivec2(i, 0), 0); vP1 = texelFetch(palT, ivec2(i, 1), 0); vP2 = texelFetch(palT, ivec2(i, 2), 0); }
#ifdef SETUV
vSet = uv;
#endif
`, FRAG = `varying vec4 vLit; varying vec3 vCar; flat varying vec4 vP0; flat varying vec4 vP1; flat varying vec4 vP2; uniform vec3 uAmb; uniform vec4 uOpen; uniform float uSolid, uEnv, uRef; uniform vec4 uScale;
#ifdef SETUV
varying vec2 vSet; uniform sampler2D setT;
vec3 setNormal(vec3 n, vec3 v, vec2 m, float k) { vec3 q0 = dFdx(v), q1 = dFdy(v); vec2 s0 = dFdx(vSet), s1 = dFdy(vSet); vec3 a = cross(q1, n), b = cross(n, q0), t = a*s0.x+b*s1.x, u = a*s0.y+b*s1.y; float d = max(dot(t, t), dot(u, u)), s = d == 0. ? 0. : inversesqrt(d); m *= k; return normalize(t*s*m.x+u*s*m.y+n*sqrt(max(.05, 1.-dot(m, m)))); }
#endif
`
export class X5 {
  constructor(renderer, { base = './', level = 'd', tex = 512 } = {}) {
    this.r = renderer; this.base = base; this.level = level; this.root = new THREE.Group(); this.root.rotation.x = -Math.PI/2; this.car = new THREE.Group(); this.root.add(this.car); this.nodes = {}; this.files = {}; this.mats = {}; this.sets = {}; this.open = { DoorF_L: 0, DoorF_R: 0, DoorB_L: 0, DoorB_R: 0 }; this.kit = { wheels: '20', audio: 'HiFi', lamp: 'Laser', roof: 'Pano', hud: 0 }
    this.u = { palT: { value: null }, uAmb: { value: new THREE.Vector3(...lin('#0b18ff')) }, uOpen: { value: new THREE.Vector4() }, uSolid: { value: 0 }, uEnv: { value: 1 }, uScale: { value: new THREE.Vector4(2, 2, .5, 2) } }
    this.gl = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); this.env = { out: null, cabin: null }; this.stat = { bytes: 0, ms: {} } }
  async json() { const j = await (await fetch(`${this.base}${this.level}/x5.json`)).json(); this.pal = j.pal; this.info = j; const n = j.pal.length, a = new Float32Array(n*3*4); j.pal.forEach((p, i) => { a.set([...p.rgb, p.a], i*4); a.set([p.rough, p.metal, p.spec, p.nor], (n+i)*4); a.set([...p.emit, p.lum || 0], (2*n+i)*4) }); const t = new THREE.DataTexture(a, n, 3, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; this.u.palT.value = t; this.idx = Object.fromEntries(j.pal.map((p, i) => [p.name, i])) }
  /** строка палитры: { rgb, rough, metal, emit } по имени материала */
  set(name, v) { const i = this.idx[name], t = this.u.palT.value, n = this.pal.length, a = t.image.data; if (i === undefined) return; if (v.rgb) a.set(v.rgb, i*4); if (v.rough !== undefined) a[(n+i)*4] = v.rough; if (v.metal !== undefined) a[(n+i)*4+1] = v.metal; if (v.emit) a.set(v.emit, (2*n+i)*4); t.needsUpdate = true }
  async bitmap(f) { const b = await (await fetch(`${this.base}tex/${f}.webp`)).blob(); this.stat.bytes += b.size; return createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }) }
  async pixels(f) { const b = await this.bitmap(f), c = new OffscreenCanvas(b.width, b.height), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(b, 0, 0); return x.getImageData(0, 0, b.width, b.height) }
  /** набор текстур: четыре серые плитки -> нормаль x, нормаль y, шероховатость, яркость */
  async texset(n) { if (this.sets[n]) return this.sets[n]; return this.sets[n] = (async () => { const { data: d, width: W } = await this.pixels('s_'+n), k = W/2, a = new Uint8Array(k*k*4); for (let y = 0; y < k; y++) for (let x = 0; x < k; x++) { const o = ((k-1-y)*k+x)*4, i = (y*W+x)*4; a[o] = d[i]; a[o+1] = d[i+k*4]; a[o+2] = d[i+k*W*4]; a[o+3] = d[i+(k*W+k)*4] } const t = new THREE.DataTexture(a, k, k); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t })() }
  async image(n, srgb = true) { return this.sets['i:'+n] ??= (async () => { const b = await (await fetch(`${this.base}tex/${n}.webp`)).blob(); this.stat.bytes += b.size; const t = new THREE.Texture(await createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: 'none' })); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; t.needsUpdate = true; return t })() }
  /** материал по классу; inside: отражения из салона, иначе из студии */
  async material(cls, inside) {
    const key = cls+(inside ? ':in' : ''); if (this.mats[key]) return this.mats[key]
    return this.mats[key] = (async () => {
      const paint = cls === 'paint', M = paint ? new THREE.MeshPhysicalMaterial({ clearcoat: 1, clearcoatRoughness: .03 }) : new THREE.MeshStandardMaterial(), glass = cls === 'glass', set = /^[tb]_/.test(cls) ? await this.texset(cls.slice(2)) : null, own = /^scr_|^label$|^lamp$|^glow$|^icons$/.test(cls); let map = null, col = null
      if (own) { map = await this.image(cls === 'icons' ? 'icons' : cls === 'label' ? 'label_c' : cls === 'lamp' ? 'lamp_e' : cls === 'glow' ? 'glow_c' : cls, cls !== 'icons'); if (cls === 'lamp') col = await this.image('lamp_c') }
      const uv = set || own, soft = /^b_|^blend$|^icons$|^scr_hud$/.test(cls), u = { ...this.u, uRef: { value: inside ? .10 : 0 }, setT: { value: set || map }, colT: { value: col } }
      M.name = key; M.side = glass || paint ? THREE.FrontSide : THREE.DoubleSide; if (cls === 'scr_hud') M.side = THREE.DoubleSide; if (soft) { M.transparent = true; M.depthWrite = false; if (cls === 'icons') { M.polygonOffset = true; M.polygonOffsetFactor = -1; M.polygonOffsetUnits = -2 } }
      if (glass) { M.transparent = true; M.depthWrite = false; M.blending = THREE.CustomBlending; M.blendSrc = THREE.OneFactor; M.blendDst = THREE.OneMinusSrcAlphaFactor }
      M.envMap = inside ? this.env.cabin || this.env.out : this.env.out; M.userData.inside = inside; M.defines = { ...M.defines, ...(uv ? { SETUV: 1 } : {}) }
      M.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = VERT+s.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\n'+VBODY)
        const R = (a, b) => { if (!s.fragmentShader.includes(a)) console.warn('нет места в шейдере', a); s.fragmentShader = s.fragmentShader.replace(a, a+'\n'+b) }
        s.fragmentShader = s.fragmentShader.replace('void main() {', FRAG+(col ? 'uniform sampler2D colT;\n' : '')+'void main() {')
        R('#include <color_fragment>', `diffuseColor = vec4(vP0.rgb, ${soft || glass ? 'vP0.a' : '1.'}); vec4 T = ${uv ? 'texture2D(setT, vSet)' : 'vec4(1.)'};`+(set ? ' if (vP2.a > .5) diffuseColor.rgb *= pow(T.a, 2.2);' : '')+(cls === 'icons' ? ' diffuseColor.a *= T.r;' : cls === 'scr_hud' ? ' diffuseColor.a = T.a;' : col ? ' diffuseColor.rgb = texture2D(colT, vSet).rgb;' : cls === 'label' ? ' diffuseColor.rgb = T.rgb;' : ''))
        R('#include <roughnessmap_fragment>', `roughnessFactor = ${set ? 'vP1.x < 0. ? T.b : vP1.x' : 'abs(vP1.x)'};`); R('#include <metalnessmap_fragment>', `metalnessFactor = vP1.y;`+(/tetragon|sheet/.test(cls) ? ' metalnessFactor = smoothstep(.12, .45, T.a);' : ''))
        if (set) R('#include <normal_fragment_maps>', 'normal = setNormal(normal, -vViewPosition, (T.xy*2.-1.)*vec2(1.), vP1.w);')
        R('#include <emissivemap_fragment>', `totalEmissiveRadiance = vP2.rgb${/^scr_|^lamp$|^glow$/.test(cls) ? '*T.rgb' : cls === 'b_prism' ? '*(.4+.6*T.a)' : ''};`); R('#include <lights_physical_fragment>', `material.specularColor = vec3(vP1.z); material.specularColorBlended = mix(vec3(vP1.z), diffuseColor.rgb, metalnessFactor);`)
        R('#include <lights_fragment_maps>', `{ vec4 l = pow(vLit, vec4(2.2))*uScale; vec2 w = smoothstep(vec2(1.45, -.35), vec2(2.05, .35), vec2(vCar.x, -vCar.z)); float o = mix(mix(uOpen.x, uOpen.z, w.x), mix(uOpen.y, uOpen.w, w.x), w.y), e = mix(l.r, l.a, o)*mix(1., clamp(l.g/max(l.r, 1e-4), 0., 1.), uSolid), un = dot(irradiance, vec3(.2126, .7152, .0722))*RECIPROCAL_PI, so = uRef > 0. ? .12+.88*smoothstep(0., uRef, e+l.b*.5) : saturate(e/max(un, 1e-3)); irradiance = PI*(vec3(e)*uEnv+l.b*uAmb); float nv = saturate(dot(geometryNormal, geometryViewDir)); radiance *= uRef > 0. ? so : computeSpecularOcclusion(nv, so, material.roughness);
#ifdef USE_CLEARCOAT
clearcoatRadiance *= computeSpecularOcclusion(saturate(dot(geometryClearcoatNormal, geometryViewDir)), so, .05);
#endif
}`)
        if (glass) s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'gl_FragColor = vec4(totalSpecular+totalDiffuse*diffuseColor.a, diffuseColor.a);') }
      M.customProgramCacheKey = () => key; return M })() }
  async load(file) { return this.files[file] ??= (async () => {
    const t0 = performance.now(), buf = await (await fetch(`${this.base}${this.level}/${file}.glb`)).arrayBuffer(), t1 = performance.now(); this.stat.bytes += buf.byteLength; const g = await this.gl.parseAsync(buf, ''), t2 = performance.now(), jobs = []
    for (const n of [...g.scene.children]) { const far = n.name.startsWith('far') && file === 'car', raw = n.userData.name || n.name, name = raw.replace(/^far:?/, ''), inside = far || file === 'cabin' || /\.(HiFi|HK|BW)/.test(name) || /^(HK|BW)$/i.test(file); n.traverse(o => { if (o.isMesh) { o.frustumCulled = true; jobs.push((async () => { const c = o.material.name; o.material = await this.material(c, inside && c !== 'paint' && !(c === 'glass' && !far && file === 'car')); o.renderOrder = c === 'glass' ? 3 : /^b_|^blend|^icons|hud/.test(c) ? 2 : 0 })()) } }); this.place(n, name, file, far) }
    await Promise.all(jobs); this.stat.ms[file] = { net: Math.round(t1-t0), parse: Math.round(t2-t1), mats: Math.round(performance.now()-t2) }; this.apply(); return g })() }
  /** ставит узел в подвижную группу: двери общие для кузова, салона и динамиков */
  place(n, name, file, far) { const root = name.split('.')[0]; let p = this.nodes[root]; if (!p) { p = this.nodes[root] = new THREE.Group(); p.name = root; this.car.add(p) } if (n.position.lengthSq() > 0) { p.position.copy(n.position); n.position.set(0, 0, 0) } n.userData = { sys: name.split('.')[1] || '', file, far }; p.add(n) }
  each(f) { for (const p of Object.values(this.nodes)) for (const n of p.children) if (n.userData.file) f(n, p.name) }
  /** видимость по комплектации и открытым дверям */
  apply() {
    const k = this.kit, near = this.near && this.ready('cabin'), hid = new Set(); for (const [d, v] of Object.entries(this.open)) { const g = this.nodes[d]; if (g) g.rotation.z = THREE.MathUtils.degToRad(DOORS[d]*v); if (v > .001) GAPS[d].forEach(q => hid.add(q)) }
    for (const [s, [d, p, q]] of Object.entries(STAY)) { const g = this.nodes[s]; if (!g) continue; const a = THREE.MathUtils.degToRad(DOORS[d]*this.open[d]), o = this.nodes[d].position, x = q[0]-o.x, y = q[1]-o.y, r = [o.x+x*Math.cos(a)-y*Math.sin(a), o.y+x*Math.sin(a)+y*Math.cos(a)]; g.rotation.z = Math.atan2(r[1]-p[1], r[0]-p[0])-Math.atan2(q[1]-p[1], q[0]-p[0]); g.visible = this.open[d] > .001 }
    this.each((n, root) => { const { sys, far, file } = n.userData; let v = true; if (sys) { const m = sys.replace(/^HiFi/, ''); v = sys.startsWith('HiFi') ? !m.includes(k.audio === 'HiFi' ? '-' : k.audio) || !this.ready(k.audio.toLowerCase()) : sys === k.audio } if (far) v &&= !near; else if (file === 'cabin' && !far) v &&= !!this.near
      const w = root.match(/^Wheel(\d+)_/); if (w) v = w[1] === k.wheels || (w[1] === '20' && !this.ready('w'+k.wheels)); if (/^BrakeM/.test(root)) v = k.wheels === '22'; else if (/^Brake_/.test(root)) v = k.wheels !== '22' || !this.ready('w22'); if (/^Lamp_(Laser|LED)/.test(root)) v = root === 'Lamp_'+k.lamp || (root === 'Lamp_Laser' && !this.ready('led')); if (/^Roof_(Pano|Solid)/.test(root)) v &&= root === 'Roof_'+k.roof
      if (root === 'HUD_Blank') v &&= !k.hud; if (root === 'HUD' || root === 'HUD_Image') v &&= !!k.hud; if (hid.has(root)) v = false; n.visible = v })
    this.u.uOpen.value.set(this.open.DoorF_L, this.open.DoorF_R, this.open.DoorB_L, this.open.DoorB_R); this.u.uSolid.value = k.roof === 'Solid' ? 1 : 0 }
  ready(f) { return !!this.stat.ms[f] }
  paint(hex, metal = 0, rough = .32) { this.set('paint', { rgb: lin(hex), metal, rough }); this.set('paint_in', { rgb: lin(hex), rough: .45 }) }
  ambient(hex, k = 1) { const c = lin(hex); this.u.uAmb.value.set(...c.map(v => v*k)); const e = (m, p, w) => this.set(m, { emit: c.map(v => (v*(1-w)+w)*p*k), rgb: c.map(v => v*.3) }); e('ambient', 1.25, 0); e('ambient_core', 3.2, .08); e('ambient_wash', 0, 0) }
  /** студия: панорама с логарифмической яркостью -> отражения */
  async studio() { const { data: d, width: W, height: H } = await this.pixels('studio'), a = new Float32Array(W*H*4); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const o = ((H-1-y)*W+x)*4, i = (y*W+x)*4; for (let c = 0; c < 3; c++) a[o+c] = (2**(d[i+c]/255*8)-1)/255*24; a[o+3] = 1 } const t = new THREE.DataTexture(a, W, H, THREE.RGBAFormat, THREE.FloatType); t.mapping = THREE.EquirectangularReflectionMapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; this.equi = t; const p = new THREE.PMREMGenerator(this.r); this.env.out = p.fromEquirectangular(t).texture; this.pm = p }
  /** отражения внутри салона снимаются один раз из самой модели */
  probe(scene, at = [1.45, 1.12, .02]) { const hud = this.kit.hud; this.kit.hud = 0; const near = this.near; this.near = true; this.apply(); const old = this.env.cabin; for (const m of Object.values(this.live())) if (m.userData.inside) m.envMap = this.env.out; const t = this.pm.fromScene(scene, 0, .06, 40, { size: 256, position: new THREE.Vector3(...at) }); this.env.cabin = t.texture; for (const m of Object.values(this.live())) if (m.userData.inside) m.envMap = t.texture; if (old) old.dispose(); this.kit.hud = hud; this.near = near; this.apply() }
  live() { const r = {}; this.car.traverse(o => { if (o.isMesh) r[o.material.name] = o.material }); return r }
}
