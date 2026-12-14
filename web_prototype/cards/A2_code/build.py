import glob, os, sys, numpy as np, pandas as pd
SP='/private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad'
sys.path.insert(0, SP+'/src_p3')
from src.data.nextml import read_summary, EVEN_EXPOSURE_CONTESTS
from src.utils.text import has_text, n_words
from src.utils.stats import allocation_stats, zscore_within
SUM='/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap/data/raw/nextml/summaries'
ref = {int(stem.split('_')[0]) for c,(stem,o) in EVEN_EXPOSURE_CONTESTS.items()}
SNAP={643,646,655}
frames=[]; reg=[]
for p in sorted(glob.glob(SUM+'/*.csv')):
    stem=os.path.basename(p)[:-4]; num=int(stem.split('_')[0])
    if stem=='559_Random': continue
    clean=read_summary(p)
    vc = clean.votes.notna() & clean.votes.gt(0)
    st = allocation_stats(clean.loc[vc,'votes'], clean.loc[vc,'score'])
    eligible = clean.caption.map(has_text) & vc
    cohort = 'U' if num in ref else ('R' if stem=='540_Random' else 'E')
    reg.append(dict(stem=stem, source_id=num, cohort=cohort, kept=num not in SNAP, gini=st['gini'], rho=st['rho'], rows=len(clean),
                    usable=int(eligible.sum()), usable_votes=int(clean.loc[eligible,'votes'].sum())))
    if num not in SNAP:
        f=clean.loc[eligible, ['caption','not_funny','somewhat_funny','funny','votes','score','se','source_row']].copy()
        f['stem']=stem; f['source_id']=num; f['cohort']=cohort
        f['n_words']=f.caption.map(n_words)
        f['z']=zscore_within(f.score, np.zeros(len(f)))
        frames.append(f)
pd.DataFrame(reg).to_csv(SP+'/register_local.csv', index=False)
c=pd.concat(frames, ignore_index=True)
c.to_pickle(SP+'/corpus_local.pkl')
print(len(c))
