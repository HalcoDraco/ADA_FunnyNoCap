"""Freeze the extension lexicon (data/lexicon/world_topics_ext_v1.json).

Topic sets (docs/ch3_extension_design.md, "Two topic sets"):
- confirmatory: the v1 topics plus topics whose Wikipedia article is among the 60 most-linked
  Current Events articles (W1) or the 60 top trending articles (W2) of an epoch;
- exploratory: the other topics (found only from caption term bursts);
- every topic must be matched by >= 30 captions in >= 3 contests over the whole archive
  (caption counts only, no timing, votes or ratings), otherwise it is dropped.

Inputs: the draft lexicon (world_topics_ext_candidates.json), the topics added from the
Wikipedia lists (world_topics_ext_wiki_additions.json: 17 by hand, source `wiki`;
world_topics_ext_wiki_rule_additions.json: the written rule applied to every unmapped top-60
article, source `wiki_rule`, see reports/ch3_extension/topics/wikipedia_rule_README.md), the article -> topic map for articles
whose title is not in a topic's ``wiki`` list (ext_wiki_topic_map.csv) and W2's redirect
titles (wikipedia_ext_titles.json, ext_articles.csv).

    python -m src.scripts.ch3x_freeze            # writes the frozen lexicon + selection table
    python -m src.scripts.ch3x_freeze --dry-run  # selection table only
"""

import argparse
import json
import os

import pandas as pd

from src.models import ch3x_topics

LEX = os.path.join("data", "lexicon")
CANDIDATES = os.path.join(LEX, "world_topics_ext_candidates.json")
ADDITIONS = os.path.join(LEX, "world_topics_ext_wiki_additions.json")  # 17 hand additions (source wiki)
RULE_ADDITIONS = os.path.join(LEX, "world_topics_ext_wiki_rule_additions.json")  # written rule (source wiki_rule)
MAP = os.path.join(LEX, "ext_wiki_topic_map.csv")
TITLES = os.path.join(LEX, "wikipedia_ext_titles.json")
ARTICLES = os.path.join(LEX, "ext_articles.csv")
NEWS = os.path.join("reports", "ch3_extension", "news", "epoch_top_news.csv")
TRENDS = os.path.join("reports", "ch3_extension", "trends", "epoch_top_trends.csv")
OUT_LEX = os.path.join(LEX, "world_topics_ext_v1.json")
OUT_DIR = os.path.join("reports", "ch3_extension", "topics")
TOP_N, MIN_CAPTIONS, MIN_CONTESTS = 60, 30, 3
# W2 fetched the Trump tax article for the v1 topic that had no article
EXTRA_WIKI = {"trump_taxes": ["Tax_returns_of_Donald_Trump"]}


def norm(title):
    return str(title).replace(" ", "_").casefold()


def merged_lexicon():
    with open(CANDIDATES) as f:
        lex = json.load(f)["topics"]
    for path, source in [(ADDITIONS, "wiki"), (RULE_ADDITIONS, "wiki_rule")]:
        with open(path) as f:
            for topic, spec in json.load(f)["topics"].items():
                if topic in lex:
                    raise ValueError(f"added topic {topic} already in the lexicon")
                lex[topic] = dict(spec, source=source)
    for topic, wiki in EXTRA_WIKI.items():
        lex[topic]["wiki"] = list(dict.fromkeys(lex[topic].get("wiki", []) + wiki))
    return lex


def aliases(lex):
    """Topic -> set of normalised Wikipedia titles (its articles, their redirects, mapped articles)."""
    with open(TITLES) as f:
        titles = json.load(f)
    arts = pd.read_csv(ARTICLES)
    out = {t: {norm(w) for w in spec.get("wiki", [])} for t, spec in lex.items()}
    for _, r in arts.iterrows():
        names = {norm(r.requested_title), norm(r.resolved_title)}
        for t in out:
            if out[t] & names:
                out[t] |= names | {norm(x) for x in titles.get(r.resolved_title, [])}
    for _, r in pd.read_csv(MAP).iterrows():
        if r.topic not in out:
            raise ValueError(f"map names unknown topic {r.topic}")
        out[r.topic].add(norm(r.article))
    return out


def epoch_hits(alias):
    """Rows (source, epoch, rank, article, topic) of top-60 articles that belong to a topic."""
    news = pd.read_csv(NEWS)
    news = news[news["rank"] <= TOP_N].assign(source="news", rank=lambda d: d["rank"])
    trends = pd.read_csv(TRENDS)
    trends = trends[trends["trend_rank"].notna() & (trends["trend_rank"] <= TOP_N)]
    trends = trends.assign(source="trend", rank=trends["trend_rank"].astype(int))
    rows = []
    for df in (news, trends):
        for r in df.itertuples():
            for t, names in alias.items():
                if norm(r.article) in names:
                    rows.append(dict(source=r.source, epoch=r.epoch, rank=int(r.rank), article=r.article, topic=t))
    return pd.DataFrame(rows)


def selection(lex, hits, counts):
    rows = []
    for t, spec in lex.items():
        h = hits[hits["topic"] == t]
        c = counts.set_index("topic").loc[t]
        support = (c.n_all >= MIN_CAPTIONS) and (c.n_contests_all >= MIN_CONTESTS)
        listed = len(h) > 0
        if not support:
            set_ = "dropped"
        elif spec.get("source") == "v1" or listed:
            set_ = "confirmatory"
        else:
            set_ = "exploratory"
        rows.append(dict(topic=t, kind=spec["kind"], source=spec.get("source"), set=set_,
                         wikipedia_listed=listed,
                         epochs_listed=",".join(sorted(h["epoch"].unique())),
                         best_rank=int(h["rank"].min()) if listed else None,
                         listed_as="; ".join(sorted({f"{s}:{a}" for s, a in zip(h["source"], h["article"])}))[:300],
                         n_all=int(c.n_all), n_contests_all=int(c.n_contests_all),
                         n_in_window=int(c.n_captions), n_contests_in_window=int(c.n_contests),
                         n_out_of_window=int(c.n_out_of_window)))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    lex = merged_lexicon()
    alias = aliases(lex)
    hits = epoch_hits(alias)
    df = ch3x_topics.load_captions()
    tags = ch3x_topics.tag_dated(df, lex)
    counts = ch3x_topics.candidate_counts(df, lex, tags)
    sel = selection(lex, hits, counts)
    os.makedirs(OUT_DIR, exist_ok=True)
    hits.to_csv(os.path.join(OUT_DIR, "wikipedia_epoch_hits.csv"), index=False)
    sel.to_csv(os.path.join(OUT_DIR, "topic_selection.csv"), index=False)
    print(sel["set"].value_counts().to_string())
    print(sel[["topic", "kind", "source", "set", "epochs_listed", "n_all", "n_contests_all", "n_in_window"]].to_string())
    if args.dry_run:
        return
    keep = sel[sel["set"] != "dropped"].set_index("topic")
    topics = {t: dict(lex[t], set=keep.at[t, "set"]) for t in keep.index}
    frozen = {"version": "ext_v1", "frozen": True, "frozen_on": "2026-12-13",
              "note": ("Frozen extension lexicon (docs/ch3_extension_design.md). Same format as v1 plus active, "
                       "dated_include, kind, source (v1 / burst / wiki), set (confirmatory / exploratory), wiki. "
                       "Selection: reports/ch3_extension/topics/topic_selection.csv "
                       "(src/scripts/ch3x_freeze.py). The draft is world_topics_ext_candidates.json."),
              "topics": topics}
    with open(OUT_LEX, "w") as f:
        json.dump(frozen, f, indent=1, ensure_ascii=False)
    print(f"wrote {OUT_LEX}: {len(topics)} topics")


if __name__ == "__main__":
    main()
