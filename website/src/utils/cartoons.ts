// SERVER ONLY. Drawings: metadata from src/data/drawings.json, WebP via getImage (D6), credit "Contest N"
// from official_contest (D4; 774/783 filled by the export, D1a). Owner: B1 (merge of X1 + B1 versions).
//  - Astro: <CartoonCard id={636} size="lg" /> (components/CartoonCard.astro).
//  - Islands: `await cartoonProps(650)` in the section frontmatter; pass the object to charts/CartoonCard.svelte.
//    Never import a .jpg inside a .svelte file (it ships the JPEG and an absolute path, T1 §2).
// JPEG gotcha (X1 §3.8): Vite imports every file the glob matches (eager or lazy), and Astro deletes an
// original JPEG only if getImage processed it. processAllDrawings() (called once from pages/index.astro)
// makes the 480 px WebP files (24 from D1a + the hand-checked families' drawings, scripts/review_drawings.py), so dist/ ships 0 JPEGs (I3 checklist #8).
import type { ImageMetadata } from 'astro';
import { getImage } from 'astro:assets';
import drawings from '../data/drawings.json';

type Raw = { alt: string; official_contest: number | null; file: string; w: number; h: number; uniform: boolean };
const D = drawings as Record<string, Raw>;
const files = import.meta.glob<{ default: ImageMetadata }>('../assets/cartoons/*.jpg');

export interface Drawing {
  id: number;
  alt: string;
  /** magazine contest number (files 644-659 are offset; 774/783 keep their own) */
  official: number;
  w: number;
  h: number;
  /** one of the 22 uniform-exposure study drawings */
  uniform: boolean;
}

/** Credit source line (D4). */
export const CREDIT_SOURCE = 'drawing from the NextML caption-contest dataset';
/** Only 636 and 635 ship a 720 px size (D6). */
export const LARGE_IDS: ReadonlySet<string> = new Set(['636', '635']);

export function drawing(id: string | number): Drawing {
  const m = D[String(id)];
  if (!m) throw new Error(`[cartoons] no drawing ${id} in drawings.json`);
  if (!m.alt) throw new Error(`[cartoons] drawing ${id} has no alt text`);
  if (!Number.isInteger(m.official_contest)) throw new Error(`[cartoons] drawing ${id} has no official contest number`);
  return { id: Number(id), alt: m.alt, official: m.official_contest as number, w: m.w, h: m.h, uniform: m.uniform };
}

/** Official contest number (throws, so the build fails, if missing). */
export const official = (id: string | number): number => drawing(id).official;
/** "Contest 658 · drawing from the NextML caption-contest dataset" (D4). */
export const creditLine = (id: string | number): string => `Contest ${official(id)} · ${CREDIT_SOURCE}`;
/** "Contest 658" (thumb labels, tile labels). */
export const creditLabel = (id: string | number): string => `Contest ${official(id)}`;
export const altText = (id: string | number): string => drawing(id).alt;

/** Source image for astro:assets (<Image src=…> / getImage). Fails the build for an unknown id. */
export async function cartoonImage(id: string | number): Promise<ImageMetadata> {
  const load = files[`../assets/cartoons/${id}.jpg`];
  if (!load) throw new Error(`[cartoons] no file src/assets/cartoons/${id}.jpg (run the export)`);
  return (await load()).default;
}

export interface CartoonProps {
  id: string;
  src: string;
  srcset?: string;
  sizes?: string;
  width: number;
  height: number;
  alt: string;
  credit: string;
  label: string;
}

const LG_SIZES = '(min-width: 800px) 720px, 100vw';

/** Serializable image props (Astro components and islands). lg on 636/635 adds the 720w srcset (D6). */
export async function cartoonProps(id: string | number, size: 'md' | 'lg' = 'md', decorative = false): Promise<CartoonProps> {
  const key = String(id);
  const src = await cartoonImage(key);
  const big = size === 'lg' && LARGE_IDS.has(key);
  const img = await getImage({ src, format: 'webp', width: 480, ...(big ? { widths: [480, 720], sizes: LG_SIZES } : {}) });
  return {
    id: key,
    src: img.src,
    srcset: img.srcSet?.attribute || undefined,
    sizes: big ? LG_SIZES : undefined,
    width: Number(img.attributes.width ?? 480),
    height: Number(img.attributes.height ?? Math.round((480 * src.height) / src.width)),
    alt: decorative ? '' : altText(key),
    credit: creditLine(key),
    label: creditLabel(key),
  };
}

/** Process every drawing in drawings.json at 480 px WebP once (636/635 also get 720 px where shown large). */
export async function processAllDrawings(): Promise<void> {
  await Promise.all(Object.keys(D).map((id) => cartoonProps(id, 'md')));
}
