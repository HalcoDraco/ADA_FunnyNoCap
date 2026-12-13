"""Chapter 3 extension: caption term bursts and topic candidates (caption text only).

Everything here is outcome-blind: it reads caption text, contest numbers and dates, never
votes, ratings or finalists (``load_captions`` drops those columns as soon as the table is
read). See docs/ch3_extension_design.md, section "Topics".

- ``term_matrix``: binary caption x term matrix of unigrams and bigrams (``world.tokenize``;
  stop words removed, bigrams of two non-stop words).
- ``bursts``: terms over-used in one period (epoch or quarter) vs the rest of the archive,
  by Monroe log-odds with an informative Dirichlet prior (``world.log_odds``), with guards
  against single-drawing artefacts (enough captions, enough contests, no dominant contest).
- ``coverage``: share of captions per lexicon topic in each epoch.
- ``tag_dated`` / ``candidate_counts``: the candidate lexicon (v1 format plus ``active``
  ranges and ``dated_include`` patterns) applied with its date gates.
"""

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer

from src.models import world

TEXT_COLS = ["caption_id", "cartoon", "official", "caption", "epoch", "submission_end", "date_quality"]
# sklearn's list holds some content words that can carry news ("zoom call", "fire", "bill"): kept.
CONTENT = {"call", "fire", "bill", "system", "interest", "mill", "detail", "front", "back", "side", "top", "bottom",
           "empty", "full", "cry", "show", "move", "part", "name", "thick", "thin", "found", "find", "fill", "con"}
STOP = (set(ENGLISH_STOP_WORDS) - CONTENT) | {"i'm", "it's", "don't", "can't", "you're", "that's", "i'll", "i've", "let's",
                                  "didn't", "doesn't", "isn't", "won't", "we're", "they're", "he's", "she's",
                                  "what's", "there's", "i'd", "you've", "we'll", "you'll", "wasn't", "aren't"}
MIN_CAPTIONS = 30      # a burst term is used by at least this many captions of the period
MIN_CONTESTS = 4       # ... in at least this many contests with >= MIN_HITS captions each
MIN_HITS = 2
MAX_TOP_SHARE = 0.40   # ... and no contest holds more than this share of the period's hits
ALPHA0 = 1000          # total pseudo-counts of the informative Dirichlet prior


# ------------------------------------------------------------------------------------------
# data
# ------------------------------------------------------------------------------------------

def load_captions(contests=None):
    """Caption text of every usable contest, with epoch, date and quarter (no outcome column)."""
    from src.models import ch3x_contests
    df = ch3x_contests.load_all(contests)[TEXT_COLS].copy()  # outcome columns dropped here
    df["quarter"] = quarter_of(df["submission_end"])
    return df


def quarter_of(dates):
    """Calendar quarter label ("2019Q1") of each date."""
    return pd.to_datetime(pd.Series(dates)).dt.to_period("Q").astype(str).to_numpy()


# ------------------------------------------------------------------------------------------
# terms
# ------------------------------------------------------------------------------------------

def caption_terms(text):
    """Unique unigrams and bigrams of one caption (stop words out; bigrams of two content words)."""
    words = world.tokenize(text)
    keep = [w not in STOP for w in words]
    uni = {w for w, k in zip(words, keep) if k}
    bi = {f"{a} {b}" for (a, ka), (b, kb) in zip(zip(words, keep), zip(words[1:], keep[1:])) if ka and kb}
    return list(uni | bi)


def term_matrix(texts, min_df=10):
    """Binary sparse matrix (captions x terms) and the term list; terms in < ``min_df`` captions dropped."""
    vec = CountVectorizer(analyzer=caption_terms, binary=True, min_df=min_df, dtype=np.int32)
    X = vec.fit_transform(pd.Series(texts).astype(str))
    return X.tocsr(), np.asarray(vec.get_feature_names_out())


def group_counts(X, groups):
    """Captions using each term per group: DataFrame (groups x terms) of counts, from a binary matrix."""
    groups = pd.Series(np.asarray(groups))
    codes, labels = pd.factorize(groups, sort=True)
    G = sparse.csr_matrix((np.ones(len(codes)), (codes, np.arange(len(codes)))), shape=(len(labels), len(codes)))
    return sparse.csr_matrix(G @ X), np.asarray(labels)


# ------------------------------------------------------------------------------------------
# bursts
# ------------------------------------------------------------------------------------------

def bursts(X, terms, period, contest, min_captions=MIN_CAPTIONS, min_contests=MIN_CONTESTS, min_hits=MIN_HITS,
           max_top_share=MAX_TOP_SHARE, alpha0=ALPHA0, top=None):
    """Bursty terms of each period vs the rest of the archive.

    ``X`` binary captions x terms, ``period`` (epoch or quarter) and ``contest`` per caption.
    Log-odds z (Monroe et al. 2008) of the period's caption counts vs all other captions, prior
    = pooled counts scaled to ``alpha0``. A term is kept if z > 0, n_captions >= min_captions,
    at least ``min_contests`` contests of the period have >= ``min_hits`` captions with it, and
    the top contest holds <= ``max_top_share`` of the period's hits. ``top`` keeps the best
    terms per period. Columns: period, term, n_captions, n_rest, n_contests, top_contest,
    top_share, share (% of the period's captions), z.
    """
    period, contest = np.asarray(period), np.asarray(contest)
    total = np.asarray(X.sum(axis=0)).ravel().astype(float)
    prior = pd.Series(alpha0 * total / total.sum(), index=terms)
    rows = []
    for p in pd.unique(period):
        inside = period == p
        Xp = X[inside]
        counts = np.asarray(Xp.sum(axis=0)).ravel()
        cand = np.flatnonzero(counts >= min_captions)
        if not len(cand):
            continue
        lo = world.log_odds(pd.Series(counts, index=terms), pd.Series(total - counts, index=terms), prior)
        lo = lo.loc[terms[cand]]
        lo = lo[lo["z"] > 0]
        if lo.empty:
            continue
        idx = pd.Index(terms).get_indexer(lo.index)
        C, labels = group_counts(Xp[:, idx], contest[inside])
        C = C.toarray()
        n_contests = (C >= min_hits).sum(axis=0)
        top_i = C.argmax(axis=0)
        top_share = C.max(axis=0) / np.maximum(C.sum(axis=0), 1)
        out = pd.DataFrame({"period": p, "term": lo.index, "n_captions": lo["n_a"].to_numpy(),
                            "n_rest": lo["n_b"].to_numpy(), "n_contests": n_contests,
                            "top_contest": labels[top_i], "top_share": top_share.round(3),
                            "share": (100 * lo["n_a"].to_numpy() / inside.sum()).round(3),
                            "z": lo["z"].round(2).to_numpy()})
        out = out[(out.n_contests >= min_contests) & (out.top_share <= max_top_share)]
        out = out.sort_values("z", ascending=False)
        rows.append(out.head(top) if top else out)
    cols = ["period", "term", "n_captions", "n_rest", "n_contests", "top_contest", "top_share", "share", "z"]
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=cols)


# ------------------------------------------------------------------------------------------
# lexicon coverage and dated tagging
# ------------------------------------------------------------------------------------------

def coverage(df, lexicon, group_col="epoch", variant="default", tags=None):
    """Share of captions (%) per lexicon topic in each group, plus ``any`` and the group size."""
    tags = world.tag_captions(df, lexicon, variant) if tags is None else tags
    tags = tags.assign(any=tags.any(axis=1))
    share = 100 * tags.astype(float).groupby(df[group_col].to_numpy()).mean()
    share.insert(0, "n_captions", df.groupby(group_col).size())
    return share.round(3)


def _in_ranges(dates, ranges):
    """Boolean array: date falls in one of the [start, end] ranges (None = open end)."""
    dates = pd.to_datetime(pd.Series(dates)).to_numpy()
    hit = np.zeros(len(dates), dtype=bool)
    for start, end in ranges or []:
        lo = pd.Timestamp(start or "1900-01-01").to_datetime64()
        hi = pd.Timestamp(end or "2100-01-01").to_datetime64()
        hit |= (dates >= lo) & (dates <= hi)
    return hit


def tag_dated(df, lexicon, variant="default", date_col="submission_end", text_col="caption"):
    """``world.tag_captions`` plus each topic's ``dated_include`` patterns.

    ``dated_include`` = list of [pattern, start, end]: the pattern counts as an include only
    for captions whose contest deadline is in [start, end] (e.g. "the president" for Trump
    only before 2021-01-20). Returns a boolean DataFrame (captions x topics).
    """
    tags = world.tag_captions(df, lexicon, variant, text_col=text_col)
    texts = world._texts(df, text_col)
    for topic, spec in lexicon.items():
        if isinstance(spec, dict) and spec.get("dated_include"):
            exclude = world._rx(spec.get("exclude"))
            t = texts.str.replace(exclude, " ", regex=True) if exclude is not None else texts
            for pattern, start, end in spec["dated_include"]:
                hit = t.str.contains(world._rx([pattern])).to_numpy() & _in_ranges(df[date_col], [[start, end]])
                tags[topic] = tags[topic].to_numpy() | hit
    return tags


def in_window(df, lexicon, tags, date_col="submission_end"):
    """Split topic matches into in-window (contest deadline inside a topic's ``active`` ranges) and out."""
    inside = pd.DataFrame({t: tags[t].to_numpy() & _in_ranges(df[date_col], lexicon[t].get("active"))
                           for t in tags.columns}, index=tags.index)
    return inside, tags & ~inside


def candidate_counts(df, lexicon, tags, contest_col="official"):
    """Per topic: captions and contests matched in window, out of window and in total."""
    inside, outside = in_window(df, lexicon, tags)
    rows = []
    for t in tags.columns:
        spec = lexicon[t]
        rows.append(dict(topic=t, kind=spec.get("kind"), source=spec.get("source"),
                         n_captions=int(inside[t].sum()), n_contests=int(df.loc[inside[t].to_numpy(), contest_col].nunique()),
                         n_out_of_window=int(outside[t].sum()), n_all=int(tags[t].sum()),
                         n_contests_all=int(df.loc[tags[t].to_numpy(), contest_col].nunique())))
    return pd.DataFrame(rows)


def examples(df, mask, spec, n=5, seed=2026, text_col="caption"):
    """``n`` random matched captions with contest number and the matched text."""
    rows = df[np.asarray(mask, dtype=bool)]
    rows = rows.sample(min(n, len(rows)), random_state=seed)
    patterns = (spec.get("include") or []) + (spec.get("ambiguous") or [])
    patterns += [p for p, _, _ in spec.get("dated_include") or []]
    matched = world.matched_text(rows[text_col], {"include": patterns, "exclude": spec.get("exclude")})
    matched = matched.to_numpy() if isinstance(matched, pd.Series) else [""] * len(rows)
    return pd.DataFrame({"official": rows["official"].to_numpy(), "matched": matched,
                         "caption": rows[text_col].str.slice(0, 140).to_numpy()})
