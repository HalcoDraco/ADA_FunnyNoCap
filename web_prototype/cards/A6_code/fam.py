import sys, itertools; sys.path.insert(0,'.')
from load import *
df=load()
P2="/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA-ThatsFunnyNoCap-P2/reports/review/semantic_families_review.csv"
r2=pd.read_csv(P2); r3=pd.read_csv("fr_p3.csv")
rows=[]
for r in r2.itertuples():
    caps=[re.sub(r"\s+"," ",x).strip() for x in r.captions.split("\n") if x.strip()]
    sub=df[df.cartoon==r.cartoon]
    ids=[]
    for t in caps:
        m=sub[sub.caption==t]
        ids.append(m.index[0] if len(m) else None)
        if len(m)!=1: print("MATCH",r.cartoon,len(m),repr(t))
    rows.append((("p2",r.cartoon,r.cluster,r.same_joke,r.reviewer),ids))
for r in r3[r3.cartoon.isin(UNI)].itertuples():
    ids=[df.index[df.caption_id==i][0] for i in r.caption_ids.split()]
    rows.append((("p3",r.cartoon,r.cluster,r.human_label,r.reviewer),ids))
out=[]
for meta,ids in rows:
    for a,b in itertools.combinations([i for i in ids if i is not None],2):
        A,B=df.loc[a],df.loc[b]
        if A.score<B.score: A,B=B,A
        gap=A.score-B.score; clear=(A.z-B.z)>2*np.hypot(A.se_z,B.se_z)
        out.append(dict(src=meta[0],cartoon=meta[1],cluster=meta[2],label=meta[3],win=A.caption,lose=B.caption,ws=round(A.score,3),ls=round(B.score,3),gap=round(gap,3),wv=A.votes,lv=B.votes,clear=clear))
o=pd.DataFrame(out).sort_values("gap",ascending=False)
pd.set_option("display.width",250); pd.set_option("display.max_colwidth",70); pd.set_option("display.max_rows",200)
print(o.to_string())
