"""Data-integrity checks for full-corpus preparation; no model or download is needed."""

import json

import numpy as np
import pandas as pd
import pytest
from PIL import Image

from src.data.eda import EXTENSION, RANDOM, REFERENCE, label_cohorts, prepare_corpus, rating_curves, sample_flow
from src.data.nextml import read_summary


def write_summary(path, captions, counts):
    frame = pd.DataFrame(counts, columns=["not_funny", "somewhat_funny", "funny"])
    frame["caption"] = captions
    frame["votes"], frame["mean"], frame["precision"] = 999, 2.9, .1
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)


def test_published_cohort_labels_change_without_mutating_source_values():
    original = pd.DataFrame(dict(cohort=["Original sample", "Other course pools", "Random check (540)"],
                                 score=[1.2, 1.3, 1.4]))
    renamed = label_cohorts(original)
    assert renamed.cohort.tolist() == [REFERENCE, EXTENSION, RANDOM]
    assert original.cohort.iloc[0] == "Original sample"
    pd.testing.assert_series_equal(original.score, renamed.score)
    pd.testing.assert_frame_equal(renamed, label_cohorts(renamed))


@pytest.fixture
def archive(tmp_path):
    raw = tmp_path / "raw"
    images = raw / "course/images"
    images.mkdir(parents=True)
    (raw / "course/contests.json").write_text(json.dumps([
        {"contest_id": n, "metadata": None} for n in [510, 643, 644, 890]]))
    write_summary(raw / "course/data/510.csv", ["Same joke", "Same joke", "…", "One vote"],
                  [[4, 2, 1], [2, 4, 1], [1, 1, 1], [1, 0, 0]])
    write_summary(raw / "course/data/643.csv", ["Early A", "Early B"], [[1, 2, 3], [2, 2, 1]])
    write_summary(raw / "course/data/644.csv", ["Early B", "Early A"], [[3, 2, 1], [2, 2, 4]])
    write_summary(raw / "course/data/890.csv", ["No image", "Still usable"], [[1, 1, 1], [3, 1, 1]])
    write_summary(raw / "nextml/summaries/540_Random.csv", ["Extra A", "Extra B"], [[1, 2, 1], [3, 2, 1]])
    for n in [510, 540, 643]:
        Image.new("RGB", (4, 4), color=(n % 255, 0, 0)).save(images / f"{n}.jpg")
    return raw, tmp_path / "cache"


def test_recompute_counts_and_leave_unestimable_uncertainty_missing(tmp_path):
    path = tmp_path / "votes.csv"
    write_summary(path, ["A", "B", "C", "D", "E", "F"],
                  [[2, 1, 1], [0, 0, 1], [0, 0, 0], [-1, 2, 1], [1.5, 0, 1], [np.nan, 2, 1]])
    df = read_summary(path)
    assert df.loc[0, "votes"] == 4 and df.loc[0, "score"] == 1.75
    assert df.loc[0, "raw_votes"] == 999 and df.loc[0, "raw_mean"] == 2.9
    assert df.loc[1, "score"] == 3 and pd.isna(df.loc[1, "se"])
    assert pd.isna(df.loc[2, "score"]) and pd.isna(df.loc[2, "se"])
    assert df.loc[3:, ["votes", "score", "se"]].isna().all().all()
    assert not np.isinf(df[["score", "se"]].to_numpy()).any()


def test_snapshots_do_not_double_count_and_row_identity_survives(archive):
    raw, cache = archive
    original = (raw / "course/data/510.csv").read_bytes()
    corpus, sources = prepare_corpus(raw, cache)
    assert len(corpus) == 9 and corpus.caption_id.is_unique
    assert set(corpus.cohort) == {REFERENCE, EXTENSION, RANDOM}
    assert set(corpus.loc[corpus.cartoon.eq(643), "caption_id"]) == {
        "644_lil-KLUCB:0", "644_lil-KLUCB:1"}
    assert not sources.loc[643, "kept"] and sources.loc[643, "replaced_by"] == 644
    assert corpus.loc[corpus.cartoon.eq(643), "votes"].sum() == 14  # Later export only.
    assert corpus.caption.eq("Same joke").sum() == 2  # Distinct submissions survive.
    assert corpus.caption.eq("One vote").sum() == 1
    assert corpus.loc[corpus.caption.eq("One vote"), "se"].isna().all()
    assert corpus.cartoon.eq(890).sum() == 2 and not sources.loc[890, "image_ok"]
    assert not sources.human_description.any()
    assert (raw / "course/data/510.csv").read_bytes() == original
    assert sample_flow(sources).captions.tolist() == [10, 8, 7]
    pd.testing.assert_frame_equal(corpus, prepare_corpus(raw, cache)[0])


def test_changed_source_invalidates_cache(archive):
    raw, cache = archive
    before, _ = prepare_corpus(raw, cache)
    path = raw / "course/data/510.csv"
    frame = pd.read_csv(path)
    frame.loc[0, "funny"] += 10
    frame.to_csv(path, index=False)
    after, _ = prepare_corpus(raw, cache)
    key = "510:0"
    assert after.set_index("caption_id").loc[key, "score"] > before.set_index("caption_id").loc[key, "score"]


def test_snapshot_with_decreasing_counts_requires_review(archive):
    raw, cache = archive
    write_summary(raw / "course/data/644.csv", ["Early A", "Early B"], [[0, 2, 3], [2, 2, 1]])
    with pytest.raises(ValueError, match="snapshots no longer match"):
        prepare_corpus(raw, cache)


def test_rating_curve_cannot_change_when_tied_captions_are_reordered():
    frame = pd.DataFrame({"file": np.repeat(["a", "b"], 20),
                          "n_words": np.tile(np.repeat([3, 7, 12, 18], 5), 2),
                          "z": np.linspace(-2, 2, 40)})
    original = rating_curves(frame, "n_words")
    shuffled = rating_curves(frame.sample(frac=1, random_state=42), "n_words")
    pd.testing.assert_frame_equal(original, shuffled, atol=1e-15, rtol=0)
