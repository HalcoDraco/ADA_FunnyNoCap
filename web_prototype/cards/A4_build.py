"""Build A4 facts and family examples from repo files (read-only) and local raw summaries."""
import json, re, subprocess, os
import numpy as np, pandas as pd

REPO = '/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap'
W = '/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact'
REF = 'origin/roger/p3-preparation'
RAW = REPO + '/data/raw/nextml/summaries/'
C = ['not_funny', 'somewhat_funny', 'funny']

def show(path, ref=REF):
    return subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True, text=True, check=True).stdout

commit = subprocess.run(['git', '-C', REPO, 'rev-parse', '--short', REF], capture_output=True, text=True).stdout.strip()
BR = f'{REF} ({commit})'
nb = json.loads(show('results.ipynb'))
ch12 = json.loads(show('reports/ch12_replication.json'))
proto = json.loads(show('reports/review/protocol.json'))
samp = json.loads(show('reports/review/sampling.json'))
from io import StringIO
rv = pd.read_csv(StringIO(show('reports/review/family_review.csv')))
cd = pd.read_csv(StringIO(show('reports/review/cut_diagnostics.csv')))

def cell_text(i):
    c = nb['cells'][i]; out = ''.join(c['source'])
    for o in c.get('outputs', []):
        d = o.get('data', {})
        for k in ('text/markdown', 'text/html'):
            if k in d: out += '\n' + ''.join(d[k])
    return out

def must(i, s):
    assert s in cell_text(i), (i, s)

facts = []
def F(id, value, unit, label, source_file, locator, branch=BR, post_hoc=False):
    facts.append(dict(id='a4_' + id, value=value, unit=unit, label=label, source_file=source_file,
                      locator=locator, branch=branch, post_hoc=post_hoc))

# ---------- (a) image fit ----------
must(30, 'median image-fit/rating correlation is **0.020**'); must(30, 'positive in **14/22**')
F('clip_median_rho', 0.020, 'Spearman rho (median over 22 drawings)', 'Median per-drawing correlation between CLIP image fit and within-drawing rating z', 'results.ipynb', 'cell 30 (0-based) markdown output', )
F('clip_positive_drawings', 14, 'of 22 drawings', 'Drawings where image fit and rating correlate positively', 'results.ipynb', 'cell 30 markdown output "positive in 14/22"')
must(19, '151,277,313')
F('clip_params', 151277313, 'parameters', 'CLIP ViT-B/32 (frozen, never trained on ratings)', 'results.ipynb', 'cell 19 markdown model table')
src = show('src/utils/project_plots.py'); assert 'def multimodal(df, cartoon=635)' in src
F('clip_example_drawing', 635, 'contest/drawing id', 'Drawing used to illustrate image fit (chosen before inspecting ratings)', 'src/utils/project_plots.py; results.ipynb', 'multimodal(df, cartoon=635); cell 29 markdown')
raw635 = None
def load(stem):
    o = pd.read_csv(RAW + stem + '.csv'); d = o[['caption'] + C].copy()
    d['source_row'] = np.arange(len(d))
    d['caption'] = d.caption.astype('string').str.replace(r'\s+', ' ', regex=True).str.strip()
    n = d[C].sum(1); d['votes'] = n; d['score'] = (d.not_funny + 2*d.somewhat_funny + 3*d.funny) / n
    d['pct'] = d.score.rank(pct=True)
    return d
d635 = load('635_lil-KLUCB')
for key, cap, fit in [('high', 'Date knight. The women says,"You disgust me!" The knight says " but whyyyyyyyyyy!!"', 0.264),
                      ('mid', 'You said you wanted a knight out on the town.', 0.226),
                      ('low', 'something tells me this is going to be a one knight stand.', 0.194)]:
    x = d635[d635.caption.eq(cap)].iloc[0]
    F(f'635_{key}_fit', fit, 'CLIP cosine similarity', f'Image fit of 635 example ({key} fit): "{cap}"', 'results.ipynb', 'cell 30 figure 07_image_and_language (printed under example); also reports/figures/project/07_image_and_language.png')
    F(f'635_{key}_rating', round(float(x.score), 3), 'mean rating, 1-3 scale', f'Crowd mean rating of 635 example ({key} fit), recomputed from counts', 'data/raw/nextml/summaries/635_lil-KLUCB.csv', f'source_row {int(x.source_row)}; (1*not_funny+2*somewhat_funny+3*funny)/votes; matches figure', branch='local raw data (not committed)')
    F(f'635_{key}_votes', int(x.votes), 'ratings', f'Ratings received by 635 example ({key} fit)', 'data/raw/nextml/summaries/635_lil-KLUCB.csv', f'source_row {int(x.source_row)}, sum of three counts', branch='local raw data (not committed)')
raw = pd.read_csv(RAW + '635_lil-KLUCB.csv'); low = raw.caption.astype(str).str.lower()
F('635_one_knight_stand_rows', int(low.str.contains('one knight stand').sum()), 'caption rows', 'Rows of 635 containing the phrase "one knight stand" (the low-fit example\'s pun)', 'data/raw/nextml/summaries/635_lil-KLUCB.csv', 'case-insensitive substring count over column caption', branch='local raw data (not committed)', post_hoc=True)
F('635_rows', int(len(raw)), 'caption rows', 'Rows in the 635 raw summary file', 'data/raw/nextml/summaries/635_lil-KLUCB.csv', 'row count', branch='local raw data (not committed)')
# description help
must(44, '+0.007')
F('deschelp_beta_uniform', 0.007, 'z per within-family SD', 'Within-family coefficient of "Description help" (how much reading the scene description lowers LM surprise), approx. uniform group, main cut', 'results.ipynb', 'cell 44 table, row Approximately uniform exposure / Description help, column Main')
F('deschelp_beta_uneven', 0.007, 'z per within-family SD', 'Same coefficient, predominantly uneven-exposure group, main cut', 'results.ipynb', 'cell 44 table, row Predominantly uneven exposure / Description help, column Main')
F('deschelp_holm_uniform', 'not significant', '', 'Description help after Holm adjustment, uniform group (grey dot)', 'results.ipynb', 'cell 42 figure 09_wording, left panel')
F('deschelp_holm_uneven', 'significant', '', 'Description help after Holm adjustment, uneven group (teal dot); provenance of descriptions changes in this group', 'results.ipynb', 'cell 42 figure 09_wording right panel; cell 41 markdown caveat')
must(40, '+0.36'); must(40, '-0.23')
F('deschelp_rho_surprise', 0.36, 'Spearman rho', 'Correlation of Description help with Caption surprise (uniform group)', 'results.ipynb', 'cell 40 correlation table')
F('deschelp_rho_words', -0.23, 'Spearman rho', 'Correlation of Description help with word count (uniform group)', 'results.ipynb', 'cell 40 correlation table')
for x in ch12['prediction']:
    if x['cohort'] == 'Approximately uniform exposure':
        F('pred_' + x['model'].replace(' + ', '_').replace('-', '').lower(), round(x['accuracy'], 4), 'pairwise accuracy', f"Held-out pair accuracy, {x['model']} (uniform group, {x['pairs']:,} pairs); Style+LM adds all three LM scores, not only description help", 'reports/ch12_replication.json', f"prediction[cohort=uniform, model={x['model']}].accuracy")
# historical pilot: off-image vs literal
pab = json.loads(subprocess.run(['git', '-C', REPO, 'show', 'HEAD:notebooks/pablo_ch1_eda.ipynb'], capture_output=True, text=True).stdout)
out = ''.join(''.join(o.get('text', '')) for o in pab['cells'][32]['outputs'])
PB = 'zhiqian/ch3-extension HEAD (file last changed in ff2e379); NOT in the P3 results.ipynb'
for s in ['least related decile below the middle deciles in 21/22 cartoons (sign test p = 0.0000), median difference -0.217 z',
          'clip_sim: most literal decile below the middle deciles in 15/22 cartoons (sign test p = 0.1338), median difference -0.041 z',
          'desc_sim: most literal decile below the middle deciles in 16/22 cartoons (sign test p = 0.0525), median difference -0.176 z',
          'clip_sim      0.036  -0.064    17/22']:
    assert s in out, s
F('pilot_offimage_drawings', 21, 'of 22 drawings', 'P2 pilot: least image-related CLIP decile rated below the middle deciles', 'notebooks/pablo_ch1_eda.ipynb', 'cell 32 (0-based) printed output', PB, True)
F('pilot_offimage_dz', -0.217, 'z (median difference)', 'P2 pilot: least-related decile minus middle deciles (CLIP)', 'notebooks/pablo_ch1_eda.ipynb', 'cell 32 printed output', PB, True)
F('pilot_literal_clip_drawings', 15, 'of 22 drawings', 'P2 pilot: most literal CLIP decile below the middle (sign test p = 0.1338)', 'notebooks/pablo_ch1_eda.ipynb', 'cell 32 printed output', PB, True)
F('pilot_literal_clip_dz', -0.041, 'z (median difference)', 'P2 pilot: most literal CLIP decile minus middle deciles', 'notebooks/pablo_ch1_eda.ipynb', 'cell 32 printed output', PB, True)
F('pilot_literal_desc_drawings', 16, 'of 22 drawings', 'P2 pilot: most description-similar decile below the middle (sign test p = 0.0525)', 'notebooks/pablo_ch1_eda.ipynb', 'cell 32 printed output', PB, True)
F('pilot_clip_median_rho', 0.036, 'Spearman rho', 'P2 pilot median CLIP/rating correlation (17/22 positive); superseded by P3 value 0.020', 'notebooks/pablo_ch1_eda.ipynb', 'cell 32 printed summary table, row clip_sim', PB, True)

# ---------- (b) families ----------
must(33, '75th, 90th and 97th percentiles')
F('cut_percentiles', '75th / 90th / 97th', 'percentile of nearest-neighbour MiniLM similarity', 'Where the Broader / Main / Stricter anchors sit (frozen on the 22 uniform pools)', 'results.ipynb', 'cell 33 markdown')
for name, v in [('broader', 0.790), ('main', 0.878), ('stricter', 0.939)]:
    must(35, f'{v:.3f}')
    F(f'anchor_{name}', v, 'MiniLM cosine similarity', f'{name.capitalize()} cut similarity anchor', 'results.ipynb', 'cell 35 second table "Similarity anchor"')
cut = {'Broader': 'broader', 'Main': 'main', 'Stricter': 'stricter'}
coh = {'Approximately uniform exposure': 'uniform', 'Predominantly uneven exposure': 'uneven', 'Random sampling · Contest 540': 'c540'}
for i, x in enumerate(ch12['families']):
    tag = f"{coh[x['cohort']]}_{cut[x['resolution']]}"
    for k, unit in [('pools', 'caption pools'), ('families', 'families (>=2 captions)'), ('members', 'captions in a family'), ('coverage', 'share of captions'), ('largest', 'captions in largest family')]:
        F(f'fam_{tag}_{k}', round(x[k], 4) if k == 'coverage' else x[k], unit, f"{x['resolution']} cut, {x['cohort']}: {k}", 'reports/ch12_replication.json', f'families[{i}].{k}')
rmap = {'Broad': 'broader', 'Primary': 'main', 'Strict': 'stricter'}
for i, x in enumerate(ch12['mean_family_icc']):
    tag = f"{coh[x['cohort']]}_{rmap[x['resolution']]}"
    F(f'icc_{tag}', round(x['icc'], 3), 'mean ICC over pools', f"Rating similarity within families, {x['cohort']}, {rmap[x['resolution']]} cut", 'reports/ch12_replication.json', f'mean_family_icc[{i}].icc')
    F(f'icc_null_{tag}', round(x['null_icc'], 3), 'mean ICC, shuffled', f"Shuffled-rating baseline, {x['cohort']}, {rmap[x['resolution']]} cut", 'reports/ch12_replication.json', f'mean_family_icc[{i}].null_icc')
# review
lab = rv.human_label.value_counts()
F('review_families', int(len(rv)), 'families', 'Main-cut families drawn for semantic review (size-weighted, seed 42, no replacement)', 'reports/review/family_review.csv', 'row count; sampling.json sampled_families')
F('review_captions', int(rv['size'].sum()), 'captions', 'Captions inspected in the 24 reviewed families', 'reports/review/family_review.csv', 'sum of column size')
F('review_drawings', int(rv.cartoon.nunique()), 'drawings', 'Distinct drawings among reviewed families', 'reports/review/family_review.csv', 'nunique(cartoon)')
for k, lb in [('same_punchline', 'Families judged to share one punchline'), ('shared_topic_only', 'Families sharing a topic but not the joke (contrastive)'), ('uncertain', 'Families judged uncertain')]:
    F(f'review_{k}', int(lab[k]), 'families', lb, 'reports/review/family_review.csv', f'count of human_label == {k}')
for c, q in samp['quotas'].items():
    F(f'review_quota_{coh[c]}', q, 'families', f'Review quota: {c}', 'reports/review/sampling.json', f'quotas["{c}"]')
F('review_distinct_texts', proto['distinct_texts'], 'distinct texts', 'Distinct caption strings among the 78 reviewed rows', 'reports/review/protocol.json', 'distinct_texts')
F('review_exact_repeats', proto['exact_duplicate_excess'], 'rows', 'Extra rows repeating an identical string inside a family', 'reports/review/protocol.json', 'exact_duplicate_excess')
m = rv[['case_id', 'human_label']].merge(cd, on='case_id')
sp = m[m.human_label.eq('same_punchline')]
F('review_strict_splits_good', int((sp.strict_groups > 1).sum()), 'of 19 shared-punchline families', 'Stricter cut fragments families that do share a punchline', 'reports/review/cut_diagnostics.csv', 'strict_groups > 1 where family_review.human_label == same_punchline; matches protocol.json')
F('review_strict_splits_flagged', int((m[~m.human_label.eq('same_punchline')].strict_groups > 1).sum()), 'of 5 flagged families', 'Stricter cut separates all flagged (contrastive/uncertain) families', 'reports/review/cut_diagnostics.csv', 'strict_groups > 1 where human_label != same_punchline')
conf = rv.confidence.value_counts()
F('review_conf_high', int(conf['high']), 'families', 'Reviewed families with high confidence', 'reports/review/family_review.csv', 'confidence == high')
F('review_confirmed_date', proto['confirmation_date'], 'date', 'Author (Roger Baiges) confirmation of LLM-assisted assessments; not independent blind annotation', 'reports/review/protocol.json', 'confirmation_date; reviewer_provenance')
F('wording_r2_uniform', round(ch12['wording_fits'][0]['r2'], 4), 'within-family R2', 'Share of within-family rating variation explained by 17 wording features (uniform group)', 'reports/ch12_replication.json', 'wording_fits[0].r2')
F('wording_r2_uneven', round(ch12['wording_fits'][1]['r2'], 4), 'within-family R2', 'Same, uneven group', 'reports/ch12_replication.json', 'wording_fits[1].r2')
must(32, '0.93'); must(32, '0.55')
F('636_pair_sim_scotty', 0.93, 'MiniLM cosine', '636 nearest-neighbour pair "beam me up, Scotty" (selected by similarity, rating-blind)', 'results.ipynb', 'cell 32 table row 1')
F('636_pair_sim_fork', 0.55, 'MiniLM cosine', '636 nearest-neighbour pair "fork" (related, below every anchor)', 'results.ipynb', 'cell 32 table row 0')

# ---------- examples json ----------
def member_rows(r):
    rows = []
    for cap, cid in zip(r.captions.split('\n'), r.caption_ids.split('\n')):
        stem, row = cid.split(':')
        f = stem if os.path.exists(RAW + stem + '.csv') else [s[:-4] for s in sorted(os.listdir(RAW)) if s.startswith(stem + '_')][0]
        d = load(f); x = d.iloc[int(row)]
        assert re.sub(r'\s+', ' ', cap).strip() == x.caption, cid
        rows.append(dict(caption_id=cid, caption=x.caption, mean_rating=round(float(x.score), 3), votes=int(x.votes),
                         counts={'1_not_funny': int(x.not_funny), '2_somewhat': int(x.somewhat_funny), '3_funny': int(x.funny)},
                         pct_rank_in_pool=round(float(x.pct), 3), raw_file=f'data/raw/nextml/summaries/{f}.csv', source_row=int(x.source_row)))
    return rows

matched = 0
for _, r in rv.iterrows(): matched += len(member_rows(r))
F('review_rows_matched_raw', matched, 'of 78 caption rows', 'Reviewed caption IDs whose text matches the local raw summary row (A4 check)', 'reports/review/family_review.csv + data/raw/nextml/summaries/*.csv', 'caption_id = <file>:<source_row>; whitespace-collapsed text equality', 'origin/roger/p3-preparation + local raw data')

def fam(case, role):
    r = rv[rv.case_id.eq(case)].iloc[0]; c = cd[cd.case_id.eq(case)].iloc[0]
    mem = sorted(member_rows(r), key=lambda m: -m['mean_rating'])
    return dict(role=role, case_id=int(case), cartoon=int(r.cartoon), image=f'data/raw/nextml/cartoons/{int(r.cartoon)}.jpg',
                cohort=r.cohort, title=r.title, human_label=r.human_label, confidence=r.confidence,
                review_reason=r.reason, cluster=int(r.cluster), size=int(r['size']),
                min_pairwise_similarity=round(float(c.min_similarity), 3), groups_at_stricter_cut=int(c.strict_groups),
                family_size_at_broader_cut=int(c.broader_family_size),
                rating_min=min(m['mean_rating'] for m in mem), rating_max=max(m['mean_rating'] for m in mem), members=mem)

d636 = load('636_lil-KLUCB')
def pair(a, b, sim):
    out = []
    for cap in (a, b):
        x = d636[d636.caption.eq(cap)].iloc[0]
        out.append(dict(caption=cap, mean_rating=round(float(x.score), 3), votes=int(x.votes), pct_rank_in_pool=round(float(x.pct), 3), raw_file='data/raw/nextml/summaries/636_lil-KLUCB.csv', source_row=int(x.source_row)))
    return dict(similarity=sim, captions=out)

ex = dict(
    meta=dict(
        produced_by='A4', branch=BR,
        sources=['reports/review/family_review.csv', 'reports/review/cut_diagnostics.csv', 'reports/review/protocol.json', 'results.ipynb cell 32 (636 pairs)', 'data/raw/nextml/summaries/<file>.csv (local raw, not committed)'],
        rating='mean_rating = (1*not_funny + 2*somewhat_funny + 3*funny) / votes, recomputed from raw counts (same formula as src/data/nextml.py read_summary)',
        pct_rank_in_pool='share of rows in the same raw file with a lower or equal mean (pandas rank pct, ties averaged); A4 convenience, not a project statistic',
        family='Main-cut family: average-linkage MiniLM cluster at similarity anchor 0.878 with >= 2 captions, formed inside one drawing',
        caveats=['Review labels are LLM-assisted assessments accepted by one author (Roger Baiges, 12 Dec 2026), not independent blind annotation.',
                 'Families were drawn with size weights and cohort quotas; they are illustrations, not a purity estimate.',
                 'Uneven-exposure pools allocate votes adaptively: higher-rated captions tend to get more votes, so vote counts are not comparable across members.',
                 'Rating gaps inside a family are associations; they do not show that rewording causes a better rating.',
                 'Family assignments for drawing 636 are not available locally (data/interim/project_p3 absent), so 636 shows rating-blind nearest-neighbour pairs, not verified families.']),
    families=[fam(21, 'main example: same punchline, approximately uniform exposure'),
              fam(10, 'same punchline, wording varies (clause order, politeness)'),
              fam(3, 'false friend: shared topic, opposite stance (contrastive)')],
    extras=dict(
        identical_text_noise=dict(note='Family 17 (drawing 613, uneven exposure): exact repeated strings receive different means, a reminder of rating noise.', family=fam(17, 'noise floor: same text, different ratings')),
        drawing_636_neighbour_pairs=dict(note='Rating-blind examples from results.ipynb cell 32: nearest neighbours in drawing 636. 0.93 is above the main anchor (0.878); 0.55 is below all anchors. Family membership not verified.',
                                         pairs=[pair("I hope you meant, 'beam me up, Scotty.'", 'I was just kidding when I said, “Beam me up Scotty.”', 0.93),
                                                pair("That's a rather large fork.", 'You mind if I borrow that? I forgot my fork.', 0.55)]),
        drawing_635_image_fit_examples=[dict(fit_level=k, image_fit=fv, caption=cap, mean_rating=round(float(d635[d635.caption.eq(cap)].iloc[0].score), 3), votes=int(d635[d635.caption.eq(cap)].iloc[0].votes)) for k, fv, cap in [
            ('higher', 0.264, 'Date knight. The women says,"You disgust me!" The knight says " but whyyyyyyyyyy!!"'),
            ('middle', 0.226, 'You said you wanted a knight out on the town.'),
            ('lower', 0.194, 'something tells me this is going to be a one knight stand.')]]))
for k, v in [('649', ex['families'][0]), ('774', ex['families'][1])]:
    F(f'ex{k}_rating_range', [v['rating_min'], v['rating_max']], 'mean rating, 1-3', f"Rating range inside reviewed family {v['title']!r} ({v['size']} captions)", 'data/raw/nextml/summaries + reports/review/family_review.csv', f"case_id {v['case_id']}; recomputed from counts", 'origin/roger/p3-preparation + local raw data')
json.dump(ex, open(W + '/assets/data/families_examples.json', 'w'), indent=1, ensure_ascii=False)
json.dump(facts, open(W + '/facts/A4.json', 'w'), indent=1, ensure_ascii=False)
print(len(facts), 'facts')
