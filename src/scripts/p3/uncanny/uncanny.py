import sys,re; sys.path.insert(0,'.')
import numpy as np, pandas as pd
from scipy.stats import spearmanr, wilcoxon, binomtest
from sklearn.feature_extraction.text import TfidfVectorizer
from src.data.nextml import load_descriptions
from src.models.embeddings import encode_texts
pd.set_option("display.width",170,"display.max_colwidth",95)
d=pd.read_parquet('data/interim/wording/ch2_base.parquet')[['cartoon','caption','z','n_words','votes']].reset_index(drop=True)
desc=load_descriptions()
cs=sorted(d.cartoon.unique())
print('dup idx',desc.index.duplicated().sum(),'sources',desc.loc[cs].description_source.value_counts().to_dict())
L=desc.loc[cs,'hessel_image_description']; U=desc.loc[cs,'hessel_image_uncanny_description']
print('missing',L.isna().sum(),U.isna().sum())
E_c=encode_texts(d.caption.tolist()); 
E_L=dict(zip(cs,encode_texts(L.tolist()))); E_U=dict(zip(cs,encode_texts(U.tolist())))
d['sim_L']=0.;d['sim_U']=0.;d['sim_Uother']=0.;d['tf_U']=0.;d['mention']=0
stop=set(TfidfVectorizer(stop_words='english').get_stop_words())
tok=lambda s:set(w for w in re.findall(r"[a-z]+",s.lower()) if w not in stop and len(w)>2)
for i,c in enumerate(cs):
    m=(d.cartoon==c).to_numpy(); e=E_c[m]
    d.loc[m,'sim_L']=e@E_L[c]; d.loc[m,'sim_U']=e@E_U[c]
    d.loc[m,'sim_Uother']=e@E_U[cs[(i+7)%len(cs)]]
    v=TfidfVectorizer(stop_words='english',sublinear_tf=True); X=v.fit_transform(d.caption[m].tolist()+[U[c]])
    d.loc[m,'tf_U']=(X[:-1]@X[-1].T).toarray().ravel()
    w=tok(U[c])-tok(L[c]) or tok(U[c])
    d.loc[m,'mention']=[int(bool(tok(x)&w)) for x in d.caption[m]]
d['U_minus_L']=d.sim_U-d.sim_L
main=d[d.cartoon!=540]
rows=[]
for f in ['sim_L','sim_U','U_minus_L','tf_U','mention','sim_Uother']:
    r=main.groupby('cartoon').apply(lambda g:spearmanr(g[f],g.z)[0],include_groups=False)
    r540=spearmanr(d[d.cartoon==540][f],d[d.cartoon==540].z)[0]
    rows.append(dict(feature=f,median_rho=r.median(),positive=f"{(r>0).sum()}/{len(r)}",wilcoxon_p=wilcoxon(r)[1],c540=r540))
print(pd.DataFrame(rows).round(3).to_string(index=False))
# partial for length
print('\nquintile curve of sim_U and U_minus_L -> mean z, top1% share (x baseline)')
main=main.copy()
main['top1']=main.groupby('cartoon').z.transform(lambda s:s>=s.quantile(.99))
for f in ['sim_L','sim_U','U_minus_L']:
    q=main.groupby('cartoon')[f].transform(lambda s:pd.qcut(s.rank(method='first'),5,labels=False))
    t=main.groupby(q).agg(z=('z','mean'),top1=('top1','mean')); t['lift']=t.top1/main.top1.mean()
    print(f,t.z.round(3).tolist(),'lift',t.lift.round(2).tolist())
print('\nmention: share of captions',round(main.mention.mean(),3),'z mention/not',main.groupby('mention').z.mean().round(3).to_dict(),'top1 lift',(main.groupby('mention').top1.mean()/main.top1.mean()).round(2).to_dict())
pm=main.groupby(['cartoon','mention']).z.mean().unstack(); dd=pm[1]-pm[0]; print('per cartoon z gap median',round(dd.median(),3),'positive',(dd>0).sum(),'/',dd.notna().sum())
# strength of top vs rest
gap=main[main.top1].groupby('cartoon').sim_U.mean()-main[~main.top1].groupby('cartoon').sim_U.mean()
gapL=main[main.top1].groupby('cartoon').sim_L.mean()-main[~main.top1].groupby('cartoon').sim_L.mean()
print('\ntop1% minus rest, sim_U median',round(gap.median(),3),(gap>0).sum(),'/22 | sim_L',round(gapL.median(),3),(gapL>0).sum(),'/22')
for c in [635,643]:
    g=d[d.cartoon==c]
    print('\n#',c,'U:',U.get(c),'\n  L:',L.get(c))
    print(g.nlargest(5,'z')[['caption','z','sim_U','mention']].round(2).to_string(index=False))
