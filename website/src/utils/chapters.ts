// D3 nav: one chapter per tip (length, idea, wording, news) between the contest and the verdicts. Labels are nav micro-copy (D2). `scenes` are v1 ids; the first is the link target.
export const CHAPTERS = [
  { key: 'contest',  label: 'The contest', scenes: ['s00', 's01', 's02', 's03', 's04'] },
  { key: 'length',   label: 'The length',  scenes: ['s05'] },
  { key: 'idea',     label: 'The idea',    scenes: ['s06'] },
  { key: 'wording',  label: 'The wording', scenes: ['s07', 's08'] },
  { key: 'news',     label: 'The news',    scenes: ['s09', 's10'] },
  { key: 'verdicts', label: 'Verdicts',    scenes: ['s11'] },
  { key: 'methods',  label: 'Methods',     scenes: ['s12'] },
] as const;
/** v1 base.html scene labels, verbatim: the menu's second level and the popover's "Used in" names. */
export const SCENE_LABELS: Record<string, string> = {
  s00: 'Duel', s01: 'The Reaper', s02: 'Four tips', s03: 'How it works', s04: 'Fair comparison', s05: 'Short', s06: 'Original',
  s07: 'Wording', s08: 'Rematch', s09: 'News', s10: 'Beyond', s11: 'Verdicts', s12: 'Sources',
};
