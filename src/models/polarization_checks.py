"""Chapter 3 check: is the polarization gap an artefact of rating and polarization sharing votes?

Each caption's rating counts are split at random into two disjoint halves. The rating used for
matching/adjustment comes from half A and the extreme-vote share from half B, so, if votes are independent draws, the noise of
the two is independent given the caption's true vote probabilities (given its observed counts the
halves are anti-coupled, which is why replicates are averaged). A 'same_half' reference takes both from half B: same number
of votes, but coupled noise, as in the full-data estimate.
"""

import numpy as np
import pandas as pd

from src.models import project_analysis as analysis

COUNTS = ["not_funny", "somewhat_funny", "funny"]
OUTCOMES = ["polar_matched", "polar_adjusted"]
# Controls (pop culture, brands) are split like topical captions: about half of them sit in the two
# drawings whose image calls their topic (dating apps on a date, Amazon by delivery drones).
GROUPS = ("topical", "free", "image", "control_free", "control_image")
# One column per topical kind: captions tagged with any topic of that kind (a caption may be in two).
KINDS = tuple(analysis.TOPICAL_KINDS)


def world_groups(df, variant="default"):
    """``analysis.world_tags`` for any lexicon variant, plus controls split into free / image-triggered.

    The default variant reproduces ``world_tags`` exactly; 'strict' keeps only unambiguous
    patterns, and the image-triggered flags are rebuilt from the strict topic shares. The columns
    named in ``KINDS`` flag captions tagged with any topic of that kind (kinds may overlap).
    """
    from src.models import world
    lexicon = world.load_lexicon(analysis.LEXICON)
    tags = world.tag_captions(df, lexicon, variant=variant)
    kinds = pd.Series({topic: spec["kind"] for topic, spec in lexicon.items()})
    windows = analysis.contest_windows(df)
    share = tags.groupby(df.official).mean().T[windows.index]
    flags = world.image_triggered(share, df.groupby("official").description.first(), analysis.IMAGE_CUES,
                                  min_ratio=3)
    pairs = {(t, c) for t in flags.index for c in flags.columns if flags.at[t, c]}
    in_image = pd.DataFrame({t: df.official.isin([c for u, c in pairs if u == t]) for t in tags}, index=df.index)
    topical = kinds.index[kinds.isin(analysis.TOPICAL_KINDS)]
    other = kinds.index.difference(topical)
    out = df.copy()
    out["topical"] = tags[topical].any(axis=1)
    out["image"] = (tags[topical] & in_image[topical]).any(axis=1)
    out["free"] = out.topical & ~out.image
    out["control"] = tags[other].any(axis=1) & ~out.topical
    out["control_image"] = out.control & (tags[other] & in_image[other]).any(axis=1)
    out["control_free"] = out.control & ~out.control_image
    out["plain"] = ~tags.any(axis=1)
    for kind in KINDS:
        out[kind] = tags[kinds.index[kinds == kind]].any(axis=1)
    return out, dict(lexicon=lexicon, tags=tags, kinds=kinds, windows=windows, share=share,
                     image_pairs=pairs, in_image=in_image, official=df.official)


def score_polar(counts):
    """Votes, mean rating (1/2/3) and extreme-vote share of an (N x 3) count array."""
    counts = np.asarray(counts)
    votes = counts.sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return votes, counts @ np.array([1, 2, 3]) / votes, (counts[:, 0] + counts[:, 2]) / votes


def _count_frame(counts, index):
    """Counts with recomputed votes, mean rating and extreme-vote share."""
    out = pd.DataFrame(counts, index=index, columns=COUNTS)
    out["votes"], out["score"], out["polar"] = score_polar(counts)
    return out


def split_counts(df, rng, frac=0.5):
    """Split each caption's votes into two disjoint halves, sampling without replacement.

    Half A has round(frac * votes) votes (halves rounded up). Sequential hypergeometric draws per
    category give an exact multivariate hypergeometric split, vectorized over captions.
    Returns (A, B) frames.
    """
    counts = df[COUNTS].to_numpy(dtype=np.int64)
    votes = counts.sum(axis=1)
    left = np.floor(frac * votes + 0.5).astype(np.int64)
    rest = votes.copy()
    a = np.zeros_like(counts)
    for j in range(len(COUNTS) - 1):
        rest -= counts[:, j]
        a[:, j] = rng.hypergeometric(counts[:, j], rest, left)
        left -= a[:, j]
    a[:, -1] = left
    return _count_frame(a, df.index), _count_frame(counts - a, df.index)


def polar_diffs(d, score, polar, groups=GROUPS, min_n=5, outcomes=OUTCOMES):
    """Per drawing (group - plain) for each outcome, with explicit score and polar.

    Same estimators as ``analysis.world_scores`` (which reproduces this for its four groups):
    'z' (needs ``d.z``), 'polar_matched' (``_matched_polarization``, score-quantile bins) and
    'polar_adjusted' (within-drawing quadratic residual on score). Works for any boolean group column.
    Returns tidy rows (outcome, group, official, diff); drawings with < ``min_n`` group captions are dropped.
    """
    from src.models import world
    cols = ["official", "plain", *groups] + (["z"] if "z" in outcomes else [])
    frame = d[cols].assign(score=np.asarray(score, float), polar=np.asarray(polar, float))
    if "polar_adjusted" in outcomes:
        frame["polar_adjusted"] = world.residual_within(frame, "polar", "score", degree=2)
    rows = []
    for group in groups:
        for outcome in outcomes:
            if outcome == "polar_matched":
                values = analysis._matched_polarization(frame, group, min_n)
            else:
                diff = world.diff_vs_plain(frame, group, value=outcome)
                values = diff.loc[diff.n_topical >= min_n, "diff"]
            rows.append(pd.DataFrame({"outcome": outcome, "group": group,
                                      "official": values.index, "diff": values.to_numpy(float)}))
    return pd.concat(rows, ignore_index=True)


def observed_diffs(data, groups=GROUPS, min_n=5, outcomes=("z", *OUTCOMES)):
    """Full-data per-drawing differences (``world_scores`` for any groups)."""
    _, score, polar = score_polar(data[COUNTS].to_numpy())
    return polar_diffs(data, score, polar, groups, min_n, outcomes)


def split_vote_check(data, groups=GROUPS, n_rep=200, seed=0, min_n=5, frac=0.5):
    """Replicated split-vote estimates: 'split' (score from A, polar from B) and 'same_half' (both B).

    Replicate r uses the r-th child of ``SeedSequence(seed)``, so it does not depend on ``n_rep``.
    Returns tidy rows (rep, mode, outcome, group, official, diff); ``attrs['observed']`` holds the
    full-data estimates.
    """
    frames = []
    for rep, child in enumerate(np.random.SeedSequence(seed).spawn(n_rep)):
        a, b = split_counts(data, np.random.default_rng(child), frac)
        for mode, score in [("split", a.score), ("same_half", b.score)]:
            frames.append(polar_diffs(data, score, b.polar, groups, min_n).assign(rep=rep, mode=mode))
    out = pd.concat(frames, ignore_index=True)[["rep", "mode", "outcome", "group", "official", "diff"]]
    out.attrs["observed"] = observed_diffs(data, groups, min_n, OUTCOMES)
    out.attrs.update(n_rep=n_rep, seed=seed, frac=frac)
    return out


def summarize_checks(checks, observed=None):
    """Per mode/outcome/group: replicate mean of the equal-drawing mean diff, its 2.5-97.5 percentiles,
    drawings above plain (median, min, max over replicates) and the full-data value.

    ``observed`` is a ``world_scores``-style frame (group, outcome, official, diff); defaults to
    ``checks.attrs['observed']``.
    """
    observed = checks.attrs.get("observed") if observed is None else observed
    keys = ["mode", "outcome", "group"]
    per_rep = checks.groupby(keys + ["rep"])["diff"].agg(mean="mean", above=lambda v: int((v > 0).sum()),
                                                         drawings="size")
    g = per_rep.groupby(keys)
    out = pd.DataFrame({"drawings": g.drawings.median(), "mean": g["mean"].mean(),
                        "low": g["mean"].quantile(.025), "high": g["mean"].quantile(.975),
                        "above_median": g.above.median(), "above_min": g.above.min(),
                        "above_max": g.above.max()})
    if observed is not None:
        full = observed.groupby(["outcome", "group"])["diff"].agg(observed="mean",
                                                                  observed_above=lambda v: int((v > 0).sum()))
        out = out.join(full, on=["outcome", "group"])
    order = {k: i for i, k in enumerate(["split", "same_half", *OUTCOMES, *GROUPS, "control"])}
    return out.sort_index(key=lambda idx: idx.map(lambda v: order.get(v, len(order))))
