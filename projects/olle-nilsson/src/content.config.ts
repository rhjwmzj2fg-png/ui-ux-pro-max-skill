import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const historia = defineCollection({
  loader: glob({ pattern: '*.mdx', base: './src/content/historia' }),
  schema: z.object({
    id: z.string(),
    ar: z.string(),
    titel: z.string(),
    scen: z.boolean().default(false),
  }),
});

export const collections = { historia };
