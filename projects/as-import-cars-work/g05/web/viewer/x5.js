// BMW X5 G05 в браузере: загрузка частей, палитра материалов, запечённый свет, двери, комплектации. Основа будущего конфигуратора.
import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
const DOORS = { DoorF_L: -63, DoorF_R: 63, DoorB_L: -65, DoorB_R: 65 }                      // углы из файла BMW, градусы вокруг вертикали
const GAPS = { DoorF_L: ['Gap_Fender_L', 'Gap_Door_L'], DoorF_R: ['Gap_Fender_R', 'Gap_Door_R'], DoorB_L: ['Gap_Door_L', 'Gap_Quarter_L'], DoorB_R: ['Gap_Door_R', 'Gap_Quarter_R'] }
const STAY = { Stay_F_L: ['DoorF_L', [.636, -.900], [.668, -.900]], Stay_F_R: ['DoorF_R', [.636, .900], [.668, .900]], Stay_B_L: ['DoorB_L', [1.760, -.905], [1.792, -.905]], Stay_B_R: ['DoorB_R', [1.760, .905], [1.792, .905]] }
const lin = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b] }                  // три.js сам переводит sRGB в линейное
const VERT = `attribute vec4 _lit; attribute vec4 _pal; uniform highp sampler2D palT; varying vec4 vLit; varying vec3 vCar; varying float vUn; uniform vec4 uSH[3]; flat varying vec4 vP0; flat varying vec4 vP1; flat varying vec4 vP2;
#ifdef SETUV
varying vec2 vSet;
#endif
`, VBODY = `vLit = _lit; { vec3 n = normalize(mat3(modelMatrix)*normal); vUn = max(.02, uSH[0].x+dot(uSH[0].yzw, n)+uSH[1].x*n.x*n.y+uSH[1].y*n.y*n.z+uSH[1].z*(3.*n.y*n.y-1.)+uSH[1].w*n.x*n.z+uSH[2].x*(n.x*n.x-n.z*n.z)); } vCar = (modelMatrix*vec4(position, 1.)).xyz; { int i = int(_pal.x+.5); vP0 = texelFetch(palT, ivec2(i, 0), 0); vP1 = texelFetch(palT, ivec2(i, 1), 0); vP2 = texelFetch(palT, ivec2(i, 2), 0); }
#ifdef SETUV
vSet = uv;
#endif
`, FRAG = `varying vec4 vLit; varying float vUn; uniform float uIn, uDbg; float dbgE; flat varying vec4 vP0; flat varying vec4 vP1; flat varying vec4 vP2; uniform vec3 uAmb;
#ifndef INSIDE
uniform vec4 uOpen; uniform float uSolid;
#endif
uniform float uRef; uniform vec4 uScale;
#ifdef SETUV
varying vec2 vSet; uniform sampler2D setT;
#ifdef SPREAD
uniform float uSpread[12];
float spreadAt() { vec2 z = vec2(textureSize(setT, 0)), a = dFdx(vSet)*z, b = dFdy(vSet)*z; float d0 = dot(a, a), d1 = dot(b, b), l = clamp(.5*log2(max(max(min(d0, d1), max(d0, d1)/64.), 1e-6)), 0., 10.); int i = int(l); return mix(uSpread[i], uSpread[i+1], fract(l)); }
#endif
vec3 setNormal(vec3 n, vec3 v, vec2 m, float k) { vec3 q0 = dFdx(v), q1 = dFdy(v); vec2 s0 = dFdx(vSet), s1 = dFdy(vSet); vec3 a = cross(q1, n), b = cross(n, q0), t = a*s0.x+b*s1.x, u = a*s0.y+b*s1.y; float d = max(dot(t, t), dot(u, u)), s = d == 0. ? 0. : inversesqrt(d); m *= k; return normalize(t*s*m.x+u*s*m.y+n*sqrt(max(.05, 1.-dot(m, m)))); }
#endif
`
const HEAD = `varying vec3 vCar; uniform vec3 uBoxA, uBoxB, uBoxC; uniform float uEnv, uCab;
vec3 boxFrom(vec3 r, vec3 A, vec3 B, vec3 C) { vec3 p = clamp(vCar, A+.02, B-.02), a = (B-p)/r, b = (A-p)/r, t = max(a, b); return p+r*min(min(t.x, t.y), t.z)-C; }
#ifdef GROUND
uniform highp sampler2D palT; uniform float uPaintRow;
// мягкое отражение машины в полу: кузов и остекление заменены двумя коробками, размытие растёт с расстоянием луча. xyz = цвет, w = доля
vec4 carIn(vec3 r, float rough) { vec3 p = vec3(vCar.x, -vCar.z, vCar.y), d = vec3(r.x, -r.z, r.y); if (d.z < .02) return vec4(0.); d = mix(d, vec3(1e-4), lessThan(abs(d), vec3(1e-4))); vec3 m = 1./d, paint = texelFetch(palT, ivec2(int(uPaintRow+.5), 0), 0).rgb; float a = rough*rough*1.1; vec4 o = vec4(0.);
  for (int i = 0; i < 2; i++) { vec3 c = i == 0 ? vec3(1.76, 0., .63) : vec3(2.12, 0., 1.36), h = i == 0 ? vec3(2.38, .94, .43) : vec3(1.55, .73, .34), n = m*(p-c), k = abs(m)*h, t1 = -n-k, t2 = -n+k; float tn = max(max(t1.x, t1.y), max(t1.z, 0.)), tf = min(min(t2.x, t2.y), t2.z), s = .05+tn*a, v = smoothstep(-s, 2.5*s, tf-tn), z = p.z+d.z*tn; vec3 e = i == 0 ? mix(vec3(.012), paint*.62, smoothstep(.50-s, .62+s, z)) : vec3(.035); v *= 1.-o.w; o += vec4(e*v, v); }
  o.rgb /= max(o.w, 1e-3); return o; }
#endif
#ifdef INSIDE
uniform samplerCube outT; uniform vec4 uOpen; uniform float uSolid; uniform vec3 uOutA, uOutB, uOutC;
float slab(float v, float lo, float hi, float s) { return smoothstep(lo-s, lo+s, v)*(1.-smoothstep(hi-s, hi+s, v)); }
// какая доля отражённого луча уходит из салона наружу: лобовое стекло, передние боковые стёкла, открытые двери (x) и сколько света они пропускают (y)
vec2 leaves(vec3 r, float rough) { vec3 p = vec3(vCar.x, -vCar.z, vCar.y), d = vec3(r.x, -r.z, r.y), c = vec3(.868, 0., 1.409), n = vec3(-.545, 0., .839); float a = rough*rough*.8, k = dot(d, n), w = 0., T = .75;
  if (k > .02) { float t = dot(c-p, n)/k; if (t > 0.) { vec3 q = p+d*t; float s = .012+t*a, u = dot(q-c, vec3(.839, 0., .545)); w = slab(u, -.44, .47, s)*slab(q.y, .2*u-.74, .74-.2*u, s);
    if (p.x > .93 && d.x < -.01) { float m = (p.x-.93)/-d.x, y = p.y+d.y*m, h = mix(1.085, 1.19, slab(y, -.60, .185, .02)); w *= smoothstep(h-.012-m*a, h+.012+m*a, p.z+d.z*m); } } }          // торпедо и экран загораживают лобовое стекло
  float sd = d.y > 0. ? 1. : -1., o = sd < 0. ? uOpen.x : uOpen.y, o2 = sd < 0. ? uOpen.z : uOpen.w; n = vec3(0., .935*sd, .355); k = dot(d, n);
  if (k > .02) { float t = dot(vec3(1.3, .77*sd, 1.36)-p, n)/k; if (t > 0.) { vec3 q = p+d*t; float s = .012+t*a, v = slab(q.z, mix(1.09, .50, o), 1.58, s)*slab(q.x, .62+max(0., q.z-1.06)*1.15, 1.74, s), v2 = slab(q.z, mix(1.16, .50, o2), 1.60, s)*slab(q.x, 1.82, 3.12, s); T = mix(mix(T, mix(.75, 1., o), v), mix(.073, 1., o2), v2); w += (1.-w)*(v+v2); } }
  if (d.z > .02 && uSolid < .5) { float t = (1.66-p.z)/d.z, s = .012+t*a; vec3 q = p+d*t; float v = t > 0. ? slab(q.x, 1.36, 2.72, s)*slab(q.y, -.44, .44, s) : 0.; T = mix(T, .043, v); w += (1.-w)*v; }
  float far = smoothstep(.93, 1.02, abs(p.y)), hit = 0.;                                                                   // открытая дверь снаружи: луч обратно к машине видит её тёмный проём, а не студию
  if (far > 0. && p.y*d.y < -1e-4) { float t = (sign(p.y)*.93-p.y)/d.y, s = .03+t*a; vec3 q = p+d*t; hit = slab(q.x, .45, 3.20, s)*slab(q.z, .34, 1.62, s); }
  return vec2(mix(w, 1.-hit, far), mix(T, 1., far)); }
#endif
`, IBL = THREE.ShaderChunk.envmap_physical_pars_fragment.replace('vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );', `#ifdef GROUND
vec3 toEnv = mix(normalize(boxFrom(reflectVec, uBoxA, uBoxB, uBoxC)), normalize(boxFrom(reflectVec, vec3(-11.5, 0., -13.), vec3(14.5, 9., 13.), uBoxC)), smoothstep(3., 6.2, max(abs(vCar.z), abs(vCar.x-1.5)-1.)));       // пол уходит за световые панели к стенам: граница коробки не видна
#else
vec3 toEnv = boxFrom(reflectVec, uBoxA, uBoxB, uBoxC);
#endif
vec4 envMapColor = textureLod( envMap, toEnv, roughnessToMip( roughness ) );
#ifdef GROUND
{ vec4 c = carIn(reflectVec, roughness); envMapColor.rgb = mix(envMapColor.rgb, c.rgb, c.w); }
#endif
#ifdef INSIDE
{ vec2 w = leaves(reflectVec, roughness); envMapColor.rgb = mix(envMapColor.rgb*uCab, textureLod(outT, boxFrom(reflectVec, uOutA, uOutB, uOutC), roughnessToMip(roughness)).rgb*w.y*uEnv, w.x); }
#else
envMapColor.rgb *= uEnv;
#endif`)
const box = (a, b, c) => ({ uBoxA: { value: new THREE.Vector3(a[0], a[2], -b[1]) }, uBoxB: { value: new THREE.Vector3(b[0], b[2], -a[1]) }, uBoxC: { value: new THREE.Vector3(c[0], c[2], -c[1]) } }), STUDIO = box([-6.6, -7.2, -.0095], [9.6, 7.2, 4.3], [1.45, 0, .85]), CABIN = box([.62, -.76, .32], [3.25, .76, 1.62], [1.45, -.02, 1.12]); CABIN.uOutA = STUDIO.uBoxA; CABIN.uOutB = STUDIO.uBoxB; CABIN.uOutC = STUDIO.uBoxC
export class X5 {
  constructor(renderer, { base = './', level = 'd', tex = 512 } = {}) {
    this.r = renderer; this.base = base; this.level = level; this.root = new THREE.Group(); this.root.rotation.x = -Math.PI/2; this.car = new THREE.Group(); this.root.add(this.car); this.nodes = {}; this.files = {}; this.mats = {}; this.sets = {}; this.panes = []; this.open = { DoorF_L: 0, DoorF_R: 0, DoorB_L: 0, DoorB_R: 0 }; this.on = { drl: 0, beam: 0, tail: 0, brake: 0, blink: 0, dome: 1 }; this.kit = { wheels: '20', audio: 'HiFi', lamp: 'Laser', roof: 'Pano', hud: 0 }
    this.u = { palT: { value: null }, uAmb: { value: new THREE.Vector3(...lin('#0b18ff')) }, uOpen: { value: new THREE.Vector4() }, uSolid: { value: 0 }, uEnv: { value: 1 }, uCab: { value: 1 }, uScale: { value: new THREE.Vector4(2, 2, .1, 2) }, uIn: { value: 0 }, uDbg: { value: 0 }, uSH: { value: [new THREE.Vector4(1, 0, 0, 0), new THREE.Vector4(), new THREE.Vector4()] } }
    this.gl = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); this.env = { out: null, cabin: null }; this.stat = { bytes: 0, ms: {} } }
  async json() { const j = await (await fetch(`${this.base}${this.level}/x5.json`)).json(); this.pal = j.pal; j.pal.push({ name: 'floor', cls: 'floor', rgb: [.30, .305, .315], a: 1, rough: .34, metal: 0, spec: .04, nor: 1, emit: [0, 0, 0] }); this.info = j; const n = j.pal.length, a = new Float32Array(n*3*4); j.pal.forEach((p, i) => { a.set([...p.rgb, p.a], i*4); a.set([p.rough, p.metal, p.spec, p.nor], (n+i)*4); a.set([...p.emit, p.lum || 0], (2*n+i)*4) }); const t = new THREE.DataTexture(a, n, 3, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; this.u.palT.value = t; this.idx = Object.fromEntries(j.pal.map((p, i) => [p.name, i])) }
  /** строка палитры: { rgb, rough, metal, emit } по имени материала */
  set(name, v) { const i = this.idx[name], t = this.u.palT.value, n = this.pal.length, a = t.image.data; if (i === undefined) return; if (v.rgb) a.set(v.rgb, i*4); if (v.rough !== undefined) a[(n+i)*4] = v.rough; if (v.metal !== undefined) a[(n+i)*4+1] = v.metal; if (v.emit) a.set(v.emit, (2*n+i)*4); t.needsUpdate = true }
  async bitmap(f) { const b = await (await fetch(`${this.base}tex/${f}.webp`)).blob(); this.stat.bytes += b.size; return createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }) }
  async pixels(f) { const b = await this.bitmap(f), c = new OffscreenCanvas(b.width, b.height), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(b, 0, 0); return x.getImageData(0, 0, b.width, b.height) }
  /** набор текстур: четыре серые плитки -> нормаль x, нормаль y, шероховатость, яркость */
  async texset(n) { if (this.sets[n]) return this.sets[n]; return this.sets[n] = (async () => { const { data: d, width: W } = await this.pixels('s_'+n), k = W/2, a = new Uint8Array(k*k*4); for (let y = 0; y < k; y++) for (let x = 0; x < k; x++) { const o = ((k-1-y)*k+x)*4, i = (y*W+x)*4; a[o] = d[i]; a[o+1] = d[i+k*4]; a[o+2] = d[i+k*W*4]; a[o+3] = d[i+(k*W+k)*4] } const t = new THREE.DataTexture(a, k, k); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; t.userData.spread = this.spread(a, k); return t })() }
  /** средний разброс нормалей на каждом уровне уменьшения текстуры */
  spread(a, k) { let n = k, V = [new Float32Array(n*n), new Float32Array(n*n), new Float32Array(n*n)]; for (let i = 0; i < n*n; i++) { const x = a[i*4]/127.5-1, y = a[i*4+1]/127.5-1; V[0][i] = x; V[1][i] = y; V[2][i] = Math.sqrt(Math.max(0, 1-x*x-y*y)) } const r = [0]; while (n > 1) { const m = n/2, W = V.map(() => new Float32Array(m*m)); let s = 0; for (let y = 0; y < m; y++) for (let x = 0; x < m; x++) { const i = y*2*n+x*2, o = y*m+x; let l = 0; for (let c = 0; c < 3; c++) { const v = (V[c][i]+V[c][i+1]+V[c][i+n]+V[c][i+n+1])/4; W[c][o] = v; l += v*v } l = Math.min(.99999, Math.sqrt(l)); s += (1-l*l)/(3*l-l*l*l) } r.push(s/(m*m)); V = W; n = m } while (r.length < 12) r.push(r[r.length-1]); return r }
  async image(n, srgb = true) { return this.sets['i:'+n] ??= (async () => { const b = await (await fetch(`${this.base}tex/${n}.webp`)).blob(); this.stat.bytes += b.size; const t = new THREE.Texture(await createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: 'none' })); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; t.needsUpdate = true; return t })() }
  /** материал по классу; inside: отражения из салона, иначе из студии */
  async material(cls, inside) {
    const key = cls+(inside ? ':in' : ''); if (this.mats[key]) return this.mats[key]
    return this.mats[key] = (async () => {
      const paint = cls === 'paint', M = paint ? new THREE.MeshPhysicalMaterial({ clearcoat: 1, clearcoatRoughness: .03 }) : new THREE.MeshStandardMaterial(), glass = cls === 'glass', ground = cls === 'floor', set = /^[tb]_/.test(cls) ? await this.texset(cls.slice(2)) : null, own = /^scr_|^label$|^lamp$|^glow$|^icons$/.test(cls); let map = null, col = null
      if (own) { map = await this.image(cls === 'icons' ? 'icons' : cls === 'label' ? 'label_c' : cls === 'lamp' ? 'lamp_e' : cls === 'glow' ? 'glow_c' : cls, cls !== 'icons'); if (cls === 'lamp') col = await this.image('lamp_c') }
      const uv = set || own, soft = /^b_|^blend$|^icons$|^scr_hud$/.test(cls), u = { ...this.u, uRef: { value: inside ? .10 : 0 }, setT: { value: set || map }, colT: { value: col }, ...(set ? { uSpread: { value: set.userData.spread } } : {}), ...(ground ? { uPaintRow: { value: this.idx.paint }, shadowT: { value: this.shade.map }, uShade: { value: new THREE.Vector4(...this.shade.box) } } : {}) }; if (ground) M.dithering = true
      M.name = key; M.side = THREE.DoubleSide; M.forceSinglePass = true; if (cls === 'scr_hud') M.side = THREE.DoubleSide; if (soft) { M.transparent = true; M.depthWrite = false; if (cls === 'icons') { M.polygonOffset = true; M.polygonOffsetFactor = -1; M.polygonOffsetUnits = -2 } }
      if (glass) { M.transparent = true; M.depthWrite = false; M.blending = THREE.CustomBlending; M.blendSrc = THREE.OneFactor; M.blendDst = THREE.OneMinusSrcAlphaFactor }
      M.envMap = inside ? this.env.cabin || this.env.out : this.env.out; M.userData.inside = inside; M.defines = { ...M.defines, ...(uv ? { SETUV: 1 } : {}), ...(inside ? { INSIDE: 1 } : {}), ...(ground ? { GROUND: 1 } : {}), ...(set ? { SPREAD: 1 } : {}) }
      M.onBeforeCompile = s => { Object.assign(s.uniforms, u, inside ? { ...CABIN, outT: { value: this.env.out } } : STUDIO); s.fragmentShader = HEAD+s.fragmentShader.replace('#include <envmap_physical_pars_fragment>', IBL); s.vertexShader = VERT+s.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\n'+VBODY)
        const R = (a, b) => { if (!s.fragmentShader.includes(a)) console.warn('нет места в шейдере', a); s.fragmentShader = s.fragmentShader.replace(a, a+'\n'+b) }
        s.fragmentShader = s.fragmentShader.replace('void main() {', FRAG+(col ? 'uniform sampler2D colT;\n' : '')+(ground ? 'uniform sampler2D shadowT; uniform vec4 uShade;\n' : '')+'void main() {'+(paint ? ' if (!gl_FrontFacing) { gl_FragColor = vec4(0., 0., 0., 1.); return; }' : ''))
        R('#include <color_fragment>', `diffuseColor = vec4(vP0.rgb, ${soft || glass ? 'vP0.a' : '1.'}); vec4 T = ${uv ? 'texture2D(setT, vSet)' : 'vec4(1.)'};`+(set ? ' if (vP2.a > .5) diffuseColor.rgb *= pow(T.a, 2.2);' : '')+(cls === 'icons' ? ' diffuseColor.a *= T.r;' : cls === 'scr_hud' ? ' diffuseColor.a = T.a;' : col ? ' diffuseColor.rgb = texture2D(colT, vSet).rgb;' : cls === 'label' ? ' diffuseColor.rgb = T.rgb;' : ''))
        R('#include <roughnessmap_fragment>', `roughnessFactor = ${set ? 'vP1.x < 0. ? T.b : vP1.x' : 'abs(vP1.x)'};${set ? ' { float al = roughnessFactor*roughnessFactor; roughnessFactor = sqrt(sqrt(al*al+spreadAt()*vP1.w*vP1.w)); }' : ''}`); R('#include <metalnessmap_fragment>', `metalnessFactor = vP1.y;`+(/tetragon|sheet/.test(cls) ? ' metalnessFactor = smoothstep(.12, .45, T.a);' : ''))
        if (set) R('#include <normal_fragment_maps>', 'normal = setNormal(normal, -vViewPosition, (T.xy*2.-1.)*vec2(1.), vP1.w);')
        R('#include <emissivemap_fragment>', `totalEmissiveRadiance = vP2.rgb${/^scr_|^lamp$|^glow$/.test(cls) ? '*T.rgb' : cls === 'b_prism' ? '*(.4+.6*T.a)' : ''};`); R('#include <lights_physical_fragment>', `material.specularColor = vec3(vP1.z); material.specularColorBlended = mix(vec3(vP1.z), diffuseColor.rgb, metalnessFactor);`)
        R('#include <lights_fragment_maps>', `${ground ? 'float sh = 1.; { vec2 q = (vec2(vCar.x, -vCar.z)-uShade.xy)/uShade.zw; if (vCar.y < .05 && q.x > 0. && q.y > 0. && q.x < 1. && q.y < 1.) { sh = texture2D(shadowT, q).r; sh *= sh*1.1; } }' : ''}{ vec4 l = pow(vec4(vLit.r, vLit.r*vLit.g, vLit.b, max(0., vLit.r+(vLit.a-128./255.)*2.)), vec4(2.2))*uScale; vec2 w = smoothstep(vec2(1.45, -.35), vec2(2.05, .35), vec2(vCar.x, -vCar.z)); float o = mix(mix(uOpen.x, uOpen.z, w.x), mix(uOpen.y, uOpen.w, w.x), w.y), e = mix(l.r, l.a, o)*mix(1., clamp(l.g/max(l.r, 1e-4), 0., 1.), uSolid), so = ${cls === 't_tread' ? 'T.a*' : ''}${glass ? '1.' : ground ? 'sh*sh' : 'uRef > 0. ? .06+.94*smoothstep(0., uRef, e+l.b*.5) : saturate(1.2*e/vUn)'}; if (uDbg > .5) so = 1.; dbgE = e; irradiance = PI*(vec3(e)*uEnv+l.b*uAmb)${ground ? '*sh' : ''}; float nv = saturate(dot(geometryNormal, geometryViewDir)); radiance *= ${glass ? 'mix(1., .25, uIn)' : ground ? 'so*mix(.06, 1., smoothstep(.55, .98, inverseTransformDirection(geometryNormal, viewMatrix).y))' : 'uRef > 0. ? so : computeSpecularOcclusion(nv, so, material.roughness)'};
#ifdef USE_CLEARCOAT
clearcoatRadiance *= computeSpecularOcclusion(saturate(dot(geometryClearcoatNormal, geometryViewDir)), so, .05);
#endif
}`)
        if (!glass) R('#include <opaque_fragment>', 'if (uDbg > 1.5) gl_FragColor = vec4(vec3(dbgE), 1.);')
      if (glass) s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'gl_FragColor = vec4(totalSpecular+totalDiffuse*diffuseColor.a, diffuseColor.a);') }
      M.customProgramCacheKey = () => key; return M })() }
  async load(file) { return this.files[file] ??= (async () => {
    const t0 = performance.now(), buf = await (await fetch(`${this.base}${this.level}/${file}.glb`)).arrayBuffer(), t1 = performance.now(); this.stat.bytes += buf.byteLength; const g = await this.gl.parseAsync(buf, ''), t2 = performance.now(), jobs = []
    for (const n of [...g.scene.children]) { const far = n.name.startsWith('far') && file === 'car', raw = n.userData.name || n.name, name = raw.replace(/^far:?/, ''), inside = far || file === 'cabin' || /\.(HiFi|HK|BW)/.test(name) || /^(HK|BW)$/i.test(file); n.traverse(o => { if (o.isMesh) { o.frustumCulled = true; jobs.push((async () => { const c = o.material.name; o.material = await this.material(c, inside && c !== 'paint' && !(c === 'glass' && !far && file === 'car')); o.renderOrder = c === 'glass' ? 3 : /^b_|^blend|^icons|hud/.test(c) ? 2 : 0; if (c === 'glass') { o.geometry.computeBoundingSphere(); this.panes.push(o) } })()) } }); this.place(n, name, file, far) }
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
  /** стёкла рисуются от дальнего к ближнему: вызывать перед кадром */
  sort(cam) { const v = new THREE.Vector3(); for (const o of this.panes) o.renderOrder = 3+1/(1+v.copy(o.geometry.boundingSphere.center).applyMatrix4(o.matrixWorld).distanceTo(cam.position)) }
  ready(f) { return !!this.stat.ms[f] }
  paint(hex, metal = 0, rough = .32) { this.set('paint', { rgb: lin(hex), metal, rough }); this.set('paint_in', { rgb: lin(hex), rough: .45 }) }
  ambient(hex, k = 1) { const c = lin(hex); this.u.uAmb.value.set(...c.map(v => v*k)); const e = (m, p, w) => this.set(m, { emit: c.map(v => (v*(1-w)+w)*p*k), rgb: c.map(v => v*.3) }); e('ambient', 1.25, 0); e('ambient_core', 3.2, .08); e('ambient_wash', 0, 0) }
  /** свет машины, каждый от 0 до 1: { drl, beam, tail, brake, blink, dome }; силы из общей с Blender таблицы lights.py */
  lights(v = {}) { Object.assign(this.on, v); const S = this.info.states, q = {}; for (const [s, m] of Object.entries(S.on)) for (const [n, p] of Object.entries(m)) q[n] = Math.max(p*this.on[s], S.rest[n] || 0); for (const [n, p] of Object.entries(S.dome)) q[n] = p*this.on.dome; for (const [n, p] of Object.entries(q)) { const r = this.pal[this.idx[n]]; if (r?.glow) this.set(n, { emit: r.glow.map(c => c*p) }) } }
  /** яркость студии: 1 = день в студии, около .03 = вечер, когда видна подсветка салона */
  evening(k) { this.u.uEnv.value = k; this.u.uCab.value = k/(this.env.at || 1) }
  /** студия: панорама с логарифмической яркостью -> отражения */
  async studio() { const { data: d, width: W, height: H } = await this.pixels('studio'), a = new Float32Array(W*H*4); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const o = ((H-1-y)*W+x)*4, i = (y*W+x)*4; for (let c = 0; c < 3; c++) a[o+c] = (2**(d[i+c]/255*8)-1)/255*24; a[o+3] = 1 } const t = new THREE.DataTexture(a, W, H, THREE.RGBAFormat, THREE.FloatType); this.sh(a, W, H); t.mapping = THREE.EquirectangularReflectionMapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; this.equi = t; const p = new THREE.PMREMGenerator(this.r); this.env.out = p.fromEquirectangular(t).texture; this.env.size = W/4; this.pm = p }
  /** освещённость студии без препятствий (9 гармоник, яркость): с ней сравнивается запечённый свет, получается затенение отражений */
  sh(a, W, H) { const k = new Float64Array(9), s = 8; for (let y = s/2; y < H; y += s) { const th = (y/H-.5)*Math.PI, ny = Math.sin(th), c = Math.cos(th), w = c*(Math.PI*s/H)*(2*Math.PI*s/W); for (let x = s/2; x < W; x += s) { const ph = (x/W-.5)*2*Math.PI, nx = Math.cos(ph)*c, nz = Math.sin(ph)*c, o = (y*W+x)*4, L = (a[o]*.2126+a[o+1]*.7152+a[o+2]*.0722)*w; const Y = [.282095, .488603*nx, .488603*ny, .488603*nz, 1.092548*nx*ny, 1.092548*ny*nz, .315392*(3*ny*ny-1), 1.092548*nx*nz, .546274*(nx*nx-nz*nz)]; for (let i = 0; i < 9; i++) k[i] += L*Y[i] } } const A = [1, 2/3, 2/3, 2/3, .25, .25, .25, .25, .25], q = k.map((v, i) => v*A[i]*[.282095, .488603, .488603, .488603, 1.092548, 1.092548, .315392, 1.092548, .546274][i]), u = this.u.uSH.value; u[0].set(q[0], q[1], q[2], q[3]); u[1].set(q[4], q[5], q[6], q[7]); u[2].set(q[8], 0, 0, 0) }
  /** пол и стены студии: освещённость из Blender по вершинам, тень машины картинкой, блик считает шейдер */
  async ground() { const j = await (await fetch(this.base+'env/cyc.json')).json(), t = await new THREE.TextureLoader().loadAsync(this.base+'env/shadow.webp'), n = j.P.length/3, g = new THREE.BufferGeometry(), L = new Float32Array(n*4), M = new Uint8Array(n*4).fill(this.idx.floor); t.colorSpace = THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; this.shade = { map: t, box: j.box }; for (let i = 0; i < n; i++) { const v = (Math.max(0, j.C[i*3+1])/2)**(1/2.2); L.set([v, 1, 0, 128/255], i*4) }
    g.setAttribute('position', new THREE.Float32BufferAttribute(j.P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(j.N, 3)); g.setAttribute('_lit', new THREE.BufferAttribute(L, 4)); g.setAttribute('_pal', new THREE.BufferAttribute(M, 4)); g.setIndex(j.I); const o = this.floor = new THREE.Mesh(g, await this.material('floor')); o.name = 'floor'; o.frustumCulled = false; o.renderOrder = -1; this.root.add(o) }
  /** отражения внутри салона снимаются один раз из самой модели */
  probe(scene, at = [1.45, 1.12, .02]) { const hud = this.kit.hud; this.kit.hud = 0; const near = this.near; this.near = true; this.apply(); const old = this.env.cabin; for (const m of Object.values(this.live())) if (m.userData.inside) m.envMap = this.env.out; const bg = scene.background; scene.background = new THREE.Color(0, 0, 0); if (this.floor) this.floor.visible = false; const t = this.pm.fromScene(scene, 0, .06, 40, { size: this.env.size, position: new THREE.Vector3(...at) }); scene.background = bg; if (this.floor) this.floor.visible = true; this.env.cabin = t.texture; this.env.at = this.u.uEnv.value; this.u.uCab.value = 1; for (const m of Object.values(this.live())) if (m.userData.inside) m.envMap = t.texture; if (old) old.dispose(); this.kit.hud = hud; this.near = near; this.apply() }
  live() { const r = {}; this.car.traverse(o => { if (o.isMesh) r[o.material.name] = o.material }); return r }
}
