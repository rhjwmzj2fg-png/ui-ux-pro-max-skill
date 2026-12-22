// The whole page in one file: share/Submarine-DeNora.html. It opens with a double click and needs no network, because
// the libraries, the fonts and both models are inside. Run: npm install && npm run build
import { build } from 'esbuild';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), root = join(here, '../..'), mods = join(here, 'node_modules');
const page = (f) => readFileSync(join(root, f), 'utf8'), lib = (f) => readFileSync(join(mods, f), 'utf8');
const inline = (js) => js.replace(/<\/script/gi, '<\\/script').replace(/^\/\/# sourceMappingURL=.*$/gm, '');

let html = page('index.html');
function swap(what, text) {
  const n = typeof what === 'string' ? html.split(what).length - 1 : [...html.matchAll(what)].length;
  if (n !== 1) throw new Error(`index.html has changed: ${n} matches for ${what}`);
  html = html.replace(what, () => text);
}

// fonts: one face per file (Google Fonts repeats the same variable file for every weight), latin and cyrillic only
async function fonts(url) {
  const ask = async (u, as) => { const r = await fetch(u, { headers: { 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36' } }); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r[as](); };
  const faces = new Map();
  for (const [, set, body] of (await ask(url, 'text')).matchAll(/\/\* ([a-z-]+) \*\/\s*@font-face \{([^}]+)\}/g)) {
    if (set !== 'latin' && set !== 'cyrillic') continue;
    const get = (k) => body.match(new RegExp(`${k}: ([^;]+);`))[1], src = body.match(/url\(([^)]+)\)/)[1];
    const f = faces.get(src) || { family: get('font-family'), style: get('font-style'), range: get('unicode-range'), w: [] };
    f.w.push(Number(get('font-weight'))); faces.set(src, f);
  }
  const out = [];
  for (const [src, f] of faces) {
    const data = Buffer.from(await ask(src, 'arrayBuffer')).toString('base64'), lo = Math.min(...f.w), hi = Math.max(...f.w);
    out.push(`@font-face{font-family:${f.family};font-style:${f.style};font-weight:${lo === hi ? lo : `${lo} ${hi}`};font-display:swap;src:url(data:font/woff2;base64,${data}) format('woff2');unicode-range:${f.range}}`);
  }
  return out.join('\n');
}

const css2 = html.match(/<link rel="stylesheet" href="(https:\/\/fonts\.googleapis\.com[^"]+)">/)[1].replace(/&amp;/g, '&');
const app = await build({ entryPoints: [join(root, 'js/main.js')], bundle: true, format: 'esm', target: 'es2022', minify: true, legalComments: 'eof', write: false, nodePaths: [mods] });
const models = ['models/submarine.glb', 'models/eta6497.glb'].map((f) => `<script type="text/plain" data-model="${f}">${readFileSync(join(root, f)).toString('base64')}</script>`);

swap(/<meta name="claude:search"[^>]*>\n/g, '');
swap(/<link rel="preconnect" href="https:\/\/fonts\.googleapis\.com">\n<link rel="preconnect"[^>]*>\n/g, '');
swap(/<link rel="stylesheet" href="https:\/\/fonts[^>]*>\n/g, '');
swap('<link rel="stylesheet" href="css/style.css">', `<style>\n${await fonts(css2)}\n${page('css/style.css')}</style>`);
swap(/<script type="importmap">[\s\S]*?<\/script>\n/g, '');
swap(/<script src="https:\/\/cdn[\s\S]*<\/script>(?=\s*<\/body>)/g, [
  ...['gsap/dist/gsap.min.js', 'gsap/dist/ScrollTrigger.min.js', 'gsap/dist/SplitText.min.js', 'lenis/dist/lenis.min.js'].map((f) => `<script>${inline(lib(f))}</script>`),
  ...models, `<script type="module">${inline(app.outputFiles[0].text)}</script>`,
].join('\n'));

mkdirSync(join(root, 'share'), { recursive: true });
writeFileSync(join(root, 'share/Submarine-DeNora.html'), html);
console.log(`share/Submarine-DeNora.html ${(html.length / 1e6).toFixed(2)} MB (code ${(app.outputFiles[0].text.length / 1e3).toFixed(0)} KB)`);
