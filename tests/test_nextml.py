"""Invariants of the curated uniform-sampling set (skipped until the data is downloaded)."""

import os

import pytest

from src.data.nextml import RAW, EVEN_EXPOSURE_CONTESTS, cartoon_path, read_summary, summary_path

pytestmark = pytest.mark.skipif(not os.path.isdir(os.path.join(RAW, "course", "data"))
                                and not os.path.isdir(os.path.join(RAW, "nextml", "cartoons")),
                                reason="prepare the course archive first")


def _summary(stem):
    return read_summary(summary_path(stem))


@pytest.mark.parametrize("early,late", [("643", "644"), ("646", "647"), ("655", "656")])
def test_duplicate_files_are_cumulative_snapshots(early, late):
    a, b = _summary(early + "_lil-KLUCB"), _summary(late + "_lil-KLUCB")
    m = a.merge(b, on="caption", suffixes=("_a", "_b"))
    assert len(m) == len(a) == len(b)
    for col in ["not_funny", "somewhat_funny", "funny"]:
        assert (m[col + "_b"] >= m[col + "_a"]).all()


def test_uniform_set_is_complete():
    assert len(EVEN_EXPOSURE_CONTESTS) == 22
    for cartoon, (stem, _) in EVEN_EXPOSURE_CONTESTS.items():
        assert os.path.exists(cartoon_path(cartoon))
        assert len(_summary(stem)) > 1000
