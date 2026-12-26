import { readFileSync } from 'node:fs';
import { defineConfig, fontProviders } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';

// Webbadressen anges i src/data/webbplats.json ("adress"). Så länge fältet är
// tomt byggs sidan som ett utkast: ingen sitemap och "noindex" för sökmotorer.
const { adress } = JSON.parse(readFileSync(new URL('./src/data/webbplats.json', import.meta.url), 'utf8'));
const site = adress ? adress.replace(/\/$/, '') : undefined;

const typsnitt = (paket, fil) => [`./node_modules/@fontsource-variable/${paket}/files/${fil}`];

export default defineConfig({
  site,
  trailingSlash: 'ignore',
  integrations: [mdx(), ...(site ? [sitemap()] : [])],
  build: { inlineStylesheets: 'auto' },
  fonts: [
    {
      provider: fontProviders.local(),
      name: 'Hedvig Letters Serif',
      cssVariable: '--typ-rubrik',
      fallbacks: ['Georgia', 'serif'],
      options: { variants: [{ weight: '400', style: 'normal', src: typsnitt('hedvig-letters-serif', 'hedvig-letters-serif-latin-opsz-normal.woff2') }] },
    },
    {
      provider: fontProviders.local(),
      name: 'Source Serif 4',
      cssVariable: '--typ-text',
      fallbacks: ['Georgia', 'serif'],
      options: { variants: [{ weight: '200 900', style: 'normal', src: typsnitt('source-serif-4', 'source-serif-4-latin-wght-normal.woff2') }, { weight: '200 900', style: 'italic', src: typsnitt('source-serif-4', 'source-serif-4-latin-wght-italic.woff2') }] },
    },
    {
      provider: fontProviders.local(),
      name: 'Familjen Grotesk',
      cssVariable: '--typ-granssnitt',
      fallbacks: ['Arial', 'sans-serif'],
      options: { variants: [{ weight: '400 700', style: 'normal', src: typsnitt('familjen-grotesk', 'familjen-grotesk-latin-wght-normal.woff2') }] },
    },
  ],
});
