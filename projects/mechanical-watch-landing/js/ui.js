// DOM side: preloader, line-by-line text reveal, HUD, menu, search, fullscreen, toast, stopwatch.
import { SECTIONS, SEARCH } from './config.js';

const $ = (id) => document.getElementById(id);
const pad2 = (n) => String(n).padStart(2, '0');

// ---------- preloader ----------
export function preloader() {
  const root = $('preloader'), bar = root.querySelector('.ring-bar'), pct = $('pre-pct'), cap = $('pre-cap');
  let shown = 0, target = 0, raf = 0;
  const draw = () => {
    shown += (target - shown) * 0.18;
    if (Math.abs(target - shown) < 0.002) shown = target;
    bar.style.strokeDashoffset = String(1 - shown);
    const v = Math.round(shown * 100);
    pct.textContent = `${v}%`;
    root.setAttribute('aria-valuenow', String(v));
    raf = shown === target ? 0 : requestAnimationFrame(draw);
  };
  return {
    set(p, caption) {
      target = Math.max(target, Math.min(1, p));
      if (caption) cap.textContent = caption;
      if (!raf) raf = requestAnimationFrame(draw);
    },
    done(gsap, reduced) {
      target = 1;
      return new Promise((res) => {
        const finish = () => {
          shown = 1; bar.style.strokeDashoffset = '0'; pct.textContent = '100%';
          gsap.to(root, {
            autoAlpha: 0, duration: reduced ? 0.2 : 0.7, delay: reduced ? 0 : 0.15, ease: 'power2.out',
            onComplete: () => { root.remove(); res(); },
          });
        };
        if (reduced) finish(); else setTimeout(finish, 260);
      });
    },
    fail(msg) { cap.textContent = msg; },
  };
}

// ---------- reveal ----------
// Each line sits in a clipping mask and rises 20px while fading in: 0.8s, power3.out.
// The italic second line of a title follows 0.15s later.
export function createReveal(gsap, SplitText, reduced) {
  const groups = SECTIONS.map((s) => {
    const sec = $(s.id);
    const g = { eyebrow: [], title: [], text: [], blocks: [], splits: [], shown: false, giant: null };
    for (const box of sec.querySelectorAll('[data-reveal]')) {
      g.eyebrow.push(...box.querySelectorAll('.eyebrow'));
      for (const tl of box.querySelectorAll('.title .tl')) {
        const mask = document.createElement('span'); mask.className = 'rv-mask';
        const inner = document.createElement('span'); inner.className = 'rv-in';
        while (tl.firstChild) inner.appendChild(tl.firstChild);
        mask.appendChild(inner); tl.appendChild(mask);
        g.title.push(inner);
      }
      for (const p of box.querySelectorAll('.text, .lead')) {
        const split = SplitText.create(p, {
          type: 'lines', mask: 'lines', linesClass: 'rv-line', autoSplit: true,
          onSplit(self) {
            gsap.set(self.lines, g.shown ? { y: 0, opacity: 1 } : { y: reduced ? 0 : 20, opacity: 0 });
          },
        });
        g.splits.push(split);
      }
      g.blocks.push(...box.querySelectorAll('.facts li, .layer-list li, .chrono, .specs > div'));
      if (box.matches('.specs')) g.blocks.push(...box.children);
    }
    g.blocks = [...new Set(g.blocks)];
    if (s.id === 'time') g.blocks.push(...sec.querySelectorAll('.foot'));
    if (s.id === 'hero') g.giant = sec.querySelector('.giant-in');
    g.lines = () => g.splits.flatMap((sp) => sp.lines);
    g.all = () => [...g.eyebrow, ...g.title, ...g.lines(), ...g.blocks];
    gsap.set(g.all(), { y: reduced ? 0 : 20, opacity: 0 });
    if (g.giant) gsap.set(g.giant, { opacity: 0, yPercent: reduced ? 0 : 14 });
    return g;
  });

  function show(i, delay = 0) {
    const g = groups[i];
    g.shown = true;
    const all = g.all();
    gsap.killTweensOf(all);
    if (reduced) { gsap.to(all, { opacity: 1, y: 0, duration: 0.3, delay, overwrite: true }); return; }
    const base = { y: 0, opacity: 1, duration: 0.8, ease: 'power3.out', overwrite: true };
    const tl = gsap.timeline({ delay });
    if (g.eyebrow.length) tl.to(g.eyebrow, base, 0);
    g.title.forEach((el, k) => tl.to(el, base, 0.08 + k * 0.15));
    const lines = g.lines();
    const t0 = g.title.length ? 0.32 : 0.1;
    if (lines.length) tl.to(lines, { ...base, stagger: 0.07 }, t0);
    if (g.blocks.length) tl.to(g.blocks, { ...base, stagger: 0.06 }, t0 + lines.length * 0.07 + 0.04);
  }

  function hide(i) {
    const g = groups[i];
    g.shown = false;
    const all = g.all();
    gsap.killTweensOf(all);
    gsap.to(all, {
      opacity: 0, duration: 0.35, ease: 'power2.out', overwrite: true,
      onComplete: () => { if (!g.shown) gsap.set(all, { y: reduced ? 0 : 20 }); },
    });
  }

  function intro() {
    const g = groups[0];
    if (g.giant) gsap.to(g.giant, { opacity: 1, yPercent: 0, duration: reduced ? 0.3 : 1.4, ease: 'power3.out' });
    show(0, reduced ? 0 : 0.35);
  }

  return { show, hide, intro };
}

// ---------- HUD ----------
export function hud(onNext) {
  const cur = $('cnt-cur'), total = $('cnt-total'), where = $('where'), next = $('btn-next');
  total.textContent = pad2(SECTIONS.length);
  next.addEventListener('click', () => onNext(next.classList.contains('up')));
  return {
    set(i, atEnd) {
      cur.textContent = pad2(i + 1);
      where.textContent = SECTIONS[i].label;
      const up = atEnd;
      next.classList.toggle('up', up);
      next.setAttribute('aria-label', up ? 'Наверх' : 'Следующий раздел');
    },
  };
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
