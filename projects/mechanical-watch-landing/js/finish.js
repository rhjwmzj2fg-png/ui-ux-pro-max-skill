// Surfaces of the watch: one shader, a table of finishes. Brushing, stripes, perlage and sunray are computed from
// the position on the part, so they stay sharp at any zoom; shade between parts comes baked with the model.
import * as THREE from 'three';
import { STUDIO_GLSL } from './studio.js';
import { SWELL_GLSL } from './dive.js';

const F = { POLISH: 0, GRAIN: 1, CIRCLE: 2, STRIPES: 3, PERLAGE: 4, SNAIL: 5, WALL: 6, SUNRAY: 7, FROST: 8 };

// f0: reflectance; body: diffuse colour; r: blur of the mirror; b: spread across the grain; n: grain contrast; own: what occluded rays see
const TABLE = {
  polish: { f0: [.80, .805, .81], r: .020, fin: F.POLISH },
  hand: { f0: [.95, .95, .95], r: .06, fin: F.POLISH, dome: .46, inlay: 1 },
  satin: { f0: [.56, .564, .57], r: .10, b: .26, n: 1, fin: F.GRAIN },
  caseback: { f0: [.735, .74, .745], r: .10, b: .28, n: .9, fin: F.CIRCLE },
  engraved: { f0: [.24, .245, .25], r: .45, fin: F.FROST, n: .6 },
  rehaut: { f0: [.54, .545, .55], r: .05, b: .12, n: .35, fin: F.CIRCLE },
  ceramic: { f0: [.075, .075, .078], body: 'ceramic', r: .006, fin: F.POLISH },
  platinum: { f0: [1.30, 1.30, 1.27], r: .42, fin: F.FROST, n: .5, recess: 1 },
  dial: { f0: [.014, .014, .015], body: 'dial', r: .006, fin: F.SUNRAY },
  print: { f0: [.04, .04, .04], body: [1.75, 1.75, 1.68], r: .4, fin: F.POLISH },
  lume: { f0: [.04, .04, .04], body: [1.9, 1.93, 1.78], r: .35, fin: F.FROST, n: .15, glow: 1, inlay: 1 },
  dark: { f0: [.04, .04, .04], body: [.02, .02, .02], r: .5, fin: F.POLISH },
  plate: { f0: [.74, .74, .73], r: .10, b: .26, n: .8, fin: F.PERLAGE },
  bridge: { f0: [.80, .80, .795], r: .075, b: .30, n: .8, fin: F.STRIPES },
  bunder: { f0: [.60, .605, .61], r: .30, fin: F.FROST, n: .5 },
  bside: { f0: [.70, .705, .71], r: .09, b: .24, n: .8, fin: F.WALL },
  bevel: { f0: [.88, .885, .89], r: .015, fin: F.POLISH },
  sink: { f0: [.88, .885, .89], r: .02, fin: F.POLISH },
  gilt: { f0: [.93, .69, .36], r: .25, fin: F.FROST, n: .4 },
  brass: { f0: [.88, .64, .32], r: .07, b: .20, n: .7, fin: F.CIRCLE },
  gold: { f0: [.95, .69, .36], r: .025, fin: F.POLISH },
  steel: { f0: [.76, .77, .785], r: .025, fin: F.POLISH },
  snail: { f0: [.72, .73, .745], r: .06, b: .22, n: .6, fin: F.SNAIL },
  blue: { f0: [.045, .095, .42], r: .02, fin: F.POLISH, edge: [.30, .42, .95] },
  slot: { f0: [.02, .02, .03], body: [.01, .01, .012], r: .4, fin: F.POLISH },
  ruby: { f0: [.07, .055, .06], body: [.45, .010, .045], r: .015, fin: F.POLISH, clear: 1 },
  balance: { f0: [.91, .70, .41], r: .035, b: .10, n: .4, fin: F.CIRCLE },
  spring: { f0: [.10, .17, .50], r: .06, fin: F.POLISH, edge: [.36, .46, .95] },
};

// tones of the drawing, sRGB, and how much of the surface's own colour goes into them
const WASH = { steel: [.950, .960, .938, 0], dial: [.935, .948, .922, .17], ceramic: [.935, .948, .922, .27], lume: [.992, .996, .985, 0], platinum: [.985, .99, .975, 0], print: [.30, .33, .30, 0], dark: [.62, .65, .61, 0] };

// shapes on the dial: a capsule, and the distance to the nearest hour marker
export const DIAL_GLSL = /* glsl */`
float seg(vec2 p, vec2 a, vec2 b, float r) { vec2 q = p - a, d = b - a; return length(q - d * clamp(dot(q, d) / dot(d, d), 0., 1.)) - r; }
// distance to the marker of hour h: a triangle at 12, bars at 3, 6 and 9, discs elsewhere
float markerAt(vec2 p, float h) {
  float b = h * .5235988, c = cos(b), s = sin(b);
  vec2 q = vec2(p.x * c - p.y * s, p.x * s + p.y * c);
  h = mod(h + 12., 12.);
  if (h < .5 || h > 11.5) return max(q.y - 13.12, dot(vec2(abs(q.x), q.y - 8.72), vec2(.9255, -.3786)));
  if (abs(h - 3.) < .5 || abs(h - 6.) < .5 || abs(h - 9.) < .5) { vec2 e = abs(q - vec2(0., 11.18)) - vec2(.865, 2.2); return max(e.x, e.y); }
  return length(q - vec2(0., 11.92)) - 1.34;
}
float hourOf(vec2 p) { return atan(p.x, p.y) / .5235988; }
float marker(vec2 p) { return markerAt(p, floor(hourOf(p) + .5)); } // the nearest one
`;

// the edge of the lume in the markers and hands, each in its own place at twelve o'clock (mm, below zero inside):
// 1 the triangle, 2 a bar, 3 a disc, 4 the hour hand, 5 the minute hand, 6 the seconds hand
const SEAM = { mark12: 1, bar: 2, dot: 3, hour: 4, minute: 5, second: 6 };
const SEAM_GLSL = /* glsl */`
uniform float uSeam;
float bar(vec2 p, vec2 b, float r) { vec2 e = abs(p) - b + r; return length(max(e, 0.)) + min(max(e.x, e.y), 0.) - r; }
float lumeEdge(vec2 p) {
  p.x = abs(p.x);
  if (uSeam < 1.5) return max(p.y - 12.91, dot(p - vec2(0., 8.72), vec2(.9255, -.3786)) + .21);
  if (uSeam < 2.5) return bar(p - vec2(0., 11.18), vec2(.655, 1.99), .10);
  if (uSeam < 3.5) return length(p - vec2(0., 11.92)) - 1.12;
  if (uSeam < 4.5) {
    vec2 q = p - vec2(0., 5.36); float l = length(q);
    float spoke = min(q.y < 0. ? q.x : l, dot(q, vec2(.866, .5)) > 0. ? abs(q.x * .5 - q.y * .866) : l);
    return min(max(l - 1.26, .125 - spoke), min(bar(p - vec2(0., 2.71), vec2(.27, .99), .06), max(7.06 - p.y, dot(p - vec2(.36, 7.06), vec2(.9363, .3511)))));
  }
  if (uSeam < 5.5) return max(max(p.x - .37, 2.75 - p.y), dot(p - vec2(.37, 11.15), vec2(.9556, .2947)));
  return length(p - vec2(0., 7.9)) - .6;
}
`;

const VERT = /* glsl */`
#ifndef SPRING
attribute vec4 _vis0, _vis1;
#endif
uniform float uApart; uniform vec4 uBare;
varying vec3 vW, vP;
centroid varying vec3 vN, vSee; centroid varying float vOpen; // baked shade changes fast across a thin wall: never read it outside the wall
#if FIN == 1
varying vec3 vT;
#endif
#ifdef BAND
#define PILLOW .034
attribute float aPhi;
uniform vec3 uLoop;       // radius, depth of the centre, unroll
float bandTaper(float ph) { float u = clamp((abs(ph) - .9425) / 1.6755, 0., 1.); return 1. - .11825 * u * u * (3. - 2. * u) - .09675 * u; }
#endif
#ifdef SPRING
uniform vec4 uSpring, uSpringB; uniform float uTheta;
#endif
void main() {
  vec3 p = position, n = normal;
  #ifdef SPRING
  // (t, side, height) to a point of the coil: the inner end turns with the balance, the coils draw in and open out
  float ct = p.x, ca = uSpringB.z - uSpring.z * (1. - ct) + uTheta * (1. - ct) * (1. - ct * .35);
  float cr = mix(uSpring.x, uSpring.y, ct) - uTheta * .052 * sin(3.14159 * ct) + p.y * uSpringB.y;
  vec2 cd = vec2(cos(ca), sin(ca)); p = vec3(cd * cr, uSpring.w + p.z * uSpringB.x); n = vec3(cd * n.x, n.z);
  vec4 v = vec4(.5, .5, .5, .75);
  #else
  // uBare: a place that comes to light before the rest: centre, radius (below zero: all that lies outside it), how much
  float bare = uBare.w * smoothstep(-.8, .8, sign(uBare.z) * (abs(uBare.z) - distance(p.xy, uBare.xy)));
  vec4 v = mix(_vis0, _vis1, max(uApart, bare));
  #endif
  vec3 b = v.xyz * 3.2 - 1.6;
  vP = p;
  #if FIN == 1
  vec3 t = vec3(0., 1., 0.);
  #ifndef BAND
  n = normalize(mix(n, vec3(n.x, p.y * .0135, n.z), smoothstep(.75, .95, abs(n.x))));   // the flanks are one long gentle curve
  #endif
  #endif
  #ifdef BAND
  float ph = aPhi + p.y / uLoop.x, c = cos(ph), s = sin(ph), r = uLoop.x + p.z;
  float pn = ph + p.y * PILLOW, cn = cos(pn), sn = sin(pn);   // every link is a touch fuller than the loop: its own play of light
  mat3 R = mat3(1., 0., 0., 0., cn, -sn, 0., sn, cn);
  p = vec3(p.x * bandTaper(ph), r * s, r * c - uLoop.y);
  n = R * n; b = R * b;
  #if FIN == 1
  t = R * t;
  #endif
  #elif defined(USE_INSTANCING)
  p = (instanceMatrix * vec4(p, 1.)).xyz; n = mat3(instanceMatrix) * n; b = mat3(instanceMatrix) * b;
  #endif
  mat3 M = mat3(modelMatrix);
  vec4 w = modelMatrix * vec4(p, 1.);
  vW = w.xyz; vN = M * n; vSee = M * b; vOpen = v.w * 2. - .5;
  #if FIN == 1
  vT = M * t;
  #endif
  gl_Position = projectionMatrix * viewMatrix * w;
}`;

const FRAG = /* glsl */`
uniform highp mat4 modelMatrix;
uniform sampler2D uNoise;
uniform vec3 uF0, uBody, uEdge;
uniform vec4 uFin;        // blur, spread, grain, own light
uniform float uFade, uExposure, uTime, uWater, uGlow, uGlowSelf, uNear;
uniform vec4 uSurf;       // the water line on screen: height from the bottom, swell, pixels per css px, strength
uniform vec3 uDraw;       // the edge of the tracing sheet on screen: axis and offset (drawing.js)
uniform vec4 uWash;       // what the surface looks like on the drawing, and how much of its own colour shows in it
varying vec3 vW, vP;
centroid varying vec3 vN, vSee; centroid varying float vOpen;
#if FIN == 1
varying vec3 vT;
#endif
#ifdef DIAL
${DIAL_GLSL}
uniform vec3 uBodyB; uniform float uWipe, uSun, uSunB;
uniform vec4 uHands;      // hour, minute, second angle, shade strength
uniform vec3 uKey;        // direction of the key light in dial space
float handShade(vec2 p) {
  float s = 1.;
  vec2 o = uKey.xy / max(uKey.z, .35);
  vec2 dh = vec2(sin(uHands.x), cos(uHands.x)), dm = vec2(sin(uHands.y), cos(uHands.y)), ds = vec2(sin(uHands.z), cos(uHands.z));
  vec2 a = p + o * .6, b = p + o * .93, c = p + o * 1.23;
  s *= 1. - .62 * smoothstep(.30, -.24, min(min(seg(a, vec2(0.), dh * 8.2, .42), length(a - dh * 5.36) - 1.5), length(a) - 1.2));
  s *= 1. - .55 * smoothstep(.42, -.34, min(seg(b, dm * 1.5, dm * 13., .55), length(b) - 1.05));
  s *= 1. - .38 * smoothstep(.40, -.30, min(seg(c, -ds * 4.9, ds * 13.8, .05), min(length(c - ds * 7.9) - .8, length(c) - .95)));
  return mix(1., s, uHands.w);
}
float markShade(vec2 p) {
  vec2 o = uKey.xy / max(uKey.z, .35);
  return (1. - .60 * exp(-max(marker(p), 0.) / .20)) * (1. - .50 * smoothstep(.26, -.20, marker(p + o * .36)));
}
#endif
#ifdef CERAMIC
uniform vec3 uBodyB; uniform float uWipe;
#endif
#ifdef INLAY
${SEAM_GLSL}
#endif
${STUDIO_GLSL}
${SWELL_GLSL}
vec3 toWorld(vec3 v) { return mat3(modelMatrix) * v; }
float grain(vec2 p) { return texture2D(uNoise, p).r + texture2D(uNoise, p * vec2(.37, 1.7) + .31).g - 1.; }
float caustic(vec3 p) {
  vec2 q = p.xz * .055 + p.y * .02; float t = uTime * .35;
  float a = 0.; mat2 R = mat2(.8, .6, -.6, .8);
  for (int i = 0; i < 3; i++) { q = R * q + vec2(t * .13, -t * .09); vec2 s = sin(q * 3.1 + vec2(t, t * 1.3) + sin(q.yx * 2.3 - t)); a += 1. - abs(s.x + s.y) * .5; q *= 1.45; }
  return pow(a / 3., 5.) * 5.;
}
// filmic curve: deep blacks, soft shoulder
vec3 film(vec3 c) { c = max(c, 0.); return clamp((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0., 1.); }
void main() {
  vec3 n = normalize(vN), v = normalize(cameraPosition - vW);
  if (dot(n, v) < 0.) n = normalize(n - v * dot(n, v) * 1.02);
  #if defined(DOME) || defined(RECESS)
    vec3 axis = normalize(toWorld(vec3(0., 0., 1.)));
    #ifdef DOME
    n = normalize(n + toWorld(vec3(clamp(vP.x / .5, -1., 1.), 0., 0.)) * DOME * smoothstep(.8, .98, dot(n, axis)));   // a hand is a touch domed: each side catches its own light
    #else
    n = normalize(mix(n, axis, smoothstep(.012, .045, length(fwidth(vP)) * .7)));   // from afar the walls of an engraving are thinner than a pixel and pass for its floor
    #endif
  #endif
  float far = 0., seam = 0.;
  #ifdef INLAY
    // the groove between a frame and its lume is a few pixels wide at best: its walls would break into dots, so they take the
    // shade of what lies next to them, and the groove is a drawn line, never thinner than a pixel
    float mmpx = length(fwidth(vP)) * .7;
    if (uSeam > .5) {
      mmpx = length(fwidth(vP.xy)) * .7;   // across the dial: the walls of the groove count as near as its floor
      float e = lumeEdge(vP.xy), w = max(fwidth(e), .9 * mmpx), a = abs(e), fine = smoothstep(.03, .06, mmpx), at = -.014; vec3 up = normalize(toWorld(vec3(0., 0., 1.)));
      #ifdef BODY
      far = smoothstep(.13, .09, a) * smoothstep(.007, .018, mmpx); n = normalize(mix(n, up, far));          // the rounded rim of the lume: as its top
      #else
      far = smoothstep(.55, .25, abs(dot(n, up))) * step(a, .03) * smoothstep(.007, .018, mmpx); n = normalize(n + up * far);   // the wall of the frame: as the bevel over it
      at = mix(at, .010, fine);   // from afar the frame has its share of the line: seen from the side it hides the rim of the lume
      #endif
      seam = clamp(.5 + (max(.028, .5 * w) - abs(e - at)) / w, 0., 1.) * smoothstep(.007, .018, mmpx) * smoothstep(.13, .05, mmpx) * mix(.62, .80, fine);
    } else {
      far = smoothstep(.016, .05, mmpx);
      n = normalize(mix(n, normalize(toWorld(vec3(0., 0., 1.))), far * smoothstep(.62, .30, vOpen)));
    }
  #endif
  vec3 dx = dFdx(vN), dy = dFdy(vN);
  float curve = min(dot(dx, dx) + dot(dy, dy), .35);
  vec3 B = vec3(0.), T = vec3(0.);
  float blur = uFin.x, spread = 0., tone = 1.;
  vec3 f0 = uF0;
  #if FIN != 0
  float px = length(fwidth(vP)) * .7;      // mm per pixel
  #endif
  #if FIN == 1
    T = vT - n * dot(vT, n); if (dot(T, T) < .02) T = cross(n, toWorld(vec3(1., 0., 0.)));   // end faces lie across the brushing
    T = normalize(T); B = cross(n, T);
    #ifndef BAND
    blur = mix(blur, .30, smoothstep(.75, .95, abs(dot(n, normalize(toWorld(vec3(1., 0., 0.)))))));   // the long flanks read as one soft gradient
    #endif
    float g = grain(vec2(vP.x * 1.9, vP.y * .0075)) + .6 * grain(vec2(vP.x * .43 + .2, vP.y * .005));   // hairlines one to three millimetres long
    n = normalize(n + B * g * .075 * uFin.z); tone += g * .10 * uFin.z; spread = uFin.y;
  #elif FIN == 2 || FIN == 5 || FIN == 7
    vec2 rd = vP.xy; float rr = max(length(rd), .05); rd /= rr;
    vec3 tl = vec3(-rd.y, rd.x, 0.);
    #if FIN == 5
      float zone = rr < 4.1 ? -1. : 1.; tl = normalize(tl + vec3(rd, 0.) * .75 * zone);
    #elif FIN == 7
      tl = vec3(rd, 0.);
    #endif
    T = toWorld(tl); T = normalize(T - n * dot(T, n)); B = cross(n, T);
    #if FIN == 7
      float g = 0.;
    #else
      float across = mix(vP.z, rr, smoothstep(.35, .65, abs(dot(n, normalize(toWorld(vec3(0., 0., 1.)))))));
      float g = grain(vec2(across * 1.7, .11 + vP.x * .004)) + .5 * grain(vec2(across * .5 + .4, .7));
      #if FIN == 5
      g = grain(vec2(dot(vP.xy, vec2(-tl.y, tl.x)) * 1.5, zone * .2 + .3));
      #endif
    #endif
    n = normalize(n + B * g * .06 * uFin.z); tone += g * .09 * uFin.z; spread = uFin.y;
  #elif FIN == 3
    // stripes: each pass of the tool leaves arcs across its band and a shallow hollow along it
    const float PITCH = 2.05;
    vec2 d1 = vec2(.866, .5), d2 = vec2(-.5, .866);
    float s = dot(vP.xy, d2) / PITCH, k = fract(s) - .5, along = dot(vP.xy, d1);
    float soft = clamp(1.4 - px / PITCH * 4., 0., 1.);
    vec3 tl = normalize(vec3(d2 + d1 * k * 1.5, 0.));
    T = toWorld(tl); T = normalize(T - n * dot(T, n)); B = cross(n, T);
    float arc = along + k * k * PITCH * 1.5;
    float g = grain(vec2(arc * 1.5, k * .06 + floor(s) * .37));
    vec3 across = toWorld(vec3(d2, 0.));
    n = normalize(n + (across * k * .30 + B * (g * .07 * uFin.z + k * .16)) * soft); tone += (g * .08 - .10 * smoothstep(.40, .5, abs(k))) * soft; spread = uFin.y;
  #elif FIN == 4
    // perlage: overlapping rings of a turning peg, the later one covers the earlier
    const float S = .98; vec2 q = vP.xy / S; vec2 cell = floor(q), best = vec2(0.); float bd = 9.;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
      vec2 c = cell + vec2(float(i), float(j)); c.x += .5 * mod(c.y, 2.);
      vec2 o = q - c - .5; float l = length(o); if (l < .84) { best = o; bd = l; }
    }
    // calmer at a glancing angle, where the fans of the rings would add up to a weave
    float soft = clamp(1.5 - px / S * 3., 0., 1.) * mix(.10, 1., smoothstep(.30, .85, dot(n, v))); vec2 rd = best / max(bd, .02);
    vec3 tl = vec3(-rd.y, rd.x, 0.); T = toWorld(tl); T = normalize(T - n * dot(T, n)); B = cross(n, T);
    float g = grain(vec2(bd * 1.9 + dot(floor(q - best + .5), vec2(.37, .73)), .4));
    n = normalize(n + (B * (g * .06 * uFin.z + (bd - .42) * .16)) * soft); tone += (g * .07 - .16 * smoothstep(.74, .84, bd)) * soft; spread = uFin.y * mix(.2, 1., soft);
    #define ISO (1. - soft)
  #elif FIN == 6
    vec3 zl = toWorld(vec3(0., 0., 1.)); T = cross(n, zl); T = dot(T, T) > .01 ? normalize(T) : vec3(1., 0., 0.); B = cross(n, T);
    float g = grain(vec2(vP.z * 1.8, (vP.x + vP.y) * .02)); n = normalize(n + B * g * .06 * uFin.z); tone += g * .08; spread = uFin.y;
  #elif FIN == 8
    float g = grain(vP.xy * 1.3 + vP.z) * clamp(1.4 - px * 7., 0., 1.); tone += g * .22 * uFin.z;
  #endif
  float nv = clamp(dot(n, v), 0., 1.);
  vec3 r = normalize(reflect(-v, n) + vW * uNear);   // the panels stand close by: a flat face shows a gradient, not one tone
  float s2 = blur * blur + curve * .55;
  vec3 dB = 2. * (dot(B, v) * n + nv * B) * spread, dT = 2. * (dot(T, v) * n + nv * T) * blur * .35;
  #if FIN == 4
  s2 += ISO * .09;   // rings seen together scatter the light evenly
  #endif
  #ifdef DIAL
    // lacquer over a sunray-brushed base: the mirror on top, the fan of light below
    float rad = length(vP.xy), front = smoothstep(uWipe - .5, uWipe + .5, rad);
    vec3 body = mix(uBodyB, uBody, front); float sun = mix(uSunB, uSun, front);
    float fres = pow(1. - nv, 5.); vec3 fr = f0 + (1. - f0) * fres;
    float open = clamp(vOpen + dot(vSee, n) * .667, 0., 1.), seen = smoothstep(.02, .9, vOpen + dot(vSee, r));
    float hs = handShade(vP.xy) * markShade(vP.xy);
    vec3 E = studio(n, vec3(0.), vec3(0.), .9) * open;
    vec3 col = body * E * hs * .9;
    vec3 fan = studio(r, dB * 0. + 2. * nv * B * .42, vec3(0.), .02);
    col += body * fan * sun * open * hs;
    col += studio(r, vec3(0.), vec3(0.), s2) * fr * seen;
  #else
    vec3 fr;
    #ifdef EDGE
      fr = mix(f0, uEdge, pow(1. - nv, 2.2));
    #else
      fr = f0 + (1. - f0) * pow(1. - nv, 5.);
    #endif
    float open = clamp(vOpen + dot(vSee, n) * .667 + far * .35, 0., 1.), look = vOpen + dot(vSee, r) + far * .5;
    #ifdef BODY
      #ifdef CERAMIC
        float ang = fract(atan(vP.x, vP.y) / 6.2831853);
        vec3 body = mix(uBodyB, uBody, smoothstep(uWipe - .012, uWipe + .012, ang));
      #else
        vec3 body = uBody;
      #endif
      float seen = smoothstep(.02, .9, look);
      vec3 E = studio(n, vec3(0.), vec3(0.), .9) * open;
      vec3 col = body * E * tone;
      #ifdef CLEAR
        col += body * studio(refract(-v, n, .57), vec3(0.), vec3(0.), .06) * .9 + body * pow(1. - nv, 1.5) * .25;
      #endif
      col += studio(r, vec3(0.), vec3(0.), s2) * fr * seen;
    #else
      // metal: what a blocked ray meets is more metal, dimmer
      float seen = smoothstep(.0, .82, look + uFin.y * .25);
      vec3 mirror = studio(r, dB, dT, s2);
      vec3 near = (uSky + uFloor) * .20 * (f0 * .6 + .2);
      vec3 col = mix(near * (.35 + .65 * open), mirror, seen) * fr * tone;
    #endif
  #endif
  if (uWater > .001) col *= 1. + uWater * caustic(vW) * (.25 + .75 * max(n.y, 0.)) * .8;
  #ifdef GLOW
    col += vec3(.17, .92, .60) * uGlow * uGlowSelf * (.95 + .35 * nv);
  #endif
  col *= 1. - seam;
  col = film(col * uExposure);
  if (uSurf.w > .001) {
    // what is under the water line goes green and dim; the line itself is a bright thread
    vec2 q = gl_FragCoord.xy / uSurf.z; float d = q.y - uSurf.x + swell(q.x, uTime, uSurf.y);
    vec3 wet = mix(vec3(.50, .67, .60), vec3(.17, .33, .275), smoothstep(0., 460., -d));   // the deeper, the greener and the dimmer
    col = mix(col, col * wet + vec3(.004, .018, .014), smoothstep(.7, -.7, d) * uSurf.w);
    col += vec3(.55, .75, .66) * exp(-d * d / 1.6) * uSurf.w * .55 + vec3(.10, .16, .13) * exp(-max(-d, 0.) / 9.) * step(d, 0.) * uSurf.w;
  }
  vec3 shown = mix(col * 12.92, 1.055 * pow(max(col, vec3(.0031308)), vec3(.41666)) - .055, step(.0031308, col));
  // under the tracing sheet: paper with a light wash, the lines are drawn over it
  float drawn = clamp(dot(gl_FragCoord.xy, uDraw.xy) + uDraw.z + .5, 0., 1.);
  if (drawn > 0.) {
    vec3 w = uWash.rgb;
    #if defined(DIAL) || defined(CERAMIC)
      w = mix(w, pow(max(body, 0.), vec3(.4545)), uWash.w);
    #endif
    w *= mix(.84, 1., smoothstep(.1, .95, open)) * (.93 + .08 * clamp(dot(normalize(vN), vec3(-.43, .60, .67)), 0., 1.));
    shown = mix(shown, w, drawn);
  }
  gl_FragColor = vec4(shown, 1.) * uFade;
}`;

export function createFinishes(renderer, studio) {
  // white noise, filtered by the hardware: the grain of every brushed surface
  const N = 256, px = new Uint8Array(N * N * 4); let s = 1234567;
  for (let i = 0; i < px.length; i++) { s = (s * 1664525 + 1013904223) >>> 0; px[i] = s >>> 24; }
  const noise = new THREE.DataTexture(px, N, N); noise.wrapS = noise.wrapT = THREE.RepeatWrapping;
  noise.minFilter = THREE.LinearMipmapLinearFilter; noise.magFilter = THREE.LinearFilter; noise.generateMipmaps = true;
  noise.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); noise.needsUpdate = true;

  const shared = {
    dialA: { value: new THREE.Vector3() }, dialB: { value: new THREE.Vector3() }, dialWipe: { value: -2 }, sunA: { value: 0 }, sunB: { value: 0 },
    bezelA: { value: new THREE.Vector3() }, bezelB: { value: new THREE.Vector3() }, bezelWipe: { value: -.1 },
    draw: { value: new THREE.Vector3(1, 0, -1e9) }, // the tracing sheet, far away
    hands: { value: new THREE.Vector4(0, 0, 0, 1) }, key: { value: new THREE.Vector3(-.5, .6, .6) },
  };
  const all = [];
  // group: { fade, apart, bare, glow, loop } uniform objects of the part the surface belongs to
  function make(name, group, { band = false, seam = '' } = {}) {
    const t = TABLE[name]; if (!t) throw new Error('no finish: ' + name);
    const defines = { FIN: t.fin };
    if (band) defines.BAND = 1;
    if (name === 'dial') defines.DIAL = 1;
    if (t.body) defines.BODY = 1;
    if (t.body === 'ceramic') defines.CERAMIC = 1;
    if (t.dome) defines.DOME = t.dome.toFixed(2); if (t.recess) defines.RECESS = 1; if (t.inlay) defines.INLAY = 1;
    if (t.clear) defines.CLEAR = 1; if (t.edge) defines.EDGE = 1; if (t.glow) defines.GLOW = 1;
    const pale = WASH[name] || WASH.steel;
    const own = Array.isArray(t.body) ? { value: new THREE.Vector3(...t.body) } : t.body === 'dial' ? shared.dialA : t.body === 'ceramic' ? shared.bezelA : { value: new THREE.Vector3() };
    const m = new THREE.ShaderMaterial({
      name, defines, vertexShader: VERT, fragmentShader: FRAG, premultipliedAlpha: true,
      uniforms: {
        ...studio.uniforms, uDraw: shared.draw, uWash: { value: new THREE.Vector4(...pale) }, uNoise: { value: noise }, uF0: { value: new THREE.Vector3(...t.f0) }, uBody: own, uEdge: { value: new THREE.Vector3(...(t.edge || [1, 1, 1])) },
        uSeam: { value: SEAM[seam] || 0 }, uFin: { value: new THREE.Vector4(t.r, t.b || 0, t.n || 0, 0) }, uFade: group.fade, uApart: group.apart, uBare: group.bare || { value: new THREE.Vector4() }, uGlowSelf: group.glow || { value: 1 }, uLoop: group.loop || { value: new THREE.Vector3(31, 23.386, 0) },
        ...(name === 'dial' ? { uBodyB: shared.dialB, uWipe: shared.dialWipe, uSun: shared.sunA, uSunB: shared.sunB, uHands: shared.hands, uKey: shared.key } : {}),
        ...(t.body === 'ceramic' ? { uBodyB: shared.bezelB, uWipe: shared.bezelWipe } : {}),
      },
    });
    m.extensions = { derivatives: true };
    all.push(m); return m;
  }
  return { make, shared, all, noise };
}
