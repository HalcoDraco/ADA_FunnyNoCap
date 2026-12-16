#!/usr/bin/env python3
"""Chapter 0 figures for the website: all-data distributions and the length / exposure rating curves.

Recomputes results.ipynb cells 15 and 17 (project_plots.distributions and .relationships) from the saved
feature bundle, with the notebook's own functions (src.data.eda.rating_curves, label_cohorts), and writes the
small series the site draws to website/src/data/ch0_overview.json. No caption text, no per-caption rows.

Run from the repository root in the analysis environment, after `python3 -I website/scripts/p3_update.py`:
    .venv/bin/python website/scripts/ch0_export.py [--bundle data/interim/corpus_bundle]
The bundle is the pinned Hugging Face release the notebook loads (DOWNLOAD_FEATURES = True restores it).
Cross-checks: the medians and the longest-tenth values must equal the numbers results.ipynb prints, as
p3_update.py read them into website/src/data/facts.json. Any mismatch exits 1 and writes nothing.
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
from src.data.eda import EXTENSION, REFERENCE, label_cohorts, rating_curves  # noqa: E402

OUT = WEB / 'src/data/ch0_overview.json'
COLUMNS = ['file', 'cohort', 'n_words', 'votes', 'score', 'z']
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
    """The three panels of project_plots.distributions: values up to the 99.5th percentile, % of all course captions."""
    out = {}
    for col in ['score', 'n_words', 'votes']:
        values = course.loc[course[col].le(course[col].quantile(.995)), col]
        if col == 'votes':
            bins = np.geomspace(values.min(), values.max(), 36)
        elif col == 'n_words':
            bins = np.arange(values.min() - .5, values.max() + 1.5)
        else:
            bins = 35
        counts, edges = np.histogram(values, bins=bins)
        out[col] = {'edges': [sig(e) for e in edges], 'pct': [sig(100 * c / len(course)) for c in counts],
                    'shown_max': sig(float(values.max())), 'log': col == 'votes'}
    return out


def curves(course: pd.DataFrame) -> dict:
    """project_plots.relationships: per-pool mean z in ten within-pool rank groups; mean and interquartile band across pools."""
    cohort = course.groupby('file', observed=True).cohort.first()
    out = {}
    for column, key in [('n_words', 'length'), ('votes', 'votes')]:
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
    data = {'medians': medians, 'hist': histograms(course), 'curves': curves(course),
            'captions': {'course': int(len(course)), 'uniform': int(course.cohort.eq(REFERENCE).sum())}}

    # Cross-checks against the numbers the notebook prints (facts.json, written by p3_update.py)
    facts = json.loads((WEB / 'src/data/facts.json').read_text())
    facts = facts.get('facts', facts)
    val = lambda k: facts[k]['value']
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
        'source': 'results.ipynb cells 15 and 17: src.utils.project_plots.distributions / relationships, '
                  'recomputed with src.data.eda.rating_curves on the feature bundle inputs',
        'bundle_manifest_sha256': hashlib.sha256(manifest.read_bytes()).hexdigest(),
        'hist': 'All course captions (381 pools); each panel shows values up to its 99.5th percentile, '
                'as % of all course captions; votes bins are logarithmic',
        'curves': 'Within each pool, captions ranked by length or by number of votes into ten groups (ties kept '
                  'together); mean z per group per pool; then the mean across pools and the 25th-75th percentile band',
        'cross_checked': 'medians, longest-tenth means and counts equal the values results.ipynb prints',
    }
    text = json.dumps(data, sort_keys=True, ensure_ascii=False, indent=1) + '\n'
    if not OUT.exists() or OUT.read_text() != text:
        OUT.write_text(text)
        print(f'wrote {OUT.relative_to(ROOT)} ({len(text.encode()):,} bytes)')
    else:
        print('ch0_export: up to date')
    return 0


if __name__ == '__main__':
    sys.exit(main())
