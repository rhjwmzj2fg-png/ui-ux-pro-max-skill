/* «Путь автомобиля»: карта ночных городов. Береговая линия — Natural Earth, города — GeoNames.
   Прокрутка ведёт камеру: ваш город → страна покупки → весь маршрут → поездка домой. */
(function () {
  'use strict';
  var M = window.AS_MAP;
  if (!M) return;

  var FROM = { europe: 'munich', korea: 'seoul', china: 'shanghai' };
  var EDGES = [['seoul', 'sea1'], ['sea1', 'vlad'], ['vlad', 'khab'], ['khab', 'chita'], ['chita', 'irk'], ['irk', 'nsk'], ['nsk', 'omsk'], ['omsk', 'ekb'], ['ekb', 'kazan'], ['kazan', 'msk'], ['msk', 'spb'], ['kazan', 'samara'], ['samara', 'volg'], ['volg', 'krd'], ['msk', 'vrn'], ['vrn', 'rnd'], ['rnd', 'krd'], ['shanghai', 'beijing'], ['beijing', 'manzh'], ['manzh', 'chita'], ['shanghai', 'xian'], ['xian', 'lanzhou'], ['lanzhou', 'urumqi'], ['urumqi', 'astana'], ['astana', 'ekb'], ['astana', 'omsk'], ['astana', 'samara'], ['munich', 'warsaw'], ['warsaw', 'minsk'], ['minsk', 'msk'], ['minsk', 'spb']];
  var N = M.nodes, CREAM = '252,237,208', RED = '255,86,56';

  function dist(a, b) { return Math.hypot(N[a].x - N[b].x, N[a].y - N[b].y); }
  function km(a, b) {
    var r = Math.PI / 180, p = N[a], q = N[b], dl = (q.lon - p.lon) * r, f1 = p.lat * r, f2 = q.lat * r;
    var h = Math.pow(Math.sin((f2 - f1) / 2), 2) + Math.cos(f1) * Math.cos(f2) * Math.pow(Math.sin(dl / 2), 2);
    return Math.round(12742 * Math.asin(Math.sqrt(h)) / 10) * 10;
  }
  function chain(a, b) {
    var D = {}, prev = {}, Q = Object.keys(N), k;
    Q.forEach(function (n) { D[n] = Infinity; }); D[a] = 0;
    while (Q.length) {
      Q.sort(function (x, y) { return D[x] - D[y]; }); k = Q.shift(); if (k === b || D[k] === Infinity) break;
      EDGES.forEach(function (e) {
        var o = e[0] === k ? e[1] : e[1] === k ? e[0] : null;
        if (o && D[k] + dist(k, o) < D[o]) { D[o] = D[k] + dist(k, o); prev[o] = k; }
      });
    }
    var out = [b]; while (prev[out[0]]) out.unshift(prev[out[0]]);
    return out;
  }
  function spline(names) {
    var P = names.map(function (n) { return [N[n].x, N[n].y]; }), out = [], S = 40;
    for (var i = 0; i < P.length - 1; i++) {
      var a = P[i - 1] || P[i], b = P[i], c = P[i + 1], d = P[i + 2] || c;
      for (var j = 0; j < S; j++) {
        var t = j / S, t2 = t * t, t3 = t2 * t;
        out.push([0, 1].map(function (k) { return .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t2 + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t3); }));
      }
    }
    out.push(P[P.length - 1]);
    var L = [0]; for (i = 1; i < out.length; i++) L.push(L[i - 1] + Math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1]));
    return { p: out, l: L, len: L[L.length - 1] };
  }

  /* --- геометрия карты --- */
  var land = null;
  function buildLand() {
    land = new Path2D();
    M.land.split(';').forEach(function (r) {
      var x = 0, y = 0;
      r.split(' ').forEach(function (q, i) { var c = q.split(','); x += +c[0]; y += +c[1]; i ? land.lineTo(x, y) : land.moveTo(x, y); });
      land.closePath();
    });
  }
  var cities = M.cities.map(function (g) { return g ? g.split(' ').map(function (q) { var c = q.split(','); return [+c[0], +c[1]]; }) : []; });

  var clamp = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };
  var seg = function (p, a, b) { return clamp((p - a) / (b - a)); };
  var ease = function (t) { return t * t * (3 - 2 * t); };
  var lerp = function (a, b, t) { return a + (b - a) * t; };

  window.ASRoad = function (canvas, onChange) {
    var ctx = canvas.getContext('2d'); if (!ctx) return null;
    buildLand();
    var S = { from: 'korea', to: 'msk', p: 0, W: 0, H: 0, dpr: 1, km: 0 }, R, near;

    function plan() {
      var a = FROM[S.from];
      R = spline(chain(a, S.to)); S.km = km(a, S.to); S.a = N[a]; S.b = N[S.to];
      near = cities[1].concat(cities[2], cities[3]).filter(function (c) { return Math.hypot(c[0] - S.a.x, c[1] - S.a.y) < 95; }).slice(0, 26);
      onChange && onChange(S.km);
    }
    function resize() {
      var w = canvas.clientWidth, h = canvas.clientHeight, d = Math.min(2, window.devicePixelRatio || 1);
      if (w === S.W && h === S.H && d === S.dpr) return;
      S.W = w; S.H = h; S.dpr = d; canvas.width = Math.round(w * d); canvas.height = Math.round(h * d);
    }
    function at(t) {
      var L = t * R.len, lo = 0, hi = R.l.length - 1;
      while (hi - lo > 1) { var m = (lo + hi) >> 1; if (R.l[m] < L) lo = m; else hi = m; }
      var u = (L - R.l[lo]) / ((R.l[hi] - R.l[lo]) || 1);
      return { x: lerp(R.p[lo][0], R.p[hi][0], u), y: lerp(R.p[lo][1], R.p[hi][1], u), i: lo };
    }
    function camera(p) {
      var m = Math.min(S.W, S.H * 1.1), close = m / 250, ride = m / 330;
      var xs = R.p.map(function (q) { return q[0]; }), ys = R.p.map(function (q) { return q[1]; });
      var x0 = Math.min.apply(0, xs), x1 = Math.max.apply(0, xs), y0 = Math.min.apply(0, ys), y1 = Math.max.apply(0, ys);
      var wide = S.W >= 900, fit = Math.min(ride, (wide ? S.W * .56 : S.W * .80) / (x1 - x0 + 30), S.H * .42 / (y1 - y0 + 30));
      var home = [S.b.x, S.b.y, close], src = [S.a.x, S.a.y, close], all = [(x0 + x1) / 2, (y0 + y1) / 2, fit];
      function fly(a, b, t, dip) { t = ease(t); return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), Math.exp(lerp(Math.log(a[2]), Math.log(b[2]), t) - (dip || 0) * Math.sin(Math.PI * t))]; }
      var far = Math.log(close / fit) * .75;
      if (p < .10) return home;
      if (p < .32) return fly(home, src, seg(p, .10, .32), far);
      if (p < .46) return src;
      if (p < .60) return fly(src, all, seg(p, .46, .60));
      if (p < .66) return all;
      if (p < .73) return fly(all, [S.a.x, S.a.y, ride], seg(p, .66, .73));
      var h = at(ease(seg(p, .73, .97)));
      return [h.x, h.y, lerp(ride, close, ease(seg(p, .88, 1)))];
    }
    function trace(t0, t1) {
      var a = at(t0), b = at(t1); ctx.beginPath(); ctx.moveTo(a.x, a.y);
      for (var i = a.i + 1; i <= b.i; i++) ctx.lineTo(R.p[i][0], R.p[i][1]);
      ctx.lineTo(b.x, b.y); return b;
    }
    function glow(x, y, r, col, a) {
      var g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, 'rgba(' + col + ',' + a + ')'); g.addColorStop(.1, 'rgba(' + col + ',' + a * .5 + ')'); g.addColorStop(.28, 'rgba(' + col + ',' + a * .17 + ')'); g.addColorStop(.6, 'rgba(' + col + ',' + a * .04 + ')'); g.addColorStop(1, 'rgba(' + col + ',0)');
      ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
    }
    function label(n, X, Y, a) {
      if (a <= 0 || X < -8 || X > S.W + 8) return;
      ctx.globalAlpha = a; ctx.fillStyle = 'rgb(' + CREAM + ')';
      ctx.font = '500 ' + (S.W < 700 ? 19 : 26) + 'px "Noto Serif Display", Georgia, serif'; ctx.textBaseline = 'middle';
      var w = ctx.measureText(n).width, left = X + 18 + w > S.W - 12;
      ctx.shadowColor = '#011b17'; ctx.shadowBlur = 8; ctx.fillText(n, left ? X - 20 - w : X + 20, Y - 1); ctx.shadowBlur = 0; ctx.globalAlpha = 1;
    }

    function draw() {
      resize(); if (!S.W) return;
      var p = S.p, c = camera(p), k = c[2], d = S.dpr, wide = S.W >= 900;
      var ox = wide ? S.W * .64 : S.W * .5, oy = wide ? S.H * .5 : S.H * .42;
      ctx.setTransform(d, 0, 0, d, 0, 0); ctx.fillStyle = '#011b17'; ctx.fillRect(0, 0, S.W, S.H);
      var tx = ox - c[0] * k, ty = oy - c[1] * k;
      ctx.setTransform(d * k, 0, 0, d * k, d * tx, d * ty);
      ctx.fillStyle = '#04352d'; ctx.fill(land); ctx.lineWidth = 1 / k; ctx.strokeStyle = 'rgba(' + CREAM + ',.17)'; ctx.stroke(land);

      /* города */
      ctx.setTransform(d, 0, 0, d, 0, 0);
      var z = Math.pow(k, .55), al = [.5, .7, .9, 1], sz = [1.35, 2.1, 3.3, 4.8];
      for (var g = 0; g < 4; g++) {
        ctx.fillStyle = 'rgba(' + CREAM + ',' + al[g] + ')'; var s = Math.max(.7, sz[g] * z * .72), A = cities[g];
        for (var i = 0; i < A.length; i++) {
          var X = A[i][0] * k + tx, Y = A[i][1] * k + ty;
          if (X < -4 || Y < -4 || X > S.W + 4 || Y > S.H + 4) continue;
          if (g > 1) { ctx.beginPath(); ctx.arc(X, Y, s * .62, 0, 6.3); ctx.fill(); } else ctx.fillRect(X - s / 2, Y - s / 2, s, s);
        }
      }
      ctx.globalCompositeOperation = 'lighter';
      var ax = S.a.x * k + tx, ay = S.a.y * k + ty, bx = S.b.x * k + tx, by = S.b.y * k + ty;
      var world = function () { ctx.setTransform(d * k, 0, 0, d * k, d * tx, d * ty); }, screen = function () { ctx.setTransform(d, 0, 0, d, 0, 0); };
      ctx.lineCap = 'round'; ctx.lineJoin = 'round';

      /* 1 — запрос уходит из вашего города */
      var q = seg(p, .06, .32);
      if (q > 0 && q < 1) {
        world(); var t = 1 - ease(q), tail = Math.min(1, t + .22);
        trace(t, tail); ctx.strokeStyle = 'rgba(' + CREAM + ',.5)'; ctx.lineWidth = 1.6 / k; ctx.setLineDash([1.5 / k, 6 / k]); ctx.stroke(); ctx.setLineDash([]);
        screen(); var h0 = at(t); glow(h0.x * k + tx, h0.y * k + ty, 34, CREAM, .75);
      }
      /* 2 — поиск: города рынка загораются по очереди */
      var f = seg(p, .32, .47);
      if (f > 0 && p < .60) {
        var fade = 1 - seg(p, .50, .58);
        near.forEach(function (n, j) { var v = clamp((f * 1.3 - j / near.length) * 6); if (v > 0) glow(n[0] * k + tx, n[1] * k + ty, 15, CREAM, .55 * v * fade); });
        ctx.beginPath(); ctx.arc(ax, ay, lerp(150, 26, ease(f)), 0, 6.3); ctx.strokeStyle = 'rgba(' + CREAM + ',' + .55 * fade + ')'; ctx.lineWidth = 1; ctx.stroke();
      }
      /* 3 — согласованный маршрут */
      var r = ease(seg(p, .47, .62));
      if (r > 0) { world(); trace(0, r); ctx.strokeStyle = 'rgba(' + CREAM + ',.62)'; ctx.lineWidth = 1.4 / k; ctx.setLineDash([5 / k, 6 / k]); ctx.stroke(); ctx.setLineDash([]); }
      screen();
      /* 4 — машина едет: свет фар впереди, след стоп-сигналов позади */
      var e = ease(seg(p, .73, .97)), arr0 = seg(p, .95, 1);
      if (e > 0) {
        world(); var a0 = Math.max(0, e - .5);
        trace(0, e); ctx.strokeStyle = 'rgba(' + RED + ',.20)'; ctx.lineWidth = 11 / k; ctx.stroke();
        trace(0, e); ctx.strokeStyle = 'rgba(' + RED + ',.85)'; ctx.lineWidth = 2.4 / k; ctx.stroke();
        trace(Math.max(a0, e - .10), e); ctx.strokeStyle = 'rgba(' + CREAM + ',.9)'; ctx.lineWidth = 2.6 / k; ctx.stroke();
        var hd = at(e), nx = at(Math.min(1, e + .004)), pv = at(Math.max(0, e - .004)), ang = Math.atan2(nx.y - pv.y, nx.x - pv.x);
        screen(); var hx = hd.x * k + tx, hy = hd.y * k + ty;
        if (e < .995) {
          ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang); var L = 120, lg = ctx.createRadialGradient(0, 0, 0, 0, 0, L); lg.addColorStop(0, 'rgba(' + CREAM + ',.75)'); lg.addColorStop(1, 'rgba(' + CREAM + ',0)');
          ctx.fillStyle = lg; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, L, -.24, .24); ctx.closePath(); ctx.fill(); ctx.restore();
        }
        glow(hx, hy, 60 - arr0 * 20, CREAM, .95 - arr0 * .4); ctx.fillStyle = '#fff8ea'; ctx.beginPath(); ctx.arc(hx, hy, 3.4, 0, 6.3); ctx.fill();
      }
      /* точки «откуда» и «куда» */
      var arr = seg(p, .95, 1);
      glow(bx, by, 46 + arr * 170, CREAM, .5 + arr * .3);
      [[ax, ay, seg(p, .24, .31)], [bx, by, 1]].forEach(function (o) {
        if (o[2] <= 0) return; ctx.globalAlpha = o[2]; ctx.fillStyle = 'rgb(' + CREAM + ')'; ctx.beginPath(); ctx.arc(o[0], o[1], 4.5, 0, 6.3); ctx.fill();
        ctx.strokeStyle = 'rgba(' + CREAM + ',.6)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(o[0], o[1], 10, 0, 6.3); ctx.stroke(); ctx.globalAlpha = 1;
      });
      ctx.globalCompositeOperation = 'source-over';
      label(S.a.name, ax, ay, seg(p, .24, .31)); label(S.b.name, bx, by, 1);
    }

    plan();
    return {
      set: function (o) { if (o.from) S.from = o.from; if (o.to) S.to = o.to; plan(); draw(); },
      progress: function (p) { S.p = p; draw(); },
      ridden: function (p) { return ease(seg(p, .73, .97)); },
      stage: function (p) { return p < .30 ? 0 : p < .47 ? 1 : p < .70 ? 2 : 3; },
      draw: draw, get km() { return S.km; }
    };
  };
})();
