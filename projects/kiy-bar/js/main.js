/* ==========================================================================
   КИЙ БАР — основная логика страницы
   Часы на первом экране, мобильное меню, активный пункт навигации,
   появление блоков, копирование адреса, ленивая карта,
   панель быстрых действий на телефоне, год в подвале.
   ========================================================================== */
(function () {
  'use strict';

  var root = document.documentElement;
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

  /* ---------- Часы: время в Санкт-Петербурге (клуб открыт всегда) ---------- */
  var clock = $('[data-clock]');
  var clockTime = $('[data-clock-time]');
  if (clock && clockTime && window.Intl && Intl.DateTimeFormat) {
    var fmt;
    try {
      fmt = new Intl.DateTimeFormat('ru-RU', { timeZone: 'Europe/Moscow', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' });
    } catch (e) { fmt = null; }
    if (fmt) {
      var tick = function () {
        var now = new Date();
        var text = fmt.format(now);
        if (clockTime.textContent !== text) {
          clockTime.textContent = text;
          clockTime.setAttribute('datetime', text);
        }
        // следующее обновление — в начале следующей минуты
        window.setTimeout(tick, 60000 - (now.getSeconds() * 1000 + now.getMilliseconds()) + 50);
      };
      tick();
      clock.hidden = false;
    }
  }

  /* ---------- Мобильное меню ---------- */
  var burger = $('[data-burger]');
  var mobileNav = $('[data-mobile-nav]');
  var lastFocus = null;

  function openNav() {
    lastFocus = document.activeElement;
    mobileNav.hidden = false;
    window.requestAnimationFrame(function () {
      window.requestAnimationFrame(function () { mobileNav.classList.add('is-open'); });
    });
    burger.setAttribute('aria-expanded', 'true');
    burger.setAttribute('aria-label', 'Закрыть меню навигации');
    root.classList.add('is-locked');
    var first = $('a', mobileNav);
    if (first) window.setTimeout(function () { first.focus({ preventScroll: true }); }, 60);
  }

  function closeNav(returnFocus) {
    if (!mobileNav || mobileNav.hidden) return;
    mobileNav.classList.remove('is-open');
    burger.setAttribute('aria-expanded', 'false');
    burger.setAttribute('aria-label', 'Открыть меню навигации');
    root.classList.remove('is-locked');
    var done = function () { if (!mobileNav.classList.contains('is-open')) mobileNav.hidden = true; };
    if (reduceMotion.matches) done(); else window.setTimeout(done, 220);
    if (returnFocus !== false && lastFocus) lastFocus.focus({ preventScroll: true });
  }

  if (burger && mobileNav) {
    burger.addEventListener('click', function () {
      if (burger.getAttribute('aria-expanded') === 'true') closeNav(); else openNav();
    });
    $$('a', mobileNav).forEach(function (link) {
      link.addEventListener('click', function () { closeNav(false); });
    });
    document.addEventListener('keydown', function (e) {
      if (burger.getAttribute('aria-expanded') !== 'true') return;
      if (e.key === 'Escape') { closeNav(); return; }
      // фокус остаётся внутри открытого меню (кнопка закрытия тоже в цикле)
      if (e.key === 'Tab') {
        var items = [burger].concat($$('a, button', mobileNav));
        var first = items[0];
        var last = items[items.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
    var wide = window.matchMedia('(min-width: 960px)');
    var onWide = function (e) { if (e.matches) closeNav(false); };
    if (wide.addEventListener) wide.addEventListener('change', onWide); else if (wide.addListener) wide.addListener(onWide);
  }

  /* ---------- Активный пункт навигации ---------- */
  var navLinks = $$('[data-nav]');
  var mobileLinks = $$('[data-mobile-link]');
  var sectionIds = ['top', 'billiard', 'menu', 'about', 'contacts'];
  var sections = sectionIds.map(function (id) { return document.getElementById(id); }).filter(Boolean);

  function setActive(id) {
    navLinks.forEach(function (a) {
      var on = a.getAttribute('data-nav') === id;
      a.classList.toggle('is-active', on);
      if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
    });
    mobileLinks.forEach(function (a) {
      if (a.getAttribute('href') === '#' + id) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
    });
  }

  if ('IntersectionObserver' in window && sections.length) {
    var ratios = {};
    var navObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { ratios[e.target.id] = e.isIntersecting ? e.intersectionRatio : 0; });
      var best = null;
      var bestRatio = 0;
      sectionIds.forEach(function (id) {
        if ((ratios[id] || 0) > bestRatio) { best = id; bestRatio = ratios[id]; }
      });
      if (best) setActive(best);
    }, { rootMargin: '-35% 0px -55% 0px', threshold: [0, 0.01, 0.5, 1] });
    sections.forEach(function (s) { navObserver.observe(s); });
  }

  /* ---------- Появление блоков при прокрутке ---------- */
  var revealEls = $$('[data-reveal]');
  $$('.about, .contacts').forEach(function (group) {
    $$('[data-reveal]', group).forEach(function (el, i) { el.style.setProperty('--d', (i * 0.08) + 's'); });
  });
  if ('IntersectionObserver' in window && !reduceMotion.matches) {
    var revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-in');
          revealObserver.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 });
    revealEls.forEach(function (el) { revealObserver.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ---------- Уведомление ---------- */
  var toast = $('[data-toast]');
  var toastTimer = null;
  function showToast(text) {
    if (!toast) return;
    toast.textContent = text;
    toast.classList.add('is-visible');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () { toast.classList.remove('is-visible'); }, 2400);
  }

  /* ---------- Копирование адреса ---------- */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '0';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { if (document.execCommand('copy')) resolve(); else reject(new Error('copy')); } catch (err) { reject(err); }
      document.body.removeChild(ta);
    });
  }

  $$('[data-copy]').forEach(function (btn) {
    var label = $('[data-copy-label]', btn);
    var initial = label ? label.textContent : '';
    var resetTimer = null;
    btn.addEventListener('click', function () {
      copyText(btn.getAttribute('data-copy')).then(function () {
        if (label) label.textContent = 'Скопировано';
        btn.classList.add('is-done');
        showToast('Адрес скопирован');
        window.clearTimeout(resetTimer);
        resetTimer = window.setTimeout(function () {
          if (label) label.textContent = initial;
          btn.classList.remove('is-done');
        }, 2000);
      }).catch(function () {
        showToast('Не удалось скопировать — выделите адрес вручную');
      });
    });
  });

  /* ---------- Карта: загружается, когда секция рядом ---------- */
  var mapFrame = $('[data-map]');
  if (mapFrame) {
    var mapLabel = $('[data-map-label]');
    var loadMap = function () {
      if (mapFrame.getAttribute('src')) return;
      mapFrame.addEventListener('load', function () { mapFrame.classList.add('is-loaded'); }, { once: true });
      mapFrame.setAttribute('src', mapFrame.getAttribute('data-src'));
      // нет сети или карту заблокировали — подсказываем открыть её отдельно
      window.setTimeout(function () {
        if (!mapFrame.classList.contains('is-loaded') && mapLabel) {
          mapLabel.textContent = 'Карта не загрузилась — откройте её в Яндекс Картах';
        }
      }, 12000);
    };
    if ('IntersectionObserver' in window) {
      var mapObserver = new IntersectionObserver(function (entries) {
        if (entries.some(function (e) { return e.isIntersecting; })) { loadMap(); mapObserver.disconnect(); }
      }, { rootMargin: '600px 0px' });
      mapObserver.observe(mapFrame);
    } else {
      loadMap();
    }
  }

  /* ---------- Быстрые действия на телефоне ---------- */
  var quickbar = $('[data-quickbar]');
  var hero = document.getElementById('top');
  var contacts = document.getElementById('contacts');
  var footer = $('.footer');
  if (quickbar && hero && 'IntersectionObserver' in window) {
    var heroVisible = true;
    var endVisible = new Set();
    var sync = function () {
      var show = !heroVisible && endVisible.size === 0;
      quickbar.classList.toggle('is-visible', show);
      quickbar.setAttribute('aria-hidden', show ? 'false' : 'true');
    };
    new IntersectionObserver(function (entries) {
      heroVisible = entries[0].isIntersecting;
      sync();
    }, { threshold: 0.2 }).observe(hero);
    // у контактов и в подвале те же кнопки — панель прячется
    var endObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) endVisible.add(e.target); else endVisible.delete(e.target); });
      sync();
    }, { threshold: 0.1 });
    if (contacts) endObserver.observe(contacts);
    if (footer) endObserver.observe(footer);
    sync();
  }

  /* ---------- Год в подвале ---------- */
  var year = $('[data-year]');
  if (year) year.textContent = String(new Date().getFullYear());
})();
