"""Pre-specified search for indirect links between a cartoon's anomaly and caption scores.
Explore on 11 cartoons, confirm on the other 11 plus contest 540. Writes results per stage."""
import os, re, sys, json
sys.path.insert(0, '.')
import numpy as np, pandas as pd, torch
from scipy.stats import wilcoxon, spearmanr
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP
from src.data.nextml import load_descriptions
from src.models.embeddings import encode_texts
from src.models.wording import _token_nll, GPT2
from src.utils.stats import partial_spearman

OUT = sys.argv[1]; LIMIT = int(os.environ.get('LIMIT', 0)); N_LM = int(os.environ.get('N_LM', 1200))
if torch.cuda.is_available(): torch.cuda.set_per_process_memory_fraction(0.35)
d = pd.read_parquet('data/interim/wording/ch2_base.parquet',
                    columns=['cartoon', 'caption', 'z', 'n_words', 'cluster']).reset_index(drop=True)
desc = load_descriptions()
cs = sorted(d.cartoon.unique())
if LIMIT: cs = cs[-LIMIT:]; d = d[d.cartoon.isin(cs)].reset_index(drop=True)
main = [c for c in cs if c != 540]
rng = np.random.default_rng(42)
explore = set(rng.permutation(main)[:len(main) // 2]); confirm = set(main) - explore
other = {c: main[(i + 7) % len(main)] for i, c in enumerate(main)}; other[540] = main[0]
L = desc.hessel_image_description.to_dict(); U = desc.hessel_image_uncanny_description.to_dict()
tok = lambda s: {w for w in re.findall(r"[a-z]+", str(s).lower()) if w not in STOP and len(w) > 2}

def entities(c):
    raw = str(desc.hessel_entities.get(c, ''))
    names = [re.sub(r'[_()]', ' ', x.rsplit('/', 1)[-1]).strip() for x in re.split(r'[|,\s]+', raw) if 'wiki' in x]
    return names or [raw]

E = encode_texts(d.caption.tolist())
import gc; gc.collect(); torch.cuda.empty_cache()
from sentence_transformers import SentenceTransformer
_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', device='cuda')  # one shared copy
def enc(texts):
    return _model.encode(list(texts), batch_size=128, normalize_embeddings=True, convert_to_numpy=True,
                         show_progress_bar=False).astype('float32')
eU = dict(zip(cs, enc([U[c] for c in cs]))); eL = dict(zip(cs, enc([L[c] for c in cs])))
feats = {k: np.zeros(len(d), dtype='float32') for k in ['sim_U', 'resid_U', 'resid_U_ctrl', 'entity', 'entity_ctrl']}
eEnt = {c: enc(entities(c)) for c in cs}
for c in cs:
    m = (d.cartoon == c).to_numpy(); e = E[m]
    resid = lambda u, l: (u - (u @ l) * l) / np.linalg.norm(u - (u @ l) * l)
    feats['sim_U'][m] = e @ eU[c]
    feats['resid_U'][m] = e @ resid(eU[c], eL[c])
    feats['resid_U_ctrl'][m] = e @ resid(eU[other[c]], eL[c])
    feats['entity'][m] = (e @ eEnt[c].T).max(1)
    feats['entity_ctrl'][m] = (e @ eEnt[other[c]].T).max(1)
for k, v in feats.items(): d[k] = v
del E

def summarise(name, per_cartoon, c540=None):
    r = pd.Series(per_cartoon).dropna()
    a, b = r[r.index.isin(explore)], r[r.index.isin(confirm)]
    w = lambda s: float(wilcoxon(s)[1]) if len(s) > 5 and s.abs().sum() else np.nan
    return dict(test=name, explore_median=a.median(), explore_pos=f"{(a>0).sum()}/{len(a)}", explore_p=w(a),
                confirm_median=b.median(), confirm_pos=f"{(b>0).sum()}/{len(b)}", confirm_p=w(b),
                c540=r.get(540, np.nan))

rows = []
def save():
    pd.DataFrame(rows).round(4).to_csv(f'{OUT}/results.csv', index=False)
    print(pd.DataFrame(rows).round(3).to_string(index=False), flush=True)

def caption_test(name, col, frame=None):
    f = d if frame is None else frame
    per = {c: partial_spearman(g[col], g.z, np.log1p(g.n_words)) for c, g in f.groupby('cartoon') if len(g) > 30}
    rows.append(summarise(name, per))

caption_test('T2 anomaly-only direction', 'resid_U')
caption_test('T2 control: other anomaly', 'resid_U_ctrl')
caption_test('T5 entity similarity', 'entity')
caption_test('T5 control: other entities', 'entity_ctrl')

# T3: inverted U in closeness to the anomaly. Negative quadratic term = middle beats both ends.
per = {}
for c, g in d.groupby('cartoon'):
    x = g.sim_U.rank(pct=True).to_numpy() - .5
    per[c] = np.polyfit(x, g.z.to_numpy(), 2)[0]
rows.append(summarise('T3 quadratic term (sim_U)', per))

# T4: joke level. Do jokes closer to the anomaly score higher?
g3 = d.groupby(['cartoon', 'cluster']).agg(n=('z', 'size'), z=('z', 'mean'), sim=('sim_U', 'mean'),
                                          resid=('resid_U', 'mean')).reset_index()
g3 = g3[g3.n >= 3]
rows.append(summarise('T4 joke level sim_U', {c: spearmanr(g.sim, g.z)[0] for c, g in g3.groupby('cartoon')}))
rows.append(summarise('T4 joke level anomaly-only', {c: spearmanr(g.resid, g.z)[0] for c, g in g3.groupby('cartoon')}))

# T6: are words enriched in the top 5% closer to the anomaly than ordinary words?
per, per_c, examples = {}, {}, {}
for c, g in d.groupby('cartoon'):
    top = g.z >= g.z.quantile(.95)
    cnt_t = pd.Series([w for s in g.caption[top] for w in tok(s)]).value_counts()
    cnt_a = pd.Series([w for s in g.caption for w in tok(s)]).value_counts()
    cnt_a = cnt_a[cnt_a >= 5]
    if len(cnt_a) < 50: continue
    t = cnt_t.reindex(cnt_a.index).fillna(0); nt, na = t.sum(), cnt_a.sum()
    logodds = np.log((t + .5) / (nt - t + .5)) - np.log((cnt_a - t + .5) / (na - nt - cnt_a + t + .5))
    winners = logodds.nlargest(20).index.tolist()
    ew = enc(cnt_a.index.tolist()); pos = {w: i for i, w in enumerate(cnt_a.index)}
    idx = [pos[w] for w in winners]
    per[c] = float((ew[idx] @ eU[c]).mean() - (ew @ eU[c]).mean())
    per_c[c] = float((ew[idx] @ eU[other[c]]).mean() - (ew @ eU[other[c]]).mean())
    examples[int(c)] = winners[:8]
rows.append(summarise('T6 winner words near anomaly', per))
rows.append(summarise('T6 control: other anomaly', per_c))
json.dump(examples, open(f'{OUT}/winner_words.json', 'w'), indent=0)
save()

del _model; gc.collect(); torch.cuda.empty_cache()

# T1: does knowing the anomaly make the caption more predictable, beyond the literal scene?
parts = []
for c in cs:
    path = f'{OUT}/gpt2_{c}.parquet'
    if os.path.exists(path): parts.append(pd.read_parquet(path)); continue
    g = d[d.cartoon == c].sample(min(N_LM, (d.cartoon == c).sum()), random_state=1)
    texts = g.caption.tolist(); n = len(texts)
    base = _token_nll(texts, [L[c] + "\nCaption:"] * n, GPT2, 16)
    full = _token_nll(texts, [L[c] + " " + U[c] + "\nCaption:"] * n, GPT2, 16)
    ctrl = _token_nll(texts, [L[c] + " " + U[other[c]] + "\nCaption:"] * n, GPT2, 16)
    words = tok(U[c])
    p = pd.DataFrame(dict(cartoon=c, z=g.z.to_numpy(), n_words=g.n_words.to_numpy(), caption=texts,
                          gain=[a.mean() - b.mean() for a, b in zip(base, full)],
                          gain_ctrl=[a.mean() - b.mean() for a, b in zip(base, ctrl)],
                          implicit=[not (tok(t) & words) for t in texts]))
    p.to_parquet(path); parts.append(p); print('gpt2 done', c, flush=True)
    torch.cuda.empty_cache()
lm = pd.concat(parts, ignore_index=True)
caption_test('T1 anomaly gain (GPT-2)', 'gain', lm)
caption_test('T1 control: other anomaly', 'gain_ctrl', lm)
caption_test('T1 gain, captions without anomaly words', 'gain', lm[lm.implicit])
save()
print('explore', sorted(map(int, explore)), 'confirm', sorted(map(int, confirm)), flush=True)
print('DONE', flush=True)
