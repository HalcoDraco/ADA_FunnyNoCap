"""Chapter 3 extension: caption groups (topical / image / free / control / plain) on the whole archive.

Same definitions as the core ``project_analysis.world_flags``, generalised to the dated
extension lexicon (``world_topics_ext_v1.json``):
- a topic match counts as *current* only when the contest deadline is inside the topic's
  ``active`` ranges; topical matches outside them are ``out_of_window`` (neither topical nor
  plain);
- image pairs follow the core logic "a cue in the drawing AND an unusual share of captions":
  the neighbour share rule (topic share >= 3x the mean of the +-10 neighbouring cartoons,
  >= 5 captions; ``rule_pairs``) proposes (topic, cartoon) pairs, and an LLM reading of the
  drawing description, blind to captions and votes, keeps those where an element of the
  drawing plausibly prompts the topic (``data/lexicon/image_topics_ext_v1.csv``). This
  replaces the hand-written ``IMAGE_CUES`` of the core.
- groups use the confirmatory topic set (design "Two topic sets"); captions matched only by
  exploratory topics are neither topical nor plain (``topical_all`` is the all-topics variant);
- variant: ``data/lexicon/image_suggested_ext_v1.csv``, the stricter reading "the drawing
  itself depicts the topic" made on every drawing.
See docs/ch3_extension_design.md.
"""

import json
import os

import numpy as np
import pandas as pd

from src.models import ch3x_topics
from src.models.project_analysis import TOPICAL_KINDS

LEXICON_EXT = os.path.join("data", "lexicon", "world_topics_ext_v1.json")
IMAGE_TOPICS = os.path.join("data", "lexicon", "image_topics_ext_v1.csv")
IMAGE_SUGGESTED = os.path.join("data", "lexicon", "image_suggested_ext_v1.csv")
CACHE = os.path.join("data", "interim", "ch3_extension")
# kinds whose matches count at any date in the share rule (news topics count only in window)
RULE_KINDS = ("persistent_politics", "persistent_issue", "control")
NEIGHBOURS, MIN_RATIO, MIN_IMAGE_CAPTIONS = 10, 3.0, 5


def load_lexicon_ext(path=LEXICON_EXT):
    """Topics of the extension lexicon (dict topic -> spec), without the metadata keys."""
    with open(path) as f:
        data = json.load(f)
    return data["topics"] if "topics" in data else data


def kinds_of(lexicon):
    return pd.Series({t: spec["kind"] for t, spec in lexicon.items()})


def neighbour_ratio(share, neighbours=NEIGHBOURS):
    """Topic x cartoon: share / mean share of the ``neighbours`` cartoons on each side (itself excluded)."""
    cols = list(share.columns)
    out = pd.DataFrame(np.nan, index=share.index, columns=cols)
    values = share.to_numpy()
    for j in range(len(cols)):
        lo, hi = max(0, j - neighbours), min(len(cols), j + neighbours + 1)
        others = np.hstack([values[:, lo:j], values[:, j + 1:hi]])
        base = others.mean(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            out.iloc[:, j] = np.where(base > 0, values[:, j] / base, np.where(values[:, j] > 0, np.inf, 0.0))
    return out


def rule_pairs(tags, cartoon, kinds, rule_kinds=None, neighbours=NEIGHBOURS, min_ratio=MIN_RATIO,
               min_n=MIN_IMAGE_CAPTIONS):
    """(topic, cartoon) pairs flagged by the neighbour share rule, for topics of ``rule_kinds`` (default: all)."""
    topics = [t for t in tags.columns if rule_kinds is None or kinds[t] in rule_kinds]
    counts = tags[topics].groupby(np.asarray(cartoon)).sum().T
    sizes = pd.Series(np.asarray(cartoon)).value_counts().reindex(counts.columns)
    share = counts / sizes.to_numpy()
    ratio = neighbour_ratio(share, neighbours)
    hit = (ratio >= min_ratio) & (counts >= min_n)
    return {(t, int(c)) for t in hit.index for c in hit.columns if hit.at[t, c]}


def image_pairs(path=IMAGE_TOPICS):
    """(topic, cartoon) pairs an LLM reading of the drawing descriptions marked ``suggested`` = yes."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} is missing: run the drawing-topic labelling first")
    df = pd.read_csv(path)
    df = df[df["suggested"].astype(str).str.lower().isin(["yes", "true", "1"])]
    return {(t, int(c)) for t, c in zip(df["topic"], df["cartoon"])}


def caption_flags(df, lexicon, tags, image_pairs):
    """Boolean caption groups, on df's index (see the module docstring).

    ``tags``: caption x topic matches (any date); returns (flags, in_window tags).
    """
    kinds = kinds_of(lexicon)
    inside, outside = ch3x_topics.in_window(df, lexicon, tags)
    pairs = pd.DataFrame(False, index=df.index, columns=tags.columns)
    cartoon = df["cartoon"].to_numpy()
    for topic, c in image_pairs:
        if topic in pairs:
            pairs[topic] |= cartoon == c
    confirm = kinds.index[[lexicon[t].get("set", "confirmatory") == "confirmatory" for t in kinds.index]]
    all_topical = kinds.index[kinds.isin(TOPICAL_KINDS)]
    topical = all_topical.intersection(confirm, sort=False)  # Q2-Q4 use the confirmatory set
    control = kinds.index[kinds == "control"].intersection(confirm, sort=False)
    flags = pd.DataFrame(index=df.index)
    flags["topical"] = inside[topical].any(axis=1)
    flags["image"] = (inside[topical] & pairs[topical]).any(axis=1)
    flags["free"] = flags.topical & ~flags.image
    # control: a confirmatory control match and no non-control match of any set or date
    flags["control"] = tags[control].any(axis=1) & ~tags[all_topical].any(axis=1)
    flags["control_image"] = flags.control & (tags[control] & pairs[control]).any(axis=1)
    flags["control_free"] = flags.control & ~flags.control_image
    flags["out_of_window"] = outside[topical].any(axis=1) & ~flags.topical
    flags["plain"] = ~tags.any(axis=1)
    # captions matched only by exploratory topics are neither topical nor plain
    flags["exploratory_only"] = tags.any(axis=1) & ~tags[confirm].any(axis=1)
    flags["topical_all"] = inside[all_topical].any(axis=1)  # variant: confirmatory + exploratory
    for kind in TOPICAL_KINDS:
        flags[kind] = inside[topical[kinds[topical] == kind]].any(axis=1)
    new = [t for t in topical if lexicon[t].get("source") != "v1"]
    flags["new_topics"] = inside[new].any(axis=1)
    flags["v1_topics"] = inside[topical.difference(new)].any(axis=1)
    return flags, inside
