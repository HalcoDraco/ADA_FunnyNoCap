"""Chapter 3: references to the outside world in captions.

"Section" numbers in comments refer to ``notebooks/topic_lexicon.ipynb``, which built the lexicon.

Part 1 (discovery) finds the terms captions talk about from the text alone: capitalized
names, words distinctive of one cartoon (log-odds with an informative Dirichlet prior,
Monroe et al. 2008) and the share of captions using a term in each cartoon. Scores are
not used here, so the term list can be frozen before looking at funniness.
Part 2 (lexicon and tagging) holds the topic lexicon (JSON in ``data/lexicon``), the caption
tagger, the crossing with Wikipedia, the lexicon changes and freeze guard, validation helpers and
within-cartoon score comparisons.
"""

import collections
import copy
import json
import os
import re
import unicodedata

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

_WORD = re.compile(r"[a-z][a-z'\-]*[a-z]")
_CAP_WORD = re.compile(r"[A-Za-z][A-Za-z'\-\.]*")
_SENTENCE = re.compile(r"(?:[.!?:;]+|[\"“”]|\.\.\.|…|--|—)\s*")
_POSSESSIVE = re.compile(r"'s$")
_KEEP_S = {"it's", "he's", "she's", "that's", "there's", "what's", "let's", "who's", "here's", "where's"}

# Capitalized words that are not names: pronouns, contractions, function words, greetings.
STARTERS = set(ENGLISH_STOP_WORDS) | {
    "i", "i'm", "i'll", "i've", "i'd", "it's", "you're", "he's", "she's", "we're", "they're",
    "that's", "there's", "what's", "let's", "don't", "can't", "won't", "didn't", "isn't",
    "doesn't", "you'll", "we'll", "oh", "ok", "okay", "yes", "yeah", "hey", "hi", "hello", "well",
    "just", "like", "maybe", "please", "sir", "mr", "mrs", "ms", "dr", "miss", "honey", "dear",
    "darling", "sweetheart", "wow", "look", "let", "tell", "said", "now", "good", "great", "really",
}

# ============================================================================================
# Part 1: discovery (text only)
# ============================================================================================


def _clean(text):
    return unicodedata.normalize("NFKC", str(text)).replace("’", "'").replace("‘", "'")


def tokenize(text):
    """Lower-case word tokens of 2+ letters; possessive 's is dropped (Trump's -> trump)."""
    words = _WORD.findall(_clean(text).lower())
    return [w if w in _KEEP_S else _POSSESSIVE.sub("", w) for w in words]


def doc_counts(captions):
    """Number of captions that contain each token (each caption counted once)."""
    counts = collections.Counter()
    for text in captions:
        counts.update(set(tokenize(text)))
    return pd.Series(counts, dtype=int).sort_values(ascending=False)


def _mid_sentence_caps(text):
    """Capitalized words that are not the first word of a sentence and not in STARTERS."""
    found = set()
    for sentence in _SENTENCE.split(_clean(text)):
        words = [w.strip(".'-") for w in _CAP_WORD.findall(sentence)]
        for w in words[1:]:
            w = _POSSESSIVE.sub("", w)
            if len(w) > 1 and w[0].isupper() and not w.isupper() and w.lower() not in STARTERS:
                found.add(w)
    return found


def capitalized_tokens(captions, groups=None):
    """Mid-sentence capitalized words: captions using each (n) and cartoons where it appears.

    A word is kept if it starts with a capital letter, is not the first word of a sentence,
    is not all caps and is not a common starter word (STARTERS). ``groups`` (e.g. the cartoon
    of each caption) gives ``n_cartoons``, the number of groups with at least one use.
    """
    groups = np.zeros(len(captions)) if groups is None else np.asarray(groups)
    n, where = collections.Counter(), collections.defaultdict(set)
    for text, g in zip(captions, groups):
        for w in _mid_sentence_caps(text):
            n[w] += 1
            where[w].add(g)
    out = pd.DataFrame({"token": list(n), "n": list(n.values())})
    out["n_cartoons"] = out["token"].map(lambda w: len(where[w]))
    return out.sort_values("n", ascending=False).reset_index(drop=True)


def log_odds(counts_a, counts_b, prior):
    """Log-odds ratio of each word in corpus a vs b with an informative Dirichlet prior.

    ``prior`` holds the pseudo-counts alpha_w (Series indexed by word, e.g. a scaled pooled
    count). Returns n_a, n_b, delta (log-odds difference) and z = delta / sd (Monroe et al.).
    """
    a, b = pd.Series(counts_a, dtype=float), pd.Series(counts_b, dtype=float)
    vocab = a.index.union(b.index)
    a, b = a.reindex(vocab, fill_value=0), b.reindex(vocab, fill_value=0)
    alpha = pd.Series(prior, dtype=float).reindex(vocab, fill_value=0)
    alpha0, n_a, n_b = alpha.sum(), a.sum(), b.sum()
    delta = (np.log((a + alpha) / (n_a + alpha0 - a - alpha))
             - np.log((b + alpha) / (n_b + alpha0 - b - alpha)))
    sd = np.sqrt(1 / (a + alpha) + 1 / (b + alpha))
    out = pd.DataFrame({"n_a": a.astype(int), "n_b": b.astype(int), "delta": delta, "z": delta / sd})
    return out.rename_axis("word").sort_values("z", ascending=False)


def distinctive_words(df, group_col="cartoon", min_count=10, alpha0=1000, text_col="caption"):
    """Words of each group vs all other groups, by log-odds z-score.

    Counts are caption frequencies. The prior is the pooled count over all groups, scaled to
    total ``alpha0`` pseudo-counts. Words used in fewer than ``min_count`` captions of the
    group are dropped. One row per (group, word), sorted by z within group.
    """
    per_group = {g: doc_counts(d[text_col]) for g, d in df.groupby(group_col)}
    total = pd.concat(per_group.values(), axis=1).fillna(0).sum(axis=1)
    prior = alpha0 * total / total.sum()
    rows = []
    for g, counts in per_group.items():
        rest = total.sub(counts, fill_value=0)
        lo = log_odds(counts, rest, prior)
        lo = lo[lo["n_a"] >= min_count].reset_index()
        lo["share"] = lo["n_a"] / (df[group_col] == g).sum()
        rows.append(lo.assign(**{group_col: g}))
    out = pd.concat(rows, ignore_index=True)
    return out[[group_col, "word", "n_a", "n_b", "share", "delta", "z"]]


def term_shares(df, terms, group_col="cartoon", text_col="caption"):
    """Share of captions of each group that contain each term (word-bounded, case-insensitive).

    ``terms`` is a list of plain words, or a dict {label: regex} for variants (e.g. #metoo).
    """
    if not isinstance(terms, dict):
        terms = {t: re.escape(t) for t in terms}
    text = df[text_col].map(_clean)
    cols = {}
    for label, pattern in terms.items():
        rx = re.compile(r"(?<![\w])(?:%s)(?![\w])" % pattern, re.I)
        cols[label] = text.str.contains(rx)
    hits = pd.DataFrame(cols)
    return hits.astype(float).groupby(df[group_col].to_numpy()).mean().T


def keyword_in_context(captions, pattern, n=5, seed=0):
    """Random sample of ``n`` captions matching the regex ``pattern`` (case-insensitive)."""
    captions = pd.Series(captions)
    hits = captions[captions.str.contains(pattern, case=False, regex=True)]
    return hits.sample(min(n, len(hits)), random_state=seed).tolist()


# Salient terms of the captions (section 3), with variants, and their hand-assigned type:
# image (the picture calls it), news (an event or figure of Oct 2018-Apr 2019), culture (brands, classics).
SALIENT_TERMS = {
    # image
    "armor": r"armou?r", "reaper/death": r"reaper|death", "leaves": r"leaves", "drone": r"drones?",
    "rapunzel": r"rapunzel", "mice": r"mice|mouse", "sheep": r"sheep", "pancakes": r"pancakes?",
    "beethoven": r"beethoven", "golf": r"golf", "yeti": r"yeti", "shredder": r"shredd?(?:er|ing|ed)?",
    "train": r"trains?", "weight": r"weight", "snake": r"snakes?", "island": r"islands?",
    "mosquito": r"mosquito(?:e?s)?", "soup": r"soup", "earth": r"earth", "cowboy": r"cowboy",
    "dogs": r"dogs?", "blender": r"blender",
    # news
    "trump": r"trump|donald", "mueller": r"mueller|muller", "russia": r"russian?s?|putin|collusion",
    "tax returns": r"tax returns?", "wall": r"border wall|build (?:a|the|that) wall",
    "shutdown": r"shut ?down", "climate change": r"climate change|global warming",
    "brexit": r"brexit", "kondo": r"kondo|spark(?:s)? joy", "polar vortex": r"polar vortex",
    "metoo": r"#?me ?too movement|#me ?too|metoo", "banksy": r"banksy",
    # culture
    "amazon": r"amazon", "uber/lyft": r"uber|lyft", "tinder": r"tinder", "alexa": r"alexa",
    "keto": r"keto", "bo peep": r"bo[- ]?peep", "bloody mary": r"bloody mar(?:y|ies)",
    "game of thrones": r"game of thrones",
}
# the first 22 terms are image words, the next 12 news, the last 8 culture
TERM_TYPE = {t: "image" if i < 22 else "news" if i < 34 else "culture" for i, t in enumerate(SALIENT_TERMS)}


def term_table(hits, groups, shares, types):
    """One row per term: captions, cartoons using it, peak cartoon and peak share (%), type."""
    terms = list(hits.columns)
    return pd.DataFrame({
        "term": terms,
        "n": hits.sum().to_numpy(),
        "n_cartoons": (hits.groupby(np.asarray(groups)).sum() > 0).sum().to_numpy(),
        "peak_official": shares.loc[terms].idxmax(axis=1).to_numpy(),
        "peak_share_%": (100 * shares.loc[terms].max(axis=1)).round(2).to_numpy(),
        "type": [types[t] for t in terms],
    })


def window_of(day, windows):
    """Official number of the submission window (rows: official, sub_start, submission_end) holding ``day``."""
    inside = windows[(windows["sub_start"] <= day) & (windows["submission_end"] >= day)]
    return inside["official"].iloc[0] if len(inside) else np.nan


def window_mean(series, windows):
    """Mean daily value of a time series in each submission window, indexed by official."""
    return pd.Series({r.official: series.loc[r.sub_start:r.submission_end].mean() for r in windows.itertuples()})


# ============================================================================================
# Part 2: lexicon and tagging
# ============================================================================================

# A lexicon is a dict {topic: spec}. A spec is either one regex string, or a dict with lists of
# regexes (all case-insensitive and word-bounded):
#   include    match on their own;
#   ambiguous  match only if a ``context`` pattern is also in the caption;
#   exclude    removed from the text before matching (e.g. "donald duck", "wall street");
#   broad      extra patterns used only by the "broad" variant.
# Variants: "strict" = include only; "default" = include + (ambiguous and context);
# "broad" = default + broad. Other keys (kind, wiki, image_cues, note, ...) are metadata.

VARIANTS = ("strict", "default", "broad")


def _rx(patterns):
    """One compiled, case-insensitive, word-bounded regex for a list of patterns (None if empty)."""
    if isinstance(patterns, str):
        patterns = [patterns]
    if not patterns:
        return None
    return re.compile(r"(?<![\w])(?:%s)(?![\w])" % "|".join(f"(?:{p})" for p in patterns), re.I)


def _texts(data, text_col="caption"):
    """Caption texts of a DataFrame (``text_col``), a Series or a list, cleaned as in Part 1."""
    if isinstance(data, pd.DataFrame):
        data = data[text_col]
    return pd.Series(data).map(_clean)


def tag_topic(texts, spec, variant="default"):
    """Boolean Series: which cleaned texts match one topic spec (see the lexicon format above)."""
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {VARIANTS}")
    if isinstance(spec, str):
        spec = {"include": [spec]}
    exclude = _rx(spec.get("exclude"))
    if exclude is not None:
        texts = texts.str.replace(exclude, " ", regex=True)
    hit = pd.Series(False, index=texts.index)
    include = _rx(spec.get("include"))
    if include is not None:
        hit |= texts.str.contains(include)
    if variant == "strict":
        return hit
    ambiguous, context = _rx(spec.get("ambiguous")), _rx(spec.get("context"))
    if ambiguous is not None and context is not None:
        hit |= texts.str.contains(ambiguous) & texts.str.contains(context)
    broad = _rx(spec.get("broad"))
    if variant == "broad" and broad is not None:
        hit |= texts.str.contains(broad)
    return hit


def tag_captions(data, lexicon, variant="default", text_col="caption"):
    """Boolean DataFrame (one row per caption, one column per topic) of lexicon matches."""
    texts = _texts(data, text_col)
    return pd.DataFrame({topic: tag_topic(texts, spec, variant) for topic, spec in lexicon.items()},
                        index=texts.index)


def self_context(texts, spec):
    """Ambiguous matches that satisfy the context on their own (a rule bug): sorted list of strings."""
    if isinstance(spec, str):
        return []
    ambiguous, context = _rx(spec.get("ambiguous")), _rx(spec.get("context"))
    if ambiguous is None or context is None:
        return []
    found = set()
    for text in _texts(texts):
        found.update(m.group(0).lower() for m in ambiguous.finditer(text))
    return sorted(w for w in found if context.search(w))


def matched_text(texts, spec):
    """The first substring that made each text match ``include``/``ambiguous`` ('' if none)."""
    spec = {"include": [spec]} if isinstance(spec, str) else spec
    rx = _rx((spec.get("include") or []) + (spec.get("ambiguous") or []))
    exclude = _rx(spec.get("exclude"))
    texts = _texts(texts)
    if exclude is not None:
        texts = texts.str.replace(exclude, " ", regex=True)
    return texts.map(lambda t: (m.group(0).lower() if (m := rx.search(t)) else "")) if rx else ""


def sample_matches(df, mask, spec, n=3, seed=0, text_col="caption"):
    """``n`` random captions of ``mask`` with their cartoon and the text that matched ``spec``."""
    rows = df[np.asarray(mask, dtype=bool)]
    rows = rows.sample(min(n, len(rows)), random_state=seed)
    return pd.DataFrame({"official": rows["official"], "matched": matched_text(rows[text_col], spec).to_numpy(),
                         "caption": rows[text_col].str.slice(0, 110)})


def article_crossing(candidates, hits, groups):
    """Per Wikipedia candidate: captions and cartoons matching its seed, and the cartoon with most matches."""
    per_group = hits.groupby(np.asarray(groups)).sum()
    cross = candidates.set_index("article")[["kind", "peak_day", "peak_views"]].copy()
    cross["n_captions"] = hits.sum()
    cross["n_cartoons"] = (per_group > 0).sum()
    cross["caption_peak"] = per_group.idxmax().where(cross["n_captions"] > 0)
    return cross


def crossing_groups(cross, terms, term_to_article, min_captions=5):
    """Items in three groups: 'in both' (article seed in >= min_captions captions), 'Wikipedia only',
    and 'captions only' (non-image caption terms without an article)."""
    rows = []
    for article, r in cross.iterrows():
        rows.append(dict(item=article, group="in both" if r.n_captions >= min_captions else "Wikipedia only",
                         kind=r.kind, n_captions=r.n_captions, caption_peak=r.caption_peak))
    for _, r in terms[terms["type"] != "image"].iterrows():
        if r.term not in term_to_article:
            rows.append(dict(item=r.term, group="captions only", kind=r.type, n_captions=r.n,
                             caption_peak=r.peak_official))
    return pd.DataFrame(rows).sort_values(["group", "n_captions"], ascending=[True, False], ignore_index=True)


def timing_table(cross, share, windows, min_captions=10):
    """For articles with >= min_captions captions: window of the Wikipedia peak day and the rank of
    that window among cartoons by caption share (1 = news week is also the top caption week)."""
    out = cross[cross["n_captions"] >= min_captions][["peak_day", "n_captions", "caption_peak"]].copy()
    out["wiki_window"] = [window_of(d, windows) for d in out["peak_day"]]
    out["rank_of_wiki_window"] = [share[a].rank(ascending=False, method="min").get(w, np.nan)
                                  for a, w in zip(out.index, out["wiki_window"])]
    return out


def expansion_candidates(df, lexicon, tags, n=4, group_col="official"):
    """Top ``n`` co-occurring words per topic that are not stop words and not in the topic's patterns."""
    rows = []
    for topic, spec in lexicon.items():
        own = " ".join(p for k in ["include", "ambiguous", "context", "exclude"] for p in spec.get(k, []))
        co = cooccurring_words(df, tags[topic], group_col=group_col, min_count=3)
        co = co[[w not in ENGLISH_STOP_WORDS and w not in own for w in co.index]]
        for word, r in co.head(n).iterrows():
            rows.append(dict(topic=topic, word=word, n_with_topic=r.n_a, z=round(r.z, 1)))
    return pd.DataFrame(rows)


# Hand decisions on the co-occurrence candidates (section 5.3). Words not listed: "reject: generic word".
COOCCURRENCE_DECISIONS = {
    ("shutdown", "closed"): "reject: generic (closed shops, closed yard)",
    ("border_wall", "building"): "covered: context build\\w*",
    ("border_wall", "mexican"): "covered: context mexic\\w*", ("border_wall", "mexico"): "covered: context mexic\\w*",
    ("border_wall", "domain"): "reject: 'eminent domain' in the train cartoon, rarely the wall",
    ("us_elections", "box"): "covered: ballot box", ("us_elections", "voted"): "covered: vot… with context",
    ("us_elections", "disappear"): "reject: magician word (image)", ("us_elections", "trick"): "reject: magician word (image)",
    ("kavanaugh", "confirmation"): "reject: also Barr's confirmation (Jan 2019)",
    ("kondo", "sparks"): "covered: spark(s) joy",
    ("banksy", "trick"): "reject: magician word (image)", ("banksy", "turn"): "reject: magician word (image)",
    ("trump", "tower"): "covered: 'trump' matches 'Trump Tower'",
    ("trump", "returns"): "covered: topic trump_taxes", ("trump", "return"): "covered: topic trump_taxes",
    ("trump", "disappear"): "reject: magician word (image)",
    ("mueller_russia", "meeting"): "ACCEPT include: interpreter's/translator's notes, Helsinki (Trump–Putin notes, news of Jan 13, 2019)",
    ("mueller_russia", "disappear"): "reject: magician word (image)", ("mueller_russia", "presto"): "reject: magician word (image)",
    ("mueller_russia", "trick"): "reject: magician word (image)",
    ("trump_taxes", "disappear"): "reject: magician word (image)", ("trump_taxes", "magician"): "reject: image word",
    ("trump_taxes", "reveals"): "reject: magician word (image)",
    ("fake_news_media", "watching"): "reject: TV in the sheep cartoon", ("fake_news_media", "warming"): "reject: other topic (climate)",
    ("fake_news_media", "global"): "reject: other topic (climate)", ("fake_news_media", "flat"): "reject: flat Earth, image (#654)",
    ("climate", "opponent"): "reject: Earth-debate image", ("climate", "rock"): "reject: Earth-debate image",
    ("climate", "mountain"): "reject: Earth-debate image", ("climate", "debate"): "reject: Earth-debate image",
    ("metoo", "assistant"): "reject: the magician's assistant (image)", ("metoo", "harvey"): "covered: weinstein",
    ("metoo", "sexually"): "covered: sexual(ly) harass/assault",
    ("dating_apps", "looked"): "ACCEPT broad: 'your profile', 'profile picture' (you looked different on your profile)",
    ("dating_apps", "armor"): "reject: date-cartoon image", ("dating_apps", "knight"): "reject: date-cartoon image",
    ("dating_apps", "shining"): "reject: date-cartoon image",
    ("amazon", "ordered"): "ACCEPT: 'prime' only with deliver/order/shipping", ("amazon", "order"): "ACCEPT: same as 'ordered'",
    ("amazon", "delivered"): "ACCEPT: same as 'ordered'",
}


def expand_lexicon(lexicon):
    """Copy of the draft v1 lexicon with the accepted co-occurrence candidates (section 5.3)."""
    lex = copy.deepcopy(lexicon)
    lex["mueller_russia"]["include"] += [r"(?:interpreter|translator)'?s? (?:meeting )?notes", r"helsinki"]
    lex["dating_apps"]["broad"] += [r"your profile", r"profile pic(?:ture)?s?"]
    lex["amazon"]["ambiguous"] += [r"prime"]
    lex["amazon"]["context"] += [r"deliver\w*", r"order\w*", r"shipping"]
    return lex


def fix_after_validation(lexicon):
    """Copy of the lexicon with the fixes chosen on the validation sample (section 6)."""
    lex = copy.deepcopy(lexicon)
    # false positives; most were ambiguous words that were their own context
    lex["fyre"]["ambiguous"].remove(r"cheese sandwich(?:es)?")
    lex["fyre"]["context"].remove(r"sandwich(?:es)?")
    lex["metoo"]["context"].remove(r"harass\w*")
    lex["shutdown"]["include"].remove(r"furlough\w*")
    lex["shutdown"]["ambiguous"].append(r"furlough\w*")
    lex["shutdown"]["context"] += [r"park\w*", r"irs"]
    lex["shutdown"]["exclude"].append(r"l[- ]?(?:train )?shut ?downs?")
    lex["amazon_hq2"]["include"].remove(r"long island city")
    lex["amazon_hq2"]["ambiguous"].append(r"long island city")
    lex["amazon_hq2"]["context"] += [r"hq"]
    lex["kondo"]["include"].remove(r"tidying up")
    lex["kondo"]["ambiguous"].append(r"tidying up")
    lex["trump_taxes"]["context"].remove(r"irs")
    lex["amazon"]["exclude"][0] = r"amazon (?:river|rain ?forests?|jungle|basin|women|warriors?|tribes?|cruises?)"
    # spelling variants of missed captions
    lex["border_wall"]["include"].append(r"boarder walls?")
    lex["trump"]["include"].append(r"mar[- ]a[- ]lago")
    lex["climate"]["include"].append(r"carbon[- ]tax(?:es)?")
    lex["dating_apps"]["include"].append(r"tindr")
    return lex


def save_lexicon(lexicon, path, **meta):
    """Write a lexicon {topic: spec} and metadata (version, date, notes, ...) as JSON."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump({**meta, "topics": lexicon}, f, indent=1, ensure_ascii=False)
    return path


def load_lexicon(path):
    """Read a lexicon written by ``save_lexicon``: dict {topic: spec}."""
    with open(path) as f:
        return json.load(f)["topics"]


def freeze_lexicon(lexicon, path, version, **meta):
    """Write the lexicon once as frozen; later calls check that the file is frozen and equals it.

    Raises ValueError if the rules differ: a changed lexicon must be saved under a new version (v2).
    """
    if not os.path.exists(path):
        save_lexicon(lexicon, path, version=version, frozen=True, **meta)
    with open(path) as f:
        saved = json.load(f)
    if not saved.get("frozen"):
        raise ValueError(f"{path} is not frozen")
    if saved["topics"] != lexicon:
        raise ValueError(f"rules differ from the frozen {path}: save them as v2, do not overwrite it")
    return saved["topics"]


def lexicon_table(lexicon):
    """One row per topic: kind, number of patterns of each type, and the Wikipedia article."""
    rows = []
    for topic, spec in lexicon.items():
        rows.append(dict(topic=topic, kind=spec.get("kind"), wiki=spec.get("wiki"),
                         **{k: len(spec.get(k) or []) for k in
                            ["include", "ambiguous", "context", "exclude", "broad"]}))
    return pd.DataFrame(rows).set_index("topic")


def cooccurring_words(df, mask, group_col="official", text_col="caption", min_count=3, alpha0=500):
    """Words over-represented in captions matching a topic vs the other captions of the same groups.

    Only groups (cartoons) with at least one match are used, so image words cancel out.
    Returns the ``log_odds`` table (n_a = matching captions using the word).
    """
    mask = pd.Series(np.asarray(mask, dtype=bool), index=df.index)
    groups = df.loc[mask, group_col].unique()
    pool = df[df[group_col].isin(groups)]
    a = doc_counts(pool.loc[mask[pool.index], text_col])
    b = doc_counts(pool.loc[~mask[pool.index], text_col])
    total = a.add(b, fill_value=0)
    out = log_odds(a, b, alpha0 * total / total.sum())
    return out[out["n_a"] >= min_count]


def image_triggered(shares, descriptions, cues, min_ratio=3.0):
    """Topic x cartoon flags: the description contains a cue word of the topic AND the topic's
    share in that cartoon is at least ``min_ratio`` times its mean share in the other cartoons.

    ``shares``: topics x cartoons; ``descriptions``: Series indexed like the columns;
    ``cues``: {topic: [regex, ...]}.
    """
    out = pd.DataFrame(False, index=shares.index, columns=shares.columns)
    for topic in shares.index:
        rx = _rx(cues.get(topic))
        if rx is None:
            continue
        row = shares.loc[topic]
        for c in shares.columns:
            elsewhere = row.drop(c).mean()
            cue = bool(rx.search(str(descriptions[c])))
            out.loc[topic, c] = cue and row[c] > 0 and row[c] >= min_ratio * elsewhere
    return out


def labels_to_frame(labels, topics, sep=";"):
    """Boolean DataFrame from a column of ``sep``-joined topic labels ('none' = no topic)."""
    sets = pd.Series(labels).fillna("").map(lambda s: {t.strip() for t in str(s).split(sep)})
    return pd.DataFrame({t: sets.map(lambda x: t in x) for t in topics}, index=sets.index)


def precision_recall(strata, pred, truth, stratum_sizes, n_tagged):
    """Precision and recall per topic from a stratified hand-labelled sample.

    ``strata``: stratum of each sample row ("topic:<t>", "near", "rest"); ``pred``/``truth``:
    boolean DataFrames (rows = sample, columns = topics); ``stratum_sizes``: population size N_s
    of each stratum; ``n_tagged``: number of captions the lexicon tags per topic (population).
    Precision of t uses only the rows sampled for t. Recall = TP / (TP + FN), with
    TP = precision * n_tagged and FN = sum_s N_s / n_s * (sampled false negatives in s).
    """
    strata = pd.Series(np.asarray(strata), index=pred.index)
    n_s = strata.value_counts()
    w = strata.map(lambda s: stratum_sizes[s] / n_s[s])
    rows = []
    for t in pred.columns:
        own = (strata == f"topic:{t}") & pred[t]
        prec = truth.loc[own, t].mean() if own.any() else np.nan
        tp = prec * n_tagged[t]
        fn = float((w * (truth[t] & ~pred[t])).sum())
        rows.append(dict(topic=t, n_checked=int(own.sum()), precision=prec, n_tagged=int(n_tagged[t]),
                         fn_estimate=fn, recall=tp / (tp + fn) if tp + fn > 0 else np.nan))
    return pd.DataFrame(rows).set_index("topic")


def pooled_interval(strata, pred, truth, stratum_sizes, n_tagged, n_draws=4000, level=0.95, seed=0):
    """Uncertainty of pooled precision (ΣTP / Σtagged) and recall (ΣTP / Σ(TP + FN)).

    Same estimator as ``precision_recall`` + pooling; arguments as there. Two intervals:

    - ``bootstrap``: rows resampled with replacement within each stratum (sizes fixed).
      A stratum with no sampled miss never produces one, so the recall interval is conditional on
      such strata having no misses at all (e.g. 'rest': 0 of 100 rows, each worth ~1,285). In a
      simulation of this design it undercovers badly when the true 'rest' miss rate is 0.2-1%.
    - ``jeffreys``: precision_t ~ Beta(k_t + 1/2, n_t - k_t + 1/2) per topic, and the number of
      missed (caption, topic) pairs per row of stratum s ~ Gamma(m_s + 1/2, rate n_s), so
      FN = Σ_s N_s λ_s. This allows misses in strata where none were sampled. It is a credible
      interval, not centred on the point estimate: the prior's half miss per stratum is worth
      ~640 references in 'rest' alone, so the point estimate sits near its upper end.

    Neither interval accounts for lexicon fixes chosen on the same sample (in-sample optimism).

    Returns a DataFrame indexed by method with point estimate and interval for both metrics.
    """
    strata = np.asarray(strata)
    topics = list(pred.columns)
    P, Y = np.asarray(pred, bool), np.asarray(truth[topics], bool)
    own = np.column_stack([(strata == f"topic:{t}") & P[:, j] for j, t in enumerate(topics)])
    hit, miss = own & Y, (Y & ~P)
    names, codes = np.unique(strata, return_inverse=True)
    n_s = np.bincount(codes, minlength=len(names))
    N_s = np.array([stratum_sizes[s] for s in names], float)
    w = (N_s / n_s)[codes]
    tagged = np.asarray([n_tagged[t] for t in topics], float)
    valid = own.sum(axis=0) > 0
    tag_total = tagged[valid].sum()

    def pooled(prec, fn):
        tp = (prec[..., valid] * tagged[valid]).sum(axis=-1)
        return tp / tag_total, tp / (tp + fn)

    with np.errstate(invalid="ignore", divide="ignore"):
        point_prec = hit.sum(0) / own.sum(0)
        point = pooled(point_prec, w @ miss.sum(1))
    rng = np.random.default_rng(seed)
    # Stratified bootstrap of sample rows.
    by_stratum = [np.flatnonzero(codes == k) for k in range(len(names))]
    boot = np.empty((n_draws, 2))
    for b in range(n_draws):
        idx = np.concatenate([rng.choice(rows, rows.size) for rows in by_stratum])
        with np.errstate(invalid="ignore", divide="ignore"):
            prec = hit[idx].sum(0) / own[idx].sum(0)
        # A resample with no own-tagged row for a topic (very rare) keeps that topic's point precision.
        prec = np.where(valid, np.where(np.isnan(prec), point_prec, prec), np.nan)
        boot[b] = pooled(prec, w[idx] @ miss[idx].sum(1))
    # Jeffreys posterior draws.
    k, n = hit.sum(0), own.sum(0)
    prec = rng.beta(k[valid] + .5, n[valid] - k[valid] + .5, size=(n_draws, valid.sum()))
    full = np.full((n_draws, len(topics)), np.nan)
    full[:, valid] = prec
    m_s = np.bincount(codes, weights=miss.sum(1), minlength=len(names))
    fn = (rng.gamma(m_s + .5, 1 / n_s, size=(n_draws, len(names))) * N_s).sum(axis=1)
    jeff = np.column_stack(pooled(full, fn))
    q = [(1 - level) / 2, (1 + level) / 2]
    rows = {}
    for name, draws in [("bootstrap", boot), ("jeffreys", jeff)]:
        lo, hi = np.nanquantile(draws, q, axis=0)
        rows[name] = dict(precision=point[0], precision_low=lo[0], precision_high=hi[0],
                          recall=point[1], recall_low=lo[1], recall_high=hi[1])
    out = pd.DataFrame(rows).T
    out.attrs.update(level=level, n_draws=n_draws, seed=seed,
                     stratum_misses=dict(zip(names, m_s)), stratum_weights=dict(zip(names, N_s / n_s)))
    return out


# --- first look at the scores (descriptive; tests come later) -------------------------------

def polarization(df):
    """Share of extreme votes, (funny + not_funny) / votes, per caption."""
    return (df["funny"] + df["not_funny"]) / df["votes"]


def residual_within(df, y, x, group_col="official", degree=2):
    """Residual of ``y`` after a polynomial in ``x`` fitted separately within each group."""
    out = pd.Series(np.nan, index=df.index)
    for _, g in df.groupby(group_col):
        coef = np.polyfit(g[x], g[y], degree)
        out[g.index] = g[y] - np.polyval(coef, g[x])
    return out


def cartoon_diff(df, mask, value="z", group_col="official"):
    """Per group: n and mean of ``value`` for masked vs other captions, and their difference."""
    mask = pd.Series(np.asarray(mask, dtype=bool), index=df.index)
    g = df.groupby([df[group_col], mask.rename("topical")])[value].agg(["size", "mean"]).unstack()
    out = pd.DataFrame({"n_topical": g[("size", True)], "n_rest": g[("size", False)],
                        "mean_topical": g[("mean", True)], "mean_rest": g[("mean", False)]})
    out["n_topical"] = out["n_topical"].fillna(0).astype(int)
    out["diff"] = out["mean_topical"] - out["mean_rest"]
    return out


def diff_vs_plain(df, group, value="z", group_col="official"):
    """Per cartoon: ``value`` of the captions of ``group`` minus plain captions (both boolean columns of df)."""
    sub = df[df[group] | df["plain"]]
    return cartoon_diff(sub, sub[group], value=value, group_col=group_col)


def _diff_stats(d, min_n):
    d = d.loc[d["n_topical"] >= min_n, "diff"]
    return dict(cartoons=len(d), negative=int((d < 0).sum()), median=d.median(), mean=d.mean())


def diff_summary(diffs, drop=None, min_n=5):
    """Over cartoons with >= min_n group captions: count, negatives, median and mean difference;
    one row per group, plus a row without the cartoons in ``drop`` if given."""
    rows = []
    for g, d in diffs.items():
        rows.append(dict(group=g, subset="all", **_diff_stats(d, min_n)))
        if drop:
            rows.append(dict(group=g, subset="without " + "/".join(map(str, drop)),
                             **_diff_stats(d.drop(drop, errors="ignore"), min_n)))
    return pd.DataFrame(rows)


VOTE_COLS = ["not_funny", "somewhat_funny", "funny"]


def vote_shares(df, group, group_col="official"):
    """Share of each vote type for the captions of ``group``: votes pooled within cartoon, then averaged over cartoons."""
    g = df[df[group]].groupby(group_col)[VOTE_COLS + ["votes"]].sum()
    return g[VOTE_COLS].div(g["votes"], axis=0).mean()


def within_spearman(df, x, y, group_col="official"):
    """Spearman correlation of columns ``x`` and ``y`` within each group."""
    return pd.Series({c: spearmanr(g[x], g[y]).statistic for c, g in df.groupby(group_col)})


def rho_table(shares, views, image_pairs, kinds):
    """Spearman rho between topic share and window views over cartoons, all and without image-triggered cartoons."""
    rows = []
    for t in views:
        s, v = shares.loc[t], views[t]
        keep = [c for c in shares.columns if (t, c) not in image_pairs]
        rows.append(dict(topic=t, kind=kinds[t], cartoons_with_topic=int((s > 0).sum()),
                         rho_all=spearmanr(s, v).statistic, rho_free=spearmanr(s[keep], v[keep]).statistic,
                         n_free=len(keep)))
    return pd.DataFrame(rows).set_index("topic")
