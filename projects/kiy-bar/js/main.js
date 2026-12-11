/* ==========================================================================
   КИЙ БАР — основная логика страницы
   Шапка, мобильное меню, появление блоков, активный пункт навигации,
   копирование адреса, ленивая карта, панель быстрых действий.
   ========================================================================== */
(function () {
  'use strict';

  var root = document.documentElement;
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

  /* ---------- Hero: старт анимаций после загрузки картинки ---------- */
  function startHero() { root.classList.add('is-loaded'); }
  var heroImg = $('.hero__img');
  if (heroImg && !heroImg.complete) {
    heroImg.addEventListener('load', startHero, { once: true });
    heroImg.addEventListener('error', startHero, { once: true });
    window.setTimeout(startHero, 1200);
  } else {
    window.requestAnimationFrame(startHero);
  }

  /* ---------- Шапка: фон после hero, скрытие при прокрутке вниз ---------- */
  var header = $('[data-header]');
  var hero = $('.hero');
  var lastY = window.scrollY;
  var ticking = false;

  function updateHeader() {
    var y = window.scrollY;
    var heroBottom = hero ? hero.offsetHeight - header.offsetHeight - 40 : 80;
    header.classList.toggle('is-solid', y > heroBottom || root.classList.contains('nav-open'));
    var goingDown = y > lastY;
    var hide = goingDown && y > heroBottom + 200 && !root.classList.contains('nav-open') && !root.classList.contains('is-locked');
    header.classList.toggle('is-hidden', hide);
    lastY = y;
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { window.requestAnimationFrame(updateHeader); ticking = true; }
  }, { passive: true });
  updateHeader();

  // Возвращаем шапку, когда фокус попадает внутрь (клавиатурная навигация)
  header.addEventListener('focusin', function () { header.classList.remove('is-hidden'); });

  /* ---------- Мобильное меню ---------- */
  var burger = $('[data-burger]');
  var mobileNav = $('[data-mobile-nav]');
  var lastFocus = null;

  function openNav() {
    lastFocus = document.activeElement;
    mobileNav.hidden = false;
    // двойной rAF — чтобы сработал transition после снятия hidden
    window.requestAnimationFrame(function () {
      window.requestAnimationFrame(function () { mobileNav.classList.add('is-open'); });
    });
    burger.setAttribute('aria-expanded', 'true');
    burger.setAttribute('aria-label', 'Закрыть меню навигации');
    root.classList.add('nav-open', 'is-locked');
    updateHeader();
    var first = $('a', mobileNav);
    if (first) window.setTimeout(function () { first.focus({ preventScroll: true }); }, 320);
  }

  function closeNav(returnFocus) {
    if (mobileNav.hidden) return;
    mobileNav.classList.remove('is-open');
    burger.setAttribute('aria-expanded', 'false');
    burger.setAttribute('aria-label', 'Открыть меню навигации');
    root.classList.remove('nav-open', 'is-locked');
    updateHeader();
    var done = function () { if (!mobileNav.classList.contains('is-open')) mobileNav.hidden = true; };
    if (reduceMotion.matches) done(); else window.setTimeout(done, 520);
    if (returnFocus !== false && lastFocus) lastFocus.focus({ preventScroll: true });
  }

  if (burger && mobileNav) {
    burger.addEventListener('click', function () {
      burger.getAttribute('aria-expanded') === 'true' ? closeNav() : openNav();
    });
    $$('[data-mobile-close]', mobileNav).forEach(function (el) { el.addEventListener('click', function () { closeNav(); }); });
    $$('[data-mobile-link]', mobileNav).forEach(function (link) {
      link.addEventListener('click', function () { closeNav(false); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && burger.getAttribute('aria-expanded') === 'true') closeNav();
      // удерживаем фокус внутри открытого меню (кнопка-бургер тоже доступна)
      if (e.key === 'Tab' && mobileNav.classList.contains('is-open')) {
        var focusables = [burger].concat($$('a, button', mobileNav));
        var first = focusables[0], last = focusables[focusables.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
    window.matchMedia('(min-width: 1200px)').addEventListener('change', function (e) { if (e.matches) closeNav(false); });
  }

  /* ---------- Появление при прокрутке ---------- */
  var revealEls = $$('[data-reveal]');
  // Ступенчатая задержка для соседних элементов в сетках
  $$('.games, .why__grid, .gallery__grid, .contacts__grid').forEach(function (group) {
    $$('[data-reveal]', group).forEach(function (el, i) { el.style.setProperty('--d', (i % 4) * 0.09 + 's'); });
  });

  if ('IntersectionObserver' in window && !reduceMotion.matches) {
    var revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-in');
          revealObserver.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    revealEls.forEach(function (el) { revealObserver.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ---------- Активный пункт навигации ---------- */
  var navLinks = $$('[data-nav]');
  var mobileLinks = $$('[data-mobile-link]');
  var sectionIds = ['top', 'billiard', 'menu', 'gallery', 'about', 'contacts'];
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

  if ('IntersectionObserver' in window) {
    var visible = {};
    var navObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { visible[e.target.id] = e.isIntersecting ? e.intersectionRatio : 0; });
      // секция «Почему» относится к «О клубе»
      var best = null, bestRatio = 0;
      sectionIds.forEach(function (id) {
        if ((visible[id] || 0) > bestRatio) { best = id; bestRatio = visible[id]; }
      });
      if (best) setActive(best);
    }, { rootMargin: '-35% 0px -55% 0px', threshold: [0, 0.01, 0.5, 1] });
    sections.forEach(function (s) { navObserver.observe(s); });
  }

  /* ---------- Ссылки «открыть категорию меню» ---------- */
  $$('[data-menu-open]').forEach(function (link) {
    link.addEventListener('click', function () {
      var id = link.getAttribute('data-menu-open');
      document.dispatchEvent(new CustomEvent('kiy:menu-open', { detail: { id: id } }));
    });
  });

  /* ---------- Копирование адреса ---------- */
  var toast = $('[data-toast]');
  var toastTimer = null;
  function showToast(text) {
    if (!toast) return;
    toast.textContent = text;
    toast.classList.add('is-visible');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () { toast.classList.remove('is-visible'); }, 2200);
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy') ? resolve() : reject(); } catch (err) { reject(err); }
      document.body.removeChild(ta);
    });
  }

  $$('[data-copy]').forEach(function (btn) {
    var label = $('[data-copy-label]', btn);
    var initial = label ? label.textContent : '';
    btn.addEventListener('click', function () {
      copyText(btn.getAttribute('data-copy')).then(function () {
        if (label) label.textContent = 'Скопировано';
        showToast('Адрес скопирован');
        window.setTimeout(function () { if (label) label.textContent = initial; }, 2000);
      }).catch(function () {
        showToast('Не удалось скопировать — выделите адрес вручную');
      });
    });
  });

  /* ---------- Карта: загружаем, когда секция близко ---------- */
  var mapFrame = $('[data-map]');
  if (mapFrame) {
    var loadMap = function () {
      if (mapFrame.getAttribute('src')) return;
      mapFrame.addEventListener('load', function () { mapFrame.classList.add('is-loaded'); }, { once: true });
      mapFrame.setAttribute('src', mapFrame.getAttribute('data-src'));
    };
    if ('IntersectionObserver' in window) {
      var mapObserver = new IntersectionObserver(function (entries) {
        if (entries.some(function (e) { return e.isIntersecting; })) { loadMap(); mapObserver.disconnect(); }
      }, { rootMargin: '600px 0px' });
      mapObserver.observe(mapFrame);
    } else {
      loadMap();
    }
    // Если карта не загрузилась (нет сети, блокировщик) — понятная подпись
    window.setTimeout(function () {
      if (!mapFrame.classList.contains('is-loaded')) {
        var label = $('.map__label');
        if (label && mapFrame.getAttribute('src')) label.textContent = 'Карта не загрузилась — откройте её в Яндекс Картах';
      }
    }, 12000);
  }

  /* ---------- Быстрые действия на телефоне ---------- */
  var quickbar = $('[data-quickbar]');
  var contacts = document.getElementById('contacts');
  var footer = $('.footer');
  if (quickbar && 'IntersectionObserver' in window) {
    var inView = new Set();
    var heroVisible = true;
    var sync = function () { quickbar.classList.toggle('is-visible', !heroVisible && inView.size === 0); };
    new IntersectionObserver(function (entries) {
      heroVisible = entries[0].isIntersecting; sync();
    }, { threshold: 0.25 }).observe(hero);
    // Скрываем панель у контактов и в подвале: там те же кнопки
    var endObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) inView.add(e.target); else inView.delete(e.target); });
      sync();
    }, { threshold: 0.15 });
    if (contacts) endObserver.observe(contacts);
    if (footer) endObserver.observe(footer);
  }
})();
