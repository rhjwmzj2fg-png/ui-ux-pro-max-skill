import type { ImageMetadata } from 'astro';
import data from '../data/bilder.json';

const filer = import.meta.glob<{ default: ImageMetadata }>('../assets/{bilder,omslag}/*.{jpg,jpeg,png,webp}', { eager: true });

function hittaFil(mappar: string[], fil: string): ImageMetadata {
  for (const mapp of mappar) {
    const traff = filer[`../assets/${mapp}/${fil}`];
    if (traff) return traff.default;
  }
  throw new Error(`Bildfilen "${fil}" saknas i src/assets/${mappar.join(' eller src/assets/')}.`);
}

export type Bild = (typeof data)[number] & { src: ImageMetadata };

export const bilder: Bild[] = data.map((b) => ({ ...b, src: hittaFil(['bilder', 'omslag'], b.fil) }));

export function bild(id: string): Bild {
  const traff = bilder.find((b) => b.id === id);
  if (!traff) throw new Error(`Bilden "${id}" finns inte i src/data/bilder.json.`);
  return traff;
}

export const omslag = (fil: string) => hittaFil(['omslag'], fil);

export const ankare = (text: string) =>
  text.toLowerCase().replace(/[åä]/g, 'a').replace(/ö/g, 'o').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
