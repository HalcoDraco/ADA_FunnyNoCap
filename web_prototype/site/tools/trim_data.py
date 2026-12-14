#!/usr/bin/env python3
"""trim_data.py — make the shipped data files small (owner: B1). Python stdlib only.

Reads W/assets/data/*.json (and assets/img/descriptions.json), writes trimmed, minified
copies keyed by the name scenes pass to CW.data(name). Trims follow validation/W3_G2.md I6/I7.

    python3 site/tools/trim_data.py OUT_DIR [name ...]     # default: every known name

Rules:
- similarity_636 is built from similarity_636_safe.json ONLY (W2 B1, design 5b). The raw
  similarity_636.json is never read. Caption text exists only where allowlisted is true.
- Image paths are rewritten to dist paths: img/cartoon_636.jpg for 636, img/uniform/<id>.jpg
  for the 22 uniform drawings, null when we do not ship the drawing.
- Provenance metadata such as producer/generated_by is dropped (W2 privacy note).
To ask for a field that is trimmed away: add a line to site/NOTES.md and message B1.
"""
import json
import os
import struct
import sys
from pathlib import Path

W = Path(__file__).resolve().parents[2]
ASSETS = W / 'assets'
DATA = ASSETS / 'data'
IMG = ASSETS / 'img'

DROP_KEYS = {'producer', 'produced_by', 'generated_by', 'agent'}


def rnd(x, dp):
    if isinstance(x, float):
        r = round(x, dp)
        return int(r) if r == int(r) and dp == 0 else r
    return x


def round_all(obj, dp):
    if isinstance(obj, float):
        return round(obj, dp)
    if isinstance(obj, list):
        return [round_all(v, dp) for v in obj]
    if isinstance(obj, dict):
        return {k: round_all(v, dp) for k, v in obj.items()}
    return obj


def drop_meta(obj):
    if isinstance(obj, dict):
        return {k: drop_meta(v) for k, v in obj.items() if k not in DROP_KEYS}
    if isinstance(obj, list):
        return [drop_meta(v) for v in obj]
    return obj


def pick(d, keys):
    return {k: d[k] for k in keys if k in d}


def load(name):
    with open(DATA / name, encoding='utf-8') as f:
        return json.load(f)


def img_path(cartoon):
    """dist path for a drawing id, or None if we do not ship it."""
    try:
        c = int(cartoon)
    except (TypeError, ValueError):
        return None
    if c == 636:
        return 'img/cartoon_636.jpg'
    if (IMG / 'uniform' / f'{c}.jpg').exists():
        return f'img/uniform/{c}.jpg'
    if (IMG / 'extra' / f'{c}.jpg').exists():
        return f'img/extra/{c}.jpg'
    return None


# Alt text for drawings shipped only for the scene-7 family lab (written from viewing the image).
EXTRA_ALT = {
    774: 'On a beach, a dripping-wet pirate walks out of the sea and gestures to a woman in a deck chair.',
    783: 'A head of broccoli lies on a therapist\'s couch while a man in a shirt and tie listens from an armchair.',
}


def drawing_alt(cartoon):
    try:
        c = int(cartoon)
    except (TypeError, ValueError):
        return None
    with open(IMG / 'descriptions.json', encoding='utf-8') as f:
        d = json.load(f)
    return (d.get(str(c)) or {}).get('alt') or EXTRA_ALT.get(c)


def jpeg_size(path):
    """(width, height) of a JPEG, stdlib only."""
    with open(path, 'rb') as f:
        data = f.read()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seglen = struct.unpack('>H', data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h, w = struct.unpack('>HH', data[i + 5:i + 9])
            return w, h
        i += 2 + seglen
    raise ValueError(f'no SOF marker in {path}')


# ---------------------------------------------------------------- per-file trims

def t_similarity_636():
    d = load('similarity_636_safe.json')
    keep = ['id', 'x', 'y', 'density', 'density_decile', 'mean_rating', 'z', 'votes', 'n_words',
            'text', 'nearest_caption', 'allowlisted']
    pts = []
    for p in d['points']:
        q = pick(p, keep)
        if not q.get('allowlisted'):
            q['text'] = None
            q['nearest_caption'] = None
        for k, dp in (('x', 3), ('y', 3), ('density', 3), ('mean_rating', 3), ('z', 2)):
            if q.get(k) is not None:
                q[k] = round(q[k], dp)
        pts.append(q)
    meta = drop_meta(d['meta'])
    meta.pop('source_file', None)
    return {'text_policy': d['text_policy'], 'meta': round_all(meta, 4), 'points': pts}


def t_ext_timeline():
    d = load('ext_timeline.json')
    keep = ['contest', 'deadline', 'epoch', 'regime', 'captions', 'topical_pct', 'covid_pct',
            'q3_gap_pp', 'q3_se_pp', 'anchor_core22', 'covid_epoch']
    rows = []
    for c in d['contests']:
        q = pick(c, keep)
        for k in ('topical_pct', 'covid_pct', 'q3_gap_pp', 'q3_se_pp'):
            if q.get(k) is not None:
                q[k] = round(q[k], 2)
        rows.append(q)
    out = {k: d[k] for k in ('note', 'covid_topic_window', 'anchor_core22') if k in d}
    out['epochs'] = round_all(d['epochs'], 2)
    out['regimes'] = d['regimes']
    out['contests'] = rows
    return out


def t_length_by_pool():
    d = load('length_by_pool.json')
    keep = ['image_id', 'cohort', 'in_381_count', 'longest_z', 'shortest_z', 'exposure_rho', 'n_captions']
    pools = []
    for p in d['pools']:
        q = pick(p, keep)
        for k in ('longest_z', 'shortest_z', 'exposure_rho'):
            if q.get(k) is not None:
                q[k] = round(q[k], 3)
        pools.append(q)
    return {'meta': drop_meta(d['meta']), 'summary': round_all(d['summary'], 4), 'pools': pools}


def t_rho_by_pool():
    d = load('rho_by_pool.json')
    pools = [{'pool': p['pool'], 'cohort': p['cohort'],
              'tfidf_rho': None if p.get('tfidf_rho') is None else round(p['tfidf_rho'], 3)}
             for p in d['pools']]
    meta = pick(d['meta'], ['description', 'post_hoc', 'note'])
    out = {'meta': meta}
    for k in ('official_medians', 'official_k_sizes_fluency_adjusted_median',
              'official_decile_gap_minilm_uniform22', 'tfidf_decile_curve_uniform22'):
        if k in d:
            out[k] = round_all(d[k], 4)
    out['pools'] = pools
    return out


def t_wording_coefs():
    d = load('wording_coefs.json')
    d.pop('specifications', None)
    return round_all(drop_meta(d), 4)


def t_game_pairs():
    d = drop_meta(load('game_pairs.json'))
    for key in ('hook_pairs', 'vs_model_pairs'):
        for p in d.get(key, []):
            p['image'] = img_path(p.get('cartoon'))
    return d


def t_families_examples():
    d = drop_meta(load('families_examples.json'))
    for fam in d.get('families', []):
        fam['image'] = img_path(fam.get('cartoon'))
        fam['alt'] = drawing_alt(fam.get('cartoon'))
    return d


def t_drawings():
    """descriptions.json -> {id: {alt, official_contest, src, w, h}} (src = what we ship)."""
    with open(IMG / 'descriptions.json', encoding='utf-8') as f:
        d = json.load(f)
    out = {}
    for k, v in d.items():
        src = img_path(k)
        rec = {'alt': v.get('alt'), 'official_contest': v.get('official_contest')}
        if src:
            w, h = jpeg_size(IMG / src[len('img/'):])
            rec.update(src=src, w=w, h=h)
        out[k] = rec
    return out


def plain(fname):
    return lambda: drop_meta(load(fname))


TRIMS = {
    'similarity_636': t_similarity_636,
    'ext_timeline': t_ext_timeline,
    'length_by_pool': t_length_by_pool,
    'rho_by_pool': t_rho_by_pool,
    'wording_coefs': t_wording_coefs,
    'game_pairs': t_game_pairs,
    'families_examples': t_families_examples,
    'drawings': t_drawings,
    'cartoon_636': plain('cartoon_636.json'),
    'ch3_checks': plain('ch3_checks.json'),
    'ch3_split': plain('ch3_split.json'),
    'ch3_weekly': plain('ch3_weekly.json'),
    'exposure_two_contests': plain('exposure_two_contests.json'),
    'ext_finalists': plain('ext_finalists.json'),
    'ext_lag_profile': plain('ext_lag_profile.json'),
    'ext_split_by_regime': plain('ext_split_by_regime.json'),
    'wording_pairs': plain('wording_pairs.json'),
}


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def trim(names, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sizes = {}
    for n in names:
        if n not in TRIMS:
            raise KeyError(f'unknown data name {n!r}; known: {", ".join(sorted(TRIMS))}')
        text = dumps(TRIMS[n]())
        (out_dir / f'{n}.json').write_text(text, encoding='utf-8')
        sizes[n] = len(text.encode('utf-8'))
    return sizes


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    names = sys.argv[2:] or sorted(TRIMS)
    s = trim(names, sys.argv[1])
    for k, v in sorted(s.items()):
        print(f'{k:24s} {v/1024:7.1f} KB')
    print(f'{"total":24s} {sum(s.values())/1024:7.1f} KB')
