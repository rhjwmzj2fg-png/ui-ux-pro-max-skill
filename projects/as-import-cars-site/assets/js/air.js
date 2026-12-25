/* «Воздух» шоурума: три атмосферы на одном холсте (WebGL).
   Европа — светлая фотостудия, Корея — ночной неон, Китай — графит и электрический свет.
   Без WebGL остаётся статичный градиент из CSS. */
(function () {
  'use strict';

  var VERT = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
  var FRAG = [
    'precision highp float;',
    'uniform vec2 R;uniform float T,H,X;uniform vec3 W;',
    'float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}',
    'float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}',

    /* Европа — фотостудия без горизонта: стена плавно переходит в пол, свет стоит за машиной */
    'vec3 studio(vec2 p){float a=R.x/R.y;float w=max(.30,a*.40);float x=(p.x-X*.05*a)/w;',
    '  float g=exp(-x*x*.85);vec3 wall=mix(vec3(.50,.59,.555),vec3(.030,.062,.056),smoothstep(-.04,.50,p.y));',
    '  vec3 fl=mix(vec3(.43,.51,.48),vec3(.018,.036,.032),smoothstep(0.,-.46,p.y));',
    '  vec3 c=mix(fl,wall,smoothstep(-.10,.10,p.y))*(.16+.84*g);c*=1.-.13*exp(-pow((p.y+.015)/.05,2.));',
    '  float s=sin(T*.13);c+=vec3(.12,.14,.13)*exp(-pow((x-s*1.5)/.42,2.))*smoothstep(.46,.02,p.y)*smoothstep(-.30,-.02,p.y)*.55;',
    '  c+=vec3(.05,.055,.05)*exp(-pow((p.y+.17)/.05,2.))*g*.6;return c*.70;}',

    'vec3 hue(float r){return r<.34?vec3(1.,.13,.42):r<.60?vec3(.06,.72,.92):r<.82?vec3(1.,.55,.16):vec3(.95,.90,.80);}',
    'vec3 neon(vec2 p){',
    '  vec3 c=mix(vec3(.13,.045,.13),vec3(.012,.016,.045),smoothstep(0.,.55,p.y));',
    '  c+=vec3(.55,.06,.28)*exp(-length((p-vec2(-.55,.12))*vec2(1.,1.6))*4.)*.55+vec3(.03,.36,.50)*exp(-length((p-vec2(.62,.18))*vec2(1.,1.4))*4.)*.6;',
    /* силуэты домов с окнами */
    '  for(int i=0;i<2;i++){float k=float(i);float g=.13-.03*k;float x=p.x+k*.31+X*(.03+.03*k);float id=floor(x/g);float hh=(.42-.14*k)*(.35+.65*h1(vec2(id,k+3.)));',
    '    if(p.y<hh){vec3 b=mix(vec3(.045,.03,.07),vec3(.02,.018,.04),k);vec2 q=vec2(fract(x/g)*9.,p.y*70.);float on=step(.80,h1(floor(q)+id*3.7+k*11.));vec2 w=abs(fract(q)-.5);float in_=smoothstep(.46,.18,w.x)*smoothstep(.46,.14,w.y);',
    '      b+=mix(vec3(.75,.55,.30),hue(h1(vec2(id,9.))),.45)*on*in_*(.26-.08*k);',
    '      float e=fract(x/g);float sg=step(.80,h1(vec2(id,k+21.)));b+=hue(h1(vec2(id,k+5.)))*sg*smoothstep(.09,.0,abs(e-.5))*step(hh*.35,p.y)*step(p.y,hh*.86)*1.1;c=b;}}',
    /* боке */
    '  for(int i=0;i<3;i++){float k=float(i);float g=.30-.07*k;vec2 q=vec2(p.x+k*.37+X*(.08+.05*k)+T*.004*(k+1.),p.y+k*.11);vec2 id=floor(q/g);vec2 f=fract(q/g)-.5;vec2 o=(vec2(h1(id+k),h1(id+k+7.7))-.5)*.5;',
    '    float r=.10+.17*h1(id+3.3+k);float d=length(f-o);float a=smoothstep(r,r*.86,d)*(.55+.45*smoothstep(r*.55,r,d));float tw=.65+.35*sin(T*.7+h1(id)*30.);',
    '    c+=hue(h1(id+k*5.+1.))*a*tw*step(.44,h1(id+9.1+k))*smoothstep(.62,.10,p.y)*.46;}',
    '  return c;}',

    'float box(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}',
    'vec3 elec(vec2 p){',
    '  vec3 c=mix(vec3(.055,.068,.072),vec3(.016,.022,.024),smoothstep(0.,.7,p.y));',
    '  float fr=fract(T*.10);vec2 v=vec2(p.x-X*.04,p.y-.10);',
    '  for(int i=0;i<8;i++){float z=float(i)+1.-fr;float s=1.45/z;float d=box(vec2(v.x,v.y),vec2(.98,.62)*s,.10*s);',
    '    float w=.0021*s+.0006;float g=w/(abs(d)+w);float far=smoothstep(8.2,3.,z)*smoothstep(0.,.9,z);',
    '    vec3 col=mix(vec3(.62,.92,1.),vec3(.72,1.,.42),step(.5,fract((float(i)+floor(T*.10))*.5)));',
    '    c+=col*(pow(g,1.35)*1.25+smoothstep(.16*s,0.,abs(d))*.05)*far;}',
    '  c+=vec3(.30,.52,.55)*exp(-length(v*vec2(1.,1.5))*7.)*.5;',
    '  return c;}',

    'vec3 env(vec2 p){vec3 c=vec3(0.);if(W.y>.004)c+=W.y*neon(p);if(W.z>.004)c+=W.z*elec(p);return c;}',

    'void main(){',
    '  vec2 u=gl_FragCoord.xy/R;float a=R.x/R.y;vec2 p=vec2((u.x-.5)*a,u.y-H);vec3 c;',
    '  if(p.y>=0.){c=env(p);}',
    '  else{float d=-p.y/H;float wv=(n2(vec2(p.x*9./(d+.25),d*46.))-.5);float x=p.x/(1.+d*.25)+wv*.022*(.3+d);',
    '    float y=-p.y*.95;c=(env(vec2(x,y+.004+wv*.012))+env(vec2(x+.006,y*1.25+.02))+env(vec2(x-.006,y*.78+.01)))/3.;',
    '    vec3 base=W.y*vec3(.014,.012,.024)+W.z*vec3(.022,.028,.03);',
    '    float fz=mix(.62,.16,smoothstep(0.,1.,d));c=base*(1.-.35*d)+c*fz;}',
    '  if(W.x>.004)c+=W.x*studio(p);',
    '  c*=1.-.40*smoothstep(.25,1.15,length((u-.5)*vec2(1.05,1.)));',
    '  c+=(h1(gl_FragCoord.xy+fract(T))-.5)*.016;gl_FragColor=vec4(pow(max(c,0.),vec3(.94)),1.);}'
  ].join('\n');

  window.ASAir = function (canvas, opts) {
    opts = opts || {};
    var gl = null;
    try { gl = canvas.getContext('webgl', { antialias: false, alpha: false, depth: false, powerPreference: 'low-power' }); } catch (e) {}
    if (!gl) return null;
    function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return gl.getShaderParameter(o, gl.COMPILE_STATUS) ? o : null; }
    var v = sh(gl.VERTEX_SHADER, VERT), f = sh(gl.FRAGMENT_SHADER, FRAG);
    if (!v || !f) return null;
    var pr = gl.createProgram(); gl.attachShader(pr, v); gl.attachShader(pr, f); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    var loc = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    var U = {}; ['R', 'T', 'H', 'X', 'W'].forEach(function (n) { U[n] = gl.getUniformLocation(pr, n); });

    var state = { w: [1, 0, 0], horizon: .42, px: 0 };
    var scale = opts.scale || .6, last = 0, raf = 0, on = false, t0 = performance.now(), slow = 0;

    function size() {
      var w = Math.max(2, Math.round(canvas.clientWidth * scale)), h = Math.max(2, Math.round(canvas.clientHeight * scale));
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; gl.viewport(0, 0, w, h); }
    }
    function draw(now) {
      size();
      gl.uniform2f(U.R, canvas.width, canvas.height);
      gl.uniform1f(U.T, (now - t0) / 1000 + 20);
      gl.uniform1f(U.H, state.horizon);
      gl.uniform1f(U.X, state.px);
      gl.uniform3f(U.W, state.w[0], state.w[1], state.w[2]);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    function loop(now) {
      raf = requestAnimationFrame(loop);
      if (now - last < 31) return;               /* 30 кадров в секунду достаточно */
      if (last && now - last > 70 && ++slow > 20 && scale > .3) { scale *= .75; slow = 0; }
      last = now; draw(now);
    }
    canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); api.stop(); canvas.style.visibility = 'hidden'; });
    var api = {
      state: state,
      start: function () { if (!on) { on = true; last = 0; raf = requestAnimationFrame(loop); } },
      stop: function () { on = false; cancelAnimationFrame(raf); },
      once: function () { draw(t0); }
    };
    canvas.classList.add('is-live');
    return api;
  };
})();
