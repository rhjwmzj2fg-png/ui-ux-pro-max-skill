/* AS-Import&Sales Cars — interactions & motion (GSAP + ScrollTrigger + SplitText + Lenis) */
(function () {
  'use strict';

  var d = document, root = d.documentElement, w = window;
  var reduce = w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = w.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var hasGSAP = !!(w.gsap && w.ScrollTrigger);
  var motion = hasGSAP && !reduce;
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };

  clearTimeout(w.__asFallback);
  if (!motion) root.classList.add('no-motion');
  $$('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });

  var header = $('.site-header');
  var lenis = null;

  /* ------------------------------------------------------------------ */
  /* Smooth scroll                                                      */
  /* ------------------------------------------------------------------ */
  if (motion) {
    gsap.registerPlugin(ScrollTrigger);
    if (w.SplitText) gsap.registerPlugin(SplitText);
    ScrollTrigger.config({ ignoreMobileResize: true });
    if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
    if (w.Lenis) {
      lenis = new Lenis({ lerp: 0.068, smoothWheel: true, wheelMultiplier: 0.9, touchMultiplier: 1.1 });
      w.__lenis = lenis;
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
      gsap.ticker.lagSmoothing(0);
      ScrollTrigger.config({ ignoreMobileResize: true });
      lenis.stop();
    }
  }

  function headerOffset() { return header ? header.offsetHeight : 0; }
  function scrollToTarget(target, opts) {
    opts = opts || {};
    var isTop = target === 0 || target === $('#main');
    if (lenis) {
      lenis.scrollTo(isTop ? 0 : target, { offset: isTop ? 0 : -headerOffset() + (opts.offset || 0), duration: opts.duration || 1.8, easing: function (t) { return t === 1 ? 1 : 1 - Math.pow(2, -10 * t); }, immediate: !!opts.immediate });
    } else {
      var y = isTop ? 0 : target.getBoundingClientRect().top + w.pageYOffset - headerOffset();
      w.scrollTo({ top: y, behavior: reduce || opts.immediate ? 'auto' : 'smooth' });
    }
  }

  /* ------------------------------------------------------------------ */
  /* Header: scrolled state, hide on scroll down                         */
  /* ------------------------------------------------------------------ */
  /* Hidden while scrolling down; shown again only after a deliberate scroll up
     (16px+, so smooth-scroll jitter never flips it) or 2 s after scrolling has fully stopped. */
  var lastY = 0, upDist = 0, menuOpen = false, idleTimer = null;
  function setHidden(v) { if (header.classList.contains('is-hidden') !== v) header.classList.toggle('is-hidden', v); }
  function onScroll() {
    var y = w.pageYOffset || root.scrollTop, dy = y - lastY;
    if (header) {
      header.classList.toggle('is-scrolled', y > 24);
      if (y < 120 || menuOpen || header.contains(d.activeElement)) { setHidden(false); upDist = 0; }
      else if (dy >= 1.5) { upDist = 0; if (y > 480) setHidden(true); }
      else if (dy < 0) { upDist -= dy; if (upDist > 16) setHidden(false); }
      /* the smooth-scroll tail moves by fractions of a pixel for a while: it does not count as scrolling */
      if (Math.abs(dy) >= 0.5 || !idleTimer) { clearTimeout(idleTimer); idleTimer = null; }
      if (header.classList.contains('is-hidden') && !idleTimer) idleTimer = setTimeout(function () { idleTimer = null; setHidden(false); upDist = 0; }, 2000);
    }
    lastY = y;
  }
  w.addEventListener('scroll', onScroll, { passive: true });
  if (header) header.addEventListener('focusin', function () { header.classList.remove('is-hidden'); });
  onScroll();

  /* ------------------------------------------------------------------ */
  /* Mobile menu                                                        */
  /* ------------------------------------------------------------------ */
  var burger = $('.burger'), menu = $('#menu');
  function setMenu(open) {
    if (!menu || open === menuOpen) return;
    menuOpen = open;
    menu.classList.toggle('is-open', open);
    burger.setAttribute('aria-expanded', String(open));
    burger.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
    if (open) {
      header.classList.remove('is-hidden');
      if (lenis) lenis.stop(); else root.style.overflow = 'hidden';
      if (motion) gsap.fromTo($$('.menu__list a', menu), { yPercent: 110 }, { yPercent: 0, duration: 1, stagger: 0.05, ease: 'expo.out', delay: 0.3 });
      setTimeout(function () { var a = $('.menu__list a', menu); a && a.focus({ preventScroll: true }); }, 350);
    } else {
      if (lenis) lenis.start(); else root.style.overflow = '';
    }
  }
  if (burger) burger.addEventListener('click', function () { setMenu(!menuOpen); });
  d.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && menuOpen) { setMenu(false); burger.focus(); }
  });
  w.addEventListener('resize', function () { if (w.innerWidth >= 1100 && menuOpen) setMenu(false); });

  /* ------------------------------------------------------------------ */
  /* Tabs (cars by country)                                             */
  /* ------------------------------------------------------------------ */
  var tabs = $$('.tab[role="tab"]');
  var pill = $('.tabs__pill');
  var countEl = $('[data-cars-count]');
  var activeTab = 'europe';

  function placePill() {
    var t = tabs.filter(function (x) { return x.getAttribute('aria-selected') === 'true'; })[0];
    if (!t || !pill) return;
    pill.style.setProperty('--pw', t.offsetWidth + 'px');
    pill.style.setProperty('--px', t.offsetLeft + 'px');
  }
  function panelOf(name) { return $('[data-panel="' + name + '"]'); }

  var tabTweens = [];
  function activateTab(name, opts) {
    opts = opts || {};
    if (name === activeTab) {
      if (opts.focus) { var t0 = $('#tab-' + name); t0 && t0.focus(); }
      return;
    }
    var prev = panelOf(activeTab), next = panelOf(name);
    if (!next) return;
    activeTab = name;
    tabs.forEach(function (t) {
      var on = t.dataset.tab === name;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      if (on && opts.focus) t.focus();
    });
    placePill();
    if (countEl) countEl.textContent = String($$('.car', next).length).padStart(2, '0');

    // Interrupt any running switch and normalise the other panels
    tabTweens.forEach(function (tw) { tw.kill(); });
    tabTweens = [];
    $$('[data-panel]').forEach(function (p) {
      if (p !== prev && p !== next) {
        p.hidden = true;
        if (motion) gsap.set($$('.car', p), { y: 0, opacity: 1, clearProps: 'clipPath' });
      }
    });

    if (!motion || opts.instant || prev.hidden) {
      prev.hidden = true; next.hidden = false;
      if (motion) gsap.set($$('.car', next), { y: 0, opacity: 1, clearProps: 'clipPath' });
      return;
    }
    var outCards = $$('.car', prev);
    tabTweens.push(gsap.to(outCards, {
      y: 30, opacity: 0, duration: 0.3, stagger: 0.04, ease: 'power2.in',
      onComplete: function () {
        prev.hidden = true;
        gsap.set(outCards, { y: 0, opacity: 1, clearProps: 'clipPath' });
        next.hidden = false;
        var grid = $('.cars-grid', next); if (grid) grid.scrollLeft = 0;
        tabTweens.push(gsap.fromTo($$('.car', next),
          { y: 70, opacity: 0, clipPath: 'inset(14% 0% 0% 0% round 22px)' },
          { y: 0, opacity: 1, clipPath: 'inset(0% 0% 0% 0% round 22px)', duration: 1.05, stagger: 0.09, ease: 'expo.out', clearProps: 'clipPath' }));
      }
    }));
  }

  if (tabs.length) {
    // Initial state: only Europe visible (no-JS shows all panels)
    $$('[data-panel]').forEach(function (p) { p.hidden = p.dataset.panel !== activeTab; });
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { activateTab(t.dataset.tab); });
      t.addEventListener('keydown', function (e) {
        var k = e.key, n = tabs.length, j = null;
        if (k === 'ArrowRight') j = (i + 1) % n;
        else if (k === 'ArrowLeft') j = (i - 1 + n) % n;
        else if (k === 'Home') j = 0;
        else if (k === 'End') j = n - 1;
        if (j !== null) { e.preventDefault(); activateTab(tabs[j].dataset.tab, { focus: true }); }
      });
    });
    placePill();
    w.addEventListener('resize', placePill);
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(placePill);
  }

  /* Car image click = choose this car */
  $$('.car__media').forEach(function (m) {
    m.addEventListener('click', function () {
      var btn = $('[data-select-model]', m.closest('.car')); btn && btn.click();
    });
  });
  /* Whole direction panel is clickable */
  $$('.dir').forEach(function (dir) {
    dir.addEventListener('click', function (e) {
      if (e.target.closest('a')) return;
      if (w.getSelection && String(w.getSelection())) return;
      var a = $('.dir__link', dir); a && a.click();
    });
  });

  /* ------------------------------------------------------------------ */
  /* Anchor links (smooth, closes menu, switches tab)                    */
  /* ------------------------------------------------------------------ */
  d.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]');
    if (!a) return;
    var id = a.getAttribute('href');
    if (id.length < 2) return;
    var target = $(id);
    if (!target) return;
    e.preventDefault();
    var wasOpen = menuOpen;
    setMenu(false);
    if (a.dataset.tabLink) activateTab(a.dataset.tabLink, { instant: true });
    setTimeout(function () {
      scrollToTarget(target);
      if (history.replaceState) history.replaceState(null, '', id === '#main' ? location.pathname : id);
    }, wasOpen ? 450 : 0);
  });

  /* ------------------------------------------------------------------ */
  /* FAQ — animated <details>                                           */
  /* ------------------------------------------------------------------ */
  $$('.qa').forEach(function (det) {
    var sum = $('summary', det), body = $('.qa__body', det);
    sum.addEventListener('click', function (e) {
      if (!motion) return;
      e.preventDefault();
      if (det.dataset.busy) return;
      det.dataset.busy = '1';
      if (det.open) {
        gsap.to(body, { height: 0, duration: 0.5, ease: 'power3.inOut', onComplete: function () {
          det.open = false; gsap.set(body, { clearProps: 'height' }); delete det.dataset.busy; ScrollTrigger.refresh();
        } });
      } else {
        det.open = true;
        gsap.fromTo(body, { height: 0 }, { height: 'auto', duration: 0.65, ease: 'power3.out', onComplete: function () {
          gsap.set(body, { clearProps: 'height' }); delete det.dataset.busy; ScrollTrigger.refresh();
        } });
        gsap.fromTo($('p', body), { y: 16, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7, ease: 'power3.out', delay: 0.08 });
      }
    });
  });

  if (!motion) return; // ---- everything below is progressive motion ----

  /* ------------------------------------------------------------------ */
  /* Pointer details (desktop only; the system cursor is kept)          */
  /* ------------------------------------------------------------------ */
  if (fine) {
    /* Magnetic elements */
    $$('[data-magnetic]').forEach(function (el) {
      var s = parseFloat(el.dataset.magneticStrength) || 0.28;
      var xTo = gsap.quickTo(el, 'x', { duration: 1.1, ease: 'power3.out' });
      var yTo = gsap.quickTo(el, 'y', { duration: 1.1, ease: 'power3.out' });
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect();
        xTo((e.clientX - (r.left + r.width / 2)) * s);
        yTo((e.clientY - (r.top + r.height / 2)) * s);
      });
      el.addEventListener('pointerleave', function () { xTo(0); yTo(0); });
    });

    /* Car cards: gentle tilt */
    $$('.car').forEach(function (card) {
      var rx = gsap.quickTo(card, 'rotationX', { duration: 1.1, ease: 'power3' });
      var ry = gsap.quickTo(card, 'rotationY', { duration: 1.1, ease: 'power3' });
      card.addEventListener('pointermove', function (e) {
        var r = card.getBoundingClientRect();
        var px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
        ry((px - 0.5) * 7); rx((0.5 - py) * 5);
      });
      card.addEventListener('pointerleave', function () { rx(0); ry(0); });
    });

    /* Principles: glow follows pointer */
    $$('.principle').forEach(function (p) {
      p.addEventListener('pointermove', function (e) {
        var r = p.getBoundingClientRect();
        p.style.setProperty('--mx', (e.clientX - r.left) + 'px');
        p.style.setProperty('--my', (e.clientY - r.top) + 'px');
      });
    });

    /* Hero spotlight */
    var hero = $('[data-hero]');
    if (hero) {
      hero.addEventListener('pointermove', function (e) {
        var r = hero.getBoundingClientRect();
        hero.style.setProperty('--sx', (e.clientX - r.left) + 'px');
        hero.style.setProperty('--sy', (e.clientY - r.top) + 'px');
        hero.style.setProperty('--glow', '1');
      });
      hero.addEventListener('pointerleave', function () { hero.style.setProperty('--glow', '0'); });
    }
  }

  /* ------------------------------------------------------------------ */
  /* Text splitting helpers                                             */
  /* ------------------------------------------------------------------ */
  var canSplit = !!w.SplitText;
  function splitLines(el, onSplit) {
    if (!canSplit) return null;
    return SplitText.create(el, {
      type: 'lines', mask: 'lines', linesClass: 'split-line', autoSplit: true,
      onSplit: onSplit
    });
  }

  /* ------------------------------------------------------------------ */
  /* Intro: preloader → hero                                           */
  /* ------------------------------------------------------------------ */
  var heroTitle = $('[data-hero-title]');
  var heroFades = $$('[data-hero-fade]');
  var heroImg = $('.hero__media img');
  var routes = $$('.route');
  var badge = $('.hero__badge');
  var heroSplit = null;

  gsap.set(heroFades, { y: 36, opacity: 0 });
  gsap.set(routes, { '--route': 0, opacity: 0, y: 20 });
  if (badge) gsap.set(badge, { scale: 0, rotation: -120, opacity: 0 });
  if (header) gsap.set(header, { yPercent: -100, opacity: 0 });
  if (heroImg) gsap.set(heroImg, { scale: 1.28 });
  if (heroTitle) gsap.set(heroTitle, { opacity: 0 });

  function playHero() {
    var tl = gsap.timeline({ defaults: { ease: 'expo.out' } });
    if (heroImg) tl.to(heroImg, { scale: 1, duration: 2.6, ease: 'power3.out' }, 0);
    if (heroTitle) {
      gsap.set(heroTitle, { opacity: 1 });
      heroSplit = splitLines(heroTitle, function (self) {
        return gsap.from(self.lines, { yPercent: 112, rotation: 2, duration: 1.5, stagger: 0.11, ease: 'expo.out', delay: heroSplit ? 0 : 0.15 });
      });
    }
    tl.to(heroFades, { y: 0, opacity: 1, duration: 1.3, stagger: 0.1 }, 0.45)
      .to(routes, { opacity: 1, y: 0, duration: 1.1, stagger: 0.1 }, 0.7)
      .to(routes, { '--route': 1, duration: 1.6, stagger: 0.14, ease: 'power3.inOut' }, 0.8);
    if (header) tl.to(header, { yPercent: 0, opacity: 1, duration: 1.2, clearProps: 'transform,opacity' }, 0.3);
    if (badge) tl.to(badge, { scale: 1, rotation: 0, opacity: 1, duration: 1.6, ease: 'elastic.out(1, .6)' }, 0.9);
    return tl;
  }

  function startSite() {
    if (lenis) lenis.start();
    playHero();
    if (location.hash && location.hash.length > 1) {
      var t = $(location.hash);
      if (t) setTimeout(function () { scrollToTarget(t, { duration: 1.6 }); }, 600);
    }
    setTimeout(function () { ScrollTrigger.refresh(); }, 100);
  }

  function runPreloader() {
    var pre = $('.preloader');
    if (!pre || getComputedStyle(pre).display === 'none') { startSite(); return; }
    var logo = $('.preloader__logo', pre), meta = $('.preloader__meta', pre);
    var count = $('[data-count]', pre), bar = $('.preloader__bar span', pre);
    var seen = false;
    try { seen = sessionStorage.getItem('as-intro') === '1'; } catch (e) {}
    var o = { p: 0 };
    var loaded = d.readyState === 'complete';
    if (!loaded) w.addEventListener('load', function () { loaded = true; }, { once: true });
    var t0 = Date.now();

    var tl = gsap.timeline();
    tl.to(logo, { clipPath: 'inset(0 0% 0 0)', duration: seen ? 0.55 : 1.35, ease: 'power3.inOut' }, 0)
      .to(o, { p: 100, duration: seen ? 0.65 : 1.7, ease: 'power2.inOut', onUpdate: function () {
        count.textContent = String(Math.round(o.p)).padStart(2, '0');
        bar.style.transform = 'scaleX(' + (o.p / 100) + ')';
      } }, 0)
      .add(function () { waitThenExit(); });

    function waitThenExit() {
      if (loaded || Date.now() - t0 > 3200) exit();
      else setTimeout(waitThenExit, 80);
    }
    function exit() {
      try { sessionStorage.setItem('as-intro', '1'); } catch (e) {}
      var fontsReady = d.fonts && d.fonts.ready ? d.fonts.ready : Promise.resolve();
      Promise.race([fontsReady, new Promise(function (r) { setTimeout(r, 600); })]).then(function () {
        gsap.timeline({ onComplete: function () { pre.remove(); } })
          .to([logo, meta], { yPercent: -40, opacity: 0, duration: 0.55, ease: 'power3.in', stagger: 0.04 })
          .to(pre, { clipPath: 'inset(0% 0% 100% 0%)', duration: 1, ease: 'expo.inOut' }, '-=0.15')
          .add(startSite, '-=0.7');
      });
    }
  }
  runPreloader();

  /* ------------------------------------------------------------------ */
  /* Scroll-driven motion                                               */
  /* ------------------------------------------------------------------ */

  /* Progress bar */
  var bar = $('.progress');
  if (bar) {
    var setBar = gsap.quickSetter(bar, 'scaleX');
    ScrollTrigger.create({ start: 0, end: 'max', onUpdate: function (s) { setBar(s.progress); } });
  }

  /* Hero parallax */
  if ($('.hero')) {
    gsap.to('.hero__media', { yPercent: 24, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    gsap.to('.hero__inner', { yPercent: -14, opacity: 0.15, ease: 'none', scrollTrigger: { trigger: '.hero', start: '35% top', end: 'bottom top', scrub: true } });
  }

  /* Photo backdrops: slow drift behind the content */
  $$('.section-photo img, .invite__photo img').forEach(function (img) {
    gsap.fromTo(img, { yPercent: -5, scale: 1.12 }, {
      yPercent: 5, scale: 1.12, ease: 'none',
      scrollTrigger: { trigger: img.closest('.invite, .section'), start: 'top bottom', end: 'bottom top', scrub: true }
    });
  });

  /* Rotating badge, boosted by scroll velocity */
  var ringTl = null;
  if (badge) {
    ringTl = gsap.to($('.ring', badge), { rotation: 360, duration: 24, ease: 'none', repeat: -1, transformOrigin: '50% 50%' });
  }

  /* Marquee: endless, reacts to scroll speed & direction */
  var track = $('[data-marquee]');
  if (track) {
    var group = track.firstElementChild;
    track.appendChild(group.cloneNode(true));
    var loop = gsap.to(track, { xPercent: -50, duration: 46, ease: 'none', repeat: -1 });
    loop.totalTime(loop.duration() * 500);
    var skewTo = gsap.quickTo(track, 'skewX', { duration: 0.9, ease: 'power3' });
    var settle = null;
    ScrollTrigger.create({
      start: 0, end: 'max',
      onUpdate: function (self) {
        var v = self.getVelocity();
        var dir = self.direction || 1;
        var boost = 1 + Math.min(Math.abs(v) / 260, 6);
        loop.timeScale(dir * boost);
        if (ringTl) ringTl.timeScale(boost);
        skewTo(gsap.utils.clamp(-8, 8, -v / 320));
        if (settle) settle.kill();
        settle = gsap.to([loop, ringTl].filter(Boolean), { timeScale: dir, duration: 1.2, ease: 'power2.out', delay: 0.08 });
        gsap.delayedCall(0.12, function () { skewTo(0); });
      }
    });
  }

  /* Section divider lines draw in */
  $$('.section + .section').forEach(function (sec) {
    gsap.fromTo(sec, { '--line-x': 0 }, { '--line-x': 1, duration: 1.6, ease: 'power3.inOut', scrollTrigger: { trigger: sec, start: 'top 92%', once: true } });
  });

  /* Headings: masked line reveal */
  $$('[data-split]').forEach(function (el) {
    var s = splitLines(el, function (self) {
      return gsap.from(self.lines, { yPercent: 108, duration: 1.45, stagger: 0.1, ease: 'power4.out', scrollTrigger: { trigger: el, start: 'top 86%', once: true } });
    });
    if (!s) gsap.from(el, { y: 32, opacity: 0, duration: 1.5, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 86%', once: true } });
  });

  /* Simple reveals */
  $$('[data-reveal]').forEach(function (el) {
    gsap.from(el, { y: 36, opacity: 0, duration: 1.5, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 90%', once: true } });
  });
  $$('[data-stagger]').forEach(function (el) {
    gsap.from(el.children, { y: 48, opacity: 0, duration: 1.5, stagger: 0.1, ease: 'power3.out', clearProps: 'transform,opacity', scrollTrigger: { trigger: el, start: 'top 86%', once: true } });
  });

  /* Directions: image clip reveal + inner parallax */
  $$('.dir').forEach(function (dir, i) {
    var img = $('.dir__img', dir);
    gsap.fromTo(img, { clipPath: 'inset(100% 0% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.6, ease: 'expo.inOut', delay: i * 0.12, scrollTrigger: { trigger: dir, start: 'top 85%', once: true } });
    gsap.fromTo($('img', img), { yPercent: -6 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: dir, start: 'top bottom', end: 'bottom top', scrub: true } });
  });

  /* About: statement words light up while scrolling */
  var statement = $('[data-words]');
  if (statement && canSplit) {
    SplitText.create(statement, {
      type: 'words', wordsClass: 'w', autoSplit: true,
      onSplit: function (self) {
        return gsap.fromTo(self.words, { opacity: 0.14 }, { opacity: 1, stagger: 0.08, ease: 'none', scrollTrigger: { trigger: statement, start: 'top 78%', end: 'bottom 42%', scrub: true } });
      }
    });
  }

  /* Counters */
  $$('[data-counter]').forEach(function (el) {
    var end = parseInt(el.dataset.counter, 10) || 0, o = { v: 0 };
    el.textContent = '0';
    ScrollTrigger.create({
      trigger: el, start: 'top 90%', once: true,
      onEnter: function () {
        gsap.to(o, { v: end, duration: end > 9 ? 2.4 : 1.4, ease: 'power3.out', onUpdate: function () { el.textContent = Math.round(o.v); } });
      }
    });
  });

  /* Big 20+ drifts slightly */
  var big = $('.about__big');
  if (big) gsap.fromTo(big, { yPercent: 12 }, { yPercent: -8, ease: 'none', scrollTrigger: { trigger: '.about__grid', start: 'top bottom', end: 'bottom top', scrub: true } });

  /* Cars: first reveal of the visible panel */
  var firstPanel = panelOf(activeTab);
  if (firstPanel) {
    gsap.from($$('.car', firstPanel), {
      y: 70, opacity: 0, clipPath: 'inset(16% 0% 0% 0% round 22px)', duration: 1.55, stagger: 0.11, ease: 'power4.out',
      clearProps: 'clipPath', scrollTrigger: { trigger: firstPanel, start: 'top 85%', once: true }
    });
  }

  /* Process: pinned on desktop, drawn line on mobile */
  var stage = $('[data-process]');
  if (stage) {
    var steps = $$('.step', stage);
    var line = $('.process__line', stage);
    var setActive = function (idx) { steps.forEach(function (s, i) { s.classList.toggle('is-active', i <= idx); }); };
    var mm = gsap.matchMedia();
    mm.add('(min-width: 1024px)', function () {
      stage.classList.add('is-pinned-ready');
      setActive(0);
      ScrollTrigger.create({
        trigger: stage,
        start: function () { return stage.offsetHeight < w.innerHeight - 120 ? 'center center' : 'top top+=' + (headerOffset() + 16); },
        end: function () { return '+=' + Math.round(w.innerHeight * 1.5); },
        pin: true, scrub: 0.8, anticipatePin: 1,
        onUpdate: function (self) {
          var p = self.progress;
          line.style.setProperty('--p', p.toFixed(4));
          setActive(Math.min(steps.length - 1, Math.floor(p * steps.length * 0.999 + 0.12)));
        }
      });
      return function () { stage.classList.remove('is-pinned-ready'); setActive(steps.length); line.style.removeProperty('--p'); };
    });
    mm.add('(max-width: 1023px)', function () {
      setActive(-1);
      gsap.fromTo(line, { '--p': 0 }, { '--p': 1, ease: 'none', scrollTrigger: { trigger: stage.querySelector('.process__track'), start: 'top 70%', end: 'bottom 60%', scrub: true } });
      steps.forEach(function (s, i) {
        ScrollTrigger.create({ trigger: s, start: 'top 72%', onEnter: function () { setActive(i); }, onLeaveBack: function () { setActive(i - 1); } });
      });
      return function () { setActive(steps.length); };
    });
  }

  /* Budget: the sum assembles itself */
  var sum = $('[data-sum]');
  if (sum) {
    var items = $$('.sum__item', sum), ops = $$('.sum__op', sum), total = $('.sum__total', sum);
    gsap.timeline({ scrollTrigger: { trigger: sum, start: 'top 80%', once: true } })
      .from(items, { y: 60, opacity: 0, duration: 1.45, stagger: 0.15, ease: 'power4.out', clearProps: 'transform,opacity' })
      .from(ops, { scale: 0, rotation: -180, opacity: 0, duration: 0.9, stagger: 0.15, ease: 'back.out(2)', clearProps: 'transform,opacity' }, 0.2)
      .add(function () { total && total.classList.add('is-lit'); }, '-=0.4');
  }

  /* Footer logo: wipe in */
  var flogo = $('.footer-logo .logo-mark');
  if (flogo) gsap.fromTo(flogo, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: 2, ease: 'power3.inOut', scrollTrigger: { trigger: flogo, start: 'top 92%', once: true } });

  /* Active nav item */
  ['destinations', 'about', 'cars', 'services', 'process', 'faq', 'request'].forEach(function (id) {
    var sec = d.getElementById(id), link = $('.nav a[href="#' + id + '"]');
    if (!sec || !link) return;
    ScrollTrigger.create({
      trigger: sec, start: 'top 45%', end: 'bottom 45%',
      onToggle: function (s) { if (s.isActive) link.setAttribute('aria-current', 'true'); else link.removeAttribute('aria-current'); }
    });
  });

  w.addEventListener('load', function () { ScrollTrigger.refresh(); });
})();
