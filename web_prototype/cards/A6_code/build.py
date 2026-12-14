import sys, json; sys.path.insert(0,'.')
from load import *
df=load()
W="/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact"
def cap(c,text):
    m=df[(df.cartoon==c)&(df.caption==text)]
    assert len(m)==1,(c,text,len(m))
    r=m.iloc[0]
    mean=(r.not_funny+2*r.somewhat_funny+3*r.funny)/r.votes
    return dict(text=r.caption,cartoon=int(c),caption_id=r.caption_id,source_file=f"data/raw/nextml/summaries/{r.file}.csv",source_row=int(r.source_row),
        votes_1_not_funny=int(r.not_funny),votes_2_somewhat=int(r.somewhat_funny),votes_3_funny=int(r.funny),votes=int(r.votes),
        mean=round(float(mean),4),se_mean=round(float(r.se),4),z=round(float(r.z),3),se_z=round(float(r.se_z),4),
        rank_in_pool=int(r.rank_in_pool),pool_size=int(r.pool_size),n_words=len(r.caption.split()))
def pair(i,c,a,b,extra):
    A,B=cap(c,a),cap(c,b)
    if A["mean"]<B["mean"]: A,B=B,A
    gap=A["mean"]-B["mean"]
    clearer=bool((A["z"]-B["z"])>2*np.hypot(A["se_z"],B["se_z"]))
    sw=None if A["n_words"]==B["n_words"] else A["n_words"]<B["n_words"]
    import random
    order=["winner","loser"] if (i%2==0) else ["loser","winner"]
    return dict(id=i,cartoon=int(c),image=f"data/raw/nextml/cartoons/{c}.jpg",winner=A,loser=B,mean_gap=round(gap,4),
        both_100_votes=A["votes"]>=100 and B["votes"]>=100,clear_winner_rule=bool(gap>=0.25 and A["votes"]>=100 and B["votes"]>=100),
        clearer_pair_notebook_rule=clearer,shorter_caption_wins=sw,display_order=order,**extra)
hook=[(636,"Yes, we all had the potato salad. Why?","What line of work are you in?"),
      (635,"I don't normally date Middle-Aged men.","You know knight in shining armor is just a metaphor, right?"),
      (654,"Pardon me waiter, but there appears to be a fly, a house, and a cow in my soup.","Waiter, there’s a polar vortex in my soup!"),
      (659,"We had a good run, Ted, but I simply don’t have the counter space.","I'm leaving you for a toaster.")]
P2="reports/review/semantic_families_review.csv (ADA-ThatsFunnyNoCap-P2 repo; families sampled without consulting ratings; review labels empty in that file)"
P3="reports/review/family_review.csv (origin/roger/p3-preparation; human_label = same_punchline, author-confirmed)"
vs=[(659,"So you're a vegan?","Are you a vegan too?",659002844,P3),
    (653,"I just assumed you'd prefer red ...","I presumed you'd prefer red?",653003141,P2),
    (651,"I'm writing a prescription for something to help you unwind.","i’m writing a prescription that should help you unwind",651002098,P2),
    (649,"What is eminent domain?","The administration calls it eminent domain.",649000422,P3),
    (654,"It's an interesting presentation, but I ordered the tomato soup.","Looks interesting, but I ordered tomato soup.",654004632,P2),
    (641,"Can I call you back? I'm right in the middle of a staff meeting.","Let me call you back, I'm just in a staff meeting right now.",641007779,P2),
    (635,"How would you have dressed for a square table?","What would you wear if we had a square table?",635001913,P2)]
hp=[pair(i,*h,dict()) for i,h in enumerate(hook)]
vp=[pair(i,c,a,b,dict(family_cluster_id=int(f),family_source=s,model_prediction=None)) for i,(c,a,b,f,s) in enumerate(vs)]
for p in hp: assert p["clear_winner_rule"],p
out=dict(
 title="Game pairs: which caption did the crowd prefer?",
 producer="A6 (analysis agent), built from raw NextML summaries; read-only repo",
 branch_raw="local raw data (data/raw/nextml/summaries), same files on every branch; families from origin/roger/p3-preparation and the P2 repo",
 rating_definition="mean = (1*votes_1 + 2*votes_2 + 3*votes_3) / votes, recomputed from counts (src/data/nextml.py read_summary rule). se_mean = NextML formula. z = (mean - pool mean)/pool SD within the drawing's pool after dropping captions with no letter or digit (load_even_exposure rule, recomputed by A6; P3 corpus z may differ in the 3rd decimal if its filtering differs). se_z = se_mean / pool SD. rank_in_pool = 1 is the best mean in the pool.",
 file_mapping_note="Cartoon 643 uses file 644_lil-KLUCB, 646 uses 647, 655 uses 656, 656 uses 657 (EVEN_EXPOSURE_CONTESTS). All drawings used here map to their own file number.",
 selection_rule=dict(
  hook="4 rounds on 4 of the 22 approximately uniform-exposure drawings (636, 635, 654, 659). Winner: a top-ranked caption of the drawing chosen by A6 for readability. Loser: a caption from the same drawing hand-picked from a random sample of captions between the pool median and (top mean - 0.3), 5-14 words, chosen to be a plausible, non-gibberish contender, preferably on the same idea or template. Clear winner = mean difference >= 0.25 and both captions >= 100 votes (all 4 pass). Every caption read; offensive, sexual, slur-like, political-hate and real-private-person content excluded. Hand-picked: NOT a random sample of pairs.",
  vs_model="Pairs inside caption families that the project sampled for its semantic review (P2 review file: 24 families on the 22 uniform drawings; P3 review file: the 2 of its 24 families that lie on uniform drawings, 649 and 659, both author-confirmed same_punchline). For each family, all caption pairs were scored; keep the pair with the largest mean gap; one pair per drawing; both >= 100 votes (all uniform-pool captions have >= 100 votes). Exclusion: family 635006273 ('bring protection', sexual innuendo). Take the 6 largest-gap drawings (659, 653, 651, 649, 654, 641) plus drawing 635 (preferred running drawing; its next family, 'square table', has a small gap). Drawing 636 has no reviewed family, so it is not in this set. Within-family gaps are small (0.06-0.22): no pair meets the 0.25 'clear' threshold, which is the point of the round. clearer_pair_notebook_rule = z gap > 2*hypot(se_z), the notebook's 'Clearer pairs' definition.",
  model_prediction="Not available per pair. The notebook caches only per-drawing accuracies (src/models/project_analysis.py prediction(): rows = cartoon, model, subset, fold, accuracy, pairs), and the cache data/interim/project_p3 is not on this machine. model_prediction is null; compare the reader with the model's overall accuracy instead.",
  display_order="Pre-shuffled: even ids show the winner first, odd ids show the loser first. The page may reshuffle."),
 model_benchmarks=dict(
  style_lm_original=dict(value=0.5375380009,label="Style + LM, held-out accuracy, 22 uniform drawings (mean of per-drawing accuracies), leave-one-drawing-out, 11,137 pairs",source="reports/ch12_replication.json prediction[2] (origin/roger/p3-preparation)"),
  style_lm_original_ci95=dict(value=[52.2,55.3],unit="%",source="results.ipynb cell 49 output (origin/roger/p3-preparation)"),
  style_lm_extension=dict(value=0.5239211958,label="Style + LM, 356 predominantly uneven-exposure pools, five grouped folds, 169,089 pairs",source="reports/ch12_replication.json prediction[5]"),
  chance=dict(value=0.5,label="guessing",source="results.ipynb cell 48 markdown")),
 drawings_used=sorted({p["cartoon"] for p in hp+vp}),
 hook_pairs=hp, vs_model_pairs=vp)
json.dump(out,open(f"{W}/assets/data/game_pairs.json","w"),indent=1,ensure_ascii=False)
for p in hp+vp: print(p["cartoon"],round(p["mean_gap"],3),p["winner"]["votes"],p["loser"]["votes"],p["clearer_pair_notebook_rule"],p["shorter_caption_wins"],'|',p["winner"]["text"],'||',p["loser"]["text"], p["winner"]["rank_in_pool"],p["loser"]["rank_in_pool"],p["winner"]["z"],p["loser"]["z"])
print(out["drawings_used"])
