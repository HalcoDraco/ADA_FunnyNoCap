"""A small visual vocabulary for the main project notebook."""

from pathlib import Path
import textwrap

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from matplotlib.patches import FancyBboxPatch
from scipy.stats import t
import seaborn as sns

from src.models.project_analysis import BUNDLE, deciles, mean_interval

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
    sns.set_theme(style="whitegrid", context="notebook", palette=COLORS,
        rc={"font.family": "DejaVu Sans", "font.size": 10, "axes.labelcolor": INK,
            "text.color": INK, "axes.edgecolor": "#DCE1E5", "axes.titleweight": "bold",
            "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
            "grid.color": "#E7EBEE", "grid.linewidth": .7, "axes.axisbelow": True,
            "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white"})


def finish(fig, name, title):
    fig.suptitle(title, x=.02, ha="left", fontsize=17, fontweight="bold")
    captions = {
        "01_one_cartoon": "Illustration: higher, middle and lower ratings among captions of 4–18 words.",
        "03_distributions": "Upper 0.5% omitted for display; the analysis retains all observations.",
        "10_prediction": "Grey dots: held-out cartoons. Coloured points: equal-cartoon means with approximate 95% intervals.",
    }
    if name in captions:
        fig.text(.02, -.025, captions[name], ha="left", va="top", fontsize=9, color="#596B78")
    FIGURES.mkdir(parents=True, exist_ok=True)
    for ext in ["png", "svg"]:
        fig.savefig(FIGURES / f"{name}.{ext}", dpi=160, bbox_inches="tight")
    return fig


def data_map():
    fig, ax = plt.subplots(figsize=(12, 3.1), layout="constrained")
    ax.set(xlim=(0, 1), ylim=(0, 1)); ax.axis("off")
    boxes = [(.02, .34, .23, .34, "One drawing", "Image + human description", "#EDF6F5"),
             (.37, .34, .25, .34, "Many captions", "Caption ID = source file + row", "#F1F4F7"),
             (.76, .60, .23, .32, "Crowd response", "Three counts → mean rating\nand uncertainty", "#F8F1E9"),
             (.76, .08, .23, .32, "Model features", "Text/image vectors\nand language scores", "#F2EFF6")]
    for x, y, w, h, title, label, color in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.025",
                                  facecolor=color, edgecolor="#D9E1E7", linewidth=1))
        ax.text(x+w/2, y+h*.68, title, ha="center", va="center", fontsize=12, weight="bold")
        ax.text(x+w/2, y+h*.32, label, ha="center", va="center", fontsize=9, color="#596B78", linespacing=1.5)
    for start, end in [((.265, .51), (.35, .51)), ((.635, .59), (.745, .76)), ((.635, .43), (.745, .24))]:
        ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.7})
    ax.text(.305, .62, "cartoon ID", ha="center", fontsize=8, color="#596B78")
    ax.text(.495, .19, "Each caption belongs to one drawing.\nIts ID keeps every result attached to the right row.",
            ha="center", va="center", fontsize=9, color="#596B78", linespacing=1.5)
    return finish(fig, "00_data_map", "How the pieces fit together")


def introduction(df, cartoon=636):
    g = df[df.cartoon == cartoon]
    readable = g[g.n_words.between(4, 18)].sort_values(["score", "caption_id"])
    selected = [readable.iloc[-1], readable.iloc[len(readable)//2], readable.iloc[0]]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.1), gridspec_kw={"width_ratios": [1, 1.25]}, layout="constrained")
    axes[0].imshow(Image.open(BUNDLE / f"images/{cartoon}.jpg").convert("RGB"))
    axes[0].axis("off")
    ax = axes[1]; ax.axis("off")
    for y, row, label, color in zip([.96, .64, .32], selected,
            ["HIGHER CROWD RATING", "MIDDLE CROWD RATING", "LOWER CROWD RATING"], COLORS):
        ax.text(.24, y, label, color=color, fontsize=9, weight="bold", va="top")
        ax.text(.24, y-.065, textwrap.fill(row.caption, 53), fontsize=12, va="top", linespacing=1.5)
        ax.text(.24, y-.22, f"{row.score:.2f} / 3   ·   {int(row.votes):,} ratings   ·   SE {row.se:.3f}",
                color="#596B78", fontsize=9, va="top")
    return finish(fig, "01_one_cartoon", "One drawing. Thousands of possible punchlines.")


def allocation(audit):
    d = audit.reset_index().assign(sample=lambda x: np.where(x.cartoon.between(635, 659), "Selected window", "Other files"))
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.7), layout="constrained")
    for ax, y, label in zip(axes, ["gini", "rho"], ["Vote-exposure Gini", "Votes–rating Spearman ρ"]):
        sns.scatterplot(data=d, x="cartoon", y=y, hue="sample", hue_order=["Other files", "Selected window"],
                        palette=[GRAY, TEAL], alpha=.8, s=23, linewidth=0, ax=ax)
        ax.axvspan(635, 659, alpha=.08, color=TEAL)
        ax.set(xlabel="Source file number", ylabel=label)
        ax.legend(title="", loc="best", frameon=True, fontsize=8)
    axes[1].axhline(0, color=INK, lw=.7)
    return finish(fig, "02_exposure", "Which captions received comparable exposure?")


def distributions(df):
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.3), layout="constrained")
    for ax, col, label, color in zip(axes, ["score", "n_words", "votes"],
            ["Mean crowd rating · 1–3 scale", "Words per caption", "Ratings per caption"], COLORS):
        upper = df[col].quantile(.995)
        values = df.loc[df[col] <= upper, col]
        sns.histplot(values, bins=35, stat="percent", color=color, edgecolor="white", linewidth=.5, ax=ax)
        median = df[col].median()
        ax.axvline(median, color=INK, lw=1, linestyle="--")
        ax.set(xlabel=label, ylabel="Captions (%)")
        ax.set_title(f"Median {median:.2f}" if col == "score" else f"Median {median:g}", fontsize=11)
    return finish(fig, "03_distributions", "What varies inside the 22-cartoon sample?")


def relationships(df):
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.5), layout="constrained")
    for ax, col, label in zip(axes, ["n_words", "votes"], ["Within-cartoon length decile", "Within-cartoon exposure decile"]):
        curves = deciles(df, col)
        for _, row in curves.iterrows():
            ax.plot(np.arange(1, 11), row, color=GRAY, alpha=.35, lw=.8)
        error = t.ppf(.975, len(curves)-1)*curves.sem()
        ax.errorbar(np.arange(1, 11), curves.mean(), yerr=error, color=TEAL, fmt="o-", capsize=3, lw=2, markersize=4)
        ax.axhline(0, color=INK, lw=.7)
        ax.set(xlabel=label, ylabel="Mean within-cartoon rating · z", xticks=[1, 5, 10])
    return finish(fig, "04_relationships", "Are length and exposure associated with rating?")


def similarity(df, random_pairs, cuts):
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.5), layout="constrained")
    sample = df.groupby("cartoon", group_keys=False).sample(n=1000, random_state=42)
    for values, label, color in [(random_pairs.minilm, "Random within-cartoon pairs", GRAY),
                                (sample.nearest_similarity, "Nearest other caption", TEAL)]:
        sns.histplot(values, bins=45, stat="density", element="step", fill=True, alpha=.24,
                     color=color, label=label, ax=axes[0])
    axes[0].axvline(cuts.loc["Primary", "similarity"], lw=1.2, color=AMBER, label="Main similarity anchor")
    axes[0].set(xlabel="MiniLM cosine similarity", ylabel="Density")
    axes[0].legend(fontsize=8, facecolor="white", edgecolor="white", framealpha=1)
    baseline = axes[1]
    for values, label, color in [(random_pairs.tfidf, "Random within-cartoon pairs", GRAY),
                                (sample.nearest_tfidf_similarity, "Nearest other caption", AMBER)]:
        sns.histplot(values, bins=45, stat="density", element="step", fill=True, alpha=.24,
                     color=color, label=label, ax=baseline)
    baseline.set(xlabel="TF-IDF cosine similarity · lexical baseline", ylabel="Density · log scale", yscale="log", ylim=(.01, 150))
    baseline.legend(fontsize=8, frameon=False)
    return finish(fig, "05_similarity", "How similar are captions written for the same drawing?")


def idea_patterns(df, correlation):
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.7), layout="constrained")
    for col, label, color in [("density", "MiniLM", TEAL), ("tfidf_density", "TF-IDF", AMBER)]:
        curves = deciles(df, col)
        error = t.ppf(.975, len(curves)-1)*curves.sem()
        axes[0].errorbar(np.arange(1, 11), curves.mean(), yerr=error, fmt="o-", color=color,
                        capsize=2, markersize=4, label=label)
    axes[0].axhline(0, color=INK, lw=.7)
    axes[0].set(xlabel="Within-cartoon neighbour-density decile", ylabel="Mean rating · z", xticks=[1, 5, 10])
    axes[0].legend(frameon=False)
    wide = correlation.pivot(index="cartoon", columns="feature", values="rho")
    axes[1].scatter(wide.tfidf_density, wide.density, color=TEAL, s=32, alpha=.8)
    limits = [min(0, wide.min().min()-.02), wide.max().max()+.025]
    axes[1].plot(limits, limits, color=GRAY, linestyle="--", lw=1)
    axes[1].set(xlim=limits, ylim=limits, xlabel="TF-IDF · Spearman ρ with rating",
                ylabel="MiniLM · Spearman ρ with rating")
    return finish(fig, "06_density", "Do isolated captions receive different ratings?")


def multimodal(df, cartoon=635):
    g = df[df.cartoon == cartoon]
    readable = g[g.n_words.between(4, 18) & g.caption.str.len().le(130)].sort_values("clip_sim")
    # Low, middle and high image fit; ratings are displayed, not used for selection.
    examples = readable.iloc[[int(.05*(len(readable)-1)), len(readable)//2, int(.95*(len(readable)-1))]]
    fig = plt.figure(figsize=(12.5, 6.7), layout="constrained")
    grid = fig.add_gridspec(1, 2, width_ratios=[1, 1.35])
    image = fig.add_subplot(grid[0, 0]); image.imshow(Image.open(BUNDLE/f"images/{cartoon}.jpg").convert("RGB")); image.axis("off")
    right = grid[0, 1].subgridspec(4, 1, height_ratios=[1.5, 1, 1, 1])
    ax = fig.add_subplot(right[0, 0])
    sns.histplot(g.clip_sim, bins=35, color=TEAL, alpha=.35, ax=ax)
    for (_, row), color in zip(examples.iterrows(), COLORS):
        ax.axvline(row.clip_sim, color=color, lw=1.7)
    ax.set(xlabel="CLIP image–text cosine similarity", ylabel="Captions")
    for i, ((_, row), label, color) in enumerate(zip(examples.iterrows(),
            ["LOWER IMAGE FIT", "MIDDLE IMAGE FIT", "HIGHER IMAGE FIT"], COLORS), start=1):
        text = fig.add_subplot(right[i, 0]); text.axis("off")
        text.text(.02, .91, f"{label}  ·  {row.clip_sim:.3f}", color=color, weight="bold", fontsize=9, va="center")
        text.text(.02, .49, textwrap.fill(row.caption, 60), fontsize=11, va="center", linespacing=1.4)
        text.text(.02, .10, f"Crowd rating {row.score:.2f} / 3  ·  {int(row.votes)} ratings", fontsize=9, color="#596B78", va="center")
    return finish(fig, "07_image_and_language", "Does fitting the picture mean being funny?")


def grouping(summary, cuts):
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.4), layout="constrained")
    for ax, metric, label in zip(axes, ["coverage", "icc"], ["Captions grouped (%)", "Within-cartoon ANOVA ICC"]):
        for i, name in enumerate(cuts.index):
            values = summary.loc[summary.resolution == name, metric]
            scale = 100 if metric == "coverage" else 1
            jitter = np.random.default_rng(42).uniform(-.10, .10, len(values))
            ax.scatter(i+jitter, values*scale, color=GRAY, alpha=.6, s=19)
            mean, low, high = mean_interval(values*scale)
            ax.errorbar(i, mean, yerr=[[mean-low], [high-mean]], color=TEAL, fmt="o", markersize=8, capsize=4)
        ax.set(xticks=range(len(cuts)), xticklabels=cuts.index, ylabel=label)
        ax.grid(axis="x", visible=False)
    null = summary.groupby("resolution").null_icc.mean().reindex(cuts.index)
    axes[1].plot(range(len(cuts)), null, color=AMBER, linestyle="--", marker=".", label="Shuffled-rating diagnostic")
    axes[1].legend(frameon=False, fontsize=8)
    return finish(fig, "08_grouping", "What changes when we tighten the groups?")


def effects(result):
    d = result.sort_values("beta")
    fig, ax = plt.subplots(figsize=(10, 6.4), layout="constrained")
    ax.axvline(0, color=INK, lw=.8)
    for i, (name, row) in enumerate(d.iterrows()):
        color = TEAL if row.p_holm < .05 else GRAY
        ax.plot([row.low, row.high], [i, i], color=color, lw=2)
        ax.scatter(row.beta, i, color=color, s=34, zorder=3)
    ax.set(yticks=range(len(d)), yticklabels=[LABELS[n] for n in d.index],
           xlabel="Rating z-score per within-family feature SD · pointwise 95% interval")
    ax.grid(axis="y", visible=False)
    ax.scatter([], [], color=TEAL, s=30, label="Holm-adjusted p < 0.05")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    return finish(fig, "09_wording", "Within a family, which writing features go with higher ratings?")


def prediction(scores):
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
        ax.set(title="All pairs" if subset == "All pairs" else "Larger rating gaps", yticks=range(3), yticklabels=names,
               xlabel="Accuracy on an unseen drawing (%)", ylim=(-.5, 2.65))
        ax.grid(axis="y", visible=False)
    return finish(fig, "10_prediction", "Can we pick the better-rated caption?")
