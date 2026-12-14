#!/usr/bin/env python3
"""export_data.py: convert the validated v1 data into the v2 (Astro) data layout. Stdlib only.

v2 does NOT recompute any analysis. It converts what v1 already validated and ships:
  - V1/facts.json (only facts that have a `display` string; `display` is kept verbatim),
  - V1/assets/data/*.json through V1/site/tools/trim_data.py (the exact v1 trims),
  - the drawings v1 ships (V1/assets/img/...), copied once per drawing id.

Usage (from anywhere; paths are explicit, nothing machine-specific is baked in):

    python3 scripts/export_data.py --v1 PATH/TO/ch3_website_artifact [--out WEBSITE_DIR]
                                   [--analysis PATH/TO/ADA_FunnyNoCap] [--check] [--no-images]

    --v1        the v1 prototype folder `ch3_website_artifact` (default: $V1_DIR). REQUIRED: the exports are
                frozen copies of v1's validated data and can only be regenerated where that folder
                exists (OVERRIDES OV-24, D13a). Builds never need it: the outputs are committed.
    --out       the website folder to write into (default: the parent of this script's folder,
                i.e. website/ when the script lives in website/scripts/).
    --analysis  optional analysis repo; if given, headline facts are also asserted against
                reports/execution_summary.json and its notebook_sha256 goes into the manifest.
    --check     write nothing; regenerate in memory and FAIL if any output file differs
                (determinism / staleness check).
    --no-images do not copy drawings into src/assets/cartoons/.

Writes (relative to --out):
    src/data/facts.json         {id: {value, display, unit, label, source, source_file, locator,
                                  branch, post_hoc, [of], [caveat], story}}  (sorted, indented)
    src/data/fact_index.json    v1 first-use order of facts + scenes that use each (s12 table)
    src/data/fact_ids.ts        the 102 ids v1 renders, as a TS union type (D2a: only these may be rendered)
    scripts/story_corpus.json   story.md reader lines + v1 scene/base HTML text (lint-story.mjs only; not shipped)
    src/data/manifest.json      input SHA-256s, row counts, exclusions; no timestamps
    src/data/<name>.json        small chart data, imported at build time
    public/data/<name>.json     large chart data, fetched lazily (relative URL)
    src/assets/cartoons/<id>.jpg  the 24 drawings v1 ships (one file per id, largest v1 copy)

v2 amendments (B1, 14 Dec): D13a (--v1 required, clear error), D1a (official contest numbers for 774
and 783, from the analysis repo's reports/ch3_extension/contests.csv), D2a (fact_ids.ts: only the
ids v1 uses can be rendered).

Exit status: 0 OK, 1 any cross-check / budget / determinism FAIL, 2 usage error.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # never write __pycache__ into the read-only v1 folder

# ----------------------------------------------------------------------------- configuration

# v1 data names that v1 actually ships (site/dist/data). ext_lag_profile is trimmed by v1 but
# never loaded by a scene, so it is not shipped (BRIEF_v2: use only what v1 ships).
SHIPPED = [
    'cartoon_636', 'ch3_checks', 'ch3_split', 'ch3_weekly', 'drawings', 'exposure_two_contests',
    'ext_finalists', 'ext_split_by_regime', 'ext_timeline', 'families_examples', 'game_pairs',
    'length_by_pool', 'rho_by_pool', 'similarity_636', 'wording_coefs', 'wording_pairs',
]
# Fetched lazily from public/data/ (too big for island props / the src/data budget).
# .astro frontmatter may still import them at build time to server-render the default state,
# but they must never be passed whole as island props.
LAZY = {'similarity_636', 'ext_timeline', 'length_by_pool'}

# Drawings: id -> v1 source file (relative to V1/assets/img), the largest copy v1 ships.
def drawing_sources(img_dir):
    out = {}
    for p in sorted((img_dir / 'uniform').glob('*.jpg')):
        out[int(p.stem)] = f'uniform/{p.name}'
    for p in sorted((img_dir / 'extra').glob('*.jpg')):
        out[int(p.stem)] = f'extra/{p.name}'
    for i in (635, 636):                       # 720 px copies v1 ships for the hero / scene 6
        out[i] = f'cartoon_{i}.jpg'
    return dict(sorted(out.items()))

# D1a: official contest numbers for the two extension drawings. descriptions.json covers only the 22
# uniform drawings. Source: ADA_FunnyNoCap/reports/ch3_extension/contests.csv (columns cartoon,official),
# rows 774 -> 774 and 783 -> 783. Verified against that file whenever --analysis is given.
EXTRA_OFFICIAL = {774: 774, 783: 783}

# Budgets (AGENTS.md §5)
BUDGET_SRC_DATA = 300 * 1024          # bytes, total of src/data/*.json
BUDGET_LAZY_GZ = 250 * 1024           # bytes gzipped, per public/data file
BUDGET_PUBLIC_TOTAL = 5 * 1024 * 1024
PROP_SOFT_LIMIT = 20 * 1024           # island props (AGENTS §9): warn only

# Fact fields carried over (agent / used_in_story / duplicates / canonical_id are v1 bookkeeping)
FACT_KEEP = ('value', 'display', 'unit', 'label', 'source_file', 'locator', 'branch', 'post_hoc', 'caveat')

# Headline cross-checks against the full v1 facts.json: id -> (value, display or None)
HEADLINE = {
    'a2_uniform_captions': (137879, '137,879'),
    'a2_uniform_pools': (22, '22'),
    'a2_uniform_ratings': (26690143, '26.7 million'),
    'a2_course_pools': (381, '381'),
    'a2_uneven_pools': (359, '359'),
    'a2_all_captions': (2279945, None),        # Ch1-2 caption count; has no display in v1
    'a8_n_contests': (378, '378'),
    'a8_n_captions': (2255721, '2,255,721'),
    'a10_ext_years': ([2016, 2024], '2016–2024'),
    'a1_ch3x_anchor': (23, '23'),
}

fails, warns = [], []


def FAIL(msg):
    fails.append(msg)


def WARN(msg):
    warns.append(msg)


def check(cond, msg):
    if not cond:
        FAIL(msg)
    return cond


# ----------------------------------------------------------------------------- helpers

def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dumps_compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), sort_keys=True, allow_nan=False) + '\n'


def dumps_pretty(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + '\n'


def load_trim_module(v1):
    path = v1 / 'site' / 'tools' / 'trim_data.py'
    spec = importlib.util.spec_from_file_location('v1_trim_data', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # Guard: the raw similarity file must never be read (BRIEF_v2, v1 design 5b).
    orig = mod.load

    def safe_load(name):
        if name == 'similarity_636.json':
            raise RuntimeError('refusing to read assets/data/similarity_636.json (unsafe); use the _safe file')
        return orig(name)
    mod.load = safe_load
    return mod


def strings(obj, out):
    if isinstance(obj, str):
        out.add(obj)
    elif isinstance(obj, list):
        for v in obj:
            strings(v, out)
    elif isinstance(obj, dict):
        for v in obj.values():
            strings(v, out)
    return out


IMG_RE = re.compile(r'^img/(?:cartoon_|uniform/|extra/)(\d+)\.jpg$')


def to_v2(obj):
    """v1 `image: "img/..."` -> v2 `drawing: <id>|null` (images come from astro:assets by id)."""
    if isinstance(obj, list):
        return [to_v2(v) for v in obj]
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k == 'image' and (v is None or (isinstance(v, str) and v.startswith('img/'))):
                m = IMG_RE.match(v) if v else None
                if v and not m:
                    FAIL(f'unexpected image path {v!r}')
                out['drawing'] = int(m.group(1)) if m else None
            else:
                out[k] = to_v2(v)
        return out
    return obj


OF_RE = re.compile(r'^(\d[\d,]*) of (\d[\d,]*)$')


def convert_fact(fid, f, story_ids):
    rec = {k: f[k] for k in FACT_KEEP if k in f and f[k] not in (None, '')}
    rec['post_hoc'] = bool(f.get('post_hoc'))
    rec['source'] = f"{f['source_file']} · {f['locator']}"
    rec['story'] = fid in story_ids
    m = OF_RE.match(f['display'])
    if m:  # "22 of 22" -> of: 22 (parsed, never typed)
        x, y = int(m.group(1).replace(',', '')), int(m.group(2).replace(',', ''))
        if check(x == f['value'], f'fact {fid}: display {f["display"]!r} does not start with value {f["value"]}'):
            rec['of'] = y
    return rec


def display_consistency(fid, f):
    """Heuristic: a plain int/float value should appear in its display. Warnings only."""
    v, d = f['value'], f['display']
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return
    plain = d.replace('−', '-').replace('+', '').replace(',', '')
    cands = set()
    if isinstance(v, int):
        cands |= {str(v), f'{v:,}'.replace(',', '')}
    else:
        for dp in range(0, 5):
            cands.add(f'{v:.{dp}f}')
            cands.add(f'{v * 100:.{dp}f}')          # share shown as percent
        cands.add(f'{abs(v):g}')
    if any(c in plain for c in cands):
        return
    if re.search(r'million|billion|in \d|×|x$', d):
        return
    WARN(f'fact {fid}: value {v!r} not visible in display {d!r} (check by eye)')


# ----------------------------------------------------------------------------- v1 fact usage

PH = re.compile(r'\{\{([A-Za-z0-9_]+)(?:\|raw)?\}\}')
JS_FACT = re.compile(r'''CW\.fact(?:El)?\(\s*['"]([A-Za-z0-9_]+)['"]''')


def fact_usage(v1):
    """Replicates v1 build.py note_used(): first-use order over s00..s12 (html, then js), then base."""
    scn = v1 / 'site' / 'src' / 'scenes'
    order, used_in = [], {}

    def note(sid, ids):
        for fid in ids:
            if fid not in used_in:
                used_in[fid] = []
                order.append(fid)
            if sid not in used_in[fid]:
                used_in[fid].append(sid)
    for n in range(13):
        sid = f's{n:02d}'
        h, j = scn / f'{sid}.html', scn / f'{sid}.js'
        ids = PH.findall(h.read_text(encoding='utf-8')) if h.exists() else []
        js = JS_FACT.findall(j.read_text(encoding='utf-8')) if j.exists() else []
        note(sid, list(dict.fromkeys(ids)) + [i for i in dict.fromkeys(js) if i not in ids])
    note('base', list(dict.fromkeys(PH.findall((v1 / 'site' / 'src' / 'base.html').read_text(encoding='utf-8')))))
    return order, used_in


def dist_facts_order(v1):
    p = v1 / 'site' / 'dist' / 'index.html'
    if not p.exists():
        return None
    return re.findall(r'<tr id="f-([A-Za-z0-9_]+)">', p.read_text(encoding='utf-8'))


# ----------------------------------------------------------------------------- story corpus (lint only)

INLINE_TAGS = r'(?:b|i|em|strong|span|q|a|abbr|sup|sub|small|code|use|svg|path|circle|button)'


def html_text(src):
    """Visible text of a v1 html fragment, placeholders kept; inline tags vanish, block tags break lines."""
    import html as _html
    t = re.sub(r'<!--.*?-->', '', src, flags=re.S)
    t = re.sub(r'<(script|style)\b.*?</\1>', '', t, flags=re.S)
    t = re.sub(rf'</?{INLINE_TAGS}\b[^>]*>', '', t)
    t = re.sub(r'<[^>]+>', '\n', t)
    lines = [re.sub(r'\s+', ' ', _html.unescape(x)).strip() for x in t.split('\n')]
    return [x for x in lines if re.search(r'[A-Za-z]', x)]


def story_corpus(v1):
    story = [ln[2:].strip() for ln in (v1 / 'story.md').read_text(encoding='utf-8').splitlines()
             if ln.startswith('> ') and ln[2:].strip()]
    import html as _html
    html, emph = [], []
    scn = v1 / 'site' / 'src' / 'scenes'
    for p in sorted(scn.glob('s*.html')) + [v1 / 'site' / 'src' / 'base.html']:
        src = p.read_text(encoding='utf-8')
        html += html_text(src)
        for m in re.finditer(r'<(strong|b)\b[^>]*>(.*?)</\1>', src, flags=re.S):   # v1 emphasis, for EMPHASIS.md (D23)
            t = re.sub(r'\s+', ' ', _html.unescape(re.sub(r'<[^>]+>', '', m.group(2)))).strip()
            if t:
                emph.append({'scene': p.stem, 'text': t})
    for ln in story:
        for m in re.finditer(r'\*\*(.+?)\*\*', ln):
            emph.append({'scene': 'story.md', 'text': m.group(1)})
    return {'story_md': story, 'v1_html': html, 'v1_emphasis': emph,
            'note': 'Generated by export_data.py for scripts/lint-story.mjs. Reader lines of V1 story.md and the '
                    'visible text of V1 site/src/scenes/*.html + base.html. Not shipped.'}


# ----------------------------------------------------------------------------- main export

def build(v1, analysis, with_images):
    """Return {relative_path: bytes} plus a report dict. Pure: writes nothing."""
    files, report = {}, {'data': {}}
    facts_all = json.loads((v1 / 'facts.json').read_text(encoding='utf-8'))
    story = (v1 / 'story.md').read_text(encoding='utf-8')
    story_ids = set(PH.findall(story))

    # ---- facts
    for fid, (val, disp) in HEADLINE.items():
        f = facts_all.get(fid)
        if check(f is not None, f'headline fact {fid} missing from v1 facts.json'):
            check(f['value'] == val, f'headline fact {fid}: value {f["value"]!r} != expected {val!r}')
            if disp is not None:
                check(f.get('display') == disp, f'headline fact {fid}: display {f.get("display")!r} != {disp!r}')
    check(facts_all['a2_uniform_pools']['value'] + facts_all['a2_uneven_pools']['value']
          == facts_all['a2_course_pools']['value'], 'uniform (22) + uneven (359) pools != 381')

    facts = {}
    for fid in sorted(facts_all):
        f = facts_all[fid]
        if not f.get('display'):
            continue
        check(f.get('id', fid) == fid, f'fact {fid}: id field {f.get("id")!r} differs from key')
        facts[fid] = convert_fact(fid, f, story_ids)
        display_consistency(fid, f)
    for fid in sorted(story_ids):
        check(fid in facts, f'story.md uses {{{{{fid}}}}} but it has no display in facts.json')

    order, used_in = fact_usage(v1)
    for fid in order:
        check(fid in facts, f'v1 scene code uses fact {fid} which has no display')
    dist_order = dist_facts_order(v1)
    if dist_order is not None and dist_order != order:
        WARN('fact first-use order differs from the v1 dist s12 table (v1 dist may be stale)')
    files['src/data/facts.json'] = dumps_pretty(facts).encode('utf-8')
    files['src/data/fact_index.json'] = dumps_pretty(
        [{'id': fid, 'scenes': used_in[fid]} for fid in order]).encode('utf-8')
    files['scripts/story_corpus.json'] = dumps_pretty(story_corpus(v1)).encode('utf-8')
    files['src/data/fact_ids.ts'] = (
        '// GENERATED by scripts/export_data.py from V1 site/src (v1 first-use order). Do not edit.\n'
        '// D2a: only these ids may be rendered (<Fact>, the s12 index). Others need I1 sign-off via COPY_ADDITIONS.md.\n'
        'export const USED_FACT_IDS = [\n' + ''.join(f"  '{fid}',\n" for fid in order) + '] as const;\n'
        'export type FactId = (typeof USED_FACT_IDS)[number];\n').encode('utf-8')
    report['facts'] = {'exported': len(facts), 'in_story_md': len(story_ids), 'used_by_v1_scenes': len(order),
                       'v1_total': len(facts_all)}

    # ---- chart data via v1 trims
    td = load_trim_module(v1)
    dist_data = v1 / 'site' / 'dist' / 'data'
    v1_strings = set()
    for name in SHIPPED:
        obj = td.TRIMS[name]()
        dpath = dist_data / f'{name}.json'
        if dpath.exists():
            shipped = json.loads(dpath.read_text(encoding='utf-8'))
            check(shipped == obj, f'{name}: v1 trim output differs from v1 site/dist/data (stale dist or changed assets)')
            strings(shipped, v1_strings)
        else:
            WARN(f'{name}: no v1 dist copy to compare with')
            strings(obj, v1_strings)
        if name == 'drawings':
            continue  # rebuilt below for v2
        out = to_v2(obj)
        files[f'{"public" if name in LAZY else "src"}/data/{name}.json'] = dumps_compact(out).encode('utf-8')
        report['data'][name] = out

    # ---- drawings (v2: 24 ids incl. 774, 783; dims from the file copied)
    img = v1 / 'assets' / 'img'
    desc = json.loads((img / 'descriptions.json').read_text(encoding='utf-8'))
    srcs = drawing_sources(img)
    drawings = {}
    for cid, rel in srcs.items():
        d = desc.get(str(cid), {})
        alt = d.get('alt') or td.EXTRA_ALT.get(cid)
        check(bool(alt), f'drawing {cid}: no alt text')
        w, h = td.jpeg_size(img / rel)
        official = d.get('official_contest') or EXTRA_OFFICIAL.get(cid)
        check(isinstance(official, int), f'drawing {cid}: no official contest number (D1a, credit "Contest {{official}}")')
        drawings[str(cid)] = {'alt': alt, 'official_contest': official,
                              'file': f'{cid}.jpg', 'w': w, 'h': h,
                              'uniform': str(cid) in desc}
        if with_images:
            files[f'src/assets/cartoons/{cid}.jpg'] = (img / rel).read_bytes()
    files['src/data/drawings.json'] = dumps_compact(drawings).encode('utf-8')
    report['drawings'] = drawings

    # ---- data cross-checks
    D = report['data']
    sim = D['similarity_636']['points']
    check(len(sim) == 600, f'similarity_636: {len(sim)} points, expected 600')
    allow = [p for p in sim if p.get('allowlisted')]
    check(len(allow) == 60, f'similarity_636: {len(allow)} allowlisted, expected 60')
    check(all(p.get('text') is None and p.get('nearest_caption') is None for p in sim if not p.get('allowlisted')),
          'similarity_636: a non-allowlisted point carries caption text')
    n_ext = facts_all['a8_n_contests']['value']
    tl = D['ext_timeline']['contests']
    check(len(tl) == n_ext, f'ext_timeline: {len(tl)} contests != a8_n_contests {n_ext}')
    yrs = sorted({int(str(c['deadline'])[:4]) for c in tl if c.get('deadline')})
    check(yrs and [yrs[0], yrs[-1]] == facts_all['a10_ext_years']['value'],
          f'ext_timeline deadlines span {yrs[:1]}..{yrs[-1:]}, facts say {facts_all["a10_ext_years"]["value"]}')
    # anchor_core22 marks the 22 core contests; a1_ch3x_anchor (23) = those 22 + contest 540
    core = [c['contest'] for c in tl if c.get('anchor_core22')]
    check(len(core) == facts_all['a2_uniform_pools']['value'] == facts_all['a1_ch3x_anchor']['value'] - 1,
          f'ext_timeline: {len(core)} anchor_core22 contests, expected 22 (= a1_ch3x_anchor - 1)')
    check(all(635 <= c <= 659 for c in core), 'ext_timeline: an anchor_core22 contest lies outside 635-659')
    for nm, key in (('rho_by_pool', 'pools'), ('length_by_pool', 'pools')):
        pools = D[nm][key]
        uni = sum(1 for p in pools if 'uniform' in str(p.get('cohort', '')).lower())
        check(uni == facts_all['a2_uniform_pools']['value'], f'{nm}: {uni} uniform pools != 22')
        report.setdefault('rows', {})[nm] = {'pools': len(pools), 'uniform': uni}
    uniform_ids = {int(k) for k, v in drawings.items() if v['uniform']}
    check(len(uniform_ids) == 22, f'drawings: {len(uniform_ids)} uniform drawings, expected 22')
    check(set(drawings) == {str(i) for i in sorted(uniform_ids | {774, 783})},
          f'drawings: unexpected id set {sorted(drawings)}')
    for nm in ('game_pairs', 'families_examples'):
        for did in re.findall(r'"drawing":(\d+)', dumps_compact(D[nm])):
            check(did in drawings, f'{nm}: references drawing {did} that is not shipped')
    # no new caption texts: every string in v2 data existed in v1 shipped data
    v2_strings = set()
    for nm, obj in D.items():
        strings(obj, v2_strings)
    new = sorted(s for s in v2_strings - v1_strings if len(s) > 3)
    check(not new, f'{len(new)} string(s) not present in v1 shipped data, e.g. {new[:3]}')
    blob = b''.join(v for k, v in files.items() if k.endswith('.json'))
    check(b'"img/' not in blob, 'a v1 img/ path survived the conversion')

    # ---- optional: analysis repo
    manifest_extra = {}
    if analysis:
        es = json.loads((analysis / 'reports' / 'execution_summary.json').read_text(encoding='utf-8'))
        check(es.get('captions') == facts_all['a2_uniform_captions']['value'],
              f'execution_summary captions {es.get("captions")} != a2_uniform_captions')
        check(es.get('cartoons') == facts_all['a2_uniform_pools']['value'],
              f'execution_summary cartoons {es.get("cartoons")} != a2_uniform_pools')
        manifest_extra['notebook_sha256'] = es.get('notebook_sha256')
        cpath = analysis / 'reports' / 'ch3_extension' / 'contests.csv'
        if check(cpath.exists(), f'{cpath} missing (needed to verify the 774/783 official numbers, D1a)'):
            import csv
            with cpath.open(encoding='utf-8', newline='') as fh:
                off = {int(r['cartoon']): r['official'] for r in csv.DictReader(fh) if r.get('cartoon', '').isdigit()}
            for cid, num in EXTRA_OFFICIAL.items():
                check(str(off.get(cid)) == str(num), f'contests.csv: cartoon {cid} official {off.get(cid)!r} != {num} (D1a)')
        manifest_extra['execution_summary_sha256'] = sha256_file(analysis / 'reports' / 'execution_summary.json')

    # ---- manifest (no timestamps)
    inputs = {'facts.json': sha256_file(v1 / 'facts.json'), 'story.md': sha256_file(v1 / 'story.md'),
              'site/tools/trim_data.py': sha256_file(v1 / 'site' / 'tools' / 'trim_data.py'),
              'assets/img/descriptions.json': sha256_file(img / 'descriptions.json')}
    for p in sorted((v1 / 'assets' / 'data').glob('*.json')):
        if p.name != 'similarity_636.json':
            inputs[f'assets/data/{p.name}'] = sha256_file(p)
    rows = {'facts': len(facts), 'drawings': len(drawings),
            'similarity_636.points': len(sim), 'similarity_636.allowlisted': len(allow),
            'ext_timeline.contests': len(tl)}
    for nm, r in report.get('rows', {}).items():
        rows[f'{nm}.pools'] = r['pools']
    manifest = {'generator': 'scripts/export_data.py (v1 conversion, no recomputation)',
                'inputs_sha256': inputs, 'rows': rows,
                'build_time': sorted(k[len('src/data/'):] for k in files if k.startswith('src/data/')),
                'lazy': sorted(k[len('public/data/'):] for k in files if k.startswith('public/data/')),
                'excluded': {'assets/data/similarity_636.json': 'raw captions, unsafe; never read',
                             'ext_lag_profile': 'trimmed by v1 but not shipped by any scene'},
                **manifest_extra}
    files['src/data/manifest.json'] = dumps_pretty(manifest).encode('utf-8')
    return files, report


def budgets(files):
    rows = []
    src_total = pub_total = 0
    for k in sorted(files):
        if not k.endswith('.json'):
            continue
        b = files[k]
        gz = len(gzip.compress(b, compresslevel=9, mtime=0))
        rows.append((k, len(b), gz))
        if k.startswith('src/data/'):
            src_total += len(b)
            if len(b) > PROP_SOFT_LIMIT and not k.endswith(('facts.json', 'fact_index.json')):
                WARN(f'{k}: {len(b)/1024:.1f} KB > 20 KB: pass slices, not the whole file, as island props')
        else:
            pub_total += len(b)
            check(gz <= BUDGET_LAZY_GZ, f'{k}: {gz/1024:.1f} KB gz > 250 KB budget')
    check(src_total <= BUDGET_SRC_DATA, f'src/data total {src_total/1024:.1f} KB > 300 KB budget')
    check(pub_total <= BUDGET_PUBLIC_TOTAL, f'public/data total {pub_total/1024:.1f} KB > 5 MB budget')
    return rows, src_total, pub_total


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--v1', default=os.environ.get('V1_DIR'))
    ap.add_argument('--out', default=str(Path(__file__).resolve().parents[1]))
    ap.add_argument('--analysis', default=None)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--no-images', action='store_true')
    a = ap.parse_args()
    if not a.v1:
        ap.error('--v1 PATH (or $V1_DIR) is required: the path to the v1 prototype folder "ch3_website_artifact". '
                 'The exports in src/data and public/data are committed, so you only need this to regenerate them '
                 '(see website/README.md, "Data export").')
    v1, out = Path(a.v1).resolve(), Path(a.out).resolve()
    need = ['facts.json', 'story.md', 'site/tools/trim_data.py', 'site/src/scenes', 'assets/img/descriptions.json']
    missing = [n for n in need if not (v1 / n).exists()]
    if missing:
        ap.error(f'--v1 {v1} does not look like the v1 prototype folder (missing: {", ".join(missing)})')
    if a.analysis and not (Path(a.analysis) / 'reports' / 'execution_summary.json').exists():
        ap.error(f'--analysis {a.analysis}: reports/execution_summary.json not found')
    analysis = Path(a.analysis).resolve() if a.analysis else None

    files, report = build(v1, analysis, not a.no_images)
    rows, src_total, pub_total = budgets(files)

    if a.check:
        for k, b in sorted(files.items()):
            p = out / k
            if not p.exists() or p.read_bytes() != b:
                FAIL(f'--check: {k} is missing or differs from a fresh export')
    elif not fails:
        for sub in ('src/data', 'public/data', 'src/assets/cartoons'):
            d = out / sub
            if d.exists():  # remove only files this script owns (json in data dirs, jpg in cartoons)
                for p in d.iterdir():
                    if p.is_file() and p.suffix in ('.json', '.jpg') and f'{sub}/{p.name}' not in files:
                        p.unlink()
        for k, b in files.items():
            p = out / k
            p.parent.mkdir(parents=True, exist_ok=True)
            if not p.exists() or p.read_bytes() != b:
                p.write_bytes(b)

    print(f'export: v1={v1}\n        out={out}{"  (check only)" if a.check else ""}')
    f = report['facts']
    print(f'facts: {f["exported"]} exported (of {f["v1_total"]} in v1; story.md uses {f["in_story_md"]}, '
          f'v1 scenes use {f["used_by_v1_scenes"]}); drawings: {len(report["drawings"])}')
    print(f'{"file":44s} {"bytes":>9s} {"gzip":>8s}')
    for k, n, gz in rows:
        print(f'{k:44s} {n:9d} {gz:8d}')
    img_bytes = sum(len(v) for k, v in files.items() if k.endswith('.jpg'))
    print(f'{"src/data total (budget 300 KB)":44s} {src_total:9d}')
    print(f'{"public/data total (budget 5 MB)":44s} {pub_total:9d}')
    print(f'{"src/assets/cartoons (" + str(sum(k.endswith(".jpg") for k in files)) + " jpg)":44s} {img_bytes:9d}')
    for w in warns:
        print('WARN ', w)
    for e in fails:
        print('FAIL ', e)
    print('== export ' + ('FAILED' if fails else 'OK'))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
