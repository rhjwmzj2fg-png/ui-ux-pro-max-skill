/* ==========================================================================
   КИЙ БАР — галерея и полноэкранный просмотр (lightbox)
   • открытие «из миниатюры» (FLIP), плавное закрытие
   • стрелки, Escape, Tab-ловушка фокуса, возврат фокуса
   • свайпы на телефоне (Pointer Events), предзагрузка соседних фото
   Без JS ссылки просто открывают полноразмерное изображение.
   ========================================================================== */
(function () {
  'use strict';

  var grid = document.querySelector('[data-gallery]');
  var lb = document.querySelector('[data-lightbox]');
  if (!grid || !lb) return;

  var links = Array.prototype.slice.call(grid.querySelectorAll('a[href]'));
  if (!links.length) return;

  var img = lb.querySelector('[data-lb-img]');
  var stage = lb.querySelector('[data-lb-stage]');
  var caption = lb.querySelector('[data-lb-caption]');
  var counter = lb.querySelector('[data-lb-count]');
  var btnPrev = lb.querySelector('[data-lb-prev]');
  var btnNext = lb.querySelector('[data-lb-next]');
  var closers = Array.prototype.slice.call(lb.querySelectorAll('[data-lb-close]'));
  var root = document.documentElement;
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  var items = links.map(function (a) {
    var thumb = a.querySelector('img');
    return { caption: a.getAttribute('data-caption') || '', alt: thumb ? thumb.alt : '', link: a, thumb: thumb };
  });

  // Адрес большого фото читаем из ссылки: js/media.js может переключить его на локальную копию
  function hrefOf(it) { return it.link.getAttribute('href'); }
  function useFallback(it) {
    var fb = it.link.getAttribute('data-fallback-href');
    if (!fb || hrefOf(it) === fb) return false;
    it.link.setAttribute('href', fb);
    return true;
  }

  var index = 0;
  var isOpen = false;
  var lastFocus = null;
  var EASE = 'cubic-bezier(.22,1,.36,1)';

  function pad(n) { return (n < 10 ? '0' : '') + n; }

  function preload(i) {
    var it = items[(i + items.length) % items.length];
    if (!it || it.preloaded) return;
    var im = new Image();
    im.decoding = 'async';
    im.onerror = function () { if (useFallback(it)) im.src = hrefOf(it); };
    im.src = hrefOf(it);
    it.preloaded = true;
  }

  function setContent(i) {
    index = (i + items.length) % items.length;
    var it = items[index];
    // пока грузится большое изображение — показываем миниатюру
    img.src = it.thumb ? (it.thumb.currentSrc || it.thumb.src) : hrefOf(it);
    var full = new Image();
    full.decoding = 'async';
    full.onload = function () { if (items[index] === it) img.src = full.src; };
    full.onerror = function () { if (useFallback(it)) full.src = hrefOf(it); };
    full.src = hrefOf(it);
    img.alt = it.alt;
    caption.textContent = it.caption;
    counter.textContent = pad(index + 1) + ' / ' + pad(items.length);
    preload(index + 1);
    preload(index - 1);
  }

  /* ---------- FLIP: из миниатюры в полноэкранный просмотр ---------- */
  function flipFrom(thumbEl, reverse) {
    if (reduceMotion.matches || !thumbEl || !img.animate) return Promise.resolve();
    var from = thumbEl.getBoundingClientRect();
    var to = img.getBoundingClientRect();
    if (!to.width || !to.height || !from.width) return Promise.resolve();
    var dx = from.left + from.width / 2 - (to.left + to.width / 2);
    var dy = from.top + from.height / 2 - (to.top + to.height / 2);
    var s = Math.max(from.width / to.width, from.height / to.height);
    var start = { transform: 'translate(' + dx + 'px,' + dy + 'px) scale(' + s + ')', opacity: 0.6 };
    var end = { transform: 'none', opacity: 1 };
    var anim = img.animate(reverse ? [end, start] : [start, end], {
      duration: reverse ? 320 : 520,
      easing: reverse ? 'cubic-bezier(.4,0,.2,1)' : EASE,
      fill: 'both',
    });
    return anim.finished.catch(function () {}).then(function () { if (!reverse) anim.cancel(); });
  }

  function open(i) {
    lastFocus = document.activeElement;
    setContent(i);
    lb.hidden = false;
    root.classList.add('is-locked');
    isOpen = true;
    var it = items[index];
    var startAnim = function () {
      lb.classList.add('is-open');
      flipFrom(it.thumb);
    };
    if (img.complete && img.naturalWidth) window.requestAnimationFrame(startAnim);
    else { img.addEventListener('load', function h() { img.removeEventListener('load', h); window.requestAnimationFrame(startAnim); }); }
    window.setTimeout(function () { btnNext.focus({ preventScroll: true }); }, 60);
  }

  function close() {
    if (!isOpen) return;
    isOpen = false;
    var it = items[index];
    lb.classList.remove('is-open');
    var thumbVisible = it.thumb && (function () {
      var r = it.thumb.getBoundingClientRect();
      return r.bottom > 0 && r.top < window.innerHeight;
    })();
    var finish = function () {
      lb.hidden = true;
      img.getAnimations && img.getAnimations().forEach(function (a) { a.cancel(); });
      img.style.transform = '';
      img.style.opacity = '';
      root.classList.remove('is-locked');
      if (lastFocus && document.contains(lastFocus)) lastFocus.focus({ preventScroll: true });
      else it.link.focus({ preventScroll: true });
    };
    if (thumbVisible) flipFrom(it.thumb, true).then(finish);
    else if (!reduceMotion.matches && img.animate) {
      img.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'scale(.94)' }], { duration: 260, easing: 'ease-in', fill: 'both' })
        .finished.catch(function () {}).then(finish);
    } else finish();
  }

  /* ---------- листание ---------- */
  function go(dir) {
    if (!isOpen) return;
    var nextIndex = index + dir;
    if (reduceMotion.matches || !img.animate) { setContent(nextIndex); return; }
    img.animate([{ opacity: 1, transform: 'translateX(0)' }, { opacity: 0, transform: 'translateX(' + (-dir * 40) + 'px)' }], { duration: 160, easing: 'ease-in', fill: 'both' })
      .finished.catch(function () {}).then(function () {
        setContent(nextIndex);
        return img.animate([{ opacity: 0, transform: 'translateX(' + (dir * 40) + 'px)' }, { opacity: 1, transform: 'none' }], { duration: 320, easing: EASE, fill: 'both' }).finished;
      }).catch(function () {}).then(function () {
        img.getAnimations().forEach(function (a) { a.cancel(); });
      });
  }

  links.forEach(function (a, i) {
    a.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return; // открыть в новой вкладке — как обычно
      e.preventDefault();
      open(i);
    });
  });
  btnPrev.addEventListener('click', function () { go(-1); });
  btnNext.addEventListener('click', function () { go(1); });
  closers.forEach(function (c) { c.addEventListener('click', close); });

  // Клик по пустому месту вокруг фото закрывает просмотр
  lb.querySelector('.lightbox__figure').addEventListener('click', function (e) {
    if (e.target === e.currentTarget) close();
  });
  stage.addEventListener('click', function (e) {
    if (e.target === stage && !swipe.moved) close();
  });

  document.addEventListener('keydown', function (e) {
    if (!isOpen) return;
    if (e.key === 'Escape') { e.preventDefault(); close(); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
    else if (e.key === 'Tab') {
      var f = [btnPrev, btnNext, closers[closers.length - 1]].filter(Boolean);
      var pos = f.indexOf(document.activeElement);
      e.preventDefault();
      var next = e.shiftKey ? (pos <= 0 ? f.length - 1 : pos - 1) : (pos + 1) % f.length;
      f[next].focus();
    }
  });

  /* ---------- свайпы ---------- */
  var swipe = { id: null, x: 0, y: 0, dx: 0, moved: false, t: 0 };

  stage.addEventListener('pointerdown', function (e) {
    if (!isOpen || (e.pointerType === 'mouse' && e.button !== 0)) return;
    swipe.id = e.pointerId;
    swipe.x = e.clientX;
    swipe.y = e.clientY;
    swipe.dx = 0;
    swipe.moved = false;
    swipe.t = Date.now();
  });
  stage.addEventListener('pointermove', function (e) {
    if (swipe.id !== e.pointerId) return;
    var dx = e.clientX - swipe.x, dy = e.clientY - swipe.y;
    if (!swipe.moved && Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(dy)) {
      swipe.moved = true;
      try { stage.setPointerCapture(e.pointerId); } catch (err) { /* noop */ }
    }
    if (swipe.moved) {
      swipe.dx = dx;
      img.style.transform = 'translateX(' + dx + 'px) rotate(' + dx / 60 + 'deg)';
      img.style.opacity = String(Math.max(0.4, 1 - Math.abs(dx) / 600));
    }
  });
  function endSwipe(e) {
    if (swipe.id !== e.pointerId) return;
    swipe.id = null;
    if (!swipe.moved) return;
    var fast = Math.abs(swipe.dx) / Math.max(1, Date.now() - swipe.t) > 0.45;
    var dir = swipe.dx < 0 ? 1 : -1;
    img.style.transform = '';
    img.style.opacity = '';
    if (Math.abs(swipe.dx) > 70 || fast) go(dir);
    window.setTimeout(function () { swipe.moved = false; }, 0);
  }
  stage.addEventListener('pointerup', endSwipe);
  stage.addEventListener('pointercancel', endSwipe);
})();
