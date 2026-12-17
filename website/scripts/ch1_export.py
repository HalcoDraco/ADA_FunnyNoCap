"""Chapter 1 chart data for the story (s06): image fit in ten groups, and neighbour vs random similarity.

Recomputes nothing new: it calls the notebook's own functions (results.ipynb cells 20, 30, 32 and 35) on the
22 even contests, then checks the printed notebook numbers before writing. On any mismatch it writes nothing.

Needs no caption texts, so it also runs on the public release without the course ZIP. Extract the 22 even
contests' inputs/ and results/ (plus every complete.json) from ada_features_fp16_v1.zip, or point --bundle at a
fully restored bundle:
    .venv/bin/python website/scripts/ch1_export.py [--bundle data/interim/corpus_bundle]
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import os  # noqa: E402

os.chdir(ROOT)
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402

from src.data.nextml import EVEN_EXPOSURE_CONTESTS  # noqa: E402
from src.models import project_analysis as analysis  # noqa: E402

OUT = ROOT / "website/src/data/ch1_overview.json"
FACTS = json.loads((ROOT / "website/src/data/facts.json").read_text())


def r4(x):
    return float(f"{float(x):.4g}")


def check(name, got, want, tol):
    if abs(got - want) > tol:
        sys.exit(f"MISMATCH {name}: export {got} vs notebook {want}")
    print(f"ok {name}: {got:.4f} (notebook {want})")


ap = argparse.ArgumentParser()
ap.add_argument("--bundle", default="data/interim/ch1_features")
BUNDLE = Path(ap.parse_args().bundle)
analysis.BUNDLE = BUNDLE  # geometry() reads vectors from the module-level bundle path
manifest = json.loads((BUNDLE / "manifest.json").read_text())
data, _ = analysis.load_data(bundle=BUNDLE, cartoons=set(EVEN_EXPOSURE_CONTESTS))
data, random_pairs = analysis.geometry(data, manifest)
drawings = data.cartoon.nunique()
assert drawings == 22, drawings

# ---- Image fit (cell 30): ten groups per drawing, mean over drawings with t intervals.
rho = analysis.correlations(data, ["clip_sim"]).rho
check("a4_clip_median_rho", rho.median(), FACTS["a4_clip_median_rho"]["value"], 0.0005)
check("a4_clip_positive_drawings", int(rho.gt(0).sum()), FACTS["a4_clip_positive_drawings"]["value"], 0)
groups = analysis.deciles(data, "clip_sim")
middle = groups[[4, 5]].mean(axis=1)
for name, diff in [("p3_fit_mid_vs_low", middle - groups[0]), ("p3_fit_high_vs_mid", groups[9] - middle)]:
    mean, low, high = analysis.mean_interval(diff)
    lo_nb, hi_nb = FACTS[name + "_ci"]["value"]
    check(name, mean, FACTS[name]["value"], 0.005)
    check(name + "_ci low", low, lo_nb, 0.005)
    check(name + "_ci high", high, hi_nb, 0.005)
fit = []
for g in range(10):
    mean, low, high = analysis.mean_interval(groups[g])
    fit.append(dict(group=g + 1, mean=r4(mean), low=r4(low), high=r4(high), n=int(groups[g].count())))

# ---- Similarity (cell 32, plots.similarity): same sample, bins and "% of pairs" scale.
cuts = analysis.calibration(data)
for name, want in [("Broad", 0.790), ("Primary", 0.878), ("Strict", 0.939)]:
    check(f"cut {name}", cuts.at[name, "similarity"], want, 0.0005)
sample = data.groupby("cartoon", group_keys=False).sample(n=1000, random_state=42)


def hist(values, edges):
    counts, _ = np.histogram(values, bins=edges)  # seaborn's stat="percent": share of the binned values
    return [r4(100 * c / counts.sum()) for c in counts]


mini_edges = np.linspace(-.2, 1, 49)
tf_edges = np.linspace(0, 1, 41)
no_shared_word = float((random_pairs.tfidf <= 0).mean())
print(f"random TF-IDF pairs sharing no word: {no_shared_word:.3f} (notebook: 'about half')")
if not 0.4 <= no_shared_word <= 0.6:
    sys.exit("MISMATCH: the notebook says about half of random TF-IDF pairs share no word")
similarity = dict(
    minilm=dict(edges=[r4(e) for e in mini_edges], random=hist(random_pairs.minilm, mini_edges),
                nearest=hist(sample.nearest_similarity, mini_edges),
                random_median=r4(random_pairs.minilm.median()), nearest_median=r4(sample.nearest_similarity.median())),
    tfidf=dict(edges=[r4(e) for e in tf_edges], random=hist(random_pairs.tfidf, tf_edges),
               nearest=hist(sample.nearest_tfidf_similarity, tf_edges), random_no_shared_word=r4(no_shared_word),
               # Website display rule (s06 neighbour list), not a notebook result: the notebook's broader-cut rule
               # (75th percentile of nearest-neighbour similarity, same calibration sample) applied to shared words.
               nearest_q75=r4(sample.nearest_tfidf_similarity.quantile(.75))),
    cuts={k: r4(cuts.at[k, "similarity"]) for k in cuts.index},
    n_random=int(len(random_pairs)), n_nearest=int(len(sample)),
)

out = dict(
    meta=dict(source="results.ipynb cells 30, 32 and 35 via src.models.project_analysis", drawings=drawings,
              bundle_rows=int(manifest["rows"])),
    image_fit=fit, similarity=similarity,
)
OUT.write_text(json.dumps(out, sort_keys=True, separators=(",", ":")) + "\n")
print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size:,} bytes)")
