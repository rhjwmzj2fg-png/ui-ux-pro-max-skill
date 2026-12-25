/* «Путь автомобиля»: карта на сфере. WebGL рисует рельеф, берега, границы и огни городов,
   поверх него обычный canvas: маршрут по прямой, отметки и подписи.
   Прокрутка задаёт только цель. Карта догоняет её с инерцией и жёстким пределом скорости,
   время считается по часам, поэтому на 60 и 120 Гц движение одинаковое. */
(function () {
  'use strict';
  var d = document, w = window, RAD = Math.PI / 180, EARTH = 6371;
  var BASE = ((d.currentScript && d.currentScript.src) || 'assets/js/road.js').replace(/js\/road\.js.*$/, '');
  var CREAM = '252,237,208', RED = '255,86,56';

  var CITY = {
    munich: [11.575, 48.137, 'Мюнхен'], seoul: [126.98, 37.57, 'Сеул'], shanghai: [121.47, 31.23, 'Шанхай'],
    msk: [37.62, 55.755, 'Москва'], spb: [30.32, 59.94, 'Санкт-Петербург'], krd: [38.98, 45.04, 'Краснодар'], kazan: [49.12, 55.79, 'Казань'],
    ekb: [60.6, 56.84, 'Екатеринбург'], nsk: [82.92, 55.03, 'Новосибирск'], vlad: [131.89, 43.115, 'Владивосток']
  };
  var FROM = { europe: 'munich', korea: 'seoul', china: 'shanghai' };
  /* где ищем: широта и долгота рынка, чтобы у Кореи не загорались чужие города */
  var MARKET = { europe: [5, 17, 45, 54], korea: [126, 129.7, 34.3, 37.95], china: [113, 122.4, 27.5, 36.5] };

  /* подписи карты: вид (0 город, 1 страна, 2 вода), крупность, от которой видна, координаты, текст; у морей ещё полуоси в градусах */
  var PLACES = [];
  function places(kind, min, list) { list.split(';').forEach(function (q) { var c = q.split(','); PLACES.push({ k: kind, min: min, lon: +c[0], lat: +c[1], name: c[2], rx: +c[3] || 0, ry: +c[4] || 0, a: 0 }); }); }
  places(2, .036, '34.5,43.2,Чёрное море,5,1.3;50.6,41.8,Каспийское море,2.1,4;134.6,39.9,Японское море,4,3;17.8,35.4,Средиземное море,4.5,2;42,72.6,Баренцево море,11,2.6;149,54,Охотское море,6,4');
  places(2, .09, '18.8,56,Балтийское море,2.2,1.2;3.4,56.4,Северное море,4,2.5;123.2,35.4,Жёлтое море,2.6,2;108.6,53.9,Байкал;38.2,65.7,Белое море,1.7,.6;125.2,29.2,Восточно-Китайское море,2.6,2');
  places(1, .034, '96,62,Россия;67.6,48,Казахстан;103.4,35.4,Китай;103.6,46.4,Монголия;79,22.6,Индия;54,32.4,Иран');
  places(1, .11, '10.2,51.2,Германия;2.6,46.7,Франция;19,51.6,Польша;28.3,53.1,Беларусь;31.4,49,Украина;34.6,38.8,Турция;63.4,42,Узбекистан;15.6,61.6,Швеция;26.4,63.4,Финляндия;12.6,43,Италия;138.2,36.7,Япония;128.1,36.4,Корея;25,45.8,Румыния;14.2,47.4,Австрия;15.5,49.7,Чехия');
  places(0, .075, '37.62,55.755,Москва;116.4,39.9,Пекин;82.92,55.03,Новосибирск;139.69,35.69,Токио;13.4,52.52,Берлин;28.98,41.01,Стамбул;121.47,31.23,Шанхай;60.6,56.84,Екатеринбург');
  places(0, .16, '30.32,59.94,Санкт-Петербург;131.89,43.115,Владивосток;126.98,37.57,Сеул;104.3,52.29,Иркутск;92.87,56.01,Красноярск;73.37,54.99,Омск;135.07,48.48,Хабаровск;113.5,52.03,Чита;49.12,55.79,Казань;129.73,62.03,Якутск;106.91,47.92,Улан-Батор;76.95,43.25,Алматы;71.43,51.13,Астана;87.62,43.83,Урумчи;126.65,45.75,Харбин;2.35,48.86,Париж;-0.13,51.51,Лондон;21.01,52.23,Варшава;27.56,53.9,Минск;30.52,50.45,Киев;69.24,41.3,Ташкент;49.87,40.41,Баку;12.48,41.89,Рим;16.37,48.21,Вена;18.07,59.33,Стокгольм;108.94,34.34,Сиань;104.07,30.67,Чэнду;114.3,30.59,Ухань;40.54,64.54,Архангельск;33.08,68.97,Мурманск');
  places(0, .3, '38.98,45.04,Краснодар;44,56.33,Нижний Новгород;50.15,53.2,Самара;44.51,48.71,Волгоград;39.72,47.23,Ростов-на-Дону;39.2,51.66,Воронеж;55.97,54.74,Уфа;56.25,58.01,Пермь;61.4,55.16,Челябинск;65.53,57.15,Тюмень;107.61,51.83,Улан-Удэ;127.53,50.27,Благовещенск;32.05,54.78,Смоленск;35.9,56.86,Тверь;37.62,54.2,Тула;11.575,48.137,Мюнхен;14.42,50.09,Прага;9.99,53.55,Гамбург;8.68,50.11,Франкфурт;9.18,48.78,Штутгарт;9.19,45.46,Милан;8.54,47.37,Цюрих;24.11,56.95,Рига;25.28,54.69,Вильнюс;24.94,60.17,Хельсинки;24.75,59.44,Таллин;19.04,47.5,Будапешт;44.79,41.72,Тбилиси;39.73,43.6,Сочи;83.78,53.35,Барнаул;84.95,56.48,Томск;123.43,41.8,Шэньян;121.61,38.91,Далянь;120.38,36.07,Циндао;118.78,32.06,Нанкин;120.16,30.29,Ханчжоу;117.28,31.86,Хэфэй;115.89,28.68,Наньчан;129.04,35.1,Пусан;128.6,35.87,Тэгу;127.38,36.35,Тэджон;125.75,39.03,Пхеньян;130.42,33.59,Фукуока;135.5,34.69,Осака;103.82,36.06,Ланьчжоу');

  /* ---------- вычисления ---------- */
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function seg(v, a, b) { return clamp((v - a) / (b - a), 0, 1); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function soft(t) { return t * t * t * (t * (t * 6 - 15) + 10); }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function sum(a, ka, b, kb) { return [a[0] * ka + b[0] * kb, a[1] * ka + b[1] * kb, a[2] * ka + b[2] * kb]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function unit(a) { var l = Math.sqrt(dot(a, a)) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function sph(lon, lat) { var c = Math.cos(lat * RAD); return [c * Math.cos(lon * RAD), c * Math.sin(lon * RAD), Math.sin(lat * RAD)]; }
  function angle(a, b) { return Math.acos(clamp(dot(a, b), -1, 1)); }
  /* точка на прямой между городами: по поверхности Земли это дуга большого круга */
  function slerp(a, b, t) { var g = angle(a, b), s = Math.sin(g); return s < 1e-5 ? a : unit(sum(a, Math.sin((1 - t) * g) / s, b, Math.sin(t * g) / s)); }
  function frame(p) { var e = unit(cross([0, 0, 1], p)); return { e: e, n: cross(p, e) }; }
  /* разгон, ровный ход, торможение */
  function cruise(t) { var a = .16, b = .24, v = 1 / (1 - (a + b) / 2); return t < a ? v * t * t / (2 * a) : t < 1 - b ? v * (t - a / 2) : 1 - v * (1 - t) * (1 - t) / (2 * b); }

  /* ---------- данные ---------- */
  function decode(b64) {
    var s = atob(b64), i = 0, out = [], x = 0, y = 0;
    function v() { var r = 0, k = 1, b; do { b = s.charCodeAt(i++); r += (b & 127) * k; k *= 128; } while (b & 128); return r % 2 ? -(r + 1) / 2 : r / 2; }
    while (i < s.length) { var n = v(), l = new Int16Array(n * 2); for (var j = 0; j < n; j++) { x += v(); y += v(); l[j * 2] = x; l[j * 2 + 1] = y; } out.push(l); }
    return out;
  }
  function chain(lines) {
    var n = 0, o = 0; lines.forEach(function (l) { n += l.length + 2; });
    var a = new Int16Array(n); lines.forEach(function (l) { a.set(l, o); o += l.length; a[o++] = 32767; a[o++] = 0; });
    return a;
  }

  /* ---------- WebGL ---------- */
  var HEAD = '#version 300 es\nprecision highp float;uniform vec3 uE,uX,uY,uZ,uT;uniform vec2 uC,uR;uniform float uK;\n';
  var SPH = 'vec3 sph(vec2 c){vec2 r=radians(c*.01);float k=cos(r.y);return vec3(k*cos(r.x),k*sin(r.x),sin(r.y));}float front(vec3 p){return smoothstep(.0,.09,(dot(p,uE)-1.)/(length(uE)-1.));}\n';
  var SRC = {
    globe: ['void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0.,1.);}',
      `uniform sampler2D uArea,uWorld;uniform float uF,uOn;out vec4 o;
      void main(){
        vec2 q=(gl_FragCoord.xy-uC)/uK;vec3 d=normalize(uZ+q.x*uX+q.y*uY);
        float b=dot(uE,d),m=sqrt(max(dot(uE,uE)-b*b,0.)),off=max(m-1.,0.);
        vec3 sky=mix(vec3(.0025,.066,.056),vec3(.004,.092,.078),exp(-off*3.));
        sky+=vec3(.05,.26,.21)*exp(-off*19.)*.85+vec3(.62,.60,.48)*exp(-off*120.)*.30;
        vec3 P=normalize(uE+d*(-b-sqrt(max(1.-m*m,0.))));
        vec2 g=vec2(atan(P.y,P.x),asin(clamp(P.z,-1.,1.)))*57.29578;
        vec2 a=vec2((g.x+12.)/164.,(74.-g.y)/56.),t=vec2((g.x+180.)/360.,(90.-g.y)/180.),tx=dFdx(t),ty=dFdy(t);
        tx.x-=floor(tx.x+.5);ty.x-=floor(ty.x+.5);
        float in_=smoothstep(-12.,-8.,g.x)*(1.-smoothstep(148.,152.,g.x))*smoothstep(18.,21.,g.y)*(1.-smoothstep(71.,74.,g.y));
        float y=mix(textureGrad(uWorld,t,tx,ty).r,texture(uArea,a).r,in_);y=mix(.21,y,uOn);
        vec3 sea=mix(vec3(.0,.050,.045),vec3(.010,.140,.122),clamp(y/.30,0.,1.));
        float h=clamp((y-.42)/.58,0.,1.);
        vec3 land=mix(vec3(.022,.170,.144),vec3(.078,.360,.300),smoothstep(.12,.62,h));
        land=mix(land,vec3(.66,.72,.60),smoothstep(.56,1.,h)*.85);
        vec3 c=mix(sea,land,smoothstep(.33,.41,y));
        float r=distance(P,uT);c*=mix(.40,1.12,exp(-r*r/(uF*uF)));
        float f=1.-max(dot(P,-d),0.);c+=vec3(.045,.235,.19)*pow(f,3.2)*.7;
        float aa=b<0.?clamp((1.-m)*uK/max(-b,.001)+.5,0.,1.):0.;
        c=mix(sky,c,aa);c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.;
        o=vec4(c,1.);
      }`],
    line: [SPH + `layout(location=0) in vec2 a;layout(location=1) in vec2 b;uniform float uH;out float vS,vA;
      void main(){
        gl_Position=vec4(2.,2.,2.,1.);vS=0.;vA=0.;if(a.x>20000.||b.x>20000.)return;
        vec3 A=sph(a),B=sph(b),p=A-uE,q=B-uE;float zp=dot(p,uZ),zq=dot(q,uZ);if(zp<.01||zq<.01)return;
        vec2 s=uC+uK*vec2(dot(p,uX),dot(p,uY))/zp,e=uC+uK*vec2(dot(q,uX),dot(q,uY))/zq,t=e-s;float l=length(t);t=l>.001?t/l:vec2(1.,0.);
        float k=(gl_VertexID&1)==0?-1.:1.;bool z=gl_VertexID>1;vS=k*(uH+1.);vA=front(z?B:A);
        vec2 c=(z?e+t*uH*.6:s-t*uH*.6)+vec2(-t.y,t.x)*vS;gl_Position=vec4(c/uR*2.-1.,0.,1.);
      }`, 'in float vS,vA;uniform float uH;uniform vec4 uCol;out vec4 o;void main(){o=vec4(uCol.rgb,uCol.a*vA*(1.-smoothstep(uH-.5,uH+.6,abs(vS))));}'],
    dots: [SPH + `layout(location=0) in vec2 a;layout(location=1) in float g;uniform float uS,uP;out float vA;
      void main(){
        vec3 A=sph(a),p=A-uE;float z=dot(p,uZ);gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;vA=0.;
        float on=g<.5?smoothstep(.17,.42,uS):g<1.5?smoothstep(.09,.24,uS):g<2.5?smoothstep(.045,.12,uS):1.;
        if(z<.01||on<=0.)return;vec2 s=uC+uK*vec2(dot(p,uX),dot(p,uY))/z;
        float k=clamp(pow(uS/.25,.34),.55,1.5);vA=on*front(A)*(.42+.145*g);gl_PointSize=(3.4+g*1.75)*k*uP;gl_Position=vec4(s/uR*2.-1.,0.,1.);
      }`, 'in float vA;out vec4 o;void main(){vec2 c=gl_PointCoord*2.-1.;float r=dot(c,c);if(r>1.)discard;float v=(exp(-r*13.)+.20*exp(-r*2.6))*(1.-r);o=vec4(vec3(1.,.87,.66)*v*vA,1.);}']
  };

  function Globe(canvas, M) {
    var gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' }); if (!gl) return null;
    var prog = {}, vao = {}, count = {}, tex = {}, on = 0, dead = false;
    function sh(type, src) { var s = gl.createShader(type); gl.shaderSource(s, HEAD + src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(s)); return s; }
    function make(name) {
      var p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, SRC[name][0])); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, SRC[name][1])); gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getProgramInfoLog(p));
      var u = {}; for (var i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { var a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); }
      prog[name] = { p: p, u: u };
    }
    function lines(name, data) {
      vao[name] = gl.createVertexArray(); gl.bindVertexArray(vao[name]); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
      for (var i = 0; i < 2; i++) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 2, gl.SHORT, false, 4, i * 4); gl.vertexAttribDivisor(i, 1); }
      count[name] = data.length / 2 - 1;
    }
    function image(name, unit_, src, mip) {
      gl.activeTexture(gl.TEXTURE0 + unit_); tex[name] = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex[name]);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 1, 1, 0, gl.RED, gl.UNSIGNED_BYTE, new Uint8Array([54]));
      var im = new Image(); im.decoding = 'async';
      im.onload = function () {
        function put() {
          if (gl.isContextLost()) return;
          try {
            gl.activeTexture(gl.TEXTURE0 + unit_); gl.bindTexture(gl.TEXTURE_2D, tex[name]); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
            gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, mip ? gl.REPEAT : gl.CLAMP_TO_EDGE);
            var af = gl.getExtension('EXT_texture_filter_anisotropic'); if (af) gl.texParameterf(gl.TEXTURE_2D, af.TEXTURE_MAX_ANISOTROPY_EXT, 4);
            on += .5; G.fresh = true; if (G.onready && on >= 1) G.onready();
          } catch (e) { /* страница открыта как файл: браузер не отдаёт картинку, остаются берега и огни */ if (G.onready) G.onready(); }
        }
        im.decode ? im.decode().then(put, put) : put();
      };
      im.onerror = function () { if (G.onready) G.onready(); };
      im.src = BASE + 'img/map/' + src;
    }
    function build() {
      ['globe', 'line', 'dots'].forEach(make);
      lines('coast', M.coastLine); lines('lakes', M.lakeLine); lines('far', M.farLine); lines('border', M.borderLine);
      vao.dots = gl.createVertexArray(); gl.bindVertexArray(vao.dots); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, M.dots, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.SHORT, false, 8, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 1, gl.SHORT, false, 8, 4); count.dots = M.dots.length / 4;
      vao.none = gl.createVertexArray(); on = 0;
      var small = w.innerWidth < 900 || gl.getParameter(gl.MAX_TEXTURE_SIZE) < 4096;
      image('area', 0, small ? 'relief-s.webp' : 'relief.webp'); image('world', 1, 'world.webp', true);
    }
    var G = {
      fresh: false, onready: null, on: 0,
      get lost() { return dead; },
      draw: function (V, q, dt) {
        if (dead) return;
        G.on = Math.min(on >= 1 ? 1 : 0, G.on + dt * 1.6);
        var W = Math.round(V.W * q), H = Math.round(V.H * q);
        if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
        gl.viewport(0, 0, W, H);
        function use(n) {
          var p = prog[n], u = p.u; gl.useProgram(p.p);
          gl.uniform3fv(u.uE, V.eye); gl.uniform3fv(u.uX, V.x); gl.uniform3fv(u.uY, V.y); gl.uniform3fv(u.uZ, V.z); u.uT && gl.uniform3fv(u.uT, V.t);
          gl.uniform2f(u.uC, V.cx * q, (V.H - V.cy) * q); u.uR && gl.uniform2f(u.uR, W, H); gl.uniform1f(u.uK, V.K * q); return u;
        }
        var u = use('globe'); gl.disable(gl.BLEND); gl.uniform1i(u.uArea, 0); gl.uniform1i(u.uWorld, 1); gl.uniform1f(u.uOn, G.on); gl.uniform1f(u.uF, V.focus);
        gl.bindVertexArray(vao.none); gl.drawArrays(gl.TRIANGLES, 0, 3);
        gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); u = use('line');
        function stroke(n, half, a) { gl.uniform1f(u.uH, half * q); gl.uniform4f(u.uCol, .99, .93, .815, a); gl.bindVertexArray(vao[n]); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, count[n]); }
        var near = seg(V.s, .05, .3);
        stroke('border', .42, lerp(.10, .20, near)); stroke('far', .45, .14); stroke('lakes', .42, .20 * near); stroke('coast', .55, lerp(.26, .42, near));
        u = use('dots'); gl.blendFunc(gl.ONE, gl.ONE); gl.uniform1f(u.uS, V.s); gl.uniform1f(u.uP, q); gl.bindVertexArray(vao.dots); gl.drawArrays(gl.POINTS, 0, count.dots);
        gl.bindVertexArray(null);
      }
    };
    canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); dead = true; });
    canvas.addEventListener('webglcontextrestored', function () { dead = false; try { build(); G.fresh = true; } catch (e) { dead = true; } });
    try { build(); } catch (e) { if (w.console) console.warn('Карта: WebGL недоступен', e.message); return null; }
    return G;
  }

  /* ---------- карта ---------- */
  w.ASRoad = function (o) {
    var ink = o.ink, ctx = ink.getContext('2d'); if (!ctx) return null;
    var S = { from: 'europe', to: 'msk', W: 0, H: 0, x: 0, v: 0, acc: 0, goal: 0, km: 0, calm: !!o.calm, hold: false };
    var globe = null, M = null, plan = null, raf = 0, last = 0, clock = 0, slow = 0, q = 1, key = '', told = '', idle = 0, dirty = true;

    /* предел скорости: одна секунда рассказа за одну секунду времени, назад чуть быстрее */
    var STEP = 1 / 240, FOLLOW = .42, VMAX = 1, VBACK = 1.6, PUSH = 3.2;
    function follow(dt) {
      S.acc += dt; var k = 2 / FOLLOW;
      while (S.acc >= STEP) {
        S.acc -= STEP;
        var a = k * k * (S.goal - S.x) - 2 * k * S.v;
        if (a * S.v >= 0) a = clamp(a, -PUSH, PUSH);           /* разгон мягкий, торможение по пружине */
        S.v = clamp(S.v + a * STEP, -VBACK, VMAX); S.x += S.v * STEP;
      }
      if (Math.abs(S.goal - S.x) < .0005 && Math.abs(S.v) < .002) { S.x = S.goal; S.v = 0; }
    }

    function size() {
      var W = ink.clientWidth, H = Math.min(ink.clientHeight, S.calm ? w.innerHeight : 1e5), r = Math.min(2.5, w.devicePixelRatio || 1), wide = W >= 900 || W > H * 1.25;
      var z = (o.zone && o.zone(wide)) || (wide ? [W * .44, H * .08, W * .97, H * .95] : [0, H * .24, W, H * .64]), id = [W, H, r].concat(z.map(Math.round)).join();
      if (id === S.id) return false;
      S.id = id; S.W = W; S.H = H; S.r = r; S.wide = wide; S.z = { x0: z[0], y0: z[1], x1: z[2], y1: z[3], cx: (z[0] + z[2]) / 2 };
      ink.width = Math.round(W * r); ink.height = Math.round(ink.clientHeight * r);
      q = Math.min(2, w.devicePixelRatio || 1, Math.sqrt(4.4e6 / (W * H))); key = ''; return true;
    }

    /* --- камера. Она стоит в плоскости маршрута, поэтому прямая между городами остаётся прямой и на экране --- */
    function course(t) { var f = frame(t), v = cross(plan.axis, t); return Math.atan2(dot(v, f.e), dot(v, f.n)) / RAD; }      /* азимут маршрута в точке */
    function wrap(a, b) { return b + ((a - b) % 360 + 540) % 360 - 180; }                                                      /* тот же угол, но ближайший к b */
    function lean(c) { return c.lean !== undefined ? c.lean : lerp(wrap(course(c.t), c.turn), c.turn, c.free); }
    /* t — точка под прицелом, s — пикселей в километре, tilt — наклон, turn — какой азимут смотрит вверх экрана, dy — высота прицела в свободной зоне */
    function view(c) {
      var V = { W: S.W, H: S.H, s: c.s, t: c.t, K: S.H * 1.5, cx: S.z.cx, cy: lerp(S.z.y0, S.z.y1, c.dy) }, f = frame(c.t), ln = lean(c);
      var l = ln * RAD, t = c.tilt * RAD, r = (ln - c.turn) * RAD, dist = V.K / (c.s * EARTH), fw = sum(f.n, Math.cos(l), f.e, Math.sin(l));
      var x = sum(f.e, Math.cos(l), f.n, -Math.sin(l)), y = sum(c.t, Math.sin(t), fw, Math.cos(t));
      V.eye = sum(c.t, 1 + dist * Math.cos(t), fw, -dist * Math.sin(t)); V.z = sum(c.t, -Math.cos(t), fw, Math.sin(t));
      V.x = sum(x, Math.cos(r), y, Math.sin(r)); V.y = sum(y, Math.cos(r), x, -Math.sin(r));
      V.focus = clamp((S.z.x1 - S.z.x0) * 1.25 / (c.s * EARTH), .18, 1.5); V.far = Math.sqrt(dot(V.eye, V.eye)) - 1;
      return V;
    }
    function put(V, p) { var e = V.eye, v = [p[0] - e[0], p[1] - e[1], p[2] - e[2]], z = dot(v, V.z); return { x: V.cx + V.K * dot(v, V.x) / z, y: V.cy - V.K * dot(v, V.y) / z, on: z > .01 ? clamp((dot(p, e) - 1) / V.far / .07, 0, 1) : 0 }; }
    function mix(a, b, k) {
      var c = { t: slerp(a.t, b.t, k), s: Math.exp(lerp(Math.log(a.s), Math.log(b.s), k)), tilt: lerp(a.tilt, b.tilt, k), turn: lerp(a.turn, wrap(b.turn, a.turn), k), dy: lerp(a.dy, b.dy, k), free: lerp(a.free, b.free, k) };
      if (a.lean !== undefined) c.lean = lerp(a.lean, wrap(lean(b), a.lean), k);
      return c;
    }
    /* перелёт: подъём, перенос и снижение с ровной видимой скоростью (метод ван Вейка и Нёя) */
    function fly(a, b, k) {
      var e = .5 - .5 * Math.cos(Math.PI * k), m = S.near * 860, w0 = m / a.s, w1 = m / b.s, D = Math.max(1, angle(a.t, b.t) * EARTH), p = 1.35, g = Math.sin(Math.PI * k), c, u, wd;
      if (D < 40) { u = e; wd = w0 * Math.pow(w1 / w0, e); }
      else {
        var p2 = p * p, b0 = (w1 * w1 - w0 * w0 + p2 * p2 * D * D) / (2 * w0 * p2 * D), b1 = (w1 * w1 - w0 * w0 - p2 * p2 * D * D) / (2 * w1 * p2 * D), r0 = Math.log(Math.sqrt(b0 * b0 + 1) - b0), r1 = Math.log(Math.sqrt(b1 * b1 + 1) - b1), r = r0 + (r1 - r0) * e;
        u = clamp(w0 / (p2 * D) * (Math.cosh(r0) * Math.tanh(r) - Math.sinh(r0)), 0, 1); wd = w0 * Math.cosh(r0) / Math.cosh(r);
      }
      c = mix(a, b, e); c.t = slerp(a.t, b.t, u); c.s = m / wd;
      /* высоко над картой камера смотрит отвесно */
      c.tilt *= 1 - (a.free !== b.free || a.lean !== undefined ? .94 : .35 * seg(D, 800, 4000)) * g * g;
      return c;
    }

    /* --- рассказ: секунды при предельной скорости --- */
    function build() {
      var A = CITY[FROM[S.from]], B = CITY[S.to], a = sph(A[0], A[1]), b = sph(B[0], B[1]), g = angle(a, b), P = plan = { a: a, b: b, A: A[2], B: B[2], g: g, axis: unit(cross(a, b)) };
      S.km = Math.round(g * EARTH / 10) * 10;
      var T = P.T = { up: 2.3 };                                /* город получения: играет само, как только раздел показался */
      T.src = T.up + clamp(1.9 + S.km / 5500, 2.2, 3.2);        /* запрос летит в страну покупки */
      T.lift = T.src + 4;                                       /* поиск */
      T.all = T.lift + clamp(1.6 + S.km / 9000, 1.8, 2.4);      /* общий план */
      T.dive = T.all + 3; T.go = T.dive + 1.7;                  /* расчёт, затем снижение к машине */
      T.end = T.go + clamp(S.km / 1050, 3.8, 6.6); T.fin = T.end + 1.2;
      /* каждая подпись держится не меньше четырёх секунд, даже если пролистнуть раздел одним рывком */
      T.says = [0, T.src - .35, T.lift + .5, T.dive + .5, T.fin];
      T.stops = [T.up, T.lift - .3, T.dive - .3, T.fin]; S.T = T;
      P.n = Math.max(32, Math.ceil(S.km / 45)); P.line = []; for (var i = 0; i <= P.n; i++) P.line.push(slerp(a, b, i / P.n));
      var z = S.z, m = Math.min(z.x1 - z.x0, Math.max((z.y1 - z.y0) * 1.13, (z.x1 - z.x0) * .66)), near = S.near = m / 860;
      P.home = { t: b, s: near, tilt: 42, turn: 9, free: 1, dy: .54 };
      P.src = { t: a, s: near * .92, tilt: 30, turn: clamp(course(a) * .25, -14, 14), free: 0, dy: .54 };
      P.last = { t: b, s: near * 1.1, tilt: 46, turn: course(b), free: 0, dy: .54 };
      P.all = fit(m / 1500); P.rs = m / clamp(S.km * .4, 1050, 2300);
      /* города рынка, которые загораются при поиске: ближние первыми */
      var box = MARKET[S.from]; P.find = [];
      if (M) M.big.forEach(function (c) { if (c[0] < box[0] || c[0] > box[1] || c[1] < box[2] || c[1] > box[3]) return; var v = sph(c[0], c[1]), r = angle(v, a) * EARTH; if (r > 25 && r < 430) P.find.push({ v: v, r: r }); });
      P.find.sort(function (x, y) { return x.r - y.r; }); if (P.find.length > 14) { var st = P.find.length / 14; P.find = P.find.filter(function (_, j) { return Math.floor(j / st) !== Math.floor((j - 1) / st); }); }
    }
    /* общий план: камера отвесно над серединой прямой, оба города в свободной зоне, север сверху */
    function fit(max) {
      var z = S.z, h = plan.g / 2, mid = slerp(plan.a, plan.b, .5), az = course(mid) * RAD, K = S.H * 1.5, side = S.wide ? 74 : 42, top = S.wide ? 80 : 44;
      var L = Math.min(((z.x1 - z.x0) / 2 - side) / Math.abs(Math.sin(az)), ((z.y1 - z.y0) / 2 - top) / Math.abs(Math.cos(az))), dist = K * Math.sin(h) / L - 1 + Math.cos(h);
      return { t: mid, s: Math.min(K / dist / EARTH, max), tilt: 0, turn: 0, free: 0, dy: .54 };
    }
    /* поездка: камера позади машины, курс всегда вверх экрана, как в навигаторе */
    function ride(e) {
      var ahead = .2 * (S.z.y1 - S.z.y0) / plan.rs / S.km * (1 - e), t = slerp(plan.a, plan.b, Math.min(1, e + ahead));
      return { t: t, s: plan.rs, tilt: 50, turn: course(t), free: 0, dy: .6 };
    }
    function camera(u) {
      var P = plan, T = P.T, c;
      if (u < T.up) { c = mix(P.home, P.home, 0); c.s *= lerp(.94, 1, soft(u / T.up)); return c; }
      if (u < T.src) return fly(P.home, P.src, seg(u, T.up, T.src));
      if (u < T.all) { c = mix(P.src, P.src, 0); c.s *= 1 - .06 * soft(seg(u, T.src, T.lift)); return u < T.lift ? c : fly(c, P.all, seg(u, T.lift, T.all)); }
      if (u < T.dive) return P.all;
      if (u < T.go) return fly(P.all, ride(0), seg(u, T.dive, T.go));
      return mix(ride(cruise(seg(u, T.go, T.end))), P.last, soft(seg(u, T.go + (T.end - T.go) * .62, T.fin)));
    }

    /* --- рисунок поверх карты --- */
    function halo(x, y, r, col, a) {
      if (a <= .004) return; var g = ctx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, 'rgba(' + col + ',' + a + ')'); g.addColorStop(.12, 'rgba(' + col + ',' + a * .46 + ')'); g.addColorStop(.32, 'rgba(' + col + ',' + a * .15 + ')'); g.addColorStop(.65, 'rgba(' + col + ',' + a * .035 + ')'); g.addColorStop(1, 'rgba(' + col + ',0)');
      ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
    }
    function path(V, t0, t1) {
      var P = plan, i = Math.ceil(t0 * P.n), j = Math.floor(t1 * P.n), pen = false; ctx.beginPath();
      function go(v) { var p = put(V, v); if (p.on <= 0) { pen = false; return; } pen ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y); pen = true; }
      go(slerp(P.a, P.b, t0)); for (; i <= j; i++) go(P.line[i]); go(slerp(P.a, P.b, t1));
    }
    function stroke(col, a, wd, dash) { if (a <= 0) return; ctx.strokeStyle = 'rgba(' + col + ',' + a + ')'; ctx.lineWidth = wd; ctx.setLineDash(dash || []); ctx.stroke(); }
    function ring(V, c, km, a) {      /* окружность на поверхности Земли */
      if (a <= 0 || km < 1) return; var f = frame(c), r = km / EARTH, pen = false; ctx.beginPath();
      for (var i = 0; i <= 64; i++) { var t = i / 64 * 6.28319, p = put(V, sum(sum(c, Math.cos(r), f.e, Math.sin(r) * Math.cos(t)), 1, f.n, Math.sin(r) * Math.sin(t))); if (p.on <= 0) { pen = false; continue; } pen ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y); pen = true; }
      stroke(CREAM, a, 1.2);
    }
    function clear(y) { return S.wide ? 1 : seg(y, S.z.y0 - 4, S.z.y0 + 14) * (1 - seg(y, S.z.y1, S.z.y1 + 22)); }      /* под текстом на телефоне карта молчит */
    function mark(p, a, big) {
      a *= p.on * clear(p.y - 8); if (a <= 0) return; ctx.globalAlpha = a; ctx.fillStyle = 'rgb(' + CREAM + ')'; ctx.beginPath(); ctx.arc(p.x, p.y, big ? 4.6 : 2.6, 0, 6.3); ctx.fill();
      ctx.strokeStyle = 'rgba(' + CREAM + ',.65)'; ctx.setLineDash([]); ctx.lineWidth = 1.1; ctx.beginPath(); ctx.arc(p.x, p.y, big ? 10.5 : 6, 0, 6.3); ctx.stroke(); ctx.globalAlpha = 1;
    }
    /* машина сверху: фары вперёд, стоп-сигналы назад */
    function car(x, y, an, a) {
      if (a <= 0) return; var k = S.wide ? 1.2 : 1, L = 31 * k, B = 14 * k, far = S.wide ? 210 : 150, i, g;
      ctx.save(); ctx.translate(x, y); ctx.rotate(an); ctx.globalAlpha = a; halo(0, 0, L * .95, '0,14,11', .95); ctx.globalCompositeOperation = 'lighter';
      for (i = -1; i <= 1; i += 2) {
        g = ctx.createRadialGradient(L / 2, i * B * .33, 0, L / 2, i * B * .33, far); g.addColorStop(0, 'rgba(255,246,226,.2)'); g.addColorStop(.2, 'rgba(255,242,216,.1)'); g.addColorStop(.55, 'rgba(252,237,208,.028)'); g.addColorStop(1, 'rgba(252,237,208,0)');
        ctx.fillStyle = g; for (var w_ = .05; w_ < .24; w_ += .036) { ctx.beginPath(); ctx.moveTo(L / 2 - 1, i * B * .33); ctx.arc(L / 2 - 1, i * B * .33, far, i * .05 - w_, i * .05 + w_); ctx.closePath(); ctx.fill(); }
        halo(L / 2, i * B * .34, 13 * k, '255,248,234', .9); halo(-L / 2, i * B * .33, 17 * k, RED, 1);
      }
      ctx.globalCompositeOperation = 'source-over'; ctx.setLineDash([]);
      g = ctx.createLinearGradient(0, -B / 2, 0, B / 2); g.addColorStop(0, '#b9ad95'); g.addColorStop(.22, '#fff6e3'); g.addColorStop(.78, '#f3e6ca'); g.addColorStop(1, '#a99d86');
      ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-L * .5, -B * .34); ctx.quadraticCurveTo(-L * .5, -B * .5, -L * .4, -B * .5); ctx.lineTo(L * .3, -B * .5); ctx.quadraticCurveTo(L * .47, -B * .48, L * .5, -B * .2);
      ctx.lineTo(L * .5, B * .2); ctx.quadraticCurveTo(L * .47, B * .48, L * .3, B * .5); ctx.lineTo(-L * .4, B * .5); ctx.quadraticCurveTo(-L * .5, B * .5, -L * .5, B * .34); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#04221d';
      [[[.21, -.36], [.21, .36], [.08, .29], [.08, -.29]], [[-.41, -.31], [-.41, .31], [-.33, .27], [-.33, -.27]], [[.13, -.44], [.02, -.37], [-.3, -.36], [-.37, -.43]], [[.13, .44], [.02, .37], [-.3, .36], [-.37, .43]]].forEach(function (q) { ctx.beginPath(); q.forEach(function (c, j) { ctx[j ? 'lineTo' : 'moveTo'](c[0] * L, c[1] * B); }); ctx.closePath(); ctx.fill(); });
      ctx.lineWidth = 1.5 * k; ctx.lineCap = 'round';
      for (i = -1; i <= 1; i += 2) { ctx.strokeStyle = '#fff'; ctx.beginPath(); ctx.moveTo(L * .475, i * B * .22); ctx.lineTo(L * .42, i * B * .4); ctx.stroke(); ctx.strokeStyle = 'rgb(' + RED + ')'; ctx.beginPath(); ctx.moveTo(-L * .485, i * B * .16); ctx.lineTo(-L * .47, i * B * .4); ctx.stroke(); }
      ctx.restore();
    }
    var boxes = [];
    function free(b) { for (var i = 0; i < boxes.length; i++) { var c = boxes[i]; if (b[0] < c[2] && b[2] > c[0] && b[1] < c[3] && b[3] > c[1]) return false; } return true; }
    /* side: 0 — название над точкой, 1 — справа от неё, если вверх уходит прямая */
    function name(p, text, a, side) {
      var fs = S.wide ? 27 : 21; a *= p.on * clear(p.y - 21 - fs * .8); if (a <= 0) return;
      ctx.font = '500 ' + fs + 'px "Noto Serif Display", Georgia, serif'; ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
      var tw = ctx.measureText(text).width, x = clamp(lerp(p.x - tw / 2, p.x + 22, side), S.z.x0 + 14, S.W - 14 - tw), y = lerp(p.y - 21, p.y + fs * .32, side);
      ctx.globalAlpha = a; ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(1,27,23,.72)'; ctx.lineWidth = 5; ctx.setLineDash([]); ctx.strokeText(text, x, y); ctx.fillStyle = 'rgb(' + CREAM + ')'; ctx.fillText(text, x, y); ctx.globalAlpha = 1;
      if (a > .4) { boxes.push([x - 8, y - fs, x + tw + 8, y + 9]); boxes.push([p.x - 14, p.y - 14, p.x + 14, p.y + 14]); }
    }
    /* города, страны и моря: появляются и гаснут плавно, друг на друга не наезжают */
    function atlas(V, dt) {
      var z = S.z, x0 = z.x0 + 10, x1 = S.W - 10, y0 = z.y0 + 6, y1 = z.y1 - 4, k = S.calm ? 1 : 1 - Math.exp(-dt * 5.5), s = V.s * (S.wide ? .72 : 1);
      for (var i = 0; i < PLACES.length; i++) {
        var L = PLACES[i], goal = 0, p = put(V, L.v), fs = (L.k === 2 ? 13 : L.k === 1 ? 11 : 12) + (S.wide ? 1 : 0);
        if (p.on > .5 && s > L.min && L.name !== plan.A && L.name !== plan.B && (L.k !== 1 || s < .5)) {
          ctx.font = L.font = L.k === 2 ? 'italic 400 ' + fs + 'px "Noto Serif Display", Georgia, serif' : (L.k === 1 ? '600 ' : '500 ') + fs + 'px "Manrope", system-ui, sans-serif';
          if (!L.w || L.f !== S.fonts) { L.text = L.k === 1 ? L.name.toUpperCase().split('').join('\u200a\u200a') : L.name; L.w = ctx.measureText(L.text).width; L.f = S.fonts; }
          /* море подписано, только если подпись в нём помещается */
          if (L.rx) { var e = put(V, sph(L.lon + L.rx, L.lat)), n = put(V, sph(L.lon, L.lat + L.ry)); if (2 * Math.hypot(e.x - p.x, n.x - p.x) < L.w * (L.a > .5 ? .8 : .95)) goal = -1; }
          var bx = L.k ? p.x - L.w / 2 : p.x + 10, m = L.a > .5 ? 2 : 9, b = [bx - (L.k ? m : 2), p.y - fs * .6 - m * .6, bx + L.w + m, p.y + fs * .6 + m * .6];
          if (!goal && b[0] > x0 && b[2] < x1 && b[1] > y0 && b[3] < y1 && free(b)) { goal = 1; boxes.push(b); }
        }
        L.a += (Math.max(0, goal) - L.a) * k; if (L.a < .02 || !L.font) continue;
        ctx.font = L.font; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.globalAlpha = L.a * p.on * (L.k === 0 ? .72 : L.k === 1 ? .46 : .5);
        var X = L.k ? p.x - L.w / 2 : p.x + 10; ctx.lineJoin = 'round'; ctx.setLineDash([]); ctx.strokeStyle = 'rgba(1,27,23,.55)'; ctx.lineWidth = 3; ctx.strokeText(L.text, X, p.y); ctx.fillStyle = 'rgb(' + CREAM + ')'; ctx.fillText(L.text, X, p.y);
      }
      ctx.globalAlpha = 1;
    }
    function flat(V) {      /* запасной вид без WebGL: шар, берега и границы линиями */
      var c = put(V, V.t), r = V.K / (V.far + 1) * 1.02; halo(V.cx, V.cy, Math.max(S.W, S.H) * .7, '20,92,78', .5); ctx.lineJoin = 'round';
      [[M.coast, .4, 1.1], [M.lakes, .2, .9], [M.border, .14, .8]].forEach(function (g) {
        ctx.beginPath(); g[0].forEach(function (l) { var pen = false, st = V.s < .1 ? 4 : 2; for (var i = 0; i < l.length; i += st) { var p = put(V, sph(l[i] / 100, l[i + 1] / 100)); if (p.on <= 0 || p.x < -200 || p.x > S.W + 200 || p.y < -200 || p.y > S.H + 200) { pen = false; continue; } pen ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y); pen = true; } }); stroke(CREAM, g[1], g[2]);
      });
      M.big.forEach(function (b) { var p = put(V, sph(b[0], b[1])); if (p.on > 0) { ctx.fillStyle = 'rgba(' + CREAM + ',.6)'; ctx.fillRect(p.x - 1, p.y - 1, 2, 2); } });
    }
    function paint(V, u, dt) {
      var P = plan, T = P.T, A = put(V, P.a), B = put(V, P.b), calm = S.calm, k, i;
      ctx.setTransform(S.r, 0, 0, S.r, 0, 0); ctx.clearRect(0, 0, S.W, ink.clientHeight); ctx.lineCap = 'round'; boxes = [];
      if (!globe || globe.lost) { ctx.fillStyle = '#011b17'; ctx.fillRect(0, 0, S.W, S.H); if (M) flat(V); }
      var beat = calm ? 0 : clock, seenA = calm ? 1 : seg(u, T.src - .7, T.src - .1), seenB = 1;
      /* 1. запрос уходит из вашего города в страну покупки */
      if (!calm && u < T.src + .5) {
        k = (beat % 2.4) / 2.4; ring(V, P.b, 14 + 120 * k, .55 * (1 - k) * (1 - seg(u, T.up, T.up + .8)));
        var f = seg(u, T.up, T.src); if (f > 0) { var e = 1 - soft(f), g = 1 - seg(u, T.src, T.src + .5); path(V, e, Math.min(1, e + .3)); stroke(CREAM, .6 * g, 1.6, [1.5, 6]); var h0 = put(V, slerp(P.a, P.b, e)); ctx.globalCompositeOperation = 'lighter'; halo(h0.x, h0.y, 46, CREAM, .85 * g * h0.on); ctx.globalCompositeOperation = 'source-over'; }
      }
      /* 2. поиск: волна расходится от города покупки, города рынка загораются по очереди */
      k = seg(u, T.src, T.src + 2.3); var gone = 1 - seg(u, T.lift, T.lift + .9);
      if (!calm && k > 0 && gone > 0) {
        var r = 430 * (1 - Math.pow(1 - k, 2)); ring(V, P.a, r, .75 * (1 - k * .8) * gone); ctx.globalCompositeOperation = 'lighter';
        P.find.forEach(function (c) { var a = seg(r, c.r, c.r + 40) * gone; if (a <= 0) return; var p = put(V, c.v); halo(p.x, p.y, 17 + 13 * (1 - seg(r, c.r, c.r + 150)), CREAM, .75 * a * p.on); }); ctx.globalCompositeOperation = 'source-over';
        P.find.forEach(function (c) { var a = seg(r, c.r, c.r + 40) * gone, p = put(V, c.v); mark(p, a * .9); if (a > 0) boxes.push([p.x - 6, p.y - 6, p.x + 6, p.y + 6]); });
      }
      /* 3. расчёт: прямая между городами */
      k = calm ? 1 : cruise(seg(u, T.lift + .7, T.all + .9));
      if (k > 0) { path(V, 0, k); stroke(CREAM, .10, 9); path(V, 0, k); stroke(CREAM, .85, 1.8, [7, 7]); }
      /* 4. доставка: свет фар впереди, след стоп-сигналов позади */
      var e2 = calm ? 0 : cruise(seg(u, T.go, T.end)), arr = seg(u, T.end - .1, T.fin);
      if (u > T.go - .35 && !calm) {
        var on = seg(u, T.go - .5, T.go), h = put(V, slerp(P.a, P.b, e2)), nx = put(V, slerp(P.a, P.b, Math.min(1, e2 + .004))), pv = put(V, slerp(P.a, P.b, Math.max(0, e2 - .004))), an = Math.atan2(nx.y - pv.y, nx.x - pv.x);
        if (e2 > 0) { path(V, 0, e2); stroke(RED, .20, 12); path(V, 0, e2); stroke(RED, .95, 2.8); }
        car(h.x, h.y, an, on * (1 - seg(u, T.end + .1, T.fin - .3)) * clear(h.y)); boxes.push([h.x - 22, h.y - 40, h.x + 22, h.y + 26]);
        if (arr > 0) { halo(B.x, B.y, 60 + 150 * soft(arr), CREAM, .5 * arr); for (var j = 0; j < 2; j++) { var rr = ((beat + j * 1.3) % 2.6) / 2.6; ring(V, P.b, 10 + 150 * rr, .6 * (1 - rr) * arr); } }
      }
      if (!S.wide && !calm && globe && !globe.lost) { hide(S.z.y0 - 8, S.z.y0 + 34); hide(S.z.y1 + 44, S.z.y1 - 30); }
      /* прямая не проходит сквозь подписи */
      if (k > 0) for (i = 0; i <= 30; i++) { var o_ = put(V, slerp(P.a, P.b, i / 30 * k)); if (o_.on > 0) boxes.push([o_.x - 6, o_.y - 6, o_.x + 6, o_.y + 6]); }
      var up = calm ? 1 : seg(u, T.lift, T.all), wa = put(V, slerp(P.a, P.b, .04)), wb = put(V, slerp(P.a, P.b, .96));
      function beside(c, n) { var l = Math.sqrt((n.x - c.x) * (n.x - c.x) + (n.y - c.y) * (n.y - c.y)) || 1; return soft(seg((c.y - n.y) / l, .4, .85)) * up; }
      mark(A, seenA, true); mark(B, seenB, true); name(B, P.B, seenB, beside(B, wb)); name(A, P.A, seenA, beside(A, wa));
      /* расстояние у середины прямой на общем плане */
      k = calm ? 1 : seg(u, T.all + .5, T.all + 1) * (1 - seg(u, T.dive, T.dive + .5));
      if (k > 0) {
        var c = put(V, slerp(P.a, P.b, .5)), t = fmt(S.km) + ' км'; ctx.font = '650 13px "Manrope", system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; var tw = ctx.measureText(t).width / 2 + 12; ctx.globalAlpha = k;
        ctx.fillStyle = 'rgba(1,27,23,.9)'; ctx.strokeStyle = 'rgba(' + CREAM + ',.4)'; ctx.lineWidth = 1; ctx.setLineDash([]); ctx.beginPath(); ctx.rect(c.x - tw, c.y - 14, tw * 2, 28); ctx.fill(); ctx.stroke(); ctx.fillStyle = 'rgb(' + CREAM + ')'; ctx.fillText(t, c.x, c.y + .5); ctx.globalAlpha = 1; boxes.push([c.x - tw - 6, c.y - 20, c.x + tw + 6, c.y + 20]);
      }
      atlas(V, dt);
    }
    /* под заголовком и под подписью рисунок растворяется: full — где уже ничего нет, edge — где ещё всё видно */
    function hide(full, edge) {
      var g = ctx.createLinearGradient(0, full, 0, edge); g.addColorStop(0, '#000'); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.globalCompositeOperation = 'destination-out'; ctx.fillStyle = g; full < edge ? ctx.fillRect(0, 0, S.W, edge) : ctx.fillRect(0, edge, S.W, S.H - edge); ctx.globalCompositeOperation = 'source-over';
    }
    function fmt(n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0'); }

    function tell(u) {
      var T = plan.T, b = T.says, st = { stage: u < b[1] ? 0 : u < b[2] ? 1 : u < b[3] ? 2 : 3, km: S.km, gone: S.calm ? 1 : cruise(seg(u, T.go, T.end)), odo: S.calm || u > b[3], parts: [] };
      for (var i = 0; i < 4; i++) st.parts.push(S.calm ? 1 : i ? seg(u, b[i], b[i + 1]) : .15 * seg(u, 0, T.up) + .85 * seg(u, T.up, b[1]));
      var k = st.stage + '|' + st.km + '|' + Math.round(st.gone * st.km / 10) + '|' + st.odo + '|' + st.parts.map(function (v) { return Math.round(v * 200); }).join();
      if (k !== told) { told = k; o.onstate && o.onstate(st); }
    }
    function now() { return S.calm ? plan.T.dive - .01 : clamp(S.x + S.v * S.acc, 0, plan.T.fin); }
    function render(dt) {
      if (dirty) { dirty = false; if (size()) { build(); if (S.p !== undefined) api.want(S.p); } } if (!S.W || !plan) return;
      var u = now(), c = camera(u);
      if (S.swing) { S.swing.k += dt / 1.8; if (S.swing.k >= 1) S.swing = null; else c = fly(S.swing.c, c, S.swing.k); }
      var V = view(c), k = [V.eye[0].toFixed(5), V.eye[1].toFixed(5), V.eye[2].toFixed(5), V.z[2].toFixed(5), V.x[2].toFixed(5), S.W, S.H].join();
      if (globe && !globe.lost && (k !== key || globe.fresh || globe.on < 1)) { globe.fresh = false; globe.draw(V, q, S.calm ? 9 : dt); key = k; }
      paint(V, u, dt); tell(u);
    }
    function tick(ms) {
      raf = requestAnimationFrame(tick); var dt = Math.min(.1, Math.max(0, (ms - last) / 1000)); last = ms;
      if (!S.hold) follow(dt); clock += dt;
      /* стоит на месте: достаточно 30 кадров для пульса отметок */
      if (S.v === 0 && !S.swing && (idle = !idle) && !(globe && globe.on < 1)) return;
      render(dt);
      /* слабое устройство: снижаем чёткость рельефа, а не частоту кадров */
      if (S.v !== 0 && globe) { slow = dt > .03 ? slow + 1 : Math.max(0, slow - .5); if (slow > 24 && q > 1) { q = Math.max(1, q * .8); slow = 0; key = ''; } }
    }

    function load(cb) {
      function ready() {
        var D = w.AS_MAP; if (!D) return cb && cb();
        var ct = decode(D.cities), n = 0, k = 0; M = { coast: decode(D.coast), lakes: decode(D.lakes), border: decode(D.border), big: [] }; ct.forEach(function (l) { n += l.length / 2; }); M.dots = new Int16Array(n * 4);
        ct.forEach(function (l, g) { for (var i = 0; i < l.length; i += 2) { M.dots[k++] = l[i]; M.dots[k++] = l[i + 1]; M.dots[k++] = g; k++; if (g > 1) M.big.push([l[i] / 100, l[i + 1] / 100, g]); } });
        M.coastLine = chain(M.coast); M.lakeLine = chain(M.lakes); M.borderLine = chain(M.border); M.farLine = chain(decode(D.far));
        globe = o.map ? Globe(o.map, M) : null; if (globe) globe.onready = function () { key = ''; if (!raf) render(1); };
        if (S.W) build(); render(0); cb && cb();
      }
      if (w.AS_MAP) return ready();
      var s = d.createElement('script'); s.src = BASE + 'js/map-data.js'; s.onload = ready; s.onerror = function () { cb && cb(); }; d.head.appendChild(s);
    }

    PLACES.forEach(function (L) { L.v = sph(L.lon, L.lat); });
    var api = {
      state: S, load: load, render: function (dt) { render(dt || 0); },
      set: function (c) {
        var old = null, T0 = plan && plan.T; if (plan && raf) { old = { c: camera(now()), k: 0 }; old.c.lean = lean(old.c); }
        if (c.from) S.from = c.from; if (c.to) S.to = c.to; size(); build(); S.swing = old;
        if (T0) for (var i = 0; i < 4; i++) if (S.x <= T0.says[i + 1] || i === 3) { S.x = lerp(plan.T.says[i], plan.T.says[i + 1], seg(S.x, T0.says[i], T0.says[i + 1])); break; }
        api.want(S.p || 0); told = ''; if (!raf) render(0);
      },
      /* p — доля прокрутки раздела; остановки прокрутки совпадают с готовыми сценами */
      want: function (p) {
        S.p = p; if (!plan) return; var s = api.stops, t = plan.T.stops, i = 0; while (i < s.length - 2 && p > s[i + 1]) i++;
        S.goal = lerp(t[i], t[i + 1], seg(p, s[i], s[i + 1])); if (!raf) { S.x = S.goal; S.v = 0; }
      },
      stops: [0, .25, .5, .92],
      /* сколько секунд рассказа ещё не показано */
      lag: function () { return S.goal - S.x; },
      hold: function (v) { S.hold = v; },
      start: function () { if (raf || S.calm) return; S.x = S.p > .02 ? S.goal : 0; S.v = 0; last = performance.now(); raf = requestAnimationFrame(tick); },
      stop: function () { cancelAnimationFrame(raf); raf = 0; },
      fonts: function () { S.fonts = (S.fonts || 0) + 1; if (!raf) render(0); }
    };
    size(); build();
    if (w.ResizeObserver) new ResizeObserver(function () { dirty = true; if (!raf) render(0); }).observe(ink); else w.addEventListener('resize', function () { dirty = true; if (!raf) render(0); });
    return api;
  };
})();
