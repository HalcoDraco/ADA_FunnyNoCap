"""LLM validation of the extension lexicon (docs/ch3_extension_design.md, "Validation").

Steps:
  python -m src.scripts.ch3x_validation sample
      stratified sample (seed 2026): 8 captions per topic (drawn among the captions the frozen
      lexicon tags, any date), 88 `near` (untagged, news/political vocabulary), 88 `rest`, and
      `inwin:<topic>`: 8 more in-window matches per news_event topic, so that precision can be
      scored on the in-window matches the analysis groups use.
      -> data/lexicon/validation_ext_sample.csv  (with the lexicon prediction; kept for scoring)
         reports/ch3_extension/validation/items.csv (blind: id, date, caption; no prediction)
  python -m src.scripts.ch3x_validation adjudicate
      items where the two LLM passes disagree -> reports/ch3_extension/validation/items_adjudicate.csv
  python -m src.scripts.ch3x_validation score
      merges the passes into `label`, Cohen's kappa, precision/recall per topic and pooled with
      95% intervals -> reports/ch3_extension/validation/{per_topic.csv,pooled.csv,summary.md}

Labels are LLM labels (Claude subagents, instructions in docs/ch3_extension_validation_prompt.md).
`label_check_1/2` were empty for the later human check; they were filled on 13 Dec 2026
(``ch3x_human import``). ``score`` keeps the hand-written part of summary.md after ``MARKER``.
"""

import argparse
import os

import numpy as np
import pandas as pd

from src.models import ch3x_groups, ch3x_topics, world
from src.models.project_analysis import NEAR

SAMPLE = os.path.join("data", "lexicon", "validation_ext_sample.csv")
OUT = os.path.join("reports", "ch3_extension", "validation")
PER_TOPIC, N_NEAR, N_REST, SEED = 8, 88, 88, 2026
# core NEAR vocabulary plus the news vocabulary of 2016-17 and 2020-24 (written before labelling)
NEAR_EXT = NEAR + (r"|covid\w*|pandemic\w*|virus\w*|masks?|zoom|vaccin\w*|biden|kamala|harris|robots?|ai|"
                   r"chatbots?|crypto\w*|bitcoin|inflation|prices?|ukrain\w*|putin|russia\w*|musk|tesla|"
                   r"tiktok|instagram|influencers?|guns?|israel\w*|korea\w*|obama|court|abortion|queen|king|"
                   r"royal\w*|olympic\w*|election\w*|campaign\w*|protest\w*|police|lockdown|quarantin\w*|"
                   r"remote|working from home|wfh|boomers?|millennials?|facebook|jedi|terror\w*|syria\w*")


def tagged():
    df = ch3x_topics.load_captions()
    tags = pd.read_pickle(os.path.join(ch3x_groups.CACHE, "tags_default.pkl")).loc[df["caption_id"]]
    tags.index = df.index
    lex = ch3x_groups.load_lexicon_ext()
    inside, _ = ch3x_topics.in_window(df, lex, tags[list(lex)])
    return df, tags[list(lex)], inside, lex


def sample():
    df, tags, inside, lex = tagged()
    rng = np.random.default_rng(SEED)
    any_tag = tags.any(axis=1)
    near = world.tag_captions(df, {"near": NEAR_EXT})["near"] & ~any_tag
    chosen, rows = set(), []

    def draw(pool, n, stratum):
        pool = [i for i in pool if i not in chosen]
        pick = rng.choice(pool, size=min(n, len(pool)), replace=False)
        for i in sorted(pick):
            chosen.add(i)
            rows.append((i, stratum))

    for t in tags.columns:
        draw(np.flatnonzero(tags[t].to_numpy()), PER_TOPIC, f"topic:{t}")
    draw(np.flatnonzero(near.to_numpy()), N_NEAR, "near")
    draw(np.flatnonzero((~any_tag & ~near).to_numpy()), N_REST, "rest")
    for t in tags.columns:
        if lex[t]["kind"] == "news_event":
            draw(np.flatnonzero(inside[t].to_numpy()), PER_TOPIC, f"inwin:{t}")
    idx = [i for i, _ in rows]
    s = df.iloc[idx][["caption_id", "official", "cartoon", "submission_end", "caption"]].reset_index(drop=True)
    s["stratum"] = [st for _, st in rows]
    s["predicted"] = [";".join(tags.columns[tags.iloc[i].to_numpy()]) or "none" for i in idx]
    s["predicted_in_window"] = [";".join(tags.columns[inside.iloc[i].to_numpy()]) or "none" for i in idx]
    s = s.iloc[rng.permutation(len(s))].reset_index(drop=True)
    s.insert(0, "sample_id", np.arange(len(s)))
    s["month"] = pd.to_datetime(s["submission_end"]).dt.strftime("%Y-%m")
    for c in ["label_A", "label_B", "label_adj", "label", "label_check_1", "label_check_2", "label_check"]:
        s[c] = ""
    s.to_csv(SAMPLE, index=False)
    os.makedirs(OUT, exist_ok=True)
    s[["sample_id", "month", "caption"]].to_csv(os.path.join(OUT, "items.csv"), index=False)
    sizes = {f"topic:{t}": int(tags[t].sum()) for t in tags.columns}
    sizes.update(near=int(near.sum()), rest=int((~any_tag & ~near).sum()))
    sizes.update({f"inwin:{t}": int(inside[t].sum()) for t in tags.columns})
    pd.Series(sizes, name="N").rename_axis("stratum").to_csv(os.path.join(OUT, "stratum_sizes.csv"))
    print(s["stratum"].str.split(":").str[0].value_counts().to_string(), len(s))


def _norm(label):
    parts = sorted({p.strip() for p in str(label).split(";") if p.strip() and p.strip() != "none"})
    return ";".join(parts) or "none"


MARKER = "<!-- reading: written by hand after the run; kept when `score` regenerates the part above -->"


def _passes():
    s = pd.read_csv(SAMPLE, keep_default_na=False)
    for p in ["A", "B"]:
        lab = pd.read_csv(os.path.join(OUT, f"pass_{p}.csv"), keep_default_na=False)
        assert len(lab) == len(s) and lab["sample_id"].is_unique, f"pass {p} incomplete"
        s[f"label_{p}"] = s["sample_id"].map(lab.set_index("sample_id")["label"].map(_norm))
    return s


def adjudicate():
    s = _passes()
    d = s[s.label_A != s.label_B][["sample_id", "month", "caption"]]
    d.to_csv(os.path.join(OUT, "items_adjudicate.csv"), index=False)
    print(f"{len(d)} disagreements of {len(s)}")


def score():
    from sklearn.metrics import cohen_kappa_score
    s = _passes()
    adj = pd.read_csv(os.path.join(OUT, "adjudication.csv"), keep_default_na=False).set_index("sample_id")["label"]
    s["label_adj"] = s["sample_id"].map(adj.map(_norm)).fillna("")
    s["label"] = np.where(s.label_A == s.label_B, s.label_A, s.label_adj)
    assert (s["label"] != "").all(), "adjudication missing for some disagreements"
    s.to_csv(SAMPLE, index=False)
    lex = ch3x_groups.load_lexicon_ext()
    full = s
    topics = list(lex)
    sizes = pd.read_csv(os.path.join(OUT, "stratum_sizes.csv")).set_index("stratum")["N"].to_dict()
    n_tagged = pd.Series({t: sizes[f"topic:{t}"] for t in topics})
    main = ~s["stratum"].str.startswith("inwin:")
    pred_all = world.labels_to_frame(s["predicted"], topics)
    truth_all = world.labels_to_frame(s["label"], topics)
    pred_in = world.labels_to_frame(s["predicted_in_window"], topics)
    # precision on in-window matches: rows sampled for t (topic:t or inwin:t) whose in-window tag is t
    prec_in = {}
    for t in topics:
        own = s["stratum"].isin([f"topic:{t}", f"inwin:{t}"]) & pred_in[t]
        prec_in[t] = (truth_all.loc[own, t].mean() if own.any() else np.nan, int(own.sum()))
    s, pred, truth = s[main], pred_all[main], truth_all[main]
    per = world.precision_recall(s["stratum"], pred, truth, sizes, n_tagged)
    per["precision_in_window"] = [prec_in[t][0] for t in per.index]
    per["n_checked_in_window"] = [prec_in[t][1] for t in per.index]
    per = per.join(pd.Series({t: lex[t]["kind"] for t in topics}, name="kind"))
    per = per.join(pd.Series({t: lex[t]["set"] for t in topics}, name="set"))
    per.to_csv(os.path.join(OUT, "per_topic.csv"))
    scopes = {"all topics": topics,
              "confirmatory topical": [t for t in topics if lex[t]["set"] == "confirmatory" and lex[t]["kind"] != "control"],
              "all topical": [t for t in topics if lex[t]["kind"] != "control"]}
    pooled = []
    for name, cols in scopes.items():
        iv = world.pooled_interval(s["stratum"], pred[cols], truth[cols], sizes, n_tagged[cols])
        iv = iv.reset_index() if not isinstance(iv.index, pd.RangeIndex) else iv
        pooled.append(iv.assign(scope=name))
    pooled = pd.concat(pooled)
    for name, cols in scopes.items():  # pooled in-window precision (tagged-count weighted)
        num = den = 0.0
        for t in cols:
            p_t, n_t = prec_in[t]
            if n_t:
                w = sizes[f"inwin:{t}"]
                num, den = num + p_t * w, den + w
        pooled = pd.concat([pooled, pd.DataFrame([{"index": "in-window point", "precision": num / den if den else np.nan,
                                                   "scope": name}])])
    pooled.to_csv(os.path.join(OUT, "pooled.csv"), index=False)
    kappa = cohen_kappa_score(full.label_A, full.label_B)
    path = os.path.join(OUT, "summary.md")
    kept = ""
    if os.path.exists(path):  # the hand-written reading / human check after the marker survives a rerun
        old = open(path).read()
        kept = old[old.index(MARKER):] if MARKER in old else ""
    with open(path, "w") as f:
        f.write("# Extension lexicon: LLM validation\n\n")
        f.write(f"- Sample: {len(full)} captions ({PER_TOPIC} per topic, {N_NEAR} near, {N_REST} rest, "
                f"{PER_TOPIC} more in-window per news_event topic; seed {SEED}). Recall uses the main strata only.\n")
        f.write(f"- Two blind LLM passes: Cohen's kappa {kappa:.3f} on the full label; "
                f"{int((full.label_A != full.label_B).sum())} disagreements adjudicated by a third pass.\n")
        f.write("- These are LLM labels, not human labels; `label_check_1/2` hold the human labels (filled 13 Dec 2026; "
                "see Human check).\n\n")
        cols = list(pooled.columns)
        f.write("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n")
        for row in pooled.itertuples(index=False):
            f.write("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else ("" if v is None else str(v)) for v in row) + " |\n")
        f.write("\n" + (kept or MARKER + "\n"))
    print(open(path).read())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["sample", "adjudicate", "score"])
    {"sample": sample, "adjudicate": adjudicate, "score": score}[ap.parse_args().step]()


if __name__ == "__main__":
    main()
