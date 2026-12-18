#!/usr/bin/env python3
"""Chapter 0 figures for the website: vote allocation per contest, all-data distributions and the length curve.

Recomputes results.ipynb cells 13, 15 and 17 (project_plots.allocation, .distributions and .relationships) with
the notebook's own functions (src.data.eda) and writes the small series the site draws to
website/src/data/ch0_overview.json. The only caption texts in it are one typical long caption per even contest.

Run from the repository root in the analysis environment, after `python3 -I website/scripts/p3_update.py`:
    .venv/bin/python website/scripts/ch0_export.py [--bundle data/interim/corpus_bundle]
The bundle is the pinned Hugging Face release the notebook loads (DOWNLOAD_FEATURES = True restores it).
Cross-checks: the medians, the longest-tenth values and the vote-allocation medians must equal the numbers
results.ipynb prints, as p3_update.py read them into website/src/data/facts.json. Any mismatch exits 1 and
writes nothing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / 'website'
sys.path.insert(0, str(ROOT))
from src.data.eda import EXTENSION, RANDOM, REFERENCE, label_cohorts, prepare_corpus, rating_curves  # noqa: E402

OUT = WEB / 'src/data/ch0_overview.json'
COLUMNS = ['file', 'cartoon', 'cohort', 'caption', 'n_words', 'votes', 'score', 'z']
# Passed over when picking a typical long caption: a complaint about the contest, not a caption for the drawing.
SKIP = ('Editor, please stop presenting last week',)
COHORTS = {'uniform': REFERENCE, 'uneven': EXTENSION}


def sig(x: float, digits: int = 4) -> float:
    """Float at 4 significant digits (AGENTS §5 determinism)."""
    return 0.0 if x == 0 else float(f'{x:.{digits}g}')


def load(bundle: Path) -> pd.DataFrame:
    parts = sorted((bundle / 'inputs').glob('*.parquet'))
    if not parts:
        sys.exit(f'ch0_export: no inputs in {bundle}; restore the feature bundle first')
    return label_cohorts(pd.concat([pd.read_parquet(p, columns=COLUMNS) for p in parts], ignore_index=True))


def histograms(course: pd.DataFrame) -> dict:
    """The three panels of project_plots.distributions (same bins, values up to the 99.5th percentile), as
    densities, so that the even contests can be compared with all contests. Votes are per factor of ten."""
    out = {}
    for col in ['score', 'n_words', 'votes']:
        values = course.loc[course[col].le(course[col].quantile(.995)), col]
        if col == 'votes':
            bins = np.geomspace(values.min(), values.max(), 36)
        elif col == 'n_words':
            bins = np.arange(values.min() - .5, values.max() + 1.5)
        else:
            bins = 35
        edges = np.histogram_bin_edges(values, bins=bins)
        edges[-1] = np.nextafter(edges[-1], np.inf)     # geomspace can round the last edge below the largest value
        width = np.diff(np.log10(edges) if col == 'votes' else edges)
        out[col] = {'edges': [sig(e) for e in edges], 'log': col == 'votes'}
        for name, group in [('all', course), ('even', course[course.cohort.eq(REFERENCE)])]:
            share = np.histogram(group[col], bins=edges)[0] / len(group)
            out[col][name] = [sig(d) for d in share / width]
    return out


def audit(val) -> list[list]:
    """project_plots.allocation: one row per contest, [contest, Gini of votes, rho(votes, rating), group, corrupted]."""
    _, sources = prepare_corpus()
    s = sources[sources.kept].reset_index()
    # Four old files have corrupted counts (reports/ch3_extension); the notebook keeps them and the chart says so.
    flags = pd.read_csv(ROOT / 'reports/ch3_extension/contests.csv').set_index('cartoon').excluded.eq('corrupted counts')
    s['contest'] = s.official.fillna(s.source_id).astype(int)
    s['group'] = s.cohort.map({REFERENCE: 'even', EXTENSION: 'uneven', RANDOM: 'random'})
    s = s.sort_values('contest')
    if s.contest.duplicated().any() or s.group.isna().any():
        ERRORS.append('audit: duplicated contest number or unknown cohort')
    check(s.group.value_counts().to_dict(), {'uneven': int(val('a2_uneven_pools')), 'even': int(val('a2_uniform_pools')), 'random': 1}, 'audit: contests per group')
    for group, fid in [('even', 'a2_rho_uniform'), ('uneven', 'a2_rho_uneven')]:
        check(round(float(s.rho[s.group.eq(group)].median()), 2), float(val(fid)), fid)
    # The chart's message: only the even contests and contest 540 sit near zero on both measures
    check(set(s.group[s.gini.lt(.06) & s.rho.lt(.06)]), {'even', 'random'}, 'audit: groups near zero on both measures')
    return [[int(r.contest), round(float(r.gini), 3), round(float(r.rho), 3), r.group, int(flags.get(r.source_id, False))]
            for r in s.itertuples()]


def fine_636(course: pd.DataFrame) -> dict:
    """The Reaper's rating histogram in bins of 0.01: five of them make one 0.05 bin of cartoon_636.json."""
    score = course.loc[course.cartoon.eq(636), 'score']
    coarse = json.loads((WEB / 'src/data/cartoon_636.json').read_text())['rating_hist']
    n = round((coarse['edges'][-1] - coarse['edges'][0]) * 100)
    edges = [round(coarse['edges'][0] + i / 100, 2) for i in range(n + 1)]
    counts = np.histogram(score, bins=edges)[0]
    check(counts.reshape(-1, 5).sum(axis=1).tolist(), coarse['counts'], 'fine_636: every five bins')
    return {'edges': edges, 'counts': counts.tolist()}


def long_captions(course: pd.DataFrame) -> dict:
    """One typical long caption per even contest: in its longest tenth (the group of the length curve), the
    caption rated closest to that group's median, so neither the best nor the worst; ties go to the shorter one."""
    d = course[course.cohort.eq(REFERENCE)]
    skip = d.caption.str.startswith(SKIP)
    rank = d.groupby('file', observed=True).n_words.rank(method='average', pct=True)
    out = {}
    for _, g in d[np.floor(rank * 10).ge(9)].groupby('file', observed=True):
        g = g.assign(gap=(g.score - g.score.median()).abs().round(4)).sort_values(['gap', 'n_words', 'caption'])
        c = g[~skip.loc[g.index]].iloc[0]
        out[str(int(c.cartoon))] = {'text': ' '.join(c.caption.split()).strip('"“” '), 'words': int(c.n_words), 'mean': round(float(c.score), 2)}
    return dict(sorted(out.items()))


def curves(course: pd.DataFrame) -> dict:
    """project_plots.relationships: per-pool mean z in ten within-pool rank groups; mean and interquartile band across pools."""
    cohort = course.groupby('file', observed=True).cohort.first()
    out = {}
    for column, key in [('n_words', 'length')]:
        table = rating_curves(course, column)
        out[key] = {}
        for name, label in COHORTS.items():
            c = table.loc[cohort.eq(label)]
            lower, upper = c.quantile([.25, .75]).to_numpy()
            out[key][name] = {'pools': int(len(c)), 'mean': [sig(v) for v in c.mean()],
                              'q25': [sig(v) for v in lower], 'q75': [sig(v) for v in upper],
                              'top_below_zero': int((c[9] < 0).sum())}
    return out


def check(got, want, what):
    if got != want:
        ERRORS.append(f'{what}: computed {got!r}, results.ipynb says {want!r}')


ERRORS: list[str] = []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--bundle', type=Path, default=ROOT / 'data/interim/corpus_bundle')
    bundle = ap.parse_args().bundle.resolve()

    df = load(bundle)
    course = df.loc[df.cohort.isin([REFERENCE, EXTENSION])]
    medians = {name: {'words': float(g.n_words.median()), 'rating': round(float(g.score.median()), 2), 'votes': float(g.votes.median())}
               for name, g in [('all', course), ('uniform', course[course.cohort.eq(REFERENCE)]),
                               ('uneven', course[course.cohort.eq(EXTENSION)])]}
    # Cross-checks against the numbers the notebook prints (facts.json, written by p3_update.py)
    facts = json.loads((WEB / 'src/data/facts.json').read_text())
    facts = facts.get('facts', facts)
    val = lambda k: facts[k]['value']
    data = {'medians': medians, 'hist': histograms(course), 'curves': curves(course), 'audit': audit(val),
            'fine_636': fine_636(course), 'long_captions': long_captions(course),
            'captions': {'course': int(len(course)), 'uniform': int(course.cohort.eq(REFERENCE).sum())}}

    for key, name, field in [('p3_median_words_all', 'all', 'words'), ('p3_median_words_uniform', 'uniform', 'words'),
                             ('p3_median_rating_all', 'all', 'rating'), ('p3_median_rating_uniform', 'uniform', 'rating'),
                             ('p3_median_votes_all', 'all', 'votes'), ('p3_median_votes_uniform', 'uniform', 'votes')]:
        check(medians[name][field], float(val(key)), key)
    length = data['curves']['length']
    check(round(length['uniform']['mean'][9], 2), float(val('a2_longest_z_uniform')), 'a2_longest_z_uniform')
    check(round(length['uneven']['mean'][9], 2), float(val('p3_longest_z_uneven')), 'p3_longest_z_uneven')
    check(length['uniform']['top_below_zero'] + length['uneven']['top_below_zero'], int(val('a2_longest_below_avg')), 'a2_longest_below_avg')
    check(data['captions']['uniform'], int(val('a2_uniform_captions')), 'a2_uniform_captions')
    if ERRORS:
        print('ch0_export FAILED, nothing written:\n  ' + '\n  '.join(ERRORS))
        return 1

    manifest = bundle / 'manifest.json'
    data['meta'] = {
        'source': 'results.ipynb cells 13, 15 and 17: src.utils.project_plots.allocation / distributions / '
                  'relationships, recomputed with src.data.eda on the same inputs',
        'bundle_manifest_sha256': hashlib.sha256(manifest.read_bytes()).hexdigest(),
        'hist': 'Densities for all course captions (381 pools) and for the 22 even contests; each panel shows values '
                'up to the 99.5th percentile of all course captions; votes: density per factor of ten',
        'curves': 'Within each pool, captions ranked by length into ten groups (ties kept together); mean z per group '
                  'per pool; then the mean across pools and the 25th-75th percentile band',
        'audit': 'One row per contest file used in the analysis: [contest number, Gini of votes per caption, Spearman '
                 'rho of votes and rating, group, 1 if the counts are corrupted]',
        'long_captions': long_captions.__doc__.replace('\n   ', ''),
        'cross_checked': 'medians, longest-tenth means and counts, and the median rho of both groups equal the '
                         'values results.ipynb prints',
    }
    text = '{\n' + ',\n'.join(f'"{k}": {json.dumps(data[k], sort_keys=True, ensure_ascii=False)}' for k in sorted(data)) + '\n}\n'
    if not OUT.exists() or OUT.read_text() != text:
        OUT.write_text(text)
        print(f'wrote {OUT.relative_to(ROOT)} ({len(text.encode()):,} bytes)')
    else:
        print('ch0_export: up to date')
    return 0


if __name__ == '__main__':
    sys.exit(main())
