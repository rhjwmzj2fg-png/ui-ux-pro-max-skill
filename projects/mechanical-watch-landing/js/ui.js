// DOM side: preloader, line-by-line text reveal, HUD, menu, search, fullscreen, toast, stopwatch.
import { SECTIONS, SEARCH } from './config.js';

const $ = (id) => document.getElementById(id);
const pad2 = (n) => String(n).padStart(2, '0');

// ---------- preloader ----------
// A dial: the minute hand makes one turn from 0 to 100 %, the hour hand moves on by an hour, and the
// minute track lights up behind the minute hand.
export function preloader() {
  const root = $('preloader'), hm = $('pre-m'), hh = $('pre-h'), ticks = $('pre-ticks'), pct = $('pre-pct'), cap = $('pre-cap');
  const NS = 'http://www.w3.org/2000/svg';
  const marks = [];
  for (let k = 0; k < 60; k++) {
    const major = k % 5 === 0, l = document.createElementNS(NS, 'line');
    l.setAttribute('x1', '60'); l.setAttribute('x2', '60');
    l.setAttribute('y1', major ? '7.5' : '9'); l.setAttribute('y2', major ? '15' : '12.5');
    l.setAttribute('transform', `rotate(${k * 6} 60 60)`);
    l.setAttribute('class', major ? 'tk tk-major' : 'tk');
    ticks.appendChild(l); marks.push(l);
  }
  let shown = 0, target = 0, raf = 0, lit = 0, last = 0, arrived = null;
  const paint = () => {
    hm.setAttribute('transform', `rotate(${(shown * 360).toFixed(2)} 60 60)`);
    hh.setAttribute('transform', `rotate(${(shown * 30).toFixed(2)} 60 60)`);
    const n = Math.min(60, Math.floor(shown * 60 + 1e-3));
    while (lit < n) marks[lit++].classList.add('on');
    const v = Math.round(shown * 100);
    pct.textContent = `${v}%`;
    root.setAttribute('aria-valuenow', String(v));
  };
  const draw = (now) => {
    const dt = last ? Math.min(0.1, (now - last) / 1000) : 1 / 60; last = now;
    shown += (target - shown) * (1 - Math.exp(-dt * 6.5));
    if (Math.abs(target - shown) < 0.0015) shown = target;
    paint();
    if (shown === target) { raf = 0; last = 0; if (arrived && shown >= 1) arrived(); return; }
    raf = requestAnimationFrame(draw);
  };
  paint();
  return {
    set(p, caption) {
      target = Math.max(target, Math.min(1, p));
      if (caption) cap.textContent = caption;
      if (!raf) raf = requestAnimationFrame(draw);
    },
    done(gsap, reduced) {
      target = 1;
      return new Promise((res) => {
        let gone = false;
        const finish = () => {
          if (gone) return;
          gone = true; arrived = null;
          shown = 1; paint();
          // the watch under it starts to move while the dial is still melting into it
          gsap.to(root, { autoAlpha: 0, duration: reduced ? 0.2 : 0.6, delay: reduced ? 0 : 0.15, ease: 'power2.out', onComplete: () => root.remove() });
          gsap.delayedCall(reduced ? 0.2 : 0.3, res);
        };
        if (reduced) { finish(); return; }
        // let the hands come round to twelve first
        arrived = finish;
        if (!raf) raf = requestAnimationFrame(draw);
        setTimeout(finish, 1200);
      });
    },
    fail(msg) { cap.textContent = msg; },
    // where its dial stands: centre and radius, px
    dial() { const b = root.querySelector('.pre-dial').getBoundingClientRect(); return b.width ? { x: b.left + b.width / 2, y: b.top + b.height / 2, r: (b.width * 57) / 120 } : null; },
  };
}

// ---------- copy ----------
// Every section's copy is fixed on the screen and the scroll position decides what shows, so no
// text ever scrolls under the header. Across a transition the old copy leaves line by line (each
// line rising into its mask) in the first 40 % and the new one rises into place in the second half,
// so the two never overlap. The copy on screen after the preloader comes in on a timer (intro).
// Round the dive the waves do this instead: the copy lies on its sheet of paper and the edge of the sheet uncovers it
// (config.js waveIn, waveOut; the cut itself is made in main.js).
const RISE = 24, LIFT = 14;
const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const outCubic = (t) => 1 - (1 - t) * (1 - t) * (1 - t);

export function createCopy(SplitText, reduced) {
  const groups = SECTIONS.map((s) => {
    const sec = $(s.id);
    const g = { sec, slots: [], list: null, giant: null, hidden: false, on: null, waveIn: !reduced && s.waveIn, waveOut: !reduced && s.waveOut };
    const sel = '.eyebrow, .title .tl, .text, .lead, .facts li, .layer-list li, .chrono, .row, .swatches:not(.row *), .depth, .notes, .specs > div';
    for (const box of sec.querySelectorAll('[data-reveal]')) {
      for (const el of box.querySelectorAll(sel)) {
        if (el.matches('.tl')) {
          const mask = document.createElement('span'); mask.className = 'rv-mask';
          const inner = document.createElement('span'); inner.className = 'rv-in';
          while (el.firstChild) inner.appendChild(el.firstChild);
          mask.appendChild(inner); el.appendChild(mask);
          g.slots.push(inner);
        } else if (el.matches('.text, .lead')) {
          // lines are split again on resize: the list is rebuilt and the new lines picked up next frame.
          // reduceWhiteSpace would turn the no-break spaces into plain ones and tear «36,6 мм» apart
          const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
          for (let n = tw.nextNode(); n; n = tw.nextNode()) n.data = n.data.replace(/[ \t\r\n]+/g, ' ');
          const split = SplitText.create(el, {
            type: 'lines', mask: 'lines', linesClass: 'rv-line', autoSplit: true, reduceWhiteSpace: false,
            onSplit(self) { g.list = null; for (const l of self.lines) l.style.opacity = '0'; },
          });
          g.slots.push(split);
        } else g.slots.push(el);
      }
    }
    for (const el of sec.querySelectorAll('.foot')) { el.__late = true; g.slots.push(el); } // in once the watch has settled
    if (s.id === 'hero') g.giant = sec.querySelector('.giant-in');
    return g;
  });

  const items = (g) => g.list || (g.list = g.slots.flatMap((x) => (x.lines ? x.lines : [x])));

  function set(el, o, y, unit = 'px') {
    o = Math.round(o * 1000) / 1000;
    y = reduced ? 0 : Math.round(y * 10) / 10;
    if (el.__o !== o) { el.__o = o; el.style.opacity = String(o); }
    if (el.__y !== y) { el.__y = y; el.style.transform = y ? `translate3d(0, ${y}${unit}, 0)` : ''; }
  }

  let introAt = 0;
  // L: where the page is (scroll.js locate); now: ms; tall: portrait, where the copy ends just over the HUD
  function update(L, now, tall) {
    const ti = introAt ? (now - introAt) / 1000 : -1;
    for (let gi = 0; gi < groups.length; gi++) {
      const g = groups[gi];
      let mode = 0, u = 0; // 0 hidden, 1 shown, 2 coming in (u), 3 leaving (u)
      if (L.u <= 0) mode = gi === L.i ? 1 : 0;
      else if (gi === L.i) { mode = 3; u = L.u; }
      else if (gi === L.i + 1) { mode = 2; u = L.u; }
      if (mode === 0 && g.hidden) continue;
      g.hidden = mode === 0;
      const on = mode === 1 || (mode === 2 && u > 0.7) || (mode === 3 && u < 0.3);
      if (on !== g.on) { g.on = on; g.sec.classList.toggle('is-on', on); }

      const list = items(g), N = list.length;
      const sIn = Math.min(0.03, 0.2 / Math.max(1, N - 1)), sOut = Math.min(0.02, 0.14 / Math.max(1, N - 1));
      for (let k = 0; k < N; k++) {
        let o = 0, y = 0;
        if (mode === 1) o = 1;
        else if (mode === 2 && g.waveIn) { o = u > 0.12 ? 1 : 0; const e = clamp01((u - 0.3) / 0.66); y = (1 - e * e * (3 - 2 * e)) * (tall && !/\brv-/.test(list[k].className) ? 8 + k * 2 : 54 + k * 7); }
        else if (mode === 3 && g.waveOut) { o = u < 0.8 ? 1 : 0; const e = clamp01(u / 0.8); y = -e * e * (3 - 2 * e) * (46 - k * 3); }
        else if (mode === 2) { const e = outCubic(clamp01(list[k].__late ? (u - 0.84) / 0.16 : (u - 0.5 - k * sIn) / 0.3)); o = e; y = (1 - e) * RISE; }
        else if (mode === 3) { const b = clamp01((u - k * sOut) / 0.26), e = b * b; o = 1 - e; y = -e * LIFT; }
        if (o > 0) { // the intro gate: the first copy rises in line by line after the preloader
          const e = ti < 0 ? 0 : reduced ? clamp01(ti / 0.35) : outCubic(clamp01((ti - 0.3 - k * 0.07) / 0.85));
          o *= e; y += (1 - e) * RISE;
        }
        set(list[k], o, y);
      }
      if (g.giant) {
        let o = 0, y = 0;
        if (mode === 1) o = 1;
        else if (mode === 3) { const b = clamp01(u / 0.34), e = b * b * b * (b * (6 * b - 15) + 10); o = 1 - e; y = -5 * e; } // gone before the lines rise through it
        else if (mode === 2) { const e = outCubic(clamp01((u - 0.5) / 0.45)); o = e; y = (1 - e) * 8; }
        if (o > 0) { const e = ti < 0 ? 0 : reduced ? clamp01(ti / 0.35) : outCubic(clamp01(ti / 1.4)); o *= e; y += (1 - e) * 14; }
        set(g.giant, o, y, '%');
      }
    }
  }

  // everything starts hidden, below its place
  for (const g of groups) { for (const el of items(g)) set(el, 0, RISE); if (g.giant) set(g.giant, 0, 14, '%'); }

  return { update, intro(now) { introAt = now; } };
}

// ---------- HUD ----------
export function hud(onNext) {
  const cur = $('cnt-cur'), total = $('cnt-total'), where = $('where'), next = $('btn-next'), tip = $('hint');
  let hinted = false, at = 0;
  const showHint = () => { const on = hinted && at === 0; tip.classList.toggle('on', on); where.classList.toggle('off', on || at === SECTIONS.length - 1); };
  total.textContent = pad2(SECTIONS.length);
  next.addEventListener('click', () => onNext(next.classList.contains('up')));
  return {
    set(i, atEnd) {
      cur.textContent = pad2(i + 1);
      where.textContent = SECTIONS[i].label;
      at = i; showHint(); // at the end the colophon takes the place of the name, on the first screen the hint does
      const up = atEnd;
      next.classList.toggle('up', up);
      next.setAttribute('aria-label', up ? 'Наверх' : 'Следующий раздел');
    },
    // «Вращайте часы»: on until the watch has been turned once
    hint(on) { hinted = on; showHint(); },
  };
}

// ---------- colour swatches: two radio groups that stay in step ----------
export function swatches(onPick) {
  const all = [...document.querySelectorAll('.swatches input[type="radio"]')];
  for (const r of all) r.addEventListener('change', () => { if (!r.checked) return; for (const o of all) o.checked = o.value === r.value; onPick(r.value); });
}

// ---------- toast ----------
let toastTimer = 0;
export function toast(msg) {
  const el = $('toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 2800);
}

// ---------- overlays: menu and search ----------
export function overlays({ scroll, goSection }) {
  const menu = $('menu'), search = $('search'), btnMenu = $('btn-menu'), btnSearch = $('btn-search');
  let open = null, opener = null;

  const focusables = (el) => [...el.querySelectorAll('a[href], button:not([disabled]), input, [tabindex]:not([tabindex="-1"])')]
    .filter((n) => n.offsetParent !== null);

  function show(el, btn) {
    if (open) hide(true);
    open = el; opener = btn;
    el.hidden = false;
    btn.setAttribute('aria-expanded', 'true');
    scroll.lock();
    const first = el === search ? $('q') : focusables(el).find((n) => n.matches('.menu-list a')) || focusables(el)[0];
    requestAnimationFrame(() => first && first.focus());
  }
  function hide(silent) {
    if (!open) return;
    open.hidden = true;
    opener.setAttribute('aria-expanded', 'false');
    scroll.unlock();
    if (!silent) opener.focus();
    open = null;
  }

  btnMenu.addEventListener('click', () => (open === menu ? hide() : show(menu, btnMenu)));
  btnSearch.addEventListener('click', () => (open === search ? hide() : show(search, btnSearch)));
  for (const b of document.querySelectorAll('[data-close]')) b.addEventListener('click', () => hide());
  addEventListener('keydown', (e) => {
    if (!open) return;
    if (e.key === 'Escape') { e.preventDefault(); hide(); return; }
    if (e.key === 'Tab') {
      const f = focusables(open);
      if (!f.length) return;
      const i = f.indexOf(document.activeElement);
      if (e.shiftKey && (i <= 0)) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); }
    }
  });

  for (const a of document.querySelectorAll('[data-go]')) {
    a.addEventListener('click', (e) => {
      e.preventDefault();
      const i = Number(a.dataset.go);
      hide(true);
      goSection(i, 0);
    });
  }

  // search
  const q = $('q'), list = $('results');
  const norm = (s) => s.toLowerCase().replace(/ё/g, 'е').replace(/[^\p{L}\p{N}\s]/gu, ' ').replace(/\s+/g, ' ').trim();
  const index = SEARCH.map(([t, s, k, sec, p]) => ({ t, s, sec, p, hay: norm(`${t} ${s} ${k}`) }));
  function render() {
    const v = norm(q.value);
    list.textContent = '';
    const words = v ? v.split(' ') : [];
    const hits = words.length ? index.filter((it) => words.every((w) => it.hay.includes(w))) : index.slice(0, 7);
    if (!hits.length) {
      const li = document.createElement('li'); li.className = 'empty';
      li.textContent = 'Ничего не нашлось. Попробуйте «баланс», «безель» или «секундомер».';
      list.appendChild(li);
      return;
    }
    for (const it of hits.slice(0, 8)) {
      const li = document.createElement('li');
      const b = document.createElement('button'); b.type = 'button';
      const t = document.createElement('span'); t.className = 'r-t'; t.textContent = it.t;
      const s = document.createElement('span'); s.className = 'r-s'; s.textContent = it.s;
      b.append(t, s);
      b.addEventListener('click', () => { hide(true); goSection(it.sec, it.p); });
      li.appendChild(b); list.appendChild(li);
    }
  }
  q.addEventListener('input', render);
  q.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { const b = list.querySelector('button'); if (b) { e.preventDefault(); b.click(); } }
  });
  render();
  return { get open() { return !!open; } };
}

// ---------- fullscreen ----------
export function fullscreen() {
  const btn = $('btn-full');
  const doc = document;
  if (!doc.fullscreenEnabled || !doc.documentElement.requestFullscreen) { btn.hidden = true; return; }
  btn.addEventListener('click', async () => {
    try {
      if (doc.fullscreenElement) await doc.exitFullscreen();
      else await doc.documentElement.requestFullscreen();
    } catch {
      toast('Полный экран недоступен в этом окне');
    }
  });
  doc.addEventListener('fullscreenchange', () => {
    const on = !!doc.fullscreenElement;
    btn.setAttribute('aria-pressed', String(on));
    btn.setAttribute('aria-label', on ? 'Выйти из полноэкранного режима' : 'Полный экран');
  });
}

// ---------- stopwatch ----------
export function stopwatch({ onStart, onReset }) {
  const out = $('chrono'), start = $('chrono-start'), reset = $('chrono-reset');
  const chars = '00:00.00'.split('');
  out.textContent = '';
  const spans = chars.map((c) => {
    const s = document.createElement('span');
    s.className = /\d/.test(c) ? 'dg' : 'sp';
    s.textContent = c;
    out.appendChild(s);
    return s;
  });
  out.setAttribute('aria-label', '00:00.00');
  let running = false, t0 = 0, acc = 0, lastText = '00:00.00';
  const elapsed = () => acc + (running ? performance.now() - t0 : 0);
  const fmt = (ms) => {
    const cs = Math.floor(ms / 10) % 100, s = Math.floor(ms / 1000) % 60, m = Math.floor(ms / 60000) % 100;
    return `${pad2(m)}:${pad2(s)}.${pad2(cs)}`;
  };
  function paint() {
    const t = fmt(elapsed());
    if (t === lastText) return;
    for (let i = 0; i < t.length; i++) if (t[i] !== lastText[i]) spans[i].textContent = t[i];
    lastText = t;
    if (!running) out.setAttribute('aria-label', t);
  }
  start.addEventListener('click', () => {
    if (running) {
      acc += performance.now() - t0; running = false;
      start.textContent = 'Старт'; start.setAttribute('aria-pressed', 'false');
      out.setAttribute('aria-label', fmt(acc));
    } else {
      if (acc === 0) onStart();
      t0 = performance.now(); running = true;
      start.textContent = 'Стоп'; start.setAttribute('aria-pressed', 'true');
    }
  });
  reset.addEventListener('click', () => {
    running = false; acc = 0;
    start.textContent = 'Старт'; start.setAttribute('aria-pressed', 'false');
    paint();
    onReset();
  });
  start.setAttribute('aria-pressed', 'false');
  return { paint, get running() { return running; } };
}

// ---------- paper ----------
// a very fine grain, two or three levels of tone: the page reads as paper, and soft gradients show no steps
export function paper(el) {
  if (!el) return;
  const n = 192, c = document.createElement('canvas'); c.width = c.height = n;
  const g = c.getContext('2d'), im = g.createImageData(n, n), d = im.data, a = new Float32Array(n * n);
  let s = 0x2f6e2b1; const R = () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return (s >>> 0) / 4294967296; };
  for (let i = 0; i < a.length; i++) a[i] = R() + R() - 1;
  const at = (x, y) => a[((y + n) % n) * n + ((x + n) % n)];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const near = at(x - 1, y) + at(x + 1, y) + at(x, y - 1) + at(x, y + 1), far = at(x - 1, y - 1) + at(x + 1, y + 1) + at(x + 1, y - 1) + at(x - 1, y + 1);
    const v = at(x, y) * 0.75 + near * 0.16 + far * 0.08, i = (y * n + x) * 4;
    d[i] = d[i + 1] = d[i + 2] = v > 0 ? 255 : 24; d[i + 3] = Math.round(Math.min(11, Math.abs(v) * (v > 0 ? 13 : 8)));
  }
  g.putImageData(im, 0, 0);
  el.style.backgroundImage = `url(${c.toDataURL()})`;
  el.style.backgroundSize = `${n / Math.min(2, Math.max(1, window.devicePixelRatio || 1))}px`;
}

// ---------- current time in the copy ----------
export function clockText() {
  // SplitText rebuilds the paragraph on resize, so look the span up again when it is replaced
  let el = null, last = '';
  return (date) => {
    if (!el || !el.isConnected) { el = $('now'); last = ''; if (!el) return; }
    const t = `${pad2(date.getHours())}:${pad2(date.getMinutes())}:${pad2(date.getSeconds())}`;
    if (t !== last) { el.textContent = t; last = t; }
  };
}
