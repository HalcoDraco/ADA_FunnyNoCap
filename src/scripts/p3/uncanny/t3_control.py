import sys; sys.path.insert(0,'.')
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
from src.data.nextml import load_descriptions
from src.models.embeddings import encode_texts
d=pd.read_parquet('data/interim/wording/ch2_base.parquet',columns=['cartoon','caption','z','n_words']).reset_index(drop=True)
desc=load_descriptions(); cs=sorted(d.cartoon.unique()); main=[c for c in cs if c!=540]
other={c:main[(i+7)%len(main)] for i,c in enumerate(main)}; other[540]=main[0]
E=encode_texts(d.caption.tolist())
eU=dict(zip(cs,encode_texts(desc.loc[cs,'hessel_image_uncanny_description'].tolist())))
eL=dict(zip(cs,encode_texts(desc.loc[cs,'hessel_image_description'].tolist())))
def quad(c,vec,length):
    m=(d.cartoon==c).to_numpy(); g=d[m]
    x=pd.Series(E[m]@vec).rank(pct=True).to_numpy()-.5
    cols=[np.ones(len(x)),x,x**2]+([np.log1p(g.n_words.to_numpy())] if length else [])
    return np.linalg.lstsq(np.c_[tuple(cols)],g.z.to_numpy(),rcond=None)[0][2]
for name,get in [('own anomaly',lambda c:eU[c]),('own literal',lambda c:eL[c]),('other anomaly',lambda c:eU[other[c]]),('other literal',lambda c:eL[other[c]])]:
    for length in [False,True]:
        r=pd.Series({c:quad(c,get(c),length) for c in cs}); a=r.drop(540)
        print(f"{name:14s} length_ctrl={length!s:5} median {a.median():+.3f} neg {(a<0).sum()}/22 p={wilcoxon(a)[1]:.4f} c540 {r[540]:+.3f}")
