import sys, numpy as np, pandas as pd
SP='/private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad'
DROP={f'{n}_RoundRobin' for n in range(510,520)}|{'559_LilUCB'}
c=pd.read_pickle(SP+'/corpus_local.pkl'); c=c[~c.stem.isin(DROP)]
r=pd.read_csv(SP+'/register_local.csv'); r=r[~r.stem.isin(DROP)]
print('pools by cohort', c.groupby('cohort').stem.nunique().to_dict(), 'rows', c.groupby('cohort').size().to_dict())
course=c[c.cohort.isin(['U','E'])]
print('course captions', len(course))
print(course.groupby('cohort')[['n_words','votes','score']].median())
print('course medians', course[['n_words','votes','score']].median().to_dict())
print('540 medians', c[c.cohort=='R'][['n_words','votes','score']].median().to_dict())
# rating_curves replica
def curves(df,col):
    g=df[['stem',col,'z']].copy()
    rank=g.groupby('stem')[col].rank(method='average',pct=True)
    g['bin']=np.minimum(np.floor(rank*10).astype(int),9)
    return g.groupby(['stem','bin']).z.mean().unstack().reindex(columns=range(10))
L=curves(course,'n_words'); E=curves(course,'votes')
coh=course.groupby('stem').cohort.first()
print('length curve pools', len(L))
for k in ['U','E']:
    print(k, 'longest mean', L.loc[coh==k,9].mean(), 'shortest', L.loc[coh==k,0].mean(), 'n', (coh==k).sum())
print('all longest mean', L[9].mean(), 'shortest', L[0].mean())
print('pools longest<0', int((L[9]<0).sum()), 'of', L[9].notna().sum())
print('by cohort <0', (L[9]<0).groupby(coh).sum().to_dict())
print('exposure top bin', {k:E.loc[coh==k,9].mean() for k in ['U','E']}, 'bottom', {k:E.loc[coh==k,0].mean() for k in ['U','E']})
L.assign(cohort=coh).to_pickle(SP+'/length_curves.pkl'); E.assign(cohort=coh).to_pickle(SP+'/exposure_curves.pkl')
# allocation
au=r[r.cohort.isin(['U','E'])|(r.source_id.isin([643,646,655]))]
au=r[r.stem!='540_Random']
print('audit files', len(au))
w=au[au.source_id.between(635,659)]
print('window n', len(w), 'median gini', w.gini.median(), 'median rho', w.rho.median())
k=r[r.kept]
print(k.groupby('cohort')[['gini','rho']].median())
# per-file rank correlation within kept pools computed from corpus (usable rows)
from scipy.stats import spearmanr
rr=course.groupby('stem').apply(lambda g: spearmanr(g.votes,g.score).statistic)
print('corpus-based rho median', rr.groupby(coh).median().to_dict())
