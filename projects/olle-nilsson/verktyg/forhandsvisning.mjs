// Gör om dist/ till en fristående mapp med relativa länkar och färre bildstorlekar,
// för privat förhandsvisning utan egen domän. Den riktiga sajten använder dist/.
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import path from 'node:path';

const rot = new URL('..', import.meta.url).pathname;
const in_ = path.join(rot, 'dist');
const ut = path.join(rot, 'dist-forhandsvisning');
rmSync(ut, { recursive: true, force: true });
mkdirSync(path.join(ut, 'b'), { recursive: true });

const sidor = readdirSync(in_, { withFileTypes: true })
  .filter((d) => d.isDirectory() && existsSync(path.join(in_, d.name, 'index.html')))
  .map((d) => d.name);
const beskrivning = 'Olle Nilssons personliga webbplats på svenska: berättelsen, musiken med 14, Vildkaktus, Ibis och Liverpool, soloskivan och singlarna, framträdanden, bilder och diskografi.';

// En storlek per bild räcker här. Startbilden får behålla två.
const lista = (text) => {
  const alla = text.split(',').map((d) => d.trim().split(/\s+/)).map(([url, w]) => ({ url, w: parseInt(w, 10) })).sort((a, b) => a.w - b.w);
  const storst = alla.at(-1);
  const lagom = alla.find((b) => b.w >= 1100) ?? storst;
  return storst.w >= 2400 ? [lagom, storst] : [lagom];
};
const namn = new Map();
const flytta = (fil) => {
  const data = readFileSync(path.join(in_, '_astro', fil));
  const nyckel = createHash('md5').update(data).digest('hex');
  if (!namn.has(nyckel)) {
    namn.set(nyckel, `b/${namn.size + 1}${path.extname(fil)}`);
    copyFileSync(path.join(in_, '_astro', fil), path.join(ut, namn.get(nyckel)));
  }
  return `./${namn.get(nyckel)}`;
};

const gor = (html) => html
  .replace(/<img\b[^>]*>/g, (tagg) => {
    const m = tagg.match(/\ssrcset="([^"]+)"/);
    return m ? tagg.replace(/\ssrc="[^"]*"/, ` src="${lista(m[1])[0].url}"`) : tagg;
  })
  .replace(/\b(srcset|imagesrcset)="([^"]+)"/g, (_, a, v) => `${a}="${lista(v).map((b) => `${b.url} ${b.w}w`).join(', ')}"`)
  .replace(/<meta (?:property|name)="(?:og|twitter):image[^>]*>/g, '')
  .replace(/\/_astro\/([^"'\s),]+\.(?:webp|jpe?g|png))/g, (_, fil) => flytta(fil))
  .replace(/href="\/([a-z-]+)\/(#[^"]*)?"/g, (h, sida, hash = '') => (sidor.includes(sida) ? `href="./${sida}.html${hash}"` : h))
  .replace(/href="\/(#[^"]*)?"/g, (_, hash = '') => `href="./index.html${hash}"`)
  .replace(/<link\b[^>]*as="font"[^>]*>/g, '')
  .replace(/\/_astro\/fonts\/([\w-]+\.woff2)/g, (_, fil) => `data:font/woff2;base64,${readFileSync(path.join(in_, '_astro/fonts', fil)).toString('base64')}`)
  .replace(/(["'(,\s])\/_astro\//g, '$1./a/')
  .replace(/(["'(,\s])\/(favicon|apple-touch-icon)/g, '$1./$2')
  .replace('</title>', `</title><meta name="claude:search" content="${beskrivning}">`);

writeFileSync(path.join(ut, 'index.html'), gor(readFileSync(path.join(in_, 'index.html'), 'utf8')));
for (const s of sidor) writeFileSync(path.join(ut, `${s}.html`), gor(readFileSync(path.join(in_, s, 'index.html'), 'utf8')));

mkdirSync(path.join(ut, 'a'), { recursive: true });
for (const f of readdirSync(path.join(in_, '_astro'))) {
  const fran = path.join(in_, '_astro', f);
  if (f.endsWith('.js')) copyFileSync(fran, path.join(ut, 'a', f));
  else if (f.endsWith('.css')) writeFileSync(path.join(ut, 'a', f), readFileSync(fran, 'utf8').replace(/url\((["']?)\/_astro\//g, 'url($1./'));
}
for (const f of readdirSync(in_)) if (/\.(svg|png)$/.test(f)) copyFileSync(path.join(in_, f), path.join(ut, f));
console.log(`Klar: ${sidor.length + 1} sidor och ${namn.size} bilder i dist-forhandsvisning/`);
