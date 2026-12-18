// s09 helpers shared by the section (build time) and the NewsSeason island (owner B5).
// Week labels: port of v1 s09.js weekLabel (string parsing, so no time-zone shift; I2 M-20).
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const d8 = (s: string) => {
  const p = s.split('-');
  return { y: +p[0], m: +p[1] - 1, d: +p[2] };
};

/** "Oct 1–7" or, with year, "Oct 1–7, 2018" (v1 s09.js:39). */
export function weekLabel(start: string, end: string, year = false): string {
  const a = d8(start), b = d8(end);
  const t = MON[a.m] + ' ' + a.d + '–' + (a.m === b.m ? '' : MON[b.m] + ' ') + b.d;
  return year ? t + ', ' + b.y : t;
}

export const yearOf = (iso: string) => d8(iso).y;

export const REAPER = 636;

export interface Mix { nf: number; sf: number; f: number }
export interface Week {
  contest: number;
  file: number;
  start: string;
  end: string;
  unsure: boolean;
  topics: string[]; // top 2, "(control)" labels filtered out (v1 s09.js:122)
  share: number; // topical share, fraction
  gapSd: number; // rating gap, SD
  gap: number; // divided votes, pp (per-contest, website recomputation)
  n: number; // news captions in that contest
  t: Mix; // news captions vote mix
  p: Mix; // plain captions, same rating
  src: string; // 480px WebP thumbnail URL (decorative)
}
export interface Pooled { t: Mix; p: Mix; gap: number; ci: [number, number] }
