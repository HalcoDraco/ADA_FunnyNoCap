#!/usr/bin/env python3
"""P3 stage of the website data: read the merged analysis (results.ipynb + reports/), recompute nothing.

`export_data.py` converted the v1 prototype, which is not in this repository and predates the team's
integration branch (`zhihao/p3-integration`, merged into `website`). From the merge on, the source of truth
is the executed `../results.ipynb` with all chapters plus the committed `../reports/` (AGENTS §6). This script
reads numbers from those files only (rendered notebook outputs, report CSV/JSON), never typed values, and:

  - adds the facts the P3 story needs and re-points existing facts to the merged files (src/data/facts.json).
    A changed display must be declared in its spec with `was=`, so every change is intended and reviewable;
  - writes the data of the P3 figures (src/data/p3_*.json);
  - regenerates src/data/fact_ids.ts (the renderable ids = the ids used in src/) and src/data/fact_index.json
    (the scenes that use each id), so a new fact renders only once a section uses it (D2a);
  - adds the reviewed P3 copy (the `- ` bullets of STORY_P3.md) to scripts/story_corpus.json as `p3_story`,
    which lint-story.mjs accepts next to the v1 copy;
  - records its inputs and their SHA-256 in src/data/manifest.json (`p3_update`).

Standard library only; run it with any Python 3.10+ from anywhere:
    python3 -I website/scripts/p3_update.py            # writes the outputs that changed
    python3 -I website/scripts/p3_update.py --check    # writes nothing; exit 1 if an output is stale
Cross-checks: results.ipynb must be the notebook that reports/execution_summary.json describes; values read
from report files are compared with the rounded values the notebook prints. Exit 0 OK, 1 failure or stale, 2 usage.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html.parser
import json
import re
import subprocess
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
NOTEBOOK = 'results.ipynb'
MINUS = '−'
INTEGRATION_REF = 'origin/zhihao/p3-integration'
ERRORS: list[str] = []


def fail(msg: str) -> None:
    ERRORS.append(msg)
    print(f'FAIL  {msg}', file=sys.stderr)


def to_float(s) -> float:
    if isinstance(s, (int, float)):
        return float(s)
    t = str(s).strip().replace(MINUS, '-').replace(',', '').replace('%', '').replace('+', '')
    return float(t)


def to_int(s) -> int:
    return int(round(to_float(s)))


# ----------------------------------------------------------------------------- notebook tables


class Tables(html.parser.HTMLParser):
    """Every <table> of a pandas (Styler) HTML output, as head/body rows of cells."""

    def __init__(self) -> None:
        super().__init__()
        self.tables: list[dict] = []
        self.cur: dict | None = None
        self.part = 'head'
        self.row: list | None = None
        self.cell: dict | None = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'table':
            self.cur, self.part = {'head': [], 'body': []}, 'head'
        elif tag in ('thead', 'tbody') and self.cur is not None:
            self.part = 'head' if tag == 'thead' else 'body'
        elif tag == 'tr' and self.cur is not None:
            self.row = []
        elif tag in ('th', 'td') and self.row is not None:
            self.cell = {'tag': tag, 'cls': a.get('class') or '', 'text': '', 'rowspan': int(a.get('rowspan') or 1)}

    def handle_endtag(self, tag):
        if tag in ('th', 'td') and self.cell is not None and self.row is not None:
            self.cell['text'] = ' '.join(self.cell['text'].replace('\xa0', ' ').split())
            self.row.append(self.cell)
            self.cell = None
        elif tag == 'tr' and self.row is not None and self.cur is not None:
            self.cur[self.part].append(self.row)
            self.row = None
        elif tag == 'table' and self.cur is not None:
            self.tables.append(self.cur)
            self.cur = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell['text'] += data


class Grid:
    """One notebook table: rows keyed by the tuple of their row headers, columns by their last heading row."""

    def __init__(self, raw: dict, cell: int, nth: int) -> None:
        self.cell, self.where = cell, f'{NOTEBOOK} cell {cell} table {nth + 1}'
        heads = [r for r in raw['head'] if any('col_heading' in c['cls'] for c in r)] or raw['head'][:1]
        self.cols = [c['text'] for c in heads[-1] if c['tag'] == 'th' and ('col_heading' in c['cls'] or not c['cls'])]
        self.rows: dict[tuple, list[str]] = {}
        carry: dict[int, list] = {}
        for r in raw['body']:
            hdr = [c for c in r if c['tag'] == 'th']
            data = [c['text'] for c in r if c['tag'] == 'td']
            levels, k = [], 0
            for lvl in range(len(hdr) + len(carry)):
                if lvl in carry and carry[lvl][1] > 0:
                    levels.append(carry[lvl][0])
                    carry[lvl][1] -= 1
                elif k < len(hdr):
                    c = hdr[k]
                    k += 1
                    levels.append(c['text'])
                    if c['rowspan'] > 1:
                        carry[lvl] = [c['text'], c['rowspan'] - 1]
            self.rows[tuple(levels)] = data

    def get(self, row: tuple, col: str) -> str:
        if row not in self.rows:
            raise KeyError(f'{self.where}: no row {row}')
        if col not in self.cols:
            raise KeyError(f'{self.where}: no column {col!r} (columns: {self.cols})')
        return self.rows[row][self.cols.index(col)]

    def loc(self, row: tuple, col: str) -> str:
        return f'cell {self.cell} table, row "{" / ".join(row)}", column "{col}"'


# ----------------------------------------------------------------------------- the analysis repository


class Analysis:
    """Read-only access to the analysis repository. Remembers every file it read, for the manifest."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.read: dict[str, str] = {}
        self._csv: dict[str, list[dict]] = {}
        self._json: dict[str, object] = {}
        self._nb: dict | None = None
        self._tables: dict[tuple, Grid] = {}
        self._branch: dict[str, str] = {}

    def file(self, rel: str) -> Path:
        p = self.root / rel
        if not p.is_file():
            raise FileNotFoundError(f'analysis file missing: {rel}')
        if rel not in self.read:
            self.read[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
        return p

    def branch(self, rel: str) -> str:
        """Branch@commit of the last change to the file: the integration branch if it holds that commit."""
        if rel not in self._branch:
            try:
                sha = subprocess.run(['git', '-C', str(self.root), 'log', '-1', '--format=%h', '--', rel],
                                     capture_output=True, text=True, check=True).stdout.strip()
                inside = bool(sha) and subprocess.run(['git', '-C', str(self.root), 'merge-base', '--is-ancestor', sha, INTEGRATION_REF],
                                                      capture_output=True).returncode == 0
            except (OSError, subprocess.CalledProcessError):
                sha, inside = '', False
            self._branch[rel] = f'{"zhihao/p3-integration" if inside else "website"}@{sha}' if sha else 'website (merged zhihao/p3-integration)'
        return self._branch[rel]

    def json(self, rel: str):
        if rel not in self._json:
            self._json[rel] = json.loads(self.file(rel).read_text(encoding='utf-8'))
        return self._json[rel]

    def rows(self, rel: str) -> list[dict]:
        if rel not in self._csv:
            with self.file(rel).open(newline='', encoding='utf-8') as fh:
                self._csv[rel] = list(csv.DictReader(fh))
        return self._csv[rel]

    def row(self, rel: str, **sel) -> dict:
        hits = [r for r in self.rows(rel) if all(r.get(k) == str(v) for k, v in sel.items())]
        if len(hits) != 1:
            raise LookupError(f'{rel}: {len(hits)} rows match {sel}')
        return hits[0]

    def nb(self) -> dict:
        if self._nb is None:
            self._nb = json.loads(self.file(NOTEBOOK).read_text(encoding='utf-8'))
        return self._nb

    def code_cell(self, needle: str) -> int:
        hits = [i for i, c in enumerate(self.nb()['cells']) if c['cell_type'] == 'code' and needle in ''.join(c['source'])]
        if len(hits) != 1:
            raise LookupError(f'{NOTEBOOK}: {len(hits)} code cells contain {needle!r}')
        return hits[0]

    def table(self, needle: str, nth: int = 0) -> Grid:
        """The nth HTML table output of the one code cell whose source contains `needle`."""
        key = (needle, nth)
        if key not in self._tables:
            i = self.code_cell(needle)
            p = Tables()
            for o in self.nb()['cells'][i].get('outputs', []):
                h = ''.join(o.get('data', {}).get('text/html', []))
                if h:
                    p.feed(h)
            if nth >= len(p.tables):
                raise LookupError(f'{NOTEBOOK} cell {i}: {len(p.tables)} tables, wanted table {nth + 1}')
            self._tables[key] = Grid(p.tables[nth], i, nth)
        return self._tables[key]

    def md_output(self, needle: str) -> tuple[int, str]:
        """(cell index, text) of the one rendered Markdown output that contains `needle`."""
        hits = []
        for i, c in enumerate(self.nb()['cells']):
            if c['cell_type'] != 'code':
                continue
            for o in c.get('outputs', []):
                t = ''.join(o.get('data', {}).get('text/markdown', []))
                if needle in t:
                    hits.append((i, t))
        if len(hits) != 1:
            raise LookupError(f'{NOTEBOOK}: {len(hits)} Markdown outputs contain {needle!r}')
        return hits[0]

    def md_cell(self, needle: str) -> tuple[int, str]:
        """(cell index, source) of the one Markdown cell that contains `needle`."""
        hits = [(i, ''.join(c['source'])) for i, c in enumerate(self.nb()['cells'])
                if c['cell_type'] == 'markdown' and needle in ''.join(c['source'])]
        if len(hits) != 1:
            raise LookupError(f'{NOTEBOOK}: {len(hits)} Markdown cells contain {needle!r}')
        return hits[0]


# ----------------------------------------------------------------------------- readers: A -> (value, file, locator)

NUM = r'([+\-−]?[\d,]*\.?\d+)'


def nb_table(needle, row, col, nth=0, cast=to_float):
    def read(A: Analysis):
        g = A.table(needle, nth)
        return cast(g.get(row, col)), NOTEBOOK, g.loc(row, col)
    return read


def nb_md(needle, pattern, groups=(1,), cast=to_float, cell_md=False):
    """Number(s) from the rendered Markdown output (or, with cell_md, the Markdown cell) containing `needle`."""
    def read(A: Analysis):
        i, text = A.md_cell(needle) if cell_md else A.md_output(needle)
        m = re.search(pattern, text)
        if not m:
            raise LookupError(f'{NOTEBOOK} cell {i}: no match for {pattern!r}')
        vals = [cast(m.group(g)) for g in groups]
        quote = m.group(0).replace('**', '')
        kind = 'Markdown cell' if cell_md else 'Markdown output'
        return (vals[0] if len(vals) == 1 else vals), NOTEBOOK, f'cell {i} {kind}: "{quote[:100]}"'
    return read


def csv_val(rel, col, scale=1.0, cast=float, **sel):
    def read(A: Analysis):
        r = A.row(rel, **sel)
        where = ', '.join(f'{k}={v}' for k, v in sel.items())
        return cast(r[col]) * scale, rel, f'row {where}; column {col}' + (f' ×{scale:g}' if scale != 1 else '')
    return read


def kv_val(rel, key, col='value', cast=float):
    """A value of a two-column key/value CSV (first column unnamed, e.g. finalists_test.csv)."""
    def read(A: Analysis):
        hits = [r for r in A.rows(rel) if r.get('') == key]
        if len(hits) != 1:
            raise LookupError(f'{rel}: {len(hits)} rows with key {key!r}')
        return cast(hits[0][col]), rel, f'row "{key}", column {col}'
    return read


def json_val(rel, path: list):
    """A JSON value; a dict step in `path` selects the one list entry whose fields match."""
    def read(A: Analysis):
        node, loc = A.json(rel), []
        for step in path:
            if isinstance(step, dict):
                hits = [e for e in node if all(e.get(k) == v for k, v in step.items())]
                if len(hits) != 1:
                    raise LookupError(f'{rel}: {len(hits)} entries match {step}')
                node = hits[0]
                loc.append('[' + ', '.join(f'{k}="{v}"' for k, v in step.items()) + ']')
            else:
                node = node[step]
                loc.append(f'.{step}')
        return node, rel, ''.join(loc).lstrip('.')
    return read


def both(ra, rb, join=' and '):
    """Two values from one file, as [a, b] (ranges, "X of Y")."""
    def read(A: Analysis):
        a, fa, la = ra(A)
        b, fb, lb = rb(A)
        if fa != fb:
            raise ValueError(f'both(): {fa} and {fb} differ')
        return [a, b], fa, la if la == lb else f'{la}{join}{lb}'
    return read


def checked(primary, *crosschecks, tol=0.0051):
    """`primary` (a report value) must match each cross-check (a value the notebook prints) within `tol`."""
    def read(A: Analysis):
        v, f, loc = primary(A)
        for cc in crosschecks:
            w, fw, lw = cc(A)
            va, wa = (v if isinstance(v, list) else [v]), (w if isinstance(w, list) else [w])
            if len(va) != len(wa) or any(abs(float(x) - float(y)) > tol for x, y in zip(va, wa)):
                raise ValueError(f'{f} {loc} = {v} but {fw} {lw} = {w}')
            loc = f'{loc}; = {fw} {lw}' if fw != f else f'{loc}; = {lw}'
        return v, f, loc
    return read


# ----------------------------------------------------------------------------- display formats (v1 CW.num)


def signed(x: float, dp: int, sign: bool = False) -> str:
    s = f'{abs(x):,.{dp}f}'
    zero = float(s.replace(',', '')) == 0
    return (MINUS if x < 0 and not zero else '+' if sign and not zero else '') + s


def fmt_num(dp, unit='', sign=False):
    return lambda v: signed(v, dp, sign) + unit


def fmt_range(dp, unit='', sign=False):
    return lambda v: f'{signed(v[0], dp, sign)} to {signed(v[1], dp, sign)}{unit}'


def fmt_int(v) -> str:
    return f'{int(v):,}'


def fmt_of(v) -> str:
    return f'{int(v[0]):,} of {int(v[1]):,}'


def fmt_million(dp):
    return lambda v: f'{v / 1e6:.{dp}f} million'


# ----------------------------------------------------------------------------- the specs

SPECS: list[dict] = []
KEEP = object()


def spec(fid, read, fmt, *, label=KEEP, unit=KEEP, caveat=KEEP, post_hoc=KEEP, was=None):
    """A fact read from the merged analysis. For an existing id, omitted fields keep their committed values."""
    SPECS.append(dict(id=fid, read=read, fmt=fmt, label=label, unit=unit, caveat=caveat, post_hoc=post_hoc, was=was))


def new(fid, read, fmt, label, unit, caveat=None, post_hoc=False):
    spec(fid, read, fmt, label=label, unit=unit, caveat=caveat, post_hoc=post_hoc)


CH12 = 'reports/ch12_replication.json'
SUMMARY = 'reports/execution_summary.json'
Q3 = 'reports/ch3_extension/q3_divisive/summary.csv'
VARIANTS = 'reports/ch3_extension/q4_checks/variants.csv'
FINALISTS = 'reports/ch3_extension/q2_rating/finalists_test.csv'
UNI, UNEVEN, R540 = 'Approximately uniform exposure', 'Predominantly uneven exposure', 'Random sampling · Contest 540'
NEIGH = 'neighbour_table = expanded.neighbour_table'
PRED = 'display(expanded.prediction_table(all_scores)'
REVIEW = 'family_review.summary()'
DIVISIVE = 'display(extension.divisive_table()'
FIT = 'Grouping captions into ten image-fit groups'
GAIN = 'Adding the language scores changes accuracy'
MATCHED = dict(sample='vote20', estimator='matched')


def neigh(cohort, rep, field):
    return json_val(CH12, ['neighbours', {'cohort': cohort, 'representation': rep}, field])


def neigh_checked(cohort, rep, field, col):
    return checked(neigh(cohort, rep, field), nb_table(NEIGH, (cohort, rep), col), tol=0.0006 if col == 'Raw ρ' else 0)


# Meet the data (s12): all pools of Chapters 1–2
new('p3_pools_total', json_val(SUMMARY, ['analysis_scope', 'ch1_caption_pools']), fmt_int,
    'Caption pools in Chapters 1–2: the 381 course pools plus random-allocation contest 540', 'pools')
new('p3_captions_total', json_val(SUMMARY, ['analysis_scope', 'ch1_captions']), fmt_million(2),
    'Captions in Chapters 1–2 (all 382 pools)', 'captions')

# The idea travels, but weaker (s06, s11)
spec('a3_rho_minilm_uneven359', neigh_checked(UNEVEN, 'MiniLM', 'rho', 'Raw ρ'), fmt_num(2))
new('p3_positive_minilm_uneven', both(neigh_checked(UNEVEN, 'MiniLM', 'positive', 'Positive pools'), neigh_checked(UNEVEN, 'MiniLM', 'pools', 'Pools')),
    fmt_of, 'Uneven-exposure pools where the MiniLM neighbour score (10 neighbours) correlates positively with rating', 'pools',
    caveat='Adaptive exposure: a separate replication, never pooled with the even contests')
new('p3_rho_minilm_540', neigh_checked(R540, 'MiniLM', 'rho', 'Raw ρ'), fmt_num(2),
    'Spearman correlation of the MiniLM neighbour score with rating, random-allocation contest 540', 'rho',
    caveat='One contest, already inspected during development')
new('p3_rho_tfidf_uniform', neigh_checked(UNI, 'TF-IDF', 'rho', 'Raw ρ'), fmt_num(2),
    'Median per-pool correlation of the TF-IDF (shared words) neighbour score with rating, 22 even contests', 'rho')
new('p3_rho_tfidf_uneven', neigh_checked(UNEVEN, 'TF-IDF', 'rho', 'Raw ρ'), fmt_num(2),
    'Median per-pool correlation of the TF-IDF (shared words) neighbour score with rating, 359 uneven pools', 'rho')

# Meet the data (s04, s05): medians of all course captions and the length curve, read from the Chapter 0 text.
# ch0_export.py recomputes the same values from the feature bundle and fails if they differ.
MEDIANS = 'The medians move from'
LONGEST = 'The longest captions still rate lower'
new('p3_median_words_uniform', nb_md(MEDIANS, r'from ' + NUM + r' to ' + NUM + r' words', (1,), cell_md=True), fmt_int,
    'Median words per caption, 22 even contests', 'words')
new('p3_median_words_all', nb_md(MEDIANS, r'from ' + NUM + r' to ' + NUM + r' words', (2,), cell_md=True), fmt_int,
    'Median words per caption, all 381 course pools', 'words')
new('p3_median_rating_uniform', nb_md(MEDIANS, r'from ' + NUM + r' to ' + NUM + r' on the 1–3', (1,), cell_md=True), fmt_num(2),
    'Median mean rating per caption (1–3 scale), 22 even contests', 'rating')
new('p3_median_rating_all', nb_md(MEDIANS, r'from ' + NUM + r' to ' + NUM + r' on the 1–3', (2,), cell_md=True), fmt_num(2),
    'Median mean rating per caption (1–3 scale), all 381 course pools', 'rating')
new('p3_median_votes_uniform', nb_md(MEDIANS, r'from ' + NUM + r' ratings per caption in P2 to ' + NUM, (1,), cell_md=True), fmt_int,
    'Median ratings per caption, 22 even contests', 'ratings')
new('p3_median_votes_all', nb_md(MEDIANS, r'from ' + NUM + r' ratings per caption in P2 to ' + NUM, (2,), cell_md=True), fmt_int,
    'Median ratings per caption, all 381 course pools', 'ratings')
new('p3_longest_z_uneven', nb_md(LONGEST, NUM + r' in the predominantly uneven-exposure group', cell_md=True), fmt_num(2, ' SD', True),
    'Longest tenth of captions: mean z against its pool, 359 uneven pools', 'SD',
    caveat='Adaptive exposure: a separate replication, never pooled with the even contests')

# Image fit in ten groups per drawing (s06)
FIT_CAVEAT = 'Approximate 95% interval across the 22 drawings'
new('p3_fit_mid_vs_low', nb_md(FIT, r'middle groups rate \*\*' + NUM + r' SDs\*\*'), fmt_num(2, ' SD', True),
    'Image fit, ten groups per drawing: the middle two groups minus the lowest-fit group (mean z over 22 drawings)', 'SD', FIT_CAVEAT)
new('p3_fit_mid_vs_low_ci', nb_md(FIT, r'lowest-fit group \(approximate 95% interval \[' + NUM + ', ' + NUM + r'\]', (1, 2)),
    fmt_range(2, ' SD', True), 'Likely range of the middle-minus-lowest image-fit gap', 'SD')
new('p3_fit_high_vs_mid', nb_md(FIT, r'highest-fit group rates \*\*' + NUM + r' SDs\*\*'), fmt_num(2, ' SD', True),
    'Image fit, ten groups per drawing: the highest-fit group minus the middle two groups (mean z over 22 drawings)', 'SD', FIT_CAVEAT)
new('p3_fit_high_vs_mid_ci', nb_md(FIT, r'relative to the middle \(\[' + NUM + ', ' + NUM + r'\]\)', (1, 2)),
    fmt_range(2, ' SD', True), 'Likely range of the highest-minus-middle image-fit gap', 'SD')


# The family audit (s07, s12)
def review_sum(col):
    def read(A: Analysis):
        g = A.table(REVIEW)
        return sum(to_int(g.get(r, col)) for r in g.rows), NOTEBOOK, f'cell {g.cell} table, column "{col}", summed over the three samples'
    return read


spec('a4_review_families', checked(review_sum('Families'), nb_md('We draw **24 main-cut families**', r'We draw \*\*(\d+) main-cut families', cell_md=True), tol=0),
     fmt_int, caveat='Drawn with probability proportional to size, with quotas for the two small groups; author-confirmed')
spec('a4_review_same_punchline', review_sum('Shared punchline'), fmt_int)
new('p3_review_contrastive', review_sum('Contrastive'), fmt_int,
    'Audited families whose similar words reverse a claim or stance (contrastive)', 'families',
    caveat='Unequal-probability sample: not a population purity estimate')
new('p3_review_uncertain', review_sum('Uncertain'), fmt_int, 'Audited families judged uncertain', 'families')
new('p3_review_strict_fragments', nb_md('fragments 18 of the 19', r'fragments (\d+) of the (\d+) plausible', (1, 2), cell_md=True),
    fmt_of, 'Plausible shared-punchline families that the stricter cut breaks apart', 'families')

# Prediction across samples (s08)
spec('a6_acc_stylelm_ext', nb_table(PRED, (UNEVEN, 'Style + LM'), 'Accuracy'), fmt_num(1, '%'))
new('p3_acc_style_ext', nb_table(PRED, (UNEVEN, 'Style'), 'Accuracy'), fmt_num(1, '%'),
    'Style held-out pair accuracy, uneven-exposure pools (five grouped folds)', '%')
new('p3_pools_pred_ext', nb_table(PRED, (UNEVEN, 'Style + LM'), 'Pools', cast=to_int), fmt_int,
    'Uneven-exposure pools evaluated in pair prediction', 'pools')
new('p3_acc_stylelm_540', nb_table(PRED, (R540, 'Style + LM'), 'Accuracy'), fmt_num(1, '%'),
    'Style + LM pair accuracy on random-allocation contest 540, with models trained on the 22 even contests only', '%',
    caveat='One drawing and 387 pairs, already inspected during development')
new('p3_acc_style_540', nb_table(PRED, (R540, 'Style'), 'Accuracy'), fmt_num(1, '%'),
    'Style pair accuracy on random-allocation contest 540', '%')
new('p3_lm_gain_orig', nb_md(GAIN, r'changes accuracy by \*\*' + NUM + r' percentage points'), fmt_num(1, ' pp', True),
    'Style + LM minus Style pair accuracy, mean over the 22 even contests (leave one drawing out)', 'pp',
    caveat='Tests the three language scores together, not a mechanism')
new('p3_lm_gain_orig_ci', nb_md(GAIN, r'paired interval \*\*\[' + NUM + ', ' + NUM + r'\]', (1, 2)), fmt_range(1, ' pp', True),
    'Paired likely range of the language-score gain, 22 even contests', 'pp')


# The extension by kind of topic (s10)
def divisive(fid, file, sel, row, label):
    rel, base = (Q3, MATCHED) if file == 'summary' else (VARIANTS, {})
    new(fid, checked(csv_val(rel, 'mean', 100, **base, **sel), nb_table(DIVISIVE, row, 'Gap (pp)')), fmt_num(2, ' pp'), label, 'pp')


divisive('p3_q3_politics', 'summary', dict(group='persistent_politics', split='all', level='all'), ('Kind of topic', 'Persistent politics'),
         'Extension: extra extreme-vote share at equal rating, persistent politics (Trump, the Mueller inquiry…) minus plain captions')
divisive('p3_q3_news', 'summary', dict(group='news_event', split='all', level='all'), ('Kind of topic', 'Dated news events'),
         'Extension: extra extreme-vote share at equal rating, dated news events minus plain captions')
divisive('p3_q3_issues', 'summary', dict(group='persistent_issue', split='all', level='all'), ('Kind of topic', 'Persistent issues'),
         'Extension: extra extreme-vote share at equal rating, persistent issues (climate change, #MeToo…) minus plain captions')
divisive('p3_q3_no_trump', 'variants', dict(variant='without Trump', sample='all'), ('Leaving out', 'Without Trump captions'),
         'Extension: extra extreme-vote share at equal rating, topical minus plain captions, Trump captions left out')
new('p3_fin_p', kv_val(FINALISTS, 'p'), fmt_num(4),
    'Extension finalists: share of 10,000 random draws of finalists at least as far from the expected count (two-sided)', 'p')
def scaled(read, k):
    """`read`'s value times k (e.g. a proportion as a percentage)."""
    def r(A: Analysis):
        v, f, loc = read(A)
        return v * k, f, f'{loc} ×{k:g}'
    return r


new('p3_fin_p_pct', checked(scaled(kv_val(FINALISTS, 'p'), 100),
                            scaled(nb_md('only about 1 in 1,000 random draws', r'\(p = ' + NUM + r'\)', cell_md=True), 100)),
    fmt_num(2, '%'), 'Extension finalists: share of 10,000 random draws at least as far from the expected count, in percent', '%')

# The COVID era (s10; notebook cells 83-85). "Without COVID" is planned for P3 and P4 only (covid.csv rows
# "other topical (no COVID) vs plain"; reports/ch3_extension/q5_time/summary.md: "The P3-P4 with/without COVID rows
# were planned"); every other era, the trend and the overall/finalist variants are post hoc. The notebook (cells 74, 83,
# 84) labels the whole era column post hoc; the team is asked to fix that comment (Nathan, 15 Dec).
PLANNED_NO_COVID = ('P3', 'P4')
EPOCHS = 'periods = extension.epoch_table()'
EFFECTS = 'reports/ch3_extension/q5_time/effects_by_time.csv'
COVID = 'reports/ch3_extension/q5_time/covid.csv'
COMPOSITION = 'reports/ch3_extension/q5_time/composition_by_epoch.csv'
COVID_MD = 'In 2020 the drop is a change of topic'
EPOCH_ROWS = {'P0': 'P0 · 2016 campaign', 'P1': 'P1 · early Trump', 'P2': 'P2 · late Trump', 'P3': 'P3 · acute COVID',
              'P4': 'P4 · vaccines, reopening', 'P5': 'P5 · inflation, Ukraine', 'P6': 'P6 · AI and pop era'}
new('p3_covid_share_topical_P3',
    checked(nb_table(EPOCHS, (EPOCH_ROWS['P3'],), 'COVID share of topical (%)'),
            lambda A: (100 * float(A.row(COMPOSITION, epoch='P3')['covid']) / float(A.row(COMPOSITION, epoch='P3')['topical']), COMPOSITION, 'P3 covid/topical'),
            nb_md(COVID_MD, r'about ' + NUM + r'% of topical captions were about COVID', cell_md=True), tol=0.51),
    fmt_num(0, '%'), 'COVID captions as a share of topical captions in the acute COVID period (P3)', '%')
new('p3_q3_covid_P3', checked(csv_val(COVID, 'mean', 100, label='COVID vs plain', question='Q3', epochs='P3'),
                              nb_md(COVID_MD, r'\(' + NUM + r' pp against plain captions\)', cell_md=True)),
    fmt_num(2, ' pp', True), 'Acute COVID period (P3): extra extreme-vote share at equal rating, COVID captions minus plain captions', 'pp',
    caveat='Part of the post hoc COVID check')

# V3 audit #16: the core Chapter 3 gaps showed 1 dp beside 2-dp extension values; the notebook prints 2 dp
# (cell 65 robustness table), each cross-checked with reports/ch3_checks.
ROBUST = 'robustness = ch3_results.robustness_table()'
CH3_SUMMARY, CH3_PLACEBO = 'reports/ch3_checks/summary.csv', 'reports/ch3_checks/placebo/summary.csv'
for fid, rel, sel, row, was in (
        ('a7_extreme_gap_pp', CH3_SUMMARY, dict(variant='main', group='topical'), ('Same votes, other checks', 'All 22 drawings'), '1.4 pp'),
        ('a7_kind_persistent_politics_pp', CH3_SUMMARY, dict(variant='main_by_kind', group='persistent_politics'), ('By kind of topic', 'Persistent politics'), '1.8 pp'),
        ('a7_no_trump_pp', CH3_SUMMARY, dict(variant='no_trump', group='topical'), ('Other samples', 'Without Trump captions'), '1.0 pp'),
        ('a7_placebo_canon_pp', CH3_PLACEBO, dict(family='placebo', group='canon'), ('Placebo', 'Evergreen names (myths, fairy tales, classics)'), '0.2 pp')):
    spec(fid, checked(nb_table(ROBUST, row, 'Gap (pp)'), csv_val(rel, 'mean', 100, check='full', outcome='polar_matched', **sel)), fmt_num(2, ' pp'), was=was)

# Attention: control topics track their views a little too (rigor review B13; notebook cells 72-73)
Q1 = 'reports/ch3_extension/q1_news/pooled.csv'
Q1_TABLE = 'q1_rows = {'
new('p3_q1_controls_rho', checked(csv_val(Q1, 'mean_rho', set='controls (reference)', scope='all'), nb_table(Q1_TABLE, ('Controls (not news)',), 'Mean ρ')),
    fmt_num(2), 'Extension: mean correlation of control topics (films, brands, stars) with their own Wikipedia views, 28 topics', 'rho',
    caveat='Controls are not news; their link is a reference for the topical one')
new('p3_q1_controls_p', checked(csv_val(Q1, 'p_shift', set='controls (reference)', scope='all'), nb_table(Q1_TABLE, ('Controls (not news)',), 'p (shift test)')),
    fmt_num(4), 'Extension: shift-test p-value of the control topics\' link with their own Wikipedia views', 'p')

# Re-read from the merged notebook (their v1 source, notebooks/zhiqian_ch3_world_eda.ipynb, was renamed and re-run)
RELIABILITY = 'display(ch3_results.reliability_table(validation)'
spec('a7_precision', nb_table(RELIABILITY, ('Frozen lexicon', 'All topics'), 'Precision'), lambda v: f'{v * 100:.0f}%')
spec('a7_recall', nb_table(RELIABILITY, ('Frozen lexicon', 'All topics'), 'Recall'), lambda v: f'{v * 100:.0f}%')
spec('a7_topical_share', nb_md('Topical captions are **', r'Topical captions are \*\*' + NUM + r'%\*\*'), fmt_num(1, '%'))


# The news tag is the 17 topical topics; the 3 controls (films, brands, stars) are not news (cell 57, "Topical only")
TOPICAL = ('Frozen lexicon', 'Topical only')
new('p3_precision_news', nb_table(RELIABILITY, TOPICAL, 'Precision'), lambda v: f'{v * 100:.0f}%',
    'Ch3: precision of the news tag (topical topics only)', 'share of tagged captions')
new('p3_recall_news', nb_table(RELIABILITY, TOPICAL, 'Recall'), lambda v: f'{v * 100:.0f}%',
    'Ch3: recall of the news tag (topical topics only)', 'share of news captions')
new('p3_recall_floor_news', nb_table(RELIABILITY, TOPICAL, 'Recall 95%, allowing misses', cast=lambda t: to_float(t.split('–')[0])), lambda v: f'{v * 100:.0f}%',
    'Ch3: lowest recall of the news tag compatible with 0 misses among the sampled untagged captions (95%)', 'share of news captions',
    caveat='A worst case allowed by the thin sample of untagged captions, not an estimate')


def table_rows(needle, kind=lambda k: True, what='topic'):
    def read(A: Analysis):
        g = A.table(needle)
        return sum(kind(g.get(r, 'Kind')) for r in g.rows), NOTEBOOK, f'cell {g.cell} table: number of {what} rows'
    return read


TOPIC_TABLE = 'display(analysis.topic_table(world)'
spec('a7_lexicon_topics', table_rows(TOPIC_TABLE), fmt_int)
new('p3_news_topics', table_rows(TOPIC_TABLE, lambda k: not k.startswith('Control'), 'news topic'), fmt_int,
    'Ch3: news topics in the frozen lexicon (dated events, persistent politics and issues)', 'topics')
new('p3_control_topics', table_rows(TOPIC_TABLE, lambda k: k.startswith('Control'), 'control topic'), fmt_int,
    'Ch3: control topics in the frozen lexicon (pop culture and brands)', 'topics')
spec('a10_core_recall_floor', nb_md('could be as low as', r'could be as low as ' + NUM, cell_md=True), lambda v: f'{v * 100:.0f}%',
     was='about 50%', label='Ch3 core lexicon: lowest recall compatible with 0 misses among the 100 sampled "other" captions (95%)',
     caveat='A worst case allowed by the thin sample of untagged captions, not an estimate')


# ---- ch3 plain rewrite · s09b (User, 18 Dec; OV-57a): "per 100 votes" displays for the s09 fluke checks.
# The same readers as the pp facts (a7_no_trump_pp, a7_placebo_canon_pp above; the notebook's "Without the three drawings"
# row cross-checked with summary.csv): one percentage point of extreme-vote share = one more strong reaction per 100 votes.
# Display only (unit-less, 1 dp); the text around the number says "per 100 votes".
for fid, rel, sel, row, label in (
        ('a7_no_trump_pp_v100', CH3_SUMMARY, dict(variant='no_trump', group='topical'), ('Other samples', 'Without Trump captions'),
         'Gap without Trump captions, as extra strong reactions per 100 votes (= pp of extreme-vote share)'),
        ('a7_placebo_canon_pp_v100', CH3_PLACEBO, dict(family='placebo', group='canon'), ('Placebo', 'Evergreen names (myths, fairy tales, classics)'),
         "Gap for evergreen names (myths, fairy tales, classics) vs plain', as extra strong reactions per 100 votes (= pp)"),
        ('p3_no_dominant_v100', CH3_SUMMARY, dict(variant='no_dominant', group='topical'), ('Other samples', 'Without the three drawings richest in topical captions'),
         'Gap without the three drawings richest in topical captions (19/19 above), as extra strong reactions per 100 votes (= pp)')):
    new(fid, checked(nb_table(ROBUST, row, 'Gap (pp)'), csv_val(rel, 'mean', 100, check='full', outcome='polar_matched', **sel)),
        fmt_num(1), label, 'per 100 votes')


# ---- ch3 plain rewrite · s09a (User, 18 Dec; OV-56a): "per 100 votes" displays of existing gaps. Same sources and
# cross-checks as the original facts; only the display changes (a pp gap is a count per 100 votes, so no unit).
new('a7_extreme_gap_pp_v100',
    checked(nb_table(ROBUST, ('Same votes, other checks', 'All 22 drawings'), 'Gap (pp)'),
            csv_val(CH3_SUMMARY, 'mean', 100, check='full', outcome='polar_matched', variant='main', group='topical')),
    fmt_num(1), 'Extra strong reactions (funny + not funny) of news captions at equal rating, per 100 votes (= a7_extreme_gap_pp)',
    'votes per 100 votes')
new('a10_636_extreme_gap_pp_v100', json_val('website/src/data/ch3_split.json', ['per_contest', {'contest': 636}, 'extreme_gap_pp']),
    fmt_num(1), 'Drawing 636: extra strong reactions of news captions at equal rating, per 100 votes (= a10_636_extreme_gap_pp)',
    'votes per 100 votes', caveat='Only a few topical captions in this contest; per-contest values are noisy.')


# Label- and provenance-only patches (no value change): META[fid] = fields to overwrite.
META: dict[str, dict] = {}


def meta(fid: str, **fields) -> None:
    META.setdefault(fid, {}).update(fields)


# D1 (Nathan, 15 Dec): P3/P4 without COVID were planned (design doc Q5, covid.csv, q5_time/summary.md); later eras are post hoc.
meta('a8_q5_P3_nocovid', label='P3 gap without COVID captions (planned check; the same series for later eras is post hoc)', post_hoc=False)

# Rigor review C2: which image-fit groups form "the middle" was chosen after seeing the curve.
for fid in ('p3_fit_mid_vs_low', 'p3_fit_mid_vs_low_ci', 'p3_fit_high_vs_mid', 'p3_fit_high_vs_mid_ci'):
    meta(fid, post_hoc=True)

# V2 #2: the P2 review CSV (f532ff1) has `same_joke` and `reviewer` empty in all 24 rows: never judged.
meta('a10_game_pairs_unchecked', label='Vs-model game pairs from families drawn for the P2 review, which recorded no verdicts (punchlines never checked)')
meta('a6_game_vs_pairs', label='Vs-model rounds: within-family pairs on even-exposure drawings (2 of the 7 come from audited P3 families)')


# ---- ch3 plain rewrite · s10 (User, 18 Dec; OV-58a): "per 100 votes" displays of existing pp facts.
# Each `<id>_v100` reads the SAME source row as `<id>` (cross-checked against its committed value and source file)
# and only changes the display: one decimal, no unit ("0.8" extra strong reactions per 100 votes = 0.8 pp).
_COMMITTED = json.loads((WEB / 'src/data/facts.json').read_text(encoding='utf-8'))


def v100(base, read):
    old = _COMMITTED[base]

    def r(A: Analysis):
        v, f, loc = read(A)
        if f != old.get('source_file') or abs(v - float(old['value'])) > 0.0006:
            raise ValueError(f'{base}_v100: {f} {loc} = {v}, but {base} is {old.get("value")} from {old.get("source_file")}')
        return v, f, f'{loc}; = {base}, shown per 100 votes'
    new(f'{base}_v100', r, fmt_num(1), f'{old["label"]} (display per 100 votes, 1 dp: the same value as {base})',
        'extra votes per 100', caveat=old.get('caveat'), post_hoc=bool(old.get('post_hoc', False)))


v100('a8_q3_all', csv_val(Q3, 'mean', 100, **MATCHED, group='topical', split='all', level='all'))
v100('a8_q3_epoch_P3', csv_val(Q3, 'mean', 100, **MATCHED, group='topical', split='epoch', level='P3'))
v100('a8_q5_P3_nocovid', csv_val(COVID, 'mean', 100, label='other topical (no COVID) vs plain', question='Q3', epochs='P3'))
v100('p3_q3_covid_P3', csv_val(COVID, 'mean', 100, label='COVID vs plain', question='Q3', epochs='P3'))
v100('p3_q3_politics', csv_val(Q3, 'mean', 100, **MATCHED, group='persistent_politics', split='all', level='all'))
v100('p3_q3_news', csv_val(Q3, 'mean', 100, **MATCHED, group='news_event', split='all', level='all'))
v100('a8_q4_canon', csv_val(VARIANTS, 'mean', 100, variant='placebo: evergreen names (canon)', sample='all'))


# ----------------------------------------------------------------------------- figure data


def p3_prediction(A: Analysis) -> dict:
    """s08 figure: pair accuracy by sample and model (notebook table), the even-contest interval and the LM gain."""
    g = A.table(PRED)
    rows = []
    for name, key in ((UNI, 'uniform'), (UNEVEN, 'uneven'), (R540, 'random540')):
        for model in ('TF-IDF', 'Style', 'Style + LM'):
            rows.append({'sample': key, 'model': model, 'accuracy_pct': to_float(g.get((name, model), 'Accuracy')),
                         'pools': to_int(g.get((name, model), 'Pools')), 'pairs': to_int(g.get((name, model), 'Pairs'))})
    ci, _, ci_loc = nb_md('In the approximately uniform group, Style + LM reaches', r'interval \*\*\[' + NUM + r'%, ' + NUM + r'%\]', (1, 2))(A)
    return {'source_file': NOTEBOOK, 'branch': A.branch(NOTEBOOK), 'locator': f'cell {g.cell} table; {ci_loc}',
            'chance_pct': 50, 'uniform_style_lm_ci_pct': ci, 'rows': rows}


def p3_image_fit(A: Analysis) -> dict:
    """s06 figure: the two image-fit contrasts with their intervals (one notebook Markdown output)."""
    by_id = {s['id']: s for s in SPECS}
    rows = []
    for key, mid, ci in (('mid_vs_low', 'p3_fit_mid_vs_low', 'p3_fit_mid_vs_low_ci'), ('high_vs_mid', 'p3_fit_high_vs_mid', 'p3_fit_high_vs_mid_ci')):
        v = by_id[mid]['read'](A)[0]
        lo, hi = by_id[ci]['read'](A)[0]
        rows.append({'key': key, 'mean_sd': v, 'low_sd': lo, 'high_sd': hi, 'fact': mid, 'fact_ci': ci})
    i, _ = A.md_output(FIT)
    return {'source_file': NOTEBOOK, 'branch': A.branch(NOTEBOOK), 'locator': f'cell {i} Markdown output', 'drawings': 22, 'rows': rows}


DIVISIVE_PICKS = [  # = src/models/ch3x_results.py DIVISIVE_ROWS (the notebook's table), minus the regime rows s10 already shows
    ('all', 'Scope', 'All contests', 'summary', dict(split='all', level='all', group='topical')),
    ('politics', 'Kind of topic', 'Persistent politics', 'summary', dict(split='all', level='all', group='persistent_politics')),
    ('news', 'Kind of topic', 'Dated news events', 'summary', dict(split='all', level='all', group='news_event')),
    ('issues', 'Kind of topic', 'Persistent issues', 'summary', dict(split='all', level='all', group='persistent_issue')),
    ('controls', 'Not news', 'Control topics (films, brands, stars)', 'summary', dict(split='all', level='all', group='control')),
    ('evergreen', 'Not news', 'Evergreen names (placebo)', 'variants', dict(variant='placebo: evergreen names (canon)', sample='all')),
    ('no_trump', 'Leaving out', 'Without Trump captions', 'variants', dict(variant='without Trump', sample='all')),
    ('no_covid', 'Leaving out', 'Without COVID captions', 'variants', dict(variant='without COVID', sample='all')),
]


def p3_divisive(A: Analysis) -> dict:
    """s10 figure: the extension's split by kind of topic and with leave-outs, from the report CSVs."""
    g = A.table(DIVISIVE)
    rows = []
    for key, section, label, file, sel in DIVISIVE_PICKS:
        rel, base = (Q3, MATCHED) if file == 'summary' else (VARIANTS, {})
        r = A.row(rel, **base, **sel)
        row = {'key': key, 'section': section, 'label': label, 'mean_pp': round(100 * float(r['mean']), 4),
               'low_pp': round(100 * float(r['low']), 4), 'high_pp': round(100 * float(r['high']), 4), 'contests': to_int(r['cartoons']),
               'above': to_int(r['above']) if r.get('above') not in (None, '') else None,
               'source_file': rel, 'locator': ', '.join(f'{k}={v}' for k, v in {**base, **sel}.items())}
        for col, k in (('Gap (pp)', 'mean_pp'), ('Low', 'low_pp'), ('High', 'high_pp')):
            if abs(to_float(g.get((section, label), col)) - row[k]) > 0.0051:
                raise ValueError(f'{key}: {rel} {k} = {row[k]} but {g.loc((section, label), col)} = {g.get((section, label), col)}')
        rows.append(row)
    return {'branch': A.branch(Q3), 'notebook': f'{NOTEBOOK} cell {g.cell} table (extension.divisive_table)',
            'note': 'Group minus plain captions: extra extreme-vote share at equal rating (captions with 20 or more votes, matched rating bins), pp.',
            'rows': rows}


def p3_eras(A: Analysis) -> dict:
    """s10 era table: notebook cell 84 (extension.epoch_table), each value cross-checked with the q5_time CSVs."""
    g = A.table(EPOCHS)
    rows = []
    for code, label in EPOCH_ROWS.items():
        r = (label,)
        comp = A.row(COMPOSITION, epoch=code)
        with_ = A.row(EFFECTS, question='Q3', group='topical', by='epoch', level=code)
        without = A.row(EFFECTS, question='Q3', group='topical_no_covid', by='epoch', level=code)
        row = {'epoch': code, 'label': label, 'regimes': g.get(r, 'Regimes'),
               'contests': to_int(g.get(r, 'Contests')),
               'topical_pct': 100 * float(comp['topical']),
               'covid_share_of_topical_pct': 100 * float(comp['covid']) / float(comp['topical']),
               'gap_pp': 100 * float(with_['mean']), 'gap_low_pp': 100 * float(with_['low']), 'gap_high_pp': 100 * float(with_['high']),
               'gap_no_covid_pp': 100 * float(without['mean']), 'gap_no_covid_low_pp': 100 * float(without['low']),
               'gap_no_covid_high_pp': 100 * float(without['high']), 'no_covid_post_hoc': code not in PLANNED_NO_COVID}
        for col, k, tol in (('Topical share (%)', 'topical_pct', 0.0051), ('COVID share of topical (%)', 'covid_share_of_topical_pct', 0.0051),
                            ('Gap, all topical (pp)', 'gap_pp', 0.0051), ('Gap, without COVID (pp)', 'gap_no_covid_pp', 0.0051)):
            if abs(to_float(g.get(r, col)) - row[k]) > tol:
                raise ValueError(f'{code}: CSV {k} = {row[k]:.4f} but {g.loc(r, col)} = {g.get(r, col)}')
        if to_int(with_['cartoons']) != row['contests'] or to_int(without['cartoons']) != row['contests']:
            raise ValueError(f'{code}: {EFFECTS} has {with_["cartoons"]} contests, {g.loc(r, "Contests")} = {row["contests"]}')
        if code in PLANNED_NO_COVID:
            check_planned_no_covid(A, code, without)
        rows.append({k: (round(v, 6) if isinstance(v, float) else v) for k, v in row.items()})
    return {'source_file': NOTEBOOK, 'branch': A.branch(NOTEBOOK), 'locator': f'cell {g.cell} table (extension.epoch_table)',
            'cross_checks': [EFFECTS, COMPOSITION],
            'note': ('Contests = contests in the split (enough news captions to measure it), not all contests of the era. '
                     'Topical share = share of all captions; COVID share = share of topical captions. Gap = extra extreme-vote share at '
                     'equal rating, topical minus plain captions, pp. "Without COVID" leaves COVID captions out (plain group unchanged) '
                     'was planned for P3 and P4; for the other eras it was added after seeing the results (post hoc).'),
            'rows': rows}


def check_planned_no_covid(A: Analysis, code: str, without: dict) -> None:
    """The planned P3/P4 rows of covid.csv must equal the effects_by_time.csv series value."""
    plan = A.row(COVID, label='other topical (no COVID) vs plain', question='Q3', epochs=code)
    for col in ('mean', 'low', 'high'):
        if abs(float(plan[col]) - float(without[col])) > 1e-9:
            raise ValueError(f'{code}: {COVID} planned {col} {plan[col]} != {EFFECTS} {without[col]}')


def ext_split_by_regime(A: Analysis) -> dict:
    """Refresh the era rows of the committed src/data/ext_split_by_regime.json from effects_by_time.csv at full precision
    (its 4-decimal values were rounded twice on display, e.g. P5 without COVID 0.69499 showed +0.70 where the notebook
    prints +0.69); "without COVID" is planned for P3/P4 and post hoc elsewhere. Other rows are kept."""
    d = json.loads((WEB / 'src/data/ext_split_by_regime.json').read_text(encoding='utf-8'))
    for r in d['rows']:
        if r['section'] not in ('epoch', 'epoch_no_covid'):
            continue
        group = 'topical' if r['section'] == 'epoch' else 'topical_no_covid'
        e = A.row(EFFECTS, question='Q3', group=group, by='epoch', level=r['key'])
        for k, col in (('mean_pp', 'mean'), ('low_pp', 'low'), ('high_pp', 'high')):
            new_v = round(100 * float(e[col]), 6)
            if abs(new_v - r[k]) > 0.00006:
                raise ValueError(f'ext_split_by_regime {r["label"]}: {k} {r[k]} vs {EFFECTS} {new_v}')
            r[k] = new_v
        r['source_file'], r['locator'] = EFFECTS, f'question=Q3, group={group}, by=epoch, level={r["key"]}'
        if group == 'topical_no_covid':
            if r['key'] in PLANNED_NO_COVID:
                check_planned_no_covid(A, r['key'], e)
                r['post_hoc'] = False
                r['note'] = f'Planned check ({COVID}, other topical (no COVID) vs plain; q5_time/summary.md)'
            else:
                r['post_hoc'] = True
                r['note'] = 'Added after seeing the results (q5_time/summary.md; effects_by_time.csv post_hoc=True)'
    d['branch'] = A.branch(EFFECTS)
    return d


WORLD_REPORT = 'reports/ch3_world_report.md'
POLAR = 'polar = analysis.world_summary(world_scores, ["polar_matched", "polar_adjusted"])'


def ch3_checks(A: Analysis) -> dict:
    """Patch s09 stamps of the committed src/data/ch3_checks.json (rigor review A6, B3; OV-59b); keep the others.
    A6: the controls stamp quoted +0.48 pp (free controls only, summary.csv control_free); the notebook row is all
    controls, cell 63: +0.36 pp (-0.10 to +0.82), 14/16, so it is not clearly above zero.
    B3: "no single topic" reflects too few contests per topic (low power), not evidence of no link.
    OV-59b: the finding is called "divided votes" on the page (never "split" or "extreme votes"), so the two
    questions that named it are set here; the notebook row names in `source` keep the notebook's own words."""
    d = json.loads((WEB / 'src/data/ch3_checks.json').read_text(encoding='utf-8'))
    g = A.table(POLAR)
    row = ('Extreme-vote share · same rating bin', 'Controls')
    mean, low, high = (to_float(g.get(row, c)) for c in ('Mean', 'Low', 'High'))
    above, n = to_int(g.get(row, 'Above plain')), to_int(g.get(row, 'Drawings'))
    by_id = {c['id']: c for c in d['checks']}
    by_id['main_gap']['question'] = 'More divided votes at equal rating?'
    by_id['vote_halves']['question'] = 'Same votes used twice? (rating from one half, divided votes from the other)'
    c = by_id['controls']
    c.update(label='not clearly above zero', verdict='mixed',
             result=f'{signed(mean, 2, True)} pp (95% CI {signed(low, 2)} to {signed(high, 2)}); above plain in {above}/{n}',
             source=f'{NOTEBOOK} cell {g.cell} table, row "Extreme-vote share · same rating bin / Controls"')
    # V3 #9: the length stamp cited the renamed Chapter 3 EDA notebook; the merged results.ipynb does not repeat it.
    ln = by_id['length']
    if '+0.014, 22/22' not in A.file(WORLD_REPORT).read_text(encoding='utf-8'):
        raise ValueError(f'{WORLD_REPORT}: length check "+0.014, 22/22" not found')
    ln['source'] = f'{WORLD_REPORT} · "Length" (+0.014, 22/22)'
    a = by_id['attention_single']
    a.update(label='none shown', verdict='neutral')
    if 'too few contests' not in a.get('caveat', ''):
        a['caveat'] = 'Each topic has only a few contests, so a real link could easily be missed; this is not evidence of no link.'
    d['meta']['branch'] = A.branch(NOTEBOOK)
    return d


REVIEW_CSV = 'reports/review/family_review.csv'
VERDICT = {'same_punchline': 'same', 'shared_topic_only': 'contrast', 'uncertain': 'uncertain'}
GROUP = {'Approximately uniform exposure': 'even', 'Predominantly uneven exposure': 'uneven', 'Random sampling · Contest 540': 'random'}


def family_review(A: Analysis) -> dict:
    """s07 gallery: the 24 hand-checked families, read as recorded in the worksheet (ratings are not in it)."""
    with (A.root / REVIEW_CSV).open(encoding='utf-8', newline='') as fh:
        rows = list(csv.DictReader(fh))
    by_id = {s['id']: s for s in SPECS}
    want = {k: by_id[f]['read'](A)[0] for k, f in (('all', 'a4_review_families'), ('same', 'a4_review_same_punchline'),
                                                   ('contrast', 'p3_review_contrastive'), ('uncertain', 'p3_review_uncertain'))}
    got = {'all': len(rows), **{v: sum(VERDICT[r['human_label']] == v for r in rows) for v in ('same', 'contrast', 'uncertain')}}
    if got != want:
        raise SystemExit(f'{REVIEW_CSV} disagrees with the notebook review table: {got} vs {want}')
    fams = []
    for r in rows:
        caps = [c.strip() for c in r['captions'].split('\n') if c.strip()]
        if len(caps) != int(r['size']):
            raise SystemExit(f'{REVIEW_CSV} case {r["case_id"]}: {len(caps)} captions, size {r["size"]}')
        v = VERDICT[r['human_label']]
        fams.append({'case': int(r['case_id']), 'title': r['title'], 'group': GROUP[r['cohort']], 'verdict': v,
                     'captions': caps, 'reason': r['reason'] if v != 'same' else '', 'drawing': int(r['cartoon'])})
    return {'source_file': REVIEW_CSV, 'branch': A.branch(REVIEW_CSV), 'locator': 'worksheet rows; counts checked against the notebook review table',
            'families': fams}


FIGURES = {'ch3_checks.json': ch3_checks, 'p3_prediction.json': p3_prediction, 'p3_image_fit.json': p3_image_fit, 'p3_divisive.json': p3_divisive,
           'p3_eras.json': p3_eras, 'ext_split_by_regime.json': ext_split_by_regime, 'family_review.json': family_review}


# ----------------------------------------------------------------------------- outputs


def pretty(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def compact(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, separators=(',', ':'), sort_keys=True, allow_nan=False) + '\n').encode()


SCENE_FILE = re.compile(r'(?:^|/)(?:S(\d\d)[A-Za-z]|s(\d\d)/)')
SCAN = ('src/sections', 'src/charts', 'src/components', 'src/layouts', 'src/pages')
NOT_A_USE = {'src/components/FactsIndex.astro', 'src/components/Badge.astro'}  # the index itself; a default prop value


def strip_comments(src: str) -> str:
    src = re.sub(r'<!--.*?-->', ' ', src, flags=re.S)
    src = re.sub(r'/\*.*?\*/', ' ', src, flags=re.S)
    return re.sub(r'(^|[\s;{}()])//[^\n]*', r'\1', src)


def usage(ids) -> dict[str, list[str]]:
    """Scenes (s00…s12, or 'base' for the page shell) whose source files mention each fact id."""
    scenes: dict[str, set] = {i: set() for i in ids}
    pat = re.compile(r'\b(' + '|'.join(sorted(map(re.escape, ids), key=len, reverse=True)) + r')\b')
    for folder in SCAN:
        for p in sorted((WEB / folder).rglob('*')):
            rel = p.relative_to(WEB).as_posix()
            if p.suffix not in ('.astro', '.svelte', '.ts') or rel in NOT_A_USE:
                continue
            m = SCENE_FILE.search(rel)
            scene = f's{m.group(1) or m.group(2)}' if m and folder in ('src/sections', 'src/charts') else 'base'
            for hit in pat.finditer(strip_comments(p.read_text(encoding='utf-8'))):
                scenes[hit.group(1)].add(scene)
    return {i: sorted(s, key=lambda x: (x == 'base', x)) for i, s in scenes.items()}


def story_lines() -> list[str]:
    """The `- ` bullets of STORY_P3.md: the reviewed P3 copy, one story string per bullet."""
    p = WEB / 'STORY_P3.md'
    return [ln[2:].strip() for ln in p.read_text(encoding='utf-8').splitlines() if ln.startswith('- ')] if p.is_file() else []


def build(A: Analysis) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    summary = A.json(SUMMARY)
    nb_sha = hashlib.sha256(A.file(NOTEBOOK).read_bytes()).hexdigest()
    if nb_sha != summary.get('notebook_sha256'):
        fail(f'{NOTEBOOK} sha256 {nb_sha[:12]} is not the notebook {SUMMARY} describes ({str(summary.get("notebook_sha256"))[:12]})')

    facts = json.loads((WEB / 'src/data/facts.json').read_text(encoding='utf-8'))
    for s in SPECS:
        try:
            value, src, loc = s['read'](A)
        except Exception as e:  # noqa: BLE001 - every failure is reported; nothing is written
            fail(f'{s["id"]}: {e}')
            continue
        display = s['fmt'](value)
        old = facts.get(s['id'], {})
        if old and old.get('display') != display and s['was'] != old.get('display'):
            fail(f'{s["id"]}: display would change {old.get("display")!r} -> {display!r}; declare was={old.get("display")!r}')
            continue
        if s['was'] is not None and old.get('display') not in (s['was'], display):
            fail(f'{s["id"]}: was={s["was"]!r} but the committed display is {old.get("display")!r}')
            continue

        def pick(k, default=None):
            return old.get(k, default) if s[k] is KEEP else s[k]

        label, unit, caveat = pick('label'), pick('unit'), pick('caveat')
        if not label:
            fail(f'{s["id"]}: a new fact needs a label')
            continue
        rec = {'value': value, 'display': display, 'label': label, 'source_file': src, 'locator': loc,
               'branch': A.branch(src), 'post_hoc': bool(pick('post_hoc', False)), 'source': f'{src} · {loc}', 'story': True}
        if unit:
            rec['unit'] = unit
        if caveat:
            rec['caveat'] = caveat
        m = re.match(r'^(\d[\d,]*) of (\d[\d,]*)$', display)
        if m:
            rec['of'] = int(m.group(2).replace(',', ''))
        facts[s['id']] = rec

    # Provenance of the facts no spec re-reads: point them at files that exist after the merge.
    read_ids = {s['id'] for s in SPECS}
    for fid, rec in facts.items():
        if fid in read_ids:
            continue
        src = rec.get('source_file', '')
        if src and (A.root / src).is_file():
            A.file(src)
            rec['branch'] = A.branch(src)
            continue
        m = re.match(r'^(?:W|ch3_website_artifact)/assets/data/([\w.-]+\.json)', src)
        site = next((f'website/{d}/{m.group(1)}' for d in ('src/data', 'public/data') if m and (WEB / d / m.group(1)).is_file()), None)
        if site:
            rec['derived_from'] = src
            rec['source_file'], rec['branch'] = site, A.branch(site)
            rec['source'] = f'{site} · {rec.get("locator", "")}'.rstrip(' ·')
            rec['new'] = True  # computed for the site from raw data; the notebook does not print it (AGENTS §5)
        elif src:
            rec['new'] = True
            rec.setdefault('provenance_note', 'Built for the v1 prototype from raw data; its working file is not in the repository.')
    for fid, fields in META.items():
        if fid not in facts:
            fail(f'META {fid}: no such fact')
            continue
        facts[fid].update(fields)

    for name, fn in FIGURES.items():
        try:
            out[f'src/data/{name}'] = compact(fn(A))
        except Exception as e:  # noqa: BLE001
            fail(f'{name}: {e}')

    # D2a: renderable ids = the ids src/ uses, in first-use order (the committed order, then new ids by scene)
    old_index = json.loads((WEB / 'src/data/fact_index.json').read_text(encoding='utf-8'))
    used = usage(sorted(facts))
    order = [r['id'] for r in old_index if used.get(r['id'])]
    added = sorted((i for i in facts if used[i] and i not in order), key=lambda i: (used[i][0], i))
    index = [{'id': i, 'scenes': used[i]} for i in order + added]
    out['src/data/fact_index.json'] = pretty(index)
    out['src/data/fact_ids.ts'] = (
        '// GENERATED by scripts/p3_update.py (first written by export_data.py from V1). Do not edit.\n'
        '// D2a: only these ids may be rendered (<Fact>, the s12 index): the fact ids src/ uses, in first-use order.\n'
        'export const USED_FACT_IDS = [\n' + ''.join(f"  '{r['id']}',\n" for r in index) + '] as const;\n\n'
        'export type FactId = (typeof USED_FACT_IDS)[number];\n').encode()
    out['src/data/facts.json'] = pretty(facts)

    corpus = json.loads((WEB / 'scripts/story_corpus.json').read_text(encoding='utf-8'))
    corpus['p3_story'] = story_lines()
    corpus['note'] = (corpus['note'].split(' P3:')[0] + ' P3: `p3_story` = the bullets of STORY_P3.md (story copy written '
                      'after the merge of zhihao/p3-integration), added by scripts/p3_update.py.')
    out['scripts/story_corpus.json'] = pretty(corpus)

    manifest = json.loads((WEB / 'src/data/manifest.json').read_text(encoding='utf-8'))
    manifest.setdefault('v1_notebook_sha256', manifest.get('notebook_sha256'))
    manifest.setdefault('v1_execution_summary_sha256', manifest.get('execution_summary_sha256'))
    manifest['notebook_sha256'] = nb_sha
    manifest['execution_summary_sha256'] = A.read[SUMMARY]
    manifest['build_time'] = sorted(set(manifest['build_time']) | set(FIGURES))
    manifest['rows']['facts'] = len(facts)
    manifest['rows']['renderable_facts'] = len(index)
    story = WEB / 'STORY_P3.md'
    manifest['p3_update'] = {
        'generator': 'scripts/p3_update.py (reads the merged results.ipynb and reports/; no recomputation)',
        'inputs_sha256': dict(sorted(A.read.items())),
        'story_p3_sha256': hashlib.sha256(story.read_bytes()).hexdigest() if story.is_file() else None,
        'facts_read': len(SPECS),
    }
    out['src/data/manifest.json'] = pretty(manifest)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--analysis', default=str(WEB.parent), help='analysis repository root (default: the parent of website/)')
    ap.add_argument('--check', action='store_true', help='write nothing; exit 1 if an output would change')
    args = ap.parse_args()
    root = Path(args.analysis).resolve()
    if not (root / NOTEBOOK).is_file():
        print(f'usage: no {NOTEBOOK} in {root}', file=sys.stderr)
        return 2
    files = build(Analysis(root))
    if ERRORS:
        print(f'p3_update: {len(ERRORS)} check(s) failed; nothing written', file=sys.stderr)
        return 1
    stale = sorted(k for k, b in files.items() if not (WEB / k).is_file() or (WEB / k).read_bytes() != b)
    if args.check:
        for k in stale:
            print(f'stale: {k}')
        print('p3_update --check: ' + ('up to date' if not stale else f'{len(stale)} file(s) stale; run scripts/p3_update.py'))
        return 1 if stale else 0
    for k in stale:
        (WEB / k).write_bytes(files[k])
        print(f'wrote {k}')
    print(f'p3_update: {len(SPECS)} facts read, {len(files)} outputs, {len(stale)} changed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
