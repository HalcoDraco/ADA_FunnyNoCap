import glob, os, pandas as pd, sys
sys.path.insert(0, '/private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad/src_p3')
rows=[]
for p in sorted(glob.glob('/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap/data/raw/nextml/summaries/*.csv')):
    d=pd.read_csv(p, usecols=lambda c: c in ['caption','votes','not_funny','somewhat_funny','funny'])
    stem=os.path.basename(p)[:-4]
    rows.append(dict(stem=stem, contest=int(stem.split('_')[0]), rows=len(d), cnt=int(d[['not_funny','somewhat_funny','funny']].sum().sum())))
df=pd.DataFrame(rows)
df.to_csv('/private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad/scan.csv',index=False)
multi=df[df.contest.duplicated(keep=False)]
print(multi.to_string())
single=df[~df.contest.duplicated(keep=False) & (df.contest!=540)]
print('single files', len(single), single.rows.sum())
