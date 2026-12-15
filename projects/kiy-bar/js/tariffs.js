/* ==========================================================================
   КИЙ БАР — стоимость игры
   Строит таблицу тарифов из window.KIY_TARIFFS (data/tariffs.js).

   • Счётчик: при первом появлении таблицы цены «набегают» от 0 до значения
     (IntersectionObserver + requestAnimationFrame, один раз).
   • Перекрёстная подсветка: ячейки связаны атрибутами data-game (вид игры)
     и data-col (будни / выходные). Наведение на цену подсвечивает её строку
     и колонку, наведение на вид игры — обе его цены. На сенсорном экране
     то же делает нажатие, с клавиатуры — фокус на названии вида игры.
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
  var SVG = 'http://www.w3.org/2000/svg';

  /* ---------- helpers ---------- */
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  }
  function svgEl(tag, attrs) {
    var node = document.createElementNS(SVG, tag);
    Object.keys(attrs || {}).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    return node;
  }
  function slug(id) { return String(id).replace(/[^a-z0-9_-]/gi, ''); }
  function isPrice(v) { return typeof v === 'number' && isFinite(v) && v >= 0; }

  /* Схема шаров у названия: «пирамидка» из трёх шаров.
     white — белые шары русского бильярда (контур),
     color — пул: сплошные и полосатый шар. */
  function balls(kind) {
    var svg = svgEl('svg', { class: 'tariffs__balls', viewBox: '0 0 30 30', 'aria-hidden': 'true', focusable: 'false' });
    var r = 6.5;
    var pts = [[8.5, 15], [19.76, 8.5], [19.76, 21.5]];
    pts.forEach(function (p, i) {
      var x = p[0];
      var y = p[1];
      var c = svgEl('circle', { cx: x, cy: y, r: r });
      if (kind === 'color' && i !== 1) c.setAttribute('class', 'solid');
      svg.appendChild(c);
      if (kind === 'color' && i === 1) {
        // полоса полосатого шара — сегмент круга между двумя хордами
        var h = 2.6;
        var w = Math.sqrt(r * r - h * h);
        var d = 'M' + (x - w) + ' ' + (y - h) + 'H' + (x + w) +
          'A' + r + ' ' + r + ' 0 0 1 ' + (x + w) + ' ' + (y + h) +
          'H' + (x - w) +
          'A' + r + ' ' + r + ' 0 0 1 ' + (x - w) + ' ' + (y - h) + 'Z';
        svg.appendChild(svgEl('path', { class: 'band', d: d }));
      }
    });
    return svg;
  }

  /* ---------- построение ---------- */
  var cols = data.columns.map(function (c, i) {
    return { id: slug(c.id || 'col' + i), title: c.title || '', days: c.days || '' };
  });
  var counters = [];

  // строка заголовков колонок
  var head = el('div', 'tariffs__row tariffs__row--head');
  head.setAttribute('role', 'row');
  var corner = el('div', 'tariffs__corner', 'Вид игры');
  corner.setAttribute('role', 'columnheader');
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

    // название вида игры — кнопка, управляющая подсветкой
    var gameCell = el('div', 'tariffs__game');
    gameCell.setAttribute('role', 'rowheader');
    gameCell.dataset.game = id;
    var btn = el('button', 'tariffs__game-btn');
    btn.type = 'button';
    btn.dataset.game = id;
    btn.setAttribute('aria-pressed', 'false');
    btn.appendChild(balls(g.balls));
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
        cell.appendChild(el('p', 'price price--na', 'Уточняйте по телефону'));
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
  var DURATION = 1400;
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
        // промежуточные значения кратны 5 — цифры сменяются ровно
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
  var cells = Array.prototype.slice.call(table.querySelectorAll('.tariffs__cell'));
  var gameHeads = Array.prototype.slice.call(table.querySelectorAll('.tariffs__game'));
  var colHeads = Array.prototype.slice.call(table.querySelectorAll('.tariffs__col-head'));
  var buttons = Array.prototype.slice.call(table.querySelectorAll('.tariffs__game-btn'));

  // hover — мышь; focus — клавиатура; pin — нажатие на сенсорном экране или Enter
  var NONE = { game: null, col: null };
  var state = { hover: NONE, focus: NONE, pin: NONE };
  var lastPointer = 'mouse';
  var shownKey = '';

  function isSet(t) { return !!(t.game || t.col); }
  function same(a, b) { return a.game === b.game && a.col === b.col; }
  function targetOf(node) {
    var hit = node && node.closest ? node.closest('[data-game], [data-col]') : null;
    if (!hit || !table.contains(hit)) return NONE;
    return { game: hit.dataset.game || null, col: hit.dataset.col || null };
  }

  function render() {
    var a = isSet(state.hover) ? state.hover : isSet(state.focus) ? state.focus : state.pin;
    var key = (a.game || '') + '|' + (a.col || '');
    if (key === shownKey) return;
    shownKey = key;
    var any = isSet(a);
    table.classList.toggle('has-active', any);

    cells.forEach(function (c) {
      var g = c.dataset.game;
      var col = c.dataset.col;
      var hl = any && (!a.game || a.game === g) && (!a.col || a.col === col);
      var inRow = any && !hl && a.game && a.col && a.game === g;
      var inCol = any && !hl && a.game && a.col && a.col === col;
      c.classList.toggle('is-hl', hl);
      c.classList.toggle('is-row', !!(inRow || inCol));
      c.classList.toggle('is-dim', any && !hl && !inRow && !inCol);
    });
    gameHeads.forEach(function (h) { h.classList.toggle('is-hl', any && a.game === h.dataset.game); });
    colHeads.forEach(function (h) { h.classList.toggle('is-hl', any && a.col === h.dataset.col); });

    var pressed = isSet(state.pin) ? state.pin.game : isSet(state.focus) ? state.focus.game : null;
    buttons.forEach(function (b) {
      b.setAttribute('aria-pressed', pressed && b.dataset.game === pressed && !state.pin.col ? 'true' : 'false');
    });
  }
  function reset() { state.hover = state.focus = state.pin = NONE; render(); }

  // мышь и перо: подсветка следует за курсором
  table.addEventListener('pointerover', function (e) {
    if (e.pointerType === 'touch') return;
    state.hover = targetOf(e.target);
    render();
  });
  table.addEventListener('pointerleave', function (e) {
    if (e.pointerType === 'touch') return;
    state.hover = NONE;
    render();
  });

  // нажатие на сенсорном экране (и Enter/пробел на кнопке) закрепляет подсветку
  table.addEventListener('pointerdown', function (e) { lastPointer = e.pointerType || 'mouse'; });
  table.addEventListener('click', function (e) {
    var t = targetOf(e.target);
    var keyboard = e.detail === 0;
    if (lastPointer === 'touch' || keyboard) {
      state.pin = isSet(t) && !same(state.pin, t) ? t : NONE;
      if (keyboard) state.focus = NONE; // повторный Enter действительно снимает выделение
      render();
    }
    lastPointer = 'mouse';
  });

  // клавиатура: фокус на названии вида игры подсвечивает его цены
  table.addEventListener('focusin', function (e) {
    var b = e.target.closest('.tariffs__game-btn');
    var visible = false;
    try { visible = !!b && b.matches(':focus-visible'); } catch (err) { visible = !!b; }
    state.focus = visible ? { game: b.dataset.game, col: null } : NONE;
    render();
  });
  table.addEventListener('focusout', function (e) {
    if (table.contains(e.relatedTarget)) return;
    state.focus = NONE;
    state.pin = NONE;
    render();
  });

  // выделение не «залипает»: касание вне таблицы, Escape, уход с экрана, потеря окна
  document.addEventListener('pointerdown', function (e) {
    if (isSet(state.pin) && !table.contains(e.target)) { state.pin = NONE; render(); }
  }, { passive: true });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && shownKey !== '|') reset();
  });
  window.addEventListener('blur', reset);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      if (!entries[0].isIntersecting) reset();
    }, { threshold: 0 }).observe(table);
  }

  shownKey = '|';
})();
