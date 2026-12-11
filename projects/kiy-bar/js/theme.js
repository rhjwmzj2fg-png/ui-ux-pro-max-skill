/* ==========================================================================
   КИЙ БАР — тема (светлая / тёмная)
   Подключается в <head> без defer: тема применяется до первой отрисовки.
   Порядок выбора: сохранённый выбор → системная настройка → тёмная.
   ========================================================================== */
(function () {
  'use strict';

  var STORAGE_KEY = 'kiy-theme';
  var root = document.documentElement;
  var media = window.matchMedia ? window.matchMedia('(prefers-color-scheme: light)') : null;

  function stored() {
    try { return localStorage.getItem(STORAGE_KEY); } catch (e) { return null; }
  }
  function store(value) {
    try { localStorage.setItem(STORAGE_KEY, value); } catch (e) { /* приватный режим — не критично */ }
  }
  function preferred() {
    var saved = stored();
    if (saved === 'light' || saved === 'dark') return saved;
    return media && media.matches ? 'light' : 'dark';
  }

  function apply(theme) {
    root.setAttribute('data-theme', theme);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', theme === 'light' ? '#F4F3F0' : '#171819');
    var buttons = document.querySelectorAll('[data-theme-toggle]');
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].setAttribute('aria-label', theme === 'light' ? 'Включить тёмную тему' : 'Включить светлую тему');
      buttons[i].setAttribute('aria-pressed', theme === 'light' ? 'true' : 'false');
    }
  }

  // Сразу — до отрисовки
  root.classList.add('js');
  apply(preferred());
  // Страховка: если основной скрипт не загрузится, контент всё равно появится
  window.setTimeout(function () { root.classList.add('is-loaded'); }, 2500);

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function toggle(event) {
    var next = root.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
    store(next);

    // Круговое раскрытие от кнопки (View Transitions API)
    if (document.startViewTransition && !reduceMotion) {
      var btn = event.currentTarget.getBoundingClientRect();
      var x = btn.left + btn.width / 2;
      var y = btn.top + btn.height / 2;
      var r = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));
      var transition = document.startViewTransition(function () { apply(next); });
      transition.ready.then(function () {
        root.animate(
          { clipPath: ['circle(0px at ' + x + 'px ' + y + 'px)', 'circle(' + r + 'px at ' + x + 'px ' + y + 'px)'] },
          { duration: 650, easing: 'cubic-bezier(.65,0,.35,1)', pseudoElement: '::view-transition-new(root)' }
        );
      }).catch(function () { /* переход прерван — тема уже применена */ });
      return;
    }

    // Fallback: плавная перекраска
    root.classList.add('theme-transition');
    apply(next);
    window.setTimeout(function () { root.classList.remove('theme-transition'); }, 550);
  }

  document.addEventListener('DOMContentLoaded', function () {
    apply(root.getAttribute('data-theme'));
    var buttons = document.querySelectorAll('[data-theme-toggle]');
    for (var i = 0; i < buttons.length; i++) buttons[i].addEventListener('click', toggle);
  });

  // Если пользователь не выбирал тему вручную — следуем за системой
  if (media && media.addEventListener) {
    media.addEventListener('change', function (e) {
      if (!stored()) apply(e.matches ? 'light' : 'dark');
    });
  }
})();
