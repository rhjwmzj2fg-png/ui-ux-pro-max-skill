/* ==========================================================================
   КИЙ БАР — интерактивное меню
   Строит вкладки и списки позиций из window.KIY_MENU (data/menu.js).
   Вкладки — по паттерну WAI-ARIA Tabs: стрелки, Home/End, Enter.
   ========================================================================== */
(function () {
  'use strict';

  var app = document.querySelector('[data-menu]');
  var data = window.KIY_MENU;
  if (!app || !data || !Array.isArray(data.categories) || !data.categories.length) return;

  var tabsEl = app.querySelector('[data-menu-tabs]');
  var panelsEl = app.querySelector('[data-menu-panels]');
  var notice = app.querySelector('[data-menu-notice]');
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var currency = data.currency || '₽';
  var priceFormat = new Intl.NumberFormat('ru-RU');

  var ICONS = {
    cue: 'i-cue', pizza: 'i-pizza', burger: 'i-burger', snack: 'i-snack', beer: 'i-beer',
    bottle: 'i-bottle', cup: 'i-cup', glass: 'i-glass', hookah: 'i-hookah',
  };

  /* ---------- helpers ---------- */
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  }
  function icon(name, cls) {
    var ns = 'http://www.w3.org/2000/svg';
    var svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('class', 'icon' + (cls ? ' ' + cls : ''));
    svg.setAttribute('aria-hidden', 'true');
    var use = document.createElementNS(ns, 'use');
    use.setAttribute('href', '#' + (ICONS[name] || 'i-ball'));
    svg.appendChild(use);
    return svg;
  }
  function plural(n, one, few, many) {
    var m10 = n % 10, m100 = n % 100;
    if (m10 === 1 && m100 !== 11) return one;
    if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
    return many;
  }
  function slug(id) { return String(id).replace(/[^a-z0-9_-]/gi, ''); }

  /* ---------- уведомление о демо-данных ---------- */
  var hasDemo = data.categories.some(function (c) {
    return (c.items || []).some(function (it) { return it.demo; });
  });
  if (notice) notice.hidden = !hasDemo;

  /* ---------- построение ---------- */
  var indicator = el('span', 'menu__indicator');
  indicator.setAttribute('aria-hidden', 'true');
  tabsEl.appendChild(indicator);

  var tabs = [];
  var panels = [];

  data.categories.forEach(function (cat, index) {
    var id = slug(cat.id || 'cat' + index);
    var items = Array.isArray(cat.items) ? cat.items : [];

    // вкладка
    var tab = el('button', 'menu-tab');
    tab.type = 'button';
    tab.id = 'menu-tab-' + id;
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-controls', 'menu-panel-' + id);
    tab.setAttribute('aria-selected', 'false');
    tab.tabIndex = -1;
    tab.dataset.id = id;
    tab.appendChild(icon(cat.icon));
    tab.appendChild(el('span', null, cat.title));
    if (cat.ageLimit) {
      var age = el('span', 'menu-tab__age', '18+');
      age.setAttribute('aria-label', 'только для гостей старше 18 лет');
      tab.appendChild(age);
    }
    tabsEl.appendChild(tab);
    tabs.push(tab);

    // панель
    var panel = el('div', 'menu-panel');
    panel.id = 'menu-panel-' + id;
    panel.setAttribute('role', 'tabpanel');
    panel.setAttribute('aria-labelledby', tab.id);
    panel.tabIndex = 0;
    panel.hidden = true;

    var info = el('div', 'menu-panel__info');
    info.appendChild(icon(cat.icon, 'menu-panel__icon'));
    info.appendChild(el('h3', 'menu-panel__title', cat.title));
    if (cat.note) info.appendChild(el('p', 'menu-panel__note', cat.note));
    var meta = el('div', 'menu-panel__meta');
    meta.appendChild(el('span', 'chip', items.length + ' ' + plural(items.length, 'позиция', 'позиции', 'позиций')));
    if (cat.ageLimit) meta.appendChild(el('span', 'chip chip--age', '18+'));
    info.appendChild(meta);
    panel.appendChild(info);

    var list = el('ul', 'menu-list');
    items.forEach(function (item, i) {
      var li = el('li', 'menu-item' + (item.image ? ' menu-item--img' : ''));
      li.style.setProperty('--i', String(i + 1));
      if (item.image) {
        var img = el('img', 'menu-item__thumb');
        img.src = item.image;
        img.alt = item.name || '';
        img.loading = 'lazy';
        img.decoding = 'async';
        img.width = 64; img.height = 64;
        li.appendChild(img);
      }
      var main = el('div', 'menu-item__main');
      main.appendChild(el('span', 'menu-item__name', item.name || 'Без названия'));
      var leader = el('span', 'menu-item__leader');
      leader.setAttribute('aria-hidden', 'true');
      main.appendChild(leader);
      var hasPrice = typeof item.price === 'number' && isFinite(item.price);
      var price = el('span', 'menu-item__price' + (hasPrice ? '' : ' menu-item__price--na'),
        hasPrice ? priceFormat.format(item.price) + ' ' + currency : 'Цена уточняется');
      main.appendChild(price);
      li.appendChild(main);

      if (item.unit || item.demo) {
        var sub = el('div', 'menu-item__sub');
        if (item.unit) sub.appendChild(el('span', null, item.unit));
        if (item.demo) {
          var tag = el('span', 'demo-tag', 'пример');
          tag.title = 'Демонстрационная позиция — замените в data/menu.js';
          sub.appendChild(tag);
        }
        li.appendChild(sub);
      }
      if (item.description) li.appendChild(el('p', 'menu-item__desc', item.description));
      list.appendChild(li);
    });
    if (!items.length) {
      var empty = el('li', 'menu-item');
      empty.appendChild(el('p', 'menu-item__desc', 'Позиции этой категории уточняйте у бармена.'));
      list.appendChild(empty);
    }
    panel.appendChild(list);
    panelsEl.appendChild(panel);
    panels.push(panel);
  });

  /* ---------- индикатор активной вкладки ---------- */
  function moveIndicator(tab, instant) {
    if (!tab) return;
    if (instant) indicator.style.transition = 'none';
    indicator.style.width = tab.offsetWidth + 'px';
    indicator.style.height = tab.offsetHeight + 'px';
    indicator.style.transform = 'translate(' + tab.offsetLeft + 'px, ' + tab.offsetTop + 'px)';
    if (instant) {
      indicator.getBoundingClientRect();
      indicator.style.transition = '';
    }
  }

  function scrollTabIntoView(tab, smooth) {
    if (tabsEl.scrollWidth <= tabsEl.clientWidth) return; // вертикальный список на десктопе
    var left = tab.offsetLeft - (tabsEl.clientWidth - tab.offsetWidth) / 2;
    tabsEl.scrollTo({ left: Math.max(0, left), behavior: smooth && !reduceMotion.matches ? 'smooth' : 'auto' });
  }

  /* ---------- переключение ---------- */
  var current = -1;
  var leaveTimer = null;

  function select(index, opts) {
    opts = opts || {};
    if (index < 0 || index >= tabs.length) return;
    if (index === current) { if (opts.focus) tabs[index].focus(); return; }

    var prev = current;
    current = index;

    tabs.forEach(function (t, i) {
      var on = i === index;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
    });
    moveIndicator(tabs[index], opts.instant);
    scrollTabIntoView(tabs[index], !opts.instant);
    if (opts.focus) tabs[index].focus({ preventScroll: true });

    var show = function () {
      panels.forEach(function (p, i) {
        p.classList.remove('is-leaving');
        if (i !== index) p.hidden = true;
      });
      var panel = panels[index];
      panel.hidden = false;
      if (!opts.instant && !reduceMotion.matches) {
        panel.classList.remove('is-entering');
        void panel.offsetWidth; // перезапуск анимации
        panel.classList.add('is-entering');
      }
    };

    window.clearTimeout(leaveTimer);
    if (prev >= 0 && !opts.instant && !reduceMotion.matches && !panels[prev].hidden) {
      panels[prev].classList.add('is-leaving');
      leaveTimer = window.setTimeout(show, 160);
    } else {
      show();
    }

    if (opts.updateHash) {
      try { history.replaceState(null, '', '#menu-' + tabs[index].dataset.id); } catch (e) { /* file:// */ }
    }
  }

  tabs.forEach(function (tab, i) {
    tab.addEventListener('click', function () { select(i, { updateHash: true }); });
    tab.addEventListener('keydown', function (e) {
      var next = null;
      switch (e.key) {
        case 'ArrowRight':
        case 'ArrowDown': next = (i + 1) % tabs.length; break;
        case 'ArrowLeft':
        case 'ArrowUp': next = (i - 1 + tabs.length) % tabs.length; break;
        case 'Home': next = 0; break;
        case 'End': next = tabs.length - 1; break;
        default: return;
      }
      e.preventDefault();
      select(next, { focus: true, updateHash: true });
    });
  });

  panels.forEach(function (p) {
    p.addEventListener('animationend', function (e) {
      if (e.target === p.querySelector('.menu-item:last-child')) p.classList.remove('is-entering');
    });
  });

  /* ---------- стартовая категория: из адреса (#menu-beer) или первая ---------- */
  function indexFromHash() {
    var m = /^#menu-([\w-]+)$/.exec(window.location.hash);
    if (!m) return -1;
    for (var i = 0; i < tabs.length; i++) if (tabs[i].dataset.id === m[1]) return i;
    return -1;
  }
  var start = indexFromHash();
  select(start >= 0 ? start : 0, { instant: true });
  if (start >= 0) {
    window.requestAnimationFrame(function () {
      document.getElementById('menu').scrollIntoView({ behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    });
  }

  // Открытие категории из других блоков (например, «Меню → Бильярд»)
  document.addEventListener('kiy:menu-open', function (e) {
    var id = e.detail && e.detail.id;
    for (var i = 0; i < tabs.length; i++) if (tabs[i].dataset.id === id) { select(i); break; }
  });

  // На десктопе вкладки стоят столбцом — сообщаем об этом вспомогательным технологиям
  var vertical = window.matchMedia('(min-width: 1024px)');
  function syncOrientation() { tabsEl.setAttribute('aria-orientation', vertical.matches ? 'vertical' : 'horizontal'); }
  syncOrientation();
  if (vertical.addEventListener) vertical.addEventListener('change', syncOrientation);

  // Пересчёт индикатора при изменении размеров/загрузке шрифтов
  var raf = null;
  function realign() {
    window.cancelAnimationFrame(raf);
    raf = window.requestAnimationFrame(function () { moveIndicator(tabs[current], true); });
  }
  window.addEventListener('resize', realign);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(realign);
  if ('ResizeObserver' in window) new ResizeObserver(realign).observe(tabsEl);
})();
