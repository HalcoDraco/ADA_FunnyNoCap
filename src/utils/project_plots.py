"""A small visual vocabulary for the main project notebook."""

from pathlib import Path
import textwrap

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from matplotlib.offsetbox import AnchoredOffsetbox, TextArea, VPacker
from matplotlib.patches import FancyBboxPatch
from scipy.stats import t
import seaborn as sns

from src.data.eda import REFERENCE, EXTENSION, rating_curves
from src.data.nextml import cartoon_path
from src.models.project_analysis import BUNDLE, CUT_LABELS, deciles, mean_interval

INK, TEAL, AMBER, LILAC, GRAY = "#233342", "#147D83", "#C87835", "#786699", "#A4AFB8"
COLORS = [TEAL, AMBER, LILAC]
FIGURES = Path("reports/figures/project")
SOFT_DIVERGING = sns.blend_palette(["#648BAF", "#FFFFFF", "#D7A09A"], as_cmap=True)
LABELS = {"log_words": "Length · log words", "mean_word_len": "Mean word length",
    "mean_zipf": "Mean word frequency", "min_zipf": "Rarest word frequency",
    "unknown_words": "Unknown-word share", "personal": "Personal pronouns",
    "question": "Question mark", "quote": "Quotation marks", "sentiment": "Sentiment",
    "names": "Named entities", "exclamation": "Exclamation mark", "no_end_punct": "No final punctuation",
    "lower_start": "Lowercase start", "all_caps": "All capitals", "surprisal": "Caption surprise",
    "end_surprisal": "Ending surprise", "scene_fit": "Description help", "n_words": "Words"}


def style():
    """Set the shared palette, fonts and layout for notebook figures."""
    sns.set_theme(style="whitegrid", context="notebook", palette=COLORS,
        rc={"font.family": "DejaVu Sans", "font.size": 10, "axes.labelcolor": INK,
            "text.color": INK, "axes.edgecolor": "#DCE1E5", "axes.titleweight": "bold",
            "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
            "grid.color": "#E7EBEE", "grid.linewidth": .7, "axes.axisbelow": True,
            "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white"})


def finish(fig, name, title):
    """Apply the common title, optional footnote and PNG/SVG export."""
    fig.suptitle(title, x=.02, ha="left", fontsize=17, fontweight="bold")
    captions = {
        "01_one_cartoon": "Illustration: higher, middle and lower ratings among captions of 4–18 words.",
        "04_relationships": "Lines show averages across pools. Shading shows the middle 50% of pool means at each point.",
        "06_density": "Left: means of the 22 drawings with approximate 95% intervals. Right: one dot per drawing; on the dashed line both methods agree.",
        "08_grouping": "Grey dots: single drawings. Teal points: mean of the 22 drawings with approximate 95% intervals.",
        "09_wording": "Dots: estimated coefficients. Lines: 95% intervals before the Holm adjustment.",
        "10_prediction": "Grey dots: single test drawings. Coloured points: mean of the 22 drawings with approximate 95% intervals. Dashed line: guessing (50%).",
        "11_world_topics": "Bars: share of a drawing's captions. Lines: mean daily Wikipedia views during its submission week.",
        "13_archive": "Each dot is a contest. Exposure Gini is 0 when every caption gets the same number of votes. Shaded bands: news periods. Rings: the uniform anchor.",
        "14_news_lag": "Lines: mean over topics with ±1.96 standard errors. Black bar: the 95th percentile of the shift test at k = 0.",
        "16_divisive": "Grey dots: single contests with at least five topical captions. Teal points: equal-contest means with 95% intervals.",
        "17_covid": "Points: equal-contest means with 95% intervals. Below each period: its voting regimes.",
        "12_world_scores": "Grey dots: drawings with at least five captions in the group. Teal points: equal-drawing means with approximate 95% intervals.",
    }
    if name in captions:
        fig.text(.02, -.025, captions[name], ha="left", va="top", fontsize=9, color="#596B78")
    FIGURES.mkdir(parents=True, exist_ok=True)
    for ext in ["png", "svg"]:
        fig.savefig(FIGURES / f"{name}.{ext}", dpi=160, bbox_inches="tight")
    return fig


def data_map():
    """Show the observation, its scene and the two kinds of measurements attached to it."""
    fig, ax = plt.subplots(figsize=(12, 3.1), layout="constrained")
    ax.set(xlim=(0, 1), ylim=(0, 1)); ax.axis("off")
    boxes = [(.02, .34, .23, .34, "Shared scene", "Image + available description", "#EDF6F5"),
             (.37, .34, .25, .34, "Many captions", "Caption ID = source file + row", "#F1F4F7"),
             (.75, .60, .23, .32, "Crowd response", "Three counts → mean rating\nand uncertainty", "#F8F1E9"),
             (.75, .08, .23, .32, "Model features", "Text/image vectors\nand language scores", "#F2EFF6")]
    for x, y, w, h, title, label, color in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.025",
                                  facecolor=color, edgecolor="#D9E1E7", linewidth=1))
        ax.text(x+w/2, y+h*.68, title, ha="center", va="center", fontsize=12, weight="bold")
        ax.text(x+w/2, y+h*.32, label, ha="center", va="center", fontsize=9, color="#596B78", linespacing=1.5)
    for start, end in [((.265, .51), (.35, .51)), ((.635, .59), (.735, .76)), ((.635, .43), (.735, .24))]:
        ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.7})
    ax.text(.305, .62, "cartoon ID", ha="center", fontsize=8, color="#596B78")
    ax.text(.495, .19, "File, image and official contest IDs can differ.\nCorrected links are recorded in the source register.",
            ha="center", va="center", fontsize=9, color="#596B78", linespacing=1.5)
    return finish(fig, "00_data_map", "How the pieces fit together")


def introduction(df, cartoon=636, raw="data/raw"):
    """Introduce one scene with three observed ratings, without requiring neural features."""
    g = df[df.cartoon == cartoon]
    readable = g[g.n_words.between(4, 18)].sort_values(["score", "caption_id"])
    selected = [readable.iloc[-1], readable.iloc[len(readable)//2], readable.iloc[0]]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.1), gridspec_kw={"width_ratios": [1, 1.25]}, layout="constrained")
    with Image.open(cartoon_path(cartoon, raw)) as image:
        axes[0].imshow(image.convert("RGB"))
    axes[0].axis("off")
    ax = axes[1]; ax.axis("off")
    for y, row, label, color in zip([.96, .64, .32], selected,
            ["HIGHER CROWD RATING", "MIDDLE CROWD RATING", "LOWER CROWD RATING"], COLORS):
        ax.text(.24, y, label, color=color, fontsize=9, weight="bold", va="top")
        ax.text(.24, y-.065, textwrap.fill(row.caption, 53), fontsize=12, va="top", linespacing=1.5)
        ax.text(.24, y-.22, f"Crowd rating {row.score:.2f} / 3   ·   {int(row.votes):,} ratings   ·   SE {row.se:.3f}",
                color="#596B78", fontsize=9, va="top")
    return finish(fig, "01_one_cartoon", "One drawing. Thousands of possible punchlines.")


def allocation(audit):
    """Diagnose exposure by source export without inferring its allocation algorithm."""
    selected = "Approximately uniform (635–659)"
    d = audit.reset_index().assign(sample=lambda x: np.where(x.source_id.between(635, 659), selected, "Other exposure regimes"))
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.7), layout="constrained")
    for ax, y, title, label in zip(axes, ["gini", "rho"], ["How unequal is exposure?", "Does exposure follow the rating?"],
                                   ["Gini (0 = equal exposure)", "Spearman ρ (exposure vs rating)"]):
        sns.scatterplot(data=d, x="source_id", y=y, hue="sample", hue_order=["Other exposure regimes", selected],
                        palette=[GRAY, TEAL], alpha=.8, s=23, linewidth=0, ax=ax)
        ax.axvspan(635, 659, alpha=.08, color=TEAL)
        ax.set(xlabel="Source file number", ylabel=label)
        ax.set_title(title, fontsize=11)
        ax.legend(title="", loc="best", frameon=True, fontsize=8)
    axes[1].axhline(0, color=INK, lw=.7)
    return finish(fig, "02_exposure", "Which files gave captions comparable exposure?")


def distributions(df):
    """Describe all course captions with the original three-histogram visual style."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.5), layout="constrained")
    course = df.loc[df.cohort.isin([REFERENCE, EXTENSION]), ["score", "n_words", "votes"]]
    for ax, col, label, color in zip(axes, ["score", "n_words", "votes"],
            ["Mean crowd rating · 1–3 scale", "Words per caption", "Ratings per caption · log scale"], COLORS):
        values = course.loc[course[col].le(course[col].quantile(.995)), col]
        if col == "votes":
            bins = np.geomspace(values.min(), values.max(), 36)
        elif col == "n_words":
            bins = np.arange(values.min() - .5, values.max() + 1.5)
        else:
            bins = 35
        counts, edges = np.histogram(values, bins=bins)
        # Percentages retain the full denominator, including the hidden display tail.
        ax.bar(edges[:-1], 100 * counts / len(course), width=np.diff(edges), align="edge",
               color=color, alpha=.75, edgecolor="white", linewidth=.5)
        median = course[col].median()
        ax.axvline(median, color=INK, lw=1, linestyle="--")
        ax.set(xlabel=label, ylabel="Captions (%)")
        ax.set_title(f"Median {median:.2f}" if col == "score" else f"Median {median:g}", fontsize=11)
        if col == "votes":
            ax.set_xscale("log")
    return finish(fig, "03_distributions", "A first look at all the data")


def relationships(df):
    """Plot equal-pool means with interquartile bands for variation across pools."""
    fig, (length_ax, exposure_ax) = plt.subplots(1, 2, figsize=(12, 3.7), layout="constrained")
    course = df.loc[df.cohort.isin([REFERENCE, EXTENSION]), ["file", "cohort", "n_words", "votes", "z"]]
    cohorts = course.groupby("file", observed=True).cohort.first()
    length = rating_curves(course, "n_words")
    exposure = rating_curves(course, "votes")
    groups = np.arange(1, 11)

    series = [
        (length_ax, length, "All data", "#405C97", "-", "o"),
        (exposure_ax, exposure.loc[cohorts.eq(REFERENCE)], f"Approximately uniform exposure ({cohorts.eq(REFERENCE).sum()})",
         "#28746A", "--", "s"),
        (exposure_ax, exposure.loc[cohorts.eq(EXTENSION)], f"Predominantly uneven exposure ({cohorts.eq(EXTENSION).sum()})",
         "#A34B66", "-", "o"),
    ]
    for ax, curves, label, color, line, marker in series:
        lower, upper = curves.quantile([.25, .75]).to_numpy()
        ax.fill_between(groups, lower, upper, color=color, alpha=.18, linewidth=0)
        ax.plot(groups, curves.mean(), color=color, label=label, linestyle=line,
                marker=marker, markersize=4, linewidth=2.2)

    for ax, title, xlabel, ticks in [
        (length_ax, f"Caption length · All data ({len(length)} pools)", "Length group", ["1 · Shortest", "5", "10 · Longest"]),
        (exposure_ax, "Ratings received", "Exposure group", ["1 · Fewest", "5", "10 · Most"]),
    ]:
        ax.axhline(0, color=INK, alpha=.55, lw=.8)
        ax.grid(axis="x", visible=False)
        ax.set(xlabel=xlabel, ylabel="Mean rating (z)", xticks=[1, 5, 10], xticklabels=ticks, xlim=(.3, 10.7))
        ax.set_title(title, fontsize=12)
    exposure_ax.legend(frameon=False, fontsize=9, loc="upper left")
    return finish(fig, "04_relationships", "How do length and exposure relate to ratings?")


def similarity(df, random_pairs, cuts):
    """Contrast random-pair and nearest-neighbour similarities within drawings."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.5), layout="constrained")
    sample = df.groupby("cartoon", group_keys=False).sample(n=1000, random_state=42)
    # Shared bins, so both histograms read as "% of pairs" on one scale.
    for values, label, color in [(random_pairs.minilm, "Two random captions", GRAY),
                                (sample.nearest_similarity, "A caption and its nearest neighbour", TEAL)]:
        sns.histplot(values, bins=np.linspace(-.2, 1, 49), stat="percent", element="step", fill=True, alpha=.24,
                     color=color, label=label, ax=axes[0])
    axes[0].axvline(cuts.loc["Primary", "similarity"], lw=1.2, color=AMBER, label="Main grouping anchor")
    axes[0].set(xlabel="MiniLM similarity (meaning)", ylabel="Pairs (%)")
    axes[0].legend(fontsize=8, facecolor="white", edgecolor="white", framealpha=1)
    baseline = axes[1]
    for values, label, color in [(random_pairs.tfidf, "Two random captions", GRAY),
                                (sample.nearest_tfidf_similarity, "A caption and its nearest neighbour", AMBER)]:
        sns.histplot(values, bins=np.linspace(0, 1, 41), stat="percent", element="step", fill=True, alpha=.24,
                     color=color, label=label, ax=baseline)
    baseline.set(xlabel="TF-IDF similarity (shared words)", ylabel="Pairs (%) · log scale", yscale="log", ylim=(.01, 100))
    baseline.legend(fontsize=8, frameon=False)
    return finish(fig, "05_similarity", "How similar are captions written for the same drawing?")


def idea_patterns(df, correlation):
    """Show original-sample neighbour-score curves and lexical/semantic correlations."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.7), layout="constrained")
    for col, label, color in [("density", "MiniLM", TEAL), ("tfidf_density", "TF-IDF", AMBER)]:
        curves = deciles(df, col)
        error = t.ppf(.975, curves.count()-1)*curves.sem()
        axes[0].errorbar(np.arange(1, 11), curves.mean(), yerr=error, fmt="o-", color=color,
                        capsize=2, markersize=4, label=label)
    axes[0].axhline(0, color=INK, lw=.7)
    axes[0].set(xlabel="Neighbour-score group (1 = most isolated, 10 = least isolated)", ylabel="Mean rating (z)",
                xticks=[1, 5, 10])
    axes[0].legend(frameon=False)
    wide = correlation.pivot(index="cartoon", columns="feature", values="rho")
    axes[1].scatter(wide.tfidf_density, wide.density, color=TEAL, s=32, alpha=.8)
    limits = [min(0, wide.min().min()-.02), wide.max().max()+.025]
    axes[1].plot(limits, limits, color=GRAY, linestyle="--", lw=1)
    axes[1].set(xlim=limits, ylim=limits, xlabel="TF-IDF: Spearman ρ, neighbour score vs rating",
                ylabel="MiniLM: Spearman ρ")
    return finish(fig, "06_density", "Do isolated captions receive different ratings?")


def multimodal(df, cartoon=635):
    """Relate caption/image similarity to three rating-blind examples."""
    g = df[df.cartoon == cartoon]
    readable = g[g.n_words.between(4, 18) & g.caption.str.len().le(130)].sort_values("clip_sim")
    # Higher, middle and lower image fit, in the introduction's order and colours.
    # Ratings are displayed, not used for selection.
    last = len(readable) - 1
    examples = readable.iloc[[int(.95*last), len(readable)//2, int(.05*last)]]
    fig = plt.figure(figsize=(12.5, 6.7), layout="constrained")
    grid = fig.add_gridspec(1, 2, width_ratios=[1, 1.35])
    image = fig.add_subplot(grid[0, 0]); image.imshow(Image.open(BUNDLE/f"images/{cartoon}.jpg").convert("RGB")); image.axis("off")
    right = grid[0, 1].subgridspec(2, 1, height_ratios=[1, 2])
    ax = fig.add_subplot(right[0, 0])
    sns.histplot(g.clip_sim, bins=35, color=TEAL, alpha=.35, ax=ax)
    for (_, row), color in zip(examples.iterrows(), COLORS):
        ax.axvline(row.clip_sim, color=color, lw=1.7)
    ax.set(xlabel="Image fit (CLIP similarity of caption and drawing)", ylabel="Number of captions")
    # Gaps in points: tight inside an example, wider between examples.
    blocks = [VPacker(sep=6, align="left", children=[
                  TextArea(label, textprops={"color": color, "fontsize": 9, "weight": "bold"}),
                  TextArea(textwrap.fill(row.caption, 55), textprops={"fontsize": 12, "linespacing": 1.5}),
                  TextArea(f"Image fit {row.clip_sim:.3f}   ·   Crowd rating {row.score:.2f} / 3   ·   {int(row.votes):,} ratings",
                           textprops={"fontsize": 9, "color": "#596B78"})])
              for (_, row), label, color in zip(examples.iterrows(),
                  ["HIGHER IMAGE FIT", "MIDDLE IMAGE FIT", "LOWER IMAGE FIT"], COLORS)]
    text = fig.add_subplot(right[1, 0]); text.axis("off")
    text.add_artist(AnchoredOffsetbox("center left", child=VPacker(sep=26, align="left", children=blocks), pad=0,
                                      borderpad=0, frameon=False, bbox_to_anchor=(.02, .5), bbox_transform=text.transAxes))
    return finish(fig, "07_image_and_language", "Does fitting the picture mean being funny?")


def grouping(summary, cuts):
    """Show per-drawing coverage and ICC at the three frozen cuts."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.4), layout="constrained")
    ticks = [f"{CUT_LABELS[name]}\n{cuts.at[name, 'similarity']:.2f}" for name in cuts.index]
    for ax, metric, label in zip(axes, ["coverage", "icc"], ["Captions in a family (%)", "Rating similarity (ICC)"]):
        for i, name in enumerate(cuts.index):
            values = summary.loc[summary.resolution == name, metric]
            scale = 100 if metric == "coverage" else 1
            jitter = np.random.default_rng(42).uniform(-.10, .10, len(values))
            ax.scatter(i+jitter, values*scale, color=GRAY, alpha=.6, s=19)
            mean, low, high = mean_interval(values*scale)
            ax.errorbar(i, mean, yerr=[[mean-low], [high-mean]], color=TEAL, fmt="o", markersize=8, capsize=4)
        ax.set(xticks=range(len(cuts)), xticklabels=ticks, xlabel="Grouping (similarity anchor)", ylabel=label)
        ax.grid(axis="x", visible=False)
    null = summary.groupby("resolution").null_icc.mean().reindex(cuts.index)
    axes[1].plot(range(len(cuts)), null, color=AMBER, linestyle="--", marker=".", label="Shuffled ratings (baseline)")
    axes[1].legend(frameon=False, fontsize=8)
    return finish(fig, "08_grouping", "What changes when we tighten the groups?")


def effects(result, replication=None):
    """Within-family coefficients and unadjusted 95% intervals, separated by cohort."""
    order = result.sort_values("beta").index
    panels = [("Approximately uniform exposure", result)]
    if replication is not None:
        panels.append(("Predominantly uneven exposure", replication))
    fig, axes = plt.subplots(1, len(panels), figsize=(12 if replication is not None else 10, 6.4),
                             sharex=True, sharey=True, squeeze=False, layout="constrained")
    for ax, (title, table) in zip(axes[0], panels):
        ax.axvline(0, color=INK, lw=.8)
        for i, (name, row) in enumerate(table.reindex(order).iterrows()):
            color = TEAL if row.p_holm < .05 else GRAY
            ax.plot([row.low, row.high], [i, i], color=color, lw=2)
            ax.scatter(row.beta, i, color=color, s=34, zorder=3)
        ax.set(yticks=range(len(order)), yticklabels=[LABELS[n] for n in order],
               xlabel="Rating change (z) per within-family SD")
        ax.set_title(title, fontsize=11)
        ax.grid(axis="y", visible=False)
    axes[0, -1].scatter([], [], color=TEAL, s=30, label="Significant after Holm adjustment")
    axes[0, -1].scatter([], [], color=GRAY, s=30, label="Not significant")
    axes[0, -1].legend(loc="lower right", frameon=False, fontsize=9)
    return finish(fig, "09_wording", "Within a family, which writing features go with higher ratings?")


WORLD_EXAMPLES = {"shutdown": "Government shutdown", "kondo": "Marie Kondo", "brexit": "Brexit"}


def world_topics(df, world, attention):
    """Topical share per drawing over time, and three free topics against public attention."""
    windows = world["windows"]
    x = np.arange(len(windows))
    labels = [f"{w:%d %b}" for w in windows.submission_end]
    fig = plt.figure(figsize=(12, 6.4), layout="constrained")
    grid = fig.add_gridspec(2, 3, height_ratios=[1.15, 1])
    top = fig.add_subplot(grid[0, :])
    shares = df.groupby("official")[["image", "free"]].mean().reindex(windows.index) * 100
    top.bar(x, shares.free, color=TEAL, label="Free reference")
    top.bar(x, shares.image, bottom=shares.free, color=AMBER, label="Image-triggered")
    top.set(xticks=x, xlabel="Submission deadline of each drawing", ylabel="Topical captions (%)", xlim=(-.6, len(x)-.4))
    top.set_xticklabels(labels, rotation=90, fontsize=8)
    top.grid(axis="x", visible=False)
    top.legend(frameon=False, loc="upper left")
    for i, (topic, name) in enumerate(WORLD_EXAMPLES.items()):
        ax = fig.add_subplot(grid[1, i])
        share = world["share"].loc[topic] * 1000
        bars = ax.bar(x, share, color=TEAL, alpha=.85, label="Captions")
        views = ax.twinx()
        line, = views.plot(x, attention[topic], color=INK, lw=1.4, marker="o", markersize=2.5, label="Wikipedia views")
        views.set_ylabel("Views (thousands/day)", fontsize=8)
        views.grid(False)
        if i == 0:
            ax.legend(handles=[bars, line], frameon=False, loc="upper left", fontsize=8)
        rho = share.corr(attention[topic], method="spearman")
        ax.set_title(f"{name} · ρ = {rho:.2f}", fontsize=11)
        ax.set(ylabel="Captions per 1,000" if i == 0 else "", xticks=x[::5])
        ax.set_xticklabels(labels[::5], fontsize=8)
        ax.grid(axis="x", visible=False)
    return finish(fig, "11_world_topics", "When does the news enter the captions?")


def world_scores(scores):
    """Per-drawing differences from plain captions: rating, and extreme-vote share within rating bins."""
    groups = {"topical": "All topical", "free": "Free references", "image": "Image-triggered", "control": "Controls"}
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.6), sharey=True, layout="constrained")
    for ax, outcome, label in zip(axes, ["z", "polar_matched"],
            ["Difference in mean rating (z) from plain captions",
             "Difference in extreme-vote share from plain captions (pp)"]):
        for i, group in enumerate(groups):
            values = scores.query("outcome == @outcome and group == @group")["diff"] * (1 if outcome == "z" else 100)
            ax.scatter(values, i+np.random.default_rng(42).uniform(-.12, .12, len(values)), color=GRAY, s=19, alpha=.7)
            mean, low, high = mean_interval(values)
            ax.errorbar(mean, i, xerr=[[mean-low], [high-mean]], fmt="o", color=TEAL, capsize=4, markersize=8)
        ax.axvline(0, color=INK, lw=1, linestyle="--")
        ax.set(xlabel=label, yticks=range(len(groups)), yticklabels=list(groups.values()), ylim=(len(groups)-.4, -.6))
        ax.grid(axis="y", visible=False)
    axes[0].set_title("Rating", fontsize=11)
    axes[1].set_title("Divided votes at the same rating", fontsize=11)
    return finish(fig, "12_world_scores", "Do topical captions land differently?")


REGIME_COLORS = {"U": TEAL, "A1": LILAC, "A2": AMBER, "A3": "#5B6B7A"}


def archive_timeline(contests, regimes, periods, anchor):
    """Each contest of 2016–2024 by number: exposure Gini coloured by voting regime, news periods as bands."""
    fig, ax = plt.subplots(figsize=(12, 4.4), layout="constrained")
    kept = contests[contests.excluded.isna()]
    for i, (period, rows) in enumerate(contests.groupby("epoch")):
        first, last = rows.cartoon.min() - .5, rows.cartoon.max() + .5
        ax.axvspan(first, last, color="#F1F4F6" if i % 2 == 0 else "white", zorder=0)
        years = pd.to_datetime(rows.submission_end).dt.year
        span = f"{years.min()}" if years.min() == years.max() else f"{years.min()}–{str(years.max())[2:]}"
        name = periods[period].split("· ")[-1]
        ax.text((first + last) / 2, .97, f"{period}\n{name}\n{span}", transform=ax.get_xaxis_transform(),
                ha="center", va="top", fontsize=8, color="#596B78")
    for regime, color in REGIME_COLORS.items():
        rows = kept[kept.regime == regime]
        ax.scatter(rows.cartoon, rows.gini, s=16, color=color, label=regimes[regime], zorder=3)
    ring = kept[kept.cartoon.isin(anchor)]
    ax.scatter(ring.cartoon, ring.gini, s=70, facecolors="none", edgecolors=INK, lw=1, zorder=4,
               label="Uniform anchor")
    dropped = contests[contests.excluded.notna()]
    ax.scatter(dropped.cartoon, dropped.gini, marker="x", s=30, color=GRAY, zorder=3, label="Excluded (corrupted counts)")
    ax.set(xlabel="Contest number", ylabel="Exposure Gini",
           xlim=(contests.cartoon.min() - 3, contests.cartoon.max() + 3), ylim=(0, 1.08))
    ax.grid(axis="x", visible=False)
    ax.legend(loc="center right", bbox_to_anchor=(1, .64), ncol=2, frameon=True, framealpha=.95,
              edgecolor="#DCE1E5", fontsize=8.5)
    return finish(fig, "13_archive", "Nine years of contests: how the votes were collected")


def news_lag(profile, shifted_q95):
    """Mean caption–attention correlation when the attention series is moved by k weeks."""
    fig, ax = plt.subplots(figsize=(9, 4.2), layout="constrained")
    for family, color, label in [("topical confirmatory", TEAL, "Topical (48 confirmatory topics)"),
                                 ("control", GRAY, "Controls: films, brands, stars (28 topics)")]:
        rows = profile[profile.family == family].sort_values("lag_weeks")
        ax.fill_between(rows.lag_weeks, rows["mean"] - 1.96 * rows.se, rows["mean"] + 1.96 * rows.se,
                        color=color, alpha=.18, lw=0)
        ax.plot(rows.lag_weeks, rows["mean"], color=color, marker="o", lw=2, label=label)
    ax.plot([-.35, .35], [shifted_q95] * 2, color=INK, lw=2)
    ax.annotate("95% of shifted series\nstay below this line", (.35, shifted_q95), xytext=(12, -4),
                textcoords="offset points", fontsize=8, color=INK, va="top")
    ax.axhline(0, color=INK, lw=.8)
    ax.set(xlabel="Attention moved by k weeks (negative: weeks before the submission window)",
           ylabel="Mean Spearman ρ over topics", xticks=range(-4, 5))
    ax.legend(frameon=False, loc="upper left")
    return finish(fig, "14_news_lag", "Captions follow the news of the same week")


def finalists(counts):
    """Topical finalists chosen by the editors, against the number expected from random draws."""
    fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
    y = np.arange(len(counts))
    ax.barh(y + .19, counts.expected, height=.36, color=GRAY, label="Expected if finalists were drawn at random")
    ax.barh(y - .19, counts.observed, height=.36, color=TEAL, label="Chosen by the editors")
    for i, (_, row) in enumerate(counts.iterrows()):
        ax.text(row.observed + .3, i - .19, f"{row.observed:.0f}", va="center", fontsize=10, color=TEAL, weight="bold")
        ax.text(row.expected + .3, i + .19, f"{row.expected:.1f}   (p = {row.p:.4f})", va="center", fontsize=10, color=INK)
    ax.set(yticks=y, yticklabels=counts.index, xlabel="Topical finalists, contests 615–831", ylim=(len(counts) - .4, -1.1),
           xlim=(0, counts.expected.max() * 1.35))
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, loc="upper right", ncol=2, fontsize=9)
    return finish(fig, "15_finalists", "Editors rarely pick topical captions")


def divisive_forest(summary, dots):
    """Extreme-vote gap per contest (grey) and per group of contests (teal), from 2016 to 2024."""
    fig, ax = plt.subplots(figsize=(10, 6.4), layout="constrained")
    rng = np.random.default_rng(42)
    for i, row in summary.iterrows():
        values = dots.loc[dots.label == row.label, "diff"]
        ax.scatter(values, i + rng.uniform(-.18, .18, len(values)), color=GRAY, s=7, alpha=.35, lw=0)
        ax.errorbar(row["mean"], i, xerr=[[row["mean"] - row.low], [row.high - row["mean"]]], fmt="o",
                    color=TEAL, capsize=3, markersize=7, zorder=3)
        ax.text(1.005, i, f"{row.contests}", transform=ax.get_yaxis_transform(), va="center", fontsize=8, color="#596B78")
    breaks = summary.index[summary.section.ne(summary.section.shift())][1:]
    for b in breaks:
        ax.axhline(b - .5, color="#DCE1E5", lw=1)
    ax.axvline(0, color=INK, lw=1, linestyle="--")
    ax.set(yticks=summary.index, yticklabels=summary.label, ylim=(len(summary) - .4, -.6), xlim=(-1.5, 4.5),
           xlabel="Extreme-vote share, topical minus plain captions at the same rating (pp)")
    ax.text(1.005, 1.0, "Contests", transform=ax.transAxes, va="bottom", fontsize=8, color="#596B78")
    ax.grid(axis="y", visible=False)
    return finish(fig, "16_divisive", "Topical captions divide the crowd in every regime and period")


def covid_periods(gaps, periods, regimes_by_period, reference):
    """Extreme-vote gap per news period, for all topical captions and without COVID captions."""
    fig, ax = plt.subplots(figsize=(10, 4), layout="constrained")
    order = list(periods)
    for group, color, shift, label in [("topical", TEAL, -.12, "All topical captions"),
                                       ("topical_no_covid", AMBER, .12, "Without COVID captions (planned in P3–P4, added after the results elsewhere)")]:
        rows = gaps[gaps.group == group].set_index("level").loc[order]
        x = np.arange(len(order)) + shift
        ax.errorbar(x, rows["mean"], yerr=[rows["mean"] - rows.low, rows.high - rows["mean"]], fmt="o",
                    color=color, capsize=3, markersize=7, label=label)
    ax.axhline(reference, color=INK, lw=1, linestyle="--")
    ax.text(3.55, reference, "22 drawings of the first part", ha="left", va="bottom", fontsize=8, color=INK)
    ax.axhline(0, color=INK, lw=.8)
    ax.set(xticks=range(len(order)), ylabel="Extreme-vote gap (pp)", ylim=(0, 1.9))
    ax.set_xticklabels([f"{periods[p].replace(' · ', chr(10))}\n{regimes_by_period[p]}" for p in order], fontsize=8.5)
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, loc="lower left", fontsize=9)
    return finish(fig, "17_covid", "In 2020 the gap shrinks because COVID jokes divide less")

def prediction(scores):
    """Summarise held-out pair accuracy and drawing-level uncertainty."""
    names = ["TF-IDF", "Style", "Style + LM"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.5), sharex=True, sharey=True, layout="constrained")
    for ax, subset in zip(axes, ["All pairs", "Clearer pairs"]):
        for i, name in enumerate(names):
            values = scores.loc[(scores.model == name)&(scores.subset == subset), "accuracy"]*100
            ax.scatter(values, i+np.random.default_rng(42).uniform(-.12, .12, len(values)), color=GRAY, s=20, alpha=.7)
            mean, low, high = mean_interval(values)
            ax.errorbar(mean, i, xerr=[[mean-low], [high-mean]], fmt="o", color=COLORS[i], capsize=4, markersize=8)
            ax.annotate(f"{mean:.1f}%", (mean, i), xytext=(0, 13), textcoords="offset points", ha="center", fontsize=9, color=COLORS[i], weight="bold")
        ax.axvline(50, color=INK, lw=1, linestyle="--")
        ax.set(title="All pairs" if subset == "All pairs" else "Clearer pairs (larger rating gap)", yticks=range(3), yticklabels=names,
               xlabel="Accuracy on an unseen drawing (%)", ylim=(-.5, 2.65))
        ax.grid(axis="y", visible=False)
    return finish(fig, "10_prediction", "Can we pick the better-rated caption?")
