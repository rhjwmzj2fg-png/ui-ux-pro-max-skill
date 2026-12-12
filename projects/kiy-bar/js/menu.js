/* ==========================================================================
   КИЙ БАР — интерактивное меню
   Строит вкладки и списки позиций из window.KIY_MENU (data/menu.js).
   Вкладки — по паттерну WAI-ARIA Tabs: стрелки, Home/End, Enter.
   Внутри вкладки позиции могут быть разбиты на разделы (groups).
   ========================================================================== */
(function () {
  'use strict';

  var app = document.querySelector('[data-menu]');
  var data = window.KIY_MENU;
  if (!app || !data || !Array.isArray(data.categories) || !data.categories.length) return;

  var tabsEl = app.querySelector('[data-menu-tabs]');
  var panelsEl = app.querySelector('[data-menu-panels]');
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var currency = data.currency || '₽';
  var priceFormat = new Intl.NumberFormat('ru-RU');

  var ICONS = {
    pizza: 'i-pizza', burger: 'i-burger', snack: 'i-snack', beer: 'i-beer',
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

  // Разделы категории: groups[] или (если разделов нет) один безымянный раздел из items[]
  function groupsOf(cat) {
    if (Array.isArray(cat.groups) && cat.groups.length) return cat.groups;
    return [{ items: Array.isArray(cat.items) ? cat.items : [] }];
  }

  function buildItem(item, n) {
    var li = el('li', 'menu-item' + (item.image ? ' menu-item--img' : ''));
    li.style.setProperty('--i', String(n));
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
    main.appendChild(el('span', 'menu-item__price' + (hasPrice ? '' : ' menu-item__price--na'),
      hasPrice ? priceFormat.format(item.price) + '\u00a0' + currency : 'Цена уточняется'));
    li.appendChild(main);
    if (item.unit) {
      var sub = el('div', 'menu-item__sub');
      sub.appendChild(el('span', null, item.unit));
      li.appendChild(sub);
    }
    if (item.description) li.appendChild(el('p', 'menu-item__desc', item.description));
    return li;
  }

  /* ---------- построение ---------- */
  var indicator = el('span', 'menu__indicator');
  indicator.setAttribute('aria-hidden', 'true');
  tabsEl.appendChild(indicator);

  var tabs = [];
  var panels = [];

  data.categories.forEach(function (cat, index) {
    var id = slug(cat.id || 'cat' + index);
    var groups = groupsOf(cat);
    var total = groups.reduce(function (sum, g) { return sum + (Array.isArray(g.items) ? g.items.length : 0); }, 0);

    // вкладка
    var tab = el('button', 'menu-tab');
    tab.type = 'button';
    tab.id = 'menu-tab-' + id;
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-controls', 'menu-panel-' + id);
    tab.setAttribute('aria-selected', 'false');
    tab.tabIndex = -1;
    tab.dataset.id = id;
    tab.dataset.aliases = groups.map(function (g) { return g.id ? slug(g.id) : ''; }).join(' ');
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
    meta.appendChild(el('span', 'chip', total + ' ' + plural(total, 'позиция', 'позиции', 'позиций')));
    if (cat.ageLimit) meta.appendChild(el('span', 'chip chip--age', '18+'));
    info.appendChild(meta);
    panel.appendChild(info);

    var body = el('div', 'menu-panel__body');
    var n = 0;
    groups.forEach(function (g) {
      var items = Array.isArray(g.items) ? g.items : [];
      var section = el('section', 'menu-group');
      if (g.id) section.id = 'menu-group-' + slug(g.id);
      if (g.title) {
        var h = el('h4', 'menu-group__title');
        h.style.setProperty('--i', String(++n));
        if (g.icon) h.appendChild(icon(g.icon, 'menu-group__icon'));
        h.appendChild(el('span', null, g.title));
        if (g.ageLimit) {
          var a = el('span', 'menu-tab__age menu-group__age', '18+');
          a.setAttribute('aria-label', 'только для гостей старше 18 лет');
          h.appendChild(a);
        }
        section.appendChild(h);
      }
      var list = el('ul', 'menu-list');
      items.forEach(function (item) { list.appendChild(buildItem(item, ++n)); });
      if (!items.length) {
        var empty = el('li', 'menu-item');
        empty.appendChild(el('p', 'menu-item__desc', 'Позиции этого раздела уточняйте у администратора.'));
        list.appendChild(empty);
      }
      section.appendChild(list);
      body.appendChild(section);
    });
    panel.appendChild(body);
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
    if (tabsEl.scrollWidth <= tabsEl.clientWidth) return; // все вкладки и так видны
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
        case 'ArrowRight': next = (i + 1) % tabs.length; break;
        case 'ArrowLeft': next = (i - 1 + tabs.length) % tabs.length; break;
        case 'Home': next = 0; break;
        case 'End': next = tabs.length - 1; break;
        default: return;
      }
      e.preventDefault();
      select(next, { focus: true, updateHash: true });
    });
  });

  panels.forEach(function (p) {
    var all = p.querySelectorAll('.menu-item');
    var lastItem = all[all.length - 1];
    p.addEventListener('animationend', function (e) {
      if (e.target === lastItem) p.classList.remove('is-entering');
    });
  });

  /* ---------- стартовая категория: из адреса (#menu-drinks, #menu-beer) или первая ---------- */
  function indexFromHash() {
    var m = /^#menu-([\w-]+)$/.exec(window.location.hash);
    if (!m) return -1;
    for (var i = 0; i < tabs.length; i++) {
      if (tabs[i].dataset.id === m[1] || (' ' + tabs[i].dataset.aliases + ' ').indexOf(' ' + m[1] + ' ') !== -1) return i;
    }
    return -1;
  }
  var start = indexFromHash();
  select(start >= 0 ? start : 0, { instant: true });
  if (start >= 0) {
    window.requestAnimationFrame(function () {
      document.getElementById('menu').scrollIntoView({ behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    });
  }

  tabsEl.setAttribute('aria-orientation', 'horizontal');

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
