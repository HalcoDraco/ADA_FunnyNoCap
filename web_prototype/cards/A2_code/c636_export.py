import json, numpy as np, pandas as pd
SP='/private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad'
W='/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact/assets/data'
c=pd.read_pickle(SP+'/corpus_local.pkl'); g=c[c.stem=='636_lil-KLUCB'].copy()
raw=pd.read_csv('/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap/data/raw/nextml/summaries/636_lil-KLUCB.csv')
g['caption_id']='636_lil-KLUCB:'+g.source_row.astype(str)
readable=g[g.n_words.between(4,18)].sort_values(['score','caption_id'])
sel=[('higher',readable.iloc[-1]),('middle',readable.iloc[len(readable)//2]),('lower',readable.iloc[0])]
def ex(label,s):
    n1,n2,n3=int(s.not_funny),int(s.somewhat_funny),int(s.funny); n=n1+n2+n3
    rr=raw.iloc[int(s.source_row)]
    return dict(role=label, caption=s.caption, caption_id=s.caption_id, source_row=int(s.source_row), n_words=int(s.n_words),
        not_funny=n1, somewhat_funny=n2, funny=n3, votes=n, mean=round((n1+2*n2+3*n3)/n,4),
        mean_formula=f"({n1}*1 + {n2}*2 + {n3}*3) / {n} = {n1+2*n2+3*n3}/{n}",
        se=round(float(s.se),4), z=round(float(s.z),3), rank_in_pool=int((g.score>s.score).sum())+1,
        raw_mean=float(rr['mean']), raw_votes=int(rr['votes']), raw_precision=float(rr['precision']))
edges=np.round(np.arange(1.0,1.70001,0.05),2)
h,_=np.histogram(g.score,bins=edges)
top5=g.sort_values(['score','caption_id'],ascending=[False,True]).head(5)
out=dict(meta=dict(source='data/raw/nextml/summaries/636_lil-KLUCB.csv (local raw; same file the P3 notebook uses for image 636)',
    method='Mean rating recomputed from counts with nextml.read_summary (1=not funny,2=somewhat,3=funny); SE with NextML formula; z within this pool. Examples follow project_plots.introduction (results.ipynb cell 5): among captions of 4-18 words sorted by (score, caption_id): last, middle (index len//2), first.',
    caveat='A higher mean means beating the other captions of this drawing, not making everyone laugh. Exposure in 636 is approximately uniform (each caption ~375 ratings).'),
  cartoon=636, cohort='approx_uniform', image='data/raw/nextml/cartoons/636.jpg',
  n_captions=int(len(g)), n_raw_rows=int(len(raw)), total_ratings=int(g.votes.sum()),
  votes_per_caption=dict(median=float(g.votes.median()), min=int(g.votes.min()), max=int(g.votes.max())),
  rating=dict(mean=round(float(g.score.mean()),4), sd=round(float(g.score.std()),4), min=round(float(g.score.min()),4),
              p10=round(float(g.score.quantile(.1)),4), p25=round(float(g.score.quantile(.25)),4), median=round(float(g.score.median()),4),
              p75=round(float(g.score.quantile(.75)),4), p90=round(float(g.score.quantile(.9)),4), max=round(float(g.score.max()),4)),
  rating_hist=dict(edges=edges.tolist(), counts=h.tolist(), note='mean-rating bins of width 0.05 on 1-3 scale; all captions fall in [1.0,1.7)'),
  share_rated_funny=round(float(g.funny.sum()/g.votes.sum()),4), share_rated_not_funny=round(float(g.not_funny.sum()/g.votes.sum()),4),
  words=dict(median=float(g.n_words.median())),
  examples=[ex(l,s) for l,s in sel],
  top5=[dict(caption=s.caption, not_funny=int(s.not_funny), somewhat_funny=int(s.somewhat_funny), funny=int(s.funny), votes=int(s.votes), mean=round(float(s.score),4)) for _,s in top5.iterrows()])
assert h.sum()==len(g)
json.dump(out, open(W+'/cartoon_636.json','w'), indent=1, ensure_ascii=False)
print(json.dumps({k:v for k,v in out.items() if k not in ['top5']}, indent=1, ensure_ascii=False))
