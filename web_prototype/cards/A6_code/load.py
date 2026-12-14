import re, numpy as np, pandas as pd, subprocess, io
REPO="/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap"
UNI={635:"635_lil-KLUCB",636:"636_lil-KLUCB",637:"637_lil-KLUCB",638:"638_lil-KLUCB",639:"639_lil-KLUCB",640:"640_lil-KLUCB",
641:"641_lil-KLUCB",642:"642_lil-KLUCB",643:"644_lil-KLUCB",645:"645_lil-KLUCB",646:"647_lil-KLUCB",648:"648_lil-KLUCB",
649:"649_lil-KLUCB",650:"650_lil-KLUCB",651:"651_lil-KLUCB",652:"652_lil-KLUCB",653:"653_lil-KLUCB",654:"654_lil-KLUCB",
655:"656_lil-KLUCB",656:"657_lil-KLUCB",658:"658_lil-KLUCB",659:"659_lil-KLUCB"}
C=["not_funny","somewhat_funny","funny"]
def has_text(s): return isinstance(s,str) and bool(re.search(r"[A-Za-z0-9]",s))
def load():
    fr=[]
    for c,stem in UNI.items():
        o=pd.read_csv(f"{REPO}/data/raw/nextml/summaries/{stem}.csv")
        d=o[["caption"]+C].copy(); d["source_row"]=np.arange(len(d))
        d["caption"]=d.caption.astype("string").str.replace(r"\s+"," ",regex=True).str.strip()
        n=d[C].sum(axis=1); s1=d.not_funny+2*d.somewhat_funny+3*d.funny; s2=d.not_funny+4*d.somewhat_funny+9*d.funny
        d["votes"]=n; d["score"]=s1/n.where(n>0)
        d["se"]=np.sqrt(np.maximum(1,s2-s1**2/n.where(n>0))/((n-1)*n).where(n>1))
        d["cartoon"]=c; d["file"]=stem; d["caption_id"]=stem+":"+d.source_row.astype(str)
        fr.append(d)
    df=pd.concat(fr,ignore_index=True)
    df=df[df.caption.map(lambda s: has_text(s) if s is not pd.NA else False)].reset_index(drop=True)
    g=df.groupby("cartoon").score
    df["z"]=(df.score-g.transform("mean"))/g.transform("std")
    df["se_z"]=df.se/g.transform("std")
    df["rank_in_pool"]=g.rank(ascending=False,method="min").astype(int)
    df["pool_size"]=df.groupby("cartoon").caption.transform("size")
    return df
