// Calibre labels with thin leader lines. Anchors are projected each frame; labels stack in a
// column (on the right, or on the left of portrait screens, where the movement moves right) and
// fade in as their level comes off the movement.
import { LEVELS } from './calibre.js';

const NS = 'http://www.w3.org/2000/svg';

export function createLabels(container, svg) {
  const items = LEVELS.map((l, i) => {
    const el = document.createElement('div');
    el.className = 'lbl';
    const n = document.createElement('span'); n.className = 'lbl-n'; n.textContent = String(i + 1).padStart(2, '0');
    const t = document.createElement('span'); t.className = 'lbl-t'; t.textContent = l.title;
    const d = document.createElement('span'); d.className = 'lbl-d'; d.textContent = l.note;
    el.append(n, t, d);
    container.appendChild(el);
    const g = document.createElementNS(NS, 'g');
    const line = document.createElementNS(NS, 'polyline');
    const ring = document.createElementNS(NS, 'circle'); ring.setAttribute('class', 'ring'); ring.setAttribute('r', '5.5');
    const dot = document.createElementNS(NS, 'circle'); dot.setAttribute('r', '2');
    g.append(line, ring, dot);
    g.style.opacity = '0';
    svg.appendChild(g);
    return { el, g, line, ring, dot, h: 48, w: 232, y: 0, side: 1, alpha: -1 };
  });
  let W = 1, H = 1, hidden = true;
  const api = { colW: 232 };

  function measure(w, h) {
    W = w; H = h;
    for (const it of items) { it.h = it.el.offsetHeight || 48; it.w = it.el.offsetWidth || 232; }
    api.colW = items[0].w;
  }

  function hide() {
    if (hidden) return;
    hidden = true;
    for (const it of items) { it.el.style.opacity = '0'; it.g.style.opacity = '0'; it.alpha = 0; }
  }

  // pts: [{x, y, ok}] in px; sep: per-level separation 0..1; master: section visibility 0..1
  // returns the bottom of the right-hand column (px), or -1
  function update(pts, sep, master, { tall, compact, top, bottom, pad }) {
    if (master < 0.01) { hide(); return -1; }
    hidden = false;
    const side = tall ? -1 : 1, gap = compact ? 8 : 12, lead = compact ? 11 : 14;
    const colX = side > 0 ? W - pad - items[0].w : pad;
    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      it.side = side;
      it.y = pts[i].y - lead;
    }
    // de-overlap the column top-down, then pull it back up from the bottom edge; when the column is
    // short of room the gaps close up first. The order is that of the levels, so labels never trade places
    const col = items;
    let sum = 0;
    for (const it of col) sum += it.h;
    const g2 = Math.max(2, Math.min(gap, (bottom - top - sum) / Math.max(1, col.length - 1)));
    let y = top;
    for (const it of col) { it.y = Math.max(it.y, y); y = it.y + it.h + g2; }
    let lim = bottom;
    for (let k = col.length - 1; k >= 0; k--) { const it = col[k]; it.y = Math.min(it.y, lim - it.h); lim = it.y - g2; }
    for (let i = 0; i < items.length; i++) {
      const it = items[i], p = pts[i];
      const a = p.ok ? master * Math.min(1, sep[i] * 1.15) : 0;
      if (Math.abs(a - it.alpha) > 0.004) {
        it.alpha = a;
        it.el.style.opacity = a.toFixed(3);
        it.g.style.opacity = a.toFixed(3);
      }
      if (a < 0.004) continue;
      const x = colX;
      it.el.style.transform = `translate3d(${x.toFixed(1)}px, ${it.y.toFixed(1)}px, 0)`;
      const ly = it.y + lead;
      const edge = it.side > 0 ? x - 10 : x + it.w + 10;
      const elbow = it.side > 0 ? Math.max(edge - 26, p.x + 8) : Math.max(edge, Math.min(edge + 26, p.x - 8)); // it never turns back
      it.line.setAttribute('points', `${p.x.toFixed(1)},${p.y.toFixed(1)} ${elbow.toFixed(1)},${ly.toFixed(1)} ${edge.toFixed(1)},${ly.toFixed(1)}`);
      it.ring.setAttribute('cx', p.x.toFixed(1)); it.ring.setAttribute('cy', p.y.toFixed(1));
      it.dot.setAttribute('cx', p.x.toFixed(1)); it.dot.setAttribute('cy', p.y.toFixed(1));
    }
    let low = -1;
    for (const it of items) if (it.side > 0) low = Math.max(low, it.y + it.h);
    return low;
  }

  return Object.assign(api, { measure, update, hide, count: items.length });
}
