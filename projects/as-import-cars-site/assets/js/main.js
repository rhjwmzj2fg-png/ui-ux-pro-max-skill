/* AS Car Import & Sales — движение сайта: свет, шоурум, путь по карте */
(function () {
  'use strict';
  var d = document, root = d.documentElement, w = window;
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };
  var calm = w.matchMedia('(prefers-reduced-motion: reduce)').matches || !(w.gsap && w.ScrollTrigger);
  var fine = w.matchMedia('(hover: hover) and (pointer: fine)').matches;

  clearTimeout(w.__asFallback);
  if (calm) { root.classList.remove('pre', 'first'); root.classList.add('calm'); }
  $$('[data-year]').forEach(function (e) { e.textContent = new Date().getFullYear(); });

  /* ---------- Плавная прокрутка ---------- */
  var lenis = null, head = $('.head');
  if (!calm) {
    gsap.registerPlugin(ScrollTrigger);
    ScrollTrigger.config({ ignoreMobileResize: true });
    if (w.Lenis && fine) {
      lenis = w.__lenis = new Lenis({ lerp: .09 });
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
      gsap.ticker.lagSmoothing(0);
    }
  }
  function goTo(el) {
    var y = el.id === 'main' ? 0 : el.getBoundingClientRect().top + w.pageYOffset ;
    if (lenis) lenis.scrollTo(y, { duration: 1.3 }); else w.scrollTo({ top: y, behavior: calm ? 'auto' : 'smooth' });
  }

  /* ---------- Шапка и меню ---------- */
  var lastY = 0, up = 0, open = false, lights = $$('[data-light]');
  function onScroll() {
    var y = w.pageYOffset, dy = y - lastY; lastY = y;
    head.classList.toggle('is-solid', y > 30 && !open);
    if (y < 160 || open || head.contains(d.activeElement) && d.activeElement.matches(':focus-visible')) { head.classList.remove('is-off'); up = 0; }
    else if (dy > 1) { up = 0; if (y > 420) head.classList.add('is-off'); }
    else if (dy < 0) { up -= dy; if (up > 24) head.classList.remove('is-off'); }
    head.classList.toggle('on-light', !open && lights.some(function (s) { var r = s.getBoundingClientRect(); return r.top <= 40 && r.bottom > 40; }));
  }
  w.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  head.addEventListener('focusin', function () { head.classList.remove('is-off'); });

  var burger = $('.burger'), menu = $('#menu');
  function setMenu(v) {
    if (v === open) return; open = v;
    menu.classList.toggle('is-open', v); burger.setAttribute('aria-expanded', String(v)); burger.setAttribute('aria-label', v ? 'Закрыть меню' : 'Открыть меню');
    if (lenis) lenis[v ? 'stop' : 'start'](); root.style.overflow = v ? 'hidden' : '';
    onScroll(); if (v) setTimeout(function () { $('a', menu).focus({ preventScroll: true }); }, 200);
  }
  burger.addEventListener('click', function () { setMenu(!open); });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && open) { setMenu(false); burger.focus(); } });
  w.addEventListener('resize', function () { if (w.innerWidth >= 1100) setMenu(false); });

  d.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]'); if (!a) return;
    var id = a.getAttribute('href'), t = id.length > 1 && $(id); if (!t) return;
    e.preventDefault(); setMenu(false); goTo(t);
    try { history.replaceState(null, '', id === '#main' ? location.pathname + location.search : id); } catch (e) {}
  });

  /* ---------- Первый экран: свет обводит машину, загораются фары ---------- */
  var carBox = $('.hero__car'), img = $('.hero__img'), lamps = $$('.hero__lamps, .flare, .hero__beam');
  function blink() {
    if (calm || root.classList.contains('pre')) return;
    gsap.timeline({ overwrite: true }).to(lamps, { opacity: .12, duration: .07 }).to(lamps, { opacity: 1, duration: .09, delay: .09 }).to(lamps, { opacity: .12, duration: .07, delay: .1 }).to(lamps, { opacity: 1, duration: .5, ease: 'power2.out', delay: .08 });
  }
  function light(tl, at, quick) {
    var paths = $$('.hero__lines path'), k = quick ? .7 : 1;
    gsap.set('.hero__lines', { opacity: 1 });
    gsap.set(paths, { strokeDasharray: '1 1', strokeDashoffset: 1 });
    paths.forEach(function (p, i) {
      /* свет идёт от фар к багажнику */
      var x = i ? parseFloat(p.getAttribute('d').slice(1)) / 1200 : 0;
      tl.to(p, { strokeDashoffset: 0, duration: (i ? .8 : 1.7) * k, ease: 'power2.inOut' }, at + x * .75 * k);
    });
    var on = at + 1.45 * k, r = { v: 0 };
    tl.to('.hero__sh', { opacity: 1, duration: 1.2 }, on)
      .to(lamps, { opacity: .8, duration: .05 }, on).to(lamps, { opacity: .1, duration: .06 }, on + .1).to(lamps, { opacity: 1, duration: .07 }, on + .2)
      .set(img, { opacity: 1 }, on + .12)
      .to(r, { v: 1, duration: 1.7 * k, ease: 'power2.out', onUpdate: function () {
        var m = r.v >= 1 ? 'none' : 'radial-gradient(circle at 22% 48%, #000 ' + (r.v * 150 - 45) + '%, transparent ' + (r.v * 150) + '%)';
        img.style.webkitMaskImage = m; img.style.maskImage = m;
      } }, on + .12)
      .to('.hero__lines', { opacity: 0, duration: 1.3, ease: 'power1.in' }, on + .3)
      .fromTo(carBox, { x: quick ? 0 : 46 }, { x: 0, duration: 2.1 * k, ease: 'power3.out' }, on);
    return on;
  }
  function openScene() {
    var first = root.classList.contains('first'), tl = gsap.timeline({ onComplete: function () { root.classList.remove('pre', 'first'); gsap.set('.hero__title .ln > span, .hero__text, .head', { clearProps: 'all' }); gsap.set('.hero__img, .hero__sh', { clearProps: 'opacity' }); } });
    var t = 0;
    gsap.set(img, { opacity: 0 }); gsap.set(lamps, { opacity: 0 }); img.style.webkitMaskImage = img.style.maskImage = 'linear-gradient(transparent, transparent)';
    if (first) {
      var mark = $('.intro__mark'), brand = $('.brand svg');
      tl.to('.intro__s', { strokeDashoffset: 0, duration: 1.15, ease: 'power2.inOut' }, .1)
        .to('.intro__light', { strokeDashoffset: -1.02, duration: 1.15, ease: 'power2.inOut' }, .1)
        .to('.intro__a', { strokeDashoffset: 0, duration: .85, ease: 'power2.inOut' }, .62)
        .add(function () {
          var a = mark.getBoundingClientRect(), b = brand.getBoundingClientRect();
          gsap.to(mark, { x: b.left + b.width / 2 - a.left - a.width / 2, y: b.top + b.height / 2 - a.top - a.height / 2, scale: Math.min(b.height / a.height, b.width / a.width), duration: .95, ease: 'expo.inOut', onComplete: function () { gsap.set('.head', { opacity: 1 }); $('.intro').remove(); } });
        }, 1.62)
        .to('.head', { opacity: 1, duration: .3 }, 2.5);
      t = 1.75;
      try { sessionStorage.setItem('as-intro', '1'); } catch (e) {}
    } else tl.to('.head', { opacity: 1, duration: .5 }, .1);
    light(tl, t, !first);
    tl.to('.hero__title .ln > span', { y: 0, yPercent: 0, startAt: { y: 0, yPercent: 112 }, duration: 1.15, stagger: .1, ease: 'expo.out' }, t + (first ? .62 : .2))
      .fromTo('.hero__text', { y: 22 }, { y: 0, opacity: 1, duration: .9, ease: 'power3.out' }, t + (first ? 1 : .6));
  }
  if (!calm) {
    var ready = img.decode ? img.decode().catch(function () {}) : Promise.resolve();
    Promise.race([Promise.all([ready, d.fonts ? d.fonts.ready : 0]), new Promise(function (r) { setTimeout(r, 1400); })]).then(openScene);
    if (location.hash.length > 1 && $(location.hash)) setTimeout(function () { goTo($(location.hash)); }, 300);
    gsap.to(carBox, { xPercent: -9, scale: 1.09, ease: 'none', transformOrigin: '30% 80%', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    gsap.to('.hero__title', { yPercent: -26, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    if (fine) {
      $$('[data-blink]').forEach(function (b) { b.addEventListener('pointerenter', blink); });
    }
    carBox.addEventListener('click', blink);
  }

  /* ---------- Шоурум ---------- */
  var MARKET = {
    europe: 'Для тех, кто ценит инженерную школу и\u00a0удовольствие от\u00a0вождения. BMW, Mercedes\u2011Benz, Audi, Volkswagen.',
    korea: 'Городские седаны, семейные кроссоверы и\u00a0минивэны на\u00a0каждый день. Hyundai, Kia, Genesis.',
    china: 'Электромобили и\u00a0гибриды для тех, кто смотрит на\u00a0шаг вперёд. Zeekr, BYD, Voyah, Li\u00a0Auto.'
  };
  var room = $('.room'), stage = $('.room__stage'), tabs = $$('.tab'), cars = $$('.car'), mood = 'europe', idx = 0, busy = null;
  var air = w.ASAir ? w.ASAir($('.room__air'), { scale: w.innerWidth < 900 ? .75 : .55 }) : null;
  cars.forEach(function (c) { var i = $('.car__img', c), ok = function () { c.classList.add('is-in'); }; if (i.complete && i.naturalWidth) ok(); else i.addEventListener('load', ok, { once: true }); });
  var KEY = { europe: 0, korea: 1, china: 2 };
  function listOf(m) { return cars.filter(function (c) { return c.dataset.market === m; }); }
  function horizon() { if (air) air.state.horizon = w.innerWidth < 900 ? .50 : .40; }
  horizon(); w.addEventListener('resize', horizon);

  function current() { return shown; }
  function count() { $('[data-car-now]').textContent = idx + 1; $('[data-car-all]').textContent = listOf(mood).length; }
  function glint(c, delay) { gsap.fromTo($('.car__glint', c), { backgroundPosition: '130% 0' }, { backgroundPosition: '-40% 0', duration: 1.5, delay: delay || 0, ease: 'power1.inOut', overwrite: true }); }
  /* на сцене всегда одна машина: shown — та, что выбрана сейчас */
  var shown = cars.filter(function (c) { return !c.hidden; })[0];
  function parts(c) { return [$('.car__view', c), $('.car__img', c), $('.car__info', c)]; }
  function reset(c) { gsap.killTweensOf(parts(c)); gsap.set(parts(c), { clearProps: 'transform,opacity,visibility' }); }
  function putAway(c) { c.hidden = true; c.style.pointerEvents = ''; reset(c); }
  function swap(next, dir) {
    var prev = shown, cut = !!busy;
    count();
    if (next === prev) return;
    shown = next;
    if (busy) { busy.kill(); busy = null; }
    cars.forEach(function (c) { if (c !== prev && c !== next && !c.hidden) putAway(c); });
    if (calm) { prev.hidden = true; next.hidden = false; return; }
    gsap.killTweensOf(parts(prev)); reset(next); next.hidden = false; next.style.pointerEvents = ''; prev.style.pointerEvents = 'none';
    var face = next.dataset.face === 'r' ? 1 : -1, W = w.innerWidth, nv = $('.car__view', next), ni = $('.car__img', next), at = cut ? .12 : .30;
    var tl = busy = gsap.timeline({ onComplete: function () { if (busy === tl) busy = null; putAway(prev); } });
    /* листают быстро: недоехавшая машина просто гаснет, иначе уезжает целиком */
    if (cut) tl.to($('.car__view', prev), { opacity: 0, duration: .16 }, 0);
    else tl.to($('.car__view', prev), { x: -dir * W * 1.05, duration: .62, ease: 'power2.in' }, 0);
    tl.to($('.car__info', prev), { opacity: 0, duration: cut ? .12 : .22 }, 0);
    /* новая машина въезжает передом и чуть клюёт носом на торможении */
    tl.fromTo(nv, { x: -face * W * 1.05 }, { x: 0, duration: 1.15, ease: 'power3.out' }, at)
      .to(ni, { rotation: face * .55, transformOrigin: face > 0 ? '80% 92%' : '20% 92%', duration: .32, ease: 'power2.out' }, at + .55)
      .to(ni, { rotation: 0, duration: .7, ease: 'elastic.out(1, .55)' }, at + .87)
      .fromTo($('.car__info', next), { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: .6, ease: 'power3.out' }, at + .16);
    glint(next, at + .75);
  }
  function step(n) { var L = listOf(mood); idx = (idx + n + L.length) % L.length; swap(L[idx], n); }
  function setMood(m, o) {
    o = o || {};
    if (m === mood) return;
    var dir = KEY[m] > KEY[mood] ? 1 : -1; mood = m; idx = 0; room.dataset.mood = m;
    tabs.forEach(function (t) { var on = t.dataset.tab === m; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; if (on) { stage.setAttribute('aria-labelledby', t.id); if (o.focus) t.focus(); } });
    $('[data-market]').textContent = MARKET[m];
    if (air) {
      var goal = [0, 0, 0]; goal[KEY[m]] = 1;
      if (calm) { air.state.w = goal; air.once(); } else gsap.to(air.state.w, { 0: goal[0], 1: goal[1], 2: goal[2], duration: 1.3, ease: 'power2.inOut', overwrite: true });
    }
    swap(listOf(m)[0], dir);
    if (road && !o.fromRoad) pickFrom(m);
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { setMood(t.dataset.tab); });
    t.addEventListener('keydown', function (e) {
      var j = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? 2 : null;
      if (j !== null) { e.preventDefault(); setMood(tabs[(j + 3) % 3].dataset.tab, { focus: true }); }
    });
  });
  $('[data-car-next]').addEventListener('click', function () { step(1); });
  $('[data-car-prev]').addEventListener('click', function () { step(-1); });
  stage.addEventListener('keydown', function (e) { if (e.target !== stage) return; if (e.key === 'ArrowRight') { e.preventDefault(); step(1); } if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); } });

  /* свайп: машина едет за пальцем */
  var drag = null;
  stage.addEventListener('pointerdown', function (e) { if (e.button || e.target.closest('button, a')) return; drag = { x: e.clientX, y: e.clientY, id: e.pointerId, dx: 0, on: false, mute: !!busy && busy.time() < 1.15 }; });
  w.addEventListener('pointermove', function (e) {
    if (!drag || e.pointerId !== drag.id) return;
    drag.dx = e.clientX - drag.x;
    if (!drag.on && Math.abs(drag.dx) > 8 && Math.abs(drag.dx) > Math.abs(e.clientY - drag.y)) drag.on = true;
    if (drag.on && !drag.mute && !calm) { if (busy) busy.progress(1); gsap.set($('.car__view', current()), { x: drag.dx }); }
  });
  function drop(e) {
    if (!drag || (e.pointerId !== undefined && e.pointerId !== drag.id)) return;
    var g = drag; drag = null; if (!g.on) return;
    if (e.type === 'pointerup' && Math.abs(g.dx) > Math.min(90, w.innerWidth * .16)) step(g.dx < 0 ? 1 : -1);
    else if (!calm && !g.mute) gsap.to($('.car__view', current()), { x: 0, duration: .6, ease: 'power3.out' });
  }
  w.addEventListener('pointerup', drop); w.addEventListener('pointercancel', drop);
  if (fine && air && !calm) room.addEventListener('pointermove', function (e) { gsap.to(air.state, { px: (e.clientX / w.innerWidth - .5) * 2, duration: 1.4, ease: 'power2.out', overwrite: 'auto' }); });
  if (air) {
    if (calm) { air.once(); w.addEventListener('resize', air.once); }
    else new IntersectionObserver(function (es) { es.forEach(function (e) { e.isIntersecting ? air.start() : air.stop(); }); }, { rootMargin: '60px' }).observe(room);
  }
  /* загрузить остальные машины заранее, когда шоурум рядом */
  new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { o.disconnect(); $$('.car img').forEach(function (i) { i.loading = 'eager'; }); if (!calm) glint(current(), .5); } }, { rootMargin: '10px', threshold: .3 }).observe(stage);

  /* ---------- Путь автомобиля ---------- */
  var from = $('#road-from'), to = $('#road-to'), odo = $('[data-odo]'), stages = $$('.stage'), map = $('.road__map'), road = null, prog = 0;
  var fmt = function (n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0'); };
  function caseOf(sel) { return sel.selectedOptions[0].dataset.case; }
  function labels() { $('[data-from-label]').textContent = caseOf(from); $('[data-to-label]').textContent = caseOf(to); }
  function travel(p) {
    prog = p; if (!road) return;
    road.progress(p); odo.textContent = fmt(road.km * (calm ? 1 : road.ridden(p)));
    odo.parentNode.classList.toggle('is-on', calm || p > .74);
    var s = road.stage(p); stages.forEach(function (li, i) { li.classList.toggle('is-on', calm || i === s); });
  }
  function pickFrom(m) { from.value = m; labels(); road.set({ from: m }); travel(prog); }
  if (w.ASRoad) {
    road = w.ASRoad(map);
    if (road) {
      from.value = 'europe'; road.set({ from: 'europe' }); labels();
      from.addEventListener('change', function () { labels(); road.set({ from: from.value }); travel(prog); setMood(from.value, { fromRoad: true }); });
      to.addEventListener('change', function () { labels(); road.set({ to: to.value }); travel(prog); w.ASForm && ASForm.setCity(to.selectedOptions[0].textContent); });
      if (calm) travel(.64);
      else { travel(0); ScrollTrigger.create({ trigger: '.road', start: 'top top', end: 'bottom bottom', scrub: .5, onUpdate: function (s) { travel(s.progress); } }); }
      w.addEventListener('resize', function () { travel(prog); });
      if (d.fonts) d.fonts.ready.then(function () { travel(prog); });
      $('[data-road-cta]').addEventListener('click', function () { if (w.ASForm) { ASForm.setCountry(from.selectedOptions[0].textContent); ASForm.setCity(to.selectedOptions[0].textContent); } });
    }
  }

  /* ---------- Вопросы ---------- */
  $$('.qa').forEach(function (q) {
    var b = $('.qa__body', q);
    $('summary', q).addEventListener('click', function (e) {
      if (calm) return; e.preventDefault(); if (q.dataset.busy) return; q.dataset.busy = 1;
      var end = function () { gsap.set(b, { clearProps: 'height' }); delete q.dataset.busy; };
      if (q.open) gsap.to(b, { height: 0, duration: .4, ease: 'power3.inOut', onComplete: function () { q.open = false; end(); } });
      else { q.open = true; gsap.fromTo(b, { height: 0 }, { height: 'auto', duration: .5, ease: 'power3.out', onComplete: end }); }
    });
  });

  if (calm) return;
  /* ---------- Появление ---------- */
  $$('[data-rise]').forEach(function (el) { gsap.from(el, { y: 34, opacity: 0, duration: 1.1, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 88%', once: true } }); });
  gsap.from('.bill', { y: 90, rotation: 1.6, duration: 1.3, ease: 'power3.out', scrollTrigger: { trigger: '.bill', start: 'top 92%', once: true } });
  gsap.from('.bill dl > div, .bill__sum', { opacity: 0, x: -14, duration: .7, stagger: .12, ease: 'power2.out', scrollTrigger: { trigger: '.bill', start: 'top 72%', once: true } });

  $$('.nav a').forEach(function (a) {
    var s = $(a.getAttribute('href'));
    ScrollTrigger.create({ trigger: s, start: 'top 45%', end: 'bottom 45%', onToggle: function (t) { t.isActive ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'); } });
  });
  w.addEventListener('load', function () { ScrollTrigger.refresh(); });
})();
