// Number formatting for JS-computed labels (ticks, tooltips, readouts). Prose numbers never go through
// here: they are facts.json `display` strings (<Fact>). D2a: port of v1 CW.num (base.js:50) with the
// SAME per-call semantics: callers pass v1's `dp` for each label; there are no per-type defaults.
//   - true minus sign (U+2212), thousands separators (en-US)
//   - no "−0" / "+0": a value that rounds to zero is printed unsigned
//   - '+' only when opts.sign is set
//   - null / NaN / ±Infinity -> '–' (en dash)

export interface NumOpts {
  /** prefix '+' on positive values (signed z, pp differences) */
  sign?: boolean;
  /** suffix appended as-is, e.g. '%', ' pp' */
  unit?: string;
}

const fmts = new Map<number, Intl.NumberFormat>();
function nf(dp: number): Intl.NumberFormat {
  let f = fmts.get(dp);
  if (!f) {
    f = new Intl.NumberFormat('en-US', { minimumFractionDigits: dp, maximumFractionDigits: dp });
    fmts.set(dp, f);
  }
  return f;
}

/** v1 CW.num(x, dp, {sign, unit}). */
export function num(x: number | null | undefined, dp = 0, opts: NumOpts = {}): string {
  if (x == null || !Number.isFinite(x)) return '–';
  const s = nf(dp || 0).format(Math.abs(x));
  const zero = Number(s.replace(/,/g, '')) === 0;
  const sign = x < 0 && !zero ? '−' : opts.sign && !zero ? '+' : '';
  return sign + s + (opts.unit || '');
}

/** Integer count with thousands separators: n = 2,930 (AGENTS §9). Same as num(x, 0). */
export const int = (x: number | null | undefined): string => num(x, 0);

/** UTC calendar date from an ISO string (I2 M-20: Intl, not d3-time-format). Default "Oct 15, 2018". */
export function dateUTC(iso: string, opts: Intl.DateTimeFormatOptions = { month: 'short', day: 'numeric', year: 'numeric' }): string {
  const d = new Date(iso.length === 10 ? `${iso}T00:00:00Z` : iso);
  return Number.isNaN(+d) ? '–' : new Intl.DateTimeFormat('en-US', { timeZone: 'UTC', ...opts }).format(d);
}
