import type { APIRoute } from 'astro';

// Utan webbadress i webbplats.json är sidan ett utkast och ska inte indexeras.
export const GET: APIRoute = ({ site }) =>
  new Response(site ? `User-agent: *\nAllow: /\n\nSitemap: ${new URL('sitemap-index.xml', site).href}\n` : 'User-agent: *\nDisallow: /\n');
