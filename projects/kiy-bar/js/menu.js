/* ==========================================================================
   КИЙ БАР — меню бара
   Строит вкладки и списки позиций из window.KIY_MENU (data/menu.js).
   Вкладки — по паттерну WAI-ARIA Tabs: стрелки влево/вправо, Home/End.
   Ссылка вида #menu-drinks или #menu-beer открывает нужную вкладку.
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

  /* ---------- helpers ---------- */
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  }
  function slug(id) { return String(id).replace(/[^a-z0-9_-]/gi, ''); }
  function ageBadge() {
    var a = el('span', 'age', '18+');
    a.setAttribute('aria-hidden', 'true');
    var wrap = document.createDocumentFragment();
    wrap.appendChild(a);
    wrap.appendChild(el('span', 'visually-hidden', ', только для гостей старше 18 лет'));
    return wrap;
  }
  // Разделы категории: groups[] или (если разделов нет) один безымянный раздел из items[]
  function groupsOf(cat) {
    if (Array.isArray(cat.groups) && cat.groups.length) return cat.groups;
    return [{ items: Array.isArray(cat.items) ? cat.items : [] }];
  }

  function buildItem(item) {
    var li = el('li', 'menu-item');
    var main = el('div', 'menu-item__main');
    main.appendChild(el('span', 'menu-item__name', item.name || 'Без названия'));
    var leader = el('span', 'menu-item__leader');
    leader.setAttribute('aria-hidden', 'true');
    main.appendChild(leader);
    var hasPrice = typeof item.price === 'number' && isFinite(item.price);
    main.appendChild(el('span', 'menu-item__price' + (hasPrice ? '' : ' menu-item__price--na'),
      hasPrice ? priceFormat.format(item.price) + ' ' + currency : 'Цена уточняется'));
    li.appendChild(main);

    if (item.description || item.unit) {
      var meta = el('div', 'menu-item__meta');
      if (item.description) meta.appendChild(el('span', 'menu-item__desc', item.description));
      if (item.unit) meta.appendChild(el('span', 'menu-item__unit', item.unit));
      li.appendChild(meta);
    }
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
    tab.appendChild(el('span', null, cat.title));
    if (cat.ageLimit) tab.appendChild(ageBadge());
    tabsEl.appendChild(tab);
    tabs.push(tab);

    // панель
    var panel = el('div', 'menu-panel');
    panel.id = 'menu-panel-' + id;
    panel.setAttribute('role', 'tabpanel');
    panel.setAttribute('aria-labelledby', tab.id);
    panel.tabIndex = 0;
    panel.hidden = true;

    var headEl = el('div', 'menu-panel__head');
    headEl.appendChild(el('h3', 'menu-panel__title', cat.title));
    if (cat.note) headEl.appendChild(el('p', 'menu-panel__note', cat.note));
    panel.appendChild(headEl);

    var body = el('div', 'menu-panel__body');
    groups.forEach(function (g) {
      var items = Array.isArray(g.items) ? g.items : [];
      var section = el('section', 'menu-group');
      if (g.id) section.id = 'menu-group-' + slug(g.id);
      if (g.title) {
        var h = el('h4', 'menu-group__title');
        h.appendChild(el('span', null, g.title));
        if (g.ageLimit) h.appendChild(ageBadge());
        section.appendChild(h);
        section.setAttribute('aria-label', g.title);
      }
      var list = el('ul', 'menu-list');
      items.forEach(function (item) { list.appendChild(buildItem(item)); });
      if (!items.length) {
        var empty = el('li', 'menu-item');
        empty.appendChild(el('p', 'menu-item__meta', 'Позиции этого раздела уточняйте у администратора.'));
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

  /* ---------- переключение ---------- */
  var current = -1;

  function select(index, opts) {
    opts = opts || {};
    if (index < 0 || index >= tabs.length) return;
    if (index === current) { if (opts.focus) tabs[index].focus(); return; }
    current = index;

    tabs.forEach(function (t, i) {
      var on = i === index;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
    });
    panels.forEach(function (p, i) {
      p.hidden = i !== index;
      p.classList.remove('is-entering');
    });
    if (!opts.instant && !reduceMotion.matches) {
      void panels[index].offsetWidth; // перезапуск анимации
      panels[index].classList.add('is-entering');
    }
    moveIndicator(tabs[index], opts.instant);
    if (opts.focus) tabs[index].focus({ preventScroll: true });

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
    p.addEventListener('animationend', function () { p.classList.remove('is-entering'); });
  });

  /* ---------- стартовая вкладка: из адреса (#menu-drinks, #menu-beer) или первая ---------- */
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
  window.addEventListener('hashchange', function () {
    var i = indexFromHash();
    if (i >= 0) select(i, { instant: false });
  });

  tabsEl.setAttribute('aria-orientation', 'horizontal');

  // пересчёт индикатора при изменении размеров и после загрузки шрифта
  var raf = null;
  function realign() {
    window.cancelAnimationFrame(raf);
    raf = window.requestAnimationFrame(function () { moveIndicator(tabs[current], true); });
  }
  window.addEventListener('resize', realign);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(realign);
  if ('ResizeObserver' in window) new ResizeObserver(realign).observe(tabsEl);
})();
