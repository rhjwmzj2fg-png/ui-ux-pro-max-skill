/* ==========================================================================
   КИЙ БАР — стоимость игры
   Строит таблицу тарифов из window.KIY_TARIFFS (data/tariffs.js).

   • Счётчик: при первом появлении таблицы цены «набегают» от 0 до значения
     (IntersectionObserver + requestAnimationFrame, один раз).
   • Перекрёстная подсветка: все элементы одного вида игры связаны
     атрибутом data-game. Наведение (мышь), фокус с клавиатуры или нажатие
     (сенсорный экран) подсвечивает его цены в обеих колонках, остальные
     приглушаются.
   ========================================================================== */
(function () {
  'use strict';

  var root = document.querySelector('[data-tariffs]');
  var data = window.KIY_TARIFFS;
  if (!root || !data || !Array.isArray(data.games) || !Array.isArray(data.columns)) return;

  var table = root.querySelector('[data-tariffs-table]');
  var noteEl = root.querySelector('[data-tariffs-note]');
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var fmt = new Intl.NumberFormat('ru-RU');
  var unit = data.unit || '₽ / час';

  /* ---------- helpers ---------- */
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  }
  function slug(id) { return String(id).replace(/[^a-z0-9_-]/gi, ''); }
  function isPrice(v) { return typeof v === 'number' && isFinite(v) && v >= 0; }

  /* ---------- построение ---------- */
  var cols = data.columns.map(function (c, i) { return { id: slug(c.id || 'col' + i), title: c.title || '', days: c.days || '' }; });
  var counters = [];

  // строка заголовков колонок
  var head = el('div', 'tariffs__row tariffs__row--head');
  head.setAttribute('role', 'row');
  var corner = el('div', 'tariffs__corner');
  corner.setAttribute('role', 'columnheader');
  corner.appendChild(el('span', 'tariffs__col-days', 'Вид игры'));
  head.appendChild(corner);
  cols.forEach(function (c) {
    var h = el('div', 'tariffs__col-head');
    h.setAttribute('role', 'columnheader');
    h.dataset.col = c.id;
    h.appendChild(el('span', 'tariffs__col-title', c.title));
    if (c.days) h.appendChild(el('span', 'tariffs__col-days', c.days));
    head.appendChild(h);
  });
  table.appendChild(head);

  data.games.forEach(function (g, gi) {
    var id = slug(g.id || 'game' + gi);
    var row = el('div', 'tariffs__row');
    row.setAttribute('role', 'row');
    row.dataset.game = id;

    // название вида игры — «карточка», управляющая подсветкой
    var gameCell = el('div', 'tariffs__game');
    gameCell.setAttribute('role', 'rowheader');
    gameCell.dataset.game = id;
    var btn = el('button', 'tariffs__game-btn');
    btn.type = 'button';
    btn.dataset.game = id;
    btn.setAttribute('aria-pressed', 'false');
    if (g.image && g.image.src) {
      var thumb = el('span', 'tariffs__thumb');
      var img = el('img');
      img.src = g.image.src;
      if (g.image.srcset) { img.srcset = g.image.srcset; img.sizes = '(min-width: 768px) 120px, 64px'; }
      if (g.image.fallback) img.setAttribute('data-fallback', g.image.fallback);
      if (g.image.position) img.style.objectPosition = g.image.position;
      img.alt = g.image.alt || '';
      img.width = 240; img.height = 180;
      img.loading = 'lazy';
      img.decoding = 'async';
      thumb.appendChild(img);
      btn.appendChild(thumb);
    }
    var text = el('span', 'tariffs__game-text');
    text.appendChild(el('span', 'tariffs__game-title', g.title || ''));
    if (g.subtitle) text.appendChild(el('span', 'tariffs__game-sub', g.subtitle));
    text.appendChild(el('span', 'visually-hidden', ' — подсветить цены'));
    btn.appendChild(text);
    gameCell.appendChild(btn);
    row.appendChild(gameCell);

    // цены по колонкам
    cols.forEach(function (c) {
      var value = g.prices ? g.prices[c.id] : null;
      var cell = el('div', 'tariffs__cell');
      cell.setAttribute('role', 'cell');
      cell.dataset.game = id;
      cell.dataset.col = c.id;

      if (isPrice(value)) {
        var price = el('p', 'price');
        var finalText = fmt.format(value);
        // для экранного диктора — итоговое значение, без промежуточных чисел счётчика
        price.appendChild(el('span', 'visually-hidden', c.title + ': ' + finalText + ' ' + unit.replace('₽', 'рублей').replace('/', 'в')));
        var num = el('span', 'price__num');
        num.setAttribute('aria-hidden', 'true');
        num.appendChild(el('span', 'price__ghost', finalText)); // держит ширину, чтобы ничего не «прыгало»
        var val = el('span', 'price__val', finalText);
        num.appendChild(val);
        price.appendChild(num);
        var u = el('span', 'price__unit', unit);
        u.setAttribute('aria-hidden', 'true');
        price.appendChild(u);
        cell.appendChild(price);
        counters.push({ el: val, target: value });
      } else {
        var na = el('p', 'price price--na', 'Уточняйте по телефону');
        cell.appendChild(na);
      }
      var bar = el('span', 'tariffs__bar');
      bar.setAttribute('aria-hidden', 'true');
      cell.appendChild(bar);
      row.appendChild(cell);
    });

    table.appendChild(row);
  });

  if (noteEl && data.note) noteEl.textContent = data.note;
  root.classList.add('is-ready');

  /* ==========================================================================
     Счётчик цен
     ========================================================================== */
  var DURATION = 1500;
  var STAGGER = 110;

  function easeOutQuart(t) { return 1 - Math.pow(1 - t, 4); }

  function runCounters() {
    var t0 = null;
    function frame(now) {
      if (t0 === null) t0 = now;
      var done = true;
      counters.forEach(function (c, i) {
        var p = Math.min(1, Math.max(0, (now - t0 - i * STAGGER) / DURATION));
        if (p < 1) done = false;
        // промежуточные значения кратны 5 — цифры сменяются ровно, без «мельтешения»
        var v = p >= 1 ? c.target : Math.round((c.target * easeOutQuart(p)) / 5) * 5;
        var s = fmt.format(v);
        if (c.el.textContent !== s) c.el.textContent = s;
      });
      if (!done) window.requestAnimationFrame(frame);
      else root.classList.add('is-counted');
    }
    window.requestAnimationFrame(frame);
  }

  if (counters.length && 'IntersectionObserver' in window && !reduceMotion.matches) {
    counters.forEach(function (c) { c.el.textContent = '0'; });
    var countObserver = new IntersectionObserver(function (entries) {
      if (entries.some(function (e) { return e.isIntersecting; })) {
        countObserver.disconnect(); // запускаем один раз
        runCounters();
      }
    }, { threshold: 0.35 });
    countObserver.observe(table);
  } else {
    root.classList.add('is-counted');
  }

  /* ==========================================================================
     Перекрёстная подсветка
     ========================================================================== */
  var linked = Array.prototype.slice.call(table.querySelectorAll('.tariffs__game, .tariffs__cell'));
  var buttons = Array.prototype.slice.call(table.querySelectorAll('.tariffs__game-btn'));
  // hover — мышь; focus — клавиатура; pin — нажатие на сенсорном экране или Enter
  var state = { hover: null, focus: null, pin: null };
  var lastPointer = 'mouse';
  var shown = undefined;

  function render() {
    var active = state.hover || state.focus || state.pin || null;
    if (active === shown) return;
    shown = active;
    table.classList.toggle('has-active', !!active);
    linked.forEach(function (node) {
      var on = node.dataset.game === active;
      node.classList.toggle('is-hl', !!active && on);
      node.classList.toggle('is-dim', !!active && !on);
    });
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.game === active ? 'true' : 'false'); });
  }
  function reset() { state.hover = state.focus = state.pin = null; render(); }
  function gameOf(target) {
    var node = target && target.closest ? target.closest('[data-game]') : null;
    return node && table.contains(node) ? node.dataset.game : null;
  }

  // мышь и перо: подсветка следует за курсором
  table.addEventListener('pointerover', function (e) {
    if (e.pointerType === 'touch') return;
    state.hover = gameOf(e.target);
    render();
  });
  table.addEventListener('pointerleave', function (e) {
    if (e.pointerType === 'touch') return;
    state.hover = null;
    render();
  });

  // нажатие: на сенсорном экране переключает подсветку вида игры
  table.addEventListener('pointerdown', function (e) { lastPointer = e.pointerType || 'mouse'; });
  table.addEventListener('click', function (e) {
    var g = gameOf(e.target);
    var keyboard = e.detail === 0; // Enter / пробел на кнопке
    if (lastPointer === 'touch' || keyboard) {
      state.pin = g && state.pin !== g ? g : null;
      if (keyboard) state.focus = null; // повторный Enter действительно снимает выделение
      render();
    }
    lastPointer = 'mouse';
  });

  // клавиатура: фокус на названии подсвечивает цены
  table.addEventListener('focusin', function (e) {
    var b = e.target.closest('.tariffs__game-btn');
    var visible = false;
    try { visible = b && b.matches(':focus-visible'); } catch (err) { visible = !!b; }
    state.focus = visible ? b.dataset.game : null;
    render();
  });
  table.addEventListener('focusout', function (e) {
    if (table.contains(e.relatedTarget)) return;
    state.focus = null;
    state.pin = null;
    render();
  });

  // выделение не «залипает»: касание вне таблицы, Escape, уход секции с экрана, потеря окна
  document.addEventListener('pointerdown', function (e) {
    if (state.pin && !table.contains(e.target)) { state.pin = null; render(); }
  }, { passive: true });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && shown) reset();
  });
  window.addEventListener('blur', reset);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      if (!entries[0].isIntersecting) reset();
    }, { threshold: 0 }).observe(table);
  }
})();
