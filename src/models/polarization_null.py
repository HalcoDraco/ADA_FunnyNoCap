"""Null simulation for the extreme-vote share (polarization) result of chapter 3.

Fake vote counts are drawn so that, by construction, topical and control captions are exactly as
divisive as plain captions of the same true quality, while each caption keeps its vote total, its
group and (up to sampling noise) its own true quality. The same estimators as
``project_analysis.world_scores`` are then run on every fake dataset; their spread is the null.

Model per drawing c and caption i:

* true mean rating m_i ~ N(m̂_i, w_i se_i²): a posterior draw of a normal empirical-Bayes model,
  prior N(μ_{c,k}, τ_c²) with k the caption's category (plain / free / image / controls), so each
  group keeps its own true-score distribution and the draws have the right spread (posterior means
  alone would be too narrow);
* true extreme share e_i = e_c(m_i) + δ_i, with e_c a quadratic in m fitted on plain captions only
  and δ_i ~ N(0, σ_c²) caption-level divisiveness independent of group;
* p_funny − p_not = m_i − 2, p_funny + p_not = e_i; e_i is clipped to [|m_i − 2|, 1], which keeps
  the mean rating fixed;
* counts ~ Multinomial(votes_i, p_i).

e_c and σ_c are not read off a regression of observed polar on observed score: that slope is diluted
by the noise in score and biased by the sampling covariance of polar and score (same votes). They are
calibrated by indirect inference instead: iterate θ ← θ + (θ_real − θ_sim) until simulated plain
captions reproduce the real plain captions' quadratic fit of polar on score and its residual variance.
"""

from time import monotonic

import numpy as np
import pandas as pd

from src.models.polarization_checks import COUNTS, GROUPS, OUTCOMES, polar_diffs, score_polar
from src.utils.stats import zscore_within


def _category(data):
    """Disjoint caption category: plain, free, image and the control columns present."""
    controls = ["control_free", "control_image"] if "control_free" in data else ["control"]
    cat = np.full(len(data), "plain", dtype=object)
    for name in [*controls, "free", "image"]:
        cat[data[name].to_numpy(bool)] = name
    return cat


def _plain_fit(score, polar, codes, mu, sd, n_drawings):
    """Per drawing: quadratic coefficients of polar on standardised score and residual variance."""
    coef, resid = np.zeros((n_drawings, 3)), np.zeros(n_drawings)
    for c in range(n_drawings):
        k = codes == c
        x = (score[k] - mu[c]) / sd[c]
        coef[c] = np.polyfit(x, polar[k], 2)
        resid[c] = np.var(polar[k] - np.polyval(coef[c], x))
    return coef, resid


def _probabilities(m, e):
    """Simplex probabilities (not, somewhat, funny) with mean rating m and extreme share e; also clip flags."""
    m_c = np.clip(m, 1.0, 3.0)
    e_c = np.clip(e, np.abs(m_c - 2.0), 1.0)
    p = np.column_stack([(e_c - m_c + 2.0) / 2.0, 1.0 - e_c, (e_c + m_c - 2.0) / 2.0])
    p = np.clip(p, 0.0, 1.0)  # floating-point guard only
    p /= p.sum(axis=1, keepdims=True)
    return p, (m_c != m) | (e_c != e)


def _draw(model, rng, effect=0.0, effect_mask=None, idx=slice(None)):
    """One fake set of counts and the share of clipped captions, for the captions ``idx`` of ``model``."""
    m_hat, m_sd, c, votes = (model[k][idx] for k in ["m_hat", "m_sd", "codes", "votes"])
    m = m_hat + m_sd * rng.standard_normal(len(m_hat))
    x = (m - model["mu"][c]) / model["sd"][c]
    coef = model["coef"][c]
    e = coef[:, 0] * x ** 2 + coef[:, 1] * x + coef[:, 2] + model["sigma"][c] * rng.standard_normal(len(m))
    if effect and effect_mask is not None:
        e = e + effect * np.asarray(effect_mask, float)[idx]
    p, clipped = _probabilities(m, e)
    return rng.multinomial(votes, p), clipped.mean()


def fit_null_model(data, n_iter=10, seed=12345, tau2_floor=1e-5):
    """Fit the null model: per-caption true-quality posterior and per-drawing plain vote-split curve.

    Shrinkage is towards each (drawing, category) mean; since the rating SE depends on the rating
    level, shrinkage shifts cell means slightly, so they are recentred to the observed cell means.
    Returns a dict of arrays; ``trace`` holds the max absolute calibration gap of the curve per
    iteration (its floor is simulation noise); the final curve averages the second half of the iterations.
    """
    counts = data[COUNTS].to_numpy(np.int64)
    votes, score, polar = score_polar(counts)
    codes, drawings = pd.factorize(data["official"], sort=True)
    n_d = len(drawings)
    if "se" in data:
        se2 = data["se"].to_numpy(float) ** 2
    else:
        se2 = (counts @ np.array([1, 4, 9]) / votes - score ** 2) / (votes - 1)
    plain = data["plain"].to_numpy(bool)

    # Empirical-Bayes true quality: prior mean per (drawing, category), prior variance per drawing.
    s = pd.Series(score)
    tau2 = np.maximum(s.groupby(codes).var().to_numpy() - pd.Series(se2).groupby(codes).mean().to_numpy(),
                      tau2_floor)
    cell = [codes, _category(data)]
    prior = s.groupby(cell).transform("mean").to_numpy()
    w = tau2[codes] / (tau2[codes] + se2)
    m_hat = prior + w * (score - prior)
    m_hat += (s - m_hat).groupby(cell).transform("mean").to_numpy()
    m_sd = np.sqrt(w * se2)

    # Basis for e(m): plain captions' observed score, standardised per drawing.
    mu = s[plain].groupby(codes[plain]).mean().to_numpy()
    sd = s[plain].groupby(codes[plain]).std().to_numpy()
    target_coef, target_resid = _plain_fit(score[plain], polar[plain], codes[plain], mu, sd, n_d)
    samp = pd.Series(polar * (1 - polar) / votes)[plain].groupby(codes[plain]).mean().to_numpy()
    model = dict(n=len(data), codes=codes, drawings=np.asarray(drawings), votes=votes, plain=plain,
                 m_hat=m_hat, m_sd=m_sd, tau2=tau2, w=w, mu=mu, sd=sd, coef=target_coef.copy(),
                 sigma=np.sqrt(np.maximum(target_resid - samp, 0.0)),
                 target_coef=target_coef, target_resid=target_resid, trace=[])

    # Indirect inference on plain captions only.
    var_delta = model["sigma"] ** 2
    rng = np.random.default_rng(seed)
    history = []
    for _ in range(n_iter):
        model["sigma"] = np.sqrt(var_delta)
        sim, _ = _draw(model, rng, idx=plain)
        _, sc, po = score_polar(sim)
        coef, resid = _plain_fit(sc, po, codes[plain], mu, sd, n_d)
        model["coef"] = model["coef"] + (target_coef - coef)
        var_delta = np.maximum(var_delta + (target_resid - resid), 0.0)
        model["trace"].append(float(np.abs(target_coef - coef).max()))
        history.append((model["coef"], var_delta))
    # Average the second half of the iterations to damp simulation noise in the final values.
    tail = history[n_iter // 2:]
    model["coef"] = np.mean([h[0] for h in tail], axis=0)
    model["sigma"] = np.sqrt(np.mean([h[1] for h in tail], axis=0))
    return model


def _fake_frame(data, counts, groups=GROUPS):
    """The columns ``polar_diffs`` needs, with counts, score, polar and z recomputed from ``counts``."""
    d = data[["official", "plain", *groups]].copy()
    d[COUNTS] = counts
    d["votes"], d["score"], d["polar"] = score_polar(counts)
    d["z"] = zscore_within(d["score"], d["official"])
    return d


def null_check(data, groups=GROUPS, n_sim=200, seed=0, min_n=5, effect=0.0, effect_group="topical",
               model=None, verbose=False):
    """Run the ``world_scores`` estimators (z and both polarization outcomes) on ``n_sim`` null datasets.

    ``effect`` adds that much extreme share (half to funny, half to not funny, mean fixed) to the
    captions of ``effect_group``: a positive control. Simulation i uses the i-th child of
    ``SeedSequence(seed)``. Returns a tidy frame (sim, outcome, group, official, diff); ``attrs`` holds
    the clipped share per simulation, the runtime and the model.
    """
    model = fit_null_model(data) if model is None else model
    mask = data[effect_group].to_numpy(float) if effect else None
    out, clipped, t0 = [], [], monotonic()
    for i, child in enumerate(np.random.SeedSequence(seed).spawn(n_sim)):
        counts, clip = _draw(model, np.random.default_rng(child), effect, mask)
        fake = _fake_frame(data, counts, groups)
        out.append(polar_diffs(fake, fake.score, fake.polar, groups, min_n, ("z", *OUTCOMES)).assign(sim=i))
        clipped.append(clip)
        if verbose and (i + 1) % 25 == 0:
            print(f"{i + 1}/{n_sim} sims, {monotonic() - t0:.0f}s", flush=True)
    sims = pd.concat(out, ignore_index=True)[["sim", "outcome", "group", "official", "diff"]]
    sims.attrs.update(clipped=np.array(clipped), seconds=monotonic() - t0, model=model, effect=effect)
    return sims


def summarize_null(sims, observed, outcomes=("polar_matched", "polar_adjusted", "z")):
    """Per outcome and group: observed equal-drawing mean and #drawings > 0 against their null distributions.

    ``p_mean`` = (1 + #null means ≥ observed) / (1 + n_sim), one-sided; ``p_count`` likewise for the
    number of drawings above plain. ``excess`` = observed − null mean. For ``z`` the null keeps each
    group's true quality, so the null mean should reproduce the observed one.
    """
    n_sim = sims["sim"].nunique()
    per_sim = sims.groupby(["outcome", "group", "sim"])["diff"].agg(mean="mean", pos=lambda v: int((v > 0).sum()))
    obs = observed.groupby(["outcome", "group"])["diff"].agg(
        drawings="size", obs_mean="mean", obs_pos=lambda v: int((v > 0).sum()))
    rows = []
    for (outcome, group), o in obs.iterrows():
        if outcome not in outcomes or (outcome, group) not in per_sim.index.droplevel("sim"):
            continue
        s = per_sim.loc[(outcome, group)]
        rows.append({"outcome": outcome, "group": group, "drawings": int(o.drawings),
                     "obs_mean": o.obs_mean, "null_mean": s["mean"].mean(),
                     "null_low": s["mean"].quantile(0.025), "null_high": s["mean"].quantile(0.975),
                     "excess": o.obs_mean - s["mean"].mean(),
                     "p_mean": (1 + (s["mean"] >= o.obs_mean).sum()) / (1 + n_sim),
                     "obs_pos": int(o.obs_pos), "null_pos_median": s["pos"].median(),
                     "null_pos_95": s["pos"].quantile(0.95),
                     "p_count": (1 + (s["pos"] >= o.obs_pos).sum()) / (1 + n_sim)})
    return pd.DataFrame(rows).set_index(["outcome", "group"])


def plain_relation(data, model, seed=1):
    """Real vs one simulated null dataset: score–polar relation and moments, by category.

    Rows: Spearman of score and polar (pooled and mean within drawing), mean polar, sd and mean of score.
    """
    counts, clip = _draw(model, np.random.default_rng(seed))
    groups = [g for g in GROUPS if g in data]
    real = data.assign(polar=score_polar(data[COUNTS].to_numpy())[2])
    sim = _fake_frame(data, counts, groups)
    cat = _category(data)
    rows = []
    for name, frame in [("real", real), ("null", sim)]:
        for k in pd.unique(cat):
            g = frame[cat == k]
            within = g.groupby("official")[["score", "polar"]].apply(
                lambda h: h.score.corr(h.polar, method="spearman"))
            rows.append({"data": name, "category": k, "spearman": g.score.corr(g.polar, method="spearman"),
                         "spearman_within": within.mean(), "mean_polar": g.polar.mean(),
                         "sd_score": g.score.std(), "mean_score": g.score.mean()})
    table = pd.DataFrame(rows).set_index(["category", "data"]).sort_index()
    table.attrs["clipped"] = clip
    return table
