import sys, json, numpy as np, pandas as pd
SP='/private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad'
W='/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact/assets/data'
sys.path.insert(0, SP+'/src_p3')
from src.data.nextml import EVEN_EXPOSURE_CONTESTS
from src.utils.stats import allocation_stats
DROP={f'{n}_RoundRobin' for n in range(510,520)}|{'559_LilUCB'}
c=pd.read_pickle(SP+'/corpus_local.pkl'); c=c[~c.stem.isin(DROP)]
r=pd.read_csv(SP+'/register_local.csv'); r=r[~r.stem.isin(DROP)&r.kept].set_index('stem')
stem2img={stem:(cart,off) for cart,(stem,off) in EVEN_EXPOSURE_CONTESTS.items()}
COH={'U':'approx_uniform','E':'uneven','R':'random_540'}
def curves(df,col):
    g=df[['stem',col,'z']].copy()
    rank=g.groupby('stem')[col].rank(method='average',pct=True)
    g['bin']=np.minimum(np.floor(rank*10).astype(int),9)
    return g.groupby(['stem','bin']).z.mean().unstack().reindex(columns=range(10))
L=curves(c,'n_words')  # per-stem, so 540 computed independently of course pools
n=c.groupby('stem').size(); coh=c.groupby('stem').cohort.first(); sid=c.groupby('stem').source_id.first()
pools=[]
for stem in L.index:
    cart,off=stem2img.get(stem,(int(sid[stem]),None))
    if stem=='540_Random': off=540
    pools.append(dict(file=stem, source_id=int(sid[stem]), image_id=int(cart), official=off, cohort=COH[coh[stem]],
        in_381_count=coh[stem]!='R', n_captions=int(n[stem]),
        longest_z=round(float(L.loc[stem,9]),4), shortest_z=round(float(L.loc[stem,0]),4),
        curve_z=[None if pd.isna(v) else round(float(v),4) for v in L.loc[stem]],
        exposure_gini=round(float(r.loc[stem,'gini']),4), exposure_rho=round(float(r.loc[stem,'rho']),4)))
pools.sort(key=lambda p:p['source_id'])
course=[p for p in pools if p['in_381_count']]
summ=dict(pools_in_count=len(course), longest_below_zero=sum(p['longest_z']<0 for p in course),
          by_cohort={k:dict(pools=sum(p['cohort']==k for p in course), longest_below_zero=sum((p['cohort']==k) and p['longest_z']<0 for p in course),
                            mean_longest_z=round(float(np.mean([p['longest_z'] for p in course if p['cohort']==k])),4),
                            mean_curve_z=[round(float(np.mean([p['curve_z'][i] for p in course if p['cohort']==k and p['curve_z'][i] is not None])),4) for i in range(10)], pools_with_group=[sum(p['cohort']==k and p['curve_z'][i] is not None for p in course) for i in range(10)])
                     for k in ['approx_uniform','uneven']})
json.dump(dict(meta=dict(description='Per caption pool: mean within-pool rating z of each caption-length decile (rank by word count within pool, 10 groups, ties averaged), as in eda.rating_curves(course, "n_words") used by project_plots.relationships (results.ipynb cell 17/18). longest_z = group 10 (longest). Exposure Gini and Spearman rho (votes vs mean rating) per file as in stats.allocation_stats (cell 13).',
    rebuilt_from='data/raw/nextml/summaries/*.csv (local); course selection = LilUCB for 510-519, lil-KLUCB for 559; snapshots 643/646/655 replaced by 644/647/656; reproduces notebook cell 9 totals exactly',
    branch='origin/roger/p3-preparation (code)', caveat='Association within pools; shortening a caption is untested. 540 is a separate random-allocation check and is not part of the 371/381 count.'),
    summary=summ, pools=pools), open(W+'/length_by_pool.json','w'), separators=(',',':'))
print(summ)
# exposure two contests
def pick(stem, k=400, seed=0):
    g=c[c.stem==stem]
    st=allocation_stats(g.votes,g.score)
    s=g.sample(min(k,len(g)), random_state=seed) if len(g)>k else g
    return dict(file=stem, cohort=COH[g.cohort.iloc[0]], n_captions=len(g), sampled=len(s), sample_seed=seed,
        gini=round(float(st['gini']),4), rho=round(float(st['rho']),4), median_votes=float(st['median_votes']),
        min_votes=int(g.votes.min()), max_votes=int(g.votes.max()),
        points=[[int(v),round(float(m),4)] for v,m in zip(s.votes,s.score)])
E=r[(r.index.isin(c[c.cohort=='E'].stem.unique()))]
iq=lambda x:x.quantile(.75)-x.quantile(.25); cand=E.assign(d=(E.rho-E.rho.median()).abs()/iq(E.rho)+(E.gini-E.gini.median()).abs()/iq(E.gini)).sort_values('d')
print(cand.head(5)[['source_id','rows','gini','rho']])
adaptive=cand.index[0]
out=dict(meta=dict(description='Per caption: [votes received (exposure), mean rating 1-3 recomputed from counts]. Simple random sample of at most 400 captions per pool (pandas sample, random_state=0); gini/rho computed on the full pool with stats.allocation_stats.',
     choice='Uniform example = 636 (hero drawing, approx-uniform cohort). Adaptive example = the uneven-cohort pool closest to the cohort medians of both exposure Gini and exposure-rating Spearman rho (distance = sum of |x - median| / IQR).',
     caveat='Exposure is a property of the allocation, not of humour; in adaptive pools votes follow early ratings.'),
     uniform=pick('636_lil-KLUCB'), adaptive=pick(adaptive))
import math
assert all(not (isinstance(v,float) and math.isnan(v)) for v in out['uniform']['points'][0])
json.dump(out, open(W+'/exposure_two_contests.json','w'), separators=(',',':'))
print(adaptive, {k:v for k,v in out['adaptive'].items() if k!='points'}, {k:v for k,v in out['uniform'].items() if k!='points'})
