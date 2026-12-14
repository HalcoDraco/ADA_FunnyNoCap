import json
B="origin/roger/p3-preparation (f11858d)"
R="reports/ch12_replication.json"; NB="results.ipynb"; SVG="reports/figures/project/10_prediction.svg"
PA="src/models/project_analysis.py"; WD="src/models/wording.py"; G="ch3_website_artifact/assets/data/game_pairs.json"
def f(i,v,u,l,s,loc,b=B,ph=False): return dict(id="a6_"+i,value=v,unit=u,label=l,source_file=s,locator=loc,branch=b,post_hoc=ph)
F=[
f("acc_tfidf_orig",50.64087989,"%","TF-IDF held-out pair accuracy, 22 approximately uniform drawings (mean of per-drawing accuracies)",R,"prediction[0].accuracy = 0.5064087989"),
f("acc_style_orig",51.18150773,"%","Style (14 surface features) held-out pair accuracy, 22 uniform drawings",R,"prediction[1].accuracy = 0.5118150773"),
f("acc_stylelm_orig",53.75380009,"%","Style + LM held-out pair accuracy, 22 uniform drawings (notebook rounds to 53.8%)",R,"prediction[2].accuracy = 0.5375380009; also results.ipynb cell 49 and 63 outputs"),
f("acc_stylelm_orig_ci",[52.2,55.3],"%","Approximate 95% interval across the 22 drawings, Style + LM (t interval on per-drawing accuracies)",NB,"cell 49 output (analysis.mean_interval)"),
f("gain_lm_orig",2.57,"percentage points","Paired change from adding the 3 language scores (Style + LM minus Style), uniform group",NB,"cell 49 output"),
f("gain_lm_orig_ci",[0.83,4.31],"percentage points","Paired 95% interval of that change",NB,"cell 49 output"),
f("pairs_orig",11137,"pairs","Held-out within-family pairs, uniform group (all 22 test folds summed)",R,"prediction[0..2].pairs"),
f("pools_orig",22,"drawings","Test drawings, uniform group, leave-one-drawing-out (train on 21, test on 1)",R,"prediction[0].pools; methods.original_prediction"),
f("acc_tfidf_ext",50.93234596,"%","TF-IDF accuracy, predominantly uneven-exposure pools (extension)",R,"prediction[3].accuracy"),
f("acc_style_ext",52.11695757,"%","Style accuracy, extension pools",R,"prediction[4].accuracy"),
f("acc_stylelm_ext",52.39211958,"%","Style + LM accuracy, extension pools (notebook: 52.4%)",R,"prediction[5].accuracy; results.ipynb cell 48 markdown, cell 63 output"),
f("pairs_ext",169089,"pairs","Held-out pairs, extension pools",R,"prediction[3..5].pairs"),
f("pools_ext",356,"pools","Extension pools evaluated (two lack complete scene scores, one has no eligible non-tied family pair)",R,"prediction[5].pools; cell 48 markdown"),
f("acc_stylelm_ext_onerow",52.779346909,"%","Style + LM, extension, keeping one row per exact caption text (sensitivity; 155,760 pairs)",R,"repeated_text_sensitivity.prediction_one_row_per_text[2]"),
f("acc_tfidf_540",52.58397933,"%","TF-IDF accuracy on contest 540 (random sampling; sanity check only, trained on the uniform group)",R,"prediction[6].accuracy"),
f("acc_style_540",54.52196382,"%","Style accuracy on contest 540 (sanity check only)",R,"prediction[7].accuracy"),
f("acc_stylelm_540",47.54521964,"%","Style + LM accuracy on contest 540 (sanity check only; one drawing)",R,"prediction[8].accuracy"),
f("pairs_540",387,"pairs","Held-out pairs, contest 540",R,"prediction[6..8].pairs"),
f("chance",50,"%","Accuracy of guessing (dashed line)",NB,"cell 48 markdown"),
f("clear_tfidf",56.7,"%","TF-IDF accuracy on 'clearer pairs' (z gap > 2 SE of the gap), uniform group, same models not retrained",SVG,"text_ '56.7%' annotation, right panel"),
f("clear_style",54.7,"%","Style accuracy on clearer pairs, uniform group",SVG,"'54.7%' annotation, right panel"),
f("clear_stylelm",57.4,"%","Style + LM accuracy on clearer pairs, uniform group",SVG,"'57.4%' annotation (text_22), right panel"),
f("clear_tfidf_ci",[52.0,61.4],"%","Approx. 95% interval, TF-IDF clearer pairs, read from errorbar coordinates (method checked: reproduces cell 49's [52.2, 55.3] for Style + LM all pairs)",SVG,"LineCollection_4 x-coords mapped with xtick_6 (40) and xtick_10 (80)",ph=True),
f("clear_style_ci",[50.3,59.0],"%","Approx. 95% interval, Style clearer pairs (from SVG errorbar)",SVG,"LineCollection_5",ph=True),
f("clear_stylelm_ci",[54.9,59.9],"%","Approx. 95% interval, Style + LM clearer pairs (from SVG errorbar)",SVG,"LineCollection_6",ph=True),
f("all_tfidf_ci",[49.8,51.5],"%","Approx. 95% interval, TF-IDF all pairs (from SVG errorbar): includes 50%",SVG,"LineCollection_1",ph=True),
f("all_style_ci",[49.8,52.5],"%","Approx. 95% interval, Style all pairs (from SVG errorbar): includes 50%",SVG,"LineCollection_2",ph=True),
f("max_pairs_per_family",10,"pairs","At most 10 sampled pairs per family (seed 42); ties excluded (gap must be > 0)",PA,"prediction(): same_joke_pairs(..., max_per_cluster=10, seed=42); wording.py same_joke_pairs"),
f("tfidf_max_features",12000,"features","TF-IDF vocabulary cap (word 1-2 grams, min_df=3, sublinear tf), fitted on training drawings only",PA,"prediction(): TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True, min_df=3, max_features=12000)"),
f("n_style_features",14,"features","Surface features in 'Style'",NB,"cell 39/46 markdown; wording.py FEATURES minus LM_FEATURES"),
f("n_lm_features",3,"features","Language scores added in 'Style + LM' (surprisal, end_surprisal, scene_fit from SmolLM2)",PA,"LM_FEATURES"),
f("family_cut_quantile",0.90,"quantile","Main family cut: 90th percentile of nearest-neighbour MiniLM similarity (1000 captions per uniform drawing), average-linkage cosine tree",PA,"calibration(): quantiles Primary=.90; families()"),
f("ext_folds",5,"folds","Extension pools use five grouped folds; identical images share a fold",R,"methods.extension_prediction; known_identical_images"),
f("game_hook_pairs",4,"pairs","Hook-game rounds (same drawing, mean gap >= 0.25, both >= 100 votes)",G,"hook_pairs",b="local raw data; built by A6",ph=True),
f("game_vs_pairs",7,"pairs","Vs-model rounds (within reviewed families, uniform drawings)",G,"vs_model_pairs",b="local raw data; built by A6",ph=True),
f("game_vs_gap_range",[0.060,0.215],"rating points (1-3 scale)","Mean-rating gaps of the 7 vs-model pairs: none reaches 0.25",G,"vs_model_pairs[].mean_gap",b="local raw data; built by A6",ph=True),
f("game_vs_clearer",3,"pairs of 7","Vs-model pairs that meet the notebook's clearer-pair rule (z gap > 2 SE)",G,"vs_model_pairs[].clearer_pair_notebook_rule",b="local raw data; built by A6",ph=True),
f("game_vs_shorter_wins",3,"pairs of 7","Vs-model pairs where the shorter caption won (keep-it-short heuristic scores 3/7)",G,"vs_model_pairs[].shorter_caption_wins",b="local raw data; built by A6",ph=True),
f("game_636_top",1.66,"mean rating (1-3)","636 top caption 'Yes, we all had the potato salad. Why?' (397 votes: 219/94/84)","data/raw/nextml/summaries/636_lil-KLUCB.csv","row 0; recomputed mean 1.6599",b="local raw data"),
]
json.dump(F,open("/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact/facts/A6.json","w"),indent=1)
print(len(F))
