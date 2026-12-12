"""Chapter 3 placebo: do captions with any specific, non-topical reference also split the crowd?

The main Chapter 3 finding is that captions referring to current events ("topical", frozen lexicon
``data/lexicon/world_topics_v1.json``) get more extreme votes than plain captions of the same contest
at equal rating. This module builds a placebo group of captions that name something specific the
reader must recognise but that is NOT a current event, so the same comparison can be run on it.

Two placebo rules, both frozen in ``data/lexicon/placebo_names_v1.json`` from caption text alone
(no rating or vote of any caption was read while building them):

* ``canon`` (primary): a curated list of evergreen references (myth and religion, folklore and
  fairy tales, history, classic arts, classic film/TV characters, legendary places), word-bounded
  and case-sensitive by default (proper names are capitalized), with context rules for ambiguous names.
* ``auto`` (broad): any mid-sentence capitalized token (``world._mid_sentence_caps``) that the
  corpus itself writes capitalized (>= ``min_cap_share`` of its uses), seen in >= ``min_captions``
  captions, not a stop/starter word, calendar word or demonym, not matching any pattern of the topic
  lexicon, and, if it is a common first name, only when next to another capitalized word
  ("Bo Peep", "Muhammad Ali"; a lone "Harold," is a vocative, not a reference).

Only captions untagged by the topic lexicon ("plain") can be placebo. Plain captions naming a
2016-2019 news/politics figure absent from the lexicon (``contemporary``) and plain captions with a
placebo name plus near-topical vocabulary (``analysis.NEAR``) are set aside: they are neither a
clean placebo nor clean plain. ``plain_prime`` = plain captions with no placebo name, no
contemporary name. A placebo name is image-triggered in a drawing if it appears in the drawing's
description or is concentrated there (>= ``min_count`` captions and >= ``min_ratio`` times its mean
share in the other drawings); captions with any image-triggered name form ``*_image``, the rest ``*_free``.
"""

import collections
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.models import world

PLACEBO = Path("data/lexicon/placebo_names_v1.json")
VARIANTS = ("canon", "auto")
PLACEBO_GROUPS = ("canon", "canon_free", "canon_image", "auto", "auto_free", "auto_image")
_FLAGS = 0  # case-sensitive by default; patterns may use (?i:...) locally


# --------------------------------------------------------------------------------------------
# Matching
# --------------------------------------------------------------------------------------------


def _rx(patterns, flags=_FLAGS):
    """Word-bounded alternation of ``patterns`` (None if empty); case-sensitive unless ``flags``."""
    if isinstance(patterns, str):
        patterns = [patterns]
    if not patterns:
        return None
    return re.compile(r"(?<![\w])(?:%s)(?![\w])" % "|".join(f"(?:{p})" for p in patterns), flags)


def tag_entry(texts, spec):
    """Boolean Series: cleaned texts matching one canon entry.

    ``spec``: ``include`` patterns, optional ``ambiguous`` + ``context`` (both must match) and
    ``exclude`` (removed before matching). Case-sensitive; context is case-insensitive.
    """
    exclude = _rx(spec.get("exclude"))
    if exclude is not None:
        texts = texts.str.replace(exclude, " ", regex=True)
    hit = pd.Series(False, index=texts.index)
    include = _rx(spec.get("include"))
    if include is not None:
        hit |= texts.str.contains(include)
    ambiguous, context = _rx(spec.get("ambiguous")), _rx(spec.get("context"), re.I)
    if ambiguous is not None and context is not None:
        hit |= texts.str.contains(ambiguous) & texts.str.contains(context)
    return hit


def tag_canon(data, canon, text_col="caption"):
    """Boolean DataFrame, one column per canon entry."""
    texts = world._texts(data, text_col)
    return pd.DataFrame({name: tag_entry(texts, spec) for name, spec in canon.items()}, index=texts.index)


def _cap_sequences(text):
    """Mid-sentence capitalized tokens of a text, each with a flag: next to another capitalized word."""
    out = []
    for sentence in world._SENTENCE.split(world._clean(text)):
        words = [world._POSSESSIVE.sub("", w.strip(".'-")) for w in world._CAP_WORD.findall(sentence)]
        caps = [len(w) > 1 and w[0].isupper() and not w.isupper() for w in words]
        for i in range(1, len(words)):
            if caps[i]:
                paired = caps[i - 1] if i > 1 else False
                paired = paired or (i + 1 < len(words) and caps[i + 1])
                out.append((words[i], paired))
    return out


def auto_names(data, tokens, first_names, text_col="caption"):
    """Per caption: the set of frozen auto tokens it uses (first names only when paired)."""
    tokens, first_names = set(tokens), set(first_names)
    texts = world._texts(data, text_col)
    found = []
    for text in texts:
        names = set()
        for w, paired in _cap_sequences(text):
            if w in tokens and (paired or w not in first_names):
                names.add(w)
        found.append(names)
    return pd.Series(found, index=texts.index)


def _lexicon_rx(lexicon):
    """Case-insensitive full-word regex of every pattern in the topic lexicon (all fields)."""
    patterns = []
    for spec in lexicon.values():
        for field in ("include", "ambiguous", "context", "broad", "exclude"):
            patterns += spec.get(field, [])
    return re.compile(r"^(?:%s)$" % "|".join(f"(?:{p})" for p in patterns), re.I)


def derive_auto_tokens(texts, lexicon, first_names, stop, min_captions=3, min_cap_share=0.8):
    """The automatic placebo rule, from caption text only. Returns (tokens, table).

    ``texts``: captions of the whole corpus; ``lexicon``: topic lexicon {topic: spec}; ``first_names``:
    common first names (kept only when paired); ``stop``: extra excluded words (calendar, demonyms,
    contemporary names), compared lower-case. A token qualifies if it is a mid-sentence capitalized
    word (``world._mid_sentence_caps``) in >= ``min_captions`` captions, its capitalized uses are
    >= ``min_cap_share`` of all its uses (``cap / (cap + lower)``, lower = captions using it in lower
    case), it is not in ``world.STARTERS``/``stop`` and no topic-lexicon pattern matches it whole.
    """
    texts = pd.Series(list(texts)).map(world._clean)
    cap = collections.Counter()
    for t in texts:
        cap.update(world._mid_sentence_caps(t))
    lower = collections.Counter()
    for t in texts:
        lower.update({w for w in re.findall(r"[a-z][a-z'\-]*[a-z]", t)})
    lex = _lexicon_rx(lexicon)
    stop = {s.lower() for s in stop}
    rows = []
    for w, n in cap.items():
        low = lower.get(w.lower(), 0)
        rows.append({"token": w, "cap": n, "lower": low, "cap_share": n / (n + low),
                     "starter": w.lower() in world.STARTERS, "stop": w.lower() in stop,
                     "lexicon": bool(lex.match(w)), "first_name": w in first_names})
    table = pd.DataFrame(rows).sort_values("cap", ascending=False, ignore_index=True)
    table["keep"] = ((table.cap >= min_captions) & (table.cap_share >= min_cap_share) & ~table.starter
                     & ~table.stop & ~table.lexicon)
    return sorted(table.loc[table.keep, "token"]), table


# --------------------------------------------------------------------------------------------
# Frozen lexicon
# --------------------------------------------------------------------------------------------


def load_placebo(path=PLACEBO):
    with open(path) as f:
        return json.load(f)


def build_spec(draft, texts, lexicon, first_names, frozen_on, extra=None):
    """Frozen spec from the hand-written ``draft`` rules: adds the automatic token list.

    ``texts``: all captions of the corpus; ``first_names``: a list of common first names (only the
    ones among the kept tokens are stored, so the frozen file does not depend on the word list).
    """
    auto = dict(draft["auto"])
    tokens, _ = derive_auto_tokens(texts, lexicon, first_names, auto["stop"] + draft["contemporary"],
                                   auto["min_captions"], auto["min_cap_share"])
    auto["tokens"] = tokens
    auto["first_names"] = sorted(set(tokens) & set(first_names))
    spec = {k: v for k, v in draft.items() if k not in ("version", "frozen", "note")}
    return {"version": "v1", "frozen_on": frozen_on, **(extra or {}), **spec, "auto": auto}


def check_auto_tokens(spec, texts, lexicon):
    """Recompute the automatic rule on ``texts`` with the frozen first names; raise if tokens differ."""
    auto = spec["auto"]
    tokens, _ = derive_auto_tokens(texts, lexicon, auto["first_names"], auto["stop"] + spec["contemporary"],
                                   auto["min_captions"], auto["min_cap_share"])
    if tokens != auto["tokens"]:
        raise ValueError("the automatic placebo rule no longer reproduces the frozen token list")
    return True


def freeze_placebo(spec, path=PLACEBO):
    """Write the placebo rules once; later calls check the file is frozen and its rules equal ``spec``.

    Only ``frozen_on`` and ``note`` may differ. Raises ValueError otherwise (save a v2 instead).
    """
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({**spec, "frozen": True}, indent=1, ensure_ascii=False) + "\n")
    saved = load_placebo(path)
    if not saved.get("frozen"):
        raise ValueError(f"{path} is not frozen")
    keys = set(spec) - {"frozen_on", "note"}
    if any(saved.get(k) != spec[k] for k in keys):
        raise ValueError(f"rules differ from the frozen {path}: save them as v2, do not overwrite it")
    return saved


# --------------------------------------------------------------------------------------------
# Groups
# --------------------------------------------------------------------------------------------


def image_names(names, official, descriptions, min_count=5, min_ratio=3.0):
    """Set of (name, drawing) pairs that are image-triggered.

    ``names``: Series of sets (names per caption); ``official``: drawing per caption; ``descriptions``:
    Series drawing -> text. A pair is flagged if the name occurs (case-insensitive, word-bounded) in
    the description, or the drawing has >= ``min_count`` captions with it and its caption share
    there is >= ``min_ratio`` times its mean share in the other drawings. Unlike topical references,
    these names have no news timing, so concentration in one drawing is taken to come from the image.
    """
    official = pd.Series(np.asarray(official), index=names.index)
    sizes = official.value_counts()
    counts = collections.Counter((n, c) for s, c in zip(names, official) for n in s)
    by_name = collections.defaultdict(dict)
    for (n, c), k in counts.items():
        by_name[n][c] = k
    pairs = set()
    drawings = sizes.index
    for n, per in by_name.items():
        share = pd.Series(per, dtype=float).reindex(drawings, fill_value=0) / sizes
        rx = re.compile(r"(?<![\w])%s(?![\w])" % re.escape(n), re.I)
        for c in drawings:
            in_text = bool(rx.search(str(descriptions.get(c, ""))))
            elsewhere = share.drop(c).mean()
            concentrated = per.get(c, 0) >= min_count and share[c] >= min_ratio * elsewhere
            if in_text or concentrated:
                pairs.add((n, c))
    return pairs


def canon_names(data, canon, text_col="caption"):
    """Per caption: the set of canon names it uses (matched text, lower case, possessive dropped).

    Ambiguous patterns count only where ``tag_entry`` accepts the entry (context present)."""
    texts = world._texts(data, text_col)
    tags = tag_canon(data, canon, text_col)
    found = [set() for _ in range(len(texts))]
    for name, spec in canon.items():
        exclude = _rx(spec.get("exclude"))
        rx = _rx(list(spec.get("include", [])) + list(spec.get("ambiguous", [])))
        for i in np.flatnonzero(tags[name].to_numpy()):
            text = texts.iloc[i] if exclude is None else exclude.sub(" ", texts.iloc[i])
            found[i] |= {world._POSSESSIVE.sub("", m.group(0).lower()) for m in rx.finditer(text)}
    return pd.Series(found, index=texts.index), tags


def _split(names, official, pairs):
    """(any name, any image-triggered name) per caption."""
    any_name = names.map(bool).to_numpy()
    image = np.array([any((n, c) in pairs for n in s) for s, c in zip(names, official)])
    return any_name, image


def placebo_groups(data, spec, descriptions, text_col="caption"):
    """Add placebo columns to a ``polarization_checks.world_groups`` table.

    ``data``: the table returned by ``world_groups`` (needs ``plain``, ``official``, the caption text);
    ``spec``: the frozen placebo JSON; ``descriptions``: drawing (``official``) -> description.
    Adds ``canon``/``canon_free``/``canon_image``, ``auto``/``auto_free``/``auto_image``,
    ``contemporary``, ``near_named`` (set aside), ``plain_prime`` and keeps ``plain`` unchanged.
    Returns (table, info) with the per-caption names and image pairs.
    """
    from src.models import project_analysis as analysis
    out = data.copy()
    texts = world._texts(out, text_col)
    plain = out["plain"].to_numpy(bool)
    contemporary = plain & texts.str.contains(_rx(spec["contemporary"])).to_numpy()
    near = texts.str.contains(re.compile(r"(?<![\w])(?:%s)(?![\w])" % analysis.NEAR, re.I)).to_numpy()
    canon, canon_tags = canon_names(out, spec["canon"], text_col)
    auto = auto_names(out, spec["auto"]["tokens"], spec["auto"]["first_names"], text_col)
    # image-triggered names are judged among eligible plain captions only
    base = plain & ~contemporary & ~near
    canon_pairs = image_names(canon[base], out["official"][base], descriptions, **spec["image_rule"])
    auto_pairs = image_names(auto[base], out["official"][base], descriptions, **spec["image_rule"])
    named = plain & ~contemporary & (canon.map(bool).to_numpy() | auto.map(bool).to_numpy())
    eligible = named & ~near
    for name, names, pairs in [("canon", canon, canon_pairs), ("auto", auto, auto_pairs)]:
        any_name, image = _split(names, out["official"].to_numpy(), pairs)
        out[name] = eligible & any_name
        out[f"{name}_image"] = out[name] & image
        out[f"{name}_free"] = out[name] & ~image
    out["contemporary"] = contemporary
    out["near_named"] = named & near
    out["plain_prime"] = plain & ~contemporary & ~named
    return out, dict(canon_tags=canon_tags, canon_names=canon, auto_names=auto, canon_pairs=canon_pairs, auto_pairs=auto_pairs)


def with_baseline(data, baseline="plain_prime"):
    """Copy of ``data`` whose ``plain`` column is ``baseline`` (the estimators compare against ``plain``)."""
    return data.assign(plain=data[baseline].to_numpy(bool))


def group_counts(data, groups, baseline="plain", min_n=5):
    """Captions per drawing in ``baseline`` and each group, plus a last row: drawings with >= ``min_n``."""
    table = data.groupby("official")[[baseline, *groups]].sum().astype(int)
    table.loc[f"drawings >= {min_n}"] = (table >= min_n).sum()
    return table


def category(data, base=None, groups=("canon_free", "canon_image", "auto_free", "auto_image"),
             set_aside=("contemporary", "near_named")):
    """Disjoint caption category for the null model: ``base`` (default ``polarization_null._category``)
    plus the placebo groups (canon wins over auto) and the set-aside captions."""
    from src.models import polarization_null as pn
    cat = (base or pn._category)(data)
    for name in [*set_aside, *reversed(groups)]:
        if name in data:
            cat[data[name].to_numpy(bool)] = name
    return cat


def fit_null_model(data, **kwargs):
    """``polarization_null.fit_null_model`` with the placebo groups as their own empirical-Bayes cells.

    The null model shrinks each caption's true quality towards its (drawing, category) mean, but its
    categories are fixed (plain/free/image/controls). Placebo captions would otherwise be shrunk
    towards plain' captions, so ``_category`` is temporarily extended (``category``). ``data['plain']``
    must already be the baseline (plain'), so the vote-split curve is fitted on plain' only.
    """
    from unittest import mock
    from src.models import polarization_null as pn
    original = pn._category
    with mock.patch.object(pn, "_category", lambda d: category(d, base=original)):
        return pn.fit_null_model(data, **kwargs)


# --------------------------------------------------------------------------------------------
# Comparisons
# --------------------------------------------------------------------------------------------


def paired_difference(observed, a, b, outcome="polar_matched"):
    """Per drawing gap(a) - gap(b) over drawings where both are estimated (tidy ``observed`` input)."""
    o = observed.query("outcome == @outcome").pivot(index="official", columns="group", values="diff")
    both = o[[a, b]].dropna()
    return both[a] - both[b]


def length_adjusted(data, groups, degree=2, min_n=5):
    """Per drawing gap of the extreme-vote share after removing within-drawing quadratics in score
    and then in word count (as notebook §8.3). Needs ``n_words``. Tidy rows like ``polar_diffs``."""
    from src.models.polarization_checks import COUNTS, score_polar
    d = data[["official", "plain", "n_words", *groups]].copy()
    _, d["score"], d["polar"] = score_polar(data[COUNTS].to_numpy())
    d["polar_resid"] = world.residual_within(d, "polar", "score", degree=degree)
    d["polar_len"] = world.residual_within(d, "polar_resid", "n_words", degree=degree)
    rows = []
    for group in groups:
        diff = world.diff_vs_plain(d, group, value="polar_len")
        diff = diff.loc[diff.n_topical >= min_n, "diff"]
        rows.append(pd.DataFrame({"outcome": "polar_length", "group": group, "official": diff.index,
                                  "diff": diff.to_numpy(float)}))
    return pd.concat(rows, ignore_index=True)


def classify(topical, placebo, difference, ratio_low=1 / 3, ratio_high=2 / 3):
    """Pre-registered reading of the placebo (grid fixed before the first run).

    Each argument is (mean, low, high) of an equal-drawing mean with its 95% interval: the topical gap,
    the placebo gap (both vs plain') and the paired difference topical - placebo.
      * 'current events': placebo interval covers 0 or placebo <= ratio_low * topical, and the
        difference interval is above 0;
      * 'specific reference': placebo interval above 0, placebo >= ratio_high * topical and the
        difference interval covers 0;
      * 'partial': placebo interval above 0 (and placebo > ratio_low * topical), difference above 0;
      * 'specific reference (placebo larger)': placebo above 0, difference interval below 0;
      * 'inconclusive': otherwise (e.g. both intervals cover 0, or a placebo between the two ratios
        whose difference from topical is not resolved).
    """
    t, p, d = topical[0], placebo, difference
    p_zero = p[1] <= 0 <= p[2]
    p_pos, d_pos, d_zero = p[1] > 0, d[1] > 0, d[1] <= 0 <= d[2]
    if d_pos and (p_zero or p[0] <= ratio_low * t):
        return "current events"
    if d_pos and p_pos:
        return "partial"
    if p_pos and d[2] < 0:
        return "specific reference (placebo larger)"
    if p_pos and d_zero and p[0] >= ratio_high * t:
        return "specific reference"
    return "inconclusive"
