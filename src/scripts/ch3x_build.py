"""Tag every caption of the archive with the extension lexicon and cache the tables (Chapter 3 extension).

Usage:
  python -m src.scripts.ch3x_build tags [--lexicon PATH] [--variant default|strict]
      caption x topic matches (any date) -> data/interim/ch3_extension/tags_<variant>.pkl
  python -m src.scripts.ch3x_build image-candidates
      (topic, cartoon) pairs passing the neighbour share rule (>= 3x the +-10 neighbouring
      cartoons, >= 5 captions), for every topic -> reports/ch3_extension/image/rule_pairs.csv
      (caption counts only; no vote or rating is read)
  python -m src.scripts.ch3x_build captions
      caption table with the group flags -> data/interim/ch3_extension/captions.pkl

The cache (data/interim) is not committed; rerunning rebuilds it in about 10-15 minutes.
"""

import argparse
import os

import pandas as pd

from src.models import ch3x_contests, ch3x_groups, ch3x_topics

CACHE = ch3x_groups.CACHE
IMAGE_DIR = os.path.join("reports", "ch3_extension", "image")


def tags_path(variant):
    return os.path.join(CACHE, f"tags_{variant}.pkl")


def build_tags(lexicon_path, variant):
    df = ch3x_topics.load_captions()
    lexicon = ch3x_groups.load_lexicon_ext(lexicon_path)
    tags = ch3x_topics.tag_dated(df, lexicon, variant=variant)
    tags.index = df["caption_id"].to_numpy()
    os.makedirs(CACHE, exist_ok=True)
    tags.to_pickle(tags_path(variant))
    print(f"{len(tags):,} captions x {tags.shape[1]} topics -> {tags_path(variant)}")
    print(tags.sum().sort_values(ascending=False).to_string())


def image_candidates(lexicon_path):
    df = ch3x_topics.load_captions()
    lexicon = ch3x_groups.load_lexicon_ext(lexicon_path)
    tags = pd.read_pickle(tags_path("default")).loc[df["caption_id"]].reset_index(drop=True)
    inside, _ = ch3x_topics.in_window(df.reset_index(drop=True), lexicon, tags)
    kinds = ch3x_groups.kinds_of(lexicon)
    # in-window matches for news topics; every match for persistent and control topics
    use = inside.copy()
    for t in tags.columns:
        if kinds[t] in ch3x_groups.RULE_KINDS:
            use[t] = tags[t]
    pairs = ch3x_groups.rule_pairs(use, df["cartoon"].to_numpy(), kinds, rule_kinds=tuple(kinds.unique()))
    counts = use.groupby(df["cartoon"].to_numpy()).sum()
    rows = [dict(cartoon=c, topic=t, kind=kinds[t], n_captions=int(counts.at[c, t])) for t, c in sorted(pairs)]
    out = pd.DataFrame(rows).sort_values(["cartoon", "topic"])
    os.makedirs(IMAGE_DIR, exist_ok=True)
    out.to_csv(os.path.join(IMAGE_DIR, "rule_pairs.csv"), index=False)
    print(f"{len(out)} rule pairs in {out.cartoon.nunique()} cartoons")
    print(out.topic.value_counts().head(20).to_string())


def build_captions(lexicon_path, image_path):
    df = ch3x_contests.load_all()
    lexicon = ch3x_groups.load_lexicon_ext(lexicon_path)
    tags = pd.read_pickle(tags_path("default")).loc[df["caption_id"]].reset_index(drop=True)
    pairs = ch3x_groups.image_pairs(image_path)
    flags, inside = ch3x_groups.caption_flags(df, lexicon, tags, pairs)
    out = pd.concat([df, flags], axis=1)
    out.to_pickle(os.path.join(CACHE, "captions.pkl"))
    inside.index = df["caption_id"].to_numpy()
    inside.to_pickle(os.path.join(CACHE, "in_window_default.pkl"))
    print(out[flags.columns].sum().to_string())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=["tags", "image-candidates", "captions"])
    parser.add_argument("--lexicon", default=ch3x_groups.LEXICON_EXT)
    parser.add_argument("--variant", default="default")
    parser.add_argument("--image", default=ch3x_groups.IMAGE_TOPICS)
    args = parser.parse_args()
    if args.step == "tags":
        build_tags(args.lexicon, args.variant)
    elif args.step == "image-candidates":
        image_candidates(args.lexicon)
    else:
        build_captions(args.lexicon, args.image)


if __name__ == "__main__":
    main()
