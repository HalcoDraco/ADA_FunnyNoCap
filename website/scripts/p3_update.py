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


FIGURES = {'p3_prediction.json': p3_prediction, 'p3_image_fit.json': p3_image_fit, 'p3_divisive.json': p3_divisive}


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
